"""The length of an option must not give the answer away inside any one question family.

An average over an exam or a skill hides a family: before this test, "its" beside "it's /
their / they're" was strictly the shortest option in 73% of one family's questions while
the whole SAT stood at 27%. The rule (docs/question-rules.md, section 3) is that the right
answer is the shortest option, and the longest, in at most a third of the questions.

Two levels: draws from every Reading & Writing family (enough of them to measure each
tier), and the shipped bundles for every family of every exam. The second half of the file
works the changed families' answers out again from what the question shows.
"""
from __future__ import annotations

import collections
import json
import math
import random
import re
import sys
import unittest
import zlib
from fractions import Fraction

from tools.tests import helpers

sys.path.insert(0, str(helpers.ROOT / "tools" / "audit"))
import quality_report  # noqa: E402
from content_gen import gaps_gen, registry, rw_act, rw_concision, rw_extra, rw_gen  # noqa: E402

TIER_CAP = 0.40
FAMILY_CAP = 0.34          # a third, with the sampling error of 1,350 draws
# Families where the tested idea itself is brevity, with the reason each is allowed more.
DRAW_EXCEPTIONS = {
    "ui_wordy": (0.38, "asks for the direct word instead of a padded phrase; 2 of its 15 sentences have no shorter "
                       "wrong word that could be offered"),
}
# In the bundles a family may have only 25 questions, so the limit carries 2.5 standard errors.
# Reading & Writing families are held to a third, the families of other modules to 0.40, and
# these three are above even that. Each is a real cue that is still to be fixed, held here so
# that it cannot grow.
BUNDLE_CAP, OTHER_CAP = 0.33, 0.40
BUNDLE_EXCEPTIONS = {
    "tr_identity": 0.75,                               # the simplified expression is the shortest one
    "us_sources": 0.70, "wh_sources": 0.75,            # hand-written source questions: the key was written fullest
}


def right(body):
    return next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])


def wrong(body):
    return [c["text"] for c in body["choices"] if c["id"] != body["correct_choice"]]


def draws(fn, tier, n, seed=None):
    rng = random.Random(zlib.crc32(f"{fn.__name__}/{tier}".encode()) if seed is None else seed)
    return [registry.run_family(fn, rng, tier) for _ in range(n)]


def rates(bodies):
    short = sum(len(right(b)) < min(map(len, wrong(b))) for b in bodies)
    long = sum(len(right(b)) > max(map(len, wrong(b))) for b in bodies)
    return short / len(bodies), long / len(bodies)


class ByLengthTests(unittest.TestCase):
    POOL = [("a", "1"), ("bb", "2"), ("ccc", "3"), ("fffffff", "4"), ("gggggggg", "5"), ("hhhhhhhhh", "6")]

    def test_right_answer_is_shortest_and_longest_about_a_quarter_of_the_time(self):
        rng = random.Random(1)
        count = collections.Counter()
        for _ in range(4000):
            lens = [len(t) for t, _ in rw_gen.by_length(rng, "xxxxx", [], self.POOL, n=3)]
            count["shortest" if min(lens) > 5 else "longest" if max(lens) < 5 else "neither"] += 1
        self.assertAlmostEqual(count["shortest"] / 4000, 0.25, delta=0.03)
        self.assertAlmostEqual(count["longest"] / 4000, 0.25, delta=0.03)

    def test_the_tested_trap_is_always_offered_and_two_wordings_of_one_idea_never_meet(self):
        rng = random.Random(2)
        pool = [("one", "w", "x"), ("one, said at length", "w", "x"), ("two", "w"), ("three", "w"), ("right", "w")]
        for _ in range(300):
            texts = [t for t, _ in rw_gen.by_length(rng, "right", [("trap", "w")], pool, n=3)]
            self.assertIn("trap", texts)
            self.assertEqual(len(set(texts)), 3)
            self.assertNotIn("right", texts)
            self.assertFalse({"one", "one, said at length"} <= set(texts))


class FamilyDrawTests(unittest.TestCase):
    def test_every_reading_and_writing_family(self):
        for mod in (rw_gen, rw_extra, rw_act):
            for skill, by in mod.FAMILIES.items():
                seen = collections.defaultdict(list)
                for tier in registry.DIFFICULTIES:
                    for fn in dict.fromkeys(by[tier]):
                        bodies = draws(fn, tier, 450)
                        seen[fn.__name__] += bodies
                        for end, share in zip(("shortest", "longest"), rates(bodies)):
                            self.assertLessEqual(share, TIER_CAP, f"{skill}/{tier}/{fn.__name__}: right answer {end} "
                                                                  f"in {share:.0%}")
                for name, bodies in seen.items():
                    cap = DRAW_EXCEPTIONS.get(name, (FAMILY_CAP, ""))[0]
                    for end, share in zip(("shortest", "longest"), rates(bodies)):
                        self.assertLessEqual(share, cap, f"{skill}/{name}: right answer {end} in {share:.0%}")

    def test_rational_expressions(self):
        for tier in registry.DIFFICULTIES:
            for share in rates(draws(gaps_gen.ne_expressions, tier, 400)):
                self.assertLessEqual(share, FAMILY_CAP, tier)

    def test_concision_pool(self):
        items = rw_gen.pool_concision(random.Random(3))
        for tier in (items[:16], items[16:32], items[32:]):
            self.assertLessEqual(rates(tier)[0], TIER_CAP)

    def test_its_and_their_are_right_about_equally_often(self):
        for fn in (rw_extra.pa_possessive, rw_extra.pa_indefinite, rw_extra.pa_whole_sentence, rw_extra.pa_passage):
            singular = plural = 0
            for tier in registry.DIFFICULTIES:
                for b in draws(fn, tier, 200):
                    words = set(re.findall(r"[a-z']+", right(b).lower()))
                    singular += bool(words & {"its", "it"})
                    plural += bool(words & {"their", "they"})
            self.assertTrue(0.35 <= plural / (singular + plural) <= 0.65, (fn.__name__, singular, plural))


class BundleFamilyTests(unittest.TestCase):
    def test_every_family_of_every_exam(self):
        conventions = {fn.__name__ for mod in (rw_gen, rw_extra, rw_act) for by in mod.FAMILIES.values()
                       for fns in by.values() for fn in fns} | {"[concision]", "ne_expressions"}
        for exam in quality_report.exams():
            for fam, t in quality_report.family_tells(exam).items():
                cap = BUNDLE_CAP if fam in conventions else OTHER_CAP
                limit = max(cap + 2.5 * math.sqrt(0.25 * 0.75 / t["n"]), BUNDLE_EXCEPTIONS.get(fam, 0))
                for end in ("shortest", "longest"):
                    self.assertLessEqual(t[end], limit, f"{exam}/{fam} (n={t['n']}): right answer {end} in {t[end]:.0%}")

    def test_no_change_is_weighed_as_the_wording_it_keeps(self):
        q = {"prompt": "The crew [checked] the radio.\n\nPick one.", "tags": ["act-no-change", "family:x"], "skill": "s",
             "correct_choice": "A", "choices": [{"id": "A", "text": "NO CHANGE"}, {"id": "B", "text": "had checked"}]}
        self.assertEqual(quality_report.option_texts(q), {"A": "checked", "B": "had checked"})
        self.assertEqual(quality_report.length_tells([q])["x"]["shortest"], 1.0)


# --------------------------------------------------------------------------------------- #
# The answers, worked out again
# --------------------------------------------------------------------------------------- #
SINGULAR, PLURAL = {"is", "was", "has"}, {"are", "were", "have"}


def verb_number(verb):
    """'s', 'p' or None (not a finite verb, or a past form that has no number)."""
    first = verb.split()[0]
    if first in SINGULAR:
        return "s"
    if first in PLURAL:
        return "p"
    if first in ("to", "being", "having") or first.endswith("ing"):
        return None
    if first == "that":
        return verb_number(verb[5:])
    if (first.endswith("ed") and first != "need") or first in ("spoke", "met"):
        return None
    return "s" if first.endswith("s") else "p"


def verb_time(verb):
    """'since' (has done), 'past' (was, was doing) or 'now'."""
    first = verb.split()[0]
    return "since" if first in ("has", "have") else "past" if first in ("was", "were") else "now"


def sentence_time(prompt):
    """The time that the words of the sentence name, or None."""
    text = prompt.split("\n\n")[0]
    if re.search(r" since (?!2019 [a-z])", text):
        return "since"
    if re.search(r"\b(In 1995|Last summer|A decade ago|Thirty years ago|In my grandmother's day|In those days|At that time|During the tour|"
                 r"the 1995 survey|visited last May)\b", text):
        return "past"
    if re.search(r"\b(These days|Nowadays|Today|Even today|As things stand today)\b", text):
        return "now"
    return None


class AgreementTests(unittest.TestCase):
    BLANK = [rw_gen.sva_of_phrase, rw_gen.sva_compound, rw_gen.sva_indefinite, rw_gen.sva_inverted, rw_gen.sva_passage,
             rw_gen.sva_collective, rw_gen.sva_quantity, rw_gen.sva_gerund, rw_gen.sva_either_or, rw_gen.sva_relative]

    def test_every_finite_wrong_verb_has_the_other_number(self):
        for fn in self.BLANK:
            for tier in registry.DIFFICULTIES:
                for b in draws(fn, tier, 150):
                    key = verb_number(right(b))
                    self.assertIsNotNone(key, (fn.__name__, right(b)))
                    for w in wrong(b):
                        if verb_number(w) == key and not w.startswith("that "):
                            # the number is right, so a time in the sentence must rule the form out
                            self.assertNotEqual(verb_time(w), sentence_time(b["prompt"]), (fn.__name__, b["prompt"], w))
                    if sentence_time(b["prompt"]):
                        self.assertEqual(verb_time(right(b)), sentence_time(b["prompt"]), b["prompt"])

    def test_the_number_of_the_subject_is_read_correctly(self):
        """A few subjects whose number can be told from the words alone."""
        rule = [(r"^(?:[\w ]+, )?(Each|Every one|One|Just one|Only one|Not one) of the |^(?:[\w ]+, )?(Everyone |The number of )", "s"),
                (r"^(?:[\w ]+, )?(Several|Both|Many|Few|A few|Quite a few|Most) of the |^(?:[\w ]+, )?A (number|majority) of the ", "p")]
        rule = [(re.compile(pat, re.I), n) for pat, n in rule]
        for tier in registry.DIFFICULTIES:
            for b in draws(rw_gen.sva_indefinite, tier, 200):
                want = next(n for pat, n in rule if re.search(pat, b["prompt"]))
                self.assertEqual(verb_number(right(b)), want, b["prompt"])
            for b in draws(rw_gen.sva_either_or, tier, 200) + draws(rw_gen.sva_compound, tier, 200):
                text = re.sub(r"^(These days|Nowadays|In 1995|Last summer|A decade ago), ", "", b["prompt"].split("___")[0])
                m = re.search(r"(?: and | or | nor | but also )the ([a-z ]+?)(?:,.*)? $", text)
                if " and " in text:
                    want = "p"
                elif re.search(r", (as well as|together with) ", text):
                    want = "p" if text.split(",")[0].endswith("s") else "s"
                else:
                    want = "p" if m.group(1).endswith("s") else "s"
                self.assertEqual(verb_number(right(b)), want, b["prompt"])

    def test_disputed_agreement_is_not_asked(self):
        """See docs/fact-checks/v320-grammar.md: careful writers use either verb in these."""
        disputed = re.compile(r"\b(Neither|Either|None|More than one) of the\b|\b(?<!only )one of the \w+ (who|that) ___", re.I)
        for fn in self.BLANK + [rw_extra.pa_indefinite]:
            for tier in registry.DIFFICULTIES:
                for b in draws(fn, tier, 150):
                    self.assertNotRegex(b["prompt"], disputed)


class PronounTests(unittest.TestCase):
    def test_vague_reference_cannot_be_picked_by_its_shape(self):
        forms = collections.Counter()
        for tier in ("medium", "hard"):
            for b in draws(rw_gen.pron_vague, tier, 300):
                key = right(b)
                if re.match(r"the (old |new )?\w+$", key):
                    forms["which of two"] += 1        # both things are offered, and the last sentence decides
                    self.assertEqual(sum(w.startswith("the ") for w in wrong(b)), 1, (key, wrong(b)))
                    self.assertGreaterEqual(b["prompt"].lower().count(key.split()[-1]), 1)
                else:                                 # the noun phrase and the full clause are both offered; the mark decides
                    clause = bool(re.match(r"(this|these) ", key))
                    forms["clause" if clause else "phrase"] += 1
                    self.assertIn("; ___" if clause else ", ___", b["prompt"])
                    self.assertEqual(sum(" that " in w for w in wrong(b)), int(clause), (key, wrong(b)))
        self.assertEqual(len(forms), 3)
        self.assertLess(max(forms.values()) / sum(forms.values()), 0.6)

    def test_point_of_view_items_offer_no_second_right_pronoun(self):
        for tier in registry.DIFFICULTIES:
            for b in draws(rw_gen.pron_shift, tier, 300):
                opts = set(wrong(b)) | {right(b)}
                self.assertFalse({"he or she", "they"} <= opts, opts)
                if right(b) in ("we", "they", "he or she"):
                    self.assertNotIn("one", opts)


class PunctuationTests(unittest.TestCase):
    def test_an_interrupting_list_is_never_offered_between_commas(self):
        """Many guides call that weaker, not wrong."""
        whole = re.compile(r" — [^—(]+ — | \([^—(]+\) ")
        for fn in (rw_gen.punct_dash_paren, rw_gen.punct_paired, rw_gen.punct_nonrestrictive):
            for tier in ("medium", "hard"):
                for b in draws(fn, tier, 300):
                    text = b["prompt"].split("\n\n")[0]
                    done = {o: text.replace("___", o) for o in [right(b), *wrong(b)]}
                    if fn is rw_gen.punct_dash_paren:
                        self.assertRegex(done[right(b)], whole)
                        self.assertNotRegex(text, r"^[A-Za-z ]+, |, ___")      # no comma opens or closes the list
                    for w in wrong(b):
                        self.assertNotRegex(done[w], whole)
                        first = re.sub(r", (or so|as the|according to) .*", "", done[w].split(". ")[0])
                        self.assertFalse(re.search(r"^[^,—()]+, [^,—()]+, [a-z]", first) and not re.search(r"than the one|[—()]", first), first)

    def test_one_comma_after_an_opening_clause_and_none_inside_the_core(self):
        kinds = collections.Counter()
        for tier in ("easy", "hard"):
            for b in draws(rw_gen.punct_no_comma, tier, 200):
                marks = sorted(re.sub(r"[^,;:]", "", o) for o in [right(b), *wrong(b)])
                self.assertEqual(marks, ["", ",", ":", ";"], b["choices"])
                kinds[re.sub(r"[^,;:]", "", right(b))] += 1
        self.assertGreater(min(kinds[""], kinds[","], kinds[";"]), 40, kinds)


class ModifierTests(unittest.TestCase):
    def test_only_before_the_verb_is_never_called_wrong(self):
        """"Maya only answered three" is standard English for "Maya answered only three"."""
        same = {"Maya answered only three": "Maya only answered three",
                "the museum opens only on": "the museum only opens on",
                "the recipe calls for only": "the recipe only calls for",
                "the ferry crosses only": "the ferry only crosses",
                "the budget covers only": "the budget only covers",
                "Theo has read only": "Theo has only read",
                "the bakery sells rye bread only on": "the bakery only sells rye bread on",
                "the telescope can be used only by": "the telescope can only be used by",
                "the orchestra plays the symphony only": "the orchestra only plays the symphony",
                "the ranger checks only": "the ranger only checks",
                "two bridges are open only": "two bridges are only open", "two divers reached only": "two divers only reached",
                "the bakery sells only rye bread on": "the bakery only sells rye bread on",
                "the orchestra plays only the symphony": "the orchestra only plays the symphony"}
        inside = {row[2] for row in rw_gen._ONLY if " only" in row[2]}
        self.assertEqual(inside, set(same))         # a new row needs its line here
        for _, _, key, wrongs in rw_gen._ONLY:
            self.assertNotIn(same.get(key), [w for w, _ in wrongs])

    def test_openings_offered_as_wrong_cannot_open_the_sentence(self):
        """"After volunteers had restored it, ..." and "With fog delaying them, ..." are good
        openings, so none of the wrong ones is a full subordinate clause or a 'with' phrase."""
        self.assertEqual(len({r[0] for r in rw_gen._MOD_OPENINGS}), len(rw_gen._MOD_OPENINGS))
        for thing, people, clause, brief, *rests in rw_gen._MOD_OPENINGS:
            for w in (thing, people, brief):
                self.assertNotRegex(w, r"^(After|When|Because|Since|With|Without|Although)\b", thing)
            self.assertRegex(people, r"^Having ")
            self.assertRegex(rests[2], r"^(and|but|so) ")         # after which only the full clause can stand
            self.assertFalse(any(re.match(r"(and|but|so) ", r) for r in rests[:2]), thing)


class UsageTests(unittest.TestCase):
    def test_accepted_usage_is_not_offered_as_an_error(self):
        """Merriam-Webster treats "different than" and "between" with three as standard, and
        "agree to a plan" is an idiom of its own."""
        rows = [(t, r, [w[0] for w in ws]) for t, r, ws, *_ in rw_act._CONF]
        rows += [(m, r, [w[0] for w in ws]) for _, m, r, ws, _ in rw_act._CONF_PASS]
        rows += [(t, r, ws) for t, r, ws, _ in rw_act._PREP] + [(m, r, ws) for _, m, r, ws, _ in rw_act._PREP_PASS]
        for text, key, wrongs in rows:
            if "different ___" in text:
                self.assertNotIn("than", wrongs, text)
            if key == "among":
                self.assertNotIn("between", wrongs, text)
            if "agreed ___" in text:
                self.assertNotIn("to", wrongs, text)
            if key == "eager":
                self.assertNotIn("anxious", wrongs, text)


def value(expr, x):
    """An expression in x, as printed, at x = a whole number (exact)."""
    s = expr.replace("−", "-").replace("²", "**2").replace(" ", "")
    s = re.sub(r"(\d)(x|\()", r"\1*\2", s)
    s = re.sub(r"\)(\(|x)", r")*\1", s)
    s = re.sub(r"(?<![\w.])(\d+)", r"F(\1)", s).replace("**F(2)", "**2")
    return eval(s, {"F": Fraction, "x": Fraction(x)})      # the text comes from our own generator


class RationalExpressionTests(unittest.TestCase):
    def test_only_the_key_equals_the_expression(self):
        for tier in registry.DIFFICULTIES:
            for b in draws(gaps_gen.ne_expressions, tier, 200):
                expr = re.search(r"equivalent to (.+?)(?: for x [≠>] .*)?\?$", b["prompt"]).group(1)
                points = (37, 41, 53)          # outside every root of the printed factors
                want = [value(expr, x) for x in points]
                self.assertEqual([value(right(b), x) for x in points], want, b["prompt"])
                for w in wrong(b):
                    self.assertNotEqual([value(w, x) for x in points], want, (b["prompt"], w))


class ConcisionTests(unittest.TestCase):
    def test_easy_items_offer_one_complete_brief_revision(self):
        self.assertEqual(len(rw_concision.EASY), 16)
        cut = 0
        for original, best, adds, wordy, third, kind in rw_concision.EASY:
            self.assertLess(len(best), len(original), original)
            self.assertGreater(len(adds), len(best), original)
            self.assertGreater(len(wordy), len(best), original)
            cut += kind == "cut"
            if kind == "cut":
                self.assertLess(len(third), len(best), original)
            else:
                self.assertGreater(len(third), len(best), original)
        self.assertEqual(cut, 11)

    def test_no_sentence_is_used_in_two_tiers(self):
        best = [i[1] for i in rw_concision.EASY + rw_concision.MEDIUM + rw_concision.HARD]
        self.assertEqual(len(best), len(set(best)))


if __name__ == "__main__":
    unittest.main()
