"""The second batch of European source sets (history_sets_euro2.py): every line of a primary text is in the
stretch of the source that was saved when it was cut, the sets are spread over the nine units, each picture has
its file and ledger entry, and the right answer is not told by its length.

Run from the repo root:  python3 -m unittest tools.tests.test_history_sets_eu2
"""
from __future__ import annotations

import collections
import json
import re
import unittest

from tools.tests import helpers
from content_gen import history_sets as H, history_sets_euro as OLD, history_sets_euro2 as M, source_images, topics_apeuro

SOURCES = json.loads((helpers.ROOT / "tools" / "tests" / "data" / "eu2_sources.json").read_text(encoding="utf-8"))
UNITS = {"eu_renaissance": 1, "eu_reformation": 2, "eu_absolutism": 3, "eu_enlightenment": 4, "eu_revolution": 5, "eu_industry": 6,
         "eu_nationalism": 7, "eu_wwi": 8, "eu_wwii": 8, "eu_coldwar": 9}


def parts(source):
    return source["parts"] if source["type"] == "set" else [source]


def plain(s):
    s = s.translate(str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'"})).replace("--", "—").replace("_", "")
    s = re.sub(r"\[(?:Sidenote: .*?|\d+)\]", "", s)                    # footnote numbers in the source
    return re.sub(r"\s*—\s*", "—", re.sub(r"\s+", " ", s)).strip()


def stretches(body):
    """The parts of a passage between cuts and our own words in square brackets. "[T]he" keeps its letter, in either case."""
    body = re.sub(r"\[(\w)\](?=\w)", r"\1", plain(body))
    for piece in re.split(r"\.\.\.|\[[^\]]*\]|\n", body):
        piece = piece.strip(" .,;:()")
        if len(piece.split()) > 2:
            yield piece


class SecondEuroSetsTests(unittest.TestCase):
    def test_every_line_is_in_the_saved_source(self):
        checked = 0
        for s in M.SETS:
            for p in parts(s["source"]):
                if p["type"] != "passage" or M.OURS in p["text"]:
                    continue
                body = p["text"].rpartition("\n\n")[0]
                saved = plain(" ".join(e["text"] for e in SOURCES[s["id"]])).lower()
                for piece in stretches(body):
                    with self.subTest(set=s["id"], piece=piece[:60]):
                        self.assertIn(piece.lower(), saved)
                        checked += 1
        self.assertGreater(checked, 10)

    def test_length_of_texts(self):
        for s in M.SETS:
            for p in parts(s["source"]):
                if p["type"] == "passage":
                    n = len(p["text"].rpartition("\n\n")[0].split())
                    self.assertTrue(40 <= n <= 170, f"{s['id']}: {n} words")

    def test_new_and_at_the_end(self):
        ids = [s["id"] for s in H.load("apeuro")]
        self.assertEqual(ids, [s["id"] for s in OLD.SETS] + [s["id"] for s in M.SETS])
        old = {p["title"] for s in OLD.SETS for p in parts(s["source"]) if p.get("title") and not re.match(r"Source \d", p.get("title", ""))}
        self.assertFalse(old & {p.get("title") for s in M.SETS for p in parts(s["source"])})

    def test_pictures_have_a_file_and_an_entry(self):
        ledger = {e["id"]: e for e in source_images.load_ledger("apeuro", helpers.ROOT)}
        shown = [p["image"] for s in M.SETS for p in parts(s["source"]) if p["type"] == "image"]
        for im in shown:
            self.assertIn(im["id"], ledger)
            self.assertTrue((helpers.ROOT / source_images.FOLDER / f"{im['id']}.webp").exists(), im["id"])
            self.assertGreaterEqual(len(im["alt"].split()), 40, im["id"])
            self.assertRegex(ledger[im["id"]]["rights"].lower(), "public domain")
        by_topic = [p["image"]["id"] for s in topics_apeuro.SETS["apeuro"] for p in parts(s["source"]) if p["type"] == "image"]
        self.assertEqual(sorted(ledger), sorted([im["id"] for im in shown] + by_topic))

    def test_length_of_the_right_answer(self):
        longest = shortest = n = 0
        for s in M.SETS:
            for q in s["questions"]:
                sizes = [len(q[3])] + [len(w) for w, _ in q[4]]
                n += 1
                longest += (sizes[0] == max(sizes)) / sizes.count(max(sizes))
                shortest += (sizes[0] == min(sizes)) / sizes.count(min(sizes))
        self.assertTrue(0.18 <= longest / n <= 0.33, f"longest {longest / n:.2f}")
        self.assertTrue(0.18 <= shortest / n <= 0.33, f"shortest {shortest / n:.2f}")

    def test_no_note_is_used_twice(self):
        notes = collections.Counter(n for s in M.SETS for q in s["questions"] for _, n in q[4])
        self.assertEqual([n for n, k in notes.items() if k > 1], [])


if __name__ == "__main__":
    unittest.main()
