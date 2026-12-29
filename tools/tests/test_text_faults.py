"""Generated text without the slips of a template: "1x", "3 + −4", "x + 0", "1 years", "the 23th term",
"a 8% tax", a word twice, two spaces. The patterns and the draws are in tools/audit/text_faults.py.

The test draws 12 questions per family and tier. After writing or changing a family, look for rare
ones with ``python3 tools/audit/text_faults.py --draw 400 <module>``."""
import json
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "audit"))

import text_faults as T  # noqa: E402
from content_gen import util as U  # noqa: E402

ELSEWHERE = {}      # family: why it may keep a slip for now


class Helpers(unittest.TestCase):
    def test_helpers_write_numbers_the_way_people_do(self):
        assert [U.term(c, "x") for c in (3, 1, -1, -2, 0, F(1, 2))] == ["3x", "x", "−x", "−2x", "0", "1/2x"]
        assert U.joined(U.term(1, "a"), U.term(-3, "b"), U.minus(0), "4") == "a − 3b + 4"
        assert U.joined("0", "0") == "0" and U.joined("0", "−x") == "−x"
        assert [U.bracket(x) for x in (5, -5, 0)] == ["5", "(−5)", "0"]
        assert [U.shifted(c) for c in (3, -3, 0)] == ["x + 3", "x − 3", "x"]
        assert U.factors(3, 0, -2) == "x(x + 3)(x − 2)" and U.factor(-1, "p") == "(p − 1)"
        assert U.plugged([1, -4, 7], -2) == "(−2)² − 4(−2) + 7" and U.plugged([-1, 0, 0], 3) == "−(3)²"

    def test_helpers_agree_with_their_number(self):
        assert [U.count(n, "liters per hour") for n in (1, 2, -1, 0)] == ["1 liter per hour", "2 liters per hour", "−1 liter per hour", "0 liters per hour"]
        assert [U.one(u) for u in ("people", "feet", "inches", "berries", "glass", "years", "loaves of bread")] == \
            ["person", "foot", "inch", "berry", "glass", "year", "loaf of bread"]
        assert U.count(F(1, 2), "miles") == "1/2 mile" and U.count(F(3, 2), "miles") == "3/2 miles" and U.count(1, "percentage points") == "1 percentage point"
        assert [U.ordinal(n) for n in (1, 2, 3, 4, 11, 12, 13, 21, 22, 23, 101, 111, 112)] == \
            ["1st", "2nd", "3rd", "4th", "11th", "12th", "13th", "21st", "22nd", "23rd", "101st", "111th", "112th"]


class Patterns(unittest.TestCase):
    def test_the_patterns_find_the_slips(self):
        for kind, texts in {
            "coefficient 1": ["f′(x) = 1eˣ + 2", "y = −1x + 3", "r = 1sec θ", "the length is 1√2", "1(x + 3)", "area 1π"],
            "two signs": ["3 + −4", "x − −2", "(2 · −3)", "4x + −5y", "2·−6"],
            "a zero term": ["y = 3x + 0", "(x − 0)²", "x² + 0 = 4", "|x + 0| < 3"],
            "1 with a plural": ["after 1 years", "leaks 1 liters per hour", "There were 1 people", "−1 points", "1 percentage points above"],
            "ordinal": ["the 23th term", "the 11st", "the 2th", "the 112nd", "the 41th"],
            "a word twice": ["the the", "is is"],
            "two spaces": ["one.  Two"],
            "a or an": ["a 8% tax", "a 11-sided figure", "an 7 kg box", "a 18 m rope", "a 80° angle"],
        }.items():
            for text in texts:
                assert kind in [k for k, _ in T.faults(text)], (kind, text)

    def test_the_patterns_leave_good_text_alone(self):
        for text in ["x + 1 = 3", "a 10% tax", "21x and 11y", "1/2x", "x₁ − x₂", "1s² 2s²", "Text 1 calls this wrong", "the 21st, 22nd, 11th, 12th and 13th",
                     "an 8% tax", "1 year", "3 − 4", "(x − 0.5)", "f(0) − 0.25 = 0", "x = 1 or x = 2", "codons GAG GAG", "from 0 to 1 miles ahead"[:11],
                     "y = −x", "2.1 meters", "1,001 people", "0.1 grams", "−3·(−1)", "a 7 kg box", "He had had enough", "10 − 0.5x"]:
            assert not T.faults(text), (text, T.faults(text))


class DrawTests(unittest.TestCase):
    """Fresh questions of every family of every exam, and every lesson's teaching card."""

    def test_no_family_makes_a_slip(self):
        failed = []
        found = T.sweep(T.drawn(12, failed=failed))
        self.assertEqual(failed, [], "families that cannot be built")
        self.assertEqual([hit for hit in found if hit[1] not in ELSEWHERE], [])

    def test_no_lesson_makes_a_slip(self):
        from content_gen import hard_lessons, teaching_psat, teaching_suite
        from content_gen.exam_plans import PLANS
        from generate_content import load_teaching
        cards = [{"lesson_id": skill, **card} for skill, card in load_teaching().items()]
        cards += [{"lesson_id": f"{exam}/{skill}", **card} for exam, own in teaching_psat.CARDS.items() for skill, card in own.items()]
        cards += [{"lesson_id": f"{exam}/{skill}", "screens": screens} for exam in PLANS for skill, screens in hard_lessons.load(exam).items()]
        cards += [{"lesson_id": f"{exam}/{skill}", **card} for exam in ("sat", "psat", "psat89") for skill, card in teaching_suite.cards(exam).items()]
        cards += [{"lesson_id": f"{exam}/{skill}", "screens": screens} for exam in ("sat", "psat", "psat89") for skill, screens in teaching_suite.hard(exam).items()]
        self.assertEqual(T.sweep(cards), [])



class MinusSignTests(unittest.TestCase):
    def test_a_negative_number_has_a_true_minus(self):
        for before, after in (("-7", "−7"), ("$-1", "−$1"), ("-$3", "−$3"), ("(-3, -5/2)", "(−3, −5/2)"), ("x = -.5", "x = −.5"),
                              ("-√2", "−√2"), ("-3.87 to 20.27", "−3.87 to 20.27")):
            self.assertEqual(U.true_minus(before), after)

    def test_ranges_words_and_programs_are_left_alone(self):
        for text in ("1914-18", "a 5-4 vote", "well-known", "pages 10-12", "COVID-19", "F-15", "− 3"):
            self.assertEqual(U.true_minus(text), text)
        program = {"type": "code", "text": "x ← -1"}
        self.assertEqual(U.true_minus(program), program)

    def test_no_built_question_uses_a_hyphen_for_a_minus(self):
        for path in sorted((ROOT / "content" / "exams").glob("*/questions/**/*.json")):
            if "/apcsp/" in path.as_posix():
                continue
            for q in json.loads(path.read_text()):
                for c in q.get("choices") or []:
                    self.assertEqual(U.true_minus(c["text"]), c["text"], q["question_id"])


if __name__ == "__main__":
    unittest.main()
