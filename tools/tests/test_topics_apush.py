"""AP U.S. History questions written topic by topic (content_gen/topics_apush.py): shape, quotations, the texts against
the copies they were cut from, the numbers in the tables and charts, and the length of the right answers.

Run from the repo root:  python3 -m unittest tools.tests.test_topics_apush

tools/tests/data/topics_us/<set id>.txt holds the passages around every cut, as they stand on the page named in its
first line ("-1" and "-2" for the two texts of a pair).
"""
from __future__ import annotations

import json
import random
import re
import unittest

import yaml

from tools.tests import helpers
from tools.tests.test_history_sets import parts, plain, quotations, words_of
from content_gen import apush_gen, frq_history, history_sets as H, topics_apush as T, util

DATA = helpers.ROOT / "tools" / "tests" / "data" / "topics_us"
SETS = {s["id"]: s for s in T.SETS["apush"]}
# words of the time that a question names although its source does not print them
OUTSIDE = {"american system", "manifest destiny", "king", "digital divide", "sex", "wasteland"}


def body(part):
    return part["text"].rpartition("\n\n")[0]


def runs(s, n=9):
    w = re.findall(r"[a-z0-9]+", s.lower())
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def cells(id):
    return {r[0]: r[1:] for r in SETS[id]["source"]["table"]["rows"]}


def bars(id):
    g = SETS[id]["source"]["figure"]["bars"]
    return dict(zip(g["categories"], g["series"][0]["values"]))


def num(s):
    return float(s.replace(",", "").replace("about ", ""))


class TopicSetTests(unittest.TestCase):
    def test_shape(self):
        spec = yaml.safe_load((helpers.ROOT / "content" / "exams" / "apush" / "skills.yaml").read_text())
        skills = {k["id"]: set(k["subskills"]) for d in spec["domains"] for sec in d["sections"] for k in sec["skills"]}
        self.assertEqual(len(SETS), len(T.SETS["apush"]), "an id is used twice")
        self.assertFalse(set(SETS) & {s["id"] for s in H.load("apush")}, "an id of the older source sets")
        prompts = [q[2] for s in H.load("apush") for q in s["questions"]]
        for id, s in SETS.items():
            self.assertRegex(id, r"^[a-z0-9]+(-[a-z0-9]+)*$")
            self.assertEqual(len(s["questions"]), 3, id)
            for p in parts(s["source"]):
                if p["type"] == "passage":
                    text, _, credit = p["text"].rpartition("\n\n")
                    self.assertTrue(credit, id)
                    self.assertTrue(30 <= len(text.split()) <= 145, f"{id}: {len(text.split())} words")
                if p["type"] == "table":
                    for row in p["table"]["rows"]:
                        self.assertEqual(len(row), len(p["table"]["headers"]), id)
                        self.assertLessEqual(len("".join(row)), 38, f"{id}: a row too wide for a phone: {row}")
            for skill, sub, prompt, right, wrong, why in s["questions"]:
                where = f"{id}: {prompt}"
                self.assertIn(skill, skills, where)
                self.assertIn(sub, {"source_analysis", "causation"} & skills[skill], where)
                self.assertEqual(len({plain(o).lower() for o in [right] + [w for w, _ in wrong]}), 4, where)
                self.assertEqual(len({n for _, n in wrong}), 3, where)
                for n in [why] + [n for _, n in wrong]:
                    self.assertGreaterEqual(len(n.split()), 5, where)
                    self.assertFalse(n.startswith("Correct"), where)
                if not prompt.startswith(("Which statement does the", "What does the table show about political")):
                    self.assertNotIn(prompt, prompts, "a question of an older set, word for word")

    def test_quotations_are_in_the_source(self):
        for id, s in SETS.items():
            shown = words_of(s["source"])
            for _, _, prompt, right, wrong, why in s["questions"]:
                for part in [prompt, right, why, *(x for pair in wrong for x in pair)]:
                    for q in quotations(part):
                        with self.subTest(set=id, quoted=q):
                            self.assertTrue(q.lower() in shown or q.lower() in OUTSIDE, f"not in the source: {q!r}")

    def test_primary_texts_are_the_words_of_the_page(self):
        checked = set()
        for id, s in SETS.items():
            texts = [p for p in parts(s["source"]) if p["type"] == "passage" and "Written for this app" not in p["text"]]
            for k, part in enumerate(texts, 1):
                name = f"{id}-{k}" if len(texts) > 1 else id
                checked.add(name)
                url, _, saved = (DATA / f"{name}.txt").read_text(encoding="utf-8").partition("\n\n")
                self.assertRegex(url, r"^https://(www\.gutenberg\.org|avalon\.law\.yale\.edu|tile\.loc\.gov|en\.wikipedia\.org)/")
                saved = plain(saved)
                for piece in (plain(p) for p in re.split(r"(?:^|\s)\.\.\.(?:\s|$)", body(part)) if p.strip()):
                    with self.subTest(set=name, piece=piece[:50]):
                        self.assertIn(piece, saved)
        self.assertEqual(checked, {p.stem for p in DATA.glob("*.txt")}, "a saved text that no set uses, or one that is missing")

    def test_no_source_is_already_in_the_course(self):
        used = set()
        for s in H.load("apush"):
            for p in parts(s["source"]):
                if p["type"] == "passage":
                    used |= runs(body(p))
        for text in frq_history.SOURCES.values():
            used |= runs(text)
        for id, s in SETS.items():
            for p in parts(s["source"]):
                if p["type"] == "passage":
                    self.assertFalse(runs(body(p)) & used, id)

    def test_pictures_are_in_the_ledger(self):
        ledger = {e["id"]: e for e in json.loads((helpers.ROOT / "content" / "images" / "apush.json").read_text(encoding="utf-8"))}
        shown = [p["image"] for s in SETS.values() for p in parts(s["source"]) if p["type"] == "image"]
        self.assertEqual(len(shown), 2)
        for im in shown:
            entry = ledger[im["id"]]
            self.assertTrue((helpers.ROOT / "assets" / "images" / "sources" / f"{im['id']}.webp").exists())
            self.assertIn(entry["date"], im["credit"])
            self.assertLess(int(entry["date"]), 1931)
            self.assertNotRegex(im["alt"].lower(), r"\b(symboli[sz]es|represents|stands for|suggests|criticizes)\b")

    def test_right_answer_is_not_told_by_its_length(self):
        longest = shortest = n = 0
        for s in SETS.values():
            for q in s["questions"]:
                sizes = [len(q[3])] + [len(w) for w, _ in q[4]]
                n += 1
                longest += (sizes[0] == max(sizes)) / sizes.count(max(sizes))
                shortest += (sizes[0] == min(sizes)) / sizes.count(min(sizes))
        for name, share in (("longest", longest / n), ("shortest", shortest / n)):
            self.assertTrue(0.15 <= share <= 0.33, f"the right answer is the {name} in {share:.2f} of the questions")

    def test_numbers_read_off_the_tables_and_charts(self):
        slaves = {k: num(v[0]) for k, v in cells("slave-trade-arrivals").items()}
        self.assertAlmostEqual(slaves["British Caribbean"] / slaves["Mainland North America"], 6, delta=0.05)
        self.assertEqual(sum(v for k, v in slaves.items() if k != "Brazil"), 5120)
        self.assertGreater(5120, slaves["Brazil"])
        self.assertEqual(slaves["British Caribbean"] + slaves["Mainland North America"], 2707)
        cotton = cells("cotton-and-slavery")
        self.assertTrue(2.8 < num(cotton["1830"][1]) / num(cotton["1790"][1]) < 3)
        seats = {k: [int(x) for x in v] for k, v in cells("house-seats").items()}
        gain, lose = ["Arizona", "California", "Florida", "Texas"], ["New York", "Ohio", "Pennsylvania"]
        self.assertEqual([sum(seats[s][k] for s in gain) for k in (0, 3)], [96, 125])
        self.assertEqual([sum(seats[s][k] for s in lose) for k in (0, 3)], [78, 61])
        people = {k: [num(x) for x in v] for k, v in cells("sun-belt").items()}
        self.assertTrue(3 < people["Florida"][1] / people["Florida"][0] < 3.6)
        self.assertAlmostEqual(people["Pennsylvania"][1] / people["Pennsylvania"][0], 1.13, delta=0.01)
        self.assertEqual([round(people[s][1] - people[s][0], 1) for s in ("Ohio", "Texas", "Arizona", "California")], [2.9, 6.5, 2.0, 13.1])
        self.assertTrue(all(b > a for a, b in people.values()))
        web = cells("computers-at-home")
        self.assertAlmostEqual(num(web["2011"][1]) / num(web["1997"][1]), 4, delta=0.05)
        self.assertLess(num(web["1997"][1]) / num(web["1997"][0]), 0.5)
        steel = bars("steel-share")
        self.assertEqual([steel["1880"] - steel["1870"], steel["1890"] - steel["1880"]], [20, 6])
        polls = bars("vietnam-polls")
        self.assertTrue(polls["1967"] < 50 < polls["1968"] and polls["1970"] < polls["1969"])
        trust = bars("trust-in-washington")
        self.assertEqual(sorted(trust.values(), reverse=True), list(trust.values()))
        births = bars("baby-boom")
        self.assertEqual(max(births, key=births.get), "1960")


class TableNotesTests(unittest.TestCase):
    """The notes on the written wrong answers of the table of developments, and the order questions."""

    def test_every_written_wrong_answer_has_a_note_of_its_own(self):
        names = [e[0] for _, _, _, rows in apush_gen.topics() for e in rows]
        self.assertEqual({apush_gen.slug(n) for n in names}, set(apush_gen.NOTES))
        for name in names:
            notes = apush_gen.NOTES[apush_gen.slug(name)]
            for kind in "dce":
                self.assertEqual(len(notes[kind]), len(apush_gen.WRONG[name][kind]), (name, kind))
                for n in notes[kind]:
                    if n.startswith("="):
                        self.assertIn(n[1:], names, name)
                    else:
                        self.assertRegex(n, r"[.!?]$", name)

    def test_order_questions_leave_three_clear_years(self):
        util.set_option_count(4)
        years = {e[0]: apush_gen.SPANS.get(e[0], (e[1], e[1])) for _, _, _, rows in apush_gen.topics() for e in rows if e[1]}
        seen = 0
        for _, period, _, rows in apush_gen.topics():
            fn = next(f for f in apush_gen._make(period, rows) if f.__name__ == "us_chronology")
            for tier in ("easy", "medium", "hard"):
                for k in range(12):
                    try:
                        q = fn(random.Random(k), tier)
                    except (IndexError, ValueError, KeyError):
                        break
                    order = re.findall(r"(?:In order: |; )(.+?), \d{4}", q["explanation"])
                    order = [next(n for n in years if n.lower() == o.lower()) for o in order]
                    self.assertGreaterEqual(len(order), 3, q["explanation"])
                    pairs = ([(order[0], x) for x in order[1:]] if "earliest?" in q["prompt"] else
                             [(x, order[-1]) for x in order[:-1]] if "latest?" in q["prompt"] and tier != "hard" else
                             list(zip(order, order[1:])))
                    for a, b in pairs:          # what the question asks about: the answer against the rest, or each step
                        self.assertGreaterEqual(years[b][0] - years[a][1], 3, (a, b))
                    seen += 1
        self.assertGreater(seen, 300)


if __name__ == "__main__":
    unittest.main()
