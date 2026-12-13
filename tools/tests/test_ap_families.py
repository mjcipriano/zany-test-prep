"""Tests for the AP course families, the SAT/ACT gap families and the AP
catalog (ap_exams.py).

Run from the repo root:  python3 -m unittest discover -s tools/tests -t .
"""
from __future__ import annotations

import json
import random
import unittest

from jsonschema import Draft7Validator

from tools.tests import helpers
from content_gen import (ap_core, calc_bc, calc_gen, exam_plans, gaps_gen, precalc_gen, registry, util)
from content_gen.ap_exams import AP_TITLES, COURSES
from content_gen.teaching_ap import TEACHING_AP
from generate_content import load_families, load_teaching

MODULES = [calc_gen, calc_bc, precalc_gen, gaps_gen]
_LESSON_SCHEMA = json.loads((helpers.ROOT / "content" / "schemas" / "lesson.schema.json").read_text())
_CARD_SCHEMA = _LESSON_SCHEMA["properties"]["teaching_card"]


class FamilyTableTests(unittest.TestCase):
    def test_every_family_is_valid_on_every_tier(self):
        for mod in MODULES:
            with self.subTest(module=mod.__name__):
                helpers.check_family_table(self, mod.FAMILIES, samples=30, min_families=4)

    def test_families_vary(self):
        # A lesson draws 12 items from 4-7 families, so each family needs a
        # handful of distinct items per tier.
        for mod in MODULES:
            for skill, by_diff in mod.FAMILIES.items():
                for diff in helpers.DIFFICULTIES:
                    for fn in by_diff[diff]:
                        bodies = helpers.sample_family(fn, diff, 60, seed=3)
                        unique = len({util.item_signature_full(b) for b in bodies})
                        self.assertGreaterEqual(unique, 4, f"{skill}/{diff}/{registry.family_name(fn)}")

    def test_gap_families_fill_five_choices(self):
        # nonlinear_equations, matrices_vectors and trig_functions are on the
        # ACT, whose Math section has five choices.
        util.set_option_count(5)
        self.addCleanup(util.set_option_count, 4)
        table = {**{k: gaps_gen.FAMILIES[k] for k in ("nonlinear_equations", "matrices_vectors")},
                 "trig_functions": precalc_gen.FAMILIES["trig_functions"]}
        for skill, by_diff in table.items():
            for diff in helpers.DIFFICULTIES:
                for fn in by_diff[diff]:
                    for b in helpers.sample_family(fn, diff, 40, seed=5):
                        self.assertEqual(len(b["choices"]), 5, f"{skill}/{diff}/{registry.family_name(fn)}")

    def test_numeric_answers_are_exact(self):
        rng = random.Random(2)
        for _ in range(200):
            b = calc_gen.in_definite(rng, rng.choice(helpers.DIFFICULTIES))
            right = next(c["text"] for c in b["choices"] if c["id"] == b["correct_choice"])
            self.assertRegex(right, r"^-?\d+(/\d+)?$")


class HelperTests(unittest.TestCase):
    def test_formatting(self):
        self.assertEqual(ap_core.pi(ap_core.F(3, 2)), "3π/2")
        self.assertEqual(ap_core.pi(1), "π")
        self.assertEqual(ap_core.pi(-1), "−π")
        self.assertEqual(ap_core.pi(0), "0")
        self.assertEqual(ap_core.root(12), "2√3")
        self.assertEqual(ap_core.root(49), "7")
        self.assertEqual(ap_core.poly([3, -2, 5]), "3x² − 2x + 5")
        self.assertEqual(ap_core.coef(-1, "x"), "−x")
        self.assertEqual(ap_core.sup(12), "¹²")

    def test_text_pads_when_distractors_collide(self):
        rng = random.Random(1)
        body = ap_core.text(rng, "Which value is it?", "12π cm", [("12π cm", "same"), ("6π cm", "half")],
                            sub="x", why="Because it is.")
        texts = [c["text"] for c in body["choices"]]
        self.assertEqual(len(texts), len(set(texts)))
        self.assertGreaterEqual(len(texts), 4)

    def test_full_signature_sees_the_table(self):
        a = {"prompt": "How many?", "choices": [{"text": "1"}],
             "stimulus": {"type": "table", "table": {"headers": ["x", "1"], "rows": [["f", "2"]]}}}
        b = json.loads(json.dumps(a))
        b["stimulus"]["table"]["rows"] = [["f", "3"]]
        self.assertEqual(util.item_signature(a), util.item_signature(b))
        self.assertNotEqual(util.item_signature_full(a), util.item_signature_full(b))

    def test_authored_family_serves_its_pool(self):
        items = [ap_core.Item(f"Question {i}?", "Right", [("Wrong A", "no"), ("Wrong B", "no"), ("Wrong C", "no")],
                              "Because.") for i in range(5)]
        fn = ap_core.authored("demo_pool", "demo", {d: items for d in helpers.DIFFICULTIES})
        self.assertEqual(registry.family_name(fn), "demo_pool")
        prompts = {registry.run_family(fn, random.Random(s), "easy")["prompt"] for s in range(40)}
        self.assertEqual(len(prompts), 5)


class CatalogTests(unittest.TestCase):
    def test_every_course_has_a_plan_families_titles_and_teaching(self):
        families, teaching = load_families(), load_teaching()
        for course in COURSES:
            plan = exam_plans.PLANS[course.id]
            self.assertEqual([s.skill for s in plan.skills], course.skills)
            self.assertEqual(len(set(course.skills)), len(course.skills), course.id)
            for skill in course.skills:
                self.assertIn(skill, families, f"{course.id}: no families for {skill}")
                self.assertIn(skill, plan.skill_titles)
                self.assertIn(skill, teaching, f"{course.id}: no teaching card for {skill}")
            total = sum(n for _, n, _ in course.modules)
            self.assertGreaterEqual(36 * len(course.skills), total, f"{course.id}: practice test too long")

    def test_exam_yaml_matches_the_catalog(self):
        import yaml
        for course in COURSES:
            exam = yaml.safe_load((helpers.ROOT / "content" / "exams" / course.id / "exam.yaml").read_text())
            want = course.exam_yaml()
            for key in ("exam_name", "display_name", "domains", "timed_test", "scoring", "validation"):
                self.assertEqual(exam[key], want[key], f"{course.id}: {key} (re-run tools/scaffold_exams.py)")
            skills = yaml.safe_load((helpers.ROOT / "content" / "exams" / course.id / "skills.yaml").read_text())
            listed = [s["id"] for d in skills["domains"] for sec in d["sections"] for s in sec["skills"]]
            self.assertEqual(listed, course.skills)

    def test_teaching_cards_match_the_lesson_schema(self):
        validator = Draft7Validator(_CARD_SCHEMA)
        for skill, c in TEACHING_AP.items():
            self.assertEqual([e.message for e in validator.iter_errors(c)], [], skill)
            self.assertGreaterEqual(len(c["screens"]), 2, skill)
        self.assertTrue(set(AP_TITLES) <= set(TEACHING_AP) | set(exam_plans.SKILL_TITLES))

    def test_isolated_skills_leave_the_rest_of_an_exam_unchanged(self):
        # The SAT's first lesson is generated before any isolated skill runs,
        # and isolated skills draw from their own RNG: dropping them must not
        # change it.
        from dataclasses import replace
        from generate_content import Builder
        plan = exam_plans.SAT_PLAN
        trimmed = replace(plan, skills=[s for s in plan.skills if not s.isolated])
        families, teaching = load_families(), load_teaching()
        full, base = Builder(plan, families, teaching), Builder(trimmed, families, teaching)
        full.build_lessons()
        base.build_lessons()
        for lid, qs in base.questions_by_lesson.items():
            self.assertEqual(json.dumps(qs, sort_keys=True),
                             json.dumps(full.questions_by_lesson[lid], sort_keys=True), lid)
        util.set_option_count(4)


if __name__ == "__main__":
    unittest.main()
