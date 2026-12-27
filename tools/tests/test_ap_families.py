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
from content_gen import (ap_core, apush_gen, calc_bc, calc_gen, calc_topics, chem_gen, exam_plans, gaps_gen,
                         physics_gen, precalc_gen, precalc_sequences, precalc_topics, registry, util)
from content_gen.ap_exams import AP_TITLES, COURSES
from content_gen.teaching_ap import TEACHING_AP
from generate_content import load_families, load_teaching

NUMERIC = [calc_topics, precalc_topics, precalc_sequences, precalc_gen, gaps_gen]
STEMMED = [physics_gen, chem_gen, apush_gen]
MODULES = NUMERIC + STEMMED
# Modules whose skills belong to AP courses only.
AP_ONLY = [calc_topics, precalc_topics, precalc_sequences, physics_gen, chem_gen, apush_gen]
_LESSON_SCHEMA = json.loads((helpers.ROOT / "content" / "schemas" / "lesson.schema.json").read_text())
_CARD_SCHEMA = _LESSON_SCHEMA["properties"]["teaching_card"]


class FamilyTableTests(unittest.TestCase):
    def test_every_family_is_valid_on_every_tier(self):
        for mod in MODULES:
            with self.subTest(module=mod.__name__):
                # a topic-level skill has at least three families (the validator's floor for a lesson)
                helpers.check_family_table(self, mod.FAMILIES, samples=30, min_families=3)

    def test_families_vary(self):
        # A lesson draws 12 items from 3-7 families, so each family needs a
        # handful of distinct items per tier.
        for mod in NUMERIC:
            for skill, by_diff in mod.FAMILIES.items():
                for diff in helpers.DIFFICULTIES:
                    for fn in by_diff[diff]:
                        bodies = helpers.sample_family(fn, diff, 60, seed=3)
                        unique = len({util.item_signature_full(b) for b in bodies})
                        self.assertGreaterEqual(unique, 4, f"{skill}/{diff}/{registry.family_name(fn)}")

    def test_each_tier_has_enough_distinct_questions_for_a_lesson(self):
        # The sciences and history de-duplicate on the question stem and mix
        # small hand-written pools with generators, so count stems per tier:
        # a 12-question lesson needs them, with room to spare.
        for mod in STEMMED:
            for skill, by_diff in mod.FAMILIES.items():
                for diff in helpers.DIFFICULTIES:
                    stems = set()
                    for fn in by_diff[diff]:
                        stems |= {util.item_signature_stem(b) for b in helpers.sample_family(fn, diff, 80, seed=3)}
                    self.assertGreaterEqual(len(stems), 18, f"{skill}/{diff}")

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

    def test_ap_skill_ids_do_not_collide_with_other_exams(self):
        # registry.merge() extends a skill's family list, so an AP topic that
        # reused a SAT/ACT skill id would mix the two exams' questions (and
        # its teaching card would replace theirs).
        from content_gen import math_act, math_extra, math_gen, rw_act, rw_extra, rw_gen, science_gen
        from content_gen.teaching import TEACHING
        taken = set(exam_plans.SKILL_TITLES) | set(TEACHING)
        for mod in (math_gen, math_extra, rw_gen, rw_extra, math_act, rw_act, science_gen, gaps_gen):
            taken |= set(getattr(mod, "FAMILIES", None) or {})
        seen = {}
        for mod in AP_ONLY:
            for skill in mod.FAMILIES:
                self.assertNotIn(skill, taken, f"{mod.__name__}: {skill} is a SAT/ACT skill id")
                self.assertNotIn(skill, seen, f"{skill} is defined in {mod.__name__} and {seen.get(skill)}")
                seen[skill] = mod.__name__
        self.assertEqual(calc_gen.FAMILIES, {})   # the calculus tables live in calc_topics
        self.assertEqual(calc_bc.FAMILIES, {})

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


class ScienceAndHistoryTests(unittest.TestCase):
    def test_quantities_carry_units_and_stay_physical(self):
        """Padded options are scaled copies of the answer, never negative times
        or masses, and every option of a physics question has the unit."""
        rng = random.Random(5)
        for _ in range(200):
            b = physics_gen.kn_freefall(rng, rng.choice(helpers.DIFFICULTIES))
            for c in b["choices"]:
                self.assertRegex(c["text"], r"^[0-9.]+ (s|m|m/s)$")

    def test_unit_formatting(self):
        fmt = physics_gen._u("m/s")
        self.assertEqual(fmt(12), "12 m/s")
        self.assertEqual(fmt(-2.5), "−2.5 m/s")
        self.assertEqual(fmt(1 / 3), "0.333 m/s")
        self.assertEqual(fmt(61.25), "61.25 m/s")
        self.assertEqual(physics_gen._u("%")(60), "60%")
        self.assertEqual(chem_gen.sci(3.01, 23), "3.01 × 10²³")
        self.assertEqual(chem_gen.sci(1, -5), "1 × 10⁻⁵")

    def test_chemistry_tables_are_consistent(self):
        for m1, m2, p1, avg, _ in chem_gen.ISOTOPE_PAIRS:
            self.assertAlmostEqual(m1 * p1 / 100 + m2 * (100 - p1) / 100, avg, places=6)
        for _, _, part, whole, pct in chem_gen.PERCENTS:
            self.assertAlmostEqual(100 * part / whole, pct, places=6)
        for emp, em, mm, mol in chem_gen.MOLECULAR:
            self.assertEqual(chem_gen._scale(emp, mm // em), mol)
        for _, z, cfg, valence, _ in chem_gen.CONFIGS:
            electrons = [int(s[2:].translate(str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789"))) for s in cfg.split()]
            self.assertEqual(sum(electrons), z)
            outer = max(int(s[0]) for s in cfg.split())
            self.assertEqual(sum(n for s, n in zip(cfg.split(), electrons) if int(s[0]) == outer), valence)
        self.assertEqual(chem_gen._kexpr(*chem_gen.EQUILIBRIA[0]), "[NH₃]² / ([N₂][H₂]³)")
        self.assertEqual(chem_gen._kexpr(*chem_gen.EQUILIBRIA[4]), "[CO₂]")   # solids are left out

    def test_history_tables_are_well_formed(self):
        for period, entries in apush_gen.PERIODS.items():
            self.assertGreaterEqual(len(entries), 12, period)
            names = [e[0] for e in entries]
            self.assertEqual(len(set(names)), len(names))
            for name, year, desc, cause, effect, group in entries:
                self.assertTrue(desc.endswith("."), name)
                self.assertFalse(cause.endswith(".") or effect.endswith("."), name)
                # a description must not give its own answer away
                key = name.replace("the ", "", 1).split(" of ")[0].lower()
                self.assertNotIn(key, desc.lower(), name)
            groups = {e[5] for e in entries}
            self.assertGreaterEqual(len(groups), 4, period)   # enough unrelated entries for wrong options
            self.assertEqual(set(apush_gen.SOURCES[period]), set(helpers.DIFFICULTIES))

    def test_history_topics_partition_each_period(self):
        by_period = {}
        for skill, period, title, entries in apush_gen.topics():
            self.assertIn(skill, apush_gen.FAMILIES)
            self.assertGreaterEqual(len(entries), 8, skill)             # enough for a lesson's three tiers
            self.assertGreaterEqual(len({e[5] for e in entries}), 2, skill)
            self.assertEqual(title is None, period not in apush_gen.SPLITS, skill)
            by_period.setdefault(period, []).extend(e[0] for e in entries)
        for period, entries in apush_gen.PERIODS.items():
            self.assertCountEqual(by_period[period], [e[0] for e in entries], period)
        # every split period has a passage for each of its two topics
        self.assertEqual(set(apush_gen.SOURCES_B), set(apush_gen.SPLITS))
        self.assertEqual(set(apush_gen.SOURCE_TOPIC), set(apush_gen.SPLITS))
        for period, pools in apush_gen.SOURCES_B.items():
            self.assertEqual(set(pools), set(helpers.DIFFICULTIES))
            (a, _), (b, _), _ = apush_gen.SPLITS[period]
            self.assertIn(apush_gen.SOURCE_TOPIC[period], (a, b))

    def test_stem_signature_ignores_distractors_but_not_formulas(self):
        mk = lambda prompt, right, wrong: {"prompt": prompt, "correct_choice": "A", "choices": [
            {"id": "A", "text": right}] + [{"id": x, "text": w} for x, w in zip("BCD", wrong)]}
        a = mk("What is the formal charge on nitrogen in NH₃?", "0", ["+1", "−1", "+2"])
        b = mk("What is the formal charge on nitrogen in NH₃?", "0", ["+1", "−1", "−2"])
        c = mk("What is the formal charge on nitrogen in NH₄⁺?", "+1", ["0", "−1", "+2"])
        self.assertEqual(util.item_signature_stem(a), util.item_signature_stem(b))
        self.assertNotEqual(util.item_signature_stem(a), util.item_signature_stem(c))
        self.assertNotEqual(util.item_signature(a), util.item_signature(b))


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
            total = sum(m[1] for m in course.modules)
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
