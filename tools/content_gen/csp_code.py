"""Program-reading questions for AP Computer Science Principles.

Programs are written in the exam's reference-sheet pseudocode: ``a ← 5``,
``IF(condition) { } ELSE { }``, ``REPEAT n TIMES``, ``REPEAT UNTIL``,
``FOR EACH item IN list``, lists that start at index 1, ``MOD``, ``DISPLAY``.
Every answer is computed here by running the same steps in Python.
"""
from __future__ import annotations

from .ap_core import Degenerate, code, numeric_values, retrying, text

TAGS = ["computer_science", "code"]
RUN = "What is displayed when the program runs?"


def listing(*lines):
    return code("\n".join(lines))


def block(header, *body):
    """A header line and its braced, indented body, as on the reference sheet."""
    return [header, "{"] + ["   " + line for line in body] + ["}"]


def shown(v):
    """A value as DISPLAY prints it, with the minus sign that the programs use."""
    return ("−" + v[1:]) if isinstance(v, str) and v[:1] == "-" and v[1:].isdigit() else str(v).replace("-", "−") if isinstance(v, int) else str(v)


_OFF = {1: "one", 2: "two", 3: "three"}


def spread(rng, right, opts, slip="Follow the program one line at a time: this is off by {}."):
    """Three of a question's own wrong answers, chosen so that the right one is as likely to be the
    smallest option as the largest or one in between, as far as they allow. A side that is one short gets
    one made-up number, one to three away. (Until v3.21 the filler was nearly always one more than the
    answer, which made "the lower of two neighbors" a way to guess.)"""
    values = numeric_values([right, *(w for w, _ in opts)])
    if values is None:
        return opts[:3]
    r = values[0]
    below = [o for o, v in zip(opts, values[1:]) if v < r]
    above = [o for o, v in zip(opts, values[1:]) if v > r]
    target = rng.randrange(4)               # how many wrong answers sit below the right one
    side, sign = (below, -1) if target - len(below) == 1 else (above, 1) if 3 - target - len(above) == 1 else (None, 0)
    if slip and side is not None and r == int(r):          # one short on that side: one made-up number fills it
        steps = [k for k in (1, 2, 3) if int(r) + sign * k not in values and (r + sign * k > 0 or r <= 0)]
        if steps:
            k = rng.choice(steps)
            side.append((shown(int(r) + sign * k), slip.format(_OFF[k])))
    feasible = [k for k in range(4) if k <= len(below) and 3 - k <= len(above)]
    if not feasible:
        raise Degenerate("fewer than three wrong answers", right, opts)
    k = min(feasible, key=lambda k: (abs(k - target), k))
    return below[:k] + above[:3 - k]


def ask(rng, stim, prompt, right, wrong, *, sub, why, tags=(), slip="Follow the program one line at a time: this is off by {}."):
    """Multiple choice on a program. Duplicate wrong answers are dropped."""
    right = shown(right)
    seen, opts = {right}, []
    for w, note in wrong:
        w = shown(w)
        if w not in seen:
            seen.add(w)
            opts.append((w, note))
    kept = spread(rng, right, opts, slip)
    if len(kept) < 3:
        raise Degenerate(prompt, right, wrong)
    return text(rng, prompt, right, kept, sub=sub, why=why, est=90, tags=TAGS + list(tags), stim=stim)


def ask_about(rng, prompt, right, wrong, *, sub, why, tags=(), gap=2):
    """Multiple choice for an "about how many" question. A choice one away
    from the right number could be defended as "about" right, so every wrong
    choice is at least ``gap`` away and no arithmetic slip is added. As in
    by_rank, the right answer's rank among the four is spread."""
    r, seen, below, above = int(right), {int(right)}, [], []
    for w, note in wrong:
        if w > 0 and w not in seen and abs(w - r) >= gap:
            seen.add(w)
            (below if w < r else above).append((f"{w:,}", note))
    target = rng.randrange(4)               # how many wrong answers sit below the right one
    feasible = [k for k in range(4) if k <= len(below) and 3 - k <= len(above)]
    if not feasible:
        raise Degenerate(prompt, right, wrong)
    k = min(feasible, key=lambda k: (abs(k - target), k))
    return text(rng, prompt, f"{r:,}", below[:k] + above[:3 - k], sub=sub, why=why, est=90, tags=TAGS + list(tags))


# --------------------------------------------------------------------------- variables

@retrying
def cp_assign(rng, d):
    """Assignment: values change in order, and MOD gives a remainder."""
    if d == "easy":
        a, b = rng.randint(4, 12), rng.randint(2, 9)
        if a == b:
            a += 3
        form = rng.choice(["add", "sub", "mul", "mix"])
        if form == "add":
            line, var, val, trace = "a ← a + b", "a", a + b, f"a becomes {a} + {b} = {a + b}"
        elif form == "sub":
            a, b = max(a, b) + 2, min(a, b)
            line, var, val, trace = "b ← a − b", "b", a - b, f"b becomes {a} − {b} = {a - b}"
        elif form == "mul":
            line, var, val, trace = "a ← a * b", "a", a * b, f"a becomes {a} × {b} = {a * b}"
        else:
            line, var, val, trace = "b ← b * 2 + a", "b", b * 2 + a, f"b becomes {b} × 2 + {a} = {b * 2 + a}"
        stim = listing(f"a ← {a}", f"b ← {b}", line, f"DISPLAY({var})")
        return ask(rng, stim, RUN, val,
                   [(a if var == "a" else b, f"That is the first value of {var}; the third line replaces it."),
                    (b if var == "a" else a, "That is the other variable."),
                    (a + b if form != "add" else a * b, "Check the operator in the third line."),
                    (abs(a - b) if form != "sub" else a + b, "Check the operator in the third line."),
                    (val + (a if var == "a" else b), f"The arrow replaces the old value of {var}; it does not add to it."),
                    ({"add": a + 2 * b, "sub": b - a, "mul": a * b * b, "mix": b * (2 + a)}[form],
                     {"add": "b is added once.", "sub": "The third line takes b away from a, not a away from b.", "mul": "a is multiplied by b once.",
                      "mix": "Multiply b by 2 first, then add a."}[form])],
                   sub="assignment", tags=["assignment"], why=f"After the first two lines a is {a} and b is {b}. Then {trace}.")
    if d == "medium":
        x, y = rng.sample(range(2, 15), 2)
        kind = rng.choice(["badswap", "swap", "stale1", "stale2"])
        if kind == "badswap":
            stim = listing(f"x ← {x}", f"y ← {y}", "x ← y", "y ← x", "DISPLAY(x)", "DISPLAY(y)")
            return ask(rng, stim, RUN, f"{y} {y}",
                       [(f"{y} {x}", "By the time y ← x runs, x already holds the value of y, so nothing is swapped."),
                        (f"{x} {y}", "The third line changes x."), (f"{x} {x}", "x takes y's value, not the reverse.")],
                       sub="assignment", tags=["swap"],
                       why=f"x ← y makes x {y}. Then y ← x copies that {y} back into y. Both are {y}; the old value of x is lost.")
        if kind == "swap":
            stim = listing(f"x ← {x}", f"y ← {y}", "temp ← x", "x ← y", "y ← temp", "DISPLAY(x)", "DISPLAY(y)")
            return ask(rng, stim, RUN, f"{y} {x}",
                       [(f"{y} {y}", "temp keeps the old value of x, so y receives it."),
                        (f"{x} {y}", "The values are exchanged."), (f"{x} {x}", "x takes y's value in the fourth line.")],
                       sub="assignment", tags=["swap"],
                       why=f"temp holds {x}. x becomes {y}. y becomes temp, {x}. The two values have been swapped.")
        if kind == "stale1":
            stim = listing(f"a ← {x}", f"b ← {y}", "a ← a + b", "b ← a + b", "DISPLAY(b)")
            return ask(rng, stim, RUN, x + 2 * y,
                       [(x + y, "The fourth line uses the new value of a."), (2 * x + y, "The fourth line adds the new a to b, which is still its first value."),
                        (y, "The fourth line replaces b."), (2 * (x + y), "The fourth line adds b, which is still its first value, not the new a again."),
                        (x, "That is the first value of a."), (x + 3 * y, "b is added once in each of the two lines.")],
                       sub="assignment", tags=["sequence"], why=f"a becomes {x} + {y} = {x + y}. Then b becomes {x + y} + {y} = {x + 2 * y}.")
        stim = listing(f"a ← {x}", f"b ← {y}", "b ← b + 1", "a ← a * b", "DISPLAY(a)")
        return ask(rng, stim, RUN, x * (y + 1),
                   [(x * y, "b was increased before the multiplication."), (x * y + 1, "The 1 is added to b before a is multiplied by it."),
                    (x + y + 1, "The fourth line multiplies."), (x, "The fourth line replaces a."),
                    ((x + 1) * (y + 1), "The third line changes b only."), (x * (y + 2), "The 1 is added to b once.")],
                   sub="assignment", tags=["sequence"], why=f"b becomes {y + 1}. Then a becomes {x} × {y + 1} = {x * (y + 1)}.")
    n_, dv = rng.randint(11, 47), rng.choice([3, 4, 5, 6, 7])
    if n_ % dv == 0:
        n_ += 1
    r, q = n_ % dv, n_ // dv
    expr, f, how = rng.choice([("q + r", lambda q, r: q + r, f"{q} + {r}"), ("q * r", lambda q, r: q * r, f"{q} × {r}"),
                               ("r * 2 + q", lambda q, r: r * 2 + q, f"{r} × 2 + {q}"), ("q − r", lambda q, r: q - r, f"{q} − {r}"),
                               ("(q + r) MOD 4", lambda q, r: (q + r) % 4, f"({q} + {r}) MOD 4")])
    val = f(q, r)
    stim = listing(f"n ← {n_}", f"r ← n MOD {dv}", f"q ← (n − r) / {dv}", f"DISPLAY({expr})")
    if expr.endswith("MOD 4"):
        wrong = [(v, f"{q} + {r} is {q + r}, and {q + r} MOD 4 is what is left after the 4s are taken out: {val}.") for v in range(4)]
    else:
        wrong = [(f(r, q), f"r is the remainder, {r}, and q is the quotient, {q}, not the other way around."),
                 (f(q, dv - r), f"{n_} MOD {dv} is what is left after {q} × {dv} is taken from {n_}: {r}."),
                 (f(q + 1, r), f"{dv} goes into {n_} only {q} time{'s' if q > 1 else ''}, so q is {q}."),
                 (f(q, r + 1), f"{n_} − {q} × {dv} = {r}, so r is {r}."), (f(q - 1, r), f"({n_} − {r}) / {dv} is {q}, so q is {q}."),
                 (n_, "The last line displays a value computed from q and r, not n."),
                 (q, "That is q alone."), (r, "That is r alone.")]
    return ask(rng, stim, RUN, val, wrong, sub="modulus", tags=["mod"],
               why=f"{n_} MOD {dv} is the remainder, {r}. Then q = ({n_} − {r}) / {dv} = {q}. {how} = {shown(val)}.")


# --------------------------------------------------------------------------- selection

@retrying
def cp_cond(rng, d):
    """IF and ELSE, nested conditions, AND / OR / NOT."""
    if d == "easy":
        t = rng.choice([10, 20, 25, 50])
        x = t + rng.choice([-8, -5, -3, 0, 3, 5, 8])
        a, b = rng.randint(2, 6), rng.randint(2, 6)
        op, test = rng.choice([(">", x > t), ("≥", x >= t), ("<", x < t)])
        res = x - a if test else x + b
        stim = listing(f"x ← {x}", *block(f"IF(x {op} {t})", f"x ← x − {a}"), *block("ELSE", f"x ← x + {b}"), "DISPLAY(x)")
        return ask(rng, stim, RUN, res,
                   [(x + b if test else x - a, f"Check the condition: {x} {op} {t} is {'true' if test else 'false'}."),
                    (x, "One of the two branches changes x."), (x - a + b, "Only one branch runs, never both."),
                    (t - a if test else t + b, f"The branch changes x, which is {x}; {t} is only the value it is compared with."),
                    (x + a if test else x - b, "Check whether that branch adds or subtracts."),
                    (a if test else b, "DISPLAY(x) shows the new value of x, not the amount by which it changed."),
                    (t, f"{t} is the value x is compared with; the program displays x."),
                    (x - a - b if test else x + a + b, "Only one branch runs, never both.")],
                   sub="conditionals", tags=["if_else"],
                   why=f"{x} {op} {t} is {'true' if test else 'false'}, so the {'IF' if test else 'ELSE'} block runs and x becomes {res}.")
    if d == "medium":
        var, lo, hi, names = rng.choice([("temp", 60, 85, ("hot", "warm", "cool")), ("score", 70, 90, ("gold", "silver", "bronze")),
                                         ("speed", 30, 55, ("fast", "steady", "slow")), ("age", 13, 20, ("adult", "teen", "child"))])
        strict = rng.random() < 0.5
        v = rng.choice([lo, hi, lo - 1, hi + 1, lo + 1, hi - 1, (lo + hi) // 2])
        op = ">" if strict else "≥"
        above = (lambda a, b: a > b) if strict else (lambda a, b: a >= b)
        out = names[0] if above(v, hi) else names[1] if above(v, lo) else names[2]
        stim = listing(f"{var} ← {v}", *block(f"IF({var} {op} {hi})", f'DISPLAY("{names[0]}")'),
                       *block("ELSE", *block(f"IF({var} {op} {lo})", f'DISPLAY("{names[1]}")'), *block("ELSE", f'DISPLAY("{names[2]}")')))
        notes = {names[0]: f"{v} {op} {hi} is false, so the first block does not run.",
                 names[1]: f"{v} {op} {hi} is true, so the ELSE block, with the second IF, never runs." if out == names[0]
                 else f"{v} {op} {lo} is false, so the second IF's block does not run.",
                 names[2]: f"The last block runs only if both conditions are false, and {v} {op} {hi if out == names[0] else lo} is true."}
        return ask(rng, stim, RUN, out,
                   [(nm, notes[nm]) for nm in names if nm != out]
                   + [(f"{names[0]} {names[1]}", "The second IF is inside the ELSE, so at most one word is displayed.")],
                   sub="conditionals", tags=["nested_if"],
                   why=f"{v} {op} {hi} is {'true' if above(v, hi) else 'false'}" +
                       ("" if above(v, hi) else f"; {v} {op} {lo} is {'true' if above(v, lo) else 'false'}") + f". The program displays {out}.")
    x = rng.randint(6, 30)
    steps, cur = [f"x ← {x}"], x
    notes = []
    m1 = rng.choice([2, 3])
    if cur % m1 == 0:
        new = cur // m1
        notes.append(f"{cur} MOD {m1} = 0, so x becomes {new}")
    else:
        new = cur
        notes.append(f"{cur} MOD {m1} is not 0, so x stays {cur}")
    steps += block(f"IF(x MOD {m1} = 0)", f"x ← x / {m1}")
    skip1 = cur
    cur = new
    lim = rng.choice([5, 8, 10])
    add, mul = rng.randint(2, 6), rng.choice([2, 3])
    steps += block(f"IF((x > {lim}) OR (x MOD 2 = 1))", f"x ← x + {add}") + block("ELSE", f"x ← x * {mul}")
    test = cur > lim or cur % 2 == 1
    final = cur + add if test else cur * mul
    notes.append(f"the OR condition is {'true' if test else 'false'}, so x becomes {final}")
    steps.append("DISPLAY(x)")
    other = cur * mul if test else cur + add
    t0 = skip1 > lim or skip1 % 2 == 1
    return ask(rng, listing(*steps), RUN, final,
               [(other, f"{'Both parts' if cur > lim and cur % 2 else 'One part'} of the OR {'are' if cur > lim and cur % 2 else 'is'} true for {cur}, so the first block runs."
                 if test else f"Neither part of the OR is true for {cur}, so the ELSE block runs."),
                (skip1 + add if t0 else skip1 * mul, "Apply the first IF before testing the second."),
                (cur, "The second IF always changes x, in one branch or the other."),
                (cur + add + cur * mul, "Only one of the IF and ELSE blocks runs."),
                (cur + add if t0 else cur * mul, "Test the second condition with the value x has after the first IF."),
                ((cur + add) * mul, "Only one of the IF and ELSE blocks runs."),
                (cur - add if test else cur + mul,
                 f"That block adds {add} to x; it does not subtract it." if test else f"The ELSE block multiplies x by {mul}; it does not add {mul}."),
                (add if test else mul, "DISPLAY(x) shows the new value of x, not the number used to change it.")],
               sub="conditionals", tags=["logic"], why="First, " + "; then ".join(notes) + ".")


# --------------------------------------------------------------------------- iteration

@retrying
def cp_loop(rng, d):
    """REPEAT n TIMES and REPEAT UNTIL."""
    if d == "easy":
        s, k, n_ = rng.choice([0, 0, 2, 5, 10]), rng.randint(2, 6), rng.randint(3, 6)
        val = s + n_ * k
        stim = listing(f"total ← {s}", *block(f"REPEAT {n_} TIMES", f"total ← total + {k}"), "DISPLAY(total)")
        return ask(rng, stim, RUN, val,
                   [(s + k, "The addition happens once for each repetition."), (s + (n_ - 1) * k, f"The block runs {n_} times, not {n_ - 1}."),
                    (s + (n_ + 1) * k, f"The block runs {n_} times, not {n_ + 1}."), (n_ * k if s else n_ + k, "Start from the first value of total and add once per repetition."),
                    ((s + k) * n_, f"Each repetition adds {k} to total; nothing is multiplied.")],
                   sub="loops", tags=["repeat_n"], why=f"total starts at {s} and gains {k} on each of {n_} repetitions: {s} + {n_} × {k} = {val}.")
    if d == "medium":
        if rng.random() < 0.5:
            x, step, lim = rng.randint(1, 6), rng.choice([3, 4, 5, 7]), rng.choice([15, 20, 24, 30])
            vals = [x]
            while vals[-1] < lim:
                vals.append(vals[-1] + step)
            stim = listing(f"x ← {x}", *block(f"REPEAT UNTIL(x ≥ {lim})", f"x ← x + {step}"), "DISPLAY(x)")
            return ask(rng, stim, RUN, vals[-1],
                       [(lim, "x moves in steps and may pass the limit before the loop stops."), (vals[-2], f"{vals[-2]} is still below {lim}, so the loop runs once more."),
                        (vals[-1] + step, "The loop stops as soon as the condition is true."), (len(vals) - 1, "That is how many times the loop ran, not the value of x."),
                        (-(-lim // step) * step, f"x starts at {x}, not at 0."), (x + step, "The block repeats until the condition is true, not once.")],
                       sub="loops", tags=["repeat_until"],
                       why=f"x takes the values {', '.join(map(str, vals))}. {vals[-1]} is the first that is at least {lim}, so the loop stops.")
        x, n_ = rng.choice([1, 2, 3]), rng.randint(3, 5)
        stim = listing(f"x ← {x}", "count ← 0", *block(f"REPEAT {n_} TIMES", "x ← x * 2", "count ← count + 1"), "DISPLAY(x + count)")
        val = x * 2 ** n_ + n_
        return ask(rng, stim, RUN, val,
                   [(x * 2 * n_ + n_, f"Each repetition doubles the newest x; it does not add another {2 * x}."),
                    (x * 2 ** n_, "count has also been added."), (x * 2 ** (n_ - 1) + n_ - 1, f"The block runs {n_} times."),
                    (x * 2 ** n_ + 1, "count increases once per repetition."),
                    (x * 2 ** (n_ + 1) + n_ + 1, f"The block runs {n_} times, not {n_ + 1}."),
                    ((x * 2) ** n_ + n_, "x is doubled on each repetition; it is not raised to a power.")],
                   sub="loops", tags=["repeat_n"], why=f"After {n_} doublings x is {x} × 2^{n_} = {x * 2 ** n_}, and count is {n_}. Their sum is {val}.")
    if rng.random() < 0.5:
        k = rng.randint(3, 6)
        n_ = 2 ** k * rng.choice([1, 1, 3])
        vals, c = [n_], 0
        while vals[-1] > 1 and vals[-1] % 2 == 0:
            vals.append(vals[-1] // 2)
            c += 1
        stop = vals[-1]
        cond = "n ≤ 1" if stop == 1 else "n MOD 2 = 1"
        stim = listing(f"n ← {n_}", "count ← 0", *block(f"REPEAT UNTIL({cond})", "n ← n / 2", "count ← count + 1"), "DISPLAY(count)")
        return ask(rng, stim, RUN, c,
                   [(c + 1, "The loop does not run again once the condition is true."), (c - 1, "Count every pass, including the last."),
                    (n_ // 2, "n is halved each time; count rises by 1 each time."), (stop, "That is the final value of n, not of count.")],
                   sub="loops", tags=["repeat_until"],
                   why=f"n takes the values {', '.join(map(str, vals))}. That is {c} halvings, so count is {c}.")
    a, b, extra = rng.randint(2, 4), rng.randint(2, 5), rng.choice([0, 1, 2])
    body = block(f"REPEAT {b} TIMES", "count ← count + 1")
    outer = body + ([f"count ← count + {extra}"] if extra else [])
    stim = listing("count ← 0", *block(f"REPEAT {a} TIMES", *outer), "DISPLAY(count)")
    val = a * (b + extra)
    return ask(rng, stim, RUN, val,
               [(a + b + extra, "The inner loop runs in full on every pass of the outer loop; multiply."),
                (a * b + extra, "The line after the inner loop is also inside the outer loop.") if extra else
                ((a - 1) * b, f"The outer loop runs {a} times, not {a - 1}."),
                (b + extra if extra else b, "The outer loop repeats the whole inner loop."),
                *([(a * b * (1 + extra), "The line after the inner loop is outside it, so it runs once on each outer pass."),
                   (a * b, "The line after the inner loop adds to count too.")] if extra else []),
                (a * (b + 1 + extra), f"The inner loop runs {b} times on each pass, not {b + 1}."),
                ((a + 1) * (b + extra), f"The outer loop runs {a} times, not {a + 1}.")],
               sub="loops", tags=["nested_loops"],
               why=f"Each outer pass adds {b}" + (f" + {extra}" if extra else "") + f" to count, and there are {a} passes: {val}.")


# --------------------------------------------------------------------------- lists

def _show(xs):
    return "[" + ", ".join(map(str, xs)) + "]"


@retrying
def cp_list(rng, d):
    """Lists start at index 1; APPEND, INSERT, REMOVE, LENGTH, FOR EACH."""
    xs = rng.sample(range(2, 40), 6)
    counting = d == "medium" and rng.random() < 0.3       # asks for LENGTH: the number of elements varies
    if not counting:
        xs = xs[:5]
    if d == "easy":
        i = rng.randint(2, 4)
        if rng.random() < 0.5:
            stim = listing(f"nums ← {_show(xs)}", f"DISPLAY(nums[{i}])")
            others = [(xs[i], "The first element has index 1, not 0."), (i, "That is the index, not the element stored there."),
                      (xs[-i], "Count from the left end of the list, not the right.")]
            others += [(x, f"That element is at index {k}.") for k, x in enumerate(xs, 1) if x != xs[i - 1]]
            return ask(rng, stim, RUN, xs[i - 1], others,
                       sub="lists", tags=["index"], why=f"Indexes start at 1, so nums[{i}] is element number {i} from the left: {xs[i - 1]}.")
        stim = listing(f"nums ← {_show(xs)}", f"nums[{i}] ← nums[1] + nums[{i}]", f"DISPLAY(nums[{i}])")
        return ask(rng, stim, RUN, xs[0] + xs[i - 1],
                   [(xs[1] + xs[i], "The first element has index 1, not 0."), (xs[i - 1], "The second line replaces that element with a sum."),
                    (xs[0] + xs[i], "Use the element at index " + str(i) + ", counting from 1."),
                    (xs[1] + xs[i - 1], "nums[1] is the first element."), (xs[0], "The second line stores a sum, not nums[1] alone."),
                    (xs[0] + xs[i - 1] + xs[1] if i > 2 else 2 * xs[0], "Only the elements at the two indexes shown are added."),
                    (1 + i, "Add the elements stored at those indexes, not the indexes.")],
                   sub="lists", tags=["index"], why=f"nums[1] is {xs[0]} and nums[{i}] is {xs[i - 1]}. Their sum, {xs[0] + xs[i - 1]}, is stored at index {i}.")
    if d == "medium":
        xs = xs[:rng.randint(3, 6)] if counting else xs[:4]
        v1, v2 = rng.sample(range(41, 60), 2)
        ins, rem = rng.randint(1, 3), rng.randint(2, 5)
        good = xs + [v1]
        good.insert(ins - 1, v2)
        kept = list(good)                                    # REMOVE forgotten
        del good[rem - 1]
        zero = xs + [v1]                                     # the same steps with indexes counted from 0
        zero.insert(ins, v2)
        del zero[min(rem, len(zero) - 1)]
        over = xs + [v1]                                     # INSERT taken to replace an element
        over[ins - 1] = v2
        del over[min(rem, len(over)) - 1]
        front = [v1] + xs                                    # APPEND taken to add at the front
        front.insert(ins - 1, v2)
        del front[rem - 1]
        stim = listing(f"items ← {_show(xs)}", f"APPEND(items, {v1})", f"INSERT(items, {ins}, {v2})", f"REMOVE(items, {rem})",
                       "DISPLAY(LENGTH(items))" if counting else "DISPLAY(items)")
        why = (f"APPEND gives {_show(xs + [v1])}. INSERT at index {ins} shifts later elements right. REMOVE deletes the element at "
               f"index {rem}, leaving {_show(good)}.")
        if counting:
            return ask(rng, stim, RUN, len(good),
                       [(len(good) + 1, "REMOVE takes one element out."), (len(good) - 1, "INSERT adds an element; it does not replace one."),
                        (len(good) - 2, "APPEND and INSERT each add an element, and only one is removed."), (len(good) + 2, "REMOVE takes one element out; it does not add one."),
                        (rem, "That is the index given to REMOVE, not the length of the list.")], sub="lists", tags=["list_operations"], why=why + f" That list has {len(good)} elements.")
        return ask(rng, stim, RUN, _show(good),
                   [(_show(zero), "Indexes start at 1, not 0."), (_show(over), "INSERT shifts the later elements; it does not replace one."),
                    (_show(front), "APPEND adds at the end of the list."), (_show(kept), "REMOVE deletes the element at the given index.")],
                   sub="lists", tags=["list_operations"], why=why)
    kind = rng.choice(["sum_even", "count_big", "max", "last"])
    k = sorted(xs)[rng.randint(0, 3)] if kind == "count_big" else sorted(xs)[2]
    if kind == "sum_even":
        evens = [x for x in xs if x % 2 == 0]
        if not 2 <= len(evens) <= 3:
            raise Degenerate("two or three even numbers")
        val = sum(evens)
        stim = listing(f"nums ← {_show(xs)}", "total ← 0", *block("FOR EACH n IN nums", *block("IF(n MOD 2 = 0)", "total ← total + n")), "DISPLAY(total)")
        return ask(rng, stim, RUN, val,
                   [(sum(x for x in xs if x % 2), "n MOD 2 = 0 is true for even numbers."), (sum(xs), "Only elements that pass the IF are added."),
                    (len(evens), "The program adds the elements themselves; it does not count them."),
                    (xs[1] + xs[3], "n is an element of the list, not its position."),
                    (max(evens), "total gains every even element, not only the largest."), (evens[-1], "total gains each even element; it is not replaced by it.")],
                   sub="lists", tags=["traversal"], why=f"The even elements are {', '.join(map(str, evens))}; their sum is {val}.")
    if kind == "count_big":
        big = [x for x in xs if x > k]
        val = len(big)
        stim = listing(f"nums ← {_show(xs)}", "count ← 0", *block("FOR EACH n IN nums", *block(f"IF(n > {k})", "count ← count + 1")), "DISPLAY(count)")
        return ask(rng, stim, RUN, val,
                   [(val + 1, f"{k} itself is not greater than {k}."), (sum(big), "count rises by 1 for each such element; the elements are not added."),
                    (len(xs) - val - 1, "Count the elements greater than the limit, not those below it."), (len(xs), "Only elements that pass the IF are counted."),
                    (big[0], "count holds a number of elements, not an element."), (0, "count starts at 0 and rises for every element that passes the IF.")],
                   sub="lists", tags=["traversal"], why=f"The elements greater than {k} are {', '.join(map(str, big))}, so count ends as {val}." if val > 1
                   else f"The only element greater than {k} is {big[0]}, so count ends as 1.")
    if kind == "max":
        stim = listing(f"nums ← {_show(xs)}", "best ← nums[1]", *block("FOR EACH n IN nums", *block("IF(n > best)", "best ← n")), "DISPLAY(best)")
        top = max(xs)
        first_up = next((x for x in xs if x > xs[0]), top)
        return ask(rng, stim, RUN, top,
                   [(xs[0], "Later elements larger than the first replace it."), (xs[-1], "best changes only when a larger element is found."),
                    (first_up, f"best goes on changing after {first_up}, because a larger element follows."), (min(xs), "best is replaced only by a larger element."),
                    (sum(xs), "best is replaced by a larger element; nothing is added to it."),
                    (top + xs[0], "best is replaced by a larger element; nothing is added to it."),
                    (xs.index(top) + 1, "That is the position of the largest element; the program stores the element.")],
                   sub="lists", tags=["traversal"], why=f"best always holds the largest element seen so far, so it ends as {top}.")
    low = [x for x in xs if x < k]                  # two elements: k is the third smallest
    val, first = low[-1], low[0]
    stim = listing(f"nums ← {_show(xs)}", "found ← 0", *block("FOR EACH n IN nums", *block(f"IF(n < {k})", "found ← n")), "DISPLAY(found)")
    return ask(rng, stim, RUN, val,
               [(first, "The loop does not stop at the first match; later matches replace it."), (len(low), "found stores an element, not a count."),
                (0, f"found is replaced as soon as an element below {k} is reached."), (sum(low), "Each match replaces found; nothing is added to it."),
                *([(xs[-1], f"The last element is stored only if it is below {k}.")] if xs[-1] >= k else []),
                (k, f"{k} is not less than {k}, so it is never stored."),
                *([(xs[0], f"{xs[0]} is not below {k}, so it is never stored.")] if xs[0] >= k else [])],
               sub="lists", tags=["traversal"], why=f"found is replaced by every element below {k}; the last such element in the list is {val}.")


# --------------------------------------------------------------------------- procedures

@retrying
def cp_proc(rng, d):
    """Procedures: parameters, arguments and returned values."""
    if d == "easy":
        k, c = rng.randint(2, 5), rng.randint(1, 6)
        a, b = rng.sample(range(2, 9), 2)
        name = rng.choice(["scale", "adjust", "boost", "convert"])
        f = lambda v: v * k + c
        stim = listing(*block(f"PROCEDURE {name}(n)", f"RETURN(n * {k} + {c})"), f"DISPLAY({name}({a}) + {name}({b}))")
        return ask(rng, stim, RUN, f(a) + f(b),
                   [(f(a + b), f"The procedure is called twice, once with {a} and once with {b}; add the two results."),
                    (f(a), "Add the result of the second call."), ((a + b) * k, f"Each call also adds {c}."), (f(a) * f(b), "The two results are added, not multiplied."),
                    ((a + b) * (k + c), "Inside the procedure the multiplication is done before the addition."), (f(b), "Add the result of the first call.")],
                   sub="procedures", tags=["procedure_call"], why=f"{name}({a}) returns {a} × {k} + {c} = {f(a)}; {name}({b}) returns {f(b)}. The sum is {f(a) + f(b)}.")
    if d == "medium":
        t, down, up = rng.choice([10, 12, 15, 20]), rng.randint(2, 5), rng.randint(2, 6)
        p, q = t + rng.randint(1, 8), t - rng.randint(0, 6)
        f = lambda v: v - down if v > t else v + up
        stim = listing(*block("PROCEDURE settle(n)", *block(f"IF(n > {t})", f"RETURN(n − {down})"), f"RETURN(n + {up})"),
                       f"DISPLAY(settle({p}) + settle({q}))")
        return ask(rng, stim, RUN, f(p) + f(q),
                   [(p - down + q - down, f"{q} is not greater than {t}, so that call skips the IF block."), (p + up + q + up, f"{p} is greater than {t}, so that call returns inside the IF block."),
                    (p + q, "Each call returns its argument plus or minus a number, not the argument itself."), (f(p), "The result of the second call is added."), (p - down + up + q + up, "A procedure stops at the first RETURN it reaches."),
                    (p - down + q, "The second call also returns a changed value."), (p + up + q - down, f"The IF block runs when n is greater than {t}, not when it is smaller.")],
                   sub="procedures", tags=["return"], why=f"settle({p}) returns {p} − {down} = {f(p)}. settle({q}) skips the IF and returns {q} + {up} = {f(q)}. Sum: {f(p) + f(q)}.")
    if rng.random() < 0.5:
        k, c, x = rng.randint(2, 4), rng.randint(1, 5), rng.randint(2, 6)
        f = lambda v: v * k - c
        stim = listing(*block("PROCEDURE step(n)", f"RETURN(n * {k} − {c})"), f"x ← {x}", "DISPLAY(step(step(x)))")
        return ask(rng, stim, RUN, f(f(x)),
                   [(f(x), "The result of the inner call is passed to step a second time."), (f(x) * 2, "The second call applies the rule to the first result; it does not double it."),
                    (x * k * k - c, "The subtraction happens inside each call, before the next multiplication."), (f(f(x)) + c, "Subtract inside both calls."),
                    (x * k * k, f"Each call also subtracts {c}."), (f(f(x)) - c, f"step is called twice, so {c} is subtracted twice, once in each call.")],
                   sub="procedures", tags=["composition"], why=f"step({x}) = {x} × {k} − {c} = {f(x)}. step({f(x)}) = {f(x)} × {k} − {c} = {f(f(x))}.")
    m, x, y = rng.randint(2, 4), rng.randint(3, 9), rng.randint(10, 20)
    f = lambda a, b: a - b * m
    stim = listing(*block("PROCEDURE gap(a, b)", f"RETURN(a − b * {m})"), f"x ← {x}", f"y ← {y}", "DISPLAY(gap(y, x))")
    return ask(rng, stim, RUN, f(y, x),
               [(f(x, y), "Arguments are matched to parameters by position: a receives y and b receives x."), ((y - x) * m, "Multiplication is done before subtraction."),
                (y - x, f"b is multiplied by {m} first."), (x * m, f"That is only the part that is taken away from a."),
                (y - x - m, f"b is multiplied by {m}; {m} is not subtracted.")],
               sub="procedures", tags=["parameters"], why=f"a receives {y} and b receives {x}. {y} − {x} × {m} = {shown(f(y, x))}.")


# --------------------------------------------------------------------------- searching

@retrying
def cp_search(rng, d):
    """Linear and binary search: how many elements are examined."""
    if d == "easy":
        xs = rng.sample(range(10, 99), rng.randint(6, 9))
        p = rng.randint(2, len(xs) - 1)
        back = len(xs) - p + 1
        return ask(rng, None, f"A linear search looks through the list {_show(xs)} from left to right for the value {xs[p - 1]} "
                              f"and stops when it finds it. How many elements does it examine in all?", p,
                   [(p - 1, "The element that matches is also examined."), (len(xs), "The search stops when it finds the value."),
                    (back, "That counts from the right end; the search starts at the left."), (p + 1, "The search stops at the match and does not look at the next element."),
                    (1, "A linear search cannot go straight to the match; it looks at every element before it too."),
                    (len(xs) - p, "That is how many elements the search never reaches.")],
                   sub="search", tags=["linear_search"], slip=None, why=f"{xs[p - 1]} is element number {p} from the left, so {p} elements are examined.")
    sizes = {7: 3, 15: 4, 31: 5, 63: 6, 100: 7, 127: 7, 500: 9, 1000: 10}
    if d == "medium":
        size, need = rng.choice(list(sizes.items()))
        thing = rng.choice(["names", "ID numbers", "words", "prices"])
        return ask_about(rng, f"A binary search is run on a sorted list of {size:,} {thing}. In the worst case, about how many "
                              f"elements must it examine?", need,
                         [(1, "One check finds the target only when it happens to sit in the middle."),
                          (2, f"Two checks cut {size:,} elements down to about {size // 4:,}, which is still too many to be sure."),
                          (need // 2, "Halve the list again and again; do not halve the number of checks."),
                          (size, "That is the worst case for a linear search; binary search halves the list each time."),
                          (size // 2, "Each check removes half of what remains, again and again, not once."),
                          (need * 2, "Count how many times the list can be halved before one element is left."),
                          (size // 4, "Each check removes half of what remains, again and again, not twice.")],
                         sub="search", tags=["binary_search"],
                   why=f"Each check halves the part still to be searched. {size:,} can be halved about {need} times before nothing is left, so about {need} checks.")
    size, need = rng.choice([(1000, 10), (500, 9), (100, 7), (63, 6), (31, 5)])
    times, extra = rng.choice([(2, 1), (4, 2), (8, 3)])
    if rng.random() < 0.5:
        return ask(rng, None, f"A binary search needs at most {need} checks on a sorted list of {size:,} items. How many checks "
                              f"does it need at most on a sorted list {'twice' if times == 2 else f'{times} times'} as long?", need + extra,
                   [(need * times, "Each doubling of the list adds one check; it does not multiply the checks."), (need, "A longer list needs a few more checks."),
                    (need + times, f"A list {'twice' if times == 2 else f'{times} times'} as long is {extra} doubling{'s' if extra > 1 else ''}, so add {extra}."), (need * 2, "Each doubling of the list adds one check."),
                    (need - extra, "A longer list needs more checks, not fewer."),
                    *([(need + 1, f"{times} times as long is {extra} doublings, and each one adds a check.")] if extra > 1 else [])],
                   sub="search", tags=["binary_search"], slip=None, why=f"Doubling a sorted list adds one check. {'Twice' if times == 2 else f'{times} times'} as long is {extra} doubling{'s' if extra > 1 else ''}: {need} + {extra} = {need + extra}.")
    c = lambda v: f"{v:,}"
    return ask(rng, None, f"A sorted list holds {size:,} items. A binary search of it examines at most {need} items. In the worst case, "
                          f"how many more items than that does a linear search of the same list examine?", c(size - need),
               [(c(size // 2), "In its worst case a linear search examines every item, not half of them."), (c(need), "That is how many items the binary search examines, not how many more the linear search does."),
                (c(size - need * 2), f"Take away the binary search's {need} items once."),
                (c(size - 1), f"The binary search examines up to {need} items, not 1."),
                (c(size), "That is the linear search's own worst case; take away the binary search's."),
                (c(size + need), "The question asks for the difference between the two counts, not their sum.")],
               sub="search", tags=["binary_search"], slip=None,
               why=f"In the worst case a linear search examines all {size:,} items. That is {size:,} − {need} = {size - need:,} more than the binary search's {need}.")


# --------------------------------------------------------------------------- binary numbers

def _powers(v):
    """The place values that make up v, largest first."""
    return [2 ** i for i in range(v.bit_length() - 1, -1, -1) if v >> i & 1]


def _add(parts):
    return " + ".join(map(str, parts))


@retrying
def cp_binary(rng, d):
    """Binary and decimal, and how many values a number of bits can hold."""
    if d == "easy":
        v = rng.randint(3, 31)
        b = bin(v)[2:]
        ones = _powers(v)
        return ask(rng, None, f"What is the decimal value of the binary number {b}?", v,
                   [(int(b[::-1], 2), "The ones place is at the right; place values double moving left."),
                    (b.count("1"), "Add the place values of the 1s, not the number of 1s."),
                    (v + 1, "The digit in the ones place is 0, so nothing is added for it.") if v % 2 == 0 else (v - 1, "The 1 in the ones place counts too."),
                    (v * 2, "The rightmost place is worth 1, not 2."),
                    (sum(i + 1 for i, ch in enumerate(reversed(b)) if ch == "1"), "Place values double from the right: 1, 2, 4, 8, 16. They do not go 1, 2, 3, 4, 5."),
                    (len(b), "That is how many digits the binary number has, not its value."),
                    (2 ** len(b) - 1, f"That is the value of {'1' * len(b)}; a 0 adds nothing."),
                    (v + 2 ** len(b), f"The leftmost of {len(b)} digits is worth {2 ** (len(b) - 1)}, not {2 ** len(b)}.")],
                   sub="binary", tags=["binary"], slip=None, why=f"From the right, the places are worth {', '.join(str(2 ** i) for i in range(len(b)))}. "
                   + (f"The 1s stand for {_add(ones)} = {v}." if len(ones) > 1 else f"The only 1 stands for {v}."))
    if d == "medium":
        v = rng.randint(20, 200)
        b = bin(v)[2:]
        swaps = [b[:i] + b[i + 1] + b[i] + b[i + 2:] for i in range(1, len(b) - 1) if b[i] != b[i + 1]]
        near = rng.choice(swaps) if swaps else None
        pool = [(b[:-1] + ("0" if b[-1] == "1" else "1"), f"Check the ones place: {v} is {'odd' if v % 2 else 'even'}."),
                (bin(v // 2)[2:], f"That is {v // 2}, about half of {v}: one digit is missing at the right."),
                (bin(v)[2:] + "0", f"That is {2 * v}. A 0 added at the right doubles the number.")]
        if near:
            pool.append((near, f"Add the place values: {_add(_powers(int(near, 2)))} = {int(near, 2)}, not {v}."))
        if b[-1] == "1" and b[::-1] != b:
            pool.append((b[::-1], "Write the largest place value on the left."))
        pool = list({w: (w, note) for w, note in pool}.values())
        first = [p for p in pool if len(p[0]) == len(b)]          # at least two of the same length as the answer
        rest = [p for p in pool if len(p[0]) != len(b)]
        rng.shuffle(first)
        kept = first[:rng.choice([2, 3])]
        kept += rng.sample(rest, 3 - len(kept))
        if len(first) < 2:
            raise Degenerate("two wrong answers of the same length")
        return text(rng, f"What is the binary representation of the decimal number {v}?", b, kept, sub="binary", est=90,
                    tags=TAGS + ["binary"], why=f"{v} = {_add(_powers(v))}. Write a 1 in each of those places and a 0 in the others: {b}.")
    kind = rng.choice(["values", "largest", "needed", "extra"])
    n_ = rng.randint(3, 10)
    c = lambda v: f"{v:,}"
    if kind == "values":
        return ask(rng, None, f"How many different values can be represented with {n_} bits?", c(2 ** n_),
                   [(c(2 ** n_ - 1), "That is the largest value; counting from 0 there is one more."), (c(n_ * 2), "Each added bit doubles the count; it does not add 2."),
                    (c(n_ ** 2), "The count is 2 to the power of the number of bits, not the number of bits squared."),
                    (c(2 ** (n_ - 1)), f"That is the count for {n_ - 1} bits."), (c(2 ** (n_ + 1)), f"That is the count for {n_ + 1} bits.")],
                   sub="binary", tags=["bits"], slip=None, why=f"Each bit doubles the number of patterns: 2^{n_} = {2 ** n_:,}.")
    if kind == "largest":
        return ask(rng, None, f"What is the largest whole number that can be stored in {n_} bits, if every pattern stands for a "
                              f"number from 0 upward?", c(2 ** n_ - 1),
                   [(c(2 ** n_), "One pattern is used for 0, so the largest value is one less than the number of patterns."),
                    (c(2 ** (n_ - 1)), "That is the place value of the leftmost bit alone. Add the others too."),
                    (c(n_ * 2 - 1), "Add the place values 1, 2, 4, and so on; they double."), (c(2 ** (n_ - 1) - 1), f"That is the largest number for {n_ - 1} bits."),
                    (c(2 ** (n_ + 1) - 1), f"That is the largest number for {n_ + 1} bits.")],
                   sub="binary", tags=["bits"], slip=None, why=f"{n_} bits give 2^{n_} = {2 ** n_:,} patterns, standing for 0 through {2 ** n_ - 1:,}.")
    if kind == "needed":
        items = rng.choice([5, 12, 20, 26, 40, 60, 100, 200, 365, 500, 1000])
        need = (items - 1).bit_length()
        thing = rng.choice(["students", "products", "colors", "stations", "characters"])
        return ask(rng, None, f"What is the smallest number of bits that can give each of {items:,} {thing} a different code?", need,
                   [(need - 1, f"{need - 1} bits give only {2 ** (need - 1)} codes, too few."), (need + 1, f"{need} bits already give {2 ** need:,} codes, which is enough."),
                    (c(items // 2), "Each added bit doubles the number of codes, so far fewer bits will do."), (need + 2, f"{need} bits already give {2 ** need:,} codes, which is enough."),
                    (need - 2, f"{need - 2} bits give only {2 ** (need - 2)} codes, too few.")],
                   sub="binary", tags=["bits"], slip=None, why=f"{need - 1} bits give {2 ** (need - 1)} codes, too few; {need} bits give {2 ** need:,}, enough for {items:,}.")
    add = rng.choice([1, 2, 3])
    more = 2 ** add
    return ask(rng, None, f"A system uses {n_}-bit codes. If it changes to {n_ + add}-bit codes, how many times as many different "
                          f"codes are available?", more,
               [(add, f"That is how many bits are added. Each one doubles the number of codes."), (2 * add, "The doublings multiply; they are not added together."),
                (c(2 ** n_), f"That is how many codes {n_} bits give; compare the new count with it."), (n_ + add, "That is the new number of bits, not how the number of codes changed."),
                (2 ** (add + 1), f"Only {add} bit{'s are' if add > 1 else ' is'} added, so the number doubles {('once', 'twice', '3 times')[add - 1]}."),
                (more - 1, f"The number of codes becomes {more} times as large, not {more} times larger by one step fewer.") if add > 1 else (n_, "That is the old number of bits.")],
               sub="binary", tags=["bits"], slip=None, why=f"Each extra bit doubles the count, so {add} extra bit{'s' if add > 1 else ''} multipl{'y' if add > 1 else 'ies'} it by 2^{add} = {more}.")
