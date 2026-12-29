"""The third group of exams: PSAT 8/9, AP Environmental Science, Macroeconomics,
Microeconomics, Computer Science Principles, European History and English
Literature. See docs/question-rules.md for the rules these tests guard."""
import collections
import json
import random
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from content_gen import (concept_gen, csp_code, csp_extra, csp_gen, econ_graphs, env_data, env_gen, euro_gen,  # noqa: E402
                         exam_plans, lit_gen, macro_gen,
                         micro_gen, wrong_concepts, wrong_euro, wrong_more)
from content_gen.ap_exams import COURSES  # noqa: E402
from content_gen.lit_reading import KEYS, SETS  # noqa: E402
from content_gen.lit_reading2 import SETS as MORE_SETS  # noqa: E402
from content_gen.lit_gen import THIRD as LATEST_SETS  # noqa: E402
from content_gen.lit_texts import TEXTS  # noqa: E402
from content_gen import topics_aplit  # noqa: E402
from content_gen.teaching_ap2 import TEACHING_AP2  # noqa: E402
from tests import helpers  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets" / "content"
NEW = {"apes": env_gen, "apmacro": macro_gen, "apmicro": micro_gen, "apcsp": csp_gen, "apeuro": euro_gen,
       "aplit": lit_gen}
NEW_PREFIXES = ("env", "mac", "mic", "csp", "lit")
FIELD = {"d": 2, "c": 3, "e": 4}
# explanations that put a paraphrase, or a common saying, in quotation marks
OWN_WORDS = {"this is what you see in me", "come down handsomely"}


def _bundle(exam):
    data = helpers.load_exam(exam)
    qs = data["questions"]
    return qs if isinstance(qs, list) else list(qs.values())


def _euro_entries():
    return [e for _, _, entries in euro_gen.TOPICS.values() for e in entries]


class CatalogTests(unittest.TestCase):
    def test_new_courses_are_complete(self):
        courses = {c.id: c for c in COURSES}
        for cid, mod in NEW.items():
            course = courses[cid]
            self.assertGreaterEqual(len(course.skills), 10, cid)
            self.assertEqual(len(set(course.skills)), len(course.skills), cid)
            plan = course.plan()
            for skill in course.skills:
                self.assertIn(skill, mod.FAMILIES, f"{cid}: no families for {skill}")
                self.assertIn(skill, plan.skill_titles, f"{cid}: no title for {skill}")
                card = TEACHING_AP2[skill]
                self.assertGreaterEqual(len(card["screens"]), 2, skill)
                self.assertGreaterEqual(len(card["key_points"]), 2, skill)

    def test_every_family_builds_valid_questions(self):
        for cid, mod in NEW.items():
            with self.subTest(exam=cid):
                helpers.check_family_table(self, mod.FAMILIES, samples=20, min_families=3)

    def test_multiple_choice_layouts(self):
        layout = {c.id: [(m[1], m[2]) for m in c.modules] for c in COURSES}
        self.assertEqual(layout["apes"], [(80, 90)])
        self.assertEqual(layout["apmacro"], [(60, 70)])
        self.assertEqual(layout["apmicro"], [(60, 70)])
        self.assertEqual(layout["apcsp"], [(70, 120)])
        self.assertEqual(layout["apeuro"], [(55, 55)])
        self.assertEqual(layout["aplit"], [(55, 60)])

    def test_the_psat_8_9_is_the_psat_plan_with_its_own_seed_and_scope(self):
        psat, younger = exam_plans.PLANS["psat"], exam_plans.PLANS["psat89"]
        # The same skills but three that the framework leaves out of the PSAT 8/9 (v3.20.0;
        # until then this test asked for the same list).
        left_out = {"trigonometry", "absolute_value", "nonlinear_equations"}
        self.assertEqual([s.skill for s in younger.skills], [s.skill for s in psat.skills if s.skill not in left_out])
        self.assertTrue(left_out < {s.skill for s in psat.skills})
        self.assertNotEqual(younger.seed, psat.seed)
        self.assertEqual(younger.exam_id, "psat89")

    def test_the_psat_8_9_is_pitched_below_the_psat(self):
        psat, younger = exam_plans.PLANS["psat"], exam_plans.PLANS["psat89"]
        self.assertEqual([psat.level("hard", i) for i in range(3)], ["hard"] * 3)
        self.assertEqual([younger.level("easy", i) for i in range(3)], ["easy"] * 3)
        self.assertEqual(sorted(younger.level("medium", i) for i in range(4)), ["easy", "easy", "medium", "medium"])
        hard = [younger.level("hard", i) for i in range(6)]
        self.assertEqual((hard.count("medium"), hard.count("hard")), (4, 2))
        self.assertLess(younger.reading_ceiling, 1)
        # no reading passage of the PSAT 8/9 comes from the densest third of the pool
        from content_gen import passages
        dense = sorted(passages.PASSAGES, key=passages._passage_complexity, reverse=True)
        dense = {p["text"] for p in dense[:len(dense) // 3]}
        shown = {q["stimulus"]["text"] for q in _bundle("psat89")
                 if q.get("stimulus", {}).get("type") == "passage" and q["skill"] in
                 ("main_idea", "inferences", "command_of_evidence", "text_structure_purpose", "words_in_context")}
        self.assertTrue(shown)
        self.assertFalse(shown & dense)

    def test_no_practice_test_intro_carries_a_stray_backslash(self):
        for path in sorted((ROOT / "content" / "exams").glob("*/exam.yaml")):
            self.assertNotIn("\\n", path.read_text(), path.parent.name)
            self.assertNotIn("\\\\", path.read_text(), path.parent.name)


class ConceptWrongAnswerTests(unittest.TestCase):
    def test_wrong_definitions_are_complete_and_copy_no_real_definition(self):
        covered = collections.defaultdict(dict)
        for skill, rows in concept_gen.ROWS.items():
            covered[skill.split("_")[0]].update({r[0]: r[1] for r in rows})
        for prefix in NEW_PREFIXES:
            table = wrong_concepts.WRONG[prefix]
            self.assertEqual(set(table), set(covered[prefix]), prefix)
            real = {d.lower().rstrip(".") for d in covered[prefix].values()}
            for term, options in table.items():
                self.assertIn(len(options), (3, 4), term)      # two, a third from wrong_more, and a fourth for five choices
                self.assertEqual(len(set(options)), len(options), term)
                for option in options:
                    self.assertNotIn(option.lower().rstrip("."), real, f"{prefix}: {term} copies a real definition")

    def test_the_right_definition_is_not_usually_the_longest_or_shortest(self):
        covered = collections.defaultdict(dict)
        for skill, rows in concept_gen.ROWS.items():
            covered[skill.split("_")[0]].update({r[0]: r[1] for r in rows})
        for prefix in NEW_PREFIXES:
            table = wrong_concepts.WRONG[prefix]
            longest = sum(len(covered[prefix][t]) > max(map(len, w)) for t, w in table.items()) / len(table)
            shortest = sum(len(covered[prefix][t]) < min(map(len, w)) for t, w in table.items()) / len(table)
            self.assertLess(longest, 0.33, prefix)
            self.assertLess(shortest, 0.33, prefix)


class NearMissTests(unittest.TestCase):
    """Questions answered by a situation show three situations (four with five choices) written for
    that term, so nothing is borrowed from another question."""

    def rows(self, prefix):
        return [r for skill, rows in concept_gen.ROWS.items() if skill.split("_")[0] == prefix for r in rows]

    def test_every_term_has_three_near_misses_of_its_own(self):
        for prefix in NEW_PREFIXES:
            rows, near = self.rows(prefix), wrong_more.NEAR[prefix]
            self.assertEqual(set(near), {r[0] for r in rows}, prefix)
            real = {s for r in rows for s in r[2:4]}
            used = collections.Counter(s for scenes in near.values() for s in scenes)
            for r in rows:
                scenes = near[r[0]]
                self.assertIn(len(scenes), (3, 4), r[0])       # a fourth for five choices
                self.assertEqual(len(set(scenes)), len(scenes), r[0])
                for s in scenes:
                    self.assertNotIn(s, real, f"{prefix}: a near miss for {r[0]} is another term's example")
                    self.assertEqual(used[s], 1, f"{prefix}: near miss used for two terms: {s}")
                    self.assertIsNone(re.search(rf"\b{re.escape(r[0].lower())}\b", s.lower()),
                                      f"{prefix}: {r[0]} is named in its own near miss")

    def test_the_right_situation_is_not_usually_the_longest_or_shortest(self):
        for prefix in NEW_PREFIXES:
            near, pairs = wrong_more.NEAR[prefix], [(r[0], s) for r in self.rows(prefix) for s in r[2:4]]
            longest = sum(len(s) > max(map(len, near[t])) for t, s in pairs) / len(pairs)
            shortest = sum(len(s) < min(map(len, near[t])) for t, s in pairs) / len(pairs)
            self.assertLess(longest, 0.33, prefix)
            self.assertLess(shortest, 0.33, prefix)

    def test_no_wrong_statement_is_the_right_answer_to_another_question(self):
        """In the generated courses: for questions answered by a definition or
        a situation, no wrong option is the right answer anywhere else."""
        for exam in ("apes", "apmacro", "apmicro", "apcsp", "aplit"):
            bundle = [q for q in _bundle(exam) if q.get("question_type") == "multiple_choice"]
            right = collections.defaultdict(set)
            for q in bundle:
                right[next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"])].add(q["prompt"])
            checked = 0
            for q in bundle:
                family = next((t[7:] for t in q["tags"] if t.startswith("family:")), "")
                if not family.endswith(("_meaning", "_principle", "_example")):
                    continue
                for c in q["choices"]:
                    if c["id"] != q["correct_choice"]:
                        checked += 1
                        self.assertFalse(right.get(c["text"], set()) - {q["prompt"]},
                                         f"{exam} {q['question_id']}: “{c['text'][:60]}” is another question's answer")
            self.assertGreater(checked, 300, exam)


class CodeQuestionTests(unittest.TestCase):
    FAMILIES = (csp_code.cp_assign, csp_code.cp_cond, csp_code.cp_loop, csp_code.cp_list, csp_code.cp_proc,
                csp_code.cp_search, csp_code.cp_binary, csp_extra.cp_bool, csp_extra.cp_each, csp_extra.cp_robot,
                csp_extra.cp_robot_count, csp_extra.cp_robot_fix)

    def test_program_questions_have_four_distinct_answers_at_every_tier(self):
        rng = random.Random(7)
        for fn in self.FAMILIES:
            for d in helpers.DIFFICULTIES:
                for _ in range(60):
                    body = fn(rng, d)
                    self.assertEqual(len({c["text"] for c in body["choices"]}), 4, (fn.__name__, d))

    def test_listings_use_the_exam_s_pseudocode(self):
        rng = random.Random(8)
        seen = ""
        for fn in self.FAMILIES:
            for d in helpers.DIFFICULTIES:
                for _ in range(20):
                    stim = fn(rng, d).get("stimulus")
                    if stim:
                        self.assertEqual(stim["type"], "code", fn.__name__)
                        seen += stim["text"] + "\n"
        self.assertIn("←", seen)
        self.assertIn("REPEAT", seen)
        self.assertIn("DISPLAY", seen)
        for word in ("def ", "print(", "elif", "for i in", "=="):       # not Python
            self.assertFalse(word in seen, word)


class GraphAndDataTests(unittest.TestCase):
    GRAPHS = (econ_graphs.mg_equilibrium, econ_graphs.mg_shift, econ_graphs.mg_monopoly, econ_graphs.mg_ppc,
              econ_graphs.ag_adas, econ_graphs.ag_money, econ_graphs.ag_loanable, econ_graphs.ag_forex,
              econ_graphs.mg_externality, econ_graphs.mg_tax, econ_graphs.mg_labor, econ_graphs.mg_firm,
              econ_graphs.mg_monopoly_cost, econ_graphs.mg_moncomp, econ_graphs.mg_lorenz,
              econ_graphs.ag_phillips, econ_graphs.ag_reserves, econ_graphs.mg_lratc)

    def test_every_graph_question_draws_lines_that_fit_the_axes(self):
        rng = random.Random(11)
        for fn in self.GRAPHS + (env_data.ed_population, env_data.ed_trend):
            for d in helpers.DIFFICULTIES:
                for _ in range(120):
                    body = fn(rng, d)
                    fig = body["stimulus"]["figure"]
                    self.assertEqual(fig["kind"], "graph", fn.__name__)
                    self.assertEqual(len({c["text"] for c in body["choices"]}), 4, fn.__name__)
                    self.assertTrue(fig["alt"].strip() and fig["x_label"] and fig["y_label"])
                    low = fig.get("y_min", 0)
                    for line in fig["lines"]:
                        self.assertGreaterEqual(len(line["points"]), 2)
                        for x, y in line["points"]:
                            self.assertTrue(-1e-6 <= x <= fig["x_max"] + 1e-6, (fn.__name__, line))
                            self.assertTrue(low - 1e-6 <= y <= fig["y_max"] + 1e-6, (fn.__name__, line))

    def test_a_market_s_equilibrium_is_where_its_lines_cross(self):
        rng = random.Random(12)
        for _ in range(200):
            m = econ_graphs.Market(rng)
            self.assertAlmostEqual(m.d(m.q), m.s(m.q))
            self.assertAlmostEqual(m.qd(m.p), m.qs(m.p))
            for ds, ss in ((40, 0), (0, -40), (40, 40)):
                q, p = m.meet(ds, ss)
                self.assertAlmostEqual(m.d(q, ds), m.s(q, ss))
                self.assertAlmostEqual(m.d(q, ds), p)

    def test_data_questions_show_a_table_or_a_graph(self):
        rng = random.Random(13)
        for fn in env_data.FAMILIES:
            for d in helpers.DIFFICULTIES:
                for _ in range(80):
                    body = fn(rng, d)
                    self.assertIn(body["stimulus"]["type"], ("table", "figure"), fn.__name__)
                    self.assertEqual(len({c["text"] for c in body["choices"]}), 4, fn.__name__)

    def test_graphs_and_tables_make_up_a_real_share_of_each_course(self):
        for exam, floor in (("apmacro", 0.15), ("apmicro", 0.13), ("apes", 0.14)):
            bundle = _bundle(exam)
            shown = sum((q.get("stimulus") or {}).get("type") in ("figure", "table") for q in bundle)
            self.assertGreater(shown / len(bundle), floor, exam)


class RobotTests(unittest.TestCase):
    def test_the_robot_follows_the_reference_sheet(self):
        run = csp_extra._run
        # facing right at (1, 0): forward twice, turn left (now up), forward once
        self.assertEqual(run(["F", "F", "L", "F"], 3, 4, set(), (1, 0), 1), ((0, 2), 0, 3, False))
        # a move off the grid, or into a blocked square, ends the program where the robot stands
        self.assertEqual(run(["F", "F", "F"], 3, 2, set(), (0, 0), 1), ((0, 1), 1, 1, True))
        self.assertEqual(run(["F", "R", "F"], 3, 3, {(0, 1)}, (0, 0), 1), ((0, 0), 1, 0, True))
        # REPEAT UNTIL (NOT CAN_MOVE(forward)) stops at the wall
        self.assertEqual(run([("UNTIL", ["F"])], 2, 5, set(), (0, 0), 1), ((0, 4), 1, 4, False))
        # IF (CAN_MOVE(left)) looks to the robot's own left
        self.assertEqual(run([("IFCAN", "left", ["L", "F"], ["R"])], 3, 3, set(), (1, 1), 1), ((0, 1), 0, 1, False))

    def test_every_robot_question_has_exactly_one_right_answer(self):
        rng = random.Random(21)
        for d in helpers.DIFFICULTIES:
            for _ in range(150):
                body = csp_extra.cp_robot_fix(rng, d)
                self.assertEqual(len({c["text"] for c in body["choices"]}), 4)
                grid = body["stimulus"]["text"].split("\n\n")[0]
                self.assertEqual(grid.count("░"), 1)
                self.assertEqual(sum(grid.count(a) for a in "▲▶▼◀"), 1)


class TwoAnswerAndReadingTests(unittest.TestCase):
    def test_two_answer_questions_name_a_pair_and_only_one_pair_is_right(self):
        rng = random.Random(5)
        for skill in ("csp_data", "csp_internet", "csp_safety"):
            fn = next(f for f in csp_gen.FAMILIES[skill]["easy"] if f.__name__.endswith("_two"))
            rows = {concept_gen.cap(r[0]): r for r in concept_gen.ROWS[skill]}
            for d in helpers.DIFFICULTIES:
                for _ in range(40):
                    body = fn(rng, d)
                    self.assertIn(csp_extra.SELECT_TWO, body["tags"])
                    self.assertNotIn("\n", body["prompt"])
                    lines = body["stimulus"]["text"].split("\n")
                    self.assertEqual(len(lines), 4)
                    true = []
                    for line in lines:
                        numeral, rest = line.split(". ", 1)
                        term, shown = rest.split(": ", 1)
                        row = rows[term]
                        self.assertNotIn("?.", shown)
                        if shown.rstrip(".") in {row[1].rstrip("."), row[2].rstrip("."), row[3].rstrip(".")}:
                            true.append(numeral)
                    right = next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])
                    self.assertEqual(right, " and ".join(true), body["prompt"])

    def test_reading_sets_are_complete_and_balanced(self):
        self.assertEqual([t for t, _, _ in csp_extra.READ], ["easy"] * 2 + ["medium"] * 2 + ["hard"] * 2)
        questions = [q for _, _, qs in csp_extra.READ for q in qs]
        for tier, stim, qs in csp_extra.READ:
            self.assertEqual(len(qs), 5)
            self.assertTrue(90 <= len(stim["text"].split()) <= 160, stim["title"])
            for prompt, right, wrong, why in qs:
                self.assertEqual(len({right, *wrong}), 4, prompt)
                for quoted in re.findall(r"“([^”]+)”", prompt + " " + why):
                    if len(quoted.split()) >= 3:
                        self.assertIn(quoted.rstrip(",.").lower(), stim["text"].lower(), stim["title"])
        longest = sum(len(q[1]) > max(map(len, q[2])) for q in questions) / len(questions)
        self.assertLess(longest, 0.33)

    def test_the_practice_test_has_the_exam_s_parts(self):
        import yaml
        spec = yaml.safe_load((ROOT / "content" / "exams" / "apcsp" / "exam.yaml").read_text())
        (module,) = spec["timed_test"]["modules"]
        self.assertEqual(module["sets"], [{"tag": "reading", "count": 1, "size": 5}])
        self.assertEqual(module["quotas"], [{"tag": "reasoning", "count": 12}, {"tag": "select-two", "count": 8}])
        bundle = _bundle("apcsp")
        self.assertGreater(sum("select-two" in q["tags"] for q in bundle), 60)
        sets = collections.Counter(t for q in bundle for t in q["tags"] if t.startswith("passage-set:"))
        self.assertEqual(sorted(sets.values()), [5] * 6)
        programs = sum((q.get("stimulus") or {}).get("type") == "code" for q in bundle)
        self.assertGreater(programs / len(bundle), 0.25)


class EuropeanHistoryTests(unittest.TestCase):
    def test_topics_have_dated_developments_and_each_has_a_passage(self):
        units = set()
        for skill, (unit, title, rows) in euro_gen.TOPICS.items():
            self.assertGreaterEqual(len(rows), 8, skill)
            self.assertGreaterEqual(len({e[5] for e in rows}), 2, skill)
            dated = [e for e in rows if e[1] and not any(ch.isdigit() for ch in e[0])]
            self.assertGreaterEqual(len(dated), 4, skill)
            for e in rows:
                if e[1]:
                    self.assertTrue(1400 <= e[1] <= 2010, e[0])
            self.assertIn(skill, euro_gen.SOURCES)
            units.add(unit)
        self.assertEqual(sorted(units), list(range(1, 10)))
        names = [e[0] for e in _euro_entries()]
        self.assertEqual(len(set(names)), len(names))

    def test_every_development_has_its_own_wrong_answers(self):
        entries = _euro_entries()
        self.assertEqual({e[0] for e in entries}, set(wrong_euro.WRONG))
        real = {e[i].rstrip(".").lower() for e in entries for i in FIELD.values()}
        for name, kinds in wrong_euro.WRONG.items():
            self.assertEqual(set(kinds), set(FIELD), name)
            for kind, options in kinds.items():
                self.assertEqual(len(set(options)), 3, f"{name}/{kind}")
                for option in options:
                    self.assertNotIn(option.rstrip(".").lower(), real, f"{name}/{kind}")

    def test_the_right_answer_is_not_usually_the_longest(self):
        rows = _euro_entries()
        for kind, i in FIELD.items():
            longest = sum(len(e[i].rstrip(".")) > max(map(len, wrong_euro.WRONG[e[0]][kind])) for e in rows)
            shortest = sum(len(e[i].rstrip(".")) < min(map(len, wrong_euro.WRONG[e[0]][kind])) for e in rows)
            self.assertLess(longest / len(rows), 0.33, kind)
            self.assertLess(shortest / len(rows), 0.33, kind)

    def test_source_questions_do_not_point_to_the_answer_by_length(self):
        items = []
        for fn in euro_gen.SOURCES.values():
            for cell in fn.__closure__:
                if isinstance(cell.cell_contents, dict):
                    items += [it for pool in cell.cell_contents.values() for it in pool]
        self.assertEqual(len(items), 30)
        longest = sum(len(it.right) > max(len(w) for w, _ in it.wrong) for it in items) / len(items)
        self.assertLess(longest, 0.33)


class LiteratureTests(unittest.TestCase):
    def test_three_poems_and_three_prose_passages_in_each_tier(self):
        count = collections.Counter((tier, kind) for tier, kind, _, _ in SETS)
        self.assertEqual(set(count.values()), {3})
        self.assertEqual(len(count), 6)

    def test_every_text_is_old_enough_to_be_in_the_public_domain(self):
        # United States, in 2026: first published in 1930 or earlier (checked against Duke's
        # and Cornell's pages; see tools/audit/extract_lit_texts.py). The titles carry the year.
        self.assertEqual(len(TEXTS), 18)
        for _, _, stim, _ in SETS:
            self.assertIn(stim["text"], TEXTS.values(), stim["title"])
        for _, _, stim, _ in list(SETS) + list(MORE_SETS):
            year = int(re.search(r"(\d{4})$", stim["title"]).group(1))
            self.assertLess(year, 1931, stim["title"])

    def test_sets_are_complete(self):
        for tier, kind, stim, questions in SETS:
            self.assertEqual(len(questions), 12, stim["title"])
            self.assertEqual(collections.Counter(q[0][:2] for q in questions), {k: 4 for k in KEYS[kind]})
            self.assertEqual(len({q[1] for q in questions}), 12, stim["title"])
            for _, prompt, right, wrong, why in questions:
                self.assertEqual(len({right, *(w for w, _ in wrong)}), 4, prompt)
                self.assertTrue(why.strip(), prompt)

    def test_quotations_come_from_the_text(self):
        for _, _, stim, questions in SETS:
            body = " ".join(stim["text"].lower().split())
            for _, prompt, _, _, why in questions:
                for quoted in re.findall(r"“([^”]+)”", prompt + " " + why):
                    part = " ".join(quoted.replace(" / ", " ").split()).rstrip(",.;:").lower()
                    if len(part.split()) >= 3 and "…" not in part and part not in OWN_WORDS:
                        self.assertIn(part, body, f"{stim['title']}: {quoted}")

    def test_length_does_not_point_to_the_answer(self):
        questions = [(len(q[2]), [len(w) for w, _ in q[3]]) for _, _, _, qs in SETS for q in qs]
        longest = sum(right > max(wrong) for right, wrong in questions) / len(questions)
        shortest = sum(right < min(wrong) for right, wrong in questions) / len(questions)
        self.assertLess(longest, 0.33)
        self.assertLess(shortest, 0.33)

    def test_the_bundle_keeps_each_text_together_and_uses_every_question_once(self):
        reading = [q for q in _bundle("aplit") if q["question_type"] == "passage_reading"]
        sets = collections.Counter()
        for q in reading:
            tags = [t for t in q["tags"] if t.startswith(lit_gen.SET_TAG)]
            self.assertEqual(len(tags), 1, q["question_id"])
            sets.update(tags)
        self.assertEqual(len(sets), 42 + len(LATEST_SETS))      # 18 texts in the lessons, the others in the bank
        extra = topics_aplit.MORE                       # two more questions on each text of the first two lists
        self.assertEqual(sets, {f"{lit_gen.SET_TAG}lit-{n}": 12 + len(extra.get(n, ())) for n in range(1, 43 + len(LATEST_SETS))})
        prompts = collections.Counter((q["stimulus"]["title"], q["prompt"]) for q in reading)
        written = [(stim["title"], q[1]) for _, _, stim, qs in list(SETS) + list(MORE_SETS) + list(LATEST_SETS) for q in qs]
        written += [(lit_gen.SETS[n - 1][2]["title"], q[1]) for n, qs in extra.items() for q in qs]
        self.assertEqual(sorted(prompts), sorted(written))
        self.assertEqual(set(prompts.values()), {1})
        by_lesson = collections.defaultdict(list)
        for q in reading:
            if q["question_id"].startswith(q["lesson_id"] + "-q"):      # a lesson's own questions, not the bank's
                by_lesson[q["lesson_id"]].append(q)
        self.assertEqual(len(by_lesson), 18)        # six reading topics, three tiers each
        for lesson, questions in by_lesson.items():
            questions.sort(key=lambda q: q["question_id"])
            titles = [q["stimulus"]["title"] for q in questions]
            runs = [t for i, t in enumerate(titles) if i == 0 or titles[i - 1] != t]
            self.assertEqual(len(runs), 3, lesson)
            self.assertEqual(len(questions), 12, lesson)

    def test_the_practice_test_asks_for_the_exam_s_mix_of_texts(self):
        import yaml
        for exam, want in (("aplit", [("poetry", 1, 11), ("prose", 1, 11), ("poetry", 1, 11), ("prose", 1, 11),
                                      (None, 1, 11)]),
                           ("aplang", [("reading-earlier", 1, 12), ("reading-later", 1, 12), ("writing-draft", 2, 8),
                                       ("writing-draft", 1, 5)])):
            spec = yaml.safe_load((ROOT / "content" / "exams" / exam / "exam.yaml").read_text())
            (module,) = spec["timed_test"]["modules"]
            rules = [(r.get("tag"), r["count"], r["size"]) for r in module["sets"]]
            self.assertEqual(rules, want, exam)
            self.assertEqual(sum(c * s for _, c, s in rules), module["count"], exam)
            tags = collections.Counter(t for q in _bundle(exam) for t in set(q["tags"]))
            for tag, count, size in rules:
                if tag:
                    self.assertGreaterEqual(tags[tag], 3 * count * size, (exam, tag))


class BundleTests(unittest.TestCase):
    def test_wrong_statements_are_rarely_another_questions_answer(self):
        from tests.test_wrong_answers import _borrowed_statements
        self.assertLess(_borrowed_statements("apeuro"), 0.15)
        for exam in ("apes", "apmacro", "apmicro", "apcsp", "aplit"):
            self.assertLess(_borrowed_statements(exam), 0.50, exam)

    def test_every_new_exam_is_in_the_catalog(self):
        catalog = json.loads((ASSETS / "exams.json").read_text())
        ids = [e["id"] for e in catalog["exams"]]
        self.assertEqual(sorted(ids), sorted(catalog["enabled"]))
        for exam in ("psat89", *NEW):
            self.assertIn(exam, ids)


if __name__ == "__main__":
    unittest.main()


class DeterminismTests(unittest.TestCase):
    """Content must not depend on Python's per-run string hashing (a set's
    order does), or two builds of the same commit would differ."""

    SCRIPT = (
        "import hashlib, json, random, sys\n"
        "sys.path.insert(0, 'tools')\n"
        "import generate_content as g\n"
        "h = hashlib.sha256()\n"
        "for skill, tiers in sorted(g.load_families().items()):\n"
        "    for d in ('easy', 'medium', 'hard'):\n"
        "        for i, fn in enumerate(tiers.get(d, [])):\n"
        "            rng = random.Random(f'{skill}/{d}/{i}')\n"
        "            for _ in range(4):\n"
        "                h.update(json.dumps(fn(rng, d), sort_keys=True, default=str).encode())\n"
        "print(h.hexdigest())\n")

    def test_two_runs_with_different_hash_seeds_agree(self):
        import os
        import subprocess
        out = []
        for seed in ("1", "2"):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            run = subprocess.run([sys.executable, "-c", self.SCRIPT], cwd=ROOT, env=env, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr[-800:])
            out.append(run.stdout.strip())
        self.assertEqual(out[0], out[1])
