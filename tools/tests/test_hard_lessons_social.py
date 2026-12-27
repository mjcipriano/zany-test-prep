"""The hard-tier teaching screens of the eight social-studies and English exams: they fit a phone, every
skill has them, no two say the same thing, no worked case is a question of the bank, quotations are
words of their texts, each year stands beside its event, and the arithmetic comes out.

Run from the repo root:  python3 -m unittest tools.tests.test_hard_lessons_social
"""
from __future__ import annotations

import json
import re
import unittest

from tools.tests import helpers
from content_gen import (hard_lessons, hard_lessons_english, hard_lessons_gov, hard_lessons_history,
                         hard_lessons_hug, hard_lessons_psych)
from content_gen.exam_plans import PLANS

MODULES = (hard_lessons_psych, hard_lessons_gov, hard_lessons_hug, hard_lessons_history, hard_lessons_english)
HARD = {skill: screens for m in MODULES for skill, screens in m.HARD.items()}
EXAMS = {"appsych": 13, "apgov": 10, "aphug": 11, "apush": 16, "apworld": 15, "apeuro": 10, "aplang": 10, "aplit": 10}
ALL = [(skill, i, s) for skill, screens in HARD.items() for i, s in enumerate(screens)]


def flat(text: str) -> str:
    """Lower case, straight quotes, single spaces: for comparing words, not typography."""
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace(" / ", " ")
    return re.sub(r"\s+", " ", text).strip().lower()


def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", flat(text))


def bank(exam: str) -> list[dict]:
    data = json.loads((helpers.ROOT / "assets" / "content" / f"{exam}.bundle.json").read_text(encoding="utf-8"))
    qs = data["questions"]
    return qs if isinstance(qs, list) else [q for v in qs.values() for q in v]


def worked(skill: str) -> dict:
    return next(s for s in HARD[skill] if s.get("worked_example"))


class Shape(unittest.TestCase):
    def test_every_skill_of_the_eight_exams_has_screens(self):
        for exam, n in EXAMS.items():
            skills = [spec.skill for spec in PLANS[exam].skills]
            self.assertEqual(len(skills), n, exam)
            for skill in skills:
                self.assertIn(skill, HARD, exam)
        self.assertEqual(len(HARD), sum(EXAMS.values()))

    def test_limits_for_a_phone(self):
        for skill, i, s in ALL:
            with self.subTest(skill=skill, screen=i):
                self.assertLessEqual(len(s["title"]), 45)
                self.assertLessEqual(len(s["body"]), 320)
                self.assertGreaterEqual(len(s["body"]), 60)
                self.assertTrue(2 <= len(s["key_points"]) <= 4)
                for p in s["key_points"]:
                    self.assertLessEqual(len(p), 130, p)
                self.assertLessEqual(len(s.get("worked_example", "")), 520)

    def test_one_to_three_screens_and_one_worked_case_in_steps(self):
        for skill, screens in HARD.items():
            with self.subTest(skill=skill):
                self.assertTrue(1 <= len(screens) <= 3)
                cases = [s["worked_example"] for s in screens if s.get("worked_example")]
                self.assertTrue(cases)
                for ex in cases:
                    lines = ex.split("\n")
                    self.assertGreaterEqual(len(lines), 3)
                    for n, line in enumerate(lines, 1):
                        self.assertTrue(line.startswith(f"{n}. "), line)
                    self.assertIn("Answer:", ex)
                    self.assertRegex(ex, r"(?i)reject|test |tempt|rule[sd]? out|is out\b| slip|no\.|wrong|trap|only repeats",
                                     "no step turns down a wrong answer")

    def test_a_lesson_never_passes_five_screens(self):
        # the shared hook raises when a card, these screens and the data screens are more than five
        from content_gen import ap_data
        for exam in EXAMS:
            for spec in PLANS[exam].skills:
                extra = 1 if exam in ap_data.load() and spec.skill in ap_data.SCREENS else 0
                self.assertLessEqual(1 + len(HARD[spec.skill]) + extra, hard_lessons.MAX_SCREENS, spec.skill)

    def test_titles_bodies_and_examples_are_all_different(self):
        for field in ("title", "body", "worked_example"):
            seen = {}
            for skill, _i, s in ALL:
                if s.get(field):
                    self.assertNotIn(flat(s[field]), seen, f"{skill} and {seen.get(flat(s[field]))}")
                    seen[flat(s[field])] = skill
        points = [flat(p) for _k, _i, s in ALL for p in s["key_points"]]
        self.assertEqual(len(points), len(set(points)))

    def test_no_two_bodies_are_near_copies(self):
        grams = {(k, i): {tuple(w[n:n + 6]) for n in range(len(w) - 5)} for k, i, s in ALL for w in [words(re.sub(r"Written for this lesson[^:]*:", "", s["body"]))]}
        keys = sorted(grams)
        for a in range(len(keys)):
            for b in range(a + 1, len(keys)):
                shared = grams[keys[a]] & grams[keys[b]]
                self.assertLess(len(shared), 4, (keys[a], keys[b], sorted(shared)[:4]))

    def test_plain_typography(self):
        for skill, i, s in ALL:
            text = " ".join([s["title"], s["body"], *s["key_points"], s.get("worked_example", "")])
            with self.subTest(skill=skill, screen=i):
                self.assertNotIn("  ", text)
                self.assertNotIn('"', text)
                self.assertEqual(text.count("“"), text.count("”"))
                self.assertNotRegex(text, r"\b(colour|labour|centre|honour|favour|labelled|travelled|judgement)\b")


class Bank(unittest.TestCase):
    """A worked case shows the reasoning; it must not hand over a question the student is about to get."""

    def test_no_worked_case_is_a_question(self):
        for exam in EXAMS:
            prompts = [(q["question_id"], set(zip(*[words(q["prompt"])[n:] for n in range(9)])),
                        flat(q["prompt"])) for q in bank(exam)]
            for spec in PLANS[exam].skills:
                for s in HARD[spec.skill]:
                    if not s.get("worked_example"):
                        continue
                    case = words(s["body"] + " " + s["worked_example"])
                    grams = set(zip(*[case[n:] for n in range(9)]))
                    for qid, qgrams, _p in prompts:
                        self.assertFalse(grams & qgrams, (spec.skill, qid, sorted(grams & qgrams)[:2]))

    def test_no_invented_source_is_a_passage_of_the_bank(self):
        for exam in EXAMS:
            if exam == "aplit":
                continue                   # its worked cases quote the course's own texts on purpose
            stims = {json.dumps(q.get("stimulus"), ensure_ascii=False) for q in bank(exam) if q.get("stimulus")}
            grams = set()
            for st in stims:
                w = words(st)
                grams |= set(zip(*[w[n:] for n in range(9)]))
            for spec in PLANS[exam].skills:
                for s in HARD[spec.skill]:
                    w = words(s["body"])
                    self.assertFalse(set(zip(*[w[n:] for n in range(9)])) & grams, spec.skill)


class Quotations(unittest.TestCase):
    def test_every_quotation_from_a_course_text_is_in_that_text(self):
        texts = {}
        for q in bank("aplit"):
            st = q.get("stimulus") or {}
            if st.get("type") == "passage":
                texts[st["title"]] = flat(st["text"])
        for skill, start in hard_lessons_english.QUOTED.items():
            title = [t for t in texts if t.startswith(start)]
            self.assertEqual(len(title), 1, (start, title))
            s = worked(skill)
            quotes = re.findall(r"“([^”]+)”", s["body"])
            self.assertTrue(quotes)
            # the longest quotation in the case is the line under discussion
            self.assertGreaterEqual(len(words(max(quotes, key=len))), 5, skill)
            named = {"the road not taken", "my last duchess", "the wild swans at coole", "araby", "araby,",
                     "the road not taken,", "the wild swans at coole,"}
            for quote in quotes:
                bare = flat(quote).rstrip(",.?")
                if flat(quote) in named or bare in named:
                    continue
                self.assertIn(bare, texts[title[0]], f"{skill}: {quote}")

    def test_step_quotations_of_five_words_are_in_the_case_or_the_text(self):
        texts = {st["title"]: flat(st["text"]) for q in bank("aplit") for st in [q.get("stimulus") or {}]
                 if st.get("type") == "passage"}
        for skill, start in hard_lessons_english.QUOTED.items():
            text = next(t for k, t in texts.items() if k.startswith(start))
            s = worked(skill)
            for quote in re.findall(r"“([^”]+)”", " ".join([s["worked_example"], *s["key_points"]])):
                bare = flat(quote).rstrip(",.?!")
                if len(words(quote)) >= 5 and not re.search(rf"(?:Test|choice one,?|Reject|Swap in|tempting answer[^“]*|for) “{re.escape(quote)}”",
                                                            " ".join([s["worked_example"], *s["key_points"]])):
                    self.assertTrue(bare in text or bare in flat(s["body"]), f"{skill}: {quote}")


# Year -> words, one of which must stand beside that year in a screen. Typed from the source pages listed in
# docs/fact-checks/v320-hl-social.md: a year moved to the wrong event fails here.
GOV = {
    1803: "Marbury", 1819: "McCulloch", 1919: "Schenck", 1954: "Brown", 1962: "Baker|Engel", 1963: "Gideon",
    1964: "Civil Rights Act", 1965: "Voting Rights Act", 1969: "Tinker", 1971: "New York Times", 1972: "Yoder|Title IX",
    1993: "Shaw", 1995: "Lopez", 2010: "McDonald|Citizens United",
}
US = {
    1492: "contact", 1494: "Tordesillas", 1521: "Aztec|Conquest is finished", 1542: "New Laws", 1550: "Valladolid",
    1565: "St. Augustine", 1607: "Jamestown", 1618: "headrights", 1619: "House of Burgesses", 1620: "Mayflower Compact",
    1630: "Massachusetts Bay", 1649: "Maryland Toleration Act", 1651: "Navigation Acts", 1675: "King Philip",
    1676: "Bacon", 1680: "Pueblo", 1739: "Stono|rose in South Carolina", 1740: "new code", 1754: "war that caused the debt",
    1763: "Proclamation|From|after", 1765: "Stamp Act|Answer", 1770: "Boston Massacre", 1773: "Tea Party",
    1774: "Coercive Acts", 1775: "Fighting began", 1776: "Common Sense|Declaration|separate people|reacted",
    1777: "Saratoga", 1781: "Articles", 1783: "Treaty of Paris", 1786: "Shays|Massachusetts", 1787: "Convention|Northwest Ordinance",
    1791: "Bill of Rights", 1794: "Whiskey|whiskey", 1798: "Sedition Acts", 1800: "From", 1803: "Marbury|Louisiana Purchase",
    1807: "Embargo", 1812: "War of", 1814: "Hartford", 1819: "McCulloch", 1820: "Missouri Compromise", 1823: "Monroe|sort events",
    1830: "Removal Act", 1832: "Bank War|Nullification|bank veto", 1838: "Trail of Tears", 1845: "Texas",
    1846: "Wilmot|war with Mexico|After", 1850: "Compromise", 1854: "Nebraska", 1857: "Dred Scott", 1859: "John Brown",
    1860: "Lincoln", 1861: "Sumter", 1863: "Emancipation Proclamation|also fought to end", 1865: "13th|Black Codes|ratified|Kentucky|between",
    1868: "14th|Fourteenth", 1870: "15th", 1877: "Compromise|Railroad strike|Pullman", 1882: "Chinese Exclusion", 1883: "Pendleton",
    1887: "Interstate Commerce", 1890: "Sherman", 1892: "Homestead|Omaha", 1893: "depression", 1894: "Pullman", 1896: "Plessy",
    1898: "wanted different things", 1906: "Pure Food", 1911: "Triangle", 1913: "Federal Reserve", 1917: "Zimmermann|Before|used law to fix",
    1918: "nation was at war", 1919: "Versailles|senator", 1920: "Nineteenth", 1924: "quotas", 1925: "Scopes", 1933: "first hundred days|burst",
    1935: "Social Security|built to last", 1937: "court plan|14%|slump|recovery", 1941: "Lend-Lease", 1942: "9066", 1944: "GI Bill",
    1947: "Truman Doctrine", 1948: "Marshall", 1950: "Korea", 1954: "Brown|schools", 1955: "Montgomery", 1957: "Sputnik|Little Rock",
    1962: "Cuba", 1963: "March on Washington", 1964: "Tonkin|Civil Rights Act|before the", 1965: "Voting Rights Act|Selma|Medicare",
    1968: "Tet|many Americans doubted", 1981: "Tax cuts", 1989: "Berlin Wall", 1991: "Kuwait|Persian Gulf", 1994: "NAFTA",
    1996: "Welfare", 2001: "September 11", 2003: "invasion|Quick success|began in", 2008: "Financial crisis", 2010: "Affordable Care",
}
WORLD = {
    1200: "Every state between", 1347: "Black Death", 1450: "needed food|land empires", 1453: "Constantinople", 1492: "Atlantic|crossings",
    1494: "Tordesillas", 1498: "da Gama", 1501: "Safavids", 1521: "Aztecs", 1526: "Mughals", 1532: "Inca", 1545: "Trent|Potosí",
    1600: "English", 1602: "Dutch", 1603: "Tokugawa", 1644: "Qing", 1680: "Pueblo", 1685: "Protestants", 1739: "Jamaica",
    1750: "gunpowder", 1776: "United States", 1789: "France", 1791: "Haiti", 1810: "creoles|Bolívar", 1839: "Tanzimat|Opium War",
    1850: "Taiping", 1856: "Xhosa", 1857: "rebellion", 1861: "Italy|Self-Strengthening", 1868: "Meiji", 1871: "Germany",
    1884: "Berlin Conference", 1885: "Congo", 1890: "Ghost Dance", 1896: "Adwa", 1900: "Boxer", 1908: "Belgium", 1914: "Sarajevo",
    1917: "Russia", 1919: "Versailles|treaty was signed|From|from", 1920: "mandate|Syria", 1922: "Mussolini", 1923: "Turkey",
    1928: "Stalin|2.6%", 1929: "Depression|crash", 1931: "Manchuria", 1932: "37.3%", 1937: "invades China", 1939: "war in Asia starts before",
    1945: "After", 1947: "Truman|India", 1949: "NATO|China", 1950: "Korea", 1954: "Dien Bien Phu|Algeria", 1957: "Ghana",
    1958: "Great Leap", 1959: "Cuba", 1960: "OPEC", 1962: "Algeria|to", 1978: "market reforms", 1979: "Afghanistan", 1989: "Tiananmen",
    1993: "European Union", 1995: "WTO", 1997: "Kyoto",
}
EURO = {
    1450: "Press", 1492: "Columbus", 1494: "Tordesillas", 1498: "da Gama", 1516: "Greek New Testament|scholar", 1517: "Theses",
    1532: "Machiavelli|Prince", 1534: "Supremacy", 1555: "Augsburg", 1598: "Nantes", 1618: "Thirty Years", 1642: "civil war",
    1648: "Westphalia", 1649: "executed|no king", 1661: "Louis XIV", 1688: "Glorious Revolution|Parliament replaced", 1689: "Locke|Bill of Rights",
    1703: "St. Petersburg", 1713: "Utrecht", 1748: "Montesquieu|Spirit of the Laws", 1762: "Rousseau", 1776: "Smith",
    1789: "Bastille|limited monarchy|gave me|past|out", 1793: "Terror|republic|out", 1795: "Poland",
    1799: "Napoleon|order|fits|Answer", 1804: "Code", 1806: "Continental System", 1812: "Russia", 1815: "Vienna|old dynasties|kings who returned",
    1833: "Factory Act", 1838: "Chartists", 1840: "weaver", 1846: "Corn Laws", 1848: "Marx|liberals|Frankfurt|constitution|asked|aims|socialists|From below",
    1853: "Crimean", 1861: "serfs|Italy", 1871: "Germany|lawyer|above by", 1884: "Berlin Conference", 1894: "Dreyfus", 1921: "New Economic Policy",
    1922: "Mussolini", 1923: "money|hyperinflation|Answer", 1929: "loans|jobs vanished", 1933: "chancellor|Hitler|Count six years", 1935: "Nuremberg|laws",
    1938: "Munich", 1939: "pact|Pact|Six years", 1940: "France", 1942: "Stalingrad|Wannsee|Germany until", 1944: "D-Day",
    1948: "Marshall", 1949: "NATO", 1956: "Hungary|Soviet control", 1957: "Rome", 1968: "Prague|Dubček|Soviet control", 1980: "Solidarity|Poland|what people wanted",
    1989: "Gorbachev",
}


def year_windows(unit: str):
    """(year, the words that belong to it) for each year in one body, point or step. A year in brackets goes
    with what stands before it; any other year with what stands on either side, up to the next year."""
    unit = re.sub(r"best: [^?]+\?", "", unit)          # a list of years to choose from states no fact
    unit = re.sub(r"(\d{4}), (\d{4}) and (\d{4})\. ", r"\1, \3. ", unit)
    found = list(re.finditer(r"(?<![\d.,$%])\b(1[2-9]\d\d|20\d\d)\b(?!s|,\d|%)", unit))
    for n, m in enumerate(found):
        left = unit[found[n - 1].end() if n else 0:m.start()]
        right = unit[m.end():found[n + 1].start() if n + 1 < len(found) else len(unit)]
        yield int(m.group(0)), left if re.search(r"\((?:from |in |April |August |1688 and )?$", left) else left + " | " + right


class Years(unittest.TestCase):
    def check(self, screens, table):
        used = set()
        for skill, s in screens:
            for unit in [s["title"], s["body"], *s["key_points"], *s.get("worked_example", "").split("\n")]:
                for year, near in year_windows(unit):
                    self.assertIn(year, table, f"{skill}: {unit}")
                    self.assertRegex(near, table[year], f"{skill}, {year}: {unit}")
                    used.add(year)
        self.assertEqual(sorted(set(table) - used), [], "years in the table that no screen uses")

    def test_government(self):
        self.check([(k, s) for k, v in hard_lessons_gov.HARD.items() for s in v], GOV)

    def test_us_history(self):
        self.check([(k, s) for k, v in hard_lessons_history.US.items() for s in v], US)

    def test_world_history(self):
        self.check([(k, s) for k, v in hard_lessons_history.WORLD.items() for s in v], WORLD)

    def test_european_history(self):
        self.check([(k, s) for k, v in hard_lessons_history.EURO.items() for s in v], EURO)

    def test_other_courses_name_no_year(self):
        for m in (hard_lessons_psych, hard_lessons_hug, hard_lessons_english):
            for skill, screens in m.HARD.items():
                for s in screens:
                    text = " ".join([s["title"], s["body"], *s["key_points"], s.get("worked_example", "")])
                    self.assertEqual([y for y, _n in year_windows(text)], [], skill)


class Arithmetic(unittest.TestCase):
    """Each number in a worked case, computed here from the figures that the case gives."""

    def has(self, skill, *parts):
        s = worked(skill)
        text = s["body"] + "\n" + s["worked_example"]
        for p in parts:
            self.assertIn(p, text, skill)

    def test_psychology(self):
        rest, threshold, peak = -70, -55, 40
        reached = {k: rest + up for k, up in (("A", 10), ("B", 20), ("C", 40))}
        self.has("psy_neurons", "−70 mV", "−55 mV", "+40 mV", "10 mV", "20 mV", "40 mV",
                 *(f"{k} reaches −{abs(v)}" for k, v in reached.items()))
        self.assertEqual([k for k, v in reached.items() if v >= threshold], ["B", "C"])
        self.has("psy_neurons", "B and C tie, and A gives nothing", f"+{peak} mV")
        nurses, cellists = 500 // 50, 5
        self.has("psy_perception", f"{nurses} nurses", f"Only {cellists} cellists", "twice as likely")
        self.assertEqual(nurses / cellists, 2)
        self.has("psy_social", "from 30 to 36", f"up by {36 - 30}", "from 12 to 8", f"down by {12 - 8}")

    def test_government(self):
        self.has("gov_ideology", f"52 − 3 = {52 - 3}", f"52 + 3 = {52 + 3}", "49% to 55%")
        young, old = 20_000 * 30 // 100, 12_000 * 65 // 100
        self.has("gov_participation", f"= {young:,}", f"= {old:,}", f"= {old / young}")
        self.assertGreater(65 / 30, 2)
        self.assertLess(old / young, 2)

    def test_geography(self):
        self.has("hug_thinking", f"4 × 25,000 = {4 * 25_000:,} cm = {4 * 25_000 // 100_000} km",
                 f"4 × 5,000,000 = {4 * 5_000_000:,} cm = {4 * 5_000_000 // 100_000} km")
        natural = (11 - 8) / 10
        self.has("hug_population", f"= {natural}%", f"1.5 − {natural} = {round(1.5 - natural, 1)}")
        port, metro = 2 / 1 ** 2, 8 / 4 ** 2
        self.has("hug_migration", "2 ÷ 1² = 2", f"8 ÷ 4² = {metro}", "four times the pull")
        self.assertEqual(port / metro, 4)

        def crossing(loss_milk):          # 100 − loss·d = 60 − 2d
            return (100 - 60) / (loss_milk - 2)
        self.has("hug_agriculture", f"d = {crossing(10):.0f} km", f"d = {crossing(4):.0f} km", "5 km before, 20 km after")
        forest, market, valley = 1 * 150, 2.5 * 150, 2.5 * 100 + 1 * 100
        self.has("hug_industry", f"= ${forest}", f"= ${market:.0f}", f"total ${valley:.0f}", f"− 220 = ${valley - 220:.0f}",
                 f"below ${valley - forest:.0f}")
        self.assertLess(valley - 220, forest)
        self.assertGreater(100 + 100, 150)   # a town 100 km from both can exist

    def test_history(self):
        self.has("apush_p2_founding", "six servants", "three hundred acres", f"300 acres ÷ 6 people = {300 // 6} acres")
        self.has("apush_p7_depression_war", f"14 + 5 = {14 + 5}%", f"25 − 14 = {25 - 14}", "one worker in seven")
        self.assertEqual(round(1 / 0.14), 7)
        self.has("wh_wwii", f"37.3 − 2.6 = {round(37.3 - 2.6, 1)}")
        self.assertEqual(1933 + 6, 1939)
        self.has("eu_wwii", "Six years later is 1939")

    def test_english(self):
        self.has("lang_appeals", "$9,000", "four winters", f"${4 * 9_000:,}")
        self.assertGreater(4 * 9_000, 30_000)
        self.has("lang_evidence", f"14 − 5 = {14 - 5}")


if __name__ == "__main__":
    unittest.main()
