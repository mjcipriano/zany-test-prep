"""AP Physics 1: every key of a computed question worked out again from the printed question.

The solvers below read the prompt (and the table or graph) as a student does and use none of the
generator's numbers. They cover the calculation families of physics_gen.py and the families of
topics_apphysics1.py. The figure families have theirs in test_physics_figures.py, the multi-step
ones in test_hard_science.py and the formulas in symbols in test_ap_reason.py.
"""
from __future__ import annotations

import math
import random
import re
import unittest
import zlib

from tools.tests.helpers import TOOLS  # noqa: F401  (puts tools/ on the path)
from content_gen import ap_reason_physics, physics_gen, topics_apphysics1, util
from content_gen.ap_core import retrying

N = r"(−?\d[\d,]*(?:\.\d+)?)"
G = 10
SIN, COS = {30: 0.5, 37: 0.6, 53: 0.8}, {30: 0.87, 37: 0.8, 53: 0.6, 60: 0.5}
RHO = 1000


def f(text):
    return float(str(text).replace("−", "-").replace(",", ""))


def rule(pattern, *, table=False):
    """A solver for prompts that match ``pattern``; N stands for a number."""
    def keep(fn):
        RULES.append((re.compile(pattern.replace("#", N)), fn))
        return fn
    return keep


RULES: list = []


def rows(q):
    return [[c for c in r] for r in q["stimulus"]["table"]["rows"]]


def corners(q):
    return [tuple(p) for p in q["stimulus"]["figure"]["lines"][0]["points"]]


def area(points, a, b):
    """Signed area under straight pieces from a to b."""
    out = 0
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        lo, hi = max(x0, a), min(x1, b)
        if hi > lo:
            at = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0)
            out += (at(lo) + at(hi)) / 2 * (hi - lo)
    return out


# ------------------------------------------------------------------ physics_gen: kinematics
@rule(r"(?:moving at # m/s|starts from rest and) accelerates uniformly at # m/s² for # s\. (What is its final speed|How far)")
def _(q, v, a, t, what):
    v = f(v or 0)
    return v + f(a) * f(t) if what[0] == "W" else (v + v + f(a) * f(t)) / 2 * f(t)


rule(r"traveling at # m/s brakes with a constant deceleration of # m/s²\. How far")(lambda q, v, a: f(v) / f(a) * f(v) / 2)
rule(r"dropped from rest.*what is its speed after # s")(lambda q, t: G * f(t))
rule(r"dropped from rest.*how far does it fall in # s")(lambda q, t: G * f(t) / 2 * f(t))
rule(r"thrown straight up at # m/s\. Ignoring air resistance, what maximum height")(lambda q, v: f(v) / G * f(v) / 2)
rule(r"thrown straight up at # m/s and caught at the same height.*how long")(lambda q, v: 2 * f(v) / G)
rule(r"thrown straight up at # m/s from the edge of a cliff # m above")(lambda q, v, h: (f(v) + math.sqrt(f(v) ** 2 + 2 * G * f(h))) / G)
rule(r"rolls off the edge of [a-z ]+? # m high at # m/s.*how long")(lambda q, h, v: math.sqrt(2 * f(h) / G))
rule(r"thrown horizontally at # m/s from a cliff # m high.*how far")(lambda q, v, h: f(v) * math.sqrt(2 * f(h) / G))


@rule(r"horizontal velocity component of # m/s and a vertical component of # m/s.*(how far away|speed at the top|maximum height)")
def _(q, vx, vy, what):
    return {"how": f(vx) * 2 * f(vy) / G, "spe": f(vx), "max": f(vy) ** 2 / 2 / G}[what[:3]]


@rule(r"table shows a cart's velocity at one-second intervals\. (What is the cart's acceleration|How far does the cart travel from t = 0 to t = # s)")
def _(q, what, t):
    v = {f(a): f(b) for a, b in rows(q)}
    return v[1] - v[0] if t is None else (v[0] + v[f(t)]) / 2 * f(t)


@rule(r"What is the cart's displacement from t = 0 to t = # s")
def _(q, t):
    pts = [(f(a), f(b)) for a, b in rows(q)]
    return area(pts, 0, f(t))


rule(r"launched at # m/s at #° above the horizontal\. What is the (horizontal|vertical) component")(lambda q, v, a, w: f(v) * (COS if w[0] == "h" else SIN)[int(f(a))])
rule(r"walks # km east and then # km north")(lambda q, a, b: math.hypot(f(a), f(b)))
rule(r"walks # km east, then # km north, then # km west")(lambda q, a, b, c: math.hypot(f(a) - f(c), f(b)))
rule(r"kicked from level ground at # m/s, #° above the horizontal.*speed # s after")(lambda q, v, a, t: math.hypot(f(v) * COS[int(f(a))], f(v) * SIN[int(f(a))] - G * f(t)))
# ------------------------------------------------------------------ dynamics
rule(r"^A net force of # N acts on an? # kg")(lambda q, F, m: f(F) / f(m))
rule(r"pushed to the right with a force of # N while a friction force of # N")(lambda q, F, r: (f(F) - f(r)) / f(re.search(N + " kg", q["prompt"])[1]))
rule(r"# kg \w+ on a frictionless floor is pulled by a rope with a force of # N directed 37°")(lambda q, m, F: f(F) * 0.8 / f(m))
rule(r"# kg \w+ slides across a level floor. The coefficient of kinetic friction is #\. What is the friction")(lambda q, m, mu: f(m) * G * f(mu))
rule(r"# kg \w+ is pushed across a level floor by a horizontal force of # N\. The coefficient of kinetic friction is #")(lambda q, m, F, mu: f(F) / f(m) - f(mu) * G)
rule(r"sliding at # m/s across a level floor comes to rest.*friction is #\.")(lambda q, v, mu: f(v) ** 2 / 2 / (f(mu) * G))
rule(r"# kg block is on a ramp inclined at #°\. What is the (component|normal)")(lambda q, m, a, w: f(m) * G * (SIN if w[0] == "c" else COS)[int(f(a))])
rule(r"block slides down a frictionless ramp inclined at #°")(lambda q, a: G * SIN[int(f(a))])
rule(r"A block slides down a ramp inclined at #°\. The coefficient of kinetic friction is #")(lambda q, a, mu: G * SIN[int(f(a))] - f(mu) * G * COS[int(f(a))])
rule(r"blocks of mass # kg and # kg are in contact.*force of # N")(lambda q, a, b, F: f(F) / (f(a) + f(b)))
rule(r"A # kg block and an? # kg block are connected.*force of # N pulls the")(lambda q, a, b, F: f(F) * f(b) / (f(a) + f(b)))
rule(r"Masses of # kg and # kg hang from the ends.*(acceleration|tension)")(lambda q, a, b, w: G * (f(a) - f(b)) / (f(a) + f(b)) if w[0] == "a" else 2 * G * f(a) * f(b) / (f(a) + f(b)))
rule(r"at a constant # m/s around a circular track of radius # m")(lambda q, v, r: f(v) ** 2 / f(r))
rule(r"# kg ball on a string moves in a horizontal circle of radius # m at # m/s")(lambda q, m, r, v: f(m) * f(v) ** 2 / f(r))
rule(r"flat curve of radius # m.*road is #\.")(lambda q, r, mu: math.sqrt(f(mu) * G * f(r)))
rule(r"# kg rider passes the bottom of a circular dip of radius # m at # m/s")(lambda q, m, r, v: f(m) * (G + f(v) ** 2 / f(r)))
rule(r"spring constant # N/m is stretched # m from its relaxed length\. What force")(lambda q, k, x: f(k) * f(x))
rule(r"# kg block hangs at rest from a vertical spring with spring constant #")(lambda q, m, k: f(m) * G / f(k))
rule(r"table shows data for a spring\. If an? # kg block")(lambda q, m: f(m) * G / (f(rows(q)[-1][1]) / f(rows(q)[-1][0])))
rule(r"weight of an? # kg object on .*?(?:is|where g =) # (?:N/kg|m/s²)")(lambda q, m, g: f(m) * f(g))


@rule(r"A planet has (.*?)mass and (.*?)radius\. What is the gravitational field")
def _(q, m, r):
    words = {"half": .5, "twice": 2, "three": 3, "four": 4, "eight": 8, "nine": 9, "sixteen": 16, "eighteen": 18, "Earth's": 1, "the": 1}
    k = lambda t: words[t.split()[0]]
    return G * k(m) / k(r) ** 2


rule(r"weighs # N on Earth's surface.*it is (one|two) Earth radi")(lambda q, w, k: f(w) / (2 if k == "one" else 3) ** 2)
rule(r"inside of a vertical loop of radius # m\. What is the minimum speed")(lambda q, r: math.sqrt(G * f(r)))
rule(r"# kg .*passes over the top of a hill shaped like a circular arc of radius # m at # m/s")(lambda q, m, r, v: f(m) * (G - f(v) ** 2 / f(r)))
rule(r"# kg ball on a string moves in a vertical circle of radius # m\. Its speed at the (top|bottom) of the circle is # m/s")(lambda q, m, r, w, v: f(m) * (f(v) ** 2 / f(r) + (-G if w == "top" else G)))
# ------------------------------------------------------------------ energy
rule(r"^A # N horizontal force pushes a \w+ # m across a floor")(lambda q, F, d: f(F) * f(d))
rule(r"rope pulls a \w+ # m along a level floor with a force of # N directed #°")(lambda q, d, F, a: f(F) * f(d) * COS[int(f(a))])
rule(r"is pushed # m across a floor by a horizontal force of # N\. A friction force of # N")(lambda q, d, F, r: (f(F) - f(r)) * f(d))
rule(r"starts from rest at the top of a [\w -]+? # m high\. What is the")(lambda q, h: math.sqrt(2 * G * f(h)))
rule(r"pendulum bob passes through its lowest point at # m/s")(lambda q, v: f(v) ** 2 / 2 / G)
rule(r"# kg block starts from rest and slides down a rough ramp, dropping a vertical height of # m\. Its speed at the bottom is # m/s")(lambda q, m, h, v: f(m) * (G * f(h) - f(v) ** 2 / 2))
rule(r"spring with spring constant # N/m is compressed # m")(lambda q, k, x: f(k) * f(x) ** 2 / 2)
rule(r"# kg block on a frictionless floor is pressed against a spring \(k = # N/m\), compressing it # m")(lambda q, m, k, x: f(x) * math.sqrt(f(k) / f(m)))
rule(r"# kg block sliding at # m/s on a frictionless floor runs into a spring \(k = # N/m\)")(lambda q, m, v, k: f(v) * math.sqrt(f(m) / f(k)))
rule(r"motor does # J of work in # s")(lambda q, W, t: f(W) / f(t))
rule(r"car moves at a steady # m/s\. The forward force.*is # N")(lambda q, v, F: f(v) * f(F))
rule(r"raises a # kg load # m at constant speed in # s")(lambda q, m, h, t: f(m) * G * f(h) / f(t))
# ------------------------------------------------------------------ momentum
rule(r"What is the momentum of a # kg ball moving at # m/s")(lambda q, m, v: f(m) * f(v))
rule(r"# kg cart at rest is pushed by a constant net force for # s and reaches # m/s")(lambda q, m, t, v: f(m) * f(v) / f(t))
rule(r"# kg ball hits a wall at # m/s and rebounds straight back at # m/s")(lambda q, m, a, b: f(m) * (f(a) + f(b)))


@rule(r"# kg cart moving at # m/s collides with and sticks to a stationary # kg cart\. (What is their speed|How much kinetic)")
def _(q, a, v, b, w):
    a, b, v = f(a), f(b), f(v)
    V = a * v / (a + b)
    return V if w[0] == "W" else a * v * v / 2 - (a + b) * V * V / 2


rule(r"# kg cart moving right at # m/s collides head-on with a # kg cart moving left at # m/s")(lambda q, a, u, b, v: (f(a) * f(u) - f(b) * f(v)) / (f(a) + f(b)))
rule(r"# kg skater at rest on frictionless ice throws a # kg ball forward at # m/s")(lambda q, M, m, v: f(m) * f(v) / f(M))
rule(r"Two carts of mass # kg and # kg are held together.*cart moves away at # m/s")(lambda q, a, b, v: f(a) * f(v) / f(b))


@rule(r"table shows the constant net force on a (?:# kg )?cart during two consecutive intervals\. (What is the impulse|What is the total|The cart starts)")
def _(q, m, w):
    J = [f(r[1]) * f(r[2]) for r in rows(q)]
    return J[0] if "impulse" in w else sum(J) / (f(m) if m else 1)


rule(r"A # kg mass is at x = 0 and an? # kg mass is at x = # m")(lambda q, a, b, L: f(b) * f(L) / (f(a) + f(b)))
rule(r"A # kg cart moves right at # m/s and an? # kg cart moves right at # m/s")(lambda q, a, u, b, v: (f(a) * f(u) + f(b) * f(v)) / (f(a) + f(b)))
# ------------------------------------------------------------------ rotation
rule(r"force of # N is applied perpendicular to a wrench, # m")(lambda q, F, r: f(F) * f(r))
rule(r"force of # N is applied to a door # m from its hinges, at an angle of 30°")(lambda q, F, r: f(F) * f(r) / 2)
rule(r"A # N force acts tangentially at a radius of # m.*A # N force acts tangentially at a radius of # m")(lambda q, F, r, H, s: abs(f(F) * f(r) - f(H) * f(s)))
rule(r"A # kg child sits # m from the pivot of a balanced seesaw.*must an? # kg child")(lambda q, a, d, b: f(a) * f(d) / f(b))


@rule(r"meter stick is balanced on a pivot at its center\. An? # N weight hangs # m to the left of the pivot\. What weight must hang # m")
def _(q, w, a, b):
    assert f(a) <= 0.5 and f(b) <= 0.5, "off the end of the stick"
    return f(w) * f(a) / f(b)


rule(r"uniform # m beam weighing # N rests on supports at its two ends\. An? # N crate sits # m from the left")(lambda q, L, W, w, x: f(W) / 2 + f(w) * f(x) / f(L))
rule(r"wheel of radius # m rotates at # rad/s")(lambda q, r, w: f(r) * f(w))


@rule(r"A wheel (?:starting from rest|spinning at # rad/s) speeds up with a constant angular acceleration of # rad/s² for # s\. (What is its final|Through what angle)")
def _(q, w, a, t, what):
    w = f(w or 0)
    return w + f(a) * f(t) if what[0] == "W" else w * f(t) + f(a) * f(t) ** 2 / 2


rule(r"flywheel spinning at # rad/s is brought to rest by a constant angular deceleration of # rad/s²")(lambda q, w, a: f(w) ** 2 / 2 / f(a))
rule(r"net torque of # N·m acts on a wheel with rotational inertia # kg")(lambda q, T, i: f(T) / f(i))
rule(r"A # kg mass is fixed # m from the axis and an? # kg mass is fixed # m from the axis")(lambda q, a, r, b, s: f(a) * f(r) ** 2 + f(b) * f(s) ** 2)
rule(r"solid disk \(mass # kg, radius # m, I = ½MR²\) is pulled with a constant force of # N")(lambda q, m, r, F: 2 * f(F) / f(m) / f(r))
rule(r"# kg ball is attached to the end of a light rod and swung in a circle of radius # m")(lambda q, m, r: f(m) * f(r) ** 2)
rule(r"Two # kg balls are fixed to the ends of a light rod # m long.*axis through (one of|the center)")(lambda q, m, L, w: f(m) * f(L) ** 2 * (1 if w[0] == "o" else 0.5))
rule(r"net torque of # N·m acts on a # kg (hoop|solid disk) of radius # m")(lambda q, T, m, s, r: f(T) / (f(m) * f(r) ** 2 * (1 if s == "hoop" else 0.5)))
rule(r"wheel with rotational inertia # kg·m² spins at # rad/s\. What is its (rotational|angular)")(lambda q, i, w, k: f(i) * f(w) ** 2 / 2 if k[0] == "r" else f(i) * f(w))
rule(r"# kg (hoop|solid disk) \(I = .*?\) rolls without slipping at # m/s")(lambda q, m, s, v: f(m) * f(v) ** 2 / 2 * (2 if s == "hoop" else 1.5))
rule(r"net torque of # N·m turns a wheel, initially at rest, through # rad")(lambda q, T, a: f(T) * f(a))
rule(r"spins at # rad/s with rotational inertia # kg·m²\..*becomes # kg·m²")(lambda q, w, a, b: f(w) * f(a) / f(b))
rule(r"merry-go-round \(I = # kg·m²\) spins freely at # rad/s\. An? # kg child.*edge, # m")(lambda q, i, w, m, r: f(i) * f(w) / (f(i) + f(m) * f(r) ** 2))
rule(r"(hoop|solid disk) \(I = \S+\) starts from rest and rolls without slipping down a hill of height # m")(lambda q, s, h: math.sqrt(2 * G * f(h) / (2 if s == "hoop" else 1.5)))
rule(r"flywheel with rotational inertia # kg·m² has # J")(lambda q, i, K: math.sqrt(2 * f(K) / f(i)))
rule(r"# kg block hangs from a string wrapped around a solid disk pulley of mass # kg.*after falling # m")(lambda q, m, M, h: math.sqrt(2 * f(m) * G * f(h) / (f(m) + f(M) / 2)))
rule(r"torque of # N·m on a shaft turning at # rad/s")(lambda q, T, w: f(T) * f(w))


@rule(r"A (hoop|solid disk|solid sphere|hollow sphere) \(I = .*?\) rolls without slipping\. What fraction")
def _(q, s):
    b = {"hoop": 1, "solid disk": 1 / 2, "solid sphere": 2 / 5, "hollow sphere": 2 / 3}[s]
    return b / (1 + b)


rule(r"comet moves at # km/s at its closest point to a star, # AU away\. At its farthest point it is # AU")(lambda q, v, a, b: f(v) * f(a) / f(b))
rule(r"net torque of # N·m acts on a wheel for # s\. By how much")(lambda q, T, t: f(T) * f(t))
rule(r"net torque of # N·m acts for # s on a wheel \(I = # kg·m²\) that starts at rest")(lambda q, T, t, i: f(T) * f(t) / f(i))
rule(r"A wheel \(I = # kg·m²\) spins at # rad/s\. A brake applies a constant torque of # N·m")(lambda q, i, w, T: f(i) * f(w) / f(T))
# ------------------------------------------------------------------ oscillations and fluids
rule(r"completes one full oscillation every # s")(lambda q, T: 1 / f(T))


@rule(r"mass on a spring oscillates with a period of # s\. The (.*?)\. What is the new period")
def _(q, T, what):
    return f(T) * {"mass is replaced by one four times as large": 2, "mass is replaced by one nine times as large": 3,
                   "spring is replaced by one with four times the spring constant": .5, "amplitude is doubled": 1}[what]


rule(r"# kg block attached to a spring \(k = # N/m\) oscillates.*period")(lambda q, m, k: 2 * math.pi * math.sqrt(f(m) / f(k)))
rule(r"period of a simple pendulum of length # m")(lambda q, L: 2 * math.pi * math.sqrt(f(L) / G))


@rule(r"simple pendulum has a period of # s\. What is its period if (.*?)\?")
def _(q, T, what):
    L = 4 if "four times as long" in what else 9 if "nine times as long" in what else 1 / 4 if "length is reduced to one-fourth" in what else 1
    g = 1 / 4 if "g is one-fourth" in what else 4 if "g is four times" in what else 1
    return f(T) * math.sqrt(L / g)


rule(r"block on a spring \(k = # N/m\) oscillates with amplitude # m on a frictionless surface\. What is the total")(lambda q, k, A: f(k) * f(A) ** 2 / 2)
rule(r"# kg block on a spring \(k = # N/m\) oscillates with amplitude # m")(lambda q, m, k, A: f(A) * math.sqrt(f(k) / f(m)))
rule(r"oscillates with amplitude # m and angular frequency # rad/s\. What is its speed when it is # m")(lambda q, A, w, x: f(w) * math.sqrt(f(A) ** 2 - f(x) ** 2))


@rule(r"x\(t\) = # cos\((\d*\.?\d*)πt\).*What is the (amplitude|period|frequency|block's maximum)")
def _(q, A, w, what):
    w = float(w or 1) * math.pi
    return {"a": f(A), "p": 2 * math.pi / w, "f": w / 2 / math.pi, "b": f(A) * w}[what[0]]


@rule(r"table shows the position of a block on a spring over one complete cycle.*What is the (amplitude|period|frequency|block's maximum)")
def _(q, what):
    t, x = [f(r[0]) for r in rows(q)], [f(r[1]) for r in rows(q)]
    T, A = t[-1], max(x)
    return {"a": A, "p": T, "f": 1 / T, "b": 2 * math.pi * A / T}[what[0]]


rule(r"volume of # m³ and a mass of # kg\. What is its density")(lambda q, V, m: f(m) / f(V))
rule(r"force of # N presses evenly on a surface of area # m²")(lambda q, F, A: f(F) / f(A))
rule(r"gauge pressure \(the pressure due to the water alone\) at a depth of # m")(lambda q, h: G * f(h))
rule(r"absolute pressure at a depth of # m")(lambda q, h: 100 + G * f(h))
rule(r"of volume # m³ is completely submerged in water\. What is the buoyant")(lambda q, V: RHO * f(V) * G)
rule(r"block of density # kg/m³ floats in water\. What percentage")(lambda q, r: f(r) / 10)
rule(r"# kg metal block of volume # m³ hangs from a string")(lambda q, m, V: f(m) * G - RHO * f(V) * G)
rule(r"flows at # m/s through a pipe section of cross-sectional area # cm².*area of # cm²")(lambda q, v, a, b: f(v) * f(a) / f(b))
rule(r"flows at # m/s out of a hose with cross-sectional area # m²\. How long does it take to fill a # m³")(lambda q, v, a, V: f(V) / f(v) / f(a))
rule(r"small hole in its side, # m below the water surface")(lambda q, h: math.sqrt(2 * G * f(h)))
rule(r"speed is # m/s in a wide section and # m/s in a narrow section")(lambda q, a, b: (f(b) ** 2 - f(a) ** 2) / 2)


@rule(r"flows at # m/s through a pipe of cross-sectional area # m²\. What (is the volume|mass of|volume of)(?:.*in # s)?")
def _(q, v, a, w, t):
    return f(v) * f(a) * (RHO if w[0] == "m" else f(t) if t else 1)


rule(r"flows at # m/s through a pipe of cross-sectional area # cm², which then splits into # identical pipes, each of cross-sectional area # cm²")(lambda q, v, a, n, b: f(v) * f(a) / f(n) / f(b))


# ------------------------------------------------------------------ topics_apphysics1: Unit 1
@rule(r"It goes # (\w+) (\w+), then # \w+ (\w+), and then # \w+ (\w+)\. What (is its displacement|are the distance)")
def _(q, a, unit, w1, b, w2, c, w3, what):
    plus = re.search(r"(\w+) is the positive direction", q["prompt"])[1].lower()
    s = lambda w, v: f(v) if w == plus else -f(v)
    d = s(w1, a) + s(w2, b) + s(w3, c)
    return d if what[0] == "i" else f"{f(a) + f(b) + f(c):g} {unit} of distance and a displacement of {d:g} {unit}"


rule(r"Two of them are # N and # N;.*sum of all three is # N")(lambda q, a, b, s: f(s) - f(a) - f(b))
rule(r"with a velocity of # m/s, is struck, and then has a velocity of # m/s")(lambda q, a, b: f(b) - f(a))
rule(r"moves at # m/s relative to the \w+\. .* at # m/s relative to .*?, (against|in) the direction in which")(lambda q, u, v, w: f(u) + f(v) if w == "in" else abs(f(u) - f(v)))
rule(r"Car A drives east at # m/s and Car B drives (east|west) at # m/s")(lambda q, a, w, b: f(a) - f(b) * (1 if w == "east" else -1))


@rule(r"A truck drives along a straight road at # m/s\. A car # m behind it follows in the same direction at # m/s.*(How long|How far)")
def _(q, v, d, u, w):
    t = f(d) / (f(u) - f(v))
    return t if w == "How long" else f(u) * t


# ------------------------------------------------------------------ Unit 2
rule(r"on a line: # kg at x = 0, # kg at x = # m and # kg at x = # m")(lambda q, a, b, x, c, y: (f(b) * f(x) + f(c) * f(y)) / (f(a) + f(b) + f(c)))
rule(r"# kg at the origin, # kg at x = # m on the x-axis and # kg at y = # m")(lambda q, a, b, x, c, y: (f(b) * f(x) / (f(a) + f(b) + f(c)), f(c) * f(y) / (f(a) + f(b) + f(c))))
rule(r"A # kg object lies on the x-axis at x = # m, and an? # kg object on the y-axis at y = # m\. Where must an? # kg")(lambda q, a, x, b, y, c: (-f(a) * f(x) / f(c), -f(b) * f(y) / f(c)))
rule(r"One pulls north with # N and one pulls east with # N")(lambda q, a, b: math.hypot(f(a), f(b)))
rule(r"weighs # N hangs at rest from two ropes of equal length\. Each rope makes an angle of #°")(lambda q, W, a: f(W) / 2 / SIN[int(f(a))])
rule(r"weighs # N hangs at rest from a ring.*at #° above the horizontal.*tension in the (level|slanted)")(lambda q, W, a, w: f(W) / SIN[int(f(a))] * (COS[int(f(a))] if w == "level" else 1))


rule(r"Block A pushes on Block B with # N\. With what force does Block B push on Block A")(lambda q, F: f(F))
rule(r"^Block A \(# kg\) and Block B \(# kg\) .*level force of # N")(lambda q, a, b, F: f(F) * f(b) / (f(a) + f(b)))


@rule(r"Blocks A \(# kg\), B \(# kg\) and C \(# kg\).*level force of # N\. With what force does Block (B|C) push back")
def _(q, a, b, c, F, who):
    a, b, c = f(a), f(b), f(c)
    return f(F) / (a + b + c) * (b + c if who == "B" else c)


@rule(r"A # kg person stands on a scale in an elevator that (?:accelerates (upward|downward)|is moving (up|down) and (speeding up|slowing down)) at # m/s²")
def _(q, m, way, going, change, a):
    up = way == "upward" if way else (going == "up") == (change == "speeding up")
    return f(m) * (G + (f(a) if up else -f(a)))


@rule(r"the scale reads (.*?) of what it reads when the elevator is at rest")
def _(q, k):
    words = {"three fourths": 3 / 4, "one half": 1 / 2, "four fifths": 4 / 5, "three fifths": 3 / 5}
    k = words[k] if k in words else f(k[:-1]) / 100 if k.endswith("%") else f(k.split("/")[0]) / f(k.split("/")[1])
    return f"{abs(k - 1) * G:.3g} m/s², {'up' if k > 1 else 'down'}"


@rule(r"A # kg crate is at rest on a level floor.*static friction is # and the coefficient of kinetic friction is #\. Someone pushes it with a level force of # N(.*?)Use g")
def _(q, m, s, k, P, rest):
    limit, P = f(s) * f(m) * G, f(P)
    if "What happens" in rest:
        return f"It slides, and friction is {f(k) * f(m) * G:g} N" if P > limit else f"It stays at rest, and friction is {P:g} N"
    assert P < limit
    return P


@rule(r"Students pull a # kg crate along a level floor.*(?:coefficient of (static|kinetic) friction|pull is # N)")
def _(q, m, w, P):
    pts = corners(q)
    top, slide = max(y for _, y in pts), pts[-1][1]
    return (f(P) - slide) / f(m) if P else (top if w == "static" else slide) / f(m) / G


rule(r"In # s its speed grows steadily from # m/s to # m/s\. What is its tangential")(lambda q, t, a, b: (f(b) - f(a)) / f(t))
rule(r"circular track of radius # m\. At one moment its speed is # m/s and is growing at # m/s²")(lambda q, r, v, a: math.hypot(f(v) ** 2 / f(r), f(a)))


@rule(r"a car drives (clockwise|counterclockwise) around a level circular track and is (speeding up|slowing down)\. At the moment when it is at the (\w+?)ernmost point")
def _(q, turn, change, side):
    place = {"north": (0, 1), "south": (0, -1), "east": (1, 0), "west": (-1, 0)}[side]
    x, y = place
    v = (y, -x) if turn == "clockwise" else (-y, x)               # at the top, clockwise is toward the east
    s = 1 if change == "speeding up" else -1
    ax, ay = -x + s * v[0], -y + s * v[1]
    return "Toward the " + ("north" if ay > 0 else "south") + ("east" if ax > 0 else "west")


rule(r"A curve in a road has a radius of # m\. It is to be banked so that a car at # m/s")(lambda q, r, v: f(v) ** 2 / f(r) / G)
rule(r"A # kg ball on a light string swings around in a level circle, and the string makes an angle of #° with the vertical\. What is the size of the net")(lambda q, m, a: f(m) * G * SIN[int(f(a))] / COS[int(f(a))])


@rule(r"second curve for cars at (half|twice|three times|one and a half times) that speed")
def _(q, k):
    return f"{ {'half': .5, 'twice': 2, 'three times': 3, 'one and a half times': 1.5}[k] ** 2:.3g} times"


@rule(r"radii of the orbits of four moons of one planet\. Which moon (takes the longest|moves with the greatest)")
def _(q, w):
    r = {n: f(x) for n, x in rows(q)}
    return (max if "longest" in w else min)(r, key=r.get)


rule(r"has an orbit of radius # thousand km and a period of # days?\. .* radius of # thousand km")(lambda q, a, T, b: f(T) * (f(b) / f(a)) ** 1.5)


@rule(r"Three of the four objects in the table go around the same planet")
def _(q):
    k = {n: f(T) ** 2 / f(r) ** 3 for n, r, T in rows(q)}
    return next(n for n in k if sum(abs(k[n] / x - 1) < 0.01 for x in k.values()) == 1)


@rule(r"Which of the four diagrams shows the forces on")
def _(q):
    """Net force and the forces that must be there, from the words; the arrows from the figure."""
    want = {"at rest on a level table": ({"Fg", "FN"}, (0, 0)), "at a constant velocity": ({"Fg", "FN", "FT", "Ff"}, (0, 0)), "still rising": ({"Fg"}, (0, -1)),
            "over rough, level snow": ({"Fg", "FN", "Ff"}, (-1, 0)), "slides down a smooth ramp": ({"Fg", "FN"}, (-1, -1)), "still speeding up": ({"Fg", "Fd"}, (0, -1)),
            "slides up a rough ramp": ({"Fg", "FN", "Ff"}, (-1, -1)), "moving down and slowing": ({"Fg", "FN"}, (0, 1)), "upside down at the top": ({"Fg", "FN"}, (0, -1)), "held against a wall": ({"Fg", "FN", "Ff", "Fp"}, (0, 0))}
    names, net = next(v for k, v in want.items() if k in q["prompt"])
    els = q["stimulus"]["figure"]["elements"]
    dots = [(e["cx"], e["cy"]) for e in els if e["type"] == "circle"]
    good = []
    for i, dot in enumerate(dots):
        arrows = [e for e in els if e["type"] == "force" and e["from"][1] == dot[1] and abs(e["from"][0] - dot[0]) < 9]
        x = sum(e["length"] * math.cos(math.radians(e["angle"])) for e in arrows)
        y = sum(e["length"] * math.sin(math.radians(e["angle"])) for e in arrows)
        way = tuple(0 if abs(v) < 4 else 1 if v > 0 else -1 for v in (x, y))
        down = all(e["angle"] == 270 for e in arrows if e["label"] == "Fg")
        slant = all(e["angle"] == (127 if "ramp" in q["prompt"] else e["angle"]) for e in arrows if e["label"] == "FN")
        above = "upside down" not in q["prompt"] or all(e["angle"] == 270 for e in arrows)
        rub = "slides up a rough" not in q["prompt"] or all(e["angle"] == 217 for e in arrows if e["label"] == "Ff")       # against the motion
        if {e["label"] for e in arrows} == names and way == net and down and slant and above and rub:
            good.append(f"Diagram {i + 1}")
    assert len(good) == 1, (q["prompt"], good)
    return good[0]


# ------------------------------------------------------------------ Unit 3
@rule(r"mass and the speed of four objects\. Which one has the greatest kinetic")
def _(q):
    return max(rows(q), key=lambda r: f(r[1]) * f(r[2]) ** 2)[0]


rule(r"A # kg \w+ \w+ through a train at # m/s relative to the train, toward the (front|back)\. The train moves at # m/s")(lambda q, m, v, w, V: f(m) / 2 * (f(V) + (f(v) if w == "front" else -f(v))) ** 2)
rule(r"does # J of work and brings a cart from rest to # m/s.*from # m/s to # m/s")(lambda q, W, v, a, b: f(W) * (f(b) ** 2 - f(a) ** 2) / f(v) ** 2)
rule(r"A # kg box is pushed up a ramp that is # m long and # m high")(lambda q, m, L, h: -f(m) * G * f(h))


@rule(r"opposite one, # m, or along the two walls, # m and then # m\. The friction force on it is # N on either path\. (How much more|How much energy)")
def _(q, c, a, b, F, w):
    return f(F) * (f(a) + f(b) - (f(c) if w == "How much more" else 0))


rule(r"rough ramp with # J of kinetic energy\. It slides # m.*friction force is # N")(lambda q, K, L, F: f(K) - 2 * f(L) * f(F))
rule(r"energy of a probe and a planet is # GJ when the probe is # thousand km.*What is it when the probe is # thousand km")(lambda q, U, a, b: f(U) * f(a) / f(b))
rule(r"energy of a probe and a planet is # GJ when the probe is # thousand km.*By how much does it change when the probe moves out to # thousand km")(lambda q, U, a, b: f(U) * f(a) / f(b) - f(U))
rule(r"rock is at rest # thousand km .* is # GJ\..*when it is # thousand km")(lambda q, a, U, b: f(U) - f(U) * f(a) / f(b))


@rule(r"Three small spheres(?:, each of mass (\w+),| with masses (\w+), (\w+) and (\w+)) lie (on a line|at the corners)")
def _(q, same, a, b, c, where):
    m = [int(x[:-1] or 1) for x in ([same] * 3 if same else [a, b, c])]
    r = [1, 1, 2 if "line" in where else 1]
    return ("Gm²/d", -(m[0] * m[1] / r[0] + m[1] * m[2] / r[1] + m[0] * m[2] / r[2]))


# ------------------------------------------------------------------ Unit 4
@rule(r"The graph shows the momentum of a .*?(?:Its mass is # kg\. )?What is (the net force|the average net force|its acceleration).*? t = #(?: s)? to t = # s")
def _(q, m, w, a, b):
    p = dict(corners(q))
    return (p[f(b)] - p[f(a)]) / (f(b) - f(a)) / (f(m) if m else 1)


@rule(r"The graph shows the momentum of a .*During which interval is the size of the net force")
def _(q):
    p = corners(q)
    (a, _y), (b, _z) = max(zip(p, p[1:]), key=lambda s: abs(s[1][1] - s[0][1]) / (s[1][0] - s[0][0]))
    return f"From t = {a:g} s to t = {b:g} s"


rule(r"a # kg puck moves east at # m/s and hits a # kg puck at rest.*velocity component of # m/s")(lambda q, a, v, b, u: f(a) * f(u) / f(b))
rule(r"a # kg lump of clay moving east at # m/s and a # kg lump moving north at # m/s")(lambda q, a, u, b, v: math.hypot(f(a) * f(u), f(b) * f(v)) / (f(a) + f(b)))


@rule(r"a # kg puck moving at # m/s along the \+x direction hits a # kg puck at rest.*speed u at #° above.*speed w at #° below")
def _(q, a, v, b, A, B):
    m = lambda x: "" if f(x) == 1 else x
    return f"{f(a) * f(v):g} = {m(a)}u cos {A}° + {m(b)}w cos {B}° and 0 = {m(a)}u sin {A}° − {m(b)}w sin {B}°"


@rule(r"Cart 1 \(# kg\) moves to the right at # m/s on a smooth track and hits Cart 2 \(# kg\).*?(?:In which trial was the collision (perfectly inelastic|elastic)|How much kinetic energy is lost in Trial (\d))")
def _(q, a, v, b, kind, n):
    a, b, v = f(a), f(b), f(v)
    t = [(f(r[1]), f(r[2])) for r in rows(q)]
    for x, y in t:
        assert abs(a * x + b * y - a * v) < 1e-9 and y >= x, "momentum, or one cart through the other"
        assert a * x * x + b * y * y <= a * v * v + 1e-9, "energy from nowhere"
    if n:
        x, y = t[int(n) - 1]
        return (a * v * v - a * x * x - b * y * y) / 2
    fit = [i for i, (x, y) in enumerate(t) if (x == y if kind[0] == "p" else abs(a * x * x + b * y * y - a * v * v) < 1e-9)]
    assert len(fit) == 1
    return f"Trial {fit[0] + 1}"


# ------------------------------------------------------------------ Unit 5 and 6
rule(r"A wheel of radius # m turns through # rad about a fixed axle\. How far does a point (halfway|on the rim)")(lambda q, r, a, w: f(r) * f(a) * (0.5 if w == "halfway" else 1))
rule(r"Two wheels, of radius # cm and # cm,.*The # cm wheel turns at # rad/s\. What is the angular speed of the # cm")(lambda q, a, b, c, w, d: f(c) * f(w) / f(d))
rule(r"A wheel of radius # m starts from rest and turns faster.*acceleration of # rad/s²\. .* after # s")(lambda q, r, a, t: f(r) * (f(a) * f(t)) ** 2)
rule(r"A # kg object has a rotational inertia of # kg·m² about an axis through its center of mass\. .* axis # m away")(lambda q, m, i, d: f(i) + f(m) * f(d) ** 2)
rule(r"A # kg \w+ has a rotational inertia of # kg·m² about an axis through its handle\. Its center of mass is # m")(lambda q, m, i, d: f(i) - f(m) * f(d) ** 2)
rule(r"A # kg object has a rotational inertia of # kg·m² about an axis A that is # m from its center of mass\. Axis B is parallel to A and # m")(lambda q, m, i, a, b: f(i) - f(m) * f(a) ** 2 + f(m) * f(b) ** 2)


@rule(r"The graph shows the net torque on a .*?(?:work does the torque do from #(?: rad)? to # rad|inertia is # kg·m², and it starts from rest\. What is its angular speed when it has turned through # rad)")
def _(q, a, b, i, end):
    return math.sqrt(2 * area(corners(q), 0, f(end)) / f(i)) if i else area(corners(q), f(a), f(b))


BETA = {"½MR²": 1 / 2, "MR²": 1, "⅖MR²": 2 / 5, "⅔MR²": 2 / 3}


@rule(r"The graph shows the speed v of its center and the product of R.*(At what time|At what speed|What is its angular speed|How high)")
def _(q, what):
    a, b = (li["points"] for li in q["stimulus"]["figure"]["lines"])
    t, v = next(p for p in a if p in b)
    if what[0] == "A":
        return t if "time" in what else v
    return v / f(re.search(r"R = " + N, q["prompt"])[1]) if what[0] == "W" else v * v * (1 + BETA[re.search(r"inertia is (\S+)\.", q["prompt"])[1]]) / 2 / G


@rule(r"^A (?:# kg )?round object .*The bar chart shows.*(How much|Which object|How high|Through what vertical)")
def _(q, m, what):
    trans, rot = q["stimulus"]["figure"]["bars"]["series"][0]["values"]
    if what[0] == "W":
        return next(c["text"] for c in q["choices"] if abs(BETA[c["text"].split("I = ")[1]] - rot / trans) < 1e-9)
    return trans + rot if what == "How much" else (trans if what == "How high" else trans + rot) / f(m) / G


rule(r"A # kg \w+ \w+ in a straight line at # m/s over smooth ice\. The line passes # m from a post")(lambda q, m, v, d: f(m) * f(v) * f(d))
rule(r"A # kg \w+ \w+ in a straight line at # m/s over smooth ice\. At one moment the \w+ is # m from a post, and the velocity makes an angle of #°")(lambda q, m, v, r, a: f(m) * f(v) * f(r) * SIN[int(f(a))])
rule(r"Its rotational inertia about the pivot is # kg·m²\. A # kg puck sliding at # m/s, at a right angle to the rod, hits it # m")(lambda q, i, m, v, d: f(m) * f(v) * f(d) / (f(i) + f(m) * f(d) ** 2))
rule(r"A satellite moves around a planet in a circle at # km/s.*to escape")(lambda q, v: f(v) * math.sqrt(2))
rule(r"At a certain distance from a planet the escape speed is # km/s")(lambda q, v: f(v) / math.sqrt(2))


@rule(r"The escape speed from the surface of a planet is # km/s\. A second planet has (the same|# times the) mass and (the same|# times the) radius")
def _(q, v, w, m, x, r):
    return f(v) * math.sqrt(f(m or 1) / f(r or 1))


rule(r"The escape speed from the surface of a planet with no air is # km/s\. A probe is launched straight up from the surface at # km/s")(lambda q, e, v: math.sqrt(f(v) ** 2 - f(e) ** 2))
# ------------------------------------------------------------------ Unit 7 and 8
rule(r"At x = # cm the net force on it is # N\. What is the net force on it at x = # cm")(lambda q, x, F, y: f(F) * f(y) / f(x))


@rule(r"net force on four objects at four positions\. Which object can move in simple harmonic")
def _(q):
    x = [-2, -1, 1, 2]
    fit = [r[0] for r in rows(q) if len({f(v) / p for v, p in zip(r[1:], x)}) == 1 and f(r[1]) > 0]
    assert len(fit) == 1
    return f"Object {fit[0]}"


@rule(r"spring is # cm long when nothing hangs on it\. With a # kg block hanging at rest it is # cm long\. The block is pulled down until the spring is # cm long and is let go\. (How long|What is the size of the net force|What is the size of the acceleration)")
def _(q, L, m, eq, low, w):
    L, m, eq, low = map(f, (L, m, eq, low))
    k = m * G / (eq - L)                                            # N per cm
    return 2 * eq - low if w == "How long" else k * (low - eq) / (1 if "force" in w else m)


SHAPES = {"starts at its highest": "cos", "starts at its lowest": "-cos", "zero and rises": "sin", "zero and falls": "-sin"}


@rule(r"A block on a spring moves back and forth on a smooth, level table\. (.*?) Which of the four sketches could show (?:its|the) (position|velocity|acceleration|net force)")
def _(q, start, what):
    x = {"greatest positive": lambda t: math.cos(t), "greatest negative": lambda t: -math.cos(t), "in the positive": lambda t: math.sin(t), "in the negative": lambda t: -math.sin(t)}
    pos = next(g for k, g in x.items() if k in start)
    h = 1e-4
    val = {"position": pos, "velocity": lambda t: (pos(t + h) - pos(t - h)) / 2 / h}.get(what, lambda t: (pos(t + h) - 2 * pos(t) + pos(t - h)) / h / h)
    kind = "cos" if val(0) > .5 else "-cos" if val(0) < -.5 else "sin" if val(.5) > 0 else "-sin"
    alt = q["stimulus"]["figure"]["alt"].split(". ")
    return next(a.split(":")[0] for a in alt if any(k in a and v == kind for k, v in SHAPES.items()))


@rule(r"samples of two materials, A and B, and plot them\. What is the density of Material (A|B)")
def _(q, w):
    line = next(li for li in q["stimulus"]["figure"]["lines"] if li["label"] == w)
    return line["points"][-1][1] / line["points"][-1][0]


rule(r"A tank holds # m³ of a liquid of density # kg/m³\. Then # m³ of a liquid of density #")(lambda q, a, p, b, r: (f(a) * f(p) + f(b) * f(r)) / (f(a) + f(b)))
rule(r"volume of # m³ holds # m³ of a liquid of density # kg/m³ and is filled up with a liquid of density #")(lambda q, V, a, p, r: f(a) * f(p) + (f(V) - f(a)) * f(r))


@rule(r"hollow \w+ ball has a volume of # cm³ and a mass of # g\. The density of \w+ is # g/cm³(\. What is the volume of the empty|, and the density of water)")
def _(q, V, m, r, w):
    d = f(m) / f(V)
    return f(V) - f(m) / f(r) if "empty" in w else f"It {'rises' if d < 1 else 'sinks'}, because its mean density is {d:.3g} g/cm³"


@rule(r"An object with a mass of # kg and a volume of # m³ is held completely under water and then let go\. What is (the net force|the size of its acceleration)")
def _(q, m, V, w):
    net = RHO * f(V) * G - f(m) * G
    return f"{abs(net):g} N, {'upward' if net > 0 else 'downward'}" if "force" in w else abs(net) / f(m)


rule(r"floats in water with #% of its volume under the surface\. In a second liquid, of density # kg/m³")(lambda q, p, r: f(p) * RHO / f(r))
rule(r"floats in water with #% of its volume under the surface\. In a second liquid #% of")(lambda q, a, b: RHO * f(a) / f(b))
rule(r"vertical pipe that has the same width all the way")(lambda q: "The speed is the same and the pressure is lower")
rule(r"flows at # m/s through a pipe of constant width\. At one point its pressure is # kPa\. What is its pressure at a point # m (higher|lower)")(lambda q, v, P, h, w: f(P) + (-G if w == "higher" else G) * f(h))
rule(r"flows at # m/s through a pipe on an upper floor of a building, where the pressure is # kPa\. The pipe goes down # m to the ground floor and is there only 1/# as large")(lambda q, v, P, h, k: f(P) + G * f(h) - ((f(k) * f(v)) ** 2 - f(v) ** 2) / 2)

# Factors in words
FACTOR = {"twice": 2, "doubled": 2, "three times": 3, "tripled": 3, "four times": 4, "quadrupled": 4}
SAID = {4: "four times", 9: "nine times", 16: "sixteen times", 2: "twice", 3: "three times"}
rule(r"car's speed becomes (twice|three times|four times) as great")(lambda q, k: f"{SAID[FACTOR[k] ** 2]} as large")
rule(r"spring is stretched (twice|three times|four times) as far")(lambda q, k: f"{SAID[FACTOR[k] ** 2]} as large")
rule(r"initial speed is (doubled|tripled|quadrupled), how does the stopping distance")(lambda q, k: f"It becomes {SAID[FACTOR[k] ** 2]} as long")
rule(r"new circular orbit with # times the radius\. How does its new orbital speed")(lambda q, k: f"1/{math.isqrt(int(f(k)))} as large")
rule(r"in a circle with # times the radius\. What is the second moon's period")(lambda q, k: f"{round(f(k) ** 1.5)}T")
rule(r"distance between their centers is (multiplied|divided) by #")(lambda q, w, k: f"1/{int(f(k)) ** 2} as large" if w[0] == "m" else f"{SAID[int(f(k)) ** 2]} as large")
rule(r"pipe whose diameter (narrows|widens) to (?:1/)?#")(lambda q, w, k: f"It becomes {SAID[int(f(k)) ** 2]} as fast" if w[0] == "n" else f"It becomes 1/{int(f(k)) ** 2} as fast")
rule(r"carts of mass m and #m are pushed apart")(lambda q, k: f"The lighter cart has {SAID[int(f(k))]} as much kinetic energy")

# Questions whose answer is a choice of words with no number to work out: read by hand (content/reviews/log).
WORDS = re.compile(r"What happens to the velocity of the system's center of mass|what does the slope|What does the area|which change|What happens to|How do their speeds|In what order|Which reaches|"
                   r"In the narrow section|In the constriction|Which of the four sketches could show its|Which of the four sketches could show the", re.I)


def value(option):
    """The number an option states, π and fractions included; None if it states no single number."""
    t = str(option).replace(",", "").replace("−", "-")
    if m := re.fullmatch(r"(-?)(\d*\.?\d*)π .*", t):
        return float(m[1] + (m[2] or "1")) * math.pi
    if m := re.fullmatch(r"(-?)(\d*)Gm²/(?:d|\((\d+)d\))", t):
        return float(m[1] + (m[2] or "1")) / float(m[3] or 1)
    if m := re.fullmatch(r"(\d+)/(\d+)", t):
        return float(m[1]) / float(m[2])
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)\s*(?:%|[^\d\s(].*)?", t)
    return float(m[1]) if m else None


class SolvedFromThePrompt(unittest.TestCase):
    DRAWS, maxDiff = 80, None

    def families(self):
        for skill, tiers in physics_gen.FAMILIES.items():
            for tier, fns in tiers.items():
                for fn in fns:
                    if fn.__name__[:3] in ("kn_", "fd_", "we_", "mo_", "tr_", "re_", "os_", "fl_") and not fn.__name__.endswith("_concepts"):
                        yield fn, tier
        for _skill, fn, counts in topics_apphysics1.COURSE["apphysics1"]:
            for tier in counts if isinstance(counts, dict) else ("easy", "medium", "hard"):
                yield retrying(fn), tier

    def test_every_key(self):
        util.set_option_count(4)
        unread, solved = {}, 0
        for fn, tier in self.families():
            rng = random.Random(zlib.crc32(f"solve/{fn.__name__}/{tier}".encode()))
            for _ in range(self.DRAWS):
                q = fn(rng, tier)
                right = next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"])
                texts = [c["text"] for c in q["choices"]]
                self.assertEqual(len(set(texts)), 4, q["prompt"])
                asked = re.sub(r"\b([Aa])n (?=\d)", r"\1 ", q["prompt"])                        # an 8 kg box
                hit = next(((m, solve) for pattern, solve in RULES if (m := pattern.search(asked))), None)
                if hit is None:
                    if not WORDS.search(q["prompt"]):
                        unread[q["prompt"][:150]] = fn.__name__
                    continue
                solved += 1
                want = hit[1](q, *hit[0].groups())
                with self.subTest(family=fn.__name__, prompt=q["prompt"], key=right):
                    if isinstance(want, tuple) and want[0] == "Gm²/d":
                        self.assertAlmostEqual(value(right), want[1], 6)
                        near = [t for t in texts if t != right and "d²" not in t and value(t) is not None and abs(value(t) - want[1]) < 1e-6]
                    elif isinstance(want, tuple):
                        a, b = (f(x) for x in re.findall(N, right))
                        self.assertLess(abs(a - want[0]) + abs(b - want[1]), 0.02)
                        near = []
                    elif isinstance(want, str):
                        self.assertEqual(right.replace("−", "-").replace(",", ""), want.replace("−", "-").replace(",", ""))
                        near = []
                    else:
                        self.assertLessEqual(abs(value(right) - want), 0.006 * abs(want) + 1e-9)
                        near = [t for t in texts if t != right and value(t) is not None and abs(value(t) - want) <= 0.015 * abs(want)]
                    self.assertEqual(near, [], "a second option as good as the key")
        self.assertEqual(unread, {}, "prompts that no solver reads")
        self.assertGreater(solved, 12000)

    def test_no_collision_makes_energy(self):
        """Two pucks after an off-center hit: with the momentum shared as the question says, the kinetic energy is at most
        what the first puck brought. (A 5 kg puck once sent a 1 kg puck off with twice its own energy.)"""
        seen = {"easy": 0, "hard": 0}
        for tier in seen:
            rng = random.Random(f"energy/{tier}")
            for _ in range(200):
                p = retrying(topics_apphysics1.two_directions)(rng, tier)["prompt"]
                if tier == "easy":
                    m1, v, m2, y = (f(x) for x in re.search(r"a # kg puck moves east at # m/s and hits a # kg puck at rest.*component of # m/s".replace("#", N), p).groups())
                    after = (m1 * y) ** 2 / 2 / m1 + (m1 * y) ** 2 / 2 / m2 + (m1 * v) ** 2 / 2 / (m1 + m2)       # least when they share the eastward velocity
                else:
                    m1, v, m2, a, b = (f(x) for x in re.search(r"a # kg puck moving at # m/s along.*hits a # kg puck.*speed u at #° above.*speed w at #° below".replace("#", N), p).groups())
                    a, b = math.radians(a), math.radians(b)
                    w = m1 * v / (m2 * (math.sin(b) / math.tan(a) + math.cos(b)))
                    u = m2 * w * math.sin(b) / (m1 * math.sin(a))
                    self.assertAlmostEqual(m1 * u * math.cos(a) + m2 * w * math.cos(b), m1 * v)
                    after = m1 * u ** 2 / 2 + m2 * w ** 2 / 2
                self.assertLessEqual(after, m1 * v ** 2 / 2 * (1 + 1e-9), p)
                seen[tier] += 1
        self.assertEqual(seen, {"easy": 200, "hard": 200})

    def test_speeds_are_possible(self):
        """No runner at 40 m/s, no crate at the speed of sound: what moves, and the most it may do."""
        limit = {"runner": 9, "cyclist": 15, "cart": 21, "train": 40, "truck": 35, "bus": 30, "sailor": 6, "crate": 40, "child": 12, "skater": 16}
        for fn, tier in self.families():
            rng = random.Random(zlib.crc32(f"speed/{fn.__name__}/{tier}".encode()))
            for _ in range(self.DRAWS):
                q = fn(rng, tier)
                m = re.match(r"An? (\w+) (?:starts|moving|travels|traveling)", q["prompt"])
                right = next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"])
                if m and m[1] in limit:
                    speeds = [f(v) for v in re.findall(N + r" m/s(?!²)", q["prompt"] + " " + right)]
                    self.assertLessEqual(max(speeds, default=0), limit[m[1]], q["prompt"])


# What each situation of the reasoning questions gives, worked out in steps from forces, energy and
# momentum, and not from the formula that the question prints: the start of the prompt, the quantity.
def _falls(v):
    return math.sqrt(2 * G * v["g"] * v["h"]) / (G * v["g"])          # speed at the ground over the acceleration


FIRST = {
    ("A car brakes", "stopping distance"): ("v a", lambda v: v["v"] / v["a"] * v["v"] / 2),
    ("A stone is dropped", "time it takes to fall"): ("h g m", _falls),
    ("A ball is launched over", "horizontal range"): ("v g m", lambda v: 2 * v["v"] * 0.6 / v["g"] * v["v"] * 0.8),
    ("A ball rolls off", "horizontal distance"): ("v h", lambda v: v["v"] * _falls({**v, "g": 1})),
    ("A cart on a level", "acceleration"): ("F m", lambda v: v["F"] / v["m"]),
    ("A crate slides", "distance it slides"): ("v mu m", lambda v: v["m"] * v["v"] ** 2 / 2 / (v["mu"] * v["m"] * G)),
    ("A ball on a string", "tension"): ("v r m", lambda v: v["m"] * v["v"] * (v["v"] / v["r"])),
    ("Two small spheres", "gravitational force"): ("m r", lambda v: v["m"] * 5 / v["r"] / v["r"]),
    ("A crane lifts", "power"): ("m v", lambda v: v["m"] * G * v["v"]),
    ("A truck moves", "kinetic energy"): ("v m", lambda v: v["m"] * v["v"] * v["v"] / 2),
    ("A compressed spring", "greatest height"): ("x m k", lambda v: (v["k"] * v["x"]) * v["x"] / 2 / (v["m"] * G)),
    ("A thrown ball", "average force"): ("v t m", lambda v: v["m"] * (v["v"] / v["t"])),
    ("A lump of clay", "speed of the block"): ("m v M", lambda v: v["m"] * v["v"] / v["M"]),
    ("A light, level rod", "push"): ("W d L", lambda v: v["W"] * v["d"] / v["L"]),
    ("Two small, equal masses", "angular acceleration"): ("r T m", lambda v: v["T"] / (v["m"] * v["r"] ** 2 + v["m"] * v["r"] ** 2)),
    ("A flywheel spins", "kinetic energy"): ("w I", lambda v: v["I"] * v["w"] * v["w"] / 2),
    ("A satellite moves", "orbital speed"): ("r M m", lambda v: math.sqrt(v["M"] * v["m"] / v["r"] ** 2 * v["r"] / v["m"])),
    ("A block oscillates", "period"): ("m k A", lambda v: 2 * math.pi * v["A"] / math.sqrt(v["k"] * v["A"] ** 2 / v["m"])),      # once round the reference circle
    ("A simple pendulum", "period"): ("L m g", lambda v: 2 * math.pi / math.sqrt(v["m"] * v["g"] / v["L"] / v["m"])),
    ("A block oscillates", "greatest kinetic energy"): ("A k m", lambda v: v["k"] * v["A"] / 2 * v["A"]),
    ("A block oscillates", "greatest speed"): ("A m k", lambda v: math.sqrt(2 * (v["k"] * v["A"] / 2 * v["A"]) / v["m"])),
    ("A block is held", "buoyant force"): ("V p h", lambda v: v["p"] * (v["h"] + v["V"]) * G - v["p"] * v["h"] * G),             # pressure below less pressure above, on 1 m²
    ("A small sensor", "gauge pressure"): ("h p s", lambda v: v["p"] * v["h"] * v["s"] * G / v["s"]),
    ("Water fills a pipe", "speed of the water"): ("d Q", lambda v: v["Q"] / (math.pi * (v["d"] / 2) ** 2)),
}
# The words for each letter, by the setting they stand in.
WORD = {"v": "speed", "a": "size of the acceleration", "h": "height|depth", "g": "gravitational field", "m": "the mass|^each mass", "F": "the force", "mu": "coefficient", "r": "radius|distance", "x": "compression", "k": "spring constant",
        "t": "time taken", "M": "mass of the (?:block|planet)", "W": "the weight$", "d": "distance of the weight|diameter", "L": "distance of the push|length", "T": "torque", "w": "angular speed", "I": "rotational inertia", "A": "amplitude",
        "V": "volume of the block", "p": "density", "s": "size of the sensor", "Q": "volume of water"}
CHANGED = {"doubled": 2, "tripled": 3, "made four times as large": 4, "halved": 1 / 2, "cut to one third": 1 / 3, "cut to one fourth": 1 / 4}


def factor(text):
    """"1/√3 of what it was" as a number."""
    text = text.replace("The same", "the same")
    if text.startswith("the same"):
        return 1.0
    top, _, under = text.split(" ")[0].partition("/")
    number = lambda t: math.sqrt(float(t[1:])) if t.startswith("√") else float(t)
    return number(top) / (number(under) if under else 1)


class Reasoning(unittest.TestCase):
    """The scaling questions of ap_reason_physics.py, every skill, from the prompt and from first principles."""

    def read(self, prompt):
        hits = [(k, letters.split(), fn) for k, (letters, fn) in FIRST.items() if prompt.startswith(k[0]) and re.search(k[1] + r"[^.,]*(?:\?|to stay the same)", re.split(r"nothing else changes|made four times as large\.|(?:ed|third|fourth)\. For", prompt)[-1])]
        self.assertEqual(len(hits), 1, prompt)
        return hits[0]

    def letter(self, name, letters):
        """The letter that a name stands for: "the mass of the planet" is M where the setting has one."""
        found = [x for x in letters if re.search(WORD[x], name)]
        found = [x for x in found if x == "M"] or [x for x in found if not (x == "v" and "w" in letters)]
        self.assertEqual(len(found), 1, (name, letters))
        return found[0]

    def test_scaling(self):
        util.set_option_count(4)
        seen = set()
        for skill in ap_reason_physics.LAWS:
            fn = retrying(ap_reason_physics.scaling(skill))
            for tier in ("easy", "medium", "hard"):
                rng = random.Random(zlib.crc32(f"scaling/{skill}/{tier}".encode()))
                for _ in range(150):
                    try:
                        q = fn(rng, tier)
                    except Exception as e:                                  # a law with one variable has no hard question
                        if type(e).__name__ != "Degenerate":
                            raise
                        continue
                    prompt = q["prompt"]
                    key, letters, law = self.read(prompt)
                    seen.add((skill, key, tier))
                    base = {x: 7.0 + 2 * i for i, x in enumerate(letters)}
                    base["g"] = base.get("g", 1.0)
                    now = dict(base)
                    changes = re.findall(rf"(the [^,.]*?|each mass) is ({'|'.join(CHANGED)})", prompt[len(key[0]):])
                    self.assertEqual(len(changes), 2 if tier == "medium" else 1, prompt)
                    for name, how in changes:
                        now[self.letter(name, letters)] *= CHANGED[how]
                    right = next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"])
                    if tier == "hard":
                        b = self.letter(re.search(r"what must (.+?) become", prompt)[1], letters)
                        result = lambda t: law({**now, b: base[b] * factor(t)}) / law(base)
                        fits = [c["text"] for c in q["choices"] if abs(result(c["text"]) - 1) < 1e-9]
                        for c in q["choices"]:                              # a note that says what would happen instead is true
                            if m := re.search(r"would be (.+?)\. The law", c["rationale"]):
                                self.assertAlmostEqual(result(c["text"]), factor(m[1]), 6, (prompt, c))
                    else:
                        ratio = law(now) / law(base)
                        fits = [c["text"] for c in q["choices"] if abs(factor(c["text"]) - ratio) < 1e-9]
                    self.assertEqual(fits, [right], prompt)
        self.assertEqual({s for s, _, _ in seen}, set(ap_reason_physics.LAWS))
        self.assertEqual({k for _, k, _ in seen}, set(FIRST), "a situation that no draw reached")


class HandWritten(unittest.TestCase):
    def test_sets(self):
        for s in topics_apphysics1.SETS["apphysics1"]:
            self.assertEqual(len(s["questions"]), 1, s["id"])           # sets of several would fill the practice test
            for _skill, _sub, prompt, right, wrong, why in s["questions"]:
                self.assertEqual(len({right, *(w for w, _ in wrong)}), 4, s["id"])
                self.assertEqual(len({n for _, n in wrong}), 3, s["id"])
                self.assertTrue(prompt.strip().endswith("?"), s["id"])
                self.assertTrue(why and all(len(n) > 25 for _, n in wrong), s["id"])

    def test_length(self):
        """The right answer is the longest, and the shortest, option about as often as chance."""
        long = short = 0
        sets = topics_apphysics1.SETS["apphysics1"]
        for s in sets:
            _, _, _, right, wrong, _ = s["questions"][0]
            lens = [len(w) for w, _ in wrong]
            long += len(right) > max(lens)
            short += len(right) < min(lens)
        self.assertLess(long / len(sets), 0.33)
        self.assertLess(short / len(sets), 0.33)

    def test_jupiter(self):
        """T² ÷ r³ is the same for the four moons, to the precision of the table."""
        k = [f(T) ** 2 / f(r) ** 3 for _, r, T in topics_apphysics1.JUPITER["table"]["rows"]]
        self.assertLess(max(k) / min(k), 1.01)


if __name__ == "__main__":
    unittest.main()
