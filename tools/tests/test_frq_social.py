"""Free-response tasks of the social-science exams: shapes, points, minutes, and every number worked again.

The numbers are read out of the text the student sees, so a change to a prompt that is not carried
into its answer fails here.
"""
import math
import re
import unittest

from . import helpers  # noqa: F401  puts tools/ on sys.path
from content_gen import figures, free_response
from content_gen import frq_social as S

SKILLS = {"apmacro": {"mac_basics", "mac_gdp", "mac_indicators", "mac_adas", "mac_fiscal", "mac_money", "mac_assets", "mac_monetary",
                      "mac_graphs", "mac_longrun", "mac_trade"},
          "apmicro": {"mic_basics", "mic_markets", "mic_graphs", "mic_elasticity", "mic_production", "mic_costs", "mic_competition",
                      "mic_imperfect", "mic_factors", "mic_failure", "mic_policy"},
          "appsych": {"psy_memory", "psy_social", "psy_health", "psy_research"},
          "aphug": {"hug_governance", "hug_population", "hug_urban", "hug_development"}}


def task(id):
    return next(t for tasks in S.ITEMS.values() for t in tasks if t["id"] == id)


def points(t):
    return sum(r["points"] for p in t["parts"] for r in p["rubric"])


def part(id, label):
    return next(p for p in task(id)["parts"] if p["label"] == label)


def pieces(stim):
    if stim:
        yield stim
        for p in stim.get("parts", []):
            yield from pieces(p)


def seen(id):
    """All the prose of a task's stimulus."""
    return " ".join(p.get("text", "") for p in pieces(task(id).get("stimulus")))


def find(pattern, text):
    m = re.search(pattern, text)
    if not m:
        raise AssertionError(f"{pattern!r} not in {text!r}")
    got = [float(g.replace(",", "").replace("−", "-")) for g in m.groups()]
    return got[0] if len(got) == 1 else got


def p_value(t):
    """Two-sided, by the normal curve: close enough for the samples here (94 degrees of freedom and up)."""
    return math.erfc(abs(t) / math.sqrt(2))


class Shape(unittest.TestCase):
    def test_validator(self):
        for exam, tasks in S.ITEMS.items():
            self.assertEqual(free_response.problems(exam, tasks, SKILLS[exam]), [])

    def test_one_section_and_one_more(self):
        shape = lambda exam: [(points(t), t["minutes"]) for t in S.ITEMS[exam]]
        for exam in ("apmacro", "apmicro"):
            self.assertEqual(shape(exam), [(10, 30), (5, 15), (5, 15), (10, 30)])
            self.assertTrue(all(t["calculator"] for t in S.ITEMS[exam]))
        self.assertEqual(shape("appsych"), [(7, 25), (7, 45), (7, 25)])
        self.assertEqual(shape("aphug"), [(7, 25)] * 4)
        for exam, minutes, n in (("apmacro", 60, 3), ("apmicro", 60, 3), ("appsych", 70, 2), ("aphug", 75, 3)):
            self.assertEqual(sum(t["minutes"] for t in S.ITEMS[exam][:n]), minutes)

    def test_parts(self):
        per_part = lambda t: [(p["label"], len(p["rubric"])) for p in t["parts"]]
        for t in S.HUG:
            self.assertEqual(per_part(t), [(x, 1) for x in "ABCDEFG"])
        for t in (S.PSYCH[0], S.PSYCH[2]):
            self.assertEqual(per_part(t), [("A", 1), ("B", 1), ("C", 1), ("D", 1), ("E", 1), ("F", 2)])
        self.assertEqual(per_part(S.PSYCH[1]), [("A", 1), ("B(i)", 1), ("B(ii)", 2), ("C(i)", 1), ("C(ii)", 2)])

    def test_stimuli_of_human_geography(self):
        shown = [sum(p["type"] in ("figure", "table") for p in pieces(t.get("stimulus"))) for t in S.HUG]
        self.assertEqual(shown, [0, 1, 2, 2])

    def test_graphs_are_30_to_50_percent_of_an_economics_section(self):
        for exam in ("apmacro", "apmicro"):
            drawn = sum(points({"parts": [p]}) for t in S.ITEMS[exam][:3] for p in t["parts"]
                        if re.search(GRAPH, p["prompt"]))
            self.assertTrue(6 <= drawn <= 10, (exam, drawn))

    def test_figures_and_plain_text(self):
        for tasks in S.ITEMS.values():
            for t in tasks:
                for p in pieces(t.get("stimulus")):
                    if p["type"] == "figure":
                        self.assertEqual(figures.validate(p["figure"]), [])
                        self.assertTrue(p["figure"]["alt"])
                self.assertNotRegex(repr(t), r"\*\*|\\\\\(|—|  +[a-z]")

    def test_sentences_have_spaces_between_them(self):
        for tasks in S.ITEMS.values():
            for t in tasks:
                for p in t["parts"]:
                    for words in [p["answer"], *(r["text"] for r in p["rubric"])]:
                        self.assertNotRegex(words, r"[a-z)][.,;][A-Za-z“]", (t["id"], p["label"]))


class Economics(unittest.TestCase):
    def test_norvania(self):
        gap, mpc = find(r"\$(\d+) billion below.*consume is ([\d.]+\d)", seen("long-recession-spending"))
        g = gap * (1 - mpc)
        self.assertAlmostEqual(sum(g * mpc ** k for k in range(200)), gap)      # round by round
        self.assertIn(f"= ${g:g} billion", part("long-recession-spending", "B(i)")["answer"])
        self.assertIn(f"${g * mpc:g} billion", part("long-recession-spending", "B(ii)")["answer"])
        self.assertAlmostEqual(mpc / (1 - mpc), 3)

    def test_real_rate(self):
        p = part("short-ample-reserves", "D")
        old, new, inflation = find(r"from ([\d.]+)% to ([\d.]+)%\. Expected inflation is ([\d.]+)%", p["prompt"])
        self.assertTrue(p["answer"].endswith(f"= {new - inflation:g}%."))
        self.assertEqual((new - old, old - inflation), (1.5, 2))                # the two slips the guide names

    def test_tavara(self):
        rows = {r[0]: float(r[1].split()[0].rstrip("%")) for r in task("short-phillips-tavara")["stimulus"]["table"]["rows"]}
        e, u, out = rows["Employed"], rows["Unemployed"], rows["Adults not in labor force"]
        rate = 100 * u / (e + u)
        self.assertEqual(rate, 5)
        self.assertEqual((round(100 * u / (e + u + out), 1), round(100 * u / e, 1)), (3.1, 5.3))
        self.assertLess(rate, rows["Natural unemployment rate"])                # so inflation is above what was expected
        self.assertGreater(rows["Actual inflation"], rows["Expected inflation"])
        self.assertEqual(round(100 * (1 - 1.03 / 1.05)), 2)

    def test_ostria(self):
        rr = find(r"ratio is (\d+)%", seen("long-energy-shock")) / 100
        p = part("long-energy-shock", "D")
        buys = find(r"buys \$(\d+) billion", p["prompt"])
        self.assertAlmostEqual(sum(buys * (1 - rr) ** k for k in range(500)), 60)
        self.assertIn("= $60 billion", p["answer"])

    def test_ferry(self):
        q, price, atc = find(r"carries (\d+) passengers.*\$(\d+), and.*is \$(\d+)", part("long-ferry-monopoly", "C")["prompt"])
        profit = q * price - q * atc
        fee = find(r"fee of \$(\d+)", part("long-ferry-monopoly", "D(i)")["prompt"])
        self.assertEqual((profit, profit - fee), (1200, 700))
        self.assertIn("$1,200 a day", part("long-ferry-monopoly", "C")["answer"])
        self.assertIn("$700 a day", part("long-ferry-monopoly", "D(ii)")["answer"])
        self.assertIn(f"${q * price:,.0f} − ${q * atc:,.0f}", part("long-ferry-monopoly", "C")["rubric"][0]["text"])

    def test_frames(self):
        price, wage = find(r"for \$(\d+) each.*for \$(\d+) a day", seen("short-hiring-frames"))
        profit = [price * f - wage * w for w, f in zip(S.WORKERS, S.FRAMES)]
        self.assertEqual([w for w in S.WORKERS if profit[w] == max(profit)], [4])
        self.assertEqual(profit[3:6], [110, 120, 110])
        self.assertIn("$120, against $110 with three or five", part("short-hiring-frames", "B")["rubric"][0]["text"])
        self.assertEqual(S.FRAMES[3] - S.FRAMES[2], 20)
        self.assertEqual([price * (S.FRAMES[k] - S.FRAMES[k - 1]) for k in (4, 5)], [80, 60])
        self.assertEqual(round(S.FRAMES[3] / 3, 1), 21.3)

    def test_fertilizer(self):
        harm, qm, qs = find(r"\$(\d+) for each bag.*action ([\d,]+) bags.*quantity is ([\d,]+) bags", seen("short-fertilizer-lake"))
        self.assertEqual((harm * qs, harm * qm), (240000, 300000))
        self.assertIn("= $240,000", part("short-fertilizer-lake", "C")["answer"])
        # straight lines through the two equilibria: a steeper demand gives a smaller cut from the same tax
        cut = lambda demand, supply: harm / (demand + supply)
        supply = .0002
        demand = harm / (qm - qs) - supply
        self.assertGreater(demand, 0)
        self.assertLess(cut(2 * demand, supply), cut(demand, supply))

    def test_tulips(self):
        rise, fall = find(r"rises by (\d+)%.*falls by (\d+)%", part("long-tulip-losses", "D(i)")["prompt"])
        self.assertEqual(fall / rise, .4)
        self.assertEqual(rise / fall, 2.5)
        self.assertGreater((1 + rise / 100) * (1 - fall / 100), 1)


GRAPH = r"\bDraw\b|[Oo]n your graph|On your market graph|On the grower"
GRAPH_PARTS = [(t["id"], p["label"]) for exam in ("apmacro", "apmicro") for t in S.ITEMS[exam] for p in t["parts"] if re.search(GRAPH, p["prompt"])]


class Drawing:
    """A graph read back from the figure: named curves as polylines, named places on the axes."""

    def __init__(self, fig):
        self.fig = fig
        self.x = {t["label"]: t["value"] for t in fig["x_ticks"]}
        self.y = {t["label"]: t["value"] for t in fig["y_ticks"]}
        self.lines = {ln["label"]: ln["points"] for ln in fig["lines"] if ln.get("label")}
        self.arrows = [ln["points"] for ln in fig["lines"] if ln.get("arrows")]

    def at(self, name, x):
        pts = self.lines[name]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x0 <= x <= x1 and x1 > x0:
                return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        raise AssertionError(f"{name} does not reach {x}")

    def slope(self, name):
        (x0, y0), (x1, y1) = self.lines[name][0], self.lines[name][-1]
        return y1 - y0 if x0 != x1 else None


def drawings(id, label):
    return [Drawing(p["figure"]) for p in pieces(part(id, label)["answer_stimulus"]) if p["type"] == "figure"]


class EconomicsGraphs(unittest.TestCase):
    def cross(self, g, a, b, x, y=None):
        """Curves a and b meet above the named place x, at the height of the named place y."""
        self.assertAlmostEqual(g.at(a, g.x[x]), g.at(b, g.x[x]), delta=.05)
        if y:
            self.assertAlmostEqual(g.at(a, g.x[x]), g.y[y], delta=.05)

    def wall(self, g, name, x):
        """A vertical curve that stands at the named place on the axis."""
        self.assertEqual({p[0] for p in g.lines[name]}, {g.x[x]})

    def test_every_graph_part_has_a_drawing_and_no_other(self):
        self.assertEqual(len(GRAPH_PARTS), 17)
        have = [(t["id"], p["label"]) for tasks in S.ITEMS.values() for t in tasks for p in t["parts"] if "answer_stimulus" in p]
        self.assertEqual(have, GRAPH_PARTS)

    def test_figures(self):
        for where in GRAPH_PARTS:
            for g in drawings(*where):
                self.assertEqual(figures.validate(g.fig), [], where)
                self.assertTrue(g.fig["x_label"] and g.fig["y_label"])
                words = list(g.lines) + [t for t in [*g.x, *g.y] if t != "0"]
                for w in words:
                    self.assertIn(w, g.fig["alt"], where)                       # nothing drawn goes unsaid
                    self.assertLessEqual(len(w), 11, where)
                for w in g.y:                                                   # room beside the axis title
                    self.assertLessEqual(figures.text_width(w, 10.5, False), 22, w)
                xs = sorted(g.x.values())
                self.assertTrue(all(b - a >= .09 * g.fig["x_max"] for a, b in zip(xs, xs[1:])), where)

    def test_recession(self):
        g, = drawings("long-recession-spending", "A")
        self.assertLess(g.slope("AD"), 0)
        self.assertGreater(g.slope("SRAS"), 0)
        self.cross(g, "AD", "SRAS", "Y1", "PL1")
        self.wall(g, "LRAS", "Yf")
        self.assertGreater(g.x["Yf"], g.x["Y1"])

    def test_loanable_funds(self):
        g, = drawings("long-recession-spending", "C")
        self.cross(g, "D1", "S", "Q1", "r1")
        self.cross(g, "D2", "S", "Q2", "r2")
        self.assertGreater(g.y["r2"], g.y["r1"])
        (a, b), = g.arrows
        self.assertGreater(b[0], a[0])

    def test_reserves(self):
        g, = drawings("short-ample-reserves", "B")
        self.wall(g, "SR", "Q1")
        self.assertGreater(g.y["PR2"], g.y["PR1"])
        for name, rate in (("DR1", "PR1"), ("DR2", "PR2")):
            start, bend, end = g.lines[name]
            self.assertGreater(start[1], bend[1])
            self.assertEqual((bend[1], end[1]), (g.y[rate], g.y[rate]))
            self.assertTrue(bend[0] < g.x["Q1"] < end[0])                        # ample: supply crosses the flat part
        (a, b), = g.arrows
        self.assertGreater(b[1], a[1])

    def test_phillips(self):
        g, = drawings("short-phillips-tavara", "B")
        self.wall(g, "LRPC", "6.5%")
        self.assertLess(g.slope("SRPC"), 0)
        self.assertAlmostEqual(g.at("SRPC", g.x["6.5%"]), g.y["3%"], delta=.01)
        x, = g.fig["points"]
        self.assertEqual((x["x"], x["y"], x["label"]), (5, 5, "X"))
        self.assertAlmostEqual(g.at("SRPC", 5), 5, delta=.01)
        for axis in (g.x, g.y):                                                 # the axes are to scale
            for name, value in axis.items():
                self.assertEqual(float(name.rstrip("%")), value)

    def test_energy_shock(self):
        g, = drawings("long-energy-shock", "A")
        self.cross(g, "AD", "SRAS1", "Yf", "PL1")
        self.wall(g, "LRAS", "Yf")
        self.cross(g, "AD", "SRAS2", "Y2", "PL2")
        self.assertGreater(g.y["PL2"], g.y["PL1"])
        self.assertLess(g.x["Y2"], g.x["Yf"])
        (a, b), = g.arrows
        self.assertLess(b[0], a[0])

    def test_money_market(self):
        g, = drawings("long-energy-shock", "C(ii)")
        for ms, m, i in (("MS1", "M1", "i1"), ("MS2", "M2", "i2")):
            self.wall(g, ms, m)
            self.assertAlmostEqual(g.at("MD", g.x[m]), g.y[i], delta=.01)
        self.assertGreater(g.x["M2"], g.x["M1"])
        self.assertLess(g.y["i2"], g.y["i1"])
        (a, b), = g.arrows
        self.assertGreater(b[0], a[0])

    def test_ferry(self):
        one, two, three, four = (drawings("long-ferry-monopoly", f"A({n})")[0] for n in ("i", "ii", "iii", "iv"))
        for g in (one, two, three, four):
            self.cross(g, "MR", "MC", "Qm")
            self.assertEqual(g.lines["MR"][0], g.lines["D"][0])
            self.assertLess(g.at("MR", 2), g.at("D", 2))
        for g in (two, three, four):
            self.assertAlmostEqual(g.at("D", g.x["Qm"]), g.y["Pm"], delta=.01)
        for g in (three, four):
            self.assertAlmostEqual(g.at("ATC", g.x["Qm"]), g.y["C"], delta=.05)
            self.assertLess(g.y["C"], g.y["Pm"])
            low = min(g.lines["ATC"], key=lambda p: p[1])
            self.assertAlmostEqual(g.at("MC", low[0]), low[1], delta=.05)
            r, = g.fig["regions"]
            self.assertEqual({tuple(p) for p in r["points"]}, {(x, y) for x in (0, g.x["Qm"]) for y in (g.y["C"], g.y["Pm"])})
        self.cross(four, "MC", "D", "Qs")
        self.assertGreater(four.x["Qs"], four.x["Qm"])
        self.assertNotIn("Pm", one.y)                                           # a drawing does not give away the next part
        self.assertNotIn("ATC", two.lines)
        self.assertNotIn("Qs", three.x)

    def test_hiring(self):
        market, shop = drawings("short-hiring-frames", "D")
        self.cross(market, "DL", "SL", "L1", "$70")
        self.assertGreater(market.slope("SL"), 0)
        self.cross(shop, "MRP", "SL = MFC", "4", "$70")
        self.assertEqual(shop.slope("SL = MFC"), 0)
        self.assertLess(shop.slope("MRP"), 0)
        self.assertEqual(shop.y["$70"], market.y["$70"])

    def test_fertilizer(self):
        g, = drawings("short-fertilizer-lake", "A")
        self.cross(g, "D = MSB", "S = MPC", "Qm", "Pm")
        self.cross(g, "D = MSB", "MSC", "Qs", "Ps")
        self.assertEqual((g.x["Qs"], g.x["Qm"]), (4, 5))                         # 40,000 and 50,000 bags, in ten thousands
        for x in (1, 4, 7):
            self.assertAlmostEqual(g.at("MSC", x) - g.at("S = MPC", x), 6)

    def test_tulips(self):
        market, first = drawings("long-tulip-losses", "A(i)")
        self.cross(market, "D", "S1", "Q1", "P1")
        growers = [first] + [drawings("long-tulip-losses", f"A({n})")[0] for n in ("ii", "iii", "iv")]
        for g in growers:
            self.assertEqual({p[1] for p in g.lines["P1 = MR = D"]}, {market.y["P1"]})
        for g in growers[1:]:
            self.cross(g, "MC", "P1 = MR = D", "q1")
        for g in growers[2:]:
            q = g.x["q1"]
            self.assertTrue(g.at("AVC", q) < g.y["P1"] < g.at("ATC", q))
            for name, bottom in (("AVC", 5), ("ATC", 7.5)):                      # MC passes through both lowest points
                low = min(p[1] for p in g.lines[name])
                self.assertAlmostEqual(g.at(name, bottom), low, delta=.02)
                self.assertAlmostEqual(g.at("MC", bottom), low, delta=.05)
        last = growers[3]
        r, = last.fig["regions"]
        self.assertEqual({tuple(p) for p in r["points"]}, {(x, y) for x in (0, last.x["q1"]) for y in (last.y["P1"], last.y["C"])})
        self.assertAlmostEqual(last.at("ATC", last.x["q1"]), last.y["C"], delta=.05)
        after, = drawings("long-tulip-losses", "C(ii)")
        self.cross(after, "D", "S1", "Q1", "P1")
        self.cross(after, "D", "S2", "Q2", "P2")
        self.assertGreater(after.y["P2"], after.y["P1"])
        self.assertLess(after.x["Q2"], after.x["Q1"])
        self.assertAlmostEqual(after.y["P2"], min(p[1] for p in last.lines["ATC"]), delta=.02)   # long run: zero profit
        (a, b), = after.arrows
        self.assertLess(b[0], a[0])


class Psychology(unittest.TestCase):
    def test_words_study(self):
        text = seen("aaq-clinic-words")
        for rows in S.WORDS_GROUPS.values():
            self.assertEqual(sum(n for _, n in rows), 96)
        n = 48
        self.assertEqual(2 * n, 96)
        m1, s1, m2, s2 = find(r"one-session group \(M = ([\d.]+), SD = ([\d.]+)\) and.*?M = ([\d.]+), SD = ([\d.]+)", text)
        self.assertEqual([m1, m2], [S.WORDS_MEANS["Next day"][g] for g in ("One session", "Four sessions")])
        self.assertEqual(round(p_value((m1 - m2) / math.sqrt((s1 ** 2 + s2 ** 2) / n)), 2), .12)
        m1, s1, m2, s2 = find(r"recalled more words \(M = ([\d.]+), SD = ([\d.]+)\) than the one-session group \(M = ([\d.]+), SD = ([\d.]+)", text)
        self.assertEqual([m2, m1], [S.WORDS_MEANS["3 weeks later"][g] for g in ("One session", "Four sessions")])
        self.assertLess(p_value((m1 - m2) / math.sqrt((s1 ** 2 + s2 ** 2) / n)), .001)
        self.assertEqual((round(m1 - s1), round(m1 + s1)), (15, 27))

    def _r(self, r, n):
        return p_value(r * math.sqrt((n - 2) / (1 - r * r)))

    def test_correlations(self):
        n = 412
        self.assertIn(f"{n} adults", seen("ebq-saving-water"))
        self.assertLess(self._r(.41, n), .001)
        self.assertEqual(round(self._r(.09, n), 2), .07)
        self.assertEqual(round(self._r(-.09, 214), 2), .19)
        self.assertLess(self._r(-.46, 214), .001)

    def test_teacher_table_fits_the_correlation(self):
        t = next(p for p in pieces(task("aaq-teacher-support")["stimulus"]) if p["type"] == "table")["table"]
        n = [int(r[1]) for r in t["rows"]]
        self.assertEqual((sum(n), 158 + 56, 131 + 83), (214, 214, 214))
        # outer thirds of a normal variable lie 1.09 SD from its mean, so stress differs by 2(1.09)r SDs
        sd = (float(t["rows"][0][2]) - float(t["rows"][2][2])) / (2 * 1.09 * .46)
        self.assertTrue(5 < sd < 8, sd)                                         # believable on a scale from 0 to 40

    def test_water_tables(self):
        letters, credits = [p["table"]["rows"] for p in pieces(task("ebq-saving-water")["stimulus"]) if p["type"] == "table"]
        self.assertEqual([r[1] for r in letters], ["−1%", "−3%", "−9%"])
        self.assertIn("9% less", part("ebq-saving-water", "B(i)")["answer"])
        self.assertIn("3% less", part("ebq-saving-water", "B(i)")["answer"])
        self.assertEqual(credits, [["Credit", "−12%", "−1%"], ["No credit", "−2%", "−2%"]])


class HumanGeography(unittest.TestCase):
    def test_pyramid(self):
        both = {age: round(m + f, 1) for age, m, f in S.PYRAMID}
        self.assertAlmostEqual(sum(both.values()), 100)
        self.assertEqual((both["0–9"], both["50–59"]), (7.0, 15.2))
        self.assertEqual(round(both["60–69"] + both["70–79"] + both["80+"]), 34)
        young = [both[a] for a in ("50–59", "40–49", "30–39", "20–29", "10–19", "0–9")]
        self.assertEqual(young, sorted(young, reverse=True))

    def test_carrow(self):
        for col in (1, 2):
            self.assertEqual(sum(r[col] for r in S.CARROW), 100)
        self.assertEqual(max(S.CARROW, key=lambda r: r[2])[0], "10–20 miles")
        at = lambda year, miles: S.DENSITY[year][S.DISTANCE.index(miles)]
        self.assertEqual([at("1960", 1), at("2020", 1), at("1960", 15), at("2020", 15), at("2020", 20)], [16, 10, 1, 5, 3])

    def test_countries(self):
        for i in range(3):
            self.assertEqual(sum(v[i] for v in S.JOBS.values()), 100)
        rows = next(p for p in pieces(task("two-stimuli-development")["stimulus"]) if p["type"] == "table")["table"]["rows"]
        income, gii, tfr = [[float(x.replace(",", "")) for x in r[1:]] for r in rows[:3]]
        self.assertEqual(income, sorted(income))
        self.assertEqual(gii, sorted(gii, reverse=True))
        self.assertEqual(tfr, sorted(tfr, reverse=True))


if __name__ == "__main__":
    unittest.main()
