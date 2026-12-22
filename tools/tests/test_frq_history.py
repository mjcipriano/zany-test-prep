"""Free-response tasks of the history exams and Government: format, quotations, documents and numbers.

The quotations of the model answers are looked for in the documents the student sees, and every number
in an answer that comes from a chart or a table is worked out again from the numbers that are printed.
"""
import re
import unittest

from . import helpers  # noqa: F401  puts tools/ on sys.path
from content_gen import figures, free_response
from content_gen import frq_history as H

SKILLS = {"apush": {"apush_p3_republic", "apush_p4_jacksonian", "apush_p5_sectional_crisis", "apush_p6_industry_labor", "apush_p7_progressive_era",
                    "apush_p7_depression_war", "apush_p8_rights_reform"},
          "apworld": {"wh_exchange", "wh_belief", "wh_industrial", "wh_imperialism", "wh_responses", "wh_decolonization"},
          "apeuro": {"eu_renaissance", "eu_reformation", "eu_absolutism", "eu_enlightenment", "eu_industry", "eu_nationalism", "eu_wwii"},
          "apgov": {"gov_congress", "gov_presidency", "gov_judiciary", "gov_liberties"}}
HISTORY = ("apush", "apworld", "apeuro")
SAQ, DBQ, LEQ = "Short-Answer Question", "Document-Based Question", "Long Essay Question"


def every():
    return [(e, t) for e, tasks in H.ITEMS.items() for t in tasks]


def task(id):
    return next(t for _, t in every() if t["id"] == id)


def points(t):
    return sum(r["points"] for p in t["parts"] for r in p["rubric"])


def part(id, label):
    return next(p for p in task(id)["parts"] if p["label"] == label)


def pieces(stim):
    if stim:
        yield stim
        for p in stim.get("parts", []):
            yield from pieces(p)


def words_of(stim):
    """Every word a student can read in a stimulus."""
    out = []
    for p in pieces(stim):
        out += [p.get("title", ""), p.get("text", "")]
        if "table" in p:
            out += [p["table"]["caption"]] + [c for row in [p["table"]["headers"], *p["table"]["rows"]] for c in row]
        if "figure" in p:
            out += [p["figure"].get("caption", ""), p["figure"]["alt"]]
    return " ".join(out)


def plain(s):
    return re.sub(r"[^a-z0-9 ]", "", re.sub(r"\s+", " ", s.lower().replace("—", " ").replace("’", "").replace("'", "")))


class ShapeTests(unittest.TestCase):
    def test_no_problems(self):
        for exam, tasks in H.ITEMS.items():
            self.assertEqual(free_response.problems(exam, tasks, SKILLS[exam]), [])

    def test_history_sections_follow_the_2027_exam(self):
        for exam in HISTORY:
            kinds = [t["kind"] for t in H.ITEMS[exam]]
            self.assertEqual((kinds.count(SAQ), kinds.count(DBQ), kinds.count(LEQ)), (3, 2, 2), exam)
            self.assertEqual(kinds[:5], [SAQ, SAQ, SAQ, DBQ, LEQ], exam)
            first, second, third = H.ITEMS[exam][:3]
            self.assertEqual(first["stimulus"]["type"], "set")                    # two secondary texts
            self.assertEqual(second["stimulus"]["type"], "passage")               # a primary text
            self.assertEqual(third["stimulus"]["type"], "figure")                 # not a text

    def test_points_and_minutes(self):
        want = {SAQ: (3, 13), DBQ: (7, 60), LEQ: (6, 40), "Concept Application": (3, 20), "Quantitative Analysis": (4, 20),
                "SCOTUS Comparison": (4, 20), "Argument Essay": (6, 40)}
        for exam, t in every():
            self.assertEqual((points(t), t["minutes"]), want[t["kind"]], t["id"])
            self.assertTrue(all(r["points"] == 1 for p in t["parts"] for r in p["rubric"]), t["id"])
        self.assertEqual([t["kind"] for t in H.ITEMS["apgov"]],
                         ["Concept Application", "Quantitative Analysis", "SCOTUS Comparison", "Argument Essay", "Argument Essay"])

    def test_seven_documents_one_of_them_not_a_text(self):
        for exam, t in every():
            if t["kind"] == DBQ:
                parts = t["stimulus"]["parts"]
                self.assertEqual([p["title"][:10] for p in parts], [f"Document {n}" for n in range(1, 8)], t["id"])
                self.assertEqual(sum(p["type"] != "passage" for p in parts), 1, t["id"])
                for p in parts:
                    if p["type"] == "passage":
                        self.assertTrue(p["text"].startswith("Source: "), t["id"])
                        self.assertTrue(45 <= len(p["text"].split("\n\n", 1)[1].split()) <= 170, p["title"] + t["id"])

    def test_figures_are_valid_and_text_is_plain(self):
        for exam, t in every():
            for p in pieces(t.get("stimulus")):
                if p["type"] == "figure":
                    self.assertFalse(figures.validate(p["figure"]), t["id"])
            text = repr(t)
            self.assertIsNone(re.search(r"\*\*|\\\\frac|\$\$|`", text), t["id"])

    def test_essay_lengths(self):
        for exam, t in every():
            n = len(t["parts"][0]["answer"].split())
            if t["kind"] == DBQ:
                self.assertTrue(500 <= n <= 720, (t["id"], n))
            elif t["kind"] == LEQ:
                self.assertTrue(450 <= n <= 650, (t["id"], n))


class QuotationTests(unittest.TestCase):
    def test_quotations_occur_in_the_documents(self):
        """Every quotation of three words or more in a model answer is in its documents, or in the listed essays."""
        elsewhere = {"I do not know them", "during good Behaviour", "Ambition must be made to counteract ambition", "permanency in office",
                     "neither FORCE nor WILL, but merely judgment"}
        checked = 0
        for exam, t in every():
            seen = plain(words_of(t.get("stimulus")) + " " + " ".join(p["prompt"] for p in t["parts"]))
            for p in t["parts"]:
                for q in re.findall(r"“([^”]+)”", p["answer"]):
                    q = q.strip(" ,.?!")
                    if len(q.split()) < 3 or (q in elsewhere and exam == "apgov"):
                        continue
                    checked += 1
                    self.assertIn(plain(q).strip(), seen, t["id"])
        self.assertGreater(checked, 25)

    def test_document_essays_use_enough_documents(self):
        for exam, t in every():
            if t["kind"] == DBQ:
                cited = set(re.findall(r"Document (\d)", t["parts"][0]["answer"]))
                self.assertEqual(cited, set("1234567"), t["id"])

    def test_every_source_is_used(self):
        shown = " ".join(words_of(t.get("stimulus")) for _, t in every())
        for key, text in H.SOURCES.items():
            self.assertEqual(shown.count(text), 1, key)


class SecondReaderUSTests(unittest.TestCase):
    """Points changed by the second reader of the U.S. History and Government tasks."""

    def test_million_years_are_on_the_chart(self):
        over = [y for y, n in H.IMMIGRANTS.items() if n > 1_000_000]
        self.assertEqual(over, [1906, 1910, 1914])
        self.assertIn("more than a million in 1906, 1910 and 1914", part("dbq-immigration-debate", "A")["answer"])

    def test_overrides_of_the_two_groups_of_presidents(self):
        rows = [int(r[3]) for r in task("quant-vetoes")["stimulus"]["table"]["rows"]]
        rubric = part("quant-vetoes", "B")["rubric"][0]["text"]
        self.assertIn(f"({sum(rows[:3])} against {sum(rows[3:])})", rubric)

    def test_argument_essay_response_row(self):
        """The course description asks for a rebuttal or refutation, and for the claim point first."""
        self.assertNotIn("concession", H.ESSAY_TIME)
        for t in H.ITEMS["apgov"]:
            if t["kind"] == "Argument Essay":
                row = t["parts"][0]["rubric"][-1]["text"]
                self.assertIn("rebuts or refutes", row)
                self.assertIn("The claim point must also be earned", row)


class NumberTests(unittest.TestCase):
    def test_vetoes(self):
        rows = task("quant-vetoes")["stimulus"]["table"]["rows"]
        total, over = sum(int(r[2]) for r in rows), sum(int(r[3]) for r in rows)
        answer = part("quant-vetoes", "C")["answer"]
        self.assertIn(f"Of the {total} vetoes", answer)
        self.assertIn(f"overrode only {over}, about {round(100 * over / total)} percent", answer)
        most = max(rows, key=lambda r: int(r[3]))
        self.assertEqual(sum(r[3] == most[3] for r in rows), 1)
        self.assertIn(most[0], part("quant-vetoes", "A")["answer"])
        early, late = [int(r[2]) for r in rows[:3]], [int(r[2]) for r in rows[3:]]
        self.assertIn("{}, {} and {} vetoes".format(*early), part("quant-vetoes", "B")["answer"])
        self.assertIn(f"more than {max(late)}", part("quant-vetoes", "B")["answer"])
        self.assertGreater(min(early), max(late))
        self.assertIn(f"the {over} overrides", part("quant-vetoes", "D")["answer"])

    def test_reichstag(self):
        july = H.REICHSTAG["July 1932"]
        extremes = july["Nazi"] + july["Communist"]
        self.assertGreater(extremes, july["all"] / 2)
        self.assertIn(f"{extremes} of {july['all']} seats", part("saq-reichstag-seats", "C")["answer"])
        a = part("saq-reichstag-seats", "A")["answer"]
        for n in (12, 230, 153, 133):
            self.assertIn(str(n), a)
        self.assertEqual(max(("Nazi", "Social Democrat", "Communist"), key=july.get), "Nazi")

    def test_enslaved_population(self):
        both = {y: H.ENSLAVED["Alabama"][y] + H.ENSLAVED["Mississippi"][y] for y in H.ENSLAVED["Alabama"]}
        a = part("saq-slavery-moves", "A")["answer"]
        for n in (both[1820], both[1860], H.ENSLAVED["Virginia"][1820], H.ENSLAVED["Virginia"][1860]):
            self.assertRegex(a, rf"\b{round(n / 1000)}\b")
        self.assertGreater(both[1860], 10 * both[1820])
        self.assertEqual(round(both[1840], -3), round(H.ENSLAVED["Virginia"][1840], -3))       # level in 1840
        self.assertGreater(both[1850], H.ENSLAVED["Virginia"][1850])

    def test_other_charts(self):
        self.assertGreater(H.UN_MEMBERS[1970], 2 * H.UN_MEMBERS[1950])
        self.assertEqual(H.UN_MEMBERS[1985], H.UN_MEMBERS[1990])
        essay = part("dbq-immigration-debate", "A")["answer"]
        self.assertIn("229,000 in 1898", essay)
        self.assertEqual(round(H.IMMIGRANTS[1898], -3), 229000)
        self.assertGreaterEqual(sum(n > 1_000_000 for y, n in H.IMMIGRANTS.items() if y <= 1914), 3)
        votes = part("dbq-woman-suffrage", "A")["answer"]
        self.assertIn("four states by 1896 and eleven by 1914", votes)
        self.assertEqual((H.SUFFRAGE_STATES[1896], H.SUFFRAGE_STATES[1914]), (4, 11))
        rows = task("dbq-critics-of-empire")["stimulus"]["parts"][4]["table"]["rows"]
        people = [int(r[1].replace(",", "")) for r in rows]
        self.assertEqual([f"{round(100 * n / sum(people))}%" for n in people], [r[2] for r in rows])

    def test_membership_is_read_from_the_graph_to_the_nearest_few(self):
        """The graph prints no values, so the answer gives rounded ones."""
        a = part("saq-united-nations-growth", "A")["answer"]
        self.assertIn("from about 60 states to about 125", a)
        self.assertLessEqual(abs(H.UN_MEMBERS[1950] - 60), 3)
        self.assertLessEqual(abs(H.UN_MEMBERS[1970] - 125), 3)

    def test_insurance_laws(self):
        """The table claims no gaps (a dash would say that a country had no law), and the essay's years are in it."""
        rows = [tuple(r) for r in task("dbq-state-and-workers")["stimulus"]["parts"][5]["table"]["rows"]]
        self.assertNotIn("—", " ".join(c for r in rows for c in r))
        self.assertEqual(rows, sorted(rows, key=lambda r: r[0]))
        for law in (("1889", "Germany", "Old age"), ("1908", "Britain", "Old age"), ("1911", "Britain", "Sickness")):
            self.assertIn(law, rows)
        self.assertIn("no national pension until 1908 and no sickness insurance until 1911", " ".join(part("dbq-state-and-workers", "A")["answer"].split()))

    def test_outside_evidence_differs_from_context(self):
        for exam in ("apworld", "apeuro"):
            for t in H.ITEMS[exam]:
                if t["kind"] == DBQ:
                    row = next(r["text"] for r in t["parts"][0]["rubric"] if r["text"].startswith("Evidence beyond"))
                    self.assertIn("different from the evidence used for context", row, t["id"])


if __name__ == "__main__":
    unittest.main()
