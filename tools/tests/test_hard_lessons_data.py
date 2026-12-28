"""The hard-tier teaching screens of AP Statistics, both economics courses and AP Computer
Science Principles (hard_lessons_stats.py, _econ.py, _csp.py).

Every worked example is solved again here from the numbers in its own problem: statistics are
computed, straight-line markets are solved, schedules are rebuilt and programs are run. A
number in a step that is neither given nor computed here fails the test.

Run from the repo root:  python3 -m unittest tools.tests.test_hard_lessons_data
"""
from __future__ import annotations

import itertools
import json
import math
import re
import statistics
import unittest

import yaml

from tools.tests import helpers
from tools.tests.test_ap_reason import OneList, python
from content_gen import ap_data, csp_gen, hard_lessons, macro_gen, micro_gen, stats_gen
from content_gen import hard_lessons_csp as C, hard_lessons_econ as E, hard_lessons_stats as S

COURSES = {"apstats": S.HARD, "apmacro": E.MACRO, "apmicro": E.MICRO, "apcsp": C.HARD}
ALL = {skill: screens for hard in COURSES.values() for skill, screens in hard.items()}
NORMAL = statistics.NormalDist()

NUMBER = re.compile(r"(?<![\w.])(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?")


def tokens(text):
    """The numbers printed in a text, with the number of decimals each shows."""
    out = []
    for m in NUMBER.finditer(text):
        s = m[0].replace(",", "")
        out.append((float(s), len(s.partition(".")[2]), m[0]))
    return out


def nums(text):
    return [v for v, _, _ in tokens(text)]


def shows(text, want):
    """Does the text print this value, rounded to the decimals it shows?"""
    return any(abs(abs(want) - v) <= 0.5 * 10 ** -d + 1e-9 for v, d, _ in tokens(text))


def shows_run(text, wants):
    """Does the text print these values one after another, in this order?"""
    printed = tokens(text)
    near = lambda want, tok: abs(abs(want) - tok[0]) <= 0.5 * 10 ** -tok[1] + 1e-9
    return any(all(map(near, wants, printed[i:])) for i in range(len(printed) - len(wants) + 1))


def flat_values(want):
    """The single numbers in a solution, whose lists in a fixed order are tuples."""
    for v in want:
        yield from v if isinstance(v, tuple) else (v,)


def split_steps(example):
    """(what comes before step 1, {step number: text}, the check)"""
    lead, found, check = [], {}, None
    for line in example.split("\n"):
        if m := re.match(r"(\d)\. ", line):
            found[int(m[1])] = line[m.end():]
        elif line.startswith("Check: "):
            check = line[7:]
        else:
            lead.append(line)
    return " ".join(lead), found, check


# ------------------------------------------------------------------- tools for the solutions

def line(x0, y0, x1, y1):
    m = (y1 - y0) / (x1 - x0)
    return lambda x, up=0.0, right=0.0: y0 + up + m * (x - right - x0)


def cross(f, g, lo, hi):
    """Where the falling line f meets the rising (or flat) line g."""
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > g(mid) else (lo, mid)
    return lo


def t_upper(t, df):
    """P(T > t), by Simpson's rule on the density."""
    c = math.gamma((df + 1) / 2) / math.sqrt(df * math.pi) / math.gamma(df / 2)
    n, h = 4000, t / 4000
    f = lambda x: c * (1 + x * x / df) ** (-(df + 1) / 2)
    return 0.5 - h / 3 * sum(f(i * h) * (1 if i in (0, n) else 4 if i % 2 else 2) for i in range(n + 1))


def changes(xs):
    return [b - a for a, b in zip(xs, xs[1:])]


# ------------------------------------------------------------------- the pseudocode, run

class Missing(Exception):
    pass


def translate(lines):
    """The reference sheet's pseudocode turned into Python. Conditions and arithmetic go through
    the same translation as the course's own questions (test_ap_reason.python)."""
    out, depth = [], 0
    for raw in lines:
        s = raw.strip()
        if s in "{}":
            depth += 1 if s == "{" else -1
            continue
        lists = lambda t: re.sub(r"(?<!\w)\[([\d, −]+)\]", r"OneList([\1])", t)
        if m := re.fullmatch(r"PROCEDURE (\w+)\(([\w, ]*)\)", s):
            s = f"def {m[1]}({m[2]}):"
        elif m := re.fullmatch(r"FOR EACH (\w+) IN (\w+)", s):
            s = f"for {m[1]} in each({m[2]}):"
        elif m := re.fullmatch(r"REPEAT UNTIL\((.*)\)", s):
            s = f"while not ({python(m[1])}):"
        elif m := re.fullmatch(r"REPEAT (\w+) TIMES", s):
            s = f"for _ in range({m[1]}):"
        elif m := re.fullmatch(r"IF\((.*)\)", s):
            s = f"if {python(m[1])}:"
        elif s == "ELSE":
            s = "else:"
        elif m := re.fullmatch(r"RETURN\((.*)\)", s):
            s = f"return {python(m[1])}"
        elif m := re.fullmatch(r"(\w+)\[(\w+)\] ← (.*)", s):
            s = f"{m[1]}.put({m[2]}, {python(m[3])})"
        elif m := re.fullmatch(r"(\w+) ← (.*)", s):
            s = f"{m[1]} = note({m[1]!r}, {lists(m[2] if m[2].startswith('[') else python(m[2]))})"
        else:
            s = lists(python(s))
        out.append("    " * depth + s)
    assert depth == 0
    return "\n".join(out)


class Values(OneList):
    def put(self, i, v):
        assert 1 <= i <= len(self)
        list.__setitem__(self, i - 1, v)


def run(lines, **given):
    """(what a program displays, every value each variable took, in order, the last lists)"""
    screen, seen, versions = [], {}, []

    def note(name, value):
        seen.setdefault(name, []).append(value)
        if isinstance(value, list):
            versions.append(value)
        return value

    def change(fn):
        def go(xs, *args):
            fn(xs, *args)
            seen.setdefault("versions", []).append(list(xs))
        return go

    def insert(xs, i, v):
        assert 1 <= i <= len(xs) + 1
        list.insert(xs, i - 1, v)

    def remove(xs, i):
        assert 1 <= i <= len(xs)
        list.pop(xs, i - 1)

    env = {"OneList": Values, "each": tuple, "LENGTH": len, "DISPLAY": screen.append, "note": note,
           "APPEND": change(list.append), "INSERT": change(insert), "REMOVE": change(remove), **given}
    exec(translate(lines), env)  # noqa: S102 - our own sample programs
    if versions:
        seen["last"] = list(versions[-1])
    return screen, seen


def code(body):
    return body.split("\n\n", 1)[1].split("\n")


# ------------------------------------------------------------------- statistics

def describing(n, _):
    k, m1, k2, m2, lo, q1, med, q3, hi, times, _again = n
    lost = k * m1 - k2 * m2
    # seven whole scores with this summary and this mean exist
    found = [(a, b) for a in range(int(q1), int(med) + 1) for b in range(int(med), int(q3) + 1)
             if lo + q1 + a + med + b + q3 + hi == k2 * m2]
    assert found
    fence = q1 - times * (q3 - q1)
    assert lost < fence and m2 > m1
    return {1: [k * m1], 2: [k2 * m2, lost], 3: [q3 - q1, times * (q3 - q1)], 4: [fence, lost]}


def standardizing(n, _):
    a, za, b, zb, factor = n
    zb = -zb
    sd = (a - b) / (za - zb)
    mean = a - za * sd
    assert abs((b * factor - mean * factor) / (sd * factor) - zb) < 1e-9
    return {1: [a - b, za - zb], 2: [sd], 3: [mean], 4: [mean * factor, sd * factor], "check": [b * factor, zb]}


def normal(n, _):
    sd, low, limit, _again, high = n
    assert low == 16 and _again == limit
    z = -1                                     # 16% = (100 − 68) ÷ 2
    assert abs(100 * NORMAL.cdf(z) - low) < 0.2
    mean = limit - z * sd
    above = 100 * (1 - NORMAL.cdf((high - mean) / sd))
    share = 100 * low / (100 - low)
    exact = 100 * (1 - NORMAL.cdf(1)) / (1 - NORMAL.cdf(-1))
    assert abs(share - exact) < 0.5
    return {1: [z], 2: [mean], 3: [(high - mean) / sd, round(above)], 4: [100 - low, share], "check": [share]}


def sampling(n, _):
    # a population in which some borrow nothing and heavy borrowers come more often
    borrowed = [0] * 400 + [3] * 300 + [12] * 200 + [40] * 100
    seen = sum(b * b for b in borrowed) / sum(borrowed)       # chance of being met goes with visits
    assert seen > statistics.mean(borrowed)
    return {3: [0]}


def experiments(n, _):
    total, a, b = n
    assert a + b == total and a % 2 == b % 2 == 0
    return {1: [a, b], 2: [a / 2, b / 2], "check": [a / 2, b / 2, a / 2 + b / 2, total]}


def probability(n, _):
    base, hit, false = n
    N = 10000
    scams = N * base / 100
    marked, wrong = scams * hit / 100, (N - scams) * false / 100
    assert abs(wrong / (marked + wrong) + marked / (marked + wrong) - 1) < 1e-12
    return {1: [N, scams, N - scams], 2: [marked], 3: [wrong], 4: [marked + wrong, wrong / (marked + wrong)], "check": [marked / (marked + wrong), 1]}


def random_variables(n, _):
    x0, x1, x2, _again, p0, mean, profit = n
    # a + b = 1 − p0 and x1·a + x2·b = mean, by elimination
    rest = 1 - p0
    b = (mean - x1 * rest) / (x2 - x1)
    a = rest - b
    assert abs(x0 * p0 + x1 * a + x2 * b - mean) < 1e-9 and 0 < a < 1 and 0 < b < 1
    return {1: [rest], 3: [x1 * rest, x2 - x1, a, b], 4: [mean + profit], "check": [x1 * a, x2 * b, mean]}


def binomial(n, _):
    mean, sd, late = n
    q = sd ** 2 / mean
    N = mean / (1 - q)
    assert abs(N - round(N)) < 1e-9
    mass = lambda k: math.comb(round(N), k) * (1 - q) ** k * q ** (round(N) - k)
    assert abs(sum(k * mass(k) for k in range(round(N) + 1)) - mean) < 1e-6
    return {1: [sd ** 2], 2: [q, 1 - q], 3: [N], 4: [(late - mean) / sd], "check": [sd ** 2, sd]}


def sampling_dist(n, _):
    mean, sd, k, cut, target = n
    se = sd / math.sqrt(k)
    z = (cut - mean) / se
    need = (sd / target) ** 2
    assert abs(1 - NORMAL.cdf(z) - 0.025) < 0.003
    return {1: [k, mean], 2: [se], 3: [z, 0.025], 4: [need / k, need], "check": [math.sqrt(need), target]}


def ci_proportion(n, _):
    level, lo, hi, claim, z = n
    assert abs(NORMAL.inv_cdf(0.5 + level / 200) - z) < 0.001
    p, m = (lo + hi) / 2, (hi - lo) / 2
    size = z ** 2 * p * (1 - p) / m ** 2
    assert lo > claim / 100 and abs(z * math.sqrt(p * (1 - p) / round(size)) - m) < 0.0001
    return {1: [p], 2: [m], 3: [1 - p, p * (1 - p), size], 4: [claim / 100], "check": [m, p * (1 - p), size]}


def test_proportion(n, _):
    claim, size, count, alpha, z_given, p_given = n
    p0, p = claim / 100, count / size
    sd = math.sqrt(p0 * (1 - p0) / size)
    z = (p - p0) / sd
    assert abs(z + z_given) < 1e-9 and abs(NORMAL.cdf(z) - p_given) < 0.0005 and p_given < alpha
    return {1: [p0, size * p0, size * (1 - p0), 1 - p0, 10], 2: [p], 3: [sd, z], 4: [p_given], 5: [claim], "check": [count, size * p0]}


def two_proportions(n, _):
    a, na, b, nb, alpha, crit = n
    assert abs(NORMAL.inv_cdf(1 - alpha / 2) - crit) < 0.001
    pa, pb, pool = a / na, b / nb, (a + b) / (na + nb)
    se = math.sqrt(pool * (1 - pool) * (1 / na + 1 / nb))
    assert pb < pool < pa and pool - pb < pa - pool and nb > na and (pa - pb) / se > crit
    return {1: [pa, pb], 2: [a + b, na + nb, pool, na * pool, nb * pool, 10], 3: [se, 1], 4: [(pa - pb) / se], "check": [pool]}


def chi_square(n, _):
    na, nb, a, b, alpha, df, crit = n
    assert abs(NORMAL.inv_cdf(1 - alpha / 2) ** 2 - crit) < 0.005       # one degree of freedom
    obs = [[a, na - a], [b, nb - b]]
    rows, cols, N = [na, nb], [a + b, na + nb - a - b], na + nb
    exp = [[r * c / N for c in cols] for r in rows]
    parts = [(o - e) ** 2 / e for ro, re_ in zip(obs, exp) for o, e in zip(ro, re_)]
    gaps = {abs(o - e) for ro, re_ in zip(obs, exp) for o, e in zip(ro, re_)}
    assert len(gaps) == 1 and sum(parts) > crit
    gap = gaps.pop()
    return {1: [2, 1, df], 2: [*cols, N, *exp[0], *exp[1], 5], 3: [gap, gap ** 2, sum(parts)], 4: [sum(parts)], "check": exp[0]}


def t_intervals(n, _):
    size, pop, level, lo, hi, alpha, mu, t = n
    assert abs(t_upper(t, size - 1) - (1 - level / 100) / 2) < 0.0001
    m = (hi - lo) / 2
    s = m * math.sqrt(size) / t
    assert not lo <= mu <= hi and abs(alpha - (1 - level / 100)) < 1e-9 and 10 * size < pop
    return {1: [10, 10 * size], 2: [2, m], 3: [math.sqrt(size), s], "check": [m]}


def t_tests(n, _):
    size, mean, sd, alpha, crit = n
    assert abs(t_upper(crit, size - 1) - alpha) < 0.0001
    se = sd / math.sqrt(size)
    assert mean / se > crit
    return {1: [0, size - 1, 1], 2: [se], 3: [mean / se], "check": [se]}


def correlation(n, _):
    slope, r2 = n
    r = -math.sqrt(r2)
    # changing the unit of x leaves r alone and divides the slope
    xs, ys = [1, 2, 4, 5, 8, 11], [1310, 1300, 1010, 1190, 960, 870]
    meters = [1000 * x for x in xs]
    fit = lambda u, v: statistics.linear_regression(u, v).slope
    assert abs(statistics.correlation(xs, ys) - statistics.correlation(meters, ys)) < 1e-9
    assert abs(1000 * fit(meters, ys) - fit(xs, ys)) < 1e-6
    return {1: [r], 2: [r], 3: [slope, 1000, slope / 1000], 4: [r2, 100 * r2], "check": [r, r2]}


def regression(n, _):
    a, mx, my, x, y = n
    # every least-squares line through data with these means: the intercept picks one
    slope = next(k / 100 for k in range(-1000, 1001) if abs(my - k / 100 * mx - a) < 1e-9)
    predicted = a + slope * x
    return {1: [slope], 2: [x - mx], 3: [predicted], 4: [y - predicted], "check": [predicted]}


# ------------------------------------------------------------------- macroeconomics

def mac_basics(n, _):
    a1, b1, a2, b2, one, trade = n
    c1, c2 = a1 / b1, a2 / b2
    assert c2 < trade < c1
    return {1: [c1], 2: [c2], 4: [trade, c2, c1], "check": [c1, c2]}


def mac_gdp(n, _):
    q1a, p1a, q1b, p1b = n[1:5]
    q2a, p2a, q2b, p2b = n[6:10]
    base, nominal, real = q1a * p1a + q1b * p1b, q2a * p2a + q2b * p2b, q2a * p1a + q2b * p1b
    growth, deflator = real / base - 1, 100 * nominal / real
    assert abs((1 + growth) * deflator / 100 - nominal / base) < 1e-9
    return {1: [base, 1], 2: [nominal, 2], 3: [real, 2], 4: [100 * growth], 5: [deflator, 100],
            "check": [1 + growth, deflator / 100, nominal / base]}


def mac_indicators(n, _):
    emp, un, out, joined, _again = n
    lf, adults = emp + un, emp + un + out
    un2, lf2 = un + joined, lf + joined
    assert 100 * un2 / lf2 > 100 * un / lf and lf2 > lf
    return {1: [lf, 100 * un / lf], 2: [adults, 100 * lf / adults], 3: [un2, lf2, 100 * un2 / lf2], 4: [100 * lf2 / adults],
            "check": [(emp, un2, out - joined, adults)]}


def mac_adas(n, _):
    ad0, ad1, top, sr0, sr1, lras = n
    ad, sras = line(0, ad0, top, ad1), line(0, sr0, top, sr1)
    y = cross(ad, sras, 0, top)
    assert y < lras
    return {1: [y, ad(y)], 2: [lras - y], 3: [lras, sras(lras)], 4: [ad(lras)], "check": [ad(y)]}


def mac_fiscal(n, _):
    gap, mpc = n
    rounds = sum(mpc ** k for k in range(400))                 # spending passed on, round by round
    taxed = sum(mpc ** k for k in range(1, 400))
    return {1: [rounds, 1], 2: [gap / rounds], 3: [1 - mpc, taxed, gap / taxed], "check": [gap, rounds, taxed]}


def mac_money(n, _):
    cash, rr = n
    # lend, deposit, lend again
    loans, reserves, deposits = 0.0, cash, cash
    for _ in range(400):
        lend = reserves - rr / 100 * deposits
        loans, deposits = loans + lend, deposits + lend
    return {1: [rr / 100 * cash], 2: [cash - rr / 100 * cash], 3: [100 / rr, rr / 100, 1], 4: [loans], "check": [deposits, rr / 100 * deposits]}


def mac_assets(n, _):
    d0, _z, d1, top, s0, _z2, s1, top2, gov = n
    d, s = line(0, d0, top, d1), line(0, s0, top2, s1)
    q0 = cross(d, s, 0, top)
    q1 = cross(lambda q: d(q, right=gov), s, 0, top)
    private = q1 - gov
    return {1: [d(q0), q0], 2: [gov, s(q1), q1], 3: [private], 4: [q0 - private], "check": [gov, q1 - q0, q0 - private]}


def mac_monetary(n, _):
    high, q1, low, q2, supply, buy, more = n
    rate = lambda q: high if q <= q1 else low if q >= q2 else line(q1, high, q2, low)(q)
    a, b, c = supply, supply + buy, supply + buy + more
    return {1: [supply - q1, high - rate(a), rate(a)], 2: [b, rate(b)], 3: [c, rate(c)],
            "check": [line(q1, high, q2, low)(c), low]}


def mac_graphs(n, _):
    r0, _z, r1, top, m0, m1 = n
    md = line(0, r0, top, r1)
    assert md(m1) < md(m0)
    return {1: [md(m0), md(m1)]}


def mac_longrun(n, _):
    natural, inflation, less, more, pushed = n
    per = more / less
    srpc = lambda u, expected: expected + per * (natural - u)
    now = srpc(pushed, inflation)
    return {1: [natural - pushed], 2: [now - inflation, now], 3: [now, now - inflation], 4: [natural, now],
            "check": [natural, srpc(natural, now), srpc(natural, now) - srpc(natural, inflation)]}


def mac_trade(n, _):
    before, after, jacket, shoes = n
    return {2: [jacket * before, jacket * after], 3: [shoes / before, shoes / after], "check": [1 / before, 1 / after]}


# ------------------------------------------------------------------- microeconomics

def mic_basics(n, _):
    value_ = n[-1]
    cloth, corn = n[0:10:2], n[1:10:2]
    cost = [(a - b) / (d - c) for a, b, c, d in zip(corn, corn[1:], cloth, cloth[1:])]
    assert cost == sorted(cost)
    best = max(range(5), key=lambda i: corn[i] + value_ * cloth[i])
    assert best == 2                                             # C
    return {1: [corn[1] - corn[2], cloth[2] - cloth[1], cost[1]], 3: [corn[2] - corn[3], cost[2]], "check": [tuple(cost)]}


def mic_markets(n, _):
    p0, q0, p1, q1, s0, q2, s1, q3, tax = n
    d, s = line(q0, p0, q1, p1), line(q2, s0, q3, s1)
    a = cross(d, s, 0, q1)
    b = cross(d, lambda q: s(q, up=tax), 0, q1)
    buyers, sellers = d(b), s(b)
    grid = [b + (a - b) * (i + 0.5) / 1000 for i in range(1000)]          # area between the curves
    dwl = sum(d(q) - s(q) for q in grid) * (a - b) / 1000
    return {1: [a, d(a)], 2: [s0 + tax, b, buyers], 3: [sellers, tax * b], 4: [dwl], 5: [buyers - d(a), d(a) - sellers],
            "check": [buyers - d(a), d(a) - sellers, tax]}


def mic_graphs(n, _):
    top, _z, _z2, q1, mr_top, _z3, _z4, q2, mc = n
    d, mr, flat = line(0, top, q1, 0), line(0, mr_top, q2, 0), lambda q: mc
    assert all(abs(((q + 1e-6) * d(q + 1e-6) - q * d(q)) / 1e-6 - mr(q)) < 1e-3 for q in (10, 40, 80))
    q = cross(mr, flat, 0, q2)
    best = cross(d, flat, 0, q1)
    profit = max((d(x) - mc) * x for x in range(int(q1) + 1))
    assert abs(profit - (d(q) - mc) * q) < 1e-6
    return {1: [q, top, mc], 2: [d(q)], 3: [profit], 4: [best, 0.5 * (best - q) * (d(q) - mc)], "check": [d(q) * q, mc * q, profit]}


def mic_elasticity(n, _):
    p0, p1, v0, v1, meals = n
    dp, dv = 100 * (p1 - p0) / p0, 100 * (v1 - v0) / v0
    assert abs(dv / dp) > 1 and p1 * v1 < p0 * v0
    return {1: [p1 - p0, dp, v0 - v1, dv], 2: [dv / dp, 1], 3: [p0 * v0, p1 * v1], 4: [-meals / dp, meals]}


def mic_utility(n, text):
    pj, *mu_j = [n[0], *n[1:4]]
    ps, mu_s, budget = n[6], n[7:10], n[10]
    assert n[4:6] == [1, 3]
    total = {(j, s): sum(mu_j[:j]) + sum(mu_s[:s]) for j in range(4) for s in range(4) if pj * j + ps * s <= budget}
    best = max(total, key=total.get)
    assert list(total.values()).count(total[best]) == 1 and best == (2, 2) and pj * 2 + ps * 2 == budget
    return {1: [tuple(u / pj for u in mu_j), tuple(u / ps for u in mu_s)], 2: [mu_s[0] / ps, mu_j[0] / pj, mu_j[1] / pj, 1, 2],
            3: [2, budget], "check": [total[best], total[(0, 3)]]}


def mic_production(n, _):
    out, price, wage = n[2:8], n[8], n[9]
    mp = changes(out)
    profit = [price * o - wage * k for k, o in enumerate(out)]
    first = next(i + 2 for i, (a, b) in enumerate(zip(mp, mp[1:])) if b < a)
    hire = max(range(6), key=lambda k: profit[k])
    assert first == 3 and hire == 3
    return {1: [tuple(mp)], 2: [first, (mp[2], mp[1])], 3: [price, tuple(price * m for m in mp)], 4: [hire, price * mp[2], price * mp[3], 4],
            "check": [profit[2], profit[3], profit[4], *(price * out[k] for k in (2, 3, 4)), *(wage * k for k in (2, 3, 4)), 2, 3, 4]}


def mic_costs(n, _):
    tc, high, low = n[2:8], n[8], n[9]
    mc = changes(tc)
    make = lambda p: max(range(6), key=lambda q: p * q - tc[q])
    a, b = make(high), make(low)
    assert (a, b) == (4, 3) and tc[b] - low * b < tc[0]
    return {1: [tuple(mc), (1, 5)], 2: [a, a + 1, mc[a], high * a - tc[a]], 3: [b, b + 1, mc[b], tc[b] - low * b], 4: [tc[0], b],
            "check": [(tc[b] - tc[0]) / b, b]}


def mic_competition(n, _):
    p, q, atc, avc, floor = n
    # cost curves like these exist: with MC rising in a straight line to the lowest ATC at 1,000 units
    big = 1000
    tc = atc * q + (p + floor) / 2 * (big - q)
    assert abs(tc / big - floor) < 1e-9
    run_, shut = (atc - p) * q, (atc - avc) * q
    assert avc < p < atc and run_ < shut
    return {1: [p, avc, q], 2: [run_], 3: [shut], 4: [floor], "check": [run_, shut]}


def mic_imperfect(n, _):
    ee, el, le, ll = [tuple(n[i:i + 2]) for i in (0, 2, 4, 6)]
    pay = {("early", "early"): ee, ("early", "late"): el, ("late", "early"): le, ("late", "late"): ll}
    moves = ("early", "late")
    nash = [(a, b) for a in moves for b in moves
            if pay[a, b][0] == max(pay[x, b][0] for x in moves) and pay[a, b][1] == max(pay[a, x][1] for x in moves)]
    assert nash == [("early", "late")]
    assert all(pay["early", b][0] > pay["late", b][0] for b in moves)            # dominant for Crust
    assert pay["early", "late"][1] > pay["early", "early"][1] and pay["late", "early"][1] > pay["late", "late"][1]
    return {1: [(ee[0], le[0]), (el[0], ll[0])], 2: [(el[1], ee[1]), (le[1], ll[1])], 4: [el], "check": [ll[0], ee[1]]}


def mic_monopolist(n, _):
    price, cost = [0, *n[5:10]], n[10]
    tax = 5
    tr = [q * p for q, p in enumerate(price)]
    best = lambda c: max(range(6), key=lambda q: tr[q] - c * q)
    a, b = best(cost), best(cost + tax)
    everyone = sum(p for p in price[1:] if p >= cost)
    assert everyone - cost * 5 > tr[a] - cost * a
    return {1: [tuple(tr[1:]), tuple(changes(tr))], 2: [a, changes(tr)[a - 1], a + 1, changes(tr)[a], price[a], tr[a], cost * a, tr[a] - cost * a],
            3: [tax, cost + tax, b, price[b], tr[b], (cost + tax) * b, tr[b] - (cost + tax) * b],
            4: [tax, a, price[a], tr[a] - cost * a - tax]}


def mic_factors(n, _):
    wage, mrp, floor = n[5:10], n[10:15], n[15]
    def hire(w):
        bill = [0, *(k * x for k, x in enumerate(w, 1))]
        gain = [sum(mrp[:k]) - bill[k] for k in range(6)]
        return max(k for k in range(6) if gain[k] == max(gain)), bill, changes(bill)
    k, bill, mfc = hire(wage)
    k2, _, mfc2 = hire([max(floor, w) for w in wage])
    assert (k, k2) == (3, 4) and mfc2[3] == floor
    return {1: [tuple(bill[1:]), tuple(mfc)], 2: [(3, mrp[2], mfc[2]), (4, mrp[3], mfc[3])], 3: [k, wage[k - 1]], 4: [floor, k2, mrp[3]], "check": [5, wage[4], mrp[4]]}


def mic_failure(n, _):
    p0, q0, p1, q1, s0, q2, s1, q3, harm = n
    d, s = line(q0, p0, q1, p1), line(q2, s0, q3, s1)
    a = cross(d, s, 0, q1)
    b = cross(d, lambda q: s(q, up=harm), 0, q1)
    assert abs(s(a, up=harm) - d(a) - harm) < 1e-9
    return {1: [a, d(a)], 2: [s0 + harm, b, d(b)], 3: [harm, harm * b], 4: [a - b, harm, 0.5 * (a - b) * harm], "check": [b, s(b)]}


def mic_policy(n, _):
    world, _again, want0, make0, tariff, home, want1, make1 = n
    assert home == world + tariff
    m0, m1 = want0 - make0, want1 - make1
    ps, cs = tariff * (make0 + make1) / 2, tariff * (want0 + want1) / 2
    dwl = cs - ps - tariff * m1
    halves = [0.5 * tariff * (make1 - make0), 0.5 * tariff * (want0 - want1)]
    assert abs(sum(halves) - dwl) < 1e-9
    return {1: [m0, m1], 2: [tariff * m1], 3: [ps, 2], 4: [cs, 2], 5: [dwl], "check": [*halves, make1 - make0, dwl]}


# ------------------------------------------------------------------- computer science

def csp_development(n, body):
    should = lambda h: "ride" if 48 <= h <= 80 else "wait"
    heights = n[2:6]
    lines = code(body)
    does = {h: run(lines, h=h)[0][0] for h in heights}
    assert [h for h in heights if does[h] != should(h)] == [48] and does[48] == "wait"
    mended = {h: run([x.replace("h > 48", "h ≥ 48") for x in lines], h=h)[0][0] for h in heights}
    assert mended == {h: should(h) for h in heights}
    return {1: [tuple(heights)], 3: [48], 4: [48], "check": [48]}


def csp_binary(n, _):
    members = int(n[0])
    bits = lambda k: next(b for b in itertools.count(1) if 2 ** b >= k)
    b, b2 = bits(members), bits(2 * members)
    assert len(bin(members - 1)) - 2 == b
    return {1: [2, b - 1, 2 ** (b - 1), b, 2 ** b], 2: [2 ** b - members], 3: [2 * members, b2, 2 ** b2], 4: [b2 - b], "check": [2 ** b2, 2 ** b, 2]}


def csp_data(n, _):
    rows, bad, kept, minutes = n
    assert kept < rows - bad
    hours = minutes / 60
    return {1: [rows - bad], 2: [kept], 3: [60, hours], 4: [hours / kept], "check": [60 * hours / kept, minutes]}


def csp_programming(n, body):
    (shown,), seen = run(code(body))
    assert str(int(shown)) == str(int(n[0]))[::-1]
    return {1: [seen["a"][0]], 2: [seen["n"][1]], 3: [seen["b"][0], seen["n"][2]], 4: [100, 10, shown], "check": [shown, n[0]]}


def csp_tracing(n, body):
    (shown,), seen = run(code(body))
    xs, count = seen["x"], seen["count"]
    assert len(xs) - 1 == count[-1] == 4 and [x < 5 for x in xs] == [False] * 4 + [True]
    return {**{i: [xs[i - 1], (xs[i], count[i])] for i in (1, 2, 3, 4)}, 5: [xs[-1], shown], "check": [tuple(xs), count[-1]]}


def csp_control(n, body):
    test = [4, 7, 7, 9, 2]
    lines = code(body)
    go = lambda cond: run([x.replace("<MISSING CONDITION>", cond) for x in lines], temps=Values(test))
    (right,), seen = go("item > prev")
    (wrong,), _ = go("item ≥ prev")
    assert right == sum(b > a for a, b in zip(test, test[1:]))
    return {2: [tuple(test), tuple(seen["prev"][:5])], 3: [7, 9, right], 4: [4, 7, wrong], "check": [4, 7, 9, right]}


def csp_lists(n, body):
    (shown,), seen = run(code(body))
    v, last = seen["versions"], seen["last"]
    assert v == [[6, 2, 9, 4], [6, 7, 2, 9, 4], [6, 7, 2, 4]] and last == [11, 7, 2, 4] and shown == 44
    return {1: [tuple(v[0])], 2: [(7, 2), tuple(v[1])], 3: [(4, 9), tuple(v[2])], 4: [1, (7, 4, 11), tuple([*last])], 5: [(4, 11, 4, shown)], "check": [(3, 2, 1), 4]}


def csp_procedures(n, body):
    (shown,), _ = run(code(body))
    first = lambda xs, k: next((x for x in xs if x % k == 0), 0)
    assert shown == first([14, 9, 20, 15], 5) + first([8, 11], 3)
    return {1: [(14, 9, 20, 15, 5)], 2: [14 % 5, 9 % 5, 20 % 5, 20, 15], 3: [(8, 11, 3), (8, 3, 8 % 3), (11, 3, 11 % 3), 0], 4: [(20, 0, 20, 0, shown)], "check": [15, 5, 20]}


def csp_algorithms(n, _):
    size, grown = n
    looks = lambda k: next(b for b in itertools.count(1) if 2 ** b > k)      # halve until nothing is left
    a, b = looks(size), looks(grown)
    times = grown // size
    return {1: [size], 2: [a - 1, 2 ** (a - 1), size, 2 ** a, a], 3: [times, grown], 4: [a, b - a, b], "check": [b, 2 ** b, grown, b - 1, 2 ** (b - 1)]}


def csp_two_processors(n, _):
    first, *rest = n
    best = min(max(sum(x for x, side in zip(rest, sides) if side), sum(x for x, side in zip(rest, sides) if not side))
               for sides in itertools.product((0, 1), repeat=len(rest)))
    total = first + sum(rest)
    assert best == rest[0] + rest[3] == rest[1] + rest[2]
    return {1: [total], 2: [sum(rest), sum(rest) / 2], 3: [best], 4: [first + best, total / (first + best)], "check": [max(rest), first + max(rest)]}


def csp_robot(n, body):
    rows, cols, br, bc, r, c = (int(x) for x in n)
    state = {"at": (r, c), "way": 1, "moves": 0}
    steps_ = [(-1, 0), (0, 1), (1, 0), (0, -1)]
    trail = [state["at"]]

    def ahead():
        dr, dc = steps_[state["way"]]
        return state["at"][0] + dr, state["at"][1] + dc

    def free(where):
        return 1 <= where[0] <= rows and 1 <= where[1] <= cols and where != (br, bc)

    def move():
        assert free(ahead()), "the program would end here"
        state["at"], state["moves"] = ahead(), state["moves"] + 1
        trail.append(state["at"])

    def turn(k):
        state["way"] = (state["way"] + k) % 4
    run(code(body), forward=0, CAN_MOVE=lambda way: free(ahead()), MOVE_FORWARD=move,
        ROTATE_RIGHT=lambda: turn(1), ROTATE_LEFT=lambda: turn(-1))
    assert trail == [(2, 1), (2, 2), (2, 3), (3, 3), (4, 3), (4, 4)] and state["way"] == 1
    end = state["at"]
    return {1: [2, 3, 4], 3: [4, 3], 4: list(end), "check": [(2, 2, 1, state["moves"], r, c, *end, end[0] - r, end[1] - c, state["moves"])]}


def csp_internet(n, _):
    text = ALL["csp_internet"][1]["body"]
    links = [tuple(p.split("–")) for p in re.findall(r"[A-Z]–[A-Z]", text)]
    assert len(links) == 6 and len({x for p in links for x in p}) == 5

    def joined(left):
        reach = {"P"}
        while more := {b for a, b in [*left, *((y, x) for x, y in left)] if a in reach} - reach:
            reach |= more
        return "T" in reach
    least = next(k for k in range(7) if any(not joined([p for p in links if p not in lost]) for lost in itertools.combinations(links, k)))
    cuts = {lost for lost in itertools.combinations(links, least) if not joined([p for p in links if p not in lost])}
    assert least == 2 and {("P", "Q"), ("P", "R")} in map(set, cuts) and {("R", "T"), ("S", "T")} in map(set, cuts)
    return {2: [1], 3: [sum("P" in p for p in links)], 4: [least], "check": [sum("T" in p for p in links)]}


def csp_impact(n, _):
    a, b, miss_a, all_a, miss_b, all_b = n
    ra, rb = 100 * miss_a / all_a, 100 * miss_b / all_b
    return {1: [ra, rb], 2: [rb / ra], 3: [a + b, 100 * b / (a + b)], "check": [miss_a + miss_b, all_a + all_b, 100 * (miss_a + miss_b) / (all_a + all_b)]}


def csp_reading(n, _):
    before, after = n
    return {3: [before - after, 100 * (before - after) / before]}


# skill -> {position of the screen: solution}. The one worked example without arithmetic is None.
SOLVE = {
    "stat_describing": {1: describing}, "stat_standardizing": {1: standardizing}, "stat_normal": {1: normal}, "stat_sampling": {1: sampling},
    "stat_experiments": {1: experiments}, "stat_probability": {1: probability}, "stat_random_variables": {1: random_variables},
    "stat_binomial": {1: binomial}, "stat_sampling_dist": {1: sampling_dist}, "stat_ci_proportion": {1: ci_proportion},
    "stat_test_proportion": {1: test_proportion}, "stat_two_proportions": {1: two_proportions}, "stat_chi_square": {1: chi_square},
    "stat_t_intervals": {1: t_intervals}, "stat_t_tests": {1: t_tests}, "stat_correlation": {1: correlation}, "stat_regression": {1: regression},
    "mac_basics": {1: mac_basics}, "mac_gdp": {1: mac_gdp}, "mac_indicators": {1: mac_indicators}, "mac_adas": {1: mac_adas},
    "mac_fiscal": {1: mac_fiscal}, "mac_money": {1: mac_money}, "mac_assets": {1: mac_assets}, "mac_monetary": {1: mac_monetary},
    "mac_graphs": {1: mac_graphs}, "mac_longrun": {1: mac_longrun}, "mac_trade": {1: mac_trade},
    "mic_basics": {1: mic_basics}, "mic_markets": {1: mic_markets}, "mic_graphs": {1: mic_graphs}, "mic_elasticity": {1: mic_elasticity, 2: mic_utility},
    "mic_production": {1: mic_production}, "mic_costs": {1: mic_costs}, "mic_competition": {1: mic_competition},
    "mic_imperfect": {1: mic_imperfect, 2: mic_monopolist}, "mic_factors": {1: mic_factors}, "mic_failure": {1: mic_failure}, "mic_policy": {1: mic_policy},
    "csp_development": {1: csp_development}, "csp_binary": {1: csp_binary}, "csp_data": {1: csp_data}, "csp_programming": {1: csp_programming},
    "csp_tracing": {1: csp_tracing}, "csp_control": {1: csp_control}, "csp_lists": {1: csp_lists}, "csp_procedures": {1: csp_procedures},
    "csp_algorithms": {1: csp_algorithms}, "csp_robot": {1: csp_robot}, "csp_internet": {1: csp_internet, 2: csp_two_processors}, "csp_impact": {1: csp_impact},
    "csp_safety": {1: None}, "csp_reading": {1: csp_reading},
}


# ------------------------------------------------------------------- equations as printed

def evaluate(s):
    """The value of one side of a printed equation, or None if it is not plain arithmetic."""
    s = re.sub(r"(\d)% of", r"\1/100*", s).replace("%", "").replace("$", "").replace(",", "")
    for a, b in (("−", "-"), ("×", "*"), ("÷", "/"), ("·", "*"), ("²", "**2"), ("½", "0.5"), ("MOD", "%"), ("^", "**")):
        s = s.replace(a, b)
    s = re.sub(r"√(\d+)", r"sqrt(\1)", s).replace("√(", "sqrt(").replace(")(", ")*(")
    if not re.search(r"\d", s) or re.search(r"[a-zA-Z]", s.replace("sqrt", "")) or re.search(r"[\d)]\s*\(", s):
        return None
    try:
        return float(eval(s.strip(), {"sqrt": math.sqrt, "__builtins__": {}}))  # noqa: S307 - our own text
    except (SyntaxError, TypeError, ZeroDivisionError):
        return None


def equations(text):
    """(left, right, their printed form) for each printed "arithmetic = number"."""
    for run_ in re.findall(r"(?:(?<=%) of|[\d,.+−×÷*/()√%$²½·^ =]|MOD)+", text):
        for part in re.split(r"[.,] |[.,]$", run_):
            sides = [x.strip() for x in part.split(" = ")]
            for a, b in zip(sides, sides[1:]):
                if re.fullmatch(r"[−$]*[\d,]*\.?\d+%?", b) and re.search(r"\d", a):
                    yield a, b


class LimitTests(unittest.TestCase):
    def test_every_skill_of_the_four_exams(self):
        for (exam, hard), gen in zip(COURSES.items(), (stats_gen, macro_gen, micro_gen, csp_gen)):
            skills = yaml.safe_load((helpers.ROOT / "content" / "exams" / exam / "skills.yaml").read_text(encoding="utf-8"))
            named = set(re.findall(r"\b(?:stat|mac|mic|csp)_[a-z_]+\b", json.dumps(skills)))
            with self.subTest(exam=exam):
                self.assertEqual(set(hard), set(gen.FAMILIES))
                self.assertLessEqual(set(hard), named)
        self.assertEqual(sum(map(len, COURSES.values())), 53)
        self.assertEqual({**E.HARD}, {**E.MACRO, **E.MICRO})

    def test_a_screen_fits_a_phone(self):
        for skill, screens in ALL.items():
            self.assertTrue(2 <= len(screens) <= 3, skill)
            for s in screens:
                with self.subTest(skill=skill, title=s["title"]):
                    self.assertLessEqual(len(s["title"]), 45)
                    self.assertTrue(60 <= len(s["body"]) <= 320, len(s["body"]))
                    self.assertTrue(2 <= len(s["key_points"]) <= 4)
                    for k in s["key_points"]:
                        self.assertLessEqual(len(k), 130, k)
                    self.assertLessEqual(len(s.get("worked_example", "")), 520)

    def test_plan_first_then_an_example_in_steps(self):
        for skill, screens in ALL.items():
            with self.subTest(skill=skill):
                self.assertTrue(screens[0]["title"].startswith("Plan: "))
                self.assertNotIn("worked_example", screens[0])
                self.assertTrue(screens[1]["title"].startswith("Worked example: "))
                for s in screens:
                    if "worked_example" not in s:
                        continue
                    lead, found, check = split_steps(s["worked_example"])
                    self.assertGreaterEqual(len(found), 3)
                    self.assertEqual(list(found), list(range(1, len(found) + 1)))
                    self.assertTrue(check and s["worked_example"].split("\n")[-1].startswith("Check: "))
                    if s is screens[1]:
                        self.assertEqual(lead, "", "the problem belongs in the body")

    def test_nothing_is_said_twice(self):
        for part in ("title", "body", "worked_example"):
            seen = [s[part] for screens in ALL.values() for s in screens if part in s]
            self.assertEqual(len(seen), len(set(seen)), part)
        points = [k for screens in ALL.values() for s in screens for k in s["key_points"]]
        self.assertEqual(len(points), len(set(points)))

    def test_the_lesson_schema_and_the_five_screens(self):
        """With the card's first screen and the screen other modules add, a lesson stays within the schema."""
        from jsonschema import Draft7Validator
        schema = json.loads((helpers.ROOT / "content" / "schemas" / "lesson.schema.json").read_text(encoding="utf-8"))
        check = Draft7Validator(schema["properties"]["teaching_card"])
        card = {"title": "Title", "body": "A body that is long enough to pass.", "key_points": ["one of", "two of"]}
        for exam in COURSES:
            ap_data.load()
        for skill, screens in ALL.items():
            added = [{"title": t, "body": b, "key_points": list(p)} for t, b, p in ([ap_data.SCREENS[skill]] if skill in ap_data.SCREENS else [])]
            tier = hard_lessons.for_tier({**card, "screens": [card, card]}, skill, "hard", ALL, added)
            with self.subTest(skill=skill):
                self.assertEqual(tier["screens"][1:1 + len(screens)], screens)
                self.assertEqual([e.message for e in check.iter_errors(tier)], [])


class NumberTests(unittest.TestCase):
    def test_every_example_has_a_solution(self):
        want = {(k, i) for k, screens in ALL.items() for i, s in enumerate(screens) if "worked_example" in s}
        self.assertEqual(want, {(k, i) for k, v in SOLVE.items() for i in v})

    def test_every_number_in_every_step(self):
        checked = 0
        for skill, table in SOLVE.items():
            for i, solve in table.items():
                s = ALL[skill][i]
                lead, found, check = split_steps(s["worked_example"])
                problem = lead or s["body"]
                if solve is None:
                    self.assertEqual(nums(" ".join([*found.values(), check])), [], skill)
                    continue
                with self.subTest(skill=skill, solving=i):
                    want = {}
                    want = solve(nums(problem if skill == "csp_programming" else problem.split("\n\n")[0]), s["body"])
                given = {v for v in nums(problem)}
                known = given | {abs(float(v)) for vs in want.values() for v in flat_values(vs)}
                parts = {**found, "check": check}
                for step, values in want.items():
                    for v in values:
                        with self.subTest(skill=skill, step=step, value=v):
                            self.assertTrue(shows_run(parts[step], v) if isinstance(v, tuple) else shows(parts[step], v), parts[step])
                            checked += 1
                for step, text in parts.items():
                    for v, d, shown in tokens(text):
                        with self.subTest(skill=skill, step=step, printed=shown):
                            self.assertTrue(any(abs(v - k) <= 0.5 * 10 ** -d + 1e-9 for k in known), text)
        self.assertGreater(checked, 450)

    def test_every_equation_as_printed(self):
        """Any "arithmetic = number" in a screen is true to the decimals it shows."""
        checked = 0
        for skill, screens in ALL.items():
            for s in screens:
                for text in (s["body"].split("\n\n")[0], *s["key_points"], *s.get("worked_example", "").split("\n")):
                    for left, right in equations(text):
                        a, b = evaluate(left), evaluate(right)
                        if a is None or b is None:
                            continue
                        d = len(right.strip("$−%").replace(",", "").partition(".")[2])
                        with self.subTest(skill=skill, left=left, right=right):
                            self.assertTrue(any(abs(x - b) <= 0.5 * 10 ** -d + 1e-9 for x in (a, 100 * a)), text)
                            checked += 1
        self.assertGreater(checked, 110)

    def test_numbers_outside_the_examples(self):
        has = lambda skill, text: self.assertTrue(any(text in part for s in ALL[skill] for part in (s["body"], *s["key_points"])), text)
        has("mac_assets", "at $1,000 it returns 5%, and at $1,250 only 4%")
        self.assertEqual((50 / 1000, 50 / 1250), (0.05, 0.04))
        has("mac_monetary", "Money up 8%, velocity steady, real output up 2%: prices rise about 6%")
        self.assertAlmostEqual(100 * (1.08 / 1.02 - 1), 6, delta=0.5)
        has("mac_monetary", "2,000 ÷ 400 = 5")
        has("mic_failure", "The poorest 60% receive 40% of income: the richest 40% receive the other 60%")
        has("csp_programming", "17 MOD 5 is 2, and 3 MOD 5 is 3")
        self.assertEqual((17 % 5, 3 % 5), (2, 3))
        chance = lambda lo, hi, test: sum(map(test, range(lo, hi + 1))) / (hi - lo + 1)
        has("csp_programming", "RANDOM(1, 5) ≤ 2 is true for 1 and 2: 2 of 5 values, or 40%")
        has("csp_programming", "RANDOM(0, 5) has 6 values, because 0 counts. The same test is then true for 3 of 6")
        has("csp_programming", "RANDOM(1, 5) < 2 is true for 1 alone: 20%")
        self.assertEqual((chance(1, 5, lambda v: v <= 2), chance(0, 5, lambda v: v <= 2), chance(1, 5, lambda v: v < 2)), (0.4, 0.5, 0.2))
        has("csp_binary", "2, 4, 8, 16, 32, 64, 128, 256, 512, 1024")
        self.assertEqual([2 ** k for k in range(1, 11)], [2, 4, 8, 16, 32, 64, 128, 256, 512, 1024])
        has("csp_binary", "8 codes fit in 3 bits, but 9 codes need 4")
        self.assertTrue(2 ** 3 == 8 < 9 <= 2 ** 4)
        has("csp_tracing", "40, 20, 10, 5 is four values but three halvings")
        has("csp_algorithms", "1,000 sorted items take at most 10 looks, because 2^10 is 1,024")
        left, looks = 1000, 0
        while left:
            left, looks = left // 2, looks + 1
        self.assertEqual(looks, 10)

    def test_statements_about_statistics(self):
        """The rules in the plans, tried on data."""
        data = [3, 5, 6, 9, 12]
        m, sd = statistics.mean(data), statistics.stdev
        self.assertLess(sd([*data, m]), sd(data))
        self.assertGreater(sd([*data, m + 20]), sd(data))
        curve = [(x, x * x) for x in range(-4, 5)]
        self.assertAlmostEqual(statistics.correlation(*zip(*curve)), 0)
        # a line whose slope is too small leaves residuals that climb
        left = [(3 * x + 1) - (2 * x + 5) for x in range(9)]
        self.assertEqual(left, sorted(left))
        # equal rises in spending and taxes raise output by the same amount
        for mpc in (0.5, 0.75, 0.9):
            self.assertAlmostEqual(1 / (1 - mpc) - mpc / (1 - mpc), 1)


class BankTests(unittest.TestCase):
    """No worked example is a question the student is about to answer."""

    def questions(self, exam):
        for path in sorted((helpers.ROOT / "content" / "exams" / exam / "questions").rglob("*.json")):
            found = json.loads(path.read_text(encoding="utf-8"))
            yield from found if isinstance(found, list) else found.get("questions", [])

    def test_no_example_is_a_question(self):
        words = lambda t: re.findall(r"[\w.]+", t.lower())
        shingles = lambda t: {tuple(w[i:i + 5]) for w in [words(t)] for i in range(len(w) - 4)}
        flat = lambda t: re.sub(r"\s+", "", t)
        telling = lambda t: frozenset(v for v in nums(t) if v >= 10 or v % 1)      # small whole numbers recur everywhere
        for exam, hard in COURSES.items():
            bank = []
            for q in self.questions(exam):
                stim = q.get("stimulus") or {}
                rows = (stim.get("table") or {}).get("rows", [])
                text = " ".join([q["prompt"], str(stim.get("text", "")), " ".join(str(c) for r in rows for c in r)])
                bank.append((q["question_id"], shingles(text), telling(text), flat(str(stim.get("text", "")))))
            self.assertGreater(len(bank), 500, exam)
            for skill, screens in hard.items():
                for i in SOLVE[skill]:
                    s = screens[i]
                    lead = split_steps(s["worked_example"])[0]
                    problem = lead or s["body"]
                    mine, numbers = shingles(problem), telling(problem)
                    listing = flat(problem.split("\n\n")[1]) if "\n\n" in problem else None
                    for qid, theirs, given, program in bank:
                        shared = len(mine & theirs) / len(mine)
                        with self.subTest(skill=skill, question=qid) if shared >= 0.4 else self.subTest():
                            self.assertLess(shared, 0.4)
                        if len(numbers) >= 3:
                            self.assertFalse(numbers == given, (skill, qid))
                        if listing:
                            self.assertNotEqual(listing, program, (skill, qid))


if __name__ == "__main__":
    unittest.main()
