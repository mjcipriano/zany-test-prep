"""The hand-written single-question texts for the SAT suite (short_texts.py):
complete, distinct, in the forms they claim, and balanced in length.

Run from the repo root:  python3 -m unittest tools.tests.test_short_texts
"""
from __future__ import annotations

import collections
import json
import random
import re
import unittest

from tools.tests import helpers
from content_gen import short_texts as S, short_texts2 as T, util


BATCHES = (S, T)


def texts(name):
    """The rows of one list (WORDS, NOTES, ...) from every batch."""
    return [row for batch in BATCHES for row in getattr(batch, name, [])]


def all_items():
    """(form, tier, text or None, right, [wrong texts], [notes]) for every item."""
    out = []
    for tier, title, text, right, wrong, why in texts("WORDS"):
        out.append(("word", tier, text, right, [w for w, _ in wrong], [n for _, n in wrong] + [why]))
    for tier, title, text, right, wrong, why in texts("COMPLETIONS"):
        out.append(("completion", tier, text, right, [w for w, _ in wrong], [n for _, n in wrong] + [why]))
    for tier, title, text, ask, right, wrong, why in texts("EVIDENCE"):
        out.append(("evidence", tier, text, right, [w for w, _ in wrong], [n for _, n in wrong] + [why]))
    for skill, tier, title, text, ask, right, wrong, why in texts("IDEAS"):
        out.append(("idea", tier, text, right, [w for w, _ in wrong], [n for _, n in wrong] + [why]))
    for skill, tier, key, ask, right, wrong, why in S.POEMS:
        out.append(("poem", tier, S._poem(key)["text"], right, [w for w, _ in wrong], [n for _, n in wrong] + [why]))
    for tier, topic, notes, goals in texts("NOTES"):
        for goal, right, wrong in goals:
            out.append(("notes", tier, None, right, [w for w, _ in wrong], [n for _, n in wrong] + [goal]))
    for tier, title, one, two, ask, right, wrong, why in T.PAIRS:
        out.append(("pair", tier, one + " " + two, right, [w for w, _ in wrong], [n for _, n in wrong] + [why]))
    return out


class ShapeTests(unittest.TestCase):
    def test_every_item_has_one_right_answer_and_three_distinct_wrong_ones(self):
        for form, tier, text, right, wrong, notes in all_items():
            self.assertIn(tier, ("easy", "medium", "hard"))
            self.assertEqual(len(wrong), 3, right)
            self.assertEqual(len({right, *wrong}), 4, right)
            self.assertTrue(all(n.strip() for n in notes), right)

    def test_every_tier_of_every_form_has_items(self):
        seen = collections.Counter((form, tier) for form, tier, *_ in all_items())
        for form in ("word", "completion", "evidence", "notes", "pair"):
            for tier in ("easy", "medium", "hard"):
                self.assertGreaterEqual(seen[(form, tier)], 5, (form, tier))
        self.assertGreaterEqual(len(all_items()), 186)

    def test_texts_are_of_the_length_the_test_uses(self):
        """25 to 150 words, as the assessment framework gives for a Reading and Writing text."""
        for form, tier, text, right, wrong, notes in all_items():
            if text is not None:
                self.assertTrue(25 <= len(text.split()) <= 150, (len(text.split()), text[:40]))

    def test_blanks(self):
        for tier, title, text, right, wrong, why in texts("WORDS"):
            self.assertEqual(text.count("______"), 1, title)
            for word in [right] + [w for w, _ in wrong]:
                self.assertRegex(word, r"^[a-z]+$", title)
        for tier, title, text, right, wrong, why in texts("COMPLETIONS"):
            self.assertTrue(text.endswith("______"), title)
            for option in [right] + [w for w, _ in wrong]:
                self.assertTrue(option.endswith("."), option)
                self.assertTrue(option[0].islower(), option)

    def test_titles_are_distinct(self):
        titles = [row[1] for name in ("WORDS", "COMPLETIONS", "EVIDENCE", "PAIRS") for row in texts(name)]
        titles += [row[2] for row in texts("IDEAS")]
        self.assertEqual(len(titles), len(set(titles)))

    def test_paired_texts(self):
        """Each of the two texts is short, the pair together stays within 150 words, and the
        question is asked in a form the test uses."""
        for tier, title, one, two, ask, right, wrong, why in T.PAIRS:
            self.assertTrue(25 <= len(one.split()) <= 80, title)
            self.assertTrue(25 <= len(two.split()) <= 80, title)
            self.assertLessEqual(len((one + " " + two).split()), 150, title)
            self.assertTrue(ask.startswith("Based on the texts,") or "Text 1 and Text 2" in ask, title)

    def test_american_spelling(self):
        british = re.compile(r"\b(colour|centre|labelled|neighbour|favour|behaviour|travell|programme|grey|metres?)\b", re.I)
        names = ("WORDS", "COMPLETIONS", "EVIDENCE", "IDEAS", "NOTES", "PAIRS")
        blob = json.dumps([texts(name) for name in names] + [T.SCREENS], ensure_ascii=False)
        self.assertIsNone(british.search(blob))


class PoemTests(unittest.TestCase):
    """Poems are the texts held and credited for AP Literature, used whole and unchanged."""

    def test_every_poem_is_public_domain_and_credited(self):
        from content_gen import lit_texts, lit_texts2
        keys = [key for _, _, key, *_ in S.POEMS]
        self.assertEqual(len(keys), len(set(keys)))
        for key in keys:
            stim = S._poem(key)
            held = lit_texts.TEXTS[key] if key in S._OLDER else lit_texts2.TEXTS[key]
            self.assertEqual(stim["text"], held)
            year = int(re.search(r"(\d{4})$", stim["title"]).group(1))
            self.assertLessEqual(year, lit_texts2.PUBLIC_DOMAIN_THROUGH, key)
            self.assertIn(" · ", stim["title"])

    def test_older_credit_lines_match_the_ones_ap_literature_uses(self):
        source = (helpers.ROOT / "tools" / "content_gen" / "lit_reading.py").read_text()
        for key, line in S._OLDER.items():
            title, credit = line.split(" · ")
            self.assertIn(f'"{key}", "{title}", "{credit}"', source, key)

    def test_quotations_in_the_notes_are_in_the_poem_word_for_word(self):
        def plain(s):
            return " ".join(s.replace("’", "'").split())
        for _, _, key, ask, right, wrong, why in S.POEMS:
            text = plain(S._poem(key)["text"])
            for note in [why] + [n for _, n in wrong]:
                for quoted in re.findall(r"'([^']{4,}?)'(?![a-z])", plain(note)):
                    for part in quoted.split(" / "):
                        self.assertIn(part.strip().rstrip(".,;:"), text, (key, part))


class WrongAnswerTests(unittest.TestCase):
    def test_no_wrong_answer_is_the_right_answer_of_another_question(self):
        """Rule 2. Single words are exempt: a common word may be right in one blank and wrong in another."""
        rights = {right for form, tier, text, right, wrong, notes in all_items() if form != "word"}
        for form, tier, text, right, wrong, notes in all_items():
            if form == "word":
                continue
            for w in wrong:
                self.assertFalse(w in rights, w)

    def test_sentences_from_notes_state_only_what_the_notes_state(self):
        """Every figure and every capitalized name in an option is in the notes or the topic."""
        for tier, topic, notes, goals in texts("NOTES"):
            source = topic + " " + " ".join(notes)
            for goal, right, wrong in goals:
                for option in [right] + [w for w, _ in wrong]:
                    for number in re.findall(r"\d[\d,.]*\d|\d", option):
                        self.assertIn(number, source, (option, number))
                    for name in re.findall(r"(?<!^)(?<![.!?] )\b[A-Z][a-z]+", option):
                        self.assertIn(name[:4], source, (option, name))

    def test_each_set_of_notes_asks_for_two_different_things(self):
        for tier, topic, notes, goals in texts("NOTES"):
            self.assertEqual(len(goals), 2, topic)
            self.assertNotEqual(goals[0][0], goals[1][0])
            self.assertNotEqual(goals[0][1], goals[1][1])
            self.assertTrue(4 <= len(notes) <= 6, topic)


class LengthTests(unittest.TestCase):
    """Rule 3: the right answer is the longest, or the shortest, no more often than chance plus 0.08.
    A tie for longest counts as a share."""

    def shares(self, form):
        longest = shortest = n = 0
        for f, tier, text, right, wrong, notes in all_items():
            if f != form:
                continue
            lens = [len(right)] + [len(w) for w in wrong]
            n += 1
            if lens[0] == max(lens):
                longest += 1 / lens.count(max(lens))
            if lens[0] == min(lens):
                shortest += 1 / lens.count(min(lens))
        return longest / n, shortest / n

    def test_balance_by_form(self):
        for form in ("word", "completion", "evidence", "idea", "poem", "notes", "pair"):
            longest, shortest = self.shares(form)
            self.assertLessEqual(longest, 0.25 + 0.08 + 0.005, form)
            self.assertLessEqual(shortest, 0.25 + 0.08 + 0.005, form)


class BuildTests(unittest.TestCase):
    def test_bodies_are_the_same_for_the_same_seed(self):
        util.set_option_count(4)
        a, b = S.bodies(random.Random(5)), S.bodies(random.Random(5))
        self.assertEqual(json.dumps(a, sort_keys=True), json.dumps(b, sort_keys=True))
        first_two = [b for _, _, b in a if not any(t.startswith("batch:") for t in b["tags"])]
        self.assertEqual(len(first_two), len(all_items()))

    def test_the_psat_8_9_leaves_out_the_hard_ones(self):
        util.set_option_count(4)
        tiers = collections.Counter(tier for _, tier, _ in S.bodies(random.Random(5), ceiling=2 / 3))
        self.assertEqual(tiers["hard"], 0)
        self.assertGreater(tiers["easy"], 15)

    def test_the_right_answer_lands_in_every_position(self):
        util.set_option_count(4)
        spots = collections.Counter(b["correct_choice"] for _, _, b in S.bodies(random.Random(5)))
        self.assertEqual(set(spots), {"A", "B", "C", "D"})
        self.assertLess(max(spots.values()), 0.4 * sum(spots.values()))

    def test_they_are_in_the_generated_exams(self):
        """In the SAT's practice bank; in the two PSATs, in the lessons as well (suite_split.py),
        and in every tier. (The PSAT 8/9 had none in its hard tier until v3.20.0. It still takes no
        text stated as hard here: see test_suite_split.py.)"""
        for exam in ("sat", "psat", "psat89"):
            found = collections.Counter()
            for path in (helpers.ROOT / "content" / "exams" / exam / "questions").glob("**/*.json"):
                for q in json.loads(path.read_text()):
                    if "short-text" in q.get("tags", []):
                        found[q["difficulty"]] += 1
                        if exam == "sat":
                            self.assertIn("-b", q["question_id"])
            for tier in ("easy", "medium", "hard"):
                self.assertGreater(found[tier], 15, (exam, tier))

    def test_lessons_name_the_forms_on_the_sat_suite_only(self):
        """The extra lesson screens are added to SAT-suite lessons; the ACT, which shares the
        cards and has no such forms, does not get them."""
        def titles(exam, skill):
            out = []
            for path in (helpers.ROOT / "content" / "exams" / exam / "lessons").glob("**/*.json"):
                lesson = json.loads(path.read_text())
                if lesson["skill"] == skill:
                    out.append([s["title"] for s in lesson["teaching_card"].get("screens", [])])
            return out
        for skill, screen in T.SCREENS.items():
            for exam in ("sat", "psat", "psat89"):
                found = titles(exam, skill)
                self.assertTrue(found, (exam, skill))
                for screens in found:
                    self.assertEqual(screens.count(screen["title"]), 1, (exam, skill))
            for screens in titles("act", skill):
                self.assertNotIn(screen["title"], screens, skill)

    def test_the_first_batch_is_not_disturbed_by_the_second(self):
        """(The third batch, tagged ``batch:``, has a stream for each module.) The second batch comes after the first from the same stream, and each exam's
        short-text questions keep their order: blanks of the first batch, then the rest."""
        util.set_option_count(4)
        bodies = [b for b in S.bodies(random.Random(5)) if not any(t.startswith("batch:") for t in b[2]["tags"])]
        first = len(S.WORDS)
        self.assertEqual([b["stimulus"]["title"] for _, _, b in bodies[:first]], [row[1] for row in S.WORDS])
        self.assertEqual(bodies[-1][0], "cross_text_connections")
        self.assertEqual(bodies[-1][2]["stimulus"]["type"], "paired_passages")


if __name__ == "__main__":
    unittest.main()
