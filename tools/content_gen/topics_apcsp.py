"""AP Computer Science Principles, topic by topic: what the older modules left thin (see topics.py).

The computed families come first: two programs compared, a condition for an IF, a program to repair,
strings, a list walked by its index, input typed by a user, networks that lose a link, steps shared
among processors, run lengths, a table filtered by a program, and work that grows. After them the
hand-written questions, one to a set, each topic of the course description by its own code
(content/coverage/apcsp.json). Facts: docs/fact-checks/v321-apcsp.md. Every program is run again by an
interpreter that shares nothing with this file (tools/tests/test_csp_programs.py).
"""
from __future__ import annotations

import itertools
import math

from . import figures
from .ap_core import Degenerate, passage, text as choices
from .ap_reason_csp import TAGS, _ask, _list
from .csp_code import block, listing
from .csp_extra import _PAIRS, _ROMAN, SELECT_TWO, _off
from .topics import figure, table, text

D, C = "csp_development", "csp_control"


def _two(*programs):
    """Two programs in one listing, each under its number."""
    out = []
    for n, lines in enumerate(programs, 1):
        out += ([""] if out else []) + [f"Program {n}", *lines]
    return listing(*out)


def _truth(v):
    return "true" if v else "false"


def _and(items):
    """"A", "A and B", "A, B and C"."""
    items = [str(x) for x in items]
    return items[0] if len(items) == 1 else f"{', '.join(items[:-1])} and {items[-1]}"


# ------------------------------------------------------------------- 3.9 two programs compared

def two_programs(rng, d):
    """Do two programs that look alike do the same?"""
    if d == "hard":
        k, down, up = rng.choice([10, 12, 15, 20]), rng.randint(3, 7), rng.randint(2, 6)
        first = [*block(f"IF(x > {k})", f"x ← x − {down}"), *block("ELSE", f"x ← x + {up}"), "DISPLAY(x)"]
        second = [*block(f"IF(x > {k})", f"x ← x − {down}"), *block(f"IF(x ≤ {k})", f"x ← x + {up}"), "DISPLAY(x)"]
        one = lambda x: x - down if x > k else x + up

        def two(x):
            x = x - down if x > k else x
            return x + up if x <= k else x
        differ = [x for x in range(1, 3 * k) if one(x) != two(x)]
        same = [k, k - rng.randint(1, 4), k + down + rng.randint(1, 4), k + down + 5 + rng.randint(0, 5)]
        right = rng.choice(differ[1:] if len(differ) > 1 else differ)
        return _ask(rng, "Each program is run with the same starting value of x. For which value do the two programs display different numbers?", right,
                    [(x, f"Both display {one(x)}.") for x in rng.sample(same, 3)],
                    f"Program 1 displays {right} − {down} = {one(right)}. In Program 2 the first IF also makes x {right - down}, but that is not greater than {k}, so the second IF runs too "
                    f"and adds {up}: {two(right)}. ELSE never tests the new value.", _two(first, second), rank=False)
    if d == "easy":
        s, k, n = rng.randint(1, 5), rng.randint(2, 6), rng.randint(3, 6)
        a = s + n * k
        form = rng.choice(["same", "times", "one"])
        line, b = {"same": (f"total ← {s} + {n} * {k}", a), "times": (f"total ← ({s} + {n}) * {k}", (s + n) * k), "one": (f"total ← {s} + {n} + {k}", s + n + k)}[form]
        programs = ([f"total ← {s}", *block(f"REPEAT {n} TIMES", f"total ← total + {k}"), "DISPLAY(total)"], [line, "DISPLAY(total)"])
        why = f"Program 1 starts at {s} and adds {k} on each of {n} passes: {s} + {n} × {k} = {a}. Program 2 works out {line[8:].replace(' * ', ' × ')} = {b}."
        other = (s + n) * k if form == "same" else a + k
    else:
        x, b_, n = rng.randint(1, 4), rng.randint(1, 5), rng.randint(2, 3)
        swap = rng.random() < 0.7
        bodies = [[f"x ← x + {b_}", "x ← x * 2"], ["x ← x * 2", f"x ← x + {b_}"] if swap else ["x ← x * 2", f"x ← x + {2 * b_}"]]

        def go(body):
            v = x
            for _ in range(n):
                for op in body:
                    v = v * 2 if "*" in op else v + int(op.rsplit(" ", 1)[1])
            return v
        a, b = go(bodies[0]), go(bodies[1])
        programs = tuple([f"x ← {x}", *block(f"REPEAT {n} TIMES", *body), "DISPLAY(x)"] for body in bodies)
        why = (f"On each pass Program 1 adds {b_} and then doubles, and Program 2 doubles and then adds {b_}. After {n} passes they display {a} and {b}." if swap else
               f"Adding {b_} and then doubling gives 2x + {2 * b_}, which is what Program 2 works out on each pass. After {n} passes both display {a}.")
        other = a + 2 * b_ if a == b else a + b_
    name = lambda p, q: f"Both display {p}" if p == q else f"Program 1 displays {p} and Program 2 displays {q}"
    if a == b:
        if other == a:
            raise Degenerate
        wrong = [(name(a, other), f"Program 2 displays {b} too."), (name(other, a), f"Program 1 displays {a} too."), (name(other, other), f"Trace either program: it displays {a}.")]
    else:
        wrong = [(name(b, a), "That has the two programs the wrong way around."), (name(a, a), f"Program 2 displays {b}."), (name(b, b), f"Program 1 displays {a}.")]
    return _ask(rng, "What do the two programs display?", name(a, b), wrong, why, _two(*programs))


# ------------------------------------------------------------------- 3.9 an IF written as a condition

def one_line(rng, d):
    """Which assignment does the same as an IF statement?"""
    up = rng.random() < 0.5                             # the name is true for large values, or for small ones
    name, var, k = rng.choice([("pass", "score", rng.choice([60, 65, 70])), ("open", "hour", rng.randint(7, 10)), ("tall", "height", rng.choice([48, 54])), ("late", "minutes", rng.choice([5, 10])),
                               ("hot", "temp", rng.choice([85, 90]))] if up else
                              [("cold", "temp", rng.choice([35, 40])), ("free", "age", rng.choice([3, 5])), ("light", "weight", rng.choice([10, 20])), ("low", "battery", rng.choice([10, 15, 20])),
                               ("near", "miles", rng.choice([2, 3]))])
    ops = {"≥": lambda a, b: a >= b, ">": lambda a, b: a > b, "<": lambda a, b: a < b, "≤": lambda a, b: a <= b}
    if d in ("easy", "medium"):
        flip = d == "medium"
        op = rng.choice(["≥", ">"] if up != flip else ["<", "≤"])
        stim = listing(*block(f"IF({var} {op} {k})", f"{name} ← {_truth(not flip)}"), *block("ELSE", f"{name} ← {_truth(flip)}"), f"DISPLAY({name})")
        turned = {"≥": "<", ">": "≤", "<": "≥", "≤": ">"}[op]
        good = turned if flip else op

        def note(o):
            v = next(v for v in (k, k + 1, k - 1) if ops[o](v, k) != ops[good](v, k))
            return f"When {var} is {v}, this makes {name} {_truth(ops[o](v, k))}, and the program makes it {_truth(ops[good](v, k))}."
        return _ask(rng, f"Which single line can take the place of the whole IF statement, whatever the value of {var}?", f"{name} ← ({var} {good} {k})", [(f"{name} ← ({var} {o} {k})", note(o)) for o in ops if o != good],
                    (f"{name} becomes true exactly when {var} {op} {k} is false, and that is when {var} {turned} {k}." if flip else
                     f"The condition {var} {op} {k} is already true or false, so its value can be stored directly."), stim, est=70)
    p, q = rng.choice([("member", "paid"), ("raining", "windy"), ("signedIn", "adult"), ("ready", "charged")])
    shape = rng.choice(["and", "or", "and not", "nor"])
    inner = lambda cond, a, b: [*block(f"IF({cond})", f"ok ← {a}"), *block("ELSE", f"ok ← {b}")]
    lines, f, right = {
        "and": ([*block(f"IF({p})", *inner(q, "true", "false")), *block("ELSE", "ok ← false")], lambda a, b: a and b, f"ok ← {p} AND {q}"),
        "or": ([*block(f"IF({p})", "ok ← true"), *block("ELSE", *inner(q, "true", "false"))], lambda a, b: a or b, f"ok ← {p} OR {q}"),
        "and not": ([*block(f"IF({p})", *inner(q, "false", "true")), *block("ELSE", "ok ← false")], lambda a, b: a and not b, f"ok ← {p} AND (NOT {q})"),
        "nor": ([*block(f"IF({p})", "ok ← false"), *block("ELSE", *inner(q, "false", "true"))], lambda a, b: not (a or b), f"ok ← NOT({p} OR {q})"),
    }[shape]
    pool = {f"ok ← {p} AND {q}": lambda a, b: a and b, f"ok ← {p} OR {q}": lambda a, b: a or b, f"ok ← {p} AND (NOT {q})": lambda a, b: a and not b,
            f"ok ← NOT({p} OR {q})": lambda a, b: not (a or b), f"ok ← NOT({p} AND {q})": lambda a, b: not (a and b), f"ok ← {p} OR (NOT {q})": lambda a, b: a or not b}

    def note(o):
        a, b = next((a, b) for a, b in itertools.product((True, False), repeat=2) if pool[o](a, b) != f(a, b))
        return f"When {p} is {_truth(a)} and {q} is {_truth(b)}, this gives {_truth(pool[o](a, b))}, and the program gives {_truth(f(a, b))}."
    others = rng.sample([o for o in pool if o != right], 3)
    when = [(a, b) for a, b in itertools.product((True, False), repeat=2) if f(a, b)]
    said = " or ".join(f"{p} is {_truth(a)} and {q} is {_truth(b)}" for a, b in when)
    return _ask(rng, f"{p} and {q} are Boolean variables. Which single line can take the place of the whole IF statement in every case?", right, [(o, note(o)) for o in others],
                f"Try the four combinations. ok ends as true only when {said}." if len(when) == 1 else
                f"Try the four combinations. ok ends as false only when both are false.", listing(*lines, "DISPLAY(ok)"))


# ------------------------------------------------------------------- 1.4 and 3.9 a program to repair

def repair(rng, d):
    """One line of a program is wrong. Which replacement mends it? Every line named stands once in the program."""
    nums = rng.choice(["nums", "scores", "prices", "temps", "ages"])
    k = rng.randint(5, 20)
    each = lambda *body: block(f"FOR EACH item IN {nums}", *body)
    size = f"LENGTH({nums})"
    forms = {
        "easy": [
            (f"the sum of the numbers in the list {nums}", ["total ← 0", *each("total ← item"), "DISPLAY(total)"], ("total ← item", "total ← total + item"),
             [("total ← 0", f"total ← {nums}[1]", "Each pass still replaces total, so it ends as the last number."), ("total ← item", "total ← total + 1", "That counts the numbers; it does not add them."),
              ("total ← item", f"total ← item + {nums}[1]", "Each pass still replaces total; the numbers in between are forgotten.")],
             "Each pass must add item to what total already holds. As written, total ends as the last number in the list."),
            (f"how many numbers in the list {nums} are greater than {k}", ["count ← 0", *each(*block(f"IF(item > {k})", "count ← count + item")), "DISPLAY(count)"],
             ("count ← count + item", "count ← count + 1"),
             [(f"IF(item > {k})", f"IF(item < {k})", "That picks the numbers on the other side, and still adds them up."), ("count ← count + item", f"count ← {size}", "Then count is the length of the list, however many numbers pass."),
              ("count ← 0", "count ← 1", "The items themselves are still added, now to a start that is 1 too large.")],
             "count must rise by 1 for each number that passes the IF. As written, the numbers themselves are added."),
            (f"the product of the numbers in the list {nums}", ["product ← 0", *each("product ← product * item"), "DISPLAY(product)"], ("product ← 0", "product ← 1"),
             [("product ← product * item", "product ← product + item", "That gives the sum."), ("product ← product * item", "product ← item * item", "That gives the square of the last number."),
              ("product ← 0", f"product ← {size}", "Then the answer is multiplied by the length of the list as well.")],
             "0 times any number is 0, so product never leaves 0. Starting from 1 does not change a product."),
            ("the average of two numbers that the user types", ["a ← INPUT()", "b ← INPUT()", "DISPLAY(a + b / 2)"], ("DISPLAY(a + b / 2)", "DISPLAY((a + b) / 2)"),
             [("DISPLAY(a + b / 2)", "DISPLAY(a / 2 + b)", "Now only the first number is divided by 2."), ("DISPLAY(a + b / 2)", "DISPLAY((a + b) * 2)", "That is twice the sum."), ("DISPLAY(a + b / 2)", "DISPLAY(a − b / 2)", "The two numbers have to be added.")],
             "Division comes before addition, so as written only b is divided by 2. The parentheses make the addition happen first."),
            ("the whole numbers from n down to 1, where n is typed by the user", ["n ← INPUT()", *block("REPEAT UNTIL(n = 0)", "DISPLAY(n)", "n ← n + 1")], ("n ← n + 1", "n ← n − 1"),
             [("REPEAT UNTIL(n = 0)", "REPEAT UNTIL(n = 1)", "n still grows, so the loop does not end in the right place."), ("n ← n + 1", "n ← 1 − n", "From 5 that goes to −4, and then back to 5."), ("REPEAT UNTIL(n = 0)", "REPEAT n TIMES", "That displays n numbers that go up, not down.")],
             "n has to come closer to 0 on each pass. As written it grows, so the loop never ends."),
        ],
        "medium": [
            (f"the average of the numbers in the list {nums}", ["total ← 0", *each("total ← total + item"), "DISPLAY(total / 2)"], ("DISPLAY(total / 2)", f"DISPLAY(total / {size})"),
             [("DISPLAY(total / 2)", f"DISPLAY(total / {nums}[1])", "That divides by the first number, not by how many there are."), ("total ← total + item", "total ← total + item / 2", "Half of a sum is not the average, and here it is halved twice."),
              ("DISPLAY(total / 2)", "DISPLAY(total)", "That is the sum, not the average.")],
             f"An average is the sum divided by how many numbers there are. {size} gives that number for a list of any length."),
            (f"the numbers in the list {nums}, from first to last", ["i ← 0", *block(f"REPEAT {size} TIMES", f"DISPLAY({nums}[i])", "i ← i + 1")], ("i ← 0", "i ← 1"),
             [("i ← i + 1", "i ← i + 2", "i still starts outside the list."), (f"DISPLAY({nums}[i])", "DISPLAY(i)", "That displays positions, not the numbers stored there."),
              (f"REPEAT {size} TIMES", "REPEAT UNTIL(i = 0)", "That condition is true at the start, so the loop never runs.")],
             f"Lists start at index 1. {nums}[0] does not exist, so the program stops with an error on its first pass."),
            (f"the largest number in the list {nums}", [f"best ← {nums}[1]", *each(*block("IF(item > best)", "item ← best")), "DISPLAY(best)"], ("item ← best", "best ← item"),
             [("IF(item > best)", "IF(item < best)", "best is still never changed."), (f"best ← {nums}[1]", "best ← 0", "best is still never changed, so the program displays 0."),
              ("item ← best", "best ← best + item", "Then best grows by the larger number; it should become that number.")],
             "The arrow stores the value on its right in the name on its left. As written, best never changes, and the program displays the first number."),
            (f"how many even numbers are in the list {nums}", ["count ← 0", *each(*block("IF(item MOD 2 = 1)", "count ← count + 1")), "DISPLAY(count)"], ("IF(item MOD 2 = 1)", "IF(item MOD 2 = 0)"),
             [("IF(item MOD 2 = 1)", "IF(item MOD 2 = 2)", "A remainder on division by 2 is 0 or 1, never 2."), ("IF(item MOD 2 = 1)", "IF(item / 2 = 0)", "Half of a number is 0 only when the number is 0."),
              ("count ← count + 1", "count ← count + item", "That adds up the odd numbers.")],
             "An even number leaves the remainder 0 when it is divided by 2. As written, the program counts the odd numbers."),
        ],
        "hard": [
            (f"the sum of the numbers in the list {nums}", ["total ← 0", "i ← 1", *block(f"REPEAT UNTIL(i = {size})", f"total ← total + {nums}[i]", "i ← i + 1"), "DISPLAY(total)"],
             (f"REPEAT UNTIL(i = {size})", f"REPEAT UNTIL(i > {size})"),
             [("i ← 1", "i ← 0", f"{nums}[0] does not exist, so the program stops with an error."), (f"REPEAT UNTIL(i = {size})", f"REPEAT UNTIL(i < {size})", "In a list of two or more numbers that is true at once, so the loop never runs."),
              ("total ← 0", f"total ← {nums}[1]", "Then the first number is counted twice and the last one is still left out.")],
             "The loop stops as soon as i reaches the last index, before that number is added. It must go on until i is past the end."),
            (f"how many numbers in the list {nums} are greater than the number just before them",
             ["count ← 0", "i ← 1", *block(f"REPEAT {size} TIMES", *block(f"IF({nums}[i + 1] > {nums}[i])", "count ← count + 1"), "i ← i + 1"), "DISPLAY(count)"],
             (f"REPEAT {size} TIMES", f"REPEAT ({size} − 1) TIMES"),
             [("i ← 1", "i ← 0", f"{nums}[0] does not exist, so the program stops with an error on the first pass."),
              (f"IF({nums}[i + 1] > {nums}[i])", f"IF({nums}[i] > {nums}[i + 1])", "That counts the falls, and the last pass still reads past the end of the list."),
              (f"REPEAT {size} TIMES", f"REPEAT ({size} + 1) TIMES", "Then the loop reads even further past the end of the list.")],
             f"A list of n numbers has n − 1 pairs of neighbors. On the last pass {nums}[i + 1] would be past the end of the list, which is an error."),
            (f"a list with the numbers of {nums} in reverse order", ["result ← []", *each("APPEND(result, item)"), "DISPLAY(result)"], ("APPEND(result, item)", "INSERT(result, 1, item)"),
             [("APPEND(result, item)", "INSERT(result, LENGTH(result) + 1, item)", "That also puts each number at the end, so the order stays the same."), ("result ← []", f"result ← {nums}", "Then the numbers are added again after a copy of the whole list."),
              ("APPEND(result, item)", "result[1] ← item", "The empty list has no element 1 to replace, so the program stops with an error.")],
             "To turn the order around, each number has to go in front of the ones before it. INSERT at index 1 does that; APPEND copies the list in its own order."),
            ("how many digits the whole number n has, where n is greater than 0", ["count ← 0", *block("REPEAT UNTIL(n = 0)", "n ← n / 10", "count ← count + 1"), "DISPLAY(count)"],
             ("n ← n / 10", "n ← (n − n MOD 10) / 10"),
             [("REPEAT UNTIL(n = 0)", "REPEAT UNTIL(n = 1)", "Few numbers reach exactly 1, and then the count is wrong too."), ("n ← n / 10", "n ← n MOD 10", "Then n stays at its last digit, and unless that is 0 the loop never ends."),
              ("count ← 0", "count ← 1", "The loop still never ends.")],
             "Dividing 7 by 10 gives 0.7, then 0.07, and never exactly 0, so the loop does not end. Taking the last digit off first, with MOD, leaves a whole number each time."),
        ],
    }[d]
    what, lines, (old, new), wrong, why = rng.choice(forms)
    change = lambda a, b: f"Change {a} to {b}"
    return _ask(rng, f"The program should display {what}, but one line is wrong. Which change corrects it?", change(old, new), [(change(a, b), note) for a, b, note in wrong], why, listing(*lines))


# ------------------------------------------------------------------- 3.4 strings

_WORDS = ["planet", "garden", "silver", "window", "market", "rocket", "bridge", "winter", "forest", "copper", "candle", "sunlight", "notebook", "airplane", "mountain", "calendar"]
_JOIN = "join(a, b) returns the string a followed directly by the string b. "
_PART = "part(s, start, length) returns the characters of the string s from position start on, length of them in all. The first character is at position 1. "


def strings(rng, d):
    """Strings built with procedures that the question describes, as the exam does."""
    a, b = rng.sample(_WORDS, 2)
    part = lambda s, i, n: s[i - 1:i - 1 + n]
    say = lambda s: f"“{s}”"
    if d == "easy":
        x, y = rng.sample(["sun", "moon", "star", "rain", "snow", "wind", "fire", "sand", "bird", "fish"], 2)
        form = rng.choice(["twice", "swap", "middle"])
        lines, val, wrong, why = {
            "twice": ([f"x ← \"{x}\"", f"y ← \"{y}\"", "x ← join(x, y)", "DISPLAY(join(x, y))"], x + y + y,
                      [(x + y, "The third line has already added y once, and the last line adds it again."), (x + y + x, "The last line adds y, not the old x."), (y + x + y, "The first argument comes first."), (x + y + x + y, "The last line adds y, not x with y.")],
                      f"The third line makes x {say(x + y)}. The last line puts {say(y)} after that."),
            "swap": ([f"x ← \"{x}\"", f"y ← \"{y}\"", "x ← join(y, x)", "DISPLAY(join(x, y))"], y + x + y,
                     [(x + y + y, "In the third line y is the first argument, so it comes first."), (y + x, "The last line adds y once more."), (y + x + x, "The last line adds y, not the old x."), (x + y, "The third line changes x before the last line runs.")],
                     f"The third line makes x {say(y + x)}. The last line puts {say(y)} after that."),
            "middle": ([f"x ← \"{x}\"", f"y ← \"{y}\"", "z ← join(y, \"-\")", "DISPLAY(join(z, x))"], f"{y}-{x}",
                       [(f"{x}-{y}", "The third line starts with y, not x."), (f"{y}{x}-", "The hyphen is added before x is."), (f"-{y}{x}", "join puts its second argument after the first."), (f"{y}{x}", "z ends in a hyphen.")],
                       f"z is {say(y + '-')}, and the last line puts {say(x)} after it."),
        }[form]
        return _ask(rng, _JOIN + "What does the program display?", val, wrong, why, listing(*lines), rank=False)
    if d == "medium":
        n, m = rng.randint(2, 3), rng.randint(2, 4)
        i = rng.randint(2, len(b) - m + 1)
        val = part(a, 1, n) + part(b, i, m)
        wrong = [(part(a, 1, n) + b[i:i + m], f"The first character is at position 1, so position {i} is the letter “{b[i - 1]}”."), (part(a, 1, n) + b[i - 1:m], f"The third number is a length: {m} characters are taken, not the ones up to position {m}."),
                 (part(b, i, m) + part(a, 1, n), "join puts its first argument first."), (a[1:1 + n] + part(b, i, m), "The first character is at position 1, not 0."), (part(a, 1, n) + b[i - 1:], f"Only {m} characters are taken.")]
        return _ask(rng, _JOIN + _PART + "What does the program display?", val, [(w, note) for w, note in wrong if w and w != val],
                    f"part(x, 1, {n}) is {say(part(a, 1, n))}. In {say(b)} position {i} holds “{b[i - 1]}”, and {m} characters from there are {say(part(b, i, m))}.",
                    listing(f"x ← \"{a}\"", f"y ← \"{b}\"", f"DISPLAY(join(part(x, 1, {n}), part(y, {i}, {m})))"), rank=False)
    w = rng.choice([x for x in _WORDS if len(x) == 6])
    form = rng.choice(["reverse", "skip", "grow"])
    if form == "reverse":
        lines = [f"word ← \"{w}\"", "result ← \"\"", "i ← 1", *block(f"REPEAT {len(w)} TIMES", "result ← join(part(word, i, 1), result)", "i ← i + 1"), "DISPLAY(result)"]
        val, why = w[::-1], f"Each pass puts the next letter in front of the result: {w[0]}, {w[1::-1]}, {w[2::-1]} and so on. The word comes out backward."
        wrong = [(w, "The new letter is the first argument, so it goes in front of the result, not after it."), (w[:0:-1], "i starts at 1, so the first letter is used too."), (w[-2::-1], f"The loop runs {len(w)} times, so the last letter is used too."), (w[-1] * len(w), "i grows by 1 on each pass, so each letter is used once.")]
    elif form == "skip":
        lines = [f"word ← \"{w}\"", "result ← \"\"", "i ← 1", *block("REPEAT UNTIL(i > 6)", "result ← join(result, part(word, i, 1))", "i ← i + 2"), "DISPLAY(result)"]
        val, why = w[::2], f"i takes the values 1, 3 and 5, so the program joins letters 1, 3 and 5 of {say(w)}."
        wrong = [(w[1::2], "i starts at 1, the first letter, not at 2."), (w[:3], "i grows by 2 on each pass, so every other letter is left out."), (w[::2][::-1], "The new letter goes after the result, not in front of it."), (w[::2] + w[5], "When i is 7 the loop has ended, and i is never 6."), (w, "part takes 1 letter each time, not 2.")]
    else:
        lines = [f"word ← \"{w[:3]}\"", "result ← \"\"", "i ← 1", *block("REPEAT 3 TIMES", "result ← join(result, part(word, 1, i))", "i ← i + 1"), "DISPLAY(result)"]
        val, why = w[0] + w[:2] + w[:3], f"The passes add part(word, 1, 1), part(word, 1, 2) and part(word, 1, 3): {say(w[0])}, {say(w[:2])} and {say(w[:3])}."
        wrong = [(w[:3], "Each pass starts again from the first letter and takes one letter more."), (w[:3] * 3, "The length is i, which is 1, 2 and then 3."), (w[:3] + w[:2] + w[0], "i grows, so the shortest part comes first."), (w[0] * 3, "The length grows with i; it does not stay 1."), (w[0] + w[1] * 2 + w[2] * 3, "Each pass takes the first i letters, not letter number i, i times.")]
    return _ask(rng, _JOIN + _PART + "What does the program display?", val, [(x, note) for x, note in wrong if x != val], why, listing(*lines), rank=False)


# ------------------------------------------------------------------- 3.10 a list walked by its index

def index_walk(rng, d):
    """A loop that uses an index to read and change a list."""
    n = {"easy": 4, "medium": 4, "hard": 5}[d]
    xs = rng.sample(range(2, 10), n)
    name = rng.choice(["nums", "steps", "points", "marks"])
    if d == "easy":
        k = rng.randint(2, 5)
        start = rng.choice([1, 2])
        lines = [f"{name} ← {_list(xs)}", f"i ← {start}", *block("REPEAT UNTIL(i > 4)", f"{name}[i] ← {name}[i] + {k}", f"i ← i + {start}"), f"DISPLAY({name})"]
        out = [x + k if (p >= start and (p - start) % start == 0) else x for p, x in enumerate(xs, 1)]
        wrong = [(_list([x + k for x in xs]) if start == 2 else _list([x + k if p > 1 else x for p, x in enumerate(xs, 1)]), "i takes the values 2 and 4, so only two elements change." if start == 2 else "i starts at 1, the first element."),
                 (_list([x + k if p < 4 else x for p, x in enumerate(xs, 1)]) if start == 1 else _list([x + k if p in (1, 3) else x for p, x in enumerate(xs, 1)]), "The loop still runs when i is 4." if start == 1 else "i starts at 2, and the first element is at index 1."),
                 (_list(xs), "Each pass stores a new value in the list."), (_list([xs[0] + k] + xs[1:]) if start == 1 else _list([xs[0], xs[1] + k] + xs[2:]), "The loop goes on until i is greater than 4.")]
        why = (f"i takes the values 1, 2, 3 and 4, so {k} is added to every element." if start == 1 else f"i takes the values 2 and 4, so {k} is added to the second and the fourth element only.")
    elif d == "medium":
        lines = [f"{name} ← {_list(xs)}", "i ← 2", *block(f"REPEAT UNTIL(i > LENGTH({name}))", f"{name}[i] ← {name}[i] + {name}[i − 1]", "i ← i + 1"), f"DISPLAY({name})"]
        out = list(itertools.accumulate(xs))
        old = [xs[0]] + [xs[p] + xs[p - 1] for p in range(1, n)]
        wrong = [(_list(old), "By the time an element is used, the pass before has already changed it."), (_list(xs[:1] + out[1:-1] + xs[-1:]), "The loop also runs when i is the last index."),
                 (_list([2 * xs[0]] + [2 * xs[0] + v - xs[0] for v in out[1:]]), "i starts at 2, so the first element does not change."), (_list([xs[p] + xs[p + 1] for p in range(n - 1)] + xs[-1:]), "Each element is added to the one before it, not to the one after it.")]
        why = f"Each element gets the element before it added, and that one has already been changed. So every element becomes the sum of all up to it: {_list(out)}."
    else:
        lines = [f"{name} ← {_list(xs)}", "i ← 1", *block(f"REPEAT UNTIL(i > LENGTH({name}))", *block(f"IF({name}[i] MOD 2 = 0)", f"REMOVE({name}, i)"), "i ← i + 1"), f"DISPLAY({name})"]
        out, i = list(xs), 1
        while i <= len(out):
            if out[i - 1] % 2 == 0:
                del out[i - 1]
            i += 1
        clean = [x for x in xs if x % 2]
        if out == clean or not 1 <= len(clean):
            raise Degenerate                    # wants two even numbers side by side
        skipped = next(x for x in out if x % 2 == 0)
        wrong = [(_list(clean), f"After a REMOVE the next element moves into place i, and then i goes up, so {skipped} is never tested."), (_list([x for x in xs if x % 2 == 0]), "MOD 2 = 0 is true for even numbers, and those are the ones removed."),
                 (_list(xs), "Even elements that are tested are removed."), (_list([x for p, x in enumerate(xs) if x % 2 or p != next(q for q, y in enumerate(xs) if y % 2 == 0)]), "The loop does not stop after the first REMOVE."), (_list(out[:-1] or [0]), "Only even elements are removed.")]
        wrong = [w for w in wrong if w[0] != "[0]"]
        why = f"REMOVE shifts the later elements one place to the left, and then i goes up by 1. The element just after a removed one is skipped, so {skipped} stays: {_list(out)}."
    return _ask(rng, "What does the program display?", _list(out), wrong, why, listing(*lines))


# ------------------------------------------------------------------- 1.2 and 3.8 numbers typed by the user

def input_loop(rng, d):
    """INPUT() in a loop: which numbers count, and when the loop ends."""
    n = {"easy": 3, "medium": rng.choice([3, 4, 5]), "hard": 5}[d]
    xs = rng.sample(range(2, 20), n)
    typed = ", ".join(map(str, xs))
    if d == "easy":
        lines = ["total ← 0", *block("REPEAT 3 TIMES", "x ← INPUT()", "total ← total + x"), "DISPLAY(total)"]
        val = sum(xs)
        wrong = [(xs[-1], "total gains every number, not only the last."), (3 * xs[0], "Each pass reads a new number."), (val - xs[0], "The first number counts too."), (val - xs[-1], "The third number is added before the loop ends."),
                 (val + 3, "The numbers are added; the passes are not counted."), (val + xs[-1], "Each number is added once."), (max(xs), "The numbers are added, not compared.")]
        return _ask(rng, f"The user types {typed} in that order. What is displayed?", val, wrong, f"Each pass reads one number and adds it: {' + '.join(map(str, xs))} = {val}.", listing(*lines))
    if d == "medium":
        count = rng.random() < 0.5
        lines = [f"{'count' if count else 'total'} ← 0", "x ← INPUT()", *block("REPEAT UNTIL(x = 0)", "count ← count + 1" if count else "total ← total + x", "x ← INPUT()"), f"DISPLAY({'count' if count else 'total'})"]
        val = n if count else sum(xs)
        wrong = ([(n + 1, "The 0 ends the loop and is not counted."), (n - 1, "The first number is read before the loop, and the first pass counts it."), (sum(xs), "count rises by 1 for each number; the numbers are not added."), (0, "The 0 ends the loop; count keeps its value."), (xs[-1], "count holds how many numbers came before the 0.")] if count else
                 [(sum(xs[1:]), "The first number is read before the loop, and the first pass adds it."), (sum(xs[:-1]), "The last number is added before the 0 is read."), (n, "The numbers are added, not counted."), (0, "The 0 ends the loop; total keeps its value."), (sum(xs) + xs[0], "The first number is added once, on the first pass."), (sum(xs) + xs[-1], "Each number is added once.")])
        return _ask(rng, f"The user types {typed}, 0 in that order. What is displayed?", val, wrong,
                    (f"The loop runs once for each number before the 0, so count ends as {val}." if count else f"Each number is added before the next one is read, and the 0 ends the loop: {' + '.join(map(str, xs))} = {val}."), listing(*lines))
    lines = ["low ← INPUT()", "high ← low", *block("REPEAT 4 TIMES", "x ← INPUT()", *block("IF(x < low)", "low ← x"), *block("ELSE", *block("IF(x > high)", "high ← x"))), "DISPLAY(high − low)"]
    val = max(xs) - min(xs)
    wrong = [(max(xs), "The smallest number is taken away from the largest."), (max(xs) + min(xs), "The program subtracts."), (abs(xs[-1] - xs[0]), "low and high are the smallest and largest numbers, not the first and the last."), (min(xs), "That is low; the program displays high − low."),
             (max(xs) - sorted(xs)[1], "The smallest number counts, even when it comes late."), (sorted(xs)[-2] - min(xs), "The largest number counts, even when it comes late."), (sum(xs), "The numbers are compared, not added.")]
    return _ask(rng, f"The user types {typed} in that order. What is displayed?", val, wrong, f"low ends as the smallest number, {min(xs)}, and high as the largest, {max(xs)}. {max(xs)} − {min(xs)} = {val}.", listing(*lines))


# ------------------------------------------------------------------- 4.1 and 4.2 networks

_LAYOUTS = [
    ({"A": (0, 0), "B": (1, 0), "C": (2, 0), "D": (0, 1), "E": (1, 1), "F": (2, 1)}, ["AB", "BC", "DE", "EF", "AD", "BE", "CF", "AE", "BF"], "AF"),
    ({"A": (0, 0), "B": (1, 0), "C": (2, 0), "D": (0, 1), "E": (1, 1), "F": (2, 1)}, ["AB", "BC", "DE", "EF", "AD", "BE", "CF", "BD", "CE"], "DC"),
    ({"P": (0, 1), "Q": (1, 0), "R": (1, 2), "S": (2, 0), "T": (2, 2), "U": (3, 1)}, ["PQ", "PR", "QS", "RT", "SU", "TU", "QR", "ST", "QT"], "PU"),
    ({"P": (0, 1), "Q": (1, 0), "R": (1, 1), "S": (1, 2), "T": (2, 0), "U": (2, 2), "V": (3, 1)}, ["PQ", "PR", "PS", "QT", "SU", "TV", "UV", "QR", "RS", "RT", "RV"], "PV"),
    ({"J": (0, 0), "K": (1, 0), "L": (2, 0), "M": (0, 1), "N": (1, 1), "O": (2, 1), "R": (1, 2)}, ["JK", "KL", "MN", "NO", "JM", "KN", "LO", "MR", "NR", "OR"], "JO"),
]


def _reach(links, a, b, gone=()):
    """The least number of links from a to b that avoid the devices in ``gone``, or None."""
    seen, edge, n = {a}, {a}, 0
    while edge:
        if b in edge:
            return n
        edge = {y for link in links for x, y in (link, link[::-1]) if x in edge and y not in gone} - seen
        seen |= edge
        n += 1
    return None


def _walks(links, a, b, path=""):
    """Every path from a to b that visits no device twice."""
    path = path or a
    if path[-1] == b:
        return [path]
    steps = sorted({y for link in links for x, y in (link, link[::-1]) if x == path[-1] and y not in path})
    return [w for y in steps for w in _walks(links, a, b, path + y)]


def network(rng, d):
    """A drawn network: a path, the device that everything depends on, the links that must fail."""
    spots, pool, (a, b) = rng.choice(_LAYOUTS)
    names = sorted(spots)
    wanted = rng.choice([1, 2, 2, 3, 3]) if d == "hard" else None           # links that must fail, spread evenly
    least_of = lambda links: next(k for k in range(1, 6) if any(_reach([x for x in links if x not in lost], a, b) is None for lost in itertools.combinations(links, k)))
    for _ in range(200):
        links = sorted(rng.sample(pool, rng.randint(len(spots) - 1, len(pool) if d == "hard" else len(pool) - 1)))
        if all(_reach(links, a, n) is not None for n in names) and wanted in (None, least_of(links)):      # every device reaches every other
            break
    else:
        raise Degenerate
    stim = figure(figures.network(names, [tuple(x) for x in links], positions=spots, caption="Devices and the links between them. Data can go either way along a link."))
    show = lambda path: "–".join(path)
    others = [n for n in names if n not in (a, b)]
    if d == "easy":
        walks = _walks(links, a, b)
        near = {}
        for w in _walks(pool, a, b):
            missing = [w[i:i + 2] for i in range(len(w) - 1) if w[i:i + 2] not in links and w[i + 1] + w[i] not in links]
            if len(missing) == 1:
                near[w] = f"No link joins {missing[0][0]} and {missing[0][1]}."
        right = rng.choice([w for w in walks if 3 <= len(w) <= 5] or [""])
        if not right or len(near) < 3:
            raise Degenerate
        return _ask(rng, f"Which is a path from device {a} to device {b} in the network?", show(right), [(show(w), near[w]) for w in rng.sample(sorted(near), 3)],
                    f"Each device in a path must be linked directly to the next one. {right[0]} is linked to {_and([right[1], *(f'{x} to {y}' for x, y in zip(right[1:], right[2:]))])}.", stim, est=60)
    if d == "medium":
        cuts = [n for n in others if _reach(links, a, b, {n}) is None]
        if len(cuts) != 1:
            raise Degenerate
        free = [n for n in others if n not in cuts]

        def way(n):
            w = min(_walks([x for x in links if n not in x], a, b), key=len)
            return f"Without {n}, data can still go {show(w)}."
        return _ask(rng, f"Which one device, if it fails, makes it impossible to send data from {a} to {b}?", f"Device {cuts[0]}", [(f"Device {n}", way(n)) for n in rng.sample(free, 3)],
                    f"Every path from {a} to {b} goes through {cuts[0]}. It is a single point of failure: the network has no redundancy there.", stim)
    least = wanted
    apart = {2: "two paths", 3: "three paths"}
    lost = next(lost for lost in itertools.combinations(links, least) if _reach([x for x in links if x not in lost], a, b) is None)
    cut = _and(show(x) for x in lost)
    shortest = _reach(links, a, b)
    wrong = [(least + 1, f"Fewer are enough: without {cut}, no path is left."), (least - 1, f"With only {least - 1} link{'s' if least != 2 else ''} down, a path from {a} to {b} is always left."),
             (least - 2, f"With only 1 link down, a path from {a} to {b} is always left."),
             (least + 2, f"Fewer are enough: without {cut}, no path is left."), (len(links), "Not every link has to fail, only one on each path."), (least + 3, f"Fewer are enough: without {cut}, no path is left.")]
    wrong = [w for w in wrong if w[0] > 0]
    return _ask(rng, f"What is the least number of links that must fail before {a} can no longer send data to {b}?", least, rng.sample(wrong, len(wrong)),
                f"If {cut} {'fail' if least > 1 else 'fails'}, no path is left. " + (f"There are {apart[least]} from {a} to {b} that share no link, so fewer failures always leave one of them." if least > 1 else f"Every path from {a} to {b} uses that link."), stim, rank=False)


# ------------------------------------------------------------------- 4.3 work shared among processors

def shared_work(rng, d):
    """Speedup, a sequential part that cannot be shared, and the limit it sets."""
    job = rng.choice(["A program that searches satellite photos", "A program that renders a short film", "A weather model", "A program that checks a list of passwords", "A program that sorts medical images"])
    if d == "easy":
        p, fast, up = rng.choice([(2, 40, 1.5), (4, 30, 3), (4, 20, 2.5), (8, 20, 4), (8, 15, 6), (4, 24, 2.5), (2, 50, 1.8), (8, 12, 5), (6, 25, 4), (4, 18, 3.5)])
        slow = int(fast * up)
        if rng.random() < 0.6:
            return _ask(rng, f"{job} takes {slow} seconds on one processor and {fast} seconds on {p} processors. What is the speedup?", f"{up:g}",
                        [(p, f"That is the number of processors. The speedup is that large only if all of the work can be shared evenly."), (slow - fast, "Speedup is a ratio, not the number of seconds saved."), (f"{up + 1:g}", f"{up + 1:g} × {fast} is more than {slow}."),
                         (f"{round(slow / p / fast, 2):g}", f"The {fast} seconds already come from {p} processors; divide only the two times."), (f"{up - 0.5:g}", f"{up - 0.5:g} × {fast} is less than {slow}.")],
                        f"Speedup is the sequential time divided by the parallel time: {slow} ÷ {fast} = {up:g}.", est=60, rank=False)
        return _ask(rng, f"{job} takes {slow} seconds on one processor. On {p} processors the speedup is {up:g}. How long does it take on {p} processors?", f"{fast} seconds",
                    [(f"{int(slow * up)} seconds", "More processors make the time shorter, so divide by the speedup."), (f"{slow / p:g} seconds", f"That would be a speedup of {p}."), (f"{slow - fast} seconds", "That is the time saved, not the time taken."), (f"{fast + 5} seconds", f"{slow} ÷ {fast + 5} is less than {up:g}.")],
                    f"Speedup = sequential time ÷ parallel time, so the parallel time is {slow} ÷ {up:g} = {fast} seconds.", est=60)
    if d == "medium":
        s, t = rng.choice(range(10, 45, 5)), rng.choice(range(10, 45, 5))
        p = rng.choice([2, 3, 4])
        n = p * rng.randint(1, 3) + rng.randint(1, p - 1)
        rounds = math.ceil(n / p)
        val = s + rounds * t
        return _ask(rng, f"{job} first spends {s} seconds reading its data, which only one processor can do. After that it has {n} independent tasks of {t} seconds each. What is the least time the whole program can take on {p} processors?", f"{val} seconds",
                    [(f"{s + n * t} seconds", "That is the time on one processor."), (f"{rounds * t} seconds", f"The {s} seconds of reading have to be added."), (f"{s + (rounds - 1) * t} seconds", f"In {rounds - 1} round{'s' if rounds > 2 else ''} {p} processors finish only {(rounds - 1) * p} of the {n} tasks."),
                     (f"{s + t} seconds", f"That would need {n} processors."), (f"{math.ceil((s + n * t) / p)} seconds", "The reading cannot be shared, and a task cannot be split."), (f"{s + (rounds + 1) * t} seconds", f"{rounds} rounds are enough: {rounds} × {p} is at least {n}."), (f"{rounds * (s + t)} seconds", "The data is read only once.")],
                    f"{p} processors need {rounds} round{'s' if rounds > 1 else ''} for {n} tasks, and each round takes {t} seconds. With the reading: {s} + {rounds} × {t} = {val} seconds.")
    s = rng.choice([10, 12, 15, 20, 30])
    p = rng.choice([2, 4, 5])
    w = s * rng.choice([3, 4, 5, 7, 9, 11])
    if rng.random() < 0.5:
        up = (s + w) // s
        return _ask(rng, f"{job} takes {s + w} seconds on one processor. {s} of those seconds are a sequential part that cannot be shared; the rest can be shared evenly among any number of processors. Which statement about the speedup is true?", f"It always stays below {up}",
                    [(f"It doubles each time the number of processors doubles", f"Only the shared part gets shorter; the {s} seconds stay."), (f"It can never be more than 2", f"With very many processors the time comes close to {s} seconds, and {s + w} ÷ {s} is {up}."),
                     (f"It is equal to the number of processors", f"That would need all {s + w} seconds to be shared."), (f"It always stays below {up - 1}", f"With enough processors it passes {up - 1}: the time can come as close to {s} seconds as you like.")],
                    f"However many processors there are, the program needs more than {s} seconds. So the speedup is less than {s + w} ÷ {s} = {up}. The sequential part sets the limit.")
    w = p * 4 * rng.randint(2, 8)
    before, after = s + w // p, s + w // (2 * p)
    return _ask(rng, f"{job} has a sequential part of {s} seconds. The rest would take {w} seconds on one processor and can be shared evenly. How much shorter is the whole run on {2 * p} processors than on {p}?", f"{before - after} seconds",
                [(f"{before} seconds", f"That is the whole run on {p} processors."), (f"{after} seconds", f"That is the whole run on {2 * p} processors."), (f"{before / 2:g} seconds", f"Only the shared part is halved, not the {s} seconds."), (f"{w // p} seconds", f"That is the shared part on {p} processors; doubling the processors halves it, and half of it is saved."), (f"{s + w - after} seconds", "That compares with one processor."),
                 (f"{w // (4 * p)} seconds", f"That is what the next doubling, from {2 * p} to {4 * p} processors, would save."), (f"{p} seconds", "That is the number of processors added, not a time.")],
                f"On {p} processors: {s} + {w} ÷ {p} = {before} seconds. On {2 * p}: {s} + {w} ÷ {2 * p} = {after}. The difference is {before - after} seconds.")


# ------------------------------------------------------------------- 2.2 compression by run lengths

def _runs(s):
    return [(ch, len(list(g))) for ch, g in itertools.groupby(s)]


def _coded(s):
    return "".join(f"{ch}{n}" for ch, n in _runs(s))


def run_lengths(rng, d):
    """A lossless method worked by hand: each run of a letter becomes the letter and its length."""
    rule = "To shorten a text, a program replaces each run of the same letter with that letter and the length of the run. "
    letters = rng.sample("ABCDEFGHKLMNPRSTWXYZ", 3)
    if d in ("easy", "medium"):
        order = [letters[0], letters[1], letters[rng.choice([0, 2])]] + ([letters[1]] if d == "medium" and rng.random() < 0.5 else [])
        sizes = [rng.randint(2, 6) for _ in order]
        s = "".join(ch * n for ch, n in zip(order, sizes))
        coded = _coded(s)
        if d == "easy":
            off = list(sizes)
            off[rng.randrange(len(off))] -= 1
            total = {ch: s.count(ch) for ch in order}
            wrong = [("".join(f"{ch}{n}" for ch, n in zip(order, off)), "Count each run again: one of the lengths is 1 too small."), ("".join(order), "Without the lengths the text could not be rebuilt."),
                     ("".join(f"{ch}{n}" for ch, n in total.items()), "Each run is coded on its own, in its place; the runs of one letter are not added up."), ("".join(f"{ch}{n}" for ch, n in zip(order, sizes[::-1])), "The lengths are in the wrong order."),
                     ("".join(f"{ch}{n}" for ch, n in zip(order, [n + 1 for n in sizes])), "Each length is 1 too large.")]
            return _ask(rng, rule + f"What does {s} become?", coded, wrong, f"The runs are {', '.join(ch * n for ch, n in zip(order, sizes))}. Each becomes a letter and a number: {coded}.", est=60)
        saved = len(s) - len(coded)
        if saved < 2:
            raise Degenerate
        return _ask(rng, rule + f"By how many characters does it shorten {s}?", saved,
                    [(len(coded), f"That is the length of the coded text, {coded}."), (len(s), "That is the length of the original text."), (len(s) - len(order), "The lengths of the runs have to be stored too."), (len(order), "That is the number of runs."), (saved + 1, f"{coded} has {len(coded)} characters."), (saved - 1, f"The original text has {len(s)} characters."), (max(sizes), "That is the length of the longest run.")],
                    f"{s} has {len(s)} characters, and {coded} has {len(coded)}. {len(s)} − {len(coded)} = {saved}.")

    def make(runs):
        """Eight letters in so many runs."""
        cut = sorted(rng.sample(range(1, 8), runs - 1))
        sizes = [y - x for x, y in zip([0, *cut], [*cut, 8])]
        return "".join(letters[i % 3] * n for i, n in enumerate(sizes))
    right, wrong = make(rng.choice([5, 6, 7])), [make(k) for k in (2, 3, 4)]
    note = lambda s: f"It becomes {_coded(s)}, with {len(_coded(s))} characters" + (", the same length as before." if len(_coded(s)) == 8 else " in place of 8.")
    return _ask(rng, rule + "Which text of 8 letters gets longer?", right, [(w, note(w)) for w in wrong], f"{right} has {len(_runs(right))} runs, and each takes 2 characters: {_coded(right)} has {len(_coded(right))} characters. A text with little repetition gains nothing from this method.")


# ------------------------------------------------------------------- 2.4 a program that works through a table

_SHEETS = [("Books in a school library", "Book", ("Pages", range(90, 420, 10)), ("Loans", range(2, 40)), "book"),
           ("Bus stops on one morning", "Stop", ("Riders", range(5, 60)), ("Late", range(0, 13)), "stop"),
           ("Rides on a city's scooters", "Ride", ("Minutes", range(4, 40)), ("Blocks", range(3, 45)), "ride"),
           ("Plants in a greenhouse", "Plant", ("Height", range(12, 90)), ("Leaves", range(4, 40)), "plant")]


def table_steps(rng, d):
    """Filter, change and combine the rows of a small table."""
    caption, first, (h1, r1), (h2, r2), one = rng.choice(_SHEETS)
    rows = [("ABCDEF"[i], x, y) for i, (x, y) in enumerate(zip(rng.sample(r1, 6), rng.sample(r2, 6)))]
    k = sorted(r[1] for r in rows)[rng.choice([1, 2, 3, 4] if d == "easy" else [2, 3])]                      # a limit that one row meets exactly
    kept, equal = [r for r in rows if r[1] > k], [r for r in rows if r[1] == k]
    note = {"Late": " Late is in minutes.", "Height": " Height is in centimeters."}
    extra = note.get(h1, note.get(h2, ""))
    stim = table(caption + ("." + extra if extra else ""), [first, h1, h2], rows)
    cond = f"{h1} > {k}"
    if d == "easy":
        return _ask(rng, f"A program keeps only the rows with {cond} and displays how many rows are left. What does it display?", len(kept),
                    [(len(kept) + 1, f"{h1} is exactly {k} in row {equal[0][0]}, and that is not greater than {k}."), (6 - len(kept) - 1, "That counts the rows with a smaller value."), (6, "The other rows are filtered out first."), (sum(r[1] for r in kept), "The rows are counted; their values are not added."), (max(len(kept) - 1, 0), "Test every row, the first and the last too.")],
                    f"Rows {_and(r[0] for r in kept)} pass the test: {len(kept)} rows." if len(kept) > 1 else f"Only row {kept[0][0]} passes the test.", stim)
    if d == "medium":
        val = sum(r[2] for r in kept)
        return _ask(rng, f"A program keeps only the rows with {cond}. Then it adds up the values of {h2} in the rows that are left. What does it display?", val,
                    [(val + equal[0][2], f"Row {equal[0][0]} has {h1} exactly {k}, so it is not kept."), (sum(r[2] for r in rows), f"The other rows are filtered out before the values are added."), (sum(r[1] for r in kept), f"The program adds {h2}, not {h1}."), (len(kept), "The values are added; the rows are not counted."),
                     (sum(r[2] for r in rows if r[1] < k), "Those are the rows that were dropped."), (max(r[2] for r in kept), "All of the values left are added, not only the largest.")],
                    f"Rows {_and(r[0] for r in kept)} are kept. {' + '.join(str(r[2]) for r in kept)} = {val}.", stim)
    j = sorted(r[2] for r in rows)[rng.choice([3, 4])]
    both = [r for r in rows if r[1] > k and r[2] < j]
    if len(both) < 2:
        raise Degenerate
    val = 2 * sum(r[2] for r in both)
    either = 2 * sum(r[2] for r in rows if r[1] > k or r[2] < j)
    return _ask(rng, f"A program keeps only the rows with ({cond}) AND ({h2} < {j}). It doubles {h2} in each row that is left and adds up the doubled values. What does it display?", val,
                [(val // 2, "The values are doubled before they are added."), (either, "With AND, a row must pass both tests."), (2 * sum(r[2] for r in kept), f"The second test, {h2} < {j}, removes rows too."), (2 * sum(r[2] for r in rows if r[1] >= k and r[2] <= j), f"The tests are > and <, so a row with {h1} equal to {k} or {h2} equal to {j} is not kept."),
                 (2 * sum(r[2] for r in rows if r[2] < j), f"The first test, {cond}, removes rows too."), (2 * len(both), "The values are added; the rows are not counted."), (2 * max(r[2] for r in both), "All of the doubled values are added."), (2 * val, "Each value is doubled once.")],
                f"Rows {_and(r[0] for r in both)} pass both tests. {' + '.join(f'{2 * r[2]}' for r in both)} = {val}.", stim)


# ------------------------------------------------------------------- 3.17 how the work grows

def growth(rng, d):
    """Steps counted for a few input sizes: linear, square, exponential, constant."""
    c, q, fixed = rng.randint(3, 9), rng.randint(1, 3), rng.randint(60, 200)
    kinds = {"constant": lambda n: fixed, "linear": lambda n: c * n + 0, "square": lambda n: q * n * n, "exponential": lambda n: 2 ** n}
    order = rng.sample(sorted(kinds), 4)
    names = dict(zip(order, "WXYZ"))
    sizes = [4, 8, 16]
    stim = table("Steps that four methods need for the same task", ["Items", *"WXYZ"], [[n, *(f"{kinds[k](n):,}" for k in order)] for n in sizes])
    say = {"constant": "the number of steps does not change", "linear": "twice the items, twice the steps", "square": "twice the items, 4 times the steps", "exponential": "twice the items, and the steps are squared"}
    if d == "medium":
        return _ask(rng, "Which method does not run in a reasonable amount of time, whatever computer it runs on?", f"Method {names['exponential']}", [(f"Method {names[k]}", f"For {names[k]}, {say[k]}. That is reasonable.") for k in ("constant", "linear", "square")],
                    f"{names['exponential']} needs 2 to the power n steps for n items: 4 more items make 16 times the work. Exponential growth is unreasonable, and at 100 items no computer could finish. It hardly shows at 4 items.", stim)
    kind, n = {"easy": (rng.choice(["linear", "constant", "linear"]), 32), "hard": (rng.choice(["square", "linear", "square"]), rng.choice([40, 80]))}[d]
    val = kinds[kind](n)
    big = kinds[kind](16)
    times = n // 4
    pool = {"constant": [(2 * fixed, "The steps for this method do not grow with the items."), (4 * fixed, "The steps for this method do not grow with the items."), (n, "That is the number of items, not of steps."), (fixed + n, "Nothing is added as the number of items grows.")],
            "linear": [(big, "That is the row for 16 items; the steps grow with the items."), (big + kinds[kind](8), "The last two rows are not added; twice the items make twice the steps."), (big + n - 16, "The steps do not go up by as much as the items do."), (2 * big, "That is the pattern for 32 items."),
                       (4 * big, "That would be 4 times the steps for 16 items: look at how the column grows." if n == 32 else "That is the pattern for 64 items."), (times ** 2 * kinds[kind](4), f"{times} times the items make only {times} times the steps here."), (2 * n * c, "Count the doublings again: that is one too many.")],
            "square": [(times * kinds[kind](4), f"{times} times the items make more than {times} times the steps here."), (2 * big, "Twice the items make 4 times the steps here, not twice."), (4 * big, "That is the pattern for 32 items."), (n * n * (q + 1), f"For 4 items the method needs {kinds[kind](4)} steps, {q} × 4 × 4."), (16 * big, "That is the pattern for 64 items."),
                       (2 * val, f"{times} × {times} × {kinds[kind](4)} is half of that.")]}[kind]
    wrong = [(f"{w:,}", note) for w, note in pool if w != val]
    why = {"constant": f"{names[kind]} needs {fixed} steps in every row, whatever the number of items.", "linear": f"{names[kind]} needs {c} steps for each item: {c} × {n} = {val:,}.",
           "square": f"In {names[kind]}, twice the items make 4 times the steps, so the steps grow with the square of the items. {n} items are {times} times 4 items, and {times} × {times} × {kinds[kind](4)} = {val:,}."}[kind]
    q = _ask(rng, f"The pattern in the table goes on. How many steps does method {names[kind]} need for {n} items?", f"{val:,}", wrong, why, stim, rank=kind != "constant")
    for c in q["choices"]:                      # a made-up option takes its commas from the answer, which may be too short to have one
        if c["text"].isdigit():
            c["text"] = f"{int(c['text']):,}"
    return q


# ------------------------------------------------------------------- two right answers, as in the exam's last eight

def _two_right(rng, prompt, lines, truth, why, *, stim, note):
    right = tuple(i for i, t in enumerate(truth) if t)
    wrong = [p for p in _PAIRS if p != right]
    rng.shuffle(wrong)
    name = lambda pair: f"{_ROMAN[pair[0]]} and {_ROMAN[pair[1]]}"
    return choices(rng, prompt, name(right), [(name(p), _off(p, truth, right) + note([i for i in p if not truth[i]])) for p in wrong[:3]], sub="two_answers", est=100,
                   tags=[*TAGS, SELECT_TWO], stim=stim, why=f"{name(right)} are correct. {why}")


def _conditions(rng, d, x, y):
    """A condition on x and y as the program writes it, and its value."""
    cmp = {">": lambda a, b: a > b, "<": lambda a, b: a < b, "≥": lambda a, b: a >= b, "≤": lambda a, b: a <= b, "=": lambda a, b: a == b, "≠": lambda a, b: a != b}

    def atom(form):
        op = rng.choice(list(cmp))
        if form == 0:
            return f"x {op} y", cmp[op](x, y)
        if form == 1:
            n = rng.choice([x, x - 1, x + 2, x + 5, x - 3])
            return f"x {op} {n}", cmp[op](x, n)
        m = rng.choice([2, 3, 5])
        r = rng.randrange(m)
        return f"y MOD {m} = {r}", y % m == r
    one, other = rng.sample(range(3), 2)
    (s, u), (t, v) = atom(one), atom(other)
    if d == "easy":
        return s, u, f"{s} is {_truth(u)}"
    if d == "medium":
        both = rng.random() < 0.5
        val = (u and v) if both else (u or v)
        return f"({s}) {'AND' if both else 'OR'} ({t})", val, f"{s} is {_truth(u)} and {t} is {_truth(v)}"
    both = rng.random() < 0.5
    if rng.random() < 0.5:
        val = not ((u and v) if both else (u or v))
        return f"NOT(({s}) {'AND' if both else 'OR'} ({t}))", val, f"{s} is {_truth(u)} and {t} is {_truth(v)}, and NOT reverses the whole"
    val = ((not u) and v) if both else ((not u) or v)
    return f"(NOT({s})) {'AND' if both else 'OR'} ({t})", val, f"{s} is {_truth(u)}, which NOT reverses, and {t} is {_truth(v)}"


def two_conditions(rng, d):
    """Which two of four conditions are true?"""
    x, y = rng.sample(range(4, 25), 2)
    truth = [True, True, False, False]
    rng.shuffle(truth)
    lines, whys, seen = [], [], set()
    for i, want in enumerate(truth):
        for _ in range(200):
            shown, val, why = _conditions(rng, d, x, y)
            if val == want and shown not in seen and len({p for p in (shown.split(" AND ") if " AND " in shown else shown.split(" OR "))}) == (1 if d == "easy" else 2):
                break
        else:
            raise Degenerate
        seen.add(shown)
        lines.append(f"{_ROMAN[i]}. {shown}")
        whys.append(f"{_ROMAN[i]}: {why}.")
    return _two_right(rng, f"x is {x} and y is {y}. Which two conditions are true?", lines, truth, " ".join(w for w, t in zip(whys, truth) if not t), stim=passage("\n".join(lines), "Conditions"), note=lambda bad: "")


def two_calls(rng, d):
    """Which two of four calls return true?"""
    a, b = rng.randint(3, 6), rng.randint(10, 20)
    if d == "easy":
        name, params, body, f = rng.choice([
            ("fits", "a, b", [f"RETURN(a + b ≤ {b})"], lambda p, q: p + q <= b),
            ("ahead", "a, b", ["RETURN(a > b * 2)"], lambda p, q: p > q * 2),
            ("shares", "a, b", ["RETURN(a MOD b = 0)"], lambda p, q: p % q == 0)])
    elif d == "medium":
        name, params, body, f = rng.choice([
            ("allowed", "a, b", [*block(f"IF(a > {b})", "RETURN(false)"), "RETURN(b MOD 2 = 0)"], lambda p, q: p <= b and q % 2 == 0),
            ("special", "a, b", [*block("IF(a MOD b = 0)", "RETURN(true)"), f"RETURN(a > {b})"], lambda p, q: p % q == 0 or p > b)])
    else:
        name, params, body, f = rng.choice([
            ("meets", "a, b", ["x ← a", *block("REPEAT UNTIL(x > 20)", "x ← x + b"), "RETURN(x MOD 2 = 0)"], lambda p, q: (p + q * (max(0, (20 - p) // q + 1) if p <= 20 else 0)) % 2 == 0),
            ("steps", "a, b", ["count ← 0", *block("REPEAT UNTIL(a < b)", "a ← a − b", "count ← count + 1"), f"RETURN(count > {a})"], lambda p, q: p // q > a)])
    top = 24 if d == "hard" else 30
    pairs = [(p, q) for p in range(6, top) for q in range(2, 12) if name not in ("shares", "special") or p > q]
    rng.shuffle(pairs)
    good, bad = [p for p in pairs if f(*p)], [p for p in pairs if not f(*p)]
    if name == "shares":
        bad = [(p, q) for p, q in bad if p % q in (1, q - 1)]
    if len(good) < 2 or len(bad) < 2:
        raise Degenerate
    truth = [True, True, False, False]
    rng.shuffle(truth)
    use = {True: iter(good), False: iter(bad)}
    calls = [next(use[t]) for t in truth]
    lines = [f"{_ROMAN[i]}. {name}({p}, {q})" for i, (p, q) in enumerate(calls)]

    def why(p, q):
        if name == "fits":
            return f"{p} + {q} is {p + q}, which is {'at most' if p + q <= b else 'more than'} {b}"
        if name == "ahead":
            return f"{q} × 2 is {q * 2}, and {p} is {'greater' if p > q * 2 else 'not greater'}"
        if name == "shares":
            return f"{p} MOD {q} is {p % q}"
        if name == "allowed":
            return f"{p} is greater than {b}, so the first RETURN ends the call" if p > b else f"{p} is not greater than {b}, and {q} is {'odd' if q % 2 else 'even'}"
        if name == "special":
            return f"{p} MOD {q} is 0, so the first RETURN ends the call" if p % q == 0 else f"{p} MOD {q} is {p % q}, and {p} is {'greater' if p > b else 'not greater'} than {b}"
        if name == "meets":
            v = p
            while v <= 20:
                v += q
            return f"x stops at {v}, an {'odd' if v % 2 else 'even'} number"
        return f"count ends as {p // q}, {'which is' if p // q > a else 'not'} more than {a}"
    return _two_right(rng, "Which two calls return true?", lines, truth, " ".join(f"{_ROMAN[i]}: {why(*c)}." for i, c in enumerate(calls)),
                      stim=listing(*block(f"PROCEDURE {name}({params})", *body), "", *lines), note=lambda bad: "")


two_conditions.sub = two_calls.sub = "two_answers"
COURSE = {"apcsp": [
    (C, two_programs, 4), (C, one_line, 3), (D, repair, 5), ("csp_lists", index_walk, 4), ("csp_programming", strings, 5), ("csp_tracing", input_loop, 3),
    ("csp_tracing", two_conditions, 4), ("csp_procedures", two_calls, 4), ("csp_internet", network, 5), ("csp_internet", shared_work, 5),
    ("csp_binary", run_lengths, 4), ("csp_data", table_steps, 5), ("csp_algorithms", growth, 4),
]}


# =================================================================== written by hand, one question to a set

def _q(id, tier, skill, prompt, right, *rest, source=None):
    """(id, tier, skill, prompt, right, wrong, note, wrong, note, wrong, note, explanation)"""
    *pairs, why = rest
    assert len(pairs) == 6, id
    return {"id": id, "difficulty": tier, "source": source, "questions": [(skill, "applications", prompt, right, list(zip(pairs[::2], pairs[1::2])), why)]}


_DEVELOPMENT = [
    # ---------------------------------------------------------------- 1.1 Collaboration
    _q("collab-voice", "easy", D, "Four students who are all native English speakers are writing an app that takes spoken orders. They add two members who speak English with other accents. How is this most likely to improve the app?",
       "It helps the team notice speech that the app does not understand",
       "It makes the finished program run faster on a phone", "The members of a team do not change how fast a phone runs the code.",
       "It means that the app no longer has to be tested by users", "A wider team finds more problems, but its members are still not all of the users.",
       "It lets the team skip writing down the program's requirements", "Different views make agreed requirements more useful, not less.",
       "People with different backgrounds see different problems. A team that all sounds alike may not notice a bias in its own app."),
    _q("collab-users-early", "easy", D, "A team is planning an app for bus drivers. Which step would best bring the drivers' point of view into the design?",
       "Asking drivers about a normal shift before any screens are drawn",
       "Asking the team's best programmer which screens are easiest to code", "That brings in a programmer's point of view, not a driver's.",
       "Sending the finished app to every driver with a page of instructions", "By then the design is done. Instructions tell drivers what to do and ask them nothing.",
       "Copying the screens of a popular game that some of the drivers like", "What makes a good game says little about what a driver needs at work.",
       "Talking with future users early tells the team what the program is for and what gets in the way, while the design can still change."),
    _q("collab-online-doc", "easy", D, "Three programmers in different cities write a program together. Which use of an online tool best supports their collaboration?",
       "Keeping the code in a shared space where each can comment on the others' changes",
       "Giving each programmer a private copy that the other two do not see until the very end", "Without a shared copy, nobody can give feedback, and the parts may not fit together.",
       "Meeting by video for the first time when all three parts are finished", "By then it is too late to share ideas while the code is being written.",
       "Using a faster Internet connection so that each program file opens sooner", "Speed helps each person; it does not help them work on one another's ideas.",
       "Online tools support collaboration when they let people share their work and give feedback on it."),
    _q("collab-pair-roles", "medium", D, "Ravi types while Mei watches the screen. She says, “If the list is empty, that line divides by zero.” They fix the line and trade places. Which benefit of pair programming does this show?",
       "One person can look for problems while the other writes the code",
       "Two people can write two different parts of the program at the same time", "They work on the same line together, not on two parts.",
       "A program written by a pair does not need to be tested afterward", "Mei found one error by reading. Testing may still find others.",
       "Each person can own the part of the program that he or she typed", "They trade places and work on the same code, so neither owns a part.",
       "In pair programming the partner who is not typing reviews each line as it is written, and the two change roles."),
    _q("collab-conflict", "medium", D, "Half of a team wants a map on the app's first screen, and half wants a list. Which response best shows effective collaboration?",
       "Each side explains what users would gain, and the team tries both with a few users",
       "The two students who joined the project first decide, and the others go along with it", "Who joined first says nothing about which screen serves users better.",
       "The team drops the first screen so that nobody has to be disappointed by the choice", "That avoids the disagreement and leaves the app without a part it needs.",
       "Each half builds its own complete app, and the two groups stop meeting until the end", "That ends the collaboration; the team loses the other half's ideas.",
       "Good teams use communication, negotiation and evidence to settle a disagreement, not rank or silence."),
    _q("collab-perspective-table", "medium", D, "A team asked 60 people to try its bill-paying app. The table shows how many in each group finished without help. What should the team do next?",
       "Work with people over 65 to find out where they get stuck",
       "Ask more people aged 15 to 30, because they do best with it", "That group already succeeds. It has the least to tell the team about what goes wrong.",
       "Release the app, since more than half of all testers finished", "38 of 60 did finish, but most of the oldest group could not pay a bill with it.",
       "Leave out the oldest group the next time, so the results improve", "The numbers would look better, and the app would still fail those users.",
       "Only 5 of the 20 oldest testers finished. Talking with them brings in the point of view that the design has missed.",
       source=table("Testers who paid a bill without help", ["Age", "Tried", "Finished"], [["15–30", 20, 18], ["31–65", 20, 15], ["Over 65", 20, 5]])),
    _q("collab-bias-hard", "hard", D, "A company's résumé-reading program is designed by a team who all went to the same three colleges. The program gives extra points for those colleges. Which change to the way the team works would best help prevent such a problem in the next project?",
       "Including people with other backgrounds when the scoring rules are chosen",
       "Hiring more programmers from the three colleges, so that the work is shared", "More people with the same view are likely to make the same choice.",
       "Using a faster computer, so that more résumés can be read in the same time", "The unfair rule would only be applied faster.",
       "Keeping the scoring rules secret, so that applicants cannot complain about them", "Hiding the rule leaves the bias in place and makes it harder to find.",
       "The rule seemed natural to people who shared one background. Collaboration that includes diverse perspectives helps avoid bias while a program is being designed."),
    _q("collab-feedback-hard", "hard", D, "A farm app shows prices in large tables. In interviews, growers say they look at it in bright sun, with gloves on, while they talk to a buyer. Which change follows most directly from what the growers said?",
       "Show one price at a time in large type, with one big button to go on",
       "Add a second table, so that this year's prices can be compared with last year's", "Two tables would be even harder to read in the sun and to use with gloves.",
       "Store the prices in a different order, so that the program finds them faster", "The growers did not say that the app is slow.",
       "Ask the growers to print the table each morning and leave the phone at home", "That asks users to work around the design. The prices could also change during the day.",
       "Information from users shows how a program is really used. Sun, gloves and a conversation call for large type and few, large controls."),
    # ---------------------------------------------------------------- 1.2 Program function and purpose
    _q("purpose-vs-function", "easy", D, "A program reads a heart-rate sensor every second and vibrates a watch when the rate stays above 180. Which statement describes the purpose of the program, and not how it works?",
       "It warns runners when they may be pushing too hard",
       "It reads the sensor once every second while it is running", "That is part of how the program works.",
       "It compares each reading from the sensor with the number 180", "That is a step the program takes, not the reason it was made.",
       "It makes the watch vibrate after several high readings in a row", "That is what the program does, its output. The purpose is what the output is for.",
       "The purpose is the problem that the program was made to solve. The other statements tell how it does so."),
    _q("inputs-outputs-door", "easy", D, "A garage door opens when a button is pressed, unless a sensor reports that something is in the way. Then a light flashes. Which are the inputs to the program that controls it?",
       "The press of the button and the report from the sensor",
       "The movement of the door and the flashing of the light", "Those are outputs: what the program makes the device do.",
       "The press of the button and the flashing of the light", "The press is an input, but the light is an output.",
       "The report from the sensor and the movement of the door", "The report is an input, but the movement of the door is an output.",
       "Input is data sent to the program. Here a person sends one signal and a sensor sends the other."),
    _q("event-driven", "medium", D, "A drawing app has one block of code that runs when a finger touches the screen, one for when the finger moves and one for when it lifts. Which statement about the app is true?",
       "The order in which the blocks run depends on what the user does",
       "The blocks run one after another in the order in which they were written", "That describes a program that runs in sequence. Here each block waits for its event.",
       "Each block runs exactly once each time that the app is opened", "A block runs every time its event happens, which may be many times or never.",
       "The three blocks need no input, because the user never types anything", "Input does not have to be typed. Touches are input too.",
       "In an event-driven program, statements run when they are triggered by an event, such as a touch, and not in one fixed order."),
    _q("same-input-other-output", "medium", D, "Two people open the same music app and tap the same button, “Play something for me.” They hear different songs. What best explains this?",
       "The output also depends on data the app stored earlier about each person",
       "One of the two phones must have a logic error in its copy of the app", "Different results are what the app was made for here, not a sign of an error.",
       "A program's output never depends on its input, only on its own code", "Output usually depends on input, and here on stored data as well.",
       "The button sends no input to the program, so the result is unpredictable", "The tap is an input. The songs differ because the stored data does.",
       "Output is based on a program's input and on its state, such as the songs each person has played before."),
    _q("broad-detailed-description", "hard", D, "A program is described like this: “It asks for ten test scores, adds each one to a total, and divides the total by 10 to show the class average.” What would make this a broad description, one that says only what the program does?",
       "“It shows the average of ten test scores that the user enters.”",
       "“It has a loop that runs ten times, and then a line that divides.”", "That tells how the program is built and leaves out what it is for.",
       "“It uses the variables total and score and displays total / 10.”", "Names of variables are details of how the program works.",
       "“It adds each score to a running total and then divides by 10.”", "That is still how the program gets its answer, step by step.",
       "A program can be described broadly, by what it does, or in detail, by how its statements do it. The input and the result are enough for a broad description."),
    # ---------------------------------------------------------------- 1.3 Program design and development
    _q("investigate-first", "easy", D, "A student wants to write a program that helps the cafeteria waste less food. What should she do in the investigating part of the project?",
       "Ask the kitchen staff what is thrown away, when and why",
       "Choose the colors and the font for the program's first screen", "That is design work, and it can wait until the problem is understood.",
       "Test whether the finished program gives the right totals", "There is no program to test yet.",
       "Write the loop that adds up the pounds of food in the list", "That is writing code. She does not yet know which numbers matter.",
       "Investigating means finding out what the program has to do and what limits it must work within, through interviews, surveys or watching people."),
    _q("prototype-why", "easy", D, "Before writing any code, a team draws the app's five screens on paper and asks students to “tap” through them. What is the main benefit?",
       "Problems with the layout show up while they are still cheap to fix",
       "The paper screens prove that the finished code will have no errors", "Paper cannot show whether code works. It shows whether the plan makes sense to users.",
       "The team no longer needs to write down what the program must do", "The paper trial helps to refine the requirements. It does not replace them.",
       "The students who try the paper version will not need the real app", "The paper has no data and does nothing; it is only a trial of the design.",
       "A prototype lets a team try an idea and get feedback early, when a change means a new sketch and not new code."),
    _q("credit-borrowed-code", "easy", D, "Leo uses a sorting procedure from a public website in his project. The site allows this. What should he do?",
       "Say in the program's documentation where the procedure came from and who wrote it",
       "Change the names of all the variables, so that the procedure counts as his own work", "Renaming variables does not make the work his; it hides whose it is.",
       "Say nothing, because code on a public website belongs to nobody", "Being public does not mean having no author. The source should be named.",
       "Delete the comments with the author's name to make the program shorter", "Those comments are the acknowledgment. They do not slow the program or change what it does.",
       "Code written by others is acknowledged in the documentation, with its origin or its author's name, even when using it is allowed."),
    _q("iterate-return", "medium", D, "Users try the second version of an app and say that they cannot find the search button. The team goes back, redraws the screen, changes the code and tests again. What does this show?",
       "An iterative process, in which feedback can send a team back to an earlier phase",
       "A failed process, because a well-planned project never returns to its design", "Going back after feedback is a normal part of iterative development.",
       "An incremental process, because the search button is a small part of the program", "Incremental means adding tested pieces one at a time. Here an existing part is revised after feedback.",
       "Documentation, because the team now knows more about the program than before", "Documentation is the written description of the program. Nothing was written down here.",
       "Iterative development repeats design, building and testing, and uses what is learned to improve the program."),
    _q("requirement-check", "medium", D, "A program's specification says: “Search results appear within 2 seconds. Users can search by title or author.” Which version of the program meets the specification?",
       "It searches by title or by author and answers in 1 second, on a plain gray screen",
       "It searches by title, author and subject and answers in 5 seconds, with colorful pictures", "It takes longer than 2 seconds, so an extra kind of search does not save it.",
       "It searches by title only and answers in half a second, with a well-designed screen", "It is fast, but users cannot search by author.",
       "It searches by title or author in 1 second for books, and in 9 seconds for magazines", "The specification makes no exception for magazines.",
       "A specification defines the requirements. A program meets it when every requirement is met; looks count only if the specification mentions them."),
    _q("documentation-when", "medium", D, "Which practice makes a program easiest to correct a year later, by someone who did not write it?",
       "Writing down what each procedure does as soon as it is written",
       "Leaving notes only for the programmer who will be paid to fix it", "Nobody knows yet who that will be, and everyone who reads the code needs the notes.",
       "Writing all of the documentation on the last day of the project", "By then many reasons are forgotten. Documentation is best written throughout.",
       "Removing the comments before release, so that the program runs faster", "Comments have no effect on how a program runs.",
       "Documentation written during development records what each part does and why, and helps whoever maintains the program."),
    _q("survey-or-watch-hard", "hard", D, "In a survey, 90% of users say that a museum's app is “easy to use.” The app's records show that 40% of visitors who start the tour setup give up on the third screen. What should the developers do next?",
       "Watch some visitors use the third screen, to see where the trouble is",
       "Trust the survey and work on something else, since 90% are satisfied", "Those who gave up may not have answered the survey, and people often do not mention small troubles.",
       "Remove the tour from the app, because visitors do not want a tour", "They did start the setup, so they probably want it. The screen may be the problem.",
       "Send the same survey again, until fewer than 90% say it is easy", "Repeating the same question would not show what is wrong with the screen.",
       "Surveys tell what people say, and records tell what they do. Direct observation can show why so many stop at that screen."),
    # ---------------------------------------------------------------- 1.4 Identifying and correcting errors
    _q("test-extremes", "medium", D, "A program should accept a temperature from −40 to 120, both included, and reject any other number. Which set of test values checks the limits best?",
       "−41, −40, 120 and 121",
       "0, 20, 70 and 100", "All four are well inside the range, so they never touch the limits.",
       "−40, 0, 60 and 120", "The two limits are tested, but no value just beyond them is.",
       "−1,000, −500, 500 and 1,000", "These are far outside. A program that wrongly accepts 121 would pass.",
       "Good tests use values at the smallest and largest inputs that are allowed and just beyond them, where mistakes with < and ≤ show."),
    _q("tests-passed-meaning", "hard", D, "A program passes all 25 tests that its author wrote. What can the author conclude?",
       "The program gives the expected results for those 25 inputs",
       "The program has no errors that a user could ever run into", "Tests show only what happens for the inputs that were tried.",
       "The program is as fast as any program for the task can be", "The tests checked results, not speed.",
       "The program needs no documentation, since it has been proved", "Tests are not a proof, and readers of the code need the documentation in any case.",
       "Passing tests raises confidence, but other inputs can still go wrong. That is why test values are chosen with care."),
    _q("extra-output-debug", "easy", D, "A program should display 24 but displays 0. The programmer adds a line that displays the variable total after each pass of the loop. What is this line for?",
       "To show the pass on which total first has a wrong value",
       "To correct the value of total on each pass of the loop", "Displaying a value does not change it.",
       "To make the loop run one more time than it did before", "A line inside the loop does not change how often the loop runs.",
       "To tell the users of the finished program what total means", "It is there for the programmer, and will be taken out when the error is found.",
       "Extra output statements are a way to find an error: they show how the values change while the program runs."),
]

B, DA = "csp_binary", "csp_data"

_DATA = [
    # ---------------------------------------------------------------- 2.1 Binary numbers
    _q("same-bits-meaning", "easy", B, "A program reads the bits 01000001 from a file and shows the letter A. Another program reads the same bits and shows the number 65. What does this show?",
       "The same bits can stand for different things, depending on how a program uses them",
       "One of the two programs must have an error, since a pattern of bits has only one meaning", "Neither is wrong. Bits have no meaning until a program treats them as a number, a letter or a color.",
       "The file changed between the two readings, because bits do not keep their values", "Reading a file does not change its bits. Both programs saw the same pattern.",
       "Letters take up more bits than numbers, so the second program left some bits out", "Both used the same 8 bits. The difference is in how the bits are interpreted.",
       "A sequence of bits can represent different types of data in different contexts: 01000001 is 65 as a number, and 65 is the code for A."),
    _q("sampling-rate", "medium", B, "A sensor records the temperature of an oven once a minute. The oven's heat jumped for 20 seconds, but the record does not show it. What is the best explanation?",
       "What happens between two samples is not stored",
       "The sensor used too few bits for each number", "More bits would make each reading more exact, but they would not add readings.",
       "Analog data cannot be stored on a computer at all", "It can be approximated with samples, as this record does.",
       "The record was compressed, and some of it was lost", "Nothing says that the data was compressed. The jump was never measured.",
       "Sampling measures an analog signal at regular intervals. A change that begins and ends between two samples leaves no trace."),
    _q("order-binary", "medium", B, "Which list puts the binary numbers 1011, 111, 1101 and 1000 in order from least to greatest?",
       "111, 1000, 1011, 1101",
       "1000, 111, 1011, 1101", "111 is 7, and 1000 is 8.",
       "1000, 1011, 1101, 111", "111 has only three digits. Its value is 7, the smallest of the four.",
       "111, 1000, 1101, 1011", "1101 is 13, and 1011 is 11.",
       "In decimal, 111 is 7, 1000 is 8, 1011 is 11 and 1101 is 13. With no zeros in front, a binary number with fewer digits is always smaller."),
    # ---------------------------------------------------------------- 2.2 Data compression
    _q("compress-xray", "easy", B, "A hospital wants to store X-ray images in less space. A doctor must be able to see every detail that the machine recorded. What should the hospital use?",
       "Lossless compression, because the original can be rebuilt exactly",
       "Lossy compression, because it usually makes files smallest", "It does, but it throws data away for good, and a doctor may need that detail.",
       "Lossy compression, because the images can be restored later", "What lossy compression removes cannot be brought back.",
       "No compression, because every kind loses some of the data", "Lossless compression loses nothing.",
       "When it matters most to be able to rebuild the original, lossless compression is the usual choice."),
    _q("compress-live-video", "easy", B, "A reporter must send live video over a very slow connection. Viewers only need to follow what is happening. Which choice fits best?",
       "Lossy compression, because fewer bits have to be sent each second",
       "Lossless compression, because viewers need an exact copy of every frame", "The viewers only need to follow the event, and exact frames would be too many bits for this connection.",
       "No compression, because compressed video cannot be watched live", "Live video is compressed all the time; the receiver's program rebuilds a picture from it.",
       "Encryption, because a scrambled video always takes up less space", "Encryption hides data from others. It is not a way to make it smaller.",
       "When the size or the sending time matters most and a close approximation is good enough, lossy compression is the usual choice."),
    _q("compress-which-shrinks", "medium", B, "The same lossless method is applied to two files of equal size. File 1 is a drawing with large areas of a single color. File 2 is a photo of gravel in which nearly every dot differs from the next. What is most likely?",
       "File 1 becomes much smaller than File 2, because it has more repetition",
       "File 2 becomes much smaller than File 1, because it holds more detail", "Detail that never repeats is hard to describe with fewer bits.",
       "Both become the same size, because they had the same size to begin with", "How far a file shrinks depends on its content and on the method, not only on its size.",
       "Neither changes size, because a lossless method keeps all of the data", "A lossless method keeps all of the information and can still use fewer bits.",
       "The reduction depends on the redundancy in the data and on the method. Large areas of one color are redundant; gravel is not."),
    _q("compress-round-trip", "medium", B, "Nora compresses a file and then expands it again. The new file is not the same as the one she started with. Which statement must be true?",
       "The method that she used was lossy",
       "The method that she used was lossless", "A lossless method would have given back exactly the original.",
       "The file must have been a text document", "Text is usually compressed without loss, because every character matters.",
       "The compressed file was bigger than the original", "Nothing is said about size. The change in the data is what tells the methods apart.",
       "Lossless compression guarantees that the original comes back exactly. If it does not, some data was discarded."),
    _q("compress-table", "hard", B, "A museum tried three methods on the same recording. The table shows the size after compression and whether the original could be rebuilt exactly. The museum keeps one master copy, and sends a small copy to visitors' phones. Which choice is best?",
       "Method R for the master copy and method S for the phones",
       "Method S for the master copy and method R for the phones", "S is smallest but loses data, so it cannot serve as the master. The phones do not need an exact copy.",
       "Method Q for the master copy and method R for the phones", "Q and R both rebuild the original, and R needs less space, so R is the better master. S would send faster than R.",
       "Method S for both, because it gives the smallest file", "Then no exact copy of the recording would be left.",
       "The master must be rebuilt exactly, and of the two methods that allow this R gives the smaller file. For the phones a small size matters more, so S fits.",
       source=table("One recording of 60 MB, compressed three ways", ["Method", "Size", "Exact"], [["Q", "41 MB", "yes"], ["R", "33 MB", "yes"], ["S", "6 MB", "no"]])),
    _q("compress-fewer-bits-info", "hard", B, "A text file of 9,000 bytes is compressed to 3,000 bytes with a lossless method. Which statement about the two files is true?",
       "They hold the same information, though one uses a third of the bits",
       "The small file holds a third of the information in the large one", "All of the text can be rebuilt from the small file, so no information is missing.",
       "The small file can be opened only if the large one is kept next to it", "The small file is enough to rebuild the large one. That is the point of the method.",
       "The large file must have had errors, which the method has removed", "The method removes redundancy, not errors. The text comes back unchanged.",
       "Fewer bits do not have to mean less information. A lossless method describes repeated parts more briefly."),
    # ---------------------------------------------------------------- 2.3 Extracting information from data
    _q("metadata-answers", "easy", DA, "A phone stores the date, time and location of every photo, but not what the photo shows. Which question can be answered from this metadata alone?",
       "In which month did the owner take the most photos?",
       "In how many of the photos is someone smiling?", "That needs the pictures themselves, or a program that studies them.",
       "Which of the photos is the most beautiful one?", "Neither the metadata nor the picture settles a matter of taste.",
       "Who is standing next to the owner in the last photo?", "The people in a photo are part of the picture, not of the date, time or place.",
       "Metadata is data about data. Dates can be counted by month without opening a single photo."),
    _q("metadata-change", "medium", DA, "Sam deletes the location from the metadata of a photo before he sends it. What happens to the picture?",
       "It stays exactly the same, because metadata is not part of the image",
       "It loses some sharpness, because part of the file has been removed", "The dots of the image are stored apart from the location.",
       "It can no longer be opened, because the file is incomplete", "A program can show the image without knowing where it was taken.",
       "It shows a blank area where the background gave away the place", "The program removes a line of data. It does not change what the picture shows.",
       "Changing or deleting metadata does not change the primary data. People may still recognize the place from the picture itself."),
    _q("correlation-cause", "medium", DA, "In a city's data, the days with the most umbrella sales are also the days with the most late buses. Which conclusion does the data support?",
       "The two go together, but the data alone does not show why",
       "Selling umbrellas makes the buses late, so sales should be limited", "Two things that rise together need not cause each other. Rain could cause both.",
       "Late buses make people buy umbrellas while they wait at the stop", "That is possible, but the data shows only that the two happen on the same days.",
       "The data must be wrong, because umbrellas have nothing to do with buses", "Two variables can be correlated through a third, such as rain.",
       "A correlation does not by itself show a cause. More research is needed, for example on the weather on those days."),
    _q("more-data-bias", "medium", DA, "A town asks about its parks through an online form. Only 3% of the answers come from people over 70, who are 20% of the residents. The town leaves the form open for another month to collect more answers. What is the most likely result?",
       "More answers with the same gap, because the way of asking has not changed",
       "A fair picture of all residents, because more data removes any bias", "More data from the same source keeps the same bias.",
       "Fewer answers in all, because a form can be filled in only once", "The form is still open to everyone who has not answered yet.",
       "Only answers from people over 70, because the others have finished", "Nothing about the longer time makes older residents more likely to answer online.",
       "The bias comes from the way the data is collected. Asking in other ways, such as by mail or in the parks, would reach the people who are missing."),
    _q("open-field", "easy", DA, "Visitors to a website type their home state into an empty box. The data holds “Texas,” “TX,” “texas” and “Tx.” What should be done before the visitors from each state are counted?",
       "Give every entry for the same state one spelling",
       "Delete all the entries that are not spelled out", "Those visitors would then be missing from the count.",
       "Sort the entries by the time at which they were typed", "Sorting by time leaves the four spellings as they are.",
       "Count each spelling as a state of its own", "Then Texas would appear four times, each time with too few visitors.",
       "Data from an open field is seldom uniform. Cleaning makes it uniform without changing what it means."),
    _q("combine-sources", "hard", DA, "A school wants to know whether students who live farther away are late more often. The office has a file of late arrivals by student number. The bus company has a file with the distance from each student's home to the school, by student number. What does the school need to do?",
       "Match the two files by student number, and then compare",
       "Use only the late arrivals, since they show who came late", "They do not show how far away the students live.",
       "Use only the distances, since they show who lives far away", "They do not show who came late.",
       "Add the number of rows in one file to the number of rows in the other", "The total number of rows says nothing about distance and lateness together.",
       "Often one source does not hold all of the data that a question needs. Here the student number links a distance to each late arrival."),
    _q("what-table-can-show", "hard", DA, "A library's system stores one row for each loan, with the three kinds of data in the table. The member's name and age are not stored. Which question can a program answer with this data?",
       "On which day of the week are the most cookbooks borrowed?",
       "Do teenagers borrow more books than adults do?", "Ages are not stored, so members cannot be grouped by age.",
       "How many of the borrowed books were read to the end?", "A loan shows that a book was taken home, not that it was read.",
       "Which members have not borrowed anything this year?", "Rows exist only for loans, and the names of the members are not stored.",
       "The title or subject and the date are both stored, so loans can be grouped by day of the week and by subject and then counted.",
       source=table("Some rows of the loan data", ["Date", "Subject", "Days kept"], [["March 3", "Cooking", 12], ["March 3", "Travel", 21], ["March 4", "Cooking", 7]])),
    # ---------------------------------------------------------------- 2.4 Using programs with data
    _q("steps-for-question", "medium", DA, "A spreadsheet holds the name, grade and number of books read for 600 students. A teacher wants the average number of books read by ninth graders. What should a program do?",
       "Keep the rows for grade 9, add up the books, and divide by the number of rows kept",
       "Add up the books in all of the rows, and divide by the number of ninth graders", "The books of the other grades would be counted too.",
       "Sort the rows by the number of books, and display the middle row of the sheet", "That row belongs to all 600 students, and the middle value is not the average.",
       "Keep the rows for grade 9, add up the books, and divide the total by 600", "The total of the ninth graders must be divided by the number of ninth graders.",
       "Filtering keeps the rows that the question is about. Then combining them, by adding and dividing, gives the average."),
    _q("transform-or-filter", "easy", DA, "A program goes through a list of 200 race times in seconds and makes a new list with each time in minutes. How many numbers are in the new list, and what kind of process is it?",
       "200 numbers; each element is transformed",
       "200 numbers; the list is filtered", "Filtering drops the elements that fail a test. Here every element is kept and changed.",
       "Fewer than 200; each element is transformed", "Changing seconds into minutes does not remove any element.",
       "Fewer than 200; the list is filtered", "No time is left out, so the length stays the same.",
       "Transforming does the same thing to every element, so 200 times in seconds become 200 times in minutes."),
    _q("cluster-classify", "hard", DA, "A program reads 5,000 reviews of a park. It puts reviews with similar words into groups, without being told what the groups should be. The largest group is full of the words “dark,” “lamp” and “night.” What has the program helped the park to do?",
       "Find a pattern that nobody had asked about",
       "Prove that the park is dangerous at night", "The words show what visitors write about. They do not prove what causes it or how dangerous it is.",
       "Repair the lamps that visitors complain about", "The program found a topic. People still have to look at the park and act.",
       "Remove the reviews that were written at night", "The program grouped the reviews; it deleted none.",
       "Clustering puts similar items together. The groups can reveal a pattern, here worries about lighting, that a person might miss in 5,000 texts."),
]

L, A = "csp_lists", "csp_algorithms"

_CODE = [
    # ---------------------------------------------------------------- 3.2 Data abstraction
    _q("list-or-variables", "easy", L, "A program stores the scores of 30 players in one list named scores, not in 30 variables score1 to score30. What does the list make easier?",
       "Doing the same thing to every score with one loop",
       "Storing a player's name together with the score", "A list of scores holds only the scores. The names would need a place of their own.",
       "Keeping a score from ever being changed by mistake", "An element of a list can be changed, just as a variable can.",
       "Giving every single score a meaningful name", "In the list a score is reached by its position; it has no name of its own.",
       "A list treats many related values as one. A loop can go through it, whether it holds 30 scores or 3,000."),
    _q("list-more-players", "medium", L, "The program displays the highest of the numbers in a list. Next season there will be 45 players in place of 30. What has to change?",
       "Only the values that are put into the list",
       "The loop, which must be told to run 45 times", "FOR EACH visits every element, however many there are.",
       "The IF, which must be repeated for each new player", "The one IF is run again for each element.",
       "The name best, which needs one variable for each player", "best holds the highest score so far. One variable is enough for any number of players.",
       "The program never mentions the number of players. Because the scores are one list, the same code works for a list of any length.",
       source=listing("best ← scores[1]", *block("FOR EACH s IN scores", *block("IF(s > best)", "best ← s")), "DISPLAY(best)")),
    _q("abstraction-seats", "medium", L, "A theater's program keeps the names of ticket holders in a list named seats, where seats[12] is the person in seat 12. Which statement best explains how this data abstraction manages complexity?",
       "Code can use the whole seating plan by one name, without a separate variable for each seat",
       "The list sorts the ticket holders by itself, so no other code has to do that", "A list keeps the order that it is given. Sorting needs a procedure.",
       "The list takes up no memory, so the program can hold any number of names", "Every element is stored and uses memory.",
       "The list stops the program from running if a name is spelled wrong", "A list accepts any string. It cannot know how a name is spelled.",
       "Giving a collection one name hides how the values are stored. The rest of the program is shorter and easier to change."),
    _q("list-index-error", "easy", L, "A list named colors has 4 elements. What happens when a program runs DISPLAY(colors[5])?",
       "An error message is produced, and the program ends",
       "The last element is displayed a second time", "Index 5 does not stand for the last element, which is at index 4.",
       "Nothing is displayed, and the next line runs", "The program does not go on after an index that is out of range.",
       "The number 0 is displayed in place of a color", "No value is made up for an element that does not exist.",
       "In the exam's language an index must be from 1 to the length of the list. Any other index is an error that ends the program."),
    _q("copy-of-list", "hard", L, "What does the program display?",
       "[5, 8, 2] [5, 8, 2, 9]",
       "[5, 8, 2, 9] [5, 8, 2, 9]", "The second line copies the list. Adding to the copy does not change the original.",
       "[5, 8, 2] [5, 8, 2]", "APPEND adds 9 to the end of backup.",
       "[5, 8, 2, 9] [5, 8, 2]", "The APPEND changes backup, not scores.",
       "On the exam, bList ← aList stores a copy of the list. After that, a change to one list leaves the other as it was.",
       source=listing("scores ← [5, 8, 2]", "backup ← scores", "APPEND(backup, 9)", "DISPLAY(scores)", "DISPLAY(backup)")),
    # ---------------------------------------------------------------- 3.13 Developing procedures
    _q("procedure-from-copies", "medium", L, "Lines like these appear in 12 places in a program, each with other numbers. Which procedure can replace them all?",
       "PROCEDURE showTip(bill, rate) that displays bill * rate / 100",
       "PROCEDURE showTip() that displays 40 * 15 / 100", "It would display the same tip in all 12 places.",
       "PROCEDURE showTip(bill) that displays bill * 15 / 100", "The rate changes too: 18 in the second line and 20 in the third.",
       "PROCEDURE showTip(rate) that displays 40 * rate / 100", "The bill changes from line to line, so it has to be a parameter as well.",
       "Whatever differs from one copy to the next becomes a parameter. Here both the bill and the rate differ.",
       source=listing("DISPLAY(40 * 15 / 100)", "DISPLAY(62 * 18 / 100)", "DISPLAY(25 * 20 / 100)")),
    _q("change-inside-procedure", "medium", L, "Many programs call a procedure findShortest(stops), which returns the shortest route. Its author rewrites the inside to make it faster. When do the programs that call it have to be changed?",
       "Only if the procedure's name, its parameters or its result change",
       "Every time that any line inside the procedure is changed", "The callers never see those lines. They depend only on what the procedure does.",
       "Whenever the new version uses more variables than the old one", "Variables inside the procedure do not matter to the code that calls it.",
       "Always, because a faster procedure returns its result earlier", "The call waits for the result, however long that takes.",
       "Procedural abstraction means that a procedure is used by what it does. Its inside can change as long as what it does stays the same."),
    _q("parameter-generalizes", "easy", L, "The procedure drawSquare() always draws a square with sides of 50. Ana changes it to drawSquare(size). What does the change make possible?",
       "Drawing squares of different sizes with the same procedure",
       "Drawing the square without calling the procedure at all", "A procedure runs only when it is called.",
       "Drawing the same square in much less time than before", "A parameter does not make a procedure faster.",
       "Drawing circles and triangles with the same procedure", "The parameter sets the size. The procedure still draws a square.",
       "A parameter lets one procedure work with a range of values, so its code does not have to be copied for each of them."),
    _q("split-into-procedures", "easy", L, "A 600-line quiz program is divided into the procedures loadQuestions, askQuestion, checkAnswer and showScore. What is a benefit of this?",
       "Each part can be written, tested and corrected by itself",
       "The program no longer needs any variables or any loops", "The procedures still use variables and loops inside them.",
       "Each of the four procedures will run at the same time", "A call runs one procedure and then goes back. Dividing a program is not parallel computing.",
       "The program can no longer contain any logic errors", "Procedures make errors easier to find; they do not prevent them.",
       "Dividing a program into separate subprograms is modularity. Each solves a smaller problem and can be checked alone."),
    _q("return-or-display", "hard", L, "The program should display how much two orders cost together, but it stops with an error at the last line. Why?",
       "cost displays its result but does not return it, so there is nothing to add",
       "cost is called twice, and a procedure can be called only once in a line", "A procedure can be called as often as needed, also twice in one line.",
       "cost has two parameters, and a procedure can have only one", "A procedure can have any number of parameters.",
       "The arguments are numbers, and arguments must be names of variables", "An argument can be any value or expression.",
       "DISPLAY shows a value on the screen. Only RETURN hands a value back to the line with the call. With RETURN(price * number) the sum would work.",
       source=listing(*block("PROCEDURE cost(price, number)", "DISPLAY(price * number)"), "DISPLAY(cost(4, 3) + cost(5, 2))")),
    _q("procedure-reuse-hard", "hard", L, "Which of these is the best reason to write isPrime(n) as a procedure that returns true or false, and not as code that displays “prime” or “not prime”?",
       "Other parts of the program can use the answer, for example in an IF",
       "The procedure can then give two answers for the same number n", "For one n the answer is the same each time, displayed or returned.",
       "The procedure will then also work when n is a string of letters", "Returning a value does not change what kinds of n make sense.",
       "The user of the program will then see the answer sooner", "The user sees nothing until some code displays the returned value.",
       "A returned value can be stored, tested and combined. A procedure that only displays can do one job; one that returns can be reused in many."),
    # ---------------------------------------------------------------- 3.14 Libraries
    _q("api-read", "easy", L, "Part of the documentation of a library is shown. Which call follows it?",
       "distance(41.8, −87.6, 40.7, −74.0)",
       "distance(\"Chicago\", \"New York\")", "The documentation asks for four numbers, not for two names.",
       "distance(41.8, −87.6)", "That gives only one place. The procedure needs two places, so four numbers.",
       "distance(41.8, −87.6, 40.7, −74.0, \"miles\")", "There is no fifth argument, and the result is always in kilometers.",
       "An API tells which arguments a procedure expects, in which order, and what it returns.",
       source=text("From the documentation of a library", "distance(lat1, long1, lat2, long2)\n\nReturns the distance in kilometers between two places. All four arguments are numbers, in degrees. lat1 and long1 are the latitude and longitude of the first place, lat2 and long2 of the second.", "Written for this practice set")),
    _q("api-unit", "medium", L, "A programmer wants to display the distance between two places in miles. One kilometer is about 0.62 mile. a, b, c and d hold the four numbers that the procedure needs. Which line should she write?",
       "DISPLAY(distance(a, b, c, d) * 0.62)",
       "DISPLAY(distance(a, b, c, d))", "The procedure returns kilometers, so this shows the wrong unit.",
       "DISPLAY(distance(a * 0.62, b * 0.62, c * 0.62, d * 0.62))", "The arguments are degrees. Changing them moves the places.",
       "DISPLAY(distance(a, b, c, d) / 0.62)", "A distance is fewer miles than kilometers, so the number must get smaller.",
       "The documentation says that the result is in kilometers. Multiplying the returned value by 0.62 changes it into miles.",
       source=text("From the documentation of a library", "distance(lat1, long1, lat2, long2)\n\nReturns the distance in kilometers between two places. All four arguments are numbers, in degrees. lat1 and long1 are the latitude and longitude of the first place, lat2 and long2 of the second.", "Written for this practice set")),
    _q("library-why", "easy", L, "A student needs to draw bar charts in her program. She finds a well-known library that does this. What is the best reason to use it?",
       "Its procedures are already written and tested",
       "Its procedures can be used without reading how to call them", "The documentation is needed to know the names, the arguments and the results.",
       "Its author no longer has to be named in her program", "Code from other sources is acknowledged, also when it comes from a library.",
       "Its code will find the errors in the rest of her program", "The library draws charts. It does not check her code.",
       "Libraries make it simpler to write complex programs: work that was done and tested once can be used again."),
    _q("library-choose", "medium", L, "A programmer needs a procedure that tells whether an email address is in a list of 2 million addresses, which is kept in alphabetical order. The documentation of a library describes four procedures. Which one fits best?",
       "findSorted(list, item): returns true if item is in the list. The list must be sorted. Checks at most about 21 items.",
       "find(list, item): returns true if item is in the list. The list may be in any order. Checks up to every item.", "It would work, but it may check 2 million addresses. The list is sorted, so the faster one can be used.",
       "sort(list): returns a list with the same items in alphabetical order. Takes a few seconds for a million items.", "The list is already sorted, and sorting does not tell whether an address is there.",
       "count(list): returns the number of items in the list. Takes the same time for a list of any length.", "That gives 2 million, whether or not the address is in the list.",
       "Documentation tells what a procedure does and what it needs. The list is sorted, so the search that halves it each time can be used: 2^21 is a little more than 2 million."),
    _q("library-hidden-detail", "hard", L, "A team uses shuffle(list) from a library. A new version of the library appears. Its documentation says that shuffle now returns a new list and leaves the old one unchanged; before, it changed the list that it was given. What must the team do?",
       "Store the returned list wherever the program needs the new order",
       "Nothing, because the inside of a library procedure never matters", "The inside does not matter, but here what the procedure does has changed.",
       "Read the library's code, because the documentation cannot be trusted", "The documentation says exactly what changed. That is what it is for.",
       "Write the program again without any library procedures at all", "One line at each call is enough. The rest of the library still saves work.",
       "Callers rely on what a procedure does, as its documentation describes it. A call that only says shuffle(list) would now have no effect."),
    # ---------------------------------------------------------------- 3.11 Binary search
    _q("binary-needs-sorted", "easy", A, "A program must find a name in a list of 5,000 names. In which case can it use a binary search?",
       "When the names are in alphabetical order",
       "When the names are all of the same length", "The length does not matter. The order does.",
       "When the list holds an odd number of names", "A binary search works for any number of items.",
       "When the name is near the start of the list", "That would help a linear search. A binary search starts in the middle.",
       "After a look at the middle name, a binary search drops half of the list. That is safe only if the list is sorted."),
    _q("binary-search-unsorted", "hard", A, "A binary search for 8 is run on the list [3, 8, 5, 12, 9, 15, 20], which is not sorted. The search first looks at the middle element. What happens?",
       "12 is too large, so the search goes on among 3, 8 and 5 and finds 8 there",
       "The search cannot start, because the program checks the order of the list first", "A binary search does not check the order. It just assumes that the list is sorted.",
       "The search looks at all seven elements, because the list is not sorted", "It still halves the list at each look, whether or not that is safe.",
       "The search never ends, because it cannot decide which half to keep", "It compares 8 with the middle element, as always, and drops one half.",
       "The middle element is 12, so the right half is dropped. The middle of [3, 8, 5] is 8. This time it works by luck: a search for 9 would drop the half that holds it."),
    # ---------------------------------------------------------------- 3.16 Simulations
    _q("sim-why", "easy", A, "Engineers want to know how a bridge would behave in a wind that comes once in 100 years. Why is a simulation a good choice?",
       "Waiting for such a wind, or making one, is not practical",
       "A simulation gives exactly the same result as the real wind", "A simulation is a simplified model. Its results are estimates.",
       "A simulation does not need any data about the bridge", "It needs the size, weight and materials of the bridge to say anything about it.",
       "A bridge that has been simulated needs no more inspections", "Real bridges wear in ways that a model may leave out.",
       "Simulations are most useful when real events are too rare, too slow, too costly or too dangerous to try out."),
    _q("sim-left-out", "easy", A, "A program simulates how long shoppers wait at 5 checkout lines. It treats every shopper as buying 12 items. Which real detail does the simulation leave out?",
       "Some shoppers buy far more than others",
       "Shoppers have to wait when a line is busy", "The waiting is exactly what the program works out.",
       "The store has several checkout lines", "The program includes 5 lines.",
       "Every shopper has items to pay for", "The program gives each shopper 12 items.",
       "A simulation simplifies. Here everyone is average, so the long waits behind a very full cart do not show up."),
    _q("sim-random-role", "medium", A, "A program simulates a bus stop. For each minute it uses RANDOM(1, 10) and lets a rider arrive when the result is 1, 2 or 3. What is the random number for?",
       "To imitate the way that real riders arrive at uneven times",
       "To make the program give the same result on every run", "Random values usually make each run a little different.",
       "To make sure that exactly 3 riders arrive every 10 minutes", "3 of 10 is only the average. Some stretches of 10 minutes will have more, some fewer.",
       "To find out how many riders arrive at the real bus stop", "That has to be counted at the real stop. The program uses the number that was found.",
       "Random numbers stand for the variety of the real world. A rider arrives in about 30% of the minutes, but nobody knows in which."),
    _q("sim-more-runs", "medium", A, "A student simulates 10 days at a lemonade stand and gets an average of 31 cups a day. A second run of the same program gives 24. What should she do to get a better estimate?",
       "Simulate many more days and use the average of all of them",
       "Use the 31, because the first run is always the most exact", "Neither run is better than the other. Both depend on chance.",
       "Take the random numbers out, so that all runs agree", "The runs would agree, but the stand would no longer have good and bad days, as real stands do.",
       "Look for the error that makes the program give two answers", "A program with random values can give a different result each time it runs.",
       "Each run with random values may differ. Over many days, high and low results balance, and the average settles down."),
    _q("sim-bias", "hard", A, "A simulation of a town's traffic was built from counts made on weekdays in July. It predicts that closing Main Street would cause only short delays. Which is the best reason to doubt this for the school year?",
       "The counts leave out school traffic, so the model does too",
       "A simulation can never say anything about a real street", "A simulation can be very useful if it is built from data that fits the question.",
       "The program used random numbers for the arrival of cars", "Random arrivals make the model more like a real street, not less.",
       "Main Street was not closed on the days of the counts", "Of course not. Finding out what a closure would do is why the model was made.",
       "A simulation carries the bias of the choices behind it. In July there are no school buses, so September is not represented."),
    _q("sim-compare-models", "hard", A, "Model 1 of a flu outbreak assumes that every person meets 10 others a day. Model 2 gives students, drivers and people who stay at home different numbers. Which statement compares the two best?",
       "Model 2 is closer to real life, but it needs more data and more computing",
       "Model 1 is closer to real life, because it treats everyone in the same fair way", "Treating people alike is simple, but real people meet very different numbers of others.",
       "Model 2 will be exactly right, because no detail of real life is left out", "Every model leaves things out, such as weather or holidays.",
       "The two models must give the same result, because the disease is the same", "The result depends on what the model assumes about people, too.",
       "Leaving details out makes a model simple and fast. Adding details can make it more realistic, at the price of more data and time."),
    _q("sim-read-code", "medium", A, "The program simulates a game that is played 1,000 times. What does it display?",
       "About how many of the 1,000 games are won, if the chance of winning is 25%",
       "About how many games it takes until one of them is won", "The loop does not stop at the first win. It always runs 1,000 times.",
       "Exactly 250, because 1 of the 4 possible values wins", "250 is what to expect on average. Each run gives a number near it.",
       "The chance of winning one game, as a number from 0 to 1", "wins is a count. Dividing it by 1,000 would give an estimate of the chance.",
       "RANDOM(1, 4) = 1 is true for 1 of 4 equally likely values. The program counts how often that happens in 1,000 games.",
       source=listing("wins ← 0", *block("REPEAT 1000 TIMES", *block("IF(RANDOM(1, 4) = 1)", "wins ← wins + 1")), "DISPLAY(wins)")),
    _q("sim-hypothesis", "medium", A, "A biologist changes one number in a simulation of a forest, the share of trees that are cut each year, and runs it again. The owls disappear sooner. What has the simulation given her?",
       "An idea that is worth checking in real forests",
       "Proof that cutting trees made owls disappear", "The result holds in the model. Whether it holds in the forest has to be checked there.",
       "Data about where the owls of the forest live today", "The model makes up its own forest. It does not collect data from the real one.",
       "Nothing, because she changed a number herself", "Changing one value and watching the result is how simulations are used.",
       "Simulations help to form and refine hypotheses without waiting for real years to pass."),
    # ---------------------------------------------------------------- 3.17 Algorithmic efficiency
    _q("problem-or-instance", "easy", A, "Sorting any list of numbers is a problem. Which of these is an instance of that problem?",
       "Sorting the list [9, 2, 7, 4]",
       "Finding the largest number in a list", "That is a different problem.",
       "An algorithm that sorts a list", "An algorithm is a way to solve the problem, not an instance of it.",
       "The time that it takes to sort a list", "That is a measure of an algorithm's efficiency.",
       "A problem is the general task. An instance adds the specific input, here one certain list."),
    _q("heuristic-when", "medium", A, "A delivery company must choose the order of 40 stops each morning. Checking every order would take longer than the age of Earth. The company uses a quick rule that usually gives a route close to the shortest. Why is this a sensible choice?",
       "A good route now is more useful than the best route too late",
       "The quick rule always finds the shortest of all the routes", "A heuristic does not promise the best answer. It gives one that is usually good.",
       "The problem has no best route, so any other route is equally good", "One order of the stops is shortest. It just takes too long to find.",
       "A faster computer could check every order in a few minutes", "Even a computer a million times faster would not come close.",
       "When finding the best answer takes unreasonable time, a heuristic gives an answer that is good enough in time to be used."),
    _q("two-correct-algorithms", "medium", A, "Two programs both sort a list correctly. For 1,000 names the first needs 1 second and the second needs 2. For 10,000 names the first needs 100 seconds and the second needs 25. Which statement is true?",
       "Both are correct, but the second grows more slowly and suits long lists better",
       "The first is better for every list, because it was faster on the short one", "For 10,000 names it is four times as slow as the second.",
       "One of them must be wrong, because two correct programs take the same time", "Two correct algorithms for the same problem can differ in efficiency.",
       "Both take an unreasonable time, because the times get longer with the list", "Every sort takes longer for a longer list. Unreasonable means exponential growth or worse.",
       "Ten times as many names make the first program 100 times slower, and the second only about 13 times slower."),
    _q("decision-or-optimization", "hard", A, "Which pair names a decision problem first and an optimization problem second, about the same set of flights?",
       "Can I fly from Boston to Denver for less than $200? Which flight from Boston to Denver is cheapest?",
       "Which flight from Boston to Denver is cheapest? Can I fly from Boston to Denver for less than $200?", "The order is reversed: the first asks for the best answer, the second for yes or no.",
       "Is there a flight from Boston to Denver on Monday? Is there a flight from Boston to Denver on Tuesday?", "Both can be answered with yes or no, so both are decision problems.",
       "Which flight to Denver is shortest? Which flight to Denver has the fewest stops?", "Both ask for the best of many flights, so both are optimization problems.",
       "A decision problem has a yes-or-no answer. An optimization problem asks for the best of many possible answers."),
    # ---------------------------------------------------------------- 3.18 Undecidable problems
    _q("undecidable-meaning", "easy", A, "What does it mean to say that a problem is undecidable?",
       "No algorithm can give a correct yes-or-no answer for every input",
       "No computer today is fast enough to solve it for a large input", "Slow is not the same as undecidable. A faster computer would not help here.",
       "Nobody has tried yet to write an algorithm that solves it", "It has been proved that no such algorithm can exist, however long people try.",
       "Two people may disagree about what the right answer is", "Each case has a right answer. No single method can find it in all cases.",
       "Undecidable is a statement about all possible algorithms: none is always able to give the correct yes or no."),
    _q("undecidable-some-instances", "medium", A, "A certain undecidable problem asks something about computer programs. For one very short program, a student works out the correct answer. Does this show that the problem is decidable after all?",
       "No, because some instances can be solved even if no method solves them all",
       "Yes, because one correct answer is enough to make a problem decidable", "A decidable problem needs one algorithm that is right for every input.",
       "Yes, because the same steps will work for every other program too", "Nothing suggests that. For an undecidable problem no set of steps works for every input.",
       "No, because the student's answer to an undecidable problem is certain to be wrong", "The answer for that program can well be right. Single cases may be easy.",
       "An undecidable problem may have instances with an algorithmic solution. What cannot exist is one algorithm for all of them."),
    _q("decidable-example", "easy", A, "“Is this whole number divisible by 7?” is a decidable problem. Why?",
       "One algorithm gives the right yes or no for every whole number",
       "The answer is yes for some numbers and no for others", "That is true of many yes-or-no problems, also of undecidable ones.",
       "The numbers that people use in daily life are never very large ones", "The algorithm has to work for all whole numbers, large ones too, and it does.",
       "Anyone can work out the answer without using a computer", "It does not matter who does the work. What counts is that a method exists for every input.",
       "Check whether n MOD 7 equals 0. That method ends with the correct answer whatever whole number it is given."),
    _q("undecidable-vs-slow", "medium", A, "Problem 1 can be solved exactly, but for 60 items the only known methods would take centuries. For Problem 2 it has been proved that no method is right for all inputs. Which statement is true?",
       "Problem 1 takes unreasonable time, and Problem 2 is undecidable",
       "Problem 1 is undecidable, and Problem 2 takes unreasonable time", "The words are the wrong way around. A method exists for Problem 1, though it is far too slow.",
       "Both are undecidable, since nobody can finish either of them", "A method for Problem 1 exists and would finish in the end. That makes it slow, not undecidable.",
       "Both take unreasonable time, so faster computers will solve both", "More speed cannot help Problem 2. There is no correct method to run.",
       "Unreasonable time means that an algorithm exists but its work grows too fast. Undecidable means that no algorithm is correct for every input."),
    _q("undecidable-checker", "hard", A, "It has been proved that no algorithm can tell, for every program and input, whether the program will ever stop. A company sells a tool that “warns about programs that may never stop.” Which statement about the tool can be true?",
       "It gives the right answer for many programs, but there are programs for which it gives no answer or a wrong one",
       "It gives the right answer for every program, because the company has tested it on a very large number of programs", "No number of tests can beat the proof: no tool is right for all programs.",
       "It can never give the right answer for any program at all, because the problem has been proved to be undecidable", "Undecidable problems can have easy instances. A program without any loop always stops.",
       "It gives the right answer for every program if the computer that it runs on is fast enough and has enough memory", "The limit does not come from speed or memory. No algorithm can do it.",
       "The proof rules out one method that is always right. It does not rule out a tool that is right often and says so honestly."),
    _q("undecidable-response", "hard", A, "A programmer is asked for a program that settles a question which is known to be undecidable. What is the most sensible answer?",
       "Offer a program that handles the cases the client meets most and reports when it cannot tell",
       "Ask for more time, because a careful programmer will find a method that works for every case", "No amount of time helps. It has been proved that there is no such method.",
       "Promise the program for next year, when computers will be fast enough to handle every case", "Speed is not the obstacle. No algorithm is right for every input.",
       "Say that nothing can be done, because a computer cannot answer the question even once", "Some instances can be answered. Only a method for all of them is impossible.",
       "Undecidable rules out a complete solution, not a useful partial one. An honest program says when it cannot give an answer."),
    _q("decidable-sort", "medium", A, "Which of these questions is a decidable problem?",
       "Does this list of whole numbers contain the number 7?",
       "Which of these ten paintings is the most beautiful one?", "This has no yes-or-no answer, and it is a matter of taste.",
       "What is the shortest route through these twelve towns?", "This asks for the best answer, not for yes or no.",
       "How many steps does this program take to sort the list?", "This asks for a number, so it is not a yes-or-no problem.",
       "A decidable problem is a yes-or-no problem with an algorithm that is always right. Looking at every number in the list settles this one."),
]

N, I, S = "csp_internet", "csp_impact", "csp_safety"

_NETWORKS = [
    # ---------------------------------------------------------------- 4.1 The Internet
    _q("packets-out-of-order", "easy", N, "A message is sent in five packets. Packet 4 arrives before packet 2. What does the receiving computer do?",
       "It puts the packets in order with the numbers that they carry",
       "It shows the pieces of the message in the order in which they came in", "Then the message would be scrambled. Each packet carries data that tells where it belongs.",
       "It asks for the whole message again, because the order was wrong", "Packets often arrive out of order. That is normal and needs no second try.",
       "It drops packet 2, because its turn to arrive has already passed", "Packet 2 is a needed part of the message.",
       "Packets hold a piece of the data and metadata for routing and for putting the message together again."),
    _q("packet-lost", "medium", N, "A file is sent with TCP, and a video call is sent with UDP. In each case one packet is lost. What is most likely to happen?",
       "The missing part of the file is sent again; the call goes on without its packet",
       "The missing part of the call is sent again; the file goes on without its packet", "It is TCP that has lost packets sent again. A file with a hole in it would be useless.",
       "Both lost packets are sent again, because the Internet does not lose data", "Packets may arrive in order, out of order or not at all. What happens then depends on the protocol.",
       "Neither packet is sent again, because each packet can be sent only once", "A packet's data can be sent again. TCP asks for that when something is missing.",
       "TCP checks that everything has arrived. UDP does not, which saves time: in a live call a late sound is of no use."),
    _q("open-protocols", "easy", N, "A new company builds a light bulb that connects to the Internet. It does not have to ask anyone for permission or for secret rules. Why can the bulb exchange data with devices from other makers?",
       "The protocols of the Internet are open, and all of the devices follow them",
       "The makers of all the devices use the same company's computer chips", "Devices with very different parts work together, as long as they follow the same rules.",
       "The Internet belongs to one organization, which connects every device", "The Internet joins many networks with many owners.",
       "Every light bulb can reach the others directly, with no network between", "The bulb connects to a network, and routers pass its data on.",
       "Open, agreed protocols let anyone build a device that works with the rest. That is one reason why the Internet could grow so large."),
    _q("web-is-not-internet", "medium", N, "A phone fetches new email from a mail server every hour, without any browser or web page. Which statement is true?",
       "The phone uses the Internet but not the World Wide Web",
       "The phone uses the World Wide Web but not the Internet", "The Web itself works over the Internet, so this cannot be.",
       "The phone uses neither, because no page is shown to anyone", "Data goes from one device to another over connected networks. That is the Internet.",
       "The phone uses both, because the two names mean the same thing", "The Web is a system of linked pages and files. The Internet is the network that carries them, and much else.",
       "The World Wide Web uses the Internet, and so do mail programs, games and sensors that have nothing to do with web pages."),
    _q("bandwidth-time", "medium", N, "A connection has a bandwidth of 40 megabits per second. What is the least time it takes to send a file of 200 megabytes? One byte is 8 bits.",
       "40 seconds",
       "5 seconds", "That divides megabytes by megabits. First change the file's size to bits: 200 × 8 = 1,600 megabits.",
       "320 seconds", "The size in bits is divided by 40 megabits per second. 1,600 ÷ 40 is not 320.",
       "8,000 seconds", "The size is divided by the bandwidth, not multiplied by it.",
       "200 megabytes are 200 × 8 = 1,600 megabits. At 40 megabits per second that takes 1,600 ÷ 40 = 40 seconds."),
    _q("dynamic-routing", "hard", N, "Two emails go from the same laptop to the same server, one minute apart. The first passes through 9 routers and the second through 12 other ones. What is the best explanation?",
       "Routes are not fixed in advance; each is found when the data is sent",
       "The second email was longer, so it had to be passed on by more routers", "The size of a message does not set the number of routers on its path.",
       "The first email was sent to a wrong address and had to be sent back", "Both reached the same server. Nothing points to a wrong address.",
       "A router can pass on only one message a minute, so the second had to go around", "A router passes on huge numbers of packets every second.",
       "Routing on the Internet is usually dynamic. The path can change with traffic or with a failed connection."),
    _q("scalable-internet", "hard", N, "The number of devices on the Internet has grown for decades, but nobody had to shut it down and build it again. Which feature of its design helps to explain this?",
       "New networks can join by following the same open protocols",
       "Every new device is first given a cable to each of the others", "With billions of devices that would be impossible. A device needs a connection to only one that is already online.",
       "One central computer keeps track of the path of every message", "There is no such computer. It would soon be too slow, and everything would stop if it failed.",
       "New devices must be made by the company that owns the network", "No single company owns the Internet, and any maker can build devices for it.",
       "The Internet was designed to be scalable: its capacity can change in size to meet new demands."),
    # ---------------------------------------------------------------- 4.2 Fault tolerance
    _q("redundancy-cost", "medium", N, "A hospital pays for two Internet connections from two companies, though one is fast enough for all of its work. What is the best reason?",
       "If one connection fails, the other keeps the hospital online",
       "Two connections always send each message twice as fast", "One is already fast enough, and a second line does not make each message faster.",
       "With two connections the hospital needs no passwords", "A second connection does not decide who may log in.",
       "Messages split over two lines cannot be read by thieves", "Splitting is not encryption. The aim here is to stay online.",
       "Redundancy costs more, but it gives fault tolerance: the system goes on working when one part fails."),
    _q("fault-same-trench", "hard", N, "A town has two Internet cables, bought so that one could take over if the other failed. Both lie in the same trench. A digging machine cuts both, and the town is offline. What does this show?",
       "Redundant parts help only if they do not fail for the same reason",
       "Redundancy is a waste of money, since the town went offline all the same", "Two cables on different routes would have kept the town online.",
       "The town needed cables with more bandwidth to stay online that day", "A cable that is cut carries nothing, however wide it is.",
       "The Internet as a whole does not go on working when a cable is cut", "Other places stayed online. Only this town had no path left.",
       "Parts often fail in groups. A second path adds fault tolerance only when it is likely to survive what breaks the first."),
    # ---------------------------------------------------------------- 4.3 Parallel and distributed computing
    _q("distributed-why", "easy", N, "Scientists want to compare one gene with billions of others. Their own computer would need 900 years. They divide the work among 100,000 computers around the world. What is this called, and why does it help?",
       "Distributed computing; many devices work on separate parts of the problem",
       "Sequential computing; the parts are worked through one after another", "One after another is how their own computer would do it, in 900 years.",
       "Lossless compression; the billions of genes take up much less space", "The data is shared out, not made smaller.",
       "Crowdsourcing; the owners of the computers each suggest a solution", "The people lend computers. They do not work out the answers themselves.",
       "Distributed computing uses many devices to run one program. It can solve problems that are too large or too slow for a single computer."),
    _q("parallel-which-task", "medium", N, "Which task would gain the most from being shared among 8 processors?",
       "Making each of 4,000 photos brighter",
       "Following a recipe in which each step needs the one before it", "Steps that wait for one another cannot run at the same time.",
       "Asking a user one question and waiting for the answer", "Seven of the processors would have nothing to do.",
       "Working out a bank balance after each payment, in order", "Every balance depends on the one before it, so the work goes one step at a time.",
       "The photos do not depend on one another, so 8 can be worked on at the same time. Tasks with steps that must wait gain little."),
    _q("parallel-table", "hard", N, "The table shows how long a program takes with different numbers of processors. Which statement explains the pattern best?",
       "Part of the program is sequential, so extra processors help less and less",
       "The program has an error, because 8 processors must be 8 times as fast as 1", "That happens only if all of the work can be shared, which is rare.",
       "The program is fully parallel, so each doubling cuts the time in half", "From 4 to 8 processors the time falls only from 40 to 30 seconds.",
       "Extra processors slow the program down, so one processor would be best", "The time falls at each step. It just falls by less.",
       "The times fit 20 seconds of sequential work and 80 seconds that are shared: 20 + 80 ÷ 8 = 30. No number of processors brings the time below 20 seconds.",
       source=table("Time for one run of a program", ["Processors", "Seconds"], [[1, 100], [2, 60], [4, 40], [8, 30]])),
]

_IMPACT = [
    # ---------------------------------------------------------------- 5.1 Beneficial and harmful effects
    _q("effect-both-ways", "easy", I, "A store puts in checkout machines that customers use by themselves. Lines get shorter, and the store hires fewer cashiers. Which statement is true?",
       "The same change can be good for some people and bad for others",
       "The change is good, because every computing innovation is a step forward", "People who lose a job may not see it as a step forward.",
       "The change is bad, because an innovation should have no harmful effect", "Hardly any innovation is free of harm. The question is who gains and who pays.",
       "The change has no effect on people, because only machines were added", "Shoppers wait less, and there is less work for cashiers.",
       "A single effect can be seen as beneficial and as harmful by different people, or even by the same person."),
    _q("web-first-purpose", "medium", I, "The World Wide Web was first meant for scientists who wanted to share information quickly. Today people use it to shop, bank and watch movies. What does this show?",
       "An innovation can have effects far beyond the purpose it was made for",
       "An innovation fails if people use it for something that was not planned", "The Web still serves scientists, and the other uses made it more important.",
       "The first users of the Web must have known what it would become", "Nobody can foresee all of the ways in which an innovation will be used.",
       "Scientists no longer have any use for the Web, now that stores are on it", "Scientists still use it. New uses came on top of the old one.",
       "Computing innovations are often used in ways that their creators did not intend, with helpful and with harmful results."),
    _q("mining-patients", "medium", I, "A program finds a pattern in patients' records that helps doctors spot a disease early. An insurance company wants to use the same pattern to charge some people more. What does this example show?",
       "What is learned from data can be used to help people and to treat them unfairly",
       "Data from patients can be used only by doctors, whatever others would like to do", "Nothing in a pattern keeps others from using it. That takes laws and rules.",
       "The pattern must be false, because the doctors and the company want different things", "The same true pattern can serve both. The question is whether each use is fair.",
       "Programs that find patterns in data do more harm than good and should be forbidden", "The early diagnosis is a real benefit. One bad use does not settle the matter for all uses.",
       "Machine learning and data mining have helped medicine, business and science, and what they find has also been used against groups of people."),
    _q("responsible-programmer", "medium", I, "A student has written an app that tells a user's friends where the user is at every moment. What would a responsible programmer do before releasing it?",
       "Think about how others could misuse it, and add ways to limit that",
       "Release it at once, because only a court can decide what is harmful", "A programmer should try to foresee harm, not wait until it has happened.",
       "List every possible use of the app and make sure that none is harmful", "Nobody can think of all uses. That is no reason not to think of the likely ones.",
       "Leave the decision to the users, who can read the program's code", "Few users read code, and by then the app is already in use.",
       "Nobody can foresee every use, but likely ones can be considered. Here the app could help someone to follow a person against his or her will."),
    _q("fast-spread", "hard", I, "A teenager posts a free program that swaps faces in videos. In a week 3 million people have it, and some use it to make false news clips. Which statement is best supported?",
       "When a program spreads quickly, its effects can go beyond its author's control",
       "The author must have planned the false clips, because the program made them possible", "A program can make something possible that its author never had in mind.",
       "The program has no harmful effect, because most of the 3 million use it for fun", "Even a small part of 3 million people can cause real harm.",
       "The author can end the harm by taking the program off the page where it was posted", "Millions of copies already exist, and they can be passed on.",
       "Rapid sharing of a program with many users can have effects that its author neither intended nor can undo."),
    _q("other-fields", "easy", I, "Software lets a doctor turn hundreds of flat scans into a model of a patient's heart that can be turned on the screen. Of what is this an example?",
       "Computing that leads to progress in another field",
       "Computing that replaces the need for a doctor", "The doctor still has to study the model and decide what to do.",
       "Computing that harms the privacy of all patients", "Nothing is said about who sees the scans. A model on a screen is not a leak.",
       "Computing that has no effect outside of computers", "The effect is on medicine, and on the patient.",
       "Advances in computing have increased creativity in fields such as medicine, engineering, communications and the arts."),
    # ---------------------------------------------------------------- 5.2 The digital divide
    _q("divide-online-forms", "easy", I, "A city moves all requests for food aid to a website and closes the office where people could apply in person. Who is most likely to be harmed?",
       "People who have no computer and no Internet connection at home",
       "People who already know how to fill in the city's paper forms", "Knowing a form is not the problem. Being unable to reach the website is.",
       "People who work for the company that built the new website", "They are paid for the website.",
       "People who live in the city but do not need any food aid", "They do not have to apply.",
       "Access to computing differs with income, age and place. A service that is only online leaves out those on the wrong side of the digital divide."),
    _q("divide-table", "medium", I, "The table shows the share of homes with fast Internet in four districts. A school wants to give homework that needs video. Which statement does the table support?",
       "Many students in Hill and Lake may not be able to do the homework at home",
       "Students in Hill and Lake are less interested in videos than the others", "The table shows access, not what students like.",
       "Every home in Center has fast Internet, so the plan is fair to all of the students", "In Center 6% of homes do not have it, and in other districts far more.",
       "The number of homes with fast Internet is the same in Mill as in Center", "The table gives shares, not numbers of homes, and the shares differ.",
       "In Hill and Lake more than half of the homes have no fast connection. Homework that needs one would widen the gap between the districts.",
       source=table("Homes with fast Internet", ["District", "Share"], [["Center", "94%"], ["Mill", "81%"], ["Hill", "46%"], ["Lake", "38%"]])),
    _q("divide-best-step", "medium", I, "Which step would do the most to narrow the digital divide in a rural county?",
       "The county pays for a cable to villages that no company wants to serve",
       "A company doubles the speed for its customers in the county's largest town", "Those customers are already online. The gap to the villages would grow.",
       "A store sells a new phone to customers who bring back last year's model", "That helps people who already own a new phone.",
       "The library moves its books on computing to a website of its own", "People without a connection could no longer read them.",
       "The digital divide is affected by what governments, companies and people do. A step narrows it when it reaches those who had no access."),
    _q("divide-not-only-devices", "hard", I, "A charity gives free tablets to 500 families. A year later only a third of the families use them to go online. Which finding would best explain this through the digital divide?",
       "Most of the families cannot pay for an Internet connection each month",
       "Most of the families use the tablets for games that need no connection", "That tells how they use the tablets, not what keeps them from going online.",
       "Most of the families already owned a better tablet of their own", "Then they would be online with it. They would not be on the wrong side of the divide.",
       "Most of the tablets have less memory than a new laptop computer has", "Less memory does not keep a tablet from going online.",
       "Access needs a device, a connection that people can afford, and the skill to use it. One without the others leaves the gap open."),
    _q("divide-group-influence", "hard", I, "An online vote decides which park a city repairs first. Few people vote in the two neighborhoods with the least Internet access. A park in a well-connected neighborhood wins. Which issue does this raise?",
       "People with less access also have less say in decisions",
       "Online votes are illegal, because some people do not like computers", "The problem is not what people like, but that some could not take part.",
       "Parks in neighborhoods with Internet access are always in better shape", "The story does not say so. It is about who could vote.",
       "The vote must have been changed by someone who broke into the system", "Nothing suggests an attack. The result follows from who was able to vote.",
       "The digital divide raises questions of equity, access and influence. Those who are not online are left out of what is decided there."),
    _q("divide-between-countries", "easy", I, "Which statement about the digital divide is true?",
       "It exists between countries and also within a single town",
       "It exists only between countries, not within any one of them", "Two streets in one town can differ in access as well.",
       "It is only about age, since older people do not like computers", "Age is one part of it. Income, place and other things matter as well.",
       "It is gone in every place where some of the people own a phone", "Some is not all, and a phone may have a slow or costly connection.",
       "Access to computing varies with income, geography and other characteristics of people, both globally and locally."),
    # ---------------------------------------------------------------- 5.3 Computing bias
    _q("bias-hiring-history", "easy", I, "A program learns whom to hire from the records of a company that hired almost only men for 20 years. It ranks women lower. Where does the bias come from?",
       "From the past decisions in the data that the program learned from",
       "From a hardware fault in the computer on which the program runs", "A fault would give errors at random. This pattern follows the old decisions.",
       "From the women, who did not write their applications for a program", "The program treats equal applications differently. The cause is in what it learned.",
       "From nowhere, because a program cannot have any opinions of its own", "It needs no opinion. It repeats the pattern in its data.",
       "Computing innovations can reflect existing human bias through their data or their algorithms."),
    _q("bias-skin-table", "medium", I, "A company tests a program that unlocks phones by recognizing faces. The table shows the results. What should the company do before it sells the program?",
       "Train and test it with many more faces like those in group 2",
       "Advertise that it works for 94% of the people who try it", "940 of 1,000 is right, but it hides that it fails for 4 of 10 people in group 2.",
       "Test it again with 900 more people from group 1 only", "That would raise the overall share and leave the problem where it is.",
       "Tell people in group 2 that they should use another phone", "That accepts the unfair result. The program can be improved.",
       "In group 1 the program fails for 20 of 900 people, about 2%. In group 2 it fails for 40 of 100. The small number of faces from group 2 is a likely cause.",
       source=table("Phones unlocked in the test", ["Group", "Tested", "Unlocked"], [["1", 900, 880], ["2", 100, 60]])),
    _q("bias-in-algorithm", "medium", I, "A loan program gives applicants 20 points less if they live in certain zip codes, whatever they earn. The data about each applicant is correct. Where is the bias?",
       "In a rule that was written into the algorithm",
       "In the data, because the zip codes must be wrong", "The data is correct. The trouble is what the program does with it.",
       "In the applicants, who chose to live in those places", "The program should judge whether they can pay back a loan, not where they live.",
       "Nowhere, because the rule is the same for all applicants", "The rule is applied to all, but it puts people from some places at a disadvantage whatever they earn.",
       "Bias can be in the data and also in the algorithm. Here somebody decided that a zip code should count against a person."),
    _q("bias-remove-field", "hard", I, "A school removes the question about family income from a program that chooses students for a summer course. It still uses the name of each student's old school. The program goes on choosing few students from poor families. What is the best explanation?",
       "The old school can stand in for income, so the bias remains",
       "The program remembers the incomes that it was given last year", "Nothing says so, and it is not needed: the old school tells much the same story.",
       "The students from poor families have stopped applying to the course", "The program chooses few of them. That does not mean that few apply.",
       "Without the question about income, the program picks students at random", "A random choice would not keep leaving out the same group.",
       "Removing one piece of data does not remove a bias if other data is closely tied to it. The results have to be checked for each group."),
    _q("bias-levels", "hard", I, "At which stage of developing a program can bias enter?",
       "At every stage, from choosing the goal to testing the result",
       "Only while the code is written, because code makes the decisions", "What the code should do, and which data it uses, is decided before that.",
       "Only when the data is collected, because code has no opinions", "Data is one source. Rules in the code and a narrow choice of testers are others.",
       "Only after the release, when many different people use the program", "Use may reveal the bias. It usually entered earlier.",
       "Biases can be embedded at all levels of software development, so a team has to look for them all the way through."),
    _q("bias-reduce", "easy", I, "A program that puts captions on videos makes many mistakes when the speaker has a regional accent. Which step is most likely to make it fairer?",
       "Adding recordings of speakers with that accent to its training data",
       "Asking speakers with that accent to post fewer of their own videos", "That makes people fit the program. The program should be improved.",
       "Making the captions larger, so that the mistakes are easier to read", "Larger mistakes are still mistakes.",
       "Counting the mistakes only for speakers who have no accent at all", "That hides the problem from the people who should solve it.",
       "The program makes mistakes where its examples are few. Programmers can reduce bias by adding data from the people who were missing."),
    # ---------------------------------------------------------------- 5.4 Crowdsourcing
    _q("crowd-bird-count", "easy", I, "Each winter thousands of people count the birds in their yards and send the numbers to scientists through an app. What do the scientists gain?",
       "Data from more places than they could ever visit themselves",
       "Data that contains no mistakes, since so many people send it", "People without training make mistakes. Scientists have to check the data.",
       "Data that nobody else is allowed to see, because it is secret", "Such data is often shared with everyone.",
       "Data about birds that is collected without any device or app", "The people use their own devices to send in the counts.",
       "Citizen science is research to which many people contribute, often with their own devices. Most of them are not scientists."),
    _q("crowd-or-not", "medium", I, "Which is an example of crowdsourcing?",
       "A museum asks the public online to type up 10,000 handwritten letters",
       "A museum stores photos of 10,000 letters on its three computers", "The museum does this itself; no input comes from the public.",
       "A museum pays one expert to study the 10,000 letters for a year", "One person is not a crowd.",
       "A museum sends an ad for its new show to 10,000 people at once", "Information goes out to many people. In crowdsourcing it comes in from many.",
       "Crowdsourcing is getting input or information from a large number of people over the Internet."),
    _q("crowd-check-quality", "medium", I, "Volunteers mark craters in photos of the moon. Each photo is shown to 15 different people. Why?",
       "One person's mistake matters less when many answers are compared",
       "Fifteen people get through the photos faster than one person does", "Showing each photo to 15 people takes more of their time in all, not less.",
       "Each of the 15 people is paid for marking a different crater", "They are volunteers, and all of them see the same photo.",
       "The answers of 15 people can never all be wrong about a crater", "They can, if a shadow fools everyone. Comparing makes a mistake less likely, not impossible.",
       "In crowdsourced data single answers can be wrong. Asking several people and comparing makes the result more reliable."),
    _q("crowd-open-data", "hard", I, "A city puts its data on road accidents online for anyone to use. A student finds that many happen at one corner where a tree hides the traffic light, and tells the city. What does this show?",
       "Open access to public data lets many people find problems and suggest solutions",
       "Only people who work for a city can draw correct conclusions from its data", "The student did draw one, and the city can check it.",
       "Data about accidents should be kept secret, so that nobody is worried by it", "In secret, the pattern at the corner might not have been noticed.",
       "A program that reads public data can repair a dangerous corner by itself", "People still have to cut the tree or move the light.",
       "Widespread access to information and public data makes it easier to find problems, develop solutions and spread the results."),
    _q("crowd-funding", "easy", I, "A student needs $2,000 to build a playground out of recycled wood. Over the Internet 160 people give small amounts, and the money is raised in a week. What made this possible?",
       "A website that connects one project with many people who like it",
       "A program that borrows $2,000 from one bank in the student's name", "The money came from 160 people, not from a loan.",
       "An app that shows each of the 160 people an ad for a different product", "Advertising may pay for websites, but here people gave money to a project.",
       "A tool that lets 160 programmers write one program at the same time", "Nobody wrote a program together. The people gave money.",
       "Crowdsourcing offers new ways to work together, such as connecting businesses or social causes with people who will fund them."),
    # ---------------------------------------------------------------- 5.5 Legal and ethical concerns
    _q("legal-photo-online", "easy", I, "Maya finds a photo on a website. There is no price and no name beside it. May she use it on the cover of a book that she sells?",
       "Not without finding out who owns it and getting permission",
       "Yes, because everything on a website may be used freely", "Being easy to copy does not make a work free to use.",
       "Yes, because the website does not name a photographer", "A work has an owner even when no name is shown.",
       "Yes, as long as she makes the photo a little smaller", "A smaller copy is still a copy of someone's work.",
       "What people create is their intellectual property. A person who wants to use it needs permission or a license that allows the use."),
    _q("license-fit", "medium", I, "A band puts a song online under a Creative Commons license that says: share and change it as you like, name us, and do not sell it. Which use follows the license?",
       "A student remixes the song for a free school video and names the band",
       "A student sells a video with the unchanged song and names the band", "Selling is what the license rules out.",
       "A student remixes the song for a free video and names nobody", "The license asks for the band to be named.",
       "A student sells a remix of the song and names the band as its source", "Naming the band is right, but the remix may not be sold.",
       "A Creative Commons license tells in advance what others may do. This one allows changes, asks for credit and does not allow sales."),
    _q("open-source-fork", "medium", I, "A school wants a grade book program that it can change to fit its own rules. Program 1 costs nothing, but its code is secret. Program 2 is open source. Which should it choose, and why?",
       "Program 2, because its code may be read, changed and passed on",
       "Program 1, because a program that costs nothing may also be changed", "Free of charge does not mean free to change. Without the code the school cannot change it at all.",
       "Program 1, because secret code belongs to anyone who downloads it", "Downloading gives the right to use a program, not to own its code.",
       "Program 2, because open source programs are not owned by anyone", "They do have authors, who give everyone certain rights through a license.",
       "Open source programs are made freely available and may be redistributed and modified."),
    _q("plagiarism-code", "easy", I, "Dev copies a classmate's procedure into his project and hands it in as his own work. The classmate did not know. What is this?",
       "Plagiarism, because he presents someone else's work as his own",
       "Pair programming, because two people's work is in the project", "In pair programming both know about it and work together.",
       "Open source, because the procedure is used by more than one person", "Open source code is released by its author on purpose. Here nobody was asked.",
       "Abstraction, because he used code without knowing how it works", "Using a procedure through its name is abstraction. Hiding whose work it is has another name.",
       "Using material by someone else without permission and presenting it as one's own is plagiarism, and it can have legal consequences."),
    _q("open-access-research", "medium", I, "A university pays $900,000 a year so that its members can read certain journals. It asks its own scientists to publish with open access from now on. Who gains the most?",
       "Readers everywhere who have no university to pay for them",
       "The journals, which can charge each reader a higher price", "Open access means that readers pay nothing.",
       "People who want to publish the articles under their own name", "The authors still have to be named. Open access does not allow plagiarism.",
       "The scientists, whose articles can then never be criticized", "More readers make criticism more likely, and that is good for science.",
       "Open access research can be read online without charge and with few limits on its use."),
    _q("always-listening", "medium", I, "A speaker in the living room listens all day for the words that switch it on. Its maker stores some of what it hears. Which concern does this raise?",
       "People may be recorded when they do not know it or have not agreed",
       "The speaker breaks copyright, because people own the sound of words", "Nobody owns ordinary words. The worry is about privacy.",
       "The speaker may use more storage in the living room than a computer", "Storage at home is not the issue, and the maker stores the data elsewhere.",
       "The maker could lose money, because few of the recordings are useful", "That is a business question. The legal and ethical question is about the people recorded.",
       "Devices that collect data by watching or listening all the time raise legal and ethical concerns, for guests as well as for the owner."),
    _q("streaming-copies", "hard", I, "A programmer writes a program that lets anyone download movies from a paid streaming service without paying. She does not download any movies herself. Which statement is best?",
       "The program raises legal concerns, because it helps others to take protected work",
       "The program raises no concerns, because she has not taken any movie with it herself", "Making a tool for breaking the rules can have legal and ethical consequences too.",
       "The program is open source, because it gives everyone access to the movies", "Open source is about a program's own code, not about free access to other people's movies.",
       "The program is protected by a Creative Commons license, since movies are art", "Such a license is given by the owner of a work. The movie makers gave none.",
       "Software that gives access to digital media is one of the innovations that raise legal and ethical concerns about intellectual property."),
    _q("ethics-social-post", "hard", I, "A program can predict from a person's posts how he or she is likely to vote. A campaign wants to use it to send each voter a different message. Which question about this is an ethical one, and not a technical one?",
       "Should people know that their posts are used in this way?",
       "How many posts does the program need for each person?", "That asks what the program needs in order to work.",
       "How long does the program take for a million voters?", "That asks about efficiency.",
       "How often is the prediction of the program correct?", "That asks how well the program works. It can work well and still be used unfairly.",
       "Computing can play a role in social and political matters. Whether a use is right is a different question from whether it works."),
]

_SAFETY = [
    # ---------------------------------------------------------------- 5.6 Safe computing
    _q("aggregate-data", "easy", S, "A running app shows where a user runs. A photo app shows when she is on vacation. Her public profile names her street. Why is the combination risky?",
       "Together they tell a stranger when her home is empty and where it is",
       "Together they use so much storage that her phone may stop working", "The question is about privacy. Three small pieces of data do not fill a phone.",
       "Each of them alone already shows a stranger when her home is empty", "One alone does not. The risk grows when they are put together.",
       "The three apps will delete one another's data when they are combined", "Nothing is deleted. The data is put together by a person who reads it.",
       "Pieces of data from different places can be combined to learn private things that no single piece reveals."),
    _q("online-is-permanent", "easy", S, "At 14, Kai posts a cruel joke about a teacher. He deletes it after an hour. What should he expect?",
       "Copies may still exist, and people may see them years later",
       "The joke is gone, because deleting a post removes every copy", "Others may have saved or shared it in that hour.",
       "The site must also remove every copy that other people have made", "The site can take down Kai's post. It cannot reach what others have saved.",
       "Only people who follow Kai can ever have a copy of the joke", "Followers can pass it on to anyone.",
       "Once something is online it is difficult to delete. It can be forwarded, and later seen by colleges or employers."),
    _q("mfa-which", "medium", S, "Which pair of proofs is multifactor authentication?",
       "A password and a code sent to the user's phone",
       "A password and the name of the user's first pet", "Both are things that the user knows, so they are the same kind of proof.",
       "A fingerprint and a scan of the user's face", "Both are something that the user is, so they are the same kind of proof.",
       "A password typed once and then typed again", "The same proof given twice is still one kind.",
       "The kinds are something you know, something you have and something you are. A password is known, and the phone is something that the user has."),
    _q("mfa-stolen-password", "medium", S, "A thief learns the password of an account that uses multifactor authentication. Why can he probably not get in?",
       "He would also need the second proof, such as the owner's phone",
       "The password stops working as soon as another person knows it", "The account cannot tell who has learned a password.",
       "The thief's computer is reported to the police when he types it", "Nothing like that happens by itself.",
       "The password works only on the phone or computer where it was made", "A password works on any device. It is the second proof that is missing.",
       "Each step adds a layer that has to be broken. A stolen password gives only one of the proofs."),
    _q("public-key-who", "medium", S, "Ana wants to send Ben a secret message with public key encryption. Which key does she use to encrypt it, and which key does Ben use to decrypt it?",
       "Ana uses Ben's public key; Ben uses his private key",
       "Ana uses Ben's private key; Ben uses his public key", "Ben never gives his private key to anyone, not even to Ana.",
       "Ana uses her private key; Ben uses Ana's public key", "Then anyone could read the message, because Ana's public key is open to all.",
       "Ana uses her public key; Ben uses his private key", "Ben's private key fits only what was encrypted with Ben's own public key.",
       "Anyone may know Ben's public key and lock a message with it. Only his private key can open the message."),
    _q("certificate-trust", "hard", S, "A browser receives a public key from a site that calls itself the user's bank. Why does it look for a digital certificate?",
       "To check that the key really belongs to the bank",
       "To check that the user's password is long enough", "A certificate says nothing about the user's password.",
       "To check that the site has no errors in its code", "Certificates are about who owns a key. They do not test programs.",
       "To check that the bank keeps its customers' data safe", "A certificate authority confirms who owns a key, not how well a bank is run.",
       "An attacker could send a key of his own. Certificate authorities issue certificates that validate the ownership of keys, and the system rests on trust in them."),
    _q("phishing-signs", "easy", S, "Which message is most likely a phishing attempt?",
       "“Your account will be closed today. Confirm your password at bank-help-login.example.”",
       "“Your library book is due on Friday. You can renew it at the desk or on our website.”", "It does not ask for anything private and creates no panic.",
       "“Soccer practice moves to 5 p.m. Bring water. If you have any questions, ask Coach Lee.”", "It gives information and asks for no private data.",
       "“Thanks for your order of two notebooks. They will arrive on Tuesday. Your receipt is attached.”", "It asks for nothing. An attachment that nobody expects would be a reason to be careful, though.",
       "Phishing tries to trick a person into giving personal information, often with a hurry and with a link to a page that only looks real."),
    _q("sender-known", "hard", S, "Jo gets an email from her friend's real address: “Look at these photos of you!” with an attachment that she did not expect. What is the safest thing to do?",
       "Ask the friend in another way whether she sent it before opening anything",
       "Open the attachment, because the message comes from her friend's own address", "The friend's account may have been taken over. Then an attacker writes from it.",
       "Answer the email and ask whether the attachment is safe to open on a computer", "If someone else controls the account, that person will answer “yes.”",
       "Open the attachment on the school's computer, so that her own stays safe", "Malware on a school computer can harm many people at once.",
       "Harmful attachments can come from known senders whose security has been broken. A call or a text message reaches the real friend."),
    _q("updates-why", "easy", S, "A phone asks its owner to install an update that “fixes security problems.” Why should he not put it off for long?",
       "Attackers can use the known flaws of the old version",
       "The phone will not start again until the update is installed", "The old version usually goes on working. That is why waiting is tempting, and risky.",
       "The update makes all of his passwords longer and safer", "An update changes the program. It does not change his passwords.",
       "After an update the phone can never again have an error", "Every system has errors or flaws. New ones may be found later.",
       "All real systems have errors that can be used against them. Regular updates correct the ones that are found."),
    _q("app-permission", "medium", S, "A flashlight app asks for access to the phone's contacts, location and microphone. What is the best response?",
       "Refuse what a flashlight does not need, or choose another app",
       "Allow all of it, because an app cannot run without permissions", "A light needs none of these. Many apps work with few permissions.",
       "Allow all of it, because the store has checked every app fully", "A check is no guarantee, and even an honest maker may collect more data than it needs.",
       "Allow the location only, because it is not personal information", "Where a person goes says a great deal about that person.",
       "Users can control what data programs collect. It pays to compare what an app asks for with what it does."),
    _q("cafe-wifi", "medium", S, "At a café, two Wi-Fi networks appear: “Cafe Luna” and “Cafe Luna FREE.” The café says that only the first is its own. What could happen to someone who joins the second?",
       "Whoever runs it could read or change data sent through it",
       "The café could see which websites that person visits", "The café has nothing to do with the second network. The danger comes from whoever set it up.",
       "Nothing, because the network has the café's name in it", "Anyone can give a network any name. Nobody checks it.",
       "The phone's own data would be deleted when the café closes", "The risk is that data is intercepted, not that it is deleted at closing time.",
       "Data sent over a public network can be intercepted, analyzed and modified. An access point that nobody authorized, a rogue access point, is one way to do it."),
    _q("history-benefit-risk", "hard", S, "A search engine keeps a history of what each user has searched for. Which pair names a benefit and a risk of this for the user?",
       "Better suggestions; a detailed picture of the user that others might get hold of",
       "Fewer viruses; a detailed picture of the user that others might get hold of", "The risk is real, but a history of searches does not keep viruses away.",
       "Better suggestions; a phone that becomes too full to store the user's photos", "The benefit is real, but the history is kept by the search engine, not on the phone.",
       "Fewer viruses; a phone that becomes too full to store the user's photos", "Neither follows from a history that the search engine keeps.",
       "Search history can improve what a user is shown. It can also be used for targeted marketing, or be exposed, and it reveals private matters."),
]

SETS = {"apcsp": [*_DEVELOPMENT, *_DATA, *_CODE, *_NETWORKS, *_IMPACT, *_SAFETY]}


# ------------------------------------------------------------------- lesson screens

SCREENS = {
    D: [
        ("Working with a team and with users", "A program is better when different people help to shape it. Teammates with different backgrounds notice different problems, and only the users know how the program will really be used.",
         ["Ask users early: surveys, interviews, watching them, letting them try a prototype.", "A prototype is a quick trial version, on paper or on screen, made to get feedback.",
          "Pair programming: one types, one reviews, and they trade places.", "Used someone else's code? Name the source in the documentation."]),
        ("Four kinds of errors", "An error is found by comparing what the program does with what its specification says it should do.",
         ["Syntax error: the rules of the language are broken, so the program cannot run.", "Run-time error: it starts, then stops, as when it divides by zero.", "Logic error: it runs, but the result is wrong.",
          "Overflow error: a number is too large for the bits set aside for it."]),
    ],
    B: [
        ("Compression: what comes back?", "Compression stores data in fewer bits. The first question is always whether the original must come back exactly.",
         ["Lossless: the original can be rebuilt exactly. Choose it when every detail matters.", "Lossy: usually smaller, but only an approximation comes back. Choose it when size or speed matters most.",
          "Data with much repetition shrinks a lot. AAAAAAB can be stored as A6B1; ABCDEFG gains nothing.", "Fewer bits need not mean less information."]),
        ("What bits can stand for", "A pattern of bits has no meaning of its own. A program decides how to read it.",
         ["The same 8 bits can be a number, a letter or part of a color.", "Character encoding: a number for each letter, digit and symbol.", "Pixel: the smallest element of a digital image.",
          "Overflow: a whole number needs more bits than there are. Roundoff: a real number does not fit exactly."]),
    ],
    DA: [
        ("What can the data tell you?", "Before you trust an answer, look at what each row holds and at who is missing from the rows.",
         ["Metadata is data about data, such as a photo's date. Changing it does not change the photo.", "One source is often not enough. Two tables can be matched by something they share.",
          "Bias comes from how data is collected. More data from the same source keeps it.", "A correlation is not a cause: a third thing may be behind both."]),
        ("Filter, transform, combine", "Most programs that work with data do a few simple steps, one after another.",
         ["Clean: make entries uniform, so that TX, Tex. and Texas count as one.", "Filter: keep only the rows that pass a test.", "Transform: do the same thing to every element.",
          "Combine or visualize: a total, an average, a maximum or a chart."]),
    ],
    "csp_programming": [
        ("Strings built by procedures", "A question about strings first says what its procedures do. Work from the inside out, and write each new string down.",
         ["Concatenation joins strings end to end. The first argument comes first.", "A substring is a part of a string. Check where counting starts: on this exam at 1.", "A length is not a last position: 3 characters from position 4 are 4, 5 and 6.",
          "In a loop, ask whether the new piece goes in front or at the end."]),
        ("More words for values", "These names appear in questions about code.",
         ["Boolean value: true or false.", "String: an ordered sequence of characters, such as a name.", "Concatenation: joining two strings.", "Substring: a part of a string."]),
    ],
    C: [
        ("Do two programs do the same?", "Programs that look alike can give different results, and programs that look different can give the same one. Do not judge by the look; test them.",
         ["Run both with the same value. Use a boundary value as well.", "IF and ELSE test once. Two IFs test twice, and the second test sees the new value.", "The order of two lines in a loop matters: adding and then doubling is not doubling and then adding.",
          "IF(c) { x ← true } ELSE { x ← false } is the same as x ← (c)."]),
        ("Loops and conditions by name", "Ask what decides how often the lines run.",
         ["Counted loop: a number that is set in advance.", "Condition-controlled loop: it runs until a test becomes true.", "Infinite loop: the test never becomes true.", "Logical operators: AND, OR and NOT join or reverse conditions."]),
    ],
    L: [
        ("A procedure that can be used again", "When the same lines appear several times with other numbers, turn them into one procedure.",
         ["Whatever differs from copy to copy becomes a parameter.", "RETURN hands back a value that other code can use. DISPLAY only shows it.", "Callers depend on what a procedure does, not on how. Its inside may change.",
          "Modularity: a program divided into procedures, each tested by itself."]),
        ("Libraries and their documentation", "A library holds procedures that others have written and tested. Its API says how to use them.",
         ["Read which arguments a procedure expects, and in which order.", "Read what it returns, and in which unit.", "Read what it needs, such as a list that is already sorted.", "Name the library in your own documentation."]),
        ("Walking a list by its index", "i starts at 1 and ends at LENGTH(list). Any other index is an error that ends the program.",
         ["Keep a table with i and the whole list, one row for each pass.", "list[i − 1] is the element before, list[i + 1] the one after.", "After REMOVE(list, i) the next element is at i. If i then goes up, that element is skipped."]),
    ],
    A: [
        ("Simulations", "A simulation is a simplified model of something real. It is made for one purpose and leaves out the rest.",
         ["Useful when the real thing is too slow, too rare, too costly or too dangerous to try.", "RANDOM stands for the variety of real life, so two runs may differ. Many runs give a steadier average.",
          "What is left out can bias the result.", "The result is an idea to check, not a proof."]),
        ("Slow, or impossible?", "Some problems have only slow solutions. For a few, no program can ever be right in every case.",
         ["Unreasonable time: exponential growth. A few more items, and no computer can finish.", "Heuristic: a quick method whose answer is usually good enough, but not always the best.",
          "Decidable: one algorithm gives the right yes or no for every input.", "Undecidable: no such algorithm can exist, though single cases may be easy."]),
        ("How the work grows", "Double the size of the input and see what happens to the number of steps.",
         ["No change: constant. Twice as many: linear. Four times: square. All of these are reasonable.", "If every few more items double the steps again, growth is exponential, and that is unreasonable.", "Two correct programs can differ greatly in efficiency."]),
    ],
    N: [
        ("Packets, paths and broken links", "Data travels in packets. Each carries a piece of the message and data about where it belongs.",
         ["Packets may take different paths and arrive out of order, or not at all. TCP sends lost ones again; UDP does not.", "A path is a chain of devices, each linked to the next.",
          "Redundancy: a second path. Fault tolerance: the network goes on working when one path fails.", "If every path runs through one device, that device is a weak point."]),
        ("The part that cannot be shared", "Parallel time = the sequential part + the longest share of the rest.",
         ["Speedup = sequential time ÷ parallel time.", "The sequential part sets a limit: with 20 seconds of it, no number of processors brings the time below 20.", "Steps that wait for one another gain nothing from more processors.",
          "Distributed computing uses many devices for problems too large for one."]),
    ],
    I: [
        ("Who gains, and who is left out?", "Look at an innovation from more than one side. The same effect can help one person and harm another.",
         ["Effects can go far beyond the purpose, in good ways and in bad ones.", "Digital divide: access differs with income, place and age, between countries and within a town.",
          "Computing bias: unfair results that come from the data or from rules in the code.", "To find bias, compare the results group by group."]),
        ("Whose work is it?", "What a person creates belongs to that person or to an organization, also when it is easy to copy.",
         ["Creative Commons: the creator says in advance what others may do.", "Open source: anyone may use, change and share the code.", "Open access: anyone may read the research at no charge.", "Plagiarism: presenting someone else's work as your own. Always name the source."]),
        ("Many people, one problem", "The Internet lets thousands of people work on one question.",
         ["Crowdsourcing: input, information or money from a large number of people.", "Citizen science: the public helps with research, often with their own devices.", "Single answers can be wrong, so several are compared.", "Public data lets anyone find problems and suggest solutions."]),
    ],
    S: [
        ("Small pieces add up", "One piece of data about you may be harmless. Put together, several can show where you live, when you are away and what you do.",
         ["Apps and sites can store searches, pages and places.", "What is online is hard to delete and easy to pass on.", "Check what an app may see, and refuse what it does not need.",
          "Multifactor: proofs of two kinds, from what you know, what you have and what you are."]),
        ("How attackers get in", "Ask what the attacker uses: a trick, a program or the network.",
         ["Phishing: a message that poses as someone you trust and asks for private data.", "Malware: harmful software. A virus is malware that copies itself. Keylogging records what is typed.",
          "Rogue access point: a wireless access point that nobody authorized. Data sent through it can be read.", "Updates close known holes. Links and attachments can be harmful even from a friend's address."]),
    ],
    "csp_tracing": [
        ("Numbers that the user types", "INPUT() takes the next value that the user types. Cross each value off as it is read.",
         ["x ← INPUT() replaces the old x. A value that was not stored elsewhere is lost.", "In a loop that ends at 0, check whether the 0 is counted or added.", "Compare the first pass with the last: which values are read before the loop and which inside it?"]),
    ],
    "csp_procedures": [
        ("Questions with two right answers", "The last questions of the exam have two right answers. Judge each line by itself, and write true or false beside it.",
         ["Do not stop at the first line that is right.", "For a call, put the values in place of the parameters and run the body.", "A RETURN inside an IF ends the call. The lines after it do not run."]),
    ],
}
