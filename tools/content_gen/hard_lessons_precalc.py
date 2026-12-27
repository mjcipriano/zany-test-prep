"""Hard-tier teaching screens for AP Precalculus: how to plan a problem of several steps.

The format and the hook are in hard_lessons.py; how a skill's screens are laid out is described in
hard_lessons_calc.py. The numbers are worked out again in tools/tests/test_hard_lessons_math.py, and the
sources for what is said about the exam are in docs/fact-checks/v320-hl-math.md.
"""
from __future__ import annotations

from .hard_lessons import screen
from .hard_lessons_calc import steps

EXAMS = ("apprecalc",)      # polynomials, exponential, logarithms and sequences are SAT or ACT skills too


HARD = {
    # ------------------------------------------------------------------ Unit 1
    "rates_of_change": [
        screen("Plan: two questions, one table",
               "Is f increasing? Look at the outputs. Is the rate of change of f increasing? Look at the average rates over "
               "successive intervals and compare them with their signs. The two answers do not depend on each other: a "
               "falling function can have an increasing rate of change.",
               ["The rates −9, −5, −2 are increasing, because −2 is greater than −9. The function is still falling.",
                "Rates of change increasing: concave up. Rates of change decreasing: concave down.",
                "On a graph with a break, the filled dot gives the value of f to use."]),
        screen("Example: steps of different widths",
               "The inputs are not equally spaced, so the changes in the outputs cannot be compared yet. Turn each change into "
               "a rate first.",
               ["Rate = change in f divided by change in x, one for each interval.",
                "Slip: comparing the changes −12, −5, −8. They show no pattern, because the widths differ."],
               steps("At x = 0, 2, 3, 7, f(x) is 40, 28, 23, 15. Is f increasing or decreasing, and is its rate of change increasing "
                     "or decreasing?",
                     "1. The outputs fall, so f is decreasing on these values.",
                     "2. The widths are 2, 1, 4 and the changes are −12, −5, −8.",
                     "3. The rates are −12/2 = −6, −5/1 = −5 and −8/4 = −2.",
                     "4. −6 < −5 < −2, so the rate of change is increasing.",
                     "Check: the graph falls less and less steeply, which is concave up.")),
        screen("Put an average rate into words",
               "A correct sentence names the quantity, says rose or fell, gives the rate with units and the interval, and uses "
               "“on average.” It says nothing about one moment. An average rate also gives an estimate between "
               "two known values: start at one and move along at that rate.",
               ["Units: units of the output per unit of the input, such as grams per minute.",
                "A negative rate and the word “fell” say the same thing. Do not write “fell by −12.”"],
               steps("M(t) is the mass, in grams, of melting ice after t minutes. M(5) = 820 and M(20) = 640. Interpret the average "
                     "rate of change and use it to estimate M(10).",
                     "1. (640 − 820)/(20 − 5) = −180/15 = −12.",
                     "2. From t = 5 to t = 20 the mass fell by 12 grams per minute on average.",
                     "3. From t = 5 to t = 10 is 5 minutes: 820 − 5(12) = 760 grams.",
                     "Check: 760 lies between 640 and 820.")),
    ],
    "polynomials": [
        screen("Plan: list every zero, then count",
               "The least degree is the number of zeros that the facts force, counted with multiplicity. Write a list and take "
               "one fact at a time. The graph touches the axis at c without crossing: write c twice. A zero a + bi: add "
               "a − bi. An even function: add the opposite of every zero in the list.",
               ["After each new zero, go back to the earlier facts. With p even, a double zero at 7 needs one at −7.",
                "Only real zeros are x-intercepts. A factor such as x² + 5 has no real zeros.",
                "The remainder when p(x) is divided by x − c is p(c). It is 0 exactly when x − c is a factor."]),
        screen("Example: one zero leads to others",
               "Only two zeros are given. Each fact about p adds more, and the last fact has to be applied to the whole list.",
               ["For a nonreal zero of an even function, both the conjugate and the opposites are zeros.",
                "Slip: counting the opposite of 3 only once. The graph touches the axis there too."],
               steps("p has real coefficients and is even. Its graph touches the x-axis at x = 3 without crossing, and 2 + i is a "
                     "zero. What is the least possible degree?",
                     "1. It touches at 3: 3, 3.",
                     "2. p is even: −3, −3.",
                     "3. The conjugate: 2 + i, 2 − i.",
                     "4. p is even: −2 − i, −2 + i.",
                     "5. That is 8 zeros, so the degree is at least 8.",
                     "Check: (x² − 9)²(x⁴ − 6x² + 25) is even, has degree 8 and has all these zeros.")),
        screen("Differences show the degree",
               "With equal steps in x, take differences of the outputs, then differences of those, until they are all equal. If "
               "the third differences are the first to be constant, the degree is 3. For steps of 1 and leading coefficient a, that "
               "constant is n!·a for degree n: 2a for degree 2, 6a for degree 3.",
               ["To extend the table, work back: add the constant difference, then the next row, up to the outputs.",
                "Steps of 2 instead of 1: the constant is n!·a·2ⁿ."],
               steps("At x = 0, 1, 2, 3, 4, a cubic p has the values 3, 4, 15, 48, 115. Find its leading coefficient and p(5).",
                     "1. First differences: 1, 11, 33, 67.",
                     "2. Second: 10, 22, 34. Third: 12, 12.",
                     "3. 6a = 12, so a = 2.",
                     "4. Go on: 34 + 12 = 46, then 67 + 46 = 113, then 115 + 113 = 228 = p(5).",
                     "Check: p(x) = 2x³ − x² + 3 fits the table, and 2(125) − 25 + 3 = 228.")),
    ],
    "function_models": [
        screen("Plan: inside for x, outside for y",
               "For g(x) = a·f(bx + c) + d, do two separate jobs. Outputs: multiply by a, then add d. Inputs: bx + c is what f "
               "receives. Set it equal to the input you know, or put it between the ends of the domain of f, and solve for x.",
               ["Point (p, q) on f: solve bx + c = p for the new x. The new y is aq + d.",
                "a and d change the range only. b and c change the domain only.",
                "A negative a turns the range over: the least output becomes the greatest."]),
        screen("Example: a new domain and a new range",
               "Two questions, two calculations that do not mix. The numbers inside f never touch the range, and the numbers "
               "outside never touch the domain.",
               ["Do the same to all three parts of the inequality.",
                "Slip: doubling the ends of the domain. The input 2x − 4 has to equal them, so you halve."],
               steps("The domain of f is −4 ≤ x ≤ 10 and its range is 1 ≤ y ≤ 6. Find both for g(x) = −2f(2x − 4) + 3.",
                     "1. Inputs: −4 ≤ 2x − 4 ≤ 10.",
                     "2. Add 4 and halve: 0 ≤ x ≤ 7. This is the domain.",
                     "3. Outputs times −2: from −12 to −2.",
                     "4. Add 3: −9 ≤ y ≤ 1. This is the range.",
                     "Check: x = 7 gives f the input 2(7) − 4 = 10, the end of its domain.")),
        screen("Choose a model and give the reason",
               "Ask how the output changes for equal steps of the input.\n"
               "The same amount added: linear.\n"
               "A product of two linear quantities, such as price times number sold: quadratic.\n"
               "The same factor each time: exponential.\n"
               "A rule that changes at some input: piecewise.",
               ["Past a limit L, charge the old price for L and the new price only for x − L.",
                "The two pieces of a cost agree at the limit. Use that as a check.",
                "Known zeros and one more point: write a(x − r)(x − s) and use the point to find a.",
                "A graph crosses the x-axis at a single zero and touches it at a double one. Nonreal zeros come in pairs a ± bi."],
               steps("A garage charges $4 an hour for the first 3 hours and $2.50 for each hour after that. Write the cost C(t) for "
                     "t > 3. What do 7 hours cost?",
                     "1. The first 3 hours: 4(3) = 12.",
                     "2. The rest is t − 3 hours: 2.5(t − 3).",
                     "3. C(t) = 12 + 2.5(t − 3) = 2.5t + 4.5.",
                     "4. C(7) = 17.5 + 4.5 = $22.",
                     "Check: at t = 3 the formula gives 7.5 + 4.5 = 12, the same as the first rule.")),
    ],
    "rational_asymptotes": [
        screen("Plan: factor for near, divide for far",
               "Factor to see what happens near a point: a common factor is a hole, a factor left on the bottom is a vertical "
               "asymptote. Divide to see what happens far out: the quotient is the asymptote, level or slant, and the sign of "
               "the fraction left over says whether the graph is above it or below it.",
               ["Same degree: divide the leading coefficients. Top one higher: a slant line. Bottom higher: y = 0.",
                "The height of a hole: cancel, then put in the x of the hole.",
                "In a mixture, the horizontal asymptote is the strength of what is being added: approached, never reached."]),
        screen("Example: above or below the slant line",
               "The degree on top is one more than on the bottom, so there is a slant asymptote. Division gives the line and a "
               "leftover fraction, and that fraction answers the rest.",
               ["Large positive x: the leftover is small, but its sign puts the graph on one side of the line.",
                "Slip: dividing only the leading terms. That gives the slope 2 but loses the + 1."],
               steps("Find the slant asymptote of f(x) = (2x² − 3x + 4)/(x − 2). Is the graph above or below it for large x?",
                     "1. 2x² ÷ x = 2x. Subtract 2x(x − 2): x + 4 is left.",
                     "2. x ÷ x = 1. Subtract x − 2: 6 is left.",
                     "3. f(x) = 2x + 1 + 6/(x − 2). The asymptote is y = 2x + 1.",
                     "4. For large x, 6/(x − 2) > 0, so the graph is just above it.",
                     "Check: f(12) = 256/10 = 25.6, and the line gives 25.")),
        screen("From the features to the formula",
               "Each feature fixes one piece. Vertical asymptote x = q: a factor x − q below. x-intercept r: a factor x − r "
               "above. Hole at p: x − p above and below. Write these with an unknown number a in front. One more fact, a point or "
               "the horizontal asymptote, gives a.",
               ["Cancel the factor of the hole before you use the point.",
                "Slip: giving the hole as an x-intercept because its factor is on top.",
                "1/x moved right h and up k is 1/(x − h) + k. Its asymptotes are x = h and y = k."],
               steps("f is a quotient of two quadratics. Its graph has a hole at x = −2, the asymptote x = 3 and the only x-intercept "
                     "(−5, 0), and it passes through (4, 18). Find the height of the hole.",
                     "1. After canceling: f(x) = a(x + 5)/(x − 3).",
                     "2. Point (4, 18): a(9)/1 = 18, so a = 2.",
                     "3. At x = −2: 2(3)/(−5) = −6/5.",
                     "Check: the formula gives 0 at x = −5 and 2(9)/1 = 18 at x = 4.")),
    ],
    "rational_zeros": [
        screen("Plan: a sign chart with two kinds of marks",
               "Bring everything to one side as a single fraction and compare it with 0. Factor. Mark the zeros of the top and "
               "of the bottom on a number line. A zero of the bottom is always left out. A zero of the top is included for ≤ "
               "or ≥. Then test one x in each interval.",
               ["Never multiply an inequality by x − c. Its sign depends on x.",
                "A canceled factor does not change the sign, but its x is still left out.",
                "At a zero of even multiplicity the sign stays the same on both sides.",
                "Degree from the zeros: add the multiplicities, and 2 for each pair of nonreal zeros."]),
        screen("Example: the other side is not 0",
               "A sign chart works only when you compare with 0. So subtract first and write one fraction.",
               ["Find a common denominator: 2 = 2(x − 3)/(x − 3).",
                "Slip: multiplying by x − 3 gives x ≤ 8. That wrongly includes x = 0."],
               steps("Solve (x + 2)/(x − 3) ≥ 2.",
                     "1. Subtract 2: (x + 2 − 2(x − 3))/(x − 3) = (8 − x)/(x − 3) ≥ 0.",
                     "2. Marks: x = 8 (top, included) and x = 3 (bottom, left out).",
                     "3. Signs: negative at x = 0, positive at x = 4, negative at x = 9.",
                     "4. The solutions are 3 < x ≤ 8.",
                     "Check: at x = 8 the left side is 10/5 = 2, and at x = 0 it is −2/3, less than 2.")),
        screen("Find k from what must happen",
               "Say in one sentence what the constant has to do. A hole: the top must be 0 where the bottom is 0. No solution "
               "of f(x) = k: the graph never reaches the height k. That height is a horizontal asymptote or the height of a "
               "hole.",
               ["Or solve f(x) = k for x and see which k makes the division impossible or gives an excluded x.",
                "No vertical asymptote: every zero of the bottom has to cancel."],
               steps("For what value of k does (x² − x − 12)/(x − 4) = k have no solution?",
                     "1. Factor: (x − 4)(x + 3)/(x − 4).",
                     "2. For x ≠ 4 the left side is x + 3.",
                     "3. x + 3 = k gives x = k − 3. This fails only if k − 3 = 4.",
                     "4. So k = 7.",
                     "Check: the graph is the line y = x + 3 with a hole at (4, 7).")),
    ],
    # ------------------------------------------------------------------ Unit 2
    "sequences": [
        screen("Plan: count the steps between terms",
               "Two known terms fix the sequence. Count the steps between them: from term 3 to term 9 there are 6. Arithmetic: "
               "the change divided by the steps is d. Geometric: the quotient of the terms is r raised to the number of steps. "
               "Then go on from the nearer known term.",
               ["Arithmetic: aₙ = aₖ + (n − k)d. Geometric: gₙ = gₖ·r^(n − k). You do not need the first term.",
                "r² = 9 allows r = 3 and r = −3. Look for a word such as “positive.” r³ = 8 gives only r = 2.",
                "Use the nearer known term: fewer steps, smaller numbers."]),
        screen("Example: two sequences through two terms",
               "The same two terms belong to both sequences. One adds the same amount in each step and the other multiplies by "
               "the same number, so they agree at those two terms and then separate.",
               ["Work out d and r from the same count of steps.",
                "Slip: dividing by 6 or by 4. From term 3 to term 6 there are 3 steps."],
               steps("An arithmetic and a geometric sequence share term 3, which is 6, and term 6, which is 48. How much greater is "
                     "term 8 of the geometric one?",
                     "1. Steps from term 3 to term 6: 3.",
                     "2. d = (48 − 6)/3 = 14.",
                     "3. r³ = 48/6 = 8, so r = 2.",
                     "4. Two steps on: 48 + 2(14) = 76, and 48·2² = 192.",
                     "5. The difference is 192 − 76 = 116.",
                     "Check: 6, 12, 24, 48 and 6, 20, 34, 48 both work.")),
        screen("Same change or same factor per step?",
               "When a table skips values of n, work with one step, not with one row. Divide each change by its number of steps. "
               "If the results are equal, the sequence is arithmetic. If not, divide the terms and take the root for the number of "
               "steps. If those are equal, it is geometric.",
               ["In a geometric sequence the changes are multiplied by r too: 6, 18, 54 gives changes of 12 and 36.",
                "Every second term: the change per term doubles, but the ratio is squared.",
                "With r > 1 and positive terms, geometric passes any arithmetic one in the end. Go term by term to find where.",
                "Slip: going on from the last row by the change of the last row."],
               steps("Terms 1, 3 and 6 of a sequence are 4, 16 and 128. The sequence is arithmetic or geometric. What is term 8?",
                     "1. The gaps are 2 steps and 3 steps.",
                     "2. Changes per step: 12/2 = 6, but 112/3 is about 37. Not arithmetic.",
                     "3. Factors: 16/4 = 4 = r² and 128/16 = 8 = r³. Both give r = 2.",
                     "4. From term 6 to term 8 there are 2 steps: 128·2² = 512.",
                     "Check: 4, 8, 16, 32, 64, 128, 256, 512.")),
    ],
    "exponential": [
        screen("Plan: a factor belongs to a length of time",
               "Turn the percent into a factor first: up 44% is 1.44, down 20% is 0.80. To change the length of time, change the "
               "exponent of the factor, not the percent. If F is the factor for 4 days, F^(1/4) is the factor for 1 day and "
               "F^(6/4) for 6 days. Go back to a percent last.",
               ["44% in 2 days is not 22% a day. 1.22² is about 1.49, not 1.44.",
                "Look for a common step: 2 hours and 3 hours both fit into steps of 1 hour.",
                "b^(x + c) = b^c·bˣ, so a shift left or right is also a change of the number in front.",
                "Yearly rate r, compounded n times a year: the factor for one period is 1 + r/n, and t years have nt periods."]),
        screen("Example: from 4 hours to 6 hours",
               "Both times are made of steps of 2 hours. So go down to 2 hours with a square root, then up to 6 hours with a cube.",
               ["Decay: the factor is 1 minus the percent as a decimal.",
                "Slip: giving 51.2%. That is what remains, not what is lost."],
               steps("The amount of a drug in the blood falls by 36% every 4 hours. By what percent does it fall in 6 hours?",
                     "1. The factor for 4 hours is 1 − 0.36 = 0.64.",
                     "2. For 2 hours it is √0.64 = 0.8.",
                     "3. For 6 hours it is 0.8³ = 0.512.",
                     "4. So 51.2% remains and the amount falls by 48.8%.",
                     "Check: this is more than 36%, but less than 1.5(36) = 54%, because each loss is taken from a smaller amount.")),
        screen("With a constant added, find it first",
               "For f(x) = a·bˣ + c, the outputs have no constant ratio, but f(x) − c has one. The horizontal asymptote is y = c, "
               "so write c first. Then f(0) = a + c gives a. One more point gives b.",
               ["b⁰ = 1, so the starting value is a + c, not a.",
                "An asymptote below the graph means a > 0. An asymptote above it means a < 0."],
               steps("f(x) = a·bˣ + c, b > 0, has the asymptote y = 3 and passes through (0, 11) and (2, 5). Find f(3).",
                     "1. The asymptote gives c = 3.",
                     "2. f(0) = a + 3 = 11, so a = 8.",
                     "3. f(2) = 8b² + 3 = 5, so b² = 1/4 and b = 1/2.",
                     "4. f(3) = 8(1/8) + 3 = 4.",
                     "Check: the outputs 11, 7, 5, 4 are 8, 4, 2, 1 above the asymptote, half as much each time.")),
    ],
    "logarithms": [
        screen("Plan: join, rewrite, solve, reject",
               "Bring the logs together: a coefficient becomes a power, a sum becomes a product, a difference a quotient. Then "
               "log_b(A) = k becomes A = bᵏ, and log_b(A) = log_b(B) becomes A = B. Solve. Last, put each answer into the "
               "original logs and reject any that gives an input of 0 or less.",
               ["A plain number can become a log: 1 = log_b(b) and 2 = log_b(b²).",
                "Reject because of the input of a log, not because x is negative. x = −1 is fine in log(x + 5).",
                "There is no rule for log(x + y)."]),
        screen("Example: a coefficient, a number and a sum",
               "Three things are in the way: the 2 in front, the 1 that is not a log, and two logs on different sides. Remove "
               "them one at a time.",
               ["2 log₃(x) = log₃(x²), but only for x > 0. That is why the check matters.",
                "Slip: dropping the 1, which gives x² = x + 6."],
               steps("Solve 2 log₃(x) = 1 + log₃(x + 6).",
                     "1. The coefficient becomes a power: log₃(x²).",
                     "2. 1 = log₃(3), so the right side is log₃(3(x + 6)).",
                     "3. x² = 3x + 18, or (x − 6)(x + 3) = 0.",
                     "4. x = 6 or x = −3. The log of −3 is undefined, so x = 6.",
                     "Check: 6² = 36 on the left, and 3(6 + 6) = 36 on the right.")),
        screen("Take a log apart",
               "To write a log with given letters, factor the number inside into the numbers whose logs you know. Then use the "
               "rules in reverse. The same idea reads a graph: log₁₀(1000x) = 3 + log₁₀(x), so a change inside the log is a "
               "shift up.",
               ["Powers come out as coefficients, factors as sums, divisors as differences.",
                "log_b(b) = 1 and log_b(b³) = 3. Look for powers of the base."],
               steps("log_b(3) = p and log_b(5) = q. Write log_b(b³/75) with p and q.",
                     "1. Quotient: log_b(b³) − log_b(75).",
                     "2. The first part is 3.",
                     "3. 75 = 3·5², so log_b(75) = p + 2q.",
                     "4. The answer is 3 − p − 2q.",
                     "Check with b = 15: p ≈ 0.406 and q ≈ 0.594 give 1.41, and log₁₅(3375/75) = log₁₅(45) ≈ 1.41.")),
    ],
    "function_composition_inverses": [
        screen("Plan: find the x behind the input",
               "If you know f(g(x)) but not f, and you want f(c), look for the x that g turns into c. Solve g(x) = c first, then "
               "evaluate f(g(x)) at that x. Putting c itself into the formula for f(g(x)) gives f(g(c)), a different number.",
               ["In a table, find c in the g(x) column and read across to f(g(x)).",
                "Domain of f(g(x)): x must be allowed in g, and g(x) must be allowed in f.",
                "f⁻¹(b) = a means f(a) = b. Turn a question about f⁻¹ into one about f."]),
        screen("Example: f from a composition",
               "Only f(g(x)) and g are given. For one value of f you need one x. For the whole formula, write x in terms of the "
               "input u of f.",
               ["Give the input of f its own letter: u = g(x).",
                "Slip: using x = 7. That finds f(15), because g(7) = 15.",
                "Inverse of a quotient: multiply by the bottom, bring the terms with x to one side and factor x out."],
               steps("g(x) = 2x + 1 and f(g(x)) = 4x² − 6x. Find f(7) and a formula for f.",
                     "1. 2x + 1 = 7 gives x = 3.",
                     "2. f(7) = f(g(3)) = 4(9) − 6(3) = 18.",
                     "3. For any input u = 2x + 1: x = (u − 1)/2.",
                     "4. f(u) = (u − 1)² − 3(u − 1) = u² − 5u + 4.",
                     "Check: 7² − 5(7) + 4 = 18.")),
        screen("An inverse in a story",
               "If N(t) takes hours and gives people, N⁻¹ takes people and gives hours. N⁻¹(90) is a time. Look at where a "
               "subtraction stands: outside, it subtracts two times and gives how long something takes; inside, it subtracts two "
               "numbers of people.",
               ["Write the units of the input and of the output beside the function before you interpret.",
                "N⁻¹(90) is not 1/N(90).",
                "If two inputs give the same output, there is no inverse function."],
               steps("H(t) = 40·2^(t/3) is the height of a vine, in centimeters, after t weeks. Find H⁻¹(160) − H⁻¹(80) and say what it "
                     "means.",
                     "1. H⁻¹(160): 2^(t/3) = 4, so t = 6.",
                     "2. H⁻¹(80): 2^(t/3) = 2, so t = 3.",
                     "3. The difference is 6 − 3 = 3 weeks.",
                     "4. The vine takes 3 weeks to grow from 80 to 160 centimeters.",
                     "Check: the formula doubles the height every 3 weeks, and 160 is twice 80.")),
    ],
    "exp_log_models": [
        screen("Plan: on a semi-log plot, read log y",
               "If the vertical axis is log y, the heights are exponents, not values of y. A line log₁₀ y = mx + c means "
               "y = 10^c·(10^m)ˣ: the intercept gives the number in front, the slope gives the factor. Find slope and intercept "
               "from two points, as for any line.",
               ["Use the base on the axis: log₂ y = 3 means y = 8.",
                "On an axis marked 1, 10, 100, equal spaces are equal factors. Count the tenfold steps.",
                "Residual = actual value − predicted value. If it is positive, the model was too low.",
                "An inverse swaps x and y: the vertical asymptote x = 4 of f becomes the horizontal asymptote y = 4 of f⁻¹."]),
        screen("Example: from two points to a formula",
               "The points have the coordinates x and log₃ y. Find the line first. Go back from log₃ y to y only at the end.",
               ["3^(2x + 1) = 3¹·(3²)ˣ. The slope becomes a power of the base.",
                "Slip: reading the point (1, 3) as y = 3. It says log₃ y = 3."],
               steps("With x on the horizontal axis and log₃ y on the vertical one, data lie on the line through (1, 3) and (3, 7). "
                     "Write y in terms of x and find y at x = 2.",
                     "1. Slope: (7 − 3)/(3 − 1) = 2.",
                     "2. Line: log₃ y = 2x + 1.",
                     "3. y = 3^(2x + 1) = 3·9ˣ.",
                     "4. At x = 2: y = 3·81 = 243.",
                     "Check: x = 2 is midway between the points, where log₃ y = 5, and 3⁵ = 243.")),
        screen("Log inequalities: two conditions",
               "First write where each log exists: every input must be greater than 0. Then solve. For a base greater than 1 the "
               "log is increasing, so A < B follows from log_b(A) < log_b(B), in the same direction. The solution is where all the "
               "conditions hold.",
               ["log_b(A) ≤ k becomes A ≤ bᵏ, still with A > 0.",
                "Slip: giving only x < 5. The input condition cuts off the other end."],
               steps("Solve log₃(2x − 1) < log₃(x + 4).",
                     "1. Inputs: 2x − 1 > 0 gives x > 1/2, and x + 4 > 0 gives x > −4. Both hold for x > 1/2.",
                     "2. Compare the inputs: 2x − 1 < x + 4, so x < 5.",
                     "3. Together: 1/2 < x < 5.",
                     "Check: x = 1 gives log₃(1) = 0 < log₃(5), true. At x = 5 both sides are log₃(9).")),
    ],
    # ------------------------------------------------------------------ Unit 3
    "unit_circle_trig": [
        screen("Plan: distance, angle, point",
               "A walk around a circle takes three short steps. Angle turned = distance ÷ radius, in radians. Final angle = "
               "starting angle plus the angle turned, or minus it if the walk is clockwise. The point is (r cos θ, r sin θ).",
               ["Starting angles: (r, 0) is 0, (0, r) is π/2, (−r, 0) is π, (0, −r) is 3π/2.",
                "The reference angle gives the size of sine and cosine. The quadrant gives the signs.",
                "An angle outside 0 to 2π: add or subtract 2π until it is inside."]),
        screen("Example: a clockwise walk",
               "The start is not on the positive x-axis and the walk goes clockwise. Both change the final angle, so write the "
               "starting angle down first.",
               ["Clockwise means subtract.",
                "Slip: stopping at the values for the unit circle. Multiply both by the radius."],
               steps("An ant starts at (−12, 0) and walks clockwise around the circle of radius 12 centered at the origin. It walks a "
                     "distance of 10π. Where does it stop?",
                     "1. Angle turned: 10π/12 = 5π/6.",
                     "2. It started at the angle π, so it stops at π − 5π/6 = π/6.",
                     "3. The point is (12 cos(π/6), 12 sin(π/6)).",
                     "4. That is (6√3, 6).",
                     "Check: (6√3)² + 6² = 108 + 36 = 144 = 12².")),
        screen("Points at related angles",
               "From the point for θ you get others without finding θ. For −θ change the sign of y. For π − θ change the sign of "
               "x. For π + θ change both. For a circle of another size, divide by the old radius and multiply by the new one.",
               ["Divided by the radius, the coordinates are cos θ and sin θ.",
                "θ + 2π is the same direction, so it is the same point."],
               steps("The terminal ray of θ meets the circle of radius 10 centered at the origin at (6, −8). Where does the terminal "
                     "ray of π − θ meet the circle of radius 25?",
                     "1. cos θ = 6/10 = 3/5 and sin θ = −8/10 = −4/5.",
                     "2. For π − θ the cosine is −3/5 and the sine is −4/5.",
                     "3. Times 25: (−15, −20).",
                     "Check: (−15)² + (−20)² = 225 + 400 = 625 = 25².")),
    ],
    "sinusoidal_functions": [
        screen("Plan: everything from max and min",
               "One maximum and the next minimum give all four numbers.\n"
               "Midline: the average of the two outputs.\n"
               "Amplitude: half their difference.\n"
               "Period: twice the time between them, and b = 2π ÷ period.\n"
               "Shift: with cosine, the time of the maximum.",
               ["From the midline to the next maximum is a quarter of a period.",
                "The shift goes inside with b in front: cos(b(t − h)), not cos(bt − h).",
                "In a table of a periodic function, subtract whole periods until the input is in the table.",
                "The tangent is different: tan(bx) has the period π/b, and it takes each value once in every period."]),
        screen("Example: a model that starts late",
               "The first known point is a minimum, not t = 0. Use the next maximum for the shift of a cosine.",
               ["Half a period is the time from minimum to maximum, not the whole period.",
                "Slip: b = 2π/5. The time between a minimum and the next maximum is only half a cycle."],
               steps("The height of a float, in feet, is sinusoidal in t seconds. It has the minimum 3 at t = 2, and the next maximum, "
                     "11, at t = 7. Write a model and find the height at t = 32.",
                     "1. Midline (3 + 11)/2 = 7, amplitude (11 − 3)/2 = 4.",
                     "2. Period 2(7 − 2) = 10, so b = 2π/10 = π/5.",
                     "3. h(t) = 4 cos((π/5)(t − 7)) + 7.",
                     "4. t = 32 is 25 after the maximum: two periods and a half, so a minimum: 3 feet.",
                     "Check: h(2) = 4 cos(−π) + 7 = −4 + 7 = 3.")),
        screen("Four quarters of a wave",
               "To combine rising or falling with concavity, cut one period into quarters.\n"
               "Maximum to midline: falling, concave down.\n"
               "Midline to minimum: falling, concave up.\n"
               "Minimum to midline: rising, concave up.\n"
               "Midline to maximum: rising, concave down.",
               ["Above the midline a sinusoid is concave down; below it, concave up.",
                "Concave up also means that the rate of change is increasing."],
               steps("f(x) = 5 sin(πx/6) − 1. Where between x = 0 and x = 12 is f increasing and concave up?",
                     "1. Period: 2π ÷ (π/6) = 12. A quarter is 3.",
                     "2. A sine starts on the midline and rises: maximum at 3, midline at 6, minimum at 9, midline at 12.",
                     "3. Rising and below the midline: from the minimum to the midline, 9 < x < 12.",
                     "Check: f(9) = −6, f(10.5) ≈ −4.5 and f(12) = −1. It rises, and faster in the second half.")),
    ],
    "inverse_trig_equations": [
        screen("Plan: function, angle, interval",
               "First get the sine, cosine or tangent alone, factoring if you must. A sine or cosine cannot be greater than 1 or "
               "less than −1, so drop such cases. Then find the reference angle and place it in every quadrant with the right "
               "sign. Last, keep the angles in the interval.",
               ["An inequality: solve the equation, then test one angle between the solutions.",
                "sin(kx) = c: solve for kx on an interval k times as long, then divide by k.",
                "arcsin and arctan give angles from −π/2 to π/2; arccos gives angles from 0 to π."]),
        screen("Example: how long above a level?",
               "The question asks for a time, not for an angle. Find which part of one turn satisfies the inequality, then take "
               "the same part of the period.",
               ["Part of a turn = width of the angle interval ÷ 2π.",
                "Slip: giving the first solution, t = 2, as the answer. It is where the time above the level ends."],
               steps("For how many hours in each period is 10 cos((π/6)t) + 20 greater than 25?",
                     "1. 10 cos((π/6)t) > 5, so the cosine is greater than 1/2.",
                     "2. cos u = 1/2 at u = ±π/3, and cos u > 1/2 between them: a width of 2π/3.",
                     "3. That is 1/3 of a turn of 2π.",
                     "4. The period is 2π ÷ (π/6) = 12 hours, so 12/3 = 4 hours.",
                     "Check: at t = 2 the value is 10(1/2) + 20 = 25, and t = −2 to t = 2 is 4 hours.")),
        screen("Functions inside inverse functions",
               "Work from the inside out, one value at a time. A sine, cosine or tangent gives a number. An inverse function gives "
               "the one angle in its own range that has this value, and it need not be the angle you started from. If the value "
               "is not a special one, draw a right triangle for the angle and add the sign.",
               ["arccos(cos θ) is θ only when θ is between 0 and π.",
                "arccos of a negative number is an angle in Quadrant II. arcsin of one is between −π/2 and 0."],
               steps("Find tan(arccos(sin(4π/3))).",
                     "1. 4π/3 is in Quadrant III with reference angle π/3, so sin(4π/3) = −√3/2.",
                     "2. arccos(−√3/2) is the angle from 0 to π whose cosine is −√3/2. That is 5π/6.",
                     "3. tan(5π/6) = −√3/3.",
                     "Check: cos(5π/6) = −√3/2, and 5π/6 is in the range of arccos. 4π/3 is not.")),
    ],
    "trig_identities": [
        screen("Plan: one function of one angle",
               "An equation with both sin²x and cos x, or with sin 2x and sin x, cannot be solved as it stands. Use an identity "
               "until one function of one angle is left. Keep the function that appears to the first power and replace the "
               "squared one. Then bring all terms to one side and factor.",
               ["cos 2x has three forms: cos²x − sin²x, 2cos²x − 1, 1 − 2sin²x. Choose the one that fits the other terms.",
                "After factoring, drop a factor that would need a sine or cosine greater than 1 or less than −1.",
                "Never divide by sin x or cos x. You would lose the solutions where it is 0."]),
        screen("Example: two angles in one equation",
               "sin 2x and sin x have different angles. The double-angle identity makes them the same, and a common factor "
               "appears.",
               ["Set each factor equal to 0 and solve it by itself.",
                "Slip: dividing by sin x. It leaves only π/6 and 11π/6."],
               steps("Solve sin 2x = √3 sin x for 0 ≤ x < 2π.",
                     "1. 2 sin x cos x = √3 sin x.",
                     "2. sin x(2 cos x − √3) = 0.",
                     "3. sin x = 0: x = 0 and x = π.",
                     "4. cos x = √3/2: x = π/6 and x = 11π/6.",
                     "Check x = π/6: sin(π/3) = √3/2, and √3 sin(π/6) = √3/2.")),
        screen("Sums of angles: four values first",
               "sin(α + β) and cos(α − β) need four numbers: the sine and the cosine of each angle. You are given two. Find the "
               "other two with sin² + cos² = 1 and take their signs from the quadrants. Use the formula only when all four are "
               "written down.",
               ["cos(α ± β) has the opposite sign in the middle; sin(α ± β) has the same sign.",
                "For sin 2α you need both sin α and cos α, even if only one is given."],
               steps("sin α = 3/5 with α in Quadrant II, and cos β = −5/13 with β in Quadrant III. Find cos(α − β).",
                     "1. cos α = −4/5 (negative in Quadrant II).",
                     "2. sin β = −12/13 (negative in Quadrant III).",
                     "3. cos(α − β) = cos α cos β + sin α sin β.",
                     "4. (−4/5)(−5/13) + (3/5)(−12/13) = 20/65 − 36/65 = −16/65.",
                     "Check: α ≈ 143.1° and β ≈ 247.4°, and cos(−104.3°) ≈ −0.25, as is −16/65.")),
    ],
    "polar_functions": [
        screen("Plan: r has a sign, distance does not",
               "The distance from the pole is |r|. Find r at both ends of the interval and note its sign and whether it rises or "
               "falls. r > 0 and rising, or r < 0 and falling: the point moves away. r > 0 and falling, or r < 0 and rising: it "
               "moves closer.",
               ["If r is 0 inside the interval, the point reaches the pole and then moves away. Split the interval there.",
                "Average rate of change of r = change in r ÷ change in θ. Use r with its sign.",
                "Same point: (r, θ + 2π) or (−r, θ + π)."]),
        screen("Example: inside the inner loop",
               "The coefficient of sin θ is larger than the constant, so r becomes negative for some angles. There “r is "
               "decreasing” does not mean closer.",
               ["Find r first at both ends, then in between.",
                "Slip: reading a negative average rate as moving toward the pole.",
                "r = a + b sin θ with a, b > 0: a < b has an inner loop, a = b is a cardioid, a > b has no loop."],
               steps("For r = 2 − 4 sin θ, how does the point move as θ goes from π/6 to π/2? What is the average rate of change of r?",
                     "1. At π/6: r = 2 − 4(1/2) = 0. At π/2: r = 2 − 4(1) = −2.",
                     "2. sin θ increases there, so r decreases from 0 to −2.",
                     "3. r is negative and decreasing: |r| grows, and the point moves away from the pole.",
                     "4. The average rate is (−2 − 0)/(π/2 − π/6) = −2/(π/3) = −6/π.",
                     "Check: the distance |r| goes from 0 to 2.")),
        screen("One point, several names",
               "To go from x and y to polar form, find r = √(x² + y²), then choose θ by the quadrant, because tan θ = y/x fits two "
               "angles. A complex number a + bi is the point (a, b), so its polar form r cos θ + i·r sin θ comes from the same two "
               "steps.",
               ["For another name of the point, change the sign of r and add π, or only add 2π.",
                "Slip: changing the sign of r without turning by π. That is the point opposite.",
                "The line y = 2 is r sin θ = 2, so r = 2 csc θ. The circle x² + y² = 9 is r = 3."],
               steps("Write −3 + 3√3·i in polar form, and give a name with r < 0 for the point.",
                     "1. r = √(9 + 27) = 6.",
                     "2. tan θ = −√3, and the point (−3, 3√3) is in Quadrant II, so θ = 2π/3.",
                     "3. The number is 6 cos(2π/3) + i·6 sin(2π/3).",
                     "4. With r < 0: (−6, 2π/3 + π) = (−6, 5π/3).",
                     "Check: 6(−1/2) = −3 and 6(√3/2) = 3√3.")),
    ],
}
