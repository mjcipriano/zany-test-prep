"""Shared helpers for the AP (and other course-style) generator modules.

Two kinds of family are built here:

* computed families — plain ``fn(rng, difficulty)`` functions that pick
  parameters, compute the answer and hand :func:`num` / :func:`text` a list of
  ``(wrong value, why it is wrong)`` distractors;
* authored families — :func:`authored` wraps a hand-written pool of items
  (concept questions, source-based history questions) as a family, so the
  lesson builder can round-robin over them like any other family.

Everything goes through math_gen's ``_numeric_mc`` so option counts, distractor
de-duplication and shuffling behave exactly as they do for the SAT and ACT.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction

from .math_gen import _numeric_mc, _poly_str, _table
from .util import num_str

F = Fraction
SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def sup(n) -> str:
    """Superscript digits: sup(12) -> '¹²'."""
    return str(n).translate(SUP)


def sub(n) -> str:
    """Subscript digits: sub(2) -> '₂'."""
    return str(n).translate(SUB)


def m(x) -> str:
    """A number with a typographic minus (Fractions as a/b)."""
    return num_str(x).replace("-", "−")


def sg(x) -> str:
    """'+ 3' / '− 3' for a trailing term."""
    return f"{'+' if x >= 0 else '−'} {num_str(abs(x))}"


def coef(c, sym) -> str:
    """'3x', 'x', '−x', '−2x' (c != 0)."""
    return {1: sym, -1: "−" + sym}.get(c, f"{m(c)}{sym}")


def poly(coeffs, var="x") -> str:
    """coeffs high -> low: poly([3, -2, 5]) -> '3x² − 2x + 5'."""
    s = _poly_str(list(coeffs))
    return s if var == "x" else s.replace("x", var)


def pi(x) -> str:
    """A rational multiple of π: pi(F(3, 2)) -> '3π/2', pi(1) -> 'π', pi(0) -> '0'."""
    x = F(x)
    if x == 0:
        return "0"
    n = {1: "", -1: "−"}.get(x.numerator, m(x.numerator))
    return f"{n}π" + ("" if x.denominator == 1 else f"/{x.denominator}")


def root(n) -> str:
    """Simplified square root of a positive integer: root(12) -> '2√3'."""
    k, r = 1, n
    f = 2
    while f * f <= r:
        while r % (f * f) == 0:
            k, r = k * f, r // (f * f)
        f += 1
    if r == 1:
        return str(k)
    return f"{'' if k == 1 else k}√{r}"


def sig(x, n=3) -> float:
    """Round to n significant figures."""
    if x == 0:
        return 0.0
    return round(x, n - 1 - int(math.floor(math.log10(abs(x)))))


def dec(x, places=2) -> str:
    """A decimal string without trailing zeros: dec(2.50) -> '2.5'."""
    s = f"{x:.{places}f}"
    return s.rstrip("0").rstrip(".") if "." in s else s


def num(rng, prompt, val, wrong, *, sub, why, est=80, tags=(), stim=None, fmt=num_str,
        qtype="multiple_choice"):
    """Multiple choice with a numeric answer. ``wrong`` is a list of
    ``(value, rationale)``; near-miss numbers pad the list when it runs short."""
    return _numeric_mc(rng, prompt, val, wrong, subskill=sub, explanation=why, est=est,
                       tags=list(tags), stimulus=stim, fmt=fmt, qtype=qtype,
                       verify=f"val={fmt(val)}")


def text(rng, prompt, right, wrong, *, sub, why, est=80, tags=(), stim=None,
         qtype="multiple_choice"):
    """Multiple choice over expressions or statements (at least 3 distinct
    wrong options; bring 4 so five-choice exams are covered)."""
    return _numeric_mc(rng, prompt, right, wrong, subskill=sub, explanation=why, est=est,
                       tags=list(tags), stimulus=stim, fmt=str, qtype=qtype, verify=str(right),
                       pad=_perturb(str(right)))


def _perturb(right):
    """Pad callback for :func:`text`: when computed distractors collide (a
    special case made two of them equal), top the list up with copies of the
    right answer whose numbers are nudged."""
    def pad(ds, need):
        seen = {right} | {t for t, _ in ds}
        out = list(ds)
        spots = list(re.finditer(r"\d+", right))
        for delta in (1, 2, -1, 3, 4, 5, 6):
            for sp in spots:
                v = int(sp.group()) + delta
                if v <= 0:
                    continue
                cand = right[:sp.start()] + str(v) + right[sp.end():]
                if cand not in seen:
                    seen.add(cand)
                    out.append((cand, "Recheck the arithmetic step by step."))
                if len(out) >= need:
                    return out
        return out
    return pad


def table(caption, headers, rows):
    return _table(caption, headers, rows)


def passage(body, title=None):
    stim = {"type": "passage", "text": body}
    if title:
        stim["title"] = title
    return stim


def code(body, title="Program"):
    """A program listing, shown in a fixed-width font with its indentation kept."""
    return {"type": "code", "title": title, "text": body}


def pick(rng, d, easy, medium, hard):
    """The value for this difficulty; a list/tuple/range is sampled from."""
    v = {"easy": easy, "medium": medium, "hard": hard}[d]
    return rng.choice(list(v)) if isinstance(v, (list, tuple, range)) else v


def nz(rng, lo, hi):
    """A non-zero integer in [lo, hi]."""
    return rng.choice([v for v in range(lo, hi + 1) if v != 0])


class Item:
    """One hand-written question: ``Item(prompt, right, [(wrong, why), ...], why)``.

    ``stim`` is an optional stimulus dict (see :func:`passage` / :func:`table`).
    """

    __slots__ = ("prompt", "right", "wrong", "why", "stim")

    def __init__(self, prompt, right, wrong, why, stim=None):
        self.prompt, self.right, self.wrong, self.why, self.stim = prompt, right, wrong, why, stim


def authored(name, sub, pools, *, est=60, tags=(), qtype="multiple_choice"):
    """A family that serves hand-written :class:`Item` pools.

    ``pools`` maps difficulty -> list of items. The builder's de-duplication
    keeps drawing until it finds one it has not used, so a lesson never repeats
    an item; a tier's lesson must not be longer than its pools combined.
    """
    def fn(rng, d):
        it = rng.choice(pools[d])
        return text(rng, it.prompt, it.right, list(it.wrong), sub=sub, why=it.why, est=est,
                    tags=tags, stim=it.stim, qtype=qtype)
    fn.__name__ = name
    fn.pool_sizes = {d: len(v) for d, v in pools.items()}
    return fn


def table_of(*groups):
    """Build a FAMILIES table: ``table_of(("skill", [fn, ...]), ...)`` registers
    every family on all three difficulties. A skill may instead give a dict of
    lists, one per difficulty."""
    return {skill: {d: list(fns[d] if isinstance(fns, dict) else fns) for d in ("easy", "medium", "hard")}
            for skill, fns in groups}
