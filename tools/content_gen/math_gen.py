"""Original SAT/ACT-style Math question generators (item families).

Every skill exposes several *families* per difficulty in ``FAMILIES`` (see
``registry.py`` for the contract). A family is one recognizable question form;
the lesson builder round-robins across families so a lesson reads like a real
test section instead of one template with new numbers.

Every item is constructed so the answer is computed (not authored), which makes
correctness machine-checkable; ``answer_verification`` carries the check.
Distractors model specific student errors and each carries a rationale. All
wording is original.

Conventions
-----------
* ``fn.sat_only = True``  -> grid-in (student_produced) families; the ACT has none.
* ``fn.small_space = True`` -> the family has a deliberately small item space
  (special triangles, trig ratios from Pythagorean triples, ...).
* Multiple-choice items supply at least 4 distractors where a natural 4th exists
  so they work with ``util.OPTION_COUNT`` of 4 (SAT) or 5 (ACT); numeric items
  are padded to ``OPTION_COUNT - 1`` distractors automatically.
"""
from __future__ import annotations

import math
import random
import re
import statistics as _stats
import zlib
from fractions import Fraction

from . import util
from .rw_gen import by_length
from .util import (mc, spr, num_str, shuffle_with_correct, pad_numeric_distractors, bracket as _br, count as _count, factor as _factor, factors as _factors,
                   joined as _joined, one as _one, plugged as _plugged, shifted as _sh, term as _t)


# --------------------------------------------------------------------------- #
# Shared helpers (also used by math_extra.py and math_act.py)
# --------------------------------------------------------------------------- #
NAMES = ["Maya", "Liam", "Aria", "Noah", "Priya", "Diego", "Ivy", "Omar",
         "Lena", "Theo", "Zoe", "Caleb", "Nina", "Ravi", "Sora", "Jonas",
         "Amara", "Felix", "Hana", "Mateo", "Keiko", "Tariq", "Elena", "Kwame",
         "Sofia", "Arjun", "Mila", "Dmitri", "Yara", "Lucas", "Imani", "Oscar"]


def _names():
    return NAMES


def _m(n):
    """Render a number with a typographic minus sign."""
    return num_str(n).replace("-", "−")


def _pm(b):
    """'+ 5' / '− 5' for a trailing constant."""
    return f"{'+' if b >= 0 else '−'} {num_str(abs(b))}"


def _lin(m, b, var="x"):
    """'3x + 5', '−x − 2', 'x', '7' (no zero terms, no unit coefficients)."""
    parts = []
    if m != 0:
        if m == 1:
            parts.append(var)
        elif m == -1:
            parts.append("−" + var)
        else:
            parts.append(f"{_m(m)}{var}")
    if b != 0 or not parts:
        parts.append(_pm(b) if parts else _m(b))
    return " ".join(parts)


def _coef(a, var="x"):
    return _lin(a, 0, var)


def _ask(rng, eq, var="x"):
    """Varied stems for 'solve this equation' items."""
    return rng.choice([
        f"If {eq}, what is the value of {var}?",
        f"What value of {var} satisfies the equation {eq}?",
        f"{eq}\nWhat is the solution to the given equation?",
        f"Which of the following is the solution to the equation {eq}?",
        f"In the equation {eq}, what is the value of {var}?",
        f"{eq}\nWhat value of {var} makes the equation true?",
    ])


def _spr_num(prompt, value, **kw):
    """spr() for ints or Fractions; terminating fractions also accept a decimal."""
    # A grid-in has no options, so a stem written for multiple choice is reworded.
    prompt = prompt.replace("Which of the following is the solution to",
                            "What is the solution to")
    prompt = util.grouped(prompt)
    if kw.get("explanation"):
        kw["explanation"] = util.grouped(kw["explanation"])
    if isinstance(value, Fraction):
        if value.denominator == 1:
            value = int(value)
        else:
            acc = [num_str(value)]
            d = value.denominator
            while d % 2 == 0:
                d //= 2
            while d % 5 == 0:
                d //= 5
            if d == 1:
                acc.append(num_str(float(value)))
            kw.setdefault("accepted", [a for a in acc if util.fits_field(a)] or acc)
            value = float(value)
    return spr(prompt, value, **kw)


def _need():
    return util.OPTION_COUNT - 1


_RADICAL_RE = re.compile(r"^([−-])?(\d+)?(?:√(\d+))?(?:/(\d+))?$")


def _radical_value(text):
    """Value of a simple 'a√b/c' / '√b' / 'a/c' / 'a' string (rounded), else None."""
    m = _RADICAL_RE.match(str(text).strip())
    if not m or not (m.group(2) or m.group(3)):
        return None
    sign, coef, rad, den = m.groups()
    v = (int(coef) if coef else 1) * (math.sqrt(int(rad)) if rad else 1) / (int(den) if den else 1)
    return round(-v if sign else v, 9)


def _size(text):
    """The number that a numeric option shows: '−3/4', '$1,250.50' or '35%'."""
    return Fraction(re.sub(r"[^0-9./-]", "", str(text).replace("−", "-")))


def _spread(prompt, correct, ds, need):
    """``need`` of a family's wrong numbers. Taken in the order written they lie in the same places around the
    right one in every draw, so that the second smallest option was right each time in 40 types; where a family
    wrote more than enough, the place of the right one is drawn first, and each side is filled in the order written.
    The place comes from the prompt, not from the family's stream: the numbers of the question stay as they are."""
    if len(ds) <= need:
        return ds
    at = _size(correct)
    below = [d for d in ds if _size(d[0]) < at]
    above = [d for d in ds if _size(d[0]) > at]
    places = [k for k in range(need + 1) if k <= len(below) and need - k <= len(above)]
    if not places:
        return ds[:need]
    k = places[zlib.crc32(prompt.encode()) % len(places)]
    chosen = below[:k] + above[:need - k]
    return [d for d in ds if d in chosen]


def _numeric_mc(rng, prompt, correct, distractor_specs, *, subskill, explanation,
                est=70, tags=None, fmt=num_str, verify=None,
                qtype="multiple_choice", correct_note="Correct.", stimulus=None,
                pad=None, years=(), spread=True):
    """Assemble a multiple-choice item with deduped distractors.

    ``correct`` may be a number (int/float/Fraction) or a string (expression,
    statement, '12π', ...). Numeric answers are padded with near-miss values up
    to ``OPTION_COUNT - 1`` distractors; string answers must bring at least 3
    distinct distractors (4 preferred) or a ``pad(ds, n)`` callback. Numbers of
    1,000 and more get their comma here; ``years`` names those that are years, and with
    None the text stays as it is (history and economics are full of years). The AP courses
    choose their wrong numbers themselves (``ap_core.by_rank``) and pass ``spread=False``.
    """
    need = _need()
    seen = {fmt(correct)}
    # Also dedupe by VALUE for plain radical/number strings ("2√4" is "4", "√100"
    # is "10"): two equal-valued choices are either two right answers or a
    # giveaway pair (automated_checks' choices / dup_distractors checks).
    seen_vals = {v for v in (_radical_value(fmt(correct)),) if v is not None}
    ds = []
    for val, rat in distractor_specs:
        s = fmt(val)
        if s in seen or not s:
            continue
        v = _radical_value(s)
        if v is not None and v in seen_vals:
            continue
        seen.add(s)
        if v is not None:
            seen_vals.add(v)
        ds.append((s, rat))
    numeric = isinstance(correct, (int, float, Fraction)) and not isinstance(correct, bool)
    if len(ds) < need:
        if pad is not None:
            ds = pad(ds, need)
        elif numeric:
            given = {t for t, _ in ds}
            size = _size(fmt(correct))
            ds = [(t, why) if t in given else (t, _too_far(_size(t) < size)) for t, why in pad_numeric_distractors(rng, correct, ds, need, fmt)]
    if len(ds) < min(3, need):
        raise RuntimeError(
            f"could not build enough distinct distractors for correct={correct!r}")
    ds = _spread(prompt, fmt(correct), ds, need) if spread and numeric and pad is None else ds[:need]
    if numeric and pad is None and len(ds) == need:
        ds = _extreme_distractors(rng, prompt, correct, distractor_specs, ds, need, fmt) or ds
    options, ci, rats = shuffle_with_correct(rng, (fmt(correct), correct_note), ds)
    commas = (lambda text: text) if years is None else lambda text: util.grouped(text, years)
    return mc(commas(prompt), list(map(commas, options)), ci, list(map(commas, rats)), subskill=subskill, explanation=commas(explanation),
              qtype=qtype, est=est, tags=tags, verify=verify, stimulus=stimulus)


_PLAIN_NUMBER = re.compile(r"^[−-]?\$?\d[\d,]*(\.\d+)?%?$")


# How often an eligible numeric item is rebuilt so that the right answer is the
# largest / the smallest choice, by number of wrong answers shown. Families list
# slips on both sides of the answer, so left alone the right answer sits in the
# middle: the largest choice was right about 12% of the time with four choices
# and 6% with five (chance: 25% and 20%). These rates bring both ends close to
# chance, so "never the biggest number" stops being a usable guess.
_EXTREME_RATE = {3: (0.15, 0.0), 4: (0.24, 0.07)}
_SINGLE_VALUE = re.compile(r"\b(what is|what was|what will|how many|how much|how long|how far|how fast|find the|"
                           r"calculate|compute|determine the)\b", re.I)
_MANY_VALUES = re.compile(r"which of the following|could|possible|a solution|satisf|\bnot\b|one of|must|approximate|"
                          r"\babout\b|closest|estimate|nearest|at least|at most|greater|less than|maximum|minimum|"
                          r"largest|smallest|greatest|least|\bor\b|except|true|between|range|interval", re.I)


def _put(c, v):
    """The term c·v with v put in for its letter: '3(5)', '−2(−4)', and for c = ±1 '5', '−(−4)'."""
    if abs(c) != 1:
        return f"{_m(c)}({_m(v)})"
    return _m(v) if c == 1 else f"−{_br(v)}"


def _too_far(below):
    """The note on a wrong number that no particular mistake leads to."""
    return f"This is too {'small' if below else 'large'}. Compare your steps with the explanation to see where the difference comes in."


def _near_values(rng, correct, taken, count, below):
    """``count`` invented wrong values on one side of ``correct``, spaced like
    the family's own wrong answers and kept inside the same kind of number
    (whole, positive, a proportion below 1). Returns [] if that cannot be done."""
    gaps = sorted({abs(v - correct) for v in taken if v != correct})
    if not gaps:
        return []
    step = gaps[0]
    whole = all(isinstance(v, int) or (isinstance(v, Fraction) and v.denominator == 1) or
                (isinstance(v, float) and v == int(v)) for v in list(taken) + [correct])
    if whole:
        step = max(1, int(step))
    positive = correct > 0 and all(v >= 0 for v in taken)
    proportion = 0 < correct < 1 and all(0 <= v <= 1 for v in taken)
    out = []
    for k in rng.sample(range(1, 9), 8):
        v = correct - step * k if below else correct + step * k
        if isinstance(v, float):
            v = round(v, 6)
        if (positive and v <= 0) or (proportion and not 0 < v < 1) or v in taken or v in out:
            continue
        if positive and correct >= 10 and not correct <= 3 * v <= 9 * correct:         # nobody believes a perimeter of 4 beside 84
            continue
        out.append(v)
        if len(out) == count:
            return out
    return []


def _extreme_distractors(rng, prompt, correct, specs, ds, need, fmt):
    """Now and then, a set of wrong answers that leaves the right one largest
    (or smallest); None to keep the family's own set. See ``_EXTREME_RATE``."""
    hi, lo = _EXTREME_RATE.get(need, (0.0, 0.0))
    u = rng.random()                     # drawn for every numeric item, so the stream does not depend on eligibility
    if u >= hi + lo or not _SINGLE_VALUE.search(prompt) or _MANY_VALUES.search(prompt):
        return None
    values = [v for v, _ in specs]
    if not all(isinstance(v, (int, float, Fraction)) and not isinstance(v, bool) for v in values):
        return None
    if not _PLAIN_NUMBER.match(fmt(correct)) or not all(_PLAIN_NUMBER.match(t) for t, _ in ds):
        return None
    want_largest = u < hi
    side = [(v, r) for v, r in specs if (v < correct if want_largest else v > correct)]
    seen, keep = {fmt(correct)}, []
    for v, r in side:
        if fmt(v) not in seen:
            seen.add(fmt(v))
            keep.append((fmt(v), r))
    keep = keep[:need]
    if not keep:                         # never three invented numbers: a slip the student may have made must be there
        return None
    if len(keep) < need:
        extra = _near_values(rng, correct, set(values), need - len(keep), below=want_largest)
        extra = [v for v in extra if fmt(v) not in seen and _PLAIN_NUMBER.match(fmt(v))]
        if len(extra) < need - len(keep) or len({fmt(v) for v in extra}) < len(extra):
            return None
        keep += [(fmt(v), _too_far(v < correct)) for v in extra]
    return keep


def _text_mc(rng, prompt, correct, distractors, **kw):
    """Multiple choice over expressions/statements (strings)."""
    return _numeric_mc(rng, prompt, correct, distractors, fmt=str, **kw)


def _pow_distractors(rng, base, exp, specs, n=None):
    """Distinct power-string distractors (≠ base^exp), topped up with nearby
    exponents so string-answer items always have enough options."""
    n = n or _need()
    correct = f"{base}^{exp}"
    size = lambda s: Fraction(int(s.split("^")[0])) ** int(s.split("^")[1])       # 9^8 and 3^16 are one number
    seen = {size(correct)}
    out = []
    for s, rat in specs:
        if size(s) not in seen:
            seen.add(size(s))
            out.append((s, rat))
    k = 1
    while len(out) < n:
        for cand in (exp + k, exp - k):
            s = f"{base}^{cand}"
            if size(s) not in seen:
                seen.add(size(s))
                out.append((s, f"The exponent is too {'small' if cand < exp else 'large'}."))
                if len(out) == n:
                    break
        k += 1
    return out[:n]


def _pi_distractors(correct_coef, specs, n=None):
    """Distinct '<coef>π' distractors (≠ correct), topped up with nearby
    coefficients so π-string answers always have enough distinct options."""
    n = n or _need()
    seen = {correct_coef}
    out = []
    for coef, rat in specs:
        if coef not in seen and coef > 0:
            seen.add(coef)
            out.append((_t(coef, "π"), rat))
    k = 1
    while len(out) < n:
        for c in (correct_coef + k, correct_coef - k):
            if c > 0 and c not in seen:
                seen.add(c)
                out.append((_t(c, "π"), _too_far(c < correct_coef)))
                if len(out) == n:
                    break
        k += 1
    return out[:n]


_PRIMITIVE = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41),
              (12, 35, 37), (11, 60, 61), (28, 45, 53), (33, 56, 65), (16, 63, 65), (48, 55, 73)]


def _pyth_triple(rng, max_c=41):
    triples = sorted({(a * k, b * k, c * k) for a, b, c in _PRIMITIVE for k in range(1, 13)})
    return rng.choice([t for t in triples if t[2] <= max_c])


def _tri_fig(a, b, c, angle=None, caption="Right triangle"):
    """Right-triangle figure: a = base, b = vertical leg, c = hypotenuse; the
    acute angle label sits at the bottom-right vertex (between a and c)."""
    fig = {"kind": "right_triangle", "caption": caption,
           "labels": {"a": str(a), "b": str(b), "c": str(c)}}
    if angle:
        fig["angle"] = angle
    return {"type": "figure", "figure": fig}


def _table(caption, headers, rows):
    return {"type": "table", "table": {"caption": caption, "headers": headers,
                                       "rows": [[str(x) for x in r] for r in rows]}}


def _dec(v):
    """A terminating Fraction as a plain decimal (81/4 -> "20.25"); else num_str."""
    if isinstance(v, Fraction) and v.denominator != 1:
        d = v.denominator
        for p in (2, 5):
            while d % p == 0:
                d //= p
        if d == 1:
            return f"{float(v):g}" if abs(v) < 10 ** 6 else num_str(v)
    return num_str(v)


def _rounded(v, places=0):
    """A number rounded as students do, a half going up: _rounded(Fraction(25, 2)) -> 13."""
    shift = 10 ** places
    n = math.floor(Fraction(v) * shift + Fraction(1, 2))
    return n // shift if n % shift == 0 else n / shift


def _is(v, places=2):
    """'= 4.5' for a value that ends within ``places`` decimals, '≈ 4.33' for one that does not."""
    r = _rounded(v, places)
    return f"{'=' if Fraction(str(r)) == Fraction(v) else '≈'} {_m(r)}"


def _money(v):
    if isinstance(v, Fraction):
        v = float(_rounded(v, 2))
    if isinstance(v, float) and not v.is_integer():
        return f"${v:,.2f}"
    return f"${int(v):,}"


def _ordinal(n):
    return {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth",
            6: "sixth", 7: "seventh", 8: "eighth", 9: "ninth", 10: "tenth"}.get(
        n, util.ordinal(n))


def _dispatch(table, skill):
    """Legacy entry point: pick a random family for the skill/difficulty."""
    from . import registry

    def fn(rng: random.Random, difficulty: str):
        fams = table[skill][difficulty]
        return registry.run_family(rng.choice(fams), rng, difficulty)
    fn.__name__ = skill
    return fn


def _undo(b):
    """The step that removes the constant of ax + b: 'Subtract 9', or 'Add 9' for −9."""
    return f"{'Subtract' if b > 0 else 'Add'} {_m(abs(b))}"


def _last_step(k, right, x, var="x"):
    """The end of a solution: '3x = 12. Divide by 3: x = 4.', 'x = 4.' or '−x = 4, so x = −4.'"""
    if k == 1:
        return f"{var} = {_m(x)}."
    if k == -1:
        return f"{_t(k, var)} = {_m(right)}, so {var} = {_m(x)}."
    return f"{_t(k, var)} = {_m(right)}. Divide by {_m(k)}: {var} = {_m(x)}."


# --------------------------------------------------------------------------- #
# linear_equations
# --------------------------------------------------------------------------- #
def le_two_step(rng, d):
    """Solve ax + b = c (ints -> negatives -> fractions/decimals)."""
    if d == "easy":
        a, x, b = rng.randint(2, 12), rng.randint(2, 20), rng.randint(1, 40)
        c = a * x + b
        eq = f"{_lin(a, b)} = {c}"
        expl = (f"Subtract {b} from both sides: {a}x = {c - b}. Divide by {a}: "
                f"x = {x}.")
        ds = [(c - b, f"This is {a}x, not x; divide it by {a}."),
              (Fraction(c + b, a), f"Subtract {b} on both sides; this adds it."),
              (Fraction(c, a), f"Subtract {b} before dividing."),
              (c - b - a, f"This subtracts {a}. The {a} multiplies x, so divide by it.")]
    elif d == "medium":
        a = rng.choice([-1, 1]) * rng.randint(2, 12)
        x = rng.choice([v for v in range(-15, 16) if v != 0])
        b = rng.choice([v for v in range(-40, 41) if v != 0])
        c = a * x + b
        eq = (f"{_lin(a, b)} = {_m(c)}" if rng.random() < 0.6
              else f"{_m(c)} = {_lin(a, b)}")
        expl = f"{_undo(b)} on both sides: {_last_step(a, c - b, x)}"
        ds = [(-x, "Sign error when dividing by the coefficient."),
              (c - b, f"This is {_m(a)}x; divide by {_m(a)}."),
              (Fraction(c + b, a), f"{_undo(b)} on both sides; this does the opposite."),
              (Fraction(c, a) - b, f"{_undo(b)} before dividing by {_m(a)}, or divide the {_m(b)} as well.")]
    else:
        kind = rng.choice(["frac_coef", "decimal", "frac_answer"])
        if kind == "frac_coef":
            n = rng.randint(2, 9)
            k = rng.choice([v for v in range(-12, 13) if v != 0])
            x = n * k
            b = rng.choice([v for v in range(-20, 21) if v != 0])
            c = k + b
            eq = f"x/{n} {_pm(b)} = {_m(c)}"
            expl = f"{_undo(b)} on both sides: x/{n} = {_m(c - b)}. Multiply both sides by {n}: x = {_m(x)}."
            ds = [(k, f"This is x/{n}; multiply by {n} to get x."),
                  (Fraction(k, n), f"Multiply by {n}; don't divide again."),
                  (n * (c + b), f"{_undo(b)} on both sides; this does the opposite."),
                  (n * c - b, f"This multiplies {_m(c)} by {n} but not the {_m(b)}.")]
        elif kind == "decimal":
            a = rng.choice([0.2, 0.4, 0.5, 0.6, 0.8, 1.2, 1.5, 2.5])
            x = rng.choice([v for v in range(-20, 21) if v != 0])
            b = rng.choice([v for v in range(-9, 10) if v != 0]) * 0.5
            c = round(a * x + b, 2)
            eq = f"{num_str(a)}x {_pm(b)} = {_m(c)}"
            expl = (f"{_undo(b)} on both sides: {num_str(a)}x = {_m(round(c - b, 2))}. Divide by "
                    f"{num_str(a)}: x = {_m(x)}.")
            ds = [(round((c + b) / a, 2), f"{_undo(b)} on both sides; this does the opposite."),
                  (round(c - b, 2), f"This is {num_str(a)}x; divide by {num_str(a)}."),
                  (-x, f"The sign is wrong: {_m(round(c - b, 2))} divided by {num_str(a)} is {_m(x)}."),
                  (round(c / a - b, 2), f"{_undo(b)} before dividing, not after.")]
        else:
            a = rng.randint(2, 9)
            p = rng.choice([v for v in range(-30, 31) if v != 0 and v % a != 0])
            x = Fraction(p, a)
            b = rng.choice([v for v in range(-25, 26) if v != 0])
            c = p + b
            eq = f"{_lin(a, b)} = {_m(c)}"
            expl = f"{_undo(b)} on both sides: {a}x = {_m(p)}. Divide by {a}: x = {num_str(x)}."
            ds = [(Fraction(a, p), "This inverts the final division."),
                  (Fraction(c + b, a), f"{_undo(b)} on both sides; this does the opposite."),
                  (p, f"This is {a}x; divide by {a}."),
                  (-x, f"The sign is wrong: {_m(p)} divided by {a} is {num_str(x)}.")]
    return _numeric_mc(rng, _ask(rng, eq), x, ds, subskill="one_variable",
                       explanation=expl, tags=["algebra", "linear"],
                       verify=f"{eq.replace(chr(8722), '-')} at x={num_str(x)}",
                       correct_note="Correct: substituting back makes both sides equal.")


def le_both_sides(rng, d):
    """Solve ax + b = cx + e (variable on both sides)."""
    if d == "easy":
        a = rng.randint(3, 12)
        c = rng.randint(1, a - 1)
        x = rng.randint(2, 15)
        b = rng.randint(1, 20)
        e = (a - c) * x + b
    elif d == "medium":
        a = rng.choice([v for v in range(-9, 13) if v not in (0, 1)])
        c = rng.choice([v for v in range(-9, 10) if v not in (0, a)])
        x = rng.choice([v for v in range(-12, 13) if v != 0])
        b = rng.choice([v for v in range(-25, 26) if v != 0])
        e = (a - c) * x + b
    else:
        a = rng.choice([v for v in range(-9, 13) if v not in (0, 1)])
        c = rng.choice([v for v in range(-9, 10) if v != 0 and abs(a - v) >= 2])
        k = a - c
        p = rng.choice([v for v in range(-30, 31) if v != 0 and v % k != 0])
        x = Fraction(p, k)
        b = rng.choice([v for v in range(-25, 26) if v != 0])
        e = p + b
    eq = f"{_lin(a, b)} = {_lin(c, e)}"
    k = a - c
    expl = (f"Bring the x-terms to the left and the numbers to the right: {_joined(_t(a, 'x'), _t(-c, 'x'))} = {_joined(_m(e), _m(-b))}. "
            f"So {_last_step(k, e - b, x)}")
    ds = [(e - b, f"This is {_t(k, 'x')}, not x; divide by {_m(k)}."),
          (-x, f"The sign is wrong. Put {_m(-x)} in: the left side gives {_m(a * -x + b)} and the right side {_m(c * -x + e)}."),
          (Fraction(e + b, k), f"The {_m(b)} changes its sign when it moves to the other side.")]
    if a + c:
        ds.insert(1, (Fraction(e - b, a + c), f"This adds {_t(c, 'x')} on the left; it has to be subtracted."))
    return _numeric_mc(rng, _ask(rng, eq), x, ds, subskill="one_variable",
                       explanation=expl, tags=["algebra", "linear"],
                       est=80 if d != "easy" else 70,
                       verify=f"x={num_str(x)} satisfies {eq.replace(chr(8722), '-')}")


def le_distribute(rng, d):
    """Equations with parentheses: distribute first."""
    if d == "easy":
        a, b, x = rng.randint(2, 9), rng.randint(1, 12), rng.randint(2, 15)
        c = a * (x + b)
        eq = f"{a}(x + {b}) = {c}"
        expl = (f"Distribute: {a}x + {a * b} = {c}. Subtract {a * b}: {a}x = "
                f"{c - a * b}. Divide by {a}: x = {x}.")
        ds = [(x + b, f"This is x + {b}, the value inside the parentheses."),
              (Fraction(c - b, a), f"The {a} multiplies the {b} too, so subtract {a * b}, not {b}."),
              (c - a * b, f"This is {a}x; divide by {a}."),
              (c - b, f"Divide by {a} before subtracting {b}.")]
    elif d == "medium":
        a = rng.choice([v for v in range(-7, 9) if v not in (0, 1)])
        b = rng.choice([v for v in range(-12, 13) if v != 0])
        c = rng.choice([v for v in range(-15, 16) if v != 0])
        x = rng.choice([v for v in range(-12, 13) if v != 0])
        e = a * (x + b) + c
        eq = f"{_t(a, f'(x {_pm(b)})')} {_pm(c)} = {_m(e)}"
        expl = (f"Distribute: {_t(a, 'x')} {_pm(a * b)} {_pm(c)} = {_m(e)}, so "
                f"{_last_step(a, e - a * b - c, x)}")
        ds = [(x + b, f"This is {_sh(b)}, the value inside the parentheses."),
              (-x, f"The sign is wrong. Put {_m(-x)} in: the left side gives {_m(a * (b - x) + c)}, not {_m(e)}."),
              (Fraction(e - b - c, a), f"The {_m(a)} multiplies the {_m(b)} too; this moves {_m(b)} instead of {_m(a * b)}."),
              (Fraction(e + c, a) - b, f"{_undo(c)} on both sides first; this does the opposite.")]
    else:
        a = rng.randint(2, 7)
        b = rng.choice([v for v in range(-9, 10) if v != 0])
        c = rng.choice([v for v in range(-7, 8) if v not in (0, a)])
        e = rng.choice([v for v in range(-12, 13) if v != 0])
        # a(x + b) = c(x + e)  ->  (a - c) x = c e - a b
        num, den = c * e - a * b, a - c
        if not num:
            return le_distribute(rng, d)
        x = Fraction(num, den)
        eq = f"{a}(x {_pm(b)}) = {_t(c, f'(x {_pm(e)})')}"
        expl = (f"Distribute both sides: {_t(a, 'x')} {_pm(a * b)} = {_t(c, 'x')} {_pm(c * e)}. "
                f"Collect the x-terms on the left: {_last_step(den, num, x)}")
        ds = [(-x, f"The sign is wrong. Put {_m(-x)} in: the left side gives {_m(a * (b - x))} and the right side {_m(c * (e - x))}."),
              (Fraction(c * e + a * b, den), f"The {_m(a * b)} changes its sign when it moves to the other side."),
              (Fraction(e - b, den), f"This does not multiply {_m(b)} by {a} and {_m(e)} by {_m(c)}."),
              (Fraction(den, num), "This inverts the final division.")]
        if a + c:
            ds.insert(1, (Fraction(num, a + c), "This adds the two x-terms; one of them has to be subtracted."))
    return _numeric_mc(rng, _ask(rng, eq), x, ds, subskill="one_variable",
                       explanation=expl, tags=["algebra", "linear", "distribute"],
                       est=85, verify=f"x={num_str(x)} in {eq.replace(chr(8722), '-')}")


# Each setting with the fees and the rates that fit it.
_MODEL_CTX = [
    ((20, 90), (15, 60), "A gym charges a one-time sign-up fee of ${F} plus ${m} per month.",
     "the total cost C, in dollars, after t months", "C", "t"),
    ((40, 90), (35, 90), "A plumber charges ${F} for a house call plus ${m} per hour of work.",
     "the total charge C, in dollars, for a job lasting t hours", "C", "t"),
    ((50, 95), (3, 9), "A towing company charges ${F} to pick up a car plus ${m} per mile.",
     "the total charge C, in dollars, for a tow of t miles", "C", "t"),
    ((15, 60), (3, 12), "A phone plan costs ${F} per month plus ${m} for each gigabyte of data used.",
     "the monthly bill C, in dollars, when t gigabytes are used", "C", "t"),
    ((25, 75), (20, 60), "A tutor charges a ${F} registration fee plus ${m} per session.",
     "the total cost C, in dollars, for t sessions", "C", "t"),
]


def le_model_equation(rng, d):
    """'Which equation represents the situation?' (text options)."""
    if d == "easy":
        fees, rates, setup, asks, y, t = rng.choice(_MODEL_CTX)
        F, m = rng.randint(*fees), rng.randint(*rates)
        if F == m:
            F += 5
        setup = setup.format(F=F, m=m)
        correct = f"{y} = {m}{t} + {F}"
        ds = [(f"{y} = {F}{t} + {m}", "This swaps the fixed fee and the per-unit rate."),
              (f"{y} = ({F} + {m}){t}", "The fixed fee is paid once, not every period."),
              (f"{y} = {m}{t} − {F}", "The fee adds to the cost; it doesn't subtract."),
              (f"{y} = {F + m}{t}", "Only the rate is multiplied by the count.")]
        expl = (f"The fee {F} is paid once and the rate {m} is multiplied by {t}, "
                f"so {correct}.")
        prompt = f"{setup} Which equation gives {asks}?"
    elif d == "medium":
        V = rng.randint(20, 90) * 10
        thing, per, left = rng.choice([
            ("A water tank holds {V} gallons and drains at a constant {r} gallons per minute.", "minute", "the number of gallons A left in the tank"),
            ("A pallet holds {V} bricks, and a mason lays {r} of them each hour.", "hour", "the number of bricks A left on the pallet"),
            ("A gift card has a balance of ${V}, and ${r} is spent from it each week.", "week", "the balance A, in dollars, left on the card"),
            ("A hiker starts {V} meters from base camp and walks toward it at {r} meters per minute.", "minute", "the distance A, in meters, left to the camp")])
        r = rng.randint(40, 80) if "hiker" in thing else rng.randint(3, 40)
        setup = thing.format(V=V, r=r)
        correct = f"A = {V} − {r}t"
        ds = [(f"A = {V} + {r}t", "The amount decreases, so the rate term is subtracted."),
              (f"A = {r}t − {V}", "This starts at −{0} and increases; the signs are reversed.".format(V)),
              (f"A = ({V} − {r})t", f"Only {r} is lost per {per}; the start value isn't multiplied by t."),
              (f"A = {V} − {r}/t", "The loss is proportional to t, not to 1/t.")]
        expl = (f"Start at {V} and subtract {r} for each {per}: A = {V} − {r}t.")
        prompt = f"{setup} Which equation gives {left} after t {per}s?"
    else:
        m = rng.randint(2, 12)
        b = rng.randint(3, 40)
        t1 = rng.randint(1, 6)
        t2 = t1 + rng.randint(2, 6)
        h1, h2 = m * t1 + b, m * t2 + b
        ctx, y, unit, per = rng.choice([
            ("A plant's height h, in centimeters, grows at a constant rate", "h", "cm", "week"),
            ("The number of members m in a club grows at a constant rate", "m", "members", "month"),
            ("The cost c, in dollars, of a custom order depends linearly on the number of items", "c", "dollars", "item"),
            ("The temperature T, in degrees, of a tank rises at a constant rate", "T", "degrees", "minute")])
        var = "n" if per == "item" else "t"
        after = "For" if per == "item" else "After"
        prompt = (f"{ctx}. {after} {_count(t1, per + 's')} it is {h1} {unit}, and {after.lower()} {t2} {per}s "
                  f"it is {h2} {unit}. Which equation gives {y} in terms of the number "
                  f"of {per}s {var}?")
        correct = f"{y} = {m}{var} + {b}"
        ds = [(f"{y} = {b}{var} + {m}", "This swaps the rate and the starting value."),
              (f"{y} = {m}{var} + {h1}", f"{h1} is the value at {var} = {t1}, not at {var} = 0."),
              (f"{y} = {h2 - h1}{var} + {b}", f"Divide the change {h2 - h1} by the {t2 - t1} {per}s it took."),
              (f"{y} = {m}{var} − {b}", "The starting value is added, not subtracted.")]
        expl = (f"Rate = ({h2} − {h1})/({t2} − {t1}) = {m} per {per}. Then {h1} = "
                f"{m}·{t1} + b gives b = {b}, so {correct}.")
    return _text_mc(rng, prompt, correct, ds, subskill="two_variable",
                    explanation=expl, tags=["algebra", "linear", "model"], est=85,
                    verify=f"model {correct}")


# The last two entries are the slopes and the constants that fit the setting.
_INTERP_CTX = [
    ("The cost C, in dollars, of renting a kayak for h hours is given by C = {m}h + {b}.",
     "h", "the cost per hour of rental", "the fixed fee charged for any rental",
     "the number of hours rented", "the total cost of the rental", range(8, 31), range(5, 26)),
    ("A caterer's charge P, in dollars, for a party with g guests is P = {m}g + {b}.",
     "g", "the charge per guest", "the base charge regardless of the number of guests",
     "the number of guests", "the total charge for the party", range(12, 46), range(50, 201)),
    ("The total weight W, in pounds, of a crate holding n identical jars is W = {m}n + {b}.",
     "n", "the weight of one jar", "the weight of the empty crate",
     "the number of jars", "the total weight of the crate", range(2, 7), range(4, 26)),
    ("A technician's fee F, in dollars, for a repair taking t hours is F = {m}t + {b}.",
     "t", "the hourly labor rate", "the flat diagnostic fee",
     "the number of hours of labor", "the total repair fee", range(40, 96), range(30, 91)),
    ("The length L, in inches, of a spring holding a mass of x grams is L = {m}x + {b}.",
     "x", "the stretch, in inches, per gram of mass", "the length of the spring with no mass attached",
     "the mass hanging from the spring", "the total length of the spring", [f"{k / 100:g}" for k in range(2, 31)], range(3, 21)),
]


_INTERP_CTX_DOWN = [
    ("The amount of fuel F, in gallons, left in a truck's tank after it has driven m miles is F = {b} − {m}m.",
     "m", "the number of gallons of fuel used per mile driven", "the number of gallons in the tank before the trip began",
     "the number of miles the truck has driven so far on the trip", "the amount of fuel left in the tank after driving m miles",
     [f"{k / 100:g}" for k in range(8, 26)], range(60, 201, 5)),
    ("The balance B, in dollars, of a gift card after it has been used to buy n coffees is B = {b} − {m}n.",
     "n", "the price, in dollars, of one coffee", "the balance of the card before any coffees were bought",
     "the number of coffees that have been bought with the card", "the balance remaining on the card after n coffees", range(3, 8), range(20, 101, 5)),
    ("The depth D, in centimeters, of water in a leaking tank t hours after it was filled is D = {b} − {m}t.",
     "t", "the decrease in depth, in centimeters, each hour", "the depth of the water when the tank was full",
     "the number of hours that have passed since the tank was filled", "the depth of the water in the tank after t hours", range(2, 13), range(100, 301, 10)),
    ("The distance R, in miles, remaining on a road trip after h hours of driving is R = {b} − {m}h.",
     "h", "the number of miles driven each hour", "the total length of the trip, in miles",
     "the number of hours that have been spent driving so far", "the distance remaining on the trip after h hours of driving", range(45, 66), range(200, 601, 10)),
]


def le_interpret(rng, d):
    """Interpret the slope or intercept of a linear model in context."""
    setup, var, slope_mean, int_mean, var_mean, total_mean, slopes, constants = rng.choice(
        _INTERP_CTX_DOWN if d == "hard" else _INTERP_CTX)
    m = rng.choice(slopes)
    b = rng.choice([v for v in constants if v != m])       # "the number 15" must be one of the two
    setup = setup.format(m=m, b=b)
    which = rng.choice(["slope", "intercept"])
    num = m if which == "slope" else b
    prompt = (f"{setup} Which of the following is the best interpretation of the "
              f"number {num} in this context?")
    if which == "slope":
        correct, note = slope_mean, "The coefficient of the variable is the rate of change."
        ds = [(int_mean, "That describes the constant term (the value when the variable is 0)."),
              (var_mean, "The variable itself is not a fixed number in the equation."),
              (total_mean, "The total is the output of the equation, not a single constant."),
              (f"the change in {var} for each 1-dollar change in cost" if "dollar" in setup
               else f"the change in {var} for each unit change in the output",
               "This reverses the roles of input and output.")]
        expl = f"In a linear model the coefficient of {var} is the rate of change: {correct}."
    else:
        correct, note = int_mean, "The constant term is the value when the variable is 0."
        ds = [(slope_mean, "That describes the coefficient of the variable (the rate)."),
              (var_mean, "The variable itself is not a fixed number in the equation."),
              (total_mean, "The total is the output, not the constant term."),
              (f"the value of {var} when the output is 0", "That would be the horizontal intercept, not the constant term.")]
        expl = f"When {var} = 0 the model equals the constant term, so it represents {correct}."
    return _text_mc(rng, prompt, correct, ds, subskill="slope_intercept",
                    explanation=expl, tags=["algebra", "linear", "interpret"],
                    est=80, verify=f"{which}={num}", correct_note=note)


def le_intercepts(rng, d):
    """Find an x- or y-intercept of a line."""
    if d == "easy":
        m = rng.choice([v for v in range(-9, 10) if v != 0])
        b = rng.choice([v for v in range(-20, 21) if v != 0])
        which = rng.choice(["y", "x"])
        if which == "x":
            # ensure integer x-intercept
            k = rng.choice([v for v in range(-9, 10) if v != 0])
            b = -m * k
            val = k
            prompt = (f"The graph of y = {_lin(m, b)} in the xy-plane crosses the "
                      f"x-axis at what value of x?")
            expl = f"Set y = 0: 0 = {_lin(m, b)}, so x = {_m(-b)}/{_br(m)} = {_m(val)}."
            ds = [(b, "That is the y-intercept (the constant term)."),
                  (-val, f"The sign is wrong: at x = {_m(-val)} the line is at y = {_m(2 * b)}, not at 0."),
                  (m, "That is the slope, not an intercept."),
                  (-b, f"Divide {_m(-b)} by the slope, {_m(m)}.")]
        else:
            val = b
            prompt = rng.choice([
                f"What is the y-intercept of the graph of y = {_lin(m, b)} in the xy-plane?",
                f"The line y = {_lin(m, b)} is graphed in the xy-plane. At what y-value does it cross the y-axis?"])
            expl = f"The y-intercept is the value of y when x = 0: y = {_m(b)}."
            ds = [(m, "That is the slope, not the y-intercept."),
                  (-b, f"The sign is wrong: at x = 0 the equation gives y = {_m(b)}."),
                  (Fraction(-b, m), "That is the x-intercept."),
                  (m + b, "That is y when x = 1, not x = 0.")]
    elif d == "medium":
        a = rng.choice([v for v in range(-9, 10) if v != 0])
        bb = rng.choice([v for v in range(-9, 10) if v != 0])
        which = rng.choice(["x", "y"])
        k = rng.choice([v for v in range(-8, 9) if v != 0])
        c = a * k if which == "x" else bb * k
        val = k
        prompt = (f"The line {_lin(a, 0)} {_pm(bb).replace(' ', ' ', 1)}y = {_m(c)} is "
                  f"graphed in the xy-plane. What is the {which}-coordinate of its "
                  f"{which}-intercept?")
        prompt = prompt.replace(f"{_pm(bb)}y", f"{'+' if bb > 0 else '−'} {_coef(abs(bb), 'y')}")
        other = "y" if which == "x" else "x"
        coef = a if which == "x" else bb
        expl = (f"Set {other} = 0: {_t(coef, which)} = {_m(c)}, so {which} = "
                f"{_m(c)}/{_br(coef)} = {_m(val)}.")
        ds = [(Fraction(c, bb if which == "x" else a), f"That is the {other}-intercept."),
              (-val, f"The sign is wrong: {_t(coef, f'({_m(-val)})')} = {_m(-c)}, not {_m(c)}." if abs(coef) != 1 else f"The sign is wrong: the equation gives {which} = {_m(val)} here."),
              (c, f"Divide {_m(c)} by the coefficient of {which}."),
              (Fraction(coef, c) if c else val + 1, "This inverts the division.")]
    else:
        m = rng.choice([v for v in range(-8, 9) if v != 0])
        x1 = rng.randint(-8, 8)
        x2 = x1 + rng.choice([v for v in range(-6, 7) if v != 0])
        b = rng.choice([v for v in range(-15, 16) if v != 0])
        y1, y2 = m * x1 + b, m * x2 + b
        if 0 in (x1, x2, y1, y2):          # a given point must not be the intercept
            return le_intercepts(rng, d)
        which = rng.choice(["y", "x"])
        if which == "y":
            val = b
            expl = (f"Slope = ({_m(y2)} − {_br(y1)})/({_m(x2)} − {_br(x1)}) = {_m(m)}. "
                    f"Then {_m(y1)} = {_t(m, f'({_m(x1)})')} + b gives b = {_m(b)}.")
        else:
            val = Fraction(-b, m)
            expl = (f"Slope = {_m(m)}, so y = {_lin(m, b)}. Set y = 0: x = "
                    f"{_m(-b)}/{_br(m)}{'' if num_str(val) == f'{_m(-b)}/{_br(m)}' else f' = {num_str(val)}'}.")
        prompt = (f"A line in the xy-plane passes through the points ({_m(x1)}, {_m(y1)}) "
                  f"and ({_m(x2)}, {_m(y2)}). What is the {which}-coordinate of the "
                  f"{which}-intercept of the line?")
        ds = [(m, "That is the slope, not an intercept."),
              (Fraction(-b, m) if which == "y" else b, f"That is the {'x' if which == 'y' else 'y'}-intercept."),
              (-val, "The sign is wrong. Put the coordinates of one of the points into the equation of the line to check it."),
              (y1 if which == "y" else x1, "That is a coordinate of a given point, not the intercept.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="slope_intercept",
                       explanation=expl, tags=["algebra", "linear", "intercept"],
                       est=75 if d == "easy" else 90, verify=f"{which}-int={num_str(val)}")


def le_slope_points(rng, d):
    """Slope of a line through two points."""
    if d == "medium":
        m = rng.choice([v for v in range(-9, 10) if v != 0])
        x1 = rng.randint(-6, 9)
        x2 = x1 + rng.choice([v for v in range(-8, 9) if v != 0])
        b = rng.randint(-12, 12)
        y1, y2 = m * x1 + b, m * x2 + b
        val = m
    else:
        p, q = rng.choice([(1, 2), (1, 3), (2, 3), (3, 2), (3, 4), (4, 3), (2, 5), (5, 2),
                           (3, 5), (5, 3), (1, 4), (4, 5), (5, 4), (2, 7), (7, 2)])
        s = rng.choice([-1, 1])
        val = Fraction(s * p, q)
        x1 = rng.randint(-9, 9)
        k = rng.choice([v for v in range(-4, 5) if v != 0])
        x2 = x1 + q * k
        y1 = rng.randint(-12, 12)
        y2 = y1 + s * p * k
    prompt = rng.choice([
        f"What is the slope of the line that passes through the points ({_m(x1)}, {_m(y1)}) and ({_m(x2)}, {_m(y2)}) in the xy-plane?",
        f"In the xy-plane, a line passes through ({_m(x1)}, {_m(y1)}) and ({_m(x2)}, {_m(y2)}). What is the slope of the line?",
        f"Line k contains the points ({_m(x1)}, {_m(y1)}) and ({_m(x2)}, {_m(y2)}). What is the slope of line k?"])
    expl = (f"Slope = (y₂ − y₁)/(x₂ − x₁) = ({_m(y2)} − {_br(y1)})/({_m(x2)} − {_br(x1)}) "
            f"= {_m(y2 - y1)}/{_br(x2 - x1)}{'' if _m(val) == f'{_m(y2 - y1)}/{x2 - x1}' else f' = {_m(val)}'}.")
    ds = [(Fraction(x2 - x1, y2 - y1) if y2 != y1 else val + 1, "This is run over rise; slope is rise over run."),
          (-val, "The sign is wrong. Subtract the x-coordinates in the same order as the y-coordinates."),
          (y2 - y1, "That is only the change in y; divide by the change in x."),
          (Fraction(x2 + x1, 2), "That is the x-coordinate halfway between the points, not a slope.")]
    if x2 + x1:
        ds[3] = (Fraction(y2 + y1, x2 + x1), "Subtract the coordinates; don't add them.")
    return _numeric_mc(rng, prompt, val, ds, subskill="slope_intercept",
                       explanation=expl, tags=["algebra", "linear", "slope"],
                       est=80, verify=f"({y2}-{y1})/({x2}-{x1})={num_str(val)}")


def le_parallel_perp(rng, d):
    """Slope of a line parallel or perpendicular to a given line."""
    rel = rng.choice(["parallel", "perpendicular"])
    if d == "medium":
        m = rng.choice([v for v in range(-9, 10) if v not in (0, 1, -1)])
        b = rng.randint(-12, 12)
        given = f"y = {_lin(m, b)}"
        slope = Fraction(m)
    else:
        a = rng.choice([v for v in range(-9, 10) if v not in (0, 1, -1)])
        bb = rng.choice([v for v in range(-9, 10) if v not in (0, 1, -1, a, -a)])
        c = rng.randint(-20, 20)
        given = f"{_coef(a)} {'+' if bb > 0 else '−'} {_coef(abs(bb), 'y')} = {_m(c)}"
        slope = Fraction(-a, bb)
    val = slope if rel == "parallel" else -1 / slope
    prompt = rng.choice([
        f"In the xy-plane, line ℓ is {rel} to the line {given}. What is the slope of line ℓ?",
        f"What is the slope of a line that is {rel} to the graph of {given} in the xy-plane?"])
    found = (f"The given line has slope {num_str(slope)}. " if d == "medium" else
             f"Solve {given} for y: the coefficient of x is {_m(-a)}/{_br(bb)}{'' if _m(slope) == f'{_m(-a)}/{bb}' else f' = {_m(slope)}'}, the slope. ")
    if rel == "parallel":
        expl = f"{found}Parallel lines have the same slope, so the answer is {num_str(val)}."
        ds = [(-1 / slope, "That is the slope of a perpendicular line (the negative reciprocal)."),
              (-slope, "Parallel lines have the same slope, not the opposite one."),
              (1 / slope, "This inverts the slope. Parallel lines have equal slopes."),
              (slope + 1, "This is steeper or flatter by 1, so the lines would cross.")]
    else:
        expl = f"{found}A perpendicular line has the negative reciprocal of that slope, {num_str(val)}."
        ds = [(slope, "That is the slope of a parallel line. A perpendicular line has the negative reciprocal."),
              (-slope, "Take the reciprocal as well as changing the sign."),
              (1 / slope, "Change the sign as well as taking the reciprocal."),
              (-1 / slope + 1, "The two slopes must multiply to −1, and this one does not.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="slope_intercept",
                       explanation=expl, tags=["algebra", "linear", rel], est=80,
                       verify=f"given slope {num_str(slope)}; {rel} -> {num_str(val)}")


def le_line_equation(rng, d):
    """Equation of a line (text options)."""
    m = rng.choice([v for v in range(-7, 8) if v != 0])
    b = rng.choice([v for v in range(-12, 13) if v != 0])
    if d == "medium":
        x1 = rng.choice([v for v in range(-6, 7) if v != 0])
        y1 = m * x1 + b
        prompt = (f"A line with slope {_m(m)} passes through the point ({_m(x1)}, {_m(y1)}) "
                  f"in the xy-plane. Which equation defines the line?")
        expl = (f"Use y = mx + b with m = {_m(m)}: {_m(y1)} = {_m(m)}·{_br(x1)} + b, "
                f"so b = {_m(b)} and y = {_lin(m, b)}.")
        ds = [(f"y = {_lin(m, y1)}", f"{_m(y1)} is the y-value at x = {_m(x1)}, not the y-intercept."),
              (f"y = {_lin(m, -b)}", f"At x = {_m(x1)} this gives y = {_m(m * x1 - b)}, not {_m(y1)}."),
              (f"y = {_lin(x1, b)}", f"The slope is given as {_m(m)}. {_m(x1)} is the x-coordinate of the point."),
              (f"y = {_lin(-m, b)}", "The slope keeps its given sign."),
              (f"y = {_lin(b, m)}", "The slope and the y-intercept are swapped."),
              # Fallbacks that never equal y = mx + b (b ≠ b ± m since m ≠ 0),
              # so there are always enough distinct options (e.g. when m == b).
              (f"y = {_lin(m, b + m)}", f"At x = {_m(x1)} this does not give y = {_m(y1)}."),
              (f"y = {_lin(m, b - m)}", f"At x = {_m(x1)} this does not give y = {_m(y1)}.")]
    else:
        x1 = rng.choice([v for v in range(-7, 8) if v != 0])
        x2 = x1 + rng.choice([v for v in range(-5, 6) if v != 0 and v != -x1])
        y1, y2 = m * x1 + b, m * x2 + b
        prompt = (f"Which of the following is an equation of the line that passes "
                  f"through the points ({_m(x1)}, {_m(y1)}) and ({_m(x2)}, {_m(y2)}) in the xy-plane?")
        expl = (f"Slope = ({_m(y2)} − {_br(y1)})/({_m(x2)} − {_br(x1)}) = {_m(m)}. Then "
                f"{_m(y1)} = {_m(m)}·{_br(x1)} + b gives b = {_m(b)}, so y = {_lin(m, b)}.")
        ds = [(f"y = {_lin(-m, b)}", "The slope's sign is wrong; subtract in the same order."),
              (f"y = {_lin(m, y1)}", f"{_m(y1)} is y at x = {_m(x1)}, not the intercept."),
              (f"y = {_lin(m, -b)}", f"At x = {_m(x1)} this gives y = {_m(m * x1 - b)}, not {_m(y1)}."),
              (f"y = {_lin(y2 - y1, b)}" if y2 - y1 != m else f"y = {_lin(b, m)}",
               "Divide the change in y by the change in x to get the slope." if y2 - y1 != m else
               "The slope and the y-intercept are swapped."),
              (f"y = {_lin(b, m)}", "The slope and the y-intercept are swapped."),
              # Fallbacks that never equal y = mx + b (b ≠ b ± m since m ≠ 0),
              # so there are always enough distinct options (e.g. when m == b).
              (f"y = {_lin(m, b + m)}", f"At x = {_m(x1)} this does not give y = {_m(y1)}."),
              (f"y = {_lin(m, b - m)}", f"At x = {_m(x1)} this does not give y = {_m(y1)}.")]
    return _text_mc(rng, prompt, f"y = {_lin(m, b)}", ds, subskill="two_variable",
                    explanation=expl, tags=["algebra", "linear", "equation"], est=90,
                    verify=f"y={m}x+({b}) through ({x1},{y1})")


def le_literal(rng, d):
    """Solve a literal equation for one variable (text options)."""
    kind = rng.choice(["axby", "fraction", "formula"])
    if kind == "axby":
        a, bb, c = rng.randint(2, 9), rng.randint(2, 9), rng.randint(1, 30)
        prompt = (f"If {a}x + {bb}y = {c}, which of the following expresses y in terms "
                  f"of x?")
        correct = f"y = ({c} − {a}x)/{bb}"
        ds = [(f"y = ({a}x − {c})/{bb}", f"This is the opposite of y. The x-term is subtracted from {c}, not {c} from the x-term."),
              (f"y = {c} − {a}x", f"Both terms must be divided by {bb}."),
              (f"y = ({c} − {a}x)/{a}", f"Divide by the coefficient of y, which is {bb}."),
              (f"y = {c}/{bb} − {a}x", f"Divide the x-term by {bb} too.")]
        expl = f"Subtract {a}x: {bb}y = {c} − {a}x. Divide by {bb}: y = ({c} − {a}x)/{bb}."
    elif kind == "fraction":
        k, c = rng.randint(2, 9), rng.randint(1, 20)
        prompt = (f"If y = {k}x/(x + {c}), and the quantities are positive, which of the following "
                  f"expresses x in terms of y?")
        cy = _t(c, "y")
        correct = f"x = {cy}/({k} − y)"
        ds = [(f"x = {cy}/(y − {k})", f"This is the opposite of x: {_t(c, 'y')} = {k}x − yx, so the factor beside x is {k} − y."),
              (f"x = ({k} − y)/{f'({cy})' if c > 1 else cy}", "This is the reciprocal of the correct expression."),
              (f"x = {cy}/{k}", "The y-term on the x side must be moved before dividing."),
              (f"x = y(x + {c})/{k}", "x must not appear on the right side.")]
        expl = (f"Multiply out: y(x + {c}) = {k}x → yx + {cy} = {k}x → {cy} = {k}x − yx "
                f"= x({k} − y) → x = {cy}/({k} − y).")
    else:
        a, bb = rng.randint(2, 9), rng.randint(2, 9)
        prompt = (f"The formula P = {a}L + {bb}W relates the perimeter P of a figure to "
                  f"its length L and width W. Which equation gives W in terms of P and L?")
        correct = f"W = (P − {a}L)/{bb}"
        ds = [(f"W = (P + {a}L)/{bb}", "Subtract the L-term; don't add it."),
              (f"W = P/{bb} − {a}L", f"The L-term must also be divided by {bb}."),
              (f"W = (P − {bb}L)/{a}", "The coefficients are swapped."),
              (f"W = P − {a}L − {bb}", f"Divide by {bb} instead of subtracting it.")]
        expl = f"Subtract {a}L from both sides, then divide by {bb}: W = (P − {a}L)/{bb}."
    return _text_mc(rng, prompt, correct, ds, subskill="two_variable",
                    explanation=expl, tags=["algebra", "linear", "literal"], est=90,
                    verify=f"literal {kind}: {correct}")


def le_expression_value(rng, d):
    """Given one linear equation, find the value of a related expression."""
    a = rng.randint(2, 9)
    b = rng.choice([v for v in range(-15, 16) if v != 0])
    x = rng.choice([v for v in range(-9, 13) if v != 0])
    c = a * x + b
    if d == "medium":
        k = rng.randint(2, 4)
        target = f"{_lin(k * a, k * b)}"
        val = k * c
        expl = (f"{target} is {k} times ({_lin(a, b)}), so it equals {k}({_m(c)}) = {_m(val)}. "
                f"(You could also solve to get x = {_m(x)} and substitute.)")
        ds = [(c, f"That is the value of {_lin(a, b)}; multiply by {k}."),
              (x, "That is x itself, not the requested expression."),
              (k * c - k * b, "The constant term is multiplied too."),
              (k * x, "Multiply the whole expression's value, not just x.")]
    else:
        p = rng.choice([v for v in range(-9, 10) if v not in (0, a)])
        q = rng.choice([v for v in range(-20, 21) if v != 0])
        target = f"{_lin(p, q)}"
        val = p * x + q
        expl = (f"Solve: {a}x = {_m(c - b)}, so x = {_m(x)}. Then {target} = "
                f"{_m(p)}·({_m(x)}) {_pm(q)} = {_m(val)}.")
        ds = [(x, "That is x itself; substitute it into the expression."),
              (p * c + q, "Substitute x, not the whole equation's right side."),
              (p * x - q, f"The constant is {_m(q)}; this uses {_m(-q)}."),
              (p * (-x) + q, f"This uses x = {_m(-x)}, but x is {_m(x)}.")]
    prompt = f"If {_lin(a, b)} = {_m(c)}, what is the value of {target}?"
    return _numeric_mc(rng, prompt, val, ds, subskill="one_variable",
                       explanation=expl, tags=["algebra", "linear"], est=80,
                       verify=f"x={x}; {target.replace(chr(8722), '-')}={val}")


def le_gridin(rng, d):
    """Student-produced response: solve a linear equation."""
    if d == "easy":
        a, x, b = rng.randint(2, 12), rng.randint(1, 25), rng.randint(1, 40)
        c = a * x + b
        eq = f"{_lin(a, b)} = {c}"
        expl = f"Subtract {b}: {a}x = {c - b}. Divide by {a}: x = {x}."
    elif d == "medium":
        a = rng.randint(3, 12)
        cc = rng.randint(1, a - 1)
        x = rng.randint(1, 20)
        b = rng.choice([v for v in range(-20, 21) if v != 0])
        e = (a - cc) * x + b
        eq = f"{_lin(a, b)} = {_lin(cc, e)}"
        expl = f"Collect terms: {_t(a - cc, 'x')} = {_m(e - b)}" + (f", so x = {x}." if a - cc > 1 else ".")
    else:
        a = rng.randint(2, 8)
        p = rng.choice([v for v in range(1, 40) if v % a != 0])
        x = Fraction(p, a)
        b = rng.choice([v for v in range(-20, 21) if v != 0])
        k = rng.randint(2, 5)
        eq = f"{k}({_lin(a, b)}) = {_m(k * (p + b))}"
        expl = (f"Divide both sides by {k}: {_lin(a, b)} = {_m(p + b)}. Then {a}x = {p} "
                f"and x = {num_str(x)}.")
    prompt = _ask(rng, eq)
    return _spr_num(prompt, x, subskill="one_variable", explanation=expl,
                    tags=["algebra", "linear", "grid-in"], est=75,
                    verify=f"x={num_str(x)} satisfies {eq.replace(chr(8722), '-')}")


le_gridin.sat_only = True


# --------------------------------------------------------------------------- #
# linear_inequalities
# --------------------------------------------------------------------------- #
def li_extreme_integer(rng, d):
    """Greatest/least integer satisfying an inequality (flip at medium+)."""
    if d == "easy":
        a, x, b = rng.randint(2, 12), rng.randint(2, 16), rng.randint(1, 30)
        c = a * x + b
        sym = rng.choice(["≤", "<"])
        ineq = f"{_lin(a, b)} {sym} {c}"
        val = x if sym == "≤" else x - 1
        expl = (f"Subtract {b}: {a}x {sym} {c - b}. Divide by {a}: x {sym} {x}. "
                f"The greatest integer is {val}.")
        word = "greatest"
        ds = [(x + 1, f"x = {x + 1} makes the left side exceed {c}."),
              (c - b, f"This is {a}x; divide by {a}."),
              (val - 1, "This satisfies the inequality but is not the greatest such value."),
              (x if sym == "<" else x - 1, "Check whether the endpoint itself is allowed.")]
    elif d == "medium":
        a, x, b = rng.randint(2, 9), rng.randint(2, 16), rng.randint(1, 30)
        c = -a * x + b
        sym = rng.choice(["≤", "<", "≥", ">"])
        ineq = f"{_lin(-a, b)} {sym} {_m(c)}"
        # -a x + b sym c  ->  -a x sym c - b  ->  x flipsym x
        flipped = {"≤": "≥", "<": ">", "≥": "≤", ">": "<"}[sym]
        if flipped in ("≥", ">"):
            word = "least"
            val = x if flipped == "≥" else x + 1
        else:
            word = "greatest"
            val = x if flipped == "≤" else x - 1
        expl = (f"Subtract {b}: {_m(-a)}x {sym} {_m(c - b)}. Dividing by {_m(-a)} flips the "
                f"sign: x {flipped} {x}. The {word} integer is {val}.")
        ds = [(x + 1 if word == "greatest" else x - 1, "This value does not satisfy the inequality."),
              (-x, f"The sign is wrong: with x = {_m(-x)} the left side is {a * x + b}, not {_m(c)}."),
              (val - 1 if word == "greatest" else val + 1, f"This works but is not the {word} such value."),
              (x if val != x else x + (1 if word == "least" else -1), "Check whether the endpoint is included.")]
    else:
        a = rng.randint(2, 9)
        lo_x = rng.randint(-6, 6)
        hi_x = lo_x + rng.randint(2, 9)
        b = rng.choice([v for v in range(-15, 16) if v != 0])
        lo, hi = a * lo_x + b, a * hi_x + b
        ineq = f"{_m(lo)} < {_lin(a, b)} ≤ {_m(hi)}"
        val = hi_x - lo_x
        word = "how many"
        expl = (f"Subtract {_m(b)} and divide by {a}: {_m(lo_x)} < x ≤ {_m(hi_x)}. The "
                f"integers from {_m(lo_x + 1)} to {_m(hi_x)} number {val}.")
        ds = [(val + 1, "The left endpoint is not included (strict inequality)."),
              (val - 1, "The right endpoint is included; count it."),
              (hi - lo, "Divide by the coefficient before counting."),
              (abs(hi_x) or val + 2, "Count the integers in the interval; this is the size of an endpoint." if hi_x else
               "The count runs from the first integer above the left end to the right end.")]
    if word == "how many":
        prompt = f"How many integer values of x satisfy {ineq}?"
    else:
        prompt = rng.choice([
            f"What is the {word} integer value of x that satisfies {ineq}?",
            f"If {ineq}, what is the {word} possible integer value of x?"])
    return _numeric_mc(rng, prompt, val, ds, subskill="one_variable",
                       explanation=expl, tags=["algebra", "inequality"], est=80,
                       verify=f"{ineq.replace(chr(8722), '-')} -> {word} {val}")


def li_solution_set(rng, d):
    """Choose the solution set (text options like 'x > 3')."""
    sym = rng.choice(["<", ">", "≤", "≥"])
    flip = {"<": ">", ">": "<", "≤": "≥", "≥": "≤"}
    if d == "easy":
        a, b = rng.randint(2, 9), rng.randint(1, 20)
        x = rng.choice([v for v in range(-8, 13) if v != 0])
        c = a * x + b
        ineq = f"{_lin(a, b)} {sym} {_m(c)}"
        res = sym
        expl = f"Subtract {b}: {a}x {sym} {_m(c - b)}. Divide by {a}: x {sym} {_m(x)}."
    elif d == "medium":
        a, b = rng.randint(2, 9), rng.randint(1, 20)
        x = rng.choice([v for v in range(-8, 13) if v != 0])
        c = -a * x + b
        ineq = f"{_lin(-a, b)} {sym} {_m(c)}"
        res = flip[sym]
        expl = (f"Subtract {b}: {_m(-a)}x {sym} {_m(c - b)}. Dividing by {_m(-a)} flips the "
                f"inequality: x {res} {_m(x)}.")
    else:
        a = rng.randint(2, 9)
        cc = rng.choice([v for v in range(a + 1, a + 8)])
        x = rng.choice([v for v in range(-8, 11) if v != 0])
        b = rng.choice([v for v in range(-15, 16) if v != 0])
        e = (a - cc) * x + b
        ineq = f"{_lin(a, b)} {sym} {_lin(cc, e)}"
        res = flip[sym]
        expl = (f"Collect: {_t(a - cc, 'x')} {sym} {_m(e - b)}. Dividing by the negative "
                f"{_m(a - cc)} flips the sign: x {res} {_m(x)}.")
    correct = f"x {res} {_m(x)}"
    ds = [(f"x {flip[res]} {_m(x)}", "The direction of the inequality is reversed."),
          (f"x {res} {_m(-x)}", f"The sign of the boundary is wrong: the two sides are equal at x = {_m(x)}."),
          (f"x {flip[res]} {_m(-x)}", "Both the direction and the sign are wrong."),
          (f"x {res.replace('<', '≤').replace('>', '≥') if res in '<>' else res.replace('≤', '<').replace('≥', '>')} {_m(x)}",
           "Check whether the boundary is included.")]
    prompt = rng.choice([f"Which of the following describes all solutions to {ineq}?",
                         f"What is the solution set of the inequality {ineq}?"])
    return _text_mc(rng, prompt, correct, ds, subskill="one_variable",
                    explanation=expl, tags=["algebra", "inequality"], est=75,
                    verify=f"{ineq.replace(chr(8722), '-')} -> {correct.replace(chr(8722), '-')}")


def li_model(rng, d):
    """Which inequality represents the situation (text options)."""
    name = rng.choice(NAMES)
    if d == "easy":
        f, p = rng.randint(5, 25), rng.randint(2, 8)
        if f == p:
            f += 4
        B = f + p * rng.randint(4, 20) + rng.randint(0, p - 1)
        if (B - f) // p == (B - p) // f:                     # with fee and price swapped the same numbers would do
            return li_model(rng, d)
        item = rng.choice(["ride tickets", "raffle tickets", "food tickets", "game tokens"])
        prompt = (f"{name} has ${B} to spend at a fair that charges ${f} for entry plus "
                  f"${p} for each of the {item}. Which inequality represents the number of "
                  f"{item} n that {name} can buy?")
        correct = f"{p}n + {f} ≤ {B}"
        ds = [(f"{p}n + {f} ≥ {B}", "Spending must not exceed the budget; the sign is reversed."),
              (f"{f}n + {p} ≤ {B}", "The per-item price, not the fee, multiplies n."),
              (f"{p}n ≤ {B} + {f}", "The fee reduces what is left for items; it isn't added to the budget."),
              (f"({p} + {f})n ≤ {B}", "The entry fee is paid once, not per item.")]
        expl = f"Cost is {p}n + {f}, which must be at most {B}: {correct}."
    elif d == "medium":
        tb, r = rng.randint(31, 80), rng.randint(5, 30)
        T = tb + r * rng.randint(4, 15) + rng.randint(0, r - 1)
        prompt = (f"A truck can carry at most {T} kilograms. It already holds a {tb}-kilogram "
                  f"toolbox, and each crate loaded weighs {r} kilograms. Which inequality gives the "
                  f"number of crates c that can be added?")
        correct = f"{r}c + {tb} ≤ {T}"
        ds = [(f"{r}c + {tb} ≥ {T}", "The load must stay at or below the limit."),
              (f"{r}c ≤ {T} + {tb}", "The toolbox uses up capacity; it doesn't add to it."),
              (f"{tb}c + {r} ≤ {T}", "The crate weight, not the toolbox, multiplies c."),
              (f"{r}c + {tb} < {T}", "Exactly reaching the limit is allowed ('at most').")]
        expl = f"Total weight {r}c + {tb} must be at most {T}: {correct}."
    else:
        a, b = rng.randint(2, 9), rng.randint(2, 9)
        if a == b:
            b += 1
        m0, s0 = rng.randint(5, 20), rng.randint(5, 20)      # a batch that meets both conditions
        T, M = m0 + s0 - rng.randint(0, 3), a * m0 + b * s0 + rng.randint(0, 10)
        prompt = (f"A bakery makes muffins and scones. Each muffin takes {a} minutes of "
                  f"oven time and each scone takes {b} minutes, and the oven is available "
                  f"for at most {M} minutes. The bakery must make at least {T} items in all. "
                  f"If m muffins and s scones are made, which system of inequalities "
                  f"represents the constraints?")
        correct = f"{a}m + {b}s ≤ {M}; m + s ≥ {T}"
        ds = [(f"{a}m + {b}s ≥ {M}; m + s ≤ {T}", "Both inequality directions are reversed."),
              (f"{a}m + {b}s ≤ {M}; m + s ≤ {T}", "'At least' {0} items means m + s ≥ {0}.".format(T)),
              (f"{b}m + {a}s ≤ {M}; m + s ≥ {T}", "The minutes per muffin and per scone are swapped."),
              (f"m + s ≤ {M}; {a}m + {b}s ≥ {T}", "Oven minutes, not item counts, are limited by {0}.".format(M))]
        expl = (f"Oven time {a}m + {b}s cannot exceed {M}, and the count m + s must be "
                f"at least {T}.")
    return _text_mc(rng, prompt, correct, ds, subskill="one_variable",
                    explanation=expl, tags=["algebra", "inequality", "model"], est=85,
                    verify=f"model {correct}")


def li_word_max(rng, d):
    """Maximum/minimum count from a budget constraint (numeric)."""
    name = rng.choice(NAMES)
    if d == "easy":
        item, low, high = rng.choice([("notebooks", 3, 9), ("snacks", 2, 6), ("posters", 5, 15), ("pens", 2, 5), ("paperbacks", 6, 15)])
        p, n = rng.randint(low, high), rng.randint(3, 30)
        B = p * n + rng.randint(0, p - 1)
        prompt = (f"{name} has ${B} and wants to buy as many {item} as possible at ${p} "
                  f"each. What is the greatest number of {item} {name} can buy?")
        val = n
        expl = f"{B} ÷ {p} {_is(Fraction(B, p))}, so {name} can buy {n} {item}. One more would cost ${p * (n + 1)} in all."
        ds = [(n + 1, f"{n + 1} {item} would cost ${p * (n + 1)}, more than ${B}."),
              (B - p, "Subtracting one price does not give a count."),
              (n - 1, "One more item still fits the budget."),
              (p, "That is the price, not the count.")]
    elif d == "medium":
        f, p, n = rng.randint(15, 60), rng.randint(25, 70), rng.randint(3, 14)
        B = f + p * n + rng.randint(0, p - 1)
        prompt = (f"A car rental costs ${f} plus ${p} per day. {name} can spend at most "
                  f"${B}. What is the maximum number of whole days {name} can rent the car?")
        val = n
        expl = (f"{f} + {p}d ≤ {B} gives {p}d ≤ {B - f}. {B - f} ÷ {p} {_is(Fraction(B - f, p))}, so the greatest whole number of days is {n}.")
        ds = [(n + 1, "That many days would exceed the budget."),
              (B // p, "Subtract the fixed cost before dividing by the daily rate."),
              (n - 1, "One more day still fits the budget."),
              (B - f, "That is the money left for daily charges, not the number of days.")]
    else:
        price = rng.randint(8, 40)
        cost = rng.randint(2, price - 3)
        fixed = rng.randint(50, 400)
        n = rng.randint(5, 60)
        # profit = (price - cost) n - fixed >= target
        target = (price - cost) * n - fixed - rng.randint(0, price - cost - 1)
        if target < 10:  # a "profit of at least $−58" is not a profit goal
            return li_word_max(rng, d)
        val = n
        prompt = (f"A club sells T-shirts for ${price} each. Each shirt costs ${cost} to "
                  f"make, and the club paid ${fixed} for a printing setup. What is the "
                  f"least number of shirts the club must sell to make a profit of at least "
                  f"${target}?")
        expl = (f"Each shirt brings in {price} − {cost} = {price - cost} dollars, so {price - cost}n − {fixed} ≥ {target} and {price - cost}n ≥ {target + fixed}. "
                f"{target + fixed} ÷ {price - cost} {_is(Fraction(target + fixed, price - cost))}, so the least whole number is {n}.")
        ds = [(n - 1, "That many shirts leaves the profit below the target."),
              (math.ceil((target + fixed) / price), "Use the profit per shirt (price − cost), not the price."),
              (math.ceil(target / (price - cost)), "The setup cost must be covered too."),
              (n + 1, "One fewer shirt already reaches the target.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="one_variable",
                       explanation=expl, tags=["algebra", "inequality", "word-problem"],
                       est=90, qtype="multi_step_math", verify=f"n={val}")


def li_ordered_pair(rng, d):
    """Which ordered pair satisfies an inequality / system of inequalities."""
    m = rng.choice([v for v in range(-4, 5) if v != 0])
    b = rng.randint(-6, 6)
    sym = rng.choice(["<", ">", "≤", "≥"])

    def ok(x, y, sym=sym, m=m, b=b):
        v = m * x + b
        return {"<": y < v, ">": y > v, "≤": y <= v, "≥": y >= v}[sym]

    if d == "medium":
        prompt = (f"Which of the following ordered pairs (x, y) is a solution to the "
                  f"inequality y {sym} {_lin(m, b)}?")
        pts = [(x, y) for x in range(-5, 6) for y in range(-9, 10)]
        good = [p for p in pts if ok(*p)]
        bad = [p for p in pts if not ok(*p)]
        gx, gy = rng.choice(good)
        bads = rng.sample(bad, 4)
        expl = (f"At x = {_m(gx)} the right side is {_plugged([m, b], gx)} = {_m(m * gx + b)}, and "
                f"{_m(gy)} {sym} {_m(m * gx + b)} is true.")
        ds = [(f"({_m(x)}, {_m(y)})", f"{_m(y)} {sym} {_m(m * x + b)} is false.") for x, y in bads]
        verify = f"({gx},{gy}) satisfies y {sym} {m}x+{b}"
    else:
        m2 = rng.choice([v for v in range(-4, 5) if v not in (0, m)])
        b2 = rng.randint(-6, 6)
        sym2 = rng.choice(["<", ">", "≤", "≥"])

        def ok2(x, y):
            return ok(x, y) and ok(x, y, sym2, m2, b2)
        pts = [(x, y) for x in range(-6, 7) for y in range(-10, 11)]
        good = [p for p in pts if ok2(*p)]
        bad = [p for p in pts if not ok2(*p) and (ok(*p) or ok(*p, sym2, m2, b2))]
        if len(good) < 1 or len(bad) < 4:
            return li_ordered_pair(rng, d)
        gx, gy = rng.choice(good)
        bads = rng.sample(bad, 4)
        prompt = (f"y {sym} {_lin(m, b)}\ny {sym2} {_lin(m2, b2)}\nWhich ordered pair "
                  f"(x, y) is a solution to the system of inequalities above?")
        expl = (f"({_m(gx)}, {_m(gy)}) satisfies both: {_m(gy)} {sym} {_m(m * gx + b)} and "
                f"{_m(gy)} {sym2} {_m(m2 * gx + b2)}.")
        def fails(x, y):
            one = ok(x, y)
            return (f"It passes the {'first' if one else 'second'} inequality but not the {'second' if one else 'first'}: "
                    f"{_m(y)} {sym2 if one else sym} {_m((m2 if one else m) * x + (b2 if one else b))} is false.")
        ds = [(f"({_m(x)}, {_m(y)})", fails(x, y)) for x, y in bads]
        verify = f"({gx},{gy}) satisfies both"
    return _text_mc(rng, prompt, f"({_m(gx)}, {_m(gy)})", ds, subskill="graph_regions",
                    explanation=expl, tags=["algebra", "inequality", "graph"], est=90,
                    verify=verify)


def li_must_be_true(rng, d):
    """If x satisfies an inequality, which statement must be true (text)."""
    x0 = rng.randint(-6, 12)
    k = rng.randint(2, 6)
    c = rng.randint(1, 12)
    prompt = f"If x > {_m(x0)}, which of the following must be true?"
    correct = f"{k}x + {c} > {_m(k * x0 + c)}"
    ds = [(f"{k}x + {c} > {_m(k * (x0 + c))}", f"Only {_m(x0)} is multiplied by {k}. The {c} is added afterward."),
          (f"−x > {_m(-x0)}", "Multiplying by −1 flips the inequality."),
          (f"x − {c} > {_m(x0)}", f"Subtracting {c} lowers the boundary to {_m(x0 - c)}."),
          # x > x0 ≥ 0 DOES imply x² > x0², so that option only works for x0 < 0.
          (f"x² > {x0 * x0}", "Squaring doesn't preserve inequalities when x can be negative or small.")
          if x0 < 0 else
          (f"x² > {(x0 + 1) ** 2}", f"x can be just above {x0} (for example, {x0}.5), so x² need not exceed {(x0 + 1) ** 2}.")]
    expl = (f"Multiplying x > {_m(x0)} by the positive number {k} gives {k}x > {_m(k * x0)}, "
            f"and adding {c} gives {correct}.")
    return _text_mc(rng, prompt, correct, ds, subskill="one_variable",
                    explanation=expl, tags=["algebra", "inequality", "reasoning"], est=70,
                    verify=f"x>{x0} -> {k}x+{c}>{k * x0 + c}")


def li_gridin(rng, d):
    """Grid-in: an extreme integer value satisfying an inequality."""
    if d == "easy":
        a, x, b = rng.randint(2, 12), rng.randint(2, 20), rng.randint(1, 30)
        c = a * x + b
        prompt = f"What is the greatest integer value of x for which {_lin(a, b)} ≤ {c}?"
        val = x
        expl = f"{a}x ≤ {c - b}, so x ≤ {x}. The greatest integer is {x}."
    elif d == "medium":
        a, x, b = rng.randint(2, 9), rng.randint(2, 20), rng.randint(1, 30)
        c = b - a * x
        prompt = f"What is the least integer value of x for which {_lin(-a, b)} ≤ {_m(c)}?"
        val = x
        expl = f"{_m(-a)}x ≤ {_m(c - b)}; dividing by {_m(-a)} flips the sign: x ≥ {x}."
    else:
        a = rng.randint(2, 8)
        lo_x = rng.randint(-5, 5)
        hi_x = lo_x + rng.randint(3, 9)
        b = rng.choice([v for v in range(-10, 11) if v != 0])
        prompt = (f"How many integers x satisfy {_m(a * lo_x + b)} ≤ {_lin(a, b)} < "
                  f"{_m(a * hi_x + b)}?")
        val = hi_x - lo_x
        expl = (f"Subtract {_m(b)} and divide by {a}: {_m(lo_x)} ≤ x < {_m(hi_x)}. The integers "
                f"from {_m(lo_x)} to {_m(hi_x - 1)} number {val}.")
    return _spr_num(prompt, val, subskill="one_variable", explanation=expl,
                    tags=["algebra", "inequality", "grid-in"], est=75, verify=f"val={val}")


li_gridin.sat_only = True


# --------------------------------------------------------------------------- #
# systems_of_equations
# --------------------------------------------------------------------------- #
def _eliminate(a1, b1, c1, a2, b2, c2, x, y):
    """The steps of elimination for a₁x + b₁y = c₁, a₂x + b₂y = c₂, whose solution is (x, y)."""
    whole = math.lcm(abs(b1), abs(b2))
    k1, k2 = whole // abs(b1), whole // abs(b2)
    by = [f"the {n} equation by {k}" for n, k in (("first", k1), ("second", k2)) if k > 1]
    add = (b1 > 0) != (b2 > 0)
    s = 1 if add else -1
    if not add and k1 * a1 < k2 * a2:
        s, order = -1, "Subtract the first from the second"
        left, right = k2 * a2 - k1 * a1, k2 * c2 - k1 * c1
    else:
        order = "Add the equations" if add else "Subtract the second from the first"
        left, right = k1 * a1 + s * k2 * a2, k1 * c1 + s * k2 * c2
    start = f"Multiply {' and '.join(by)}. {order}" if by else order
    line = _joined(_t(a1, f"({_m(x)})"), _t(b1, "y")) if a1 != 1 else _joined(_m(x), _t(b1, "y"))
    return (f"{start}: {_t(left, 'x')} = {_m(right)}" + (f", so x = {_m(x)}" if left != 1 else "")
            + f". Then {line} = {_m(c1)} gives y = {_m(y)}.")


def sys_solve(rng, d):
    """Solve a 2×2 linear system for x, y, or a combination."""
    x = rng.randint(-8, 12)
    y = rng.randint(-8, 12)
    if d == "easy":
        x, y = rng.randint(1, 12), rng.randint(1, 12)
        a1, b1 = 1, rng.randint(1, 5)
        a2, b2 = rng.randint(1, 5), rng.choice([-1, 1]) * rng.randint(1, 5)
        if a1 * b2 - a2 * b1 == 0:
            b2 += 1
        target = rng.choice(["x", "y"])
    elif d == "medium":
        a1, b1 = rng.randint(2, 7), rng.choice([-1, 1]) * rng.randint(1, 7)
        a2, b2 = rng.randint(1, 7), rng.choice([-1, 1]) * rng.randint(1, 7)
        while a1 * b2 - a2 * b1 == 0:
            a2 = rng.randint(1, 7)
        target = rng.choice(["x", "y", "x + y"])
    else:
        a1, b1 = rng.randint(2, 9), rng.choice([-1, 1]) * rng.randint(2, 9)
        a2, b2 = rng.randint(2, 9), rng.choice([-1, 1]) * rng.randint(2, 9)
        while a1 * b2 - a2 * b1 == 0:
            a2 = rng.randint(2, 9)
        target = rng.choice(["x + y", "x − y", "xy", "2x + y"])
    c1 = a1 * x + b1 * y
    c2 = a2 * x + b2 * y
    val = {"x": x, "y": y, "x + y": x + y, "x − y": x - y, "xy": x * y,
           "2x + y": 2 * x + y}[target]
    e1 = f"{_lin(a1, 0)} {'+' if b1 > 0 else '−'} {_coef(abs(b1), 'y')} = {_m(c1)}"
    e2 = f"{_lin(a2, 0)} {'+' if b2 > 0 else '−'} {_coef(abs(b2), 'y')} = {_m(c2)}"
    prompt = rng.choice([
        f"{e1}\n{e2}\nIf (x, y) is the solution to the system of equations above, what is the value of {target}?",
        f"The system of equations {e1} and {e2} has solution (x, y). What is the value of {target}?",
        f"{e1}\n{e2}\nWhat is the value of {target} for the solution (x, y) of the system above?"])
    expl = _eliminate(a1, b1, c1, a2, b2, c2, x, y) + ("" if target in ("x", "y") else f" So {target} = {_m(val)}.")
    others = {"x": x, "y": y, "x + y": x + y, "x − y": x - y, "xy": x * y}
    order = {"x": ("y", "x + y", "x − y"), "y": ("x", "x + y", "x − y")}.get(target, ("x", "x − y" if target == "x + y" else "x + y", "y"))
    ds = [(others[o], f"This is {o}, not {target}.") for o in order]
    ds.insert(2, (-val, "The size is right, but the sign is wrong."))
    return _numeric_mc(rng, prompt, val, ds, subskill="elimination",
                       explanation=expl, qtype="multi_step_math",
                       tags=["algebra", "systems"], est=95, verify=f"x={x},y={y}")


def sys_substitution(rng, d):
    """Intersection of two lines given in slope-intercept form."""
    m1 = rng.choice([v for v in range(-6, 7) if v != 0])
    m2 = rng.choice([v for v in range(-6, 7) if v not in (0, m1)])
    if d == "easy":
        m1, m2 = max(m1, m2), min(m1, m2)
    x = rng.randint(-8, 10) if d != "easy" else rng.randint(2, 15)
    b1 = rng.randint(-15, 15)
    y = m1 * x + b1
    b2 = y - m2 * x
    which = rng.choice(["x", "y"]) if d != "easy" else "x"
    val = x if which == "x" else y
    prompt = rng.choice([
        f"y = {_lin(m1, b1)}\ny = {_lin(m2, b2)}\nThe graphs of the equations above intersect at the point (x, y). What is the value of {which}?",
        f"In the xy-plane, the lines y = {_lin(m1, b1)} and y = {_lin(m2, b2)} intersect at a single point. What is the {which}-coordinate of that point?"])
    expl = (f"Set the right sides equal: {_lin(m1, b1)} = {_lin(m2, b2)} → {_t(m1 - m2, 'x')} = "
            f"{_m(b2 - b1)} → x = {_m(x)}. Then y = {_plugged([m1, b1], x)} = {_m(y)}.")
    ds = [(m1 - m2, f"That is the number in front of x. Divide {_m(b2 - b1)} by it.")] if which == "x" else []
    ds += [(y if which == "x" else x, "That is the other coordinate of the intersection."), (-val, "The size is right, but the sign is wrong.")]
    ds += [(b2 - b1, f"This is {_t(m1 - m2, 'x')}, not x."), (b1 + b2, "The constants are subtracted, not added.")] if which == "x" else [
        (b1, "That is where the first line crosses the y-axis."), (b2, "That is where the second line crosses the y-axis.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="substitution",
                       explanation=expl, tags=["algebra", "systems"], est=85,
                       verify=f"intersection ({x},{y})")


def sys_word(rng, d):
    """Word problems that translate to a system."""
    name = rng.choice(NAMES)
    if d == "easy":
        a = rng.randint(5, 40)
        b = rng.randint(1, a - 1)
        s, diff = a + b, a - b
        prompt = (f"The sum of two numbers is {s} and their difference is {diff}. What "
                  f"is the larger number?")
        val = a
        expl = f"Adding x + y = {s} and x − y = {diff} gives 2x = {s + diff}, so x = {a}."
        ds = [(b, "This is the smaller number."),
              (s // 2, "Averaging the sum ignores the difference."),
              (s - diff, "That is twice the smaller number."),
              (s + diff, "That is twice the larger number.")]
    elif d == "medium":
        pa, pc = rng.randint(8, 20), rng.randint(3, 7)
        na, nc = rng.randint(10, 80), rng.randint(10, 80)
        n, T = na + nc, pa * na + pc * nc
        prompt = (f"A theater sold {n} tickets for a show. Adult tickets cost ${pa} and "
                  f"child tickets cost ${pc}, and the total collected was ${T}. How many "
                  f"adult tickets were sold?")
        val = na
        expl = (f"Let a + c = {n} and {pa}a + {pc}c = {T}. Substituting c = {n} − a: "
                f"{pa}a + {pc}({n} − a) = {T}, so {_last_step(pa - pc, T - pc * n, na, 'a')}")
        ds = [(nc, "This is the number of child tickets."),
              (T // pa, "Not all tickets were adult tickets."),
              (Fraction(n, 2), f"That would be an equal number of each kind, which costs {_money(Fraction(n * (pa + pc), 2))}, not ${T:,}."),
              (n - T // pa, "This takes the tickets that the money would buy at the adult price away from all the tickets.")]
    else:
        w1, w2 = rng.randint(2, 9), rng.randint(2, 9)
        if w1 == w2:
            w2 += 1
        n1, n2 = rng.randint(3, 30), rng.randint(3, 30)
        total_items, total_w = n1 + n2, w1 * n1 + w2 * n2
        prompt = (f"{name} packs {total_items} boxes for shipping. Small boxes weigh "
                  f"{w1} kg each and large boxes weigh {w2} kg each, and the whole shipment "
                  f"weighs {total_w} kg. How many large boxes are in the shipment?")
        val = n2
        expl = (f"With s small and g large boxes, s + g = {total_items} and {w1}s + {w2}g = {total_w}. Putting {total_items} − g in place of s "
                f"gives {_last_step(w2 - w1, total_w - w1 * total_items, n2, 'g')}")
        ds = [(n1, "This is the number of small boxes."),
              (total_w // w2, "Not every box is large; use the system."),
              (Fraction(total_items, 2), f"That would be an equal number of each kind, which weighs {float(Fraction(total_items * (w1 + w2), 2)):g} kg, not {total_w} kg."),
              (abs(n1 - n2), "That is the difference between the two numbers of boxes.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="substitution",
                       explanation=expl, qtype="multi_step_math",
                       tags=["algebra", "systems", "word-problem"], est=100,
                       verify=f"val={val}")


def sys_which_system(rng, d):
    """Choose the system that models the situation (text options)."""
    if d == "easy":
        p1, p2 = rng.randint(4, 9), rng.randint(10, 25)
        sold = rng.sample(range(4, 36), 2)                   # the counts come first, so the total can be reached
        n, T = sum(sold), p1 * sold[0] + p2 * sold[1]
        prompt = (f"A shop sold {n} books, some paperbacks at ${p1} each and some hardcovers at "
                  f"${p2} each, for a total of ${T}. If p paperbacks and h hardcovers were sold, "
                  f"which system of equations represents this situation?")
        correct = f"p + h = {n}; {p1}p + {p2}h = {T}"
        ds = [(f"p + h = {T}; {p1}p + {p2}h = {n}", "The number of books and the dollar total are swapped."),
              (f"p + h = {n}; {p2}p + {p1}h = {T}", "The prices are attached to the wrong kinds of book."),
              (f"p + h = {T}; {p2}p + {p1}h = {n}", "The two totals are swapped, and so are the two prices.")]
        expl = f"Counts add to {n}; money is {p1} per paperback and {p2} per hardcover, totaling {T}."
    else:
        r1, r2 = rng.randint(12, 20), rng.randint(5, 9)      # flat ground, then the climb
        flat, climb = rng.choice([(i, j) for i in range(1, 6) for j in range(1, 5) if i != j])     # equal hours would let the speeds be swapped
        h, D = flat + climb, r1 * flat + r2 * climb
        prompt = (f"A cyclist rode for a total of {h} hours. For part of the time she rode "
                  f"on flat ground at {r1} miles per hour, and for the rest she climbed at "
                  f"{r2} miles per hour, covering {D} miles in all. If f and c are the hours "
                  f"spent on flat ground and climbing, which system models the ride?")
        correct = f"f + c = {h}; {r1}f + {r2}c = {D}"
        ds = [(f"f + c = {D}; {r1}f + {r2}c = {h}", "Hours add to {0}, miles add to {1}.".format(h, D)),
              (f"f + c = {h}; {r2}f + {r1}c = {D}", "The speeds are matched to the wrong segments."),
              (f"f + c = {h}; f/{r1} + c/{r2} = {D}", "Distance is rate × time, not time ÷ rate."),
              (f"f + c = {D}; {r2}f + {r1}c = {h}", "The two totals are swapped, and so are the two speeds.")]
        expl = f"Times add to {h} hours; distances {r1}f and {r2}c add to {D} miles."
    return _text_mc(rng, prompt, correct, ds, subskill="substitution",
                    explanation=expl, tags=["algebra", "systems", "model"], est=85,
                    verify=f"system {correct}")


def sys_solution_count(rng, d):
    """How many solutions / value of a constant for no solution."""
    a, b = rng.randint(2, 9), rng.randint(2, 9)
    k = rng.randint(2, 4)
    c = rng.randint(1, 30)
    if d == "medium":
        case = rng.choice(["none", "inf", "one"])
        if case == "none":
            e2 = f"{k * a}x + {k * b}y = {k * c + rng.randint(1, 9)}"
            correct, note = "no solution", "The left sides are proportional but the right sides are not, so the lines are parallel."
        elif case == "inf":
            e2 = f"{k * a}x + {k * b}y = {k * c}"
            correct, note = "infinitely many solutions", f"The second equation is {k} times the first: the same line."
        else:
            e2 = f"{k * a}x + {k * b + rng.randint(1, 5)}y = {k * c}"
            correct, note = "exactly one solution", "The slopes differ, so the lines cross once."
        prompt = (f"{a}x + {b}y = {c}\n{e2}\nHow many solutions does the system of "
                  f"equations above have?")
        others = [s for s in ["no solution", "infinitely many solutions", "exactly one solution"]
                  if s != correct]
        why = {"no solution": {"inf": f"The constants keep the same ratio as the coefficients (1 to {k}), so the lines do not miss each other.",
                               "one": "Only parallel lines never meet. Here the x-coefficients and the y-coefficients have different ratios."},
               "infinitely many solutions": {"none": f"The coefficients keep the ratio 1 to {k}, but the constants do not, so these are two different lines.",
                                             "one": f"The x-coefficients have the ratio 1 to {k}, but the y-coefficients do not, so these are two different lines."},
               "exactly one solution": {"none": f"The x- and the y-coefficients have the same ratio, 1 to {k}, so the lines are parallel.",
                                        "inf": f"Every number in the second equation is {k} times the one above it, so both equations are the same line."}}
        ds = [(o, why[o][case]) for o in others] + [("exactly two solutions", "Two lines cannot cross exactly twice.")]
        expl = note
        verify = f"case={case}"
        subskill = "elimination"
    else:
        # ax + by = c ; (ka)x + p y = q  no solution -> p = kb and q != kc
        q = k * c + rng.randint(1, 9)
        prompt = (f"{a}x + {b}y = {c}\n{k * a}x + py = {q}\nIn the system of equations "
                  f"above, p is a constant. For what value of p does the system have no "
                  f"solution?")
        correct = k * b
        ds = [(k * c, "That makes the constants proportional, not the y-coefficients."),
              (b, "The y-coefficient must scale by the same factor as the x-coefficient."),
              (k * a, "That is the x-coefficient; find the matching y-coefficient."),
              (Fraction(b, k), f"Multiply {b} by {k}; don't divide.")]
        expl = (f"No solution means parallel lines: the coefficients must be proportional "
                f"with factor {k} (since {k * a} = {k}·{a}), so p = {k}·{b} = {k * b}, while "
                f"{q} ≠ {k}·{c} keeps the lines distinct.")
        verify = f"p={k * b}"
        subskill = "elimination"
        return _numeric_mc(rng, prompt, correct, ds, subskill=subskill,
                           explanation=expl, tags=["algebra", "systems", "reasoning"],
                           est=95, verify=verify)
    return _text_mc(rng, prompt, correct, ds, subskill=subskill, explanation=expl,
                    tags=["algebra", "systems", "reasoning"], est=85, verify=verify)


def sys_gridin(rng, d):
    """Grid-in: value from a system's solution."""
    x, y = rng.randint(1, 12), rng.randint(1, 12)
    if d == "easy":
        b1 = rng.randint(1, 5)
        a2, b2 = rng.randint(1, 5), -rng.randint(1, 5)
        a1 = 1
        target, val = rng.choice([("x", x), ("y", y)])
    elif d == "medium":
        a1, b1 = rng.randint(2, 7), rng.randint(1, 7)
        a2, b2 = rng.randint(1, 7), -rng.randint(1, 7)
        while a1 * b2 - a2 * b1 == 0:
            a2 += 1
        target, val = rng.choice([("x", x), ("y", y), ("x + y", x + y)])
    else:
        a1, b1 = rng.randint(2, 9), rng.randint(2, 9)
        a2, b2 = rng.randint(2, 9), -rng.randint(2, 9)
        while a1 * b2 - a2 * b1 == 0:
            a2 += 1
        target, val = rng.choice([("xy", x * y), ("x + y", x + y), ("3x − y", 3 * x - y)])
        if val < 0:
            target, val = "x + y", x + y
    c1, c2 = a1 * x + b1 * y, a2 * x + b2 * y
    e1 = f"{_lin(a1, 0)} {'+' if b1 > 0 else '−'} {_coef(abs(b1), 'y')} = {_m(c1)}"
    e2 = f"{_lin(a2, 0)} {'+' if b2 > 0 else '−'} {_coef(abs(b2), 'y')} = {_m(c2)}"
    prompt = (f"{e1}\n{e2}\nIf (x, y) satisfies the system of equations above, what is "
              f"the value of {target}?")
    expl = _eliminate(a1, b1, c1, a2, b2, c2, x, y) + ("" if target in ("x", "y") else f" So {target} = {val}.")
    return _spr_num(prompt, val, subskill="elimination", explanation=expl,
                    tags=["algebra", "systems", "grid-in"], est=95, verify=f"x={x},y={y}")


sys_gridin.sat_only = True


# --------------------------------------------------------------------------- #
# functions
# --------------------------------------------------------------------------- #
def _fx(a, b, c=None):
    """'3x + 5' or '2x² − 3x + 1' with clean signs."""
    if c is None:
        return _lin(a, b)
    s = "x²" if a == 1 else ("−x²" if a == -1 else f"{_m(a)}x²")
    if b:
        s += f" {'+' if b > 0 else '−'} {'x' if abs(b) == 1 else str(abs(b)) + 'x'}"
    if c:
        s += f" {_pm(c)}"
    return s


def fn_evaluate(rng, d):
    """Evaluate f(k) for a linear (easy) or quadratic (medium/hard) rule."""
    if d == "easy":
        a, b, k = rng.randint(2, 12), rng.randint(-15, 15), rng.randint(-8, 10)
        val = a * k + b
        rule = _fx(a, b)
        expl = f"f({_m(k)}) = {_plugged([a, b], k)} = {f'{_joined(_m(a * k), _m(b))} = ' if b and k else ''}{_m(val)}."
        ds = [(a + k + b, f"This adds {_m(k)} to {_m(a)} instead of multiplying."),
              (a * k - b, f"The constant is {_m(b)}; this uses {_m(-b)}."),
              (val + a, f"This is f({_m(k + 1)})."),
              (a * (k + b), f"Only {_m(k)} is multiplied by {a}, not the {_m(b)}.")]
    else:
        a = rng.randint(1, 6) if d == "medium" else rng.choice([-3, -2, -1, 2, 3, 4, 5])
        b = rng.randint(-9, 9)
        c = rng.randint(-12, 12)
        k = rng.choice([-5, -4, -3, -2, -1, 2, 3, 4, 5, 6]) if d == "medium" else rng.choice([-7, -6, -5, -4, -3, 4, 5, 6, 7])
        val = a * k * k + b * k + c
        rule = _fx(a, b, c)
        expl = (f"f({_m(k)}) = {_plugged([a, b, c], k)} = "
                + (f"{_joined(_m(a * k * k), _m(b * k), _m(c))} = " if b or c else "") + f"{_m(val)}.")
        ds = [(a * k + b * k + c, "This squares only the coefficient, not x."),
              (a * k * k - b * k + c, "The middle term has the wrong sign."),
              (-a * k * k + b * k + c, f"({_m(k)})² is positive; don't carry the sign through the square.") if k < 0 else
              (2 * a * k + b * k + c, f"{k}² is {k}·{k}, not 2·{k}."),
              (a * a * k * k + b * k + c, f"Only {_br(k)} is squared, not {_br(a)}·{_br(k)}.")]
    prompt = rng.choice([
        f"The function f is defined by f(x) = {rule}. What is the value of f({_m(k)})?",
        f"If f(x) = {rule}, what is f({_m(k)})?",
        f"For the function f defined by f(x) = {rule}, what is f({_m(k)})?"])
    return _numeric_mc(rng, prompt, val, ds, subskill="evaluate", explanation=expl,
                       tags=["functions", "evaluate"], est=70 if d == "easy" else 85,
                       verify=f"f({k})={val}")


def fn_solve_input(rng, d):
    """Given f(x) = N, find x (or the zero of f)."""
    a = rng.randint(2, 9)
    x = rng.choice([v for v in range(-9, 10) if v != 0])
    b = rng.randint(-12, 12)
    if d == "easy":
        x = rng.randint(1, 12)
        n = a * x + b
        prompt = f"The function f is defined by f(x) = {_fx(a, b)}. If f(x) = {_m(n)}, what is the value of x?"
        expl = f"Set {_fx(a, b)} = {_m(n)}: {a}x = {_m(n - b)}, so x = {_m(x)}."
        ds = [(n - b, f"This is {a}x; divide by {a}."),
              (n + b, f"{_undo(b)} on both sides, then divide by {a}."),
              (a * n + b, f"This is f({_m(n)}). The question gives the output, {_m(n)}, and asks for the input."),
              (Fraction(n, a), f"{_undo(b)} before dividing by {a}." if b else "Divide by the coefficient.")]
        val = x
    elif d == "medium":
        b = -a * x
        prompt = rng.choice([
            f"The function f is defined by f(x) = {_fx(a, b)}. For what value of x is f(x) = 0?",
            f"What is the zero of the function f(x) = {_fx(a, b)}?"])
        expl = f"Set {_fx(a, b)} = 0: {a}x = {_m(-b)}, so x = {_m(x)}."
        ds = [(b, "That is f(0), the y-intercept, not the zero."),
              (-x, f"The sign is wrong: f({_m(-x)}) = {_m(2 * b)}, not 0."),
              (a, "That is the coefficient of x."),
              (Fraction(a, -b), "This inverts the division.")]
        val = x
    else:
        r = rng.choice([v for v in range(-9, 10) if v != 0])
        g = rng.choice([v for v in range(-9, 10) if v not in (0, r)])
        # f(x) = (x - r)(x - g) + k  ; find positive x with f(x) = k
        k = rng.randint(-10, 10)
        bb, cc = -(r + g), r * g + k
        rule = _fx(1, bb, cc)
        val = max(r, g)
        prompt = (f"The function f is defined by f(x) = {rule}. What is the greatest "
                  f"value of x for which f(x) = {_m(k)}?")
        expl = (f"Set {rule} = {_m(k)}: {_fx(1, bb, r * g)} = 0, which factors as "
                f"{_factors(-r, -g)} = 0. The solutions are {_m(r)} and {_m(g)}, and the greater is {_m(val)}.")
        ds = [(min(r, g), "That is the lesser solution."),
              (-val, f"The sign is wrong: the factor {_sh(-val)} is 0 at x = {_m(val)}."),
              (r + g, "That is the sum of the solutions, not one of them."),
              (k, "That is the output value, not the input.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="interpret", explanation=expl,
                       tags=["functions", "solve"], est=80, verify=f"x={val}")


def fn_table(rng, d):
    """Function given by a table (data_interpretation)."""
    xs = sorted(rng.sample(range(-4, 10), 5))
    if d == "easy":
        ys = [rng.randint(-10, 30) for _ in xs]
        if len(set(ys)) < 5:
            return fn_table(rng, d)
        i = rng.randrange(5)
        if rng.random() < 0.5:
            prompt = f"The table gives selected values of the function f. What is the value of f({_m(xs[i])})?"
            val = ys[i]
            expl = f"Find x = {_m(xs[i])} in the table; the corresponding f(x) is {_m(val)}."
            ds = [(xs[i], "That is the input, not the output."),
                  (ys[(i + 1) % 5], f"That is the output for x = {_m(xs[(i + 1) % 5])}."),
                  (ys[(i - 1) % 5], f"That is the output for x = {_m(xs[(i - 1) % 5])}."),
                  (sum(ys) // 5, "No calculation is needed; read the table.")]
        else:
            prompt = f"The table gives selected values of the function f. For what value of x is f(x) = {_m(ys[i])}?"
            val = xs[i]
            expl = f"Find {_m(ys[i])} in the f(x) column; the matching x is {_m(val)}."
            ds = [(ys[i], "That is the output; the question asks for the input."),
                  (xs[(i + 1) % 5], f"The output there is {_m(ys[(i + 1) % 5])}, not {_m(ys[i])}."),
                  (xs[(i - 1) % 5], f"The output there is {_m(ys[(i - 1) % 5])}, not {_m(ys[i])}."),
                  (-val if val else val + 1, f"The table does not give {_m(ys[i])} for this x.")]
        rows = [[x, y] for x, y in zip(xs, ys)]
        subskill = "evaluate"
    else:
        m = rng.choice([v for v in range(-6, 7) if v != 0])
        b = rng.choice([v for v in range(-12, 13) if v not in (0, m, -m)])
        ys = [m * x + b for x in xs]
        rows = [[x, y] for x, y in zip(xs, ys)]
        if d == "medium":
            k = rng.choice([v for v in range(-6, 15) if v not in xs])
            val = m * k + b
            prompt = (f"The table gives values of the linear function f. What is the "
                      f"value of f({_m(k)})?")
            expl = (f"From x = {_m(xs[0])} to x = {_m(xs[1])} the output changes by {_m(ys[1] - ys[0])}, which is {_m(m)} for "
                    f"each 1 in x. So f(x) = {_fx(m, b)}, and f({_m(k)}) = {_m(val)}.")
            ds = [(m * k, f"This leaves out f(0) = {_m(b)}."),
                  (m + k + b, f"Multiply the slope, {_m(m)}, by {_m(k)}; don't add them."),
                  (val + m, f"That is f({_m(k + 1)})."),
                  (b, "That is f(0); extend the pattern to x = {0}.".format(_m(k)))]
            subskill = "evaluate"
        else:
            prompt = ("The table gives values of the linear function f. Which equation "
                      "defines f?")
            val = f"f(x) = {_fx(m, b)}"
            expl = (f"From x = {_m(xs[0])} to x = {_m(xs[1])}, f changes by {_m(ys[1] - ys[0])}, so the slope is "
                    f"{_m(ys[1] - ys[0])}/{xs[1] - xs[0]} = {_m(m)}. Then {_m(ys[0])} = {_plugged([m, 0], xs[0])} + b gives b = {_m(b)}."
                    if xs[1] - xs[0] > 1 and xs[0] else
                    f"The slope is the change in f for each 1 in x, {_m(m)}. At x = 0 the output is {_m(b)}, so f(x) = {_fx(m, b)}.")
            ds = [(f"f(x) = {_fx(b, m)}", "The slope and intercept are swapped."),
                  (f"f(x) = {_fx(m, -b)}", f"This gives f({_m(xs[0])}) = {_m(m * xs[0] - b)}, but the table gives {_m(ys[0])}."),
                  (f"f(x) = {_fx(-m, b)}", "The outputs {0} as x increases, so the slope's sign is wrong.".format(
                      "increase" if m > 0 else "decrease")),
                  (f"f(x) = {_fx(m, ys[0])}", f"{_m(ys[0])} is f({_m(xs[0])}), not f(0)."),
                  (f"f(x) = {_fx(2 * m, b)}", "The slope is the change in f per unit change in x; check the x-spacing in the table.")]
            subskill = "interpret"
            return _text_mc(rng, prompt, val, ds, subskill=subskill, explanation=expl,
                            qtype="data_interpretation", tags=["functions", "table"],
                            est=90, stimulus=_table("Values of f", ["x", "f(x)"], rows),
                            verify=f"f(x)={m}x+({b})")
    return _numeric_mc(rng, prompt, val, ds, subskill=subskill, explanation=expl,
                       qtype="data_interpretation", tags=["functions", "table"],
                       est=70 if d == "easy" else 85,
                       stimulus=_table("Values of f", ["x", "f(x)"], rows),
                       verify=f"val={val}")


def fn_compose_transform(rng, d):
    """Composition f(g(k)) (medium) or a transformed function g(x) = f(x − h) + k (hard)."""
    a, b = rng.randint(2, 6), rng.randint(-8, 8)
    c, e = rng.randint(2, 5), rng.randint(-6, 6)
    k = rng.randint(-4, 5)
    if d == "medium":
        inner = c * k + e
        val = a * inner + b
        prompt = (f"The functions f and g are defined by f(x) = {_fx(a, b)} and "
                  f"g(x) = {_fx(c, e)}. What is the value of f(g({_m(k)}))?")
        expl = (f"First g({_m(k)}) = {_plugged([c, e], k)} = {_m(inner)}. Then "
                f"f({_m(inner)}) = {_plugged([a, b], inner)} = {_m(val)}.")
        ds = [(c * (a * k + b) + e, f"This is g(f({_m(k)})). Work from the inside out: g comes first."),
              ((a * k + b) * (c * k + e), "Composition is not multiplication."),
              (inner, f"That is g({_m(k)}); now put it into f."),
              ((a * k + b) + (c * k + e), "Composition is not addition.")]
    else:
        h, v = rng.choice([v for v in range(-5, 6) if v != 0]), rng.choice([v for v in range(-6, 7) if v != 0])
        # f(x) = a x^2 + b  ; g(x) = f(x - h) + v ; g(k)
        f_at = a * (k - h) ** 2 + b
        val = f_at + v
        rule = _fx(a, 0, b)
        prompt = (f"The function f is defined by f(x) = {rule}, and the function g is "
                  f"defined by g(x) = f(x {_pm(-h)}) {_pm(v)}. What is the value of g({_m(k)})?")
        expl = (f"g({_m(k)}) = f({_m(k)} {_pm(-h)}) {_pm(v)} = f({_m(k - h)}) {_pm(v)} = "
                f"{_joined(_t(a, f'({_m(k - h)})²'), _m(b), _m(v))} = {_m(val)}.")
        ds = [(a * (k + h) ** 2 + b + v, f"This squares {_m(k + h)}. Inside f stands {_m(k)} {_pm(-h)} = {_m(k - h)}."),
              (a * k * k + b + v, f"This squares {_m(k)}. Inside f stands {_m(k)} {_pm(-h)} = {_m(k - h)}."),
              (f_at, f"That is f({_m(k - h)}); the {_pm(v)} is still missing."),
              (f_at - v, f"The last step is {_pm(v)}, not {_pm(-v)}.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="evaluate", explanation=expl,
                       tags=["functions", "composition" if d == "medium" else "transformation"],
                       est=95, qtype="multi_step_math", verify=f"val={val}")


# Settings of fn_interpret: the model, f(0), its meaning and wrong meanings, the meaning of the
# slope and wrong meanings. A wrong meaning is (idea, words, note); an idea has a short and a
# long wording, so that by_length can make the right answer the shortest option, the longest or
# neither. {n} is the number the question asks about.
_OUT, _IN = "In {expr} the input is 0, not {n}.", "This makes {n} an input. It is an output."
_RATE, _FIRST = "That is the coefficient of the variable, the rate of change.", "That is the constant term, the value when the input is 0."
_AT, _WHEN = "{n} multiplies the variable; it is not a value of the variable.", "{n} multiplies the variable; it is not a value of the function."
_FN_MODELS = [
    ("The function p(t) = {b} − {m}t gives the amount of water, in gallons, remaining in a tank t minutes after a valve opens.", "p(0)",
     "the amount of water in the tank when the valve opens",
     [("rate", "the number of gallons drained each minute", _RATE), ("rate", "the amount of water, in gallons, that leaves the tank every minute", _RATE),
      ("output", "the water left after {n} minutes", _OUT), ("output", "the amount of water that remains in the tank after {n} minutes", _OUT),
      ("input", "the minutes until the tank is empty", _IN), ("input", "the number of minutes that the water takes to run out of the tank", _IN),
      ("change", "the total change in the amount of water over the first {n} minutes", "This is a starting value, not a change over time.")],
     "the number of gallons drained each minute",
     [("start", "the water in the tank at first", _FIRST), ("start", "the amount of water in the tank when the valve opens", _FIRST),
      ("output", "the water left after {n} minutes", _AT), ("output", "the amount of water that remains in the tank after {n} minutes", _AT),
      ("input", "the minutes until {n} gallons are left", _WHEN), ("input", "the number of minutes until {n} gallons remain in the tank", _WHEN),
      ("change", "the total number of gallons drained in the first {n} minutes", "The coefficient is the change in one minute.")]),
    ("The function C(n) = {m}n + {b} gives the cost, in dollars, of printing n posters.", "C(0)",
     "the cost before any posters are printed",
     [("rate", "the cost per poster", _RATE), ("rate", "the cost, in dollars, of printing each additional poster", _RATE),
      ("output", "the cost of {n} posters", _OUT), ("output", "the cost, in dollars, of printing {n} posters", _OUT),
      ("input", "the posters printed for ${n}", _IN), ("input", "the number of posters that can be printed for ${n}", _IN),
      ("change", "the total change in cost over the first {n} posters", "This is a starting value, not a change.")],
     "the cost per poster",
     [("start", "the starting cost", _FIRST), ("start", "the cost before any posters are printed", _FIRST),
      ("total", "the total cost", "The total cost is C(n), not the coefficient."), ("output", "the cost of printing {n} posters", _AT),
      ("made", "the posters made", "That is n, the input."), ("input", "the number of posters that cost ${n}", _WHEN),
      ("change", "the total change in cost over the first {n} posters", "The coefficient is the change for one poster.")]),
    ("The function h(t) = {b} + {m}t gives the height, in centimeters, of a plant t weeks after it was planted.", "h(0)",
     "the height of the plant when it was planted",
     [("rate", "the growth, in centimeters, each week", _RATE), ("rate", "the number of centimeters that the plant grows in each week", _RATE),
      ("output", "the height after {n} weeks", _OUT), ("output", "the height, in centimeters, that the plant reaches after {n} weeks", _OUT),
      ("input", "the weeks until it is {n} cm tall", _IN), ("input", "the number of weeks that the plant takes to grow {n} centimeters", _IN),
      ("change", "the total change in the height of the plant over the first {n} weeks", "This is a starting value, not a change over time.")],
     "the growth, in centimeters, each week",
     [("start", "the height at the start", _FIRST), ("start", "the height of the plant when it was planted", _FIRST),
      ("output", "the height after {n} weeks", _AT), ("output", "the height, in centimeters, that the plant reaches after {n} weeks", _AT),
      ("input", "the weeks until it is {n} cm tall", _WHEN), ("input", "the number of weeks until the plant is {n} centimeters tall", _WHEN),
      ("change", "the total growth, in centimeters, over the first {n} weeks", "The coefficient is the change in one week.")]),
]


def fn_interpret(rng, d):
    """Interpret a function model in context (text options)."""
    setup, expr, start, starts, rate, rates = rng.choice(_FN_MODELS)
    # a plant is planted at 5 to 60 cm and grows a few centimeters a week
    m, b = (rng.randint(2, 12), rng.randint(13, 60)) if expr == "h(0)" else (rng.randint(2, 25), rng.randint(30, 500))
    setup = setup.format(m=m, b=b)
    if d == "medium":
        n, correct, pool = b, start, starts
        prompt = f"{setup} Which of the following is the best interpretation of {expr} = {b}?"
        expl = f"{expr} is the output when the input is 0, so {b} is {correct}."
    else:
        n, correct, pool = m, rate, rates
        prompt = f"{setup} Which statement best describes the meaning of the number {m} in this model?"
        expl = f"In a linear model the coefficient of {'n' if expr == 'C(0)' else 't'} is the rate of change: {correct}."
    ds = by_length(rng, correct, [], [(text.format(n=n), why.format(n=n, expr=expr), idea) for idea, text, why in pool])
    return _text_mc(rng, prompt, correct, ds, subskill="interpret", explanation=expl,
                    tags=["functions", "interpret"], est=85, verify=f"interpret {expr}")


def fn_undefined(rng, d):
    """For what x is a rational function undefined, or f(x) = 0 for a product."""
    a = rng.randint(1, 9)
    b = rng.choice([v for v in range(-9, 10) if v not in (0, a)])      # (x + a)/(x + a) is 1, never 0
    if rng.random() < 0.5:
        prompt = (f"The function f is defined by f(x) = (x {_pm(a)})/(x {_pm(b)}). For what "
                  f"value of x is f(x) undefined?")
        val = -b
        expl = f"A fraction is undefined when its denominator is 0: x {_pm(b)} = 0 gives x = {_m(val)}."
        ds = [(-a, "That makes the numerator 0, so f(x) = 0 there; the function is defined."),
              (b, f"x {_pm(b)} is {_m(2 * b)} there, not 0."),
              (a, "The numerator's constant doesn't make f undefined."),
              (0, "f(0) is a perfectly good value here.")]
    else:
        prompt = (f"The function f is defined by f(x) = (x {_pm(a)})/(x {_pm(b)}). For what "
                  f"value of x is f(x) = 0?")
        val = -a
        expl = f"A fraction is 0 when its numerator is 0 (and the denominator isn't): x {_pm(a)} = 0 gives x = {_m(val)}."
        ds = [(-b, "That makes the denominator 0, so f is undefined there."),
              (a, f"The numerator x {_pm(a)} is {2 * a} there, not 0."),
              (b, "The denominator's constant isn't the zero of f."),
              (0, f"f(0) is {a}/{_br(b)}, which is not 0.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="interpret", explanation=expl,
                       tags=["functions", "rational"], est=75, verify=f"x={val}")


def fn_gridin(rng, d):
    """Grid-in: evaluate or invert a function."""
    if d == "easy":
        a, b, k = rng.randint(2, 12), rng.randint(-15, 15), rng.randint(-8, 10)
        val = a * k + b
        if val < 0:
            b, val = b + 2 * abs(val), abs(val)
            val = a * k + b
        prompt = f"The function f is defined by f(x) = {_fx(a, b)}. What is the value of f({_m(k)})?"
        expl = f"f({_m(k)}) = {_plugged([a, b], k)} = {_m(val)}."
    elif d == "medium":
        a, x, b = rng.randint(2, 9), rng.randint(1, 15), rng.randint(-12, 12)
        n = a * x + b
        val = x
        prompt = f"If f(x) = {_fx(a, b)} and f(x) = {_m(n)}, what is the value of x?"
        expl = f"{a}x = {_m(n - b)}, so x = {x}."
    else:
        a, b, c = rng.randint(1, 4), rng.randint(-6, 6), rng.randint(-9, 9)
        k = rng.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
        val = a * k * k + b * k + c
        if val < 0:
            c += -val + rng.randint(0, 5)
            val = a * k * k + b * k + c
        prompt = f"If f(x) = {_fx(a, b, c)}, what is the value of f({_m(k)})?"
        expl = f"f({_m(k)}) = {_plugged([a, b, c], k)} = {_m(val)}."
    return _spr_num(prompt, val, subskill="evaluate", explanation=expl,
                    tags=["functions", "grid-in"], est=75, verify=f"val={val}")


fn_gridin.sat_only = True


# --------------------------------------------------------------------------- #
# quadratics
# --------------------------------------------------------------------------- #
def _quad_str(b, c, a=1):
    """Format a·x² + b·x + c = 0, omitting unit coefficients and zero terms."""
    return _fx(a, b, c) + " = 0"


def q_roots(rng, d):
    """Solve a quadratic: pre-factored (easy), factor it (medium), non-monic (hard)."""
    if d == "easy":
        r1 = rng.randint(-9, 9)
        r2 = rng.choice([v for v in range(-9, 10) if v != r1])
        which = rng.choice(["greater", "lesser"])
        val = max(r1, r2) if which == "greater" else min(r1, r2)
        prompt = (f"What is the {which} of the two solutions to the equation "
                  f"{_factors(-r1, -r2)} = 0?")
        expl = (f"A product is 0 when a factor is 0: x = {_m(r1)} or x = {_m(r2)}. "
                f"The {which} is {_m(val)}.")
        ds = [(min(r1, r2) if which == "greater" else max(r1, r2), f"That is the {'lesser' if which == 'greater' else 'greater'} solution."),
              (-val, f"The sign is wrong: the factor {_sh(-val)} is 0 at x = {_m(val)}."),
              (r1 + r2, "That is the sum of the solutions."),
              (r1 * r2, "That is the product of the solutions.")]
    elif d == "medium":
        r1 = rng.randint(-9, -1)
        r2 = rng.randint(1, 9)
        b, c = -(r1 + r2), r1 * r2
        mode = rng.choice(["greater", "lesser", "sum", "product"])
        val = {"greater": r2, "lesser": r1, "sum": r1 + r2, "product": c}[mode]
        ask = {"greater": "the greater of the two solutions", "lesser": "the lesser of the two solutions",
               "sum": "the sum of the solutions", "product": "the product of the solutions"}[mode]
        prompt = f"What is {ask} to {_quad_str(b, c)}?"
        expl = (f"The equation factors as {_factors(-r1, -r2)} = 0, so x = {_m(r1)} "
                f"or x = {_m(r2)}; {ask} is {_m(val)}.")
        ds = [(r1 if mode != "lesser" else r2, "That is the other solution." if mode in ("greater", "lesser") else f"That is one of the solutions, not their {mode}."),
              (-val, "The size is right, but the sign is wrong."),
              (c if mode != "product" else r1 + r2, f"That is the {'product' if mode != 'product' else 'sum'} of the solutions."),
              (b, "That is the coefficient of x, not a solution.")]
    else:
        a = rng.choice([2, 3, 4, 5, 6])
        p = rng.choice([v for v in range(-7, 8) if v != 0 and math.gcd(abs(v), a) == 1])
        r2 = rng.choice([v for v in range(-6, 7) if v != 0])
        # (a x - p)(x - r2) = a x^2 - (a r2 + p) x + p r2
        b, c = -(a * r2 + p), p * r2
        root1 = Fraction(p, a)
        which = rng.choice(["greater", "lesser", "sum"])
        val = {"greater": max(root1, r2), "lesser": min(root1, r2), "sum": root1 + r2}[which]
        ask = f"the {which} of the two solutions" if which != "sum" else "the sum of the solutions"
        prompt = f"What is {ask} to the equation {_quad_str(b, c, a)}?"
        other = root1 + r2 - val if which != "sum" else root1
        expl = (f"Factor: ({_lin(a, -p)}){_factor(-r2)} = 0, so x = {num_str(root1)} or "
                f"x = {_m(r2)}. Then {ask} is {num_str(val)}.")
        ds = [(Fraction(a, p), f"{_lin(a, -p)} is 0 at x = {_m(Fraction(p, a))}, not at x = {_m(Fraction(a, p))}."),
              (other, "That is the other solution." if which != "sum" else "That is one of the solutions, not their sum."),
              (-val, f"The sign is wrong: put {_m(-val)} into the equation, and the left side is not 0." if which != "sum" else
               f"The sign is wrong: {_m(root1)} and {_m(r2)} add up to {_m(val)}."),
              (Fraction(-b, a), "That is the sum of the two solutions.") if which != "sum" else
              (Fraction(p * r2, a), "That is the product of the solutions.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="roots", explanation=expl,
                       tags=["quadratics", "factoring"], est=85, verify=f"val={num_str(val)}")


def q_vertex(rng, d):
    """Vertex / extreme value of a parabola."""
    if d == "easy":
        h, k = rng.randint(-9, 9), rng.randint(-15, 15)
        s = rng.choice([1, -1])
        rule = _joined(f"{'' if s > 0 else '−'}{_factor(-h)}²", k)
        which = "minimum" if s > 0 else "maximum"
        if rng.random() < 0.5:
            prompt = f"The function f is defined by f(x) = {rule}. What is the {which} value of f?"
            val = k
            expl = f"In vertex form the vertex is ({_m(h)}, {_m(k)}); the {which} value is {_m(k)}."
            ds = [(h, "That is the x-coordinate of the vertex, not the extreme value."),
                  (-k, "The number added after the square keeps its sign."),
                  (-h, "That is the opposite of the vertex's x-coordinate."),
                  (h + k, "Don't add the two coordinates.")]
        else:
            prompt = f"The function f is defined by f(x) = {rule}. At what value of x does f reach its {which}?"
            val = h
            expl = f"The vertex of (x − h)² + k is at x = h; here h = {_m(h)}."
            ds = [(-h, f"{_sh(-h)} is 0 when x = {_m(h)}, so the sign is the opposite of what is written." if h else "The vertex is where the square is 0."),
                  (k, "That is the extreme value, not where it occurs."),
                  (-k, "That is the opposite of the extreme value."),
                  (h * h, "Don't square the shift.")]
    else:
        a = 1 if d == "medium" else rng.choice([-2, -1, 2, 3])
        h = rng.choice([v for v in range(-8, 9) if v])
        k = rng.randint(-20, 20)
        # a(x-h)^2 + k = a x^2 - 2 a h x + a h^2 + k
        b, c = -2 * a * h, a * h * h + k
        rule = _fx(a, b, c)
        which = "minimum" if a > 0 else "maximum"
        if d == "medium" or rng.random() < 0.5:
            prompt = f"The graph of y = {rule} in the xy-plane is a parabola. What is the x-coordinate of its vertex?"
            val = h
            expl = f"The vertex is at x = −b/(2a) = {_m(-b)}/{_br(2 * a)} = {_m(h)}."
            ds = [(-h, f"The sign is wrong: {_m(-b)}/{_br(2 * a)} is {_m(h)}."),
                  (k, "That is the y-coordinate of the vertex."),
                  (Fraction(-b, a), f"This divides {_m(-b)} by {_m(a)}. It has to be divided by 2·{_br(a)} = {_m(2 * a)}."),
                  (c, "That is the y-intercept, not the vertex.")]
        else:
            prompt = f"The function f is defined by f(x) = {rule}. What is the {which} value of f(x)?"
            val = k
            expl = (f"The vertex is at x = −b/(2a) = {_m(h)}; f({_m(h)}) = {_plugged([a, b, c], h)} = {_m(k)}.")
            ds = [(h, "That is the x-coordinate of the vertex, not the value of f there."),
                  (c, "That is f(0), not the extreme value."),
                  (-k, f"The sign is wrong: f({_m(h)}) = {_m(k)}."),
                  (k + a, f"This is f({_m(h + 1)}), one step to the side of the vertex.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="vertex", explanation=expl,
                       tags=["quadratics", "vertex"], est=80 if d == "easy" else 95,
                       verify=f"vertex ({h},{k})")


def q_discriminant(rng, d):
    """Number of real solutions (discriminant), or the k giving one solution."""
    if d == "hard" and rng.random() < 0.5:
        t = rng.randint(2, 9)
        a = 1
        # x^2 + kx + t^2 = 0 has one solution when k = ±2t
        prompt = (f"In the equation x² + kx + {t * t} = 0, k is a positive constant. If the "
                  f"equation has exactly one real solution, what is the value of k?")
        val = 2 * t
        expl = (f"One solution means b² − 4ac = 0: k² − 4·{t * t} = 0, so k² = {4 * t * t} "
                f"and k = {2 * t} (positive).")
        ds = [(t, "k² = 4·{0}, so k = 2·{1}, not {1}.".format(t * t, t)),
              (4 * t * t, "That is k², not k."),
              (t * t, "Set the discriminant to 0, not k equal to c."),
              (4 * t, f"The square of {4 * t} is {16 * t * t}, not {4 * t * t}.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="roots", explanation=expl,
                           tags=["quadratics", "discriminant"], est=95, verify=f"k={val}")
    cat = rng.choice([0, 1, 2])
    a = rng.randint(1, 3)
    if cat == 1:
        t = rng.randint(1, 6)
        b, c = 2 * a * t, a * t * t
    elif cat == 2:
        b, c = rng.randint(-8, 8), -rng.randint(1, 9)
    else:
        b, c = rng.randint(-4, 4), rng.randint(5, 9)
    eq = _quad_str(b, c, a)
    disc = b * b - 4 * a * c
    others = [n for n in (0, 1, 2) if n != cat]
    needs = {0: "negative", 1: "0", 2: "positive"}
    ds = [(n, f"That needs a discriminant that is {needs[n]}; here it is {_m(disc)}.") for n in others] + [

          (3, "A quadratic can have at most two real solutions.")]
    sign = ("positive (two roots)" if disc > 0 else
            "zero (one root)" if disc == 0 else "negative (no real roots)")
    prompt = rng.choice([f"How many distinct real solutions does {eq} have?",
                         f"{eq}\nHow many distinct real solutions does the equation above have?"])
    return _numeric_mc(rng, prompt, cat, ds, subskill="roots",
                       explanation=(f"The discriminant is b² − 4ac = ({_m(b)})² − 4·{a}·({_m(c)}) "
                                    f"= {_m(disc)}, which is {sign}."),
                       tags=["quadratics", "discriminant"], est=90, verify=f"D={disc}")


def q_equivalent_form(rng, d):
    """Factored form / equation with given roots (text options)."""
    r1 = rng.randint(-15, -1)
    r2 = rng.choice([v for v in range(1, 16) if v != -r1])
    b, c = -(r1 + r2), r1 * r2
    if d == "medium":
        prompt = f"Which of the following is equivalent to {_fx(1, b, c)}?"
        correct = f"(x {_pm(-r1)})(x {_pm(-r2)})"
        ds = [(f"(x {_pm(r1)})(x {_pm(r2)})", f"Expanding this gives {_t(-b, 'x')} in the middle, not {_t(b, 'x')}."),
              (f"(x {_pm(-r1)})(x {_pm(r2)})", f"Expanding this gives {_t(r2 - r1, 'x')} in the middle, not {_t(b, 'x')}."),
              (f"(x {_pm(r1)})(x {_pm(-r2)})", f"Expanding this gives {_t(r1 - r2, 'x')} in the middle, not {_t(b, 'x')}."),
              (f"(x {_pm(-r1 + 1)})(x {_pm(-r2)})" if -r1 + 1 != 0 else f"(x {_pm(-r1)})(x {_pm(-r2 + 1)})",
               "The constant terms must multiply to the constant {0}.".format(_m(c)))]
        expl = (f"Find two numbers with product {_m(c)} and sum {_m(b)}: {_m(-r1)} and {_m(-r2)}. "
                f"So the expression is {correct}.")
    else:
        prompt = f"Which equation has solutions x = {_m(r1)} and x = {_m(r2)}?"
        correct = _quad_str(b, c)
        ds = [(_quad_str(-b, c), "The x-coefficient is −(sum of roots); the sign is wrong."),
              (_quad_str(b, -c), "The constant is the product of the roots, including its sign."),
              (_quad_str(-b, -c), "Both the x-coefficient and the constant have the wrong sign."),
              (_quad_str(c, b), "The sum of the solutions belongs in the x-term and their product is the constant.")]
        expl = (f"The factors are {_factor(-r1)} and {_factor(-r2)}, and {_factors(-r1, -r2)} = {_fx(1, b, c)}. "
                f"(The solutions add to {_m(r1 + r2)} and multiply to {_m(c)}.)")
    return _text_mc(rng, prompt, correct, ds, subskill="factoring", explanation=expl,
                    tags=["quadratics", "factoring"], est=85, verify=f"roots {r1},{r2}")


def q_square_root(rng, d):
    """Solve x² = k or (x − a)² = k."""
    if d == "easy":
        n = rng.randint(2, 60)
        k = n * n
        prompt = rng.choice([f"If x² = {k} and x > 0, what is the value of x?",
                             f"What is the positive solution to x² − {k} = 0?",
                             f"If x² = {k}, what is the greater of the two solutions?"])
        val = n
        expl = f"x = √{k} = {n} (taking the positive root)."
        ds = [(k // 2, "Halving is not the inverse of squaring."),
              (n * 2, f"{2 * n}² is {4 * k}, not {k}."),
              (-n, "The question asks for the positive solution."),
              (n + 1, f"{n + 1}² is {(n + 1) ** 2}, not {k}.")]
    else:
        a = rng.choice([v for v in range(-20, 21) if v != 0])
        n = rng.randint(2, 15)
        k = n * n
        sols = (a + n, a - n)
        if d == "medium":
            prompt = f"If (x {_pm(-a)})² = {k}, what is the greatest possible value of x?"
            val = max(sols)
            expl = (f"Take square roots: x {_pm(-a)} = ±{n}, so x = {_m(a + n)} or x = {_m(a - n)}. "
                    f"The greatest is {_m(val)}.")
            ds = [(min(sols), "That is the lesser solution."),
                  (k + a, "Take the square root before solving for x."),
                  (a, "That is the center of the two solutions."),
                  (-val, "Sign slip after taking the square root.")]
        else:
            prompt = f"If (x {_pm(-a)})² = {k}, what is the sum of all possible values of x?"
            val = 2 * a
            expl = (f"x {_pm(-a)} = ±{n}, so x = {_m(a + n)} or x = {_m(a - n)}; the sum is "
                    f"{_m(2 * a)}.")
            ds = [(max(sols), "That is one solution, not the sum."),
                  (2 * n, "The solutions are symmetric about {0}, so their sum is 2({0}).".format(_m(a))),
                  (a, "That is the average of the solutions, not their sum."),
                  (-2 * a, f"The sign is wrong: the solutions lie on both sides of {_m(a)}, and so does half of their sum.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="roots", explanation=expl,
                       tags=["quadratics", "square-root"], est=75 if d == "easy" else 85,
                       verify=f"val={val}")


def q_projectile(rng, d):
    """Quadratic models: height of a launched object (hard)."""
    v = rng.choice([16, 32, 48, 64, 80, 96, 112])
    h0 = rng.choice([0, 16, 32, 48, 80, 96, 128, 144])
    rule = f"h(t) = −16t² + {v}t" + (f" + {h0}" if h0 else "")
    # roots of -16 t^2 + v t + h0 = 0  -> 16 t^2 - v t - h0 = 0
    disc = v * v + 64 * h0
    rt = math.isqrt(disc)
    if rt * rt != disc:
        return q_projectile(rng, d)
    t_ground = Fraction(v + rt, 32)
    t_peak = Fraction(v, 32)
    h_peak = -16 * t_peak * t_peak + v * t_peak + h0
    if rng.random() < 0.5:
        prompt = (f"A ball is thrown upward, and its height above the ground, in feet, t seconds "
                  f"after it is thrown is given by {rule}. After how many seconds does the ball "
                  f"hit the ground?")
        val = t_ground
        expl = (f"Set h(t) = 0: 16t² − {v}t{' − ' + str(h0) if h0 else ''} = 0 → t = "
                f"({v} ± √{disc})/32 = {num_str(val)} (the positive root).")
        ds = [(t_peak, "That is when the ball reaches its maximum height."),
              (Fraction(v, 16), "That is when the ball is back at its starting height, not on the ground.") if h0 else
              (v, "That is the starting speed, in feet per second, not a time."),
              (h_peak, "That is the maximum height, not a time."),
              (val + 1, "One second later the formula gives a height below the ground.")]
    else:
        prompt = (f"A ball is thrown upward, and its height above the ground, in feet, t seconds "
                  f"after it is thrown is given by {rule}. What is the maximum height, in feet, "
                  f"the ball reaches?")
        val = h_peak
        expl = (f"The vertex is at t = −b/(2a) = {v}/32 = {num_str(t_peak)}; h({num_str(t_peak)}) = "
                f"{num_str(val)} feet.")
        ds = [(t_peak, "That is the time of the peak, not the height."),
              (h0 + v - 16, "That is the height after 1 second."),
              (val - h0, f"That is how far the ball rises above its starting height, {h0} feet.") if h0 else
              (v * t_peak, "Subtract 16t² as well."),
              (t_ground, "That is when the ball lands.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="vertex", explanation=expl,
                       qtype="multi_step_math", tags=["quadratics", "model"], est=110,
                       verify=f"peak t={num_str(t_peak)} h={num_str(h_peak)} ground t={num_str(t_ground)}")


q_projectile.small_space = True


def q_gridin(rng, d):
    """Grid-in: a (positive) solution of a quadratic."""
    r1 = rng.randint(1, 12)
    if d == "easy":
        n = rng.randint(2, 60)
        prompt = rng.choice([f"If x² − {n * n} = 0 and x > 0, what is the value of x?",
                             f"What is the positive solution to the equation x² = {n * n}?",
                             f"If (x − {n})(x + {n}) = 0 and x > 0, what is the value of x?"])
        val = n
        expl = f"x² = {n * n}, so x = {n}."
    elif d == "medium":
        r2 = rng.randint(-15, -1)
        r1 = rng.randint(1, 15)
        b, c = -(r1 + r2), r1 * r2
        prompt = f"What is the positive solution to the equation {_quad_str(b, c)}?"
        val = r1
        expl = f"Factor: (x − {r1})(x {_pm(-r2)}) = 0, so the positive solution is {r1}."
    else:
        a = rng.choice([2, 3, 4, 5])
        p = rng.choice([v for v in range(1, 8) if math.gcd(v, a) == 1])
        r2 = -rng.randint(1, 7)
        b, c = -(a * r2 + p), p * r2
        prompt = f"What is the positive solution to the equation {_quad_str(b, c, a)}?"
        val = Fraction(p, a)
        expl = f"Factor: ({_lin(a, -p)})(x {_pm(-r2)}) = 0, so the positive solution is x = {num_str(val)}."
    return _spr_num(prompt, val, subskill="roots", explanation=expl,
                    tags=["quadratics", "grid-in"], est=85, verify=f"x={num_str(val)}")


q_gridin.sat_only = True


# --------------------------------------------------------------------------- #
# exponents_radicals
# --------------------------------------------------------------------------- #
def ex_rules(rng, d):
    """Apply product / quotient / power rules (string answers like 3^7)."""
    base = rng.randint(2, 9)
    if d == "easy":
        m, n = rng.randint(2, 8), rng.randint(2, 6)
        while m + n == m * n:
            n = rng.randint(2, 5)
        exp = m + n
        prompt = rng.choice([f"Which of the following is equal to {base}^{m} · {base}^{n}?",
                             f"What is {base}^{m} · {base}^{n} written as a single power?"])
        ds = _pow_distractors(rng, base, exp, [
            (f"{base}^{m * n}", "When multiplying powers you add the exponents, not multiply them."),
            (f"{base * base}^{m + n}", "The base does not change when multiplying powers."),
            (f"{base}^{abs(m - n)}", "Subtracting exponents applies to division, not multiplication.")])
        expl = f"Same base, multiplying: add exponents. {base}^{m}·{base}^{n} = {base}^{exp}."
    elif d == "medium":
        if rng.random() < 0.5:
            m, n = rng.randint(6, 12), rng.randint(2, 5)
            exp = m - n
            prompt = f"Which of the following is equal to {base}^{m} ÷ {base}^{n}?"
            ds = _pow_distractors(rng, base, exp, [
                (f"{base}^{m + n}", "Dividing powers subtracts exponents; it doesn't add them."),
                (f"{base}^{m * n}", "Don't multiply the exponents when dividing."),
                (f"1^{m - n}", "The base stays the same; only the exponents subtract.")])
            expl = f"Same base, dividing: subtract exponents. {base}^{m} ÷ {base}^{n} = {base}^{exp}."
        else:
            m, n = rng.randint(2, 6), rng.randint(2, 4)
            while m + n == m * n:
                m = rng.randint(3, 6)
            exp = m * n
            prompt = f"Which of the following is equal to ({base}^{m})^{n}?"
            specs = [(f"{base}^{m + n}", "A power of a power multiplies the exponents, not adds them."),
                     (f"{base * n}^{m}", "The base is unchanged by an outer exponent."),
                     (f"{base}^{m ** n}", "Multiply the exponents; don't raise one to the other.")]
            # (2^5)^2: "4^5" is also 2^10, so it can't be a distractor.
            specs = [sp for sp in specs if sp[0] != f"{base * n}^{m}" or (base * n) ** m != base ** exp]
            ds = _pow_distractors(rng, base, exp, specs)
            expl = f"A power raised to a power multiplies exponents: ({base}^{m})^{n} = {base}^{exp}."
    else:
        m, n = rng.randint(2, 5), rng.randint(2, 4)
        while m + n == m * n:
            m = rng.randint(3, 5)
        p = m * n + rng.randint(1, 6)
        exp = m * n - p
        prompt = f"Which of the following is equal to ({base}^{m})^{n} ÷ {base}^{p}?"
        ds = _pow_distractors(rng, base, exp, [
            (f"{base}^{m * n + p}", "Dividing subtracts the exponent; it doesn't add it."),
            (f"{base}^{m + n - p}", f"The exponents of a power of a power are multiplied, {_m(m)}·{_br(n)}, not added."),
            (f"{base}^{abs(exp)}", f"The sign is wrong: {_m(m)}·{_br(n)} − {_br(p)} = {_m(exp)}.")])
        expl = (f"({base}^{m})^{n} = {base}^{m * n}, then ÷ {base}^{p} subtracts: {base}^{exp}. "
                f"A negative exponent means a reciprocal: {base}^{exp} = 1/{base}^{abs(exp)}.")
    return _numeric_mc(rng, prompt, f"{base}^{exp}", ds, subskill="exponent_rules",
                       explanation=expl, tags=["exponents"], fmt=str, est=80,
                       verify=f"{base}^{exp}")


def _root_name(q):
    """'square root', 'cube root', 'fourth root'."""
    return ({2: "square", 3: "cube"}.get(q) or _ordinal(q)) + " root"


def ex_evaluate(rng, d):
    """Numeric evaluation: powers, negative exponents, fractional exponents."""
    if d == "easy":
        base = rng.randint(2, 15)
        e = rng.randint(2, 7 if base == 2 else 5 if base <= 4 else 3)
        val = base ** e
        prompt = rng.choice([f"What is the value of {base}^{e}?",
                             f"Which of the following is equal to {base}^{e}?",
                             f"If x = {base}^{e}, what is the value of x?",
                             f"{base}^{e} = ?"])
        expl = f"{base}^{e} = " + "·".join([str(base)] * e) + f" = {val}."
        ds = [(base * e, "This multiplies the base by the exponent instead of repeated multiplication."),
              (base ** (e - 1), "One factor short; count the multiplications."),
              (e ** base, f"This multiplies {base} factors of {e}. It should be {e} factors of {base}."),
              (base ** e + base, f"The last step is to multiply by {base}, not to add it.")]
    elif d == "medium":
        base, e = rng.choice([(2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (3, 1), (3, 2), (3, 3), (3, 4), (4, 1), (4, 2), (4, 3), (5, 1), (5, 2), (5, 3), (10, 1), (10, 2), (10, 3), (6, 1), (6, 2), (7, 1), (7, 2), (8, 1), (8, 2), (9, 1), (9, 2), (11, 1), (12, 1), (11, 2), (12, 2), (20, 1), (25, 1), (15, 1), (15, 2), (13, 1), (14, 1), (16, 1)])
        val = Fraction(1, base ** e)
        prompt = rng.choice([f"What is the value of {base}^(−{e})?",
                             f"Which of the following is equal to {base}^(−{e})?"])
        expl = f"A negative exponent means a reciprocal: {base}^(−{e}) = 1/{base}^{e} = {num_str(val)}."
        ds = [(-(base ** e), "A negative exponent does not make the value negative."),
              (Fraction(-1, base ** e), "The reciprocal is positive."),
              (base ** e, "The negative exponent means 1 over this."),
              (Fraction(1, base * e), "Compute the power first, then take the reciprocal.")]
    else:
        base, p, q = rng.choice([(8, 2, 3), (27, 2, 3), (16, 3, 4), (16, 3, 2), (25, 3, 2),
                                 (4, 3, 2), (9, 3, 2), (32, 2, 5), (64, 2, 3), (81, 3, 4),
                                 (8, 4, 3), (27, 4, 3), (16, 5, 4), (125, 2, 3), (64, 5, 6), (36, 3, 2),
                                 (100, 3, 2), (1000, 2, 3), (49, 3, 2), (64, 4, 3), (32, 3, 5),
                                 (81, 5, 4), (16, 1, 4), (27, 1, 3), (8, 1, 3), (81, 1, 4), (32, 1, 5),
                                 (64, 1, 6), (128, 2, 7), (125, 4, 3), (243, 2, 5), (1000, 1, 3),
                                 (64, 1, 3), (81, 1, 2), (121, 1, 2), (144, 3, 2), (8, 5, 3), (4, 5, 2)])
        root = round(base ** (1 / q))
        val = root ** p
        prompt = rng.choice([f"What is the value of {base}^({p}/{q})?",
                             f"Which of the following is equal to {base}^({p}/{q})?",
                             f"If x = {base}^({p}/{q}), what is the value of x?"])
        expl = (f"{base}^({p}/{q}) = ({base}^(1/{q}))^{p} = ({root})^{p} = {val}, since the "
                f"{_root_name(q)} of {base} is {root}.") if p > 1 else f"{base}^(1/{q}) is the {_root_name(q)} of {base}, which is {root}."
        ds = [(round(base * p / q), "Don't multiply the base by the fraction; the exponent means root then power."),
              (root ** q if root ** q != val else root ** p * 2, f"Raise the root to the numerator, {p}, not to the denominator, {q}." if root ** q != val else f"This doubles the right value."),
              (root, f"That is the {_root_name(q)}; now raise it to the power {p}."),
              (base ** p // root if base ** p % root == 0 else val + base, "Take the root first, then the power.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="exponent_rules", explanation=expl,
                       tags=["exponents", "evaluate"], est=70 if d == "easy" else 85,
                       verify=f"val={num_str(val)}")


def ex_radicals(rng, d):
    """Simplify or combine radicals (string answers like 4√3)."""
    if d == "easy":
        r = rng.choice([2, 3, 5, 6, 7, 10, 11, 13])
        a, b = rng.randint(2, 12), rng.randint(2, 12)
        op = rng.choice(["+", "−"])
        if op == "−" and a <= b:
            a, b = b + rng.randint(1, 4), b
        val = a + b if op == "+" else a - b
        prompt = f"Which of the following is equal to {a}√{r} {op} {b}√{r}?"
        correct = f"{_t(val, f'√{r}')}"
        ds = [(f"{_t(val, f'√{2 * r}')}", "The radicand doesn't change when adding like radicals."),
              (f"{_t(a * b, f'√{r}')}", f"{'Add' if op == '+' else 'Subtract'} the coefficients; don't multiply them."),
              (f"{val}", "The √{0} stays; only the coefficients combine.".format(r)),
              (f"{_t(a + b if op == '−' else a - b, f'√{r}')}", f"The problem {'adds' if op == '+' else 'subtracts'} the radicals.")]
        expl = f"Like radicals combine their coefficients: ({a} {op} {b})√{r} = {correct}."
    elif d == "medium":
        k = rng.randint(2, 12)
        r = rng.choice([2, 3, 5, 6, 7, 10, 11, 13, 14, 15, 17, 19, 21, 22, 23])
        if r == k:  # "r√k" would repeat the key
            return ex_radicals(rng, d)
        n = k * k * r
        prompt = f"Which of the following is equivalent to √{n}?"
        correct = f"{k}√{r}"
        ds = [(f"{r}√{k}", "The perfect-square factor comes out of the radical; the rest stays."),
              (f"{k * k}√{r}", "Taking the square root of {0} gives {1}, not {0}.".format(k * k, k)),
              (f"{k}√{r * k}" if r * k != n else f"{k}√{r + 1}", "Factor out the largest perfect square."),
              (f"{k * r}", "√{0} is not an integer; only the square factor simplifies.".format(n)),
              (f"{k + 1}√{r}", f"Check: ({k + 1}√{r})² = {(k + 1) ** 2 * r}, not {n}.")]
        expl = f"√{n} = √({k * k}·{r}) = √{k * k}·√{r} = {k}√{r}."
    else:
        c, a = rng.choice([v for v in range(1, 10)]), rng.randint(2, 9)
        b = rng.randint(1, 9)
        # sqrt(x + a) = b  -> x = b^2 - a ; with coefficient: c*sqrt(x+a) = c*b
        prompt = f"If √(x + {a}) {_pm(c)} = {b + c}, what is the value of x?"
        val = b * b - a
        expl = f"Isolate the radical: √(x + {a}) = {b}. Square: x + {a} = {b * b}, so x = {_m(val)}."
        ds = [((b + c) ** 2 - a, "Subtract {0} before squaring, not after.".format(c)),
              (b - a, "Square both sides to undo the square root."),
              (b * b + a, "Subtract {0} after squaring.".format(a)),
              (-val if val else val + 1, f"The sign is wrong: x is {b * b} − {a}." if val else f"Put 1 in: √(1 + {a}) is not {b}.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="radical_simplify", explanation=expl,
                           tags=["radicals", "equation"], est=90, verify=f"x={val}")
    return _text_mc(rng, prompt, correct, ds, subskill="radical_simplify", explanation=expl,
                    tags=["radicals"], est=80, verify=f"{correct}")


def ex_solve_exponential(rng, d):
    """Solve b^x = c type equations for x."""
    base = rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])
    if d == "easy":
        e = rng.randint(2, 7 if base <= 3 else 4 if base <= 6 else 3)
        prompt = rng.choice([f"If {base}^x = {base ** e}, what is the value of x?",
                             f"For what value of x is {base}^x equal to {base ** e}?",
                             f"{base}^x = {base ** e}\nWhat is the value of x in the equation above?"])
        val = e
        expl = f"{base ** e} = {base}^{e}, so x = {e}."
        ds = [(base ** e // base, "That is {0}^{1} divided by {0}, not an exponent.".format(base, e)),
              (e + 1, "Count the factors of {0} carefully.".format(base)),
              (e - 1, "Count the factors of {0} carefully.".format(base)),
              (base * e, "The exponent is the number of times {0} is a factor.".format(base))]
    elif d == "medium":
        e = rng.randint(2, 6 if base <= 3 else 3)
        k = rng.choice([v for v in range(-9, 10) if v != 0])
        prompt = rng.choice([f"If {base}^(x {_pm(k)}) = {base ** e}, what is the value of x?",
                             f"What value of x satisfies {base}^(x {_pm(k)}) = {base ** e}?"])
        val = e - k
        expl = f"{base ** e} = {base}^{e}, so x {_pm(k)} = {e} and x = {_m(val)}."
        ds = [(e, f"That is the whole exponent; still solve x {_pm(k)} = {e}."),
              (e + k, f"{'Subtract' if k > 0 else 'Add'} {abs(k)} on both sides; this does the opposite."),
              (base ** e - k, f"This sets x {_pm(k)} equal to {base ** e}. It is the exponent, and {base ** e} is {base}^{e}."),
              (-val if val else val + 1, f"With this x the exponent is {_m((-val if val else 1) + k)}, not {e}.")]
    else:
        # base^(a x) = (base^p)^? -> use different-looking bases: 4^x = 8 -> 2^(2x) = 2^3 -> x = 3/2
        b1, b2, e1, e2 = rng.choice([(4, 8, 2, 3), (8, 4, 3, 2), (9, 27, 2, 3), (27, 9, 3, 2),
                                     (4, 32, 2, 5), (16, 8, 4, 3), (8, 16, 3, 4), (25, 125, 2, 3),
                                     (4, 2, 2, 1), (9, 3, 2, 1), (8, 2, 3, 1), (16, 2, 4, 1), (32, 4, 5, 2)])
        k = rng.randint(1, 3)
        n = rng.randint(1, 3)
        # b1^(k x) = b2^n  -> base^(e1 k x) = base^(e2 n) -> x = e2 n / (e1 k)
        val = Fraction(e2 * n, e1 * k)
        lhs = f"{b1}^x" if k == 1 else f"{b1}^({k}x)"
        rhs = f"{b2}" if n == 1 else f"{b2}^{n}"
        prompt = f"If {lhs} = {rhs}, what is the value of x?"
        common = {4: 2, 8: 2, 16: 2, 32: 2, 2: 2, 9: 3, 27: 3, 3: 3, 25: 5, 125: 5}[b1]
        expl = (f"Write both sides with base {common}: {b1} = {common}^{e1} and {b2} = {common}^{e2}, "
                f"so {common}^({e1 * k}x) = {common}^{e2 * n}. Then {e1 * k}x = {e2 * n} and x = {num_str(val)}.")
        ds = [(Fraction(e1 * k, e2 * n), "This inverts the final ratio of exponents."),
              (Fraction(e2 * n, k) if e1 != 1 else val + 1, "Account for {0} = {1}^{2} as well.".format(b1, common, e1)),
              (Fraction(n, k), "Rewrite both numbers as powers of the same base first."),
              (e2 * n, "Divide by the exponent on the left side.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="exponent_rules", explanation=expl,
                       tags=["exponents", "equation"], est=75 if d == "easy" else 90,
                       verify=f"x={num_str(val)}")


def ex_algebraic(rng, d):
    """Exponent rules with variables (text options like 12x^7)."""
    a, b = rng.randint(2, 9), rng.randint(3, 9)
    m, n = rng.randint(2, 7), rng.randint(3, 7)
    if d == "medium":
        prompt = f"Which of the following is equivalent to ({a}x^{m})({b}x^{n})?"
        correct = f"{a * b}x^{m + n}"
        ds = [(f"{a * b}x^{m * n}", "Add the exponents when multiplying; don't multiply them."),
              (f"{a + b}x^{m + n}", "Multiply the coefficients; don't add them."),
              (f"{a + b}x^{m * n}", "Multiply coefficients and add exponents."),
              (f"{a * b}x^{abs(m - n) if m != n else m + n + 1}", "Subtracting exponents is for division.")]
        expl = f"Multiply coefficients ({a}·{b} = {a * b}) and add exponents ({m} + {n} = {m + n}): {correct}."
    else:
        kind = rng.choice(["power", "quotient"])
        if kind == "power":
            a = rng.randint(3, 5)
            n = rng.randint(2, 3)
            m = rng.randint(3, 7)
            prompt = f"Which of the following is equivalent to ({a}x^{m})^{n}?"
            correct = f"{a ** n}x^{m * n}"
            ds = [(f"{a}x^{m * n}", "The coefficient is raised to the power too."),
                  (f"{a * n}x^{m * n}", "Raise {0} to the {1} power; don't multiply.".format(a, n)),
                  (f"{a ** n}x^{m + n}", "Multiply the exponents for a power of a power."),
                  (f"{a ** n}x^{m ** n}" if m ** n != m * n else f"{a ** n}x^{m * n + 1}", "Multiply the exponents; don't raise one to the other.")]
            expl = f"Raise each factor to the power: {a}^{n} = {a ** n} and (x^{m})^{n} = x^{m * n}: {correct}."
        else:
            a = a * b
            m = n + rng.randint(1, 5)
            prompt = f"Which of the following is equivalent to {a}x^{m} / ({b}x^{n})?"
            correct = f"{a // b}x^{m - n}"
            ds = [(f"{a // b}x^{m + n}", "Subtract the exponents when dividing."),
                  (f"{a - b}x^{m - n}", "Divide the coefficients; don't subtract them."),
                  (f"{a // b}x^({m}/{n})" if m % n else f"{a // b}x^{m // n}", "Subtract the exponents; don't divide them."),
                  (f"{a}x^{m - n}", "Divide the coefficient by {0} as well.".format(b))]
            expl = f"Divide coefficients ({a} ÷ {b} = {a // b}) and subtract exponents ({m} − {n} = {m - n}): {correct}."
    return _text_mc(rng, prompt, correct, ds, subskill="exponent_rules", explanation=expl,
                    tags=["exponents", "algebraic"], est=80, verify=correct)


def ex_rewrite_radical(rng, d):
    """Convert between radical and rational-exponent forms (text options)."""
    p, q = rng.choice([(1, 2), (1, 3), (2, 3), (3, 2), (3, 4), (1, 4), (5, 2), (2, 5), (4, 3), (5, 3)])
    root = {2: "√", 3: "∛", 4: "∜", 5: "⁵√"}[q]
    if rng.random() < 0.5:
        prompt = f"Which of the following is equivalent to x^({p}/{q}) for x > 0?"
        under = f"(x^{p})" if p != 1 else "x"
        correct = f"{root}{under}"
        swapped = {2: "√", 3: "∛", 4: "∜", 5: "⁵√"}.get(p)
        ds = [(f"{swapped}(x^{q})" if p != 1 else f"x^{q}", "The denominator is the root index, the numerator is the power."),
              (f"x^{p}/x^{q}" if p != 1 else f"x/{q}", "A fractional exponent is a root, not a quotient."),
              (f"{'√' if q != 2 else '∜' if p == 3 else '∛'}{under}", f"The denominator {q} means the {_root_name(q)}."),
              (f"{p}{root}x" if p != 1 else f"{q}√x", "The numerator is a power on x, not a coefficient.")]
        expl = f"In x^({p}/{q}) the denominator {q} means the {_root_name(q)}" + (f" and the numerator {p} is the power" if p != 1 else "") + f", so it equals {correct}."
    else:
        prompt = f"Which of the following is equivalent to {root}(x^{p}) for x > 0?" if p != 1 else f"Which of the following is equivalent to {root}x for x > 0?"
        correct = f"x^({p}/{q})"
        def power(e):
            return "x" if e == 1 else f"x^{e}" if e.denominator == 1 else f"x^({e})"
        ds = [(power(Fraction(q, p)), "The root index goes in the denominator of the exponent." if p != 1 else
               f"This raises x to the power {q}. It should take the {_root_name(q)}."),
              (power(Fraction(p * q)), "A root divides the exponent; it doesn't multiply it.") if p != 1 else
              (f"x^(−{q})", "A negative exponent makes a reciprocal, not a root."),
              (power(Fraction(p, q + 1)), f"{root.strip()} is the {_root_name(q)}, so divide the exponent by {q}."),
              (power(Fraction(p, 2 * q)), f"This is the square root of the right answer; divide the exponent by {q} once.")]
        expl = f"{root}{f'(x^{p})' if p != 1 else 'x'} = x^({p}/{q}): a {_root_name(q)} divides the exponent by {q}."
    return _text_mc(rng, prompt, correct, ds, subskill="radical_simplify", explanation=expl,
                    tags=["radicals", "exponents"], est=80, verify=correct)


ex_rewrite_radical.small_space = True


def ex_gridin(rng, d):
    """Grid-in: exponent/radical values."""
    if d == "easy":
        base = rng.choice([2, 3, 4, 5, 6, 7, 10])
        e = rng.randint(2, 6 if base <= 3 else 4)
        prompt = f"If {base}^x = {base ** e}, what is the value of x?"
        val = e
        expl = f"{base ** e} = {base}^{e}, so x = {e}."
    elif d == "medium":
        k, r = rng.choice([(2, 3), (3, 2), (2, 5), (4, 3), (5, 2), (3, 5), (2, 7), (6, 2), (2, 11), (3, 7)])
        prompt = f"If √{k * k * r} = k√{r}, where k is a positive constant, what is the value of k?"
        val = k
        expl = f"√{k * k * r} = √({k * k}·{r}) = {k}√{r}, so k = {k}."
    else:
        base, p, q = rng.choice([(8, 2, 3), (27, 2, 3), (16, 3, 4), (16, 3, 2), (25, 3, 2), (4, 3, 2), (9, 3, 2), (32, 2, 5), (64, 2, 3), (81, 3, 4), (125, 2, 3)])
        root = round(base ** (1 / q))
        prompt = f"What is the value of {base}^({p}/{q})?"
        val = root ** p
        expl = f"{base}^({p}/{q}) = ({root})^{p} = {val}."
    return _spr_num(prompt, val, subskill="exponent_rules", explanation=expl,
                    tags=["exponents", "grid-in"], est=75, verify=f"val={val}")


ex_gridin.sat_only = True
ex_gridin.small_space = True


# --------------------------------------------------------------------------- #
# polynomials
# --------------------------------------------------------------------------- #
def _binom_str(coef, const):
    """Format (x + k) or (m x − k) style binomials for factor choices."""
    return f"({_lin(coef, const)})"


def _poly_str(coeffs):
    """coeffs high->low, e.g. [3, -2, 5] -> '3x² − 2x + 5'."""
    deg = len(coeffs) - 1
    parts = []
    for i, c in enumerate(coeffs):
        p = deg - i
        if c == 0:
            continue
        mag = abs(c)
        var = "" if p == 0 else ("x" if p == 1 else f"x{'²' if p == 2 else '³' if p == 3 else '^' + str(p)}")
        coef = "" if (mag == 1 and p > 0) else str(mag)
        term = coef + var
        if not parts:
            parts.append(("−" if c < 0 else "") + term)
        else:
            parts.append(("− " if c < 0 else "+ ") + term)
    return " ".join(parts) if parts else "0"


def poly_expand(rng, d):
    """Expand (ax + b)(cx + d) and read a coefficient."""
    if d == "easy":
        a, c = rng.randint(1, 6), rng.randint(1, 6)
        b, e = rng.randint(1, 9), rng.randint(1, 9)
        target = rng.choice(["x", "x", "const"])
    else:
        a, c = rng.randint(1, 7), rng.randint(1, 7)
        b = rng.choice([-1, 1]) * rng.randint(2, 9)
        e = rng.choice([-1, 1]) * rng.randint(2, 9)
        target = rng.choice(["x", "x2", "const"])
    expr = _binom_str(a, b) + _binom_str(c, e)
    x2, x1, const = a * c, a * e + b * c, b * e
    if target == "x2":
        val = x2
        prompt = f"In the expansion of {expr}, what is the coefficient of x²?"
        expl = f"The x² term is {_t(a, 'x')}·{_t(c, 'x')} = {_t(x2, 'x²')}."
        ds = [(x1, "This is the coefficient of x, not x²."),
              (const, "This is the constant term, not the x² coefficient."),
              (a + c, "Multiply the leading coefficients; don't add them."),
              (a * e, "That is one of the x-term products, not the x² product.")]
    elif target == "const":
        val = const
        prompt = f"In the expansion of {expr}, what is the constant term?"
        expl = f"The constant term is {_m(b)}·{_br(e)} = {_m(const)}."
        ds = [(x1, "This is the coefficient of x, not the constant."),
              (x2, "This is the coefficient of x², not the constant."),
              (b + e, "Multiply the constants; don't add them."),
              (-const, f"The product of {_m(b)} and {_m(e)} is {'positive' if const > 0 else 'negative'}.")]
    else:
        val = x1
        prompt = rng.choice([f"In the expansion of {expr}, what is the coefficient of x?",
                             f"If {expr} is written in the form px² + qx + r, what is the value of q?"])
        expl = (f"Two products contain x: {_t(a, 'x')}·{_br(e)} = {_t(a * e, 'x')} and {_m(b)}·{_t(c, 'x')} = {_t(b * c, 'x')}. "
                f"The coefficient of x is {_m(a * e)} + {_br(b * c)} = {_m(x1)}.")
        ds = [(x2, "This is the coefficient of x², not x."),
              (const, "This is the constant term, not the x coefficient."),
              (a * e, "This includes only one of the two x-terms."),
              (a * e - b * c, "Add the Outer and Inner products; don't subtract.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="operations", explanation=expl,
                       tags=["polynomials", "foil"], est=80, verify=f"x2={x2},x={x1},c={const}")


def poly_add_sub(rng, d):
    """Add or subtract polynomials (text options)."""
    p = [rng.randint(1, 9), rng.choice([v for v in range(-9, 10) if v]), rng.choice([v for v in range(-9, 10) if v])]
    q = [rng.randint(1, 9), rng.choice([v for v in range(-9, 10) if v]), rng.choice([v for v in range(-9, 10) if v])]
    if d == "easy":
        q = [rng.randint(1, 9), rng.randint(1, 9), rng.randint(1, 9)]
        p = [rng.randint(1, 9), rng.randint(1, 9), rng.randint(1, 9)]
        op = "+"
    else:
        op = "−"
        k = rng.randint(2, 4) if d == "hard" else 1      # the second polynomial has a factor in front
    if op == "+":
        res = [a + b for a, b in zip(p, q)]
        wrong_sign = [a - b for a, b in zip(p, q)]
        prompt = f"Which of the following is equivalent to ({_poly_str(p)}) + ({_poly_str(q)})?"
        expl = f"Add like terms: ({p[0]} + {q[0]})x² + ({p[1]} + {q[1]})x + ({p[2]} + {q[2]}) = {_poly_str(res)}."
        ds = [(_poly_str(wrong_sign), "This subtracts instead of adding."),
              (_poly_str([res[0], res[1], p[2] * q[2]]), "Constants add; they aren't multiplied."),
              (_poly_str([p[0] * q[0], res[1], res[2]]), "Like terms add; coefficients aren't multiplied."),
              (_poly_str([res[0], p[1] + q[2], p[2] + q[1]]), "Match like terms: x with x, constants with constants.")]
    else:
        prompt = f"Which of the following is equivalent to ({_poly_str(p)}) − {_t(k, f'({_poly_str(q)})')}?"
        once = [p[0] - k * q[0], p[1] - q[1], p[2] - q[2]]
        q = [k * v for v in q]
        res = [a - b for a, b in zip(p, q)]
        parts = [_t(v, s) if s else _m(v) for a, b, s in zip(p, q, ("x²", "x", "")) for v in (a, -b)]
        expl = (f"Multiply every term of the second polynomial by {_m(-k)}, then combine like terms: "
                f"{_joined(*parts)} = {_poly_str(res)}.") if k > 1 else (
                f"Change the sign of every term of the second polynomial, then combine like terms: "
                f"{_joined(*parts)} = {_poly_str(res)}.")
        ds = [(_poly_str([p[0] - q[0], p[1] + q[1], p[2] + q[2]]), "The minus sign must be distributed to every term, not just the first."),
              (_poly_str([a + b for a, b in zip(p, q)]), "This adds instead of subtracting.") if k == 1 else
              (_poly_str(once), f"The factor {k} multiplies every term in the parentheses, not just the first."),
              (_poly_str([b - a for a, b in zip(p, q)]), "This subtracts in the wrong order.") if k == 1 else
              (_poly_str([a + b for a, b in zip(p, q)]), "This adds instead of subtracting."),
              (_poly_str([p[0] - q[0], p[1] - q[1], p[2] + q[2]]), "The constant term is subtracted too.")]
    if len({t for t, _ in ds} | {_poly_str(res)}) < 4:
        return poly_add_sub(rng, d)
    return _text_mc(rng, prompt, _poly_str(res), ds, subskill="operations", explanation=expl,
                    tags=["polynomials", "add-subtract"], est=80, verify=f"result {res}")


def poly_factor(rng, d):
    """Factoring: GCF (easy), difference of squares (medium), trinomial factor (hard)."""
    if d == "easy":
        g = rng.randint(2, 6)
        a = rng.randint(2, 7)
        b = rng.choice([v for v in range(-9, 10) if v and math.gcd(abs(v), a) == 1])
        expr = _poly_str([g * a, g * b, 0])
        # Several choices (e.g. x(12x + 21)) are *equivalent*; only one is the
        # complete factorization, so that is what the stem asks for.
        prompt = f"Which of the following is the completely factored form of {expr}?"
        correct = f"{g}x({_lin(a, b)})"
        ds = [(f"{g}({_lin(a, b)})", "x is also a common factor of both terms."),
              (f"x({_lin(g * a, g * b)})", "Factor out the common numerical factor {0} as well.".format(g)),
              (f"{g}x({_lin(a, -b)})", f"Multiplying this out gives {_t(-g * b, 'x')}, not {_t(g * b, 'x')}."),
              (f"{g * a}x({_lin(1, b)})", f"Multiplying this out gives {_t(g * a * b, 'x')}, not {_t(g * b, 'x')}.")]
        expl = f"Both terms share the factor {g}x: {expr} = {correct}."
    elif d == "medium":
        k = rng.randint(2, 20)
        a = rng.choice([1, 1, 2, 3, 4, 5, 6, 7])
        expr = _poly_str([a * a, 0, -k * k])
        prompt = f"Which of the following is a factor of {expr}?"
        correct = f"({_lin(a, k)})"
        ds = [(f"({_lin(a, k * k)})", "Take the square root of {0}, which is {1}.".format(k * k, k)),
              (f"({_lin(a * a, k)})", "Take the square root of the leading coefficient as well."),
              (f"({_lin(a, 2 * k)})", "The number in the factors is √{0} = {1}.".format(k * k, k)),
              (f"({_lin(a, k)})²", "A difference of squares has two different factors, not a square."),
              (f"(x² {_pm(k)})", "The factors are linear: (ax + b)(ax − b).")]
        expl = f"{expr} is a difference of squares: ({_lin(a, k)})({_lin(a, -k)})."
    else:
        a = rng.randint(2, 5)
        m = rng.choice([v for v in range(-9, 10) if v and math.gcd(abs(v), a) == 1])
        n = rng.choice([v for v in range(-9, 10) if v])
        tri = _fx(a, a * n + m, m * n)                       # (ax + m)(x + n)
        whole = f"{_binom_str(a, m)}{_binom_str(1, n)}"
        pair = [(a, m), (1, n)]
        rng.shuffle(pair)
        (f1, f0), (g1, g0) = pair
        correct = _binom_str(f1, f0)
        zeros = {Fraction(-m, a), Fraction(-n)}
        ds = []
        for u, w in ((f1, -f0), (g1, -g0), (a, n), (1, m), (a, -n), (1, -m), (1, m * n), (a, m + n)):
            zero = Fraction(-w, u)
            if w and zero not in zeros and _binom_str(u, w) not in {t for t, _ in ds}:
                left = a * zero * zero + (a * n + m) * zero + m * n
                ds.append((_binom_str(u, w), f"A factor is 0 where the trinomial is 0. At x = {_m(zero)} the trinomial is {_m(left)}."))
        if len(ds) < 4:
            return poly_factor(rng, d)
        prompt = f"Which of the following is a factor of {tri}?"
        expl = (f"Two numbers that multiply to {a}·{_br(m * n)} = {_m(a * m * n)} and add to {_m(a * n + m)} are {_m(a * n)} and {_m(m)}. "
                f"Splitting the x-term with them gives {tri} = {whole}, so {correct} is a factor.")
    return _text_mc(rng, prompt, correct, ds, subskill="factoring", explanation=expl,
                    tags=["polynomials", "factoring"], est=85, verify=f"factor {correct}")


def poly_evaluate(rng, d):
    """Evaluate a polynomial (easy) or use the factor/remainder theorem (hard)."""
    if d == "easy":
        a, b, c = rng.randint(1, 5), rng.choice([v for v in range(-9, 10) if v]), rng.randint(-9, 9)
        k = rng.choice([-4, -3, -2, -1, 2, 3, 4, 5])
        val = a * k * k + b * k + c
        p = _poly_str([a, b, c])
        prompt = f"What is the value of {p} when x = {_m(k)}?"
        expl = f"Substitute: {_plugged([a, b, c], k)} = {_joined(_m(a * k * k), _m(b * k), _m(c))} = {_m(val)}."
        ds = [(a * k + b * k + c, f"This uses {_br(k)} where the first term needs {_br(k)}² = {k * k}."),
              (a * k * k - b * k + c, f"The x-term is {_put(b, k)} = {_m(b * k)}, not {_m(-b * k)}."),
              (-a * k * k + b * k + c, f"({_m(k)})² is positive, {k * k}.") if k < 0 else
              ((a * k) ** 2 + b * k + c, f"Only x is squared, not {a}x."),
              (val - c, f"This leaves out the constant, {_m(c)}.")]
    elif d == "medium":
        a, b = rng.randint(1, 4), rng.choice([v for v in range(-9, 10) if v])
        k = rng.randint(1, 6)
        if abs(a * k + b) < 3:
            return poly_evaluate(rng, d)
        val = (a * k + b) ** 2
        prompt = f"If x = {k}, what is the value of ({_lin(a, b)})²?"
        inner = a * k + b
        expl = f"{_t(a, f'({k})')} {_pm(b)} = {_m(inner)}, and ({_m(inner)})² = {val}."
        ds = [(a * a * k * k + b * b, f"Squaring {a * k} and {_m(b)} separately leaves out the middle term, 2·{a * k}·{_br(b)}."),
              (2 * inner, "Square the value; don't double it."),
              (-val, "A square is never negative."),
              (inner, "Don't forget to square.")]
    else:
        r = rng.choice([v for v in range(-5, 6) if v != 0])
        a, b = rng.randint(1, 3), rng.choice([v for v in range(-8, 9) if v])
        c = rng.choice([v for v in range(-9, 10) if v])
        # p(x) = a x^3 + b x^2 + c x + k, with (x - r) a factor -> k = -(a r^3 + b r^2 + c r)
        k = -(a * r ** 3 + b * r * r + c * r)
        prompt = (f"The polynomial p(x) = {_poly_str([a, b, c, 0])} + k, where k "
                  f"is a constant, has (x {_pm(-r)}) as a factor. What is the value of k?")
        val = k
        expl = (f"Since x {_pm(-r)} is a factor, p({_m(r)}) = 0. Substituting x = {_m(r)}: "
                f"{_m(a * r ** 3)} {_pm(b * r * r)} {_pm(c * r)} + k = 0, so k = {_m(val)}.")
        ds = [(-val, "That is the sum of the other terms; k is its opposite, so that the total is 0."),
              (-(a * r ** 3 + b * r * r - c * r), f"The x-term is {_put(c, r)} = {_m(c * r)}, not {_m(-c * r)}."),
              (-(a * (-r) ** 3 + b * r * r + c * (-r)), f"This puts in x = {_m(-r)}. The factor x {_pm(-r)} is 0 at x = {_m(r)}."),
              (-(a * r * r + b * r + c), "x³ means the cube of x, not the square.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="operations", explanation=expl,
                       tags=["polynomials", "evaluate"], est=75 if d != "hard" else 100,
                       verify=f"val={val}")


def poly_product_coeff(rng, d):
    """Coefficient in a product of a trinomial and a binomial, or a squared binomial."""
    if d == "medium":
        a, b = rng.randint(1, 7), rng.choice([v for v in range(-12, 13) if v])
        prompt = f"Which of the following is equivalent to ({_lin(a, b)})²?"
        correct = _poly_str([a * a, 2 * a * b, b * b])
        ds = [(_poly_str([a * a, 0, b * b]), f"The two products of {_t(a, 'x')} and {_m(b)} give a middle term, {_t(2 * a * b, 'x')}."),
              (_poly_str([a * a, a * b, b * b]), f"The product of {_t(a, 'x')} and {_m(b)} occurs twice, so the middle term is {_t(2 * a * b, 'x')}."),
              (_poly_str([a * a, 2 * a * b, -b * b]), f"The last term is ({_m(b)})², which is positive."),
              (_poly_str([a * a, -2 * a * b, b * b]), f"The middle term is 2·{_t(a, 'x')}·{_br(b)} = {_t(2 * a * b, 'x')}.")]
        expl = (f"({_lin(a, b)})² = ({_lin(a, b)})({_lin(a, b)}) = {_joined(_t(a * a, 'x²'), _t(a * b, 'x'), _t(a * b, 'x'), b * b)} "
                f"= {correct}.")
        return _text_mc(rng, prompt, correct, ds, subskill="operations", explanation=expl,
                        tags=["polynomials", "square"], est=80, verify=correct)
    a, b, c = 1, rng.choice([v for v in range(-7, 8) if v]), rng.choice([v for v in range(-9, 10) if v])
    e = rng.choice([v for v in range(-6, 7) if v])
    # (x^2 + b x + c)(x + e) = x^3 + (b + e) x^2 + (c + b e) x + c e
    coeffs = [1, b + e, c + b * e, c * e]
    which = rng.choice(["x²", "x", "constant"])
    idx = {"x²": 1, "x": 2, "constant": 3}[which]
    val = coeffs[idx]
    prompt = (f"When ({_poly_str([a, b, c])})(x {_pm(e)}) is expanded and written in standard form, "
              f"what is the {'coefficient of ' + which if which != 'constant' else 'constant term'}?")
    expl = (f"Multiply each term: x³ + ({_joined(_m(b), _m(e))})x² + ({_m(c)} + ({_m(b)})({_m(e)}))x + "
            f"({_m(c)})({_m(e)}) = {_poly_str(coeffs)}; the requested value is {_m(val)}.")
    named = {1: "the coefficient of x²", 2: "the coefficient of x", 3: "the constant term"}
    ds = [(coeffs[i], f"That is {named[i]}.") for i in (1, 2, 3) if i != idx]
    ds += [{"x": (b * e, f"This leaves out the product of {_m(c)} and x."),
            "x²": (b * e, f"Add {_m(b)} and {_m(e)} here; this multiplies them."),
            "constant": (c + e, f"The constants {_m(c)} and {_m(e)} are multiplied, not added.")}[which],
           (-val, "The size is right, but the sign is wrong.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="operations", explanation=expl,
                       tags=["polynomials", "expand"], est=95, verify=f"{coeffs}")


# --------------------------------------------------------------------------- #
# ratios_percentages_units
# --------------------------------------------------------------------------- #
def rp_percent_of(rng, d):
    """What is P% of N (easy); 'a is what percent of b' (medium); successive % (hard)."""
    easy_fmt = num_str
    if d == "easy":
        whole = rng.randint(20, 90) * 5
        pct = rng.choice([5, 10, 15, 20, 25, 30, 40, 60, 75, 80])
        val = Fraction(whole * pct, 100)
        if val.denominator == 1:
            val = int(val)  # keep ints as ints (distractor padding treats them differently)
        ctx = rng.choice([f"What is {pct}% of {whole}?",
                          f"A store has {whole} items in stock, and {pct}% of them are on sale. How many items are on sale?",
                          f"Of the {whole} students at a school, {pct}% ride the bus. How many students ride the bus?"])
        if isinstance(val, Fraction):
            # 5% of 405 is 20.25: not a count of items/students, so ask it plainly
            # and key the exact value (it used to be truncated to 20).
            ctx = f"What is {pct}% of {whole}?"
            easy_fmt = _dec
        expl = f"{pct}% of {whole} = ({pct}/100)·{whole} = {easy_fmt(val)}."
        ds = [(whole * pct, "You forgot to divide by 100."),
              (whole - val, "This is the remaining part, not the part asked for."),
              (Fraction(whole, pct), "Multiply by the percent over 100; don't divide by the percent."),
              (val * 10, "Divide by 100, not by 10.")]
        if easy_fmt is _dec and Fraction(whole, pct) == val:
            # At 10%, whole ÷ pct IS the answer; offer a different slip instead.
            ds[2] = (val * 10, "Divide by 100, not by 10.")
        prompt = ctx
    elif d == "medium":
        whole = rng.randint(8, 40) * 5
        pct = rng.choice([5, 10, 12, 15, 20, 25, 30, 35, 40, 45, 60, 65, 70, 75, 80, 85, 90])
        part = whole * pct // 100
        while part * 100 != whole * pct:
            whole += 5
            part = whole * pct // 100
        val = pct
        prompt = rng.choice([f"{part} is what percent of {whole}?",
                             f"A team won {part} of its {whole} games. What percent of its games did the team win?",
                             f"On a quiz, {rng.choice(NAMES)} answered {part} of {whole} questions correctly. What percent of the questions were answered correctly?"])
        expl = f"{part}/{whole} = {pct / 100}, which is {pct}%."
        ds = [(round(100 * whole / part), "Divide the part by the whole, not the whole by the part."),
              (whole - part, "That is the number left over, not a percent."),
              (100 - pct, "That is the percent of the remaining part."),
              (part, "A percent compares the part to the whole, times 100.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="percent_change", explanation=expl,
                           tags=["percent"], fmt=lambda v: f"{num_str(v)}%", est=75, verify=f"{part}/{whole}={pct}%")
    else:
        P = rng.randint(4, 40) * 10
        d1 = rng.choice([10, 20, 25, 30, 40, 50])
        d2 = rng.choice([10, 20, 25, 50])
        after1 = Fraction(P * (100 - d1), 100)  # 370 at 25% off is 277.5, not 277
        if after1.denominator == 1:
            after1 = int(after1)
        val = Fraction(after1 * (100 - d2), 100)
        if any((Fraction(v) * 100).denominator != 1 for v in (after1, val)):      # a price ends in whole cents
            return rp_percent_of(rng, d)
        prompt = (f"A jacket priced at ${P} is marked down {d1}%, and a week later the sale "
                  f"price is reduced by an additional {d2}%. What is the final price, in dollars?")
        expl = (f"First markdown: ${P}·(1 − {d1}/100) = {_money(after1)}. Second: {_money(after1)}·(1 − {d2}/100) = "
                f"{_money(val)}.")
        ds = [(Fraction(P * (100 - d1 - d2), 100), f"This takes {d1 + d2}% off the first price. The second discount is taken from the reduced price."),
              (after1, "That is the price after only the first markdown."),
              (Fraction(P * (100 - d2), 100), "This leaves out the first markdown."),
              (Fraction(P * (d1 + d2), 100), "That is the total of the two percents applied to the original, not a price.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="percent_change", explanation=expl,
                           tags=["percent", "successive"], fmt=lambda v: _money(v), est=95,
                           qtype="multi_step_math", verify=f"final={num_str(val)}")
    return _numeric_mc(rng, prompt, val, ds, subskill="percent_change", explanation=expl,
                       tags=["percent"], est=65, fmt=easy_fmt, verify=f"{pct}% of {whole}={easy_fmt(val)}")


def rp_percent_change(rng, d):
    """Compute a percent change (medium) or reverse one (hard); easy: apply a change."""
    pct = rng.choice([5, 10, 15, 20, 25, 30, 40, 50, 60, 75])
    up = rng.random() < 0.5
    word = "increase" if up else "decrease"
    if d == "easy":
        thing, least = rng.choice([("The price of a bike, in dollars,", 6), ("A town's population", 30), ("A monthly rent, in dollars,", 30), ("The number of club members", 4)])
        old = rng.randint(least, 60) * 20
        new = old + old * pct // 100 if up else old - old * pct // 100
        prompt = f"{thing} was {old} and then {word}d by {pct}%. What is the new value?"
        val = new
        expl = f"{pct}% of {old} is {old * pct // 100}; {old} {'+' if up else '−'} {old * pct // 100} = {new}."
        ds = [(old * pct // 100, "That is the amount of change, not the new value."),
              (old - old * pct // 100 if up else old + old * pct // 100, f"The value {word}s; apply the change in the right direction."),
              (old + pct if up else old - pct, "Percent means per hundred of the original, not a raw amount."),
              (old * pct // 10, "That is the value before the change." if pct == 10 else
               f"This divides by 10 where a percent needs 100, and it leaves out the {old} at the start.")]
    elif d == "medium":
        kind = rng.randrange(3)
        old = rng.randint(20 if kind == 2 else 2, 60) * 20       # a laptop costs a few hundred dollars at least
        new = old + old * pct // 100 if up else old - old * pct // 100
        prompt = ([f"A quantity changes from {old} to {new}. What is the percent {word}?",
                             f"Last year a shop sold {old} units; this year it sold {new}. By what percent did sales {word}?",
                             f"A laptop's price dropped from ${old} to ${new}." if not up else f"A laptop's price rose from ${old} to ${new}."])[kind]
        if prompt.startswith("A laptop"):
            prompt += f" What was the percent {word} in price?"
        val = pct
        expl = f"Percent {word} = |new − old|/old × 100 = {abs(new - old)}/{old} × 100 = {pct}%."
        ds = [(abs(new - old), "This is the raw change, not the percent change."),
              (round(abs(new - old) * 100 / new, 1), "Divide by the original value, not the new value."),
              (Fraction(new * 100, old), "That compares the new value with the old one. The question asks only for the change."),
              (100 - pct, "That is what is left of 100% after the change is taken away.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="percent_change", explanation=expl,
                           tags=["percent", "change"], fmt=lambda v: f"{num_str(v)}%", est=80,
                           verify=f"{word}={pct}%")
    else:
        original = rng.randint(4, 30) * 20
        new = original + original * pct // 100 if up else original - original * pct // 100
        prompt = rng.choice([f"After a {pct}% {word}, a quantity is {new}. What was the original value?",
                             f"A coat is on sale for ${new}, which is {pct}% {'more' if up else 'less'} than its original price. What was the original price, in dollars?" if not up else
                             f"After a {pct}% increase, a farm stand's weekly sales are ${new}. What were the weekly sales before the increase, in dollars?"])
        val = original
        factor = f"(1 {'+' if up else '−'} {pct}/100)"
        expl = f"{new} = original × {factor}, so the original is {new} ÷ {num_str((100 + pct if up else 100 - pct) / 100)} = {original}."
        ds = [(new + new * pct // 100 if up else new - new * pct // 100, f"This applies the {word} to the new value instead of reversing it."),
              (new - new * pct // 100 if up else new + new * pct // 100, "Divide by the factor; don't apply the opposite percent to the new value."),
              (new, "This is the value after the change, not the original."),
              (new + pct if not up else new - pct, f"This {'adds' if not up else 'subtracts'} the number {pct}, not {pct} percent of the original.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="percent_change", explanation=expl,
                       tags=["percent", "reverse" if d == "hard" else "apply"], est=90 if d == "hard" else 70,
                       verify=f"val={val}")


def rp_ratio(rng, d):
    """Part-to-part ratios with a total; hard: ratio change."""
    p, q = rng.choice([(1, 2), (2, 3), (3, 4), (2, 5), (3, 5), (1, 3), (1, 4), (3, 7), (4, 5), (5, 7), (2, 7), (5, 8)])
    if rng.random() < 0.5:
        p, q = q, p
    ctx = rng.choice([("red marbles", "blue marbles", "marbles in a jar"), ("boys", "girls", "campers at a summer camp"),
                      ("cats", "dogs", "animals at a shelter"),
                      ("fiction books", "nonfiction books", "books in a library room"),
                      ("apples", "pears", "pieces of fruit at a market stand")])
    k = rng.randint(3, 30)
    a, b = p * k, q * k
    if d == "easy":
        prompt = (f"Among the {ctx[2]}, the ratio of {ctx[0]} to {ctx[1]} is {p}:{q}. If there are {b} "
                  f"{ctx[1]}, how many {ctx[0]} are there?")
        val = a
        expl = f"{p}/{q} = x/{b}, so x = {p}·{b}/{q} = {a}."
        flipped = Fraction(q * b, p)       # a count: offer it only when it comes out whole
        ds = [(flipped if flipped.denominator == 1 else a + q,
               "Set up the proportion with {0} matched to {1}.".format(ctx[0], p)),
              (b - (q - p) if q > p else b + (p - q), "Ratios scale multiplicatively, not by adding a difference."),
              (a + b, "That is the total, not the number of {0}.".format(ctx[0])),
              (k, "That is the scale factor; multiply it by {0}.".format(p))]
    elif d == "medium":
        total = a + b
        prompt = (f"Among the {ctx[2]}, the ratio of {ctx[0]} to {ctx[1]} is {p}:{q}, and there are "
                  f"{total} in all. How many {ctx[0]} are there?")
        val = a
        expl = f"The ratio has {p} + {q} = {p + q} parts; each part is {total}/{p + q} = {k}, so {ctx[0]} = {p}·{k} = {a}."
        ds = [(b, "That is the number of {0}.".format(ctx[1])),
              (Fraction(total * p, q) if (total * p) % q == 0 else total // q * p,
               "Divide the total by the sum of the ratio parts, not by {0}.".format(q)),
              (k, "That is one part; multiply by {0}.".format(p)),
              (total // 2 if total % 2 == 0 else a + k, "This splits the total into two equal groups." if total % 2 == 0 else f"This is one part too many; each part is {k}.")]
    else:
        total = a + b
        add = rng.randint(1, 4) * (p + q)
        # add 'add' to the first group: new ratio?
        new_a = a + add
        g = math.gcd(new_a, b)
        if g < 2:                                      # the new ratio must have to be scaled up
            return rp_ratio(rng, d)
        prompt = (f"There are {a} {ctx[0]} and {b} {ctx[1]} among the {ctx[2]}. How many "
                  f"{ctx[0]} must be added so that the ratio of {ctx[0]} to {ctx[1]} becomes "
                  f"{new_a // g}:{b // g}?")
        val = add
        expl = (f"The {ctx[1]} stay at {b}, so {ctx[0]} must become {new_a // g}·({b}/{b // g}) = "
                f"{new_a}; that is {new_a} − {a} = {add} more.")
        ds = [(new_a, "That is the new total of {0}, not the number added.".format(ctx[0])),
              (abs(new_a - b) or add + q, f"That is the difference between the two groups afterward." if new_a != b else
               f"This adds {q} too many."),
              (new_a // g, f"That is a part of the ratio. There are {b} {ctx[1]}, not {b // g}, so scale it by {g}."),
              (b, f"That is the number of {ctx[1]}, which does not change.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="unit_rate", explanation=expl,
                           tags=["ratio"], est=100, qtype="multi_step_math", verify=f"add={add}")
    return _numeric_mc(rng, prompt, val, ds, subskill="unit_rate", explanation=expl,
                       tags=["ratio"], est=75, verify=f"{a}:{b}")


_UNITS = [("feet", "inches", 12), ("yards", "feet", 3), ("hours", "minutes", 60),
          ("minutes", "seconds", 60), ("meters", "centimeters", 100), ("kilometers", "meters", 1000),
          ("pounds", "ounces", 16), ("gallons", "quarts", 4), ("days", "hours", 24), ("weeks", "days", 7),
          ("liters", "milliliters", 1000), ("kilograms", "grams", 1000)]


def rp_units(rng, d):
    """Unit conversions (one step -> two steps -> rates)."""
    big, small, f = rng.choice(_UNITS)
    if d == "easy":
        n = rng.randint(2, 40)
        given = "" if small in ("seconds", "minutes", "hours", "days") else f" ({_count(1, big)} = {f:,} {small}.)"      # the tests state every conversion but those of time
        if rng.random() < 0.5:
            val = n * f
            prompt = f"How many {small} are in {n} {big}?{given}"
            expl = f"{_count(1, big)} = {f} {small}, so {n} × {f} = {val} {small}."
            ds = [(Fraction(n, f), f"This divides by {f}. There are more {small} than {big}, so multiply."),
                  (n + f, "Convert by multiplying, not adding."),
                  (val + f, f"This is the number of {small} in {n + 1} {big}."),
                  (n * f * 2, f"This is twice as many; 1 {_one(big)} is {f} {small}.")]
        else:
            val = n
            prompt = f"How many {big} are equal to {n * f} {small}?{given}"
            expl = f"Divide by {f}: {n * f} ÷ {f} = {n} {big}."
            ds = [(n * f * f, f"This multiplies by {f}. There are fewer {big} than {small}, so divide."),
                  (n * f - f, "Convert by dividing, not subtracting."),
                  (n + 1, f"{n + 1} {big} are {(n + 1) * f} {small}."),
                  (n * 2, f"This is twice as many; {f} {small} make 1 {_one(big)}.")]
    elif d == "medium":
        chain = rng.choice([("yards", "inches", 3, 12, "1 yard = 3 feet and 1 foot = 12 inches"),
                            ("hours", "seconds", 60, 60, "1 hour = 60 minutes and 1 minute = 60 seconds"),
                            ("days", "minutes", 24, 60, "1 day = 24 hours and 1 hour = 60 minutes"),
                            ("kilometers", "centimeters", 1000, 100, "1 kilometer = 1,000 meters and 1 meter = 100 centimeters"),
                            ("gallons", "cups", 4, 4, "1 gallon = 4 quarts and 1 quart = 4 cups"),
                            ("quarts", "fluid ounces", 4, 8, "1 quart = 4 cups and 1 cup = 8 fluid ounces")])
        big, small, f1, f2, hint = chain
        f = f1 * f2
        n = rng.choice([Fraction(1, 2), Fraction(1, 4), Fraction(3, 4), 2, 3, 5, Fraction(3, 2), Fraction(5, 2), 1, 4, 6,
                        7, 8, 9, 10, 12, Fraction(7, 2), Fraction(9, 2), Fraction(5, 4), Fraction(7, 4), Fraction(11, 4), 15, 20])
        val = n * f
        prompt = f"How many {small} are in {_count(n, big)}? ({hint}.)"
        expl = f"Multiply by both conversion factors: {num_str(n)} × {f1} × {f2} = {num_str(val)} {small}."
        ds = [(n * f1, "Only the first of the two conversion steps was applied."),
              (n * (f1 + f2), f"Multiply by {f1} and then by {f2}; this multiplies by their sum."),
              (n * f2, "Only the second of the two conversion steps was applied."),
              (val + f, f"This is the number of {small} in one more {_one(big)}.")]
    else:
        v = rng.randint(20, 90)
        prompt = rng.choice([f"A car travels at {v} miles per hour. How many feet does it travel in one second? (1 mile = 5,280 feet.) Round to the nearest tenth.",
                             f"A machine fills {v} bottles per minute. At this rate, how many bottles does it fill in {rng.randint(2, 9)} hours and 30 minutes?"])
        if prompt.startswith("A car"):
            val = round(v * 5280 / 3600, 1)
            expl = (f"In one hour the car travels {v} × 5,280 = {v * 5280:,} feet. An hour has 3,600 seconds, and "
                    f"{v * 5280:,} ÷ 3,600 {'=' if v * 5280 % 360 == 0 else '≈'} {val}.")
            ds = [(round(v * 5280 / 60, 1), "Divide by 3600 seconds per hour, not 60."),
                  (round(v * 3600 / 5280, 1), "Multiply by feet per mile and divide by seconds per hour."),
                  (round(v / 3600, 2), "Convert miles to feet as well."),
                  (float(v), "That is the speed in miles per hour.")]
        else:
            h = int(prompt.split("in ")[1].split(" hours")[0])
            mins = h * 60 + 30
            val = v * mins
            expl = f"{h} h 30 min = {mins} minutes; {v} × {mins} = {val} bottles."
            ds = [(v * h * 60, "Include the extra 30 minutes."),
                  (v * (h + 30), "Convert the time entirely to minutes before multiplying."),
                  (v * mins + 30, "Multiply the rate by the whole number of minutes."),
                  (v * (h * 60 + 5), "30 minutes is 0.5 hour, not 5 minutes.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="unit_rate", explanation=expl,
                       tags=["units"], est=70 if d == "easy" else 90, verify=f"val={num_str(val)}")


def rp_gridin(rng, d):
    """Grid-in: percent and ratio computations."""
    if d == "easy":
        whole = rng.randint(20, 90) * 5
        pct = rng.choice([5, 10, 15, 20, 25, 30, 40, 60, 75, 80])
        val = Fraction(whole * pct, 100)  # exact: 25% of 275 is 68.75, not 68
        prompt = f"What is {pct}% of {whole}?"
        expl = f"{pct}% of {whole} is ({pct}/100)·{whole} = {_dec(val)}."
    elif d == "medium":
        old = rng.randint(2, 50) * 20
        pct = rng.choice([5, 10, 15, 20, 25, 30, 40, 50])
        new = old + old * pct // 100
        prompt = f"A value increases from {old} to {new}. By what percent did it increase?"
        val = pct
        expl = f"The increase is {new} − {old} = {new - old}, and {new - old}/{old} × 100 = {pct}."
    else:
        pct = rng.choice([10, 20, 25, 40, 50, 60, 75])
        original = rng.randint(4, 40) * 20
        new = original - original * pct // 100
        prompt = f"After a {pct}% discount, an item costs ${new}. What was the original price, in dollars?"
        val = original
        expl = f"{new} = original × (1 − {pct}/100), so original = {new}/{(100 - pct) / 100} = {original}."
    return _spr_num(prompt, val, subskill="percent_change", explanation=expl,
                    tags=["percent", "grid-in"], est=75, verify=f"val={num_str(val)}")


rp_gridin.sat_only = True


# --------------------------------------------------------------------------- #
# proportions
# --------------------------------------------------------------------------- #
def pr_direct(rng, d):
    """Direct proportion: scale a rate."""
    if d == "easy":
        # what is counted, the unit of time, the amounts, the times, the most repeats
        unit = rng.choice([("miles", "minutes", "A cyclist rides", range(2, 7), (10, 12, 15, 20, 24, 30), 8), ("pages", "minutes", "A printer prints", range(8, 41), range(2, 6), 12),
                           ("liters", "minutes", "A pump moves", range(10, 61), range(2, 10), 12), ("loaves", "hours", "A bakery makes", range(12, 61), range(2, 6), 4),
                           ("parts", "minutes", "A machine produces", range(5, 41), range(2, 10), 12)])
        rate_n, rate_d = rng.choice([(n, t) for n in unit[3] for t in unit[4] if unit[0] != "miles" or 9 <= Fraction(60 * n, t) <= 18])
        mult = rng.randint(3, unit[5])
        given = rate_d * mult
        val = rate_n * mult
        prompt = (f"{unit[2]} {rate_n} {unit[0]} every {rate_d} {unit[1]}. At this rate, how "
                  f"many {unit[0]} in {given} {unit[1]}?")
        expl = f"Set up {rate_n}/{rate_d} = x/{given}; x = {rate_n}·{given}/{rate_d} = {val}."
        ds = [(rate_n * given, "You forgot to divide by {0}.".format(rate_d)),
              (given - rate_d + rate_n, f"This adds {given - rate_d} to {rate_n}. The rate multiplies both numbers by {mult}."),
              (val + rate_n, f"This multiplies by {mult + 1}, but {given} is {mult} times {rate_d}."),
              (Fraction(rate_d * given, rate_n), "The proportion is set up upside down.")]
    elif d == "medium":
        thing, low, high = rng.choice([("notebooks", 2, 8), ("tickets", 5, 12), ("bags of rice", 3, 12), ("movie passes", 7, 14), ("plants", 3, 12)])
        per = rng.randint(low, high)
        n1 = rng.randint(2, 6)
        n2 = rng.choice([k for k in range(7, 25) if k != n1])
        c1, val = per * n1, per * n2
        prompt = rng.choice([f"{n1} {thing} cost ${c1}. At the same rate, how much do {n2} {thing} cost, in dollars?",
                             f"If {n1} {thing} cost ${c1}, what is the cost, in dollars, of {n2} {thing} at the same price each?"])
        expl = f"Unit price = {c1} ÷ {n1} = ${per}; {n2} × {per} = ${val}."
        ds = [(c1 * n2, "Divide by {0} to get the unit price first.".format(n1)),
              (c1 + (n2 - n1), "Each extra item costs the unit price, not $1."),
              (per * (n2 - n1), "This prices only the extra items."),
              (val + per, f"This is the cost of {n2 + 1} {thing}.")]
    else:
        a, b = rng.randint(2, 9), rng.randint(2, 9)
        x_given = rng.randint(2, 12) * b
        if a == b:
            return pr_direct(rng, d)
        k = Fraction(a, b)
        y_given = k * x_given
        x_new = rng.choice([v * b for v in range(1, 15) if v * b != x_given])
        val = k * x_new
        prompt = (f"The quantity y is directly proportional to x. When x = {x_given}, "
                  f"y = {num_str(y_given)}. What is the value of y when x = {x_new}?")
        expl = (f"y = kx with k = {num_str(y_given)}/{x_given} = {num_str(k)}; "
                f"y = {num_str(k)}·{x_new} = {num_str(val)}.")
        ds = [(Fraction(x_new * b, a), f"This turns the constant upside down: y/x is always {num_str(k)}."),
              (y_given + (x_new - x_given), f"This adds the change in x to y. The ratio y/x must stay {num_str(k)}."),
              (k, f"That is y for each 1 in x; multiply it by {x_new}."),
              (Fraction(y_given * x_given, x_new), "This keeps the product xy constant, which is inverse proportion.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="direct_proportion", explanation=expl,
                       tags=["proportion", "rate"], est=75 if d == "easy" else 90,
                       verify=f"val={num_str(val)}")


def pr_solve(rng, d):
    """Solve a bare proportion a/b = x/c (or with an expression)."""
    a, b = rng.randint(1, 12), rng.randint(2, 12)
    if a == b:
        a += 1
    if d == "easy":
        k = rng.randint(2, 9)
        c = b * k
        val = a * k
        prompt = f"If {a}/{b} = x/{c}, what is the value of x?"
        expl = f"Cross-multiply: {_t(b, 'x')} = {a}·{c} = {a * c}, so x = {val}."
        ds = [(Fraction(b * c, a), "The proportion is inverted."),
              (a * c, "That is {0}x; divide by {0}.".format(b) if b != 1 else "Multiply the 1 by the other numerator, not by both."),
              (a + (c - b), f"This adds {c - b} to both numbers. The denominator was multiplied by {k}."),
              (k, f"That is how many times {b} goes into {c}; multiply {a} by it.")]
    elif d == "medium":
        k = rng.randint(2, 9)
        c = a * k
        val = b * k
        prompt = rng.choice([f"If {a}/{b} = {c}/x, what is the value of x?",
                             f"What value of x makes {a}/{b} and {c}/x equal?"])
        expl = f"Cross-multiply: {_t(a, 'x')} = {b}·{c} = {b * c}, so x = {val}."
        ds = [(Fraction(a * c, b), "x is in the denominator here; cross-multiply carefully."),
              (b * c, "That is {0}x; divide by {0}.".format(a)),
              (c - a + b, f"This adds {c - a} to both numbers. The numerator was multiplied by {k}."),
              (k, f"That is how many times {a} goes into {c}; multiply {b} by it.")]
    else:
        # (x + p)/q = r/s with integer solution
        q, s = rng.randint(2, 9), rng.randint(2, 9)
        x = rng.randint(1, 20)
        p = rng.choice([v for v in range(-9, 10) if v != 0])
        # (x + p)/q = r/s -> r = s (x + p)/q ; choose q dividing s(x+p): simplest set r = s*(x+p) and denominator q*s... keep ints: let q = 1? no. Use r = (x+p)*s/q with x+p multiple of q
        x = q * rng.randint(2, 6) - p                       # never 5/5 on the right
        if x <= 0:
            x += q * 3
        r = s * (x + p) // q
        prompt = f"If (x {_pm(p)})/{q} = {r}/{s}, what is the value of x?"
        val = x
        expl = f"Cross-multiply: {s}(x {_pm(p)}) = {q}·{r} = {q * r}, so x {_pm(p)} = {q * r // s} and x = {x}."
        ds = [(x + p, f"That is x {_pm(p)}; {'subtract' if p > 0 else 'add'} {abs(p)}."),
              (x + 2 * p, "Move {0} to the other side with the opposite sign.".format(_m(p))),
              (q * r - p, f"Divide {q * r} by {s} before moving the {abs(p)}."),
              (Fraction(r, s), f"This drops the {q} and the {_m(p)}.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="direct_proportion", explanation=expl,
                       tags=["proportion", "solve"], est=70 if d != "hard" else 85, verify=f"x={val}")


def pr_inverse(rng, d):
    """Inverse proportion: workers/time, speed/time."""
    if d == "medium":
        w1 = rng.randint(2, 6)
        w2 = rng.choice([w for w in range(2, 13) if w != w1])
        per = rng.randint(2, 8)
        h1 = per * w2
        val = per * w1
        prompt = (f"It takes {w1} painters {h1} hours to paint a house. Working at the same "
                  f"rate, how many hours would it take {w2} painters?")
        expl = f"Total work = {w1}×{h1} = {w1 * h1} painter-hours; ÷ {w2} painters = {val} hours."
        ds = [(Fraction(h1 * w2, w1), f"{'More' if w2 > w1 else 'Fewer'} painters need {'less' if w2 > w1 else 'more'} time; this scales the wrong way."),
              (h1, "This ignores the change in the number of painters."),
              (w1 * h1, "That is total painter-hours, not the time for {0} painters.".format(w2)),
              (h1 - (w2 - w1), "One painter more does not mean one hour less; the painters share the total work.")]
    else:
        s1 = rng.randint(30, 75)
        t1 = rng.randint(2, 9)
        D = s1 * t1
        cands = [v for v in range(25, 76) if D % v == 0 and v != s1]
        if not cands:
            return pr_inverse(rng, d)
        s2 = rng.choice(cands)
        val = D // s2
        prompt = (f"A trip takes {t1} hours at an average speed of {s1} miles per hour. "
                  f"How many hours would the same trip take at an average speed of {s2} "
                  f"miles per hour?")
        expl = f"Distance = {s1}×{t1} = {D} miles; at {s2} mph the time is {D}/{s2} = {_count(val, 'hours')}."
        ds = [(Fraction(s2 * t1, s1), f"A {'faster' if s2 > s1 else 'slower'} trip takes {'less' if s2 > s1 else 'more'} time; the proportion is upside down."),
              (D, "That is the distance in miles, not the time."),
              (val + 1, f"In {_count(val + 1, 'hours')} at {s2} miles per hour the car goes {s2 * (val + 1)} miles, not {D}."),
              (t1, "The time changes when the speed changes.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="scaling", explanation=expl,
                       tags=["proportion", "inverse"], est=95, verify=f"val={val}")


def pr_similar(rng, d):
    """Similar figures / scale drawings."""
    if d == "easy":
        scale = rng.randint(2, 12)
        cm = rng.randint(2, 15)
        prompt = (f"On a map, 1 centimeter represents {scale} kilometers. Two towns are "
                  f"{cm} centimeters apart on the map. How many kilometers apart are they?")
        val = cm * scale
        expl = f"{cm} cm × {scale} km/cm = {val} km."
        ds = [(Fraction(cm, scale), "Multiply by the scale to go from map to real distance."),
              (cm + scale, "Scale by multiplying, not adding."),
              (val + scale, f"That is the distance for {cm + 1} centimeters."),
              (scale, "That is the scale, not the distance.")]
    elif d == "medium":
        a, b, c = _pyth_triple(rng, 26)
        k = rng.randint(2, 5)
        # Never ask for the shortest side: the prompt already gives it.
        which = rng.choice([1, 2])
        sides = (a, b, c)
        names = ("the shortest side", f"the side that corresponds to the side of length {b}", "the longest side")
        prompt = (f"Two triangles are similar. The sides of the smaller triangle are {a}, "
                  f"{b}, and {c}. If the shortest side of the larger triangle is {a * k}, "
                  f"what is the length of {names[which]} of the larger triangle?")
        val = sides[which] * k
        expl = f"The scale factor is {a * k}/{a} = {k}; {sides[which]} × {k} = {val}."
        ds = [(sides[which] + a * k - a, "Similar triangles scale by multiplying, not adding."),
              (sides[(which + 1) % 3] * k, "That is a different side of the larger triangle."),
              (Fraction(sides[which], k), "Multiply by the scale factor; the larger triangle is bigger."),
              (sides[which] * (k + 1), "Recheck the scale factor: {0}/{1} = {2}.".format(a * k, a, k))]
    else:
        w, h = rng.randint(3, 12), rng.randint(3, 12)
        if w == h:
            h += 1
        k = rng.randint(2, 4)
        prompt = (f"A rectangular photo {w} inches wide and {h} inches tall is enlarged so "
                  f"that its width becomes {w * k} inches. What is the area, in square inches, "
                  f"of the enlarged photo?")
        val = w * h * k * k
        expl = f"Scale factor {k}: new dimensions {w * k} by {h * k}, area {w * k}×{h * k} = {val}."
        ds = [(w * h * k, f"Width and height both grow {k} times, so the area grows {k}·{k} = {k * k} times."),
              (w * h * k ** 3, f"This multiplies by {k} three times, as for a volume. An area takes it twice."),
              (w * h, "That is the original area."),
              (2 * (w * k + h * k), "That is the new perimeter, not the area.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="scaling", explanation=expl,
                       tags=["proportion", "similar"], est=80 if d != "hard" else 95,
                       verify=f"val={val}")


def pr_recipe(rng, d):
    """Scaling a recipe/mixture (easy/medium); mixture concentration (hard)."""
    if d != "hard":
        base_servings = rng.choice([2, 4, 6, 8])
        cups = rng.choice([Fraction(1, 2), Fraction(3, 4), 1, Fraction(3, 2), 2, Fraction(5, 2), 3])
        mult = rng.randint(2, 6) if d == "easy" else rng.choice([Fraction(1, 2), Fraction(3, 2), Fraction(5, 2), 3, Fraction(7, 2)])
        new_servings = base_servings * mult
        val = cups * mult
        ingredient = rng.choice(["flour", "sugar", "rice", "oats", "milk"])
        prompt = (f"A recipe that serves {base_servings} people calls for {_count(cups, 'cups')} of "
                  f"{ingredient}. How many cups of {ingredient} are needed to serve "
                  f"{_count(new_servings, 'people')}?")
        expl = f"The recipe is scaled by {num_str(new_servings)}/{base_servings} = {num_str(mult)}; {num_str(cups)} × {num_str(mult)} = {_count(val, 'cups')}."
        ds = [(cups + (new_servings - base_servings), "Each extra person does not need a whole extra cup; multiply instead of adding.") if mult > 1 else
              (cups * Fraction(3, 4), f"This makes 3/4 of the recipe, but {_count(new_servings, 'people')} are half of {base_servings}."),
              (cups * new_servings, "Divide by the original number of servings first."),
              (Fraction(cups, mult), "The recipe is scaled up, not down.") if mult > 1 else (cups * 2, "Scale down when serving fewer people."),
              (cups * (mult + 1), f"This makes {num_str(mult + 1)} times the recipe instead of {num_str(mult)} times.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="scaling", explanation=expl,
                           tags=["proportion", "recipe"], est=75, verify=f"val={num_str(val)}")
    # hard: mixture — liters of pure solution to add to reach a concentration
    v0 = rng.randint(2, 10) * 10
    c0 = rng.choice([10, 20, 25, 30, 40])
    c1 = rng.choice([c for c in (20, 25, 40, 50, 60) if c > c0])
    # (c0 v0 + 100 x) / (v0 + x) = c1 -> x = v0 (c1 - c0)/(100 - c1)
    x = Fraction(v0 * (c1 - c0), 100 - c1)
    prompt = (f"A {v0}-liter solution is {c0}% acid. How many liters of pure acid must be "
              f"added to make the solution {c1}% acid?")
    acid = f"{c0 * v0 / 100:g}"
    expl = (f"The solution holds {c0}% of {v0} = {acid} liters of acid. With x liters added, ({acid} + x)/({v0} + x) = {c1}/100. "
            f"So 100({acid} + x) = {c1}({v0} + x), which gives {100 - c1}x = {v0 * (c1 - c0)} and x = {num_str(x)}.")
    ds = [(Fraction(v0 * (c1 - c0), 100), f"This keeps the volume at {v0} liters, but the added acid increases it."),
          (x + v0, "That is the new total volume, not the amount added."),
          (Fraction(v0 * (c1 - c0), c1), f"In the last step, divide by 100 − {c1} = {100 - c1}, not by {c1}."),
          (Fraction(v0 * c1, 100), f"That is {c1}% of the {v0} liters at the start, with the acid already in it left out of account.")]
    return _numeric_mc(rng, prompt, x, ds, subskill="scaling", explanation=expl,
                       qtype="multi_step_math", tags=["proportion", "mixture"], est=110,
                       verify=f"x={num_str(x)}")


def pr_gridin(rng, d):
    """Grid-in proportion."""
    if d == "easy":
        a, b, k = rng.randint(1, 12), rng.randint(2, 12), rng.randint(2, 9)
        prompt = f"If {a}/{b} = x/{b * k}, what is the value of x?"
        val = a * k
        expl = f"Cross-multiply: {b}x = {a * b * k}, so x = {val}."
    elif d == "medium":
        per, n1, n2 = rng.randint(2, 12), rng.randint(2, 6), rng.randint(7, 25)
        prompt = f"If {n1} identical tickets cost ${per * n1}, how much, in dollars, do {n2} of them cost?"
        val = per * n2
        expl = f"Each ticket is ${per}; {n2} × {per} = {val}."
    else:
        w1, w2, per = rng.randint(2, 6), rng.randint(2, 12), rng.randint(2, 8)
        if w1 == w2:
            w2 += 1
        prompt = f"It takes {w1} workers {per * w2} hours to complete a job. At the same rate, how many hours would {w2} workers take?"
        val = per * w1
        expl = f"{w1} × {per * w2} = {w1 * per * w2} worker-hours; ÷ {w2} = {val}."
    return _spr_num(prompt, val, subskill="direct_proportion", explanation=expl,
                    tags=["proportion", "grid-in"], est=75, verify=f"val={val}")


pr_gridin.sat_only = True


# --------------------------------------------------------------------------- #
# data_analysis (table stimuli)
# --------------------------------------------------------------------------- #
_DA_CTX = [("Day", "Tickets sold", ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"], "Daily ticket sales", "tickets"),
           ("Month", "Books borrowed", ["Jan", "Feb", "Mar", "Apr", "May", "Jun"], "Books borrowed by month", "borrowed books"),
           ("Store", "Bikes sold", ["North", "South", "East", "West", "Central", "Harbor"], "Bike sales by store", "bikes"),
           ("Team", "Points scored", ["Hawks", "Bears", "Otters", "Lynx", "Wolves", "Rams"], "Points scored", "points"),
           ("Club", "Cans collected", ["Chess", "Drama", "Robotics", "Choir", "Debate", "Band"], "Cans collected by club", "cans")]


def _da_table(rng, n, lo=10, hi=60):
    cat, qty, labels, cap, unit = rng.choice(_DA_CTX)
    labs = labels[:n]
    vals = [rng.randint(lo, hi) for _ in labs]
    return cat, qty, labs, vals, cap, unit


def da_read(rng, d):
    """Read values: total/max/difference (easy); percent of total or ratio (medium/hard)."""
    n = 4 if d == "easy" else 5
    cat, qty, labs, vals, cap, unit = _da_table(rng, n)
    total = sum(vals)
    stim = _table(cap, [cat, qty], [[l, v] for l, v in zip(labs, vals)])
    if d == "easy":
        mode = rng.choice(["total", "max", "diff", "sum2"])
        if mode == "total":
            val = total
            prompt = f"Based on the table, what is the total number of {unit} for all {n} {cat.lower()}s combined?"
            expl = f"Add the values: {' + '.join(map(str, vals))} = {total}."
            ds = [(max(vals), "This is only the largest single value."),
                  (total - min(vals), "This omits the smallest value."),
                  (total + min(vals), "This double-counts the smallest value."),
                  (total // n, "That is the mean, not the total.")]
        elif mode == "max":
            val = max(vals)
            prompt = f"According to the table, which is the greatest number of {unit} recorded for a single {cat.lower()}?"
            expl = f"The largest value in the table is {val} ({labs[vals.index(val)]})."
            ds = [(min(vals), "This is the least value."),
                  (total // n, "This is the average, not the maximum."),
                  (sorted(vals)[-2], "This is the second-largest value."),
                  (total, "That is the total of all values.")]
        elif mode == "diff":
            val = max(vals) - min(vals)
            prompt = f"Based on the table, how many more {unit} are recorded for the {cat.lower()} with the most than for the {cat.lower()} with the fewest?"
            expl = f"Greatest {max(vals)} − least {min(vals)} = {val}."
            ds = [(max(vals), "This is only the greatest value."),
                  (max(vals) + min(vals), "Subtract; don't add."),
                  (total, "This is the total, not the difference."),
                  (min(vals), "This is only the least value.")]
        else:
            i, j = sorted(rng.sample(range(n), 2))
            val = vals[i] + vals[j]
            prompt = f"Based on the table, what is the combined number of {unit} for {labs[i]} and {labs[j]}?"
            expl = f"{vals[i]} + {vals[j]} = {val}."
            ds = [(abs(vals[i] - vals[j]), "Add the two values; don't subtract."),
                  (total, "Only two of the {0}s are asked about.".format(cat.lower())),
                  (val + max(v for k, v in enumerate(vals) if k not in (i, j)), "This adds a third row that is not asked about."),
                  (vals[i], "That is one row only.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="tables", explanation=expl,
                           qtype="data_interpretation", tags=["data", "table"], est=70,
                           stimulus=stim, verify=f"val={val}")
    if d == "medium":
        i = rng.randrange(n)
        pct = _rounded(Fraction(100 * vals[i], total))
        val = pct
        prompt = f"Based on the table, approximately what percent of the total {unit} were recorded for {labs[i]}?"
        expl = f"The total is {total}, and {vals[i]}/{total} × 100 {_is(Fraction(100 * vals[i], total), 0)}%."
        ds = [(_rounded(Fraction(100 * vals[i], total - vals[i])), "Divide by the total of all rows, not the other rows."),
              (vals[i], "That is the count, not a percent."),
              (100 - pct, "That is the percent for all the other rows."),
              (_rounded(Fraction(100 * vals[i], max(vals))), "That compares the value with the largest one, not with the total.") if vals[i] < max(vals) else
              (_rounded(Fraction(100, n)), f"That is an equal share for each of the {n} rows.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="tables", explanation=expl,
                           qtype="data_interpretation", tags=["data", "table", "percent"],
                           fmt=lambda v: f"{num_str(v)}%", est=85, stimulus=stim, verify=f"{vals[i]}/{total}")
    i, j = rng.sample(range(n), 2)
    if vals[i] == vals[j]:
        return da_read(rng, d)
    g = math.gcd(vals[i], vals[j])
    val = Fraction(vals[i], vals[j])
    prompt = f"Based on the table, what is the ratio of {unit} for {labs[i]} to {unit} for {labs[j]}?"
    expl = f"{labs[i]} has {vals[i]} and {labs[j]} has {vals[j]}. The ratio is {vals[i]}/{vals[j]}" + (f" = {num_str(val)}." if g > 1 else ".")
    ds = [(Fraction(vals[j], vals[i]), "The ratio is in the wrong order."),
          (Fraction(vals[i], total), "That compares {0} to the total, not to {1}.".format(labs[i], labs[j])),
          (Fraction(vals[j], total), f"That compares {labs[j]} to the total, not {labs[i]} to {labs[j]}."),
          (Fraction(abs(vals[i] - vals[j]), vals[j]), "This divides the difference of the two values, not the first value itself.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="tables", explanation=expl,
                       qtype="data_interpretation", tags=["data", "table", "ratio"], est=85,
                       stimulus=stim, verify=f"{vals[i]}/{vals[j]}")


def da_mean_from_table(rng, d):
    """Mean of table values (medium); excess over mean / missing value (hard); easy: find missing row given total."""
    n = 4 if d == "easy" else 5
    cat, qty, labs, vals, cap, unit = _da_table(rng, n)
    if d != "easy":
        vals[-1] += (n - sum(vals) % n) % n
    total = sum(vals)
    mean = total // n
    if d == "easy":
        i = rng.randrange(n)
        rows = [[l, v if k != i else "?"] for k, (l, v) in enumerate(zip(labs, vals))]
        stim = _table(cap, [cat, qty], rows)
        prompt = f"The table shows the number of {unit} for {n} {cat.lower()}s, but the value for {labs[i]} is missing. If the total for all {n} is {total}, what is the missing value?"
        val = vals[i]
        expl = f"{total} − ({' + '.join(str(v) for k, v in enumerate(vals) if k != i)}) = {val}."
        ds = [(total - val, "That is the sum of the other rows, not the missing one."),
              (total // n, "That is the mean, not necessarily the missing value."),
              (val + min(v for k, v in enumerate(vals) if k != i), "This leaves one of the known rows out of the subtraction."),
              (total, "That is the total, not the missing value.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="tables", explanation=expl,
                           qtype="data_interpretation", tags=["data", "table"], est=75,
                           stimulus=stim, verify=f"missing={val}")
    stim = _table(cap, [cat, qty], [[l, v] for l, v in zip(labs, vals)])
    if d == "medium":
        prompt = f"Based on the table, what is the mean number of {unit} per {cat.lower()}?"
        val = mean
        expl = f"Mean = total ÷ count = {total} ÷ {n} = {mean}."
        ds = [(max(vals), "This is the largest value, not the average."),
              (max(vals) - min(vals), "This is the range, not the mean."),
              (total, "This is the total; divide by the number of {0}s.".format(cat.lower())),
              (sorted(vals)[n // 2], "This is the median, not the mean.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="tables", explanation=expl,
                           qtype="data_interpretation", tags=["data", "table", "mean"], est=85,
                           stimulus=stim, verify=f"mean={mean}")
    mode = rng.choice(["excess", "needed"])
    if mode == "excess":
        val = max(vals) - mean
        busy = labs[vals.index(max(vals))]
        prompt = f"Based on the table, how many more {unit} than the mean per {cat.lower()} were recorded for {busy}?"
        expl = f"Mean = {total} ÷ {n} = {mean}; {max(vals)} − {mean} = {val}."
        ds = [(max(vals), "That is the value itself, not its excess over the mean."),
              (mean, "That is the mean, not the amount above it."),
              (max(vals) - min(vals), "This compares to the least value, not the mean."),
              (mean - min(vals), "That is how far the least value lies below the mean.")]
    else:
        target = mean + rng.randint(1, 8)
        val = target * (n + 1) - total
        prompt = (f"A {_ordinal(n + 1)} {cat.lower()} is to be added to the table. How many "
                  f"{unit} must it have so that the mean for all {n + 1} {cat.lower()}s is {target}?")
        expl = f"Needed total = {target} × {n + 1} = {target * (n + 1)}; minus the current total {total} gives {val}."
        ds = [(target, "The new value must pull the mean up; it is larger than the target mean."),
              (target * n - total, "Use {0} rows after the addition, not {1}.".format(n + 1, n)),
              (target * (n + 1), "That is the required total, not the added value."),
              (target - mean, "That is how much the mean has to rise, not the added value.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="tables", explanation=expl,
                       qtype="data_interpretation", tags=["data", "table", "mean"], est=100,
                       stimulus=stim, verify=f"mean={mean};val={val}")


def da_two_year(rng, d):
    """Two-column tables: which category changed most / statement supported (text)."""
    n = 4 if d == "easy" else 5
    cat, qty, labs, vals, cap, unit = _da_table(rng, n, 20, 80)
    deltas = rng.sample(range(-25, 26), n)
    y1, y2 = rng.choice([(2021, 2022), (2022, 2023), (2023, 2024)])
    vals2 = [max(5, v + dl) for v, dl in zip(vals, deltas)]
    deltas = [b - a for a, b in zip(vals, vals2)]
    stim = _table(f"{cap}, {y1} and {y2}", [cat, f"{y1}", f"{y2}"],
                  [[l, a, b] for l, a, b in zip(labs, vals, vals2)])
    lead = (f"The table shows the number of {unit} for {n} {cat.lower()}s in {y1} and {y2} "
            f"(a total of {sum(vals)} in {y1} and {sum(vals2)} in {y2}). ")
    if d == "easy":
        i = max(range(n), key=lambda k: deltas[k])
        if sorted(deltas)[-1] == sorted(deltas)[-2] or max(deltas) < 1:     # something must have increased
            return da_two_year(rng, d)
        prompt = f"{lead}Which {cat.lower()} had the greatest increase in {unit} from {y1} to {y2}?"
        correct = labs[i]
        ds = [(labs[k], f"{labs[k]} changed by {_m(deltas[k])}, which is not the greatest increase.")
              for k in range(n) if k != i]
        expl = f"Compute {y2} − {y1} for each row; {labs[i]} increased by {deltas[i]}, the most."
    elif d == "medium":
        i = min(range(n), key=lambda k: deltas[k])
        if sorted(deltas)[0] == sorted(deltas)[1]:
            return da_two_year(rng, d)
        prompt = f"{lead}Which {cat.lower()} had the greatest decrease in {unit} from {y1} to {y2}?"
        if deltas[i] >= 0:
            return da_two_year(rng, d)
        correct = labs[i]
        ds = [(labs[k], f"{labs[k]} changed by {_m(deltas[k])}, which is not the greatest decrease.")
              for k in range(n) if k != i]
        expl = f"{labs[i]} went from {vals[i]} to {vals2[i]}, a decrease of {-deltas[i]}, the largest drop."
    else:
        pcts = [_rounded(Fraction(100 * dl, a)) for dl, a in zip(deltas, vals)]
        i = max(range(n), key=lambda k: pcts[k])
        if sorted(pcts)[-1] == sorted(pcts)[-2] or pcts[i] <= 0:
            return da_two_year(rng, d)
        j = max(range(n), key=lambda k: deltas[k])
        prompt = f"{lead}Which {cat.lower()} had the greatest percent increase in {unit} from {y1} to {y2}?"
        correct = labs[i]
        ds = [(labs[k], f"{labs[k]} changed by about {_m(pcts[k])}%" + (", the largest raw increase but not the largest percent increase." if k == j and j != i else "."))
              for k in range(n) if k != i]
        expl = (f"Divide each change by the {y1} value. For {labs[i]} that is {deltas[i]}/{vals[i]}, or {'' if 100 * deltas[i] % vals[i] == 0 else 'about '}{pcts[i]}%, "
                f"more than for any other {cat.lower()}.")
    return _text_mc(rng, prompt, correct, ds, subskill="tables", explanation=expl,
                    qtype="data_interpretation", tags=["data", "table", "compare"],
                    est=80 if d == "easy" else 100, stimulus=stim, years=(str(y1), str(y2)), verify=f"{correct}")


def da_rate_table(rng, d):
    """Distance/time or cost/quantity tables: find the constant rate or extrapolate."""
    r = rng.randint(2, 15) * (1 if d == "easy" else rng.choice([1, 5]))
    ctx = rng.choice([("Time (hours)", "Distance (miles)", "miles per hour", "distance, in miles, after {0} hours"),
                      ("Number of items", "Cost (dollars)", "dollars per item", "cost, in dollars, of {0} items"),
                      ("Minutes", "Gallons pumped", "gallons per minute", "number of gallons pumped in {0} minutes")])
    xs = sorted(rng.sample(range(1, 10), 4))
    b = 0 if d != "hard" else rng.randint(5, 40)
    ys = [r * x + b for x in xs]
    stim = _table("Recorded values", [ctx[0], ctx[1]], [[x, y] for x, y in zip(xs, ys)])
    if d == "easy":
        prompt = f"The table shows a constant rate. What is the rate, in {ctx[2]}?"
        val = r
        expl = f"Divide any row: {ys[0]} ÷ {xs[0]} = {r} {ctx[2]}."
        ds = [(ys[0], "That is a value from the table, not the rate."),
              (Fraction(xs[1], ys[1]), "Divide the second column by the first, not the reverse."),
              (ys[-1], "That is a value from the table, not the rate."),
              (ys[-1] - ys[0], "Divide by the change in the first column too."),
              (ys[0] * xs[0], "Divide the second column by the first; don't multiply.")]
    elif d == "medium":
        k = rng.choice([v for v in range(10, 25)])
        prompt = f"The table shows a constant rate. At this rate, what is the {ctx[3].format(k)}?"
        val = r * k
        expl = f"Rate = {ys[0]}/{xs[0]} = {r}; {r} × {k} = {val}."
        ds = [(ys[-1] + (k - xs[-1]), "Each unit adds {0}, not 1.".format(r)),
              (r + k, "Multiply the rate by {0}; don't add.".format(k)),
              (ys[-1] * k, "Use the unit rate, not the last table value."),
              (val + r, f"That is the {ctx[3].format(k + 1)}.")]
    else:
        prompt = (f"The values in the table follow a linear relationship. Which equation gives "
                  f"the second quantity y in terms of the first quantity x?")
        correct = f"y = {_lin(r, b)}"
        ds = [(f"y = {_lin(b, r)}", "The slope and the constant are swapped."),
              (f"y = {_lin(r, 0)}", "The relationship has a nonzero starting value; check x = 0."),
              (f"y = {_lin(r, ys[0])}", f"{ys[0]} is y when x = {xs[0]}, not when x = 0."),
              (f"y = {_lin(ys[-1] - ys[0], b)}", f"{ys[-1] - ys[0]} is the change in y from the first row to the last. Divide it by the change in x, {xs[-1] - xs[0]}.")]
        expl = (f"From x = {xs[0]} to x = {xs[-1]}, y grows by {ys[-1] - ys[0]}, so the rate is {ys[-1] - ys[0]}/{xs[-1] - xs[0]} = {r}. Then "
                f"{ys[0]} = {r}·{xs[0]} + b gives b = {b}.")
        return _text_mc(rng, prompt, correct, ds, subskill="graphs", explanation=expl,
                        qtype="data_interpretation", tags=["data", "table", "linear"], est=100,
                        stimulus=stim, verify=f"y={r}x+{b}")
    return _numeric_mc(rng, prompt, val, ds, subskill="graphs", explanation=expl,
                       qtype="data_interpretation", tags=["data", "table", "rate"],
                       est=75 if d == "easy" else 90, stimulus=stim, verify=f"r={r},val={val}")


def da_statement(rng, d):
    """Which statement is supported by the table (text options)."""
    n = 4 if d != "hard" else 5
    cat, qty, labs, vals, cap, unit = _da_table(rng, n, 10, 90)
    if len(set(vals)) < n:
        return da_statement(rng, d)
    total = sum(vals)
    stim = _table(cap, [cat, qty], [[l, v] for l, v in zip(labs, vals)])
    hi, lo = labs[vals.index(max(vals))], labs[vals.index(min(vals))]
    order = sorted(range(n), key=lambda k: -vals[k])
    second = labs[order[1]]
    mean = Fraction(total, n)
    above = [labs[k] for k in range(n) if vals[k] > mean]
    i, j = order[0], order[-1]
    if d == "easy":
        correct = f"{hi} recorded more {unit} than any other {cat.lower()}."
        ds = [(f"{lo} recorded more {unit} than any other {cat.lower()}.", f"{lo} has the least value, {min(vals)}."),
              (f"{second} recorded the greatest number of {unit} of any {cat.lower()}.", f"{hi} has {max(vals)}, more than {second}."),
              (f"The total number of {unit} for all {n} {cat.lower()}s is {total + rng.randint(5, 20)}.", f"The values sum to {total}."),
              (f"{hi} recorded fewer {unit} than {lo} recorded.", f"{hi} has {max(vals)}, more than {lo}'s {min(vals)}.")]
        expl = f"{hi} has the largest value in the table ({max(vals)})."
    elif d == "medium":
        correct = f"{hi} recorded {max(vals) - min(vals)} more {unit} than {lo}."
        ds = [(f"{hi} recorded {max(vals) + min(vals)} more {unit} than {lo}.", "That is the sum, not the difference, of the two values."),
              (f"{lo} recorded {max(vals) - min(vals)} more {unit} than {hi}.", "The comparison is reversed."),
              (f"The mean number of {unit} is {max(vals)}.", f"The mean is {total}/{n} = {_dec(mean)}."),
              (f"{second} recorded exactly twice as many {unit} as {lo}.", f"{vals[order[1]]} is not twice {min(vals)}." if vals[order[1]] != 2 * min(vals) else "Check again.")]
        if vals[order[1]] == 2 * min(vals):
            return da_statement(rng, d)
        expl = f"{max(vals)} − {min(vals)} = {max(vals) - min(vals)}."
    else:
        k = len(above)
        correct = f"Exactly {k} of the {cat.lower()}s recorded more {unit} than the mean."
        ds = [(f"Exactly {n - k} of the {cat.lower()}s recorded more {unit} than the mean.", f"The mean is {_dec(mean)}; count the values above it: {k}."),
              (f"The median number of {unit} equals the mean.", f"The median is {sorted(vals)[n // 2]} and the mean is {_dec(mean)}."),
              (f"{hi} accounts for more than half of the total {unit}.", f"{max(vals)} is less than half of {total}." if max(vals) * 2 < total else "Check the arithmetic."),
              (f"The range of the values is {max(vals) - min(vals) + rng.randint(1, 9)}.", f"The range is {max(vals)} − {min(vals)} = {max(vals) - min(vals)}.")]
        if max(vals) * 2 >= total or k in (0, n) or sorted(vals)[n // 2] == mean:
            return da_statement(rng, d)
        expl = f"The mean is {total}/{n} = {_dec(mean)}. The {cat.lower()}s above it are {', '.join(above)} ({k} in all)."
    prompt = (f"The table shows the number of {unit} recorded for {n} {cat.lower()}s, "
              f"{total} in all. Which of the following statements is supported by the data?")
    return _text_mc(rng, prompt, correct, ds, subskill="tables", explanation=expl,
                    qtype="data_interpretation", tags=["data", "table", "statement"],
                    est=85 if d != "hard" else 105, stimulus=stim, verify="statement")


# --------------------------------------------------------------------------- #
# statistics
# --------------------------------------------------------------------------- #
def _data_list(rng, n, lo=2, hi=30):
    return [rng.randint(lo, hi) for _ in range(n)]


def st_center_list(rng, d):
    """Mean / median / mode of a listed data set."""
    if d == "easy":
        n = 5
        data = sorted(_data_list(rng, n, 2, 25))
        mode = rng.choice(["mean", "median"])
    elif d == "medium":
        n = rng.choice([6, 8])
        data = sorted(_data_list(rng, n, 3, 40))
        mode = rng.choice(["median", "mode", "mean"])
    else:
        n = rng.choice([7, 9])
        data = sorted(_data_list(rng, n, 5, 60))
        mode = rng.choice(["median_vs_mean", "mean"])
    if mode in ("mean",) :
        s = sum(data)
        if s % n:
            data[-1] += n - (s % n)
            s = sum(data)
        val = s // n
        shown = ", ".join(map(str, rng.sample(data, len(data))))
        ctx = rng.choice([f"What is the mean (average) of the data set {shown}?",
                          f"The numbers of points {rng.choice(NAMES)} scored in {n} games were {shown}. What was the mean number of points per game?",
                          f"A sample of {n} packages had weights, in pounds, of {shown}. What is the mean weight?"])
        expl = f"Mean = sum ÷ count = {s} ÷ {n} = {val}."
        med = data[n // 2] if n % 2 else Fraction(data[n // 2 - 1] + data[n // 2], 2)
        ds = [(med, "This is the median, not the mean."),
              (max(data) - min(data), "This is the range, not the mean."),
              (s, "This is the sum; divide by the count."),
              (Fraction(s, n - 1), f"There are {n} values, so divide by {n}, not by {n - 1}.")]
        return _numeric_mc(rng, ctx, val, ds, subskill="mean_median_mode", explanation=expl,
                           tags=["statistics", "mean"], est=75, verify=f"mean={val}")
    if mode == "median":
        val = data[n // 2] if n % 2 else Fraction(data[n // 2 - 1] + data[n // 2], 2)
        shown = ", ".join(map(str, rng.sample(data, len(data))))
        prompt = rng.choice([f"What is the median of the data set {shown}?",
                             f"The ages, in years, of {n} trees in a park are {shown}. What is the median age?",
                             f"The daily high temperatures, in °F, over {n} days were {shown}. What was the median high temperature?"])
        expl = (f"Order the data: {', '.join(map(str, data))}. " +
                (f"The middle value is {val}." if n % 2 else
                 f"The two middle values are {data[n // 2 - 1]} and {data[n // 2]}; their average is {num_str(val)}."))
        ds = [(Fraction(sum(data), n), "This is the mean, not the median."),
              (max(data) - min(data), "This is the range, not the median."),
              (data[0], "The median is the middle value of the ordered data, not the smallest."),
              (data[n // 2 - 1] if n % 2 == 0 else data[n // 2 + 1], "Average the two middle values when the count is even." if n % 2 == 0 else "Order the data first; the middle is the {0} value.".format(_ordinal(n // 2 + 1)))]
        return _numeric_mc(rng, prompt, val, ds, subskill="mean_median_mode", explanation=expl,
                           tags=["statistics", "median"], est=75, verify=f"median={num_str(val)}")
    if mode == "mode":
        m = rng.randint(3, 20)
        others = rng.sample([x for x in range(2, 30) if x != m], n - 3)
        data = [m, m, m] + others
        rng.shuffle(data)
        shown = ", ".join(map(str, data))
        prompt = rng.choice([f"What is the mode of the data set {shown}?",
                             f"The shoe sizes of {n} players are {shown}. What is the mode of the sizes?"])
        expl = f"The value {m} appears three times, more than any other value, so it is the mode."
        ds = [(max(data), "This is the greatest value, not the most frequent."),
              (Fraction(sum(data), n), "This is the mean, not the mode."),
              (min(data), "This is the least value, not the most frequent."),
              (sorted(data)[n // 2], "This is the median, not the mode.")]
        return _numeric_mc(rng, prompt, m, ds, subskill="mean_median_mode", explanation=expl,
                           tags=["statistics", "mode"], est=70, verify=f"mode={m}")
    # hard: skewed data with an outlier — compare mean and median
    data = sorted(_data_list(rng, n - 1, 10, 30)) + [rng.randint(80, 150)]
    s = sum(data)
    med = data[n // 2]
    mean = Fraction(s, n)
    shown = ", ".join(map(str, rng.sample(data, len(data))))
    prompt = (f"The data set {shown} lists the number of minutes {n} customers waited. "
              f"Which of the following is true about the mean and the median of the data?")
    correct = f"The mean is greater than the median, because the value {data[-1]} pulls the mean up."
    ds = [(f"The median is greater than the mean, because the value {data[-1]} pulls the median up.",
           "The median is resistant to outliers; it is the middle value, {0}.".format(med)),
          ("The mean and the median are equal, because the data are symmetric.",
           f"The mean is {'' if mean.denominator in (1, 2, 5, 10) else 'about '}{_rounded(mean, 1)} and the median is {med}; they differ."),
          (f"The mean is less than the median, because most values are below {data[-1]}.",
           "A large outlier raises the mean above the median."),
          ("The median cannot be determined without the mode.",
           "The median is simply the middle value of the ordered data.")]
    expl = f"Median = {med} (middle value); mean = {s}/{n} {_is(mean, 1)}. The outlier {data[-1]} raises the mean."
    return _text_mc(rng, prompt, correct, ds, subskill="mean_median_mode", explanation=expl,
                    tags=["statistics", "outlier"], est=95, verify=f"mean={float(mean):.2f} median={med}")


def st_spread(rng, d):
    """Range (easy); compare standard deviations (medium/hard)."""
    if d == "easy":
        n = rng.choice([5, 6, 7])
        data = _data_list(rng, n, 2, 45)
        shown = ", ".join(map(str, data))
        val = max(data) - min(data)
        prompt = rng.choice([f"What is the range of the data set {shown}?",
                             f"The scores on a quiz were {shown}. What is the range of the scores?"])
        expl = f"Range = greatest − least = {max(data)} − {min(data)} = {val}."
        ds = [(max(data), "This is the greatest value, not the range."),
              (Fraction(sum(data), n), "This is the mean, not the range."),
              (sorted(data)[n // 2], "This is the median, not the range."),
              (max(data) + min(data), "Subtract the least from the greatest; don't add.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="spread", explanation=expl,
                           tags=["statistics", "range"], est=65, verify=f"range={val}")
    center = rng.randint(20, 60)
    tight = sorted(center + rng.choice([-2, -1, 0, 1, 2]) for _ in range(6))
    wide = sorted(center + rng.choice([-15, -10, -6, 6, 10, 15]) for _ in range(6))
    if d == "medium":
        # Labels always read A then B; randomise which data set is which. (The
        # old code swapped the labeled pairs and then named the wide set by
        # position, so half the items keyed the tighter set as more spread.)
        wide_name = rng.choice("AB")
        tight_name = "B" if wide_name == "A" else "A"
        sets = {wide_name: wide, tight_name: tight}
        if _stats.pstdev(wide) <= _stats.pstdev(tight) + 2:
            return st_spread(rng, d)
        prompt = (f"Data set A: {', '.join(map(str, sets['A']))}\nData set B: "
                  f"{', '.join(map(str, sets['B']))}\nWhich statement about the standard deviations "
                  f"of the two data sets is true?")
        correct = f"The standard deviation of data set {wide_name} is greater than that of data set {tight_name}."
        ds = [(f"The standard deviation of data set {tight_name} is greater than that of data set {wide_name}.",
               f"Set {tight_name}'s values cluster tightly around {center}; set {wide_name}'s are spread out."),
              ("The two data sets have the same standard deviation.", "The spreads clearly differ."),
              (f"The standard deviation of data set {tight_name} is greater because its values are larger.",
               "Standard deviation measures spread, not size."),
              ("The standard deviations cannot be compared without computing the medians.",
               "Spread can be judged from how far values sit from the center.")]
        expl = f"Set {wide_name}'s values are far from the center; set {tight_name}'s are within 2 of it. Larger spread means larger standard deviation."
        return _text_mc(rng, prompt, correct, ds, subskill="spread", explanation=expl,
                        tags=["statistics", "standard-deviation"], est=80, verify=f"wide={wide_name}")
    # hard: effect of adding a value on mean and SD: far above, far below, or exactly at the mean
    data = sorted(_data_list(rng, 6, 40, 70))
    data[-1] += -sum(data) % 6
    s = sum(data)
    mean = s // 6
    if data[-1] - data[0] < 6:
        return st_spread(rng, d)
    case = rng.choice(["above", "below", "at"])
    added = {"above": data[-1] + rng.randint(20, 40), "below": data[0] - rng.randint(20, 35), "at": mean}[case]
    new_mean = Fraction(s + added, 7)
    prompt = (f"A data set has the values {', '.join(map(str, data))}. If the value {added} is "
              f"added to the data set, which of the following describes the effect on the mean "
              f"and the standard deviation?")
    says = {"above": "The mean increases and the standard deviation increases.",
            "below": "The mean decreases and the standard deviation increases.",
            "at": "The mean stays the same and the standard deviation decreases."}
    correct = says[case]
    to_mean = {"above": f"{added} is above the mean, {mean}, so the mean rises.", "below": f"{added} is below the mean, {mean}, so the mean falls.",
               "at": f"{added} is exactly the mean of the six values, so the mean does not move."}[case]
    ds = [(text, to_mean) for c, text in says.items() if c != case]
    ds.append({"above": ("The mean increases and the standard deviation decreases.", f"{added} is far from the other values, so the spread grows."),
               "below": ("The mean decreases and the standard deviation decreases.", f"{added} is far from the other values, so the spread grows."),
               "at": ("The mean stays the same and the standard deviation increases.", "A value at the center brings the typical distance from the mean down.")}[case])
    ds = [ds[-1]] + ds[:-1] if case != "at" else [ds[-1]] + ds[:-1]
    expl = (f"The mean of the six values is {s}/6 = {mean}. " + (
            f"The new value equals it, so the mean stays {mean}. The new value adds nothing to the distances from the mean, and they are now shared among seven values, so the standard deviation falls."
            if case == "at" else
            f"{added} is far {case} it, so the mean {'rises' if case == 'above' else 'falls'} to {'' if new_mean.denominator == 1 else 'about '}{_rounded(new_mean, 1)}, "
            f"and the values are more spread out, so the standard deviation grows."))
    return _text_mc(rng, prompt, correct, ds, subskill="spread", explanation=expl,
                    tags=["statistics", "standard-deviation", "outlier"], est=90,
                    verify=f"mean {mean}->{float(new_mean):.2f}")


def st_missing_value(rng, d):
    """Find a missing value from a known mean (hard: after a change / weighted)."""
    if d == "easy":
        n = 4
        target = rng.randint(5, 20)
        three = [rng.randint(2, 30) for _ in range(3)]
        missing = target * n - sum(three)
        if not 1 <= missing <= 40:
            return st_missing_value(rng, d)
        prompt = f"The mean of four numbers is {target}. Three of the numbers are {', '.join(map(str, three))}. What is the fourth number?"
        val = missing
        expl = f"The four numbers total {target}×4 = {target * n}; {target * n} − {sum(three)} = {missing}."
        ds = [(target, "That is the mean itself, not the missing number."),
              (sum(three), "That is the sum of the three known numbers."),
              (target * n, "That is the total of all four; subtract the three shown."),
              (Fraction(sum(three), 3), "The mean of the three shown isn't the missing value.")]
    elif d == "medium":
        n = rng.choice([5, 6])
        target = rng.randint(8, 25)
        known = [rng.randint(2, 40) for _ in range(n - 1)]
        missing = target * n - sum(known)
        if not 1 <= missing <= 60:
            return st_missing_value(rng, d)
        name = rng.choice(NAMES)
        prompt = (f"{name}'s scores on the first {n - 1} quizzes were {', '.join(map(str, known))}. "
                  f"What score does {name} need on the {_ordinal(n)} quiz for the mean of all "
                  f"{n} scores to be exactly {target}?")
        val = missing
        expl = f"Required total = {target} × {n} = {target * n}; {target * n} − {sum(known)} = {missing}."
        ds = [(target, "The missing score must balance the others; it isn't simply the target mean."),
              (missing - target, f"The total must cover {n} scores, {target} × {n}, not {n - 1}.") if missing > target else
              (sum(known), f"That is the sum of the first {n - 1} scores."),
              (target * n, "That is the required total, not the last score."),
              (Fraction(sum(known), n - 1), f"That is the mean of the first {n - 1} scores.")]
    else:
        n1, n2 = rng.randint(10, 30), rng.randint(10, 30)
        m1, m2 = rng.randint(60, 90), rng.randint(60, 90)
        if abs(m1 - m2) < 3 or abs(n1 - n2) < 3:         # otherwise the slips round to the right answer
            return st_missing_value(rng, d)
        val = Fraction(n1 * m1 + n2 * m2, n1 + n2)
        prompt = (f"In one class of {n1} students the mean test score was {m1}, and in another "
                  f"class of {n2} students the mean was {m2}. What is the mean score of all "
                  f"{n1 + n2} students? (Round to the nearest tenth.)")
        expl = (f"The total of all scores is {n1}·{m1} + {n2}·{m2} = {n1 * m1 + n2 * m2}. Divide by {n1 + n2} students: "
                f"{n1 * m1 + n2 * m2}/{n1 + n2} {_is(val, 1)}.")
        valr = _rounded(val, 1)
        ds = [(_rounded(Fraction(m1 + m2, 2), 1), "Averaging the two means ignores the different class sizes."),
              (_rounded(Fraction(n1 * m2 + n2 * m1, n1 + n2), 1), "This gives each mean the size of the other class."),
              (max(m1, m2), f"That is the mean of one class. The mean of both lies between {min(m1, m2)} and {max(m1, m2)}."),
              (min(m1, m2), f"That is the mean of one class. The mean of both lies between {min(m1, m2)} and {max(m1, m2)}.")]
        return _numeric_mc(rng, prompt, valr, ds, subskill="mean_median_mode", explanation=expl,
                           tags=["statistics", "weighted-mean"], est=100, qtype="multi_step_math",
                           verify=f"({n1}*{m1}+{n2}*{m2})/{n1 + n2}={float(val):.2f}")
    return _numeric_mc(rng, prompt, val, ds, subskill="mean_median_mode", explanation=expl,
                       tags=["statistics", "mean"], est=90, verify=f"missing={val}")


def st_frequency_table(rng, d):
    """Mean/median/mode from a frequency table (data_interpretation)."""
    ctx = rng.choice([("Number of pets", "Number of students", "pets per student", "students"),
                      ("Goals scored", "Number of games", "goals per game", "games"),
                      ("Books read", "Number of readers", "books per reader", "readers"),
                      ("Siblings", "Number of children", "siblings per child", "children")])
    who = ctx[3]  # what the frequencies count (games are not "people surveyed")
    k = 4 if d == "easy" else 5
    values = list(range(0, k)) if rng.random() < 0.5 else list(range(1, k + 1))
    freqs = [rng.randint(1, 9) for _ in values]
    N = sum(freqs)
    stim = _table("Frequency table", [ctx[0], ctx[1]], [[v, f] for v, f in zip(values, freqs)])
    expanded = [v for v, f in zip(values, freqs) for _ in range(f)]
    if d == "easy":
        mode_f = max(freqs)
        if freqs.count(mode_f) > 1:
            return st_frequency_table(rng, d)
        if rng.random() < 0.5:
            val = values[freqs.index(mode_f)]
            prompt = f"The table summarizes data for {N} {who}. What is the mode of the data?"
            expl = f"The mode is the value with the greatest frequency: {val} (frequency {mode_f})."
            ds = [(mode_f, "That is the frequency, not the value that occurs most."),
                  (N, f"That is the number of {who}."),
                  (max(values), "The mode is the most frequent value, not the largest."),
                  (values[freqs.index(min(freqs))], "That value occurs least often.")]
        else:
            val = N
            prompt = f"The table summarizes data about {who}. How many {who} are represented in the table in total?"
            expl = f"Add the frequencies: {' + '.join(map(str, freqs))} = {N}."
            ds = [(sum(values), "Add the frequencies, not the values."),
                  (sum(v * f for v, f in zip(values, freqs)), f"That is the total of all the values, not the number of {who}."),
                  (max(freqs), "That is one frequency, not the total."),
                  (len(values), "That is the number of rows in the table.")]
    elif d == "medium":
        val = expanded[N // 2] if N % 2 else Fraction(expanded[N // 2 - 1] + expanded[N // 2], 2)
        prompt = f"The table summarizes data for {N} {who}. What is the median of the data?"
        reach = ", ".join(str(sum(freqs[:i + 1])) for i in range(k))
        expl = (f"Of {N} values in order, the median is " + (f"the {util.ordinal(N // 2 + 1)}. " if N % 2 else
                f"halfway between the {util.ordinal(N // 2)} and the {util.ordinal(N // 2 + 1)}. ")
                + f"Adding up the frequencies row by row gives {reach}, so " + (f"that value is {num_str(val)}." if N % 2 else
                f"those values are {expanded[N // 2 - 1]} and {expanded[N // 2]}, and the median is {num_str(val)}."))
        ds = [(values[len(values) // 2], "The median is the middle of the {0} responses, not the middle listed value.".format(N)),
              (values[freqs.index(max(freqs))], "That value occurs most often; the median is the middle one.") if values[freqs.index(max(freqs))] != val else
              (max(values), "That is the largest value, not the middle one."),
              (Fraction(sum(v * f for v, f in zip(values, freqs)), N), "That is the mean, not the median."),
              (Fraction(N, 2), "That is the position of the middle, not its value.")]
    else:
        total_val = sum(v * f for v, f in zip(values, freqs))
        val = Fraction(total_val, N)
        prompt = f"The table summarizes data for {N} {who}. What is the mean number of {ctx[2]}? (Round to the nearest hundredth if necessary.)"
        expl = (f"Multiply each value by its frequency and add: {' + '.join(f'{v}·{f}' for v, f in zip(values, freqs))} = {total_val}. "
                f"Divide by the {N} {who}: {total_val}/{N} {_is(val)}.")
        valr = _rounded(val, 2)
        ds = [(_rounded(Fraction(sum(values), len(values)), 2), "This averages the listed values and ignores how often each occurs."),
              (_rounded(Fraction(total_val, len(values)), 2), f"Divide by the number of {who}, not the number of rows."),
              (_rounded(Fraction(N, len(values)), 2), "That is the mean of the frequencies, not of the values."),
              (_rounded(Fraction(N, total_val), 2), f"This is upside down; divide the total by the number of {who}.")]
        return _numeric_mc(rng, prompt, valr, ds, subskill="mean_median_mode", explanation=expl,
                           qtype="data_interpretation", tags=["statistics", "table", "mean"],
                           est=100, stimulus=stim, verify=f"{total_val}/{N}")
    return _numeric_mc(rng, prompt, val, ds, subskill="mean_median_mode", explanation=expl,
                       qtype="data_interpretation", tags=["statistics", "table"], est=80,
                       stimulus=stim, verify=f"val={num_str(val)}")


def st_change_effect(rng, d):
    """Effect of adding/removing a value on the mean/median."""
    n = 5 if d != "hard" else 6
    data = sorted(_data_list(rng, n, 4, 40))
    data[-1] += (n - sum(data) % n) % n
    s = sum(data)
    if d == "easy":
        add = rng.randint(1, 10)
        prompt = (f"The mean of the data set {', '.join(map(str, data))} is {num_str(Fraction(s, n))}. "
                  f"If {add} is added to every value, what is the new mean?")
        val = Fraction(s, n) + add
        expl = f"Adding {add} to every value adds {add} to the mean: {num_str(Fraction(s, n))} + {add} = {num_str(val)}."
        ds = [(Fraction(s, n), "The mean shifts by the same amount as the data."),
              (Fraction(s, n) + Fraction(add, n), "Every value increases by {0}, so the mean does too (not by {0}/{1}).".format(add, n)),
              (Fraction(s, n) * add, "The values are shifted, not multiplied."),
              (Fraction(s + add, n), "{0} is added to each value, not just once to the total.".format(add))]
    elif d == "medium":
        new = rng.randint(41, 80)
        val = Fraction(s + new, n + 1)
        prompt = (f"A data set consists of {', '.join(map(str, data))}. If the value {new} is added "
                  f"to the set, what is the mean of the new data set?")
        expl = f"New total = {s} + {new} = {s + new}; new count = {n + 1}; mean = {num_str(val)}."
        ds = [(Fraction(s + new, n), "The count increases to {0} as well.".format(n + 1)),
              (Fraction(s, n), "That is the old mean."),
              (Fraction(s, n) + Fraction(new, n), "Divide the new total by the new count."),
              (new, "The mean is not the added value.")]
    else:
        rem = rng.choice([data[0], data[-1]])
        rest = list(data)
        rest.remove(rem)
        val = Fraction(sum(rest), n - 1)
        which = "least" if rem == data[0] else "greatest"
        prompt = (f"The data set {', '.join(map(str, data))} has mean {num_str(Fraction(s, n))}. "
                  f"If the {which} value is removed, what is the mean of the remaining values?")
        expl = f"Remove {rem}: new total {s} − {rem} = {sum(rest)}, over {n - 1} values: {num_str(val)}."
        ds = [(Fraction(s - rem, n), "Divide by the new count, {0}.".format(n - 1)),
              (Fraction(s, n), "Removing an extreme value changes the mean."),
              (Fraction(s, n - 1), "Subtract the removed value from the total as well."),
              (Fraction(sum(rest), n - 2), f"After one value is removed, {n - 1} are left, not {n - 2}.")]
    fmt = lambda v: num_str(_rounded(v, 2)) if isinstance(v, Fraction) and v.denominator not in (1, 2, 4, 5, 10) else num_str(v)
    if fmt(val) != num_str(val):
        # The key is shown rounded (94/3 -> 31.33), so the stem must ask for that.
        prompt += " (Round to the nearest hundredth.)"
        expl = f"{expl[:-1]} ≈ {fmt(val)}."
    return _numeric_mc(rng, prompt, val, ds, subskill="mean_median_mode", explanation=expl,
                       tags=["statistics", "mean", "change"], est=85, fmt=fmt,
                       verify=f"val={num_str(val)}")


def st_gridin(rng, d):
    """Grid-in: mean/median/missing value."""
    if d == "easy":
        data = _data_list(rng, 5, 2, 25)
        s = sum(data)
        data[-1] += (5 - s % 5) % 5
        s = sum(data)
        prompt = f"What is the mean of the data set {', '.join(map(str, data))}?"
        val = s // 5
        expl = f"{s} ÷ 5 = {val}."
    elif d == "medium":
        data = sorted(_data_list(rng, 6, 3, 40))
        prompt = f"What is the median of the data set {', '.join(map(str, rng.sample(data, 6)))}?"
        val = Fraction(data[2] + data[3], 2)
        expl = f"Ordered: {', '.join(map(str, data))}; the median is the average of {data[2]} and {data[3]}: {num_str(val)}."
    else:
        n = rng.choice([5, 6, 7])
        target = rng.randint(8, 25)
        known = [rng.randint(2, 40) for _ in range(n - 1)]
        val = target * n - sum(known)
        if not 1 <= val <= 60:
            return st_gridin(rng, d)
        prompt = f"The mean of {n} numbers is {target}. If {n - 1} of the numbers are {', '.join(map(str, known))}, what is the remaining number?"
        expl = f"{target} × {n} − {sum(known)} = {val}."
    return _spr_num(prompt, val, subskill="mean_median_mode", explanation=expl,
                    tags=["statistics", "grid-in"], est=80, verify=f"val={num_str(val)}")


st_gridin.sat_only = True


# --------------------------------------------------------------------------- #
# probability
# --------------------------------------------------------------------------- #
def _bag(rng):
    colors = rng.sample(["red", "blue", "green", "yellow", "white", "black", "orange", "purple"], 3)
    counts = {c: rng.randint(2, 14) for c in colors}
    thing = rng.choice(["marbles", "tokens", "balls", "beads", "chips"])
    text = (f"A bag contains {counts[colors[0]]} {colors[0]}, {counts[colors[1]]} {colors[1]}, and "
            f"{counts[colors[2]]} {colors[2]} {thing}.")
    return colors, counts, thing, text


def _chances(pairs):
    """Wrong answers of a probability question: only values that a probability can have."""
    return [(v, why) for v, why in pairs if 0 < v < 1]


def pb_single(rng, d):
    """Single-draw probability (easy); complement / union (medium); percent-based (hard)."""
    colors, counts, thing, bag = _bag(rng)
    total = sum(counts.values())
    if d == "easy":
        c = rng.choice(colors)
        val = Fraction(counts[c], total)
        prompt = f"{bag} If one of the {thing} is chosen at random, what is the probability that it is {c}?"
        expl = f"{counts[c]} of the {total} {thing} are {c}: {counts[c]}/{total} = {num_str(val)}."
        ds = [(Fraction(counts[c], total - counts[c]), f"This divides by the {thing} that are not {c}. Divide by all {total}."),
              (Fraction(total - counts[c], total), f"This is the probability that it is not {c}."),
              (Fraction(1, 3), "The colors are not equally likely; use the counts."),
              (Fraction(1, total), f"This is the probability of one particular {_one(thing)}; {counts[c]} of them are {c}."),
              (Fraction(1, counts[c]), f"There are {counts[c]} {c} {thing} among {total}, not 1 among {counts[c]}.")]
    elif d == "medium":
        if rng.random() < 0.5:
            c = rng.choice(colors)
            val = Fraction(total - counts[c], total)
            prompt = f"{bag} If one of the {thing} is selected at random, what is the probability that it is not {c}?"
            expl = f"P(not {c}) = 1 − {counts[c]}/{total} = {num_str(val)}."
            ds = [(Fraction(counts[c], total), f"This is the probability of drawing {c}."),
                  *((Fraction(counts[o], total), f"This counts only the {o} {thing}.") for o in colors if o != c),
                  (Fraction(2, 3), "The colors are not equally likely; use the counts."),
                  (Fraction(counts[c], total - counts[c]), f"This compares the {c} {thing} with the rest, not the rest with all {total}.")]
        else:
            c1, c2 = rng.sample(colors, 2)
            k = counts[c1] + counts[c2]
            val = Fraction(k, total)
            prompt = f"{bag} If one of the {thing} is selected at random, what is the probability that it is {c1} or {c2}?"
            expl = f"P({c1} or {c2}) = ({counts[c1]} + {counts[c2]})/{total} = {num_str(val)}."
            ds = [(Fraction(counts[c1], total), f"This counts only the {c1} {thing}."),
                  (Fraction(total - k, total), "This is the probability of the third color."),
                  (Fraction(counts[c2], total), f"This counts only the {c2} {thing}."),
                  (Fraction(counts[c1], total) * Fraction(counts[c2], total), "For 'or' with separate colors, add the probabilities; don't multiply them.")]
    else:
        pct_a = rng.choice(range(12, 60, 2))
        pct_b = rng.choice(range(10, 42, 2))
        both = rng.choice([v for v in (2, 4, 5, 6, 8, 10, 12, 15) if v < min(pct_a, pct_b)])
        if both >= min(pct_a, pct_b):
            both = 5
        either = pct_a + pct_b - both
        prompt = (f"In a survey, {pct_a}% of respondents own a bicycle, {pct_b}% own a scooter, and "
                  f"{both}% own both. If a respondent is selected at random, what is the probability "
                  f"that the respondent owns a bicycle or a scooter (or both)?")
        val = Fraction(either, 100)
        expl = (f"Add the two groups and subtract the {both}% who were counted in both: {pct_a} + {pct_b} − {both} = {either}. "
                f"The probability is {either}/100" + (f" = {num_str(val)}." if val.denominator != 100 else "."))
        ds = [(Fraction(pct_a + pct_b, 100), "Subtract the overlap; it was counted twice."),
              (Fraction(both, 100), "That is the probability of owning both."),
              (Fraction(pct_a - both, 100), "That is the probability of owning a bicycle and no scooter."),
              (Fraction(pct_a * pct_b, 10000), "Multiplying is for two independent events that both happen, not for 'or'.")]
    return _numeric_mc(rng, prompt, val, _chances(ds), subskill="simple_probability", explanation=expl,
                       tags=["probability"], est=75 if d == "easy" else 90, verify=f"P={num_str(val)}")


def pb_compound(rng, d):
    """Two events: independent 'and' (medium), without replacement (hard), easy: equally likely outcomes."""
    if d == "easy":
        kind = rng.choice(["die", "spinner", "cards"])
        if kind == "die":
            k = rng.choice([1, 2, 3, 4])
            ev = rng.choice([("an even number", 3), ("a number greater than 4", 2), ("a number less than 3", 2),
                             ("a multiple of 3", 2), ("a number greater than 1", 5), ("a prime number", 3)])
            val = Fraction(ev[1], 6)
            prompt = f"A fair six-sided die is rolled once. What is the probability of rolling {ev[0]}?"
            expl = f"{ev[1]} of the 6 equally likely outcomes satisfy the condition: {ev[1]}/6 = {num_str(val)}."
            ds = [(Fraction(ev[1], 5), "The die has 6 outcomes, not 5."),
                  (Fraction(6 - ev[1], 6), f"That is the probability of not rolling {ev[0]}."),
                  (Fraction(1, 6), f"That is the probability of one particular number; {ev[1]} of the 6 numbers fit."),
                  (Fraction(ev[1] + 1, 6), f"This counts one number too many; {ev[1]} of the 6 numbers fit."),
                  (Fraction(ev[1] - 1, 6), f"This counts one number too few; {ev[1]} of the 6 numbers fit.")]
        elif kind == "spinner":
            n = rng.randint(5, 12)
            k = rng.randint(2, n - 2)
            val = Fraction(k, n)
            prompt = f"A spinner has {n} equal sections numbered 1 through {n}. What is the probability that the spinner lands on a number less than or equal to {k}?"
            expl = f"{k} of the {n} equal sections qualify: {k}/{n} = {num_str(val)}."
            ds = [(Fraction(k - 1, n), "'Less than or equal to' includes {0} itself.".format(k)),
                  (Fraction(n - k, n), "That is the probability of a number greater than {0}.".format(k)),
                  (Fraction(k, n - 1), "The spinner has {0} sections.".format(n)),
                  (Fraction(k + 1, n), f"There are {k} sections from 1 to {k}, not {k + 1}.")]
        else:
            n = rng.randint(10, 30)
            k = rng.randint(2, n - 2)
            val = Fraction(k, n)
            prompt = f"A jar holds {n} tickets numbered 1 through {n}. If one ticket is drawn at random, what is the probability its number is at most {k}?"
            expl = f"{k} of the {n} tickets have numbers from 1 to {k}: {k}/{n} = {num_str(val)}."
            ds = [(Fraction(n - k, n), "That is the probability of a number greater than {0}.".format(k)),
                  (Fraction(k - 1, n), "'At most {0}' includes {0}.".format(k)),
                  (Fraction(k, n - 1), "There are {0} tickets in all.".format(n)),
                  (Fraction(k + 1, n), f"There are {k} numbers from 1 to {k}, not {k + 1}.")]
        return _numeric_mc(rng, prompt, val, _chances(ds), subskill="simple_probability", explanation=expl,
                           tags=["probability"], est=70, verify=f"P={num_str(val)}")
    if d == "medium":
        p1 = rng.choice([Fraction(1, 2), Fraction(1, 3), Fraction(1, 4), Fraction(2, 3), Fraction(3, 4), Fraction(1, 6), Fraction(1, 5), Fraction(2, 5)])
        p2 = rng.choice([Fraction(1, 2), Fraction(1, 3), Fraction(1, 4), Fraction(2, 3), Fraction(3, 5), Fraction(1, 6), Fraction(3, 4)])
        ctx = rng.choice([("a coin lands heads", "a die shows a 6") if (p1, p2) == (Fraction(1, 2), Fraction(1, 6)) else None,
                          ("the first spinner lands on red", "the second spinner lands on blue"),
                          ("it rains on Saturday", "it rains on Sunday"),
                          ("the first machine passes inspection", "the second machine passes inspection")])
        if ctx is None:
            ctx = ("the first spinner lands on red", "the second spinner lands on blue")
        val = p1 * p2
        prompt = (f"Two events are independent. The probability that {ctx[0]} is {num_str(p1)}, and the "
                  f"probability that {ctx[1]} is {num_str(p2)}. What is the probability that both events occur?")
        expl = f"For independent events, P(both) = {num_str(p1)} × {num_str(p2)} = {num_str(val)}."
        ds = [(p1 + p2, "'Both' means multiply the probabilities, not add."),
              (p1 + p2 - p1 * p2, "That is the probability that at least one of them happens."),
              (Fraction(p1.numerator + p2.numerator, p1.denominator + p2.denominator), "This adds the tops and the bottoms of the fractions; multiply them."),
              (max(p1, p2), "Both must happen, so the probability is less than that of either one alone."),
              (min(p1, p2), "Both must happen, so the probability is less than that of either one alone.")]
        return _numeric_mc(rng, prompt, val, _chances(ds), subskill="simple_probability", explanation=expl,
                           tags=["probability", "independent"], est=85, verify=f"P={num_str(val)}")
    colors, counts, thing, bag = _bag(rng)
    total = sum(counts.values())
    if rng.random() < 0.5:
        c = rng.choice(colors)
        k = counts[c]
        val = Fraction(k * (k - 1), total * (total - 1))
        prompt = f"{bag} Two {thing} are drawn at random without replacement. What is the probability that both are {c}?"
        expl = f"P(both {c}) = {k}/{total} × {k - 1}/{total - 1} = {num_str(val)}."
        ds = [(Fraction(k, total) ** 2, "Without replacement, the second draw has one fewer {0} and one fewer total.".format(c)),
              (Fraction(k, total), "This is the probability for a single draw."),
              (Fraction(k * (k - 1), total * total), "Reduce the total by one on the second draw as well."),
              (Fraction(k - 1, total - 1), "This is only the second draw; multiply it by the first."),
              (Fraction(2 * k, total), "This adds the two draws; multiply them.")]
    else:
        c1, c2 = rng.sample(colors, 2)
        val = Fraction(counts[c1] * counts[c2], total * (total - 1))
        prompt = (f"{bag} Two {thing} are drawn at random without replacement. What is the probability "
                  f"that the first is {c1} and the second is {c2}?")
        expl = f"P = {counts[c1]}/{total} × {counts[c2]}/{total - 1} = {num_str(val)}."
        ds = [(Fraction(counts[c1] * counts[c2], total * total), "The second draw is from {0} {1}, not {2}.".format(total - 1, thing, total)),
              (Fraction(counts[c1] + counts[c2], total), "'And' for two draws multiplies; it doesn't add."),
              (Fraction(counts[c1] * (counts[c2] - 1), total * (total - 1)), "The {0} count doesn't drop after drawing a {1}.".format(c2, c1)),
              (Fraction(counts[c1], total), "That is only the first draw.")]
    return _numeric_mc(rng, prompt, val, _chances(ds), subskill="simple_probability", explanation=expl,
                       tags=["probability", "without-replacement"], est=100, verify=f"P={num_str(val)}")


def pb_expected(rng, d):
    """Expected counts / probability from percents and sample sizes."""
    if d == "easy":
        n = rng.choice([50, 100, 150, 200, 250, 300, 400, 500, 600, 750, 800, 1000, 1200, 1500, 2000])
        pct = rng.choice([4, 5, 6, 8, 10, 12, 15, 18, 20, 22, 25, 30, 35, 40, 45, 60, 65, 75, 80])
        exact = Fraction(n * pct, 100)
        val = math.floor(exact + Fraction(1, 2))  # "about how many": nearest whole (337.5 -> 338)
        prompt = (f"A survey found that {pct}% of a town's residents use public transit. If {n} "
                  f"residents are selected at random, about how many would be expected to use "
                  f"public transit?")
        expl = f"Expected count = probability × sample size = {pct}/100 × {n} = {_dec(exact)}"
        expl += "." if exact == val else f", or about {val}."
        ds = [(n - val, "That is the expected number who do NOT use transit."),
              (pct, "Multiply the percent by the sample size."),
              (n * pct, "Divide by 100 when using a percent."),
              (val * 10, "Divide by 100, not by 10.")]
    elif d == "medium":
        num, den = rng.choice([(1, 8), (1, 10), (1, 12), (1, 15), (1, 20), (1, 25), (2, 15), (3, 20), (2, 25), (3, 25), (3, 40), (3, 50)])
        k = rng.randint(5, 40)
        n = den * k
        val = num * k
        prompt = (f"The probability that a randomly chosen part from a production line is defective "
                  f"is {num}/{den}. If {n} parts are produced, how many are expected to be defective?")
        expl = f"{num}/{den} × {n} = {val}."
        ds = [(n - val, "That is the expected number of good parts."),
              (k, f"That is 1/{den} of the parts; the probability is {num}/{den}.") if num > 1 else
              (den, f"That is the {den} in {num}/{den}. The number expected is {num}/{den} of all {n} parts."),
              (n - den, f"This subtracts {den}. Multiply {n} by {num}/{den} instead."),
              (val + num, f"That is the number expected among {n + den} parts.")]
    else:
        n = rng.choice([200, 300, 400, 500, 600, 800])
        k = rng.randint(3, 12) * (n // 100)
        p = Fraction(k, n)
        m = rng.choice([1000, 1500, 2000, 2500, 3000, 5000])
        val = p * m
        prompt = (f"In a random sample of {n} light bulbs from a factory, {k} were defective. Based on "
                  f"the sample, approximately how many defective bulbs would be expected in a shipment "
                  f"of {m} bulbs?")
        expl = f"Sample rate = {k}/{n} = {num_str(p)}; × {m} = {num_str(val)}."
        ds = [(m - val, "That is the number of bulbs expected to be good."),
              (k, "That is the number defective in the sample, not the shipment."),
              (Fraction(k * m, 100), "Divide by the sample size {0}, not by 100.".format(n)),
              (k + m - n, f"This adds {m - n} to the {k}. The rate {num_str(p)} stays the same, so multiply it by {m}.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="simple_probability", explanation=expl,
                       tags=["probability", "expected"], est=80, verify=f"val={num_str(val)}")


def pb_table(rng, d):
    """Probability from a two-way table (data_interpretation)."""
    rcat = rng.choice([("Freshmen", "Sophomores"), ("Morning", "Afternoon"), ("Online", "In store"), ("Adults", "Children")])
    ccat = rng.choice([("Yes", "No"), ("Passed", "Failed"), ("Prefers tea", "Prefers coffee"), ("Member", "Non-member")])
    a, b, c, e = (rng.randint(5, 45) for _ in range(4))
    total = a + b + c + e
    rows = [[rcat[0], a, b, a + b], [rcat[1], c, e, c + e], ["Total", a + c, b + e, total]]
    stim = _table("Survey results", ["", ccat[0], ccat[1], "Total"], rows)
    if d == "easy":
        val = Fraction(a + b, total)
        prompt = f"The table summarizes {total} responses. If one response is chosen at random, what is the probability that it is from the {rcat[0]} group?"
        expl = f"The {rcat[0]} row totals {a + b} of {total}: {num_str(val)}."
        ds = [(Fraction(a, total), f"That uses only one cell ({a}), not the whole row."),
              (Fraction(c + e, total), f"That is the probability of the {rcat[1]} row."),
              (Fraction(a + b, c + e), "Divide by the grand total, not by the other row."),
              (Fraction(a + c, total), f"That is the probability of the {ccat[0]} column.")]
    elif d == "medium":
        val = Fraction(a, total)
        prompt = f"The table summarizes {total} responses. If one response is selected at random, what is the probability that it is from the {rcat[0]} group and in the {ccat[0]} category?"
        expl = f"The single cell holds {a} of the {total} responses: {num_str(val)}."
        ds = [(Fraction(a, a + b), "This conditions on the row instead of using the grand total."),
              (Fraction(a, a + c), "This conditions on the column instead of the grand total."),
              (Fraction(a + b, total), "That is the whole row, not the single cell."),
              (Fraction(a + b + c, total), "'And' means the single cell, not the union.")]
    else:
        val = Fraction(a, a + c)
        prompt = f"The table summarizes {total} responses. If a response in the {ccat[0]} category is selected at random, what is the probability that it is from the {rcat[0]} group?"
        expl = f"Restrict to the {ccat[0]} column ({a + c} responses); {a} are {rcat[0]}: {num_str(val)}."
        ds = [(Fraction(a, total), "Condition on the column total, not the grand total."),
              (Fraction(a, a + b), "Condition on the column, not the row."),
              (Fraction(c, a + c), f"That is the probability of the {rcat[1]} group within the column."),
              (Fraction(a + c, total), "That is the probability of the column itself.")]
    return _numeric_mc(rng, prompt, val, _chances(ds), subskill="two_way_tables", explanation=expl,
                       qtype="data_interpretation", tags=["probability", "table"], est=90,
                       stimulus=stim, verify=f"P={num_str(val)}")


def pb_gridin(rng, d):
    """Grid-in probability (as a fraction or decimal)."""
    colors, counts, thing, bag = _bag(rng)
    total = sum(counts.values())
    if d == "easy":
        c = rng.choice(colors)
        val = Fraction(counts[c], total)
        prompt = f"{bag} If one of the {thing} is chosen at random, what is the probability that it is {c}?"
        expl = f"{counts[c]}/{total} = {num_str(val)}."
    elif d == "medium":
        c = rng.choice(colors)
        val = Fraction(total - counts[c], total)
        prompt = f"{bag} If one of the {thing} is chosen at random, what is the probability that it is not {c}?"
        expl = f"1 − {counts[c]}/{total} = {num_str(val)}."
    else:
        pct = rng.choice([4, 5, 8, 10, 12, 15, 16, 20, 24, 25, 30, 35, 40, 45, 60])
        n = rng.choice([40, 60, 80, 100, 120, 150, 200, 240, 250, 300, 400, 500])
        val = n * pct // 100
        if val * 100 != n * pct:
            n = 100 * rng.randint(1, 8)
            val = n * pct // 100
        prompt = f"The probability that a randomly selected customer uses a coupon is {pct}%. Of {n} customers, how many are expected to use a coupon?"
        expl = f"{pct}/100 × {n} = {val}."
    return _spr_num(prompt, val, subskill="simple_probability", explanation=expl,
                    tags=["probability", "grid-in"], est=80, verify=f"val={num_str(val)}")


pb_gridin.sat_only = True


# --------------------------------------------------------------------------- #
# area_volume
# --------------------------------------------------------------------------- #
def _rect_fig(w, h, caption="Rectangle"):
    return {"type": "figure", "figure": {"kind": "rect", "caption": caption,
                                         "labels": {"w": str(w), "h": str(h)}}}


def av_rect_tri(rng, d):
    """Area of a rectangle (easy) / triangle (medium) / trapezoid or parallelogram (hard)."""
    b, h = rng.sample(range(3, 21), 2)
    if d == "easy":
        val = b * h
        prompt = rng.choice([f"The rectangle shown has a width of {b} and a height of {h}. What is its area?",
                             f"A rectangular garden is {b} meters by {h} meters. What is its area, in square meters?"])
        expl = f"Area of a rectangle = width × height = {b} × {h} = {val}."
        fig = _rect_fig(b, h)
        ds = [(2 * (b + h), "This is the perimeter, not the area."),
              (Fraction(b * h, 2), "Halving applies to triangles, not rectangles."),
              (b + h, "This adds the sides instead of multiplying."),
              (b * b, f"That is the area of a square with side {b}.")]
        sub = "area"
    elif d == "medium":
        if b % 2 and h % 2:
            b += 1
        val = b * h // 2
        prompt = rng.choice([f"The right triangle shown has legs of length {b} and {h}. What is its area?",
                             f"A triangular sail has a base of {b} feet and a height of {h} feet. What is its area, in square feet?"])
        expl = f"Area of a triangle = ½ × base × height = ½ × {b} × {h} = {val}."
        fig = _tri_fig(b, h, "", caption="Triangle")
        ds = [(b * h, "You forgot the factor of ½."),
              (b + h, "This adds the dimensions instead of using the area formula."),
              (Fraction(b + h, 2), "This is half the sum of the two lengths; take half their product."),
              (Fraction(b * h, 4), "This multiplies by ½ twice.")]
        sub = "area"
    else:
        kind = rng.choice(["trapezoid", "parallelogram"])
        if kind == "trapezoid":
            b2 = b + rng.randint(2, 10)
            if (b + b2) % 2:
                b2 += 1
            val = (b + b2) * h // 2
            prompt = f"A trapezoid has parallel sides of length {b} and {b2} and a height of {h}. What is its area?"
            expl = f"Area = ½(b₁ + b₂)h = ½({b} + {b2})·{h} = {val}."
            ds = [((b + b2) * h, "Average the two bases (multiply by ½)."),
                  (b * h, f"That uses only the shorter parallel side, {b}."),
                  (b2 * h, f"That uses only the longer parallel side, {b2}."),
                  (Fraction(b * b2 * h, 2), "Add the bases; don't multiply them.")]
        else:
            s = rng.randint(h + 1, h + 9)
            val = b * h
            prompt = (f"A parallelogram has a base of {b}, a slanted side of length {s}, and a "
                      f"height of {h} measured perpendicular to the base. What is its area?")
            expl = f"Area of a parallelogram = base × height = {b} × {h} = {val} (the slanted side is not used)."
            ds = [(b * s, "Use the perpendicular height, not the slanted side."),
                  (Fraction(b * h, 2), "The ½ is for triangles."),
                  (2 * (b + s), "That is the perimeter."),
                  (h * s, f"This leaves out the base, {b}, which goes with the height.")]
        fig = None
        sub = "area"
    return _numeric_mc(rng, prompt, val, ds, subskill=sub, explanation=expl,
                       tags=["geometry", "area"], est=70 if d != "hard" else 85,
                       verify=f"area={val}", stimulus=fig)


def av_perimeter(rng, d):
    """Perimeter / side from area / dimension from perimeter."""
    if d == "easy":
        h, w = sorted(rng.sample(range(3, 26), 2))      # a length is longer than a width
        val = 2 * (w + h)
        prompt = rng.choice([f"A rectangle has a length of {w} and a width of {h}. What is its perimeter?",
                             f"The rectangle shown has width {w} and height {h}. What is the perimeter of the rectangle?"])
        expl = f"Perimeter = 2(length + width) = 2({w} + {h}) = {val}."
        ds = [(w * h, "That is the area, not the perimeter."),
              (w + h, "That is only two of the four sides."),
              (2 * w + h, f"This leaves out one of the sides of length {h}."),
              (w + 2 * h, f"This leaves out one of the sides of length {w}.")]
        fig = _rect_fig(w, h)
    elif d == "medium":
        s = rng.randint(3, 60)
        if rng.random() < 0.5:
            prompt = f"A square has an area of {s * s} square inches. What is its perimeter, in inches?"
            val = 4 * s
            expl = f"Side = √{s * s} = {s}; perimeter = 4 × {s} = {val}."
            ds = [(s, "That is the side length, not the perimeter."),
                  (2 * s, "That is only two of the four equal sides."),
                  (s * s, "That is the area again."),
                  (4 * s * s, "Take the square root first.")]
        else:
            prompt = f"A square has a perimeter of {4 * s} centimeters. What is its area, in square centimeters?"
            val = s * s
            expl = f"Side = {4 * s} ÷ 4 = {s}; area = {s}² = {val}."
            ds = [(s, "That is the side length, not the area."),
                  (4 * s * 4 * s, "Divide the perimeter by 4 before squaring."),
                  (2 * s * s, "Area of a square is side², not 2·side²."),
                  (4 * s, "That is the perimeter again.")]
        fig = None
    else:
        w = rng.randint(3, 15)
        k = rng.randint(2, 4)
        h = k * w + rng.randint(0, 5)
        P = 2 * (w + h)
        prompt = (f"The length of a rectangle is {h - k * w} more than {k} times its width. If the "
                  f"perimeter of the rectangle is {P}, what is its width?") if h - k * w else \
                 (f"The length of a rectangle is {k} times its width. If the perimeter of the rectangle is {P}, what is its area?")
        if h - k * w:
            val = w
            expl = f"Let width = w, length = {k}w + {h - k * w}. 2(w + {k}w + {h - k * w}) = {P} → {2 * (k + 1)}w = {P - 2 * (h - k * w)} → w = {w}."
            ds = [(h, "That is the length, not the width."),
                  (w * h, "That is the area."),
                  (Fraction(P, 2 * (k + 1)), f"Subtract 2·{h - k * w} from the perimeter before dividing by {2 * (k + 1)}."),
                  (Fraction(P, 4), "That would be the side of a square; the sides here are not equal.")]
        else:
            val = w * h
            expl = f"2(w + {k}w) = {P} → {2 * (k + 1)}w = {P} → w = {w}, length = {h}; area = {w}·{h} = {val}."
            ds = [(w, "That is the width, not the area."),
                  (h, "That is the length, not the area."),
                  (Fraction(P * P, 16), "That is the area of a square with this perimeter; the sides here are not equal."),
                  (w * w, "That is the area of a square whose side is the width.")]
        fig = None
    return _numeric_mc(rng, prompt, val, ds, subskill="area", explanation=expl,
                       tags=["geometry", "perimeter"], est=70 if d == "easy" else 90,
                       verify=f"val={val}", stimulus=fig)


def av_volume(rng, d):
    """Volume of a box (medium) / cylinder (hard); easy: cube."""
    if d == "easy":
        s = rng.randint(2, 40)
        val = s ** 3
        prompt = rng.choice([f"A cube has edges of length {s}. What is its volume?",
                             f"The box shown is a cube with edge length {s}. What is the volume of the cube?",
                             f"A storage cube measures {s} inches on each edge. What is its volume, in cubic inches?"])
        expl = f"Volume of a cube = edge³ = {s}³ = {val}."
        fig = {"type": "figure", "figure": {"kind": "box", "caption": "Cube",
               "labels": {"l": str(s), "w": str(s), "h": str(s)}}}
        ds = [(6 * s * s, "That is the surface area."),
              (s * s, "That is the area of one face."),
              (3 * s, "Multiply the three edges; don't add."),
              (12 * s, "That is the total length of the 12 edges.")]
    elif d == "medium":
        l, w, h = rng.randint(2, 12), rng.randint(2, 12), rng.randint(2, 12)
        val = l * w * h
        prompt = rng.choice([f"The rectangular box shown has length {l}, width {w}, and height {h}. What is its volume?",
                             f"A shipping crate is {l} feet long, {w} feet wide, and {h} feet tall. What is its volume, in cubic feet?"])
        expl = f"Volume = length × width × height = {l} × {w} × {h} = {val}."
        fig = {"type": "figure", "figure": {"kind": "box", "caption": "Rectangular box",
               "labels": {"l": str(l), "w": str(w), "h": str(h)}}}
        ds = [(2 * (l * w + l * h + w * h), "This is the surface area, not the volume."),
              (l + w + h, "This adds the dimensions instead of multiplying."),
              (l * w, "This is only the area of the base."),
              (l * (w + h), "Multiply all three dimensions; this adds the width and the height.")]
    else:
        r, h = rng.randint(2, 9), rng.randint(3, 15)
        coef = r * r * h
        val = f"{coef}π"
        prompt = rng.choice([f"The cylinder shown has radius {r} and height {h}. What is its volume, in terms of π?",
                             f"A cylindrical tank has a radius of {r} meters and a height of {h} meters. What is its volume, in cubic meters, in terms of π?"])
        expl = f"Volume = πr²h = π·{r}²·{h} = {coef}π."
        fig = {"type": "figure", "figure": {"kind": "cylinder", "caption": "Cylinder",
               "labels": {"r": str(r), "h": str(h)}}}
        ds = _pi_distractors(coef, [
            (2 * r * h, "This is the area of the curved side, 2πrh, not the volume."),
            (r * r, "This is the base area; multiply by the height too."),
            (r * h, "The radius must be squared: the volume is πr²h."),
            (4 * r * r * h, f"This uses the diameter, {2 * r}, in place of the radius.")])
        return _numeric_mc(rng, prompt, val, ds, subskill="volume", explanation=expl,
                           tags=["geometry", "volume"], fmt=str, est=90, verify=val, stimulus=fig)
    return _numeric_mc(rng, prompt, val, ds, subskill="volume", explanation=expl,
                       tags=["geometry", "volume"], est=75, verify=f"V={val}", stimulus=fig)


def av_composite(rng, d):
    """Composite / scaled figures and surface area."""
    if d == "easy":
        w, h = rng.randint(6, 20), rng.randint(6, 20)
        s = rng.randint(2, min(w, h) - 2)
        val = w * h - s * s
        prompt = (f"A rectangular sheet of paper {w} inches by {h} inches has a square of side "
                  f"{s} inches cut out of one corner. What is the area, in square inches, of the "
                  f"remaining paper?")
        expl = f"Rectangle area {w}×{h} = {w * h}; minus the square {s}² = {s * s}: {val}."
        ds = [(w * h, "Subtract the cut-out square."),
              (w * h - s, f"The square cut out has an area of {s * s} square inches, not {s}."),
              (w * h - 4 * s, "Subtract the square's area, not its perimeter."),
              ((w - s) * (h - s), "Only one corner square is removed, not a strip on two sides.")]
    elif d == "medium":
        l, w, h = rng.randint(2, 10), rng.randint(2, 10), rng.randint(2, 10)
        val = 2 * (l * w + l * h + w * h)
        prompt = f"A closed rectangular box has dimensions {l} by {w} by {h}. What is its total surface area?"
        expl = f"Surface area = 2(lw + lh + wh) = 2({l * w} + {l * h} + {w * h}) = {val}."
        ds = [(l * w * h, "That is the volume."),
              (l * w + l * h + w * h, "Each pair of faces appears twice."),
              (4 * (l + w + h), "That is the total edge length."),
              (2 * (l * w + l * h), "Include the {0}×{1} faces too.".format(w, h))]
    else:
        k = rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 20])
        kind = rng.choice(["area", "volume"])
        shape = rng.choice(["square", "circle", "triangle"]) if kind == "area" else rng.choice(["cube", "sphere", "cylinder"])
        if kind == "area":
            val = k * k
            prompt = (f"The side lengths of a {shape} are each multiplied by {k}. The area of the "
                      f"new {shape} is how many times the area of the original?") if shape != "circle" else \
                     f"The radius of a circle is multiplied by {k}. The area of the new circle is how many times the area of the original?"
            expl = f"Area depends on the square of the lengths, so it scales by {k}² = {val}."
            ds = [(k, f"Lengths grow {k} times. An area has two dimensions, so it grows {k}·{k} times."),
                  (2 * k, f"This doubles {k}. The factor for the area is {k} squared."),
                  (k ** 3, "The cube applies to a volume, not to an area."),
                  (Fraction(1, k * k), "This compares the original with the new figure; the question asks the reverse.")]
        else:
            val = k ** 3
            prompt = (f"Every dimension of a {shape} is multiplied by {k}. The volume of the new "
                      f"{shape} is how many times the volume of the original?")
            expl = f"Volume depends on the cube of the lengths, so it scales by {k}³ = {val}."
            ds = [(k * k, "The square applies to an area; a volume has three dimensions."),
                  (k, f"Lengths grow {k} times. A volume has three dimensions, so it grows {k}·{k}·{k} times."),
                  (3 * k, f"This triples {k}. The factor for the volume is {k} cubed."),
                  (Fraction(1, k ** 3), "This compares the original with the new solid; the question asks the reverse.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="area" if d != "medium" else "volume",
                       explanation=expl, tags=["geometry", "composite"], est=85, verify=f"val={val}")


def av_gridin(rng, d):
    """Grid-in area/volume."""
    if d == "easy":
        b, h = rng.randint(3, 25), rng.randint(3, 25)
        prompt = f"A rectangle has a length of {b} and a width of {h}. What is its area?"
        val = b * h
        expl = f"{b} × {h} = {val}."
    elif d == "medium":
        b, h = rng.randint(3, 25), rng.randint(3, 25)
        if b % 2 and h % 2:
            h += 1
        prompt = f"A triangle has a base of {b} and a height of {h}. What is its area?"
        val = b * h // 2
        expl = f"½ × {b} × {h} = {val}."
    else:
        l, w, h = rng.randint(2, 12), rng.randint(2, 12), rng.randint(2, 12)
        prompt = (f"A rectangular box has a volume of {l * w * h} cubic inches. Its length is {l} inches and its width is {w} inches. "
                  f"What is its height, in inches?")
        val = h
        expl = f"The volume is length × width × height, so the height is {l * w * h} ÷ ({l} × {w}) = {l * w * h} ÷ {l * w} = {val}."
    return _spr_num(prompt, val, subskill="area", explanation=expl,
                    tags=["geometry", "grid-in"], est=70, verify=f"val={val}")


av_gridin.sat_only = True


# --------------------------------------------------------------------------- #
# circles
# --------------------------------------------------------------------------- #
def _circ_fig(r=None, d=None, sector=None, caption="Circle"):
    labels = {}
    if r is not None:
        labels["r"] = str(r)
    if d is not None:
        labels["d"] = str(d)
    fig = {"kind": "circle", "caption": caption, "labels": labels}
    if sector:
        fig["sector"] = sector
        labels["angle"] = f"{sector}°"
    return {"type": "figure", "figure": fig}


def ci_basic(rng, d):
    """Diameter/circumference (easy), area (medium), from diameter (hard)."""
    r = rng.randint(2, 60)
    if d == "easy":
        if rng.random() < 0.5:
            val = 2 * r
            prompt = rng.choice([f"The circle shown has radius {r}. What is its diameter?",
                                 f"A circular pond has a radius of {r} feet. What is the diameter of the pond, in feet?"])
            expl = f"Diameter = 2 × radius = 2 × {r} = {val}."
            ds = [(Fraction(r, 2), "This halves the radius; the diameter is twice the radius."),
                  (r * r, "This squares the radius; the diameter is twice the radius."),
                  (4 * r, "This doubles the radius twice."),
                  (r + 2, "Multiply by 2; don't add.")]
            return _numeric_mc(rng, prompt, val, ds, subskill="circumference_area", explanation=expl,
                               tags=["geometry", "circle"], est=55, verify=f"d={val}", stimulus=_circ_fig(r))
        val = f"{2 * r}π"
        prompt = rng.choice([f"The circle shown has radius {r}. What is its circumference, in terms of π?",
                             f"What is the circumference of a circle with radius {r}, in terms of π?"])
        expl = f"Circumference = 2πr = 2π·{r} = {2 * r}π."
        ds = _pi_distractors(2 * r, [(r * r, "This is the area, not the circumference."),
                                     (r, "Circumference is 2πr, so include the factor of 2."),
                                     (4 * r, f"This puts the diameter, {2 * r}, in place of the radius in 2πr."),
                                     (r * r * 2, "Circumference uses r, not r².")])
        return _numeric_mc(rng, prompt, val, ds, subskill="circumference_area", explanation=expl,
                           tags=["geometry", "circle"], fmt=str, est=65, verify=val, stimulus=_circ_fig(r))
    if d == "medium":
        val = f"{r * r}π"
        prompt = rng.choice([f"The circle shown has radius {r}. What is its area, in terms of π?",
                             f"A circular garden has a radius of {r} feet. What is its area, in square feet, in terms of π?"])
        expl = f"Area = πr² = π·{r}² = {r * r}π."
        ds = _pi_distractors(r * r, [(2 * r, "This is the circumference, not the area."),
                                     (r, "Area uses r², not r."),
                                     (r * r * r, "Area uses r², not r³."),
                                     (4 * r * r, "Use the radius, not the diameter.")])
        return _numeric_mc(rng, prompt, val, ds, subskill="circumference_area", explanation=expl,
                           tags=["geometry", "circle"], fmt=str, est=75, verify=val, stimulus=_circ_fig(r))
    # hard: half a circle, from its diameter
    dia = 2 * r
    what = rng.choice(["window", "table top", "flower bed", "rug", "stage"])
    if rng.random() < 0.5:
        half = Fraction(r * r, 2)
        val = _t(half, "π")
        prompt = f"A {what} has the shape of a semicircle with a diameter of {dia} feet. What is its area, in square feet, in terms of π?"
        expl = f"The radius is {dia}/2 = {r}. A whole circle would have an area of π·{r}² = {r * r}π, and half of that is {val}."
        ds = _pi_distractors(half, [(Fraction(r * r), "This is the area of the whole circle."),
                                    (Fraction(dia * dia, 2), f"This uses the diameter in πr². The radius is {r}."),
                                    (Fraction(r), "This is the length of the curved edge, not the area."),
                                    (Fraction(r * r, 4), "This is a quarter of the circle.")])
        return _numeric_mc(rng, prompt, val, ds, subskill="circumference_area", explanation=expl,
                           tags=["geometry", "circle"], fmt=str, est=85, verify=val)
    val = f"{r}π + {dia}"
    prompt = f"A {what} has the shape of a semicircle with a diameter of {dia} feet. What is its perimeter, in feet, in terms of π?"
    expl = (f"The curved edge is half of the circumference: {dia}π/2 = {r}π. The straight edge is the diameter, {dia}. "
            f"Together they are {val}.")
    ds = [(f"{r}π", "This is only the curved edge. The perimeter includes the straight edge too."),
          (f"{dia}π + {dia}", "This uses the whole circumference; the curved edge is half of it."),
          (f"{r}π + {r}", f"The straight edge is the diameter, {dia}, not the radius."),
          (f"{dia}π", "This is the circumference of the whole circle.")]
    return _text_mc(rng, prompt, val, ds, subskill="circumference_area", explanation=expl,
                    tags=["geometry", "circle"], est=95, verify=val)


def ci_reverse(rng, d):
    """Recover radius/diameter from circumference or area."""
    r = rng.randint(2, 50)
    if d == "easy":
        prompt = rng.choice([f"A circle has a circumference of {2 * r}π. What is its radius?",
                             f"The circumference of a circular pond is {2 * r}π meters. What is the radius of the pond, in meters?",
                             f"If the circumference of a circle is {2 * r}π, what is the length of its radius?"])
        val = r
        expl = f"C = 2πr, so r = {2 * r}π/(2π) = {r}."
        ds = [(2 * r, "That is the diameter; divide by 2."),
              (4 * r, "Divide by 2π, not multiply."),
              (r * r, f"That is the number in the area, {r * r}π, not the radius."),
              (Fraction(r, 2), "This divides by 4π; the circumference is 2πr.")]
    elif d == "medium":
        prompt = rng.choice([f"A circle has an area of {r * r}π. What is its diameter?",
                             f"The area of a circle is {r * r}π square units. What is the length of its diameter?"])
        val = 2 * r
        expl = f"A = πr² = {r * r}π gives r = {r}; the diameter is 2r = {val}."
        ds = [(r, "That is the radius; the diameter is twice it."),
              (r * r, "Take the square root of {0}.".format(r * r)),
              (2 * r * r, f"This doubles {r * r}. Find the radius, {r}, first and then double it."),
              (4 * r, "Diameter is 2r.")]
    else:
        prompt = rng.choice([f"A circle has an area of {r * r}π. What is its circumference, in terms of π?",
                             f"The circumference of a circle is {2 * r}π. What is its area, in terms of π?"])
        if prompt.startswith("A circle has an area"):
            val = f"{2 * r}π"
            expl = f"πr² = {r * r}π → r = {r}; circumference = 2π·{r} = {2 * r}π."
            ds = _pi_distractors(2 * r, [(r * r, "That is the area again."), (r, "Circumference is 2πr."),
                                         (4 * r, "Circumference is 2πr, not 4πr."), (r * r * 2, "Find r = √{0} first.".format(r * r))])
        else:
            val = f"{r * r}π"
            expl = f"2πr = {2 * r}π → r = {r}; area = π·{r}² = {r * r}π."
            ds = _pi_distractors(r * r, [(2 * r, "That is the circumference again."), (4 * r * r, "Use r, not the diameter, in πr²."),
                                         (r, "Area uses r²."), (2 * r * 2 * r, "r = {0}, not {1}.".format(r, 2 * r))])
        return _numeric_mc(rng, prompt, val, ds, subskill="circumference_area", explanation=expl,
                           tags=["geometry", "circle"], fmt=str, est=85, verify=val)
    return _numeric_mc(rng, prompt, val, ds, subskill="circumference_area", explanation=expl,
                       tags=["geometry", "circle"], est=70, verify=f"val={val}")


def ci_arc_sector(rng, d):
    """Arc length / sector area / central angle."""
    k = rng.choice([2, 3, 4, 5, 6, 8, 9, 10, 12, 15, 18, 20])
    m = rng.choice([1, 2, 3, 4, 5, 6])
    r = k * m
    theta = 360 // k
    fig = _circ_fig(r, sector=theta)
    if d == "medium":
        val = f"{2 * m}π"
        prompt = rng.choice([f"In the circle shown, the radius is {r} and the central angle of the highlighted arc is {theta}°. What is the length of the arc, in terms of π?",
                             f"A circle has radius {r}. What is the length of an arc with a central angle of {theta}°, in terms of π?"])
        expl = f"Arc length = (θ/360)·2πr = ({theta}/360)·2π·{r} = {2 * m}π."
        ds = _pi_distractors(2 * m, [(2 * r, "This is the whole circumference, not the arc."),
                                     (k * m * m, "That's the sector area, not the arc length."),
                                     (m, "Use 2πr (not πr) before taking the fraction."),
                                     (2 * m * k, "Multiply by the fraction θ/360; don't ignore it.")])
    elif d == "hard":
        val = _t(k * m * m, "π")
        prompt = rng.choice([f"In the circle shown, the radius is {r} and the shaded sector has a central angle of {theta}°. What is the area of the sector, in terms of π?",
                             f"A circle has radius {r}. What is the area of a sector with central angle {theta}°, in terms of π?"])
        expl = f"Sector area = (θ/360)·πr² = ({theta}/360)·π·{r}² = {k * m * m}π."
        ds = _pi_distractors(k * m * m, [(r * r, "This is the whole circle's area, not the sector."),
                                         (2 * m, "That's the arc length, not the sector area."),
                                         (k * m, "Use πr² (not πr) before taking the fraction."),
                                         (k * k * m * m, "The fraction is θ/360 = 1/{0}.".format(k))])
    else:
        k = rng.choice([2, 3, 4, 5, 6, 8, 9, 10, 12, 15, 18, 20, 24, 30, 36, 40, 45])
        theta = 360 // k
        val = theta
        prompt = rng.choice([
            f"A sector of a circle has an area equal to 1/{k} of the area of the whole circle. What is the measure, in degrees, of the sector's central angle?",
            f"An arc of a circle has a length equal to 1/{k} of the circle's circumference. What is the measure, in degrees, of the arc's central angle?",
            f"A pie chart is divided into {k} equal sectors. What is the central angle, in degrees, of one sector?"])
        expl = f"The central angle is the same fraction of 360°: 360/{k} = {theta}°."
        ds = [(k, "That is the fraction's denominator, not an angle."),
              (Fraction(180, k), "The whole circle is 360°, not 180°."),
              (360 - theta, "That is the angle of the rest of the circle."),
              (theta * 2, f"This is 720 divided by {k}; a circle has 360°.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="arc_sector", explanation=expl,
                           tags=["geometry", "circle", "sector"], est=75, verify=f"angle={theta}")
    return _numeric_mc(rng, prompt, val, ds, subskill="arc_sector", explanation=expl,
                       tags=["geometry", "circle", "sector"], fmt=str, est=95, verify=val, stimulus=fig)


def ci_equation(rng, d):
    """Equation of a circle in the xy-plane (text options)."""
    h = rng.choice([v for v in range(-9, 10) if v != 0])
    k = rng.choice([v for v in range(-9, 10) if v != 0])
    r = rng.randint(2, 12)
    eq = f"(x {_pm(-h)})² + (y {_pm(-k)})² = {r * r}"
    if d == "medium":
        which = rng.choice(["center", "radius"])
        if which == "center":
            prompt = f"The equation {eq} represents a circle in the xy-plane. What are the coordinates of the center of the circle?"
            correct = f"({_m(h)}, {_m(k)})"
            ds = [(f"({_m(-h)}, {_m(-k)})", f"x {_pm(-h)} is 0 at x = {_m(h)}, and y {_pm(-k)} is 0 at y = {_m(k)}."),
                  (f"({_m(k)}, {_m(h)})", "The x-coordinate comes from the x-term."),
                  (f"({_m(h)}, {_m(-k)})", f"y {_pm(-k)} is 0 at y = {_m(k)}, not at y = {_m(-k)}."),
                  (f"({_m(-h)}, {_m(k)})", f"x {_pm(-h)} is 0 at x = {_m(h)}, not at x = {_m(-h)}.")]
            expl = f"The standard form (x − h)² + (y − k)² = r² has center (h, k) = ({_m(h)}, {_m(k)})."
            return _text_mc(rng, prompt, correct, ds, subskill="circumference_area", explanation=expl,
                            tags=["geometry", "circle", "equation"], est=80, verify=f"center ({h},{k})")
        prompt = f"The equation {eq} represents a circle in the xy-plane. What is the radius of the circle?"
        val = r
        expl = f"The right side is r² = {r * r}, so r = {r}."
        ds = [(r * r, "That is r²; take the square root."),
              (2 * r, "That is the diameter."),
              (Fraction(r * r, 2), "Take the square root, don't halve."),
              (abs(h), "This comes from a coordinate of the center, not from the radius.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="circumference_area", explanation=expl,
                           tags=["geometry", "circle", "equation"], est=75, verify=f"r={r}")
    # hard: write the equation / complete the square
    if rng.random() < 0.5:
        prompt = f"Which equation represents the circle in the xy-plane with center ({_m(h)}, {_m(k)}) and radius {r}?"
        correct = eq
        ds = [(f"(x {_pm(h)})² + (y {_pm(k)})² = {r * r}", "The signs inside the parentheses are opposite to the center's coordinates."),
              (f"(x {_pm(-h)})² + (y {_pm(-k)})² = {r}", "The right side is r², not r."),
              (f"(x {_pm(-k)})² + (y {_pm(-h)})² = {r * r}", "The x-term uses the x-coordinate of the center."),
              (f"(x {_pm(h)})² + (y {_pm(k)})² = {r}", "Both the signs and the radius are wrong.")]
        expl = f"Standard form: (x − h)² + (y − k)² = r² with h = {_m(h)}, k = {_m(k)}, r² = {r * r}."
        return _text_mc(rng, prompt, correct, ds, subskill="circumference_area", explanation=expl,
                        tags=["geometry", "circle", "equation"], est=85, verify=eq)
    # expanded form -> radius
    c = h * h + k * k - r * r
    expanded = f"x² + y² {_pm(-2 * h)}x {_pm(-2 * k)}y {_pm(c)} = 0".replace(" + 0 = 0", " = 0")
    prompt = f"The equation {expanded} represents a circle in the xy-plane. What is the radius of the circle?"
    val = r
    expl = (f"Complete the square: (x {_pm(-h)})² + (y {_pm(-k)})² = {h * h} + {k * k} − {_br(c)} = {r * r}, "
            f"so r = {r}.")
    ds = [(r * r, "That is r²; take the square root."),
          (2 * r, "That is the diameter."),
          (abs(c), "This is the constant in the equation as given; complete the squares first.") if c else
          (h * h + k * k, "This is what is added to both sides, which here equals r², not r."),
          (abs(h) + abs(k), "This adds the coordinates of the center.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="circumference_area", explanation=expl,
                       tags=["geometry", "circle", "equation"], est=110, qtype="multi_step_math",
                       verify=f"r={r}")


# --------------------------------------------------------------------------- #
# right_triangles
# --------------------------------------------------------------------------- #
def rt_pythagorean(rng, d):
    """Hypotenuse (easy), missing leg (medium), word/diagonal (hard)."""
    a, b, c = _pyth_triple(rng)
    if rng.random() < 0.5:
        a, b = b, a
    if d == "easy":
        prompt = rng.choice([f"The right triangle shown has legs of length {a} and {b}. What is the length of the hypotenuse?",
                             f"A right triangle has legs of length {a} and {b}. What is the length of its hypotenuse?"])
        val = c
        expl = f"c² = {a}² + {b}² = {a * a} + {b * b} = {c * c}, so c = {c}."
        ds = [(a + b, "You added the legs instead of using a² + b² = c²."),
              (a * b, "This multiplies the legs; use the Pythagorean theorem."),
              (c * c, "That is the square of the hypotenuse; take the square root."),
              (2 * (a + b), "That is the perimeter of a rectangle with these sides.")]
        fig = _tri_fig(a, b, "?")
    elif d == "medium":
        prompt = rng.choice([f"The right triangle shown has one leg of length {a} and a hypotenuse of length {c}. What is the length of the other leg?",
                             f"In a right triangle, the hypotenuse has length {c} and one leg has length {a}. What is the length of the other leg?"])
        val = b
        expl = f"leg = √(c² − a²) = √({c * c} − {a * a}) = √{b * b} = {b}."
        ds = [(c - a, "Subtracting the lengths is not the Pythagorean theorem."),
              (c + a, "This adds the two sides; subtract their squares, then take the square root."),
              (b * b, "That is the square of the other leg; take the square root."),
              (c, "That is the hypotenuse, which is longer than either leg.")]
        fig = _tri_fig(a, "?", c)
    else:
        # two steps: find the third side, then use it
        kind = rng.choice(["shortcut", "round", "slide", "rectangle", "rectangle"])
        if kind == "shortcut":
            place = rng.choice(["park", "field", "parking lot"])
            prompt = (f"A rectangular {place} is {max(a, b)} meters long and {min(a, b)} meters wide. How many meters shorter is it to walk "
                      f"straight from one corner to the opposite corner than to walk along two sides?")
            val = a + b - c
            expl = f"Along two sides the walk is {max(a, b)} + {min(a, b)} = {a + b} meters. The diagonal is √({a * a} + {b * b}) = √{c * c} = {c} meters, so it is {a + b} − {c} = {val} meters shorter."
            ds = [(c, "That is the length of the diagonal, not the difference."), (a + b, "That is the walk along two sides."),
                  (abs(a - b), "That is how much longer one side is than the other."), (2 * (a + b) - c, "This uses all four sides instead of two.")]
        elif kind == "round":
            prompt = f"A boat sails {a} miles due east, then {b} miles due north, and then straight back to its starting point. How many miles does it sail in all?"
            val = a + b + c
            expl = f"The way back is the hypotenuse: √({a * a} + {b * b}) = √{c * c} = {c} miles. In all the boat sails {a} + {b} + {c} = {val} miles."
            ds = [(c, "That is only the way back."), (a + b, "This leaves out the way back."), (2 * (a + b), "The straight way back is shorter than the way out."),
                  (Fraction(a * b, 2), "That is the area of the triangle, in square miles.")]
        elif kind == "slide":
            c, a, b, a2, b2 = rng.choice([(25, 7, 24, 15, 20), (25, 15, 20, 20, 15), (25, 7, 24, 20, 15), (50, 14, 48, 30, 40), (50, 30, 40, 40, 30), (50, 14, 48, 40, 30),
                                          (65, 16, 63, 25, 60), (65, 25, 60, 33, 56), (65, 33, 56, 39, 52), (65, 16, 63, 39, 52), (65, 39, 52, 52, 39), (65, 25, 60, 52, 39)])
            prompt = (f"A straight {c}-foot pole leans against a wall with its foot {a} feet from the wall. The foot is then pulled out until it is {a2} feet from the wall. "
                      f"By how many feet does the top of the pole slide down the wall?")
            val = b - b2
            expl = f"At first the top is √({c}² − {a}²) = {b} feet up. Afterward it is √({c}² − {a2}²) = {b2} feet up. It slides down {b} − {b2} = {val} feet."
            ds = [(a2 - a, "That is how far the foot moves. The top does not move the same distance."), (b2, "That is the height of the top afterward."),
                  (b, "That is the height of the top at first."), (c - b2, "This compares the new height with the length of the pole, not with the old height.")]
        else:
            ask = rng.choice(["perimeter", "area"])
            prompt = f"A rectangle has a diagonal of length {c} and one side of length {a}. What is the {ask} of the rectangle?"
            val = 2 * (a + b) if ask == "perimeter" else a * b
            expl = f"The diagonal and two sides form a right triangle, so the other side is √({c * c} − {a * a}) = √{b * b} = {b}. The {ask} is " + (
                f"2({a} + {b}) = {val}." if ask == "perimeter" else f"{a} × {b} = {val}.")
            ds = [(a * b, "That is the area.") if ask == "perimeter" else (2 * (a + b), "That is the perimeter."),
                  (2 * (a + c), f"This uses the diagonal, {c}, as a side.") if ask == "perimeter" else (a * c, f"This uses the diagonal, {c}, as a side."),
                  (a + b + c, "That is the perimeter of one of the two triangles.") if ask == "perimeter" else (Fraction(a * b, 2), "That is the area of one of the two triangles."),
                  (b, "That is the length of the other side.")]
        fig = None
    return _numeric_mc(rng, prompt, val, ds, subskill="pythagorean", explanation=expl,
                       tags=["geometry", "right-triangle"], est=80 if d != "hard" else 95,
                       verify=f"sides {a},{b},{c}", stimulus=fig)


def rt_special(rng, d):
    """Special right triangles: 45-45-90 and 30-60-90."""
    n = rng.randint(2, 15)
    if d == "medium":
        kind = rng.choice(["45_hyp", "30_hyp"])
        if kind == "45_hyp":
            val = f"{n}√2"
            prompt = f"The right triangle shown is a 45°-45°-90° triangle with legs of length {n}. What is the length of the hypotenuse?"
            expl = f"In a 45-45-90 triangle the hypotenuse is leg·√2, so it is {n}√2."
            ds = [(f"{2 * n}", "That would be 2·leg; a 45-45-90 hypotenuse is leg·√2."),
                  (f"{n}√3", "√3 is for a 30-60-90 triangle, not 45-45-90."),
                  (f"{n * n}", "Don't square the leg; multiply by √2."),
                  (f"{2 * n}√2", "The factor is √2, not 2√2."),
                  (f"{3 * n}", "The factor is √2, about 1.41, not 3.")]
            fig = _tri_fig(n, n, "?", angle="45°", caption="45°-45°-90° triangle")
        else:
            val = 2 * n
            prompt = f"In the 30°-60°-90° triangle shown, the shorter leg (opposite the 30° angle) has length {n}. What is the length of the hypotenuse?"
            expl = f"In a 30-60-90 triangle the hypotenuse is twice the shorter leg: 2·{n} = {2 * n}."
            ds = [(n * 3, "The hypotenuse is 2·(short leg), not 3·(short leg)."),
                  (n + 2, "Multiply by 2; don't add."),
                  (n * n, "Don't square the leg."),
                  (Fraction(n, 2), "This halves the short leg. The hypotenuse is the longest side.")]
            fig = _tri_fig("?", n, "?", angle="30°", caption="30°-60°-90° triangle")
            return _numeric_mc(rng, prompt, val, ds, subskill="special_triangles", explanation=expl,
                               tags=["geometry", "right-triangle", "special"], est=85,
                               verify=f"hyp={val}", stimulus=fig)
    else:
        kind = rng.choice(["30_long", "45_leg", "30_from_hyp"])
        if kind == "30_long":
            val = f"{n}√3"
            prompt = f"The right triangle shown is a 30°-60°-90° triangle. The shorter leg has length {n}. What is the length of the longer leg?"
            expl = f"In a 30-60-90 triangle the longer leg is (short leg)·√3, so it is {n}√3."
            ds = [(f"{2 * n}", "That is the hypotenuse (2·short leg), not the longer leg."),
                  (f"{n}√2", "√2 is for a 45-45-90 triangle, not 30-60-90."),
                  (f"{3 * n}", "The factor is √3, not 3."),
                  (f"{2 * n}√3", "The longer leg is short·√3, without the 2.")]
            fig = _tri_fig("?", n, str(2 * n), angle="30°", caption="30°-60°-90° triangle")
        elif kind == "45_leg":
            val = f"{n}"
            prompt = f"A 45°-45°-90° triangle has a hypotenuse of length {n}√2. What is the length of each leg?"
            expl = f"Hypotenuse = leg·√2, so leg = {n}√2/√2 = {n}."
            ds = [(f"{n}√2", "That is the hypotenuse; divide by √2."),
                  (f"{2 * n}", "Divide by √2, not multiply."),
                  (num_str(Fraction(n, 2)), "Divide by √2, not by 2."),
                  (f"{n}√3", "√3 belongs to 30-60-90 triangles.")]
            fig = _tri_fig("?", "?", f"{n}√2", angle="45°", caption="45°-45°-90° triangle")
        else:
            val = f"{n}√3"
            prompt = f"In a 30°-60°-90° triangle the hypotenuse has length {2 * n}. What is the length of the longer leg?"
            expl = f"Short leg = hypotenuse/2 = {n}; longer leg = {n}√3."
            ds = [(f"{n}", "That is the shorter leg."),
                  (f"{2 * n}√3", "Halve the hypotenuse first to get the short leg."),
                  (f"{n}√2", "√2 is for 45-45-90 triangles."),
                  (f"{3 * n}", "The factor is √3, not 3.")]
            fig = _tri_fig("?", "?", str(2 * n), angle="30°", caption="30°-60°-90° triangle")
    return _numeric_mc(rng, prompt, val, ds, subskill="special_triangles", explanation=expl,
                       fmt=str, est=95, tags=["geometry", "right-triangle", "special"],
                       verify=val, stimulus=fig)


rt_special.small_space = True


def rt_is_right(rng, d):
    """Which set of side lengths forms a right triangle (text options)."""
    # Easy: small, familiar triples. Hard: larger ones (up to 12-35-37 and
    # 28-45-53), where the squares have to be worked out rather than recalled.
    if d == "hard":
        a, b, c = rng.choice([t for t in sorted({(p * k, q * k, r * k) for p, q, r in
                                                 [(7, 24, 25), (20, 21, 29), (12, 35, 37), (9, 40, 41),
                                                  (28, 45, 53), (8, 15, 17), (11, 60, 61), (33, 56, 65),
                                                  (16, 63, 65), (48, 55, 73)] for k in (1, 2, 3)})
                              if 29 <= t[2] <= 75])
    else:
        a, b, c = _pyth_triple(rng, 30)
    correct = f"{a}, {b}, {c}"
    # each wrong set is another triple with one number changed, so no number repeats from set to set
    others = [t for t in sorted({(p * k, q * k, r * k) for p, q, r in _PRIMITIVE for k in (1, 2, 3, 4)})
              if t[:2] != (a, b) and abs(t[2] - c) <= (24 if d == "hard" else 14)]
    ds = []
    for t in rng.sample(others, 4):
        at = rng.randrange(3)
        x, y, z = sorted(v + rng.choice([-1, 1]) * (k == at) for k, v in enumerate(t))
        if x * x + y * y == z * z:
            z += 1
        ds.append((f"{x}, {y}, {z}", f"{x}² + {y}² = {x * x + y * y}, but {z}² = {z * z}."))
    prompt = "Which of the following sets of side lengths could form a right triangle?"
    expl = f"{a}² + {b}² = {a * a} + {b * b} = {c * c} = {c}², so {correct} satisfies the Pythagorean theorem."
    return _text_mc(rng, prompt, correct, ds, subskill="pythagorean", explanation=expl,
                    tags=["geometry", "right-triangle", "converse"], est=85, verify=f"{a},{b},{c}")


rt_is_right.small_space = True


def rt_area_perimeter(rng, d):
    """Area or perimeter of a right triangle from two sides."""
    a, b, c = _pyth_triple(rng)
    which = rng.choice(["area", "perimeter"])
    if d == "easy":
        prompt = f"A right triangle has legs of length {a} and {b}. What is its {which}?" if which == "area" else \
                 f"A right triangle has legs {a} and {b} and hypotenuse {c}. What is its perimeter?"
        val = a * b // 2 if which == "area" else a + b + c
        if which == "area":
            expl = f"Area = ½ × {a} × {b} = {val}."
            ds = [(a * b, "You forgot the ½."), (a + b + c, "That is the perimeter."), (Fraction(a * c, 2), "The legs are the base and height, not the hypotenuse."), (Fraction(a + b, 2), "Multiply the legs; don't add them.")]
        else:
            expl = f"Perimeter = {a} + {b} + {c} = {val}."
            ds = [(a * b // 2, "That is the area."), (a + b, "Include the hypotenuse."), (val + c, "Count each side once."), (a * b, "Add the sides; don't multiply.")]
        fig = _tri_fig(a, b, c)
    else:
        given = "legs" if rng.random() < 0.5 else "hyp"
        if given == "legs":
            prompt = f"The right triangle shown has legs of length {a} and {b}. What is its perimeter?"
            val = a + b + c
            expl = f"Hypotenuse = √({a}² + {b}²) = {c}; perimeter = {a} + {b} + {c} = {val}."
            ds = [(a + b, "Find and include the hypotenuse."), (a * b // 2, "That is the area."), (2 * (a + b), f"The hypotenuse is √({a}² + {b}²), not {a} + {b}."), (c, "That is only the hypotenuse.")]
            fig = _tri_fig(a, b, "?")
        else:
            prompt = f"The right triangle shown has a hypotenuse of length {c} and one leg of length {a}. What is its area?"
            val = a * b // 2
            expl = f"Other leg = √({c}² − {a}²) = {b}; area = ½ × {a} × {b} = {val}."
            ds = [(Fraction(a * c, 2), "Use the two legs, not the hypotenuse, for base and height."), (a * b, "You forgot the ½."), (a + b + c, "That is the perimeter."),
                  (Fraction((c - a) * a, 2), f"The missing leg is √({c}² − {a}²), not {c} − {a}.")]
            fig = _tri_fig(a, "?", c)
    return _numeric_mc(rng, prompt, val, ds, subskill="pythagorean", explanation=expl,
                       tags=["geometry", "right-triangle"], est=80 if d == "easy" else 95,
                       verify=f"sides {a},{b},{c}", stimulus=fig)


rt_area_perimeter.small_space = True


# --------------------------------------------------------------------------- #
# trigonometry
# --------------------------------------------------------------------------- #
def _trig_setup(rng):
    """Figure with θ at the bottom-right: adjacent = base a, opposite = vertical b."""
    a, b, c = _pyth_triple(rng)
    if rng.random() < 0.5:
        a, b = b, a
    fig = _tri_fig(a, b, c, angle="θ")
    return a, b, c, fig   # adjacent, opposite, hypotenuse


def _low(n, m):
    """The ratio n/m in lowest terms, as an option shows it: _low(20, 25) -> '4/5'."""
    return num_str(Fraction(n, m))


def _worked(n, m):
    """'20/25 = 4/5', or '3/5' when there is nothing to reduce."""
    return f"{n}/{m}" if math.gcd(n, m) == 1 else f"{n}/{m} = {_low(n, m)}"


def tr_ratio(rng, d):
    """Identify sin/cos/tan from a labeled triangle."""
    adj, opp, hyp, fig = _trig_setup(rng)
    ratio = rng.choice(["sin", "cos", "tan"])
    vals = {"sin": (opp, hyp), "cos": (adj, hyp), "tan": (opp, adj)}
    n, m = vals[ratio]
    val = _low(n, m)
    names = {"sin": "opposite/hypotenuse", "cos": "adjacent/hypotenuse", "tan": "opposite/adjacent"}
    ds = []
    for r2, (p, q) in vals.items():
        if r2 != ratio:
            ds.append((_low(p, q), f"That ratio is {r2} θ ({names[r2]})."))
    ds.append((_low(m, n), f"This is upside down: {ratio} θ is {names[ratio]}."))
    ds.append((_low(adj, opp), "That is the reciprocal of tan θ.") if ratio != "tan" else (_low(hyp, opp), "That is the reciprocal of sin θ."))
    prompt = (f"In the right triangle shown, the side opposite angle θ has length {opp}, the side "
              f"adjacent to θ has length {adj}, and the hypotenuse has length {hyp}. What is the "
              f"value of {ratio} θ?")
    return _numeric_mc(rng, prompt, val, ds, subskill="sohcahtoa", explanation=f"{ratio} θ = {names[ratio]} = {_worked(n, m)}.",
                       tags=["trigonometry"], fmt=str, est=80, verify=f"{ratio}={val}", stimulus=fig)


tr_ratio.small_space = True


def tr_find_side(rng, d):
    """Use a trig ratio to find a side (medium), or the other ratio (hard)."""
    adj, opp, hyp, _ = _trig_setup(rng)
    g = math.gcd(adj, opp)
    adj, opp, hyp = adj // g, opp // g, hyp // g
    if d == "medium":
        scale = rng.randint(2, 6)
        ratio = rng.choice(["sin", "cos", "tan"])
        if ratio == "sin":
            val = opp * scale
            prompt = f"In a right triangle, sin θ = {opp}/{hyp}. If the hypotenuse has length {hyp * scale}, what is the length of the side opposite θ?"
            expl = f"sin θ = opposite/hypotenuse → opposite = ({opp}/{hyp})·{hyp * scale} = {val}."
            ds = [(adj * scale, "That is the side adjacent to θ."), (hyp * scale, "That is the hypotenuse."), (opp, f"That side goes with a hypotenuse of {hyp}. This one is {scale} times as long."),
                  (Fraction(hyp * hyp * scale, opp), "Multiply the hypotenuse by sin θ; don't divide.")]
        elif ratio == "cos":
            val = adj * scale
            prompt = f"In a right triangle, cos θ = {adj}/{hyp}. If the hypotenuse has length {hyp * scale}, what is the length of the side adjacent to θ?"
            expl = f"cos θ = adjacent/hypotenuse → adjacent = ({adj}/{hyp})·{hyp * scale} = {val}."
            ds = [(opp * scale, "That is the side opposite θ."), (hyp * scale, "That is the hypotenuse."), (adj, f"That side goes with a hypotenuse of {hyp}. This one is {scale} times as long."),
                  (Fraction(hyp * hyp * scale, adj), "Multiply the hypotenuse by cos θ; don't divide.")]
        else:
            val = opp * scale
            prompt = f"In a right triangle, tan θ = {opp}/{adj}. If the side adjacent to θ has length {adj * scale}, what is the length of the side opposite θ?"
            expl = f"tan θ = opposite/adjacent → opposite = ({opp}/{adj})·{adj * scale} = {val}."
            ds = [(adj * scale, "That is the adjacent side."), (hyp * scale, "That is the hypotenuse."), (opp, f"That side goes with an adjacent side of {adj}. This one is {scale} times as long."),
                  (Fraction(adj * adj * scale, opp), "Multiply the adjacent side by tan θ; don't divide.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="sohcahtoa", explanation=expl,
                           tags=["trigonometry"], est=90, verify=f"side={val}")
    given, want = rng.choice([("sin", "cos"), ("cos", "sin"), ("sin", "tan"), ("cos", "tan"), ("tan", "sin"), ("tan", "cos")])
    vals = {"sin": f"{opp}/{hyp}", "cos": f"{adj}/{hyp}", "tan": f"{opp}/{adj}"}
    prompt = f"In a right triangle, {given} θ = {vals[given]}. What is the value of {want} θ?"
    val = vals[want]
    side = {"sin": ("opposite side", opp, "hypotenuse", hyp), "cos": ("adjacent side", adj, "hypotenuse", hyp), "tan": ("opposite side", opp, "adjacent side", adj)}[given]
    third = {"sin": f"The adjacent side is then √({hyp}² − {opp}²) = {adj}", "cos": f"The opposite side is then √({hyp}² − {adj}²) = {opp}",
             "tan": f"The hypotenuse is then √({opp}² + {adj}²) = {hyp}"}[given]
    expl = f"Take a triangle whose {side[0]} is {side[1]} and whose {side[2]} is {side[3]}. {third}, so {want} θ = {val}."
    other = [r for r in ("sin", "cos", "tan") if r not in (given, want)][0]
    ds = [(vals[given], f"That is {given} θ again."),
          (vals[other], f"That is {other} θ."),
          (f"{val.split('/')[1]}/{val.split('/')[0]}", f"This is {want} θ upside down."),
          ("/".join(reversed(vals[given].split("/"))), f"This is {given} θ upside down.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="sohcahtoa", explanation=expl,
                       tags=["trigonometry"], fmt=str, est=95, verify=f"{want}={val}")


tr_find_side.small_space = True


def tr_complementary(rng, d):
    """sin x° = cos(90 − x)°; find angles / values."""
    if d == "easy":
        x = rng.choice([v for v in range(5, 86) if v != 45])
        prompt = rng.choice([f"If sin {x}° = cos y°, and 0 < y < 90, what is the value of y?",
                             f"For what value of y, with 0 < y < 90, is cos {x}° equal to sin y°?",
                             f"If sin({x}°) = cos(y°) for an acute angle y°, what is y?"])
        val = 90 - x
        expl = f"Sine and cosine of complementary angles are equal: y = 90 − {x} = {val}."
        ds = [(x, f"The sine and the cosine of the same angle are equal only at 45°, not at {x}°."), (180 - x, "The two angles add to 90°, not 180°."), (90 + x, f"Subtract {x} from 90; don't add it.")]
    elif d == "medium":
        a, b = rng.randint(2, 6), rng.randint(1, 20)
        # sin(ax + b) = cos(... ) with a x + b + (c x + e) = 90 ; choose x answer
        x = rng.randint(3, 15)
        e = 90 - (a * x + b) - x   # second angle = x + e  -> coefficient 1
        if e <= 0 or a * x + b >= 90:
            return tr_complementary(rng, d)
        prompt = f"If sin({a}x + {b})° = cos(x + {e})°, where both angles are acute, what is the value of x?"
        val = x
        expl = f"The angles are complementary: ({a}x + {b}) + (x + {e}) = 90 → {a + 1}x = {90 - b - e} → x = {x}."
        ds = [(Fraction(90 - b - e, a), f"Collect both x-terms: {a}x + x is {a + 1}x."),
              (Fraction(180 - b - e, a + 1), "The two angles add to 90°, not 180°."),
              (Fraction(e - b, a - 1), "This makes the two angles equal. They add to 90°.") if e > b else
              (a * x + b, f"That is the first angle, ({a}x + {b})°, not x."),
              (x + e, f"That is the second angle, (x + {e})°, not x.")]
    else:
        adj, opp, hyp, fig = _trig_setup(rng)
        g = math.gcd(adj, opp)
        adj, opp, hyp = adj // g, opp // g, hyp // g
        given, asked, tans = rng.choice([("sin", "cos", ("A", "B")), ("cos", "sin", ("B", "A"))])     # opp/hyp is the ratio given
        prompt = rng.choice([f"In a right triangle with acute angles A and B, {given} A = {opp}/{hyp}. What is the value of {asked} B?",
                             f"Angles A and B are the acute angles of a right triangle. If {given} A = {opp}/{hyp}, what is {asked} B?",
                             f"In right triangle ABC with right angle at C, {given} A = {opp}/{hyp}. What is the value of {asked} B?"])
        val = f"{opp}/{hyp}"
        expl = f"A and B are complementary, so {asked} B = {given} A = {val}."
        ds = [(f"{adj}/{hyp}", f"That is {asked} A, not {asked} B."), (f"{opp}/{adj}", f"That is tan {tans[0]}."),
              (f"{hyp}/{opp}", f"That is the reciprocal of {given} A."), (f"{adj}/{opp}", f"That is tan {tans[1]}.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="sohcahtoa", explanation=expl,
                           tags=["trigonometry", "complementary"], fmt=str, est=90, verify=f"cosB={val}")
    return _numeric_mc(rng, prompt, val, ds, subskill="sohcahtoa", explanation=expl,
                       tags=["trigonometry", "complementary"], est=80, verify=f"val={num_str(val)}")


def tr_radians(rng, d):
    """Convert between degrees and radians."""
    pairs = [(30, "π/6"), (45, "π/4"), (60, "π/3"), (90, "π/2"), (120, "2π/3"), (135, "3π/4"), (150, "5π/6"),
             (180, "π"), (210, "7π/6"), (225, "5π/4"), (240, "4π/3"), (270, "3π/2"), (300, "5π/3"), (315, "7π/4"), (360, "2π")]
    deg, rad = rng.choice(pairs)
    if d == "easy" or (d == "medium" and rng.random() < 0.5):
        prompt = f"What is {deg}° expressed in radians?"
        val = rad
        expl = f"Multiply by π/180: {deg}·π/180 = {rad}."
        # not the angle that "180π/deg" comes to: 180π/120 is 3π/2
        others = [r for dg, r in pairs if r != rad and dg * deg != 180 * 180]
        picks = rng.sample(others, 3)
        degrees = {r: dg for dg, r in pairs}
        ds = [(picks[0], f"That is {degrees[picks[0]]}°."), (f"{deg}π", "Divide by 180 as well."),
              (_t(Fraction(180, deg), "π"), f"This is 180 divided by {deg}; it should be {deg} divided by 180."),
              (picks[1], f"That is {degrees[picks[1]]}°."), (picks[2], f"That is {degrees[picks[2]]}°.")]
    else:
        prompt = f"What is {rad} radians expressed in degrees?"
        val = deg
        expl = f"Multiply by 180/π: {rad}·180/π = {deg}°."
        near = sorted((dg for dg, _ in pairs if dg != deg), key=lambda dg: (abs(dg - deg), dg))[:4]
        ds = [(dg, f"{dg}° is {dict(pairs)[dg]} radians.") for dg in rng.sample(near, 2)]
        ds += [(deg * 2, "This uses 360° for π; π radians are 180°."),
               (Fraction(deg, 2), "This uses 90° for π; π radians are 180°.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="sohcahtoa", explanation=expl,
                           tags=["trigonometry", "radians"], est=70, verify=f"{rad}={deg}°")
    return _numeric_mc(rng, prompt, val, ds, subskill="sohcahtoa", explanation=expl,
                       tags=["trigonometry", "radians"], fmt=str, est=70, verify=f"{deg}°={rad}")


tr_radians.small_space = True


# A ramp rises at most half of its horizontal distance and a ladder stands close to its wall;
# any other triangle is a cable or a wire.
def _ramp(adj, opp):
    return 2 * opp <= adj


def _ladder(adj, hyp):
    return 5 * adj <= 3 * hyp


def tr_word(rng, d):
    """Trig ratio from a real-world right triangle (small_space)."""
    adj, opp, hyp, fig = _trig_setup(rng)
    ctx = rng.choice([
        ("A ramp rises {opp} feet over a horizontal distance of {adj} feet, so its length is {hyp} feet. If θ is the angle the ramp makes with the ground, what is tan θ?" if _ramp(adj, opp) else
         "A {hyp}-foot cable runs from the top of a {opp}-foot pole to the ground, {adj} feet from the pole. If θ is the angle the cable makes with the ground, what is tan θ?", _low(opp, adj), "tan"),
        ("A kite string of length {hyp} meters makes an angle θ with the ground; the kite is {opp} meters above the ground. What is sin θ?", _low(opp, hyp), "sin"),
        ("A {hyp}-foot ladder leans against a wall with its base {adj} feet from the wall, making an angle θ with the ground. What is cos θ?" if _ladder(adj, hyp) else
         "A {hyp}-foot wire is stretched from a wall to a point on the ground {adj} feet from the wall, making an angle θ with the ground. What is cos θ?", _low(adj, hyp), "cos"),
    ])
    prompt = ctx[0].format(adj=adj, opp=opp, hyp=hyp)
    val = ctx[1]
    ratio = ctx[2]
    vals = {"sin": _low(opp, hyp), "cos": _low(adj, hyp), "tan": _low(opp, adj)}
    ds = [(v, f"That is {r} θ.") for r, v in vals.items() if r != ratio]
    ds.append((f"{val.split('/')[1]}/{val.split('/')[0]}", f"This is {ratio} θ upside down."))
    for r, v in vals.items():
        if r != ratio:
            ds.append((f"{v.split('/')[1]}/{v.split('/')[0]}", f"That is the reciprocal of {r} θ."))
    expl = f"Relative to θ: opposite = {opp}, adjacent = {adj}, hypotenuse = {hyp}. So {ratio} θ = {_worked(*{'sin': (opp, hyp), 'cos': (adj, hyp), 'tan': (opp, adj)}[ratio])}."
    return _numeric_mc(rng, prompt, val, ds, subskill="sohcahtoa", explanation=expl,
                       tags=["trigonometry", "word-problem"], fmt=str, est=85, verify=f"{ratio}={val}",
                       stimulus=fig)


tr_word.small_space = True


def tr_inverse_word(rng, d):
    """Hard: the ratio asked for is of the *other* acute angle, or is built
    from a side that has to be found first."""
    adj, opp, hyp, fig = _trig_setup(rng)
    kind = rng.choice(["other_angle", "missing_side"])
    if kind == "other_angle":
        thing = "ladder" if _ladder(adj, hyp) else "wire"
        prompt = ((f"A {hyp}-foot ladder leans against a wall with its base {adj} feet from the wall." if thing == "ladder" else
                   f"A {hyp}-foot wire is stretched from a wall to a point on the ground {adj} feet from the wall.")
                  + f" If β is the angle the {thing} makes with the wall, what is sin β?")
        val, ratio = _low(adj, hyp), "sin β"
        ds = [(_low(opp, hyp), "That is the sine of the angle with the ground; for β the opposite side is the ground distance."),
              (_low(adj, opp), "That is tan β."), (_low(hyp, adj), "This is sin β upside down."),
              (_low(opp, adj), "That is the tangent of the angle with the ground.")]
        expl = (f"The wall, the ground and the {thing} form a right triangle. Opposite β is the ground distance "
                f"{adj}, and the hypotenuse is {hyp}, so sin β = {_worked(adj, hyp)}.")
    else:
        prompt = (f"A ramp {hyp} feet long reaches a platform {opp} feet above the ground. If θ is the angle "
                  "the ramp makes with the ground, what is tan θ?" if _ramp(adj, opp) else
                  f"A cable {hyp} feet long runs from the ground to the top of a {opp}-foot pole. If θ is the angle "
                  "the cable makes with the ground, what is tan θ?")
        val, ratio = _low(opp, adj), "tan θ"
        ds = [(_low(opp, hyp), "That is sin θ; tangent needs the horizontal distance, which must be found first."),
              (_low(adj, hyp), "That is cos θ."), (_low(adj, opp), "This is tan θ upside down."),
              (_low(hyp, opp), "That is the reciprocal of sin θ.")]
        expl = (f"The horizontal distance is √({hyp}² − {opp}²) = {adj}. Then tan θ = opposite/adjacent = {_worked(opp, adj)}.")
    return _numeric_mc(rng, prompt, val, ds, subskill="sohcahtoa", explanation=expl,
                       tags=["trigonometry", "word-problem"], fmt=str, est=110, verify=f"{ratio}={val}")


tr_inverse_word.small_space = True


# --------------------------------------------------------------------------- #
# Family registry
# --------------------------------------------------------------------------- #
FAMILIES = {
    "linear_equations": {
        "easy": [le_two_step, le_both_sides, le_distribute, le_model_equation, le_intercepts, le_gridin],
        "medium": [le_two_step, le_both_sides, le_distribute, le_model_equation, le_interpret,
                   le_intercepts, le_slope_points, le_parallel_perp, le_line_equation,
                   le_expression_value, le_gridin],
        "hard": [le_two_step, le_both_sides, le_distribute, le_model_equation, le_interpret,
                 le_intercepts, le_slope_points, le_parallel_perp, le_line_equation, le_literal,
                 le_expression_value, le_gridin],
    },
    "linear_inequalities": {
        "easy": [li_extreme_integer, li_solution_set, li_model, li_word_max, li_must_be_true, li_gridin],
        "medium": [li_extreme_integer, li_solution_set, li_model, li_word_max, li_ordered_pair, li_gridin],
        "hard": [li_extreme_integer, li_solution_set, li_model, li_word_max, li_ordered_pair, li_gridin],
    },
    "systems_of_equations": {
        "easy": [sys_solve, sys_substitution, sys_word, sys_which_system, sys_gridin],
        "medium": [sys_solve, sys_substitution, sys_word, sys_which_system, sys_solution_count, sys_gridin],
        "hard": [sys_solve, sys_substitution, sys_word, sys_which_system, sys_solution_count, sys_gridin],
    },
    "functions": {
        "easy": [fn_evaluate, fn_solve_input, fn_table, fn_undefined, fn_gridin],
        "medium": [fn_evaluate, fn_solve_input, fn_table, fn_compose_transform, fn_interpret, fn_gridin],
        "hard": [fn_evaluate, fn_solve_input, fn_table, fn_compose_transform, fn_interpret, fn_gridin],
    },
    "quadratics": {
        "easy": [q_roots, q_vertex, q_square_root, q_gridin],
        "medium": [q_roots, q_vertex, q_discriminant, q_equivalent_form, q_square_root, q_gridin],
        "hard": [q_roots, q_vertex, q_discriminant, q_equivalent_form, q_square_root, q_projectile, q_gridin],
    },
    "exponents_radicals": {
        "easy": [ex_rules, ex_evaluate, ex_radicals, ex_solve_exponential, ex_gridin],
        "medium": [ex_rules, ex_evaluate, ex_radicals, ex_solve_exponential, ex_algebraic, ex_gridin],
        "hard": [ex_rules, ex_evaluate, ex_radicals, ex_solve_exponential, ex_algebraic, ex_rewrite_radical, ex_gridin],
    },
    "polynomials": {
        "easy": [poly_expand, poly_add_sub, poly_factor, poly_evaluate],
        "medium": [poly_expand, poly_add_sub, poly_factor, poly_evaluate, poly_product_coeff],
        "hard": [poly_add_sub, poly_factor, poly_evaluate, poly_product_coeff, poly_expand],
    },
    "ratios_percentages_units": {
        "easy": [rp_percent_of, rp_percent_change, rp_ratio, rp_units, rp_gridin],
        "medium": [rp_percent_of, rp_percent_change, rp_ratio, rp_units, rp_gridin],
        "hard": [rp_percent_of, rp_percent_change, rp_ratio, rp_units, rp_gridin],
    },
    "proportions": {
        "easy": [pr_direct, pr_solve, pr_similar, pr_recipe, pr_gridin],
        "medium": [pr_direct, pr_solve, pr_inverse, pr_similar, pr_recipe, pr_gridin],
        "hard": [pr_direct, pr_solve, pr_inverse, pr_similar, pr_recipe, pr_gridin],
    },
    "data_analysis": {
        "easy": [da_read, da_mean_from_table, da_two_year, da_rate_table, da_statement],
        "medium": [da_read, da_mean_from_table, da_two_year, da_rate_table, da_statement],
        "hard": [da_read, da_mean_from_table, da_two_year, da_rate_table, da_statement],
    },
    "statistics": {
        "easy": [st_center_list, st_spread, st_missing_value, st_frequency_table, st_change_effect, st_gridin],
        "medium": [st_center_list, st_spread, st_missing_value, st_frequency_table, st_change_effect, st_gridin],
        "hard": [st_center_list, st_spread, st_missing_value, st_frequency_table, st_change_effect, st_gridin],
    },
    "probability": {
        "easy": [pb_single, pb_compound, pb_expected, pb_table, pb_gridin],
        "medium": [pb_single, pb_compound, pb_expected, pb_table, pb_gridin],
        "hard": [pb_single, pb_compound, pb_expected, pb_table, pb_gridin],
    },
    "area_volume": {
        "easy": [av_rect_tri, av_perimeter, av_volume, av_composite, av_gridin],
        "medium": [av_rect_tri, av_perimeter, av_volume, av_composite, av_gridin],
        "hard": [av_rect_tri, av_perimeter, av_volume, av_composite, av_gridin],
    },
    "circles": {
        "easy": [ci_basic, ci_reverse, ci_arc_sector],
        "medium": [ci_basic, ci_reverse, ci_arc_sector, ci_equation],
        "hard": [ci_basic, ci_reverse, ci_arc_sector, ci_equation],
    },
    "right_triangles": {
        "easy": [rt_pythagorean, rt_is_right, rt_area_perimeter],
        "medium": [rt_pythagorean, rt_special, rt_area_perimeter],
        "hard": [rt_pythagorean, rt_special, rt_is_right, rt_area_perimeter],
    },
    "trigonometry": {
        "easy": [tr_ratio, tr_complementary, tr_radians, tr_word],
        "medium": [tr_find_side, tr_complementary, tr_radians, tr_word],
        "hard": [tr_find_side, tr_complementary, tr_radians, tr_inverse_word],
    },
}

# Legacy entry points (one function per skill) kept for the current
# orchestrator; each picks a random family for the requested difficulty.
linear_equations = _dispatch(FAMILIES, "linear_equations")
linear_inequalities = _dispatch(FAMILIES, "linear_inequalities")
systems_of_equations = _dispatch(FAMILIES, "systems_of_equations")
functions = _dispatch(FAMILIES, "functions")
quadratics = _dispatch(FAMILIES, "quadratics")
exponents_radicals = _dispatch(FAMILIES, "exponents_radicals")
polynomials = _dispatch(FAMILIES, "polynomials")
ratios_percentages_units = _dispatch(FAMILIES, "ratios_percentages_units")
proportions = _dispatch(FAMILIES, "proportions")
data_analysis = _dispatch(FAMILIES, "data_analysis")
statistics = _dispatch(FAMILIES, "statistics")
probability = _dispatch(FAMILIES, "probability")
area_volume = _dispatch(FAMILIES, "area_volume")
circles = _dispatch(FAMILIES, "circles")
right_triangles = _dispatch(FAMILIES, "right_triangles")
trigonometry = _dispatch(FAMILIES, "trigonometry")


# =========================================================================== #
# Bank-growth families (v2.1): additional question forms for every skill.
# =========================================================================== #
# ---- linear_equations ----------------------------------------------------- #
def le_point_on_line(rng, d):
    """Which point is / is NOT on a line; or the k that puts a point on it."""
    m = rng.choice([v for v in range(-7, 8) if v])
    b = rng.choice([v for v in range(-15, 16) if v])
    if d == "easy":
        xs = rng.sample(range(-6, 7), 5)
        good = (xs[0], m * xs[0] + b)
        bads = [(x, m * x + b + rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])) for x in xs[1:]]
        prompt = f"Which of the following points lies on the graph of y = {_lin(m, b)} in the xy-plane?"
        correct = f"({_m(good[0])}, {_m(good[1])})"
        ds = [(f"({_m(x)}, {_m(y)})", f"At x = {_m(x)} the equation gives y = {_m(m * x + b)}, not {_m(y)}.") for x, y in bads]
        expl = f"Substitute x = {_m(good[0])}: y = {_plugged([m, b], good[0])} = {_m(good[1])}. That matches {correct}."
        verify = f"({good[0]},{good[1]}) on y={m}x+({b})"
    elif d == "medium":
        a, bb = rng.choice([v for v in range(-6, 7) if v]), rng.choice([v for v in range(-6, 7) if v])
        xs = rng.sample(range(-6, 7), 5)
        # points on ax + by = c
        x0 = xs[0]
        y0 = rng.randint(-6, 6)
        c = a * x0 + bb * y0
        goods = [(x, y) for x in range(-8, 9) for y in range(-8, 9) if a * x + bb * y == c]
        offs = []
        while len(offs) < 4:
            x, y = rng.randint(-8, 8), rng.randint(-8, 8)
            if a * x + bb * y != c and (x, y) not in offs:
                offs.append((x, y))
        goods = [g for g in goods if g not in offs]
        line = f"{_lin(a, 0)} {'+' if bb > 0 else '−'} {_coef(abs(bb), 'y')} = {_m(c)}"
        if rng.random() < 0.5:
            prompt = f"Which of the following ordered pairs (x, y) is a solution to the equation {line}?"
            good = rng.choice(goods)
            correct = f"({_m(good[0])}, {_m(good[1])})"
            ds = [(f"({_m(x)}, {_m(y)})", f"{_joined(_put(a, x), _put(bb, y))} = {_m(a * x + bb * y)}, not {_m(c)}.") for x, y in offs]
            expl = f"Check {correct}: {_joined(_put(a, good[0]), _put(bb, good[1]))} = {_m(c)}."
        else:
            prompt = f"Which of the following ordered pairs (x, y) is NOT a solution to the equation {line}?"
            bad = offs[0]
            correct = f"({_m(bad[0])}, {_m(bad[1])})"
            picks = rng.sample(goods, min(4, len(goods)))
            if len(picks) < 3:
                return le_point_on_line(rng, d)
            ds = [(f"({_m(x)}, {_m(y)})", f"This pair satisfies the equation: {_joined(_put(a, x), _put(bb, y))} = {_m(c)}.") for x, y in picks]
            expl = f"For {correct}: {_joined(_put(a, bad[0]), _put(bb, bad[1]))} = {_m(a * bad[0] + bb * bad[1])} ≠ {_m(c)}, so it is not a solution."
        verify = f"line {a}x+({bb})y={c}"
    else:
        a, bb = rng.choice([v for v in range(2, 10)]), rng.choice([v for v in range(-9, 10) if v])
        x0, y0 = rng.choice([v for v in range(-9, 10) if v]), rng.choice([v for v in range(-9, 10) if v])
        c = a * x0 + bb * y0
        line = f"{_lin(a, 0)} {'+' if bb > 0 else '−'} {_coef(abs(bb), 'y')} = {_m(c)}"
        if rng.random() < 0.5:
            prompt = f"The point ({_m(x0)}, k) lies on the graph of {line} in the xy-plane. What is the value of k?"
            val = y0
            expl = f"Substitute x = {_m(x0)}: {_m(a * x0)} {'+' if bb > 0 else '−'} {_t(abs(bb), 'k')} = {_m(c)}, so k = {_m(y0)}."
            ds = [(Fraction(c - a * x0, -bb), "The size is right, but the sign is wrong."), (Fraction(c + a * x0, bb), "Subtract {0}; don't add it.".format(_m(a * x0))), (c - a * x0, "Divide by the coefficient of y."), (x0, "That is the x-coordinate.")]
        else:
            prompt = f"The point (k, {_m(y0)}) lies on the graph of {line} in the xy-plane. What is the value of k?"
            val = x0
            expl = f"Substitute y = {_m(y0)}: {a}k {_pm(bb * y0)} = {_m(c)}, so k = {_m(x0)}."
            ds = [(Fraction(c + bb * y0, a), "Subtract {0}; don't add it.".format(_m(bb * y0))), (-x0, "The size is right, but the sign is wrong."), (c - bb * y0, "Divide by the coefficient of x."), (y0, "That is the y-coordinate.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="two_variable", explanation=expl,
                           tags=["algebra", "linear", "point"], est=85, verify=f"({x0},{y0}) on {a}x+({bb})y={c}")
    return _text_mc(rng, prompt, correct, ds, subskill="two_variable", explanation=expl,
                    tags=["algebra", "linear", "point"], est=80, verify=verify)


def le_table_equation(rng, d):
    """A table of (x, y) values -> which equation relates them (text options)."""
    m = rng.choice([v for v in range(-6, 7) if v])
    if d == "easy":
        b = 0
        xs = sorted(rng.sample(range(1, 10), 4))
    elif d == "medium":
        b = rng.choice([v for v in range(-12, 13) if v])
        xs = sorted(rng.sample(range(-3, 8), 4))
    else:
        b = rng.choice([v for v in range(-12, 13) if v])
        xs = sorted(rng.sample(range(-8, 9, 2), 4))   # spacing 2+ so the slope must be computed
    ys = [m * x + b for x in xs]
    stim = _table("Values of x and y", ["x", "y"], [[x, y] for x, y in zip(xs, ys)])
    correct = f"y = {_lin(m, b)}"
    prompt = rng.choice(["The table shows four pairs of values of x and y that satisfy a linear equation. Which equation is it?",
                         "The table gives the values of y for four values of x. Which linear equation relates x and y?"])
    i, j = (0, 1) if xs[1] - xs[0] > 1 else (0, 3)
    near = 0 if xs[0] else 1
    ds = [(f"y = {_lin(ys[j] - ys[i], b)}", f"{_m(ys[j] - ys[i])} is the change in y from x = {_m(xs[i])} to x = {_m(xs[j])}. Divide it by the change in x, {xs[j] - xs[i]}."),
          (f"y = {_lin(m, ys[near])}", f"{_m(ys[near])} is y when x = {_m(xs[near])}, not when x = 0."),
          (f"y = {_lin(-m, b)}", f"y {'grows' if m > 0 else 'falls'} as x grows, so the slope is {'positive' if m > 0 else 'negative'}."),
          (f"y = {_lin(b, m)}", "The slope and the constant are swapped.") if b != m else (f"y = {_lin(m, -b)}", f"At x = {_m(xs[near])} this gives {_m(m * xs[near] - b)}, not {_m(ys[near])}.")]
    expl = (f"Between rows, y changes by {_m(ys[1] - ys[0])} when x changes by {xs[1] - xs[0]}: slope {_m(m)}. "
            f"Then {_m(ys[0])} = {_t(m, f'({_m(xs[0])})')} + b gives b = {_m(b)}: {correct}.")
    return _text_mc(rng, prompt, correct, ds, subskill="two_variable", explanation=expl,
                    qtype="data_interpretation", tags=["algebra", "linear", "table"], est=85,
                    stimulus=stim, verify=f"y={m}x+({b})")


# From zero (easy) or from a start value: the two readings, the unit of the rate, the question about
# the start, the unit of time, the rates and the start values.
_RATE_CTX = [("A tank is being filled at a constant rate. After {one} it holds {v1} liters, and after {t2} minutes it holds {v2} liters.", "liters per minute", None, "minutes", (4, 40), None),
             ("A car travels at a constant speed. After {one} it has gone {v1} miles, and after {t2} hours it has gone {v2} miles.", "miles per hour", None, "hours", (30, 70), None),
             ("A printer works at a constant rate. After {one} it has printed {v1} pages, and after {t2} minutes it has printed {v2} pages.", "pages per minute", None, "minutes", (8, 40), None),
             ("A plant grown from seed gets taller at a constant rate. After {one} it is {v1} centimeters tall, and after {t2} weeks it is {v2} centimeters tall.", "centimeters per week", None, "weeks", (2, 9), None)]
_RATE_FROM = [("A tank that already holds some water is filled at a constant rate. After {one} it holds {v1} liters, and after {t2} minutes it holds {v2} liters.", "liters per minute", "How many liters did the tank hold at the start?", "minutes", (4, 40), (10, 80)),
              ("A car drives away from a city at a constant speed. After {one} it is {v1} miles from the city, and after {t2} hours it is {v2} miles from the city.", "miles per hour", "How many miles from the city was the car at the start?", "hours", (30, 70), (5, 80)),
              ("The counter on a printer rises at a constant rate as pages are printed. After {one} it reads {v1}, and after {t2} minutes it reads {v2}.", "pages per minute", "What did the counter read at the start?", "minutes", (8, 40), (10, 200)),
              ("A young plant grows at a constant rate in a garden. After {one} it is {v1} centimeters tall, and after {t2} weeks it is {v2} centimeters tall.", "centimeters per week", "How many centimeters tall was the plant when it was planted?", "weeks", (2, 9), (4, 30))]


def le_rate_word(rng, d):
    """Two-step word problem: find the constant rate (or start value) from two readings."""
    setup, unit, start, clock, rates, starts = rng.choice(_RATE_CTX if d == "easy" else _RATE_FROM)
    r = rng.randint(*rates)
    b = rng.randint(*starts) if starts else 0
    t1 = rng.randint(1, 4 if clock == "hours" else 8)
    t2 = t1 + rng.randint(2, 5 if clock == "hours" else 10)      # nobody drives for 18 hours
    v1, v2 = r * t1 + b, r * t2 + b
    prompt = setup.format(one=_count(t1, clock), v1=v1, t2=t2, v2=v2)
    if d == "easy":
        prompt += f" What is the rate, in {unit}?"
        val = r
        expl = f"Rate = change ÷ time = ({v2} − {v1})/({t2} − {t1}) = {v2 - v1}/{t2 - t1} = {r}."
        ds = [(v2 - v1, f"This is the change over {t2 - t1} {clock}; divide it by {t2 - t1}."), (v2, f"This is the amount after {t2} {clock}."),
              (Fraction(v2, t2 - t1), f"Divide the whole {v2} by {t2} {clock}, or the change by {t2 - t1}."), (Fraction(t2 - t1, v2 - v1), "This divides the time by the change, upside down.")]
    elif d == "medium":
        prompt += f" What is the rate, in {unit}?"
        val = r
        expl = f"Rate = ({v2} − {v1})/({t2} − {t1}) = {v2 - v1}/{t2 - t1} = {r} (the starting amount {b} cancels)."
        ds = [(Fraction(v2, t2), "That divides the total by the total time, ignoring the starting amount."), (v2 - v1, "Divide the change by the time elapsed."), (Fraction(v1, t1), "That ignores the starting amount; use the change between the readings."), (Fraction(v2 - v1, t2), "Divide by the elapsed time {0} − {1}, not {0}.".format(t2, t1))]
    else:
        prompt += f" {start}"
        val = b
        expl = f"The rate is ({v2} − {v1})/({t2} − {t1}) = {r} {unit}. Going back {_count(t1, clock)} from {v1} gives {v1} − {r}·{t1} = {b}."
        ds = [(v1, "That is the amount at time {0}, not time 0.".format(t1)), (r, "That is the rate, not the starting amount."), (v1 - r, "Subtract the rate times {0}, not the rate once.".format(t1)), (v2 - v1, "That is the change between the two readings.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="two_variable", explanation=expl,
                       tags=["algebra", "linear", "rate", "word-problem"], est=90,
                       qtype="multi_step_math", verify=f"v={r}t+{b}")


def le_fraction_eq(rng, d):
    """Equations with fractions: (x + a)/b = c; x/a + x/b = c; (ax + b)/c = (dx + e)/f."""
    if d == "easy":
        bden = rng.randint(2, 9)
        a = rng.choice([v for v in range(-12, 13) if v])
        c = rng.choice([v for v in range(-8, 9) if v])
        x = c * bden - a
        eq = f"(x {_pm(a)})/{bden} = {_m(c)}"
        expl = f"Multiply both sides by {bden}: x {_pm(a)} = {_m(c * bden)}, so x = {_m(x)}."
        ds = [(c - a, f"Multiply {_m(c)} by {bden} first."), (c * bden + a, f"{_undo(a)} on both sides; this does the opposite."), (c * bden, f"This is {_sh(a)}, not x."), (Fraction(c, bden) - a, f"Multiply by {bden}; don't divide.")]
    elif d == "medium":
        p, q = rng.choice([(2, 3), (2, 5), (3, 4), (3, 5), (4, 5), (2, 7), (3, 7), (5, 6), (4, 7), (5, 7), (3, 8), (5, 8)])
        k = rng.choice([v for v in range(-6, 7) if v])
        x = p * q * k
        c = k * (p + q)
        eq = f"x/{p} + x/{q} = {_m(c)}"
        expl = f"Multiply by {p * q}: {q}x + {p}x = {_m(c * p * q)}, so {p + q}x = {_m(c * p * q)} and x = {_m(x)}."
        ds = [(Fraction(c * (p + q), 2), f"x/{p} + x/{q} is not 2x/{p + q}; fractions need a common denominator, {p * q}."), (c, f"After the denominators are cleared, divide by {p + q}, not by {p * q}."),
              (c * p * q, f"This is {p + q}x; divide by {p + q}."), (-x, "The size is right, but the sign is wrong.")]
    else:
        a, c, dd, f = rng.randint(2, 7), rng.randint(2, 5), rng.randint(1, 6), rng.randint(2, 5)
        if a * f == dd * c:
            dd += 1
        b, e = rng.choice([v for v in range(-9, 10) if v]), rng.choice([v for v in range(-9, 10) if v])
        # (ax + b)/c = (dx + e)/f -> f(ax + b) = c(dx + e) -> (fa - cd)x = ce - fb
        num, den = c * e - f * b, f * a - c * dd
        if not num:
            return le_fraction_eq(rng, d)
        x = Fraction(num, den)
        eq = f"({_lin(a, b)})/{c} = ({_lin(dd, e)})/{f}"
        expl = f"Cross-multiply: {f}({_lin(a, b)}) = {c}({_lin(dd, e)}). That is {_t(f * a, 'x')} {_pm(f * b)} = {_t(c * dd, 'x')} {_pm(c * e)}. Collect the x-terms: {_last_step(den, num, x)}"
        ds = [(Fraction(num, f * a + c * dd), "Subtract the x-terms; don't add them."), (Fraction(c * e + f * b, den), f"The {_m(f * b)} changes its sign when it moves to the other side."), (-x, "The size is right, but the sign is wrong."), (Fraction(den, num), "This inverts the final division.")]
    return _numeric_mc(rng, _ask(rng, eq), x, ds, subskill="one_variable", explanation=expl,
                       tags=["algebra", "linear", "fractions"], est=85, verify=f"x={num_str(x)} in {eq.replace(chr(8722), '-')}")


# ---- linear_inequalities ------------------------------------------------- #
def li_not_solution(rng, d):
    """Which value is NOT a solution of an inequality (numeric options)."""
    a = rng.randint(2, 9)
    b = rng.choice([v for v in range(-20, 21) if v])
    x0 = rng.randint(-8, 10)
    if d == "easy":
        sym = rng.choice(["<", "≤", ">", "≥"])
        ineq = f"{_lin(a, b)} {sym} {_m(a * x0 + b)}"
        ok = {"<": lambda x: x < x0, "≤": lambda x: x <= x0, ">": lambda x: x > x0, "≥": lambda x: x >= x0}[sym]
    elif d == "medium":
        sym = rng.choice(["<", "≤", ">", "≥"])
        ineq = f"{_lin(-a, b)} {sym} {_m(-a * x0 + b)}"
        flip = {"<": ">", "≤": "≥", ">": "<", "≥": "≤"}[sym]
        ok = {"<": lambda x: x < x0, "≤": lambda x: x <= x0, ">": lambda x: x > x0, "≥": lambda x: x >= x0}[flip]
        sym = flip
    else:
        w = rng.randint(2, 8)
        lo, hi = x0, x0 + w
        ineq = f"{_m(a * lo + b)} ≤ {_lin(a, b)} < {_m(a * hi + b)}"
        ok = lambda x: lo <= x < hi
    cands = list(range(x0 - 10, x0 + 12))
    goods = [x for x in cands if ok(x)]
    bads = [x for x in cands if not ok(x)]
    bad = rng.choice([x for x in bads if abs(x - x0) <= 3] or bads)
    picks = rng.sample(goods, 4) if len(goods) >= 4 else goods
    prompt = rng.choice([f"Which of the following is NOT a solution to the inequality {ineq}?",
                         f"Each of the following values of x satisfies {ineq} EXCEPT"])
    sol = (f"x {sym} {_m(x0)}" if d != "hard" else f"{_m(lo)} ≤ x < {_m(hi)}")
    expl = f"Solving gives {sol}. The value {_m(bad)} does not satisfy this, while the other choices do."
    ds = [(x, f"x = {_m(x)} satisfies {sol}.") for x in picks]

    def pad_with_solutions(ds, n):
        # A narrow interval has too few integer solutions; generic near-miss
        # padding could add a second non-solution, so top up with halves that
        # do satisfy the inequality. The generic padding still runs (result
        # discarded) so the exam's random stream, and every later item, is
        # unchanged.
        pad_numeric_distractors(rng, bad, list(ds), n)
        have = {t for t, _ in ds}
        for k in range(1, 40):
            x = Fraction(x0 - 10, 1) + Fraction(k, 2)
            if len(ds) >= n:
                break
            if x.denominator == 2 and ok(x) and num_str(x) not in have:
                ds.append((num_str(x), f"x = {num_str(x)} satisfies {sol}."))
        return ds
    return _numeric_mc(rng, prompt, bad, ds, subskill="one_variable", explanation=expl,
                       tags=["algebra", "inequality", "not-solution"], est=80, pad=pad_with_solutions,
                       verify=f"solution {sol.replace(chr(8722), '-')}; not {bad}")


def li_compound(rng, d):
    """Compound inequalities: solve, count integers, or express as a single statement."""
    a = rng.randint(2, 8)
    b = rng.choice([v for v in range(-12, 13) if v])
    lo_x = rng.randint(-8, 6)
    hi_x = lo_x + rng.randint(2, 9)
    lo, hi = a * lo_x + b, a * hi_x + b
    if d == "easy":
        ineq = f"{_m(lo)} < {_lin(a, b)} < {_m(hi)}"
        correct = f"{_m(lo_x)} < x < {_m(hi_x)}"
        ds = [(f"{_m(lo - b)} < x < {_m(hi - b)}", "Divide every part by {0} as well.".format(a)), (f"{_m(hi_x)} < x < {_m(lo_x)}", "The smaller bound goes on the left."), (f"{_m(-hi_x)} < x < {_m(-lo_x)}", "The size is right, but the sign is wrong."), (f"{_m(lo_x)} ≤ x ≤ {_m(hi_x)}", "The inequalities are strict (<), so the endpoints are excluded.")]
        expl = f"Subtract {_m(b)} from all three parts: {_m(lo - b)} < {a}x < {_m(hi - b)}; divide by {a}: {correct}."
        prompt = f"Which of the following describes all values of x that satisfy {ineq}?"
        return _text_mc(rng, prompt, correct, ds, subskill="one_variable", explanation=expl, tags=["algebra", "inequality", "compound"], est=80, verify=correct.replace("−", "-"))
    if d == "medium":
        ineq = f"{_m(lo)} ≤ {_lin(a, b)} ≤ {_m(hi)}"
        prompt = f"How many integer values of x satisfy {ineq}?"
        val = hi_x - lo_x + 1
        expl = f"Subtract {_m(b)} and divide by {a}: {_m(lo_x)} ≤ x ≤ {_m(hi_x)}, which contains {val} integers."
        ds = [(val - 1, "Both endpoints are included (≤)."), (val + 1, "Count from {0} to {1} inclusive.".format(_m(lo_x), _m(hi_x))), (hi - lo, "Divide by {0} before counting.".format(a)), (hi - lo + 1, f"Divide by {a} before counting.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="one_variable", explanation=expl, tags=["algebra", "inequality", "compound"], est=85, verify=f"{lo_x}<=x<={hi_x}")
    # hard: "or" compound from absolute-value-free statement; find the least/greatest excluded integer
    c = rng.choice([v for v in range(-12, 13) if v])
    p, q = rng.randint(2, 6), rng.randint(2, 6)
    r1 = rng.randint(-6, 4)
    r2 = r1 + rng.randint(2, 8)
    # p x + c < p r1 + c  or  q x - c > q r2 - c  -> x < r1 or x > r2
    ineq = f"{_lin(p, c)} < {_m(p * r1 + c)} or {_lin(q, -c)} > {_m(q * r2 - c)}"
    prompt = f"Which of the following integers is NOT a solution to the compound inequality {ineq}?"
    val = rng.randint(r1, r2)
    goods = [x for x in range(r1 - 6, r2 + 7) if x < r1 or x > r2]
    picks = rng.sample(goods, 4)
    expl = f"The first part gives x < {_m(r1)} and the second gives x > {_m(r2)}; values from {_m(r1)} to {_m(r2)} satisfy neither, so {_m(val)} is not a solution."
    ds = [(x, f"x = {_m(x)} satisfies {'x < ' + _m(r1) if x < r1 else 'x > ' + _m(r2)}.") for x in picks]
    return _numeric_mc(rng, prompt, val, ds, subskill="one_variable", explanation=expl, tags=["algebra", "inequality", "compound"], est=95, verify=f"x<{r1} or x>{r2}; not {val}")


def li_interpret(rng, d):
    """Interpret an inequality model in context (text options)."""
    ctx = rng.choice([
        ("A caterer charges ${p} per guest and a setup fee of ${f}. {name} can spend at most ${B}.", "{p}g + {f} ≤ {B}", "g", "guests", "the number of guests", (12, 40), (41, 200), (10, 60)),
        ("A ride-share costs ${f} plus ${p} per mile. {name} has budgeted at most ${B} for the trip.", "{p}m + {f} ≤ {B}", "m", "miles", "the number of miles", (2, 5), (6, 15), (5, 40)),
        ("A club pays ${f} to rent a hall and ${p} per attendee for food, with a total budget of at most ${B}.", "{p}n + {f} ≤ {B}", "n", "attendees", "the number of attendees", (8, 30), (80, 400), (20, 80))])
    name = rng.choice(NAMES)
    p, f, nmax = (rng.randint(*span) for span in ctx[5:])
    B = p * nmax + f + rng.randint(0, p - 1)
    setup = ctx[0].format(p=p, f=f, B=B, name=name)
    ineq = ctx[1].format(p=p, f=f, B=B)
    var, unit, meaning = ctx[2], ctx[3], ctx[4]
    if d == "easy":
        prompt = f"{setup} The inequality {ineq} models the situation. What does the variable {var} represent?"
        correct = meaning
        whole, each, once, most = ("The total cost is the left side of the inequality, not the variable.", f"That is the coefficient {p}.",
                                   f"That is the constant {f}.", f"That is the right side, {B}.")
        ds = by_length(rng, correct, [], [
            ("the total cost", whole, "whole"), ("the total cost, in dollars, of the plan", whole, "whole"),
            (f"the cost per {unit[:-1]}", each, "each"), (f"the cost, in dollars, of one more {unit[:-1]}", each, "each"),
            ("the fixed fee", once, "once"), ("the fixed fee, in dollars, paid once", once, "once"),
            ("the budget", most, "most"), ("the most that can be spent, in dollars", most, "most")])
        expl = f"{p}{var} is the variable cost, so {var} counts the {unit}: {correct}."
    elif d == "medium":
        prompt = f"{setup} The inequality {ineq} models the situation. Which of the following is the best interpretation of the number {f}?"
        correct = f"the fixed cost, in dollars, paid regardless of the number of {unit}"
        ds = [(f"the additional cost, in dollars, for each {unit[:-1]} beyond the first", f"That describes the coefficient {p}."), (f"the greatest number of {unit} that can be afforded within the budget", f"That would be found by solving; it is {nmax}."), (f"the total amount, in dollars, that can be spent on the whole event", f"That is the right side, {B}."), (f"the number of {unit} whose combined cost is exactly ${f}", "The constant is a dollar amount, not a count.")]
        expl = f"The constant term is paid once no matter how many {unit}: {correct}."
    else:
        # part of a mile can be driven, so the question says that it wants a whole number
        prompt = f"{setup} Based on the inequality {ineq}, what is the greatest {'whole ' if unit == 'miles' else ''}number of {unit} possible?"
        val = nmax
        expl = f"{p}{var} ≤ {B} − {f} = {B - f}. Dividing by {p} gives {var} ≤ {_dec(Fraction(B - f, p)) if (B - f) % p == 0 else 'about ' + str(_rounded(Fraction(B - f, p), 2))}, so the greatest whole number is {nmax}."
        ds = [(nmax + 1, "That many would exceed the budget."), (B // p, "Subtract the fixed fee before dividing."), (nmax - 1, "One more still fits the budget."), ((B + f) // p, "Subtract the fee; don't add it.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="one_variable", explanation=expl, tags=["algebra", "inequality", "interpret"], est=85, verify=f"max={nmax}")
    return _text_mc(rng, prompt, correct, ds, subskill="one_variable", explanation=expl, tags=["algebra", "inequality", "interpret"], est=80, verify=f"interpret {ineq}")


# ---- systems_of_equations -------------------------------------------------- #
def sys_intersection_point(rng, d):
    """Give the full intersection point (text options)."""
    x, y = rng.randint(-8, 9), rng.randint(-8, 9)
    if not x and not y:
        return sys_intersection_point(rng, d)
    if d == "easy":
        m1 = rng.choice([v for v in range(-5, 6) if v])
        m2 = rng.choice([v for v in range(-5, 6) if v not in (0, m1)])
        b1, b2 = y - m1 * x, y - m2 * x
        e1, e2 = f"y = {_lin(m1, b1)}", f"y = {_lin(m2, b2)}"
        a1, b1c, c1, a2, b2c, c2 = -m1, 1, b1, -m2, 1, b2
        expl = f"Set the right sides equal: {_lin(m1, b1)} = {_lin(m2, b2)}. Collect the x-terms: {_last_step(m1 - m2, b2 - b1, x)} Then y = {_plugged([m1, b1], x)} = {_m(y)}."
    elif d == "medium":
        m1 = rng.choice([v for v in range(-5, 6) if v])
        a2, b2c = rng.choice([v for v in range(1, 7)]), rng.choice([v for v in range(-6, 7) if v])
        b1 = y - m1 * x
        c2 = a2 * x + b2c * y
        if a2 + b2c * m1 == 0:
            return sys_intersection_point(rng, d)
        e1 = f"y = {_lin(m1, b1)}"
        e2 = f"{_lin(a2, 0)} {'+' if b2c > 0 else '−'} {_coef(abs(b2c), 'y')} = {_m(c2)}"
        a1, b1c, c1 = -m1, 1, b1
        expl = (f"Put {_lin(m1, b1)} in place of y in the second equation: {_joined(_t(a2, 'x'), _t(b2c, f'({_lin(m1, b1)})'))} = {_m(c2)}. "
                f"This simplifies to {_last_step(a2 + b2c * m1, c2 - b2c * b1, x)} Then y = {_plugged([m1, b1], x)} = {_m(y)}.")
    else:
        a1, b1c = rng.randint(2, 7), rng.choice([v for v in range(-7, 8) if v])
        a2, b2c = rng.randint(2, 7), rng.choice([v for v in range(-7, 8) if v])
        if a1 * b2c - a2 * b1c == 0:
            return sys_intersection_point(rng, d)
        c1, c2 = a1 * x + b1c * y, a2 * x + b2c * y
        e1 = f"{_lin(a1, 0)} {'+' if b1c > 0 else '−'} {_coef(abs(b1c), 'y')} = {_m(c1)}"
        e2 = f"{_lin(a2, 0)} {'+' if b2c > 0 else '−'} {_coef(abs(b2c), 'y')} = {_m(c2)}"
        expl = _eliminate(a1, b1c, c1, a2, b2c, c2, x, y)
    prompt = rng.choice([f"{e1}\n{e2}\nWhat is the solution (x, y) to the system of equations above?",
                         f"In the xy-plane, the graphs of {e1} and {e2} intersect at which point?"])
    correct = f"({_m(x)}, {_m(y)})"
    ds = [(f"({_m(y)}, {_m(x)})", "The coordinates are reversed.")] if x != y else []
    for u, v in ((-x, y), (x, -y), (x + 1, y - 1), (x - 1, y + 1)):
        if (u, v) != (x, y):
            first = a1 * u + b1c * v != c1
            ds.append((f"({_m(u)}, {_m(v)})", f"This pair {'does not satisfy' if first else 'satisfies the first equation but not'} {e1 if first else e2}."))
    return _text_mc(rng, prompt, correct, ds, subskill="substitution", explanation=expl, qtype="multi_step_math",
                    tags=["algebra", "systems", "intersection"], est=95, verify=f"({x},{y})")


def sys_dependent(rng, d):
    """Which system has no/infinitely many solutions (easy); k for infinitely many (medium); p+q (hard)."""
    a, b = rng.randint(2, 9), rng.choice([v for v in range(2, 10)])
    c = rng.randint(1, 40)
    k = rng.randint(2, 4)
    if d == "easy":
        want = rng.choice(["no solution", "infinitely many solutions"])
        base = f"{a}x + {b}y = {c}"
        same = f"{k * a}x + {k * b}y = {k * c}"
        para = f"{k * a}x + {k * b}y = {k * c + rng.randint(1, 9)}"
        one1 = f"{k * a}x + {k * b + rng.randint(1, 5)}y = {k * c}"
        one2 = f"{a}x − {b}y = {c}"
        correct = same if want == "infinitely many solutions" else para
        ds = [(para if want == "infinitely many solutions" else same, "The coefficients are proportional " + ("but the constants are not: parallel lines, no solution." if want == "infinitely many solutions" else "and so are the constants: the same line, infinitely many solutions.")),
              (one1, "The slopes differ, so the lines meet exactly once."), (one2, "The slopes differ, so the lines meet exactly once.")]
        prompt = f"Which of the following equations, together with {base}, forms a system that has {want}?"
        expl = (f"{correct} is {k} times {base}: the same line, so infinitely many solutions." if want == "infinitely many solutions"
                else f"{correct} has the same left side as {k}·({base}) but a different constant: parallel lines, no solution.")
        return _text_mc(rng, prompt, correct, ds, subskill="elimination", explanation=expl, tags=["algebra", "systems", "dependent"], est=85, verify=want)
    if d == "medium":
        prompt = f"{a}x + {b}y = {c}\n{k * a}x + ky = {k * c}\nIn the system of equations above, k is a constant. If the system has infinitely many solutions, what is the value of k?"
        val = k * b
        expl = f"Infinitely many solutions means the second equation is a multiple of the first; {k * a}/{a} = {k}, so k = {k}·{b} = {val}."
        ds = [(b, "k must be scaled by the same factor {0} as the other coefficients.".format(k)), (k, "That is the scale factor, not k."), (k * c, "k multiplies y; compare it with {0}, not {1}.".format(b, c)), (Fraction(b, k), "Multiply by {0}; don't divide.".format(k))]
        return _numeric_mc(rng, prompt, val, ds, subskill="elimination", explanation=expl, tags=["algebra", "systems", "dependent"], est=90, verify=f"k={val}")
    prompt = f"{a}x + {b}y = {c}\npx + qy = {k * c}\nIn the system of equations above, p and q are constants. If the system has infinitely many solutions, what is the value of p + q?"
    val = k * (a + b)
    expl = f"The second equation must be {k} times the first (since {k * c} = {k}·{c}): p = {k * a}, q = {k * b}, so p + q = {val}."
    ds = [(a + b, "Scale by the factor {0} = {1}/{2}.".format(k, k * c, c)), (k * a, "That is p alone."), (k * b, "That is q alone."), (k * c, "That is the constant in the second equation.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="elimination", explanation=expl, tags=["algebra", "systems", "dependent"], est=100, verify=f"p+q={val}")


def sys_rate_word(rng, d):
    """System word problems with rates/mixtures that ask for a derived quantity."""
    name = rng.choice(NAMES)
    if d == "easy":
        w = rng.randint(2, 9)
        h = w + rng.randint(2, 8)                # "more hours at the first job": two more at least
        prompt = f"{name} works two jobs. One week, {name} worked {h + w} hours in all, working {h - w} more hours at the first job than at the second. How many hours did {name} work at the first job?"
        val = h
        expl = f"a + b = {h + w} and a − b = {h - w}; adding gives 2a = {2 * h}, so a = {h}."
        ds = [(w, "That is the number of hours at the second job."), (Fraction(h + w, 2), "Splitting the hours evenly ignores the difference."), (2 * w, "That is twice the number of hours at the second job."), (2 * h, "Divide by 2 in the last step.")]
    elif d == "medium":
        pa, pb = rng.randint(2, 6), rng.randint(7, 15)
        na, nb = rng.randint(3, 20), rng.randint(3, 20)
        prompt = (f"A food truck sells drinks for ${pa} and meals for ${pb}. In one hour it sold {na + nb} items for a total of "
                  f"${pa * na + pb * nb}. How much money, in dollars, came from meals?")
        val = pb * nb
        expl = (f"With d drinks and m meals, d + m = {na + nb} and {pa}d + {pb}m = {pa * na + pb * nb}. Subtracting {pa} times the first equation gives "
                + (f"{pb - pa}m = {(pb - pa) * nb}, so m = {nb}" if pb - pa > 1 else f"m = {nb}") + f". The meals brought in {pb}·{nb} = {val} dollars.")
        ds = [(nb, "That is the number of meals, not the money."), (pa * na, "That is the money from drinks."), (pb * na, "That uses the number of drinks."), (pa * na + pb * nb, "That is the money from all the items.")]
    else:
        r1, r2 = rng.randint(4, 7), rng.randint(10, 18)      # speeds and times that a person can keep up
        t1, t2 = rng.randint(1, 2), rng.randint(1, 4)
        prompt = (f"{name} jogged at {r1} miles per hour and then cycled at {r2} miles per hour, covering {r1 * t1 + r2 * t2} miles in {t1 + t2} hours. "
                  f"How many miles did {name} cycle?")
        val = r2 * t2
        expl = (f"With j hours of jogging and c hours of cycling, j + c = {t1 + t2} and {r1}j + {r2}c = {r1 * t1 + r2 * t2}. Subtracting {r1} times the first equation gives "
                f"{r2 - r1}c = {r1 * t1 + r2 * t2 - r1 * (t1 + t2)}, so c = {t2}. The cycling distance is {r2}·{t2} = {val} miles.")
        ds = [(t2, "That is the cycling time in hours, not the distance."), (r1 * t1, "That is the jogging distance."), (r2 * t1, "That uses the jogging time."), (r1 * t2, "That uses the jogging speed.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="substitution", explanation=expl, qtype="multi_step_math",
                       tags=["algebra", "systems", "word-problem"], est=100, verify=f"val={val}")


# ---- functions ------------------------------------------------------------- #
def fn_rate_of_change(rng, d):
    """Average rate of change of a function between two inputs."""
    x1 = rng.randint(-5, 5)
    x2 = x1 + rng.randint(1, 6)
    if d == "easy":
        m, b = rng.choice([v for v in range(-8, 9) if v]), rng.randint(-10, 10)
        rule = _fx(m, b)
        val = m
        prompt = f"The function f is defined by f(x) = {rule}. What is the average rate of change of f between x = {_m(x1)} and x = {_m(x2)}?"
        expl = f"For a linear function the average rate of change is the slope, {_m(m)}: (f({_m(x2)}) − f({_m(x1)}))/({_m(x2)} − {_br(x1)}) = {_m(m)}."
        ds = [(b, "That is the y-intercept, not the rate of change."), (-m, "The size is right, but the sign is wrong."), (m * (x2 - x1), "Divide the change in f by the change in x."), (m + b, "That is f(1), not the rate.")]
    else:
        a = rng.choice([1, 2, 3, -1, -2]) if d == "hard" else 1
        bq, c = rng.randint(-6, 6), rng.randint(-10, 10)
        rule = _fx(a, bq, c)
        f1, f2 = a * x1 * x1 + bq * x1 + c, a * x2 * x2 + bq * x2 + c
        val = Fraction(f2 - f1, x2 - x1)
        prompt = rng.choice([f"The function f is defined by f(x) = {rule}. What is the average rate of change of f over the interval from x = {_m(x1)} to x = {_m(x2)}?",
                             f"If f(x) = {rule}, what is the average rate of change of f between x = {_m(x1)} and x = {_m(x2)}?"])
        expl = f"f({_m(x1)}) = {_m(f1)} and f({_m(x2)}) = {_m(f2)}; so the average rate is ({_m(f2)} − {_br(f1)})/({_m(x2)} − {_br(x1)}) = {_m(val)}."
        ds = [(f2 - f1, f"That is the change in f. Divide it by the change in x, {x2 - x1}."), (Fraction(f1 + f2, 2), "That is the average of the two outputs, not a rate of change."),
              (-val, "The sign is wrong. Subtract the inputs in the same order as the outputs.")]
        if x2 and x2 != x2 - x1:
            ds.append((Fraction(f2, x2), f"This divides f({_m(x2)}) by {_m(x2)} and leaves out f({_m(x1)})."))
    return _numeric_mc(rng, prompt, val, ds, subskill="interpret", explanation=expl, tags=["functions", "rate-of-change"], est=80 if d == "easy" else 95, verify=f"rate={num_str(val)}")


def fn_graph_point(rng, d):
    """Graph facts: a point on the graph determines a constant; points on y = f(x)."""
    if d == "easy":
        m = rng.choice([v for v in range(-7, 8) if v])
        x0 = rng.choice([v for v in range(-6, 7) if v])
        k = rng.choice([v for v in range(-12, 13) if v])
        y0 = m * x0 + k
        prompt = f"The graph of f(x) = {_lin(m, 0)} + k in the xy-plane passes through the point ({_m(x0)}, {_m(y0)}). What is the value of the constant k?"
        val = k
        expl = f"Substitute: {_m(y0)} = {_m(m)}({_m(x0)}) + k, so k = {_m(y0)} − {_br(m * x0)} = {_m(k)}."
        ds = [(y0 + m * x0, f"{_undo(m * x0)} on both sides; this does the opposite."), (-k, "The size is right, but the sign is wrong."), (y0, "That is the y-coordinate of the point, not k."), (Fraction(y0, m) - x0, f"k is added, not multiplied by {_m(m)}, so there is nothing to divide.")]
    elif d == "medium":
        c = rng.choice([v for v in range(-9, 10) if v])
        xs = rng.sample(range(-5, 6), 5)
        good = (xs[0], xs[0] ** 2 + c)
        bads = [(x, x * x + c + rng.choice([-3, -2, -1, 1, 2, 3])) for x in xs[1:]]
        prompt = f"Which of the following points lies on the graph of y = x² {_pm(c)} in the xy-plane?"
        correct = f"({_m(good[0])}, {_m(good[1])})"
        ds = [(f"({_m(x)}, {_m(y)})", f"At x = {_m(x)}, y = {_m(x * x + c)}, not {_m(y)}.") for x, y in bads]
        expl = f"Substitute x = {_m(good[0])}: y = ({_m(good[0])})² {_pm(c)} = {_m(good[1])}."
        return _text_mc(rng, prompt, correct, ds, subskill="evaluate", explanation=expl, tags=["functions", "graph"], est=75, verify=correct)
    else:
        a = rng.choice([1, 2, 3, -1, -2])
        b = rng.choice([v for v in range(-6, 7) if v])
        c = rng.randint(-9, 9)
        f0, f1, f2 = c, a + b + c, 4 * a + 2 * b + c
        which = rng.choice(["a", "b"])
        prompt = f"The function f is defined by f(x) = ax² + bx + c, where a, b, and c are constants. If f(0) = {_m(f0)}, f(1) = {_m(f1)}, and f(2) = {_m(f2)}, what is the value of {which}?"
        val = a if which == "a" else b
        expl = (f"f(0) = c = {_m(c)}. Then f(1) gives a + b = {_m(f1 - c)}, and f(2) gives 4a + 2b = {_m(f2 - c)}. Taking twice the first from the second "
                f"leaves 2a = {_m(2 * a)}, so a = {_m(a)} and b = {_m(b)}.")
        ds = [(b if which == "a" else a, f"That is {'b' if which == 'a' else 'a'}."), (c, "That is c = f(0)."), (f1 - c, "That is a + b, not a single constant."), (-val, "The size is right, but the sign is wrong.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="interpret", explanation=expl, tags=["functions", "graph"], est=80 if d == "easy" else 100, qtype="multi_step_math" if d == "hard" else "multiple_choice", verify=f"val={val}")


# ---- quadratics ---------------------------------------------------------- #
def q_complete_square(rng, d):
    """Vertex form from standard form (text options), or read the vertex from completed square."""
    h = rng.choice([v for v in range(-9, 10) if v])
    k = rng.choice([v for v in range(-20, 21) if v])
    if d == "easy":
        b, c = -2 * h, h * h + k
        prompt = f"Which of the following is equivalent to {_fx(1, b, c)}?"
        correct = f"(x {_pm(-h)})² {_pm(k)}"
        ds = [(f"(x {_pm(h)})² {_pm(k)}", f"Expanding (x {_pm(h)})² gives {_t(2 * h, 'x')}, but the expression has {_t(b, 'x')}."), (f"(x {_pm(-h)})² {_pm(c)}", f"The square already contains {h * h}, so take it away from the constant."), (f"(x {_pm(-h)})² {_pm(-k)}", f"The constant left over is {_m(c)} − {h * h} = {_m(k)}."), (f"(x {_pm(-2 * h)})² {_pm(k)}", "Half of the x-coefficient goes inside the parentheses.")]
        expl = f"x² {_pm(b)}x = (x {_pm(-h)})² − {h * h}; so the expression is (x {_pm(-h)})² {_pm(c)} − {h * h} = {correct}."
    elif d == "medium":
        a = rng.choice([2, 3, -1, -2])
        b, c = -2 * a * h, a * h * h + k
        prompt = f"Which of the following is equivalent to {_fx(a, b, c)}?"
        correct = f"{_t(a, f'(x {_pm(-h)})²')} {_pm(k)}"
        ds = [(f"{_t(a, f'(x {_pm(h)})²')} {_pm(k)}", f"Expanding this gives {_t(2 * a * h, 'x')}, but the expression has {_t(b, 'x')}."), (f"{_t(a, f'(x {_pm(-h)})²')} {_pm(c)}", f"The square already contains {_br(a)}·{h * h} = {_m(a * h * h)}, so take it away from the constant."), (f"{_joined(_t(a, f'(x {_pm(-h)})²'), _m(c - h * h))}", f"The square contains {_br(a)}·{h * h}, not just {h * h}."), (f"(x {_pm(-h)})² {_pm(k)}", "The leading coefficient {0} must stay.".format(_m(a)))]
        expl = f"Factor {_m(a)} from the x-terms: {_t(a, f'(x² {_pm(-2 * h)}x)')} {_pm(c)} = {_t(a, f'(x {_pm(-h)})²')} {_pm(-a * h * h)} {_pm(c)} = {correct}."
    else:
        a = rng.choice([1, 2, 3, -1, -2, 4])
        b, c = -2 * a * h, a * h * h + k
        prompt = f"The function f is defined by f(x) = {_fx(a, b, c)}. When f(x) is written in the form a(x − h)² + k, what is the value of k?"
        val = k
        expl = f"The vertex is at h = −({_m(b)})/(2·{_br(a)}) = {_m(h)}, and k = f({_m(h)}) = {_plugged([a, b, c], h)} = {_m(k)}."
        ds = [(h, "That is h, not k."), (c, "That is f(0), the constant of the given form."), (-k, "The size is right, but the sign is wrong."), (c - h * h, f"The square contains {_br(a)}·{h * h}, not just {h * h}.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="vertex", explanation=expl, tags=["quadratics", "vertex-form"], est=100, verify=f"h={h},k={k}")
    return _text_mc(rng, prompt, correct, ds, subskill="vertex", explanation=expl, tags=["quadratics", "vertex-form"], est=85, verify=correct)


def q_word(rng, d):
    """Quadratic word problems: rectangle dimensions, consecutive integers, bordered garden."""
    if d == "easy":
        w = rng.randint(3, 15)
        k = rng.randint(1, 9)
        A = w * (w + k)
        prompt = f"The length of a rectangle is {k} more than its width, and its area is {A}. What is the width of the rectangle?"
        val = w
        expl = f"w(w + {k}) = {A} → w² + {_t(k, 'w')} − {A} = 0 → (w − {w})(w + {w + k}) = 0 → w = {w}."
        ds = [(w + k, "That is the length."), (w + 1, f"A width of {w + 1} gives an area of {w + 1}·{w + 1 + k} = {(w + 1) * (w + 1 + k)}, not {A}."), (2 * w + k, "That is the width and the length added together."), (w - 1, f"A width of {w - 1} gives an area of {w - 1}·{w - 1 + k} = {(w - 1) * (w - 1 + k)}, not {A}.")]
    elif d == "medium":
        n = rng.randint(3, 60)
        prod = n * (n + 1)
        if rng.random() < 0.5:
            prompt = rng.choice([f"The product of two consecutive positive integers is {prod}. What is the larger integer?",
                                 f"Two consecutive positive integers have a product of {prod}. What is the greater of the two?"])
            val = n + 1
            expl = f"n(n + 1) = {prod} → n² + n − {prod} = 0 → (n − {n})(n + {n + 1}) = 0 → n = {n}; the larger is {n + 1}."
            ds = [(n, "That is the smaller integer."), (prod // 2, "The integers multiply to {0}; halving isn't the way.".format(prod)), (n + 2, "Check: {0}·{1} ≠ {2}.".format(n + 1, n + 2, prod)), (math.isqrt(prod), "That is √{0} rounded down; the integers are {1} and {2}.".format(prod, n, n + 1))]
        else:
            m = rng.randint(3, 45)
            s2 = m * m + (m + 1) ** 2
            prompt = rng.choice([f"The sum of the squares of two consecutive positive integers is {s2}. What is the smaller integer?",
                                 f"If n and n + 1 are positive integers with n² + (n + 1)² = {s2}, what is n?"])
            val = m
            expl = f"n² + (n + 1)² = {s2} → 2n² + 2n + 1 = {s2} → n² + n − {(s2 - 1) // 2} = 0 → n = {m}."
            ds = [(m + 1, "That is the larger integer."), (2 * m + 1, "That is the sum of the two integers."), (m - 1, f"{m - 1}² + {m}² is {(m - 1) ** 2 + m * m}, not {s2}."), (m + 2, f"{m + 2}² + {m + 3}² is {(m + 2) ** 2 + (m + 3) ** 2}, not {s2}.")]
    else:
        L, W = rng.randint(6, 20), rng.randint(4, 15)
        x = rng.randint(1, 4)
        total = (L + 2 * x) * (W + 2 * x)
        prompt = (f"A rectangular garden measures {L} feet by {W} feet and is surrounded by a path of uniform width. "
                  f"If the garden and path together cover {total} square feet, what is the width of the path, in feet?")
        val = x
        expl = f"({L} + 2x)({W} + 2x) = {total} → 4x² + {2 * (L + W)}x + {L * W} = {total} → 4x² + {2 * (L + W)}x − {total - L * W} = 0 → x = {x}."
        ds = [(2 * x, "That is how much the path adds to the length. It lies on both sides, so its width is half of that."), (x + 1, f"With that width the whole would measure {L + 2 * (x + 1)} by {W + 2 * (x + 1)} feet, or {(L + 2 * (x + 1)) * (W + 2 * (x + 1))} square feet."),
              (total - L * W, "That is the area of the path in square feet."), (Fraction(x, 2), "This halves the width once too often.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="roots", explanation=expl, qtype="multi_step_math", tags=["quadratics", "word-problem"], est=110, verify=f"x={x}")
    return _numeric_mc(rng, prompt, val, ds, subskill="roots", explanation=expl, qtype="multi_step_math", tags=["quadratics", "word-problem"], est=95, verify=f"val={val}")


def q_intercepts(rng, d):
    """Intercepts of a parabola; number of x-intercepts; axis of symmetry from intercepts."""
    r1 = rng.randint(-9, 9)
    r2 = rng.choice([v for v in range(-9, 10) if v != r1])
    if d == "medium" and not r1 * r2:
        return q_intercepts(rng, d)
    if d == "easy":
        prompt = f"The graph of y = {_factors(-r1, -r2)} in the xy-plane has x-intercepts at x = p and x = q. What is the value of p + q?"
        val = r1 + r2
        expl = f"The x-intercepts are where each factor is 0: x = {_m(r1)} and x = {_m(r2)}; their sum is {_m(val)}."
        ds = [(-(r1 + r2), f"The graph crosses the x-axis where a factor is 0, at {_m(r1)} and {_m(r2)}, not at the opposite numbers."), (r1 * r2, "That is the product of the intercepts (the y-intercept)."), (r1 - r2, "Add the intercepts; don't subtract."), (abs(r1) + abs(r2), "Keep the signs of the intercepts."), (r2 - r1, "Add the intercepts; don't subtract.")]
    elif d == "medium":
        prompt = f"The graph of y = {_factors(-r1, -r2)} in the xy-plane crosses the y-axis at (0, c). What is the value of c?"
        val = r1 * r2
        expl = f"Set x = 0: y = ({_m(-r1)})({_m(-r2)}) = {_m(val)}."
        ds = [(r1 + r2, "That is the sum of the x-intercepts."), (-r1 * r2, f"({_m(-r1)})({_m(-r2)}) is {_m(val)}, not {_m(-val)}."), (r1, "That is an x-intercept, not the y-intercept."), (-(r1 + r2), "Multiply the constants; don't add."), (r2, "That is an x-intercept, not the y-intercept.")]
    else:
        kind = rng.choice(["axis", "vertex_from_intercepts", "count"])
        if kind == "axis":
            prompt = f"A parabola in the xy-plane has x-intercepts at x = {_m(r1)} and x = {_m(r2)}. What is the equation of its axis of symmetry?"
            mid = Fraction(r1 + r2, 2)
            def ns(v):  # one minus sign style, so "x = -1" and "x = −1" can't both appear
                return num_str(v).replace("-", "−")
            correct = f"x = {ns(mid)}"
            ds = [(f"x = {ns(mid * 2)}", "The axis is halfway between the intercepts: divide by 2."), (f"y = {ns(mid)}", "The axis of a parabola that opens up or down is a vertical line, so its equation starts with x."), (f"x = {ns(-mid)}", "The size is right, but the sign is wrong."), (f"x = {ns(Fraction(r2 - r1, 2))}", "Average the intercepts; don't halve their difference."),
                  # The intercepts themselves are never the midpoint, so these
                  # keep enough distinct options even when the axis is x = 0.
                  (f"x = {_m(r1)}", "That is one x-intercept; the axis is midway between the two."),
                  (f"x = {_m(r2)}", "That is one x-intercept; the axis is midway between the two.")]
            expl = f"The axis of symmetry passes midway between the x-intercepts: x = ({_joined(_m(r1), _m(r2))})/2 = {num_str(mid)}."
            return _text_mc(rng, prompt, correct, ds, subskill="vertex", explanation=expl, tags=["quadratics", "intercepts", "symmetry"], est=85, verify=correct)
        if kind == "vertex_from_intercepts":
            a = rng.choice([1, 2, -1, -2])
            if (r1 + r2) % 2:
                r2 += 1
                if r2 == r1:
                    r2 += 2
            h = (r1 + r2) // 2
            k = a * (h - r1) * (h - r2)
            prompt = f"The graph of y = {_t(a, _factors(-r1, -r2))} in the xy-plane has its vertex at (h, k). What is the value of k?"
            val = k
            expl = f"h is midway between the intercepts: h = {_m(h)}; k = {_t(a, f'({_m(h)} − {_br(r1)})')}({_m(h)} − {_br(r2)}) = {_m(k)}."
            ds = [(h, "That is h, not k."), (-k, "The size is right, but the sign is wrong."), (a * r1 * r2, "That is the y-intercept, not the y-coordinate of the vertex.")]
            if a != 1:
                ds.append((k // a, f"This leaves out the factor {_m(a)} in front."))
            return _numeric_mc(rng, prompt, val, ds, subskill="vertex", explanation=expl, tags=["quadratics", "intercepts", "vertex"], est=100, verify=f"h={h},k={k}")
        a = rng.choice([1, 2, -1, -2])
        k = rng.choice([v for v in range(-8, 9) if v] + [0] * 6)
        h = rng.randint(-5, 5)
        prompt = f"How many x-intercepts does the graph of y = {_joined(_t(a, _factor(-h) + '²'), _m(k))} have in the xy-plane?"
        val = 1 if not k else 2 if (a > 0) != (k > 0) else 0
        expl = (f"The vertex is at ({_m(h)}, {_m(k)}) and the parabola opens {'upward' if a > 0 else 'downward'}; "
                + {2: "it crosses the x-axis twice.", 0: "it never reaches the x-axis.", 1: "it touches the x-axis only there."}[val])
        ds = [(0, f"The vertex ({_m(h)}, {_m(k)}) and the direction in which the graph opens take it to the x-axis."), (1, f"That needs the vertex on the x-axis; it is at ({_m(h)}, {_m(k)})."),
              (2, "The graph meets the x-axis only at its vertex." if not k else f"The vertex is {'above' if k > 0 else 'below'} the x-axis and the graph opens away from it."), (3, "A parabola has at most two x-intercepts.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="roots", explanation=expl, tags=["quadratics", "intercepts"], est=85, verify=f"a={a},k={k}")
    return _numeric_mc(rng, prompt, val, ds, subskill="roots", explanation=expl, tags=["quadratics", "intercepts"], est=80, verify=f"roots {r1},{r2}")


# ---- exponents_radicals -------------------------------------------------- #
def ex_radical_ops(rng, d):
    """Operations with radicals: products, sums needing simplification, rationalizing."""
    if d == "easy":
        r = rng.choice([2, 3, 5, 6, 7, 10, 11, 13])
        p, q = rng.sample([1, 2, 3, 4, 5, 6], 2)
        a, b = r * p * p, r * q * q
        if rng.random() < 0.5:
            a, b = b, a
        val = math.isqrt(a * b)
        prompt = rng.choice([f"What is the value of √{a} · √{b}?", f"Which of the following is equal to √{a} × √{b}?"])
        expl = f"√{a}·√{b} = √{a * b} = {val}."
        ds = [(a * b, "Take the square root of the product."), (a + b, "Multiply the radicands; don't add."), (Fraction(a * b, 2), "Take the square root; this is half of the product."), (val * 2, f"{val * 2}² is {4 * val * val}, not {a * b}.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="radical_simplify", explanation=expl, tags=["radicals", "product"], est=65, verify=f"sqrt({a * b})={val}")
    if d == "medium":
        r = rng.choice([2, 3, 5, 6, 7])
        k1, k2 = rng.sample([2, 3, 4, 5, 6], 2)
        n1, n2 = k1 * k1 * r, k2 * k2 * r
        op = rng.choice(["+", "−"])
        coef = k1 + k2 if op == "+" else k1 - k2
        if coef == 0:
            return ex_radical_ops(rng, d)
        def rad(c, rr):
            return f"{c}√{rr}" if abs(c) != 1 else ("√" + str(rr) if c == 1 else f"−√{rr}")
        correct = rad(coef, r)
        prompt = f"Which of the following is equivalent to √{n1} {op} √{n2}?"
        other = k1 + k2 if op == '−' else k1 - k2
        ds = [(f"√{n1 + n2 if op == '+' else abs(n1 - n2)}", "Radicals don't combine by adding/subtracting the radicands."), (rad(coef, 2 * r if r != 2 else 3 * r), "Simplify each radical first; the radicand stays {0}.".format(r)), (rad(other, r), f"This {'subtracts' if op == '+' else 'adds'} the two radicals."), (f"{coef * r}", "√{0} stays in the answer.".format(r)),
              (rad(coef + (1 if coef > 0 else -1), r), "Recheck each perfect-square factor: √{0} = {1}√{2} and √{3} = {4}√{2}.".format(n1, k1, r, n2, k2)),
              (rad(coef, r * r + 1), "The radicand stays {0}.".format(r))]
        expl = f"√{n1} = {k1}√{r} and √{n2} = {k2}√{r}; {k1}√{r} {op} {k2}√{r} = {correct}."
        return _text_mc(rng, prompt, correct, ds, subskill="radical_simplify", explanation=expl, tags=["radicals", "combine"], est=85, verify=correct)
    k = rng.choice([2, 3, 5, 6, 7, 10, 11])
    a = rng.randint(1, 9)
    g = math.gcd(a, k)
    num, den = a // g, k // g
    prompt = f"Which of the following is equivalent to {a}/√{k}?"
    correct = (f"{num}√{k}/{den}" if den != 1 else f"{num}√{k}") if num != 1 else (f"√{k}/{den}" if den != 1 else f"√{k}")
    ds = [(f"{_t(a, f'√{k}')}/{k * k if num != a or den != k * k else k + 1}", "The denominator becomes √{0}·√{0} = {0}, not {1}.".format(k, k * k)), (_t(a, f"√{k}"), "Multiplying top and bottom by √{0} leaves {0} in the denominator.".format(k)), (f"{a}/{k}", "√{0} is not {0}.".format(k)), (f"√{k}/{a}" if a > 1 else f"{k}√{k}", "This inverts the fraction." if a > 1 else "Divide by {0}; do not multiply by it.".format(k))]
    expl = f"Multiply numerator and denominator by √{k}: {_t(a, f'√{k}')}/{k} = {correct}."
    return _text_mc(rng, prompt, correct, ds, subskill="radical_simplify", explanation=expl, tags=["radicals", "rationalize"], est=85, verify=correct)


def ex_exp_expressions(rng, d):
    """Signed bases, zero exponents, and rewriting b^(x+k) (text options)."""
    if d == "easy":
        b = rng.randint(2, 9)
        n = rng.randint(3 if b == 2 else 2, 5 if b <= 3 else 3)
        kind = rng.choice(["neg_paren", "neg_noparen", "zero"])
        if kind == "neg_paren":
            prompt = f"What is the value of (−{b})^{n}?"
            val = (-b) ** n
            expl = f"The parentheses mean that −{b} itself is a factor {n} times: {'·'.join([f'(−{b})'] * n)} = {_m(val)}."
            ds = [(-val, "An {0} power of a negative number is {1}.".format("even" if n % 2 == 0 else "odd", "positive" if n % 2 == 0 else "negative")), (-b * n, f"This multiplies −{b} by {n}. The exponent counts factors."), (b * n, f"This multiplies {b} by {n}. The exponent counts factors.")]
        elif kind == "neg_noparen":
            prompt = f"What is the value of −{b}^{n}?"
            val = -(b ** n)
            expl = f"Without parentheses only {b} is raised to the power, then negated: −{b ** n}."
            ds = [(b ** n, f"The exponent belongs to {b} only. The minus sign stays in front of the result."), (-b * n, f"This multiplies −{b} by {n}. The exponent counts factors."), (b * n, f"This multiplies {b} by {n} and drops the minus sign.")]
        else:
            k = rng.randint(2, 9)
            prompt = f"What is the value of {k}·{b}⁰ + {b}?"
            val = k + b
            expl = f"Any nonzero number to the 0 power is 1: {k}·1 + {b} = {val}."
            ds = [(b, f"{b}⁰ is 1, not 0."), (k * b + b, f"{b}⁰ is 1, not {b}."), (1 + b, f"Only {b} is raised to the power 0, not {k}·{b}."), (k + 1, f"The last step adds {b}, not 1.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="exponent_rules", explanation=expl, tags=["exponents", "sign"], est=65, verify=f"val={val}")
    b = rng.choice([2, 3, 4, 5, 6, 7, 10])
    k = rng.randint(1, 4 if b <= 3 else 3)
    if d == "medium":
        prompt = rng.choice([f"Which of the following is equivalent to {b}^(x + {k})?",
                             f"For all real x, {b}^(x + {k}) is equal to which of the following?",
                             f"Which expression is equivalent to {b}^(x + {k}) for every value of x?"])
        correct = f"{b ** k}·{b}^x"
        ds = [(f"{b}^x + {b ** k}", "Adding exponents comes from multiplying, so the result is a product, not a sum."), (f"{b * k}·{b}^x", "{0}^{1} = {2}, not {0}·{1}.".format(b, k, b ** k)), (f"{b}^x + {k}", "The {0} is in the exponent; rewrite as a product.".format(k)), (f"({b}^x)^{k}", f"That would be {b}^({k}x).") if k > 1 else (f"{b * b}^x", f"The new factor {b} is multiplied once. It does not join the base, which is used x times.")]
        expl = f"{b}^(x + {k}) = {b}^x · {b}^{k} = {correct}."
    else:
        kind = rng.choice(["diff", "ratio", "sum"])
        if kind == "diff" and b ** k == 2:
            return ex_exp_expressions(rng, d)
        if kind == "diff":
            prompt = f"Which of the following is equivalent to {b}^(x + {k}) − {b}^x?"
            correct = f"{b ** k - 1}·{b}^x"
            ds = [(f"{b}^{k}", "Factor {0}^x out of both terms first.".format(b)), (f"{b ** k}·{b}^x", "Subtract the {0}^x term after factoring: ({1} − 1){0}^x.".format(b, b ** k)), (f"{b ** k - 1}", f"The factor {b}^x remains."), (f"{b}^x", "That is what is subtracted, not the difference.")]
            expl = f"{b}^(x + {k}) − {b}^x = {b ** k}·{b}^x − {b}^x = ({b ** k} − 1)·{b}^x = {correct}."
        elif kind == "ratio":
            j = rng.randint(1, 3)
            prompt = f"Which of the following is equivalent to {b}^(x + {k})/{b}^(x − {j})?"
            correct = f"{b ** (k + j)}"
            ds = [(num_str(Fraction(b) ** (k - j)), f"Taking away −{j} adds {j}: the exponent is {k} + {j} = {k + j}, not {k} − {j}."), (f"{b}^({_lin(2, k - j)})", "This adds the exponents. Dividing subtracts them, and the x's cancel."),
                  (f"{b ** (k + j)}·{b}^x", "The x's cancel when the exponents are subtracted."), (f"{b * (k + j)}", f"{b}^{k + j} is {k + j} factors of {b}, not {b} times {k + j}.")]
            expl = f"Subtract exponents: (x + {k}) − (x − {j}) = {k + j}, so the quotient is {b}^{k + j} = {correct}."
        else:
            prompt = f"If {b}^x = y, which of the following is equivalent to {b}^(x + {k}) + {b}^x in terms of y?"
            correct = f"{b ** k + 1}y"
            ds = [(f"2y + {b ** k}", f"{b}^(x + {k}) is {b ** k} times y, not y + {b ** k}."), (f"y^{b ** k} + y", "The {0} adds to the exponent, giving a product with y, not a power of y.".format(k)), (f"{b ** k}y", "Include the + {0}^x = y term.".format(b)), (f"{b * k + 1}y", "{0}^{1} = {2}.".format(b, k, b ** k))]
            expl = f"{b}^(x + {k}) = {b ** k}·{b}^x = {b ** k}y, so the sum is {b ** k}y + y = {correct}."
    return _text_mc(rng, prompt, correct, ds, subskill="exponent_rules", explanation=expl, tags=["exponents", "rewrite"], est=85 if d == "medium" else 95, verify=correct)


# ---- polynomials --------------------------------------------------------- #
def poly_divide(rng, d):
    """Divide a polynomial by a monomial or binomial; remainder theorem."""
    if d == "easy":
        g = rng.randint(2, 6)
        a, b = rng.randint(1, 7), rng.randint(1, 9)
        expr = _poly_str([g * a, g * b, 0])
        prompt = f"Which of the following is equivalent to ({expr}) ÷ {g}x?"
        correct = f"{_lin(a, b)}"
        ds = [(f"{_lin(g * a, b)}", "Divide every term by {0}x.".format(g)), (_poly_str([a, b, 0]), "Divide each term by x as well: the degree drops by 1."), (f"{_lin(a, g * b)}", "Divide the second term by {0} too.".format(g)), (f"{_lin(a, -b)}", "Check the sign of the constant.")]
        expl = f"Divide term by term: {g * a}x²/{g}x = {_t(a, 'x')} and {g * b}x/{g}x = {b}: {correct}."
    elif d == "medium":
        r1 = rng.choice([v for v in range(-9, 10) if v])
        r2 = rng.choice([v for v in range(-9, 10) if v and v != r1])
        b, c = -(r1 + r2), r1 * r2
        prompt = f"Which of the following is equivalent to ({_fx(1, b, c)}) ÷ {_factor(-r1)} for x ≠ {_m(r1)}?"
        correct = _sh(-r2)
        ds = [(_sh(r2), f"The other factor is {_factor(-r2)}; this has the opposite sign."), (_sh(-r1), "That is the divisor itself."), (_sh(b), f"This uses the middle coefficient. Factor the trinomial: {_factors(-r1, -r2)}."), (f"x² {_pm(-r2)}", "Dividing a quadratic by a linear factor gives a linear result.")]
        expl = f"{_fx(1, b, c)} = {_factors(-r1, -r2)}, so dividing by {_factor(-r1)} leaves {correct}."
    else:
        a, b, c = rng.randint(1, 3), rng.choice([v for v in range(-8, 9) if v]), rng.choice([v for v in range(-9, 10) if v])
        r = rng.choice([v for v in range(-5, 6) if v])
        rem = a * r * r + b * r + c
        prompt = f"What is the remainder when {_fx(a, b, c)} is divided by {_factor(-r)}?"
        val = rem
        expl = f"By the remainder theorem, the remainder is the value of the polynomial at x = {_m(r)}: {_plugged([a, b, c], r)} = {_m(rem)}."
        ds = [(a * r * r - b * r + c, "Evaluate at x = {0}, not {1}.".format(_m(r), _m(-r))), (c, f"That is the value at x = 0. The remainder is the value at x = {_m(r)}."), (-rem, "The size is right, but the sign is wrong."), (rem - c, f"This leaves out the constant term, {_m(c)}.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="factoring", explanation=expl, tags=["polynomials", "remainder"], est=95, verify=f"p({r})={rem}")
    return _text_mc(rng, prompt, correct, ds, subskill="operations", explanation=expl, tags=["polynomials", "division"], est=80, verify=correct)


def poly_zeros(rng, d):
    """Zeros of factored polynomials: list, count, sum."""
    r1 = rng.choice([v for v in range(-9, 10) if v])
    r2 = rng.choice([v for v in range(-9, 10) if v and v != r1])
    if d == "easy":
        prompt = f"What are the zeros of the function f(x) = (x {_pm(-r1)})(x {_pm(-r2)})?"
        correct = f"x = {_m(min(r1, r2))} and x = {_m(max(r1, r2))}"
        if r1 == -r2:
            return poly_zeros(rng, d)
        ds = [(f"x = {_m(-max(r1, r2))} and x = {_m(-min(r1, r2))}", f"x {_pm(-r1)} is 0 at x = {_m(r1)}, not at x = {_m(-r1)}."), (f"x = {_m(r1)} only", "Both factors give a zero."), (f"x = {_m(r1 + r2)}", "That is the sum of the zeros, not a zero."), (f"x = {_m(r1 * r2)}", "That is the product of the zeros.")]
        expl = f"Set each factor to 0: x = {_m(r1)} or x = {_m(r2)}."
        return _text_mc(rng, prompt, correct, ds, subskill="factoring", explanation=expl, tags=["polynomials", "zeros"], est=70, verify=correct)
    if d == "medium":
        r3 = rng.choice([v for v in range(-9, 10) if v not in (r1, r2)])
        dup = rng.random() < 0.4
        if dup:
            r3 = rng.choice([v for v in range(-9, 10) if v and v not in (r1, r2)])
            roots, power = rng.choice([([r1, r2], 2), ([r1, r2], 3), ([0, r1, r2], 2), ([0, r1, r2], 3), ([r1, r2, r3], 2), ([0, r1, r2, r3], 2)])
            twice = rng.choice(roots)
            parts = "".join(_factor(-r) + ({2: "²", 3: "³"}[power] if r == twice else "") for r in roots)
            val, degree = len(roots), len(roots) + power - 1
            prompt = f"How many distinct real zeros does the function f(x) = {parts} have?"
            named = [_m(r) for r in roots]
            expl = f"Each different factor gives one zero, whatever its power. The zeros are {', '.join(named[:-1])}{',' if val > 2 else ''} and {named[-1]}: {val} distinct zeros."
            ds = [(degree, f"This counts the zero {_m(twice)} {power} times. It is one zero."), (val - 1, "Every different factor gives a zero, the one with the power too." if 0 not in roots else "The factor x gives a zero as well, 0."),
                  (degree - 1 if degree - 1 != val else degree + 1, f"Count the different factors; there are {val}."), (degree + 1, "The number of zeros cannot be greater than the degree.")]
        else:
            prompt = f"What is the sum of the zeros of the function f(x) = {_factors(-r1, -r2, -r3)}?"
            val = r1 + r2 + r3
            expl = f"The zeros are {_m(r1)}, {_m(r2)}, {_m(r3)}; their sum is {_m(val)}."
            ds = [(-val, f"This adds {_m(-r1)}, {_m(-r2)}, and {_m(-r3)}. The zeros have the opposite signs."), (r1 * r2 * r3, "That is the product of the zeros."), (r1 + r2, f"This leaves out the zero {_m(r3)}."), (r2 + r3, f"This leaves out the zero {_m(r1)}."),
                  (abs(r1) + abs(r2) + abs(r3), "Keep the signs of the zeros.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="factoring", explanation=expl, tags=["polynomials", "zeros"], est=80, verify=f"val={val}")
    a = rng.choice([2, 3, 4, 5])
    p = rng.choice([v for v in range(-7, 8) if v and math.gcd(abs(v), a) == 1])
    c = rng.randint(1, 9)
    if Fraction(p, a) == -r1:
        return poly_zeros(rng, d)
    prompt = f"The function f is defined by f(x) = ({_lin(a, -p)})(x {_pm(-r1)})(x² + {c}). How many real zeros does f have, and what is their sum?"
    s = Fraction(p, a) + r1
    correct = f"2 real zeros with sum {num_str(s)}"
    ds = [(f"3 real zeros with sum {num_str(s)}", f"x² + {c} is never 0, because x² is never negative."), (f"4 real zeros with sum {num_str(s)}", f"x² + {c} is never 0, because x² is never negative."), (f"2 real zeros with sum {num_str(Fraction(a, p) + r1)}", "The zero of {0} is {1}, not {2}.".format(_lin(a, -p), num_str(Fraction(p, a)), num_str(Fraction(a, p)))), (f"2 real zeros with sum {num_str(-s)}", "Sign slip on the zeros.")]
    expl = f"The first two factors are 0 at x = {num_str(Fraction(p, a))} and at x = {_m(r1)}. The factor x² + {c} is never 0. So there are 2 real zeros, and their sum is {num_str(s)}."
    return _text_mc(rng, prompt, correct, ds, subskill="factoring", explanation=expl, tags=["polynomials", "zeros"], est=100, verify=correct)


# ---- ratios_percentages_units ------------------------------------------- #
def rp_tax_tip(rng, d):
    """Sales tax / tip / discount money problems."""
    name = rng.choice(NAMES)
    if d == "easy":
        P = rng.choice([v for v in range(8, 121) if v != 100])
        kind = rng.choice(["tax", "tip"])
        t = rng.choice([4, 5, 6, 7, 8, 9, 10] if kind == "tax" else [10, 12, 15, 18, 20, 25])
        val = Fraction(P * (100 + t), 100)
        prompt = f"{name}'s {'restaurant bill' if kind == 'tip' else 'purchase'} comes to ${P}. If {name} {'leaves a' if kind == 'tip' else 'pays'} {t}% {kind}, what is the total amount paid, in dollars?"
        expl = f"{t}% of ${P} is {_money(Fraction(P * t, 100))}. The total is ${P} + {_money(Fraction(P * t, 100))} = {_money(val)}."
        ds = [(Fraction(P * t, 100), f"That is the {kind} alone, not the total."), (P + t, "Percent of the bill, not a flat ${0}.".format(t)), (Fraction(P * (100 - t), 100), "A {0} is added, not subtracted.".format(kind))]
    elif d == "medium":
        t = rng.randint(4, 10)
        P = rng.randint(30, 160)      # a jacket's price: large enough that every wrong answer is a sensible amount
        total = Fraction(P * (100 + t), 100)
        prompt = f"After a {t}% sales tax was added, {name} paid {_money(total)} for a jacket. What was the price of the jacket before tax, in dollars?"
        val = P
        expl = f"total = price × (1 + {t}/100), so price = {_money(total)} ÷ {1 + t / 100:.2f} = {_money(P)}."
        ds = [(total * Fraction(100 - t, 100), f"This takes {t}% off the total. The tax was {t}% of the smaller price before tax, so divide by {1 + t / 100:.2f}."), (total - t, "The tax is a percent, not ${0}.".format(t)), (total, "That is the total with tax."), (total * Fraction(t, 100), f"That is {t}% of the total, not the price.")]
    else:
        P = rng.randint(4, 40) * 5
        dpct = rng.choice([10, 15, 20, 25, 30, 40])
        t = rng.choice([5, 6, 8, 10])
        val = Fraction(P * (100 - dpct) * (100 + t), 10000)
        if (val * 100).denominator != 1:                 # a price ends in whole cents
            return rp_tax_tip(rng, d)
        prompt = f"A coat with a list price of ${P} is on sale for {dpct}% off, and a {t}% sales tax is applied to the sale price. What is the final cost, in dollars?"
        expl = (f"{100 - dpct}% of ${P} is left after the discount: {_money(Fraction(P * (100 - dpct), 100))}. The tax makes that {100 + t}% as much: "
                f"{_money(Fraction(P * (100 - dpct), 100))} × {(100 + t) / 100:.2f} = {_money(val)}.")
        ds = [(Fraction(P * (100 - dpct + t), 100), "Apply the tax to the sale price; percents don't simply combine."), (Fraction(P * (100 - dpct), 100), "That is the sale price before tax."), (Fraction(P * (100 + t), 100), "That is the list price with tax; the discount is missing."), (Fraction(P * (100 - dpct) * (100 - t), 10000), "Tax is added, not subtracted.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="percent_change", explanation=expl, tags=["percent", "money"], est=75 if d == "easy" else 95, fmt=lambda v: _money(v), qtype="multi_step_math" if d == "hard" else "multiple_choice", verify=f"val={num_str(val)}")


# item, unit, package sizes, and the lowest and highest price of one unit in cents
_PACKAGES = [("cereal", "ounce", (8, 10, 12, 16, 18, 20, 24, 32), 20, 45), ("juice", "liter", (2, 3, 4, 5, 6), 120, 350),
             ("rice", "pound", (2, 3, 5, 10, 15, 20, 25), 80, 250), ("coffee", "ounce", (8, 10, 12, 16, 20, 24, 32, 40), 50, 125),
             ("detergent", "liter", (2, 3, 4, 5, 6, 8), 200, 500), ("trail mix", "ounce", (6, 8, 10, 12, 16, 20, 24, 32), 35, 90),
             ("coffee", "pound", (2, 3, 4, 5, 10), 700, 1400)]


def rp_best_deal(rng, d):
    """Unit prices and comparing rates (text + numeric)."""
    item, unit, sizes, low, high = rng.choice(_PACKAGES)
    if d == "easy":
        q = rng.choice(sizes)
        per = Fraction(rng.randrange(low, high + 1, 5), 100)
        price = per * q
        prompt = f"A {q}-{unit} package of {item} costs {_money(price)}. What is the price per {unit}?"
        val = per
        expl = f"{_money(price)} ÷ {q} = {_money(per)} per {unit}."
        ds = [(price * q, "Divide the price by the quantity; don't multiply."), (Fraction(q, 1) / price, f"That is the number of {unit}s for a dollar."), (price, "That is the price of the whole package.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="unit_rate", explanation=expl, tags=["ratio", "unit-price"], est=70, fmt=lambda v: _money(v), verify=f"per={num_str(per)}")
    sizes = sorted(rng.sample(sizes, 4))
    base = Fraction(rng.randrange(low, high + 1, 5), 100)
    pers = [base + Fraction(rng.choice([-9, -6, -3, 3, 6, 9]), 100) for _ in sizes]
    best = min(range(4), key=lambda i: pers[i])
    if len({p for p in pers}) < 4:
        return rp_best_deal(rng, d)
    options = [(s, pers[i] * s) for i, s in enumerate(sizes)]
    if d == "medium":
        prompt = f"Four packages of {item} are priced as follows: " + "; ".join(f"{s} {unit}s for {_money(p)}" for s, p in options) + f". Which package has the lowest price per {unit}?"
        correct = f"{sizes[best]} {unit}s for {_money(options[best][1])}"
        ds = [(f"{s} {unit}s for {_money(p)}", f"Its unit price is {_money(pers[i])} per {unit}, higher than {_money(pers[best])}.") for i, (s, p) in enumerate(options) if i != best]
        expl = f"Compute each price per {unit}: " + ", ".join(_money(p) for p in pers) + f". The lowest is {_money(pers[best])}."
        return _text_mc(rng, prompt, correct, ds, subskill="unit_rate", explanation=expl, tags=["ratio", "unit-price", "compare"], est=95, verify=f"best={sizes[best]}")
    i, j = rng.sample(range(4), 2)
    diff = abs(pers[i] - pers[j])
    prompt = (f"A {sizes[i]}-{unit} package of {item} costs {_money(options[i][1])} and a {sizes[j]}-{unit} package costs {_money(options[j][1])}. "
              f"Per {unit}, how much more, in dollars, does the package with the higher unit price cost?")
    val = diff
    expl = f"Unit prices: {_money(pers[i])} and {_money(pers[j])}; the difference is {_money(diff)}."
    ds = [(abs(options[i][1] - options[j][1]), "Compare prices per {0}, not package prices.".format(unit)), (pers[i], "That is one unit price, not the difference."), (pers[j], "That is one unit price, not the difference.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="unit_rate", explanation=expl, tags=["ratio", "unit-price"], est=100, fmt=lambda v: _money(v), qtype="multi_step_math", verify=f"diff={num_str(diff)}")


# ---- proportions ------------------------------------------------------------ #
def pr_shadow(rng, d):
    """Similar triangles in context: shadows, ramps, scale models."""
    if d == "easy":
        h1 = rng.randint(2, 8)
        s1 = rng.choice([h1 * 2, h1 * 3] + ([h1 * 3 // 2] if h1 % 2 == 0 else []))
        h2 = h1 * rng.choice([2, 3, 4, 5])
        s2 = s1 * h2 // h1
        prompt = f"At the same time of day, a {h1}-meter pole casts a {s1}-meter shadow and a tree casts a {s2}-meter shadow. How tall is the tree, in meters?"
        val = h2
        expl = f"Set up {h1}/{s1} = h/{s2}: h = {h1}·{s2}/{s1} = {h2}."
        ds = [(Fraction(s1 * s2, h1), "The proportion is upside down; the tree is shorter than its shadow, like the pole."), (h1 + (s2 - s1), f"This adds {s2 - s1}. The tree's shadow is {h2 // h1} times as long as the pole's, so multiply."), (s2, "That is the tree's shadow, not its height.")]
    elif d == "medium":
        hgt = rng.randint(2, 5)
        b1 = rng.randint(2 * hgt, 24)                        # a ramp is not steep
        mult = rng.choice([2, 3, 4, 5])
        b2 = b1 * mult
        prompt = f"A ramp rises {hgt} feet over a horizontal distance of {b1} feet. A longer ramp with the same slope covers a horizontal distance of {b2} feet. How many feet does the longer ramp rise?"
        val = hgt * mult
        expl = f"Same slope means similar triangles: rise/run is constant, {hgt}/{b1} = r/{b2}, so r = {hgt * mult}."
        ds = [(hgt + (b2 - b1), f"This adds {b2 - b1}. The distance is {mult} times as long, so the rise is {mult} times as high."), (b2, "That is the horizontal distance."), (hgt * mult + hgt, f"This multiplies by {mult + 1}; {b2} is {mult} times {b1}."), (Fraction(b1 * b2, hgt), "The proportion is upside down.")]
    else:
        # a person h1 feet tall, d1 feet from the light, with a shadow of s feet: H = h1 (d1 + s)/s, whole and as tall as a streetlight
        h1, d1, s = rng.choice([(h, far, s) for h in (4, 5, 6) for far in range(4, 31) for s in range(2, 13)
                                if h * (far + s) % s == 0 and 10 <= h * (far + s) // s <= 30])
        H = h1 * (d1 + s) // s
        prompt = (f"A person {h1} feet tall stands {d1} feet from the base of a streetlight and casts a shadow {_count(s, 'feet')} long. "
                  f"How tall is the streetlight, in feet?")
        val = H
        expl = f"Similar triangles: H/({d1} + {s}) = {h1}/{s}, so H = {h1}·{d1 + s}/{s} = {H}."
        ds = [(Fraction(h1 * d1, s), "The light's triangle has base {0} + {1}, not {0}.".format(d1, s)), (h1 + d1, "Use similar triangles, not addition."), (Fraction(h1 * s, d1 + s), "The proportion is upside down; the streetlight is taller than the person.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="scaling", explanation=expl, qtype="multi_step_math", tags=["proportion", "similar", "shadow"], est=105, verify=f"H={H}")
    return _numeric_mc(rng, prompt, val, ds, subskill="scaling", explanation=expl, tags=["proportion", "similar"], est=80, verify=f"val={val}")


def pr_fuel(rng, d):
    """Fuel/consumption rates and multi-step proportional reasoning."""
    if d == "easy":
        mpg = rng.randint(18, 45)
        g = rng.randint(2, 15)
        prompt = f"A car travels {mpg} miles on each gallon of gasoline. How many miles can it travel on {g} gallons?"
        val = mpg * g
        expl = f"{mpg} miles/gallon × {g} gallons = {val} miles."
        ds = [(Fraction(mpg, g), "Multiply the rate by the gallons; don't divide."), (mpg + g, "Multiply, don't add."), (val + mpg, f"That is the distance on {g + 1} gallons."), (g, "That is the fuel, not the distance.")]
    elif d == "medium":
        mpg = rng.randint(18, 45)
        miles = mpg * rng.randint(3, 20)
        price = rng.choice([Fraction(k, 100) for k in range(280, 460, 10)])
        gallons = miles // mpg
        val = price * gallons
        prompt = f"A car gets {mpg} miles per gallon. Gasoline costs {_money(price)} per gallon. How much does the gasoline for a {miles}-mile trip cost, in dollars?"
        expl = f"Gallons needed: {miles} ÷ {mpg} = {gallons}; cost = {gallons} × {_money(price)} = {_money(val)}."
        ds = [(price * miles, "Convert miles to gallons before pricing."), (Fraction(gallons), "That is the number of gallons, not the cost."), (price * mpg, "Use the gallons for the trip, not the miles per gallon."), (val + price, f"That is the cost of {gallons + 1} gallons.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="scaling", explanation=expl, qtype="multi_step_math", tags=["proportion", "rate", "fuel"], est=95, fmt=lambda v: _money(v), verify=f"cost={num_str(val)}")
    else:
        rate_n, rate_d = rng.randint(2, 9), rng.randint(2, 9)
        if rate_n == rate_d:
            rate_d += 1
        t = rng.randint(3, 12) * rate_d
        used = rate_n * (t // rate_d)
        tank = used + rng.randint(5, 40)
        prompt = (f"A generator uses {rate_n} gallons of fuel every {rate_d} hours. It starts with a full {tank}-gallon tank and runs for {t} hours. "
                  f"How many gallons of fuel remain?")
        val = tank - used
        expl = f"Fuel used: {rate_n}/{rate_d} × {t} = {used} gallons; remaining = {tank} − {used} = {val}."
        ds = [(used, "That is the fuel used, not what remains."), (tank - rate_n * t, f"This takes away {rate_n} gallons every hour, not every {rate_d} hours."), (tank - Fraction(t * rate_d, rate_n), f"The rate is {rate_n} gallons per {rate_d} hours, not the reverse."),
              (tank - t // rate_d, f"This takes away 1 gallon every {rate_d} hours, not {rate_n}."), (tank - t, "This takes away 1 gallon every hour."), (tank + used, "The fuel used is taken away, not added.")]
        ds = [(v, why) for v, why in ds if v > 0]
        return _numeric_mc(rng, prompt, val, ds, subskill="scaling", explanation=expl, qtype="multi_step_math", tags=["proportion", "rate", "fuel"], est=100, verify=f"left={val}")
    return _numeric_mc(rng, prompt, val, ds, subskill="direct_proportion", explanation=expl, tags=["proportion", "rate", "fuel"], est=65, verify=f"val={val}")


# ---- data_analysis ----------------------------------------------------------- #
def da_interval_table(rng, d):
    """Grouped-frequency (histogram-style) tables."""
    # what is grouped, who is counted, "have a score of at least {}", one value, interval widths and first values that fit
    head, count_head, who, at_least, one_value, spans = rng.choice([
        ("Score", "Number of students", "students", "have a score of at least {}", "score", [(5, 75), (5, 70), (10, 50), (10, 40), (20, 0)]),
        ("Commute (minutes)", "Number of workers", "workers", "have a commute of at least {} minutes", "commute", [(5, 0), (10, 0), (5, 10), (10, 10), (20, 0)]),
        ("Price (dollars)", "Number of items", "items", "have a price of at least {} dollars", "price", [(5, 0), (10, 0), (10, 20), (20, 0), (20, 20)]),
        ("Age (years)", "Number of members", "members", "are at least {} years old", "age", [(5, 10), (10, 10), (10, 20), (5, 20), (20, 0)])])
    width, start = rng.choice(spans)
    k = 5
    labels = [f"{start + i * width}–{start + (i + 1) * width - 1}" for i in range(k)]
    freqs = [rng.randint(2, 14) for _ in range(k)]
    N = sum(freqs)
    stim = _table("Frequency table", [head, count_head], [[l, f] for l, f in zip(labels, freqs)])
    groups = f"The table groups {N} {who} by {one_value}."
    if d == "easy":
        i = rng.randrange(1, k)
        val = sum(freqs[i:])
        prompt = f"{groups} How many {who} {at_least.format(start + i * width)}?"
        expl = f"Add the frequencies of the intervals from {labels[i]} upward: {' + '.join(map(str, freqs[i:]))} = {val}."
        ds = [(sum(freqs[:i]), f"That is the number of {who} in the intervals below {start + i * width}."), (freqs[i], f"That is only the interval {labels[i]}. Include the higher ones too." if i < k - 1 else f"That is the interval {labels[i]}."), (val + freqs[i - 1], "The interval {0} is below the cutoff.".format(labels[i - 1])), (N, f"That is the number of all {who}.")]
    elif d == "medium":
        cums = [sum(freqs[:i + 1]) for i in range(k)]
        if 2 * cums[k // 2] == N or any(2 * c == N for c in cums):     # the two middle values would lie in two intervals
            return da_interval_table(rng, d)
        med_i = next(i for i in range(k) if 2 * cums[i] > N)
        prompt = f"{groups} In which interval does the median {one_value} lie?"
        correct = labels[med_i]
        middle = f"the {util.ordinal(N // 2 + 1)}" if N % 2 else f"between the {util.ordinal(N // 2)} and the {util.ordinal(N // 2 + 1)}"
        ds = [(labels[j], f"The intervals up to {labels[j]} hold {cums[j]} of the {N} values, " + ("not yet half of them." if j < med_i else "but the half is already reached before this one.")) for j in range(k) if j != med_i]
        expl = f"In order, the median is {middle} of the {N} values. Adding up the frequencies gives {', '.join(map(str, cums))}, so the middle falls in the interval {correct}."
        return _text_mc(rng, prompt, correct, ds, subskill="tables", explanation=expl, qtype="data_interpretation", tags=["data", "table", "histogram", "median"], est=95, stimulus=stim, verify=f"median interval {correct}")
    else:
        i = rng.randrange(k)
        pct = _rounded(Fraction(100 * freqs[i], N))
        prompt = f"{groups} Approximately what percent of the {who} are in the interval {labels[i]}?"
        val = pct
        expl = f"{freqs[i]}/{N} × 100 {_is(Fraction(100 * freqs[i], N), 0)}%."
        ds = [(freqs[i], "That is the count, not a percent."), (_rounded(Fraction(100 * freqs[i], N - freqs[i])), "Divide by the total {0}, not by the rest.".format(N)), (_rounded(Fraction(100 * sum(freqs[:i + 1]), N)), f"That is the percent of all intervals up to {labels[i]}."), (100 // k, f"That would be an equal share for each of the {k} intervals.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="tables", explanation=expl, qtype="data_interpretation", tags=["data", "table", "histogram", "percent"], est=90, fmt=lambda v: f"{num_str(v)}%", stimulus=stim, verify=f"{freqs[i]}/{N}")
    return _numeric_mc(rng, prompt, val, ds, subskill="tables", explanation=expl, qtype="data_interpretation", tags=["data", "table", "histogram"], est=80, stimulus=stim, verify=f"val={val}")


# What each table of _DA_CTX is about when it has two columns, and the pairs that can divide it.
_DA_SPLIT = {"tickets": ("the number of tickets sold on each of {n} days", (("Online", "At the door"), ("Matinee", "Evening"), ("Adult", "Student"))),
             "borrowed books": ("the number of books borrowed from a library in each of {n} months", (("Fiction", "Nonfiction"), ("Adults", "Children"))),
             "bikes": ("the number of bikes that each of {n} stores sold", (("New", "Used"), ("Online", "In store"), ("Adult", "Child"))),
             "points": ("the number of points that each of {n} teams scored", (("At home", "Away"), ("First half", "Second half"))),
             "cans": ("the number of cans that each of {n} clubs collected", (("Week 1", "Week 2"), ("Soup", "Vegetables"), ("Fruit", "Beans")))}


def da_two_series(rng, d):
    """Tables with two numeric columns: differences, totals, averages, ratios."""
    n = 4 if d == "easy" else 5
    cat, qty, labs, vals, cap, unit = _da_table(rng, n, 10, 80)
    vals2 = [rng.randint(10, 80) for _ in labs]
    what, splits = _DA_SPLIT[unit]
    col1, col2 = rng.choice(splits)
    stim = _table(cap, [cat, col1, col2], [[l, a, b] for l, a, b in zip(labs, vals, vals2)])
    shows = f"The table shows {what.format(n=n)}, in two parts. The values add up to {sum(vals) + sum(vals2)}."
    totals = [a + b for a, b in zip(vals, vals2)]
    if d == "easy":
        i = rng.randrange(n)
        val = totals[i]
        prompt = f"{shows} What is the total of the two parts for {labs[i]}?"
        expl = f"{vals[i]} + {vals2[i]} = {val}."
        ds = [(abs(vals[i] - vals2[i]), "Add the two columns; don't subtract."), (vals[i], f"That is only the “{col1}” value."), (vals2[i], f"That is only the “{col2}” value."), (sum(vals), f"That is the total of the “{col1}” column.")]
    elif d == "medium":
        diffs = [a - b for a, b in zip(vals, vals2)]
        i = max(range(n), key=lambda k: diffs[k])
        # Draw again on a tie, and when no row's first column is the larger: "exceeds by
        # the greatest amount" has no answer if nothing exceeds.
        if sorted(diffs)[-1] == sorted(diffs)[-2] or max(diffs) <= 0:
            return da_two_series(rng, d)
        prompt = f"{shows} For which {cat.lower()} does the “{col1}” value exceed the “{col2}” value by the greatest amount?"
        correct = labs[i]
        ds = [(labs[j], f"For {labs[j]} the difference is {vals[j]} − {vals2[j]} = {_m(diffs[j])}, which is not the greatest.") for j in range(n) if j != i]
        expl = f"Subtract the “{col2}” value from the “{col1}” value in each row. The greatest difference is {vals[i]} − {vals2[i]} = {diffs[i]}, for {labs[i]}."
        return _text_mc(rng, prompt, correct, ds, subskill="tables", explanation=expl, qtype="data_interpretation", tags=["data", "table", "two-series"], est=85, stimulus=stim, verify=f"{correct}")
    else:
        s1, s2 = sum(vals), sum(vals2)
        kind = rng.choice(["mean_diff", "pct"])
        if kind == "mean_diff":
            val = Fraction(s1 - s2, n)
            prompt = f"{shows} What is the mean of the “{col1}” values minus the mean of the “{col2}” values?"
            expl = f"The two means are {s1}/{n} and {s2}/{n}. Their difference is ({s1} − {s2})/{n} = {_dec(val).replace('-', '−')}."
            ds = [(s1 - s2, "Divide the difference in totals by {0}.".format(n)), (Fraction(s2 - s1, n), "The order of subtraction is reversed."), (Fraction(s1, n), "That is the mean of one column, not the difference."), (Fraction(s1 - s2, 2 * n), f"Each column has {n} values, so divide by {n}, not by {2 * n}.")]
            fmt = lambda v: num_str(_rounded(v, 2))
        else:
            pct = _rounded(Fraction(100 * s1, s1 + s2))
            val = pct
            if abs(pct - 50) < 4:              # 50% and the other column's share are among the wrong answers
                return da_two_series(rng, d)
            prompt = f"{shows} Approximately what percent of the sum of all the values in the table is in the “{col1}” column?"
            expl = f"The “{col1}” column adds up to {s1}, and {s1}/({s1} + {s2}) × 100 {_is(Fraction(100 * s1, s1 + s2), 0)}%."
            ds = [(_rounded(Fraction(100 * s1, s2)), "Divide by the grand total, not by the other column."), (100 - pct, f"That is the share of the “{col2}” column."), (50, "That would need two columns with equal totals."), (s1, "That is the total of the column, not a percent.")]
            fmt = lambda v: f"{num_str(v)}%"
        return _numeric_mc(rng, prompt, val, ds, subskill="tables", explanation=expl, qtype="data_interpretation", tags=["data", "table", "two-series"], est=100, fmt=fmt, stimulus=stim, verify=f"s1={s1},s2={s2}")
    return _numeric_mc(rng, prompt, val, ds, subskill="tables", explanation=expl, qtype="data_interpretation", tags=["data", "table", "two-series"], est=70, stimulus=stim, verify=f"val={val}")


# ---- statistics -------------------------------------------------------------- #
def st_compare_tables(rng, d):
    """Two distributions summarized as value/count tables: compare mean, SD, spread (text)."""
    values = list(range(1, 6)) if d != "hard" else list(range(10, 60, 10))
    tight = [rng.randint(0, 1), rng.randint(2, 4), rng.randint(6, 10), rng.randint(2, 4), rng.randint(0, 1)]
    wide = [rng.randint(4, 8), rng.randint(1, 3), rng.randint(0, 2), rng.randint(1, 3), rng.randint(4, 8)]
    a_is_tight = rng.random() < 0.5
    A, B = (tight, wide) if a_is_tight else (wide, tight)
    rows = [[v, a, b] for v, a, b in zip(values, A, B)]
    stim = _table("Number of responses by value", ["Value", "Group A", "Group B"], rows)
    tight_name, wide_name = ("A", "B") if a_is_tight else ("B", "A")
    if d == "easy":
        prompt = f"The table shows how many responses in two groups took each value (Group A: {sum(A)} responses, Group B: {sum(B)}). Which group's data has the greater standard deviation?"
        correct = f"Group {wide_name}, because its responses are spread farther from the center."
        ds = [(f"Group {tight_name}, because its responses cluster near the center.", "Values close to the center make the standard deviation smaller."), (f"Group {tight_name}, because it has more responses at a single value.", "A tall peak at the center indicates less spread."), ("The groups have the same standard deviation, because they have the same values.", "The frequencies differ, so the spreads differ."), (f"Group {wide_name}, because its mean is larger.", "Standard deviation measures spread, not the size of the mean.")]
        expl = f"Group {wide_name} has many responses at the extreme values and few in the middle, so its spread (standard deviation) is larger."
    elif d == "medium":
        meanA = Fraction(sum(v * a for v, a in zip(values, A)), sum(A))
        meanB = Fraction(sum(v * b for v, b in zip(values, B)), sum(B))
        prompt = f"The table shows how many responses in two groups took each value (Group A: {sum(A)} responses, Group B: {sum(B)}). Which statement about the means and standard deviations is true?"
        rel = "greater than" if meanA > meanB else "less than" if meanA < meanB else "equal to"
        correct = f"The mean of Group A is {rel} the mean of Group B, and Group {wide_name} has the larger standard deviation."
        ds = [(f"The mean of Group A is {rel} the mean of Group B, and Group {tight_name} has the larger standard deviation.", f"Group {tight_name}'s data clusters near the center, so its standard deviation is smaller."),
              (f"The mean of Group A is {'less than' if meanA > meanB else 'greater than'} the mean of Group B, and Group {wide_name} has the larger standard deviation.", f"Mean A {_is(meanA)}, and mean B {_is(meanB)}."),
              (f"The two groups have the same mean and the same standard deviation.", "At least the spreads differ: one group clusters, the other does not."),
              (f"Group {wide_name} has the larger standard deviation because it has more total responses.", f"Spread depends on distances from the center, not on the number of responses.")]
        expl = f"Mean A {_is(meanA)}, and mean B {_is(meanB)}. Group {wide_name} has many responses far from its mean, so its standard deviation is larger."
    else:
        which, shift, c = rng.choice("AB"), rng.random() < 0.5, rng.choice([2, 3, 4, 5, 10])
        does = f"increased by {c}" if shift else f"multiplied by {c}"
        prompt = f"The table shows how many responses in two groups took each value (Group A: {sum(A)} responses, Group B: {sum(B)}). If every value in Group {which} were {does}, how would its mean and standard deviation change?"
        both, mean_only, sd_only, none = (f"Both the mean and the standard deviation would be {does}.", f"The mean would be {does}, and the standard deviation would not change.",
                                          f"The mean would not change, and the standard deviation would be {does}.", "Neither the mean nor the standard deviation would change.")
        correct = mean_only if shift else both
        ds = [(both, "The distances between the values stay the same, so the standard deviation does too.") if shift else (mean_only, f"The distances between the values are multiplied by {c} too, so the spread grows."),
              (sd_only, f"The mean moves with the values: it is {does} as well."), (none, f"The mean moves with the values: it is {does} as well.")]
        expl = ("Adding the same number to every value moves the whole distribution. The mean moves by that number, and the distances from the mean, which the standard deviation measures, stay the same."
                if shift else f"Multiplying every value by {c} multiplies the mean by {c}. It also multiplies every distance from the mean by {c}, and with it the standard deviation.")
    return _text_mc(rng, prompt, correct, ds, subskill="spread", explanation=expl, qtype="data_interpretation", tags=["statistics", "table", "standard-deviation"], est=90, stimulus=stim, verify=f"wide={wide_name}")


def st_outlier_effect(rng, d):
    """How an outlier changes mean vs median (numeric and text)."""
    n = rng.choice([5, 7])
    data = sorted(_data_list(rng, n, 10, 40))
    data[-1] += (n - sum(data) % n) % n
    s = sum(data)
    mean = s // n
    med = data[n // 2]
    out = max(data) + rng.randint(30, 80)
    new_data = sorted(data + [out])
    new_mean = Fraction(s + out, n + 1)
    new_med = Fraction(new_data[n // 2] + new_data[n // 2 + 1], 2)
    shown = ", ".join(map(str, data))
    if d == "easy":
        prompt = f"The data set {shown} has mean {mean} and median {med}. If the value {out} is added to the set, which statistic changes by more?"
        by_mean, by_med = new_mean - mean, new_med - med
        if abs(by_mean - by_med) < 1 or (new_mean * 10).denominator != 1:
            return st_outlier_effect(rng, d)
        says = {"mean": f"The mean, which increases from {mean} to {_dec(new_mean)}.", "median": f"The median, which increases from {med} to {_dec(new_med)}."}
        more, less = ("mean", "median") if by_mean > by_med else ("median", "mean")
        correct = says[more]
        sizes = f"The mean rises by {_dec(by_mean)} and the median by {_dec(by_med)}."
        ds = [(says[less], sizes), ("Both change by the same amount.", sizes), (f"The median, which increases from {med} to {out}.", f"The median is the middle of the ordered values, {_dec(new_med)}; it does not jump to the new value."),
              ("Neither changes, because one value cannot affect a statistic.", sizes)]
        expl = (f"The new mean is ({s} + {out})/{n + 1} = {_dec(new_mean)}. With {n + 1} values, the new median is halfway between {new_data[n // 2]} and {new_data[n // 2 + 1]}, or {_dec(new_med)}. {sizes}"
                + (" An outlier usually moves the mean more, but here the two middle values lie far apart." if more == "median" else ""))
        return _text_mc(rng, prompt, correct, ds, subskill="mean_median_mode", explanation=expl, tags=["statistics", "outlier"], est=85, verify=f"mean {mean}->{num_str(new_mean)}, median {med}->{num_str(new_med)}")
    if d == "medium":
        prompt = f"The data set {shown} has mean {mean}. If the value {out} is added, by how much does the mean increase?"
        val = new_mean - mean
        expl = f"New mean = ({s} + {out})/{n + 1} = {num_str(new_mean)}; increase = {num_str(new_mean)} − {mean} = {num_str(val)}."
        ds = [(out - mean, f"That is how far {out} lies above the old mean. The {n + 1} values share it."), (Fraction(out, n + 1), f"This divides {out} by {n + 1} but leaves out the change in the count of the other values."), (new_mean, "That is the new mean, not the increase."), (Fraction(out - mean, n), f"There are {n + 1} values now, not {n}.")]
        fmt = lambda v: num_str(_rounded(v, 2))
        if fmt(val) != num_str(val):
            # The key is shown rounded (43/6 -> 7.17), so the stem must ask for that.
            prompt += " (Round to the nearest hundredth.)"
            expl = f"{expl[:-1]} ≈ {fmt(val)}."
        return _numeric_mc(rng, prompt, val, ds, subskill="mean_median_mode", explanation=expl, tags=["statistics", "outlier"], est=90, fmt=fmt, verify=f"inc={num_str(val)}")
    prompt = f"A data set of {n} values, {shown}, is extended by one value x. For what value of x will the mean of the new data set equal {mean + rng.randint(2, 6)}?"
    target = int(prompt.split("equal ")[1].rstrip("?"))
    val = target * (n + 1) - s
    expl = f"Required total = {target} × {n + 1} = {target * (n + 1)}; x = {target * (n + 1)} − {s} = {val}."
    ds = [(target, "x must be well above the target mean to pull it up."), (target * n - s, "Use the new count {0}.".format(n + 1)), (target * (n + 1), "That is the required total, not x."), (target - mean, "That is how much the mean has to rise.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="mean_median_mode", explanation=expl, tags=["statistics", "mean"], est=95, verify=f"x={val}")


def st_quartiles(rng, d):
    """Quartiles, interquartile range, and box-plot reasoning."""
    n = 8 if d != "hard" else 12
    data = sorted(_data_list(rng, n, 2, 60))
    half = n // 2
    lower, upper = data[:half], data[half:]
    q1 = Fraction(lower[half // 2 - 1] + lower[half // 2], 2)
    q3 = Fraction(upper[half // 2 - 1] + upper[half // 2], 2)
    med = Fraction(data[half - 1] + data[half], 2)
    shown = ", ".join(map(str, rng.sample(data, n)))
    if d == "easy":
        which = rng.choice(["first", "third"])
        val = q1 if which == "first" else q3
        prompt = f"What is the {which} quartile of the data set {shown}?"
        expl = f"Order the data: {', '.join(map(str, data))}. The median is {num_str(med)}; the {which} quartile is the median of the {'lower' if which == 'first' else 'upper'} half: {num_str(val)}."
        ds = [(q3 if which == "first" else q1, f"That is the {'third' if which == 'first' else 'first'} quartile."), (med, "That is the median (second quartile)."), (data[0] if which == "first" else data[-1], f"That is the {'least' if which == 'first' else 'greatest'} value, not a quartile."), (Fraction((data[0] if which == "first" else data[-1]) + med, 2), f"The quartile is the median of the {'lower' if which == 'first' else 'upper'} half of the values, not a point halfway along the scale.")]
    elif d == "medium":
        prompt = f"What is the interquartile range of the data set {shown}?"
        val = q3 - q1
        expl = f"Ordered: {', '.join(map(str, data))}. Q1 = {num_str(q1)}, Q3 = {num_str(q3)}; IQR = {num_str(q3)} − {num_str(q1)} = {num_str(val)}."
        ds = [(data[-1] - data[0], "That is the range, not the interquartile range."), (q3, "That is the third quartile alone. Subtract the first quartile from it."), (med, "That is the median."), (Fraction(data[-1] - data[0], 2), "The IQR is Q3 − Q1, not half the range.")]
    else:
        fence_hi = q3 + Fraction(3, 2) * (q3 - q1)
        if fence_hi.denominator == 1:
            # a cutoff that is itself an integer makes "more than" vs "at least"
            # decide the answer; only use fences strictly between integers
            return st_quartiles(rng, d)
        out = int(fence_hi) + rng.randint(5, 25)
        # Ask about the cutoff of THIS data set: "if added to the set" changed the
        # quartiles themselves, so the keyed fence was no longer the right one.
        prompt = (f"For the data set {shown}, a value is called an outlier if it is more than 1.5 times "
                  f"the interquartile range above the third quartile. Using the quartiles of this data "
                  f"set, what is the least integer that lies above this outlier cutoff?")
        val = int(fence_hi) + 1
        expl = f"Q1 = {num_str(q1)}, Q3 = {num_str(q3)}, IQR = {num_str(q3 - q1)}; fence = {num_str(q3)} + 1.5·{num_str(q3 - q1)} = {num_str(fence_hi)}; the least integer above it is {val}."
        ds = [(int(q3) + 1, "This only adds 1 to the third quartile. Add 1.5 times the interquartile range."), (int(fence_hi) if int(fence_hi) != val else val + 1, "The value must be strictly greater than the fence."), (int(q3 + (q3 - q1)) + 1, "Multiply the IQR by 1.5, not 1."), (data[-1] + 1, "The fence is computed from the quartiles, not the maximum.")]
    fmt = lambda v: num_str(v)
    return _numeric_mc(rng, prompt, val, ds, subskill="spread", explanation=expl, tags=["statistics", "quartiles"], est=85 if d != "hard" else 110, fmt=fmt, verify=f"q1={num_str(q1)},q3={num_str(q3)}")


# ---- probability -------------------------------------------------------------- #
def pb_conditional_words(rng, d):
    """Conditional probability from a verbal description (no table)."""
    total = rng.choice([40, 50, 60, 80, 100, 120])
    a = rng.randint(total // 4, total * 3 // 4)       # in group A
    both = rng.randint(2, a - 2)
    b_only = rng.randint(2, total - a - 1) if total - a - 1 >= 2 else 1
    b = both + b_only
    # who; the first thing they do, the second; "both"; one person and the second thing; those who do not do the first
    who, first, second, do_both, one_second, not_first = rng.choice([
        ("students", "play a sport", "play an instrument", "do both", "plays an instrument", "do not play a sport"),
        ("employees", "work from home", "work part-time", "do both", "works part-time", "do not work from home"),
        ("customers", "bought coffee", "bought a pastry", "bought both", "bought a pastry", "did not buy coffee"),
        ("visitors", "took the tour", "watched the film", "did both", "watched the film", "did not take the tour")])
    desc = f"In a group of {total} {who}, {a} {first}, {b} {second}, and {both} {do_both}."
    if d == "easy":
        prompt = f"{desc} If one of the {who} who {first} is chosen at random, what is the probability that this person also {one_second}?"
        val = Fraction(both, a)
        expl = f"Look only at the {a} who {first}. Of them, {both} also {second}, so the probability is {both}/{a}{f' = {num_str(val)}' if val.denominator != a else ''}."
        ds = [(Fraction(both, total), f"The person is chosen from the {a} who {first}, not from all {total}."), (Fraction(both, b), f"This chooses from those who {second}. The question chooses from those who {first}."), (Fraction(a, total), f"That is the share of all {who} who {first}."), (Fraction(a - both, a), "That is the probability of the opposite.")]
    elif d == "medium":
        neither = total - (a + b - both)
        prompt = f"{desc} If one of the {who} is chosen at random, what is the probability that this person did neither?" if "did" in not_first else \
                 f"{desc} If one of the {who} is chosen at random, what is the probability that this person does neither?"
        val = Fraction(neither, total)
        expl = f"Either or both: {a} + {b} − {both} = {a + b - both}; neither: {total} − {a + b - both} = {neither}; probability {num_str(val)}."
        ds = [(Fraction(total - a - b, total), f"The {both} who are in both groups were subtracted twice; add them back once."), (Fraction(both, total), "That is the probability of both."), (Fraction(a + b - both, total), "That is the probability of at least one of the two."), (Fraction(neither, total - both), f"Divide by all {total}."),
              (Fraction(a - both, total), f"That is the probability for those who {first} and nothing else.")]
    else:
        prompt = f"{desc} If one of the {who} who {not_first} is chosen at random, what is the probability that this person {one_second}?"
        val = Fraction(b - both, total - a)
        expl = f"{total} − {a} = {total - a} {who} {not_first}. Of them, {b} − {both} = {b - both} {second}, so the probability is {b - both}/{total - a}{f' = {num_str(val)}' if val.denominator != total - a else ''}."
        ds = [(Fraction(b, total - a), f"This counts the {both} who are in both groups, but those {first}."), (Fraction(b - both, total), f"The person is chosen from the {total - a} who {not_first}, not from all {total}."), (Fraction(both, total - a), f"The {both} who are in both groups {first}, so none of them can be chosen."), (Fraction(b - both, b), f"This chooses from those who {second}. The question chooses from those who {not_first}."),
              (Fraction(b, total), f"That is the probability for all {total} {who}.")]
    return _numeric_mc(rng, prompt, val, _chances(ds), subskill="simple_probability", explanation=expl, qtype="multi_step_math", tags=["probability", "conditional", "word-problem"], est=95, verify=f"total={total},a={a},b={b},both={both}")


def pb_geometric(rng, d):
    """Geometric probability: areas and lengths."""
    if d == "easy":
        n = rng.randint(5, 14)
        k = rng.randint(2, n - 2)
        prompt = f"A spinner is divided into {n} equal sections, {k} of which are shaded. What is the probability that the spinner lands on a shaded section?"
        val = Fraction(k, n)
        expl = f"{k} of {n} equal sections: {num_str(val)}."
        ds = [(Fraction(n - k, n), "That is the probability of an unshaded section."), (Fraction(k, n - k), f"This divides by the unshaded sections. Divide by all {n}."), (Fraction(1, n), f"That is the probability of one particular section; {k} are shaded."), (Fraction(k, n + 1), "There are {0} sections in all.".format(n)), (Fraction(1, k), f"There are {n} sections, and {k} of them are shaded.")]
    elif d == "medium":
        W, H = rng.randint(6, 20), rng.randint(6, 20)
        w, h = rng.randint(2, W - 1), rng.randint(2, H - 1)
        prompt = f"A point is chosen at random inside a rectangle that is {W} by {H}. A smaller rectangle {w} by {h} lies inside it. What is the probability that the point lies inside the smaller rectangle?"
        val = Fraction(w * h, W * H)
        expl = f"Probability = area of small/area of large = {w * h}/{W * H} = {num_str(val)}."
        ds = [(Fraction(2 * (w + h), 2 * (W + H)), "Use areas, not perimeters."), (Fraction(w, W), "Use both dimensions (areas)."), (Fraction(W * H - w * h, W * H), "That is the probability of a point outside the small rectangle."), (Fraction(h, H), "Use both dimensions (areas).")]
    else:
        r = rng.randint(2, 30)
        kind = rng.choice(["circle_in_rectangle"] * 5 + ["circle_in_square", "square_in_circle", "semicircle"])
        if kind == "circle_in_rectangle":
            r = rng.randint(2, 8)
            W, H = 2 * r + rng.randint(1, 10), 2 * r + rng.randint(0, 8)
            prompt = f"A circle of radius {r} lies inside a rectangle that is {W} by {H}. If a point is chosen at random inside the rectangle, what is the probability that it lies inside the circle, in terms of π?"
            share = Fraction(r * r, W * H)
            correct = _t(share, "π")
            ds = [(_t(Fraction(2 * r, W * H), "π"), "This uses the circumference of the circle, not its area."), (num_str(share), "The area of the circle is πr², so the answer has π in it."),
                  (f"1 − {correct}", "That is the probability of a point outside the circle."), (_t(Fraction(r * r, 2 * (W + H)), "π"), "This divides by the perimeter of the rectangle, not by its area.")]
            expl = f"The circle has an area of π·{r}² = {r * r}π, and the rectangle has an area of {W}·{H} = {W * H}. The probability is {r * r}π/{W * H}{f' = {correct}' if share.denominator != W * H else ''}."
        elif kind == "circle_in_square":
            s = 2 * r
            prompt = f"A circle of radius {r} is inscribed in a square. If a point is chosen at random inside the square, what is the probability that it lies inside the circle, in terms of π?"
            correct = "π/4"
            ds = [("π/2", f"The square has an area of {s}·{s} = {s * s}, not {s * s // 2}."), ("1/4", "The area of the circle has π in it."), ("π/16", f"The side of the square is {s}, so its area is {s * s}, not {4 * s * s}."), ("4/π", "This is more than 1; the ratio is upside down.")]
            expl = f"Circle area π·{r}² = {r * r}π; square side {s}, area {s * s}; ratio {r * r}π/{s * s} = π/4."
        elif kind == "square_in_circle":
            prompt = f"A square is inscribed in a circle of radius {r}. If a point is chosen at random inside the circle, what is the probability that it lies inside the square, in terms of π?"
            correct = "2/π"
            ds = [("π/4", "That is the probability for a circle inscribed in a square."), ("1/2", "The area of the circle has π in it."), ("1/π", f"The area of the square is {2 * r * r}, not {r * r}."), ("4/π", "This is more than 1, which a probability cannot be.")]
            expl = f"The square's diagonal is 2·{r} = {2 * r}, so its area is {2 * r * r}; circle area {r * r}π; ratio = 2/π."
        else:
            prompt = f"A semicircle of radius {r} is drawn inside a rectangle that is {2 * r} by {r}, with its diameter along the longer side. If a point is chosen at random in the rectangle, what is the probability that it lies inside the semicircle, in terms of π?"
            correct = "π/4"
            ds = [("π/2", "This uses the area of a whole circle, and only half of one is drawn."), ("1/2", "The area of the semicircle has π in it."), ("π/8", f"The area of the rectangle is {2 * r}·{r} = {2 * r * r}, not {4 * r * r}."), ("2/π", "This is not the area of the semicircle divided by that of the rectangle.")]
            expl = f"Semicircle area ½π·{r}² = {_t(Fraction(r * r, 2), 'π')}; rectangle area {2 * r}·{r} = {2 * r * r}; ratio = π/4."
        return _text_mc(rng, prompt, correct, ds, subskill="simple_probability", explanation=expl, tags=["probability", "geometric"], est=90, verify=f"{kind} {correct}")
    return _numeric_mc(rng, prompt, val, ds, subskill="simple_probability", explanation=expl, tags=["probability", "geometric"], est=75 if d == "easy" else 90, verify=f"P={num_str(val)}")


def pb_counting(rng, d):
    """Counting outcomes and probabilities of specific outcomes."""
    name = rng.choice(NAMES)
    if d == "easy":
        a, b = rng.randint(2, 8), rng.randint(2, 8)
        items = rng.choice([("shirts", "pairs of pants"), ("sandwiches", "drinks"), ("paint colors", "trim colors"), ("appetizers", "entrees")])
        prompt = f"{name} can choose from {a} {items[0]} and {b} {items[1]}. How many different combinations of one of each are possible?"
        val = a * b
        expl = f"Multiply the choices: {a} × {b} = {val}."
        ds = [(a + b, "Multiply the numbers of choices; don't add."), (a * b * 2, "This counts every combination twice."), (max(a, b), "Each choice goes with every one of the others."), (a * (b + 1), f"There are {b} {items[1]} to choose from, not {b + 1}.")]
    elif d == "medium":
        a, b, c = rng.randint(2, 6), rng.randint(2, 6), rng.randint(2, 5)
        total = a * b * c
        prompt = f"A meal consists of one of {a} appetizers, one of {b} main courses, and one of {c} desserts. If a meal is chosen at random, what is the probability that it includes a particular appetizer and a particular dessert?"
        val = Fraction(b, total)
        expl = f"There are {total} meals in all; those with the given appetizer and dessert number {b} (one per main course): {b}/{total} = {num_str(val)}."
        ds = [(Fraction(1, total), "Any of the {0} main courses works, so {0} meals qualify.".format(b)), (Fraction(1, a) + Fraction(1, c), "Both must happen, so multiply: (1/{0})(1/{1}).".format(a, c)), (Fraction(1, a), "The dessert matters too."), (Fraction(1, c), "The appetizer matters too."), (Fraction(1, a * b), "That is a particular appetizer with a particular main course.")]
        ds = _chances(ds)
    else:
        if rng.random() < 0.5:
            n = rng.randint(3, 7)
            kk = rng.randint(1, min(3, n - 1))
            cnt = math.comb(n, kk)
            val = Fraction(cnt, 2 ** n)
            prompt = rng.choice([f"A fair coin is flipped {n} times. What is the probability that it lands heads up exactly {kk} time{'s' if kk > 1 else ''}?",
                                 f"If a fair coin is tossed {n} times, what is the probability of getting exactly {kk} head{'s' if kk > 1 else ''}?"])
            expl = f"There are 2^{n} = {2 ** n} equally likely sequences; exactly {_count(kk, 'heads')} can occur in C({n}, {kk}) = {cnt} ways: {cnt}/{2 ** n} = {num_str(val)}."
            ds = [(Fraction(1, 2 ** n), f"This counts one order of heads and tails only. There are {cnt} of them."), (Fraction(kk, n), "Count sequences out of 2^{0}.".format(n)), (Fraction(cnt, 2 * n), "The denominator is 2^{0} = {1}.".format(n, 2 ** n)), (Fraction(math.comb(n, kk + 1), 2 ** n), "That is the probability of exactly {0} heads.".format(kk + 1))]
            ds = _chances(ds)
        else:
            s = rng.randint(3, 11)
            cnt = sum(1 for i in range(1, 7) for j in range(1, 7) if i + j == s)
            val = Fraction(cnt, 36)
            prompt = rng.choice([f"Two fair six-sided dice are rolled. What is the probability that the sum of the numbers rolled is {s}?",
                                 f"What is the probability that the two numbers showing on a pair of fair dice add to {s}?"])
            expl = f"There are 36 equally likely outcomes; {cnt} of them have sum {s}: {cnt}/36 = {num_str(val)}."
            ds = [(Fraction(1, 36), "More than one pair of numbers adds to {0}.".format(s)), (Fraction(cnt, 12), "There are 36 outcomes, not 12."), (Fraction(1, 11), "The 11 possible sums are not equally likely."), (Fraction(cnt + 1, 36), "Recount the pairs that add to {0}.".format(s))]
    return _numeric_mc(rng, prompt, val, ds, subskill="simple_probability", explanation=expl, tags=["probability", "counting"], est=75 if d == "easy" else 95, verify=f"val={num_str(val)}")


# ---- area_volume ----------------------------------------------------------- #
def av_inscribed(rng, d):
    """Shaded regions: circle in square, square in circle, semicircle on rectangle (π-strings)."""
    if d == "easy":
        r = rng.randint(2, 40)
        s = 2 * r
        prompt = rng.choice([f"A circle of radius {r} is inscribed in a square. What is the area of the region inside the square but outside the circle, in terms of π?",
                             f"A circular piece of radius {r} inches is cut from a square board whose sides equal the circle's diameter. What is the area of the board left over, in square inches, in terms of π?"])
        correct = f"{s * s} − {r * r}π"
        ds = [(f"{s * s} − {2 * r}π", "Use the circle's area πr², not its circumference."), (f"{r * r} − {r * r}π", "The side of the square is {0}, so its area is {1}.".format(s, s * s)), (f"{r * r}π − {s * s}", "Subtract the circle from the square, not the reverse."), (f"{s * s} − {s * s}π", "The circle's radius is {0}, not {1}.".format(r, s))]
        expl = f"Square side = diameter = {s}, area {s * s}; circle area π·{r}² = {r * r}π; shaded = {correct}."
    elif d == "medium":
        r = rng.randint(2, 40)
        # square inscribed in circle: diagonal 2r, area = 2r^2
        prompt = rng.choice([f"A square is inscribed in a circle of radius {r}. What is the area of the region inside the circle but outside the square, in terms of π?",
                             f"The vertices of a square lie on a circle of radius {r}. What is the total area of the four regions between the square and the circle, in terms of π?"])
        correct = f"{r * r}π − {2 * r * r}"
        ds = [(f"{r * r}π − {4 * r * r}", f"{2 * r} is the diagonal of the square, not its side. The area is {2 * r}²/2 = {2 * r * r}."), (f"{r * r}π − {r * r}", f"The area of the square is {2 * r}²/2 = {2 * r * r}, not {r * r}."), (f"{2 * r * r} − {r * r}π", "Subtract the square from the circle."), (f"{2 * r}π − {2 * r * r}", "Use the circle's area, not its circumference.")]
        expl = f"The square's diagonal equals the diameter {2 * r}; its area is d²/2 = {2 * r * r}. Circle area = {r * r}π. Shaded = {correct}."
    else:
        w, h = rng.choice([4, 6, 8, 10, 12, 14, 16, 20]), rng.randint(3, 15)
        r = w // 2
        prompt = f"A figure consists of a rectangle {w} by {h} with a semicircle attached along one of its sides of length {w}. What is the total area of the figure, in terms of π?"
        half = Fraction(r * r, 2)
        correct = f"{w * h} + {_t(half, 'π')}"
        ds = [(f"{w * h} + {r * r}π", "A semicircle has half the area of a full circle."), (f"{w * h} + {_t(Fraction(w * w, 2), 'π')}", "The radius is half of {0}, i.e. {1}.".format(w, r)), (f"{w * h} + {_t(Fraction(r, 2), 'π')}", "The semicircle's area is ½πr², not ½πr."), (f"{2 * (w + h)} + {_t(half, 'π')}", "Add areas, not perimeters.")]
        expl = f"Rectangle area {w}·{h} = {w * h}; semicircle radius {r}, area ½π·{r}² = {_t(half, 'π')}; total {correct}."
    return _text_mc(rng, prompt, correct, ds, subskill="area", explanation=expl, tags=["geometry", "area", "inscribed"], est=90 if d != "easy" else 80, verify=correct)


def av_composite_shapes(rng, d):
    """L-shapes, frames, and figures built from rectangles and triangles."""
    if d == "easy":
        W, H = rng.randint(8, 20), rng.randint(8, 20)
        a, b = rng.randint(2, W - 3), rng.randint(2, H - 3)
        prompt = f"An L-shaped floor is formed by removing a {a}-foot by {b}-foot rectangle from one corner of a {W}-foot by {H}-foot rectangle. What is the area of the floor, in square feet?"
        val = W * H - a * b
        expl = f"{W}·{H} − {a}·{b} = {W * H} − {a * b} = {val}."
        ds = [(W * H, "Subtract the removed corner."), (W * H - a - b, f"Subtract the area of the corner, {a}·{b}, not its side lengths."), ((W - a) * (H - b), "Only one corner rectangle is removed, not strips along two sides."), (a * b, "That is the area of the piece that was removed.")]
    elif d == "medium":
        W, H = rng.randint(10, 30), rng.randint(8, 25)
        t = rng.randint(1, min(W, H) // 3)
        prompt = f"A rectangular picture frame has outer dimensions {W} by {H} and a uniform border {_count(t, 'units')} wide. What is the area of the border?"
        val = W * H - (W - 2 * t) * (H - 2 * t)
        expl = f"Outer area {W * H}; inner opening ({W} − {2 * t})({H} − {2 * t}) = {(W - 2 * t) * (H - 2 * t)}; border = {val}."
        ds = [(W * H - (W - t) * (H - t), f"The border is on both sides, so each inner side is {2 * t} shorter, not {t}."), ((W - 2 * t) * (H - 2 * t), "That is the inner opening, not the border."), (2 * t * (W + H), "This counts the four corners twice.")]
    else:
        b, h = rng.randint(4, 16), rng.randint(3, 12)
        rect_h = rng.randint(3, 12)
        if (b * h) % 2:
            b += 1
        prompt = f"A pentagon-shaped sign is made from a rectangle {b} wide and {rect_h} tall topped by a triangle with the same base {b} and height {h}. What is the area of the sign?"
        val = b * rect_h + b * h // 2
        expl = f"Rectangle {b}·{rect_h} = {b * rect_h}; triangle ½·{b}·{h} = {b * h // 2}; total {val}."
        ds = [(b * rect_h + b * h, "The triangle's area needs the factor ½."), (b * (rect_h + h), "The top is a triangle, not a rectangle."), (b * rect_h, "That is only the rectangle."), (b * h // 2, "That is only the triangle.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="area", explanation=expl, tags=["geometry", "area", "composite"], est=85 if d != "hard" else 95, verify=f"val={val}")


def av_solids(rng, d):
    """Cones, spheres, pyramids, and prisms (π-strings or integers)."""
    if d == "easy":
        B, h = rng.randint(4, 60), rng.randint(2, 20)
        kind = rng.choice(["prism", "pyramid"])
        if kind == "prism":
            prompt = f"A prism has a base of area {B} and a height of {h}. What is its volume?"
            val = B * h
            expl = f"Volume of a prism = base area × height = {B}·{h} = {val}."
            ds = [(Fraction(B * h, 3), "The factor ⅓ is for pyramids and cones, not prisms."), (B + h, "Multiply, don't add."), (Fraction(B * h, 2), "The factor ½ belongs to the area of a triangle, not to the volume of a prism.")]
        else:
            B = 3 * rng.randint(2, 20)
            prompt = f"A pyramid has a base of area {B} and a height of {h}. What is its volume?"
            val = B * h // 3
            expl = f"Volume of a pyramid = ⅓ × base area × height = ⅓·{B}·{h} = {val}."
            ds = [(B * h, "That is the volume of a prism with this base and height; a pyramid has one third of it."), (Fraction(B * h, 2), "The factor is ⅓, not ½."), (B + h, "Multiply the base area and the height, and take one third.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="volume", explanation=expl, tags=["geometry", "volume", "solids"], est=70, verify=f"V={val}")
    if d == "medium":
        r = rng.randint(2, 12)
        h = 3 * rng.randint(1, 6)
        kind = rng.choice(["cone", "sphere"])
        if kind == "cone":
            coef = r * r * h // 3
            prompt = f"A cone has a radius of {r} and a height of {h}. What is its volume, in terms of π?"
            correct = f"{coef}π"
            ds = _pi_distractors(coef, [(r * r * h, "A cone's volume is ⅓πr²h."), (r * h // 3, f"The radius must be squared: {r}² = {r * r}."), (4 * r * r * h // 3, f"This uses the diameter, {2 * r}, in place of the radius."), (Fraction(r * r * h, 2), "The factor is ⅓, not ½.")])
            expl = f"V = ⅓πr²h = ⅓·π·{r}²·{h} = {coef}π."
        else:
            r = 3 * rng.randint(1, 5)
            coef = 4 * r ** 3 // 3
            prompt = f"What is the volume of a sphere with radius {r}, in terms of π?"
            correct = f"{coef}π"
            ds = _pi_distractors(coef, [(4 * r * r, "That is the surface area, 4πr²."), (r ** 3, "This leaves out the factor 4/3."), (4 * r ** 3, "This leaves out the division by 3."), (4 * r * r // 3, f"The radius must be cubed: {r}³ = {r ** 3}.")])
            expl = f"V = (4/3)πr³ = (4/3)·π·{r}³ = {coef}π."
        return _text_mc(rng, prompt, correct, ds, subskill="volume", explanation=expl, tags=["geometry", "volume", "solids"], est=85, verify=correct)
    r, h = rng.randint(2, 10), rng.randint(3, 15)
    kind = rng.choice(["cylinder_sa", "cone_in_cylinder", "sphere_sa"])
    if kind == "cylinder_sa":
        coef = 2 * r * r + 2 * r * h
        prompt = f"A closed cylinder has radius {r} and height {h}. What is its total surface area, in terms of π?"
        correct = f"{coef}π"
        ds = _pi_distractors(coef, [(2 * r * h, "Add the two circular ends (2πr²)."), (r * r + 2 * r * h, "There are two ends."), (r * r * h, "That is the volume coefficient."), (2 * r * r + r * h, "The curved side has an area of 2πrh, not πrh.")])
        expl = f"SA = 2πr² + 2πrh = 2π·{r}² + 2π·{r}·{h} = {coef}π."
    elif kind == "cone_in_cylinder":
        h = 3 * rng.randint(1, 5)
        coef = r * r * h - r * r * h // 3
        prompt = f"A cone with radius {r} and height {h} is carved out of a cylinder with the same radius and height. What is the volume of the remaining solid, in terms of π?"
        correct = f"{coef}π"
        ds = _pi_distractors(coef, [(r * r * h, "Subtract the cone's volume."), (r * r * h // 3, "That is the cone's volume, not what remains."), (Fraction(r * r * h, 2), "The cone is one third of the cylinder, not half of it."), (2 * r * h, "That is the area of the curved side of the cylinder.")])
        expl = f"Cylinder {r * r * h}π minus cone ⅓·{r * r * h}π = {r * r * h // 3}π leaves {coef}π (two thirds of the cylinder)."
    else:
        coef = Fraction(4 * r ** 3, 3)
        prompt = f"The surface area of a sphere with radius r is 4πr². If a sphere has a surface area of {4 * r * r}π, what is its volume, in terms of π?"
        correct = _t(coef, "π")
        ds = _pi_distractors(coef, [(4 * r ** 3, "This leaves out the division by 3 in (4/3)πr³."), (r ** 3, "This leaves out the factor 4/3."), (Fraction(4 * (2 * r) ** 3, 3), f"This uses {2 * r} for the radius. From r² = {r * r}, the radius is {r}."), (Fraction(4 * r * r, 3), f"The radius must be cubed: {r}³ = {r ** 3}.")])
        expl = f"4πr² = {4 * r * r}π gives r² = {r * r}, so r = {r}. The volume is (4/3)π·{r}³ = {correct}."
    return _text_mc(rng, prompt, correct, ds, subskill="volume", explanation=expl, tags=["geometry", "surface-area", "solids"], est=95, verify=correct)


# ---- circles --------------------------------------------------------------- #
def ci_tangent(rng, d):
    """Tangent segments: right angle with the radius; distance from an external point."""
    a, b, c = _pyth_triple(rng, 120)
    if rng.random() < 0.5:
        a, b = b, a
    if d == "easy":
        prompt = rng.choice([f"A line is tangent to a circle of radius {a} at point T. A point P on the tangent line is {b} units from T. How far is P from the center of the circle?",
                             f"Segment PT is tangent to a circle with center O at point T. If OT = {a} and PT = {b}, what is the length of OP?"])
        val = c
        expl = f"The radius to the point of tangency is perpendicular to the tangent, so √({a}² + {b}²) = {c}."
        ds = [(a + b, "This adds the two lengths. The path from P to the center is the hypotenuse, which is shorter."), (b, "That is the length of the tangent segment."), (a * b, "This multiplies the legs; use the Pythagorean theorem."), (c * c, f"That is the square of the distance; take the square root.")]
    elif d == "medium":
        prompt = rng.choice([f"From a point P outside a circle, a tangent segment to the circle has length {b}. If P is {c} units from the center of the circle, what is the radius of the circle?",
                             f"PT is tangent to a circle with center O at T. If PT = {b} and OP = {c}, what is the radius of the circle?"])
        val = a
        expl = f"The radius to T is perpendicular to the tangent, so OP is the hypotenuse of a right triangle. Then r² = {c}² − {b}² = {c * c - b * b}, and r = {a}."
        ds = [(c - b, "Subtract the squares, not the lengths."), (b, "That is the length of the tangent segment, not the radius."), (a * a, "That is the square of the radius; take the square root."), (c, "That is the distance from P to the center.")]
    else:
        prompt = rng.choice([f"A circle has radius {a}. From an external point P, the two tangent segments to the circle each have length {b}. What is the perimeter of the quadrilateral formed by P, the two points of tangency, and the center of the circle?",
                             f"Two tangent segments from a point P to a circle with center O each have length {b}, and the circle's radius is {a}. What is the perimeter of the kite with vertices P, O, and the two points of tangency?"])
        val = 2 * a + 2 * b
        expl = f"The quadrilateral has two radii ({a} each) and two tangent segments ({b} each): perimeter 2·{a} + 2·{b} = {val}."
        ds = [(a + b + c, "The distance from P to the center is a diagonal, not a side."), (2 * b, "Include the two radii."), (2 * a + 2 * b + 2 * c, "Diagonals are not part of the perimeter."), (a + b, "Each length appears twice.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="circumference_area", explanation=expl, tags=["geometry", "circle", "tangent"], est=85 if d != "hard" else 100, verify=f"triple {a},{b},{c}")


def ci_inscribed_angle(rng, d):
    """Central vs inscribed angles; arc measures."""
    arc = rng.choice(range(20, 180, 2))
    if d == "easy":
        prompt = rng.choice([f"In a circle, a central angle measures {arc}°. What is the measure of the arc it intercepts?",
                             f"Points A and B lie on a circle with center O, and angle AOB measures {arc}°. What is the measure of minor arc AB?"])
        val = arc
        expl = "A central angle has the same measure as its intercepted arc."
        ds = [(arc // 2, "Halving applies to inscribed angles, not central angles."), (2 * arc, "Doubling applies when going from an inscribed angle to its arc."), (180 - arc, "Arcs and central angles are equal, not supplementary."), (360 - arc, "That is the measure of the rest of the circle.")]
    elif d == "medium":
        prompt = rng.choice([f"An inscribed angle in a circle intercepts an arc of {arc}°. What is the measure of the inscribed angle?",
                             f"Points A, B, and C lie on a circle, and arc AC (not containing B) measures {arc}°. What is the measure of angle ABC?"])
        val = arc // 2
        expl = f"An inscribed angle is half its intercepted arc: {arc}/2 = {arc // 2}°."
        ds = [(arc, "That is the central angle; the inscribed angle is half."), (2 * arc, "This doubles the arc; the angle is half of it."), (180 - arc // 2, "The angle is half of the arc. This is what is left of 180°."), (180 - arc, "The angle is half of the arc. This is what is left of 180°.")]
    else:
        ins = rng.choice(range(20, 90, 2))
        prompt = rng.choice([f"In a circle, an inscribed angle measures {ins}°. What is the measure of the central angle that intercepts the same arc?",
                             f"Chord AB of a circle with center O subtends an inscribed angle of {ins}° at a point on the major arc. What is the measure of angle AOB?"])
        val = 2 * ins
        expl = f"The central angle is twice the inscribed angle on the same arc: 2·{ins} = {2 * ins}°."
        ds = [(ins, "The central angle is twice the inscribed angle."), (ins // 2, "Double, don't halve."), (180 - ins, "They are not supplementary."), (360 - 2 * ins, "That is the reflex angle / rest of the circle.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="arc_sector", explanation=expl, tags=["geometry", "circle", "inscribed"], est=70 if d == "easy" else 85, verify=f"val={val}")


def ci_ring(rng, d):
    """Annulus (ring) areas and sector-minus-triangle regions."""
    r = rng.randint(2, 25)
    R = r + rng.randint(1, 25)
    if d == "easy":
        prompt = f"Two concentric circles have radii {r} and {R}. What is the area of the ring between them, in terms of π?"
        coef = R * R - r * r
        correct = _t(coef, "π")
        ds = _pi_distractors(coef, [((R - r) ** 2, "Subtract the areas, not the radii before squaring."), (R * R, "Subtract the inner circle."), (2 * (R - r), "Use areas (πr²), not circumferences."), (R * R + r * r, "Subtract, don't add.")])
        expl = f"π·{R}² − π·{r}² = {R * R}π − {r * r}π = {correct}."
    elif d == "medium":
        k = rng.choice([2, 4])
        theta = 360 // k
        coef = Fraction(R * R - r * r, k)
        prompt = f"Two concentric circles have radii {r} and {R}. A {theta}° sector is cut from the ring between them. What is the area of that piece of the ring, in terms of π?"
        correct = _t(coef, "π")
        ds = _pi_distractors(coef, [(R * R - r * r, "Take the fraction {0}/360 = 1/{1} of the ring.".format(theta, k)), (Fraction(R * R, k), "Subtract the inner circle's part."), (Fraction((R - r) ** 2, k), "Square each radius before subtracting."), (Fraction(R * R - r * r, 2 * k), "The fraction is 1/{0}, not 1/{1}.".format(k, 2 * k))])
        expl = f"Ring area ({R * R} − {r * r})π = {R * R - r * r}π; a {theta}° sector is 1/{k} of it: {correct}."
    else:
        prompt = rng.choice([f"A quarter-circle of radius {R} has the right triangle formed by its two radii removed. What is the area of the remaining region, in terms of π?",
                             f"In a circle of radius {R}, a 90° sector is drawn and the triangle formed by the two radii and the chord is shaded. What is the area of the part of the sector that is NOT shaded, in terms of π?"])
        coef = Fraction(R * R, 4)
        tri = Fraction(R * R, 2)
        correct = f"{_t(coef, 'π')} − {num_str(tri)}"
        ds = [(f"{_t(coef, 'π')} − {R * R}", "The area of the triangle is half of the square of the radius."), (f"{R * R}π − {num_str(tri)}", "The area of a quarter circle is one fourth of πr²."), (f"{num_str(tri)} − {_t(coef, 'π')}", "Subtract the triangle from the sector, not the reverse."), (f"{_t(Fraction(R, 2), 'π')} − {num_str(tri)}", "The sector's area uses R², not R.")]
        expl = f"Quarter circle ¼π·{R}² = {_t(coef, 'π')}; triangle ½·{R}·{R} = {num_str(tri)}; region = {correct}."
        return _text_mc(rng, prompt, correct, ds, subskill="arc_sector", explanation=expl, tags=["geometry", "circle", "segment"], est=100, verify=correct)
    return _text_mc(rng, prompt, correct, ds, subskill="circumference_area", explanation=expl, tags=["geometry", "circle", "ring"], est=85, verify=correct)


# ---- right_triangles --------------------------------------------------------- #
def rt_similar(rng, d):
    """Similar right triangles: proportional sides and the altitude to the hypotenuse."""
    a, b, c = _pyth_triple(rng, 65 if d != "hard" else 30)
    if rng.random() < 0.5:
        a, b = b, a
    if d == "easy":
        k = rng.randint(2, 6)
        prompt = f"Two right triangles are similar. The smaller has legs {a} and {b}. If the longer leg of the larger triangle is {max(a, b) * k}, what is the length of its hypotenuse?"
        val = c * k
        expl = f"Scale factor {max(a, b) * k}/{max(a, b)} = {k}; the smaller triangle's hypotenuse is {c}, so the larger's is {c * k}."
        ds = [(c + max(a, b) * (k - 1), "Scale multiplicatively, not by adding the difference."), (min(a, b) * k, "That is the shorter leg of the larger triangle."), (c, "That is the hypotenuse of the smaller triangle."), (c * (k + 1), f"This multiplies by {k + 1}. The scale factor is {max(a, b) * k}/{max(a, b)} = {k}.")]
    elif d == "medium":
        k = rng.choice([Fraction(1, 2), Fraction(3, 2), Fraction(5, 2), Fraction(2, 3), Fraction(3, 4), Fraction(4, 3)])
        if (a * k).denominator != 1 or (b * k).denominator != 1 or (c * k).denominator != 1:
            return rt_similar(rng, d)
        prompt = f"Right triangle PQR is similar to a right triangle with sides {a}, {b}, and {c}. If the hypotenuse of PQR is {num_str(c * k)}, what is the perimeter of PQR?"
        val = (a + b + c) * k
        expl = f"Scale factor {num_str(c * k)}/{c} = {num_str(k)}; perimeter = ({a} + {b} + {c})·{num_str(k)} = {num_str(val)}."
        ds = [(a + b + c, "Scale the perimeter by {0}.".format(num_str(k))), ((a + b) * k + c, "Scale the hypotenuse too (it's {0}).".format(num_str(c * k))), (Fraction(a * b, 2) * k * k, "That is the area of PQR, not its perimeter."), (val + c * k, "This counts the hypotenuse twice.")]
    else:
        # altitude to hypotenuse: h = AB/C
        A, B, C = rng.choice([(3 * m, 4 * m, 5 * m) for m in range(1, 13)] + [(5 * m, 12 * m, 13 * m) for m in (1, 2, 3)]
                             + [(8, 15, 17), (16, 30, 34), (7, 24, 25), (20, 21, 29), (9, 40, 41), (12, 35, 37)])
        if rng.random() < 0.5:
            A, B = B, A
        h = Fraction(A * B, C)
        prompt = rng.choice([f"In a right triangle with legs {A} and {B} and hypotenuse {C}, an altitude is drawn to the hypotenuse. What is the length of the altitude?",
                             f"A right triangle has legs of length {A} and {B}. What is the distance from the right-angle vertex to the hypotenuse?",
                             f"The legs of a right triangle are {A} and {B}, and its hypotenuse is {C}. What is the height of the triangle when the hypotenuse is taken as the base?"])
        val = h
        expl = f"The hypotenuse is {C}. Write the area in two ways: ½·{A}·{B} = ½·{C}·h. So h = {A * B}/{C}{f' = {num_str(h)}' if h.denominator != C else ''}."
        ds = [(Fraction(C, 2), "The altitude is half the hypotenuse only when the two legs are equal."), (min(A, B), "That is the shorter leg. The altitude is shorter still."), (Fraction(A * B, 2), "That is the area of the triangle."), (Fraction(A * A, C), f"That is the part of the hypotenuse next to the leg of length {A}, not the altitude.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="pythagorean", explanation=expl, qtype="multi_step_math", tags=["geometry", "right-triangle", "altitude"], est=105, verify=f"h={h}")
    return _numeric_mc(rng, prompt, val, ds, subskill="pythagorean", explanation=expl, tags=["geometry", "right-triangle", "similar"], est=85, verify=f"val={num_str(val)}")


def rt_diagonal(rng, d):
    """Diagonals of rectangles, squares, and boxes."""
    a, b, c = _pyth_triple(rng, 120)
    if rng.random() < 0.5:
        a, b = b, a
    if d == "easy":
        prompt = rng.choice([f"A rectangle is {a} by {b}. What is the length of its diagonal?", f"A rectangular field measures {a} meters by {b} meters. How long, in meters, is a straight path from one corner to the opposite corner?"])
        val = c
        expl = f"The diagonal is the hypotenuse of a right triangle with legs {a} and {b}: √({a}² + {b}²) = {c}."
        ds = [(a + b, "That is the way along two sides. The diagonal is shorter."), (Fraction(a + b, 2), "The diagonal is longer than either side, not the average of the two."), (a * b, "That is the area of the rectangle."), (c * c, "That is the square of the diagonal; take the square root.")]
    elif d == "medium":
        dgl = rng.choice([v for v in range(2, 50)])
        prompt = rng.choice([f"A square has a diagonal of length {dgl}√2. What is the area of the square?", f"The diagonal of a square is {dgl}√2 units long. What is the perimeter of the square?",
                             f"A square tile has a diagonal of {dgl}√2 centimeters. What is the area of the tile, in square centimeters?"])
        if "area" in prompt:
            val = dgl * dgl
            expl = f"Side = diagonal/√2 = {dgl}; area = {dgl}² = {val}."
            ds = [(2 * dgl * dgl, "That is the square of the diagonal. The area is half of it."), (4 * dgl, "That is the perimeter."), (dgl, "That is the side length.")]
        else:
            val = 4 * dgl
            expl = f"Side = {dgl}√2/√2 = {dgl}; perimeter = 4·{dgl} = {val}."
            ds = [(dgl * dgl, "That is the area."), (dgl, "That is one side."), (2 * dgl, "A square has four sides, not two.")]
    else:
        # box diagonal with integer result: (a, b, c) triple and then (c, d, e) triple
        p, q, r = _pyth_triple(rng, 65)
        base_diag = r
        # find triple with leg r
        cands = [(r, y, z) for y in range(1, 120) for z in range(r + 1, 160) if r * r + y * y == z * z]
        if not cands:
            return rt_diagonal(rng, d)
        _, hgt, space = rng.choice(cands)
        prompt = rng.choice([f"A rectangular box has length {p}, width {q}, and height {hgt}. What is the length of the longest straight rod that fits inside the box (its space diagonal)?",
                             f"What is the length of the diagonal connecting opposite corners of a {p} by {q} by {hgt} rectangular box?"])
        val = space
        expl = f"Space diagonal = √({p}² + {q}² + {hgt}²) = √({p * p} + {q * q} + {hgt * hgt}) = {space}."
        ds = [(base_diag, "That is only the diagonal of the base; include the height."), (p + q + hgt, "This adds the three lengths. The diagonal is shorter than the way along three edges."), (space * space, "That is the square of the diagonal; take the square root."), (max(p, q, hgt), "That is the longest edge. The diagonal is longer.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="pythagorean", explanation=expl, qtype="multi_step_math", tags=["geometry", "right-triangle", "diagonal", "3d"], est=100, verify=f"{p},{q},{hgt}->{space}")
    return _numeric_mc(rng, prompt, val, ds, subskill="pythagorean", explanation=expl, tags=["geometry", "right-triangle", "diagonal"], est=80, verify=f"val={val}")


# ---- trigonometry -------------------------------------------------------------- #
_SPECIAL = {30: ("1/2", "√3/2", "√3/3"), 45: ("√2/2", "√2/2", "1"), 60: ("√3/2", "1/2", "√3")}


def tr_special_values(rng, d):
    """Exact trig values of 30°, 45°, 60° and expressions built from them."""
    names = ("sin", "cos", "tan")
    where = {}
    for a2, row in _SPECIAL.items():
        for fn, v in zip(names, row):
            where.setdefault(v, []).append(f"{fn} {a2}°")
    ang = rng.choice([30, 45, 60])
    s, c, t = _SPECIAL[ang]
    if d == "easy":
        fn = rng.choice(names)
        val = dict(zip(names, (s, c, t)))[fn]
        prompt = rng.choice([f"What is the exact value of {fn} {ang}°?", f"{fn} {ang}° = ?"])
        ds = [(o, f"That is {' and '.join(where[o])}.") for o in rng.sample(sorted(set(where) - {val}), 4)]
        sides = {30: "1 (opposite), √3 (adjacent), and 2 (hypotenuse)", 45: "1, 1, and √2 (hypotenuse)", 60: "√3 (opposite), 1 (adjacent), and 2 (hypotenuse)"}[ang]
        expl = f"A right triangle with an angle of {ang}° has sides in the ratio {sides}, so {fn} {ang}° = {val}."
    elif d == "medium":
        fn = rng.choice(["sin", "cos"])
        other = "cos" if fn == "sin" else "sin"
        val = {"sin": s, "cos": c}[fn]
        prompt = f"If {other} θ = {c if fn == 'sin' else s} and 0° < θ < 90°, what is the value of {fn} θ?"
        ds = [(o, f"That is {' and '.join(where[o])}, but θ is {ang}°.") for o in rng.sample(sorted(set(where) - {val}), 4)]
        expl = f"{other} θ = {c if fn == 'sin' else s} means θ = {ang}°, so {fn} θ = {val}."
    elif rng.random() < 0.75:
        # squares of the special values are fractions
        square = {(fn, a2): Fraction(n, m) for a2, row in {30: ((1, 4), (3, 4), (1, 3)), 45: ((1, 2), (1, 2), (1, 1)), 60: ((3, 4), (1, 4), (3, 1))}.items()
                  for fn, (n, m) in zip(names, row)}
        f1, f2 = rng.sample(names, 2)
        a1, a2 = rng.choice([(30, 45), (30, 60), (45, 30), (45, 60), (60, 30), (60, 45), (30, 30), (60, 60)])
        x, y = square[f1, a1], square[f2, a2]
        op = rng.choice(["+", "·"])
        val = x + y if op == "+" else x * y
        if a1 == a2 and op == "+" and {f1, f2} == {"sin", "cos"}:
            return tr_special_values(rng, d)
        prompt = f"What is the value of ({f1} {a1}°)² {op} ({f2} {a2}°)²?"
        shown = {fn: {a: v for a, row in _SPECIAL.items() for v in [row[k]]} for k, fn in enumerate(names)}
        expl = (f"{f1} {a1}° = {shown[f1][a1]} and {f2} {a2}° = {shown[f2][a2]}. Their squares are {num_str(x)} and {num_str(y)}, and "
                f"{num_str(x)} {op} {num_str(y)} = {num_str(val)}.")
        swap = {"sin": "cos", "cos": "sin"}
        ds = [(x * y if op == "+" else x + y, f"This {'multiplies' if op == '+' else 'adds'} the two squares."), (x, f"That is only ({f1} {a1}°)²."), (y, f"That is only ({f2} {a2}°)².")]
        for fn, a, rest in ((f1, a1, y), (f2, a2, x)):
            if fn in swap and a != 45:
                z = square[swap[fn], a]
                ds.insert(0, (z + rest if op == "+" else z * rest, f"This takes {swap[fn]} {a}° in place of {fn} {a}°."))
        return _numeric_mc(rng, prompt, val, ds, subskill="sohcahtoa", explanation=expl, tags=["trigonometry", "special-angles"], est=90, verify=f"{num_str(val)}")
    else:
        k = rng.randint(2, 9)
        prompt = f"What is the value of {k}sin²θ + {k}cos²θ?"
        val = str(k)
        ds = [("1", f"sin²θ + cos²θ is 1. Here it is multiplied by {k}."), (str(2 * k), f"This adds {k} and {k}, as if sin²θ and cos²θ were both 1."), ("0", f"The two squares are never negative and add to 1, so they do not cancel."), (f"{k}sin 2θ", "This is not a double-angle expression.")]
        expl = f"Factor out {k}: {k}(sin²θ + cos²θ) = {k}·1 = {k}."
    return _text_mc(rng, prompt, val, ds, subskill="sohcahtoa", explanation=expl, tags=["trigonometry", "special-angles"], est=70 if d != "hard" else 85, verify=f"{val}")


tr_special_values.small_space = True


def tr_identity(rng, d):
    """Pythagorean identity and tan = sin/cos with a given ratio."""
    adj, opp, hyp, _ = _trig_setup(rng)
    g = math.gcd(adj, opp)
    adj, opp, hyp = adj // g, opp // g, hyp // g
    if d == "easy":
        given, want = rng.choice([("sin", "cos"), ("cos", "sin")])
        prompt = f"If {given}²θ = {opp * opp}/{hyp * hyp}, what is the value of {want}²θ?"
        val = f"{adj * adj}/{hyp * hyp}"
        ds = [(f"{opp * opp}/{hyp * hyp}", f"That is {given}²θ again."), (f"{adj}/{hyp}", f"This is the square root of {want}²θ."), (f"{hyp * hyp + opp * opp}/{hyp * hyp}", f"Subtract {given}²θ from 1; don't add it."),
              (f"{hyp * hyp}/{opp * opp}", f"That is {given}²θ upside down.")]
        expl = f"For every angle, sin²θ + cos²θ = 1. So {want}²θ = 1 − {opp * opp}/{hyp * hyp} = {val}."
    elif d == "medium":
        prompt = f"If sin θ = {opp}/{hyp} and θ is acute, what is the value of cos²θ?"
        val = f"{adj * adj}/{hyp * hyp}"
        ds = [(f"{adj}/{hyp}", "That is cos θ, not cos²θ."), (f"{opp * opp}/{hyp * hyp}", "That is sin²θ."), (_low(hyp - opp, hyp), f"This subtracts sin θ from 1. Subtract its square, {opp * opp}/{hyp * hyp}."), (f"{opp * opp}/{adj * adj}", "That is tan²θ.")]
        expl = f"cos²θ = 1 − sin²θ = 1 − {opp * opp}/{hyp * hyp} = {val}."
    else:
        prompt = f"If cos θ = {adj}/{hyp} and θ is acute, what is the value of tan θ?"
        val = f"{opp}/{adj}"
        ds = [(f"{adj}/{opp}", "This is tan θ upside down."), (f"{opp}/{hyp}", "That is sin θ."), (f"{hyp}/{adj}", "That is cos θ upside down."), (f"{adj * adj}/{hyp * hyp}", "That is cos²θ.")]
        expl = f"sin²θ = 1 − {adj * adj}/{hyp * hyp} = {opp * opp}/{hyp * hyp}, so sin θ = {opp}/{hyp}. Then tan θ = sin θ ÷ cos θ = ({opp}/{hyp}) ÷ ({adj}/{hyp}) = {val}."
    return _text_mc(rng, prompt, val, ds, subskill="sohcahtoa", explanation=expl, tags=["trigonometry", "identity"], est=80 if d != "hard" else 95, verify=f"{val}")


tr_identity.small_space = True


# ---- registry extension ----------------------------------------------------- #
_NEW_GEN = {
    "linear_equations": [le_point_on_line, le_table_equation, le_rate_word, le_fraction_eq],
    "linear_inequalities": [li_not_solution, li_compound, li_interpret],
    "systems_of_equations": [sys_intersection_point, sys_dependent, sys_rate_word],
    "functions": [fn_rate_of_change, fn_graph_point],
    "quadratics": [q_complete_square, q_word, q_intercepts],
    "exponents_radicals": [ex_radical_ops, ex_exp_expressions],
    "polynomials": [poly_divide, poly_zeros],
    "ratios_percentages_units": [rp_tax_tip, rp_best_deal],
    "proportions": [pr_shadow, pr_fuel],
    "data_analysis": [da_interval_table, da_two_series],
    "statistics": [st_compare_tables, st_outlier_effect, st_quartiles],
    "probability": [pb_conditional_words, pb_geometric, pb_counting],
    "area_volume": [av_inscribed, av_composite_shapes, av_solids],
    "circles": [ci_tangent, ci_inscribed_angle, ci_ring],
    "right_triangles": [rt_similar, rt_diagonal],
    "trigonometry": [tr_special_values, tr_identity],
}
for _skill, _fns in _NEW_GEN.items():
    for _d in ("easy", "medium", "hard"):
        FAMILIES[_skill][_d].extend(_fns)
