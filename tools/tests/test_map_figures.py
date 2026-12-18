"""The map families of AP Human Geography (content_gen/map_figures.py).

Three kinds of test, as for the physics, statistics and environmental
science figures:

* stress: every family, every tier, 300 draws: four distinct choices, a
  figure the validator accepts, more than one right answer over the draws,
  and no two different questions that the validator's near-duplicate check
  would confuse;
* independent: in the same 300 draws, the right answer of every question is
  worked out a second time **from the map as drawn** by
  ``audit.map_figures.recompute`` (a province's class from how its outline
  is filled and the key, dots counted by the outline each lies in, towns and
  distances from where the circles stand and the length of the scale bar).
  None of that calls the family's code;
* registration: the families are in the course table, last in Unit 1, and
  the fixture for the screenshot previews is up to date.

Run from the repo root:  python3 -m unittest tools.tests.test_map_figures
"""
from __future__ import annotations

import json
import unittest

from tools.tests import helpers
from audit import physics_figures as physics_audit
from audit import map_figures as audit
from content_gen import figures, hug_gen, map_figures, registry, util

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
                        self.assertEqual(fig["kind"], "diagram")
                        self.assertGreaterEqual(len(fig["alt"]), 60)
                        self.assertNotIn("−", fig["alt"])               # ASCII minus: the duplicate check counts others as six characters
                        for tag in ("human_geography", "figure", "diagram", "map", "fig:" + name):
                            self.assertIn(tag, body["tags"])
                        self.assertEqual(body["subskill"], "maps")
                        try:
                            audit.recompute(name, body, tier)
                        except Mismatch as e:
                            self.fail(f"{name}/{tier}: the second computation disagrees with the key: {e}")
                        answers.add(right(body))
                        sig = physics_audit.validator_signature(body)
                        full = json.dumps([fig, right(body)], sort_keys=True)
                        self.assertEqual(seen.setdefault(sig, full), full, f"{name}/{tier}: two questions the validator cannot tell apart")
                    self.assertGreaterEqual(len(answers), 4, f"{name}/{tier}: too few different right answers")

    def test_every_family_has_a_second_computation(self):
        for name in FAMILIES:
            self.assertTrue(hasattr(audit.Check, name), f"{name} has no independent check")

    def test_the_second_computation_notices_a_wrong_key(self):
        # move the key to another choice: the check must object every time
        caught = total = 0
        for name, fn in FAMILIES.items():
            for tier in TIERS:
                for body in draws(fn, tier, 8, seed=41):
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

    def test_a_count_of_provinces_is_offered_among_counts_that_could_be(self):
        # six provinces: no option below 0 or above 6, and none that is not a whole number
        for body in draws(FAMILIES["mf_choropleth"], "medium", 200, seed=9):
            for c in body["choices"]:
                self.assertIn(c["text"], [str(v) for v in range(7)])

    def test_two_maps_that_show_the_same_thing_are_the_same_drawing(self):
        # the wobble of a border is drawn from what the map shows, so it cannot make two questions out of one
        seen = {}
        for name in ("mf_choropleth", "mf_dot_map", "mf_map_type"):
            for tier in TIERS:
                for body in draws(FAMILIES[name], tier, 150, seed=29):
                    fig = body["stimulus"]["figure"]
                    full = json.dumps(fig, sort_keys=True)
                    self.assertEqual(seen.setdefault(fig["alt"], full), full)

    def test_every_dot_is_inside_its_province_and_clear_of_the_others(self):
        for body in draws(FAMILIES["mf_dot_map"], "easy", 80, seed=3):
            els = body["stimulus"]["figure"]["elements"]
            outlines = [[tuple(q) for q in e["points"]] for e in els if e["type"] == "polygon"]
            for e in els:
                if e["type"] == "dots" and len(e["points"]) > 1:
                    for q in e["points"]:
                        self.assertEqual(sum(audit.within(q, c) for c in outlines), 1, q)
                    for i, q in enumerate(e["points"]):
                        for r in e["points"][:i]:
                            self.assertGreaterEqual((q[0] - r[0]) ** 2 + (q[1] - r[1]) ** 2, 8.0 ** 2)

    def test_no_town_name_runs_into_another_or_lies_over_a_town(self):
        # found in a render: "Carrow" written to the right of its town met "Garth" written to the left of its own
        for tier in TIERS:
            for body in draws(FAMILIES["mf_scale"], tier, 150, seed=31):
                els = body["stimulus"]["figure"]["elements"]
                towns = [(e["cx"], e["cy"]) for e in els if e["type"] == "circle"]
                boxes = []
                for e in els:
                    if e["type"] == "text" and e.get("halo"):
                        w = figures.text_width(e["text"], 10.5, True)
                        left = e["x"] - w if e.get("anchor") == "end" else e["x"]
                        boxes.append((left, e["y"] - 7, left + w, e["y"] + 7))
                self.assertEqual(len(boxes), 5)
                for i, a in enumerate(boxes):
                    for j, b in enumerate(boxes):
                        if i < j:
                            self.assertFalse(a[0] < b[2] + 2 and b[0] < a[2] + 2 and a[1] < b[3] and b[1] < a[3], body["stimulus"]["figure"]["alt"][:120])
                    for x, y in towns:
                        self.assertFalse(a[0] - 3 < x < a[2] + 3 and a[1] - 3 < y < a[3] + 3)

    def test_the_names_are_invented(self):
        # maps of real places would need real outlines and real figures: these are made up, and say so by their names
        real = {"France", "Texas", "Ohio", "Kenya", "Wales", "Ontario", "Bavaria", "Punjab"}
        names = {n for row in map_figures._PROVINCES for n in row} | set(map_figures._COUNTRIES) | set(map_figures._TOWNS)
        self.assertFalse(names & real)
        for row in map_figures._PROVINCES:
            self.assertEqual(len({n[0] for n in row}), 6, "six provinces with six different first letters")


class RealPlaceTests(unittest.TestCase):
    """Maps of real states: the outlines, who belongs to what, and where the letters stand."""

    def test_the_two_lists_of_members_agree_and_have_the_official_counts(self):
        # typed twice from the organizations' own pages, once for the questions and once for the check
        for key, members in (("EU", map_figures.EU), ("NATO", map_figures.NATO), ("ASEAN", map_figures.ASEAN), ("AU", map_figures.AU)):
            self.assertEqual(members, audit.MEMBERS[key], key)
        self.assertEqual([len(audit.MEMBERS[k]) for k in ("EU", "NATO", "ASEAN", "AU")], [27, 32, 11, 55])

    def test_the_outlines_hold_every_member_but_those_too_small_or_out_of_frame(self):
        missing = {"europe": {"EU": {"Malta"}, "NATO": {"Canada", "Iceland", "United States"}}, "southeast_asia": {"ASEAN": {"Singapore"}},
                   "africa": {"AU": {"Cabo Verde", "Comoros", "Mauritius", "São Tomé and Príncipe", "Seychelles"}}}
        for region, orgs in missing.items():
            drawn = set(audit.OUTLINES[region]["countries"])
            for key, hidden in orgs.items():
                self.assertEqual(audit.MEMBERS[key] - drawn, hidden, f"{key} in {region}")
        for name in ("N. Cyprus", "Somaliland", "Turkey", "Macedonia"):
            for region in audit.OUTLINES.values():
                self.assertNotIn(name, region["countries"])

    def test_a_map_says_which_members_it_cannot_show(self):
        fig = map_figures._real_map("europe", map_figures.EU)
        self.assertIn("Too small to show at this scale, or outside the frame: Malta.", fig["alt"])
        self.assertTrue(fig["alt"].startswith("Shaded: Austria, Belgium"))
        self.assertEqual(figures.validate(fig), [])

    def test_every_letter_stands_inside_its_state(self):
        for region, table in map_figures._ANCHOR.items():
            for name in table:
                fig = map_figures._real_map(region, set(), [("A", name)])
                body = {"stimulus": {"figure": fig}, "prompt": "", "choices": [], "correct_choice": ""}
                _, _, letters = audit.read_real_map(body)
                self.assertEqual(letters, {"A": name})

    def test_a_question_read_off_the_shading_letters_only_states_large_enough_to_show_it(self):
        small = {"Switzerland", "Serbia", "Austria", "Ireland"}
        seen = 0
        for body in draws(FAMILIES["mf_org_map"], "easy", 200, seed=11):
            if "lettered" in body["prompt"]:
                seen += 1
                _, _, letters = audit.read_real_map(body)
                self.assertFalse(set(letters.values()) & small, letters)
        self.assertGreater(seen, 50)

    def test_the_key_of_a_real_map_does_not_run_into_itself(self):
        # found in a render: "Members (in Europe)" ran under the box of "Not members"
        for what in ("Members", "Members (in Europe)"):
            fig = map_figures._real_map("europe", map_figures.NATO, what=what)
            boxes = [e for e in fig["elements"] if e["type"] == "rect"]
            label = next(e for e in fig["elements"] if e["type"] == "text" and e["text"] == what)
            self.assertGreater(boxes[1]["x"], label["x"] + figures.text_width(what, 10.5, False) + 10)

    def test_the_states_asked_about_are_in_the_organizations_the_question_says(self):
        # the facts the lettered questions turn on, stated here a third time, in words
        eu, nato = audit.MEMBERS["EU"], audit.MEMBERS["NATO"]
        for name in ("Norway", "United Kingdom", "Türkiye"):
            self.assertTrue(name in nato and name not in eu, name)
        for name in ("Austria", "Ireland"):
            self.assertTrue(name in eu and name not in nato, name)
        for name in ("Switzerland", "Ukraine", "Belarus", "Serbia"):
            self.assertTrue(name not in eu and name not in nato, name)

    def test_a_figure_of_real_states_stays_small_enough_to_ship(self):
        for region in audit.OUTLINES:
            fig = map_figures._real_map(region, set())
            self.assertLess(len(json.dumps(fig, separators=(",", ":"))), 26000, region)


class RegistrationTests(unittest.TestCase):
    SLOTS = ("mf_reading_maps", "mf_kinds_of_map")

    def test_the_map_slots_come_last_in_unit_1_and_nowhere_else(self):
        used = set()
        for skill, by_tier in hug_gen.FAMILIES.items():
            for tier in TIERS:
                names = [registry.family_name(fn) for fn in by_tier[tier]]
                maps = [n for n in names if n in self.SLOTS]
                if skill == "hug_governance":
                    self.assertEqual(names[-1], "mf_org_map")                # members of organizations, on maps of real states
                    self.assertLessEqual(1 / len(names), 0.25)
                    used.add("mf_org_map")
                    continue
                if skill != "hug_thinking":
                    self.assertEqual(maps, [], skill)
                    self.assertNotIn("mf_org_map", names)
                    continue
                self.assertEqual(names[-2:], list(self.SLOTS))
                self.assertLessEqual(len(maps) / len(names), 0.4)
                for n in maps:
                    used |= {registry.family_name(p) for p in getattr(hug_gen, n).parts}
        self.assertEqual(used, set(FAMILIES), "every map family is in the course")

    def test_a_mixed_slot_draws_from_each_of_its_families(self):
        for fn in (hug_gen.mf_reading_maps, hug_gen.mf_kinds_of_map):
            seen = set()
            for body in draws(fn, "medium", 80, seed=3):
                self.assertIn(f"family:{fn.__name__}", body["tags"])
                seen |= {t[4:] for t in body["tags"] if t.startswith("fig:")}
            self.assertEqual(seen, {registry.family_name(p) for p in fn.parts})

    def test_unit_1_shows_maps_often_enough_and_not_too_often(self):
        path = ROOT / "content" / "exams" / "aphug" / "questions"
        if not path.exists():
            self.skipTest("content not generated")
        n = maps = real = 0
        kinds = set()
        for file in sorted(path.rglob("*.json")):
            data = json.loads(file.read_text(encoding="utf-8"))
            for q in (data if isinstance(data, list) else data.get("questions", [data])):
                found = [t for t in q["tags"] if t.startswith("fig:mf_")]
                if q["skill"] == "hug_thinking":
                    n += 1
                    maps += bool(found)
                    kinds |= set(found)
                elif q["skill"] == "hug_governance":
                    self.assertLessEqual(set(found), {"fig:mf_org_map"})
                    real += bool(found)
                else:
                    self.assertFalse(found, q["skill"])
        self.assertTrue(0.2 <= maps / n <= 0.45, f"{maps} of {n} questions in Unit 1 show a map")
        self.assertEqual(len(kinds), len(FAMILIES) - 1)
        self.assertTrue(12 <= real <= 24, f"{real} questions show a map of real states")

    def test_the_lesson_has_a_screen_on_reading_maps(self):
        titles = [s["title"] for s in hug_gen.CONCEPT_CARDS["hug_thinking"]["screens"]]
        self.assertEqual(titles.count("Reading a map"), 1)

    def test_the_preview_fixture_is_current(self):
        path = ROOT / "test" / "fixtures" / "map_figures.json"
        self.assertTrue(path.exists(), "run: python3 tools/audit/map_figures.py fixture")
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(stored, json.loads(json.dumps(audit.fixture())), "run: python3 tools/audit/map_figures.py fixture")


if __name__ == "__main__":
    unittest.main()
