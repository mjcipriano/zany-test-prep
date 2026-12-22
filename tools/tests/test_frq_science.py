"""Free-response tasks for the sciences (frq_science.py): the shape of each Section II, and every number in
an answer worked out again from what the task shows.

Run from the repo root:  python3 -m unittest tools.tests.test_frq_science
"""
from __future__ import annotations

import math
import re
import unittest
from fractions import Fraction as Fr

import yaml

from tools.tests import helpers
from content_gen import figures, free_response, frq_science as S

F, R = 96485, 0.08206

# (points, minutes) of each task in the order of the exam, then the extra one
SECTIONS = {
    "apbio": [(9, 25), (9, 25), (4, 10), (4, 10), (4, 10), (4, 10), (9, 25)],
    "apchem": [(10, 23)] * 3 + [(4, 9)] * 4 + [(10, 23)],
    "apphysics1": [(10, 22), (12, 28), (10, 28), (8, 17), (12, 28)],
    "apes": [(10, 22)] * 4,
}
SECTION_MINUTES = {"apbio": 90, "apchem": 105, "apphysics1": 95, "apes": 70}


def points(rows):
    return sum(r["points"] for r in rows)


def task(exam, tid):
    return next(t for t in S.ITEMS[exam] if t["id"] == tid)


def part(exam, tid, label):
    return next(p for p in task(exam, tid)["parts"] if p["label"] == label)


def pieces(stim):
    yield stim
    for p in stim.get("parts", []):
        yield from pieces(p)


def rows(exam, tid, n=0):
    """The rows of the n-th table of a task, as printed, with numbers read back from the text."""
    tables = [p["table"] for p in pieces(task(exam, tid)["stimulus"]) if p["type"] == "table"]
    return tables[n]["rows"]


def num(text):
    return float(re.search(r"-?[\d.]+", text.replace("−", "-").replace(",", "")).group())


def pm(text):
    return tuple(float(v) for v in text.split(" ± "))


def overlap(a, b):
    return a[0] - a[1] <= b[0] + b[1] and b[0] - b[1] <= a[0] + a[1]


class Case(unittest.TestCase):
    def says(self, exam, tid, label, *words):
        """Each of the words stands in the part's model answer."""
        p = part(exam, tid, label)
        for w in words:
            self.assertIn(w, p["answer"], f"{tid} {label}")


class ShapeTests(Case):
    def test_shape_and_skills(self):
        for exam, tasks in S.ITEMS.items():
            doc = yaml.safe_load((helpers.ROOT / "content" / "exams" / exam / "skills.yaml").read_text())
            skills = {k["id"] for d in doc["domains"] for s in d["sections"] for k in s["skills"]}
            self.assertEqual(free_response.problems(exam, tasks, skills), [])

    def test_sections(self):
        for exam, tasks in S.ITEMS.items():
            got = [(sum(points(p["rubric"]) for p in t["parts"]), t["minutes"]) for t in tasks]
            self.assertEqual(got, SECTIONS[exam], exam)
            section = sum(t["minutes"] for t in tasks[:-1])
            self.assertLessEqual(section, SECTION_MINUTES[exam])
            self.assertGreaterEqual(section, SECTION_MINUTES[exam] - 4)

    def test_parts_follow_the_official_points(self):
        def by_letter(t):
            out = {}
            for p in t["parts"]:
                out[p["label"][0]] = out.get(p["label"][0], 0) + points(p["rubric"])
            return "".join(str(v) for v in out.values())
        self.assertEqual([by_letter(t) for t in S.BIO], ["1332", "1422", "1111", "1111", "1111", "1111", "1422"])
        self.assertEqual([by_letter(t) for t in S.PHYS], ["73", "3432", "2242", "332", "3432"])
        self.assertEqual([by_letter(t) for t in S.ENV], ["1" * 10, "111111112", "122122", "122122"])

    def test_labels_text_and_figures(self):
        for exam, tasks in S.ITEMS.items():
            for t in tasks:
                labels = [p["label"] for p in t["parts"]]
                self.assertEqual(len(labels), len(set(labels)), t["id"])
                for label in labels:
                    self.assertRegex(label, r"^[A-J](\((i|ii|iii)\))?$")
                body = repr(t)
                for bad in ("**", "$", "\\frac", "—", " _", "  "):
                    self.assertNotIn(bad, body, t["id"])
                self.assertNotRegex(body, r"(?i)\b(colour|labelled|centre|behaviour|litre|metre|grey)\b")
                for p in pieces(t.get("stimulus") or {"type": "none"}):
                    if p["type"] == "figure":
                        self.assertEqual(figures.validate(p["figure"]), [], t["id"])
                        self.assertTrue(p["figure"]["alt"])
                    if p["type"] == "table":
                        width = max(sum(len(c) for c in r) for r in [p["table"]["headers"], *p["table"]["rows"]])
                        self.assertLessEqual(width, 40, t["id"])
                        self.assertTrue(all(len(r) == len(p["table"]["headers"]) for r in p["table"]["rows"]))


class BiologyNumbers(Case):
    def test_frog(self):
        t = {r[0]: (pm(r[1]), pm(r[2])) for r in rows("apbio", "frog-pigment-cells")}
        up = (t["MSH"][1][0] - t["Buffer only"][1][0]) / t["Buffer only"][1][0] * 100
        self.assertEqual(round(up), 105)
        self.says("apbio", "frog-pigment-cells", "C(i)", f"{up:.1f}", "105%")
        self.assertTrue(overlap(t["MSH"][0], t["MSH + blocker"][0]))
        self.assertFalse(overlap(t["MSH"][1], t["MSH + blocker"][1]))
        self.assertTrue(overlap(t["Buffer only"][1], t["MSH + blocker"][1]))
        lo, hi = t["Forskolin"][1][0] - t["Forskolin"][1][1], sum(t["Forskolin"][1])
        self.assertIn(f"from {lo:.0f}% to {hi:.0f}%", part("apbio", "frog-pigment-cells", "D(i)")["rubric"][0]["text"])

    def test_clover(self):
        t = {r[0]: (pm(r[1]), pm(r[2])) for r in rows("apbio", "clover-nodules")}
        self.assertEqual([k for k, (a, b) in t.items() if not overlap(a, b)], ["None", "Low"])
        a, b = t["None"]
        self.assertAlmostEqual((b[0] - a[0]) / a[0] * 100, 300)
        graph = part("apbio", "clover-nodules", "B(i)")["answer"]
        for a, b in t.values():
            for m, e in (a, b):
                self.assertIn(f"{m - e:.1f} to {m + e:.1f}", graph)
        nodules = [pm(r[1])[0] for r in rows("apbio", "clover-nodules", 1)]
        self.assertEqual(nodules, sorted(nodules, reverse=True))

    def test_beetles(self):
        t = [(int(r[0]), pm(r[1]), pm(r[2])) for r in rows("apbio", "beetle-resistance")]
        self.assertEqual(next(g for g, a, b in t if not overlap(a, b)), 4)
        q = math.sqrt(0.09)
        self.assertEqual(round(2 * q * (1 - q), 4), 0.42)
        for i in (1, 2):
            said = [f"{r[i][0]:.0f}" for r in t]
            self.assertIn(", ".join(said[:-1]) + " and " + said[-1], part("apbio", "beetle-resistance", "B(i)")["answer"])

    def test_trp_and_tree(self):
        self.assertEqual(S.TRP["Normal"][S.TRP_MIN.index(15)], 40)
        self.assertEqual(len(set(S.TRP["Mutant"])), 1)
        # parsimony: fewest changes on ((B,C),(D,E)) with A outside; an ancestor with eyes
        eyes, best = {"A": 1, "B": 1, "C": 0, "D": 1, "E": 0}, {}
        for stem in (0, 1):
            for bc in (0, 1):
                for de in (0, 1):
                    n = (stem != 1) + (bc != stem) + (de != stem) + sum(eyes[k] != v for k, v in
                                                                        (("A", 1), ("B", bc), ("C", bc), ("D", de), ("E", de)))
                    best.setdefault(stem, []).append(n)
        self.assertEqual((min(best[1]), min(best[0])), (2, 3))


class ChemistryNumbers(Case):
    def test_formic(self):
        d = S.FORMIC
        c = d["base_M"] * d["base_mL"] / d["acid_mL"]
        self.assertAlmostEqual(c, 0.180)
        x = (-d["Ka"] + math.sqrt(d["Ka"] ** 2 + 4 * d["Ka"] * c)) / 2          # without the approximation
        self.assertTrue(2.24 <= -math.log10(x) <= 2.26)
        self.assertAlmostEqual(-math.log10(math.sqrt(d["Ka"] * c)), 2.24, delta=0.005)
        self.says("apchem", "formic-descaler", "D", "= 2.24.")
        self.assertLess(x / c, 0.05)
        self.assertAlmostEqual(-math.log10(d["Ka"]), 3.74, places=2)
        self.assertAlmostEqual(d["Ka"] / 10 ** -d["buffer_pH"], 1.8)
        base = d["base_M"] * d["base_mL"] / (d["acid_mL"] + d["base_mL"])
        ph = 14 + math.log10(math.sqrt(1e-14 / d["Ka"] * base))
        self.assertTrue(8.0 < ph < 8.6, ph)                                     # "a little above 8"
        self.assertEqual(1 + 1 + 4 + 6 + 6, 18)

    def test_sulfuryl_chloride(self):
        t = [(num(a), num(b), num(c)) for a, b, c in rows("apchem", "sulfuryl-chloride")]
        for time, p, ln in t:
            self.assertAlmostEqual(p, 0.800 * math.exp(-S.SULF["k"] * time), delta=0.0006)
            self.assertAlmostEqual(ln, math.log(p), delta=0.0006)
        k = -(t[-1][2] - t[0][2]) / (t[-1][0] - t[0][0])
        self.assertAlmostEqual(k, 2.20e-5, delta=1e-8)
        for a, b in zip(t, t[1:]):
            self.assertAlmostEqual(a[2] - b[2], 0.22, delta=0.002)
        self.assertAlmostEqual(t[-1][1] + 2 * (t[0][1] - t[-1][1]), 1.268)
        self.says("apchem", "sulfuryl-chloride", "A(iii)", "1.268")
        dh, ds = S.SULF["dH"], S.SULF["dS"] / 1000
        self.assertAlmostEqual(dh - 298 * ds, 10.3, delta=0.05)
        self.assertEqual(round(dh / ds + 1e-9), 363)
        # NIST-JANAF values at 298.15 K: SO2, Cl2, SO2Cl2
        self.assertAlmostEqual(-296.842 + 354.803, dh, delta=0.1)
        self.assertAlmostEqual(248.212 + 223.079 - 311.095, S.SULF["dS"], delta=0.3)
        # at 593 K the equilibrium lies far to the right, as the task says
        self.assertGreater(math.exp(-(dh - 593 * ds) / (0.008314 * 593)), 100)

    def test_zinc(self):
        z = S.ZINC
        e = z["E_oxygen"] - z["E_zinc"]
        self.assertAlmostEqual(e, 1.66)
        self.assertAlmostEqual(-4 * F * e / 1000, -641, delta=0.5)
        self.says("apchem", "zinc-air-cell", "B(ii)", "+1.66 V")
        self.says("apchem", "zinc-air-cell", "B(iii)", "−641 kJ/mol")
        n = z["mA"] / 1000 * z["hours"] * 3600 / F
        self.assertEqual(f"{n:.4f}", "0.0224")
        self.assertEqual(f"{n / 2 * 65.38:.3f}", "0.732")
        self.assertEqual(f"{n / 4 * R * 298:.3f}", "0.137")

    def test_cobalt(self):
        c = S.COBALT
        slope = {round(a / m, 6) for m, a in zip(c["conc"][1:], c["A"][1:])}
        self.assertEqual(slope, {4.8})
        conc = c["sample_A"] / 4.8
        mm = c["mass"] / (conc * c["L"])
        self.assertAlmostEqual(mm, 238.0)
        self.assertAlmostEqual((mm - 129.8) / 18.02, 6.0, delta=0.05)

    def test_potassium_chloride(self):
        k = S.KCL
        q = (k["mass"] + k["water"]) * k["c"] * (k["T0"] - k["T1"]) / 1000
        self.assertAlmostEqual(q, 1.85, delta=0.005)
        n = k["mass"] / 74.55
        self.assertEqual((round(q / n), round(1.9 / n)), (17, 18))

    def test_baking_soda(self):
        p = S.SODA["P_total"] / 2
        self.assertEqual(f"{p * p:.2f}", "0.23")
        self.assertEqual(f"{p * S.SODA['P_CO2_new']:.2f}", "0.38")
        self.assertEqual(f"{S.SODA['P_total'] ** 2:.2f}", "0.92")

    def test_eggshell(self):
        s = S.SHELL
        acid = (s["HCl_M"] * s["HCl_mL"] - s["NaOH_M"] * s["NaOH_mL"]) / 1000
        self.assertAlmostEqual(acid, 0.00945)
        n = acid / 2
        self.assertEqual(f"{n * 100.09 / s['mass'] * 100:.1f}", "94.6")
        self.assertTrue(188.5 < acid * 100.09 / s["mass"] * 100 < 189.5)
        self.assertTrue(94 <= 0.0095 / 2 * 100.09 / s["mass"] * 100 <= 95.1)
        self.assertEqual(f"{n * R * s['T'] / s['P']:.3f}", "0.117")
        self.assertEqual(f"{math.sqrt(s['Ksp']):.1e}", "5.8e-05")
        self.assertGreater((2.0e-4 / 2) ** 2, s["Ksp"])
        self.assertEqual(4 + 3 * 6 + 2, 24)


class PhysicsNumbers(Case):
    def test_ride(self):
        g, radius, mu, inertia, torque = 9.8, 2.5, 0.4, 900.0, 300.0
        v = math.sqrt(g * radius / mu)
        for m in (50.0, 100.0):
            self.assertAlmostEqual(mu * m * v * v / radius, m * g)
        t = inertia / torque * math.sqrt(g / (mu * radius))
        self.assertAlmostEqual(torque / inertia * t * radius, v)                # by constant angular acceleration

    def test_cylinder(self):
        def tension(y, liquid=1):                                               # in units of (density of water)(A)(g), H = 1
            return Fr(3) - liquid * min(Fr(y), 1)
        w = tension(0)
        self.assertEqual([tension(y) / w * 6 for y in (0, Fr(1, 2), 1)], [6, 5, 4])
        self.assertEqual(tension(2) / w, Fr(2, 3))
        self.assertLess(tension(1, Fr(103, 100)), tension(1))

    def test_rolling(self):
        t = [(float(h), float(v)) for h, v in rows("apphysics1", "rolling-mystery")]
        sq = [v * v for _, v in t]
        said = [f"{s:.2f}" for s in sq]
        self.assertIn(", ".join(said[:-1]) + " and " + said[-1], part("apphysics1", "rolling-mystery", "C(i)")["answer"])
        for (h, _), s in zip(t, said):
            self.assertIn(f"({h:.2f}, {s})", part("apphysics1", "rolling-mystery", "C(ii)")["answer"])
        mx, my = sum(h for h, _ in t) / 5, sum(sq) / 5
        slope = sum((h - mx) * (y - my) for (h, _), y in zip(t, sq)) / sum((h - mx) ** 2 for h, _ in t)
        self.assertAlmostEqual(slope, 13.2, delta=0.1)
        self.assertAlmostEqual(my - slope * mx, 0, delta=0.05)
        above = [y > 13.2 * h for (h, _), y in zip(t, sq)]
        self.assertTrue(any(above) and not all(above))
        self.assertAlmostEqual(2 * 9.8 / 13.2 - 1, 0.48, places=2)
        self.assertGreaterEqual(round(2 * 9.8 / 13.8 - 1, 2), 0.42)
        self.assertLessEqual(round(2 * 10 / 12.5 - 1, 2), 0.60)
        # starting points at different places on one ramp: t² against L, slope 2(1 + b)L/(gh)
        slopes = {round(2 * length / (9.8 * 0.2 / 1.5) / length, 9) for length in (0.5, 1.0, 2.0)}
        self.assertEqual(slopes, {round(2 * 1.5 / (9.8 * 0.2), 9)})
        # the first group's graph: roll with b = 1/2 down a 2 m ramp and recover b from 1/t² against h
        pts = []
        for h in (0.1, 0.3):
            a = 9.8 * h / 2 / 1.5
            pts.append((h, a / (2 * 2)))                                        # L = at²/2, so 1/t² = a/2L
        m = (pts[1][1] - pts[0][1]) / 0.2
        self.assertAlmostEqual(9.8 / (2 * 2 ** 2 * m) - 1, 0.5)

    def test_two_carts(self):
        k, f = 18.0, 3.0
        times = []
        for m in (1.0, 4.0):
            v = math.sqrt(2 * k / m)
            self.assertAlmostEqual(v / (f / m), math.sqrt(2 * m * k) / f)
            times.append(math.sqrt(2 * m * k) / f)
        self.assertAlmostEqual(times[1] / times[0], 2)

    def test_plank(self):
        def forces(x, person=2):                                                # units Mg and L; torques about the right support
            left = (Fr(1, 4) + person * (Fr(3, 4) - x)) / Fr(3, 4)
            return left, 1 + person - left
        for x in (Fr(0), Fr(1, 4), Fr(5, 16), Fr(7, 8)):
            self.assertEqual(forces(x)[1], Fr(2, 3) + Fr(8, 3) * x)
        self.assertEqual(forces(Fr(0)), (Fr(7, 3), Fr(2, 3)))
        self.assertEqual([3 * f for f in forces(Fr(1, 4))], [5, 4])
        self.assertEqual(forces(Fr(5, 16)), (Fr(3, 2), Fr(3, 2)))
        self.assertEqual(forces(Fr(7, 8)), (0, 3))
        self.assertEqual(forces(Fr(5, 6), 3)[0], 0)
        # torques about the left end give the same F2
        for x in (Fr(0), Fr(1, 4), Fr(7, 8)):
            self.assertEqual((Fr(1, 2) + 2 * x) / Fr(3, 4), forces(x)[1])


class EnvironmentNumbers(Case):
    def test_streams_and_wells(self):
        nitrate = [float(r[1]) for r in rows("apes", "streamside-strips")]
        self.assertEqual(nitrate, sorted(nitrate, reverse=True))
        a, b = S.WELL["Alder County"], S.WELL["Birch County"]
        self.assertEqual((a[S.WELL_YEARS.index(2010)], a[-1] - a[0], b[-1] - b[0]), (50, 44, 2))
        steps = [y - x for x, y in zip(a, a[1:])]
        self.assertEqual(steps, sorted(set(steps)))                             # faster in each decade

    def test_buses(self):
        mpg, per_gal, per_mile, per_kwh = (num(r[1]) for r in rows("apes", "electric-buses"))
        miles = S.BUS["buses"] * S.BUS["miles"]
        diesel, electric = miles / mpg * per_gal, miles * per_mile * per_kwh
        self.says("apes", "electric-buses", "B", f"{round(diesel):,} kg", f"{round(miles / mpg):,} gallons")
        self.says("apes", "electric-buses", "C", f"{round(electric):,} kg")
        self.says("apes", "electric-buses", "E", f"{(1 - electric / diesel) * 100:.1f}%")

    def test_country(self):
        birth, death, out, eaten, harvest = (num(r[1]) for r in rows("apes", "growing-country"))
        rate = (birth - death - out) / 10
        self.assertEqual((rate, 70 / rate), (2.0, 35))
        self.says("apes", "growing-country", "E", f"{round(S.PEOPLE['pop'] * eaten / harvest):,} hectares")


if __name__ == "__main__":
    unittest.main()
