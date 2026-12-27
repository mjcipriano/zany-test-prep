"""The second batch of source sets for AP World History (tools/content_gen/history_sets_world2.py).

Run from the repo root:  python3 -m unittest tools.tests.test_history_sets_world2

The primary texts are compared with the paragraphs they were cut from, saved by script from the holder's
page in fixtures/hist_world2_sources.json. The other tests hold the mix of sources, units and tiers, and the
length of the right answers, of this batch alone; test_history_sets.py holds the course as a whole.
"""
from __future__ import annotations

import collections
import json
import re
import unittest
from pathlib import Path

from tools.tests import helpers
from content_gen import history_sets as H, history_sets_world2 as W2
from tools.tests.test_history_sets import parts, plain

SAVED = json.loads((Path(__file__).parent / "fixtures" / "hist_world2_sources.json").read_text(encoding="utf-8"))


def saved_text(s):
    """The saved copy without footnote numbers, marginal notes and the marks for italics; accents and quotation marks as in ``plain``."""
    s = re.sub(r"\[\d+\]|\{\d+\}|\[Sidenote:[^\]]*\]", "", s).replace("_", "").replace("`", "'").replace("--", "—")
    return plain(s).lower()


def own_text(part):
    return W2.HISTORIAN in part["text"]


class World2Tests(unittest.TestCase):
    def test_the_sets_follow_the_first_module(self):
        ids = [s["id"] for s in H.load("apworld")]
        self.assertEqual(ids[-len(W2.SETS):], [s["id"] for s in W2.SETS])
        self.assertEqual(len(ids), len(set(ids)))

    def test_primary_texts_are_the_saved_copies(self):
        """Every stretch between two cuts is in the saved paragraphs, word for word and in their order."""
        for s in W2.SETS:
            for n, part in enumerate(parts(s["source"])):
                if part["type"] != "passage" or own_text(part):
                    continue
                where = f"{s['id']} {n}"
                saved = " | ".join(saved_text(t) for o in SAVED if o["set"] == s["id"] and o["part"] == n for t in o["text"])
                self.assertTrue(saved, f"{where}: no saved copy")
                body = re.sub(r"\s*\[[^\]]*\]", "", part["text"].rpartition("\n\n")[0])      # our glosses
                at = 0
                for piece in body.split("..."):
                    piece = plain(piece).lower().strip(" .;,")
                    found = saved.find(piece, at)
                    self.assertGreaterEqual(found, 0, f"{where}: not in the saved copy: {piece[:80]!r}")
                    at = found + len(piece)

    def test_length_of_the_texts(self):
        for s in W2.SETS:
            texts = [p for p in parts(s["source"]) if p["type"] == "passage"]
            for p in texts:
                words = len(re.sub(r"\[[^\]]*\]", "", p["text"].rpartition("\n\n")[0]).split())
                self.assertTrue((40 if len(texts) > 1 else 60) <= words <= (150 if own_text(p) else 132), f"{s['id']}: {words} words")

    def test_right_answers_are_not_told_by_length(self):
        longest = shortest = n = 0
        for s in W2.SETS:
            for q in s["questions"]:
                sizes = [len(q[3])] + [len(w) for w, _ in q[4]]
                n += 1
                longest += (sizes[0] == max(sizes)) / sizes.count(max(sizes))
                shortest += (sizes[0] == min(sizes)) / sizes.count(min(sizes))
        for name, share in (("longest", longest / n), ("shortest", shortest / n)):
            self.assertTrue(0.18 <= share <= 0.33, f"the right answer is the {name} in {share:.2f} of the questions")

    def test_no_option_is_the_answer_to_the_next_question(self):
        for s in W2.SETS:
            keys = [plain(q[3]).lower() for q in s["questions"]]
            for i, q in enumerate(s["questions"]):
                seen = " ".join([q[2], *(w for w, _ in q[4])]).lower()
                for j, key in enumerate(keys):
                    if i != j:
                        self.assertNotIn(key, plain(seen), f"{s['id']}: question {i + 1} gives the answer to question {j + 1}")

    def test_mix_of_sources(self):
        """Thirty sets: at least 14 on primary texts, 8 on pictures, 2 or 3 on maps of the past, three passages by historians, the rest data."""
        kinds = collections.Counter()
        for s in W2.SETS:
            ps = parts(s["source"])
            texts = [p for p in ps if p["type"] == "passage"]
            kinds["primary"] += bool(texts) and not any(own_text(p) for p in texts)
            kinds["historians"] += sum(own_text(p) for p in texts)
            kinds["pairs"] += len(texts) == 2
            kinds["image"] += any(p["type"] == "image" for p in ps)
            drawn = [p["figure"] for p in ps if p["type"] == "figure"]
            maps = [f for f in drawn if "in outline." in f["alt"]]                  # the last words of history_maps.py's descriptions
            kinds["map"] += bool(maps)
            kinds["data"] += len(maps) < len(drawn) or any(p["type"] == "table" for p in ps)
        self.assertEqual(len(W2.SETS), 30)
        self.assertGreaterEqual(kinds["primary"], 14, kinds)
        self.assertGreaterEqual(kinds["image"], 8, kinds)
        self.assertIn(kinds["map"], (2, 3), kinds)
        self.assertEqual(kinds["historians"], 3, kinds)
        self.assertGreaterEqual(kinds["pairs"], 2, kinds)
        self.assertGreaterEqual(kinds["data"], 3, kinds)
        tiers = collections.Counter(s["difficulty"] for s in W2.SETS)
        self.assertGreaterEqual(min(tiers.values()), 8, tiers)

    def test_units_are_in_the_bands_of_the_exam(self):
        """All 54 sets of the course together, by the unit each question is filed under (Course and Exam Description, 2026)."""
        units = {"wh_tapestry": 1, "wh_exchange": 2, "wh_empires": 3, "wh_belief": 3, "wh_exploration": 4, "wh_colonial": 4, "wh_revolutions": 5,
                 "wh_industrial": 5, "wh_imperialism": 6, "wh_responses": 6, "wh_wwi": 7, "wh_wwii": 7, "wh_coldwar": 8, "wh_decolonization": 8, "wh_globalization": 9}
        count = collections.Counter(units[q[0]] for s in H.load("apworld") for q in s["questions"])
        total = sum(count.values())
        self.assertEqual(total, 162)
        for unit in range(1, 10):
            low, high = (12, 15) if unit in (3, 4, 5, 6) else (8, 10)
            self.assertTrue(low <= 100 * count[unit] / total <= high, f"unit {unit}: {count[unit]} of {total} questions")

    def test_pictures_are_in_the_ledger(self):
        ledger = {e["id"]: e for e in json.loads((helpers.ROOT / "content" / "images" / "apworld.json").read_text(encoding="utf-8"))}
        shown = {p["image"]["id"] for s in W2.SETS for p in parts(s["source"]) if p["type"] == "image"}
        self.assertEqual(shown, set(ledger))
        for e in ledger.values():
            self.assertRegex(e["rights"], r"(?i)public domain|no known restrictions|unaware of any copyright|free to use and reuse", e["id"])

    def test_numbers(self):
        """The figures the keys rest on, worked out from what the tables print and from the saved data."""
        by_id = {s["id"]: s for s in W2.SETS}
        saved = json.loads((Path(__file__).parent / "fixtures" / "hist_world2_co2.json").read_text())
        for name, tons in saved["thousand_tonnes_of_carbon"].items():      # a ton of carbon burns to 44.01 / 12.011 tons of carbon dioxide
            self.assertEqual([round(t * 44.01 / 12.011 / 1e6, 1) for t in tons], list(W2.CO2[name]), name)
        self.assertGreater(W2.CO2["China"][6], W2.CO2["U.S."][6])                          # 2010
        self.assertAlmostEqual(W2.CO2["China"][4] / W2.CO2["China"][2], 3, delta=0.2)      # 1990 and 1970: "about three times"
        self.assertTrue(W2.CO2["China"][5] < W2.CO2["U.S."][5])                            # 2000: the lines cross before 2010
        person = saved["tonnes_of_carbon_per_person_2010"]
        self.assertGreater(person["U.S."] / person["China"], 2.5)
        people = {k: saved["thousand_tonnes_of_carbon"][k][6] * 1000 / person[k] for k in person}
        self.assertAlmostEqual(people["China"] / people["U.S."], 4.3, delta=0.1)           # "about four times as many"
        rows = {r[0]: [int(v) for v in r[1:]] for r in by_id["internet-users-table"]["source"]["table"]["rows"]}
        gap = [e - a for e, a in zip(rows["Europe"], rows["Africa"])]
        self.assertEqual((gap[0], gap[-1]), (44, 54))
        self.assertTrue(all(r == sorted(r) for r in rows.values()))
        soviet = {r[0]: [float(v) for v in r[1:]] for r in by_id["soviet-growth-table"]["source"]["table"]["rows"]}
        for early, late in zip(soviet["1965–1970"], soviet["1980–1985"]):
            self.assertLess(late / early, 0.5)
        self.assertTrue(all(a > b > 0 for a, b in soviet.values()))


if __name__ == "__main__":
    unittest.main()
