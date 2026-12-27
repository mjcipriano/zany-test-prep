"""Hard-tier questions for AP Statistics (hard_stats.py), with the keys worked out again from
the printed prompt, table or graph. Intervals, tests and probabilities are recomputed from
the numbers shown; the normal and the binomial distribution are evaluated, not looked up.
For questions in words, the solver works out what must be true (the direction of an effect,
which condition fails, whether a value lies in an interval) and finds the option that says so.

Hand-written scenes (biased samples, plans, blocking, confounding) are listed here a second
time with the verdict, so that a changed key does not go unnoticed; they were also read.

Run from the repo root:  python3 -m unittest tools.tests.test_hard_stats
"""
from __future__ import annotations

import collections
import math
import random
import re
import statistics
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import ap_data, registry, util

DRAWS = 40
NUM = r"[−-]?[\d,]*\.?\d+"


def N(s):
    s = str(s).replace(",", "").replace("−", "-").replace("$", "").replace("%", "")
    if "/" in s:
        a, b = s.split("/")
        return float(a) / float(b)
    return float(s)


def nums(s):
    return [N(t) for t in re.findall(NUM, s)]


def phi(z):
    return (1 + math.erf(z / math.sqrt(2))) / 2


def rule(z):
    """The empirical rule: the share below z = −3, ..., 3."""
    return {-3: .0015, -2: .025, -1: .16, 0: .5, 1: .84, 2: .975, 3: .9985}[round(z)]


class Q:
    def __init__(self, body):
        self.p = body["prompt"]
        self.o = [c["text"] for c in body["choices"]]
        self.key = next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])
        s = body.get("stimulus") or {}
        t = s.get("table")
        self.heads, self.rows = (t["headers"], t["rows"]) if t else ([], [])
        self.fig = s.get("figure")

    def need(self, pattern):
        hit = re.search(pattern.replace("#", f"({NUM})"), self.p)
        assert hit, f"{pattern!r} not in {self.p!r}"
        return [N(g) if re.fullmatch(NUM, g) else g for g in hit.groups()]


def value(x, tol=1e-6):
    return lambda q: [o for o in q.o if abs(N(o) - x) <= tol * max(1, abs(x))]


def where(test):
    return lambda q: [o for o in q.o if test(o)]


SOLVE = {}


def solver(name):
    def keep(f):
        SOLVE[name] = f
        return f
    return keep


# ------------------------------------------------------------------- Unit 1

@solver("change_center_spread")
def _(q):
    data = nums(re.search(r" are ([\d, and]+)\. Their mean", q.p).group(1).replace(", ", " ").replace("and", " "))
    new = sorted(data)
    if "largest value" in q.p:
        new[-1] = q.need(r"should be #\.")[0]
    elif "smallest value" in q.p:
        new[0] = q.need(r"should be #\.")[0]
    elif "too low" in q.p or "too high" in q.p:
        c, = q.need(r"recorded # too")
        new = [v + (c if "too low" in q.p else -c) for v in new]
    elif "One more" in q.p:
        new.append(q.need(r"with a value of #\.")[0])
    elif "Two more" in q.p:
        new += q.need(r"list: # and #\.")
    else:
        assert "doubled" in q.p
        new = [2 * v for v in new]
    word = lambda a, b: "stays the same" if abs(a - b) < 1e-9 else "increases" if b > a else "decreases"
    m, s = word(statistics.mean(data), statistics.mean(new)), word(statistics.stdev(data), statistics.stdev(new))
    return where(lambda o: o == f"The mean {m}, and the standard deviation {s}.")(q)


@solver("missing_mean")
def _(q):
    if "removed" in q.p:
        n, m, k, r = q.need(r"mean of # measurements is #\. .*remaining # is #\.")
        return where(lambda o: abs((n * m - N(o)) / k - r) < 1e-9)(q)
    n, m, a, ma, b = q.need(r"group of # .* is #\. The # .* have a mean of #\. What is the mean for the other #")
    return where(lambda o: abs((a * ma + b * N(o)) / n - m) < 1e-9)(q)


@solver("compare_boxplots")
def _(q):
    five = {b["label"]: [b[k] for k in ("min", "q1", "median", "q3", "max")] for b in q.fig["boxes"]}

    def share_at_or_above(v, x):
        """The share of a group at or above one of its own quartiles."""
        return {v[1]: .75, v[2]: .5, v[3]: .25}.get(x)

    def true(o):
        if "holds more values" in o:
            return False
        if "hold about the same number of values" in o:         # always so: each whisker is a quarter
            a = re.match(r"For (.*?), the two", o).group(1)
            assert five[a][4] - five[a][3] > five[a][1] - five[a][0]
            return True
        if re.search(r"than (?:for|those for) (.*)\.$", o):
            b = re.search(r"than (?:for|those for) (.*)\.$", o).group(1)
            a = next(k for k in five if k != b)
            s, t = five[a], five[b]
            box, rg = s[3] - s[1] < t[3] - t[1], s[4] - s[0] < t[4] - t[0]
            return (box and rg) if "both" in o else box if "middle half" in o else rg
        b = o.rsplit(" for ", 1)[1][:-1]
        a = next(k for k in five if k != b)
        level = five[b][4] if "largest value" in o else five[b][2]
        return share_at_or_above(five[a], level) == {"quarter": .25, "quarters": .75}[re.search(r"(quarters?) of", o).group(1)]
    return where(true)(q)


@solver("z_two_facts")
def _(q):
    if "second test" in q.p:
        x, m, s, y, m2 = q.need(r"scored # on a first test, where the mean was # and the standard deviation #, and # on a second test, where the mean was #\.")
        return where(lambda o: N(o) > 0 and abs((y - m2) / N(o) - (x - m) / s) < 1e-6)(q)
    x1, z1, x2, z2 = q.need(r"value # has a z-score of # and the value # has a z-score of #\.")
    s = (x1 - x2) / (z1 - z2)
    return value(x1 - z1 * s if "What is the mean" in q.p else s)(q)


@solver("z_best")
def _(q):
    z = {r[0]: (N(r[1]) - N(r[2])) / N(r[3]) for r in q.rows}
    return [(min if "Lower times" in q.p else max)(z, key=z.get)]


@solver("normal_unknown")
def _(q):
    if "machine fills" in q.p:
        s, p, side, x = q.need(r"deviation of # grams.*about #% of the bags weigh (less|more) than # grams")
        return where(lambda o: abs((phi((x - N(o)) / s) if side == "less" else 1 - phi((x - N(o)) / s)) - p / 100) < .004)(q)
    p1, x1, p2, x2 = q.need(r"About #% are less than # \w+, and about #% are greater than # ")
    back = lambda p: next(z for z in (-2, -1, 0, 1, 2) if abs(rule(z) - p / 100) < 1e-9)
    z1, z2 = back(p1), back(100 - p2)
    s = (x2 - x1) / (z2 - z1)
    return value(s if "what is the standard" in q.p else x1 - z1 * s)(q)


@solver("normal_conditional")
def _(q):
    m, s, a, b = q.need(r"mean of # \w+ and a standard deviation of # \w+\. Of the \w+ above # \w+, about what percent are above # ")
    v = 100 * (1 - rule((b - m) / s)) / (1 - rule((a - m) / s))
    return where(lambda o: abs(N(o) - v) < .051)(q)


# Hand-written scenes, a second time: a phrase from the scene, and what the key must say.
BIAS = {"gym": ("too high", "come often"), "copied homework": ("too low", "not admit"), "bus service": ("too high", "strong complaints"), "how many people live": ("too high", "homes without children"),
        "nets fish": ("too high", "shortest fish"), "landline": ("too low", "full-time jobs are less likely"), "website for runners": ("too high", "more likely than other adults"), "dentist": ("too high", "larger number"), "longer school day": ("too low", "names a cost")}
PLAN = {"district": "random sample from each of the three levels, in proportion", "hotel chain": "6 hotels at random and interview every guest", "orchard": "5 equal bands from top to bottom", "magazine": "computer pick 200"}
CORR = {"fire stations": "Larger towns", "coffee": "too little sleep", "shoe size": "Older children", "sunglasses": "Hot, bright summers"}


@solver("bias_direction")
def _(q):
    way, reason = next(v for k, v in BIAS.items() if k in q.p)
    return where(lambda o: way in o and reason in o)(q)


@solver("sampling_plan")
def _(q):
    return where(lambda o: next(v for k, v in PLAN.items() if k in q.p) in o)(q)


@solver("corr_explanation")
def _(q):
    return where(lambda o: next(v for k, v in CORR.items() if k in q.p) in o)(q)


@solver("blocking")
def _(q):
    var = re.search(r"depends? strongly on ([a-z]+)", q.p).group(1)
    if "Which design" in q.p:
        return where(lambda o: o.startswith("Among the") and "at random to each" in o)(q)
    return where(lambda o: f"Variation due to {var}" in o and "separated" in o)(q)


@solver("scope_of_inference")
def _(q):
    cause, all_ = "coin flip" in q.p, "chosen at random from" in q.p
    return where(lambda o: ("causes" in o) == cause and ("among all" in o) == all_)(q)


# ------------------------------------------------------------------- Unit 2

@solver("reverse_conditional")
def _(q):
    base, hit, false = q.need(r"About #% of.*flags #% of.*and #% of those")
    v = base * hit / (base * hit + (100 - base) * false) * 100
    return where(lambda o: abs(N(o) - v) <= .5001)(q)


@solver("independence_table")
def _(q):
    if "?" in str(q.rows):
        (_, a, r1), (_, _, r2) = q.rows
        return value(N(a) / N(r1) * N(r2))(q)
    (_, a, b, r1), (_, c, d, r2) = [[r[0]] + [N(x) for x in r[1:]] for r in q.rows]
    ind = abs(a * d - b * c) < 1e-9
    return where(lambda o: o.startswith("Yes" if ind else "No") and "the proportion" in o and f"is {'the same' if ind else 'different'}" in o)(q)


@solver("union_backward")
def _(q):
    if "what is P(B)" in q.p:
        a, u, ba = q.need(r"P\(A\) = #, P\(A or B\) = # and P\(B \| A\) = #,")
        return where(lambda o: abs(a + N(o) - a * ba - u) < 1e-6)(q)
    a, b, ba = q.need(r"P\(A\) = #, P\(B\) = # and P\(B \| A\) = #,")
    return where(lambda o: abs(N(o) * b - a * ba) < 6e-4 * b)(q)


@solver("rv_missing")
def _(q):
    m, x = q.need(r"mean of X is #\. What is P\(X = #\)")
    known = {N(a): N(b) for a, b in q.rows if b != "?"}
    y = next(N(a) for a, b in q.rows if b == "?" and N(a) != x)

    def works(o):
        p = {**known, x: N(o)}
        p[y] = 1 - sum(p.values())
        return p[y] > 0 and abs(sum(k * v for k, v in p.items()) - m) < 1e-6
    return where(works)(q)


@solver("rv_price")
def _(q):
    n, big, k, small, gain = q.need(r"sell # raffle.*wins \$# and # others win \$# each\. .*profit \$# a ticket")
    return where(lambda o: abs(n * N(o) - big - k * small - n * gain) < 1e-6)(q)


@solver("rv_meaning_hard")
def _(q):
    m, s = q.need(r"mean of # and a standard deviation of #\.")
    if "interprets the mean" in q.p:
        return where(lambda o: "average number" in o and f"close to {m:g}" in o)(q)
    return where(lambda o: f"typically differs from {m:g} by about {s:g}" in o)(q)


@solver("binomial_backward")
def _(q):
    m, s = q.need(r"mean of # and a standard deviation of #\.")
    if "value of p" in q.p:
        return where(lambda o: 0 < N(o) < 1 and abs(m * (1 - N(o)) - s * s) < 1e-6)(q)
    return where(lambda o: N(o) > m and abs(m * (1 - m / N(o)) - s * s) < 1e-6)(q)


def binomial_fault(scene):
    if "until" in scene or "needed to get" in scene:
        return "trials is not fixed"
    if "without replacement" in scene or "committee" in scene or "often followed by another" in scene:
        return "not independent"
    if "tiring" in scene or "far away" in scene:
        return "changes from trial to trial"
    if "total number of points" in scene:
        return "does not count successes"
    return None


@solver("binomial_setting")
def _(q):
    if "why is this not" in q.p:
        return where(lambda o: binomial_fault(q.p) in o)(q)
    return where(lambda o: binomial_fault(o) is None)(q)


@solver("binomial_surprise")
def _(q):
    p, = q.need(r"(?:that|win) #%")
    n, x = (q.need(r"In # games, there are # wins") if "games" in q.p else q.need(r"sample of # \w+, # (?:sprout|do)"))
    # a claim that someone could make: seeds that mostly sprout, a game that is mostly lost
    assert p >= 75 if "seed" in q.p or "orders" in q.p else p <= 50
    m, s = n * p / 100, math.sqrt(n * p / 100 * (1 - p / 100))
    z = (x - m) / s
    assert abs(z) >= 2.4 or abs(z) <= 1.1
    # the same verdict from the exact binomial tail
    tail = sum(math.comb(int(n), k) * (p / 100) ** k * (1 - p / 100) ** (n - k) for k in range(int(n) + 1) if (k - m) * z > 0 and abs(k - m) >= abs(x - m) - 1e-9) if n <= 400 else 1 - phi(abs(z))
    assert (tail < .025) == (abs(z) > 2)
    return where(lambda o: o.startswith("Yes" if tail < .025 else "No") and abs(nums(o)[0] - abs(z)) < .006 and ("above" in o) == (z > 0))(q)


@solver("se_size")
def _(q):
    if "What is n?" in q.p:
        s, e = q.need(r"standard deviation of #\. For .* standard deviation of #\.")
        return where(lambda o: N(o) > 0 and abs(s / math.sqrt(N(o)) - e) < 1e-6)(q)
    n, k = q.need(r"samples of size # .*deviation (half|one third|one fourth|one fifth) as")
    k = {"half": 2, "one third": 3, "one fourth": 4, "one fifth": 5}[k]
    return where(lambda o: abs(math.sqrt(n / N(o)) - 1 / k) < 1e-9)(q)


@solver("mean_not_one")
def _(q):
    m, s, n, side, x = q.need(r"mean of # \w+ and a standard deviation of # .*size # is the sample mean (greater|less) than # ")
    p = phi((x - m) / (s / math.sqrt(n)))
    p = 100 * (1 - p if side == "greater" else p)
    return where(lambda o: abs(N(o) - p) < (.03 if min(p, 100 - p) < 1 else .5))(q)


@solver("sampling_shape")
def _(q):
    way, s, n = q.need(r"skewed to the (left|right), with a mean of \d+ and a standard deviation of #\. .*size #\?")
    return where(lambda o: abs(nums(o)[-1] - s / math.sqrt(n)) < 1e-9 and ("approximately normal" in o if n >= 30 else f"skewed to the {way}" in o))(q)


# ------------------------------------------------------------------- Unit 3

@solver("interval_backward")
def _(q):
    lo, hi = q.need(r"who .* is # to #\.")
    ph, me = (lo + hi) / 2, (hi - lo) / 2
    if "in the sample" in q.p:
        return value(ph * q.need(r"sample of #\.")[0])(q)
    if "how large" in q.p:
        n, new = q.need(r"sample of #\. .*margin of error to be #\?")
        assert abs(me - 1.96 * math.sqrt(ph * (1 - ph) / n)) < 6e-4
        return value(n * (me / new) ** 2, 1e-3)(q)
    z = q.need(r"% it is z\* = #\.")[0]
    return where(lambda o: abs(sum(nums(o)) / 2 - ph) < 6e-4 and abs(nums(o)[1] - ph - me * z / 1.96) < 6e-4)(q)


@solver("confidence_meaning")
def _(q):
    n, lev, lo, hi = q.need(r"sample of # .*, a #% confidence .* is # to #\.")
    z = {90: 1.645, 95: 1.96, 99: 2.576}[lev]
    ph = (lo + hi) / 2
    assert abs((hi - lo) / 2 - z * math.sqrt(ph * (1 - ph) / n)) < .006, q.p
    if "confidence level mean" in q.p:
        return where(lambda o: o.startswith("In repeated samples") and f"{lev:g}% of the intervals" in o)(q)
    return where(lambda o: o.startswith(f"We are {lev:g}% confident"))(q)


@solver("interval_claim")
def _(q):
    lo, hi, word = q.need(r"is # to #\. .*more than (a quarter|30%|40%|half|60%|three quarters) of all")
    v = {"a quarter": .25, "half": .5, "three quarters": .75}.get(word) or N(word) / 100
    if lo > v:
        return where(lambda o: o.startswith("Yes") and "every value in the interval is greater" in o)(q)
    return where(lambda o: o.startswith("No") and "includes values of" in o)(q)


@solver("p_value_meaning")
def _(q):
    p0, op, n, ph, P = q.need(r"H₀: p = # against Hₐ: p ([<>]) .*sample of # is taken\. The sample proportion is #, and the P-value is #\.")
    z = (ph - p0) / math.sqrt(p0 * (1 - p0) / n)
    assert abs((1 - phi(z) if op == ">" else phi(z)) - P) < .0051, q.p
    tail = "more" if op == ">" else "less"
    return where(lambda o: o.startswith(f"If the true proportion were {p0:.2f},") and f"{P:.2f} probability" in o and o.endswith(f"{ph:.2f} or {tail}."))(q)


@solver("error_in_context")
def _(q):
    claim = re.search(r"evidence that (.*?)\. A random", q.p).group(1)
    acts = {"replace its": ("replaces", "keeps"), "stop a machine": ("stops", "keeps"), "add buses": ("adds buses", "adds no"), "adopt": ("adopts", "does not adopt"), "close a trail": ("closes", "leaves")}
    act, rest = next(v for k, v in acts.items() if k in q.p)
    start = " ".join(claim.split()[:3])                 # "more than 30%", "fewer than 15%"
    if "Type II" in q.p:
        return where(lambda o: rest in o and start in o)(q)
    return where(lambda o: act in o and rest not in o and start not in o)(q)


@solver("power_change")
def _(q):
    p0, n, al, p1 = q.need(r"H₀: p = # against .*sample of # and a significance level of α = #\. .*true value of p is #\.")
    quantile = {.01: 2.326, .05: 1.645, .10: 1.282}

    def power(o):
        v = nums(o)[0] if o.startswith("A sample") else None
        size, a, p = (v or n), al, p1
        if "significance" in o:
            a = nums(o)[0]
        if "true value" in o:
            p = nums(o)[0]
        cut = p0 + quantile[a] * math.sqrt(p0 * (1 - p0) / size)
        return 1 - phi((cut - p) / math.sqrt(p * (1 - p) / size)), a
    base, _ = power("")
    if "Type II error without" in q.p:
        return where(lambda o: power(o)[0] > base and power(o)[1] <= al)(q)
    return where(lambda o: (power(o)[0] > base) == ("test greater" in q.p))(q)


@solver("two_prop_interval")
def _(q):
    a, b, lo, hi = q.need(rf"p₁ be the proportion of (.*?) who .*? of (.*?) who do\. A .* for p₁ − p₂ is ({NUM}) to ({NUM})\.")
    high, low = (a, b) if lo > 0 else (b, a)
    x, y = sorted((abs(lo), abs(hi)))
    return where(lambda o: o.endswith(f"is {x:.2f} to {y:.2f} higher among {high} than among {low}."))(q)


@solver("two_prop_setup")
def _(q):
    x1, n1, x2, n2 = q.need(r"samples, # of # .*? and # of # ")
    p1, p2, p = x1 / n1, x2 / n2, (x1 + x2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2)) if "test statistic" in q.p else math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    calc = lambda o: math.sqrt(eval(re.fullmatch(r"√\(([\d.+*/() ·−]+)\)", o).group(1).replace("·", "*").replace("−", "-")))
    return where(lambda o: abs(calc(o) / se - 1) < 2e-3)(q)


@solver("chi_design")
def _(q):
    kind = "independence" if "One random sample" in q.p else "homogeneity"
    h0 = "are independent" if kind == "independence" else "is the same for each"
    return where(lambda o: f"test for {kind}, with 3 " in o and h0 in o)(q)


@solver("chi_two_by_two")
def _(q):
    T = [[N(x) for x in r[1:]] for r in q.rows]
    rows, cols, n = [sum(r) for r in T], [sum(c) for c in zip(*T)], sum(map(sum, T))
    assert min(r * c / n for r in rows for c in cols) >= 5
    x = sum((T[i][j] - rows[i] * cols[j] / n) ** 2 / (rows[i] * cols[j] / n) for i in (0, 1) for j in (0, 1))
    return where(lambda o: abs(nums(o)[0] - x) < .0051 and ("there is convincing" in o) == (x > 3.84))(q)


# ------------------------------------------------------------------- Unit 4

@solver("choose_interval")
def _(q):
    """Read off the scene: is the variable yes-or-no, how many groups, and are values paired?"""
    s = q.p
    yes_no = re.search(r"What (percent|share)|satisfaction rates|sprouting rates", s)
    pairs = re.search(r"and one on|before and after|sets of twins|before noon and the number after", s)
    two = re.search(r"split at random|from another|separate random sample|who drive and", s)
    kind = "z interval for a difference" if yes_no and two else "z interval for a proportion" if yes_no else "mean difference" if pairs else "difference of means" if two else "t interval for a mean"
    return where(lambda o: o.endswith(kind) or kind in o and kind != "t interval for a mean")(q)


@solver("t_conditions")
def _(q):
    size, = q.need(r"There are # ")
    n, = q.need(r"(?:The|random sample of) # \w+ (?:nearest|who|that|on|is taken)")
    bad = [name for name, fails in (("random", "simple random sample" not in q.p), ("10%", n > size / 10), ("normality", n < 30 and "no strong skewness" not in q.p)) if fails]
    assert len(bad) <= 1
    return where(lambda o: f"The {bad[0]} condition is not met" == o if bad else o == "All of the conditions are met")(q)


@solver("t_interval_backward")
def _(q):
    n, lo, hi, t = q.need(r"size #, .* is # to #\. The critical value is t\* = #\.")
    return where(lambda o: abs(N(o) - (hi - lo) / 2 * math.sqrt(n) / t) < .06)(q)


def t_upper(t, df):
    """P(T > t), from the substitution u = √df·tan(a), which turns it into an integral of cos^(df−1)."""
    lo, steps = math.atan(t / math.sqrt(df)), 4000
    h = (math.pi / 2 - lo) / steps
    c = math.gamma((df + 1) / 2) / (math.gamma(df / 2) * math.sqrt(math.pi))
    return c * h * sum(math.cos(lo + (i + .5) * h) ** (df - 1) for i in range(steps))


@solver("t_which_smallest")
def _(q):
    mu, = q.need(r"H₀: μ = # ")
    # The samples differ in size, so the P-values themselves are compared, not the values of t.
    p = {r[0]: t_upper((N(r[1]) - mu) / (N(r[2]) / math.sqrt(N(r[3]))), int(N(r[3])) - 1) for r in q.rows}
    return [(min if "smallest" in q.p else max)(p, key=p.get)]


@solver("interval_and_test")
def _(q):
    lev, lo, hi, mu, al = q.need(r"A #% t confidence .* is # to #\. .*H₀: μ = # at α = #\.")
    assert abs(1 - lev / 100 - al) < 1e-9
    inside = lo < mu < hi
    return where(lambda o: o.startswith("H₀ is not rejected" if inside else "H₀ is rejected") and o.endswith(f"because {mu:g} is {'' if inside else 'not '}in the interval."))(q)


# ------------------------------------------------------------------- Unit 5

@solver("correlation_changes")
def _(q):
    r, = q.need(r"is r = #\.")
    # ten points with roughly this correlation, changed as the prompt says
    rng = random.Random(1)
    xs = [rng.gauss(0, 1) for _ in range(400)]
    ys = [r * x + math.sqrt(1 - r * r) * rng.gauss(0, 1) for x in xs]
    r0 = statistics.correlation(xs, ys)
    ch = q.p.split(f"is r = ")[1]
    if "exchanged" in ch:
        xs, ys = ys, xs
    elif "subtracted from" in ch:
        c, = q.need(r"subtracted from #,")
        ys = [c - y for y in ys]
    elif "is added to" in ch:
        a, b = q.need(r"\. # is added to every value of x, and every value of y is multiplied by #\.")
        xs, ys = [x + a for x in xs], [y * b for y in ys]
    else:
        b, = q.need(r"multipl(?:ying it|ied) by #\.")
        xs = [x * b for x in xs]
    return value(r * statistics.correlation(xs, ys) / r0)(q)


@solver("line_from_summary")
def _(q):
    """Fit the line to invented data that have the means given, instead of using the point of means."""
    if "y-intercept" in q.p:
        a, mx, my, x = q.need(r"y-intercept of #\. The mean of x is # and the mean of y is #\. .*x = #\?")
        return value(np_line((0, a), (mx, my), x))(q)
    b, mx, my, x, e = q.need(r"slope of #\. The mean of x is # and the mean of y is #\. An observation with x = # has a residual of #\.")
    xs = [mx - 3, mx - 1, mx, mx + 4]
    ys = [my + b * (v - mx) for v in xs]
    slope, start = statistics.linear_regression(xs, ys)
    return value(slope * x + start + e)(q)


def np_line(p, q, x):
    return p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0])


@solver("regression_meaning")
def _(q):
    """Every option carries the same number, so the wording decides."""
    a, op, b = q.need(r"ŷ = # ([+−]) #x")
    r2, = q.need(r"r² = #\.")
    x0, e = q.need(r"At x = # the residual is #\.")
    asked = q.p.split("interprets ")[1]
    has = lambda o, v: any(abs(abs(n) - abs(v)) < 1e-9 for n in nums(o))
    v = 100 * r2 if "r²" in asked else e if "residual" in asked else N(re.search(NUM, asked).group())
    assert all(has(o, v) or "r²" in asked and has(o, r2) for o in q.o), "the number points to the key"
    if "r²" in asked:
        return where(lambda o: "of the variation in" in o)(q)
    if "residual" in asked:
        return where(lambda o: f"At x = {x0:g}, the observed" in o and "than the line predicts" in o and ("higher" in o) == (e > 0))(q)
    if abs(v - a) < 1e-9:
        return where(lambda o: o.startswith("The predicted") and re.search(r" for (0 |an area of 0)", o))(q)
    return where(lambda o: o.startswith("The predicted") and "for each extra" in o and ("rises" in o) == (op == "+"))(q)


@solver("residual_backward")
def _(q):
    if "value of b" in q.p:
        a, x, y, e = q.need(r"ŷ = # \+ bx\. The observation \(#, #\) has a residual of #\.")
        return where(lambda o: abs(y - (a + N(o) * x) - e) < 1e-6)(q)
    a, op, b = q.need(r"ŷ = # ([+−]) #x")
    line = lambda x: a + (b if op == "+" else -b) * x
    if "its value of x" in q.p:
        y, e = q.need(r"has y = # and a residual of #\.")
        return where(lambda o: abs(y - line(N(o)) - e) < .02)(q)
    x1, e1, x2, e2 = q.need(r"at x = # has a residual of #, and the one at x = # has a residual of #\.")
    return value(line(x2) + e2 - line(x1) - e1)(q)


# ------------------------------------------------------------------- the tests

def rows():
    ap_data.load()
    return [(s, f, n["hard"]) for s, f, n in ap_data.DATA["apstats"] if getattr(f, "sub", None) == "multistep"]


def families():
    return {f.__name__: f for _, f, _ in rows()}


class HardStatsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        util.set_option_count(4)
        cls.drawn = {}
        for name, f in families().items():
            rng = random.Random(name)
            cls.drawn[name] = [registry.run_family(f, rng, "hard") for _ in range(DRAWS)]

    def test_keys_worked_out_again(self):
        """Exactly one option is right, and it is the key."""
        self.assertEqual(set(self.drawn) - set(SOLVE), set(), "families with no solver")
        for name, bodies in self.drawn.items():
            for b in bodies:
                q = Q(b)
                with self.subTest(family=name, prompt=q.p, options=q.o):
                    self.assertEqual(SOLVE[name](q), [q.key])

    def test_shape(self):
        """Four different options, a note for each wrong one, no filler, no broken text."""
        for name, bodies in self.drawn.items():
            for b in bodies:
                with self.subTest(family=name, prompt=b["prompt"]):
                    self.assertEqual(helpers.body_problems(b), [])
                    texts = [c["text"] for c in b["choices"]]
                    notes = [c["rationale"] for c in b["choices"] if c["id"] != b["correct_choice"]]
                    self.assertEqual(len(set(texts)), 4)
                    self.assertTrue(all(len(n) > 12 for n in notes))
                    self.assertFalse(any("Recheck the arithmetic" in n for n in notes))
                    shown = " ".join([b["prompt"], b["explanation"], *texts, *notes])
                    self.assertNotRegex(shown, r"--|−−|\+ −|− −|\+ \+|[{}]|None|Fraction|(?<![\d.])1x|\.\.|  ")

    def test_probabilities_are_possible(self):
        """No option of a probability question lies outside 0 to 1, or 0% to 100%."""
        for name in ("reverse_conditional", "union_backward", "rv_missing", "normal_conditional", "mean_not_one"):
            for b in self.drawn[name]:
                for o in Q(b).o:
                    with self.subTest(family=name, option=o):
                        self.assertTrue(0 <= N(o) <= (100 if "%" in o else 1))

    def test_variety(self):
        small = {"sampling_plan", "corr_explanation"}              # hand-written, four scenes each
        for name, bodies in self.drawn.items():
            keys = collections.Counter(Q(b).key for b in bodies)
            with self.subTest(family=name):
                self.assertLessEqual(keys.most_common(1)[0][1], DRAWS * 0.5)
                self.assertGreaterEqual(len({b["prompt"] + str(b.get("stimulus")) for b in bodies}), 4 if name in small else 7)

    def test_size_of_the_answer(self):
        long = short = total = 0.0
        for _, f, n in rows():
            for b in self.drawn[f.__name__]:
                sizes = [len(c["text"]) for c in b["choices"]]
                k = len(Q(b).key)
                long += n * (k == max(sizes)) / sizes.count(max(sizes))
                short += n * (k == min(sizes)) / sizes.count(min(sizes))
                total += n
        self.assertTrue(0.18 <= long / total <= 0.32, f"longest {long / total:.2f}")
        self.assertTrue(0.18 <= short / total <= 0.32, f"shortest {short / total:.2f}")

    def test_every_skill(self):
        count = collections.Counter()
        for skill, _, n in rows():
            count[skill] += n
        self.assertTrue(60 <= sum(count.values()) <= 85, sum(count.values()))
        self.assertGreaterEqual(min(count.values()), 3)


if __name__ == "__main__":
    unittest.main()
