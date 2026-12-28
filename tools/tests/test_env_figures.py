"""The diagram and graph families of AP Environmental Science
(content_gen/env_figures.py).

Three kinds of test, as for the physics and statistics figures:

* stress: every family, every tier, 300 draws: four distinct choices, a
  figure the validator accepts, more than one right answer over the draws,
  and no two different questions that the validator's near-duplicate check
  would confuse;
* independent: in the same 300 draws, the right answer of every question is
  worked out a second time **from the figure and the prompt** by
  ``audit.env_figures.recompute`` (a food web rebuilt from where its arrows
  start and end, pyramids read from the text beside each level, graphs from
  their plotted points, and the audit's own copy of each fact). None of that
  calls the family's code;
* registration: the families are in the course table, last in each topic,
  and the fixture for the screenshot previews is up to date.

Run from the repo root:  python3 -m unittest tools.tests.test_env_figures
"""
from __future__ import annotations

import json
import unittest

from tools.tests import helpers
from audit import physics_figures as physics_audit
from audit import env_figures as audit
from content_gen import env_gen, figures, registry, util

ROOT = helpers.ROOT
TIERS = helpers.DIFFICULTIES
FAMILIES = audit.families()
Mismatch = physics_audit.Mismatch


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
                        for tag in ("environmental_science", "figure", fig["kind"], "fig:" + name):
                            self.assertIn(tag, body["tags"])
                        try:
                            audit.recompute(name, body, tier)
                        except Mismatch as e:
                            self.fail(f"{name}/{tier}: the second computation disagrees with the key: {e}")
                        answers.add(right(body))
                        sig = physics_audit.validator_signature(body)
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
                    except Mismatch:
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
                    parsed = [physics_audit._number(t) for t in texts]
                    if None not in parsed and len({u for _, u in parsed}) == 1 and len({v for v, _ in parsed}) == 4:
                        vals = [v for v, _ in parsed]
                        numeric += 1
                        low += physics_audit._number(r)[0] == min(vals)
                        high += physics_audit._number(r)[0] == max(vals)
        self.assertLess(longest / total, 0.33)
        self.assertLess(shortest / total, 0.33)
        self.assertLess(abs(low / numeric - 0.25), 0.08)
        self.assertLess(abs(high / numeric - 0.25), 0.08)

    def test_the_facts_are_stated_twice_and_agree(self):
        # the audit keeps its own copy of each fact; every process and layer the generator draws must be in it
        from content_gen import env_figures
        for name, (_, _, flows, fixed) in env_figures._CYCLES.items():
            for a, b, process, case in flows:
                self.assertEqual(audit.FLOWS[(a.lower(), b.lower())], process, name)
                self.assertEqual({p for words, p in audit.CASES.items() if words in case}, {process}, case)
        for row in env_figures._SOIL + env_figures._AIR:
            for text in row[1:4]:
                if isinstance(text, str) and len(text) > 20:
                    self.assertEqual(audit.layer_of(text), row[0], text)

    def test_a_hidden_horizon_is_shown_in_a_whole_profile(self):
        # with one name hidden, a layer between O and B could be A or E unless all six are drawn
        for body in draws(FAMILIES["ef_layers"], "medium", 200, seed=13):
            bands = [e for e in body["stimulus"]["figure"]["elements"] if e["type"] == "band"]
            if "soil" in body["prompt"]:
                self.assertEqual(len(bands), 6)


class RegistrationTests(unittest.TestCase):
    def slots(self):
        """name in the course table -> the figure families behind it."""
        out = {}
        for by_tier in env_gen.FAMILIES.values():
            for tier in TIERS:
                for fn in by_tier[tier]:
                    name = registry.family_name(fn)
                    if name in FAMILIES:
                        out[name] = {name}
                    elif name.startswith("ef_"):
                        out[name] = {registry.family_name(p) for p in getattr(env_gen, name).parts}
        return out

    def test_figure_families_are_registered_last_in_their_skills(self):
        slots, used = self.slots(), set()
        for skill, by_tier in env_gen.FAMILIES.items():
            for tier in TIERS:
                names = [registry.family_name(fn) for fn in by_tier[tier]]
                figs = [n for n in names if n in slots]
                used |= set().union(*[slots[n] for n in figs]) if figs else set()
                self.assertEqual(names[len(names) - len(figs):], figs, f"{skill}/{tier}: figure families come last")
                self.assertLessEqual(len(figs), 1, f"{skill}/{tier}: one figure slot for each skill")
                self.assertLessEqual(len(figs) / len(names), 0.25, f"{skill}/{tier}")
        self.assertEqual(used, set(FAMILIES), "every figure family is in the course")

    def test_a_mixed_slot_draws_from_each_of_its_families(self):
        for fn in (env_gen.ef_energy_and_matter, env_gen.ef_population_graphs):
            seen = set()
            for body in draws(fn, "medium", 80, seed=3):
                self.assertIn(f"family:{fn.__name__}", body["tags"])
                seen |= {t[4:] for t in body["tags"] if t.startswith("fig:")}
            self.assertEqual(seen, {registry.family_name(p) for p in fn.parts})

    def test_the_topics_with_diagrams_show_them_often_enough(self):
        path = ROOT / "content" / "exams" / "apes" / "questions"
        if not path.exists():
            self.skipTest("content not generated")
        by_skill = {}
        for file in sorted(path.rglob("*.json")):
            data = json.loads(file.read_text(encoding="utf-8"))
            for q in (data if isinstance(data, list) else data.get("questions", [data])):
                row = by_skill.setdefault(q["skill"], [0, 0, 0])
                row[0] += 1
                row[1] += any(t.startswith("fig:ef_") for t in q["tags"])
                row[2] += (q.get("stimulus") or {}).get("type") == "figure"       # these and every other graph
        with_figures = {k: v for k, v in by_skill.items() if v[1]}
        self.assertEqual(len(with_figures), 6)
        for skill, (n, _, figs) in with_figures.items():
            self.assertTrue(0.08 <= figs / n <= 0.35, f"{skill}: {figs} of {n} questions show a figure")

    def test_the_preview_fixture_is_current(self):
        path = ROOT / "test" / "fixtures" / "env_figures.json"
        self.assertTrue(path.exists(), "run: python3 tools/audit/env_figures.py fixture")
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(stored, json.loads(json.dumps(audit.fixture())), "run: python3 tools/audit/env_figures.py fixture")
        self.assertEqual([e["name"] for e in stored], list(FAMILIES) + [m[3] for m in audit.PREVIEW_MORE])
        for entry in stored:
            self.assertEqual(figures.validate(entry["figure"]), [], entry["name"])


if __name__ == "__main__":
    unittest.main()
