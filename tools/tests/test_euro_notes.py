"""The European history table: every written wrong answer has a note of its own, and the order questions are worked out
again from the table without the generator, notes included.

Run from the repo root:  python3 -m unittest tools.tests.test_euro_notes
"""
from __future__ import annotations

import collections
import random
import re
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import euro_gen as G, notes_euro as N, wrong_euro as W

ROWS = {e[0][0].upper() + e[0][1:]: e for _, _, es in G.TOPICS.values() for e in es}


def draws(name, tier, n):
    for skill in G.TOPICS:
        fn = next(f for f in G._make(skill) if f.__name__ == name)
        for i in range(n):
            yield fn(random.Random(f"{skill}{tier}{i}"), tier)


def note_of(q, choice):
    return choice.get("rationale") or q["distractor_rationales"][choice["id"]]


class EuroNotesTests(unittest.TestCase):
    def test_every_wrong_answer_has_its_own_note(self):
        self.assertEqual(set(N.NOTES), set(W.WRONG))
        said = collections.Counter()
        for name, kinds in N.NOTES.items():
            for kind, notes in kinds.items():
                for wrong, why in zip(W.WRONG[name][kind], notes):
                    where = f"{name}/{kind}: {why}"
                    self.assertGreaterEqual(len(why.split()), 4, where)
                    self.assertLessEqual(len(why), 170, where)
                    self.assertNotEqual(why.lower(), wrong.lower(), where)
                    said[why] += 1
        self.assertEqual([w for w, n in said.items() if n > 1], [])

    def test_order_questions(self):
        for tier in ("easy", "medium", "hard"):
            for q in draws("eu_chronology", tier, 30):
                right = q["correct_choice"]
                for c in q["choices"]:
                    names = c["text"].split(" → ")
                    years = [ROWS[n][1] for n in names]
                    if tier == "hard":
                        self.assertEqual(years == sorted(years), c["id"] == right, c["text"])
                        if c["id"] != right:
                            (a, x), (b, y) = re.findall(r"(?:before )?([^()]+?) \((\d{4})\)", note_of(q, c).replace("came before ", ""))
                            self.assertLess(int(x), int(y))
                            self.assertEqual({int(x), int(y)} - set(years), set())
                    else:
                        end = min if "earliest" in q["prompt"] else max
                        others = [ROWS[o["text"]][1] for o in q["choices"]]
                        self.assertEqual(years[0] == end(others), c["id"] == right, q["prompt"])
                        if c["id"] != right:
                            year, gap, way = re.search(r"came in (\d{4}), (\d+) years? (later|earlier)", note_of(q, c)).groups()
                            self.assertEqual((int(year), int(gap)), (years[0], abs(years[0] - end(others))))
                            self.assertEqual(way, "later" if end is min else "earlier")

    def test_a_name_offered_as_a_wrong_answer_is_explained(self):
        for q in draws("eu_identify", "easy", 20):
            for c in q["choices"]:
                if c["id"] != q["correct_choice"]:
                    self.assertIn(ROWS[c["text"]][2], note_of(q, c))


if __name__ == "__main__":
    unittest.main()
