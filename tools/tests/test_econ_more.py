"""The long-run cost curve and the payoff matrix of AP Microeconomics
(content_gen/econ_graphs.py: mg_lratc, mg_payoff).

Each answer is worked out a second time from what the question shows: the
points of the cost curve as drawn, or the cells of the payoff table as
printed, with the dominant strategies and Nash equilibria found by trying
every cell. None of it calls the family's own helpers.

Run from the repo root:  python3 -m unittest tools.tests.test_econ_more
"""
from __future__ import annotations

import re
import unittest

from tools.tests import helpers
from content_gen import econ_graphs, micro_gen, registry, util

TIERS = helpers.DIFFICULTIES


def draws(fn, tier, n, seed):
    util.set_option_count(5)                                  # AP Microeconomics has five answer choices
    try:
        return helpers.sample_family(fn, tier, n, seed=seed)
    finally:
        util.set_option_count(4)


def right(body):
    return next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])


def dollars(text):
    return float(re.sub(r"[$,]", "", text.split()[0]))


def whole(text):
    return [float(v.replace(",", "")) for v in re.findall(r"\d[\d,]*", text)]


class LongRunCostTests(unittest.TestCase):
    def check(self, body, tier):
        fig, p = body["stimulus"]["figure"], body["prompt"]
        pts = dict((x, y) for x, y in fig["lines"][0]["points"])
        low = min(pts.values())
        at_low = sorted(x for x, y in pts.items() if y == low)
        xs = sorted(pts)
        self.assertEqual(at_low, [x for x in xs if at_low[0] <= x <= at_low[-1]], "the lowest stretch is unbroken")
        for a, b in zip(xs, xs[1:]):                              # falling, then level, then rising
            self.assertTrue(pts[b] < pts[a] if b <= at_low[0] else pts[b] == pts[a] if b <= at_low[-1] else pts[b] > pts[a])
        if tier == "easy":
            want = {"economies": [xs[0], at_low[0]], "diseconomies": [at_low[-1], xs[-1]], "constant": [at_low[0], at_low[-1]]}
            kind = "diseconomies" if "diseconomies" in p else "economies" if "economies" in p else "constant"
            return self.only(body, lambda t: whole(t) == want[kind])
        if tier == "medium":
            return self.only(body, lambda t: whole(t) == [at_low[0]])
        q1, q2 = whole(p.split("output from")[1])[:2]
        self.only(body, lambda t: abs(dollars(t) - (pts[q2] * q2 - pts[q1] * q1)) < 1e-6)

    def only(self, body, holds):
        passing = [c["id"] for c in body["choices"] if holds(c["text"])]
        self.assertEqual(passing, [body["correct_choice"]], f"{body['prompt']}\n{[c['text'] for c in body['choices']]}")

    def test_answers_agree_with_the_curve_as_drawn(self):
        for tier in TIERS:
            answers = set()
            for body in draws(econ_graphs.mg_lratc, tier, 300, seed=7):
                self.check(body, tier)
                answers.add(right(body))
            self.assertGreaterEqual(len(answers), 8, tier)


class PayoffTests(unittest.TestCase):
    def game(self, body):
        t = body["stimulus"]["table"]
        cells = [[tuple(float(v) for v in re.findall(r"\$(\d+)", c)) for c in row[1:]] for row in t["rows"]]
        firms = (t["rows"][0][0].split(":")[0], t["headers"][1].split(":")[0])
        acts = [t["headers"][1].split(": ")[1], t["headers"][2].split(": ")[1]]
        self.assertEqual([r[0].split(": ")[1] for r in t["rows"]], acts)
        self.assertEqual(len({v for row in cells for c in row for v in c}), 8, "no two payoffs are equal")
        self.assertIn(f"{firms[0]}'s, then {firms[1]}'s", t["caption"])
        self.assertIn(f"Each cell gives {firms[0]}'s profit first, then {firms[1]}'s.", body["prompt"])
        # the whole matrix must fit across a phone: about 44 characters of labels in its widest row
        widest = max(len("".join(row)) for row in [t["headers"], *t["rows"]])
        self.assertLessEqual(widest, 34, t)
        return cells, firms, acts

    def only(self, body, holds):
        passing = [c["id"] for c in body["choices"] if holds(c["text"])]
        self.assertEqual(passing, [body["correct_choice"]], f"{body['prompt']}\n{body['stimulus']}\n{[c['text'] for c in body['choices']]}")

    def check(self, body, tier):
        cells, (fa, fb), acts = self.game(body)
        p = body["prompt"]
        low = list(acts)                                   # a choice is named in the prompt as the table names it
        nash = [(i, j) for i in (0, 1) for j in (0, 1)
                if cells[i][j][0] > cells[1 - i][j][0] and cells[i][j][1] > cells[i][1 - j][1]]
        if tier == "easy":
            m = re.search(rf"If {fa} chooses “(.+?)” and {fb} chooses “(.+?)”, what is (\w+)'s profit", p)
            i, j, k = low.index(m.group(1)), low.index(m.group(2)), (fa, fb).index(m.group(3))
            return self.only(body, lambda t: dollars(t) == cells[i][j][k] * 1000)
        if tier == "medium":
            best_a = next((acts[i] for i in (0, 1) if all(cells[i][j][0] > cells[1 - i][j][0] for j in (0, 1))), "none")
            best_b = next((acts[j] for j in (0, 1) if all(cells[i][j][1] > cells[i][1 - j][1] for i in (0, 1))), "none")
            return self.only(body, lambda t: t == f"{fa}: {best_a}; {fb}: {best_b}")
        self.assertIn(len(nash), (1, 2), "a Nash equilibrium")
        i, j = nash[0]
        if len(nash) == 2:
            self.assertIn("Which outcome", p)
            return self.only(body, lambda t: t.startswith("Two outcomes: the firms make " + ("the same choice" if i == j else "different choices")))
        if "Which outcome" in p:
            return self.only(body, lambda t: t == f"{fa}: {low[i]}; {fb}: {low[j]}")
        most = max(sum(cells[x][y]) for x in (0, 1) for y in (0, 1))
        self.only(body, lambda t: dollars(t) == (most - sum(cells[i][j])) * 1000)

    def test_answers_agree_with_the_table_as_printed(self):
        for tier in TIERS:
            answers = set()
            for body in draws(econ_graphs.mg_payoff, tier, 300, seed=7):
                self.assertEqual(body["stimulus"]["type"], "table")
                self.assertEqual(len({c["text"] for c in body["choices"]}), 5)
                self.check(body, tier)
                answers.add(right(body))
            self.assertGreaterEqual(len(answers), 4, tier)

    def test_every_answer_about_dominant_strategies_comes_up(self):
        seen = {tuple(part.endswith(": none") for part in right(b).split("; ")) for b in draws(econ_graphs.mg_payoff, "medium", 300, seed=3)}
        self.assertEqual(seen, {(True, True), (True, False), (False, True), (False, False)})

    def test_a_game_with_two_equilibria_comes_up(self):
        rows = [right(b) for b in draws(econ_graphs.mg_payoff, "hard", 300, seed=3) if "Which outcome" in b["prompt"]]
        self.assertTrue(0.08 < sum(r.startswith("Two outcomes") for r in rows) / len(rows) < 0.45)


class FiveChoiceTests(unittest.TestCase):
    """Every computed family of the course with five choices: five different ones, each wrong one with
    a note of its own kind, and none of the notes that say only "work it out again"."""

    def families(self):
        found = {}
        for by_tier in micro_gen.FAMILIES.values():
            for fns in by_tier.values():
                for fn in fns:
                    if fn.__module__.endswith(("micro_gen", "econ_graphs")) and registry.family_name(fn) != "mg_ppc":   # shared, tested with Macroeconomics
                        found[registry.family_name(fn)] = fn
        return found

    def test_five_different_options_and_notes(self):
        for name, fn in self.families().items():
            for tier in TIERS:
                for body in draws(fn, tier, 60, seed=17):
                    self.assertEqual(len({c["text"] for c in body["choices"]}), 5, (name, tier, body["prompt"]))
                    notes = [c.get("rationale") or (body.get("distractor_rationales") or {}).get(c["id"]) for c in body["choices"]]
                    self.assertTrue(all(notes), (name, body["prompt"]))
                    self.assertNotIn("Recheck the arithmetic step by step.", notes, (name, tier, body["prompt"]))


class RegistrationTests(unittest.TestCase):
    def test_the_families_are_in_the_course(self):
        names = {registry.family_name(fn) for by_tier in micro_gen.FAMILIES.values() for fns in by_tier.values() for fn in fns}
        self.assertLessEqual({"mg_lratc", "mg_payoff"}, names)


if __name__ == "__main__":
    unittest.main()
