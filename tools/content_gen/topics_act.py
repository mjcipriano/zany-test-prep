"""Questions for the topics of ACT's math categories that the shared math modules leave out.

The list is Table 1.9 of the "Design Framework for the ACT Enhancements" (content/coverage/act-math.json).
The families are in math_act.py; the graphs of data and the questions on samples are those of the
Statistics and SAT modules. ``topics.py`` finds this module by its name.
"""
from __future__ import annotations

from . import gaps_gen, math_act as a, stats_figures as s

_ALL = {"easy": 8, "medium": 8, "hard": 8}
_FEW = {"easy": 5, "medium": 5, "hard": 5}

COURSE = {"act": [
    ("number_properties", a.rn_irrational, _ALL),
    ("angles_polygons", a.ge_congruent, _ALL),
    ("angles_polygons", a.ge_reasoning, {"easy": 6, "medium": 5, "hard": 8}),
    ("angles_polygons", a.ge_construct, {"easy": 4, "medium": 4, "hard": 4}),
    ("coordinate_geometry", a.cg_conics, _ALL),
    ("quadratics", a.q_inequality, _ALL),
    ("functions", a.fn_domain_inverse, _ALL),
    ("data_analysis", a.md_model, _ALL),
    ("data_analysis", s.sf_histogram, _FEW),
    ("data_analysis", s.sf_boxplot, _FEW),
    ("statistics", s.sf_dotplot, {"easy": 5, "medium": 5}),
    ("statistics", s.sf_normal, _FEW),
    ("statistics", s.sf_simulation, _FEW),
    ("statistics", gaps_gen.si_margin, {"easy": 5, "medium": 5}),
    ("statistics", gaps_gen.si_estimate, _FEW),
    ("statistics", gaps_gen.si_generalize, {"easy": 5}),
]}

SCREENS = {
    "number_properties": [
        ("Rational or irrational", "A rational number can be written as a fraction of two integers. Its decimal ends or repeats. √n is irrational when n is a whole number that is not a square, and so is π.",
         ["√49 = 7 and √(4/9) = 2/3 are rational: simplify a root before you decide.", "Rational + irrational is irrational. Rational (not 0) times irrational is irrational too.", "Two irrational numbers can add or multiply to a rational one: √2 · √8 = √16 = 4.", "To place √55 on the number line, find the squares around it: 49 < 55 < 64, so it lies between 7 and 8."])],
    "angles_polygons": [
        ("Congruent triangles", "Congruent triangles have the same size and shape. Three pairs of equal parts can prove it, if they are the right three.",
         ["SSS: three sides. SAS: two sides and the angle between them.", "ASA and AAS: two angles and a side.", "Not enough: three angles, or two sides and an angle that is not between them.", "The order of the letters shows what matches: in ABC and DEF, side AB matches side DE."]),
        ("Proving and disproving", "One counterexample proves a statement false. It meets the condition and breaks the conclusion.",
         ["From “If P, then Q” it follows that if Q is false, P is false.", "It does not follow that if Q is true, P is true: a rectangle need not be a square.", "Compass marks with the same radius make equal lengths. That is why a construction works.", "Points at equal distances from A and B lie on the perpendicular bisector of AB."])],
    "coordinate_geometry": [
        ("Ellipses, parabolas, hyperbolas", "Look at the squared letters. Only one squared: a parabola. Both squared with the same coefficient: a circle. Same sign, different coefficients: an ellipse. Opposite signs: a hyperbola.",
         ["(x − h)²/a² + (y − k)²/b² = 1 is an ellipse with center (h, k). It reaches a units left and right and b units up and down.", "y = c(x − h)² + k is a parabola with vertex (h, k).", "x²/a² − y²/b² = 1 is a hyperbola. Far out it comes close to the lines y = ±(b/a)x."])],
    "quadratics": [
        ("Quadratic inequalities", "Find where the expression is 0. These values cut the number line into parts, and the sign stays the same within each part.",
         ["(x − 2)(x − 5) < 0 between the zeros: 2 < x < 5.", "(x − 2)(x − 5) > 0 outside them: x < 2 or x > 5.", "Not sure which? Test one number: at x = 3 the product is 1 · (−2) = −2.", "With ≤ or ≥ the zeros themselves are solutions."])],
    "functions": [
        ("Inverses, domains, asymptotes", "The inverse undoes the function: if f(3) = 10, then f⁻¹(10) = 3. Write y = f(x), solve for x, and rename.",
         ["f⁻¹(x) is not 1/f(x).", "Under a square root the number must be 0 or more. On the bottom of a fraction it must not be 0.", "Vertical asymptote: the bottom is 0 and the top is not.", "Horizontal asymptote of (6x + 1)/(2x − 5): for large x it is close to 6x/2x = 3."])],
    "data_analysis": [
        ("Graphs of data, and models", "In a histogram, each bar shows how many values fall into its interval. A box plot marks the least value, the first quartile Q1, the median, the third quartile Q3, and the greatest value. A model is an equation that stands for a real situation. Ask where it makes sense and how well it fits.",
         ["Histogram: to count the values of at least 60, add the bars from 60 on.", "Box plot: each of the four parts holds about a quarter of the values. The interquartile range is Q3 − Q1, the length of the box.", "A time or an amount below 0 makes no sense, so a model can hold only for some x.", "Compare a model with every row of the table, not only the first.", "Errors all the same size: change the constant. Errors that grow with x: change the coefficient of x."])],
    "statistics": [
        ("From a sample to everyone", "A random sample stands for the whole group it was drawn from. Its result is an estimate, and the margin of error says how far off it may well be.",
         ["42% with a margin of 3 points: between 39% and 45% is believable.", "A larger random sample has a smaller margin of error.", "People who chose to answer are not a random sample.", "In a normal distribution about 68% of the values lie within 1 standard deviation of the mean, and about 95% within 2.", "Is a result surprising? Simulate chance many times and count how often it does as well."])],
}
