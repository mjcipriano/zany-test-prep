"""The second module of AP U.S. History source sets: the texts against the copies they were cut from, the mix of
sources and periods, the pictures and their ledger, the numbers read off the charts, and the length of the right answers.

Run from the repo root:  python3 -m unittest tools.tests.test_history_sets_us2

tools/tests/data/us2/<set id>.txt holds the passages around every cut, as they stand on the page named in its first line.
"""
from __future__ import annotations

import collections
import json
import re
import unittest

from tools.tests import helpers
from content_gen import frq_history, history_sets as H, history_sets_apush as OLD, history_sets_apush2 as NEW

DATA = helpers.ROOT / "tools" / "tests" / "data" / "us2"
SETS = {s["id"]: s for s in NEW.SETS}
PERIODS = {
    1: ["coronado-pueblos", "fishing-virginia"],
    2: ["canassatego-land", "flushing-remonstrance"],
    3: ["reed-sentiments", "horse-america", "cornplanter-washington", "how-revolutionary"],
    4: ["forten-resolutions", "camp-meeting", "urban-regions", "robinson-turnout"],
    5: ["guadalupe-hidalgo", "caution-boston", "elliott-civil-rights"],
    6: ["yick-wo", "protectors-industries", "women-office-work", "new-south-mills"],
    7: ["food-poster", "hughes-epilogue", "ford-wages", "fdr-neutral", "road-los-angeles"],
    8: ["tonkin-war-powers", "hernandez-texas", "fifties-conformity", "gas-shortage"],
    9: ["foreign-born-share", "bush-ada"],
}
OLD_PERIODS = {1: 1, 2: 2, 3: 3, 4: 3, 5: 3, 6: 4, 7: 4, 8: 3, 9: 1}
WEIGHTS = {1: (4, 6), 2: (6, 8), 3: (10, 17), 4: (10, 17), 5: (10, 17), 6: (10, 17), 7: (10, 17), 8: (10, 17), 9: (4, 6)}
FILES = {"tonkin-war-powers": ["tonkin", "war-powers"]}                 # a pair has one file for each source


def flat(s):
    s = s.translate(str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'"}))
    return re.sub(r"\s+", " ", s).strip()


def parts(s):
    return s["source"]["parts"] if s["source"]["type"] == "set" else [s["source"]]


def body(part):
    return part["text"].rpartition("\n\n")[0]


def runs(text, n=9):
    w = re.findall(r"[a-z0-9]+", text.lower())
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


class SecondModuleTests(unittest.TestCase):
    def kinds(self):
        out = collections.Counter()
        for s in NEW.SETS:
            p = parts(s)[0]
            app = p["type"] == "passage" and "Written for this app" in p["text"]
            out["historian" if app else p["type"]] += 1
        return out

    def test_thirty_sets_of_every_kind(self):
        self.assertEqual(len(NEW.SETS), 30)
        self.assertEqual(sum(len(s["questions"]) for s in NEW.SETS), 90)
        kinds = self.kinds()
        self.assertGreaterEqual(kinds["passage"], 14)
        self.assertGreaterEqual(kinds["image"], 8)
        self.assertIn(kinds["historian"], (3, 4))
        self.assertGreaterEqual(kinds["figure"] + kinds["table"], 3)
        pairs = [s for s in NEW.SETS if s["source"]["type"] == "set" and "Written for this app" in parts(s)[0]["text"]]
        self.assertEqual(len(pairs), 2, "two pairs of opposing historians")

    def test_the_old_sets_keep_their_place(self):
        both = H.load("apush")
        self.assertEqual([s["id"] for s in both], [s["id"] for s in OLD.SETS + NEW.SETS])
        self.assertEqual(len({s["id"] for s in both}), 54)

    def test_periods_follow_the_weights_of_the_exam(self):
        self.assertEqual(sorted(i for ids in PERIODS.values() for i in ids), sorted(SETS))
        for period, ids in PERIODS.items():
            for i in ids:
                asked = [q[0] for q in SETS[i]["questions"]]
                self.assertTrue(any(re.search(rf"_(p|period_){period}(_|$)", k) for k in asked), f"{i}: no question is filed under period {period}")
            share = 100 * (len(ids) + OLD_PERIODS[period]) / 54
            low, high = WEIGHTS[period]
            self.assertTrue(low - 0.5 <= share <= high + 0.5, f"period {period}: {share:.1f} percent of the sets")

    def test_primary_texts_are_the_words_of_the_page(self):
        checked = 0
        for s in NEW.SETS:
            texts = [p for p in parts(s) if p["type"] == "passage" and "Written for this app" not in p["text"]]
            for part, name in zip(texts, FILES.get(s["id"], [s["id"]])):
                url, _, saved = (DATA / f"{name}.txt").read_text(encoding="utf-8").partition("\n\n")
                self.assertRegex(url, r"^https://(www\.gutenberg\.org|avalon\.law\.yale\.edu|www\.loc\.gov|tile\.loc\.gov|www\.archives\.gov|en\.wikipedia\.org)/")
                saved = flat(saved)
                pieces = [flat(p) for p in re.split(r"(?:^|\s)\.\.\.(?:\s|$)", body(part)) if p.strip()]
                for piece in pieces:
                    with self.subTest(set=s["id"], piece=piece[:50]):
                        self.assertIn(piece, saved)
                self.assertTrue(35 <= len(body(part).split()) <= 145, f"{name}: {len(body(part).split())} words")
                checked += 1
        self.assertEqual(checked, 17)
        self.assertEqual(len(list(DATA.glob("*.txt"))), checked, "a saved text that no set uses, or one that is missing")

    def test_no_source_is_already_in_the_course(self):
        used = set()
        for s in OLD.SETS:
            for p in parts(s):
                if p["type"] == "passage":
                    used |= runs(body(p))
        for text in frq_history.SOURCES.values():
            used |= runs(text)
        for s in NEW.SETS:
            for p in parts(s):
                if p["type"] == "passage":
                    self.assertFalse(runs(body(p)) & used, s["id"])

    def test_pictures(self):
        ledger = {e["id"]: e for e in json.loads((helpers.ROOT / "content" / "images" / "apush.json").read_text(encoding="utf-8"))}
        shown = [p for s in NEW.SETS for p in parts(s) if p["type"] == "image"]
        self.assertEqual(len(shown), 8)
        for p in shown:
            im = p["image"]
            entry = ledger[im["id"]]
            self.assertTrue((helpers.ROOT / "assets" / "images" / "sources" / f"{im['id']}.webp").exists(), im["id"])
            self.assertGreaterEqual(len(im["alt"].split()), 40, im["id"])
            self.assertNotRegex(im["alt"].lower(), r"\b(symboli[sz]es|represents|stands for|suggests|criticizes|shows that)\b", f"{im['id']}: the alt says what is seen, not what it means")
            year = re.search(r"\b1[5-9]\d\d\b", entry["date"])[0]
            self.assertIn(year, im["credit"], im["id"])
            for field in ("creator", "source_url", "rights", "rights_url", "checked"):
                self.assertTrue(entry[field].strip(), f"{im['id']}: {field}")
            government = im["id"] in ("apush-road-los-angeles", "apush-gas-shortage")
            self.assertTrue(int(year) < 1931 or government, im["id"])

    def test_words_in_the_pictures_are_in_the_description(self):
        alts = {p["image"]["id"]: flat(p["image"]["alt"]).lower() for s in NEW.SETS for p in parts(s) if p["type"] == "image"}
        for id, words in {
            "apush-caution-boston": ["colored people of boston", "watchmen and police officers", "kidnappers and slave catchers", "keep a sharp look out", "april 24, 1851"],
            "apush-protectors": ["field's millions", "gould's millions", "vanderbilt millions", "cloth workers average $9 a week", "linen workers average $11 a week", "iron workers $7 a week",
                                 "lumber workers $6 a week", "leather workers $7 a week", "paper workers $6 a week", "hard times"],
            "apush-road-los-angeles": ["next time, try the train", "relax", "southern pacific"],
            "apush-gas-shortage": ["sorry, due to allocation we can serve no more gasoline today"],
            "apush-horse-america": ["the horse america, throwing his master"],
        }.items():
            for w in words:
                self.assertIn(w, alts[id], id)

    def test_right_answers_are_not_told_by_their_length(self):
        longest = shortest = 0
        for s in NEW.SETS:
            for q in s["questions"]:
                sizes = [len(q[3])] + [len(w) for w, _ in q[4]]
                longest += (sizes[0] == max(sizes)) / sizes.count(max(sizes))
                shortest += (sizes[0] == min(sizes)) / sizes.count(min(sizes))
                self.assertLessEqual(max(sizes) - min(sizes), 32, q[2])
        for share in (longest / 90, shortest / 90):
            self.assertTrue(0.18 <= share <= 0.33, f"{share:.2f}")

    def test_no_stem_is_used_twice(self):
        stems = [q[2] for s in H.load("apush") for q in s["questions"]]
        self.assertEqual([k for k, n in collections.Counter(stems).items() if n > 1], [])

    def test_one_question_does_not_answer_another(self):
        for s in NEW.SETS:
            for i, q in enumerate(s["questions"]):
                for j, other in enumerate(s["questions"]):
                    if i != j:
                        said = " ".join([other[2], other[3], *(w for w, _ in other[4])]).lower()
                        self.assertNotIn(q[3].lower(), said, s["id"])


class ChartTests(unittest.TestCase):
    """The statements in the questions, worked out again from the numbers that are drawn."""

    @staticmethod
    def lines(id):
        fig = SETS[id]["source"]["figure"]
        return {ln["label"]: {int(p[0]): p[1] for p in ln["points"]} for ln in fig["lines"]}

    @staticmethod
    def bars(id):
        bars = SETS[id]["source"]["figure"]["bars"]
        return dict(zip([int(c) for c in bars["categories"]], bars["series"][0]["values"]))

    def test_towns_by_region(self):
        d = self.lines("urban-regions")
        ne, mw, so = d["Northeast"], d["Midwest"], d["South"]
        years = sorted(ne)
        gaps = [round(ne[y] - so[y], 1) for y in years]
        self.assertEqual(gaps, sorted(set(gaps)), "the gap grows at every census")
        self.assertEqual((gaps[0], gaps[-1]), (6.4, 26.1))
        self.assertLess(mw[1840], so[1840])
        self.assertEqual((mw[1850], so[1850]), (9.2, 8.3))
        self.assertLess(max(ne.values()), 50)
        self.assertEqual([so[y] for y in years], sorted(so.values()))

    def test_women_in_offices(self):
        d = self.bars("women-office-work")
        self.assertEqual(d[1880] - d[1870], 1)
        self.assertEqual(d[1890] - d[1880], 15)
        self.assertEqual(list(d.values()), sorted(d.values()))
        self.assertLess(d[1920], 50)

    def test_people_born_abroad(self):
        d = self.bars("foreign-born-share")
        self.assertTrue(d[1910] > d[1930] > d[1950] > d[1970] < d[1990] < d[2010])
        self.assertEqual(max(d.values()), d[1910], "the claim about 2010 is wrong")
        self.assertGreater(d[2010] / d[1970], 2)


if __name__ == "__main__":
    unittest.main()
