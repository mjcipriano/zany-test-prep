"""A phrase that a question or a note quotes from a reading passage is in the passage.

Passages are corrected when a fact turns out to be wrong; a note that still quotes the old wording
("the text says 'they were known'") is then false. Quotations of three words or more are compared,
without regard to capitals and punctuation."""
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from content_gen import passages  # noqa: E402

QUOTED = re.compile(r"(?<![A-Za-z0-9])['“\"‘](.+?)['”\"’](?![A-Za-z0-9])", re.S)
SKILLS = ("main_idea", "inference", "structure", "wic", "evidence")


def plain(text: str) -> str:
    text = re.sub(r"(?<=[a-z])['’](?=[a-z])", "", text.lower())       # don't, Mackay's
    return " ".join(re.findall(r"[a-z0-9]+", text))


def stale(text: str, strings) -> list[str]:
    """The quotations of three or more words in ``strings`` that ``text`` does not hold."""
    held, out = f" {plain(text)} ", []
    for s in strings:
        for quoted in QUOTED.findall(s):
            for part in re.split(r"\.\.\.|…", quoted):
                words = plain(part)
                if len(words.split()) >= 3 and f" {words} " not in held:
                    out.append(quoted)
    return out


class QuotationTests(unittest.TestCase):
    def test_the_check_sees_a_quotation_that_is_gone(self):
        self.assertEqual(stale("They came back.", ["He says 'they were known by name' here."]), ["they were known by name"])
        self.assertEqual(stale("It wasn't the bell; it was “the late bell.”", ["the words 'it was the late bell'"]), [])

    def test_single_passages(self):
        for p in passages.PASSAGES:
            for skill in SKILLS:
                prompt, options, _ci, notes, why = p[skill]
                quotes = [o for o in options if re.match(r"['“\"]", o)]
                with self.subTest(passage=p["id"], skill=skill):
                    self.assertEqual(stale(p["text"], [prompt, why, *notes, *quotes]), [])

    def test_pairs(self):
        for p in passages.PAIRED:
            for n, (prompt, _options, _ci, notes, why) in enumerate(p["questions"]):
                with self.subTest(pair=p["id"], question=n + 1):
                    self.assertEqual(stale(p["text_a"] + "\n" + p["text_b"], [prompt, why, *notes]), [])


if __name__ == "__main__":
    unittest.main()
