"""The review log says what is true: every piece that ships has a current review with its basis."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.tests import helpers

sys.path.insert(0, str(helpers.ROOT / "tools"))
import review_log  # noqa: E402
import review_units  # noqa: E402

GOOD = {"unit": "fact:a/b", "answer": "source", "facts": "source", "sources": ["https://example.org/x — says so"],
        "verdict": "ok", "by": "someone", "date": "2026-12-28"}


class RecordTests(unittest.TestCase):
    def test_a_review_names_its_basis_and_its_source(self):
        self.assertEqual(review_log.faults(GOOD), [])
        self.assertEqual(review_log.faults({**GOOD, "answer": "memory", "facts": "memory", "sources": []}), [])
        for change in ({"sources": []}, {"facts": "looked up"}, {"answer": None}, {"by": ""}, {"verdict": "open"},
                       {"sources": ["a book I know"]}, {"colour": "red"}):
            self.assertTrue(review_log.faults({**GOOD, **change}), change)
        self.assertEqual(review_log.faults({**GOOD, "sources": ["docs/fact-checks/fact-us.md — row 3"]}), [])

    def test_a_review_lapses_when_the_text_changes(self):
        log = [{**GOOD, "items": ["1", "2"]}, {**GOOD, "items": ["3"], "facts": "memory", "date": "2026-12-29"}]
        held = review_log.reviews(log)["fact:a/b"]
        self.assertEqual(review_log.state(["1", "2"], held), "current")
        self.assertEqual(review_log.state(["1", "4"], held), "changed")
        self.assertEqual(review_log.state(["1"], {}), "never")
        self.assertEqual(review_log.weakest(["1", "3"], held, "facts"), "memory")

    def test_a_later_review_replaces_an_earlier_one_in_the_same_file(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(review_log, "LOG", Path(tmp)):
            review_log.append("x", [{**GOOD, "items": ["1"]}])
            review_log.append("x", [{**GOOD, "items": ["2"], "verdict": "fixed", "note": "new wording"}])
            lines = (Path(tmp) / "x.jsonl").read_text().splitlines()
            self.assertEqual(len(lines), 1)
            self.assertEqual(json.loads(lines[0])["items"], ["2"])


class IndexTests(unittest.TestCase):
    def test_the_index_is_what_the_generator_makes(self):
        """Every question belongs to a piece, and drawing the fingerprints again gives the same ones."""
        built = review_units.Exam("apcsp")
        self.assertTrue(all(built.of_question[q["question_id"]] for q in built.questions))
        held = review_log.index("apcsp")
        now = built.index(held["content_fingerprint"])
        self.assertEqual(now["units"], held["units"], "run: python3 tools/review_log.py index")


class ShippedTests(unittest.TestCase):
    def test_everything_that_ships_is_reviewed_and_every_topic_has_questions(self):
        bad = review_log.check()
        self.assertEqual(bad, [], f"{len(bad)} problems; see docs/review-guide.md")

    def test_the_summary_is_current(self):
        self.assertEqual(review_log.REPORT.read_text(encoding="utf-8"), review_log.report_text(),
                         "run: python3 tools/review_log.py report")

    def test_coverage_lists_name_pieces_that_exist(self):
        for path in sorted(review_log.COVERAGE.glob("*.json")):
            plan = json.loads(path.read_text(encoding="utf-8"))
            self.assertRegex(plan["source"]["url"], r"^https://")
            self.assertRegex(plan["source"]["read"], r"^\d{4}-\d\d-\d\d$")
            units = review_log.index(plan["exam"])["units"]
            codes = [t["code"] for t in plan["topics"]]
            self.assertEqual(len(codes), len(set(codes)), path.name)
            for topic in plan["topics"]:
                self.assertTrue(topic.get("not_tested") or topic["units"], (path.name, topic["code"]))
                for pattern in topic["units"]:
                    unit, numbers = review_log.split_pattern(pattern)
                    named = [u for u in units if review_log.fnmatch.fnmatch(u, unit)]
                    self.assertTrue(named, (path.name, topic["code"], pattern))
                    for u in named:
                        self.assertLessEqual(max(numbers, default=0), units[u]["n"], (path.name, topic["code"], pattern))
            for unit, given in plan.get("questions", {}).items():          # a code for every question of the set
                self.assertEqual(len(given.split()), units[unit]["n"], (path.name, unit))
                self.assertLessEqual(set(given.split()), set(codes), (path.name, unit))


if __name__ == "__main__":
    unittest.main()
