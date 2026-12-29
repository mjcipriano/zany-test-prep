"""The nonlinear equations and the samples of gaps_gen.py, solved from the prompt alone.

Every option is judged by itself, from what the student reads, and exactly one may be right. The
first version of ``ne_system`` offered "6 and 0" beside the right answer "0 and 6", and nothing
noticed: the key was right, and so was the other option.

Run from the repo root:  python3 -m unittest tools.tests.test_gaps_solved
"""
from __future__ import annotations

import random
import re
import unittest
from fractions import Fraction as F

from tools.tests import helpers  # noqa: F401  (sets the path)
from tools.tests.test_typed_solved import linear, plain, roots, val
from content_gen import gaps_gen as g, registry, util

DRAWS = 30
POINTS = (F(37), F(41, 2), F(53))
NONE = "Zero", "Exactly one", "Exactly two"


def numbers(text):
    return [F(n) for n in re.findall(r"\d+(?:\.\d+)?", plain(text))]


def one_value(q, solutions):
    """The options that are the one number an equation has for x."""
    assert len(solutions) == 1, (q["prompt"], solutions)
    return lambda text: val(text) == solutions[0]


def rational(q, d):
    left, right = re.search(r"(?:satisfies|solution of) (.+?) = (.+?)\?$", q["prompt"]).groups()
    if d == "hard":                                         # a value that makes a denominator zero fails by itself
        return one_value(q, roots(left, right, span=range(-60, 61)))
    top, under = left.rsplit("/", 1)
    x = linear(top, f"{right}·{under}")
    assert val(under, x=x)
    return one_value(q, [x])


def radical(q, d):
    left, right = re.search(r"(?:satisfies|solution of|solutions does) (√.+?) = (.+?)(?: have)?\?$", q["prompt"]).groups()
    inside = left[1:]
    if d != "hard":
        return one_value(q, [x for x in range(-20, 160) if val(right, x=x) >= 0 and val(inside, x=x) == val(right, x=x) ** 2])
    # Counted on a fine grid: each solution is a change of sign of the difference of the two sides.
    under, side = (lambda x, a=val(e, x=0), b=val(e, x=1): float(a) + float(b - a) * x for e in (inside, right))
    gap = [under(x) ** 0.5 - side(x) for x in (n / 7 + 0.01 for n in range(-700, 700)) if under(x) >= 0]
    count = sum(a * b < 0 for a, b in zip(gap, gap[1:]))
    return lambda text: text == (*NONE, "Exactly three")[count]


def system(q, d):
    p = q["prompt"]
    if d == "hard":
        line, curve = re.search(r"the line y = (.+?) intersect the parabola y = (.+?) at", p).groups()
        # A line meets a parabola once when the gap between them is a perfect square: its least value is 0.
        def touches(k):
            a, b, c = (val(curve, x=x) - val(line, x=x, k=k) for x in (-1, 0, 1))
            top, slope = (a + c) / 2 - b, (c - a) / 2
            return b - slope * slope / (4 * top) == 0
        return lambda text: touches(val(text))
    curve, line = re.search(r"y = (.+?) and y = (.+?) (?:intersect|has two)", p).groups()
    found = roots(curve, line, span=range(-12, 13))
    assert len(found) == 2, p
    if d == "easy":
        return lambda text: {val(v) for v in text.split(" and ")} == set(found)
    return lambda text: val(text) == val(line, x=found[1])


def expressions(q, d):
    given = re.search(r"equivalent to (.+?)(?: for x .+)?\?$", q["prompt"]).group(1)
    return lambda text: all(val(text, x=x) == val(given, x=x) for x in POINTS)


def quartic(q, d):
    p = plain(q["prompt"])
    if d == "easy":
        left, right = re.search(r"of (.+?) = (.+?)\?", p).groups()
        found = roots(left, right, span=range(-31, 32))
        assert len(found) == 2 and (found[0] < 0 < found[1] or "greater" in p), p
        return lambda text: val(text) == found[1]
    left = re.search(r"(?:does|solutions of) (.+?) = 0", p).group(1).replace("⁴", "^4")
    found = roots(left, span=range(-31, 32))                                     # every solution of these is a whole number
    turns = [val(left, x=F(n, 2) + F(1, 9)) for n in range(-63, 64)]
    crossed = sum(a * b < 0 for a, b in zip(turns, turns[1:]))
    assert crossed <= len(found) <= crossed + 1, (p, found, crossed)          # 0 can be a solution where the graph only touches the axis
    if d == "medium":
        return lambda text: val(text) == len(found)
    return lambda text: val(text) == sum(x for x in found if x > 0)


def margin(q, d):
    p = q["prompt"]
    percent, me = map(int, re.search(r"(\d+)% .+? is (\d+) percentage points", p).groups())
    low, high = percent - me, percent + me
    if d == "easy":
        return lambda text: numbers(text) == [low, high]
    if d == "medium":
        def holds(text):
            v = numbers(text)[0]
            if text.startswith("It is unlikely that"):
                return not low <= v <= high
            if text.startswith("It is likely that more than"):
                return v <= low
            if text.startswith("It is likely that fewer than"):
                return v >= high
            assert text.startswith("It is certain that"), text
            return False                                    # a sample makes nothing certain
        return holds
    grows = {"twice as large": 2, "three times as large": 3, "four times as large": 4, "half as large": .5, "one fourth as large": .25}
    size = grows[re.search(r"population will be (.+?)\. Compared", p).group(1)]
    return lambda text: text.split(",")[0] == ("smaller" if size > 1 else "larger")


def estimate(q, d):
    n, k = (F(v.replace(",", "")) for v in re.search(r"sample of ([\d,]+) .+?, ([\d,]+) ", q["prompt"]).groups())
    whole = F(re.search(r"population has ([\d,]+) members", q["prompt"]).group(1).replace(",", ""))
    if d != "hard":
        return lambda text: numbers(text) == [whole * k / n]
    me = F(re.search(r"is (\d+) percentage points", q["prompt"]).group(1)) / 100
    assert abs(float(me) - 1.96 * float(k / n * (1 - k / n) / n) ** 0.5) < 0.0051, q["prompt"]      # the margin such a sample has
    return lambda text: numbers(text) == [whole * (k / n - me), whole * (k / n + me)]


def generalize(q, d):
    p = q["prompt"]
    if "Which sampling method" in p:
        return lambda text: "at random" in text
    if d == "medium":
        assert "uses the first" in p or re.search(r"surveys \d+ \w+ (at|in|on|who) ", p), p
        return lambda text: "may differ" in text
    if d == "hard":
        listed = re.search(r"list of all the (.+?), the researcher", p).group(1)
        return lambda text: text == f"All the {listed}"
    asked = re.search(r"random sample of (.+?) and finds", p).group(1).split()[0]
    return lambda text: text.startswith("All the ") and "'s " in text and asked in text and "Only" not in text


def design(q, d):
    if d == "easy":
        return lambda text: text.startswith("Concluding that") and " caused a difference in " in text
    if d == "medium":
        return lambda text: " is linked to " in text
    return lambda text: text.startswith("Choose ") and "at random, then assign each one at random" in text


def compare(q, d):
    p = q["prompt"]
    if d == "easy":
        a, b = (F(v.replace(",", "")) for v in re.search(r"Sample A has ([\d,]+) .+? B has ([\d,]+)\.", p).groups())
        return lambda text: text.startswith("Sample A's" if a > b else "Sample B's")
    if d == "medium":
        a, b, me = map(int, re.search(r"(\d+)% of Group 1 and (\d+)% of Group 2 .+? error of (\d+)", p).groups())
        apart = abs(a - b) > 2 * me
        assert apart or abs(a - b) <= me, p
        higher = f"The percentage is likely higher in the group with {max(a, b)}%"
        return lambda text: text.startswith(higher) if apart else "do not show a clear difference" in text or "show no clear difference" in text
    mean, me = map(int, re.search(r"is (\d+) \w+, with a margin of error of (\d+)", plain(p)).groups())
    return lambda text: text.startswith("The mean") and "likely between" in text and numbers(text)[-2:] == [mean - me, mean + me]


JUDGES = {g.ne_rational: rational, g.ne_radical: radical, g.ne_system: system, g.ne_expressions: expressions, g.ne_quartic: quartic,
          g.si_margin: margin, g.si_estimate: estimate, g.si_generalize: generalize, g.si_design: design, g.si_compare: compare}


class OneRightOption(unittest.TestCase):
    def tearDown(self):
        util.set_option_count(4)

    def test_every_option_of_every_family(self):
        for count in (4, 5):                                # the ACT has five
            util.set_option_count(count)
            for fn, judge in JUDGES.items():
                for d in registry.DIFFICULTIES:
                    rng = random.Random(f"gaps/{fn.__name__}/{d}/{count}")
                    for _ in range(DRAWS):
                        q = registry.run_family(fn, rng, d)
                        right = judge(q, d)
                        got = [c["id"] for c in q["choices"] if right(c["text"])]
                        self.assertEqual(got, [q["correct_choice"]], f"{fn.__name__}/{d}: {q['prompt']} {[c['text'] for c in q['choices']]}")
                        self.assertEqual(len({c["text"] for c in q["choices"]}), count)
                        self.assertFalse([c for c in q["choices"] if "Recheck the arithmetic" in c["rationale"] or "small arithmetic slip" in c["rationale"]],
                                         f"{fn.__name__}/{d}: too few wrong answers of its own: {q['prompt']}")


if __name__ == "__main__":
    unittest.main()
