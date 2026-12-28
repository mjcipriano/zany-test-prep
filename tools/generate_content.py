#!/usr/bin/env python3
"""Generate the content bank for one or every exam.

Writes canonical, schema-conforming JSON into content/exams/<exam>/ and a
manifest. Deterministic: each exam plan has a fixed seed so regeneration is
reproducible. Re-run any time:

    python tools/generate_content.py              # every exam (sat, act)
    python tools/generate_content.py --exam act   # one exam

Then validate with tools/validate_content.py and bundle with
tools/build_bundle.py. Lesson planning lives in tools/content_gen/exam_plans.py;
question families live in tools/content_gen/*_gen.py (see registry.py).
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import zlib
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_gen import registry, util, passages, rw_gen, short_texts, short_texts2  # noqa: E402
from content_gen import act_essays, act_science_sets, ap_data, free_response, hard_lessons, passages_long  # noqa: E402
from content_gen import psat_math, suite_math, suite_split, teaching_psat, teaching_suite, topics  # noqa: E402
from content_gen.exam_plans import PLANS, ExamPlan, SkillSpec  # noqa: E402
from content_gen.util import item_signature, item_signature_full, item_signature_stem  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content" / "exams"
VERSION = "1.0.0"
DIFF_LABEL = {"easy": "Easy", "medium": "Medium", "hard": "Hard"}


# --------------------------------------------------------------------------- #
# Families + teaching, gathered from every generator module
# --------------------------------------------------------------------------- #
def _legacy_table(module, names) -> dict:
    """Wrap a module's legacy single-function generators as one-family tables
    (used until a module exposes FAMILIES)."""
    table = {}
    for skill, fn_name in names.items():
        fn = getattr(module, fn_name, None)
        if fn is None:
            continue
        table[skill] = {d: [fn] for d in registry.DIFFICULTIES}
    return table


def load_families() -> dict:
    """Merge every generator module's FAMILIES (falling back to legacy fns)."""
    from content_gen import math_gen, math_extra, rw_extra
    tables = []
    for mod, legacy in (
        (math_gen, {s: s for s in (
            "linear_equations", "linear_inequalities", "systems_of_equations",
            "functions", "quadratics", "exponents_radicals", "polynomials",
            "ratios_percentages_units", "proportions", "data_analysis", "statistics",
            "probability", "area_volume", "circles", "right_triangles", "trigonometry")}),
        (math_extra, {"word_problems": "word_problems", "absolute_value": "absolute_value",
                      "exponential": "exponential_growth", "two_way_tables": "two_way_tables",
                      "scatterplots": "line_of_best_fit"}),
        (rw_gen, {"sentence_boundaries": "gen_boundaries", "subject_verb_agreement": "gen_sva",
                  "punctuation": "gen_punctuation", "pronouns": "gen_pronouns",
                  "modifiers": "gen_modifiers", "transitions": "gen_transition"}),
        (rw_extra, {"verb_tense": "gen_verb_tense", "parallel_structure": "gen_parallelism",
                    "pronoun_antecedent": "gen_pronoun_antecedent",
                    "quantitative_evidence": "gen_quantitative_evidence"}),
    ):
        table = getattr(mod, "FAMILIES", None)
        tables.append(table if table else _legacy_table(mod, legacy))
    for name in ("math_act", "rw_act", "science_gen", "gaps_gen", "typed_gen", "calc_gen", "calc_bc", "calc_topics", "precalc_topics",
                 "precalc_sequences", "precalc_gen", "physics_gen", "chem_gen", "apush_gen", "stats_gen", "psych_gen", "hug_gen", "gov_gen", "world_gen", "bio_gen", "lang_gen", "env_gen", "macro_gen", "micro_gen", "csp_gen", "euro_gen", "lit_gen"):
        try:
            mod = __import__(f"content_gen.{name}", fromlist=["FAMILIES"])
        except ImportError:
            continue
        tables.append(getattr(mod, "FAMILIES", {}))
    return registry.merge(*tables)


def load_teaching() -> dict:
    from content_gen.teaching import TEACHING
    teaching = {k: dict(v) for k, v in TEACHING.items()}
    for name, attr in (("teaching_math_act", "TEACHING_ACT"),
                       ("teaching_rw_act", "TEACHING_ACT"),
                       ("teaching_science", "TEACHING_SCIENCE"),
                       ("teaching_ap", "TEACHING_AP"),
                       ("teaching_ap2", "TEACHING_AP2"),
                       ("precalc_sequences", "TEACHING")):
        try:
            mod = __import__(f"content_gen.{name}", fromlist=[attr])
        except ImportError:
            continue
        for k, v in getattr(mod, attr, {}).items():
            teaching[k] = dict(v)
    return teaching


def load_skill_index(exam_id: str) -> dict:
    """Map skill_id -> (domain_id, section_id) from the exam's skills.yaml."""
    data = yaml.safe_load((CONTENT / exam_id / "skills.yaml").read_text())
    idx = {}
    for dom in data["domains"]:
        for sec in dom["sections"]:
            for sk in sec["skills"]:
                idx[sk["id"]] = (dom["id"], sec["id"])
    return idx


# --------------------------------------------------------------------------- #
# Building one exam
# --------------------------------------------------------------------------- #
class Builder:
    def __init__(self, plan: ExamPlan, families: dict, teaching: dict):
        self.plan = plan
        self.families = families
        suite = teaching_suite.cards(plan.exam_id) if plan.suite else {}
        self.teaching = {**teaching, **suite, **teaching_psat.CARDS.get(plan.exam_id, {})}
        self.hard_screens = self.in_scope(hard_lessons.load(plan.exam_id))
        if plan.suite:                      # written for each test of the suite, so nothing is left out of them here
            self.hard_screens |= teaching_suite.hard(plan.exam_id)
        self.rng = random.Random(plan.seed)
        self.skill_index = load_skill_index(plan.exam_id)
        self.seen = set()
        self.asked = {}            # prompt and data -> typed? (plans with ``typed_slots``)
        self.pools = {
            "concision": rw_gen.pool_concision(self.rng),
            "synthesis": rw_gen.pool_synthesis(self.rng),
        }
        self.pool_cursor = {k: 0 for k in self.pools}
        self.reading = {key: passages.build_reading(key, self.rng)
                        for key in ("main_idea", "inference", "evidence", "structure", "wic")}
        # each skill's lessons take an even spread of its difficulty band; the
        # rest of the band becomes that tier's practice bank (see split_reading)
        self.reading_bank = {}
        if self.plan.reading_ceiling < 1:          # hardest first: drop the densest passages
            for key, items in self.reading.items():
                self.reading[key] = items[len(items) - round(len(items) * self.plan.reading_ceiling):]
        for spec in self.plan.skills:
            if spec.kind == "reading":
                self.reading[spec.source], self.reading_bank[spec.skill] = passages.split_reading(
                    self.reading[spec.source], [n for _, n in spec.tiers])
        self.cross_text = passages.build_cross_text(self.rng)
        self.texts = {}
        if self.plan.suite:
            if self.plan.exam_id == "sat":
                self.keep_own_texts()
            else:
                self.texts = suite_split.authored(self.plan.exam_id, self.plan.seed)
        self._skill_rngs = {}
        self._in_bank = False
        self.lessons = []
        self.questions_by_lesson = {}
        self.bank_files = {}
        self.order = 0

    # ---- helpers ---------------------------------------------------------
    def in_scope(self, screens: dict) -> dict:
        """Hard-tier screens without those of a skill whose card the test has replaced, or that
        teach something the test leaves out: such a skill keeps its whole card at every tier."""
        own = teaching_psat.CARDS.get(self.plan.exam_id, {})
        out = self.plan.left_out
        return {skill: added for skill, added in screens.items() if skill not in own
                and not (out and out.search(json.dumps(added, ensure_ascii=False)))}

    def lesson_id(self, spec: SkillSpec, diff: str) -> str:
        domain, _ = self.skill_index[spec.skill]
        return f"{self.plan.exam_id}-{self.plan.domain_slug[domain]}-{spec.skill.replace('_', '-')}-{diff}"

    def keep_own_texts(self):
        """The SAT's side of the split (suite_split.py). Its lessons must hold only its own
        passages; its bank leaves the others out and keeps the ids of the rest."""
        own = {p["text"] for p in passages.PASSAGES if suite_split.passage_owner(p["id"]) == "sat"}
        for spec in self.plan.skills:
            if spec.kind != "reading":
                continue
            # The lessons take fixed places in the order of difficulty. When an edit of a few words
            # has moved another test's passage into one, the nearest passage of the SAT's own from
            # the same tier takes that place.
            stack, bank = self.reading[spec.source], self.reading_bank[spec.skill]
            tiers = [tier for tier, (_, n) in enumerate(spec.tiers) for _ in range(n)][::-1]
            for i, (tier, body) in enumerate(zip(tiers, stack)):
                if body["stimulus"]["text"] in own:
                    continue
                level = passages._passage_complexity(body["stimulus"])
                spare = [k for k, b in enumerate(bank[tier]) if b["stimulus"]["text"] in own]
                if not spare:
                    raise RuntimeError(f"a {spec.source} lesson of the SAT has a passage of another test: "
                                       f"{body['stimulus']['title']}")
                k = min(spare, key=lambda k: abs(passages._passage_complexity(bank[tier][k]["stimulus"]) - level))
                stack[i], bank[tier][k] = bank[tier][k], body
        for tiers in self.reading_bank.values():
            for tier, items in tiers.items():
                tiers[tier] = [b if b["stimulus"]["text"] in own else None for b in items]
        pairs = {p["text_a"] for p in passages.PAIRED if suite_split.paired_owner(p["id"]) == "sat"}
        self.cross_text = [b for b in self.cross_text if b["stimulus"]["text"] in pairs]

    def family_fns(self, spec: SkillSpec, diff: str, domain: str, typed: bool | None = None):
        """The families of a skill at a level; with ``typed``, only those whose questions are
        typed (True) or have options (False), if there are any."""
        fns = registry.families_for(self.families, spec.family_key, diff)
        fns = fns + psat_math.EXTRA.get(self.plan.exam_id, {}).get(spec.skill, {}).get(diff, [])
        if self.plan.suite:
            fns = fns + suite_math.families(self.plan.exam_id, spec.skill, diff)
        kept = [fn for fn in fns if not self.plan.exclude_family(fn, domain)
                and self.plan.in_scope(registry.family_name(fn), diff)]
        if typed is not None:
            kept = [fn for fn in kept if bool(getattr(fn, "sat_only", False)) == typed] or kept
        if not kept:
            raise RuntimeError(f"{self.plan.exam_id}: no usable families for "
                               f"{spec.skill}/{diff}")
        return kept

    def finalize(self, body: dict, skill: str, lesson_id: str, qid: str, diff: str) -> dict:
        domain, section = self.skill_index[skill]
        q = {
            "question_id": qid,
            "exam_id": self.plan.exam_id, "exam_name": self.plan.exam_name,
            "domain": domain, "section": section, "skill": skill,
            "lesson_id": lesson_id, "difficulty": diff, "version": VERSION,
        }
        q.update(body)
        q["difficulty"] = diff
        if "subskill" in q and not q["subskill"]:
            del q["subskill"]
        if self.plan.exam_id != "apcsp":            # its programs are typed with the keyboard's hyphen
            for key in ("prompt", "choices", "explanation", "stimulus"):
                if key in q:
                    q[key] = util.true_minus(q[key])
        return q

    def rng_for(self, spec: SkillSpec) -> random.Random:
        """The exam's RNG, or the skill's own for ``isolated`` skills and for the
        practice bank of ``own_bank`` skills."""
        if spec.own_bank and self._in_bank and not spec.isolated:
            key = spec.skill + ":bank"
            if key not in self._skill_rngs:
                self._skill_rngs[key] = random.Random(self.plan.seed ^ zlib.crc32(key.encode()))
            return self._skill_rngs[key]
        if not spec.isolated:
            return self.rng
        if spec.skill not in self._skill_rngs:
            self._skill_rngs[spec.skill] = random.Random(
                self.plan.seed ^ zlib.crc32(spec.skill.encode()))
        return self._skill_rngs[spec.skill]

    def signature(self, body: dict, spec: SkillSpec | None = None) -> str:
        if self.plan.stem_signatures:
            return item_signature_stem(body)
        full = self.plan.full_signatures or (spec is not None and (spec.isolated or (spec.own_bank and self._in_bank)))
        return item_signature_full(body) if full else item_signature(body)

    def _draw(self, fns, diff: str, domain: str, index: int, *, tries: int,
              spec: SkillSpec | None = None):
        """Generate a unique, accepted body from a family (round-robin for
        lessons, random for the bank)."""
        rng = self.rng_for(spec) if spec else self.rng
        util.set_option_count(self.plan.option_count_for(domain))
        order = [registry.round_robin(fns, index + k) for k in range(len(fns))]
        if self.plan.suite:                # many draws are another test's (suite_split.owner)
            tries *= 2 if self.plan.exam_id == "sat" else suite_split.SHARES
        for attempt in range(tries):
            fn = order[0] if attempt < tries // 2 else order[attempt % len(order)]
            body = registry.run_family(fn, rng, diff)
            for tf in self.plan.transforms:
                body = tf(body, domain, rng)
            if not self.plan.accept_body(body, domain):
                continue
            if self.plan.left_out and domain == "math" and self.plan.left_out.search(body["prompt"]):
                continue
            if self.plan.suite and suite_split.owner(body) != self.plan.exam_id:
                continue
            k = self.signature(body, spec)
            if k in self.seen:
                continue
            if self.plan.typed_at(domain, 0) is not None:
                # the same question is not asked once with options and once without
                form = body.get("question_type") == "student_produced"
                asks = item_signature_stem({"prompt": body["prompt"], "stimulus": body.get("stimulus")})
                if self.asked.setdefault(asks, form) != form:
                    continue
            if spec is not None and spec.own_bank and self._in_bank:
                # the skill's lessons were recorded under the coarser signature
                coarse = item_signature(body)
                if coarse in self.seen:
                    continue
                self.seen.add(coarse)
            if self.plan.stem_signatures:
                # also satisfy the validator's coarser near-duplicate rule
                # (prompt + option set, with sub/superscripts ignored)
                coarse = item_signature_full(body)
                if coarse in self.seen:
                    continue
                self.seen.add(coarse)
            self.seen.add(k)
            return body
        return None

    def level_for(self, spec: SkillSpec, diff: str, domain: str, index: int) -> str:
        """The plan's level, or an easier one where the test's scope leaves too few families for
        variety, or no family with a typed answer for a place that wants one."""
        level = self.plan.level(diff, index)
        if self.plan.typed_at(domain, index) and self.plan.out_of_scope:
            for level in dict.fromkeys((level, "medium", "easy", "hard")):
                if any(getattr(fn, "sat_only", False) for fn in self.family_fns(spec, level, domain)):
                    return level
            return self.plan.level(diff, index)
        for easier in ("medium", "easy"):
            if level == "easy" or not self.plan.out_of_scope or self.count_in_scope(spec, level) >= 3:
                break
            level = easier
        return level

    def count_in_scope(self, spec: SkillSpec, level: str) -> int:
        """Families with options that the test has at a level."""
        fns = registry.families_for(self.families, spec.family_key, level)
        return sum(self.plan.in_scope(registry.family_name(fn), level) and not getattr(fn, "sat_only", False) for fn in fns)

    def body_for(self, spec: SkillSpec, diff: str, domain: str, index: int):
        if spec.kind == "family":
            level, typed = self.level_for(spec, diff, domain, index), self.plan.typed_at(domain, index)
            # typed questions and questions with options each go round their own families
            turn = index if typed is None else sum(self.plan.typed_at(domain, i) == typed for i in range(index))
            body = self._draw(self.family_fns(spec, level, domain, typed), level, domain, turn, tries=600,
                              spec=spec)
            if body is None:
                raise RuntimeError(f"could not produce a unique {spec.skill}/{diff} item")
            return body
        if spec.kind == "rw_pool":
            pool = self.pools[spec.source]
            body = pool[self.pool_cursor[spec.source]]
            self.pool_cursor[spec.source] += 1
        elif spec.kind == "reading":
            body = self.reading[spec.source].pop()
        elif spec.kind == "cross_text":
            body = self.cross_text.pop()
        elif spec.kind == "authored":
            body = self.texts[spec.skill][diff][index]
        else:
            raise ValueError(spec.kind)
        util.set_option_count(self.plan.option_count_for(domain))
        for tf in self.plan.transforms:
            body = tf(body, domain, self.rng)
        self.seen.add(item_signature(body))
        return body

    # ---- lessons ---------------------------------------------------------
    def build_lessons(self):
        for spec in self.plan.skills:
            domain, section = self.skill_index[spec.skill]
            prev = None
            for diff, n in spec.tiers:
                lid = self.lesson_id(spec, diff)
                added = []
                if self.plan.short_texts and spec.skill in short_texts2.SCREENS:
                    # the SAT suite's own question forms, taught by name (the ACT shares the card)
                    added.append(short_texts2.SCREENS[spec.skill])
                for wanted, screens in ((self.plan.english_essays, act_essays.SCREENS),
                                        (self.plan.long_passage_sets, passages_long.SCREENS),
                                        (self.plan.science_sets, act_science_sets.SCREENS)):
                    if wanted and spec.skill in screens:
                        # how the ACT asks its questions beside an essay or a passage set
                        added.append(screens[spec.skill])
                if self.plan.exam_id in ap_data.load() and spec.skill in ap_data.SCREENS:
                    title, body, points = ap_data.SCREENS[spec.skill]
                    added.append({"title": title, "body": body, "key_points": list(points)})
                card = self.teaching.get(spec.family_key if spec.kind == "family" else spec.skill) or self.teaching[spec.skill]
                shown = 1 + len(self.hard_screens[spec.skill]) if diff == "hard" and spec.skill in self.hard_screens \
                    else len(card.get("screens", []))
                added += topics.screens(self.plan.exam_id, spec.skill)[:max(0, hard_lessons.MAX_SCREENS - shown - len(added))]
                tcard = hard_lessons.for_tier(card, spec.skill, diff, self.hard_screens, added)
                tcard["title"] = f"{tcard['title']} ({DIFF_LABEL[diff]})"
                lesson = {
                    "lesson_id": lid, "exam_id": self.plan.exam_id,
                    "exam_name": self.plan.exam_name,
                    "domain": domain, "section": section, "skill": spec.skill,
                    "title": f"{self.plan.skill_titles[spec.skill]} · {DIFF_LABEL[diff]}",
                    "order": self.order, "difficulty": diff,
                    "teaching_card": tcard, "question_ids": [],
                    "prerequisite_lesson_ids": [prev] if prev else [],
                    "unlock_xp": 0, "tags": [domain, spec.skill, diff],
                    "version": VERSION,
                }
                qs = []
                for i in range(n):
                    qid = f"{lid}-q{i + 1:02d}"
                    body = self.body_for(spec, diff, domain, i)
                    qs.append(self.finalize(body, spec.skill, lid, qid, diff))
                    lesson["question_ids"].append(qid)
                est = sum(q["estimated_time_seconds"] for q in qs)
                lesson["estimated_minutes"] = max(3, min(30, round(est / 60)))
                self.lessons.append(lesson)
                self.questions_by_lesson[lid] = qs
                prev = lid
                self.order += 1

    # ---- practice bank ---------------------------------------------------
    def build_bank(self):
        for spec in self.plan.skills:
            if spec.kind == "reading":
                domain, _ = self.skill_index[spec.skill]
                util.set_option_count(self.plan.option_count_for(domain))
                for tier, (diff, _n) in enumerate(spec.tiers):
                    lid = self.lesson_id(spec, diff)
                    qs = []
                    for place, body in enumerate(self.reading_bank[spec.skill].get(tier, []), 1):
                        if body is None:            # another test's (keep_own_texts)
                            continue
                        for tf in self.plan.transforms:
                            body = tf(body, domain, self.rng)
                        self.seen.add(item_signature(body))
                        qs.append(self.finalize(body, spec.skill, lid, f"{lid}-b{place:04d}", diff))
                    if qs:
                        self.bank_files[f"{lid}-bank"] = (domain, qs)
                continue
            if spec.kind == "authored":             # what the lessons left of the test's own texts
                domain, _ = self.skill_index[spec.skill]
                for diff, n in spec.tiers:
                    lid = self.lesson_id(spec, diff)
                    qs = []
                    for body in self.texts[spec.skill][diff][n:]:
                        self.seen.add(item_signature(body))
                        qs.append(self.finalize(body, spec.skill, lid, f"{lid}-b{len(qs) + 1:04d}", diff))
                    if qs:
                        self.bank_files[f"{lid}-bank"] = (domain, qs)
                continue
            if spec.kind != "family" or spec.skill in self.plan.no_bank_skills:
                continue
            domain, _ = self.skill_index[spec.skill]
            target = spec.bank_per_tier or self.plan.bank_per_kind.get(domain, 0)
            if target <= 0:
                continue
            self._in_bank = True
            for diff, _n in spec.tiers:
                lid = self.lesson_id(spec, diff)
                qs = []
                idx = 1
                fails = 0
                while len(qs) < target and fails < 40:
                    level = self.level_for(spec, diff, domain, idx)
                    # a skill that runs out of typed questions goes on with options
                    fns = self.family_fns(spec, level, domain, self.plan.typed_at(domain, idx) if fails < 20 else None)
                    start = self.rng_for(spec).randrange(len(fns))
                    body = self._draw(fns, level, domain, start, tries=12, spec=spec)
                    if body is None:
                        fails += 1
                        continue
                    fails = 0
                    qs.append(self.finalize(body, spec.skill, lid, f"{lid}-b{idx:04d}", diff))
                    idx += 1
                if qs:
                    self.bank_files[f"{lid}-bank"] = (domain, qs)
            self._in_bank = False
        self.build_data_bank()
        if self.plan.long_passage_sets:
            self.build_passage_set_bank()
        if self.plan.short_texts:
            self.build_short_texts()
        if self.plan.exam_id in ("apush", "apworld", "apeuro"):
            self.build_history_sets()
        if self.plan.exam_id == "aplit":
            self.build_reading_sets()
        if self.plan.exam_id == "aplang":
            self.build_lang_sets()
        if self.plan.english_essays:
            self.build_essay_sets()
        if self.plan.science_sets:
            self.build_science_sets()
        if self.plan.exam_id.startswith("ap"):
            self._authored_sets(topics.build_sets(self.plan.exam_id, self.plan.default_option_count), next(iter(self.plan.domain_slug)), "topic set")

    def build_data_bank(self):
        """Questions on data and figures for the concept-table AP courses (ap_data.py). One
        bank file per lesson, drawn from a random stream of their own after everything
        else, so no other question changes."""
        rng = random.Random(self.plan.seed ^ zlib.crc32(b"data"))
        for skill, fn, counts in ap_data.load().get(self.plan.exam_id, []):
            skill = self.plan.refile.get(skill, skill)
            domain, _ = self.skill_index[skill]
            util.set_option_count(self.plan.option_count_for(domain))
            for diff in ("easy", "medium", "hard"):
                count = counts.get(diff, 0) if isinstance(counts, dict) else counts
                if not count:
                    continue
                lid = self.lesson_id(SkillSpec(skill), diff)
                _, qs = self.bank_files.get(f"{lid}-data", (domain, []))
                made = 0
                asked: Dict[str, int] = {}  # the same question and answer over new data
                for attempt in range(count * 90):
                    if made == count:
                        break
                    body = registry.run_family(fn, rng, diff)
                    keys = {item_signature_stem(body), item_signature_full(body)}
                    if keys & self.seen:
                        continue
                    # Prefer another question, or another answer, to a repeat over new data.
                    right = next((c["text"] for c in body.get("choices", ()) if c["id"] == body["correct_choice"]), None) \
                        or body["answer"]["value"]          # a typed answer has no choices (hard_tasks.typed)
                    ask = f"{body['prompt']}|{right}"
                    if asked.get(ask, 0) > attempt // (count * 30):
                        continue
                    asked[ask] = asked.get(ask, 0) + 1
                    self.seen |= keys
                    qs.append(self.finalize(body, skill, lid, f"{lid}-d{len(qs) + 1:04d}", diff))
                    made += 1
                if made < count:
                    raise RuntimeError(f"{self.plan.exam_id}: {fn.__name__}/{diff} gave {made} different questions of {count}")
                self.bank_files[f"{lid}-data"] = (domain, qs)

    def build_short_texts(self):
        """Hand-written single-question texts (short_texts.py), each added to the practice
        bank of its skill and stated tier. They are shuffled by their own RNG and come
        after everything else, so no other question changes."""
        rng = random.Random(self.plan.seed ^ zlib.crc32(b"short_texts"))
        specs = {s.skill: s for s in self.plan.skills}
        first = {}                                  # questions the bank had before, by lesson
        for place, skill, diff, body in suite_split.short_texts_for(self.plan.exam_id, rng):
            spec = specs[skill]
            if spec.kind == "authored":             # already in its lessons and bank
                continue
            domain, _ = self.skill_index[skill]
            util.set_option_count(self.plan.option_count_for(domain))
            lid = self.lesson_id(spec, diff)
            _, qs = self.bank_files.get(f"{lid}-bank", (domain, []))
            if lid not in first:                    # ids go on from the last one, or from the places left out
                tier = [d for d, _ in spec.tiers].index(diff)
                first[lid] = max(len(qs), len(self.reading_bank.get(skill, {}).get(tier, [])))
            self.seen.add(item_signature(body))
            qs.append(self.finalize(body, skill, lid, f"{lid}-b{first[lid] + place:04d}", diff))
            self.bank_files[f"{lid}-bank"] = (domain, qs)

    def build_history_sets(self):
        """AP history source sets (history_sets.py): one bank file per set of three questions."""
        from content_gen import history_sets
        self._authored_sets(history_sets.build_sets(self.plan.exam_id), next(iter(self.plan.domain_slug)), "source set")

    def build_reading_sets(self):
        """AP Literature's third list of texts (lit_reading3, lit_reading4): one bank file per
        text, its twelve questions in authored order."""
        from content_gen import lit_gen
        self._authored_sets(lit_gen.authored_sets(self.plan.seed), "english_literature", "reading set")

    def build_lang_sets(self):
        """AP English Language passages and drafts of the exam's length (lang_sets.py): one bank file per set."""
        from content_gen import lang_sets
        self._authored_sets(lang_sets.build_sets(), next(iter(self.plan.domain_slug)), "English Language set")

    def build_essay_sets(self):
        """ACT English essays (act_essays.py): one bank file per essay, its ten questions in
        authored order, each filed under the lesson of the skill it tests."""
        from content_gen import act_essays
        self._authored_sets(act_essays.build_sets(), "english", "essay")

    def build_science_sets(self):
        """ACT Science passage sets (act_science_sets.py): one bank file per set."""
        from content_gen import act_science_sets
        self._authored_sets(act_science_sets.build_sets(), "science", "science set")

    def _authored_sets(self, sets, domain_name, what):
        """Hand-written sets whose options are in their final order: nothing is shuffled or
        transformed, so adding a set changes no other question."""
        lesson_ids = {lesson["lesson_id"] for lesson in self.lessons}
        util.set_option_count(self.plan.option_count_for(domain_name))
        for aset in sets:
            qs, domain = [], None
            for i, (skill, body) in enumerate(aset["questions"], 1):
                domain, _ = self.skill_index[skill]
                lid = self.lesson_id(SkillSpec(skill), aset["difficulty"])
                if lid not in lesson_ids:
                    raise RuntimeError(f"{what} {aset['id']}: no lesson {lid} to file it under")
                sig = item_signature(body)
                if sig in self.seen:
                    raise RuntimeError(f"{what} {aset['id']}: duplicate item #{i}")
                self.seen.add(sig)
                stem = f"{self.plan.exam_id}-{self.plan.domain_slug[domain]}-{aset.get('file', aset['id'])}"
                qs.append(self.finalize(body, skill, lid, f"{stem}-q{i:02d}", aset["difficulty"]))
            self.bank_files[stem] = (domain, qs)

    def build_passage_set_bank(self):
        """One bank file per long passage set (passages_long), questions kept in
        authored order and filed under the reading skill each one trains (the
        lesson of that skill at the set's difficulty). Uses its own seeded RNG so
        adding sets never reshuffles the rest of the bank."""
        from content_gen import passages_long
        rng = random.Random(self.plan.seed + 1)
        lesson_ids = {lesson["lesson_id"] for lesson in self.lessons}
        util.set_option_count(self.plan.option_count_for("reading"))
        for pset in passages_long.build_passage_sets(rng):
            qs, domain = [], None
            for i, (skill, body) in enumerate(pset["questions"], 1):
                domain, _ = self.skill_index[skill]
                lid = self.lesson_id(SkillSpec(skill), pset["difficulty"])
                if lid not in lesson_ids:
                    raise RuntimeError(f"passage set {pset['id']}: no lesson {lid} to file it under")
                for tf in self.plan.transforms:
                    body = tf(body, domain, rng)
                sig = item_signature(body)
                if sig in self.seen:
                    raise RuntimeError(f"passage set {pset['id']}: duplicate item #{i}")
                self.seen.add(sig)
                stem = f"{self.plan.exam_id}-{self.plan.domain_slug[domain]}-passage-{pset['id']}"
                qs.append(self.finalize(body, skill, lid, f"{stem}-q{i:02d}", pset["difficulty"]))
            self.bank_files[stem] = (domain, qs)

    # ---- output ----------------------------------------------------------
    def write(self):
        exam_dir = CONTENT / self.plan.exam_id
        slugs = set(self.plan.domain_slug.values())
        for sub in [f"lessons/{s}" for s in slugs] + [f"questions/{s}" for s in slugs] + \
                   [f"questions/bank/{s}" for s in slugs]:
            d = exam_dir / sub
            d.mkdir(parents=True, exist_ok=True)
            for f in d.glob("*.json"):
                f.unlink()
        manifest = {"exam_id": self.plan.exam_id, "version": VERSION,
                    "lessons": [], "questions": [], "bank": []}
        for lesson in self.lessons:
            slug = self.plan.domain_slug[lesson["domain"]]
            lpath = exam_dir / "lessons" / slug / f"{lesson['lesson_id']}.json"
            lpath.write_text(json.dumps(lesson, indent=2, ensure_ascii=False) + "\n")
            manifest["lessons"].append(str(lpath.relative_to(exam_dir)))
            qpath = exam_dir / "questions" / slug / f"{lesson['lesson_id']}.json"
            qpath.write_text(json.dumps(self.questions_by_lesson[lesson["lesson_id"]],
                                        indent=2, ensure_ascii=False) + "\n")
            manifest["questions"].append(str(qpath.relative_to(exam_dir)))
        for stem, (domain, qs) in sorted(self.bank_files.items()):
            slug = self.plan.domain_slug[domain]
            bpath = exam_dir / "questions" / "bank" / slug / f"{stem}.json"
            bpath.write_text(json.dumps(qs, indent=2, ensure_ascii=False) + "\n")
            manifest["bank"].append(str(bpath.relative_to(exam_dir)))
        free_response.write(self.plan.exam_id, exam_dir)
        (exam_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    def summary(self) -> str:
        lesson_q = sum(len(v) for v in self.questions_by_lesson.values())
        bank_q = sum(len(v) for _, v in self.bank_files.values())
        by_domain = {}
        for qs in list(self.questions_by_lesson.values()) + [v for _, v in self.bank_files.values()]:
            for q in qs:
                by_domain[q["domain"]] = by_domain.get(q["domain"], 0) + 1
        doms = ", ".join(f"{d} {n}" for d, n in sorted(by_domain.items()))
        return (f"[{self.plan.exam_id}] lessons: {len(self.lessons)}  lesson questions: "
                f"{lesson_q}  bank: {bank_q}  total: {lesson_q + bank_q}  ({doms})")


def generate(exam_id: str, families=None, teaching=None) -> Builder:
    plan = PLANS[exam_id]
    b = Builder(plan, families or load_families(), teaching or load_teaching())
    b.build_lessons()
    b.build_bank()
    util.set_option_count(4)
    return b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exam", default="all", choices=["all", *PLANS])
    args = ap.parse_args()
    exams = list(PLANS) if args.exam == "all" else [args.exam]
    families, teaching = load_families(), load_teaching()
    for exam_id in exams:
        b = generate(exam_id, families, teaching)
        b.write()
        print(b.summary())
        print(f"Written under content/exams/{exam_id}/")


if __name__ == "__main__":
    main()
