"""AP English Literature by the skills of its course description (v3.21).

Every reading question carries the code of the skill it asks for ("pm4.C"). These tests hold
the coverage list to those codes, the two questions topics_aplit adds to each of the first
forty-two texts to the rules of the other sets, and the course to the description's own
limit: the exam does not ask for the name of a form, a meter or a rhyme scheme.
"""
import collections
import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from content_gen import lit_gen, topics_aplit  # noqa: E402
from content_gen.lit_reading3 import KEYS  # noqa: E402
from tests.test_lit3 import _fields, _flat, _title  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SETS = list(lit_gen.SETS) + list(lit_gen.THIRD)
MORE = topics_aplit.MORE
SPOKEN_OF = {"than", "swiftness", "come down handsomely", "when … when … and when … then", "this is what you see in me"}


def questions():
    """(number of the set, tier, its text, question) for every reading question."""
    for n, (tier, _, stim, written) in enumerate(SETS, 1):
        for q in [*written, *MORE.get(n, ())]:
            yield n, tier, stim, q


class CoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        plan = json.loads((ROOT / "content" / "coverage" / "aplit.json").read_text(encoding="utf-8"))
        cls.topics, cls.codes = plan["topics"], plan["questions"]
        cls.asked, cls.carried = collections.defaultdict(list), collections.defaultdict(list)
        for n, _, _, q in questions():
            cls.asked[q[0][2:]].append(n)
            cls.carried[f"set:lit-{n}"].append(q[0][2:])

    def test_the_list_says_what_the_questions_carry(self):
        self.assertEqual({u: c.split() for u, c in self.codes.items()}, self.carried)
        self.assertEqual(len(self.topics), 31)
        for t in self.topics:
            here = self.asked.pop(t["code"], [])
            if t.get("not_tested"):
                self.assertEqual((here, t["units"]), ([], []), t["code"])
                continue
            self.assertEqual(t["units"], [f"set:lit-{n}" for n in dict.fromkeys(here)], t["code"])
            self.assertGreaterEqual(len(here), 8, t["code"])
        self.assertEqual(dict(self.asked), {})          # no code that the description does not have

    def test_interpretation_and_evidence_have_their_share(self):
        # category 7 is 10 to 13% of the section; a set of eleven is drawn from twelve or fourteen
        per_set = collections.Counter(n for n, _, _, q in questions() if q[0][2] == "7")
        self.assertEqual(set(per_set), set(range(1, len(SETS) + 1)))
        self.assertLessEqual(max(per_set.values()), 3)
        self.assertTrue(0.09 <= sum(per_set.values()) / len(list(questions())) <= 0.13)

    def test_no_question_asks_for_the_name_of_a_form(self):
        stem = re.compile(r"form (of the poem )?is best described|identif(y|ies) (the poem|it) as|marks? the poem as|rhymes in the pattern", re.I)
        name = re.compile(r"\b(sonnet|blank verse|free verse|ballad|octave|sestet|pentameter|abab|abba\w*)\b", re.I)
        for _, _, stim, q in questions():
            self.assertNotRegex(q[1], stem, stim["title"])
            self.assertNotRegex(q[2], name, stim["title"])


class NoteTests(unittest.TestCase):
    def test_every_wrong_option_of_every_text_has_a_note_of_its_own(self):
        notes = collections.Counter(note for *_, q in questions() for _, note in q[3])
        self.assertEqual([n for n, times in notes.items() if times > 1], [])
        self.assertGreaterEqual(min(len(n.split()) for n in notes), 4)

    def test_every_quotation_in_a_note_occurs_in_the_text(self):
        for _, _, stim, q in questions():
            body = _flat(_title(stim) + " " + stim["text"])
            for field in _fields(q):
                for quoted in re.findall(r"“([^”]*)”", field):
                    part = _flat(quoted).rstrip(",.;:!?—")
                    self.assertTrue(part in body or part in SPOKEN_OF, f"{stim['title']}: {quoted}")


class MoreTests(unittest.TestCase):
    def test_each_of_the_first_texts_gets_two(self):
        self.assertEqual(sorted(MORE), list(range(1, 43)))
        stems, rights = collections.Counter(), collections.Counter(q[2] for *_, q in questions())
        for n, qs in MORE.items():
            tier, kind, stim, written = SETS[n - 1]
            self.assertEqual([q[0][2] == "7" for q in qs], [False, True], n)
            stems.update(q[1] for q in qs)
            self.assertFalse({q[1] for q in qs} & {q[1] for q in written}, n)
            for code, prompt, right, wrong, why in qs:
                self.assertIn(code[:2], KEYS[kind], prompt)
                self.assertEqual(len({right, *(w for w, _ in wrong)}), 4, prompt)
                self.assertEqual(sum(note.startswith("Partly ") for _, note in wrong), tier == "hard", prompt)
                self.assertTrue(why.strip(), prompt)
                self.assertEqual(rights[right], 1, right)
                self.assertFalse([w for w, _ in wrong if w in rights], prompt)

    def test_length_does_not_point_to_the_answer(self):
        rows = [(len(q[2]), [len(w) for w, _ in q[3]]) for qs in MORE.values() for q in qs]
        for share in (sum(r > max(w) for r, w in rows), sum(r < min(w) for r, w in rows)):
            self.assertTrue(0.15 <= share / len(rows) <= 0.33, share)

    def test_they_are_dealt_with_their_text(self):
        built = {s["id"]: s for s in lit_gen.authored_sets(1)}
        letters = collections.Counter()
        for n, qs in MORE.items():
            tier, kind, stim, _ = SETS[n - 1]
            made = built[f"text-{n}-more"]
            self.assertEqual((made["difficulty"], len(made["questions"])), (tier, len(qs)))
            for (skill, body), q in zip(made["questions"], qs):
                self.assertEqual((skill, body["prompt"], body["stimulus"]), (lit_gen.READING[q[0][:2]], q[1], stim))
                self.assertEqual([t for t in body["tags"] if t.startswith(lit_gen.SET_TAG)], [f"{lit_gen.SET_TAG}lit-{n}"])
                self.assertIn(f"skill:{q[0][2:]}", body["tags"])
                self.assertIn("poetry" if kind == "poem" else "prose", body["tags"])
                shown = {c["text"]: c["rationale"] for c in body["choices"]}
                self.assertEqual({w: shown[w] for w, _ in q[3]}, dict(q[3]))
                self.assertEqual(next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"]), q[2])
                letters[body["correct_choice"]] += 1
        self.assertTrue(all(0.14 <= letters[x] / sum(letters.values()) <= 0.36 for x in "ABCD"), letters)


if __name__ == "__main__":
    unittest.main()
