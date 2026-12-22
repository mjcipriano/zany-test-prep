"""The notes and paired texts of the third batch of SAT-suite short texts
(short_texts3_notes.py): complete, distinct, within the notes, and balanced in length.

Run from the repo root:  python3 -m unittest tools.tests.test_short_texts3_notes
"""
from __future__ import annotations

import collections
import json
import random
import re
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import short_texts as S, short_texts2 as T, short_texts3_notes as N, util


def notes_questions():
    """Wrong options as plain sentences; their reasons come from notes_reasons."""
    for tier, topic, notes, goals in N.NOTES:
        for goal, right, wrong in goals:
            yield tier, topic, notes, goal, right, [w[0] if isinstance(w, tuple) else w for w in wrong]


def notes_reasons():
    """(topic, goal, wrong option, reason); the reason is None for an option written without one."""
    for tier, topic, notes, goals in N.NOTES:
        for goal, right, wrong in goals:
            for w in wrong:
                yield (topic, goal, *(w if isinstance(w, tuple) else (w, None)))


def options():
    """(tier, form, right, [wrong]) for all ninety questions."""
    out = [(tier, "notes", right, wrong) for tier, _, _, _, right, wrong in notes_questions()]
    return out + [(row[0], "pair", row[5], [w for w, _ in row[6]]) for row in N.PAIRS]


def own_bodies(rng):
    """The questions this module adds, built the way short_texts.bodies builds them."""
    out = []
    add = lambda skill, tier, body: out.append((skill, tier, body))
    S._batch(rng, add, [], [], [], [], [], N.NOTES)
    S._pairs(rng, add, N.PAIRS)
    return out


class ShapeTests(unittest.TestCase):
    def test_counts_and_tiers(self):
        self.assertEqual(len(N.NOTES), 30)
        self.assertEqual(len(N.PAIRS), 30)
        tiers = collections.Counter(tier for tier, *_ in options())
        self.assertEqual(sum(tiers.values()), 90)
        for tier, share in (("easy", 0.25), ("medium", 0.40), ("hard", 0.35)):
            self.assertAlmostEqual(tiers[tier] / 90, share, delta=0.03, msg=tier)

    def test_four_distinct_options(self):
        for tier, form, right, wrong in options():
            self.assertEqual(len(wrong), 3, right)
            self.assertEqual(len({o.lower() for o in [right, *wrong]}), 4, right)

    def test_every_wrong_answer_of_a_pair_has_its_own_note(self):
        for tier, title, one, two, ask, right, wrong, why in N.PAIRS:
            notes = [n for _, n in wrong] + [why]
            self.assertTrue(all(n.endswith((".", ".'")) for n in notes), title)
            self.assertEqual(len(set(notes)), 4, title)

    def test_topics_and_titles_are_new(self):
        topics = [row[1] for row in S.NOTES + T.NOTES + N.NOTES]
        self.assertEqual(len(topics), len(set(topics)))
        titles = [row[1] for m in (S, T, N) for name in ("WORDS", "COMPLETIONS", "EVIDENCE", "PAIRS")
                  for row in getattr(m, name, [])] + [row[2] for m in (S, T) for row in m.IDEAS]
        self.assertEqual(len(titles), len(set(titles)))

    def test_paired_texts_are_short_and_asked_about_in_a_form_the_test_uses(self):
        for tier, title, one, two, ask, right, wrong, why in N.PAIRS:
            self.assertTrue(25 <= len(one.split()) <= 80, title)
            self.assertTrue(25 <= len(two.split()) <= 80, title)
            self.assertLessEqual(len((one + " " + two).split()), 150, title)
            self.assertTrue(ask.startswith("Based on the texts,") or "Text 1 and Text 2" in ask, title)

    def test_american_spelling_and_no_dashes(self):
        blob = json.dumps([N.NOTES, N.PAIRS], ensure_ascii=False)
        self.assertIsNone(re.search(r"\b(colour|centre|labelled|neighbour|favour|behaviour|travell|programme|grey|metres?)", blob, re.I))
        self.assertNotIn("\u2014", blob)

    def test_quotations_in_a_pair_are_in_its_texts(self):
        def plain(s):
            return " ".join(s.split()).lower()
        for tier, title, one, two, ask, right, wrong, why in N.PAIRS:
            source = plain(one + " " + two)
            for note in [ask, why] + [n for _, n in wrong]:
                for quoted in re.findall(r"(?<![A-Za-z])'([^']+?)'(?![a-z])", note):
                    self.assertIn(plain(quoted).rstrip(".,;:"), source, (title, quoted))


class NotesTests(unittest.TestCase):
    def test_each_set_has_four_to_six_notes_and_two_goals(self):
        for tier, topic, notes, goals in N.NOTES:
            self.assertTrue(4 <= len(notes) <= 6, topic)
            self.assertEqual(len(goals), 2, topic)
            self.assertNotEqual(goals[0][0], goals[1][0])
            self.assertNotEqual(goals[0][1], goals[1][1])

    def test_goals_vary(self):
        goals = [goal for _, _, _, goal, _, _ in notes_questions()]
        self.assertEqual(len(set(goals)), 60)
        self.assertLessEqual(max(collections.Counter(g.split()[0] for g in goals).values()), 24)

    def test_options_state_only_what_the_notes_state(self):
        """Every figure and every capitalized name in an option is in the notes or the topic."""
        for tier, topic, notes, goal, right, wrong in notes_questions():
            source = topic + " " + " ".join(notes)
            for option in [right] + wrong:
                for number in re.findall(r"\d[\d,.]*\d|\d", option):
                    self.assertIn(number, source, (option, number))
                for name in re.findall(r"(?<!^)(?<![.!?] )\b[A-Z][a-z]+", option):
                    self.assertIn(name[:4], source, (option, name))

    def test_worked_out_spans_match_the_dates_in_the_notes(self):
        """Spans that an option gives in words, worked out again from dates typed a second time."""
        self.assertEqual(1829 - 1815, 14)                       # Braille: 'fourteen years later'
        self.assertEqual(1829 - 1821, 8)                        # 'eight years later'
        self.assertEqual(1325 - 1295, 30)                       # Ibn Battuta: 'thirty years after'
        self.assertGreater(1354 - 1295, 50)                     # 'more than fifty years'
        self.assertGreater(min(1295 - 1271, 1354 - 1325), 20)   # 'more than twenty years'
        self.assertEqual(round(73000 / 15000), 5)               # 'nearly five times'
        self.assertLess(73000 / 15000, 5)
        self.assertLess(1400 / 3000, 0.5)                       # the Globe: 'fewer than half'
        self.assertEqual(round((1609 + 199) / 100), 18)         # 'eighteen centuries' (no year 0)
        self.assertLess(1937 - 1854, 100)                       # 'less than one'
        self.assertEqual(2014 - 2004, 10)                       # Rosetta: 'ten years'
        self.assertGreater(1935 - 1863, 70)                     # Orchard Street: 'more than seventy'
        self.assertEqual(1794 - 1776, 18)                       # Germain: 'about eighteen'
        self.assertEqual(1889 - 1873, 16)                       # Verne: 'about sixteen'
        self.assertEqual(1915 - 1908, 7)                        # Noether: 'seven years'


class WrongAnswerTests(unittest.TestCase):
    def test_no_wrong_answer_is_the_right_answer_of_another_question(self):
        older = {right for m in (S, T) for row in m.NOTES for _, right, _ in row[3]} | {row[5] for row in T.PAIRS}
        rights = older | {right for _, _, right, _ in options()}
        for _, _, _, wrong in options():
            for w in wrong:
                self.assertNotIn(w, rights)

    def test_length_does_not_point_to_the_answer(self):
        for form in ("notes", "pair"):
            longest = shortest = n = 0
            for tier, f, right, wrong in options():
                if f != form:
                    continue
                lens = [len(right)] + [len(w) for w in wrong]
                n += 1
                longest += (lens[0] == max(lens)) / lens.count(max(lens))
                shortest += (lens[0] == min(lens)) / lens.count(min(lens))
            for share in (longest / n, shortest / n):
                self.assertTrue(0.20 <= share <= 0.30, (form, longest / n, shortest / n))


class ReasonTests(unittest.TestCase):
    def test_every_wrong_sentence_has_its_own_reason(self):
        rows = list(notes_reasons())
        self.assertEqual(len(rows), 180)
        for topic, goal, option, reason in rows:
            self.assertIsNotNone(reason, option)
            self.assertNotIn("This is accurate", reason)     # the loader's stock reason
            self.assertNotIn(goal, reason)
            self.assertNotEqual(reason, option)
            self.assertTrue(8 <= len(reason.split()) <= 30, reason)
            self.assertTrue(reason[0].isupper() and reason.endswith("."), reason)
            self.assertIsNone(re.search(r"[.!?] [A-Z]", reason), reason)   # one sentence
        self.assertEqual(len({reason for *_, reason in rows}), 180)

    def test_reasons_do_not_all_open_alike(self):
        opens = collections.Counter(" ".join(reason.split()[:3]) for *_, reason in notes_reasons())
        self.assertLessEqual(max(opens.values()), 6, opens.most_common(3))

    def test_reasons_state_only_what_the_notes_state(self):
        notes = {topic: topic + " " + " ".join(lines) for _, topic, lines, _ in N.NOTES}
        for topic, goal, option, reason in notes_reasons():
            for number in re.findall(r"\d[\d,.]*\d|\d", reason):
                self.assertIn(number, notes[topic], reason)
            for name in re.findall(r"(?<!^)\b[A-Z][a-z]+", reason):
                self.assertIn(name[:4], notes[topic], reason)

    def test_the_reasons_reach_the_built_questions(self):
        util.set_option_count(4)
        made = json.dumps(own_bodies(random.Random(3)), ensure_ascii=False)
        self.assertNotIn("This is accurate, but it does not", made)
        for *_, reason in notes_reasons():
            self.assertIn(json.dumps(reason, ensure_ascii=False)[1:-1], made)


class BuildTests(unittest.TestCase):
    def test_the_builder_takes_every_row(self):
        util.set_option_count(4)
        made = own_bodies(random.Random(3))
        self.assertEqual(collections.Counter(skill for skill, _, _ in made),
                         {"rhetorical_synthesis": 60, "cross_text_connections": 30})
        self.assertEqual(json.dumps(made), json.dumps(own_bodies(random.Random(3))))
        for _, _, body in made:
            self.assertEqual(len(body["choices"]), 4)

    def test_they_are_in_the_batch_the_exams_use(self):
        util.set_option_count(4)
        prompts = [b["prompt"] for _, _, b in S.bodies(random.Random(5))]
        for tier, topic, notes, goal, *_ in notes_questions():
            self.assertEqual(sum(f"The student wants to {goal}." in p for p in prompts), 1, goal)


if __name__ == "__main__":
    unittest.main()
