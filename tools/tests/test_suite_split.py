"""The SAT, the PSAT/NMSQT and the PSAT 8/9 have questions of their own (suite_split.py), each
within its own framework (exam_plans.py, psat_math.py, teaching_psat.py), and enough of them.

The three exams are built in memory here, so the test holds whether or not the stored content has
been generated again; ``StoredTests`` looks at what is stored.

Run from the repo root:  python3 -m unittest tools.tests.test_suite_split
"""
from __future__ import annotations

import collections
import json
import random
import re
import unittest
from fractions import Fraction as F

import yaml

from tools.tests import helpers
from tools import generate_content
from content_gen import hard_sat, passages, psat_math, rw_gen, short_texts, suite_math, suite_split, teaching_psat, util
from content_gen.exam_plans import PLANS

SUITE = suite_split.SUITE
READING = ("main_idea", "inferences", "command_of_evidence", "words_in_context", "text_structure_purpose",
           "cross_text_connections", "rhetorical_synthesis")
_BUILT, _TABLES = {}, []


def built(exam):
    if not _TABLES:
        _TABLES.extend((generate_content.load_families(), generate_content.load_teaching()))
    if exam not in _BUILT:
        _BUILT[exam] = generate_content.generate(exam, *_TABLES)
    return _BUILT[exam]


def questions(exam):
    b = built(exam)
    return [q for qs in b.questions_by_lesson.values() for q in qs] + [q for _, qs in b.bank_files.values() for q in qs]


def exam_yaml(exam):
    return yaml.safe_load((helpers.ROOT / "content" / "exams" / exam / "exam.yaml").read_text())


def dealt(exam, domain):
    """How many questions of each section or skill one practice test deals: each module's count
    split by its shares, by largest remainder, as lib/domain/services/timed_test.dart does."""
    total = collections.Counter()
    for module in exam_yaml(exam)["timed_test"]["modules"]:
        if module["domain"] != domain:
            continue
        shares = module["shares"]
        exact = {k: module["count"] * v / sum(shares.values()) for k, v in shares.items()}
        counts = {k: int(v) for k, v in exact.items()}
        for k in sorted(exact, key=lambda k: counts[k] - exact[k])[:module["count"] - sum(counts.values())]:
            counts[k] += 1
        total.update(counts)
    return total


class BuiltTests(unittest.TestCase):
    """Everything that needs the three exams: one class, because tools/dev/run_tests.py starts a
    process for each class and building them takes most of the time."""

    # ---- no question and no text on two tests ----
    def test_no_question_and_no_text_is_on_two_tests(self):
        exams = {exam: questions(exam) for exam in SUITE}
        self.assertEqual(suite_split.check(exams)[:10], [])
        # ... and by the letter: prompt, stimulus and options.
        seen = {}
        for exam, qs in exams.items():
            for q in qs:
                key = json.dumps([q["prompt"], q.get("stimulus"), sorted(c["text"] for c in q.get("choices", [])),
                                  q.get("answer", {}).get("value")], sort_keys=True)
                self.assertEqual(seen.setdefault(key, exam), exam, q["question_id"])

    def test_the_check_finds_a_shared_question_and_a_shared_text(self):
        q = next(q for q in questions("psat") if "form:blank" in q["tags"])
        other = {**q, "question_id": "sat-x", "prompt": "Something else?"}
        self.assertIn("same question", suite_split.check({"sat": [{**q, "question_id": "sat-x"}], "psat": [q]})[0])
        self.assertIn("has the text", suite_split.check({"sat": [other], "psat": [q]})[0])

    def test_an_exam_built_alone_is_the_same(self):
        again = generate_content.generate("psat")
        self.assertEqual(json.dumps(again.lessons), json.dumps(built("psat").lessons))
        self.assertEqual(json.dumps(again.bank_files, sort_keys=True), json.dumps(built("psat").bank_files, sort_keys=True))

    # ---- enough of them ----
    def test_enough_reading_for_several_practice_tests(self):
        """Full practice tests without a repeat, skill by skill."""
        for exam, least in (("sat", 11), ("psat", 8), ("psat89", 8)):
            have = collections.Counter(q["skill"] for q in questions(exam) if q["domain"] == "reading_writing")
            need = dealt(exam, "reading_writing")
            self.assertEqual(sum(need.values()), 54)
            for skill in READING:
                self.assertGreaterEqual(have[skill] // need[skill], least, (exam, skill, have[skill], need[skill]))

    def test_every_tier_of_the_reading_skills_has_questions_beyond_the_lesson(self):
        for exam in ("psat", "psat89"):
            tiers = collections.Counter((q["skill"], q["difficulty"]) for q in questions(exam) if q["skill"] in READING)
            for skill in READING:
                counts = [tiers[skill, tier] for tier in ("easy", "medium", "hard")]
                self.assertGreaterEqual(min(counts), 10, (exam, skill, counts))
                self.assertLessEqual(max(counts), 1.6 * min(counts), (exam, skill, counts))

    def test_math_banks_follow_the_official_shares(self):
        official = {"psat": (35, 32.5, 20, 12.5), "psat89": (42.5, 20, 25, 12.5)}
        sections = ("algebra", "advanced_math", "problem_solving_data", "geometry_trigonometry")
        for exam, want in official.items():
            have = collections.Counter(q["section"] for q in questions(exam) if q["domain"] == "math")
            for section, share in zip(sections, want):
                self.assertAlmostEqual(100 * have[section] / sum(have.values()), share, delta=2, msg=(exam, section))
            for module in exam_yaml(exam)["timed_test"]["modules"]:
                if module["domain"] == "math":
                    self.assertEqual(tuple(module["shares"][s] for s in sections), want)

    # ---- what each test's column of the framework leaves out (docs/fact-checks/v320-psat.md) ----
    def test_skills(self):
        skills = {exam: {lesson["skill"] for lesson in built(exam).lessons} for exam in SUITE}
        self.assertEqual(skills["sat"] - skills["psat"], {"circles", "statistical_inference", "concision"})
        self.assertEqual(skills["psat"] - skills["psat89"], {"trigonometry", "absolute_value", "nonlinear_equations"})
        self.assertFalse(skills["psat89"] - skills["psat"])

    def test_names_left_out_are_names_of_families(self):
        """A family that is renamed would come back in without a word."""
        built("sat")
        names = {(fn.__name__, level) for table in (_TABLES[0], suite_math.FAMILIES) for by_level in table.values() for level, fns in by_level.items() for fn in fns}
        names = {(n.lstrip("_"), level[0]) for n, level in names}
        for exam in ("psat", "psat89"):
            for name, levels in PLANS[exam].out_of_scope.items():
                self.assertTrue(any((name, level) in names for level in levels), (exam, name))

    def test_no_math_question_goes_outside_its_test(self):
        young = ("random sample", "margin of error", "radian", "no solution", "infinitely many", "discriminant",
                 "similar", "parallel lines", "translated", "sin ", "cos ", "tan ", "|x", "f(g(", "undefined", "quartile")
        older = ("randomly assign", "radian", "diagonals does", "quartile", "x⁴", "√(x^", "^(1/", "remainder", "four times as large")
        for exam, words in (("psat89", young), ("psat", older)):
            for q in questions(exam):
                if q["domain"] == "math":
                    for word in words:
                        self.assertNotIn(word, q["prompt"], q["question_id"])
                    # its list has the standard deviation only to compare data sets by eye (Table A37)
                    if exam == "psat89" and "standard deviation" in json.dumps(q, ensure_ascii=False):
                        self.assertIn("family:sg_two_spreads", q["tags"], q["question_id"])
                    if exam == "psat89":            # a root only where a quadratic leaves one: "x = 3 ± √k"
                        self.assertNotRegex(q["prompt"], r"(?<!± )√", q["question_id"])
                    self.assertNotRegex(q["prompt"], r"(sin|cos)\([^)]*\)° = (sin|cos)", q["question_id"])

    def test_no_family_that_is_left_out_comes_back(self):
        """Families left out at every level, whatever path a question took into the exam."""
        for exam in ("psat", "psat89"):
            gone = {name for name, levels in PLANS[exam].out_of_scope.items() if levels == "emh"}
            for q in questions(exam):
                for tag in q["tags"]:
                    if tag.startswith("family:"):
                        name = tag.removeprefix("family:")
                        self.assertFalse({name, name.removeprefix("ty_")} & gone, q["question_id"])

    def test_what_was_left_out_by_mistake_is_back(self):
        """Read on the framework's own pages, December 2026: a formula solved for one of its letters is on
        the PSAT 8/9, and a quadratic that needs the formula is on both; a margin of error is read on the PSAT."""
        for exam, family, least in (("psat89", "pl_formula", 10), ("psat89", "qs_solve", 5), ("psat", "qs_solve", 5),
                                    ("psat", "ps_margin", 5), ("psat", "si_margin", 3)):
            have = sum(f"family:{family}" in q["tags"] for q in questions(exam))
            self.assertGreaterEqual(have, least, (exam, family))

    def test_absolute_value_is_advanced_math(self):
        """Framework, tables 16 to 18 and A36: a nonlinear equation, on the SAT and the PSAT/NMSQT."""
        for exam in ("sat", "psat"):
            self.assertEqual({q["section"] for q in questions(exam) if q["skill"] == "absolute_value"}, {"advanced_math"})

    def test_no_lesson_teaches_outside_its_test(self):
        words = {"psat89": PLANS["psat89"].left_out, "psat": PLANS["psat"].left_out}
        for exam, pattern in words.items():
            for lesson in built(exam).lessons:
                if lesson["domain"] == "math":
                    found = pattern.search(json.dumps(lesson["teaching_card"], ensure_ascii=False))
                    self.assertIsNone(found, (lesson["lesson_id"], found))
        for lesson in built("psat").lessons:
            self.assertLessEqual(len(lesson["teaching_card"].get("screens", [])), 5)

    def test_multi_step_questions_keep_their_number(self):
        for exam, column in (("psat", 2), ("psat89", 3)):
            want = sum(row[column] for rows in hard_sat.PLAN.values() for row in rows)
            self.assertEqual(sum("multistep" in q["tags"] for q in questions(exam)), want)

    def test_concision_and_the_first_notes_stay_with_the_sat(self):
        for pool, skill in ((rw_gen.pool_concision, "concision"), (rw_gen.pool_synthesis, "rhetorical_synthesis")):
            held = {b["prompt"] for b in pool(random.Random(1))}
            self.assertTrue(held & {q["prompt"] for q in questions("sat") if q["skill"] == skill})
            for exam in ("psat", "psat89"):
                self.assertFalse(held & {q["prompt"] for q in questions(exam)})


class TableTests(unittest.TestCase):
    """The table of suite_split.py and the checksum."""

    def test_every_text_named_in_the_split_exists(self):
        for table, held in ((suite_split.PASSAGES, passages.PASSAGES), (suite_split.PAIRED, passages.PAIRED)):
            ids = {p["id"] for p in held}
            for exam, names in table.items():
                self.assertEqual([n for n in names if n not in ids], [], exam)
                self.assertEqual(len(names), len(set(names)), exam)
        util.set_option_count(4)
        poems = suite_split._poem_keys()
        keys = {suite_split.short_key(b, poems) for _, _, b in short_texts.bodies(random.Random(1))}
        for exam, forms in suite_split.SHORT.items():
            for form, titles in forms.items():
                self.assertEqual([t for t in titles if (form, t) not in keys], [], (exam, form))

    def test_the_sat_keeps_the_larger_part_of_the_older_texts_and_the_hard_ones(self):
        util.set_option_count(4)
        poems, share = suite_split._poem_keys(), collections.Counter()
        for _, tier, body in short_texts.bodies(random.Random(1)):
            if not any(t in ("batch:psat", "batch:psat89") for t in body["tags"]):
                share[suite_split.short_owner(body, poems), tier] += 1
        for tier in ("easy", "medium", "hard"):
            self.assertGreater(share["sat", tier], share["psat", tier], tier)
        self.assertGreater(share["sat", "hard"], 1.5 * share["psat", "hard"])
        self.assertEqual(share["psat89", "hard"], 0)

    def test_the_psat_8_9_reads_none_of_the_densest_passages(self):
        dense = sorted(passages.PASSAGES, key=passages._passage_complexity, reverse=True)
        dense = {p["id"] for p in dense[:len(dense) // 3]}
        self.assertFalse(dense & set(suite_split.PASSAGES["psat89"]))

    def test_shares_of_a_family_are_what_they_say(self):
        """A generated question belongs to one test, whatever its wrong options and whether it is typed."""
        rng, count = random.Random(3), collections.Counter()
        fams = generate_content.load_families()["linear_equations"]["medium"]
        for _ in range(3000):
            count[suite_split.owner(rng.choice(fams)(rng, "medium"))] += 1
        self.assertTrue(0.63 < count["sat"] / 3000 < 0.70 and 0.14 < count["psat"] / 3000 < 0.20, count)
        asked = "If 3x + 4 = 19, what is the value of x?"
        options = [{"id": i, "text": t} for i, t in zip("ABCD", ("5", "4", "3", "2"))]
        with_options = {"prompt": asked, "choices": options, "correct_choice": "A"}
        typed = {"prompt": asked, "answer": {"value": 5.0}}
        self.assertEqual(suite_split.question_key(with_options), suite_split.question_key(typed))
        blank = "The dogs ___ all night.\n\nWhich choice completes the text with "
        self.assertEqual(suite_split.question_key({**with_options, "prompt": blank + "the most logical verb?"}),
                         suite_split.question_key({**with_options, "prompt": blank + "the best verb?", "correct_choice": "B"}))
        form = {"prompt": "Which sentence is punctuated correctly?", "choices": options, "correct_choice": "A"}
        self.assertNotEqual(suite_split.question_key(form), suite_split.question_key({**form, "correct_choice": "B"}))


class SampleFamilyTests(unittest.TestCase):
    """psat_math.py: every key is worked out again from the prompt alone."""

    def right(self, body):
        if body.get("choices"):
            text = next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])
            self.assertEqual(len({c["text"] for c in body["choices"]}), 4)
            return F(text.replace(",", ""))
        return F(str(body["answer"]["value"]))

    def test_keys(self):
        number = lambda s: F(s.replace(",", ""))
        util.set_option_count(4)
        rng, seen = random.Random(11), collections.Counter()
        for tier in ("easy", "medium", "hard"):
            for fn in (psat_math.ps_count, psat_math.ps_mean, psat_math.ps_gridin):
                if fn is psat_math.ps_gridin and tier == "easy":
                    continue
                rank = collections.Counter()
                for _ in range(300):
                    body = fn(rng, tier)
                    n = [number(v) for v in re.findall(r"\d[\d,]*(?:\.\d+)?", body["prompt"])]
                    if "mean" not in body["prompt"] and "total" not in body["prompt"]:
                        want = {"easy": lambda: n[2] * n[1] / n[0], "medium": lambda: (n[0] - n[2] - n[3]) * n[1] / n[0],
                                "hard": lambda: n[1] * n[0] / n[2]}[tier]()
                    else:
                        want = {"easy": lambda: n[1] * n[2], "medium": lambda: n[1] / n[0] * n[2],
                                "hard": lambda: (n[0] * n[1] + n[2] * n[3]) / (n[0] + n[2])}[tier]()
                    self.assertEqual(self.right(body), want, body["prompt"])
                    self.assertEqual(helpers.body_problems(body), [], body["prompt"])
                    self.assertNotIn("margin", body["prompt"])
                    if body.get("choices"):
                        values = [number(c["text"]) for c in body["choices"]]
                        self.assertTrue(all(v > 0 for v in values), body["prompt"])
                        if fn is psat_math.ps_count:           # no more than there are
                            whole = {"easy": 2, "medium": 1, "hard": 0}[tier]
                            self.assertLessEqual(max(values), n[whole], body["prompt"])
                        if tier != "hard":            # "about how many": nothing else is about right
                            self.assertTrue(all(v == want or abs(v / want - 1) > 0.14 for v in values), (body["prompt"], values))
                        rank[sum(v < want for v in values)] += 1
                    seen[tier, body["question_type"]] += 1
                    self.assertEqual("choices" in body, fn is not psat_math.ps_gridin)
                if fn is psat_math.ps_gridin:
                    continue
                self.assertGreaterEqual(len(rank), 3, (tier, fn.__name__, rank))
                self.assertLess(max(rank.values()) / sum(rank.values()), 0.6, (tier, fn.__name__, rank))
        self.assertEqual((seen["medium", "student_produced"], seen["hard", "student_produced"]), (300, 300))

    def test_margins(self):
        util.set_option_count(4)
        rng = random.Random(4)
        for tier in ("easy", "medium", "hard"):
            rank = collections.Counter()
            for _ in range(300):
                body = psat_math.ps_margin(rng, tier)
                nums = [F(v) for v in re.findall(r"\d+(?:\.\d+)?", body["prompt"])]
                low, high = nums[1] - nums[2], nums[1] + nums[2]
                texts = {c["id"]: c["text"] for c in body["choices"]}
                right = texts.pop(body["correct_choice"])
                found = [F(v) for v in re.findall(r"\d+(?:\.\d+)?", right)]
                if tier == "medium":
                    self.assertTrue(low < found[0] < high, body["prompt"])
                    wrong = [F(v) for v in texts.values()]
                    self.assertTrue(all(v < low or v > high for v in wrong), (body["prompt"], texts))
                    rank[sum(v < found[0] for v in wrong)] += 1
                else:
                    self.assertEqual(found, [low, high], body["prompt"])
                    self.assertNotIn(right, texts.values())
            if rank:
                self.assertGreater(min(rank[k] for k in range(4)), 40, rank)

    def test_solutions_of_a_quadratic(self):
        """The right option solves the equation and no other does; roots cannot be simplified."""
        util.set_option_count(4)
        rng = random.Random(5)
        coefficient = lambda s: {"": 1, "+ ": 1, "− ": -1}.get(s) or int(s.replace("−", "-").replace("+", "").replace(" ", ""))
        for tier in ("medium", "hard"):
            for _ in range(400):
                body = psat_math.qs_solve(rng, tier)
                m = re.search(r"to (\d*)x² ((?:[+−] )?\d*)x ([+−] \d+) = 0", body["prompt"])
                a, b, c = (coefficient(g) for g in m.groups())
                for choice in body["choices"]:
                    top, root, under = re.fullmatch(r"x = \(?(−?\d+) ± √(\d+)(?:\)/(\d+))?", choice["text"]).groups()
                    top, root, under = int(top.replace("−", "-")), int(root), int(under or 1)
                    values = [(top + s * root ** 0.5) / under for s in (1, -1)]
                    self.assertEqual(all(abs(a * x * x + b * x + c) < 1e-6 for x in values), choice["id"] == body["correct_choice"], body)
                    if choice["id"] == body["correct_choice"]:
                        self.assertTrue(all(root % (k * k) for k in range(2, 12)), body["prompt"])

    def test_formulas(self):
        """The right option holds for numbers put in for the letters; no other option does."""
        util.set_option_count(4)
        rng = random.Random(6)

        def value(expression, letters):
            e = re.sub(r"(?<=[\da-z)])(?=[a-z(])", "*", expression.replace("−", "-"))
            return eval(e.replace("/", "*One/"), {"__builtins__": {}}, {**letters, "One": F(1)})

        for tier in ("easy", "medium", "hard"):
            for _ in range(300):
                body = psat_math.pl_formula(rng, tier)
                left, right = re.search(r"formula (.+?) = (.+?), the letters", body["prompt"]).groups()
                wanted = re.search(r"gives (\w)", body["prompt"]).group(1)
                names = sorted(set(re.findall(r"[a-z]", left + right)))
                # Values that satisfy the formula: the lone side is worked out from the other two.
                alone, other = (left, right) if len(left) == 1 else (right, left)
                letters = {n: F(v) for n, v in zip([n for n in names if n != alone], (F(173, 10), F(291, 10)))}
                letters[alone] = F(value(other, letters))
                for choice in body["choices"]:
                    found, expression = choice["text"].split(" = ")
                    self.assertEqual(found, wanted)
                    self.assertEqual(value(expression, letters) == letters[wanted], choice["id"] == body["correct_choice"], body)


class CardTests(unittest.TestCase):
    """The worked examples of teaching_psat.py, worked out again."""

    def test_arithmetic(self):
        self.assertEqual((sum((4, 6, 8, 10, 12)) / 5, 5 * 10 - (8 + 9 + 11 + 12), F(18, 120) * 1000), (8, 10, 150))
        self.assertEqual((sum((9, 10, 11)), sum((0, 10, 20))), (30, 30))
        self.assertEqual((246 - 4, 246 + 4), (242, 250))
        for x in (3 + 5 ** 0.5, 3 - 5 ** 0.5):
            self.assertAlmostEqual(x * x - 6 * x + 4, 0)
        self.assertEqual([2 * x * x - 10 * x + 8 for x in (1, 4)], [0, 0])
        self.assertEqual((F(12, 5 - 1), 1 - 4 * 4, F(2 ** 6, 2 ** 8), 4 ** 2.5), (3, -15, F(1, 4), 32))
        self.assertEqual([(x * x - 7 * x + 6, (x + 3) ** 0.5 == x - 3) for x in (1, 6)], [(0, False), (0, True)])
        self.assertAlmostEqual(75 ** 0.5 + 2 * 3 ** 0.5, 7 * 3 ** 0.5)
        self.assertEqual((3 ** 4 * 3 ** 2, 3 ** 6 // 3 ** 2, (3 ** 2) ** 3), (3 ** 6, 3 ** 4, 3 ** 6))
        self.assertEqual((F(2 ** 3, 2 ** 5), 2 ** (4 + 1)), (F(1, 4), 32))
        for x in (-7, 1, 4):
            self.assertEqual((x + 5) * (x - 2), x * x + 3 * x - 10)
            self.assertEqual((x - 2) * (x - 3), x * x - 5 * x + 6)
            self.assertEqual((x - 3) * (x + 2), x * x - x - 6)
            self.assertEqual((3 * x ** 2) * (4 * x ** 5), 12 * x ** 7)
        self.assertEqual([(x, x * x, x + 6) for x in (3, -2)], [(3, 9, 9), (-2, 4, 4)])
        self.assertEqual((F(4 - 12, 6 - 2), -2 * 2 + 16, -2 * 6 + 16), (-2, 12, 4))
        self.assertEqual((90 - 35, 180 - 35, (180 - 40) / 2), (55, 145, 70))
        self.assertEqual([180 // 10 * k for k in (2, 3, 5)], [36, 54, 90])
        self.assertEqual((6 ** 2 + 8 ** 2, 13 ** 2 - 5 ** 2, 7 ** 2 + 24 ** 2, 30 ** 2 + 40 ** 2), (10 ** 2, 12 ** 2, 25 ** 2, 50 ** 2))
        self.assertNotEqual(5 ** 2 + 6 ** 2, 8 ** 2)

    def test_every_card_belongs_to_a_skill_of_its_exam(self):
        for exam, cards in teaching_psat.CARDS.items():
            skills = {s.skill for s in PLANS[exam].skills}
            for skill, card in cards.items():
                self.assertIn(skill, skills, exam)
                self.assertTrue(2 <= len(card["screens"]) <= 4, skill)
                self.assertTrue(any(s.get("worked_example") for s in card["screens"]), skill)


class PurposeTests(unittest.TestCase):
    def test_each_exam_says_what_it_is_for(self):
        psat, young = exam_yaml("psat"), exam_yaml("psat89")
        for phrase in ("National Merit", "Selection Index", "divide by 10", "48 to 228", "from state to state"):
            self.assertIn(phrase, " ".join(psat["timed_test"]["intro"].split()))
        self.assertIn("grades 8 and 9", " ".join(young["timed_test"]["intro"].split()))
        self.assertIn("Grades 8 and 9", young["tagline"])


    def test_reading_and_writing_goes_in_the_order_of_the_test(self):
        """Framework v4.0, table 9 (order of the domains) and table A34 (what Conventions asks)."""
        domains = ["craft_and_structure", "information_and_ideas", "standard_english_conventions", "expression_of_ideas"]
        for exam in SUITE:
            index = generate_content.load_skill_index(exam)
            section = lambda key: index[key][1] if key in index else key
            for module in exam_yaml(exam)["timed_test"]["modules"]:
                if module["domain"] != "reading_writing":
                    self.assertNotIn("order", module)
                    continue
                order = [section(key) for key in module["order"]]
                self.assertEqual(list(dict.fromkeys(order)), domains, exam)
                self.assertEqual(order, sorted(order, key=domains.index), exam)
                shares = collections.Counter()
                for key, share in module["shares"].items():
                    self.assertNotIn(key, ("concision", "pronouns", "parallel_structure"), exam)
                    shares[section(key)] += share
                for domain, official in zip(domains, (28, 26, 26, 20)):
                    self.assertAlmostEqual(shares[domain], official, delta=0.2, msg=(exam, domain))
            got = dealt(exam, "reading_writing")
            by_domain = collections.Counter()
            for key, n in got.items():
                by_domain[section(key)] += n
            # Table 10: 13-15, 12-14, 11-15 and 8-12 of the 50 scored questions, here of 54.
            for domain, low, high in zip(domains, (13, 12, 11, 8), (17, 15, 16, 13)):
                self.assertTrue(low <= by_domain[domain] <= high, (exam, by_domain))


class StoredTests(unittest.TestCase):
    def test_the_stored_exams_share_nothing(self):
        exams = {}
        for exam in SUITE:
            bundle = helpers.load_exam(exam)
            exams[exam] = bundle["questions"]
            self.assertGreater(len(exams[exam]), 1000)
        self.assertEqual(suite_split.check(exams)[:10], [], "generate the three exams and build the bundles again")


if __name__ == "__main__":
    unittest.main()
