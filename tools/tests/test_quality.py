"""Question-quality guards: tiers that really differ, one defensible answer,
and no cue that lets a test-taker beat chance without knowing the material.

Generator-level tests draw from the families; bundle-level tests read the
built ``assets/content`` bundles through ``tools/audit/quality_report.py``.
"""
from __future__ import annotations

import random
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "audit"))

from content_gen import (apush_gen, bio_gen, concept_gen, exam_plans, gov_gen, hug_gen, math_act,  # noqa: E402
                         math_extra, math_gen, psych_gen, registry, rw_concision, rw_gen, stats_gen,
                         util, world_gen)
import quality_report  # noqa: E402


def right(body):
    return next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])


def texts(body):
    return [c["text"] for c in body["choices"]]


class ConcisionTierTests(unittest.TestCase):
    def setUp(self):
        self.items = rw_gen.pool_concision(random.Random(5))
        self.tiers = [self.items[0:16], self.items[16:32], self.items[32:48]]

    def test_three_tiers_of_sixteen_with_distinct_choices(self):
        self.assertEqual(len(self.items), 48)
        for body in self.items:
            self.assertEqual(len(set(texts(body))), 4, body["prompt"])

    def test_medium_and_hard_show_the_original_and_never_offer_it(self):
        for tier, source in zip(self.tiers[1:], (rw_concision.MEDIUM, rw_concision.HARD)):
            for body, item in zip(tier, source):
                self.assertIn(item[0], body["prompt"])
                self.assertNotIn(item[0], texts(body))
                self.assertEqual(right(body), item[1])

    def test_the_best_revision_keeps_every_fact_so_it_is_not_always_shortest(self):
        for tier in self.tiers[1:]:
            shortest = sum(len(right(b)) == min(len(t) for t in texts(b)) for b in tier)
            self.assertGreaterEqual(shortest, 3)      # "never the shortest" must not work either
            self.assertLessEqual(shortest, 9)

    def test_hard_items_hide_the_padding_in_similar_length_choices(self):
        def spread(tier):
            return sum(max(map(len, texts(b))) / len(right(b)) for b in tier) / len(tier)
        self.assertLess(spread(self.tiers[2]), spread(self.tiers[0]))

    def test_a_cut_choice_is_shorter_than_the_best_revision(self):
        for item in rw_concision.MEDIUM + rw_concision.HARD:
            original, best, cut, wordy = item
            self.assertLess(len(cut), len(best), original)
            self.assertLess(len(best), len(original), original)
            for revision, _ in wordy:
                self.assertGreater(len(revision), len(best), revision)


class TransitionTierTests(unittest.TestCase):
    def names(self, tier):
        return {registry.family_name(fn) for fn in rw_gen.FAMILIES["transitions"][tier]}

    def test_each_tier_has_forms_of_its_own(self):
        easy, medium, hard = (self.names(t) for t in registry.DIFFICULTIES)
        self.assertLessEqual({"trans_blank", "trans_sentence_options"}, easy - medium - hard)
        self.assertIn("trans_nuanced", hard - easy - medium)
        self.assertLessEqual({"trans_delete", "trans_paragraph"}, medium - easy)

    def test_nuanced_items_name_a_link_for_every_choice(self):
        for before, after, word, wrong in rw_gen._TRANS_NUANCED:
            self.assertGreaterEqual(len(wrong), 3, before)           # three of them are drawn for each question
            self.assertEqual(len(set(wrong)), len(wrong), before)
            self.assertNotIn(word, wrong)
            for w in [word] + wrong:
                self.assertIn(w, rw_gen._TRANS_SIGNALS, w)
            # no wrong choice may signal the same link as the right one
            self.assertNotIn(rw_gen._TRANS_SIGNALS[word], {rw_gen._TRANS_SIGNALS[w] for w in wrong}, before)

    def test_no_filler_sentence_is_bolted_onto_an_item(self):
        rng = random.Random(2)
        for fn in rw_gen.FAMILIES["transitions"]["hard"] + rw_gen.FAMILIES["modifiers"]["easy"]:
            for _ in range(40):
                prompt = registry.run_family(fn, rng, "hard")["prompt"]
                self.assertNotRegex(prompt, r"Few visitors|The numbers tell the story|The paradox is real|"
                                            r"The details are worth knowing")

    def test_delete_is_not_right_half_the_time(self):
        rng = random.Random(4)
        bodies = [registry.run_family(rw_gen.trans_delete, rng, "medium") for _ in range(400)]
        share = sum(right(b) == rw_gen._DELETE_TEXT for b in bodies) / len(bodies)
        self.assertTrue(0.25 <= share <= 0.45, share)


class PronounContrastTests(unittest.TestCase):
    def test_group_and_indefinite_items_are_not_always_singular(self):
        from content_gen import rw_extra
        for fn in (rw_extra.pa_collective, rw_extra.pa_indefinite):
            rng = random.Random(6)
            answers = [right(registry.run_family(fn, rng, d)) for d in registry.DIFFICULTIES for _ in range(100)]
            plural = sum(a in ("their", "they") for a in answers) / len(answers)
            self.assertTrue(0.2 <= plural <= 0.5, (fn.__name__, plural))


class NumericRankTests(unittest.TestCase):
    """With plain-number choices, the right answer should be the largest (and
    the smallest) about as often as chance."""

    def rank_shares(self, modules, options):
        util.set_option_count(options)
        try:
            low = high = n = 0
            for mod in modules:
                for by in mod.FAMILIES.values():
                    for d in registry.DIFFICULTIES:
                        for fn in by[d]:
                            rng = random.Random(11)
                            for _ in range(12):
                                body = registry.run_family(fn, rng, d)
                                ts = texts(body) if body.get("choices") else []
                                if len(ts) != options or not all(quality_report.PLAIN_NUMBER.match(t) for t in ts):
                                    continue
                                vals = sorted(quality_report._number(t) for t in ts)
                                if len(set(vals)) < options:
                                    continue
                                r = vals.index(quality_report._number(right(body)))
                                n += 1
                                low += r == 0
                                high += r == options - 1
            return low / n, high / n, n
        finally:
            util.set_option_count(4)

    def test_four_choices(self):
        low, high, n = self.rank_shares((math_gen, math_extra), 4)
        self.assertGreater(n, 2000)
        self.assertTrue(0.15 <= low <= 0.33, low)
        self.assertTrue(0.15 <= high <= 0.33, high)

    def test_five_choices(self):
        low, high, n = self.rank_shares((math_gen, math_extra, math_act), 5)
        self.assertGreater(n, 3000)
        self.assertTrue(0.11 <= low <= 0.28, low)
        self.assertTrue(0.11 <= high <= 0.28, high)

    def test_invented_values_stay_in_kind(self):
        rng = random.Random(1)
        self.assertTrue(all(isinstance(v, int) and v > 0
                            for v in math_gen._near_values(rng, 12, {6, 10, 14, 24}, 2, below=True)))
        self.assertTrue(all(0 < v < 1 for v in math_gen._near_values(rng, 0.25, {0.5, 0.75, 0.1}, 2, below=False)))
        self.assertEqual(math_gen._near_values(rng, 1, {2, 3, 4}, 3, below=True), [])     # nothing positive below 1

    def test_only_single_value_questions_are_rebuilt(self):
        ok = "A tank holds 40 liters. How many liters remain after 12 are used?"
        self.assertTrue(math_gen._SINGLE_VALUE.search(ok) and not math_gen._MANY_VALUES.search(ok))
        for risky in ("Which of the following could be the value of x?", "What is a possible value of x?",
                      "What is the least number of boxes needed?", "About how many people attended?",
                      "What value of x is NOT a solution?"):
            self.assertTrue(not math_gen._SINGLE_VALUE.search(risky) or math_gen._MANY_VALUES.search(risky), risky)


class ConceptTierTests(unittest.TestCase):
    MODULES = (psych_gen, hug_gen, gov_gen, bio_gen)

    def test_tiers_ask_different_kinds_of_question(self):
        for mod in self.MODULES:
            for skill, by in mod.FAMILIES.items():
                names = {d: {registry.family_name(fn).rsplit("_", 1)[-1] for fn in by[d]} for d in registry.DIFFICULTIES}
                self.assertLessEqual({"define", "meaning"}, names["easy"] - names["hard"], skill)
                self.assertIn("pair", names["hard"] - names["easy"] - names["medium"], skill)

    def test_overlapping_concepts_are_never_offered_against_each_other(self):
        for mod in self.MODULES:
            for skill, spec in mod.OVERLAPS.items():
                rows = concept_gen.ROWS[skill]
                pairs = concept_gen.parse_overlap(spec, rows)
                label = {}
                for r in rows:
                    for field in (0, 1, 2, 3):
                        label[concept_gen.cap(r[field])] = r[0]
                        label[r[field]] = r[0]
                rng = random.Random(9)
                for d in registry.DIFFICULTIES:
                    for fn in mod.FAMILIES[skill][d]:
                        if not re.search(r"_(define|meaning|apply|example|principle)$", registry.family_name(fn)):
                            continue
                        for _ in range(60):
                            body = registry.run_family(fn, rng, d)
                            answer = label.get(right(body))
                            for t in texts(body):
                                other = label.get(t)
                                if answer and other and other != answer:
                                    self.assertNotIn(frozenset((answer, other)), pairs,
                                                     f"{skill}: {answer} offered against {other}")

    def test_statistics_tables_declare_their_overlaps(self):
        rng = random.Random(3)
        rows = concept_gen.ROWS["stat_experiments"]
        term = {concept_gen.cap(r[0]) for r in rows}
        for fn in stats_gen.FAMILIES["stat_experiments"]["easy"]:
            for _ in range(80):
                body = registry.run_family(fn, rng, "easy")
                if right(body) == "Experiment":
                    self.assertFalse({"Random assignment", "Control group"} & set(texts(body)) & term)


class ChronologyTierTests(unittest.TestCase):
    def gaps(self, fn, tier, n=120):
        rng = random.Random(8)
        out = []
        for _ in range(n):
            body = registry.run_family(fn, rng, tier)
            years = [int(y) for y in re.findall(r", (\d{3,4})(?:;|\.)", body["explanation"])]
            if len(years) == 4:
                latest = "latest" in body["prompt"]
                out.append(years[-1] - years[-2] if latest else years[1] - years[0])
        return sum(out) / len(out)

    def test_easy_answers_stand_clear_and_medium_answers_have_a_close_rival(self):
        for table, name in ((apush_gen.FAMILIES, "us_chronology"), (world_gen.FAMILIES, "wh_chronology")):
            wider = topics = 0
            for skill, by in table.items():
                fn = next((f for f in by["easy"] if registry.family_name(f) == name), None)
                if fn is None:
                    continue
                topics += 1
                wider += self.gaps(fn, "easy") > self.gaps(fn, "medium") * 1.25
            # a topic with only four or five dated developments has nothing to choose among
            self.assertGreaterEqual(topics, 10, name)
            self.assertGreaterEqual(wider / topics, 0.75, name)


class BundleTellTests(unittest.TestCase):
    """Whole-exam rates in the shipped bundles."""

    @classmethod
    def setUpClass(cls):
        cls.tells = {exam: quality_report.tells(exam) for exam in quality_report.exams()}

    def test_answer_position_is_balanced(self):
        for exam in quality_report.exams():
            m = quality_report.measure(exam)
            # the ACT mixes four- and five-choice sections, so judge its first four slots together
            slots = m["position"][:4]
            self.assertLess(max(slots) - min(slots), 0.07, (exam, slots))

    def test_length_is_not_a_cue_across_an_exam(self):
        for exam, t in self.tells.items():
            whole = t["*"]
            self.assertLess(whole["longest"], whole["chance"] + 0.08, exam)
            self.assertLess(whole["shortest"], whole["chance"] + 0.08, exam)

    def test_numeric_rank_is_not_a_cue_across_an_exam(self):
        for exam, t in self.tells.items():
            whole = t["*"]
            if whole["low"] is None or whole["numeric"] < 300:
                continue
            for end in ("low", "high"):
                self.assertTrue(abs(whole[end] - whole["num_chance"]) < 0.12, (exam, end, whole[end]))

    def test_no_catch_all_choice_is_always_or_never_right(self):
        for exam, t in self.tells.items():
            for skill, row in t.items():
                if skill == "*" or row["catch_right"] is None or row["catch_shown"] < 40:
                    continue
                self.assertTrue(0.08 <= row["catch_right"] <= 0.6, (exam, skill, row["catch_right"]))

    def test_tiers_use_mostly_their_own_question_forms(self):
        for exam in quality_report.exams():
            m = quality_report.measure(exam)
            own = [sum(o.values()) / len(o) for _, o in m["tiers"]]
            # The PSAT 8/9 builds each tier from two neighboring levels on
            # purpose (exam_plans.tier_levels), so its tiers overlap by design.
            floor = 0.45 if exam_plans.PLANS[exam].tier_levels else 0.7
            self.assertGreater(sum(own) / len(own), floor, exam)


if __name__ == "__main__":
    unittest.main()


class ReadingPassageTests(unittest.TestCase):
    SKILLS = ("main_idea", "inference", "structure", "wic", "evidence")

    def test_every_passage_is_used_once_per_skill(self):
        from content_gen import passages
        items = list(range(len(passages.PASSAGES)))[::-1]          # stand-ins, hardest first
        for per_lesson in ([14, 14, 14], [20, 20, 20]):
            stack, bank = passages.split_reading(items, per_lesson)
            used = stack + [x for tier in bank.values() for x in tier]
            self.assertEqual(sorted(used), sorted(items))
            self.assertEqual(len(stack), sum(per_lesson))
            # popped from the end, the easy lesson comes first and stays inside the easiest band
            easy = stack[::-1][:per_lesson[0]]
            self.assertLessEqual(max(easy), len(items) // 3 - 1)
            hard = stack[::-1][-per_lesson[2]:]
            self.assertGreaterEqual(min(hard), 2 * (len(items) // 3))

    def test_new_passages_have_five_sound_questions(self):
        from content_gen import passages_new
        self.assertEqual(len(passages_new.PASSAGES4), 15)
        longest = total = 0
        for p in passages_new.PASSAGES4:
            self.assertTrue(90 <= len(p["text"].split()) <= 230, p["id"])
            for skill in self.SKILLS:
                prompt, options, correct, notes, why = p[skill]
                self.assertEqual(len(set(options)), 4, (p["id"], skill))
                self.assertEqual(len(notes), 4)
                self.assertTrue(notes[correct].startswith("Correct."))
                lens = [len(o) for o in options]
                total += 1
                longest += lens[correct] == max(lens)
                self.assertLess(lens[correct], 1.3 * max(l for i, l in enumerate(lens) if i != correct),
                                (p["id"], skill))
        self.assertLess(longest / total, 0.45)

    def test_new_passages_do_not_close_on_stock_phrasing(self):
        from content_gen import passages_new
        stock = re.compile(r"tapestry|testament to|delve|quietly|a reminder that|in other words|more than just|"
                           r"not just|ultimately|remarkabl|fascinating|whisper|symphony", re.I)
        for p in passages_new.PASSAGES4:
            self.assertIsNone(stock.search(p["text"]), p["id"])

    def test_a_solvent_is_never_offered_as_its_own_solute(self):
        from content_gen import chem_gen
        rng = random.Random(5)
        for _ in range(200):
            body = registry.run_family(chem_gen.gs_solubility, rng, "medium")
            self.assertNotEqual(right(body), "C₆H₁₄")


class HistorySourceTests(unittest.TestCase):
    def test_every_world_history_topic_has_a_source_passage(self):
        self.assertEqual([s for s in world_gen.FAMILIES if s not in world_gen.SOURCES], [])
        for skill, fn in world_gen.SOURCES.items():
            for d in registry.DIFFICULTIES:
                body = registry.run_family(fn, random.Random(1), d)
                self.assertEqual(len(set(texts(body))), 4, (skill, d))

    def test_us_history_periods_with_a_second_passage(self):
        for period in (1, 5, 7, 9):
            pools = apush_gen.SOURCES[period]
            self.assertEqual({d: len(v) for d, v in pools.items()}, {"easy": 2, "medium": 2, "hard": 4})
            passages = {str(it.stim) for d in pools for it in pools[d]}
            self.assertEqual(len(passages), 2, period)
            for d in pools:
                for it in pools[d]:
                    self.assertEqual(len({it.right} | {w for w, _ in it.wrong}), 4, it.prompt)


class PhysicsTidyNumberTests(unittest.TestCase):
    def test_the_right_answer_is_not_reliably_the_shortest(self):
        from content_gen import physics_gen
        rng = random.Random(12)
        shortest = n = 0
        for by in physics_gen.FAMILIES.values():
            for d in registry.DIFFICULTIES:
                for fn in by[d]:
                    for _ in range(6):
                        body = registry.run_family(fn, rng, d)
                        lens = [len(t) for t in texts(body)]
                        n += 1
                        shortest += (len(right(body)) == min(lens)) / lens.count(min(lens))
        self.assertLess(shortest / n, 0.36)


class SynthesisLengthTests(unittest.TestCase):
    """The sentence that meets the goal must not be given away by its length."""

    def test_right_sentence_is_not_usually_the_longest(self):
        from content_gen.rw_synthesis import SYNTHESIS as items
        longest = sum(len(c) >= max(len(w) for w, _ in ws) for _, _, _, c, ws in items)
        shortest = sum(len(c) <= min(len(w) for w, _ in ws) for _, _, _, c, ws in items)
        self.assertLess(longest / len(items), 0.36)
        self.assertLess(shortest / len(items), 0.40)

    def test_hard_tier_is_not_all_longest(self):
        from content_gen.rw_synthesis import SYNTHESIS
        dense = sorted(SYNTHESIS,
                       key=lambda it: len(it[3]) + sum(len(n) for n in it[1]))[-11:]
        longest = sum(len(c) >= max(len(w) for w, _ in ws) for _, _, _, c, ws in dense)
        self.assertLess(longest, 6)
