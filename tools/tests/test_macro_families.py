"""AP Macroeconomics: every computed question type worked out a second time.

Each answer is found from what the student sees: the numbers in the prompt, the rows of the
table, or the lines of the graph as drawn (their end points, crossed as straight lines). None of
it calls the generator's own helpers. In every draw exactly one of the five choices may agree.

Run from the repo root:  python3 -m unittest tools.tests.test_macro_families
"""
from __future__ import annotations

import re
import unittest

from tools.tests import helpers
from content_gen import econ_graphs, macro_gen, topics_apmacro, util

TIERS = helpers.DIFFICULTIES
DRAWS = 120


def nums(text):
    """Every number in a text, with a minus sign (also the typographic one) before it or before its $."""
    out = []
    for m in re.finditer(r"([−-]?)\$?([−-]?)(\d[\d,]*(?:\.\d+)?)", text):
        sign = m.group(1) or m.group(2)
        # a hyphen between words or numbers ("ten-year") is not a sign
        before = text[m.start() - 1] if m.start() else " "
        neg = bool(sign) and not before.isalnum()
        out.append((-1 if neg else 1) * float(m.group(3).replace(",", "")))
    return out


def near(a, b, tol=0.0051):
    return abs(a - b) <= tol


def key(body):
    return next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])


def rows(body):
    t = body["stimulus"]["table"]
    return {r[0]: [nums(str(c))[0] if nums(str(c)) else c for c in r[1:]] for r in t["rows"]}


def lines(body):
    """name -> (value at 0, slope) of the straight lines; vertical ones -> ("x", place)."""
    fig, out = body["stimulus"]["figure"], {}
    for ln in fig["lines"]:
        (x0, y0), (x1, y1) = ln["points"][0], ln["points"][-1]
        out[ln["label"]] = ("x", x0) if x0 == x1 else (y0 - x0 * (y1 - y0) / (x1 - x0), (y1 - y0) / (x1 - x0))
    for v in fig.get("vlines", ()):
        out[v["label"]] = ("x", v["x"])
    return out


def cross(a, b):
    if a[0] == "x":
        a, b = b, a
    x = b[1] if b[0] == "x" else (b[0] - a[0]) / (a[1] - b[1])
    return round(x, 6), round(a[0] + a[1] * x, 6)


class MacroFamilies(unittest.TestCase):
    def setUp(self):
        self.addCleanup(util.set_option_count, util.OPTION_COUNT)
        util.set_option_count(5)

    def check(self, family, module, solve, draws=DRAWS, tiers=TIERS, least=4):
        fn = getattr(module, family)
        for tier in tiers:
            answers = set()
            for body in helpers.sample_family(fn, tier, draws, seed=11):
                ok = solve(body, tier)
                texts = [c["text"] for c in body["choices"]]
                self.assertEqual(len(set(texts)), 5, texts)
                hits = [t for t in texts if ok(t)]
                self.assertEqual(hits, [key(body)], f"{family} {tier}: {body['prompt']}\n{body.get('stimulus')}\n{texts}")
                notes = [c["rationale"] for c in body["choices"] if c["id"] != body["correct_choice"]]
                self.assertFalse([n for n in notes if "Recheck the arithmetic" in n or "check each step" in n], (family, tier, texts, notes))
                answers.add(key(body))
            self.assertGreaterEqual(len(answers), least, (family, tier))

    # --------------------------------------------------------------- numbers in the prompt

    def test_gdp(self):
        def solve(b, d):
            n = nums(b["prompt"])
            if d == "easy":
                c, i, g, x, m = n
                want = c + i + g + x - m
            elif d == "medium":
                want = n[0] / n[1] * 100
            else:
                want = (n[1] / n[2] * 100 - n[0]) / n[0] * 100
            return lambda t: near(nums(t)[0], want)
        self.check("ma_gdp", macro_gen, solve)

    def test_labor(self):
        def solve(b, d):
            e, u, out, *more = nums(b["prompt"])
            if d == "easy":
                return lambda t: near(nums(t)[0], u / (e + u) * 100, 0.051)
            if d == "medium":
                return lambda t: near(nums(t)[0], (e + u) / (e + u + out) * 100, 0.051)
            q = more[0] * (1 if "begin to look" in b["prompt"] else -1)
            old, new = u / (e + u) * 100, (u + q) / (e + u + q) * 100
            return lambda t: near(nums(t)[-1], new, 0.051) and ("rises" if new > old else "falls") in t and near(nums(t)[0], old, 0.051)
        self.check("ma_labor", macro_gen, solve)

    def test_prices(self):
        def solve(b, d):
            n = nums(b["prompt"])
            want = n[1] / n[0] * 100 if d == "easy" else (n[1] - n[0]) / n[0] * 100 if d == "medium" else n[0] / n[1] * 100
            return lambda t: near(nums(t)[0], want, 0.051)
        self.check("ma_prices", macro_gen, solve)

    def test_multipliers(self):
        def solve(b, d):
            p, n = b["prompt"], nums(b["prompt"])
            if d == "easy":
                mps = n[0] / 100 if "save" in p else 1 - n[0]
                want = (1 - mps) / mps if "tax multiplier" in p else 1 / mps
            elif d == "medium":
                want = n[1] / (1 - n[0]) * (n[0] if "taxes are cut" in p else 1)
            elif "pay for them" in p:
                return lambda t: t.startswith("an increase") and near(nums(t)[0], n[1])
            else:
                gap, mpc = n
                want = gap * (1 - mpc) / (mpc if "tax cut" in p else 1)
            return lambda t: near(nums(t)[0], want, 0.051)
        self.check("ma_multiplier", macro_gen, solve)

    def test_banking(self):
        def solve(b, d):
            n = nums(b["prompt"])
            if d == "easy":
                want = 100 / n[0]
            else:
                dep, rr = n[0], n[1] / 100
                want = dep * (1 - rr) if d == "medium" else dep / rr if "buys" in b["prompt"] else dep * (1 - rr) / rr
            return lambda t: near(nums(t)[0], want)
        self.check("ma_banking", macro_gen, solve)

    def test_interest(self):
        def solve(b, d):
            n = nums(b["prompt"])
            if d != "hard":
                want = n[0] - n[1] if d == "easy" else n[0] + n[1]
                return lambda t: near(nums(t)[0], want)
            nominal, expected, actual = n
            who = "borrower" if actual > expected else "lender"
            return lambda t: near(nums(t)[0], nominal - actual) and f"the {who} gained" in t
        self.check("ma_fisher", macro_gen, solve)

    def test_velocity(self):
        def solve(b, d):
            n = nums(b["prompt"])
            want = n[0] / n[1] if d == "easy" else n[0] * n[1] if d == "medium" else n[0] - n[1]
            return lambda t: near(nums(t)[0], want)
        self.check("ma_velocity", macro_gen, solve)

    def test_exchange(self):
        def solve(b, d):
            n = nums(b["prompt"])
            if d == "easy":
                return lambda t: near(nums(t)[0], n[0] * n[1])
            if d == "medium":
                return lambda t: abs(nums(t)[0] - n[1] / n[0]) <= 0.5
            old, new = n
            return lambda t: ("depreciated" if new > old else "appreciated") in t and near(nums(t)[1], nums(t)[0] * new)
        self.check("ma_exchange", macro_gen, solve)

    # --------------------------------------------------------------- graphs

    def test_adas(self):
        def solve(b, d):
            ln = lines(b)
            y, p = cross(ln["AD"], ln["SRAS"])
            full = ln["LRAS"][1]
            low = y < full
            if d == "easy":
                return lambda t: nums(t) == [p, y]
            if d == "medium":
                return lambda t: nums(t) == [y, abs(full - y)] and ("recessionary" if low else "inflationary") in t
            if "policy" in b["prompt"]:
                up = ("An increase in government spending", "A decrease in income taxes", "A decrease in the rate of interest")
                down = ("A decrease in government spending", "An increase in income taxes", "An increase in the rate of interest")
                return lambda t: t.startswith(up if low else down) and t.endswith("right" if low else "left")
            return lambda t: "SRAS shifts to the " + ("right" if low else "left") in t and ("lower price level" if low else "higher price level") in t and full in nums(t)
        self.check("ag_adas", econ_graphs, solve)

    def test_money_market(self):
        def solve(b, d):
            ln = lines(b)
            if d == "easy":
                return lambda t: nums(t)[0] == cross(ln["MD"], ln["MS"])[1]
            if "MD2" in ln:
                a, z = cross(ln["MD1"], ln["MS"])[1], cross(ln["MD2"], ln["MS"])[1]
                causes = ("The price level rises", "Real GDP rises") if z > a else ("The price level falls", "Real GDP falls")
                return lambda t: nums(t) == [a, z] and t.startswith(causes) and ("rises from" if z > a else "falls from") in t
            a, z = cross(ln["MD"], ln["MS1"])[1], cross(ln["MD"], ln["MS2"])[1]
            if d == "medium":
                return lambda t: nums(t) == [a, z] and ("sold" if z > a else "bought") in t
            return lambda t: nums(t) == [a, z] and ("investment falls" if z > a else "investment rises") in t and t.endswith("left" if z > a else "right")
        self.check("ag_money", econ_graphs, solve)

    def test_loanable_funds(self):
        def solve(b, d):
            ln, p = lines(b), b["prompt"]
            if d == "easy":
                q, r = cross(ln["D"], ln["S"])
                return lambda t: nums(t) == [r, q]
            if d == "medium":
                demand = "D2" in ln
                a = cross(ln["D1"], ln["S"]) if demand else cross(ln["D"], ln["S1"])
                z = cross(ln["D2"], ln["S"]) if demand else cross(ln["D"], ln["S2"])
                self.assertGreater(z[0], a[0])                 # always a shift to the right
                causes = (("The government runs a larger", "Firms become more", "The government gives firms a tax credit") if demand
                          else ("Households save a larger", "Foreign savers send more"))
                return lambda t: t.startswith(causes) and nums(t) == [a[1], z[1]]
            (q1, r1), (q2, r2) = cross(ln["D1"], ln["S"]), cross(ln["D2"], ln["S"])
            borrowed = nums(p)[0]
            left = q2 - borrowed
            if "How much" in p:
                return lambda t: near(nums(t)[0], left)
            return lambda t: nums(t) == [r1, r2, q1 - left] and "private borrowing falls" in t
        self.check("ag_loanable", econ_graphs, solve)

    def test_foreign_exchange(self):
        def solve(b, d):
            ln = lines(b)
            if d == "easy":
                return lambda t: near(nums(t)[0], cross(ln["D"], ln["S"])[1])
            demand = "D2" in ln
            a = cross(ln["D1"], ln["S"])[1] if demand else cross(ln["D"], ln["S1"])[1]
            z = cross(ln["D2"], ln["S"])[1] if demand else cross(ln["D"], ln["S2"])[1]
            up = z > a
            if d == "medium":
                more = "more " if up else "fewer "
                return lambda t: "Mexican" in t and more in t.lower() and ("appreciates" if up else "depreciates") in t
            good = {"price Mexican buyers pay": "more expensive" if up else "cheaper", "price U.S. buyers pay": "cheaper" if up else "more expensive",
                    "U.S. net exports": "net exports fall" if up else "net exports rise"}
            want = next(v for k, v in good.items() if k in b["prompt"])
            return lambda t: nums(t) == [a, z] and ("appreciates" if up else "depreciates") in t and want in t
        self.check("ag_forex", econ_graphs, solve)
        # neither part of the answer to a hard question may stand alone: the effect is offered twice
        for body in helpers.sample_family(econ_graphs.ag_forex, "hard", 80, seed=3):
            effects = [c["text"].split("; ")[1] for c in body["choices"]]
            self.assertEqual(effects.count(key(body).split("; ")[1]), 2, effects)

    def test_phillips(self):
        def solve(b, d):
            ln, p = lines(b), b["prompt"]
            un = ln["LRPC"][1]
            pts = {q["label"]: (q["x"], q["y"]) for q in b["stimulus"]["figure"]["points"]}
            short = ln.get("SRPC") or ln["SRPC1"]
            on = lambda q, l: near(l[0] + l[1] * q[0], q[1])
            says = lambda t: re.match(r"Point (\w): (\d+)% unemployment and (\d+)% inflation", t)
            at = lambda want: lambda t: (m := says(t)) and want(pts[m[1]]) and pts[m[1]] == (float(m[2]), float(m[3]))
            if d == "easy":
                return at(lambda q: q[0] == un and on(q, short))
            if d == "medium":
                right = "recessionary" in p or "demand falls" in p
                return at(lambda q: on(q, short) and (q[0] > un if right else q[0] < un))
            z = ln["SRPC2"]
            up = z[0] > short[0]
            if "Which event" in p:
                return lambda t: t.startswith(("A rise in the inflation", "A sudden rise in the price of oil") if up else ("A fall in the inflation", "A sudden fall in the price of oil"))
            self.assertEqual("rose" in p, up)
            return at(lambda q: q[0] == un and on(q, z))
        self.check("ag_phillips", econ_graphs, solve)

    def test_reserves(self):
        def solve(b, d):
            fig, n = b["stimulus"]["figure"], nums(b["prompt"])
            disc, ior = n[:2]
            dr = next(ln["points"] for ln in fig["lines"] if ln["label"] == "DR")

            def rate(x):
                for (x0, y0), (x1, y1) in zip(dr, dr[1:]):
                    if x0 <= x <= x1:
                        return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
            sr = [ln["points"][0][0] for ln in fig["lines"] if ln["label"].startswith("SR")]
            if d == "easy":
                return lambda t: nums(t)[0] == rate(sr[0])
            if d == "medium":
                now, goal = n[2:4]
                self.assertEqual(now, rate(sr[0]))

                def works(t):
                    v = nums(t)
                    if "bonds" in t:
                        return rate(sr[0] + (v[0] if t.startswith("Buy") else -v[0])) == goal
                    if "discount" in t:
                        self.assertEqual(now, ior)             # offered only where SR is on the flat part
                        return False
                    # a new floor: the sloping part of DR stays where it is and goes on to the new rate
                    x_slope = dr[1][0] + (disc - v[1]) * (dr[2][0] - dr[1][0]) / (disc - ior)
                    new = v[1] if sr[0] >= x_slope else disc - (sr[0] - dr[1][0]) * (disc - ior) / (dr[2][0] - dr[1][0])
                    return near(new, goal)
                return works
            a, z = rate(sr[0]), rate(sr[1])
            self.assertEqual(sr[1] - sr[0], 100 if "buys" in b["prompt"] else -100)
            return lambda t: (nums(t) == [a] and "level" in t) if a == z else nums(t) == [a, z]
        self.check("ag_reserves", econ_graphs, solve)
        kinds = {key(b).split(" ")[0] for b in helpers.sample_family(econ_graphs.ag_reserves, "medium", 80, seed=3)}
        self.assertEqual(kinds, {"Raise", "Lower", "Sell", "Buy"})   # both systems are asked about, so the graph is needed

    # --------------------------------------------------------------- the topics

    def test_market_table(self):
        def solve(b, d):
            t = {nums(r[0])[0]: (nums(str(r[1]))[0], nums(str(r[2]))[0]) for r in b["stimulus"]["table"]["rows"]}
            n = nums(b["prompt"])
            if d == "easy":
                return lambda s: t[nums(s)[0]][0] == t[nums(s)[0]][1]
            if d == "medium":
                q, s_ = t[n[0]]
                return lambda s: nums(s) == [abs(q - s_)] and ("shortage" in s) == (q > s_) and ("rise" in s) == (q > s_)
            shift = n[0] * (1 if "more" in b["prompt"] else -1)
            return lambda s: t[nums(s)[0]][0] + shift == t[nums(s)[0]][1] == nums(s)[1]
        self.check("tm_market", topics_apmacro, solve)

    def test_kinds_of_unemployment(self):
        def solve(b, d):
            r = rows(b)
            if d == "hard":
                actual = r["Unemployed"][0] / (r["Employed"][0] + r["Unemployed"][0]) * 100
                gap = actual - r["Natural rate"][0]
                return lambda t: near(nums(t)[0], gap) and ("below" if gap > 0 else "above") in t
            total = sum(v[0] for v in r.values())
            self.assertEqual(total, nums(b["prompt"])[0])
            natural = (r["Between jobs"][0] + r["Skills not wanted"][0]) / total * 100
            return lambda t: near(nums(t)[0], natural)
        self.check("tm_jobless", topics_apmacro, solve)

    def test_substitution_bias(self):
        def solve(b, d):
            (q1, q2), (r1, r2) = (v for v in rows(b).values())
            _, p, _, p2, same = nums(b["stimulus"]["table"]["caption"])
            self.assertEqual(same, p)
            base, fixed, paid = p * (q1 + r1), p2 * q1 + p * r1, p2 * q2 + p * r2
            index, spent = (fixed / base - 1) * 100, (paid / base - 1) * 100
            if d != "hard":
                return lambda t: near(nums(t)[0], index if d == "easy" else spent)
            return lambda t: len(nums(t)) > 1 and near(nums(t)[0], index) and near(nums(t)[1], spent) and "overstates" in t and "ignores" in t
        self.check("tm_switch", topics_apmacro, solve)

    def test_surprise_inflation(self):
        pays = ("A homeowner", "A firm repaying", "A student", "A tenant", "An employer")
        gets = ("A bank", "A retiree", "An investor", "A worker", "A landlord", "A saver")

        def solve(b, d):
            p = b["prompt"]
            if d == "hard":
                raise_, exp, act = nums(p)
                real, who = raise_ - act, "employer" if act > exp else "worker"
                word = "rises" if real > 0 else "falls" if real < 0 else "does not change"
                return lambda t: word in t and (not real or nums(t) == [abs(real)]) and t.endswith(who)
            exp, act = nums(p)
            winners = pays if act > exp else gets
            losers = gets if act > exp else pays
            who = winners if "gains" in p else losers
            return lambda t: t.startswith(who)
        self.check("tm_surprise", topics_apmacro, solve)

    def test_business_cycle(self):
        def solve(b, d):
            fig, p = b["stimulus"]["figure"], b["prompt"]
            path, trend = (ln["points"] for ln in fig["lines"])
            pts = {q["label"]: (q["x"], q["y"]) for q in fig["points"]}
            pot = lambda x: trend[0][1] + (trend[1][1] - trend[0][1]) * x / 10
            corner = {tuple(m): "peak" if a[1] < m[1] > z[1] else "trough" for a, m, z in zip(path, path[1:], path[2:])}
            if d == "easy":
                want = "peak" if "a peak" in p else "trough"
                return lambda t: corner.get(pts[t[-1]]) == want
            if d == "medium":
                high = "below its natural" in p or "positive" in p
                gap = lambda q: q[1] - pot(q[0])
                return lambda t: gap(pts[t[-1]]) > 0.01 if high else gap(pts[t[-1]]) < -0.01
            up, high = "falling" in p, "below" in p              # output up, unemployment down; output above potential, unemployment below its natural rate

            def holds(t):
                x, y = pts[t[-1]]
                if (x, y) in corner:
                    return False
                (_, a), (_, z) = next((a, z) for a, z in zip(path, path[1:]) if a[0] < x < z[0])
                return (z > a) == up and (y > pot(x)) == high
            return holds
        self.check("tm_cycle", topics_apmacro, solve, least=3)

    def test_shocks_on_the_graph(self):
        ups = {"AD": ("Households expect better", "Firms expect higher", "The government builds", "Incomes rise", "The government cuts income"),
               "SRAS": ("The world price of oil falls", "A fall in expected", "The wages that firms pay fall", "The price of imported parts falls")}
        downs = {"AD": ("Households fear", "Firms expect lower", "The government cancels", "Incomes fall", "The government raises income"),
                 "SRAS": ("The world price of oil jumps", "A rise in expected", "The wages that firms pay rise", "The price of imported parts jumps")}

        def solve(b, d):
            ln, p = lines(b), b["prompt"]
            old = cross(ln.get("AD1") or ln["AD"], ln.get("SRAS1") or ln["SRAS"])
            new = cross(ln.get("AD2") or ln["AD"], ln.get("SRAS2") or ln["SRAS"])
            moved = {k: ln[f"{k}2"][0] - ln[f"{k}1"][0] for k in ("AD", "SRAS") if f"{k}2" in ln}
            right = {k: v > 0 if k == "AD" else v < 0 for k, v in moved.items()}
            if d == "easy":
                return lambda t: nums(t) == [new[1], new[0]]
            if d == "medium":
                (curve, out), = right.items()
                return lambda t: t.startswith((ups if out else downs)[curve]) and ("falls" if new[0] > old[0] else "rises") in t.split(", and unemployment")[1]
            first, second = p.split(". At the same time, ")
            for text, curve in ((first, "AD"), (second[0].upper() + second[1:], "SRAS")):
                self.assertTrue(text.startswith((ups if right[curve] else downs)[curve]), p)

            def holds(t):
                y = next(v for v in re.findall(r"[Rr]eal GDP (?:rises to|falls to|stays at) \$(\d+)", t))
                pl = next(v for v in re.findall(r"price level (?:rises to|falls to|stays at) (\d+)", t))
                return (float(y), float(pl)) == new
            return holds
        self.check("tm_adas_shift", topics_apmacro, solve)

    def test_money_measures(self):
        def solve(b, d):
            r = {k: v[0] for k, v in rows(b).items()}
            base = r["Currency in circulation"] + r["Bank reserves"]
            m1 = r["Currency in circulation"] + r["Checkable deposits"] + r["Savings deposits"]
            m2 = m1 + r["Small time deposits"] + r["Money market funds"]
            want = base if d == "easy" else (m1 if "M1" in b["prompt"] else m2) if d == "medium" else m1 / base
            return lambda t: near(nums(t)[0], want)
        self.check("tm_money", topics_apmacro, solve)

    def test_bank_ledger(self):
        def solve(b, d):
            t = b["stimulus"]["table"]
            left = {r[0]: float(r[1]) for r in t["rows"]}
            right = {r[2]: float(r[3]) for r in t["rows"] if r[2]}
            self.assertEqual(sum(left.values()), sum(right.values()))
            x, rr = nums(b["prompt"])[0], nums(t["caption"])[0] / 100
            res, dep, bonds, p = left["Reserves"], right["Deposits"], left["Bonds"], b["prompt"]
            if d == "easy":
                s = -1 if "withdraw" in p else 1
                return lambda c: nums(c) == [res + s * x, dep + s * x]
            if d == "medium":
                s = 1 if "buys" in p else -1
                return lambda c: nums(c) == [res + s * x, bonds - s * x, dep]
            over = (res - x) - rr * (dep - x)
            return lambda c: nums(c) == [abs(over)] and ("more" in c) == (over > 0)
        self.check("tm_ledger", topics_apmacro, solve)

    def test_saving(self):
        def solve(b, d):
            r = {k: v[0] for k, v in rows(b).items()}
            y, c, t, g = (r[k] for k in ("Total income (GDP)", "Consumption", "Taxes less transfers", "Government purchases"))
            want = y - t - c if d == "easy" else y - c - g if d == "medium" else y - c - g + r["Net capital inflow"]
            return lambda s: near(nums(s)[0], want)
        self.check("tm_saving", topics_apmacro, solve)

    def test_policy_mix(self):
        def push(text):
            """(effect on demand, effect on interest rates) of the actions a text names."""
            out, rate = [], []
            for act, up in (("cuts income taxes", 1), ("raises its purchases", 1), ("larger benefit payments", 1),
                            ("raises income taxes", -1), ("cuts its purchases", -1), ("cuts benefit payments", -1)):
                if act in text:
                    out.append(up)
                    rate.append(up)
            for act, up in (("lowers the interest rate it pays", 1), ("lowers its administered", 1), ("raises the interest rate it pays", -1), ("raises its administered", -1)):
                if act in text:
                    out.append(up)
                    rate.append(-up)
            sure = lambda v: v[0] if len(set(v)) == 1 else 0
            return sure(out), sure(rate)

        def solve(b, d):
            p = b["prompt"]
            if d == "easy":
                want = 1 if "recessionary" in p else -1
                return lambda t: push(t)[0] == want
            if d == "medium":
                out, rate = push(p)
                a = {1: "Real GDP rises", -1: "Real GDP falls", 0: "Real GDP could rise or fall"}[out]
                z = {1: "interest rates rise", -1: "interest rates fall", 0: "interest rates could rise or fall"}[rate]
                return lambda t: t == f"{a}, and {z}"
            want = 1 if "demand to rise" in p else -1
            never = 1 if "without a rise" in p else -1
            return lambda t: push(t)[0] == want and push(t)[1] == -never
        self.check("tm_policy_mix", topics_apmacro, solve)

    def test_budget(self):
        def solve(b, d):
            r = {int(k): v[0] - v[1] - v[2] for k, v in rows(b).items()}
            p, n = b["prompt"], nums(b["prompt"])
            if d == "easy":
                v = r[int(n[0])]
                return lambda t: nums(t) == [abs(v)] and ("surplus" in t) == (v > 0)
            if d == "medium":
                return lambda t: near(nums(t)[0], n[0] - sum(r.values()))
            debt, _, rate, _, primary = n[:5]
            primary *= 1 if "surplus" in p else -1
            return lambda t: near(nums(t)[0], debt * (1 + rate / 100) - primary)
        self.check("tm_budget", topics_apmacro, solve)

    def test_growth(self):
        def solve(b, d):
            t = b["stimulus"]["table"]["rows"]
            v = [[nums(str(c))[0] for c in r[1:]] for r in t]
            per = lambda k: [v[2 * k][i] / v[2 * k + 1][i] * 1000 for i in (0, 1)]
            if d == "easy":
                return lambda s: near(nums(s)[0], per(0)[1], 0.51)
            change = lambda k: (per(k)[1] / per(k)[0] - 1) * 100
            if d == "medium":
                return lambda s: ("grew" in s) == (change(0) > 0) and near(nums(s)[0], abs(change(0)))
            names = [t[0][0].split(":")[0], t[2][0].split(":")[0]]
            best = max((0, 1), key=change)
            total = (v[2 * best][1] / v[2 * best][0] - 1) * 100
            self.assertLess(total, (v[2 - 2 * best][1] / v[2 - 2 * best][0] - 1) * 100)      # the trap: total output grew more elsewhere

            def holds(s):
                if not s.startswith(names[best]) or "per person" not in s:
                    return False
                c = change(best)
                return "did not change" in s if near(c, 0) else near(nums(s)[0], abs(c)) and ("rose" in s) == (c > 0)
            return holds
        self.check("tm_growth", topics_apmacro, solve)

    def test_production_function(self):
        def solve(b, d):
            fig, p = b["stimulus"]["figure"], b["prompt"]
            curves = {ln["label"]: dict(map(tuple, ln["points"])) for ln in fig["lines"]}
            pts = {q["label"]: (q["x"], q["y"]) for q in fig.get("points", ())}
            if d == "easy":
                a, z = nums(p)[:2]
                return lambda t: nums(t) == [curves["APF"][z] - curves["APF"][a]]
            if d == "medium":
                a, z = re.search(r"from point (\w) to point (\w)", p).groups()
                same = pts[a][0] == pts[z][0]
                return lambda t: t.startswith(("A new method", "Better schooling") if same else ("Firms add machines", "A high rate of saving"))
            if "Country P" in p:
                c = curves["APF"]
                return lambda t: t.startswith("Country P gains") and nums(t) == [c[20] - c[0], c[80] - c[60]] and "smaller and smaller" in t
            a = pts[re.search(r"from point (\w)", p)[1]]
            new = curves["APF2"]
            cap, out = [v for v in nums(p) if v not in (2,)][:2]
            self.assertEqual(new[cap], out)
            tech, more = new[a[0]] - a[1], out - new[a[0]]
            return lambda t: nums(t) == [tech, more]
        self.check("tm_production", topics_apmacro, solve, least=3)

    def test_balance_of_payments(self):
        def solve(b, d):
            r = [v[0] for v in rows(b).values()]
            trade = r[0] - r[1]
            current = trade + r[2] + r[3]
            if d != "hard":
                v = trade if d == "easy" else current
                return lambda t: nums(t) == [abs(v)] and ("surplus" in t) == (v > 0)
            return lambda t: nums(t) == [abs(current)] and ("surplus" in t) == (current < 0) and ("foreigners bought more" in t) == (current < 0)
        self.check("tm_bop", topics_apmacro, solve)

    def test_capital_flows(self):
        def solve(b, d):
            r = {k: v[0] - v[1] for k, v in rows(b).items()}
            best = max(r, key=r.get)
            other = min(r, key=r.get)
            if d == "easy":
                return lambda t: t.startswith(f"To {best}, where the real interest rate") and nums(t) == [r[best], r[other]]
            if d == "medium":
                return lambda t: t.startswith(f"Funds flow to {best}") and "gains value" in t
            self.assertIn(f"in {best} as", b["prompt"])
            return lambda t: "funds rises" in t and "rate falls" in t and "investment rises" in t and t.endswith("net exports fall")
        self.check("tm_capital", topics_apmacro, solve, least=1)


if __name__ == "__main__":
    unittest.main()
