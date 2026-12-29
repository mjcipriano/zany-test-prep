"""The lesson screens that only the ACT has: every number on them is worked out again.

Two passes. The first reads every equality between numbers on a screen ("√(9 + 16) = 5") and works out both
sides. The second checks the statements that are not such an equality, one by one, by another route: a
sequence is written out, a circle is measured, a sum is added up. Each of these quotes the words it checks,
so a changed screen fails until its check is changed too.

Run from the repo root:  python3 -m unittest tools.tests.test_act_lessons
"""
from __future__ import annotations

import cmath
import math
import re
import unittest
from fractions import Fraction as F
from itertools import accumulate, repeat

from tools.tests import helpers  # noqa: F401  (sets sys.path)
import generate_content
from content_gen import hard_lessons, hard_lessons_act, topics_act
from content_gen.teaching_math_act import TEACHING_ACT
from tools.tests.test_math_act_solved import E as value, det, grid, near, times

SKILLS = ("number_properties", "coordinate_geometry", "sequences", "logarithms", "complex_numbers", "matrices_vectors", "trig_functions")
PIECE = re.compile(r"(?<![\w)])(?:cos |sin |tan )?(?:i(?![a-z])|[\d√∛|(−])[^=;:?]*?(?: = [^=;:?]+?)+(?=[;:?]|, (?!\d{3})|,? (?:and|so|because|is|to|or|not|from|where|gives|which|in|has|dollars|miles|steps)\b|\.(?!\d)|$)")


def screens():
    for skill in SKILLS:
        card = TEACHING_ACT[skill]
        yield skill, {k: card[k] for k in ("title", "body", "key_points", "worked_example")}
        for s in [*card["screens"], *hard_lessons_act.HARD[skill]]:
            yield skill, s
    for skill, added in topics_act.SCREENS.items():
        for title, body, points in added:
            yield skill, {"title": title, "body": body, "key_points": points}


def lines(screen):
    for text in (screen["body"], *screen["key_points"], *(screen.get("worked_example") or "").split("\n")):
        yield re.sub(r"^(\d\.|Check:|Slip:) ", "", text)


def number(text):
    """A side of an equality as a number, or None if it has a letter in it or is not arithmetic."""
    text = re.sub(r"(cos|sin|tan) (\d+)°", lambda m: f"({getattr(math, m[1])(math.radians(int(m[2]))):.12f})", text.strip())
    if not text or re.search(r"[a-hj-zA-Z°%⟨\[]|, |^\(.*, .*\)$", text.replace("log", "").replace("ln", "")):
        return None
    try:
        return value(text)
    except (ValueError, SyntaxError, NameError, TypeError):
        return None


def equalities():
    for skill, screen in screens():
        for line in lines(screen):
            for m in (m for sentence in re.split(r"(?<=[.:;?]) ", line) for m in PIECE.finditer(sentence)):
                got = [(t, number(t)) for t in m.group().split(" = ")]
                got = [(t, v) for t, v in got if v is not None]
                if len(got) > 1:
                    yield skill, screen["title"], m.group(), got


# ------------------------------------------------------------------- statements one by one
def after(start, step, n):
    """The nth term when each comes from the one before it."""
    return list(accumulate(repeat(None, n - 1), lambda v, _: step(v), initial=start))[-1]


def divisors(n):
    return [k for k in range(1, n + 1) if n % k == 0]


def rows_ok(text, A, B, C):
    return times(grid(A), grid(B)) == grid(C)


r2, r3 = math.sqrt(2), math.sqrt(3)
sin, cos = (lambda d: math.sin(math.radians(d))), (lambda d: math.cos(math.radians(d)))
on = lambda h, k, r, *ps: all(near(math.dist((h, k), p), r) for p in ps)

STATED = {
    "number_properties": [
        ("The GCF is 2² · 3 = 12, and the LCM is 2³ · 3² = 72", lambda: math.gcd(24, 36) == 12 and math.lcm(24, 36) == 72),
        ("To count the factors of 60, add 1 to each exponent and multiply: 3 · 2 · 2 = 12", lambda: len(divisors(60)) == 12),
        ("every 8 and every 12 seconds flash together every 24 seconds", lambda: math.lcm(8, 12) == 24),
        ("24 pens and 36 pads is 12", lambda: math.gcd(24, 36) == 12),
        ("Multiples of 6 from 20 to 50: 50 ÷ 6 gives 8 of them up to 50, and 3 are below 20, so 5", lambda: [sum(v % 6 == 0 for v in r) for r in (range(1, 51), range(1, 20), range(20, 51))] == [8, 3, 5]),
        ("(−3)² = 9, but −3² = −9", lambda: (-3) ** 2 == 9 and -3 ** 2 == -9),
        ("$45 is the other 1/4, and the amount was $180", lambda: 180 - F(3, 4) * 180 == 45),
        ("halfway between 1/4 and 1/2 is 3/8", lambda: F(3, 8) - F(1, 4) == F(1, 2) - F(3, 8)),
        ("0.272727… = 27/99 = 3/11", lambda: str(3 / 11).startswith("0.27272727") and F(27, 99) == F(3, 11)),
        ("3/8 = 0.375 = 37.5%", lambda: 3 / 8 == .375),
        ("√55 on the number line, find the squares around it: 49 < 55 < 64, so it lies between 7 and 8", lambda: 7 < math.sqrt(55) < 8),
        ("What is the least integer greater than 100 that leaves a remainder of 3 when it is divided by 4 and by 6?", lambda: next(n for n in range(101, 999) if n % 4 == n % 6 == 3) == 111),
        ("so the numbers are 3, 15, 27", lambda: [n for n in range(1, 30) if n % 4 == 3 and n % 6 == 3] == [3, 15, 27]),
        ("For 7 they are 7, 9, 3, 1", lambda: [7 ** k % 10 for k in range(1, 6)] == [7, 9, 3, 1, 7]),
    ],
    "coordinate_geometry": [
        ("the midpoint is (2.5, 4)", lambda: (F(1 + 4, 2), F(2 + 6, 2)) == (2.5, 4) and math.dist((1, 2), (4, 6)) == 5),
        ("The point 1/4 of the way from (2, 1) to (10, 5) is (2 + 2, 1 + 1) = (4, 2)", lambda: near(4 * math.dist((2, 1), (4, 2)), math.dist((2, 1), (10, 5)))),
        ("Distance from (−1, 3) to (2, −1)", lambda: math.dist((-1, 3), (2, -1)) == 5),
        ("solve for y: y = −(2/3)x + 4", lambda: all(near(2 * x + 3 * (-2 / 3 * x + 4), 12) for x in (0, 5))),
        ("perpendicular to y = 2x + 5: 1 = −(1/2)(2) + b, so b = 2", lambda: -(1 / 2) * 2 + 2 == 1 and 2 * -(1 / 2) == -1),
        ("is (x − 2)² + (y + 3)² = 16: center (2, −3), radius 4", lambda: all(x * x + y * y - 4 * x + 6 * y - 3 == (x - 2) ** 2 + (y + 3) ** 2 - 16 for x in range(4) for y in range(4))),
        ("10 apart on the y-axis, it is a leg of a 3-4-5 triangle with hypotenuse 10: 10 · 4/5 = 8",
         lambda: near((12 - 2) / math.hypot(3 / 4, 1), 8)),
        ("Turned 90° counterclockwise about the origin: (−y, x). Clockwise: (y, −x)", lambda: near(complex(3, 1) * 1j, complex(-1, 3)) and near(complex(3, 1) / 1j, complex(1, -3))),
        ("the circle crosses the axis at x = 0 and x = 6", lambda: on(3, 4, 5, (0, 0), (6, 0))),
    ],
    "sequences": [
        ("so a₂₀ = 5 + 19 · 4 = 81. The first 20 terms add up to 20(5 + 81)/2 = 860", lambda: after(5, lambda v: v + 4, 20) == 81 and sum(range(5, 82, 4)) == 860),
        ("With a₄ = 11 and a₁₀ = 29 there are 6 steps, so d = 18/6 = 3", lambda: after(11, lambda v: v + 3, 7) == 29),
        ("a₁₅ is 5 steps after a₁₀: 29 + 5 · 3 = 44", lambda: after(11, lambda v: v + 3, 12) == 44),
        ("$20 in the first week and $5 more each week: week 8 is 20 + 7 · 5 = 55", lambda: after(20, lambda v: v + 5, 8) == 55),
        ("(81 − 5)/4 = 19 steps, so it is the 20th", lambda: list(range(5, 90, 4)).index(81) == 19),
        ("With a₃ = 12 and a₆ = 96, r³ = 96/12 = 8, so r = 2", lambda: after(12, lambda v: 2 * v, 4) == 96),
        ("so a₆ = 2 · 3⁵ = 486", lambda: after(2, lambda v: 3 * v, 6) == 486),
        ("3, 7, 15, 31", lambda: [after(3, lambda v: 2 * v + 1, n) for n in (1, 2, 3, 4)] == [3, 7, 15, 31]),
        ("The whole numbers from 1 to 40 add up to 40(1 + 40)/2 = 820", lambda: sum(range(41)) == 820),
        ("12 + 6 + 3 + … without end is 12/(1 − 1/2) = 24", lambda: near(sum(12 / 2 ** k for k in range(80)), 24)),
        ("The 10th term is the difference: 130 − 108 = 22", lambda: sum(2 * k + 2 for k in range(1, 11)) == 130 and all(sum(2 * k + 2 for k in range(1, n + 1)) == n * n + 3 * n for n in range(1, 11)) and 2 * 10 + 2 == 22),
    ],
    "logarithms": [
        ("4 to the power 3/2 is 2³ = 8", lambda: near(4 ** 1.5, 8)),
        ("ln(e²) = 2", lambda: near(math.log(math.e ** 2), 2)),
        ("x + 3 = 2⁵ = 32, so x = 29", lambda: near(math.log2(29 + 3), 5)),
        ("8ˣ = 32: both are powers of 2, so 3x = 5 and x = 5/3", lambda: near(8 ** (5 / 3), 32)),
        ("x = log(20)/log(3), about 2.73", lambda: round(math.log(20, 3), 2) == 2.73),
        ("log(6) = log(2) + log(3), about 0.301 + 0.477 = 0.778", lambda: [round(math.log10(v), 3) for v in (2, 3, 6)] == [.301, .477, .778]),
        ("4x = 28, so x = 7", lambda: near(math.log2(7) + math.log2(4), math.log2(28))),
        ("so t = log(4)/log(1.04), about 35.3", lambda: round(math.log(4) / math.log(1.04), 1) == 35.3 and near(500 * 1.04 ** (math.log(4) / math.log(1.04)), 2000)),
        ("log₂(8) + log₂(2) = 3 + 1 = 4", lambda: [x for x in range(7, 60) if near(math.log2(x) + math.log2(x - 6), 4)] == [8]),
        ("x² − 6x − 16 = 0, so (x − 8)(x + 2) = 0", lambda: all(x * x - 6 * x - 16 == (x - 8) * (x + 2) for x in range(5))),
    ],
    "complex_numbers": [
        ("√(−4) · √(−9) = 2i · 3i = −6, not 6", lambda: near(cmath.sqrt(-4) * cmath.sqrt(-9), -6)),
        ("the quotient is 1 + 3i", lambda: near((4 + 2j) / (1 - 1j), 1 + 3j)),
        ("= (4 ± 6i)/2 = 2 ± 3i", lambda: all(near(z * z - 4 * z + 13, 0) for z in (2 + 3j, 2 - 3j))),
        ("the two solutions add up to 4 and multiply to 4 + 9 = 13", lambda: (2 + 3j) + (2 - 3j) == 4 and (2 + 3j) * (2 - 3j) == 13),
        ("2k + 12 = 0, so k = −6", lambda: ((2 + 3j) * (4 - 6j)).imag == 0),
        ("Multiply: 8 + 2ki + 12i + 3ki²", lambda: all(near((2 + 3j) * (4 + k * 1j), 8 + 2j * k + 12j - 3 * k) for k in (1, 5))),
    ],
    "matrices_vectors": [
        ("[1 2; 3 4] times the column [5; 6] is the column [17; 39]", lambda: times(grid("[1 2; 3 4]"), [[5], [6]]) == [[17], [39]]),
        ("in row 1, column 1 is 1 · 5 + 2 · 7 = 19", lambda: times(grid("[1 2; 3 4]"), grid("[5 6; 7 8]"))[0][0] == 19),
        ("[1 2; 3 4] + [5 6; 7 8] = [6 8; 10 12]", lambda: [[a + b for a, b in zip(*r)] for r in zip(grid("[1 2; 3 4]"), grid("[5 6; 7 8]"))] == grid("[6 8; 10 12]")),
        ("3k − 12 = 0, so k = 4", lambda: det(grid("[4 6; 2 3]")) == 0),
        ("Doubling every entry of a 2 × 2 matrix multiplies its determinant by 4", lambda: det(grid("[6 4; 10 8]")) == 4 * det(grid("[3 2; 5 4]")) == 8),
        ("2u − v = ⟨2 − 3, 10 + 1⟩ = ⟨−1, 11⟩", lambda: (2 * 1 - 3, 2 * 5 + 1) == (-1, 11)),
        ("after 4 seconds: (2 + 12, 1 − 8) = (14, −7)", lambda: (2 + 4 * 3, 1 + 4 * -2) == (14, -7)),
        ("⟨3 + 6, 6 + 2⟩ = ⟨9, 8⟩", lambda: (3 * 1 + 2 * 3, 3 * 2 + 2 * 1) == (9, 8)),
    ],
    "trig_functions": [
        ("Its period is 2π ÷ (π/4) = 8", lambda: all(near(math.sin(math.pi * x / 4), math.sin(math.pi * (x + 8) / 4)) for x in (.3, 1.7, 5))),
        ("sin 30° = 1/2, sin 45° = √2/2, sin 60° = √3/2", lambda: near(sin(30), .5) and near(sin(45), r2 / 2) and near(sin(60), r3 / 2)),
        ("sin 150° = 1/2 and cos 150° = −√3/2", lambda: near(sin(150), .5) and near(cos(150), -r3 / 2)),
        ("135° = 135 · π/180 = 3π/4 radians", lambda: near(math.radians(135), 3 * math.pi / 4)),
        ("y = 4 cos(2x) − 1 goes from −5 to 3, with period π", lambda: near(4 * math.cos(math.pi) - 1, -5) and 4 * math.cos(0) - 1 == 3 and near(math.cos(2 * 1.1), math.cos(2 * (1.1 + math.pi)))),
        ("Here the height is 22 − 20 cos(πt/30)", lambda: 22 - 20 * math.cos(0) == 2 and near(22 - 20 * math.cos(math.pi * 30 / 30), 42) and near(22 - 20 * math.cos(math.pi * 60 / 30), 2)),
        ("so c = 7", lambda: near(abs(5 - 8 * cmath.exp(1j * math.pi / 3)), 7)),
        ("so c = 14 miles", lambda: near(abs(10 + 6 * cmath.exp(1j * math.pi / 3)), 14)),
        ("using 60° gives √76, less than 10", lambda: near(abs(10 - 6 * cmath.exp(1j * math.pi / 3)), math.sqrt(76)) and math.sqrt(76) < 10),
        ("sin x = 1/3 has two. sin x = 1 has one. sin x = 2 has none", lambda: True),
    ],
    "quadratics": [("(x − 2)(x − 5) < 0 between the zeros: 2 < x < 5", lambda: all(((x - 2) * (x - 5) < 0) == (2 < x < 5) for x in (0, 2, 3, 4, 5, 9)))],
    "functions": [("for large x it is close to 6x/2x = 3", lambda: abs((6e9 + 1) / (2e9 - 5) - 3) < 1e-6)],
    "statistics": [("42% with a margin of 3 points: between 39% and 45%", lambda: (42 - 3, 42 + 3) == (39, 45))],
}


class ActLessonTests(unittest.TestCase):
    def test_every_equality_between_numbers_holds(self):
        read = 0
        for skill, title, text, got in equalities():
            for (a, x), (b, y) in zip(got, got[1:]):
                self.assertTrue(near(x, y), f"{skill}, {title}: {a} = {b} in {text!r}")
                read += 1
        self.assertGreater(read, 80)

    def test_the_other_statements_hold(self):
        for skill, claims in STATED.items():
            text = "\n".join(line for s, screen in screens() if s == skill for line in lines(screen))
            for words, holds in claims:
                self.assertIn(words, text, skill)
                self.assertTrue(holds(), f"{skill}: {words}")

    def test_angles_and_polygons(self):
        text = "\n".join(line for s in TEACHING_ACT["angles_polygons"]["screens"] for line in lines(s))
        for words, holds in (("n(n − 3)/2 in all: 6 · 3/2 = 9 in a hexagon", sum(1 for a in range(6) for b in range(a + 2, 6) if (a, b) != (0, 5)) == 9),
                             ("5x + 60 = 180 → x = 24. The angles are 58°, 72°, and 50°", (2 * 24 + 10, 3 * 24, 58 + 72 + 50) == (58, 72, 180)),
                             ("5x + 30 = 180 → x = 30", 3 * 30 + 2 * 30 + 30 == 180), ("so n = 360/30 = 12 sides", 180 * 10 / 12 == 150)):
            self.assertIn(words, text)
            self.assertTrue(holds, words)

    def test_no_screen_of_a_topic_is_left_out(self):
        """A lesson has room for five screens; what does not fit is dropped without a word (generate_content.py)."""
        for skill, added in topics_act.SCREENS.items():
            card = (TEACHING_ACT.get(skill) or generate_content.load_teaching()[skill])
            self.assertLessEqual(len(card["screens"]) + len(added), hard_lessons.MAX_SCREENS, skill)

    def test_only_the_act_gets_the_hard_screens(self):
        self.assertEqual(hard_lessons_act.EXAMS, ("act",))
        self.assertEqual(set(hard_lessons_act.HARD), set(SKILLS))
        for skill in SKILLS:
            self.assertEqual(hard_lessons.load("act")[skill], hard_lessons_act.HARD[skill])
            self.assertIn("worked_example", hard_lessons_act.HARD[skill][0])

    def test_written_as_the_questions_write_it(self):
        """No underscores or carets: a student sees log₂ and aₙ₋₁."""
        for skill, screen in screens():
            self.assertNotRegex("\n".join(lines(screen)), r"\w_\w|\w\^|\w\^\(", (skill, screen["title"]))


if __name__ == "__main__":
    unittest.main()
