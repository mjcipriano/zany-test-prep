"""The European source sets written topic by topic (topics_apeuro.py): every line of a primary text is in the stretch of
its source that was saved when it was cut, a quotation in a question or a note is in the set's own source, the answers read
off a table are worked out again, each picture has its file and ledger entry, and the right answer is not told by its length.

Run from the repo root:  python3 -m unittest tools.tests.test_topics_apeuro
"""
from __future__ import annotations

import collections
import json
import re
import unittest

from tools.tests import helpers
from tools.tests.test_history_sets_eu2 import parts, plain as with_marks, stretches as pieces
from content_gen import history_sets, source_images, topics_apeuro as M

SETS = M.SETS["apeuro"]
SOURCES = json.loads((helpers.ROOT / "tools" / "tests" / "data" / "topics_apeuro_sources.json").read_text(encoding="utf-8"))
# Phrases in quotation marks that are not in the set's own source: names, and words that people of the time used.
OUTSIDE = {"new monarchies", "victors justice", "most christian", "uncertainty", "all peoples", "lost generation", "german communism",
           "he acted badly but his class and his upbringing left him no choice", "no one can tell you what your life is for you have to decide it",
           "by choosing for myself i show what i think a person ought to be", "to refuse to choose is also a choice and i must answer for it",
           "by force", "outrages", "restraints", "stronger", "i", "and", "though", "dwell in clubs", "schools and colleges"}


def bare(s):
    """Without quotation marks, which editions print in different ways."""
    return re.sub(r"\s+", " ", with_marks(s).replace('"', "").replace("'", ""))


def words(s):
    return " ".join(re.findall(r"[a-z0-9]+", bare(s).lower()))


def source_words(source):
    out = []
    for p in parts(source):
        if p["type"] == "passage":
            out.append(p["title"] + " " + re.sub(r"\[(\w)\](?=\w)", r"\1", p["text"]))
        elif p["type"] == "image":
            out.append(json.dumps(p["image"], ensure_ascii=False))
        else:
            out.append(json.dumps(p, ensure_ascii=False))
    return words(" ".join(out))


def table_of(set_id):
    s = next(s for s in SETS if s["id"] == set_id)
    return {r[0]: r[1:] for r in s["source"]["table"]["rows"]}, s


class EuroTopicSetsTests(unittest.TestCase):
    def test_every_line_is_in_the_saved_source(self):
        checked = 0
        for s in SETS:
            for p in parts(s["source"]):
                if p["type"] != "passage" or M.OURS in p["text"]:
                    continue
                saved = bare(" ".join(e["text"] for e in SOURCES[s["id"]])).lower()
                for piece in pieces(p["text"].rpartition("\n\n")[0]):
                    with self.subTest(set=s["id"], piece=piece[:60]):
                        self.assertIn(bare(piece).lower().strip(" .,;:()?!"), saved)
                        checked += 1
        self.assertGreater(checked, 70)

    def test_quotations_are_in_the_source(self):
        for s in SETS:
            held = source_words(s["source"])
            for _skill, _sub, prompt, right, wrong, why in s["questions"]:
                for said in [prompt, right, why, *(x for pair in wrong for x in pair)]:
                    for quote in re.findall(r'"([^"]+)"', said):
                        for piece in quote.split("..."):
                            w = words(piece)
                            with self.subTest(set=s["id"], quote=piece[:60]):
                                self.assertTrue(w in held or w in OUTSIDE, w)

    def test_form(self):
        ids = [s["id"] for s in SETS] + [s["id"] for s in history_sets.load("apeuro")]
        self.assertEqual(len(ids), len(set(ids)))
        for s in SETS:
            self.assertEqual((len(s["questions"]), s["difficulty"] in ("easy", "medium", "hard")), (3, True), s["id"])
            for _skill, sub, _prompt, right, wrong, _why in s["questions"]:
                self.assertIn(sub, ("causation", "source_analysis"))
                self.assertEqual(len({right, *(o for o, _ in wrong)}), 4, s["id"])
            for p in parts(s["source"]):
                if p["type"] == "passage":
                    n = len(p["text"].rpartition("\n\n")[0].split())
                    self.assertTrue(28 <= n <= 170, f"{s['id']}: {n} words")

    def test_pictures_have_a_file_and_an_entry(self):
        ledger = {e["id"]: e for e in source_images.load_ledger("apeuro", helpers.ROOT)}
        shown = [p["image"] for s in SETS for p in parts(s["source"]) if p["type"] == "image"]
        self.assertGreaterEqual(len(shown), 4)
        for im in shown:
            self.assertIn(im["id"], ledger)
            self.assertTrue((helpers.ROOT / source_images.FOLDER / f"{im['id']}.webp").exists(), im["id"])
            self.assertGreaterEqual(len(im["alt"].split()), 40, im["id"])
            self.assertRegex(ledger[im["id"]]["rights"].lower(), "public domain")

    def test_tables_agree_with_the_answers(self):
        rows, _ = table_of("slump-table")
        trade, output = ([int(x.lstrip("−")) for x in rows[k]] for k in ("Foreign trade", "Industrial output"))
        self.assertTrue(all(t > o for t, o in zip(trade, output)))
        self.assertEqual((min(trade), max(trade), min(output), max(output)), (54, 61, 23, 41))
        self.assertEqual((trade.index(max(trade)), output.index(max(output))), (2, 2))            # Germany, both times
        rows, _ = table_of("women-commons")
        women = {y: (int(w), int(n)) for y, (w, n) in rows.items()}
        self.assertEqual(round(100 * women["1997"][0] / women["1997"][1]), 18)
        self.assertEqual(round(100 * women["1979"][0] / women["1979"][1]), 3)
        self.assertTrue(all(2 * w < n for w, n in women.values()))
        self.assertEqual((women["1997"][0], women["1997"][1] - women["1992"][1]), (2 * women["1992"][0], 8))
        rows, _ = table_of("greens-votes")
        for year, (share, seats) in rows.items():
            self.assertEqual(float(share) >= 5, int(seats) > 0, year)
        rows, _ = table_of("drina-towns")
        fall = {k: int(a) - int(b) for k, (a, b) in rows.items()}
        self.assertEqual((fall["Zvornik"], fall["Prijedor"]), (25, 12))
        self.assertTrue(min(fall["Višegrad"], fall["Foča"]) > 40)

    def test_length_of_the_right_answer(self):
        longest = shortest = n = 0
        for s in SETS:
            for q in s["questions"]:
                sizes = [len(q[3])] + [len(w) for w, _ in q[4]]
                n += 1
                longest += (sizes[0] == max(sizes)) / sizes.count(max(sizes))
                shortest += (sizes[0] == min(sizes)) / sizes.count(min(sizes))
        self.assertTrue(0.18 <= longest / n <= 0.33, f"longest {longest / n:.2f}")
        self.assertTrue(0.18 <= shortest / n <= 0.33, f"shortest {shortest / n:.2f}")

    def test_no_note_is_used_twice(self):
        notes = collections.Counter(n for s in SETS for q in s["questions"] for _, n in q[4])
        self.assertEqual([n for n, k in notes.items() if k > 1], [])


if __name__ == "__main__":
    unittest.main()
