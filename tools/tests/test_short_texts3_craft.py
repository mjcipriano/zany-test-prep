"""The third batch of short texts, craft and structure (short_texts3_craft.py): counts and tiers,
one right answer with three noted wrong ones, no repeats of the earlier batches, quotations that are
in their text, excerpts in the public domain, and balanced length.

Run from the repo root:  python3 -m unittest tools.tests.test_short_texts3_craft
"""
from __future__ import annotations

import collections
import json
import random
import re
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import lit_texts2, short_texts as S, short_texts2 as T, short_texts3_craft as C, util


def rows():
    """(list, skill, tier, title, text, credit or "", question, right, wrong pairs, explanation)."""
    for tier, title, text, right, wrong, why in C.WORDS:
        yield "WORDS", "words_in_context", tier, title, text, "", S.WIC_PROMPT, right, wrong, why
    for skill, tier, title, text, ask, right, wrong, why in C.IDEAS:
        yield "IDEAS", skill, tier, title, text, "", ask, right, wrong, why
    for skill, tier, title, text, credit, ask, right, wrong, why in C.LITERATURE:
        yield "LITERATURE", skill, tier, title, text, credit, ask, right, wrong, why


def plain(s):
    return " ".join(s.replace("’", "'").replace("“", '"').replace("”", '"').split())


class ShapeTests(unittest.TestCase):
    def test_counts_and_tiers(self):
        self.assertEqual((len(C.WORDS), len(C.IDEAS), len(C.LITERATURE)), (75, 25, 10))
        tiers = collections.Counter(r[2] for r in rows())
        self.assertEqual(tiers, {"easy": 28, "medium": 44, "hard": 38})
        self.assertEqual({r[1] for r in rows() if r[0] == "IDEAS"}, {"structure"})
        self.assertEqual({r[1] for r in rows() if r[0] == "LITERATURE"}, {"words_in_context", "text_structure_purpose"})

    def test_options_and_notes(self):
        for _, _, _, title, _, _, _, right, wrong, why in rows():
            options = [right] + [w for w, _ in wrong]
            self.assertEqual(len(options), 4, title)
            self.assertEqual(len({o.lower() for o in options}), 4, title)
            notes = [n for _, n in wrong]
            self.assertEqual(len(set(notes)), 3, title)
            for note in notes + [why]:
                self.assertGreater(len(note.split()), 4, title)
                self.assertIn(note[-1], ".'", title)

    def test_text_length(self):
        for _, _, _, title, text, *_ in rows():
            self.assertTrue(25 <= len(text.split()) <= 150, (title, len(text.split())))

    def test_blanks(self):
        for _, title, text, right, wrong, _ in C.WORDS:
            self.assertEqual(text.count("______"), 1, title)
            for option in [right] + [w for w, _ in wrong]:
                self.assertRegex(option, r"^[a-z]+([ -][a-z]+)*$", title)

    def test_options_of_a_question_are_the_same_kind_of_thing(self):
        """All four end in a period, or none does; "To ..." purposes stand together."""
        for _, _, _, title, _, _, _, right, wrong, _ in rows():
            options = [right] + [w for w, _ in wrong]
            self.assertEqual(len({o.endswith(".") for o in options}), 1, title)
            self.assertEqual(len({o.startswith("To ") for o in options}), 1, title)

    def test_named_word_and_sentence_are_in_the_text(self):
        for _, _, _, title, text, _, ask, *_ in rows():
            for quoted in re.findall(r"'([^']+)'", ask):
                self.assertIn(plain(quoted), plain(text), title)

    def test_american_spelling(self):
        british = re.compile(r"\b(colour|centre|labelled|neighbour|favour|behaviour|travell|programme|grey|metres?)\b", re.I)
        self.assertIsNone(british.search(json.dumps([C.WORDS, C.IDEAS])))


class RepeatTests(unittest.TestCase):
    def test_titles_are_new(self):
        old = [row[1] for m in (S, T) for name in ("WORDS", "COMPLETIONS", "EVIDENCE", "PAIRS") for row in getattr(m, name, [])]
        old += [row[2] for m in (S, T) for row in m.IDEAS]
        new = [r[3] for r in rows()]
        self.assertEqual(len(new), len(set(new)))
        self.assertFalse(set(new) & set(old))

    def test_a_word_is_the_answer_to_one_blank_only(self):
        rights = [row[3] for m in (S, T, C) for row in m.WORDS]
        self.assertEqual([w for w, n in collections.Counter(rights).items() if n > 1], [])

    def test_no_wrong_answer_is_the_right_answer_of_another_question(self):
        rights = {r[7] for r in rows() if r[0] != "WORDS"}
        for r in rows():
            if r[0] != "WORDS":
                self.assertFalse(rights & {w for w, _ in r[8]}, r[3])


class QuotationTests(unittest.TestCase):
    def test_quotations_in_the_notes_are_in_the_text(self):
        """A note may quote the text, its credit line, the question, or an option of the question."""
        for _, _, _, title, text, credit, ask, right, wrong, why in rows():
            source = plain(" ".join([text, credit, ask, right] + [w for w, _ in wrong])).lower()
            for note in [why] + [n for _, n in wrong]:
                for quoted in re.findall(r"(?<![a-zA-Z])'(.+?)'(?![a-zA-Z])", plain(note)):
                    self.assertIn(quoted.strip(".,;:").lower(), source, (title, quoted))

    def test_excerpts_are_public_domain_and_credited(self):
        self.assertEqual({r[3] for r in rows() if r[0] == "LITERATURE"}, set(C.SOURCES))
        for _, _, title, _, credit, *_ in C.LITERATURE:
            path, year = C.SOURCES[title]
            self.assertLessEqual(year, lit_texts2.PUBLIC_DOMAIN_THROUGH, title)
            self.assertIn(str(year), credit, title)
            self.assertRegex(path, r"_\d+/\d+(-\d)?\.txt$")


class LengthTests(unittest.TestCase):
    """Rule 3: the right answer is the longest in 20 to 30% of the questions and the shortest in 20 to 30%."""

    def shares(self, name=None):
        longest = shortest = n = 0
        for r in rows():
            if name and r[0] != name:
                continue
            sizes = [len(r[7])] + [len(w) for w, _ in r[8]]
            n += 1
            longest += (sizes[0] == max(sizes)) / sizes.count(max(sizes))
            shortest += (sizes[0] == min(sizes)) / sizes.count(min(sizes))
        return longest / n, shortest / n

    def test_balance(self):
        for name in (None, "WORDS", "IDEAS"):
            for share in self.shares(name):
                self.assertTrue(0.20 <= share <= 0.30, (name, share))


class BuildTests(unittest.TestCase):
    def bodies(self, ceiling=1.0):
        util.set_option_count(4)
        titles = {r[3]: r for r in rows()}
        found = [(skill, tier, b) for skill, tier, b in S.bodies(random.Random(5), ceiling=ceiling)
                 if b.get("stimulus", {}).get("title") in titles]
        return titles, found

    def test_every_question_is_built_with_its_own_answer(self):
        titles, found = self.bodies()
        self.assertEqual(len(found), 110)
        for skill, tier, body in found:
            row = titles[body["stimulus"]["title"]]
            choice = next(c for c in body["choices"] if c["id"] == body["correct_choice"])
            self.assertEqual(choice["text"], row[7])
            self.assertEqual(tier, row[2])
        spots = collections.Counter(b["correct_choice"] for _, _, b in found)
        self.assertEqual(set(spots), set("ABCD"))
        self.assertLess(max(spots.values()), 0.4 * len(found))

    def test_the_psat_8_9_leaves_out_the_hard_ones(self):
        _, found = self.bodies(ceiling=2 / 3)
        self.assertEqual(len(found), 72)


if __name__ == "__main__":
    unittest.main()
