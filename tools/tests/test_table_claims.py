"""Questions that ask which fact goes against a claim must need the table.

Until v3.20.0 the right answer was the only option that moved against the claim ("rose for
every species": pick the one that says "fell"), in every question of both families, and the
wrong options were all true. These tests read the options back against the table without
using the generator's own notes: exactly one option may be true and against the claim, it is
the key, and at least one wrong option is against the claim but false.
"""
from __future__ import annotations

import collections
import random
import re
import unittest

from tools.tests import helpers

from content_gen import registry, rw_extra  # noqa: E402
import exam_files  # noqa: E402

FAMILIES = {"qe_undermine": rw_extra.qe_undermine, "qe_contradict_year": rw_extra.qe_contradict_year}
UP, DOWN = r"(?:rose|higher|increased|grew|climbed)", r"(?:fell|lower|declined|dropped)"
NUM = r"(\d+)"


def moves(text):
    """+1 or -1: the direction an option states."""
    up, down = bool(re.search(rf"\b{UP}\b", text)), bool(re.search(rf"\b{DOWN}\b", text))
    assert up != down, text
    return 1 if up else -1


def claimed(prompt):
    head = prompt.split("\n")[0]
    up, down = (bool(re.search(rf"\b(?:{w})\b", head)) for w in ("improved|rose", "declined|fell"))
    assert up != down, head
    return 1 if up else -1


def facts_by_category(text, table):
    """Is an option of qe_undermine true of the table?"""
    y1, y2 = table["headers"][1:]
    rows = {r[0]: (int(r[1]), int(r[2])) for r in table["rows"]}
    way = moves(text)
    if text.startswith("The average"):
        total = sum(b - a for a, b in rows.values())
        assert total, "the average must move"
        return (total > 0) == (way > 0)
    m = re.fullmatch(rf"(\w+) \w+ by only {NUM} [\w ]+, while (\w+) \w+ by {NUM}\.", text)
    if m:
        return all(way * (rows[w][1] - rows[w][0]) == int(d) for w, d in ((m[1], m[2]), (m[3], m[4])))
    m = re.fullmatch(rf"(\w+) \w+ by {NUM} [\w ]+ over the period\.", text)
    if m:
        a, b = rows[m[1]]
        return way * (b - a) == int(m[2])
    m = re.fullmatch(rf"(\w+) \w+ from {NUM} to {NUM} [a-z]+(?: between (\d+) and (\d+), a change of {NUM} [\w ]+)?\.", text)
    if m:
        assert m[4] is None or ((m[4], m[5]) == (y1, y2) and int(m[6]) == abs(int(m[3]) - int(m[2]))), text
        assert (int(m[3]) > int(m[2])) == (way > 0), text
        return rows[m[1]] == (int(m[2]), int(m[3]))
    m = re.fullmatch(rf"For (\w+), the (\d+) figure \({NUM} [a-z]+\) is \w+ than the (\d+) figure \({NUM} [a-z]+\)\.", text)
    assert m, f"unknown form: {text}"
    assert (m[2], m[4]) == (y2, y1) and (int(m[3]) > int(m[5])) == (way > 0), text
    return rows[m[1]] == (int(m[5]), int(m[3]))


def facts_by_year(text, table):
    """Is an option of qe_contradict_year true of the table?"""
    v = {int(r[0]): int(r[1]) for r in table["rows"]}
    first, last = min(v), max(v)
    way = moves(text)
    m = re.fullmatch(rf"Over the whole period the value \w+ from {NUM} to {NUM} [a-z ]+\.", text)
    if m:
        assert (int(m[2]) > int(m[1])) == (way > 0), text
        return (v[first], v[last]) == (int(m[1]), int(m[2]))
    m = re.fullmatch(rf"The value \w+ by only {NUM} [a-z ]+ in (\d+), compared with {NUM} in (\d+)\.", text)
    if m:
        return all(way * (v[int(y)] - v[int(y) - 1]) == int(d) for d, y in ((m[1], m[2]), (m[3], m[4])))
    m = re.fullmatch(rf"From (\d+) to (\d+) the value \w+ by {NUM} [a-z ]+\.", text)
    if m:
        assert int(m[2]) == int(m[1]) + 1, text
        return way * (v[int(m[2])] - v[int(m[1])]) == int(m[3])
    m = re.fullmatch(rf"In (\d+) the value \w+ to {NUM} [a-z ]+ from {NUM} [a-z ]+ the year before\.", text)
    if m:
        y, b, a = map(int, m.groups())
    else:
        m = re.fullmatch(rf"The figure for (\d+) \({NUM} [a-z ]+\) is \w+ than the figure for (\d+) \({NUM} [a-z ]+\)\.", text)
        assert m, f"unknown form: {text}"
        y, b, before, a = map(int, m.groups())
        assert before == y - 1, text
    assert (b > a) == (way > 0), text
    return (v[y - 1], v[y]) == (a, b)


READ = {"qe_undermine": facts_by_category, "qe_contradict_year": facts_by_year}


def problems(family, q):
    """What is wrong with one question, in words; empty when nothing is."""
    claim, table = claimed(q["prompt"]), q["stimulus"]["table"]
    against = {c["id"]: moves(c["text"]) != claim for c in q["choices"]}
    true = {c["id"]: READ[family](c["text"], table) for c in q["choices"]}
    out = []
    answers = [i for i in against if against[i] and true[i]]
    if answers != [q["correct_choice"]]:
        out.append(f"true and against the claim: {answers}, key {q['correct_choice']}")
    if sum(against.values()) < 2:
        out.append("the key is the only option that goes against the claim")
    if len(set(c["text"] for c in q["choices"])) != len(q["choices"]):
        out.append("two options are the same")
    return out, sum(against.values())


class DrawnQuestions(unittest.TestCase):
    def test_one_true_answer_and_a_misreading_beside_it(self):
        for name, fn in FAMILIES.items():
            for tier in registry.DIFFICULTIES:
                rng = random.Random(f"{name}/{tier}")
                guess, n = 0.0, 1500
                for _ in range(n):
                    q = registry.run_family(fn, rng, tier)
                    bad, against = problems(name, q)
                    self.assertEqual(bad, [], (name, tier, q["prompt"], [c["text"] for c in q["choices"]]))
                    guess += 1 / against
                self.assertLessEqual(guess / n, 0.45, f"{name}/{tier}: share right by direction alone")

    def test_claims_go_both_ways(self):
        for name, fn in FAMILIES.items():
            rng = random.Random(5)
            ways = collections.Counter(claimed(registry.run_family(fn, rng, "medium")["prompt"]) for _ in range(400))
            self.assertGreater(min(ways[1], ways[-1]), 80, (name, ways))


class ShippedQuestions(unittest.TestCase):
    def test_every_shipped_question(self):
        seen = collections.Counter()
        for exam in ("sat", "psat", "psat89"):
            for q in exam_files.load(exam)["questions"]:
                for name in FAMILIES:
                    if f"family:{name}" in q.get("tags", []):
                        seen[exam, name] += 1
                        self.assertEqual(problems(name, q)[0], [], q["question_id"])
        self.assertEqual(len(seen), 6, seen)
        self.assertGreater(min(seen.values()), 15, seen)


if __name__ == "__main__":
    unittest.main()
