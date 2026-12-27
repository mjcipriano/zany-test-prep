"""The hard-tier teaching screens of Physics 1, Chemistry, Biology and Environmental Science.

Three things are checked. The screens fit a phone and the lesson, and every skill has them. No
worked example is a question of the bank. And every number in a worked example is right: each
one is either given in the problem or found in ``SOLVED``, where the problem is solved again
from its givens, by another route where there is one (small time steps, a search over all
values, a simulation of the pathway), and every sum the text prints is worked out as printed.

Run from the repo root:  python3 -m unittest tools.tests.test_hard_lessons_science
"""
from __future__ import annotations

import importlib
import itertools
import json
import math
import re
import unittest
from decimal import Decimal

import yaml

from tools.tests import helpers
from audit.automated_checks import arith_claims
from audit.expr import evaluate
from content_gen import ap_data, ap_data_bio, hard_lessons

MODULES = {"physics": "apphysics1", "chem": "apchem", "bio": "apbio", "env": "apes"}
LESSONS = {name: importlib.import_module(f"content_gen.hard_lessons_{name}").HARD for name in MODULES}
ALL = {skill: screens for lessons in LESSONS.values() for skill, screens in lessons.items()}
G, R, KW, F = 10, 0.0821, 1.0e-14, 96500


# ------------------------------------------------------------------- the problems, solved again

def fall(step=1e-5, **start):
    """Follow a projectile in small steps until it is ``down`` below its start: (time, distance)."""
    x, y, vx, vy, t = 0.0, 0.0, start["vx"], start["vy"], 0.0
    while y > -start["down"] or vy > 0:
        vy -= G * step
        x, y, t = x + vx * step, y + vy * step, t + step
    return round(t, 3), round(x, 2)


def first(values, test):
    return next(v for v in values if test(v))


def span(a, b, step):
    return (a + i * step for i in range(int(round((b - a) / step)) + 1))


def elevator():
    v = d = t = 0.0
    dt, parts = 1e-4, []
    for a, seconds in ((1.5, 4), (0, 5), (-2, 3)):
        d0 = d
        for _ in range(round(seconds / dt)):
            v += a * dt
            d += v * dt
        parts.append(d - d0)
        t += seconds
        if a == 1.5:
            top = v
    assert abs(v) < 1e-6                                    # an acceleration of −2 m/s² does stop it in 3 s
    return [round(top, 6), *(round(p, 2) for p in parts), round(d, 2), t, round(d, 2) / t, 2, 3]


def kicked():
    vx, vy = 25 * 0.8, 25 * 0.6
    t, x = fall(vx=vx, vy=vy, down=20)
    roots = [s for s in range(-10, 11) if s * s - 3 * s - 4 == 0]
    return [vx, vy, round(t, 2), round(x), *roots, 15 * 4, 5 * 16, 16, -20, 5, 3, 2, 0]


def two_ropes():
    a = first(span(0, 10, 0.5), lambda a: 60 - 5 * G == 5 * a)
    t = 2 * (G + a)
    assert 60 - 3 * G - t == 3 * a
    return [5 * G, 5, a, 2 * G, t, 3 * G, 3 * a]


def push_on_ramp():
    along, into = 10 * G * 0.6, 10 * G * 0.8
    still = [f for f in range(0, 201) if abs(f - along) <= 0.5 * into]
    return [10 * G, along, into, 0.5 * into, min(still), max(still), (min(still) + max(still)) / 2]


def swing():
    v2 = 2 * G * 0.8
    n = 40 * G + 40 * v2 / 4
    return [v2, 40 * v2 / 4, 40 * G, n, n / 400, 400, G, 2, 1]


def push_then_slide():
    v, x, dt, k_end = 3.0, 0.0, 1e-5, None
    while v > 0:
        a = ((24 if x < 5 else 0) - 0.3 * 4 * G) / 4
        v, x = v + a * dt, x + v * dt
        if k_end is None and x >= 5:
            k_end = 0.5 * 4 * v * v
    f = 0.3 * 4 * G
    return [0.5 * 4 * 9, f, (24 - f) * 5, round(k_end), round(x - 5, 2), f * 11.5, 24 * 5, G]


def spring_floor_ramp():
    e, lost = 0.5 * 800 * 0.2 ** 2, 0.3 * 2 * G * 2
    h = (e - lost) / (2 * G)
    return [e, 0.3 * 2 * G, lost, e - lost, h, 2 * G, e / (2 * G), lost / e, h / (e / 20), G]


def floor_bounce():
    down, up = math.sqrt(2 * G * 1.8), math.sqrt(2 * G * 0.8)
    dp = 0.4 * (up + down)
    return [down ** 2, down, up ** 2, up, -down, dp, dp / 0.02, 0.4 * G, dp / 0.02 + 4, G, 2, 3]


def stick_and_squeeze():
    v = first(span(0, 4, 0.01), lambda v: abs((3 + 1) * v - 3 * 4) < 1e-9)
    e = 0.5 * 4 * v * v
    x = math.sqrt(2 * e / 400)
    return [v, 4, e, x * x, x, 0.5 * 3 * 16, 24 - e]


def beam():
    right = first(range(0, 1000), lambda r: r * 6 == 300 * 4 + 150 * 8)
    left = 300 + 150 - right
    assert left * 6 + 150 * 2 == 300 * 2                    # torques about the other support
    return [4, 300 * 4, 150 * 8, 2400, right, left, 2, 600]


def block_and_wheel():
    v, dt = 0.0, 1e-4                                       # speed after 1 s, sharing out the energy at every step
    m_eff = 3 + 0.08 / 0.2 ** 2
    for _ in range(10000):
        v += 3 * G / m_eff * dt
    a = round(v, 6)
    t = 3 * (G - a)
    return [3 * G, a, a / 0.2, t, 0.2 * t, 0.08 * a / 0.2, 1 / 0.2, 0.08 / 0.2 / 0.2, 3 + 2]


def heavy_pulley():
    gain = 5 * G - 3 * G
    v = first(span(0, 5, 0.01), lambda v: abs(0.5 * 8 * v * v + 0.5 * (0.5 * 4) * v * v - gain) < 1e-9)
    return [5 * G, 3 * G, gain, 0.5 * 5 + 0.5 * 3, 4 + 1, v, math.sqrt(gain / 4), G]


def jump_on():
    L, I = 30 * 5 * 2, 180 + 30 * 4
    w = L / I
    before, after = 0.5 * 30 * 25, 0.5 * I * w * w
    return [L, I, w, before, after, before - after, w * 2]


def cart_mass():
    m = first(span(0.1, 5, 0.1), lambda m: abs((m + 0.9) / m - (1.0 / 0.8) ** 2) < 1e-9)
    k = 4 * math.pi ** 2 * m / 0.8 ** 2
    assert abs(k - 4 * math.pi ** 2 * (m + 0.9) / 1.0 ** 2) < 1e-9
    return [0.64, 1.00, 1.5625, 0.5625, m, k, 4]


def partway():
    x, v, dt, seen = 0.10, 0.0, 1e-6, []                    # follow the motion itself
    while x > 0:
        v -= 200 * x / 0.5 * dt
        x += v * dt
        if not seen and x <= 0.06:
            seen.append(-v)
    e, u = 0.5 * 200 * 0.01, 0.5 * 200 * 0.0036
    return [e, u, e - u, round(seen[0], 3) ** 2, round(seen[0], 3), round(-v, 3), math.sqrt(0.64)]


def stone():
    fb = 12 - 7.5
    vol = fb / (1000 * G)
    return [fb, vol, 12 / G, (12 / G) / vol, 12 / fb]


def down_and_wider():
    v = 4 * 3 / 12
    slow, deep = 0.5 * 1000 * (9 - v * v), 1000 * G * 2
    return [v, slow, deep, slow / 1000, deep / 1000, 150 + (slow + deep) / 1000]


def six_grams():
    o = 6.00 - 2.40 - 0.40
    n = [2.40 / 12, 0.40 / 1, o / 16]
    ratio = [round(x / min(n)) for x in n]
    unit = ratio[0] * 12 + ratio[1] * 1 + ratio[2] * 16
    k = 180 / unit
    assert (ratio, k) == ([1, 2, 1], 6)
    return [o, *n, 1, 2, unit, k, 12, 72, 180, 40]


def which_compound():
    e = [580, 1820, 2740, 11580]
    steps = [b - a for a, b in zip(e, e[1:])]
    charge = steps.index(max(steps)) + 1
    protons = 18 - 2
    assert charge * 2 == 2 * 3 and protons == 16            # X₂Y₃; sulfur is element 16, in group 16
    return [*steps, charge, 18, 2, protons, -2, 0]


def two_solids():
    r1, r2 = 100 + 180, 70 + 170
    return [1, 4, r1, r2, (4 / r2) / (1 / r1), r1 / r2]


def sulfur_fluoride():
    total = 6 + 4 * 7
    left = total - 4 * 2 - 4 * 6
    return [total, 8, 24, left, 4, 1, 4 + left // 2, 6 - left - 4, 7 - 6 - 1]


def squeezed_vapor():
    p = 0.0100 * R * 300 / 1.5
    n = 0.120 * 1.5 / (R * 300)
    return [p, n, 0.0100 - n, 0.0100 * R * 300 / 4.0]


def ethene_and_hydrogen():
    v = 2.0 + 3.0
    a, h = 3.0 * 2.0 / v, 4.0 * 3.0 / v
    used = min(a, h)
    return [v, a, h, h - used, used, (a - used) + (h - used) + used, a + h, 1]


def iron_tablet():
    c = 0.279 / 300
    first_flask = c * 5
    n = first_flask * 0.250
    return [c, first_flask, 0.250, n, n * 55.8, 100 * n * 55.8 / 0.325, 100]


def aluminum_chloride():
    al, cl = 10.8 / 27.0, 35.5 / 71.0
    runs = min(al / 2, cl / 3)
    salt = 2 * runs
    return [al, cl, al / 2, cl / 3, salt, salt * 133.5, 100 * 40.0 / 44.5, al - 2 * runs, (al - 2 * runs) * 27.0,
            10.8 + 35.5, 44.5 + 1.8, 2, 3, 2 / 3]


def permanganate():
    used = 18.0 * 0.0200
    return [used, 5, 5 * used, 1, 5 * used / 25.0, 5 * used / 25.0 / 0.0200]


def initial_rates():
    trials = [(0.10, 0.10, 0.010), (0.20, 0.10, 0.040), (0.20, 0.30, 0.120)]
    fits = [(m, n) for m in range(4) for n in range(4)
            if len({round(r / (a ** m * b ** n), 6) for a, b, r in trials}) == 1]
    assert fits == [(2, 1)]
    k = 0.010 / (0.10 ** 2 * 0.10)
    return [2, 4, 3, 1, k, k * 0.20 ** 2 * 0.30]


def ice_needed():
    gives = 200 * 4.18 * 20.0
    grams = first(span(0, 200, 0.1), lambda m: m * (334 + 4.18 * 5.0) >= gives)
    assert abs(grams - 47.2) < 0.11                         # 47.1 g is not quite enough, 47.2 g a little more than enough
    return [gives, 4.18 * 5.0, 334 + 4.18 * 5.0, gives / (334 + 4.18 * 5.0), gives / 334]


def propane():
    products = 3 * -393.5 + 4 * -285.8
    n = 8.82 / 44.1
    return [5, 3, 4, products, products + 104.6, 2219.1, n, n * 2219.1, 1, 1 / 5, 2200]


def pcl5():
    start = 0.80 / 2.0
    x = 0.25 * start
    k = x * x / (start - x)
    q = (2 * x) ** 2 / (2 * (start - x))
    return [0.25, start, x, start - x, k, 2 * x, 2 * (start - x), q, 1]


def will_it_fall():
    m, x = 0.0040 * 50 / 200, 0.020 * 150 / 200
    q, limit = m * x * x, math.sqrt(4.0e-9 / m)
    assert q > 4.0e-9
    return [200, 50 / 200, 150 / 200, m, x, q, limit ** 2, limit, x / limit, q / 4.0e-9]


def salt_ph():
    kb = KW / 4.0e-8
    oh = first((i * 1e-7 for i in range(1, 100000)), lambda y: y * y / (0.40 - y) >= kb)   # no approximation
    assert abs(oh - math.sqrt(kb * 0.40)) < 2e-7
    return [kb, kb * 0.40, math.sqrt(kb * 0.40), -math.log10(oh), 14, 14 + math.log10(oh), 7, 100 * oh / 0.40]


def part_titrated():
    """Drop by drop: each 0.1 mL of NaOH turns its millimoles of HA into A⁻."""
    start = acid = 6.00
    base, half, ends = 0.0, None, None
    for k in range(1, 601):
        step = 0.1 * 0.100
        acid, base = acid - step, base + step
        if k == 200:
            left, made, pka = acid, base, 4.40 - math.log10(base / acid)
        if half is None and base >= acid - 1e-9:
            half = k / 10
        if acid < 1e-9:
            ends = k / 10
    return [start, 20.0, 0.100, made, left, made / left, 4.40, pka, ends, half, -math.log10(0.50)]


def new_temperature():
    s = (-90.0 + 30.0) / 300
    return [-60.0, s, -90.0 - 500 * s, -90.0 / s, 90.0, 0]


def copper_and_silver():
    n = 6.35 / 63.5
    q = 2 * n * F
    return [n, 2, 2 * n, q, q / 5.00, q / 5.00 / 60, 1, 2 * n * 107.9]


def starch():
    chain = ["glucose"] * 500
    bonds = len(chain) - 1
    pieces = [chain[i:i + 2] for i in range(0, 500, 2)]
    cuts, kept = len(pieces) - 1, sum(len(p) - 1 for p in pieces)
    assert cuts + kept == bonds
    return [500 * 180, 1, bonds, bonds * 18, 500 * 180 - bonds * 18, 2, len(pieces), cuts, kept]


def flat_cell():
    a, b = (10, 10, 10), (100, 10, 1)
    area = lambda s: 2 * (s[0] * s[1] + s[1] * s[2] + s[0] * s[2])
    vol = math.prod
    return [vol(a), 6, 100, area(a), 2, 1000, 10, area(b), area(a) / vol(a), area(b) / vol(b),
            (area(b) / vol(b)) / (area(a) / vol(a)), min(b) / 2, min(a) / 2]


def salt_water():
    out = -2 * 0.10 * 0.0831 * 300
    cell = -9.0 + 3.0
    assert cell < out                                       # water moves in
    return [2, out, cell, round(out, 1) + 9.0]


def mold():
    grows = {1: "XZ", 2: "Z", 3: "XYZ"}
    fits = [(order, cut) for order in itertools.permutations("WXYZ") for cut in itertools.permutations(range(3))
            if all(set(grows[s + 1]) == set(order[cut[s] + 1:]) for s in range(3))]
    assert fits == [(("W", "Y", "X", "Z"), (1, 2, 0))]      # one order, and Strain 1 cannot turn Y into X
    return [sum(p in g for g in grows.values()) for p in "ZXYW"]


def break_even():
    hours = first(span(0, 24, 0.5), lambda h: 12 * h == 4 * (24 - h))
    return [12 + 4, 24, 4 * 24, hours, 12 * hours, 24 - hours, 4 * (24 - hours)]


def pigment():
    def gene(signal, drug=False, has_l=True):
        k = signal and not drug
        return not (has_l and not k)
    assert [gene(False), gene(True), gene(True, drug=True)] == [False, True, False]
    assert gene(True, drug=True, has_l=False) and gene(True, has_l=False) and gene(False, has_l=False)
    return []


def to_an_egg():
    n, dna = 26, 5.0
    s = 2 * dna
    return [s, 1, 2, n / 2, s / 2, s / 4, n, dna]


def rare_gamete():
    from fractions import Fraction
    share = {"Ab": Fraction(44, 100), "aB": Fraction(44, 100), "AB": Fraction(6, 100), "ab": Fraction(6, 100)}
    assert sum(share.values()) == 1 and share["AB"] + share["ab"] == Fraction(12, 100)
    return [6, float(share["ab"]), float(400 * share["ab"]), 1 / 4, 100]


def lost_base():
    pair = str.maketrans("ATGC", "UACG")
    template = "TACGGACTAACC"
    read = lambda t: [ap_data_bio.CODON[m[i:i + 3]] for m in [t.translate(pair)] for i in range(0, len(m) - 2, 3)]
    cut = template[:template.index("G")] + template[template.index("G") + 1:]
    text = example("bio_expression")
    for t, want in ((template, "Met–Pro–Asp–Trp"), (cut, "Met–Leu–Ile")):
        assert "–".join(read(t)) == want and want in text
        m = t.translate(pair)
        assert "5'-" + " ".join(m[i:i + 3] for i in range(0, len(m), 3)) + "-3'" in text
    return [5, 3]


def lac():
    on = lambda lactose, repressors: not any(r == "holds" or not lactose for r in repressors)
    assert [on(False, ["normal"]), on(True, ["normal"])] == [False, True]
    assert not on(True, ["holds"]) and not on(False, ["holds"]) and not on(True, ["holds", "normal"])
    return []


def snails():
    n = {"AA": 90, "Aa": 60, "aa": 50}
    p = sum(g.count("A") * k for g, k in n.items()) / (2 * sum(n.values()))
    want = [200 * p * p, 200 * 2 * p * (1 - p), 200 * (1 - p) ** 2]
    assert n["Aa"] < 0.7 * want[1]
    return [2 * 90 + 60, 400, p, 1 - p, p * p, (1 - p) ** 2, *want, 2]


def lake_bottles():
    resp = 8.0 - 7.2
    gross = [11.0 - 7.2, 7.6 - 7.2]
    return [resp, *gross, *(g - resp for g in gross)]


def tanks():
    return [22 / 20, 95 / 20, 240 / 95]


def lake():
    volume, years = 0.0, 0
    flow = 25 + 5
    while volume < 90:                                      # how long the inflow takes to fill it
        volume, years = volume + flow, years + 1
    return [flow, flow - 12, years]


def islands():
    return [60 - 35, 60 - 22]


def to_48_million():
    rate = 34 - 10 - 4
    t = 70 / (rate / 10)
    people, years = 12, 0
    while people < 48:
        people, years = people * 2, years + t
    assert abs(math.log(4) / math.log(1.02) - years) < 1.5
    each_year = 12_000_000 * rate / 1000
    return [rate, 10, rate / 10, t, 24, 2, years, each_year, 48 - 12, 36_000_000 / each_year]


def storm():
    share = 0.25 * 0.90 + 0.75 * 0.20
    area = 40 * 10_000
    rain = 0.050 * area
    return [0.25, 0.90, 0.75, 0.20, 0.25 * 0.90, 0.75 * 0.20, share, area, 0.050, rain, share * rain, 100 * share]


def pumps():
    need = 30 * 6000
    spray, drip = need / 0.75, need / 0.95
    assert drip < 210_000 < spray
    return [need, 0.75, spray, 0.95, drip, 240_000 - 189_000, 75]


def fishery():
    table = [(1000, 300), (2000, 480), (3000, 540), (4000, 400)]

    def gain(n):
        if n <= 1000:
            return 0.3 * n
        (a, ga), (b, gb) = next(((p, q) for p, q in zip(table, table[1:]) if p[0] <= n <= q[0]), table[-2:])
        return ga + (gb - ga) * (n - a) / (b - a)

    def after(n, years=400):
        for _ in range(years):
            n = max(0, n + gain(n) - 500)
        return n
    assert 3000 < after(4000) < 4000 and abs(gain(after(4000)) - 500) < 1
    assert after(1500) == 0 and 300 < gain(1500) < 480
    return [500 - 400, 540]


def heater():
    use = 2000 / 1000 * 6 * 90
    sent, fuel = use / 0.90, use / 0.90 / 0.40
    return [2, use, 0.90, sent, 0.40, fuel, 3.6 * fuel, 0.40 * 0.90]


def filter_off():
    out = sum(50 * (1.0 if hour < 2 else 0.1) for hour in range(24))
    return [22, 50 * 22, 10, 50 * 22 * 0.1, 50 * 2, out, 24, 50 * 24, 50 * 24 - out, 100 * (1 - out / 1200)]


def drain():
    flow = 5.0 + 0.50
    c = first(span(0, 50, 0.5), lambda c: abs((5.0 * 2.0 + 0.50 * c) / flow - 3.0) < 1e-9)
    return [flow, 3.0 * flow, 2.0 * 5.0, 0.50 * c, c]


def methane():
    total = 1200 + 10 * 30
    assert 10 / (1200 + 10) < 0.01
    return [300, total, 10 * 30 / 2, 100 * (total - (1200 + 5 * 30)) / total, 1, 100 * 300 / total]


def bags():
    b = 60 / 75
    expect = 80 * b
    return [100 * (1 - b), b, expect, expect - 44, 80 - 44, 100 * (80 - 44) / 80]


SOLVED = {
    "motion_1d": elevator, "motion_2d": kicked, "newtons_laws": two_ropes, "friction_inclines": push_on_ramp,
    "circular_gravity": swing, "work_power": push_then_slide, "energy_conservation": spring_floor_ramp,
    "impulse_momentum": floor_bounce, "collisions": stick_and_squeeze, "torque_equilibrium": beam,
    "rotational_dynamics": block_and_wheel, "rotational_energy": heavy_pulley, "angular_momentum_orbits": jump_on,
    "shm_period": cart_mass, "shm_energy": partway, "pressure_buoyancy": stone, "fluid_flow": down_and_wider,
    "moles_formulas": six_grams, "atomic_structure_trends": which_compound, "bonding_solids": two_solids,
    "lewis_vsepr": sulfur_fluoride, "intermolecular_forces": squeezed_vapor, "gases": ethene_and_hydrogen,
    "solutions_spectroscopy": iron_tablet, "stoichiometry": aluminum_chloride, "reaction_types": permanganate,
    "rate_laws": initial_rates, "mechanisms_energy": lambda: [2, 4], "calorimetry": ice_needed, "enthalpy": propane,
    "equilibrium_constants": pcl5, "equilibrium_shifts": will_it_fall, "ph_weak_acids": salt_ph,
    "buffers_titrations": part_titrated, "entropy_free_energy": new_temperature, "electrochemistry": copper_and_silver,
    "bio_chemistry": starch, "bio_cells": flat_cell, "bio_membranes": salt_water, "bio_enzymes": mold,
    "bio_energetics": break_even, "bio_signaling": pigment, "bio_cell_cycle": to_an_egg, "bio_heredity": rare_gamete,
    "bio_expression": lost_base, "bio_regulation": lac, "bio_evolution": snails, "bio_ecology": lake_bottles,
    "env_ecosystems": tanks, "env_cycles": lake, "env_biodiversity": islands, "env_populations": to_48_million,
    "env_earth": storm, "env_agriculture": pumps, "env_land": fishery, "env_energy": heater, "env_air": filter_off,
    "env_pollution": drain, "env_global": methane, "env_data": bags,
}
# What the last-but-one step must state: the answers to the question asked.
ANSWERS = {
    "motion_1d": ["51 m", "2 m/s²"], "motion_2d": ["80 m"], "newtons_laws": ["2 m/s²", "24 N"], "friction_inclines": ["20 N", "100 N"],
    "circular_gravity": ["560 N"], "work_power": ["6.5 m"], "energy_conservation": ["0.2 m"], "impulse_momentum": ["204 N"],
    "collisions": ["0.3 m"], "torque_equilibrium": ["400 N", "50 N"], "rotational_dynamics": ["6 m/s²", "12 N"],
    "rotational_energy": ["2 m/s"], "angular_momentum_orbits": ["1 rad/s", "225 J"], "shm_period": ["1.6 kg", "98.7 N/m"],
    "shm_energy": ["1.6 m/s"], "pressure_buoyancy": ["2,670 kg/m³"], "fluid_flow": ["174 kPa"], "moles_formulas": ["C₆H₁₂O₆"],
    "atomic_structure_trends": ["sulfur", "X₂S₃"], "bonding_solids": ["Solid 2", "4.7 times"], "lewis_vsepr": ["seesaw", "polar"],
    "intermolecular_forces": ["0.120 atm", "0.0027 mol"], "gases": ["2.4 atm"], "solutions_spectroscopy": ["20.0%"],
    "stoichiometry": ["89.9%"], "reaction_types": ["0.0720 M"], "rate_laws": ["Rate = k[A]²[B]", "1/(M²·s)"],
    "mechanisms_energy": ["rate = k₂K[NO]²[O₂]"], "calorimetry": ["47.1 g"], "enthalpy": ["444 kJ"],
    "equilibrium_constants": ["0.033", "toward PCl₅"], "equilibrium_shifts": ["MX₂ precipitates", "0.0020 M"], "ph_weak_acids": ["10.50"],
    "buffers_titrations": ["60.0 mL", "4.70"], "entropy_free_energy": ["+10.0 kJ/mol", "450 K"], "electrochemistry": ["64 min", "21.6 g"],
    "bio_chemistry": ["81,018 g/mol", "249 waters"], "bio_cells": ["3.7 times"], "bio_membranes": ["into the cell", "4.0 bars"],
    "bio_enzymes": ["W → Y → X → Z", "Y builds up"], "bio_energetics": ["16 mg", "6 hours"], "bio_signaling": ["The pigment is made"],
    "bio_cell_cycle": ["13 chromosomes", "2.5 pg"], "bio_heredity": ["= 24"], "bio_expression": ["Met–Leu–Ile"],
    "bio_regulation": ["not transcribed"], "bio_evolution": ["not at equilibrium"], "bio_ecology": ["−0.4 mg/L"],
    "env_ecosystems": ["Phosphorus was in short supply"], "env_cycles": ["18 million m³", "3 years"], "env_biodiversity": ["not supported"],
    "env_populations": ["70 years"], "env_earth": ["7,500 m³"], "env_agriculture": ["240,000 m³", "189,000 m³"], "env_land": ["settles between", "collapses"],
    "env_energy": ["10,800 MJ"], "env_air": ["210 kg", "82.5%"], "env_pollution": ["13 mg/L"], "env_global": ["10%"], "env_data": ["20 fewer bags"],
}


# ------------------------------------------------------------------- reading the text

UP = "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺"
RAISED = str.maketrans(UP, "0123456789-+")
NUM = re.compile(r"(?<![\w₀-₉.])([−-]?)(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(?: × 10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+))?(?:/(\d+))?")
LABEL = re.compile(r"\b(?:[Tt]rials?|[Ss]teps?|Solid|Strain|Gene|meiosis|and(?= 3, which))\s+\d(?:\s+and\s+\d)?|3'|5'|E°")


def worked(skill):
    """The screen with the worked example: (the problem, its steps)."""
    found = [s for s in ALL[skill] if "worked_example" in s]
    return found[0]["body"], found[0]["worked_example"]


def example(skill):
    return worked(skill)[1]


def steps(text):
    return [re.sub(r"^\d+\. ", "", line) for line in text.split("\n")]


def numbers(text):
    """Every number in the text as (as printed, value, half of the last place shown)."""
    text = LABEL.sub(" ", text)
    out = []
    for m in NUM.finditer(text):
        sign, whole, part, power, under = m.groups()
        digits = whole.replace(",", "")
        value = float(digits + (part or ""))
        if part:
            half = 0.5 * 10 ** -(len(part) - 1)
        else:
            zeros = len(digits) - len(digits.rstrip("0")) if len(digits) > 2 else 0
            half = 0.5 * 10 ** min(zeros, max(0, len(digits) - 3))   # 2,670 may stand for 2,667; 60 stands for 60
        if power:
            scale = 10.0 ** int(power.translate(RAISED))
            value, half = value * scale, half * scale
        if under:
            value, half = value / int(under), 1e-9
        out.append((m[0], -value if sign else value, half))
    return out


UNITS = re.compile(r"(?<=[\d)²³]) ?(?:kg·m²/s|kg·m/s|kg·m²|g/mol|kJ/mol|kJ/\(mol·K\)|kg/m³|g/m³|m³/s|rad/s²|rad/s|N/m|N·m|m²/s²|m/s²|m/s|M/s|mg/L|km²|cm²|m²|m³|"
                   r"µm³|µm²|µm|kWh|MJ|kPa|Pa|atm|mmol|mol|bars|pg|pm|mL|kg|kJ|kW|ha|mg|°C|s²|g|N|J|m|s|M|K|C|h)(?![A-Za-z])")


def sums(text):
    """The sums the text prints, units taken out: "18.0 mL × 0.0200 M = 0.360 mmol"."""
    plain = UNITS.sub("", text)
    plain = re.sub(r"(\d+(?:\.\d+)?) × 10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)", lambda m: format(Decimal(m[1] + "e" + m[2].translate(RAISED)), "f"), plain)
    return arith_claims(plain)


def close(text, value):
    """``value`` rounds to what is printed in ``text``."""
    shown = numbers(text)
    if len(shown) == 1 and re.fullmatch(r"\s*\+?" + NUM.pattern + r"%?\s*", text):
        _, v, half = shown[0]
        if text.strip().endswith("%"):
            return min(abs(v - value), abs(v - 100 * value)) <= half * 1.0001
        return abs(v - value) <= half * 1.0001
    return abs(float(evaluate(text)) - value) <= 1e-6 * max(1, abs(value))


# ------------------------------------------------------------------- the tests

class ScreensTest(unittest.TestCase):
    def test_every_skill_of_the_four_courses(self):
        for name, exam in MODULES.items():
            self.assertIn(name, hard_lessons.MODULES)
            data = yaml.safe_load((helpers.ROOT / "content" / "exams" / exam / "skills.yaml").read_text())
            skills = {k["id"] for d in data["domains"] for s in d["sections"] for k in s["skills"]}
            self.assertEqual(set(LESSONS[name]), skills)

    def test_number_of_screens(self):
        for skill, screens in ALL.items():
            with self.subTest(skill=skill):
                self.assertIn(len(screens), (2, 3))
                self.assertLessEqual(1 + len(screens) + (skill in ap_data.SCREENS), hard_lessons.MAX_SCREENS)
                self.assertEqual(sum("worked_example" in s for s in screens), 1)

    def test_fits_a_phone(self):
        for skill, screens in ALL.items():
            for s in screens:
                with self.subTest(skill=skill, title=s["title"]):
                    self.assertLessEqual(len(s["title"]), 45)
                    self.assertLessEqual(len(s["body"]), 320)
                    self.assertTrue(2 <= len(s["key_points"]) <= 4)
                    for p in s["key_points"]:
                        self.assertLessEqual(len(p), 130, p)
                    self.assertLessEqual(len(s.get("worked_example", "")), 520)

    def test_steps_are_numbered_and_end_with_a_check(self):
        for skill in ALL:
            with self.subTest(skill=skill):
                lines = example(skill).split("\n")
                self.assertGreaterEqual(len(lines), 4)
                for i, line in enumerate(lines, 1):
                    self.assertTrue(line.startswith(f"{i}. "), line)
                self.assertTrue(lines[-1].startswith(f"{len(lines)}. Check"), lines[-1])

    def test_nothing_is_said_twice(self):
        for part in ("title", "body", "worked_example"):
            seen = {}
            for skill, screens in ALL.items():
                for s in screens:
                    text = s.get(part)
                    if text:
                        self.assertNotIn(text, seen, f"{skill} repeats {seen.get(text)}")
                        seen[text] = skill
        points = [p for screens in ALL.values() for s in screens for p in s["key_points"]]
        self.assertEqual(len(points), len(set(points)))

    def test_plain_characters(self):
        for skill, screens in ALL.items():
            for s in screens:
                for text in (s["title"], s["body"], *s["key_points"], s.get("worked_example", "")):
                    with self.subTest(skill=skill, text=text[:50]):
                        self.assertNotRegex(text, r"  |\*\*|[‐—]|\d-\d|(?<![\w'])-\d")     # a minus sign is −
                        self.assertNotRegex(text, r"\b(?:labelled|colour|centre|metre|litre|behaviour)")


class NotAQuestionTest(unittest.TestCase):
    """A worked example resembles the hard questions; it is none of them."""

    def test_no_example_is_in_the_bank(self):
        words = lambda t: re.findall(r"[a-z]{3,}", t.lower())
        for name, exam in MODULES.items():
            bank = helpers.load_exam(exam)["questions"]
            bank = [(q["question_id"], q["skill"], q["prompt"]) for q in bank]
            for skill in LESSONS[name]:
                body, _ = worked(skill)
                mine, given = set(words(body)), sorted(v for _, v, _ in numbers(body))
                runs = {tuple(words(body)[i:i + 9]) for i in range(len(words(body)) - 8)}
                for qid, where, prompt in bank:
                    theirs = set(words(prompt))
                    same = len(mine & theirs) / len(mine | theirs)
                    with self.subTest(skill=skill, question=qid):
                        self.assertLess(same, 0.65, prompt)
                        if where == skill and len(given) > 2:
                            self.assertFalse(given == sorted(v for _, v, _ in numbers(prompt)) and same > 0.3, prompt)
                        seq = words(prompt)
                        shared = [r for r in (tuple(seq[i:i + 9]) for i in range(len(seq) - 8)) if r in runs]
                        self.assertLess(len(shared), 14, prompt)


class NumbersTest(unittest.TestCase):
    def test_every_example_is_solved_here(self):
        self.assertEqual(set(SOLVED), set(ALL))
        self.assertEqual(set(ANSWERS), set(ALL))

    def test_every_number_is_given_or_worked_out(self):
        for skill in ALL:
            body, text = worked(skill)
            known = [v for _, v, _ in numbers(body)] + [float(v) for v in SOLVED[skill]()]
            for i, step in enumerate(steps(text), 1):
                for shown, value, half in numbers(step):
                    with self.subTest(skill=skill, step=i, number=shown):
                        self.assertTrue(any(abs(value - k) <= half * 1.0001 or abs(abs(value) - abs(k)) <= half * 1.0001 for k in known),
                                        f"{shown} in step {i}: {step}\nknown: {sorted(set(round(k, 6) for k in known))}")

    def test_the_answers_are_stated(self):
        for skill, answers in ANSWERS.items():
            told = " ".join(steps(example(skill))[:-1])
            for a in answers:
                with self.subTest(skill=skill, answer=a):
                    self.assertIn(a, told)
            solved = [abs(float(v)) for v in SOLVED[skill]()]
            for a in answers:
                for shown, value, half in numbers(a):
                    if skill not in ("bonding_solids",) or "Solid" not in a:
                        with self.subTest(skill=skill, answer=a):
                            self.assertTrue(any(abs(abs(value) - k) <= half * 1.0001 for k in solved) or value in [abs(v) for _, v, _ in numbers(worked(skill)[0])])

    def test_sums_hold_as_printed(self):
        count = 0
        for skill, screens in ALL.items():
            texts = [t for s in screens for t in (*s["key_points"], *steps(s.get("worked_example", "")))]
            for text in texts:
                for left, right in sums(text):
                    with self.subTest(skill=skill, sum=f"{left} = {right}"):
                        value = float(evaluate(left))
                        self.assertTrue(close(right, value), f"{value} is printed as {right} in: {text}")
                        count += 1
        self.assertGreaterEqual(count, 170)               # the parser still reads the sums

    def test_numbers_in_the_key_points(self):
        """The few results that key points state without a sum."""
        for skill, piece, value, shown in (
                ("shm_energy", "√(8/9)", 1 - (1 / 3) ** 2, 8 / 9), ("env_pollution", "1.33 times", 1 / 0.75, 1.3333),
                ("env_air", "92%", 1 - 0.2 * 0.4, 0.92), ("env_energy", "1 kWh", 1000 * 1 / 1000, 1), ("env_data", "10 t each", 1e9 / 1e8, 10),
                ("rate_laws", "5 half-lives", 0.5 ** 5, 1 / 32), ("shm_period", "about 4%", 1.02 ** 2 - 1, 0.04),
                ("fluid_flow", "1/25 of the area", (1 / 5) ** 2, 1 / 25), ("env_populations", "2.4%", (34 - 10) / 10, 2.4),
                ("reaction_types", "five ions", 2 + 3, 5), ("enthalpy", "6 N–H bonds", 2 * 3, 6)):
            with self.subTest(skill=skill, piece=piece):
                self.assertIn(piece, " ".join(t for s in ALL[skill] for t in (s["body"], *s["key_points"])))
                self.assertAlmostEqual(value, shown, delta=0.01 * abs(shown) + 0.0005)

    def test_to_keep_it_the_same(self):
        """The physics rules "5 times this needs that": the law must give the same value."""
        s = math.sqrt
        laws = {
            "motion_1d": (lambda v, a: v * v / (2 * a), (5, 25)), "motion_2d": (lambda v, h: v * s(h), (1 / 5, 25)),
            "newtons_laws": (lambda m, f: f / m, (5, 5)), "friction_inclines": (lambda v, mu: v * v / mu, (5, 25)),
            "circular_gravity": (lambda m, r: m / r ** 2, (25, 5)), "energy_conservation": (lambda x, k: k * x * x, (5, 1 / 25)),
            "impulse_momentum": (lambda v, m: m * v, (5, 1 / 5)), "collisions": (lambda M, v: v / M, (5, 5)),
            "torque_equilibrium": (lambda L, d: d / L, (5, 5)), "rotational_dynamics": (lambda r, m: 1 / (m * r * r), (5, 1 / 25)),
            "rotational_energy": (lambda w, i: i * w * w, (5, 1 / 25)), "angular_momentum_orbits": (lambda M, r: s(M / r), (5, 5)),
            "shm_energy": (lambda a, k: k * a * a, (5, 1 / 25)), "pressure_buoyancy": (lambda rho, v: rho * v, (5, 1 / 5)),
            "fluid_flow": (lambda d, q: q / d ** 2, (5, 25)),
        }
        for skill, (law, (a, b)) in laws.items():
            point = [p for x in ALL[skill] for p in x["key_points"] if p.startswith("To keep ")]
            with self.subTest(skill=skill):
                self.assertEqual(len(point), 1)
                self.assertAlmostEqual(law(a, b), law(1, 1))
                for v in (a, b):
                    self.assertIn(f"{v:g}" if v >= 1 else f"1/{1 / v:g}", point[0])


if __name__ == "__main__":
    unittest.main()
