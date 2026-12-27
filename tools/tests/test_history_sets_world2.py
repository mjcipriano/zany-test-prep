"""The second batch of source sets for AP World History (tools/content_gen/history_sets_world2.py).

Run from the repo root:  python3 -m unittest tools.tests.test_history_sets_world2

The primary texts are compared with the paragraphs they were cut from, saved by script from the holder's
page in fixtures/hist_world2_sources.json. The other tests hold the mix of sources, units and tiers, and the
length of the right answers, of this batch alone; test_history_sets.py holds the course as a whole.
"""
from __future__ import annotations

import collections
import json
import re
import unittest
from pathlib import Path

from tools.tests import helpers
from content_gen import history_sets as H, history_sets_world2 as W2
from tools.tests.test_history_sets import parts, plain

SAVED = json.loads((Path(__file__).parent / "fixtures" / "hist_world2_sources.json").read_text(encoding="utf-8"))


def saved_text(s):
    """The saved copy without footnote numbers, marginal notes and the marks for italics; accents and quotation marks as in ``plain``."""
    s = re.sub(r"\[\d+\]|\{\d+\}|\[Sidenote:[^\]]*\]", "", s).replace("_", "").replace("`", "'").replace("--", "—")
    return plain(s).lower()


def own_text(part):
    return W2.HISTORIAN in part["text"]


class World2Tests(unittest.TestCase):
    def test_the_sets_follow_the_first_module(self):
        ids = [s["id"] for s in H.load("apworld")]
        self.assertEqual(ids[-len(W2.SETS):], [s["id"] for s in W2.SETS])
        self.assertEqual(len(ids), len(set(ids)))

    def test_primary_texts_are_the_saved_copies(self):
        """Every stretch between two cuts is in the saved paragraphs, word for word and in their order."""
        for s in W2.SETS:
            for n, part in enumerate(parts(s["source"])):
                if part["type"] != "passage" or own_text(part):
                    continue
                where = f"{s['id']} {n}"
                saved = " | ".join(saved_text(t) for o in SAVED if o["set"] == s["id"] and o["part"] == n for t in o["text"])
                self.assertTrue(saved, f"{where}: no saved copy")
                body = re.sub(r"\s*\[[^\]]*\]", "", part["text"].rpartition("\n\n")[0])      # our glosses
                at = 0
                for piece in body.split("..."):
                    piece = plain(piece).lower().strip(" .;,")
                    found = saved.find(piece, at)
                    self.assertGreaterEqual(found, 0, f"{where}: not in the saved copy: {piece[:80]!r}")
                    at = found + len(piece)

    def test_length_of_the_texts(self):
        for s in W2.SETS:
            texts = [p for p in parts(s["source"]) if p["type"] == "passage"]
            for p in texts:
                words = len(re.sub(r"\[[^\]]*\]", "", p["text"].rpartition("\n\n")[0]).split())
                self.assertTrue((40 if len(texts) > 1 else 60) <= words <= (150 if own_text(p) else 132), f"{s['id']}: {words} words")

    def test_right_answers_are_not_told_by_length(self):
        longest = shortest = n = 0
        for s in W2.SETS:
            for q in s["questions"]:
                sizes = [len(q[3])] + [len(w) for w, _ in q[4]]
                n += 1
                longest += (sizes[0] == max(sizes)) / sizes.count(max(sizes))
                shortest += (sizes[0] == min(sizes)) / sizes.count(min(sizes))
        for name, share in (("longest", longest / n), ("shortest", shortest / n)):
            self.assertTrue(0.18 <= share <= 0.33, f"the right answer is the {name} in {share:.2f} of the questions")

    def test_no_option_is_the_answer_to_the_next_question(self):
        for s in W2.SETS:
            keys = [plain(q[3]).lower() for q in s["questions"]]
            for i, q in enumerate(s["questions"]):
                seen = " ".join([q[2], *(w for w, _ in q[4])]).lower()
                for j, key in enumerate(keys):
                    if i != j:
                        self.assertNotIn(key, plain(seen), f"{s['id']}: question {i + 1} gives the answer to question {j + 1}")


if __name__ == "__main__":
    unittest.main()
