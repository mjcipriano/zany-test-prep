"""ACT Science, answered from the page alone.

Each family of ``science_gen.py`` is solved here from what a student sees: the prompt, the table,
graph or description, and the four options. The generator's key and its ``answer_verification``
are not used until the end. A solver says of every option whether it is right, so a second right
answer fails the test as surely as a wrong key. The scenario library is read only for its words
(how a sentence names a column).
"""
import math
import random
import re
import unittest

from tools.tests import helpers  # noqa: F401  (sets sys.path)

from content_gen import science_gen as sg

DRAWS = 150
NUM = r"[−-]?\d+(?:\.\d+)?"


def num(text):
    m = re.search(NUM, text)
    return float(m.group().replace("−", "-")) if m else None


def nums(text):
    return [float(n.replace("−", "-")) for n in re.findall(NUM, text)]


def half_up(v, dec):
    return math.floor(v * 10 ** dec + 0.5 + 1e-9) / 10 ** dec


class Page:
    """What the question shows, as numbers."""

    def __init__(self, body):
        self.prompt = body["prompt"]
        self.options = [c["text"] for c in body["choices"]]
        self.key = next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])
        stim = body["stimulus"]
        self.scen = next(s for s in sg.SCENARIOS + sg.SHAPE_SCENARIOS if s["title"] == stim["title"])
        self.xu = self.scen["x"][1]
        self.text = ""
        if stim["type"] == "table":
            t = stim["table"]
            self.text = t["caption"]
            self.xs = [r[0] for r in t["rows"]]
            self.strs = [[r[c] for r in t["rows"]] for c in range(1, len(t["headers"]))]
        elif stim["type"] == "figure":
            pts = stim["figure"]["points"]
            self.xs = [f"{p[0]:g}" for p in pts]
            self.strs = [[f"{p[1]:g}" for p in pts]]
        else:
            self.text = stim["text"]
            self.xs, self.strs = None, []
            for line in stim["text"].split("\n"):
                if line.startswith("Results"):
                    pairs = re.findall(rf"at (?:pH )?({NUM})[^,;]*, (?:pH )?({NUM})", line)
                    self.xs = [x for x, _ in pairs]
                    self.strs.append([y for _, y in pairs])
        self.fx = [float(x) for x in self.xs]
        self.cols = [[float(v) for v in c] for c in self.strs]
        self.dec = max(len(v.split(".")[1]) if "." in v else 0 for c in self.strs for v in c)
        self.n = len(self.xs)

    # ---- words
    def x_text(self, x):
        u = self.xu
        return f"pH {x}" if u == "pH" else x if not u else f"{x}{u}" if u in ("°", "°C", "%") else f"{x} {u}"

    def when(self):
        for key in ("cond", "null_cond"):
            c = self.scen.get(key)
            if c and all(w in self.prompt + " ".join(self.options) for w in c["when"]) or c and any(w in self.prompt for w in c["when"]):
                return c["when"]
        return (self.scen.get("cond") or self.scen.get("null_cond"))["when"]

    def col(self, text=None):
        """The column that a sentence is about."""
        text = self.prompt if text is None else text
        if len(self.cols) == 1:
            return 0
        names = [(s["desc"], s["short"]) for s in self.scen["series"]] if len(self.scen["series"]) == 2 else \
            [(w,) for w in self.when()]
        hits = [i for i, group in enumerate(names) if any(w.lower() in text.lower() for w in group)]
        assert len(hits) == 1, (text, names)
        return hits[0]

    def rows_named(self, text=None):
        """Rows whose x value stands in the text with its unit, in the order of the text."""
        text = self.prompt if text is None else text
        out = []
        for i, x in enumerate(self.xs):
            unit = r"" if not self.xu or self.xu == "pH" else r"\s?" + re.escape(self.xu)
            for m in re.finditer(rf"(?<![\d.−-]){re.escape(x)}{'0*' if '.' in x else ''}{unit}(?![\w/²³]|\.\d)", text):
                out.append((m.start(), i))
        return [i for _, i in sorted(out)]

    def x_asked(self):
        """The x value with its unit that is not in the table."""
        unit = "" if not self.xu or self.xu == "pH" else r"\s?" + re.escape(self.xu)
        lead = r"(?:pH |the pH of the solution (?:had been|was|had been) )" if self.xu == "pH" else ""
        found = [float(v) for v in re.findall(rf"{lead}(?<![\d.])({NUM}){unit}(?![\w/²]|\.\d)", self.prompt)]
        new = [v for v in found if all(abs(v - x) > 1e-9 for x in self.fx) and (v > 1900 or self.scen["x_short"] != "year")]
        assert new, self.prompt
        return new[0]


def shape(vals):
    up = [b > a for a, b in zip(vals, vals[1:])]
    if all(b > a for a, b in zip(vals, vals[1:])):
        return "inc"
    if all(b < a for a, b in zip(vals, vals[1:])):
        return "dec"
    turns = sum(p != q for p, q in zip(up, up[1:]))
    if turns == 1 and all(a != b for a, b in zip(vals, vals[1:])):
        return "peak" if up[0] else "valley"
    return "flat" if max(vals) - min(vals) <= 0.05 * abs(sum(vals) / len(vals)) else "other"


def pace(vals, dec):
    kind = shape(vals)
    if kind not in ("inc", "dec"):
        return kind
    m = [abs(b - a) for a, b in zip(vals, vals[1:])]
    if all(b > a for a, b in zip(m, m[1:])) and m[-1] >= 1.25 * m[0]:
        fit = "acc"
    elif all(b < a for a, b in zip(m, m[1:])) and m[-1] <= 0.8 * m[0]:
        fit = "slow"
    else:
        fit = None
    even = max(m) - min(m) <= 0.12 * sum(m) / len(m) + 1.5 * 10 ** -dec
    return (kind, "even" if even else fit)


# ------------------------------------------------------------------ one solver for each family
# Each takes a Page and returns a function from an option's text to True or False.
def lookup(p):
    v = p.strs[p.col()][p.rows_named()[0]]
    return lambda o: num(o) == float(v)


def inverse(p):
    c = p.col()
    v = [i for i, s in enumerate(p.strs[c]) if re.search(rf"(?<![\d.]){re.escape(s)}(?!\d|\.\d)", p.prompt.replace("Table 1", ""))]
    assert len(v) == 1, p.prompt
    return lambda o: num(o) == p.fx[v[0]]


WAYS = {"increased only": "inc", "decreased only": "dec", "increased, then decreased": "peak", "decreased, then increased": "valley",
        "stayed about the same": "flat", "increases only": "inc", "decreases only": "dec", "increases, then decreases": "peak",
        "decreases, then increases": "valley", "stays about the same": "flat"}


def direction(p):
    kind = shape(p.cols[p.col()])
    return lambda o: WAYS[o] == kind


def extreme(p):
    vals = p.cols[p.col()]
    best = max(vals) if re.search("greatest|maximum|reversed|up to which", p.prompt) else min(vals)
    assert vals.count(best) == 1
    return lambda o: num(o) == p.fx[vals.index(best)]


def convert(p):
    size = {"mm": 1e-3, "cm": 1e-2, "m": 1, "km": 1e3, "mg": 1e-3, "g": 1, "kg": 1e3, "s": 1, "ms": 1e-3, "min": 60, "h": 3600,
            "mL": 1e-3, "L": 1, "kPa": 1e3, "Pa": 1, "W": 1, "kW": 1e3, "Hz": 1, "kHz": 1e3, "V": 1, "mV": 1e-3, "A": 1, "mA": 1e-3}
    old = p.scen["series"][0]["unit"]
    v = p.cols[0][p.rows_named()[0]] * size[old]
    return lambda o: abs(num(o) * size[o.split(" ")[1]] - v) < 1e-6 * max(1, v)


SHAPES = {"rising from left to right that becomes less": ("inc", "slow"), "rising from left to right that becomes steeper": ("inc", "acc"),
          "straight line rising": ("inc", "even"), "falling from left to right that flattens": ("dec", "slow"),
          "falling from left to right that becomes steeper": ("dec", "acc"), "straight line falling": ("dec", "even"),
          "rises to a high point": "peak", "falls to a low point": "valley",
          "increased by approximately the same": ("inc", "even"), "increased, but by smaller": ("inc", "slow"),
          "increased, by larger": ("inc", "acc"), "decreased by approximately the same": ("dec", "even"),
          "decreased, but by smaller": ("dec", "slow"), "decreased, by larger": ("dec", "acc"),
          "increased to a maximum": "peak", "decreased to a minimum": "valley"}


def curve(p):
    kind = pace(p.cols[p.col()], p.dec)

    def right(o):
        want = next(v for k, v in SHAPES.items() if k in o)
        return want == kind
    return right


def difference(p):
    i, j = p.rows_named()[:2]
    v = p.cols[p.col()]
    return lambda o: abs(num(o) - abs(v[i] - v[j])) < 1e-6


def ratio(p):
    i, j = p.rows_named()[:2]
    v = p.cols[p.col()]
    return closest(p, v[i] / v[j])


def closest(p, exact):
    """Right is the option nearest to the exact value, and clearly nearer than the next."""
    away = sorted(abs(num(o) - exact) for o in p.options)
    assert away[0] < 0.6 * away[1], (p.prompt, p.options, exact)
    return lambda o: abs(num(o) - exact) == away[0]


def statement(p):
    return lambda o: truth(p, o)


def truth(p, o):
    """Is a statement about the table true?"""
    y = o[0].lower() + o[1:]
    rows = p.rows_named(y)
    m = re.search(r"difference between the two conditions was (greatest|smallest)", y)
    if m:
        gaps = [abs(a - b) for a, b in zip(*p.cols)]
        best = (max if m.group(1) == "greatest" else min)(gaps)
        return gaps[rows[0]] == best
    if y.startswith("at every"):
        w = p.when()
        hi = 0 if y.index(w[0]) < y.index(w[1]) else 1
        return all(a > b for a, b in zip(p.cols[hi], p.cols[1 - hi]))
    if y.startswith("under both conditions"):
        way = re.search(r"(increased, then decreased|decreased, then increased|increased|decreased) as", y).group(1)
        want = {"increased": "inc", "decreased": "dec"}.get(way) or WAYS[way]
        return all(shape(c) == want for c in p.cols)
    if len(p.cols) == 2 and len(p.scen["series"]) == 1 and "was greater than" in y:
        left, right = y.split("was greater than")
        return p.cols[p.col(left)][p.rows_named(left)[0]] > p.cols[p.col(right)][p.rows_named(right)[0]]
    v = p.cols[p.col(y)]
    if re.search(r"was (greatest|least) (?:at|in)", y):
        best = (max if "greatest" in y else min)(v)
        return v[rows[0]] == best
    if "more than twice" in y:
        return v[rows[0]] > 2 * v[rows[1]]
    if "was not twice as great" in y:
        return abs(v[rows[0]] - 2 * v[rows[1]]) > 10 ** -p.dec
    if "was greater" in y:
        return v[rows[0]] > v[rows[1]]
    if "with every increase" in y:
        return shape(v) == ("inc" if "increased with" in y else "dec")
    if "rose to a maximum and then fell" in y:
        return shape(v) == "peak"
    if "was never more than" in y:
        return max(v) <= num(y.split("never more than")[1])
    if "did not fall below" in y:
        return min(v) >= num(y.split("fall below")[1])
    if "did not change by the same amount" in y:
        d = [round(b - a, p.dec) for a, b in zip(v, v[1:])]
        return max(d) - min(d) > 0
    return None


def by_how_much(p, exact_of):
    """Two-part options: the condition, then the amount."""
    w = p.when()
    labels = (p.scen.get("cond") or {})["labels"]
    first, amount = exact_of(p)

    def right(o):
        name, by = o.rsplit(", by ", 1)
        return name.lower() == labels[first].lower() and abs(num(by) - amount) < 1e-6
    assert w
    return right


def condition_compare(p):
    i = p.rows_named()[0]
    a, b = p.cols[0][i], p.cols[1][i]
    return by_how_much(p, lambda _: (0 if a > b else 1, abs(a - b)))


def condition_trend(p):
    d = [round(abs(c[-1] - c[0]), p.dec) for c in p.cols]
    return by_how_much(p, lambda _: (0 if d[0] > d[1] else 1, round(abs(d[0] - d[1]), p.dec)))


def count_one(p):
    m = re.search(rf"(greater|less) than ({NUM})", p.prompt)
    t = float(m.group(2))
    v = p.cols[p.col()]
    n = sum(x > t if m.group(1) == "greater" else x < t for x in v)
    return lambda o: int(o) == n


def count_two(p):
    (w1, t1), (w2, t2) = re.findall(rf"(greater|less) than ({NUM})", p.prompt)
    def ok(x, w, t):
        return x > float(t) if w == "greater" else x < float(t)
    n = sum(ok(a, w1, t1) and ok(b, w2, t2) for a, b in zip(*p.cols))
    return lambda o: int(o) == n


def percent(p):
    v = p.cols[p.col()]
    rows = p.rows_named()
    i, j = (rows + [0, p.n - 1])[:2] if len(rows) >= 2 else (0, p.n - 1)
    return closest(p, abs(v[j] - v[i]) / v[i] * 100)


def cross(p):
    w = p.when()
    order = sorted((p.prompt.index(x), k) for k, x in enumerate(w))
    src, dst = order[0][1], order[1][1]
    t = [t for t in nums(p.prompt.split("Table 1", 1)[1].replace(w[src], "").replace(w[dst], ""))][0]
    row = min(range(p.n), key=lambda i: abs(p.cols[src][i] - t))
    return lambda o: num(o) == p.cols[dst][row]


def average(p):
    v = p.cols[p.col()]
    i, j = p.rows_named()[:2]
    assert j - i == 2
    return closest(p, sum(v[i:j + 1]) / 3)


def condition_average(p):
    i = p.rows_named()[0]
    exact = (p.cols[0][i] + p.cols[1][i]) / 2
    return lambda o: abs(num(o) - half_up(exact, p.dec)) < 1e-9


def biggest_step(p):
    v = p.cols[p.col()]
    steps = [round(abs(b - a), 6) for a, b in zip(v, v[1:])]
    k = steps.index(max(steps))
    assert steps.count(max(steps)) == 1
    return lambda o: nums(o.replace("pH ", ""))[:2] == p.fx[k:k + 2]


def gap_extreme(p):
    gaps = [round(abs(a - b), p.dec) for a, b in zip(*p.cols)]
    best = (max if "greatest" in p.prompt else min)(gaps)
    assert gaps.count(best) == 1
    return lambda o: num(o) == p.fx[gaps.index(best)]


def max_minus_min(p):
    w = p.when()
    hi = 0 if p.prompt.index(w[0]) < p.prompt.index(w[1]) else 1
    d = max(p.cols[hi]) - min(p.cols[1 - hi])
    return lambda o: abs(num(o) - d) < 1e-6


def zone(p):
    """Between two rows, below the least value or above the greatest, for an x that was not measured."""
    v = p.cols[p.col()]
    x = p.x_asked()
    if x > p.fx[-1] or x < p.fx[0]:
        first, second = (v[-2], v[-1]) if x > p.fx[-1] else (v[1], v[0])
        lo, hi = (max(v), math.inf) if second > first else (-math.inf, min(v))
    else:
        i = next(i for i in range(p.n - 1) if p.fx[i] < x < p.fx[i + 1])
        lo, hi = sorted((v[i], v[i + 1]))
    return lambda o: bounds(o) == (lo, hi)


def bounds(o):
    n = nums(o.split("pH ")[-1] if o.startswith("pH") else o)
    return (-math.inf, n[0]) if o.startswith("below") else (n[0], math.inf) if o.startswith("above") else (n[0], n[1])


def interpolate(p):
    v = p.cols[p.col()]
    x = p.x_asked()
    i = next(i for i in range(p.n - 1) if p.fx[i] < x < p.fx[i + 1])
    exact = v[i] + (x - p.fx[i]) / (p.fx[i + 1] - p.fx[i]) * (v[i + 1] - v[i])
    return closest(p, exact)


def target(p):
    c = p.col()
    v = p.cols[c]
    tail = re.search(rf"(?:have equaled|have been) ({NUM})", p.prompt)
    t = float(tail.group(1))

    def right(o):
        a, b = nums(o.replace("pH ", ""))[:2]
        lo, hi = sorted((v[p.fx.index(a)], v[p.fx.index(b)]))
        return lo < t < hi
    return right


# The ranges are read to the letter (0.503 is "more than half"), so that no option beside "approximately half" is true as well.
RATIOS = {"approximately doubled": (1.9, 2.1), "approximately quadrupled": (3.8, 4.2), "approximately half": (0.48, 0.52),
          "one-fourth": (0.23, 0.27), "increased, but to less than twice": (1.0001, 1.9999), "more than doubled": (2.0001, 3.9999),
          "decreased, but to more than half": (0.5001, 0.9999)}


def doubling(p):
    i, j = p.rows_named()[:2]
    assert abs(p.fx[j] - 2 * p.fx[i]) < 1e-9, p.prompt
    r = p.cols[0][j] / p.cols[0][i]

    def right(o):
        lo, hi = next(v for k, v in RATIOS.items() if k in o)
        return lo <= r <= hi
    return right


def extrapolate(p):
    v = p.cols[p.col()]
    x = p.x_asked()
    assert abs(x - (2 * p.fx[-1] - p.fx[-2])) < 1e-6
    return closest(p, 2 * v[-1] - v[-2])


def crossing(p):
    a, b = p.cols
    if "nearly equal" in p.prompt or "closest to each other" in p.prompt:
        gaps = [abs(x - y) for x, y in zip(a, b)]
        k = gaps.index(min(gaps))
    else:
        k = next(i for i in range(p.n) if b[i] > a[i])
    return lambda o: num(o) == p.fx[k]


def reach(p):
    v = p.cols[p.col()]
    t = float(re.search(rf"(?:reach|fall to) ({NUM})", p.prompt).group(1))
    slope = (v[-1] - v[-2]) / (p.fx[-1] - p.fx[-2])
    return closest(p, p.fx[-1] + (t - v[-1]) / slope)


def rate(p):
    v = p.cols[p.col()]
    i, j = p.rows_named()[:2]
    return closest(p, abs(v[j] - v[i]) / abs(p.fx[j] - p.fx[i]))


def slopes(p):
    i, j = p.rows_named()[:2]
    if len(p.scen["series"]) == 2:
        names = [s["desc"] for s in p.scen["series"]]
    else:
        names = list(p.when())
    first = 0 if p.prompt.index(names[0]) < p.prompt.index(names[1]) else 1
    d = [abs(c[j] - c[i]) for c in p.cols]
    return closest(p, d[first] / d[1 - first])


def rate_intervals(p):
    v = p.cols[0]
    a, b, c, d = p.rows_named()[:4]
    return closest(p, abs((v[b] - v[a]) / (p.fx[b] - p.fx[a])) / abs((v[d] - v[c]) / (p.fx[d] - p.fx[c])))


def extrapolate_crossing(p):
    a, b = p.cols
    da, db = a[-1] - a[-2], b[-1] - b[-2]
    k = 1
    while b[-1] + k * db <= a[-1] + k * da:
        k += 1
    return lambda o: num(o) == p.fx[-1] + k


def variable(kind):
    def solve(p):
        x, y = p.scen["x_desc"], p.scen["series"][0]["desc"]
        want = x if kind == "x" else y
        return lambda o: o.lower() == want.lower()
    return solve


def controlled(p):
    x, y = p.scen["x_desc"].lower(), p.scen["series"][0]["desc"].lower()

    def right(o):
        o = o.lower()
        return not (o.startswith(x) or o.startswith(y) or o.endswith(" and " + x) or o.endswith(" and " + y))
    return right


def unit(p):
    return lambda o: o == p.scen["series"][0]["unit"]


def control_trial(p):
    assert p.fx[0] == 0
    return lambda o: (o.startswith("The trial at") and num(o) == 0) or "none of the treatment is given" in o


def experiment_difference(p):
    c = p.scen["cond"]
    return lambda o: o.lower() == f"{c['var']}: {c['labels'][0]} in experiment 1, {c['labels'][1]} in experiment 2".lower()


def hypothesis(p):
    kind = shape(p.cols[0])
    x, y = p.scen["x_short"], p.scen["series"][0]["short"]
    says = {f"As {x} increases, {y} increases.": "inc", f"As {x} increases, {y} decreases.": "dec"}

    def right(o):
        want = says.get(o) or ("peak" if "is greatest at an intermediate" in o else "valley" if "is least at an intermediate" in o else
                               "flat" if "little or no effect" in o else None)
        return want == kind
    return right


def design_change(p):
    asked = max((c for c in p.scen["controlled"] if c in p.prompt), key=len)

    def right(o):
        m = re.match(r"Vary (.*?) (?:while holding|and hold) ", o)
        return bool(m) and m.group(1) == asked
    return right


def claim(p):
    same = p.cols[0] == p.cols[1]
    about = re.search(r"claims? (?:is )?that (.*?) (?:affects|affect) ", p.prompt).group(1)
    about_x = about == p.scen["x_desc"]
    trend = shape(p.cols[0])
    assert shape(p.cols[1]) == trend
    w = p.when()

    def fact(o):
        o = o.split("; ", 1)[1]
        if o.startswith("in both experiments"):
            m = re.search(r"(increased, then decreased|decreased, then increased|increased|decreased|stayed about the same) as", o)
            return "x", {"increased": "inc", "decreased": "dec"}.get(m.group(1), WAYS.get(m.group(1))) == trend
        if "the same in both" in o:
            return "cond", same
        hi = 0 if o.index(w[0]) < o.index(w[1]) else 1
        return "cond", all(a > b for a, b in zip(p.cols[hi], p.cols[1 - hi]))

    def right(o):
        topic, true = fact(o)
        supported = trend != "flat" if about_x else not same
        return true and topic == ("x" if about_x else "cond") and o.startswith("Yes" if supported else "No")
    return right


def which(p):
    c = p.scen["cond"]
    q = p.prompt
    if "how " in q and " changes with " in q:
        want = "experiment 1, and no others" if c["when"][0] in q else "experiment 2, and no others"
        assert (c["when"][0] in q) != (c["when"][1] in q)
    else:
        about = re.search(r"whether (.*?) affects? ", q).group(1)
        want = "both experiment 1 and experiment 2" if about == c["var"] else "an experiment that was not done"
    return lambda o: o.lower() == want


def between_conditions(p):
    i = p.rows_named()[-1]
    lo, hi = sorted((p.cols[0][i], p.cols[1][i]))
    return lambda o: bounds(o) == (lo, hi)


def flaw(p):
    head = p.text.split("\nResults")[0]
    said = re.search(r"(?:Because of limited equipment, (.*?) (?:was|were) not the same|noted that (.*?) differed|"
                     r"no attempt to keep (.*?) the same)", head)
    ctrl = next(g for g in said.groups() if g)
    assert ctrl in p.scen["controlled"]
    return lambda o: o.lower().startswith(ctrl.lower()) and ("changed" in o or "not kept" in o)


def unsupported(p):
    def right(o):
        known = truth(p, o)
        assert known is not False, (o, p.strs)       # a statement of the table is never false here
        return known is None                          # it speaks of something that was not tried
    return right


SOLVERS = {
    "dr_lookup_value": lookup, "dr_direction": direction, "dr_extreme": extreme, "dr_inverse_lookup": inverse,
    "dr_figure_read": lookup, "dr_unit_convert": convert, "dr_graph_shape": curve, "dr_difference": difference, "dr_ratio": ratio,
    "dr_consistent_statement": statement, "dr_condition_compare": condition_compare, "dr_count_above": count_one,
    "dr_two_condition_count": count_two, "dr_condition_average": condition_average, "dr_condition_statement": statement,
    "dr_percent_change": percent, "dr_cross_condition_lookup": cross, "dr_average": average, "dr_figure_biggest_step": biggest_step,
    "dr_condition_gap_extreme": gap_extreme, "dr_max_minus_min": max_minus_min,
    "tr_trend_shape": curve, "tr_interpolate_range": zone, "tr_beyond_direction": zone, "tr_figure_trend": direction,
    "tr_rate_of_change": rate, "tr_peak_x": extreme, "tr_interpolate_value": interpolate, "tr_x_for_target": target,
    "tr_doubling": doubling, "tr_biggest_step": biggest_step, "tr_percent_across_table": percent, "tr_compare_slopes": slopes,
    "tr_extrapolate_value": extrapolate, "tr_crossing": crossing, "tr_reach_threshold": reach,
    "tr_condition_trend_compare": condition_trend, "tr_rate_compare_intervals": rate_intervals,
    "tr_extrapolate_crossing": extrapolate_crossing,
    "ed_independent_variable": variable("x"), "ed_dependent_variable": variable("y"), "ed_controlled_variable": controlled,
    "ed_dependent_unit": unit, "ed_control_trial": control_trial, "ed_experiment_difference": experiment_difference,
    "ed_hypothesis_support": hypothesis, "ed_predict_trial": zone, "ed_design_change": design_change,
    "ed_results_support_claim": claim, "ed_which_experiments": which, "ed_predict_between_conditions": between_conditions,
    "ed_procedure_flaw": flaw, "ed_unsupported_conclusion": unsupported,
}
# The purpose of a step has no number to work out; these four were read, not computed.
READ = {"ed_control_purpose", "ed_replication_purpose", "ed_why_range", "ed_reliability"}


def families():
    for skill, tiers in sg.FAMILIES.items():
        if skill != "conflicting_viewpoints":
            for tier, fns in tiers.items():
                for fn in fns:
                    yield tier, fn


class ScienceSolverTests(unittest.TestCase):
    def test_every_computed_family_has_a_solver(self):
        self.assertEqual({fn.__name__ for _, fn in families()}, set(SOLVERS) | READ)

    def test_exactly_one_option_is_right_and_it_is_the_key(self):
        for tier, fn in families():
            if fn.__name__ in READ:
                continue
            rng = random.Random(f"solver/{fn.__name__}")
            for i in range(DRAWS):
                p = Page(fn(rng, tier))
                right = SOLVERS[fn.__name__](p)
                got = [o for o in p.options if right(o)]
                self.assertEqual(got, [p.key], f"{fn.__name__} #{i}\n{p.prompt}\n{p.options}\n{p.xs} {p.strs}")

    def test_no_wrong_range_shares_part_of_the_right_one(self):
        """"Between 5.3 and 7.2" is true too when the answer is "between 5.3 and 6.2"."""
        for tier, fn in families():
            if fn.__name__ not in ("tr_interpolate_range", "tr_beyond_direction", "ed_predict_trial",
                                   "ed_predict_between_conditions"):
                continue
            rng = random.Random(f"ranges/{fn.__name__}")
            for i in range(DRAWS):
                p = Page(fn(rng, tier))
                lo, hi = bounds(p.key)
                for o in p.options:
                    if o != p.key:
                        a, b = bounds(o)
                        self.assertTrue(b <= lo or a >= hi, f"{fn.__name__} #{i}\n{p.prompt}\n{p.options}")


if __name__ == "__main__":
    unittest.main()
