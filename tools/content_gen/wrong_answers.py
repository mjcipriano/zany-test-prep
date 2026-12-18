"""Wrong answers written for one question each.

The history and concept generators used to fill a question's wrong options
with the right answers of other questions (another development's cause,
another term's definition). A student could then rule options out by
recognizing where they belonged instead of by knowing the material. The
tables parsed here hold wrong answers written about the development or term
the question asks about: a changed detail, a reversed outcome, a common
mix-up.

History blocks::

    # the headright system
    d: three wrong descriptions | ... | ...
    c: three wrong causes | ... | ...
    e: three wrong effects | ... | ...

Concept blocks::

    term :: wrong definition | wrong definition
"""
from __future__ import annotations


def history(block: str) -> dict:
    out, name = {}, None
    for raw in block.strip().splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("# "):
            name = line[2:].strip()
            assert name not in out, f"twice: {name}"
            out[name] = {}
            continue
        kind, _, rest = line.partition(":")
        assert name and kind in ("d", "c", "e") and kind not in out[name], line
        opts = [p.strip().rstrip(".") for p in rest.split("|")]
        assert len(opts) == 3 and all(opts) and len(set(opts)) == 3, line
        out[name][kind] = opts
    for name, kinds in out.items():
        assert set(kinds) == {"d", "c", "e"}, name
    return out


def concepts(block: str) -> dict:
    out = {}
    for raw in block.strip().splitlines():
        line = raw.strip()
        if not line:
            continue
        term, sep, rest = line.partition("::")
        term = term.strip()
        opts = [p.strip().rstrip(".") for p in rest.split("|")]
        assert sep and term and term not in out, line
        assert len(opts) == 2 and all(opts) and opts[0] != opts[1], line
        out[term] = opts
    return out
