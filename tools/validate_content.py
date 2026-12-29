#!/usr/bin/env python3
"""Validate the offline content bank. Runs locally and in CI.

Usage:
    python tools/validate_content.py            # validate every exam under content/exams/
    python tools/validate_content.py --exam act # validate one exam

Exit code 0 means all checks passed; non-zero means at least one failure.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from functools import partial
from pathlib import Path

import yaml
from jsonschema import Draft7Validator

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_gen import figures, free_response, source_images, suite_split  # noqa: E402
from content_gen.registry import family_of  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
SCHEMAS = CONTENT / "schemas"

PLACEHOLDER_PATTERNS = [
    r"lorem ipsum", r"\bTODO\b", r"\bTBD\b", r"\bFIXME\b", r"placeholder",
    r"\bxxx+\b", r"\byour answer here\b", r"\bsample text\b",
]
ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

# Aggregate minimums every exam must meet.
MIN_LESSONS = 36
MIN_QUESTIONS = 1000
MIN_PER_DOMAIN = 250

# Per-lesson variety: lessons built from generator families must mix at least
# this many families, and no single family may fill more than this share.
MIN_FAMILIES_PER_LESSON = 3
MAX_FAMILY_SHARE = 0.5


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.stats = {}

    def err(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warnings.append(msg)


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


_RAISED = str.maketrans("₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻", "01234567890123456789+-")


def normalize_prompt(text):
    # keep letters, digits, and signs (+ - /) so equations differing only by a
    # sign are not treated as duplicates; normalise the unicode minus first.
    # Exponents and the bases of logarithms are numbers too: i⁸⁶ and i⁸⁷ are two questions.
    s = text.translate(_RAISED).lower().replace("−", "-").replace("–", "-")
    s = re.sub(r"[^a-z0-9+\-/]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def check_placeholders(rep, where, *texts):
    for t in texts:
        if not t:
            continue
        low = t.lower()
        for pat in PLACEHOLDER_PATTERNS:
            if re.search(pat, low):
                rep.err(f"{where}: placeholder-like text matched /{pat}/")


def validate_exam(exam_id, rep: Report):
    sat = CONTENT / "exams" / exam_id
    if not sat.exists():
        rep.err(f"exam directory missing: {sat}")
        return

    # --- exam.yaml + skills.yaml ---
    exam = yaml.safe_load((sat / "exam.yaml").read_text())
    if not exam.get("exam_id"):
        rep.err("exam.yaml missing exam_id")
    if not exam.get("content_version"):
        rep.err("exam.yaml missing content_version")

    skills_doc = yaml.safe_load((sat / "skills.yaml").read_text())
    skill_ids = set()
    section_ids = set()
    domain_ids = set()
    subskills = {}   # skill id -> set of subskill ids
    for dom in skills_doc["domains"]:
        domain_ids.add(dom["id"])
        for sec in dom["sections"]:
            section_ids.add(sec["id"])
            for sk in sec["skills"]:
                skill_ids.add(sk["id"])
                subskills[sk["id"]] = set(sk.get("subskills") or [])
    rep.stats["skills"] = len(skill_ids)
    for d in exam.get("domains", []):
        if d not in domain_ids:
            rep.err(f"exam.yaml domain {d!r} is not in skills.yaml")
    for m in (exam.get("timed_test") or {}).get("modules", []):
        if m.get("domain") not in domain_ids:
            rep.err(f"timed_test module {m.get('name')!r} uses unknown domain {m.get('domain')!r}")
        for key, n in (m.get("typed") or {}).items():
            if key not in (m.get("shares") or {}):
                rep.err(f"timed_test module {m.get('name')!r}: typed names {key!r}, which has no share")
            if not isinstance(n, int) or isinstance(n, bool) or n < 0:
                rep.err(f"timed_test module {m.get('name')!r}: typed {key!r} must be a whole number, got {n!r}")
        if sum((m.get("typed") or {}).values()) > m.get("count", 0):
            rep.err(f"timed_test module {m.get('name')!r} has more typed questions than questions")
        for field in ("shares", "order"):
            for key in m.get(field) or ():
                if key not in section_ids | skill_ids:
                    rep.err(f"timed_test module {m.get('name')!r}: {field} names {key!r}, no section or skill of the exam")
    adaptive = (exam.get("timed_test") or {}).get("adaptive")
    if isinstance(adaptive, dict) and "route_threshold" in adaptive:
        t = adaptive["route_threshold"]
        if isinstance(t, bool) or not isinstance(t, (int, float)) or not 0 < t <= 1:
            rep.err(f"timed_test.adaptive.route_threshold must be a number in (0, 1], got {t!r}")

    # --- schemas ---
    q_schema = load_json(SCHEMAS / "question.schema.json")
    l_schema = load_json(SCHEMAS / "lesson.schema.json")
    q_validator = Draft7Validator(q_schema)
    l_validator = Draft7Validator(l_schema)

    # --- manifest ---
    manifest = load_json(sat / "manifest.json")

    lessons = {}
    questions = {}
    prompt_index = {}     # normalized prompt -> first id (with same choices signature)
    dup_prompts = 0

    # Load + schema-validate lessons.
    for rel in manifest["lessons"]:
        path = sat / rel
        lesson = load_json(path)
        for e in l_validator.iter_errors(lesson):
            rep.err(f"lesson {path.name}: schema: {e.message}")
        lid = lesson["lesson_id"]
        if lid in lessons:
            rep.err(f"duplicate lesson_id: {lid}")
        lessons[lid] = lesson
        if not ID_RE.match(lid):
            rep.err(f"lesson_id not a valid slug: {lid}")
        if lesson["domain"] not in domain_ids:
            rep.err(f"lesson {lid}: unknown domain {lesson['domain']}")
        if lesson["skill"] not in skill_ids:
            rep.err(f"lesson {lid}: references unknown skill {lesson['skill']}")
        tc = lesson["teaching_card"]
        check_placeholders(rep, f"lesson {lid} teaching_card",
                           tc["title"], tc["body"], *tc["key_points"])

    # Load + schema-validate questions.
    bank_ids = set()
    for rel in manifest["questions"] + manifest.get("bank", []):
        path = sat / rel
        items = load_json(path)
        if not isinstance(items, list):
            rep.err(f"question file not a list: {path.name}")
            continue
        is_bank = rel in manifest.get("bank", [])
        for q in items:
            for e in q_validator.iter_errors(q):
                rep.err(f"question {q.get('question_id','?')}: schema: {e.message}")
            qid = q["question_id"]
            if qid in questions:
                rep.err(f"duplicate question_id: {qid}")
            questions[qid] = q
            if is_bank:
                bank_ids.add(qid)

    rep.stats["lessons"] = len(lessons)
    rep.stats["questions"] = len(questions)
    rep.stats["bank_questions"] = len(bank_ids)

    # --- per-question semantic checks ---
    by_domain = {d: 0 for d in domain_ids}
    unknown_subskills = set()
    # Track correct-answer position and "correct is longest option" to catch the
    # tells where the right answer always sits in slot A or is the longest choice.
    pos_counts = {}   # domain -> {A,B,C,D: n}
    mc_counts = {}    # domain -> total MC items
    longest_counts = {}  # domain -> n where correct is the longest option (a tie counts)
    longest_shared = {}  # domain -> the same, a k-way tie for longest counting 1/k
    # Per-(skill, difficulty) first-word tracking, to catch "all correct answers
    # start with the same word, distractors with another" tells.
    group_words = {}  # (skill, diff) -> {"correct": [w...], "distractor": [w...]}
    figure_kinds = {}  # kind -> n
    figures_without_alt = 0
    for qid, q in questions.items():
        where = f"question {qid}"
        # A figure must be one the app can draw: a known kind, well-formed
        # parts, points inside the axes or the canvas, and (for graphs and
        # diagrams) a description for screen readers.
        for fig in (p["figure"] for p in source_images.pieces(q.get("stimulus")) if p.get("figure") is not None):
            kind = fig.get("kind") if isinstance(fig, dict) else None
            figure_kinds[kind] = figure_kinds.get(kind, 0) + 1
            if isinstance(fig, dict) and not fig.get("alt"):
                figures_without_alt += 1
            for problem in figures.validate(fig):
                rep.err(f"{where}: figure: {problem}")
        if not ID_RE.match(qid):
            rep.err(f"{where}: id not a valid slug")
        if q["skill"] not in skill_ids:
            rep.err(f"{where}: unknown skill {q['skill']}")
        if q["domain"] not in domain_ids:
            rep.err(f"{where}: unknown domain {q['domain']}")
        if q["section"] not in section_ids:
            rep.err(f"{where}: unknown section {q['section']}")
        if q.get("subskill") and q["subskill"] not in subskills.get(q["skill"], set()):
            unknown_subskills.add((q["skill"], q["subskill"]))
        if q["lesson_id"] not in lessons:
            rep.err(f"{where}: references missing lesson {q['lesson_id']}")
        if q["exam_id"] != exam_id:
            rep.err(f"{where}: wrong exam_id {q['exam_id']}")
        if not q.get("version"):
            rep.err(f"{where}: missing version")
        by_domain[q["domain"]] = by_domain.get(q["domain"], 0) + 1

        # position + length-tell tracking (multiple-choice style only)
        if q["question_type"] != "student_produced" and q.get("choices"):
            dom = q["domain"]
            cc = q.get("correct_choice")
            pos_counts.setdefault(dom, {})
            pos_counts[dom][cc] = pos_counts[dom].get(cc, 0) + 1
            mc_counts[dom] = mc_counts.get(dom, 0) + 1
            cur = next((c for c in q["choices"] if c["id"] == cc), None)
            if cur:
                longest = max(len(c["text"]) for c in q["choices"])
                if len(cur["text"]) == longest:
                    longest_counts[dom] = longest_counts.get(dom, 0) + 1
                    tied = sum(1 for c in q["choices"] if len(c["text"]) == longest)
                    longest_shared[dom] = longest_shared.get(dom, 0) + 1 / tied
            gk = (q["skill"], q["difficulty"])
            g = group_words.setdefault(gk, {"correct": [], "distractor": []})
            for c in q["choices"]:
                bucket = "correct" if c["id"] == cc else "distractor"
                g[bucket].append(_first_word(c["text"]))

        # placeholder scan
        choice_texts = [c["text"] for c in q.get("choices", [])]
        check_placeholders(rep, where, q.get("prompt"), q.get("explanation"),
                           *choice_texts)

        qtype = q["question_type"]
        if qtype == "student_produced":
            ans = q.get("answer")
            if not ans:
                rep.err(f"{where}: student_produced needs an answer object")
            else:
                if ans["type"] == "numeric":
                    for a in ans["accepted"]:
                        if not _parse_numeric(a):
                            rep.err(f"{where}: accepted answer '{a}' is not numeric")
                    if "value" in ans and not isinstance(ans["value"], (int, float)):
                        rep.err(f"{where}: numeric value must be a number")
                if ans.get("tolerance", 0) < 0:
                    rep.err(f"{where}: negative tolerance")
        else:
            choices = q.get("choices", [])
            cids = [c["id"] for c in choices]
            if len(cids) != len(set(cids)):
                rep.err(f"{where}: duplicate choice ids")
            ctexts = [c["text"].strip() for c in choices]
            if len(choices) != (want := (exam.get("validation") or {}).get("choices", 4)):
                rep.err(f"{where}: {len(choices)} answer choices; this exam has {want}")
            if len(ctexts) != len(set(ctexts)):
                rep.err(f"{where}: duplicate choice texts")
            if q.get("correct_choice") not in cids:
                rep.err(f"{where}: correct_choice not among choices")
            for c in choices:
                if not c.get("rationale", "").strip():
                    rep.err(f"{where}: choice {c['id']} missing rationale")
        if not q.get("explanation", "").strip():
            rep.err(f"{where}: missing explanation")
        if not (10 <= q["estimated_time_seconds"] <= 600):
            rep.err(f"{where}: estimated_time_seconds out of range")

        # near-duplicate detection (prompt + sorted choices + stimulus head +
        # table data + grid-in answer: two items that share a prompt but ask
        # about different numbers are different questions)
        sig_parts = [normalize_prompt(q.get("prompt", ""))]
        sig_parts += sorted(normalize_prompt(t) for t in choice_texts)
        stim = q.get("stimulus") or {}
        if stim.get("text"):
            sig_parts.append(normalize_prompt(stim["text"])[:80])
        if stim.get("table"):
            cells = [str(c) for row in stim["table"].get("rows", []) for c in row]
            sig_parts.append(normalize_prompt(" ".join(cells))[:160])
        if stim.get("figure"):
            sig_parts.append(normalize_prompt(json.dumps(stim["figure"], sort_keys=True))[:160])
        sig_parts += ["image=" + str((p.get("image") or {}).get("id")) for p in source_images.in_question(q)]
        if q.get("answer") is not None:
            sig_parts.append("ans=" + normalize_prompt(str(q["answer"].get("value", ""))))
        sig = "|".join(sig_parts)
        if sig in prompt_index:
            dup_prompts += 1
            rep.err(f"{where}: near-duplicate of {prompt_index[sig]}")
        else:
            prompt_index[sig] = qid

    pictures = [(f"question {qid}", p) for qid, q in questions.items() for p in source_images.in_question(q)]
    frq = CONTENT / "exams" / exam_id / "free_response.json"
    if frq.exists():
        tasks = load_json(frq)
        pictures += [(f"free-response task {t.get('id')}", p) for t in tasks for p in source_images.in_task(t)]
        for problem in free_response.problems(exam_id, tasks, set(subskills)):
            rep.err(problem)
        rep.stats["free_response_tasks"] = len(tasks)
    # Pictures used as sources: the file, its size, its entry in the ledger of rights, its description.
    for problem in source_images.problems(exam_id, pictures, CONTENT.parent):
        rep.err(problem)
    if pictures:
        rep.stats["pictures"] = len({(p.get("image") or {}).get("id") for _, p in pictures})
    for skill, sub in sorted(unknown_subskills):
        rep.warn(f"{skill}: subskill {sub!r} is not listed in skills.yaml")

    if figure_kinds:
        rep.stats["figures"] = dict(sorted(figure_kinds.items(), key=lambda kv: str(kv[0])))
        # the geometry figures of the first exams have no description yet
        rep.stats["figures_without_alt"] = figures_without_alt

    # --- per-lesson checks ---
    variety_flags = 0
    for lid, lesson in lessons.items():
        where = f"lesson {lid}"
        qids = lesson["question_ids"]
        # Variety: a lesson built from generator families must not be one
        # template with the numbers changed. (Authored pools/passages carry no
        # family tag; their variety comes from distinct prompts/stimuli, which
        # the near-duplicate check above already enforces.)
        fams = [family_of(questions[q]) for q in qids if q in questions]
        fams = [f for f in fams if f]
        if len(qids) >= 8 and len(fams) >= len(qids) * 0.5:
            distinct = len(set(fams))
            top = max(fams.count(f) for f in set(fams)) / len(fams)
            if distinct < MIN_FAMILIES_PER_LESSON or top > MAX_FAMILY_SHARE:
                variety_flags += 1
                rep.err(f"{where}: low variety — {distinct} question families, top "
                        f"family {top*100:.0f}% of items (need >= "
                        f"{MIN_FAMILIES_PER_LESSON} and <= {MAX_FAMILY_SHARE*100:.0f}%)")
        if not (8 <= len(qids) <= 25):
            rep.err(f"{where}: has {len(qids)} questions (must be 8-25)")
        if len(qids) != len(set(qids)):
            rep.err(f"{where}: duplicate question ids in list")
        for qid in qids:
            if qid not in questions:
                rep.err(f"{where}: references missing question {qid}")
            elif questions[qid]["lesson_id"] != lid:
                rep.err(f"{where}: question {qid} points to a different lesson")
        for pre in lesson["prerequisite_lesson_ids"]:
            if pre not in lessons:
                rep.err(f"{where}: missing prerequisite lesson {pre}")
        if lesson["difficulty"] not in ("easy", "medium", "hard"):
            rep.err(f"{where}: bad difficulty")
        if not (3 <= lesson["estimated_minutes"] <= 30):
            rep.err(f"{where}: estimated_minutes out of range")

    # --- aggregate requirements ---
    for d, n in sorted(by_domain.items()):
        rep.stats[f"{d}_questions"] = n
    rep.stats["duplicate_prompts"] = dup_prompts
    rep.stats["low_variety_lessons"] = variety_flags
    # exam.yaml may set its own floors (a single-subject course has fewer
    # skills than the SAT): validation.min_lessons / validation.min_questions.
    floors = exam.get("validation") or {}
    min_lessons = int(floors.get("min_lessons", MIN_LESSONS))
    min_questions = int(floors.get("min_questions", MIN_QUESTIONS))
    if len(lessons) < min_lessons:
        rep.err(f"need >= {min_lessons} lessons, found {len(lessons)}")
    if len(questions) < min_questions:
        rep.err(f"need >= {min_questions} questions, found {len(questions)}")
    # exam.yaml may lower the floor for a domain made only of authored items
    # (e.g. ACT reading reuses the shared passage pool): validation.min_per_domain.
    overrides = (exam.get("validation") or {}).get("min_per_domain") or {}
    for d in sorted(domain_ids):
        floor = int(overrides.get(d, MIN_PER_DOMAIN))
        if by_domain.get(d, 0) < floor:
            rep.err(f"need >= {floor} {d} questions, found {by_domain.get(d, 0)}")

    # --- answer-position and length-tell balance ---
    # A well-shuffled bank spreads the correct answer roughly evenly across
    # positions and does not let it stand out as the longest option.
    for dom, total in mc_counts.items():
        if total < 40:
            continue
        share = {k: v / total for k, v in pos_counts.get(dom, {}).items()}
        top = max(share.values()) if share else 0
        rep.stats[f"{dom}_correct_positions"] = {
            k: round(v, 2) for k, v in sorted(share.items())}
        if top > 0.40:
            rep.err(f"{dom}: correct answer is in one position {top*100:.0f}% of the "
                    "time (>40%); shuffle option order")
        elif top > 0.32:
            rep.warn(f"{dom}: correct-answer positions are uneven (top {top*100:.0f}%)")
        longest_rate = longest_counts.get(dom, 0) / total
        rep.stats[f"{dom}_correct_is_longest"] = round(longest_rate, 2)
        # Numeric math answers are often the largest value, so only flag the
        # text-heavy verbal domains where a long correct option is a real tell.
        numeric = {"math", *((exam.get("validation") or {}).get("numeric_domains") or [])}
        # "Pick the longest" helps a guesser only when one option is longest:
        # among four options of one length (four two-digit numbers, say) it
        # picks at random. So a k-way tie counts 1/k, chance is a quarter, and
        # the warning is at a third. The share with ties counted whole is
        # still recorded above; it warned at 45% and fired on Statistics,
        # whose graph questions offer four numbers of the same length.
        shared_rate = longest_shared.get(dom, 0) / total
        rep.stats[f"{dom}_correct_is_longest_ties_shared"] = round(shared_rate, 2)
        if dom not in numeric and shared_rate > 0.33:
            rep.warn(f"{dom}: correct answer is the longest option {shared_rate*100:.0f}% "
                     "of the time (ties shared; chance is 25%); balance distractor lengths")

    # --- per-section answer-wording pattern (first word) ---
    # Flag groups where the correct answer disproportionately starts with one
    # word that the distractors rarely use — a guessable tell.
    from collections import Counter
    wording_flags = 0
    for (skill, diff), g in sorted(group_words.items()):
        n = len(g["correct"])
        if n < 6:
            continue
        word, cnt = Counter(g["correct"]).most_common(1)[0]
        if not word:
            continue
        c_share = cnt / n
        d = g["distractor"]
        d_share = (d.count(word) / len(d)) if d else 0
        if c_share >= 0.6 and d_share < 0.25:
            wording_flags += 1
            rep.warn(
                f"{skill}/{diff}: {c_share*100:.0f}% of correct answers start with "
                f"'{word}' but only {d_share*100:.0f}% of distractors do — "
                "vary answer wording")
    rep.stats["answer_wording_flags"] = wording_flags


def _first_word(text: str) -> str:
    """Lowercased first alphanumeric token of a choice (for pattern detection)."""
    m = re.search(r"[A-Za-z0-9]+", text or "")
    return m.group(0).lower() if m else ""


def _parse_numeric(s):
    s = s.strip()
    if re.fullmatch(r"-?\d+(\.\d+)?", s):
        return True
    if re.fullmatch(r"-?\d+/\d+", s):  # fraction
        return True
    return False


def validate_suite(rep):
    """The SAT, the PSAT and the PSAT 8/9 share no question and no text (content_gen/suite_split.py)."""
    exams = {}
    for exam_id in suite_split.SUITE:
        folder = CONTENT / "exams" / exam_id / "questions"
        exams[exam_id] = [q for path in sorted(folder.glob("**/*.json")) for q in load_json(path)]
    rep.stats.update({f"{exam_id}_questions": len(qs) for exam_id, qs in exams.items()})
    for problem in suite_split.check(exams):
        rep.err(f"{problem} (regenerate all three if one of them is out of date)")


def validate_pictures(rep):
    """No picture is bundled without a record of where it comes from."""
    for name in source_images.orphans(CONTENT.parent):
        rep.err(f"{source_images.FOLDER}/{name} is in no ledger in {source_images.LEDGERS}/")


def available_exams():
    return sorted(d.name for d in (CONTENT / "exams").iterdir()
                  if d.is_dir() and (d / "exam.yaml").exists())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exam", default="all",
                    help="exam id to validate (default: every exam under content/exams/)")
    args = ap.parse_args()
    exams = available_exams() if args.exam == "all" else [args.exam]
    failed = 0
    checks = [(exam_id, partial(validate_exam, exam_id)) for exam_id in exams]
    if set(exams) & set(suite_split.SUITE):
        checks.append(("SAT suite", validate_suite))
    if args.exam == "all":
        checks.append(("picture files", validate_pictures))
    for exam_id, check in checks:
        rep = Report()
        check(rep)
        print(f"Content validation report — {exam_id}")
        print("=" * 40)
        for k, v in rep.stats.items():
            print(f"  {k}: {v}")
        print("-" * 40)
        for w in rep.warnings:
            print(f"  WARN: {w}")
        if rep.errors:
            for e in rep.errors[:100]:
                print(f"  ERROR: {e}")
            more = len(rep.errors) - 100
            if more > 0:
                print(f"  ... and {more} more errors")
            print(f"\n{exam_id}: FAILED with {len(rep.errors)} error(s).\n")
            failed += 1
        else:
            print(f"\n{exam_id}: all content checks passed.\n")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
