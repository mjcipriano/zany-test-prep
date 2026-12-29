"""Word problems with numbers that could be real.

Two kinds of fault were found in December 2026: totals that no whole numbers can reach (25 items
at $4 or $21 for $706) and numbers that do not fit their setting (160 miles jogged and cycled in
14 hours, a truck that burns 60 gallons a mile, a son of 40 with a father of 160).

RULES holds one check for each phrase. The sweep draws every multiple-choice family of the four
older math modules at every tier and runs all the rules on every question, so a new family that
uses one of these phrases is checked as well. A rule that matches nothing fails the test.
"""
from __future__ import annotations

import collections
import random
import re
import unittest
import zlib
from fractions import Fraction as F

from tools.tests import helpers  # noqa: F401  (sets sys.path)
from content_gen import gaps_gen, math_act, math_extra, math_gen, registry

N = r"(\d+(?:\.\d+)?)"
DRAWS = 80


def rule(pattern, check):
    return re.compile(pattern.replace("#", N)), check


def between(low, high):
    return lambda v: low <= v <= high


# a phrase ("#" is a number) and what its numbers have to satisfy
RULES = [
    # ---- speeds, in miles per hour unless the phrase says otherwise
    rule(r"walk\w* at # miles per hour", between(2, 4)),
    rule(r"jogg\w* at # miles per hour", between(4, 8)),
    rule(r"cycl\w*[^.]*? at # miles per hour", between(8, 20)),
    rule(r"flat ground at # miles per hour, and for the rest she climbed at # miles per hour", lambda flat, up: 10 <= flat <= 22 and 3 <= up < flat),
    rule(r"cyclist covers # kilometers in # hours", lambda far, t: 10 <= far / t <= 35),
    rule(r"cyclist rides # miles every # minutes", lambda far, t: 8 <= 60 * far / t <= 20),
    rule(r"(?:car travels|[Tt]rip takes # hours|same trip take) at an average speed of # miles per hour", lambda *v: 20 <= v[-1] <= 80),
    rule(r"(?:train|bus) travels (?:# miles )?at a constant speed of # miles per hour", lambda *v: 25 <= v[-1] <= 80),
    rule(r"it (?:has gone|is) # miles(?: from the city)?, and after # hours it (?:has gone|is) # miles", lambda one, t, two: t <= 12 and two / t <= 90 and two - one >= 50),
    rule(r"walks toward it at # meters per minute", between(30, 100)),
    # ---- people, plants, buildings
    rule(r" is # times as old as \w+\. The difference between their ages is # years", lambda k, gap: gap * k / (k - 1) <= 95),
    rule(r"person # feet tall", between(3, 7)),
    rule(r"# feet tall stands # feet from the base of a streetlight and casts a shadow # f", lambda h, far, s: 9 <= h * (far + s) / s <= 40),
    rule(r"After [^.]*? it is # centimeters tall, and after # weeks it is # centimeters tall", lambda one, t, two: two <= 200),
    rule(r"h\(t\) = # \+ #t gives the height, in centimeters, of a plant", lambda start, grows: start <= 100 and grows <= 15),
    rule(r"ladder leans against a wall with its base # feet", between(1, 25)),
    rule(r"A #-foot ladder leans against a wall with its base # feet", lambda long, base: base / long <= 0.65),
    rule(r"[Rr]amp rises # feet over a horizontal distance of # feet", lambda up, over: up / over <= 0.5),
    rule(r"ramp # feet long reaches a platform # feet", lambda long, up: up / long <= 0.5),
    rule(r"room temperature within # degrees of # degrees", lambda t, c: t <= 5 and 55 <= c <= 80),
    rule(r"loaves are acceptable if their weight is within # grams of # grams", lambda t, c: c >= 300 and t <= c / 10),
    # ---- money
    rule(r"# ?% (?:sales )?tax", between(1, 11)),
    rule(r"leaves an? #% tip", between(10, 25)),
    rule(r"[Aa]n? (?:plumber|electrician|tutor|painter|technician)[^.]*? plus \$# per hour", between(15, 150)),
    rule(r"charges a flat fee of \$# plus \$# per poster", lambda fee, each: each <= 20 and fee <= 50),
    rule(r"[Cc]aterer charges \$# per guest", between(8, 60)),
    rule(r"[Cc]ar rental costs \$# plus \$# per day", lambda fee, day: 20 <= day <= 100),
    rule(r"[Cc]ar rental costs \$# per day plus \$# per mile", lambda day, mile: 20 <= day <= 120 and mile < 1),
    rule(r"ride-share costs \$# plus \$# per mile", lambda fee, mile: fee <= 20 and mile <= 6),
    rule(r"laptop's price (?:rose|dropped) from \$#", between(300, 3000)),
    rule(r"-ounce package of cereal costs \$#", between(1, 20)),
    rule(r"-pound package of rice costs \$#", between(1, 80)),
    rule(r"-liter package of (?:juice|detergent) costs \$#", between(1, 50)),
    # ---- rates
    rule(r"fuel F, in gallons, left in a truck's tank after it has driven m miles is F = # − #m", lambda tank, each: each < 0.5),
    rule(r"spring holding a mass of x grams is L = #x \+ #", lambda each, start: each < 0.5),
    rule(r"crate holding n identical jars is W = #n", between(1, 10)),
    rule(r"population has #", between(500, 100000)),
    rule(r"country produces # × 10\^# kilograms of grain in a year and has a population of # × 10\^#", lambda m, e, n, k: e <= 11 and 50 <= m * 10 ** e / (n * 10 ** k) <= 1500),
    rule(r"data center holds # × 10\^# bytes, split evenly among # × 10\^# drives", lambda m, e, n, k: 1e12 <= m * 10 ** e / (n * 10 ** k) <= 3e13),
    rule(r"star is # × 10\^# kilometers", lambda m, e: m * 10 ** e > 4e13),
    rule(r"spent [^$]* of a paycheck on rent and then \$# on groceries, which left \$#", lambda food, left: 50 <= food <= 300 and left >= 100),
    rule(r"The runner covers # miles in week # and # miles in week #", lambda one, p, two, q: 10 <= one < two <= 40 and two - one <= 3 * (q - p)),
    rule(r"does the runner cover # miles\?", between(10, 65)),
    rule(r"Row # has # seats, and row # has # seats", lambda p, one, q, two: 12 <= one < two <= 60 and two - one <= 4 * (q - p)),
]
# things that grow, and how fast their count may be multiplied
GROWTH = [(r"(?:fruit flies|rabbits)", r"every (?:\d+ )?(?:minute|hour|day)s?\b"), (r"(?:bacteria|cells|views)", r"every (?:\d+ )?(?:minute|month|year)s?\b"),
          (r"(?:users|subscribers)", r"every (?:\d+ )?(?:minute|hour)s?\b"), (r"(?:dollars in an account)", r"is multiplied by"), (r"ages of \d+ volunteers", r"")]


RAISED = str.maketrans("⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "-0123456789")


def families():
    table = registry.merge(math_gen.FAMILIES, math_extra.FAMILIES, math_act.FAMILIES, gaps_gen.FAMILIES)
    seen = set()
    for tiers in table.values():
        for tier, fns in tiers.items():
            for fn in fns:
                if (fn, tier) not in seen and not getattr(fn, "sat_only", False):
                    seen.add((fn, tier))
                    yield fn, tier


def draws(fn, tier, n):
    rng = random.Random(zlib.crc32(f"numbers/{fn.__name__}/{tier}".encode()))
    bodies = [registry.run_family(fn, rng, tier) for _ in range(n)]
    return [{**b, "prompt": helpers.plain_numbers(b["prompt"])} for b in bodies]


class SweepTests(unittest.TestCase):
    def test_every_family_uses_numbers_that_fit_the_setting(self):
        hits, wrong = collections.Counter(), {}
        for fn, tier in families():
            for body in draws(fn, tier, DRAWS):
                prompt = body["prompt"]
                prompt = re.sub("(?<=10)[⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+", lambda m: "^" + m.group(0).translate(RAISED), prompt)
                for i, (pattern, check) in enumerate(RULES):
                    for found in pattern.finditer(prompt):
                        hits[i] += 1
                        if not check(*(float(v) for v in found.groups() if v is not None)):
                            wrong.setdefault((fn.__name__, tier, i), prompt)
                for thing, pace in GROWTH:
                    if re.search(thing, prompt) and re.search(pace, prompt) and "bacteria at the start" not in prompt:
                        wrong.setdefault((fn.__name__, tier, thing), prompt)
        self.assertEqual(wrong, {})
        self.assertEqual([RULES[i][0].pattern for i in range(len(RULES)) if not hits[i]], [], "these rules matched no question")

    def test_the_rules_catch_the_faults_that_were_found(self):
        for prompt in ("Ana jogged at 9 miles per hour and then cycled at 20 miles per hour, covering 160 miles in 14 hours.",
                       "Omar is 4 times as old as Lena. The difference between their ages is 120 years. How old is Lena?",
                       "A person 9 feet tall stands 6 feet from the base of a streetlight and casts a shadow 1 foot long.",
                       "After a 25% sales tax was added, Ana paid $125 for a jacket.",
                       "A ride-share costs $196 plus $39 per mile."):
            caught = [1 for pattern, check in RULES for found in pattern.finditer(prompt) if not check(*(float(v) for v in found.groups() if v is not None))]
            self.assertTrue(caught, prompt)


class ReachableTotalTests(unittest.TestCase):
    """A total that is given can be reached with whole, positive counts."""

    def solve(self, n, a, b, total):
        """x of the first and y of the second with x + y = n and ax + by = total."""
        y = F(total - a * n, b - a)
        return n - y, y

    def test_the_books_sold(self):
        for b in draws(math_gen.sys_which_system, "easy", 300):
            n, p1, p2, total = map(int, re.search(r"sold (\d+) books.* \$(\d+) each .* \$(\d+) each, for a total of \$(\d+)", b["prompt"]).groups())
            for count in self.solve(n, p1, p2, total):
                self.assertTrue(count.denominator == 1 and count > 0, b["prompt"])
            right = next(c["text"] for c in b["choices"] if c["id"] == b["correct_choice"])
            self.assertEqual(helpers.plain_numbers(right), f"p + h = {n}; {p1}p + {p2}h = {total}")

    def test_the_ride(self):
        for tier in ("medium", "hard"):
            for b in draws(math_gen.sys_which_system, tier, 300):
                h, r1, r2, far = map(int, re.search(r"total of (\d+) hours.* at (\d+) miles per hour.* at (\d+) miles per hour, covering (\d+) miles", b["prompt"]).groups())
                for hours in self.solve(h, r1, r2, far):
                    self.assertTrue(hours.denominator == 1 and hours > 0, b["prompt"])
                right = next(c["text"] for c in b["choices"] if c["id"] == b["correct_choice"])
                self.assertEqual(right, f"f + c = {h}; {r1}f + {r2}c = {far}")

    def test_the_other_mixtures(self):
        cases = ((math_gen.sys_rate_word, "medium", r"for \$(\d+) and meals for \$(\d+)\. .* sold (\d+) items for a total of \$(\d+)", (2, 0, 1, 3), lambda x, y, a, b: b * y),
                 (math_gen.sys_rate_word, "hard", r"at (\d+) miles per hour and then cycled at (\d+) miles per hour, covering (\d+) miles in (\d+) hours", (3, 0, 1, 2), lambda x, y, a, b: b * y),
                 (math_gen.sys_word, "medium", r"sold (\d+) tickets .* cost \$(\d+) and child tickets cost \$(\d+), and the total collected was \$(\d+)", (0, 1, 2, 3), lambda x, y, a, b: x),
                 (math_gen.sys_word, "hard", r"packs (\d+) boxes .* weigh (\d+) kg each and large boxes weigh (\d+) kg each, and the whole shipment weighs (\d+) kg", (0, 1, 2, 3), lambda x, y, a, b: y))
        for fn, tier, pattern, order, asked in cases:
            for body in draws(fn, tier, 300):
                nums = [int(v) for v in re.search(pattern, body["prompt"]).groups()]
                n, a, b, total = (nums[i] for i in order)
                x, y = self.solve(n, a, b, total)
                self.assertTrue(x.denominator == y.denominator == 1 and min(x, y) > 0, body["prompt"])
                right = next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])
                self.assertEqual(F(right.replace(",", "")), asked(x, y, a, b), body["prompt"])

    def test_two_quotes_meet_where_the_answer_says(self):
        fees = collections.Counter()
        for b in draws(math_extra.wp_fee_rate, "hard", 4000):        # many draws: one start in a few hundred has no second plan
            f1, r1, f2, r2 = map(int, re.findall(r"\$(\d+)", b["prompt"]))
            n = int(next(c["text"] for c in b["choices"] if c["id"] == b["correct_choice"]))
            self.assertEqual(f1 + r1 * n, f2 + r2 * n, b["prompt"])
            self.assertTrue(r1 != r2 and f2 >= 5, b["prompt"])
            fees[f1, r1] += 1
        self.assertGreater(len(fees), 1000)

    def test_the_limits_leave_room(self):
        for b in draws(math_gen.li_model, "easy", 300):
            money, fee, each = map(int, re.findall(r"\$(\d+)", b["prompt"]))
            self.assertGreaterEqual((money - fee) // each, 3, b["prompt"])
        for b in draws(math_gen.li_model, "medium", 300):
            most, box, each = map(int, re.search(r"at most (\d+) kilograms.* holds an? (\d+)-kilogram .* weighs (\d+) kilograms", b["prompt"]).groups())
            self.assertGreaterEqual((most - box) // each, 3, b["prompt"])
        for b in draws(math_gen.li_model, "hard", 300):
            one, two, minutes, items = map(int, re.search(r"takes (\d+) minutes .* takes (\d+) minutes, .* at most (\d+) minutes.* at least (\d+) items", b["prompt"]).groups())
            self.assertTrue(any(one * m + two * s <= minutes for m in range(1, items) for s in [items - m]), b["prompt"])


class PlotTests(unittest.TestCase):
    def test_named_variables_stay_positive_and_move_the_right_way(self):
        down = re.compile(r"age of car|delivery|drain opened")
        for fn, tiers in ((math_extra.sp_interpret, ("hard",)), (math_extra.sp_association, ("easy", "hard"))):
            for tier in tiers:
                for b in draws(fn, tier, 200):
                    points = b["stimulus"]["figure"]["points"]
                    label = re.search(r"versus (.+?)(?: \(x\)| for x-values|, with)", b["prompt"]).group(1)
                    slope = re.search(r"y = (−?)(?:\d+)?x", b["prompt"]).group(1)
                    self.assertEqual(bool(slope), bool(down.search(label)), b["prompt"])
                    self.assertGreater(min(y for _, y in points), 0, b["prompt"])


if __name__ == "__main__":
    unittest.main()
