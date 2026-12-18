"""The graph-reading families of AP Calculus AB/BC and AP Precalculus
(content_gen/calc_graphs.py, content_gen/precalc_graphs.py).

Three kinds of test:

* stress: every family, every tier, many draws: four distinct choices, a
  figure the validator accepts, more than one right answer over the draws,
  and no two different questions that the validator's near-duplicate check
  would confuse;
* independent: for every family and tier, the right answer is worked out a
  second time **from the figure's own data** (the points of its lines, its
  dots, its regions, the segments of a slope field, the outline of a polar
  curve) by numerical means: interpolation, finite differences, polynomial
  fitting, numerical integration, root finding, a polygon's area. None of
  this calls the family's code; where the choices are statements or
  expressions, each choice is evaluated and exactly the keyed one must hold;
* registration: the families are in the course tables, and the fixture for
  the screenshot previews is up to date.

Run from the repo root:  python3 -m unittest tools.tests.test_math_graphs
"""
from __future__ import annotations

import json
import math
import random
import re
import unittest

import numpy as np

from tools.tests import helpers
from content_gen import calc_graphs, calc_topics, figures, registry, util

try:                                            # the Precalculus families are a separate module
    from content_gen import precalc_graphs
except ImportError:                             # pragma: no cover
    precalc_graphs = None

ROOT = helpers.ROOT
TIERS = helpers.DIFFICULTIES
FAMILIES = {registry.family_name(fn): fn for fn in
            list(calc_graphs.GRAPH_FAMILIES) + list(getattr(precalc_graphs, "GRAPH_FAMILIES", []))}


def draws(fn, tier, n, seed):
    util.set_option_count(4)
    return helpers.sample_family(fn, tier, n, seed=seed)


# --------------------------------------------------------------------------- reading questions and figures

def right(body):
    return next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])


def ev(expr, **names):
    """The value of an expression as the app prints it: "3 − 2π", "4/3",
    "(1/2)(4cos(3θ))²", "x(y − 1)", "−x²"."""
    s = str(expr).replace("−", "-").replace("²", "**2").replace("[", "(").replace("]", ")").replace("√", "sqrt")
    s = s.replace("θ", "t").replace("π", "pi")
    s = re.sub(r"(cos|sin)\s+t\b", r"\1(t)", s)
    s = re.sub(r"(\d)\s*(?=[a-zA-Z(])", r"\1*", s)
    s = re.sub(r"\)\s*(?=[\w(])", ")*", s)
    s = re.sub(r"\b([xyk])([xyP])\b", r"\1*\2", s)
    s = re.sub(r"\b([xytkP])\s*\(", r"\1*(", s)
    env = {"cos": math.cos, "sin": math.sin, "tan": math.tan, "sqrt": math.sqrt, "pi": math.pi, **names}
    return eval(s, {"__builtins__": {}}, env)   # noqa: S307 - our own generated text


def num(text):
    return float(ev(text))


def numbers(text):
    """Every number in a text, minus signs understood."""
    return [float(v.replace("−", "-")) for v in re.findall(r"[−-]?\d+(?:\.\d+)?", text)]


def fig_of(body):
    return body["stimulus"]["figure"]


def line_pieces(fig):
    """Every unbroken piece of every line, as arrays of (x, y), in order."""
    out = []
    for ln in fig.get("lines", []):
        for seg in (ln["segments"] if "segments" in ln else [ln["points"]]):
            out.append(np.array(seg, dtype=float))
    return out


def only(testcase, body, holds, what=""):
    """Exactly the keyed choice satisfies ``holds(text)``."""
    passing = [c["id"] for c in body["choices"] if holds(c["text"])]
    testcase.assertEqual(passing, [body["correct_choice"]],
                         f"{what}: choices that hold {passing}, keyed {body['correct_choice']}\n{body['prompt']}\n"
                         f"{[c['text'] for c in body['choices']]}")


def close(testcase, body, value, tol=2e-3):
    testcase.assertAlmostEqual(num(right(body)), float(value), delta=tol, msg=f"{body['prompt']} -> {right(body)} vs {value}")
    for c in body["choices"]:                       # and no other choice has that value
        if c["id"] != body["correct_choice"]:
            try:
                other = num(c["text"])
            except Exception:                       # a choice in words
                continue
            testcase.assertGreater(abs(other - float(value)), tol, f"{body['prompt']}: {c['text']} also equals {value}")


# ---- a function drawn in pieces (jumps, holes, corners)

class Drawn:
    def __init__(self, fig):
        self.pieces = line_pieces(fig)
        self.points = fig.get("points", [])
        self.lo, self.hi = fig["x_min"], fig["x_max"]

    def left(self, x):
        return next((p[-1, 1] for p in self.pieces if abs(p[-1, 0] - x) < 1e-9), None)

    def right(self, x):
        return next((p[0, 1] for p in self.pieces if abs(p[0, 0] - x) < 1e-9), None)

    def dots(self, x, open_):
        return [p["y"] for p in self.points if abs(p["x"] - x) < 1e-9 and bool(p.get("open")) == open_]

    def value(self, x):
        filled = self.dots(x, False)
        if filled:
            return filled[0]
        if self.dots(x, True):
            return None
        for p in self.pieces:
            if p[0, 0] <= x <= p[-1, 0]:
                return float(np.interp(x, p[:, 0], p[:, 1]))
        return None

    def kind(self, x):
        """jump, hole (limit exists, value elsewhere), gap (no value) or cont."""
        lf, rt = self.left(x), self.right(x)
        if lf is None or rt is None:
            return "cont"
        if abs(lf - rt) > 1e-9:
            return "jump"
        if self.dots(x, True):
            return "hole" if self.dots(x, False) else "gap"
        return "cont"

    @staticmethod
    def _slope(p, end):
        q = p[-3:][::-1] if end else p[:3]
        if len(q) == 3 and abs((q[1, 0] - q[0, 0]) - (q[2, 0] - q[1, 0])) < 1e-6:
            return (-3 * q[0, 1] + 4 * q[1, 1] - q[2, 1]) / (q[2, 0] - q[0, 0])    # one-sided, exact for a parabola
        return (q[1, 1] - q[0, 1]) / (q[1, 0] - q[0, 0])

    def slopes(self, x):
        lf = next((self._slope(p, True) for p in self.pieces if abs(p[-1, 0] - x) < 1e-9), None)
        rt = next((self._slope(p, False) for p in self.pieces if abs(p[0, 0] - x) < 1e-9), None)
        return lf, rt

    def why_not_differentiable(self, x):
        """None if f is differentiable at x; else break, vertical or corner."""
        if self.kind(x) != "cont":
            return "break"
        lf, rt = self.slopes(x)
        if lf is None or rt is None:
            return None
        if min(abs(lf), abs(rt)) > 6 and lf * rt > 0:
            return "vertical"
        return "corner" if abs(lf - rt) > 0.5 else None

    def joins(self):
        return sorted({float(p[0, 0]) for p in self.pieces} | {float(p[-1, 0]) for p in self.pieces})


# ---- a graph of line segments and semicircles, as a function that can be integrated

class Area:
    def __init__(self, fig):
        self.parts = []
        for ln in fig["lines"]:
            p = np.array(ln["points"], dtype=float)
            if ln.get("curve"):                      # a semicircle on the axis
                c, r = (p[0, 0] + p[-1, 0]) / 2, (p[-1, 0] - p[0, 0]) / 2
                sign = 1.0 if p[len(p) // 2, 1] > 0 else -1.0
                self.parts.append((p[0, 0], p[-1, 0], lambda x, c=c, r=r, s=sign: s * np.sqrt(np.clip(r * r - (x - c) ** 2, 0, None))))
            else:
                self.parts.append((p[0, 0], p[-1, 0], lambda x, p=p: np.interp(x, p[:, 0], p[:, 1])))
        self.lo, self.hi = min(a for a, _, _ in self.parts), max(b for _, b, _ in self.parts)

    def f(self, x):
        x = np.asarray(x, dtype=float)
        out = np.zeros_like(x)
        for a, b, fn in self.parts:
            mask = (x >= a) & (x <= b)
            out[mask] = fn(x[mask])
        return out

    def integral(self, a, b, absolute=False, n=40000):
        if a == b:
            return 0.0
        xs = a + (b - a) * (np.arange(n) + 0.5) / n
        ys = self.f(xs)
        return float(np.sum(np.abs(ys) if absolute else ys) * (b - a) / n)

    def running(self, n=8000):
        xs = np.linspace(self.lo, self.hi, n + 1)
        ys = self.f(xs)
        return xs, np.concatenate([[0.0], np.cumsum((ys[1:] + ys[:-1]) / 2 * np.diff(xs))])


def touches(model, x, y, dx=0.006, dy=0.03):
    """Whether the drawn point (x, y), whose coordinates were rounded, lies on the graph of ``model``."""
    vals = [model(x - dx), model(x), model(x + dx)]
    return min(vals) - dy <= y <= max(vals) + dy


def fit(points, degree):
    p = np.array(points, dtype=float)
    return np.poly1d(np.polyfit(p[:, 0], p[:, 1], degree))


# --------------------------------------------------------------------------- the second computation, family by family

class Check:
    """One method per family; each works from the body alone."""

    def __init__(self, testcase):
        self.t = testcase

    # ---- Unit 1
    def gl_limits(self, b, tier):
        g, p = Drawn(fig_of(b)), b["prompt"]
        one = lambda x, side: g.left(x) if side == "left" else g.right(x)
        if tier == "easy":
            x, side = re.search(r"approaches (\S+) from the (left|right)", p).groups()
            return close(self.t, b, one(num(x), side))
        if tier == "medium":
            x = num(re.search(r"approaches (\S+)\?", p).group(1))
            if abs(g.left(x) - g.right(x)) > 1e-9:
                return self.t.assertEqual(right(b), "The limit does not exist")
            return close(self.t, b, g.left(x))
        if "sum of" in p:
            x, side, y = re.search(r"approaches (\S+) from the (left|right) and the limit of f\(x\) as x approaches (\S+)\?", p).groups()
            self.t.assertAlmostEqual(g.left(num(y)), g.right(num(y)))
            return close(self.t, b, one(num(x), side) + g.left(num(y)))
        y, x, side = re.search(r"What is f\((\S+)\) minus the limit of f\(x\) as x approaches (\S+) from the (left|right)", p).groups()
        return close(self.t, b, g.value(num(y)) - one(num(x), side))

    def gl_asymptotes(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        a, level = fig["vlines"][0]["x"], fig["hlines"][0]["y"]
        left = max((q for q in line_pieces(fig) if q[-1, 0] <= a), key=lambda q: q[-1, 0])
        rt = min((q for q in line_pieces(fig) if q[0, 0] >= a), key=lambda q: q[0, 0])
        self.t.assertLess(a - left[-1, 0], 1.5)          # each branch runs off the top or bottom of the grid beside the line
        self.t.assertLess(rt[0, 0] - a, 1.5)
        inf = lambda y: "∞" if y >= fig["y_max"] - 1e-6 else "−∞" if y <= fig["y_min"] + 1e-6 else None
        ends = {"left": inf(left[-1, 1]), "right": inf(rt[0, 1])}
        self.t.assertNotIn(None, ends.values())
        if "vertical asymptote" in p:
            return self.t.assertEqual(num(right(b).split("=")[1]), a)
        if tier == "easy":
            return self.t.assertEqual(right(b), ends[re.search(r"from the (left|right)", p).group(1)])
        if tier == "medium":
            far = line_pieces(fig)[-1][-1] if "approaches ∞" in p else line_pieces(fig)[0][0]
            self.t.assertLess(abs(far[1] - level), 0.75)        # the curve has nearly reached the dashed line
            return close(self.t, b, level, tol=0.4)
        only(self.t, b, lambda s: f"is {ends['left']} from the left and {ends['right']} from the right" in s)

    # ---- continuity and differentiability
    def gc_continuity(self, b, tier):
        g, p = Drawn(fig_of(b)), b["prompt"]
        at = lambda s: g.kind(num(s.split("=")[1]))
        if tier == "easy":
            return only(self.t, b, lambda s: at(s) != "cont")
        if tier == "medium":
            want = ("hole", "gap") if "although" in p else ("jump",)
            return only(self.t, b, lambda s: at(s) in want)
        kind = g.kind(num(re.search(r"at x = (\S+) is true", p).group(1)))
        mark = {"gap": "is not defined", "jump": "does not exist", "hole": "are not equal", "cont": "is continuous"}[kind]
        self.t.assertIn(mark, right(b))

    def gd_differentiable(self, b, tier):
        g, p = Drawn(fig_of(b)), b["prompt"]
        if tier == "easy":
            return only(self.t, b, lambda s: g.kind(num(s.split("=")[1])) == "cont"
                        and g.why_not_differentiable(num(s.split("=")[1])) is not None)
        if tier == "medium":
            why = g.why_not_differentiable(num(re.search(r"at x = (\S+)\?", p).group(1)))
            return self.t.assertIn({"break": "has a break", "vertical": "vertical", "corner": "corner"}[why], right(b))
        count = sum(1 for x in g.joins() if g.lo < x < g.hi and g.why_not_differentiable(x))
        close(self.t, b, count)

    def gd_slope_signs(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        f = fit(np.vstack(line_pieces(fig)), 3)
        d1, d2 = f.deriv(), f.deriv(2)
        at = {q["label"]: q["x"] for q in fig["points"]}
        sign = lambda v: "zero" if abs(v) < 0.05 else "positive" if v > 0 else "negative"
        if tier == "easy":
            want = re.search(r"f′\(x\) (positive|negative)", p).group(1)
            return only(self.t, b, lambda s: sign(d1(at[s])) == want)
        if tier == "medium":
            m = re.search(r"both (positive|negative)", p)
            s1, s2 = (m.group(1), m.group(1)) if m else re.search(r"f′\(x\) (\w+) and f″\(x\) (\w+)\?", p).groups()
            return only(self.t, b, lambda s: sign(d1(at[s])) == s1 and sign(d2(at[s])) == s2)

        def ordered(s):
            vals = [d1(at[name]) for name in re.findall(r"f′\((\w)\)", s)]
            return all(v2 - v1 > 0.2 for v1, v2 in zip(vals, vals[1:]))
        only(self.t, b, ordered)

    # ---- the graph of f′
    @staticmethod
    def _interval(s):
        a, b = numbers(s)
        return a, b

    def ga_fprime_extrema(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        nodes = np.array(fig["lines"][0]["points"], dtype=float)
        fp = lambda x: np.interp(x, nodes[:, 0], nodes[:, 1])
        if tier == "easy":
            s = 1 if " f increasing" in p else -1

            def holds(text):
                a, c = self._interval(text)
                return bool(np.all(s * fp(np.linspace(a, c, 203)[1:-1]) > 0))
            return only(self.t, b, holds)
        if tier == "medium":
            s = 1 if "maximum" in p else -1
            return only(self.t, b, lambda t: s * fp(numbers(t)[0] - 0.05) > 0 > s * fp(numbers(t)[0] + 0.05))
        xs = np.linspace(nodes[0, 0], nodes[-1, 0], 20001)
        f = np.concatenate([[0.0], np.cumsum((fp(xs)[1:] + fp(xs)[:-1]) / 2 * np.diff(xs))])
        best = xs[np.argmax(f) if "maximum" in p else np.argmin(f)]
        self.t.assertAlmostEqual(numbers(right(b))[0], best, delta=0.01)

    def ga_fprime_concavity(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        nodes = np.array(fig["lines"][0]["points"], dtype=float)
        fp = lambda x: np.interp(x, nodes[:, 0], nodes[:, 1])
        turns = [nodes[i, 0] for i in range(1, len(nodes) - 1)
                 if (nodes[i, 1] - nodes[i - 1, 1]) * (nodes[i + 1, 1] - nodes[i, 1]) < 0]
        if tier == "easy":
            s = 1 if "concave up" in p else -1

            def holds(text):
                a, c = self._interval(text)
                return bool(np.all(s * np.diff(fp(np.linspace(a, c, 201))) > 0))
            return only(self.t, b, holds)
        if tier == "medium":
            return only(self.t, b, lambda t: sorted(numbers(t)) == sorted(turns))
        close(self.t, b, len(turns))

    def gt_mvt_graph(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        if tier == "easy":
            nodes = dict(map(tuple, fig["lines"][0]["points"]))
            a, c = (num(v) for v in re.search(r"interval (\S+) ≤ x ≤ (\S+)\?", p).groups())
            return close(self.t, b, (nodes[c] - nodes[a]) / (c - a))
        if "guarantees a number c" in p:
            nodes = dict(map(tuple, fig["lines"][0]["points"]))
            a, c = (num(v) for v in re.search(r"with (\S+) < c < (\S+),", p).groups())
            return close(self.t, b, (nodes[c] - nodes[a]) / (c - a))
        if tier == "medium":
            curve, chord = np.array(fig["lines"][0]["points"]), np.array(fig["lines"][1]["points"])
            slope = (chord[1, 1] - chord[0, 1]) / (chord[1, 0] - chord[0, 0])
            roots = (fit(curve, 3).deriv() - slope).roots
            inside = [r.real for r in roots if abs(r.imag) < 1e-7 and chord[0, 0] + 0.05 < r.real < chord[1, 0] - 0.05]
            return close(self.t, b, len(inside))
        g = Drawn(fig)

        def holds(text):
            a, c = self._interval(text)
            joins = [x for x in g.joins() if a <= x <= c]
            return all(g.kind(x) == "cont" for x in joins) and not any(g.why_not_differentiable(x) for x in joins if a < x < c)
        only(self.t, b, holds)

    # ---- areas
    def gi_accumulation(self, b, tier):
        g, p = Area(fig_of(b)), b["prompt"]
        a = num(re.search(r"from t = (\S+) to t = x", p).group(1))
        signed = lambda c: g.integral(a, c) if c >= a else -g.integral(c, a)
        m = re.search(r"What is (?:the value of )?g\((\S+)\)\?", p)
        if m:
            return close(self.t, b, signed(num(m.group(1))))
        m = re.search(r"What is g′\((\S+)\)\?", p)
        if m:
            return close(self.t, b, float(g.f([num(m.group(1))])[0]))
        m = re.search(r"What is g″\((\S+)\)\?", p)
        if m:
            c, h = num(m.group(1)), 1e-4
            return close(self.t, b, float((g.f([c + h])[0] - g.f([c - h])[0]) / (2 * h)))
        xs, run = g.running()
        best = xs[np.argmax(run) if "maximum" in p else np.argmin(run)]
        self.t.assertAlmostEqual(numbers(right(b))[0], best, delta=0.01)

    def gi_ftc_area(self, b, tier):
        g, p = Area(fig_of(b)), b["prompt"]
        if tier == "easy":
            a, c = (num(v) for v in re.search(r"from x = (\S+) to x = (\S+)\?", p).groups())
            return close(self.t, b, g.integral(a, c))
        if tier == "medium":
            a, fa, c = (num(v) for v in re.search(r"If f\((\S+)\) = (\S+), what is f\((\S+)\)\?", p).groups())
            return close(self.t, b, fa + g.integral(a, c))
        sign, k, a, c = re.search(r"\(f\(x\) ([+−]) (\d+)\) from x = (\S+) to x = (\S+)\?", p).groups()
        a, c = num(a), num(c)
        close(self.t, b, g.integral(a, c) + (1 if sign == "+" else -1) * int(k) * (c - a))

    def gm_velocity_motion(self, b, tier):
        g, p = Area(fig_of(b)), b["prompt"]
        if tier == "easy":
            c, h = num(re.search(r"at t = (\S+)\?", p).group(1)), 1e-4
            return close(self.t, b, float((g.f([c + h])[0] - g.f([c - h])[0]) / (2 * h)))
        if tier == "medium":
            turn = [t for t in range(1, int(g.hi)) if g.f([t - 0.01])[0] * g.f([t + 0.01])[0] < 0]
            return only(self.t, b, lambda s: sorted(numbers(s)) == turn)
        s = 1 if "speeding up" in p else -1

        def holds(text):
            a, c = self._interval(text)
            return bool(np.all(s * np.diff(np.abs(g.f(np.linspace(a, c, 201)))) > 0))
        only(self.t, b, holds)

    def gm_velocity_distance(self, b, tier):
        g, p = Area(fig_of(b)), b["prompt"]
        m = re.search(r"from t = 0 to t = (\S+)\?", p)
        if tier == "easy":
            return close(self.t, b, g.integral(0, num(m.group(1))))
        if tier == "medium":
            return close(self.t, b, g.integral(0, num(m.group(1)), absolute=True))
        m = re.search(r"is at x = (\S+)\. What is its position at t = (\S+)\?", p)
        if m:
            return close(self.t, b, num(m.group(1)) + g.integral(0, num(m.group(2))))
        xs, run = g.running()
        best = xs[np.argmax(run) if "to the right" in p else np.argmin(run)]
        self.t.assertAlmostEqual(numbers(right(b))[0], best, delta=0.01)

    def gi_riemann_graph(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        pts = np.array(fig["lines"][0]["points"], dtype=float)
        y = lambda x: float(np.interp(x, pts[:, 0], pts[:, 1]))
        left = sum(2 * y(x) for x in (0, 2, 4, 6))
        rt = sum(2 * y(x) for x in (2, 4, 6, 8))
        trap = sum((y(x) + y(x + 2)) / 2 * 2 for x in (0, 2, 4, 6))
        mid = sum(2 * y(x) for x in (1, 3, 5, 7))
        if tier != "hard":
            kind = re.search(r"Using a (\w+)", p).group(1)
            return close(self.t, b, {"left": left, "right": rt, "trapezoidal": trap, "midpoint": mid}[kind])
        xs = np.linspace(0, 8, 4001)                  # the curve itself, through its 25 drawn points
        ys = np.interp(xs, pts[:, 0], pts[:, 1])
        exact = float(np.sum((ys[1:] + ys[:-1]) / 2 * np.diff(xs)))
        over = {name for name, v in (("left", left), ("right", rt), ("trapezoidal", trap)) if v > exact + 0.02}
        self.t.assertTrue(all(abs(v - exact) > 0.05 for v in (left, rt, trap)))

        def holds(text):
            named = {name for name in ("left", "right", "trapezoidal") if name in text}
            return named == over
        only(self.t, b, holds)

    def gb_area_between(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        fn = {ln["label"]: fit(np.vstack(ln["segments"]) if "segments" in ln else ln["points"], 2) for ln in fig["lines"]}

        def integral(lo, hi, body):
            xs = lo + (hi - lo) * (np.arange(4000) + 0.5) / 4000
            return float(np.sum(body(xs)) * (hi - lo) / 4000)
        true = sum(integral(r["from"], r["to"], lambda x: np.abs(fn["f"](x) - fn["g"](x))) for r in fig["regions"])
        if tier == "hard":
            return close(self.t, b, true, tol=0.03)       # the parabola is refitted from points rounded to two places
        term = re.compile(r"integral from (\S+) to (\S+) of \((\w)\(x\) ([−+]) (\w)\(x\)\) dx")

        def holds(text):
            total = 0.0
            for lo, hi, u, op, w in term.findall(text):
                s = 1 if op == "+" else -1
                total += integral(num(lo), num(hi), lambda x: fn[u](x) + s * fn[w](x))
            return abs(total - true) < 1e-3
        only(self.t, b, holds)

    # ---- slope fields
    @staticmethod
    def _field(fig):
        segs = [e for e in fig["elements"] if e["type"] == "line" and e.get("stroke") == "accent"]
        mids = [((e["from"][0] + e["to"][0]) / 2, (e["from"][1] + e["to"][1]) / 2) for e in segs]
        cols = sorted({round(x) for x, _ in mids})
        rows = sorted({round(y) for _, y in mids})
        out = {}
        for e, (mx, my) in zip(segs, mids):
            x = cols.index(round(mx)) - len(cols) // 2
            y = len(rows) // 2 - rows.index(round(my))               # the canvas runs downward
            out[(x, y)] = math.atan2(-(e["to"][1] - e["from"][1]), e["to"][0] - e["from"][0])
        return out

    def gs_slope_field(self, b, tier):
        field, p = self._field(fig_of(b)), b["prompt"]
        self.t.assertEqual(len(field), 49)
        if tier != "hard":
            def holds(text):
                expr = text.split("=")[1]
                return all(abs(math.atan(ev(expr, x=x, y=y)) - ang) < math.radians(3) for (x, y), ang in field.items())
            return only(self.t, b, holds)
        ys = np.arange(-3, 4)
        slope = np.array([math.tan(field[(0, int(y))]) for y in ys])
        y = num(re.search(r"\(0, (\S+)\)", p).group(1))
        for _ in range(60000):                                       # Euler steps along the drawn slopes
            y += 0.002 * float(np.interp(y, ys, slope))
            if abs(y) > 3.4:
                break
        want = ("y increases without bound" if y > 3.4 else "y decreases without bound" if y < -3.4
                else f"y approaches {str(round(y)).replace('-', '−')}")
        self.t.assertEqual(right(b), want)

    # ---- BC
    def gb_logistic(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        pts = np.array(fig["lines"][0]["points"], dtype=float)
        cap = fig["hlines"][0]["y"]
        self.t.assertGreater(pts[-1, 1], 0.9 * cap)
        self.t.assertLess(pts[-1, 1], cap)
        rate = np.gradient(pts[:, 1], pts[:, 0])
        mid = (pts[:, 1] > 0.15 * cap) & (pts[:, 1] < 0.85 * cap)
        if tier == "easy":
            return close(self.t, b, cap, tol=0.5)
        if tier == "medium":
            half = float(np.interp(cap / 2, pts[:, 1], pts[:, 0]))           # the time at which P is half the limit
            steep = pts[np.argmax(rate)]
            self.t.assertLess(abs(steep[1] - cap / 2), 0.12 * cap)           # and the curve is steepest about there
            return close(self.t, b, half if "what time" in p else cap / 2, tol=0.2 if "what time" in p else 0.5)

        def holds(text):
            body = text.split("=")[1]
            model = np.array([ev(body, k=1.0, P=float(v)) for v in pts[mid, 1]])
            if np.any(model == 0):
                return False
            ratio = rate[mid] / model
            return bool(np.all(ratio > 0)) and float(np.std(ratio) / np.mean(ratio)) < 0.05
        only(self.t, b, holds)

    @staticmethod
    def _oval(fig):
        els = fig["elements"]
        curve = np.array(next(e["points"] for e in els if e["type"] == "polyline"), dtype=float)
        centre = (curve.max(axis=0) + curve.min(axis=0)) / 2
        heads = [e for e in els if e["type"] == "arrow" and e.get("stroke") == "accent"]
        turn = lambda a, c: (a[0] - centre[0]) * (c[1] - a[1]) - (a[1] - centre[1]) * (c[0] - a[0])
        ccw = sum(1 if turn(e["from"], e["to"]) < 0 else -1 for e in heads) > 0     # the canvas runs downward
        closed = curve[:-1]
        order = np.sum(closed[:, 0] * np.roll(closed[:, 1], -1) - np.roll(closed[:, 0], -1) * closed[:, 1]) < 0   # listed counter-clockwise?
        dots = [e for e in els if e["type"] == "circle" and e.get("solid")]
        labels = [e for e in els if e["type"] == "text" and (e["text"] in list("PQRS") or e["text"] == "t = 0")]
        where = {}
        for lb in labels:
            dot = min(dots, key=lambda d: math.hypot(d["cx"] - lb["x"], d["cy"] - lb["y"]))
            where[lb["text"]] = np.array([dot["cx"], dot["cy"]])
        ticks = sorted((float(e["text"].replace("−", "-")), e["x"]) for e in els
                       if e["type"] == "text" and re.fullmatch(r"[−-]?\d+", e["text"]) and abs(e["y"] - centre[1] - 10) < 1.5)
        unit = (ticks[-1][1] - ticks[0][1]) / (ticks[-1][0] - ticks[0][0])

        def travel(pos):
            i = int(np.argmin(np.hypot(*(closed - pos).T)))
            tangent = closed[(i + 1) % len(closed)] - closed[i - 1]
            s = 1 if ccw == order else -1
            return s * tangent[0], -s * tangent[1]                    # (dx, dy) with y upward
        return curve, centre, unit, ccw, where, travel

    def gp_parametric(self, b, tier):
        curve, centre, unit, ccw, where, travel = self._oval(fig_of(b))
        word = lambda v: "positive" if v > 0 else "negative"
        if tier == "easy":
            dx, dy = travel(where["P"])
            return self.t.assertEqual(right(b), f"dx/dt is {word(dx)} and dy/dt is {word(dy)}")
        if tier == "medium":
            vertical = "vertical" in b["prompt"]

            def holds(name):
                dx, dy = travel(where[name])
                return abs(dx) < 0.15 * abs(dy) if vertical else abs(dy) < 0.15 * abs(dx)
            return only(self.t, b, holds)
        start = (where["t = 0"] - centre) * [1, -1] / unit
        reach = (curve.max(axis=0) - curve.min(axis=0)) / 2 / unit

        def holds(text):
            fx, fy = re.fullmatch(r"x = (.+), y = (.+)", text).groups()
            at = lambda t: np.array([ev(fx, t=t), ev(fy, t=t)])
            ts = np.linspace(0, 2 * math.pi, 361)
            path = np.array([at(t) for t in ts])
            first = at(0.1) - at(0)
            turns_ccw = at(0)[0] * first[1] - at(0)[1] * first[0] > 0
            return (np.allclose(at(0), start, atol=0.1) and turns_ccw == ccw
                    and np.allclose(np.abs(path).max(axis=0), reach, atol=0.1))
        only(self.t, b, holds)

    @staticmethod
    def _polar(fig):
        els = fig["elements"]
        rings = sorted(e["r"] for e in els if e["type"] == "circle" and e.get("stroke") == "muted")
        centre = next((e["cx"], e["cy"]) for e in els if e["type"] == "circle" and e.get("stroke") == "muted")
        unit = rings[0]
        curves = [np.array(e["points"], dtype=float) for e in els if e["type"] == "polyline"]
        shade = next((np.array(e["points"], dtype=float) for e in els if e["type"] == "polygon"), None)
        area = None
        if shade is not None:
            x, y = shade[:, 0], shade[:, 1]
            area = abs(float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)) / 2) / unit ** 2
        return centre, unit, curves, area

    def gp_polar_curve(self, b, tier):
        centre, unit, curves, area = self._polar(fig_of(b))
        if tier == "easy":
            drawn = curves[0]

            def holds(text):
                expr = text.split("=")[1]
                ts = np.linspace(0, 2 * math.pi, 1441)
                r = np.array([ev(expr, t=t) for t in ts])
                pts = np.stack([centre[0] + unit * r * np.cos(ts), centre[1] - unit * r * np.sin(ts)], axis=1)
                gap = lambda a, c: max(float(np.min(np.hypot(*(c - q).T))) for q in a)
                return gap(drawn, pts) < 1.5 and gap(pts[::8], drawn) < 9.0
            return only(self.t, b, holds)
        term = re.compile(r"The integral from (\S+) to (\S+) of (.+) dθ")

        def holds(text):
            lo, hi, body = term.fullmatch(text).groups()
            lo, hi = num(lo), num(hi)
            ts = lo + (hi - lo) * (np.arange(4000) + 0.5) / 4000
            value = sum(ev(body, t=t) for t in ts) * (hi - lo) / 4000
            return abs(value - area) < 0.02 * area + 0.03
        only(self.t, b, holds)

    # ---- Precalculus
    def pg_avg_rate(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        if tier == "hard":
            f = fit(np.vstack(line_pieces(fig)), 3)
            d1, d2 = f.deriv(), f.deriv(2)
            rising, faster = re.search(r"is f (\w+) while the rate of change of f is (\w+)\?", p).groups()

            def holds(text):
                a, c = self._interval(text)
                xs = np.linspace(a, c, 23)[1:-1]
                return bool(np.all((d1(xs) > 0) == (rising == "increasing")) and np.all((d2(xs) > 0) == (faster == "increasing")))
            return only(self.t, b, holds)
        nodes = np.array(fig["lines"][0]["points"], dtype=float)
        if tier == "easy":
            a, c = numbers(re.search(r"interval \[(.+)\]\?", p).group(1))
            height = dict(map(tuple, nodes))
            return close(self.t, b, (height[c] - height[a]) / (c - a))
        rates = {(xa, xb): (yb - ya) / (xb - xa) for (xa, ya), (xb, yb) in zip(nodes, nodes[1:])}
        best = (max if "greatest" in p else min)(rates, key=rates.get)
        self.t.assertEqual(tuple(numbers(right(b))), best)
        self.t.assertEqual(sorted(rates.values())[-1 if "greatest" in p else 0], rates[best])
        self.t.assertEqual(list(rates.values()).count(rates[best]), 1)

    def pg_piecewise(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        g = Drawn(fig)
        if tier == "easy":
            return close(self.t, b, g.value(num(re.search(r"What is f\((\S+)\)\?", p).group(1))))
        if tier == "medium":
            level = fig["hlines"][0]["y"]
            count = 0
            for piece in g.pieces:
                xs = np.linspace(piece[0, 0], piece[-1, 0], 2001)
                above = np.interp(xs, piece[:, 0], piece[:, 1]) > level
                count += int(np.sum(above[1:] != above[:-1]))
            self.t.assertFalse(any(abs(q["y"] - level) < 1e-9 for q in fig.get("points", [])))
            return close(self.t, b, count)
        a, c = (num(v) for v in re.search(r"from x = (\S+) to x = (\S+)\?", p).groups())
        close(self.t, b, (g.value(c) - g.value(a)) / (c - a))

    @staticmethod
    def _factors(text):
        """[(root, multiplicity)] of a product such as "(x + 2)²(x − 1)x"."""
        out = []
        for inner, bare, power in re.findall(r"(?:\(x ([+−] \d+)\)|(x))([²³]?)", text):
            root = 0.0 if bare else -float(inner.replace(" ", "").replace("−", "-"))
            out.append((root, {"": 1, "²": 2, "³": 3}[power]))
        return out

    def pg_poly_zeros(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        pieces = line_pieces(fig)
        pts = np.vstack(pieces)
        curve = lambda x: float(np.interp(x, pts[:, 0], pts[:, 1]))
        up_left, up_right = pts[0, 1] > pts[1, 1], pts[-1, 1] > pts[-2, 1]
        inf = lambda up: "∞" if up else "−∞"
        if tier == "easy":
            return self.t.assertEqual(right(b), f"f(x) approaches {inf(up_left)} as x approaches −∞, and f(x) approaches {inf(up_right)} as x approaches ∞")
        if tier == "medium":
            def holds(text):
                body, sign = re.fullmatch(r"f\(x\) = a(.+), with a ([<>]) 0", text).groups()
                roots = self._factors(body)
                model = lambda x: (1 if sign == ">" else -1) * math.prod((x - r) ** m for r, m in roots)
                inside = [q for piece in pieces for q in piece[1:-1] if abs(q[1]) > 0.15]
                zeros = sorted(r for r, _ in roots)
                seen = all(any(r1 < x < r2 for x, _ in inside) for r1, r2 in zip(zeros, zeros[1:]))    # the curve visibly leaves the axis between zeros
                # the curve is on the axis at r: it touches it there, or crosses it within 0.03 (steep crossings are drawn from rounded points)
                at_zero = lambda r: abs(curve(r)) < 0.06 or curve(r - 0.03) * curve(r + 0.03) <= 0
                return (seen and all(at_zero(r) for r, _ in roots) and all((model(x) > 0) == (y > 0) for x, y in inside))
            return only(self.t, b, holds)
        roots = self._factors(re.search(r"f\(x\) = a(.+) is shown", p).group(1))
        mark = fig["points"][0]
        a = mark["y"] / math.prod((mark["x"] - r) ** m for r, m in roots)
        for x, y in pts[::5]:                         # and the whole curve is that polynomial
            if abs(y) < fig["y_max"] - 0.05:          # (points on the edge of the grid are where the curve was cut)
                self.t.assertTrue(touches(lambda t: a * math.prod((t - r) ** m for r, m in roots), x, y), (x, y))
        close(self.t, b, a)

    @staticmethod
    def _branches(fig):
        a = fig["vlines"][0]["x"]
        pieces = line_pieces(fig)
        left = max((q for q in pieces if q[-1, 0] <= a), key=lambda q: q[-1, 0])
        rt = min((q for q in pieces if q[0, 0] >= a), key=lambda q: q[0, 0])
        return a, left, rt

    def pg_rational_asym(self, b, tier):
        fig = fig_of(b)
        a, left, rt = self._branches(fig)
        if tier == "easy":
            return self.t.assertEqual(num(right(b).split("=")[1]), fig["hlines"][0]["y"]) or self.t.assertTrue(right(b).startswith("y"))
        if tier == "medium":
            pts = np.vstack(line_pieces(fig))

            def holds(text):
                top, bottom = re.fullmatch(r"f\(x\) = \((.+)\) / \((.+)\)", text).groups()
                return all(abs(ev(bottom, x=x)) > 1e-9 and touches(lambda t: ev(top, x=t) / ev(bottom, x=t), x, y) for x, y in pts)
            return only(self.t, b, holds)
        word = lambda y: "increases" if y >= fig["y_max"] - 1e-6 else "decreases"
        self.t.assertIn(f"from the left, f(x) {word(left[-1, 1])} without bound", right(b))
        self.t.assertIn(f"from the right, f(x) {word(rt[0, 1])} without bound", right(b))

    def pg_rational_holes(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        a, left, rt = self._branches(fig)
        hole = next(q for q in fig["points"] if q.get("open"))
        pts = np.vstack(line_pieces(fig))
        if tier == "easy":
            return close(self.t, b, hole["x"])
        if tier == "medium":
            def holds(text):
                lead, top, bottom = re.fullmatch(r"f\(x\) = (−?\d*)(.+) / \((.+)\)", text).groups()
                k = {"": 1.0, "−": -1.0}.get(lead) or float(lead.replace("−", "-"))
                top, bottom = dict(self._factors(top)), dict(self._factors(bottom))
                common = {r for r in top if r in bottom and top[r] == bottom[r]}
                model = lambda x: k * math.prod((x - r) ** m for r, m in top.items()) / math.prod((x - r) ** m for r, m in bottom.items())
                return (common == {float(hole["x"])} and set(bottom) - common == {float(a)}
                        and all(abs(x - hole["x"]) < 1e-9 or touches(model, x, y) for x, y in pts))
            return only(self.t, b, holds)

        def sign(x):                                   # the sign of f at x, read from the branch on that side
            branch = left if x < a else rt
            if branch[0, 0] <= x <= branch[-1, 0]:
                return np.sign(np.interp(x, branch[:, 0], branch[:, 1]))
            return np.sign(branch[-1, 1] if x < a else branch[0, 1])
        xs = [x for x in np.linspace(-5.95, 5.95, 239) if abs(x - a) > 0.08 and abs(sign(x)) > 0]
        want = -1 if "< 0" in p else 1
        truth = [sign(x) == want for x in xs]

        def holds(text):
            lo, hi = numbers(text)
            inside = [lo < x < hi for x in xs]
            claim = inside if "or" not in text else [not v and not (abs(x - lo) < 1e-9 or abs(x - hi) < 1e-9) for v, x in zip(inside, xs)]
            near = [min(abs(x - lo), abs(x - hi)) < 0.08 for x in xs]       # the curve is flat on the axis at its zero
            return all(c == t or n for c, t, n in zip(claim, truth, near))
        only(self.t, b, holds)
        # the region asked for does not hold the hole, where f has no value
        lo, hi = numbers(right(b))
        self.t.assertNotEqual(lo < hole["x"] < hi, "or" not in right(b))

    def pg_transform(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        by = {ln["label"]: np.array(ln["points"], dtype=float) for ln in fig["lines"]}
        fp = by["f"]

        def f(x):
            return float(np.interp(x, fp[:, 0], fp[:, 1])) if fp[0, 0] - 1e-9 <= x <= fp[-1, 0] + 1e-9 else float("nan")
        if tier == "hard":
            expr, c = re.search(r"Let g\(x\) = (.+)\. What is g\((\S+)\)\?", p).groups()
            return close(self.t, b, ev(expr, f=f, x=num(c)))
        gp = by["g"]

        def holds(text):
            expr = text.split("= ", 1)[1]
            g = lambda x: ev(expr, f=f, x=x)
            on = all(abs(g(x) - y) < 1e-6 for x, y in gp)
            ends = math.isnan(g(gp[0, 0] - 0.25)) and math.isnan(g(gp[-1, 0] + 0.25))
            return on and ends
        only(self.t, b, holds)

    def pg_exp_log(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        if tier == "easy":
            marks = {(q["x"], q["y"]) for q in fig["points"]}
            return only(self.t, b, lambda s: tuple(numbers(s))[::-1] in marks)
        if tier == "medium":
            pts = np.vstack(line_pieces(fig))
            digit = {"₂": 2, "₃": 3, "₄": 4, "₅": 5}

            def holds(text):
                neg, base, frac, logb, tail = re.fullmatch(r"y = (−?)(?:(\d+)ˣ|\(1/(\d+)\)ˣ|log(.) x)( [+−] \d+)?", text).groups()
                shift = float(tail.replace(" ", "").replace("−", "-")) if tail else 0.0
                if logb:
                    fn = lambda x: (-1 if neg else 1) * math.log(x) / math.log(digit[logb]) + shift
                else:
                    fn = lambda x: (float(base) ** x if base else float(frac) ** -x) + shift
                inner = [q for q in pts if fig["y_min"] + 0.02 < q[1] < fig["y_max"] - 0.02 and (not logb or q[0] > 0)]
                return len(inner) > 5 and all(abs(fn(x) - y) < 0.06 for x, y in inner)
            return only(self.t, b, holds)
        by = {ln.get("label", ""): np.array(ln["points"] if "points" in ln else np.vstack(ln["segments"]), dtype=float) for ln in fig["lines"]}
        base = next(q["y"] for q in fig["points"] if q["x"] == 1)
        for x, y in by["f"]:
            if fig["y_min"] + 0.05 < y < fig["y_max"] - 0.05:
                self.t.assertTrue(touches(lambda t: base ** t, x, y), (x, y))
        for x, y in by["g"]:
            if fig["y_min"] + 0.05 < y < fig["y_max"] - 0.05 and x > 0.05:
                self.t.assertTrue(touches(lambda t: math.log(t) / math.log(base), x, y), (x, y))
        m = re.search(r"What is g\((\d+)\)\?", p)
        if m:
            return close(self.t, b, math.log(float(m.group(1))) / math.log(base), tol=1e-6)
        close(self.t, b, base ** float(re.search(r"g\(x\) = (\d+)\?", p).group(1)), tol=1e-6)

    def pg_sinusoid(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        pts = np.array(fig["lines"][0]["points"], dtype=float)
        hi, lo = pts[:, 1].max(), pts[:, 1].min()
        y = pts[:, 1]
        turn = lambda i, s: (i == 0 or s * y[i] >= s * y[i - 1]) and (i == len(y) - 1 or s * y[i] >= s * y[i + 1])
        peaks = [pts[i, 0] for i in range(len(pts)) if abs(y[i] - hi) < 0.005 and turn(i, 1)]
        troughs = [pts[i, 0] for i in range(len(pts)) if abs(y[i] - lo) < 0.005 and turn(i, -1)]
        period = 2 * min(abs(a - c) for a in peaks for c in troughs)
        if "amplitude" in p:
            return close(self.t, b, (hi - lo) / 2, tol=0.02)
        if "midline" in p:
            return self.t.assertAlmostEqual(num(right(b).split("=")[1]), (hi + lo) / 2, delta=0.02)
        if tier == "medium":
            return close(self.t, b, period, tol=0.02)
        if "Which equation" in p:
            return only(self.t, b, lambda s: all(abs(ev(s.split("= ", 1)[1], x=x) - y) < 0.03 for x, y in pts))
        first = min(x for x in peaks + [peaks[0] + period, peaks[0] + 2 * period] if x > 1e-6)
        close(self.t, b, first, tol=0.02)

    def pg_polar(self, b, tier):
        if tier != "hard":
            return self.gp_polar_curve(b, "easy")
        fig, p = fig_of(b), b["prompt"]
        centre, unit, curves, _ = self._polar(fig)
        total = num(re.search(r"0 ≤ θ ≤ (\S+)\.", p).group(1))
        dist = np.hypot(*(curves[0] - centre).T)
        away = "away from the pole throughout" in p

        def holds(text):
            lo, hi = re.fullmatch(r"(\S+) < θ < (\S+)", text).groups()
            i, j = (round(num(v) / total * (len(dist) - 1)) for v in (lo, hi))
            steps = np.diff(dist[i:j + 1]) * (1 if away else -1)
            return bool(np.all(steps > -0.15) and steps.sum() > 2)
        only(self.t, b, holds)

    def pg_model_fit(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        pts = np.array([(q["x"], q["y"]) for q in fig["points"]], dtype=float)
        if tier == "medium":
            quad = np.polyval(np.polyfit(pts[:, 0], pts[:, 1], 2), pts[:, 0])
            share = 1 - np.sum((pts[:, 1] - quad) ** 2) / np.sum((pts[:, 1] - pts[:, 1].mean()) ** 2)    # R² of a parabola through the residuals
            self.t.assertTrue(share > 0.75 or share < 0.4, share)
            opens_up = np.polyfit(pts[:, 0], pts[:, 1], 2)[0] > 0
            want = ("Yes: the residuals fall above and below 0 with no pattern" if share < 0.4 else
                    "No: the residuals are positive at both ends" if opens_up else "No: the residuals are negative at both ends")
            return only(self.t, b, lambda s: s.startswith(want), want)
        (x0, y0), (x1, y1) = fig["lines"][0]["points"]
        x = num(re.search(r"at x = (\d+)", p).group(1))
        actual = float(pts[pts[:, 0] == x][0, 1])
        residual = actual - (y0 + (y1 - y0) * (x - x0) / (x1 - x0))
        if tier == "easy":
            return close(self.t, b, residual)
        self.t.assertEqual(right(b), f"The line {'over' if residual < 0 else 'under'}estimates the actual value by {abs(residual):g}")


    # ---- the chain rule from graphs, semi-log plots, tangent graphs
    def gd_chain_graphs(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        lines = {ln.get("label") or "f": np.array(ln["points"], dtype=float) for ln in fig["lines"]}
        val = lambda name, x: float(np.interp(x, lines[name][:, 0], lines[name][:, 1]))
        slope = lambda name, x: (val(name, x + 1e-6) - val(name, x - 1e-6)) / 2e-6
        a = num(re.search(r"h′\((\S+)\)\?", p).group(1))
        if tier == "easy":
            inside = re.search(r"Let h\(x\) = f\((.+)\)\. What", p).group(1)
            g = lambda x: ev(inside, x=x)
            return close(self.t, b, (g(a + 1e-6) - g(a - 1e-6)) / 2e-6 * slope("f", g(a)))
        m = re.search(r"h\(x\) = (\[?)([fg])\(([fg])\(x\)\)", p)
        outer, inner = m.group(2), m.group(3)
        u = val(inner, a)
        d = slope(outer, u) * slope(inner, a)
        close(self.t, b, 2 * val(outer, u) * d if m.group(1) else d)

    def pg_semilog(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        pts = np.array([(q["x"], q["y"]) for q in fig["points"]], dtype=float)
        s, c = np.polyfit(pts[:, 0], pts[:, 1], 1)                  # log10 y = c + s x
        plain = lambda text: float(text.replace(",", ""))
        self.t.assertEqual([t["label"] for t in fig["y_ticks"]], ["1", "10", "100", "1,000", "10,000"])
        if tier == "easy":
            want = 10 ** (c + s * num(re.search(r"when x = (\d+)", p).group(1)))
            return only(self.t, b, lambda text: abs(plain(text) - want) < 1e-6 * want, f"y = {want}")
        if tier == "medium":
            def holds(text):
                m = re.match(r"y starts at ([\d,]+) and is (multiplied|divided) by (\d+) each time x increases by (\d+)$", text)
                if not m:
                    return False
                factor = float(m.group(3)) ** (1 if m.group(2) == "multiplied" else -1)
                return abs(plain(m.group(1)) - 10 ** c) < 1e-6 * 10 ** c and abs(factor - 10 ** (s * float(m.group(4)))) < 1e-6
            return only(self.t, b, holds, "the model")
        goal = plain(re.search(r"does y equal ([\d.,]+)\?", p).group(1))
        close(self.t, b, (math.log10(goal) - c) / s)

    def pg_tangent(self, b, tier):
        fig, p = fig_of(b), b["prompt"]
        asym = sorted(v["x"] for v in fig["vlines"])
        period = asym[1] - asym[0]
        if tier == "easy":
            return close(self.t, b, period, tol=0.02)
        if tier == "medium":
            sample = [(x, y) for piece in line_pieces(fig) for x, y in piece if abs(y) < 4.5][::4]
            return only(self.t, b, lambda s: all(abs(ev(s.split("= ", 1)[1], x=x) - y) < 0.08 for x, y in sample), "equation")
        mark = fig["points"][0]

        def holds(text):
            x = num(text)
            k = (x - mark["x"]) / period
            return abs(k - round(k)) < 1e-6 and abs(x) > fig["x_max"]
        only(self.t, b, holds, "a whole number of periods from the marked point, outside the graph")


# --------------------------------------------------------------------------- tests

class StressTests(unittest.TestCase):
    DRAWS = 150

    def test_every_draw_has_four_choices_a_valid_figure_and_no_clash(self):
        norm = lambda t: re.sub(r"\s+", " ", re.sub(r"[^a-z0-9+\-/]+", " ", t.lower().replace("−", "-").replace("–", "-"))).strip()
        for name, fn in FAMILIES.items():
            for tier in TIERS:
                with self.subTest(family=name, tier=tier):
                    answers, seen = set(), {}
                    for body in draws(fn, tier, self.DRAWS, seed=17):
                        helpers.assert_valid_body(self, body, f"{name}/{tier}")
                        texts = [c["text"] for c in body["choices"]]
                        self.assertEqual(len(set(texts)), 4, texts)
                        fig = fig_of(body)
                        self.assertEqual(figures.validate(fig), [])
                        self.assertNotIn("−", fig["alt"])               # ASCII minus: see calc_graphs.plain
                        self.assertIn("graph", body["tags"])
                        answers.add(right(body))
                        # what tools/validate_content.py compares when it looks for near-duplicates
                        sig = "|".join([norm(body["prompt"])] + sorted(map(norm, texts)) + [norm(json.dumps(fig, sort_keys=True))[:160]])
                        full = json.dumps([fig, right(body)], sort_keys=True)
                        self.assertEqual(seen.setdefault(sig, full), full, f"{name}/{tier}: two questions the validator cannot tell apart")
                    self.assertGreaterEqual(len(answers), 2, f"{name}/{tier}: one right answer in every draw")

    def test_tiers_ask_different_things(self):
        from audit import quality_report
        for name, fn in FAMILIES.items():
            forms = {tier: {quality_report.template(b["prompt"]) for b in draws(fn, tier, 40, seed=5)} for tier in TIERS}
            for a in TIERS:
                for c in TIERS:
                    if a < c:
                        self.assertFalse(forms[a] & forms[c], f"{name}: {a} and {c} share a prompt form")

    def test_the_right_answer_is_not_found_by_length_or_rank(self):
        # over all the families together, as an exam would mix them
        longest = shortest = low = high = numeric = total = 0
        for name, fn in FAMILIES.items():
            for tier in TIERS:
                for body in draws(fn, tier, 60, seed=23):
                    texts = [c["text"] for c in body["choices"]]
                    lens = [len(t) for t in texts]
                    r = right(body)
                    total += 1
                    longest += (len(r) == max(lens)) / lens.count(max(lens))
                    shortest += (len(r) == min(lens)) / lens.count(min(lens))
                    try:
                        vals = [num(t) for t in texts]
                    except Exception:
                        continue
                    if len(set(vals)) == 4:
                        numeric += 1
                        low += num(r) == min(vals)
                        high += num(r) == max(vals)
        self.assertLess(longest / total, 0.33)
        self.assertLess(shortest / total, 0.33)
        self.assertLess(abs(low / numeric - 0.25), 0.08)
        self.assertLess(abs(high / numeric - 0.25), 0.08)


class IndependentTests(unittest.TestCase):
    """The answer of every family and tier, recomputed from the figure."""
    DRAWS = 25

    def test_answers_agree_with_a_second_computation_from_the_figure(self):
        check = Check(self)
        for name, fn in FAMILIES.items():
            self.assertTrue(hasattr(check, name), f"{name} has no independent check")
            for tier in TIERS:
                with self.subTest(family=name, tier=tier):
                    for body in draws(fn, tier, self.DRAWS, seed=29):
                        getattr(check, name)(body, tier)


class RegistrationTests(unittest.TestCase):
    def test_calculus_families_are_registered_last_in_their_skills(self):
        used = set()
        for skill, by_tier in calc_topics.FAMILIES.items():
            for tier in TIERS:
                names = [registry.family_name(fn) for fn in by_tier[tier]]
                graphs = [n for n in names if n in FAMILIES]
                used |= set(graphs)
                self.assertEqual(names[len(names) - len(graphs):], graphs, f"{skill}/{tier}: graph families come last")
                self.assertLessEqual(len(graphs) / len(names), 0.4, f"{skill}/{tier}")
        self.assertEqual(used, {registry.family_name(fn) for fn in calc_graphs.GRAPH_FAMILIES})

    def test_precalculus_families_are_registered_last_in_their_skills(self):
        from content_gen import precalc_gen, precalc_topics
        used = set()
        for table in (precalc_topics.FAMILIES, precalc_gen.FAMILIES):
            for skill, by_tier in table.items():
                for tier in TIERS:
                    names = [registry.family_name(fn) for fn in by_tier[tier]]
                    graphs = [n for n in names if n in FAMILIES]
                    used |= set(graphs)
                    self.assertEqual(names[len(names) - len(graphs):], graphs, f"{skill}/{tier}: graph families come last")
                    self.assertLessEqual(len(graphs) / len(names), 0.4, f"{skill}/{tier}")
        self.assertEqual(used, {registry.family_name(fn) for fn in precalc_graphs.GRAPH_FAMILIES})
        self.assertEqual(precalc_gen.FAMILIES["trig_functions"]["easy"][-1].__name__, "tf_triangle_laws")   # shared with the ACT: untouched

    def test_the_preview_fixture_is_current(self):
        from audit import math_graphs
        path = ROOT / "test" / "fixtures" / "math_graphs.json"
        self.assertTrue(path.exists(), "run: python3 tools/audit/math_graphs.py fixture")
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(stored, json.loads(json.dumps(math_graphs.fixture())), "run: python3 tools/audit/math_graphs.py fixture")
        self.assertEqual([e["name"] for e in stored], list(FAMILIES))
        for entry in stored:
            self.assertEqual(figures.validate(entry["figure"]), [], entry["name"])


if __name__ == "__main__":
    unittest.main()
