"""Which exam gets which hard-tier screens (tools/content_gen/hard_lessons.py)."""
from __future__ import annotations

import unittest
from unittest import mock

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import exam_plans, hard_lessons


def _screens(title):
    return [hard_lessons.screen(title, "A body long enough to be a teaching screen.", ["one", "two"])]


def _with(*mods):
    return mock.patch.object(hard_lessons, "modules", lambda: list(mods))


class LoadTests(unittest.TestCase):
    def test_a_module_for_one_exam_stays_out_of_the_others(self):
        with _with(("precalc", {"polynomials": _screens("Precalculus")}, ("apprecalc",)),
                   ("stats", {"inference": _screens("Statistics")}, None)):
            self.assertEqual(hard_lessons.load("apprecalc")["polynomials"][0]["title"], "Precalculus")
            for exam in ("sat", "psat", "psat89", "act"):
                self.assertNotIn("polynomials", hard_lessons.load(exam))
                self.assertIn("inference", hard_lessons.load(exam))
            self.assertEqual(set(hard_lessons.load()), {"inference"})

    def test_two_modules_may_have_one_skill_for_different_exams(self):
        with _with(("precalc", {"polynomials": _screens("Precalculus")}, ("apprecalc",)),
                   ("sat_math", {"polynomials": _screens("SAT")}, ("sat", "psat", "psat89"))):
            self.assertEqual(hard_lessons.load("apprecalc")["polynomials"][0]["title"], "Precalculus")
            self.assertEqual(hard_lessons.load("psat89")["polynomials"][0]["title"], "SAT")
            self.assertEqual(hard_lessons.load("act"), {})

    def test_two_modules_for_the_same_exam_may_not(self):
        for exams in (("apprecalc", "act"), None):
            with _with(("precalc", {"polynomials": _screens("Precalculus")}, ("apprecalc",)),
                       ("act", {"polynomials": _screens("ACT")}, exams)):
                with self.assertRaisesRegex(ValueError, "written twice"):
                    hard_lessons.load("apprecalc")
                hard_lessons.load("act")

    def test_the_modules_written_so_far_load_for_every_exam(self):
        exams = set(exam_plans.PLANS)
        for name, hard, only in hard_lessons.modules():
            self.assertTrue(hard, name)
            self.assertLessEqual(set(only or ()), exams, f"{name}: EXAMS names an exam that does not exist")
        for exam in exams:
            hard_lessons.load(exam)


class TierTests(unittest.TestCase):
    CARD = {"title": "Topic", "body": "b", "key_points": ["k"],
            "screens": [{"title": t, "body": "b"} for t in ("Summary", "Formulas", "More", "Extra")]}

    def titles(self, tier, hard, added=()):
        out = hard_lessons.for_tier(self.CARD, "s", tier, {"s": hard} if hard else {}, added)
        return [s["title"] for s in out["screens"]]

    def test_the_easier_tiers_keep_the_whole_card(self):
        for tier in ("easy", "medium"):
            self.assertEqual(self.titles(tier, _screens("Plan")), ["Summary", "Formulas", "More", "Extra"])
        self.assertEqual(self.titles("hard", None), ["Summary", "Formulas", "More", "Extra"])

    def test_a_hard_lesson_fills_up_with_the_cards_other_screens(self):
        plan = _screens("Plan") + _screens("Example")
        self.assertEqual(self.titles("hard", plan), ["Summary", "Plan", "Example", "Formulas", "More"])
        self.assertEqual(self.titles("hard", plan, _screens("Data")), ["Summary", "Plan", "Example", "Formulas", "Data"])
        self.assertEqual(self.titles("hard", plan + _screens("Third"), _screens("Data")),
                         ["Summary", "Plan", "Example", "Third", "Data"])
        with self.assertRaises(ValueError):
            self.titles("hard", plan + plan, _screens("Data"))


if __name__ == "__main__":
    unittest.main()
