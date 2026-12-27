"""The second group of exams: PSAT, AP Statistics, World History, U.S. Government,
Psychology, Human Geography, Biology and English Language."""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from content_gen import (apush_gen, bio_gen, calc_topics, chem_gen, concept_gen, exam_plans, gov_gen, hug_gen,  # noqa: E402
                         lang_gen, physics_gen, precalc_topics, psych_gen, stats_gen, world_gen)
from content_gen.ap_exams import COURSES  # noqa: E402
from content_gen.teaching_ap2 import TEACHING_AP2  # noqa: E402
from tests import helpers  # noqa: E402

NEW = [stats_gen, psych_gen, hug_gen, gov_gen, world_gen, bio_gen, lang_gen]
NEW_IDS = {"apstats", "appsych", "aphug", "apgov", "apworld", "apbio", "aplang"}


class FamilyTests(unittest.TestCase):
    def test_every_family_builds_valid_questions(self):
        for mod in NEW:
            with self.subTest(module=mod.__name__):
                helpers.check_family_table(self, mod.FAMILIES, samples=20, min_families=3)

    def test_skill_ids_are_unique_across_every_exam(self):
        taken = set(exam_plans.SKILL_TITLES)
        for mod in (calc_topics, precalc_topics, physics_gen, chem_gen, apush_gen):
            taken |= set(mod.FAMILIES)
        seen = {}
        for mod in NEW:
            for skill in mod.FAMILIES:
                self.assertNotIn(skill, taken, f"{mod.__name__}: {skill} is already another exam's skill")
                self.assertNotIn(skill, seen, f"{skill}: {mod.__name__} and {seen.get(skill)}")
                seen[skill] = mod.__name__

    def test_statistics_answers_are_numerically_right(self):
        rng = random.Random(3)
        for _ in range(200):
            body = stats_gen.sm_mean(rng, "easy")
            # "…standard deviation S. For random samples of size N…" → S/√N
            words = body["prompt"].replace(",", "").split()
            sd = float(words[words.index("deviation") + 1].rstrip("."))
            n = int(words[words.index("size") + 1].rstrip(","))
            right = next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])
            self.assertAlmostEqual(float(right.replace("−", "-")), sd / n ** 0.5, places=2)
        for z, p in ((0, 0.5), (1, 0.8413), (1.96, 0.975), (-1, 0.1587)):
            self.assertAlmostEqual(stats_gen.phi(z), p, places=4)


class ConceptTableTests(unittest.TestCase):
    def test_tables_are_large_enough_and_do_not_give_the_answer_away(self):
        self.assertGreaterEqual(len(concept_gen.ROWS), 45)
        for skill, rows in concept_gen.ROWS.items():
            self.assertGreaterEqual(len(rows), 10, skill)
            self.assertGreaterEqual(len({r[4] for r in rows}), 2, skill)
            for term, definition, first, second, _ in rows:
                for field in (definition, first, second):
                    self.assertNotIn(term.lower(), field.lower(), f"{skill}: '{term}' appears in its own clue")
                self.assertNotEqual(first, second, skill)
            for field in (1, 2, 3):
                texts = [r[field] for r in rows]
                self.assertEqual(len(set(texts)), len(texts), f"{skill}: repeated text in column {field}")

    def test_concept_questions_use_other_rows_as_wrong_answers(self):
        rng = random.Random(1)
        skill, rows = next(iter(concept_gen.ROWS.items()))
        terms = {concept_gen.cap(r[0]) for r in rows}
        define = concept_gen.families(rows, "t", ["x"])["easy"][0]
        for d in helpers.DIFFICULTIES:
            body = define(rng, d)
            self.assertEqual(len(body["choices"]), 4)
            self.assertTrue({c["text"] for c in body["choices"]} <= terms)


class WorldHistoryTests(unittest.TestCase):
    def test_topics_have_dated_developments_and_units_have_passages(self):
        units = {}
        for skill, (unit, title, rows) in world_gen.TOPICS.items():
            self.assertGreaterEqual(len(rows), 8, skill)
            dated = [e for e in rows if e[1]]
            self.assertGreaterEqual(len(dated), 4, skill)
            self.assertEqual(len({e[0] for e in rows}), len(rows), skill)
            for e in dated:
                self.assertTrue(1100 <= e[1] <= 2010, e[0])
            units.setdefault(unit, []).append(skill)
        self.assertEqual(sorted(units), list(range(1, 10)))
        # one source passage per unit, attached to the unit's first topic
        self.assertEqual({world_gen.TOPICS[s][0] for s in world_gen.SOURCES}, set(range(1, 10)))
        for unit, skills in units.items():
            self.assertIn(skills[0], world_gen.SOURCES)


class CatalogTests(unittest.TestCase):
    def test_new_courses_are_complete(self):
        courses = {c.id: c for c in COURSES}
        self.assertTrue(NEW_IDS <= set(courses))
        families = {}
        for mod in NEW:
            families.update(mod.FAMILIES)
        for cid in NEW_IDS:
            course = courses[cid]
            self.assertGreaterEqual(len(course.skills), 10, cid)
            self.assertEqual(len(set(course.skills)), len(course.skills), cid)
            plan = course.plan()
            for skill in course.skills:
                self.assertIn(skill, families, f"{cid}: no families for {skill}")
                self.assertIn(skill, plan.skill_titles, f"{cid}: no title for {skill}")
                card = TEACHING_AP2[skill]
                self.assertGreaterEqual(len(card["screens"]), 2, skill)
                self.assertGreaterEqual(len(card["key_points"]), 2, skill)

    def test_multiple_choice_layouts(self):
        layout = {c.id: [(m[1], m[2]) for m in c.modules] for c in COURSES}
        self.assertEqual(layout["apstats"], [(42, 90)])
        self.assertEqual(layout["appsych"], [(75, 90)])
        self.assertEqual(layout["aphug"], [(60, 60)])
        self.assertEqual(layout["apgov"], [(55, 80)])
        self.assertEqual(layout["apworld"], [(55, 55)])
        self.assertEqual(layout["apbio"], [(60, 90)])
        self.assertEqual(layout["aplang"], [(45, 60)])

    def test_the_psat_is_the_sat_plan_with_its_own_seed_and_scope(self):
        sat, psat = exam_plans.PLANS["sat"], exam_plans.PLANS["psat"]
        # The same skills but circles and the evaluation of samples and studies, which only the SAT
        # has, and concision, which is no skill of the suite (v3.20.0; until then the same list).
        left_out = {"circles", "statistical_inference", "concision"}
        self.assertEqual([s.skill for s in psat.skills], [s.skill for s in sat.skills if s.skill not in left_out])
        self.assertTrue(left_out < {s.skill for s in sat.skills})
        self.assertNotEqual(psat.seed, sat.seed)
        self.assertEqual(psat.exam_id, "psat")


if __name__ == "__main__":
    unittest.main()
