"""AP English Literature, third list of texts (lit_texts3, lit_original, lit_reading3, lit_reading4).

Guards what docs/question-rules.md asks of the sets added in December 2026: public-domain
texts with their first publication recorded, texts of our own that say so, quotations and
line numbers that are right, a note for every wrong option, a partly true misreading in
every hard question, questions on interpretation and evidence in every set, right answers
that length does not give away, and sets that leave the earlier questions alone.
"""
import collections
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from content_gen import (lit_gen, lit_original, lit_reading, lit_reading2, lit_reading3,  # noqa: E402
                         lit_texts, lit_texts2, lit_texts3)

SETS = lit_gen.THIRD
EARLIER = list(lit_reading.SETS) + list(lit_reading2.SETS)
SEED = 20261228
# words set in quotation marks that are being talked about, not quoted from the passage
SPOKEN_OF = {"than", "swiftness"}


def _flat(s):
    """Lower case, one space between words, no quotation marks (a quotation inside a quotation
    changes its marks) and no line-break slashes."""
    return re.sub("[“”‘’]", "", " ".join(s.replace(" / ", " ").split()).lower())


def _title(stim):
    return stim["title"].split(" · ", 1)[0]


def _author(stim):
    return re.match(r"[^,(]+", stim["title"].split(" · ", 1)[1]).group(0).strip()


def _fields(question):
    _, prompt, right, wrong, why = question
    return [prompt, right, why, *(part for pair in wrong for part in pair)]


def _lines(stim):
    return [line.strip() for line in stim["text"].split("\n") if line.strip()]


class TextTests(unittest.TestCase):
    def test_every_public_domain_text_has_its_publication_and_source_recorded(self):
        self.assertEqual(set(lit_texts3.CREDITS), set(lit_texts3.TEXTS))
        self.assertGreaterEqual(len(lit_texts3.TEXTS), 11)
        for key, credit in lit_texts3.CREDITS.items():
            for field in ("author", "title", "published", "checked", "source"):
                self.assertTrue(str(credit[field]).strip(), (key, field))
            self.assertTrue(credit["checked"].startswith("https://"), key)
            # a file at one commit of a public-domain repository, so it can be fetched again as it was
            self.assertRegex(credit["source"], r"^https://raw\.githubusercontent\.com/(GITenberg|standardebooks)/[^/]+/[0-9a-f]{40}/", key)
            self.assertLessEqual(credit["year"], lit_texts3.PUBLIC_DOMAIN_THROUGH, key)
        self.assertEqual(lit_texts3.PUBLIC_DOMAIN_THROUGH, 1930)

    def test_a_text_written_for_the_app_says_so(self):
        self.assertEqual(set(lit_original.CREDITS), set(lit_original.TEXTS))
        shown = [stim for key, (_, _, stim, _) in zip(lit_reading3.USED, SETS) if key in lit_original.TEXTS]
        self.assertEqual(len(shown), len(lit_original.TEXTS))
        for stim in shown:
            self.assertTrue(stim["title"].endswith(f" · Written for this app, {lit_original.WRITTEN}"), stim["title"])
        for key, credit in lit_original.CREDITS.items():
            text = lit_original.TEXTS[key]
            if credit["kind"] == "prose":
                self.assertTrue(250 <= len(text.split()) <= 550, key)
            else:
                lines = [x for x in text.split("\n") if x.strip()]
                self.assertTrue(15 <= len(lines) <= 35, key)

    def test_each_text_is_shown_whole_with_its_year(self):
        self.assertEqual(len(lit_reading3.USED), len(SETS))
        self.assertEqual(set(lit_reading3.USED), set(lit_texts3.TEXTS) | set(lit_original.TEXTS))
        for key, (_, _, stim, _) in zip(lit_reading3.USED, SETS):
            if key in lit_texts3.TEXTS:
                self.assertEqual(stim["text"], lit_texts3.TEXTS[key], key)
                self.assertTrue(stim["title"].endswith(f", {lit_texts3.CREDITS[key]['year']}"), key)
                self.assertIn(lit_texts3.CREDITS[key]["author"].split(",")[0], stim["title"], key)
            else:
                self.assertEqual(stim["text"], lit_original.TEXTS[key], key)

    def test_the_texts_are_new_and_no_author_comes_more_than_twice(self):
        every = EARLIER + list(SETS)
        self.assertEqual(len({stim["text"] for _, _, stim, _ in every}), len(every))
        self.assertFalse(set(lit_texts3.TEXTS) & (set(lit_texts.TEXTS) | set(lit_texts2.TEXTS)))
        authors = collections.Counter(_author(s) for _, _, s, _ in every if "Written for this app" not in s["title"])
        self.assertLessEqual(max(authors.values()), 2, authors.most_common(3))

    def test_the_gap_between_1633_and_1813_is_filled(self):
        years = [c["year"] for c in lit_texts3.CREDITS.values()]
        self.assertTrue(any(1633 < y < 1700 for y in years))
        self.assertTrue(any(1700 <= y < 1813 for y in years))
        self.assertGreaterEqual(sum(y >= 1900 for y in years), 10)

    def test_lengths(self):
        for _, kind, stim, _ in SETS:
            words = len(stim["text"].split())
            low, high = (80, 460) if kind == "poem" else (450, 810)
            self.assertTrue(low <= words <= high, (stim["title"], words))

    def test_extraction_left_no_marks_behind(self):
        for key, text in lit_texts3.TEXTS.items():
            self.assertNotRegex(text, r"_|\"|'|--|\[\d", key)
            self.assertEqual(text.count("“"), text.count("”"), key)

    def test_the_sums_in_by_the_line_come_out(self):
        text = lit_original.TEXTS["line"]
        self.assertIn("forty-three characters, counting the spaces", text)
        self.assertIn("“Father of Ruth, Dolores and Martin” left nine of them empty", text)
        self.assertEqual(43 - len("Father of Ruth, Dolores and Martin"), 9)
        self.assertEqual({len("beloved"), len("devoted")}, {7})
        for piece in ("four years that began in 1986", "thirty-eight years to the railroad", "He had given it thirty-four"):
            self.assertIn(piece, text)
        self.assertEqual(38 - 34, 4)


class QuestionTests(unittest.TestCase):
    def test_sets_are_complete(self):
        self.assertGreaterEqual(len(SETS), 16)
        self.assertEqual({tier for tier, _, _, _ in SETS}, {"easy", "medium", "hard"})
        for _, kind, stim, questions in SETS:
            self.assertEqual(len(questions), 12, stim["title"])
            self.assertEqual(collections.Counter(q[0][:2] for q in questions),
                             {k: 4 for k in lit_reading3.KEYS[kind]}, stim["title"])
            self.assertEqual(len({q[1] for q in questions}), 12, stim["title"])
            for code, prompt, right, wrong, why in questions:
                self.assertRegex(code, r"^[a-z]{2}[1-7]\.[A-F]$")
                self.assertEqual(len(wrong), 3, prompt)
                self.assertEqual(len({right, *(w for w, _ in wrong)}), 4, prompt)
                self.assertTrue(why.strip(), prompt)

    def test_every_wrong_option_has_a_note_of_its_own(self):
        notes = collections.Counter(note for _, _, _, qs in SETS for q in qs for _, note in q[3])
        self.assertEqual(sum(notes.values()), 36 * len(SETS))
        self.assertEqual([n for n, times in notes.items() if times > 1], [])
        self.assertGreaterEqual(min(len(n.split()) for n in notes), 4)

    def test_each_set_asks_for_an_interpretation_or_its_evidence(self):
        kinds = collections.Counter()
        for _, _, stim, qs in SETS:
            here = [q for q in qs if q[0][2] == "7"]
            self.assertTrue(1 <= len(here) <= 3, stim["title"])
            for q in here:
                evidence = re.search(r"best supports? the claim", q[1])
                self.assertTrue(evidence or re.search(r"best (interprets|describes|interpreted)", q[1]), q[1])
                kinds["evidence" if evidence else "whole"] += 1
        self.assertGreaterEqual(min(kinds.values()), 10, kinds)
        # the course description gives this category 10 to 13% of the section
        self.assertTrue(0.09 <= sum(kinds.values()) / (12 * len(SETS)) <= 0.14)

    def test_every_hard_question_has_a_partly_true_misreading(self):
        for tier, _, stim, qs in SETS:
            for q in qs:
                partly = [note for _, note in q[3] if note.startswith("Partly ")]
                self.assertEqual(bool(partly), tier == "hard", f"{stim['title']}: {q[1]}")

    def test_every_quotation_occurs_in_its_text(self):
        # in the prompt, all four choices, every note and the explanation, whatever its length
        for _, _, stim, questions in SETS:
            body = _flat(_title(stim) + " " + stim["text"])
            for q in questions:
                for field in _fields(q):
                    for quoted in re.findall(r"“([^”]*)”", field):
                        part = _flat(quoted).rstrip(",.;:!?")
                        self.assertTrue(part in body or part in SPOKEN_OF, f"{stim['title']}: {quoted}")

    def test_line_numbers_point_to_the_words_they_come_with(self):
        before = re.compile(r"“([^”]*)”[^“”(]{0,12}\(lines? (\d+)(?: (?:to|and) (\d+))?\)")
        after = re.compile(r"[Ii]n line (\d+), (?:the phrase )?“([^”]*)”")
        seen = 0
        for _, kind, stim, questions in SETS:
            lines = _lines(stim)
            for q in questions:
                for field in _fields(q):
                    named = [int(n) for group in re.findall(r"[Ll]ines? (\d+)(?:(?: to |, | and )(\d+))?(?: and (\d+))?", field) for n in group if n]
                    self.assertFalse(named and kind == "prose", field)
                    self.assertTrue(all(1 <= n <= len(lines) for n in named), field)
                    found = [(t, int(a), int(b or a)) for t, a, b in before.findall(field)]
                    found += [(t, int(a), int(a)) for a, t in after.findall(field)]
                    for quoted, a, b in found:
                        seen += 1
                        self.assertIn(_flat(quoted).rstrip(",.;:!?"), _flat(" ".join(lines[a - 1:b])), field)
        self.assertGreaterEqual(seen, 30)

    def test_length_does_not_point_to_the_answer(self):
        rows = [(len(q[2]), [len(w) for w, _ in q[3]]) for _, _, _, qs in SETS for q in qs]
        longest = sum(r > max(w) for r, w in rows) / len(rows)
        shortest = sum(r < min(w) for r, w in rows) / len(rows)
        self.assertTrue(0.18 <= longest <= 0.33, longest)
        self.assertTrue(0.18 <= shortest <= 0.33, shortest)
        for _, _, stim, qs in SETS:       # and no single set leans on it
            self.assertLessEqual(sum(len(q[2]) > max(len(w) for w, _ in q[3]) for q in qs), 4, stim["title"])
            self.assertLessEqual(sum(len(q[2]) < min(len(w) for w, _ in q[3]) for q in qs), 4, stim["title"])

    def test_no_choice_is_another_question_s_right_answer(self):
        rights = collections.Counter(q[2] for _, _, _, qs in EARLIER + list(SETS) for q in qs)
        for _, _, stim, qs in SETS:
            for _, _, right, wrong, _ in qs:
                self.assertEqual(rights[right], 1, right)
                for w, _ in wrong:
                    self.assertFalse(w in rights, f"{stim['title']}: {w}")


class CourseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.every = lit_gen.authored_sets(SEED)
        cls.built = cls.every[:len(SETS)]         # what follows is topics_aplit: see test_lit_skills

    def test_the_sets_follow_the_first_forty_two(self):
        self.assertEqual(len(lit_gen.SETS), 42)
        self.assertEqual([s["id"] for s in self.built], [f"text-{n}" for n in range(43, 43 + len(SETS))])
        for n, (aset, (tier, kind, stim, _)) in enumerate(zip(self.built, SETS), 43):
            self.assertEqual(aset["difficulty"], tier)
            for skill, body in aset["questions"]:
                self.assertIn(skill, lit_gen.TITLES)
                self.assertEqual(body["stimulus"], stim)
                self.assertEqual([t for t in body["tags"] if t.startswith(lit_gen.SET_TAG)], [f"{lit_gen.SET_TAG}lit-{n}"])
                self.assertIn("poetry" if kind == "poem" else "prose", body["tags"])

    def test_the_built_question_keeps_its_key_and_its_notes(self):
        for aset, (_, _, _, questions) in zip(self.built, SETS):
            for (_, body), (_, prompt, right, wrong, _) in zip(aset["questions"], questions):
                self.assertEqual(body["prompt"], prompt)
                shown = {c["text"]: c["rationale"] for c in body["choices"]}
                self.assertEqual(set(shown), {right, *(w for w, _ in wrong)})
                key = next(c for c in body["choices"] if c["id"] == body["correct_choice"])
                self.assertEqual(key["text"], right)
                for w, note in wrong:
                    self.assertEqual(shown[w], note)

    def test_letters_are_spread_and_the_build_repeats(self):
        letters = collections.Counter(b["correct_choice"] for s in self.built for _, b in s["questions"])
        total = sum(letters.values())
        self.assertEqual(len(letters), 4)
        for letter, n in letters.items():
            self.assertTrue(0.17 <= n / total <= 0.33, letters)
        self.assertEqual(self.every, lit_gen.authored_sets(SEED))

    def test_the_course_describes_its_texts_as_they_are(self):
        import yaml
        root = Path(__file__).resolve().parents[2]
        intro = yaml.safe_load((root / "content" / "exams" / "aplit" / "exam.yaml").read_text())["timed_test"]["intro"]
        every = list(lit_gen.SETS) + list(SETS)
        poems = sum(kind == "poem" for _, kind, _, _ in every)
        ours = len(lit_original.TEXTS)
        self.assertIn(f"{len(every)} texts, {poems} poems and {len(every) - poems} passages", " ".join(intro.split()))
        self.assertIn(f"{len(every) - ours} were first published in 1930 or earlier", " ".join(intro.split()))
        self.assertIn("were written for this app", " ".join(intro.split()))


if __name__ == "__main__":
    unittest.main()
