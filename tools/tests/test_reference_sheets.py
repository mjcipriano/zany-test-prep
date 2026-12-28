"""The reference sheets: every exam accounted for, every table worked out again.

Every section was read against the exam owner's own page (docs/fact-checks/v320-refsheets.md).
``ALLOW_UNVERIFIED`` is the one switch that lets a sheet sit in the repository while that is
still to be done; it must be False for a release, and ``test_all_verified`` then fails on
anything marked ``verified=False`` in ``reference_sheets.py``.
"""
from __future__ import annotations

import json
import math
import re
import struct
import unittest

from .helpers import ROOT

import make_reference  # noqa: E402  (helpers puts tools/ on the path)
from content_gen import reference_sheets, reference_tables as tables
from jsonschema import Draft7Validator

ALLOW_UNVERIFIED = False

FOLDER = ROOT / "content" / "reference"
DOCS = {p.stem: json.loads(p.read_text()) for p in FOLDER.glob("*.json")}
INDEX = DOCS["index"]["exams"]
SHEETS = {k: v for k, v in DOCS.items() if k != "index"}

GIVEN = {"sat", "psat", "psat89", "apstats", "apphysics1", "apchem", "apbio", "apes", "apcsp"}


def items(sheet_id: str, kind: str):
    for s in SHEETS[sheet_id]["sections"]:
        for i in s["items"]:
            if i["type"] == kind:
                yield s["id"], i


def grid(section_id: str) -> dict:
    return next(i for s, i in items("apstats", "grid") if s == section_id)


def number(text: str) -> float:
    return float(text.replace("−", "-").replace(",", ""))


def constant(sheet_id: str, name: str) -> float:
    """The first number of a constant: '6.626 × 10^{−34} J·s'."""
    for _, t in items(sheet_id, "table"):
        for row in t["rows"]:
            if row[0].startswith(name):
                m = re.match(r"([−\d.,]+)(?: × 10\^\{?([−\d]+)\}?)?", row[1])
                return number(m.group(1)) * 10 ** number(m.group(2) or "0")
    raise KeyError(name)


def area(density, start: float, end: float, steps: int = 4000) -> float:
    """Simpson's rule."""
    h = (end - start) / steps
    inner = sum(density(start + i * h) * (4 if i % 2 else 2) for i in range(1, steps))
    return (density(start) + inner + density(end)) * h / 3


def normal(x):
    return math.exp(-x * x / 2) / math.sqrt(2 * math.pi)


def student(df):
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    return lambda x: c * (1 + x * x / df) ** (-(df + 1) / 2)


def chi_square_left(x: float, df: int) -> float:
    """Area from 0 to x. Written in s = sqrt(x), where the curve has no spike at 0."""
    c = 2 / (2 ** (df / 2) * math.gamma(df / 2))
    return area(lambda s: c * s ** (df - 1) * math.exp(-s * s / 2), 0, math.sqrt(x))


class Files(unittest.TestCase):
    def test_up_to_date(self):
        self.assertEqual({p.name: p.read_text() for p in FOLDER.glob("*")}, make_reference.files(),
                         "run python3 tools/make_reference.py")

    def test_schema(self):
        schema = json.loads((ROOT / "content/schemas/reference.schema.json").read_text())
        for name, sheet in SHEETS.items():
            self.assertEqual(name, sheet["id"])
            self.assertEqual([e.message for e in Draft7Validator(schema).iter_errors(sheet)], [], name)

    def test_shipped_with_the_app(self):
        self.assertIn("- content/reference/\n", (ROOT / "pubspec.yaml").read_text())

    def test_section_ids_differ(self):
        for sheet in SHEETS.values():
            ids = [s["id"] for s in sheet["sections"]]
            self.assertEqual(len(ids), len(set(ids)), sheet["id"])

    def test_a_grid_is_alone_in_its_section(self):
        for sheet in SHEETS.values():
            for s in sheet["sections"]:
                if any(i["type"] == "grid" for i in s["items"]):
                    self.assertEqual(len(s["items"]), 1)

    def test_table_rows_match_their_headings(self):
        for name in SHEETS:
            for _, t in items(name, "table"):
                for row in t["rows"]:
                    self.assertEqual(len(row), len(t["headers"]))
            for _, g in items(name, "grid"):
                for row in g["rows"]:
                    self.assertEqual(len(row["v"]), len(g["columns"]))
                self.assertEqual(len(g.get("second", g)["columns"]), len(g["columns"]))


class Exams(unittest.TestCase):
    def test_every_exam_is_listed(self):
        self.assertEqual(set(INDEX), {p.name for p in (ROOT / "content/exams").iterdir() if p.is_dir()})

    def test_who_gives_a_sheet(self):
        self.assertEqual({e for e, i in INDEX.items() if i["gives"]}, GIVEN)
        self.assertEqual({e for e, i in INDEX.items() if "sheet" in i}, GIVEN)

    def test_sheets_and_exams_match(self):
        self.assertEqual({i["sheet"] for i in INDEX.values() if "sheet" in i}, set(SHEETS))

    def test_no_sheet_no_claim(self):
        """An exam without a sheet to open that a student could expect one from says so."""
        for exam in ("act", "apprecalc", "apcalcab", "apcalcbc", "apmacro", "apmicro"):
            self.assertIn("gives no formula sheet", INDEX[exam]["note"])

    def test_environmental_science_does_not_overstate(self):
        """College Board does not post this sheet, so ours says where its rows come from."""
        about = SHEETS["apes"]["about"]
        for words in ("only in Bluebook", "does not post a copy", "the 2025 exam"):
            self.assertIn(words, about)

    def test_domains_exist(self):
        for exam, info in INDEX.items():
            text = (ROOT / "content/exams" / exam / "skills.yaml").read_text()
            for domain in info.get("domains", []):
                self.assertRegex(text, rf"(?m)^\s*-?\s*id: {domain}$")

    def test_all_verified(self):
        """Nothing that was not read on the exam owner's page may ship."""
        unread = [f"index: {e}" for e, i in INDEX.items() if not i["verified"]]
        unread += [f"{s['id']}: {x['id']}" for s in SHEETS.values() for x in s["sections"] if not x["verified"]]
        if ALLOW_UNVERIFIED:
            self.assertTrue(unread, "everything is verified: set ALLOW_UNVERIFIED to False")
            self.skipTest(f"{len(unread)} parts still rest on search results")
        self.assertEqual(unread, [])


class Tables(unittest.TestCase):
    def test_z_by_adding_up_the_curve(self):
        g = grid("z")
        self.assertEqual(len(g["rows"]), 70)
        self.assertEqual((g["rows"][0]["h"], g["rows"][-1]["h"]), ("−3.4", "3.4"))
        for row in g["rows"]:
            for c, shown in zip(g["columns"], row["v"]):
                z = abs(number(row["h"])) + float(c)
                right = 0.5 - area(normal, 0, z, 200)
                want = right if row["h"].startswith("−") else 1 - right
                self.assertAlmostEqual(float(shown), want, delta=0.50001e-4, msg=(row["h"], c))

    def test_z_published(self):
        """1.645, 1.960, 2.326 and 2.576 cut off 5%, 2.5%, 1% and 0.5% (the last row of the
        t table in the NIST/SEMATECH e-Handbook)."""
        rows = {r["h"]: r["v"] for r in grid("z")["rows"]}
        self.assertEqual(rows["1.9"][6], ".9750")
        self.assertEqual((rows["1.6"][4], rows["1.6"][5]), (".9495", ".9505"))
        self.assertEqual(rows["2.3"][3], ".9901")
        self.assertEqual(rows["2.5"][8], ".9951")
        self.assertEqual(rows["0.0"][0], ".5000")
        self.assertEqual(rows["−1.9"][6], ".0250")

    def test_t_by_adding_up_the_curve(self):
        g = grid("t")
        for row in g["rows"]:
            curve = normal if row["h"] == "∞" else student(int(row["h"]))
            for p, shown in zip(g["columns"], row["v"]):
                # The last printed digit moves the area by at most this much.
                step = 0.5 * 10 ** -len(shown.split(".")[1])
                t = float(shown)
                left = area(curve, 0, t, max(1000, 2 * int(20 * t)))
                self.assertAlmostEqual(0.5 - left, float(p), delta=curve(t - step) * step * 1.01 + 1e-9,
                                       msg=(row["h"], p))

    def test_t_published(self):
        """NIST/SEMATECH e-Handbook 1.3.6.7.2 (read 27 December 2026)."""
        g = grid("t")
        rows = {r["h"]: dict(zip(g["columns"], r["v"])) for r in g["rows"]}
        published = {
            "1": [3.078, 6.314, 12.706, 31.821, 63.657, 318.309],
            "10": [1.372, 1.812, 2.228, 2.764, 3.169, 4.144],
            "30": [1.310, 1.697, 2.042, 2.457, 2.750, 3.385],
            "100": [1.290, 1.660, 1.984, 2.364, 2.626, 3.174],
            "∞": [1.282, 1.645, 1.960, 2.326, 2.576, 3.090],
        }
        for df, values in published.items():
            for p, value in zip([".10", ".05", ".025", ".01", ".005", ".001"], values):
                shown = rows[df][p]
                self.assertEqual(shown, f"{value:.{len(shown.split('.')[1])}f}", (df, p))

    def test_t_confidence_levels(self):
        g = grid("t")
        for p, level in zip(g["columns"], g["second"]["columns"]):
            self.assertAlmostEqual(float(level.rstrip("%")), 100 - 200 * float(p))

    def test_chi_square_by_adding_up_the_curve(self):
        g = grid("chi")
        for row in g["rows"]:
            df = int(row["h"])
            for p, shown in zip(g["columns"], row["v"]):
                x, half = float(shown), 0.5 * 10 ** -len(shown.split(".")[1])
                step = (chi_square_left(x + half, df) - chi_square_left(x - half, df)) / 2
                self.assertAlmostEqual(1 - chi_square_left(x, df), float(p), delta=step * 1.02 + 1e-9,
                                       msg=(row["h"], p))

    def test_chi_square_published(self):
        """The 0.05 row and 0.01 values of the AP Biology sheet and lab manual, the ends of
        the row for 20 on the AP Statistics sheet, and two values of the NIST handbook."""
        g = grid("chi")
        rows = {r["h"]: dict(zip(g["columns"], r["v"])) for r in g["rows"]}
        self.assertEqual([rows[str(k)][".05"] for k in range(1, 9)],
                         ["3.84", "5.99", "7.81", "9.49", "11.07", "12.59", "14.07", "15.51"])
        self.assertEqual(rows["2"][".01"], "9.21")
        self.assertEqual((rows["20"][".25"], rows["20"][".0005"]), ("23.83", "47.50"))
        self.assertAlmostEqual(tables.chi_value(0.05, 29), 42.557, places=3)
        self.assertAlmostEqual(tables.chi_value(0.025, 99), 128.422, places=3)
        self.assertAlmostEqual(tables.chi_value(0.975, 99), 73.361, places=3)

    def test_four_places_where_the_printed_tables_differ(self):
        """All 1,564 cells were compared with Tables A to C of the AP Statistics sheet (2026). The
        rest are the same; in these four the printed last digit is not the nearest one."""
        t = {r["h"]: dict(zip(grid("t")["columns"], r["v"])) for r in grid("t")["rows"]}
        chi = {r["h"]: dict(zip(grid("chi")["columns"], r["v"])) for r in grid("chi")["rows"]}
        ours = (t["18"][".001"], t["∞"][".20"], t["∞"][".001"], chi["5"][".001"])
        self.assertEqual(ours, ("3.610", ".842", "3.090", "20.52"))  # printed 3.611 .841 3.091 20.51

    def test_biology_uses_the_same_values(self):
        g = grid("chi")
        rows = {r["h"]: dict(zip(g["columns"], r["v"])) for r in g["rows"]}
        small = next(t for _, t in items("apbio", "table") if "Chi" in t.get("caption", ""))
        self.assertEqual(small["rows"], [[d, rows[d][".05"], rows[d][".01"]] for d in map(str, range(1, 9))])


class Facts(unittest.TestCase):
    """Constants checked against each other, and values that can be worked out."""

    def test_prefixes(self):
        for name in ("apphysics1", "apchem", "apbio"):
            t = next(t for _, t in items(name, "table") if t.get("caption") == "Metric prefixes")
            powers = [number(re.search(r"\{(.+)\}", r[2]).group(1)) for r in t["rows"]]
            self.assertEqual(powers, sorted(powers, reverse=True))
            self.assertEqual(len({r[1] for r in t["rows"]}), len(t["rows"]))
            known = {"tera": 12, "giga": 9, "mega": 6, "kilo": 3, "deci": -1, "centi": -2, "milli": -3,
                     "micro": -6, "nano": -9, "pico": -12}
            self.assertEqual(powers, [known[r[0]] for r in t["rows"]])

    def test_common_angles(self):
        def value(cell: str) -> float:
            m = re.fullmatch(r"\\frac\{(.+)\}\{(\d)\}", cell)
            if m:
                return value(m.group(1)) / float(m.group(2))
            m = re.fullmatch(r"\\sqrt\{(\d)\}", cell)
            return math.sqrt(float(m.group(1))) if m else float(cell)
        t = next(t for _, t in items("apphysics1", "table") if t.get("caption") == "Common angles")
        for angle, s, c, tan in t["rows"]:
            x = math.radians(float(angle.rstrip("°")))
            loose = 0.005 if angle in ("37°", "53°") else 1e-9
            self.assertAlmostEqual(value(s), math.sin(x), delta=loose)
            self.assertAlmostEqual(value(c), math.cos(x), delta=loose)
            if angle == "90°":
                self.assertEqual(tan, "undefined")
            else:
                self.assertAlmostEqual(value(tan), math.tan(x), delta=2 * loose)

    def test_chemistry_constants_agree(self):
        r, r_atm = constant("apchem", "Gas constant, R"), constant("apchem", "R with liters")
        self.assertAlmostEqual(r / r_atm, 101.325, delta=0.02)  # 1 L·atm in joules
        self.assertAlmostEqual(r_atm * constant("apchem", "Standard conditions"),
                               constant("apchem", "Ideal gas at STP"), delta=0.05)
        # Faraday's constant over Avogadro's number is the charge of an electron, and h·c in eV·nm
        # is 1240: a slip in any of the four would show.
        charge = constant("apchem", "Faraday") / constant("apchem", "Avogadro")
        self.assertAlmostEqual(charge * 1e19, 1.602, delta=0.001)
        hc = constant("apchem", "Planck") * constant("apchem", "Speed of light") / charge * 1e9
        self.assertAlmostEqual(hc, 1240, delta=1)

    def test_half_life_constant(self):
        line = next(i for _, i in items("apchem", "formula") if i["label"].startswith("Half-life"))
        self.assertIn(f"{math.log(2):.3f}", line["lines"][0]["math"])

    def test_biology_gas_constant(self):
        rows = [r for _, i in items("apbio", "symbols") for r in i["rows"]]
        shown = float(re.search(r"[\d.]+", next(m for s, m in rows if s == "R")).group())
        self.assertAlmostEqual(shown, constant("apchem", "Gas constant, R") / 100, delta=0.0001)


class Elements(unittest.TestCase):
    all = next(i["elements"] for _, i in items("apchem", "elements"))

    def test_order_and_names(self):
        self.assertEqual([e["z"] for e in self.all], list(range(1, 119)))
        self.assertEqual(len({e["symbol"] for e in self.all}), 118)
        names = {e["name"] for e in self.all}
        self.assertEqual(len(names), 118)
        self.assertLessEqual({"Aluminum", "Sulfur", "Cesium"}, names)  # American spelling

    def test_shape_of_the_table(self):
        by_period = [sum(e["period"] == p for e in self.all) for p in range(1, 8)]
        self.assertEqual(by_period, [2, 8, 8, 18, 18, 32, 32])
        noble = [e["symbol"] for e in self.all if e.get("group") == 18]
        self.assertEqual(noble, ["He", "Ne", "Ar", "Kr", "Xe", "Rn", "Og"])
        halogens = [e["symbol"] for e in self.all if e.get("group") == 17]
        self.assertEqual(halogens, ["F", "Cl", "Br", "I", "At", "Ts"])
        # No group: the 28 elements after La and after Ac.
        self.assertEqual([e["z"] for e in self.all if "group" not in e], [*range(58, 72), *range(90, 104)])
        places = [(e["period"], e["group"]) for e in self.all if "group" in e]
        self.assertEqual(len(places), len(set(places)))

    def test_masses(self):
        """Values of the CIAAW abridged table (ciaaw.org), rounded; Mg and Eu as the table in the
        AP Chemistry course description prints them. All 118 cells were compared with it."""
        mass = {e["symbol"]: e.get("mass") for e in self.all}
        for symbol, shown in {"H": "1.008", "Li": "6.94", "B": "10.81", "Cl": "35.45", "Zr": "91.22",
                              "Pb": "207.2", "Gd": "157.25", "C": "12.01", "O": "16.00", "Fe": "55.85",
                              "Mg": "24.30", "Eu": "151.97"}.items():
            self.assertEqual(mass[symbol], shown)
        with_mass = [e for e in self.all if "mass" in e]
        # 84 elements have a standard atomic weight: all to Bi but Tc and Pm, and Th, Pa, U.
        self.assertEqual({e["z"] for e in with_mass}, {*range(1, 84), 90, 91, 92} - {43, 61})
        falls = [(a["symbol"], b["symbol"]) for a, b in zip(with_mass, with_mass[1:])
                 if float(a["mass"]) > float(b["mass"])]
        self.assertEqual(falls, [("Ar", "K"), ("Co", "Ni"), ("Te", "I"), ("Th", "Pa")])


def printable(path) -> set[int]:
    """The characters a TrueType font has, from its cmap table."""
    data = path.read_bytes()
    count = struct.unpack(">H", data[4:6])[0]
    entries = (struct.unpack(">4sLLL", data[12 + 16 * i:28 + 16 * i]) for i in range(count))
    start = next(off for tag, _, off, _ in entries if tag == b"cmap")
    found = set()
    for i in range(struct.unpack(">H", data[start + 2:start + 4])[0]):
        at = start + struct.unpack(">HHL", data[start + 4 + 8 * i:start + 12 + 8 * i])[2]
        if struct.unpack(">H", data[at:at + 2])[0] == 12:
            for g in range(struct.unpack(">L", data[at + 12:at + 16])[0]):
                first, last, _ = struct.unpack(">LLL", data[at + 16 + 12 * g:at + 28 + 12 * g])
                found.update(range(first, last + 1))
    return found


class Text(unittest.TestCase):
    def strings(self, value):
        if isinstance(value, str):
            yield value
        elif isinstance(value, dict) and value.get("typed"):  # keyboard text is not markup
            yield from self.strings({k: v for k, v in value.items() if k not in ("typed", "rows")})
            yield from (row[0] for row in value["rows"])
        elif isinstance(value, dict):
            for k, v in value.items():
                if k not in ("sources", "source"):
                    yield from self.strings(v)
        elif isinstance(value, list):
            for v in value:
                yield from self.strings(v)

    def test_no_empty_boxes(self):
        """The bundled code face, which the sheets fall back on, has every sign they use."""
        font = printable(ROOT / "assets/fonts/JetBrainsMono-Regular.ttf")
        self.assertGreater(len(font), 500)
        for name, sheet in SHEETS.items():
            signs = {c for s in self.strings(sheet) for c in s if c != "\n"}
            self.assertEqual({c for c in signs if ord(c) not in font}, set(), name)

    def test_headings_use_letters_of_the_display_face(self):
        """Section names are chips in Fredoka, which has no Greek."""
        for sheet in SHEETS.values():
            for text in [sheet["title"], *(s["title"] for s in sheet["sections"])]:
                self.assertRegex(text, r"^[A-Za-z0-9 -]+$")

    def test_markup(self):
        commands = {r"\frac", r"\choose", r"\sqrt", r"\paren", r"\bar", r"\hat", r"\vec", r"\propto"}
        for name, sheet in SHEETS.items():
            for text in self.strings({**sheet, "sections": [
                    {**s, "items": [i for i in s["items"] if i["type"] != "code"]} for s in sheet["sections"]]}):
                self.assertLessEqual(set(re.findall(r"\\[a-z]+", text)), commands, (name, text))
                self.assertEqual(text.count("{"), text.count("}"), (name, text))
                self.assertNotRegex(text, r"[²³₀₁₂]|(?<![\w°])-\d", (name, text))


class Typing(unittest.TestCase):
    """Keyboard answers use only what a keyboard has, and say the same as the written form."""

    def rows(self):
        for name in ("apstats", "apes"):
            for _, t in items(name, "table"):
                if t.get("typed"):
                    yield from t["rows"]

    def test_plain_keys(self):
        rows = list(self.rows())
        self.assertGreater(len(rows), 20)
        for _, keys in rows:
            self.assertTrue(keys.isascii(), keys)

    def test_typed_math_has_the_same_value(self):
        typed = {written: keys for written, keys in self.rows()}

        def value(keys: str) -> float:
            keys = keys.split(" or ")[0].replace(" x ", " * ").replace("^", "**").replace("sqrt", "math.sqrt")
            self.assertRegex(keys, r"^[\d. ()*/+a-z-]+$")
            return eval(keys, {"math": math})  # noqa: S307 (our own strings, checked above)
        self.assertAlmostEqual(value(typed["\\paren{\\frac{2}{3}}^4"]), 16 / 81)
        self.assertAlmostEqual(value(typed["\\frac{8}{\\sqrt{50}}"]), 8 / 50 ** 0.5)
        self.assertAlmostEqual(value(typed["0.6^{5 − 1}(0.4)"]), 0.6 ** 4 * 0.4)
        self.assertAlmostEqual(value(typed["\\frac{8 + 4}{9 − 6}"]), 4)
        self.assertAlmostEqual(value(typed["\\frac{21}{4}"]), 5.25)
        self.assertAlmostEqual(value(typed["6 × 3"]), 18)


class Pseudocode(unittest.TestCase):
    def test_covers_what_the_questions_use(self):
        """Every instruction in a program of the app is explained on the sheet."""
        words = set()

        def programs(value):
            if isinstance(value, dict):
                if value.get("type") == "code":
                    yield value.get("text", "")
                for v in value.values():
                    yield from programs(v)
            elif isinstance(value, list):
                for v in value:
                    yield from programs(v)
        folder = ROOT / "content/exams/apcsp"
        for path in [*folder.glob("questions/**/*.json"), folder / "free_response.json"]:
            for text in programs(json.loads(path.read_text())):
                text = re.sub(r'"[^"]*"|<[^>]*>|(?m:^(?:I|II|III|IV)\. )', "", text)      # numerals number the lines of a two-answer question
                words.update(re.findall(r"\b[A-Z][A-Z_]+\b", text))
                words.update(re.findall(r"[←≠≤≥]", text))
        self.assertGreaterEqual(len(words), 20)
        listed = "\n".join(i["code"] for _, i in items("apcsp", "code"))
        missing = {w for w in words if not re.search(rf"(?<![A-Z_]){re.escape(w)}(?![A-Z_])", listed)}
        self.assertEqual(missing, set())


if __name__ == "__main__":
    unittest.main()
