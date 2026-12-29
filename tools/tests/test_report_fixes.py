"""The errors that the gap report of December 2026 found (docs/gap-report.md,
"Errors found"), each tested by working the answer out again from what the
question shows. None of it calls the family's own helpers.

Run from the repo root:  python3 -m unittest tools.tests.test_report_fixes
"""
from __future__ import annotations

import collections
import json
import re
import unittest
from fractions import Fraction

from tools.tests import helpers
from content_gen import calc_bc, calc_gen, calc_topics, gaps_gen, map_figures, math_gen, precalc_gen, stats_gen, util

TIERS = helpers.DIFFICULTIES


def draws(fn, tier, n, seed, options=4):
    util.set_option_count(options)
    return helpers.sample_family(fn, tier, n, seed=seed)


def right(body):
    return next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])


def number(text):
    return float(Fraction(text.replace("−", "-").replace(",", "")))


class RadicalEquationTests(unittest.TestCase):
    """E1: √(x + k) = x − c was keyed as having one solution when x = c also worked."""

    def solutions(self, prompt):
        inside, side = re.search(r"√(x|\(x [+−] \d+\)) = (x [+−] \d+)", prompt).groups()
        k, c = (int(e.strip("()")[2:].replace(" ", "").replace("−", "-") or 0) for e in (inside, side))
        return [x for x in range(-60, 80) if x + k >= 0 and x + c >= 0 and (x + c) ** 2 == x + k]

    def test_the_equation_has_exactly_the_one_keyed_solution(self):
        for options in (4, 5):
            for body in draws(gaps_gen.ne_radical, "medium", 150, 11, options):
                roots = self.solutions(body["prompt"])
                self.assertEqual(len(roots), 1, body["prompt"])
                self.assertEqual(number(right(body)), roots[0], body["prompt"])
                for c in body["choices"]:
                    if c["id"] != body["correct_choice"]:
                        self.assertNotIn(number(c["text"]), roots, body["prompt"])

    def test_solutions_are_counted_right_and_every_count_comes_up(self):
        seen = collections.Counter()
        for body in draws(gaps_gen.ne_radical, "hard", 300, 12):
            inside, side = re.search(r"√\((.+?)\) = (.+?) have\?", body["prompt"]).groups()
            line = lambda text: eval("lambda x: " + re.sub(r"(\d)x", r"\1*x", text.replace("−", "-")))    # noqa: S307
            under, right_side = line(inside), line(side)
            slope, c = under(1) - under(0), right_side(0)
            # every real solution: (x + c)² = slope·x + under(0), tried in the equation itself
            half, last = (2 * c - slope) / 2, c * c - under(0)
            real = [-half + sign * (half * half - last) ** 0.5 for sign in (1, -1)] if half * half > last else []
            found = [x for x in real if right_side(x) > -1e-9 and abs(max(under(x), 0) ** 0.5 - right_side(x)) < 1e-6]
            self.assertEqual(right(body), ("Zero", "Exactly one", "Exactly two")[len(found)], body["prompt"])
            seen[right(body)] += 1
        self.assertGreater(min(seen[k] for k in ("Zero", "Exactly one", "Exactly two")), 60, seen)


class FunctionTypeTests(unittest.TestCase):
    """E2: a table keyed "Linear" had a new slope at every x."""

    def kind(self, ys):
        first = [b - a for a, b in zip(ys, ys[1:])]
        second = [b - a for a, b in zip(first, first[1:])]
        if len(set(first)) == 1:
            return "Linear"
        if len(set(second)) == 1:
            return "Quadratic"
        if all(ys) and len({Fraction(b, a) for a, b in zip(ys, ys[1:])}) == 1:
            return "Exponential"
        return None

    def outputs(self, table):
        cells = table["rows"][0][1:] if len(table["rows"]) == 1 else [r[1] for r in table["rows"]]
        return [int(str(c).replace("−", "-")) for c in cells]

    def test_the_table_is_of_the_keyed_type_and_of_no_other(self):
        seen = collections.Counter()
        for tier in ("easy", "medium"):
            for body in draws(precalc_gen.rc_function_type, tier, 200, 21):
                ys = self.outputs(body["stimulus"]["table"])
                self.assertEqual(self.kind(ys), right(body), (ys, right(body)))
                seen[right(body)] += 1
        self.assertGreater(seen["Linear"], 20)


def canon(text):
    """An option with its notation reduced, so that equal values written two ways compare equal."""
    s = re.sub(r"e¹(?![⁰¹²³⁴-⁹])", "e", text).replace("(eˣ)²", "e²ˣ")            # e¹ is e, but e¹² is not e²
    s = re.sub(r"(?<![\d⁰¹²³⁴-⁹.])1e(?![⁰¹²³⁴-⁹a-zA-Z])", "e", s)
    s = re.sub(r"\((−?\d+)\)·", r"\1·", s)
    return s.replace(" ", "")


class EqualOptionTests(unittest.TestCase):
    """E3: "6e¹" beside "6e"; "(6)·ln" beside "6·ln"; √(1 + e²ˣ) beside √(1 + (eˣ)²)."""

    FAMILIES = [calc_gen.dv_transcendental, calc_gen.ch_exp_log, calc_gen.in_substitution,
                calc_topics.bi_arc_length, calc_bc.bi_partial]

    def test_no_two_options_are_one_value_written_two_ways(self):
        for fn in self.FAMILIES:
            for tier in TIERS:
                for body in draws(fn, tier, 120, 31):
                    forms = [canon(c["text"]) for c in body["choices"]]
                    self.assertEqual(len(set(forms)), len(forms), (fn.__name__, [c["text"] for c in body["choices"]]))
                    for c in body["choices"]:
                        self.assertNotIn("e¹", re.sub(r"e¹[⁰¹²³⁴-⁹]", "", c["text"]), c["text"])

    def test_the_product_rule_answer_at_one(self):
        """f(x) = a·x·eˣ gives f′(1) = 2a·e, written without a power."""
        hits = 0
        for body in draws(calc_gen.dv_transcendental, "hard", 300, 32):
            m = re.fullmatch(r"If f\(x\) = (−?\d*)xeˣ, what is f′\((\d)\)\?", body["prompt"])
            if not m:
                continue
            a = {"": 1, "−": -1}.get(m.group(1), None)
            a = int(m.group(1).replace("−", "-")) if a is None else a
            k = int(m.group(2))
            coef = a * (k + 1)
            want = ({1: "", -1: "−"}.get(coef, str(coef).replace("-", "−"))) + ("e" if k == 1 else "e" + str(k).translate(str.maketrans("234", "²³⁴")))
            self.assertEqual(right(body), want, body["prompt"])
            hits += 1
        self.assertGreater(hits, 50)


class IntervalTests(unittest.TestCase):
    """E4: an interval that printed "0 to 0.2" was keyed "entirely above zero"."""

    def test_neither_end_prints_as_zero_and_the_key_follows_the_printed_ends(self):
        for body in draws(stats_gen.p2_interval, "hard", 300, 41):
            lo, hi = re.search(r"is ([−-]?[\d.]+) to ([−-]?[\d.]+)\. What does it suggest", body["prompt"]).groups()
            lo, hi = number(lo), number(hi)
            self.assertNotEqual(lo, 0, body["prompt"])
            self.assertNotEqual(hi, 0, body["prompt"])
            self.assertEqual(right(body).startswith("Zero is in the interval"), lo < 0 < hi, body["prompt"])


class TwoColumnTableTests(unittest.TestCase):
    """E5: "exceed by the greatest amount" when no row's first column was larger."""

    def test_the_keyed_row_has_the_largest_difference_and_it_is_positive(self):
        for options in (4, 5):
            for body in draws(math_gen.da_two_series, "medium", 400, 51, options):
                rows = body["stimulus"]["table"]["rows"]
                diff = {r[0]: number(str(r[1])) - number(str(r[2])) for r in rows}
                best = max(diff.values())
                self.assertGreater(best, 0, body["prompt"])
                self.assertEqual([k for k, v in diff.items() if v == best], [right(body)], body["prompt"])


class TwoSituationTests(unittest.TestCase):
    """E6: the key was the option whose two parts recurred most among the options.
    Read from the generated courses, where the form is used by eleven of them."""

    def test_every_name_appears_twice_in_its_place(self):
        seen = 0
        for path in sorted((helpers.ROOT / "content" / "exams").glob("*/questions/**/*.json")):
            for q in json.loads(path.read_text()):
                choices = q.get("choices") or []
                if len(choices) not in (4, 5) or not all(c["text"].startswith("Situation 1:") for c in choices):
                    continue
                parts = [re.fullmatch(r"Situation 1: (.*); Situation 2: (.*)", c["text"]).groups() for c in choices]
                first, second = collections.Counter(p[0] for p in parts), collections.Counter(p[1] for p in parts)
                # a fifth choice (Human Geography and economics) uses two names that stand nowhere else
                grid = [1, 2, 2] if len(choices) == 5 else [2, 2]
                self.assertEqual(sorted(first.values()), grid, q["question_id"])
                self.assertEqual(sorted(second.values()), grid, q["question_id"])
                self.assertEqual(len(set(parts)), len(choices), q["question_id"])
                seen += 1
        self.assertGreater(seen, 600)


class RandomVariableTests(unittest.TestCase):
    """The two families that replaced content removed from AP Statistics for 2026-27."""

    def table(self, body):
        cells = body["stimulus"]["table"]["rows"][0][1:]
        return [None if c == "?" else number(c) for c in cells]

    def test_probabilities_read_from_the_table(self):
        for tier in TIERS:
            for body in draws(stats_gen.rv_table_prob, tier, 200, 71):
                p, prompt = self.table(body), body["prompt"]
                if None in p:
                    k = p.index(None)
                    self.assertEqual(int(re.search(r"P\(X = (\d)\)", prompt).group(1)), k)
                    want = 1 - sum(v for v in p if v is not None)
                elif "Given that" in prompt:
                    k = int(re.search(r"X is at least (\d)\?", prompt).group(1))
                    want = sum(p[k:]) / sum(p[1:])
                elif "more than" in prompt:
                    a, b = map(int, re.search(r"more than (\d) but no more than (\d)", prompt).groups())
                    want = sum(v for x, v in enumerate(p) if a < x <= b)
                elif "at least" in prompt:
                    want = sum(p[int(re.search(r"at least (\d)", prompt).group(1)):])
                else:
                    want = sum(p[:int(re.search(r"at most (\d)", prompt).group(1)) + 1])
                if None not in p:
                    self.assertAlmostEqual(sum(p), 1, places=9)
                self.assertAlmostEqual(number(right(body)), want, delta=0.0006, msg=prompt)
                values = [number(c["text"]) for c in body["choices"]]
                self.assertEqual(len(set(values)), len(values), prompt)
                self.assertTrue(all(0 < v < 1 for v in values), (prompt, values))

    def test_meaning_questions_have_four_distinct_options(self):
        for tier in TIERS:
            for body in draws(stats_gen.rv_meaning, tier, 60, 72):
                self.assertEqual(len({c["text"] for c in body["choices"]}), 4)


class MapDescriptionTests(unittest.TestCase):
    """E9: the 1861 map's description listed the territories among the free states."""

    def test_territories_are_in_no_group_of_states(self):
        for tier in TIERS:
            for body in draws(map_figures.mf_union_1861, tier, 30, 81):
                alt = body["stimulus"]["figure"]["alt"]
                for group in re.findall(r"shaded \([^)]*\): ([^.]*)\.", alt):
                    self.assertNotIn("Territories", group, alt)


class SpellingTests(unittest.TestCase):
    """E10: American spelling in what the generators write."""

    def test_sampled_questions(self):
        british = re.compile(r"\b(labelled|cancell(ed|ing)|centred?|colours?|favourable|neighbour\w*|levelling|maximise|behaviour|modelling)\b", re.I)
        for fn in (gaps_gen.ne_radical, precalc_gen.rc_function_type, calc_gen.dv_transcendental, stats_gen.p2_interval,
                   math_gen.da_two_series):
            for tier in TIERS:
                for body in draws(fn, tier, 40, 91):
                    blob = " ".join([body["prompt"], body.get("explanation", "")]
                                    + [c["text"] + " " + str(c.get("rationale", "")) for c in body["choices"]])
                    self.assertIsNone(british.search(blob), blob)


class ChiSquareTests(unittest.TestCase):
    """Chi-square tests for two-way tables (AP Statistics Topics 3.14 and 3.15): every
    answer worked out again from the table as printed."""

    def grid(self, body):
        t = body["stimulus"]["table"]
        cols = [h for h in t["headers"][1:] if h != "Total"]
        rows = [r for r in t["rows"] if r[0] != "Total"]
        return [r[0] for r in rows], cols, [[c for c in r[1:1 + len(cols)]] for r in rows]

    def expected(self, cells):
        rows, cols, n = [sum(r) for r in cells], [sum(c) for c in zip(*cells)], sum(map(sum, cells))
        return [[r * c / n for c in cols] for r in rows]

    def test_expected_counts_and_contributions(self):
        for tier in ("easy", "medium"):
            for body in draws(stats_gen.cs_counts, tier, 200, 101):
                names, cols, cells = self.grid(body)
                cells = [[int(v) for v in r] for r in cells]
                exp = self.expected(cells)
                row, col = re.search(r"(?:for|cell) ([^,?]+), ([^?]+?)(?:\?| contribute)", body["prompt"]).groups()
                i, j = names.index(row), cols.index(col)
                want = exp[i][j] if tier == "easy" else (cells[i][j] - exp[i][j]) ** 2 / exp[i][j]
                self.assertAlmostEqual(number(right(body)), want, delta=0.006, msg=body["prompt"])
                values = [number(c["text"]) for c in body["choices"]]
                self.assertEqual(len(set(values)), 4, body["prompt"])

    def test_the_condition_is_judged_on_expected_counts(self):
        seen = set()
        for body in draws(stats_gen.cs_counts, "hard", 200, 102):
            names, cols, cells = self.grid(body)
            exp = self.expected([[int(v) for v in r] for r in cells])
            low = min(min(r) for r in exp)
            i, j = next((a, b) for a in range(2) for b in range(3) if exp[a][b] == low)
            key = right(body)
            self.assertEqual(key.startswith("Yes"), low >= 5, key)
            self.assertIn(f"{names[i]}, {cols[j]}", key)
            self.assertAlmostEqual(number(re.search(r"is ([\d.]+), which", key).group(1)), low, delta=0.06)
            seen.add(key.startswith("Yes"))
        self.assertEqual(seen, {True, False})

    def test_degrees_of_freedom(self):
        for body in draws(stats_gen.cs_setup, "easy", 120, 103):
            r, c = map(int, re.findall(r"\((\d) categories\)", body["prompt"]))
            self.assertEqual(number(right(body)), (r - 1) * (c - 1), body["prompt"])

    def test_the_test_and_its_null_hypothesis_follow_the_design(self):
        for tier in ("medium", "hard"):
            for body in draws(stats_gen.cs_setup, tier, 120, 104):
                one = body["prompt"].startswith("One random sample")
                self.assertNotEqual(one, body["prompt"].startswith("Separate random samples"))
                key = right(body)
                if tier == "medium":
                    self.assertEqual(key, "A chi-square test for " + ("independence" if one else "homogeneity"))
                else:
                    self.assertEqual("independent" in key, one, key)
                    self.assertEqual("same in the two populations" in key, not one, key)

    def test_conclusions_follow_the_p_value(self):
        for body in draws(stats_gen.cs_conclude, "easy", 200, 105):
            p = number(re.search(r"P-value of ([\d.]+)\. ", body["prompt"]).group(1))
            self.assertEqual(right(body).startswith("Reject the null hypothesis: there is convincing"), p < 0.05, body["prompt"])
            self.assertEqual(right(body).startswith("Do not reject"), p >= 0.05, body["prompt"])

    def test_p_values_are_those_of_two_degrees_of_freedom(self):
        import math
        for stat, p in stats_gen._CS_PVALUES:
            self.assertAlmostEqual(math.exp(-stat / 2), p, delta=0.0006)

    def test_the_cell_that_contributes_most(self):
        for body in draws(stats_gen.cs_conclude, "hard", 200, 106):
            names, cols, cells = self.grid(body)
            part = {}
            for i, r in enumerate(cells):
                for j, cell in enumerate(r):
                    o, e = map(float, re.fullmatch(r"(\d+) \((\d+)\)", cell).groups())
                    part[f"{names[i]}, {cols[j]}"] = (o - e) ** 2 / e
            best = max(part, key=part.get)
            self.assertEqual(right(body), best, body["prompt"])
            self.assertGreater(part[best] - sorted(part.values())[-2], 0.1)
            self.assertEqual(len({c["text"] for c in body["choices"]}), 4)
            self.assertLessEqual(max(len(" ".join(r)) for r in body["stimulus"]["table"]["rows"]), 34)

    def test_expected_counts_printed_are_the_true_ones(self):
        for body in draws(stats_gen.cs_conclude, "hard", 100, 107):
            names, cols, cells = self.grid(body)
            obs = [[int(c.split()[0]) for c in r] for r in cells]
            shown = [[float(c.split("(")[1].rstrip(")")) for c in r] for r in cells]
            for a, b in zip(self.expected(obs), shown):
                for x, y in zip(a, b):
                    self.assertAlmostEqual(x, y, places=9)


class PracticeTestShareTests(unittest.TestCase):
    """The practice test of each exam is dealt by the official weights (gap report, A)."""

    def test_every_share_names_a_section_of_its_module_and_none_is_left_out(self):
        import yaml
        seen = 0
        for exam_dir in sorted((helpers.ROOT / "content" / "exams").iterdir()):
            exam = yaml.safe_load((exam_dir / "exam.yaml").read_text())
            skills = yaml.safe_load((exam_dir / "skills.yaml").read_text())
            sections = {d["id"]: {s["id"]: {k["id"] for k in s["skills"]} for s in d["sections"]}
                        for d in skills["domains"]}
            for module in exam["timed_test"]["modules"]:
                shares = module.get("shares")
                if exam_dir.name in ("aplang", "aplit") or (exam_dir.name == "act" and module["domain"] == "reading"):
                    self.assertIsNone(shares, f"{exam_dir.name}: dealt by passage set")
                    continue
                self.assertTrue(shares, f"{exam_dir.name} {module['name']}: no shares")
                # a share names a section, or a skill of a section that is divided among its skills
                for section, its_skills in sections[module["domain"]].items():
                    named = (set(shares) & its_skills) - {section}    # ACT Math has a skill named like its section
                    self.assertTrue((section in shares) != bool(named), f"{exam_dir.name} {module['name']}: {section}")
                known = set(sections[module["domain"]]) | set().union(*sections[module["domain"]].values())
                self.assertLessEqual(set(shares), known, f"{exam_dir.name} {module['name']}")
                self.assertTrue(all(v > 0 for v in shares.values()))
                self.assertAlmostEqual(sum(shares.values()), 100, delta=20, msg=exam_dir.name)
                seen += 1
        self.assertGreater(seen, 30)

    def test_the_bank_can_fill_each_share_of_one_test(self):
        """Each section holds at least as many questions as one practice test asks of it."""
        import yaml
        for exam_dir in sorted((helpers.ROOT / "content" / "exams").iterdir()):
            exam = yaml.safe_load((exam_dir / "exam.yaml").read_text())
            have = collections.Counter()
            for path in exam_dir.glob("questions/**/*.json"):
                for q in json.loads(path.read_text()):
                    have[(q["domain"], q["section"])] += 1
                    have[(q["domain"], q["skill"])] += 1
            need = collections.Counter()
            for module in exam["timed_test"]["modules"]:
                shares = module.get("shares") or {}
                total = sum(shares.values())
                for section, weight in shares.items():
                    need[(module["domain"], section)] += module["count"] * weight / total
            for key, n in need.items():
                self.assertGreaterEqual(have[key], n, f"{exam_dir.name}: {key}")


class PresentPerfectAgreementTests(unittest.TestCase):
    """ACT G8: hard agreement items once offered the simple past beside the present perfect with
    'for several years', where both are correct English. Now a sentence whose options differ in
    tense holds one time phrase that fits the tense of the answer and no other."""

    # what a time phrase says, and the only tense that a careful writer uses with it
    CUES = {"perfect": r" since (2019|last spring|the new year)\.$", "past": r"^(In 1995|Last summer|A decade ago), ", "present": r"^(These days|Nowadays), "}

    @staticmethod
    def tense(option):
        return "perfect" if re.match(r"(has|have) ", option) else "past" if re.match(r"(was|were) ", option) else \
            "not finite" if re.match(r"(to|having|that) |\w+ing$", option) else "present"

    def test_a_time_phrase_fixes_the_tense_whenever_two_tenses_are_offered(self):
        from content_gen import rw_gen
        seen = collections.Counter()
        verbs = {verb for row in rw_gen._SVA_OF for verb, *_ in row[3]}
        simple_past = {rw_gen._forms(v)[2] for v in verbs} - verbs
        self.assertGreater(len(simple_past), 20)
        for body in draws(rw_gen.sva_of_phrase, "hard", 300, seed=11):
            sentence = body["prompt"].split("\n")[0]
            key = next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])
            offered = {self.tense(c["text"]) for c in body["choices"]} - {"not finite"}
            held = [t for t, cue in self.CUES.items() if re.search(cue, sentence)]
            self.assertNotRegex(sentence, r" for (several|many|two|three) years", sentence)
            if len(offered) > 1:
                self.assertEqual(held, [self.tense(key)], (sentence, key))
            else:
                self.assertEqual((offered, held), ({"present"}, []), (sentence, key))      # one tense: no phrase is needed
            # the simple past, which would often be right as well, is not offered at all
            self.assertFalse(simple_past & {c["text"] for c in body["choices"]}, body["choices"])
            self.assertIn(offered, ({"present"}, {"present", "past"}, {"present", "perfect"}), body["choices"])
            seen[held[0] if held else "none"] += 1
        self.assertGreater(min(seen[k] for k in ("perfect", "past", "present", "none")), 20, seen)

    def test_generated_content(self):
        """No generated question offers a bare simple past against 'for several years'."""
        for exam in ("sat", "psat", "psat89", "act"):
            for path in (helpers.ROOT / "content" / "exams" / exam / "questions").glob("**/*.json"):
                for q in json.loads(path.read_text()):
                    notes = " ".join(c.get("rationale") or "" for c in q.get("choices") or [])
                    if "not the simple past" in notes:
                        self.assertNotIn("for several years", q["prompt"], q["question_id"])


if __name__ == "__main__":
    unittest.main()
