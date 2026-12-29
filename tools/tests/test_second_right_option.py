"""No shipped question has two options that say the same in other words, the right one or two wrong ones.

The options are read from the bundles of every exam (tools/audit/twins.py). A question with two right
options marks a student wrong who is right, and the comparison of texts and single numbers in the
audit did not see "6 and 0" beside "0 and 6". Two equal wrong options rule each other out: 200 questions of
the ACT and the SAT suite had such a pair, most of them one system of equations written in two orders.

Run from the repo root:  python3 -m unittest tools.tests.test_second_right_option
"""
from __future__ import annotations

import unittest

from tools.tests import helpers  # noqa: F401  (sets the path)
import exam_files
from tools.audit import twins

SAME = [("0 and 6", "6 and 0"), ("x = 3 or x = 11", "x = 11 or x = 3"), ("(1, 2) and (−1, −2)", "(−1, −2) and (1, 2)"), ("2x + 3", "3 + 2x"),
        ("(x − 2)(x + 5)", "x² + 3x − 10"), ("y = 2x − 1", "2x − y = 1"), ("x > 3", "3 < x"), ("−2x > 6", "x < −3"), ("iron and copper", "copper and iron"),
        ("The mean and the range only", "The range and the mean only"), ("1/2 and 3", "3 and 0.5"), ("√8", "2√2"), ("0.5", "1/2"), ("1,250", "1250"),
        ("(2x + 10) / ((x + 3)(x + 7))", "2(x + 5) / ((x + 7)(x + 3))"), ("x ≤ −5 or x ≥ 5", "x ≥ 5 or x ≤ −5"), ("|x − 4| < 2", "|4 − x| < 2"), ("y = 2^4", "y = 4^2")]
DIFFERENT = [("0 and 6", "0 and 5"), ("0 and 6", "0 only"), ("x ≤ −5 or x ≥ 5", "x ≤ −5 and x ≥ 5"), ("|x + 10| < 8", "|x + 18| < 16"), ("x > 3", "x < 3"),
             ("x > 3", "x ≥ 3"), ("abaab", "ababa"), ("The mean and the range only", "The mean and the median only"), ("5 m/s and 0 m/s", "0 m/s and 0 m/s"),
             ("(e²⁷ − 1)/3", "e²⁷/3"), ("(e⁶⁴ − 1)/3", "e⁶⁴/3"), ("5^3 = 125", "3^5 = 125"), ("f(x) = 2x", "f(x) = 3x"), ("A is higher than B", "B is higher than A"),
             ("x = 3 only", "x = 3 and x = 11"), ("2 × 10⁻¹² M", "2 × 10⁻¹⁴ M"), ("log 2x", "log x"), ("R = 6 − x² and r = 6 − 2x", "R = 6 − 2x and r = 6 − x²"), ("D3G6D5", "D5G6D3"),
             ("P(0) = 0.15; P(1) = 0.85", "P(0) = 0.25; P(1) = 0.85"), ("g(x) = f(−x)", "g(x) = −f(x)")]


class TwinTests(unittest.TestCase):
    def test_what_counts_as_the_same_answer(self):
        for a, b in SAME:
            self.assertTrue(twins.same_answer(a, b) and twins.same_answer(b, a), (a, b))
        for a, b in DIFFERENT:
            self.assertFalse(twins.same_answer(a, b) or twins.same_answer(b, a), (a, b))

    def test_a_question_about_the_form_may_offer_an_equal_option(self):
        q = {"prompt": "Which is the completely factored form of 20x² − 36x?", "correct_choice": "A",
             "choices": [{"id": "A", "text": "4x(5x − 9)"}, {"id": "B", "text": "x(20x − 36)"}]}
        self.assertIsNone(twins.second_right(q))
        self.assertEqual(twins.second_right({**q, "prompt": "Which is equal to 20x² − 36x?"}), "x(20x − 36)")

    def test_an_order_that_is_asked_for_is_part_of_the_answer(self):
        q = {"correct_choice": "A", "choices": [{"id": "A", "text": "Alarm, resistance, exhaustion"}, {"id": "B", "text": "Alarm, exhaustion, resistance"}]}
        for prompt in ("In which order do the phases come?", "What are the phases called, in order?", "Which list names the phases in the same order?"):
            self.assertIsNone(twins.second_right({**q, "prompt": prompt}), prompt)
        for prompt in ("What are the phases called?", "Which phases must pass in order to recover?"):
            self.assertIsNotNone(twins.second_right({**q, "prompt": prompt}), prompt)

    def test_no_shipped_question_has_two_right_options(self):
        found = [f"{exam}: {q['question_id']}: {q['prompt'][-120:]!r} also {twin!r}" for exam in exam_files.names()
                 for q in exam_files.load(exam)["questions"] if (twin := twins.second_right(q)) is not None]
        self.assertEqual(found, [], f"{len(found)} questions with two right options")

    def test_two_wrong_options_may_not_be_equal_either(self):
        q = {"prompt": "Which system represents this situation?", "correct_choice": "A",
             "choices": [{"id": "A", "text": "p + h = 45; 5p + 18h = 394"}, {"id": "B", "text": "p + h = 394; 5p + 18h = 45"},
                         {"id": "C", "text": "5p + 18h = 45; p + h = 394"}, {"id": "D", "text": "p + h = 45; 18p + 5h = 394"}]}
        self.assertIsNone(twins.second_right(q))
        self.assertEqual(twins.equal_pair(q), ("p + h = 394; 5p + 18h = 45", "5p + 18h = 45; p + h = 394"))
        self.assertIsNone(twins.equal_pair({**q, "choices": q["choices"][:2] + q["choices"][3:]}))

    def test_no_shipped_question_has_two_equal_options(self):
        found = [f"{exam}: {q['question_id']}: {q['prompt'][-120:]!r}: {pair}" for exam in exam_files.names()
                 for q in exam_files.load(exam)["questions"] if (pair := twins.equal_pair(q)) is not None]
        self.assertEqual(found, [], f"{len(found)} questions with two equal options")


if __name__ == "__main__":
    unittest.main()
