"""ACT English essays (act_essays.py): the official mix of questions, markers that match
their questions, a spread of right answers, and the practice test's rule for dealing them.

Run from the repo root:  python3 -m unittest tools.tests.test_act_essays
"""
from __future__ import annotations

import collections
import json
import re
import unittest

import yaml

from tools.tests import helpers
from content_gen import act_essays as A, util


class EssayTests(unittest.TestCase):
    def test_each_essay_has_ten_questions_in_the_official_mix(self):
        """Four Conventions, two Knowledge of Language, four Production of Writing: the
        midpoints of ACT's ranges for a ten-question essay."""
        for essay in A.ESSAYS:
            sections = collections.Counter(A.SKILLS[q[1]][0] for q in essay["questions"])
            self.assertEqual(dict(sections), {"conventions": 4, "language": 2, "production": 4}, essay["id"])
            self.assertEqual([q[0] for q in essay["questions"]], list(range(1, 11)), essay["id"])

    def test_markers_match_questions_and_run_in_order(self):
        for essay in A.ESSAYS:
            marks = [int(n) for n, _ in A._MARK.findall(A.essay_text(essay))]
            self.assertEqual(marks, sorted(set(marks)), essay["id"])
            shown = A.portions(essay)
            for n, skill, kind, stem, options, ci, notes, why in essay["questions"]:
                self.assertEqual(len(options), 4, (essay["id"], n))
                self.assertEqual(len(notes), 4, (essay["id"], n))
                self.assertEqual(len(set(options)), 4, (essay["id"], n))
                self.assertTrue(notes[ci].startswith("Correct."), (essay["id"], n))
                self.assertEqual(sum(note.startswith("Correct.") for note in notes), 1, (essay["id"], n))
                if options[0] == A.NC:
                    self.assertTrue(shown.get(n), (essay["id"], n))
                    # the wording as written is not offered a second time
                    self.assertNotIn(shown[n], options[1:], (essay["id"], n))
                    if stem:
                        self.assertIn(f"[{n}]", stem, (essay["id"], n))
                elif n in shown:
                    self.assertIsNone(shown[n] or None, (essay["id"], n))
                    self.assertIn(f"[{n}]", stem, (essay["id"], n))

    def test_right_answers_are_spread_over_the_letters(self):
        for essay in A.ESSAYS:
            letters = collections.Counter(q[5] for q in essay["questions"])
            self.assertEqual(set(letters), {0, 1, 2, 3}, essay["id"])
            self.assertLessEqual(max(letters.values()), 3, essay["id"])
            offered = [q for q in essay["questions"] if q[4][0] == A.NC]
            right = sum(1 for q in offered if q[5] == 0)
            self.assertGreaterEqual(len(offered), 6, essay["id"])
            self.assertEqual(right, 2, essay["id"])

    def test_the_corrected_essay_is_clean_and_of_a_length_the_test_uses(self):
        """With every right answer in place no marker is left; 185 to 360 words."""
        for essay in A.ESSAYS:
            text = A.corrected(essay)
            self.assertIsNone(re.search(r"[\[\]]|\(\d\)|  ", text), essay["id"])
            self.assertTrue(185 <= len(text.split()) <= 360, (essay["id"], len(text.split())))
            self.assertEqual(len(essay["paragraphs"]), 5, essay["id"])

    def test_ids_and_titles_are_distinct(self):
        self.assertEqual(len({e["id"] for e in A.ESSAYS}), len(A.ESSAYS))
        self.assertEqual(len({e["title"] for e in A.ESSAYS}), len(A.ESSAYS))
        self.assertGreaterEqual(len(A.ESSAYS), 10)
        genres = {e["genre"] for e in A.ESSAYS}
        self.assertEqual(genres, {"narrative", "informative", "argument"})

    def test_american_spelling(self):
        british = re.compile(r"\b(colour|centre|labelled|neighbour|favour|behaviour|travell|programme|grey|metres?)\b", re.I)
        self.assertIsNone(british.search(json.dumps(A.ESSAYS)))


class BuildTests(unittest.TestCase):
    def test_bodies(self):
        util.set_option_count(4)
        sets = A.build_sets()
        self.assertEqual(len(sets), len(A.ESSAYS))
        for eset in sets:
            self.assertEqual(len(eset["questions"]), 10)
            for skill, body in eset["questions"]:
                self.assertIn(A.SET_TAG_PREFIX + eset["id"], body["tags"])
                self.assertEqual(body["stimulus"]["type"], "passage")
                self.assertEqual([c["id"] for c in body["choices"]], ["A", "B", "C", "D"])

    def test_they_are_in_the_generated_act_and_keep_their_order(self):
        found = collections.defaultdict(list)
        skills = yaml.safe_load((helpers.ROOT / "content" / "exams" / "act" / "skills.yaml").read_text())
        english = {s["id"]: {x["id"] if isinstance(x, dict) else x for x in s.get("subskills", [])}
                   for d in skills["domains"] if d["id"] == "english" for sec in d["sections"] for s in sec["skills"]}
        for path in (helpers.ROOT / "content" / "exams" / "act" / "questions").glob("**/*.json"):
            for q in json.loads(path.read_text()):
                tag = next((t for t in q.get("tags", []) if t.startswith(A.SET_TAG_PREFIX + "essay-")), None)
                if tag:
                    found[tag].append(q)
                    self.assertEqual(q["domain"], "english")
                    self.assertIn(q["subskill"], english[q["skill"]], q["question_id"])
        self.assertEqual(len(found), len(A.ESSAYS))
        for tag, qs in found.items():
            self.assertEqual([q["question_id"][-3:] for q in qs], [f"q{i:02d}" for i in range(1, 11)], tag)
            self.assertEqual(len({q["stimulus"]["text"] for q in qs}), 1, tag)

    def test_the_practice_test_deals_five_essays_and_there_are_enough_for_three_tests(self):
        """One narrative, one argument, two informative and one of any kind; ACT's blueprint has
        1, 1 to 2 and 2 to 3 (Design Framework R2519, Table 1.4)."""
        exam = yaml.safe_load((helpers.ROOT / "content" / "exams" / "act" / "exam.yaml").read_text())
        module = next(m for m in exam["timed_test"]["modules"] if m["domain"] == "english")
        self.assertEqual(module["sets"], [{"tag": "genre:narrative", "count": 1}, {"tag": "genre:argument", "count": 1},
                                          {"tag": "genre:informative", "count": 2}, {"count": 1}])
        self.assertEqual(module["count"], 50)
        genres = collections.Counter(e["genre"] for e in A.ESSAYS)
        for rule in module["sets"]:
            if "tag" in rule:
                self.assertGreaterEqual(genres[rule["tag"].split(":")[1]], 3 * rule["count"])
        self.assertGreaterEqual(len(A.ESSAYS), 3 * sum(rule["count"] for rule in module["sets"]))


if __name__ == "__main__":
    unittest.main()
