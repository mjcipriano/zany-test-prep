"""The right option must not be recognisable from the four options alone.

Until v3.21 most computed grammar types had one shape of answer: the semicolon before "however", the
simplest of four openings, the only verb of its number. A student who had seen ten of them could answer
the next one without reading the sentence. Each type now has contexts in which another of the same
options is right. Two checks:

* ``shape`` strips an option down to its form (marks, function words, endings). For every type and tier
  the best guess from the set of four shapes is measured. A quarter is chance; a half means that two
  options are live, which a rule with two outcomes (singular or plural, comma or none) cannot avoid. The
  cap is a little higher because a few types draw on a dozen passages, and the guesser learns those.
* The evidence types are read back against their tables: exactly one option supports the claim with
  figures that match, and a wrong option beside it says the same kind of thing with wrong figures.
"""
from __future__ import annotations

import collections
import random
import re
import unittest
import zlib

from tools.tests import helpers  # noqa: F401  (sets sys.path)
from content_gen import registry, rw_act, rw_extra, rw_gen  # noqa: E402

WORDS = set("""a an the that this these which who whom whose it its it's they them their they're there he she him her his hers i me my we us our
one you himself herself myself themselves ourselves hers mine and but so or because for if when although though while since than then to of on by with from
is are was were be been being has have had having will would may can not no never only all almost every both either neither however therefore
thus still instead next""".split())
ENDINGS = (("'s", "'s"), ("s'", "s'"), ("ing", "ing"), ("ed", "ed"), ("s", "s"))


def shape(option):
    """The form of an option without its content words."""
    out = []
    for w in re.findall(r"[A-Za-z][A-Za-z']*|\d+|[^\w\s]", option):
        low = w.lower()
        if not w[0].isalnum():
            out.append(w)
        elif low in WORDS:
            out.append(low)
        elif w.isdigit():
            out.append("0")
        else:
            out.append("*" + next((e for tail, e in ENDINGS if low.endswith(tail) and len(low) > len(tail) + 1), ""))
    return " ".join(k for i, k in enumerate(out) if i == 0 or k != out[i - 1])


# The whole evidence is inside the options of these types, so they can be solved from the options, by
# someone who knows the rule: full sentences, the words on both sides of a colon, or the choice of the
# wording without padding. Prepositions are vocabulary: a set of four stands for one idiom.
SELF_CONTAINED = {"bnd_colon", "punct_series", "ui_preposition", "ui_prep_passage", "ui_compare_prep",
    "bnd_join_whole", "bnd_splice_repair", "mod_misplaced", "mod_squinting", "par_whole_sentence", "pa_whole_sentence",
    "pron_clause_options", "sva_clause_options", "ui_wordy", "ui_redundancy", "ui_double_negative", "ui_precision",
    "vt_irregular", "mod_only"}
# The options of these show the words on both sides of a mark, which is part of the evidence, or ask for
# one of only two marks (a dash is longer than a parenthesis, so it may not be right half the time).
MARKS = {"punct_no_comma", "punct_semicolon_list", "bnd_mark_choice", "bnd_conjunctive_adverb", "bnd_blank_junction",
         "punct_title_name", "punct_dash_paren"}
CAP, MARKS_CAP, EVIDENCE_CAP = 0.72, 0.82, 0.45


def draws(fn, tier, n, seed):
    rng = random.Random(zlib.crc32(f"{fn.__name__}/{tier}/{seed}".encode()))
    return [registry.run_family(fn, rng, tier) for _ in range(n)]


def guess(fn, tier, n=700):
    """How often the best guess learned from the shapes of the options is right on new questions."""
    seen = collections.defaultdict(collections.Counter)
    for q in draws(fn, tier, n, "learn"):
        shapes = {c["id"]: shape(c["text"]) for c in q["choices"]}
        seen[tuple(sorted(shapes.values()))][shapes[q["correct_choice"]]] += 1
    hit = total = 0.0
    for q in draws(fn, tier, n // 2, "try"):
        shapes = [shape(c["text"]) for c in q["choices"]]
        known = seen.get(tuple(sorted(shapes)))
        key = shape(next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"]))
        best = known.most_common(1)[0][0] if known and sum(known.values()) >= 4 else None
        hit += (1 / shapes.count(best) if best == key else 0) if best else 0.25
        total += 1
    return hit / total


class ShapeTests(unittest.TestCase):
    def test_no_type_is_answered_by_the_shape_of_its_options(self):
        worst = {}
        for mod in (rw_gen, rw_extra, rw_act):
            for by in mod.FAMILIES.values():
                for tier, fns in by.items():
                    for fn in dict.fromkeys(fns):
                        if fn.__name__ in SELF_CONTAINED or not (fn.fill_in or fn.__name__.startswith("qe_")):
                            continue
                        cap = EVIDENCE_CAP if fn.__name__.startswith("qe_") else MARKS_CAP if fn.__name__ in MARKS else CAP
                        got = guess(fn, tier)
                        if got > cap:
                            worst[f"{fn.__name__}/{tier}"] = round(got, 2)
        self.assertEqual(worst, {})


N, W = r"(\d+)", r"([A-Z]\w+)"
UP = {"rose": 1, "fell": -1, "higher": 1, "lower": -1}


def _cells(table):
    return {r[0]: [int(x) for x in r[1:]] for r in table["rows"]}


def read_trend(text, table):
    """(does it say what the claim needs?, is it true?)"""
    v = {int(y): x[0] for y, x in _cells(table).items()}
    ys = sorted(v)
    steps = {b: v[b] - v[a] for a, b in zip(ys, ys[1:])}
    way = 1 if v[ys[-1]] > v[ys[0]] else -1
    if m := re.fullmatch(rf"The value (rose|fell) each year, from {N} [a-z ]+ in {N} to {N} in {N}\.|"
                         rf"Year after year the value (rose|fell): it stood at {N} [a-z ]+ in {N} and at {N} in {N}\.", text):
        g = [x for x in m.groups() if x]
        return True, UP[g[0]] == way and v.get(int(g[2])) == int(g[1]) and v.get(int(g[4])) == int(g[3]) and (int(g[2]), int(g[4])) == (ys[0], ys[-1])
    if m := re.fullmatch(rf"From {N} to {N} the value (rose|fell) every year, by {N} [a-z ]+ in all\.", text):
        return True, abs(v[int(m[2])] - v[int(m[1])]) == int(m[4]) and UP[m[3]] == way
    if m := re.fullmatch(rf"The value (?:rose|fell) by the same amount, {N} [a-z ]+, in every one of the years\.", text):
        return True, all(abs(d) == int(m[1]) for d in steps.values())
    if m := re.fullmatch(rf"In {N} the value was (higher|lower) than it had been in {N}\.", text):
        return False, (v[int(m[1])] - v[int(m[3])]) * UP[m[2]] > 0
    if m := re.fullmatch(rf"The value (rose|fell) from {N} to {N} [a-z ]+ between {N} and {N}\.", text):
        return False, (v[int(m[4])], v[int(m[5])]) == (int(m[2]), int(m[3])) and UP[m[1]] == way
    if m := re.fullmatch(rf"The largest one-year change, {N} [a-z ]+, came in {N}\.", text):
        big = max(map(abs, steps.values()))
        return False, int(m[1]) == big == abs(steps[int(m[2])]) and sum(abs(d) == big for d in steps.values()) == 1
    m = re.fullmatch(rf"In {N} the value stood at {N} [a-z ]+\.", text)
    return False, v[int(m[1])] == int(m[2])


def read_spread(text, table):
    v = {k: x[0] for k, x in _cells(table).items()}
    for pat in (rf"{W} recorded {N} [a-z]+ and {W} only {N}, a difference of {N} [a-z ]+\.", None,
                rf"The figure for {W}, {N} [a-z]+, was {N} [a-z ]+ above the figure for {W}, {N}\."):
        if pat and (m := re.fullmatch(pat, text)):
            a, x, *rest = m.groups()
            b, y, d = rest if pat.startswith(W[:3]) else (rest[1], rest[2], rest[0])
            return True, v[a] == int(x) and v[b] == int(y) and int(x) - int(y) == int(d)
    if m := re.fullmatch(rf"At {N} [a-z]+, {W} was {N} [a-z ]+ ahead of {W}, at {N}\.", text):
        return True, v[m[2]] == int(m[1]) and v[m[4]] == int(m[5]) and int(m[1]) - int(m[5]) == int(m[3])
    if m := re.fullmatch(rf"{W} and {W} were close, with {N} and {N} [a-z]+\.", text):
        return False, (v[m[1]], v[m[2]]) == (int(m[3]), int(m[4])) and abs(v[m[1]] - v[m[2]]) <= 8
    if m := re.fullmatch(rf"{W} had the highest [a-z ]+, {N} [a-z]+\.", text):
        return False, v[m[1]] == int(m[2]) == max(v.values())
    m = re.fullmatch(rf"The [a-z ]+ (?:was|were) recorded for {N} [a-z]+, and {W} came to {N} [a-z]+\.", text)
    return False, int(m[1]) == len(v) and v[m[2]] == int(m[3])


def read_two_columns(text, table):
    a, b = table["headers"][1:]
    v = _cells(table)
    ys = sorted(v)
    first, last = v[ys[0]], v[ys[-1]]
    gaps = [q - p for p, q in (v[y] for y in ys)]
    if m := re.fullmatch(rf"{W} trailed {W} in {N}, {N} to {N} [a-z ]+, but led in {N}, {N} to {N}\.", text):
        return True, (m[1], m[2]) == (a, b) and [*map(int, (m[4], m[5]))] == first and [*map(int, (m[7], m[8]))] == last
    if m := re.fullmatch(rf"In {N} {W} was ahead, {N} to {N} [a-z ]+; in {N} {W} was, {N} to {N}\.", text):
        return True, (m[2], m[6]) == (b, a) and [int(m[4]), int(m[3])] == first and [int(m[7]), int(m[8])] == last
    if m := re.fullmatch(rf"{W} led {W} by {N} [a-z ]+ in {N} but by only {N} in {N}\.|"
                         rf"Between {N} and {N} the gap between {W} and {W} shrank from {N} to {N} [a-z ]+\.", text):
        g = [x for x in m.groups() if x]
        p, q = (g[2], g[4]) if g[0] in (a, b) else (g[4], g[5])
        return True, [int(p), int(q)] == [gaps[0], gaps[-1]]
    if m := re.fullmatch(rf"{W} rose (?:in every year shown, )?from {N} to {N} [a-z ]+?(?: over the period)?\.", text):
        column = [v[y][0] for y in ys]
        return False, m[1] == a and [int(m[2]), int(m[3])] == [column[0], column[-1]] and column == sorted(column)
    if m := re.fullmatch(rf"In {N} {W} was ahead of {W} by {N} [a-z ]+\.", text):
        return False, (m[2], m[3]) == (b, a) and int(m[4]) == gaps[0] and int(m[1]) == int(ys[0])
    if m := re.fullmatch(rf"In {N} {W} was still ahead, {N} to {N} [a-z ]+\.", text):
        return False, [int(m[4]), int(m[3])] == v[m[1]] and v[m[1]][1] > v[m[1]][0]
    if m := re.fullmatch(rf"In {N} {W} stood at {N} [a-z ]+ and {W} at {N}\.", text):
        return False, [int(m[5]), int(m[3])] == v[m[1]]
    assert re.fullmatch(rf"{W} was ahead of {W} in every year shown\.", text), text
    return False, min(gaps) > 0


def read_point(text, table):
    v = {k: x[0] for k, x in _cells(table).items()}
    order = sorted(v, key=v.get)
    if m := re.fullmatch(rf"{W} recorded {N} [a-z]+, {N} (below|above) {W}, the next-(?:lowest|highest) [a-z]+\.", text):
        who, x, d, side, other = m.groups()
    elif m := re.fullmatch(rf"The next-(lowest|highest) [a-z]+, {W}, was {N} [a-z ]+ away from {W}, which recorded {N} [a-z]+\.", text):
        side, other, d, who, x = m.groups()
        side = "below" if side == "lowest" else "above"
    elif m := re.fullmatch(rf"{W} recorded {N} [a-z]+ and {W} {N}, a difference of {N}\.", text):
        return False, (v[m[1]], v[m[3]]) == (int(m[2]), int(m[4])) and abs(v[m[1]] - v[m[3]]) == int(m[5])
    elif m := re.fullmatch(rf"The [a-z]+ in the table recorded between {N} and {N} [a-z]+\.", text):
        return False, (min(v.values()), max(v.values())) == (int(m[1]), int(m[2]))
    else:
        m = re.fullmatch(rf"{W} was (highest|lowest), with {N} [a-z]+\.", text)
        return False, v[m[1]] == int(m[3]) and m[1] == order[-1 if m[2] == "highest" else 0]
    ends = order[:2] if side == "below" else order[::-1][:2]
    return True, [who, other] == ends and v[who] == int(x) and abs(v[who] - v[other]) == int(d)


def read_changes(text, table):
    (a, b), rows = table["headers"][1:], [[int(x) for x in r] for r in table["rows"]]
    da, db = rows[1][1] - rows[0][1], rows[1][2] - rows[0][2]
    if m := re.fullmatch(rf"(?:From \d+ to \d+, )?{W} (rose|fell) by {N} [a-z ]+? (?:while|and) {W} (rose|fell) by {N}\.", text):
        return True, (m[1], m[4]) == (a, b) and UP[m[2]] * int(m[3]) == da and UP[m[5]] * int(m[6]) == db
    if m := re.fullmatch(rf"In {N}, {W} recorded {N} [a-z]+ and {W} {N}\.", text):
        return False, int(m[1]) == rows[1][0] and {m[2]: int(m[3]), m[4]: int(m[5])} == {a: rows[1][1], b: rows[1][2]}
    if m := re.fullmatch(rf"{W} went from {N} [a-z]+ in {N} to {N} in {N}\.", text):
        return False, m[1] == a and [int(m[3]), int(m[2]), int(m[5]), int(m[4])] == [rows[0][0], rows[0][1], rows[1][0], rows[1][1]]
    m = re.fullmatch(rf"In {N} the two were {N} [a-z ]+ apart\.", text)
    return False, int(m[1]) == rows[0][0] and abs(rows[0][1] - rows[0][2]) == int(m[2])


READ = {"qe_trend": read_trend, "qe_category_max": read_spread, "qe_compare_two": read_two_columns, "qe_support_point": read_point,
        "qe_two_groups": read_changes}


class EvidenceTests(unittest.TestCase):
    def test_support_is_one_true_statement_among_others_like_it(self):
        for name, read in READ.items():
            for tier in registry.DIFFICULTIES:
                alike = []
                for q in draws(getattr(rw_extra, name), tier, 800, "read"):
                    table = q["stimulus"]["table"]
                    got = {c["id"]: read(c["text"], table) for c in q["choices"]}
                    shown = [c["text"] for c in q["choices"]]
                    self.assertEqual([i for i, (fits, true) in got.items() if fits and true], [q["correct_choice"]], (name, table, shown))
                    self.assertTrue(all(true for fits, true in got.values() if not fits), (name, table, shown))
                    alike.append(sum(fits for fits, _ in got.values()))
                self.assertGreaterEqual(min(alike), 2, name)
                self.assertLess(sum(1 / n for n in alike) / len(alike), 0.45, f"{name}/{tier}: right without the table")

    def test_percent_change_is_worked_out_from_the_starting_value(self):
        for tier in registry.DIFFICULTIES:
            rank = collections.Counter()
            for q in draws(rw_extra.qe_percent_change, tier, 600, "read"):
                rows = {r[0]: (int(r[1]), int(r[2])) for r in q["stimulus"]["table"]["rows"]}
                said = {c["id"]: int(re.search(r"(?:about|roughly) (\d+) percent", c["text"])[1]) for c in q["choices"]}
                a, b = rows[re.search(r"growth of (\w+) ", q["prompt"])[1]]
                want = 100 * (b - a) / a
                for i, x in said.items():
                    self.assertEqual(abs(x - want) <= 0.5, i == q["correct_choice"], (q["prompt"], said))
                rank[sorted(said.values()).index(said[q["correct_choice"]])] += 1
            self.assertLess(max(rank.values()) / 600, 0.45, rank)


if __name__ == "__main__":
    unittest.main()
