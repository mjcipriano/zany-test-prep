"""AP Microeconomics, the older computed families (micro_gen.py mi_*, econ_graphs.py mg_*): each question is
solved again from its printed words and drawn lines, by code that does not use the generator, and exactly one of
the five options must pass. (mg_lratc and mg_payoff are in test_econ_more.py, the schedules in test_ap_reason.py.)

Run from the repo root:  python3 -m unittest tools.tests.test_micro_families
"""
from __future__ import annotations

import re
import unittest

from tools.tests import helpers
from tools.tests.test_topics_apmicro import line, meet, money, near, numbers
from content_gen import econ_graphs as G, micro_gen as M, registry, util

TIERS = helpers.DIFFICULTIES
FAMILIES = (M.mi_advantage, M.mi_elasticity, M.mi_utility, M.mi_surplus, M.mi_costs, M.mi_mrp, G.mg_equilibrium, G.mg_shift, G.mg_monopoly,
            G.mg_externality, G.mg_tax, G.mg_labor, G.mg_firm, G.mg_monopoly_cost, G.mg_lorenz, G.mg_moncomp)


def labels(b):
    return [ln["label"] for ln in b["stimulus"]["figure"]["lines"]]


def points(b, label):
    return {x: y for x, y in next(ln["points"] for ln in b["stimulus"]["figure"]["lines"] if ln["label"] == label)}


def same(got, want):
    return len(got) == len(want) and all(map(near, got, want))


class Families(unittest.TestCase):
    def setUp(self):
        util.set_option_count(5)
        self.addCleanup(util.set_option_count, 4)

    def mi_advantage(self, b, d):
        p = b["prompt"]
        (a, a1, a2), (c, c1, c2) = [(n, float(x), float(y)) for n, x, y in re.findall(r"(?:in )?(\w+) can produce (\d+) [\w ]+? or (\d+) ", p)]
        cost = {a: a1 / a2, c: c1 / c2}
        g1, g2 = re.search(r"can produce \d+ ([\w ]+?) or \d+ ([\w ]+?),", p).groups()
        bare = lambda g: g.split(" of ")[-1]
        if d == "easy":
            who = re.search(r"What is (\w+)'s", p).group(1)
            return lambda t: near(money(t), cost[who])
        if d == "medium":
            if near(cost[a], cost[c]):
                return lambda t: t.startswith("Neither")
            low = min(cost, key=cost.get)
            high = max(cost, key=cost.get)
            return lambda t: t == f"{low} has the comparative advantage in {bare(g2)}, and {high} has it in {bare(g1)}"
        return lambda t: min(cost.values()) < numbers(t)[1] < max(cost.values())

    def mi_elasticity(self, b, d):
        p = b["prompt"]
        if d == "medium":
            e, dp = numbers(p)[:2]
            up = "raises its price" in p
            after = (1 + (dp if up else -dp) / 100) * (1 - (dp if up else -dp) * e / 100)
            return lambda t: near(money(t), e * dp) and t.startswith("Quantity " + ("falls" if up else "rises")) and t.endswith("rises" if after > 1 else "falls")
        a, q = numbers(p)[:2]
        e = q / a * (-1 if d == "hard" and "demanded falls" in p else 1)
        if d == "easy":
            return lambda t: near(money(t), e) and t.endswith("; elastic" if e > 1 else "; inelastic")
        kind = ("a normal good" if e > 0 else "an inferior good") if "incomes" in p else ("substitutes" if e > 0 else "complements")
        return lambda t: near(money(t), e) and t.endswith("; " + kind)

    def mi_utility(self, b, d):
        p = b["prompt"]
        n = numbers(p)
        if d == "easy":
            return lambda t: near(money(t), n[0] / n[1])
        if d == "hard":
            return lambda t: near(money(t), n[1] / n[0] * n[2])
        goods = re.findall(r"next (\w+) costs", p)
        per = {goods[0]: n[1] / n[0], goods[1]: n[3] / n[2]}
        if near(*per.values()):
            return lambda t: t.startswith("Keep")
        best = max(per, key=per.get)
        return lambda t: t.startswith(f"Buy more {best}s")

    def mi_surplus(self, b, d):
        p = b["prompt"]
        n = numbers(p)
        if d == "easy":
            return lambda t: money(t) == sum(max(w - n[4], 0) for w in n[:4])
        if d == "medium":
            tax, before, after, sold, _ = n
            return lambda t: same(numbers(t), [tax - (after - before), tax * sold])
        return lambda t: near(money(t), n[0] * (n[1] - n[2]) / 2)

    def mi_costs(self, b, d):
        p = b["prompt"]
        n = numbers(p)
        if d == "easy":
            q, tc, fc = n
            v = {"variable": tc - fc, "total": tc, "fixed": fc}[re.search(r"average (\w+) cost\?", p).group(1)]
            return lambda t: near(money(t), v / q)
        if d == "medium":
            if "marginal cost" in p:
                c1, q1, c2, q2 = n
                return lambda t: near(money(t), (c2 - c1) / (q2 - q1))
            q, price, atc = n
            v = (price - atc) * q
            return lambda t: near(money(t), abs(v)) and t.startswith("a profit" if v > 0 else "a loss")
        price, q, atc, avc = n
        fixed, v = (atc - avc) * q, (price - atc) * q
        if price < avc:
            return lambda t: t.startswith("Shut down") and numbers(t) == [round(fixed)]
        if v > 0:
            return lambda t: t.startswith("Produce") and "profit" in t and near(money(t), v)
        return lambda t: t.startswith("Produce") and "loss" in t and abs(money(t) + v) < 0.51 and "less than" in t

    def mi_mrp(self, b, d):
        p = b["prompt"]
        n = numbers(p)
        if d == "easy":
            return lambda t: near(money(t), n[0] * n[1])
        if d == "medium":
            price, *gains, wage = n
            return lambda t: money(t) == sum(g * price >= wage for g in gains)
        if "How much output" in p:
            return lambda t: near(money(t), n[1] / n[0] * n[2])
        return lambda t: near(money(t), n[2] / (n[1] / n[0]))

    def mg_equilibrium(self, b, d):
        D, S = line(b, "D"), line(b, "S")
        q, p = meet(D, S)
        if d == "easy":
            return lambda t: same(numbers(t), [p, q])
        if d == "medium":
            y = b["stimulus"]["figure"]["hlines"][0]["y"]
            want, made = (y - D[1]) / D[0], (y - S[1]) / S[0]
            return lambda t: t.startswith("A shortage" if want > made else "A surplus") and near(money(t), abs(want - made))
        cs, ps = (D[1] - p) * q / 2, (p - S[1]) * q / 2
        v = cs if "consumer" in b["prompt"] else ps if "producer" in b["prompt"] else cs + ps
        return lambda t: near(money(t), v)

    def mg_shift(self, b, d):
        names = labels(b)
        get = lambda side, n: line(b, side + n if side + n in names else side)
        (q0, p0), (q1, p1) = meet(get("D", "1"), get("S", "1")), meet(get("D", "2"), get("S", "2"))
        if d == "medium":
            side = "D" if "D2" in names else "S"
            up = get("D", "2")[1] > get("D", "1")[1] if side == "D" else get("S", "2")[1] < get("S", "1")[1]
            return lambda t: t in G._EVENTS[(side, 1 if up else -1)]

        def says(t):
            price, amount = re.split(r"[;,] (?:and )?quantity ", t)
            part = lambda s, x, y: ("stays" in s and near(money(s), x)) if near(x, y) else ("rises" in s) == (y > x) and "stays" not in s and same(numbers(s), [x, y])
            return part(price, p0, p1) and part(amount, q0, q1)
        return says

    def mg_monopoly(self, b, d):
        D, MR = line(b, "D"), line(b, "MR")
        c = next(iter(points(b, "MC").values()))
        q, qc = (c - MR[1]) / MR[0], (c - D[1]) / D[0]
        p = D[0] * q + D[1]
        self.assertAlmostEqual(MR[0], 2 * D[0])
        if d == "easy":
            return lambda t: near(money(t), q)
        if d == "medium":
            return lambda t: same(numbers(t), [p, q])
        return lambda t: near(money(t), (p - c) * q if "maximum profit" in b["prompt"] else (p - c) * (qc - q) / 2)

    def mg_externality(self, b, d):
        cost = "MPC" in labels(b)
        priv = meet(line(b, "MSB" if cost else "MPB"), line(b, "MPC" if cost else "MSC"))[0]
        best = meet(line(b, "MSB"), line(b, "MSC"))[0]
        gap = line(b, "MSC")[1] - line(b, "MPC")[1] if cost else line(b, "MSB")[1] - line(b, "MPB")[1]
        if d == "easy":
            return lambda t: same(numbers(t), [priv, best])
        if d == "medium":
            return lambda t: t.startswith("A tax" if cost else "A subsidy") and near(money(t), gap)
        return lambda t: near(money(t), gap * abs(priv - best) / 2 if "deadweight" in b["prompt"] else gap * best)

    def mg_tax(self, b, d):
        D, S, T = line(b, "D"), line(b, "S"), line(b, "S + tax")
        (q0, p0), (q1, pb) = meet(D, S), meet(D, T)
        tax = T[1] - S[1]
        self.assertAlmostEqual(tax, money(b["prompt"]))
        if d == "easy":
            return lambda t: same(numbers(t), [pb, pb - tax, q1])
        if d == "medium":
            return lambda t: same(numbers(t), [pb - p0, tax, p0 - pb + tax])
        return lambda t: near(money(t), tax * q1 if "revenue" in b["prompt"] else tax * (q0 - q1) / 2)

    def mg_labor(self, b, d):
        S, MFC, MRP = line(b, "S"), line(b, "MFC"), line(b, "MRP")
        n, m = meet(MFC, MRP)[0], meet(S, MRP)
        w = S[0] * n + S[1]
        if d == "easy":
            return lambda t: near(money(t), n)
        if d == "medium":
            return lambda t: same(numbers(t), [w, n])
        if "minimum wage" in b["prompt"]:
            floor = money(b["prompt"].split("minimum wage of")[1])
            hire = min((floor - MRP[1]) / MRP[0], (floor - S[1]) / S[0])
            return lambda t: near(money(t), hire) and "more than" in t
        return lambda t: same(numbers(t), [w, m[1], n, m[0]])

    def mg_firm(self, b, d):
        MC, ATC, AVC = points(b, "MC"), points(b, "ATC"), points(b, "AVC")
        price = b["stimulus"]["figure"]["hlines"][0]["y"]
        p = b["prompt"]
        floor, low = min(AVC.values()), min(ATC.values())
        q = next((x for x, y in MC.items() if y == price and price >= floor), 0)
        gain = (price - ATC[q]) * q if q else None
        if d == "easy":
            return lambda t: money(t) == q
        if d == "medium":
            return lambda t: t == "Zero economic profit" if gain == 0 else near(money(t), abs(gain)) and ("profit" in t) == (gain > 0) and "Zero" not in t
        if "long run" in p:
            return lambda t: t.startswith("Firms " + ("enter" if price > low else "leave")) and ("falls" in t) == (price > low) and near(money(t), low)
        if not q:
            return lambda t: t.startswith("Shut down: the price is below its lowest average variable cost")
        return lambda t: t.startswith(f"Produce {q:g} units: the price covers") and numbers(t)[1:] == [AVC[q], ATC[q]]

    def mg_monopoly_cost(self, b, d):
        D, MR, ATC = line(b, "D"), line(b, "MR"), points(b, "ATC")
        c = next(iter(points(b, "MC").values()))
        q, qc = round((c - MR[1]) / MR[0], 6), round((c - D[1]) / D[0], 6)
        price = D[0] * q + D[1]
        gain = (price - ATC[q]) * q
        if d == "easy":
            return lambda t: same(numbers(t), [price, ATC[q]])
        if d == "medium":
            return lambda t: t.startswith("Zero") if near(gain, 0) else near(money(t), abs(gain)) and t.startswith("A profit" if gain > 0 else "A loss")
        if "regulator" in b["prompt"]:
            return lambda t: "takes a loss" in t and same(numbers(t), [qc, (ATC[qc] - c) * qc])
        return lambda t: near(money(t), (price - c) * (qc - q) / 2)

    def mg_lorenz(self, b, d):
        p = b["prompt"]
        if d == "easy":
            return lambda t: money(t) == points(b, "Lorenz")[money(p)]
        if d == "medium":
            c = points(b, "Lorenz")
            m = re.search(r"from (\d+)% to (\d+)%", p)
            lo, hi = (int(m.group(1)), int(m.group(2))) if m else (100 - money(p), 100)
            return lambda t: money(t) == c[hi] - c[lo]
        A, B = points(b, "A"), points(b, "B")
        up = all(A[x] >= B[x] for x in A)
        self.assertTrue(up or all(B[x] >= A[x] for x in A))
        X, Y, x, y = (A, B, "A", "B") if up else (B, A, "B", "A")

        def says(t):
            m = re.match(r"Country (\w): its poorest (\d+)% receive (\d+)% of all income, and Country (\w)'s receive (\d+)%", t)
            return bool(m) and m.group(1) == x and m.group(4) == y and X[int(m.group(2))] == int(m.group(3)) and Y[int(m.group(2))] == int(m.group(5))
        return says

    def mg_moncomp(self, b, d):
        D, MR, MC, ATC = line(b, "D"), line(b, "MR"), line(b, "MC"), points(b, "ATC")
        q = round(meet(MR, MC)[0], 1)                       # the ends of the lines are printed to two places
        p, c = D[0] * q + D[1], MC[0] * q + MC[1]
        close = lambda x, y: x is not None and abs(x - y) < 0.03 * max(1, abs(y))
        cheapest = min(ATC, key=ATC.get)
        self.assertLess(abs(ATC[min(ATC, key=lambda x: abs(x - q))] - p), 0.03)     # D touches ATC there
        if d == "easy":
            return lambda t: len(numbers(t)) == 2 and close(numbers(t)[0], p) and close(numbers(t)[1], q)
        if d == "medium":
            return lambda t: close(money(t), cheapest - q)
        if "Which statement" in b["prompt"]:
            return lambda t: "too little output" in t and close(numbers(t)[0], p) and close(numbers(t)[1], c)
        return lambda t: t.endswith("zero economic profit") and close(money(t), p * q)

    def test_one_option_passes(self):
        for fn in FAMILIES:
            name = registry.family_name(fn)
            for tier in TIERS:
                for body in helpers.sample_family(fn, tier, 200, seed=31):
                    holds = getattr(self, name)(body, tier)
                    passing = [c["id"] for c in body["choices"] if holds(c["text"])]
                    self.assertEqual(passing, [body["correct_choice"]], f"{name}/{tier}: {body['prompt']}\n{(body.get('stimulus') or {}).get('figure', {}).get('alt')}\n{[c['text'] for c in body['choices']]}")


if __name__ == "__main__":
    unittest.main()
