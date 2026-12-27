#!/usr/bin/env python3
"""The graph and diagram families of AP Physics 1 (content_gen/physics_figures.py).

    python3 tools/audit/physics_figures.py stress [--draws 300] [--family NAME]
    python3 tools/audit/physics_figures.py fixture      # writes test/fixtures/physics_figures.json
    python3 tools/audit/physics_figures.py show NAME [tier] [seed]

``stress`` draws every family on every tier and reports, per family and tier:
bodies with other than four distinct choices, figures the validator rejects,
pairs of different questions that the validator's near-duplicate check could
not tell apart (``clash``), draws whose answer the second computation below
does not reproduce (``wrong``), the number of distinct figures and right
answers, how often the right answer is the longest or the shortest choice,
and (where all four choices are one number in one unit) how often it is the
smallest or the largest.

The second computation (``recompute``) works out each answer again **from the
figure's own data and the numbers in the prompt**, by another route than the
family's code: slopes by finite difference, areas by numerical integration,
forces by resolving the drawn arrows into components, torques from the
positions of the arrows on the canvas, fits by least squares on the plotted
points. It calls nothing in ``physics_figures`` except the list of families.

``fixture`` writes one typical question's figure per family for the preview
test ``test/screenshots/physics_figures_preview_test.dart``.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import random
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from content_gen import figures, physics_figures, registry, util  # noqa: E402

TIERS = ("easy", "medium", "hard")
FIXTURE = ROOT / "test" / "fixtures" / "physics_figures.json"
G = 10.0


def families():
    """name -> function, for every figure family of the course."""
    return {registry.family_name(fn): fn for fn in physics_figures.FIGURE_FAMILIES}


def right_of(body):
    return next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])


def fig_of(body):
    return body["stimulus"]["figure"]


_NUM = r"[−-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"


def _f(v):
    return float(v.replace("−", "-").replace(",", ""))


def nums(text):
    """Every number in a text, minus signs and thousands commas understood."""
    return [_f(v) for v in re.findall(_NUM, str(text))]


def lead(text):
    """The number an option starts with ("−4 m/s²" -> −4.0, "π cm/s" -> 1.0), or None."""
    m = re.match(rf"\s*(?:({_NUM})|π)", str(text))
    return _f(m.group(1) or "1") if m else None


def grab(pattern, text, cast=float):
    """The first group of ``pattern`` in ``text`` as a number."""
    m = re.search(pattern, text)
    if not m:
        raise AssertionError(f"pattern {pattern!r} not in {text!r}")
    return _f(m.group(1)) if cast is float else cast(m.group(1))


def validator_signature(body):
    """What tools/validate_content.py compares to find near-duplicates: the
    prompt, the choices and the first 160 characters of the figure."""
    norm = lambda t: re.sub(r"\s+", " ", re.sub(r"[^a-z0-9+\-/]+", " ", t.lower().replace("−", "-").replace("–", "-"))).strip()
    fig = (body.get("stimulus") or {}).get("figure")
    return "|".join([norm(body["prompt"])] + sorted(norm(c["text"]) for c in body["choices"])
                    + [norm(json.dumps(fig, sort_keys=True))[:160]])


# =========================================================================== the second computation

class Mismatch(AssertionError):
    pass


def expect(cond, body, what):
    if not cond:
        raise Mismatch(f"{what}\n  {body['prompt']}\n  keyed: {right_of(body)}\n  choices: {[c['text'] for c in body['choices']]}")


def rest(text):
    """An option without its leading number: its unit and any words."""
    return re.sub(rf"^\s*{_NUM}\s*", "", str(text))


def same(body, value, tol=1e-6, what="value"):
    """The keyed option starts with ``value``, and no other option with the
    same unit and words does."""
    key = right_of(body)
    got = lead(key)
    expect(got is not None and abs(got - value) <= tol, body, f"{what}: recomputed {value}, keyed {got}")
    for c in body["choices"]:
        if c["id"] != body["correct_choice"] and rest(c["text"]) == rest(key):
            other = lead(c["text"])
            expect(other is None or abs(other - value) > tol, body, f"{what}: option {c['text']!r} also equals {value}")


def same_t(body, value, tol=0.02):
    """Options of the form "t = 3 s": the keyed one, and only it, is ``value``."""
    only(body, lambda txt: abs(grab(rf"t = ({_NUM}) s", txt) - value) <= tol, f"time {value}")


def only(body, holds, what=""):
    """Exactly the keyed choice satisfies ``holds(text)``."""
    passing = [c["id"] for c in body["choices"] if holds(c["text"])]
    expect(passing == [body["correct_choice"]], body, f"{what}: choices that hold {passing}")


def line(fig, label=""):
    """A line's points as an array, with repeated x (the risers of a step
    graph) nudged apart so that it can be interpolated."""
    for ln in fig.get("lines", []):
        if ln.get("label", "") == label:
            pts = np.array(ln["points"], dtype=float)
            for i in range(1, len(pts)):
                if pts[i, 0] <= pts[i - 1, 0]:
                    pts[i, 0] = pts[i - 1, 0] + 1e-9
            return pts
    raise AssertionError(f"no line {label!r}")


def at(pts, t):
    return float(np.interp(t, pts[:, 0], pts[:, 1]))


def slope(pts, t, h=1e-4):
    return (at(pts, t + h) - at(pts, t - h)) / (2 * h)


def integral(pts, a, b, f=lambda y: y, n=200001):
    ts = np.linspace(a, b, n)
    ys = f(np.interp(ts, pts[:, 0], pts[:, 1]))
    return float(np.sum((ys[1:] + ys[:-1]) / 2) * (ts[1] - ts[0]))


def interval(text):
    """(a, b) from "from t = 2 s to t = 5 s"."""
    m = re.search(rf"t = ({_NUM}) s to t = ({_NUM}) s", text)
    if not m:
        m = re.search(rf"t = ({_NUM}) to t = ({_NUM}) s", text)
    return float(m.group(1)), float(m.group(2))


def sign_changes(pts, f=None, n=40001):
    """Times at which the line's value (or ``f`` of time) changes sign."""
    ts = np.linspace(pts[0, 0], pts[-1, 0], n)
    ys = np.interp(ts, pts[:, 0], pts[:, 1]) if f is None else np.array([f(t) for t in ts])
    out = []
    last = 0
    for i, y in enumerate(ys):
        s = int(y > 1e-9) - int(y < -1e-9)
        if s and last and s != last:
            j = i - 1
            while abs(ys[j]) < 1e-9:
                j -= 1
            out.append((ts[j] + ts[i]) / 2 if j == i - 1 else (ts[j + 1] + ts[i - 1]) / 2)
        if s:
            last = s
    return out


class Check:
    """One method per family: ``name(body, tier)`` raises Mismatch."""

    # ---- Unit 1
    def pf_position_time(self, body, tier):
        p, pts = body["prompt"], line(fig_of(body))
        T = pts[-1, 0]
        if "velocity from t =" in p and "average" not in p:
            a, b = interval(p)
            same(body, slope(pts, (a + b) / 2), 1e-3)
        elif "speed greatest" in p:
            speed = lambda txt: abs(slope(pts, sum(interval(txt)) / 2))
            best = max(speed(c["text"]) for c in body["choices"])
            only(body, lambda txt: speed(txt) > best - 1e-6, "steepest interval")
        elif "reverse" in p:
            ts = np.linspace(0.005, T - 0.005, 2000)
            sl = [slope(pts, t, 1e-3) for t in ts]
            turns = [ts[i] for i in range(1, len(ts)) if sl[i - 1] * sl[i] < 0]
            expect(len(turns) == 1, body, f"turns {turns}")
            same_t(body, turns[0])
        elif "total distance" in p:
            ts = np.linspace(0, T, 100001)
            same(body, float(np.sum(np.abs(np.diff(np.interp(ts, pts[:, 0], pts[:, 1]))))), 1e-3)
        elif "average velocity" in p:
            same(body, (at(pts, T) - at(pts, 0)) / T, 1e-3)
        else:
            raise Mismatch("unknown form: " + p)

    def pf_velocity_time(self, body, tier):
        p, pts = body["prompt"], line(fig_of(body))
        T = pts[-1, 0]
        if "acceleration from" in p:
            a, b = interval(p)
            same(body, slope(pts, (a + b) / 2), 1e-3)
        elif "reverse" in p:
            z = sign_changes(pts)
            expect(len(z) == 1, body, f"zero crossings {z}")
            same_t(body, z[0])
        elif "displacement from" in p:
            a, b = interval(p)
            same(body, integral(pts, a, b), 5e-3)
        elif "total distance" in p:
            same(body, integral(pts, 0, T, np.abs), 5e-3)
        else:
            raise Mismatch("unknown form: " + p)

    def pf_accel_time(self, body, tier):
        p, pts = body["prompt"], line(fig_of(body))
        T = pts[-1, 0]
        v0 = 0.0 if "is at rest at t = 0" in p else (grab(rf"velocity of ({_NUM}) m/s at t = 0", p) if "at t = 0" in p else None)
        if "velocity change from" in p:
            a, b = interval(p)
            same(body, integral(pts, a, b), 5e-3)
        elif "velocity at t =" in p:
            same(body, v0 + integral(pts, 0, T), 5e-3)
        elif "greatest speed" in p:
            ts = np.linspace(0, T, 90001)
            acc = np.interp(ts, pts[:, 0], pts[:, 1])
            v = v0 + np.concatenate([[0], np.cumsum((acc[1:] + acc[:-1]) / 2) * (ts[1] - ts[0])])
            same(body, float(np.max(np.abs(v))), 5e-3)
        else:
            raise Mismatch("unknown form: " + p)


    # ---- Unit 2: free-body diagrams
    def pf_fbd_net(self, body, tier):
        p, fs = body["prompt"], arrows(fig_of(body))
        nx = sum(value(f) * math.cos(math.radians(f["angle"])) for f in fs)
        ny = sum(value(f) * math.sin(math.radians(f["angle"])) for f in fs)
        net = math.hypot(nx, ny)
        if "What is the net force" in p:
            expect(abs(ny) < 1e-9, body, "vertical forces do not cancel")
            way = "to the right" if nx > 0 else "to the left"
            only(body, lambda t: abs(lead(t) - net) < 1e-6 and t.endswith(way), "net force")
        elif "acceleration" in p:
            same(body, net / grab(r"(\d+) kg", p), 1e-6)
        else:
            only(body, lambda t: t.startswith("Yes") if net < 1e-9 else (t.startswith("No") and abs(nums(t)[-1] - net) < 1e-3),
                 "equilibrium")

    def _expected(self, scene, th):
        """The forces that act in a described scene, by rule: kind -> angle."""
        out = {"Fg": 270}
        ramp = "ramp" in scene
        if ramp or "floor" in scene or "ice" in scene:
            out["FN"] = 90 + th if ramp else 90
        if "rough" in scene:
            if ramp:
                out["Ff"] = th + 180 if ("slides up" in scene or "pulled up" in scene) else th
            else:
                out["Ff"] = 180                                  # every level scene moves to the right
        if "rope" in scene:
            out["FT"] = th if ramp else 0
        return out

    _WAYS = {0: "to the right", 90: "straight up", 180: "to the left", 270: "straight down"}

    def pf_fbd_missing(self, body, tier):
        p, fig = body["prompt"], fig_of(body)
        scene = p.split(" A student draws")[0]
        arcs = [e for e in fig["elements"] if e["type"] == "arc"]
        th = nums(arcs[0]["label"])[0] if arcs else 0
        want = self._expected(scene, th)
        drawn = {f["label"]: f["angle"] % 360 for f in arrows(fig)}
        ways = dict(self._WAYS)
        if arcs:
            ways.update({th: "up the ramp", th + 180: "down the ramp", th + 90: "away from the ramp"})
        words = {"FN": "normal", "Fg": "gravitational", "Ff": "friction", "FT": "tension"}
        if "leaves one force out" in p:
            gone = [k for k in want if k not in drawn]
            expect(len(gone) == 1 and all(want[k] % 360 == a for k, a in drawn.items()), body, f"missing {gone}")
            only(body, lambda t: words[gone[0]] in t and ways[want[gone[0]] % 360] in t and "into" not in t, "missing force")
        elif "wrong direction" in p:
            bad = [k for k, a in drawn.items() if want[k] % 360 != a]
            expect(set(drawn) == set(want) and len(bad) <= 1, body, f"wrong direction {bad}")
            only(body, lambda t: t.startswith(bad[0] + ",") if bad else t.startswith("None"), "wrong direction")
        else:
            extra = [k for k in drawn if k not in want]
            expect(all(want[k] % 360 == a for k, a in drawn.items() if k in want) and set(want) <= set(drawn), body, "forces")
            only(body, lambda t: t.startswith("Remove F,") if extra == ["F"] else t.startswith("Make no change"), "extra force")

    def pf_fbd_two_block(self, body, tier):
        p, fig = body["prompt"], fig_of(body)
        masses = [nums(e["label"])[0] for e in fig["elements"] if e["type"] == "rect"]
        fs = arrows(fig)
        pulley = any(e["type"] == "circle" for e in fig["elements"])
        m1, m2 = masses
        if pulley:                                               # m1 a = T - f ; m2 a = m2 g - T
            f = value(fs[0]) if fs else 0.0
            a, t = np.linalg.solve([[m1, -1], [m2, 1]], [-f, m2 * G])
        else:                                                    # m1 a = T ; m2 a = P - T
            a, t = np.linalg.solve([[m1, -1], [m2, 1]], [0, value(fs[0])])
        same(body, a if "acceleration" in p else t, 1e-6)

    def _trig(self, p):
        m = re.search(r"sin (\d+)° = (\d+(?:\.\d+)?) and cos \d+° = (\d+(?:\.\d+)?)", p)
        return float(m.group(1)), float(m.group(2)), float(m.group(3))

    def pf_fbd_incline(self, body, tier):
        p, fig = body["prompt"], fig_of(body)
        th, s, c = self._trig(p)
        arc = next(e for e in fig["elements"] if e["type"] == "arc")
        expect(nums(arc["label"])[0] == th, body, "angle in figure and prompt differ")
        m = nums(next(e for e in fig["elements"] if e["type"] == "polygon")["label"])[0]
        fs = {f["label"]: f for f in arrows(fig)}
        expect(fs["FN"]["angle"] == 90 + th and fs["Fg"]["angle"] == 270, body, "arrow directions")
        gravity = np.array([0.0, -m * G])
        along, normal = np.array([c, s]), np.array([-s, c])      # up the ramp; out of the ramp
        fn = -float(gravity @ normal)
        pull = -float(gravity @ along)                            # the part of the weight down the ramp
        if "size of the normal force" in p:
            same(body, fn, 1e-6)
        elif "What is the block's acceleration" in p:
            friction = next(value(f) for k, f in fs.items() if k.endswith(" N"))
            same(body, (pull - friction) / m, 1e-6)
        else:
            a = grab(rf"acceleration of ({_NUM}) m/s²", p)
            same(body, (pull - m * a) / fn, 2e-3)
        # the arrows are drawn to scale
        if "FN" in fs and "Fg" in fs:
            expect(abs(fs["FN"]["length"] / fs["Fg"]["length"] - c) < 0.02, body, "FN and Fg arrows are not to scale")

    def pf_fbd_angle(self, body, tier):
        p, fig = body["prompt"], fig_of(body)
        th, s, c = self._trig(p)
        arc = next(e for e in fig["elements"] if e["type"] == "arc")
        expect(nums(arc["label"])[0] == th and arc["sweep"] == th, body, "angle in figure and prompt differ")
        m = nums(next(e for e in fig["elements"] if e["type"] == "polygon")["label"])[0]
        fs = arrows(fig)
        pull = next(value(f) for f in fs if f["angle"] == th)
        if "component" in p:
            same(body, pull * (c if "horizontal component" in p else s), 1e-6)
        elif "size of the normal force" in p:
            same(body, m * G - pull * s, 1e-6)
        else:
            friction = next(value(f) for f in fs if f["angle"] == 180)
            same(body, (pull * c - friction) / m, 1e-6)

    def pf_fbd_loop(self, body, tier):
        p, fig = body["prompt"], fig_of(body)
        r = nums(next(e["text"] for e in fig["elements"] if e["type"] == "text"))[0]
        m = grab(r"A (\d+) kg", p)
        fs = arrows(fig)
        cy = next(e for e in fig["elements"] if e["type"] == "circle")["cy"]
        top = fs[0]["from"][1] < cy                               # the canvas's y runs down
        toward = 270 if top else 90
        expect(len(fs) == 2 and fs[1]["angle"] == 270 and fs[0]["angle"] == toward, body, "arrow directions")
        if "net force" in p:
            net = sum(value(f) * (1 if f["angle"] == toward else -1) for f in fs)
            only(body, lambda t: abs(lead(t) - net) < 1e-6 and "toward the center" in t, "net force")
        elif "speed at this point" in p:
            net = sum(value(f) * (1 if f["angle"] == toward else -1) for f in fs)
            same(body, math.sqrt(net * r / m), 1e-6)
        else:
            v = grab(rf"speed is ({_NUM}) m/s", p)
            need = m * v * v / r
            same(body, need - m * G if top else need + m * G, 1e-6)


    # ---- Units 3 and 4: energy and momentum
    def pf_force_position(self, body, tier):
        p, pts = body["prompt"], line(fig_of(body))
        X = pts[-1, 0]
        if "speed at x" in p:
            same(body, math.sqrt(2 * integral(pts, 0, X) / grab(r"mass of (\d+) kg", p)), 2e-3)
        else:
            m = re.search(r"x = (\d+)(?: m)? to x = (\d+) m", p)
            same(body, integral(pts, float(m.group(1)), float(m.group(2))), 5e-3)

    def pf_spring_graph(self, body, tier):
        p, pts = body["prompt"], line(fig_of(body))
        if "spring constant" in p:
            same(body, slope(pts, 0.25), 1e-3)
        elif "What force is needed" in p:
            same(body, slope(pts, 0.25) * grab(rf"extension of ({_NUM}) m\?", p), 1e-3)
        elif "natural length" in p:
            same(body, integral(pts, 0, grab(rf"extension of ({_NUM}) m", p)), 1e-3)
        else:
            m = re.search(rf"extension of ({_NUM}) m to an extension of ({_NUM}) m", p)
            same(body, integral(pts, float(m.group(1)), float(m.group(2))), 1e-3)

    def pf_energy_bars(self, body, tier):
        p, bars = body["prompt"], fig_of(body)["bars"]
        vals = {s["label"]: dict(zip(bars["categories"], s["values"])) for s in bars["series"]}
        if "total mechanical energy" in p:
            same(body, sum(vals[grab(r"labeled (Before|After)\?", p, str)].values()))
        elif "thermal" in p:
            same(body, sum(vals["Before"].values()) - sum(vals["After"].values()))
        elif "speed" in p:
            same(body, math.sqrt(2 * vals["After"]["K"] / grab(rf"mass is ({_NUM}) kg", p)), 1e-6)
        else:
            same(body, vals["After"]["Ug"] / (grab(rf"mass is ({_NUM}) kg", p) * G), 1e-6)

    def pf_potential_curve(self, body, tier):
        p, fig = body["prompt"], fig_of(body)
        pts = line(fig, "U")
        e = fig["hlines"][0]["y"]
        expect(e == grab(rf"total mechanical energy, ({_NUM}) J", p), body, "E in the figure and the prompt differ")
        if "kinetic energy" in p:
            same(body, e - at(pts, grab(r"at x = (\d+) m\?", p)))
        elif "back and forth" in p:
            inside = [x for x in range(9) if at(pts, x) <= e + 1e-9]
            expect(inside == list(range(inside[0], inside[-1] + 1)), body, "allowed region is not one stretch")
            only(body, lambda t: nums(t) == [inside[0], inside[-1]], "turning points")
        else:
            pt = fig["points"][0]
            a = pt["x"]
            expect(abs(at(pts, a) - pt["y"]) < 1e-9 and a == grab(r"at x = (\d+) m\.", p), body, "P is not on the curve")
            left, right = at(pts, a - 0.5) - at(pts, a), at(pts, a + 0.5) - at(pts, a)
            if left > 0 and right > 0:
                only(body, lambda t: t.startswith("No force") and "level" in t, "force at a minimum")
            elif right < 0:
                only(body, lambda t: t.startswith("In the +x") and "decreases" in t, "force where U falls")
            else:
                only(body, lambda t: t.startswith("In the −x") and "increases" in t, "force where U rises")

    def pf_force_time(self, body, tier):
        p, pts = body["prompt"], line(fig_of(body))
        T = pts[-1, 0]
        if "impulse" in p:
            a, b = interval(p)
            same(body, integral(pts, a, b), 5e-3)
        elif "momentum change" in p:
            same(body, integral(pts, 0, T), 5e-3)
        else:
            m, v0 = grab(r"mass of (\d+) kg", p), grab(rf"moves at ({_NUM}) m/s", p)
            sign = 1 if "acts in the +x direction" in p else -1
            expect(("acts in the −x direction" in p) == (sign < 0), body, "direction")
            same(body, v0 + sign * integral(pts, 0, T) / m, 5e-3)

    def _carts(self, fig):
        """before and after rows: [(mass, velocity or None)] from left to right."""
        rows = {"before": [], "after": []}
        for e in fig["elements"]:
            if e["type"] != "rect":
                continue
            row = "before" if e["y"] < 80 else "after"
            cx, v = e["x"] + e["w"] / 2, None
            for o in fig["elements"]:
                oy = o.get("y", o.get("from", [0, 0])[1])
                if not (e["y"] - 20 < oy < e["y"]):
                    continue
                if o["type"] == "arrow" and abs((o["from"][0] + o["to"][0]) / 2 - cx) < 5:
                    v = nums(o["label"])[0] * (1 if o["to"][0] > o["from"][0] else -1)
                elif o["type"] == "text" and o["text"] == "at rest" and abs(o["x"] - cx) < 5:
                    v = 0.0
            rows[row].append((e["x"], nums(e["label"])[0], v))
        return {k: [(m, v) for _, m, v in sorted(r)] for k, r in rows.items()}

    def pf_collision_carts(self, body, tier):
        p, rows = body["prompt"], self._carts(fig_of(body))
        mom = sum(m * v for m, v in rows["before"])
        if "total momentum" in p:
            same(body, mom)
        elif "stick together" in p:
            expect(all(v is None for _, v in rows["after"]), body, "after row")
            same(body, mom / sum(m for m, _ in rows["after"]), 1e-6)
        else:
            (ma, va), (mb, vb) = rows["after"]
            expect(va is not None and vb is None, body, "after row")
            same(body, (mom - ma * va) / mb, 1e-6)


    # ---- Units 5 and 6: rotation
    def _beam(self, fig):
        """pivot position and [(position, size or None, +1 up / -1 down)], read off the canvas."""
        marks = [(e["x"], float(e["text"])) for e in fig["elements"] if e["type"] == "text"]
        b, a = np.polyfit([m for _, m in marks], [x for x, _ in marks], 1)      # canvas x = a + b * meters
        meters = lambda x: round((x - a) / b, 3)
        apex = next(e for e in fig["elements"] if e["type"] == "polygon")["points"][0][0]
        out = []
        for f in arrows(fig):
            size = value(f) if nums(f["label"]) else None
            out.append((meters(f["from"][0]), size, 1 if f["angle"] == 90 else -1))
        return meters(apex), out

    def pf_beam(self, body, tier):
        p = body["prompt"]
        pivot, forces = self._beam(fig_of(body))
        torque = lambda pos, size, way: (pos - pivot) * size * way               # counterclockwise positive
        if "torque that the" in p:
            f = grab(r"the (\d+) N force", p)
            hit = [x for x in forces if x[1] == f]
            expect(len(hit) == 1, body, "force named in the prompt")
            same(body, abs(torque(*hit[0])), 1e-6)
        elif "net torque" in p:
            net = sum(torque(*x) for x in forces)
            word = "counterclockwise" if net > 0 else "clockwise"
            only(body, lambda t: abs(lead(t) - abs(net)) < 1e-6 and t.split()[-1] == word, "net torque")
        else:
            known = sum(torque(*x) for x in forces if x[1] is not None)
            pos, _, way = next(x for x in forces if x[1] is None)
            same(body, -known / ((pos - pivot) * way), 1e-6)

    def pf_omega_time(self, body, tier):
        p, pts = body["prompt"], line(fig_of(body))
        a, b = interval(p)
        if "angular acceleration" in p:
            same(body, slope(pts, (a + b) / 2), 1e-3)
        elif "what angle" in p:
            same(body, integral(pts, a, b), 5e-3)
        else:
            same(body, grab(rf"rotational inertia is ({_NUM}) kg", p) * abs(slope(pts, (a + b) / 2)), 2e-3)

    def pf_angular_momentum_graph(self, body, tier):
        p, pts = body["prompt"], line(fig_of(body))
        if "graph shows the net torque" in p:
            same(body, grab(rf"angular momentum is ({_NUM}) kg", p) + integral(pts, 0, pts[-1, 0]), 5e-3)
        elif "What is the net torque" in p:
            a, b = interval(p)
            same(body, slope(pts, (a + b) / 2), 1e-3)
        else:
            size = lambda txt: abs(slope(pts, sum(interval(txt)) / 2))
            sizes = [size(c["text"]) for c in body["choices"]]
            if "zero" in p:
                only(body, lambda txt: size(txt) < 1e-6, "level interval")
            else:
                only(body, lambda txt: size(txt) > max(sizes) - 1e-6, "steepest interval")

    # ---- Unit 7: oscillations
    def _wave(self, fig):
        pts = line(fig)
        ys = pts[:, 1]
        amp = float(np.max(np.abs(ys)))
        peaks = [pts[i, 0] for i in range(len(pts)) if abs(ys[i] - amp) < 1e-6]
        troughs = [pts[i, 0] for i in range(len(pts)) if abs(ys[i] + amp) < 1e-6]
        gaps = [b - a for a, b in zip(peaks, peaks[1:])] + [b - a for a, b in zip(troughs, troughs[1:])]
        return pts, amp, min(gaps)

    def pf_shm_position(self, body, tier):
        p = body["prompt"]
        pts, amp, period = self._wave(fig_of(body))
        t_of = lambda txt: grab(rf"t = ({_NUM}) s", txt)
        if "amplitude" in p:
            same(body, amp, 1e-6)
        elif "period" in p:
            same(body, period, 1e-3)
        elif "frequency" in p:
            same(body, 1 / period, 2e-3)
        elif "speed greatest" in p:
            # x(t) from the plotted samples by a spline; the speed is |dx/dt|
            sp = lambda t: abs(at(pts, min(t + 0.02 * period, pts[-1, 0])) - at(pts, max(t - 0.02 * period, 0)))
            best = max(sp(t_of(c["text"])) for c in body["choices"])
            only(body, lambda txt: sp(t_of(txt)) > best * 0.9, "fastest time")
        elif "maximum speed" in p:
            same(body, 2 * amp / period, 2e-3)                    # in units of pi cm/s
            expect(right_of(body).endswith("π cm/s"), body, "unit")
        else:
            lowest = min(at(pts, t_of(c["text"])) for c in body["choices"])
            only(body, lambda txt: at(pts, t_of(txt)) < lowest + 1e-6 and at(pts, t_of(txt)) < 0, "most negative position")

    def pf_shm_energy(self, body, tier):
        p, fig = body["prompt"], fig_of(body)
        pts = line(fig, "U")
        e = fig["hlines"][0]["y"]
        amp = float(np.max(np.abs(pts[np.abs(pts[:, 1] - e) < 1e-6][:, 0])))
        k = 2 * float(np.sum(pts[:, 1] * pts[:, 0] ** 2) / np.sum(pts[:, 0] ** 4))     # least squares for U = (k/2) x^2
        expect(abs(k - 2 * e / amp ** 2) < 1e-3 * k, body, "curve is not the parabola through the turning points")
        if "amplitude" in p:
            same(body, amp, 1e-6)
        elif "kinetic energy" in p:
            x = grab(rf"x = ({_NUM})(?: m)?\?", p)
            same(body, e - k * x * x / 2, 0.02)                   # the plotted samples are rounded
        elif "spring constant" in p:
            same(body, k, 0.005 * k)
        else:
            same(body, math.sqrt(2 * e / grab(rf"mass is ({_NUM}) kg", p)), 1e-6)


    # ---- Unit 8: fluids
    def _scale(self, fig):
        """depth in meters as a function of canvas y, from the numbers printed on the depth scale."""
        marks = [(e["y"], float(e["text"])) for e in fig["elements"] if e["type"] == "text" and e["text"].isdigit()]
        b, a = np.polyfit([y for y, _ in marks], [m for _, m in marks], 1)
        return lambda y: round(a + b * y, 3)

    def pf_fluid_tank(self, body, tier):
        p, fig = body["prompt"], fig_of(body)
        depth = self._scale(fig)
        spots = {}
        for e in fig["elements"]:
            if e["type"] == "dots":
                x, y = e["points"][0]
                name = next(t["text"] for t in fig["elements"] if t["type"] == "text" and abs(t["y"] - y) < 1 and 0 < t["x"] - x < 20)
                spots[name] = depth(y)
        layers = [(depth(e["y"]), depth(e["y"] + e["h"]), e["fill"]) for e in fig["elements"] if e["type"] == "rect"]
        given = re.search(rf"density ({_NUM}) kg/m³", p)
        other = _f(given.group(1)) if given else 1000.0
        rho = lambda fill: other if (fill == "amber" or len(layers) == 1) else 1000.0

        def gauge(h):                                             # kPa: the weight of the liquid above, layer by layer
            return sum(rho(fill) * G * max(0.0, min(h, bot) - top) for top, bot, fill in layers) / 1000
        if "greater than the pressure at point A" in p:
            same(body, gauge(spots["B"]) - gauge(spots["A"]), 1e-6)
        elif "absolute pressure" in p:
            same(body, 100 + gauge(spots["B"]), 1e-6)
        else:
            same(body, gauge(spots[grab(r"at point ([AB])", p, str)]), 1e-6)

    def pf_buoyancy_block(self, body, tier):
        p, fig = body["prompt"], fig_of(body)
        rects = [e for e in fig["elements"] if e["type"] == "rect"]
        water, block = rects[0], rects[1]
        if "tension" in p:
            m, vol = nums(block["label"])[0], grab(rf"volume ({_NUM}) m³", p)
            expect(block["y"] > water["y"], body, "the block is not under water")
            hangs = any(e["type"] == "line" and min(e["from"][1], e["to"][1]) < water["y"] and e["from"][0] == e["to"][0] == 150
                        for e in fig["elements"])
            lift, weight = 1000 * G * vol, m * G
            expect((weight > lift) == hangs, body, "the string is on the wrong side of the block")
            same(body, abs(weight - lift), 1e-6)
            return
        parts = {("above" if e["y"] < water["y"] else "below"): nums(e["text"])[0] for e in fig["elements"]
                 if e["type"] == "text" and e["text"].endswith(" cm")}
        frac = parts["below"] / (parts["above"] + parts["below"])
        drawn = (block["y"] + block["h"] - water["y"]) / block["h"]
        expect(abs(drawn - frac) < 0.01, body, f"drawn {drawn:.3f} of the block under water, labeled {frac:.3f}")
        if "density of the block" in p:
            same(body, 1000 * frac, 1e-6)
        else:
            displaced = grab(rf"area of ({_NUM}) m²", p) * parts["below"] / 100
            same(body, 1000 * G * displaced if "buoyant force" in p else 1000 * displaced, 1e-6)

    def pf_pressure_depth(self, body, tier):
        p, fig = body["prompt"], fig_of(body)
        pts = line(fig)
        for pt in fig["points"]:
            expect(abs(at(pts, pt["x"]) - pt["y"]) < 1e-9, body, "a marked point is off the line")
        per_m = slope(pts, 5.0)                                   # kPa per meter
        if "greater than the pressure at the surface" in p:
            h = grab(r"depth of (\d+) m", p)
            same(body, at(pts, h) - at(pts, 0), 1e-6)
        elif "acceleration due to gravity" in p:
            same(body, per_m * 1000 / 1000, 1e-6)                 # slope in Pa/m over the density of water
        else:
            same(body, per_m * 1000 / G, 1e-3)

    def pf_pipe(self, body, tier):
        p, fig = body["prompt"], fig_of(body)
        texts = sorted((e["x"], e["text"]) for e in fig["elements"] if e["type"] == "text")
        sizes = [(x, t) for x, t in texts if t.startswith(("area", "diameter"))]
        v1 = next(nums(t)[0] for _, t in texts if t.startswith("v = ") and nums(t))
        (_, wide), (_, narrow) = sizes
        ratio = nums(wide)[0] / nums(narrow)[0]
        if wide.startswith("diameter"):
            ratio = ratio ** 2
        v2 = v1 * ratio
        if "pressure" in p:
            same(body, 0.5 * 1000 * (v2 ** 2 - v1 ** 2) / 1000, 1e-6)
        else:
            same(body, v2, 1e-6)


    # ---- experimental data
    def _fit(self, body):
        """(slope, intercept) of the drawn line, checked against a least-squares fit of the plotted points."""
        fig = fig_of(body)
        xs, ys = [q["x"] for q in fig["points"]], [q["y"] for q in fig["points"]]
        (x0, y0), (x1, y1) = fig["lines"][0]["points"]
        m, b = (y1 - y0) / (x1 - x0), y0
        fit_m, fit_b = np.polyfit(xs, ys, 1)
        expect(abs(fit_m - m) < 1e-6 * max(1, abs(m)) and abs(fit_b - b) < 1e-6 * max(1, abs(m)), body,
               f"the line drawn ({m}, {b}) is not the least-squares line ({fit_m}, {fit_b})")
        return m, b

    def _straight(self, body):
        """Exactly the keyed way of plotting the raw points gives a straight line through the origin."""
        fig = fig_of(body)
        xs, ys = np.array([q["x"] for q in fig["points"]]), np.array([q["y"] for q in fig["points"]])
        expect("lines" not in fig, body, "raw data should have no line")

        def through_origin(option):
            m = re.fullmatch(r"(\w)(²?) against (1/|√)?(\w)(²?)", option)
            w = ys ** (2 if m.group(2) else 1)
            u = xs ** (2 if m.group(5) else 1)
            u = 1 / u if m.group(3) == "1/" else (np.sqrt(u) if m.group(3) == "√" else u)
            ratio = w / u
            return float(np.std(ratio) / np.mean(ratio)) < 0.02
        only(body, through_origin, "linearization")

    def pf_lab_cart(self, body, tier):
        p = body["prompt"]
        if "straight line through the origin" in p:
            return self._straight(body)
        m, b = self._fit(body)
        if "What is the slope" in p:
            same(body, m, 1e-6)
        elif "slope" in p:
            only(body, lambda t: t.startswith("The mass of the cart") and abs(nums(t)[-1] - m) < 1e-6, "mass from slope")
        else:
            only(body, lambda t: t.startswith("The friction force") and abs(nums(t)[-1] - b) < 1e-6, "friction from intercept")

    def pf_lab_motion(self, body, tier):
        p = body["prompt"]
        if "straight line through the origin" in p:
            return self._straight(body)
        m, b = self._fit(body)
        expect(abs(b) < 1e-9, body, "the line should pass through the origin")
        if "What is the slope" in p:
            same(body, m, 1e-6)
        else:
            only(body, lambda t: t.startswith("It equals a/2,") and abs(nums(t)[-1] - 2 * m) < 1e-6, "acceleration")

    def pf_lab_period(self, body, tier):
        p = body["prompt"]
        if "straight line through the origin" in p:
            return self._straight(body)
        m, b = self._fit(body)
        expect(abs(b) < 1e-9, body, "the line should pass through the origin")
        if "What is the slope" in p:
            same(body, m, 1e-6)
        else:                                                     # T^2 = (4 pi^2 / g) L: g in units of pi^2
            only(body, lambda t: t.startswith("It equals 4π²/g,") and t.endswith("π² m/s²")
                 and abs(lead(t.split("g = ")[1]) - 4 / m) < 1e-6, "g from the slope")

    def pf_lab_tank(self, body, tier):
        p = body["prompt"]
        if "straight line through the origin" in p:
            return self._straight(body)
        m, b = self._fit(body)
        expect(abs(b) < 1e-9, body, "the line should pass through the origin")
        if "What is the slope" in p:
            same(body, m, 1e-6)
        else:
            only(body, lambda t: t.startswith("It equals 2g,") and abs(nums(t)[-1] - m / 2) < 1e-6, "g from the slope")


def arrows(fig):
    """The force arrows of a diagram, in drawing order."""
    return [e for e in fig["elements"] if e["type"] == "force"]


def value(f):
    """The size written on a force arrow ("30 N")."""
    return nums(f["label"])[0]


def recompute(name, body, tier):
    """Raise Mismatch unless the keyed answer agrees with the second computation."""
    getattr(Check(), name)(body, tier)


# =========================================================================== stress, fixture, show

def _number(text):
    t = text.replace("−", "-").replace(",", "")
    m = re.fullmatch(r"\s*(-?\d+(?:\.\d+)?)\s*(.*)", t)
    return (float(m.group(1)), m.group(2).strip()) if m else None


def stress_one(name, fn, tier, draws, seed=11, verbose=False, check=None):
    """``check`` replaces :func:`recompute` (another course's second computation)."""
    check = check or recompute
    rng = random.Random(seed)
    util.set_option_count(4)
    row = collections.Counter()
    answers, figs, prompts = set(), set(), set()
    sigs = collections.defaultdict(set)
    for _ in range(draws):
        body = registry.run_family(fn, rng, tier)
        texts = [c["text"] for c in body["choices"]]
        if len(texts) != 4 or len(set(texts)) != 4:
            row["bad_choices"] += 1
        fig = (body.get("stimulus") or {}).get("figure")
        if not fig or figures.validate(fig) or "−" in fig["alt"]:
            row["bad_figures"] += 1
        try:
            check(name, body, tier)
        except Mismatch as e:
            row["wrong"] += 1
            if verbose or row["wrong"] <= 2:
                print(f"  MISMATCH {name}/{tier}: {e}")
        right = right_of(body)
        answers.add(right)
        figs.add(json.dumps(fig, sort_keys=True))
        prompts.add(re.sub(r"\d+(\.\d+)?", "#", body["prompt"]))
        sigs[validator_signature(body)].add(json.dumps([fig, right], sort_keys=True))
        lens = [len(t) for t in texts]
        if len(right) == max(lens):
            row["longest"] += 1 / lens.count(max(lens))
        if len(right) == min(lens):
            row["shortest"] += 1 / lens.count(min(lens))
        parsed = [_number(t) for t in texts]
        if None not in parsed and len({u for _, u in parsed}) == 1 and len({v for v, _ in parsed}) == 4:
            vals = [v for v, _ in parsed]
            row["numeric"] += 1
            row["low"] += _number(right)[0] == min(vals)
            row["high"] += _number(right)[0] == max(vals)
    return {"bad_choices": row["bad_choices"], "bad_figures": row["bad_figures"], "wrong": row["wrong"],
            "answers": len(answers), "clash": sum(1 for v in sigs.values() if len(v) > 1),
            "figures": len(figs), "forms": len(prompts), "longest": row["longest"] / draws,
            "shortest": row["shortest"] / draws, "numeric": row["numeric"],
            "low": row["low"] / row["numeric"] if row["numeric"] else None,
            "high": row["high"] / row["numeric"] if row["numeric"] else None}


def stress(draws, only_family=None, verbose=False, fams=None, check=None):
    bad = 0
    tot = collections.Counter()
    print(f"{'family':26}{'tier':8}{'bad':>4}{'wrong':>6}{'clash':>6}{'figs':>5}{'ans':>5}{'forms':>6}{'long':>6}{'short':>6}{'num':>5}{'low':>6}{'high':>6}")
    for name, fn in (fams or families()).items():
        if only_family and name != only_family:
            continue
        for tier in TIERS:
            r = stress_one(name, fn, tier, draws, verbose=verbose, check=check)
            bad += r["bad_choices"] + r["bad_figures"] + r["clash"] + r["wrong"]
            f = lambda v: "   -" if v is None else f"{v:.2f}"
            print(f"{name:26}{tier:8}{r['bad_choices'] + r['bad_figures']:>4}{r['wrong']:>6}{r['clash']:>6}{r['figures']:>5}{r['answers']:>5}"
                  f"{r['forms']:>6}{r['longest']:>6.2f}{r['shortest']:>6.2f}{r['numeric']:>5}{f(r['low']):>6}{f(r['high']):>6}")
            tot["n"] += draws
            tot["longest"] += r["longest"] * draws
            tot["shortest"] += r["shortest"] * draws
            tot["numeric"] += r["numeric"]
            tot["low"] += (r["low"] or 0) * r["numeric"]
            tot["high"] += (r["high"] or 0) * r["numeric"]
    if tot["n"]:
        print(f"all: {tot['n']} draws; right answer longest {tot['longest'] / tot['n']:.3f}, shortest {tot['shortest'] / tot['n']:.3f}; "
              f"of {tot['numeric']} all-number questions, smallest {tot['low'] / max(tot['numeric'], 1):.3f}, "
              f"largest {tot['high'] / max(tot['numeric'], 1):.3f}; failures {bad}")
    return bad


def typical(fn, tier="medium", seed=7):
    util.set_option_count(4)
    return registry.run_family(fn, random.Random(seed), tier)


# The tier whose figure shows most of what a family can draw (the medium tier
# where not listed), for the preview pictures.
PREVIEW_TIER = {}
PREVIEW_SEED = {}


def fixture(fams=None, tiers=None, seeds=None):
    """One figure per family (a fixed seed), with the question it belongs to
    so that a reviewer can judge the picture against what is asked of it."""
    out = []
    tiers, seeds = PREVIEW_TIER if tiers is None else tiers, PREVIEW_SEED if seeds is None else seeds
    for name, fn in (fams or families()).items():
        tier = tiers.get(name, "medium")
        body = typical(fn, tier, seeds.get(name, 7))
        out.append({"name": name, "tier": tier, "prompt": body["prompt"], "answer": right_of(body),
                    "figure": body["stimulus"]["figure"]})
    return out


def main(argv=None, *, fams=None, check=None, path=None, tiers=None, seeds=None):
    """The command line. Another course's script passes its own families,
    second computation and fixture file (``tools/audit/stats_figures.py``)."""
    fams, path = fams or families(), path or FIXTURE
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["stress", "fixture", "show"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--draws", type=int, default=300)
    ap.add_argument("--family")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args(argv)
    if a.command == "stress":
        return 1 if stress(a.draws, a.family, a.verbose, fams, check) else 0
    if a.command == "fixture":
        made = fixture(fams, tiers, seeds)
        path.write_text(json.dumps(made, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)}: {len(made)} figures")
        return 0
    fn = fams[a.args[0]]
    body = typical(fn, a.args[1] if len(a.args) > 1 else "medium", int(a.args[2]) if len(a.args) > 2 else 7)
    fig = body["stimulus"]["figure"]
    print(body["prompt"])
    for c in body["choices"]:
        print(("  * " if c["id"] == body["correct_choice"] else "    ") + c["text"] + "   | " + c.get("rationale", ""))
    print("why:", body["explanation"])
    print("alt:", fig["alt"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
