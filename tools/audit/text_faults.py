#!/usr/bin/env python3
"""Slips that a filled-in template makes and a careful writer does not: "1x", "3 + −4", "x + 0", "1 years",
"the 23th term", "a 8% tax", "the the", two spaces.

    python3 tools/audit/text_faults.py                # every bundle: a count per exam and kind
    python3 tools/audit/text_faults.py sat act        # some exams, with the families and an example of each
    python3 tools/audit/text_faults.py --draw 200     # 200 fresh questions of every family and tier instead
    python3 tools/audit/text_faults.py --draw 200 calc_gen math_act      # of the families of some modules

``faults(text)`` lists the slips in one string and ``sweep(objects)`` those of questions, lessons and
free-response tasks. tools/tests/test_text_faults.py fails when a generator makes one. The helpers that
avoid them are in content_gen/util.py: term, joined, bracket, count, ordinal and a_an.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

_START = r"(?<![\w.,/^·×)\]√%°π₀-₉⁰-⁹²³¹$])[−-]?1"        # a 1 that does not end another number
_FUNCTION = r"(?:sin|cos|tan|sec|csc|cot|ln|log|arcsin|arccos|arctan)"
_SYMBOL = rf"(?:√|π|θ|∫|{_FUNCTION}(?![a-z])|[mM][gvRrL]|g[rhR]|(?!s\b)[a-zA-Z](?![a-zA-Z'’]))"
# what a count is of, in the plural
_UNITS = """years months weeks days hours minutes seconds feet inches yards miles meters centimeters kilometers millimeters
 liters milliliters gallons quarts cups grams kilograms milligrams pounds ounces tons degrees points people persons women men
 children students workers rows columns units integers numbers terms steps heads tails bushels orders tickets cells
 rabbits bacteria entries dots pieces blocks tiles dollars cents sales solutions zeros roots ways cars books pages
 songs games goals boxes bags bottles trees plants apples eggs members customers visitors players teams vowels letters sides
 tables figures layers logs seats squares triangles moles atoms electrons protons neutrons ions molecules joules
 newtons watts volts amperes ohms coulombs generations offspring species provinces countries houses acres barrels loaves
 machines items lines loops elements swimmers runners questions answers""".split()
_LABELS = {"text", "student", "curve", "enzyme", "task", "drug", "reaction", "source", "figure", "table", "level", "group",
           "experiment", "section", "scientist", "passage", "stage", "step", "unit", "sample", "trial", "study", "species",
           "theater", "column", "row", "type", "phase", "tier", "day", "chapter", "row", "firm", "player", "zone", "site", "line"}
_REPEATS = {"had had", "that that", "mau mau", "maji maji", "chuck chuck", "tyger tyger", "true true", "false false",
            "her her", "river river", "in in"}       # names, cries, truth values, lines of Joyce and Shaw, the River Avon
_SUBSTITUTED = {"masses_on_a_rod", "falling_rod"}         # 1(0.9)² + 4(1.8)²: a mass of 1 kg put into Σmr²

PATTERNS = {
    "coefficient 1": re.compile(rf"{_START}(?:{_SYMBOL}|·(?:{_SYMBOL}|\([a-z])|\((?=[^()]*[a-zθ]|[^()]*\)[²³⁴⁵ⁿ^]))"),
    "two signs": re.compile(r"[+−-] [−-](?=[\d.a-zA-Zθπ√(])|[·×÷] ?[−-](?=\d)"),
    "a zero term": re.compile(r"(?<![a-z])(?<!\d )[a-zA-Zθ][²³ⁿ]?\)? [+−-] 0(?=\)| =|[,?|.]|$|\s[a-z<>≤≥])(?!\.\d)"),
    "1 with a plural": re.compile(rf"(?<![\d.,/:×^)=]) ?(?<![+−*/×·-] )(?<![\w.,/])[+−-]?1 (?:percentage points|{'|'.join(sorted(set(_UNITS)))})\b"),
    "ordinal": re.compile(r"\b(?:\d*1[123](?:st|nd|rd)|(?:\d*[02-9])?1(?:th|nd|rd)|(?:\d*[02-9])?2(?:th|st|rd)|"
                          r"(?:\d*[02-9])?3(?:th|st|nd)|\d*[04-9](?:st|nd|rd))\b"),
    "a word twice": re.compile(r"\b([A-Za-z]+) \1\b"),
    "two spaces": re.compile(r"(?<=\S) {2,}(?=\S)"),
    "a or an": re.compile(r"\b[Aa] (?:8\d{0,2}|8,\d{3}|11|18)(?:\.\d+)?(?=[-–%°\s]|$)|\b[Aa]n (?!(?:8\d{0,2}|8,\d{3}|11|18)\b)\d"),
}
_SKIP = {"question_id", "lesson_id", "question_ids", "prerequisite_lesson_ids", "id", "tags", "type", "version", "exam_id",
         "skill", "domain", "section", "subskill", "difficulty", "answer_verification", "correct_choice", "name"}


def faults(text: str) -> list:
    """(kind, where it is in the text) for every slip in one string."""
    out = []
    for kind, rx in PATTERNS.items():
        for hit in rx.finditer(text):
            before = re.findall(r"[A-Za-z]+", text[max(0, hit.start() - 14):hit.start()])
            if kind == "1 with a plural" and before and text[:hit.start() + 1].rstrip().endswith(before[-1]) and before[-1].lower() in _LABELS:
                continue                    # "Text 1 calls", "Curve 1 turns"
            if kind == "a word twice" and (hit.group().lower() in _REPEATS or hit.group(1).isupper()):      # (GAG GAG, a codon)
                continue
            if kind == "coefficient 1" and re.match(r"1s[²¹]", text[hit.start():]):
                continue                    # the 1s orbital
            out.append((kind, text[max(0, hit.start() - 25):hit.end() + 25].replace("\n", " / ")))
    return out


def strings(obj):
    """Every text a student can read in a question, lesson or task."""
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, list):
        for x in obj:
            yield from strings(x)
    elif isinstance(obj, dict):
        for key, x in obj.items():
            if key not in _SKIP:
                yield from strings(x)


def family(obj) -> str:
    return next((t[7:] for t in obj.get("tags") or [] if t.startswith("family:")), obj.get("lesson_id") or obj.get("id") or "?")


def sweep(objects) -> list:
    """(kind, family, where) for every slip in the objects."""
    return [(kind, family(obj), where) for obj in objects for text in strings(obj) for kind, where in faults(text)
            if not (kind == "coefficient 1" and family(obj) in _SUBSTITUTED)]


def bundle(exam: str) -> list:
    b = json.loads((ROOT / "assets" / "content" / f"{exam}.bundle.json").read_text())
    return [*b.get("lessons", []), *b.get("questions", []), *b.get("free_response", [])]


def python_312():
    """Python 3.13 writes f"{Fraction(5, 1):,}"; the project's 3.12 stops there. Make every version stop."""
    from fractions import Fraction
    plain = Fraction.__format__

    def strict(self, spec):
        if spec and spec[-1] not in "eEfFgG%":
            raise ValueError(f"Invalid format specifier {spec!r} for a Fraction")
        return plain(self, spec)
    Fraction.__format__ = strict


def drawn(draws: int, only=None, failed=None):
    """Fresh questions of every family and tier, for options in fours and in fives. What could not be
    built goes to the list ``failed`` as (family, tier, reason), or to stderr."""
    import random
    import zlib
    python_312()
    sys.path.insert(0, str(ROOT / "tools"))
    import generate_content
    from content_gen import ap_data, psat_math, registry, util
    done = set()
    tables = [t for t in generate_content.load_families().values()]
    tables += [{tier: [fn] for tier in (counts if isinstance(counts, dict) else ("easy", "medium", "hard"))} for rows in ap_data.load().values() for _skill, fn, counts in rows]
    tables += [t for by_skill in psat_math.EXTRA.values() for t in by_skill.values()]
    for tiers in tables:
        for tier, fns in tiers.items():
            for fn in fns:
                name = registry.family_name(fn)
                if (fn, tier) in done or (only and not only(fn)):
                    continue
                done.add((fn, tier))
                rng = random.Random(zlib.crc32(f"{name}:{tier}".encode()))
                for i in range(draws):
                    five = i % 4 == 3 and fn.__module__.split(".")[-1] in ("math_gen", "math_extra", "math_act", "gaps_gen", "hard_act")
                    util.set_option_count(5 if five else 4)
                    try:
                        yield registry.run_family(fn, rng, tier)
                    except AssertionError:          # a family over a fixed list has nothing for this tier
                        break
                    except (RuntimeError, ValueError, TypeError) as e:
                        if failed is None:
                            print(f"   could not be built: {name}/{tier}: {e}", file=sys.stderr)
                        else:
                            failed.append((name, tier, str(e)))
    util.set_option_count(4)


def report(found, detail):
    kinds = Counter(k for k, _f, _w in found)
    print("   " + (", ".join(f"{k}: {v}" for k, v in kinds.items()) or "none"))
    if detail:
        by = defaultdict(list)
        for k, f, w in found:
            by[k, f].append(w)
        for (k, f), ws in sorted(by.items(), key=lambda x: (x[0][0], -len(x[1]))):
            print(f"   {k:16s} {f:34s} {len(ws):5d}  {ws[0]!r}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("exams", nargs="*", help="exams, or with --draw generator modules")
    ap.add_argument("--draw", type=int, default=0)
    args = ap.parse_args()
    if args.draw:
        report(sweep(drawn(args.draw, (lambda fn: fn.__module__.split(".")[-1] in args.exams) if args.exams else None)), True)
        return
    exams = args.exams or sorted(p.name.split(".")[0] for p in (ROOT / "assets" / "content").glob("*.bundle.json"))
    for exam in exams:
        print(exam)
        report(sweep(bundle(exam)), bool(args.exams))


if __name__ == "__main__":
    main()
