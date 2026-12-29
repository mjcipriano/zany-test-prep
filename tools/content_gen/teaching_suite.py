"""Teaching cards for the math skills of the SAT suite (SAT, PSAT, PSAT 8/9).

One card a skill, written from the testing points of the suite's assessment framework (Appendix B,
Tables A35 to A38): what the card teaches is what the questions of the skill ask. The easy and medium
lessons show the whole card. The hard lesson shows its first screen, then the screens in HARD (how to
plan a question of several steps), then as many others as fit (hard_lessons.for_tier).

A screen marked ``out`` is left out of the tests it names, because their column of the tables does not
have its topic. A PSAT whose card differs altogether has one in teaching_psat.py, which goes first.
Every number in a worked example is worked out again in tools/tests/test_teaching_suite.py.
"""
from __future__ import annotations

PSATS, YOUNG = ("psat", "psat89"), ("psat89",)


def S(title, body, points, example=None, out=()):
    s = {"title": title, "body": body, "key_points": list(points)}
    if example:
        s["worked_example"] = example
    return s, tuple(out)


CARDS = {
    "linear_equations": ("Linear Equations and Lines", [
        S("Undo it in reverse order",
          "To solve for x, get all the x-terms on one side and all the numbers on the other. Then divide by the number in front of x. "
          "Multiply out parentheses first. If there are fractions, multiply every term by their common denominator.",
          ["Do the same thing to both sides.", "Put your answer back in to check it."],
          "5x − 7 = 2x + 8\nSubtract 2x: 3x − 7 = 8\nAdd 7: 3x = 15\nDivide by 3: x = 5\nCheck: 5·5 − 7 = 18 and 2·5 + 8 = 18."),
        S("Slope and y-intercept",
          "In y = mx + b, the slope m is the change in y for each 1 in x, and b is the value of y at x = 0. From two points, the slope "
          "is the change in y divided by the change in x. Then put one point into the equation to find b.",
          ["Slope = change in y ÷ change in x.", "Subtract the x-values in the same order as the y-values."],
          "Points (2, 5) and (6, 13):\nslope = (13 − 5)/(6 − 2) = 8/4 = 2\n5 = 2·2 + b, so b = 1\nThe line is y = 2x + 1."),
        S("What the numbers mean",
          "Many questions give an equation or a graph from everyday life and ask what one number stands for. The number that multiplies "
          "x is a rate: it goes with 'each' or 'per'. The number that stands alone is the start: the value when x is 0.",
          ["Rate: the change for each 1 in x.", "Start: the value at x = 0, where the graph meets the y-axis."],
          "A repair costs C = 35 + 12h dollars for h hours of work.\n12: each hour costs 12 dollars.\n35: the fee before any work is done.\n"
          "C = 71 means 35 + 12h = 71, so h = 3 hours."),
        S("Lines in the form Ax + By = C",
          "An equation of this form often says that two things together use up a total. To find where the line meets one "
          "axis, let the other letter be 0. For the slope, solve for y.",
          ["x-intercept: put y = 0. y-intercept: put x = 0.", "Lines that are parallel have the same slope.",
           "Slopes of perpendicular lines multiply to −1."],
          "3x + 4y = 24\ny = 0: x = 8. x = 0: y = 6.\nSolved for y: y = −(3/4)x + 6, so the slope is −3/4.\nA perpendicular line has the slope 4/3."),
        S("None, one or infinitely many solutions",
          "Simplify both sides first. If the x-terms differ, there is one solution. If the x-terms are the same, x drops out: the "
          "equation is then true for every x, or for none.",
          ["Same x-terms, same number: infinitely many solutions.", "Same x-terms, different numbers: no solution."],
          "2(3x + 4) = 6x + c\nThe left side is 6x + 8.\nWith c = 8 every x is a solution. With any other c there is none.", YOUNG),
    ]),
    "linear_inequalities": ("Linear Inequalities", [
        S("Solve it like an equation, with one extra rule",
          "Add, subtract, multiply and divide as in an equation. The one difference: when you multiply or divide both sides by a negative "
          "number, turn the sign around.",
          ["Dividing by a negative number turns < into >.", "≤ and ≥ include the end value; < and > do not."],
          "−2x + 1 < 9\nSubtract 1: −2x < 8\nDivide by −2 and turn the sign: x > −4\nCheck with x = 0: 1 < 9 is true."),
        S("From words to signs",
          "'At least' and 'no fewer than' mean ≥. 'At most' and 'no more than' mean ≤. Write what the total has to be, then solve. If only "
          "whole numbers make sense, check which way to round.",
          ["At least: ≥. At most: ≤.", "For the most you can buy, round down. For the least you need, round up."],
          "You have $50. A bag costs $8 and each pencil case $6.\n8 + 6n ≤ 50\n6n ≤ 42, so n ≤ 7\nYou can buy at most 7 pencil cases."),
        S("Test a point",
          "A point (x, y) is a solution if the inequality is true when you put its coordinates in. For a system, the point must fit every "
          "inequality.",
          ["Put in x and y and compare.", "One false inequality is enough to rule the point out."],
          "Is (2, 5) a solution to y < 3x + 1?\n3·2 + 1 = 7, and 5 < 7 is true. Yes.\nIs (2, 7)? 7 < 7 is false. No."),
        S("The shaded region",
          "The solutions to y > mx + b fill the part of the plane above the line; those to y < mx + b lie below it. A solid line belongs "
          "to the solutions, a dashed line does not. The solutions to a system lie where the regions overlap.",
          ["y > …: above. y < …: below.", "≤ or ≥: solid line. < or >: dashed line."],
          "y ≥ 2x − 3: a solid line through (0, −3) with slope 2, shaded above it.\n(0, 0) lies in the region, because 0 ≥ −3 is true.", YOUNG),
    ]),
    "systems_of_equations": ("Systems of Linear Equations", [
        S("One pair for both equations",
          "A solution (x, y) makes both equations true. On a graph it is the point where the two lines cross. Substitution works well "
          "when one letter already stands alone or is easy to isolate.",
          ["The solution lies on both lines.", "Put it into both equations to check."],
          "y = 2x − 1 and 3x + y = 14\nPut 2x − 1 in place of y: 3x + 2x − 1 = 14\n5x = 15, so x = 3 and y = 2·3 − 1 = 5\nCheck: 3·3 + 5 = 14."),
        S("Eliminate a letter",
          "Add or subtract the equations so that one letter drops out. If the numbers in front of it do not match, multiply one equation "
          "first. Multiply every term, also the one on the right.",
          ["Opposite terms: add. Equal terms: subtract.", "Find the second letter by putting the first one back in."],
          "2x + 3y = 16 and 5x − y = 6\nTimes 3: 15x − 3y = 18\nAdd: 17x = 34, so x = 2\n2·2 + 3y = 16 gives y = 4."),
        S("From a story to two equations",
          "Name the two unknown numbers. Usually one equation counts things and the other adds up their value: money, weight or distance. "
          "Then check which of the two the question wants.",
          ["Count: x + y = how many.", "Value: price · x + price · y = total."],
          "40 tickets were sold for $310, at $10 for an adult and $5 for a child.\na + c = 40 and 10a + 5c = 310\nSubtract 5 times the first: 5a = 110\n"
          "So a = 22 adults and c = 18 children."),
        S("Read the graph",
          "Each equation is a line. Where the lines cross, both quantities are equal: the same cost, the same height. On either side of "
          "that point, the lower line has the lower value.",
          ["Crossing point: both equations give the same y.", "Before and after it, compare the heights of the lines."],
          "Plan A costs 30 + 2x and Plan B costs 5x.\n30 + 2x = 5x at x = 10, where both cost $50.\nFor fewer than 10, B costs less: at x = 4, 20 < 38."),
        S("When the lines never cross",
          "Two lines with the same slope never meet, so the system has no solution. If the two equations describe the same line, every "
          "point of it is a solution. Otherwise there is exactly one.",
          ["Same slope, different intercepts: no solution.", "Same line: infinitely many solutions."],
          "2x + 3y = 6 and 4x + 6y = 9\nTwice the first is 4x + 6y = 12.\nThe left sides agree, 12 and 9 do not: no solution.", YOUNG),
    ]),
    "functions": ("Functions", [
        S("Put a number in",
          "f(x) names the output of a rule for the input x. To find f(3), write 3 in parentheses wherever x stands and work it out. "
          "The parentheses matter for negative numbers.",
          ["f(3) is the output for x = 3. It is not f times 3.", "A negative number squared is positive."],
          "f(x) = x² − 4x + 1\nf(−3) = (−3)² − 4(−3) + 1 = 9 + 12 + 1 = 22"),
        S("From the output back to the input",
          "'For what x is f(x) = 11?' gives the output. Set the rule equal to 11 and solve for x.",
          ["Number inside the parentheses: input.", "Number after the equals sign: output."],
          "f(x) = 4x − 5 and f(x) = 11\n4x − 5 = 11\n4x = 16, so x = 4"),
        S("Points on the graph",
          "Every point (x, y) of the graph of y = f(x) says f(x) = y. So f(0) is the y-intercept. The solutions to f(x) = 0 are the "
          "x-intercepts. In a table, each row is one such point.",
          ["(2, 5) on the graph means f(2) = 5.", "f(x) = 0 where the graph meets the x-axis."],
          "f(x) = 3x − 12\nf(0) = −12: the graph meets the y-axis at (0, −12).\nf(x) = 0 at x = 4: it meets the x-axis at (4, 0)."),
        S("Average rate of change",
          "Between two inputs, divide the change in the output by the change in the input. For a line this is the slope and always the "
          "same. For a curve it depends on the two inputs.",
          ["(f(b) − f(a))/(b − a).", "Subtract in the same order above and below."],
          "f(x) = x² from x = 1 to x = 4:\nf(4) − f(1) = 16 − 1 = 15\n15/(4 − 1) = 5"),
        S("Moved graphs and functions in a row",
          "f(x) + 3 raises every point of the graph by 3. f(x − 3) moves the graph 3 to the right. To find f(g(2)), work from the "
          "inside: g(2) first, then f of the result.",
          ["Added outside: up or down.", "Added inside: left or right, against the sign."],
          "f(x) = 2x + 1 and g(x) = x²\nf(g(3)) = f(9) = 19\ng(f(3)) = g(7) = 49", YOUNG),
    ]),
    "quadratics": ("Quadratic Equations and Parabolas", [
        S("Solve by factoring",
          "Bring everything to one side so that the other side is 0. For x² + bx + c, look for two numbers that multiply to c and add to b. "
          "A product is 0 when one of its factors is 0.",
          ["One side must be 0.", "The factor x − 5 gives the solution 5, and x + 2 gives −2."],
          "x² + 3x − 10 = 0\n5 and −2 multiply to −10 and add to 3.\n(x + 5)(x − 2) = 0, so x = −5 or x = 2."),
        S("When it does not factor",
          "The quadratic formula solves every equation ax² + bx + c = 0: x = (−b ± √(b² − 4ac))/(2a). If a is 1 and b is even, completing "
          "the square is often quicker: add the square of half of b to both sides.",
          ["Write down a, b and c with their signs.", "± gives two solutions."],
          "x² − 6x + 4 = 0\nx² − 6x + 9 = 5\n(x − 3)² = 5\nx = 3 + √5 or x = 3 − √5"),
        S("How many solutions?",
          "The number under the root, b² − 4ac, decides. If it is positive, there are two real solutions; if it is 0, one; if it is "
          "negative, none. On a graph these are the points where the parabola meets the x-axis.",
          ["b² − 4ac > 0: two solutions.", "b² − 4ac = 0: one. b² − 4ac < 0: none."],
          "x² + 4x + 5 = 0\n4² − 4·1·5 = −4, which is negative.\nThere is no real solution. The parabola stays above the x-axis.", YOUNG),
        S("Three forms, three things to see",
          "The same function can be written in several forms. a(x − r)(x − s) shows the x-intercepts r and s. a(x − h)² + k shows the "
          "vertex (h, k). ax² + bx + c shows the y-intercept c.",
          ["a > 0: opens upward, and k is the minimum.", "a < 0: opens downward, and k is the maximum."],
          "f(x) = (x − 1)(x − 5): x-intercepts 1 and 5\n= (x − 3)² − 4: vertex (3, −4)\n= x² − 6x + 5: y-intercept 5"),
        S("The vertex, and what it means",
          "The vertex lies halfway between the x-intercepts. From ax² + bx + c, its x-coordinate is −b/(2a). In a story about a thrown "
          "ball, the vertex gives the time and the height of the highest point.",
          ["x = −b/(2a), then put x in to find y.", "'When' asks for x, 'how high' for y."],
          "h(t) = −5t² + 20t + 1 gives a height in meters after t seconds.\nt = −20/(2·(−5)) = 2\nh(2) = −20 + 40 + 1 = 21\nThe ball is highest after 2 seconds, at 21 meters."),
    ]),
    "exponents_radicals": ("Exponents and Radicals", [
        S("Three rules for one base",
          "With the same base, multiplying adds the exponents and dividing subtracts them. A power of a power multiplies them. The base "
          "itself never changes.",
          ["xᵃ · xᵇ = xᵃ⁺ᵇ and xᵃ ÷ xᵇ = xᵃ⁻ᵇ.", "(xᵃ)ᵇ = xᵃᵇ."],
          "2³ · 2⁴ = 2⁷ = 128\n2⁷ ÷ 2⁴ = 2³ = 8\n(2³)² = 2⁶ = 64"),
        S("Zero and negative exponents",
          "Any number but 0 to the power 0 is 1. A negative exponent means one divided by the power. It does not make the value negative.",
          ["x⁰ = 1, for x ≠ 0.", "x⁻ⁿ = 1/xⁿ."],
          "2³ ÷ 2⁵ = 2⁻² = 1/2² = 1/4"),
        S("Roots are powers too",
          "A root is a power with a fraction as its exponent. The denominator names the root and the numerator the power. Written that "
          "way, roots follow the same three rules.",
          ["√x = x^(1/2) and ³√x = x^(1/3).", "x^(2/3) = (³√x)²."],
          "8^(2/3): the cube root of 8 is 2, and 2² = 4.\n√x · x = x^(1/2) · x^1 = x^(3/2)", PSATS),
        S("Simplify a square root",
          "Take out the greatest perfect square that divides the number. Roots of the same number can then be added like x-terms.",
          ["√(ab) = √a · √b.", "√a + √b is not √(a + b)."],
          "√72 = √36 · √2 = 6√2\n6√2 + 3√2 = 9√2\n√9 + √16 = 3 + 4 = 7, but √25 = 5."),
        S("Find an exponent",
          "Write both sides as powers of the same base. Then the exponents must be equal.",
          ["4 = 2², 8 = 2³, 9 = 3², 27 = 3³.", "Same base on both sides: compare the exponents."],
          "2^(x + 1) = 32 = 2⁵\nx + 1 = 5, so x = 4"),
    ]),
    "polynomials": ("Polynomials", [
        S("Add, subtract, multiply",
          "Combine only terms with the same power of x. A minus sign in front of parentheses changes the sign of every term inside. To "
          "multiply, take each term of the first times each term of the second.",
          ["(ax + b)(cx + d) has four products.", "The two middle ones make up the x-term."],
          "(2x + 3)(x − 5) = 2x² − 10x + 3x − 15 = 2x² − 7x − 15\n(4x² + x) − (x² − 3x) = 3x² + 4x"),
        S("Factor: common factor first",
          "Look for a factor that every term shares and take it out. Then see whether the rest factors further. Multiply your factors "
          "again to check.",
          ["Take out the greatest common number and the lowest power of x.", "What is left stands in parentheses."],
          "6x³ + 15x² = 3x²(2x + 5)\nCheck: 3x² · 2x = 6x³ and 3x² · 5 = 15x²."),
        S("Two patterns to know",
          "The difference of two squares factors into a sum times a difference. For x² + bx + c, find two numbers that multiply to c "
          "and add to b.",
          ["a² − b² = (a + b)(a − b).", "Product c, sum b."],
          "9x² − 25 = (3x + 5)(3x − 5)\nx² − x − 12 = (x − 4)(x + 3), because −4 · 3 = −12 and −4 + 3 = −1."),
        S("Factors, zeros and the graph",
          "If x − 3 is a factor of a polynomial, the polynomial is 0 at x = 3, and its graph meets the x-axis there. It also works the "
          "other way around.",
          ["Factor x − r ↔ zero r ↔ x-intercept r.", "Mind the sign: x + 2 belongs to −2."],
          "p(x) = (x + 2)(x − 1)(x − 4)\nThe graph meets the x-axis at −2, 1 and 4.\np(0) = 2 · (−1) · (−4) = 8 is the y-intercept.", YOUNG),
    ]),
    "ratios_percentages_units": ("Ratios, Percentages and Units", [
        S("Percent of a number",
          "Percent means 'out of 100'. To take 35% of a number, multiply by 0.35. To find what percent one number is of another, divide "
          "and multiply by 100.",
          ["35% of n is 0.35 · n.", "Part ÷ whole · 100 gives the percent."],
          "35% of 80 = 0.35 · 80 = 28\n28 out of 80 = 28/80 = 0.35 = 35%"),
        S("Percent change as a factor",
          "An increase of 5% leaves 105% of the old value, so multiply by 1.05. A decrease of 20% leaves 80%, so multiply by 0.8. A "
          "factor of 2.5 is 250% of the old value: an increase of 150%.",
          ["New = old · (1 ± percent/100).", "Percent change = change ÷ old value · 100."],
          "$60 with a discount of 20%: 60 · 0.8 = 48\n48 with 5% tax: 48 · 1.05 = 50.40"),
        S("Back to the old value",
          "If you know the value after the change, divide by the factor. Taking the percent of the new value gives a wrong result, "
          "because the percent belongs to the old one.",
          ["Old = new ÷ factor."],
          "After an increase of 25% a ticket costs $100.\n100 ÷ 1.25 = 80, so it cost $80.\nTaking 25% off 100 would give 75, which is wrong."),
        S("Ratios",
          "A ratio of 3 to 5 means 3 parts and 5 parts, 8 parts in all. Find the size of one part first.",
          ["One part = total ÷ number of parts.", "3 to 5 means 3/8 of the whole, not 3/5."],
          "40 students, juniors to seniors 3 to 5:\none part = 40/8 = 5\n3 · 5 = 15 juniors and 5 · 5 = 25 seniors"),
        S("Units",
          "Write each conversion as a fraction and choose which way up it goes, so that the old unit cancels. Some units are made of two "
          "others: people per square mile (divide), kilowatt-hours (multiply).",
          ["The unit to get rid of goes on the other side of the fraction bar.", "'Per' means divide."],
          "36 kilometers per hour in meters per second:\n36 · 1,000 ÷ 3,600 = 10\nA 2-kilowatt heater running for 3 hours uses 2 · 3 = 6 kilowatt-hours."),
    ]),
    "proportions": ("Proportional Relationships", [
        S("Two equal ratios",
          "In a proportion the same kind of thing stands in the same place on both sides. Multiply across, then divide.",
          ["Same units above, same units below.", "a/b = c/d means a · d = b · c."],
          "3 pounds cost $7.50. What do 8 pounds cost?\n7.50/3 = x/8\n3x = 60, so x = 20 dollars"),
        S("The amount for one",
          "Often it is quickest to find the rate for one unit and multiply.",
          ["Rate for one = total ÷ number.", "Then times the number you want."],
          "5 pens cost $6.\nOne pen costs 6 ÷ 5 = 1.20.\n8 pens cost 8 · 1.20 = 9.60."),
        S("y = kx",
          "In a proportional relationship y/x is always the same number k. The graph is a line through (0, 0). If x is multiplied by a "
          "number, y is multiplied by the same number.",
          ["k = y/x for any pair.", "Twice x gives twice y; x plus 2 does not give y plus 2."],
          "y is proportional to x, and y = 12 when x = 8.\nk = 12/8 = 1.5, so y = 1.5x\nAt x = 24, three times 8: y = 3 · 12 = 36."),
        S("Scale drawings",
          "On a map or a drawing, every length is divided by the same number. When two figures have the same shape, "
          "corresponding sides have the same ratio.",
          ["Find the ratio from one pair of lengths.", "Use it for every other length."],
          "On a plan, 1 inch stands for 8 feet.\nA room 3.5 inches long is 3.5 · 8 = 28 feet long.\nA wall of 20 feet is 20 ÷ 8 = 2.5 inches long."),
    ]),
    "data_analysis": ("Tables and Graphs", [
        S("Look before you compute",
          "Read the title, the headings and the units. Then find out exactly what the question asks for: one value, a difference, a "
          "total, a mean or a percent.",
          ["Check which row and which column.", "Check the units, such as 'in thousands'."],
          "Rents in thousands: 12 means 12,000."),
        S("Difference, total, mean",
          "'How many more' asks for a difference. 'In all' asks for a total. 'On average' asks for the total divided by the number of "
          "entries.",
          ["Difference: subtract.", "Mean: total ÷ number of entries."],
          "Sold on four days: 10, 20, 30, 20\nTotal: 80. Mean: 80/4 = 20.\nThe best day was 30 − 20 = 10 above the mean."),
        S("Greatest change or greatest percent change",
          "These are two different questions. The change is a difference. The percent change divides that difference by the old value.",
          ["Change = new − old.", "Percent change = change ÷ old · 100."],
          "A: from 50 to 60. B: from 10 to 15.\nChange: A 10, B 5.\nPercent change: A 10/50 = 20%, B 5/10 = 50%."),
        S("A graph that tells a story",
          "In a graph of distance against time, a level part means standing still, and a steeper part means going faster. The speed is "
          "the slope of that part.",
          ["Level: no change.", "Average speed = whole distance ÷ whole time, stops included."],
          "8 miles in 20 minutes, a stop of 10 minutes, then 4 miles in 10 minutes:\n12 miles in 40 minutes\n12/40 · 60 = 18 miles per hour on average"),
    ]),
    "statistics": ("Data Sets: Center and Spread", [
        S("Mean, median, range",
          "The mean is the sum divided by the number of values. The median is the middle value once they are in order; with an even "
          "number of values, take the mean of the two in the middle. The range is the greatest value minus the least.",
          ["Put the values in order before you look for the median.", "Range = greatest − least."],
          "3, 5, 5, 8, 14\nMean: 35/5 = 7. Median: 5. Range: 14 − 3 = 11."),
        S("Work back from the mean",
          "The mean times the number of values gives their total. That is how you find a missing value.",
          ["Total = mean · number of values.", "Missing value = total − the others."],
          "Five numbers have a mean of 10. Four of them are 8, 9, 11, 12.\nTotal: 5 · 10 = 50\n50 − 40 = 10 is the fifth."),
        S("Read the display",
          "In a dot plot, each dot is one value. In a histogram, each bar counts the values of an interval. In a frequency table, each "
          "value counts as often as its frequency says. In a box plot, the line in the box is the median, and the ends show the least "
          "and the greatest value.",
          ["Mean from a frequency table: add value · frequency, then divide by the number of values.",
           "Median: count up to the middle value."],
          "Value 1 occurs 4 times, value 2 occurs 3 times, value 5 occurs 3 times.\nMean: (1·4 + 2·3 + 5·3)/10 = 25/10 = 2.5\nMedian: the 5th and the 6th value are both 2."),
        S("One far value",
          "An outlier lies far from the rest. It pulls the mean toward itself and hardly moves the median. So for data with an outlier "
          "the median often describes a typical value better.",
          ["A very great value raises the mean.", "The median depends on the order, not on how far away a value is."],
          "2, 3, 4, 5, 6: mean 4, median 4\n2, 3, 4, 5, 36: mean 50/5 = 10, median 4"),
        S("Standard deviation",
          "The standard deviation says how far the values typically lie from their mean. You will not have to calculate it. You compare: "
          "the more the values spread out from the mean, the greater it is.",
          ["Values close together: small. Far apart: great.", "Adding 5 to every value moves the mean and leaves the standard deviation."],
          "9, 10, 11 and 0, 10, 20 both have the mean 10.\nThe second set spreads out more, so its standard deviation is greater."),
    ]),
    "probability": ("Probability", [
        S("Favorable over total",
          "When all outcomes are equally likely, the probability is the number of outcomes you want divided by the number of all "
          "outcomes. It lies between 0 and 1.",
          ["All outcomes go into the denominator, also the ones you want.", "P(not A) = 1 − P(A)."],
          "3 red, 5 blue and 2 green marbles:\nP(red) = 3/10\nP(not red) = 1 − 3/10 = 7/10"),
        S("Only within a group",
          "'If one of the students who walk is chosen' or 'given that a student walks' means that only the walkers count. Their number "
          "is the denominator.",
          ["Find the group that is named.", "Its size is the total."],
          "30 of 80 students walk to school, and 12 of the walkers play a sport.\nP(sport, given walking) = 12/30 = 2/5\nP(walks and plays a sport) = 12/80 = 3/20"),
        S("From a probability to a number",
          "Multiply the probability by the number of trials or members to get the expected number. To go back, divide.",
          ["Number = probability · total.", "Total = number ÷ probability."],
          "P(defective) = 0.02. Of 450 lamps, about 0.02 · 450 = 9 are defective.\nIf 1/4 of the balls in a box are red and 7 are red, there are 7 ÷ 1/4 = 28 balls."),
        S("Two things in a row",
          "For two independent events, multiply the probabilities. If the first item is not put back, both the group and the total are "
          "one smaller for the second draw.",
          ["A and B, independent: P(A) · P(B).", "Without putting back: one fewer above and below."],
          "3 red and 5 blue marbles, two drawn without putting the first one back:\nP(both red) = 3/8 · 2/7 = 6/56 = 3/28"),
        S("Areas as probabilities",
          "If a point is chosen at random in a figure, the probability that it lies in a part is the area of the part divided by the "
          "area of the whole figure.",
          ["Area of the part ÷ area of the whole."],
          "A square of side 10 with a rectangle of 4 by 5 inside:\nP(in the rectangle) = 20/100 = 1/5"),
    ]),
    "area_volume": ("Area and Volume", [
        S("Pick the formula",
          "Perimeter goes around a figure, area covers it, volume fills a solid. During the math section you can open a list of common "
          "formulas. The height is always measured at a right angle to the base.",
          ["Rectangle: lw. Triangle: ½bh. Circle: πr².", "Lengths in cm, areas in cm², volumes in cm³."],
          "A triangle with base 6 and height 8: ½ · 6 · 8 = 24\nA circle with diameter 10: r = 5, area 25π"),
        S("Solids",
          "A box and a cylinder have the volume base area times height. A cone and a pyramid have one third of that. The surface area "
          "adds up all the outer faces.",
          ["Box: lwh. Cylinder: πr²h.", "Cone: ⅓πr²h. Sphere: (4/3)πr³."],
          "Cylinder with r = 3 and h = 5: π · 9 · 5 = 45π\nCone with the same measures: 45π/3 = 15π\nBox 2 by 3 by 4: volume 24, surface 2(6 + 8 + 12) = 52"),
        S("Take it apart",
          "Split a figure into rectangles, triangles and parts of circles and add their areas. Or start with a larger figure and take "
          "away what is missing.",
          ["Add the parts, or subtract the hole.", "Find missing side lengths first."],
          "A garden of 10 by 8 with a pond of 3 by 4:\n10 · 8 − 3 · 4 = 80 − 12 = 68"),
        S("Work back to a length",
          "If the area or the volume is given, write the formula with the numbers you know and solve for the length.",
          ["Put in what you know, then solve.", "For r², take the square root at the end."],
          "A cylinder has the volume 72π and the height 8.\n72π = πr² · 8\nr² = 9, so r = 3"),
        S("Scale factor",
          "If every length is multiplied by k, areas are multiplied by k² and volumes by k³. Angles stay as they are.",
          ["Lengths · k, areas · k², volumes · k³."],
          "All edges of a box are made 3 times as long.\nThe surface becomes 9 times as large, the volume 27 times."),
    ]),
    "circles": ("Circles", [
        S("Around it and inside it",
          "The circumference is 2πr and the area πr². If the diameter is given, halve it first. Answers usually keep π.",
          ["Circumference: 2πr. Area: πr².", "The radius is half of the diameter."],
          "Diameter 12: r = 6\nCircumference 2π · 6 = 12π\nArea π · 36 = 36π"),
        S("Arcs and sectors",
          "A central angle cuts out a part of the circle. The arc is the same part of the circumference, and the sector the same part of "
          "the area. In radians, the arc is simply r times the angle.",
          ["Part = angle/360°.", "360° = 2π radians, so 180° = π radians."],
          "r = 6 and a central angle of 60°: the part is 60/360 = 1/6\nArc: 12π/6 = 2π. Sector: 36π/6 = 6π\nIn radians: 60° = π/3, and 6 · π/3 = 2π."),
        S("Angles and tangents",
          "An angle with its vertex on the circle is half of the central angle over the same arc. An angle over a diameter is 90°. A "
          "tangent line meets the radius at a right angle.",
          ["Inscribed angle = ½ central angle.", "Radius and tangent: 90°, so use the Pythagorean theorem."],
          "A tangent of length 12 from P to a circle with radius 5:\nthe distance from P to the center is √(12² + 5²) = √169 = 13"),
        S("The equation of a circle",
          "(x − h)² + (y − k)² = r² is the circle with center (h, k) and radius r. The points on the circle are exactly those that make "
          "it true. If the circle moves, only h and k change.",
          ["Signs flip: (x + 2)² means h = −2.", "The right side is r², not r."],
          "(x − 3)² + (y + 1)² = 25: center (3, −1), radius 5\nIs (6, 3) on it? 3² + 4² = 9 + 16 = 25. Yes."),
        S("Find the center",
          "If the equation is multiplied out, complete the square for x and for y: add the square of half the number in front of each to "
          "both sides.",
          ["Half of it, squared, on both sides.", "Then read off the center and r²."],
          "x² − 6x + y² + 4y = 12\n(x² − 6x + 9) + (y² + 4y + 4) = 12 + 9 + 4\n(x − 3)² + (y + 2)² = 25\nCenter (3, −2), radius 5."),
    ]),
    "right_triangles": ("Right Triangles", [
        S("The Pythagorean theorem",
          "In a right triangle, the squares of the two legs add up to the square of the hypotenuse, the side opposite the right angle. "
          "For a missing leg, subtract.",
          ["a² + b² = c², with c the hypotenuse.", "3-4-5, 5-12-13 and 8-15-17 come up often, also doubled or tripled."],
          "Legs 6 and 8: √(36 + 64) = √100 = 10\nHypotenuse 13, leg 5: √(169 − 25) = √144 = 12"),
        S("Find the hidden right triangle",
          "The diagonal of a rectangle, the height of an isosceles triangle and a ladder against a wall all make right triangles. Draw "
          "one and mark the right angle.",
          ["The diagonal is the hypotenuse.", "The height of an isosceles triangle halves its base."],
          "An isosceles triangle has sides 13, 13 and base 10.\nHalf of the base is 5.\nHeight: √(169 − 25) = 12. Area: ½ · 10 · 12 = 60."),
        S("Two special triangles",
          "In a 45-45-90 triangle the legs are equal and the hypotenuse is leg · √2. In a 30-60-90 triangle the hypotenuse is twice the "
          "short leg, and the long leg is the short leg times √3.",
          ["45-45-90: x, x, x√2.", "30-60-90: x, x√3, 2x. The short leg is opposite 30°."],
          "An equilateral triangle of side 8 is cut in half.\nShort leg 4, hypotenuse 8, height 4√3.", YOUNG),
        S("Similar triangles",
          "Triangles with the same angles are similar: their sides have the same ratio. A line parallel to one side cuts off a similar "
          "triangle.",
          ["Match the sides that lie opposite equal angles.", "Same ratio for every pair of sides."],
          "A triangle 6-8-10 is similar to one whose longest side is 25.\nThe factor is 25/10 = 2.5.\nThe other sides are 15 and 20.", YOUNG),
    ]),
    "trigonometry": ("Trigonometry", [
        S("Sine, cosine, tangent",
          "For an acute angle of a right triangle, sine is the opposite side over the hypotenuse, cosine the adjacent side over the "
          "hypotenuse, tangent the opposite over the adjacent side. Which side is opposite depends on the angle.",
          ["sin = opp/hyp, cos = adj/hyp, tan = opp/adj.", "Find the hypotenuse first: it is opposite the right angle."],
          "Legs 5 (opposite A) and 12, hypotenuse 13:\nsin A = 5/13, cos A = 12/13, tan A = 5/12"),
        S("Find a side",
          "Choose the ratio that has the side you know and the side you want. Write it as an equation and solve.",
          ["Known side and wanted side decide the ratio.", "Side = ratio · other side."],
          "sin A = 3/5, and the hypotenuse is 20.\nopposite/20 = 3/5, so the opposite side is 12.\nThe adjacent side is √(400 − 144) = 16."),
        S("From one ratio to the others",
          "A ratio such as sin A = 7/25 lets you draw a triangle: opposite 7, hypotenuse 25. The Pythagorean theorem gives the third "
          "side, and with it every other ratio.",
          ["Draw the triangle.", "Third side by the Pythagorean theorem."],
          "sin A = 7/25: the third side is √(625 − 49) = 24\ncos A = 24/25, tan A = 7/24"),
        S("Two facts that save work",
          "Similar triangles have the same sines, cosines and tangents at corresponding angles, however large they are. And the two acute "
          "angles of a right triangle add to 90°, so the sine of one is the cosine of the other.",
          ["Equal angles: equal ratios.", "sin x° = cos(90° − x°)."],
          "sin 20° = cos 70°\nIf sin(2x)° = cos(x + 15)°, then 2x + x + 15 = 90, so x = 25.", PSATS),
        S("Radians and the unit circle",
          "Radians measure an angle by its arc: 180° is π radians. On the circle with radius 1 around (0, 0), the point at angle θ has "
          "the coordinates (cos θ, sin θ). That gives the signs of angles beyond 90°.",
          ["Degrees to radians: times π/180.", "x-coordinate = cosine, y-coordinate = sine."],
          "150° = 150π/180 = 5π/6\nIt lies 30° above the negative x-axis: cos 150° = −√3/2 and sin 150° = 1/2.", PSATS),
    ]),
    "word_problems": ("Word Problems", [
        S("From words to an equation",
          "Decide what x stands for and write it down. Turn each sentence into a sum, a product or an equation. 'Is' and 'equals' give "
          "the equals sign.",
          ["Fixed amount + rate · number = total.", "Name the unknown first."],
          "A fee of $20 and $15 an hour make $95.\n20 + 15h = 95\n15h = 75, so h = 5"),
        S("Two unknowns, one letter",
          "If one quantity is described by the other, write both with the same letter: '12 more than', 'three times as many', 'the next "
          "even number'.",
          ["12 more than x: x + 12.", "Three times as many as x: 3x."],
          "One number is 6 more than another, and their sum is 40.\nx + (x + 6) = 40\n2x = 34, so x = 17 and the greater one is 23."),
        S("Distance, speed, time",
          "Distance is speed times time, in matching units. When two travelers move toward each other, their speeds add up.",
          ["Distance = speed · time.", "30 minutes at miles per hour is 0.5 hour."],
          "Two trains start 300 miles apart and move toward each other at 70 and 80 miles per hour.\n70t + 80t = 300\nt = 300/150 = 2 hours"),
        S("Answer what is asked",
          "Before you choose, read the last sentence again. The wrong options are often a true number from the middle of the work: x "
          "instead of x + 6, hours instead of miles.",
          ["What unit does the answer have?", "Does the size make sense?"],
          "Maria is 4 times as old as her son. In 6 years she will be 3 times as old.\n4x + 6 = 3(x + 6)\nx = 12. The son is 12, and Maria is 48."),
    ]),
    "absolute_value": ("Absolute Value", [
        S("Distance from zero",
          "|x| is the distance of x from 0, so it is never negative. |−8| and |8| are both 8. Work out what stands between the bars "
          "first, then drop the sign.",
          ["|a| ≥ 0 for every a.", "The bars work like parentheses."],
          "|3 − 10| = |−7| = 7\n5 − |2 − 6| = 5 − 4 = 1"),
        S("Two cases",
          "If |expression| = 5, the expression is 5 or −5. Solve both equations. There are usually two solutions.",
          ["Write one equation for each sign.", "Check both answers."],
          "|2x − 3| = 11\n2x − 3 = 11 gives x = 7\n2x − 3 = −11 gives x = −4"),
        S("Isolate the bars first",
          "Get the absolute value alone on one side before you split it into two cases.",
          ["Add, subtract and divide first.", "Only then write the two cases."],
          "3|x + 1| − 4 = 11\n3|x + 1| = 15, so |x + 1| = 5\nx = 4 or x = −6"),
        S("None, one or two solutions",
          "An absolute value can equal 0 in one way only, and it can never be negative.",
          ["|…| = positive number: two solutions.", "|…| = 0: one. |…| = negative number: none."],
          "|x − 4| = 0: x = 4\n|x − 4| + 3 = 1 would need |x − 4| = −2: no solution"),
        S("Distance between two numbers",
          "|x − a| is the distance between x and a. So |x − a| = d has the solutions a − d and a + d, with a halfway between them.",
          ["Middle = sum of the solutions ÷ 2.", "d = half of the distance between them."],
          "Solutions 3 and 11: the middle is 14/2 = 7, the distance to it 4.\nThe equation is |x − 7| = 4."),
    ]),
    "exponential": ("Exponential Functions", [
        S("Times the same number, again and again",
          "A linear function adds the same amount in each step. An exponential function multiplies by the same factor in each step. In "
          "f(x) = a · bˣ, a is the value at x = 0 and b is the factor.",
          ["Same difference: linear. Same ratio: exponential.", "b > 1: growth. b between 0 and 1: decay."],
          "5, 15, 45, 135: each value is 3 times the one before.\nf(x) = 5 · 3ˣ, and f(3) = 5 · 27 = 135"),
        S("Percent growth",
          "Growth of 4% in each step means the factor 1.04; a loss of 15% means the factor 0.85. Start from the factor to read off the "
          "percent: 1.3 is an increase of 30%.",
          ["Factor = 1 + rate, or 1 − rate.", "Raise the factor to the number of steps; do not multiply by it."],
          "$2,000 at 5% a year, for 2 years:\n2,000 · 1.05² = 2,000 · 1.1025 = 2,205"),
        S("When a step takes several years",
          "If a quantity doubles every 3 years, then in t years it doubles t/3 times. The exponent counts the steps, not the years.",
          ["Exponent = time ÷ length of one step.", "Doubling every 3 years: a · 2^(t/3)."],
          "400 bacteria double every 3 hours.\nAfter 12 hours there are 12/3 = 4 doublings: 400 · 2⁴ = 6,400"),
        S("Read the graph",
          "The graph meets the y-axis at a, the starting value. Growth rises faster and faster. Decay falls quickly at first, then more and "
          "more slowly, and does not reach 0. Two neighboring points give the factor.",
          ["y-intercept = a.", "Factor = value at x = 1 ÷ value at x = 0."],
          "Points (0, 80) and (1, 40): a = 80 and b = 40/80 = 1/2\nf(x) = 80 · (1/2)ˣ, and f(3) = 80/8 = 10"),
        S("The form that shows it",
          "Exponent rules let you rewrite a function so that the number you need stands in it. (1.02)^(12t) is ((1.02)^12)^t, whose base is "
          "the factor for a whole year.",
          ["b^(nt) = (bⁿ)^t.", "a · bˣ = (a · b²) · b^(x − 2) shows the value at x = 2."],
          "2% growth each month: 1.02^12 is about 1.268\nThat is about 26.8% a year, not 24%.", YOUNG),
    ]),
    "two_way_tables": ("Two-Way Tables", [
        S("Rows, columns, totals",
          "A two-way table sorts people or things by two questions at once. Each cell counts those who belong to its row and its column. "
          "The totals stand at the edge; if one is missing, add or subtract to find it.",
          ["Cells of a row add up to its total.", "Fill in missing numbers first."],
          "Row total 50, one cell 18: the other cell is 50 − 18 = 32."),
        S("Which total goes below?",
          "The question names the group. 'Of all the students' means the grand total. 'Of the juniors' means the total of the juniors.",
          ["The words after 'of the' name the denominator.", "Then count those who fit within it."],
          "80 students: 30 juniors, of whom 12 cycle; 20 of all the students cycle.\nCyclists among all: 20/80 = 1/4\nCyclists among the juniors: 12/30 = 2/5"),
        S("Turned around, it is another question",
          "'The part of the juniors who cycle' and 'the part of the cyclists who are juniors' have the same number on top and different "
          "numbers below.",
          ["Same cell, different totals."],
          "12 juniors cycle; there are 30 juniors and 20 cyclists.\nOf the juniors: 12/30 = 40%\nOf the cyclists: 12/20 = 60%"),
        S("Compare shares, not counts",
          "To compare two groups of different size, work out the percent within each group.",
          ["Percent within a group = cell ÷ total of the group · 100."],
          "12 of 30 juniors and 15 of 50 seniors cycle.\nJuniors: 40%. Seniors: 30%.\nMore seniors cycle, but a greater share of the juniors does."),
    ]),
    "scatterplots": ("Scatterplots and Models", [
        S("The cloud of points",
          "Each point is one pair of values. If the points rise from left to right, the association is positive; if they fall, it is "
          "negative. The closer they lie to a line, the stronger the linear association.",
          ["Rising: positive. Falling: negative.", "Close to a line: strong."],
          "More hours of practice and fewer mistakes: a negative association."),
        S("Slope and intercept of the line",
          "In a line of best fit y = mx + b, m tells how much y changes on average for each 1 in x. b is the height of the line at x = 0.",
          ["m goes with 'for each'.", "b goes with 'when x is 0'."],
          "Predicted height y = 6x + 75 in centimeters, for a child of x years:\nabout 6 centimeters more for each year\nAt x = 5: 6 · 5 + 75 = 105"),
        S("A line from two points",
          "To find the equation of a drawn line, take two points on the line itself, not two data points. Find the slope, then b.",
          ["Slope = change in y ÷ change in x.", "Choose points that are easy to read."],
          "The line passes through (2, 12) and (6, 4).\nm = (4 − 12)/(6 − 2) = −2\n12 = −2 · 2 + b, so b = 16: y = −2x + 16"),
        S("Predicted and actual",
          "The line gives a prediction; the point gives what was measured. The difference tells how far the point lies above or below the "
          "line.",
          ["Actual − predicted > 0: the point lies above the line.", "To predict, put x into the equation."],
          "y = 3x + 5, and a data point (4, 20):\npredicted 3 · 4 + 5 = 17\n20 − 17 = 3 above the line", YOUNG),
        S("Line, parabola or exponential curve?",
          "Look at the shape. If the points go up by about the same amount each time, a line fits. If they turn, a parabola fits. If they "
          "rise faster and faster, or level off toward 0, an exponential curve fits.",
          ["Equal steps: linear.", "Turning point: quadratic.", "Equal factors: exponential."],
          "8, 4.1, 1.9, 1: each value is about half of the one before.\nAn exponential model fits: y = 8 · (1/2)ˣ, from x = 0.", YOUNG),
    ]),
    "nonlinear_equations": ("Nonlinear Equations and Systems", [
        S("Equations with a root",
          "Get the root alone, then square both sides. Squaring can bring in a number that does not solve the first equation, so put every "
          "answer back in.",
          ["Isolate, square, solve, check.", "A square root is never negative."],
          "√(x + 3) = x − 3\nx + 3 = x² − 6x + 9\nx² − 7x + 6 = 0, so x = 1 or x = 6\nx = 6: √9 = 3 and 6 − 3 = 3. Yes.\nx = 1: √4 = 2, but 1 − 3 = −2. No."),
        S("Equations with x in a denominator",
          "Multiply every term by the common denominator. A value that makes a denominator 0 cannot be a solution.",
          ["Multiply out the denominators.", "Rule out values that give 0 below."],
          "6/x + 1 = 4\n6/x = 3\n6 = 3x, so x = 2"),
        S("A line and a parabola",
          "Where the graphs meet, both equations give the same y. Set the two expressions equal and solve the quadratic equation. Each x "
          "gives a point.",
          ["Set them equal and bring everything to one side.", "Two, one or no points in common."],
          "y = x² and y = x + 6\nx² − x − 6 = 0\n(x − 3)(x + 2) = 0, so x = 3 or x = −2\nThe points are (3, 9) and (−2, 4)."),
        S("Solve a formula for a letter",
          "Treat the other letters as if they were numbers and undo the steps in reverse order.",
          ["Same steps as with numbers.", "If the letter occurs twice, collect it and factor it out."],
          "A = P(1 + rt), solved for r:\nA/P = 1 + rt\nA/P − 1 = rt\nr = (A/P − 1)/t\nWith A = 120, P = 100, t = 2: r = 0.2/2 = 0.1"),
        S("Rational expressions",
          "Factor before you cancel, and cancel only factors, never single terms. To add fractions, bring them to a common denominator.",
          ["(x² − 9)/(x − 3) = x + 3, for x ≠ 3.", "Cancel factors, not terms."],
          "1/x + 1/(x + 2) = (x + 2 + x)/(x(x + 2)) = (2x + 2)/(x(x + 2))\nWith x = 2: 1/2 + 1/4 = 3/4, and 6/8 = 3/4."),
    ]),
    "statistical_inference": ("Samples, Surveys and Experiments", [
        S("From a sample to everyone",
          "A random sample stands for the group it was drawn from. If 18 of 120 people in the sample cycle, about 15% of the whole group "
          "do. The estimate holds for that group only.",
          ["Estimate = share in the sample · size of the group.", "Drawn from one school: it says something about that school."],
          "18 of 120 students in a random sample cycle. The school has 1,000 students.\n18/120 · 1,000 = 150"),
        S("Margin of error",
          "A sample is never exact. The margin of error gives a range around the estimate in which the true value of the whole group "
          "plausibly lies. It says nothing about single people.",
          ["From estimate − margin to estimate + margin.", "A larger random sample gives a smaller margin."],
          "Estimate 56%, margin of error 4 percentage points:\nplausibly between 52% and 60%"),
        S("How was the sample chosen?",
          "Only a random choice from the whole group lets you speak about the whole group. Volunteers, friends or the visitors of one gym "
          "may differ from the others.",
          ["Random choice: you may generalize to the group it was drawn from.", "Volunteers: you may not."],
          "A survey at the door of a library asks how much people read. Its result cannot stand for the whole town."),
        S("Does one thing cause the other?",
          "If people are only observed, a study can show that two things go together. To show a cause, the researchers must assign people "
          "to the groups at random, because then the groups differ only by chance and by the treatment.",
          ["Observed only: association.", "Randomly assigned: cause and effect."],
          "People who sleep more score higher: association.\n80 volunteers put into two groups by lot, one of which sleeps longer: here a clear difference can be put down to the sleep."),
    ]),
    "angles_polygons": ("Lines, Angles and Triangles", [
        S("Angles that belong together",
          "Angles on a straight line add to 180°. Angles opposite each other where two lines cross are equal. The angles of a triangle add "
          "to 180°.",
          ["Vertical angles are equal.", "Angles on a line: 180°. In a triangle: 180°."],
          "Two angles of a triangle are 48° and 67°.\n180 − 48 − 67 = 65, so the third is 65°."),
        S("Parallel lines",
          "When a line crosses two parallel lines, it makes angles of only two sizes. All the acute ones are equal, and an acute and an "
          "obtuse one add to 180°.",
          ["Same size: equal. Different size: 180° together."],
          "One of the angles is 112°.\nThe others are 112° or 180° − 112° = 68°."),
        S("Isosceles triangles and exterior angles",
          "In a triangle with two equal sides, the angles opposite them are equal. If one side is extended, the outer angle equals the "
          "sum of the two inner angles that do not touch it.",
          ["Equal sides: equal angles opposite them.", "Exterior angle = sum of the two far angles."],
          "The angle between the equal sides is 40°.\nThe other two share 140°: 70° each.\nThe exterior angle next to one of them is 40° + 70° = 110°."),
        S("Congruent and similar",
          "Congruent triangles have equal sides and equal angles. Similar triangles have equal angles, and their sides have the same "
          "ratio. Two pairs of equal angles prove that triangles are similar. Two sides and the angle between them prove that they are "
          "congruent.",
          ["Similar: lengths times k, angles unchanged.", "Two sides and an angle that is not between them are not enough in general."],
          "Sides 6, 8, 10 and 9, 12, 15: 9/6 = 12/8 = 15/10 = 1.5, so the triangles are similar."),
        S("Write an equation",
          "When the angles are given with x, write down what they add up to and solve. Then see whether the question wants x or an angle.",
          ["Sum of the expressions = 180.", "Put x back in to get the angle."],
          "The angles of a triangle are 2x + 10, 3x and 50 degrees.\n5x + 60 = 180, so x = 24\nThe angles are 58°, 72° and 50°."),
    ]),
}


HARD = {
    "linear_equations": [
        S("Look for the short way",
          "Hard questions often ask for an expression, not for x. Compare it with what you have: it may be a multiple of it, and then you "
          "need not find x at all. Read the last line before you start.",
          ["Ask first: what is wanted?", "Multiply or divide the whole equation to get there."],
          "If 4x + 6 = 15, what is the value of 12x + 18?\n1. 12x + 18 is 3 times 4x + 6.\n2. So it is 3 · 15 = 45. There is no need for x."),
        S("An unknown constant",
          "A letter such as a or k stands for a fixed number that you find from a condition: a point on the line, a slope, or the number "
          "of solutions. Turn the condition into an equation for that letter.",
          ["Point on the line: put in both coordinates.", "Parallel: set the slopes equal."],
          "The line kx + 3y = 12 is parallel to y = 2x + 5. What is k?\n1. Solve for y: y = −(k/3)x + 4.\n2. Equal slopes: −k/3 = 2.\n3. k = −6"),
    ],
    "linear_inequalities": [
        S("Two conditions at once",
          "Write one inequality for each condition. Often the two limits meet at a corner, and one of the numbers must be whole. Find the "
          "limit, then test the whole number next to it.",
          ["One inequality for each 'at most' and 'at least'.", "Test your answer in every inequality."],
          "Tables hold 8 and booths hold 4. A room has space for at most 10 of them and must seat at least 60. What is the least number of tables?\n"
          "1. t + b ≤ 10 and 8t + 4b ≥ 60\n2. With all 10 used, b = 10 − t: 8t + 40 − 4t ≥ 60\n3. 4t ≥ 20, so t ≥ 5\n4. Check: 5 · 8 + 5 · 4 = 60."),
        S("Find a constant from the points",
          "If all the points in a table must be solutions, solve the inequality for the unknown constant. Each point gives a limit, and "
          "the strictest one counts.",
          ["Put in each point.", "Keep the limit that includes all the others."],
          "All of (1, 4), (2, 9) and (3, 8) fit y < 2x + k. What is the least integer k?\n1. k > y − 2x: the points give 2, 5 and 2.\n2. k must be greater than 5.\n3. The least integer is 6.", YOUNG),
    ],
    "systems_of_equations": [
        S("Ask for x + y",
          "If the question wants a sum such as x + y or 5x + 5y, try adding or subtracting the two equations before you solve for each "
          "letter.",
          ["Add the equations and look at the result.", "Then divide if you need to."],
          "3x + 2y = 17 and 2x + 3y = 13. What is x + y?\n1. Add: 5x + 5y = 30\n2. Divide by 5: x + y = 6"),
        S("A constant that leaves no solution",
          "Two lines have no common point when their slopes are equal and their intercepts differ. So the numbers in front of x and y have "
          "the same ratio in both equations, and the right sides do not.",
          ["Compare the two equations term by term.", "For infinitely many solutions, the right side has the same ratio too."],
          "3x + ky = 8 and 6x + 10y = 5 have no solution. What is k?\n1. 6 is twice 3, so 10 must be twice k.\n2. k = 5\n3. Twice 8 is 16, not 5: the lines are different.", YOUNG),
    ],
    "functions": [
        S("Find the constants of a rule",
          "Each point that is given makes one equation. With two unknown constants you need two points. Subtracting the equations often "
          "removes one of them.",
          ["f(3) = 21 means: put in 3, get 21.", "As many equations as unknown letters."],
          "f(x) = ax² + b, f(1) = 5 and f(3) = 21. What is f(2)?\n1. a + b = 5 and 9a + b = 21\n2. Subtract: 8a = 16, so a = 2 and b = 3\n3. f(2) = 2 · 4 + 3 = 11"),
        S("A moved graph, step by step",
          "For g(x) = f(x − 3) + 2, take each point of f, move it 3 to the right and 2 up. To find where g is 0, find where f is −2 and "
          "then move those points.",
          ["Inside: x moves against the sign.", "Outside: y moves with the sign."],
          "(4, 7) lies on the graph of f, and g(x) = f(x + 1) − 5.\n1. x + 1 = 4 at x = 3\n2. g(3) = f(4) − 5 = 7 − 5 = 2\n3. So (3, 2) lies on the graph of g.", YOUNG),
    ],
    "quadratics": [
        S("Exactly one solution",
          "'Touches', 'meets at exactly one point' and 'has one real solution' all mean b² − 4ac = 0. For a line and a parabola, first "
          "set the two expressions equal and bring everything to one side.",
          ["One point in common: b² − 4ac = 0.", "None: less than 0. Two: greater than 0."],
          "y = x² + 6x + c touches the line y = 2x + 1. What is c?\n1. x² + 6x + c = 2x + 1, so x² + 4x + c − 1 = 0\n2. 4² − 4(c − 1) = 0\n3. c − 1 = 4, so c = 5", YOUNG),
        S("Sum and product without solving",
          "The solutions of ax² + bx + c = 0 add up to −b/a and multiply to c/a. If a question asks for the sum or the product, you need "
          "not solve the equation.",
          ["Sum = −b/a. Product = c/a.", "Bring the equation to '= 0' first."],
          "2x² − 14x + 9 = 0. What is the sum of the solutions?\n1. a = 2, b = −14\n2. Sum = 14/2 = 7. The product is 9/2."),
    ],
    "exponents_radicals": [
        S("One base for everything",
          "Write every number as a power of the same small base, use the three rules, and compare exponents at the end.",
          ["4, 8, 16 and 32 are powers of 2.", "9, 27 and 81 are powers of 3."],
          "4^(x + 1) = 8^(x − 1). What is x?\n1. 2^(2x + 2) = 2^(3x − 3)\n2. 2x + 2 = 3x − 3\n3. x = 5\nCheck: 4⁶ = 4,096 and 8⁴ = 4,096."),
        S("Several roots in one expression",
          "Turn each root into a power with a fraction, then add or subtract the fractions. Turn the result back only at the end.",
          ["ⁿ√(xᵐ) = x^(m/n).", "Bring the exponents to one denominator."],
          "√x · ³√(x²), for x > 0\n1. x^(1/2) · x^(2/3)\n2. 1/2 + 2/3 = 3/6 + 4/6 = 7/6\n3. x^(7/6)\nWith x = 64: 8 · 16 = 128, and 2⁷ = 128.", PSATS),
    ],
    "polynomials": [
        S("Match the coefficients",
          "If two expressions are equal for every x, the numbers in front of x², of x and the constants must agree one by one. Multiply "
          "out, then compare.",
          ["Compare x² with x², x with x, number with number.", "Start with the part that has one unknown."],
          "(ax + 3)(2x − 5) = 8x² + bx − 15 for all x. What is b?\n1. x²-terms: 2a = 8, so a = 4\n2. x-terms: −5a + 6 = −20 + 6 = −14\n3. b = −14"),
        S("Factor when x² has a number in front",
          "For ax² + bx + c, find two numbers that multiply to a · c and add to b. Split the middle term with them and factor in pairs.",
          ["Product a · c, sum b.", "Take out a common factor of all the terms first."],
          "6x² + 7x − 20\n1. 6 · (−20) = −120; 15 and −8 multiply to −120 and add to 7\n2. 6x² + 15x − 8x − 20 = 3x(2x + 5) − 4(2x + 5)\n3. = (3x − 4)(2x + 5)"),
        S("The graph of a simple rational function",
          "y = c/(x − p) + q breaks at x = p, where the denominator is 0. Far to the left and right the fraction is almost 0, so y comes "
          "close to q.",
          ["Break: where the denominator is 0.", "Far out: y is close to the number added."],
          "y = 3/(x − 2) + 1\nIt breaks at x = 2 and comes close to y = 1.\nAt x = 5: 3/3 + 1 = 2. At x = 0: −1.5 + 1 = −0.5.", YOUNG),
    ],
    "ratios_percentages_units": [
        S("Several changes in a row",
          "Multiply the factors. Two changes of 20% are not one change of 40%, and an increase followed by the same decrease does not "
          "bring you back.",
          ["One factor for each step.", "Compare the product with 1."],
          "A price rises by 20% and then falls by 20%.\n1. 1.2 · 0.8 = 0.96\n2. It is 96% of the first price: 4% lower.\n3. If it is now $48, it was 48/0.96 = 50 dollars."),
        S("Convert two units",
          "Change one unit at a time and write the units down. For square units use the factor twice: 1 yard is 3 feet, so 1 square yard "
          "is 9 square feet.",
          ["One fraction for each unit.", "Square units: the factor squared."],
          "60 miles per hour in feet per second (1 mile = 5,280 feet)\n1. 60 · 5,280 = 316,800 feet per hour\n2. 316,800/3,600 = 88 feet per second"),
    ],
    "proportions": [
        S("Chain two rates",
          "If one rate leads to another, multiply them step by step and keep the units in view. Each step cancels one unit.",
          ["Write the unit next to every number.", "Divide when the unit you want is below."],
          "A pump fills 15 liters in 2 minutes. A tank holds 600 liters, and electricity costs $0.12 for each minute.\n1. 600 · 2/15 = 80 minutes\n2. 80 · 0.12 = 9.60 dollars"),
        S("Work with total amounts",
          "If more workers need less time, the product stays the same: workers times hours is the work to be done. Find the product first.",
          ["Workers · hours = work.", "Speed · time = distance."],
          "4 painters need 6 hours. How long do 3 painters need?\n1. 4 · 6 = 24 painter-hours\n2. 24/3 = 8 hours"),
    ],
    "data_analysis": [
        S("Plan the steps",
          "Write down what you want, what you need for it, and which numbers of the table give it. Keep the numbers of each step; the last "
          "step is often a percent or a comparison.",
          ["Goal first, then the way back to the table.", "Round only at the end."],
          "Sales in thousands: 2021: 40, 2022: 50, 2023: 65. By how many percentage points was the growth in 2023 greater than in 2022?\n1. 2022: 10/40 = 25%\n2. 2023: 15/50 = 30%\n3. 30 − 25 = 5 percentage points"),
        S("Means of groups",
          "You cannot simply average two means if the groups differ in size. Go back to the totals.",
          ["Total = mean · size of the group.", "Mean of all = sum of the totals ÷ number of all."],
          "12 people have a mean of 80 and 18 people a mean of 90.\n1. 12 · 80 = 960 and 18 · 90 = 1,620\n2. 2,580/30 = 86, not 85"),
    ],
    "statistics": [
        S("What changes, what stays?",
          "Many hard questions change one value or all of them and ask what happens. Try it with a few easy numbers. The mean uses every "
          "value; the median only the middle; the range only the two ends.",
          ["All values + 5: mean and median + 5, range unchanged.", "All values · 2: mean, median and range · 2."],
          "2, 4, 9: mean 5, median 4, range 7\nReplace 9 by 15: mean 21/3 = 7, median 4, range 13\nAdd 5 to all: 7, 9, 14: mean 10, median 9, range 7"),
        S("Values you do not know",
          "Turn the mean into a total and the median into a place in the order. Then ask how large or how small the unknown values can be.",
          ["Mean → total.", "For the greatest possible value, make the others as small as allowed."],
          "Five different positive whole numbers have a mean of 8 and a median of 7. What is the greatest possible value?\n1. Total: 5 · 8 = 40\n"
          "2. Make the others small: 1, 2, 7, 8\n3. 40 − 18 = 22"),
    ],
    "probability": [
        S("An unknown number of things",
          "Write the probability as a fraction with x in it. If things are added, they change the total as well.",
          ["Favorable and total both change.", "Multiply across to solve."],
          "A bag has 6 red and 9 blue marbles. How many red ones must be added so that P(red) = 1/2?\n1. (6 + x)/(15 + x) = 1/2\n2. 12 + 2x = 15 + x\n3. x = 3\nCheck: 9/18 = 1/2."),
        S("Find the group, then count",
          "In a long description, mark the group that the probability is about. Fill a small table with the numbers and read the answer "
          "from it.",
          ["Draw a table with totals.", "The group goes below the line."],
          "Of 200 members, 60% are adults. 25% of the adults and 50% of the others swim. What part of the swimmers are adults?\n"
          "1. 120 adults, 80 others\n2. Swimmers: 30 and 40, together 70\n3. 30/70 = 3/7"),
    ],
    "area_volume": [
        S("From one measure to another",
          "Write down the formula for what is given and solve it for the length. Then use that length in the formula for what is wanted.",
          ["Given → length → wanted.", "Keep π and roots until the end."],
          "A cube has a surface area of 150. What is its volume?\n1. 6s² = 150, so s² = 25 and s = 5\n2. 5³ = 125"),
        S("Scale factor backward",
          "From two volumes, take the cube root of their ratio to get the ratio of the lengths. From two areas, take the square root.",
          ["Ratio of areas k² → k.", "Ratio of volumes k³ → k."],
          "Two cones of the same shape have the volumes 16 and 54. The smaller one is 6 tall. How tall is the larger one?\n1. 54/16 = 27/8\n2. k = 3/2\n3. 6 · 3/2 = 9"),
    ],
    "circles": [
        S("A circle in the xy-plane",
          "Sketch the center and the radius. A distance between two points is a right triangle: √((change in x)² + (change in y)²). The "
          "midpoint of a diameter is the center.",
          ["Center = midpoint of a diameter.", "Radius = distance from the center to any point on the circle."],
          "(1, 2) and (7, 10) are the ends of a diameter.\n1. Center: (4, 6)\n2. r² = 3² + 4² = 25\n3. (x − 4)² + (y − 6)² = 25"),
        S("Chords, arcs and right angles",
          "Draw the radii to the ends of a chord: they make an isosceles triangle. The line from the center to the middle of the chord "
          "meets it at a right angle.",
          ["Half of the chord, the distance and the radius make a right triangle."],
          "Radius 10, chord 16. How far is the chord from the center?\n1. Half of the chord: 8\n2. √(100 − 64) = √36 = 6"),
    ],
    "right_triangles": [
        S("Two triangles, one side",
          "In many figures two right triangles share a side. Use the first triangle to find the shared side, then go on to the second. "
          "Write the lengths into the figure.",
          ["Find the shared side first.", "Leave roots as they are until the end."],
          "A height splits a triangle. It is 12 long, and the two slanted sides are 13 and 20.\n1. 169 − 144 = 25, so one part of the base is 5\n2. 400 − 144 = 256, so the other part is 16\n3. The base is 5 + 16 = 21, the area ½ · 21 · 12 = 126."),
        S("From an area or a perimeter",
          "Give the unknown sides letters and write down everything that is known about them. The Pythagorean theorem is one equation; the "
          "area or the perimeter is the other.",
          ["Two unknown sides need two equations."],
          "One leg is 7 more than the other, and the hypotenuse is 13. What is the area?\n1. x² + (x + 7)² = 169\n2. 2x² + 14x − 120 = 0, so x² + 7x − 60 = 0\n3. (x − 5)(x + 12) = 0, so the legs are 5 and 12\n4. ½ · 5 · 12 = 30"),
    ],
    "trigonometry": [
        S("Scale the triangle",
          "A ratio gives the shape, one length gives the size. Write the three sides as multiples of the same number k.",
          ["sin A = 5/13: sides 5k, 12k, 13k.", "The given length tells you k."],
          "tan A = 3/4, and the hypotenuse is 35. What is the area?\n1. Sides 3k, 4k, 5k with 5k = 35, so k = 7\n2. Legs 21 and 28\n3. ½ · 21 · 28 = 294"),
        S("Same size, other sign",
          "Outside the first quadrant, find the angle to the x-axis. It gives the size of the sine and the cosine; the place on the unit "
          "circle gives the sign.",
          ["Left of the y-axis: cosine negative.", "Below the x-axis: sine negative."],
          "cos(4π/3)\n1. 4π/3 = 240°, which is 60° past 180°\n2. cos 60° = 1/2\n3. The point lies on the left, so cos(4π/3) = −1/2.", PSATS),
    ],
    "word_problems": [
        S("Make a small table",
          "With two people, two times or two mixtures, make a table: a row for each and a column for rate, time and amount. Fill in what is "
          "known, call one unknown x, and write the others with it. The last column gives the equation.",
          ["Rate · time = amount in every row.", "The equation usually adds or compares the last column."],
          "Ana drives at 50 miles per hour. Ben starts 1 hour later at 70. After how many hours does Ben catch up?\n1. Ben drives x hours, Ana x + 1\n2. 70x = 50(x + 1)\n3. 20x = 50, so x = 2.5"),
        S("Mixtures and rates that change",
          "For a mixture, the amount of the pure substance adds up. For a price that changes after a limit, handle the two parts one after "
          "the other.",
          ["Percent · amount for each part.", "Split the quantity at the limit."],
          "How much of a 30% solution must go into 40 liters of a 10% solution to make 15%?\n1. 0.3x + 4 = 0.15(x + 40)\n2. 0.3x + 4 = 0.15x + 6\n3. 0.15x = 2, so x = 40/3, about 13.3 liters"),
    ],
    "absolute_value": [
        S("Build the equation from its solutions",
          "The number in the middle of the two solutions goes into the bars, and the distance to it stands on the other side.",
          ["Middle = (first + second) ÷ 2.", "Distance = (second − first) ÷ 2."],
          "|x − a| = b has the solutions −2 and 8. What is a + b?\n1. a = 6/2 = 3\n2. b = 10/2 = 5\n3. a + b = 8"),
        S("How many solutions, depending on k",
          "Isolate the bars and look at the other side. Its sign decides.",
          ["Positive: two. Zero: one. Negative: none."],
          "For what k does 2|x − 1| + k = 7 have exactly one solution?\n1. |x − 1| = (7 − k)/2\n2. The right side must be 0: k = 7"),
    ],
    "exponential": [
        S("Find a and b from two points",
          "Divide the two values: the starting value a drops out, and a power of b is left.",
          ["f(5)/f(2) = b³.", "Then put b back in to find a."],
          "f(x) = a · bˣ, f(1) = 12 and f(3) = 108. What is f(0)?\n1. 108/12 = 9 = b², so b = 3\n2. a · 3 = 12, so a = 4\n3. f(0) = 4"),
        S("From one period to another",
          "Growth over several periods multiplies. For a shorter period, take the root: the factor for a month is the 12th root of the "
          "factor for a year.",
          ["n periods: bⁿ.", "One n-th of a period: b^(1/n)."],
          "A sample halves every 8 days. What part is left after 24 days, and after 4 days?\n1. 24/8 = 3 steps: (1/2)³ = 1/8\n2. 4/8 = 1/2 step: (1/2)^(1/2), about 0.71", PSATS),
    ],
    "two_way_tables": [
        S("Fill the table from percents",
          "Choose a handy number for all the people, such as 100 or 1,000, if none is given. Work out each group, then each cell, and read "
          "off the answer.",
          ["Percent of what? Look for the group.", "Row by row, with totals."],
          "40% of the members are under 18. 30% of those and 10% of the others play chess. What percent of the chess players are under 18?\n1. Of 100: 40 and 60\n2. Chess: 12 and 6, together 18\n3. 12/18 = 2/3, about 67%"),
        S("A missing number from a probability",
          "Write the probability as a fraction with the unknown cell in it. Remember that the unknown may stand in a total too.",
          ["Cell ÷ total of the named group.", "Multiply across to solve."],
          "15 boys and x girls take art. A student chosen from the art class is a girl with probability 5/8. What is x?\n1. x/(15 + x) = 5/8\n2. 8x = 75 + 5x\n3. 3x = 75, so x = 25"),
    ],
    "scatterplots": [
        S("What a line does not say",
          "A line of best fit describes the data on average, within the range of the data. It does not give exact values, and it does not "
          "show that x causes y.",
          ["'About' and 'on average' belong in the interpretation.", "Far outside the data, a prediction is unsafe."],
          "y = 2.4x + 30 for plants of 1 to 10 weeks.\n2.4: about 2.4 centimeters more for each week, on average.\nAt x = 6: 2.4 · 6 + 30 = 44.4", YOUNG),
    ],
    "nonlinear_equations": [
        S("How often do they meet?",
          "Set the two expressions equal and bring everything to one side. The number of solutions of that equation is the number of points "
          "in common.",
          ["b² − 4ac > 0: two points.", "b² − 4ac = 0: one. b² − 4ac < 0: none."],
          "y = x² − 4x + 7 and y = 2x + k meet at exactly one point. What is k?\n1. x² − 6x + 7 − k = 0\n2. 36 − 4(7 − k) = 0\n3. 7 − k = 9, so k = −2"),
        S("A letter that occurs twice",
          "To solve a formula for a letter that stands in two places, multiply out, collect its terms on one side and factor it out.",
          ["Clear the fractions first.", "Factor out the letter, then divide."],
          "y = x/(x + 2), solved for x:\n1. y(x + 2) = x, so xy + 2y = x\n2. 2y = x − xy = x(1 − y)\n3. x = 2y/(1 − y)\nCheck with x = 2: y = 1/2, and 1/(1/2) = 2."),
    ],
    "statistical_inference": [
        S("Three questions for every study",
          "Who was asked, and how were they chosen? Were they only observed, or were they assigned to groups at random? The first answer "
          "tells about whom you may speak, the second whether you may speak of a cause.",
          ["Random sample → the whole group.", "Random assignment → cause and effect.", "Neither → only the people in the study."],
          "60 volunteers from one gym are put into two groups by lot. One group drinks more water and sleeps better.\n1. Volunteers from one gym: do not generalize to all adults.\n"
          "2. Assigned by lot: the water plausibly made the difference for these people."),
        S("Compare two estimates",
          "Write each estimate as an interval. If the intervals overlap, the two values may be equal in the whole group. To make the "
          "margin smaller, the researchers need a larger random sample.",
          ["Estimate ± margin gives the interval.", "Overlap: no safe difference."],
          "Party A: 48% ± 3, so 45% to 51%\nParty B: 44% ± 3, so 41% to 47%\nThe intervals overlap from 45% to 47%."),
    ],
    "angles_polygons": [
        S("Go from angle to angle",
          "Write into the figure every angle that follows from the given ones: vertical angles, angles on a line, parallel lines, the "
          "triangle sum. One of them leads to the angle you want.",
          ["Mark equal angles.", "Look for a triangle with two known angles."],
          "Lines k and m are parallel. A triangle has one side on m, and an angle of 50° at m. At the top, on k, its other side makes an angle of 60° with k.\n"
          "1. The 60° angle at k appears again at m.\n2. The triangle has 50° and 60° at m.\n3. The angle at the top is 180 − 50 − 60 = 70°.", YOUNG),
        S("Enough to prove it?",
          "Ask what fixes the triangle. Three sides do. Two sides with the angle between them do. Two angles fix the shape, and with one "
          "side also the size. Two sides with an acute angle elsewhere can fit two triangles.",
          ["Congruent: SSS, SAS, ASA.", "Similar: two pairs of equal angles."],
          "AB = DE and angle A = angle D are known.\nAC = DF is enough, because the angle lies between the two sides.\nBC = EF is not enough.", YOUNG),
    ],
}


def _keep(screens, exam_id):
    return [s for s, out in screens if exam_id not in out]


def cards(exam_id: str) -> dict:
    """skill -> the card of one test: its first screen is the summary of the whole card."""
    out = {}
    for skill, (title, screens) in CARDS.items():
        kept = _keep(screens, exam_id)
        out[skill] = {"title": title, "body": kept[0]["body"], "key_points": kept[0]["key_points"], "screens": kept}
    return out


def hard(exam_id: str) -> dict:
    """skill -> the screens that only the hard lesson has."""
    found = {skill: _keep(screens, exam_id) for skill, screens in HARD.items()}
    return {skill: screens for skill, screens in found.items() if screens}
