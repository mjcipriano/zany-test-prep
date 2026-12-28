"""The SAT suite's math cards (tools/content_gen/teaching_suite.py): their numbers worked out again, and which
test gets which screen."""
from __future__ import annotations

import math
import statistics
import unittest
from fractions import Fraction as F

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import exam_plans, hard_lessons, teaching_psat, teaching_suite as ts

SUITE = ("sat", "psat", "psat89")
sq = math.sqrt
near = lambda a, b, room=1e-9: abs(a - b) <= room
roots = lambda a, b, c: sorted([(-b - sq(b * b - 4 * a * c)) / (2 * a), (-b + sq(b * b - 4 * a * c)) / (2 * a)])
same = lambda f, g: all(near(f(x), g(x), 1e-6) for x in (-3.5, -1.25, 0.5, 2.25, 6))
deg = math.radians

# (skill, title of the screen) -> what its example claims
CLAIMS = {
    ("linear_equations", "Undo it in reverse order"): lambda: [5 * 5 - 7 == 18, 2 * 5 + 8 == 18],
    ("linear_equations", "Slope and y-intercept"): lambda: [F(13 - 5, 6 - 2) == 2, 2 * 2 + 1 == 5, 2 * 6 + 1 == 13],
    ("linear_equations", "What the numbers mean"): lambda: [35 + 12 * 3 == 71],
    ("linear_equations", "Lines in the form Ax + By = C"): lambda: [3 * 8 == 24, 4 * 6 == 24, same(lambda x: 3 * x + 4 * (-.75 * x + 6), lambda x: 24), F(-3, 4) * F(4, 3) == -1],
    ("linear_equations", "None, one or infinitely many solutions"): lambda: [same(lambda x: 2 * (3 * x + 4), lambda x: 6 * x + 8)],
    ("linear_equations", "Look for the short way"): lambda: [12 * ((15 - 6) / 4) + 18 == 45],
    ("linear_equations", "An unknown constant"): lambda: [F(6, 3) == 2, same(lambda x: -6 * x + 3 * (2 * x + 4), lambda x: 12)],
    ("linear_inequalities", "Solve it like an equation, with one extra rule"): lambda: [all((-2 * x + 1 < 9) == (x > -4) for x in range(-20, 20))],
    ("linear_inequalities", "From words to signs"): lambda: [max(n for n in range(50) if 8 + 6 * n <= 50) == 7],
    ("linear_inequalities", "Test a point"): lambda: [5 < 3 * 2 + 1, not 7 < 3 * 2 + 1],
    ("linear_inequalities", "The shaded region"): lambda: [2 * 0 - 3 == -3, 0 >= -3],
    ("linear_inequalities", "Two conditions at once"): lambda: [min(t for t in range(20) for b in range(20) if t + b <= 10 and 8 * t + 4 * b >= 60) == 5, 5 * 8 + 5 * 4 == 60],
    ("linear_inequalities", "Find a constant from the points"): lambda: [[y - 2 * x for x, y in ((1, 4), (2, 9), (3, 8))] == [2, 5, 2], min(k for k in range(-20, 20) if all(y < 2 * x + k for x, y in ((1, 4), (2, 9), (3, 8)))) == 6],
    ("systems_of_equations", "One pair for both equations"): lambda: [2 * 3 - 1 == 5, 3 * 3 + 5 == 14],
    ("systems_of_equations", "Eliminate a letter"): lambda: [2 * 2 + 3 * 4 == 16, 5 * 2 - 4 == 6, 15 + 2 == 17, 16 + 18 == 34],
    ("systems_of_equations", "From a story to two equations"): lambda: [22 + 18 == 40, 10 * 22 + 5 * 18 == 310, 310 - 5 * 40 == 110],
    ("systems_of_equations", "Read the graph"): lambda: [30 + 2 * 10 == 5 * 10 == 50, 5 * 4 == 20, 30 + 2 * 4 == 38],
    ("systems_of_equations", "When the lines never cross"): lambda: [2 * 6 == 12],
    ("systems_of_equations", "Ask for x + y"): lambda: [17 + 13 == 30, 3 * 5 + 2 * 1 == 17, 2 * 5 + 3 * 1 == 13],
    ("systems_of_equations", "A constant that leaves no solution"): lambda: [3 * 10 - 5 * 6 == 0, 2 * 8 != 5],
    ("functions", "Put a number in"): lambda: [(-3) ** 2 - 4 * -3 + 1 == 9 + 12 + 1 == 22],
    ("functions", "From the output back to the input"): lambda: [4 * 4 - 5 == 11],
    ("functions", "Points on the graph"): lambda: [3 * 0 - 12 == -12, 3 * 4 - 12 == 0],
    ("functions", "Average rate of change"): lambda: [F(16 - 1, 4 - 1) == 5],
    ("functions", "Moved graphs and functions in a row"): lambda: [2 * 3 ** 2 + 1 == 19, (2 * 3 + 1) ** 2 == 49],
    ("functions", "Find the constants of a rule"): lambda: [2 * 1 + 3 == 5, 2 * 9 + 3 == 21, 2 * 4 + 3 == 11],
    ("functions", "A moved graph, step by step"): lambda: [3 + 1 == 4, 7 - 5 == 2],
    ("quadratics", "Solve by factoring"): lambda: [roots(1, 3, -10) == [-5, 2]],
    ("quadratics", "When it does not factor"): lambda: [near(roots(1, -6, 4)[1], 3 + sq(5)), near(roots(1, -6, 4)[0], 3 - sq(5))],
    ("quadratics", "How many solutions?"): lambda: [16 - 20 == -4],
    ("quadratics", "Three forms, three things to see"): lambda: [same(lambda x: (x - 1) * (x - 5), lambda x: (x - 3) ** 2 - 4), same(lambda x: (x - 1) * (x - 5), lambda x: x * x - 6 * x + 5)],
    ("quadratics", "The vertex, and what it means"): lambda: [F(-20, 2 * -5) == 2, -5 * 4 + 20 * 2 + 1 == 21],
    ("quadratics", "Exactly one solution"): lambda: [4 ** 2 - 4 * (5 - 1) == 0],
    ("quadratics", "Sum and product without solving"): lambda: [near(sum(roots(2, -14, 9)), 7), near(math.prod(roots(2, -14, 9)), 4.5)],
    ("exponents_radicals", "Three rules for one base"): lambda: [2 ** 7 == 128, 2 ** 3 == 8, (2 ** 3) ** 2 == 2 ** 6 == 64],
    ("exponents_radicals", "Zero and negative exponents"): lambda: [F(2 ** 3, 2 ** 5) == F(1, 4)],
    ("exponents_radicals", "Roots are powers too"): lambda: [near(8 ** (2 / 3), 4), near(sq(7) * 7, 7 ** 1.5)],
    ("exponents_radicals", "Simplify a square root"): lambda: [near(sq(72), 6 * sq(2)), near(6 * sq(2) + 3 * sq(2), 9 * sq(2)), sq(9) + sq(16) == 7, sq(25) == 5],
    ("exponents_radicals", "Find an exponent"): lambda: [2 ** 5 == 32, 4 + 1 == 5],
    ("exponents_radicals", "One base for everything"): lambda: [4 ** 6 == 8 ** 4 == 4096],
    ("exponents_radicals", "Several roots in one expression"): lambda: [F(1, 2) + F(2, 3) == F(7, 6), near(sq(64), 8), near(64 ** (2 / 3), 16), 8 * 16 == 128 == 2 ** 7],
    ("polynomials", "Add, subtract, multiply"): lambda: [same(lambda x: (2 * x + 3) * (x - 5), lambda x: 2 * x * x - 7 * x - 15), same(lambda x: (4 * x * x + x) - (x * x - 3 * x), lambda x: 3 * x * x + 4 * x)],
    ("polynomials", "Factor: common factor first"): lambda: [same(lambda x: 6 * x ** 3 + 15 * x * x, lambda x: 3 * x * x * (2 * x + 5))],
    ("polynomials", "Two patterns to know"): lambda: [same(lambda x: 9 * x * x - 25, lambda x: (3 * x + 5) * (3 * x - 5)), same(lambda x: x * x - x - 12, lambda x: (x - 4) * (x + 3))],
    ("polynomials", "Factors, zeros and the graph"): lambda: [2 * -1 * -4 == 8],
    ("polynomials", "Match the coefficients"): lambda: [same(lambda x: (4 * x + 3) * (2 * x - 5), lambda x: 8 * x * x - 14 * x - 15)],
    ("polynomials", "Factor when x² has a number in front"): lambda: [15 * -8 == -120, 15 - 8 == 7, same(lambda x: (3 * x - 4) * (2 * x + 5), lambda x: 6 * x * x + 7 * x - 20)],
    ("polynomials", "The graph of a simple rational function"): lambda: [3 / (5 - 2) + 1 == 2, 3 / (0 - 2) + 1 == -0.5],
    ("ratios_percentages_units", "Percent of a number"): lambda: [near(0.35 * 80, 28), F(28, 80) == F(35, 100)],
    ("ratios_percentages_units", "Percent change as a factor"): lambda: [near(60 * .8, 48), near(48 * 1.05, 50.4)],
    ("ratios_percentages_units", "Back to the old value"): lambda: [100 / 1.25 == 80, 100 * .75 == 75],
    ("ratios_percentages_units", "Ratios"): lambda: [40 / 8 == 5, 3 * 5 == 15, 5 * 5 == 25],
    ("ratios_percentages_units", "Units"): lambda: [36 * 1000 / 3600 == 10, 2 * 3 == 6],
    ("ratios_percentages_units", "Several changes in a row"): lambda: [near(1.2 * .8, .96), near(48 / .96, 50)],
    ("ratios_percentages_units", "Convert two units"): lambda: [60 * 5280 == 316800, 316800 / 3600 == 88],
    ("proportions", "Two equal ratios"): lambda: [7.5 / 3 * 8 == 20, 7.5 * 8 == 60],
    ("proportions", "The amount for one"): lambda: [6 / 5 == 1.2, near(8 * 1.2, 9.6)],
    ("proportions", "y = kx"): lambda: [12 / 8 == 1.5, 1.5 * 24 == 36 == 3 * 12],
    ("proportions", "Scale drawings"): lambda: [3.5 * 8 == 28, 20 / 8 == 2.5],
    ("proportions", "Chain two rates"): lambda: [600 * 2 / 15 == 80, near(80 * .12, 9.6)],
    ("proportions", "Work with total amounts"): lambda: [4 * 6 == 24, 24 / 3 == 8],
    ("data_analysis", "Look before you compute"): lambda: [12 * 1000 == 12000],
    ("data_analysis", "Difference, total, mean"): lambda: [10 + 20 + 30 + 20 == 80, 80 / 4 == 20],
    ("data_analysis", "Greatest change or greatest percent change"): lambda: [F(10, 50) == F(20, 100), F(5, 10) == F(50, 100)],
    ("data_analysis", "A graph that tells a story"): lambda: [8 + 4 == 12, 20 + 10 + 10 == 40, F(12, 40) * 60 == 18],
    ("data_analysis", "Plan the steps"): lambda: [F(10, 40) * 100 == 25, F(15, 50) * 100 == 30],
    ("data_analysis", "Means of groups"): lambda: [12 * 80 == 960, 18 * 90 == 1620, (960 + 1620) / 30 == 86],
    ("statistics", "Mean, median, range"): lambda: [sum([3, 5, 5, 8, 14]) == 35, statistics.median([3, 5, 5, 8, 14]) == 5, 14 - 3 == 11],
    ("statistics", "Work back from the mean"): lambda: [8 + 9 + 11 + 12 == 40, 50 - 40 == 10],
    ("statistics", "Read the display"): lambda: [4 + 6 + 15 == 25, statistics.median([1] * 4 + [2] * 3 + [5] * 3) == 2],
    ("statistics", "One far value"): lambda: [statistics.mean([2, 3, 4, 5, 6]) == 4, statistics.mean([2, 3, 4, 5, 36]) == 10, statistics.median([2, 3, 4, 5, 36]) == 4],
    ("statistics", "Standard deviation"): lambda: [statistics.mean([9, 10, 11]) == statistics.mean([0, 10, 20]) == 10, statistics.pstdev([9, 10, 11]) < statistics.pstdev([0, 10, 20])],
    ("statistics", "What changes, what stays?"): lambda: [statistics.mean([2, 4, 9]) == 5, statistics.mean([2, 4, 15]) == 7, 15 - 2 == 13, statistics.mean([7, 9, 14]) == 10, 14 - 7 == 7],
    ("statistics", "Values you do not know"): lambda: [max(e for a in range(1, 7) for b in range(a + 1, 7) for d in range(8, 40) for e in [40 - a - b - 7 - d] if e > d) == 22],
    ("probability", "Favorable over total"): lambda: [3 + 5 + 2 == 10],
    ("probability", "Only within a group"): lambda: [F(12, 30) == F(2, 5), F(12, 80) == F(3, 20)],
    ("probability", "From a probability to a number"): lambda: [near(.02 * 450, 9), 7 / F(1, 4) == 28],
    ("probability", "Two things in a row"): lambda: [F(3, 8) * F(2, 7) == F(6, 56) == F(3, 28)],
    ("probability", "Areas as probabilities"): lambda: [F(4 * 5, 100) == F(1, 5)],
    ("probability", "An unknown number of things"): lambda: [F(6 + 3, 15 + 3) == F(1, 2)],
    ("probability", "Find the group, then count"): lambda: [200 * .6 == 120, 120 * .25 == 30, 80 * .5 == 40, F(30, 70) == F(3, 7)],
    ("area_volume", "Pick the formula"): lambda: [6 * 8 / 2 == 24, 5 ** 2 == 25],
    ("area_volume", "Solids"): lambda: [9 * 5 == 45, 45 / 3 == 15, 2 * 3 * 4 == 24, 2 * (2 * 3 + 2 * 4 + 3 * 4) == 52],
    ("area_volume", "Take it apart"): lambda: [80 - 12 == 68],
    ("area_volume", "Work back to a length"): lambda: [3 ** 2 * 8 == 72],
    ("area_volume", "Scale factor"): lambda: [3 ** 2 == 9, 3 ** 3 == 27],
    ("area_volume", "From one measure to another"): lambda: [6 * 25 == 150, 5 ** 3 == 125],
    ("area_volume", "Scale factor backward"): lambda: [F(54, 16) == F(27, 8) == F(3, 2) ** 3, 6 * F(3, 2) == 9],
    ("circles", "Around it and inside it"): lambda: [2 * 6 == 12, 6 ** 2 == 36],
    ("circles", "Arcs and sectors"): lambda: [F(60, 360) == F(1, 6), 12 / 6 == 2, 36 / 6 == 6, near(6 * math.pi / 3, 2 * math.pi)],
    ("circles", "Angles and tangents"): lambda: [12 ** 2 + 5 ** 2 == 169 == 13 ** 2],
    ("circles", "The equation of a circle"): lambda: [(6 - 3) ** 2 + (3 + 1) ** 2 == 25],
    ("circles", "Find the center"): lambda: [12 + 9 + 4 == 25, same(lambda x: x * x - 6 * x + 9, lambda x: (x - 3) ** 2)],
    ("circles", "A circle in the xy-plane"): lambda: [((1 + 7) / 2, (2 + 10) / 2) == (4, 6), (7 - 4) ** 2 + (10 - 6) ** 2 == 25],
    ("circles", "Chords, arcs and right angles"): lambda: [10 ** 2 - 8 ** 2 == 36],
    ("right_triangles", "The Pythagorean theorem"): lambda: [36 + 64 == 100, 169 - 25 == 144],
    ("right_triangles", "Find the hidden right triangle"): lambda: [169 - 25 == 144, 10 * 12 / 2 == 60],
    ("right_triangles", "Two special triangles"): lambda: [near(sq(64 - 16), 4 * sq(3))],
    ("right_triangles", "Similar triangles"): lambda: [25 / 10 == 2.5, 6 * 2.5 == 15, 8 * 2.5 == 20],
    ("right_triangles", "Two triangles, one side"): lambda: [sq(169 - 144) == 5, sq(400 - 144) == 16, 21 * 12 / 2 == 126],
    ("right_triangles", "From an area or a perimeter"): lambda: [5 ** 2 + 12 ** 2 == 169, roots(1, 7, -60) == [-12, 5], 5 * 12 / 2 == 30],
    ("trigonometry", "Sine, cosine, tangent"): lambda: [25 + 144 == 169],
    ("trigonometry", "Find a side"): lambda: [F(3, 5) * 20 == 12, sq(400 - 144) == 16],
    ("trigonometry", "From one ratio to the others"): lambda: [sq(625 - 49) == 24],
    ("trigonometry", "Two facts that save work"): lambda: [near(math.sin(deg(20)), math.cos(deg(70))), 2 * 25 + 25 + 15 == 90],
    ("trigonometry", "Radians and the unit circle"): lambda: [F(150, 180) == F(5, 6), near(math.cos(deg(150)), -sq(3) / 2), near(math.sin(deg(150)), .5)],
    ("trigonometry", "Scale the triangle"): lambda: [21 ** 2 + 28 ** 2 == 35 ** 2, 21 * 28 / 2 == 294],
    ("trigonometry", "Same size, other sign"): lambda: [F(4, 3) * 180 == 240, near(math.cos(deg(240)), -.5)],
    ("word_problems", "From words to an equation"): lambda: [20 + 15 * 5 == 95],
    ("word_problems", "Two unknowns, one letter"): lambda: [17 + 23 == 40, 23 - 17 == 6],
    ("word_problems", "Distance, speed, time"): lambda: [70 * 2 + 80 * 2 == 300],
    ("word_problems", "Answer what is asked"): lambda: [48 == 4 * 12, 48 + 6 == 3 * (12 + 6)],
    ("word_problems", "Make a small table"): lambda: [70 * 2.5 == 50 * 3.5],
    ("word_problems", "Mixtures and rates that change"): lambda: [near(.3 * 40 / 3 + .1 * 40, .15 * (40 / 3 + 40)), near(40 / 3, 13.3, .04)],
    ("absolute_value", "Distance from zero"): lambda: [abs(3 - 10) == 7, 5 - abs(2 - 6) == 1],
    ("absolute_value", "Two cases"): lambda: [abs(2 * 7 - 3) == abs(2 * -4 - 3) == 11],
    ("absolute_value", "Isolate the bars first"): lambda: [3 * abs(4 + 1) - 4 == 3 * abs(-6 + 1) - 4 == 11],
    ("absolute_value", "None, one or two solutions"): lambda: [1 - 3 == -2],
    ("absolute_value", "Distance between two numbers"): lambda: [abs(3 - 7) == abs(11 - 7) == 4],
    ("absolute_value", "Build the equation from its solutions"): lambda: [abs(-2 - 3) == abs(8 - 3) == 5],
    ("absolute_value", "How many solutions, depending on k"): lambda: [F(7 - 7, 2) == 0],
    ("exponential", "Times the same number, again and again"): lambda: [[5 * 3 ** n for n in range(4)] == [5, 15, 45, 135]],
    ("exponential", "Percent growth"): lambda: [near(1.05 ** 2, 1.1025), near(2000 * 1.1025, 2205)],
    ("exponential", "When a step takes several years"): lambda: [400 * 2 ** 4 == 6400],
    ("exponential", "Read the graph"): lambda: [40 / 80 == .5, 80 / 2 ** 3 == 10],
    ("exponential", "The form that shows it"): lambda: [near(1.02 ** 12, 1.268, .0005)],
    ("exponential", "Find a and b from two points"): lambda: [4 * 3 == 12, 4 * 27 == 108],
    ("exponential", "From one period to another"): lambda: [F(1, 2) ** 3 == F(1, 8), near(.5 ** .5, .71, .005)],
    ("two_way_tables", "Rows, columns, totals"): lambda: [50 - 18 == 32],
    ("two_way_tables", "Which total goes below?"): lambda: [F(20, 80) == F(1, 4), F(12, 30) == F(2, 5)],
    ("two_way_tables", "Turned around, it is another question"): lambda: [F(12, 30) == F(40, 100), F(12, 20) == F(60, 100)],
    ("two_way_tables", "Compare shares, not counts"): lambda: [F(12, 30) == F(40, 100), F(15, 50) == F(30, 100)],
    ("two_way_tables", "Fill the table from percents"): lambda: [40 * .3 == 12, 60 * .1 == 6, near(12 / 18 * 100, 67, .5)],
    ("two_way_tables", "A missing number from a probability"): lambda: [F(25, 40) == F(5, 8)],
    ("scatterplots", "The cloud of points"): lambda: [True],
    ("scatterplots", "Slope and intercept of the line"): lambda: [6 * 5 + 75 == 105],
    ("scatterplots", "A line from two points"): lambda: [F(4 - 12, 6 - 2) == -2, -2 * 2 + 16 == 12, -2 * 6 + 16 == 4],
    ("scatterplots", "Predicted and actual"): lambda: [3 * 4 + 5 == 17, 20 - 17 == 3],
    ("scatterplots", "Line, parabola or exponential curve?"): lambda: [all(near(y, 8 * .5 ** x, .15) for x, y in enumerate([8, 4.1, 1.9, 1]))],
    ("scatterplots", "What a line does not say"): lambda: [near(2.4 * 6 + 30, 44.4)],
    ("nonlinear_equations", "Equations with a root"): lambda: [roots(1, -7, 6) == [1, 6], sq(6 + 3) == 6 - 3, sq(1 + 3) == 2 != 1 - 3],
    ("nonlinear_equations", "Equations with x in a denominator"): lambda: [6 / 2 + 1 == 4],
    ("nonlinear_equations", "A line and a parabola"): lambda: [3 ** 2 == 3 + 6 == 9, (-2) ** 2 == -2 + 6 == 4],
    ("nonlinear_equations", "Solve a formula for a letter"): lambda: [near((120 / 100 - 1) / 2, .1), near(100 * (1 + .1 * 2), 120)],
    ("nonlinear_equations", "Rational expressions"): lambda: [F(1, 2) + F(1, 4) == F(3, 4) == F(6, 8)],
    ("nonlinear_equations", "How often do they meet?"): lambda: [36 - 4 * (7 + 2) == 0],
    ("nonlinear_equations", "A letter that occurs twice"): lambda: [F(2, 2 + 2) == F(1, 2), 2 * F(1, 2) / (1 - F(1, 2)) == 2],
    ("statistical_inference", "From a sample to everyone"): lambda: [F(18, 120) == F(15, 100), F(18, 120) * 1000 == 150],
    ("statistical_inference", "Margin of error"): lambda: [56 - 4 == 52, 56 + 4 == 60],
    ("statistical_inference", "How was the sample chosen?"): lambda: [True],
    ("statistical_inference", "Does one thing cause the other?"): lambda: [True],
    ("statistical_inference", "Three questions for every study"): lambda: [True],
    ("statistical_inference", "Compare two estimates"): lambda: [(48 - 3, 48 + 3, 44 - 3, 44 + 3) == (45, 51, 41, 47)],
    ("angles_polygons", "Angles that belong together"): lambda: [180 - 48 - 67 == 65],
    ("angles_polygons", "Parallel lines"): lambda: [180 - 112 == 68],
    ("angles_polygons", "Isosceles triangles and exterior angles"): lambda: [(180 - 40) / 2 == 70, 180 - 70 == 110 == 40 + 70],
    ("angles_polygons", "Congruent and similar"): lambda: [9 / 6 == 12 / 8 == 15 / 10 == 1.5],
    ("angles_polygons", "Write an equation"): lambda: [2 * 24 + 10 == 58, 3 * 24 == 72, 58 + 72 + 50 == 180],
    ("angles_polygons", "Go from angle to angle"): lambda: [180 - 50 - 60 == 70],
    ("angles_polygons", "Enough to prove it?"): lambda: [True],
}


def _screens():
    for skill, (_, screens) in ts.CARDS.items():
        for s, out in screens:
            yield skill, s, out
    for skill, screens in ts.HARD.items():
        for s, out in screens:
            yield skill, s, out


def _shown(exam):
    """The cards as the lessons of a test show them (generate_content.Builder)."""
    return {**ts.cards(exam), **teaching_psat.CARDS.get(exam, {})}


class TeachingSuiteTests(unittest.TestCase):
    def test_every_example_is_worked_out_again(self):
        have = {(skill, s["title"]) for skill, s, _ in _screens()}
        self.assertEqual(have, set(CLAIMS))
        for key, claim in CLAIMS.items():
            for n, ok in enumerate(claim(), 1):
                self.assertTrue(ok, f"{key}, claim {n}")

    def test_every_math_skill_of_every_test_has_a_card_that_fits_the_app(self):
        for exam in SUITE:
            plan = exam_plans.PLANS[exam]
            cards, hard = _shown(exam), ts.hard(exam)
            for skill in ts.CARDS:
                if skill not in {s.skill for s in plan.skills}:
                    continue
                with self.subTest(exam=exam, skill=skill):
                    screens = cards[skill]["screens"]
                    self.assertTrue(3 <= len(screens) <= hard_lessons.MAX_SCREENS, len(screens))
                    self.assertGreaterEqual(len(cards[skill]["key_points"]), 2)
                    self.assertLessEqual(len(hard.get(skill, ())), 3)
                    for s in ts.cards(exam)[skill]["screens"] + hard.get(skill, []):
                        self.assertTrue(s.get("worked_example"), s["title"])
                        self.assertLessEqual(len(s["body"]), 420, s["title"])
                        self.assertNotRegex(s["body"] + s["worked_example"], r"->|(?<![\w−])-\d")

    def test_a_test_does_not_teach_what_its_list_leaves_out(self):
        for exam in ("psat", "psat89"):
            out = exam_plans.PLANS[exam].left_out
            skills = {s.skill for s in exam_plans.PLANS[exam].skills}
            cards = _shown(exam)
            for skill in set(ts.CARDS) & skills:
                for s in cards[skill]["screens"] + ts.hard(exam).get(skill, []):
                    text = " ".join([s["title"], s["body"], *s["key_points"], s.get("worked_example", "")])
                    with self.subTest(exam=exam, skill=skill, title=s["title"]):
                        # on every list: the Pythagorean theorem, and the slopes of parallel lines
                        text = text.replace("√", "").replace("Parallel lines have the same slope", "")
                        self.assertIsNone(out.search(text))


if __name__ == "__main__":
    unittest.main()
