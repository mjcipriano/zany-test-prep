"""Table-driven question families for concept-heavy AP courses.

A topic is a table of concepts, one per line::

    term | definition | a situation that shows it | a second situation | group

From it come four families (name the term, choose its meaning, recognise it
in a situation, choose the situation that shows it) and the topic's teaching
card. ``group`` marks concepts that are easy to confuse: easy questions draw
wrong options from other groups, hard ones from the same group.
"""
from __future__ import annotations

from .ap_core import text
from .teaching_ap import card

CARDS = {}      # skill id -> teaching card, filled by topic()
ROWS = {}       # skill id -> parsed concept rows
TITLES = {}     # skill id -> title


def parse(block):
    rows = []
    for line in block.strip().splitlines():
        parts = tuple(p.strip() for p in line.split("|"))
        assert len(parts) == 5 and all(parts), line
        rows.append(parts)
    assert len({r[0] for r in rows}) == len(rows), "duplicate term"
    return rows


def cap(s):
    return s[0].upper() + s[1:]


def _others(rng, rows, row, field, d, close):
    """Up to four other rows' ``field``: nearest concepts first when ``close``."""
    same = [r for r in rows if r is not row and r[4] == row[4]]
    rest = [r for r in rows if r is not row and r[4] != row[4]]
    rng.shuffle(same)
    rng.shuffle(rest)
    if d == "easy":
        order = rest + same
    elif d == "hard" and close:
        order = same + rest
    else:
        order = same + rest
        rng.shuffle(order)
    out = []
    for r in order:
        if r[field] != row[field] and r[field] not in out:
            out.append(r[field])
    return out[:4]


def families(rows, prefix, tags):
    tags = list(tags)

    def define(rng, d):
        r = rng.choice(rows)
        return text(rng, f"{cap(r[1])}. Which term does this describe?", cap(r[0]),
                    [(cap(w), "That term has a different meaning.") for w in _others(rng, rows, r, 0, d, True)],
                    sub="definitions", tags=tags + ["definition"], why=f"{cap(r[0])}: {r[1]}.")

    def meaning(rng, d):
        r = rng.choice(rows)
        return text(rng, f"Which statement best defines “{r[0]}”?", cap(r[1]),
                    [(cap(w), "That describes a different concept.") for w in _others(rng, rows, r, 1, d, True)],
                    sub="definitions", tags=tags + ["meaning"], why=f"{cap(r[0])}: {r[1]}.")

    def apply(rng, d):
        r = rng.choice(rows)
        scene = r[rng.choice((2, 3))]
        return text(rng, f"{scene} Which of the following does this best illustrate?", cap(r[0]),
                    [(cap(w), "The situation does not show that.") for w in _others(rng, rows, r, 0, d, False)],
                    sub="applications", tags=tags + ["application"],
                    why=f"The situation shows {r[0]}: {r[1]}.")

    def example(rng, d):
        r = rng.choice(rows)
        f = rng.choice((2, 3))
        wrong = _others(rng, rows, r, 5 - f, d, False)[:2] + _others(rng, rows, r, f, d, False)
        seen, picks = {r[f]}, []
        for w in wrong:
            if w not in seen:
                seen.add(w)
                picks.append(w)
        return text(rng, f"Which of the following best illustrates “{r[0]}”?", r[f],
                    [(w, "That situation shows a different concept.") for w in picks[:4]],
                    sub="applications", tags=tags + ["example"],
                    why=f"{cap(r[0])}: {r[1]}.")

    fns = [define, meaning, apply, example]
    for fn in fns:
        fn.__name__ = f"{prefix}_{fn.__name__}"
        fn.__doc__ = f"{fn.__name__} over {len(rows)} concepts"
    return fns


def topic(skill, title, intro, block, *, prefix, tags, extra=()):
    """Register a topic: returns ``(skill, families)`` for ``table_of`` and
    stores its teaching card and title."""
    rows = parse(block)
    assert len(rows) >= 8, f"{skill}: {len(rows)} concepts"
    point = lambda r: f"{cap(r[0])}: {r[1]}."
    first = rows[0]
    CARDS[skill] = card(
        title, intro, [point(r) for r in rows[:4]],
        f"{first[2]} This illustrates “{first[0]}”: {first[1]}.",
        ("More key ideas", "These are easy to mix up, so learn what sets each one apart.",
         [point(r) for r in rows[4:8]]))
    TITLES[skill] = title
    ROWS[skill] = rows
    return skill, families(rows, prefix, [prefix] + list(tags)) + list(extra)
