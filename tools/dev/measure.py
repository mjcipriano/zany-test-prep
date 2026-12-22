"""Length and shape of hand-written options, before generating.

    python3 tools/dev/measure.py history_sets_apush          # SETS of history_sets_*.py
    python3 tools/dev/measure.py short_texts3_craft          # lists of a short-text batch

Prints how often the right answer is the longest and the shortest of its four (a tie counts as a
share). Both should be near 0.25, and neither above 0.33 (docs/question-rules.md, 3).
"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def options(module):
    """Every question of a module as (list, right, [wrong, ...])."""
    for s in getattr(module, "SETS", []):
        for q in s["questions"]:
            yield s["id"], q[3], [w for w, _ in q[4]]
    for name in ("WORDS", "COMPLETIONS", "EVIDENCE", "IDEAS", "PAIRS", "GRAPHS", "LITERATURE"):
        for row in getattr(module, name, []):
            yield name, row[-3], [w for w, _ in row[-2]]
    for row in getattr(module, "NOTES", []):
        for _, right, wrong in row[3]:
            yield "NOTES", right, [w[0] if isinstance(w, tuple) else w for w in wrong]


def shares(rows):
    out = {}
    for name, right, wrong in rows:
        sizes = [len(right)] + [len(w) for w in wrong]
        for group in (name, "ALL"):
            n, hi, lo = out.get(group, (0, 0.0, 0.0))
            out[group] = (n + 1, hi + (sizes[0] == max(sizes)) / sizes.count(max(sizes)), lo + (sizes[0] == min(sizes)) / sizes.count(min(sizes)))
    return out


if __name__ == "__main__":
    for mod in sys.argv[1:]:
        found = shares(options(importlib.import_module(f"content_gen.{mod}")))
        for group in ([g for g in found if g.isupper()] if len(found) > 9 else found):
            n, hi, lo = found[group]
            print(f"{mod} {group}: {n} questions, right answer longest {hi / n:.2f}, shortest {lo / n:.2f}")
