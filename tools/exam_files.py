"""An exam's content as the app ships it: two files in assets/content/.

``<exam>.bundle.json`` has everything the app needs to show Home and play a lesson: the exam,
its skills, the lessons, the lessons' questions and the free-response tasks. ``bank`` in it is the
number of questions in ``<exam>.bank.json``, the practice bank: ten times bigger for the SAT, and
loaded in the background afterwards. ``tools/build_bundle.py`` writes the two; everything else
reads an exam with ``load`` and need not know that there are two.
"""
from __future__ import annotations

import json
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets" / "content"


def paths(exam: str, directory: Path = ASSETS) -> list[Path]:
    """The exam's files that exist, the bundle first."""
    files = [Path(directory) / f"{exam}.bundle.json", Path(directory) / f"{exam}.bank.json"]
    return [p for i, p in enumerate(files) if i == 0 or p.exists()]


def names(directory: Path = ASSETS) -> list[str]:
    """Every exam with a bundle in the directory."""
    return sorted(p.name.split(".")[0] for p in Path(directory).glob("*.bundle.json"))


def load(exam: str, directory: Path = ASSETS) -> dict:
    """The whole exam, as ``build_bundle.build_exam`` made it: lesson questions, then the bank."""
    bundle, *rest = [json.loads(p.read_text(encoding="utf-8")) for p in paths(exam, directory)]
    expected = bundle.pop("bank", 0)
    if not expected:
        return bundle  # everything in one file: a toy exam, or a bundle from before the split
    bank = rest[0] if rest else {}
    if bank.get("content_fingerprint") != bundle["exam"]["content_fingerprint"] \
            or len(bank["questions"]) != expected:
        raise ValueError(f"{exam}: the bundle and the bank do not belong together; "
                         f"run python tools/build_bundle.py --exam {exam}")
    bundle["questions"] = bundle["questions"] + bank["questions"]
    return bundle


def split(whole: dict) -> tuple[dict, dict]:
    """The two files' contents for an exam. The order of the questions is kept."""
    in_lessons = {q for lesson in whole["lessons"] for q in lesson["question_ids"]}
    first = [q for q in whole["questions"] if q["question_id"] in in_lessons]
    bank = [q for q in whole["questions"] if q["question_id"] not in in_lessons]
    if first + bank != whole["questions"]:
        raise ValueError("the practice bank must come after the lessons' questions")
    return ({**whole, "questions": first, "bank": len(bank)},
            {"schema_version": whole["schema_version"], "exam_id": whole["exam"]["exam_id"],
             "content_fingerprint": whole["exam"]["content_fingerprint"], "questions": bank})


def write(whole: dict, directory: Path = ASSETS) -> list[Path]:
    """Writes the exam's two files and returns their paths."""
    exam = whole["exam"]["exam_id"]
    for name, part in zip(("bundle", "bank"), split(whole)):
        (Path(directory) / f"{exam}.{name}.json").write_text(
            json.dumps(part, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return paths(exam, directory)
