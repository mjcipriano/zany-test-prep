"""Hard-tier teaching screens for the math skills that only the ACT has.

The format and the hook are in hard_lessons.py. Each screen says how to plan the questions of
hard_act.py in that skill and works one through in numbered steps; the numbers are worked out again in
tools/tests/test_act_lessons.py.
"""
from __future__ import annotations

from .hard_lessons import screen
from .hard_lessons_calc import steps

EXAMS = ("act",)            # sequences and logarithms are AP Precalculus skills too


HARD = {
    "number_properties": [
        screen("Hard questions: work with what is left over",
               "Most hard questions on integers come down to a remainder or to prime factors. Decide which one the question is "
               "about, and replace the large number by something small.",
               ["The remainder of n² + 1 depends only on the remainder of n. Put the remainder in for n.",
                "In a perfect square every prime has an even exponent. In a perfect cube every exponent is a multiple of 3.",
                "Last digits of powers repeat. For 7 they are 7, 9, 3, 1, and then 7 again.",
                "“Must be true” means for every number allowed. One number that fails is enough to cross out a choice."],
               steps("What is the least integer greater than 100 that leaves a remainder of 3 when it is divided by 4 and by 6?",
                     "1. Take the 3 away. What remains is a multiple of both 4 and 6.",
                     "2. The LCM of 4 and 6 is 12, so the numbers are 3, 15, 27, and so on: 12k + 3.",
                     "3. 12 · 8 + 3 = 99 is too small. The next one is 12 · 9 + 3 = 111.",
                     "Check: 111 = 4 · 27 + 3 and 111 = 6 · 18 + 3."))],
    "coordinate_geometry": [
        screen("Hard questions: draw first, then use one fact",
               "Sketch the points. Then look for the one fact that turns the picture into an equation: equal distances, a right "
               "angle, a shared midpoint, or a mirror image.",
               ["Equal distances: set the squares of the distances equal. The roots disappear.",
                "Shortest path from A to a line and on to B: reflect B in the line. The path becomes a straight segment.",
                "The diagonals of a parallelogram have the same midpoint.",
                "The radius, half a chord, and the distance from the center to the chord form a right triangle."],
               steps("A circle has center (3, 4) and radius 5. How long is the part of the x-axis that lies inside the circle?",
                     "1. The center is 4 units above the x-axis.",
                     "2. The radius to a crossing point is the hypotenuse of a right triangle with one leg 4.",
                     "3. The other leg, half of the chord, is √(25 − 16) = 3.",
                     "4. The whole chord is 2 · 3 = 6.",
                     "Check: the circle crosses the axis at x = 0 and x = 6."))],
    "sequences": [
        screen("Hard questions: go back to the terms",
               "If a formula does not fit, write out a few terms and use what the sequence is: equal differences, equal "
               "quotients, or a pattern that repeats.",
               ["A formula for the sum of the first n terms? One term is the sum up to it minus the sum before it.",
                "Three terms in a row are geometric when second/first = third/second. Cross-multiply.",
                "A pattern repeats every 6 terms? Divide the position by 6 and use the remainder.",
                "A ball that bounces travels every height twice, up and down, except the first."],
               steps("The sum of the first n terms of a sequence is n² + 3n. What is the 10th term?",
                     "1. The sum of the first 10 terms is 100 + 30 = 130.",
                     "2. The sum of the first 9 terms is 81 + 27 = 108.",
                     "3. The 10th term is the difference: 130 − 108 = 22.",
                     "Slip: 130 is the sum of ten terms, not the 10th term."))],
    "logarithms": [
        screen("Hard questions: one logarithm, then a power",
               "Bring everything into one logarithm with the rules, and rewrite the equation as a power. Then solve, and put each "
               "answer back in, because the input of a logarithm must be positive.",
               ["Logarithms with different bases: write the numbers themselves as powers. If log₂(x) = 3, then x = 2³.",
                "In terms of u and v: break the number into primes. 20 = 2 · 2 · 5.",
                "Two values on a scale: subtract them first. The constants cancel."],
               steps("Which value of x satisfies log₂(x) + log₂(x − 6) = 4?",
                     "1. One logarithm: log₂(x(x − 6)) = 4.",
                     "2. As a power: x(x − 6) = 2⁴ = 16.",
                     "3. x² − 6x − 16 = 0, so (x − 8)(x + 2) = 0.",
                     "4. x = −2 would need the logarithm of a negative number, so x = 8.",
                     "Check: log₂(8) + log₂(2) = 3 + 1 = 4."))],
    "complex_numbers": [
        screen("Hard questions: match the two parts",
               "One equation with complex numbers is two equations with real numbers: the real parts are equal, and the imaginary "
               "parts are equal. A number is real when its imaginary part is 0.",
               ["If a polynomial has real coefficients and 2 + 3i is a zero, then 2 − 3i is a zero too.",
                "The zeros 2 + 3i and 2 − 3i belong to x² − 4x + 13: their sum is 4 and their product is 13.",
                "Large powers: square first. (1 + i)² = 2i."],
               steps("For which real number k is (2 + 3i)(4 + ki) a real number?",
                     "1. Multiply: 8 + 2ki + 12i + 3ki².",
                     "2. Replace i² by −1 and sort: (8 − 3k) + (2k + 12)i.",
                     "3. The imaginary part must be 0: 2k + 12 = 0, so k = −6.",
                     "Check: (2 + 3i)(4 − 6i) = 8 − 12i + 12i + 18 = 26."))],
    "matrices_vectors": [
        screen("Hard questions: turn them into equations",
               "A statement about matrices or vectors is several statements about numbers. Write down one equation for each entry "
               "that contains an unknown, and leave out the entries that you do not need.",
               ["AB = BA? Work out the same entry of both products and set the two equal.",
                "au + bv = w gives one equation for the first parts and one for the second parts.",
                "Opposite direction: every part changes its sign. A new length: multiply by new length/old length."],
               steps("For u = ⟨1, 2⟩ and v = ⟨3, 1⟩, au + bv = ⟨9, 8⟩. What are a and b?",
                     "1. First parts: a + 3b = 9.",
                     "2. Second parts: 2a + b = 8.",
                     "3. From step 1, a = 9 − 3b. Put it into step 2: 18 − 6b + b = 8, so b = 2.",
                     "4. Then a = 9 − 3 · 2 = 3.",
                     "Check: 3⟨1, 2⟩ + 2⟨3, 1⟩ = ⟨3 + 6, 6 + 2⟩ = ⟨9, 8⟩."))],
    "trig_functions": [
        screen("Hard questions: sketch the triangle or the wave",
               "In a triangle, mark what is given and what is asked. In a wave, mark one greatest and one least value. The sketch "
               "shows which rule fits.",
               ["Someone who turns by 50° makes an angle of 180° − 50° = 130° in the triangle.",
                "The time from a greatest value to the next least value is half a period.",
                "How many solutions in one turn? sin x = 1/3 has two. sin x = 1 has one. sin x = 2 has none.",
                "An equation such as 2 sin²x − sin x = 0 is a quadratic in sin x. Factor it first."],
               steps("A boat sails 10 miles, turns by 60°, and sails 6 miles. How far is it from its starting point?",
                     "1. The angle between the two legs is 180° − 60° = 120°.",
                     "2. Two sides and the angle between them: use the law of cosines.",
                     "3. c² = 100 + 36 − 2 · 10 · 6 · cos 120°, and cos 120° = −1/2.",
                     "4. c² = 136 + 60 = 196, so c = 14 miles.",
                     "Slip: using 60° gives √76, less than 10. The boat went on moving away, so that is too short."))],
}
