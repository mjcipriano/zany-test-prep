"""AP Human Geography by topic (topics_aphug.py, topics_aphug_sets.py): every computed answer worked out
a second time from the printed question alone, the shape of the hand-written sets, and their options.

Run from the repo root:  python3 -m unittest tools.tests.test_topics_aphug
"""
from __future__ import annotations

import random
import re
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import ap_core, registry, topics, topics_aphug, topics_aphug_sets, util


def num(s):
    return float(re.sub(r"[^\d.\-]", "", str(s).replace("−", "-")))


def best(d, how=max):
    v = how(d.values())
    names = [k for k, x in d.items() if x == v]
    assert len(names) == 1, d
    return names[0]


def _bars(alt):
    """[(age, male, female)] from the description of a pyramid."""
    return [(a, float(m), float(f)) for a, m, f in re.findall(r"ages ([\d–+]+): male ([\d.]+), female ([\d.]*\d)", alt)]


def rules(i):
    """The answer to a question of topics_aphug.py: a text, a number, a function that judges an option, or None.
    ``i`` is an Item of test_ap_data.py: prompt, options, rows, by (first cell -> the others), fig, caption."""
    p, by = i.prompt, i.by
    col = lambda k: {r[0]: num(r[k]) for r in i.rows}
    country = lambda k: "Country " + k if len(k) == 1 else k
    alt = i.fig.get("alt", "")
    # ---- sites on a town's map
    if i.heads[:2] == ["Site", "Flood"]:
        far = 4 if "4 km" in p else 2
        ok = [r[0] for r in i.rows if r[1] == "No" and ("three rules" not in p and "all the rules" not in p or num(r[2]) <= far and num(r[3]) <= 5)]
        if "clinic" in p:
            return "Site " + best({r[0]: num(r[2]) for r in i.rows if r[0] in ok}, min)
        return lambda o: re.findall(r"\d", o) == ok
    # ---- density
    if "farmers per km² of farmland?" in p and "Farmland" in i.heads:
        a, b = map(num, by[re.search(r"of (Country \w)", p)[1]])
        return a / b
    if "largest share of the farm work" in p:
        return best({r[0]: num(r[1]) / num(r[2]) for r in i.rows}, min)
    if "two densities together" in p:
        few = best(col(2), min)
        assert len(set(col(1).values())) == 1
        return lambda o: o.startswith("Each has to feed the same number") and f"but {few} does it with far fewer" in o
    # ---- birth and death rates
    if i.caption == "Birth rate and death rate of one country":
        b, d = dict(i.line("Births")), dict(i.line("Deaths"))
        if "in which of these years" in p:
            return best({str(y): b[y] - d[y] for y in (1800, 1850, 1900, 1950, 2000)}, max if "fastest" in p else min)
        years = sorted(b)
        start = lambda c: next(x for x, y in zip(years, years[1:]) if c[y] < c[x])
        sb, sd = start(b), start(d)
        low = min(y for y in years if b[y] == min(b.values()))
        if "Which change best explains" in p:
            births = "births" in p
            assert str(sb if births else sd) in p
            return lambda o: bool(re.search(r"schooling for girls|City life", o) if births else re.search(r"Cleaner water|Vaccination", o))
        s = re.search(r"in (stage \d)", p)[1]
        a, z = {"stage 2": (sd, sb), "stage 3": (sb, low)}[s]
        return f"From about {a} to about {z}"
    # ---- causes of death
    if "epidemiological" in p or "age of" in p and "Chronic" in i.heads:
        if "gone furthest" in p or "degenerative" in p:
            return best(col(2))
        if "pestilence" in p:
            return best(col(1))
        mid = {k: v for k, v in col(1).items() if 30 < v < 55}
        return next(iter(mid)) if len(mid) == 1 else None
    if "Which other change most likely took place" in p:
        assert num(i.rows[1][1]) < num(i.rows[0][1]) and num(i.rows[1][3]) > num(i.rows[0][3])
        return lambda o: "children" in o and "average" not in o
    # ---- pyramids
    if "Percent of the population of" in alt:
        v = _bars(alt)
        m, f = [x[1] for x in v], [x[2] for x in v]
        t = [a + b for a, b in zip(m, f)]
        if "Which description fits" in p:
            return "A young population" if t[0] > 1.6 * t[2] else "An aging population" if t[0] < 0.6 * t[5] else "A population that is staying"
        if "narrow part of this pyramid" in p:
            low = min(range(1, 7), key=lambda k: t[k] / min(t[k - 1], t[k + 1]))
            return "Ages " + v[low + int(re.search(r"in (\d+) years", p)[1]) // 10][0]
        if sum(m[2:5]) > 1.8 * sum(f[2:5]):
            return "Foreign men"
        if t[2] > 2 * t[1] and t[2] > 1.8 * t[3]:
            return "A large university"
        if t[4] < 0.7 * t[5] and t[4] < 0.7 * t[3]:
            return "Few babies were born"
        return "Older people move there" if t[7] > 2 * t[0] else None
    # ---- distance of moves
    if i.heads[:1] == ["Distance"] and "Women" in i.heads:
        if m := re.search(r"What percentage of the (women|men) moved (.*)\?", p):
            c = {"women": 1, "men": 2}[m[1]]
            rows = [num(r[c]) for r in i.rows]
            return sum(rows[:2]) if m[2] == "less than 300 km" else sum(rows[1:])
        if "Ravenstein" in p:
            return lambda o: any(o.startswith(x) for x in ("Most migrants move only a short", "Women are more likely than men to move a short", "Men are more likely than women to make a long"))
    if "what happened to women's migration" in p:
        assert num(i.rows[1][1]) > num(i.rows[0][1])
        return lambda o: "took jobs" in o or "opened to women" in o
    # ---- the sea
    if "territorial sea reaches 12" in p:
        return "The " + next(r[0] for r in i.rows if num(r[1]) <= 12).lower()
    if "still inside the zone" in p:
        return "The " + best({r[0]: num(r[1]) for r in i.rows if num(r[1]) <= 200}).lower()
    if m := re.search(r"(\d+) nautical miles from the coast of a state", p):
        x = int(m[1])
        if x > 200:
            return "Nothing, because waters that far out"
        return "Stop the trawler" if "catches fish" in p else "Nothing, because ships of all states"
    if "median line" in p:
        half = num(re.search(r"which are (\d+) nautical", i.caption)[1]) / 2
        near = {k: v for k, v in col(1).items() if v < half}
        far = {k: v for k, v in col(1).items() if v > half}
        return "Well " + (best(near) if "belongs to State A" in p else best(far, min))
    # ---- farms on the map
    if i.caption in ("Farmhouses in one district", "Farms in one district"):
        if "farmhouses on a map" in alt:
            pts = [(int(a), int(b)) for a, b in re.findall(r"(\d+) across, (\d+) down", alt)]
            wide = max(x for x, _ in pts) - min(x for x, _ in pts)
            kind = "linear" if "A road runs" in alt else "clustered" if wide < 90 else "dispersed"
        else:
            kind = "long lots" if "long, narrow farms" in alt else "township and range" if "equal squares" in alt else "metes and bounds"
        col_ = 0 if p.startswith("Which survey") or p.startswith("Which rural") else 1 if "best explains" in p else 2
        return topics_aphug.RURAL[kind][col_]
    # ---- farm sizes
    if m := re.search(r"land was farmed in (\d{4})", p):
        a, b = map(num, by[m[1]])
        return a * b / 1000
    if i.caption.startswith("Farms in one country"):
        (n1, s1), (n2, s2) = (map(num, r[1:]) for r in i.rows)
        if n2 * s2 < 0.75 * n1 * s1:
            return "A large part of the farmland passed out of farming"
        return "Large commercial farms took over" if n2 < n1 else "Large estates were broken up"
    if "less does the large farm spend" in p:
        a, b = (num(r[2]) / num(r[1]) + num(r[3]) for r in i.rows)
        return a - b
    # ---- exports
    if i.caption.startswith("The main export of five countries"):
        if "fell by half" in p:
            return best(col(2))
        loss = {r[0]: num(r[2]) * num(r[3]) / 100 for r in i.rows}
        if m := re.search(r"^(Country \w) sold as much", p):
            return loss[m[1]]
        return best(loss)
    # ---- stores and food
    if "food desert if" in p:
        hit = {r[0]: num(r[3]) for r in i.rows if num(r[1]) >= 20 and num(r[2]) > 1}
        return sum(hit.values()) if "How many people" in p else next(iter(hit)) if len(hit) == 1 else None
    if "hardest time buying fresh food" in p:
        return best({r[0]: num(r[1]) * num(r[2]) for r in i.rows})
    # ---- cities
    if i.caption.startswith("Five large cities"):
        a, b = col(1), col(2)
        if "became a megacity" in p:
            return next(k for k in a if a[k] < 10 < b[k])
        if "metacity in 2025" in p:
            return next(k for k in b if b[k] > 20)
        where = {r[0]: r[3] for r in i.rows}
        mega0, mega = sum(v > 10 for v in a.values()), sum(v > 10 for v in b.values())
        ranked = sorted(a, key=lambda k: b[k] / a[k], reverse=True)
        truth = {"The two cities of the periphery grew by": {where[k] for k in ranked[:2]} == {"Periphery"}, "The two cities of the core grew by": {where[k] for k in ranked[:2]} == {"Core"},
                 "The largest city in 2025 was in a country of the periphery": where[best(b)] == "Periphery", "The largest city in 2025 was in a country of the core": where[best(b)] == "Core",
                 "The number of megacities among the five at least doubled": mega >= 2 * mega0, "The number of megacities among the five stayed": mega == mega0,
                 "The same city was the largest": best(a) == best(b), "All five cities grew by about the same": False}
        return lambda o: next(v for k, v in truth.items() if o.startswith(k))
    if i.caption.startswith("Homes and land"):
        per = {r[0]: num(r[1]) / num(r[2]) for r in i.rows}
        if m := re.search(r"housing density of (\w+),", p):
            return per[m[1]]
        if "most likely made up of" in p:
            return best(per, max if "towers" in p else min)
        m = re.search(r"needs ([\d,]+) new homes.*density of (\w+) instead of the density of (\w+)\?", p)
        return num(m[1]) / per[m[3]] - num(m[1]) / per[m[2]]
    if i.caption == "One neighborhood in two censuses":
        a, b = {r[0]: num(r[1]) for r in i.rows}, {r[0]: num(r[2]) for r in i.rows}
        if "is true?" in p:
            keys = {"median rent": "Median rent ($)", "college degree": "College degree (%)", "over 65": "Over 65 (%)", "stood empty": "Empty homes (%)", "population": "People (thousands)"}
            return lambda o: next((b[c] > a[c]) == (" rose" in o) for w, c in keys.items() if w in o)
        if "suggest happened" in p:
            if b["Median rent ($)"] > 1.8 * a["Median rent ($)"]:
                return "Wealthier newcomers"
            if b["Over 65 (%)"] > 1.8 * a["Over 65 (%)"]:
                return "Most residents stayed"
            return "Jobs and residents left" if b["People (thousands)"] < a["People (thousands)"] else "Many young families"
        return lambda o: bool(re.match(r"How do longtime|Why did some families|What do people like|Do neighbors still", o))
    if i.caption == "A model of a city":
        kind = next(k for k, sign in (("concentric zone", "concentric rings"), ("sector", "divided into sectors"), ("multiple nuclei", "Five separate circles"), ("Latin American", "a strip of shops|A strip of shops"), ("galactic", "A highway circles")) if re.search(sign, alt))
        return topics_aphug.CITY[kind][0 if "Which model" in p else 1 if "Which idea" in p else 2 if "limitation" in p else 3]
    # ---- income, work, trade
    if "What is the gross national income of" in p:
        g, a, b = map(num, by[re.search(r"of (Country \w)\?", p)[1]])
        return g + a - b
    if "per capita the highest" in p:
        return best({r[0]: num(r[1]) / num(r[2]) for r in i.rows})
    if "foreign companies most likely own" in p:
        return best({r[0]: num(r[3]) / num(r[1]) for r in i.rows})
    if i.caption == "Women in one country whose income per person tripled":
        work, pay, seats = ((num(r[1]), num(r[2])) for r in i.rows)
        if "By how much" in p:
            a, b = work if "in paid work" in p else pay if "women's pay" in p else seats
            return b - a
        truth = {"Women's pay and seats rose, but few more": pay[1] > pay[0] and seats[1] > seats[0] + 5 and 0 < work[1] - work[0] <= 3,
                 "Women gained ground at work but hardly any": work[1] > work[0] + 5 and seats[1] < seats[0] + 5, "More women earned wages, though": work[1] > work[0] and pay[1] < 100,
                 "Once the country had grown rich, women were paid as much": pay[1] >= 100, "Women held half of the seats": seats[1] >= 50, "Women lost ground": pay[1] < pay[0] and seats[1] < seats[0]}
        return lambda o: next(v for k, v in truth.items() if o.startswith(k))          # one option true, all of the others false
    if "high income alone does not bring equality" in p:
        rich = [r for r in i.rows if num(r[1]) > 30]
        return min(rich, key=lambda r: num(r[2]) + num(r[3]))[0]
    if m := re.search(r"Country A has (\w+) to sell and needs (\w+)\.", p):
        return "Country " + next(r[0] for r in i.rows if r[1].lower() == m[2] and r[2].lower() == m[1])
    if i.caption == "Hours of work needed to make one crate":
        x, y = (h.lower() for h in i.heads[1:])
        t = {r[0]: (num(r[1]), num(r[2])) for r in i.rows}
        if m := re.search(r"In (Country \w), how many crates of (\w+) must be given up to make one more crate of (\w+)", p):
            hours = dict(zip((x, y), t[m[1]]))
            return hours[m[3]] / hours[m[2]]
        cost = {c: v[0] / v[1] for c, v in t.items()}
        a, b = (x, y) if cost["Country A"] < cost["Country B"] else (y, x)
        return f"Country A should export {a} and Country B {b}"
    if i.caption == "Cost of moving one ton of goods":
        cost = lambda k, km: num(by[k][0]) + num(by[k][1]) * km
        if m := re.search(r"on a (\w+) and move it (\d+) km", p):
            return cost(m[1].capitalize(), int(m[2]))
        if m := re.search(r"one ton ([\d,]+) km, and why", p):
            k = best({r[0]: cost(r[0], num(m[1])) for r in i.rows}, min)
            return lambda o: o.startswith(k + ", because") and "always" not in o
        m = re.search(r"is (\d+) km inland by train\. It takes (\d) tons", p)
        return (int(m[2]) - 1) * cost("Train", int(m[1]))
    if i.caption.startswith("Five plans for a town"):
        total = {r[0]: num(r[1]) * (1 + num(r[2])) for r in i.rows}
        if "add the most jobs" in p:
            return "The " + best(total).lower()
        k = next(r[0] for r in i.rows if "the " + r[0].lower() in p)
        return total[k] - num(by[k][0]) if "besides its own" in p else total[k]


def draws(fn, tier, n, seed="solve"):
    rng = random.Random(f"{seed}/{fn.__name__}/{tier}")
    for _ in range(n):
        yield registry.run_family(ap_core.retrying(fn), rng, tier)


class ComputedAnswers(unittest.TestCase):
    def setUp(self):
        util.set_option_count(5)
        self.addCleanup(util.set_option_count, 4)

    def test_every_draw_is_worked_out_again(self):
        from tools.tests.test_ap_data import Item, agrees
        for _skill, fn, _count in topics_aphug.COURSE["aphug"]:
            for tier in ("easy", "medium", "hard"):
                solved = 0
                for body in draws(fn, tier, 60):
                    item = Item(body)
                    self.assertEqual(len(set(item.options)), 5, item.options)
                    want = rules(item)
                    if want is None:
                        continue
                    solved += 1
                    with self.subTest(family=fn.__name__, tier=tier):
                        self.assertTrue(agrees(want, item), f"{item.prompt}\n{item.rows}\nkeyed {item.right!r}; worked out {want!r}; options {item.options}")
                self.assertGreaterEqual(solved, 55, f"{fn.__name__}/{tier}")


class HandWritten(unittest.TestCase):
    SETS = topics_aphug_sets.SETS["aphug"]
    QUESTIONS = [(s["id"], q) for s in SETS for q in s["questions"]]

    def test_five_options_with_a_note_each(self):
        for name, (_skill, _sub, prompt, right, wrong, why) in self.QUESTIONS:
            with self.subTest(name=name):
                self.assertEqual(len(wrong), 4)
                self.assertEqual(len({right, *(w for w, _ in wrong)}), 5)
                self.assertEqual(len({n for _, n in wrong}), 4, "two wrong answers have the same note")
                self.assertTrue(all(len(n) > 15 for _, n in wrong) and len(why) > 30)

    def test_length_does_not_point_to_the_answer(self):
        longest = shortest = 0
        for _name, (_s, _u, _p, right, wrong, _w) in self.QUESTIONS:
            sizes = [len(w) for w, _ in wrong]
            longest += len(right) > max(sizes)
            shortest += len(right) < min(sizes)
        self.assertLess(longest / len(self.QUESTIONS), 0.27)
        self.assertLess(shortest / len(self.QUESTIONS), 0.27)

    def test_tables_fit_a_phone(self):
        """The estimate of test_ap_data.ShapeTests: 8.2 pixels a letter in a header, 7.4 in a cell, 18 a column."""
        for s in self.SETS:
            t = (s["source"] or {}).get("table")
            if t:
                cols = zip(t["headers"], *t["rows"])
                with self.subTest(name=s["id"]):
                    self.assertLessEqual(sum(max(8.2 * len(h), *(7.4 * len(c) for c in cells)) + 18 for h, *cells in cols), 330)

    def test_enough_sets_of_three_for_a_practice_test(self):
        three = [s for s in topics.build_sets("aphug", 5) if len(s["questions"]) == 3]
        self.assertGreaterEqual(len(three), 24)                    # six tests of four sets without a repeat

    def test_urban_rents_are_read_right(self):
        lines = {ln["label"]: ln["points"] for ln in topics_aphug_sets._LAND["figure"]["lines"]}

        def at(points, x):
            (a, b), (c, d) = points[0], points[-1]
            return b + (d - b) * (x - a) / (c - a) if x <= c else 0
        self.assertEqual({k: round(at(v, 4)) for k, v in lines.items()}, {"Stores and offices": 20, "Apartments": 36, "Houses with yards": 22})


if __name__ == "__main__":
    unittest.main()
