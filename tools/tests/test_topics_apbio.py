"""AP Biology by topic (topics_apbio.py): keys worked out again from what the question prints, and the
numbers that the hand-written sets rest on. Nothing here calls the code that makes the answers.

Run from the repo root:  python3 -m unittest tools.tests.test_topics_apbio
"""
from __future__ import annotations

import collections
import math
import random
import re
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import ap_core, bio_gen, topics, topics_apbio


def num(s):
    return float(re.sub(r"[^\d.\-]", "", str(s).replace("−", "-")))


def tables(stim):
    for part in (stim or {}).get("parts", []):
        yield from tables(part)
    if (stim or {}).get("table"):
        yield stim["table"]


class Item:
    """What a student sees, and the keyed option."""

    def __init__(self, body):
        self.prompt = body["prompt"]
        self.options = [c["text"] for c in body["choices"]]
        self.right = next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])
        self.notes = [c["rationale"] for c in body["choices"]]
        stim = body.get("stimulus") or {}
        t = next(tables(stim), {})
        self.caption, self.rows = t.get("caption", ""), t.get("rows", [])
        self.by = {r[0]: r[1:] for r in self.rows}
        self.lines = {ln["label"]: ln["points"] for ln in (stim.get("figure") or {}).get("lines", [])}


def between(text, pattern):
    m = re.search(pattern, text)
    return m.groups() if m else None


def ends(value):
    """The options that state this number, whatever the unit."""
    return lambda o: abs(num(o) - value) < 1e-6


def change(value):
    return lambda o: (("rises" in o or "gains" in o or "grows" in o) == (value > 0)) and abs(num(o) - abs(value)) < 1e-6


def solve(i):
    """A judge of options for a question of the computed families, or None."""
    p = i.prompt
    if "could supply the energy to make ATP" in p:
        cost = float(between(p, r"takes about (\d+) kJ")[0])
        return lambda o: i.by[o.split()[1]][0] == "releases" and num(i.by[o.split()[1]][1]) >= cost
    if m := between(p, r"releases about (\d+) kJ in a cell. The cell needs (\d+) kJ"):
        return ends(math.ceil(float(m[1]) / float(m[0])))
    if "largest share of its energy into heat" in p:
        each = float(between(p, r"holds about (\d+) J")[0])
        kept = {k: num(v[1]) * each / num(v[0]) for k, v in i.by.items()}
        return lambda o: o.split()[1] == min(kept, key=kept.get)
    if m := between(p, r"body cells of .* have (\d+) chromosomes. How many are in one of its egg"):
        return ends(int(m[0]) / 2)
    if m := between(p, r"sperm cells of .* have (\d+) chromosomes"):
        return ends(2 * int(m[0]))
    if m := between(p, r"body cells have (\d+) chromosomes. An egg cell is fertilized"):
        return ends(int(m[0]))
    if m := between(p, r"has (\d+) chromosomes in its body cells. The table .* Which cell is (?:in|at) (.+)\?"):
        two = int(m[0])
        state = {"metaphase of mitosis": (two, 2, "one by one"), "metaphase I of meiosis": (two, 2, "in pairs"), "metaphase II of meiosis": (two // 2, 2, "one by one"), "the end of meiosis": (two // 2, 1, "spread out")}[m[1]]
        return lambda o: (int(i.by[o.split()[1]][0]), int(i.by[o.split()[1]][1]), i.by[o.split()[1]][2]) == state
    if m := between(p, r"animal with (\d+) chromosomes in its body cells, one cell"):
        n = int(m[0]) // 2

        def gametes(said):
            """Two divisions carried out, with the mistake that the words describe."""
            first = [n, n]
            if "One homologous pair" in said:
                first = [n + 1, n - 1]
            elif "No homologous pair" in said:
                first = [2 * n, 0]
            slip = "sister chromatids" in said
            return sorted([first[0] + slip, first[0] - slip, first[1], first[1]], reverse=True)
        if given := between(p, r"resulted have ([\d, ]+) chromosomes"):
            want = [int(v) for v in given[0].split(",")]
            return lambda o: gametes(o) == want
        want = gametes(p.split("one cell")[1])
        return lambda o: [int(v) for v in o.split(",")] == want
    if len(i.lines) == 2 and "Genotype 1" in i.lines:
        a, b = (dict(map(tuple, i.lines[f"Genotype {k}"])) for k in (1, 2))
        if "same phenotype" in p:
            return lambda o: a[num(o)] == b[num(o)]
        if "plasticity" in p:
            wide = "Genotype 1" if max(a.values()) - min(a.values()) > max(b.values()) - min(b.values()) else "Genotype 2"
            return lambda o: o.startswith(wide) and "vary more" in o
        x, y = map(float, between(p, r"at (\d+)°C only.*at (\d+)°C\?"))
        win = lambda t: "Genotype 1" if a[t] > b[t] else "Genotype 2"
        return lambda o: ("does not hold" in o) == (win(x) != win(y)) and f"because {win(y)}" in o
    if m := between(p, r"half-life of about ([\d,]+) years. How much .* that is ([\d,]+) years old"):
        return lambda o: abs(eval(o) - 0.5 ** (num(m[1]) / num(m[0]))) < 1e-9
    if m := between(p, r"half-life of (?:about )?([\d,]+(?: million)?) years.*holds 1/(\d+) of"):
        half = num(m[0]) * (1e6 if "million" in m[0] else 1)
        return lambda o: abs(num(o) * (1e6 if "million" in o else 1) - half * math.log2(int(m[1]))) < 1
    if "between two layers of volcanic ash" in p:
        half = float(between(p, r"half-life is (\d+) million")[0])
        ages = [half * math.log2(100 / num(i.by[k][0])) for k in ("Upper ash", "Lower ash")]
        return lambda o: [float(v) for v in re.findall(r"[\d.]+", o)] == ages
    if i.caption.startswith("The same stretch of one gene"):
        seq = {k: v[0].replace(" ", "") for k, v in i.by.items()}
        gap = lambda x, y: sum(s != t for s, t in zip(seq[x], seq[y]))
        if m := between(p, r"Species (\w) and Species (\w) differ"):
            return ends(gap(*m))
        if m := between(p, r"closest relative of Species (\w)"):
            near = sorted((gap(m[0], k), k) for k in seq if k != m[0])
            assert near[0][0] < near[1][0]
            return lambda o: o == f"Species {near[0][1]}"

        def cost(o):
            x = re.findall(r"\b([A-Z])\b", o)
            return gap(x[0], x[1]) + gap(x[2], x[3]) if len(x) == 4 else 99
        best = min(map(cost, i.options))
        return lambda o: cost(o) == best
    if i.caption.startswith("Crosses (%)"):
        kind = {k: "mate" if num(a) < 50 else "die" if num(b) < 50 else "sterile" if num(c) < 50 else "one" for k, (a, b, c) in i.by.items()}
        if m := between(p, r"populations of Pair (\d)"):
            return lambda o: {"Mates": "mate", "Embryos": "die", "Hybrids": "sterile", "Nothing:": "one"}[o.split()[0]] == kind[m[0]]
        want = "mate" if "prezygotic" in p else "one"
        return lambda o: kind[o.split()[1]] == want
    if i.caption.startswith("Nitrogen flows"):
        v = [num(r[1]) for r in i.rows]
        return change(v[0] + v[1] - v[2] - v[3] - v[4])
    if i.caption.startswith("Carbon exchanged"):
        P, R, D, B = (num(r[1]) for r in i.rows)
        if "takes carbon out" in p:
            return lambda o: o == "Photosynthesis"
        if "all together" in p:
            return ends(R + D + B)
        if m := between(p, r"burns (\d+)% of the plants.*releases (\d+) tons more"):
            left = 1 - int(m[0]) / 100
            return change(R * left + D + B + int(m[1]) - P * left)
        return change(R + D + B - P)
    if m := between(p, r"has (\d+) births and (\d+) deaths in a year"):
        return change(int(m[0]) - int(m[1]))
    if m := between(p, r"population of ([\d,]+) .*rate is ([\d.]+) per year. How fast"):
        return ends(num(m[0]) * float(m[1]))
    if m := between(p, r"population of ([\d,]+) .* had ([\d,]+) births and (\d+) deaths"):
        return lambda o: abs(num(o) - (num(m[1]) - num(m[2])) / num(m[0])) < 0.0006
    if "gains the most animals each year" in p:
        gain = {k: num(r) * num(n) * (1 - num(n) / num(c)) for k, (n, c, r) in i.by.items()}
        return lambda o: o.split()[1] == max(gain, key=gain.get)
    if m := between(p, r"cross (\w+) × (\w+), what fraction of the offspring are expected to be (.+)\?"):
        return offspring(*m, p)
    if m := between(p, r"solute potential of (\S+) bars and a pressure potential of (\d+) bars. What is its"):
        return ends(num(m[0]) + num(m[1]))
    if m := between(p, r"solute potential of (\S+) bars and a pressure potential of (\d+) bars? is placed in an open beaker of ([\d.]+) M"):
        cell, out = num(m[0]) + num(m[1]), -float(m[2]) * 0.0831 * 300
        assert cell <= 0 > out
        return lambda o: o.startswith("Into" if out > cell else "Out") and ("the solution has" in o) == (out > cell)
    if m := between(p, r"population of (\d+) has a maximum per-capita growth rate of ([\d.]+) .* capacity of ([\d,]+)"):
        n, r, k = map(num, m)
        return ends(r * n * (k - n) / k)
    if m := between(p, r"store ([\d,]+) kJ.*available to (primary|secondary|tertiary) consumers"):
        return ends(num(m[0]) / 10 ** (1 + ["primary", "secondary", "tertiary"].index(m[1])))
    if m := between(p, r"equilibrium, (\d+)% of individuals show the recessive phenotype. What (is the frequency of the recessive|is the frequency of the dominant|fraction)"):
        q = math.sqrt(int(m[0]) / 100)
        return ends(round({"is the frequency of the recessive": q, "is the frequency of the dominant": 1 - q, "fraction": 2 * q * (1 - q)}[m[1]], 2))


def offspring(one, two, kind, prompt):
    """Every way in which the gametes of a cross can meet, counted."""
    import itertools
    from fractions import Fraction
    split = lambda g: list(itertools.product(*(g[k:k + 2] for k in range(0, len(g), 2))))
    kids = [tuple(x + y for x, y in zip(a, b)) for a in split(one) for b in split(two)]
    m = re.search(r", (\w+) \(A\) is dominant to (\w+) \(a\)", prompt)
    dom, rec = m.groups() if m else ("", "")
    up = lambda pair: any(c.isupper() for c in pair)
    fits = {"dominant for both traits": lambda k: up(k[0]) and up(k[1]), "recessive for both traits": lambda k: not up(k[0]) and not up(k[1]),
            "dominant for the first trait and recessive for the second": lambda k: up(k[0]) and not up(k[1]), dom: lambda k: up(k[0]), rec: lambda k: not up(k[0]),
            "heterozygous": lambda k: len(set(k[0])) == 2, "homozygous": lambda k: len(set(k[0])) == 1, "homozygous dominant": lambda k: k[0] == "AA", "homozygous recessive": lambda k: k[0] == "aa"}[kind]
    want = Fraction(sum(map(fits, kids)), len(kids))
    return lambda o: Fraction(o) == want


def draws(fn, tier, n, seed=11):
    rng = random.Random(seed)
    fn = ap_core.retrying(fn)
    return [fn(rng, tier) for _ in range(n)]


WORDS = ("steps_of_nitrogen", "condition_not_met", "plan_an_enzyme_test", "plan_a_field_test")       # keys are words from a table of facts
FAMILIES = [(fn, tiers) for _, fn, tiers in topics_apbio.COURSE["apbio"]]


class FamilyTests(unittest.TestCase):
    def test_keys_worked_out_again(self):
        for fn, count in FAMILIES + [(f, 3) for f in (bio_gen.bi_punnett, bio_gen.bi_hardy, bio_gen.bi_energy, bio_gen.bi_water)]:
            for tier in count if isinstance(count, dict) else ("easy", "medium", "hard"):
                seen = 0
                for body in draws(fn, tier, 250):
                    i = Item(body)
                    judge = solve(i)
                    if judge is None:
                        continue
                    seen += 1
                    hits = [o for o in i.options if judge(o)]
                    self.assertEqual(hits, [i.right], f"{fn.__name__} {tier}\n{i.prompt}\n{i.rows}\n{i.options}")
                name = f"{fn.__name__} {tier}"
                if fn.__name__ not in WORDS and name != "bi_water easy":
                    self.assertEqual(seen, 250, f"{name}: some questions were not solved here")

    def test_the_right_answer_varies_and_every_wrong_one_has_its_note(self):
        for fn, count in FAMILIES:
            for tier in count if isinstance(count, dict) else ("easy", "medium", "hard"):
                items = [Item(b) for b in draws(fn, tier, 250)]
                with self.subTest(family=fn.__name__, tier=tier):
                    most = collections.Counter(i.right for i in items).most_common(1)[0][1]
                    self.assertLessEqual(most, 135 if fn.__name__ != "carbon_in_the_air" else 160)
                    for i in items:
                        self.assertEqual(len(set(i.options)), 4)
                        self.assertTrue(all(len(n) > 7 and n == n.strip() and "  " not in n for n in i.notes), i.notes)

    def test_the_place_in_the_table_does_not_give_the_answer_away(self):
        """Where the options are rows (Sample 1 to 4), each row is right about as often."""
        for fn, _ in FAMILIES:
            for tier in ("easy", "medium", "hard"):
                try:
                    items = [Item(b) for b in draws(fn, tier, 400)]
                except (KeyError, ValueError, IndexError):
                    continue
                at = collections.Counter(i.right for i in items if re.fullmatch(r"(Sample|Reaction|Cell|Pair|Population) \d", i.right))
                if sum(at.values()) > 300:
                    with self.subTest(family=fn.__name__, tier=tier):
                        self.assertLess(max(at.values()), 0.36 * sum(at.values()), at)


SETS = {s["id"]: s for s in topics_apbio.SETS["apbio"]}


class SetTests(unittest.TestCase):
    """The numbers in the right answers of the hand-written sets, from the printed data."""

    def data(self, name):
        t = next(tables(SETS[name]["source"]))
        return {str(r[0]): [x for x in r[1:]] for r in t["rows"]}

    def right(self, name, k):
        return SETS[name]["questions"][k][3]

    def why(self, name, k):
        return SETS[name]["questions"][k][5]

    def test_every_set_has_a_source_and_three_questions(self):
        for s in SETS.values():
            with self.subTest(set=s["id"]):
                self.assertEqual(len(s["questions"]), 3)
                self.assertTrue(s["source"])
                for _, _, _, right, wrong, _ in s["questions"]:
                    self.assertEqual(len(wrong), 3)
                    self.assertEqual(len({right, *(w for w, _ in wrong)}), 4)
                    self.assertEqual(len({n for _, n in wrong}), 3, "two notes are the same")

    def test_tables_fit_a_phone(self):
        for s in SETS.values():
            for t in tables(s["source"]):
                cols = zip(t["headers"], *t["rows"])
                width = sum(max(8.2 * len(h), *(7.4 * len(str(c)) for c in cells)) + 18 for h, *cells in cols)
                with self.subTest(set=s["id"]):
                    self.assertLessEqual(width, 312)

    def test_length_does_not_point_to_the_answer(self):
        long = short = n = 0
        for s in topics.build_sets("apbio"):
            for _, q in s["questions"]:
                size = {c["id"]: len(c["text"]) for c in q["choices"]}
                mine, v = size[q["correct_choice"]], list(size.values())
                long += (mine == max(v)) / v.count(max(v))
                short += (mine == min(v)) / v.count(min(v))
                n += 1
        self.assertLessEqual(long / n, 0.33)
        self.assertLessEqual(short / n, 0.33)

    def test_no_name_or_number_of_one_answer_is_in_the_stem_of_another(self):
        for s in SETS.values():
            for k, (_, _, _, right, _, _) in enumerate(s["questions"]):
                for j, (_, _, prompt, _, _, _) in enumerate(s["questions"]):
                    if j != k:
                        with self.subTest(set=s["id"], answer=k, stem=j):
                            self.assertNotIn(right.lower(), prompt.lower())

    def test_molecules(self):
        d = {k: list(map(num, v)) for k, v in self.data("four-cell-samples").items()}
        self.assertEqual([sum(v[c] for v in d.values()) for c in range(4)], [100] * 4)
        self.assertEqual([c for c in range(4) if d["Nitrogen"][c] and d["Sulfur"][c] and not d["Phosphorus"][c]], [1])
        self.assertEqual([c for c in range(4) if d["Phosphorus"][c]], [3])
        self.assertEqual([c for c in range(4) if not d["Nitrogen"][c]], [0, 2])
        t = self.data("gain-of-a-seedling")
        self.assertEqual((num(t["Plant"][1]) - num(t["Plant"][0]), num(t["Soil"][0]) - num(t["Soil"][1])), (82, 2))
        m = {k: num(v[1]) for k, v in self.data("cold-water-tails").items()}
        self.assertEqual([k for k in m if m[k] < 20], ["B", "C", "D"])

    def test_cells_and_energy(self):
        d = self.data("enzymes-out-of-place")
        self.assertLess(num(d["Burst"][0]) / num(d["Burst"][1]), 0.1)
        d = {k: list(map(num, v[:2])) for k, v in self.data("one-fuel-two-ways").items() if k != "Steps"}
        self.assertEqual(d["Released in all"], [a + b for a, b in zip(d["Kept in ATP"], d["Given off as heat"])])
        self.assertEqual(self.right("one-fuel-two-ways", 1), f"{100 * d['Kept in ATP'][1] / d['Released in all'][1]:.0f}%")
        self.assertEqual(100 - num(self.data("an-old-pathway")["3"][1]), 62)

    def test_chi_square_and_intervals(self):
        a, b = (num(re.match(r"\d+", x)[0]) for x in self.data("damp-or-dry")["1"])
        chi = sum((x - (a + b) / 2) ** 2 / ((a + b) / 2) for x in (a, b))
        self.assertIn(f"chi-square is {chi:.1f}", self.right("damp-or-dry", 2))
        span = {k: [num(x) for x in v[0].split("±")] for k, v in self.data("one-variety-or-eight").items()}
        near = lambda x, y: abs(span[x][0] - span[y][0]) <= span[x][1] + span[y][1]
        self.assertEqual([(x, y) for x in span for y in span if int(x) < int(y) and near(x, y)], [("4", "8")])
        w = [[num(x) for x in v[0].split("±")] for v in self.data("warning-in-the-air").values()]
        self.assertEqual(self.right("warning-in-the-air", 1), "Yes, because {:.0f} to {:.0f} and {:.0f} to {:.0f} do not overlap".format(w[1][0] - w[1][1], w[1][0] + w[1][1], w[2][0] - w[2][1], w[2][0] + w[2][1]))

    def lines(self, name):
        src = SETS[name]["source"]
        fig = src.get("figure") or next(p["figure"] for p in src["parts"] if p.get("figure"))
        return fig, {ln.get("label"): dict(map(tuple, ln["points"])) for ln in fig.get("lines", [])}

    def test_graphs(self):
        v = self.lines("ten-generations-of-choosing")[1]["Selected"]
        self.assertEqual(self.right("ten-generations-of-choosing", 1), f"{(v[10] - v[0]) / 10:.0f} hairs")
        v = next(iter(self.lines("a-new-virus")[1].values()))
        self.assertEqual(self.right("a-new-virus", 1), f"{24 * v[12] / 12:.0f}")
        v = self.lines("two-ways-to-run-a-body")[1]
        self.assertEqual(self.right("two-ways-to-run-a-body", 1), f"{(v['Animal 1'][5] - v['Animal 1'][35]) / 30:.0f} mL per hour")
        self.assertGreater(v["Animal 1"][5], v["Animal 1"][35])
        v = self.lines("voles-and-weasels")[1]
        peaks = {k: [t for t in range(1, 10) if s[t] > s[t - 1] and s[t] > s[t + 1]] for k, s in v.items()}
        self.assertEqual(peaks, {"Species 1": [2, 7], "Species 2": [3, 8]})
        bars = self.lines("plots-in-a-drought")[0]["bars"]
        loss = bars["series"][0]["values"]
        saved = {f"{a} and {b} species": x - y for a, b, x, y in zip(bars["categories"], bars["categories"][1:], loss, loss[1:])}
        self.assertEqual(max(saved, key=saved.get), self.right("plots-in-a-drought", 0))
        self.assertIn(f"{max(saved.values())} points", self.why("plots-in-a-drought", 0))

    def test_genes_and_fish(self):
        d = self.data("which-fish-is-it")
        self.assertEqual({sum(int(x) for x in v[0].split(",")) for v in d.values()}, {800})
        self.assertEqual([k for k, v in d.items() if v != d["Snapper"]], ["Fillet 3"])
        self.assertEqual([int(x) % 165 for x in self.data("cut-between-the-beads")["Yeast, with proteins"][0].split(",")], [0, 0, 0])
        d = self.data("where-the-introns-sit")
        self.assertEqual([k for k, v in d.items() if set(v) == {"yes"}], ["42", "310"])
        self.assertEqual(d["151"].count("no"), 1)

    def test_fitness_of_genotypes(self):
        d = {k: list(map(num, v)) for k, v in self.data("why-the-allele-lasts").items()}
        self.assertEqual(max(d, key=lambda k: d[k][0]), "Aa")
        self.assertEqual(d["AA"][1], d["Aa"][1])
        self.assertLess(d["aa"][1], d["AA"][1])


if __name__ == "__main__":
    unittest.main()
