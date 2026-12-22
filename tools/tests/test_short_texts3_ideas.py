"""The third batch of short texts on ideas, completions and literature (short_texts3_ideas.py):
complete, distinct from the earlier batches, balanced in length, and quoted exactly.

Run from the repo root:  python3 -m unittest tools.tests.test_short_texts3_ideas
"""
from __future__ import annotations

import collections
import random
import re
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import lit_texts2, short_texts as S, short_texts2 as T, short_texts3_ideas as M, util


def rows():
    """(form, tier, title, text, question, right, wrong, explanation) for every item."""
    for skill, tier, title, text, ask, right, wrong, why in M.IDEAS:
        yield "idea", tier, title, text, ask, right, wrong, why
    for tier, title, text, right, wrong, why in M.COMPLETIONS:
        yield "completion", tier, title, text, S.COMPLETE_PROMPT, right, wrong, why
    for skill, tier, title, text, credit, ask, right, wrong, why in M.LITERATURE:
        yield "literature", tier, title, text, ask, right, wrong, why


def plain(s):
    return " ".join(re.sub("[‘’]", "'", s).split()).lower()


class ShapeTests(unittest.TestCase):
    def test_counts(self):
        self.assertEqual((len(M.IDEAS), len(M.COMPLETIONS), len(M.LITERATURE)), (40, 50, 20))
        self.assertEqual({r[0] for r in M.IDEAS}, {"main_idea"})
        self.assertEqual({r[0] for r in M.LITERATURE}, {"main_idea", "inferences"})

    def test_tiers(self):
        tiers = collections.Counter(tier for _, tier, *_ in rows())
        self.assertEqual(set(tiers), {"easy", "medium", "hard"})
        for tier, share in (("easy", 0.25), ("medium", 0.40), ("hard", 0.35)):
            self.assertAlmostEqual(tiers[tier] / 110, share, delta=0.03, msg=tier)

    def test_options_and_notes(self):
        for form, tier, title, text, ask, right, wrong, why in rows():
            self.assertEqual(len(wrong), 3, title)
            self.assertEqual(len({right, *(w for w, _ in wrong)}), 4, title)
            self.assertEqual(len({n for _, n in wrong}), 3, title)
            self.assertTrue(why.strip() and all(n.strip() for _, n in wrong), title)
            self.assertTrue(25 <= len(text.split()) <= 150, (title, len(text.split())))

    def test_blanks(self):
        for tier, title, text, right, wrong, why in M.COMPLETIONS:
            self.assertEqual(text.count("______"), 1, title)
            self.assertTrue(text.endswith(" ______"), title)
            for option in [right] + [w for w, _ in wrong]:
                self.assertTrue(option.endswith((".", ".'")), option)
                self.assertTrue(option[0].islower(), option)

    def test_titles_and_right_answers_are_new(self):
        old = {row[1] for mod in (S, T) for name in ("WORDS", "COMPLETIONS", "EVIDENCE", "PAIRS")
               for row in getattr(mod, name, [])}
        old |= {row[2] for mod in (S, T) for row in mod.IDEAS}
        titles = [row[2] for row in rows()]
        self.assertEqual(len(titles), len(set(titles)))
        self.assertFalse(old & set(titles))
        rights = {row[5] for row in rows()}
        self.assertEqual(len(rights), 110)
        for row in rows():
            for w, _ in row[6]:
                self.assertNotIn(w, rights)

    def test_american_spelling(self):
        """Ours only: Hardy's 'neighbours' and Austen's 'good-humoured' are theirs."""
        british = re.compile(r"\b(\w*colour|centre|labelled|neighbour\w*|favour\w*|behaviour|travell\w+|grey|metres?)\b", re.I)
        for form, tier, title, text, ask, right, wrong, why in rows():
            ours = [title, ask, right, *(w for w, _ in wrong)] + ([] if form == "literature" else [text])
            self.assertIsNone(british.search(" ".join(ours)), title)


class LiteratureTests(unittest.TestCase):
    def test_every_excerpt_is_credited_and_in_the_public_domain(self):
        for skill, tier, title, text, credit, *_ in M.LITERATURE:
            years = [int(y) for y in re.findall(r"\b1[5-9]\d\d\b", credit)]
            self.assertTrue(years, title)
            self.assertLessEqual(max(years), lit_texts2.PUBLIC_DOMAIN_THROUGH, title)
        self.assertEqual(len({r[3] for r in M.LITERATURE}), 20)

    def test_not_a_text_already_held_for_ap_literature(self):
        from content_gen import lit_texts
        held = plain(" ".join([*lit_texts.TEXTS.values(), *lit_texts2.TEXTS.values()]))
        for row in M.LITERATURE:
            self.assertNotIn(plain(row[3])[:60], held, row[2])


class QuotationTests(unittest.TestCase):
    def test_quotations_in_explanations_are_in_the_text(self):
        """Three words or more in single quotes are the text's own words."""
        found = 0
        for form, tier, title, text, ask, right, wrong, why in rows():
            for note in [why] + [n for _, n in wrong]:
                for quoted in re.findall(r"(?:(?<=\s)|^)'(.+?)'(?=[\s.,;:?!]|$)", plain(note)):
                    if len(quoted.split()) >= 3:
                        found += 1
                        self.assertIn(quoted.rstrip(".,;:?!"), plain(text), title)
        self.assertGreater(found, 40)


class LengthTests(unittest.TestCase):
    def test_the_right_answer_is_neither_the_longest_nor_the_shortest_too_often(self):
        groups = collections.defaultdict(list)
        for form, tier, title, text, ask, right, wrong, why in rows():
            sizes = [len(right)] + [len(w) for w, _ in wrong]
            hi = (sizes[0] == max(sizes)) / sizes.count(max(sizes))
            lo = (sizes[0] == min(sizes)) / sizes.count(min(sizes))
            for group in (form, "all"):
                groups[group].append((hi, lo))
        for group, found in groups.items():
            for share in (sum(h for h, _ in found) / len(found), sum(l for _, l in found) / len(found)):
                self.assertLessEqual(share, 0.33, group)
                if group == "all":
                    self.assertGreaterEqual(share, 0.20)


class ArithmeticTests(unittest.TestCase):
    """The figures on which an answer turns, worked out again."""

    def test_planets_seen_edge_on(self):
        # Four seen among 1,000 stars at about one chance in 200 each: several hundred planets.
        self.assertEqual(4 * 200, 800)
        self.assertEqual(1000 / 200, 5)

    def test_a_majority_of_independent_jurors(self):
        from math import comb
        majority = sum(comb(12, k) * (2 / 3) ** k * (1 / 3) ** (12 - k) for k in range(7, 13))
        self.assertGreater(majority, 2 / 3)

    def test_ten_weeks(self):
        import datetime as dt
        self.assertEqual((dt.date(1215, 8, 24) - dt.date(1215, 6, 15)).days, 70)


class BuildTests(unittest.TestCase):
    def test_every_item_is_built_and_the_psat_8_9_leaves_out_the_hard_ones(self):
        util.set_option_count(4)
        titles = {row[2]: row[1] for row in rows()}
        for ceiling in (1.0, 2 / 3):
            built = [b for _, _, b in S.bodies(random.Random(5), ceiling=ceiling)
                     if b.get("stimulus", {}).get("title") in titles]
            want = [t for t, tier in titles.items() if ceiling == 1 or tier != "hard"]
            self.assertEqual(sorted(b["stimulus"]["title"] for b in built), sorted(want))
        spots = collections.Counter(b["correct_choice"] for b in built)
        self.assertEqual(set(spots), set("ABCD"))


if __name__ == "__main__":
    unittest.main()
