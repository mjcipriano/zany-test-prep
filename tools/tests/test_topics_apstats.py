"""The AP Statistics questions by topic (topics_apstats*.py), solved again.

Every computed family is answered from what the student sees, the prompt, the table and the text of
the figure, by code that shares nothing with the family. The numbers in the hand-written sets are
worked out from the source of the set.

Run from the repo root:  python3 -m unittest tools.tests.test_topics_apstats
"""
from __future__ import annotations

import itertools
import math
import random
import re
import statistics
import unittest
from fractions import Fraction as F

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from tools.tests.test_stats_gen import NUM, N, Q as Printed, binom, near, nums, phi, t_cut
from content_gen import ap_core, registry, topics_apstats, topics_apstats_inference, topics_apstats_sets, util

DRAWS = 60
RULE_Z = {80: 1.282, 90: 1.645, 95: 1.96, 99: 2.576}


class Q(Printed):
    def __init__(self, body):
        super().__init__(body)
        self.alt = ((body.get("stimulus") or {}).get("figure") or {}).get("alt", "").replace("−", "-")

    def fraction(self, value):
        return next(o for o in self.o if (F(o) if "/" in o or o.isdigit() else None) == value)


def grid(q, verdict, reason):
    """The option with this verdict and this reason."""
    hit = [o for o in q.o if o.startswith(verdict) and reason in o]
    assert len(hit) == 1, (verdict, reason, q.o)
    return hit[0]


# ------------------------------------------------------------------ Unit 1

def variable_kinds(q, d):
    kinds = {v: k for row in topics_apstats.RECORDS for k, v in zip(("cat", "disc", "cont", "code", "cont"), row[3:])}
    of = lambda text: next(k for v, k in kinds.items() if v.lower().startswith(text.lower()))
    if "observational unit" in q.p:
        return next(o for o in q.o if re.match(r"An? ", o))                    # one of the units, not all of them or a variable
    if "Which statement" in q.p:
        return next(o for o in q.o if (m := re.match(r"(.*) is (quantitative|categorical), and (.*) is (quantitative|categorical)$", o))
                    and all((of(v) in ("disc", "cont")) == (w == "quantitative") for v, w in ((m[1], m[2]), (m[3], m[4]))))
    want = "cont" if "continuous" in q.p else "disc" if "discrete" in q.p else "code" if "digits" in q.p else "cat"
    hit = [o for o in q.o if of(o) == want]
    assert len(hit) == 1, (q.p, q.o)
    assert all(o.lower() in q.p.lower() for o in q.o), (q.p, q.o)              # no option that the list in the stem does not name
    return hit[0]


def category_table(q, d):
    if d == "hard":
        cols = {r[0]: [N(v) for v in r[1:]] for r in q.rows}
        assert all(sum(cols[k][i] for k in cols if k != "Total") == cols["Total"][i] for i in (0, 1))
        share = lambda k, i: cols[k][i] / cols["Total"][i]
        good = []
        for o in q.o:
            m = re.match(r"“(.+)” makes up a greater share of the \w+ in the (.+) column than in the (.+) column", o)
            if m and share(m[1], q.heads.index(m[2]) - 1) > share(m[1], q.heads.index(m[3]) - 1):
                good.append(o)
        assert len(good) == 1, (q.rows, q.o)
        return good[0]
    n, name = nums(q.p.replace("the season", ""))[0], re.search(r"“(.+?)”", q.p)[1]
    if d == "easy":
        v = {r[0]: N(r[1]) for r in q.rows}
        assert sum(v.values()) == n
        return q.number(v[name] / n)
    return q.number(n * (1 - sum(N(r[1]) for r in q.rows if r[1] != "?")))


def bar_pie(q, d):
    name = re.search(r"“(.+?)”\?", q.p)
    if "pie chart" in q.p:
        parts = sorted(map(float, re.findall(r"([\d.]+)%", q.alt)))
        hit = [o for o in q.o if sorted(round(100 * v / sum(nums(o)), 1) for v in nums(o)) == parts]
        return hit[0] if len(hit) == 1 else None
    bars = {m[0].strip(): m[1] for m in re.findall(r"([^:;]+): ([^:;]+?)(?=;|\. These)", q.alt.replace("−", "-"))}
    if d == "easy":
        v = {k: N(x) for k, x in bars.items()}
        assert any(sum(v.values()) == x for x in nums(q.p)), q.p
        return q.number(v[name[1]] / sum(v.values()))
    if d == "medium":
        group, cat = re.findall(r"in the group “([^”]+)” are in the category “([^”]+)”", q.p)[0]
        size = float(re.search(rf"(\d+) in the group “{group}”", q.p)[1])
        share = float(re.search(rf"{group} ([\d.]+)", bars[cat])[1])
        return q.number(size * share)
    v = {k: N(x) for k, x in bars.items()}
    a, b = re.search(r"The bar for “(.+?)” is \w+(?: times)? as tall as the bar for “(.+?)”", q.p).groups()
    base = float(re.search(r"Vertical axis: [^,]+, (\d+) to", q.alt)[1])
    times = {"twice": 2, "three": 3, "four": 4}[re.search(r"” is (\w+)", q.p)[1]]
    assert base > 0 and abs((v[a] - base) / (v[b] - base) - times) < 1e-9 and v[a] / v[b] < times
    return q.pick("No: the counts are", f"starts at {base:g}, not at 0")


def stems(q, col=1):
    """The values in a stem-and-leaf plot, from its rows."""
    out = []
    for r in q.rows:
        stem = int(r[1 if len(r) == 3 else 0])
        cell = r[{1: 1, "left": 0, "right": 2}[col]].replace("\u2007", "").strip()
        if re.fullmatch(r"[\d ]+", cell):
            out += [10 * stem + int(x) for x in cell.split()]
    return sorted(out)


def quartiles(v):
    v, h = sorted(v), len(v) // 2
    return statistics.median(v[:h]), statistics.median(v[-h:])


def outliers(v):
    a, b = quartiles(v)
    return [x for x in v if x < a - 1.5 * (b - a) or x > b + 1.5 * (b - a)]


def stemplot(q, d):
    v = stems(q)
    assert len(v) == max(nums(re.search(r"plot shows (.*?)\.", q.p)[1])), q.p
    if d == "easy":
        return q.number(sum(x >= q.get(r"are # or more")[0] for x in v))
    if d == "medium":
        return q.number(statistics.median(v))
    assert quartiles(v) == tuple(q.get(r"quartiles are # and #\.")), (v, q.p)
    out = outliers(v)
    return next(o for o in q.o if o == {0: "None of them", 1: f"Only {out[0] if out else ''}", 2: f"Both {out[0] if out else ''} and {out[-1] if out else ''}"}[len(out)])


def histogram(v, start, width, bars):
    return [sum(start + i * width <= x < start + (i + 1) * width for x in v) for i in range(bars)]


def hist_build(q, d):
    if d == "hard":
        bars = [int(x) for x in re.findall(r"\d+ to \d+: (\d+)", q.alt)]
        assert sum(bars) == nums(q.p)[0], q.p
        return next(o for o in q.o if nums(o) == [a + b for a, b in zip(bars[::2], bars[1::2])])
    v = nums(q.p.split("in order: ")[1].split(". A hist")[0])
    assert v == sorted(v) and len(v) == nums(q.p)[0]
    w, start = q.get(r"width # that start at #\.")
    if d == "easy":
        a, b = q.get(r"the bar from # to #,")
        return q.number(sum(a <= x < b for x in v))
    want = histogram(v, start, w, len(nums(q.key)))
    assert sum(want) == len(v)
    return next(o for o in q.o if nums(o) == want)


def dots(q):
    """The values of a dot plot, from its description."""
    return sorted(x for n, x in re.findall(r"(\d+) dots? at (-?\d+)", q.alt) for x in [int(x)] * int(n))


def describe_dots(q, d):
    v = dots(q)
    assert not re.search(r"\d", q.p.split("that")[-1].split("Wh")[0]) or len(v) == nums(q.p)[0], q.p
    gaps = sorted(((b - a, a, b) for a, b in zip(v, v[1:])), reverse=True)
    if d == "easy":
        return next(o for o in q.o if nums(o) == [gaps[0][1], gaps[0][2]])
    med, mean = statistics.median(v), statistics.mean(v)
    third = sum((x - mean) ** 3 for x in v) / len(v) / statistics.pstdev(v) ** 3
    shape = "roughly symmetric" if abs(third) < 0.35 else "skewed to the right" if third > 0 else "skewed to the left"
    if d == "medium":
        got = [o for o in q.o if o.lower().startswith(shape) and f"median of {med:g} " in o]
        out = outliers(v)
        got = [o for o in got if ("no unusual" in o) == (not out)]
        assert len(got) == 1, (v, third, out, q.o)
        return got[0]
    if "Which measures" in q.p:
        return q.pick("The median and the interquartile range", "skewed") if shape.startswith("skewed") else q.pick("The mean and the standard deviation", "roughly symmetric")
    assert gaps[0][0] >= 5 and gaps[1][0] <= 2
    return q.pick("two clusters", f"gap from {gaps[0][1]} to {gaps[0][2]}")


def two_outlier_rules(q, d):
    if d == "medium":
        m, s = q.get(r"mean of # and a standard deviation of #\.")
        hit = [o for o in q.o if abs(N(o) - m) > 2 * s]
        assert len(hit) == 1
        return hit[0]
    m, s, a, b = map(N, q.rows[0])
    x = q.get(r"One of the values is #\.")[0]
    r = b - a
    return {(True, True): "By both rules", (True, False): "By the 1.5 × IQR rule only", (False, True): "By the 2 standard deviation rule only", (False, False): "By neither rule"}[
        x < a - 1.5 * r or x > b + 1.5 * r, abs(x - m) > 2 * s]


def box_shape(q, d):
    if d == "hard":
        v = nums(q.p.split("in order: ")[1].split(". A box")[0])
        out = outliers(v)
        assert v == sorted(v) and out, q.p
        inside = [x for x in v if x not in out]
        return next(o for o in q.o if nums(o) == [inside[0], inside[-1]])
    lo, a, m, b, hi, out = map(float, re.search(r"minimum (\d+), first quartile (\d+), median (\d+), third quartile (\d+), maximum (\d+), an outlier at (\d+)", q.alt).groups())
    assert (out < a - 1.5 * (b - a) or out > b + 1.5 * (b - a)) and a - 1.5 * (b - a) <= lo and hi <= b + 1.5 * (b - a), q.alt
    if d == "easy":
        return q.number(lo if "smallest" in q.p else hi)
    right = out > hi
    assert right == (hi - m > m - lo)
    return q.pick(f"The mean is {'greater' if right else 'less'} than the median", f"the outlier are on the side of the {'large' if right else 'small'} values")


def compare_stems(q, d):
    left, right = stems(q, "left"), stems(q, "right")
    assert len(left) == len(right) == 11
    names = {q.heads[0]: left, q.heads[2]: right}
    med = {k: statistics.median(v) for k, v in names.items()}
    if d == "easy":
        g, cut = re.search(r"for (.+?) are (\d+) or more", q.p).groups()
        return q.number(sum(x >= int(cut) for x in names[g]))
    if d == "medium":
        a, b = re.search(r"the median for (.+?) than the median for (.+?)\?", q.p).groups()
        return q.number(med[a] - med[b])
    iqr = {k: quartiles(v)[1] - quartiles(v)[0] for k, v in names.items()}
    rng = {k: max(v) - min(v) for k, v in names.items()}
    top = max(iqr, key=iqr.get)
    assert top == max(rng, key=rng.get), "the two measures of spread disagree"
    return q.pick(f"The median is greater for {max(med, key=med.get)},", f"vary more for {top}.")


def design_parts(q, d):
    if d != "hard":
        return None
    n = nums(q.p)[0]
    parts = re.findall(r"is ([^:.]+): (.+?)\.", q.p)
    size = [len(re.split(r", | or ", p[1])) for p in parts[:2]]
    return q.number(n / (size[0] * size[1]))


# ------------------------------------------------------------------ Unit 2

def shares(q):
    """{group: (width, {category: height})}"""
    out = {}
    for name, width, rest in re.findall(r"(?:^|; )([^:;(]+?)(?: \((\d+)% of all[^)]*\))?: ([^;]+?)(?=;|\. These)", q.alt):
        out[name] = (float(width or 0), {m[0].strip(" ,"): float(m[1]) for m in re.findall(r"([^%\d]+) (\d+)%", rest)})
        assert sum(out[name][1].values()) == 100, q.alt
    return out


def two_way_graph(q, d):
    s = shares(q)
    if d == "medium":
        a, b = [v[1] for v in s.values()]
        return grid(q, "There is no association" if a == b else "There is an association", "the same share of both bars" if a == b else "different shares of the two bars")
    if d == "easy":
        g, c = re.search(r"in the group “(.+?)” are in the category “(.+?)”", q.p).groups()
        return q.number(s[g][1][c])
    assert sum(v[0] for v in s.values()) == 100
    m = re.search(r"in the group “(.+?)” and in the category “(.+?)”", q.p)
    if m:
        return q.number(s[m[1]][0] * s[m[1]][1][m[2]] / 10000)
    c = re.search(r"in the category “(.+?)”", q.key)[1]
    more = max(s, key=lambda g: s[g][1][c])
    whole = max(s, key=lambda g: s[g][0] * s[g][1][c])
    return next(o for o in q.o if o.startswith(f"A greater share of the group “{more}”") and f"in that category are from “{whole}”" in o)


def simulate(q, d):
    if d == "easy":
        n, k = q.get(r"simulates # sets of #")
        v = {int(r[0]): N(r[1]) for r in q.rows}
        assert sum(v.values()) == n and set(v) == set(range(int(k) + 1))
        cut = q.get(r"at least #")[0]
        return q.number(sum(c for x, c in v.items() if x >= cut) / n)
    if d == "medium":
        p = q.get(r"#%")[0] / 100
        size = 10 if "one digit" in q.p.lower() else 100
        good = []
        for o in q.o:
            m = re.match(r"Let (\d+) to (\d+) stand for (.+?) and (\d+) (?:to|and) (\d+) for", o)
            m = m or re.match(r"Let (0) and (1) stand for (.+?) and (\d) to (9) for", o) or re.match(r"Let (0)( )stand for (.+?) and (1) to (9) for", o)
            if not m:                                               # even digits (one half), or a choice that skips 0
                assert p != 0.5 and ("even digits" in o or "skip 0" in o), o
                continue
            a, b, c, e = int(m[1]), int(m[2]) if m[2].strip() else 0, int(m[4]), int(m[5])
            used = b - a + 1 + e - c + 1
            if abs((b - a + 1) / used - p) < 1e-9 and used == size and a == 0:
                good.append(o)
        assert len(good) == 1, (q.p, q.o)
        return good[0]
    if "law of large numbers" in q.p:
        return q.pick(f"The trials are independent, so the probability is still {re.search(r'greater than (1/[0-9])', q.p)[1]}")
    p = 0.2 if "one fifth" in q.p else 0.5
    a, b = map(int, q.get(r"# times in one game and # times in another"))
    way = re.search(r"that (between (\d+)% and (\d+)%|more than (\d+)%)", q.p)
    ok = (lambda n: lambda x: float(way[2]) / 100 <= x / n <= float(way[3]) / 100) if way[2] else (lambda n: lambda x: x / n > float(way[4]) / 100)
    chance = {n: math.fsum(math.exp(math.lgamma(n + 1) - math.lgamma(x + 1) - math.lgamma(n - x + 1) + x * math.log(p) + (n - x) * math.log(1 - p)) for x in range(n + 1) if ok(n)(x)) for n in (a, b)}
    return q.pick(f"In the game with {max(chance, key=chance.get)} ", "fewer trials")


EVENTS = {"both numbers are greater than #": lambda a, b, k: min(a, b) > k, "at least one of the numbers is #": lambda a, b, k: k in (a, b), "the sum of the two numbers is at least #": lambda a, b, k: a + b >= k,
          "the sum of the two numbers is at most #": lambda a, b, k: a + b <= k, "the sum of the two numbers is #": lambda a, b, k: a + b == k, "the two numbers are different": lambda a, b, k: a != b, "the two numbers differ by #": lambda a, b, k: abs(a - b) == k,
          "the product of the two numbers is odd": lambda a, b, k: a * b % 2 == 1, "neither number is greater than #": lambda a, b, k: max(a, b) <= k, "neither number is a #": lambda a, b, k: k not in (a, b),
          "the two numbers are the same": lambda a, b, k: a == b}


def sample_space(q, d):
    if d == "easy":
        n = int(q.get(r"from 1 to #,")[0])
        what, k = re.search(r"that its number is (at least|at most|greater than|less than|a multiple of|not a multiple of) (\d+)\?", q.p).groups()
        k = int(k)
        ok = {"at least": lambda x: x >= k, "at most": lambda x: x <= k, "greater than": lambda x: x > k, "less than": lambda x: x < k, "a multiple of": lambda x: x % k == 0, "not a multiple of": lambda x: x % k != 0}[what]
        return q.fraction(F(sum(ok(x) for x in range(1, n + 1)), n))
    if d == "medium":
        for text, ok in EVENTS.items():
            m = re.search("that " + text.replace("#", r"(\d+)") + r"\?", q.p)
            if m:
                k = int(m[1]) if m.groups() else None
                return q.fraction(F(sum(ok(a, b, k) for a, b in itertools.product(range(1, 7), repeat=2)), 36))
    raise AssertionError(q.p)


def exclusive(q, d):
    if d == "easy":
        return None
    if d == "medium":
        a, b = q.get(r"is #, and the probability that .*? is #\.")
        return q.number(1 - a - b if "neither" in q.p else a + b)
    a, b, u = q.get(r"P\(A\) = #, P\(B\) = # and P\(A or B\) = #\.")
    both = round(a + b - u, 6)
    ex, ind = both == 0, abs(both - a * b) < 1e-9
    return next(o for o in q.o if o == {(True, False): "Mutually exclusive, but not independent", (False, True): "Independent, but not mutually exclusive", (False, False): "Neither mutually exclusive nor independent"}[ex, ind])


def cumulative(q, d):
    c = {int(x): N(p) for x, p in zip(q.heads[1:], q.rows[0][1:])}
    p = {x: c[x] - c.get(x - 1, 0) for x in c}
    assert min(p.values()) > 0 and abs(max(c.values()) - 1) < 1e-9
    if "is greater than" in q.p:
        k = q.get(r"is greater than #\?")[0]
        return q.number(sum(v for x, v in p.items() if x > k))
    if "is at least" in q.p:
        k = q.get(r"is at least #\?")[0]
        return q.number(sum(v for x, v in p.items() if x >= k))
    if d == "medium":
        return q.number(p[int(q.get(r"P\(X = #\)")[0])])
    if "the mean of X" in q.p:
        return q.number(sum(x * v for x, v in p.items()))
    a, op, b = re.search(r"P\((\d) < X (≤|<) (\d)\)", q.p).groups()
    return q.number(sum(v for x, v in p.items() if int(a) < x and (x <= int(b) if op == "≤" else x < int(b))))


def build_distribution(q, d):
    if d == "easy":
        ok = [o for o in q.o if (v := [N(x) for x in re.findall(r"= (−?[\d.]+)", o)]) and min(v) >= 0 and abs(sum(v) - 1) < 1e-9 and len(v) == 4]
        assert len(ok) == 1, q.o
        return ok[0]
    if d == "medium":
        n, a = map(int, re.search(r"has (\d+) equal parts, and (\d+) of them", q.p).groups())
        k = int(q.get(r"P\(X = #\)")[0])
        parts = [i < a for i in range(n)]
        return q.fraction(F(sum(x + y == k for x, y in itertools.product(parts, repeat=2)), n * n))
    r, b = map(int, re.search(r"holds (\d+) \w+ and (\d+) \w+", q.p).groups())
    box = [1] * r + [0] * b
    pairs = [x + y for x, y in itertools.permutations(box, 2)]
    if "mean" in q.p:
        return q.fraction(F(sum(pairs), len(pairs)))
    return q.fraction(F(pairs.count(1), len(pairs)))


def normal_extremes(q, d):
    if "Who did better" in q.p:
        who1, pc, who2, m2, s2, x = re.search(r"(\w+) scored at the (\d+)\w\w percentile.*?(\w+) scored (?=[\d.]+ on Test B)()()([\d.]+) on", q.p).groups()
        m2, s2 = q.get(r"Test B has a mean of # and a standard deviation of #")
        z = (float(x) - m2) / s2
        assert abs(100 * phi(z) - int(pc)) > 2
        best = who2 if 100 * phi(z) > int(pc) else who1
        return next(o for o in q.o if re.match(rf"{best}, who is at the (\d+)\w\w percentile against", o) and nums(o)[0] == max(round(100 * phi(z)), int(pc)))
    m, s = q.get(r"mean of # .*? and a standard deviation of #")
    for z, p in re.findall(r"P\(Z < ([\d.]+)\) = ([\d.]+)", q.p):
        assert abs(phi(float(z)) - float(p)) < 0.0005, q.p
    if d == "medium":
        tail, side = q.get(r"the \w+ #% from the rest")[0] / 100, re.search(r"separates the (\w+) ", q.p)[1]
        z = max(float(z) for z, p in re.findall(r"P\(Z < ([\d.]+)\) = ([\d.]+)", q.p) if abs(float(p) - (1 - tail)) < 1e-9)
        return q.number(m + z * s * (1 if side in ("longest", "heaviest", "highest", "largest") else -1))
    mid = q.get(r"middle #%")[0] / 100
    z = next(float(z) for z, p in re.findall(r"P\(Z < ([\d.]+)\) = ([\d.]+)", q.p) if abs(float(p) - (1 + mid) / 2) < 1e-9)
    return next(o for o in q.o if max(abs(a - b) for a, b in zip(nums(o), (m - z * s, m + z * s))) < 0.051)


def randomization(q, d):
    v, seen = dots(q), q.get(r"is # greater with")[0]
    assert len(v) == q.get(r"at random # times")[0] and abs(statistics.mean(v)) <= 0.4, (q.p, v)
    k = sum(x >= seen for x in v)
    if d == "easy":
        return q.pick("made by chance alone") if "centered near 0" in q.p else q.pick("after one random reassignment")
    if d == "medium":
        return q.number(k / len(v))
    return next(o for o in q.o if o.startswith("There is convincing" if k / len(v) < 0.05 else "There is not convincing") and f"came up in {'only ' if k / len(v) < 0.05 else ''}{k} " in o)


# ------------------------------------------------------------------ Unit 3

def estimators(q, d):
    rows = {r[0]: (N(r[1]), N(r[2])) for r in q.rows}
    if d == "hard":
        assert rows["Largest number"][0] < rows["Twice the mean, minus 1"][0] == nums(q.caption)[-1] and rows["Largest number"][1] < rows["Twice the mean, minus 1"][1]
        return q.pick("The largest number varies less, but it is biased", "too low")
    true = q.get(r"known mean of #\.")[0]
    fair = {k: v[1] for k, v in rows.items() if v[0] == true}
    assert len(fair) == (1 if d == "easy" else 2)
    return min(fair, key=fair.get)


def sets_of(q):
    """The four counts a condition can look at, for one sample."""


def phat_dist(q, d):
    if d == "easy":
        p, n = q.get(r"In fact #% of all .*? samples of # of them")
        p /= 100
        return next(o for o in q.o if max(abs(a - b) for a, b in zip(nums(o), (p, math.sqrt(p * (1 - p) / n)))) < 6e-6)
    if d == "medium":
        if "10% condition" not in q.p:
            p, sd = q.get(r"In fact #% .*? standard deviation of #\.")
            return q.pick(f"typically differs from {p / 100:g} by about {sd:g}")
        n, size, p = q.get(r"sample of # is taken without replacement from the # .*?, of whom #%")
        ten, normal = 10 * n <= size, min(n * p, n * (100 - p)) >= 1000
        return next(o for o in q.o if o == {(True, True): "Both conditions are met", (False, False): "Neither condition is met", (True, False): "The normality condition is not met, but the 10% condition is",
                                            (False, True): "The 10% condition is not met, but the normality condition is"}[ten, normal])
    p, n = q.get(r"In fact #% .*? sample of # of them")
    p /= 100
    side, c = re.search(rf"is (greater|less) than ({NUM})\?", q.p).groups()
    z = (N(c) - p) / math.sqrt(p * (1 - p) / n)
    given = q.get(r"P\(Z < #\) = #")
    assert abs(abs(z) - given[0]) < 0.006 and abs(phi(given[0]) - given[1]) < 6e-5, q.p
    return near(q, 1 - phi(z) if side == "greater" else phi(z), 2.5e-3 if min(phi(z), 1 - phi(z)) > 0.02 else 3e-4)


def prop_interval_conditions(q, d):
    if "choosing whoever" in q.p or "at the county fair" in q.p:
        return next(o for o in q.o if o == "The randomization condition is not met")
    size, n, x = q.get(r"There are # .*? sample of # of them .*?, and # say")
    low, big = min(x, n - x) < 10, 10 * n > size
    assert low + big <= 1
    return next(o for o in q.o if o == ("The normality condition is not met" if low else "The 10% condition is not met" if big else "All of the conditions are met"))


def many_intervals(q, d):
    if d == "hard":
        k, level = q.get(r"project, # students .*? an? #% confidence")
        miss = "not to contain" in q.p
        return q.number(k * ((100 - level) if miss else level) / 100)
    level = q.get(r"an? #% confidence")[0]
    missed = re.search(r"cross it except numbers? ([\d, ]+)", q.alt)
    hit = 20 - (len(missed[1].strip(" ,").split(",")) if missed else 0)
    if d == "easy":
        return q.number(100 * hit / 20)
    assert q.get(r"Here # of the 20")[0] == hit
    return q.pick(f"About {level:g}%", "in the long run")


def name_parameter(q, d):
    up = re.search(r"true figure is (higher|lower|different)", q.p)[1]
    p, n = q.get(r"says that #% .*? sample of # of them")
    if d == "easy":
        return q.pick("The proportion of all ", without=("who were asked",))
    return q.pick(f"H₀: p = {p / 100:g}; Hₐ: p {dict(higher='>', lower='<', different='≠')[up]} {p / 100:g}, where p is the proportion of all ")


def prop_test_conditions(q, d):
    n, size, p, x = q.get(r"sample of # of the # .*? H₀: p = #, .*? In the sample, # do")
    a, b = round(n * p), round(n * (1 - p))
    assert 10 * n <= size
    if d == "medium":
        return q.pick(f"{a} and {b}, the counts expected if H₀ is true")
    ok = min(a, b) >= 10
    assert ok != (min(x, n - x) >= 10), "the observed counts would lead to the same answer"
    return q.pick("Yes" if ok else "No", f"the expected counts are {a} and {b}")


def tail_p(q, d):
    way, z = re.search(rf"Hₐ: p ([<>≠]) .*? statistic is z = ({NUM})\. ", q.p).groups()
    z = N(z)
    given = q.get(r"P\(Z < #\) = #")
    assert given[0] == abs(z) and abs(phi(abs(z)) - given[1]) < 6e-5
    return near(q, {"<": phi(z), ">": 1 - phi(z), "≠": 2 * (1 - phi(abs(z)))}[way], 1.3e-4)


def diff_phat_dist(q, d):
    p1, p2, n1, n2 = q.get(r"In fact #% of all .*? and #% of all .*? samples of # .*? and # .*? are taken")
    p1, p2 = p1 / 100, p2 / 100
    if d == "easy":
        return q.number(p1 - p2)
    if d == "medium":
        return q.number(math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2))
    if "approximately normal?" in q.p:
        low = min(n1 * p1, n1 * (1 - p1), n2 * p2, n2 * (1 - p2))
        return grid(q, "Yes" if low >= 10 - 1e-9 else "No", f"expected counts is {round(low, 6):g}.")
    side, c = re.search(rf"is (greater|less|more) than ({NUM})\?", q.p).groups()
    z = (N(c) - (p1 - p2)) / math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    g = q.get(r"P\(Z < #\) = #")
    assert abs(abs(z) - g[0]) < 0.011 and abs(phi(g[0]) - g[1]) < 6e-5, (q.p, z)
    return near(q, 1 - g[1] if (side == "less") == (z < 0) else g[1], 6e-5)          # with the area as it is given


def two_prop_ci(q, d):
    if d == "hard":
        return q.pick("The treatments were assigned at random" if "chance decides" in q.p else "each is at most 10% of its population", "at least 10 successes and 10 failures")
    x1, n1, x2, n2 = q.get(r"samples, # of # .*? and # of #")
    a, b = x1 / n1, x2 / n2
    z, se = q.get(r"z\* = #, and the standard error is #\)")
    level = q.get(r"the #% confidence")[0]
    assert abs(z - RULE_Z[level]) < 0.0011 and abs(se - math.sqrt(a * (1 - a) / n1 + b * (1 - b) / n2)) < 6e-5 and min(x1, x2, n1 - x1, n2 - x2) >= 10
    return next(o for o in q.o if max(abs(u - v) for u, v in zip(nums(o), (a - b - z * se, a - b + z * se))) < 0.0011)


def from_interval(q, d, claim=None):
    """Answers that follow from the two ends of a printed interval."""
    lo, hi = q.get(r"\) is # to #")
    if d == "easy":
        return grid(q, "No" if lo < 0 < hi else "Yes", "0 is in the interval" if lo < 0 < hi else "0 is not in the interval")
    if d == "hard":
        c = q.get(claim)[0]
        assert (lo + hi) / 2 != c
        return grid(q, "No" if lo <= c else "Yes", "some of the plausible values" if lo <= c else "every plausible value")


def diff_prop_meaning(q, d):
    if d == "medium":
        a, b = re.search(r"\((.+?) minus (.+?)\) is", q.p).groups()
        lo, hi = q.get(r"\) is # to #")
        return q.pick("% confident that the proportion", f"higher among all {a} than among all {b}") if lo > 0 else q.pick(f"among all {b} than among all {a}")
    return from_interval(q, d, r"more than # higher")


def two_prop_test_setup(q, d):
    if d == "easy":
        first, second = re.search(r"p₁ be the proportion of all (.+?) who .*? and p₂ the proportion of all (.+?)\.", q.p).groups()
        way, a, b = re.search(r"is (higher|lower|different) among (.+?) (?:than|and) among (.+?), and takes", q.p).groups()
        assert {a, b} == {first, second}, q.p
        s = {"different": "≠", "higher": ">", "lower": "<"}[way]
        if a != first:
            s = {">": "<", "<": ">", "≠": "≠"}[s]
        return next(o for o in q.o if o == f"H₀: p₁ = p₂; Hₐ: p₁ {s} p₂")
    n, n1, n2, x1, x2 = q.get(r"which of # .*? \(#\) and .*? \(#\)\. Of these, # with .*? and # with")
    assert n1 + n2 == n
    p = (x1 + x2) / n
    if d == "medium":
        return q.number(n1 * p)
    low = min(n1 * p, n2 * p, n1 * (1 - p), n2 * (1 - p))
    seen = min(x1, x2, n1 - x1, n2 - x2)
    assert (low >= 10) != (seen >= 10)
    return grid(q, "Yes" if low >= 10 else "No", f"combined proportion is {math.floor(10 * low + 0.5 + 1e-7) / 10:g}.")


def two_prop_conclude(q, d):
    if d == "hard":
        g = q.get(r"in each group\. ")
        n, x1, x2 = q.get(r"# in each group\. # with .*? and # with")
        p = (x1 + x2) / (2 * n)
        z = (x1 - x2) / n / math.sqrt(2 * p * (1 - p) / n)
        return next(o for o in q.o if abs(nums(o)[0] - z) < 0.0051 and ("there is convincing" in o) == (z > 1.645))
    x1, n1, x2, n2 = q.get(r"samples, # of # .*? and # of #")
    pc = (x1 + x2) / (n1 + n2)
    pv = 1 - phi((x1 / n1 - x2 / n2) / math.sqrt(pc * (1 - pc) * (1 / n1 + 1 / n2)))
    said = q.get(r"P-value of #")[0]
    assert abs(pv - said) < 0.0055, (q.p, pv)
    if d == "easy":
        a = q.get(r"α = #")[0]
        return grid(q, "There is convincing" if said < a else "There is not convincing", f"because {said:g} is {'less' if said < a else 'greater'} than {a:g}")
    return q.pick("If the two population proportions were equal", "or more")


def chi_tail(x, df):
    """The area above x under a chi-square curve, by Simpson's rule."""
    if df == 1:
        return math.erfc(math.sqrt(x / 2))
    c = 1 / (2 ** (df / 2) * math.gamma(df / 2))
    f = lambda u: c * u ** (df / 2 - 1) * math.exp(-u / 2) if u else (c if df == 2 else 0)
    m, h = 2000, x / 2000
    return 1 - h / 3 * (f(0) + f(x) + sum((4 if i % 2 else 2) * f(i * h) for i in range(1, m)))


def chi_table(q, d):
    if d == "easy":
        return {"comes out as 0": "Every observed count equals its expected count", "degrees of freedom increase": "It becomes less skewed", "evidence against": "Only large values, in the right tail",
                "shape of a chi-square distribution with": "Skewed to the right, with no values below 0"}[next(k for k in ("comes out as 0", "degrees of freedom increase", "evidence against", "shape of a chi-square distribution with") if k in q.p)]
    for r in q.rows:
        for a, v in zip(q.heads[1:], r[1:]):
            assert abs(chi_tail(N(v), int(r[0])) - N(a)) < 0.0005, r
    r, c, x = q.get(r"\(# categories\) and .*? \(# categories\) gives χ² = #\.")
    df = int((r - 1) * (c - 1))
    p = chi_tail(x, df)
    if d == "hard":
        cut = next(x for x in q.rows if int(x[0]) == df)[2]
        return grid(q, "There is convincing" if p < 0.05 else "There is not convincing", f"than the critical value {cut}, with df = {df}")
    for o in q.o:
        v = nums(o)
        if (o.startswith("Less") and p < v[0]) or (o.startswith("Greater") and p > v[0]) or (o.startswith("Between") and v[0] < p < v[1]):
            return o


# ------------------------------------------------------------------ Unit 4

def paired_interval(q, d):
    if d == "easy":
        a, b = re.search(r"mean difference, (\w+) minus (\w+)\?", q.p).groups()
        i, j = [next(k for k, h in enumerate(q.heads) if h.lower() == w) for w in (a, b)]
        return q.number(statistics.mean(N(r[i]) - N(r[j]) for r in q.rows))
    n = q.get(r"The # differences")[0]
    m, s = q.get(r"have a mean of # \w+ and a standard deviation of #")
    t, df = q.get(r"t\* = # for # degrees")
    level = q.get(r"(?:the|a) #% confidence")[0]
    assert df == n - 1 and abs(t - t_cut(df, (100 - level) / 200)) < 0.0011, (q.p, t_cut(df, (100 - level) / 200))
    half = t * s / math.sqrt(n)
    return next(o for o in q.o if max(abs(u - v) for u, v in zip(nums(o), (m - half, m + half))) < 0.011)


def mean_interval_meaning(q, d):
    if d == "easy":
        a, b = q.get(r"is # to #")
        return q.pick("% confident that the mean", " of all the ", f"between {a} and {b} ")
    lo, hi = q.get(r"\) is # to #")
    if d == "medium":
        inside = lo < 0 < hi
        return q.pick("No, because 0 is between" if inside else "Yes, because 0 is not between")
    c = q.get(r"more than #")[0]
    return q.pick("No, because some of the plausible" if lo <= c else "Yes, because even the lowest plausible")


def diff_mean_dist(q, d):
    if d == "medium":
        n1, n2 = q.get(r"samples of # .*? and # ")
        ok = "Both populations are approximately normal" in q.p or min(n1, n2) >= 30
        return next(o for o in q.o if o.startswith("Yes" if ok else "Not necessarily") and "together" not in o)
    m1, s1, m2, s2, n1, n2 = q.get(r"has a mean of # .*?standard deviation of #\. .*? the mean is # and the standard deviation #\. Independent random samples of # .*? and # ")
    sd = math.sqrt(s1 ** 2 / n1 + s2 ** 2 / n2)
    if d == "easy":
        return next(o for o in q.o if max(abs(a - b) for a, b in zip(nums(o), (m1 - m2, sd))) < 0.0051)
    c = q.get(r"is more than #")[0]
    g = q.get(r"P\(Z < #\) = #")
    z = (c - (m1 - m2)) / sd
    assert abs(q.get(r"has a standard deviation of #")[-1] - sd) < 6e-4 or abs(nums(q.p.split("has a standard deviation of ")[-1])[0] - sd) < 6e-4
    assert abs(abs(z) - g[0]) < 0.0051 and abs(phi(g[0]) - g[1]) < 6e-4
    return near(q, 1 - g[1] if z > 0 else g[1], 6e-4)                 # with the area as it is given


def two_mean_interval(q, d):
    if d == "easy":
        n1, n2 = q.get(r" of # .*? and # ")
        hit = [o for o in q.o if min(n1, n2) - 1 <= N(o) <= n1 + n2 - 2]
        assert len(hit) == 1, (q.p, q.o)
        return hit[0]
    if d == "medium":
        n1, m1, s1, n2, m2, s2 = q.get(r"samples, # .*? of # \w+ \(s = #\), and # .*? of # \w+ \(s = #\)")
        t = q.get(r"t\* = #\)")[0]
        v1, v2 = s1 ** 2 / n1, s2 ** 2 / n2
        df = (v1 + v2) ** 2 / (v1 ** 2 / (n1 - 1) + v2 ** 2 / (n2 - 1))
        assert abs(t - t_cut(df, 0.025)) < 0.0015, (q.p, t_cut(df, 0.025))
        half = t * math.sqrt(v1 + v2)
        return next(o for o in q.o if max(abs(a - b) for a, b in zip(nums(o), (m1 - m2 - half, m1 - m2 + half))) < 0.011)
    if "none were chosen by chance" in q.p:
        return next(o for o in q.o if o == "The randomization condition is not met")
    n1, p1, n2, p2 = q.get(r" of # of # .*? of # of # ")
    big = 10 * n1 > p1 or 10 * n2 > p2
    bad = "with an outlier" in q.p and min(n1, n2) < 30 and re.search(rf"The sample of {min(n1, n2):g} is strongly skewed", q.p)
    assert not (big and bad)
    return next(o for o in q.o if o == ("The 10% condition is not met" if big else "The sample data condition is not met" if bad else "All of the conditions are met"))


def diff_mean_meaning(q, d):
    if d == "medium":
        a, b = re.search(r"\((.+?) minus (.+?)\) is", q.p).groups()
        return q.pick("% confident that the mean", f"of all {a} is", f"that of all {b}")
    return from_interval(q, d, r"more than # ")


def mean_test_setup(q, d):
    if d == "easy":
        first, second = re.search(r"differences, (\w+) minus (\w+)\.", q.p).groups()
        less = {"faster in the new shoes": ("new", "old"), "faster on the new keyboard": ("new", "old"), "less after the treatment": ("after", "before"), "more in silence": ("music", "silence")}
        lower = next((v for k, v in less.items() if k in q.p), None)
        assert lower, q.p
        return next(o for o in q.o if o == f"H₀: μ = 0; Hₐ: μ {'<' if first == lower[0] else '>'} 0")
    if d == "medium":
        if q.p.startswith("Chance splits"):
            n = q.get(r"two groups of #\.")[0]
            return q.pick("A two-sample t test", f"{n - 1:g} to {2 * n - 2:g} degrees")
        n = q.get(r"Each of # ")[0]
        return q.pick(f"A one-sample t test on the {n:g} differences, with {n - 1:g} degrees")
    bad = re.search(r"that the (.+?) are strongly skewed", q.p)[1]
    return q.pick("No, because the ", "differences are strongly skewed") if "differences" in bad else q.pick("Yes, because the", "differences show no strong skewness")


def t_tail(t, df):
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    m, h = 1000, t / 1000
    f = lambda u: c * (1 + u * u / df) ** (-(df + 1) / 2)
    return 0.5 - h / 3 * (f(0) + f(t) + sum((4 if i % 2 else 2) * f(i * h) for i in range(1, m)))


def mean_conclude(q, d):
    n, m = q.get(r"sample of # of .*? has a mean [a-z ]+ of #")
    mu = q.get(r"H₀: μ = #")[0]
    way = re.search(r"Hₐ: μ ([<>≠])", q.p)[1]
    if d == "hard":
        s = q.get(r"standard deviation is #")[0]
        df, cut = q.get(r"with # degrees of freedom is t = #\.")
        assert df == n - 1 and abs(abs(cut) - t_cut(df, 0.05)) < 0.0011
        t = (m - mu) / (s / math.sqrt(n))
        reject = t < cut if way == "<" else t > cut
        return next(o for o in q.o if abs(nums(o)[0] - t) < 0.0051 and ("there is convincing" in o) == reject)
    p = q.get(r"P-value of #")[0]
    if d == "easy":
        a = q.get(r"α = #")[0]
        return q.pick("There is convincing" if p < a else "There is not convincing", f"because the P-value, {p:g}, is {'less' if p < a else 'greater'} than {a:g}")
    return q.pick(f"If the population mean were {mu:g} ", "less" if way == "<" else "more")


def two_mean_test_setup(q, d):
    if d == "easy":
        a, b = re.search(r"of all (.+?) is (?:different from|greater than|less than) that of all (.+?), and takes", q.p).groups()
        way = re.search(r" is (different from|greater than|less than) that", q.p)[1]
        first = re.search(r"μ₁ be the mean for all (.+?) and μ₂", q.p)[1]
        assert first in (a, b)
        s = {"different from": "≠", "greater than": ">", "less than": "<"}[way]
        if first != a:
            s = {">": "<", "<": ">", "≠": "≠"}[s]
        return next(o for o in q.o if o == f"H₀: μ₁ = μ₂; Hₐ: μ₁ {s} μ₂")
    if d == "medium":
        return q.pick("two-sample z test for a difference between population proportions" if "two shares" in q.p else "chi-square test for homogeneity" if "low, medium or high" in q.p else "two-sample t test for a difference between population means")
    return q.pick("assigned at random" if "split at random" in q.p else "random and independent", "at least 30 values or shows no strong skewness")


def two_mean_conclude(q, d):
    n1, m1, s1, n2, m2, s2 = q.get(r"samples, # .*? of # \w+ \(s = #\), and # .*? of # \w+ \(s = #\)")
    v1, v2 = s1 ** 2 / n1, s2 ** 2 / n2
    df, t = (v1 + v2) ** 2 / (v1 ** 2 / (n1 - 1) + v2 ** 2 / (n2 - 1)), (m1 - m2) / math.sqrt(v1 + v2)
    if d == "hard":
        cut = nums(q.p.split("t = ")[-1])[0]
        assert q.get(r"smaller of n₁ − 1 and n₂ − 1, #,")[0] == min(n1, n2) - 1 and abs(cut - t_cut(min(n1, n2) - 1, 0.05)) < 0.0011, q.p
        assert (t > cut) == (t > t_cut(df, 0.05))                  # the exact degrees of freedom lead to the same decision
        return next(o for o in q.o if abs(nums(o)[0] - t) < 0.0051 and ("there is convincing" in o) == (t > cut))
    p = q.get(r"P-value of #")[0]
    assert (d == "medium" or abs(q.get(r"gives t = #")[0] - t) < 0.0051) and abs(p - t_tail(t, df)) < 0.0006, (q.p, t, t_tail(t, df))
    if d == "easy":
        a = q.get(r"α = #")[0]
        return grid(q, "There is convincing" if p < a else "There is not convincing", f"because {p:g} is {'less' if p < a else 'greater'} than {a:g}")
    return q.pick("If the two population means were equal", "or more")


# ------------------------------------------------------------------ Unit 5

def intercept_sense(q, d):
    line = next(x for x in topics_apstats_inference.INTERCEPTS if x[0] in q.p)
    lo, hi = q.get(r"from # to #")
    assert line[4] == (lo <= 0.05 * hi), "x = 0 makes sense only at or next to the data"
    return q.pick("Yes" if line[4] else "No", line[5])


def prediction_range(q, d):
    lo, hi = q.get(r"values from # to # ")
    inside = [o for o in q.o if lo <= nums(o)[0] <= hi]
    outside = [o for o in q.o if o not in inside]
    hit = outside if "extrapolation" in q.p else inside
    assert len(hit) == 1, (q.p, q.o)
    return hit[0]


# answered by reading: rows of situations, with a note for each option
IN_WORDS = {"bias_way", "bias_fix"}


def all_families():
    return [(fn, tuple(n) if isinstance(n, dict) else registry.DIFFICULTIES) for mod in (topics_apstats, topics_apstats_inference) for _, fn, n in mod.COURSE["apstats"]]


class SolverTests(unittest.TestCase):
    def setUp(self):
        util.set_option_count(4)

    def test_the_key_is_the_answer_worked_out_from_what_is_shown(self):
        for fn, tiers in all_families():
            if fn.__name__ in IN_WORDS:
                continue
            solve, draw = globals()[fn.__name__], ap_core.retrying(fn)
            for tier in tiers:
                with self.subTest(family=fn.__name__, tier=tier):
                    for i in range(DRAWS):
                        q = Q(draw(random.Random(f"{fn.__name__}{tier}{i}"), tier))
                        found = solve(q, tier)
                        if found is not None:
                            self.assertEqual(found, q.key, f"{q.p} {q.rows} {q.alt} {q.o}")

    def test_every_draw_is_valid_and_shows_no_long_fraction(self):
        for fn, tiers in all_families():
            for tier in tiers:
                with self.subTest(family=fn.__name__, tier=tier):
                    for i in range(20):
                        body = ap_core.retrying(fn)(random.Random(f"v{fn.__name__}{tier}{i}"), tier)
                        helpers.assert_valid_body(self, body, fn.__name__)
                        for c in body["choices"]:
                            self.assertNotRegex(c["text"], r"\d{4,}/\d|/\d{4,}|\d\.\d{6,}")


class SetTests(unittest.TestCase):
    """The numbers in the hand-written sets, from the source of each set."""

    def setUp(self):
        self.sets = {s["id"]: s for s in topics_apstats_sets.SETS["apstats"]}

    def right(self, name, k):
        return self.sets[name]["questions"][k][3]

    def test_ids_are_unique_and_each_unit_has_six_sets_of_three(self):
        self.assertEqual(len(self.sets), len(topics_apstats_sets.SETS["apstats"]))
        for tag in ("unit-2-set", "unit-5-set"):
            mine = [s for s in self.sets.values() if tag in s.get("tags", ())]
            self.assertEqual([len(s["questions"]) for s in mine], [3] * 6)

    def options(self, name, k):
        q = self.sets[name]["questions"][k]
        return [q[3], *(w for w, _ in q[4])]

    def only(self, name, k, value, places):
        """The key is ``value`` as rounded, and no other option is."""
        fits = [o for o in self.options(name, k) if nums(o) and abs(nums(o)[0] - value) <= 0.5 * 10 ** -places + 1e-9]
        self.assertEqual(fits, [self.right(name, k)], (name, k, value))

    def test_unit_2(self):
        t = {r[0]: r[1:] for r in self.sets["helmets-on-the-path"]["source"]["table"]["rows"]}
        t = {k: [float(x) for x in v] for k, v in t.items()}
        for i in range(3):
            self.assertEqual(t["Child"][i] + t["Teen"][i] + t["Adult"][i], t["Total"][i])
        self.only("helmets-on-the-path", 0, t["Teen"][0] / t["Teen"][2], 3)
        self.only("helmets-on-the-path", 1, t["Teen"][1] / t["Total"][1], 3)
        self.only("helmets-on-the-path", 2, t["Child"][2] * t["Total"][1] / t["Total"][2], 1)

        x = {N(r[0]): N(r[1]) for r in self.sets["wheel-at-the-fair"]["source"]["table"]["rows"]}
        mean = sum(v * p for v, p in x.items())
        var = sum(p * (v - mean) ** 2 for v, p in x.items())
        self.assertAlmostEqual(sum(x.values()), 1)
        self.assertEqual((round(mean, 2), round(math.sqrt(var), 2)), (1.70, 3.62))
        self.assertGreater(x[20] * (20 - mean) ** 2, var / 2)
        self.only("wheel-at-the-fair", 0, (x[5] + x[20]) / (1 - x[0]), 3)
        self.only("wheel-at-the-fair", 1, 500 * (2 - mean), 2)

        light = phi((24 - 24.5) / 0.4)
        self.only("loaves-under-weight", 0, light, 4)
        self.only("loaves-under-weight", 1, 1 - (1 - light) ** 6, 3)
        self.only("loaves-under-weight", 2, 24 + 1.96 * 0.4, 2)

        m = {int(r[0]): int(r[1]) for r in self.sets["ten-free-throws"]["source"]["table"]["rows"]}
        self.assertEqual(sum(m.values()), 100)
        self.assertEqual(nums(self.right("ten-free-throws", 0)), [7, round(math.sqrt(2.1), 2)])
        self.only("ten-free-throws", 1, (m[9] + m[10]) / 100, 2)
        self.assertEqual(m[3] + m[4], 4)
        self.assertAlmostEqual(binom(10, 0.7, lambda k: k <= 4), 0.047, 3)          # so the simulated 4% is typical

        s = shares(type("F", (), {"alt": self.sets["what-people-stream"]["source"]["figure"]["alt"]}))
        young, old = s["Under 30"], s["30 and over"]
        part = lambda g, c: g[0] * g[1][c] / 10000
        self.only("what-people-stream", 0, part(young, "Series") + part(old, "Series"), 2)
        self.only("what-people-stream", 1, part(young, "Movies") / (part(young, "Movies") + part(old, "Movies")), 3)
        self.assertNotEqual(young[1], old[1])

        self.assertEqual(nums(self.right("parcels-in-a-van", 0)), [5.2, 3.0 / math.sqrt(36)])
        self.only("parcels-in-a-van", 1, 1 - phi((6.0 - 5.2) / 0.5), 3)

    def test_unit_5(self):
        def fit(points):
            xs, ys = zip(*points)
            line = statistics.linear_regression(xs, ys)
            return line.slope, line.intercept, statistics.correlation(xs, ys)
        b, a, _ = fit(topics_apstats_sets._CLIMB)
        self.assertAlmostEqual(b, -1.5)
        self.assertAlmostEqual(a, 30)
        self.only("eight-weeks-of-hills", 1, dict(topics_apstats_sets._CLIMB)[3] - (a + 3 * b), 1)
        self.assertAlmostEqual(a + 20 * b, 0)

        heights = [(x, 4 + 6 * x + r) for x, r in topics_apstats_sets._VINE]
        b, a, r = fit(heights)
        self.assertAlmostEqual(b, 6)
        self.assertAlmostEqual(a, 4)
        self.assertAlmostEqual(r * r, 0.90)
        self.only("vine-residuals", 1, dict(heights)[6], 0)

        self.only("two-models-of-car", 0, -math.sqrt(0.64), 2)
        self.only("two-models-of-car", 2, (35 - 28) / (2.6 - 1.8), 2)
        self.only("iced-tea-days", 0, 110 - 3.2 * 75, 0)
        self.only("iced-tea-days", 1, 110 + 3.2 * (80 - 75) - 9, 0)
        self.only("iced-tea-days", 2, 100 * 0.88 ** 2, 0)

        cereal = [(x, y) for x, y, n in topics_apstats_sets._CEREAL if n != "C"]
        b, a, r = fit(cereal)
        self.assertGreater(r, 0.98)
        self.assertLess(abs(a + 7 * b - 125), 4)
        self.assertLess(110 - (a + 12 * b), -35)
        self.only("pools-and-sunburn", 0, 12 + 8 * 5, 0)


if __name__ == "__main__":
    unittest.main()
