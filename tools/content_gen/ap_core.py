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

import functools
import math
import re
from fractions import Fraction

from . import util
from .math_gen import _numeric_mc, _poly_str, _table
from .util import num_str

F = Fraction
SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def sup(n) -> str:
    """Superscript digits: sup(12) -> '¹²'."""
    return str(n).translate(SUP)


def ep(n) -> str:
    """A power of e as it is written: ep(1) -> 'e', ep(3) -> 'e³'. Writing 'e¹'
    makes an option that is equal to a plain 'e' beside it."""
    return "e" if n == 1 else f"e{sup(n)}"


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
        qtype="multiple_choice", years=None):
    """Multiple choice with a numeric answer. ``wrong`` is a list of
    ``(value, rationale)``; near-miss numbers pad the list when it runs short. A course without
    years in its questions passes ``years=()`` to get commas in 1,000 and more (_numeric_mc)."""
    return _numeric_mc(rng, prompt, val, wrong, subskill=sub, explanation=why, est=est,
                       tags=list(tags), stimulus=stim, fmt=fmt, qtype=qtype,
                       verify=f"val={fmt(val)}", years=years, spread=False)


def text(rng, prompt, right, wrong, *, sub, why, est=80, tags=(), stim=None,
         qtype="multiple_choice", years=None):
    """Multiple choice over expressions or statements (at least 3 distinct
    wrong options; bring 4 so five-choice exams are covered)."""
    return _numeric_mc(rng, prompt, right, wrong, subskill=sub, explanation=why, est=est,
                       tags=list(tags), stimulus=stim, fmt=str, qtype=qtype, verify=str(right),
                       pad=_perturb(str(right)), years=years, spread=False)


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
                rest = right[sp.end():]
                if v == 1 and re.match(r" [a-z]", rest):                     # "1 points" would not agree with its unit
                    continue
                bare = v == 1 and re.match(r"[√πa-zA-Z(]", rest)             # π and √3, not 1π and 1√3
                cand = right[:sp.start()] + ("" if bare else str(v)) + rest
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


class Degenerate(AssertionError):
    """A draw whose numbers leave too few distinct wrong answers."""


def retrying(fn):
    """Draw again when a family's numbers happen to make two of its answers
    equal (a firm whose marginal cost equals its average cost, say)."""
    @functools.wraps(fn)
    def family(rng, d, *args, **kwargs):
        for _ in range(80):
            try:
                return fn(rng, d, *args, **kwargs)
            except Degenerate:
                continue
        return fn(rng, d, *args, **kwargs)
    return family


_NUMBER = re.compile(r"\s*\$?(-?[\d,]*\.?\d+)\s*(%|[^\d\s].*)?")


def _parts(option):
    """(value, text before the number, text after it) for an option that is one
    number with an optional unit, or None."""
    text = str(option).replace("\u2212", "-")
    m = _NUMBER.fullmatch(text)
    return (float(m.group(1).replace(",", "")), text[:m.start(1)], text[m.end(1):]) if m else None


def numeric_values(options):
    """The numbers a set of options states, if every option is one number in
    the same unit ("12%", "$1,200", "35 years"); otherwise None."""
    parts = [_parts(o) for o in options]
    if any(p is None for p in parts) or len({(p[1].strip(), p[2].strip()) for p in parts}) != 1:
        return None
    return [p[0] for p in parts]


_SCALE = ((2, "That is double the answer: check each step of the calculation."),
          (10, "That is ten times too large: check the decimal point."),
          (0.5, "That is half the answer: check each step of the calculation."),
          (0.1, "That is ten times too small: check the decimal point."))
_STEP = ((1, "Follow the program one line at a time: this is off by one."),
         (2, "Follow the program one line at a time: this is off by two."),
         (-1, "Follow the program one line at a time: this is off by one."),
         (-2, "Follow the program one line at a time: this is off by two."))


def _slips(right, r, taken, slips, commas=True):
    """Arithmetic slips of a positive numeric answer, written in the answer's own
    format: (value, text, note). Used only on the side where a family wrote too
    few wrong answers of its own."""
    m = _NUMBER.fullmatch(right.replace("\u2212", "-"))
    digits = m.group(1)
    places = len(digits.split(".")[1]) if "." in digits else 0
    prefix, suffix = right[:right.index(digits[0])], right[m.end(1):]
    out = []
    for step, note in (_SCALE if slips == "scale" else _STEP):
        v = r * step if slips == "scale" else r + step
        if v <= 0 or abs(round(v, places) - v) > 1e-9 or (suffix.strip().startswith("%") and r <= 100 < v):
            continue
        if v == 1 and any(ch.isalpha() for ch in suffix):       # "1 tables" would not agree with its unit
            continue
        v = round(v, places)
        if any(abs(v - t) < 1e-9 for t in taken):
            continue
        out.append((v, f"{prefix}{v:,.{places}f}{suffix}" if commas else f"{prefix}{v:.{places}f}{suffix}", note))
    return out


_NEAR_NOTE = "Close, but not what the numbers give: work the last step again."


def _near(right, r, taken, sign, want, commas=True):
    """Up to ``want`` values one, two or three steps of the answer's leading place
    below (``sign`` -1) or above it, in the answer's own format. They fill a side
    only when doubling, halving and the decimal point could not: an odd whole
    number has no half and no tenth, and without these the right answer would
    almost never be the largest choice."""
    m = _NUMBER.fullmatch(right.replace("\u2212", "-"))
    digits = m.group(1)
    places = len(digits.split(".")[1]) if "." in digits else 0
    prefix, suffix = right[:right.index(digits[0])], right[m.end(1):]
    unit = 10.0 ** math.floor(math.log10(r))
    if sign < 0 and r - unit <= 0:
        unit /= 10                                  # 100 has no "one hundred less"
    unit = max(unit, 10.0 ** -places)
    out = []
    for k in range(1, util.OPTION_COUNT):
        v = round(r + sign * k * unit, places)
        if v <= 0 or (suffix.strip().startswith("%") and r <= 100 < v):
            continue
        if v == 1 and any(ch.isalpha() for ch in suffix):
            continue
        if any(abs(v - t) < 1e-9 for t in taken):
            continue
        out.append((f"{prefix}{v:,.{places}f}{suffix}" if commas else f"{prefix}{v:.{places}f}{suffix}", _NEAR_NOTE))
        taken = [*taken, v]
        if len(out) == want:
            break
    return out


def by_rank(rng, right, wrong, slips="scale"):
    """The wrong answers of a question (three, or four in a course with five choices), chosen so
    that a numeric right answer is as likely to be the smallest option as the largest or one in between.

    Taken in the order written, wrong answers tend to fall on one side of the
    right one, and "never the smallest" becomes a way to guess. A family's own
    wrong answers are used first. Where it wrote too few on one side, a plain
    arithmetic slip fills the place: double, half or a misplaced decimal point
    (``slips="scale"``), or off by one or two for a program's output
    (``slips="step"``).
    """
    n = util.OPTION_COUNT - 1
    right = str(right)
    values = numeric_values([right, *(w for w, _ in wrong)])
    if values is None or len(wrong) < 3:
        return list(wrong[:n])
    r, values = values[0], values[1:]
    below = [pair for pair, v in zip(wrong, values) if v < r]
    above = [pair for pair, v in zip(wrong, values) if v > r]
    if r > 0:
        taken = [r, *values]
        # large numbers are written as the family writes them: "2,500" unless it has a bare "2500" itself
        commas = not any(re.search(r"(?<![\d,.])\d{4,}", o) for o in (right, *(str(w) for w, _ in wrong)))
        for v, option, note in _slips(right, r, taken, slips, commas):
            (below if v < r else above).append((option, note))
            taken.append(v)
        if slips == "scale":
            for side, sign in ((below, -1), (above, 1)):
                if len(side) < n:
                    side.extend(_near(right, r, taken, sign, n - len(side), commas))
    target = rng.randrange(n + 1)           # how many wrong answers sit below the right one
    feasible = [k for k in range(n + 1) if k <= len(below) and n - k <= len(above)]
    if not feasible:
        return list(wrong[:n])
    k = min(feasible, key=lambda k: (abs(k - target), k))
    return below[:k] + above[:n - k]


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
