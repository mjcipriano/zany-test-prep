"""Wrong answers written for their own question, and AP English Language.

History and concept courses used to fill their wrong options with the right
answers to other questions. These tests keep the purpose-written tables
complete, distinct from every real answer, balanced in length, and in use.
"""
import collections
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import exam_files  # noqa: E402
from content_gen import (apush_gen, concept_gen, lang_gen, lang_reading2, lang_sets, lang_writing2, topics_aplang,  # noqa: E402,F401
                         world_gen)
from content_gen import bio_gen, gov_gen, hug_gen, psych_gen, stats_gen  # noqa: E402,F401  (fill concept_gen.ROWS)
from content_gen import csp_gen, env_gen, lit_gen, macro_gen, micro_gen  # noqa: E402,F401  (the same)
from content_gen import wrong_apush, wrong_concepts, wrong_world  # noqa: E402
from content_gen.lang_reading import READ  # noqa: E402
from content_gen.lang_writing import WRITE  # noqa: E402

FIELD = {"d": 2, "c": 3, "e": 4}       # description, cause, effect in a history entry


def _apush_entries():
    return [e for entries in apush_gen.PERIODS.values() for e in entries]


def _world_entries():
    return [e for _, _, entries in world_gen.TOPICS.values() for e in entries]


def _bundle(exam):
    data = exam_files.load(exam)
    qs = data["questions"]
    return qs if isinstance(qs, list) else list(qs.values())


def _borrowed_statements(exam):
    """Share of sentence-length wrong options that are the right answer to a
    different question in the same exam."""
    mc = [q for q in _bundle(exam) if q.get("question_type") == "multiple_choice"]
    right = collections.defaultdict(set)
    for q in mc:
        right[next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"])].add(q["prompt"])
    wrong = borrowed = 0
    for q in mc:
        for c in q["choices"]:
            if c["id"] == q["correct_choice"] or len(c["text"].split()) < 7:
                continue
            wrong += 1
            borrowed += any(p != q["prompt"] for p in right.get(c["text"], ()))
    return borrowed / max(wrong, 1)


class HistoryTableTests(unittest.TestCase):
    TABLES = (("apush", _apush_entries, wrong_apush.WRONG), ("apworld", _world_entries, wrong_world.WRONG))

    def test_every_development_has_three_wrong_answers_of_each_kind(self):
        for exam, entries, table in self.TABLES:
            names = [e[0] for e in entries()]
            self.assertEqual(set(names), set(table), exam)
            for name, kinds in table.items():
                self.assertEqual(set(kinds), set(FIELD), name)
                for kind, options in kinds.items():
                    self.assertEqual(len(set(options)), 3, f"{exam}: {name}/{kind}")

    def test_no_wrong_answer_is_a_real_description_cause_or_effect(self):
        for exam, entries, table in self.TABLES:
            real = {e[i].rstrip(".") for e in entries() for i in FIELD.values() if e[i]}
            for name, kinds in table.items():
                for kind, options in kinds.items():
                    for option in options:
                        self.assertNotIn(option, real, f"{exam}: {name}/{kind}")

    def test_the_right_answer_is_not_usually_the_longest(self):
        for exam, entries, table in self.TABLES:
            rows = entries()
            for kind, i in FIELD.items():
                longest = sum(len(e[i].rstrip(".")) > max(map(len, table[e[0]][kind])) for e in rows)
                shortest = sum(len(e[i].rstrip(".")) < min(map(len, table[e[0]][kind])) for e in rows)
                self.assertLess(longest / len(rows), 0.40, f"{exam}/{kind}")
                self.assertLess(shortest / len(rows), 0.40, f"{exam}/{kind}")


class ConceptTableTests(unittest.TestCase):
    def test_every_term_of_a_covered_course_has_two_wrong_definitions(self):
        covered = collections.defaultdict(dict)
        for skill, rows in concept_gen.ROWS.items():
            covered[skill.split("_")[0]].update({r[0]: r[1] for r in rows})
        self.assertEqual(set(wrong_concepts.WRONG), {"psy", "hug", "gov", "bio", "stat", "lang", "env", "mac", "mic", "csp", "lit"})
        for prefix, table in wrong_concepts.WRONG.items():
            self.assertEqual(set(table), set(covered[prefix]), prefix)
            real = set(covered[prefix].values())
            for term, options in table.items():
                self.assertIn(len(set(options)), (2, 3, 4), term)   # a third, and in courses with five choices a fourth, where wrong_more supplies one
                for option in options:
                    self.assertNotIn(option, real, f"{prefix}: {term}")

    def test_definition_questions_use_the_written_wrong_answers(self):
        import random
        rng = random.Random(5)
        rows = concept_gen.ROWS["lang_devices"]
        written = {concept_gen.cap(w) for pair in wrong_concepts.WRONG["lang"].values() for w in pair}
        meaning = lang_gen.FAMILIES["lang_devices"]["easy"][1]
        self.assertTrue(meaning.__name__.endswith("_meaning"))
        for _ in range(40):
            body = meaning(rng, "easy")
            wrong = [c["text"] for c in body["choices"] if c["id"] != body["correct_choice"]]
            self.assertEqual(sum(w in written for w in wrong), 2, body["prompt"])
        self.assertEqual(len(rows), 12)


class BundleTests(unittest.TestCase):
    def test_wrong_statements_are_rarely_another_questions_answer(self):
        # before the tables: about 0.70 in the history courses and 0.75 in the concept courses
        for exam in ("apush", "apworld"):
            self.assertLess(_borrowed_statements(exam), 0.15, exam)
        for exam in ("appsych", "aphug", "apgov", "apbio", "aplang"):
            self.assertLess(_borrowed_statements(exam), 0.50, exam)


class LangTests(unittest.TestCase):
    def test_passages_and_drafts_are_complete(self):
        self.assertEqual([t for t, _, _ in READ], ["easy"] * 3 + ["medium"] * 3 + ["hard"] * 3)
        self.assertEqual([t for t, _, _ in WRITE], ["easy"] * 2 + ["medium"] * 2 + ["hard"] * 2)
        for sets, low, high in ((READ, 200, 300), (WRITE, 90, 170)):
            for _, stim, _ in sets:
                words = len(stim["text"].split())
                self.assertTrue(low <= words <= high, (stim["title"], words))
        for tier, stim, questions in READ + WRITE:
            self.assertEqual(len(questions), 12, stim["title"])
            prompts = [q[1] for q in questions]
            self.assertEqual(len(set(prompts)), 12, stim["title"])
            for _, prompt, right, wrong, why in questions:
                self.assertEqual(len({right, *(w for w, _ in wrong)}), 4, prompt)
                self.assertTrue(why.strip(), prompt)

    def test_quotations_in_reading_questions_come_from_the_passage(self):
        for _, stim, questions in READ:
            passage = " ".join(stim["text"].lower().split())      # a quotation may run across a paragraph break
            for _, prompt, _, wrong, why in questions:
                for quoted in re.findall(r"“([^”]+)”", " ".join([prompt, why, *(note for _, note in wrong)])):
                    for part in quoted.split("..."):
                        part = part.strip().rstrip(",.")
                        if len(part.split()) >= 3:
                            self.assertIn(part.lower(), passage, stim["title"])

    def test_sentence_numbers_in_writing_questions_exist(self):
        for _, stim, questions in WRITE:
            count = len(re.findall(r"\(\d+\)", stim["text"]))
            self.assertEqual(re.findall(r"\((\d+)\)", stim["text"]), [str(i) for i in range(1, count + 1)])
            for _, prompt, right, wrong, why in questions:
                for n in re.findall(r"[Ss]entences? (\d+)", " ".join([prompt, right, why, *(x for pair in wrong for x in pair)])):
                    self.assertLessEqual(int(n), count, prompt)

    def test_length_does_not_point_to_the_answer(self):
        for sets, name in ((READ, "reading"), (WRITE, "writing")):
            questions = [q for _, _, qs in sets for q in qs]
            longest = sum(len(q[2]) > max(len(w) for w, _ in q[3]) for q in questions) / len(questions)
            shortest = sum(len(q[2]) < min(len(w) for w, _ in q[3]) for q in questions) / len(questions)
            self.assertLess(longest, 0.33, name)
            self.assertLess(shortest, 0.33, name)

    def test_a_lesson_keeps_each_passage_s_questions_together(self):
        by_lesson = collections.defaultdict(list)
        for q in _bundle("aplang"):
            if q["question_type"] == "passage_reading" and q["question_id"].startswith(q["lesson_id"] + "-q"):
                by_lesson[q["lesson_id"]].append(q)    # a lesson's own questions; the exam-length sets are practice files
        self.assertEqual(len(by_lesson), 24)       # eight reading and writing topics, three tiers each
        for lesson, questions in by_lesson.items():
            questions.sort(key=lambda q: q["question_id"])
            titles = [q["stimulus"]["title"] for q in questions]
            runs = [t for i, t in enumerate(titles) if i == 0 or titles[i - 1] != t]
            self.assertEqual(len(runs), len(set(titles)), lesson)
            self.assertIn(len(set(titles)), (2, 3), lesson)
            self.assertEqual(len({(q["stimulus"]["title"], q["prompt"]) for q in questions}), len(questions), lesson)

    def test_the_practice_test_can_deal_each_passage_as_a_set(self):
        sets = collections.Counter()
        for q in _bundle("aplang"):
            tags = [t for t in q["tags"] if t.startswith(lang_gen.SET_TAG)]
            self.assertEqual(len(tags), 1 if q["question_type"] == "passage_reading" else 0, q["question_id"])
            sets.update(tags)
        # nine short passages; six short drafts (twelve questions and four on audience); fourteen
        # exam-length passages; twelve exam-length drafts
        self.assertEqual(collections.Counter(sets.values()), {12: 9 + 14, 16: 6, 8: 12})

    def test_every_written_question_is_in_the_exam_once(self):
        prompts = collections.Counter((q["stimulus"]["title"], q["prompt"]) for q in _bundle("aplang")
                                      if q["question_type"] == "passage_reading")
        written = [(stim["title"], q[1]) for _, stim, qs in READ + WRITE for q in qs]
        written += [(title + " · a student's draft", q[1]) for title, qs in lang_writing2.SHORT_AUD.items() for q in qs]
        written += [(lang_sets.stimulus(s)["title"], q[1]) for s in lang_reading2.SETS2 + lang_writing2.DRAFTS2 + topics_aplang.READINGS3 + topics_aplang.DRAFTS3
                    for q in s["questions"]]
        self.assertEqual(sorted(prompts), sorted(written))
        self.assertEqual(set(prompts.values()), {1})


if __name__ == "__main__":
    unittest.main()
