"""Typed-answer (student-produced) math questions: typed_gen.py, their share of every lesson
and bank, and the settings of the practice tests.

The keys of the new families are worked out here a second time from what the question shows
(its words, table or graph), with none of the generator's variables. The converted families
are compared with the multiple-choice question of the same draw, and the ones that involve
money are worked out again from the prompt.

Run from the repo root:  python3 -m unittest tools.tests.test_typed
"""
from __future__ import annotations

import collections
import functools
import random
import re
import unittest
from fractions import Fraction as F

import yaml

from tools.tests import helpers
import generate_content as gc
from content_gen import registry, typed_gen as t, util
from content_gen.exam_plans import PLANS

TIERS = helpers.DIFFICULTIES
SUITE = ("sat", "psat", "psat89")


def rows():
    for skill, tiers in t.FAMILIES.items():
        for d, fns in tiers.items():
            for fn in fns:
                yield skill, d, fn


def draws(fn, d, n=40):
    rng = random.Random(f"{fn.__name__}/{d}")
    return [registry.run_family(fn, rng, d) for _ in range(n)]


def key(body):
    return F(body["answer"]["accepted"][0])


def keys(body):
    return {F(a) for a in body["answer"]["accepted"]}


def plain(text):
    return text.replace("−", "-").replace(",", "").replace("²", "^2").replace("³", "^3").replace("⁴", "^4")


def numbers(text):
    return [F(n) for n in re.findall(r"(?<![\w.)])-?\d+(?:\.\d+)?", plain(text))]


def calc(expression, **names):
    """The value of a printed expression: 3x^2 − 5x + 2 at x = 4."""
    s = plain(expression).replace("·", "*").replace("^", "**").replace("√", "sqrt")
    s = re.sub(r"(?<=[\d)a-z])\s*(?=\()", "*", s).replace("sqrt*(", "sqrt(")
    s = re.sub(r"(\d)(?=[a-z])", r"\1*", s)
    s = re.sub(r"\b([bk])x\b", r"\1*x", s)
    s = re.sub(r"(?<![\w.])(\d+)(?![\w.])", r"F(\1)", s)
    return eval(s, {"__builtins__": {}}, {"F": F, "sqrt": _root, **{k: F(v) for k, v in names.items()}})  # noqa: S307


def _root(v):
    v = F(v)
    top, bottom = round(v.numerator ** 0.5) if v >= 0 else -1, round(v.denominator ** 0.5)
    if v < 0 or F(top, bottom) ** 2 != v:
        raise ValueError(f"√{v} is not exact")
    return F(top, bottom)


def sides(prompt):
    """The two sides of the equation in a prompt."""
    line = next(part for part in prompt.split("\n") if "=" in part)
    line = re.sub(r"^.*?(?:equation|if) (?=[(x√\d])|\?$", "", line)
    return line.split(" = ")


def table(body):
    return {r[0]: r[1:] for r in body["stimulus"]["table"]["rows"]}


def one(pattern, text):
    hit = re.search(pattern, plain(text))
    assert hit, f"{pattern!r} not in {text!r}"
    return [F(g) if g and re.fullmatch(r"-?[\d.]+", g) else g for g in hit.groups()]


# --------------------------------------------------------------------------- #
# the key of each new family, worked out from the question
# --------------------------------------------------------------------------- #
def one_integer(q):
    p = plain(q["prompt"])
    if "both" in p:
        lo, hi = one(r"x > (-?\d+) and x < (-?\d+)", p)
        return {F(v) for v in range(-60, 60) if lo < v < hi}
    lo, middle, hi = re.search(r"satisfies (-?\d+) < (.+?) < (-?\d+)\?", p).groups()
    return {F(v) for v in range(-60, 60) if F(lo) < calc(middle, x=v) < F(hi)}


def one_root(q):
    left, right = sides(q["prompt"])
    trial = {F(n, d) for d in range(1, 6) for n in range(-70, 71)}
    return {v for v in trial if calc(left, x=v) == calc(right.rstrip("?"), x=v)}


def power_rule(q):
    p = plain(q["prompt"])
    if "root of" in p or "√" in p:
        index = {"cube": 3, "fourth": 4, "fifth": 5}.get((re.search(r"the (\w+) root of", p) or [0, ""])[1], 2)
        inside = one(r"(?:root of x\^|√\(x\^)(\d+)", p)[0]
        extra = one(r"product of x\^(\d+)", p)[0] if "product" in p else 0
        return extra + inside / index
    if "/x" in p:
        a, b, c = one(r"\(x\^(\d+)\)\^(\d+)/x\^(\d+)", p)
        return a * b - c
    a, b = one(r"\^(\d+) · \w+\^(\d+) =", p)
    return a + b


def _coefficients(expression):
    """a, b, c of ax² + bx + c, from three of its values."""
    v0, v1, v2 = (calc(expression, x=v) for v in (0, 1, -1))
    return {"a": (v1 + v2) / 2 - v0, "b": (v1 - v2) / 2, "c": v0}


def poly_combine(q):
    p = q["prompt"]
    if "true for all values" in p:
        left, right = p.split("\n")[0].split(" = ")
        return next(F(k) for k in range(-30, 31) if all(calc(left, x=v, k=k) == calc(right, x=v) for v in range(-3, 4)))
    if "factor of" in p:
        root = -F(re.search(r"expression x ([+-]) (\d+) is a factor", plain(p)).expand(r"\1\2"))
        whole = re.search(r"factor of (.+?), where", p).group(1)
        return next(F(b) for b in range(-60, 61) if calc(whole, x=root, b=b) == 0)
    if "(x + p)" in p:
        whole, factor = re.search(r"expression (.+?) is equivalent to (.+?)\(x \+ p\)", p).groups()
        return next(F(v) for v in range(-60, 61) if all(calc(whole, x=n) == calc(factor, x=n) * (n + v) for n in range(-3, 4)))
    whole = re.search(r"expression (.+) is equivalent", p).group(1)
    return _coefficients(whole)[re.search(r"value of ([abc])\?", p).group(1)]


def one_meeting(q):
    m, curve = re.search(r"y = (\S*)x \+ k.*parabola y = (.+?) at exactly", plain(q["prompt"])).groups()
    c = _coefficients(curve.replace("^2", "²"))
    m = F({"": 1, "-": -1}.get(m, m))
    # the line touches where the slopes agree: 2ax + b = m
    x = (m - c["b"]) / (2 * c["a"])
    return c["a"] * x * x + c["b"] * x + c["c"] - m * x


def square_isolated(q):
    left, right = q["prompt"].split("\n")[0].split(" = ")
    return next(F(v) for v in range(1, 400) if calc(left, x=v) == F(right))


def extraneous(q):
    left, right = q["prompt"].split("\n")[0].split(" = ")
    found = set()
    for v in range(-60, 61):
        try:
            if calc(left, x=v) == calc(right, x=v):
                found.add(F(v))
        except ValueError:
            pass
    assert len(found) == 1, q["prompt"]
    return found.pop()


def growth_rate(q):
    base = one(r"\(([\d.]+)\)\^t", q["prompt"])[0]
    return abs(base - 1) * 100


def growth_constant(q):
    x1, y1, x2, y2 = one(r"f\((\d)\) = (\d+) and f\((\d)\) = (\d+)", q["prompt"])
    b = next(F(v) for v in range(2, 11) if F(v) ** int(x2 - x1) == y2 / y1)
    return b if "value of b" in q["prompt"] else y1 / b ** int(x1)


def growth_periods(q):
    p = q["prompt"]
    period, first, total = numbers(p)
    n = first
    for _ in range(int(total / period)):
        n *= 2 if "doubles" in p else 3
    return n


def growth_exponent(q):
    p = plain(q["prompt"])
    if "every n" in p:
        return one(r"\^\(t/(\d+)\)", p)[0]
    return 12 / one(r"\^\((\d+)t\)", p)[0]


def _cell(body, row):
    return F(table(body)[row][0].replace(",", ""))


def table_compare(q):
    more, less = re.search(r" (?:on|in) (\S+|Week \d) than (?:on|in) (\S+|Week \d)\?", q["prompt"]).groups()
    return _cell(q, more) - _cell(q, less)


def bar_compare(q):
    bars = q["stimulus"]["figure"]["bars"]
    shown = dict(zip(bars["categories"], bars["series"][0]["values"]))
    more, less = re.search(r" (?:on|in) (\S+|Week \d) than (?:on|in) (\S+|Week \d)\?", q["prompt"]).groups()
    find = lambda name: next(v for c, v in shown.items() if name.startswith(c) and (c[:4] != "Week" or c == name))  # noqa: E731
    assert all(v % q["stimulus"]["figure"]["y_ticks"][1] == 0 for v in shown.values()), "a bar ends between grid lines"
    return F(find(more) - find(less))


def table_percent(q):
    p = q["prompt"]
    if "By what percent" in p:
        first, last = re.search(r"from (.+) to (.+)\?", p).groups()
        return abs(_cell(q, last) - _cell(q, first)) / _cell(q, first) * 100
    part, pct, i, j = re.search(r"value for (.+?) is (\d+)% of the sum of the values for (.+?) and (.+?)\.", p).groups()
    assert table(q)[j] == ["?"]
    return _cell(q, part) * 100 / F(pct) - _cell(q, i)


def table_mean(q):
    p = plain(q["prompt"])
    known = [F(r[0].replace(",", "")) for r in table(q).values() if r[0] != "?"]
    if "one value missing" in p:
        return one(r"mean of the five values is (\d+)", p)[0] * 5 - sum(known)
    n, goal = one(r"mean of all (\d) values is (\d+)", p)
    return (n * goal - sum(known)) / (n - 5)


def mean_table(q):
    p = plain(q["prompt"])
    if q.get("stimulus"):
        pairs = [(F(a), F(b[0])) for a, b in table(q).items()]
        assert sum(n for _, n in pairs) == one(r"(?:each of|in each of|of) (\d+)", p)[0]
        return sum(v * n for v, n in pairs) / sum(n for _, n in pairs)
    if "What is the mean of these values" in p:
        vals = [F(v) for v in re.search(r"were (.+)\. What", q["prompt"]).group(1).replace("and ", "").split(", ")]
        said = re.search(r"\b(\d)\b", p)
        assert int(said.group(1)) == len(vals)
        return sum(vals) / len(vals)
    if "are included" in p:
        n1, m1, n2, n, both = one(r"of the (\d+) .*? is (\d+)\. When the scores of (\d+) .*? all (\d+) scores is (\d+)", p)
        assert n == n1 + n2
        return (n * both - n1 * m1) / n2
    n1, m1, n2, m2 = one(r"of the (\d+) .*? is (\d+)\. .*? of the (\d+) .*? is (\d+)\.", p)
    return (n1 * m1 + n2 * m2) / (n1 + n2)


def two_way(q):
    p, heads, cells = q["prompt"], q["stimulus"]["table"]["headers"], [r[1:] for r in q["stimulus"]["table"]["rows"]]
    if "One value in the table is missing" in p:
        (r, c), = [(r, c) for r in range(3) for c in range(3) if cells[r][c] == "?"]
        across = F(cells[r][2]) - F(cells[r][1 - c])
        down = F(cells[2][c]) - F(cells[1 - r][c])
        assert across == down
        return across
    col = heads.index(re.search(r"“(.+?)” column", p).group(1)) - 1
    if "missing four values" in p:
        share = F(re.search(r"(\d+/\d+)", p).group(1))
        have = next(n for n in range(1, 400) if F(n, n + int(cells[1][col])) == share)
        other = F(cells[0][2]) - have                        # the first row still adds up
        assert other + F(cells[1][1 - col]) + have + F(cells[1][col]) == F(cells[2][2])
        return F(have)
    asked = p.split("what is the probability that")[1]
    names = {0: ("walks", "soup", "took a book", "finished the race", "a cat"), 1: ("rides", "salad", "took no book", "did not finish", "a dog")}
    row = next(i for i, words in names.items() if any(w in asked for w in words))
    return F(int(cells[row][col]), int(cells[0][col]) + int(cells[1][col]))


def sample(q):
    p, n = plain(q["prompt"]), numbers(q["prompt"])
    if "was asked a question" in p:
        size, est, pop = n
        return size * est / pop
    if "how many more" in p:
        size, yes, no, pop = n
        assert yes + no == size
        return (yes - no) * pop / size
    size, yes, pop = n
    return yes * pop / size


def sample_percent(q):
    pct, pop = one(r" (\d+)% .*There are (\d+)", q["prompt"])
    whose, others = re.search(r"% (.+?) and the others (.+?)\.", q["prompt"]).groups()
    asked = re.search(r"who (.+)\?$", q["prompt"]).group(1)
    assert asked in (whose, others)
    return pop * (pct if asked == whose else 100 - pct) / 100


def sample_total(q):
    n = numbers(q["prompt"])
    if "In a random sample of " + str(n[0]) in q["prompt"]:
        size, yes, est = n
    else:
        yes, no, est = n
        size = yes + no
    return est * size / yes


def fit_context(q):
    p = plain(q["prompt"])
    slope, start = one(r"is y = ([\d.]+)x \+ (\d+)", p)
    if "when x = " in p:
        return slope * one(r"when x = (\d+)", p)[0] + start
    if "x increases by" in p:
        return slope * one(r"x increases by (\d+)", p)[0]
    if "for what value of x" in p.lower():
        return (one(r"predict y = ([\d.]+)\?", p)[0] - start) / slope
    x, y = one(r"point is \((\d+) ([\d.]+)\)", p)
    off = y - (slope * x + start)
    assert ("above" in p) == (off > 0)
    return abs(off)


SOLVE = {"ty_" + name: fn for name, fn in {
    "one_integer": one_integer, "one_root": one_root, "power_rule": power_rule, "poly_combine": poly_combine, "one_meeting": one_meeting,
    "square_isolated": square_isolated, "extraneous": extraneous, "growth_rate": growth_rate, "growth_constant": growth_constant,
    "growth_periods": growth_periods, "growth_exponent": growth_exponent, "table_compare": table_compare, "bar_compare": bar_compare,
    "table_percent": table_percent, "table_mean": table_mean, "mean_table": mean_table, "two_way": two_way, "sample": sample,
    "sample_percent": sample_percent, "sample_total": sample_total, "fit_context": fit_context}.items()}


class KeyTests(unittest.TestCase):
    def test_new_families_recomputed_from_the_question(self):
        asked = collections.Counter()
        for skill, d, fn in rows():
            if hasattr(fn, "base"):
                continue
            for q in draws(fn, d, 80):
                want = SOLVE[fn.__name__]({**q, "prompt": re.sub(r"(?<=\d),(?=\d{3}\b)", "", q["prompt"])})
                got = keys(q) if isinstance(want, set) else key(q)
                self.assertEqual(got, want, f"{fn.__name__}/{d}: {q['prompt']}")
                asked[fn.__name__] += 1
        self.assertEqual(set(asked), set(SOLVE))

    def test_converted_families_keep_the_key_of_the_same_draw(self):
        seen = 0
        for skill, d, fn in rows():
            base = getattr(fn, "base", None)
            if base is None:
                continue
            for seed in range(16):
                q = fn(random.Random(seed), d)
                util.set_option_count(6)
                try:
                    source = base(random.Random(seed), d)
                finally:
                    util.set_option_count(4)
                right = next(c["text"] for c in source["choices"] if c["id"] == source["correct_choice"])
                first = numbers(source["prompt"])
                if not first or first != numbers(q["prompt"]):
                    continue                          # that draw did not serve and was made again
                text = plain(right).strip("$%")
                value = F(text.replace("π", "")) if text != "π" else F(1)
                self.assertEqual(key(q), value, f"{fn.__name__}/{d}: {q['prompt']}")
                seen += 1
        self.assertGreater(seen, 1500)

    def test_money_comes_out_exactly(self):
        """The options round to the cent; a typed key may not."""
        for d, fn in ((d, f) for s, d, f in rows() if f.__name__ in ("ty_rp_tax_tip", "ty_rp_percent_of")):
            for q in draws(fn, d, 80):
                n, p = numbers(q["prompt"]), q["prompt"]
                if fn.__name__ == "ty_rp_percent_of":
                    if d != "hard":
                        continue
                    want = n[0] * (100 - n[1]) * (100 - n[2]) / 10000
                elif d == "easy":
                    want = n[0] * (100 + n[1]) / 100
                elif d == "medium":
                    want = n[1] * 100 / (100 + n[0])
                else:
                    want = n[0] * (100 - n[1]) * (100 + n[2]) / 10000
                self.assertEqual(key(q), want, p)

    def test_a_count_of_miles_says_that_it_wants_a_whole_number(self):
        for q in draws(next(f for f in t.FAMILIES["linear_inequalities"]["hard"] if f.__name__ == "ty_li_interpret"), "hard", 200):
            if "miles" in q["prompt"]:
                self.assertIn("greatest whole number of miles", q["prompt"])

    def test_the_quadratic_in_a_rational_equation_is_the_product_of_its_factors(self):
        fn = next(f for f in t.FAMILIES["nonlinear_equations"]["hard"] if f.__name__ == "ty_ne_rational")
        for q in draws(fn, "hard", 80):
            left, one_, two = re.search(r"must be equal: (.+?) = 0, or (\(.+?\))(\(.+?\)) = 0", q["explanation"]).groups()
            for x in (-3, 0, 1, 7):
                self.assertEqual(calc(left, x=x), calc(one_, x=x) * calc(two, x=x), q["explanation"])


class FormTests(unittest.TestCase):
    def test_every_question_can_be_typed(self):
        for skill, d, fn in rows():
            self.assertTrue(fn.sat_only, fn.__name__)
            for q in draws(fn, d):
                where = f"{fn.__name__}/{d}: {q['prompt']}"
                helpers.assert_valid_body(self, q, where)
                self.assertEqual(q["question_type"], "student_produced")
                self.assertNotIn("choices", q)
                self.assertIsNone(t.UNTYPED.search(q["prompt"]), where)
                self.assertTrue(all(util.fits_field(a) for a in q["answer"]["accepted"]), f"{where} => {q['answer']}")
                self.assertAlmostEqual(q["answer"]["value"], float(key(q)))
                self.assertNotRegex(q["prompt"], r"\b1x\b|\(1x|− −|\ba (electrician|octagon)", where)
                self.assertNotRegex(q["explanation"], r"− −\d|[=(] ?-\d", where)
                self.assertTrue(q["answer_verification"])

    def test_the_unit_is_in_the_question(self):
        for skill, d, fn in rows():
            base = getattr(fn, "base", None)
            if base is None:
                continue
            for q in draws(fn, d, 30):
                p = q["prompt"]
                if "measure of" in p.split(". ")[-1] or "measure, in" in p:
                    self.assertIn("degrees", p, f"{fn.__name__}: {p}")
                if re.search(r"= \d+π|·π|π·", q["explanation"]) and "So k =" in q["explanation"]:
                    self.assertIn("kπ, where k is a constant. What is the value of k?", p)
                if "$" in p and "." in q["answer"]["accepted"][0]:
                    self.assertIn("dollars", p)
                if q["explanation"].endswith(f"Type {q['answer']['accepted'][0]}.") and "%" in q["explanation"]:
                    self.assertIn("percent", p)

    def test_a_year_has_no_comma(self):
        for d in ("easy", "medium"):
            for seed in range(150):
                q = t.ty_bar_compare(random.Random(seed), d)
                self.assertNotRegex(f"{q['prompt']} {q['explanation']} {q['answer']}", r"\b2,0[12]\d\b")

    def test_mistakes_are_wrong_and_explained(self):
        told = total = 0
        for skill, d, fn in rows():
            for q in draws(fn, d):
                total += 1
                listed = q["answer"].get("mistakes", [])
                told += bool(listed)
                self.assertLessEqual(len(listed), 4)
                values = [round(x["value"], 9) for x in listed]
                self.assertEqual(len(values), len(set(values)))
                for x in listed:
                    self.assertTrue(all(abs(x["value"] - float(k)) > 1e-9 for k in keys(q)), q["prompt"])
                    self.assertNotRegex(x["note"], r"(?i)option|choice|arithmetic slip")
        self.assertGreater(told / total, 0.97)

    def test_the_new_tables_fit_a_phone(self):
        for skill, d, fn in rows():
            if hasattr(fn, "base"):
                continue
            for q in draws(fn, d):
                shown = (q.get("stimulus") or {}).get("table")
                if shown:                             # the estimate of tools/tests/test_ap_data.py
                    width = sum(max(8.2 * len(h), *(7.4 * len(c) for c in cells)) + 18 for h, *cells in zip(shown["headers"], *shown["rows"]))
                    self.assertLessEqual(width, 320, shown)

    def test_fits_field(self):
        for text in ("12345", "-12345", "31.25", "0.875", "0.4375", "-3/125", "22/15"):
            self.assertTrue(util.fits_field(text), text)
        for text in ("123456", "63/107", "551.25", "0.43755", "-63/107"):
            self.assertFalse(util.fits_field(text), text)

    def test_each_tier_has_its_own_forms(self):
        """Most typed families of a tier do not give another tier the same stems."""
        shared = total = 0
        for skill, tiers in t.FAMILIES.items():
            stems = {d: {re.sub(r"[-−]?\d[\d,./]*", "#", q["prompt"]) for fn in fns for q in draws(fn, d, 40)} for d, fns in tiers.items()}
            for d in TIERS:
                others = set().union(*(stems[e] for e in TIERS if e != d))
                shared += len(stems[d] & others)
                total += len(stems[d])
        self.assertLess(shared / total, 0.3)


@functools.lru_cache(maxsize=None)
def built(exam):
    b = gc.generate(exam)
    return b, [q for qs in [*b.questions_by_lesson.values(), *(qs for _, qs in b.bank_files.values())] for q in qs]


class ShareTests(unittest.TestCase):
    def test_a_quarter_of_every_skill_and_tier(self):
        for exam in ("psat", "psat89"):
            _, questions = built(exam)
            count = collections.defaultdict(lambda: [0, 0])
            for q in questions:
                if q["domain"] == "math":
                    count[q["skill"], q["difficulty"]][q["question_type"] == "student_produced"] += 1
            math = [spec for spec in PLANS[exam].skills if built(exam)[0].skill_index[spec.skill][0] == "math"]
            self.assertEqual(len(count), 3 * len(math))          # 22 skills on the PSAT, 19 on the PSAT 8/9
            for where, (options, typed) in count.items():
                self.assertTrue(0.2 <= typed / (options + typed) <= 0.31, f"{exam} {where}: {typed} of {options + typed}")
            typed = sum(n[1] for n in count.values())
            self.assertAlmostEqual(typed / sum(map(sum, count.values())), 0.25, delta=0.01)

    def test_lessons_mix_them_in(self):
        b, _ = built("psat")
        for lesson, qs in b.questions_by_lesson.items():
            if qs[0]["domain"] == "math":
                at = [i for i, q in enumerate(qs) if q["question_type"] == "student_produced"]
                self.assertEqual(at, [i for i in range(len(qs)) if i % 8 in (2, 7)], lesson)
                families = {registry.family_of(qs[i]) for i in at}
                known = [fn for fn in b.families[qs[0]["skill"]][qs[0]["difficulty"]] if getattr(fn, "sat_only", False)]
                self.assertGreaterEqual(len(known), 2, lesson)
                self.assertGreaterEqual(len(families), min(2, len(at)), lesson)

    def test_no_question_is_asked_in_both_forms(self):
        for exam in ("psat", "psat89"):
            forms = collections.defaultdict(set)
            for q in built(exam)[1]:
                if q["domain"] == "math":
                    forms[util.item_signature_stem({"prompt": q["prompt"], "stimulus": q.get("stimulus")})].add(q["question_type"] == "student_produced")
            self.assertEqual([k for k, v in forms.items() if len(v) > 1], [])

    def test_only_the_sat_suite_has_them(self):
        for exam, plan in PLANS.items():
            self.assertEqual(plan.typed_at("math", 2), True if exam in SUITE else None)
        families, act = gc.load_families(), PLANS["act"]
        for spec in act.skills:
            if spec.kind == "family":
                for d in TIERS:
                    self.assertFalse([fn for fn in families[spec.family_key][d] if getattr(fn, "sat_only", False) and not act.exclude_family(fn, "math")])
        self.assertFalse(act.accept_body({"question_type": "student_produced"}, "math"))


class PracticeTestTests(unittest.TestCase):
    # Student-produced responses among the 40 scored questions, by domain (docs/fact-checks/v320-typed.md)
    OFFICIAL = {"sat": ((3, 4), (3, 4), (1, 2), (1, 2)), "psat": ((3, 4), (2, 3), (2, 3), (1, 2)), "psat89": ((2, 3), (2, 3), (3, 4), (1, 2))}
    DOMAINS = ("algebra", "advanced_math", "problem_solving_data", "geometry_trigonometry")

    def test_the_official_number_by_domain(self):
        for exam, table_ in self.OFFICIAL.items():
            modules = yaml.safe_load((helpers.ROOT / "content/exams" / exam / "exam.yaml").read_text())["timed_test"]["modules"]
            math = [m for m in modules if m["domain"] == "math"]
            self.assertEqual([sum(m["typed"].values()) for m in math], [5, 6])
            self.assertAlmostEqual(11 / sum(m["count"] for m in math), 0.25)
            for domain, (lo, hi) in zip(self.DOMAINS, table_):
                n = sum(m["typed"][domain] for m in math)
                self.assertTrue(lo <= n <= hi, f"{exam} {domain}: {n}")
            for m in math:
                self.assertEqual(set(m["typed"]), set(m["shares"]))
        act = yaml.safe_load((helpers.ROOT / "content/exams/act/exam.yaml").read_text())
        self.assertFalse([m for m in act["timed_test"]["modules"] if "typed" in m])


if __name__ == "__main__":
    unittest.main()
