"""Teaching cards (the mini-lesson before each lesson's questions) for the AP
courses and the skills added to fill SAT/ACT gaps.

Cards are written compactly with :func:`card`; each has a summary, key points,
a worked example and two or three follow-up screens.
"""
from __future__ import annotations


def card(title, body, points, example, *screens):
    """screens: (title, body, [key points]) tuples shown after the summary."""
    out = {"title": title, "body": body, "key_points": list(points), "worked_example": example}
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
        ("Recognising a derivative in disguise", "A limit such as ((2 + h)³ − 8)/h as h → 0 is the definition of the "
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
        ("Optimisation", "Write the quantity to optimise as a function of one variable, find where its derivative is zero, "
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
        "A polynomial's degree and leading coefficient control its end behaviour; a rational function's zeros, holes and "
        "asymptotes come from its factored numerator and denominator.",
        ["Zeros: where the numerator is zero and the denominator is not.",
         "Vertical asymptote: a denominator factor that does not cancel. Hole: a factor that cancels.",
         "Horizontal asymptote: compare degrees (equal → ratio of leading coefficients; bottom larger → y = 0).",
         "Even multiplicity: the graph touches the axis; odd: it crosses."],
        "f(x) = (x − 2)(x + 1)/((x − 2)(x − 5)) has a hole at x = 2, a vertical asymptote at x = 5 and a zero at x = −1.",
        ("End behaviour of polynomials", "Only the leading term matters far from the origin. Even degree: both ends go the "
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
        ("Modelling", "From a maximum and a minimum: amplitude = (max − min)/2 and midline = (max + min)/2. The period "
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
        ("Limaçons", "r = a + b cos θ has an inner loop when a < b, is a cardioid when a = b, and has no loop when a > b.",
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
        "√(x + 3) = x − 3: squaring gives x² − 7x + 6 = 0, so x = 1 or 6. Only x = 6 checks (x = 1 gives 2 = −2).",
        ("Equivalent rational expressions", "Factor before cancelling: (x² − 9)/(x − 3) = x + 3. To add fractions, use a "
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
}
