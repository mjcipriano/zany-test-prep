"""Table-driven question families for concept-heavy AP courses.

A topic is a table of concepts, one per line::

    term | definition | a situation that shows it | a second situation | group

From it come six families, shared out by difficulty (see ``families``): recall
at easy, application at medium, and telling close concepts apart at hard. The
topic's teaching card is built from the same table. ``group`` marks concepts
that are easy to confuse; a topic's ``overlap`` lists pairs that are too close
to be offered against each other at all.
"""
from __future__ import annotations

import functools
import random
import zlib

from . import util
from .ap_core import text
from .teaching_ap import card
from .wrong_concepts import WRONG
from .wrong_more import NEAR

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
    return s if s.startswith("r-selected") else s[0].upper() + s[1:]      # the r is the growth rate, as K is the limit


def parse_overlap(text, rows):
    """``"parent ~ child, child; a ~ b"`` → the set of term pairs that must
    never be offered against each other, because a question about one could
    fairly be answered with the other (a kind of it, or a near-synonym)."""
    terms = {r[0] for r in rows}
    pairs = set()
    for clause in filter(None, (c.strip() for c in text.split(";"))):
        left, right = (p.strip() for p in clause.split("~"))
        for other in (p.strip() for p in right.split(",")):
            assert left in terms and other in terms, f"unknown term in overlap: {clause}"
            pairs.add(frozenset((left, other)))
    return pairs


def _drawn_again(fn):
    """``fn``, drawn again when a term overlaps with so many others that the table has too few
    names left to offer (a central bank beside its own tools)."""
    @functools.wraps(fn)
    def run(rng, d):
        for _ in range(60):
            try:
                return fn(rng, d)
            except IndexError:
                continue
        raise IndexError("too few names that do not overlap")
    return run


def families(rows, prefix, tags, overlap=frozenset(), wrong=None, near=None):
    """Per-difficulty families for one concept table. ``wrong`` maps a term
    to the wrong definitions written for it (see wrong_concepts) and ``near``
    to the near-miss situations written for it (see wrong_more).

    * easy    recall: name the term, choose its meaning, and recognize it in a
              situation when the other options are unrelated concepts
    * medium  application: recognize the concept in a second situation, pick the
              situation that shows a term, state the idea behind a situation
    * hard    discrimination: the same tasks against the concepts most easily
              confused with the right one, and two situations to tell apart
    """
    tags = list(tags)

    row_of = {f: {r[f]: r for r in rows} for f in (0, 1, 2, 3)}

    def means(term):
        """The note on a wrong term: what it does mean."""
        return f"{cap(term)}: {row_of[0][term][1]}."

    def shows(scene):
        """The note on another concept's situation: what it shows."""
        r = row_of[2].get(scene) or row_of[3][scene]
        return f"That situation illustrates “{r[0]}”: {r[1]}."

    def others(rng, row, field, mode):
        """Up to four other rows' ``field``. mode: far, mixed or close."""
        ok = [r for r in rows if r is not row and frozenset((r[0], row[0])) not in overlap]
        same = [r for r in ok if r[4] == row[4]]
        rest = [r for r in ok if r[4] != row[4]]
        rng.shuffle(same)
        rng.shuffle(rest)
        order = rest + same if mode == "far" else same + rest
        if mode == "mixed":
            rng.shuffle(order)
        out = []
        for r in order:
            if r[field] != row[field] and r[field] not in out:
                out.append(r[field])
        return out[:4]

    def definitions(rng, row, mode):
        """Wrong options for a question answered by a definition. Where wrong
        definitions were written for the term, two of the three are those and
        the third is the real definition of a related term. Right definitions
        run a little longer than wrong ones, so now and then the related term
        is picked for having a longer definition still, which brings "pick the
        longest" back to chance. Otherwise all come from other terms."""
        borrowed = others(rng, row, 1, mode)
        authored = list((wrong or {}).get(row[0], ()))
        if not authored:
            return [(cap(w), f"That defines “{row_of[1][w][0]}.”") for w in borrowed]
        if len(authored) >= 3:
            # enough written for this term: nothing is taken from another term, but for a fifth choice
            # where only three were written
            out = [(cap(a), "That changes a key part of the definition.") for a in authored[:util.OPTION_COUNT - 1]]
            if len(out) < util.OPTION_COUNT - 1:
                out.append((cap(borrowed[0]), f"That defines “{row_of[1][borrowed[0]][0]}.”"))
            rng.shuffle(out)
            return out
        close = others(rng, row, 1, "close")
        fit = []
        if len(row[1]) > max(len(a) for a in authored) and rng.random() < 0.25:
            fit = [c for c in close if len(c) > len(row[1])]
        related = (fit or close or borrowed)[0]
        out = [(cap(a), "That changes a key part of the definition.") for a in authored]
        out.append((cap(related), f"That defines “{row_of[1][related][0]}.”"))
        rng.shuffle(out)
        return out

    def define(rng, d):
        r = rng.choice(rows)
        return text(rng, f"{cap(r[1])}. Which term does this describe?", cap(r[0]),
                    [(cap(w), means(w)) for w in others(rng, r, 0, "far")],
                    sub="definitions", tags=tags + ["definition"], why=f"{cap(r[0])}: {r[1]}.")

    def meaning(rng, d):
        r = rng.choice(rows)
        return text(rng, f"Which statement best defines “{r[0]}”?", cap(r[1]), definitions(rng, r, "far"),
                    sub="definitions", tags=tags + ["meaning"], why=f"{cap(r[0])}: {r[1]}.")

    def apply(rng, d):
        r = rng.choice(rows)
        scene, mode = (r[2], "far") if d == "easy" else (r[3], "mixed")
        return text(rng, f"{scene} Which of the following does this best illustrate?", cap(r[0]),
                    [(cap(w), means(w)) for w in others(rng, r, 0, mode)],
                    sub="applications", tags=tags + ["application"],
                    why=f"The situation illustrates “{r[0]}”: {r[1]}.")

    def example(rng, d):
        r = rng.choice(rows)
        f, mode = (2, "mixed") if d == "medium" else (3, "close")
        written = (near or {}).get(r[0], ())[:util.OPTION_COUNT - 1]
        if written:
            # situations written to resemble this term and miss it
            fifth = [(w, shows(w)) for w in others(rng, r, f, "close")[:1]] if len(written) < util.OPTION_COUNT - 1 else []
            return text(rng, f"Which of the following best illustrates “{r[0]}”?", r[f],
                        [(w, f"That situation is close, but it is not “{r[0]}”: {r[1]}.") for w in written] + fifth,
                        sub="applications", tags=tags + ["example"], why=f"{cap(r[0])}: {r[1]}.")
        wrong = others(rng, r, 5 - f, mode)[:2] + others(rng, r, f, mode)
        # one situation from each of the other concepts: two that show the same thing would leave the
        # right one standing alone
        source = lambda w: (row_of[2].get(w) or row_of[3][w])[0]
        seen, picks, spare = {r[0]}, [], []
        for w in dict.fromkeys(wrong):
            (spare if source(w) in seen else picks).append(w)
            seen.add(source(w))
        picks += [w for w in spare if source(w) != r[0]]
        return text(rng, f"Which of the following best illustrates “{r[0]}”?", r[f],
                    [(w, shows(w)) for w in picks[:4]],
                    sub="applications", tags=tags + ["example"], why=f"{cap(r[0])}: {r[1]}.")

    def principle(rng, d):
        r = rng.choice(rows)
        scene, mode = (r[2], "mixed") if d == "medium" else (r[3], "close")
        return text(rng, f"{scene} Which statement describes the idea this situation illustrates?", cap(r[1]),
                    definitions(rng, r, mode),
                    sub="applications", tags=tags + ["principle"],
                    why=f"The situation illustrates “{r[0]}”: {r[1]}.")

    def pair(rng, d):
        """Two situations; name what each one shows. The two are close cousins where possible."""
        for _ in range(60):
            a = rng.choice(rows)
            near = [r for r in rows if r is not a and r[4] == a[4] and frozenset((r[0], a[0])) not in overlap]
            b = rng.choice(near or [r for r in rows if r is not a and frozenset((r[0], a[0])) not in overlap])
            third = others(rng, a, 0, "close")
            third = [t for t in third if t != b[0] and frozenset((t, b[0])) not in overlap]
            if third:
                break
        sa, sb = a[rng.choice((2, 3))], b[rng.choice((2, 3))]
        label = lambda x, y: f"Situation 1: {x}; Situation 2: {y}"
        c = third[0]
        # The four options are a two-by-two grid: Situation 1 is a or c, Situation 2 is
        # b or e. Every name then appears twice in its place, so the options alone do
        # not show the answer. (With one part changed per wrong option, the key was
        # always the option whose two parts recurred most.) The fourth name comes from
        # its own stream, so the rest of the course keeps its questions.
        side = random.Random(zlib.crc32(f"{a[0]}|{b[0]}|{c}".encode()))
        taken = {a[0], b[0], c}
        fourth = [t for t in others(side, b, 0, "close") if t not in taken]
        if not fourth:
            fourth = [r[0] for r in rows if r[0] not in taken and frozenset((r[0], b[0])) not in overlap]
            side.shuffle(fourth)
        e = fourth[0]
        wrong = [(label(a[0], e), f"Situation 1 is named correctly. Situation 2 illustrates “{b[0]}”: {b[1]}."),
                 (label(c, b[0]), f"Situation 2 is named correctly. Situation 1 illustrates “{a[0]}”: {a[1]}."),
                 (label(c, e), f"Neither fits. Situation 1 illustrates “{a[0]},” and Situation 2 illustrates “{b[0]}.”")]
        if util.OPTION_COUNT > 4:              # two names that stand nowhere else, so that no name of the key recurs more
            spare = [r[0] for r in rows if r[0] not in taken | {e} and frozenset((r[0], a[0])) not in overlap
                     and frozenset((r[0], b[0])) not in overlap]
            side.shuffle(spare)
            wrong.append((label(spare[0], spare[1]), f"Neither fits. Situation 1 illustrates “{a[0]},” and Situation 2 illustrates “{b[0]}.”"))
        return text(rng, f"Situation 1: {sa} Situation 2: {sb} Which choice correctly names what each situation illustrates?",
                    label(a[0], b[0]), wrong,
                    sub="comparisons", tags=tags + ["comparison"],
                    why=f"Situation 1 illustrates “{a[0]}”: {a[1]}. Situation 2 illustrates “{b[0]}”: {b[1]}.")

    pair = _drawn_again(pair)
    fns = [define, meaning, apply, example, principle, pair]
    for fn in fns:
        fn.__name__ = f"{prefix}_{fn.__name__}"
        fn.__doc__ = f"{fn.__name__} over {len(rows)} concepts"
    return {"easy": [define, meaning, apply], "medium": [apply, example, principle], "hard": [pair, principle, example]}


def topic(skill, title, intro, block, *, prefix, tags, extra=(), overlap=""):
    """Register a topic: returns ``(skill, {difficulty: families})`` for
    ``table_of`` and stores its teaching card and title. ``extra`` families
    join every difficulty; ``overlap`` is described in parse_overlap."""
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
    by_tier = families(rows, prefix, [prefix] + list(tags), parse_overlap(overlap, rows),
                       wrong=WRONG.get(skill.split("_")[0], {}), near=NEAR.get(skill.split("_")[0], {}))
    return skill, {d: fns + list(extra) for d, fns in by_tier.items()}
