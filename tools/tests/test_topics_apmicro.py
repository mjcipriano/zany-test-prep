"""AP Microeconomics by topic (content_gen/topics_apmicro.py and topics_apmicro_sets.py).

Every computed question is solved a second time from what the student sees, the printed table or the drawn lines
and the words of the question, by code that does not use the generator. Exactly one option must then hold.

Run from the repo root:  python3 -m unittest tools.tests.test_topics_apmicro
"""
from __future__ import annotations

import itertools
import re
import unittest

from tools.tests import helpers
from content_gen import registry, topics_apmicro as T, topics_apmicro_sets as S, util
from content_gen.ap_core import retrying

TIERS = helpers.DIFFICULTIES
N = 150


def money(s):
    """The number in "$1,200", "−$3", "12.5%", "40 units"."""
    m = re.search(r"[−-]?\$?\d[\d,]*(?:\.\d+)?", s)
    return float(m.group().replace("−", "-").replace("$", "").replace(",", "")) if m else None


def numbers(s):
    return [float(x.replace("−", "-").replace("$", "").replace(",", "")) for x in re.findall(r"[−-]?\$?\d[\d,]*(?:\.\d+)?", s)]


def cells(body):
    t = body["stimulus"]["table"]
    return t["caption"], t["headers"], t["rows"]


def columns(body):
    """The number columns of the table, by header."""
    _, heads, rows = cells(body)
    return {h: [money(r[i]) for r in rows] for i, h in enumerate(heads)}


def line(body, label):
    pts = next(ln["points"] for ln in body["stimulus"]["figure"]["lines"] if ln["label"] == label)
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    slope = (y1 - y0) / (x1 - x0)
    return slope, y0 - slope * x0


def meet(a, b):
    x = (b[1] - a[1]) / (a[0] - b[0])
    return x, a[0] * x + a[1]


def near(a, b):
    return a is not None and abs(a - b) < 0.0051


class Solvers:
    """One method for each family: it returns a test that the right option, and no other, passes."""

    def one_choice(self, b, d):
        rows = {r[0]: (money(r[1]), money(r[2])) for r in cells(b)[2]}
        p = b["prompt"]
        if d == "medium":
            chosen = re.search(r"chooses (.+?), the best", p).group(1)
            net = {k: w - c for k, (w, c) in rows.items()}
            self.assertEqual(max(net, key=net.get), chosen)
            rest = max(v for k, v in net.items() if k != chosen)
            want = rest + rows[chosen][1] if "cost in all" in p else rest
            return lambda t: near(money(t), want)
        paid = re.search(r"already paid the price of (.+?), and", p)
        left = {k: w - (0 if paid and paid.group(1) == k else c) for k, (w, c) in rows.items()}
        return lambda t: t == max(left, key=left.get)

    def how_much(self, b, d):
        cap, heads, rows = cells(b)
        ben, cost = [money(r[1]) for r in rows], [money(r[2]) for r in rows]
        if d == "easy":
            kind, n = re.search(r"marginal (benefit|cost) of \w+ (\d)", b["prompt"]).groups()
            c = ben if kind == "benefit" else cost
            return lambda t: near(money(t), c[int(n)] - c[int(n) - 1])
        if d == "medium":
            net = [x - y for x, y in zip(ben, cost)]
            return lambda t: money(t) == net.index(max(net))
        fee = money(b["prompt"])
        tot = [0] + [sum(ben[:i + 1]) - sum(cost[:i + 1]) - fee for i in range(len(ben))]
        k = tot.index(max(tot))
        return lambda t: numbers(t) == [k, tot[k]]

    def bowed_curve(self, b, d):
        lines = b["stimulus"]["figure"]["lines"]
        pts = [tuple(p) for p in lines[0]["points"]]
        p = b["prompt"]
        if d == "easy":
            x0, x1 = numbers(p)[:2]
            at = dict(pts)
            return lambda t: near(money(t), at[x0] - at[x1])
        if d == "medium":
            first, last = pts[0][1] - pts[1][1], pts[3][1] - pts[4][1]
            return lambda t: t.startswith("It rises") and numbers(t)[1] == first and numbers(t)[3] == last
        two = [tuple(q) for q in lines[1]["points"]]
        up, out = two[0][1] > pts[0][1], two[-1][0] > pts[-1][0]
        x = b["stimulus"]["figure"]["x_label"].lower()
        both = ("The labor force grows", "New power stations")
        if up and out:
            return lambda t: t.startswith(both)
        makes = lambda t: t.startswith(("A new machine doubles", "Engineers find"))
        grows = lambda t: t.startswith(("A new method raises", "Better seed"))
        self.assertTrue(x in p or x)
        return makes if out else grows

    def hours_each(self, b, d):
        _, heads, rows = cells(b)
        (a, ag, ah), (c, cg, ch) = [(r[0], money(r[1]), money(r[2])) for r in rows]
        if d == "easy":
            who = lambda x, y: a if x < y else c if y < x else "Neither"
            g, h = who(ag, cg), who(ah, ch)
            want = f"{g} in both" if g == h else None
            return lambda t: t == want if want else t.startswith(g + " in ") and h + " in " in t and "both" not in t
        if d == "medium":
            who = re.search(r"What is (\w+)'s", b["prompt"]).group(1)
            x, y = (ag, ah) if who == a else (cg, ch)
            return lambda t: near(money(t), x / y)
        cost = {a: ag / ah, c: cg / ch}
        lo = min(cost, key=cost.get)
        return lambda t: t.startswith(lo) and min(cost.values()) < money(t) < max(cost.values())

    def best_bundle(self, b, d):
        cap, heads, rows = cells(b)
        pa, pb = [float(x) for x in re.findall(r"\$(\d+)", cap)]
        A, B = [money(r[1]) for r in rows], [money(r[2]) for r in rows]
        a, c = re.search(r"A (\w+) costs \$\d+ and a (\w+) ", cap).groups()
        p = b["prompt"]
        if d == "easy":
            good, n = re.search(r"dollar of (\w+) number (\d)", p).groups()
            return lambda t: near(money(t), (A[int(n) - 1] / pa) if good == a else (B[int(n) - 1] / pb))
        if d == "medium":
            order, i, j = [], 0, 0
            while len(order) < 3:
                if A[i] / pa > B[j] / pb:
                    order.append(a)
                    i += 1
                else:
                    order.append(c)
                    j += 1
            return lambda t: re.findall(r"a (\w+)", t) == order
        budget = money(p)
        fits = [(i, j) for i in range(5) for j in range(5) if i * pa + j * pb <= budget]
        best = max(fits, key=lambda q: sum(A[:q[0]]) + sum(B[:q[1]]))
        return lambda t: tuple(numbers(t)) == best

    def _sum(self, b, d):
        _, heads, rows = cells(b)
        table = {money(r[0]): dict(zip(heads[1:], map(money, r[1:]))) for r in rows}
        p = b["prompt"]
        if d == "easy":
            return lambda t: near(money(t), sum(table[money(p.split("price of")[1])].values()))
        if d == "medium":
            x, y = numbers(p)[:2]
            diff = sum(table[y].values()) - sum(table[x].values())
            return lambda t: t.startswith("It rises" if diff > 0 else "It falls") and money(t) == abs(diff) and "a movement along" in t
        gone, each, at = re.search(r"^(\w+) leaves.*?(?:offer|buy) (\d+) units at \$(\d+)", p).groups()
        row = table[float(at)]
        return lambda t: money(t) == sum(row.values()) - row[gone] + 3 * float(each)

    demand_sum = supply_sum = _sum

    def two_schedules(self, b, d):
        rows = [tuple(map(money, r)) for r in cells(b)[2]]
        p = b["prompt"]
        eq = next(r for r in rows if r[1] == r[2])
        if d == "easy":
            r = next(r for r in rows if r[0] == money(p))
            short = r[1] > r[2]
            return lambda t: t.startswith("A shortage" if short else "A surplus") and money(t) == abs(r[1] - r[2]) and t.endswith("rise" if short else "fall")
        if d == "medium":
            r = next(r for r in rows if r[0] == money(p))
            binds = r[0] < eq[0] if "ceiling" in p else r[0] > eq[0]
            return lambda t: money(t) == (min(r[1:]) if binds else eq[1])
        by = numbers(p)[0] * (1 if " more units" in p else -1)
        new = [(x, q + by * p.startswith("Buyers"), s + by * p.startswith("Sellers")) for x, q, s in rows]
        x, q, _ = next(r for r in new if r[1] == r[2])
        return lambda t: numbers(t) == [x, q]

    def price_points(self, b, d):
        _, heads, rows = cells(b)
        if d == "easy":
            (p0, p1), (q0, q1) = [tuple(map(money, r[1:])) for r in rows]
            e = abs((q1 - q0) / q0) / abs((p1 - p0) / p0)
            word = "unit elastic" if abs(e - 1) < 1e-9 else "elastic" if e > 1 else "inelastic"
            return lambda t: near(money(t), e) and t.endswith("is " + word)
        rows = [tuple(map(money, r)) for r in rows]
        if d == "medium":
            x, y = numbers(b["prompt"])[:2]
            before, after = x * dict(rows)[x], y * dict(rows)[y]
            word = "inelastic" if after > before else "elastic" if after < before else "unit elastic"
            return lambda t: f"demand is {word} in" in t and (("rises" in t) == (after > before)) and (("falls" in t) == (after < before)) and (money(t) == abs(after - before) if after != before else "does not change" in t)
        rev = [p * q for p, q in rows]
        self.assertTrue(rev[1] > rev[0] and rev[-1] < rev[-2])
        return lambda t: t.startswith("Elastic above")

    def supply_response(self, b, d):
        (p0, q0), (p1, qa), (p2, qb) = [tuple(map(money, r[1:])) for r in cells(b)[2]]
        dp = (p1 - p0) / p0
        e1, e2 = (qa - q0) / q0 / dp, (qb - q0) / q0 / dp
        if d == "easy":
            return lambda t: near(money(t), e2)
        # a supply that does not respond at all is inelastic as well, so no option may say only that
        true_of = {"perfectly inelastic": lambda e: e == 0, "inelastic": lambda e: e < 1 - 1e-9, "unit elastic": lambda e: abs(e - 1) < 1e-9, "elastic": lambda e: e > 1 + 1e-9}
        if d == "medium":
            def holds(t):
                first, later = re.fullmatch(r"(.+) at first and (.+) later", t.lower()).groups()
                return true_of[first](e1) and true_of[later](e2)
            return holds
        want = float(re.search(r"quantity supplied by (\d+)%", b["prompt"]).group(1))
        return lambda t: near(money(t), want / e2)

    def five_goods(self, b, d):
        cap, heads, rows = cells(b)
        di, dw = money(heads[1].replace("+", "")), money(heads[2].replace("+", ""))
        inc = {r[0]: money(r[1]) / di for r in rows}
        cro = {r[0]: money(r[2]) / dw for r in rows}
        p = b["prompt"]
        if d == "medium":
            g = p[-2]
            return lambda t: near(money(t), (inc if "income elasticity" in p else cro)[g])
        fits = {g for g in inc if ("inferior" not in p or inc[g] < 0) and ("normal" not in p or inc[g] > 0) and ("substitute" not in p or cro[g] > 0) and ("complement" not in p or cro[g] < 0)}
        self.assertEqual(len(fits), 1, p)
        return lambda t: t == f"Good {next(iter(fits))}"

    def subsidy_graph(self, b, d):
        D, S1, S2 = line(b, "D"), line(b, "S1"), line(b, "S2")
        (q0, p0), (q1, pb) = meet(D, S1), meet(D, S2)
        s = money(b["prompt"])
        ps = pb + s
        self.assertAlmostEqual(S1[1] - S2[1], s, places=4)
        if d == "easy":
            return lambda t: all(map(near, numbers(t), (pb, ps, q1)))
        if d == "medium":
            return lambda t: all(map(near, numbers(t), (p0 - pb, ps - p0)))
        return lambda t: near(money(t), s * q1 if "cost the government" in b["prompt"] else s * (q1 - q0) / 2)

    def tariff_graph(self, b, d):
        D, S_ = line(b, "D"), line(b, "S")
        want, made = (lambda p: (p - D[1]) / D[0]), (lambda p: (p - S_[1]) / S_[0])
        marks = {h["label"]: h["y"] for h in b["stimulus"]["figure"]["hlines"]}
        w = marks["World"]
        if d == "easy":
            return lambda t: all(map(near, numbers(t), (made(w), want(w) - made(w))))
        p = marks["Tariff"]
        if d == "medium":
            return lambda t: all(map(near, numbers(t), (made(p), want(p) - made(p))))
        q = b["prompt"]
        v = (p - w) * (want(p) - made(p)) if "revenue" in q else (p - w) * (made(p) - made(w) + want(w) - want(p)) / 2 if "deadweight" in q else (p - w) * (want(w) + want(p)) / 2
        return lambda t: near(money(t), v)

    def ledger(self, b, d):
        v = [money(r[1]) for r in cells(b)[2]]
        acc, econ = v[0] - sum(v[1:4]), v[0] - sum(v[1:])
        if d != "hard":
            return lambda t: near(money(t), acc if d == "easy" else econ)
        return lambda t: money(t) == abs(econ) and (t.startswith("Keep") and " more than" in t if econ > 0 else t.startswith("Close") and " less than" in t)

    def each_buyer(self, b, d):
        cap, _, rows = cells(b)
        W, c = [money(r[1]) for r in rows], money(cap.split("costs the seller")[1])
        served = [w for w in W if w > c]
        one = max(W, key=lambda p: (p - c) * sum(w >= p for w in W))
        buyers = [w for w in W if w >= one]
        pd = sum(w - c for w in served)
        p = b["prompt"]
        if d == "medium":
            return lambda t: numbers(t) == [len(served), 0]
        v = pd if d == "easy" else pd - (one - c) * len(buyers) if "profit rise" in p else sum(w - c for w in served if w < one)
        return lambda t: near(money(t), v)

    def cheating(self, b, d):
        rows = [[numbers(c) for c in r[1:]] for r in cells(b)[2]]
        (kk, kd), (dk, dd) = rows
        if d == "easy":
            return lambda t: money(t) == (dk[0] - kk[0]) * 1000
        if d == "medium":
            self.assertTrue(dk[0] > kk[0] and dd[0] > kd[0] and kd[1] > kk[1] and dd[1] > dk[1])
            return lambda t: t.count("Drop") == 2 and money(t) == dd[0] * 1000
        return lambda t: money(t) == max(dk[0] - kk[0], dd[0] - kd[0]) * 1000

    def labor_market(self, b, d):
        names = [ln["label"] for ln in b["stimulus"]["figure"]["lines"]]
        first = [line(b, "D1" if "D1" in names else "D"), line(b, "S1" if "S1" in names else "S")]
        then = [line(b, "D2" if "D2" in names else "D"), line(b, "S2" if "S2" in names else "S")]
        (q0, w0), (q1, w1) = meet(*first), meet(*then)
        if d == "medium":
            side = "D" if "D2" in names else "S"
            up = then[0][1] > first[0][1] if side == "D" else then[1][1] < first[1][1]
            words = {("D", True): ("The price of what these workers make rises", "New tools", "Buyers want more"), ("D", False): ("The price of what these workers make falls", "Firms buy cheaper robots", "Buyers turn away"),
                     ("S", True): ("Many workers with this skill", "A free course", "Pay falls in another"), ("S", False): ("Many people in this job reach", "Pay rises in another", "The state adds")}
            return lambda t: t.startswith(words[(side, up)])

        def says(t):
            wage, jobs = t.split(", and employment ")
            part = lambda s, a, z: (s.count("stays") == 1 and near(money(s), a)) if near(a, z) else ("rises" in s) == (z > a) and all(map(near, numbers(s), (a, z)))
            return part(wage, w0, w1) and part(jobs, q0, q1)
        return says

    def falling_price(self, b, d):
        rows = [tuple(map(money, r)) for r in cells(b)[2]]
        rev = [0] + [q * p for _, q, p in rows]
        add = [y - x for x, y in zip(rev, rev[1:])]
        p = b["prompt"]
        if d == "easy":
            return lambda t: money(t) == rev[int(money(p))]
        if d == "medium":
            return lambda t: money(t) == add[int(money(p)) - 1]
        wage = money(p)
        return lambda t: money(t) == max(range(6), key=lambda n: rev[n] - n * wage)

    def input_mix(self, b, d):
        plans = {r[0]: (money(r[1]), money(r[2])) for r in cells(b)[2]}
        p = b["prompt"]
        w, r = numbers(p)[:2]
        if m := re.search(r"wage rises to \$(\d+)", p):
            w = float(m.group(1))
        if m := re.search(r"machine rises to \$(\d+)", p):
            r = float(m.group(1))
        cost = {k: a * w + c * r for k, (a, c) in plans.items()}
        if d == "easy":
            return lambda t: money(t) == cost[re.search(r"plan (\w) cost", p).group(1)]
        return lambda t: t == "Plan " + min(cost, key=cost.get)

    def one_employer(self, b, d):
        rows = [tuple(map(money, r)) for r in cells(b)[2]]
        bill = [0] + [n * w for n, w, _ in rows]
        p = b["prompt"]
        if d == "easy":
            n = int(money(p))
            return lambda t: money(t) == bill[n] - bill[n - 1]
        gain = lambda n, pay: sum(m for _, _, m in rows[:n]) - pay
        if d == "medium":
            n = max(range(7), key=lambda n: gain(n, bill[n]))
            return lambda t: numbers(t) == [n, rows[n - 1][1]]
        before, _, floor = numbers(p)
        pay = lambda n: n * max(floor, rows[n - 1][1]) if n else 0
        best = max(range(7), key=lambda n: (gain(n, pay(n)), n))
        self.assertGreater(best, before)
        return lambda t: money(t) == best and "more than" in t

    def last_unit(self, b, d):
        rows = [tuple(map(money, r)) for r in cells(b)[2]]
        p = b["prompt"]
        total = lambda n, harm=0: sum(x - y - harm for _, x, y in rows[:n])
        best = max(range(8), key=total)
        if d == "easy":
            return lambda t: money(t) == best
        if d == "medium":
            return lambda t: money(t) == (total(best) - total(int(money(p)))) * 1000
        harm = money(p.split("does $")[1])
        return lambda t: numbers(t) == [best, max(range(8), key=lambda n: total(n, harm))]

    def bargain(self, b, d):
        p = b["prompt"]
        harm, cost = numbers(p)[:2]
        end = harm > cost
        ends = lambda t: "should be used" in t or "puts in" in t or "used under" in t
        goes = lambda t: "go on" in t or "goes on" in t
        if d == "easy":
            return lambda t: (ends(t) if end else goes(t)) and money(t) == abs(harm - cost)
        if d == "medium":
            free = "may go on as it is" in p                       # the law is on the side of the one who does the harm
            a = re.search(r"By law (.+?) (?:may go|has a right)", p).group(1)
            return lambda t: not t.lower().startswith(a.lower() + " pays") and min(harm, cost) < money(t) < max(harm, cost) and (ends(t) if end else goes(t)) and free == end
        return lambda t: (ends(t) if end else goes(t)) and "either law" in t and "who has to pay" in t

    def one_supplier(self, b, d):
        cap, _, rows = cells(b)
        c = money(cap.split("Marginal cost is")[1])
        size = 10 if "(in tens)" in cap else 100 if "(in hundreds)" in cap else 1000
        rows = [tuple(map(money, r)) for r in rows]
        if d == "easy":
            q, p, _ = [r for r in rows if r[1] == r[2]][-1]          # it breaks even at two prices: the lower one
        else:
            q, p, atc = next(r for r in rows if r[1] == c)
        if d == "hard":
            return lambda t: near(money(t), (atc - c) * q * size)
        return lambda t: numbers(t) == [p, q * size]

    def three_taxes(self, b, d):
        _, heads, rows = cells(b)
        inc = [money(r[0]) for r in rows]
        tax = {h[-1]: [money(r[i]) for r in rows] for i, h in enumerate(heads) if i}
        p = b["prompt"]
        rate = {k: [t * 100 / i for t, i in zip(v, inc)] for k, v in tax.items()}
        if d == "easy":
            return lambda t: near(money(t), rate[re.search(r"Plan (\w)", p).group(1)][inc.index(money(p) / 1000)])
        if d == "medium":
            up = "progressive" in p
            k = next(k for k, r in rate.items() if (r[0] < r[1] < r[2] if up else r[0] > r[1] > r[2]))
            return lambda t: t.startswith(f"Plan {k}, because the share of income paid {'rises' if up else 'falls'}")
        k = re.search(r"Plan (\w)", p).group(1)
        lo, hi = [v / 1000 for v in numbers(p)[:2]]
        i, j = inc.index(lo), inc.index(hi)
        return lambda t: near(money(t), (tax[k][j] - tax[k][i]) * 100 / (hi - lo))


class FamilyTests(Solvers, unittest.TestCase):
    def setUp(self):
        util.set_option_count(5)
        self.addCleanup(util.set_option_count, 4)

    def test_every_answer_follows_from_the_question_as_printed(self):
        for _, fn, _ in T.COURSE["apmicro"]:
            name = registry.family_name(fn)
            for tier in TIERS:
                keys = set()
                for body in helpers.sample_family(retrying(fn), tier, N, seed=23):
                    holds = getattr(self, name)(body, tier)
                    shown = [c["text"] for c in body["choices"]]
                    self.assertEqual(len(set(shown)), 5, (name, tier, body["prompt"]))
                    passing = [c["id"] for c in body["choices"] if holds(c["text"])]
                    self.assertEqual(passing, [body["correct_choice"]], f"{name}/{tier}: {body['prompt']}\n{body.get('stimulus')}\n{shown}")
                    keys.add(shown["ABCDE".index(body["correct_choice"])])
                self.assertGreaterEqual(len(keys), 3, (name, tier))

    def test_every_wrong_option_has_a_note_of_its_own(self):
        for _, fn, _ in T.COURSE["apmicro"]:
            for tier in TIERS:
                for body in helpers.sample_family(retrying(fn), tier, 40, seed=5):
                    notes = [c.get("rationale") or (body.get("distractor_rationales") or {}).get(c["id"]) for c in body["choices"]]
                    self.assertTrue(all(n and len(n) > 7 for n in notes), body["prompt"])
                    self.assertNotIn("Recheck the arithmetic step by step.", notes, body["prompt"])


class SetTests(unittest.TestCase):
    ROWS = [(s["id"], *q) for s in S.SETS["apmicro"] for q in s["questions"]]

    def test_four_different_wrong_options_each_with_its_reason(self):
        for id, _, _, prompt, right, wrong, why in self.ROWS:
            self.assertEqual(len(wrong), 4, id)
            self.assertEqual(len({right, *(w for w, _ in wrong)}), 5, id)
            self.assertEqual(len({n for _, n in wrong}), 4, id)
            self.assertGreater(len(why), 40, id)

    def test_length_does_not_give_the_answer_away(self):
        longest = sum(len(r) > max(len(w) for w, _ in ws) for _, _, _, _, r, ws, _ in self.ROWS) / len(self.ROWS)
        shortest = sum(len(r) < min(len(w) for w, _ in ws) for _, _, _, _, r, ws, _ in self.ROWS) / len(self.ROWS)
        self.assertLess(longest, 0.28)
        self.assertLess(shortest, 0.28)

    def test_numbers_worked_by_hand(self):
        rows = {i: (r, why) for i, _, _, _, r, _, why in self.ROWS if i not in ("6-5-two-households",)}
        self.assertEqual(11 * 48 - 10 * 50, 28)                    # 4-1-below-price
        self.assertIn("$28", rows["4-1-below-price"][1])
        self.assertAlmostEqual((90 + 14) / 10, 10.4)               # 3-1-average
        self.assertIn("10.4", rows["3-1-average"][1])
        self.assertEqual(rows["2-6-one-swap"][0], f"It falls by ${9 - 4}")
        table = next(s for s in S.SETS["apmicro"] if s["id"] == "6-5-two-households")["source"]["table"]["rows"]
        gap = [money(r[2]) - money(r[1]) for r in table]
        self.assertEqual((gap, sum(gap)), ([13000, 22000, 36700], 71700))
        self.assertEqual(sum(money(r[1]) for r in table), 48300)
        self.assertEqual(sum(money(r[2]) for r in table), 120000)
        self.assertEqual(90000 // 30000, 3)                        # 6-2-many-neighbors


class CoverageTests(unittest.TestCase):
    def test_a_screen_for_each_skill_with_new_topics(self):
        skills = {s for s, *_ in T.COURSE["apmicro"]}
        self.assertLessEqual(skills - {"mic_production"}, set(T.SCREENS))
        for title, text, points in itertools.chain.from_iterable(T.SCREENS.values()):
            self.assertTrue(2 <= len(points) <= 4 and len(text) < 330, title)


if __name__ == "__main__":
    unittest.main()
