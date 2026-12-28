"""Words in quotation marks in a passage question must stand in the passage.

When a passage is reworded, its notes go on quoting the old text: in December 2026 eleven notes
on the PSAT 8/9 passages quoted words that their passage no longer had ('still untangling', 'more
than gold'), and nine on the SAT's. Checked here for all passages and pairs, which the ACT shares.
"""
from __future__ import annotations

import re
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import passages
from content_gen.suite_split import paired_owner, passage_owner

TESTS = ("sat", "psat", "psat89")
SKILLS = ("main_idea", "inference", "structure", "wic", "evidence")
QUOTED = re.compile(r"(?<![A-Za-z0-9])'([^'](?:[^']|(?<=[A-Za-z])'(?=[a-z]))*?)'(?![a-z])")


def plain(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("’", "'")).lower()


def bare(text: str) -> str:
    """The words without quotation marks: a quotation may hold a quotation."""
    return re.sub(r"[\"“”]|(?<![a-z])'|'(?![a-z])", "", text)


def strays(text: str, question) -> list[str]:
    """Quoted phrases of a question that are not in its text; '...' may stand for words left out."""
    prompt, options, _ci, notes, explanation = question
    here = bare(plain(text))
    return [part for s in (prompt, *options, *notes, explanation) for m in QUOTED.finditer(plain(s))
            for part in (p.strip(" .,;:?!") for p in m[1].split("...")) if part and bare(part) not in here]


class QuotationTests(unittest.TestCase):
    def test_passages(self):
        for p in passages.PASSAGES:
            if passage_owner(p["id"]) in TESTS:
                for skill in SKILLS:
                    self.assertEqual(strays(p["text"], p[skill]), [], f"{p['id']}/{skill}")

    def test_pairs(self):
        for p in passages.PAIRED:
            if paired_owner(p["id"]) in TESTS:
                for i, q in enumerate(p["questions"]):
                    self.assertEqual(strays(p["text_a"] + " | " + p["text_b"], q), [], f"{p['id']}/{i}")

    def test_the_check_finds_a_stray_quotation(self):
        q = ("P", ["a", "b"], 0, ["Correct. It is 'still open.'", "The rider's 'last word' is no."], "It's 'open ... now'.")
        self.assertEqual(strays("The case is still open now, says the last word.", q), [])
        self.assertEqual(strays("The case is closed.", q), ["still open", "last word", "open", "now"])


if __name__ == "__main__":
    unittest.main()
