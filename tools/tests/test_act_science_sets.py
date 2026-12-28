"""ACT Science passage sets (act_science_sets.py): their shape, the numbers the keyed
answers rest on, and the practice test's rule for dealing them.

Run from the repo root:  python3 -m unittest tools.tests.test_act_science_sets
"""
from __future__ import annotations

import collections
import json
import math
import unittest

import jsonschema
import yaml

from tools.tests import helpers
from content_gen import act_science_sets as S, act_science_sets2 as S2, act_science_sets3 as S3, util

BY_ID = {s["id"]: s for s in S.SETS}


def column(sset, table, header):
    t = S.tables(sset)[table]
    i = t["headers"].index(header)
    return [float(row[i].replace("−", "-")) for row in t["rows"]]


def right(sset, n):
    q = sset["questions"][n - 1]
    return q[3][q[4]]


class ShapeTests(unittest.TestCase):
    def test_kinds_and_sizes(self):
        """In the test's proportions, two Data Representation to three Research Summaries to one
        Conflicting Viewpoints, enough for three sections without a repeat; six questions each; at least two tables except where the passage
        is an argument between two students."""
        kinds = collections.Counter(s["kind"] for s in S.SETS)
        self.assertEqual(dict(kinds), {"DR": 6, "RS": 9, "CV": 3})
        # ACT puts one to three engineering passages in every form
        self.assertGreaterEqual(sum(S3.ENGINEERING in s.get("tags", ()) for s in S.SETS), 2)
        for sset in S.SETS:
            self.assertEqual(len(sset["questions"]), 6, sset["id"])
            self.assertEqual(sset["parts"][0]["type"], "passage", sset["id"])
            shown = [p for p in sset["parts"] if p["type"] in ("table", "figure")]
            self.assertGreaterEqual(len(shown), 1 if sset["kind"] == "CV" else 2, sset["id"])
            self.assertGreaterEqual(len(sset["parts"]), 3, sset["id"])
            for t in S.tables(sset):
                self.assertTrue(t["caption"].startswith("Table "), sset["id"])
                for row in t["rows"]:
                    self.assertEqual(len(row), len(t["headers"]), sset["id"])

    def test_questions(self):
        for sset in S.SETS:
            letters = collections.Counter()
            for skill, subskill, prompt, options, ci, notes, why in sset["questions"]:
                self.assertEqual(len(options), 4, prompt)
                self.assertEqual(len(set(options)), 4, prompt)
                self.assertEqual(len(notes), 4, prompt)
                self.assertTrue(notes[ci].startswith("Correct."), prompt)
                self.assertEqual(sum(n.startswith("Correct.") for n in notes), 1, prompt)
                letters[ci] += 1
            self.assertLessEqual(max(letters.values()), 2, sset["id"])
            self.assertGreaterEqual(len(letters), 4, sset["id"])

    def test_some_questions_need_two_tables(self):
        """The point of a set: at least one question in each data set names both tables or
        both experiments."""
        for sset in S.SETS:
            if sset["kind"] == "CV":
                continue
            both = [q for q in sset["questions"]
                    if "Figure 1 and Table 1" in q[2] or "Table 1 and Figure 1" in q[2] or "Figures 1 and 2" in q[2]
                    or "Tables 1 and " in q[2] or "Tables 2 and 3" in q[2] or "Experiments 1 and 2" in q[2]
                    or "Experiment 1?" in q[2]
                    or "experiment or experiments" in q[2]]
            self.assertTrue(both, sset["id"])

    def test_subskills_exist(self):
        skills = yaml.safe_load((helpers.ROOT / "content" / "exams" / "act" / "skills.yaml").read_text())
        science = {s["id"]: {x["id"] if isinstance(x, dict) else x for x in s.get("subskills", [])}
                   for d in skills["domains"] if d["id"] == "science" for sec in d["sections"] for s in sec["skills"]}
        for sset in S.SETS:
            for skill, subskill, *_ in sset["questions"]:
                self.assertIn(subskill, science[skill], (sset["id"], subskill))
            if sset["kind"] == "CV":
                self.assertEqual({q[0] for q in sset["questions"]}, {"conflicting_viewpoints"})


class NumberTests(unittest.TestCase):
    """The arithmetic behind the keyed answers, recomputed from the tables."""

    def test_lake(self):
        s = BY_ID["lake-oxygen"]
        depth = column(s, 0, "Depth (m)")
        self.assertEqual(depth, column(s, 1, "Depth (m)"))
        july, january = column(s, 0, "DO (mg/L)"), column(s, 1, "DO (mg/L)")
        self.assertEqual(right(s, 1), f"{july[depth.index(9)]} mg/L")
        temps = column(s, 0, "Temp. (°C)")
        self.assertEqual(temps, sorted(temps, reverse=True))
        gaps = [round(b - a, 1) for a, b in zip(july, january)]
        self.assertEqual(right(s, 3), f"{int(depth[gaps.index(max(gaps))])} m")
        self.assertEqual(sorted(gaps).count(max(gaps)), 1)
        sat_t, sat = column(s, 2, "Temperature (°C)"), column(s, 2, "Saturation DO (mg/L)")
        self.assertEqual(sat, sorted(sat, reverse=True))
        # the published values for fresh water at sea level (docs/fact-checks.md)
        self.assertEqual(dict(zip(sat_t, sat)), {0: 14.6, 5: 12.8, 10: 11.3, 15: 10.1, 20: 9.1, 25: 8.3})
        value = float(right(s, 4).split()[0])
        self.assertEqual(value, 10.8)   # the published value at 12 degrees
        wrong = [float(o.split()[0]) for o in s["questions"][3][3] if o != right(s, 4)]
        self.assertTrue(all(not (sat[sat_t.index(15)] < w < sat[sat_t.index(10)]) for w in wrong))
        at24 = sat[sat_t.index(20)] + (sat[sat_t.index(25)] - sat[sat_t.index(20)]) * 4 / 5
        self.assertEqual(right(s, 5), f"{round(100 * july[0] / at24 / 25) * 25}%")
        self.assertLess(january[-1], sat[sat_t.index(5)] - 3)

    def test_planets(self):
        s = BY_ID["planets"]
        t = S.tables(s)[0]
        names = [row[0] for row in t["rows"]]
        period = column(s, 0, "Orbital period (yr)")
        self.assertEqual(right(s, 1), names[min(range(5), key=lambda i: abs(period[i] - 2))])
        self.assertEqual(column(s, 0, "Distance from Sun (AU)"), sorted(column(s, 0, "Distance from Sun (AU)")))
        self.assertEqual(period, sorted(period))
        temp = column(s, 0, "Mean temp. (°C)")
        self.assertGreater(temp[names.index("Venus")], temp[names.index("Mercury")])
        self.assertEqual(right(s, 6), f"{round(92 / 0.006, -3):,.0f}")

    def test_pendulum(self):
        s = BY_ID["pendulum"]
        length, period = column(s, 1, "Length (m)"), column(s, 1, "Period (s)")
        for l, p in zip(length, period):
            self.assertAlmostEqual(p, 2 * math.pi * math.sqrt(l / 9.81), delta=0.011)
        self.assertEqual(right(s, 3), str(round(period[length.index(1.0)] / period[length.index(0.25)])))
        self.assertEqual(right(s, 5), f"{period[length.index(0.5)]:.2f} s")
        masses = column(s, 0, "Period (s)")
        self.assertLessEqual(max(masses) - min(masses), 0.011)
        self.assertEqual(masses[1], period[length.index(1.0)])
        self.assertEqual(column(s, 2, "Period (s)")[1], period[length.index(1.0)])

    def test_yeast(self):
        s = BY_ID["yeast"]
        temp, gas = column(s, 0, "Temperature (°C)"), column(s, 0, "CO₂ collected (mL)")
        self.assertEqual(right(s, 1), f"{int(gas[temp.index(20)])} mL")
        peak = gas.index(max(gas))
        self.assertEqual(gas[:peak + 1], sorted(gas[:peak + 1]))
        self.assertEqual(gas[peak:], sorted(gas[peak:], reverse=True))
        conc, gas2 = column(s, 1, "Sucrose (%)"), column(s, 1, "CO₂ collected (mL)")
        # the trial shared by the two experiments has one result
        self.assertEqual(gas[temp.index(35)], gas2[conc.index(5)])
        self.assertEqual(gas2[conc.index(0)], 0)
        self.assertIn(f"{int(gas2[conc.index(10)])} mL and {int(gas2[conc.index(20)])} mL", right(s, 4))
        self.assertEqual(gas2[conc.index(20)] - gas2[conc.index(10)], 2)

    def test_insulation(self):
        s = BY_ID["insulation"]
        t = S.tables(s)[0]
        temps = column(s, 0, "Temp. after 30 min (°C)")
        names = [row[0] for row in t["rows"]]
        self.assertEqual(right(s, 1), names[temps.index(max(temps))] + ".")
        self.assertEqual(right(s, 2), f"{int(80 - temps[names.index('none')])}°C")
        thick, temps2 = column(s, 1, "Thickness of wool (cm)"), column(s, 1, "Temp. after 30 min (°C)")
        self.assertEqual(temps2, sorted(temps2))
        self.assertEqual(temps2[thick.index(1.0)], temps[names.index("wool")])
        self.assertLess(max(temps2), 80)

    def test_frogs(self):
        s = BY_ID["marsh-frogs"]
        year, frogs, ph = column(s, 0, "Year"), column(s, 0, "Adult frogs counted"), column(s, 0, "Water pH")
        self.assertEqual(frogs, sorted(frogs, reverse=True))
        self.assertEqual(ph, sorted(ph, reverse=True))
        early = frogs[year.index(2010)] - frogs[year.index(2014)]
        late = frogs[year.index(2014)] - frogs[year.index(2016)]
        self.assertEqual((early, late), (19, 125))
        self.assertIn("fell by 19", s["questions"][3][5][1])
        self.assertGreater(min(ph), 5.5)


class SecondBatchTests(unittest.TestCase):
    """The sets of act_science_sets2.py: every key that rests on a number, from the plotted data."""

    def test_graphs_show_the_data(self):
        """What the tests recompute from is what the figure draws."""
        drawn = {"drying-soils": S2.SOIL, "two-harbors": S2.TIDE, "duckweed": S2.DUCKWEED, "fizzing-tablets": S2.TABLET}
        for sid, data in drawn.items():
            fig = [p["figure"] for p in BY_ID[sid]["parts"] if p["type"] == "figure"][-1]
            self.assertEqual({ln["label"]: [y for _, y in ln["points"]] for ln in fig["lines"]}, data, sid)

    def test_soils(self):
        s, days = BY_ID["drying-soils"], S2.SOIL_DAYS
        self.assertEqual(right(s, 1), f"{S2.SOIL['Loam'][days.index(4)]}%")
        lost = {k: v[0] - v[-1] for k, v in S2.SOIL.items()}
        self.assertEqual(right(s, 2), max(lost, key=lost.get))
        sand = S2.SOIL["Sand"]
        drops = [a - b for a, b in zip(sand, sand[1:])]
        self.assertEqual(right(s, 3), f"Day {days[drops.index(max(drops))]} to day {days[drops.index(max(drops)) + 1]}")
        self.assertEqual(right(s, 4), f"day {next(d for d, w in zip(days, sand) if w <= S2.WILT['Sand'])}.")
        loam = S2.SOIL["Loam"]
        nxt = loam[-1] - (loam[-2] - loam[-1])
        self.assertTrue(10 < nxt < 15)
        usable = {k: v[0] - S2.WILT[k] for k, v in S2.SOIL.items()}
        self.assertEqual(max(S2.SOIL, key=lambda k: S2.SOIL[k][0]), "Clay")
        self.assertEqual(max(usable, key=usable.get), "Loam")

    def test_harbors(self):
        s, hours = BY_ID["two-harbors"], S2.TIDE_HOURS
        a, b = S2.TIDE["Harbor A"], S2.TIDE["Harbor B"]
        self.assertEqual(right(s, 1), f"{a[hours.index(6)]} m.")
        self.assertEqual((max(a) - min(a)) / (max(b) - min(b)), 4)
        self.assertEqual([k for k, v in S2.SHIPS.items() if v <= min(b)], ["Fishing boat", "Ferry"])
        self.assertTrue(max(b) < S2.SHIPS["Tanker"] <= a[hours.index(12)] and a[hours.index(6)] < S2.SHIPS["Tanker"])
        self.assertEqual(right(s, 5), f"{a[hours.index(30 - 12)]} m.")
        # the straight pieces from hour 3 to 6 and 6 to 9 cross at hours 4 and 8
        self.assertAlmostEqual(3 + 3 * (a[1] - b[1]) / ((a[1] - b[1]) - (a[2] - b[2])), 4)
        self.assertAlmostEqual(6 + 3 * (b[2] - a[2]) / ((b[2] - a[2]) + (a[3] - b[3])), 8)

    def test_block(self):
        s = BY_ID["sliding-block"]
        mass, force = column(s, 0, "Total mass (kg)"), column(s, 0, "Force (N)")
        for m, f in zip(mass, force):
            self.assertAlmostEqual(f, 0.3 * m * 9.8, delta=0.06)
        self.assertEqual(right(s, 2), f"{0.3 * 6 * 9.8:.1f} N.")
        self.assertEqual(right(s, 3), f"{mass[force.index(float(S2.FRICTION['Wood']))]:.0f} kg.")
        self.assertEqual(right(s, 4), f"{2 * float(S2.FRICTION['Carpet']):.1f} N.")
        area = column(s, 1, "Force (N)")
        self.assertLess(max(area) - min(area), 0.2)

    def test_duckweed(self):
        s = BY_ID["duckweed"]
        light, days = S2.DUCKWEED_LIGHT, S2.DUCKWEED_DAYS
        self.assertEqual(right(s, 1), f"{min(light, key=light.get).lower()} light.")
        self.assertEqual(right(s, 2), f"{S2.DUCKWEED['20 mg/L'][2] - S2.DUCKWEED['20 mg/L'][1]}.")
        same = [k for k, v in S2.DUCKWEED.items() if v[days.index(14)] == light["White"]]
        self.assertEqual([f"{k}." for k in same], [right(s, 3)])
        none = S2.DUCKWEED["0 mg/L"]
        steps = [b - a for a, b in zip(none, none[1:])]
        self.assertEqual(steps, sorted(steps, reverse=True))
        self.assertTrue(none[-1] < float(right(s, 6)) <= none[-1] + steps[-1])

    def test_tablets(self):
        s, temps = BY_ID["fizzing-tablets"], S2.TABLET_TEMPS
        whole, crushed = S2.TABLET["Whole"], S2.TABLET["Crushed"]
        self.assertEqual(right(s, 1), f"{whole[temps.index(30)]} s")
        drops = [a - b for a, b in zip(whole, whole[1:])]
        self.assertEqual(drops, sorted(set(drops), reverse=True))
        time = dict(zip(column(s, 0, "Water (mL)"), column(s, 0, "Time (s)")))
        self.assertEqual(right(s, 3), f"{temps[whole.index(time[100])]}°C.")
        self.assertLessEqual(max(time.values()) - min(time.values()), 2)
        self.assertEqual(right(s, 4), f"{crushed[temps.index(50)]} s.")

    def test_boulders(self):
        s = BY_ID["tanner-boulders"]
        size, far = column(s, 0, "Largest boulder (m)"), column(s, 0, "Distance from mountains (km)")
        self.assertEqual(far, sorted(far))
        self.assertGreater(size[-1], size[0])       # no fall with distance


class ThirdBatchTests(unittest.TestCase):
    """The sets of act_science_sets3.py: laws applied again, and every key from the printed tables."""

    def test_light(self):
        s = BY_ID["bending-light"]
        fig = next(p["figure"] for p in s["parts"] if p["type"] == "figure")
        lines = {ln["label"]: dict(ln["points"]) for ln in fig["lines"]}
        for name, n in {"Water": 1.33, "Glass": 1.52, "Diamond": 2.42}.items():    # published indexes
            for a, b in lines[name].items():
                self.assertAlmostEqual(n * math.sin(math.radians(b)), math.sin(math.radians(a)), delta=0.03)
        speed = {row[0]: float(row[1]) for row in S.tables(s)[0]["rows"]}
        self.assertEqual(right(s, 1), f"{lines['Glass'][60]}°.")
        water = list(lines["Water"].values())
        steps = [b - a for a, b in zip(water, water[1:])]
        self.assertEqual(steps, sorted(set(steps), reverse=True))
        self.assertEqual(sorted(speed, key=speed.get), sorted(lines, key=lambda k: lines[k][60]))
        self.assertTrue(speed["Diamond"] < 1.69 < speed["Glass"])
        self.assertEqual(right(s, 4), f"between {lines['Diamond'][60]}° and {lines['Glass'][60]}°.")
        self.assertTrue(lines["Diamond"][60] < math.degrees(math.asin(math.sin(math.radians(60)) / 1.77)) < lines["Glass"][60])
        self.assertEqual(right(s, 5), f"{3.00 / speed['Diamond']:.1f}.")
        self.assertLess(lines["Water"][80], 1.8 * lines["Water"][40])

    def test_snapdragons(self):
        s = BY_ID["snapdragons"]
        rows = {r[0]: [int(v) for v in r[1:]] for r in S.tables(s)[0]["rows"]}
        amount = [float(r[1]) for r in S.tables(s)[1]["rows"]]
        self.assertEqual([k[0] for k, v in rows.items() if v[2]], ["2", "4"])
        three = rows["3: red × pink"]
        mean = sum(n * a for n, a in zip(three, amount)) / sum(three)
        self.assertEqual(right(s, 2), f"{round(mean / 25) * 25}%.")
        two = rows["2: pink × pink"]
        self.assertEqual(right(s, 4), f"{round(400 * two[2] / sum(two) / 100) * 100}.")
        self.assertEqual([k for k, v in rows.items() if v[1] and not v[0] and not v[2]], ["1: red × white"])
        # the counts are such as chance gives around 1:2:1 and 1:1 (chi-square below the 5% point)
        for got, want in ((two, (1, 2, 1)), (three[:2], (1, 1)), (rows["4: pink × white"][1:], (1, 1))):
            each = [sum(got) * w / sum(want) for w in want]
            self.assertLess(sum((g - e) ** 2 / e for g, e in zip(got, each)), 3.84)

    def test_filter(self):
        s = BY_ID["muddy-water"]
        deep = {int(r[0]): (int(r[1]), float(r[2])) for r in S.tables(s)[0]["rows"]}
        grain = {r[0]: (int(r[1]), float(r[2])) for r in S.tables(s)[1]["rows"]}
        self.assertEqual(deep[30], grain["0.50"])
        filters = {f"{d} cm of sand with 0.50 mm grains": v for d, v in deep.items()} | \
            {f"30 cm of sand with {g} mm grains": v for g, v in grain.items()}
        self.assertEqual([k for k, (c, f) in filters.items() if c <= 5 and f >= 0.5], [right(s, 3)])
        flows = {round(d * f, 1) for d, (_, f) in deep.items()}
        self.assertEqual(flows, {24.0})                  # flow goes as one over the thickness
        self.assertLess(24 / 60, 0.5)
        for a, b in (("0.25", "0.50"), ("0.50", "1.00")):    # and as the square of the grain size
            self.assertAlmostEqual(grain[b][1] / grain[a][1], 4)

    def test_magnesium(self):
        s = BY_ID["magnesium-acid"]
        rows = S.tables(s)[0]["rows"]
        for mg, ml, left in rows:
            used = min(float(mg) / 24.305, 1.0)           # mmol; 2 mmol of acid use up 1 of metal
            self.assertAlmostEqual(float(ml), used * 24.47, delta=0.06)
            self.assertEqual(left, "yes" if float(mg) > 24.305 else "no")
        fig = next(p["figure"] for p in s["parts"] if p["type"] == "figure")
        points = {round(x, 2): y for x, y in fig["lines"][0]["points"]}
        self.assertEqual(points[0.10], float(rows[-1][1]))
        self.assertEqual(right(s, 3), f"{(points[0.04] + points[0.06]) / 2:.0f} mL.")
        self.assertEqual(right(s, 4), f"{rows[-1][1]} mL.")

    def test_hot_pack(self):
        s = BY_ID["hot-pack"]
        salts = {r[0]: int(r[1]) for r in S.tables(s)[0]["rows"]}
        mass = {int(r[0]): int(r[1]) for r in S.tables(s)[1]["rows"]}
        self.assertEqual(salts["calcium chloride"], mass[10])
        self.assertEqual(right(s, 1).lower(), min(salts, key=salts.get))
        self.assertEqual([g for g, t in mass.items() if 40 <= t <= 45], [15])
        self.assertEqual(right(s, 4), f"between {mass[10]}°C and {mass[15]}°C.")
        sleeves = {r[0]: (float(r[1]), int(r[2])) for r in S.tables(s)[2]["rows"]}
        self.assertEqual([k for k, (cm, t) in sleeves.items() if 1.0 + cm <= 1.5 and t >= 38], ["cloth"])
        self.assertEqual(right(s, 6), f"{mass[15] - 20}°C.")

    def test_giraffes(self):
        s = BY_ID["giraffe-neck"]
        female, male, bite = column(s, 0, "Females (%)"), column(s, 0, "Males (%)"), column(s, 0, "Bite (g)")
        self.assertEqual((sum(female), sum(male)), (100, 100))
        self.assertGreater(female[0], 50)
        self.assertEqual(bite, sorted(bite))
        self.assertTrue(female[-1] < 50 and male[-1] < 50)


class BuildTests(unittest.TestCase):
    def test_bodies_fit_the_schema(self):
        util.set_option_count(4)
        schema = json.loads((helpers.ROOT / "content" / "schemas" / "question.schema.json").read_text())
        for sset in S.build_sets():
            for skill, body in sset["questions"]:
                jsonschema.validate(body["stimulus"], schema["properties"]["stimulus"])
                self.assertEqual(body["stimulus"]["type"], "set")
                self.assertIn(S.SET_TAG_PREFIX + sset["id"], body["tags"])

    def test_they_are_in_the_generated_act(self):
        found = collections.defaultdict(list)
        for path in (helpers.ROOT / "content" / "exams" / "act" / "questions").glob("**/*.json"):
            for q in json.loads(path.read_text()):
                tag = next((t for t in q.get("tags", []) if t.startswith(S.SET_TAG_PREFIX + "sci-")), None)
                if tag:
                    found[tag].append(q)
                    self.assertEqual(q["domain"], "science")
        self.assertEqual(len(found), len(S.SETS))
        for tag, qs in found.items():
            self.assertEqual([q["question_id"][-3:] for q in qs], [f"q{i:02d}" for i in range(1, 7)], tag)
            self.assertEqual(len({json.dumps(q["stimulus"], sort_keys=True) for q in qs}), 1, tag)

    def test_act_lessons_teach_the_set_and_essay_forms(self):
        from content_gen import act_essays
        for table in (S.SCREENS, act_essays.SCREENS):
            for skill, screen in table.items():
                found = 0
                for path in (helpers.ROOT / "content" / "exams" / "act" / "lessons").glob("**/*.json"):
                    lesson = json.loads(path.read_text())
                    if lesson["skill"] == skill:
                        titles = [s["title"] for s in lesson["teaching_card"].get("screens", [])]
                        self.assertEqual(titles.count(screen["title"]), 1, (skill, path.name))
                        found += 1
                self.assertEqual(found, 3, skill)

    def test_the_practice_test_deals_six_sets(self):
        exam = yaml.safe_load((helpers.ROOT / "content" / "exams" / "act" / "exam.yaml").read_text())
        science = next(m for m in exam["timed_test"]["modules"] if m["name"] == "Science")
        rules = {r["tag"]: r["count"] for r in science["sets"]}
        self.assertEqual(rules, {"data-representation": 2, "research-summaries": 3, "conflicting-viewpoints": 1})
        have = collections.Counter(S.KIND_TAG[s["kind"]] for s in S.SETS)
        for tag, n in rules.items():
            self.assertGreaterEqual(have[tag], 3 * n, "three sections without a repeat")
        self.assertLessEqual(6 * sum(rules.values()), science["count"])


if __name__ == "__main__":
    unittest.main()
