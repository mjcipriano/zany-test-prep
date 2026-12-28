"""AP English Literature, second list of texts (lit_texts2, lit_reading2).

Guards the rules in docs/question-rules.md for the sets added after the first
eighteen: texts in the United States public domain with their first publication
recorded, complete sets, quotations that occur in the text, right answers that
length does not give away, and a course that uses both lists.
"""
import collections
import hashlib
import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from content_gen import lit_gen, lit_reading, lit_reading2, lit_texts, lit_texts2  # noqa: E402

SETS = lit_reading2.SETS
ROOT = Path(__file__).resolve().parents[2]
PER_TIER_AND_KIND = 4
# sha256 over the first eighteen texts (sorted key, NUL, text, NUL): they are not to change by a character
FIRST_EIGHTEEN = "e3d10cd0ae409ae30fa21d0b8681fba435ba0c9a7ba695f16c18639ad4387b9f"


def _flat(s):
    return " ".join(s.replace(" / ", " ").split()).lower()


def _options(wrong):
    """The wrong options of a question without their notes."""
    return [w for w, _ in wrong]


def _author(stim):
    return re.match(r"[^,(]+", stim["title"].split(" · ", 1)[1]).group(0).strip()


class TextTests(unittest.TestCase):
    def test_the_first_eighteen_texts_are_unchanged(self):
        h = hashlib.sha256()
        for key in sorted(lit_texts.TEXTS):
            h.update(key.encode() + b"\0" + lit_texts.TEXTS[key].encode("utf-8") + b"\0")
        self.assertEqual(len(lit_texts.TEXTS), 18)
        self.assertEqual(h.hexdigest(), FIRST_EIGHTEEN)

    def test_every_text_has_its_publication_and_source_recorded(self):
        self.assertEqual(set(lit_texts2.CREDITS), set(lit_texts2.TEXTS))
        for key, credit in lit_texts2.CREDITS.items():
            for field in ("author", "title", "published", "checked", "source"):
                self.assertTrue(str(credit[field]).strip(), (key, field))
            self.assertTrue(credit["checked"].startswith("https://"), key)
            source = credit["source"].lower()        # a GitHub-hosted public-domain repository
            self.assertTrue("githubusercontent.com" in source or "gitenberg" in source, key)
            # United States, 2026: published in 1930 or earlier (95 years, to the end of the year)
            self.assertLessEqual(credit["year"], lit_texts2.PUBLIC_DOMAIN_THROUGH, key)
        self.assertEqual(lit_texts2.PUBLIC_DOMAIN_THROUGH, 1930)

    def test_each_set_shows_its_text_whole_and_its_year(self):
        self.assertEqual(len(set(lit_reading2.USED)), len(lit_reading2.USED))
        self.assertEqual(len(lit_reading2.USED), len(SETS))
        for key, (_, _, stim, _) in zip(lit_reading2.USED, SETS):
            self.assertEqual(stim["text"], lit_texts2.TEXTS[key], key)
            year = int(re.search(r"(\d{4})$", stim["title"]).group(1))
            self.assertEqual(year, lit_texts2.CREDITS[key]["year"], key)
            self.assertIn(lit_texts2.CREDITS[key]["author"].split(",")[0].split(" (")[0], stim["title"], key)

    def test_no_text_is_used_twice_and_no_author_more_than_twice(self):
        both = list(lit_reading.SETS) + list(SETS)
        self.assertEqual(len({stim["text"] for _, _, stim, _ in both}), len(both))
        authors = collections.Counter(_author(stim) for _, _, stim, _ in both)
        self.assertLessEqual(max(authors.values()), 2, authors.most_common(3))

    def test_poems_are_short_and_passages_are_a_scene_long(self):
        for _, kind, stim, _ in SETS:
            words = len(stim["text"].split())
            if kind == "poem":
                self.assertLessEqual(words, 460, stim["title"])
            else:
                self.assertTrue(430 <= words <= 800, (stim["title"], words))


class SetTests(unittest.TestCase):
    def test_four_poems_and_four_passages_in_each_tier(self):
        count = collections.Counter((tier, kind) for tier, kind, _, _ in SETS)
        self.assertEqual(len(count), 6)
        self.assertEqual(set(count.values()), {PER_TIER_AND_KIND})

    def test_sets_are_complete(self):
        for tier, kind, stim, questions in SETS:
            self.assertEqual(len(questions), 12, stim["title"])
            self.assertEqual(collections.Counter(q[0][:2] for q in questions), {k: 4 for k in lit_reading2.KEYS[kind]})
            self.assertEqual(len({q[1] for q in questions}), 12, stim["title"])
            for _, prompt, right, wrong, why in questions:
                self.assertEqual(len(wrong), 3, prompt)
                self.assertEqual(len({right, *_options(wrong)}), 4, prompt)
                self.assertTrue(why.strip(), prompt)

    def test_every_quotation_occurs_in_its_text(self):
        # stricter than the first list's test: every quoted string, of any length, in the prompt,
        # the explanation, all four choices and their notes; " / " marks a line break in a poem
        for _, _, stim, questions in SETS:
            body = _flat(stim["text"])
            for _, prompt, right, wrong, why in questions:
                for field in (prompt, right, why, *(part for pair in wrong for part in pair)):
                    for quoted in re.findall(r"“([^”]*)”", field):
                        part = _flat(quoted)
                        self.assertTrue(part in body or part.rstrip(",.;:!?") in body, f"{stim['title']}: {quoted}")

    def test_the_first_list_quotes_its_texts_exactly_in_its_explanations_too(self):
        # the explanations of the first eighteen sets were re-read against their texts; every quotation in one
        # is in its text, but for a paraphrase marked "in effect" and an idiom given in its dictionary form
        allowed = {"this is what you see in me.", "come down handsomely"}
        seen = 0
        for _, _, stim, questions in lit_reading.SETS:
            body = _flat(stim["text"])
            for _, prompt, right, wrong, why in questions:
                for quoted in re.findall(r"“([^”]*)”", why):
                    for piece in re.split(r"\s*(?:\.\.\.|…)\s*", quoted):
                        part = _flat(piece)
                        if part and part not in allowed:
                            seen += 1
                            self.assertTrue(part in body or part.rstrip(",.;:!?") in body, f"{stim['title']}: {quoted}")
        self.assertGreater(seen, 120)

    def test_an_explanation_names_nothing_that_its_passage_leaves_out(self):
        # found on the re-reading: the scene from Wilde stops before Lady Bracknell asks about politics
        (wilde,) = [qs for _, _, stim, qs in lit_reading.SETS if "Earnest" in stim["title"]]
        self.assertFalse(any("politics" in q[4] for q in wilde))

    def test_length_does_not_point_to_the_answer(self):
        questions = [q for _, _, _, qs in SETS for q in qs]
        longest = sum(len(q[2]) > max(map(len, _options(q[3]))) for q in questions) / len(questions)
        shortest = sum(len(q[2]) < min(map(len, _options(q[3]))) for q in questions) / len(questions)
        self.assertLess(longest, 0.30)
        self.assertLess(shortest, 0.30)
        for _, _, stim, qs in SETS:       # and no single set leans on it
            self.assertLessEqual(sum(len(q[2]) > max(map(len, _options(q[3]))) for q in qs), 4, stim["title"])
            self.assertLessEqual(sum(len(q[2]) < min(map(len, _options(q[3]))) for q in qs), 4, stim["title"])

    def test_no_choice_is_another_question_s_right_answer(self):
        rights = collections.Counter(q[2] for _, _, _, qs in list(lit_reading.SETS) + list(SETS) for q in qs)
        for _, _, stim, qs in SETS:
            for _, prompt, right, wrong, _ in qs:
                self.assertEqual(rights[right], 1, right)
                for w in _options(wrong):
                    self.assertFalse(w in rights, f"{stim['title']}: {w}")


class CourseTests(unittest.TestCase):
    def test_the_course_uses_both_lists_and_keeps_the_first_in_place(self):
        self.assertEqual(lit_gen.SETS[:18], list(lit_reading.SETS))
        self.assertEqual(lit_gen.SETS[18:], list(SETS))
        for skill, tiers in lit_gen.TIERS.items():
            # a lesson holds the first list's twelve questions (a lesson may have 25 at most);
            # the second list's sixteen per tier are the skill's practice bank
            self.assertEqual(tiers, (("easy", 12), ("medium", 12), ("hard", 12)), skill)
            self.assertEqual(lit_gen.BANK[skill], 4 * PER_TIER_AND_KIND, skill)
            for tier, n in tiers:
                self.assertEqual(len(lit_gen._READ[skill][tier]), n + lit_gen.BANK[skill], (skill, tier))

    def test_generated_content_holds_every_question_once(self):
        # the bank is filled by seeded random draws that skip what a lesson used: check none was missed
        folder = ROOT / "content" / "exams" / "aplit" / "questions"
        if not folder.exists():
            self.skipTest("aplit content not generated")
        lessons, bank = collections.Counter(), collections.Counter()
        for path in sorted(folder.rglob("*.json")):
            if "-text-" in path.name:           # the third list's files, one for each text (test_lit3)
                continue
            data = json.loads(path.read_text())
            for q in data if isinstance(data, list) else data["questions"]:
                if q.get("question_type") == "passage_reading":
                    (bank if path.name.endswith("-bank.json") else lessons)[(q["stimulus"]["title"], q["prompt"])] += 1
        first = sorted((stim["title"], q[1]) for _, _, stim, qs in lit_reading.SETS for q in qs)
        second = sorted((stim["title"], q[1]) for _, _, stim, qs in SETS for q in qs)
        self.assertEqual(sorted(lessons), first)
        self.assertEqual(sorted(bank), second)
        self.assertEqual(set(lessons.values()) | set(bank.values()), {1})

    def test_question_families_of_the_first_list_keep_their_names(self):
        names = {fn.__name__ for tiers in lit_gen._READ.values() for fns in tiers.values() for fn in fns}
        self.assertEqual(len(names), 12 * len(lit_gen.SETS))
        for n, (_, kind, _, questions) in enumerate(lit_reading.SETS, 1):
            for k, q in enumerate(questions, 1):
                self.assertIn(f"lt_{kind[:2]}{n}_{q[0][:2]}{k}", names)


if __name__ == "__main__":
    unittest.main()
