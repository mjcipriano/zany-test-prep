"""The answer-key audit is a CI gate, so it must neither cry wolf nor go blind.

* The notation that used to raise false alarms is read, and a wrong figure in each
  of those forms is caught (``FORMS``: wording taken from the bank).
* The same with real questions from the shipped bundles: every figure an
  explanation claims is moved by one unit in its last place, and keys are moved or
  swapped with a wrong answer; the audit has to notice.
* A floor under the share of claims it can read, so that a change that makes the
  reader skip more than before fails here.
"""
from __future__ import annotations

import io
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from tools.tests import helpers  # noqa: F401  (sets sys.path)
from audit import automated_checks as ac
from audit import claims, prose, solvers

ROOT = Path(__file__).resolve().parents[2]
MATH_EXAMS = ("psat89", "apprecalc", "apcalcab", "apcalcbc", "apstats", "apphysics1", "apchem",
              "apbio", "apes")
_BUNDLES = {}


def bundle(exam):
    if exam not in _BUNDLES:
        _BUNDLES[exam] = ac.load_questions(exam)
    return _BUNDLES[exam]


def verdicts(text, prompt="", given=""):
    """The verdicts of the claims in ``text`` that could be worked out."""
    judged, _ = claims.judge_text(text, claims.context(prompt, given))
    return [ok for _, ok in judged if ok is not None]


def failures(q):
    """Names of the checks that object to ``q`` (warnings left out)."""
    return [name for name, r in ac.run_checks(q).items()
            if name not in ac.WARN_CHECKS and r not in (ac.PASS, ac.SKIP)]


# (what the form is, prompt, true text, text with one wrong figure)
FORMS = [
    ("value of a function after an integral", "",
     "f(3) = f(0) + the integral of f′ from 0 to 3 = 5 + (−36) = −31.",
     "f(3) = f(0) + the integral of f′ from 0 to 3 = 5 + (−36) = −30."),
    ("the integral of a function the prompt gives", "If f′(x) = −6x − 3 and f(0) = 5, what is f(3)?",
     "f(3) = f(0) + the integral of f′ from 0 to 3 = 5 + (−36) = −31.",
     "f(3) = f(0) + the integral of f′ from 0 to 3 = 5 + (−35) = −30."),
    ("second derivative at a point", "If f(x) = 3x³ − x² + 5x − 3, what is f″(1)?",
     "f′(x) = 9x² − 2x + 5 and f″(x) = 18x − 2, so f″(1) = 16.",
     "f′(x) = 9x² − 2x + 5 and f″(x) = 18x − 2, so f″(1) = 18."),
    ("derivative as a rule", "If f(x) = 3x³ − x² + 5x − 3, what is f″(1)?",
     "f′(x) = 9x² − 2x + 5.", "f′(x) = 9x² − 2x + 4."),
    ("candidates for an extreme value", "Let f(x) = 2x³ − 15x² + 24x + 5 on [0, 6].",
     "Candidates: f(0) = 5, f(1) = 16, f(4) = −11, f(6) = 41.",
     "Candidates: f(0) = 5, f(1) = 16, f(4) = −12, f(6) = 41."),
    ("point notation f″(3) = 2·3 = 6", "",
     "The polynomial gives f′(3) = 5 and f″(3) = 2·3 = 6. So g″(3) = 10 + 3·6 = 28.",
     "The polynomial gives f′(3) = 5 and f″(3) = 2·3 = 6. So g″(3) = 10 + 3·6 = 27."),
    ("∫ with limits in words", "", "V = ∫ 9x² dx from 0 to 3 = 9·3³/3 = 81.",
     "V = ∫ 9x² dx from 0 to 3 = 9·3³/2 = 121.5."),
    ("∫ after a term", "", "y(1) = 5 + ∫(4t + 4) dt from 0 to 1 = 11.",
     "y(1) = 5 + ∫(4t + 4) dt from 0 to 1 = 13."),
    ("∫ … = 11 with a constant to its left", "", "Length = ∫ 10t dt from 0 to 5 = 5(5)² = 125.",
     "Length = ∫ 10t dt from 0 to 5 = 5(4)² = 80."),
    ("π∫ f² dx = π∫ g dx from a to b", "", "Disks: V = π∫ (√x)² dx = π∫ x dx from 0 to 8 = 32π.",
     "Disks: V = π∫ (√x)² dx = π∫ x dx from 0 to 8 = 64π."),
    ("π·integral of (3x)²", "", "V = π·integral of (3x)² from 0 to 3 = π·9·27/3 = 81π.",
     "V = π·integral of (3x)² from 0 to 3 = π·9·27/2 = 243π/2."),
    ("polar area", "", "(1/2)∫9sin²(2θ) dθ from 0 to π/2 = (1/2)(9)(π/4) = 9π/8.",
     "(1/2)∫9sin²(2θ) dθ from 0 to π/2 = (1/2)(9)(π/2) = 9π/4."),
    ("antiderivative in brackets", "", "It is (1/6)·[2t² + 7t] from 0 to 6 = 19.",
     "It is (1/6)·[2t² + 7t] from 0 to 6 = 18."),
    ("antiderivative without brackets", "",
     "The length is ∫ √(1 + x) dx = (2/3)(1 + x)^(3/2) from 3 to 15 = 112/3.",
     "The length is ∫ √(1 + x) dx = (2/3)(1 + x)^(3/2) from 3 to 15 = 113/3."),
    ("product with a variable: x(x² + 3)²", "",
     "It is ∫ 2x(x² + 3)² dx from 0 to 2 = 316/3.", "It is ∫ 2x(x² + 3)² dx from 0 to 2 = 317/3."),
    ("chained equality", "", "(33/3) + 1 = 11 + 1 = 12.", "(33/3) + 1 = 11 + 1 = 13."),
    ("from … to … between two sums", "", "From 61 − 9 = 52 to 61 + 9 = 70.", "From 61 − 9 = 52 to 61 + 9 = 71."),
    ("ratio", "", "The moles are in the ratio 6 : 6 = 1 : 1.", "The moles are in the ratio 6 : 6 = 1 : 2."),
    ("ratio of three", "", "Write 5:3 = 10:6 and 2:5 = 6:15.", "Write 5:3 = 10:6 and 2:5 = 6:16."),
    ("a rounded mass before a bracket", "", "36 before, 1² + 2.33(3)² = 22 after.",
     "36 before, 1² + 2.33(3)² = 23 after."),
    ("a third shown as 3.33", "", "X and Y: 18 × 3.33 = 60 million years.", "X and Y: 18 × 3.33 = 61 million years."),
    ("fraction of π", "", "Semicircle ½π·5² = 25π/2.", "Semicircle ½π·5² = 25/2π."),
    ("π ÷ 2π", "", "The coefficient is π ÷ 2π = 0.5.", "The coefficient is π ÷ 2π = 0.6."),
    ("π ÷ π/2", "", "The coefficient is π ÷ π/2 = 2.", "The coefficient is π ÷ π/2 = 1."),
    ("2π/2π", "", "The coefficient of x is 2π/2π = 1.", "The coefficient of x is 2π/2π = 2."),
    ("percent after a division", "", "50 ÷ 120 = 42%.", "50 ÷ 120 = 41%."),
    ("percent sign as a label", "", "33/69 × 100 ≈ 48%.", "33/69 × 100 ≈ 47%."),
    ("whole number for one that never ends", "", "(33 + 8) ÷ 59 × 100 = 69 dependents.",
     "(33 + 8) ÷ 59 × 100 = 70 dependents."),
    ("large quotient, rounded", "", "7,600 ÷ 0.67 = 11,343 kg.", "7,600 ÷ 0.67 = 11,344 kg."),
    ("fall told as a decrease", "", "(29 − 120) ÷ 120 × 100 ≈ 76% decrease.", "(29 − 120) ÷ 120 × 100 ≈ 75% decrease."),
    ("minus sign lost", "", "(213 − 312) ÷ (60 − 50) ≈ −9.9 counts/min per min.",
     "(213 − 312) ÷ (60 − 50) ≈ 9.9 counts/min per min."),
    ("units on both sides", "", "Its torque is (40 N)(3 m) = 120 N·m.", "Its torque is (40 N)(3 m) = 130 N·m."),
    ("change of units", "", "(36)(4.2)(50) = 7560 J = 7.56 kJ.", "(36)(4.2)(50) = 7560 J = 75.6 kJ."),
    ("units that cancel", "", "T = 13000 J ÷ 50 J/K = 260 K.", "T = 13000 J ÷ 50 J/K = 250 K."),
    ("hours and minutes", "", "3 h 30 min = 210 minutes.", "3 h 30 min = 200 minutes."),
    ("radians and degrees", "", "7π/6 = 210°.", "7π/6 = 200°."),
    ("scientific notation", "", "[M] = 2.0 × 10⁻¹¹ ÷ 2.5 × 10⁻⁶ = 8 × 10⁻⁶ M.",
     "[M] = 2.0 × 10⁻¹¹ ÷ 2.5 × 10⁻⁶ = 8 × 10⁻⁷ M."),
    ("choose", "", "C(5,4)(0.6)^4(0.4)^1 = 5 × 0.05184 = 0.2592.", "C(5,4)(0.6)^4(0.4)^1 = 4 × 0.05184 = 0.20736."),
    ("derivative of an expression", "", "d/dx (3x + 1)⁴ = 4(3x + 1)³·3 = 12(3x + 1)³.",
     "d/dx (3x + 1)⁴ = 4(3x + 1)³·3 = 9(3x + 1)³."),
    ("antiderivative", "", "So ∫ 5/x dx = 5 ln x + C.", "So ∫ x² dx = x³/2 + C."),
    ("sine of a multiple of π", "", "sin 5π/6 = 1/2 and cos(π/6) = √3/2.", "sin 5π/6 = √3/2 and cos(π/6) = √3/2."),
    ("logarithms side by side", "", "x = log 20 / log 3 ≈ 2.73.", "x = log 20 / log 3 ≈ 2.74."),
    ("a logarithm the question gives", "If log 7 ≈ 0.85, what is log 16807?", "log 16807 = 5·log 7 ≈ 4.25.",
     "log 16807 = 5·log 7 ≈ 4.35."),
    ("interval", "", "0.60 ± 1.96(0.0245) = 0.552 to 0.648.", "0.60 ± 1.96(0.0245) = 0.552 to 0.658."),
    ("two intervals", "", "0.40 ± 1.96(0.040) = 0.40 ± 0.078.", "0.40 ± 1.96(0.040) = 0.40 ± 0.087."),
    ("complex numbers", "", "Since i² = −1, (2 + 3i)(1 − i) = 2 − 2i + 3i − 3i² = 5 + i.",
     "Since i² = −1, (2 + 3i)(1 − i) = 2 − 2i + 3i − 3i² = −1 + i."),
    ("things counted", "", "40 buses × 30,000 miles = 1,200,000 miles.", "40 buses × 30,000 miles = 120,000 miles."),
    ("rounded terms after ≈", "", "log 6 = log 2 + log 3 ≈ 0.30 + 0.48.", "log 6 = log 2 + log 3 ≈ 0.30 + 0.58."),
    ("remainder", "", "17 MOD 5 = 2.", "17 MOD 5 = 3."),
]


class FormsTest(unittest.TestCase):
    def test_true_text_passes_and_a_wrong_figure_is_caught(self):
        for name, prompt, good, bad in FORMS:
            with self.subTest(form=name):
                got = verdicts(good, prompt)
                self.assertTrue(got, "nothing was read")
                self.assertNotIn(False, got)
                self.assertIn(False, verdicts(bad, prompt))

    def test_text_that_only_looks_like_arithmetic_is_left_alone(self):
        for text in ("f(3) = 5 at the filled dot.", "The limits from 3 to 15 = the ends of the arc.",
                     "The speed at t = 2 ≈ 2.27.", "log₂ 8 = 3 and half of 68% = 34%.",
                     "x − 2 = −18, so 2x + 16 = 48", "17 = 5·3 + 2 remainder", "1 yd = 3 paces",
                     "6 is the least 11 = 5 + 6 allows", "(V⁻¹)′(50) = 0.25", "The LCM of 6 and 8 = 24.",
                     "Haul 1 ton 150 km = $375.", "The sum of 20 terms = 20(5 + 81)/2.", "x² + xy + 2y² = 28", "W = Fd cos θ = 60 J", "f(t) = a·b^t"):
            with self.subTest(text=text):
                self.assertNotIn(False, verdicts(text))
        # a template for a kind of function is not a claim about the function in the prompt
        self.assertNotIn(False, verdicts("The model is f(t) = a·b^t.", "f(t) = 1500(0.9)^t"))

    def test_functions_defined_in_pieces_are_not_used(self):
        prompt = "Let f(x) = x + 1 for x < 3 and f(x) = 4x − 6 for x ≥ 3."
        self.assertEqual(verdicts("f(5) = 14.", prompt), [])


class RoundingTest(unittest.TestCase):
    def assertVerdict(self, text, want, **kw):
        self.assertEqual(verdicts(text, **kw), [want], text)

    def test_the_printed_figure_is_the_correct_rounding(self):
        self.assertVerdict("263 ÷ 9 = 29.22", True)
        self.assertVerdict("263 ÷ 9 = 29.23", False)
        self.assertVerdict("2 ÷ 3 = 0.66", False)          # cut off, not rounded
        self.assertVerdict("0.0001 ÷ 2 = 0.00006", False)  # small figures are not all "0"

    def test_a_whole_number_may_not_replace_a_figure_that_ends(self):
        self.assertVerdict("2480·0.03·6 = 446", False)     # 446.4
        self.assertVerdict("2480·0.03·6 ≈ 446", True)
        self.assertVerdict("0.2 mol × 178 kJ/mol = 36 kJ", False)

    def test_a_rounded_input_counts_only_within_its_own_rounding(self):
        self.assertVerdict("18 × 3.33 = 60", True)
        self.assertVerdict("18 × 3.33 = 60", False, prompt="Each part has a mass of 3.33 g.")
        self.assertVerdict("18 × 3.3 = 60", False)
        self.assertVerdict("(2.011)(0.857) = 1.724", True)     # 0.857 is 6/7
        self.assertVerdict("(2.011)(0.857) = 1.725", False)
        # a figure the text itself has rounded stands for the exact value behind it
        self.assertEqual(verdicts("0.60 ÷ 27.0 = 0.0222, and 3 × 0.0222 = 0.0667."), [True, True])
        self.assertEqual(verdicts("0.60 ÷ 27.0 = 0.0222, and 3 × 0.0222 = 0.0668."), [True, False])


class SolvedEquationsTest(unittest.TestCase):
    def solved(self, text, prompt=""):
        return [ok for _, ok in claims.solutions(claims.read_claims(text)[0], claims.read_claims(prompt)[0],
                                                 claims.context(prompt))]

    def test_a_stated_solution_must_solve_the_equations(self):
        self.assertEqual(self.solved("6x + 1 = 25: 6x = 24, so x = 4."), [True, True])
        self.assertEqual(set(self.solved("6x + 1 = 25: 6x = 24, so x = 5.")), {False})
        self.assertEqual(self.solved("So x = 8.", "In the equation 3x + 26 = 50, what is x?"), [True])
        self.assertEqual(self.solved("So x = 9.", "In the equation 3x + 26 = 50, what is x?")[:1], [False])
        self.assertEqual(self.solved("x + y = 34 and x − y = 28, so x = 31 and y = 3."), [True, True])
        self.assertEqual(self.solved("w(w + 5) = 84, so w = 7."), [True])
        self.assertEqual(self.solved("w(w + 5) = 85, so w = 7.")[:1], [False])
        # with two roots stated, a wrong one does not hide behind the right one
        self.assertEqual(self.solved("(x − 4)(x − 3) = 0: x = 4 or x = 2."), [True, False])
        self.assertEqual(self.solved("The case x − 23 = 4x − 32 gives x = 3."), [True])
        # the garbled signs this check found in the SAT, PSAT and ACT banks
        garbled = "x² − −2x + 8 = 0 factors as (x − 2)(x + 4) = 0, leaving x = −4."
        self.assertEqual(self.solved(garbled), [False, True])
        self.assertEqual(self.solved("x² + 2x − 8 = 0 factors as (x − 2)(x + 4) = 0, leaving x = −4."), [True, True])

    def test_a_rounded_solution(self):
        self.assertEqual(self.solved("47.5 = ½(5 + 6)v², so v = 2.9."), [True])
        self.assertEqual(self.solved("47.5 = ½(5 + 6)v², so v = 3.1.")[:1], [False])

    def test_a_solution_after_gives(self):
        self.assertEqual(self.solved("20 = 5v², so v = 2. With a light pulley, 20 = 4v² gives 2.2 m/s."), [True, True])
        self.assertEqual(self.solved("20 = 5v², so v = 2. With a light pulley, 20 = 4v² gives 2.5 m/s."), [True, False])

    def test_an_equation_said_to_have_no_solution(self):
        self.assertEqual(self.solved("eˣ = 4 or eˣ = −3. But eˣ = −3 has no solution, so x = ln 4."), [True])

    def test_letters_without_a_value_are_left_alone(self):
        self.assertEqual(self.solved("y = 2x + 1 and x² = 9."), [])


class CalculusSolverTest(unittest.TestCase):
    def grade(self, prompt, texts, key):
        q = {"question_id": "t", "question_type": "multiple_choice", "prompt": prompt, "correct_choice": key,
             "choices": [{"id": "ABCD"[i], "text": t, "rationale": ""} for i, t in enumerate(texts)]}
        return ac.check_resolve(q)

    def assertSolves(self, prompt, texts, key):
        self.assertEqual(self.grade(prompt, texts, key), ac.PASS, prompt)
        for other in "ABCD"[:len(texts)]:
            if other != key:
                self.assertNotIn(self.grade(prompt, texts, other), (ac.PASS, ac.SKIP), prompt)

    def test_extreme_value_on_a_closed_interval(self):
        cubic = "What is the absolute maximum value of f(x) = 2x³ − 15x² + 24x + 5 on the closed interval [0, {}]?"
        self.assertSolves(cubic.format(6), ["41", "−11", "16", "5"], "A")     # at an endpoint
        self.assertSolves(cubic.format(5), ["41", "−11", "16", "5"], "C")     # at a critical point
        self.assertSolves(cubic.format(6).replace("maximum", "minimum"), ["41", "−11", "16", "5"], "B")
        self.assertSolves("What is the absolute maximum value of f(x) = x·e^(−x) on the interval [0, 3]?",
                          ["1", "e⁻¹", "0", "3e⁻³"], "B")

    def test_other_stems(self):
        self.assertSolves("If f(x) = (3x + 1)², what is f′(1)?", ["24", "8", "16"], "A")
        self.assertSolves("If f′(x) = −6x − 3 and f(0) = 5, what is f(3)?", ["-16", "-36", "-31", "41"], "C")
        self.assertSolves("What is the value of the integral of 2x(x² + 3)² from x = 0 to x = 2?",
                          ["64/3", "316/3", "196"], "B")
        self.assertSolves("What is the average value of f(x) = 2x − 4 on the interval [0, 4]?", ["0", "2", "−4"], "A")
        self.assertSolves("What is the limit of (e^(2x) − 1 − 2x) / (4x²) as x approaches 0?", ["0", "1/2", "1"], "B")
        self.assertSolves("What is the limit of √(36x² + 5) / (2x − 3) as x approaches −∞?", ["3", "−3", "18"], "B")
        self.assertSolves("What is the area of the region enclosed by y = 4x and y = x²?", ["32/3", "32", "64/3"], "A")

    def test_a_vertex_is_not_taken_from_a_cubic(self):
        q = {"prompt": "What is the maximum value of f(x) = −x³ + 3x² + 2?", "choices": []}
        self.assertIsNone(solvers.solve_function(q))


class TypedAnswerTest(unittest.TestCase):
    def item(self, prompt, accepted, mistakes=()):
        return {"question_id": "t", "question_type": "student_produced", "prompt": prompt,
                "tags": ["several-answers"], "explanation": "Either one is a correct answer.",
                "answer": {"type": "numeric", "value": int(accepted[0]), "accepted": accepted,
                           "mistakes": [{"value": v, "note": n} for v, n in mistakes]}}

    def test_all_of_several_answers_are_accepted_and_no_other(self):
        roots = "What is one solution to the equation (x + 2)(x − 9) = 0?"
        whole = "What is one integer value of x that satisfies both x > −7 and x < −4?"
        for prompt, right, wrong in ((roots, ["-2", "9"], (["-2"], ["-2", "8"], ["9", "-2", "2"])),
                                     (whole, ["-6", "-5"], (["-6"], ["-6", "-5", "-4"]))):
            self.assertEqual(ac.check_resolve(self.item(prompt, right)), ac.PASS)
            for accepted in wrong:
                self.assertIn("right are", ac.check_resolve(self.item(prompt, accepted)))

    def test_a_multiple_of_pi_asked_for_by_its_factor(self):
        q = {**self.item("Its area can be written as kπ. What is the value of k?", ["64"]), "tags": []}
        self.assertEqual(ac.check_verification({**q, "answer_verification": "64π"}), ac.PASS)
        self.assertIn("but key", ac.check_verification({**q, "answer_verification": "32π"}))

    def test_a_mistake_is_not_an_answer_and_its_note_is_read(self):
        q = self.item("What is one solution to the equation (x + 2)(x − 9) = 0?", ["-2", "9"], [(9, "Try again.")])
        self.assertIn("mistake", ac.check_structure(q))
        q = self.item("What is one solution to the equation (x + 2)(x − 9) = 0?", ["-2", "9"], [(18, "2 · 9 = 19.")])
        self.assertEqual(failures(q), ["arithmetic"])


# The families that raised false alarms before the reader was rewritten, by the bundle
# they are in. Their real items must pass, and must fail with a wrong figure.
ALARM_FAMILIES = {
    "apcalcab": ["in_initial", "ia_cross_section", "ia_volume", "ia_motion", "aa_extrema", "ch_higher",
                 "shape_parameters"],
    "apcalcbc": ["in_initial", "ia_cross_section", "ia_volume", "pp_position", "pp_polar_area", "bi_arc_length",
                 "ia_motion", "ch_higher", "aa_extrema", "average_backward", "parts_table", "shape_parameters",
                 "taylor_center"],
    "apprecalc": ["pg_sinusoid", "pg_tangent"],
    "apbio": ["animal_budget", "clock"],
    "apes": ["ed_age"],
    "apchem": ["ratio_curve"],
    "apphysics1": ["bounce_back"],
}
_FIG = re.compile(r"[−-]?\d[\d,]*(?:\.\d+)?")


def last_place(fig: str) -> str:
    """The figure, one unit larger in its last printed place."""
    sign, digits = (fig[0], fig[1:]) if fig[0] in "−-" else ("", fig)
    digits = digits.replace(",", "")
    places = len(digits.split(".")[1]) if "." in digits else 0
    n = str(int(digits.replace(".", "")) + 1).rjust(places + 1, "0")
    return sign + (n[:-places] + "." + n[-places:] if places else n)


def corrupted(q):
    """(claim, q with that claim's result one unit off) for each claim in the
    explanation that ends in a plain figure and holds."""
    text = (q.get("explanation") or "").replace("$", "")
    for where, c, ok in ac.work(q).judged:
        m = _FIG.match(c.rhs)
        if where != "explanation" or ok is not True or not m:
            continue
        at = c.end - len(c.rhs)
        if text[at:c.end] != c.rhs:
            continue
        yield c, {**q, "explanation": text[:at] + last_place(m.group(0)) + c.rhs[m.end():] + text[c.end:]}


class RealItemsTest(unittest.TestCase):
    """Corrupt real questions and see that the audit objects."""

    def test_the_families_that_raised_false_alarms(self):
        for exam, names in ALARM_FAMILIES.items():
            for name in names:
                items = [q for q in bundle(exam) if ac.family(q) == name][:6]
                with self.subTest(exam=exam, family=name):
                    self.assertTrue(items, "the family has gone: take it off the list")
                    tried = 0
                    for q in items:
                        self.assertEqual(failures(q), [], q["question_id"])
                        for c, bad in corrupted(q):
                            tried += 1
                            self.assertTrue(failures(bad), f"{q['question_id']}: {c.lhs} = {c.rhs}")
                        for other in q.get("choices") or []:
                            if other["id"] != q["correct_choice"]:
                                self.assertTrue(failures({**q, "correct_choice": other["id"]}), q["question_id"])
                    if name not in ("pg_sinusoid", "aa_extrema", "ratio_curve", "shape_parameters"):
                        self.assertGreater(tried, 0, "no figure of this family is checked")

    def test_one_unit_in_the_last_place_is_caught(self):
        rng = random.Random(20261227)
        for exam in MATH_EXAMS:
            tried = missed = 0
            examples = []
            for q in rng.sample(bundle(exam), min(200, len(bundle(exam)))):
                for c, bad in corrupted(q):
                    tried += 1
                    if not failures(bad):
                        missed += 1
                        examples.append(f"{q['question_id']}: {c.lhs} {c.rel} {c.rhs}")
            with self.subTest(exam=exam):
                self.assertGreater(tried, 15)
                # What is left: ties (3.125 is 3.12 or 3.13) and changes that keep the
                # claim true ("f(0) = 5(0) + 3" with a 6).
                self.assertLessEqual(missed, max(2, 0.02 * tried), examples[:10])

    def test_a_moved_key_is_caught(self):
        rng = random.Random(7)
        for exam in MATH_EXAMS:
            qs = [q for q in bundle(exam) if q.get("choices") and ac.keyed_value(q) is not None and not failures(q)]
            qs = rng.sample(qs, min(60, len(qs)))
            swapped = agreed = 0
            for q in qs:
                key = next(c for c in q["choices"] if c["id"] == q["correct_choice"])
                other = rng.choice([c for c in q["choices"] if c is not key])
                self.assertTrue(failures({**q, "correct_choice": other["id"]}), q["question_id"])
                texts = {key["id"]: other["text"], other["id"]: key["text"]}
                wrong = {**q, "choices": [{**c, "text": texts.get(c["id"], c["text"])} for c in q["choices"]]}
                swapped += bool(failures(wrong))
                # the generator got it wrong and says so everywhere but in its working
                agreed += bool(failures({**wrong, "answer_verification": other["text"]}))
            with self.subTest(exam=exam):
                self.assertGreaterEqual(swapped, 0.85 * len(qs))
                if exam in ("psat89", "apcalcab", "apcalcbc", "apstats"):
                    self.assertGreaterEqual(agreed, 0.65 * len(qs))

    def test_the_reader_has_not_gone_blind(self):
        # Share of the = and ≈ signs whose two sides are worked out. In December 2026 it
        # was .29, .18, .19, .17, .46, .20, .26, .55 and .73; the rest have a variable or
        # words in them. If new content changes the mix, look at what is skipped before
        # lowering a floor.
        floors = {"psat89": .26, "apprecalc": .16, "apcalcab": .165, "apcalcbc": .15, "apstats": .40,
                  "apphysics1": .175, "apchem": .23, "apbio": .47, "apes": .60}
        for exam, floor in floors.items():
            works = [ac.work(q) for q in bundle(exam)[::1 if len(bundle(exam)) < 1500 else 3]]
            signs = sum(w.signs for w in works)
            checked = sum(ok is not None for w in works for _, _, ok in w.judged)
            with self.subTest(exam=exam):
                self.assertGreaterEqual(checked, floor * signs, f"{checked} of {signs}")


class ProseTest(unittest.TestCase):
    """Teaching screens and free-response tasks."""

    LESSON = {"lesson_id": "x-easy", "teaching_card": {
        "title": "Heat (Easy)", "body": "Warming takes q = mcΔT.",
        "worked_example": "It takes (36)(4.2)(10) = 1,512 J.",
        "screens": [
            {"title": "Heat", "body": "Warming takes q = mcΔT.", "key_points": ["Slip: reading 2x = 6 as x = 6."]},
            {"title": "Worked example", "body": "Solve 3x + 4 = 19.",
             "worked_example": "1. 3x = 15.\n2. x = 5.\nCheck: 3(5) + 4 = 19."}]}}
    TASK = {"id": "tank", "title": "A Tank", "tips": ["12 ÷ 4 = 3 minutes is enough."],
            "stimulus": {"type": "passage", "text": "Water flows in at W(t) = 6t − 2 liters per minute."},
            "parts": [{"label": "A", "prompt": "Find W(3).", "answer": "W(3) = 16.",
                       "rubric": [{"points": 1, "text": "W(3) = 18 − 2 = 16."}]},
                      {"label": "B", "prompt": "Find the total for 0 ≤ t ≤ 3.",
                       "answer": "∫ (6t − 2) dt from 0 to 3 = 27 − 6 = 21."}]}

    def failures(self, lesson=None, task=None):
        out = prose.audit({"lessons": [lesson or self.LESSON], "free_response": [task or self.TASK]})
        return [f["where"] + ": " + f["message"] for kind in out.values() for f in kind["failures"]]

    def test_every_field_is_read(self):
        self.assertEqual(self.failures(), [])

        def broken(source, old, new):
            text = json.dumps(source, ensure_ascii=False)
            self.assertIn(old, text)
            return json.loads(text.replace(old, new, 1))

        for old, new, where in (("= 1,512 J", "= 1.5 kJ", "x-easy, card, worked_example"),
                                ("x = 5.", "x = 6.", "x-easy, screen 2 (Worked example), worked_example"),
                                ("3(5) + 4 = 19", "3(5) + 4 = 20", "x-easy, screen 2 (Worked example), worked_example")):
            found = self.failures(lesson=broken(self.LESSON, old, new))
            self.assertTrue(any(f.startswith(where) for f in found), (old, found))
        for old, new, where in (("W(3) = 16.", "W(3) = 15.", "tank (A Tank), part A answer"),
                                ("18 − 2 = 16", "18 − 2 = 15", "tank (A Tank), part A rubric 1 text"),
                                ("27 − 6 = 21", "27 − 9 = 18", "tank (A Tank), part B answer"),
                                ("12 ÷ 4 = 3", "12 ÷ 4 = 4", "tank (A Tank), tips")):
            found = self.failures(task=broken(self.TASK, old, new))
            self.assertTrue(any(f.startswith(where) for f in found), (old, found))

    def test_a_wrong_figure_in_the_real_texts_is_caught(self):
        for exam in ("psat89", "apcalcbc", "apchem", "apphysics1", "apstats"):
            tried = missed = 0
            whole = ac.load_bundle(exam)
            for p in [*prose.cards(whole), *prose.tasks(whole)][::2]:
                for field, text in p.texts:
                    plain = text.replace("$", "")
                    ctx = claims.context(p.setting, p.given)
                    if prose.check(p._replace(texts=((field, plain),)))[1]:
                        continue              # an error in the bundle is the gate's business
                    for c, ok in claims.judge_text(plain, ctx)[0]:
                        m = _FIG.match(c.rhs)
                        if ok is not True or not m or c.rel == "≈" and claims.printed(c.right) is None:
                            continue
                        tried += 1
                        bad = plain[:c.end - len(c.rhs)] + last_place(m.group(0)) + plain[c.end - len(c.rhs) + m.end():]
                        missed += not prose.check(p._replace(texts=((field, bad),)))[1]
            with self.subTest(exam=exam):
                self.assertGreater(tried, 8)
                self.assertLessEqual(missed, max(1, 0.05 * tried), f"{missed} of {tried}")


class GateTest(unittest.TestCase):
    """The command CI runs."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.clean = [q for q in bundle("apcalcab") if not failures(q)][:40]
        self.write(self.clean)

    def write(self, calculus, lessons=()):
        (self.dir / "exams.json").write_text(json.dumps({"enabled": ["apcalcab", "apes"]}), encoding="utf-8")
        for exam, qs in (("apcalcab", calculus), ("apes", bundle("apes")[:20])):
            (self.dir / f"{exam}.bundle.json").write_text(json.dumps({"questions": qs, "lessons": list(lessons)}),
                                                             encoding="utf-8")

    def run_main(self, *args):
        out = io.StringIO()
        with redirect_stdout(out):
            code = ac.main(["--bundle-dir", str(self.dir), *args])
        return code, out.getvalue()

    def run_process(self, *args):
        # as CI runs it; a test process may not start workers of its own
        return subprocess.run([sys.executable, str(ROOT / "tools/audit/automated_checks.py"), "--bundle-dir",
                               str(self.dir), *args], capture_output=True, text=True, encoding="utf-8",
                              env={**os.environ, "PYTHONIOENCODING": "utf-8"})

    def test_every_enabled_exam_is_the_default(self):
        self.assertEqual(ac.enabled_exams(),
                         tuple(json.loads((ROOT / "assets/content/exams.json").read_text())["enabled"]))
        code, out = self.run_main("--strict", "-j", "1")
        self.assertEqual(code, 0, out)
        self.assertIn("Audited 60 questions; 0 failed", out)

    def test_strict_fails_on_one_wrong_figure_and_processes_agree(self):
        i, bad = next((i, bad) for i, q in enumerate(self.clean) for _, bad in corrupted(q))
        self.write([bad if k == i else q for k, q in enumerate(self.clean)])
        code, one = self.run_main("--strict", "-j", "1")
        self.assertEqual(code, 1)
        self.assertIn(bad["question_id"], one)
        two = self.run_process("--strict", "-j", "2")
        self.assertEqual((two.returncode, two.stdout), (1, one), two.stderr)
        self.assertEqual(self.run_main("-j", "1")[0], 0)      # a report, without --strict

    def test_strict_fails_on_a_wrong_worked_example(self):
        lesson = json.loads(json.dumps(ProseTest.LESSON).replace("1,512 J", "1,521 J"))
        self.write(self.clean, [lesson])
        code, out = self.run_main("--strict", "-j", "1")
        self.assertEqual(code, 1)
        self.assertIn("[text] x-easy, card, worked_example: claims (36)(4.2)(10) = 1,521 J", out)

    def test_an_exam_split_over_processes_adds_up(self):
        parts = [ac._audit_part("apcalcab", self.dir, 3, k, 3) for k in range(3)]
        whole = ac._audit_part("apcalcab", self.dir, 3, 0, 1)
        self.assertEqual({k: sum(p[2][k] for p in parts) for k in ac.COUNTS}, whole[2])
        self.assertEqual(sum(f["checked"] for p in parts for f in p[1].values()), len(self.clean))


if __name__ == "__main__":
    unittest.main()
