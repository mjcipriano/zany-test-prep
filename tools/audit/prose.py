"""The arithmetic in what students read besides questions: teaching screens and
free-response tasks.

A wrong worked example does as much harm as a wrong key, so the claims in these texts
are worked out by the same reader and the same rounding rule as those of an explanation
(tools/audit/claims.py). Used by automated_checks.py, which reports them under a heading
of their own and counts them in ``--strict``.

A *passage* is a run of texts read together: what the first ones give (a function, a
table's decimals, a figure worked out and rounded) holds for the later ones.
"""
from __future__ import annotations

from typing import Dict, Iterator, List, NamedTuple, Tuple

from . import claims


class Passage(NamedTuple):
    where: str                          # "apchem-chem-calorimetry-hard, screen 3 (Worked example)"
    setting: str                        # what is given: functions and values are taken from it
    given: str                          # table cells, whose decimals are data
    texts: Tuple[Tuple[str, str], ...]  # (field, text) in reading order


def _strings(value, path: str = "") -> Iterator[Tuple[str, str]]:
    """Every string in a piece of a bundle, with where it stands. Figures are drawn
    from numbers, not read, and are left out."""
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for k, v in value.items():
            if k not in ("figure", "kind", "type", "id", "skill"):
                yield from _strings(v, f"{path} {k}".strip())
    elif isinstance(value, list):
        for i, v in enumerate(value, 1):
            yield from _strings(v, f"{path} {i}")


def cards(bundle: dict) -> Iterator[Passage]:
    """The teaching screens. The card's own body, key points and worked example are read
    as a screen too: older screens repeat them, but nothing says they must."""
    for lesson in bundle.get("lessons") or []:
        card = lesson.get("teaching_card") or {}
        whole = {k: v for k, v in card.items() if k != "screens"}
        for n, screen in enumerate([whole, *(card.get("screens") or [])]):
            name = f"screen {n} ({screen.get('title')})" if n else "card"
            body = str(screen.get("body") or "")
            yield Passage(f"{lesson.get('lesson_id')}, {name}", body, "", tuple(_strings(screen)))


def _cells(stimulus) -> str:
    """The table cells of a stimulus, or of the parts of a set."""
    if not isinstance(stimulus, dict):
        return ""
    rows = (stimulus.get("table") or {}).get("rows") or []
    return " ".join([str(c) for row in rows for c in row] + [_cells(p) for p in stimulus.get("parts") or []])


def tasks(bundle: dict) -> Iterator[Passage]:
    """The free-response tasks: one passage each, since a later part uses earlier results."""
    for task in bundle.get("free_response") or []:
        setting = [t for _, t in _strings(task.get("stimulus") or {})] + \
                  [str(p.get("prompt") or "") for p in task.get("parts") or []]
        texts: List[Tuple[str, str]] = []
        for part in task.get("parts") or []:
            label = f"part {part.get('label')}".strip()
            texts += [(f"{label} {field}", t) for field, t in _strings(part)]
        texts += [(k, t) for k in ("stimulus", "directions", "tips") for _, t in _strings(task.get(k) or "")]
        yield Passage(f"{task.get('id')} ({task.get('title')})", "\n".join(setting),
                      _cells(task.get("stimulus")), tuple(texts))


COUNTS = ("texts", "signs", "claims", "equations", "failed")


def check(passage: Passage) -> Tuple[Dict[str, int], List[dict]]:
    """(counts, failures) for one passage."""
    n = dict.fromkeys(COUNTS, 0)
    bad: List[dict] = []
    ctx = claims.context(passage.setting, passage.given)
    asked = claims.read_claims(passage.setting)[0]
    if claims.stated(asked, ctx):
        asked = []                            # it has solved its equations itself

    def fail(field: str, text: str, message: str) -> None:
        n["failed"] += 1
        bad.append({"where": f"{passage.where}, {field}", "message": message, "text": text})

    for field, text in passage.texts:
        n["texts"] += 1
        judged, signs = claims.judge_text(text, ctx)
        n["signs"] += signs
        for c, ok in judged:
            n["claims"] += ok is not None
            if ok is False:
                fail(field, text, f"claims {c.lhs} {c.rel} {c.rhs}")
        if text.startswith("Slip"):           # "Slip: reading log₃ y = 3 as y = 3"
            continue
        for c, ok in claims.solutions([c for c, _ in judged], [] if text in passage.setting else asked, ctx):
            n["equations"] += 1
            if not ok:
                fail(field, text, f"no value given solves {c.lhs} {c.rel} {c.rhs}")
    return n, bad


def audit(bundle: dict) -> Dict[str, dict]:
    """{"screens": {counts…, "failures": […]}, "tasks": {…}} for one exam. A text that
    several tiers share is checked and reported once."""
    out = {}
    for kind, passages in (("screens", cards(bundle)), ("tasks", tasks(bundle))):
        total: Dict[str, object] = dict.fromkeys(COUNTS, 0)
        failures: List[dict] = []
        seen = set()
        for p in passages:
            fresh = tuple(t for t in p.texts if (p.setting, t[1]) not in seen)
            seen.update((p.setting, t) for _, t in p.texts)
            n, bad = check(p._replace(texts=fresh))
            for k, v in n.items():
                total[k] += v
            failures += bad
        out[kind] = {**total, "failures": failures}
    return out
