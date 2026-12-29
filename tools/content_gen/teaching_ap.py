"""Teaching cards (the mini-lesson before each lesson's questions) for the AP
courses and the skills added to fill SAT/ACT gaps.

Cards are written compactly with :func:`card`; each has a summary, key points,
a worked example and two or three follow-up screens.
"""
from __future__ import annotations


def card(title, body, points, example, *screens):
    """screens: (title, body, [key points]) tuples shown after the summary."""
    out = {"title": title, "body": body, "key_points": list(points), "worked_example": example}
    if not screens:
        # A short card still gets two screens: the idea, then the example with
        # the remaining reminders.
        half = (len(points) + 1) // 2
        out["screens"] = [{"title": title, "body": body, "key_points": list(points[:half])},
                          {"title": "Worked example", "body": example, "key_points": list(points[half:]) or list(points)}]
        return out
    out["screens"] = [{"title": title, "body": body, "key_points": list(points), "worked_example": example}] + [
        {"title": t, "body": b, "key_points": list(k)} for t, b, k in screens]
    return out


TEACHING_AP = {
    # ---- Calculus AB / BC ------------------------------------------------
    "limits_continuity": card(
        "Limits & Continuity",
        "A limit describes the value a function approaches near a point, whether or not the function is defined there. "
        "A function is continuous at a point when the limit exists, the function is defined, and the two agree.",
        ["Try direct substitution first; 0/0 means more work (factor, rationalize, or use a known limit).",
         "A two-sided limit exists only when the left- and right-hand limits agree.",
         "At infinity, compare degrees: equal degrees give the ratio of leading coefficients.",
         "sin(u)/u → 1 as u → 0."],
        "lim (x² − 9)/(x − 3) as x → 3: factor to (x − 3)(x + 3)/(x − 3) = x + 3, which tends to 6.",
        ("Three ways a limit can fail", "A limit fails to exist when the one-sided limits differ (a jump), when the values grow "
         "without bound (a vertical asymptote), or when the function oscillates. A hole is different: the limit exists there, "
         "but the function is undefined or defined 'wrongly'.",
         ["Jump: one-sided limits differ.", "Removable (hole): the limit exists; redefine the point to fix it.",
          "Vertical asymptote: a factor of the denominator that does not cancel."]),
        ("The Intermediate Value Theorem", "If f is continuous on [a, b], it takes every value between f(a) and f(b). "
         "Each time a continuous function's values move from one side of a target to the other, it must hit the target in between.",
         ["Continuity on a closed interval is required.", "A sign change guarantees a zero.",
          "It guarantees existence, not the location or the exact count."])),
    "derivative_basics": card(
        "Derivatives: Definition & Basic Rules",
        "The derivative f′(a) is the instantaneous rate of change of f at a: the limit of the average rate of change "
        "(f(a + h) − f(a))/h as h → 0, and the slope of the tangent line.",
        ["Power rule: d/dx xⁿ = n·xⁿ⁻¹ (works for negative and fractional n).",
         "(fg)′ = f′g + fg′ and (f/g)′ = (f′g − fg′)/g².",
         "(sin x)′ = cos x, (cos x)′ = −sin x, (eˣ)′ = eˣ, (ln x)′ = 1/x.",
         "Tangent line at x = a: y − f(a) = f′(a)(x − a)."],
        "f(x) = 3x² − 5x: f′(x) = 6x − 5, so the slope at x = 2 is 7 and the tangent line is y − 2 = 7(x − 2).",
        ("Average vs instantaneous", "An average rate of change uses two points: (f(b) − f(a))/(b − a). The derivative is the "
         "limit of those averages as the points merge. From a table, estimate f′ with the two nearest values.",
         ["Average rate = slope of a secant line.", "Derivative = slope of the tangent line.",
          "Units of f′: units of f per unit of x."]),
        ("Recognizing a derivative in disguise", "A limit such as ((2 + h)³ − 8)/h as h → 0 is the definition of the "
         "derivative of x³ at x = 2. Identify the function and the point, then differentiate instead of expanding.",
         ["Spot f(a + h) − f(a) over h.", "Differentiate, then substitute a."])),
    "derivative_composite": card(
        "Chain Rule, Implicit & Inverse Derivatives",
        "The chain rule differentiates a function of a function: (f(g(x)))′ = f′(g(x))·g′(x). Implicit differentiation "
        "applies it to equations that are not solved for y.",
        ["Differentiate the outside (leaving the inside alone), then multiply by the inside's derivative.",
         "Implicit: every y-term picks up a factor dy/dx; then solve for dy/dx.",
         "Inverse: (f⁻¹)′(b) = 1/f′(a) where f(a) = b.",
         "Second derivative: differentiate f′ again."],
        "d/dx (3x + 1)⁴ = 4(3x + 1)³·3 = 12(3x + 1)³.",
        ("Implicit differentiation", "For x² + y² = 25, differentiate both sides: 2x + 2y·(dy/dx) = 0, so dy/dx = −x/y. "
         "Products such as xy need the product rule: y + x·(dy/dx).",
         ["Treat y as a function of x.", "Collect the dy/dx terms and factor.", "Substitute the point at the end."]),
        ("Chain rule from a table", "For h(x) = f(g(x)), h′(a) = f′(g(a))·g′(a). Read g(a) first, then look up f′ at that "
         "value, not at a.",
         ["Evaluate the inside function first.", "f′ is taken at g(a).", "Multiply by g′(a)."])),
    "derivative_context": card(
        "Derivatives in Context",
        "Derivatives describe change in real situations: velocity and acceleration, related rates, tangent-line "
        "approximations, and limits that give 0/0.",
        ["Position x(t): velocity v = x′, acceleration a = v′; at rest when v = 0.",
         "Related rates: write an equation linking the quantities, differentiate with respect to t, then substitute.",
         "Linearization: f(x) ≈ f(a) + f′(a)(x − a) near a.",
         "L'Hospital: for 0/0 or ∞/∞, lim f/g = lim f′/g′."],
        "A circle's radius grows at 2 cm/s. Since A = πr², dA/dt = 2πr·(dr/dt) = 2π(5)(2) = 20π cm²/s when r = 5.",
        ("Related rates, step by step", "Name the changing quantities, write the relationship that holds at every instant, "
         "differentiate both sides with respect to time, and only then plug in the instant's values.",
         ["Never substitute a changing quantity before differentiating.", "Decreasing quantities have negative rates.",
          "Check the units of the answer."]),
        ("Over- or underestimate?", "A tangent line lies below a concave-up graph and above a concave-down graph. So a "
         "linear approximation underestimates where f″ > 0 and overestimates where f″ < 0.",
         ["Concave up: tangent line is below (underestimate).", "Concave down: tangent line is above (overestimate)."])),
    "derivative_analysis": card(
        "Analysing Functions with Derivatives",
        "The signs of f′ and f″ reveal where a function rises, falls, peaks and bends. The Mean Value Theorem links the "
        "average rate of change on an interval to the derivative somewhere inside it.",
        ["f′ > 0: increasing; f′ < 0: decreasing.",
         "Relative max: f′ changes + to −; relative min: − to +.",
         "f″ > 0: concave up; f″ < 0: concave down; an inflection point is where f″ changes sign.",
         "Absolute extrema on [a, b]: compare critical points and both endpoints.",
         "MVT: if f is continuous on [a, b] and differentiable inside, some c has f′(c) = (f(b) − f(a))/(b − a)."],
        "f(x) = x³ − 3x: f′ = 3(x − 1)(x + 1). f′ changes + to − at x = −1 (relative max) and − to + at x = 1 (relative min).",
        ("Optimization", "Write the quantity to optimize as a function of one variable, find where its derivative is zero, "
         "and confirm it is a maximum or minimum (sign change, second derivative, or endpoints).",
         ["Use the constraint to eliminate a variable.", "Check endpoints of the feasible interval.",
          "Answer the question asked: the value, or where it occurs."]),
        ("Second Derivative Test", "If f′(c) = 0 and f″(c) > 0, f has a relative minimum at c; if f″(c) < 0, a relative "
         "maximum. If f″(c) = 0 the test says nothing.",
         ["Concave up at a flat point: minimum.", "Concave down at a flat point: maximum."])),
    "integration": card(
        "Integration & the Fundamental Theorem",
        "A definite integral accumulates a rate of change: it is the signed area between a graph and the x-axis. The "
        "Fundamental Theorem of Calculus connects it to antiderivatives.",
        ["Riemann sums approximate an integral with rectangles (left, right, midpoint) or trapezoids.",
         "FTC: ∫ₐᵇ f(x) dx = F(b) − F(a) where F′ = f.",
         "d/dx ∫ₐˣ f(t) dt = f(x); with upper limit g(x), multiply by g′(x).",
         "Area below the x-axis counts as negative.",
         "u-substitution reverses the chain rule."],
        "∫₀² (3x² + 1) dx = [x³ + x] from 0 to 2 = 10.",
        ("Riemann sums from a table", "Multiply each subinterval's width by a height: the left endpoint's value, the right "
         "endpoint's value, or (for a trapezoid) the average of the two. Widths need not be equal.",
         ["Left sum: heights from left endpoints.", "Trapezoidal sum = average of the left and right sums.",
          "Use the widths the table gives."]),
        ("Substitution", "Look for an inside function whose derivative also appears. With u = x² + 1, the integral of "
         "2x(x² + 1)³ dx becomes the integral of u³ du. For a definite integral, change the limits to u-values.",
         ["Choose u = the inside function.", "Replace dx using du.", "Change the limits, or substitute back."])),
    "differential_equations": card(
        "Differential Equations",
        "A differential equation relates a function to its derivatives. A slope field pictures it; separation of "
        "variables solves many of the ones on the exam.",
        ["A slope field shows the slope dy/dx at each point; solution curves follow the segments.",
         "Separable: move all y's to one side and all x's to the other, then integrate.",
         "dy/dt = ky has solutions y = y₀e^(kt): exponential growth (k > 0) or decay (k < 0).",
         "Use the initial condition to find the constant."],
        "dy/dx = 2y with y(0) = 3: dy/y = 2 dx, ln|y| = 2x + C, so y = 3e^(2x).",
        ("Reading a slope field", "Substitute a point into the equation to get the slope there. Segments are horizontal "
         "where dy/dx = 0; if the slopes depend only on y, every row of the field looks the same.",
         ["Horizontal segments mark dy/dx = 0.", "Slopes that depend only on x repeat down each column.",
          "An equilibrium solution is a horizontal line y = c with dy/dx = 0."]),
        ("Exponential models", "‘The rate of change is proportional to the amount’ translates to dy/dt = ky. Doubling time "
         "T satisfies e^(kT) = 2, so k = (ln 2)/T; a half-life works the same way with a negative rate.",
         ["Proportional to the amount → dy/dt = ky.", "k = (ln 2)/doubling time."])),
    "integration_applications": card(
        "Applications of Integration",
        "Integrals compute averages, net change, areas between curves and volumes.",
        ["Average value of f on [a, b]: (1/(b − a))·∫ₐᵇ f(x) dx.",
         "Area between curves: ∫ (top − bottom) dx between the intersection points.",
         "Disk method about the x-axis: V = π∫ (radius)² dx; known cross-sections: V = ∫ (area of a slice) dx.",
         "Displacement = ∫ v dt; total distance = ∫ |v| dt."],
        "Area between y = 2x and y = x²: they meet at x = 0 and 2, so the area is ∫₀² (2x − x²) dx = 4/3.",
        ("Displacement vs distance", "If the velocity changes sign, split the interval at the turning point. Displacement "
         "adds the signed pieces; total distance adds their absolute values.",
         ["Find where v = 0.", "Final position = initial position + displacement."]),
        ("Net change from a rate", "The integral of a rate over an interval is the net change in the quantity. Amount at "
         "the end = starting amount + ∫ (rate in − rate out) dt.",
         ["Integrate rates to get amounts.", "Add the starting amount."])),
    "advanced_integration": card(
        "Further Integration (BC)",
        "BC adds integration by parts, partial fractions, improper integrals, Euler's method and logistic growth.",
        ["Parts: ∫u dv = uv − ∫v du.",
         "Partial fractions: split 1/((x − a)(x − b)) into A/(x − a) + B/(x − b), then integrate to logarithms.",
         "∫₁^∞ 1/xᵖ dx converges (to 1/(p − 1)) only when p > 1.",
         "Euler's method: y_new = y + h·(slope at the current point).",
         "Logistic dP/dt = kP(1 − P/L): P → L, and growth is fastest at P = L/2."],
        "∫ x·eˣ dx with u = x, dv = eˣ dx: x·eˣ − ∫ eˣ dx = x·eˣ − eˣ + C.",
        ("Improper integrals", "Replace the infinite limit (or the point where the integrand blows up) with a variable, "
         "integrate, and take the limit. If the limit is finite the integral converges; otherwise it diverges.",
         ["∫₀^∞ e^(−kx) dx = 1/k.", "∫₀¹ 1/xᵖ dx converges only when p < 1."]),
        ("Euler's method", "Start at the initial point. At each step compute the slope from the differential equation, "
         "move right by the step size h, and change y by h times that slope. Recompute the slope at every step.",
         ["New y = old y + h·slope.", "Recompute the slope each step."])),
    "parametric_polar_vector": card(
        "Parametric, Polar & Vector Functions (BC)",
        "Curves can be described by a parameter t, by polar coordinates (r, θ), or as the path of a vector-valued "
        "position function.",
        ["Parametric slope: dy/dx = (dy/dt)/(dx/dt).",
         "Velocity vector ⟨x′(t), y′(t)⟩; speed = √(x′² + y′²); distance = ∫ speed dt.",
         "Arc length: ∫ √((dx/dt)² + (dy/dt)²) dt.",
         "Polar area: (1/2)∫ r² dθ; x = r cos θ, y = r sin θ."],
        "x = t², y = t³: dy/dx = 3t²/(2t) = 3t/2, so the slope at t = 2 is 3.",
        ("Tangents to parametric curves", "The tangent is horizontal where dy/dt = 0 (and dx/dt ≠ 0) and vertical where "
         "dx/dt = 0 (and dy/dt ≠ 0).",
         ["Horizontal: dy/dt = 0.", "Vertical: dx/dt = 0."]),
        ("Polar curves", "r = a is a circle of radius a; r = 2a cos θ is a circle of radius a through the origin; "
         "r = a sin(nθ) is a rose. Area uses (1/2)∫ r² dθ over one trace of the curve.",
         ["Convert with x² + y² = r².", "Find the θ-interval for one trace before integrating."])),
    "infinite_series": card(
        "Infinite Series (BC)",
        "A series is the sum of infinitely many terms. Tests decide whether it converges; Taylor series write functions "
        "as power series.",
        ["Geometric: ∑ arⁿ = a/(1 − r) when |r| < 1; diverges otherwise.",
         "p-series ∑ 1/nᵖ converges only when p > 1; if the terms do not tend to 0, the series diverges.",
         "Alternating series with terms decreasing to 0 converge; the error is at most the first omitted term.",
         "Taylor coefficient of (x − a)ⁿ: f⁽ⁿ⁾(a)/n!.",
         "eˣ = ∑ xⁿ/n!, sin x = x − x³/3! + …, cos x = 1 − x²/2! + …, 1/(1 − x) = ∑ xⁿ."],
        "4 + 2 + 1 + 1/2 + … is geometric with a = 4, r = 1/2: the sum is 4/(1 − 1/2) = 8.",
        ("Radius of convergence", "Apply the ratio test to a power series and solve for |x − a| < R. Then test each "
         "endpoint separately: one may converge while the other diverges.",
         ["Ratio test gives the radius.", "Check endpoints by substituting them."]),
        ("Building new series", "Substitute into a known series: replacing x with 2x in eˣ gives ∑ (2x)ⁿ/n!. Multiply or "
         "divide by powers of x to shift every exponent.",
         ["Substitute, then simplify each term.", "Conditional convergence: converges, but not absolutely."])),
    # ---- Precalculus -----------------------------------------------------
    "rates_of_change": card(
        "Rates of Change",
        "The average rate of change of f on [a, b] is (f(b) − f(a))/(b − a). How those rates themselves change tells "
        "you the shape of the graph.",
        ["Constant rate of change: linear. Constant second differences: quadratic.",
         "Constant ratio over equal steps: exponential.",
         "Rates of change increasing: concave up; decreasing: concave down.",
         "Units: output units per input unit."],
        "f(1) = 3 and f(4) = 15: the average rate of change on [1, 4] is (15 − 3)/(4 − 1) = 4.",
        ("Reading a table", "With equally spaced inputs, list the differences between consecutive outputs. Equal "
         "differences mean linear; if the differences of the differences are equal, quadratic; if consecutive outputs "
         "share a ratio, exponential.",
         ["First differences constant → linear.", "Second differences constant → quadratic.",
          "Common ratio → exponential."]),
        ("Concavity without calculus", "If the average rates of change over consecutive equal intervals are increasing, "
         "the graph bends upward (concave up) even if the function is decreasing.",
         ["Increasing vs decreasing is about the outputs.", "Concavity is about how the rate changes."])),
    "rational_functions": card(
        "Polynomial & Rational Functions",
        "A polynomial's degree and leading coefficient control its end behavior; a rational function's zeros, holes and "
        "asymptotes come from its factored numerator and denominator.",
        ["Zeros: where the numerator is zero and the denominator is not.",
         "Vertical asymptote: a denominator factor that does not cancel. Hole: a factor that cancels.",
         "Horizontal asymptote: compare degrees (equal → ratio of leading coefficients; bottom larger → y = 0).",
         "Even multiplicity: the graph touches the axis; odd: it crosses."],
        "f(x) = (x − 2)(x + 1)/((x − 2)(x − 5)) has a hole at x = 2, a vertical asymptote at x = 5 and a zero at x = −1.",
        ("End behavior of polynomials", "Only the leading term matters far from the origin. Even degree: both ends go the "
         "same way; odd degree: opposite ways. A positive leading coefficient sends the right end up.",
         ["Even degree, positive lead: up on both ends.", "Odd degree, positive lead: down on the left, up on the right."]),
        ("Inequalities", "Find the zeros and undefined points, mark them on a number line, and test the sign on each "
         "interval. Include a zero for ≤ or ≥, but never a point where the denominator is zero.",
         ["Sign can change only at zeros and asymptotes.", "Exclude values that make the denominator zero."])),
    "function_composition_inverses": card(
        "Composition, Inverses & Transformations",
        "Composition feeds one function's output into another; an inverse undoes a function; transformations shift, "
        "stretch and reflect a graph.",
        ["(f ∘ g)(x) = f(g(x)): work from the inside out.",
         "f⁻¹(b) = a exactly when f(a) = b; swap x and y and solve to find a formula.",
         "Exponential and logarithmic functions with the same base are inverses.",
         "y = a·f(b(x − h)) + k: shift right h and up k; a scales outputs, b compresses inputs by 1/b."],
        "f(x) = 2x + 3: swap and solve x = 2y + 3 to get f⁻¹(x) = (x − 3)/2.",
        ("Inverses and one-to-one", "A function has an inverse only if no output repeats. The graph of f⁻¹ is the "
         "reflection of f across y = x, so domains and ranges (and asymptotes) swap.",
         ["Repeated outputs → not invertible.", "A vertical asymptote of f becomes a horizontal asymptote of f⁻¹."]),
        ("Tracking a point", "If (p, q) is on f, then on g(x) = f(x − h) + k the point moves to (p + h, q + k); on "
         "g(x) = a·f(x) it becomes (p, aq); on g(x) = f(bx) it becomes (p/b, q).",
         ["Inside changes act on x (and feel backwards).", "Outside changes act on y."])),
    "trig_functions": card(
        "Trigonometric Functions",
        "On the unit circle, cos θ and sin θ are the x- and y-coordinates of the point at angle θ. Sinusoidal functions "
        "model anything that repeats.",
        ["π radians = 180°; arc length s = rθ (θ in radians).",
         "y = a·sin(b(x − c)) + d: amplitude |a|, period 2π/b, midline y = d.",
         "Tangent has period π.",
         "Law of Sines: a/sin A = b/sin B. Law of Cosines: c² = a² + b² − 2ab·cos C."],
        "y = 3 sin(πx/4) + 5 has amplitude 3, midline y = 5 and period 2π ÷ (π/4) = 8.",
        ("Exact values", "Learn the first-quadrant values for π/6, π/4 and π/3; every other special angle uses one of "
         "them as a reference angle with the sign of its quadrant (sine is positive in I and II, cosine in I and IV).",
         ["sin π/6 = 1/2, sin π/4 = √2/2, sin π/3 = √3/2.", "Cosine takes the same values in reverse order."]),
        ("Modeling", "From a maximum and a minimum: amplitude = (max − min)/2 and midline = (max + min)/2. The period "
         "sets the coefficient 2π/period. Use cosine if the model starts at a maximum, sine if it starts at the midline.",
         ["Amplitude is half the range.", "Coefficient of x = 2π/period."])),
    "trig_equations_identities": card(
        "Trigonometric Equations & Identities",
        "Identities rewrite trigonometric expressions; equations are solved with reference angles and inverse functions.",
        ["sin²θ + cos²θ = 1; 1 + tan²θ = sec²θ.",
         "sin 2θ = 2 sin θ cos θ; cos 2θ = 1 − 2sin²θ.",
         "sin(α ± β) = sin α cos β ± cos α sin β; cos(α ± β) = cos α cos β ∓ sin α sin β.",
         "arcsin and arctan return angles in [−π/2, π/2]; arccos returns angles in [0, π]."],
        "sin x = 1/2 on [0, 2π): the reference angle is π/6 and sine is positive in Quadrants I and II, so x = π/6 or 5π/6.",
        ("Solving equations", "Isolate the trigonometric function (factor if the equation is quadratic in it), find the "
         "reference angle, then list every angle in the interval whose quadrant gives the right sign.",
         ["Quadratic in sin x? Factor it.", "sin(kx) = c has k times as many solutions on [0, 2π)."]),
        ("Finding one value from another", "Given sin θ and the quadrant, use sin²θ + cos²θ = 1 for the size of cos θ and "
         "the quadrant for its sign.",
         ["A Pythagorean triple often appears.", "The quadrant decides the sign."])),
    "polar_functions": card(
        "Polar Coordinates & Functions",
        "A point can be located by its distance r from the origin and an angle θ. Polar functions r = f(θ) draw circles, "
        "roses and limaçons.",
        ["x = r cos θ, y = r sin θ, r² = x² + y².",
         "(r, θ), (r, θ + 2π) and (−r, θ + π) name the same point.",
         "r = a cos(nθ): n petals if n is odd, 2n if n is even.",
         "Distance from the origin is |r|."],
        "(2, π/3) in rectangular form: x = 2 cos(π/3) = 1 and y = 2 sin(π/3) = √3.",
        ("How r changes", "As θ increases, the point moves away from the origin when |r| is increasing: r positive and "
         "increasing, or r negative and decreasing.",
         ["Track |r|, not r.", "r = 0 means the curve passes through the origin."]),
        ("Limaçons", "Take a and b positive. Then r = a + b cos θ has an inner loop when a < b, is a cardioid when a = b, and has no loop when a > b.",
         ["a < b: inner loop.", "a = b: cardioid."])),
    # ---- SAT / ACT gap skills -------------------------------------------
    "nonlinear_equations": card(
        "Nonlinear Equations & Systems",
        "Rational and radical equations are solved by clearing the denominator or the radical; both steps can introduce "
        "extraneous solutions, so always check.",
        ["Rational: multiply by the common denominator; reject values that make a denominator zero.",
         "Radical: isolate the radical, square both sides, then check each candidate.",
         "Line and parabola: set the expressions equal and solve the quadratic.",
         "One intersection point means the discriminant is zero."],
        "√(x + 3) = x − 3: squaring gives x² − 7x + 6 = 0, so x = 1 or 6. Only x = 6 checks: at x = 1 the left side is 2 and the right side is −2.",
        ("Equivalent rational expressions", "Factor before canceling: (x² − 9)/(x − 3) = x + 3. To add fractions, use a "
         "common denominator: 1/(x + 1) + 1/(x + 2) = (2x + 3)/((x + 1)(x + 2)).",
         ["Cancel factors, never terms.", "Common denominator before adding."]),
        ("Quadratic form", "x⁴ − 5x² + 4 = 0 is a quadratic in u = x²: (u − 1)(u − 4) = 0, so x = ±1 or ±2.",
         ["Substitute u = x².", "Each positive u gives two values of x."])),
    "statistical_inference": card(
        "Inference from Data",
        "A random sample lets you estimate a population value, with a margin of error. How the data were collected "
        "decides what you may conclude.",
        ["Estimate ± margin of error gives the plausible range for the population value.",
         "Larger random samples give smaller margins of error.",
         "Random sampling → you can generalize to the population sampled.",
         "Random assignment → you can conclude cause and effect."],
        "56% of a random sample support a plan, margin of error 4 points: the population value is plausibly between 52% and 60%.",
        ("Observational study or experiment?", "If researchers only observe, they can report an association. Only an "
         "experiment that randomly assigns treatments can show that one thing causes another.",
         ["Association is not causation.", "Self-selected groups may differ in other ways."]),
        ("Scaling up a sample", "If 18 of 120 sampled items have a property, estimate 18/120 = 15% of the whole "
         "population. Results apply only to the population the sample was drawn from.",
         ["Multiply the population size by the sample proportion.", "Do not generalize beyond the sampled population."])),
    "matrices_vectors": card(
        "Matrices & Vectors",
        "A matrix is a rectangular array of numbers; a vector has a magnitude and a direction and is written by its "
        "components.",
        ["Add matrices entry by entry; a scalar multiplies every entry.",
         "AB needs A's columns to equal B's rows; each entry is a row of A times a column of B.",
         "det [a b; c d] = ad − bc.",
         "⟨a, b⟩ + ⟨c, d⟩ = ⟨a + c, b + d⟩; |⟨a, b⟩| = √(a² + b²)."],
        "[1 2; 3 4]·[5 6; 7 8]: the row 1, column 1 entry is 1·5 + 2·7 = 19.",
        ("Matrix dimensions", "An m × n matrix times an n × p matrix is m × p. If the inner numbers do not match, the "
         "product is undefined, and AB usually differs from BA.",
         ["Inner dimensions must match.", "The outer dimensions give the result's size."]),
        ("Vectors", "Parallel vectors are scalar multiples of each other. A position after t seconds is the starting "
         "point plus t times the velocity vector.",
         ["Scalar multiples are parallel.", "Magnitude uses the Pythagorean theorem."])),
    # ---- AP Physics 1 ------------------------------------------------------
    "kinematics": card(
        "Kinematics",
        "Kinematics describes motion without asking what causes it. With constant acceleration, three equations link "
        "displacement, velocity, acceleration and time, and each one leaves out exactly one of those quantities.",
        ["v = v₀ + at; Δx = v₀t + ½at²; v² = v₀² + 2aΔx.",
         "Free fall: a = g downward at every point of the flight, including the top.",
         "The exam's sheet gives g = 9.8 m/s². Our questions say when to use 10, as the course does. The exam accepts both.",
         "Slope of position–time = velocity; slope of velocity–time = acceleration; area under velocity–time = displacement.",
         "Speeding up: velocity and acceleration point the same way. Slowing down: they point opposite ways."],
        "A car at 6 m/s accelerates at 2 m/s² for 4 s. v = 6 + (2)(4) = 14 m/s, and Δx = (6)(4) + ½(2)(4)² = 40 m.",
        ("Projectiles", "Treat horizontal and vertical motion separately. Horizontally nothing changes the velocity; "
         "vertically the object is in free fall. Time is the one quantity the two motions share.",
         ["Horizontal: x = vₓt, with vₓ constant.", "Vertical: use the free-fall equations with a = g.",
          "A ball dropped and a ball launched horizontally from the same height land together.",
          "At the top of the path the speed equals vₓ; it is not zero."]),
        ("Choosing an equation", "List what you know and what you want, then pick the equation that leaves out the "
         "quantity you neither have nor need.",
         ["No time given or asked: v² = v₀² + 2aΔx.", "No final velocity: Δx = v₀t + ½at².",
          "Signs matter: choose a positive direction and keep it."])),
    "forces_dynamics": card(
        "Forces & Newton's Laws",
        "The net force on an object sets its acceleration: F_net = ma. Draw a free-body diagram of one object, resolve "
        "the forces along convenient axes, and apply the law along each axis.",
        ["First law: zero net force means constant velocity (which includes rest).",
         "Third law: forces come in pairs that act on two different objects, equal in size and opposite in direction.",
         "Kinetic friction f = μₖN; static friction adjusts up to a maximum of μₛN.",
         "On an incline: mg sin θ along the surface, mg cos θ into it."],
        "A 5 kg crate is pushed with 30 N against 10 N of friction. F_net = 20 N, so a = 20/5 = 4 m/s².",
        ("Systems and tension", "Objects that move together share an acceleration. Find it by treating them as one "
         "system (total mass, external forces only), then isolate one object to find the force between them.",
         ["Two blocks pushed together: a = F/(m₁ + m₂).", "Atwood machine: a = (m₁ − m₂)g/(m₁ + m₂).",
          "A light string has the same tension along its length."]),
        ("Circular motion and gravity", "An object moving in a circle at constant speed accelerates toward the center "
         "at v²/r. Some real force (tension, friction, gravity, a normal force) must supply the net inward force mv²/r.",
         ["Centripetal force is a role, not a new force.", "Gravitation: F = Gm₁m₂/r², an inverse-square law.",
          "Orbital speed v = √(GM/r) does not depend on the satellite's mass."])),
    "work_energy_power": card(
        "Work, Energy & Power",
        "Work is energy transferred by a force: W = Fd cos θ. The net work on an object equals its change in kinetic "
        "energy, and when only conservative forces act, kinetic plus potential energy stays constant.",
        ["K = ½mv²; gravitational U = mgh; spring U = ½kx².",
         "A force perpendicular to the motion does no work.",
         "With friction: initial mechanical energy − energy dissipated = final mechanical energy.",
         "Power is the rate of energy transfer: P = W/t = Fv."],
        "A child slides from rest down a frictionless 5 m slide: mgh = ½mv², so v = √(2·10·5) = 10 m/s.",
        ("Choosing the system", "Energy questions depend on what you include in the system. If the Earth is in the "
         "system, gravity appears as potential energy; if it is not, gravity does work on the object from outside.",
         ["Internal conservative forces: potential energy.", "External forces: work that changes the system's energy.",
          "Friction converts mechanical energy to thermal energy."]),
        ("Scaling", "Because K depends on v² and spring energy on x², doubling the speed or the stretch quadruples the "
         "energy. Stopping distance under a constant braking force grows with v² as well.",
         ["Double v → 4× the kinetic energy.", "Double x → 4× the spring energy.",
          "Area under a force–position graph is the work done."])),
    "linear_momentum": card(
        "Momentum & Collisions",
        "Momentum p = mv is a vector. A net force acting for a time delivers an impulse that changes it: FΔt = Δp. With "
        "no net external force, a system's total momentum is conserved.",
        ["Impulse = area under a force–time graph.",
         "Every collision conserves momentum when external forces are negligible.",
         "Elastic: kinetic energy is conserved too. Perfectly inelastic: the objects stick together.",
         "A longer stopping time means a smaller force for the same change in momentum."],
        "A 2 kg cart at 6 m/s sticks to a 1 kg cart at rest: (2)(6) = (3)v, so v = 4 m/s.",
        ("Direction matters", "A ball that bounces back changes momentum by more than one that stops, because its "
         "velocity reverses sign: Δp = m(v_after − v_before) with opposite signs.",
         ["Rebound: Δp = m(v₁ + v₂) in size.", "Pick a positive direction before writing any numbers."]),
        ("Center of mass", "The center of mass moves as if all the system's mass were there and only external forces "
         "acted. Collisions and explosions inside the system cannot change its velocity.",
         ["x_cm = (m₁x₁ + m₂x₂)/(m₁ + m₂).", "v_cm = total momentum / total mass.",
          "Objects pushed apart from rest get equal and opposite momenta."])),
    "torque_rotation": card(
        "Torque & Rotation",
        "Torque is the turning effect of a force: τ = rF sin θ, largest when the force is perpendicular to the lever "
        "arm. Rotational motion mirrors linear motion with θ, ω and α in place of x, v and a.",
        ["ω = ω₀ + αt; θ = ω₀t + ½αt²; ω² = ω₀² + 2αθ.",
         "v = rω links a point's linear speed to the angular speed.",
         "Rotational form of Newton's second law: τ_net = Iα.",
         "Rotational inertia grows with mass placed far from the axis: I = Σmr²."],
        "A 20 N force applied perpendicular to a wrench 0.3 m from the bolt gives τ = (0.3)(20) = 6 N·m.",
        ("Equilibrium", "An object in equilibrium has zero net force and zero net torque. Take torques about a point "
         "where an unknown force acts, so that force drops out of the equation.",
         ["Seesaw: m₁d₁ = m₂d₂.", "A uniform beam's weight acts at its center.",
          "Clockwise torques balance counterclockwise torques."]),
        ("Rotational inertia", "Two objects of equal mass and radius can respond differently to the same torque. A hoop "
         "(I = MR²) is harder to spin up than a solid disk (I = ½MR²) because its mass sits farther from the axis.",
         ["More mass far from the axis → larger I.", "Larger I → smaller angular acceleration for the same torque."])),
    "rotational_energy_momentum": card(
        "Rotational Energy & Angular Momentum",
        "A spinning object has kinetic energy ½Iω² and angular momentum L = Iω. With no net external torque, angular "
        "momentum is conserved, which is why a skater spins faster when she pulls her arms in.",
        ["Rolling without slipping: K = ½Mv² + ½Iω², with v = Rω.",
         "Conservation: I₁ω₁ = I₂ω₂.",
         "A net torque changes angular momentum: τΔt = ΔL.",
         "Work done by a torque: W = τθ."],
        "A skater at 2 rad/s with I = 4 kg·m² pulls in to I = 2 kg·m²: (4)(2) = (2)ω, so ω = 4 rad/s.",
        ("Rolling down a ramp", "A rolling object shares its energy between moving and spinning, so it reaches the "
         "bottom more slowly than one that slides without friction. The smaller its rotational inertia for its mass and "
         "radius, the faster it goes.",
         ["Sphere beats disk beats hoop.", "Mass and radius cancel for objects of the same shape.",
          "Hoop: v = √(gh). Disk: v = √(4gh/3)."]),
        ("Orbits", "Gravity exerts no torque about the central body, so an orbiting object's angular momentum is "
         "constant: it moves fastest when closest. For circular orbits v = √(GM/r) and T² is proportional to r³.",
         ["r₁v₁ = r₂v₂ at the nearest and farthest points.", "Larger orbit → lower speed and longer period."])),
    "oscillations": card(
        "Simple Harmonic Motion",
        "Simple harmonic motion happens when the restoring force is proportional to the displacement: F = −kx. The "
        "motion repeats with a period that does not depend on the amplitude.",
        ["Mass on a spring: T = 2π√(m/k).", "Simple pendulum (small angles): T = 2π√(L/g).",
         "Frequency f = 1/T; angular frequency ω = 2πf.",
         "Total energy E = ½kA² is constant; it swaps between kinetic and potential."],
        "A 1 kg block on a 100 N/m spring: T = 2π√(1/100) = 0.2π s, about 0.63 s.",
        ("Where things are largest", "At equilibrium the speed is greatest and the acceleration is zero. At the "
         "turning points the speed is zero and the acceleration is greatest.",
         ["v_max = Aω at x = 0.", "a_max = Aω² at x = ±A.", "Speed at position x: v = ω√(A² − x²)."]),
        ("Reading x(t) = A cos(ωt)", "The number in front is the amplitude; the number multiplying t is the angular "
         "frequency. From ω you get T = 2π/ω and f = ω/(2π).",
         ["x = 0.2 cos(4πt): A = 0.2 m, ω = 4π rad/s, T = 0.5 s, f = 2 Hz."])),
    "fluids": card(
        "Fluids",
        "Density is mass per volume and pressure is force per area. In a fluid at rest, pressure increases with depth: "
        "P = P₀ + ρgh, whatever the shape of the container.",
        ["Gauge pressure is ρgh; absolute pressure adds the pressure above the surface.",
         "Buoyant force = weight of the fluid displaced = ρ_fluid·V_submerged·g.",
         "A floating object displaces its own weight of fluid; the fraction submerged is ρ_object/ρ_fluid.",
         "Continuity: A₁v₁ = A₂v₂ for an incompressible fluid."],
        "At 5 m depth in water: gauge pressure = (1,000)(10)(5) = 50,000 Pa = 50 kPa.",
        ("Buoyancy", "The buoyant force depends on the volume of fluid displaced, not on the object's mass or its "
         "depth. A submerged object hanging from a string feels T = mg − F_b.",
         ["Same volume submerged → same buoyant force.", "Sinks if denser than the fluid; floats if less dense."]),
        ("Moving fluids", "Where a pipe narrows, the fluid speeds up (continuity), and along a horizontal streamline "
         "faster flow means lower pressure (Bernoulli). Water leaves a hole a depth h below the surface at √(2gh).",
         ["P + ½ρv² + ρgh is constant along a streamline.", "Halving the diameter quadruples the speed.",
          "Flow rate Q = Av."])),
    # ---- AP Chemistry ------------------------------------------------------
    "atomic_structure": card(
        "Atoms, Moles & Periodic Trends",
        "The mole links what you can weigh to the number of particles: one mole is 6.02 × 10²³ particles and has a "
        "mass in grams equal to the formula mass. An atom's electron arrangement explains where it sits in the "
        "periodic table and how it behaves.",
        ["moles = mass ÷ molar mass; particles = moles × 6.02 × 10²³.",
         "Average atomic mass = Σ(isotope mass × fractional abundance).",
         "Electrons fill 1s, 2s, 2p, 3s, 3p, 4s in order; the outer-shell electrons are the valence electrons.",
         "Empirical formula: convert masses to moles, then divide by the smallest."],
        "36 g of water (18 g/mol) is 2.0 mol, which is 1.2 × 10²⁴ molecules and contains 4.0 mol of hydrogen atoms.",
        ("Periodic trends and Coulomb's law", "The attraction between the nucleus and an electron grows with nuclear "
         "charge and shrinks with distance. Across a period the nuclear charge rises while the shell stays the same; "
         "down a group the valence shell is farther out and more shielded.",
         ["Atomic radius: decreases across a period, increases down a group.",
          "Ionization energy and electronegativity: increase across, decrease down.",
          "Among ions with the same number of electrons, more protons means a smaller ion."]),
        ("Photoelectron spectra", "Each peak in a photoelectron spectrum is one subshell. Its position shows how "
         "tightly those electrons are held, and its height shows how many electrons the subshell contains.",
         ["Add the electrons in all peaks to identify the element.",
          "Electrons in a peak at higher binding energy are closer to the nucleus."])),
    "bonding_structure": card(
        "Bonding & Molecular Structure",
        "Atoms bond by transferring electrons (ionic), sharing them (covalent) or pooling them (metallic). A Lewis "
        "structure counts the valence electrons, and VSEPR turns that count into a three-dimensional shape.",
        ["Metal + nonmetal: ionic. Two nonmetals: covalent (polar if their electronegativities differ).",
         "Electron domains: 2 → linear (sp), 3 → trigonal planar (sp²), 4 → tetrahedral (sp³).",
         "Lone pairs change the shape's name: 3 bonds + 1 lone pair is trigonal pyramidal; 2 + 2 is bent.",
         "A single bond is one σ bond; a double bond is σ + π; a triple bond is σ + 2π."],
        "NH₃ has 8 valence electrons: three N–H bonds and one lone pair on N. Four electron domains (sp³) with one "
        "lone pair gives a trigonal pyramidal molecule with bond angles near 107°.",
        ("Polar or nonpolar?", "A molecule is polar when its bond dipoles do not cancel. Symmetric shapes with "
         "identical outer atoms (CO₂, BF₃, CH₄, SF₆) are nonpolar even though their bonds are polar.",
         ["Lone pairs on the central atom usually make a molecule polar.",
          "Formal charge = valence electrons − nonbonding electrons − bonds."]),
        ("Coulomb's law in solids", "Ionic attractions grow with larger charges and smaller ions, so MgO melts far "
         "higher than NaCl. Shorter, higher-order covalent bonds are stronger: C≡C > C=C > C–C.",
         ["Compare charges first, then sizes.", "Ionic solids are brittle and conduct only when molten or dissolved.",
          "Network covalent solids (diamond, SiO₂) are hard with very high melting points."])),
    "intermolecular_forces": card(
        "Intermolecular Forces",
        "Intermolecular forces are the attractions between separate molecules. They are much weaker than covalent "
        "bonds, but they decide boiling points, vapor pressures and what dissolves in what.",
        ["London dispersion forces act between all particles and grow with the number of electrons.",
         "Dipole–dipole forces act between polar molecules.",
         "Hydrogen bonding needs H bonded directly to N, O or F.",
         "Stronger attractions: higher boiling point, lower vapor pressure, higher viscosity."],
        "H₂O boils at 100°C but H₂S at −60°C: both are bent and polar, but only water forms hydrogen bonds.",
        ("Like dissolves like", "Substances mix when the new attractions between them are comparable to the ones they "
         "replace. Ionic and polar substances dissolve in water (ion–dipole forces, hydrogen bonds); nonpolar "
         "substances dissolve in nonpolar solvents.",
         ["Dissolved ionic compounds separate into ions surrounded by oriented water molecules.",
          "In chromatography, the component most attracted to the moving solvent travels farthest."]),
        ("Boiling is not bond breaking", "Boiling a molecular substance separates whole molecules; the covalent bonds "
         "inside each molecule stay intact. Melting an ionic or network solid, by contrast, means overcoming ionic or "
         "covalent bonds, which is why those melting points are so high.",
         ["Compare like with like: similar size first, then polarity and hydrogen bonding.",
          "A larger electron cloud can outweigh a dipole (HBr boils above HCl)."])),
    "gases_solutions": card(
        "Gases & Solutions",
        "An ideal gas obeys PV = nRT: its particles have negligible volume and no attractions. Molarity measures "
        "solution concentration as moles of solute per liter of solution.",
        ["At constant T: P₁V₁ = P₂V₂. At constant P: V₁/T₁ = V₂/T₂, with T in kelvins.",
         "One mole of any ideal gas occupies 22.4 L at STP.",
         "Partial pressure = mole fraction × total pressure; partial pressures add.",
         "M = n/V, and for a dilution M₁V₁ = M₂V₂."],
        "Diluting 25 mL of 6.0 M HCl to 150 mL: (6.0)(25) = M₂(150), so M₂ = 1.0 M.",
        ("Kinetic molecular theory", "Temperature measures the average kinetic energy of the particles. At the same "
         "temperature all gases have the same average kinetic energy, so lighter particles move faster. Real gases "
         "deviate from ideal behavior at high pressure and low temperature.",
         ["Pressure comes from collisions with the walls.", "Attractions lower the pressure; particle volume raises it.",
          "Most ideal: high temperature, low pressure."]),
        ("Light and matter", "Absorbance is proportional to concentration (Beer's law, A = εbc), so a calibration "
         "line turns an absorbance reading into a concentration. Different regions of the spectrum probe different "
         "motions.",
         ["Microwave: rotation. Infrared: bond vibration. UV/visible: electronic transitions.",
          "Photon energy E = hν: higher frequency means more energy and a shorter wavelength."])),
    "chemical_reactions": card(
        "Chemical Reactions & Stoichiometry",
        "A balanced equation is a recipe in moles. To get from an amount of one substance to an amount of another, "
        "convert to moles, apply the mole ratio from the coefficients, and convert back.",
        ["grams A → moles A → moles B → grams B.",
         "The limiting reactant is the one that would make the least product.",
         "Net ionic equations show only the species that change; spectator ions are left out.",
         "Oxidation is loss of electrons; reduction is gain."],
        "2H₂ + O₂ → 2H₂O: 8.0 g of O₂ is 0.25 mol, which gives 0.50 mol of H₂O, or 9.0 g.",
        ("Three kinds of reaction", "Precipitation reactions form an insoluble solid from ions. Acid–base reactions "
         "transfer a proton. Oxidation–reduction reactions transfer electrons, which shows up as changes in oxidation "
         "numbers.",
         ["Ag⁺(aq) + Cl⁻(aq) → AgCl(s).", "H⁺(aq) + OH⁻(aq) → H₂O(l).", "Zn(s) + Cu²⁺(aq) → Zn²⁺(aq) + Cu(s)."]),
        ("Oxidation numbers", "Assign oxygen −2 (−1 in peroxides) and hydrogen +1 (−1 in metal hydrides), then make the "
         "total equal the charge on the species. An element whose number goes up is oxidized; one whose number goes down is reduced.",
         ["In H₂SO₄: 2(+1) + S + 4(−2) = 0, so S is +6.", "An element on its own has oxidation number 0."])),
    "kinetics": card(
        "Kinetics",
        "Kinetics is about how fast a reaction goes. The rate law, rate = k[A]ᵐ[B]ⁿ, comes from experiment: the "
        "orders m and n are not the coefficients of the balanced equation.",
        ["Compare two experiments in which only one concentration changes: doubling it multiplies the rate by 2ᵐ.",
         "First order: constant half-life, and ln[A] against time is a straight line.",
         "Second order: 1/[A] against time is a straight line. Zero order: [A] against time is.",
         "Rates of change of different species are in the ratio of their coefficients."],
        "Doubling [A] quadruples the rate, and doubling [B] doubles it: rate = k[A]²[B].",
        ("Collisions and energy", "Molecules react only when they collide with enough energy (at least the activation "
         "energy) and a suitable orientation. Raising the temperature increases the fraction of collisions with "
         "enough energy; a catalyst opens a pathway with a lower activation energy.",
         ["Eₐ(forward) = E(transition state) − E(reactants).", "ΔH = E(products) − E(reactants).",
          "A catalyst changes neither ΔH nor the equilibrium constant."]),
        ("Mechanisms", "Most reactions happen in several elementary steps. The slowest step sets the rate, and for "
         "an elementary step the orders do equal the coefficients. An intermediate is made and then used up; a "
         "catalyst is used and then regenerated.",
         ["Rate law = rate law of the slow step.", "Replace any intermediate using a fast equilibrium before it."])),
    "thermochemistry": card(
        "Thermochemistry",
        "Heat flows from hot to cold until temperatures match. The heat a substance absorbs is q = mcΔT, and at "
        "constant pressure the heat of a reaction is its enthalpy change, ΔH.",
        ["Exothermic: ΔH < 0, surroundings warm up. Endothermic: ΔH > 0, surroundings cool.",
         "Calorimetry: q(reaction) = −q(solution).",
         "Hess's law: reverse a step → change the sign of ΔH; multiply a step → multiply ΔH.",
         "ΔH° = Σ ΔH°f(products) − Σ ΔH°f(reactants)."],
        "Warming 100 g of water by 10°C takes q = (100)(4.2)(10) = 4,200 J.",
        ("Bond enthalpies", "Breaking bonds absorbs energy and forming bonds releases it. An estimate of ΔH is the "
         "energy of all bonds broken minus the energy of all bonds formed.",
         ["H₂ + Cl₂ → 2HCl: (436 + 243) − 2(432) = −185 kJ.", "Count every bond, including the coefficients."]),
        ("Phase changes", "During melting or boiling the temperature stays constant: the energy added goes into "
         "overcoming attractions between particles, not into speeding them up.",
         ["Flat parts of a heating curve are phase changes.", "Vaporization takes more energy than melting."])),
    "chemical_equilibrium": card(
        "Equilibrium",
        "At equilibrium the forward and reverse reactions run at equal rates, so concentrations stop changing. The "
        "equilibrium constant K is products over reactants, each raised to its coefficient, leaving out pure solids "
        "and liquids.",
        ["Q has the same form as K but uses current concentrations.",
         "Q < K: the reaction proceeds toward products. Q > K: toward reactants.",
         "Reverse a reaction → 1/K. Multiply its coefficients by n → Kⁿ. Add reactions → multiply their K values.",
         "Only temperature changes the value of K."],
        "N₂O₄ ⇌ 2NO₂ with [NO₂] = 0.20 M and [N₂O₄] = 0.10 M: K = (0.20)²/0.10 = 0.40.",
        ("Le Châtelier's principle", "A system at equilibrium responds to a disturbance by shifting to partly undo "
         "it. Adding a reactant shifts toward products; shrinking the volume shifts toward the side with fewer moles "
         "of gas; heating shifts in the endothermic direction.",
         ["A catalyst does not shift the position.", "An inert gas at constant volume does not shift it either."]),
        ("Solubility equilibria", "For a slightly soluble salt, Ksp is the product of the ion concentrations at "
         "saturation. For a 1:1 salt of solubility s, Ksp = s²; for a 1:2 salt, Ksp = 4s³. A common ion lowers the "
         "solubility.",
         ["Precipitate forms when Q > Ksp.", "The solid itself never appears in the expression."])),
    "acids_bases": card(
        "Acids & Bases",
        "pH = −log[H₃O⁺], and at 25°C pH + pOH = 14. A strong acid or base ionizes completely; a weak one reaches "
        "an equilibrium described by Ka or Kb.",
        ["Strong acid: [H₃O⁺] equals the acid's concentration.",
         "Weak acid: [H₃O⁺] ≈ √(Ka × C) when little ionizes.",
         "Conjugate pairs differ by one H⁺, and Ka × Kb = Kw = 1.0 × 10⁻¹⁴.",
         "Larger Ka (smaller pKa) means a stronger acid."],
        "0.10 M HA with Ka = 1.0 × 10⁻⁵: [H₃O⁺] = √(1.0 × 10⁻⁶) = 1.0 × 10⁻³ M, so pH = 3.",
        ("Buffers", "A buffer contains a weak acid and its conjugate base in comparable amounts, so it can absorb "
         "added acid or base. Its pH follows pH = pKa + log([base]/[acid]).",
         ["Equal amounts: pH = pKa.", "Ten times more base: pH = pKa + 1.",
          "Choose an acid whose pKa is close to the pH you need."]),
        ("Titrations", "At the equivalence point, moles of acid equal moles of base. Strong acid with strong base "
         "gives pH 7; a weak acid with a strong base gives pH above 7. Halfway to equivalence in a weak-acid "
         "titration, pH = pKa.",
         ["For one-to-one reactions, M × V of the acid = M × V of the base.", "Pick an indicator that changes near the equivalence-point pH."])),
    "thermodynamics_electrochemistry": card(
        "Thermodynamics & Electrochemistry",
        "A process is thermodynamically favorable when ΔG = ΔH − TΔS is negative. Entropy rises when matter becomes "
        "more dispersed: solids to liquids to gases, or fewer moles of gas to more.",
        ["ΔH < 0 and ΔS > 0: favorable at all temperatures. ΔH > 0 and ΔS < 0: never.",
         "Same signs: the temperature decides, switching at T = ΔH/ΔS.",
         "Convert ΔS from J/K to kJ/K before combining it with ΔH.",
         "ΔG° < 0 goes with K > 1 and E°cell > 0."],
        "ΔH° = −100 kJ, ΔS° = −200 J/K at 300 K: ΔG° = −100 − (300)(−0.200) = −40 kJ.",
        ("Galvanic cells", "A galvanic cell turns a favorable redox reaction into electrical work. Oxidation happens "
         "at the anode and reduction at the cathode, and electrons flow through the wire from anode to cathode.",
         ["E°cell = E°(cathode) − E°(anode), using reduction potentials.",
          "The half-reaction with the higher E° is the reduction.", "ΔG° = −nFE°."]),
        ("Electrolysis", "An electrolytic cell uses an external source to force an unfavorable reaction. The charge "
         "passed, current × time, tells how many moles of electrons flowed: divide by 96,500 C/mol.",
         ["moles of metal = moles of electrons ÷ charge on the ion.",
          "Favorable does not mean fast: a large activation energy can make a reaction too slow to see."])),
    # ---- AP U.S. History -----------------------------------------------------
    "apush_period_1": card(
        "Period 1 · 1491–1607",
        "Before 1492 the Americas held hundreds of distinct societies shaped by their environments, from maize-growing "
        "Pueblo towns to mobile hunters of the Plains. Spanish arrival began an exchange of crops, animals and diseases "
        "that remade both hemispheres.",
        ["Native societies were diverse: settled farmers, hunters and gatherers, and large trading centers.",
         "The Columbian Exchange carried disease to the Americas and new crops to Europe.",
         "Spain built its empire on Native and then African labor (encomienda, missions, a caste system).",
         "Europeans debated how Native people should be treated, without ending their exploitation."],
        "Asked for a direct result of the Columbian Exchange, look for epidemics among Native peoples or population "
        "growth in Europe from American crops, not for events of English colonization a century later.",
        ("Themes to watch", "Questions on this period usually test how environment shaped Native societies and how "
         "contact changed both sides of the Atlantic.",
         ["Environment and economy go together.", "Contact meant exchange, conflict and adaptation at once."]),
        ("Reading the questions", "Most wrong answers describe something real from a different time or place. "
         "Check each option against the period's dates and the people involved.",
         ["Rule out anachronisms first.", "Then ask which option is the most direct cause or effect."])),
    "apush_period_2": card(
        "Period 2 · 1607–1754",
        "European powers planted colonies with different goals. The English colonies grew into distinct regions: a "
        "Chesapeake of tobacco plantations, a New England of Puritan towns, diverse middle colonies and a lower South "
        "built on rice and enslaved labor.",
        ["Geography and motives produced regional differences among the English colonies.",
         "Bacon's Rebellion pushed Chesapeake planters toward enslaved African labor.",
         "Mercantilism tied colonial trade to England through the Navigation Acts.",
         "Colonists gained experience in self-government; the Great Awakening challenged old authority."],
        "Why did the Chesapeake turn to slavery after 1676? Planters feared another uprising of landless former "
        "servants, so they chose a labor force held for life.",
        ("Conflict on the frontier", "English expansion brought repeated wars with Native peoples, while the Pueblo "
         "Revolt of 1680 forced Spain to accommodate Native practices.",
         ["King Philip's War broke Native power in southern New England.", "Spain, France and England dealt with Native nations differently."]),
        ("Comparing regions", "Many questions ask for a comparison. Name the labor system, the settlers and the "
         "economy of each region before choosing.",
         ["New England: families, towns, mixed economy.", "Chesapeake: servants then enslaved labor, tobacco."])),
    "apush_period_3": card(
        "Period 3 · 1754–1800",
        "Victory in the French and Indian War left Britain with debts and new territory to govern. Its attempts to "
        "tax and control the colonies ended a long period of loose oversight and led to independence, a first weak "
        "national government and then the Constitution.",
        ["After 1763 colonists resisted taxes as violations of their rights as British subjects.",
         "The Articles of Confederation created a weak central government; Shays' Rebellion exposed its limits.",
         "The Constitution rested on compromise; the Bill of Rights answered Anti-Federalist fears.",
         "The 1790s brought the first parties and arguments over federal power and foreign policy."],
        "The Stamp Act (1765) led to boycotts and a colonial congress; the Coercive Acts were the response to the "
        "Boston Tea Party (1773). Keeping the order straight answers most causation questions.",
        ("From protest to a republic", "Resistance began as a defense of traditional rights and became a revolution "
         "in ideas about government by consent.",
         ["Common Sense and the Declaration made the case for independence.", "Saratoga brought the French alliance."]),
        ("The first party system", "Hamilton's financial program, the Whiskey Rebellion and the Alien and Sedition "
         "Acts divided Federalists from Democratic-Republicans.",
         ["Federalists favored a strong central government.", "Jefferson and Madison answered with the Virginia and Kentucky Resolutions."])),
    "apush_period_4": card(
        "Period 4 · 1800–1848",
        "The young republic doubled in size, fought Britain again and built canals, factories and a national market. "
        "Politics grew more democratic for white men even as slavery expanded and reform movements multiplied.",
        ["The Marshall Court strengthened federal power (Marbury, McCulloch).",
         "The Market Revolution linked regions and changed work, especially in the North.",
         "Jacksonian democracy widened white male participation; Indian removal forced Native nations west.",
         "The Second Great Awakening energized temperance, abolition and women's rights."],
        "The Erie Canal (1825) lowered shipping costs, made New York City a commercial center and tied the Northeast "
        "to the Midwest, a classic example of the Market Revolution.",
        ("Sectional tension", "The Missouri Compromise and the Nullification Crisis showed that slavery and states' "
         "rights could threaten the Union long before the Civil War.",
         ["36°30′ line: slavery barred to the north in the Louisiana territory.", "Tariffs divided the industrial North from the cotton South."]),
        ("Reform", "Reformers believed society could be improved. Abolitionists and women's rights advocates borrowed "
         "the language of the Declaration of Independence.",
         ["Seneca Falls, 1848: a call for women's rights.", "Nat Turner's Rebellion led to harsher slave codes."])),
    "apush_period_5": card(
        "Period 5 · 1844–1877",
        "Expansion to the Pacific reopened the question of slavery in the territories. A decade of failed compromises "
        "ended in secession and civil war, followed by an attempt to rebuild the nation and define freedom.",
        ["Land won from Mexico made slavery's expansion the central political issue.",
         "The Kansas–Nebraska Act and the Dred Scott decision deepened the sectional divide.",
         "Emancipation changed the purpose of the war and opened the Union army to Black soldiers.",
         "Reconstruction amendments redefined citizenship; the Compromise of 1877 ended federal enforcement."],
        "Kansas–Nebraska Act (1854) → repeal of the Missouri Compromise line → violence in Kansas and the birth of "
        "the Republican Party.",
        ("Why compromise failed", "Each settlement between 1850 and 1857 left one section feeling it had lost. By 1860 "
         "the national parties had split along sectional lines.",
         ["Fugitive Slave Act angered the North.", "Lincoln's election triggered secession of the Deep South."]),
        ("Reconstruction's legacy", "Freed people voted, held office and built institutions. Violence and waning "
         "northern will reversed many gains, but the Fourteenth and Fifteenth Amendments remained for later use.",
         ["Black Codes prompted stronger federal action.", "Sharecropping replaced slavery as the South's labor system."])),
    "apush_period_6": card(
        "Period 6 · 1865–1898",
        "Railroads, steel and oil made the United States an industrial giant. Cities filled with immigrants, the West "
        "was settled at the expense of Native nations, and workers and farmers challenged the power of big business.",
        ["Corporations consolidated into trusts; defenders cited Social Darwinism.",
         "Labor fought back in major strikes (1877, Homestead, Pullman), usually losing to courts and troops.",
         "Farmers' grievances produced the Populist Party and its Omaha Platform.",
         "Government began to regulate (Interstate Commerce Act, Sherman Antitrust Act)."],
        "Why did the Pullman Strike fail? A federal injunction and troops broke it, a common pattern in Gilded Age "
        "labor disputes.",
        ("The West and the South", "The Dawes Act broke up tribal lands and Wounded Knee ended armed resistance on the "
         "Plains. In the South, Plessy v. Ferguson upheld segregation.",
         ["Assimilation policy cost Native nations land and autonomy.", "'Separate but equal' lasted until 1954."]),
        ("Immigration and reform", "New immigrants from southern and eastern Europe crowded industrial cities. "
         "Nativists pushed for limits, while settlement houses offered aid.",
         ["Chinese Exclusion Act, 1882.", "Hull House, 1889."])),
    "apush_period_7": card(
        "Period 7 · 1890–1945",
        "The United States became a world power and its government took on new responsibilities. Progressives "
        "regulated business, the New Deal answered the Great Depression, and two world wars transformed the nation's "
        "role abroad.",
        ["Progressive reforms: consumer protection, the Federal Reserve, women's suffrage.",
         "The 1920s mixed prosperity with nativism and cultural conflict.",
         "The New Deal created a limited welfare state and backed labor unions.",
         "World War II ended the Depression and made the United States a global leader."],
        "The Triangle Shirtwaist fire (1911) led New York to pass workplace safety laws: a disaster, public outrage, "
        "then reform, a typical Progressive Era sequence.",
        ("War and civil liberties", "In both world wars the government restricted liberties, from the Espionage and "
         "Sedition Acts to the confinement of Japanese Americans.",
         ["Wartime fears often outweighed constitutional protections.", "The Senate kept the United States out of the League of Nations."]),
        ("Continuity and change", "Compare reform eras: Progressives worked mostly through regulation, while the New "
         "Deal offered direct relief and economic security.",
         ["Social Security and the Wagner Act, 1935.", "The GI Bill shaped postwar prosperity."])),
    "apush_period_8": card(
        "Period 8 · 1945–1980",
        "After World War II the United States led a global contest against communism while enjoying long prosperity "
        "at home. Movements for civil rights and other reforms reshaped society, and Vietnam and Watergate shook "
        "confidence in government.",
        ["Containment guided foreign policy (Truman Doctrine, Marshall Plan, Korea, Vietnam).",
         "The civil rights movement won Brown, the Civil Rights Act and the Voting Rights Act.",
         "The Great Society expanded the federal role (Medicare).",
         "The 1970s brought scandal, an energy crisis and economic stagnation."],
        "Selma (1965) → national outrage → the Voting Rights Act → sharp growth in Black voter registration.",
        ("Cold War at home", "Fear of communism fueled McCarthyism, while Sputnik spurred spending on science and "
         "education. Highways and the GI Bill fed suburban growth.",
         ["Defense needs justified domestic programs.", "Television carried both the war and the protests into homes."]),
        ("Limits of power", "The Tet Offensive turned opinion against the war; Watergate and the oil embargo deepened "
         "distrust and economic worry.",
         ["Gulf of Tonkin Resolution: escalation.", "Nixon's resignation, 1974."])),
    "apush_period_9": card(
        "Period 9 · 1980–present",
        "A conservative resurgence challenged the liberal assumptions of the previous half century. The Cold War "
        "ended, the economy globalized and went digital, and after 2001 the nation fought terrorism abroad while "
        "debating security, immigration and the role of government at home.",
        ["Reagan-era conservatism: tax cuts, deregulation, a military buildup.",
         "The Cold War ended with the fall of the Berlin Wall and the breakup of the Soviet Union.",
         "Globalization and technology changed work; trade deals such as NAFTA were contested.",
         "The September 11 attacks led to wars in Afghanistan and Iraq and to new security laws."],
        "The 1981 tax cuts lowered rates, but with higher defense spending the federal deficit grew. A "
        "question may ask for either the aim of the law or its effect.",
        ("Debating government's role", "From welfare reform in 1996 to the Affordable Care Act in 2010, both parties "
         "argued over how much the federal government should do.",
         ["Conservatives distrusted programs begun under the New Deal and Great Society.", "Many of those programs nonetheless endured."]),
        ("A changing world role", "With the Soviet Union gone, the United States acted as the leading power in the "
         "Persian Gulf War and later in the Middle East.",
         ["Gulf War, 1991.", "Invasion of Iraq, 2003."])),
    # ---- Calculus: topic-level skills ------------------------------------------
    "limits_estimating": card(
        "Limits from Tables & One-Sided Limits",
        "A limit is about the values a function approaches, not the value it takes. Read a table or a piecewise rule "
        "from each side of the point separately.",
        ["The two-sided limit exists only when the left- and right-hand limits agree.",
         "The value f(a), or a missing value, does not affect the limit at a.",
         "In a table, look for the number the outputs settle toward from both sides."],
        "If f(x) → 5 from the left of 2 and f(x) → 5 from the right, the limit at 2 is 5, even if f(2) = 9."),
    "continuity": card(
        "Continuity & the Intermediate Value Theorem",
        "f is continuous at a when f(a) is defined, the limit at a exists, and the two are equal. A function continuous "
        "on [a, b] takes every value between f(a) and f(b).",
        ["Removable: the limit exists but differs from (or lacks) the function value.",
         "Jump: the one-sided limits differ. Infinite: a vertical asymptote.",
         "To make a piecewise function continuous, set the two pieces equal at the boundary.",
         "IVT needs continuity on the closed interval."],
        "f(x) = kx + 1 for x < 2 and x² for x ≥ 2 is continuous when 2k + 1 = 4, so k = 3/2."),
    "limits_infinity": card(
        "Infinite Limits & Limits at Infinity",
        "A limit at infinity describes end behavior and gives horizontal asymptotes; an infinite limit at a finite point "
        "describes a vertical asymptote.",
        ["Rational functions: compare degrees; equal degrees give the ratio of leading coefficients.",
         "Near a zero of the denominator only, check the sign on each side to decide between ∞ and −∞.",
         "A factor common to top and bottom gives a hole, not an asymptote.",
         "Growth rates: logarithms < powers < exponentials."],
        "(3eˣ + 1)/(eˣ − 2) → 3 as x → ∞ (divide by eˣ) and → −1/2 as x → −∞ (eˣ → 0)."),
    "derivative_definition": card(
        "Defining the Derivative",
        "The derivative f′(a) is the limit of the average rate of change over shrinking intervals: the slope of the "
        "tangent line at x = a.",
        ["f′(a) = lim [f(a + h) − f(a)]/h as h → 0.",
         "Tangent line: y − f(a) = f′(a)(x − a).",
         "From a table, estimate f′(a) with the slope between the nearest points on either side.",
         "Differentiable implies continuous; corners, cusps and jumps have no derivative."],
        "lim [(3 + h)² − 9]/h as h → 0 is the derivative of x² at 3, which is 6."),
    "implicit_inverse": card(
        "Implicit, Inverse & Higher-Order Derivatives",
        "When y is not isolated, differentiate both sides with respect to x and treat y as a function of x: every y term "
        "picks up a factor dy/dx.",
        ["d/dx (y²) = 2y·dy/dx.",
         "Inverse functions: (f⁻¹)′(b) = 1/f′(a), where f(a) = b.",
         "d/dx arcsin u = u′/√(1 − u²); d/dx arctan u = u′/(1 + u²).",
         "The second derivative is the derivative of the first."],
        "x² + y² = 25: 2x + 2y·y′ = 0, so y′ = −x/y. At (3, 4) the slope is −3/4."),
    "related_rates": card(
        "Related Rates",
        "When two quantities are linked by an equation and both change with time, differentiating the equation with "
        "respect to t links their rates.",
        ["Write the relation first, then differentiate with respect to t.",
         "Every changing quantity gets a d/dt factor (chain rule).",
         "Substitute the instantaneous values only after differentiating.",
         "Check the sign: a shrinking quantity has a negative rate."],
        "A = πr² with dr/dt = 2: dA/dt = 2πr·dr/dt, so at r = 5 the area grows at 20π."),
    "linearization_lhopital": card(
        "Linearization & L'Hôpital's Rule",
        "Near x = a, a differentiable function is close to its tangent line, L(x) = f(a) + f′(a)(x − a). For limits of "
        "the form 0/0 or ∞/∞, the limit of f/g equals the limit of f′/g′ when the latter exists.",
        ["A tangent-line estimate is an overestimate where the graph is concave down, an underestimate where concave up.",
         "Check that the form is indeterminate before using L'Hôpital's rule.",
         "Differentiate the numerator and the denominator separately; do not use the quotient rule.",
         "Repeat the rule if the result is still indeterminate."],
        "lim (1 − cos x)/x² as x → 0: 0/0 → sin x/(2x) → cos x/2 → 1/2."),
    "mvt_extrema": card(
        "Mean Value Theorem & Extreme Values",
        "If f is continuous on [a, b] and differentiable on (a, b), some c in between has f′(c) equal to the average "
        "rate of change. A continuous function on a closed interval attains an absolute maximum and minimum.",
        ["Critical points: where f′ is 0 or undefined.",
         "Absolute extrema on [a, b]: compare f at the critical points and at both endpoints.",
         "A local extremum needs f′ to change sign; an even-power factor of f′ does not change sign.",
         "The MVT fails if f has a corner or a break in the interval."],
        "f(x) = x² on [0, 4]: average rate = 4, and f′(c) = 2c = 4 at c = 2."),
    "riemann_accumulation": card(
        "Riemann Sums & Accumulation",
        "A definite integral is the limit of sums of (height × width). It measures net accumulation: area above the "
        "axis counts as positive, below as negative.",
        ["Left, right, midpoint and trapezoidal sums differ in which heights they use.",
         "∫ from a to b plus ∫ from b to c equals ∫ from a to c; swapping the limits changes the sign.",
         "If g(x) = ∫ from a to x of f(t) dt, then g′(x) = f(x).",
         "With an upper limit u(x): g′(x) = f(u(x))·u′(x)."],
        "g(x) = ∫ from 1 to x² of (t + 1) dt has g′(x) = (x² + 1)(2x), so g′(2) = 20."),
    "substitution": card(
        "Substitution & Standard Antiderivatives",
        "Substitution reverses the chain rule: choose u to be an inside function whose derivative also appears, and "
        "rewrite the whole integral in terms of u.",
        ["In a definite integral, change the limits to values of u.",
         "∫ e^(ax) dx = e^(ax)/a + C; ∫ cos(ax) dx = sin(ax)/a + C; ∫ sin(ax) dx = −cos(ax)/a + C.",
         "∫ dx/x = ln|x| + C; ∫ dx/(1 + x²) = arctan x + C; ∫ dx/√(1 − x²) = arcsin x + C.",
         "Check by differentiating your answer."],
        "∫ from 0 to 2 of 2x(x² + 1)³ dx: u = x² + 1 runs from 1 to 5, giving (5⁴ − 1)/4 = 156."),
    "slope_fields_modeling": card(
        "Modeling & Slope Fields",
        "A differential equation states how a quantity changes. 'The rate of change of y is proportional to y' becomes "
        "dy/dt = ky. A slope field draws the slope dy/dx at each point.",
        ["Translate 'rate of change' as a derivative and 'proportional to' as k times.",
         "To read a slope field, substitute the point's coordinates into the equation.",
         "Segments are horizontal where dy/dx = 0.",
         "To verify a solution, substitute it and its derivative into the equation."],
        "For dy/dx = x − y, the slope at (3, 1) is 2, and segments are horizontal along the line y = x."),
    "average_value_motion": card(
        "Average Value, Motion & Accumulation",
        "The average value of f on [a, b] is the integral divided by the length of the interval. Integrating a rate "
        "gives the net change in the quantity.",
        ["f_avg = (1/(b − a)) ∫ from a to b of f(x) dx.",
         "Displacement = ∫ v dt; total distance = ∫ |v| dt.",
         "Final amount = initial amount + ∫ of the rate.",
         "Split the interval where the velocity changes sign to find total distance."],
        "v(t) = 6 − 2t on [0, 5]: displacement = 30 − 25 = 5, but distance = 9 + 4 = 13."),
    "euler_logistic_arc": card(
        "Euler's Method, Logistic Growth & Arc Length",
        "Euler's method follows tangent lines in small steps: y_new = y_old + (dy/dx)·Δx. A logistic model, "
        "dP/dt = kP(1 − P/L), levels off at the carrying capacity L.",
        ["Recompute the slope at each new point in Euler's method.",
         "Logistic growth is fastest when P = L/2.",
         "As t → ∞, a logistic solution with P > 0 approaches L.",
         "Arc length: ∫ √(1 + (y′)²) dx, or ∫ √((dx/dt)² + (dy/dt)²) dt for a parametric curve."],
        "dy/dx = x + y, y(0) = 1, step 0.5: y(0.5) ≈ 1 + (1)(0.5) = 1.5; y(1) ≈ 1.5 + (2)(0.5) = 2.5."),
    "polar_calculus": card(
        "Polar Curves",
        "A polar curve gives the distance r from the origin as a function of the angle θ. Areas are swept out in thin "
        "sectors rather than strips.",
        ["x = r cos θ, y = r sin θ, r² = x² + y².",
         "Area = ½ ∫ r² dθ over the angles that trace the region once.",
         "Area between two polar curves: ½ ∫ (R² − r²) dθ.",
         "Find the limits by solving r = 0 or setting the two curves equal."],
        "The circle r = 4 from θ = 0 to π/2 encloses ½ ∫ 16 dθ = 4π, a quarter of the disk."),
    "series_convergence": card(
        "Convergence Tests",
        "A series converges when its partial sums approach a finite limit. If the terms do not approach 0 the series "
        "diverges, but terms approaching 0 is not enough to guarantee convergence.",
        ["Geometric: converges when |r| < 1, with sum a/(1 − r).",
         "p-series Σ 1/nᵖ: converges exactly when p > 1.",
         "Alternating series with terms decreasing to 0 converge.",
         "Absolute convergence: Σ |aₙ| converges. Conditional: Σ aₙ converges but Σ |aₙ| does not."],
        "Σ (−1)ⁿ/n converges (alternating series test) but only conditionally, since Σ 1/n diverges."),
    # ---- Precalculus: topic-level skills -----------------------------------------
    "function_models": card(
        "Transformations & Function Models",
        "A model is chosen by how the outputs change. Equal steps in x give constant differences for a linear function, "
        "constant second differences for a quadratic, and constant ratios for an exponential.",
        ["f(x − h) + k shifts the graph right h and up k; a·f(x) stretches it vertically.",
         "Leading term decides end behavior: even degree, both ends the same way; odd degree, opposite ways.",
         "A zero of even multiplicity touches the axis; odd multiplicity crosses.",
         "Non-real zeros of real polynomials come in conjugate pairs."],
        "Outputs 3, 6, 12, 24 at x = 0, 1, 2, 3 have a constant ratio of 2: exponential, f(x) = 3·2ˣ."),
    "rational_zeros": card(
        "Rational Functions: Zeros, Holes & Inequalities",
        "Factor the numerator and denominator. Zeros of the numerator alone are x-intercepts, zeros of the denominator "
        "alone are vertical asymptotes, and a factor common to both gives a hole.",
        ["Cancel common factors first, but remember the excluded value.",
         "To solve an inequality, mark the zeros and asymptotes on a number line and test each interval.",
         "The sign can change only at a zero or an asymptote.",
         "Near a vertical asymptote the outputs grow without bound, to ∞ or −∞."],
        "f(x) = (x − 1)(x + 2)/((x − 1)(x − 3)): hole at x = 1, zero at x = −2, asymptote at x = 3."),
    "exp_log_models": card(
        "Exponential & Logarithmic Equations and Models",
        "Exponential and logarithmic functions undo each other: bˣ = y means x = log_b y. Use that to move between the "
        "two forms when solving.",
        ["Same base on both sides: set the exponents equal.",
         "log_b(M) + log_b(N) = log_b(MN); check that every log has a positive input.",
         "In a·bᵗ, b = 1 + r gives growth at rate r; b = 1 − r gives decay.",
         "Exponential data are linear on a semi-log plot, since log y = log a + t·log b."],
        "log₂ x + log₂(x − 2) = 3: x(x − 2) = 8, so x = 4 (x = −2 is rejected)."),
    "sinusoidal_functions": card(
        "Sinusoidal & Tangent Functions",
        "y = a·sin(b(x − h)) + k has amplitude |a|, period 2π/b, phase shift h and midline y = k. The same reading "
        "applies to cosine.",
        ["Amplitude = (max − min)/2; midline = (max + min)/2.",
         "For a model, period = the time for one full cycle, so b = 2π/period.",
         "tan(bx) has period π/b and vertical asymptotes where bx = π/2 + nπ.",
         "tan θ = sin θ / cos θ."],
        "A tide between 2 m and 8 m every 12 hours: amplitude 3, midline y = 5, b = 2π/12 = π/6."),
    "inverse_trig_equations": card(
        "Inverse Trig Functions & Trig Equations",
        "Inverse trig functions return one angle from a restricted range: arcsin gives angles in [−π/2, π/2], arctan in (−π/2, π/2), "
        "arccos in [0, π]. A trig equation usually has more solutions than that.",
        ["On [0, 2π), sin x = c and cos x = c each have two solutions when −1 < c < 1.",
         "They have one solution when c = ±1 and none when |c| > 1.",
         "sin(kx) = c has k times as many solutions on [0, 2π).",
         "Factor first, then solve each factor separately."],
        "2 sin x − 1 = 0 on [0, 2π): sin x = 1/2 at x = π/6 and x = 5π/6."),
    # ---- Physics 1: topic-level skills ---------------------------------------------
    "motion_2d": card(
        "Vectors & Projectile Motion",
        "A vector has a size and a direction. Split it into perpendicular components, work with each direction "
        "separately, and recombine with the Pythagorean theorem.",
        ["vₓ = v cos θ and v_y = v sin θ for an angle measured from the horizontal.",
         "Perpendicular vectors combine as √(a² + b²).",
         "A projectile's horizontal velocity is constant; its vertical motion is free fall.",
         "Speed partway through a flight: find vₓ and v_y at that moment, then √(vₓ² + v_y²)."],
        "A ball leaves a 5 m high roof horizontally at 6 m/s. Falling 5 m takes 1 s, so it lands 6 m away. Then v_y = 10 m/s."),
    "friction_inclines": card(
        "Friction, Inclines & Springs",
        "Friction opposes sliding and depends on the normal force. On an incline, resolve the weight into a part along "
        "the slope, mg sin θ, and a part into it, mg cos θ. A spring pulls back with a force proportional to its stretch.",
        ["Kinetic friction: f = μₖN. Static friction: up to μₛN, only as large as needed.",
         "Frictionless incline: a = g sin θ, whatever the mass.",
         "With friction on an incline: a = g(sin θ − μ cos θ).",
         "Hooke's law: F = kx; a hanging mass stretches a spring by mg/k."],
        "A 2 kg block on a spring with k = 100 N/m hangs at rest with stretch x = (2)(10)/100 = 0.2 m."),
    "circular_gravity": card(
        "Circular Motion & Gravitation",
        "An object moving in a circle accelerates toward the center at v²/r, so the net force on it must point inward "
        "with size mv²/r. Gravity between two masses follows an inverse-square law.",
        ["Identify the real forces that add up to the inward net force.",
         "Top of a loop at minimum speed: mg = mv²/r, so v = √(gr).",
         "Surface field strength g = GM/R²: doubling the radius quarters it.",
         "Measure distances from the center of the planet, not from its surface."],
        "A 1,000 kg car at 10 m/s over a hilltop of radius 50 m: N = m(g − v²/r) = 1,000(10 − 2) = 8,000 N."),
    "work_power": card(
        "Work, Kinetic Energy & Power",
        "Work is done when a force acts through a distance: W = Fd cos θ. The net work on an object equals its change "
        "in kinetic energy, and power is the rate at which work is done.",
        ["Only the component of force along the motion does work.",
         "K = ½mv²: doubling the speed quadruples the kinetic energy.",
         "Work is the area under a force–position graph.",
         "P = W/t = Fv."],
        "A 20 N force pushes a crate 5 m against 8 N of friction: net work = (12)(5) = 60 J of kinetic energy gained."),
    "impulse_momentum": card(
        "Impulse & Momentum",
        "Momentum is mass times velocity, a vector. A net force acting for a time changes it: impulse = FΔt = Δp.",
        ["Impulse is the area under a force–time graph.",
         "A rebound reverses the sign of the velocity, so the change in momentum is larger than for a stop.",
         "For the same change in momentum, a longer time means a smaller force.",
         "Pick a positive direction before substituting numbers."],
        "A 0.2 kg ball hits a wall at 10 m/s and rebounds at 6 m/s: Δp = 0.2(6 + 10) = 3.2 kg·m/s."),
    "rotational_dynamics": card(
        "Rotational Kinematics & Dynamics",
        "Rotational motion mirrors linear motion: angle for position, angular speed ω for velocity, angular acceleration "
        "α for acceleration, torque for force and rotational inertia I for mass.",
        ["ω = ω₀ + αt; θ = ω₀t + ½αt²; ω² = ω₀² + 2αθ.",
         "v = rω for a point a distance r from the axis.",
         "τ_net = Iα.",
         "I = Σmr²: mass far from the axis counts most (hoop MR², disk ½MR²)."],
        "A 2 N·m torque on a disk with I = 0.5 kg·m² gives α = 4 rad/s²; from rest it reaches 12 rad/s in 3 s."),
    "rotational_energy": card(
        "Rotational Kinetic Energy & Rolling",
        "A spinning object has kinetic energy ½Iω². An object that rolls without slipping has both translational and "
        "rotational kinetic energy, linked by v = Rω.",
        ["K_total = ½Mv² + ½Iω².",
         "Rolling from rest down a height h: Mgh = ½Mv² + ½Iω².",
         "The larger I is for a given mass and radius, the slower the object rolls: sphere, then disk, then hoop.",
         "Work by a torque: W = τθ; power: P = τω."],
        "A hoop (I = MR²) rolling down 2.5 m: Mgh = Mv², so v = √(gh) = 5 m/s."),
    "shm_energy": card(
        "Energy & Motion in Simple Harmonic Motion",
        "In simple harmonic motion energy swaps between kinetic and potential while the total, ½kA², stays constant.",
        ["At equilibrium: speed is greatest, acceleration is zero.",
         "At the turning points: speed is zero, acceleration is greatest.",
         "v_max = Aω and v = ω√(A² − x²), with ω = 2π/T = √(k/m).",
         "Doubling the amplitude quadruples the energy but leaves the period unchanged."],
        "k = 100 N/m, A = 0.2 m, m = 1 kg: E = ½(100)(0.04) = 2 J and v_max = 0.2√100 = 2 m/s."),
    "fluid_flow": card(
        "Fluid Flow: Continuity & Bernoulli",
        "For a steadily flowing incompressible fluid, the same volume passes every cross section each second: A₁v₁ = A₂v₂. "
        "Along a streamline, faster flow at the same height means lower pressure.",
        ["Volume flow rate Q = Av; mass flow rate = ρQ.",
         "Halving a pipe's diameter quarters its area and quadruples the speed.",
         "Bernoulli: P + ½ρv² + ρgh is constant along a streamline.",
         "Water leaves a hole a depth h below the surface at √(2gh)."],
        "Water at 2 m/s in a 6 cm² pipe enters a 3 cm² section: v = (6)(2)/3 = 4 m/s."),
    # ---- Chemistry: topic-level skills ----------------------------------------------
    "atomic_structure_trends": card(
        "Electron Configuration, Ions & Periodic Trends",
        "Electrons fill subshells in order of energy, and the outermost (valence) electrons decide how an atom behaves. "
        "Atoms gain or lose electrons to reach a noble-gas configuration.",
        ["Filling order: 1s, 2s, 2p, 3s, 3p, 4s.",
         "Metals lose their valence electrons (Na⁺, Mg²⁺, Al³⁺); nonmetals gain enough to fill the shell (Cl⁻, O²⁻, N³⁻).",
         "In an ionic formula the total positive and negative charges cancel: Al₂O₃, Ca(NO₃)₂.",
         "Across a period atoms shrink and ionization energy rises; down a group the reverse."],
        "Aluminum (3+) and oxygen (2−): two Al³⁺ (6+) balance three O²⁻ (6−), giving Al₂O₃."),
    "bonding_solids": card(
        "Bonding & the Properties of Solids",
        "The kind of particle in a solid and the force holding the particles together explain its properties.",
        ["Ionic: brittle, high melting, conducts only when molten or dissolved.",
         "Metallic: a sea of delocalized electrons gives conductivity and malleability.",
         "Network covalent (diamond, SiO₂): very hard, very high melting. Molecular: soft, low melting.",
         "Coulomb's law: larger charges and smaller ions mean stronger ionic attraction."],
        "MgO melts far above NaCl: its ions carry 2+ and 2− charges, so the attractions are about four times stronger."),
    "solutions_spectroscopy": card(
        "Solutions, Solubility & Spectroscopy",
        "Molarity is moles of solute per liter of solution. Substances dissolve when the attractions they form with "
        "the solvent are comparable to the ones they give up.",
        ["M = n/V; for dilution, M₁V₁ = M₂V₂.",
         "Like dissolves like: ionic and polar solutes in water, nonpolar solutes in nonpolar solvents.",
         "Each formula unit of CaCl₂ releases two Cl⁻ ions, so [Cl⁻] is twice the salt's molarity.",
         "Beer's law: absorbance is proportional to concentration."],
        "0.50 mol of NaCl in 2.0 L is 0.25 M. Diluting 10 mL of it to 50 mL gives 0.050 M."),
    "reaction_types": card(
        "Precipitation, Net Ionic Equations & Redox",
        "Write soluble strong electrolytes as separate ions, cancel the ions that do not change, and what remains is "
        "the net ionic equation.",
        ["Compounds of Na⁺, K⁺, NH₄⁺ and NO₃⁻ are soluble.",
         "A precipitate forms when two ions make an insoluble compound: Ag⁺ + Cl⁻ → AgCl(s).",
         "Oxidation is loss of electrons (oxidation number rises); reduction is gain.",
         "In a redox reaction, electrons go from the species that is oxidized to the one that is reduced."],
        "Pb(NO₃)₂(aq) + 2KI(aq): the net ionic equation is Pb²⁺ + 2I⁻ → PbI₂(s); K⁺ and NO₃⁻ are spectators."),
    "mechanisms_energy": card(
        "Reaction Mechanisms & Energy Profiles",
        "Most reactions happen in a series of elementary steps. The slowest step sets the overall rate, and its "
        "reactants give the rate law.",
        ["Intermediate: made in one step, used up in a later one.",
         "Catalyst: used in an early step, regenerated later; it lowers the activation energy.",
         "Activation energy = energy of the transition state − energy of the reactants.",
         "ΔH = energy of the products − energy of the reactants; a catalyst does not change it."],
        "Step 1 (slow): A + B → C. Step 2 (fast): C + B → D. Rate = k[A][B]; C is an intermediate; overall A + 2B → D."),
    "calorimetry": card(
        "Heat, Calorimetry & Phase Changes",
        "Heat flows from hotter to cooler objects. Warming a substance takes q = mcΔT; changing its phase takes "
        "q = nΔH with no change in temperature.",
        ["Heat lost by one object equals heat gained by the other in an insulated container.",
         "A temperature rise in the calorimeter means the reaction released heat (ΔH < 0).",
         "During melting or boiling the temperature stays constant.",
         "Keep units consistent: joules and kilojoules, grams and moles."],
        "Melting 2.0 mol of ice takes (2.0)(6.0) = 12 kJ; warming the 36 g of water by 10°C takes (36)(4.2)(10) = 1,512 J, or about 1.5 kJ more."),
    "equilibrium_shifts": card(
        "Le Châtelier's Principle & Solubility",
        "A system at equilibrium shifts to partly undo a disturbance. For slightly soluble salts, the equilibrium "
        "between the solid and its ions is described by Ksp.",
        ["Add a reactant or remove a product: shift toward products.",
         "Smaller volume favors the side with fewer moles of gas; heating favors the endothermic direction.",
         "A common ion lowers solubility; acid raises the solubility of salts whose anions are bases (OH⁻, CO₃²⁻, F⁻).",
         "Only temperature changes K itself."],
        "AgCl in 0.10 M NaCl: s = Ksp/[Cl⁻] = (1.8 × 10⁻¹⁰)/0.10 = 1.8 × 10⁻⁹ M, far less than in pure water."),
    "buffers_titrations": card(
        "Buffers, Titrations & Salt Solutions",
        "A buffer holds a weak acid and its conjugate base in comparable amounts, so it resists changes in pH. A "
        "titration finds an unknown concentration by reacting it completely with a known one.",
        ["pH = pKa + log([base]/[acid]); pH = pKa when the two are equal.",
         "At the equivalence point, moles of acid = moles of base.",
         "Weak acid with strong base: equivalence point above pH 7; halfway there, pH = pKa.",
         "Salts: the conjugate of a weak acid makes a solution basic; the conjugate of a weak base makes it acidic."],
        "NH₄Cl solution is acidic (NH₄⁺ donates a proton); NaF solution is basic (F⁻ accepts one); NaCl is neutral."),
    "electrochemistry": card(
        "Electrochemistry",
        "A galvanic cell turns a favorable redox reaction into electrical work; an electrolytic cell uses electrical "
        "work to drive an unfavorable one. In both, oxidation happens at the anode and reduction at the cathode.",
        ["E°cell = E°(cathode) − E°(anode), using standard reduction potentials.",
         "Electrons flow through the wire from anode to cathode; ions move through the salt bridge.",
         "ΔG° = −nFE°: a positive cell potential means a favorable reaction.",
         "Electrolysis: moles of electrons = current × time ÷ 96,500 C/mol."],
        "Zn | Cu cell: E° = 0.34 − (−0.76) = 1.10 V. Zinc is the anode and is oxidized."),
    # ---- U.S. History: two topics for each of Periods 2-8 ------------------------------
    "apush_p2_founding": card(
        "Founding the Colonies",
        "England's mainland colonies were founded for different reasons and developed in different ways. The "
        "Chesapeake was built on tobacco, New England on families and faith, and all of them were tied to an empire "
        "that expected colonies to enrich the mother country.",
        ["Chesapeake: tobacco, scattered plantations, mostly young male servants, high death rates.",
         "New England: Puritan families, towns, churches and town meetings.",
         "Early self-government: the House of Burgesses (1619) and the Mayflower Compact (1620).",
         "Mercantilism: the Navigation Acts steered colonial trade toward England."],
        "The headright system gave 50 acres to anyone who paid a settler's passage, so Virginia planters gained land "
        "and labor together by importing indentured servants."),
    "apush_p2_society": card(
        "Colonial Society & Conflict",
        "As the colonies grew, they fought Native nations for land, turned to enslaved African labor and developed a "
        "culture that was both more British and more self-governing.",
        ["Wars over land: the Pequot War, King Philip's War; the Pueblo Revolt drove out the Spanish for twelve years.",
         "Bacon's Rebellion (1676) pushed planters from indentured servants toward enslaved Africans.",
         "The Middle Colonies were the most diverse, in religion and in national origin.",
         "The First Great Awakening and the Zenger trial encouraged colonists to question authority."],
        "After the Stono Rebellion (1739), South Carolina passed a harsher slave code: resistance by the enslaved "
        "was met with tighter legal control."),
    "apush_p3_independence": card(
        "The Road to Independence",
        "Britain's victory in the French and Indian War left it with debts and a larger empire to govern. Its "
        "attempts to tax and control the colonies turned loyal subjects into revolutionaries.",
        ["1763 ended 'salutary neglect': the Proclamation Line, then new taxes.",
         "Colonists objected to taxation without representation and organized boycotts.",
         "Common Sense and the Declaration of Independence made the case for a republic based on natural rights.",
         "Saratoga (1777) brought the French alliance; the Treaty of Paris (1783) recognized independence."],
        "The Stamp Act (1765) taxed printed materials. Colonists answered with the Stamp Act Congress, boycotts and "
        "crowd action, and Parliament repealed the tax the next year."),
    "apush_p3_republic": card(
        "Building the Republic",
        "The first national government, under the Articles of Confederation, was deliberately weak. Its failures led "
        "to the Constitution, and the 1790s were spent arguing over how the new government should use its power.",
        ["Articles of Confederation: no power to tax or regulate trade; the Northwest Ordinance was its main success.",
         "Shays' Rebellion convinced many leaders that a stronger government was needed.",
         "The Constitution: separation of powers, federalism and compromises over representation and slavery.",
         "Hamilton and the Federalists against Jefferson and the Democratic-Republicans: the first party system."],
        "Anti-Federalists feared a distant, powerful government. The promise of a Bill of Rights (ratified 1791) "
        "answered their strongest objection."),
    "apush_p4_early_republic": card(
        "The Early Republic",
        "From 1800 to the 1820s the United States doubled in size, fought Britain a second time and saw the Supreme "
        "Court strengthen the national government.",
        ["The election of 1800: a peaceful transfer of power between parties.",
         "The Louisiana Purchase (1803) doubled the nation's territory.",
         "The Marshall Court: Marbury v. Madison (judicial review), McCulloch v. Maryland (federal supremacy).",
         "After the War of 1812: nationalism, the end of the Federalists, and the Monroe Doctrine."],
        "The Missouri Compromise (1820) admitted Missouri as a slave state and Maine as a free state and barred "
        "slavery north of 36°30′ in the rest of the Louisiana territory."),
    "apush_p4_jacksonian": card(
        "Jacksonian America & Reform",
        "A revolution in transportation and manufacturing created a national market. Politics opened to nearly all "
        "white men, Native nations were forced west, and religious revival inspired movements to reform society.",
        ["The Market Revolution: canals, railroads and factories such as the Lowell mills.",
         "Jackson: the Bank War, the Nullification Crisis and Indian removal (the Trail of Tears).",
         "The Second Great Awakening fed temperance, abolition and women's rights.",
         "Abolitionism grew more radical (The Liberator); Nat Turner's Rebellion brought harsher slave codes."],
        "At Seneca Falls (1848) reformers issued a Declaration of Sentiments modeled on the Declaration of "
        "Independence, demanding rights for women, including the vote."),
    "apush_p5_sectional_crisis": card(
        "Expansion & Sectional Crisis",
        "Manifest Destiny carried the United States to the Pacific. Every new territory raised the question of "
        "whether slavery could spread, and the answers of the 1850s drove the sections apart.",
        ["The annexation of Texas and the Mexican-American War added vast western lands.",
         "The Compromise of 1850: California free, a stronger Fugitive Slave Act.",
         "The Kansas-Nebraska Act (1854) brought popular sovereignty, 'Bleeding Kansas' and the Republican Party.",
         "Dred Scott (1857) and John Brown's raid (1859) hardened both sides; Lincoln's election led to secession."],
        "The Kansas-Nebraska Act repealed the Missouri Compromise line. Outraged northerners formed the Republican "
        "Party to stop the expansion of slavery."),
    "apush_p5_civil_war": card(
        "Civil War & Reconstruction",
        "The war preserved the Union and destroyed slavery. Reconstruction then tried to define freedom and "
        "citizenship for four million formerly enslaved people, with results that were real but incomplete.",
        ["The Union's advantages: population, industry, railroads. The Emancipation Proclamation made abolition a war aim.",
         "Gettysburg and Vicksburg (1863) turned the war.",
         "The Thirteenth, Fourteenth and Fifteenth Amendments: abolition, citizenship and equal protection, voting.",
         "Reconstruction ended with the Compromise of 1877; sharecropping and white 'Redeemer' governments followed."],
        "The Fourteenth Amendment (1868) made everyone born in the United States a citizen and promised equal "
        "protection of the laws, the basis of later civil rights rulings."),
    "apush_p6_industry_labor": card(
        "Industry, Labor & the West",
        "After the Civil War, railroads, steel and oil made the United States the world's leading industrial "
        "power. Workers organized against long hours and low pay, and the last western lands were taken from "
        "Native nations.",
        ["Big business: trusts and monopolies (Standard Oil), defended by Social Darwinism and the Gospel of Wealth.",
         "Labor: the Great Railroad Strike, Homestead and Pullman; the American Federation of Labor organized skilled workers.",
         "The West: the transcontinental railroad, the Dawes Act and the massacre at Wounded Knee.",
         "Government usually sided with employers, sending troops to break strikes."],
        "During the Pullman Strike (1894), federal troops and a court injunction broke a nationwide railroad "
        "boycott: federal power was used on the side of management."),
    "apush_p6_politics_reform": card(
        "Politics, Immigration & Reform",
        "Gilded Age cities filled with new immigrants, political machines ran city governments, and farmers and "
        "reformers demanded that government regulate the new economy.",
        ["'New' immigration from southern and eastern Europe; nativism and the Chinese Exclusion Act (1882).",
         "Machines traded services for votes; the Pendleton Act began the civil service.",
         "First federal regulation: the Interstate Commerce Act (1887) and the Sherman Antitrust Act (1890).",
         "The Populists (Omaha Platform) sought free silver and regulation; Plessy v. Ferguson upheld segregation."],
        "In the election of 1896 William Jennings Bryan ran on free silver with Populist support and lost to "
        "William McKinley, ending the Populists as a national force."),
    "apush_p7_progressive_era": card(
        "Progressivism, Empire & the 1920s",
        "Progressive reformers used government to tackle the problems of industrial life. In the same years the "
        "United States acquired an overseas empire, fought in World War I and then entered a decade of prosperity "
        "and cultural conflict.",
        ["Progressive reforms: regulation of business and food, direct election of senators, women's suffrage.",
         "Empire: the Spanish-American War (1898) brought the Philippines, Puerto Rico and Guam.",
         "World War I: entry in 1917; the Senate rejected the Treaty of Versailles and the League of Nations.",
         "The 1920s: mass consumption, the Great Migration and Harlem Renaissance, immigration quotas and nativism."],
        "Upton Sinclair's novel The Jungle exposed the meatpacking industry; within months Congress passed the Meat "
        "Inspection Act and the Pure Food and Drug Act (1906)."),
    "apush_p7_depression_war": card(
        "Depression, New Deal & World War II",
        "The Great Depression overturned faith in an unregulated economy. The New Deal made the federal government "
        "responsible for economic security, and World War II ended the Depression and made the United States a "
        "global power.",
        ["The crash of 1929, bank failures and unemployment near 25 percent.",
         "The New Deal: relief, recovery and reform, including Social Security and the Wagner Act.",
         "From neutrality to Lend-Lease to war after Pearl Harbor (1941).",
         "The home front: war production, women and minorities in industry, Japanese American internment."],
        "The Social Security Act (1935) created old-age pensions and unemployment insurance, a lasting expansion "
        "of the federal government's role."),
    "apush_p8_cold_war": card(
        "Cold War America",
        "After 1945 the United States set out to contain the Soviet Union. Containment shaped alliances, wars and "
        "budgets abroad, while prosperity and suburbs reshaped life at home.",
        ["Containment: the Truman Doctrine, the Marshall Plan and NATO.",
         "Hot wars in Korea and Vietnam; the Cuban Missile Crisis brought the superpowers closest to nuclear war.",
         "At home: the Second Red Scare, the baby boom, suburbs and interstate highways.",
         "Vietnam and Watergate eroded trust in government; the 1970s brought stagflation and an oil crisis."],
        "After the Tet Offensive (1968) many Americans concluded the Vietnam War could not be won, and public "
        "support fell sharply."),
    "apush_p8_rights_reform": card(
        "Civil Rights & Liberal Reform",
        "African Americans used the courts, nonviolent protest and the ballot to dismantle legal segregation. "
        "Their movement inspired others, and liberal reform reached its peak in the Great Society.",
        ["Brown v. Board of Education (1954) declared school segregation unconstitutional.",
         "Montgomery, Little Rock, the sit-ins and the March on Washington built pressure for federal action.",
         "The Civil Rights Act (1964) and the Voting Rights Act (1965).",
         "The Great Society: Medicare, aid to education, immigration reform; later, environmental and women's movements."],
        "The Voting Rights Act (1965) suspended literacy tests and sent federal examiners to the South; Black voter "
        "registration there rose dramatically."),
}

for _old, (_new, _title, _keep) in {
    "rational_functions": ("rational_asymptotes", "Rational Functions: Asymptotes & End Behavior", False),
    "trig_equations_identities": ("trig_identities", "Trigonometric Identities", False),
    "trig_functions": ("unit_circle_trig", "The Unit Circle & Radians", True),   # the ACT keeps the original
}.items():
    _card = TEACHING_AP[_old] if _keep else TEACHING_AP.pop(_old)
    _card = {**_card, "screens": [dict(s) for s in _card["screens"]]}
    _card["title"] = _card["screens"][0]["title"] = _title
    TEACHING_AP[_new] = _card

# Cards written for the original one-skill-per-unit layout now teach the topic
# they fit best.
for _old, (_new, _title) in {
    "limits_continuity": ("limits_algebraic", "Evaluating Limits Algebraically"),
    "derivative_basics": ("derivative_rules", "Derivative Rules"),
    "derivative_composite": ("chain_rule", "The Chain Rule"),
    "derivative_context": ("motion_rates", "Motion & Rates of Change"),
    "derivative_analysis": ("curve_analysis", "Concavity, Curve Sketching & Optimization"),
    "integration": ("fundamental_theorem", "The Fundamental Theorem of Calculus"),
    "differential_equations": ("separable_equations", "Separable Equations & Exponential Models"),
    "integration_applications": ("integral_area_volume", "Area & Volume by Integration"),
    "advanced_integration": ("integration_techniques", "Parts, Partial Fractions & Improper Integrals"),
    "parametric_polar_vector": ("parametric_vector", "Parametric & Vector-Valued Functions"),
    "infinite_series": ("power_series", "Taylor & Power Series"),
    "kinematics": ("motion_1d", "Motion in One Dimension"),
    "forces_dynamics": ("newtons_laws", "Newton's Laws & Systems"),
    "work_energy_power": ("energy_conservation", "Potential Energy & Conservation"),
    "linear_momentum": ("collisions", "Collisions & Center of Mass"),
    "torque_rotation": ("torque_equilibrium", "Torque & Equilibrium"),
    "rotational_energy_momentum": ("angular_momentum_orbits", "Angular Momentum & Orbits"),
    "oscillations": ("shm_period", "Periods of Springs & Pendulums"),
    "fluids": ("pressure_buoyancy", "Pressure & Buoyancy"),
    "atomic_structure": ("moles_formulas", "Moles, Isotopes & Formulas"),
    "bonding_structure": ("lewis_vsepr", "Lewis Structures, Resonance & VSEPR"),
    "gases_solutions": ("gases", "Gases & Kinetic Molecular Theory"),
    "chemical_reactions": ("stoichiometry", "Stoichiometry, Balancing & Yield"),
    "kinetics": ("rate_laws", "Rate Laws & Half-Life"),
    "thermochemistry": ("enthalpy", "Enthalpy of Reaction"),
    "chemical_equilibrium": ("equilibrium_constants", "Equilibrium Constants & Q"),
    "acids_bases": ("ph_weak_acids", "pH, Strong & Weak Acids"),
    "thermodynamics_electrochemistry": ("entropy_free_energy", "Entropy & Free Energy"),
}.items():
    _card = TEACHING_AP.pop(_old)
    _card["title"] = _card["screens"][0]["title"] = _title
    TEACHING_AP[_new] = _card

# Periods 2-8 of U.S. History are taught as two topics each; their cards are above.
for _n in range(2, 9):
    TEACHING_AP.pop(f"apush_period_{_n}", None)


# ---- keep each topic's mini-lesson on its own topic ----------------------------------
# The cards above that began as whole-unit summaries carried screens and key
# points for what are now neighboring topics. Move each such screen to the
# topic it teaches, and drop (or replace) the key points that left with it.
_MOVE = [
    # Chemistry
    ("moles_formulas", "Periodic trends and Coulomb's law", "atomic_structure_trends"),
    ("moles_formulas", "Photoelectron spectra", "atomic_structure_trends"),
    ("lewis_vsepr", "Coulomb's law in solids", "bonding_solids"),
    ("gases", "Light and matter", "solutions_spectroscopy"),
    ("stoichiometry", "Three kinds of reaction", "reaction_types"),
    ("stoichiometry", "Oxidation numbers", "reaction_types"),
    ("rate_laws", "Collisions and energy", "mechanisms_energy"),
    ("rate_laws", "Mechanisms", "mechanisms_energy"),
    ("enthalpy", "Phase changes", "calorimetry"),
    ("equilibrium_constants", "Le Châtelier's principle", "equilibrium_shifts"),
    ("equilibrium_constants", "Solubility equilibria", "equilibrium_shifts"),
    ("ph_weak_acids", "Buffers", "buffers_titrations"),
    ("ph_weak_acids", "Titrations", "buffers_titrations"),
    ("entropy_free_energy", "Galvanic cells", "electrochemistry"),
    ("entropy_free_energy", "Electrolysis", "electrochemistry"),
    # Physics 1
    ("motion_1d", "Projectiles", "motion_2d"),
    ("newtons_laws", "Circular motion and gravity", "circular_gravity"),
    ("energy_conservation", "Scaling", "work_power"),
    ("collisions", "Direction matters", "impulse_momentum"),
    ("torque_equilibrium", "Rotational inertia", "rotational_dynamics"),
    ("angular_momentum_orbits", "Rolling down a ramp", "rotational_energy"),
    ("shm_period", "Where things are largest", "shm_energy"),
    ("pressure_buoyancy", "Moving fluids", "fluid_flow"),
    # Calculus
    ("limits_algebraic", "Three ways a limit can fail", "continuity"),
    ("limits_algebraic", "The Intermediate Value Theorem", "continuity"),
    ("derivative_rules", "Average vs instantaneous", "derivative_definition"),
    ("derivative_rules", "Recognizing a derivative in disguise", "derivative_definition"),
    ("chain_rule", "Implicit differentiation", "implicit_inverse"),
    ("motion_rates", "Related rates, step by step", "related_rates"),
    ("motion_rates", "Over- or underestimate?", "linearization_lhopital"),
    ("fundamental_theorem", "Riemann sums from a table", "riemann_accumulation"),
    ("fundamental_theorem", "Substitution", "substitution"),
    ("separable_equations", "Reading a slope field", "slope_fields_modeling"),
    ("integral_area_volume", "Displacement vs distance", "average_value_motion"),
    ("integral_area_volume", "Net change from a rate", "average_value_motion"),
    ("integration_techniques", "Euler's method", "euler_logistic_arc"),
    ("parametric_vector", "Polar curves", "polar_calculus"),
    # Precalculus
    ("rational_asymptotes", "End behavior of polynomials", "function_models"),
    ("rational_asymptotes", "Inequalities", "rational_zeros"),
    ("trig_identities", "Solving equations", "inverse_trig_equations"),
    ("unit_circle_trig", "Modeling", "sinusoidal_functions"),
]

# key points to drop, by how they start
_DROP = {
    "moles_formulas": ["Electrons fill"],
    "gases": ["M = n/V"],
    "stoichiometry": ["Net ionic equations", "Oxidation is loss"],
    "newtons_laws": ["Kinetic friction", "On an incline"],
    "energy_conservation": ["Power is the rate"],
    "collisions": ["Impulse = area", "A longer stopping time"],
    "angular_momentum_orbits": ["Rolling without slipping"],
    "shm_period": ["Total energy"],
    "pressure_buoyancy": ["Continuity:"],
    "limits_algebraic": ["At infinity"],
    "derivative_rules": ["Tangent line at"],
    "curve_analysis": ["Absolute extrema", "MVT:"],
    "fundamental_theorem": ["Riemann sums approximate", "u-substitution"],
    "separable_equations": ["A slope field shows"],
    "integral_area_volume": ["Average value of f", "Displacement ="],
    "integration_techniques": ["Euler's method", "Logistic"],
    "parametric_vector": ["Polar area"],
    "power_series": ["Geometric:", "p-series", "Alternating series"],
    "rational_asymptotes": ["Zeros:", "Even multiplicity"],
    "trig_identities": ["arcsin and arctan"],
}

# key points to replace outright, where too few of the originals were on topic
_POINTS = {
    "torque_equilibrium": [
        "Only the part of the force at a right angle to r turns the object.",
        "Lever arm: the distance from the pivot to the line of the force, r sin θ. Torque is force × lever arm.",
        "A force applied at the pivot, or directed through it, exerts no torque.",
        "Equilibrium: the net force and the net torque are both zero.",
        "Choose the pivot at an unknown force to remove it from the torque equation."],
    "chain_rule": [
        "Differentiate the outside function, leave the inside alone, then multiply by the inside's derivative.",
        "(sin(3x))′ = 3cos(3x); (e^(x²))′ = 2x·e^(x²); (ln g(x))′ = g′(x)/g(x).",
        "Several layers: work from the outside in, multiplying as you go."],
    "motion_rates": [
        "Position x(t): velocity v = x′(t), acceleration a = v′(t).",
        "Speed is |v|. The object speeds up when v and a have the same sign.",
        "The object changes direction where v changes sign.",
        "A derivative's units are the units of the output per unit of the input."],
    "unit_circle_trig": [        # no laws of sines and cosines: they are in Unit 4, which the exam does not assess
        "π radians = 180°; arc length s = rθ (θ in radians).",
        "On a circle of radius r the point at angle θ is (r cos θ, r sin θ).",
        "From a point (x, y) on it: sin θ = y/r, cos θ = x/r, tan θ = y/x.",
        "Adding or subtracting 2π gives the same point, so sine and cosine do not change."],
}

# opening text (and, where given, the worked example) rewritten for the narrower topic
_TEXT = {
    "moles_formulas": (
        "The mole links what you can weigh to the number of particles: one mole is 6.02 × 10²³ particles and has a "
        "mass in grams equal to the formula mass. A mass spectrum gives an element's isotopes, and mass "
        "percentages lead to empirical formulas.", None),
    "gases": (
        "An ideal gas obeys PV = nRT: its particles have negligible volume and no attractions. In a mixture, each "
        "gas contributes its own partial pressure.",
        "2.0 mol of gas at 300 K in a 10 L container: P = nRT/V = (2.0)(0.0821)(300)/10 = 4.9 atm."),
    "enthalpy": (
        "At constant pressure the heat of a reaction is its enthalpy change, ΔH. It can be found without a "
        "calorimeter: by adding steps (Hess's law), from enthalpies of formation, or from bond enthalpies.",
        "CH₄ + 2O₂ → CO₂ + 2H₂O(l): ΔH° = [(−394) + 2(−286)] − [(−75) + 0] = −891 kJ."),
    "torque_equilibrium": (
        "Torque is the turning effect of a force: τ = rF sin θ. Here r runs from the pivot to the point where the force "
        "acts, and θ is the angle between r and the force. An object stays balanced when the torques on it cancel.", None),
    "limits_algebraic": (
        "A limit describes the value a function approaches near a point, whether or not the function is defined "
        "there. When substitution gives 0/0, rewrite the expression (factor, rationalize or use a known "
        "trigonometric limit) and try again.", None),
    "derivative_rules": (
        "Differentiation rules turn the limit definition into quick algebra: the power rule, the rules for sums, "
        "products and quotients, and the derivatives of sin x, cos x, eˣ and ln x.",
        "f(x) = 3x² − 5x: f′(x) = 6x − 5. For g(x) = x²·sin x, the product rule gives g′(x) = 2x·sin x + x²·cos x."),
    "chain_rule": (
        "The chain rule differentiates a function of a function: (f(g(x)))′ = f′(g(x))·g′(x). It is needed "
        "whenever the input of a function is itself a function of x.", None),
    "motion_rates": (
        "A derivative is a rate of change with units. For motion along a line, the derivative of position is "
        "velocity and the derivative of velocity is acceleration; in other settings it is the rate at which one "
        "quantity changes with respect to another.",
        "x(t) = t³ − 6t²: v(t) = 3t² − 12t and a(t) = 6t − 12. At t = 1, v = −9 and a = −6 have the same sign, so "
        "the particle is speeding up."),
    "curve_analysis": (
        "The signs of f′ and f″ reveal where a function rises, falls, peaks and bends. The same analysis finds "
        "the best value in an optimization problem.", None),
    "integral_area_volume": (
        "The area between two curves is the integral of top minus bottom. A solid's volume is the integral of its "
        "cross-sectional area: disks, washers, or a shape the problem describes.", None),
    "integration_techniques": (
        "BC adds three tools for harder integrals: integration by parts, partial fractions, and improper "
        "integrals, where a limit handles an infinite interval or an unbounded integrand.", None),
    "parametric_vector": (
        "A curve can be described by a parameter t, with x and y each a function of t, or as the path of a "
        "vector-valued position function whose derivative is the velocity.", None),
    "power_series": (
        "A power series is a polynomial that never ends. A Taylor series builds one from a function's derivatives "
        "at a point, and it converges on an interval around that point.",
        "The degree-2 Taylor polynomial for eˣ at x = 0 is 1 + x + x²/2, so e^0.1 ≈ 1 + 0.1 + 0.005 = 1.105."),
    "rational_asymptotes": (
        "A rational function is a ratio of polynomials. Its holes and asymptotes come from its factored numerator "
        "and denominator, and its end behavior from comparing their degrees.", None),
    "trig_identities": (
        "Identities are equations that hold for every angle. They rewrite a trigonometric expression in a more "
        "useful form, or find one trigonometric value from another.",
        "If sin θ = 3/5 with θ in Quadrant II, then cos²θ = 1 − 9/25 = 16/25, so cos θ = −4/5 and "
        "sin 2θ = 2(3/5)(−4/5) = −24/25."),
    "unit_circle_trig": (
        "On the unit circle, cos θ and sin θ are the x- and y-coordinates of the point at angle θ. Radians measure "
        "an angle by arc length.",
        "The angle 5π/6 has reference angle π/6 in Quadrant II, so sin(5π/6) = 1/2 and cos(5π/6) = −√3/2."),
}


def _retopic():
    import copy
    for name in {n for move in _MOVE for n in (move[0], move[2])} | set(_DROP) | set(_POINTS) | set(_TEXT):
        TEACHING_AP[name] = copy.deepcopy(TEACHING_AP[name])     # trig_functions is shared with the ACT
    for src, title, dst in _MOVE:
        screens = TEACHING_AP[src]["screens"]
        at = next(i for i, s in enumerate(screens) if s["title"] == title)
        TEACHING_AP[dst]["screens"].append(screens.pop(at))
    for name, starts in _DROP.items():
        card_ = TEACHING_AP[name]
        keep = [p for p in card_["key_points"] if not p.startswith(tuple(starts))]
        assert len(keep) == len(card_["key_points"]) - len(starts), name
        card_["key_points"] = keep
    for name, points in _POINTS.items():
        TEACHING_AP[name]["key_points"] = list(points)
    for name, (body, example) in _TEXT.items():
        card_ = TEACHING_AP[name]
        card_["body"] = card_["screens"][0]["body"] = body
        if example:
            assert "worked_example" in card_["screens"][0], name
            card_["worked_example"] = card_["screens"][0]["worked_example"] = example
    for name in set(_DROP) | set(_POINTS) | {move[0] for move in _MOVE}:
        card_ = TEACHING_AP[name]
        points = card_["key_points"]
        assert len(points) >= 2, name
        first = card_["screens"][0]
        if len(card_["screens"]) == 1:
            # the same two-screen shape card() gives a short card
            half = (len(points) + 1) // 2
            card_["screens"] = [{"title": first["title"], "body": first["body"], "key_points": points[:half]},
                                {"title": "Worked example", "body": card_["worked_example"],
                                 "key_points": points[half:] or list(points)}]
        else:
            first["key_points"] = list(points)
    for name in {move[2] for move in _MOVE}:
        assert len(TEACHING_AP[name]["screens"]) <= 5, name


_retopic()
