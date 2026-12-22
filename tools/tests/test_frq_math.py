"""The free-response tasks for Calculus AB and BC, Precalculus and Statistics.

Every number a model answer rests on is worked out here a second time from the functions and
data in the prompt, by plain numerical methods (Simpson's rule, bisection, differences), and must
appear in the answer. Nothing here needs more than the standard library.
"""
import math
import re
import unittest
from pathlib import Path

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import figures, free_response, frq_math

ROOT = Path(__file__).resolve().parents[2]
E = math.e
PI = math.pi


def integral(f, a, b, n=4000):
    h = (b - a) / n
    return h / 3 * (f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n)))


def slope(f, x, h=1e-5):
    return (f(x + h) - f(x - h)) / (2 * h)


def bend(f, x, h=1e-3):
    return (f(x + h) - 2 * f(x) + f(x - h)) / h ** 2


def roots(f, a, b, n=4000):
    out, h = [], (b - a) / n
    for i in range(n):
        lo, hi = a + i * h, a + (i + 1) * h
        if f(lo) == 0:
            out.append(lo)
        elif f(lo) * f(hi) < 0:
            for _ in range(80):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if f(lo) * f(mid) > 0 else (lo, mid)
            out.append((lo + hi) / 2)
    return out


def trapezoids(rows):
    return sum((b[0] - a[0]) * (a[1] + b[1]) / 2 for a, b in zip(rows, rows[1:]))


def through(points):
    """The function whose graph joins the points with straight lines."""
    def f(x):
        for (a, p), (b, q) in zip(points, points[1:]):
            if a <= x <= b:
                return p + (q - p) * (x - a) / (b - a)
        raise ValueError(x)
    return f


def dec(v, places=3):
    return f"{v:.{places}f}".replace("-", "−")


class Task:
    """One task, with a check that a number is printed in a part's model answer."""

    def __init__(self, case, exam, task_id):
        self.case = case
        self.task = next(t for t in frq_math.ITEMS[exam] if t["id"] == task_id)
        self.parts = {p["label"]: p for p in self.task["parts"]}

    def says(self, label, *values, places=3):
        for v in values:
            shown = v if isinstance(v, str) else dec(v, places)
            self.case.assertRegex(self.parts[label]["answer"], r"(?<![\d.−])" + re.escape(shown) + r"(?!\d)", f"{self.task['id']} {label}")

    def prompt(self):
        s = self.task.get("stimulus") or {}
        return " ".join([p.get("text", "") for p in s.get("parts", [s])] + [p["prompt"] for p in self.task["parts"]])

    def rows(self):
        t = next(p["table"] for p in self.task["stimulus"]["parts"] if p["type"] == "table")
        return [[float(c.replace("−", "-")) if re.fullmatch(r"[−-]?[\d.]+", c) else c for c in r] for r in t["rows"]]

    def figure(self, i=0):
        return [p["figure"] for p in self.task["stimulus"]["parts"] if p["type"] == "figure"][i]


class Shapes(unittest.TestCase):
    PLAN = {"apcalcab": ([15] * 6, 9), "apcalcbc": ([15] * 6, 9), "apprecalc": ([17, 18, 17, 18], 6), "apstats": ([22, 23, 22, 23], 10)}

    def test_shape_and_skills(self):
        for exam, tasks in frq_math.ITEMS.items():
            skills = set(re.findall(r"^\s+- id: (\w+)", (ROOT / "content/exams" / exam / "skills.yaml").read_text(), re.M))
            self.assertEqual(free_response.problems(exam, tasks, skills), [])

    def test_one_section_and_one_more(self):
        for exam, (minutes, points) in self.PLAN.items():
            tasks = frq_math.ITEMS[exam]
            self.assertEqual(len(tasks), len(minutes) + 1, exam)
            self.assertEqual([t["minutes"] for t in tasks[:-1]], minutes)
            for t in tasks:
                self.assertEqual(sum(r["points"] for p in t["parts"] for r in p["rubric"]), points, t["id"])
        self.assertEqual(sum(self.PLAN["apcalcab"][0]), 90)
        self.assertEqual(sum(self.PLAN["apprecalc"][0]), 70)
        self.assertEqual(sum(self.PLAN["apstats"][0]), 90)

    def test_calculator(self):
        for exam in ("apcalcab", "apcalcbc"):
            self.assertEqual([t["calculator"] for t in frq_math.ITEMS[exam][:6]], [True] * 2 + [False] * 4)
        self.assertEqual([t["calculator"] for t in frq_math.ITEMS["apprecalc"][:4]], [True, True, False, False])
        self.assertTrue(all(t["calculator"] for t in frq_math.ITEMS["apstats"]))
        for tasks in frq_math.ITEMS.values():
            for t in tasks:
                self.assertEqual("No calculator" in t["directions"], not t["calculator"], t["id"])

    def test_precalculus_task_types(self):
        self.assertEqual([t["kind"] for t in frq_math.ITEMS["apprecalc"]],
                         ["Function Concepts", "Modeling a Non-Periodic Context", "Modeling a Periodic Context", "Symbolic Manipulations",
                          "Modeling a Periodic Context"])
        for t in frq_math.ITEMS["apprecalc"]:       # two points in each of A, B and C
            for letter in "ABC":
                self.assertEqual(sum(len(p["rubric"]) for p in t["parts"] if p["label"][0] == letter), 2, t["id"])

    def test_figures_and_plain_text(self):
        for tasks in frq_math.ITEMS.values():
            for t in tasks:
                s = t.get("stimulus") or {}
                for p in s.get("parts", [s]):
                    if p.get("type") == "figure":
                        self.assertEqual(figures.validate(p["figure"]), [], t["id"])
                    if p.get("type") == "table":
                        for r in p["table"]["rows"]:
                            self.assertEqual(len(r), len(p["table"]["headers"]))
                texts = [t["title"], *t.get("tips", ())] + [x for p in t["parts"] for x in (p["prompt"], p["answer"], *(r["text"] for r in p["rubric"]))]
                texts += [p.get("text", "") for p in s.get("parts", [s])]
                for text in texts:
                    self.assertNotRegex(text, r"\*\*|\$|\\|—|(?<!\w)-\d", t["id"])


class CalculusAB(unittest.TestCase):
    def test_grain_elevator(self):
        t = Task(self, "apcalcab", "ab-grain-elevator")
        a, s = (lambda x: 30 + 18 * math.sin(x * x / 16)), (lambda x: 20 + 7 * math.log(x + 1))
        self.assertIn("A(t) = 30 + 18 sin(t²/16)", t.prompt())
        self.assertIn("S(t) = 20 + 7 ln(t + 1)", t.prompt())
        t.says("A", integral(a, 0, 10))
        t.says("B", slope(a, 6))
        t.says("C", a(7), s(7), a(7) - s(7))
        crossings = roots(lambda x: a(x) - s(x), 0, 10)
        self.assertEqual(len(crossings), 1)
        c = [500 + integral(lambda x: a(x) - s(x), 0, u) for u in (crossings[0], 10)]
        self.assertGreater(c[0], max(500, c[1]))
        t.says("D", crossings[0], *c)

    def test_region(self):
        t = Task(self, "apcalcab", "ab-region-log-parabola")
        f, g = (lambda x: 1 + math.log(2 * x + 1)), (lambda x: x * x / 2)
        b, = roots(lambda x: f(x) - g(x), 0.01, 5)
        t.says("A", b, integral(lambda x: f(x) - g(x), 0, b))
        t.says("B", integral(lambda x: PI / 2 * ((f(x) - g(x)) / 2) ** 2, 0, b))
        t.says("C", integral(lambda x: PI * ((f(x) + 1) ** 2 - (g(x) + 1) ** 2), 0, b))
        x = max((i * b / 200000 for i in range(200001)), key=lambda u: f(u) - g(u))
        t.says("D", x, f(x) - g(x))
        self.assertAlmostEqual(f(0) - g(0), 1)

    def test_kiln(self):
        t = Task(self, "apcalcab", "ab-cooling-kiln")
        rows = t.rows()
        h = dict(rows)
        t.says("A", (h[9] - h[5]) / 4, places=0)
        t.says("B", (h[12] - h[0]) / 12, places=0)
        t.says("C", trapezoids(rows), trapezoids(rows) / 12, places=0)
        for u, v in zip(rows, rows[1:]):
            t.says("C", (v[0] - u[0]) * (u[1] + v[1]) / 2, places=0)
        end = 900 + integral(lambda x: -120 * math.exp(-x / 6), 0, 12)
        self.assertAlmostEqual(end, 180 + 720 * math.exp(-2), 6)
        t.says("D", "180 + 720e^(−2)")

    def test_graph_of_derivative(self):
        t = Task(self, "apcalcab", "ab-graph-of-derivative")
        line = through([(0, 0), (2, -4), (6, 4)])

        def fp(x):
            return math.sqrt(max(0.0, 4 - (x + 2) ** 2)) if x <= 0 else line(x)
        lines = t.figure()["lines"]
        self.assertEqual(lines[1]["points"], [[0, 0], [2, -4], [6, 4]])
        for x, y in lines[0]["points"]:
            self.assertAlmostEqual(fp(x), y, 1)

        def f(x):       # from the known value f(2) = 3, split where the formula changes
            cuts = sorted({2, x} | ({0} if x < 0 else set()))
            area = sum(integral(fp, u, v, 20000) for u, v in zip(cuts, cuts[1:]))
            return 3 + (area if x > 2 else -area)
        self.assertAlmostEqual(f(-4), 7 - 2 * PI, 4)
        t.says("A", "7 − 2π", "3 + (−4 + 4) = 3")
        self.assertAlmostEqual(f(6), 3, 6)
        self.assertAlmostEqual(f(0), 7, 6)
        self.assertAlmostEqual(f(4), -1, 6)
        self.assertAlmostEqual(min(f(-4 + i / 10) for i in range(101)), -1, 4)
        t.says("C", "f(0) = 3 − (−4) = 7", "3 − 4 = −1")
        up = [x / 10 for x in range(-39, 60) if fp(x / 10) > 1e-9]
        self.assertTrue(all(-4 < x < 0 or 4 < x <= 6 for x in up) and len(up) == 39 + 19)
        rising = [fp(x / 10 + .05) > fp(x / 10) for x in range(-40, 60)]
        turns = [-4 + i / 10 for i in range(1, 100) if rising[i] != rising[i - 1]]
        self.assertEqual([round(x) for x in turns], [-2, 2])

    def test_differential_equation(self):
        t = Task(self, "apcalcab", "ab-differential-equation")

        def y(x):
            return 3 - math.exp(1 - x * x)
        t.says("C", "y = 3 − e^(1 − x²)")
        self.assertAlmostEqual(y(1), 2)
        for x in (0.3, 0.8, 1, 1.05, 1.1, 2):
            self.assertAlmostEqual(slope(y, x), 2 * x * (3 - y(x)), 6)
            self.assertAlmostEqual(bend(y, x), (3 - y(x)) * (2 - 4 * x * x), 4)
        self.assertLess(y(1.1), 2.2)
        self.assertAlmostEqual(bend(y, 1), -2, 4)

    def test_implicit_curve(self):
        t = Task(self, "apcalcab", "ab-implicit-curve")

        def curve(x, y):
            return x * x + x * y + 2 * y * y - 28

        def y_of(x):      # the branch through (2, 3)
            return (-x + math.sqrt(x * x - 8 * (x * x - 28))) / 4
        self.assertEqual(curve(2, 3), 0)
        self.assertAlmostEqual(y_of(2), 3)
        self.assertAlmostEqual(slope(y_of, 2), -0.5, 6)
        r2 = math.sqrt(2)
        for x, y in ((-4 * r2, r2), (4 * r2, -r2)):
            self.assertAlmostEqual(curve(x, y), 0)
            self.assertAlmostEqual(x * x - 8 * (x * x - 28), 0)      # the two branches meet: the extreme x on the curve
        t.says("C", "(−4√2, √2) and (4√2, −√2)")
        self.assertAlmostEqual(slope(lambda s: math.hypot(2 + 4 * s, y_of(2 + 4 * s)), 0), 2 / math.sqrt(13), 6)
        t.says("D", "2/√13")

    def test_particles(self):
        t = Task(self, "apcalcab", "ab-two-particles")

        def v(x):
            return 3 * x * x - 18 * x + 24
        self.assertEqual([v(2), v(4)], [0, 0])
        self.assertLess(v(3), 0)
        t.says("B", v(3.5), places=2)
        self.assertAlmostEqual(slope(v, 3.5), 3, 6)
        self.assertAlmostEqual(sum(abs(integral(v, a, b)) for a, b in ((0, 2), (2, 4), (4, 6))), 44, 6)
        t.says("C", "20 + 4 + 20 = 44")
        p, q = -5 + integral(v, 0, 3), -5 + integral(lambda x: 12 * math.cos(PI * x / 6), 0, 3)
        self.assertAlmostEqual(p, 13, 6)
        self.assertAlmostEqual(q, -5 + 72 / PI, 6)
        self.assertGreater(q, p)


class CalculusBC(unittest.TestCase):
    def test_pond(self):
        t = Task(self, "apcalcbc", "bc-retention-pond")
        rows = t.rows()
        p = dict(rows)
        t.says("A", (p[15] - p[10]) / 5, places=1)
        t.says("B", trapezoids(rows), places=1)
        out = integral(lambda x: 40 + 10 * math.sin(x * x / 90), 0, 20)
        t.says("C", out, out / 20)
        t.says("D", 900 + trapezoids(rows) - out)

    def test_particle(self):
        t = Task(self, "apcalcbc", "bc-particle-in-plane")
        dx, dy = (lambda u: 1 + 2 * math.cos(u * u / 3)), (lambda u: math.sqrt(u + 1))
        t.says("A", dy(2) / dx(2))
        t.says("B", math.hypot(dx(2), dy(2)), slope(dx, 2), slope(dy, 2))
        t.says("C", integral(lambda u: math.hypot(dx(u), dy(u)), 0, 4))

        def x(u):
            return 3 + integral(dx, 2, u)
        times = roots(dx, 0, 4)
        self.assertEqual(len(times), 2)
        t.says("D", *times, x(0), x(times[0]), x(times[1]), x(4))
        self.assertEqual(max((0, *times, 4), key=x), times[0])

    def test_graph_of_f(self):
        t = Task(self, "apcalcbc", "bc-graph-of-f")
        pts = t.figure()["lines"][0]["points"]
        f = through(pts)

        def g(x):
            cuts = sorted({0, x} | {p[0] for p in pts if min(0, x) < p[0] < max(0, x)})
            total = sum(integral(f, a, b, 200) for a, b in zip(cuts, cuts[1:]))
            return total if x > 0 else -total
        self.assertAlmostEqual(g(8), 4)
        self.assertAlmostEqual(g(-4), -12)
        self.assertAlmostEqual(g(4), 12)
        self.assertAlmostEqual(max(g(-4 + i / 10) for i in range(121)), 12)
        t.says("A", "8 + 4 − 4 − 4 = 4", "−(4 + 8) = −12")
        t.says("B", "g(4) = 8 + 4 = 12")
        self.assertAlmostEqual(integral(lambda x: x * (0 if x < 2 else -2), 2, 6), -32)
        self.assertAlmostEqual(6 * f(6) - g(6), -32)
        t.says("C", "−24 − 8 = −32")
        for h in (0.01, -0.01):
            self.assertAlmostEqual((g(4 + h) - 12) / h ** 2, -1, 4)

    def test_trout(self):
        t = Task(self, "apcalcbc", "bc-trout-logistic")

        def rate(p):
            return p * (10 - p) / 20

        def p(x):
            return 10 / (1 + 4 * math.exp(-x / 2))
        self.assertEqual(max(range(11), key=rate), 5)
        one = 2 + 2.5 * rate(2)
        self.assertAlmostEqual(one, 4)
        self.assertAlmostEqual(one + 2.5 * rate(one), 7)
        self.assertAlmostEqual(p(0), 2)
        for x in (0, 1, 3, 7):
            self.assertAlmostEqual(slope(p, x), rate(p(x)), 6)
        self.assertAlmostEqual(bend(p, 0), 0.24, 5)
        t.says("C", "2 + 0.8t + 0.12t²", "2.92", "292")
        self.assertLess(abs(p(1) - 2.92), 0.01)
        t.says("D", "10/(1 + 4e^(−t/2))")

    def test_improper(self):
        t = Task(self, "apcalcbc", "bc-improper-region")

        def f(x):
            return 4 * x * math.exp(-2 * x)
        self.assertAlmostEqual(integral(f, 0, 40, 20000), 1, 6)
        for x in (0.2, 1, 2):
            self.assertAlmostEqual(slope(lambda u: -2 * u * math.exp(-2 * u) - math.exp(-2 * u), x), f(x), 6)
            self.assertAlmostEqual(slope(f, x), 4 * math.exp(-2 * x) - 8 * x * math.exp(-2 * x), 6)
        t.says("A", "The integral converges to 1")
        t.says("C", "1 + 4e^(−2) + ∫ √(1 + (4e^(−2x) − 8xe^(−2x))²) dx from 0 to 1")

    def test_series(self):
        t = Task(self, "apcalcbc", "bc-power-series")

        def f(x, terms=400):
            return sum((-1) ** (n + 1) * ((x - 3) / 2) ** n / n for n in range(1, terms))
        self.assertAlmostEqual((3.7 - 3) / 2 - 0.7 ** 2 / 8 + 0.7 ** 3 / 24, f(3.7, 4))
        for x in (1.6, 3, 3.5, 4.4):
            self.assertAlmostEqual(f(x), math.log((x - 1) / 2), 6)
            self.assertAlmostEqual(slope(f, x), 1 / (x - 1), 5)
            self.assertAlmostEqual(sum((-1) ** (n + 1) * (x - 3) ** (n - 1) / 2 ** n for n in range(1, 400)), 1 / (x - 1), 6)
        self.assertAlmostEqual(f(5, 200001), math.log(2), 4)             # converges at 5
        self.assertLess(f(1, 100000), -11)                              # runs off at 1 like the harmonic series
        third = max(2 / (x / 1000 - 1) ** 3 for x in range(3000, 3501))
        self.assertAlmostEqual(third, 1 / 4)
        bound = third / 6 * 0.5 ** 3
        self.assertAlmostEqual(bound, 1 / 192)
        self.assertLess(abs(f(3.5) - f(3.5, 3)), bound)
        t.says("A", "1 < x ≤ 5")

    def test_polar(self):
        t = Task(self, "apcalcbc", "bc-polar-region")

        def r(a):
            return 3 + 2 * math.cos(2 * a)

        def x(a):
            return r(a) * math.cos(a)

        def y(a):
            return r(a) * math.sin(a)
        a0, = roots(lambda a: r(a) - 3.6, 0, PI / 2)
        t.says("A", a0, integral(lambda a: (r(a) ** 2 - 3.6 ** 2) / 2, 0, a0))
        t.says("B", slope(r, PI / 3))
        self.assertAlmostEqual(r(PI / 3), 2)
        t.says("C", slope(y, PI / 3), slope(x, PI / 3), slope(y, PI / 3) / slope(x, PI / 3))
        t.says("D", slope(lambda s: x(PI / 3 + 0.8 * s), 0))
        for px, py in t.figure()["lines"][0]["points"]:
            self.assertAlmostEqual(math.hypot(px, py), r(math.atan2(py, px)), 2)


class Precalculus(unittest.TestCase):
    def test_function_concepts(self):
        t = Task(self, "apprecalc", "pre-function-concepts")

        def g(x):
            return 0.5 * x ** 3 - 4 * x * x + 5 * x + 3
        f = dict(t.rows())
        self.assertEqual(g(f[7]), -3)
        t.says("A(i)", "= −3")
        self.assertEqual([x for x, y in f.items() if y == 18], [5])
        zeros = roots(g, -50, 50)
        self.assertEqual(len(zeros), 3)
        t.says("B(i)", *zeros)
        self.assertLess(g(-1000), -10 ** 8)
        v = list(f.values())
        self.assertEqual({round(b / a, 9) for a, b in zip(v, v[1:])}, {round(1 / 3, 9)})

    def test_exhibit(self):
        t = Task(self, "apprecalc", "pre-exhibit-attendance")
        b = (3400 / 5200) ** 0.25
        a = 5200 / b
        self.assertAlmostEqual(a * b ** 5, 3400)
        t.says("A(ii)", a, b)
        self.assertIn(dec(5200 / 0.899), t.parts["A(ii)"]["rubric"][0]["text"])
        t.says("B(i)", (3400 - 5200) / 4, places=0)
        t.says("C(i)", *roots(lambda x: a * b ** x - 1500, 0, 40))

    def test_sinusoids(self):
        for task, name, f, period, lo, hi in (
                ("pre-carousel-horse", "h", lambda x: 8 * math.sin(PI / 3 * (x - 1.5)) + 44, 6, 36, 52),
                ("pre-lawn-sprinkler", "A", lambda x: 60 * math.sin(PI / 10 * (x + 5)) + 20, 20, -40, 80)):
            t = Task(self, "apprecalc", task)
            pairs = re.findall(r"([FGJKP])\(([\d.]+), (−?\d+)\)", t.parts["A"]["answer"])
            self.assertEqual([p[0] for p in pairs], list("FGJKP"))
            drawn = {p["label"]: (p["x"], p["y"]) for p in t.figure()["points"]}
            for i, (letter, x, y) in enumerate(pairs):
                x, y = float(x), float(y.replace("−", "-"))
                self.assertAlmostEqual(x, i * period / 4)
                self.assertAlmostEqual(f(x), y)
                self.assertEqual(drawn[letter], (x, y))
            for x, y in t.figure()["lines"][0]["points"]:
                self.assertAlmostEqual(f(x), y, delta=(hi - lo) / 100)      # the figure's points are rounded
            values = [f(period * i / 100) for i in range(101)]
            self.assertAlmostEqual(min(values), lo)
            self.assertAlmostEqual(max(values), hi)
            inside = [period / 4 * i / 10 for i in range(1, 10)]
            self.assertTrue(all(f(x) > 0 for x in inside))
            rising, up = slope(f, inside[4]) > 0, bend(f, inside[4]) > 0
            for x in inside:
                self.assertEqual((slope(f, x) > 0, bend(f, x) > 0), (rising, up))
            t.says("C(i)", "positive and increasing" if rising else "positive and decreasing")
            t.says("C(ii)", "concave up" if up else "concave down", "is increasing" if up else "is decreasing")
            self.assertNotRegex(t.figure()["alt"], r"[1-9]")              # the description must not give the coordinates away

    def test_symbolic(self):
        t = Task(self, "apprecalc", "pre-symbolic")
        for x in (0.3, 1, 2, 7.5):
            self.assertAlmostEqual(3 * math.log(x, 5) - 0.5 * math.log(16 * x ** 4, 5), math.log(x / 4, 5))
            self.assertAlmostEqual((1 - math.cos(x) ** 2) / math.cos(x) / math.tan(x), math.sin(x))

        def j(x):
            return 2 * math.cos(x) ** 2 + 3 * math.cos(x) + 1
        keyed = [2 * PI / 3, PI, 4 * PI / 3]
        for x in keyed:
            self.assertAlmostEqual(j(x), 0)
        near = [x / 1000 for x in range(6284) if abs(j(x / 1000)) < 1e-3]
        self.assertTrue(all(min(abs(x - k) for k in keyed) < 0.05 for x in near))
        self.assertAlmostEqual(math.exp(2 * math.log(4)) - 4, 12)
        self.assertEqual(len(roots(lambda x: math.exp(2 * x) - math.exp(x) - 12, -20.001, 5)), 1)
        found = roots(lambda x: 4 * math.sin(3 * x) + 2, 0, 2 * PI)
        listed = sorted(s * PI / 18 + 2 * PI * k / 3 for s in (7, 11) for k in range(3))
        self.assertEqual(len(found), len(listed))
        for a, b in zip(found, listed):
            self.assertAlmostEqual(a, b)
        t.says("C", "x = 7π/18 + 2πk/3 or x = 11π/18 + 2πk/3")


def mean(v):
    return sum(v) / len(v)


def sd(v):
    return math.sqrt(sum((x - mean(v)) ** 2 for x in v) / (len(v) - 1))


def t_tail(t, df):
    c = math.gamma((df + 1) / 2) / (math.sqrt(df * PI) * math.gamma(df / 2))
    return 0.5 - integral(lambda x: c * (1 + x * x / df) ** (-(df + 1) / 2), 0, t)


class Statistics(unittest.TestCase):
    def test_robot(self):
        t = Task(self, "apstats", "stat-robot-runs")
        data = [v for v, n in t.figure()["dots"]["values"] for _ in range(n)]
        self.assertEqual(len(data), 20)
        low, q1, med, q3, high = figures.five_number(data)
        self.assertEqual((low, q1, med, q3, high), (21, 23, 24.5, 27.5, 38))
        self.assertIn(f"{mean(data):.2f} seconds and the standard deviation is {sd(data):.2f}", t.prompt())
        iqr = q3 - q1
        t.says("B", q1 - 1.5 * iqr, q3 + 1.5 * iqr, places=2)
        self.assertEqual([x for x in data if x > q3 + 1.5 * iqr or x < q1 - 1.5 * iqr], [38])
        box = t.figure(1)["boxes"][0]
        self.assertEqual((box["min"], box["q1"], box["median"], box["q3"], box["max"]), (22, 24.5, 26, 27.5, 30))
        # a set of 20 times with the box plot, mean and standard deviation given for Sensor B exists
        b = [22, 23, 24, 24, 24, 25, 25, 25, 26, 26, 26, 26, 27, 27, 27, 28, 28, 28, 29, 30]
        self.assertEqual(tuple(round(x, 6) for x in figures.five_number(b)), (22, 24.5, 26, 27.5, 30))
        self.assertEqual((round(mean(b), 1), round(sd(b), 2)), (26.0, 2.05))
        self.assertEqual((iqr, high - low, box["q3"] - box["q1"], box["max"] - box["min"]), (4.5, 17, 3, 8))
        t.says("C", "4.5 seconds for A and only 3 seconds for B", "17 seconds for A and 8 seconds for B")
        self.assertEqual(sum(x <= 25 for x in data), 12)
        t.says("E", (31 - 25.95) / 4.29, (31 - 26) / 2.05, places=2)

    def test_swimsuit(self):
        t = Task(self, "apstats", "stat-swimsuit-test")
        rows = t.rows()
        d = [r[1] - r[2] for r in rows]
        self.assertEqual(d, [r[3] for r in rows])
        self.assertEqual(sorted(d), [v for v, n in t.figure()["dots"]["values"] for _ in range(n)])
        _, q1, _, q3, _ = figures.five_number(d)
        self.assertTrue(all(q1 - 1.5 * (q3 - q1) <= x <= q3 + 1.5 * (q3 - q1) for x in d))
        stat = mean(d) / (sd(d) / math.sqrt(10))
        t.says("C", mean(d), places=1)
        t.says("C", sd(d))
        t.says("C", stat, places=2)
        t.says("C", t_tail(stat, 9))
        t.says("D", t_tail(stat, 9))

    def test_lemonade(self):
        t = Task(self, "apstats", "stat-lemonade-stand")
        self.assertAlmostEqual(-62 + 2.4 * 85, 142)
        t.says("B", "= 142", "131 − 142 = −11")
        p = sum(math.comb(6, k) * 0.35 ** k * 0.65 ** (6 - k) for k in range(2, 7))
        t.says("C", p)
        t.says("C", 0.65 ** 6, 6 * 0.35 * 0.65 ** 5, places=4)
        half = 1.96 * math.sqrt(0.4 * 0.6 / 150)
        t.says("D", half, 0.4 - half, 0.4 + half)
        self.assertLess(0.4 + half, 0.5)
        self.assertLess(150, 0.1 * 4200)

    def test_library(self):
        t = Task(self, "apstats", "stat-library-formats")
        rows = [r[1:] for r in t.rows()]
        total = sum(map(sum, rows))
        self.assertEqual(total, 300)
        cols = [sum(c) for c in zip(*rows)]
        expected = [[sum(r) * c / total for c in cols] for r in rows]
        t.says("C", expected[2][2], places=1)
        self.assertEqual(min(map(min, expected)), 18.5)
        for r in expected:
            t.says("D", *(f"{e:g}" for e in r))
        chi = sum((o - e) ** 2 / e for r, q in zip(rows, expected) for o, e in zip(r, q))
        t.says("D", chi, places=2)
        p = math.exp(-chi / 2) * (1 + chi / 2)              # the chi-square tail for 4 degrees of freedom
        t.says("D", p)
        t.says("E", p)
        self.assertGreater(p, 0.05)


if __name__ == "__main__":
    unittest.main()
