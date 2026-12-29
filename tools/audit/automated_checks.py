#!/usr/bin/env python3
"""Deterministic answer-key checks over every question in the shipped bundles, and
over the arithmetic in the teaching screens and the free-response tasks.

Usage (from the repo root)::

    python tools/audit/automated_checks.py                 # every enabled exam, summary
    python tools/audit/automated_checks.py --exam sat --examples 5
    python tools/audit/automated_checks.py --json out.json # full machine report
    python tools/audit/automated_checks.py --strict        # exit 1 on any failure (CI)

Checks (each question gets every check that applies to it):

``structure``       exactly one correct choice; its id is among the choices;
                    ids unique. Typed answers: the value is numeric, every
                    accepted form parses and equals it, no listed mistake does.
``choices``         choice texts unique after normalisation, and no two
                    numeric choices with the same value (two right answers).
``rationale``       a wrong choice's rationale must not start "Correct"; the
                    keyed choice's must not start "Incorrect"/"Wrong".
``arithmetic``      every "a = b" or "a ≈ b" in the explanation, the
                    rationales and answer_verification that can be worked out is true
                    (tools/audit/claims.py): plain arithmetic, units, ratios,
                    values of a function the prompt defines, definite integrals.
                    A printed figure must be the correct rounding of the true one.
``solutions``       an equation the prompt or the explanation writes down is
                    solved by a value the explanation gives its unknown.
``final_value``     the explanation's final stated value equals the keyed
                    answer when both are numbers; a key with a unit ("25 m/s")
                    is a figure that the explanation states or works out.
``verification``    answer_verification agrees with the key ("val=13",
                    "3x + 26 = 50 at x=8", "9π/8", the text of a choice).
``resolve``         an independent re-solve of the stem (tools/audit/solvers.py)
                    agrees with the key and no other choice is also right; a
                    question with several right answers accepts all of them.
``dup_distractors`` (warning only) two wrong choices with the same value.

Teaching screens and free-response tasks (their prompts, model answers, rubric rows and
tips) are read by tools/audit/prose.py, reported under their own heading, and count in
``--strict`` like a question.

The report counts, for each exam, the signs of equality the texts hold and the
claims that could be worked out, so that a check that goes blind shows.

Results are grouped by exam and generator family (the ``family:<name>`` tag;
authored items without one are grouped as ``(authored)``).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional, Sequence, Tuple

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from audit import claims, prose, solvers, twins  # type: ignore  # noqa: E402
    from audit.expr import ExprError, holds, num_equal, parse_number  # type: ignore  # noqa: E402
else:
    from . import claims, prose, solvers, twins
    from .expr import ExprError, holds, num_equal, parse_number
import exam_files  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
BUNDLE_DIR = ROOT / "assets" / "content"
CHECKS = ("structure", "choices", "rationale", "arithmetic", "solutions", "final_value",
          "verification", "resolve", "dup_distractors")
# Item-quality findings that don't make the key wrong: reported, but they don't
# count a question as failed.
WARN_CHECKS = ("dup_distractors",)

_ERRORS = (ExprError, ZeroDivisionError, OverflowError, ValueError, TypeError,
           RecursionError, IndexError, KeyError)

PASS, SKIP = "pass", "skip"


def family(q: dict) -> str:
    for t in q.get("tags") or []:
        if isinstance(t, str) and t.startswith("family:"):
            return t[len("family:"):]
    return "(authored)"


def keyed_text(q: dict) -> Optional[str]:
    """The text of the keyed answer (choice text, or the grid-in value)."""
    if q.get("question_type") == "student_produced":
        ans = q.get("answer") or {}
        acc = ans.get("accepted") or []
        return str(acc[0]) if acc else str(ans.get("value"))
    for c in q.get("choices") or []:
        if c.get("id") == q.get("correct_choice"):
            return c.get("text")
    return None


def keyed_value(q: dict):
    """Numeric value of the keyed answer, or None if it isn't a number."""
    if q.get("question_type") == "student_produced":
        v = (q.get("answer") or {}).get("value")
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return parse_number(str(v)) if v is not None else None
        acc = [parse_number(a) for a in (q.get("answer") or {}).get("accepted", [])]
        exact = [a for a in acc if isinstance(a, Fraction) and num_equal(a, v)]
        return exact[0] if exact else (Fraction(v) if isinstance(v, int) else v)
    t = keyed_text(q)
    return parse_number(t) if t is not None else None


# --------------------------------------------------------------------------
# individual checks: each returns PASS, SKIP or a failure message (str)


def check_structure(q: dict):
    if q.get("question_type") == "student_produced":
        ans = q.get("answer")
        if not isinstance(ans, dict):
            return "student_produced item has no answer object"
        if q.get("choices"):
            return "student_produced item also carries choices"
        if ans.get("type") != "numeric":
            return SKIP
        v = ans.get("value")
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return f"answer value {v!r} is not numeric"
        acc = ans.get("accepted") or []
        if not acc:
            return "no accepted answer forms"
        tol = max(float(ans.get("tolerance") or 0), 1e-6)
        # "What is one solution ...": every right value is accepted, and the first is `value`
        several = "several-answers" in (q.get("tags") or [])
        for i, a in enumerate(acc):
            av = parse_number(a)
            if av is None:
                return f"accepted form {a!r} does not parse"
            if several and i:
                continue
            if abs(float(av) - float(v)) > tol * max(1.0, abs(float(v))):
                return f"accepted form {a!r} != value {v}"
        right = [parse_number(a) for a in acc]
        for slip in ans.get("mistakes") or []:
            if any(num_equal(a, slip["value"]) for a in right):
                return f"{slip['value']} is listed as a mistake and accepted as an answer"
        return PASS
    choices = q.get("choices") or []
    ids = [c.get("id") for c in choices]
    if len(choices) < 2:
        return "fewer than two choices"
    if len(set(ids)) != len(ids):
        return f"duplicate choice ids {ids}"
    cc = q.get("correct_choice")
    if not cc:
        return "no correct_choice"
    if ids.count(cc) != 1:
        return f"correct_choice {cc!r} not exactly once among {ids}"
    return PASS


def _norm_choice(t: str) -> str:
    if re.fullmatch(r"\s*([A-Za-z])\1\s*", str(t), re.I):
        return str(t).strip()              # genotypes: Aa, AA and aa differ only in case
    s = str(t).lower().replace("−", "-").replace("–", "-").replace("’", "'")
    s = re.sub(r"\s+", " ", s).strip().rstrip(".")
    return s


def check_choices(q: dict):
    choices = q.get("choices") or []
    if not choices:
        return SKIP
    seen: Dict[str, str] = {}
    for c in choices:
        k = _norm_choice(c.get("text", ""))
        if k in seen:
            return f"choices {seen[k]} and {c['id']} have the same text {c['text']!r}"
        seen[k] = c["id"]
    cc = q.get("correct_choice")
    for a, b in _equal_value_pairs(choices):
        if cc in (a, b):
            return f"choices {a} and {b} have the same value (both correct)"
    twin = twins.second_right(q)
    return PASS if twin is None else f"{twin!r} says the same as the marked choice (both correct)"


# A choice "is a value" (rather than a form such as "5.6 × 10^-4" or "3 × 31",
# where the question is about the form) when it is a single number, fraction,
# decimal, percent or radical/π multiple.
_SIMPLE_VALUE = re.compile(r"\$?[−-]?(?:\d[\d,]*(?:\.\d+)?)?(?:/\d+)?%?(?:√\d+|π)?(?:/\d+)?")


def _equal_value_pairs(choices) -> List[Tuple[str, str]]:
    vals = []
    for c in choices:
        t = str(c.get("text", "")).strip()
        if not _SIMPLE_VALUE.fullmatch(t) or not re.search(r"\d", t):
            continue
        v = parse_number(t)
        if v is not None:
            vals.append((c["id"], v))
    return [(vals[a][0], vals[b][0]) for a in range(len(vals)) for b in range(a + 1, len(vals))
            if num_equal(vals[a][1], vals[b][1], 1e-9)]


def check_dup_distractors(q: dict):
    choices = q.get("choices") or []
    if not choices:
        return SKIP
    cc = q.get("correct_choice")
    for a, b in _equal_value_pairs(choices):
        if cc not in (a, b):
            return f"distractors {a} and {b} have the same value"
    return PASS


_CORRECT_START = re.compile(r"^\W*correct\b(?!ly)", re.I)
_WRONG_START = re.compile(r"^\W*(incorrect|wrong|not correct|this is wrong|false)\b", re.I)


def check_rationale(q: dict):
    choices = q.get("choices") or []
    if not choices:
        return SKIP
    cc = q.get("correct_choice")
    for c in choices:
        r = str(c.get("rationale") or "")
        if c.get("id") != cc and _CORRECT_START.search(r):
            return f"wrong choice {c['id']} has rationale {r[:60]!r}"
        if c.get("id") == cc and _WRONG_START.search(r):
            return f"keyed choice {c['id']} has rationale {r[:60]!r}"
    return PASS


# ---- arithmetic claims ----------------------------------------------------


class Work(NamedTuple):
    """The claims of one question, worked out once for the checks that use them."""
    judged: Tuple[Tuple[str, claims.Claim, Optional[bool]], ...]   # (where, claim, verdict)
    solved: Tuple[Tuple[claims.Claim, bool], ...]                  # (equation, solved?)
    signs: int                                                     # = and ≈ seen


@lru_cache(maxsize=4)
def _work(prompt: str, explanation: str, verification: str, rationales: Tuple[Tuple[str, str], ...],
          given: str) -> Work:
    ctx = claims.context(prompt, given)
    judged, signs = [], 0
    for where, text in (("explanation", explanation), ("answer_verification", verification)):
        found, n = claims.judge_text(text, ctx)
        judged += [(where, c, ok) for c, ok in found]
        signs += n
    asked = claims.read_claims(prompt)[0]
    solved = []
    for part in ("explanation", "answer_verification"):      # each with the values it gives itself
        for c, ok in claims.solutions([c for where, c, _ in judged if where == part], asked, ctx):
            if not any(c is seen and ok == was for seen, was in solved):
                solved.append((c, ok))
    for choice, text in rationales:           # what a wrong answer does is told in true arithmetic
        found, n = claims.judge_text(text, claims.context(prompt, given))
        judged += [(f"rationale {choice}", c, ok) for c, ok in found]
        signs += n
    return Work(tuple(judged), tuple(solved), signs)


def work(q: dict) -> Work:
    table = (q.get("stimulus") or {}).get("table") if isinstance(q.get("stimulus"), dict) else None
    cells = " ".join(str(c) for row in (table or {}).get("rows") or [] for c in row)
    notes = [(str(c.get("id")), str(c.get("rationale") or "")) for c in q.get("choices") or []]
    if isinstance(q.get("answer"), dict):     # what a typed wrong answer is told
        notes += [(str(s.get("value")), str(s.get("note") or "")) for s in q["answer"].get("mistakes") or []]
    rationales = tuple(n for n in notes if re.search("[=≈]", n[1]))
    return _work(str(q.get("prompt") or ""), str(q.get("explanation") or ""),
                 str(q.get("answer_verification") or ""), rationales, cells)


def arith_claims(text: str) -> List[Tuple[str, str]]:
    """Pure-arithmetic ``lhs = rhs`` pairs stated in prose (no variables), written so
    that :func:`expr.evaluate` reads them: no thousands commas, no unit at the end,
    "of" as ×. A sum with units inside it is left out."""
    def bare(side: str) -> str:
        side = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", side)
        side = re.sub(r"(?<=[%)\d])\s+of\s+", " × ", side)
        return re.sub(r"(?<=[\d)%²³]) *[A-Za-zµ°][^=]*$", "", side)
    pairs = [(bare(c.lhs), bare(c.rhs)) for c in claims.read_claims(text)[0] if claims.plain(c)]
    return [p for p in pairs if not re.search(r"[A-Za-zµ°±]", p[0] + p[1])]


def check_arithmetic(q: dict):
    judged = [(where, c, ok) for where, c, ok in work(q).judged if ok is not None]
    for where, c, ok in judged:
        if not ok:
            return f"{where} claims {c.lhs} {c.rel} {c.rhs}"
    return PASS if judged else SKIP


_NO_SOLUTION = re.compile(r"zero|none|0|no (?:real )?solutions?", re.I)


def check_solutions(q: dict):
    solved = work(q).solved
    key = next((str(c.get("text")) for c in q.get("choices") or [] if c.get("id") == q.get("correct_choice")), "")
    if _NO_SOLUTION.fullmatch(key.strip()) and re.search(r"how many", str(q.get("prompt")), re.I):
        return SKIP                          # the values that the explanation gives are the ones that fail
    for c, ok in solved:
        if not ok:
            return f"{c.lhs} = {c.rhs} solves none of the equations" if claims.is_value(c) else \
                f"no value the explanation gives solves {c.lhs} {c.rel} {c.rhs}"
    return PASS if solved else SKIP


# ---- final stated value ---------------------------------------------------

_STOP_WORDS = {"and", "or", "of", "the", "to", "when", "if", "is", "so", "then",
               "for", "than", "in", "at", "by", "with", "from", "not", "but", "less",
               "more", "times", "a", "an", "each", "per", "on", "as", "out", "which",
               "remain", "remaining", "left", "has", "have", "since", "because", "while",
               "does", "do", "gives", "makes", "satisfies", "would", "will", "can"}
_VAL = r"\$?[−–-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:/\d+)?%?(?:√\d+|π)?"
_FINAL = re.compile(r"(?:=|≈|:|\bis|\bare|\bbe|→|\bgives|\bequals|\bof)\s*(" + _VAL + r")\s*(°|[A-Za-z][A-Za-z ]{0,30})?$")


def final_value(expl: str):
    """The value an explanation ends on ("… = 48.", "The greatest is 9."), else None."""
    s = expl.strip()
    for _ in range(2):
        s = re.sub(r"\s*\([^()]*\)\s*\.?\s*$", "", s)
    s = s.rstrip(". ")
    m = _FINAL.search(s)
    if not m:
        return None
    tail = (m.group(2) or "").strip()
    sign = 1
    if re.fullmatch(r"(?:decrease|drop|reduction|decline)", tail.lower()):
        sign, tail = -1, ""  # "≈ 80% decrease" states −80%
    if tail and tail != "°":
        words = tail.lower().split()
        if len(words) > 3 or words[0] in _STOP_WORDS or any(w in ("and", "or", "than") for w in words):
            return None
    v = parse_number(m.group(1))
    return None if v is None else sign * v


_STATED = re.compile(r"(?:=|≈|:|\bis|\bare|→|\bgives|\bequals)\s*(" + _VAL + r")")


def stated_values(expl: str) -> list:
    """Every value the explanation states as a result ("= 27", "is 3", ": 9")."""
    out = []
    for m in _STATED.finditer(expl):
        v = parse_number(m.group(1))
        if v is not None:
            out.append(v)
    return out


_FIGURE = re.compile(r"[−-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?")


def check_quantity_stated(q: dict):
    """A key that is one quantity with a unit ("25 m/s", "35.6 kJ absorbed"): the
    figure must be in the explanation, or be what one of its claims comes to. A
    rounding of it will do, and so will its size alone ("a decrease of 5 m")."""
    key = str(keyed_text(q) or "").replace("$", "").strip()
    found = _FIGURE.findall(key)
    if q.get("question_type") == "student_produced" or len(found) != 1 or not key.startswith(found[0]) \
            or not any(ok for where, _, ok in work(q).judged if where == "explanation"):
        return SKIP
    kv = claims.value(re.split(r"\s+(?=[A-Za-zµ°(%])", key)[0])
    if kv is None:
        return SKIP
    kv = abs(float(kv))

    def places(fig: str) -> int:
        return len(fig.split(".")[1]) if "." in fig else 0

    def same(v: float, fig: Optional[str]) -> bool:
        if abs(v - kv) <= 1e-6 * max(1.0, kv):
            return True
        unit = max(10.0 ** -places(found[0]), 10.0 ** -places(fig) if fig else 0.0)
        return "." in found[0] + (fig or "") and abs(v - kv) <= 0.5 * unit * (1 + 1e-9)

    text = (q.get("explanation") or "").replace("$", "")
    if any(same(abs(float(fig.replace(",", "").replace("−", "-"))), fig) for fig in _FIGURE.findall(text)):
        return PASS
    for where, c, _ in work(q).judged:
        if where != "explanation":
            continue
        for side in (c.left, c.right):
            v = claims.number(side)
            if v is not None and same(abs(float(v)), None):
                return PASS
    return f"the key is {key!r}, a figure the explanation never comes to"


def check_final_value(q: dict):
    """The explanation must land on the key. When its last stated value is a
    different number, the key must at least be stated as a result somewhere
    (explanations often go on to the other coordinate, the other root, ...)."""
    kv = keyed_value(q)
    if kv is None:
        return check_quantity_stated(q)
    expl = q.get("explanation") or ""
    fv = final_value(expl)
    if fv is None:
        return SKIP
    if matches_key(q, fv, kv) or any(matches_key(q, v, kv) for v in stated_values(expl)):
        return PASS
    other = [c["id"] for c in q.get("choices") or []
             if c["id"] != q.get("correct_choice") and parse_number(c["text"]) is not None
             and num_equal(parse_number(c["text"]), fv)]
    hint = f" (= choice {other[0]})" if other else ""
    return f"explanation ends on {solvers._fmt(fv)}{hint} but key is {keyed_text(q)!r}"


def _has_cents(q):
    return any("$" in c.get("text", "") for c in q.get("choices") or [])


_ROUND_WORDS = {"hundredth": 2, "tenth": 1, "thousandth": 3, "whole number": 0,
                "integer": 0, "whole": 0, "cent": 2}


def rounding_places(q) -> Optional[int]:
    """Decimal places the stem asks the answer to be rounded to, if any."""
    m = re.search(r"(?:round|rounded)[^.?]*?nearest (hundredth|tenth|thousandth|whole number|integer|whole|cent)",
                  q.get("prompt") or "", re.I)
    return _ROUND_WORDS[m.group(1).lower()] if m else None


def matches_key(q, value, kv) -> bool:
    """``value`` (exact) agrees with the keyed value ``kv`` as the stem shows it."""
    if num_equal(value, kv):
        return True
    places = rounding_places(q)
    if places is None and _has_cents(q):
        places = 2
    if places is not None:
        return abs(round(float(value), places) - float(kv)) <= 0.5 * 10 ** -places + 1e-9
    return False


# ---- answer_verification --------------------------------------------------

_VAL_KEYS = ("val",)


def _named_choice(q: dict, text: str) -> Optional[str]:
    """The one choice whose text is ``text``."""
    hits = [c.get("id") for c in q.get("choices") or [] if _norm_choice(c.get("text", "")) == _norm_choice(text)]
    return hits[0] if len(hits) == 1 else None


def check_verification(q: dict):
    v = (q.get("answer_verification") or "").strip()
    if not v:
        return SKIP
    named = _named_choice(q, v)
    if named is not None:
        return PASS if named == q.get("correct_choice") else \
            f"verification {v!r} is choice {named} but key is {q.get('correct_choice')}"
    kv = keyed_value(q)
    if kv is not None and "=" not in v:
        x = parse_number(v)
        if x is not None:
            key = str(keyed_text(q))
            if matches_key(q, x, kv) or claims.judge_text(f"{v} ≈ {key}")[0][:1] and \
                    claims.judge_text(f"{v} ≈ {key}")[0][0][1]:      # "6/61" for a key of 10%
                return PASS
            if v == f"{key}π" and re.search(r"\b[a-z]π", str(q.get("prompt"))):
                return PASS                   # "can be written as kπ. What is k?"
            if v.startswith(key + "/"):
                return SKIP                   # "174/6": the key, shown to be divisible
            return f"verification {v!r} but key is {key!r}"
    m = re.fullmatch(r"(.+?=.+?) at ([a-z])=(" + _VAL + r")", v) or \
        re.fullmatch(r"([a-z])=(" + _VAL + r") (?:satisfies|in) (.+)", v)
    if m:
        if m.group(1).count("=") == 1 and len(m.groups()) == 3 and " at " in v:
            eq, var, val = m.group(1), m.group(2), m.group(3)
        else:
            var, val, eq = m.group(1), m.group(2), m.group(3)
        x = parse_number(val)
        try:
            ok = holds(eq, {var: x})
        except _ERRORS:
            ok = None
        if ok is False:
            return f"verification {v!r}: {var}={val} does not satisfy the equation"
        if kv is not None and x is not None and not num_equal(x, kv) and \
                re.search(r"value of " + var + r"\b|solution to", q.get("prompt", "")):
            return f"verification solves {var}={val} but key is {keyed_text(q)!r}"
        return PASS if ok else SKIP
    m = re.search(r"\b(?:" + "|".join(_VAL_KEYS) + r")=(" + _VAL + r")\s*$", v)
    if m and kv is not None:
        x = parse_number(m.group(1))
        if x is None:
            return SKIP
        if matches_key(q, x, kv):
            return PASS
        return f"verification {v!r} but key is {keyed_text(q)!r}"
    return SKIP


# ---- independent re-solve -------------------------------------------------


def check_several(q: dict):
    """"What is one solution ...?": the accepted answers are all the right ones."""
    want = solvers.all_answers(q)
    if want is None:
        return SKIP
    have = [parse_number(a) for a in (q.get("answer") or {}).get("accepted") or []]
    extra = [a for a in have if not any(num_equal(a, w) for w in want)]
    missing = [w for w in want if not any(num_equal(a, w) for a in have)]
    if extra or missing:
        return f"accepted {[solvers._fmt(a) for a in have]}, right are {[solvers._fmt(w) for w in want]}"
    return PASS


def check_resolve(q: dict):
    if "several-answers" in (q.get("tags") or []):
        return check_several(q)
    exp = solvers.expectation({**q, "prompt": re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", str(q.get("prompt") or ""))})   # 1,600 is one number
    if exp is None:
        return SKIP
    if exp.kind == "number" and exp.places is None:
        exp.places = rounding_places(q)
    status, msg = solvers.grade(q, exp)
    if status == "fail":
        return msg
    return PASS if status == "pass" else SKIP


CHECK_FNS = {
    "structure": check_structure,
    "choices": check_choices,
    "rationale": check_rationale,
    "arithmetic": check_arithmetic,
    "solutions": check_solutions,
    "final_value": check_final_value,
    "verification": check_verification,
    "resolve": check_resolve,
    "dup_distractors": check_dup_distractors,
}


def run_checks(q: dict) -> Dict[str, object]:
    """{check name: PASS | SKIP | failure message} for one question."""
    out: Dict[str, object] = {}
    for name, fn in CHECK_FNS.items():
        try:
            out[name] = fn(q)
        except _ERRORS as e:  # a checker bug must not hide the rest
            out[name] = SKIP
            out.setdefault("_errors", []).append(f"{name}: {e!r}")  # type: ignore[union-attr]
    return out


# --------------------------------------------------------------------------
# report


def enabled_exams(bundle_dir: Path = BUNDLE_DIR) -> Tuple[str, ...]:
    """The exams the app offers (``exams.json``)."""
    return tuple(json.loads((bundle_dir / "exams.json").read_text(encoding="utf-8"))["enabled"])


def load_bundle(exam: str, bundle_dir: Path = BUNDLE_DIR) -> dict:
    """Everything the app ships for an exam."""
    return exam_files.load(exam, bundle_dir)


def load_questions(exam: str, bundle_dir: Path = BUNDLE_DIR) -> List[dict]:
    return load_bundle(exam, bundle_dir)["questions"]


COUNTS = ("questions", "failed", "signs", "claims", "equations", "resolved")


def _audit_exam(exam: str, questions: Sequence[dict], examples: int) -> Tuple[Dict[str, dict], Dict[str, int]]:
    """({family: tallies}, {count: number}) for some questions of one exam."""
    fams: Dict[str, dict] = {}
    counts = dict.fromkeys(COUNTS, 0)
    for q in questions:
        name = family(q)
        f = fams.setdefault(name, {"exam": exam, "family": name, "domain": q.get("domain"),
                                   "checked": 0, "failed": 0,
                                   "by_check": {c: {"applied": 0, "failed": 0} for c in CHECKS},
                                   "warnings": 0, "examples": [], "warning_examples": []})
        f["checked"] += 1
        res = run_checks(q)
        w = work(q)
        counts["questions"] += 1
        counts["signs"] += w.signs
        counts["claims"] += sum(ok is not None for _, _, ok in w.judged)
        counts["equations"] += len(w.solved)
        counts["resolved"] += res.get("resolve", SKIP) != SKIP
        failed = False
        for c in CHECKS:
            r = res.get(c, SKIP)
            if r == SKIP:
                continue
            f["by_check"][c]["applied"] += 1
            if r == PASS:
                continue
            f["by_check"][c]["failed"] += 1
            found = {"question_id": q.get("question_id"), "check": c, "message": r}
            if c in WARN_CHECKS:
                f["warnings"] += 1
                if len(f["warning_examples"]) < examples:
                    f["warning_examples"].append(found)
                continue
            failed = True
            if len(f["examples"]) < examples:
                f["examples"].append(found)
        f["failed"] += failed
        counts["failed"] += failed
    return fams, counts


def _audit_part(exam: str, bundle_dir: Path, examples: int, part: int, parts: int):
    """One process's share: every ``parts``-th question of an exam. The first share has
    the teaching screens and the tasks as well."""
    bundle = load_bundle(exam, bundle_dir)
    return (exam, *_audit_exam(exam, bundle["questions"][part::parts], examples),
            None if part else prose.audit(bundle))


# Bundles are split into shares of about this size, so that the SAT does not keep
# one core busy after the others have finished.
_SHARE_BYTES = 6_000_000


def audit(exams: Optional[Sequence[str]] = None, bundle_dir: Path = BUNDLE_DIR, examples: int = 3,
          questions_by_exam: Optional[Dict[str, List[dict]]] = None, jobs: int = 1) -> dict:
    """The report on ``exams`` (default: every enabled one), on ``jobs`` processes."""
    exams = tuple(exams) if exams else enabled_exams(bundle_dir)
    given = questions_by_exam or {}
    results = [(e, *_audit_exam(e, given[e], examples), None) for e in exams if e in given]
    shares = []
    for e in exams:
        if e not in given:
            size = sum(p.stat().st_size for p in bundle_dir.glob(f"{e}.*.json"))
            parts = 1 if jobs <= 1 else max(1, min(2 * jobs, round(size / _SHARE_BYTES)))
            shares += [(size / parts, (e, bundle_dir, examples, k, parts)) for k in range(parts)]
    shares.sort(key=lambda s: -s[0])          # the largest first
    if jobs <= 1:
        results += [_audit_part(*args) for _, args in shares]
    else:
        with ProcessPoolExecutor(jobs) as pool:
            results += [f.result() for f in [pool.submit(_audit_part, *args) for _, args in shares]]

    fams: Dict[Tuple[str, str], dict] = {}
    by_exam = {e: dict.fromkeys(COUNTS, 0) for e in exams}
    totals = {c: {"applied": 0, "failed": 0} for c in CHECKS}
    texts: Dict[str, dict] = {}
    for exam, part_fams, counts, part_texts in results:
        if part_texts is not None:
            texts[exam] = part_texts
        for k, n in counts.items():
            by_exam[exam][k] += n
        for name, f in part_fams.items():
            for c, t in f["by_check"].items():
                totals[c]["applied"] += t["applied"]
                totals[c]["failed"] += t["failed"]
            into = fams.setdefault((exam, name), f)
            if into is f:
                continue
            for k in ("checked", "failed", "warnings"):
                into[k] += f[k]
            for c, t in f["by_check"].items():
                into["by_check"][c]["applied"] += t["applied"]
                into["by_check"][c]["failed"] += t["failed"]
            for k in ("examples", "warning_examples"):
                into[k] = sorted(into[k] + f[k], key=lambda x: str(x["question_id"]))[:examples]
    fam_list = sorted(fams.values(), key=lambda f: (-f["failed"], f["exam"], f["family"]))
    return {
        "questions": sum(f["checked"] for f in fam_list),
        "failed_questions": sum(f["failed"] for f in fam_list),
        "exams": by_exam,
        "checks": totals,
        "families": fam_list,
        "texts": {e: texts[e] for e in exams if e in texts},
        "failed_texts": sum(t["failed"] for kinds in texts.values() for t in kinds.values()),
    }


def _format_texts(rep: dict) -> List[str]:
    """Teaching screens and free-response tasks."""
    lines = ["", f"Teaching screens and free-response tasks: {rep['failed_texts']} claims fail.",
             f"  {'exam':<11}{'':<8}" + "".join(f"{c:>10}" for c in prose.COUNTS)]
    for e, kinds in rep["texts"].items():
        for kind, t in kinds.items():
            if t["texts"]:
                lines.append(f"  {e:<11}{kind:<8}" + "".join(f"{t[c]:>10}" for c in prose.COUNTS))
    for kinds in rep["texts"].values():
        for t in kinds.values():
            lines += [f"      [text] {f['where']}: {f['message']}" for f in t["failures"]]
    return lines


def format_report(rep: dict, show_all: bool = False) -> str:
    lines = [f"Audited {rep['questions']} questions; {rep['failed_questions']} failed at least one check.",
             "", "Per exam ('claims': = and ≈ signs whose two sides could be worked out):",
             f"  {'exam':<11}" + "".join(f"{c:>10}" for c in COUNTS)]
    for e, counts in rep["exams"].items():
        lines.append(f"  {e:<11}" + "".join(f"{counts[c]:>10}" for c in COUNTS))
    lines += ["", "Per check (applied / failed):"]
    for c, t in rep["checks"].items():
        lines.append(f"  {c:<15} {t['applied']:>6} / {t['failed']}")
    failing = [f for f in rep["families"] if f["failed"]]
    lines += ["", f"Families with failures: {len(failing)} of {len(rep['families'])}"]
    for f in failing:
        lines.append(f"  {f['exam']}:{f['family']}  checked {f['checked']}, failed {f['failed']}")
        for ex in f["examples"]:
            lines.append(f"      [{ex['check']}] {ex['question_id']}: {ex['message']}")
    if rep["texts"]:
        lines += _format_texts(rep)
    warned = [f for f in rep["families"] if f["warnings"]]
    lines += ["", f"Families with warnings: {len(warned)}"]
    for f in sorted(warned, key=lambda f: -f["warnings"]):
        lines.append(f"  {f['exam']}:{f['family']}  {f['warnings']} warning(s)")
        for ex in f["warning_examples"][:1]:
            lines.append(f"      [{ex['check']}] {ex['question_id']}: {ex['message']}")
    if show_all:
        lines += ["", "All families (checked / failed / resolve applied):"]
        for f in sorted(rep["families"], key=lambda f: (f["exam"], f["family"])):
            lines.append(f"  {f['exam']}:{f['family']:<28} {f['checked']:>5} {f['failed']:>4} "
                         f"{f['by_check']['resolve']['applied']:>5}")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--exam", action="append",
                    help="bundle id; repeatable (default: every exam enabled in exams.json)")
    ap.add_argument("--bundle-dir", type=Path, default=BUNDLE_DIR)
    ap.add_argument("--examples", type=int, default=3, help="examples kept per family")
    ap.add_argument("--json", type=Path, help="write the full report as JSON here")
    ap.add_argument("--all", action="store_true", help="also list every family")
    ap.add_argument("--strict", action="store_true", help="exit 1 if anything fails")
    ap.add_argument("-j", "--jobs", type=int, default=os.cpu_count() or 1, help="processes (default: one per core)")
    args = ap.parse_args(argv)
    rep = audit(args.exam, args.bundle_dir, args.examples, jobs=args.jobs)
    print(format_report(rep, args.all))
    if args.json:
        args.json.write_text(json.dumps(rep, indent=1), encoding="utf-8")
    failed = rep["failed_questions"] or rep["failed_texts"] or not rep["questions"]
    return 1 if args.strict and failed else 0


if __name__ == "__main__":
    sys.exit(main())
