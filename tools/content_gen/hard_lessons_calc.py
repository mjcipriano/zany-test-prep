"""Hard-tier teaching screens for AP Calculus AB and BC: how to plan a problem of several steps.

The format and the hook are in hard_lessons.py. Each skill has a plan (what is being asked, what to
write first, what links the given facts to the goal), a worked example in numbered steps, and a third
screen where the hard tier uses an idea that the skill's card does not teach. A worked example starts
with its problem and ends with a check. tools/tests/test_hard_lessons_math.py works out every number
again and compares the problems with the question bank.

What is said about the free response comes from College Board scoring guidelines and Chief Reader
Reports; the sources are in docs/fact-checks/v320-hl-math.md.
"""
from __future__ import annotations

from .hard_lessons import screen

EXAMS = ("apcalcab", "apcalcbc")


def steps(problem, *lines):
    """A worked example: the problem, then one line for each step."""
    return "\n".join((problem, *lines))


HARD = {
    # ------------------------------------------------------------------ limits and continuity
    "limits_estimating": [
        screen("Plan: take one side at a time",
               "A hard limit question holds two limits. Write the left-hand limit and the right-hand limit of each "
               "function separately before you combine anything. The value at the point is a third number. Use it only "
               "when the question asks for f(a) or for continuity.",
               ["On a graph, follow the curve to the circle it heads for. A separate filled dot gives f(a), not the limit.",
                "|x − a| is x − a to the right of a and −(x − a) to the left. Replace it before you cancel.",
                "For the limit of f + g or f/g to exist, the result from the left must equal the result from the right."]),
        screen("Example: a limit that must exist",
               "Here neither function has a limit of its own at the point, but a combination of them can. Work out the "
               "combination on each side, then set the two results equal.",
               ["Combine the left-hand limits with each other, and the right-hand limits with each other.",
                "Slip: setting the two limits of g equal. Only the combination has to agree."],
               steps("From the left of x = 3, f(x) → 5 and g(x) → −2. From the right, f(x) → 1 and g(x) → k. For what k does "
                     "the limit of f(x) − 2g(x) as x → 3 exist?",
                     "1. Left: 5 − 2(−2) = 9.",
                     "2. Right: 1 − 2k.",
                     "3. The sides must agree: 1 − 2k = 9.",
                     "4. So k = −4.",
                     "Check: 1 − 2(−4) = 9, the same as on the left.")),
        screen("When one function feeds another",
               "For the limit of f(g(x)), find the number that g(x) approaches and the side it comes from. That side tells "
               "you which one-sided limit of f to use. If g(x) equals the number for every x, use the value of f there "
               "instead.",
               ["Squares help: b − (x − a)² stays below b, and b + (x − a)² stays above b.",
                "If g(x) comes from both sides, f(g(x)) has a limit only when both one-sided limits of f agree."],
               steps("As x → 4, f(x) → 7 from the left and f(x) → 1 from the right; f(4) = 3. Find the limit of f(4 − x²) as "
                     "x → 0.",
                     "1. The inside, 4 − x², approaches 4.",
                     "2. For x ≠ 0, x² > 0, so 4 − x² is always less than 4.",
                     "3. The inside comes from the left, so use the left-hand limit of f: the answer is 7.",
                     "Check: at x = 0.1 the inside is 3.99, just left of 4.")),
    ],
    "limits_algebraic": [
        screen("Plan: the form decides the method",
               "Substitute first and look at what you get. A number over a nonzero number is the answer. 0/0 is not an answer yet: "
               "rewrite the expression and try again. A nonzero number over 0 means there is no finite limit. So if the bottom "
               "goes to 0 and you are told that the limit is a number, the top must go to 0 too.",
               ["Polynomial over x − a: factor x − a out of the top. For cubes, x³ − a³ = (x − a)(x² + ax + a²).",
                "Square root minus a number: multiply top and bottom by the root plus the number.",
                "Near 0: sin(u)/u → 1 and (1 − cos u)/u² → 1/2. Match u to what is inside the function."]),
        screen("Example: find the missing constants",
               "Two unknown constants need two facts, and the question seems to give only one. The second fact is hidden: "
               "the limit is finite although the bottom goes to 0.",
               ["First fact: the top is 0 at the point.",
                "Second fact: after canceling, the limit has the given value.",
                "Slip: setting the whole fraction equal to the limit at x = 3, where it is undefined."],
               steps("The limit of (2x² + ax + b)/(x − 3) as x → 3 is 10. Find a and b.",
                     "1. The bottom → 0 and the limit is finite, so the top is 0 at x = 3.",
                     "2. Then x − 3 is a factor: the top is (x − 3)(2x + c).",
                     "3. Cancel: the limit is 2(3) + c = 10, so c = 4.",
                     "4. Expand (x − 3)(2x + 4) = 2x² − 2x − 12. So a = −2 and b = −12.",
                     "Check: 2(9) − 2(3) − 12 = 0, as step 1 requires.")),
        screen("Squeeze: two bounds that meet",
               "If f is only known to lie between two other functions, you cannot compute f. Take the limit of the lower "
               "bound and of the upper bound. If the two are equal, f has the same limit. If they differ, the squeeze "
               "theorem says nothing.",
               ["The inequality has to hold near the point. It does not have to hold at the point itself.",
                "Once you have the limit of f, use it like any other limit in a sum, product or quotient."],
               steps("For all x near 2, 4x − 3 ≤ f(x) ≤ x² + 1. Find the limit of f(x)/(x + 8) as x → 2.",
                     "1. Lower bound: 4(2) − 3 = 5.",
                     "2. Upper bound: 2² + 1 = 5.",
                     "3. The bounds meet, so f(x) → 5.",
                     "4. The quotient approaches 5/(2 + 8) = 1/2.",
                     "Check: at x = 2.1 the bounds are 5.4 and 5.41, already close together.")),
    ],
    "continuity": [
        screen("Plan: one equation where the pieces meet",
               "To make a piecewise function continuous, only the meeting point matters. Put that x into both pieces and "
               "set the results equal. The unknown constant may appear squared, so solve the whole equation and keep every "
               "solution. For a quotient with f(a) = k, find the limit first: k is that limit.",
               ["The unknown is the constant, not x. Put in the number for x first, then solve.",
                "Two meeting points give two equations. Solve them together.",
                "A factor that cancels leaves a hole, and one value can fill it. A factor left in the bottom is an asymptote."]),
        screen("Example: a constant that appears squared",
               "The two pieces give expressions in k. Continuity turns them into a quadratic equation, and each of its "
               "solutions gives a continuous function.",
               ["All three numbers must agree: the limit from the left, the limit from the right, and f(2).",
                "Slip: dividing both sides by k. That can lose a solution. Move all terms to one side and factor."],
               steps("f(x) = k²x for x ≤ 2 and f(x) = 6x + 2k for x > 2. For which k is f continuous?",
                     "1. Left piece at x = 2: 2k². This is also f(2).",
                     "2. Right piece as x → 2: 12 + 2k.",
                     "3. Set them equal: 2k² = 12 + 2k, or k² − k − 6 = 0.",
                     "4. Factor: (k − 3)(k + 2) = 0, so k = 3 or k = −2.",
                     "Check: k = 3 gives 18 and 18; k = −2 gives 8 and 8.")),
        screen("The IVT: look for changes of sign",
               "“Must there be a solution?” is a question for the Intermediate Value Theorem. Rewrite the equation "
               "with 0 on one side: f(x) − c = 0, or f(x) − g(x) = 0. Find the sign of the left side at each entry of the "
               "table. Each change of sign guarantees at least one solution.",
               ["The reason has two parts: the function is continuous, and 0 lies between two of its values.",
                "An entry where the left side is exactly 0 is a solution itself.",
                "The answer is a least number. The function may have more solutions between the entries."],
               steps("f and g are continuous. At x = 0, 3, 5, 8, f is 4, 1, 6, 2 and g is 1, 5, 3, 7. What is the least number "
                     "of solutions of f(x) = g(x) on [0, 8]?",
                     "1. Let h(x) = f(x) − g(x). It is continuous too.",
                     "2. Its values are 3, −4, 3, −5.",
                     "3. The signs +, −, +, − change 3 times.",
                     "4. So there are at least 3 solutions.",
                     "Check: one lies between 0 and 3, one between 3 and 5, one between 5 and 8.")),
    ],
    "limits_infinity": [
        screen("Plan: treat the two ends separately",
               "Far from 0, keep only the fastest-growing term on top and on the bottom. The two ends can differ. "
               "√(x²) is |x|, so √(9x²) is 3x on the right but −3x on the left. And eˣ grows without bound on the right but "
               "goes to 0 on the left, where the constants decide.",
               ["A graph can have two horizontal asymptotes. Find one limit for x → ∞ and one for x → −∞.",
                "An unknown constant in the formula: write one equation for each asymptote you are given.",
                "Near a vertical asymptote the outputs are huge. Find the sign of top and bottom on each side."]),
        screen("Example: from one end to the other",
               "One end gives you an equation for the unknown constant. The other end then gives the answer. The square root behaves "
               "like 4x at one end and like −4x at the other.",
               ["For x < 0 the square root is still positive, so √(16x²) = −4x.",
                "Slip: using 4x at both ends. It gives the same asymptote twice."],
               steps("The graph of f(x) = (ax + √(16x² + 5))/(x − 3) approaches y = 7 as x → ∞. What does it approach as "
                     "x → −∞?",
                     "1. For large x > 0, √(16x²) = 4x, so f(x) → a + 4.",
                     "2. a + 4 = 7, so a = 3.",
                     "3. For x < 0, √(16x²) = −4x, so f(x) → 3 − 4 = −1.",
                     "4. The graph approaches y = −1.",
                     "Check: f(−1000) ≈ −0.997.")),
        screen("Build a formula from its features",
               "If a question lists holes and asymptotes, write the rational function from them. A hole at p puts x − p on "
               "top and on the bottom. An asymptote at q puts x − q on the bottom only. An intercept at r puts x − r on top "
               "only. The horizontal asymptote gives the number in front.",
               ["The limit at the hole comes from the formula after canceling.",
                "Slip: leaving out the number in front. Without it the horizontal asymptote is y = 1."],
               steps("f is a quotient of two quadratics with a hole at x = 1, a vertical asymptote at x = −2, the horizontal "
                     "asymptote y = 3 and the only x-intercept (4, 0). Find the limit of f(x) as x → 1.",
                     "1. The factor x − 1 cancels.",
                     "2. What is left: f(x) = 3(x − 4)/(x + 2) for x ≠ 1.",
                     "3. At x = 1 this is 3(−3)/3 = −3.",
                     "Check: the formula is 0 at x = 4, and it approaches 3 for large x.")),
    ],
    # ------------------------------------------------------------------ derivatives
    "derivative_definition": [
        screen("Plan: equal values and equal slopes",
               "A piecewise function that is differentiable meets two conditions where the pieces join: the values agree and "
               "the slopes agree. Write both equations. Use the one with a single unknown first, or subtract one from the "
               "other.",
               ["Differentiate each piece first. Then put in the x where they join.",
                "Equal slopes alone are not enough: the pieces could be parallel with a gap between them.",
                "On a graph, f has no derivative at a break, a hole, a sharp point or a vertical tangent."]),
        screen("Example: two unknown constants",
               "Two unknowns need two equations. Continuity gives the first and equal slopes give the second. Neither is "
               "enough by itself.",
               ["The value equation uses the pieces. The slope equation uses their derivatives.",
                "Slip: writing only the slope equation because the question says differentiable."],
               steps("f(x) = ax² + bx for x ≤ 2 and f(x) = 5x − 8 for x > 2. Find a and b so that f is differentiable at "
                     "x = 2.",
                     "1. Values at x = 2: 4a + 2b = 2.",
                     "2. Slopes at x = 2: 2ax + b becomes 4a + b, so 4a + b = 5.",
                     "3. Subtract: b = −3.",
                     "4. Then 4a = 8 and a = 2.",
                     "Check: 2x² − 3x has the value 2 and the slope 4(2) − 3 = 5 at x = 2.")),
        screen("A limit that hides f′(a)",
               "A quotient with f at two inputs near a approaches a multiple of f′(a). Subtract the inputs, in the order in "
               "which they appear. If the bottom were that difference, the limit would be f′(a). Compare the bottom you "
               "have with the difference to find the multiple.",
               ["The order matters: f(a) − f(a + h) over h approaches −f′(a).",
                "If a formula for f is given, find f′ and put in a. You do not need to expand."],
               steps("f is differentiable, and the limit of [f(5 + 3h) − f(5 − h)]/(2h) as h → 0 is 14. Find f′(5).",
                     "1. Subtract the inputs: (5 + 3h) − (5 − h) = 4h.",
                     "2. Over 4h, the quotient would approach f′(5).",
                     "3. The bottom is 2h, half of that, so the limit is 2·f′(5).",
                     "4. 2·f′(5) = 14, so f′(5) = 7.",
                     "Check with f(x) = 7x: the quotient is 28h/(2h) = 14.")),
    ],
    "derivative_rules": [
        screen("Plan: a tangent line gives two facts",
               "If a line is tangent to the graph of f at x = a, its height there is f(a) and its slope is f′(a). Hard "
               "questions use both. Write the two facts as equations before you use a rule. The product or quotient rule "
               "then ties them to the quantity you want.",
               ["Tangent point not given: call it x = a and set f′(a) equal to the slope of the line.",
                "Constant to find: use the slope for the point of tangency, then the height for the constant.",
                "h = fg: the equation h(a) = f(a)g(a) finds a missing value, and h′ = f′g + fg′ a missing derivative.",
                "Have these ready: (sin x)′ = cos x, (cos x)′ = −sin x, (eˣ)′ = eˣ, (ln x)′ = 1/x."]),
        screen("Example: a rule used backward",
               "The line gives h and h′ at the point. You want f′, so write f in terms of h and g. A product is easier to "
               "differentiate than a quotient.",
               ["The value of h is the height of the line at that x, not the number after the x-term.",
                "The answer needs no value of f. The values of h, h′, g and g′ are enough."],
               steps("Let h(x) = f(x)/g(x). The line y = 3x − 4 is tangent to the graph of h at x = 2. If g(2) = 5 and "
                     "g′(2) = 1, what is f′(2)?",
                     "1. From the line: h(2) = 2 and h′(2) = 3.",
                     "2. Rewrite: f = hg, so f′ = h′g + hg′.",
                     "3. f′(2) = 3(5) + 2(1) = 17.",
                     "Check with the quotient rule: f(2) = 2(5) = 10, and (17·5 − 10·1)/5² = 75/25 = 3.")),
        screen("A tangent line from a point off the curve",
               "Sometimes the line passes through a point that is not on the curve, so you do not know where it touches. Call "
               "that place x = a and write the slope twice: once as f′(a), and once as rise over run from the given point. "
               "The two are equal.",
               ["Two unknowns, the slope and a, become one when you write f′(a) for the slope.",
                "There may be more than one such line. Keep every solution for a."],
               steps("Find the slopes of the lines through (0, −9) that are tangent to y = x².",
                     "1. The line touches at (a, a²), where the slope is 2a.",
                     "2. From (0, −9) the slope is (a² + 9)/a.",
                     "3. Set them equal: 2a = (a² + 9)/a, so a² = 9.",
                     "4. a = 3 or a = −3, and the slopes are 6 and −6.",
                     "Check: y = 6x − 9 gives 9 at x = 3, and 3² = 9.")),
    ],
    "chain_rule": [
        screen("Plan: name the layers first",
               "Write the structure before any numbers. [f(g(x))]² has three layers; x·f(g(x)) is a product whose second "
               "factor has two. Differentiate in letters, then substitute. Find the inside value g(a) first, because it "
               "tells you where to read f and f′.",
               ["Read g and g′ at a. Read f and f′ at g(a).",
                "On a graph made of segments, a derivative is the slope of the segment at that input.",
                "If f(x) = Ce^(kx²), f′ contains f as a factor. Divide f′ by f and only the inside derivative is left."]),
        screen("Example: three layers from a table",
               "The table gives values at x = 2 and at x = 3, and only some of them are needed. The inside value tells you "
               "which ones.",
               ["Outside layer first: the derivative of √u is 1/(2√u).",
                "Slip: using f(2) and f′(2). The input of f is g(2), not 2."],
               steps("g(2) = 3, g′(2) = −6, f(2) = 9, f′(2) = 5, f(3) = 16, f′(3) = 4. If h(x) = √(f(g(x))), find h′(2).",
                     "1. h′(x) = f′(g(x))·g′(x)/(2√(f(g(x)))).",
                     "2. Inside value: g(2) = 3. So use f(3) = 16 and f′(3) = 4.",
                     "3. h′(2) = 4(−6)/(2√16) = −24/8 = −3.",
                     "Check the sign: f rises at 3 while g falls at 2, so h falls.")),
        screen("A product with a chain inside it",
               "x²·f(3x) needs two rules. The product rule comes first, because the last operation is a multiplication. The "
               "chain rule comes in when you differentiate the second factor.",
               ["The last operation you would do with numbers tells you the first rule to use.",
                "Write f(3x) and 3f′(3x) in full before you put in x."],
               steps("f(6) = 5 and f′(6) = −2. If h(x) = x²·f(3x), find h′(2).",
                     "1. Product rule: h′(x) = 2x·f(3x) + x²·3f′(3x).",
                     "2. Inside value at x = 2: 3(2) = 6.",
                     "3. h′(2) = 4(5) + 4·3(−2) = 20 − 24 = −4.",
                     "Check: without the 3 from the chain rule you would get 12, with the wrong sign.")),
    ],
    "implicit_inverse": [
        screen("Plan: find dy/dx, then use the curve",
               "Differentiate both sides, collect the dy/dx terms and solve. For a horizontal tangent set the top of dy/dx "
               "equal to 0; for a vertical one, the bottom. Each gives only a relation between x and y. Put it into the "
               "original equation to get points.",
               ["For d²y/dx², differentiate dy/dx again and replace every dy/dx by the expression you found.",
                "Put numbers in after the last differentiation, not before.",
                "Check that top and bottom are not both 0 at the point you found."]),
        screen("Example: where is the tangent vertical?",
               "The curve gives one equation and the condition on the slope gives another. Together they fix the points.",
               ["xy is a product: its derivative is y + x·(dy/dx).",
                "Slip: stopping at x = 2y. That is a line, not the answer. The points also lie on the curve."],
               steps("At which points does x² − xy + y² = 27 have a vertical tangent?",
                     "1. Differentiate: 2x − y − x(dy/dx) + 2y(dy/dx) = 0.",
                     "2. Solve: dy/dx = (y − 2x)/(2y − x).",
                     "3. Vertical: 2y − x = 0, so x = 2y.",
                     "4. In the curve: 4y² − 2y² + y² = 3y² = 27, so y = ±3.",
                     "5. The points are (6, 3) and (−6, −3).",
                     "Check: 36 − 18 + 9 = 27, and the top is 3 − 12 = −9, not 0.")),
        screen("Inverse functions: turn g into f",
               "A question about the inverse g of f is answered from facts about f. g(b) = a means f(a) = b, so look for b "
               "among the outputs of f. Then g′(b) = 1/f′(a). Read f′ at a, not at b.",
               ["The tangent line to g at b is y = a + g′(b)(x − b).",
                "If f increases, so does g. A negative g′ would then be a mistake.",
                "Inverse trig: (arctan u)′ = u′/(1 + u²) and (arcsin u)′ = u′/√(1 − u²)."],
               steps("g is the inverse of f; f(4) = 10, f′(4) = 5, f(10) = 13, f′(10) = 2. Use the line tangent to g at x = 10 to "
                     "estimate g(10.5).",
                     "1. f(4) = 10, so g(10) = 4.",
                     "2. g′(10) = 1/f′(4) = 1/5.",
                     "3. g(10.5) ≈ 4 + (1/5)(0.5) = 4.1.",
                     "Check with f: f(4.1) ≈ 10 + 5(0.1) = 10.5.")),
    ],
    "motion_rates": [
        screen("Plan: one number line for v and a",
               "Speed, direction and distance all depend on signs. Find v(t) and factor it, find a(t), and mark the zeros of "
               "both on one number line. Write the signs of v and a on each interval. Same signs: speeding up. Opposite "
               "signs: slowing down.",
               ["Speed is |v|. When v is negative and falling, the speed is rising.",
                "Total distance: split where v changes sign, then add the sizes of the changes in position.",
                "Greatest or least amount: look where the net rate changes sign, for example where inflow equals outflow."]),
        screen("Example: when does the speed increase?",
               "The question asks about speed, not velocity. So the sign of a(t) alone does not answer it.",
               ["Give the reason in words: v and a have the same sign on this interval.",
                "Slip: answering t > 3, where a > 0. That is where the velocity increases."],
               steps("A particle has position x(t) = t³ − 9t² + 24t for t ≥ 0. When is its speed increasing?",
                     "1. v(t) = 3t² − 18t + 24 = 3(t − 2)(t − 4).",
                     "2. a(t) = 6t − 18 = 6(t − 3).",
                     "3. v is negative only for 2 < t < 4; a is negative before t = 3 and positive after.",
                     "4. The signs match for 2 < t < 3 and for t > 4.",
                     "Check: the speeds at t = 2, 3, 4, 5 are 0, 3, 0, 9.")),
        screen("Say what a derivative means",
               "A full interpretation names the moment, the quantity, whether it rises or falls, and the rate with its units. "
               "The derivative of an inverse function reads the other way round: the input and the output change places, "
               "and so do the units.",
               ["T′(9) = −2: at 9 minutes the temperature is falling at 2 degrees per minute. It has not “fallen 2 degrees.”",
                "T″ describes T′. If T′ < 0 and T″ > 0, T is falling, and more and more slowly."],
               steps("V(t) is the water in a tank, in liters, after t minutes, and V is increasing. What does (V⁻¹)′(50) = 0.25 "
                     "mean?",
                     "1. V⁻¹ takes liters and gives minutes.",
                     "2. So its derivative is in minutes per liter.",
                     "3. When the tank holds 50 liters, one more liter takes about 0.25 minute.",
                     "Check: V′ at that moment is 1/0.25 = 4 liters per minute.")),
    ],
    "related_rates": [
        screen("Plan: one equation, one unknown rate",
               "List the rates you know, with signs, and the rate you want. Then write an equation that is true at every "
               "moment and links those quantities. If a third quantity appears, such as the radius of the water in a cone, "
               "replace it before you differentiate.",
               ["Water flows in and out: dV/dt is the rate in minus the rate out.",
                "Only true constants go in early: the size of the tank, the length of the ladder, a fixed distance.",
                "A length you still need at the moment comes from the original equation, not from the rates."]),
        screen("Example: water in a cone",
               "The volume of the water depends on both r and h. Similar triangles tie r to h, and then one derivative links "
               "dV/dt to dh/dt.",
               ["r is the radius of the water, not of the tank. The ratio r/h stays the same as the water rises.",
                "Slip: putting h = 2 into V before differentiating. A constant has the rate 0."],
               steps("A cone-shaped tank, point down, is 9 m tall and 3 m in radius at the top. Water enters at 5 m³/min and "
                     "leaks out at 1 m³/min. How fast does the depth h rise when h = 2 m?",
                     "1. dV/dt = 5 − 1 = 4.",
                     "2. r/h = 3/9, so r = h/3.",
                     "3. V = (1/3)π(h/3)²h = πh³/27.",
                     "4. dV/dt = (πh²/9)(dh/dt).",
                     "5. At h = 2: 4 = (4π/9)(dh/dt), so dh/dt = 9/π ≈ 2.9 m/min.",
                     "Check: the surface is π(2/3)² = 4π/9 m², and 4 ÷ (4π/9) = 9/π.")),
        screen("When the angle is changing",
               "To find dθ/dt, link θ to one fixed length and one changing length, usually with the tangent. After "
               "differentiating you have a factor sec²θ. Get cos θ from the triangle at that moment; you do not need θ "
               "itself.",
               ["The answer is in radians per unit of time.",
                "1/sec²θ = cos²θ, so multiply by cos²θ at the end.",
                "A length that shrinks has a negative rate. Decide the sign when you list what you know."],
               steps("A drone 30 m away along the ground from an observer comes straight down at 5 m/s. How fast does its angle "
                     "of elevation θ change when it is 40 m high?",
                     "1. tan θ = h/30 and dh/dt = −5.",
                     "2. sec²θ·(dθ/dt) = (1/30)(dh/dt) = −1/6.",
                     "3. The long side is √(30² + 40²) = 50, so cos θ = 3/5.",
                     "4. dθ/dt = (−1/6)(9/25) = −0.06 radian per second.",
                     "Check the sign: the drone sinks, so the angle gets smaller.")),
    ],
    "linearization_lhopital": [
        screen("Plan: check the form every time",
               "L'Hôpital's rule needs top and bottom both going to 0, or both to ±∞. Find the two limits first, and check "
               "again before each further use. If the form is not indeterminate, stop and substitute. Using the rule there "
               "gives a wrong number that looks reasonable.",
               ["On the free response, show the two limits separately, top and bottom. Do not write that the limit “= 0/0.”",
                "With a table, work out the whole top and the whole bottom at the point before you look at f′ and g′.",
                "Differentiate top and bottom separately. This is not the quotient rule."]),
        screen("Example: the rule used twice",
               "One use of the rule can leave another 0/0. Check, repeat, and stop as soon as the bottom no longer goes to 0.",
               ["The chain rule applies in every step: the derivative of e^(−x) is −e^(−x), and cos(3x) brings out a 3.",
                "Slip: a third use. After step 3 the bottom goes to 9, so the rule no longer applies."],
               steps("Find the limit of (eˣ + e^(−x) − 2)/(1 − cos(3x)) as x → 0.",
                     "1. Top: 1 + 1 − 2 = 0. Bottom: 1 − 1 = 0. The rule applies.",
                     "2. New quotient: (eˣ − e^(−x))/(3 sin(3x)). Both parts still go to 0.",
                     "3. Again: (eˣ + e^(−x))/(9 cos(3x)).",
                     "4. Now substitute: the limit is 2/9.",
                     "Check: at x = 0.1 the first quotient is about 0.224, and 2/9 ≈ 0.222.")),
        screen("An estimate and which way it is off",
               "A tangent line gives an estimate; f″ says whether it is too large or too small. Look at the sign of f″ "
               "between the point of tangency and the target. The sign of f′ has nothing to do with it.",
               ["f″ > 0, or f′ increasing: the graph lies above the line, so the estimate is too small.",
                "f″ < 0, or f′ decreasing: the graph lies below the line, so the estimate is too large."],
               steps("f(4) = 10 and f′(x) = 6/√x. Estimate f(4.2) with a tangent line. Is the estimate too large?",
                     "1. Slope: f′(4) = 6/2 = 3.",
                     "2. Estimate: 10 + 3(0.2) = 10.6.",
                     "3. f″(x) = −3/x^(3/2), which is negative for x > 0.",
                     "4. The graph is concave down and lies below the line, so 10.6 is too large.",
                     "Check: f(x) = 12√x − 14 fits both facts, and f(4.2) ≈ 10.593.")),
    ],
    "mvt_extrema": [
        screen("Plan: let the question pick the theorem",
               "Match what is asked to a tool, and check its conditions before you use it.\n"
               "A value of f that must occur: Intermediate Value Theorem. f is continuous on [a, b].\n"
               "A value of f′ that must occur: Mean Value Theorem. f is also differentiable on (a, b).\n"
               "A greatest or least value: compare the candidates.",
               ["Told only that f is differentiable? Say that it is therefore continuous. That is one of the conditions.",
                "A corner or a vertical tangent inside the interval rules out the Mean Value Theorem. At an endpoint it is allowed.",
                "With a table, compute (f(b) − f(a))/(b − a) for pairs of rows and compare it with the value claimed."]),
        screen("Example: how large can f get?",
               "Limits on f′ become limits on f through the Mean Value Theorem: the change in f is f′(c) times the length of "
               "the interval, for some c inside it.",
               ["Multiply the limits on f′ by the length of the interval, then add f at the start.",
                "Slip: giving 20, the greatest change, as the greatest value."],
               steps("f is differentiable, f(2) = 5 and −3 ≤ f′(x) ≤ 4 for all x. Between which values must f(7) lie?",
                     "1. f is differentiable, so it is continuous, and the theorem applies on [2, 7].",
                     "2. f(7) − f(2) = 5·f′(c) for some c.",
                     "3. So −15 ≤ f(7) − 5 ≤ 20.",
                     "4. −10 ≤ f(7) ≤ 25.",
                     "Check: a line of slope 4 through (2, 5) reaches 5 + 4(5) = 25 at x = 7.")),
        screen("Absolute extrema from the graph of f′",
               "The candidates are the endpoints and the places where f′ changes sign. To compare them you need values of f. "
               "Start at one endpoint and add areas with their signs: the area between f′ and the axis over an interval is "
               "the change in f.",
               ["A high point of the graph of f′ is not a high point of f. There f only rises fastest.",
                "On the free response, deal with every candidate and both endpoints. Values of f do that most simply."],
               steps("f(0) = 5. On [0, 9] the graph of f′ is above the axis on (0, 2) with area 3, below on (2, 6) with area 8, "
                     "and above on (6, 9) with area 4. Find the greatest and least values of f.",
                     "1. Candidates: x = 0, 2, 6, 9.",
                     "2. f(2) = 5 + 3 = 8.",
                     "3. f(6) = 8 − 8 = 0.",
                     "4. f(9) = 0 + 4 = 4.",
                     "5. The greatest value is 8, at x = 2. The least is 0, at x = 6.",
                     "Check: 3 − 8 + 4 = −1, and f(9) − f(0) = 4 − 5 = −1.")),
    ],
    "curve_analysis": [
        screen("Plan: whose graph is this?",
               "Before you use a feature, say which function is drawn. On the graph of f′, height tells you whether f rises "
               "and slope tells you how f bends. If g(x) = f(x) − kx, then g′ = f′ − k, so g′ changes sign where the graph of "
               "f′ crosses the height k.",
               ["f has a point of inflection where f′ turns: at a high or a low point of the graph of f′.",
                "Relative minimum: f′ goes from negative to positive. Write it out: on the exam a sign chart alone is no reason.",
                "A squared factor in f′ or f″ gives a zero without a change of sign."]),
        screen("Example: constants from the shape",
               "Each fact about the shape is an equation. A relative extreme value means f′ = 0 there. A point of inflection "
               "means f″ = 0 there. Start with the equation that has one unknown.",
               ["f″ contains only a, so use the point of inflection first.",
                "On a cubic, the point of inflection is midway between the two extreme points."],
               steps("f(x) = x³ + ax² + bx has a relative extreme value at x = 4 and a point of inflection at x = 1. Where is its "
                     "other relative extreme value, and is it a maximum?",
                     "1. f″(1) = 6(1) + 2a = 0, so a = −3.",
                     "2. f′(4) = 3(16) − 6(4) + b = 0, so b = −24.",
                     "3. f′(x) = 3x² − 6x − 24 = 3(x − 4)(x + 2). The other is at x = −2.",
                     "4. There f′ goes from positive to negative: a maximum.",
                     "Check: −2 and 4 are both 3 units from x = 1.")),
        screen("Optimization: down to one variable",
               "Write the quantity you want to be greatest or least. The condition in the problem ties its letters together; "
               "use it to keep one letter. Say which values that letter can take. Then find where the derivative is 0 and "
               "show that this gives a maximum or a minimum.",
               ["Reason: the derivative changes sign there and nowhere else, or you compared with the ends.",
                "Read the question again at the end. It may ask for the size, the cost or the place."],
               steps("An open box with a square base must hold 12 ft³. The base costs $6 per ft² and the sides $2 per ft². What is "
                     "the least cost?",
                     "1. Base side x, height h: C = 6x² + 2(4xh).",
                     "2. x²h = 12, so h = 12/x² and C = 6x² + 96/x, x > 0.",
                     "3. C′ = 12x − 96/x² = 0 gives x³ = 8, x = 2.",
                     "4. C′ < 0 before 2 and C′ > 0 after, so it is the minimum: C = 24 + 48 = $72.",
                     "Check: x = 1.9 and x = 2.1 both cost about $72.2.")),
    ],
    # ------------------------------------------------------------------ integrals
    "riemann_accumulation": [
        screen("Plan: the sum, then the reason",
               "A table of rates asks two things. For the sum, write every width first, because they are often unequal, then "
               "the height each rectangle uses. For “more or less than the actual total?” ask only whether the rate "
               "increases or decreases. For trapezoids, ask how the graph bends.",
               ["Left sum: too small if the function increases, too large if it decreases. A right sum is the reverse.",
                "Trapezoids: too large if the graph is concave up, too small if it is concave down.",
                "g(x) = ∫ f(t) dt from a to x: g′ = f, so g can turn only where f changes sign.",
                "With an upper limit such as 3x, multiply by its derivative: g′(x) = f(3x)·3."]),
        screen("Example: a total from a table",
               "Rate times time is an amount, so the sum estimates a total. The rate is decreasing, and that alone settles "
               "whether the estimate is too large.",
               ["The first value of a right sum is at the right end of the first interval.",
                "Slip: using one width for all intervals. Here they are 2, 3 and 1."],
               steps("Water leaks at a strictly decreasing rate R(t), in liters per hour: R(0) = 20, R(2) = 14, R(5) = 9, R(6) = 8. "
                     "Estimate the total from t = 0 to t = 6 with a right sum. Is it too large?",
                     "1. Widths: 2, 3, 1.",
                     "2. Heights at the right ends: 14, 9, 8.",
                     "3. Sum: 2(14) + 3(9) + 1(8) = 63 liters.",
                     "4. Each height is the least rate on its interval, so 63 is too small.",
                     "Check: the left sum is 2(20) + 3(14) + 1(9) = 91. The total lies between 63 and 91.")),
        screen("A limit of sums is an integral",
               "In a limit of sums as n → ∞, find the factor with n on the bottom that multiplies the function. That is Δx, "
               "and its top number is b − a, the length of the interval. Inside the function, look for a + k·Δx. The number "
               "a is the lower limit.",
               ["Then replace a + k·Δx by x. What remains is the function to integrate.",
                "k = n gives the upper limit. Use this as a check."],
               steps("Write as an integral: the limit, as n → ∞, of the sum from k = 1 to n of (4/n)·√(2 + 4k/n).",
                     "1. Δx = 4/n, so the interval has length 4.",
                     "2. Inside the root: x = 2 + 4k/n, so it starts at a = 2.",
                     "3. The upper limit is b = 2 + 4 = 6.",
                     "4. The function is √x: ∫ √x dx from 2 to 6.",
                     "Check: k = n gives 2 + 4 = 6, the right end.")),
    ],
    "fundamental_theorem": [
        screen("Plan: use the equation twice",
               "An equation such as “∫ f(t) dt from a to x equals F(x)” holds two facts. Put x = a: the integral is "
               "0, and that gives a. Then differentiate both sides: the left side becomes f(x), and that gives the function.",
               ["Upper limit u(x): the derivative is f(u(x))·u′(x). Its derivative again needs the product rule.",
                "x in the lower limit: swap the limits and change the sign first.",
                "Known f(a) and f′: f(b) = f(a) + ∫ f′(x) dx from a to b."]),
        screen("Example: find the limit and the function",
               "Neither a nor f is given, and one equation is enough for both. Each step uses it in a different way.",
               ["An integral from a to a is 0, whatever f is.",
                "Slip: finding f by putting in numbers. You need the derivative of both sides."],
               steps("For all x, ∫ f(t) dt from a to x equals x³ + 2x − 12. Find a and f(a).",
                     "1. Put x = a: a³ + 2a − 12 = 0.",
                     "2. a = 2 works, and x³ + 2x always increases, so it is the only solution.",
                     "3. Differentiate both sides: f(x) = 3x² + 2.",
                     "4. f(2) = 3(4) + 2 = 14.",
                     "Check: ∫ (3t² + 2) dt from 2 to 3 is 21, and 27 + 6 − 12 = 21.")),
        screen("Signed areas, then the changes to f",
               "On a graph of lines and semicircles, geometry gives the exact integral. Cut the interval where the graph "
               "meets the axis, find each area and give it its sign. Deal with what is done to f last: a constant added to f "
               "adds that constant times the width.",
               ["Semicircle: (1/2)πr². Use the radius, not the width.",
                "∫ (c − f(x)) dx is c times the width minus ∫ f(x) dx."],
               steps("From x = 0 to x = 4 the graph of f is a semicircle above the axis. From (4, 0) it is a segment to (7, −2). "
                     "Find ∫ (3 − f(x)) dx from 0 to 7.",
                     "1. Semicircle, radius 2: (1/2)π(2)² = 2π.",
                     "2. Triangle below the axis: −(1/2)(3)(2) = −3.",
                     "3. So ∫ f(x) dx = 2π − 3.",
                     "4. The answer is 3(7) − (2π − 3) = 24 − 2π.",
                     "Check: 24 − 2π ≈ 17.7. It is below 21 because ∫ f(x) dx ≈ 3.3 is positive.")),
    ],
    "substitution": [
        screen("Plan: change all three parts",
               "Substitution changes the function, dx and the limits. Write u, then du, then the new limits, all before you "
               "rewrite the integral. If you are given ∫ f(u) du for an unknown f, aim to make your integral look exactly "
               "like it, limits included.",
               ["A missing constant: solve du for dx. The constant goes into a fraction in front.",
                "Split a sum first. A constant term needs no substitution.",
                "The derivative of the inside must be there, up to a constant. If x is left over, try another u or rewrite."]),
        screen("Example: the function is unknown",
               "You cannot integrate f, because you do not know it. But you know one integral of f. Change yours into that one.",
               ["New limits come from u = x², one at a time.",
                "Slip: keeping the old limits 1 and 3 for u. The given integral runs from 1 to 9."],
               steps("∫ f(u) du from 1 to 9 is 12. Find ∫ [x·f(x²) + 5] dx from 1 to 3.",
                     "1. Split: ∫ x·f(x²) dx and ∫ 5 dx.",
                     "2. u = x², du = 2x dx, so x dx = (1/2) du.",
                     "3. x = 1 gives u = 1, and x = 3 gives u = 9. The first part is (1/2)(12) = 6.",
                     "4. The second part is 5(3 − 1) = 10. The total is 16.",
                     "Check with f = 3/2, whose integral from 1 to 9 is 12: ∫ (1.5x + 5) dx from 1 to 3 is 6 + 10 = 16.")),
        screen("Nothing fits? Rewrite the fraction",
               "Some fractions have to change their form first. If the degree on top is at least the degree on the bottom, "
               "divide. If the bottom is a quadratic that does not factor, complete the square and aim for arctan. If −x² "
               "sits under a square root, complete the square and aim for arcsin.",
               ["∫ du/(u² + a²) = (1/a) arctan(u/a) + C. Do not forget 1/a.",
                "After division, a number over x + c integrates to a logarithm."],
               steps("Find ∫ 6/(x² − 4x + 13) dx.",
                     "1. Complete the square: x² − 4x + 13 = (x − 2)² + 9.",
                     "2. u = x − 2, du = dx: ∫ 6/(u² + 3²) du.",
                     "3. This is 6·(1/3) arctan(u/3) + C.",
                     "4. Answer: 2 arctan((x − 2)/3) + C.",
                     "Check at x = 2: the derivative of the answer is 2/3, and 6/(4 − 8 + 13) = 6/9 = 2/3.")),
    ],
    # ------------------------------------------------------------------ differential equations
    "slope_fields_modeling": [
        screen("Plan: phrase by phrase, then the rate 0",
               "Translate one phrase at a time. “Rate of change of V” is dV/dt. “At a constant rate” "
               "adds or subtracts a number. “Proportional to V” is k times V. Then use the extra fact, often a "
               "moment when nothing changes, to find k.",
               ["Set dy/dt = 0 to find the constant solutions. A solution that starts between two of them stays between them.",
                "The sign of dy/dt at the starting value tells you which constant solution y moves toward.",
                "Proportional to the difference between H and 20 is k(H − 20). If H approaches 20, k is negative."]),
        screen("Example: from words to the long run",
               "The question gives no moment without change, but it gives a rate at one moment. That is enough for k, and k "
               "gives the level at which the change stops.",
               ["Falling by 10 a month means dN/dt = −10. The minus sign matters.",
                "Slip: writing kN + 40 with a positive k. Then losses would add fish."],
               steps("A lake is given 40 fish a month and loses fish at a rate proportional to their number N. At N = 500 the "
                     "number is falling by 10 a month. At what N does it stop changing?",
                     "1. dN/dt = 40 − kN.",
                     "2. At N = 500: 40 − 500k = −10, so k = 0.1.",
                     "3. 40 − 0.1N = 0 gives N = 400.",
                     "4. Above 400 the number falls; below 400 it rises.",
                     "Check: at 500 it falls, toward 400.")),
        screen("Is it a solution? Match both sides",
               "To test a solution, put y and dy/dx into the equation. The two sides must agree for every x, not for one x. If "
               "the solution has unknown constants, collect the terms with x and the terms without. Each kind must match on "
               "its own.",
               ["One comparison for the x-terms, one for the constants: two equations for two unknowns.",
                "In a slope field, a line that is a solution follows the segments all the way along."],
               steps("For which m and b is y = mx + b a solution of dy/dx = 4x − 2y?",
                     "1. Left side: dy/dx = m.",
                     "2. Right side: 4x − 2(mx + b) = (4 − 2m)x − 2b.",
                     "3. The left side has no x-term, so 4 − 2m = 0 and m = 2.",
                     "4. The constants: 2 = −2b, so b = −1.",
                     "Check at (3, 5), which is on y = 2x − 1: the slope is 4(3) − 2(5) = 2.")),
    ],
    "separable_equations": [
        screen("Plan: separate, integrate, find C at once",
               "Bring every y to the dy side and every x to the dx side, by multiplying and dividing only. Integrate both "
               "sides and write + C. Put in the initial condition right away, while the equation is still simple. Solve for y "
               "last.",
               ["Factor before you separate: xy + 2y = y(x + 2). A sum such as x + y cannot be separated.",
                "Pick the root or the sign that fits the initial condition. y(0) = −3 needs the negative root.",
                "On the free response, work that never separates the variables, or leaves out + C, can earn few of the points."]),
        screen("Example: choose the right root",
               "Solving for y at the end gives two roots. The initial condition decides between them, so keep its sign in "
               "mind.",
               ["C goes in at step 2, on one side only.",
                "Slip: adding C after solving for y. The result is then a different function."],
               steps("dy/dx = (2x + 1)/y and y = −1 when x = 0. What is y when x = 3?",
                     "1. Separate: y dy = (2x + 1) dx.",
                     "2. Integrate: y²/2 = x² + x + C.",
                     "3. x = 0, y = −1: C = 1/2.",
                     "4. y² = 2x² + 2x + 1, and y starts negative, so y = −√(2x² + 2x + 1).",
                     "5. At x = 3: y = −√25 = −5.",
                     "Check: at x = 0 the formula gives −√1 = −1.")),
        screen("Heating and cooling: follow the difference",
               "When a temperature moves toward that of a room, it is the difference between the two that decays "
               "exponentially, not the temperature. Subtract the room first. In equal times the difference is multiplied by "
               "the same factor, so you may not need k at all.",
               ["dT/dt = k(T − R) with D = T − R becomes dD/dt = kD.",
                "A fraction that remains: e^(kt) = 1/3 gives k = −(ln 3)/t. The starting amount is not needed.",
                "Long run: dy/dx = 8 − y levels off where dy/dx = 0, at y = 8."],
               steps("Soup at 90°C stands in a 20°C room and cools at a rate proportional to the difference. After 10 minutes it "
                     "is at 48°C. What is it after 30 minutes?",
                     "1. Differences: 90 − 20 = 70, then 48 − 20 = 28.",
                     "2. The factor for 10 minutes is 28/70 = 0.4.",
                     "3. 30 minutes is three factors: 70(0.4)³ = 4.48.",
                     "4. The soup is at 20 + 4.48 ≈ 24.5°C.",
                     "Check: it must stay above 20. Using 90(48/90)³ would give 13.7, colder than the room.")),
    ],
    "average_value_motion": [
        screen("Plan: start plus net change",
               "Write the net rate first: rate in minus rate out, or v(t). The amount at time T is the starting amount plus "
               "the integral of the net rate from 0 to T. For a greatest or least amount, the candidates are both ends and the "
               "times when the net rate changes sign.",
               ["Farthest left or right: the same plan with v(t), plus the starting position.",
                "The integral of a rate is an amount. Divided by the length of the interval, it is an average rate.",
                "Unknown k in an average: set (1/(b − a))·∫ f(x) dx equal to the average and solve."]),
        screen("Example: the least and the greatest amount",
               "The amount falls while less comes in than goes out, then rises. The turning time comes from the rates, the "
               "amounts from an integral.",
               ["Compare all three amounts: at the start, at the turning time and at the end.",
                "Slip: leaving out the 40 gallons at the start."],
               steps("Water enters a tank at 6t gallons per hour and leaves at 12 gallons per hour, 0 ≤ t ≤ 6. At t = 0 it holds 40 "
                     "gallons. Find the least and greatest amounts.",
                     "1. Net rate: 6t − 12, zero at t = 2, negative before and positive after.",
                     "2. The amount at time T is 40 + ∫ (6t − 12) dt = 40 + 3T² − 12T.",
                     "3. At T = 2: 40 + 12 − 24 = 28.",
                     "4. At T = 6: 40 + 108 − 72 = 76.",
                     "5. The least is 28 gallons, the greatest 76.",
                     "Check: the 40 at the start lies between them.")),
        screen("Position, distance or average velocity?",
               "The same v(t) answers three questions. Decide which one is asked before you integrate.\n"
               "Final position: the starting position plus ∫ v dt.\n"
               "Total distance: ∫ |v| dt, split where v changes sign.\n"
               "Average velocity: ∫ v dt divided by the time.",
               ["Distance is never negative and never less than the size of the displacement.",
                "Average speed is total distance divided by time. It is not the average velocity."],
               steps("v(t) = 4 − 2t meters per second and x(0) = 3. Find x(6), the total distance and the average velocity for "
                     "0 ≤ t ≤ 6.",
                     "1. v changes sign at t = 2.",
                     "2. ∫ v dt is 4 from 0 to 2, and −16 from 2 to 6.",
                     "3. x(6) = 3 + 4 − 16 = −9.",
                     "4. The distance is 4 + 16 = 20 m.",
                     "5. The average velocity is −12/6 = −2 m/s.",
                     "Check: v is linear, so its average is (4 + (−8))/2 = −2.")),
    ],
    "integral_area_volume": [
        screen("Plan: draw one slice",
               "Sketch the region and one thin slice at right angles to the axis of integration. Write its height, its side or "
               "its two radii in terms of x. Then its area, and only then the integral. The limits are where the curves meet, "
               "or the lines the question gives.",
               ["Rotation about y = c: a radius is the distance from that line to a curve. The outer one is larger.",
                "Washers: π(R² − r²), never π(R − r)².",
                "Slices of side s: square s², semicircle with diameter s (π/8)s², isosceles right triangle with leg s (1/2)s².",
                "Unknown constant in a curve: first write the points where the curves meet in terms of it."]),
        screen("Example: rotate about another line",
               "The line y = −2 lies below the region, so every distance to it is the height of the curve plus 2.",
               ["The curve farther from the line gives the outer radius. Here that is y = x.",
                "Slip: using x and x² as radii. That rotates about the x-axis."],
               steps("The region between y = x and y = x² is rotated about the line y = −2. Find the volume.",
                     "1. The curves meet at x = 0 and x = 1, with y = x on top.",
                     "2. Outer radius x + 2, inner radius x² + 2.",
                     "3. (x + 2)² − (x² + 2)² = 4x − 3x² − x⁴.",
                     "4. V = π∫ (4x − 3x² − x⁴) dx from 0 to 1 = π(2 − 1 − 1/5) = 4π/5.",
                     "Check: the outer solid 19π/3 minus the hole 83π/15 is 4π/5.")),
        screen("Known slices and an unknown constant",
               "When a volume or an area is given and a constant is missing, work as usual and carry the letter along. The "
               "result is an equation for it. The base of the solid gives the side of a slice; the shape of the slice gives "
               "its area.",
               ["A semicircle on a diameter s has radius s/2 and area (1/2)π(s/2)² = (π/8)s².",
                "Slip: squaring kx to kx². It is k²x²."],
               steps("The base of a solid is bounded by y = kx, the x-axis and x = 3, k > 0. Slices at right angles to the x-axis "
                     "are semicircles with diameters in the base. The volume is 18π. Find k.",
                     "1. Diameter: s = kx.",
                     "2. Area of a slice: (π/8)k²x².",
                     "3. V = (π/8)k²·∫ x² dx from 0 to 3 = (9π/8)k².",
                     "4. (9π/8)k² = 18π gives k² = 16, so k = 4.",
                     "Check: it is half a cone. The end slice has radius 6 and area 18π, and (1/3)(18π)(3) = 18π.")),
    ],
    # ------------------------------------------------------------------ BC only
    "integration_techniques": [
        screen("Plan: choose the tool by the shape",
               "Look at the shape before you integrate.\n"
               "A product of two different kinds, such as x times eˣ or x² times ln x: parts.\n"
               "A fraction whose bottom factors: partial fractions.\n"
               "An infinite limit, or a bottom that is 0 in the interval: write a limit first, then use one of the other tools.",
               ["Parts: let u be the factor that gets simpler. ln x comes first, then powers of x.",
                "Parts with an unknown f: for ∫ x·f′(x) dx take u = x. You then need only values of f and ∫ f(x) dx.",
                "∫ 1/xᵃ dx from 1 to ∞ converges only for a > 1; from 0 to 1, only for a < 1."]),
        screen("Example: parts with an unknown function",
               "f itself is not given, only values and one integral. Parts moves the derivative from f to the other factor, "
               "and then the given facts are enough.",
               ["Put both ends into u·v, the lower end with a minus sign.",
                "Slip: forgetting du = 2 dx. The integral of f is multiplied by 2."],
               steps("f′ is continuous, f(0) = 1, f(2) = 5 and ∫ f(x) dx from 0 to 2 is 3. Find ∫ (2x + 1)·f′(x) dx from 0 to 2.",
                     "1. u = 2x + 1 and dv = f′(x) dx, so du = 2 dx and v = f(x).",
                     "2. u·v from 0 to 2: 5(5) − 1(1) = 24.",
                     "3. Subtract ∫ 2f(x) dx = 2(3) = 6.",
                     "4. The answer is 24 − 6 = 18.",
                     "Check by splitting: 2∫ x·f′(x) dx = 2(10 − 3) = 14 and ∫ f′(x) dx = 5 − 1 = 4. Together 18.")),
        screen("An infinite limit with partial fractions",
               "Write the integral up to b, find it, and let b → ∞ last. Each logarithm alone grows without bound, so do not "
               "take the limit term by term. Join them into the logarithm of one quotient first.",
               ["ln A − ln B = ln(A/B). As b → ∞ the quotient has a limit, although A and B do not.",
                "Compare for large x to see whether to expect a number: like 1/x² converges, like 1/x does not."],
               steps("Find ∫ 2/(x(x + 2)) dx from 1 to ∞.",
                     "1. 2/(x(x + 2)) = 1/x − 1/(x + 2).",
                     "2. Up to b: ln(b/(b + 2)) − ln(1/3).",
                     "3. As b → ∞, b/(b + 2) → 1 and its logarithm → 0.",
                     "4. The value is −ln(1/3) = ln 3 ≈ 1.10.",
                     "Check: for large x the function behaves like 2/x², so a finite value makes sense.")),
    ],
    "euler_logistic_arc": [
        screen("Plan: the first line for each type",
               "This topic holds three kinds of question, and each has its own first step.\n"
               "Euler's method: make rows of x, y and slope.\n"
               "Logistic growth: factor dP/dt.\n"
               "Arc length: find the derivatives, square and add them, and look for a perfect square under the root.",
               ["Euler, too large or too small: find d²y/dx² from the equation. Concave down means too large.",
                "Arc length given as ∫ √(1 + 9x⁴) dx: read (y′)² = 9x⁴, so y′ could be 3x².",
                "The step size is (end − start) ÷ the number of steps."]),
        screen("Example: Euler's method backward",
               "The final estimate is given and a constant is missing. Do the steps with the letter k in them. The last line "
               "is an equation for k.",
               ["New y = old y + slope × step. The second slope uses the new x and the new y.",
                "Slip: using the first slope twice. That is one long step, not two."],
               steps("y = f(x) solves dy/dx = 2x + ky with f(0) = 4 and k > 0. Two Euler steps of size 1/2 give f(1) ≈ 9.5. Find k.",
                     "1. First slope: 4k. So y₁ = 4 + (1/2)(4k) = 4 + 2k.",
                     "2. Second slope, at x = 1/2: 1 + k(4 + 2k).",
                     "3. y₂ = 4 + 2k + (1/2)(1 + 4k + 2k²) = k² + 4k + 4.5.",
                     "4. This equals 9.5, so k² + 4k − 5 = 0 and k = 1 (k = −5 is not positive).",
                     "Check with k = 1: 4, then 6, then 6 + (1/2)(7) = 9.5.")),
        screen("Logistic: read it, do not solve it",
               "Write dP/dt as kP(L − P). L is the carrying capacity, and every solution with P(0) > 0 approaches it. The "
               "population grows fastest at P = L/2. To get the greatest rate, put L/2 into dP/dt.",
               ["Above L the population falls toward L. Below L it rises toward L.",
                "Starting below L/2, the graph bends up until P reaches L/2 and bends down after that.",
                "Slip: giving L/2 as the greatest rate. It is the size at which the rate is greatest."],
               steps("dP/dt = 0.4P − P²/800 and P(0) = 100. What does P approach, and what is the greatest growth rate?",
                     "1. Factor: dP/dt = (P/800)(320 − P).",
                     "2. The carrying capacity is 320, so P rises from 100 toward 320.",
                     "3. Growth is fastest at P = 160, which P passes on the way.",
                     "4. The rate there is (160/800)(160) = 32.",
                     "Check: at P = 320, 0.4(320) = 128 and 320²/800 = 128, so the rate is 0.")),
    ],
    "parametric_vector": [
        screen("Plan: everything goes through t",
               "Slope, speed and position are all found in terms of t. If the question gives a condition instead of a time, "
               "such as a horizontal tangent or a point on the curve, solve it for t first. That t is what links the "
               "condition to the answer.",
               ["Horizontal tangent: dy/dt = 0 while dx/dt is not 0. The speed is then |dx/dt|.",
                "d²y/dx²: differentiate dy/dx with respect to t, then divide by dx/dt once more.",
                "Position: the known point plus the integral of each part of the velocity.",
                "To match equations to a curve, test t = 0 and then one small step after it."]),
        screen("Example: the second derivative",
               "dy/dx is a function of t. Its derivative with respect to t is not yet d²y/dx². One more division by dx/dt "
               "turns “per t” into “per x.”",
               ["Simplify dy/dx before you differentiate it.",
                "Slip: dividing y″(t) by x″(t). Here that gives 24/6 = 4, which is wrong."],
               steps("x = 3t² and y = 2t³ + 6t. Find d²y/dx² at t = 2.",
                     "1. dx/dt = 6t and dy/dt = 6t² + 6.",
                     "2. dy/dx = (6t² + 6)/(6t) = t + 1/t.",
                     "3. Its derivative with respect to t is 1 − 1/t².",
                     "4. Divide by dx/dt: (1 − 1/t²)/(6t). At t = 2 this is (3/4)/12 = 1/16.",
                     "Check the sign: from t = 1 to t = 2, x grows and the slope rises from 2 to 2.5. So it is positive.")),
        screen("Motion: find the moment, then the rest",
               "A question about a particle often hides the time in a phrase: when the tangent is vertical, when it is at rest, "
               "when it crosses an axis. Solve for that time. Position then needs an integral, and speed needs both parts of "
               "the velocity.",
               ["Integrate from the time of the known point, not always from 0.",
                "Speed is √((dx/dt)² + (dy/dt)²), a number that is never negative."],
               steps("A particle has velocity ⟨2t − 6, 3t²⟩ and is at (4, 0) at t = 1. Where is it, and how fast is it moving, when "
                     "its path has a vertical tangent?",
                     "1. Vertical: dx/dt = 2t − 6 = 0, so t = 3.",
                     "2. x(3) = 4 + ∫ (2t − 6) dt from 1 to 3 = 4 − 4 = 0.",
                     "3. y(3) = 0 + ∫ 3t² dt from 1 to 3 = 26.",
                     "4. It is at (0, 26), and its speed is √(0² + 27²) = 27.",
                     "Check: dy/dt = 27 is not 0, so the tangent really is vertical.")),
    ],
    "polar_calculus": [
        screen("Plan: find the angles first",
               "In an area problem the formula is the easy part; the limits decide the answer. Set the two r's equal and solve "
               "for θ. Try one angle between the solutions to see which curve is farther out. Then the area is "
               "(1/2)∫ (outer² − inner²) dθ between those angles.",
               ["Square each r by itself, then subtract. Do not square the difference.",
                "One petal or loop: the limits are two neighboring angles where r = 0. A whole cardioid: 0 to 2π.",
                "Before integrating: sin²θ = (1 − cos 2θ)/2 and cos²θ = (1 + cos 2θ)/2."]),
        screen("Example: inside one curve, outside another",
               "The two circles cross at two angles. Only between them is the first curve farther from the pole than the "
               "second.",
               ["At θ = π/2 the circle r = 2 sin θ is 2 units out and r = 1 is 1 unit out, so it is the outer curve.",
                "Slip: using 0 to π. That is the whole circle r = 2 sin θ, not the part outside r = 1."],
               steps("Find the area inside r = 2 sin θ and outside r = 1.",
                     "1. 2 sin θ = 1 gives θ = π/6 and θ = 5π/6.",
                     "2. Area = (1/2)∫ (4 sin²θ − 1) dθ from π/6 to 5π/6.",
                     "3. 4 sin²θ − 1 = 1 − 2 cos 2θ, with antiderivative θ − sin 2θ.",
                     "4. (1/2)[2π/3 + √3] = π/3 + √3/2 ≈ 1.91.",
                     "Check: the whole circle r = 2 sin θ has radius 1 and area π ≈ 3.14, which is larger.")),
        screen("Slopes and motion on a polar curve",
               "For anything about direction, go back to x = r cos θ and y = r sin θ. Both r and θ change, so each is a "
               "product: dx/dθ = (dr/dθ) cos θ − r sin θ and dy/dθ = (dr/dθ) sin θ + r cos θ.",
               ["The slope is dy/dx = (dy/dθ)/(dx/dθ). It is not dr/dθ.",
                "If θ changes with time, dx/dt = (dx/dθ)(dθ/dt).",
                "The distance from the pole is |r|. When r is negative and increasing, the point moves closer."],
               steps("Find the slope of the line tangent to r = 2 + cos θ at θ = π/2.",
                     "1. There r = 2 and dr/dθ = −sin θ = −1.",
                     "2. dx/dθ = (−1)(0) − 2(1) = −2.",
                     "3. dy/dθ = (−1)(1) + 2(0) = −1.",
                     "4. dy/dx = (−1)/(−2) = 1/2.",
                     "Check: dr/dθ is negative and r is positive, so the point moves left, down and closer to the pole.")),
    ],
    "series_convergence": [
        screen("Plan: ask in this order",
               "1. Do the terms go to 0? If not, the series diverges.\n"
               "2. Geometric or a p-series? Then you know the answer.\n"
               "3. Powers of n: keep the leading ones and compare with the p-series they give.\n"
               "4. Factorials or nth powers: ratio test.\n"
               "5. Alternating signs: test the absolute values first, then the alternating series test.",
               ["An argument names the test, shows that its conditions hold and states the conclusion.",
                "Comparison works below a convergent series or above a divergent one. Otherwise use limit comparison.",
                "A ratio limit of 1 decides nothing. Powers of n alone always give 1.",
                "Conditional convergence: the series converges, but its absolute values do not."]),
        screen("Example: absolutely, conditionally or not?",
               "This question is always two questions. First the series of absolute values. Only if that diverges do you need "
               "the alternating series test.",
               ["The alternating series test has two conditions: the terms go to 0, and from some point on they decrease.",
                "Slip: stopping after step 2 with “it diverges.” Only the absolute values do."],
               steps("Does ∑ (−1)ⁿ·√n/(n + 3) converge absolutely, conditionally or not at all?",
                     "1. √n/(n + 3) → 0, so go on.",
                     "2. Absolute values: compare with 1/√n. The quotient n/(n + 3) → 1, and ∑ 1/√n diverges (p = 1/2). So they "
                     "diverge.",
                     "3. The terms decrease from n = 3 on and go to 0, so the alternating series converges.",
                     "4. It converges conditionally.",
                     "Check: the terms for n = 3, 4, 5 are 0.289, 0.286, 0.280.")),
        screen("Sums, remainders and error",
               "The sum of a series is the limit of its partial sums Sₙ. What is left after n terms is the sum minus Sₙ. For an "
               "alternating series whose terms decrease to 0, the error after n terms is at most the first term you left out.",
               ["Terms from partial sums: aₙ = Sₙ − Sₙ₋₁.",
                "“Least N” questions: write the first term left out, then solve the inequality for N."],
               steps("What is the least N for which the first N terms of ∑ (−1)ⁿ⁺¹/(n² + 1), n ≥ 1, are guaranteed to give the sum "
                     "with an error less than 1/100?",
                     "1. 1/(n² + 1) decreases to 0, so the bound applies.",
                     "2. The first term left out is 1/((N + 1)² + 1).",
                     "3. It is less than 1/100 when (N + 1)² > 99.",
                     "4. So N + 1 = 10 and N = 9.",
                     "Check: term 10 is 1/101, small enough. Term 9 is 1/82, which is not.")),
    ],
    "power_series": [
        screen("Plan: the inside, then each end",
               "An interval of convergence is three jobs. The ratio test gives |x − a| < R. Then put each endpoint into the "
               "series and simplify. You get two series of numbers, and each needs its own test. The ratio test never "
               "decides an endpoint.",
               ["On the free response, test both endpoints and name the test you use at each.",
                "At the ends, (x − a)ⁿ is Rⁿ or (−R)ⁿ and cancels the Rⁿ on the bottom.",
                "A limit such as (sin x − x)/x³: write the first terms of the series. The lowest power left decides."]),
        screen("Example: an interval with one closed end",
               "Both ends give a series with √n on the bottom. At one end the signs alternate, and that makes the difference.",
               ["Write the endpoint series out before you name a test.",
                "Slip: a closed or an open interval by habit. The two ends often behave differently."],
               steps("Find the interval of convergence of ∑ (x − 4)ⁿ/(√n·6ⁿ), n ≥ 1.",
                     "1. The ratio test gives |x − 4|/6 < 1, so −2 < x < 10.",
                     "2. x = 10: the terms are 1/√n. This p-series, p = 1/2, diverges.",
                     "3. x = −2: the terms are (−1)ⁿ/√n. They alternate and their sizes decrease to 0, so the series converges.",
                     "4. The interval is −2 ≤ x < 10.",
                     "Check: the center 4 is halfway between −2 and 10.")),
        screen("Taylor polynomials: values and error",
               "A Taylor polynomial about a stores the derivatives of f at a: the coefficient of (x − a)ⁿ is f⁽ⁿ⁾(a)/n!. To "
               "read a derivative, multiply by n!. The Lagrange error bound uses the next derivative: M·|x − a|ⁿ⁺¹/(n + 1)!, "
               "where M is a bound on its size.",
               ["The bound is for the size of the error. The true value lies that far above or below, at most.",
                "Slip: using the degree n where the bound needs n + 1, in the power and in the factorial.",
                "A known series with kx inside: put kx into every term. The term with xⁿ is multiplied by kⁿ."],
               steps("P(x) = 4 − 3(x − 1) + 5(x − 1)² is the second-degree Taylor polynomial for f about x = 1, and |f‴(x)| ≤ 12 on "
                     "[1, 2]. Find f″(1) and bound the error of P(1.5).",
                     "1. f″(1)/2! = 5, so f″(1) = 10.",
                     "2. P(1.5) = 4 − 3(0.5) + 5(0.5)² = 3.75.",
                     "3. The error is at most 12(0.5)³/3! = 0.25.",
                     "Check: so f(1.5) lies between 3.5 and 4.")),
    ],
}
