"""Checks on the free-response tasks for AP Lang, AP Lit and AP CSP (``frq_english.py``)."""
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from content_gen import figures, free_response  # noqa: E402
from content_gen import frq_english as frq  # noqa: E402

# Sentences from works that are quoted in an essay but not shown with its task. Each was copied by
# script from the file named (Project Gutenberg, GITenberg mirrors) or read twice on the page named.
ELSEWHERE = {
    "argument-waiting": [  # The Age of Innocence, ebook 541
        "She never asked me.",
        "It's more real to me here than if I went up,",
    ],
    "argument-overlook": [
        # The Principles of Psychology, volume 2, ebook 57634
        "so the art of being wise is the art of knowing what to overlook.",
        # Rogers Commission report, volume 2, appendix F, nasa.gov/history/rogersrep/v2appf.htm
        "When playing Russian roulette the fact that the first shot got off safely is little comfort for the next.",
    ],
}
# Double quotation marks that are not quotations from a text: titles, sample phrases, words as words.
TITLES = {"The Wood-pile", "The Voyage", "he", "Days to enter?"}
ESSAYS = frq.ITEMS["aplang"] + frq.ITEMS["aplit"]


def plain(text):
    """Letters, digits and spaces only, so case, line breaks and marks do not matter."""
    text = text.lower().replace("’", "").replace("'", "").replace("‘", "")
    return " ".join(re.sub(r"[^a-z0-9$%]+", " ", text).split())


def shown(stim):
    if not stim:
        return ""
    return " ".join([stim.get("title", ""), stim.get("text", ""), str(stim.get("figure", ""))] + [shown(p) for p in stim.get("parts", [])])


def quotations(text):
    return re.findall(r"“([^”]*)”", text)


# ------------------------------------------------------------- a small interpreter for the sample programs

def translate(lines):
    """The exam's pseudocode, as far as the sample programs use it, turned into Python."""
    out, depth = [], 0
    for raw in lines:
        s = raw.strip()
        if s == "{":
            depth += 1
            continue
        if s == "}":
            depth -= 1
            continue
        s = s.replace("≥", ">=").replace("≤", "<=")
        s = re.sub(r"(\w+)\[(\w+)\]", r"at(\1, \2)", s)
        s = re.sub(r"\(size = 0\)", "(size == 0)", s)
        if m := re.fullmatch(r"PROCEDURE (\w+)\((\w*)\)", s):
            s = f"def {m[1]}({m[2]}):"
        elif m := re.fullmatch(r"FOR EACH (\w+) IN (\w+)", s):
            s = f"for {m[1]} in {m[2]}:"
        elif m := re.fullmatch(r"REPEAT UNTIL\((.*)\)", s):
            s = f"while not ({m[1]}):"
        elif m := re.fullmatch(r"REPEAT (\w+) TIMES", s):
            s = f"for _ in range({m[1]}):"
        elif m := re.fullmatch(r"IF\((.*)\)", s):
            s = f"if {m[1]}:"
        elif s == "ELSE":
            s = "else:"
        elif m := re.fullmatch(r"RETURN\((.*)\)", s):
            s = f"return {m[1]}"
        else:
            s = s.replace("←", "=")
        out.append("    " * depth + s)
    assert depth == 0
    return "\n".join(out)


def at(values, i):
    if not 1 <= i <= len(values):
        raise IndexError(i)
    return values[i - 1]


def run(lines, typed=(), **given):
    """Run a program with the given typed input; returns (what it displays, its variables)."""
    typed, screen = iter(typed), []
    env = {"at": at, "LENGTH": len, "APPEND": lambda xs, v: xs.append(v), "INPUT": lambda: next(typed),
           "DISPLAY": lambda v: screen.append(v), **given}
    exec(translate(lines), env)  # noqa: S102 - our own sample programs
    return screen, env


LOG = [30, 45, 10, 40, 50, 35, 0]
GROUPS = [4, 3, 5, 2, 6]


class Shape(unittest.TestCase):
    def test_valid_and_complete(self):
        kinds = {"aplang": ["Synthesis", "Rhetorical Analysis", "Argument", "Rhetorical Analysis"],
                 "aplit": ["Poetry Analysis", "Prose Fiction Analysis", "Literary Argument", "Prose Fiction Analysis"],
                 "apcsp": ["Written Response 1", "Written Response 2", "Written Response 2"]}
        self.assertEqual(set(frq.ITEMS), set(kinds))
        for exam, tasks in frq.ITEMS.items():
            self.assertEqual(free_response.problems(exam, tasks), [])
            self.assertEqual([t["kind"] for t in tasks], kinds[exam])

    def test_points(self):
        for t in ESSAYS:
            rows = [r["text"].split(".")[0].split(",")[0] for r in t["parts"][0]["rubric"]]
            self.assertEqual(rows, ["Thesis"] + ["Evidence and commentary"] * 4 + ["Sophistication"], t["id"])
        for t in frq.ITEMS["apcsp"]:
            self.assertEqual([p["label"] for p in t["parts"]], ["1"] if t["kind"].endswith("1") else ["2(a)", "2(b)", "2(c)"])
            for p in t["parts"]:
                self.assertEqual([r["points"] for r in p["rubric"]], [1])

    def test_essays_are_full_essays(self):
        for t in ESSAYS:
            answer = t["parts"][0]["answer"]
            self.assertTrue(500 <= len(answer.split()) <= 700, (t["id"], len(answer.split())))
            self.assertGreaterEqual(answer.count("\n\n"), 4)

    def test_plain_text(self):
        for tasks in frq.ITEMS.values():
            for t in tasks:
                for text in [p[k] for p in t["parts"] for k in ("prompt", "answer")] + [r["text"] for p in t["parts"] for r in p["rubric"]]:
                    self.assertNotRegex(text, r"\*\*|\\\(|^#|--|@@", t["id"])
                    self.assertNotIn("  ", text)
                    if t in ESSAYS:
                        self.assertNotRegex(text, "[\"']", t["id"])


class Quotations(unittest.TestCase):
    def test_every_quotation_is_in_its_text(self):
        for t in ESSAYS:
            texts = [plain(shown(t.get("stimulus")))] + [plain(s) for s in ELSEWHERE.get(t["id"], [])]
            answer = t["parts"][0]["answer"]
            found = [q for q in quotations(answer) if q.rstrip(".,?") not in TITLES]
            self.assertGreaterEqual(len(found), 2, t["id"])
            for q in found:
                self.assertTrue(any(f" {plain(q)} " in f" {body} " for body in texts), (t["id"], q))
            self.assertEqual(answer.count("“"), answer.count("”"), t["id"])

    def test_prompts_quote_exactly(self):
        q = quotations(frq.ARGUMENT["parts"][0]["prompt"])
        self.assertEqual(len(q), 1)
        self.assertIn(plain(q[0]), plain(ELSEWHERE["argument-overlook"][0]))

    def test_texts(self):
        sizes = {"lincoln": (600, 800), "stanton": (600, 800), "voyage": (600, 900), "chesnutt": (600, 900), "woodpile": (100, 400)}
        for key, (lo, hi) in sizes.items():
            self.assertTrue(lo <= len(frq.TEXTS[key].split()) <= hi, key)
        self.assertEqual(len(frq.TEXTS["woodpile"].split("\n")), 40)
        for key, body in frq.TEXTS.items():
            self.assertNotRegex(body, "[\"'_]|--", key)


class Synthesis(unittest.TestCase):
    def test_sources(self):
        parts = frq.STREETLIGHTS["parts"]
        self.assertEqual(len(parts), 6)
        for part, letter in zip(parts, "ABCDEF"):
            self.assertIn(f"Source {letter}", part.get("title") or part["figure"]["caption"])
        cited = set(re.findall(r"\(Source ([A-F])\)", frq.SYNTHESIS["parts"][0]["answer"]))
        self.assertGreaterEqual(len(cited), 3)
        for part in parts:
            if part["type"] == "figure":
                figures.validate(part["figure"])

    def test_town_figures(self):
        text = frq.STREETLIGHTS["parts"][1]["text"]
        used = 1240 * 60 * 4100 / 1000
        saved = 1240 * 30 * 6 * 365 / 1000
        self.assertEqual(round(used, -3), 305000)
        self.assertEqual(round(saved, -3), 81000)
        self.assertEqual(round(used * 0.15, -2), 45800)
        self.assertEqual(round(saved * 0.15, -2), 12200)
        self.assertEqual(1240 * 50, 62000)
        self.assertTrue(5 < 62000 / (saved * 0.15) < 5.25)
        for said in ("305,000", "81,000", "$45,800", "$12,200", "$62,000"):
            self.assertIn(said, text)

    def test_essay_reads_the_chart(self):
        essay, orchard = frq.SYNTHESIS["parts"][0]["answer"], dict(zip(frq.HOURS, frq.FOOT_COUNT["Orchard St"]))
        self.assertEqual((orchard["1–3"], orchard["3–5"], orchard["11–1"]), (2, 2, 8))
        self.assertEqual(frq.FOOT_COUNT["Mill St"][1], 40)
        self.assertIn("Mill Street had 40 people on foot and Orchard Street had 8", essay)


class LiteraryArgument(unittest.TestCase):
    def test_works(self):
        prompt = frq.WAITING["parts"][0]["prompt"]
        self.assertGreaterEqual(len(frq.WORKS), 30)
        titles = [w for w, _ in frq.WORKS]
        self.assertEqual(len(set(titles)), len(titles))
        self.assertEqual(titles, sorted(titles, key=lambda w: re.sub(r"^(The|A|An) ", "", w)))
        for title, author in frq.WORKS:
            self.assertIn(f"{title}, {author}", prompt)


class Programs(unittest.TestCase):
    streak = frq.STREAK_PROCEDURE
    ferry = frq.FERRY_PROCEDURE

    def longest(self, log, goal, lines=None):
        return run(lines or self.streak, practiceLog=list(log))[1]["longestStreak"](goal)

    def trips(self, groups, limit, lines=None):
        return run(lines or self.ferry, groups=list(groups))[1]["countTrips"](limit)

    def test_against_a_second_method(self):
        for log in (LOG, [], [30, 30], [0, 0], [45, 50], [10, 60, 60, 60]):
            for goal in (1, 30, 45):
                runs = "".join("x" if m >= goal else " " for m in log).split()
                self.assertEqual(self.longest(log, goal), max(map(len, runs), default=0))
        self.assertEqual(self.trips(GROUPS, 8), len([[4, 3], [5, 2], [6]]))
        self.assertEqual(self.trips([2, 2, 2, 2], 4), 2)

    def test_whole_programs(self):
        screen, _ = run(self.streak + frq.STREAK_STORE + frq.STREAK_CALL, [len(LOG), *LOG, 30])
        self.assertEqual(screen[-1], 3)
        screen, _ = run(self.ferry + frq.FERRY_STORE + frq.FERRY_CALL, [*GROUPS, 0, 8])
        self.assertEqual(screen[-1], 3)

    def test_streak_answers(self):
        def swap(old, new):
            changed = [line.replace(old, new) for line in self.streak]
            self.assertNotEqual(changed, self.streak)
            return changed

        self.assertEqual((self.longest(LOG, 30), self.longest(LOG, 30, swap("minutes ≥ goal", "minutes < goal"))), (3, 1))
        strict = swap("minutes ≥ goal", "minutes > goal")
        self.assertEqual((self.longest([30, 30], 30), self.longest([30, 30], 30, strict)), (2, 0))
        self.assertEqual((self.longest([45, 50], 30), self.longest([45, 50], 30, strict)), (2, 2))
        self.assertEqual(self.longest(LOG, 45), 1)

    def test_streak_without_a_parameter(self):
        """2(c): the procedure can read a variable set outside it, one of the two ways its answer gives."""
        lines = ["PROCEDURE longestStreak()"] + self.streak[1:]
        for goal, days in ((30, 3), (45, 1)):
            self.assertEqual(run(lines, practiceLog=list(LOG), goal=goal)[1]["longestStreak"](), days)

    def test_passage_is_not_called_below(self):
        """The app shows a passage above its prompt."""
        for t in ESSAYS:
            self.assertNotRegex(t["parts"][0]["prompt"], "passage below|below is|introduces each")

    def test_ferry_answers(self):
        loads = []
        lines = list(self.ferry)
        spot = lines.index("      i ← i + 1")
        env = run(lines[:spot] + ["      SEE(load)"] + lines[spot:], groups=list(GROUPS), SEE=loads.append)[1]
        self.assertEqual(env["countTrips"](8), 3)
        self.assertEqual(loads, [4, 7, 5, 7, 6])
        lines[spot - 1], lines[spot] = lines[spot], lines[spot - 1]
        with self.assertRaises(IndexError) as caught:
            self.trips(GROUPS, 8, lines)
        self.assertEqual(caught.exception.args, (6,))

    def test_reference_segments_come_from_the_program(self):
        for stim in (frq.STREAK, frq.FERRY):
            full = " ".join(stim["parts"][1]["text"].split())
            self.assertEqual(len(stim["parts"]), 6)
            for part in stim["parts"][2:]:
                self.assertIn(" ".join(part["text"].split()), full)


if __name__ == "__main__":
    unittest.main()
