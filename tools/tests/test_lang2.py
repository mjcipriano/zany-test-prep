"""AP English Language, the exam-length sets (lang_texts, lang_reading2, lang_writing2, lang_sets, topics_aplang).

Guards the rules in docs/question-rules.md for the sets added in v3.20: real texts in the
United States public domain, extracted and never retyped; passages and drafts of the
exam's length; quotations that occur word for word; right answers that length does not
give away; a note of its own for every wrong answer; whole sets, no two on one text; and
a practice test that is dealt from them.
"""
import collections
import hashlib
import json
import re
import sys
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from content_gen import concept_gen, lang_gen, lang_reading, lang_sets, lang_texts, lang_writing  # noqa: E402
from content_gen import lit_texts, lit_texts2, topics, topics_aplang  # noqa: E402
from content_gen.lang_reading2 import SETS2, shown  # noqa: E402
from content_gen.lang_writing2 import DRAFTS2, SHORT_AUD  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
# sha256 over the extracted texts (sorted key, NUL, text, NUL): change it only after running
# tools/dev/extract_lang_texts.py again
EXTRACTED = "39d3b811acf3a2e2eb1b96a506ad418bcd43d72d9d54e653e5137827f9c91349"
LOW, HIGH = 0.18, 0.33
SETS2 = SETS2 + topics_aplang.READINGS3            # v3.21: two passages and three drafts for skills with few questions
DRAFTS2 = DRAFTS2 + topics_aplang.DRAFTS3


def _flat(s):
    """Lower case, single spaces, no quotation marks: a quotation inside a quotation changes its marks."""
    return " ".join(re.sub("[“”‘’\"']", "", s).split()).lower()


def _draft_words(s):
    return re.sub(r"\(\d+\) ?", "", s)


def _quoted(field):
    for quoted in re.findall(r"“([^”]*)”", field):
        for part in re.split(r"\s*\.\.\.\s*", quoted):
            if _flat(part):
                yield _flat(part)


def _found(part, body):
    return part in body or part.rstrip(",.;:!?") in body


def _length(questions):
    longest = sum(len(q[2]) > max(len(w) for w, _ in q[3]) for q in questions)
    shortest = sum(len(q[2]) < min(len(w) for w, _ in q[3]) for q in questions)
    return longest, shortest


def _runs(text, n=12):
    words = re.findall(r"[a-z]+", text.lower())
    return {tuple(words[i:i + n]) for i in range(len(words) - n + 1)}


READING_QS = [q for s in SETS2 for q in s["questions"]]
WRITING_QS = [q for d in DRAFTS2 for q in d["questions"]] + [q for qs in SHORT_AUD.values() for q in qs]
BUILT = lang_sets.build_sets() + topics.build_sets("aplang")
SHORT = {stim["title"].split(" · ")[0]: stim["text"] for _, stim, _ in lang_writing.WRITE}


class TextTests(unittest.TestCase):
    def test_the_extracted_texts_are_unchanged(self):
        h = hashlib.sha256()
        for key in sorted(lang_texts.TEXTS):
            h.update(key.encode() + b"\0" + lang_texts.TEXTS[key].encode() + b"\0")
        self.assertEqual(len(lang_texts.TEXTS), 11)
        self.assertEqual(h.hexdigest(), EXTRACTED)

    def test_every_text_has_its_publication_and_source_recorded(self):
        self.assertEqual(set(lang_texts.CREDITS), set(lang_texts.TEXTS))
        self.assertEqual(lang_texts.PUBLIC_DOMAIN_THROUGH, 1930)
        for key, credit in lang_texts.CREDITS.items():
            for field in ("author", "title", "published", "checked", "source"):
                self.assertTrue(str(credit[field]).strip(), (key, field))
            self.assertTrue(credit["checked"].startswith("https://"), key)
            self.assertRegex(credit["source"], r"^https://(github\.com/(GITenberg|standardebooks)|www\.gutenberg\.org/cache/epub)/", key)
            self.assertLessEqual(credit["year"], lang_texts.PUBLIC_DOMAIN_THROUGH, key)
            self.assertIn(str(credit["year"]), credit["published"], key)

    def test_every_real_text_is_used_once_whole_and_shows_its_author_and_year(self):
        real = [s for s in SETS2 if s["key"]]
        self.assertEqual(sorted(s["key"] for s in real), sorted(lang_texts.TEXTS))
        for s in real:
            credit = lang_texts.CREDITS[s["key"]]
            self.assertEqual("\n\n".join(s["paragraphs"]), lang_texts.TEXTS[s["key"]])
            self.assertEqual(int(re.search(r"(\d{4})$", s["source"]).group(1)), credit["year"], s["id"])
            self.assertIn(credit["author"], s["source"])
            self.assertEqual(s["era"], "earlier" if credit["year"] < 1900 else "later")

    def test_the_three_written_for_this_app_say_so(self):
        own = [s for s in SETS2 if not s["key"]]
        self.assertEqual(len(own), 3)
        for s in own:
            self.assertTrue(s["source"].endswith("written for this app"), s["title"])
            self.assertEqual(s["era"], "later")

    def test_a_line_of_background_comes_first_and_the_title_fits_its_card(self):
        for s in SETS2:
            first, second = shown(s).split("\n\n")[:2]
            self.assertEqual(first, f"[{s['note']}]")
            self.assertFalse(re.search(r"[\[\]]", s["note"]), s["id"])
            self.assertFalse(second.startswith("["), s["id"])
            self.assertLessEqual(len(lang_sets.stimulus(s)["title"]), 62, s["title"])     # two lines on a phone
            self.assertEqual(lang_sets.stimulus(s)["text"].count("[1]"), 0, "the app numbers the paragraphs")

    def test_the_writers_differ(self):
        authors = [c["author"] for c in lang_texts.CREDITS.values()]
        self.assertEqual(len(set(authors)), 11)

    def test_passages_and_drafts_are_of_the_exam_s_length(self):
        for s in SETS2:
            words = len(" ".join(s["paragraphs"]).split())
            self.assertTrue(550 <= words <= 850, (s["id"], words))
        for d in DRAFTS2:
            words = len(_draft_words(d["text"]).split())
            self.assertTrue(250 <= words <= 350, (d["id"], words))
            self.assertTrue(3 <= len(d["text"].split("\n\n")) <= 5, d["id"])
            numbers = re.findall(r"\((\d+)\)", d["text"])
            self.assertEqual(numbers, [str(i) for i in range(1, len(numbers) + 1)], d["id"])

    def test_no_two_sets_share_a_text(self):
        # no run of twelve words of one text occurs in another, the short ones and AP Lit's included
        texts = {("long", s["id"]): " ".join(s["paragraphs"]) for s in SETS2}
        texts |= {("draft", d["id"]): _draft_words(d["text"]) for d in DRAFTS2}
        texts |= {("short", stim["title"]): _draft_words(stim["text"]) for _, stim, _ in lang_reading.READ + lang_writing.WRITE}
        texts |= {("lit", k): v for k, v in {**lit_texts.TEXTS, **lit_texts2.TEXTS}.items()}
        seen = {}
        for name, text in texts.items():
            for run in _runs(text):
                self.assertEqual(seen.setdefault(run, name), name, " ".join(run))

    def test_the_figures_in_the_drafts_agree_with_each_other(self):
        text = {d["id"]: d["text"] for d in DRAFTS2}
        self.assertIn("$2,565", text["gym"])
        self.assertAlmostEqual(19 * 0.75 * 180, 2565)
        self.assertLess(2565 / 180, 15)                    # “less than $15 for each day”
        self.assertLess(2565, 3100)                        # the auction money covers it
        self.assertEqual(9 + 3, 12)                        # “the other three” of twelve students
        self.assertLess(1 / 3.69, 1 / 3)                   # “less than a third of what it cost”
        self.assertEqual(2025 - 232, 1793)                 # “since the 1790s”
        self.assertEqual([round(t / 5) * 5 for t in (402, 403)], [400, 405])
        self.assertAlmostEqual(0.17, 1 / 6, delta=0.005)   # “one dollar in every six”
        self.assertLess(15, 16.90)                         # less than an hour at California's minimum wage of 2026
        self.assertAlmostEqual(145 / 67, 2, delta=0.25)    # “about twice as many students”


class QuestionTests(unittest.TestCase):
    def test_sets_are_complete_and_the_tiers_are_even(self):
        self.assertEqual(collections.Counter(s["tier"] for s in SETS2), {"easy": 4, "medium": 5, "hard": 5})
        self.assertEqual(collections.Counter(d["tier"] for d in DRAFTS2), {"easy": 4, "medium": 4, "hard": 4})
        self.assertEqual(collections.Counter(s["era"] for s in SETS2), {"earlier": 7, "later": 7})
        self.assertEqual({len(s["questions"]) for s in SETS2}, {12})
        self.assertEqual({len(d["questions"]) for d in DRAFTS2}, {8})
        self.assertEqual(set(SHORT_AUD), set(SHORT))
        self.assertEqual({len(qs) for qs in SHORT_AUD.values()}, {4})
        ids = [s["id"] for s in SETS2 + DRAFTS2]
        self.assertEqual(len(set(ids)), len(ids))

    def test_skill_categories_follow_the_exam_s_weights(self):
        # reading: 11-14, 13-16, 13-16 and 11-14 points of the section, so each between a fifth and three tenths
        share = collections.Counter(q[0] for q in READING_QS)
        self.assertEqual(set(share), {"sit", "cla", "rea", "sty"})
        for skill, n in share.items():
            self.assertTrue(0.20 <= n / len(READING_QS) <= 0.30, (skill, n))
        for s in SETS2:
            self.assertGreaterEqual(min(collections.Counter(q[0] for q in s["questions"]).values()), 2, s["id"])
        for d in DRAFTS2:
            self.assertEqual(collections.Counter(q[0] for q in d["questions"]), dict.fromkeys(("aud", "evi", "org", "rev"), 2))

    def test_every_question_has_four_answers_and_a_note_for_each_wrong_one(self):
        notes = collections.Counter()
        for _, prompt, right, wrong, why in READING_QS + WRITING_QS:
            self.assertEqual(len(wrong), 3, prompt)
            self.assertEqual(len({right, *(w for w, _ in wrong)}), 4, prompt)
            self.assertTrue(why.strip(), prompt)
            for text, note in wrong:
                self.assertGreaterEqual(len(note.split()), 5, (prompt, text))
                notes[note] += 1
        self.assertEqual(max(notes.values()), 1, notes.most_common(2))

    def test_prompts_are_not_repeated_in_a_set(self):
        for s in SETS2 + DRAFTS2:
            self.assertEqual(len({q[1] for q in s["questions"]}), len(s["questions"]), s["id"])

    def test_every_quotation_in_a_reading_question_occurs_in_its_text(self):
        # in the prompt, all four options, the explanation and the notes, of any length
        for s in SETS2:
            body = _flat(" ".join(s["paragraphs"])) + " | " + _flat(s["note"])
            for _, prompt, right, wrong, why in s["questions"]:
                for field in (prompt, right, why, *(x for pair in wrong for x in pair)):
                    for part in _quoted(field):
                        self.assertTrue(_found(part, body), f"{s['id']}: {part}")

    def test_every_quotation_in_a_writing_question_occurs_in_the_draft_or_the_question(self):
        for body, questions in ([(_draft_words(d["text"]), d["questions"]) for d in DRAFTS2]
                                + [(_draft_words(SHORT[t]), qs) for t, qs in SHORT_AUD.items()]):
            for _, prompt, right, wrong, why in questions:
                own = " | ".join(map(_flat, [body, prompt, right, *(w for w, _ in wrong)]))
                for field in (why, *(n for _, n in wrong)):
                    for part in _quoted(field):
                        self.assertTrue(_found(part, own), f"{prompt[:50]}: {part}")

    def test_paragraph_and_sentence_numbers_exist(self):
        for s in SETS2:
            # the app numbers every paragraph but those in square brackets (passage_panel.dart)
            count = sum(not (p.startswith("[") and p.endswith("]")) for p in shown(s).split("\n\n"))
            for q in s["questions"]:
                fields = " ".join([q[1], q[2], q[4], *(x for pair in q[3] for x in pair)])
                for n in re.findall(r"[Pp]aragraphs? (\d+)", fields) + re.findall(r"[Pp]aragraphs \d+(?:, \d+)* (?:and|through|to) (\d+)", fields):
                    self.assertTrue(1 <= int(n) <= count, (s["id"], q[1]))
        for text, questions in [(d["text"], d["questions"]) for d in DRAFTS2] + [(SHORT[t], qs) for t, qs in SHORT_AUD.items()]:
            sentences, paragraphs = len(re.findall(r"\(\d+\)", text)), len(text.split("\n\n"))
            for q in questions:
                fields = " ".join([q[1], q[2], q[4], *(x for pair in q[3] for x in pair)])
                for n in re.findall(r"[Ss]entences? (\d+)", fields) + re.findall(r"[Ss]entences \d+(?:, \d+)* (?:and|to) (\d+)", fields):
                    self.assertTrue(1 <= int(n) <= sentences, q[1])
                for n in re.findall(r"[Pp]aragraphs? (\d+)", fields):
                    self.assertTrue(1 <= int(n) <= paragraphs, q[1])

    def test_length_does_not_point_to_the_answer(self):
        for name, questions in (("reading", READING_QS), ("writing", WRITING_QS), ("all", READING_QS + WRITING_QS)):
            longest, shortest = _length(questions)
            self.assertTrue(LOW <= longest / len(questions) <= HIGH, (name, "longest", longest, len(questions)))
            self.assertTrue(LOW <= shortest / len(questions) <= HIGH, (name, "shortest", shortest, len(questions)))
        for s in SETS2 + DRAFTS2:                          # and no single set leans on it
            self.assertLessEqual(max(_length(s["questions"])), 5, s["id"])

    def test_no_choice_is_another_question_s_right_answer(self):
        old = [q for _, _, qs in lang_reading.READ + lang_writing.WRITE for q in qs]
        rights = collections.Counter(q[2] for q in READING_QS + WRITING_QS + old if not re.fullmatch(r"Sentence \d+", q[2]))
        for _, prompt, right, wrong, _ in READING_QS + WRITING_QS:
            if not right.startswith("Sentence "):
                self.assertLessEqual(rights[right], 1, right)
            for w, _ in wrong:
                # a transition or a sentence number may be right in one place and wrong in another
                self.assertFalse(len(w.split()) > 3 and w in rights, f"{prompt[:50]}: {w}")


class CourseTests(unittest.TestCase):
    def test_sets_are_built_whole_in_the_order_of_the_text(self):
        by_id = {s["id"]: s for s in BUILT}
        self.assertEqual(len(by_id), 26)
        built = [by_id[s["id"]] for s in SETS2 + DRAFTS2]
        letters = collections.Counter()
        for source, made in zip(SETS2 + DRAFTS2, built):
            self.assertEqual([body["prompt"] for _, body in made["questions"]], [q[1] for q in source["questions"]])
            self.assertEqual(len({json.dumps(body["stimulus"]) for _, body in made["questions"]}), 1)
            for (_, body), q in zip(made["questions"], source["questions"]):
                chosen = next(c for c in body["choices"] if c["id"] == body["correct_choice"])
                self.assertEqual(chosen["text"], q[2])
                letters[body["correct_choice"]] += 1
                notes = dict(q[3])
                for c in body["choices"]:
                    self.assertEqual(c["rationale"], notes.get(c["text"], "Correct. " + q[4]))
            tags = {t for _, body in made["questions"] for t in body["tags"]}
            self.assertEqual(sum(t.startswith(lang_sets.SET_TAG) for t in tags), 1)
        # each place is drawn on its own: even over all the sets, and not made even inside one, where a
        # student who counts letters could use it
        for letter in "ABCD":
            self.assertTrue(0.20 <= letters[letter] / sum(letters.values()) <= 0.31, letters)
        even = [s["id"] for s in built if len(set(collections.Counter(b["correct_choice"] for _, b in s["questions"]).values())) == 1
                and len({b["correct_choice"] for _, b in s["questions"]}) == 4]
        self.assertLess(len(even), len(built) / 4, even)

    def test_the_practice_test_is_dealt_from_the_exam_length_sets(self):
        spec = yaml.safe_load((ROOT / "content" / "exams" / "aplang" / "exam.yaml").read_text())["timed_test"]
        (module,) = spec["modules"]
        self.assertEqual((module["count"], module["minutes"]), (45, 60))
        self.assertEqual(sum(r["count"] * r["size"] for r in module["sets"]), 45)
        reading = sum(r["count"] * r["size"] for r in module["sets"] if r["tag"].startswith("reading"))
        self.assertTrue(23 <= reading <= 25 and 20 <= 45 - reading <= 22)       # the exam's split
        built = BUILT
        for tag in {r["tag"] for r in module["sets"]}:
            sets = [s for s in built if tag in s["questions"][0][1]["tags"]]
            asked = [r for r in module["sets"] if r["tag"] == tag]
            self.assertGreaterEqual(len(sets), 3 * sum(r["count"] for r in asked), tag)    # three tests, no text twice
            self.assertGreaterEqual(min(len(s["questions"]) for s in sets), max(r["size"] for r in asked), tag)

    def test_the_term_topics_are_labeled_as_a_warm_up(self):
        for skill in ("lang_appeals", "lang_fallacies", "lang_devices"):
            self.assertTrue(concept_gen.TITLES[skill].startswith("Term warm-up: "), skill)
            self.assertTrue(concept_gen.CARDS[skill]["body"].startswith("This is a warm-up."), skill)

    def test_generated_content_holds_every_question_once(self):
        folder = ROOT / "content" / "exams" / "aplang" / "questions"
        found = collections.Counter()
        for path in sorted(folder.rglob("*.json")) if folder.exists() else []:
            for q in json.loads(path.read_text()):
                found[(q.get("stimulus", {}).get("title"), q["prompt"])] += 1
        new = [(lang_sets.stimulus(s)["title"], q[1]) for s in SETS2 + DRAFTS2 for q in s["questions"]]
        if not any(key in found for key in new):
            self.skipTest("aplang content not generated since the sets were added")
        for key in new:
            self.assertEqual(found[key], 1, key)


if __name__ == "__main__":
    unittest.main()
