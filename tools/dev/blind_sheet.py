"""Blind reading of hand-written questions: answer first, see the keys afterward.

    python3 tools/dev/blind_sheet.py sheet act essay /tmp/essays
    python3 tools/dev/blind_sheet.py compare /tmp/essays /tmp/essays.ans

`sheet EXAM TAG OUT` writes OUT.txt (stimulus, prompt and options, with no key, note or
explanation) and OUT.ids.json for every question whose tags include TAG, or a tag that
begins with TAG when TAG ends in "*". Read OUT.txt, write one letter per question to a
file, separated by spaces or new lines, and only then run `compare`, which prints each
disagreement with its key and explanation.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

EXAMS = Path(__file__).resolve().parents[2] / "content" / "exams"


def questions(exam):
    for path in sorted((EXAMS / exam / "questions").glob("**/*.json")):
        yield from json.loads(path.read_text())


def shown(value) -> str:
    """Every piece of a stimulus as text, whatever its type."""
    if isinstance(value, dict):
        if "rows" in value and "headers" in value:
            lines = [value.get("caption", "")] + [" | ".join(map(str, r)) for r in [value["headers"], *value["rows"]]]
            return "\n".join(lines)
        if "alt" in value and "kind" in value:              # a figure: its caption and its description
            return f"{value.get('caption', '')}\n{value['alt']}"
        return "\n".join(shown(v) for k, v in value.items() if k != "type")
    if isinstance(value, list):
        return "\n".join(shown(v) for v in value)
    return "" if value is None else str(value)


def sheet(exam, tag, out):
    def wanted(q):
        return any(t.startswith(tag[:-1]) if tag.endswith("*") else t == tag for t in q["tags"])

    groups = {}
    for q in filter(wanted, questions(exam)):
        groups.setdefault(json.dumps(q.get("stimulus"), sort_keys=True), []).append(q)
    lines, ids = [], []
    for stimulus, group in groups.items():
        lines.append("\n=== " + shown(json.loads(stimulus)))
        for q in group:
            ids.append([exam, q["question_id"]])
            lines.append(f"{len(ids)}. {q['prompt']}")
            lines += [f"   {c['id']}) {c['text']}" for c in q.get("choices", [])] or ["   (typed answer)"]
    Path(out + ".txt").write_text("\n".join(lines))
    Path(out + ".ids.json").write_text(json.dumps(ids))
    print(f"{len(ids)} questions on {len(groups)} stimuli: {out}.txt")


def compare(out, answers) -> int:
    ids = json.loads(Path(out + ".ids.json").read_text())
    given = Path(answers).read_text().split()
    if len(given) != len(ids):
        sys.exit(f"{len(given)} answers for {len(ids)} questions")
    bank = {(e, q["question_id"]): q for e in {e for e, _ in ids} for q in questions(e)}
    bad = 0
    for n, (key, letter) in enumerate(zip(ids, given), 1):
        q = bank[tuple(key)]
        keys = [q["correct_choice"]] if q.get("choices") else [str(q["answer"]["value"]), *map(str, q["answer"].get("acceptable", []))]
        if letter not in keys:
            bad += 1
            print(f"\n{n} {q['question_id']}: answered {letter}, key {' or '.join(keys)}\n{q['prompt']}\n{q['explanation']}")
    print(f"{len(ids)} answered, {bad} disagree with the key")
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "sheet":
        sheet(*sys.argv[2:])
    elif len(sys.argv) == 4 and sys.argv[1] == "compare":
        sys.exit(compare(*sys.argv[2:]))
    else:
        sys.exit(__doc__)
