"""Source sets for the AP histories (history_sets.py and its three modules): shape, quotations,
length of the right answer, and places of the right letter. An exam whose module has not been
written is skipped.

Run from the repo root:  python3 -m unittest tools.tests.test_history_sets

A phrase in single or double quotation marks in a question must be in the set's source word for
word. For the few quotations that come from elsewhere, a module may list them in a set named
``OUTSIDE_QUOTES``.
"""
from __future__ import annotations

import collections
import re
import unittest

import yaml

from tools.tests import helpers
from content_gen import history_sets as H, registry, source_images

LETTERS = "ABCD"
SUBSKILLS = {"source_analysis", "causation"}
SOURCE_TYPES = {"passage", "table", "figure", "image", "set"}
QUOTED = re.compile(r"(?<![A-Za-z0-9])'(.+?)'(?![A-Za-z0-9])|\"(.+?)\"")


def plain(s):
    s = s.translate(str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'"}))
    return re.sub(r"\s+", " ", s).strip()


def parts(source):
    return source["parts"] if source["type"] == "set" else [source]


def words_of(source):
    """All the text a student can see in a source, the description of a figure or a picture included."""
    out = [source.get("title", "")]
    for p in parts(source):
        out += [p.get("title", ""), p.get("text", "")]
        if p["type"] == "table":
            t = p["table"]
            out += [t["caption"], *t["headers"], *(c for row in t["rows"] for c in row)]
        if p["type"] == "figure":
            out += [p["figure"].get("caption", ""), p["figure"]["alt"]]
        if p["type"] == "image":
            out += [p["image"]["alt"], p["image"]["credit"]]
    return plain(" ".join(out)).lower()


def quotations(s):
    for m in QUOTED.finditer(plain(s)):
        yield (m.group(1) or m.group(2)).rstrip(".,;:?!")


class HistorySetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exams = {e: sets for e in H.MODULES if (sets := H.load(e))}

    def each_set(self):
        for exam, sets in self.exams.items():
            for s in sets:
                yield exam, s

    def test_shape(self):
        for exam, sets in self.exams.items():
            ids = [s["id"] for s in sets]
            self.assertEqual(len(ids), len(set(ids)), f"{exam}: a set id is used twice")
            tiers = collections.Counter(s["difficulty"] for s in sets)
            self.assertEqual(set(tiers), set(registry.DIFFICULTIES), exam)
        for exam, s in self.each_set():
            where = f"{exam} {s['id']}"
            self.assertRegex(s["id"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
            self.assertIn(s["source"]["type"], SOURCE_TYPES, where)
            self.assertEqual(len(s["questions"]), 3, where)
            for p in parts(s["source"]):
                if p["type"] == "passage":
                    body, _, credit = p["text"].rpartition("\n\n")
                    self.assertTrue(body and credit, f"{where}: a text needs a credit line")
                    self.assertGreaterEqual(len(body.split()), 30, where)
                elif p["type"] == "table":
                    for row in p["table"]["rows"]:
                        self.assertEqual(len(row), len(p["table"]["headers"]), where)
                elif p["type"] == "image":
                    self.assertEqual(source_images.stimulus_problems(p), [], where)

    def test_questions(self):
        for exam, sets in self.exams.items():
            spec = yaml.safe_load((helpers.ROOT / "content" / "exams" / exam / "skills.yaml").read_text())
            skills = {k["id"]: set(k["subskills"]) for d in spec["domains"] for sec in d["sections"] for k in sec["skills"]}
            seen = set()
            for s in sets:
                self.assertGreater(len({q[1] for q in s["questions"]} | {q[2] for q in s["questions"]}), 3, s["id"])
                for skill, sub, prompt, right, wrong, why in s["questions"]:
                    where = f"{exam} {s['id']}: {prompt}"
                    self.assertIn(skill, skills, where)
                    self.assertIn(sub, SUBSKILLS & skills[skill], where)
                    self.assertEqual(len(wrong), 3, where)
                    options = [right] + [w for w, _ in wrong]
                    self.assertEqual(len({plain(o).lower() for o in options}), 4, where)
                    notes = [n for _, n in wrong]
                    self.assertEqual(len(set(notes)), 3, where)
                    for n in notes + [why]:
                        self.assertGreaterEqual(len(n.split()), 5, where)
                        self.assertFalse(n.startswith("Correct"), where)
                    self.assertNotRegex(prompt.lower(), r"\bin (what|which) year\b", where)
                    self.assertNotIn((s["id"], prompt), seen, where)
                    seen.add((s["id"], prompt))

    def test_quotations_are_in_the_source(self):
        for exam, sets in self.exams.items():
            outside = {plain(q).lower() for q in getattr(__import__(f"content_gen.{H.MODULES[exam]}", fromlist=["SETS"]), "OUTSIDE_QUOTES", ())}
            for s in sets:
                shown = words_of(s["source"])
                for _, _, prompt, right, wrong, why in s["questions"]:
                    for part in [prompt, right, why, *(x for pair in wrong for x in pair)]:
                        for q in quotations(part):
                            with self.subTest(exam=exam, set=s["id"], quoted=q):
                                self.assertTrue(q.lower() in shown or q.lower() in outside, f"not in the source: {q!r}")

    def test_right_answer_is_not_told_by_its_length(self):
        for exam, sets in self.exams.items():
            longest = shortest = n = 0
            for s in sets:
                for q in s["questions"]:
                    sizes = [len(q[3])] + [len(w) for w, _ in q[4]]
                    n += 1
                    longest += (sizes[0] == max(sizes)) / sizes.count(max(sizes))
                    shortest += (sizes[0] == min(sizes)) / sizes.count(min(sizes))
            for name, share in (("longest", longest / n), ("shortest", shortest / n)):
                self.assertTrue(0.15 <= share <= 0.33, f"{exam}: the right answer is the {name} in {share:.2f} of the questions")

    def test_letters(self):
        """Built sets: each letter is right about a quarter of the time, and one answer rules nothing out for the next."""
        for exam in self.exams:
            count, repeats = collections.Counter(), 0
            for built, s in zip(H.build_sets(exam), self.exams[exam]):
                keys = []
                for (_, body), q in zip(built["questions"], s["questions"]):
                    keys.append(body["correct_choice"])
                    self.assertEqual([c["id"] for c in body["choices"]], list(LETTERS))
                    by_id = {c["id"]: c for c in body["choices"]}
                    self.assertEqual(by_id[body["correct_choice"]]["text"], q[3])
                    self.assertTrue(by_id[body["correct_choice"]]["rationale"].startswith("Correct."))
                    self.assertIn(f"passage-set:{exam}-{s['id']}", body["tags"])
                count.update(keys)
                repeats += len(set(keys)) < len(keys)
            self.assertGreater(repeats, 0, f"{exam}: a letter is never right twice in a set, which gives answers away")
            total = sum(count.values())
            for letter in LETTERS:
                self.assertTrue(0.12 <= count[letter] / total <= 0.38, f"{exam}: {letter} is right {count[letter]} times of {total}")


if __name__ == "__main__":
    unittest.main()
