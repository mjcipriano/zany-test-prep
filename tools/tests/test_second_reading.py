"""What the blind second reading of December 2026 found (docs/second-reading.md).

Run from the repo root:  python3 -m unittest tools.tests.test_second_reading
"""
from __future__ import annotations

import re
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import act_essays, lit_reading2, lit_texts2, short_texts, short_texts2


def essay(set_id):
    return next(e for e in act_essays.ESSAYS if act_essays.set_id(e) == f"essay-{set_id}")


def options(set_id, n):
    return next(q for q in essay(set_id)["questions"] if q[0] == n)[4]


class SecondReadingTests(unittest.TestCase):
    def test_superlative_item_offers_no_second_correct_superlative(self):
        """'The vividest of all the reds' is standard English, so it cannot be a wrong answer."""
        for body in act_essays.build_sets():               # the item itself asks for a word since v3.21
            for _skill, q in body["questions"]:
                offered = [c["text"] for c in q["choices"]]
                self.assertFalse([o for o in offered if re.search(r"vividest", o)], q["prompt"][:80])

    def test_lamps_are_plural_in_the_right_answer(self):
        self.assertIn("oil lamps", act_essays.essay_text(essay("fresnel")))
        offered = options("fresnel", 2)
        self.assertIn("lamps' light", offered)
        self.assertNotIn("lamp's light", offered)

    def test_lawn_sentence_cannot_open_its_paragraph(self):
        """'After all' needs something before it to support, which rules out 'before Sentence 1'."""
        self.assertIn("(3) Children, after all, need", act_essays.essay_text(essay("lawn")))

    def test_purvis_thoughts_are_counted_as_the_text_has_them(self):
        import inspect
        source = inspect.getsource(lit_texts2)
        self.assertIn("Scrope Purvis thought her", source)
        self.assertIn("For two sentences the narration gives", inspect.getsource(lit_reading2))

    def test_wording_slips(self):
        import inspect
        self.assertNotIn("lost pages", inspect.getsource(short_texts))
        self.assertNotRegex(re.sub(r'"\s*"', "", inspect.getsource(short_texts2)), r"\bwhole people\b")


if __name__ == "__main__":
    unittest.main()
