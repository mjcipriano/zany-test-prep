"""Free-response tasks: a prompt, its sources, and a scoring guide the student applies.

The app cannot grade writing or a derivation. It shows the task with a clock, keeps the
student's notes, then shows the scoring guide and a model answer, and the student marks which
points were earned. The tasks are in ``frq_<group>.py`` modules, each with ``ITEMS``, a
dictionary of exam id to a list of

    {"id": "dbq-railroads",               # unique within the exam
     "kind": "Document-Based Question",    # the exam's own name for the task type
     "title": "Railroads and the West", "minutes": 60, "skill": "apush_period_6",
     "calculator": True,                   # optional
     "directions": "...",                  # optional
     "stimulus": {...},                    # optional: any stimulus the app can draw; a "set" for several documents
     "parts": [{"label": "A", "prompt": "...",
                "rubric": [{"points": 1, "text": "what earns the point"}, ...],
                "answer": "a full model answer for this part",
                "answer_stimulus": {...}}],    # optional: a figure shown with the model answer
     "tips": ["..."]}                      # optional: one to three common mistakes

An essay has one part whose rubric has a row per point. A part's points are the sum of its rows.
"""
from __future__ import annotations

import importlib
import json
from pathlib import Path

MODULES = ["frq_history", "frq_science", "frq_math", "frq_social", "frq_english"]
KEYS = {"id", "kind", "title", "minutes", "skill", "calculator", "directions", "stimulus", "parts", "tips"}
NEEDED = KEYS - {"calculator", "directions", "stimulus", "tips"}


def items(exam_id) -> list:
    out = []
    for name in MODULES:
        if (Path(__file__).parent / f"{name}.py").exists():
            out += importlib.import_module(f"{__package__}.{name}").ITEMS.get(exam_id, [])
    return out


def _figure_problems(stim) -> list:
    """Every fault the figure builder's checker finds in a stimulus or the parts of a set."""
    from . import figures
    if not stim:
        return []
    out = list(figures.validate(stim["figure"])) if stim.get("figure") else []
    for part in stim.get("parts", []):
        out += _figure_problems(part)
    return out


def problems(exam_id, tasks, skills=None) -> list:
    """What is wrong with the shape of an exam's tasks, as a list of sentences."""
    bad, seen = [], set()
    for t in tasks:
        where = f"{exam_id} {t.get('id')}"
        if NEEDED - set(t) or set(t) - KEYS:
            bad.append(f"{where}: missing {sorted(NEEDED - set(t))}, unknown {sorted(set(t) - KEYS)}")
            continue
        if t["id"] in seen:
            bad.append(f"{where}: repeated id")
        seen.add(t["id"])
        if skills is not None and t["skill"] not in skills:
            bad.append(f"{where}: unknown skill {t['skill']}")
        if not (isinstance(t["minutes"], int) and 3 <= t["minutes"] <= 90):
            bad.append(f"{where}: minutes")
        if not t["parts"]:
            bad.append(f"{where}: no parts")
        bad += [f"{where}: {e}" for e in _figure_problems(t.get("stimulus"))]
        for p in t["parts"]:
            if set(p) - {"answer_stimulus"} != {"label", "prompt", "rubric", "answer"} or not all(str(p[k]).strip() for k in ("prompt", "answer")):
                bad.append(f"{where} part {p.get('label')}: needs label, prompt, rubric and answer")
            bad += [f"{where} part {p.get('label')}: {e}" for e in _figure_problems(p.get("answer_stimulus"))]
            if not p.get("rubric") or any(set(r) != {"points", "text"} or r["points"] < 1 or not r["text"].strip() for r in p["rubric"]):
                bad.append(f"{where} part {p['label']}: rubric rows need points and text")
    return bad


def write(exam_id, exam_dir) -> None:
    path, tasks = Path(exam_dir) / "free_response.json", items(exam_id)
    if bad := problems(exam_id, tasks):
        raise RuntimeError("\n".join(bad))
    if tasks:
        path.write_text(json.dumps(tasks, indent=2, ensure_ascii=False) + "\n")
    elif path.exists():
        path.unlink()
