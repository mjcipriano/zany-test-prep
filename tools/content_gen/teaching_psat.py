"""Teaching cards that a PSAT has in place of the shared ones (teaching.py), where the shared card
teaches something the test leaves out (docs/fact-checks/v320-psat.md): exam -> skill -> card."""


def _screen(title, body, points, example=None):
    out = {"title": title, "body": body, "key_points": points}
    if example:
        out["worked_example"] = example
    return out


CARDS = {
    "psat": {
        "statistics": {
            "title": "Statistics and Samples",
            "body": "Mean, median and range each sum up a data set in one number. A random sample lets you estimate the mean, "
                    "or a count, for the whole group it was drawn from.",
            "key_points": ["Mean = sum ÷ count.", "Median = middle value (order the data first).",
                           "Estimate for the population = sample proportion × population."],
            "screens": [
                _screen("Center: mean, median, mode",
                        "The mean is the sum divided by the count. The median is the middle value of the sorted list; with an even "
                        "count, average the two in the middle. The mode is the value that comes up most often.",
                        ["Mean = sum ÷ count.", "Sort before you look for the median."],
                        "4, 6, 8, 10, 12: the mean is 40 ÷ 5 = 8 and the median is 8."),
                _screen("Spread",
                        "The range is the greatest value minus the least. Standard deviation says how far the values lie from their "
                        "mean on the whole. You are not asked to calculate it, only to compare: the more spread out, the greater.",
                        ["Range = greatest − least.", "Values far from the mean raise the standard deviation."],
                        "9, 10, 11 and 0, 10, 20 have the same mean. The second has the greater standard deviation."),
                _screen("Work backward from the mean",
                        "The mean times the count gives the total. Take away the values you know and the missing one is left.",
                        ["Total = mean × count.", "Missing value = total − the known values."],
                        "Five numbers have a mean of 10 and four are 8, 9, 11 and 12. The fifth is 50 − 40 = 10."),
                _screen("From a sample to the population",
                        "A random sample stands for the group it was drawn from. If 18 of 120 sampled students cycle, "
                        "about 15% of all the students do. Multiply the population by that share, or by the mean of the sample if "
                        "the question asks for a total.",
                        ["Count: population × (part of the sample ÷ size of the sample).", "Total: population × mean of the sample.",
                         "It is an estimate, so expect the word 'about'."],
                        "18 of 120 students cycle; the school has 1,000. 18/120 × 1,000 = 150."),
            ],
        },
    },
    "psat89": {
        "exponents_radicals": {
            "title": "Exponents",
            "body": "Exponent rules let you combine powers of the same base: add when you multiply, subtract when you divide, "
                    "multiply for a power of a power.",
            "key_points": ["aᵐ·aⁿ = aᵐ⁺ⁿ (add when multiplying).", "aᵐ/aⁿ = aᵐ⁻ⁿ (subtract when dividing).", "(aᵐ)ⁿ = aᵐⁿ."],
            "screens": [
                _screen("The three core rules",
                        "With the same base, multiplying adds the exponents and dividing subtracts them. A power of a power multiplies "
                        "them. The base never changes.",
                        ["Multiply → add; divide → subtract.", "Power of a power → multiply."],
                        "3⁴ · 3² = 3⁶.\n3⁶ ÷ 3² = 3⁴.\n(3²)³ = 3⁶."),
                _screen("Negative and zero exponents",
                        "Any number but 0 to the power 0 is 1. A negative exponent means one over the power: x⁻ⁿ = 1/xⁿ.",
                        ["x⁰ = 1.", "x⁻ⁿ = 1/xⁿ. It does not make the value negative."],
                        "2³ ÷ 2⁵ = 2⁻² = 1/2² = 1/4."),
                _screen("Find a missing exponent",
                        "Write both sides as powers of the same base. Then the exponents must be equal.",
                        ["Same base on both sides, then compare exponents."],
                        "2ˣ⁺¹ = 32 = 2⁵, so x + 1 = 5 and x = 4."),
                _screen("With variables and numbers",
                        "Multiply the numbers in front as usual and add the exponents of the same letter.",
                        ["Numbers multiply; exponents add.", "x is x¹."],
                        "(3x²)(4x⁵) = 12x⁷."),
            ],
        },
        "quadratics": {
            "title": "Quadratic Equations",
            "body": "A quadratic has an x² term. Many factor into (x − r₁)(x − r₂) = 0, whose solutions are r₁ and r₂. Its graph is "
                    "a parabola.",
            "key_points": ["Set each factor equal to zero.", "The factor (x − 5) gives the solution +5.",
                           "The vertex is the lowest or highest point of the parabola."],
            "screens": [
                _screen("Solutions from factors",
                        "When a product is zero, one of its factors is zero. Set each factor equal to zero and solve. Watch the "
                        "signs: (x − 5) gives +5 and (x + 2) gives −2.",
                        ["Set each factor equal to zero.", "The sign flips: (x − r) gives r."],
                        "x² − 5x + 6 = 0 → (x − 2)(x − 3) = 0 → x = 2 or x = 3."),
                _screen("Factor x² + bx + c",
                        "Find two numbers that multiply to c and add to b. They go into the factors with their signs.",
                        ["Product c, sum b.", "Multiply out again to check."],
                        "x² + 3x − 10: 5 and −2 multiply to −10 and add to 3, so (x + 5)(x − 2)."),
                _screen("The vertex",
                        "In y = (x − h)² + k the vertex is (h, k). The square is never below zero, so k is the least value of y. "
                        "Halfway between the two x-intercepts is the x-coordinate of the vertex.",
                        ["y = (x − h)² + k has its vertex at (h, k).", "The vertex lies halfway between the x-intercepts."],
                        "y = (x + 2)² + 3 has its lowest point at (−2, 3)."),
                _screen("A line and a parabola",
                        "Where the graphs meet, both equations give the same y. Set them equal, bring everything to one side and "
                        "factor. Then put x into either equation to find y.",
                        ["Set the two expressions for y equal.", "Each x has its own y."],
                        "y = x² and y = x + 6: x² − x − 6 = 0, so x = 3 or x = −2. The points are (3, 9) and (−2, 4)."),
            ],
        },
        "probability": {
            "title": "Basic Probability",
            "body": "Probability runs from 0 (impossible) to 1 (certain). When all outcomes are equally likely it is the number of "
                    "favorable outcomes divided by the number of all outcomes.",
            "key_points": ["P(event) = favorable ÷ total.", "P(not event) = 1 − P(event).",
                           "'Of those who' or 'given that' changes the total."],
            "screens": [
                _screen("Favorable over total",
                        "Count the outcomes you want and divide by all the outcomes. For one marble from a bag, that is the marbles of "
                        "that color over all the marbles.",
                        ["P = favorable ÷ total.", "All the marbles go in the denominator, not just the others."],
                        "3 red and 5 blue: P(red) = 3/8."),
                _screen("'Not' and 'or'",
                        "The probability of 'not A' is 1 minus the probability of A. For 'A or B', when both cannot happen at once, "
                        "add the two counts.",
                        ["P(not A) = 1 − P(A).", "P(A or B) = (A + B) ÷ total, if they do not overlap."],
                        "3 red, 5 blue, 2 green: P(not red) = 7/10; P(red or green) = 5/10."),
                _screen("Within one group",
                        "'If one of the students who walk is chosen' means that only the walkers count. Their number is the total, "
                        "not the number of all the students.",
                        ["Find the group the question names; its size is the denominator."],
                        "30 students walk, and 12 of them play a sport. For a student chosen from the walkers, P(sport) = 12/30 = 2/5."),
            ],
        },
        "scatterplots": {
            "title": "Scatterplots and Lines",
            "body": "A scatterplot shows pairs of values as points. A line of best fit, y = mx + b, describes the trend: the slope m "
                    "is the change in y for each 1 in x, and b is y when x is 0.",
            "key_points": ["Points rising to the right: positive association. Falling: negative.",
                           "Slope m = change in y for each 1 in x.", "b = the value of the line at x = 0."],
            "screens": [
                _screen("What the points show",
                        "Look at the points as a whole. If y tends to rise as x rises, the association is positive; if y tends to fall, "
                        "it is negative. If the points lie near a straight line, it is linear.",
                        ["Rising: positive. Falling: negative. No pattern: no association."],
                        "Hours of practice and number of mistakes: more hours, fewer mistakes, so a negative association."),
                _screen("Slope and intercept",
                        "In y = mx + b, m says how much y changes for each increase of 1 in x, and b is the height of the line at "
                        "x = 0. Read the question to see which of the two it asks about.",
                        ["m goes with 'for each'.", "b goes with 'at the start' or 'when x is 0'."],
                        "y = 3x + 5: y rises by about 3 for each 1 in x, and the line starts at 5."),
                _screen("The line through two points",
                        "Take two points on the line. The slope is the change in y over the change in x. Put one point into "
                        "y = mx + b to find b.",
                        ["Slope = change in y ÷ change in x.", "Use one point to find b."],
                        "(2, 12) and (6, 4): slope = −8/4 = −2; 12 = −2·2 + b, so b = 16 and y = −2x + 16."),
            ],
        },
        "angles_polygons": {
            "title": "Angles and Triangles",
            "body": "The angles on a straight line add to 180°, the angles around a point to 360°, and the angles of a triangle to "
                    "180°. Most questions put one of these sums into an equation.",
            "key_points": ["Angles of a triangle: 180°.", "On a line: 180°. Around a point: 360°.",
                           "Complementary angles add to 90°, supplementary to 180°."],
            "screens": [
                _screen("Sums to know",
                        "Two complementary angles add to 90° and two supplementary angles to 180°. Angles side by side along a "
                        "straight line add to 180°, and angles that fill the turn around a point add to 360°.",
                        ["Complementary: 90°. Supplementary: 180°.", "Line: 180°. Full turn: 360°."],
                        "The complement of 35° is 55°. Its supplement is 145°."),
                _screen("Triangles",
                        "The three angles add to 180°, so two of them give the third. In an isosceles triangle, the two angles opposite "
                        "the equal sides are equal.",
                        ["Third angle = 180° − the other two.", "Isosceles: two equal angles."],
                        "The angle between the equal sides is 40°. The other two share 140°, so each is 70°."),
                _screen("Write an equation",
                        "When the angles have a variable, write their sum and set it equal to 90, 180 or 360. When they are in a "
                        "ratio, call the parts 2x, 3x and so on. Check whether the question asks for x or for an angle.",
                        ["Sum of the expressions = 180 (triangle or line).", "Answer what is asked: x or the angle."],
                        "Angles in the ratio 2 : 3 : 5: 10x = 180, x = 18, so they are 36°, 54° and 90°."),
            ],
        },
        "right_triangles": {
            "title": "Right Triangles",
            "body": "In a right triangle, the legs a and b and the hypotenuse c satisfy a² + b² = c². The hypotenuse is the side "
                    "opposite the right angle, and the longest one.",
            "key_points": ["a² + b² = c² (c is the hypotenuse).", "Know 3-4-5, 5-12-13, 8-15-17 and their multiples.",
                           "Area = ½ × leg × leg."],
            "screens": [
                _screen("The Pythagorean theorem",
                        "To find the hypotenuse, add the squares of the legs and take the square root. The hypotenuse is always longer "
                        "than either leg and shorter than both together.",
                        ["c² = a² + b².", "Do not add the lengths themselves."],
                        "Legs 6 and 8: 36 + 64 = 100, so the hypotenuse is 10."),
                _screen("Finding a leg",
                        "If the hypotenuse is given, subtract: the square of a leg is c² minus the square of the other leg.",
                        ["a² = c² − b².", "Check first which side is the hypotenuse."],
                        "Hypotenuse 13, leg 5: 169 − 25 = 144, so the other leg is 12."),
                _screen("Is it a right triangle?",
                        "Square the three sides. If the two smaller squares add to the largest, the triangle has a right angle.",
                        ["Test the longest side against the other two."],
                        "7, 24, 25: 49 + 576 = 625 = 25², so yes. 5, 6, 8: 25 + 36 = 61, not 64, so no."),
                _screen("Hidden right triangles",
                        "The diagonal of a rectangle, a ladder against a wall and a path across a field each make a right triangle. "
                        "Draw it and mark the right angle.",
                        ["Diagonal of a rectangle = hypotenuse of its two sides."],
                        "A field 30 m by 40 m has a diagonal of 50 m, since 900 + 1,600 = 2,500."),
            ],
        },
    },
}
