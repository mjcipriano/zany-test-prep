"""Free-response tasks for AP Calculus AB, AP Calculus BC, AP Precalculus and AP Statistics.

Each course has one whole Section II in the order and format of the May 2027 exam, and one task
more. ``free_response.py`` describes the shape of a task; ``docs/fact-checks/frq-math.md`` records
where each format was read. A rubric row is worth one point here, always.

* Calculus: six questions of 9 points in 90 minutes; the first two need a graphing calculator.
  The extra task is a particle on a line (AB) and a polar region (BC).
* Precalculus: four questions of 6 points, two parts of 35 minutes; the first two need a
  calculator. The extra task is a second Modeling a Periodic Context.
* Statistics: four questions of 10 points in 90 minutes, calculator throughout. The extra task
  is a second Inference question, a chi-square test.

Every number in a model answer is worked out again in ``tools/tests/test_frq_math.py`` from the
functions and data as the prompt gives them. Change a number here and the test says which answer
no longer follows from it.
"""
from __future__ import annotations

import math

from . import figures as G


# --------------------------------------------------------------------------- helpers

def part(label, prompt, rows, answer):
    """One part of a task; each string in ``rows`` is a one-point row of the scoring guide."""
    return {"label": label, "prompt": prompt, "rubric": [{"points": 1, "text": r} for r in rows], "answer": answer}


def words(title, body):
    return {"type": "passage", "title": title, "text": body}


def table(caption, headers, rows):
    return {"type": "table", "table": {"caption": caption, "headers": list(headers), "rows": [[str(c) for c in r] for r in rows]}}


def together(title, *parts):
    return {"type": "set", "title": title, "parts": list(parts)}


CALC = ("Graphing calculator required, in radian mode. Write down the integral, equation or derivative you give the calculator, "
        "not only the result. Give decimals correct to three places after the decimal point.")
NO_CALC = "No calculator. Show the work that leads to each answer. A numerical answer need not be simplified."
PRE_CALC = ("Graphing calculator required, in radian mode. Show the work that leads to each answer. Do not round until the end, "
            "then give decimals correct to three places after the decimal point.")
PRE_NO_CALC = "No calculator. The inputs of trigonometric functions are in radians. Show the work that leads to each answer."
STATS = "Calculator with statistics functions allowed. Show your methods and explain in the context of the problem."


# --------------------------------------------------------------------------- figures

def _region_ab():
    return G.curve("Region R", "x", "y", (0, 3, 1), (0, 5, 1),
                   [("f", lambda x: math.log(2 * x + 1) + 1), ("g", lambda x: x * x / 2, {"dashed": True})],
                   regions=[G.between("f", "g", 0, 2.34, label="R", label_at=(0.9, 1.2))])


def _f_prime():
    return G.piecewise("Graph of f′", "x", "y", (-4, 6, 1), (-5, 5, 1),
                       [((lambda x: math.sqrt(max(0.0, 4 - (x + 2) ** 2)), -4, 0), "closed", None),
                        ([(0, 0), (2, -4), (6, 4)], None, "closed")], name="f′")


def _f_segments():
    return G.piecewise("Graph of f", "x", "y", (-4, 8, 1), (-5, 5, 1),
                       [([(-4, 0), (-2, 4), (2, 4), (6, -4), (8, 0)], "closed", "closed")], name="f",
                       alt=("The graph of f is four line segments joining (−4, 0), (−2, 4), (2, 4), (6, −4) and (8, 0) in order, with a filled "
                            "dot at each end. Horizontal axis: x, −4 to 8. Vertical axis: y, −5 to 5."))


def _region_bc():
    return G.curve("Region R", "x", "y", (0, 3, 0.5), (0, 1, 0.2), [("f", lambda x: 4 * x * math.exp(-2 * x))],
                   vlines=[{"x": 1, "label": "x = 1"}], regions=[G.under("f", 0, 1, label="R", label_at=(0.6, 0.3))])


def _polar():
    def r(a):
        return 3 + 2 * math.cos(2 * a)
    angles = [math.pi / 2 * i / 24 for i in range(25)]
    c = [(round(r(a) * math.cos(a), 3), round(r(a) * math.sin(a), 3)) for a in angles]
    k = [(round(3.6 * math.cos(a), 3), round(3.6 * math.sin(a), 3)) for a in angles]
    return G.graph("Curve C and the circle r = 3.6", "x", "y", (0, 5, 1), (0, 4, 1),
                   lines=[G.line("C", c, curve=True), G.line("Circle", k, curve=True, dashed=True)], legend=True,
                   alt=("Curve C in the first quadrant starts at (5, 0) on the horizontal axis, passes outside the dashed circle "
                        "of radius 3.6 centered at the origin, crosses inside the circle near (2.9, 2.1), and ends at (0, 1) on "
                        "the vertical axis. Both axes run from 0, the horizontal to 5 and the vertical to 4."))


def _wave(name, f, end, y, pts, alt):
    """A sinusoid with labeled points and no scale: the student supplies the coordinates."""
    mid = pts[1][1]
    return G.graph(f"Graph of {name}", "t", f"{name}(t)", G.axis(0, end, ticks=[0]), G.axis(*y, ticks=[0]),
                   lines=[G.fn("", f, 0, end, n=48)], hlines=[{"y": mid, "label": "Midline"}],
                   points=[G.point(t, v, letter, label_pos=where) for (t, v), letter, where in zip(pts, "FGJKP", ("se", "se", "n", "ne", "s"))]
                   if pts[0][1] < mid else
                   [G.point(t, v, letter, label_pos=where) for (t, v), letter, where in zip(pts, "FGJKP", ("ne", "ne", "s", "se", "n"))],
                   alt=alt)


def _horse():
    return _wave("h", lambda t: 44 - 8 * math.cos(math.pi * t / 3), 12, (0, 60),
                 [(0, 36), (1.5, 44), (3, 52), (4.5, 44), (6, 36)],
                 "Two full cycles of a wave that stays above the horizontal axis, with a dashed midline. It starts on the vertical "
                 "axis at a lowest point, F. The next marked points in order are G on the midline going up, J at a highest point, "
                 "K on the midline going down, and P at the next lowest point. Only 0 is marked on each axis.")


def _sprinkler():
    return _wave("A", lambda t: 20 + 60 * math.cos(math.pi * t / 10), 40, (-60, 100),
                 [(0, 80), (5, 20), (10, -40), (15, 20), (20, 80)],
                 "Two full cycles of a wave with a dashed midline above the horizontal axis. It starts on the vertical axis at a "
                 "highest point, F. The next marked points in order are G on the midline going down, J at a lowest point, which is "
                 "below the horizontal axis, K on the midline going up, and P at the next highest point. Only 0 is marked on each axis.")


# --------------------------------------------------------------------------- data for Statistics

SENSOR_A = [21, 22, 22, 23, 23, 23, 24, 24, 24, 24, 25, 25, 26, 26, 27, 28, 29, 31, 34, 38]
OLD_SUIT = [312, 298, 341, 327, 305, 356, 319, 333, 290, 348]
NEW_SUIT = [308, 295, 333, 329, 299, 347, 315, 326, 291, 340]
FORMATS = {"Under 30": (34, 27, 29), "30 to 59": (66, 38, 31), "60 or over": (41, 20, 14)}


def _signed(v):
    return str(v).replace("-", "−")


# --------------------------------------------------------------------------- AP Calculus AB

AB = [
    {
        "id": "ab-grain-elevator", "kind": "Free Response, Part A (graphing calculator required)",
        "title": "Corn at the grain elevator", "minutes": 15, "skill": "riemann_accumulation", "calculator": True, "directions": CALC,
        "stimulus": words("Corn at the grain elevator",
                          "On a harvest day, trucks deliver corn to a grain elevator at a rate modeled by A(t) = 30 + 18 sin(t²/16) "
                          "tons per hour. Over the same hours, corn is loaded onto rail cars and leaves the elevator at a rate modeled "
                          "by S(t) = 20 + 7 ln(t + 1) tons per hour. Both models hold for 0 ≤ t ≤ 10, where t is measured in hours. At "
                          "time t = 0 there are 500 tons of corn in the elevator."),
        "parts": [
            part("A", "How many tons of corn are delivered to the elevator during the time interval 0 ≤ t ≤ 10?",
                 ["Writes the definite integral of A(t) from t = 0 to t = 10. An integral of A − S does not earn this point.",
                  "Gives 330.997 tons. Needs a correct integral."],
                 "Tons delivered = ∫ A(t) dt from 0 to 10 = ∫ (30 + 18 sin(t²/16)) dt from 0 to 10 ≈ 330.997.\n"
                 "About 330.997 tons of corn are delivered."),
            part("B", "Find A′(6). Using correct units, interpret the meaning of A′(6) in the context of the problem.",
                 ["Gives A′(6) ≈ −8.480 (−8.48 is accepted).",
                  "Says that at time t = 6 hours the rate at which corn is delivered is decreasing by about 8.480 tons per hour per "
                  "hour. The statement needs the time, the rate of delivery, the direction and the units. Do not accept “the amount of "
                  "corn is decreasing.”"],
                 "A′(6) ≈ −8.480.\nAt time t = 6 hours, the rate at which trucks are delivering corn is decreasing at 8.480 tons per hour "
                 "per hour."),
            part("C", "Is the amount of corn in the elevator increasing or decreasing at time t = 7? Give a reason for your answer.",
                 ["Compares A(7) with S(7), or finds the sign of A(7) − S(7).",
                  "Answers “decreasing” because A(7) ≈ 31.422 is less than S(7) ≈ 34.556 (difference about −3.134). The values may be "
                  "rounded, but the comparison must be stated."],
                 "The rate of change of the amount of corn is A(t) − S(t).\nA(7) ≈ 31.422 and S(7) ≈ 34.556, so A(7) − S(7) ≈ −3.134 < 0.\n"
                 "Corn is leaving faster than it is arriving, so the amount of corn in the elevator is decreasing at t = 7."),
            part("D", "At what time t, for 0 ≤ t ≤ 10, is the amount of corn in the elevator greatest, and what is that amount? Justify "
                      "your answer.",
                 ["Sets A(t) = S(t), or A(t) − S(t) = 0, and finds t ≈ 6.806.",
                  "Gives the amount at that time as 500 plus the integral of A(t) − S(t) from 0 to 6.806, about 567.216 tons (567.215 is accepted).",
                  "Justifies an absolute maximum on the whole interval: compares the amounts at t = 0 (500), t ≈ 6.806 and t = 10 (about "
                  "516.359), or shows that A − S is positive before the only critical time and negative after it. A sign change near the "
                  "critical time alone shows only a relative maximum; the word “only” or the endpoints are needed."],
                 "Let C(t) be the amount of corn in tons. Then C(t) = 500 + ∫ (A(x) − S(x)) dx from 0 to t, and C′(t) = A(t) − S(t).\n"
                 "C′(t) = 0 when A(t) = S(t). On 0 ≤ t ≤ 10 the only solution is t ≈ 6.806.\n"
                 "The greatest amount must occur at an endpoint or at this critical time:\n"
                 "C(0) = 500\nC(6.806) = 500 + ∫ (A(t) − S(t)) dt from 0 to 6.806 ≈ 567.216\n"
                 "C(10) = 500 + ∫ (A(t) − S(t)) dt from 0 to 10 ≈ 516.359\n"
                 "The amount of corn is greatest at t ≈ 6.806 hours, when there are about 567.216 tons in the elevator."),
        ],
        "tips": ["Read whether a question wants the amount that arrived or the amount that is there. Only the second one subtracts S.",
                 "The derivative of a rate in tons per hour has units of tons per hour per hour.",
                 "Keep the critical time in the calculator's memory when you use it as a limit of integration."],
    },
    {
        "id": "ab-region-log-parabola", "kind": "Free Response, Part A (graphing calculator required)",
        "title": "A region between two curves", "minutes": 15, "skill": "integral_area_volume", "calculator": True, "directions": CALC,
        "stimulus": together("Region R",
                             words("The region", "Let R be the region in the first quadrant enclosed by the y-axis, the graph of "
                                   "f(x) = 1 + ln(2x + 1) and the graph of g(x) = x²/2, as shown in the figure."),
                             G.stimulus(_region_ab())),
        "parts": [
            part("A", "Find the area of R.",
                 ["Finds where the graphs meet, x ≈ 2.340 (2.339 is accepted), and uses 0 and this number as limits.",
                  "Writes the integrand f(x) − g(x) in a definite integral. The difference reversed earns this point only if the sign is "
                  "corrected in the answer.",
                  "Gives the area, 2.797."],
                 "f(x) = g(x) when 1 + ln(2x + 1) = x²/2. For x > 0 this gives x ≈ 2.340. Call this number b.\n"
                 "Area = ∫ (1 + ln(2x + 1) − x²/2) dx from 0 to b ≈ 2.797."),
            part("B", "The region R is the base of a solid. For this solid, each cross section perpendicular to the x-axis is a "
                      "semicircle whose diameter lies in R. Find the volume of the solid.",
                 ["Writes a definite integral whose integrand is a constant times (f(x) − g(x))².",
                  "Gives the volume, 1.499 (1.498 is accepted). The constant must be π/8, because the radius is half of f(x) − g(x)."],
                 "The diameter of the semicircle at x is f(x) − g(x), so its area is (1/2)π((f(x) − g(x))/2)² = (π/8)(f(x) − g(x))².\n"
                 "Volume = (π/8) ∫ (1 + ln(2x + 1) − x²/2)² dx from 0 to b ≈ 1.499."),
            part("C", "Find the volume of the solid generated when R is rotated about the horizontal line y = −1.",
                 ["Writes an integrand of the form (outer radius)² − (inner radius)² with radii f(x) + 1 and g(x) + 1.",
                  "Gives the volume, 40.826 (40.825 is accepted), with the constant π and the limits from part A."],
                 "Outer radius: f(x) − (−1) = 2 + ln(2x + 1). Inner radius: g(x) − (−1) = x²/2 + 1.\n"
                 "Volume = π ∫ [(2 + ln(2x + 1))² − (x²/2 + 1)²] dx from 0 to b ≈ 40.826."),
            part("D", "For x between 0 and the x-coordinate of the point where the graphs meet, find the greatest vertical distance "
                      "between the graphs of f and g. Justify your answer.",
                 ["Sets the derivative of f(x) − g(x) equal to 0, 2/(2x + 1) − x = 0, and finds x ≈ 0.781 (0.780 is accepted).",
                  "Gives the distance 1.636 (1.635 is accepted) and justifies it by comparing with the distances at the ends, 1 and 0, or by a "
                  "sign change of the derivative at its only zero in the interval."],
                 "Let d(x) = f(x) − g(x) = 1 + ln(2x + 1) − x²/2 for 0 ≤ x ≤ b.\n"
                 "d′(x) = 2/(2x + 1) − x = 0 when x ≈ 0.781, the only critical number in the interval.\n"
                 "d(0) = 1, d(0.781) ≈ 1.636 and d(b) = 0.\nThe greatest vertical distance is about 1.636."),
        ],
        "tips": ["Store the intersection point instead of typing 2.34 into three integrals.",
                 "For semicircles, the distance between the curves is the diameter, not the radius.",
                 "For rotation about y = −1, both radii are 1 longer than the heights of the curves."],
    },
    {
        "id": "ab-cooling-kiln", "kind": "Free Response, Part B (no calculator)",
        "title": "A kiln cools down", "minutes": 15, "skill": "mvt_extrema", "calculator": False, "directions": NO_CALC,
        "stimulus": together("A kiln cools down",
                             words("The kiln", "A potter switches off a kiln at time t = 0. The temperature inside the kiln is modeled by a "
                                   "differentiable function H, where H(t) is measured in degrees Celsius and t is measured in hours. "
                                   "The table gives selected values of H(t) for 0 ≤ t ≤ 12."),
                             table("Temperature of the kiln", ["t (hours)", "H(t) (°C)"],
                                   [(0, 940), (2, 860), (5, 710), (9, 430), (12, 280)])),
        "parts": [
            part("A", "Use the data in the table to approximate H′(7). Show the computation that leads to your answer. Using correct units, "
                      "interpret the meaning of H′(7) in the context of the problem.",
                 ["Shows the difference quotient (430 − 710)/(9 − 5) and gives −70. The quotient must be shown.",
                  "Says that at time t = 7 hours the temperature in the kiln is decreasing at about 70 degrees Celsius per hour. The "
                  "statement needs the time, the direction and the units."],
                 "H′(7) ≈ (H(9) − H(5))/(9 − 5) = (430 − 710)/4 = −70.\n"
                 "At time t = 7 hours, the temperature inside the kiln is decreasing at a rate of about 70 degrees Celsius per hour."),
            part("B", "Must there be a time t, for 0 < t < 12, at which H′(t) = −55? Justify your answer.",
                 ["Computes the average rate of change over [0, 12]: (280 − 940)/(12 − 0) = −55.",
                  "Answers “yes” and says why the Mean Value Theorem applies: H is differentiable, so it is continuous on [0, 12]. Naming "
                  "the theorem without the condition does not earn this point; the condition with a correct conclusion does."],
                 "Yes. H is differentiable, so H is also continuous on the closed interval [0, 12].\n"
                 "The average rate of change of H on [0, 12] is (H(12) − H(0))/(12 − 0) = (280 − 940)/12 = −55.\n"
                 "By the Mean Value Theorem there is at least one time t, 0 < t < 12, at which H′(t) = −55."),
            part("C", "Use a trapezoidal sum with the four subintervals given by the table to approximate the average temperature of the "
                      "kiln, in degrees Celsius, over the time interval 0 ≤ t ≤ 12.",
                 ["Shows a trapezoidal sum with the widths 2, 3, 4 and 3 and the correct pairs of temperatures. One slip among the eight "
                  "factors is allowed for this point.",
                  "Gives the average, (1/12)(7500) = 625. An answer of 7500 is the integral, not the average, and does not earn this point."],
                 "Average temperature = (1/12) ∫ H(t) dt from 0 to 12\n"
                 "≈ (1/12)[2·(940 + 860)/2 + 3·(860 + 710)/2 + 4·(710 + 430)/2 + 3·(430 + 280)/2]\n"
                 "= (1/12)[1800 + 2355 + 2280 + 1065] = (1/12)(7500) = 625.\n"
                 "The average temperature is about 625 degrees Celsius."),
            part("D", "A second kiln is switched off at the same time. Its temperature K(t), in degrees Celsius, satisfies K(0) = 900 and "
                      "K′(t) = −120e^(−t/6) for 0 ≤ t ≤ 12. Find the temperature of the second kiln at time t = 12.",
                 ["Gives a correct antiderivative: 720e^(−t/6), with or without a constant.",
                  "Uses the starting value 900, either in 900 + ∫ K′(t) dt from 0 to 12 or to find the constant of integration, 180.",
                  "Gives 180 + 720e^(−2), or an equal expression."],
                 "K(12) = K(0) + ∫ K′(t) dt from 0 to 12 = 900 + ∫ −120e^(−t/6) dt from 0 to 12.\n"
                 "An antiderivative of −120e^(−t/6) is 720e^(−t/6), so\n"
                 "K(12) = 900 + [720e^(−2) − 720e^0] = 900 + 720e^(−2) − 720 = 180 + 720e^(−2).\n"
                 "The temperature of the second kiln at t = 12 is 180 + 720e^(−2) degrees Celsius."),
        ],
        "tips": ["The subintervals are not equally wide, so the shortcut formula for the trapezoidal rule does not apply.",
                 "Say why a theorem applies before you use it. “H is differentiable, so it is continuous” is one short sentence and a point."],
    },
    {
        "id": "ab-graph-of-derivative", "kind": "Free Response, Part B (no calculator)",
        "title": "Reading f from the graph of f′", "minutes": 15, "skill": "curve_analysis", "calculator": False, "directions": NO_CALC,
        "stimulus": together("A graph and a function",
                             words("The function", "The function f is differentiable on the closed interval [−4, 6] and satisfies f(2) = 3. The "
                                   "graph of f′, the derivative of f, is shown. It consists of a semicircle and two line segments."),
                             G.stimulus(_f_prime())),
        "parts": [
            part("A", "Find the values of f(−4) and f(6).",
                 ["Gives f(−4) = 7 − 2π, using the areas of the semicircle and the triangle with the correct signs.",
                  "Gives f(6) = 3."],
                 "f(−4) = f(2) − ∫ f′(x) dx from −4 to 2. The semicircle has radius 2 and area 2π. The triangle from x = 0 to x = 2 lies below "
                 "the x-axis and has area 4. So f(−4) = 3 − (2π − 4) = 7 − 2π.\n"
                 "f(6) = f(2) + ∫ f′(x) dx from 2 to 6 = 3 + (−4 + 4) = 3."),
            part("B", "On what intervals is f increasing? Give a reason for your answer.",
                 ["Gives the intervals [−4, 0] and [4, 6]. Open or closed ends are accepted.",
                  "Gives the reason that f′ is positive on (−4, 0) and on (4, 6). “The graph is above the axis” is accepted only if it is "
                  "clear that the graph is that of f′."],
                 "f is increasing on [−4, 0] and on [4, 6], because f′(x) > 0 for −4 < x < 0 and for 4 < x < 6."),
            part("C", "Find the absolute minimum value of f on the closed interval [−4, 6]. Justify your answer.",
                 ["Names x = 4 as a place to test because f′(4) = 0, or because f′ changes sign there.",
                  "Finds f(4) = −1 and gives −1 as the absolute minimum value. Giving only “x = 4” does not earn this point.",
                  "Justifies with the candidates: compares f(4) with f(−4) = 7 − 2π and f(6) = 3 (x = 0 may be left out if f′ is said to change "
                  "from positive to negative there), or argues from where f increases and decreases and compares f(−4) with f(4)."],
                 "f′(x) = 0 at x = −4, x = 0 and x = 4, so the candidates are x = −4, 0, 4 and 6.\n"
                 "f(−4) = 7 − 2π, which is greater than 0\nf(0) = 3 − (−4) = 7\nf(4) = 3 + ∫ f′(x) dx from 2 to 4 = 3 − 4 = −1\nf(6) = 3\n"
                 "The least of these is −1, so the absolute minimum value of f on [−4, 6] is −1, at x = 4."),
            part("D", "Find the x-coordinate of each point of inflection of the graph of f for −4 < x < 6. Give a reason for your answer.",
                 ["Gives x = −2 and x = 2 and no others.",
                  "Gives the reason that f′ changes from increasing to decreasing at x = −2 and from decreasing to increasing at x = 2. “The "
                  "slope of f′ changes sign” is accepted; “f″ = 0” alone is not, since f″(2) does not exist."],
                 "The graph of f has points of inflection at x = −2 and x = 2.\n"
                 "At x = −2, f′ changes from increasing to decreasing. At x = 2, f′ changes from decreasing to increasing. So the graph of f "
                 "changes concavity at each of these points."),
        ],
        "tips": ["To move left from a known value you subtract the integral: f(−4) = f(2) − (integral from −4 to 2).",
                 "In a reason, write f or f′ every time. “It is increasing” leaves the reader to guess which graph you mean."],
    },
    {
        "id": "ab-differential-equation", "kind": "Free Response, Part B (no calculator)",
        "title": "A separable differential equation", "minutes": 15, "skill": "separable_equations", "calculator": False,
        "directions": NO_CALC,
        "stimulus": words("The differential equation",
                          "Consider the differential equation dy/dx = 2x(3 − y). Let y = f(x) be the particular solution with f(1) = 2."),
        "parts": [
            part("A", "Find d²y/dx² in terms of x and y.",
                 ["Uses the product rule on 2x(3 − y), with dy/dx (not 1) as the derivative of y: 2(3 − y) − 2x · dy/dx.",
                  "Replaces dy/dx to get 2(3 − y) − 4x²(3 − y), or an equal expression such as (3 − y)(2 − 4x²)."],
                 "d²y/dx² = 2(3 − y) + 2x(−dy/dx) = 2(3 − y) − 2x · 2x(3 − y) = 2(3 − y) − 4x²(3 − y) = (3 − y)(2 − 4x²)."),
            part("B", "Write an equation for the line tangent to the graph of y = f(x) at x = 1. Use the line to approximate f(1.1). Is the "
                      "approximation greater than or less than f(1.1)? Give a reason for your answer.",
                 ["Gives the line y = 2 + 2(x − 1), or an equal form.",
                  "Gives the approximation f(1.1) ≈ 2.2.",
                  "Answers “greater than” because the graph of f is concave down near x = 1: d²y/dx² is −2 at (1, 2) and stays negative from "
                  "x = 1 to x = 1.1. The sign of the second derivative must be mentioned. The answer without a reason does not earn the point."],
                 "At (1, 2), dy/dx = 2(1)(3 − 2) = 2. The tangent line is y = 2 + 2(x − 1).\n"
                 "f(1.1) ≈ 2 + 2(0.1) = 2.2.\n"
                 "At (1, 2), d²y/dx² = (3 − 2)(2 − 4) = −2. For 1 ≤ x ≤ 1.1, 2 − 4x² is negative and 3 − y is positive, so d²y/dx² < 0 and the "
                 "graph of f is concave down there. The tangent line lies above the graph, so 2.2 is greater than f(1.1)."),
            part("C", "Find y = f(x), the particular solution to the differential equation with f(1) = 2.",
                 ["Separates the variables: dy/(3 − y) = 2x dx. With no separation, no points can be earned in this part.",
                  "Gives both antiderivatives: −ln|3 − y| on one side and x² on the other.",
                  "Includes a constant of integration and uses x = 1, y = 2 to find it (C = −1 when it is added to x²).",
                  "Solves for y: y = 3 − e^(1 − x²)."],
                 "dy/(3 − y) = 2x dx\n−ln|3 − y| = x² + C\n"
                 "At x = 1, y = 2: −ln 1 = 1 + C, so C = −1.\n"
                 "ln|3 − y| = 1 − x². Since 3 − y = 1 > 0 at the starting point, |3 − y| = 3 − y.\n"
                 "3 − y = e^(1 − x²)\ny = 3 − e^(1 − x²)"),
        ],
        "tips": ["The antiderivative of 1/(3 − y) carries a minus sign. Losing it costs the last point.",
                 "Put the constant in at the step where you integrate. Added later, it is in the wrong place."],
    },
    {
        "id": "ab-implicit-curve", "kind": "Free Response, Part B (no calculator)",
        "title": "A tilted ellipse", "minutes": 15, "skill": "implicit_inverse", "calculator": False, "directions": NO_CALC,
        "stimulus": words("The curve", "Consider the curve given by the equation x² + xy + 2y² = 28. The point (2, 3) is on the curve."),
        "parts": [
            part("A", "Show that dy/dx = −(2x + y)/(x + 4y).",
                 ["Differentiates both sides implicitly: 2x + y + x · dy/dx + 4y · dy/dx = 0. The product rule on xy must be right.",
                  "Collects the dy/dx terms and reaches the given result with no missing step. Needs the first point."],
                 "Differentiate both sides with respect to x:\n2x + (y + x · dy/dx) + 4y · dy/dx = 0\n"
                 "(x + 4y) · dy/dx = −2x − y = −(2x + y)\ndy/dx = −(2x + y)/(x + 4y)"),
            part("B", "Write an equation for the line tangent to the curve at the point (2, 3).",
                 ["Gives y = 3 − (1/2)(x − 2), or an equal form."],
                 "At (2, 3), dy/dx = −(4 + 3)/(2 + 12) = −7/14 = −1/2.\nThe tangent line is y = 3 − (1/2)(x − 2)."),
            part("C", "Find the coordinates of each point on the curve at which the line tangent to the curve is vertical. Show the work "
                      "that leads to your answer.",
                 ["Sets the denominator x + 4y equal to 0.",
                  "Substitutes x = −4y into the equation of the curve and gets 14y² = 28, or an equal equation in one variable.",
                  "Gives both points, (−4√2, √2) and (4√2, −√2), and no others."],
                 "The tangent line is vertical where x + 4y = 0 and 2x + y ≠ 0. So x = −4y.\n"
                 "(−4y)² + (−4y)y + 2y² = 28\n16y² − 4y² + 2y² = 14y² = 28\ny² = 2, so y = √2 or y = −√2.\n"
                 "The points are (−4√2, √2) and (4√2, −√2). At these points 2x + y is −7√2 and 7√2, not 0, so the tangent lines there are "
                 "vertical."),
            part("D", "A particle moves along the curve. At the instant when the particle is at the point (2, 3), dx/dt = 4. Find the rate of "
                      "change, with respect to time, of the distance between the particle and the origin at that instant.",
                 ["Finds dy/dt = −2 at that instant, from dy/dt = (dy/dx)(dx/dt) or by differentiating the equation of the curve with "
                  "respect to t.",
                  "Differentiates the distance, or its square, with respect to t: 2D · dD/dt = 2x · dx/dt + 2y · dy/dt, or an equal form.",
                  "Gives 2/√13."],
                 "dy/dt = (dy/dx)(dx/dt) = (−1/2)(4) = −2.\n"
                 "Let D be the distance from the origin, so D² = x² + y². Then 2D · dD/dt = 2x · dx/dt + 2y · dy/dt.\n"
                 "At (2, 3), D = √(4 + 9) = √13, so √13 · dD/dt = (2)(4) + (3)(−2) = 2.\ndD/dt = 2/√13."),
        ],
        "tips": ["In a “show that” part the answer is given, so all the credit is in the steps.",
                 "A vertical tangent needs a zero denominator at a point that is on the curve: use both equations."],
    },
    {
        "id": "ab-two-particles", "kind": "Free Response, Part B (no calculator)",
        "title": "Two particles on the x-axis", "minutes": 15, "skill": "average_value_motion", "calculator": False,
        "directions": NO_CALC,
        "stimulus": words("Two particles",
                          "Particle P moves along the x-axis with velocity v(t) = 3t² − 18t + 24 for 0 ≤ t ≤ 6. Particle Q moves along the "
                          "x-axis with velocity w(t) = 12 cos(πt/6) for 0 ≤ t ≤ 6. At time t = 0 both particles are at x = −5."),
        "parts": [
            part("A", "During what time interval is particle P moving to the left? Give a reason for your answer.",
                 ["Finds the zeros of v(t), t = 2 and t = 4.",
                  "Gives 2 < t < 4 with the reason that v(t) < 0 there."],
                 "v(t) = 3(t² − 6t + 8) = 3(t − 2)(t − 4), so v(t) = 0 at t = 2 and t = 4.\n"
                 "Particle P moves to the left for 2 < t < 4, because v(t) < 0 on that interval."),
            part("B", "Is the speed of particle P increasing or decreasing at time t = 3.5? Give a reason for your answer.",
                 ["Finds the acceleration a(3.5) = 6(3.5) − 18 = 3, or shows that it is positive.",
                  "Answers “decreasing” because v(3.5) and a(3.5) have opposite signs."],
                 "v(3.5) = 3(1.5)(−0.5) = −2.25 < 0.\na(t) = v′(t) = 6t − 18, so a(3.5) = 3 > 0.\n"
                 "The velocity and the acceleration have opposite signs, so the speed of particle P is decreasing at t = 3.5."),
            part("C", "Find the total distance traveled by particle P over the time interval 0 ≤ t ≤ 6.",
                 ["Gives the antiderivative t³ − 9t² + 24t.",
                  "Splits the motion at t = 2 and t = 4, or writes the integral of |v(t)|.",
                  "Gives 44."],
                 "Total distance = ∫ |v(t)| dt from 0 to 6. The particle turns around at t = 2 and t = 4.\n"
                 "Let s(t) = t³ − 9t² + 24t, an antiderivative of v. Then s(0) = 0, s(2) = 20, s(4) = 16 and s(6) = 36.\n"
                 "Total distance = |20 − 0| + |16 − 20| + |36 − 16| = 20 + 4 + 20 = 44."),
            part("D", "At time t = 3, which particle is farther to the right? Show the work that leads to your answer.",
                 ["Finds both positions at t = 3 using the starting position −5: P is at x = 13 and Q is at x = −5 + 72/π.",
                  "Answers “particle Q” with a correct comparison, for example π < 4 makes 72/π greater than 18."],
                 "P: x = −5 + s(3) = −5 + (27 − 81 + 72) = 13.\n"
                 "Q: x = −5 + ∫ 12 cos(πt/6) dt from 0 to 3 = −5 + (72/π)(sin(π/2) − sin 0) = −5 + 72/π.\n"
                 "Since π < 4, 72/π > 18, so particle Q is to the right of −5 + 18 = 13.\nParticle Q is farther to the right at t = 3."),
        ],
        "tips": ["Speed increases when velocity and acceleration have the same sign. The sign of the acceleration alone does not decide it.",
                 "Total distance is not the change in position when the particle turns around."],
    },
]


# --------------------------------------------------------------------------- AP Calculus BC

BC = [
    {
        "id": "bc-retention-pond", "kind": "Free Response, Part A (graphing calculator required)",
        "title": "A pond that catches storm water", "minutes": 15, "skill": "riemann_accumulation", "calculator": True,
        "directions": CALC,
        "stimulus": together("A pond that catches storm water",
                             words("The pond", "During a storm, water runs into a retention pond at a rate P(t), measured in gallons per minute, where "
                                   "P is a differentiable function of t and t is measured in minutes. The table gives selected values of P(t). A "
                                   "pump removes water from the pond at a rate modeled by D(t) = 40 + 10 sin(t²/90) gallons per minute for "
                                   "0 ≤ t ≤ 20. At time t = 0 the pond holds 900 gallons of water."),
                             table("Water running into the pond", ["t (minutes)", "P(t) (gal/min)"],
                                   [(0, 52), (4, 61), (10, 78), (15, 70), (20, 49)])),
        "parts": [
            part("A", "Use the data in the table to approximate P′(12). Show the computation that leads to your answer. Using correct units, "
                      "interpret the meaning of P′(12) in the context of the problem.",
                 ["Shows (70 − 78)/(15 − 10) and gives −1.6. The quotient must be shown.",
                  "Says that at time t = 12 minutes the rate at which water runs into the pond is decreasing by about 1.6 gallons per "
                  "minute per minute. Do not accept “the water in the pond is decreasing.”"],
                 "P′(12) ≈ (P(15) − P(10))/(15 − 10) = (70 − 78)/5 = −1.6.\n"
                 "At time t = 12 minutes, the rate at which water runs into the pond is decreasing at about 1.6 gallons per minute per minute."),
            part("B", "Use a trapezoidal sum with the four subintervals given by the table to approximate the integral of P(t) from t = 0 to "
                      "t = 20. Using correct units, explain what the integral means in the context of the problem.",
                 ["Shows a trapezoidal sum with the widths 4, 6, 5 and 5 and the correct pairs of rates. One slip among the eight factors is "
                  "allowed for this point.",
                  "Gives 1310.5.",
                  "Says that the integral is the total number of gallons of water that run into the pond from t = 0 to t = 20 minutes. The "
                  "statement needs the quantity, the units and the time interval."],
                 "∫ P(t) dt from 0 to 20 ≈ 4·(52 + 61)/2 + 6·(61 + 78)/2 + 5·(78 + 70)/2 + 5·(70 + 49)/2\n"
                 "= 226 + 417 + 370 + 297.5 = 1310.5.\n"
                 "The integral is the total amount of water, in gallons, that runs into the pond from time t = 0 to time t = 20 minutes."),
            part("C", "Find the average rate, in gallons per minute, at which the pump removes water over the time interval 0 ≤ t ≤ 20.",
                 ["Writes (1/20) times the definite integral of D(t) from 0 to 20.",
                  "Gives 43.369 (43.368 is accepted)."],
                 "Average rate = (1/20) ∫ (40 + 10 sin(t²/90)) dt from 0 to 20 ≈ (1/20)(867.377) ≈ 43.369 gallons per minute."),
            part("D", "Use your answer from part B to approximate the number of gallons of water in the pond at time t = 20.",
                 ["Writes 900 + (approximation from part B) − (integral of D(t) from 0 to 20).",
                  "Gives 1343.123 gallons, or a value that agrees with the student's own part B."],
                 "Water at t = 20: 900 + ∫ P(t) dt − ∫ D(t) dt, both from 0 to 20\n≈ 900 + 1310.5 − 867.377 = 1343.123 gallons."),
        ],
        "tips": ["The average value of a rate is an integral divided by the length of the interval. It is not the average of the rates at "
                 "the two ends.",
                 "A sentence that explains an integral names three things: what is counted, its units, and from when to when."],
    },
    {
        "id": "bc-particle-in-plane", "kind": "Free Response, Part A (graphing calculator required)",
        "title": "A particle in the plane", "minutes": 15, "skill": "parametric_vector", "calculator": True, "directions": CALC,
        "stimulus": words("The particle",
                          "A particle moves in the xy-plane. Its position at time t is (x(t), y(t)) for 0 ≤ t ≤ 4, where "
                          "dx/dt = 1 + 2 cos(t²/3) and dy/dt = √(t + 1). At time t = 2 the particle is at the point (3, 1)."),
        "parts": [
            part("A", "Write an equation for the line tangent to the path of the particle at time t = 2.",
                 ["Finds the slope (dy/dt)/(dx/dt) at t = 2, about 1.178 (1.177 is accepted).",
                  "Writes a line through (3, 1) with that slope: y = 1 + 1.178(x − 3)."],
                 "Slope = (dy/dt)/(dx/dt) at t = 2 = √3/(1 + 2 cos(4/3)) ≈ 1.178.\nThe tangent line is y = 1 + 1.178(x − 3)."),
            part("B", "Find the speed of the particle and the acceleration vector of the particle at time t = 2.",
                 ["Gives the speed, 2.272.",
                  "Gives the acceleration vector, (−2.592, 0.289). −2.591 and 0.288 are accepted. Both components are needed."],
                 "Speed = √((dx/dt)² + (dy/dt)²) at t = 2 ≈ 2.272.\nAcceleration = (x″(2), y″(2)) ≈ (−2.592, 0.289)."),
            part("C", "Find the total distance traveled by the particle over the time interval 0 ≤ t ≤ 4.",
                 ["Writes the definite integral of √((dx/dt)² + (dy/dt)²) from 0 to 4.",
                  "Gives 10.439 (10.438 is accepted)."],
                 "Distance = ∫ √((1 + 2 cos(t²/3))² + (t + 1)) dt from 0 to 4 ≈ 10.439."),
            part("D", "Find the time t, for 0 ≤ t ≤ 4, at which the particle is farthest to the right. What is the x-coordinate of the "
                      "particle at that time? Justify your answer.",
                 ["Sets dx/dt = 0 and finds t ≈ 2.507 (2.506 is accepted). The second solution, t ≈ 3.545, may appear here or in the "
                  "justification.",
                  "Gives the x-coordinate as 3 plus the integral of dx/dt from 2 to 2.507, about 3.380 (3.379 is accepted).",
                  "Justifies with the candidates: x(2.507) is greater than x(0) ≈ −2.345, x(3.545) ≈ 2.705 and x(4) ≈ 3.192. The time t = 3.545 may "
                  "be left out if dx/dt is said to change from negative to positive there. The end t = 4 may not be left out, because the "
                  "particle is moving right again when the time runs out."],
                 "The particle changes horizontal direction where dx/dt = 1 + 2 cos(t²/3) = 0. On 0 ≤ t ≤ 4 this gives t ≈ 2.507 and t ≈ 3.545.\n"
                 "x(t) = 3 + ∫ (1 + 2 cos(u²/3)) du from 2 to t. The candidates are the ends and the two critical times:\n"
                 "x(0) ≈ −2.345\nx(2.507) ≈ 3.380\nx(3.545) ≈ 2.705\nx(4) ≈ 3.192\n"
                 "The particle is farthest to the right at t ≈ 2.507, when its x-coordinate is about 3.380."),
        ],
        "tips": ["The position is known at t = 2, not at t = 0, so the integral starts at 2. Going back to t = 0 makes it negative.",
                 "Distance traveled uses the speed. Integrating dx/dt and dy/dt one at a time gives displacement."],
    },
    {
        "id": "bc-graph-of-f", "kind": "Free Response, Part B (no calculator)",
        "title": "A function defined by an integral", "minutes": 15, "skill": "fundamental_theorem", "calculator": False,
        "directions": NO_CALC,
        "stimulus": together("A graph and an integral",
                             words("The functions", "The continuous function f is defined on the closed interval [−4, 8]. The graph of f consists of "
                                   "four line segments, as shown. Let g be the function given by g(x) = ∫ f(t) dt from t = 0 to t = x."),
                             G.stimulus(_f_segments())),
        "parts": [
            part("A", "Find g(8) and g(−4).",
                 ["Gives g(8) = 4.", "Gives g(−4) = −12. The answer 12 does not earn this point: the integral runs from 0 to the left."],
                 "g(8) = ∫ f(t) dt from 0 to 8 = 8 + 4 − 4 − 4 = 4 (the areas over [0, 2], [2, 4], [4, 6] and [6, 8]).\n"
                 "g(−4) = ∫ f(t) dt from 0 to −4 = −∫ f(t) dt from −4 to 0 = −(4 + 8) = −12."),
            part("B", "Find the absolute maximum value of g on the closed interval [−4, 8]. Justify your answer.",
                 ["Uses g′(x) = f(x) and names x = 4 as a place to test because f(4) = 0 there.",
                  "Gives g(4) = 12 as the absolute maximum value. “x = 4” alone does not earn this point.",
                  "Justifies: compares g(4) with g(−4) = −12 and g(8) = 4, or says that f ≥ 0 on [−4, 4] and f ≤ 0 on [4, 8], so g rises until "
                  "x = 4 and falls after it."],
                 "g′(x) = f(x), which is 0 at x = 4 and at the ends, x = −4 and x = 8.\n"
                 "g(−4) = −12, g(4) = 8 + 4 = 12 and g(8) = 4.\n"
                 "The absolute maximum value of g on [−4, 8] is 12, at x = 4."),
            part("C", "Find the value of ∫ x f′(x) dx from x = 0 to x = 6.",
                 ["Uses integration by parts: x f(x) evaluated from 0 to 6, minus the integral of f(x) from 0 to 6. Reading f′ from the graph "
                  "and integrating 0 on [0, 2] and −2x on [2, 6] is accepted.",
                  "Gives −32."],
                 "Integrate by parts with u = x and dv = f′(x) dx:\n"
                 "∫ x f′(x) dx from 0 to 6 = [6 f(6) − 0 · f(0)] − ∫ f(x) dx from 0 to 6\n"
                 "= 6(−4) − (8 + 4 − 4) = −24 − 8 = −32."),
            part("D", "Find lim (x→4) (g(x) − 12)/(x − 4)². Show the work that leads to your answer.",
                 ["Shows that the numerator and the denominator both have limit 0, and applies L'Hospital's Rule to get f(x)/(2(x − 4)). “0/0” "
                  "written as if it were a number does not earn this point.",
                  "Gives −1, from a second use of the rule or from f(x) = −2(x − 4) near x = 4."],
                 "g is continuous, so lim (x→4) (g(x) − 12) = g(4) − 12 = 0, and lim (x→4) (x − 4)² = 0. By L'Hospital's Rule the limit equals\n"
                 "lim (x→4) f(x)/(2(x − 4)).\n"
                 "Again lim (x→4) f(x) = f(4) = 0 and lim (x→4) 2(x − 4) = 0, so the rule applies a second time:\n"
                 "lim (x→4) f′(x)/2 = −2/2 = −1,\nbecause f has slope −2 on the segment from (2, 4) to (6, −4)."),
        ],
        "tips": ["An integral from 0 to −4 runs backward, so its sign is the opposite of the area's.",
                 "Before L'Hospital's Rule, write the two limits, each equal to 0. That line is where the point is."],
    },
    {
        "id": "bc-trout-logistic", "kind": "Free Response, Part B (no calculator)",
        "title": "Trout in a stocked lake", "minutes": 15, "skill": "euler_logistic_arc", "calculator": False, "directions": NO_CALC,
        "stimulus": words("Trout in a stocked lake",
                          "The number of trout in a lake at time t years is modeled by a function P, where P(t) is measured in hundreds of trout. "
                          "The function satisfies the differential equation dP/dt = P(10 − P)/20, and P(0) = 2."),
        "parts": [
            part("A", "How many trout are in the lake when the number of trout is growing fastest? Give a reason for your answer.",
                 ["Gives 500 trout (P = 5) with a reason: a logistic population grows fastest at half its carrying capacity of 10, or the "
                  "quadratic P(10 − P)/20 is greatest halfway between its zeros 0 and 10, or d²P/dt² changes sign at P = 5."],
                 "dP/dt = P(10 − P)/20 is a quadratic in P that opens downward, with zeros at P = 0 and P = 10, so it is greatest halfway between "
                 "them, at P = 5. The population starts at 2 and grows toward 10, so it does reach 5.\n"
                 "The number of trout is growing fastest when there are 500 trout."),
            part("B", "Use Euler's method, starting at t = 0 with two steps of equal size, to approximate P(5).",
                 ["Shows two steps of size 2.5 with slopes from the differential equation. One slip in arithmetic is allowed for this point.",
                  "Gives P(5) ≈ 7. The answer with no steps shown does not earn this point."],
                 "The step size is 2.5.\n"
                 "At t = 0, P = 2 and dP/dt = 2(8)/20 = 0.8, so P(2.5) ≈ 2 + 2.5(0.8) = 4.\n"
                 "At t = 2.5, P ≈ 4 and dP/dt = 4(6)/20 = 1.2, so P(5) ≈ 4 + 2.5(1.2) = 7.\n"
                 "Euler's method gives about 700 trout at t = 5."),
            part("C", "Find the second-degree Taylor polynomial for P about t = 0 and use it to approximate P(1).",
                 ["Finds P″(0) = 0.24 by differentiating the differential equation with the chain rule: P″ = (10 − 2P)/20 · dP/dt.",
                  "Gives 2 + 0.8t + 0.12t² and the approximation P(1) ≈ 2.92. The coefficient of t² is P″(0)/2, so 0.24t² does not earn this "
                  "point."],
                 "P(0) = 2 and P′(0) = 2(8)/20 = 0.8.\n"
                 "dP/dt = (10P − P²)/20, so d²P/dt² = ((10 − 2P)/20) · dP/dt and P″(0) = (6/20)(0.8) = 0.24.\n"
                 "The polynomial is T(t) = 2 + 0.8t + (0.24/2)t² = 2 + 0.8t + 0.12t².\n"
                 "P(1) ≈ T(1) = 2 + 0.8 + 0.12 = 2.92, or about 292 trout."),
            part("D", "Use separation of variables to find P(t), the particular solution to the differential equation with P(0) = 2.",
                 ["Separates the variables and writes 1/(P(10 − P)) as partial fractions: (1/10)(1/P + 1/(10 − P)).",
                  "Gives correct antiderivatives: (1/10)(ln|P| − ln|10 − P|) and t/20, or equal multiples of both.",
                  "Includes a constant of integration and uses P(0) = 2 to find it.",
                  "Solves for P: P(t) = 10/(1 + 4e^(−t/2)), or an equal form. A solution quoted from the logistic formula with no separation "
                  "earns only this point."],
                 "dP/(P(10 − P)) = dt/20\n(1/10)(1/P + 1/(10 − P)) dP = (1/20) dt\n"
                 "ln|P| − ln|10 − P| = t/2 + C\n"
                 "At t = 0, P = 2: ln 2 − ln 8 = C, so C = ln(1/4). Since 0 < P < 10, the absolute values can be dropped.\n"
                 "P/(10 − P) = (1/4)e^(t/2)\n4P = (10 − P)e^(t/2)\nP(4 + e^(t/2)) = 10e^(t/2)\n"
                 "P(t) = 10e^(t/2)/(4 + e^(t/2)) = 10/(1 + 4e^(−t/2))"),
        ],
        "tips": ["P is in hundreds, so an answer about trout has to be multiplied by 100.",
                 "When you differentiate dP/dt with respect to t, every P brings a factor dP/dt.",
                 "Check a logistic solution at the ends: t = 0 should give 2, and large t should give 10."],
    },
    {
        "id": "bc-improper-region", "kind": "Free Response, Part B (no calculator)",
        "title": "Under a curve that dies away", "minutes": 15, "skill": "integration_techniques", "calculator": False,
        "directions": NO_CALC,
        "stimulus": together("Region R",
                             words("The region", "Let f(x) = 4xe^(−2x) for x ≥ 0. Let R be the region bounded by the graph of f, the x-axis and the "
                                   "vertical line x = 1, as shown in the figure."),
                             G.stimulus(_region_bc())),
        "parts": [
            part("A", "Find the value of the improper integral ∫ f(x) dx from x = 0 to ∞, or show that it diverges.",
                 ["Writes the improper integral as a limit: lim (b→∞) of the integral from 0 to b. Infinity put in as if it were a number "
                  "does not earn this point.",
                  "Sets up integration by parts with u and dv chosen so that the new integral is simpler: u = 4x, dv = e^(−2x) dx.",
                  "Gives the antiderivative −2xe^(−2x) − e^(−2x).",
                  "Gives the value 1, with the limits of both terms correct."],
                 "∫ 4xe^(−2x) dx from 0 to ∞ = lim (b→∞) ∫ 4xe^(−2x) dx from 0 to b.\n"
                 "By parts with u = 4x, dv = e^(−2x) dx, du = 4 dx and v = −(1/2)e^(−2x):\n"
                 "∫ 4xe^(−2x) dx = −2xe^(−2x) + ∫ 2e^(−2x) dx = −2xe^(−2x) − e^(−2x) + C.\n"
                 "So the integral from 0 to b is −2be^(−2b) − e^(−2b) − (0 − 1) = 1 − 2b/e^(2b) − 1/e^(2b).\n"
                 "As b→∞, 1/e^(2b) → 0, and by L'Hospital's Rule 2b/e^(2b) has the same limit as 2/(2e^(2b)), which is 0.\n"
                 "The integral converges to 1."),
            part("B", "The region R is the base of a solid whose cross sections perpendicular to the x-axis are squares. Write, but do not "
                      "evaluate, an integral expression for the volume of the solid.",
                 ["Writes the integrand (4xe^(−2x))², or 16x²e^(−4x).", "Uses the limits 0 and 1 with no extra constant. Needs the first point."],
                 "The side of the square at x is f(x), so the volume is ∫ (4xe^(−2x))² dx from 0 to 1 = ∫ 16x²e^(−4x) dx from 0 to 1."),
            part("C", "Write, but do not evaluate, an expression involving one or more integrals for the perimeter of R.",
                 ["Finds f′(x) = 4e^(−2x) − 8xe^(−2x), or an equal form.",
                  "Writes the length of the curve as the integral of √(1 + (f′(x))²) from 0 to 1.",
                  "Adds the two straight sides, 1 along the x-axis and f(1) = 4e^(−2) along x = 1."],
                 "f′(x) = 4e^(−2x) − 8xe^(−2x) = 4e^(−2x)(1 − 2x).\n"
                 "The graph of f passes through the origin, so R has two straight sides: the part of the x-axis from 0 to 1, of length 1, and the "
                 "segment along x = 1, of length f(1) = 4e^(−2).\n"
                 "Perimeter = 1 + 4e^(−2) + ∫ √(1 + (4e^(−2x) − 8xe^(−2x))²) dx from 0 to 1."),
        ],
        "tips": ["An improper integral is a limit. Write the limit sign at every step until you take the limit.",
                 "“Perimeter” means all the way around. The arc length is only one of the three sides."],
    },
    {
        "id": "bc-power-series", "kind": "Free Response, Part B (no calculator)",
        "title": "A power series about x = 3", "minutes": 15, "skill": "power_series", "calculator": False, "directions": NO_CALC,
        "stimulus": words("The series",
                          "The function f has derivatives of all orders. Its Taylor series about x = 3 is the sum, from n = 1 to ∞, of\n"
                          "(−1)ⁿ⁺¹ (x − 3)ⁿ/(n · 2ⁿ) = (x − 3)/2 − (x − 3)²/8 + (x − 3)³/24 − …\n"
                          "and the series converges to f(x) at every x in its interval of convergence."),
        "parts": [
            part("A", "Use the ratio test to find the interval of convergence of the Taylor series for f about x = 3. Show the work that "
                      "leads to your answer.",
                 ["Sets up the ratio of the (n + 1)st term to the nth term. Missing absolute values are forgiven here if they appear later.",
                  "Finds the limit of the ratio, |x − 3|/2.",
                  "Finds the inside of the interval, 1 < x < 5, by setting the limit less than 1.",
                  "Tests both ends: at least the series −∑ 1/n at x = 1 and ∑ (−1)ⁿ⁺¹/n at x = 5 are written.",
                  "Gives the interval 1 < x ≤ 5 with reasons: the harmonic series diverges, and the alternating series converges by the "
                  "alternating series test (or is named as the alternating harmonic series)."],
                 "|(x − 3)ⁿ⁺¹/((n + 1) · 2ⁿ⁺¹) · (n · 2ⁿ)/(x − 3)ⁿ| = (n/(n + 1)) · |x − 3|/2, and the limit as n→∞ is |x − 3|/2.\n"
                 "The series converges when |x − 3|/2 < 1, so −2 < x − 3 < 2 and 1 < x < 5.\n"
                 "At x = 1 the terms are (−1)ⁿ⁺¹(−2)ⁿ/(n · 2ⁿ) = −1/n. The series is −∑ 1/n, which diverges because the harmonic series diverges.\n"
                 "At x = 5 the terms are (−1)ⁿ⁺¹ · 2ⁿ/(n · 2ⁿ) = (−1)ⁿ⁺¹/n. The terms alternate in sign and 1/n decreases to 0, so the series "
                 "converges by the alternating series test.\n"
                 "The interval of convergence is 1 < x ≤ 5."),
            part("B", "Write the first three nonzero terms and the general term of the Taylor series for f′ about x = 3. Then write f′(x), for "
                      "1 < x < 5, as a rational function of x.",
                 ["Gives 1/2 − (x − 3)/4 + (x − 3)²/8 and the general term (−1)ⁿ⁺¹(x − 3)ⁿ⁻¹/2ⁿ (or the same term with the index shifted).",
                  "Sees a geometric series with first term 1/2 and ratio −(x − 3)/2 and gives f′(x) = 1/(x − 1)."],
                 "Differentiate term by term:\n"
                 "f′(x) = 1/2 − (x − 3)/4 + (x − 3)²/8 − … + (−1)ⁿ⁺¹(x − 3)ⁿ⁻¹/2ⁿ + …\n"
                 "This is a geometric series with first term 1/2 and common ratio −(x − 3)/2, so for 1 < x < 5\n"
                 "f′(x) = (1/2)/(1 + (x − 3)/2) = 1/(2 + (x − 3)) = 1/(x − 1)."),
            part("C", "The second-degree Taylor polynomial for f about x = 3 is used to approximate f(3.5). Use the Lagrange error bound to "
                      "show that this approximation differs from f(3.5) by at most 1/192.",
                 ["Uses the third derivative: finds f‴(x) = 2/(x − 1)³ and its greatest absolute value on [3, 3.5], which is 1/4, at x = 3.",
                  "Writes the error bound (1/4)/3! · (0.5)³ and shows that it equals 1/192. The alternating series error bound, though it gives "
                  "the same number, is not what the question asks for."],
                 "f′(x) = (x − 1)⁻¹, so f″(x) = −(x − 1)⁻² and f‴(x) = 2(x − 1)⁻³ = 2/(x − 1)³.\n"
                 "On [3, 3.5], f‴ is positive and decreasing, so |f‴(x)| ≤ f‴(3) = 2/8 = 1/4.\n"
                 "By the Lagrange error bound, the error is at most\n(1/4)/3! · |3.5 − 3|³ = (1/24)(1/8) = 1/192."),
        ],
        "tips": ["Test the two ends one at a time and say which test you use. “It alternates” is not a reason by itself.",
                 "The error bound for a polynomial of degree 2 uses the third derivative and 3!."],
    },
    {
        "id": "bc-polar-region", "kind": "Free Response, Part A (graphing calculator required)",
        "title": "A polar curve and a circle", "minutes": 15, "skill": "polar_calculus", "calculator": True, "directions": CALC,
        "stimulus": together("Curve C",
                             words("The curves", "The figure shows the polar curve C, given by r(θ) = 3 + 2 cos(2θ), and the circle r = 3.6, for "
                                   "0 ≤ θ ≤ π/2."),
                             G.stimulus(_polar())),
        "parts": [
            part("A", "Find the area of the region in the first quadrant that is inside curve C and outside the circle.",
                 ["Finds the angle where the curves meet, θ ≈ 0.633, and uses 0 and this angle as limits.",
                  "Writes the integrand (3 + 2 cos(2θ))² − (3.6)². The square of the difference, (r − 3.6)², does not earn this point.",
                  "Gives the area, 2.385 (2.384 is accepted), with the factor 1/2."],
                 "3 + 2 cos(2θ) = 3.6 when cos(2θ) = 0.3, so θ ≈ 0.633. Curve C is outside the circle for smaller θ.\n"
                 "Area = (1/2) ∫ [(3 + 2 cos(2θ))² − (3.6)²] dθ from 0 to 0.633 ≈ 2.385."),
            part("B", "Find the value of dr/dθ at θ = π/3. What does this value say about the distance between the curve and the origin at "
                      "θ = π/3? Give a reason for your answer.",
                 ["Gives dr/dθ ≈ −3.464 (or −2√3).",
                  "Says that the curve is getting closer to the origin as θ increases, because r = 2 is positive and dr/dθ is negative at "
                  "θ = π/3. Both signs are needed."],
                 "dr/dθ = −4 sin(2θ), so at θ = π/3 dr/dθ = −4 sin(2π/3) ≈ −3.464.\n"
                 "At θ = π/3, r = 3 + 2 cos(2π/3) = 2 > 0 and dr/dθ < 0. The distance from the origin is r, so the curve is getting closer to the "
                 "origin as θ increases."),
            part("C", "Find the slope of the line tangent to curve C at θ = π/3.",
                 ["Writes dy/dx as (dy/dθ)/(dx/dθ) with x = r cos θ and y = r sin θ.",
                  "Gives 0.577 (or 1/√3)."],
                 "x = (3 + 2 cos(2θ)) cos θ and y = (3 + 2 cos(2θ)) sin θ.\n"
                 "At θ = π/3, dy/dθ = −2.000 and dx/dθ ≈ −3.464, so dy/dx = (dy/dθ)/(dx/dθ) ≈ 0.577."),
            part("D", "A particle moves along curve C so that dθ/dt = 0.8 at every time t. Find the rate at which the x-coordinate of the particle "
                      "changes with respect to time when θ = π/3.",
                 ["Uses the chain rule: dx/dt = (dx/dθ)(dθ/dt).",
                  "Gives −2.771."],
                 "dx/dt = (dx/dθ)(dθ/dt). At θ = π/3, dx/dθ ≈ −3.464, so dx/dt ≈ (−3.4641)(0.8) ≈ −2.771."),
        ],
        "tips": ["Area between polar curves is half the integral of the difference of the squares, not the square of the difference.",
                 "dr/dθ is not the slope of the curve. The slope comes from x = r cos θ and y = r sin θ."],
    },
]


# --------------------------------------------------------------------------- AP Precalculus

PRE = [
    {
        "id": "pre-function-concepts", "kind": "Function Concepts",
        "title": "A table and a cubic", "minutes": 17, "skill": "function_composition_inverses", "calculator": True,
        "directions": PRE_CALC,
        "stimulus": together("Two functions",
                             words("The functions", "The function f is decreasing for all real numbers. The table gives values of f(x) at selected "
                                   "values of x. The function g is given by g(x) = 0.5x³ − 4x² + 5x + 3."),
                             table("Selected values of f", ["x", "f(x)"], [(1, 162), (3, 54), (5, 18), (7, 6), (9, 2)])),
        "parts": [
            part("A(i)", "Let h(x) = g(f(x)). What is h(7)? If h(7) does not exist, say so.",
                 ["Gives −3, with f(7) = 6 used as the input of g. Multiplying f(7) by g(7) does not earn the point."],
                 "h(7) = g(f(7)) = g(6) = 0.5(6)³ − 4(6)² + 5(6) + 3 = 108 − 144 + 30 + 3 = −3."),
            part("A(ii)", "What is f⁻¹(18)? If it does not exist, say so.",
                 ["Gives 5. The reciprocal 1/18, or f(18), does not earn the point."],
                 "f(5) = 18, and f is decreasing, so 5 is the only input with output 18. f⁻¹(18) = 5."),
            part("B(i)", "Use your calculator to find every real zero of g, or state that g has none.",
                 ["Gives all three zeros: −0.438, 2.193 and 6.245 (6.244 is accepted). Two of the three do not earn the point."],
                 "The graph of g crosses the x-axis three times. g(x) = 0 at x ≈ −0.438, x ≈ 2.193 and x ≈ 6.245."),
            part("B(ii)", "What happens to g(x) as x decreases without bound? Write your answer as a limit.",
                 ["Writes lim (x→−∞) g(x) = −∞. The limit notation is needed: “g goes down” does not earn the point."],
                 "g is a cubic with a positive leading coefficient, so lim (x→−∞) g(x) = −∞."),
            part("C(i)", "Which kind of function fits the table for f best: linear, quadratic, exponential or logarithmic?",
                 ["Answers exponential."],
                 "An exponential function best models f."),
            part("C(ii)", "Defend your choice in part C(i). Use values from the table, and say how the outputs change as the inputs "
                          "change.",
                 ["Says that over equal-length input intervals (each of length 2) the outputs change by a constant ratio of 1/3, and shows it with "
                  "values from the table. The equal steps and the constant ratio are both needed. “It decreases fast” does not earn the point."],
                 "The input values rise in equal steps of 2. Over each step the output is multiplied by the same number: 54/162 = 18/54 = 6/18 = "
                 "2/6 = 1/3. Output values that are proportional over equal-length input intervals are a sign of an exponential function."),
        ],
        "tips": ["In g(f(7)), work from the inside: read f(7) in the table first, then put it into g.",
                 "Set the calculator window wide enough to see every zero. A cubic can have three.",
                 "A reason about a table names both the input steps and what the outputs do over those steps."],
    },
    {
        "id": "pre-exhibit-attendance", "kind": "Modeling a Non-Periodic Context",
        "title": "Attendance at a train exhibit", "minutes": 18, "skill": "exp_log_models", "calculator": True, "directions": PRE_CALC,
        "stimulus": words("Attendance at a train exhibit",
                          "A small museum opens an exhibit of model trains. The exhibit is popular at first, and then attendance falls. One week "
                          "after the opening (t = 1), attendance is 5,200 visitors per week. Five weeks after the opening (t = 5), it is 3,400 visitors "
                          "per week.\nAttendance can be modeled by the function V given by V(t) = a · bᵗ, where V(t) is the attendance, in visitors per "
                          "week, t weeks after the opening."),
        "parts": [
            part("A(i)", "Turn the two attendance figures into two equations in a and b.",
                 ["Writes both equations: ab¹ = 5200 and ab⁵ = 3400."],
                 "V(1) = 5200 gives a · b¹ = 5200.\nV(5) = 3400 gives a · b⁵ = 3400."),
            part("A(ii)", "Solve your equations for a and b. Give decimals.",
                 ["Gives a ≈ 5782.750 and b ≈ 0.899. Values that come from a rounded b (such as a = 5784.205, from 5200/0.899) do not earn the point."],
                 "Divide the second equation by the first: b⁴ = 3400/5200, so b = (3400/5200)^(1/4) ≈ 0.899.\n"
                 "a = 5200/b ≈ 5782.750, with the full value of b kept in the calculator.\nSo V(t) ≈ 5782.750(0.899)ᵗ."),
            part("B(i)", "Find the average rate of change of the attendance from t = 1 to t = 5, in visitors per week per week. Show the "
                         "computation.",
                 ["Shows (3400 − 5200)/(5 − 1) and gives −450. The quotient must be shown."],
                 "(V(5) − V(1))/(5 − 1) = (3400 − 5200)/4 = −450 visitors per week per week."),
            part("B(ii)", "What does your answer to part B(i) tell the museum about its attendance?",
                 ["Says that from t = 1 to t = 5 weeks, attendance fell by 450 visitors per week, on average, for each week that passed. The "
                  "statement needs the interval, the direction and the idea of an average."],
                 "From 1 week to 5 weeks after the opening, attendance decreased, on average, by 450 visitors per week for each week that "
                 "passed."),
            part("C(i)", "The museum plans to close the exhibit when the model predicts 1,500 visitors per week. According to the model, how "
                         "many weeks after the opening will that be? Write the equation you solve.",
                 ["Sets a · bᵗ equal to 1500 and gives t ≈ 12.704 (12.703 is accepted). The equation must be written. Accept a value that follows "
                  "from the student's own a and b."],
                 "5782.750(0.899226)ᵗ = 1500\nt = ln(1500/5782.750)/ln(0.899226) ≈ 12.704.\n"
                 "The exhibit closes about 12.704 weeks after the opening."),
            part("C(ii)", "For what values of t does it make sense to use V? Use the opening of the exhibit and your answer to part C(i) to "
                          "explain both ends of the domain.",
                 ["Says that the model should be used only from t = 0 to t ≈ 12.704, because there is no attendance to model before the exhibit opens "
                  "or after it closes. Both ends need a reason in the context."],
                 "The exhibit opens at t = 0, so there are no visitors to count before that time. It closes at t ≈ 12.704, so there are no visitors "
                 "after that time, even though the formula still gives values there. In this context the domain of V should be 0 ≤ t ≤ 12.704."),
        ],
        "tips": ["Store b in the calculator. Rounding it to 0.899 before finding a changes a by more than 1.",
                 "The average rate of change uses the two data points and has units of visitors per week per week."],
    },
    {
        "id": "pre-carousel-horse", "kind": "Modeling a Periodic Context",
        "title": "A horse on a carousel", "minutes": 17, "skill": "sinusoidal_functions", "calculator": False, "directions": PRE_NO_CALC,
        "stimulus": together("A horse on a carousel",
                             words("The horse", "A horse on a carousel moves up and down on its pole as the carousel turns. The height of its saddle above "
                                   "the platform varies between 36 inches and 52 inches. The saddle goes from its lowest height up to its greatest "
                                   "height and back to its lowest height every 6 seconds. At time t = 0 seconds, the saddle is at its lowest height.\n"
                                   "The sinusoidal function h models the height of the saddle above the platform, in inches, as a function of time t, "
                                   "in seconds."),
                             G.stimulus(_horse())),
        "parts": [
            part("A", "The figure shows two full cycles of the graph of h and its midline. Only 0 is marked on the axes. Give coordinates "
                      "(t, h(t)) that fit each of the labeled points F, G, J, K and P.",
                 ["Gives the heights in order: 36, 44, 52, 44, 36.",
                  "Gives times that fit one cycle of 6 seconds in four equal steps: 0, 1.5, 3, 4.5, 6. The same times all shifted by a whole number "
                  "of cycles do not fit here, because F is on the vertical axis."],
                 "The midline is halfway between 36 and 52, at 44. One cycle takes 6 seconds, so the points are 1.5 seconds apart.\n"
                 "F(0, 36), G(1.5, 44), J(3, 52), K(4.5, 44), P(6, 36)."),
            part("B", "Write h(t) in the form a sin(b(t + c)) + d by finding a, b, c and d.",
                 ["Gives the vertical constants: a = 8 and d = 44. Accept a = −8 if the shift in the next row fits it.",
                  "Gives the horizontal constants: b = π/3 and c = −1.5. Accept c = −1.5 plus any whole multiple of 6. Accept a = −8 with c = 1.5 (plus "
                  "any multiple of 6) if the four constants together give the graph."],
                 "a = (52 − 36)/2 = 8 and d = (52 + 36)/2 = 44.\n"
                 "The period is 6, so 2π/b = 6 and b = π/3.\n"
                 "The sine function crosses its midline going up when its input is 0. The graph of h does this at G, where t = 1.5, so c = −1.5.\n"
                 "h(t) = 8 sin((π/3)(t − 1.5)) + 44."),
            part("C(i)", "Let t₁ be the time at F and t₂ the time at G on the graph of h. Which statement about h is true for t₁ < t < t₂?\n(a) h is positive and increasing.\n(b) h is positive and decreasing.\n"
                         "(c) h is negative and increasing.\n(d) h is negative and decreasing.",
                 ["Answers (a), or “positive and increasing.”"],
                 "(a) h is positive and increasing."),
            part("C(ii)", "For t₁ < t < t₂, is the graph of h concave up or concave down? Is the rate of change of h increasing or "
                          "decreasing?",
                 ["Says that the graph is concave up and that the rate of change is increasing. Both are needed."],
                 "On (t₁, t₂) the graph of h is concave up, and the rate of change of h is increasing."),
        ],
        "tips": ["Below the midline is not the same as negative. The height is never less than 36 inches.",
                 "The sign in t + c catches many people: a shift of 1.5 to the right means c = −1.5.",
                 "Concave up and “the rate of change is increasing” go together. So do concave down and decreasing."],
    },
    {
        "id": "pre-symbolic", "kind": "Symbolic Manipulations",
        "title": "Rewriting and solving", "minutes": 18, "skill": "trig_identities", "calculator": False,
        "directions": PRE_NO_CALC + " Give exact values: an answer such as ln 2 or π/5 is left in that form.",
        "parts": [
            part("A(i)", "Let g(x) = 3 log₅ x − (1/2) log₅(16x⁴) for x > 0. Write g(x) as one logarithm with base 5 and no negative "
                         "exponents.",
                 ["Gives log₅(x/4). Accept log₅(x³/(4x²)). An answer with two logarithms or with a negative exponent does not earn the point."],
                 "g(x) = log₅(x³) − log₅((16x⁴)^(1/2)) = log₅(x³) − log₅(4x²) = log₅(x³/(4x²)) = log₅(x/4), for x > 0."),
            part("A(ii)", "Let h(x) = (1 − cos² x)(sec x)/tan x. Simplify h(x) until it contains sin x once and no other trigonometric "
                          "function.",
                 ["Gives sin x, with work that uses 1 − cos² x = sin² x. The values where the first form is undefined need not be named."],
                 "h(x) = sin² x · (1/cos x) ÷ (sin x/cos x) = sin² x · (1/cos x) · (cos x/sin x) = sin x, wherever sec x is defined and tan x is not 0."),
            part("B(i)", "Let j(x) = 2cos² x + 3cos x + 1. Find every x in the interval [0, 2π) with j(x) = 0.",
                 ["Gives x = 2π/3, x = π and x = 4π/3, and no others."],
                 "(2cos x + 1)(cos x + 1) = 0, so cos x = −1/2 or cos x = −1.\n"
                 "On [0, 2π), cos x = −1/2 at x = 2π/3 and x = 4π/3, and cos x = −1 at x = π.\nThe solutions are x = 2π/3, x = π and x = 4π/3."),
            part("B(ii)", "Let k(x) = e^(2x) − eˣ. Find every real number x with k(x) = 12.",
                 ["Gives x = ln 4 only. The equation eˣ = −3 must not produce a second answer."],
                 "e^(2x) − eˣ − 12 = 0\n(eˣ − 4)(eˣ + 3) = 0\neˣ = 4 or eˣ = −3. Since eˣ is always positive, eˣ = −3 has no solution.\nx = ln 4."),
            part("C", "Let m(x) = 4 sin(3x) + 1. Find all real numbers x for which m(x) = −1.",
                 ["Reaches sin(3x) = −1/2 and names the two angles in one turn: 3x = 7π/6 and 3x = 11π/6 (or equal angles, such as −π/6).",
                  "Gives every solution: x = 7π/18 + 2πk/3 and x = 11π/18 + 2πk/3, where k is any integer. Adding 2πk after dividing by 3 does not "
                  "earn this point."],
                 "4 sin(3x) + 1 = −1, so sin(3x) = −1/2.\n"
                 "3x = 7π/6 + 2πk or 3x = 11π/6 + 2πk, where k is any integer.\n"
                 "x = 7π/18 + 2πk/3 or x = 11π/18 + 2πk/3, where k is any integer."),
        ],
        "tips": ["The factor 1/2 in front of the logarithm acts on 16 as well as on x⁴.",
                 "Add 2πk while the angle is still 3x. Then divide everything by 3.",
                 "“In the interval [0, 2π)” asks for a short list. “All real numbers x” asks for a formula with k."],
    },
    {
        "id": "pre-lawn-sprinkler", "kind": "Modeling a Periodic Context",
        "title": "A lawn sprinkler swings", "minutes": 17, "skill": "sinusoidal_functions", "calculator": False, "directions": PRE_NO_CALC,
        "stimulus": together("A lawn sprinkler swings",
                             words("The sprinkler", "The head of a lawn sprinkler swings back and forth. Its direction is given by an angle, measured in "
                                   "degrees from a line painted on the lawn. An angle to the right of the line is positive, and an angle to the left "
                                   "is negative. The head swings between 80 degrees to the right and 40 degrees to the left. It takes 20 seconds to "
                                   "go from its farthest position on the right to its farthest position on the left and back again. At time t = 0 "
                                   "seconds, the head is at its farthest position on the right.\n"
                                   "The sinusoidal function A models the angle, in degrees, as a function of time t, in seconds."),
                             G.stimulus(_sprinkler())),
        "parts": [
            part("A", "The figure shows two full cycles of the graph of A and its midline. Only 0 is marked on the axes. Give coordinates "
                      "(t, A(t)) that fit each of the labeled points F, G, J, K and P.",
                 ["Gives the angles in order: 80, 20, −40, 20, 80.",
                  "Gives times that fit one cycle of 20 seconds in four equal steps: 0, 5, 10, 15, 20."],
                 "The midline is halfway between 80 and −40, at 20. One cycle takes 20 seconds, so the points are 5 seconds apart.\n"
                 "F(0, 80), G(5, 20), J(10, −40), K(15, 20), P(20, 80)."),
            part("B", "Write A(t) in the form a sin(b(t + c)) + d by finding a, b, c and d.",
                 ["Gives the vertical constants: a = 60 and d = 20. Accept a = −60 if the shift in the next row fits it.",
                  "Gives the horizontal constants: b = π/10 and c = 5. Accept c = 5 plus any whole multiple of 20, such as −15. Accept a = −60 with "
                  "c = −5 (plus any multiple of 20) if the four constants together give the graph."],
                 "a = (80 − (−40))/2 = 60 and d = (80 + (−40))/2 = 20.\n"
                 "The period is 20, so 2π/b = 20 and b = π/10.\n"
                 "The graph crosses its midline going up at K, where t = 15, and one cycle earlier, at t = −5. So c = 5 works.\n"
                 "A(t) = 60 sin((π/10)(t + 5)) + 20."),
            part("C(i)", "Let t₁ be the time at F and t₂ the time at G on the graph of A. Which statement about A is true for t₁ < t < t₂?\n(a) A is positive and increasing.\n(b) A is positive and decreasing.\n"
                         "(c) A is negative and increasing.\n(d) A is negative and decreasing.",
                 ["Answers (b), or “positive and decreasing.”"],
                 "(b) A is positive and decreasing."),
            part("C(ii)", "For t₁ < t < t₂, is the graph of A concave up or concave down? Is the rate of change of A increasing or "
                          "decreasing?",
                 ["Says that the graph is concave down and that the rate of change is decreasing. Both are needed. “The angle is decreasing” does not "
                  "answer the question about the rate."],
                 "On (t₁, t₂) the graph of A is concave down, and the rate of change of A is decreasing. (It starts near 0 and becomes more and more "
                 "negative.)"),
        ],
        "tips": ["The midline is the average of the greatest and least values, and one of them is negative here.",
                 "Check your formula at t = 0. It should give 80."],
    },
]


# --------------------------------------------------------------------------- AP Statistics

STAT = [
    {
        "id": "stat-bus-waits", "kind": "Multi-Focus on Practices 1 and 2",
        "title": "Waiting for the bus", "minutes": 22, "skill": "stat_experiments", "calculator": True, "directions": STATS,
        "stimulus": words("Waiting for the bus",
                          "A regional bus agency runs 40 routes. It wants to learn how long riders wait at the stop on a weekday, and whether text "
                          "alerts can shorten the wait.\n"
                          "Plan 1. The agency numbers the 40 routes, picks 4 of the numbers at random, and asks every rider who boards a bus on those "
                          "4 routes on one Tuesday how long the rider waited.\n"
                          "Plan 2. The agency puts one question in its phone app for a week: “Are you tired of waiting? Tell us how long you waited "
                          "today.” Anyone who opens the app may answer.\n"
                          "Experiment. Sixty commuters who ride the bus every weekday volunteer to take part. For four weeks, half of them will get a "
                          "text message when their bus is five minutes from the stop, and half will not. Each commuter will record the waiting time "
                          "each day, and the agency will compute the commuter's mean waiting time in minutes."),
        "parts": [
            part("A(i)", "Name the sampling method used in Plan 1.",
                 ["Names cluster sampling (the routes are the clusters). “Stratified” does not earn the point, because only 4 of the 40 routes are used, "
                  "and “simple random sample” does not, because riders are not picked one by one."],
                 "Plan 1 is a cluster random sample. The routes are the clusters: 4 routes are chosen at random and every rider on them is asked."),
            part("A(ii)", "Explain why the mean waiting time from Plan 2 is likely to be a biased estimate of the mean waiting time of all the agency's "
                          "weekday riders. Include the likely direction of the bias.",
                 ["Explains the source of the bias in context: riders choose for themselves whether to answer, or only riders who use the app can "
                  "answer, or the wording pushes toward complaints, so those who answer probably differ from riders as a whole.",
                  "Gives a direction that follows from the reason: riders with long waits are more likely to answer, so the estimate is likely to be "
                  "too high. “Too low” earns the point only with a reason that leads there, such as app users who time their arrival and wait less. "
                  "“It is biased” without a direction does not earn this point."],
                 "Riders decide for themselves whether to answer, and the question begins by asking whether they are tired of waiting. Riders who have "
                 "just had a long wait are more likely to answer than riders whose bus came quickly. The waiting times that are collected will "
                 "tend to be longer than those of riders in general, so the mean from Plan 2 is likely to be greater than the true mean waiting time "
                 "of all weekday riders."),
            part("B(i)", "For the experiment, identify the explanatory variable and the response variable, and state whether each one is categorical or "
                         "quantitative.",
                 ["Explanatory: whether the commuter gets text alerts, categorical. Response: the commuter's mean waiting time in minutes, "
                  "quantitative. All four parts are needed."],
                 "The explanatory variable is whether or not a commuter gets the text alerts. It is categorical. The response variable is the "
                 "commuter's mean waiting time, in minutes. It is quantitative."),
            part("B(ii)", "Describe a way to assign the 60 commuters at random to two groups of 30, so that another person could carry it out.",
                 ["Gives each commuter a different label (1 to 60, or names on equal slips) and uses a chance method on the labels: a random number "
                  "generator with repeats ignored, or mixing and drawing slips.",
                  "Says how the result makes the groups: the first 30 chosen get the alerts and the other 30 do not. Tossing a coin for each commuter "
                  "does not earn this point, because the groups may not have 30 each."],
                 "Number the commuters from 1 to 60. Use a random number generator to produce whole numbers from 1 to 60, ignoring repeats, until 30 "
                 "different numbers have come up. The commuters with those numbers get the text alerts. The other 30 commuters do not."),
            part("C", "Some of the volunteers ride routes with a bus every 10 minutes. The others ride routes with a bus every 30 minutes. A planner "
                      "suggests using a randomized block design. Should the blocks be formed by how often the bus runs, or by whether the commuter's phone "
                      "is older or newer than two years? Explain your choice.",
                 ["Chooses how often the bus runs, because waiting times probably differ a lot between the two kinds of route, so comparing alerts with "
                  "no alerts inside each block removes that source of variation. A reason that never links the blocks to waiting time does not earn "
                  "the point."],
                 "The blocks should be formed by how often the bus runs. Waiting times are likely to be longer and more spread out on routes with a bus "
                 "every 30 minutes than on routes with a bus every 10 minutes. If commuters are assigned at random to alerts or no alerts within each "
                 "of these blocks, this difference between routes does not hide the effect of the alerts. The age of a phone has no clear connection "
                 "with waiting time, so blocking on it would not help."),
            part("D", "Write an investigative question that the experiment could answer. It should name the quantity to be compared and the population "
                      "of interest.",
                 ["Asks about a comparison of mean waiting times with the alerts and without them.",
                  "Names the population: commuters like those who volunteered (weekday bus commuters served by this agency). A question about “the 60 "
                  "commuters” or “the sample” does not earn this point."],
                 "For weekday bus commuters like those who volunteered, is the mean waiting time at the stop shorter when they get a text alert five "
                 "minutes before the bus arrives than when they get no alert?"),
            part("E", "Suppose the mean waiting time is significantly shorter in the group that gets the alerts. The agency's director says, “This shows "
                      "that text alerts would cause shorter waits for all of our riders.” Is this conclusion justified? Explain.",
                 ["Says that the conclusion goes too far, with both halves explained: cause and effect is supported because the treatments were assigned "
                  "at random, but the result does not extend to all riders because the commuters were volunteers and not a random sample of riders."],
                 "The conclusion is only partly justified. The alerts were assigned at random, so it is reasonable to say that they caused the shorter "
                 "waits for commuters like those in the experiment. But the 60 commuters volunteered and all ride every weekday. They were not a "
                 "random sample of the agency's riders, so the result should not be extended to all riders."),
        ],
        "tips": ["Clusters: some groups, everyone in them. Strata: every group, some people from each.",
                 "Random assignment supports cause and effect. Random selection supports going from the sample to the population. A question about "
                 "conclusions often wants both.",
                 "A bias answer has three parts: who is over-represented, how they differ, and which way that moves the estimate."],
    },
    {
        "id": "stat-robot-runs", "kind": "Multi-Focus on Practices 3 and 4",
        "title": "Two sensors for a maze robot", "minutes": 23, "skill": "stat_describing", "calculator": True, "directions": STATS,
        "stimulus": together("Two sensors for a maze robot",
                             words("The runs", "A robotics club is choosing between two sensors for a robot that finds its way through a maze. The club times 20 "
                                   "runs with Sensor A and 20 runs with Sensor B. The dot plot shows the times for Sensor A. The box plot shows the times for "
                                   "Sensor B, which had no outliers. For Sensor A the mean is 25.95 seconds and the standard deviation is 4.29 seconds. For "
                                   "Sensor B the mean is 26.0 seconds and the standard deviation is 2.05 seconds."),
                             G.stimulus(G.dot_plot("Sensor A: times for 20 runs", "Time (seconds)", SENSOR_A, (20, 40, 2))),
                             G.stimulus(G.boxplot("Sensor B: times for 20 runs", "Time (seconds)", [("B", (22, 24.5, 26, 27.5, 30))], (20, 40, 2)))),
        "parts": [
            part("A", "Describe the distribution of times for Sensor A.",
                 ["Shape: skewed to the right (toward longer times), or a single peak near 24 with a long tail to the right.",
                  "Center and variability: gives a measure of each with its value, such as a median of 24.5 seconds and a range of 17 seconds, an IQR of 4.5 "
                  "seconds or a standard deviation of 4.29 seconds.",
                  "Context: says that the values are times, in seconds, of maze runs with Sensor A, and mentions the unusually long run of 38 seconds or "
                  "the gap below it."],
                 "The distribution of the times of the 20 maze runs with Sensor A is skewed to the right, with a single peak at 24 seconds. The median "
                 "time is 24.5 seconds. The times vary from 21 to 38 seconds, a range of 17 seconds, and the middle half of them span 4.5 seconds, "
                 "from 23 to 27.5. One run took 38 seconds, well apart from the next longest run at 34 seconds."),
            part("B", "Use the 1.5 × IQR rule to determine whether there are any outliers among the times for Sensor A. Show your work.",
                 ["Finds Q1 = 23, Q3 = 27.5 and the fences 23 − 1.5(4.5) = 16.25 and 27.5 + 1.5(4.5) = 34.25. One wrong quartile, carried through "
                  "correctly, still earns this point.",
                  "Concludes that 38 seconds is an outlier and that no other time is, since 34 is below 34.25 and no time is below 16.25."],
                 "Q1 = 23 and Q3 = 27.5, so IQR = 4.5 and 1.5 × IQR = 6.75.\n"
                 "Lower fence: 23 − 6.75 = 16.25. Upper fence: 27.5 + 6.75 = 34.25.\n"
                 "The run of 38 seconds is above 34.25, so it is an outlier. The next longest time, 34 seconds, is below the upper fence, and no time is "
                 "below 16.25, so there are no other outliers."),
            part("C", "Compare the center and the variability of the times for the two sensors.",
                 ["Compares the centers with a comparing word: the median for Sensor A (24.5 seconds) is less than the median for Sensor B (26 seconds). "
                  "Saying that the two means are about the same is also accepted.",
                  "Compares the variability with a comparing word: the times for Sensor A vary more (IQR 4.5 against 3, range 17 against 8, or standard "
                  "deviation 4.29 against 2.05). Quartiles read from the box plot to within about half a second are accepted. "
                  "Two lists of numbers with no comparison earn neither point."],
                 "The median time for Sensor A, 24.5 seconds, is less than the median time for Sensor B, 26 seconds, so a typical run was faster with "
                 "Sensor A. The times for Sensor A vary more than those for Sensor B: the IQR is 4.5 seconds for A and only 3 seconds for B, and the range is "
                 "17 seconds for A and 8 seconds for B."),
            part("D", "A club member says, “The two means are almost the same, so the sensors are equally fast in a typical run.” Is the mean a good "
                      "measure of a typical run for Sensor A? Explain.",
                 ["Says no, because the mean for Sensor A is pulled up by the long tail or by the outlier of 38 seconds, so the median, which is resistant, "
                  "describes a typical run better."],
                 "No. The distribution for Sensor A is skewed to the right and has an outlier at 38 seconds. These few long runs pull the mean up to 25.95 "
                 "seconds, though 12 of the 20 runs took 25 seconds or less. The median of 24.5 seconds is resistant to the long runs and is a better "
                 "measure of a typical run."),
            part("E", "A run of 31 seconds would be slow with either sensor. Use the means and standard deviations to determine for which sensor a run "
                      "of 31 seconds is more unusual. Show your work and interpret your result.",
                 ["Finds both z-scores with work shown: about 1.18 for Sensor A and about 2.44 for Sensor B.",
                  "Concludes that 31 seconds is more unusual for Sensor B, because it is about 2.44 standard deviations above the mean for B and only "
                  "about 1.18 above the mean for A."],
                 "Sensor A: z = (31 − 25.95)/4.29 ≈ 1.18. Sensor B: z = (31 − 26.0)/2.05 ≈ 2.44.\n"
                 "A run of 31 seconds is about 2.44 standard deviations above the mean for Sensor B but only about 1.18 standard deviations above the mean "
                 "for Sensor A. It is more unusual for Sensor B."),
        ],
        "tips": ["A description of a distribution covers shape, center, variability and unusual values, in context.",
                 "To compare, use “less than,” “more than” or “about the same.” Do not leave the numbers side by side for the reader.",
                 "Skewed to the right means that the long tail is on the right, not the peak."],
    },
    {
        "id": "stat-swimsuit-test", "kind": "Inference",
        "title": "Does the new suit save time?", "minutes": 22, "skill": "stat_t_tests", "calculator": True, "directions": STATS,
        "stimulus": together("Does the new suit save time?",
                             words("The study", "A swimming league has 160 swimmers who race the 500-yard freestyle. A coach chooses 10 of them at random. Each "
                                   "swimmer swims the race twice, a week apart, once in the old suit and once in the new suit. A coin toss decides which suit "
                                   "each swimmer wears first. The table gives the times in seconds and the difference, old minus new. The coach wants to "
                                   "know whether there is convincing evidence, at the α = 0.05 level, that the league's swimmers are faster, on average, in "
                                   "the new suit."),
                             table("Times (s) for 10 swimmers", ["Swimmer", "Old", "New", "Diff."],
                                   [(i + 1, a, b, _signed(a - b)) for i, (a, b) in enumerate(zip(OLD_SUIT, NEW_SUIT))]),
                             G.stimulus(G.dot_plot("Difference in time, old minus new", "Difference (seconds)",
                                                   [a - b for a, b in zip(OLD_SUIT, NEW_SUIT)], (-4, 12, 2)))),
        "parts": [
            part("A", "Explain why the data should be analyzed as matched pairs and not as two independent samples.",
                 ["Says that the two times in each pair come from the same swimmer, so the old-suit and new-suit times are not independent. “There are 10 "
                  "in each group” does not earn the point."],
                 "Each swimmer swam in both suits, so every old-suit time is paired with a new-suit time from the same person. A fast swimmer is fast in "
                 "both suits, so the two sets of times are not independent."),
            part("B", "Name the procedure for an appropriate hypothesis test. State the hypotheses and define the parameter.",
                 ["Names a one-sample t-test for a mean difference (a paired t-test). A two-sample t-test or a z-test does not earn the point.",
                  "States H₀: μ = 0 and Hₐ: μ > 0 for the mean of the differences old minus new (or Hₐ: μ < 0 if the differences are said to be new minus "
                  "old).",
                  "Defines μ as the mean difference in time, old minus new, for all 160 swimmers in the league. A definition about the 10 swimmers does "
                  "not earn the point."],
                 "A paired t-test: a one-sample t-test for a population mean difference.\n"
                 "Let μ be the mean difference in 500-yard time (old suit minus new suit), in seconds, for all the swimmers in the league who race "
                 "this event.\nH₀: μ = 0\nHₐ: μ > 0"),
            part("C", "Check the conditions for inference and carry out the test. Give the test statistic, the degrees of freedom and the p-value.",
                 ["Randomness: the 10 swimmers were chosen at random from the league, and 10 is not more than 10% of 160. “Random: yes” does not earn the "
                  "point.",
                  "Shape: the sample is small, and the dot plot of the differences shows no strong skewness and no outliers, so a t-test is reasonable. The "
                  "comment must be about the differences.",
                  "Gives t ≈ 3.85 with 9 degrees of freedom and a p-value of about 0.002."],
                 "Random: the swimmers were a random sample from the league, and the order of the suits was decided by chance. The sample of 10 is less than "
                 "10% of the 160 swimmers.\n"
                 "Shape: n = 10 is small, but the dot plot of the 10 differences shows no strong skewness and no outliers, so it is reasonable to use a "
                 "t-distribution.\n"
                 "The mean of the differences is 4.6 seconds and their standard deviation is about 3.777 seconds.\n"
                 "t = (4.6 − 0)/(3.777/√10) ≈ 3.85 with df = 10 − 1 = 9. The p-value is P(t ≥ 3.85) ≈ 0.002."),
            part("D", "What conclusion should the coach reach? Justify your answer.",
                 ["Compares the p-value with α = 0.05 and rejects H₀.",
                  "Concludes in context that there is convincing evidence that the mean time of the league's swimmers is less in the new suit. “This proves "
                  "that the new suit is faster” does not earn the point."],
                 "Because the p-value of about 0.002 is less than α = 0.05, we reject H₀. There is convincing evidence that, for all swimmers in the league "
                 "who race this event, the mean 500-yard time is less in the new suit than in the old suit."),
            part("E", "Given your conclusion in part D, which type of error could the coach have made, Type I or Type II? Describe a consequence of that "
                      "error in this context.",
                 ["Names a Type I error with a consequence that fits: the league pays for new suits that do not lower the mean time. If the student's "
                  "conclusion in part D was “fail to reject,” a Type II error with a fitting consequence is accepted."],
                 "The coach could have made a Type I error, because H₀ was rejected. That would mean that the new suit does not lower the mean time, but the "
                 "coach concluded that it does. The league might spend money on new suits that give no advantage."),
        ],
        "tips": ["With pairs, everything after the first line is about one list: the differences. That includes the graph you check.",
                 "Tie the direction of Hₐ to the order of subtraction. Old minus new is positive when the new suit is faster.",
                 "A conclusion has three parts: the comparison with α, the decision, and a sentence in context about the population."],
    },
    {
        "id": "stat-lemonade-stand", "kind": "Multi-Focus on Practices 2, 3, and 4",
        "title": "Lemonade at the market", "minutes": 23, "skill": "stat_regression", "calculator": True, "directions": STATS,
        "stimulus": words("Lemonade at the market",
                          "A food truck sells lemonade at an outdoor market. For 24 market days last summer, the owner recorded the day's high "
                          "temperature x, in degrees Fahrenheit, and the number of cups of lemonade sold, y. The high temperatures were between 68 and 96 "
                          "degrees. A scatterplot of the data shows a linear pattern. The least-squares regression line is ŷ = −62 + 2.4x, and the "
                          "coefficient of determination is r² = 0.71."),
        "parts": [
            part("A(i)", "Interpret the slope of the regression line in context.",
                 ["Says that for each increase of 1 degree Fahrenheit in the high temperature, the predicted number of cups sold increases by 2.4. "
                  "“Predicted,” “estimated” or “on average” is needed."],
                 "For each increase of 1 degree Fahrenheit in the day's high temperature, the predicted number of cups of lemonade sold increases by 2.4."),
            part("A(ii)", "Interpret the coefficient of determination in context.",
                 ["Says that about 71% of the variation in the number of cups sold is explained by the linear relationship with the high temperature. “71% of "
                  "the points are on the line” does not earn the point."],
                 "About 71% of the variation in the number of cups of lemonade sold is explained by the linear relationship between cups sold and the day's "
                 "high temperature."),
            part("B", "On one of the 24 days the high temperature was 85 degrees and the truck sold 131 cups. Calculate the residual for this day, and "
                      "explain what it says about the prediction.",
                 ["Finds the predicted value, −62 + 2.4(85) = 142 cups, with work shown.",
                  "Gives the residual, 131 − 142 = −11, and says that the line predicted 11 cups more than the truck sold."],
                 "Predicted: ŷ = −62 + 2.4(85) = 142 cups.\nResidual = actual − predicted = 131 − 142 = −11.\n"
                 "On this day the truck sold 11 fewer cups than the regression line predicts, so the line overestimated the sales."),
            part("C", "Over the summer, 35% of lemonade orders included mint. Suppose 6 orders are selected at random, and each one includes mint with "
                      "probability 0.35, independently of the others. Find the probability that at least 2 of the 6 orders include mint. Show your work.",
                 ["Names the binomial distribution with n = 6 and p = 0.35 and the event X ≥ 2, or writes 1 − [(0.65)⁶ + 6(0.35)(0.65)⁵]. Calculator syntax "
                  "alone, with no labels for its numbers, does not earn this point.",
                  "Gives 0.681 (0.68 is accepted)."],
                 "Let X be the number of the 6 orders that include mint. X has a binomial distribution with n = 6 and p = 0.35.\n"
                 "P(X ≥ 2) = 1 − P(X = 0) − P(X = 1) = 1 − (0.65)⁶ − 6(0.35)(0.65)⁵ ≈ 1 − 0.0754 − 0.2437 ≈ 0.681."),
            part("D", "The owner takes a random sample of 150 receipts from the 4,200 receipts of the summer. In the sample, 60 customers paid in cash. "
                      "Construct and interpret a 95% confidence interval for the proportion of all the summer's receipts that were paid in cash.",
                 ["Names a one-sample z-interval for a proportion and checks its conditions with numbers: a random sample, 150 is less than 10% of 4,200, and "
                  "the 60 cash and 90 other receipts are both at least 10.",
                  "Gives the interval (0.322, 0.478). Endpoints rounded to two places, 0.32 and 0.48, are accepted if the formula is shown.",
                  "Interprets it with the confidence level, both endpoints and the population: we are 95% confident that the interval from 0.322 to 0.478 "
                  "captures the proportion of all the summer's receipts paid in cash. “There is a "
                  "95% probability that the proportion is in the interval” does not earn the point."],
                 "Use a one-sample z-interval for a population proportion. The receipts are a random sample, 150 is less than 10% of 4,200, and there are 60 "
                 "cash receipts and 90 others, both at least 10.\n"
                 "The sample proportion is 60/150 = 0.40. The interval is 0.40 ± 1.96√(0.40(0.60)/150) = 0.40 ± 0.078, or (0.322, 0.478).\n"
                 "We are 95% confident that the interval from 0.322 to 0.478 captures the proportion of all the summer's receipts that were paid in cash."),
            part("E", "The owner believes that half of all the summer's receipts were paid in cash. Based on your interval in part D, is there convincing "
                      "evidence against this belief? Explain.",
                 ["Says yes, because 0.5 is not in the interval (every value in it is below 0.5). Accept an answer that follows from the student's own "
                  "interval."],
                 "Yes. All the values in the interval from 0.322 to 0.478 are less than 0.5. Since 0.5 is not a plausible value for the proportion, there is "
                 "convincing evidence that the proportion of all the summer's receipts paid in cash is not one half."),
        ],
        "tips": ["A residual is actual minus predicted. A negative residual means that the line guessed too high.",
                 "“95% confident” describes the interval. It is not the probability that one proportion lies in one interval."],
    },
    {
        "id": "stat-library-formats", "kind": "Inference",
        "title": "Age and favorite format", "minutes": 23, "skill": "stat_chi_square", "calculator": True, "directions": STATS,
        "stimulus": together("Age and favorite format",
                             words("The survey", "A county library has about 26,000 adult members. It takes a simple random sample of 300 of them and asks each "
                                   "one which format the member uses most: print, e-book or audiobook. The table shows the results by age group. The library "
                                   "wants to know whether there is convincing evidence, at the α = 0.05 level, of an association between age group and "
                                   "format."),
                             table("Members in the sample, by age and format", ["Age", "Print", "E-book", "Audio"],
                                   [(k, *v) for k, v in FORMATS.items()])),
        "parts": [
            part("A", "Identify the two variables, and state whether each one is categorical or quantitative as it is recorded here.",
                 ["Names age group and format, and says that both are categorical. Calling age quantitative does not earn the point, because it is "
                  "recorded in groups."],
                 "The variables are the member's age group and the format the member uses most. Both are categorical, since age is recorded only as one of "
                 "three groups."),
            part("B", "Name the procedure for an appropriate hypothesis test and state the hypotheses.",
                 ["Names a chi-square test for independence (or association). “Homogeneity” does not earn the point, because there is one sample, not a "
                  "separate sample from each age group.",
                  "States H₀: there is no association between age group and format, and Hₐ: there is an association.",
                  "Refers the hypotheses to all adult members of the library, not to the 300 in the sample."],
                 "A chi-square test for independence.\n"
                 "H₀: Among all adult members of the library, age group and the format used most are not associated (they are independent).\n"
                 "Hₐ: Among all adult members of the library, age group and the format used most are associated."),
            part("C", "Find the expected count for members aged 60 or over who use audiobooks most. Show your work.",
                 ["Shows 75 × 74/300 and gives 18.5."],
                 "Expected count = (row total × column total)/(table total) = (75 × 74)/300 = 18.5."),
            part("D", "Check the conditions for the test. Give the test statistic, the degrees of freedom and the p-value.",
                 ["Checks both conditions: a random sample (300 is less than 10% of 26,000), and every expected count is at least 5, with the smallest, 18.5, "
                  "named or all nine listed. Observed counts do not serve for this point.",
                  "Gives χ² ≈ 6.17 with 4 degrees of freedom.",
                  "Gives a p-value of about 0.187."],
                 "The members are a simple random sample, and 300 is less than 10% of 26,000. The expected counts are 42.3, 25.5 and 22.2 for members under 30; "
                 "63.45, 38.25 and 33.3 for ages 30 to 59; and 35.25, 21.25 and 18.5 for ages 60 or over. All are at least 5.\n"
                 "χ² = ∑ (observed − expected)²/expected ≈ 6.17 with df = (3 − 1)(3 − 1) = 4.\nThe p-value is P(χ² ≥ 6.17) ≈ 0.187."),
            part("E", "What conclusion should the library reach? Justify your answer.",
                 ["Compares the p-value with α = 0.05 and fails to reject H₀.",
                  "Concludes in context that there is not convincing evidence of an association between age group and format among all adult members. “There is "
                  "no association” or “we accept H₀” does not earn the point."],
                 "Because the p-value of about 0.187 is greater than α = 0.05, we fail to reject H₀. There is not convincing evidence of an association between "
                 "age group and the format used most among all adult members of the library."),
        ],
        "tips": ["One sample sorted by two variables calls for independence. Separate samples from each group call for homogeneity.",
                 "The condition is about the expected counts, so you have to find them, or at least the smallest one.",
                 "A large p-value does not show that H₀ is true. Write “not convincing evidence,” never “no association.”"],
    },
]

ITEMS = {"apcalcab": AB, "apcalcbc": BC, "apprecalc": PRE, "apstats": STAT}
