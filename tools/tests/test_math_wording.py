"""Math families reworded or rebalanced in December 2026: their answers worked out again from
what the question shows, and the length of the right option at every tier.

* a word problem never says "-3 more hours", explains a fence with a pool, or splits rain into
  girls and boys; a count of miles says that it wants a whole number;
* in fn_interpret, ex_interpret, si_compare and cx_conj_product the right answer was the
  shortest option, or the longest, in up to every question of a tier.
"""
from __future__ import annotations

import collections
import random
import re
import unittest
import zlib
from fractions import Fraction as F

from tools.tests import helpers  # noqa: F401  (sets sys.path)
from content_gen import gaps_gen, math_act, math_extra, math_gen, registry, util


def draws(fn, tier, n=300, options=4):
    util.set_option_count(options)
    try:
        rng = random.Random(zlib.crc32(f"{fn.__name__}/{tier}/{options}".encode()))
        bodies = [registry.run_family(fn, rng, tier) for _ in range(n)]
        return [{**b, "prompt": helpers.plain_numbers(b["prompt"])} for b in bodies]
    finally:
        util.set_option_count(4)


def right(b):
    return next(c["text"] for c in b["choices"] if c["id"] == b["correct_choice"])


def wrong(b):
    return [c["text"] for c in b["choices"] if c["id"] != b["correct_choice"]]


def number(text):
    return F(text.replace("−", "-").replace("%", "").replace(",", ""))


def ints(text):
    return [int(n) for n in re.findall(r"\d+", text)]


class WordProblemTests(unittest.TestCase):
    def test_two_jobs(self):
        for b in draws(math_gen.sys_rate_word, "easy"):
            total, more = ints(b["prompt"])
            self.assertGreaterEqual(more, 2)
            self.assertEqual(number(right(b)), F(total + more, 2), b["prompt"])

    def test_the_budget_leaves_no_room_for_one_more(self):
        seen = set()
        for b in draws(math_gen.li_interpret, "hard"):
            rate, fee, budget = map(int, re.search(r"inequality (\d+)\w \+ (\d+) ≤ (\d+)", b["prompt"]).groups())
            n = number(right(b))
            self.assertTrue(rate * n + fee <= budget < rate * (n + 1) + fee, b["prompt"])
            seen.add("miles" in b["prompt"])
            self.assertEqual("miles" in b["prompt"], "greatest whole number of miles" in b["prompt"])
        self.assertEqual(seen, {True, False})

    def test_work_done_together_is_explained_with_its_own_job(self):
        units = collections.Counter()
        for b in draws(math_extra.wp_rate_time, "hard"):
            p, q = ints(b["prompt"])
            self.assertEqual(number(right(b)), 1 / (F(1, p) + F(1, q)), b["prompt"])
            unit, part, job = re.search(r"In one (\w+) they do .+ = (\d+/\d+) of the (\w+)\.", b["explanation"]).groups()
            self.assertEqual(F(part), F(1, p) + F(1, q))
            self.assertIn(f"{unit}s", b["prompt"])
            self.assertIn(job, b["prompt"])
            self.assertNotIn("pool" if job != "pool" else "fence", b["explanation"])
            units[unit, job] += 1
        self.assertEqual(set(units), {("hour", "pool"), ("hour", "fence"), ("minute", "job")})


class TwoColumnTests(unittest.TestCase):
    """da_two_series, from the printed table alone."""
    FITS = {"Daily ticket sales": {"Online", "At the door", "Matinee", "Evening", "Adult", "Student"},
            "Books borrowed by month": {"Adults", "Children", "Fiction", "Nonfiction"}, "Bike sales by store": {"New", "Used", "Online", "In store", "Adult", "Child"},
            "Points scored": {"At home", "Away", "First half", "Second half"},
            "Cans collected by club": {"Soup", "Vegetables", "Fruit", "Beans", "Week 1", "Week 2"}}

    def test_every_answer(self):
        for options in (4, 5):
            for tier in registry.DIFFICULTIES:
                for b in draws(math_gen.da_two_series, tier, 250, options):
                    t = b["stimulus"]["table"]
                    self.assertLessEqual(set(t["headers"][1:]), self.FITS[t["caption"]])
                    rows = {r[0]: (int(r[1]), int(r[2])) for r in t["rows"]}
                    one, two = (sum(v[k] for v in rows.values()) for k in (0, 1))
                    p = b["prompt"]
                    if tier == "easy":
                        self.assertEqual(number(right(b)), sum(rows[re.search(r"(\w+)\?$", p).group(1)]), p)
                    elif tier == "medium":
                        gaps = {k: v[0] - v[1] for k, v in rows.items()}
                        self.assertEqual([k for k, v in gaps.items() if v == max(gaps.values())], [right(b)], p)
                    elif "percent" in p:
                        self.assertEqual(number(right(b)), round(100 * one / (one + two)), p)
                        for w in wrong(b):
                            self.assertGreater(abs(number(w) - F(100 * one, one + two)), 1, p)
                    else:
                        self.assertEqual(number(right(b)), F(one - two, len(rows)), p)

    def test_the_table_fits_a_phone(self):
        for b in draws(math_gen.da_two_series, "hard", 200):          # the estimate of test_ap_data.py
            t = b["stimulus"]["table"]
            width = sum(max(8.2 * len(h), *(7.4 * len(str(c)) for c in cells)) + 18 for h, *cells in zip(t["headers"], *t["rows"]))
            self.assertLessEqual(width, 320, t["headers"])


class ConjugateTests(unittest.TestCase):
    def test_worked_out_with_complex_numbers(self):
        values = collections.Counter()
        for b in draws(math_act.cx_conj_product, "hard", 400):
            z_text, asked = re.search(r"If z = (.+?), what is the value of (.+?), where", b["prompt"].replace("−", "-")).groups()
            real, imaginary = re.fullmatch(r"(-?\d+) ([+-] ?\d*)i", z_text).groups()
            imaginary = imaginary.replace(" ", "")
            z = complex(int(real), int(imaginary + "1" if imaginary in "+-" else imaginary))
            parts = {"z·z̄ + |z|²": z * z.conjugate() + abs(z) ** 2, "z·z̄ + (z + z̄)": z * z.conjugate() + z + z.conjugate(),
                     "z·z̄ - (z + z̄)": z * z.conjugate() - z - z.conjugate()}
            self.assertAlmostEqual(float(number(right(b))), parts[asked].real, places=6, msg=b["prompt"])
            self.assertAlmostEqual(parts[asked].imag, 0)
            values[right(b)] += 1
        self.assertGreater(len(values), 80)                        # it used to be 0 every time


class MeaningTests(unittest.TestCase):
    """The keyed statement is the true one and no other option is."""

    def test_linear_models(self):
        start = {"p": "the amount of water in the tank when the valve opens", "C": "the cost before any posters are printed", "h": "the height of the plant when it was planted"}
        rate = {"p": "the number of gallons drained each minute", "C": "the cost per poster", "h": "the growth, in centimeters, each week"}
        of_rate = re.compile(r"each (minute|week)|every minute|per poster|each additional poster")
        for tier, keys in (("medium", start), ("hard", rate)):
            for b in draws(math_gen.fn_interpret, tier):
                self.assertEqual(right(b), keys[re.search(r"function (\w)\(", b["prompt"]).group(1)])
                if tier == "hard":
                    self.assertFalse([w for w in wrong(b) if of_rate.search(w)], wrong(b))
                else:
                    self.assertFalse([w for w in wrong(b) if re.search(r"opens$|before any|was planted|at first|at the start|starting", w)], wrong(b))

    def test_the_variable_of_a_budget(self):
        for b in draws(math_gen.li_interpret, "easy"):
            self.assertRegex(right(b), r"^the number of (guests|miles|attendees)$")
            self.assertFalse([w for w in wrong(b) if "number of" in w])

    def test_exponential_base(self):
        for b in draws(math_extra.ex_interpret, "hard"):
            base = F(re.search(r"number ([\d.]+) in this model", b["prompt"]).group(1))
            self.assertRegex(right(b), rf"^Each \w+, the quantity is {float(base):g} times what it was")
            for w in wrong(b):
                percent = re.search(r"(rises|falls|increases|decreases) by (\d+)%", w)
                if percent:                          # the true change must not be offered
                    self.assertNotEqual(F(int(percent[2]), 100), abs(base - 1), (b["prompt"], w))
                if re.search(r"doubles|halves|twice|half", w):
                    self.assertGreater(abs(float(base) ** float(base) - (2 if base > 1 else 0.5)), 0.2, (b["prompt"], w))

    def test_two_samples(self):
        keyed = collections.Counter()
        for b in draws(gaps_gen.si_compare, "easy"):
            n1, n2 = (int(n.replace(",", "")) for n in re.search(r"Sample A has ([\d,]+) \w+, and Sample B has ([\d,]+)\.", b["prompt"]).groups())
            big = "A" if n1 > n2 else "B"
            keyed[big] += 1
            self.assertEqual(right(b), f"Sample {big}'s, because it is larger")
            self.assertFalse([w for w in wrong(b) if w.startswith(f"Sample {big}")])
        self.assertGreater(min(keyed.values()), 100)               # the larger sample was always B
        overlaps = collections.Counter()
        for b in draws(gaps_gen.si_compare, "medium", 400):
            p1, p2, me = map(int, re.search(r"(\d+)% of Group 1 and (\d+)% of Group 2 .* error of (\d+) percentage", b["prompt"]).groups())
            self.assertNotEqual(p1, p2)
            overlap = max(p1, p2) - me <= min(p1, p2) + me
            self.assertTrue(abs(p1 - p2) <= me or not overlap, b["prompt"])      # two ranges that overlap a little may still show a difference
            overlaps[overlap] += 1
            clear = f"The percentage is likely higher in the group with {max(p1, p2)}%."
            self.assertEqual(right(b), "The data do not show a clear difference between the two groups." if overlap else clear)
            if overlap:
                self.assertFalse([w for w in wrong(b) if "clear difference" in w or w == clear])
        self.assertGreater(min(overlaps.values()), 100)

    def test_the_length_of_the_right_answer_says_nothing_at_any_tier(self):
        for fn, tiers in ((math_gen.li_interpret, ("easy",)), (math_gen.fn_interpret, ("medium", "hard")), (math_extra.ex_interpret, registry.DIFFICULTIES),
                          (gaps_gen.si_compare, registry.DIFFICULTIES), (math_act.cx_conj_product, registry.DIFFICULTIES)):
            for tier in tiers:
                bodies = draws(fn, tier, 500)
                for name, share in (("shortest", sum(len(right(b)) < min(map(len, wrong(b))) for b in bodies) / 500),
                                    ("longest", sum(len(right(b)) > max(map(len, wrong(b))) for b in bodies) / 500)):
                    self.assertLessEqual(share, 0.33, f"{fn.__name__}/{tier}: right answer {name} in {share:.0%}")

    def test_five_options_when_a_plan_asks_for_them(self):
        for fn in (math_gen.fn_interpret, math_extra.ex_interpret, gaps_gen.si_compare, math_act.cx_conj_product):
            for tier in ("medium", "hard"):
                for b in draws(fn, tier, 60, 5):
                    self.assertEqual(len({c["text"] for c in b["choices"]}), 5, f"{fn.__name__}/{tier}: {[c['text'] for c in b['choices']]}")


if __name__ == "__main__":
    unittest.main()
