"""Every computed question of AP Computer Science Principles, answered again from its text alone.

A solver for each family reads the prompt, the listing, the table or the drawing as a student does and works out
the answer without the generator's help; programs run on the interpreter in csp_pseudocode.py. Exactly
one option may be right, and it must be the keyed one. DRAWS questions of each family and tier, and the
notes that state a number are checked where a solver can.
"""
import itertools
import random
import re
import sys
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "tests"))

from content_gen import ap_data, csp_gen, registry, util  # noqa: E402
from csp_pseudocode import Endless, Machine, ProgramError, Robot, display  # noqa: E402

DRAWS = 60
SOLVE = {}


def families():
    out = {}
    for tiers in csp_gen.FAMILIES.values():
        for fns in tiers.values():
            for fn in fns:
                if fn.__name__.startswith("cp_"):
                    out[fn.__name__] = fn
    for _skill, fn, _n in ap_data.load()["apcsp"]:
        out[fn.__name__] = fn
    return out


def solves(*names):
    def keep(fn):
        SOLVE.update({n: fn for n in names})
        return fn
    return keep


def number(text):
    text = str(text).replace(",", "").replace("−", "-")
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)(?: seconds| megabits)?", text)
    return Fraction(m[1]) if m else None


def ints(text):
    return [int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", text)]


JOIN = {"join": lambda a, b: a + b, "part": lambda s, i, n: s[int(i) - 1:int(i) - 1 + int(n)]}


# Each solver takes (prompt, stimulus, options) and returns the options that are right.

@solves("cp_assign", "cp_cond", "cp_loop", "cp_list", "cp_proc", "cp_bool", "cp_each", "strings", "index_walk")
def runs(prompt, stim, options):
    shown = display(stim["text"], procedures=JOIN)
    return [o for o in options if o == shown]


@solves("input_loop")
def typed(prompt, stim, options):
    xs = [Fraction(x) for x in re.search(r"types ([\d, ]+) in that order", prompt)[1].split(", ")]
    shown = display(stim["text"], inputs=xs)
    return [o for o in options if o == shown]


def looks(n):
    """The most items a binary search of n sorted items examines, found by searching."""
    worst = 0
    for target in (range(n) if n <= 130 else [0, 1, n // 3, n - 2, n - 1, *random.Random(n).sample(range(n), 60)]):
        lo, hi, k = 0, n - 1, 0
        while lo <= hi:
            mid, k = (lo + hi) // 2, k + 1
            if mid == target:
                break
            lo, hi = (mid + 1, hi) if mid < target else (lo, mid - 1)
        worst = max(worst, k)
    return worst


@solves("cp_search")
def search(prompt, stim, options):
    if m := re.search(r"list \[([\d, ]+)\] from left to right for the value (\d+)", prompt):
        want = [int(x) for x in m[1].split(", ")].index(int(m[2])) + 1
    elif "about how many" in prompt:
        want = looks(ints(prompt)[0])
        assert all(abs(number(o) - want) >= 2 or number(o) == want for o in options), options
    elif "how many more items" in prompt:
        size, need = ints(prompt)
        assert need == looks(size)
        want = size - need
    else:
        need, size = ints(prompt)[:2]
        times = 2 if "twice as long" in prompt else int(re.search(r"(\d) times as long", prompt)[1])
        assert need == looks(size)
        want = looks(size * times)
    return [o for o in options if number(o) == want]


@solves("cp_binary")
def binary(prompt, stim, options):
    if m := re.search(r"binary number ([01]+)\?", prompt):
        want = sum(2 ** i for i, ch in enumerate(reversed(m[1])) if ch == "1")
    elif m := re.search(r"decimal number (\d+)\?", prompt):
        assert all(set(o) <= {"0", "1"} for o in options), options
        return [o for o in options if sum(2 ** i for i, ch in enumerate(reversed(o)) if ch == "1") == int(m[1])]
    elif m := re.search(r"How many different values can be represented with (\d+) bits", prompt):
        want = len(list(itertools.product("01", repeat=int(m[1]))))
    elif m := re.search(r"stored in (\d+) bits", prompt):
        want = sum(2 ** i for i in range(int(m[1])))
    elif m := re.search(r"each of ([\d,]+) ", prompt):
        want = next(b for b in range(1, 20) if 2 ** b >= int(m[1].replace(",", "")))
    else:
        a, b = ints(prompt)
        want = 2 ** b // 2 ** a
    return [o for o in options if number(o) == want]


def on_grid(text):
    grid, _, program = text.partition("\n\n")
    robot = Robot(grid)
    machine = Machine(robot=robot)
    try:
        machine.run(program)
    except ProgramError:
        return robot, True
    return robot, False


@solves("cp_robot")
def robot_ends(prompt, stim, options):
    robot, crashed = on_grid(stim["text"])
    assert not crashed and ("Filled squares" in prompt) == ("■" in stim["text"])
    return [o for o in options if o == robot.says()]


@solves("cp_robot_count")
def robot_counts(prompt, stim, options):
    robot, crashed = on_grid(stim["text"])
    assert not crashed
    return [o for o in options if number(o) == robot.moves]


def with_change(text, option):
    """The listing after the change that an option of cp_robot_fix describes."""
    lines = text.split("\n")
    places = {"first": 0, "second": 1, "third": 2}
    if m := re.fullmatch(r"Change the (\w+) loop to (REPEAT \d TIMES)", option):
        at = [i for i, x in enumerate(lines) if x.startswith("REPEAT")][places[m[1]]]
        lines[at] = m[2]
    else:
        m = re.fullmatch(r"Replace the (?:(\w+) turn, )?(ROTATE_\w+\(\)),? with (ROTATE_\w+\(\))", option)
        at = [i for i, x in enumerate(lines) if x.startswith("ROTATE")][places[m[1] or "first"]]
        assert lines[at] == m[2]
        lines[at] = m[3]
    return "\n".join(lines)


@solves("cp_robot_fix")
def robot_fixed(prompt, stim, options, notes=None):
    robot, crashed = on_grid(stim["text"])
    assert crashed or robot.at != robot.goal, "the program works as it is"
    right = []
    for o in options:
        robot, crashed = on_grid(with_change(stim["text"], o))
        if robot.at == robot.goal and not crashed:
            right.append(o)
        elif notes:
            r, c = map(int, re.search(r"row (\d), column (\d)", notes[o]).groups())
            assert (r, c) == robot.at and ("program stops there" in notes[o]) == crashed, (o, notes[o])
    return right


@solves("missing_condition")
def completes(prompt, stim, options):
    name = re.search(r"the list (\w+)", prompt)[1]
    n = ints(prompt.split(" are ")[-1]) if " are " in prompt else []
    want = (lambda x: sum(v > n[0] for v in x)) if "greater than" in prompt and "less than" not in prompt else \
        (lambda x: sum(v >= n[0] for v in x)) if "at least" in prompt else (lambda x: sum(v <= n[0] for v in x)) if "at most" in prompt else \
        (lambda x: sum(v % n[0] != 0 for v in x)) if "not divisible" in prompt else (lambda x: sum(v % n[0] == 0 for v in x)) if "divisible" in prompt else \
        (lambda x: sum(n[0] <= v <= n[1] for v in x)) if "both ends" in prompt else (lambda x: sum(v < n[0] or v > n[1] for v in x)) if "less than" in prompt else \
        (lambda x: x.index((max if "largest" in prompt else min)(x)) + 1) if "position" in prompt else (lambda x: (max if "largest" in prompt else min)(x))
    rng = random.Random(prompt)
    lists = [[Fraction(v) for v in rng.sample(range(1, 30), 7)] for _ in range(25)]
    return [o for o in options if all(display(stim["text"].replace("<MISSING CONDITION>", o), **{name: xs}) == str(want(xs)) for xs in lists)]


@solves("failing_test")
def fails(prompt, stim, options):
    out = []
    for o in options:
        if m := re.search(r"display “(\w+)” for anyone aged (\d+) or older and “(\w+)”", prompt):
            ok = display(stim["text"], age=Fraction(o)) == (m[1] if int(o) >= int(m[2]) else m[3])
        elif "For which list" in prompt:
            xs = [Fraction(x.replace("−", "-")) for x in o[1:-1].split(", ")]
            ok = number(display(stim["text"], nums=xs)) == (max if "largest" in prompt else min)(xs)
        else:
            a, b = map(int, re.search(r"both (\d+) and (\d+)", prompt).groups())
            ok = display(stim["text"], n=Fraction(o)) == ("yes" if int(o) % a == 0 == int(o) % b else "no")
        if not ok:
            out.append(o)
    return out


def cases(prompt):
    if m := re.match(r"(\w+) and (\w+) are Boolean", prompt):
        return [dict(zip(m.groups(), v)) for v in itertools.product((True, False), repeat=2)]
    return None


@solves("same_condition")
def same(prompt, stim, options):
    given = re.search(r"same value as (.*)\?", prompt)[1]
    tries = cases(prompt) or [{"n": Fraction(n, 2)} for n in range(-4, 60)]
    return [o for o in options if all(Machine(**c).value(o) == Machine(**c).value(given) for c in tries)]


@solves("one_line")
def one_line(prompt, stim, options):
    name = stim["text"].split("←")[0].split()[-1]
    if tries := cases(prompt):
        pass
    else:
        var = re.search(r"every value of (\w+)", prompt)[1]
        tries = [{var: Fraction(v)} for v in range(0, 100)]

    def after(program, given):
        m = Machine(**given)
        m.run(program)
        return m.vars[name]
    return [o for o in options if all(after(o, c) == after(stim["text"], c) for c in tries)]


@solves("two_programs")
def two(prompt, stim, options):
    one, other = (p.split("\n", 1)[1] for p in stim["text"].split("\n\n"))
    if "For which value" in prompt:
        return [o for o in options if display(one, x=Fraction(o)) != display(other, x=Fraction(o))]
    a, b = display(one), display(other)
    said = f"Both display {a}" if a == b else f"Program 1 displays {a} and Program 2 displays {b}"
    return [o for o in options if o == said]


def goal(prompt):
    """(name of the list or None, what the repaired program should show)"""
    what = re.search(r"should display (.*), but one line is wrong", prompt)[1]
    name = m[1] if (m := re.search(r"(?:the list|numbers of) (\w+)", what)) else None
    n = ints(what)
    table = [("the sum", lambda x: sum(x)), ("the product", lambda x: __import__("math").prod(x)), ("the average of the numbers", lambda x: Fraction(sum(x), len(x))),
             ("how many numbers in the list \\w+ are greater than \\d", lambda x: sum(v > n[0] for v in x)), ("greater than the number just before", lambda x: sum(b > a for a, b in zip(x, x[1:]))),
             ("the largest", lambda x: max(x)), ("even numbers", lambda x: sum(v % 2 == 0 for v in x)), ("from first to last", lambda x: list(x)), ("in reverse order", lambda x: [x[::-1]])]
    for pattern, f in table:
        if re.search(pattern, what):
            return name, (lambda x, f=f: f(x) if isinstance(f(x), list) else [f(x)])
    raise AssertionError(what)


@solves("repair")
def repaired(prompt, stim, options):
    from csp_pseudocode import show
    lines = stim["text"].split("\n")
    rng = random.Random(prompt)
    if "typed by the user" in prompt or "the user types" in prompt:
        down = "down to 1" in prompt
        tries = [dict(inputs=[Fraction(v)]) for v in (1, 2, 5, 9)] if down else [dict(inputs=[Fraction(a), Fraction(b)]) for a, b in ((4, 10), (7, 7), (3, 8), (1, 6))]
        wants = [[show(Fraction(v)) for v in range(int(t["inputs"][0]), 0, -1)] if down else [show(sum(t["inputs"]) / 2)] for t in tries]
    elif "digits" in prompt:
        values = [7, 10, 45, 100, 906, 1234]
        tries, wants = [dict(n=Fraction(v)) for v in values], [[str(len(str(v)))] for v in values]
    else:
        name, f = goal(prompt)
        lists = [[Fraction(v) for v in rng.sample(range(1, 40), k)] for k in (2, 3, 4, 5, 6) for _ in range(6)]
        tries, wants = [{name: xs} for xs in lists], [[show(v) for v in f(xs)] for xs in lists]

    def works(listing):
        for given, want in zip(tries, wants):
            try:
                if Machine(limit=3000, **given).run(listing) != want:
                    return False
            except (ProgramError, Endless):
                return False
        return True
    assert not works(lines), "the program works as it is"
    out = []
    for o in options:
        old, new = re.fullmatch(r"Change (.*?) to (.*)", o).groups()
        at = [i for i, x in enumerate(lines) if x.strip() == old]
        assert len(at) == 1, (old, lines)
        if works([*lines[:at[0]], new, *lines[at[0] + 1:]]):
            out.append(o)
    return out


ROMAN = ["I", "II", "III", "IV"]


@solves("two_conditions")
def true_conditions(prompt, stim, options):
    x, y = ints(prompt)
    true = [line.split(". ", 1)[0] for line in stim["text"].split("\n") if Machine(x=Fraction(x), y=Fraction(y)).value(line.split(". ", 1)[1])]
    return [o for o in options if o == " and ".join(true)]


@solves("two_calls")
def true_calls(prompt, stim, options):
    program, calls = stim["text"].split("\n\n")
    true = [c.split(". ")[0] for c in calls.split("\n") if display(f"{program}\nDISPLAY({c.split('. ')[1]})") == "true"]
    return [o for o in options if o == " and ".join(true)]


def drawn(stim):
    links = re.findall(r"(\w) and (\w)[;.]", stim["figure"]["alt"].split("The ")[0])
    shapes = stim["figure"]["elements"]
    assert len(links) == sum(e["type"] == "arrow" for e in shapes) and all(e.get("heads") == "none" for e in shapes if e["type"] == "arrow")
    return [frozenset(x) for x in links]


def joined(links, a, b, without=()):
    seen, new = {a}, {a}
    while new:
        new = {x for link in links if link & new for x in link if x not in without} - seen
        seen |= new
    return b in seen


@solves("network")
def networks(prompt, stim, options):
    links = drawn(stim)
    if m := re.search(r"path from device (\w) to device (\w)", prompt):
        ok = lambda p: p[0] == m[1] and p[-1] == m[2] and all(frozenset(x) in links for x in zip(p, p[1:]))
        return [o for o in options if ok(o.split("–"))]
    if m := re.search(r"from (\w) to (\w)\?", prompt):
        return [o for o in options if not joined(links, m[1], m[2], {o[-1]})]
    a, b = re.search(r"before (\w) can no longer send data to (\w)", prompt).groups()
    least = next(k for k in range(1, 9) if any(not joined([x for x in links if x not in lost], a, b) for lost in itertools.combinations(links, k)))
    return [o for o in options if number(o) == least]


@solves("shared_work")
def shared(prompt, stim, options):
    n = [Fraction(x) for x in re.findall(r"\d+(?:\.\d+)?", prompt)]
    if "What is the speedup" in prompt:
        slow, fast, _p = n
        return [o for o in options if number(o) == slow / fast]
    if "processors the speedup is" in prompt:
        slow, _p, up, _again = n
        return [o for o in options if number(o) == slow / up]
    if "independent tasks" in prompt:
        s, tasks, t, p = n
        busy = [Fraction(0)] * int(p)                       # hand each task to the processor that is free first
        for _ in range(int(tasks)):
            busy[busy.index(min(busy))] += t
        return [o for o in options if number(o) == s + max(busy)]
    if "Which statement about the speedup" in prompt:
        whole, s = n
        up = lambda p: whole / (s + (whole - s) / p)
        many = [up(p) for p in (1, 2, 4, 8, 64, 1000, 10 ** 6)]
        def true(o):
            if m := re.search(r"stays below (\d+)", o):
                return max(many) < int(m[1])
            if "never be more than 2" in o:
                return max(many) <= 2
            return all(abs(up(2 * p) - 2 * up(p)) < 1e-9 for p in (1, 2, 4)) if "doubles" in o else all(up(p) == p for p in (2, 4))
        return [o for o in options if true(o)]
    s, w, more, p = n
    return [o for o in options if number(o) == (s + w / p) - (s + w / more)]


def coded(s):
    out = ""
    while s:
        k = len(s) - len(s.lstrip(s[0]))
        out, s = out + s[0] + str(k), s[k:]
    return out


@solves("run_lengths")
def runs_coded(prompt, stim, options):
    if m := re.search(r"does ([A-Z]+) become", prompt):
        return [o for o in options if o == coded(m[1])]
    if m := re.search(r"does it shorten ([A-Z]+)\?", prompt):
        return [o for o in options if number(o) == len(m[1]) - len(coded(m[1]))]
    assert all(len(o) == 8 for o in options)
    return [o for o in options if len(coded(o)) > 8]


@solves("table_steps")
def steps(prompt, stim, options):
    heads, rows = stim["table"]["headers"], stim["table"]["rows"]
    rows = [{h: v if h == heads[0] else int(v) for h, v in zip(heads, r)} for r in rows]
    test = re.search(r"rows with (.*?)(?: and displays|\. | It doubles)", prompt)[1].rstrip(".")
    kept = [r for r in rows if Machine(**{h: Fraction(r[h]) for h in heads[1:]}).value(test)]
    assert any(re.search(rf"{h} [<>] {r[h]}\b", test) for r in rows for h in heads[1:]), "no row lies on the limit"
    if "how many rows are left" in prompt:
        want = len(kept)
    elif "It doubles" in prompt:
        h = re.search(r"It doubles (\w+)", prompt)[1]
        want = sum(2 * r[h] for r in kept)
    else:
        want = sum(r[re.search(r"values of (\w+)", prompt)[1]] for r in kept)
    return [o for o in options if number(o) == want]


@solves("growth")
def grows(prompt, stim, options):
    heads, rows = stim["table"]["headers"], [[int(x.replace(",", "")) for x in r] for r in stim["table"]["rows"]]
    column = lambda h: [r[heads.index(h)] for r in rows]
    laws = {"same": lambda k, n: k, "line": lambda k, n: Fraction(k * n, 4), "square": lambda k, n: Fraction(k * n * n, 16), "power": lambda k, n: 2 ** n}
    law = lambda h: next(name for name, f in laws.items() if [f(column(h)[0], n) for n in column("Items")] == column(h))
    assert sorted(law(h) for h in heads[1:]) == ["line", "power", "same", "square"]
    if "reasonable" in prompt:
        return [o for o in options if law(o[-1]) == "power"]
    h, n = re.search(r"method (\w) need for (\d+) items", prompt).groups()
    return [o for o in options if number(o) == laws[law(h)](column(h)[0], int(n))]


@solves("speedup")
def together(prompt, stim, options):
    t = [int(r[1]) for r in stim["table"]["rows"]]
    want = sum(t) if "one after another" in prompt else t[0] + max(t[1:]) if "Step A must finish" in prompt else \
        min(max(sum(x for x, s in zip(t, sides) if s), sum(x for x, s in zip(t, sides) if not s)) for sides in itertools.product((0, 1), repeat=len(t)))
    return [o for o in options if number(o) == want]


@solves("bits_needed")
def bits(prompt, stim, options):
    if m := re.search(r"uses (\d+) bits .* to use (\d+) bits", prompt):
        ratio = Fraction(2) ** (int(m[2]) - int(m[1]))
        return [o for o in options if {"It doubles": 2, "It is cut in half": Fraction(1, 2), "It is multiplied by 4": 4, "It is cut to a quarter": Fraction(1, 4)}.get(o) == ratio]
    n = int(re.search(r"(\d+) (?:different )?codes", prompt)[1])
    least = next(b for b in range(20) if 2 ** b >= n)
    return [o for o in options if number(o) == (least if "least number of bits" in prompt else 2 ** least - n)]


@solves("random_values")
def chances(prompt, stim, options):
    a_to_b = lambda text: [range(int(a), int(b) + 1) for a, b in re.findall(r"RANDOM\((\d+), (\d+)\)", text)]
    if "<MISSING CONDITION>" in prompt:
        share = Fraction(ints(prompt)[0], 100)
        out = []
        for o in options:
            values = a_to_b(o)[0]
            if Fraction(sum(Machine(random=lambda a, b, v=v: Fraction(v)).value(o) for v in values), len(values)) == share:
                out.append(o)
        return out
    can = {display(stim["text"], random=lambda a, b, v=v: Fraction(v)) for v in a_to_b(stim["text"])[0]}
    return [o for o in options if (o not in can if "NOT display" in prompt else number(o) == len(can))]


class EveryFamily(unittest.TestCase):
    """One test method a family is made below."""

    def check(self, name, fn):
        util.set_option_count(4)
        for tier in registry.DIFFICULTIES:
            rng, keys = random.Random(f"solve/{name}/{tier}"), []
            for _ in range(DRAWS):
                q = registry.run_family(fn, rng, tier)
                options = [c["text"] for c in q["choices"]]
                key = next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"])
                stim = q.get("stimulus")
                extra = {"notes": {c["text"]: c.get("rationale") or q["distractor_rationales"].get(c["id"], "") for c in q["choices"]}} if name == "cp_robot_fix" else {}
                self.assertEqual(SOLVE[name](q["prompt"], stim, options, **extra), [key], (name, tier, q["prompt"], stim, options))
                self.assertEqual(len(set(options)), 4)
                keys.append(key)
            self.assertGreaterEqual(len(set(keys)), 3, f"{name} {tier} has nearly always the same answer")


for _name, _fn in families().items():
    setattr(EveryFamily, f"test_{_name}", lambda self, n=_name, f=_fn: self.check(n, f))


class Tells(unittest.TestCase):
    def test_no_kind_of_repair_is_the_usual_answer(self):
        """Until v3.21 the medium tier's right answer was always the one option that replaced a turn."""
        fn = families()["cp_robot_fix"]
        for tier in registry.DIFFICULTIES:
            rng = random.Random(9)
            turns = alone = 0
            for _ in range(200):
                q = registry.run_family(fn, rng, tier)
                kinds = {c["id"]: c["text"].split()[0] for c in q["choices"]}
                right = kinds[q["correct_choice"]]
                turns += right == "Replace"
                alone += list(kinds.values()).count(right) == 1
            with self.subTest(tier=tier):
                self.assertTrue(0.15 < turns / 200 < 0.6, turns)
                self.assertLess(alone / 200, 0.45)

    def test_the_lower_of_two_neighbors_is_not_the_answer(self):
        """A made-up option was nearly always one more than the answer."""
        fams, seen, low = families(), 0, 0
        for name in ("cp_assign", "cp_cond", "cp_loop", "cp_list", "cp_proc", "cp_each"):
            rng = random.Random(4)
            for tier in registry.DIFFICULTIES:
                for _ in range(100):
                    q = registry.run_family(fams[name], rng, tier)
                    values = {c["id"]: number(c["text"]) for c in q["choices"]}
                    if None in values.values():
                        continue
                    pairs = [v for v in values.values() if v + 1 in values.values()]
                    if len(pairs) == 1:
                        seen += 1
                        low += values[q["correct_choice"]] == pairs[0]
        self.assertGreater(seen, 100)
        self.assertLess(low / seen, 0.5)


class Interpreter(unittest.TestCase):
    """The interpreter itself, against the reference sheet and the course description."""

    def test_values_and_order(self):
        for text, want in (("17 MOD 5", 2), ("17 / 5", Fraction(17, 5)), ("3 + 4 * 2", 11), ("10 − 6 MOD 4", 8), ("(1 + 2) * 3 − 4 / 2", 7), ("−3 + 5", 2)):
            self.assertEqual(Machine().value(text), want, text)
        for text, want in (("NOT(2 > 1) OR (3 = 3)", True), ("(2 ≥ 2) AND (1 ≠ 1)", False), ("NOT(NOT true)", True)):
            self.assertIs(Machine().value(text), want, text)

    def test_lists(self):
        self.assertEqual(display("a ← [20, 40, 60]\nINSERT(a, 2, 30)\nAPPEND(a, 70)\nREMOVE(a, 1)\nDISPLAY(a)\nDISPLAY(a[1])\nDISPLAY(LENGTH(a))"), "[30, 40, 60, 70] 30 4")
        self.assertEqual(display("a ← [1]\nb ← a\nAPPEND(b, 2)\nDISPLAY(a)"), "[1]")
        for line in ("a[0]", "a[4]"):
            with self.assertRaises(ProgramError):
                display(f"a ← [1, 2, 3]\nDISPLAY({line})")

    def test_loops_and_procedures(self):
        self.assertEqual(display("x ← 5\nREPEAT UNTIL(x > 3)\n{\n   x ← x + 1\n}\nDISPLAY(x)"), "5")            # tested before the first pass
        self.assertEqual(display("PROCEDURE f(a, b)\n{\n   IF(a > b)\n   {\n      RETURN(a)\n   }\n   RETURN(b)\n}\nDISPLAY(f(2, 9) + f(7, 1))"), "16")
        with self.assertRaises(Endless):
            display("n ← 7\nREPEAT UNTIL(n = 0)\n{\n   n ← n / 10\n}")

    def test_robot(self):
        self.assertEqual(on_grid("· · ·\n▶ · ■\n\nMOVE_FORWARD()\nROTATE_LEFT()\nMOVE_FORWARD()")[0].says(), "Row 1, column 2, facing up")
        robot, crashed = on_grid("▶ · ■\n\nREPEAT 3 TIMES\n{\n   MOVE_FORWARD()\n}")
        self.assertEqual((robot.at, crashed), ((1, 2), True))


class WrittenQuestions(unittest.TestCase):
    """The programs in the questions written by hand (topics_apcsp.SETS)."""

    def setUp(self):
        from content_gen import topics_apcsp
        self.sets = {s["id"]: s for s in topics_apcsp.SETS["apcsp"]}

    def test_programs(self):
        self.assertEqual(display(self.sets["copy-of-list"]["source"]["text"]), self.sets["copy-of-list"]["questions"][0][3])
        self.assertEqual(display(self.sets["list-more-players"]["source"]["text"], scores=[Fraction(x) for x in range(45)]), "44")
        with self.assertRaises(ProgramError):                   # a procedure without RETURN has no value to add
            display(self.sets["return-or-display"]["source"]["text"])
        rng = random.Random(1)
        wins = int(display(self.sets["sim-read-code"]["source"]["text"], random=rng.randint))
        self.assertTrue(190 < wins < 310)

    def test_numbers(self):
        """What the explanations work out."""
        self.assertEqual(200 * 8 / 40, 40)                                                     # bandwidth-time
        self.assertEqual([20 + 80 / p for p in (1, 2, 4, 8)], [100, 60, 40, 30])                # parallel-table
        rows = self.sets["parallel-table"]["source"]["table"]["rows"]
        self.assertEqual([int(r[1]) for r in rows], [100, 60, 40, 30])
        tested = [tuple(map(int, r[1:])) for r in self.sets["bias-skin-table"]["source"]["table"]["rows"]]
        self.assertEqual(sum(b for _, b in tested) / sum(a for a, _ in tested), 0.94)
        self.assertEqual([int(x, 2) for x in self.sets["order-binary"]["questions"][0][3].split(", ")], [7, 8, 11, 13])
        self.assertEqual(sum(int(r[2]) for r in self.sets["collab-perspective-table"]["source"]["table"]["rows"]), 38)
        self.assertEqual((looks(2_000_000), chr(0b01000001), 0b01000001), (21, "A", 65))         # library-choose, same-bits-meaning
        xs, at = [3, 8, 5, 12, 9, 15, 20], 0                                                    # binary-search-unsorted
        self.assertEqual((xs[3], xs[:3][1]), (12, 8))
        years = __import__("math").factorial(40) / 1e9 / 3.2e7                                   # heuristic-when: a billion orders a second
        self.assertGreater(years, 4.6e9)

    def test_lengths(self):
        """The right answer is not known by its length."""
        qs = [q for s in self.sets.values() for q in s["questions"]]
        longest = sum(len(right) > max(len(w) for w, _ in wrong) for _, _, _, right, wrong, _ in qs)
        shortest = sum(len(right) < min(len(w) for w, _ in wrong) for _, _, _, right, wrong, _ in qs)
        self.assertLess(longest / len(qs), 0.33)
        self.assertLess(shortest / len(qs), 0.33)


if __name__ == "__main__":
    unittest.main()
