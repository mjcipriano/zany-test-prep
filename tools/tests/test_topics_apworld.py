"""The source sets for AP World History written topic by topic (tools/content_gen/topics_apworld.py), and the notes on the
wrong answers in its table of developments (notes_world.py).

Run from the repo root:  python3 -m unittest tools.tests.test_topics_apworld

The primary texts are compared with the paragraphs they were cut from, saved by script from the holder's page in
fixtures/topics_apworld_sources.json. The claims made about the tables are worked out again from what the tables print.
"""
from __future__ import annotations

import collections
import json
import re
import unittest
from pathlib import Path

from tools.tests import helpers
from content_gen import history_sets as H, topics, topics_apworld as T, world_gen as W
from tools.tests.test_history_sets import parts, plain

SETS = T.SETS["apworld"]
SAVED = {(o["set"], o["part"]): o for o in json.loads((Path(__file__).parent / "fixtures" / "topics_apworld_sources.json").read_text(encoding="utf-8"))}
# Hakluyt's spelling of 1599 and ours; the credit line says that it was modernized.
RESPELLED = {"traueled": "traveled", "vnto": "unto", "iaua": "java", "compasse": "compass", "3000.": "3000", "iland": "island", "7.": "7", "vnder": "under",
             "iurisdiction": "jurisdiction", "throughly": "thoroughly", "principall": "principal", "ilands": "islands", "cloues": "cloves", "cubibez": "cubebs",
             "can of catay": "khan of cathay", "conflictes": "conflicts", "warre": "war", "alwayes": "always", "ouercome": "overcome"}


def saved_text(s, respell=False):
    """A saved copy without note numbers, marginal notes, marks for italics and hyphens (the page of Eisenhower's speech lost one)."""
    s = re.sub(r"\[\d+\]|\[[A-Z]+\d*\]|\{\d+[a-z]?\}|\[(?:Sidenote|Marginal note):[^\]]*\]", "", s).replace("_", "").replace("`", "'")
    s = re.sub(r"\s*—\s*", "—", plain(s.replace("--", "—").replace("-", "")).lower())
    s = s.replace("[", "").replace("]", "")                                  # Yule brackets what one version of Polo adds
    for old, new in RESPELLED.items() if respell else ():
        s = re.sub(rf"(?<![a-z0-9]){re.escape(old)}(?![a-z])", new, s)
    return s


def own_text(part):
    return T.HISTORIAN in part["text"]


def rows(set_id):
    source = next(s["source"] for s in SETS if s["id"] == set_id)
    return {r[0]: [float(c.replace(",", "").strip("%")) if re.fullmatch(r"[\d,.]+%?", c) else c for c in r[1:]] for r in source["table"]["rows"]}


class TopicsWorldTests(unittest.TestCase):
    def test_every_set_has_three_questions_and_a_name_of_its_own(self):
        names = [s["id"] for s in SETS] + [s["id"] for s in H.load("apworld")]
        self.assertEqual(len(names), len(set(names)))
        for s in SETS:
            self.assertEqual(len(s["questions"]), 3, s["id"])
            for q in s["questions"]:
                self.assertEqual(len({q[3], *(w for w, _ in q[4])}), 4, f"{s['id']}: {q[2]}")
        self.assertEqual(len(topics.build_sets("apworld")), len(SETS))

    def test_primary_texts_are_the_saved_copies(self):
        """Every stretch between two cuts is in the saved paragraphs, word for word and in their order."""
        seen = set()
        for s in SETS:
            for n, part in enumerate(parts(s["source"])):
                if part["type"] != "passage" or own_text(part):
                    continue
                seen.add((s["id"], n))
                saved = " | ".join(saved_text(t, s["id"] == "java-odoric") for t in SAVED[s["id"], n]["text"])
                body = re.sub(r"\s*\[[^\]]{3,}\]", "", part["text"].rpartition("\n\n")[0])        # our glosses
                body = re.sub(r"\[(\w)\]", r"\1", body)                                           # a changed capital
                at = 0
                for piece in body.split("..."):
                    piece = saved_text(piece).strip(" .;,")
                    found = saved.find(piece, at)
                    self.assertGreaterEqual(found, 0, f"{s['id']} {n}: not in the saved copy: {piece[:80]!r}")
                    at = found + len(piece)
        self.assertEqual(seen, set(SAVED))

    def test_length_of_the_texts(self):
        for s in SETS:
            texts = [p for p in parts(s["source"]) if p["type"] == "passage"]
            for p in texts:
                words = len(re.sub(r"\[[^\]]*\]", "", p["text"].rpartition("\n\n")[0]).split())
                self.assertTrue((40 if len(texts) > 1 else 60) <= words <= (150 if own_text(p) else 132), f"{s['id']}: {words} words")

    def test_right_answers_are_not_told_by_length(self):
        longest = shortest = n = 0
        for s in SETS:
            for q in s["questions"]:
                sizes = [len(q[3])] + [len(w) for w, _ in q[4]]
                n += 1
                longest += (sizes[0] == max(sizes)) / sizes.count(max(sizes))
                shortest += (sizes[0] == min(sizes)) / sizes.count(min(sizes))
        for name, share in (("longest", longest / n), ("shortest", shortest / n)):
            self.assertTrue(0.18 <= share <= 0.33, f"the right answer is the {name} in {share:.2f} of the questions")

    def test_no_question_gives_the_answer_to_another(self):
        for s in SETS:
            keys = [plain(q[3]).lower() for q in s["questions"]]
            for i, q in enumerate(s["questions"]):
                seen = plain(" ".join([q[2], *(w for w, _ in q[4])])).lower()
                for j, key in enumerate(keys):
                    if i != j:
                        self.assertNotIn(key, seen, f"{s['id']}: question {i + 1} gives the answer to question {j + 1}")

    def test_quotations_in_the_answers_are_in_the_source(self):
        """Words in quotation marks inside a stem, a note or an explanation stand in the source of the set, except
        titles, terms and the few phrases listed here."""
        free = {"whites only", "and women"}
        for s in SETS:
            whole = plain(" ".join(p.get("title", "") + " " + (p.get("text") or json.dumps(p.get("table"), ensure_ascii=False)) for p in parts(s["source"]))).lower()
            whole = re.sub(r"\s*\[[^\]]{3,}\]", "", whole)
            for q in s["questions"]:
                for t in [q[2], q[3], q[5], *(x for pair in q[4] for x in pair)]:
                    for quoted in re.findall(r"“([^”]+)”", t):
                        for piece in quoted.split("..."):
                            piece = plain(piece).lower().strip(" .,?;")
                            if piece not in free and piece not in plain(q[3]).lower():
                                self.assertIn(piece, whole, f"{s['id']}: {quoted!r} is not in the source")

    def test_claims_about_the_tables(self):
        t = rows("new-spain-by-ancestry")
        self.assertTrue(all(r[0] < 50 for r in t.values()) and not all(r[1] > 50 for r in t.values()))
        self.assertEqual(max(t, key=lambda k: t[k][0]), "Guanajuato")
        self.assertLess(t["Oaxaca"][2], t["Puebla"][2])
        t = {k: v[1] for k, v in rows("largest-city").items()}
        self.assertGreater(t["1900"] - t["1800"], t["1800"] - t["1500"])
        self.assertEqual(round(t["1900"] / t["1800"]), 6)
        t = rows("from-empire-to-britain")
        self.assertTrue(all(t["1971"][i] > 10 * t["1951"][i] for i in (0, 1)) and all(r[0] > r[1] for r in t.values()))
        t = rows("children-per-woman")
        fall = {k: (r[0] - r[1], r[1] - r[2]) for k, r in t.items()}
        self.assertTrue(fall["Iran"][1] > 5 * fall["Iran"][0] and fall["Brazil"][0] > 2)
        self.assertEqual(min((r[0], k) for k, r in t.items())[1], "Japan")
        self.assertGreater(t["Niger"][2], 2.5 * t["World"][2])
        t = [r[0] for r in rows("forest-cleared").values()]
        self.assertTrue(t[2] > 4 * t[3] and t[4] > t[3] and t[4] < min(t[1], t[2]) and t[1] > t[0])
        t = {k: int(r[0]) for k, r in rows("when-women-could-vote").items()}
        self.assertTrue(max(t["Turkey"], t["Japan"], t["India"], t["Brazil"]) < t["Switzerland"] == max(t.values()))
        self.assertEqual([k for k, y in t.items() if y < 1914], ["New Zealand"])
        t = rows("longer-lives")
        self.assertEqual([w - a for w, a in zip(t["World"], t["Africa"])], [11, 11, 11])
        self.assertEqual((t["China"][1] - t["China"][0], t["China"][2] - t["China"][1]), (22, 10))
        self.assertEqual((t["World"][1] - t["World"][0], t["World"][2] - t["World"][1]), (12, 11))
        t = rows("olympic-teams")
        self.assertEqual([round(100 * w / n) for w, n in ((0, 241), (331, 3963), (678, 5151), (2194, 8391), (5357, 10714))], [r[1] for r in t.values()])


class WorldTableTests(unittest.TestCase):
    ENTRIES = [e for _, _, rows in W.TOPICS.values() for e in rows]

    def test_every_wrong_answer_has_a_note_of_its_own(self):
        self.assertEqual(set(W.NOTES), {e[0] for e in self.ENTRIES})
        for name, kinds in W.NOTES.items():
            for kind, notes in kinds.items():
                for option in W.WRONG[name][kind]:
                    said = W.note(name, kind, option)
                    self.assertRegex(said, r"[.?]$")
                    self.assertGreaterEqual(len(said.split()), 3, f"{name}/{kind}: {said}")

    def test_the_length_rank_of_the_right_answer_is_spread(self):
        """The right answer used to be the second longest of the four in two questions out of three."""
        for kind, i in (("d", 2), ("c", 3), ("e", 4)):
            rank = collections.Counter(sum(len(w) > len(e[i].rstrip(".")) for w in W.WRONG[e[0]][kind]) for e in self.ENTRIES)
            for place in range(4):
                self.assertTrue(0.15 <= rank[place] / len(self.ENTRIES) <= 0.35, f"{kind}: {dict(rank)}")


if __name__ == "__main__":
    unittest.main()
