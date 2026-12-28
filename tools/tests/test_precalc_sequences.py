"""AP Precalculus sequences: the keys worked out again from the text of each question by listing terms, the topics the
course does not have kept out, and the ACT still asking for sums.

    python3 tools/dev/run_tests.py -j 1 test_precalc_sequences
"""
from __future__ import annotations

import re
import unittest
from collections import Counter
from fractions import Fraction as F

from tools.tests import helpers
from content_gen import exam_plans, math_act, precalc_sequences as P, registry
from generate_content import load_families, load_teaching

TABLE = P.FAMILIES["sequences_as_functions"]
NUMBER = r"[−-]?\d[\d,]*(?:\.\d+)?(?:/\d+)?"
_SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
_SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")


def number(s) -> F:
    return F(s.replace(",", "").replace("−", "-"))


def numbers(s) -> list:
    return [number(x) for x in re.findall(NUMBER, s)]


def key(body) -> str:
    return next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])


def kind(terms) -> str:
    """The sentence an option would use for these terms, found from all of them."""
    changes = {b - a for a, b in zip(terms, terms[1:])}
    ratios = {F(b) / a for a, b in zip(terms, terms[1:])} if all(terms) else set()
    show = lambda x: (str(x) if F(x).denominator > 1 else f"{F(x).numerator:,}").replace("-", "−")
    if len(changes) == 1:
        return f"Arithmetic, with common difference {show(changes.pop())}"
    if len(ratios) == 1:
        return f"Geometric, with common ratio {show(ratios.pop())}"
    return "Neither arithmetic nor geometric"


def fill(rows):
    """Every rule, arithmetic or geometric with a simple ratio, that fits the rows (n, value)."""
    (n0, v0), (n1, v1) = rows[:2]
    rules = [lambda n, d=F(v1 - v0, n1 - n0): v0 + d * (n - n0)]
    rules += [lambda n, r=F(a, b): v0 * r ** (n - n0) for a in range(1, 7) for b in range(1, 7) if a != b and F(a, b).denominator == b]
    return [f for f in rules if all(f(n) == v for n, v in rows)]


def rows_of(body):
    return [(int(n), number(v)) for n, v in body["stimulus"]["table"]["rows"]]


def formula(text):
    """An option such as 'aₙ = 20 + 6(n − 3)', '12·(2/3)^(n − 4)' or '256·(3/2)ⁿ' as a function."""
    t = text.split(" = ")[-1].replace("ⁿ", "^n").replace(",", "").replace("−", "-").replace("·", "*")
    t = re.sub(r"(\d+)(?=[\s)*^(n]|$)", r"F(\1)", t)
    t = re.sub(r"F\((\d+)\)/F\((\d+)\)|(\d+)/F\((\d+)\)", lambda m: f"F({m[1] or m[3]},{m[2] or m[4]})", t)
    t = re.sub(r"(?<=\))(?=[n(])", "*", t).replace("^", "**").replace("F*(", "F(")
    return lambda n: eval(t, {"F": F, "n": n})  # noqa: S307  (our own option text)


SOLVE = {}


def solver(fn):
    SOLVE[fn.__name__] = fn
    return fn


@solver
def sn_kind(b, d):
    return kind(numbers(b["prompt"].split(" are ")[1]))


@solver
def sn_change(b, d):
    f = formula(re.search(r"[ag]ₙ = (.*?) for n", b["prompt"])[1])
    k = kind([f(n) for n in range(5)])
    v = numbers(k)[0]
    show = str(abs(v))
    return (f"Each term is {show} {'more' if v > 0 else 'less'} than the one before." if k.startswith("A") else f"Each term is {show} times the one before.")


@solver
def sn_table(b, d):
    rows = rows_of(b)
    rules = fill(rows)
    assert len(rules) == 1, rows
    if d == "medium":
        return kind([rules[0](n) for n in range(6)])
    return rules[0](int(re.search(r"What is term (\d+)", b["prompt"])[1]))


@solver
def sn_formula(b, d):
    k, v = map(number, re.search(rf"term (\d+) is ({NUMBER})", b["prompt"]).groups())
    s = number(re.search(rf"common (?:difference|ratio) is ({NUMBER})", b["prompt"])[1])
    arithmetic = "arithmetic" in b["prompt"]
    want = [v + s * (n - k) if arithmetic else v * s ** int(n - k) for n in range(1, 9)]
    fits = [c["text"] for c in b["choices"] if [formula(c["text"])(n) for n in range(1, 9)] == want]
    assert len(fits) == 1, fits
    return fits[0]


@solver
def sn_is_a_term(b, d):
    f = formula(re.search(r"[ag]ₙ = (.*?) for whole", b["prompt"])[1])
    terms = {f(n) for n in range(60)}
    fits = [c["text"] for c in b["choices"] if number(c["text"]) in terms]
    assert len(fits) == 1, fits
    return fits[0]


@solver
def sn_percent(b, d):
    p = number(re.search(r"(\d+)%", b["prompt"])[1])
    v = number(re.search(rf"(?:There are|It is) \$?({NUMBER})", b["prompt"])[1])
    for _ in range(int(re.search(r"after (\d+) ", b["prompt"])[1])):
        v += v * p / 100 * (1 if " rises " in b["prompt"] else -1)
    return v


@solver
def sn_between(b, d):
    if d != "hard":
        a, z = numbers(re.sub(r"[xy]", "", b["prompt"].split(", in that order")[0]))
        arithmetic = "an arithmetic" in b["prompt"]
        fits = []
        for x in {F(p, q) for p in range(-400, 1500) for q in (1, 2)}:
            y = 2 * x - a if arithmetic else x * x / a
            if (z == 2 * y - x) if arithmetic else (x and z == y * y / x):
                fits.append((x, y))
        assert len(fits) == 1, (a, z, fits)
        return fits[0]["What is the value of y?" in b["prompt"]]
    a, z = map(number, re.search(rf"between ({NUMBER}) and ({NUMBER}) so", b["prompt"]).groups())
    r = next(r for r in range(2, 10) if a * r ** 4 == z)
    at = 1 + ["first", "middle", "last"].index(re.search(r"is the (\w+) of the three", b["prompt"])[1])
    return a + (z - a) / 4 * at - a * r ** at


@solver
def sn_differences(b, d):
    i, c1, c2 = re.search(rf"from term (\d+) to term \d+ is ({NUMBER}), and the change from term \d+ to term \d+ is ({NUMBER})", b["prompt"]).groups()
    i, c1, c2 = int(i), number(c1), number(c2)
    # x, x + c1, x + c1 + c2 geometric: (x + c1)² = x(x + c1 + c2)
    x = c1 * c1 / (c2 - c1)
    terms = {i: x, i + 1: x + c1, i + 2: x + c1 + c2}
    for n in range(i + 3, i + 8):
        terms[n] = terms[n - 1] ** 2 / terms[n - 2]
    return terms[int(re.search(r"What is term (\d+)", b["prompt"])[1])]


@solver
def sn_built(b, d):
    p = b["prompt"]
    start = number(re.search(rf"₀ = ({NUMBER})", p)[1])
    s = number(re.search(rf"common (?:difference|ratio) ({NUMBER})", p)[1])
    old = [start + s * n if "arithmetic, with" in p else start * s ** n for n in range(40)]
    made = p.split("describes the sequence ")[1].rstrip("?")
    if made.startswith("of the terms"):
        at = [int(x.translate(_SUB)) for x in re.findall(r"[ag]([₀-₉]+)", made)]
        assert at == [at[1] * k for k in range(4)], made
        return kind([old[n] for n in at])
    rule = made.split(" = ")[1]
    e = re.sub(r"[ag]ₙ₊₁", "y", rule)
    e = re.sub(r"[ag]ₙ", "x", e).replace("·", "*").replace("²", "**2").replace("^", "**").replace("−", "-").replace("1/x", "F(1)/x")
    return kind([F(eval(e, {"x": x, "y": y, "F": F})) if "**(" not in e else F(int(e[0])) ** int(x) for x, y in list(zip(old, old[1:]))[:6]])  # noqa: S307


@solver
def sn_model(b, d):
    rules = fill(rows_of(b))
    assert len(rules) == 1
    fits = [c["text"] for c in b["choices"] if all(formula(c["text"])(n) == rules[0](n) for n in range(7))]
    assert len(fits) == 1, fits
    return fits[0]


@solver
def sn_overtake(b, d):
    a0, s, g0, r = map(number, re.search(rf"a₀ = ({NUMBER}) and common difference ({NUMBER})\. The sequence gₙ is geometric, with g₀ = ({NUMBER}) and common ratio ({NUMBER})\.", b["prompt"]).groups())
    a, g = [a0 + s * n for n in range(30)], [g0 * r ** n for n in range(30)]
    if "least n for which the change" in b["prompt"]:
        return next(F(n) for n in range(29) if g[n + 1] - g[n] > a[n + 1] - a[n])
    return next(F(n) for n in range(30) if g[n] > a[n])


@solver
def sn_first_beyond(b, d):
    p = b["prompt"]
    i, u, j, v = map(number, re.search(rf"term (\d+) is ({NUMBER}) and term (\d+) is ({NUMBER})", p).groups())
    i, j = int(i), int(j)
    if "an arithmetic" in p:
        f = lambda n: u + (v - u) / (j - i) * (n - i)
    else:
        r = next(F(x, y) for x in range(1, 7) for y in range(1, 7) if F(x, y) ** (j - i) == v / u)
        f = lambda n: u * r ** (n - i)
    if "first negative" in p:
        test = lambda x: x < 0
    else:
        way, limit = re.search(rf"that is (greater|less) than ({NUMBER})\?", p).groups()
        test = lambda x: x > number(limit) if way == "greater" else x < number(limit)
    n = next(n for n in range(i, 300) if test(f(n)))
    assert not any(test(f(k)) for k in range(1, n)), p
    return f"Term {n}"


def rule(p):
    """The sequence that a prompt describes, as a function of the number it gives to a term."""
    arithmetic = "arithmetic" in p
    given = [(int(n), number(v)) for n, v in re.findall(rf"term (\d+) is ({NUMBER})", p)]
    step = re.search(rf"common (?:difference|ratio) is ({NUMBER})", p)
    if "belong to n = 0" in p:
        given = list(enumerate(numbers(re.search(r"The sequence (.*?), …", p)[1])))
        assert kind([v for _, v in given]).lower().startswith("arithmetic" if arithmetic else "geometric"), p
    i, u = given[0]
    if step:
        s = number(step[1])
    elif arithmetic:
        s = (given[1][1] - u) / (given[1][0] - i)
    else:
        s = next(F(x, y) for x in range(1, 7) for y in range(1, 7) if F(x, y) ** (given[1][0] - i) == given[1][1] / u)
    return lambda n: u + s * (n - i) if arithmetic else u * s ** (n - i)


@solver
def sn_term(b, d):
    p = b["prompt"]
    return rule(p)(int(re.search(r"What is (?:term |the term for n = )(\d+)", p)[1]))


@solver
def sn_which(b, d):
    p = b["prompt"]
    v = number(re.search(rf"(?:is \wₙ =|Which term is) ({NUMBER})\?", p)[1])
    f = formula(re.search(r"[ag]ₙ = (.*?)\. For", p)[1]) if d == "easy" else rule(p)
    n = [k for k in range(0, 60) if f(k) == v]
    assert len(n) == 1, p
    return n[0] if d == "easy" else f"Term {n[0]}"


OURS = [(fn, d) for d, fns in TABLE.items() for fn in fns if registry.family_name(fn).startswith("sn_")]


class KeyTests(unittest.TestCase):
    def test_every_family_has_a_solver(self):
        self.assertEqual({registry.family_name(fn) for fn, _ in OURS}, set(SOLVE))

    def test_keys(self):
        for fn, d in OURS:
            name = registry.family_name(fn)
            for b in helpers.sample_family(fn, d, 250, seed=11):
                want, got = SOLVE[name](b, d), key(b)
                with self.subTest(family=name, tier=d, prompt=b["prompt"]):
                    self.assertEqual(want, got if isinstance(want, str) else numbers(got)[0])

    def test_four_different_options_and_a_reason_for_each_wrong_one(self):
        for fn, d in OURS:
            for b in helpers.sample_family(fn, d, 120, seed=12):
                texts = [c["text"] for c in b["choices"]]
                self.assertEqual(len(set(texts)), 4, texts)
                for c in b["choices"]:
                    if c["id"] != b["correct_choice"]:
                        self.assertGreater(len(c["rationale"]), 15, (fn.__name__, c))

    def test_the_place_of_the_right_number_says_nothing(self):
        for fn, d in OURS:
            ranks = Counter()
            for b in helpers.sample_family(fn, d, 400, seed=13):
                values = [numbers(c["text"]) for c in b["choices"]]
                if all(len(v) == 1 for v in values) and not re.search("[A-Z]", re.sub("^Term", "", key(b))):
                    ranks[sorted(v[0] for v in values).index(numbers(key(b))[0])] += 1
            if sum(ranks.values()) == 400:
                for place in range(4):
                    self.assertTrue(0.08 <= ranks[place] / 400 <= 0.5, (fn.__name__, d, ranks))

    def test_kinds_are_right_in_turn(self):
        """No kind is the usual answer, and "neither" is right sometimes, in the families that ask for the kind."""
        for name, d in (("sn_kind", "easy"), ("sn_table", "medium"), ("sn_built", "hard")):
            seen = Counter(key(b).split()[0].strip(",") for b in helpers.sample_family(getattr(P, name), d, 400, seed=14))
            self.assertLess(max(seen.values()), 240, (name, seen))
            self.assertEqual(set(seen), {"Arithmetic", "Geometric", "Neither"} - ({"Neither"} if name == "sn_table" else set()))


class ScopeTests(unittest.TestCase):
    """Topic 2.1 has no sums and no two-term recursive rules (docs/gaps/apprecalc.md); the ACT asks for both."""

    def test_the_course_asks_for_no_sum(self):
        for d, fns in TABLE.items():
            for fn in fns:
                for b in helpers.sample_family(fn, d, 80, seed=15):
                    text = b["prompt"].lower()
                    self.assertFalse(re.search(r"\bsum\b|total|all together|combined|a_\(?n", text), text)

    def test_the_plan_reads_the_table_and_the_act_keeps_its_own(self):
        families, teaching = load_families(), load_teaching()
        spec = next(s for s in exam_plans.PLANS["apprecalc"].skills if s.skill == "sequences")
        self.assertEqual(spec.family_key, "sequences_as_functions")
        self.assertIn(spec.family_key, teaching)
        act = next(s for s in exam_plans.PLANS["act"].skills if s.skill == "sequences")
        self.assertEqual(act.family_key, "sequences")
        for d in registry.DIFFICULTIES:
            names = {registry.family_name(fn) for fn in families["sequences"][d]}
            self.assertLessEqual({"sq_sum", "sq_recursive", "sq_geometric_word", "sq_pattern"}, names)
            self.assertFalse([n for n in names if n.startswith("sn_")])
        self.assertEqual(families["sequences"]["easy"], math_act.FAMILIES["sequences"]["easy"])

    def test_enough_different_questions_for_a_lesson_and_a_bank(self):
        for d, fns in TABLE.items():
            for fn in fns:
                prompts = {b["prompt"] + str(b.get("stimulus")) for b in helpers.sample_family(fn, d, 300, seed=16)}
                self.assertGreaterEqual(len(prompts), 40, (d, fn.__name__))

    def test_the_card(self):
        card = P.TEACHING["sequences_as_functions"]
        text = str(card).lower()
        self.assertNotIn(" sum ", text)
        for sc in card["screens"]:
            self.assertLessEqual(len(sc["body"]), 330)
        self.assertEqual(5 + 4 * 6, 29)
        self.assertEqual(5 * 2 ** 6, 320)
        self.assertEqual([F(54, 81), F(36, 54), F(24, 36)], [F(2, 3)] * 3)
        self.assertEqual((20 + 5 * 6, 20 * 2 ** 5, F(34 - 10, 4), 5 * 2 ** 3), (50, 640, 6, 40))


if __name__ == "__main__":
    unittest.main()
