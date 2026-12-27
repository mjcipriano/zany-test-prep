"""Reads the arithmetic that an explanation states, and works it out again.

An explanation says things like "f(3) = f(0) + the integral of f′ from 0 to 3 =
5 + (−36) = −31" or "(33 + 8) ÷ 59 × 100 = 69 dependents". Every ``=`` (and
``≈``) in it is a claim that two sides are equal. :func:`read_claims` takes the
text apart into tokens and, for each sign, reads the complete expression on its
left and the complete expression on its right; :func:`judge` evaluates the two
and says whether the claim holds.

The rule behind the reader: a side is either read whole or not read at all. When
the text holds something outside the notation below (an unknown variable, a list,
a unit nobody listed), the claim is skipped, and never shortened to the part
that can be read. So "from 3 to 15 = 112/3" is not "15 = 112/3", and "f(3) = 5 +
(−36)" is not "3 = 5 + (−36)".

Notation that is read:

* arithmetic with + − × · ÷ / ^ ! % √ ∛ ∜, |…|, π, e, superscripts, ½, mixed
  numbers, scientific notation, "5% of 405", "17 MOD 5", sin/cos/tan/…, ln, log;
* units after a number, "(40 N)(3 m) = 120 N·m", compared in one system of units
  when both sides carry them;
* functions the question itself defines: with f(x) = 2x³ − 5 in the prompt,
  f(2), f′(2), f″(2) and "f(3) = 49" can be worked out; so can f(3) when the
  prompt gives f′ and one value of f;
* definite integrals, "∫ 9x² dx from 0 to 3", "the integral of (3x)² from 0 to
  3" and "[x² − 2x] from 1 to 4", evaluated by numerical integration;
* identities in a variable, but only for a function the text is defining:
  "f′(x) = 3x² − 48 = 3(x − 4)(x + 4)" is tried at several points;
* ratios, "6 : 6 = 1 : 1".

Rounding is judged tightly (:func:`judge`): the printed figure must be the
correct rounding of the true value at the precision printed.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction
from functools import lru_cache
from itertools import product
from typing import Dict, Iterable, List, NamedTuple, Optional, Tuple

from .expr import ExprError, _clean, _pow, _root, _sqrt


class Unread(ExprError):
    """Outside the notation this module reads: skip the claim, do not judge it."""


_MATH_ERRORS = (Unread, ExprError, ZeroDivisionError, OverflowError, ValueError,
                TypeError, RecursionError, IndexError, KeyError)

# --------------------------------------------------------------------------
# tokens


class Tok(NamedTuple):
    kind: str      # num frac name fn log word op root const int open close bar rel punct sup diff node
    val: object
    start: int
    end: int
    sp: bool       # white space before it


_SUP = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6", "⁷": "7",
        "⁸": "8", "⁹": "9", "⁻": "−", "⁺": "+", "ⁿ": "n", "ˣ": "x", "ᵗ": "t", "ᵘ": "u",
        "ᵏ": "k", "ᵐ": "m", "ᵖ": "p", "⁽": "(", "⁾": ")"}
_SUB = "₀₁₂₃₄₅₆₇₈₉₊₋ₐₑₒₓₙₖₘₚₛₜᵢⱼᵣᵤᵥₗ"
_FRAC = {"½": Fraction(1, 2), "⅓": Fraction(1, 3), "¼": Fraction(1, 4), "¾": Fraction(3, 4),
         "⅔": Fraction(2, 3), "⅕": Fraction(1, 5), "⅛": Fraction(1, 8), "⅙": Fraction(1, 6)}
_FUNCS = {"sin", "cos", "tan", "sec", "csc", "cot", "arcsin", "arccos", "arctan", "ln"}
_PRODUCTS = {"xy", "ax", "bx", "cx", "kx", "mx", "nx", "px", "qx", "rx", "ab", "ac", "bc", "pq", "mn"}
_GREEK = "αβγδεζηθικλμνξορςστυφχψωΓΔΘΛΞΣΦΨΩℓ"

_TOKEN = re.compile(r"""
    (?P<num>\d{1,3}(?:,\d{3})+(?![\d])(?:\.\d+)?|\d+(?:\.\d+)?|\.\d+)
  | (?P<ws>\s+)
  | (?P<log>log(?:_\{?(?P<lb1>\w+?)\}?(?![\w}])|(?P<lb2>[₀-₉]+))?(?![A-Za-z]))
  | (?P<temp>°[CF](?![A-Za-z]))
  | (?P<compound>[A-Za-z]+(?:['’][a-z]+)?(?:-[A-Za-z]{2,})+)
  | (?P<diff>d[θφ])
  | (?P<letters>[µμ][mgL](?![A-Za-z])|[A-Za-z]+)
  | (?P<greek>Δ?[%(greek)s]|Δ[A-Za-z])
  | (?P<sup>[%(sup)s]+)
  | (?P<frac>[%(frac)s])
  | (?P<const>π)
  | (?P<root>[√∛∜])
  | (?P<int>∫)
  | (?P<arrow>->|=>|[→⇒⇌←↔])
  | (?P<rel><=|>=|[=≈<>≤≥≠≡≅~∝])
  | (?P<op>[-+−–×·⋅∙*÷/^!%%°±])
  | (?P<open>[(\[{])
  | (?P<close>[)\]}])
  | (?P<bar>\|)
  | (?P<other>.)
""" % {"greek": _GREEK, "sup": "".join(_SUP), "frac": "".join(_FRAC)}, re.VERBOSE | re.DOTALL)

_NAME_TAIL = re.compile(r"[′″‴]*(?:_\{?\w+\}?|[%s]+|\d+(?![\d.,]*\d*[A-Za-z(]))?[′″‴]*" % _SUB)
_PRIME = re.compile(r"'(?=\()")
_MINUS = "-−–"
_TIMES = "×·⋅∙*"


def _number(text: str) -> Fraction:
    return Fraction(text.replace(",", ""))


def tokenize(text: str) -> List[Tok]:
    """The text as tokens. Dollar signs are dropped; words are kept as words."""
    s = text.replace("$", "").replace(" ", " ").replace(" ", " ").replace(" ", " ")
    out: List[Tok] = []
    pos, sp, n = 0, False, len(s)
    while pos < n:
        m = _TOKEN.match(s, pos)
        kind, val, start, end = m.lastgroup, m.group(0), pos, m.end()
        if m.group("log") is not None:
            kind = "log"
        if kind == "ws":
            if "\n" in val:
                out.append(Tok("punct", "\n", start, end, True))
            pos, sp = end, True
            continue
        if kind == "letters" or kind == "greek":
            if val in _FUNCS:
                kind = "fn"
            elif len(val) == 1 or kind == "greek":
                kind = "name"
                p = _PRIME.match(s, end)
                tail = _NAME_TAIL.match(s, end)
                if p:
                    val, end = val + "′", p.end()
                elif tail and tail.end() > end:
                    val, end = val + tail.group(0), tail.end()
                elif re.match(r"['’](?:s|re|ll|d)\b", s[end:end + 4]):
                    kind = "word"
            elif val == "sqrt":
                kind, val = "root", "√"
            elif val in _PRODUCTS:            # "x² + xy": two names side by side
                for k, letter in enumerate(val[:-1]):
                    out.append(Tok("name", letter, start + k, start + k + 1, sp and k == 0))
                kind, val, start, sp = "name", val[-1], end - 1, False
                tail = _NAME_TAIL.match(s, end)
                if tail and tail.end() > end:
                    val, end = val + tail.group(0), tail.end()
            elif re.fullmatch(r"d[a-zθ]", val):
                kind = "diff"
            else:
                kind = "word"
                m2 = re.match(r"(?:['’][a-z]+)|_\w+", s[end:])
                if m2:
                    end += m2.end()
        elif kind == "compound" or kind == "temp":
            kind = "word"
        elif kind == "log":
            val = m.group("lb1") or (m.group("lb2") or "").translate(
                str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")) or "10"
        elif kind == "sup":
            val = "".join(_SUP[c] for c in val)
        elif kind == "arrow" or kind == "other":
            kind, val = "punct", "→" if val in ("->", "=>", "⇒") else val
        elif kind == "op" and val == "!" and not (out and not sp and out[-1].kind in ("num", "name", "close")):
            kind = "punct"
        elif kind == "op" and val == "–" and not sp and out and out[-1].kind == "num" \
                and end < n and s[end].isdigit():
            kind = "punct"                    # "60–69" is a range
        out.append(Tok(kind, val, start, end, sp))
        pos, sp = end, False
    return _merge(out)


def _merge(toks: List[Tok]) -> List[Tok]:
    """Glue what reads as one number: "3/8", "2 1/3", "3½"; "of" and MOD as operators."""
    out: List[Tok] = []
    i, n = 0, len(toks)
    while i < n:
        t = toks[i]
        prev = out[-1] if out else None
        if t.kind == "num" and i + 2 < n and toks[i + 1].kind == "op" and toks[i + 1].val == "/" \
                and toks[i + 2].kind == "num" and not toks[i + 1].sp and not toks[i + 2].sp \
                and "." not in t.val and "." not in toks[i + 2].val and _number(toks[i + 2].val) != 0:
            nxt = toks[i + 3] if i + 3 < n else None
            glued = nxt is not None and not nxt.sp and (
                nxt.kind in ("sup", "name", "const", "root", "open", "fn", "frac", "diff")
                or nxt.kind == "op" and nxt.val in "/^!")
            chained = prev is not None and not t.sp and (
                prev.kind == "root" or prev.kind == "op" and prev.val in "/^")
            if not glued and not chained:
                val = _number(t.val) / _number(toks[i + 2].val)
                whole = prev is not None and t.sp and prev.kind == "num" and "." not in prev.val \
                    and "," not in prev.val and val < 1
                if whole:                     # "2 1/3"
                    out.pop()
                    out.append(Tok("frac", _number(prev.val) + val, prev.start, toks[i + 2].end, prev.sp))
                else:
                    out.append(Tok("frac", val, t.start, toks[i + 2].end, t.sp))
                i += 3
                continue
        if t.kind == "frac":
            t = Tok("frac", _FRAC[t.val], t.start, t.end, t.sp)
            if prev is not None and prev.kind == "num" and not t.sp and "." not in prev.val:
                out.pop()                     # "3½"
                t = Tok("frac", _number(prev.val) + t.val, prev.start, t.end, prev.sp)
        elif t.kind == "word" and t.val == "of" and prev is not None and i + 1 < n:
            nx = toks[i + 1]
            starts = nx.kind in ("num", "open", "frac") or nx.kind == "op" and nx.val in _MINUS
            if starts and (prev.kind == "op" and prev.val == "%" or prev.kind in ("frac", "close")):
                t = Tok("op", "of", t.start, t.end, t.sp)
        elif t.kind == "word" and t.val in ("MOD", "mod") and prev is not None and prev.kind in ("num", "close"):
            t = Tok("op", "MOD", t.start, t.end, t.sp)
        out.append(t)
        i += 1
    return out


# --------------------------------------------------------------------------
# units: a factor and the base quantities it is made of, so that "7,560 J =
# 7.56 kJ" and "(8 N)(1 m) = 8 J" are compared as the quantities they are

_F = Fraction


def _table(rows: str) -> Dict[str, Tuple[Fraction, Dict[str, int]]]:
    out = {}
    for row in rows.strip().splitlines():
        names, factor, dims = (part.strip() for part in row.split("|"))
        d = {}
        for part in dims.split():
            base, _, exp = part.partition("^")
            d[base] = int(exp or 1)
        for name in names.split():
            out[name] = (Fraction(factor), d)
    return out


_UNITS = _table("""
    m meter meters             | 1           | m
    cm centimeters             | 1/100       | m
    mm millimeters             | 1/1000      | m
    km kilometers              | 1000        | m
    nm                         | 1/1000000000 | m
    µm μm                      | 1/1000000   | m
    ft feet foot               | 381/1250    | m
    inch inches                | 127/5000    | m
    yard yards                 | 1143/1250   | m
    mile miles                 | 201168/125  | m
    kg kilograms               | 1           | kg
    g gram grams               | 1/1000      | kg
    mg milligrams              | 1/1000000   | kg
    t tons                     | 1           | t
    s second seconds           | 1           | s
    ms                         | 1/1000      | s
    min minute minutes         | 60          | s
    h hour hours               | 3600        | s
    day days                   | 86400       | s
    week weeks                 | 604800      | s
    month months               | 1           | month
    year years                 | 1           | year
    ha                         | 10000       | m^2
    L liter liters             | 1/1000      | m^3
    mL milliliters             | 1/1000000   | m^3
    gallon gallons             | 1           | gal
    quart quarts               | 1/4         | gal
    mol                        | 1           | mol
    mmol                       | 1/1000      | mol
    M                          | 1000        | mol m^-3
    atm                        | 1           | atm
    bar bars                   | 1           | bar
    Pa                         | 1           | kg m^-1 s^-2
    kPa                        | 1000        | kg m^-1 s^-2
    MPa                        | 1000000     | kg m^-1 s^-2
    N                          | 1           | kg m s^-2
    kN                         | 1000        | kg m s^-2
    J                          | 1           | kg m^2 s^-2
    kJ                         | 1000        | kg m^2 s^-2
    MJ                         | 1000000     | kg m^2 s^-2
    W                          | 1           | kg m^2 s^-3
    kW                         | 1000        | kg m^2 s^-3
    MW                         | 1000000     | kg m^2 s^-3
    kWh                        | 3600000     | kg m^2 s^-2
    A                          | 1           | A
    C                          | 1           | A s
    V                          | 1           | kg m^2 s^-3 A^-1
    mV                         | 1/1000      | kg m^2 s^-3 A^-1
    K                          | 1           | K
    °C                         | 1           | C°
    °F                         | 1           | F°
    Hz                         | 1           | s^-1
    rad                        | 1           |
    ppm                        | 1           | ppm
    unit units                 | 1           | unit
    dollars                    | 1           | dollar
    people                     | 1           | person
    points                     | 1           | point
    thousand                   | 1000        |
    million                    | 1000000     |
    billion                    | 1000000000  |
    trillion                   | 1000000000000 |
""")
_SCALE_WORDS = {"thousand", "million", "billion", "trillion"}

Unit = Tuple[Fraction, Tuple[Tuple[str, int], ...], Fraction]  # factor, dimensions, "million" in it


def _dim_mul(a: Dict[str, int], b: Dict[str, int], sign: int = 1) -> Dict[str, int]:
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, 0) + sign * v
    return {k: v for k, v in out.items() if v}


def dimensions(node) -> Optional[Dict[str, int]]:
    """The base quantities an expression is made of; None when it mixes them."""
    kind = node[0]
    if kind in ("num", "frac", "pi", "sci", "value", "fact"):
        return {}
    if kind in ("group", "neg", "abs", "pct", "deg"):
        return dimensions(node[1])
    if kind == "unit":
        inner = dimensions(node[1])
        return None if inner is None else _dim_mul(inner, dict(node[3]))
    if kind in ("mul", "div"):
        a, b = dimensions(node[1]), dimensions(node[2])
        return None if a is None or b is None else _dim_mul(a, b, 1 if kind == "mul" else -1)
    if kind in ("add", "sub"):
        a, b = dimensions(node[1]), dimensions(node[2])
        return a if a == b else None
    if kind == "pow" and node[2][0] == "num" and node[2][1].denominator == 1:
        a = dimensions(node[1])
        return None if a is None else {k: v * int(node[2][1]) for k, v in a.items()}
    return {} if not _has(node, "unit") else None


# --------------------------------------------------------------------------
# parser: tokens -> a small tree of tuples


# Words in -s that do not name things counted
_NOT_COUNTED = {"times", "plus", "minus", "gives", "equals", "makes", "leaves", "means", "less", "this", "does",
                "goes", "yields", "adds", "falls", "rises", "always", "across", "its", "thus", "becomes", "is", "as"}


def _is_label(toks: List[Tok], j: int) -> bool:
    """"40 buses × 30,000": a plural noun between a number and an operator."""
    t = toks[j]
    if t.kind != "word" or not t.sp or t.val in _UNITS or t.val in _NOT_COUNTED \
            or not re.fullmatch(r"[a-z]{3,}s", t.val) or j == 0 or toks[j - 1].kind not in ("num", "frac"):
        return False
    after = toks[j + 1] if j + 1 < len(toks) else None
    return after is not None and (after.kind in ("rel", "close") or after.kind == "op")


class _Parser:
    """Recursive descent over tokens ``i`` to ``end`` (exclusive)."""

    def __init__(self, toks: List[Tok], i: int, end: int):
        self.t, self.i, self.end = toks, i, end
        self.bars = 0

    def peek(self, k: int = 0) -> Optional[Tok]:
        j = self.i + k
        return self.t[j] if j < self.end else None

    def _op(self, vals: str, k: int = 0) -> Optional[str]:
        t = self.peek(k)
        return t.val if t is not None and t.kind == "op" and t.val in vals and t.val != "of" else None

    def expr(self):
        left = self.term()
        while True:
            op = self._op("+" + _MINUS)
            if not op:
                return left
            self.i += 1
            left = ("add" if op == "+" else "sub", left, self.term())

    def _juxtaposed(self) -> bool:
        """The next token multiplies what stands before it: "5x", "2(3)", "4 cos t"."""
        t = self.peek()
        if t is None:
            return False
        if t.kind in ("fn", "log", "root", "int") or t.kind == "node":
            return True
        if t.kind in ("name", "const", "open", "frac"):
            return not t.sp
        return t.kind == "bar" and not t.sp and self.bars == 0

    def term(self):
        left = self.unary()
        while True:
            t = self.peek()
            if t is None:
                return left
            if t.kind == "op" and (t.val in _TIMES or t.val == "of"):
                self.i += 1
                left = ("mul", left, self.unary())
            elif t.kind == "op" and t.val == "MOD":
                self.i += 1
                left = ("mod", left, self.unary())
            elif t.kind == "op" and t.val == "/":
                self.i += 1
                right = self.unary()
                t = self.peek()               # "2π/2π": the π belongs to the 2
                if right[0] == "num" and t is not None and t.kind == "const" and not t.sp:
                    right = ("mul", right, self.power())
                left = ("div", left, right)
            elif t.kind == "op" and t.val == "÷":
                self.i += 1
                left = ("div", left, self.tight())
            elif self._juxtaposed():
                left = ("mul", left, self.power())
            else:
                return left

    def tight(self):
        """What follows "÷": "π ÷ 2π" and "π ÷ π/2" divide by all of 2π and π/2."""
        left = self.unary()
        while True:
            t = self.peek()
            if t is None or t.sp:
                return left
            if t.kind == "op" and t.val == "/":
                self.i += 1
                left = ("div", left, self.unary())
            elif self._juxtaposed():
                left = ("mul", left, self.power())
            else:
                return left

    def unary(self):
        op = self._op("+" + _MINUS)
        if op:
            self.i += 1
            inner = self.unary()
            return inner if op == "+" else ("neg", inner)
        return self.power()

    def _exponent(self):
        t = self.peek()
        if t is not None and t.kind == "sup" and not t.sp:
            self.i += 1
            return _sup_node(t.val)
        if self._op("^"):
            self.i += 1
            if self._op(_MINUS):
                self.i += 1
                return ("neg", self.postfix(self.atom()))
            return self.postfix(self.atom())
        return None

    def power(self):
        base = self.postfix(self.atom())
        exp = self._exponent()
        if exp is not None and base[0] == "call":
            base = ("call", base[1], base[2], exp)    # f(3)², but x(x² + 1)² is x·(x² + 1)²
        elif exp is not None:
            base = ("pow", base, exp)
        # scientific notation is one number: "2.0 × 10⁻¹¹ ÷ 2.5 × 10⁻⁶"
        if base[0] == "num" and exp is None and self._op(_TIMES):
            ten = self.peek(1)
            if ten is not None and ten.kind == "num" and ten.val == "10":
                nxt = self.peek(2)
                if nxt is not None and (nxt.kind == "sup" and not nxt.sp
                                        or nxt.kind == "op" and nxt.val == "^"):
                    self.i += 2
                    e = self._exponent()
                    base = ("sci", base, e)
        return self.postfix(base) if exp is not None or base[0] == "sci" else base

    def postfix(self, node):
        while True:
            t = self.peek()
            if t is None:
                return node
            if t.kind == "op" and t.val == "%" and not t.sp:
                self.i += 1
                node = ("pct", node)
            elif t.kind == "op" and t.val == "!" and not t.sp:
                self.i += 1
                node = ("fact", node)
            elif t.kind == "op" and t.val == "°" and not (
                    self.peek(1) is not None and self.peek(1).kind == "name" and not self.peek(1).sp):
                self.i += 1
                node = ("deg", node)
            elif node[0] in ("num", "frac", "group", "sci", "pow", "pct") and \
                    (u := self._unit()) is not None:
                node = ("unit", node, *u)
                more = self.peek()            # "3 h 30 min" is one quantity
                if more is not None and more.kind == "num" and more.sp and \
                        self._unit_word(self.i + 1, True) is not None and dict(u[1]):
                    mark = self.i
                    rest = self.postfix(self.atom())
                    if dimensions(rest) != dict(u[1]):
                        self.i = mark
                        return node
                    return ("add", node, rest)
            else:
                return node

    def _unit_word(self, j: int, first: bool):
        t = self.t[j] if j < self.end else None
        if first and t is not None and _is_label(self.t, j):
            return Fraction(1), {t.val: 1}
        if t is None or t.kind not in ("word", "name") or t.val not in _UNITS:
            return None
        spaced = t.sp or t.val[0] == "°"      # "14°C" and "14 °C"
        return _UNITS[t.val] if (spaced if first else not t.sp) else None

    def _unit(self) -> Optional[Unit]:
        """A unit after a number: " m", " km/h", " kg·m²/s", " J/(g·°C)"."""
        u = self._unit_word(self.i, True)
        if u is None:
            return None
        word = self.peek().val
        f, dims = u
        j = self.i + 1

        def powered(f, dims, j):
            t = self.t[j] if j < self.end else None
            if t is not None and t.kind == "sup" and not t.sp and re.fullmatch(r"−?\d", t.val):
                k = int(t.val.replace("−", "-"))
                return f ** k, {d: v * k for d, v in dims.items()}, j + 1
            return f, dims, j

        f, dims, j = powered(f, dims, j)
        while word not in _SCALE_WORDS and j < self.end:
            t = self.t[j]
            if t.kind != "op" or t.sp or t.val not in "/·":
                break
            nxt = self.t[j + 1] if j + 1 < self.end else None
            if t.val == "/" and nxt is not None and nxt.kind == "open":
                j += 2                        # "/(mol·K)": every part divides
                while j < self.end and self.t[j].kind != "close":
                    part = self.t[j]
                    if part.kind in ("word", "name") and part.val in _UNITS:
                        f, dims = f / _UNITS[part.val][0], _dim_mul(dims, _UNITS[part.val][1], -1)
                    elif not (part.kind == "op" and part.val in "·°"):
                        raise Unread("unit")
                    j += 1
                j += 1
                continue
            v = self._unit_word(j + 1, False)
            if v is None:
                raise Unread("unit")
            g, more, j = powered(v[0], v[1], j + 2)
            f = f / g if t.val == "/" else f * g
            dims = _dim_mul(dims, more, -1 if t.val == "/" else 1)
        self.i = j
        # "5 million dollars": the noun after a scale word belongs to it too
        if word in _SCALE_WORDS and (more := self._unit_word(self.i, True)) is not None:
            self.i += 1
            _, more_dims, self.i = powered(more[0], more[1], self.i)
            f, dims = f * more[0], _dim_mul(dims, more_dims)
        return f, tuple(sorted(dims.items())), _UNITS[word][0] if word in _SCALE_WORDS else Fraction(1)

    def atom(self):
        t = self.peek()
        if t is None:
            raise Unread("nothing to read")
        self.i += 1
        if t.kind == "num":
            return ("num", _number(t.val), t.val.replace(",", ""))
        if t.kind == "frac":
            return ("frac", t.val)
        if t.kind == "node":
            return t.val
        if t.kind == "const":
            return ("pi",)
        if t.kind == "open":
            node = self.expr()
            c = self.peek()
            if c is None or c.kind != "close":
                raise Unread("bracket holds more than an expression")
            self.i += 1
            return ("group", node)
        if t.kind == "bar":
            self.bars += 1
            node = self.expr()
            c = self.peek()
            if c is None or c.kind != "bar":
                raise Unread("open bar")
            self.i += 1
            self.bars -= 1
            return ("abs", node)
        if t.kind == "root":
            return ("root", {"√": 2, "∛": 3, "∜": 4}[t.val], self._root_arg())
        if t.kind == "fn" or t.kind == "log":
            power = None
            nxt = self.peek()
            if nxt is not None and nxt.kind == "sup" and not nxt.sp:
                if not nxt.val.isdigit():
                    raise Unread("inverse function")
                power = ("num", Fraction(int(nxt.val)), nxt.val)
                self.i += 1
            arg = self._fn_arg()
            node = ("fn", t.val, arg) if t.kind == "fn" else ("log", t.val, arg)
            return ("pow", node, power) if power else node
        if t.kind == "name":
            nxt = self.peek()
            if nxt is not None and nxt.kind == "sup" and not nxt.sp and nxt.val == "−1":
                after = self.peek(1)
                if after is not None and after.kind == "open" and not after.sp:
                    raise Unread("inverse function")
            if nxt is not None and nxt.kind == "open" and nxt.val == "(" and not nxt.sp:
                self.i += 1
                arg = self.expr()
                c = self.peek()
                if t.val == "C" and c is not None and c.val == ",":
                    self.i += 1               # "C(5, 2)": choose
                    arg = ("choose", arg, self.expr())
                    c = self.peek()
                    if c is not None and c.kind == "close":
                        self.i += 1
                        return arg
                if c is None or c.kind != "close":
                    raise Unread("several arguments")
                self.i += 1
                return ("call", t.val, arg)
            return ("var", t.val)
        raise Unread(f"{t.kind} {t.val!r}")

    def _root_arg(self):
        node = self.atom()
        t = self.peek()
        # "√3²" does not occur; "√x²" would be √(x²)
        if t is not None and t.kind == "sup" and not t.sp:
            self.i += 1
            node = ("pow", node, _sup_node(t.val))
        return node

    def _fn_arg(self):
        """"sin 2x", "cos 45°", "ln 2", "sin(π/6)"."""
        t = self.peek()
        if t is None:
            raise Unread("function without an argument")
        if t.kind == "op" and t.val in _MINUS:
            self.i += 1
            return ("neg", self._fn_arg())
        node = self.postfix(self.atom())
        if t.kind == "open":
            return node
        exp = self._exponent()
        if exp is not None:
            node = ("pow", node, exp)
        while True:
            t = self.peek()
            if t is not None and t.kind in ("name", "const") and not t.sp:
                node = ("mul", node, self.postfix(self.atom()))
            elif t is not None and t.kind == "op" and t.val == "/" and not t.sp and _has(node, "pi") \
                    and self.peek(1) is not None and self.peek(1).kind == "num":
                self.i += 1                   # "sin 5π/6"
                node = ("div", node, self.atom())
            else:
                return node


def _sup_node(s: str):
    neg = s.startswith("−")
    body = s[1:] if neg else s
    if body.isdigit():
        node = ("num", Fraction(int(body)), body)
    elif re.fullmatch(r"\d*[a-z]", body):
        node = ("var", body[-1])
        if body[:-1]:
            node = ("mul", ("num", Fraction(int(body[:-1])), body[:-1]), node)
    else:
        raise Unread(f"superscript {s!r}")
    return ("neg", node) if neg else node


# --------------------------------------------------------------------------
# evaluation


class Context:
    """What the question gives: functions, single values of functions, and the
    exact values behind figures the text has already rounded."""

    def __init__(self):
        self.funcs: Dict[str, Tuple[str, tuple]] = {}
        self.points: Dict[str, List[Tuple[object, object]]] = {}
        self.blocked: set = set()
        self.carried: Dict[str, List[object]] = {}
        self.given: Dict[tuple, object] = {}      # "If log 7 ≈ 0.85": log 7 is 0.85 here
        self.values: Dict[tuple, object] = {}     # the same, while a claim is read that way
        self.imaginary = False       # i is the square root of −1
        self.exact: set = set()      # decimals the question gives, or that came out even

    def known(self, name: str) -> bool:
        if name in self.blocked or name.rstrip("′″") in self.blocked:
            return False
        if name in self.funcs:
            return True
        base = _antiprime(name)
        return base is not None and self.known(base)


def _antiprime(name: str) -> Optional[str]:
    """f″ -> f′ -> f -> None."""
    if name.endswith("″"):
        return name[:-1] + "′"
    if name.endswith("′"):
        return name[:-1]
    return None


def _prime(name: str) -> str:
    return name[:-1] + "″" if name.endswith("′") else name + "′"


def _factor(node, units):
    """What a unit multiplies by: nothing, its size, or only its "million"."""
    return node[2] if units is True else node[4] if units == "scale" else 1


class _Eval:
    def __init__(self, ctx: Optional[Context] = None, env: Optional[dict] = None,
                 units: bool = False, subst: Optional[Dict[str, object]] = None, degrees: bool = False):
        self.ctx, self.env = ctx or Context(), env or {}
        self.units, self.subst, self.degrees = units, subst or {}, degrees
        self.approx = False          # a numerical method was used
        self.depth = 0

    def __call__(self, n):
        return getattr(self, "_" + n[0])(n)

    def _num(self, n):
        return self.subst.get(n[2], n[1]) if self.subst else n[1]

    def _frac(self, n):
        return n[1]

    def _group(self, n):
        return self(n[1])

    def _value(self, n):
        return n[1]

    def _pi(self, n):
        return math.pi

    def _add(self, n):
        return _clean(self(n[1]) + self(n[2]))

    def _sub(self, n):
        return _clean(self(n[1]) - self(n[2]))

    def _mul(self, n):
        return self(n[1]) * self(n[2])

    def _div(self, n):
        a, b = self(n[1]), self(n[2])
        if b == 0 or isinstance(b, float) and abs(b) < 1e-14:
            raise Unread("division by zero")
        return a / b

    def _mod(self, n):
        a, b = self(n[1]), self(n[2])
        return a % b

    def _neg(self, n):
        return -self(n[1])

    def _pow(self, n):
        if n[1] == ("var", "e") and "e" not in self.env:
            return math.exp(float(self(n[2])))
        return _pow(self(n[1]), self(n[2]))

    def _sci(self, n):
        return self(n[1]) * _pow(Fraction(10), self(n[2]))

    def _pct(self, n):
        return self(n[1]) / 100

    def _fact(self, n):
        v = self(n[1])
        if not isinstance(v, Fraction) or v.denominator != 1 or not 0 <= v <= 60:
            raise Unread("factorial")
        return Fraction(math.factorial(int(v)))

    def _choose(self, n):
        a, b = self(n[1]), self(n[2])
        if not all(isinstance(v, Fraction) and v.denominator == 1 and 0 <= v <= 400 for v in (a, b)):
            raise Unread("choose")
        return Fraction(math.comb(int(a), int(b)))

    def _deg(self, n):
        return self(n[1])

    def _unit(self, n):
        v = self(n[1])
        return v * _factor(n, self.units)

    def _abs(self, n):
        return abs(self(n[1]))

    def _root(self, n):
        v = self(n[2])
        if self.ctx.imaginary and n[1] == 2 and v < 0:
            return 1j * _sqrt(-v)
        return _sqrt(v) if n[1] == 2 else _root(v, n[1])

    def _log(self, n):
        if n in self.ctx.values:
            return self.ctx.values[n]
        x = float(self(n[2]))
        base = self.env.get(n[1]) if n[1].isalpha() else float(n[1])
        if base is None or x <= 0:
            raise Unread("log")
        return _clean(math.log(x) / math.log(float(base)))

    def _fn(self, n):
        if n in self.ctx.values:
            return self.ctx.values[n]
        v = self(n[2])
        if n[1] == "ln":
            if v <= 0:
                raise Unread("ln")
            return _clean(math.log(float(v)))
        if n[1].startswith("arc"):
            return _clean({"arcsin": math.asin, "arccos": math.acos, "arctan": math.atan}[n[1]](float(v)))
        x = float(v) * (math.pi / 180 if _has(n[2], "deg") or self.degrees and _names(n[2])
                        and not _has(n[2], "pi") else 1.0)
        s, c = math.sin(x), math.cos(x)
        s, c = (0.0 if abs(s) < 1e-12 else s), (0.0 if abs(c) < 1e-12 else c)
        if n[1] in ("tan", "sec") and c == 0 or n[1] in ("cot", "csc") and s == 0:
            raise Unread("undefined")
        return _clean({"sin": lambda: s, "cos": lambda: c, "tan": lambda: s / c, "sec": lambda: 1 / c,
                       "csc": lambda: 1 / s, "cot": lambda: c / s}[n[1]]())

    def _var(self, n):
        if n[1] in self.env:
            return self.env[n[1]]
        if n[1] == "e":
            return math.e
        if n[1] == "i" and self.ctx.imaginary:
            return 1j
        raise Unread(f"variable {n[1]}")

    def _ddx(self, n):
        if n[2] not in self.env:
            raise Unread("derivative without a point")
        self.approx = True
        return _derivative(lambda u: float(self._at(n[1], n[2], u)), float(self.env[n[2]]))

    def _anti(self, n):
        raise Unread("integral without limits")

    def _call(self, n):
        name, arg = n[1], self(n[2])
        exp = self(n[3]) if len(n) > 3 else 1
        if name in self.env and not self.ctx.known(name):
            return self.env[name] * (arg if exp == 1 else _pow(arg, exp))     # "x(48 − x²)"
        v = self.apply(name, arg)
        return v if exp == 1 else _pow(v, exp)

    def apply(self, name: str, x):
        self.depth += 1
        try:
            if self.depth > 12:
                raise Unread("too deep")
            ctx = self.ctx
            if ctx.known(name):
                if name in ctx.funcs:
                    param, body = ctx.funcs[name]
                    saved, self.env = self.env, {**self.env, param: x}
                    try:
                        return self(body)
                    finally:
                        self.env = saved
                self.approx = True
                base = _antiprime(name)
                return _derivative(lambda u: float(self.apply(base, u)), float(x))
            for at, val in ctx.points.get(name, ()):
                if _close(at, x):
                    return val
            # one value and the derivative give the rest: f(b) = f(a) + ∫ f′
            if name not in ctx.blocked and ctx.known(_prime(name)) and ctx.points.get(name):
                at, val = ctx.points[name][0]
                self.approx = True
                return _clean(float(val) + _integrate(lambda u: float(self.apply(_prime(name), u)),
                                                      float(at), float(x)))
            raise Unread(f"function {name}")
        finally:
            self.depth -= 1

    def _int(self, n):
        _, body, var, a, b = n
        a, b = float(self(a)), float(self(b))
        self.approx = True
        if var is None:                       # "the integral of f′"
            return _clean(_integrate(lambda u: float(self.apply(body, u)), a, b))
        return _clean(_integrate(lambda u: float(self._at(body, var, u)), a, b))

    def _bracket(self, n):
        _, body, var, a, b = n
        return _clean(self._at(body, var, self(b)) - self._at(body, var, self(a)))

    def _at(self, body, var, x):
        saved, self.env = self.env, {**self.env, var: x}
        try:
            return self(body)
        finally:
            self.env = saved


# 20-point Gauss-Legendre nodes, by Newton's method on the Legendre polynomial
def _gauss(n: int = 20):
    out = []
    for k in range(1, n + 1):
        x = math.cos(math.pi * (k - 0.25) / (n + 0.5))
        for _ in range(60):
            p0, p1 = 1.0, x
            for j in range(2, n + 1):
                p0, p1 = p1, ((2 * j - 1) * x * p1 - (j - 1) * p0) / j
            d = n * (x * p1 - p0) / (x * x - 1)
            step = p1 / d
            x -= step
            if abs(step) < 1e-15:
                break
        out.append((x, 2 / ((1 - x * x) * d * d)))
    return out


_GAUSS = _gauss()


def _integrate(f, a: float, b: float) -> float:
    """Composite Gauss-Legendre with panels that shrink toward both ends, so that
    √x and 1/√x at 0 come out right as well."""
    if a == b:
        return 0.0
    ends = [0.0] + [2.0 ** -k for k in range(49, 0, -3)]
    cuts = ends + [1 - e for e in reversed(ends[:-1])]
    total, span = 0.0, b - a
    for u, v in zip(cuts, cuts[1:]):
        mid, half = (u + v) / 2, (v - u) / 2
        total += half * sum(w * f(a + span * (mid + half * x)) for x, w in _GAUSS)
    return total * span


def _derivative(f, x: float) -> float:
    """Richardson extrapolation, with smaller steps near a point where f breaks."""
    h0 = 0.02 * max(1.0, abs(x))
    for _ in range(4):
        rows, h = [], h0
        for i in range(4):
            d = [(f(x + h) - f(x - h)) / (2 * h)]
            for j in range(1, i + 1):
                d.append(d[j - 1] + (d[j - 1] - rows[-1][j - 1]) / (4 ** j - 1))
            rows.append(d)
            h /= 2
        best = rows[-1][-1]
        if abs(best - rows[-2][-1]) <= 1e-6 * max(1.0, abs(best)):
            return _clean(round(best, 8)) if abs(best) < 1e5 else best
        h0 /= 8
    raise Unread("derivative")


def _has(node, kind: str) -> bool:
    if node[0] == kind:
        return True
    return any(isinstance(c, tuple) and c and isinstance(c[0], str) and _has(c, kind) for c in node[1:])


def _names(node, kinds=("var", "call")) -> set:
    if node[0] in ("int", "bracket"):         # the variable of integration is not free
        body = _names(node[1], kinds) if isinstance(node[1], tuple) else set()
        return (body - {node[2]}) | _names(node[3], kinds) | _names(node[4], kinds)
    out = set()
    if node[0] in kinds:
        out.add(node[1])
    for c in node[1:]:
        if isinstance(c, tuple) and c and isinstance(c[0], str):
            out |= _names(c, kinds)
    return out


# --------------------------------------------------------------------------
# integrals: "∫ 9x² dx from 0 to 3", "the integral of (3x)² from 0 to 3",
# "[x² − 2x] from 1 to 4" become one token holding the tree


def _bounds(toks: List[Tok], i: int):
    """"from A to B" at token i -> (A, B, next index), else None."""
    if i >= len(toks) or toks[i].kind != "word" or toks[i].val != "from":
        return None
    p = _Parser(toks, i + 1, len(toks))
    try:
        a = p.expr()
        t = p.peek()
        if t is None or t.kind != "word" or t.val != "to":
            return None
        p.i += 1
        return a, p.expr(), p.i
    except _MATH_ERRORS:
        return None


def _one_var(node) -> Optional[str]:
    names = _names(node, ("var",)) - {"e"}
    return next(iter(names)) if len(names) == 1 else None


def merge_integrals(toks: List[Tok]) -> List[Tok]:
    if not any(t.kind in ("int", "diff") or t.val == "from" for t in toks):
        return toks
    out: List[Tok] = []
    i, n = 0, len(toks)

    def put(node, first, last):
        out.append(Tok("node", node, first.start, last.end, first.sp))

    while i < n:
        t = toks[i]
        if t.kind == "int":
            p = _Parser(toks, i + 1, n)
            try:
                body = toks_body = p.expr()
                d = p.peek()
                if d is not None and d.kind == "diff":
                    b = _bounds(toks, p.i + 1)
                    if b:
                        put(("int", body, d.val[1:], b[0], b[1]), t, toks[b[2] - 1])
                        i = b[2]
                        continue
                    # "∫ √(1 + x) dx = (2/3)(1 + x)^(3/2) from 3 to 15": the limits
                    # belong to the antiderivative
                    k = p.i + 1
                    if k < n and toks[k].kind == "rel" and toks[k].val == "=":
                        p = _Parser(toks, k + 1, n)
                        body = p.expr()
                        b = _bounds(toks, p.i)
                        if b and _one_var(body):
                            out.extend(toks[i:k + 1])
                            put(("bracket", body, _one_var(body), b[0], b[1]), toks[k + 1], toks[b[2] - 1])
                            i = b[2]
                            continue
                        put(("anti", toks_body, d.val[1:]), t, toks[k - 1])
                        i = k
                        continue
            except _MATH_ERRORS:
                pass
        elif t.kind == "name" and t.val == "d" and i + 2 < n and toks[i + 1].val == "/" \
                and toks[i + 2].kind == "diff" and not toks[i + 2].sp:
            p = _Parser(toks, i + 3, n)       # "d/dx (3x + 1)⁴"
            try:
                body = p.term()
                put(("ddx", body, toks[i + 2].val[1:]), t, toks[p.i - 1])
                i = p.i
                continue
            except _MATH_ERRORS:
                pass
        elif t.kind == "word" and t.val.lower() == "integral":
            j = i + 1
            node = None
            if j < n and toks[j].val == "of":
                p = _Parser(toks, j + 1, n)
                try:
                    body = p.expr()
                    if p.peek() is not None and p.peek().kind == "diff":
                        p.i += 1
                    b = _bounds(toks, p.i)
                    if b:
                        if body[0] == "var":
                            node = ("int", body[1], None, b[0], b[1])
                        elif _one_var(body):
                            node = ("int", body, _one_var(body), b[0], b[1])
                        j = b[2]
                except _MATH_ERRORS:
                    node = None
            else:
                b = _bounds(toks, j)          # "the integral from 0 to 5 of (10 − 2t) dt"
                if b and b[2] < n and toks[b[2]].val == "of":
                    p = _Parser(toks, b[2] + 1, n)
                    try:
                        body = p.expr()
                        d = p.peek()
                        if d is not None and d.kind == "diff":
                            node, j = ("int", body, d.val[1:], b[0], b[1]), p.i + 1
                    except _MATH_ERRORS:
                        node = None
            if node is not None:
                first = t
                while out and out[-1].kind == "word" and out[-1].val.lower() in ("the", "definite"):
                    first = out.pop()
                put(node, first, toks[j - 1])
                i = j
                continue
        elif t.kind == "open" and t.val == "[":
            p = _Parser(toks, i, n)
            try:
                body = p.atom()
                b = _bounds(toks, p.i)
                if b and _one_var(body):
                    put(("bracket", body, _one_var(body), b[0], b[1]), t, toks[b[2] - 1])
                    i = b[2]
                    continue
            except _MATH_ERRORS:
                pass
        out.append(t)
        i += 1
    return out


# --------------------------------------------------------------------------
# reading the two sides of a sign

# A word may stand before a complete expression ("a total of", "so", "Then").
# These may not: they belong to the arithmetic, or make the number a label.
_NOT_BEFORE = {"mod", "choose", "base", "least", "most", "greatest", "root", "over", "times",
               "plus", "minus", "divided", "multiplied", "squared", "cubed", "remainder", "per",
               "half", "twice", "double", "triple", "power", "between", "than"}
_LABELS = {"row", "column", "figure", "step", "trial", "question", "item", "point", "class", "group",
           "type", "case", "day", "week", "year", "grade", "level", "stage", "term", "part", "number", "no"}
_OF_AFTER = {"total", "sum", "difference", "product", "value", "mean", "area", "volume", "slope",
             "distance", "length", "perimeter", "height", "speed", "average", "median", "range"}
_NOT_AFTER = {"remainder", "R", "r", "choose", "divided", "multiplied", "mod", "out"}
_OPERATOR_WORDS = {"times", "plus", "minus", "over", "from"}
_MATHY = {"num", "frac", "name", "fn", "log", "root", "const", "op", "sup", "node", "bar"}


def _left(toks: List[Tok], i: int) -> int:
    """Index where the expression that ends just before the sign ``i`` begins."""
    j = i
    # "t=1/2 h=100": without spaces round the sign, a space ends the item
    compact = not toks[i].sp
    while j > 0:
        t = toks[j - 1]
        nxt = toks[j] if j < i else None
        if compact and nxt is not None and nxt.sp and nxt.kind != "op" and t.kind != "op":
            break
        if t.kind == "close":
            depth, k = 0, j - 1
            while k >= 0:
                if toks[k].kind == "close":
                    depth += 1
                elif toks[k].kind == "open":
                    depth -= 1
                    if depth == 0:
                        break
                k -= 1
            if k < 0:
                raise Unread("bracket")
            if nxt is not None and nxt.sp and nxt.kind in ("open", "num", "name", "frac") \
                    and nxt.val not in _UNITS:
                break                         # "(37 miles) 4 + 5": a remark, then the sum
            j = k
            continue
        if t.kind in _MATHY:
            if nxt is not None and nxt.sp and t.kind not in ("op", "fn", "log") and not (
                    nxt.val in _UNITS and _ends_number(t)) and not (
                    nxt.kind == "num" and t.val in _UNITS and j >= 2 and toks[j - 2].kind == "num"
                    and j + 1 < i and toks[j + 1].val in _UNITS) \
                    and nxt.kind in ("num", "frac", "open", "name", "const"):
                break                         # two figures side by side: not one expression
            j -= 1
            continue
        if t.kind == "word" and (t.val in _UNITS and j > 1 and _ends_number(toks[j - 2])
                                 or _is_label(toks, j - 1)):
            if nxt is not None and nxt.sp and nxt.kind != "op" and not (
                    nxt.kind == "num" and j + 1 < i and toks[j + 1].val in _UNITS):
                break
            j -= 1
            continue
        break
    if j == i:
        raise Unread("nothing before the sign")
    if j > 0:
        _check_before(toks, j)
    return j


def _ends_number(t: Tok) -> bool:
    return t.kind in ("num", "frac", "close", "sup", "word") or t.kind == "op" and t.val in "/·"


def _check_before(toks: List[Tok], j: int) -> None:
    """The token before a left side must be a real boundary."""
    t = toks[j - 1]
    if t.kind in ("rel", "open"):
        return
    if t.kind == "punct":
        if t.val == ":" and j > 1 and toks[j - 2].kind in ("num", "frac", "close", "name") \
                and (t.sp or not toks[j].sp):
            raise Unread("ratio")
        if t.val in "′″‴∘":
            raise Unread("a function in symbols")   # "(V⁻¹)′(50) = 0.25"
        if t.val in "±∓⟨,":
            if t.val == ",":
                return
            raise Unread("list")
        return
    if t.kind == "word":
        w = t.val
        if not toks[j].sp:
            raise Unread("a function in words")
        if toks[j].kind == "op" and j + 1 < len(toks) and toks[j + 1].sp:
            raise Unread("the end of a sum")  # "base + 2y² = 28"
        if w == "of" and not (j > 1 and toks[j - 2].val in _OF_AFTER):
            raise Unread("a part of something")     # "half of 68% = 34%"
        if w.lower() in _NOT_BEFORE or w.lower() in _LABELS and toks[j].kind == "num":
            raise Unread(f"after {w!r}")
        if w == "to" or w == "and":           # "from 0 to 3 =", "the LCM of 6 and 8 ="
            opener = {"from"} if w == "to" else {"between", "of"}
            for k in range(j - 2, max(-1, j - 14), -1):
                u = toks[k]
                if u.kind in ("rel", "punct"):
                    break
                if u.kind == "word" and u.val.lower() in opener:
                    raise Unread("limits")
        return
    if t.kind == "name" and toks[j].sp and not toks[j].kind == "op" and not (
            t.val in _UNITS and j > 1 and _ends_number(toks[j - 2])):
        if re.fullmatch(r"[A-Za-z]\d*", t.val) and t.val not in "Rr":
            return                            # "Plan B 40 + 15 = 55"
    raise Unread(f"after {t.val!r}")


def _right(toks: List[Tok], i: int, opened: bool = False):
    """(tree, next index) of the complete expression that begins after sign ``i``.
    ``opened``: the left side stands after "from", as in "from 18 − 2 = 16 to 20"."""
    p = _Parser(toks, i + 1, len(toks))
    node = p.expr()
    t = p.peek()
    if t is not None:
        nxt = p.peek(1)
        if t.kind in ("op", "num", "frac", "sup", "bar", "const"):
            raise Unread(f"followed by {t.val!r}")
        if t.kind in ("name", "open", "diff") and not t.sp:
            raise Unread(f"followed by {t.val!r}")
        if t.kind == "name" and t.val in _NOT_AFTER and nxt is not None and nxt.kind == "num":
            raise Unread("remainder")
        if t.kind == "word":
            if t.val.lower() in _NOT_AFTER:
                raise Unread(f"followed by {t.val!r}")
            number = nxt is not None and nxt.kind in ("num", "frac", "open", "const")
            if number and (t.val == "to" and not opened or t.val in _OPERATOR_WORDS):
                raise Unread("ratio or limits")
        if t.kind == "punct" and t.val == ":" and nxt is not None and nxt.kind in ("num", "frac") \
                and (t.sp or not nxt.sp):
            raise Unread("ratio")
        if t.kind == "punct" and t.val in "±∓⟩":
            raise Unread("list")
    return node, p.i


class Claim(NamedTuple):
    lhs: str
    rhs: str
    left: tuple
    right: tuple
    rel: str           # "=" or "≈"
    var: Optional[str]  # set when the claim is an identity in this variable
    start: int
    end: int
    after: str = ""    # the word that follows the right side
    gives: Optional[tuple] = None   # the figure after "gives": "20 = 4v² gives 2.2 m/s"
    before: str = ""   # the word before the left side
    empty: bool = False  # the sentence goes on to say that it has no solution
    aside: bool = False  # the left side may belong to something else: "the speed at t = 2 ≈ 2.27"
    defines: Optional[tuple] = None  # (name, (variable, body)) once the claim is judged


_GIVEN = re.compile(r"\b(?:If|if|When|With|For|Let|Suppose|Given)\b[^.\n]*$")


def _word_before(toks: List[Tok], j: int, src: str) -> str:
    """"so", "gives", ":" … and "Check:" for a colon after a word."""
    if j == 0:
        return ""
    if toks[j - 1].val == "and" and _GIVEN.search(src, 0, toks[j - 1].start):
        return "given"                        # "If f(x) = x² and x = −3, …"
    colon = toks[j - 1].val == ":" and j > 1 and toks[j - 2].kind == "word"
    return f"{toks[j - 2].val}:" if colon and toks[j - 2].val in ("Check", "Test", "Try") else str(toks[j - 1].val)


_NO_SOLUTION = re.compile(r"(?:[^.\n]|\.(?=\d))*?(?:\bno (?:real |other )?(?:solutions?|roots?|zeros?)|"
                          r"must not|is impossible)\b")


def _given_figure(toks: List[Tok], k: int) -> Optional[tuple]:
    if k + 1 >= len(toks) or toks[k].val != "gives" or toks[k + 1].kind not in ("num", "frac", "root", "op"):
        return None
    p = _Parser(toks, k + 1, len(toks))
    try:
        node = p.expr()
    except _MATH_ERRORS:
        return None
    t = p.peek()
    return None if _names(node) or t is not None and t.kind in ("rel", "op") else node


_RATIO = re.compile(r"(?<![\d:.,])(\d+(?:\.\d+)?(?:\s?:\s?\d+(?:\.\d+)?)+)\s*=\s*"
                    r"(\d+(?:\.\d+)?(?:\s?:\s?\d+(?:\.\d+)?)+)(?![\d:])(?!\.\d)")


def _ratio_node(text: str) -> tuple:
    return ("ratio", tuple(Fraction(x) for x in re.split(r"\s*:\s*", text.strip())))


def _intervals(toks: List[Tok], src: str) -> List[Claim]:
    """"0.60 ± 0.048 = 0.552 to 0.648", "0.40 ± 1.96(0.04) = 0.40 ± 0.0784"."""
    out = []
    for p in [i for i, t in enumerate(toks) if t.kind == "op" and t.val == "±"]:
        try:
            j = _left(toks, p)
            a = _Parser(toks, j, p)
            mid = a.expr()
            b = _Parser(toks, p + 1, len(toks))
            off = b.expr()
            if a.i != p or b.peek() is None or b.peek().kind != "rel" or b.peek().val not in "=≈":
                continue
            rel = b.peek().val
            c = _Parser(toks, b.i + 1, len(toks))
            first = c.expr()
            link = c.peek()
            if link is None or link.val not in ("±", "to"):
                continue
            d = _Parser(toks, c.i + 1, len(toks))
            second = d.expr()
        except _MATH_ERRORS:
            continue
        start, end = toks[j].start, toks[d.i - 1].end
        lhs, rhs = src[start:toks[b.i - 1].end], src[toks[b.i + 1].start:end]
        pairs = [(mid, first), (off, second)] if link.val == "±" else \
            [(("sub", mid, off), first), (("add", mid, off), second)]
        out += [Claim(lhs, rhs, x, y, rel, None, start, end) for x, y in pairs]
    return out


def read_claims(text: str) -> Tuple[List[Claim], int]:
    """(claims read, signs seen)."""
    src = text.replace("$", "")
    if "=" not in src and "≈" not in src:
        return [], 0
    out: List[Claim] = []
    toks = merge_integrals(tokenize(text))
    signs = [i for i, t in enumerate(toks) if t.kind == "rel" and t.val in "=≈"]
    head = None                               # (function, variable) this chain defines
    prev_end = -1
    for i in signs:
        try:
            j = _left(toks, i)
            p = _Parser(toks, j, i)
            left = p.expr()
            if p.i != i:
                raise Unread("left side")
        except _MATH_ERRORS:
            left, j = None, i
        try:
            right, k = _right(toks, i, j > 0 and str(toks[j - 1].val).lower() == "from")
        except _MATH_ERRORS:
            right, k = None, i + 1
        if head is not None and prev_end != i:
            head = None                       # the chain "f(x) = … = …" is broken
        if left is not None and left[0] == "call" and left[2][0] == "var" and left[2][1] != "e":
            head = (left[1], left[2][1])
        elif left is not None and left[0] in ("ddx", "anti"):
            head = (left[0], left[2])
        prev_end = k
        if right is None:
            continue
        if left is not None and _has(left, "unit") and not _has(right, "unit") and printed(left) \
                and (left[0] != "deg"):
            continue                          # "1 yd = 3 paces", "150 km = $375", "20 terms = 20(5 + 81)/2"
        if left is not None:
            var = None
            if head is not None:
                free = _names(right, ("var",)) - {"e"}
                if head[1] in free and (left[0] in ("call", "ddx", "anti") and head[0] in left[:2] or
                                        head[1] in _names(left, ("var",))):
                    var = head[1]
            out.append(Claim(src[toks[j].start:toks[i - 1].end].strip(),
                             src[toks[i + 1].start:toks[k - 1].end].strip(),
                             left, right, toks[i].val, var, toks[j].start, toks[k - 1].end,
                             str(toks[k].val) if k < len(toks) and toks[k].kind == "word" else "",
                             _given_figure(toks, k),
                             _word_before(toks, j, src),
                             bool(_NO_SOLUTION.match(src, toks[k - 1].end)),
                             j > 2 and toks[j - 1].kind == "rel" and toks[j - 2].kind == "name"
                             and toks[j - 3].val in ("at", "when", "where")))
        if head is not None and left is not None and left[0] == "call" and left[1] == head[0] \
                and left[2] == ("var", head[1]):
            free = _names(right, ("var",)) - {"e"}
            if free == {head[1]}:
                out[-1] = out[-1]._replace(var=head[1], defines=(head[0], (head[1], right)))
    out += _intervals(toks, src)
    for m in _RATIO.finditer(src):
        out.append(Claim(m.group(1), m.group(2), _ratio_node(m.group(1)), _ratio_node(m.group(2)),
                         "=", None, m.start(), m.end()))
    return out, len(signs)


# --------------------------------------------------------------------------
# what the prompt gives

_CONDITION = re.compile(r"\b(?:for|if|when|where)\s+(?:all\s+)?[−\d.]*\s*[a-z]?\s*[<>≤≥]|\b(?:otherwise|if [a-z] is)\b")


def context(prompt: str, given: str = "") -> Context:
    """The functions and values the prompt states. ``given``: what else the student
    sees (a table), whose decimals are data and not roundings."""
    ctx = Context()
    ctx.imaginary = bool(_IMAGINARY.search(prompt))
    ctx.exact.update(re.findall(r"\d*\.\d+", (prompt + " " + given).replace(",", "")))
    if "=" not in prompt and "≈" not in prompt:
        return ctx
    toks = merge_integrals(tokenize(prompt))
    pieces = len(_CONDITION.findall(prompt))
    for i, t in enumerate(toks):
        if t.kind != "rel" or t.val not in "=≈":
            continue
        try:
            j = _left(toks, i)
            p = _Parser(toks, j, i)
            left = p.expr()
            if left[0] in ("log", "fn") and p.i == i:
                right, _ = _right(toks, i)
                if printed(right):
                    ctx.given[left] = _Eval()(right)
            if p.i != i or left[0] != "call" or t.val != "=":
                continue
        except _MATH_ERRORS:
            continue
        name, arg = left[1], left[2]
        try:
            right, k = _right(toks, i)
        except _MATH_ERRORS:
            if arg[0] == "var":
                ctx.blocked.add(name)         # defined by something this module cannot read
            continue
        free = _names(right, ("var",)) - {"e"}
        if arg[0] == "var" and arg[1] != "e":
            if name in ctx.funcs or pieces > 1 or not free and not _names(right, ("call",)):
                ctx.blocked.add(name)         # a rule for each part of the domain, or "f(x) = 5"
            else:
                ctx.funcs[name] = (arg[1], right)
        else:
            try:
                ev = _Eval()
                ctx.points.setdefault(name, []).append((ev(arg), ev(right)))
            except _MATH_ERRORS:
                pass
    return ctx


# --------------------------------------------------------------------------
# judging a claim


def _close(a, b, rel: float = 1e-9) -> bool:
    if isinstance(a, Fraction) and isinstance(b, Fraction):
        return a == b
    if isinstance(a, complex) or isinstance(b, complex):
        return abs(a - b) <= rel * max(abs(a), abs(b)) + 1e-13
    fa, fb = float(a), float(b)
    return abs(fa - fb) <= rel * max(abs(fa), abs(fb)) + 1e-13


class _Printed(NamedTuple):
    """A side that is one printed figure: its value and half a unit in its last place."""
    value: object
    half: float
    whole: bool        # printed without decimals
    percent: bool


def printed(node, units: bool = False) -> Optional[_Printed]:
    kind = node[0]
    if kind in ("group", "deg"):
        return printed(node[1], units)
    if kind == "neg":
        p = printed(node[1], units)
        return p and p._replace(value=-p.value)
    if kind == "num":
        d = len(node[2].split(".")[1]) if "." in node[2] else 0
        return _Printed(node[1], 0.5 * 10.0 ** -d, d == 0, False)
    if kind == "sci":
        p = printed(node[1])
        scale = _Eval()(("pow", ("num", Fraction(10), "10"), node[2]))
        return _Printed(p.value * scale, p.half * float(scale), False, False)
    if kind == "pct":
        p = printed(node[1])
        return p and _Printed(p.value / 100, p.half / 100, p.whole, True)
    if kind == "unit":
        p = printed(node[1])
        f = _factor(node, units)
        return p and _Printed(p.value * f, p.half * float(f), p.whole, p.percent)
    if kind == "mul" and node[1][0] == "num" and "." in node[1][2] and node[2][0] in ("pi", "root"):
        p = printed(node[1])                  # "0.27π"
        try:
            c = float(_Eval()(node[2]))
        except _MATH_ERRORS:
            return None
        return _Printed(float(p.value) * c, p.half * c, False, False)
    return None


def _short(v) -> bool:
    """The value ends within two decimals, so "=" with a whole number is wrong."""
    return abs(float(v) * 100 - round(float(v) * 100)) < 1e-9 * max(1.0, abs(float(v)))


def _rounds_to(true, p: _Printed, loose: bool) -> bool:
    """``p`` is the correct rounding of ``true`` at the precision printed. A whole
    number after "=" may stand for a value that never ends (41/59 × 100 = 69), not
    for one that could have been written out (446.4)."""
    if abs(float(true) - float(p.value)) > p.half * (1 + 1e-9):
        return False
    if p.whole and not loose:
        return not _short(float(true) * (100 if p.percent else 1))
    return True


def _decimals(node, out: Optional[list] = None) -> List[str]:
    """The decimal figures printed in an expression."""
    out = [] if out is None else out
    if node[0] == "num" and "." in node[2] and node[2] not in out:
        out.append(node[2])
    for c in node[1:]:
        if isinstance(c, tuple) and c and isinstance(c[0], str):
            _decimals(c, out)
    return out


def _behind(text: str, ctx: Context) -> List[object]:
    """Exact values a printed decimal may stand for: one the text worked out and
    rounded to it before, or a simple fraction it shows as a decimal: thirds (3.33 is
    10/3) and, from three places on, sevenths, ninths and elevenths (0.857 is 6/7).
    A decimal the question gives is what it says."""
    out = list(ctx.carried.get(text, ()))
    digits = len(text.split(".")[1])
    if not out and digits >= 2 and text not in ctx.exact:
        v = Fraction(text)
        for q in (3, 6, 7, 9, 11) if digits >= 3 else (3,):
            f = Fraction(round(v * q), q)
            if f.denominator == q and abs(f - v) <= Fraction(1, 2 * 10 ** digits):
                out.append(f)
    return out


def _agree(a, b, claim: Claim, units: bool, loose: bool, rel: float) -> bool:
    if _close(a, b, rel):
        return True
    pr, pl = printed(claim.right, units), printed(claim.left, units)
    if pr is not None and _rounds_to(a, pr, loose):
        return True
    if pl is not None and pr is None and _rounds_to(b, pl, loose):
        return True
    # "33/69 × 100 ≈ 48%", "10 + 20 + 20 = 50%": the % is a label on a number
    # that is already a percent
    if pr is not None and pr.percent:
        lab = _Printed(pr.value * 100, pr.half * 100, pr.whole, False)
        if _close(a, lab.value, rel) or _rounds_to(a, lab, loose):
            return True
    if claim.after in _DOWN and pr is not None and float(a) < 0 and _agree(
            -a, b, claim._replace(after=""), units, loose, rel):
        return True                           # "(29 − 120) ÷ 120 × 100 ≈ 76% decrease"
    if pl is not None and pl.percent and pr is not None and not pr.percent and _close(a * 100, b, rel):
        return True
    return False


_DOWN = {"decrease", "drop", "decline", "reduction", "less", "lower", "loss"}
_LOOSE = re.compile(r"\b(?:about|round|rounded|rounds|rounding|nearest|approximately|roughly)\b", re.I)


def _factor_in(claim: Claim, ratio) -> bool:
    """The working itself multiplies or divides by the factor between two units:
    "1.5 km × 1,000 = 1,500 m"."""
    figures = {n for side in (claim.left, claim.right) for n in _figures(side)}
    return ratio in figures or 1 / ratio in figures


def _figures(node) -> set:
    out = {node[1]} if node[0] == "num" else set()
    for c in node[1:]:
        if isinstance(c, tuple) and c and isinstance(c[0], str):
            out |= _figures(c)
    return out


def _readings(claim: Claim) -> List[bool]:
    """Whether to count the units: [True], [False], or both in turn."""
    left, right = _has(claim.left, "unit"), _has(claim.right, "unit")
    if not left and not right:
        return [False]
    if left and right:
        a, b = dimensions(claim.left), dimensions(claim.right)
        if a is not None and a == b:
            return [True]
        return [False]                        # "3.2 mL ÷ 20 min = 0.16 mL per minute"
    scaled = any(_has_scale(side) for side in (claim.left, claim.right))
    return [False, "scale"] if scaled else [False]    # "400 ÷ 5 = 80 thousand", either way


def _has_scale(node) -> bool:
    if node[0] == "unit" and node[4] != 1:
        return True
    return any(isinstance(c, tuple) and c and isinstance(c[0], str) and _has_scale(c) for c in node[1:])


def judge(claim: Claim, ctx: Optional[Context] = None, text: str = "") -> Optional[bool]:
    """True or False, or None when the claim cannot be evaluated."""
    ctx = ctx or Context()
    verdict = _verdict(claim, ctx, text)
    if verdict is False and ctx.given:        # "log 16807 = 5·log 7 ≈ 4.25", with the log 7 given
        ctx.values = ctx.given
        try:
            verdict = _verdict(claim, ctx, text)
        finally:
            ctx.values = {}
    return verdict


def _verdict(claim: Claim, ctx: Context, text: str) -> Optional[bool]:
    if claim.left[0] == "ratio":
        a, b = claim.left[1], claim.right[1]
        if len(a) != len(b) or 0 in a or 0 in b:
            return None
        return all(x * b[0] == y * a[0] for x, y in zip(a, b))
    if claim.var is not None:
        return _identity(claim, ctx)
    loose = claim.rel == "≈" or bool(_LOOSE.search(text))
    turns = [False]
    if _has(claim.left, "deg") != _has(claim.right, "deg") and not _has(claim.left, "fn") \
            and (_has(claim.left, "pi") or _has(claim.right, "pi")):
        turns.append(True)                    # "7π/6 = 210°"
    verdict: Optional[bool] = None
    wrong = None if claim.aside else False
    if claim.rel == "≈" and not printed(claim.right) and not printed(claim.left):
        a, b = number(claim.left, ctx), number(claim.right, ctx)
        if a is not None and b is not None:
            if abs(float(a) - float(b)) <= _slack(claim, ctx, float(a) - float(b)):
                return True                   # "log 2 + log 3 ≈ 0.30 + 0.48"
            if abs(float(a) - float(b)) <= 0.01 * abs(float(b)):
                return None                   # "e^0.1 ≈ 1 + 0.1 + 0.005": no figure to round
    for units in _readings(claim):
        for turn in turns:
            verdict = _judge(claim, ctx, units, turn, loose)
            if verdict is not False:
                return verdict
    if _readings(claim) == [True] and (r := _unit_ratio(claim)) not in (None, 1) and _factor_in(claim, r):
        verdict = _judge(claim, ctx, False, False, loose)
    return wrong if verdict is False else verdict


def _slack(claim: Claim, ctx: Context, gap: float) -> float:
    """How far the two sides can move apart if each decimal is a rounded figure."""
    total = 0.0
    for f in dict.fromkeys(_decimals(claim.left) + _decimals(claim.right)):
        up = Fraction(f) + Fraction(1, 2 * 10 ** len(f.split(".")[1]))
        ev = _Eval(ctx, subst={f: up})
        try:
            total += abs(float(ev(claim.left)) - float(ev(claim.right)) - gap)
        except _MATH_ERRORS:
            return 0.0
    return total * (1 + 1e-9)


def _unit_ratio(claim: Claim):
    """How many times larger the units on the right are than those on the left."""
    try:
        with_l, with_r = _Eval(units=True)(claim.left), _Eval(units=True)(claim.right)
        without_l, without_r = _Eval()(claim.left), _Eval()(claim.right)
        return (with_r / without_r) / (with_l / without_l)
    except _MATH_ERRORS:
        return None


def _judge(claim: Claim, ctx: Context, units: bool, turn: bool, loose: bool) -> Optional[bool]:
    def both(subst=None):
        ev = _Eval(ctx, units=units, subst=subst)
        a, b = ev(claim.left), ev(claim.right)
        if turn:
            if _has(claim.left, "deg"):
                b = b * 180 / math.pi
            else:
                a = a * 180 / math.pi
        return a, b, 1e-6 if ev.approx else 1e-9

    try:
        a, b, rel = both()
    except _MATH_ERRORS:
        return None
    if isinstance(a, complex) or isinstance(b, complex):
        return _close(a, b)
    if _agree(a, b, claim, units, loose, rel):
        _carry(claim.right, a, ctx, units)
        return True
    # A figure in the working that is itself rounded may stand for its exact value.
    figures = _decimals(claim.left) + ([] if printed(claim.right) else _decimals(claim.right))
    options = [(f, _behind(f, ctx)) for f in dict.fromkeys(figures)]
    options = [(f, vals) for f, vals in options if vals][:4]
    for pick in product(*[[None] + vals for _, vals in options]):
        subst = {f: v for (f, _), v in zip(options, pick) if v is not None}
        if not subst:
            continue
        try:
            a2, b2, rel2 = both(subst)
        except _MATH_ERRORS:
            continue
        if _agree(a2, b2, claim, units, loose, rel2):
            _carry(claim.right, a2, ctx, units)
            return True
    # "10 × 0.0230 = (0.4)³(0.6)²·10": working on both sides, so the rounded figure
    # is judged by its own rounding interval (three digits or more, one at a time)
    if printed(claim.left, units) is None and printed(claim.right, units) is None:
        for f in dict.fromkeys(_decimals(claim.left) + _decimals(claim.right)):
            if len(f.replace(".", "").lstrip("0")) < 3:
                continue
            half = Fraction(1, 2 * 10 ** len(f.split(".")[1]))
            gaps = []
            for v in (Fraction(f) - half, Fraction(f) + half):
                a2, b2, _ = both({f: v})
                gaps.append(float(a2) - float(b2))
            if gaps[0] * gaps[1] <= 0:
                return True
    return False


def _carry(node, true, ctx: Context, units: bool = False) -> None:
    """Remember the exact value behind a figure the text has just rounded."""
    while node[0] in ("group", "unit", "deg", "neg"):
        if node[0] == "neg":
            true = -true
        elif node[0] == "unit" and units:
            true = true / _factor(node, units)
        node = node[1]
    if node[0] == "num" and "." in node[2]:
        if _close(true, node[1]):
            ctx.exact.add(node[2])
            return
        vals = ctx.carried.setdefault(node[2], [])
        if true not in vals:
            vals.append(true)


def _letters_of(call, ctx: Context) -> Optional[set]:
    """The constants in the rule of the function a call names."""
    if call[0] != "call":
        return None
    name = call[1]
    while name not in ctx.funcs:
        name = _antiprime(name)
        if name is None:
            return None
    param, body = ctx.funcs[name]
    return _names(body, ("var",)) - {"e", param}


_SAMPLES = (0.7320508, 1.3178372, 2.2360680, 3.4142136, 0.2718282)


def _identity(claim: Claim, ctx: Context) -> Optional[bool]:
    """"f′(x) = 3x² − 48 = 3(x − 4)(x + 4)": equal at every point tried. Other
    letters (k, a, b) are constants, given values of their own."""
    if claim.right[0] == "call" and claim.left[0] == "call":
        return None                           # "f(x) = g(x)" is an equation to solve
    if claim.left[0] == "anti":               # "∫ 5/x dx = 5 ln x + C"
        claim = claim._replace(left=("ddx", claim.right, claim.var), right=claim.left[1])
    letters = (_names(claim.left, ("var",)) | _names(claim.right, ("var",))) - {"e"}
    if ctx.imaginary:
        letters -= {"i"}
    if any(len(v) > 1 for v in letters):
        return None
    given = _letters_of(claim.left, ctx)
    if given is not None and letters - given - {claim.var}:
        return None                           # "f(t) = a·bᵗ" names a kind of function
    seen = 0
    for s in _SAMPLES:
        env = {v: s * (1 + 0.37 * i) for i, v in enumerate(sorted(letters - {claim.var}), 1)}
        env[claim.var] = s
        try:
            ev = _Eval(ctx, env)
            a, b = float(ev(claim.left)), float(ev(claim.right))
        except _MATH_ERRORS:
            continue
        seen += 1
        if not _close(a, b, 1e-5) and abs(a - b) > 1e-6:
            return False
    return True if seen >= 2 else None


# --------------------------------------------------------------------------
# solved equations: "6x + 1 = 25: 6x = 24, so x = 4"


def stated(claims: Iterable[Claim], ctx: Optional[Context] = None) -> Dict[str, List[tuple]]:
    """Every value the text gives a letter ("x = 4", "t = √9 = 3"): letter ->
    [(value, printed figure or None)]."""
    out: Dict[str, List[tuple]] = {}
    for c in claims:
        if c.left[0] == "ratio":
            continue
        for a, b in ((c.left, c.right), (c.right, c.left)):
            if a[0] == "var" and a[1] != "e" and not _names(b, ("var",)) - {"e"}:
                try:
                    out.setdefault(a[1], []).append((_Eval(ctx)(b), printed(b), _has(b, "deg")))
                except _MATH_ERRORS:
                    pass
                break
    return out


def _solves(claim: Claim, letters: List[str], picks, ctx: Optional[Context]) -> bool:
    env = {v: val for v, (val, _, _) in zip(letters, picks)}

    def gap(env):
        ev = _Eval(ctx, env, degrees=any(deg for _, _, deg in picks))
        a, b = float(ev(claim.left)), float(ev(claim.right))
        return a - b, abs(a) + abs(b)

    d, size = gap(env)
    if abs(d) <= 1e-7 * max(size, 1e-6):
        return True
    # a rounded solution solves the equation somewhere inside its rounding interval
    slack = 0.0
    for v, (val, p, _) in zip(letters, picks):
        if p is not None and not p.whole:
            lo, hi = gap({**env, v: float(val) - p.half})[0], gap({**env, v: float(val) + p.half})[0]
            if len(letters) == 1:
                return lo * hi <= 0
            slack += max(abs(lo - d), abs(hi - d))
    return abs(d) <= slack


_CONCLUDES = {"so", "gives", "→", "or", "and", "is", "means", "only", ":"}


def solutions(text_claims: List[Claim], prompt_claims: List[Claim],
              ctx: Optional[Context] = None) -> List[Tuple[Claim, bool]]:
    """Equations in unknowns the text gives values for, each with whether some
    stated value solves it. Letters the text never gives a value are left alone.
    A value the text concludes ("so x = 5", "x = 2 or x = 5") that solves none of
    the equations in its letter is returned as a failure too."""
    values = stated(text_claims, ctx)
    out: List[Tuple[Claim, bool]] = []
    empty = {(c.lhs, c.rhs) for c in [*prompt_claims, *text_claims] if c.empty}
    for c in [*prompt_claims, *text_claims]:
        if c.left[0] == "ratio" or c.rel == "≈" and not printed(c.right) or (c.lhs, c.rhs) in empty:
            continue
        if c.gives is not None:               # its own solution, whatever else the text solves
            own = (_names(c.left, ("var",)) | _names(c.right, ("var",))) - {"e"}
            if len(own) == 1 and not _names(c.left, ("call",)) and not _names(c.right, ("call",)) \
                    and c.left[0] != "var" and c.right[0] != "var":
                try:
                    ok = _solves(c, list(own), [(_Eval(ctx)(c.gives), printed(c.gives), _has(c.gives, "deg"))], ctx)
                    out.append((c, ok))
                    continue
                except _MATH_ERRORS:
                    pass
        called = _names(c.left, ("call",)) | _names(c.right, ("call",))
        if any(v not in values or ctx is not None and (ctx.known(v) or v in ctx.points) for v in called):
            continue                          # f(x) = 5; but w(w + 7) = 228 is a product
        letters = sorted((_names(c.left, ("var",)) | _names(c.right, ("var",)) | called) - {"e"})
        if not letters or len(letters) > 3 or any(v not in values for v in letters):
            continue
        if called - _names(c.left, ("var",)) - _names(c.right, ("var",)):
            continue
        bare = c.left[0] == "var" or c.right[0] == "var"
        if bare and (len(letters) > 1 or not _names(c.left, ("var",)) or not _names(c.right, ("var",))):
            continue                          # "x = 4" is a statement, "y = 2x" a rule
        verdict = None
        for picks in list(product(*[values[v] for v in letters]))[:64]:
            try:
                if _solves(c, letters, picks, ctx):
                    verdict = True
                    break
                verdict = False
            except _MATH_ERRORS:
                continue
        if verdict is not None:
            out.append((c, verdict))
    single = [(next(iter(v)), c) for c, _ in out
              if len(v := (_names(c.left) | _names(c.right)) - {"e"}) == 1]
    for c in text_claims:
        if c.left[0] != "var" or c.before not in _CONCLUDES or c.after in ("gives", "both") or _names(c.right):
            continue                          # "x = 1.9 gives C = 72.2" tries a value
        letter = c.left[1]
        equations = [eq for v, eq in single if v == letter]
        try:
            pick = [(_Eval(ctx)(c.right), printed(c.right), _has(c.right, "deg"))]
            if equations and not any(_solves(eq, [letter], pick, ctx) for eq in equations):
                out.append((c, False))
        except _MATH_ERRORS:
            pass
    return out


@lru_cache(maxsize=256)
def tree(text: str):
    """The tree of a text that is one expression; :class:`Unread` if it is not."""
    toks = merge_integrals(tokenize(text))
    p = _Parser(toks, 0, len(toks))
    node = p.expr()
    if p.i != len(toks):
        raise Unread("more than one expression")
    return node


def evaluate(node, ctx: Optional[Context] = None, env: Optional[dict] = None):
    """The value of a tree; ``env`` gives values to its variables."""
    return _Eval(ctx, env)(node)


def apply(name: str, x, ctx: Context):
    """The value at ``x`` of a function (or a derivative) the question defines."""
    return _Eval(ctx).apply(name, x)


def integrate(f, a: float, b: float):
    return _clean(_integrate(f, a, b))


def value(text: str, ctx: Optional[Context] = None):
    """The number a whole text states ("9π/8", "5e²", "12 m/s"), or None."""
    try:
        return evaluate(tree(text), ctx)
    except _MATH_ERRORS:
        return None


def number(node, ctx: Optional[Context] = None):
    """The value of one side of a claim, units left out, or None."""
    if node[0] == "ratio":
        return None
    try:
        return _Eval(ctx)(node)
    except _MATH_ERRORS:
        return None


def is_value(claim: Claim) -> bool:
    """"x = 5": the claim gives a letter a value."""
    return claim.left[0] == "var" and not _names(claim.right)


def plain(claim: Claim) -> bool:
    """The claim is arithmetic only: no function, integral or variable in it."""
    return claim.var is None and claim.left[0] != "ratio" and not any(
        _has(side, k) for side in (claim.left, claim.right)
        for k in ("var", "call", "int", "bracket", "anti", "ddx", "fn", "log"))


_IMAGINARY = re.compile(r"imaginary|complex num|\bi² = −1|[Pp]owers of i\b|√\(?−")


def judge_text(text: str, ctx: Optional[Context] = None) -> Tuple[List[Tuple[Claim, Optional[bool]]], int]:
    """Every claim in ``text`` with its verdict, and the number of signs seen."""
    ctx = ctx if ctx is not None else Context()
    claims, signs = read_claims(text)
    ctx.imaginary = ctx.imaginary or bool(_IMAGINARY.search(text))
    out = []
    for c in claims:
        out.append((c, judge(c, ctx, text)))
        # "g′(x) = 3x² + 1, so g′(2) = 13": from here on the text may use g′
        if c.defines and not ctx.known(c.defines[0]) and c.defines[0] not in ctx.blocked:
            ctx.funcs[c.defines[0]] = c.defines[1]
    return out, signs
