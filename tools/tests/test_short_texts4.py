"""The fourth batch of short texts (short_texts4_psat.py, short_texts4_psat89.py): complete, of the
length the test uses, balanced, plainer on the PSAT 8/9, with the numbers and names of the notes.

Run from the repo root:  python3 -m unittest tools.tests.test_short_texts4
"""
from __future__ import annotations

import collections
import datetime as dt
import importlib
import json
import random
import re
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import passages, short_texts as S, short_texts2, short_texts4_psat as P, short_texts4_psat89 as Y, suite_split, util

NEW = {"psat": P, "psat89": Y}
COUNTS = {"psat": 52, "psat89": 63}
READERS = ("WORDS", "COMPLETIONS", "EVIDENCE", "IDEAS", "NOTES", "PAIRS")


def items(mod):
    """(form, tier, title, text, right, [(wrong, note)], explanation or None) for every question."""
    out = []
    for tier, title, text, right, wrong, why in mod.WORDS:
        out.append(("word", tier, title, text, right, wrong, why))
    for tier, title, text, right, wrong, why in mod.COMPLETIONS:
        out.append(("completion", tier, title, text, right, wrong, why))
    for tier, title, text, ask, right, wrong, why in mod.EVIDENCE:
        out.append(("evidence", tier, title, text, right, wrong, why))
    for skill, tier, title, text, ask, right, wrong, why in mod.IDEAS:
        out.append(("main_idea" if skill == "main_idea" else "structure", tier, title, text, right, wrong, why))
    for tier, topic, notes, goals in mod.NOTES:
        for goal, right, wrong in goals:
            out.append(("notes", tier, topic, " ".join(notes), right, wrong, None))
    for tier, title, one, two, ask, right, wrong, why in mod.PAIRS:
        out.append(("pair", tier, title, one + " " + two, right, wrong, why))
    return out


ALL = {exam: items(mod) for exam, mod in NEW.items()}
EVERY = [item for exam in ALL for item in ALL[exam]]
words = lambda text: len(text.split())


class ShapeTests(unittest.TestCase):
    def test_counts(self):
        for exam, want in COUNTS.items():
            self.assertEqual(len(ALL[exam]), want)
            tiers = collections.Counter(tier for _, tier, *_ in ALL[exam])
            self.assertEqual(set(tiers), {"easy", "medium", "hard"})
            forms = collections.Counter(form for form, *_ in ALL[exam])
            self.assertEqual(set(forms), {"word", "completion", "evidence", "main_idea", "structure", "notes", "pair"})

    def test_one_right_answer_and_three_wrong_ones_each_with_its_own_note(self):
        for form, tier, title, text, right, wrong, why in EVERY:
            options = [right] + [w for w, _ in wrong]
            self.assertEqual(len(set(options)), 4, title)
            notes = [note for _, note in wrong]
            self.assertEqual(len(set(notes)), 3, title)
            self.assertTrue(all(words(note) >= 4 for note in notes + [why or "the builder writes this one"]), title)
        notes = [note for *_, wrong, _ in EVERY for _, note in wrong]
        self.assertEqual([n for n, k in collections.Counter(notes).items() if k > 1], [])

    def test_length_of_the_texts(self):
        for form, tier, title, text, *_ in EVERY:
            self.assertTrue(25 <= words(text) <= (110 if form == "pair" else 85), (title, words(text)))
        for mod in NEW.values():
            for _, title, one, two, *_ in mod.PAIRS:
                self.assertTrue(25 <= words(one) <= 80 and 25 <= words(two) <= 80, title)

    def test_blanks_and_endings(self):
        for mod in NEW.values():
            for _, title, text, right, wrong, _ in mod.WORDS:
                self.assertEqual(text.count("______"), 1, title)
                for word in [right] + [w for w, _ in wrong]:
                    self.assertRegex(word, r"^[a-z]+$", title)
            for _, title, text, right, wrong, _ in mod.COMPLETIONS:
                self.assertTrue(text.endswith("______"), title)
                for option in [right] + [w for w, _ in wrong]:
                    first = option.split()[0]
                    self.assertTrue(option[0].islower() or first in text, option)      # or a name from the text
                    self.assertTrue(option.endswith("."), option)
        for form, _, title, _, right, wrong, _ in EVERY:
            ends = {option.rstrip("'").endswith(".") for option in [right] + [w for w, _ in wrong]}
            self.assertEqual(len(ends), 1, title)

    def test_no_title_or_topic_was_used_before(self):
        before = {p["title"] for p in passages.PASSAGES}
        for name in ["short_texts", "short_texts2", *(n for n in S.THIRD if "texts4" not in n)]:
            mod = importlib.import_module(f"content_gen.{name}")
            for part in ("WORDS", "COMPLETIONS", "EVIDENCE", "NOTES", "PAIRS", "GRAPHS"):
                before |= {row[1] for row in getattr(mod, part, [])}
            before |= {row[2] for part in ("IDEAS", "LITERATURE") for row in getattr(mod, part, [])}
        titles = collections.Counter(t for mod in NEW.values() for t in
                                     [row[1] for part in ("WORDS", "COMPLETIONS", "EVIDENCE", "NOTES", "PAIRS") for row in getattr(mod, part)]
                                     + [row[2] for row in mod.IDEAS])
        self.assertEqual([t for t, n in titles.items() if n > 1 or t in before], [])

    def test_american_spelling_and_plain_words(self):
        blob = json.dumps([getattr(mod, part) for mod in NEW.values() for part in READERS], ensure_ascii=False)
        british = r"\b(colour|centre|labelled|neighbour|favour|behaviour|travell|programme|grey|metres?|kilometres?|towards|whilst|theatre)\b"
        self.assertIsNone(re.search(british, blob, re.I))
        self.assertIsNone(re.search(r"\b(delve|tapestry|testament to|pivotal|underscores?|vibrant|nestled)\b|—", blob, re.I))

    def test_questions_about_a_sentence_quote_it(self):
        for mod in NEW.values():
            for _, _, title, text, ask, *_ in mod.IDEAS:
                for quoted in re.findall(r"\('([^']+?)(?:\.\.\. ([^']+))?'\)|detail that '([^']+)'", ask):
                    for part in filter(None, quoted):
                        self.assertIn(part.strip(". "), text, title)
            for *_, one, two, ask, _, _, _ in mod.PAIRS:
                for quoted in re.findall(r"claim that (?:people|statues|a|a single).*'([^']{8,})'|'([^']{8,})'", ask):
                    for part in filter(None, quoted):
                        self.assertIn(part.lower(), one.lower(), ask)


class BalanceTests(unittest.TestCase):
    """Rule 3: right answer longest, and shortest, about as often as chance."""

    def shares(self, rows):
        long = short = 0
        for _, _, _, _, right, wrong, _ in rows:
            sizes = [len(right)] + [len(w) for w, _ in wrong]
            long += (sizes[0] == max(sizes)) / sizes.count(max(sizes))
            short += (sizes[0] == min(sizes)) / sizes.count(min(sizes))
        return long / len(rows), short / len(rows)

    def test_longest_and_shortest(self):
        for exam, rows in ALL.items():
            for share in self.shares(rows):
                self.assertTrue(0.17 <= share <= 0.33, (exam, share))
        for form in ("structure", "notes"):
            for share in self.shares([row for row in EVERY if row[0] == form]):
                self.assertLessEqual(share, 0.33, form)


class NotesTests(unittest.TestCase):
    def test_options_say_only_what_the_notes_say(self):
        for mod in NEW.values():
            for tier, topic, notes, goals in mod.NOTES:
                self.assertTrue(5 <= len(notes) <= 6, topic)
                self.assertEqual(len(goals), 2, topic)
                source = topic + " " + " ".join(notes)
                for goal, right, wrong in goals:
                    for option in [right] + [w for w, _ in wrong]:
                        for number in re.findall(r"\d[\d,.]*\d|\d", option):
                            self.assertIn(number, source, option)
                        for name in re.findall(r"(?<!^)(?<![.!?] )\b[A-Z][a-z]+", option):
                            self.assertIn(name[:4], source, option)


    def test_neither_question_gives_the_answer_of_the_other(self):
        """Both questions on one set of notes can come in one practice test, so no wrong option of
        the one is, or nearly is, the right answer of the other (seven were, in the blind reading)."""
        stop = set("the and that with from were was for had has have who which their this into than when they them there".split())
        content = lambda s: {w for w in re.findall(r"[a-z0-9']{3,}", s.lower()) if w not in stop}
        for mod in NEW.values():
            for _, topic, _, goals in mod.NOTES:
                for (_, _, wrong), (_, right, _) in (goals, goals[::-1]):
                    for option, _ in wrong:
                        shared = len(content(option) & content(right)) / len(content(right))
                        self.assertLess(shared, 0.7, (topic, option))


class LevelTests(unittest.TestCase):
    def test_the_psat_8_9_is_written_in_plainer_sentences(self):
        """Longer words are rarer on the younger test, in the new texts and in all its short texts."""
        def long_words(texts):
            found = [w.strip(".,;:?!'\"()").lower() for t in texts for w in t.split()]
            return sum(len(w) >= 9 for w in found) / len(found)
        new = {exam: long_words([row[3] for row in rows]) for exam, rows in ALL.items()}
        self.assertLess(new["psat89"], new["psat"])
        self.assertLess(new["psat89"], 0.09)


class ArithmeticTests(unittest.TestCase):
    """The figures on which a text or an answer turns, worked out again."""

    def test_figures(self):
        self.assertEqual(9 + 4 + 12, 25)                                   # Twelve Minutes
        self.assertEqual(1828 - 1821, 7)                                   # the Cherokee Phoenix
        self.assertEqual(1865 - 1847, 18)                                  # Mitchell's medal and her post
        self.assertEqual((180 + 120, 88 - 84), (300, 4))                   # lunch survey; feeders
        self.assertEqual(212 - 19, 193)                                    # A Perfect Record
        self.assertGreater(1973 - 1942, 30)                                # Ross at Lockheed
        self.assertTrue(0.5 < 90 / 120 and 18 < 90)                        # 'most' bring lunch because of the line
        # Seven hundred years without leap days: a calendar July falls about 170 days early.
        shift = round(0.2422 * 700)
        self.assertIn((dt.date(2025, 7, 15) - dt.timedelta(days=shift)).month, (1, 2))
        self.assertGreater(33500, 29032)                                   # Mauna Kea and Everest


class BuildTests(unittest.TestCase):
    def test_each_goes_to_its_own_test(self):
        util.set_option_count(4)
        for exam, rows in ALL.items():
            built = [b for _, _, _, b in suite_split.short_texts_for(exam, random.Random(2)) if f"batch:{exam}" in b["tags"]]
            self.assertEqual(len(built), len(rows))
            rights = collections.Counter(next(c["text"] for c in b["choices"] if c["id"] == b["correct_choice"]) for b in built)
            self.assertEqual(rights, collections.Counter(row[4] for row in rows))
            spots = collections.Counter(b["correct_choice"] for b in built)
            self.assertLess(max(spots.values()), 0.42 * len(built))


if __name__ == "__main__":
    unittest.main()
