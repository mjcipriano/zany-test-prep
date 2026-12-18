"""The graph and diagram families of AP Physics 1
(content_gen/physics_figures.py).

Three kinds of test:

* stress: every family, every tier, 300 draws: four distinct choices, a
  figure the validator accepts, more than one right answer over the draws,
  and no two different questions that the validator's near-duplicate check
  would confuse;
* independent: in the same 300 draws, the right answer of every question is
  worked out a second time **from the figure's own data and the numbers in
  the prompt** by ``audit.physics_figures.recompute`` (slopes by finite
  difference, areas by numerical integration, net forces from the drawn
  arrows, torques from where the arrows sit on the canvas, best-fit lines by
  least squares on the plotted points). None of that calls the family's
  code;
* registration: the families are in the course table, last in each skill,
  and the fixture for the screenshot previews is up to date.

Run from the repo root:  python3 -m unittest tools.tests.test_physics_figures
"""
from __future__ import annotations

import json
import re
import unittest

from tools.tests import helpers
from audit import physics_figures as audit
from content_gen import figures, physics_figures, physics_gen, registry, util

ROOT = helpers.ROOT
TIERS = helpers.DIFFICULTIES
FAMILIES = audit.families()


def draws(fn, tier, n, seed):
    util.set_option_count(4)
    return helpers.sample_family(fn, tier, n, seed=seed)


def right(body):
    return audit.right_of(body)


class StressTests(unittest.TestCase):
    DRAWS = 300

    def test_every_draw_has_four_choices_a_valid_figure_the_right_answer_and_no_clash(self):
        for name, fn in FAMILIES.items():
            for tier in TIERS:
                with self.subTest(family=name, tier=tier):
                    answers, seen = set(), {}
                    for body in draws(fn, tier, self.DRAWS, seed=17):
                        helpers.assert_valid_body(self, body, f"{name}/{tier}")
                        texts = [c["text"] for c in body["choices"]]
                        self.assertEqual(len(set(texts)), 4, texts)
                        fig = body["stimulus"]["figure"]
                        self.assertEqual(figures.validate(fig), [])
                        self.assertIn(fig["kind"], ("graph", "diagram"))
                        self.assertGreaterEqual(len(fig["alt"]), 60)
                        self.assertNotIn("−", fig["alt"])               # ASCII minus: the duplicate check counts others as six characters
                        self.assertIn("figure", body["tags"])
                        self.assertIn(fig["kind"], body["tags"])
                        self.assertIn("fig:" + name, body["tags"])
                        try:
                            audit.recompute(name, body, tier)
                        except audit.Mismatch as e:
                            self.fail(f"{name}/{tier}: the second computation disagrees with the key: {e}")
                        answers.add(right(body))
                        sig = audit.validator_signature(body)
                        full = json.dumps([fig, right(body)], sort_keys=True)
                        self.assertEqual(seen.setdefault(sig, full), full, f"{name}/{tier}: two questions the validator cannot tell apart")
                    self.assertGreaterEqual(len(answers), 3, f"{name}/{tier}: too few different right answers")

    def test_every_family_has_a_second_computation(self):
        for name in FAMILIES:
            self.assertTrue(hasattr(audit.Check, name), f"{name} has no independent check")

    def test_the_second_computation_notices_a_wrong_key(self):
        # move the key to another choice: the check must object every time
        caught = total = 0
        for name, fn in FAMILIES.items():
            for tier in TIERS:
                for body in draws(fn, tier, 6, seed=41):
                    other = next(c["id"] for c in body["choices"] if c["id"] != body["correct_choice"])
                    broken = dict(body, correct_choice=other)
                    total += 1
                    try:
                        audit.recompute(name, broken, tier)
                    except audit.Mismatch:
                        caught += 1
        self.assertEqual(caught, total)

    def test_tiers_ask_different_things(self):
        from audit import quality_report
        for name, fn in FAMILIES.items():
            forms = {tier: {quality_report.template(b["prompt"]) for b in draws(fn, tier, 60, seed=5)} for tier in TIERS}
            for a in TIERS:
                for c in TIERS:
                    if a < c:
                        self.assertFalse(forms[a] & forms[c], f"{name}: {a} and {c} share a prompt form")

    def test_the_right_answer_is_not_found_by_length_or_rank(self):
        # over all the families together, as an exam would mix them
        longest = shortest = low = high = numeric = total = 0
        for name, fn in FAMILIES.items():
            for tier in TIERS:
                for body in draws(fn, tier, 60, seed=23):
                    texts = [c["text"] for c in body["choices"]]
                    lens = [len(t) for t in texts]
                    r = right(body)
                    total += 1
                    longest += (len(r) == max(lens)) / lens.count(max(lens))
                    shortest += (len(r) == min(lens)) / lens.count(min(lens))
                    parsed = [audit._number(t) for t in texts]
                    if None not in parsed and len({u for _, u in parsed}) == 1 and len({v for v, _ in parsed}) == 4:
                        vals = [v for v, _ in parsed]
                        numeric += 1
                        low += audit._number(r)[0] == min(vals)
                        high += audit._number(r)[0] == max(vals)
        self.assertLess(longest / total, 0.33)
        self.assertLess(shortest / total, 0.33)
        self.assertLess(abs(low / numeric - 0.25), 0.08)
        self.assertLess(abs(high / numeric - 0.25), 0.08)

    def test_descriptions_carry_the_numbers_drawn(self):
        # every number written inside a diagram, and every corner of a straight-line graph, is in the description
        for name, fn in FAMILIES.items():
            for tier in TIERS:
                for body in draws(fn, tier, 25, seed=31):
                    fig = body["stimulus"]["figure"]
                    alt = fig["alt"].replace(",", "")
                    if fig["kind"] == "diagram":
                        for e in fig["elements"]:
                            for key in ("label", "text"):
                                text = str(e.get(key, ""))
                                if e["type"] == "text" and e.get("size") == "xs" and text.isdigit():
                                    continue                              # the meter marks of a beam: the description gives their range
                                for num in re.findall(r"\d+(?:\.\d+)?", text.replace(",", "")):
                                    self.assertIn(num, alt, f"{name}/{tier}: {text!r} is drawn but not described: {fig['alt']}")
                    elif "lines" in fig:
                        for ln in fig["lines"]:
                            if not ln.get("curve") and "points" in ln and len(ln["points"]) <= 8:
                                for x, y in ln["points"]:
                                    self.assertIn(f"({figures._g(x)}, {figures._g(y)})".replace("−", "-"), fig["alt"], f"{name}/{tier}")


class RegistrationTests(unittest.TestCase):
    def test_figure_families_are_registered_last_in_their_skills(self):
        slots = {}                                            # name in the course table -> the figure families behind it
        for by_tier in physics_gen.FAMILIES.values():
            for tier in TIERS:
                for fn in by_tier[tier]:
                    name = registry.family_name(fn)
                    if name in FAMILIES:
                        slots[name] = {name}
                    elif name.startswith("pf_"):
                        slots[name] = {registry.family_name(p) for p in getattr(physics_gen, name).parts}
        used = set()
        for skill, by_tier in physics_gen.FAMILIES.items():
            for tier in TIERS:
                names = [registry.family_name(fn) for fn in by_tier[tier]]
                figs = [n for n in names if n in slots]
                used |= set().union(*[slots[n] for n in figs]) if figs else set()
                self.assertEqual(names[len(names) - len(figs):], figs, f"{skill}/{tier}: figure families come last")
                self.assertLessEqual(len(figs), 1, f"{skill}/{tier}: one figure slot for each skill")
                self.assertLessEqual(len(figs) / len(names), 0.25, f"{skill}/{tier}")
        self.assertEqual(used, set(FAMILIES), "every figure family is in the course")

    def test_a_mixed_slot_draws_from_each_of_its_families(self):
        for name in dir(physics_gen):
            fn = getattr(physics_gen, name)
            if name.startswith("pf_") and hasattr(fn, "parts"):
                seen = set()
                for body in draws(fn, "medium", 80, seed=3):
                    self.assertIn(f"family:{name}", body["tags"])
                    seen |= {t[4:] for t in body["tags"] if t.startswith("fig:")}
                self.assertEqual(seen, {registry.family_name(p) for p in fn.parts}, name)

    def test_about_one_question_in_four_shows_a_figure_where_a_skill_has_them(self):
        path = ROOT / "content" / "exams" / "apphysics1" / "questions"
        if not path.exists():
            self.skipTest("content not generated")
        by_skill = {}
        for file in sorted(path.rglob("*.json")):
            data = json.loads(file.read_text(encoding="utf-8"))
            for q in (data if isinstance(data, list) else data.get("questions", [data])):
                row = by_skill.setdefault(q["skill"], [0, 0])
                row[0] += 1
                row[1] += (q.get("stimulus") or {}).get("type") == "figure"
        with_figures = {k: v for k, v in by_skill.items() if v[1]}
        self.assertGreaterEqual(len(with_figures), 15)
        # a lesson deals its families in turn (one figure in four); the practice bank picks them at random
        for skill, (n, figs) in with_figures.items():
            self.assertTrue(0.15 <= figs / n <= 0.45, f"{skill}: {figs} of {n} questions show a figure")
        n, figs = (sum(v[i] for v in with_figures.values()) for i in (0, 1))
        self.assertTrue(0.2 <= figs / n <= 0.35, f"{figs} of {n} questions show a figure")

    def test_the_preview_fixture_is_current(self):
        path = ROOT / "test" / "fixtures" / "physics_figures.json"
        self.assertTrue(path.exists(), "run: python3 tools/audit/physics_figures.py fixture")
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(stored, json.loads(json.dumps(audit.fixture())), "run: python3 tools/audit/physics_figures.py fixture")
        self.assertEqual([e["name"] for e in stored], list(FAMILIES))
        for entry in stored:
            self.assertEqual(figures.validate(entry["figure"]), [], entry["name"])


if __name__ == "__main__":
    unittest.main()
