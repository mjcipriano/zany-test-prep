"""What the AP course descriptions exclude stays out of the questions, the cards and the hard-tier screens.

Each pattern is an exclusion read in the College Board's own PDF; docs/fact-checks/v320-verify-ap.md gives the pages.
The points on a circle that took the place of the triangle laws in AP Precalculus are worked out again here."""
from __future__ import annotations

import json
import math
import re
import unittest
from fractions import Fraction as F
from pathlib import Path

import yaml

from tools.tests import helpers
from content_gen import hard_lessons, precalc_topics, stats_gen
from generate_content import load_families, load_teaching

ROOT = Path(__file__).resolve().parents[2]
OUT = {
    "apprecalc": r"law of (co)?sines|in triangle ABC|half-angle|partial fraction|Descartes|rational root theorem",
    "apchem": r"oxidizing agent|reducing agent|state function|molality|colligative|phase diagram|quantum number|Lewis acid|Arrhenius",
    "apstats": r"s_y|standard deviation of x is|geometric distribution|goodness of fit",
    "apmicro": r"indifference curve|calculate the Gini",
    "apcalcab": r"∞ − ∞|epsilon",
    "apcalcbc": r"∞ − ∞|epsilon|root test",
}


def skills(exam):
    tree = yaml.safe_load((ROOT / "content" / "exams" / exam / "skills.yaml").read_text(encoding="utf-8"))
    text = json.dumps(tree)
    return [s for s in load_families() if f'"id": "{s}"' in text]


class ScopeTests(unittest.TestCase):
    def test_excluded_topics_are_absent(self):
        families, teaching = load_families(), load_teaching()
        for exam, pattern in OUT.items():
            names = skills(exam)
            self.assertGreater(len(names), 10, exam)
            screens = hard_lessons.load(exam)
            for skill in names:
                texts = [json.dumps([teaching.get(skill), screens.get(skill)], ensure_ascii=False, default=str)]
                for tier, fns in families[skill].items():
                    for fn in fns:
                        texts += [json.dumps([b["prompt"], b.get("choices"), b["explanation"]], ensure_ascii=False)
                                  for b in helpers.sample_family(fn, tier, 12, seed=7)]
                for t in texts:
                    with self.subTest(exam=exam, skill=skill):
                        self.assertIsNone(re.search(pattern, t, re.I), t[:200])

    def test_no_expected_count_is_exactly_five(self):
        """The course description says "greater than 5" in one place and "at least 5" in another."""
        for rows, cols, cells in stats_gen._CS_SMALL:
            self.assertEqual((tuple(map(sum, cells)), tuple(map(sum, zip(*cells)))), (rows, cols))
            self.assertNotIn(5, [r * c / sum(rows) for r in rows for c in cols])


def value(text):
    """−4√3, 5/13 or −3 as a number."""
    sign, text = (-1, text[1:]) if text.startswith("−") else (1, text)
    whole, _, root = text.partition("√")
    if not root:
        return sign * float(F(text))
    return sign * float(whole or 1) * math.sqrt(int(root))


class CirclePointTests(unittest.TestCase):
    def test_keys(self):
        for tier in ("easy", "medium", "hard"):
            seen = set()
            for b in helpers.sample_family(precalc_topics.uc_circle_point, tier, 150, seed=11):
                seen.add(b["prompt"])
                key = next(c["text"] for c in b["choices"] if c["id"] == b["correct_choice"])
                if tier == "hard":
                    a, r = re.search(r"angle of (\S+) radians.* radius (\d+) ", b["prompt"]).groups()
                    top, _, low = a.partition("/")
                    turn = float(top.replace("π", "") or 1) * math.pi / float(low)
                    truth = (int(r) * math.cos(turn), int(r) * math.sin(turn))
                    hits = [c["text"] for c in b["choices"]
                            if all(abs(value(v) - t) < 1e-9 for v, t in zip(c["text"].strip("()").split(", "), truth))]
                else:
                    r, x, y, fn = re.search(r"radius (\d+) .*\((\S+), (\S+)\)\. What is (sin|cos|tan)", b["prompt"]).groups()
                    x, y = value(x), value(y)
                    self.assertAlmostEqual(math.hypot(x, y), int(r))
                    truth = getattr(math, fn)(math.atan2(y, x))
                    hits = [c["text"] for c in b["choices"] if abs(value(c["text"]) - truth) < 1e-9]
                self.assertEqual(hits, [key], b["prompt"])
            self.assertGreater(len(seen), 18, tier)


if __name__ == "__main__":
    unittest.main()
