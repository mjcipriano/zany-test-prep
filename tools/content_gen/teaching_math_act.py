"""Teaching cards for the math skills that only the ACT has (see math_act.py), and for angles and polygons.

Each entry follows the lesson-schema ``teaching_card`` shape used by ``teaching.py``: title, body
(≥ 30 chars), key_points (≥ 2), worked_example, and 2–4 ``screens`` (each with title, body ≥ 20 chars,
optional key_points / worked_example). The orchestrator appends the difficulty label to the title. The
screens for ACT's further topics are in topics_act.py, those of the hard tier in hard_lessons_act.py.

A question can show no typeset mathematics, so the cards write it as the questions do: log₂(8), aₙ₋₁,
[1 2; 3 4] with a semicolon between the rows. Every number is worked out again in test_act_lessons.py.
"""


def _card(title, body, points, example, *screens):
    return {"title": title, "body": body, "key_points": points, "worked_example": example,
            "screens": [{"title": t, "body": b, "key_points": k, **({"worked_example": e[0]} if e else {})} for t, b, k, *e in screens]}


TEACHING_ACT = {
    "number_properties": _card(
        "Number Properties",
        "Factors divide a number evenly. Multiples are what you get when you multiply it by whole numbers. A prime has exactly "
        "two factors, 1 and itself. Prime factors, even and odd, and remainders answer many questions with very little arithmetic.",
        ["GCF: the shared primes with the smaller exponents. LCM: every prime with the larger exponent.",
         "A product is odd only when every factor is odd.",
         "Scientific notation: a number from 1 up to, but not including, 10, times a power of 10.",
         "Fraction to decimal: divide. Decimal to percent: multiply by 100."],
        "24 = 2³ · 3 and 36 = 2² · 3². The GCF is 2² · 3 = 12, and the LCM is 2³ · 3² = 72.",
        ("Factors, multiples, and primes",
         "Break the number into primes first: 60 = 2² · 3 · 5. The greatest common factor of two numbers takes each shared prime "
         "with the smaller exponent. The least common multiple takes every prime with the larger exponent. To count the factors "
         "of 60, add 1 to each exponent and multiply: 3 · 2 · 2 = 12.",
         ["GCF times LCM equals the product of the two numbers.",
          "Lights that flash every 8 and every 12 seconds flash together every 24 seconds, the LCM.",
          "The most identical bags you can make from 24 pens and 36 pads is 12, the GCF."]),
        ("Even, odd, and remainders",
         "Even + even is even, odd + odd is even, and even + odd is odd. The numbers that leave a remainder of 3 on division by 5 "
         "are 3, 8, 13, 18, and so on. When a question says “n is divided by 5, the remainder is 3,” try n = 3, and then "
         "n = 8 to be sure.",
         ["Divisible by 3 or by 9: the sum of the digits is.",
          "Divisible by 4: the number made by the last two digits is.",
          "Multiples of 6 from 20 to 50: 50 ÷ 6 gives 8 of them up to 50, and 3 are below 20, so 5.",
          "Stuck on even or odd? Put in 2 and 3 for the letters."]),
        ("Order of operations and powers of 10",
         "Work in this order: parentheses, exponents, multiplying and dividing from left to right, adding and subtracting from "
         "left to right. In scientific notation, multiply the first numbers and add the exponents, or divide and subtract. Then "
         "bring the first number back into the range from 1 to 10.",
         ["2 + 3 · 4² = 2 + 48 = 50.",
          "(−3)² = 9, but −3² = −9.",
          "(3 × 10⁴)(4 × 10⁵) = 12 × 10⁹ = 1.2 × 10¹⁰.",
          "0.00045 = 4.5 × 10⁻⁴."]),
        ("Fractions, decimals, and percents",
         "To compare numbers in different forms, turn them all into decimals. A part of a part is a product: 2/5 of 3/4 is "
         "2/5 · 3/4 = 3/10. If 3/4 of an amount is gone and $45 is left, then $45 is the other 1/4, and the amount was $180.",
         ["3/8 = 0.375 = 37.5%.",
          "Two digits that repeat go over 99: 0.272727… = 27/99 = 3/11.",
          "Halfway between two numbers is their average: halfway between 1/4 and 1/2 is 3/8."])),
    "coordinate_geometry": _card(
        "Coordinate Geometry",
        "Three ideas connect points in the (x, y) plane: the distance between them, the point halfway between them, and the slope "
        "of the line through them. A circle is all the points at one distance from its center.",
        ["Distance = √((x₂ − x₁)² + (y₂ − y₁)²).",
         "Midpoint = ((x₁ + x₂)/2, (y₁ + y₂)/2).",
         "Parallel lines have equal slopes. Perpendicular slopes multiply to −1.",
         "Circle with center (h, k) and radius r: (x − h)² + (y − k)² = r²."],
        "From (1, 2) to (4, 6) the distance is √(3² + 4²) = 5, and the midpoint is (2.5, 4).",
        ("Distance and points between",
         "The distance between two points is the hypotenuse of a right triangle: square the difference of the x's and of the y's, "
         "add, and take the square root. The midpoint is the average of the two ends. To find other points between A and B, start "
         "at A and go that part of the way in both x and y.",
         ["Midpoint M and end A known? The other end is 2M − A.",
          "The point 1/4 of the way from (2, 1) to (10, 5) is (2 + 2, 1 + 1) = (4, 2).",
          "Distance from (−1, 3) to (2, −1): √(9 + 16) = 5."]),
        ("Parallel and perpendicular lines",
         "To read the slope of 2x + 3y = 12, solve for y: y = −(2/3)x + 4. A parallel line has the same slope, −2/3. A "
         "perpendicular line has the slope 3/2: flip the fraction and change the sign. Then put the given point into y = mx + b "
         "to find b.",
         ["A point is on a line if its coordinates make the equation true.",
          "Through (2, 1), perpendicular to y = 2x + 5: 1 = −(1/2)(2) + b, so b = 2.",
          "The distance between parallel lines is measured along a perpendicular. For y = (3/4)x + 2 and y = (3/4)x + 12, 10 apart on "
          "the y-axis, it is a leg of a 3-4-5 triangle with hypotenuse 10: 10 · 4/5 = 8."]),
        ("Circles",
         "In (x − h)² + (y − k)² = r² the signs are the opposite of the center's coordinates, and the right side is the square of "
         "the radius. If the equation is multiplied out, complete both squares to find the center and the radius.",
         ["(x + 3)² + (y − 1)² = 25 has center (−3, 1) and radius 5.",
          "x² + y² − 4x + 6y − 3 = 0 is (x − 2)² + (y + 3)² = 16: center (2, −3), radius 4.",
          "If the circle passes through a point, r is the distance from the center to that point."]),
        ("Moving and measuring figures",
         "A reflection, a turn, or a slide changes the coordinates by a rule. When there are two moves, do them in the order given. "
         "For the area of a triangle, use a side that is level or upright as the base. If there is none, draw the rectangle around "
         "it and take away the right triangles at the corners.",
         ["Across the x-axis: (x, −y). Across the y-axis: (−x, y). Across y = x: (y, x).",
          "Turned 90° counterclockwise about the origin: (−y, x). Clockwise: (y, −x). By 180°: (−x, −y).",
          "3 to the right and 2 down: (x + 3, y − 2)."])),
    "angles_polygons": {
        "title": "Angles and Polygons",
        "body": ("Most angle questions reduce to a few facts: angles on a line sum to 180°, "
                 "around a point to 360°, in a triangle to 180°. Parallel lines cut by a "
                 "transversal create equal (corresponding, alternate) and supplementary "
                 "(same-side) pairs, and a polygon with n sides has interior angles summing to "
                 "180(n − 2)."),
        "key_points": ["Triangle angles sum to 180°; an exterior angle equals the two remote interior angles.",
                       "Parallel lines + transversal: corresponding and alternate angles are equal; same-side interior angles sum to 180°.",
                       "Polygon interior sum = 180(n − 2); exterior angles always sum to 360°.",
                       "Regular polygon: each interior angle = 180(n − 2)/n."],
        "worked_example": "Regular hexagon: 180·4/6 = 120° per interior angle; exterior 360/6 = 60°.",
        "screens": [
            {"title": "Angle pairs and parallel lines",
             "body": ("Complementary angles sum to 90°, supplementary to 180°, and vertical angles "
                      "(across an X) are equal. When a transversal crosses parallel lines, every "
                      "angle is either equal to a given angle or supplementary to it: decide which "
                      "by whether the two angles 'look the same' (both acute or both obtuse)."),
             "key_points": ["Vertical angles are equal.",
                            "Same-side interior angles are supplementary.",
                            "With parallels, every angle is x or 180 − x."],
             "worked_example": "Same-side interior angles 3x and 2x + 30: 5x + 30 = 180 → x = 30."},
            {"title": "Triangles",
             "body": ("The three angles add to 180°. In an isosceles triangle the base angles are "
                      "equal, so the vertex angle is 180 − 2·(base angle). An exterior angle equals "
                      "the sum of the two non-adjacent interior angles. When angles are given as "
                      "expressions, add them, set the sum to 180, and solve for x — then answer the "
                      "question actually asked (often the angle, not x)."),
             "key_points": ["Isosceles: base angles equal.",
                            "Exterior angle = sum of remote interior angles.",
                            "Solve for x, then compute the angle."],
             "worked_example": "Angles (2x + 10)°, (3x)°, and 50°: 5x + 60 = 180 → x = 24. The angles are 58°, 72°, and 50°."},
            {"title": "Polygons",
             "body": ("Split a polygon into n − 2 triangles from one vertex: the interior angles sum "
                      "to 180(n − 2). The exterior angles of any polygon sum to 360°, so a regular "
                      "n-gon has exterior angles of 360/n and interior angles of 180 − 360/n. To "
                      "find n from an interior angle, use the exterior angle: n = 360/(180 − interior)."),
             "key_points": ["Interior sum: 180(n − 2).",
                            "Exterior sum: always 360°.",
                            "n = 360 ÷ exterior angle.",
                            "From each vertex go n − 3 diagonals. Each has two ends, so there are n(n − 3)/2 in all: 6 · 3/2 = 9 in a hexagon."],
             "worked_example": "Each interior angle of a regular polygon is 150°. The exterior angle is 30°, so n = 360/30 = 12 sides."},
        ],
    },
    "sequences": _card(
        "Sequences and Series",
        "An arithmetic sequence adds the same number d at every step. A geometric sequence multiplies by the same number r at "
        "every step. From the first term to the nth term there are n − 1 steps, not n.",
        ["Arithmetic: aₙ = a₁ + (n − 1)d.",
         "Geometric: aₙ = a₁ · rⁿ⁻¹.",
         "Sum of the first n terms of an arithmetic sequence: n(a₁ + aₙ)/2.",
         "aₙ₋₁ means the term just before aₙ."],
        "5, 9, 13, …: d = 4, so a₂₀ = 5 + 19 · 4 = 81. The first 20 terms add up to 20(5 + 81)/2 = 860.",
        ("Arithmetic sequences",
         "Subtract one term from the next to find d. If you know two terms that are far apart, divide the change by the number of "
         "steps between them. With a₄ = 11 and a₁₀ = 29 there are 6 steps, so d = 18/6 = 3.",
         ["a₁₅ is 5 steps after a₁₀: 29 + 5 · 3 = 44.",
          "Which term of 5, 9, 13, … is 81? (81 − 5)/4 = 19 steps, so it is the 20th.",
          "$20 in the first week and $5 more each week: week 8 is 20 + 7 · 5 = 55 dollars."]),
        ("Geometric sequences",
         "Divide a term by the one before it to find r. It can be a fraction or negative. If you know two terms that are far apart, "
         "their quotient is a power of r. With a₃ = 12 and a₆ = 96, r³ = 96/12 = 8, so r = 2.",
         ["2, 6, 18, …: r = 3, so a₆ = 2 · 3⁵ = 486.",
          "Bacteria that double every hour from 50 number 50 · 2⁴ = 800 after 4 hours.",
          "If only r² is known, r can be positive or negative. The question says which."]),
        ("Rules that use the term before",
         "The rule a₁ = 3 and aₙ = 2aₙ₋₁ + 1 says: start with 3, then double the last term and add 1. Write the terms out, "
         "3, 7, 15, 31, and stop at the one you were asked for.",
         ["To find the rule for a list, test it on every step, not only the first.",
          "Growing by 4 each time is aₙ = aₙ₋₁ + 4. Tripling is aₙ = 3aₙ₋₁."]),
        ("Adding up the terms",
         "For an arithmetic sequence, multiply the number of terms by the average of the first and the last. For a geometric "
         "sequence the sum of the first n terms is a₁(rⁿ − 1)/(r − 1). If r is between −1 and 1, even a sum without end has a "
         "value: a₁/(1 − r).",
         ["The whole numbers from 1 to 40 add up to 40(1 + 40)/2 = 820.",
          "1 + 2 + 4 + 8 + 16 = (2⁵ − 1)/(2 − 1) = 31.",
          "12 + 6 + 3 + … without end is 12/(1 − 1/2) = 24."])),
    "logarithms": _card(
        "Logarithms",
        "A logarithm is an exponent. log₂(8) asks: 2 to what power is 8? So log₂(8) = 3 says the same as 2³ = 8. The small number "
        "is the base.",
        ["The logarithm of 1 is 0, and the logarithm of the base is 1.",
         "log(xy) = log(x) + log(y). log(x/y) = log(x) − log(y).",
         "log(xⁿ) = n · log(x).",
         "Only positive numbers have a logarithm."],
        "log₂(32) = 5, because 2⁵ = 32. log₄(8) = 3/2, because 4 to the power 3/2 is 2³ = 8.",
        ("A logarithm is an exponent",
         "log₃(81) is 4, because 3⁴ = 81. Numbers between 0 and 1 have negative logarithms when the base is greater than 1: "
         "log₂(1/8) = −3, because 2⁻³ = 1/8. Roots give fractions: log₉(3) = 1/2, because √9 = 3. Written without a base, log "
         "means base 10; ln means base e.",
         ["log(1,000) = 3, because 10³ = 1,000.",
          "ln(e²) = 2.",
          "log₅(1) = 0, because 5⁰ = 1."]),
        ("Changing the form",
         "To solve an equation with a logarithm, write it as a power. The base stays the base, and the logarithm becomes the "
         "exponent: log₂(x + 3) = 5 means x + 3 = 2⁵ = 32, so x = 29. To solve for an exponent, go the other way, or write both "
         "sides as powers of one number.",
         ["8ˣ = 32: both are powers of 2, so 3x = 5 and x = 5/3.",
          "3ˣ = 20: x = log(20)/log(3), about 2.73.",
          "Put the answer back in. The input of every logarithm must be positive."]),
        ("The three rules",
         "Logarithms are exponents, so they follow the rules of exponents. A product inside becomes a sum outside, a quotient "
         "becomes a difference, and an exponent moves to the front: log(x³/y) = 3 log(x) − log(y). Used backward, the rules turn "
         "several logarithms into one.",
         ["log(6) = log(2) + log(3), about 0.301 + 0.477 = 0.778.",
          "log₂(x) + log₂(4) = log₂(28): 4x = 28, so x = 7.",
          "There is no rule for log(x + y). It is not log(x) + log(y)."]),
        ("Scales and growth",
         "On a scale made with base-10 logarithms, each step of 1 stands for a factor of 10. A difference of 3 is a factor of "
         "10 · 10 · 10 = 1,000. Logarithms also find a time: 500(1.04)ᵗ = 2,000 means 1.04ᵗ = 4, so t = log(4)/log(1.04), "
         "about 35.3.",
         ["Divide by the starting amount before you take the logarithm.",
          "Multiplying a number by 100 adds 2 to its base-10 logarithm."])),
    "complex_numbers": _card(
        "Complex Numbers",
        "The number i is defined by i² = −1. A complex number has the form a + bi, with a real part a and an imaginary part b. "
        "Calculate with i as with a letter, and replace i² by −1.",
        ["i, −1, −i, 1: the powers of i repeat every 4.",
         "The conjugate of a + bi is a − bi, and their product is a² + b².",
         "The modulus |a + bi| = √(a² + b²) is the distance from 0.",
         "√(−9) = 3i."],
        "(2 + 3i)(1 − i) = 2 − 2i + 3i − 3i² = 2 + i + 3 = 5 + i.",
        ("Powers of i",
         "i¹ = i, i² = −1, i³ = −i, i⁴ = 1, and then the pattern starts again. For a large exponent, divide it by 4 and use the "
         "remainder: 23 = 4 · 5 + 3, so i²³ = i³ = −i. A remainder of 0 gives 1.",
         ["√(−12) = i√12 = 2i√3.",
          "Take out i before you multiply: √(−4) · √(−9) = 2i · 3i = −6, not 6."]),
        ("Add, subtract, multiply",
         "Add the real parts and the imaginary parts separately. When you subtract, change both signs in the second number. To "
         "multiply, multiply every part by every part, and then replace i² by −1.",
         ["(5 + 2i) − (3 − 4i) = 2 + 6i.",
          "(3 + 2i)(1 + 4i) = 3 + 12i + 2i + 8i² = −5 + 14i.",
          "(2 + 3i)² = 4 + 12i + 9i² = −5 + 12i."]),
        ("Conjugate, modulus, division",
         "The conjugate changes the sign of the imaginary part only. A number times its conjugate is real: "
         "(3 − 4i)(3 + 4i) = 9 + 16 = 25. To divide, multiply the top and the bottom by the conjugate of the bottom.",
         ["|3 − 4i| = √(9 + 16) = 5.",
          "|5 + 12i| = √(25 + 144) = 13."],
         "(4 + 2i)/(1 − i): multiply the top and the bottom by 1 + i. The top is 4 + 4i + 2i + 2i² = 2 + 6i, the bottom is "
         "1 + 1 = 2, and the quotient is 1 + 3i."),
        ("Equations without real solutions",
         "x² = −9 has no real solution, but it has two complex ones, 3i and −3i. When the quadratic formula gives the root of a "
         "negative number, write it with i. The two solutions are conjugates of each other.",
         ["x² − 4x + 13 = 0: x = (4 ± √(16 − 52))/2 = (4 ± 6i)/2 = 2 ± 3i.",
          "Check: the two solutions add up to 4 and multiply to 4 + 9 = 13."])),
    "matrices_vectors": _card(
        "Matrices & Vectors",
        "A matrix is a table of numbers in rows and columns. We write [1 2; 3 4] for the matrix with the rows 1 2 and 3 4. A vector "
        "has a length and a direction. ⟨3, −2⟩ goes 3 units to the right and 2 units down.",
        ["Add matrices, and add vectors, entry by entry. A number in front multiplies every entry.",
         "An entry of AB is a row of A times a column of B.",
         "The determinant of [a b; c d] is ad − bc.",
         "The magnitude (length) of ⟨a, b⟩ is √(a² + b²)."],
        "For A = [1 2; 3 4] and B = [5 6; 7 8], the entry of AB in row 1, column 1 is 1 · 5 + 2 · 7 = 19.",
        ("Reading, adding, and scaling",
         "The size of a matrix is rows × columns, so [1 2 3; 4 5 6] is 2 × 3. Two matrices can be added only if they have the same "
         "size. They are equal only if every entry is equal, which often gives one small equation for each unknown.",
         ["2 · [1 2; 3 4] = [2 4; 6 8].",
          "[1 2; 3 4] + [5 6; 7 8] = [6 8; 10 12].",
          "If [x 4; 1 2] = [7 4; 1 2], then x = 7."]),
        ("The product of two matrices",
         "To get the entry in row 2, column 1 of AB, take row 2 of A and column 1 of B, multiply the numbers in pairs, and add. This "
         "works only if A has as many columns as B has rows. AB and BA are usually different.",
         ["(2 × 3)(3 × 4): the inner numbers match, and the outer ones give the size, 2 × 4.",
          "[1 2; 3 4] times the column [5; 6] is the column [17; 39].",
          "Prices in a row times amounts in a column give the total cost."]),
        ("Determinants",
         "The determinant of [a b; c d] is ad − bc: down to the right, minus down to the left. If it is 0, the matrix has no "
         "inverse. For two equations in x and y, a determinant of 0 means that the lines are parallel or the same.",
         ["[3 2; 5 4]: 3 · 4 − 2 · 5 = 2.",
          "[k 6; 2 3] has no inverse when 3k − 12 = 0, so k = 4.",
          "Doubling every entry of a 2 × 2 matrix multiplies its determinant by 4."]),
        ("Vectors",
         "Add vectors part by part. The magnitude comes from the Pythagorean theorem. An object that starts at a point and moves with "
         "a constant velocity is, after t seconds, at the starting point plus t times the velocity.",
         ["For u = ⟨1, 5⟩ and v = ⟨3, −1⟩, 2u − v = ⟨2 − 3, 10 + 1⟩ = ⟨−1, 11⟩.",
          "The magnitude of ⟨6, −8⟩ is √(36 + 64) = 10.",
          "From (2, 1) with velocity ⟨3, −2⟩, after 4 seconds: (2 + 12, 1 − 8) = (14, −7)."])),
    "trig_functions": _card(
        "Trigonometric Functions",
        "Turn through an angle θ from the positive x-axis around a circle with radius 1. The point you reach is (cos θ, sin θ). The "
        "values repeat with every full turn, so sine and cosine model things that repeat.",
        ["π radians = 180°.",
         "y = a sin(bx) + d: amplitude |a|, period 2π/b, midline y = d.",
         "The amplitude is half the distance from the least value to the greatest.",
         "Law of sines and law of cosines: for triangles without a right angle."],
        "y = 3 sin(πx/4) + 5 has amplitude 3 and midline y = 5. Its period is 2π ÷ (π/4) = 8.",
        ("Radians and exact values",
         "To change degrees to radians, multiply by π/180. For angles beyond 90°, find the angle to the x-axis, use its value, and "
         "take the sign from the quadrant: sine is positive above the x-axis, cosine to the right of the y-axis.",
         ["sin 30° = 1/2, sin 45° = √2/2, sin 60° = √3/2. Cosine takes the same values in the opposite order.",
          "150° is 30° from the x-axis: sin 150° = 1/2 and cos 150° = −√3/2.",
          "135° = 135 · π/180 = 3π/4 radians.",
          "tan θ = sin θ/cos θ, so tan 45° = 1."]),
        ("Graphs that repeat",
         "In y = a sin(b(x − c)) + d, the number a stretches the wave up and down, d lifts its middle line, c moves it to the "
         "right, and b sets how fast it repeats. The period is 2π/b for sine and cosine, and π/b for tangent.",
         ["Greatest value d + |a|, least value d − |a|.",
          "y = 4 cos(2x) − 1 goes from −5 to 3, with period π.",
          "A larger b means a shorter period."]),
        ("From data to a wave",
         "A wheel seat rises from 2 feet to 42 feet and back every 60 seconds. The midline is (42 + 2)/2 = 22, and the amplitude is "
         "(42 − 2)/2 = 20. The number in front of t is 2π/60 = π/30.",
         ["Starts at the greatest value: use cosine.",
          "Starts at the least value: use −cosine. Here the height is 22 − 20 cos(πt/30).",
          "Starts at the midline and rises: use sine."]),
        ("Any triangle",
         "The sides a, b, c are across from the angles A, B, C. Law of sines: a/sin A = b/sin B = c/sin C. Use it when you know an "
         "angle and the side across from it. Law of cosines: c² = a² + b² − 2ab cos C. Use it for two sides and the angle between "
         "them, or for three sides.",
         ["Sides 5 and 8 with 60° between them: c² = 25 + 64 − 80 · 1/2 = 49, so c = 7.",
          "Two angles are enough for the third: subtract both from 180°.",
          "When C is 90°, cos C = 0, and the law of cosines is the Pythagorean theorem."])),
}
