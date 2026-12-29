"""The older question types of AP Statistics (stats_gen.py), solved again from the printed prompt.

Each solver reads the numbers in the prompt, the table and nothing else, and works out the answer its
own way: areas from the error function, binomial probabilities by listing, standard deviations from
the data. It must find the keyed option, and only that one.

Run from the repo root:  python3 -m unittest tools.tests.test_stats_gen
"""
from __future__ import annotations

import itertools
import math
import random
import re
import statistics
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import registry, stats_gen, util

DRAWS = 100
NUM = r"[−-]?\$?\d[\d,]*\.?\d*"


def N(s):
    return float(str(s).replace(",", "").replace("−", "-").replace("$", "").replace("%", ""))


def nums(s):
    return [N(t) for t in re.findall(NUM, s)]


def phi(z):
    return (1 + math.erf(z / math.sqrt(2))) / 2


class Q:
    def __init__(self, body):
        self.p = body["prompt"]
        self.o = [c["text"] for c in body["choices"]]
        self.key = next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])
        t = (body.get("stimulus") or {}).get("table") or {}
        self.heads, self.rows, self.caption = t.get("headers", []), t.get("rows", []), t.get("caption", "")

    def get(self, pattern):
        """The numbers that '#' stands for in ``pattern``."""
        hit = re.search(pattern.replace("#", f"({NUM})"), self.p)
        if not hit:
            raise AssertionError(f"{pattern!r} is not in {self.p!r}")
        return [N(g) for g in hit.groups()]

    def number(self, value, places=4):
        """The option that states ``value``, rounded as it is printed; no other may be as near."""
        places = max(len((re.search(r"\.(\d+)", o) or [0, ""])[1]) for o in self.o)       # trailing zeros are not printed
        value = math.copysign(math.floor(abs(value) * 10 ** places + 0.5 + 1e-7) / 10 ** places, value)      # a half rounds up
        near = [o for o in self.o if abs(nums(o)[0] - value) < 1e-9]
        if len(near) != 1:
            raise AssertionError(f"{value} fits {near} of {self.o} in {self.p}")
        return near[0]

    def pick(self, *words, without=()):
        """The one option that holds every one of ``words``."""
        hit = [o for o in self.o if all(w in o for w in words) and not any(w in o for w in without)]
        if len(hit) != 1:
            raise AssertionError(f"{words} fit {hit} of {self.o} in {self.p}")
        return hit[0]


def interval(q, lo, hi, places):
    r = lambda v: math.floor(abs(v) * 10 ** places + 0.5) / 10 ** places * (1 if v >= 0 else -1)
    hit = [o for o in q.o if max(abs(a - b) for a, b in zip(nums(o), (r(lo), r(hi)))) < 1.01 * 10 ** -places]
    assert len(hit) == 1, (lo, hi, q.o, q.p)
    return hit[0]


def sd_center(q, d):
    v = nums(q.p.split("?")[1] if d != "hard" else q.p.split("is ")[1].split(". The largest")[0])
    if d == "easy":
        return q.number(statistics.median(v))
    if d == "medium":
        return q.number(statistics.mean(v))
    new = q.get(r"replaced by #\.")[0]
    return q.number((new - max(v)) / len(v))


def sd_spread(q, d):
    lo, q1, med, q3, hi = map(N, q.rows[0])
    r = q3 - q1
    if d == "easy":
        return q.number(r)
    if d == "medium":
        return q.number(q3 + 1.5 * r)
    v = q.get(r"value of # is")[0]
    out = v < q1 - 1.5 * r or v > q3 + 1.5 * r
    a, b = q1 - 1.5 * r, q3 + 1.5 * r
    return next(o for o in q.o if o.startswith("Yes" if out else "No") and nums(o) == [a, b])


def sz_zscore(q, d):
    if d == "easy":
        m, s, x = q.get(r"mean # and standard deviation #\. What is the z-score of the value #\?")
        return q.number((x - m) / s)
    if d == "medium":
        m, s, z = q.get(r"mean # and standard deviation #\. Which value has a z-score of #\?")
        return q.number(m + z * s)
    a, m, s, b, m2, s2 = q.get(r"scored # on a test with mean # and standard deviation #, and # on a second test with mean # and standard deviation #\.")
    return q.pick("On the first test" if (a - m) / s > (b - m2) / s2 else "On the second test", "z-score there is higher")


def sz_transform(q, d):
    sd = q.p.rstrip("?").split("What is the" if d == "hard" else "what is the")[1].strip().startswith(("new standard", "standard"))
    if d == "easy":
        m, s, b = q.get(r"mean # and standard deviation #\. If # points")
        return q.number(s if sd else m + b)
    if d == "medium":
        m, s, a = q.get(r"mean # and standard deviation #\. If every measurement is multiplied by #,")
        return q.number(a * (s if sd else m))
    m, s, a, b = q.get(r"mean # and standard deviation # in one unit\. They are converted with new = #\(old\) \+ #\.")
    return q.number(a * s if sd else a * m + b)


def sz_percentile(q, d):
    if d == "easy":
        n, k = q.get(r"class of # students, # have a quiz score that is Sam's score or lower, counting Sam")
        return q.number(100 * k / n)
    if d == "medium":
        p, n = q.get(r"the #(?:th|st|nd|rd) percentile of # finishing times")
        return q.number(n * p / 100)
    p = q.get(r"the #(?:th|st|nd|rd) percentile")[0]
    return q.pick(f"About {p:g}% of the scores are at or below")


RULE = {1: 68, 2: 95, 3: 99.7}


def rule_below(z):
    return 50 + (RULE[abs(z)] / 2 if z else 0) * (1 if z > 0 else -1)


def sn_empirical(q, d):
    m, s = q.get(r"mean # and standard deviation #\.")
    if d == "hard":
        side, x = re.search(rf"are (greater|less) than ({NUM})\?", q.p).groups()
        b = rule_below(round((N(x) - m) / s))
        return q.number(100 - b if side == "greater" else b)
    a, b = q.get(r"between # and #\?")
    return q.number(rule_below(round((b - m) / s)) - rule_below(round((a - m) / s)))


def sn_prob(q, d):
    m, s = q.get(r"mean # and standard deviation #\.")
    if d == "hard":
        a, b = q.get(r"P\(# < X < #\)")
        return q.number(phi((b - m) / s) - phi((a - m) / s), 4) if False else near(q, phi((b - m) / s) - phi((a - m) / s), 2e-4)
    sign, x = re.search(rf"P\(X ([<>]) ({NUM})\)", q.p).groups()
    p = phi((N(x) - m) / s)
    return near(q, p if sign == "<" else 1 - p, 2e-4)


def near(q, value, tol):
    """For an answer that uses a rounded table value or critical value given in the prompt."""
    hit = [o for o in q.o if abs(nums(o)[0] - value) <= tol]
    assert len(hit) == 1, (value, q.o, q.p)
    return hit[0]


def sn_inverse(q, d):
    if d == "hard":
        m, p, x, _, z = q.get(r"mean weight of # g, .*? If #% of them weigh less than # g, .*?\(The #(?:th|st|nd|rd) percentile .*? is z = #\.\)")
        assert abs(phi(z) * 100 - p) < 0.2
        return near(q, (x - m) / z, 0.06)
    m, s, p, z = q.get(r"mean # and standard deviation #\. What score is at the #(?:th|st|nd|rd) percentile\? .*? is z = #\.\)")
    assert abs(phi(z) * 100 - p) < 0.2
    return q.number(m + z * s)


def pr_rules(q, d):
    if d == "easy":
        counts = [(int(n), w) for n, w in re.findall(r"(\d+) (red|blue|green|black|white|gray|round|square|oval|silver)", q.p.split(".")[0])]
        assert len(counts) == 3, q.p
        want = re.search(r"that it is (not )?(\w+)\?", q.p)
        total, hit = sum(n for n, _ in counts), next(n for n, w in counts if w == want.group(2))
        return q.number((total - hit if want.group(1) else hit) / total)
    if d == "medium":
        a, b, both = q.get(r"is #, the probability that the \w+ .*? is #, and the probability of both is #\.")
        return q.number(a + b - both)
    a, b = nums(q.p)[:2]
    return q.number(1 - (1 - a) * (1 - b))


def two_way(q):
    """{row: {column: count}} of a table with totals, which are checked."""
    cells = {r[0]: dict(zip(q.heads[1:], map(N, r[1:]))) for r in q.rows}
    for r in cells.values():
        assert sum(v for k, v in r.items() if k != "Total") == r["Total"], q.rows
    for c in q.heads[1:]:
        assert sum(cells[r][c] for r in cells if r != "Total") == cells["Total"][c], q.rows
    return cells


def pr_conditional(q, d):
    t = two_way(q)
    head, one, rows, cols = next(x for x in stats_gen._TWO_WAY if x[0] == q.heads[0])
    row, col = {w: k for k, w in rows}, {w: k for k, w in cols}
    find = lambda s, names: next(names[w] for w in sorted(names, key=len, reverse=True) if w in s)
    n = t["Total"]["Total"]
    if d == "hard":
        c = re.search(r"the column “(.+?)”\?", q.p).group(1)
        best = max((r for r in t if r != "Total"), key=lambda r: t[r][c] / t[r]["Total"])
        return q.pick(f"“{best}”, because the proportions")
    if d == "medium":
        given, asked = re.search(r"Given that the \w+ (.*?), what is the probability that the \w+ (.*?)\?", q.p).groups()
        if any(w in given for w in row):
            r, c = find(given, row), find(asked, col)
            return q.number(t[r][c] / t[r]["Total"])
        r, c = find(asked, row), find(given, col)
        return q.number(t[r][c] / t["Total"][c])
    asked = q.p.split("What is the probability")[1]
    c = find(asked, col)
    r = find(asked, row) if any(w in asked for w in row) else "Total"
    return q.number(t[r][c] / n)


def pr_multiply(q, d):
    if d == "easy":
        p, k = q.get(r"probability #, independently from day to day\. .*? next # days")
        return q.number(p ** k)
    if d == "medium":
        r, b = q.get(r"holds # red and # blue")
        bag = ["r"] * int(r) + ["b"] * int(b)
        pairs = list(itertools.permutations(range(len(bag)), 2))
        return q.number(sum(bag[i] == bag[j] == "r" for i, j in pairs) / len(pairs))
    p, k = q.get(r"probability #, independently\. If you buy # tickets")
    return q.number(1 - (1 - p) ** k)


def rv_expected(q, d):
    xs, ps = list(map(N, q.heads[1:])), list(map(N, q.rows[0][1:]))
    m = sum(x * p for x, p in zip(xs, ps))
    if d == "easy":
        return q.number(m)
    if d == "medium":
        return q.number(m - q.get(r"costs # to play")[0])
    return q.number(math.sqrt(sum(p * (x - m) ** 2 for x, p in zip(xs, ps))))


def rv_table_prob(q, d):
    ps = [None if v == "?" else N(v) for v in q.rows[0][1:]]
    if d == "easy":
        return q.number(1 - sum(p for p in ps if p is not None))
    if d == "medium":
        way, k = re.search(r"X is (at least|at most) (\d)\?", q.p).groups()
        return q.number(sum(p for x, p in enumerate(ps) if (x >= int(k) if way == "at least" else x <= int(k))))
    if "Given" in q.p:
        k = int(q.get(r"probability that X is at least #\?")[0])
        return q.number(sum(ps[k:]) / sum(ps[1:]))
    a, b = q.get(r"more than # but no more than #\?")
    return q.number(sum(p for x, p in enumerate(ps) if a < x <= b))


def binom(n, p, ok):
    return sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1) if ok(k))


def bi_setting(q, d):
    if d == "easy":
        return None
    n, p = q.get(r"n = # and p = #\.")
    return q.number(n * p if d == "medium" else math.sqrt(n * p * (1 - p)))


def bi_prob(q, d):
    if d == "easy":
        p, n = q.get(r"probability #\. In # independent spins")
        return q.number(p ** n)
    if d == "medium":
        n, p, k = q.get(r"n = # and p = #\. What is P\(X = #\)")
        return q.number(binom(int(n), p, lambda x: x == k))
    p = q.get(r"with probability #,")[0]
    n = int(re.search(r"(?:pack of|In|Of) (\d+)", q.p).group(1))
    k = q.get(r"at least #")[0]
    return q.number(binom(n, p, lambda x: x >= k))


def bi_meaning(q, d):
    good = q.get(r"with probability #,")[0]
    if d == "easy":
        n = max(nums(q.p.split("X is ")[1]))
        return q.pick(f"n = {n:g} and p = {1 - good:g}".replace("0.30000000000000004", "0.3"))
    if d == "medium":
        m, s = q.get(r"mean of # and a standard deviation of about #\.")
        n = max(nums(q.p.split("X is ")[1].split(".")[0]))
        assert abs(m - n * (1 - good)) < 1e-9 and abs(s - math.sqrt(n * good * (1 - good))) < 0.051, q.p
        return q.pick("Over many sets") if "interprets the mean" in q.p else q.pick("typically differs from")
    k = q.get(r"X is at least #\?")[0]
    rows = [(N(h.split()[0]), N(c)) for h, c in q.rows]
    assert sum(c for _, c in rows) == 200
    return q.number(sum(c for v, c in rows if v >= k) / 200)


def sm_proportion(q, d):
    if d == "hard":
        return q.number(4 * q.get(r"samples of size #")[0])
    p, n = q.get(r"population, #% have .*? of size #")
    p /= 100
    return q.number(p if d == "easy" else math.sqrt(p * (1 - p) / n))


def sm_mean(q, d):
    if d == "hard":
        return q.pick(f"It is approximately normal with mean {q.get('with mean #')[0]:g}")
    m, s, n = q.get(r"mean # and standard deviation #\. For random samples of size #,")
    if d == "easy":
        return q.number(s / math.sqrt(n))
    a, b = q.get(r"between # and #\?")
    k = round((b - m) / (s / math.sqrt(n)))
    assert abs(a - (m - k * s / math.sqrt(n))) < 0.011
    return q.number(RULE[k])


def ci_prop(q, d):
    n, x = q.get(r"sample of # .*?, # (?:support|live|plan|recycle)")
    p, se = x / n, math.sqrt(x / n * (1 - x / n) / n)
    if d == "easy":
        return q.number(se)
    z = q.get(r"z\* = #\)")[0]
    if d == "medium":
        return q.number(z * se)
    return interval(q, p - z * se, p + z * se, 3)


def ci_interpret(q, d):
    if d == "easy":
        a, b = q.get(r"is # to #\.")
        return q.number((b - a) / 2)
    if d == "medium":
        return q.pick("% confident that the proportion of all")
    way = re.search(r"if the (.*?)\?", q.p).group(1)
    return q.pick({"confidence level is raised": "becomes wider", "confidence level is lowered": "becomes narrower", "sample size is larger": "becomes narrower", "sample size is a quarter": "twice as wide",
                   "sample size is four times": "half as wide", "sample size is nine times": "a third as wide"}[next(k for k in ("confidence level is raised", "confidence level is lowered", "sample size is larger", "sample size is a quarter", "sample size is four times", "sample size is nine times") if way.startswith(k))])


def ci_size(q, d):
    if d == "easy":
        n, p = q.get(r"sample of # has a sample proportion of #\.")
        a, b = round(n * p), round(n * (1 - p))
        return q.pick(f"{'Yes' if min(a, b) >= 10 else 'No'}: there are {a} successes and {b} failures")
    me = round(1000 * q.get(r"at most #")[0])
    p = 500 if d == "medium" else round(1000 * q.get(r"a proportion at #\.")[0])
    # whole numbers only: 1.96² · p(1 − p) / me²
    top, low = 196 * 196 * p * (1000 - p), 100 * 100 * me * me
    return q.number(-(-top // low))


def tp_stat(q, d):
    if d == "easy":
        p = q.get(r"claims that #%")[0] / 100
        s = ">" if "suspects that more" in q.p else "<" if "suspects that fewer" in q.p else "≠"
        return next(o for o in q.o if o == f"H₀: p = {p:g}; Hₐ: p {s} {p:g}")
    if d == "medium":
        p0, n, ph = q.get(r"H₀: p = #, a random sample of # gives p̂ = #\.")
        return near(q, (ph - p0) / math.sqrt(p0 * (1 - p0) / n), 0.011)
    p0, n = q.get(r"H₀: p = #, a random sample of # is taken")
    return q.number(math.sqrt(p0 * (1 - p0) / n))


def tp_conclude(q, d):
    if d == "hard":
        return q.pick("If the null hypothesis were true, results at least as extreme")
    p = q.get(r"P-value (?:of|is) #")[0]
    a = q.get(r"α = #")[0]
    if d == "easy":
        return next(o for o in q.o if o == ("Reject H₀" if p < a else "Fail to reject H₀"))
    return q.pick("There is convincing evidence" if p < a else "There is not convincing evidence")


def p2_interval(q, d):
    x1, n1, x2, n2 = q.get(r"samples, # of # urban residents and # of # rural")
    p1, p2 = x1 / n1, x2 / n2
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    if d == "easy":
        return q.number(p1 - p2)
    if d == "medium":
        return q.number(se)
    a, b = q.get(r"is # to #\.")
    assert abs(a - (p1 - p2 - 1.96 * se)) < 6e-4 and abs(b - (p1 - p2 + 1.96 * se)) < 6e-4
    return q.pick("Zero is in the interval" if a < 0 < b else "entirely above zero")


def p2_test(q, d):
    x1, n1, x2, n2 = q.get(r"experiment, # of # subjects .*? and # of # given")
    pc = (x1 + x2) / (n1 + n2)
    if d == "easy":
        treat_first = "Let p₁ be the proportion of all such subjects who would improve with the treatment" in q.p
        return next(o for o in q.o if o == f"H₀: p₁ = p₂; Hₐ: p₁ {'>' if treat_first else '<'} p₂")
    if d == "medium":
        return q.number(pc)
    return near(q, (x1 / n1 - x2 / n2) / math.sqrt(pc * (1 - pc) * (1 / n1 + 1 / n2)), 0.0101)


def cs_counts(q, d):
    t = two_way(q)
    exp = {(r, c): t[r]["Total"] * t["Total"][c] / t["Total"]["Total"] for r in t for c in q.heads[1:-1] if r != "Total"}
    if d == "hard":
        low = min(exp.values())
        assert abs(low - 5) > 0.05
        return next(o for o in q.o if (o.startswith("No: the expected count") if low < 5 else o.startswith("Yes: the smallest expected count")))
    r, c = re.search(r"(?:expected count for|does the cell) (.+?), (.+?)(?: contribute|\?)", q.p).groups()
    e, o = exp[r, c], t[r][c]
    return q.number(e if d == "easy" else (o - e) ** 2 / e)


def cs_setup(q, d):
    if d == "easy":
        r, c = q.get(r"\(# categories\) and .*? \(# categories\)")
        return q.number((r - 1) * (c - 1))
    one = q.p.startswith("One random sample")
    if d == "medium":
        return q.pick("for independence" if one else "for homogeneity")
    return q.pick("In the population,", "are independent") if one else q.pick("is the same in the two populations")


def cs_conclude(q, d):
    if d == "hard":
        best = {}
        for r in q.rows:
            for c, cell in zip(q.heads[1:], r[1:]):
                o, e = nums(cell)
                best[f"{r[0]}, {c}"] = (o - e) ** 2 / e
        return next(o for o in q.o if o == max(best, key=best.get))
    chi, p = q.get(r"χ² = # with 2 degrees of freedom and a P-value of #\.")
    assert abs(math.exp(-chi / 2) - p) < 0.0006                       # with 2 degrees of freedom the tail is e^(−χ²/2)
    if d == "medium":
        return q.pick("If ", "were independent, a statistic of", "or more")
    return q.pick("Reject the null hypothesis: there is convincing evidence", "are associated") if p < 0.05 else q.pick("Do not reject")


def t_cut(df, upper):
    """The t value with area ``upper`` to its right, by bisection on Simpson's rule."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)

    def tail(t, m=400):
        h = t / m
        f = lambda u: c * (1 + u * u / df) ** (-(df + 1) / 2)
        return 0.5 - h / 3 * (f(0) + f(t) + sum((4 if i % 2 else 2) * f(i * h) for i in range(1, m)))
    a, b = 0.1, 20.0
    for _ in range(50):
        mid = (a + b) / 2
        a, b = (mid, b) if tail(mid) > upper else (a, mid)
    return a


def tm_interval(q, d):
    n = nums(q.p)[0]
    m, s = q.get(r"a mean of # \w+ and a standard deviation of #")
    se = s / math.sqrt(n)
    if d == "easy":
        return q.number(se)
    t = q.get(r"t\* = #")[0]
    assert abs(t - t_cut(n - 1, 0.025)) < 0.0011
    return q.number(t * se) if d == "medium" else interval(q, m - t * se, m + t * se, 2)


def tm_conditions(q, d):
    return q.number(q.get(r"size #\.")[0] - 1) if d == "easy" else None


def tm_width(q, d):
    if d == "easy":
        a, b = q.get(r"is # to #\.")
        return q.number((a + b) / 2)
    if d == "medium":
        n, se, m = q.get(r"sample of # gives a standard error of # for the mean\. .*? for a sample of #\?")
        return near(q, se * math.sqrt(n / m), 0.0011)
    a, b, mu = q.get(r"is # to #\. .*? H₀: μ = # at")
    return q.pick("would not be rejected", " is in the interval") if a < mu < b else q.pick("H₀ would be rejected", f"because {mu:g} is not in")


def tt_stat(q, d):
    if d == "easy":
        return next(o for o in q.o if o == f"H₀: μ = {nums(q.p)[0]:g}; Hₐ: μ < {nums(q.p)[0]:g}")
    if d == "medium":
        mu, n, m, s = q.get(r"μ = #, a random sample of # has mean # and standard deviation #\.")
        return near(q, (m - mu) / (s / math.sqrt(n)), 0.011)
    n, m, s = q.get(r"For # matched pairs, .*? have mean # and standard deviation #\.")
    return q.number(m / (s / math.sqrt(n)))


def tt_two(q, d):
    n1, m1, s1, n2, m2, s2 = q.get(r"samples, # .*? of # \w+ \(s₁ = #\), and # .*? of # \w+ \(s₂ = #\)")
    se = math.sqrt(s1 ** 2 / n1 + s2 ** 2 / n2)
    return q.number({"easy": m1 - m2, "medium": se, "hard": (m1 - m2) / se}[d])


def tt_conclude(q, d):
    if d == "easy":
        return tp_conclude(q, d)
    if d == "medium":
        t, df, _, crit = q.get(r"t = # with # degrees of freedom\. For # degrees of freedom, 5% of the t distribution lies beyond ±#\.")
        assert abs(crit - t_cut(df, 0.025)) < 0.0011
        return q.pick("Reject H₀: the sample mean is significantly") if t > crit else q.pick("Fail to reject H₀")
    lead = q.p.split(", and the difference")[0]
    cause = "assigned at random" in lead or "split at random" in lead
    pop = "andom sample" in lead
    return q.pick("The treatments caused" if cause else "the cause is not shown", "applies to the population" if pop else "applies only to people")


def rc_direction(q, d):
    if d != "medium":
        return None
    return q.number(max(nums(q.p), key=abs))


def rc_r2(q, d):
    if d == "easy":
        return q.number(q.get(r"r = #\.")[0] ** 2)
    r2 = q.get(r"r² = #\.")[0]
    if d == "hard":
        return q.number(math.sqrt(r2) * (-1 if "negative slope" in q.p else 1))
    return q.pick(f"About {100 * r2:.0f}% of the variation in", "accounted for")


def line_of(q):
    a, b = q.get(r"predicted [^=]*= # \+ #\(")
    return a, b


def rg_predict(q, d):
    a, b = line_of(q)
    if d == "easy":
        return q.number(a + b * nums(q.p)[-1])
    if d == "medium":
        x, y = q.get(r"An observation has [^=]*= # and actual [^=]*= #\.")
        return q.number(y - (a + b * x))
    x, r = q.get(r"with [^=]*= # has a residual of #\.")
    assert a + b * x + r > 0, q.p                                     # no tree of negative height
    return q.pick("The actual", f"{abs(r):g} ", "more than the line" if r > 0 else "less than the line")


def rg_slope(q, d):
    a, b = line_of(q)
    if d == "easy":
        return q.pick("For each additional", f"increases by {b:g} ", without=("the predicted advertising", "the predicted age", "the predicted temperature", "the predicted distance", "the predicted size", "the predicted hours"))
    if d == "medium":
        return q.number(b * q.get(r"increases by #\?")[0])
    lo, hi, x = q.get(r"between # and #\. .*? is #\?")
    assert not lo <= x <= hi
    return q.pick("It is far outside the range of the data")


def rg_line(q, d):
    if d == "hard":
        return None
    b, xb, yb = q.get(r"slope of #\. The mean of x is # and the mean of y is #\.")
    return q.number(yb - b * xb if d == "easy" else yb + b * (q.get(r"when x = #\?")[0] - xb))


SOLVERS = {f.__name__: f for f in (sd_center, sd_spread, sz_zscore, sz_transform, sz_percentile, sn_empirical, sn_prob, sn_inverse, pr_rules, pr_conditional, pr_multiply, rv_expected, rv_table_prob,
                                   bi_setting, bi_prob, bi_meaning, sm_proportion, sm_mean, ci_prop, ci_interpret, ci_size, tp_stat, tp_conclude, p2_interval, p2_test, cs_counts, cs_setup, cs_conclude,
                                   tm_interval, tm_conditions, tm_width, tt_stat, tt_two, tt_conclude, rc_direction, rc_r2, rg_predict, rg_slope, rg_line)}
# answered by reading: rows of situations and fixed statements
IN_WORDS = {"sd_shape", "rv_meaning", "sm_concepts", "tp_errors", "p2_design", "rc_plot"}


class SolverTests(unittest.TestCase):
    def setUp(self):
        util.set_option_count(4)

    def families(self):
        seen = {}
        for skill, tiers in stats_gen.FAMILIES.items():
            for fns in tiers.values():
                for fn in fns:
                    if fn.__module__.endswith("stats_gen") and not fn.__name__.startswith(("st_", "sf_")):
                        seen[fn.__name__] = fn
        return seen

    def test_every_family_is_solved_or_named_as_words(self):
        self.assertEqual(set(self.families()), set(SOLVERS) | IN_WORDS)

    def test_the_key_is_the_answer_worked_out_from_the_prompt(self):
        for name, fn in self.families().items():
            if name in IN_WORDS:
                continue
            for tier in registry.DIFFICULTIES:
                for i in range(DRAWS):
                    body = fn(random.Random(f"{name}{tier}{i}"), tier)
                    q = Q(body)
                    found = SOLVERS[name](q, tier)
                    if found is not None:
                        self.assertEqual(found, q.key, f"{name}/{tier}: {q.p} {q.rows} {q.o}")

    def test_probabilities_are_between_0_and_1(self):
        for name, fn in self.families().items():
            for tier in registry.DIFFICULTIES:
                for i in range(DRAWS):
                    q = Q(fn(random.Random(f"{name}{tier}{i}"), tier))
                    if re.search(r"[Ww]hat is (the probability|P\()", q.p) and re.fullmatch(NUM, q.key):
                        for o in q.o:
                            self.assertTrue(0 < nums(o)[0] < 1, f"{name}/{tier}: {q.p} {q.o}")

    def test_the_answer_is_not_always_in_the_same_place_of_the_order(self):
        """A number that is always the largest option, or never, could be guessed."""
        for name, fn in self.families().items():
            for tier in registry.DIFFICULTIES:
                places = []
                for i in range(120):
                    q = Q(fn(random.Random(f"r{name}{tier}{i}"), tier))
                    if all(re.fullmatch(NUM + r"%?( \w+)?", o) for o in q.o):
                        places.append(sorted(q.o, key=lambda o: nums(o)[0]).index(q.key))
                if len(places) > 100:
                    self.assertLessEqual(max(places.count(k) for k in range(4)) / len(places), 0.85, f"{name}/{tier}: {[places.count(k) for k in range(4)]}")


if __name__ == "__main__":
    unittest.main()
