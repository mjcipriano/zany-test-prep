"""AP Psychology by official topic: the computed families worked out again from what a student sees,
and the hand-written sets checked for shape, for the arithmetic they quote and for length.

Run from the repo root:  python3 -m unittest tools.tests.test_topics_appsych
"""
from __future__ import annotations

import collections
import math
import random
import re
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import topics, topics_appsych, topics_appsych2, topics_appsych3, util
from content_gen.ap_core import retrying

MODULES = (topics_appsych, topics_appsych2, topics_appsych3)
SETS = [s for m in MODULES for s in m.SETS["appsych"]]
DRAWS = 250


def draws(fn, tier):
    util.set_option_count(4)
    rng = random.Random(f"{fn.__name__}/{tier}")
    fn = retrying(fn)
    for _ in range(DRAWS):
        q = fn(rng, tier)
        options = [c["text"] for c in q["choices"]]
        yield q, options, next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"])


def number(s):
    return float(re.search(r"-?[\d.]+", s.replace(",", ""))[0])


def schedule(points):
    """The kind of schedule, read from a cumulative record alone."""
    slope = [(y2 - y1) / (x2 - x1) for (x1, y1), (x2, y2) in zip(points, points[1:]) if x2 > x1]
    fast = max(slope)
    if min(slope) == 0:
        return "Fixed-ratio"                          # runs broken by level stretches
    if min(slope) < 0.3 * fast:
        return "Fixed-interval"                       # slow after a reward, fast before the next
    return "Variable-ratio" if sum(slope) / len(slope) > 40 else "Variable-interval"


class FamilyTests(unittest.TestCase):
    def test_schedules_can_be_told_from_the_graph(self):
        for tier in ("easy", "medium", "hard"):
            for q, options, right in draws(topics_appsych2.schedule_graph, tier):
                fig = q["stimulus"].get("figure")
                if fig is None:
                    n = int(re.search(r"every (\d+)", q["prompt"])[1])
                    total = int(re.search(r"(?:has|bought) (?:shaped|bought|collected)? ?(\d+)|collected (\d+)", q["prompt"])[0].split()[-1])
                    self.assertEqual(right, f"{total // n}, on a fixed-ratio schedule")
                    continue
                kinds = [schedule(ln["points"]) for ln in fig["lines"]]
                if tier == "easy":
                    self.assertEqual(right, kinds[0])
                elif tier == "hard":
                    self.assertEqual(right, f"Rat A: {kinds[0].lower()}; Rat B: {kinds[1].lower()}")
                else:
                    sign = {"Fixed-interval": "a set time", "Variable-interval": "keeps changing, so", "Fixed-ratio": "full set of pecks", "Variable-ratio": "Any peck"}
                    self.assertIn(sign[kinds[0]], right)

    def test_the_two_steady_lines_are_never_offered_for_one_line(self):
        """A variable-ratio and a variable-interval record are both steady; a single line has nothing to be compared with."""
        for q, options, right in draws(topics_appsych2.schedule_graph, "easy"):
            if right.startswith("Variable"):
                self.assertEqual(sum(o.startswith("Variable") for o in options), 1, options)
        for q, options, right in draws(topics_appsych2.schedule_graph, "medium"):
            if q["stimulus"].get("figure") and ("Any peck" in right or "keeps changing" in right):
                self.assertEqual(sum("Any peck" in o or "keeps changing" in o for o in options), 1, options)
        for q, options, right in draws(topics_appsych2.schedule_graph, "hard"):
            keys = re.findall(r": ([\w-]+)", right)
            for o in options:
                for key, offered in zip(keys, re.findall(r": ([\w-]+)", o)):
                    self.assertFalse(key != offered and key.startswith("variable") and offered.startswith("variable"), options)

    def test_a_reward_is_marked_where_the_schedule_gives_it(self):
        for q, _, right in draws(topics_appsych2.schedule_graph, "easy"):
            fig = q["stimulus"]["figure"]
            line = {tuple(p) for p in fig["lines"][0]["points"]}
            marks = [(p["x"], p["y"]) for p in fig["points"]]
            self.assertTrue(set(marks) <= line)
            gaps = {round(b[0] - a[0], 2) for a, b in zip([(0, 0), *marks], marks)}
            steps = {b[1] - a[1] for a, b in zip([(0, 0), *marks], marks)}
            if right == "Fixed-interval":
                self.assertEqual(len(gaps), 1)
            elif right == "Fixed-ratio":
                self.assertEqual(len(steps), 1)
            else:
                self.assertGreater(len(gaps), 1)

    def test_forgetting_curve(self):
        for tier in ("easy", "medium", "hard"):
            for q, options, right in draws(topics_appsych2.forgetting_curve, tier):
                y = dict(map(tuple, q["stimulus"]["figure"]["lines"][0]["points"]))
                if m := re.search(r"forgotten after (\d)", q["prompt"]):
                    self.assertEqual(right, f"{100 - y[int(m[1])]}%")
                elif tier == "medium":
                    a, b = map(int, re.findall(r"\((\d+) points\)", right))
                    self.assertEqual((a, b), (y[0] - y[1], y[3] - y[6]))
                    self.assertGreater(a, b)
                elif m := re.search(r"There were (\d+)", q["prompt"]):
                    n = int(m[1])
                    self.assertLessEqual(abs(number(right) - n * (y[1] - y[7]) / 100), 1)
                    others = [number(o) for o in options if o != right]
                    self.assertTrue(all(abs(v - n * (y[1] - y[7]) / 100) > 1.5 for v in others), options)
                else:
                    self.assertIn("fall more slowly", right)

    def test_ratio_iq(self):
        for tier in ("easy", "medium", "hard"):
            for q, options, right in draws(topics_appsych2.ratio_iq, tier):
                iq = {n: int(m) * 100 / int(c) for n, c, m in q["stimulus"]["table"]["rows"]}
                if tier == "easy":
                    self.assertEqual(number(right), iq[re.search(r"What is (\w+)'s", q["prompt"])[1]])
                elif tier == "medium":
                    self.assertEqual(right, f"{max(iq, key=iq.get)}, with {max(iq.values()):.0f}")
                else:
                    age, mental = map(int, re.search(r"a person of (\d+) has a “mental age” of (\d+)", q["prompt"]).groups())
                    self.assertEqual(right, f"{mental * 100 // age}; the formula does not work for adults")

    def test_effect_sizes_and_p_values(self):
        for tier in ("easy", "medium", "hard"):
            for q, options, right in draws(topics_appsych.effect_table, tier):
                rows = {r[0]: r[1:] for r in q["stimulus"]["table"]["rows"]}
                sig = lambda k: rows[k][1].startswith("<") or float(rows[k][1]) < 0.05
                size = lambda k: float(rows[k][0])
                word = lambda v: "Small" if v <= 0.2 else "Medium" if 0.3 <= v <= 0.7 else "Large" if v >= 0.8 else None
                for k, (d, p, n) in rows.items():       # the printed p fits the effect and the number of people
                    t = float(d) * math.sqrt(number(n) / 4)
                    self.assertEqual(sig(k), t > {8: 2.447, 20: 2.101, 24: 2.074}.get(int(number(n)), 1.98), rows)
                if "largest effect" in q["prompt"]:
                    self.assertEqual(right, max(rows, key=size))
                elif m := re.search(r"effect size for “(.+?)”", q["prompt"]):
                    self.assertEqual(right, word(size(m[1])))
                elif "Which result" in q["prompt"]:
                    want = "Small" if "small" in q["prompt"] else "Medium"
                    self.assertEqual([right], [k for k in rows if sig(k) and word(size(k)) == want])
                else:
                    k = re.search(r"result for “(.+?)”", q["prompt"])[1]
                    self.assertEqual(right, ("The difference is unlikely to be chance alone" if sig(k) else "The difference could easily be chance") + f", and it is {word(size(k)).lower()}")


def tables(stim):
    for part in (stim or {}).get("parts", []):
        yield from tables(part)
    if (stim or {}).get("table"):
        yield stim["table"]


class SetTests(unittest.TestCase):
    def test_every_question_has_three_different_wrong_answers_with_notes(self):
        seen = collections.Counter()
        for s in SETS:
            for skill, sub, prompt, right, wrong, why in s["questions"]:
                with self.subTest(set=s["id"], prompt=prompt[:60]):
                    self.assertEqual(len({right, *(w for w, _ in wrong)}), 4)
                    self.assertEqual(len({n for _, n in wrong}), 3, "two wrong answers share a note")
                    self.assertTrue(all(len(n) >= 15 for _, n in wrong))
                    self.assertGreater(len(why), 40)
                    seen[prompt] += 1
        self.assertEqual([p for p, n in seen.items() if n > 1], [])

    def test_a_single_study_counts_as_a_data_question_and_a_set_does_not(self):
        """The practice test deals sets by "by-topic" and single questions on data by "data-question"."""
        for s in topics.build_sets("appsych"):
            tags = {t for _, q in s["questions"] for t in q["tags"]}
            self.assertEqual("data-question" in tags, len(s["questions"]) == 1 and s["questions"][0][1].get("stimulus") is not None, s["id"])
        groups = sum(len(s["questions"]) == 3 for s in SETS)
        self.assertGreaterEqual(groups, 25)             # five sets a test, for at least five tests

    def test_tables_fit_a_phone(self):
        for s in SETS:
            for t in tables(s["source"]):
                cols = zip(t["headers"], *t["rows"])
                width = sum(max(8.2 * len(h), *(7.4 * len(str(c)) for c in cells)) + 18 for h, *cells in cols)
                self.assertLessEqual(width, 312, s["id"])

    def test_neither_length_gives_the_answer(self):
        groups = collections.defaultdict(list)
        for s in SETS:
            for skill, _, _, right, wrong, _ in s["questions"]:
                sizes = [len(w) for w, _ in wrong]
                row = (len(right) > max(sizes), len(right) < min(sizes))
                groups["all"].append(row)
                groups[skill].append(row)
        for name, rows in groups.items():
            for end in (0, 1):
                self.assertLess(sum(r[end] for r in rows) / len(rows), 0.36 if name == "all" else 0.42, name)

    def test_numbers_that_the_explanations_quote(self):
        """Every share worked out from counts in a table, checked against the counts."""
        self.assertEqual(round(100 * 203 / 812), 25)                     # the crosswalk
        self.assertEqual(round(100 * 1240 / 6000), 21)                   # surveys returned
        self.assertEqual((round(100 * 84 / 300), round(100 * 51 / 300)), (28, 17))   # invitations
        self.assertEqual(round(100 / 6), 17)                             # guessing among six words
        self.assertTrue(abs(31 / 60 - 1 / 2) < 0.03 and abs(16 / 60 - 1 / 4) < 0.03)
        # printed p values fit the printed means and sample sizes (one-way analysis of variance; critical F(2, 87) at .02 is 4.1)
        means, sds, n = (11.2, 12.9, 14.1), (3.9, 4.1, 4.0), 30
        grand = sum(means) / 3
        f = n * sum((m - grand) ** 2 for m in means) / 2 / (sum(s * s for s in sds) / 3)
        self.assertTrue(3.7 < f < 4.4, f)
        self.assertGreater(0.31 * math.sqrt(1238 / (1 - 0.31 ** 2)), 3.3)  # r = .31 among 1,240 people: p < .001


if __name__ == "__main__":
    unittest.main()
