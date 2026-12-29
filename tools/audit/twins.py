"""Two options that say the same thing in other words: a second right option, or a pair of equal wrong ones.

A wrong option equal to the right one is a second right answer (``second_right``). Two wrong options equal
to each other can both be struck out without solving anything (``equal_pair`` finds either kind).

``automated_checks.check_choices`` compares the options as text and as single numbers. That missed
"6 and 0" beside the right answer "0 and 6" (eleven shipped questions, December 2026). Here two
options are also the same when they are

* one list in another order: "0 and 6", "x = 3 or x = 11", "(1, 2) and (−1, −2)", "iron and copper";
* one expression written in two ways: "2x + 3" and "3 + 2x", "(x − 2)(x + 5)" and "x² + 3x − 10";
* one equation or inequality written in two ways: "y = 2x − 1" and "2x − y = 1", "x > 3" and "3 < x".

Expressions are compared by their values at a few points, with every letter a variable (e and π too),
so nothing depends on how an option is typed. Questions that ask for one particular form or for an
order (``ASKS_FOR_FORM``) are left out: there an equal option is a fair trap.
"""
from __future__ import annotations

import math
import random
import re
from functools import lru_cache
from typing import List, Optional

ASKS_FOR_FORM = re.compile(
    r"completely factored|prime factorization|scientific notation|equivalent form|displays|\bin the form\b|which form|"
    r"simplest|simplified|lowest terms|dimensions?\b|respectively|left to right|top to bottom|in (that|this) order|first .* second|"
    r"average speed and average velocity|convention|\bbracketed\b|punctuat|\b(?:which|what|same) order\b|\border in which\b|"
    r"\bin order\b(?! (?:to|that|for)\b)|\bwhich list could be\b", re.I | re.S)

_SUPER = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺ˣⁿᵗ", "0123456789-+xnt")
_FUNCTIONS = {"sin": math.sin, "cos": math.cos, "tan": math.tan, "ln": math.log, "log": math.log10, "sqrt": math.sqrt, "abs": abs,
              "cbrt": lambda v: math.copysign(abs(v) ** (1 / 3), v)}
_TOKEN = re.compile(r"\s*(\d+\.\d+|\d+|\.\d+|" + "|".join(_FUNCTIONS) + r"|[a-zA-Zθπ]|[*/^+()-])")
_LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZθπ"
_POINTS = [{c: random.Random(f"{k}{c}").uniform(*span) for c in _LETTERS} for k, span in enumerate([(0.1, 0.9)] * 2 + [(1.1, 2.9)] * 2 + [(-9, 9)] * 4 + [(-90, 90)] * 6)]
_NAMES = {"__builtins__": {}, **{f"f_{k}": v for k, v in _FUNCTIONS.items()},
          **{f"u_{k}": lambda v, n=n: v ** 3 + n * v * v + 2 * v + 5 * n for n, k in enumerate("fgh", 1)}}     # f(x): some function
_PRODUCT = re.compile(r"\s*\d+(?:\s*×\s*\d+)+\s*")        # 3 × 31, a factorization or a size: a form, not a value
_FLIP = {"<": ">", ">": "<", "≤": "≥", "≥": "≤", "=": "="}
_NOT_MATH = (ValueError, ZeroDivisionError, OverflowError, SyntaxError, TypeError)


def _plain(text: str) -> str:
    s = text.strip().rstrip(".").replace("−", "-").replace("×", "*").replace("·", "*").replace("÷", "/")
    s = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", s)
    s = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺ˣⁿᵗ]+", lambda m: f"^({m.group().translate(_SUPER)})", s)
    s = re.sub(r"√(\d+(?:\.\d+)?|[a-z])", r"sqrt(\1)", s).replace("√(", "sqrt(")
    s = re.sub(r"∛(\d+|[a-z])", r"cbrt(\1)", s).replace("∛(", "cbrt(")
    s = re.sub(r"\b(ln|log|sin|cos|tan) (\d*[a-zθ])\b", r"\1(\2)", s)
    return re.sub(r"\|([^|]+)\|", r"abs(\1)", s)


def _compiled(s: str):
    """Python code for a printed expression; ValueError for anything that is not one."""
    words = re.findall(r"[A-Za-z]{2,}", s)
    if any(len(w) > 3 and w not in _FUNCTIONS for w in words) or re.search(r"[A-Za-z]{2,} [A-Za-z]{2,}|\d [a-zA-Z]|\d \d", s):
        raise ValueError(s)
    out, before, at, s = [], None, 0, s.strip()
    while at < len(s):
        m = _TOKEN.match(s, at)
        if not m or before in _FUNCTIONS and m.group(1) != "(":
            raise ValueError(s)
        tok, at = m.group(1), m.end()
        if before and (tok == "(" or tok[0].isalnum()) and (before == ")" or before[0].isalnum() and before not in _FUNCTIONS):
            out.append("*")
        out.append(f"u_{tok}" if tok in "fgh" and s[at:at + 1] == "("
                   else repr(float(tok)) if tok[0].isdigit() or tok[0] == "." else f"f_{tok}" if tok in _FUNCTIONS else "**" if tok == "^"
                   else f"V[{tok!r}]" if tok[0].isalpha() else tok)
        before = "abs" if out[-1].startswith("u_") else tok
    if not out:
        raise ValueError(s)
    return compile("".join(out), "option", "eval")


@lru_cache(maxsize=100_000)
def _values(text: str) -> Optional[tuple]:
    """The values of a printed expression at the test points (nan where it has none, such as the root
    of a negative number), or None when the text is not an expression."""
    s = _plain(text)
    if not re.search(r"\d|[=+*/^-]", s) or re.fullmatch(r"(?:[A-Z]\d+){2,}", s):
        return None                                     # a word, a name or a code such as D3G6D5
    try:
        code = _compiled(s)
    except _NOT_MATH:
        return None
    return tuple(_at(code, p) for p in _POINTS)


def _at(code, point) -> float:
    try:
        v = eval(code, _NAMES, {"V": point})            # noqa: S307  (numbers, letters and signs only)
    except _NOT_MATH:
        return math.nan
    return math.nan if isinstance(v, complex) else v


def _close(a: float, b: float) -> bool:
    return abs(a - b) <= 1e-10 * max(abs(a), abs(b))


def _agree(one, two) -> bool:
    """The same values, and values at all, at the same points."""
    if [math.isnan(x) for x in one] != [math.isnan(y) for y in two]:
        return False
    known = [(x, y) for x, y in zip(one, two) if not math.isnan(x)]
    return len(known) > 2 and all(_close(x, y) for x, y in known)


def _relation(text: str):
    """(sign, values of left minus right) of one equation or inequality with a letter in it."""
    m = re.fullmatch(r"([^=<>≤≥≠]+)([=<>≤≥])([^=<>≤≥≠]+)", text)
    if not m or not re.search(r"[a-zA-Zθ]", text):
        return None
    left, right = _values(f"0 + {m[1].strip()}"), _values(f"0 + {m[3].strip()}")
    if left is None or right is None:
        return None
    return m[2], [a - b for a, b in zip(left, right)]


def same_statement(a: str, b: str) -> bool:
    """One expression, equation or inequality in two forms."""
    if _PRODUCT.fullmatch(a) and _PRODUCT.fullmatch(b):
        return False
    if re.search(r"[=<>≤≥≠]", a + b):
        one, two = _relation(a), _relation(b)
        if one is None or two is None or not all(one[1]) or not all(two[1]):
            return False
        if _agree(one[1], [one[1][0]] * len(one[1])):
            return False                                # P(0) = 0.15 names a value; it is no equation to solve
        times = [x / y for x, y in zip(one[1], two[1])]
        return _agree(times, [times[0]] * len(times)) and one[0] == (two[0] if times[0] > 0 else _FLIP[two[0]])
    one, two = _values(a), _values(b)
    return one is not None and two is not None and _agree(one, two)


_JOINT = re.compile(r",\s*(?:and|or)\s+|\s+(?:and|or)\s+|,\s+|;\s+")


def _items(text: str) -> List[str]:
    s = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", re.sub(r" only$", "", text.strip().rstrip(".")))
    s = re.sub(r"\([^()]*\)", lambda m: m.group().replace(", ", "\0"), s)       # a point stays in one piece
    return [p.strip().replace("\0", ", ") for p in _JOINT.split(s) if p.strip()]


def same_list(a: str, b: str) -> bool:
    """The same items in another order, joined in the same way. Items are numbers, expressions,
    points or names of one to three words; anything longer is a sentence and not a list."""
    one, two = _items(a), _items(b)
    link = lambda s: set(re.findall(r"\b(?:and|or|only|not)\b", s))
    if len(one) < 2 or len(one) != len(two) or link(a) != link(b):
        return False
    name = lambda s: re.sub(r"^(the|a|an) ", "", (s if "=" in s else s.lower()).replace("−", "-"))     # R = 3 is not r = 3
    if any(len(p.split()) > 3 and _values(p) is None and _relation(p) is None for p in one + two):
        return False
    left = list(two)
    for p in one:
        hit = next((q for q in left if name(p) == name(q) or same_statement(p, q)), None)
        if hit is None:
            return False
        left.remove(hit)
    return True


def same_answer(a: str, b: str) -> bool:
    return same_list(a, b) or same_statement(a, b)


def second_right(q: dict) -> Optional[str]:
    """The text of a wrong option that equals the right one, or None."""
    choices = q.get("choices") or []
    right = next((c["text"] for c in choices if c["id"] == q.get("correct_choice")), None)
    if right is None or q.get("domain") in ("reading_writing", "english") or ASKS_FOR_FORM.search(q.get("prompt") or ""):
        return None
    return next((c["text"] for c in choices if c["id"] != q["correct_choice"] and same_answer(str(right), str(c["text"]))), None)


def equal_pair(q: dict) -> Optional[tuple]:
    """The texts of the first two options, right or wrong, that say the same thing, or None."""
    texts = [str(c["text"]) for c in q.get("choices") or []]
    if q.get("domain") in ("reading_writing", "english") or ASKS_FOR_FORM.search(q.get("prompt") or ""):
        return None
    return next(((a, b) for i, a in enumerate(texts) for b in texts[i + 1:] if same_answer(a, b)), None)
