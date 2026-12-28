"""AP Computer Science Principles: programs to complete, test and compare, and small designs
to reason about. Every answer is found by running the program's steps here. See ap_reason.py."""
from __future__ import annotations

import itertools

from .ap_core import Degenerate, table
from .ap_data import course
from .ap_reason import ask
from .csp_code import block, listing

TAGS = ["computer_science"]


def _ask(rng, prompt, right, wrong, why, stim=None, **kw):
    return ask(rng, prompt, right, wrong, why, stim, tags=TAGS + (["code"] if stim and stim.get("type") == "code" else []), **kw)


def _n(v):
    """A number with the minus sign that the programs use."""
    return str(v).replace("-", "−")


def _list(xs):
    return "[" + ", ".join(map(_n, xs)) + "]"


# ------------------------------------------------------------------- the missing condition

def missing_condition(rng, d):
    """Choose the condition that makes a program do what it is meant to do."""
    nums = rng.choice(["nums", "scores", "prices", "ages", "temps"])
    k = rng.randint(4, 9)
    m = rng.choice([2, 3, 5])
    single = {
        f"greater than {k}": (f"item > {k}", [(f"item ≥ {k}", f"That also counts {k} itself."), (f"item < {k}", f"That counts the numbers below {k}."), (f"NOT(item > {k})", f"NOT turns the condition around: that counts {k} and the numbers below it."), (f"item = {k}", f"That counts only the number {k}.")]),
        f"at least {k}": (f"item ≥ {k}", [(f"item > {k}", f"That leaves out {k} itself."), (f"item < {k}", f"That counts the numbers below {k}."), (f"NOT(item > {k})", f"NOT turns the condition around: that counts {k} and the numbers below it."), (f"item = {k}", f"That counts only the number {k}.")]),
        f"at most {k}": (f"item ≤ {k}", [(f"item < {k}", f"That leaves out {k} itself."), (f"item > {k}", f"That counts the numbers above {k}."), (f"NOT(item < {k})", f"NOT turns the condition around: that counts {k} and the numbers above it.")]),
        f"divisible by {m}": (f"item MOD {m} = 0", [(f"item MOD {m} = 1", "That counts numbers that leave a remainder of 1."), (f"item / {m} = 0", "Division gives 0 only for 0. The remainder is what matters."), (f"item MOD {m} ≠ 0", "That counts the numbers that are not divisible.")]),
        f"not divisible by {m}": (f"item MOD {m} ≠ 0", [(f"item MOD {m} = 0", "That counts the numbers that are divisible."), (f"item MOD {m} = {m}", "A remainder is always smaller than the divisor."), (f"NOT(item = {m})", f"That leaves out only the number {m}.")]),
    }
    if d == "easy":
        what, (right, wrong) = rng.choice(list(single.items()))
        loop = block(f"FOR EACH item IN {nums}", *block("IF(<MISSING CONDITION>)", "count ← count + 1"))
        return _ask(rng, f"The program is meant to display how many numbers in the list {nums} are {what}. Which condition should replace <MISSING CONDITION>?", right, wrong,
                    f"The count must grow exactly when the number is {what}: {right}.", listing("count ← 0", *loop, "DISPLAY(count)"))
    a = rng.randint(2, 9)
    b = a + rng.randint(4, 12)
    if d == "medium":
        inside = rng.random() < 0.5
        what = f"from {a} to {b}, with both ends included" if inside else f"less than {a} or greater than {b}"
        right = f"(item ≥ {a}) AND (item ≤ {b})" if inside else f"(item < {a}) OR (item > {b})"
        wrong = ([(f"(item ≥ {a}) OR (item ≤ {b})", "Every number passes at least one of these tests."), (f"(item > {a}) AND (item < {b})", "That leaves out the two ends."), (f"(item ≤ {a}) AND (item ≥ {b})", "No number passes both of these tests.")] if inside else
                 [(f"(item < {a}) AND (item > {b})", "No number passes both of these tests."), (f"(item ≤ {a}) OR (item ≥ {b})", f"That also counts {a} and {b}."), (f"(item > {a}) OR (item < {b})", "Every number passes at least one of these tests.")])
        loop = block(f"FOR EACH item IN {nums}", *block("IF(<MISSING CONDITION>)", "count ← count + 1"))
        return _ask(rng, f"The program is meant to display how many numbers in the list {nums} are {what}. Which condition should replace <MISSING CONDITION>?", right, wrong, f"A number counts when {right} is true.", listing("count ← 0", *loop, "DISPLAY(count)"))
    big = rng.random() < 0.5
    word, sign, off = ("largest", ">", "<") if big else ("smallest", "<", ">")
    form = rng.choice(["value", "place"])
    if form == "value":
        loop = block(f"FOR EACH item IN {nums}", *block("IF(<MISSING CONDITION>)", "best ← item"))
        return _ask(rng, f"The program is meant to display the {word} number in the list {nums}. Which condition should replace <MISSING CONDITION>?", f"item {sign} best",
                    [(f"item {off} best", f"That finds the {'smallest' if big else 'largest'} number."), (f"item {sign} {nums}[1]", "Compare with the best number so far, not always with the first."), ("item = best", "Then best would never change."), (f"best {sign} {nums}[1]", "The condition has to look at the current item.")],
                    f"best must be replaced whenever the current item is {'greater' if big else 'less'} than it.", listing(f"best ← {nums}[1]", *loop, "DISPLAY(best)"))
    loop = block(f"REPEAT LENGTH({nums}) TIMES", *block("IF(<MISSING CONDITION>)", "place ← i"), "i ← i + 1")
    return _ask(rng, f"The program is meant to display the position of the {word} number in the list {nums}, where all the numbers are different. Which condition should replace <MISSING CONDITION>?", f"{nums}[i] {sign} {nums}[place]",
                [(f"{nums}[i] {off} {nums}[place]", f"That finds the {'smallest' if big else 'largest'} number."), (f"i {sign} place", "That compares positions, not numbers."), (f"{nums}[i] {sign} place", "That compares a number with a position."), (f"{nums}[i] {sign} {nums}[1]", "Compare with the best number so far, not always with the first.")],
                f"place holds the position of the best number so far, so the current number must be compared with {nums}[place].", listing("place ← 1", "i ← 1", *loop, "DISPLAY(place)"))


# ------------------------------------------------------------------- the input that shows the error

def failing_test(rng, d):
    """Pick the test that shows that a program is wrong."""
    if d == "easy":
        k, small, large = rng.choice([(18, "minor", "adult"), (65, "adult", "senior"), (13, "no", "yes"), (16, "wait", "drive"), (21, "youth", "adult")])
        up = rng.random() < 0.5
        sign = ">" if up else "≤"
        first, second = (large, small) if up else (small, large)
        stim = listing(*block(f"IF(age {sign} {k})", f"DISPLAY(\"{first}\")"), *block("ELSE", f"DISPLAY(\"{second}\")"))
        tests = [k - 1, k + 1, k + rng.randint(5, 20), k - rng.randint(4, 9)]
        return _ask(rng, f"The program should display “{large}” for anyone aged {k} or older and “{small}” for everyone else. Which value of age shows that it has an error?", k,
                    [(t, f"For {t} the program displays “{large if t > k else small},” which is right.") for t in tests], f"At {k} the test age {sign} {k} is {'false' if up else 'true'}, so the program displays “{small}.” It is wrong only at the boundary.", stim, rank=False)
    if d == "medium":
        big = rng.random() < 0.5
        word, sign, start = ("largest", ">", 0) if big else ("smallest", "<", 100)
        stim = listing(f"best ← {start}", *block("FOR EACH item IN nums", *block(f"IF(item {sign} best)", "best ← item")), "DISPLAY(best)")
        run = lambda xs: (max if big else min)([start, *xs])
        good, bad = [], []
        for _ in range(90):
            xs = rng.sample(range(-20, 41) if big else range(60, 141), 3)
            ((good if run(xs) == (max if big else min)(xs) else bad)).append(xs)
        near = (lambda x: sum(v < 0 for v in x) == 2) if big else (lambda x: sum(v > 100 for v in x) == 2)
        good = [x for x in good if near(x)]
        if len(good) < 3 or not bad:
            raise Degenerate
        xs = min(bad, key=lambda x: len(_list(x)))         # so that the wrong list is not the longest
        good = sorted(good, key=lambda x: -len(_list(x)))[:3]
        return _ask(rng, f"The program should display the {word} number in the list nums. For which list does it display the wrong number?", _list(xs), [(_list(g), f"It displays {_n(run(g))}, which is right.") for g in good],
                    f"best starts at {start}, and no number in {_list(xs)} is {'greater' if big else 'less'} than that, so the program displays {start}. It should start with the first number in the list.", stim)
    # two numbers that should be put in order, or a leap-year style rule: OR where AND is meant
    a, b = rng.randint(2, 5), rng.randint(6, 9)
    stim = listing(f"a ← n MOD {a}", f"b ← n MOD {b}", *block("IF((a = 0) OR (b = 0))", "DISPLAY(\"yes\")"), *block("ELSE", "DISPLAY(\"no\")"))
    if b % a == 0:
        raise Degenerate
    wants = lambda n: n % a == 0 and n % b == 0
    does = lambda n: n % a == 0 or n % b == 0
    pool = list(range(a, 6 * a * b))
    bad = rng.choice([n for n in pool if wants(n) != does(n) and n > 10])
    both = [n for n in pool if wants(n)]
    none = [n for n in pool if not does(n) and n > 10]
    good = [rng.choice(both), *rng.sample(none, 2)]
    return _ask(rng, f"The program should display “yes” only when n is divisible by both {a} and {b}. Which value of n shows that it has an error?", bad, [(g, f"The program displays “{'yes' if does(g) else 'no'},” which is right.") for g in good],
                f"{bad} is divisible by {a if bad % a == 0 else b} but not by {b if bad % a == 0 else a}. With OR, one is enough, so the program displays “yes.” It needs AND.", stim, rank=False)


# ------------------------------------------------------------------- conditions that mean the same

_ATOMS = [("x", "y"), ("rain", "cold"), ("open", "full"), ("a", "b")]


def same_condition(rng, d):
    """Which condition always has the same value?"""
    p, q = rng.choice(_ATOMS)
    forms = {f"NOT({p} AND {q})": lambda a, b: not (a and b), f"NOT({p} OR {q})": lambda a, b: not (a or b), f"(NOT {p}) AND (NOT {q})": lambda a, b: not a and not b, f"(NOT {p}) OR (NOT {q})": lambda a, b: not a or not b,
             f"{p} AND {q}": lambda a, b: a and b, f"{p} OR {q}": lambda a, b: a or b, f"{p} AND (NOT {q})": lambda a, b: a and not b, f"(NOT {p}) OR {q}": lambda a, b: not a or b, f"NOT({p} AND (NOT {q}))": lambda a, b: not (a and not b),
             f"NOT((NOT {p}) OR {q})": lambda a, b: not (not a or b)}
    sig = lambda f: tuple(bool(f(a, b)) for a, b in itertools.product((True, False), repeat=2))
    if d == "easy":
        k = rng.randint(3, 20)
        pairs = {f"NOT(n > {k})": f"n ≤ {k}", f"NOT(n < {k})": f"n ≥ {k}", f"NOT(n ≥ {k})": f"n < {k}", f"NOT(n ≤ {k})": f"n > {k}"}
        given, right = rng.choice(list(pairs.items()))
        wrong = [v for v in pairs.values() if v != right] + [f"n = {k}"]
        tests = {">": lambda n: n > k, "<": lambda n: n < k, "≥": lambda n: n >= k, "≤": lambda n: n <= k, "=": lambda n: n == k}

        def differ(option):
            """A number for which the option and the given condition disagree, and what each is there."""
            n = next(n for n in (k, k - 1, k + 1) if tests[option.split()[1]](n) != tests[right.split()[1]](n))
            is_true = tests[option.split()[1]](n)
            return f"For n = {n}, this is {str(is_true).lower()} and {given} is {str(not is_true).lower()}."
        return _ask(rng, f"Which condition always has the same value as {given}?", right, [(w, differ(w)) for w in rng.sample(wrong, 3)], f"{given} is true for exactly the numbers that fail the test inside, and those are the numbers with {right}.")
    given = rng.choice([f"NOT({p} AND {q})", f"NOT({p} OR {q})", f"(NOT {p}) AND (NOT {q})", f"(NOT {p}) OR (NOT {q})"] if d == "medium" else [f"NOT({p} AND (NOT {q}))", f"NOT((NOT {p}) OR {q})", f"(NOT {p}) OR {q}", f"{p} AND (NOT {q})"])
    same = [f for f in forms if f != given and sig(forms[f]) == sig(forms[given])]
    other = [f for f in forms if sig(forms[f]) != sig(forms[given])]
    kept, seen = [], set()
    for f in rng.sample(other, len(other)):
        if sig(forms[f]) not in seen:
            seen.add(sig(forms[f]))
            kept.append(f)
    def counter(f):
        a, b = next((a, b) for a, b in itertools.product((True, False), repeat=2) if bool(forms[f](a, b)) != bool(forms[given](a, b)))
        return f"They differ when {p} is {str(a).lower()} and {q} is {str(b).lower()}."
    return _ask(rng, f"{p} and {q} are Boolean variables. Which condition always has the same value as {given}?", same[0], [(f, counter(f)) for f in kept[:3]], "Check all four combinations of true and false: the two conditions agree in every one. Taking NOT inside a pair of parentheses turns AND into OR and OR into AND.")


# ------------------------------------------------------------------- running steps at the same time

def speedup(rng, d):
    """Sequential and parallel time on two processors."""
    t = rng.sample(range(10, 95, 5), 4 if d == "hard" else 3)
    names = [f"Step {c}" for c in "ABCD"[:len(t)]]
    seq = sum(t)
    best = min(max(sum(x for x, s in zip(t, sides) if s), sum(x for x, s in zip(t, sides) if not s)) for sides in itertools.product((0, 1), repeat=len(t)))
    stim = table("Time that each step of a program takes on one processor", ["Step", "Seconds"], [[n[-1], x] for n, x in zip(names, t)])
    if d == "easy":
        return _ask(rng, "The steps are independent. How long does the program take if one processor runs them one after another?", f"{seq} seconds", [(f"{max(t)} seconds", "That would need a processor for every step."), (f"{best} seconds", "That is the least time with two processors."), (f"{seq - min(t)} seconds", f"Every step has to run, the shortest one too."), (f"{seq + min(t)} seconds", "Each step runs once."),
                                            (f"{len(t) * max(t)} seconds", "The steps do not all take as long as the longest one."), (f"{2 * seq} seconds", "Nothing is run twice.")],
                    f"One processor runs them one after another, so the times add up: {' + '.join(map(str, t))} = {seq}.", stim)
    if d == "medium":
        greedy = sorted({max(sum(x for x, s in zip(t, sides) if s), sum(x for x, s in zip(t, sides) if not s)) for sides in itertools.product((0, 1), repeat=len(t))} - {best, seq})
        return _ask(rng, "The steps are independent and can run in any order on two identical processors. What is the least time in which all of them can finish?", f"{best} seconds", [(f"{g} seconds", "Another way of dividing the steps finishes sooner.") for g in greedy[:2]] + [(f"{seq} seconds", "That is the time on one processor."), (f"{max(t) - 5} seconds", f"The longest step alone takes {max(t)} seconds."), (f"{dec2(seq / 2)} seconds", "A step cannot be split between processors." if seq / 2 != best else "Check the division."), (f"{min(t)} seconds", "The longest step alone takes more than that.")],
                    f"The best division gives one processor {best} seconds of work and the other {seq - best}.", stim, rank=False)
    first, rest = t[0], t[1:]
    least = first + max(rest)
    return _ask(rng, "Step A must finish before any other step can start. The other steps do not depend on one another, and there are enough processors to run them all at once. What is the least time the program can take?", f"{least} seconds", [(f"{max(t)} seconds", "The other steps must wait for Step A."), (f"{seq} seconds", "Steps B, C and D can run at the same time."), (f"{first + sum(rest) // 3} seconds", "All of the steps after A must finish, so the longest one counts, not the average."), (f"{first + sum(sorted(rest)[1:])} seconds", "The steps after A do not wait for one another."), (f"{first + min(rest)} seconds", "The program ends when the last step ends, not the first."), (f"{max(rest)} seconds", "Step A has to run too.")],
                f"Step A takes {first} seconds. After it, the longest of the others, {max(rest)} seconds, sets the finish: {first} + {max(rest)} = {least}.", stim, rank=False)


def dec2(v):
    return f"{v:g}"


# ------------------------------------------------------------------- how many bits

def bits_needed(rng, d):
    things = rng.choice(["a color in a small picture", "a seat in a theater", "a kind of bird in a survey", "a room in a hotel", "a locker at a pool"])
    if d == "easy":
        b, step = rng.randint(4, 9), rng.choice([1, -1, 2])
        says = {1: "It doubles", -1: "It is cut in half", 2: "It is multiplied by 4"}
        more = {1: [("It goes up by 1", "That is how the number of bits changes."), ("It goes up by 2", "Each new bit multiplies the number of codes by 2; it does not add 2."), ("It is squared", f"That would take twice as many bits, {2 * b}.")],
                -1: [("It goes down by 1", "That is how the number of bits changes."), ("It goes down by 2", "Taking a bit away divides the number of codes by 2; it does not subtract 2."), ("It is cut to a quarter", "That would mean two bits fewer.")],
                2: [("It goes up by 2", "That is how the number of bits changes."), ("It goes up by 4", "The two new bits multiply the number of codes by 2 × 2; they do not add 4."), ("It doubles", "That is what one new bit does. Here two are added.")]}[step]
        return _ask(rng, f"A program uses {b} bits for each code. It is changed to use {b + step} bits. What happens to the number of different codes?", says[step], more,
                    f"{b} bits give 2^{b} = {2 ** b} codes, and {b + step} bits give 2^{b + step} = {2 ** (b + step)}.", est=50)
    b = rng.randint(4, 9)
    n = rng.randint(2 ** (b - 1) + 1, 2 ** b - 1)
    if d == "medium":
        return _ask(rng, f"Each code stands for {things}, and {n} different codes are needed. What is the least number of bits that each code can have?", b, [(b - 1, f"{b - 1} bits give only {2 ** (b - 1)} codes."), (b + 1, f"{b + 1} bits work, but {b} are enough."), (b + 2, f"{b} bits are enough."), (b - 2, f"{b - 2} bits give only {2 ** (b - 2)} codes."), (b - 3, f"{b - 3} bits give only {2 ** (b - 3)} codes."), (n, "Each bit doubles the number of codes, so far fewer are needed.")], f"2^{b - 1} = {2 ** (b - 1)} is too few and 2^{b} = {2 ** b} is enough.")
    left = 2 ** b - n
    return _ask(rng, f"Each code stands for {things}. A program needs {n} codes now and uses as few bits as it can. How many more codes can be added before each code needs another bit?", left, [(2 ** (b + 1) - n, "That is after one more bit is added."), (n - 2 ** (b - 1), f"That is how far {n} is above the last power of 2."), (2 ** b, f"That is the number of codes that {b} bits give in all."), (left - 1, f"{b} bits give {2 ** b} codes, and every one can be used."), (left + 1, f"{b} bits give only {2 ** b} codes.")],
                f"{n} codes need {b} bits, which give 2^{b} = {2 ** b}. {2 ** b} − {n} = {left}.", rank=False)


# ------------------------------------------------------------------- random values

def random_values(rng, d):
    a = rng.randint(2, 4)
    b = a + rng.randint(3, 6)
    if d == "easy":
        k = rng.randint(2, 6)
        n = b - a + 1
        return _ask(rng, "How many different values can the program display?", n, [(n - 1, "Both ends of the range can come up, so there is one more than the difference."), (b, f"The values do not start at 1: the first is {a}."), (n + 1, "Count the whole numbers from the first to the last."), (b + k, "That is the greatest value it can display."), (n + k, f"Adding {k} moves every value; it does not make more of them."), (n - 2, "Both ends of the range can come up."), (a, f"{a} is the smallest value that RANDOM can give here, not how many there are.")],
                    f"RANDOM({a}, {b}) gives a whole number from {a} to {b}: {b} − {a} + 1 = {n} values. Adding {k} changes each value but not how many there are.", listing(f"x ← RANDOM({a}, {b}) + {k}", "DISPLAY(x)"))
    if d == "medium":
        m = rng.choice([2, 3, 4, 5])
        vals = [m * v for v in range(a, b + 1)]
        inside = [v for v in range(vals[0], vals[-1]) if v % m]
        # half of the time a multiple just outside the range, so that checking the multiples is not enough
        bad = rng.choice(inside if rng.random() < 0.5 else [m * (a - 1), m * (b + 1)])
        return _ask(rng, "Which value can the program NOT display?", bad, [(v, f"The first line can give {v // m}.") for v in rng.sample(vals, 3)], f"x is a whole number from {a} to {b}, and the program displays {'twice' if m == 2 else f'{m} times'} that number: {', '.join(map(str, vals))}.", listing(f"x ← RANDOM({a}, {b})", f"DISPLAY(x * {m})"), rank=False)
    n = rng.choice([4, 5, 10, 20])
    k = rng.randint(2, n - 1)                       # with k = 1, "= 1" would be a second right answer
    pct = 100 * k // n
    if 100 * k % n or pct == 50:
        raise Degenerate
    return _ask(rng, f"The program should display “win” {pct}% of the time. Which condition should replace <MISSING CONDITION>?", f"RANDOM(1, {n}) ≤ {k}", [(f"RANDOM(1, {n}) < {k}", f"That is true for only {k - 1} of the {n} values."), (f"RANDOM(1, {n}) > {k}", f"That is true for {n - k} of the {n} values."), (f"RANDOM(1, {n}) = {k}", f"That is true for 1 of the {n} values."), (f"RANDOM(0, {n}) ≤ {k}", f"RANDOM(0, {n}) has {n + 1} equally likely values.")],
                f"{k} of the {n} equally likely values pass: {k}/{n} = {pct}%.", listing(*block("IF(<MISSING CONDITION>)", "DISPLAY(\"win\")"), *block("ELSE", "DISPLAY(\"try again\")")))


course("apcsp", ("csp_lists", missing_condition, 5), ("csp_control", missing_condition, 3), ("csp_development", failing_test, 6), ("csp_tracing", same_condition, 4), ("csp_internet", speedup, 5), ("csp_binary", bits_needed, 4), ("csp_programming", random_values, 4))
