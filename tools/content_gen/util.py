"""Shared helpers for the SAT content generators.

Generators return a *question body* dict (no ids/exam metadata); the orchestrator
in tools/generate_content.py attaches question_id, lesson_id, exam fields, etc.

The body dict uses these keys:
    question_type, subskill, prompt, explanation, answer_verification,
    estimated_time_seconds, tags
and EITHER:
    choices (list of {id,text,rationale}) + correct_choice         # MC-style
or:
    answer ({type,value,accepted,tolerance[,mistakes]})            # student_produced
optionally:
    stimulus ({type,...})                                          # passage/table
"""
from __future__ import annotations

import random
import re
from fractions import Fraction

LETTERS = ["A", "B", "C", "D", "E", "F"]

# How many answer choices a multiple-choice item should carry. The SAT uses 4;
# the ACT Math test uses 5. The exam plan sets this before generating, and
# ``mc`` trims surplus *distractors* (never the correct choice) down to it, so a
# family can always supply 4 distractors and work for both exams.
OPTION_COUNT = 4


def set_option_count(n: int) -> None:
    global OPTION_COUNT
    assert 2 <= n <= 6
    OPTION_COUNT = n


def pad_numeric_distractors(rng, correct, distractors, n, fmt=None):
    """Grow ``distractors`` (list of (text, rationale)) to ``n`` entries with
    plausible near-miss numbers around ``correct`` (int/float/Fraction).
    Returns a new list; never duplicates the correct answer or each other."""
    fmt = fmt or num_str
    seen = {fmt(correct)} | {t for t, _ in distractors}
    out = list(distractors)
    tries = 0
    while len(out) < n and tries < 80:
        tries += 1
        delta = rng.choice([-10, -5, -3, -2, -1, 1, 2, 3, 4, 5, 6, 10])
        if isinstance(correct, Fraction):
            cand = correct + Fraction(delta, rng.choice([1, 2, 3]))
        else:
            cand = correct + delta
            if isinstance(correct, float):
                cand = round(cand, 2)
        s = fmt(cand)
        if s in seen:
            continue
        seen.add(s)
        out.append((s, "This comes from a small arithmetic slip; recompute carefully."))
    return out


_A_BEFORE_VOWEL_NUMBER = re.compile(r"\b([Aa]) (?=(?:8\d{0,2}|8,\d{3}|11|18)(?:\.\d+)?(?:[-–%°\s]|$))")


def a_an(text):
    """"a 8% tax" -> "an 8% tax": numbers read aloud with a vowel sound (8, 80-89,
    800-899, 8,000-8,999, 11, 18) take "an". Filled-in templates cannot know."""
    return _A_BEFORE_VOWEL_NUMBER.sub(r"\1n ", text) if isinstance(text, str) else text


# --------------------------------------------------------------------------- #
# Numbers in running text. A template that writes f"{a}x + {b}" prints "1x + −3" for
# some draw; these write "x − 3". tools/audit/text_faults.py finds what slips through.
# --------------------------------------------------------------------------- #
def minus(x) -> str:
    """A number with a typographic minus: minus(-3) -> '−3'."""
    return num_str(x).replace("-", "−")


def bracket(x) -> str:
    """A number that follows an operator: '5', but '(−5)'."""
    return f"({minus(x)})" if x < 0 else minus(x)


def term(c, symbol) -> str:
    """A coefficient and its symbol: '3x', 'x', '−x', '−2x', and '0' for none. A fraction
    of π keeps the π on top, '25π/2': '25/2π' reads as 25 divided by 2π."""
    if symbol == "π" and isinstance(c, Fraction) and c.denominator != 1:
        return f"{term(c.numerator, symbol)}/{c.denominator}"
    return "0" if c == 0 else {1: "", -1: "−"}.get(c, minus(c)) + symbol


def joined(*terms) -> str:
    """Signed terms put together, zeros left out: joined('28', '−24i', '0', 'x') -> '28 − 24i + x'."""
    out = ""
    for t in map(str, terms):
        t = t.replace("-", "−", 1) if t.startswith("-") else t
        if t == "0":
            continue
        out = t if not out else f"{out} − {t[1:]}" if t.startswith("−") else f"{out} + {t}"
    return out or "0"


def shifted(c, var="x") -> str:
    """'x + 3', 'x − 3', and 'x' when nothing is added."""
    return joined(var, minus(c))


def factor(c, var="x") -> str:
    """The factor 'x + 3' of a product: '(x + 3)', but 'x' when nothing is added."""
    return f"({shifted(c, var)})" if c else var


def factors(*cs, var="x") -> str:
    """Several of them, a bare x in front: factors(3, 0, −2) -> 'x(x + 3)(x − 2)'."""
    return "".join(factor(c, var) for c in sorted(cs, key=lambda c: c != 0))


def plugged(coeffs, x) -> str:
    """A polynomial with a number put in for its letter, coefficients from the highest power down:
    plugged([1, -4, 7], -2) -> '(−2)² − 4(−2) + 7'. Zero terms are left out."""
    top = len(coeffs) - 1
    power = {0: "", 1: "", 2: "²", 3: "³", 4: "⁴", 5: "⁵"}
    return joined(*(minus(c) if i == top else term(c, f"({minus(x)}){power[top - i]}") for i, c in enumerate(coeffs)))


_LONG_NUMBER = re.compile(r"(?<![\w.,])\d{4,}(?!\d)")


def grouped(text, keep=()):
    """Commas in the numbers of a text: '1520' -> '1,520'. Decimals are left alone after the point, and so
    are the numbers in ``keep`` (years)."""
    return _LONG_NUMBER.sub(lambda h: h.group() if h.group() in keep else f"{int(h.group()):,}", text)


_SINGULAR = {"people": "person", "feet": "foot", "children": "child", "bacteria": "bacterium", "mice": "mouse", "men": "man",
             "women": "woman", "loaves": "loaf", "halves": "half", "inches": "inch", "boxes": "box", "bunches": "bunch",
             "sandwiches": "sandwich", "classes": "class", "passes": "pass", "matches": "match", "tomatoes": "tomato",
             "potatoes": "potato", "species": "species", "heads": "head", "percentage points": "percentage point"}


def one(unit) -> str:
    """The singular of a unit, first word only: 'liters per hour' -> 'liter per hour'."""
    if unit in _SINGULAR:
        return _SINGULAR[unit]
    word, space, rest = unit.partition(" ")
    if word in _SINGULAR:
        word = _SINGULAR[word]
    elif word.endswith("ies"):
        word = word[:-3] + "y"
    elif word.endswith("s") and not word.endswith("ss"):
        word = word[:-1]
    return word + space + rest


def units(n, unit) -> str:
    """The unit that goes with a number: 'liters', but 'liter' for 1, for −1 and for a fraction such as 1/2."""
    return one(unit) if n in (1, -1) or isinstance(n, Fraction) and abs(n) < 1 and n else unit


def count(n, unit) -> str:
    """A number and its unit: '3 liters', '1 liter', '1 person'."""
    return f"{minus(n)} {units(n, unit)}"


def ordinal(n) -> str:
    """'1st', '2nd', '11th', '23rd', '112th'."""
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def mc(prompt, options, correct_index, rationales, *, subskill, explanation,
       qtype="multiple_choice", est=60, tags=None, stimulus=None, verify=None):
    """Build a multiple-choice body.

    options: list of choice texts (order as shown).
    correct_index: index into options of the correct choice.
    rationales: list parallel to options explaining why each is right/wrong.
    """
    assert len(options) == len(rationales), "need a rationale per option"
    assert 2 <= len(options) <= 6
    assert 0 <= correct_index < len(options)
    if len(options) > OPTION_COUNT:
        # Trim surplus distractors (keep the correct one and the first ones).
        keep = [i for i in range(len(options)) if i != correct_index][:OPTION_COUNT - 1]
        keep.append(correct_index)
        keep.sort()
        options = [options[i] for i in keep]
        rationales = [rationales[i] for i in keep]
        correct_index = keep.index(correct_index)
    choices = []
    for i, (text, rat) in enumerate(zip(options, rationales)):
        choices.append({"id": LETTERS[i], "text": a_an(str(text)), "rationale": a_an(rat)})
    body = {
        "question_type": qtype,
        "subskill": subskill,
        "prompt": a_an(prompt),
        "choices": choices,
        "correct_choice": LETTERS[correct_index],
        "explanation": a_an(explanation),
        "estimated_time_seconds": est,
        "tags": tags or [],
    }
    if stimulus:
        body["stimulus"] = stimulus
    if verify:
        body["answer_verification"] = verify
    return body


def spr(prompt, value, *, subskill, explanation, accepted=None, tolerance=0.0,
        est=75, tags=None, stimulus=None, verify=None, mistakes=()):
    """Build a student-produced-response (grid-in) numeric body. ``mistakes`` holds
    ``(value, note)`` for wrong answers worth explaining when a student types one."""
    if accepted is None:
        accepted = [num_str(value)]
    body = {
        "question_type": "student_produced",
        "subskill": subskill,
        "prompt": prompt,
        "answer": {
            "type": "numeric",
            "value": value if isinstance(value, (int, float)) else float(value),
            "accepted": [str(a) for a in accepted],
            "tolerance": tolerance,
        },
        "explanation": explanation,
        "estimated_time_seconds": est,
        "tags": tags or [],
    }
    if mistakes:
        body["answer"]["mistakes"] = [{"value": v, "note": note} for v, note in mistakes]
    if stimulus:
        body["stimulus"] = stimulus
    if verify:
        body["answer_verification"] = verify
    return body


TYPED_ROOM = 5       # characters in the SAT suite's answer field, not counting a minus sign


def fits_field(text) -> bool:
    """Whether a typed answer written this way goes into the field (a decimal may drop its 0)."""
    t = str(text).lstrip("-")
    return len(t[1:] if t.startswith("0.") else t) <= TYPED_ROOM


def typed_key_fits(body, domain=None) -> bool:
    """False for a typed question whose exact answer cannot be typed in any form."""
    answer = body.get("answer")
    return not answer or any(fits_field(a) for a in answer["accepted"])


def num_str(x):
    """Render a number the way a student would grid it (no trailing .0)."""
    if isinstance(x, Fraction):
        if x.denominator == 1:
            return str(x.numerator)
        return f"{x.numerator}/{x.denominator}"
    if isinstance(x, float) and x.is_integer():
        return str(int(x))
    return str(x)


def shuffle_with_correct(rng: random.Random, correct_text, distractor_pairs):
    """Given the correct option text and a list of (distractor_text, rationale),
    plus a correct rationale supplied separately, return (options, correct_index,
    rationales) with options shuffled. distractor_pairs items are (text, rationale).

    The correct option's rationale must be appended by the caller; here we expect
    distractor_pairs to be (text, rationale) and correct passed as (text, rationale)
    via correct_text being a tuple.
    """
    correct = correct_text  # (text, rationale)
    items = [(correct[0], correct[1], True)] + [(t, r, False) for t, r in distractor_pairs]
    rng.shuffle(items)
    options = [it[0] for it in items]
    rationales = [it[1] for it in items]
    correct_index = next(i for i, it in enumerate(items) if it[2])
    return options, correct_index, rationales


def item_signature(body) -> str:
    """A near-duplicate signature for a whole item.

    Uses the prompt plus the choice texts (or the numeric answer), because some
    item families share a fixed prompt and differ only in their choices/sentence.
    Accepts either a generator body dict or a finalized question dict.
    """
    # normalise each choice, then sort, so option order doesn't matter but the
    # actual values (including their signs) do.
    parts = [dedupe_key(body.get("prompt", ""))]
    parts += sorted(dedupe_key(c.get("text", ""))
                    for c in (body.get("choices", []) or []))
    ans = body.get("answer")
    if ans:
        parts.append(dedupe_key(str(ans.get("value", ""))))
    # include any stimulus text so identical prompts over different passages differ
    stim = body.get("stimulus") or {}
    if stim.get("text"):
        parts.append(dedupe_key(stim["text"])[:80])
    return "|".join(parts)


def item_signature_full(body) -> str:
    """:func:`item_signature` plus any table or figure stimulus, so items that
    share a prompt and answer set but show different data count as different
    (the same rule the validator's duplicate check applies)."""
    import json
    sig = item_signature(body)
    stim = body.get("stimulus") or {}
    if stim.get("table"):
        t = stim["table"]
        cells = list(t.get("headers", [])) + [c for row in t.get("rows", []) for c in row]
        sig += "|" + dedupe_key(" ".join(map(str, cells)))[:200]
    if stim.get("figure"):
        sig += "|" + dedupe_key(json.dumps(stim["figure"], sort_keys=True))[:200]
    return sig


_STEM_CHARS = str.maketrans("₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻", "01234567890123456789+-")


def item_signature_stem(body) -> str:
    """The question itself: prompt, correct answer and any table or figure,
    ignoring the wrong options. Two items with the same stem are the same
    question to a student even when their distractors differ."""
    import json
    right = next((c.get("text", "") for c in body.get("choices", []) or []
                  if c.get("id") == body.get("correct_choice")), "")
    ans = body.get("answer") or {}
    stim = body.get("stimulus") or {}
    # keep subscripts, superscripts and comparison signs, which dedupe_key
    # drops: NH₃ and NH₄⁺ are different questions
    plain = lambda s: dedupe_key(str(s).translate(_STEM_CHARS).replace("<", " lt ").replace(">", " gt "))
    parts = [plain(body.get("prompt", "")), plain(right or ans.get("value", ""))]
    if stim.get("text"):
        parts.append(dedupe_key(stim["text"])[:80])
    if stim.get("table"):
        t = stim["table"]
        parts.append(dedupe_key(" ".join(map(str, list(t.get("headers", [])) + [c for r in t.get("rows", []) for c in r])))[:200])
    if stim.get("figure"):
        parts.append(dedupe_key(json.dumps(stim["figure"], sort_keys=True))[:200])
    return "|".join(parts)


def dedupe_key(prompt: str) -> str:
    """Normalised text for near-duplicate detection (generator + validator).

    Numbers AND signs are kept (items differing only in numbers/signs are NOT
    duplicates), exponents and the bases of logarithms among them: i⁸⁶ and i⁸⁷ are two
    questions. We normalise case, the unicode minus, punctuation, and
    whitespace so trivial formatting differences still collide.
    """
    import re
    s = prompt.translate(_STEM_CHARS).lower().replace("−", "-").replace("–", "-")  # unicode minus/en-dash
    s = re.sub(r"[^a-z0-9+\-/]+", " ", s)   # keep letters, digits, + - /
    s = re.sub(r"\s+", " ", s).strip()
    return s


_HYPHEN_MINUS = re.compile(r"(?<![\w)\]’”'\".,/−-])(\$?)-(?=\$?\.?\d|√|π|\()")


def true_minus(value):
    """`value` (text, or a list or dict that holds text) with the hyphen before a negative number
    written as a minus sign: "-7" is "−7" and "$-1" is "−$1". Ranges, words and dates keep theirs."""
    if isinstance(value, str):
        return _HYPHEN_MINUS.sub(lambda m: "−" + m.group(1), value)
    if isinstance(value, list):
        return [true_minus(v) for v in value]
    if isinstance(value, dict):
        return value if value.get("type") == "code" else {k: true_minus(v) for k, v in value.items()}
    return value
