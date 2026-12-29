"""AP Chemistry by topic: the numbers that the hand-written sets of topics_apchem_sets.py rest on,
worked out again from their own tables. The computed families are in test_chem_families.py.

Run from the repo root:  python3 -m unittest tools.tests.test_topics_apchem
"""
from __future__ import annotations

import math
import re
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from tools.tests.test_chem_families import balanced
from content_gen import topics_apchem_sets

SETS = {s["id"]: s for s in topics_apchem_sets.SETS["apchem"]}
R = 0.0821


def num(s):
    return float(re.sub(r"[^\d.\-]", "", str(s).replace("−", "-")))


def rows(name):
    s = SETS[name]["source"]
    return (s.get("table") or s)["rows"]


def right(name, n=0):
    return SETS[name]["questions"][n][3]


def why(name, n=0):
    return SETS[name]["questions"][n][5]


def prompt(name, n=0):
    return SETS[name]["questions"][n][2]


class SetNumbers(unittest.TestCase):
    def test_titration_trials(self):
        start, end = ([num(x) for x in r[1:]] for r in rows("three-trials"))
        used = [b - a for a, b in zip(start, end)]
        odd = max(range(3), key=lambda i: min(abs(used[i] - used[j]) for j in range(3) if j != i))
        self.assertTrue(right("three-trials").startswith(f"Trial {odd + 1},"))
        rest = [v for i, v in enumerate(used) if i != odd]
        self.assertLess(abs(rest[0] - rest[1]), 0.15)
        self.assertEqual(right("three-trials", 1), f"{sum(rest) / 2 * 0.100 / 20.0:.3f} M")

    def test_chloride(self):
        self.assertAlmostEqual(num(right("chloride-with-silver")), 15.0 * 0.0200 / 25.0, places=6)

    def test_dissolving_temperatures(self):
        """Enthalpies of solution (kJ/mol) as listed on the page named in the fact note; 105 g of solution, 4.18 J/(g·°C)."""
        data = {"NH₄NO₃": (80.04, 25.69), "NaOH": (40.00, -44.50), "NaCl": (58.44, 3.87), "KOH": (56.11, -57.61)}
        cool = []
        for salt, t in rows("five-grams-of-each"):
            M, h = data[salt]
            self.assertLess(abs(22.0 - 5.0 / M * h * 1000 / (105 * 4.18) - num(t)), 0.1, salt)
            cool += [salt] * (num(t) < 22.0)
        self.assertEqual(right("five-grams-of-each"), " and ".join(cool))
        self.assertTrue(right("five-grams-of-each", 2).startswith(min(rows("five-grams-of-each"), key=lambda r: num(r[1]))[0] + ";"))

    def test_two_blocks(self):
        data = [[num(x) for x in r] for r in rows("two-blocks")]
        _, a0, b0 = data[0]
        for t, a, b in data:
            self.assertAlmostEqual((a0 - a), 2 * (b - b0), msg=f"heat given and taken at {t} min")
        self.assertTrue(right("two-blocks", 2).startswith("B,"))

    def test_copper_into_water(self):
        t = (0.385 * 100 + 4.18 * 20) / (0.385 + 4.18)
        self.assertIn(f"near {t:.0f}°C", why("copper-into-water"))

    def test_free_energy_of_dissolving(self):
        g = {r[0]: num(r[1]) - num(r[2]) for r in rows("four-salts-dissolving")}
        self.assertEqual(right("four-salts-dissolving"), "Salts " + " and ".join(k for k in g if g[k] < 0))
        h, s = 26, 0.108
        for t in (298, 323):
            self.assertIn(f"−{abs(h - t * s):.1f} at {t} K", why("warming-a-solution-of-salt-1"))

    def test_kinetic_control(self):
        r = {x[0]: (num(x[1]), num(x[2])) for x in rows("favored-but-slow")}
        slow = max((k for k in r if r[k][0] < 0), key=lambda k: r[k][1])
        self.assertEqual(right("favored-but-slow"), f"Reaction {slow}")

    def test_thin_layer(self):
        d = {r[0]: num(r[1]) for r in rows("thin-layer-plate")}
        self.assertTrue(right("thin-layer-plate").startswith(min("ABC", key=d.get)))
        seen = [k for k in "ABC" if d[k] in (d["Unknown, 1st"], d["Unknown, 2nd"])]
        self.assertEqual(right("thin-layer-plate", 1), f"{seen[0]} and {seen[1]}, but no B")
        self.assertTrue(right("thin-layer-plate", 2).startswith(f"{d['B'] / 8.0 * 12.0:.1f} cm"))

    def test_gas_volumes(self):
        self.assertAlmostEqual(R * 300 / 1.00, 24.6, places=1)
        self.assertIn("24.6 atm", prompt("pressure-below-ideal"))
        self.assertAlmostEqual(18 / 18.0 * R * 373 / 1.0, 31, delta=0.5)
        v = [num(r[1]) for r in rows("three-molar-volumes")]
        self.assertGreater(v[2] / v[1], 800)
        self.assertLess(v[2] / v[0], 1200)

    def test_equations_balance(self):
        steps = [r[1] for r in rows("iodide-and-peroxide")]
        for eq in [*steps, "N₂ + 3H₂ → 2NH₃", "NO + O₃ → NO₂ + O₂", "2H₂O₂ → 2H₂O + O₂"]:
            self.assertTrue(balanced(eq), eq)

    def test_curves_of_the_real_gases(self):
        q = SETS["two-real-gases"]["source"]
        lines = {ln["label"]: dict(map(tuple, ln["points"])) for ln in (q.get("figure") or q)["lines"]}
        self.assertEqual(lines["Gas 1"][300], min(lines["Gas 1"].values()))
        self.assertEqual(lines["Gas 1"][300], 0.70)
        self.assertGreaterEqual(min(lines["Gas 2"].values()), 1)
        self.assertGreater(min(lines[g][800] for g in ("Gas 1", "Gas 2")), 1)
        self.assertTrue(math.isclose(lines["Gas 1"][600], 1))


if __name__ == "__main__":
    unittest.main()
