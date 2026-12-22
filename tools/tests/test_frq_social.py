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
                        if re.search(r"\bDraw\b|[Oo]n your graph|On the grower", p["prompt"]))
            self.assertTrue(6 <= drawn <= 10, (exam, drawn))

    def test_figures_and_plain_text(self):
        for tasks in S.ITEMS.values():
            for t in tasks:
                for p in pieces(t.get("stimulus")):
                    if p["type"] == "figure":
                        self.assertEqual(figures.validate(p["figure"]), [])
                        self.assertTrue(p["figure"]["alt"])
                self.assertNotRegex(repr(t), r"\*\*|\\\\\(|—|  +[a-z]")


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
