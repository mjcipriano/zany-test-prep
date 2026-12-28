"""Reasoning questions for Physics 1, both economics courses and Computer Science Principles
(ap_reason*.py), with their keys worked out again by another route: formulas are evaluated
on numbers, markets are solved, tables are read and programs are run.

Run from the repo root:  python3 -m unittest tools.tests.test_ap_reason
"""
from __future__ import annotations

import collections
import itertools
import json
import math
import random
import re
import unittest

import yaml

from tools.tests import helpers
from content_gen import ap_data, ap_reason_econ as E, ap_reason_physics as P
from content_gen import exam_plans  # noqa: F401  (must load before ap_exams)
from content_gen.ap_exams import FIVE_CHOICES  # noqa: E402

EXAMS = helpers.ROOT / "content" / "exams"
COURSES = {"apphysics1": 14, "apmicro": 18, "apmacro": 18, "apcsp": 12}


def questions(exam):
    for path in sorted((EXAMS / exam / "questions").rglob("*-data.json")):
        for q in json.loads(path.read_text(encoding="utf-8")):
            if "reasoning" in q.get("tags", []):
                yield q


def family(q):
    return next(t[7:] for t in q["tags"] if t.startswith("family:"))


def key(q):
    return next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"])


def options(q):
    return [c["text"] for c in q["choices"]]


def num(s):
    return float(re.sub(r"[^\d.\-]", "", str(s).replace("−", "-")))


# ------------------------------------------------------------------- formulas as numbers

NAMES = {"sin θ": "S", "cos θ": "C", "tan θ": "(S/C)", "π": "(3.14159265358979)", "½": "0.5*", "¼": "0.25*"}


def value(expr, env):
    """The value of an answer such as "√(2gh − 2fL/m)" for the numbers in ``env``."""
    s = expr
    for a, b in NAMES.items():
        s = s.replace(a, b)
    s = s.replace("−", "-").replace("²", "**2").replace("³", "**3").replace("√(", "sqrt(")
    s = re.sub(r"√(\d+)", r"sqrt(\1)", s)
    tokens = re.findall(r"sqrt|\*\*2|\*\*3|\d+\.?\d*|[A-Za-zρωμθ]|[()+\-*/]", s)
    out, prev = [], None
    after = lambda t: t is not None and (t in ")" or t.startswith("**") or t[-1].isalnum()) and t != "sqrt"
    starts = lambda t: t[0].isalnum() or t == "("
    # A product written without a sign binds more tightly than "/": mv/2t is not used here, but T = a/(2b) is.
    for t in tokens:
        if prev is not None and after(prev) and starts(t):
            out.append("*")
        out.append(t)
        prev = t
    return eval("".join(out), {"sqrt": math.sqrt}, env)


def fall_time(h, g, frm=0.0):
    """Time to fall from depth ``frm`` to ``h`` by small steps, starting from rest at 0."""
    v = y = t = 0.0
    dt, start = 1e-5, None
    while y < h:
        if start is None and y >= frm:
            start = t
        v += g * dt
        y += v * dt
        t += dt
    return t - start


V = dict(v=6.0, a=2.5, h=1.7, g=9.8, m=0.8, F=5.0, S=0.6, C=0.8, r=3.0, R=0.45, d=4.0, f=1.1, L=2.2, k=140.0, x=0.12, t=0.3, W=33.0, M=2.6, I=0.7, A=0.3, T=1.9, V=0.004, D=1000.0, q=1.0)
V["μ"], V["ρ"] = 0.3, 640.0


def expected():
    """The same quantities by another route: steps in time, energy accounts, systems of equations."""
    e = V
    third = (e["m"] + 3 * e["m"])
    disk = 0.5 * e["M"] * e["R"] ** 2
    dt = 1e-5
    # average speed times time for braking
    brake = (e["v"] / 2) * (e["v"] / e["a"])
    # rolling disk: energy per kilogram split 2 : 1 between moving and turning
    roll = math.sqrt(2 * (2 / 3) * e["g"] * e["h"])
    # a spring's period from the time to go from A to 0, by steps, with stiffness 2k
    xs, vs, n = 1.0, 0.0, 0
    while xs > 0:
        vs -= 2 * e["k"] / e["m"] * xs * dt
        xs += vs * dt
        n += 1
    return {
        ("motion_1d", "medium"): brake, ("motion_1d", "hard"): fall_time(e["h"] / 2, e["g"]),
        ("motion_2d", "medium"): e["v"] * fall_time(e["h"], e["g"]), ("motion_2d", "hard"): e["v"] * e["C"],
        ("newtons_laws", "medium"): e["F"] - e["m"] * e["F"] / (3 * e["m"]), ("newtons_laws", "hard"): (3 * e["m"] - e["m"]) * e["g"] / third,
        ("friction_inclines", "medium"): (e["m"] * e["g"] * e["S"] - e["μ"] * e["m"] * e["g"] * e["C"]) / e["m"], ("friction_inclines", "hard"): e["S"] / e["C"],
        ("circular_gravity", "medium"): math.sqrt(e["μ"] * e["m"] * e["g"] * e["r"] / e["m"]), ("circular_gravity", "hard"): e["g"] * (e["R"] / (3 * e["R"])) ** 2,
        ("work_power", "medium"): e["F"] * e["C"] * e["d"], ("work_power", "hard"): 0.5 * e["m"] * e["v"] ** 2 / e["t"],
        ("energy_conservation", "medium"): 0.5 * e["k"] * e["x"] ** 2 / (e["m"] * e["g"]), ("energy_conservation", "hard"): math.sqrt(2 / e["m"] * (e["m"] * e["g"] * e["h"] - e["f"] * e["L"])),
        ("impulse_momentum", "medium"): (e["m"] * e["v"] - -e["m"] * e["v"]) / e["t"], ("impulse_momentum", "hard"): sum(e["F"] * (i + 0.5) / 1000 * e["t"] / 1000 for i in range(1000)) / e["m"],
        ("collisions", "medium"): e["m"] * e["v"] / third, ("collisions", "hard"): 1 - (0.5 * third * (e["m"] * e["v"] / third) ** 2) / (0.5 * e["m"] * e["v"] ** 2),
        ("torque_equilibrium", "medium"): e["W"] * (e["L"] / 2) / e["L"], ("torque_equilibrium", "hard"): e["W"] * (e["L"] / 4) / e["L"],
        ("rotational_dynamics", "medium"): e["F"] * e["R"] / disk, ("rotational_dynamics", "hard"): e["m"] * e["g"] * e["R"] / (disk + e["m"] * e["R"] ** 2) * e["R"],
        ("rotational_energy", "medium"): roll, ("rotational_energy", "hard"): (0.5 * disk * (e["v"] / e["R"]) ** 2) / (0.5 * disk * (e["v"] / e["R"]) ** 2 + 0.5 * e["M"] * e["v"] ** 2),
        ("angular_momentum_orbits", "medium"): e["m"] * e["v"] * e["r"] / (e["m"] * 3 * e["r"]), ("angular_momentum_orbits", "hard"): e["m"] * e["v"] * e["R"] / (e["I"] + e["m"] * e["R"] ** 2),
        ("shm_period", "medium"): 4 * n * dt, ("shm_period", "hard"): e["T"] * math.sqrt(4),
        ("shm_energy", "medium"): 1 - (e["A"] / 2) ** 2 / e["A"] ** 2, ("shm_energy", "hard"): math.sqrt((e["k"] * e["A"] ** 2 - e["k"] * e["x"] ** 2) / e["m"]),
        ("pressure_buoyancy", "medium"): e["ρ"] / e["D"], ("pressure_buoyancy", "hard"): e["D"] * e["V"] * e["g"] - e["ρ"] * e["V"] * e["g"],
        ("fluid_flow", "medium"): math.sqrt(2 * e["ρ"] * e["g"] * e["h"] / e["ρ"]), ("fluid_flow", "hard"): 0.5 * e["ρ"] * ((4 * e["v"]) ** 2 - e["v"] ** 2),
    }


SYMBOL = {"the initial speed": "v", "the size of the acceleration": "a", "the height of the drop": "h", "the gravitational field strength": "g", "the launch speed": "v", "the speed at the edge": "v", "the height of the table": "h", "the force": "F",
          "the mass of the cart": "m", "the coefficient of kinetic friction": "μ", "the speed": "v", "the radius of the circle": "r", "the mass of the ball": "m", "the mass of one sphere": "m", "the distance between their centers": "r", "the mass of the load": "m",
          "the speed of the truck": "v", "the mass of the truck": "m", "the compression of the spring": "x", "the mass of the marble": "m", "the spring constant": "k", "the speed of the ball": "v", "the time taken to stop it": "t", "the mass of the clay": "m",
          "the speed of the clay": "v", "the mass of the block": "M", "the weight": "W", "the distance of the weight from the pivot": "d", "the distance of the push from the pivot": "L", "the distance of each mass from the center": "r", "the torque": "T", "each mass": "m",
          "the angular speed": "ω", "the rotational inertia": "I", "the radius of the orbit": "r", "the mass of the planet": "M", "the mass of the satellite": "", "the amplitude": "A", "the length of the string": "L", "the mass of the bob": "", "the mass of the stone": "",
          "the mass of the crate": "", "the volume of the block": "V", "the density of the liquid": "ρ", "the depth of the block": "", "the depth": "h", "the size of the sensor": "", "the diameter of the pipe at that point": "d", "the volume of water passing each second": "Q"}


class PhysicsTests(unittest.TestCase):
    def test_answers_in_symbols(self):
        """The keyed formula gives the number found another way, and no other option does."""
        want = expected()
        env = {**V, "ω": 1.0}
        for skill, tiers in P.SYMBOLS.items():
            for tier, (prompt, right, wrong, _) in tiers.items():
                with self.subTest(skill=skill, tier=tier):
                    self.assertAlmostEqual(value(right, env) / want[skill, tier], 1, delta=0.002, msg=f"{prompt} {right}")
                    for option, _ in wrong:
                        self.assertGreater(abs(value(option, env) / want[skill, tier] - 1), 0.01, f"{prompt} {option} is also right")

    def test_exponents_follow_from_the_laws(self):
        """Each exponent in LAWS is the one the printed formula has, found by changing the variable a little."""
        for skill, rows in P.LAWS.items():
            for setting, what, law, powers in rows:
                right = re.split(r" [=≈] ", law)[1].replace("Δt", "t").replace("τ", "T").replace("m₁m₂", "mq").replace("sin 2θ", "S").replace("ρVg", "ρVg")
                env = {**V, "G": 1.0, "ω": 3.0, "Q": 2.0}
                right = re.sub(r"\s*/\s*g$", "/g", right)
                for name, power in powers.items():
                    symbol = SYMBOL[name]
                    if law == "T = 2π√(m/k)" and name == "the mass of the block" or law.startswith("v = A") and name == "the mass of the block":
                        symbol = "m"
                    if law == "K = ½kA²" and name == "the mass of the block" or law.startswith("R = v²") and name == "the mass of the ball" or law == "T = 2π√(m/k)" and name == "the amplitude":
                        symbol = ""
                    with self.subTest(skill=skill, variable=name):
                        if not symbol:
                            self.assertEqual(power, 0)
                            continue
                        self.assertIn(symbol, right)
                        up = value(right, {**env, symbol: env[symbol] * 1.01})
                        self.assertAlmostEqual(math.log(up / value(right, env)) / math.log(1.01), float(power), places=6)

    def test_scaling_keys(self):
        """The factor in the key is the product of the changes raised to their exponents."""
        change = {"doubled": 2, "tripled": 3, "made four times as large": 4, "halved": 1 / 2, "cut to one third": 1 / 3, "cut to one fourth": 1 / 4}

        def factor(text):
            if text.startswith("The same"):
                return 1.0
            return value(text.split(" ")[0], {})
        seen = 0
        for q in questions("apphysics1"):
            if family(q) != "scaling":
                continue
            p = q["prompt"]
            _, _, _, powers = next(r for r in P.LAWS[q["skill"]] if p.startswith(r[0]) and (r[1] in p))
            found = {n: change[m[1]] for n in powers for m in [re.search(rf"\b{re.escape(n)} is ({'|'.join(change)})", p)] if m}
            want = 1.0
            for n, c in found.items():
                want *= c ** float(powers[n])
            if q["difficulty"] == "hard":
                b = re.search(r"what must (.+?) become", p)[1]
                want = (1 / want) ** (1 / float(powers[b]))
            with self.subTest(question=q["question_id"]):
                self.assertEqual(len(found), 2 if q["difficulty"] == "medium" else 1)
                self.assertEqual([o for o in options(q) if abs(factor(o) / want - 1) < 1e-9], [key(q)])
            seen += 1
        self.assertGreater(seen, 140)


# ------------------------------------------------------------------- economics

# The start of a question: how demand and supply move in the market it names, and which
# phrases are that market's price and quantity.
MARKETS = {
    "The price of flour rises": (0, -1), "Incomes rise, and restaurant": (1, 0), "Incomes rise, and secondhand": (-1, 0), "The price of tea rises": (1, 0), "The price of printers rises": (-1, 0), "The wage of orchard workers rises": (0, -1),
    "The price of furniture rises": (1, 0), "Many new workers train": (0, 1), "The wage of warehouse workers rises": (1, 0), "Households decide to save a larger": (0, 1), "Businesses expect new equipment to be more": (1, 0), "Foreign investors decide to buy more": (1, 0),
    "Households become much more confident": (1, 0), "The world price of oil, an important input, rises": (0, -1), "Incomes rise in the countries": (1, 0), "The government raises its spending": (1, 0), "The government cuts income taxes": (1, 0), "The Federal Reserve lowers": (1, 0),
    "Making steel harms people nearby. The government starts": (0, -1), "Flu shots protect people who do not get them. The government starts": (0, 1),
}
PRICE = re.compile(r"^the (price (?!at)(?!buyers).*|wage|rent|real interest rate|value of the dollar)$|^the price buyers pay$|^the price level$")
QUANTITY = re.compile(r"^the (quantity of (?!money).*|number of (meals|coats|carpenters|electricians|robots|shots).*)$|^real output$|^the quantity sold$")


TABLES = {"labor_schedule", "cost_schedule", "demand_schedule", "price_basket", "gdp_table", "t_account"}


def solve(dd, ds):
    """Price and quantity where 100 + 10·dd − P = −20 + 10·ds + P."""
    p = (120 + 10 * dd - 10 * ds) / 2
    return p, 100 + 10 * dd - p


class EconomicsTests(unittest.TestCase):
    def test_chains_agree_with_solved_markets(self):
        p0, q0 = solve(0, 0)
        checked = 0
        for skill, rows in E.CHAINS.items():
            for first, other, effects, *_ in rows:
                shift = next((v for k, v in MARKETS.items() if first.startswith(k)), None)
                if shift is None:
                    continue
                p1, q1 = solve(*shift)
                sign = lambda d: (d > 0) - (d < 0)
                for var, way, _ in effects:
                    if skill in ("mac_fiscal", "mac_monetary") and ("interest" in var or "dollar" in var):
                        continue                  # another market
                    if PRICE.match(var):
                        with self.subTest(case=first, variable=var):
                            self.assertEqual(way, sign(p1 - p0))
                            checked += 1
                    elif QUANTITY.match(var):
                        with self.subTest(case=first, variable=var):
                            self.assertEqual(way, sign(q1 - q0))
                            checked += 1
        self.assertGreater(checked, 34)

    def test_opposite_pairs(self):
        """Output and unemployment part ways, as do interest rates and bond prices, or the price
        of a currency and net exports, in every chain that names both."""
        apart = [("real output", "unemployment"), ("the nominal interest rate", "+bond prices"), ("the federal funds rate", "+bond prices"), ("the real interest rate", "private investment"),
                 ("the value of the dollar", "+U.S. net exports"), ("the value of the dollar", "+net exports"), ("the value of the dollar", "the value of the peso"), ("+U.S. exports", "+U.S. imports")]
        for rows in E.CHAINS.values():
            for first, _, effects, *_ in rows:
                way = {v: w for v, w, _ in effects}
                for a, b in apart:
                    if a in way and b in way:
                        with self.subTest(case=first, pair=(a, b)):
                            self.assertEqual(way[a], -way[b])

    def test_two_shifts(self):
        demand = {"More people": 1, "Incomes rise": 1, "The price of a substitute rises": 1, "The price of a complement falls": 1, "Fewer people": -1, "Incomes fall": -1, "The price of a substitute falls": -1, "The price of a complement rises": -1}
        supply = {"becomes cheaper": 1, "cuts the cost": 1, "new sellers enter": 1, "becomes more expensive": -1, "a new tax": -1, "sellers leave": -1}
        for exam in ("apmicro", "apmacro"):
            for q in questions(exam):
                if family(q) != "two_shifts":
                    continue
                d = next(v for k, v in demand.items() if k in q["prompt"])
                s = next(v for k, v in supply.items() if k in q["prompt"])
                ends = [solve(d * i, s * j) for i, j in itertools.product((0.5, 1, 2), repeat=2)]
                p0, q0 = solve(0, 0)
                sure = {name: {(x > b) - (x < b) for x in xs} for name, xs, b in (("price", [e[0] for e in ends], p0), ("quantity", [e[1] for e in ends], q0))}
                name = next(n for n, v in sure.items() if len(v) == 1)
                self.assertEqual(sum(len(v) == 1 for v in sure.values()), 1)
                want = f"The {name} {'rises' if sure[name] == {1} else 'falls'}"
                with self.subTest(question=q["question_id"]):
                    self.assertTrue(key(q).startswith(want), q["prompt"])

    def table_answer(self, q):
        p, f = q["prompt"], family(q)
        rows = q["stimulus"]["table"]["rows"]
        col = lambda i: [num(r[i]) for r in rows]
        if f == "labor_schedule":
            out = col(1)
            mp = [b - a for a, b in zip(out, out[1:])]
            if m := re.search(r"product of worker (\d)", p):
                return mp[int(m[1]) - 1]
            if "diminishing" in p:
                return next(i + 2 for i, (a, b) in enumerate(zip(mp, mp[1:])) if b < a)
            price, wage = map(num, re.findall(r"\$([\d,]+)", p))
            return max(range(len(out)), key=lambda n: price * out[n] - wage * n)
        if f == "cost_schedule":
            tc = col(1)
            if m := re.search(r"marginal cost of unit (\d)", p):
                return tc[int(m[1])] - tc[int(m[1]) - 1]
            if m := re.search(r"average (\w+) cost of (\d) units", p):
                n = int(m[2])
                return {"total": tc[n], "variable": tc[n] - tc[0], "fixed": tc[0]}[m[1]] / n
            price = num(re.search(r"at \$(\d+) a unit", p)[1])
            return max(range(len(tc)), key=lambda n: price * n - tc[n])
        if f == "demand_schedule":
            P_ = [0, *col(1)]
            tr = [n * x for n, x in enumerate(P_)]
            if m := re.search(r"sells (\d) units", p):
                return tr[int(m[1])]
            if m := re.search(r"marginal revenue of unit (\d)", p):
                return tr[int(m[1])] - tr[int(m[1]) - 1]
            c = num(re.search(r"monopolist \$(\d+) to make", p)[1])
            return P_[max(range(1, len(P_)), key=lambda n: tr[n] - c * n)]
        if f == "price_basket":
            n, a, b = col(1), col(2), col(3)
            c1, c2 = sum(x * y for x, y in zip(n, a)), sum(x * y for x, y in zip(n, b))
            if "basket cost" in p:
                return c2
            if "consumer price index" in p:
                return 100 * c2 / c1
            w1, w2 = (num(x) for x in re.findall(r"\$([\d.]+)", p))
            d = w2 / c2 - w1 / c1
            return "It did not change" if abs(d) < 1e-9 else "It rose" if d > 0 else "It fell"
        if f == "gdp_table":
            q1, p1, q2, p2 = (col(i) for i in range(1, 5))
            nominal, real = sum(x * y for x, y in zip(q2, p2)), sum(x * y for x, y in zip(q2, p1))
            return nominal if "nominal" in p else real if "real GDP" in p else 100 * nominal / real
        if f == "t_account":
            rr = num(re.search(r"hold (\d+)%", q["stimulus"]["table"]["caption"])[1]) / 100
            res, dep = num(rows[0][1]), num(rows[0][3])
            self.assertEqual(sum(num(r[1]) for r in rows), sum(num(r[3]) for r in rows if r[3]))
            return rr * dep if "required reserves" in p else res - rr * dep if "this bank increase" in p else (res - rr * dep) / rr

    def test_tables(self):
        seen = collections.Counter()
        for exam in ("apmicro", "apmacro"):
            for q in questions(exam):
                if family(q) not in TABLES:                    # the topic modules' families have tests of their own
                    continue
                want = self.table_answer(q)
                seen[family(q)] += 1
                with self.subTest(question=q["question_id"]):
                    if isinstance(want, str):
                        self.assertTrue(key(q).startswith(want), q["prompt"])
                    else:
                        self.assertEqual([o for o in options(q) if abs(num(o) - want) < 0.006], [key(q)], f"{q['prompt']} {want}")
        self.assertEqual(set(seen), TABLES)


# ------------------------------------------------------------------- programs

class OneList(list):
    """A list whose first position is 1, as on the exam's reference sheet."""

    def __getitem__(self, i):
        if i < 1:
            raise IndexError(i)
        return super().__getitem__(i - 1)


def python(expr):
    s = expr.replace("≥", ">=").replace("≤", "<=").replace("≠", "!=").replace("−", "-")
    s = re.sub(r"(?<![<>!=])=(?!=)", "==", s)
    for a, b in (("MOD", "%"), ("AND", " and "), ("OR", " or "), ("NOT", " not ")):
        s = re.sub(rf"\b{a}\b", b, s)
    return s.strip()


def run(program, **env):
    """Run a program in the exam's pseudocode and return what it displays."""
    lines, out = [ln.strip() for ln in program.split("\n")], []
    env = {**env, "LENGTH": len, "__builtins__": {}}

    def end(i):
        depth = 0
        for j in range(i, len(lines)):
            depth += (lines[j] == "{") - (lines[j] == "}")
            if depth == 0:
                return j

    def go(i, stop):
        while i < stop:
            ln = lines[i]
            if m := re.fullmatch(r"IF\((.*)\)", ln):
                j = end(i + 1)
                yes = eval(python(m[1]), env)
                if yes:
                    go(i + 2, j)
                i = j + 1
                if i < stop and lines[i] == "ELSE":
                    k = end(i + 1)
                    if not yes:
                        go(i + 2, k)
                    i = k + 1
            elif m := re.fullmatch(r"FOR EACH (\w+) IN (\w+)", ln):
                j = end(i + 1)
                for x in list(env[m[2]]):
                    env[m[1]] = x
                    go(i + 2, j)
                i = j + 1
            elif m := re.fullmatch(r"REPEAT (.*) TIMES", ln):
                j = end(i + 1)
                for _ in range(eval(python(m[1]), env)):
                    go(i + 2, j)
                i = j + 1
            elif m := re.fullmatch(r"DISPLAY\((.*)\)", ln):
                out.append(eval(python(m[1]), env))
                i += 1
            else:
                name, expr = ln.split(" ← ")
                env[name] = eval(python(expr), env)
                i += 1
    go(0, len(lines))
    return out


class ProgramTests(unittest.TestCase):
    def setUp(self):
        self.all = list(questions("apcsp"))

    def spec(self, prompt):
        """What the program is meant to display, read from the question."""
        if m := re.search(r"are greater than (\d+)\.", prompt):
            return lambda xs: sum(x > int(m[1]) for x in xs)
        if m := re.search(r"are at least (\d+)\.", prompt):
            return lambda xs: sum(x >= int(m[1]) for x in xs)
        if m := re.search(r"are at most (\d+)\.", prompt):
            return lambda xs: sum(x <= int(m[1]) for x in xs)
        if m := re.search(r"are not divisible by (\d+)\.", prompt):
            return lambda xs: sum(x % int(m[1]) != 0 for x in xs)
        if m := re.search(r"are divisible by (\d+)\.", prompt):
            return lambda xs: sum(x % int(m[1]) == 0 for x in xs)
        if m := re.search(r"are from (\d+) to (\d+),", prompt):
            return lambda xs: sum(int(m[1]) <= x <= int(m[2]) for x in xs)
        if m := re.search(r"are less than (\d+) or greater than (\d+)\.", prompt):
            return lambda xs: sum(x < int(m[1]) or x > int(m[2]) for x in xs)
        best = max if "largest" in prompt else min
        return (lambda xs: list(xs).index(best(xs)) + 1) if "position" in prompt else (lambda xs: best(xs))

    def test_missing_conditions(self):
        """Run on 300 lists, the keyed condition is always right and every other is sometimes wrong."""
        rng, seen = random.Random(3), 0
        for q in self.all:
            if family(q) != "missing_condition":
                continue
            name = re.search(r"the list (\w+)", q["prompt"])[1]
            want, text = self.spec(q["prompt"]), q["stimulus"]["text"]
            lists = [OneList(rng.sample(range(1, 30), 6)) for _ in range(300)]
            for o in options(q):
                ok = all(run(text.replace("<MISSING CONDITION>", o), **{name: xs}) == [want(xs)] for xs in lists)
                with self.subTest(question=q["question_id"], option=o):
                    self.assertEqual(ok, o == key(q))
            seen += 1
        self.assertGreater(seen, 20)

    def test_failing_tests(self):
        """Only the keyed input makes the program differ from what it should do."""
        seen = 0
        for q in self.all:
            if family(q) != "failing_test":
                continue
            p, text = q["prompt"], q["stimulus"]["text"]
            wrong = []
            for o in options(q):
                if "value of age" in p:
                    m = re.search(r"display “(\w+)” for anyone aged (\d+) or older and “(\w+)”", p)
                    ok = run(text, age=int(o)) == [m[1] if int(o) >= int(m[2]) else m[3]]
                elif "For which list" in p:
                    xs = OneList(json.loads(o.replace("−", "-")))
                    ok = run(text, nums=xs) == [(max if "largest" in p else min)(xs)]
                else:
                    a, b = map(int, re.search(r"both (\d+) and (\d+)", p).groups())
                    ok = run(text, n=int(o)) == ["yes" if int(o) % a == 0 and int(o) % b == 0 else "no"]
                if not ok:
                    wrong.append(o)
            seen += 1
            with self.subTest(question=q["question_id"]):
                self.assertEqual(wrong, [key(q)])
        self.assertEqual(seen, 18)

    def test_same_conditions(self):
        for q in self.all:
            if family(q) != "same_condition":
                continue
            given = re.search(r"same value as (.*)\?", q["prompt"])[1]
            if m := re.match(r"(\w+) and (\w+) are Boolean", q["prompt"]):
                cases = [dict(zip(m.groups(), v)) for v in itertools.product((True, False), repeat=2)]
            else:
                cases = [{"n": n} for n in range(-5, 40)]
            same = lambda o: all(bool(eval(python(o), {}, c)) == bool(eval(python(given), {}, c)) for c in cases)
            with self.subTest(question=q["question_id"]):
                self.assertEqual([o for o in options(q) if same(o)], [key(q)])

    def test_steps_and_bits_and_random_values(self):
        for q in self.all:
            p, f = q["prompt"], family(q)
            want = None
            if f == "speedup":
                t = [int(r[1]) for r in q["stimulus"]["table"]["rows"]]
                if "one after another" in p:
                    want = sum(t)
                elif "two identical processors" in p:
                    want = min(max(sum(s), sum(t) - sum(s)) for n in range(len(t) + 1) for s in itertools.combinations(t, n))
                else:
                    want = t[0] + max(t[1:])
            elif f == "bits_needed":
                if m := re.search(r"uses (\d+) bits .* to use (\d+) bits", p):
                    ratio = 2 ** int(m[2]) / 2 ** int(m[1])
                    self.assertEqual(key(q), {2: "It doubles", 0.5: "It is cut in half", 4: "It is multiplied by 4"}[ratio])
                    continue
                n = int(re.search(r"(\d+) (?:different )?codes", p)[1])
                bits = next(b for b in range(20) if 2 ** b >= n)
                want = bits if "least number of bits" in p else 2 ** bits - n
            elif f == "random_values":
                if "<MISSING" in p:
                    pct = int(re.search(r"(\d+)% of the time", p)[1])
                    share = {}
                    for o in options(q):
                        lo, hi, cond = re.match(r"RANDOM\((\d+), (\d+)\) (.*)", o).groups()
                        vals = range(int(lo), int(hi) + 1)
                        share[o] = 100 * sum(eval(python(f"{v} {cond}")) for v in vals) / len(vals)
                    self.assertEqual([o for o, s in share.items() if abs(s - pct) < 1e-9], [key(q)], q["question_id"])
                    continue
                lo, hi = map(int, re.search(r"RANDOM\((\d+), (\d+)\)", q["stimulus"]["text"]).groups())
                text = re.sub(r"RANDOM\(\d+, \d+\)", "<V>", q["stimulus"]["text"])
                shown = {run(text.replace("<V>", str(v)))[0] for v in range(lo, hi + 1)}
                if "NOT display" in p:
                    self.assertEqual([o for o in options(q) if int(o) not in shown], [key(q)], q["question_id"])
                    continue
                want = len(shown)
            if want is not None:
                with self.subTest(question=q["question_id"]):
                    self.assertEqual([o for o in options(q) if num(o) == want], [key(q)], p)


class ShapeTests(unittest.TestCase):
    def test_counts_tags_and_practice_tests(self):
        for exam, share in COURSES.items():
            qs = list(questions(exam))
            with self.subTest(exam=exam):
                self.assertGreaterEqual(len(qs), 5 * share)
                self.assertTrue(all(q["subskill"] == "reasoning" and len(set(options(q))) == (5 if exam in FIVE_CHOICES else 4) for q in qs))
                self.assertEqual({q["skill"] for q in qs}, {row[0] for row in ap_data.load()[exam] if getattr(row[1], "sub", "reasoning") == "reasoning"})
                modules = yaml.safe_load((EXAMS / exam / "exam.yaml").read_text(encoding="utf-8"))["timed_test"]["modules"]
                self.assertIn({"tag": "reasoning", "count": share}, modules[0]["quotas"])

    def test_tables_fit_a_phone(self):
        """As in test_ap_data.py."""
        for exam in COURSES:
            for q in questions(exam):
                if t := (q.get("stimulus") or {}).get("table"):
                    width = sum(max(8.2 * len(h), *(7.4 * len(str(c)) for c in cells)) + 18 for h, *cells in zip(t["headers"], *t["rows"]))
                    with self.subTest(question=q["question_id"]):
                        self.assertLessEqual(width, 312, t["headers"])


if __name__ == "__main__":
    unittest.main()
