"""Additional SAT/ACT Math families: linear word problems, absolute value,
exponential growth/decay, two-way tables and scatterplots (line of best fit).

Same contract as math_gen.py: ``FAMILIES[skill][difficulty] -> [fn, ...]`` with
``fn(rng, difficulty) -> body``. Answers are computed, never authored.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction

from .math_gen import (_numeric_mc, _text_mc, _spr_num, _lin, _m, _pm, _table,
                       _chances, _dec, _dispatch, _is, _ordinal, _money, _rounded, NAMES)
from .rw_gen import by_length
from .util import shifted as _sh, bracket as _br, count as _count, joined as _joined, num_str, term as _t, units as _units


# --------------------------------------------------------------------------- #
# word_problems
# --------------------------------------------------------------------------- #
def wp_fee_rate(rng, d):
    """Flat fee + per-unit rate -> count (easy), rate (medium), compare two plans (hard)."""
    # who charges, by what, and the rates, amounts and fees that fit
    worker, workers, unit, rates, amounts, fees = rng.choice([
        ("A plumber", "plumbers", "hour", (40, 95), (2, 9), (20, 90)), ("A tutor", "tutors", "hour", (20, 60), (2, 20), (10, 60)),
        ("A rental company", "rental companies", "day", (25, 70), (2, 14), (15, 60)), ("A painter", "painters", "hour", (25, 60), (3, 25), (30, 90)),
        ("A caterer", "caterers", "guest", (10, 35), (10, 60), (40, 150)), ("A print shop", "print shops", "poster", (3, 15), (2, 25), (5, 40)),
        ("An electrician", "electricians", "hour", (45, 99), (2, 9), (20, 90)), ("A dog walker", "dog walkers", "walk", (12, 25), (2, 25), (5, 30))])
    a, h, b = rng.randint(*rates), rng.randint(*amounts), rng.randint(*fees)
    total = b + a * h
    if d == "easy":
        prompt = (f"{worker} charges a flat fee of ${b} plus ${a} per {unit}. If a job costs "
                  f"${total} in total, how many {unit}s were billed?")
        val = h
        expl = f"Subtract the fee: {total} − {b} = {total - b}. Divide by the rate: {total - b} ÷ {a} = {h}."
        ds = [(total // a, "This ignores the flat fee; subtract it before dividing."),
              (total - b, "This is the cost after the fee, not the number of {0}s.".format(unit)),
              ((total + b) // a, "Subtract the fee; don't add it."),
              (b, "That is the flat fee in dollars.")]
    elif d == "medium":
        prompt = (f"{worker} charges a flat fee of ${b} plus a fixed rate per {unit}. A job of "
                  f"{h} {unit}s cost ${total}. What is the rate per {unit}, in dollars?")
        val = a
        expl = f"({total} − {b}) ÷ {h} = {total - b} ÷ {h} = {a}."
        ds = [(Fraction(total, h), "Subtract the flat fee before dividing."),
              (total - b, "That is the total for the {0}s, not the rate per {0}.".format(unit)),
              (Fraction(total + b, h), "Subtract the flat fee; don't add it."),
              (Fraction(total - b, h + 1), "Divide by the number of {0}s, {1}.".format(unit, h))]
    else:
        # plan 1: b + a h ; plan 2: b2 + a2 h ; equal at h = n, with two fees that could be real
        plans = [(v, k) for v in range(rates[0], rates[1] + 1) if v != a for k in range(max(3, amounts[0]), min(20, amounts[1]) + 1)
                 if 5 <= b + (a - v) * k <= 2 * fees[1]]
        if not plans:                                        # the lowest rate with the lowest fee leaves no second plan
            return wp_fee_rate(rng, d)
        a2, n = rng.choice(plans)
        b2 = b + (a - a2) * n
        prompt = (f"Two {workers} quote prices for the same job. The first charges ${b} plus ${a} "
                  f"per {unit}; the second charges ${b2} plus ${a2} per {unit}. For how many {unit}s "
                  f"would the two quotes be equal?")
        val = n
        expl = f"Set {b} + {a}h = {b2} + {a2}h: {_t(a - a2, 'h')} = {_m(b2 - b)}, so h = {n}."
        ds = [(abs(b2 - b), "Divide the difference in fees by the difference in rates."),
              (abs(a - a2), "That is the difference in rates, not the number of {0}s.".format(unit)),
              (Fraction(abs(b2 - b), a + a2), "Divide by the difference of the two rates, not by their sum."),
              (Fraction(b + b2, a + a2), "Subtract the fees and the rates; don't add them.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="model_and_solve", explanation=expl,
                           qtype="multi_step_math", tags=["algebra", "word-problem"], est=100,
                           verify=f"{b}+{a}*{n}={b2}+{a2}*{n}")
    return _numeric_mc(rng, prompt, val, ds, subskill="model_and_solve", explanation=expl,
                       tags=["algebra", "word-problem"], est=80, verify=f"{b}+{a}*{h}={total}")


def wp_two_numbers(rng, d):
    """Sum/difference (easy), one more than other (medium), multiple/ratio (hard)."""
    if d == "easy":
        small = rng.randint(3, 40)
        diff = rng.randint(2, 20)
        big = small + diff
        prompt = f"The sum of two numbers is {big + small}, and their difference is {diff}. What is the smaller number?"
        val = small
        expl = f"Larger = ({big + small} + {diff})/2 = {big}; smaller = {big} − {diff} = {small}."
        ds = [(big, "That is the larger number."),
              (Fraction(big + small, 2), "Splitting the sum evenly ignores the difference."),
              (big + small - diff, "That is twice the smaller number."),
              (diff, "That is the difference of the two numbers.")]
    elif d == "medium":
        big = rng.randint(15, 60)
        diff = rng.randint(3, 20)
        small = big - diff
        s = big + small
        prompt = rng.choice([f"The sum of two numbers is {s}, and one number is {diff} more than the other. What is the larger number?",
                             f"Two numbers add up to {s}. One of them exceeds the other by {diff}. What is the larger number?"])
        val = big
        expl = f"Let the smaller be n: n + (n + {diff}) = {s} → 2n = {s - diff} → n = {small}; larger = {big}."
        ds = [(small, "This is the smaller number, not the larger."),
              (Fraction(s, 2), "Splitting the sum evenly ignores the difference."),
              (s - diff, "That is twice the smaller number."),
              (s + diff, "That is twice the larger number.")]
    else:
        mult = rng.randint(2, 5)
        small = rng.randint(6, 25)
        k = rng.randint(1, 9)
        big = mult * small + k
        s = big + small
        prompt = (f"Two numbers have a sum of {s}. The larger number is {k} more than {mult} times "
                  f"the smaller. What is the larger number?")
        val = big
        expl = f"n + ({mult}n + {k}) = {s} → {mult + 1}n = {s - k} → n = {small}; larger = {mult}·{small} + {k} = {big}."
        ds = [(small, "This is the smaller number, not the larger."),
              (mult * small, "Add the extra {0}.".format(k)),
              (Fraction(s, mult + 1), "Subtract {0} before dividing by {1}.".format(k, mult + 1)),
              (Fraction(s - k, mult), f"There are {mult + 1} equal parts, {mult} in the larger number and 1 in the smaller, so divide by {mult + 1}.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="model_and_solve", explanation=expl,
                       tags=["algebra", "word-problem"], est=90, verify=f"{val}")


def wp_consecutive(rng, d):
    """Consecutive integers."""
    if d == "easy":
        n = rng.randint(3, 150)
        s = 3 * n + 3
        prompt = rng.choice([f"The sum of three consecutive integers is {s}. What is the largest of the three integers?",
                             f"Three consecutive integers have a sum of {s}. What is the greatest of them?"])
        val = n + 2
        expl = f"n + (n + 1) + (n + 2) = {s} → 3n = {s - 3} → n = {n}; the largest is {n + 2}."
        ds = [(n, "That is the smallest of the three."), (n + 1, "That is the middle integer."),
              (s - 3, "That is three times the smallest integer."), (n + 3, f"{n + 1}, {n + 2}, and {n + 3} add up to {s + 3}, not {s}.")]
    elif d == "medium":
        n = rng.randint(2, 150) * 2
        s = 3 * n + 6
        prompt = f"The sum of three consecutive even integers is {s}. What is the smallest of the integers?"
        val = n
        expl = f"n + (n + 2) + (n + 4) = {s} → 3n = {s - 6} → n = {n}."
        ds = [(n + 2, "That is the middle integer."), (n + 4, "That is the largest."),
              (Fraction(s - 3, 3), "Consecutive even integers differ by 2, not 1."), (s // 3, "That is the middle value.")]
    else:
        n = rng.randint(3, 120) * 2 + 1
        s2 = n * n + (n + 2) ** 2
        prompt = f"The sum of the squares of two consecutive odd integers is {s2}. What is the larger integer, if both are positive?"
        val = n + 2
        expl = f"n² + (n + 2)² = {s2} → 2n² + 4n + 4 = {s2} → n² + 2n − {(s2 - 4) // 2} = 0 → n = {n}; the larger is {n + 2}."
        ds = [(n, "That is the smaller integer."), (n + 4, "Consecutive odd integers differ by 2."),
              (math.isqrt(s2 // 2), "Set up the equation; don't just halve and take a root."), (n + 1, "The integers must be odd.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="model_and_solve", explanation=expl,
                       tags=["algebra", "word-problem", "consecutive"], est=85 if d != "hard" else 110,
                       verify=f"n={n}")


def wp_expression(rng, d):
    """Choose the expression/equation that models the situation (text options)."""
    name = rng.choice(NAMES)
    if d == "easy":
        ctx = rng.choice([("wraps", "salads", (5, 14), (5, 14)), ("pens", "notebooks", (2, 5), (3, 9)), ("adult tickets", "child tickets", (9, 20), (3, 8))])
        p = rng.randint(*ctx[2])
        q = rng.choice([v for v in range(ctx[3][0], ctx[3][1] + 1) if v != p])
        prompt = (f"{name} buys x {ctx[0]} at ${p} each and y {ctx[1]} at ${q} each. Which expression "
                  f"gives the total cost, in dollars?")
        correct = f"{p}x + {q}y"
        ds = [(f"{q}x + {p}y", "The prices are attached to the wrong items."),
              (f"{p + q}(x + y)", "Each item has its own price; they aren't both charged for every item."),
              (f"{p}x · {q}y", "Costs add; they aren't multiplied."),
              (f"({p} + {q})xy", "Multiply each count by its own price, then add.")]
        expl = f"Each {ctx[0][:-1]} costs {p} and each {ctx[1][:-1]} costs {q}: {correct}."
    elif d == "medium":
        r, b = rng.randint(2, 15), rng.randint(20, 300)
        ctx = rng.choice([("saves ${r} each week starting with ${b}", "savings after w weeks", "w", f"{b} + {r}w"),
                          ("has ${b} on a gift card and spends ${r} each visit", "balance after v visits", "v", f"{b} − {r}v"),
                          ("reads {r} pages per day of a {b}-page book", "pages remaining after t days", "t", f"{b} − {r}t")])
        prompt = f"{name} {ctx[0].format(r=r, b=b)}. Which expression represents {name}'s {ctx[1]}?"
        correct = ctx[3]
        v = ctx[2]
        if "−" in correct:
            ds = [(f"{b} + {r}{v}", "The amount decreases, so the rate is subtracted."),
                  (f"{r}{v} − {b}", "Start from {0}; the signs are reversed.".format(b)),
                  (f"({b} − {r}){v}", "Only the rate is multiplied by {0}.".format(v)),
                  (f"{b}{v} − {r}", "The rate, not the starting amount, multiplies {0}.".format(v))]
        else:
            ds = [(f"{b} − {r}{v}", "Savings grow, so the rate is added."),
                  (f"({b} + {r}){v}", "The starting amount isn't multiplied by the number of weeks."),
                  (f"{r} + {b}{v}", "The weekly amount, not the starting amount, multiplies w."),
                  (f"{b}{v} + {r}", "Swap the roles: the rate multiplies w.")]
        expl = f"Start at {b} and {'add' if '+' in correct else 'subtract'} {r} per {v}: {correct}."
    else:
        v, t = rng.randint(2, 12), rng.randint(3, 15)
        day, mile = rng.randint(6, 19) * 5, f"{rng.randint(3, 15) * 5 / 100:.2f}"
        ctx = rng.choice([
            (f"A tank contains {v * t} liters of water and is drained at a constant rate so that it is empty after {t} minutes. Which equation gives the volume V, in liters, after m minutes (0 ≤ m ≤ {t})?",
             f"V = {v * t} − {v}m", [(f"V = {v * t} − {t}m", "The rate is {0}/{1} = {2} liters per minute.".format(v * t, t, v)),
                                     (f"V = {v * t} + {v}m", "The volume decreases."),
                                     (f"V = {v}m", "That is the amount drained, not the amount remaining."),
                                     (f"V = {v * t} − m/{v}", "The rate multiplies m.")]),
            (f"A car rental costs ${day} per day plus ${mile} per mile driven. Which equation gives the cost C, in dollars, of renting the car for d days and driving x miles?",
             f"C = {day}d + {mile}x", [(f"C = {mile}d + {day}x", "The daily rate and the per-mile rate are swapped."),
                                       (f"C = {day + float(mile):.2f}(d + x)", "Days and miles have different rates."),
                                       (f"C = {day}d · {mile}x", "Costs add."),
                                       (f"C = {day} + {mile}dx", f"Each day costs ${day}; days are multiplied by the daily rate.")]),
        ])
        prompt, correct, ds = ctx
        expl = f"Translate each quantity into its term: {correct}."
    return _text_mc(rng, prompt, correct, ds, subskill="model_and_solve", explanation=expl,
                    tags=["algebra", "word-problem", "model"], est=85, verify=f"model {correct}")


def wp_rate_time(rng, d):
    """Distance/rate/time and work-rate word problems."""
    name, other = rng.sample(NAMES, 2)
    if d == "easy":
        which = rng.choice(["distance", "time", "rate"])
        r, t = (rng.randint(12, 30), rng.randint(2, 6)) if which == "rate" else (rng.randint(30, 75), rng.randint(2, 9))   # a cyclist, or a train and a bus
        if which == "distance":
            prompt = f"A train travels at a constant speed of {r} miles per hour. How many miles does it travel in {t} hours?"
            val = r * t
            expl = f"Distance = rate × time = {r} × {t} = {val}."
            ds = [(r + t, "Multiply rate by time; don't add."), (Fraction(r, t), "Distance = rate × time, not rate ÷ time."), (val + r, f"That is the distance in {t + 1} hours."), (r * (t - 1), f"That is the distance in {_count(t - 1, 'hours')}.")]
        elif which == "time":
            prompt = f"A bus travels {r * t} miles at a constant speed of {r} miles per hour. How many hours does the trip take?"
            val = t
            expl = f"Time = distance ÷ rate = {r * t} ÷ {r} = {t}."
            ds = [(r * t * r, "Divide the distance by the speed; don't multiply."), (r * t - r, "Divide; don't subtract."), (t + 1, f"In {t + 1} hours the bus would go {r * (t + 1)} miles, not {r * t}."), (r, "That is the speed, not the time.")]
        else:
            prompt = f"A cyclist covers {r * t} kilometers in {t} hours at a constant speed. What is the speed, in kilometers per hour?"
            val = r
            expl = f"Rate = distance ÷ time = {r * t} ÷ {t} = {r}."
            ds = [(r * t * t, "Divide the distance by the time; don't multiply."), (r * t - t, "Divide; don't subtract."), (r + t, f"At {r + t} kilometers per hour the cyclist would cover {(r + t) * t} kilometers in {t} hours, not {r * t}."), (Fraction(r, 2), f"At that speed the cyclist would cover half of {r * t} kilometers.")]
    elif d == "medium":
        r1, r2 = rng.randint(40, 70), rng.randint(40, 70)
        if r1 == r2:
            r2 += 5
        t = rng.randint(2, 6)
        gap = (r1 + r2) * t
        prompt = (f"Two cars leave the same point at the same time and travel in opposite directions, one at "
                  f"{r1} miles per hour and the other at {r2} miles per hour. After how many hours will they be "
                  f"{gap} miles apart?")
        val = t
        expl = f"They separate at {r1} + {r2} = {r1 + r2} mph; {gap} ÷ {r1 + r2} = {t} hours."
        ds = [(Fraction(gap, abs(r1 - r2)), "Opposite directions: add the speeds, don't subtract."), (Fraction(gap, max(r1, r2)), "This counts only the faster car; both move apart."), (t + 1, f"After {t + 1} hours they are {(r1 + r2) * (t + 1)} miles apart, not {gap}."), (2 * t, f"After {2 * t} hours they are {2 * gap} miles apart, not {gap}.")]
    else:
        a = rng.randint(2, 12)
        b = rng.randint(a + 1, 24)
        val = Fraction(a * b, a + b)
        prompt, job, unit = rng.choice([
            (f"One pump can fill a pool in {a} hours, and a second pump can fill the same pool in {b} hours. Working together at these rates, how many hours would the two pumps take to fill the pool?", "pool", "hour"),
            (f"{name} can paint a fence in {a} hours, and {other} can paint the same fence in {b} hours. Working together at these rates, how many hours would it take them to paint the fence?", "fence", "hour"),
            (f"A large printer finishes a job in {a} minutes and a smaller printer finishes the same job in {b} minutes. If both printers work on the job together, how many minutes does it take?", "job", "minute")])
        expl = (f"In one {unit} they do 1/{a} + 1/{b} = {a + b}/{a * b} of the {job}. The time, in {unit}s, is the reciprocal, {a * b}/{a + b}"
                + (f" = {num_str(val)}." if num_str(val) != f"{a * b}/{a + b}" else "."))
        ds = [(Fraction(a + b, 2), "Averaging the times is wrong; add the rates."), (a + b, "Together they are faster than either alone."), (Fraction(a + b, a * b), f"That is the part of the {job} done in one {unit}; the time is its reciprocal."), (b - a, "That is the difference between the two times; the two rates have to be added.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="model_and_solve", explanation=expl,
                           qtype="multi_step_math", tags=["algebra", "word-problem", "work-rate"], est=105,
                           verify=f"{a}*{b}/({a}+{b})={num_str(val)}")
    return _numeric_mc(rng, prompt, val, ds, subskill="model_and_solve", explanation=expl,
                       tags=["algebra", "word-problem", "rate"], est=80, verify=f"val={val}")


def wp_age_money(rng, d):
    """Age and coin/bill problems (medium/hard); easy: simple total with change."""
    name, other = rng.sample(NAMES, 2)
    if d == "easy":
        p, n = rng.randint(3, 9), rng.randint(2, 9)
        total = p * n
        paid = rng.choice([bill for bill in (20, 50, 100) if bill > total][:2])
        prompt = f"{name} buys {n} sandwiches at ${p} each and pays with a ${paid} bill. How much change, in dollars, does {name} receive?"
        val = paid - total
        expl = f"{n} × {p} = {total}; {paid} − {total} = {val}."
        ds = [(total, "That is the cost, not the change."), (paid - p, "Multiply the price by the number bought first."), (val + p, f"That is the change for {n - 1} {'sandwich' if n == 2 else 'sandwiches'}."), (paid - n, "Subtract the total cost, not the count.")]
    elif d == "medium":
        k = rng.randint(2, 4)
        a = rng.randint(6, 88 // k)                          # nobody is 160 years old
        diff = a * k - a
        prompt = f"{other} is {'twice' if k == 2 else f'{k} times'} as old as {name}. The difference between their ages is {diff} years. How old is {name}?"
        val = a
        expl = f"If {name} is x years old, {other} is {k}x years old, and the difference is {k}x − x = {_t(k - 1, 'x')}. So {_t(k - 1, 'x')} = {diff}" + (f", and x = {a}." if k > 2 else ".")
        ds = [(a * k, f"That is {other}'s age."), (Fraction(diff, k), f"The difference is {_t(k - 1, 'x')}, not {k}x, so divide by {k - 1}." if k > 2 else "The difference is x, not 2x, so there is nothing to divide."), (diff, "That is the difference between the ages."), (a * (k + 1), "That is the sum of their ages.")]
    else:
        q, dm = rng.randint(3, 20), rng.randint(3, 20)
        n = q + dm
        cents = 25 * q + 10 * dm
        prompt = (f"A jar contains {n} coins, all quarters and dimes, worth ${cents / 100:.2f} in total. "
                  f"How many quarters are in the jar?")
        val = q
        expl = f"q + d = {n} and 25q + 10d = {cents}. Substituting d = {n} − q: 15q = {cents - 10 * n} → q = {q}."
        ds = [(dm, "That is the number of dimes."), (cents // 25, "That is how many quarters the whole amount would buy; some of the coins are dimes."), (Fraction(n, 2), f"An equal number of each coin would be worth ${n * 17.5 / 100:.2f}, not ${cents / 100:.2f}.") if n % 2 == 0 else
              (q + 1, f"That many quarters with {n - q - 1} dimes would be worth ${(25 * (q + 1) + 10 * (n - q - 1)) / 100:.2f}, not ${cents / 100:.2f}."),
              (abs(q - dm), "That is the difference between the two numbers of coins.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="model_and_solve", explanation=expl,
                           qtype="multi_step_math", tags=["algebra", "word-problem", "coins"], est=100,
                           verify=f"q={q},d={dm}")
    return _numeric_mc(rng, prompt, val, ds, subskill="model_and_solve", explanation=expl,
                       tags=["algebra", "word-problem"], est=80, verify=f"val={val}")


def wp_gridin(rng, d):
    """Grid-in word problem."""
    if d == "easy":
        a, h, b = rng.randint(3, 30), rng.randint(2, 25), rng.randint(5, 80)
        prompt = f"A plumber charges a ${b} flat fee plus ${a} per hour. If a job costs ${b + a * h}, how many hours were billed?"
        val = h
        expl = f"({b + a * h} − {b}) ÷ {a} = {h}."
    elif d == "medium":
        big = rng.randint(15, 60)
        diff = rng.randint(3, 20)
        small = big - diff
        prompt = f"The sum of two numbers is {big + small}, and one number is {diff} more than the other. What is the smaller number?"
        val = small
        expl = f"2n + {diff} = {big + small} → n = {small}."
    else:
        mult, small = rng.randint(2, 7), rng.randint(6, 60)
        big = mult * small
        prompt = f"Two numbers have a sum of {big + small}. The larger is {mult} times the smaller. What is the larger number?"
        val = big
        expl = f"{mult + 1}n = {big + small} → n = {small}; larger = {big}."
    return _spr_num(prompt, val, subskill="model_and_solve", explanation=expl,
                    tags=["algebra", "word-problem", "grid-in"], est=85, verify=f"val={val}")


wp_gridin.sat_only = True


# --------------------------------------------------------------------------- #
# absolute_value
# --------------------------------------------------------------------------- #
def ab_solve(rng, d):
    """Solve |x − a| = c (easy), |kx − b| = c (medium), |ax + b| + k = m (hard)."""
    if d == "easy":
        a, c = rng.randint(1, 25), rng.randint(1, 25)
        mode = rng.choice(["greatest", "least", "sum"])
        g, l = a + c, a - c
        if mode == "greatest":
            val = g
            prompt = rng.choice([f"If |x − {a}| = {c}, what is the greatest possible value of x?",
                                 f"What is the larger solution to the equation |x − {a}| = {c}?"])
            expl = f"x − {a} = {c} or x − {a} = −{c}, so x = {g} or x = {_m(l)}. The greatest is {g}."
            ds = [(l, "This is the lesser solution."), (c - a, f"In the first case, add {a} on both sides; don't subtract it."), (a, "This is the middle of the two solutions."), (a * c, "Add the two numbers; don't multiply them.")]
        elif mode == "least":
            val = l
            prompt = f"If |x − {a}| = {c}, what is the least possible value of x?"
            expl = f"The two solutions are x = {g} and x = {_m(l)}; the least is {_m(l)}."
            ds = [(g, "This is the greater solution."), (-g, f"In the second case, x − {a} = −{c}, add {a} on both sides; don't subtract it."), (c - a, f"This solves x + {a} = {c}. The second case is x − {a} = −{c}."), (a, "This is the middle of the two solutions.")]
        else:
            val = 2 * a
            prompt = f"If |x − {a}| = {c}, what is the sum of all possible values of x?"
            expl = f"The solutions x = {g} and x = {_m(l)} sum to {2 * a}."
            ds = [(g, "This is only one solution, not the sum."), (2 * c, "The solutions are symmetric about {0}, not about {1}.".format(a, c)), (g - l, "This is the difference, not the sum."), (a, "That is the center; the sum is twice it.")]
        verify = f"|x-{a}|={c}"
    elif d == "medium":
        k, m, g = rng.randint(2, 6), rng.randint(2, 12), rng.randint(1, 8)
        b, c = k * m, k * g
        greatest, least = m + g, m - g
        ask = rng.random() < 0.5
        val, which = (greatest, "greatest") if ask else (least, "least")
        prompt = f"If |{k}x − {b}| = {c}, what is the {which} possible value of x?"
        expl = (f"{k}x − {b} = {c} or {k}x − {b} = −{c}. Solving, x = {greatest} or x = {_m(least)}; "
                f"the {which} is {_m(val)}.")
        ds = [(least if ask else greatest, f"This is the {'least' if ask else 'greatest'} solution."),
              (m, f"This is the middle of the two solutions, {b} ÷ {k}."),
              (b + c if ask else b - c, f"This is {k}x; divide it by {k}."),
              (-val, "The size is right, but the sign is wrong.")]
        verify = f"|{k}x-{b}|={c}"
    else:
        a, b = rng.randint(2, 5), rng.choice([v for v in range(-12, 13) if v != 0])
        kk, c = rng.randint(1, 15), rng.randint(2, 20)
        mm = kk + a * c  # |ax + b| + kk = mm  ->  |ax + b| = a c
        # solutions: ax + b = ±ac -> x = (±ac - b)/a
        s1, s2 = Fraction(a * c - b, a), Fraction(-a * c - b, a)
        mode = rng.choice(["sum", "greater"])
        prompt = (f"If |{_lin(a, b)}| + {kk} = {mm}, what is the "
                  f"{'sum of the solutions' if mode == 'sum' else 'greater solution'}?")
        val = s1 + s2 if mode == "sum" else max(s1, s2)
        expl = (f"Isolate: |{_lin(a, b)}| = {a * c}. Then {_lin(a, b)} = {a * c} or {_lin(a, b)} = −{a * c}, "
                f"giving x = {num_str(s1)} or x = {num_str(s2)}. The {'sum is' if mode == 'sum' else 'greater is'} {num_str(val)}.")
        ds = [(min(s1, s2) if mode == "greater" else s1, "That is one solution; the question asks for the {0}.".format("greater one" if mode == "greater" else "sum")),
              (Fraction(mm - b, a), "Subtract {0} before removing the absolute value.".format(kk)) if mode == "greater" else
              (Fraction(-b, a), "That is the middle of the two solutions; their sum is twice as much."),
              (-val, "The size is right, but the sign is wrong."),
              (2 * c, f"This drops the {_m(b)}. The solutions are not opposites of each other.") if mode == "sum" else
              (Fraction(a * c + b, a), f"In the first case, {'subtract' if b > 0 else 'add'} {abs(b)} on both sides; this does the opposite.")]
        verify = f"|{a}x+({b})|={a * c}"
    return _numeric_mc(rng, prompt, val, ds, subskill="solve_equations", explanation=expl,
                       est=80 if d == "easy" else 95, tags=["algebra", "absolute-value"], verify=verify)


def ab_evaluate(rng, d):
    """Evaluate expressions with absolute value."""
    if d == "easy":
        a, b = rng.randint(-20, 20), rng.randint(-20, 20)
        if a == b:
            b += 3
        if not a or not b:
            return ab_evaluate(rng, d)
        prompt = f"What is the value of |{_m(a)} − {_br(b)}|?"
        val = abs(a - b)
        expl = f"Subtract first: {_m(a)} − {_br(b)} = {_m(a - b)}. The absolute value is its distance from 0, {val}."
        ds = [(-val, "An absolute value is never negative."), (abs(a) - abs(b), f"Subtract first, then take the absolute value. This is |{_m(a)}| − |{_m(b)}|."), (abs(a) + abs(b), f"Subtract first, then take the absolute value. This is |{_m(a)}| + |{_m(b)}|."),
              (abs(a + b), "This adds the two numbers instead of subtracting.")]
    elif d == "medium":
        x = rng.choice([v for v in range(-9, 10) if v != 0])
        a, b, c = rng.randint(2, 6), rng.choice([v for v in range(-12, 13) if v != 0]), rng.choice([v for v in range(-10, 11) if v != 0])
        val = abs(a * x + b) + c
        prompt = f"If x = {_m(x)}, what is the value of |{_lin(a, b)}| {_pm(c)}?"
        expl = f"|{a}({_m(x)}) {_pm(b)}| {_pm(c)} = |{_m(a * x + b)}| {_pm(c)} = {abs(a * x + b)} {_pm(c)} = {_m(val)}."
        ds = [(a * x + b + c, "Take the absolute value of {0} before adding {1}.".format(_m(a * x + b), _m(c))), (abs(a * x + b + c), "The absolute value covers only {0}, not the {1} term.".format(_lin(a, b), _m(c))), (abs(a * x) + b + c, "The absolute value covers the whole expression {0}.".format(_lin(a, b))), (val - 2 * c, f"The number after the bars is {_m(c)}; this uses {_m(-c)}.")]
    else:
        p, q = rng.choice([v for v in range(-9, 10) if v != 0]), rng.choice([v for v in range(-9, 10) if v != 0])
        prompt = f"If a = {_m(p)} and b = {_m(q)}, what is the value of |a − b| − |a| + |b|?"
        val = abs(p - q) - abs(p) + abs(q)
        expl = f"|{_m(p)} − {_br(q)}| − |{_m(p)}| + |{_m(q)}| = {abs(p - q)} − {abs(p)} + {abs(q)} = {_m(val)}."
        ds = [(abs(p - q) - abs(p) - abs(q), "The last term is added, not subtracted."), (abs(p - q) - p + q, "This leaves out the bars around a and b."), ((p - q) - abs(p) + abs(q), "This leaves out the bars around a − b."), (abs(p - q) + abs(p) + abs(q), "The absolute value of a is subtracted, not added."),
              (abs(p + q) - abs(p) + abs(q), f"b is {_m(q)}, so a − b is {_m(p)} − {_br(q)} = {_m(p - q)}, not {_m(p + q)}.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="solve_equations", explanation=expl,
                       tags=["algebra", "absolute-value", "evaluate"], est=70 if d == "easy" else 85, verify=f"val={val}")


def ab_inequality(rng, d):
    """Solution sets of absolute-value inequalities (text), counts of integers (numeric)."""
    a = rng.randint(-8, 15)
    c = rng.randint(1, 9)
    lo, hi = a - c, a + c
    if d == "easy":
        prompt = f"Which of the following describes all values of x that satisfy |{_sh(-a)}| < {c}?"
        correct = f"{_m(lo)} < x < {_m(hi)}"
        ds = [(f"x < {_m(hi)}", f"This includes numbers far below {_m(a)}, such as {_m(lo - 5)}."),
              (f"x < {_m(lo)} or x > {_m(hi)}", f"These numbers are more than {c} from {_m(a)}; the question asks for less."),
              (f"{_m(-hi)} < x < {_m(-lo)}" if a != 0 else f"{_m(lo - 1)} < x < {_m(hi + 1)}", "The interval is centered at {0}.".format(_m(a))),
              (f"{_m(a)} < x < {_m(hi)}", "The distance condition applies on both sides of {0}.".format(_m(a)))]
        expl = f"|{_sh(-a)}| is the distance of x from {_m(a)}. It is less than {c} from {_m(a)} − {c} = {_m(lo)} to {_m(a)} + {c} = {_m(hi)}, so {correct}."
        return _text_mc(rng, prompt, correct, ds, subskill="solve_equations", explanation=expl,
                        tags=["algebra", "absolute-value", "inequality"], est=80, verify=correct.replace("−", "-"))
    if d == "medium":
        prompt = f"Which of the following describes all values of x that satisfy |{_sh(-a)}| ≥ {c}?"
        correct = f"x ≤ {_m(lo)} or x ≥ {_m(hi)}"
        ds = [(f"{_m(lo)} ≤ x ≤ {_m(hi)}", f"These numbers are at most {c} from {_m(a)}; the question asks for at least {c}."),
              (f"x ≥ {_m(hi)}", "The left branch x ≤ {0} is also part of the solution.".format(_m(lo))),
              (f"x ≤ {_m(lo)} and x ≥ {_m(hi)}", "No x satisfies both; the branches are joined by 'or'."),
              (f"x ≥ {_m(lo)} or x ≤ {_m(hi)}", "The inequality directions are reversed.")]
        expl = f"|{_sh(-a)}| is the distance of x from {_m(a)}. It is at least {c} from {_m(hi)} upward and from {_m(lo)} downward."
        return _text_mc(rng, prompt, correct, ds, subskill="solve_equations", explanation=expl,
                        tags=["algebra", "absolute-value", "inequality"], est=85, verify=correct.replace("−", "-"))
    val = 2 * c + 1
    prompt = rng.choice([f"How many integer values of x satisfy |{_sh(-a)}| ≤ {c}?",
                         f"How many integers x satisfy the inequality |{_joined(_m(a) if a else '', '−x')}| ≤ {c}?"])
    expl = f"|{_sh(-a)}| ≤ {c} means {_m(lo)} ≤ x ≤ {_m(hi)}, which contains {_m(hi)} − {_br(lo)} + 1 = {val} integers."
    ds = [(2 * c, "Count both endpoints: the range is inclusive, so add 1."),
          (c, "This counts only one side of the center, not the full range."),
          (2 * c + 2, f"This is one too many: {_m(hi)} − {_br(lo)} = {2 * c}, and only 1 is added."),
          (2 * c - 1, f"This leaves out both {_m(lo)} and {_m(hi)}, but ≤ includes them.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="solve_equations", explanation=expl,
                       tags=["algebra", "absolute-value", "inequality"], est=95, verify=f"|x-{a}|<={c}")


def ab_model(rng, d):
    """Absolute value as tolerance / distance (text options), or number of solutions."""
    if d == "hard" and rng.random() < 0.4:
        k = rng.randint(1, 12)
        a = rng.randint(1, 9)
        a = rng.choice([-1, 1]) * a
        val = rng.randrange(3)
        kk = rng.randint(1, 9)                                # |x + a| + kk = right: the bars equal −k, 0 or k
        alone = (-k, 0, k)[val]
        prompt = f"How many real solutions does the equation |x {_pm(a)}| + {kk} = {_m(alone + kk)} have?"
        expl = f"Subtract {kk} on both sides: |x {_pm(a)}| = {_m(alone)}. " + (
            "An absolute value is never negative, so the number of solutions is 0.", f"Only 0 has the absolute value 0, so x must be {_m(-a)}, and the number of solutions is 1.",
            f"So x {_pm(a)} is {k} or −{k}, and x is {_m(k - a)} or {_m(-k - a)}. The number of solutions is 2.")[val]
        says = {0: f"An absolute value can be {_m(alone)}, so there is a solution.", 1: f"That needs the absolute value to be 0. Here it is {_m(alone)}.",
                2: f"That needs a positive absolute value. Here it is {_m(alone)}.", 3: "An equation of this kind has at most two solutions."}
        ds = [(n, says[n]) for n in range(4) if n != val]
        return _numeric_mc(rng, prompt, val, ds, subskill="solve_equations", explanation=expl,
                           tags=["algebra", "absolute-value", "reasoning"], est=70, verify=f"{val} solutions")
    ctx = rng.choice([
        ("A machine part must have a length within {tol} of {c} millimeters.", "L", "length L", "millimeters", range(20, 91) if d == "easy" else range(40, 301, 5), (2, 3, 4, 5)),
        ("A bakery's loaves are acceptable if their weight is within {tol} of {c} grams.", "w", "weight w", "grams", range(400, 801, 10), (5, 10, 15, 20)),
        ("A thermostat keeps the room temperature within {tol} of {c} degrees.", "T", "temperature T", "degrees", range(62, 77), (2, 3, 4)),
        ("A bottling line fills bottles to within {tol} of {c} milliliters.", "v", "volume v", "milliliters", range(250, 1001, 50), (2, 3, 5, 10)),
    ])
    setup, var, vname, unit, centers, tolerances = ctx
    c, t = rng.choice(centers), rng.choice(tolerances)
    setup = setup.format(t=t, tol=_count(t, unit), c=c)
    if d == "hard":
        prompt = f"{setup} Which equation has the least and the greatest acceptable {vname} as its two solutions?"
        correct = f"|{var} − {c}| = {t}"
        ds = [(f"|{var} − {t}| = {c}", f"The solutions of this are {_m(t - c)} and {t + c}. The middle must be {c}, not {t}."),
              (f"|{var} + {c}| = {t}", f"The solutions of this are {_m(-c - t)} and {_m(-c + t)}, both negative."),
              (f"{var} − {c} = {t}", f"This has only one solution, {c + t}, the greatest."),
              (f"|{var} − {c}| = {2 * t}", f"The solutions of this are {c - 2 * t} and {c + 2 * t}, too far apart.")]
        expl = f"The two extreme values, {c - t} and {c + t}, both lie {t} from {c}. The distance of {var} from {c} is |{var} − {c}|, so {correct}."
        return _text_mc(rng, prompt, correct, ds, subskill="solve_equations", explanation=expl,
                        tags=["algebra", "absolute-value", "model"], est=85, verify=correct)
    if d == "medium":
        prompt = f"{setup} Which of the following is the greatest acceptable {vname.split()[0]}, in {unit}?"
        val = c + t
        expl = f"|{var} − {c}| ≤ {t} gives {c - t} ≤ {var} ≤ {c + t}; the greatest is {c + t}."
        ds = [(c - t, "That is the least acceptable value."), (c, "The target itself is acceptable but not the greatest."), (c + 2 * t, "The tolerance is {0}, not {1}.".format(t, 2 * t)), (t, "That is the tolerance, not a value.")]
    else:
        prompt = f"{setup} What is the range of acceptable values, in {unit}, from least to greatest?"
        correct = f"{c - t} to {c + t}"
        ds = [(f"{c} to {c + t}", "Values below {0} are also acceptable, down to {1}.".format(c, c - t)),
              (f"{c - 2 * t} to {c + 2 * t}", "The tolerance is {0} on each side.".format(t)),
              (f"{t} to {c}", "The tolerance is a distance from {0}, not a bound.".format(c)),
              (f"{c - t} to {c}", "Values above {0} up to {1} are acceptable too.".format(c, c + t))]
        expl = f"Within {t} of {c} means from {c} − {t} = {c - t} to {c} + {t} = {c + t}."
        return _text_mc(rng, prompt, correct, ds, subskill="solve_equations", explanation=expl,
                        tags=["algebra", "absolute-value", "model"], est=75, verify=correct)
    return _numeric_mc(rng, prompt, val, ds, subskill="solve_equations", explanation=expl,
                       tags=["algebra", "absolute-value", "model"], est=80, verify=f"max={val}")


def ab_gridin(rng, d):
    """Grid-in absolute value."""
    a, c = rng.randint(1, 25), rng.randint(1, 25)
    if d == "easy":
        prompt = f"If |x − {a}| = {c}, what is the greatest possible value of x?"
        val = a + c
        expl = f"x − {a} = {c} gives x = {a + c}."
    elif d == "medium":
        k, m, g = rng.randint(2, 6), rng.randint(2, 12), rng.randint(1, 8)
        prompt = f"If |{k}x − {k * m}| = {k * g}, what is the sum of all possible values of x?"
        val = 2 * m
        expl = f"x = {m + g} or x = {m - g}; sum = {2 * m}."
    else:
        k, b, kk = rng.randint(2, 5), rng.choice([v for v in range(-12, 13) if v]), rng.randint(1, 15)
        c = rng.randint(abs(b) + 1, 30)
        val = Fraction(c - b, k)
        prompt = f"If |{_lin(k, b)}| + {kk} = {c + kk}, what is the greatest possible value of x?"
        expl = (f"Subtract {kk} on both sides: |{_lin(k, b)}| = {c}. The greater solution comes from {_lin(k, b)} = {c}, so {k}x = {c - b} and x = {num_str(val)}.")
    return _spr_num(prompt, val, subskill="solve_equations", explanation=expl,
                    tags=["algebra", "absolute-value", "grid-in"], est=80, verify=f"val={val}")


ab_gridin.sat_only = True


# --------------------------------------------------------------------------- #
# exponential
# --------------------------------------------------------------------------- #
# what can shrink by a fixed factor
_DECAY_CTX = [("bacteria in a treated culture", "hour"), ("users of an old app", "month"), ("fruit flies in a cold room", "week"),
              ("subscribers to a newsletter", "month"), ("unsold tickets", "day")]
_EXP_CTX = [("bacteria in a culture", "hour"), ("users of an app", "month"), ("cells in a sample", "hour"),
            ("views of a video", "day"), ("fruit flies in a jar", "week"), ("subscribers to a newsletter", "month")]


def _short(thing):
    """'subscribers to a newsletter' -> 'subscribers', for a question that has already named the rest."""
    for word in (" in ", " of ", " to "):
        thing = thing.split(word)[0]
    return thing


def ex_value(rng, d):
    """Growth value (easy), decay value (medium), percent growth value (hard)."""
    up = d == "easy" or d == "hard" and rng.random() < 0.6
    thing, per = rng.choice(_EXP_CTX if up else _DECAY_CTX)
    if d == "easy":
        n0 = rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50])
        r = rng.choice([2, 3])
        h = rng.randint(2, 5)
        val = n0 * r ** h
        word = {2: "doubles", 3: "triples"}[r]
        prompt = rng.choice([f"The number of {thing} is {n0} and {word} every {per}. How many will there be after {h} {per}s?",
                             f"There are {n0} {thing}, and the number {word} each {per}. How many {_short(thing)} are there after {h} {per}s?"])
        expl = f"Multiply by {r} each {per}: {n0} × {r}^{h} = {val}."
        ds = [(n0 * r * h, f"This multiplies by {r} and by {h} once each. The number is multiplied by {r} in each of the {h} {per}s."),
              (n0 * r ** (h - 1), f"This is the number after {_count(h - 1, per + 's')}."),
              (n0 + r * h, f"This adds {r} each {per} instead of multiplying by {r}."),
              (n0 * r ** (h + 1), f"This is the number after {h + 1} {per}s.")]
    elif d == "medium":
        r = rng.choice([2, 3, 4])
        h = rng.randint(2, 4)
        final = rng.randint(2, 25)
        n0 = final * r ** h
        word = {2: "halves", 3: "is cut to one-third", 4: "is cut to one-quarter"}[r]
        prompt = f"The number of {thing} is {n0} and {word} every {per}. How many will there be after {h} {per}s?"
        val = final
        expl = f"Divide by {r} each {per}: {n0} ÷ {r}^{h} = {val}."
        ds = [(val * r, f"This is the number after {_count(h - 1, per + 's')}."),
              (n0 - r * h, f"This subtracts {r} each {per} instead of dividing by {r}."),
              (n0 // r, f"This is the number after 1 {per}.")]
        if n0 % (r * h) == 0:
            ds.insert(0, (n0 // (r * h), f"This divides by {r} and by {h} once each. The number is divided by {r} in each of the {h} {per}s."))
        if final % r == 0:
            ds.append((final // r, f"This is the number after {h + 1} {per}s."))
    else:
        n0 = rng.choice([100, 200, 400, 500, 800, 1000, 2000, 2500, 5000])
        pct = rng.choice([5, 10, 20, 25, 50])
        h = rng.randint(2, 3)
        f = Fraction(100 + pct, 100) if up else Fraction(100 - pct, 100)
        val = n0 * f ** h
        word = "increases" if up else "decreases"
        prompt = (f"The number of {thing} is {n0} and {word} by {pct}% each {per}. How many {_short(thing)} "
                  f"will there be after {h} {per}s? (Round to the nearest whole number if necessary.)")
        expl = f"{'An increase' if up else 'A decrease'} of {pct}% multiplies the number by {_dec(f)} each {per}: {n0} × {_dec(f)}^{h} {_is(val, 0)}."
        valr = _rounded(val)
        straight = n0 * (1 + Fraction(pct * h, 100) * (1 if up else -1))
        ds = [(_rounded(straight), f"This takes {pct}% of the first {n0} every time. Each {per}, the {pct}% is of the new number."),
              (_rounded(n0 * f), "That is after only one {0}.".format(per)),
              (_rounded(n0 * f ** (h + 1)), f"That is after {h + 1} {per}s."),
              (_rounded(n0 * Fraction(pct, 100) ** h), f"Multiply by {_dec(f)} each {per}, not by {pct / 100:g}.")]
        ds = [(v, why) for v, why in ds if v > 0]
        if any(abs(v - val) < 2 for v, _ in ds if v != valr) or val - math.floor(val) == Fraction(1, 2):
            return ex_value(rng, d)                            # no option that another way of rounding would make right
        return _numeric_mc(rng, prompt, valr, ds, subskill="growth_decay", explanation=expl,
                           tags=["advanced-math", "exponential", "percent"], est=95,
                           verify=f"{n0}*({num_str(f)})^{h}={float(val):.2f}")
    return _numeric_mc(rng, prompt, val, ds, subskill="growth_decay", explanation=expl,
                       tags=["advanced-math", "exponential"], est=80, verify=f"val={val}")


def ex_model(rng, d):
    """Choose the function that models the situation (text options)."""
    thing, per = rng.choice(_EXP_CTX)
    if d == "easy":
        n0 = rng.choice([5, 8, 10, 12, 15, 20, 25, 30, 40, 50, 60, 75, 80, 100, 120, 150, 200, 250, 300, 400, 500])
        r = rng.choice([2, 3, 4])
        verb = {2: "doubles", 3: "triples", 4: "quadruples"}[r] + f" every {per}"
        prompt = f"The number of {thing} is {n0} and {verb}. Which expression gives the number after t {per}s?"
        correct = f"{n0}·{r}^t"
        ds = [(f"{n0}·{r}·t", "This models linear change (a fixed amount each period), not repeated multiplication."),
              (f"{n0} + {r}·t", "This adds a constant each period instead of multiplying."),
              (f"{n0}^t·{r}", "The repeating growth factor is the base raised to t, applied to the starting amount."),
              (f"{r}·t^{n0}" if n0 < 100 else f"({n0}·{r})^t", "The variable t belongs in the exponent, with base {0}.".format(r))]
        expl = f"Each {per} multiplies the amount by {r}, so after t {per}s the number is {correct}."
    elif d == "medium":
        n0 = rng.choice([100, 250, 500, 800, 1000, 1500, 2000, 5000])
        pct = rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25])
        up = rng.random() < 0.5
        f = (100 + pct) / 100 if up else (100 - pct) / 100
        word = "increases" if up else "decreases"
        kind = rng.randrange(3)
        n0 = n0 * 10 if kind == 0 else n0                    # a car, or a painting that gains value
        ctx = [f"The value of a {'painting' if up else 'car'} is ${n0} and {word} by {pct}% each year",
               f"A town's population is {n0} and {word} by {pct}% per year",
               f"An investment of ${n0} {word} by {pct}% each year"][kind]
        prompt = f"{ctx}. Which function gives the {'population' if kind == 1 else 'value'} V after t years?"
        correct = f"V(t) = {n0}({f:g})^t"
        wrong_f = (100 - pct) / 100 if up else (100 + pct) / 100
        ds = [(f"V(t) = {n0}({wrong_f:g})^t", f"A {pct}% {word.rstrip('s')} means a factor of {f:g}, not {wrong_f:g}."),
              (f"V(t) = {n0}({pct / 100:g})^t", "The factor is 1 ± the rate, not the rate alone."),
              (f"V(t) = {n0} {'+' if up else '−'} {pct / 100 * n0:g}t", "Percent change compounds (exponential), it doesn't add a fixed amount each year."),
              (f"V(t) = {n0}·{f:g}·t", "The time t belongs in the exponent.")]
        expl = f"A {pct}% {word.rstrip('s')} per year multiplies by {f:g} each year: {correct}."
    else:
        n0 = rng.choice([100, 200, 400, 500, 1000, 2000, 3000])
        r = rng.choice([2, 3, 4])
        k = rng.choice([k for k in (2, 3, 4, 5, 6, 8, 10, 12, 24) if k != r ** r])       # 4^(t/2) is 2^t
        verb = {2: "doubles", 3: "triples", 4: "quadruples"}[r]
        unit = rng.choice({"bacteria in a culture": ("hour",), "cells in a sample": ("hour", "day"), "views of a video": ("hour", "day"), "fruit flies in a jar": ("week",),
                           "users of an app": ("week", "month"), "subscribers to a newsletter": ("week", "month")}[thing])
        unit = (unit + "s", unit)
        prompt = (f"The number of {thing} is {n0} and {verb} every {k} {unit[0]}. Which function gives the "
                  f"number P after t {unit[0]}?")
        correct = f"P(t) = {n0}·{r}^(t/{k})"
        ds = [(f"P(t) = {n0}·{r}^({k}t)", "The number is multiplied once every {0} {1}, so the exponent is t/{0}.".format(k, unit[0])),
              (f"P(t) = {n0}·{r}^t", f"In this function the number {verb} every {unit[1]}, not every {k} {unit[0]}."),
              (f"P(t) = {n0}·{k}^(t/{r})", "The growth factor is {0}; the period is {1}.".format(r, k)),
              (f"P(t) = {n0}·({r}/{k})^t", "The period divides the exponent, not the base.")]
        expl = f"In t {unit[0]} there are t/{k} periods, each multiplying by {r}: {correct}."
    return _text_mc(rng, prompt, correct, ds, subskill="growth_decay", explanation=expl,
                    tags=["advanced-math", "exponential", "model"], est=90, verify=f"model {correct}")


def ex_interpret(rng, d):
    """Read parameters of an exponential model: initial value, rate, meaning."""
    n0 = rng.choice([50, 80, 120, 150, 200, 250, 300, 400, 500, 600, 750, 800, 1000, 1200, 2000])
    pct = rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30])
    if d == "medium" and pct < 10 and rng.random() < 0.6:       # a percent of one digit is always the shortest choice
        pct = rng.choice([10, 12, 15, 20, 25, 30])
    up = rng.random() < 0.5
    f = (100 + pct) / 100 if up else (100 - pct) / 100
    ctx = rng.choice([("the number of fish in a lake", "years", "fish"), ("the value, in dollars, of a collectible", "years", "dollars"),
                      ("the mass, in grams, of a yeast culture", "hours", "grams"), ("the number of members of a club", "months", "members")])
    rule = f"f(t) = {n0}({f:g})^t"
    if d == "easy":
        prompt = f"The function {rule} models {ctx[0]} t {ctx[1]} after it was first measured. What was the initial value?"
        val = n0
        expl = f"At t = 0, f(0) = {n0}·({f:g})⁰ = {n0}."
        rate = Fraction(100 + pct if up else 100 - pct, 100)
        ds = [(_rounded(n0 * rate), "That is about the value after one {0}.".format(ctx[1][:-1])), (pct, f"That is the percent by which the quantity changes each {ctx[1][:-1]}, not the starting value."), (_rounded(n0 * rate * rate), f"That is about the value after two {ctx[1]}."),
              (0, "At t = 0 the power is 1, not 0.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="growth_decay", explanation=expl,
                           tags=["advanced-math", "exponential", "interpret"], est=65, verify=f"f(0)={n0}")
    if d == "medium":
        prompt = f"The function {rule} models {ctx[0]} t {ctx[1]} after it was first measured. By what percent does the quantity {'increase' if up else 'decrease'} each {ctx[1][:-1]}?"
        val = pct
        expl = f"The factor {f:g} = 1 {'+' if up else '−'} {pct / 100:g}, so the quantity {'grows' if up else 'shrinks'} by {pct}% per {ctx[1][:-1]}."
        ds = [(round(f * 100), "{0}% is the factor as a percent; the change is the part above or below 100%.".format(round(f * 100))), (100 - pct if up else 100 + pct, f"Compare the factor {f:g} with 1. The difference is {pct / 100:g}, or {pct}%."), (Fraction(pct, 100), f"{pct / 100:g} as a percent is {pct}%."), (pct * 10, f"{pct / 100:g} as a percent is {pct}%.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="growth_decay", explanation=expl,
                           tags=["advanced-math", "exponential", "interpret"], fmt=lambda v: f"{float(v):g}%", est=80, verify=f"rate={pct}%")
    prompt = f"The function {rule} models {ctx[0]} t {ctx[1]} after it was first measured. Which statement best interprets the number {f:g} in this model?"
    correct = f"Each {ctx[1][:-1]}, the quantity is {f:g} times what it was the previous {ctx[1][:-1]}."
    one, moves, moved = ctx[1][:-1], "increases" if up else "decreases", ("rises", "twice", "doubles") if up else ("falls", "half", "halves")
    added = "The base is a multiplier, not an amount added or removed."
    first = f"The initial value is {n0}, the coefficient."
    span = f"The base {f:g} is a factor. It is not a number of {ctx[1]}."
    change = f"The change is {pct}%, the difference between {f:g} and 1."
    ds = by_length(rng, correct, [], [
        (f"Each {one}, the quantity {moved[0]} by {f:g}.", added, "added"),
        (f"Each {one}, the quantity {moves} by {f:g} {ctx[2]} compared with the previous {one}.", added, "added"),
        (f"When t = 0, the quantity is {f:g}.", first, "first"),
        (f"The quantity was {f:g} {ctx[2]} at the moment it was first measured, when t = 0.", first, "first"),
        (f"The quantity {moved[2]} every {f:g} {ctx[1]}.", span, "span"),
        (f"After {f:g} {ctx[1]} have passed, the quantity is {moved[1]} what it was at the start.", span, "span"),
        (f"Each {one}, the quantity {moved[0]} by {round(f * 100)}%.", change, "change"),
        (f"Each {one}, the quantity {moves} by {round(f * 100)}% of what it was the previous {one}.", change, "change")])
    expl = f"In f(t) = a·b^t, the base b = {f:g} is the factor applied each {ctx[1][:-1]}: a {pct}% {'increase' if up else 'decrease'}."
    return _text_mc(rng, prompt, correct, ds, subskill="growth_decay", explanation=expl,
                    tags=["advanced-math", "exponential", "interpret"], est=85, verify=f"base={f:g}")


def ex_periods(rng, d):
    """How many periods to reach a value / half-life / linear vs exponential tables."""
    if d == "easy":
        n0 = rng.choice([2, 3, 5, 10, 20, 25, 50, 100])
        thing, periods, most = rng.choice([("bacteria", ("hour", "day"), 10), ("cells", ("hour", "day"), 10), ("rabbits", ("year",), 5), ("subscribers", ("month", "year"), 5)])
        per = rng.choice(periods)
        r = rng.choice([v for v in (2, 3, 4, 5, 10) if v <= most])
        h = rng.randint(2, 5) if r <= 3 else rng.randint(2, 3)
        target = n0 * r ** h
        prompt = f"A count of {_count(n0, thing)} is multiplied by {r} every {per}. After how many {per}s will the count first reach {target}?"
        val = h
        expl = f"{n0}·{r}^t = {target} → {r}^t = {target // n0} = {r}^{h} → t = {h}."
        ds = [(h + 1, "That is one period too many."), (h - 1, "That is one period too few."), (target // n0, "That is the growth multiple, not the number of periods."), (Fraction(target, n0 * r), "Count how many times {0} must be multiplied in.".format(r))]
        return _numeric_mc(rng, prompt, val, ds, subskill="growth_decay", explanation=expl,
                           tags=["advanced-math", "exponential"], est=80, verify=f"{n0}*{r}^{h}={target}")
    if d == "medium":
        hl = rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 20, 25, 50, 100])
        n = rng.randint(2, 4)
        n0 = rng.choice([8, 16, 32, 40, 48, 64, 80, 96, 120, 160, 200, 240, 320, 400, 800])
        unit = rng.choice(["hours", "days", "years", "minutes"])
        val = Fraction(n0, 2 ** n)
        prompt = (f"A radioactive sample has a half-life of {hl} {unit}: every {hl} {unit}, half of it decays. "
                  f"If the sample starts at {n0} grams, how many grams remain after {hl * n} {unit}?")
        expl = f"{hl * n} {unit} is {n} half-lives; {n0} ÷ 2^{n} = {_count(val, 'grams')}."
        ds = [(Fraction(n0, 2), "That is after one half-life only."),
              (Fraction(n0, 2 * n), "Divide by 2 repeatedly ({0} times), not by 2·{0}.".format(n)),
              (Fraction(n0, 2 ** (n + 1)), f"That is after {n + 1} half-lives."),
              (Fraction(n0, 2 ** (n - 1)), f"That is after {_count(n - 1, 'half-lives') if n > 2 else 'one half-life'}.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="growth_decay", explanation=expl,
                           tags=["advanced-math", "exponential", "half-life"], est=90, verify=f"{n0}/2^{n}")
    # hard: which table shows exponential growth (text), with table stimulus of one data set
    kind = rng.choice(["exp", "lin"])
    r = rng.choice([2, 3, 4, 5])
    a = rng.choice([1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20])
    m = rng.randint(3, 25)
    xs = [0, 1, 2, 3]
    ys = [a * r ** x for x in xs] if kind == "exp" else [a + m * x for x in xs]
    stim = _table("Values of f", ["x", "f(x)"], [[x, y] for x, y in zip(xs, ys)])
    if kind == "exp":
        correct = f"f is exponential, because each output is {r} times the previous output."
        ds = [(f"f is linear, because each output increases by {ys[1] - ys[0]}.", f"The differences {ys[1] - ys[0]}, {ys[2] - ys[1]}, {ys[3] - ys[2]} are not constant."),
              (f"f is linear, because the outputs increase as x increases.", "Increasing outputs alone don't make a function linear; check the differences."),
              (f"f is exponential, because each output is {ys[1] - ys[0]} more than the previous output.", "Exponential growth is a constant ratio, not a constant difference."),
              ("f is neither linear nor exponential.", f"The ratios are all {r}, which is exponential.")]
        expl = f"Ratios of consecutive outputs: {ys[1]}/{ys[0]} = {ys[2]}/{ys[1]} = {ys[3]}/{ys[2]} = {r}, a constant ratio, so f is exponential."
    else:
        correct = f"f is linear, because each output is {m} more than the previous output."
        ds = [(f"f is exponential, because each output is {Fraction(ys[1], ys[0])} times the previous output.", f"The ratios {num_str(Fraction(ys[1], ys[0]))} and {num_str(Fraction(ys[2], ys[1]))} differ, so the ratio isn't constant."),
              (f"f is exponential, because the outputs increase as x increases.", "Increasing outputs alone don't make a function exponential; check the ratios."),
              (f"f is linear, because each output is {m} times the previous output.", "Linear growth is a constant difference, not a constant ratio."),
              ("f is neither linear nor exponential.", f"The differences are all {m}, which is linear.")]
        expl = f"Differences of consecutive outputs: {ys[1] - ys[0]}, {ys[2] - ys[1]}, {ys[3] - ys[2]}, a constant {m}, so f is linear."
    prompt = f"The table gives values of a function f with f(0) = {ys[0]} and f(3) = {ys[3]}. Which statement about f is supported by the table?"
    return _text_mc(rng, prompt, correct, ds, subskill="growth_decay", explanation=expl,
                    qtype="data_interpretation", tags=["advanced-math", "exponential", "table"], est=95,
                    stimulus=stim, verify=f"{kind} {ys}")


def exp_gridin(rng, d):
    """Grid-in exponential values."""
    if d == "easy":
        n0 = rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25])
        r, h = rng.choice([2, 3]), rng.randint(2, 5)
        prompt = f"A population of {n0} doubles every hour." if r == 2 else f"A population of {n0} triples every hour."
        prompt += f" What is the population after {h} hours?"
        val = n0 * r ** h
        expl = f"{n0} × {r}^{h} = {val}."
    elif d == "medium":
        r, h, final = rng.choice([2, 3, 4, 5]), rng.randint(2, 4), rng.randint(2, 60)
        n0 = final * r ** h
        prompt = f"A quantity of {n0} is divided by {r} every day. What is the quantity after {h} days?"
        val = final
        expl = f"{n0} ÷ {r}^{h} = {final}."
    else:
        n0 = rng.choice([100, 200, 300, 400, 500, 600, 800, 1000, 1200, 1500, 2000, 2500, 4000, 5000])
        pct = rng.choice([5, 10, 15, 20, 25, 30, 40, 50])
        f = Fraction(100 + pct, 100)
        val = n0 * f * f
        prompt = f"An account balance of ${n0} grows by {pct}% each year. What is the balance, in dollars, after 2 years?"
        expl = f"Growth of {pct}% multiplies the balance by {_dec(f)} each year: {n0} × {_dec(f)}² = {_dec(val)}."
    return _spr_num(prompt, val, subskill="growth_decay", explanation=expl,
                    tags=["advanced-math", "exponential", "grid-in"], est=85, verify=f"val={num_str(val)}")


exp_gridin.sat_only = True


# --------------------------------------------------------------------------- #
# two_way_tables
# --------------------------------------------------------------------------- #
def _two_way(rng, missing=False):
    rcat, ccat = rng.choice([                                # an answer and a group that go together
        (("Cats", "Dogs"), ("Urban", "Rural")), (("Cats", "Dogs"), ("Adults", "Students")), (("Fiction", "Nonfiction"), ("Adults", "Students")),
        (("Fiction", "Nonfiction"), ("Grade 9", "Grade 10")), (("Bus", "Bike"), ("Grade 9", "Grade 10")), (("Bus", "Bike"), ("Morning", "Evening")),
        (("Coffee", "Tea"), ("Morning", "Evening")), (("Coffee", "Tea"), ("Weekday", "Weekend")), (("Coffee", "Tea"), ("Adults", "Students")),
        (("Soccer", "Basketball"), ("Grade 9", "Grade 10")), (("Soccer", "Basketball"), ("Urban", "Rural")), (("Left-handed", "Right-handed"), ("Grade 9", "Grade 10")),
        (("Left-handed", "Right-handed"), ("Adults", "Students"))])
    a, b, c, d = (rng.randint(5, 60) for _ in range(4))
    total = a + b + c + d
    rows = [[rcat[0], a, b, a + b], [rcat[1], c, d, c + d], ["Total", a + c, b + d, total]]
    stim = _table("Survey responses", ["", ccat[0], ccat[1], "Total"], rows)
    return rcat, ccat, a, b, c, d, total, stim


def tw_probability(rng, d):
    """Marginal (easy), joint (medium), conditional (hard) probability."""
    rcat, ccat, a, b, c, e, total, stim = _two_way(rng)
    if d == "easy":
        val = Fraction(a + b, total)
        prompt = f"The table shows {total} survey responses. If one response is chosen at random, what is the probability that it is in the “{rcat[0]}” row?"
        expl = f"The “{rcat[0]}” row totals {a} + {b} = {a + b} of {total}: {num_str(val)}."
        ds = [(Fraction(a, total), f"This uses only one cell ({a}), not the whole row."),
              (Fraction(c + e, total), "This is the probability of the other row."),
              (Fraction(a + c, total), f"That is the “{ccat[0]}” column, not the “{rcat[0]}” row."),
              (Fraction(a + b, c + e), "Divide by the grand total, not by the other row."),
              (Fraction(a, a + b), f"That is the share of “{ccat[0]}” within the row.")]
    elif d == "medium":
        val = Fraction(a, total)
        prompt = f"The table shows {total} survey responses. If one response is chosen at random, what is the probability that it is both “{rcat[0]}” and “{ccat[0]}”?"
        expl = f"That single cell holds {a} of the {total} responses: {num_str(val)}."
        ds = [(Fraction(a, a + b), f"This divides by the “{rcat[0]}” row. The response is chosen from all {total}."),
              (Fraction(a, a + c), f"This divides by the “{ccat[0]}” column. The response is chosen from all {total}."),
              (Fraction(a + b, total), "This is the whole row, not the single cell."),
              (Fraction(a + b + c, total), "'Both' means the single cell, not either/or.")]
    else:
        val = Fraction(a, a + c)
        prompt = f"The table shows {total} survey responses. Given that a response is “{ccat[0]}”, what is the probability that it is also “{rcat[0]}”?"
        expl = f"Restrict to the “{ccat[0]}” column ({a} + {c} = {a + c}); of those, {a} are “{rcat[0]}”: {num_str(val)}."
        ds = [(Fraction(a, total), f"The response is known to be “{ccat[0]}”, so divide by {a + c}, not by {total}."),
              (Fraction(a, a + b), f"This divides by the “{rcat[0]}” row. The response is known to be “{ccat[0]}”, so divide by that column."),
              (Fraction(c, a + c), "This is the probability of the other row in the column."),
              (Fraction(a + c, total), "That is the probability of the column itself.")]
    return _numeric_mc(rng, prompt, val, _chances(ds), subskill="conditional_probability", explanation=expl,
                       qtype="data_interpretation", est=90, tags=["data", "probability", "table"],
                       verify=f"P={num_str(val)}", stimulus=stim)


def tw_count(rng, d):
    """Read or reconstruct counts from a two-way table."""
    rcat, ccat, a, b, c, e, total, stim = _two_way(rng)
    if d == "easy":
        which = rng.choice(["cell", "row", "col"])
        if which == "cell":
            prompt = f"According to the table of {total} responses, how many responses were “{rcat[1]}” and “{ccat[1]}”?"
            val = e
            expl = f"The cell in the “{rcat[1]}” row and “{ccat[1]}” column is {e}."
            ds = [(c, "That is the other cell in the row."), (b, "That is the other cell in the column."), (c + e, "That is the row total, not the single cell."), (b + e, "That is the column total.")]
        elif which == "row":
            prompt = f"According to the table of {total} responses, how many responses in all were “{rcat[0]}”?"
            val = a + b
            expl = f"Add across the row: {a} + {b} = {a + b}."
            ds = [(a, "That is one cell, not the whole row."), (a + c, "That is a column total."), (c + e, "That is the other row."), (total, "That is the grand total.")]
        else:
            prompt = f"According to the table of {total} responses, how many responses came from the “{ccat[1]}” group?"
            val = b + e
            expl = f"Add down the column: {b} + {e} = {b + e}."
            ds = [(a + c, "That is the other column."), (e, "That is one cell, not the whole column."), (c + e, "That is a row total."), (total, "That is the grand total.")]
    elif d == "medium":
        rows = [[rcat[0], a, "?", a + b], [rcat[1], c, e, c + e], ["Total", a + c, b + e, total]]
        stim = _table("Survey responses", ["", ccat[0], ccat[1], "Total"], rows)
        prompt = f"In the table of {total} responses, one value is missing. How many responses were “{rcat[0]}” and “{ccat[1]}”?"
        val = b
        expl = f"Row total minus the known cell: {a + b} − {a} = {b} (check: column {b} + {e} = {b + e})."
        ds = [(a, "That is the known cell in the row."), (a + b, "That is the row total; subtract the known cell."), (e, "That is the other cell in the column."), (b + e, "That is the column total; subtract the known cell of the column.")]
    else:
        rows = [[rcat[0], a, "?", a + b], [rcat[1], "?", e, c + e], ["Total", a + c, b + e, total]]
        stim = _table("Survey responses", ["", ccat[0], ccat[1], "Total"], rows)
        if b == e:
            return tw_count(rng, d)
        # Ask "how many more" of the larger group, so the answer is positive.
        more, fewer = (rcat[0], rcat[1]) if b > e else (rcat[1], rcat[0])
        prompt = f"Two values in the table of {total} responses are missing. How many more responses were “{more}” than “{fewer}” in the “{ccat[1]}” column?"
        val = abs(b - e)
        expl = (f"Missing “{rcat[0]}”/“{ccat[1]}” = {a + b} − {a} = {b}; the “{rcat[1]}”/“{ccat[1]}” cell is {e}. "
                f"Then {max(b, e)} − {min(b, e)} = {val}.")
        ds = [(b, "That is one of the missing values, not the difference."), (b + e, f"That is the total of the “{ccat[1]}” column; subtract the two cells instead of adding them."), (abs(a - c), f"That is the difference in the “{ccat[0]}” column."), (e, f"That is the “{rcat[1]}” cell, not the difference.")]
        ds = [(v, why) for v, why in ds if v]
    return _numeric_mc(rng, prompt, val, ds, subskill="conditional_probability", explanation=expl,
                       qtype="data_interpretation", est=75 if d == "easy" else 95,
                       tags=["data", "table"], verify=f"val={val}", stimulus=stim)


def tw_fraction_percent(rng, d):
    """Fraction/percent of a group from a two-way table."""
    rcat, ccat, a, b, c, e, total, stim = _two_way(rng)
    if d == "easy":
        val = Fraction(a, a + b)
        prompt = f"Based on the table of {total} responses, what fraction of the “{rcat[0]}” responses were “{ccat[0]}”?"
        expl = f"{a} of the {a + b} “{rcat[0]}” responses were “{ccat[0]}”: {num_str(val)}."
        ds = [(Fraction(a, total), "Use the row total as the denominator, not the grand total."), (Fraction(a, a + c), "That is the fraction of the column, not the row."), (Fraction(b, a + b), "That is the fraction that were “{0}”.".format(ccat[1])), (Fraction(a + b, total), "That is the row's share of all responses.")]
    elif d == "medium":
        pct = _rounded(Fraction(100 * c, a + c))
        val = pct
        prompt = f"Based on the table of {total} responses, approximately what percent of the “{ccat[0]}” responses were “{rcat[1]}”?"
        expl = f"The “{ccat[0]}” column has {a + c} responses, and {c} of them are “{rcat[1]}”: {c}/{a + c} × 100 {_is(Fraction(100 * c, a + c), 0)}%."
        ds = [(_rounded(Fraction(100 * c, total)), "Divide by the column total, not by the grand total."), (_rounded(Fraction(100 * c, c + e)), "Divide by the column total, not by the row total."), (100 - pct, "That is the percent that were “{0}”.".format(rcat[0])), (_rounded(Fraction(100 * (a + c), total)), f"That is the percent of all responses that were “{ccat[0]}”.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="conditional_probability", explanation=expl,
                           qtype="data_interpretation", est=90, tags=["data", "table", "percent"],
                           fmt=lambda v: f"{num_str(v)}%", verify=f"{c}/{a + c}", stimulus=stim)
    else:
        n = rng.choice([200, 300, 400, 500, 1000, 1200, 1500, 2000])
        val = _rounded(Fraction(n * (a + c), total))
        prompt = (f"The table shows a random sample of {total} responses from a population of {n}. Based on the "
                  f"sample, approximately how many people in the whole population would be expected to be “{ccat[0]}”?")
        expl = f"In the sample, {a + c} of {total} are “{ccat[0]}”. The same share of the population is {a + c}/{total} × {n} {_is(Fraction(n * (a + c), total), 0)}."
        ds = [(a + c, "That is the number in the sample; scale it to the population."), (_rounded(Fraction(n * a, total)), "Use the whole “{0}” column, not one cell.".format(ccat[0])), (_rounded(Fraction(n * (b + e), total)), "That is the expected number for “{0}”.".format(ccat[1])), (_rounded(Fraction(n * (a + b), total)), f"That is the expected number for “{rcat[0]}”.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="conditional_probability", explanation=expl,
                       qtype="data_interpretation", est=90, tags=["data", "table"],
                       verify=f"val={num_str(val)}", stimulus=stim)


def tw_compare(rng, d):
    """Which group is more likely / statement supported (text)."""
    rcat, ccat, a, b, c, e, total, stim = _two_way(rng)
    p_col0 = Fraction(a, a + c)   # P(rcat0 | ccat0)
    p_col1 = Fraction(b, b + e)   # P(rcat0 | ccat1)
    if p_col0 == p_col1 or f"{float(p_col0):.2f}" == f"{float(p_col1):.2f}":        # the notes show two decimals
        return tw_compare(rng, d)
    hi_col = ccat[0] if p_col0 > p_col1 else ccat[1]
    lo_col = ccat[1] if hi_col == ccat[0] else ccat[0]
    r0, r1 = rcat
    if d == "easy":                                          # counts; the higher tiers compare shares
        if a == b or a + b == c + e or (a == c if a > b else b == e):
            return tw_compare(rng, d)
        hi, lo = (ccat[0], ccat[1]) if a > b else (ccat[1], ccat[0])
        most, least = (r0, r1) if a + b > c + e else (r1, r0)
        here, col = (a, a + c) if a > b else (b, b + e)
        prompt = f"Which statement is supported by the table of {total} responses?"
        correct = f"There are more “{r0}” responses from “{hi}” than from “{lo}”."
        ds = [(f"There are more “{r0}” responses from “{lo}” than from “{hi}”.", f"The table shows {max(a, b)} for “{hi}” and {min(a, b)} for “{lo}”."),
              (f"There are more “{least}” responses than “{most}” responses in all.", f"The totals are {max(a + b, c + e)} for “{most}” and {min(a + b, c + e)} for “{least}”."),
              (f"{'Fewer' if 2 * here > col else 'More'} than half of the responses from “{hi}” are “{r0}”.", f"The table shows {here} of the {col} responses from “{hi}” as “{r0}”.")]
        expl = f"In the “{r0}” row, the table shows {a} for “{ccat[0]}” and {b} for “{ccat[1]}”, so there are more from “{hi}”."
        return _text_mc(rng, prompt, correct, ds, subskill="conditional_probability", explanation=expl,
                        qtype="data_interpretation", est=75, tags=["data", "table", "compare"], verify=f"{a} vs {b}", stimulus=stim)
    if d != "hard":
        prompt = (f"Based on the table of {total} responses, which statement correctly compares the "
                  f"“{ccat[0]}” and “{ccat[1]}” groups?")
        correct = f"A “{hi_col}” response is more likely than a “{lo_col}” response to be “{rcat[0]}”."
        ds = [(f"A “{lo_col}” response is more likely than a “{hi_col}” response to be “{rcat[0]}”.",
               f"Compare proportions: {a}/{a + c} ≈ {float(p_col0):.2f} vs {b}/{b + e} ≈ {float(p_col1):.2f}."),
              (f"The two groups are equally likely to be “{rcat[0]}”.", f"The shares differ: {a}/{a + c} ≈ {float(p_col0):.2f} and {b}/{b + e} ≈ {float(p_col1):.2f}."),
              (f"A “{hi_col}” response is more likely to be “{rcat[0]}” because the “{hi_col}” column has more responses.",
               "Likelihood depends on the proportion within the group, not the group's size."),
              (f"Every “{hi_col}” response is “{rcat[0]}”.", "The “{0}” column contains both rows.".format(hi_col))]
        expl = (f"Compare the share of “{rcat[0]}” within each group. For “{ccat[0]}” it is {a}/{a + c} ≈ {float(p_col0):.2f}, and for “{ccat[1]}” it is "
                f"{b}/{b + e} ≈ {float(p_col1):.2f}. The larger share is that of “{hi_col}”.")
    else:
        prompt = f"Based on the table of {total} responses, which of the following statements must be true?"
        bigger_col = ccat[0] if a + c > b + e else ccat[1]
        if a + c == b + e:
            return tw_compare(rng, d)
        correct = f"The proportion of “{rcat[0]}” responses is higher among “{hi_col}” responses than among “{lo_col}” responses."
        ds = [(f"The proportion of “{rcat[0]}” responses is higher among “{lo_col}” responses than among “{hi_col}” responses.",
               f"{float(p_col0):.2f} vs {float(p_col1):.2f}: the higher proportion is in “{hi_col}”."),
              (f"More than half of all responses are “{rcat[0]}”." if 2 * (a + b) <= total else f"Fewer than half of all responses are “{rcat[0]}”.",
               f"“{rcat[0]}” accounts for {a + b} of {total} responses."),
              (f"The “{bigger_col}” group has a higher proportion of “{rcat[0]}” responses simply because it is the larger group.",
               "Group size doesn't determine the within-group proportion."),
              (f"Exactly {a + b} of the “{ccat[0]}” responses are “{rcat[0]}”.", f"The “{ccat[0]}” column has {a} “{rcat[0]}” responses; {a + b} is the row total.")]
        expl = (f"Within “{ccat[0]}”: {a}/{a + c} ≈ {float(p_col0):.2f}; within “{ccat[1]}”: {b}/{b + e} ≈ {float(p_col1):.2f}. "
                f"So the proportion is higher among “{hi_col}”.")
    return _text_mc(rng, prompt, correct, ds, subskill="conditional_probability", explanation=expl,
                    qtype="data_interpretation", est=100, tags=["data", "table", "compare"],
                    verify=f"{float(p_col0):.3f} vs {float(p_col1):.3f}", stimulus=stim)


def tw_gridin(rng, d):
    """Grid-in from a two-way table."""
    rcat, ccat, a, b, c, e, total, stim = _two_way(rng)
    if d == "easy":
        prompt = f"The table shows {total} survey responses. How many responses were “{rcat[0]}” and “{ccat[1]}”?"
        val = b
        expl = f"Read the “{rcat[0]}” row, “{ccat[1]}” column: {b}."
    elif d == "medium":
        prompt = f"The table shows {total} survey responses. If one response is selected at random, what is the probability that it is “{rcat[1]}”?"
        val = Fraction(c + e, total)
        expl = f"({c} + {e})/{total} = {num_str(val)}."
    else:
        prompt = f"The table shows {total} survey responses. If a “{ccat[1]}” response is selected at random, what is the probability that it is “{rcat[1]}”?"
        val = Fraction(e, b + e)
        expl = f"{e}/({b} + {e}) = {num_str(val)}."
    return _spr_num(prompt, val, subskill="conditional_probability", explanation=expl,
                    tags=["data", "table", "grid-in"], est=85, verify=f"val={num_str(val)}", stimulus=stim)


tw_gridin.sat_only = True


# --------------------------------------------------------------------------- #
# scatterplots
# --------------------------------------------------------------------------- #
_SP_UP = [("study time (hours)", "test score", "points", "hour"), ("temperature (°C)", "number of ice creams sold", "ice creams", "degree"),
          ("years since 2010", "price (dollars)", "dollars", "year"), ("weeks since planting", "plant height (centimeters)", "centimeters", "week")]
_SP_DOWN = [("age of car (years)", "value (thousands of dollars)", "thousand dollars", "year"), ("days since delivery", "stock on hand (boxes)", "boxes", "day"),
            ("minutes since the drain opened", "water in the tub (gallons)", "gallons", "minute")]


def _sp_setting(rng, m, b):
    """Two variables that move in the direction of the slope, and an intercept that keeps y positive."""
    if m > 0:
        return (*rng.choice(_SP_UP), max(b, 4))
    return (*rng.choice(_SP_DOWN), 13 * -m + rng.randint(4, 30))


def _scatter(rng, m, b, n=7, xmax=14):
    xs = sorted(rng.sample(range(1, xmax), n))
    pts = [[x, m * x + b + rng.randint(-3, 3)] for x in xs]
    return pts, {"type": "figure", "figure": {"kind": "scatter", "caption": "Scatterplot with line of best fit",
                                             "points": pts, "line": {"m": m, "b": b}, "xlabel": "x"}}


def sp_interpret(rng, d):
    """Interpret slope (easy) / intercept (medium) / in context (hard)."""
    m = rng.choice([v for v in range(-9, 10) if v != 0])
    b = rng.choice([v for v in range(-8, 41) if v and abs(v) != abs(m)])
    pts, fig = _scatter(rng, m, b)
    eq = f"y = {_lin(m, b)}"
    if d == "easy":
        prompt = f"The line of best fit for the scatterplot is {eq}. Which statement best interprets the slope of this model?"
        correct = f"For each increase of 1 in x, y {'increases' if m > 0 else 'decreases'} by about {abs(m)}."
        ds = [(f"For each increase of 1 in x, y {'increases' if b > 0 else 'decreases'} by about {abs(b)}.", "That is the y-intercept's value, not the slope."),
              (f"When x is 0, y is about {_m(m)}.", "That describes the intercept, not the slope; the slope is the rate."),
              (f"For each increase of 1 in y, x {'increases' if m > 0 else 'decreases'} by about {abs(m)}.", "This reverses the roles of x and y."),
              (f"For each increase of 1 in x, y {'decreases' if m > 0 else 'increases'} by about {abs(m)}.", "The sign of the slope gives the direction of change.")]
        expl = f"In {eq}, the slope {_m(m)} is the predicted change in y per unit increase in x."
        verify = f"slope={m}"
    elif d == "medium":
        prompt = f"The line of best fit for the scatterplot is {eq}. Which statement best interprets the y-intercept of this model?"
        correct = f"When x is 0, the predicted value of y is about {_m(b)}."
        ds = [(f"For each increase of 1 in x, y changes by about {_m(b)}.", "That describes the slope's role, not the intercept."),
              (f"When x is 0, the predicted value of y is about {_m(m)}.", "The intercept is the constant term, not the slope."),
              (f"When y is 0, the predicted value of x is about {_m(b)}.", "The y-intercept is the value of y when x = 0, not the reverse."),
              (f"The maximum value of y is about {_m(b)}.", "The intercept is a starting value, not a maximum.")]
        expl = f"In {eq}, the y-intercept {_m(b)} is the predicted y when x = 0."
        verify = f"intercept={b}"
    else:
        m = max(-5, m)
        xl, yl, unit, xunit, b = _sp_setting(rng, m, abs(b) + 10)
        pts, fig = _scatter(rng, m, b)
        fig["figure"]["xlabel"] = xl
        eq = f"y = {_lin(m, b)}"
        prompt = (f"The scatterplot shows {yl} (y) versus {xl} (x) for a sample, and the line of best fit is {eq}. "
                  f"Which statement is the best interpretation of the number {abs(m)} in this context?")
        correct = f"For each additional {xunit}, the predicted {yl.split(' (')[0]} {'increases' if m > 0 else 'decreases'} by about {_count(abs(m), unit)}."
        ds = [(f"When x is 0, the predicted {yl.split(' (')[0]} is about {_count(abs(m), unit)}.", "That would describe the intercept, which is {0}.".format(b)),
              (f"For each additional {xunit}, the predicted {yl.split(' (')[0]} {'decreases' if m > 0 else 'increases'} by about {_count(abs(m), unit)}.", "The sign of the slope is {0}.".format("positive" if m > 0 else "negative")),
              (f"The {yl.split(' (')[0]} is exactly {_count(abs(m), unit)} for every data point.", "A line of best fit predicts; it doesn't fit every point exactly."),
              (f"For each increase of {_count(1, unit)} in the {yl.split(' (')[0]}, x increases by about {abs(m)}.", "This reverses the roles of x and y.")]
        expl = f"The slope {_m(m)} is the predicted change in y ({yl}) per unit of x ({xl})."
        verify = f"slope={m}"
    return _text_mc(rng, prompt, correct, ds, subskill="model_interpret", explanation=expl, years=("2010",),
                    qtype="data_interpretation", est=85, tags=["data", "scatterplot"], verify=verify, stimulus=fig)


def sp_predict(rng, d):
    """Predict y from x (easy), the change in y for a change in x (medium), solve for x (hard)."""
    m = rng.choice([v for v in range(-9, 10) if v != 0])
    b = rng.choice([v for v in range(-8, 41) if v])
    pts, fig = _scatter(rng, m, b)
    eq = f"y = {_lin(m, b)}"
    if d == "medium":
        if abs(m) == 1:
            return sp_predict(rng, d)
        k, way = rng.randint(2, 12), "increase" if m > 0 else "decrease"
        val = abs(m) * k
        prompt = f"The line of best fit for the scatterplot is {eq}. According to the model, when x increases by {k}, by how much does the predicted value of y {way}?"
        expl = f"The slope is {_m(m)}, so y {way}s by {abs(m)} for each increase of 1 in x. For an increase of {k}, it {way}s by {abs(m)}·{k} = {val}."
        ds = [(abs(m), f"That is the change for an increase of 1 in x, not {k}."), (abs(m * k + b), f"That comes from the predicted value at x = {k}. The question asks for the change."), (abs(m) + k, "Multiply the slope by the change in x; don't add."),
              (Fraction(k, abs(m)), "Multiply by the slope; don't divide.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="model_interpret", explanation=expl,
                           qtype="data_interpretation", est=85, tags=["data", "scatterplot"], verify=f"change={val}", stimulus=fig)
    if d == "easy":
        k = rng.randint(2, 14)
        y = m * k + b
        prompt = rng.choice([f"The line of best fit for the scatterplot is {eq}. Based on this model, what value of y is predicted when x = {k}?",
                             f"A line of best fit for the data shown is {eq}. According to the model, what is the predicted value of y for x = {k}?"])
        expl = f"Substitute x = {k}: y = {_t(m, f'({k})')} {_pm(b)} = {_m(y)}."
        ds = [(m * k, "You left off the y-intercept term."), (m + k + b, f"Multiply {_m(m)} by {k}; don't add them."), (m * k - b, f"The constant is {_m(b)}; this uses {_m(-b)}."), (k * b + m, f"The slope, {_m(m)}, is multiplied by x, not the constant.")]
        val = y
    else:
        k = rng.randint(2, 14)
        y = m * k + b
        prompt = f"The line of best fit for the scatterplot is {eq}. According to the model, for what value of x is the predicted value of y equal to {_m(y)}?"
        expl = f"Solve {_m(y)} = {_lin(m, b)}: {_t(m, 'x')} = {_m(y - b)}, so x = {k}."
        ds = [(y - b, "Divide by the slope after subtracting the intercept."), (Fraction(y + b, m), "Subtract the intercept; don't add it."), (m * y + b, "This evaluates the model at x = {0} instead of solving for x.".format(_m(y))), (-k, "The size is right, but the sign is wrong.")]
        val = k
    return _numeric_mc(rng, prompt, val, ds, subskill="model_interpret", explanation=expl,
                       qtype="data_interpretation", est=85, tags=["data", "scatterplot"], verify=f"y={y} at x={k}", stimulus=fig)


def sp_residual(rng, d):
    """Points above/below the line; residual of a data point."""
    m = rng.choice([v for v in range(-6, 7) if v != 0])
    b = rng.randint(1, 30)
    pts, fig = _scatter(rng, m, b)
    eq = f"y = {_lin(m, b)}"
    if d == "easy":                                          # gaps that can be seen on a phone: a tenth of the height or more
        tall = abs(m) * (pts[-1][0] - pts[0][0]) + 10
        for p in pts:
            p[1] = m * p[0] + b + rng.choice([-1, 1]) * rng.randint(math.ceil(0.1 * tall), math.ceil(0.22 * tall))
    above = [p for p in pts if p[1] > m * p[0] + b]
    below = [p for p in pts if p[1] < m * p[0] + b]
    if d == "easy" and not 2 <= len(above) <= len(pts) - 2:
        return sp_residual(rng, d)
    if d == "easy":
        val = len(above)
        prompt = f"The scatterplot shows {len(pts)} data points and the line of best fit {eq}. For how many of the data points is the actual y-value greater than the value predicted by the line?"
        expl = f"A point lies above the line when y > {_lin(m, b)}; that holds for {val} of the points."
        ds = [(len(below), "That counts the points below the line."), (len(pts), "Not every point is above the line."), (val + 1, "This counts one point that lies below the line."), (val - 1, "This leaves out one of the points above the line.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="model_interpret", explanation=expl,
                           qtype="data_interpretation", est=85, tags=["data", "scatterplot", "residual"], verify=f"above={val}", stimulus=fig)
    pt = rng.choice([p for p in pts if p[1] != m * p[0] + b] or pts)
    pred = m * pt[0] + b
    res = pt[1] - pred
    if d == "medium":
        prompt = f"The line of best fit for the scatterplot is {eq}. One data point is ({pt[0]}, {_m(pt[1])}). What is the actual y-value of this point minus the value that the line predicts at x = {pt[0]}?"
        val = res
        expl = f"The line predicts y = {_m(m)}·{pt[0]} {_pm(b)} = {_m(pred)}. The difference is {_m(pt[1])} − {_br(pred)} = {_m(res)}."
        ds = [(-res, "This is the predicted value minus the actual one."), (pred, "That is the predicted value, not the difference."), (pt[1], "That is the actual value, not the difference."), (pt[1] + pred, "Subtract the predicted value; don't add it.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="model_interpret", explanation=expl,
                           qtype="data_interpretation", est=90, tags=["data", "scatterplot", "residual"], verify=f"res={res}", stimulus=fig)
    prompt = f"The line of best fit for the scatterplot is {eq}. Which of the following statements about the data point ({pt[0]}, {_m(pt[1])}) is true?"
    correct = f"The actual y-value is {abs(res)} {'greater' if res > 0 else 'less'} than the value predicted by the line."
    ds = [(f"The actual y-value is {abs(res)} {'less' if res > 0 else 'greater'} than the value predicted by the line.", f"The line predicts {_m(pred)}; the actual {_m(pt[1])} is {'above' if res > 0 else 'below'} it."),
          (f"The point lies exactly on the line of best fit, so its actual and predicted y-values are equal.", f"The line predicts {_m(pred)}, not {_m(pt[1])}."),
          (f"The value predicted by the line at x = {pt[0]} is {_m(pt[1])}, the same as the actual y-value.", f"{_m(pt[1])} is the actual value; the prediction is {_m(pred)}."),
          (f"The actual y-value is {abs(res) + abs(m)} {'greater' if res > 0 else 'less'} than the predicted value.", f"The line predicts {_m(pred)}, so the difference is {abs(res)}.")]
    expl = f"Predicted y = {_m(pred)}; actual = {_m(pt[1])}; the difference is {_m(res)}."
    return _text_mc(rng, prompt, correct, ds, subskill="model_interpret", explanation=expl,
                    qtype="data_interpretation", est=95, tags=["data", "scatterplot", "residual"], verify=f"res={res}", stimulus=fig)


def sp_association(rng, d):
    """Direction/strength of association; choose the best-fit equation."""
    m = rng.choice([v for v in range(-6, 7) if v != 0])
    b = rng.randint(0, 30)
    pts, fig = _scatter(rng, m, b)
    if d == "easy":
        xl, yl, _, _, b = _sp_setting(rng, m, b)
        pts, fig = _scatter(rng, m, b)
        fig["figure"]["xlabel"] = xl
        prompt = f"The scatterplot shows {yl} (y) versus {xl} (x). The line of best fit is y = {_lin(m, b)}. Which statement best describes the association between the variables?"
        correct = ("There is a positive linear association: as x increases, y tends to increase." if m > 0
                   else "There is a negative linear association: as x increases, y tends to decrease.")
        ds = [("There is a negative linear association: as x increases, y tends to decrease." if m > 0
               else "There is a positive linear association: as x increases, y tends to increase.", "The trend goes the other way."),
              ("There is no association between the variables, because the points do not all lie on one line.", "The points follow a clear linear trend."),
              ("The association is nonlinear, because y changes by different amounts between points.", "Small scatter around a line is still a linear association."),
              ("There is a positive association because all y-values are positive." if m < 0 else "There is a negative association because the slope is less than 10.",
               "The direction of association comes from the trend, not the sign or size of the values.")]
        expl = f"The slope of the trend is {_m(m)}, so y tends to {'increase' if m > 0 else 'decrease'} as x increases."
        verify = f"m={m}"
    elif d == "medium":
        prompt = (f"The line of best fit in the scatterplot passes through the points ({pts[0][0]}, {_m(m * pts[0][0] + b)}) and "
                  f"({pts[-1][0]}, {_m(m * pts[-1][0] + b)}). Which equation represents the line?")
        correct = f"y = {_lin(m, b)}"
        x0, y0 = pts[0][0], m * pts[0][0] + b
        ds = [(f"y = {_lin(-m, b)}", "The line {0}, so the slope should be {1}.".format("rises" if m > 0 else "falls", "positive" if m > 0 else "negative")),
              (f"y = {_lin(b, m)}", "The slope and intercept are swapped."),
              (f"y = {_lin(m, y0)}", f"{_m(y0)} is y at x = {x0}, not at x = 0."),
              (f"y = {_lin(2 * m, b)}", f"The slope is {_m(m)}; this is twice as steep.")]
        expl = f"Slope = ({_m(m * pts[-1][0] + b)} − ({_m(m * pts[0][0] + b)}))/({pts[-1][0]} − {pts[0][0]}) = {_m(m)}; intercept {_m(b)}."
        verify = f"y={m}x+{b}"
    else:
        xl, yl, unit, xunit, b = _sp_setting(rng, m, b)
        pts, fig = _scatter(rng, m, b)
        first, last = pts[0][0], pts[-1][0]
        between = [v for v in range(first + 1, last) if v not in [p[0] for p in pts]]
        inside = bool(between) and rng.random() < 0.5
        k = rng.choice(between) if inside else last + rng.randint(5, 15)
        prompt = (f"The scatterplot shows {yl} versus {xl} for x-values from {pts[0][0]} to {pts[-1][0]}, with line of best fit "
                  f"y = {_lin(m, b)}. A student uses the model to predict y when x = {k}. Which statement best describes this prediction?")
        beyond = "It goes beyond the range of the observed data, so it may be unreliable."
        within = "It stays within the range of the observed data, so it is a reasonable estimate."
        correct = within if inside else beyond
        where = f"The observed x-values run from {first} to {last}, and {k} lies {'between them' if inside else 'outside that range'}."
        ds = [(beyond if inside else within, where),
              (f"It is certain to be exact, because the model gives the single value y = {_m(m * k + b)}.", "A line of best fit gives an estimate; the data points themselves do not all lie on it."),
              (f"It cannot be made, because x = {k} does not appear among the data points.", "The equation gives a value of y for any x.")]
        expl = where + (" The model can be used there with some confidence." if inside else " Nothing in the data shows that the trend goes on that far.")
        verify = f"{'inside' if inside else 'outside'} x={k}"
    return _text_mc(rng, prompt, correct, ds, subskill="model_interpret", explanation=expl, years=("2010",),
                    qtype="data_interpretation", est=85, tags=["data", "scatterplot", "association"], verify=verify, stimulus=fig)


def sp_gridin(rng, d):
    """Grid-in prediction from a line of best fit."""
    m = rng.choice([v for v in range(1, 10)])
    b = rng.randint(1, 40)
    pts, fig = _scatter(rng, m, b)
    if d == "easy":
        k = rng.randint(2, 14)
        prompt = f"The line of best fit for the scatterplot is y = {_lin(m, b)}. What value of y does the model predict when x = {k}?"
        val = m * k + b
        expl = f"{_t(m, f'({k})')} + {b} = {val}."
    elif d == "medium":
        k = rng.randint(2, 14)
        y = m * k + b
        prompt = f"The line of best fit for the scatterplot is y = {_lin(m, b)}. For what value of x does the model predict y = {y}?"
        val = k
        expl = f"{y} − {b} = {_t(m, 'x')} → x = {k}."
    else:
        pt = rng.choice([p for p in pts if p[1] > m * p[0] + b] or pts)
        pred = m * pt[0] + b
        prompt = f"The line of best fit for the scatterplot is y = {_lin(m, b)}. One data point is ({pt[0]}, {pt[1]}). By how much does the actual y-value exceed the value predicted by the line?"
        val = max(pt[1] - pred, 0)
        if val == 0:
            return sp_gridin(rng, d)
        expl = f"Predicted {pred}; {pt[1]} − {pred} = {val}."
    return _spr_num(prompt, val, subskill="model_interpret", explanation=expl,
                    tags=["data", "scatterplot", "grid-in"], est=85, verify=f"val={val}", stimulus=fig)


sp_gridin.sat_only = True


# --------------------------------------------------------------------------- #
# Family registry
# --------------------------------------------------------------------------- #
FAMILIES = {
    "word_problems": {
        "easy": [wp_fee_rate, wp_two_numbers, wp_consecutive, wp_expression, wp_rate_time, wp_age_money, wp_gridin],
        "medium": [wp_fee_rate, wp_two_numbers, wp_consecutive, wp_expression, wp_rate_time, wp_age_money, wp_gridin],
        "hard": [wp_fee_rate, wp_two_numbers, wp_consecutive, wp_expression, wp_rate_time, wp_age_money, wp_gridin],
    },
    "absolute_value": {
        "easy": [ab_solve, ab_evaluate, ab_inequality, ab_model, ab_gridin],
        "medium": [ab_solve, ab_evaluate, ab_inequality, ab_model, ab_gridin],
        "hard": [ab_solve, ab_evaluate, ab_inequality, ab_model, ab_gridin],
    },
    "exponential": {
        "easy": [ex_value, ex_model, ex_interpret, ex_periods, exp_gridin],
        "medium": [ex_value, ex_model, ex_interpret, ex_periods, exp_gridin],
        "hard": [ex_value, ex_model, ex_interpret, ex_periods, exp_gridin],
    },
    "two_way_tables": {
        "easy": [tw_probability, tw_count, tw_fraction_percent, tw_compare, tw_gridin],
        "medium": [tw_probability, tw_count, tw_fraction_percent, tw_compare, tw_gridin],
        "hard": [tw_probability, tw_count, tw_fraction_percent, tw_compare, tw_gridin],
    },
    "scatterplots": {
        "easy": [sp_interpret, sp_predict, sp_residual, sp_association, sp_gridin],
        "medium": [sp_interpret, sp_predict, sp_residual, sp_association, sp_gridin],
        "hard": [sp_interpret, sp_predict, sp_residual, sp_association, sp_gridin],
    },
}

# Legacy entry points used by the current orchestrator.
word_problems = _dispatch(FAMILIES, "word_problems")
absolute_value = _dispatch(FAMILIES, "absolute_value")
exponential_growth = _dispatch(FAMILIES, "exponential")
two_way_tables = _dispatch(FAMILIES, "two_way_tables")
line_of_best_fit = _dispatch(FAMILIES, "scatterplots")


# =========================================================================== #
# Bank-growth families (v2.1)
# =========================================================================== #
# ---- word_problems ---------------------------------------------------------- #
def wp_interest(rng, d):
    """Simple interest I = Prt: find interest, rate, or compare accounts."""
    P = rng.randint(5, 80) * 100
    r = rng.choice([2, 3, 4, 5, 6, 8])
    t = rng.randint(1 if d == "easy" else 2, 6)
    I = P * r * t // 100
    name = rng.choice(NAMES)
    if d == "easy":
        prompt = f"{name} deposits ${P} in an account that earns {r}% simple interest per year. How much interest, in dollars, is earned after {_count(t, 'years')}?"
        val = I
        expl = f"I = Prt = {P} × {r}/100 × {t} = {I}."
        ds = [(P * r // 100, "That is one year's interest; multiply by the number of years, {0}.".format(t)), (P + I, "That is the total balance, not the interest."), (P * r * t, "Divide by 100 when using a percent."), (I + P * r // 100, f"That is the interest after {t + 1} years.")]
    elif d == "medium":
        prompt = f"{name} invested ${P} at a simple annual interest rate and earned ${I} in interest over {_count(t, 'years')}. What was the annual interest rate, as a percent?"
        val = r
        expl = f"Interest = principal × rate × time, so {I} = {P} × rate × {t}. The rate is {I}/{P * t} = {r / 100}, or {r}%."
        ds = [(r * t, f"That is the interest of all {t} years as a percent of ${P}. Divide by {t}."), (r / 100, f"{r / 100} as a percent is {r}%."), (r * 10, f"{r / 100} as a percent is {r}%."), (100 + r, f"That is the balance after one year as a percent of ${P}.")]
        return _numeric_mc(rng, prompt, val, ds, subskill="model_and_solve", explanation=expl, tags=["algebra", "word-problem", "interest"], est=90, fmt=lambda v: f"{num_str(v)}%", verify=f"r={r}%")
    else:
        r2 = rng.choice([v for v in (2, 3, 4, 5, 6, 8) if v != r])
        # same interest: P r t = P2 r2 t -> P2 = P r / r2 ; choose P so integer
        P = r2 * rng.randint(5, 40) * 10
        P2 = P * r // r2
        I = Fraction(P * r * t, 100)  # may be fractional (e.g. 446.4): never truncate it
        I = int(I) if I.denominator == 1 else float(I)
        prompt = (f"{name} earns the same amount of simple interest from two accounts over {_count(t, 'years')}. The first holds ${P} at {r}% per year. "
                  f"If the second account earns {r2}% per year, how much, in dollars, is in the second account?")
        val = P2
        expl = (f"The first account earns {P} × {r / 100} × {t} = {I} dollars. If the second holds x dollars, x × {r2 / 100} × {t} = {I}, so x = {P2}.")
        ds = [(P, "The rates differ, so the two amounts must differ."), (I, "That is the interest, not the amount in the account."), (P + I, "That is what the first account holds at the end.")]
        if P * r2 % r == 0:
            ds.insert(1, (P * r2 // r, "This is upside down. The account with the higher rate needs less money in it."))
        return _numeric_mc(rng, prompt, val, ds, subskill="model_and_solve", explanation=expl, qtype="multi_step_math", tags=["algebra", "word-problem", "interest"], est=100, verify=f"P2={P2}")
    return _numeric_mc(rng, prompt, val, ds, subskill="model_and_solve", explanation=expl, tags=["algebra", "word-problem", "interest"], est=80, verify=f"I={I}")


def wp_meeting(rng, d):
    """Two movers: catching up, meeting, or head start."""
    a, b = rng.sample(NAMES, 2)
    if d == "easy":
        r1, r2 = rng.randint(40, 70), rng.randint(40, 70)
        if r1 == r2:
            r2 += 5
        t = rng.randint(2, 6)
        D = (r1 + r2) * t
        prompt = f"{a} and {b} start {D} miles apart and drive toward each other, at {r1} and {r2} miles per hour. After how many hours do they meet?"
        val = t
        expl = f"Closing speed = {r1} + {r2} = {r1 + r2} mph; {D} ÷ {r1 + r2} = {t} hours."
        ds = [(Fraction(D, abs(r1 - r2)), "Toward each other: add the speeds."), (Fraction(D, max(r1, r2)), "This counts only the faster driver; both close the gap."), (t + 1, f"In {t + 1} hours they would cover {(r1 + r2) * (t + 1)} miles together, not {D}."), (2 * t, f"In {2 * t} hours they would cover {2 * D} miles together, not {D}.")]
    elif d == "medium":
        r1, moves, r2, head = rng.choice([(r1, "walking" if r1 < 5 else "jogging", r2, head) for r1 in (2, 3, 4, 5, 6, 7) for r2 in range(9, 19) for head in (1, 2)
                                          if 60 * r1 * head % (r2 - r1) == 0 and 60 * r1 * head <= 120 * (r2 - r1)])
        t = 60 * r1 * head // (r2 - r1)
        prompt = f"{a} starts {moves} at {r1} miles per hour. {'Two hours' if head > 1 else 'One hour'} later, {b} starts cycling along the same route at {r2} miles per hour. How many minutes after {b} starts does {b} catch up to {a}?"
        val = t
        expl = f"{a}'s lead is {r1}·{head} = {r1 * head} miles; the gap closes at {r2} − {r1} = {r2 - r1} mph. The time is {r1 * head}/{r2 - r1} hour{'s' if r1 * head > r2 - r1 else ''}, which is {t} minutes."
        ds = [(t + 60 * head, f"That counts from when {a} started, not {b}."), (Fraction(60 * r1 * head, r2 + r1), "Same direction: subtract the speeds."), (60 * head, "That is the head start, not the catch-up time."),
              (Fraction(60 * r1 * head, r2), f"{a} keeps moving, so the gap closes at the difference of the speeds.")]
    else:
        r1, r2 = rng.randint(30, 60), rng.randint(30, 60)
        if r1 == r2:
            r2 += 10
        t = rng.randint(2, 5)
        D = (r1 + r2) * t
        prompt = f"Two trains leave stations {D} miles apart at the same time and travel toward each other on parallel tracks at {r1} and {r2} miles per hour. How many miles from the first train's station do they pass each other?"
        val = r1 * t
        expl = f"They meet after {D}/({r1} + {r2}) = {t} hours; the first train has gone {r1}·{t} = {val} miles."
        ds = [(r2 * t, "That is the distance from the second station."), (t, "That is the time, not a distance."), (Fraction(D, 2), "They meet at the midpoint only if the speeds are equal.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="model_and_solve", explanation=expl, qtype="multi_step_math",
                       tags=["algebra", "word-problem", "rate"], est=100, verify=f"val={val}")


# ---- absolute_value ------------------------------------------------------- #
def ab_vertex(rng, d):
    """Vertex / extreme value of y = a|x − h| + k."""
    h = rng.choice([v for v in range(-12, 13) if v])
    k = rng.choice([v for v in range(-15, 16) if v])
    a = 1 if d == "easy" else rng.choice([-3, -2, -1, 2, 3])
    rule = ("" if a == 1 else "−" if a == -1 else _m(a)) + f"|{_sh(-h)}| {_pm(k)}"
    if d == "easy":
        prompt = f"The function f is defined by f(x) = {rule}. What is the minimum value of f(x)?"
        val = k
        expl = f"|{_sh(-h)}| is at least 0, with equality at x = {_m(h)}; so the minimum is {_m(k)}."
        ds = [(h, "That is the x-value where the minimum occurs."), (-k, "The constant keeps its sign."), (-h, f"That is the opposite of the x-value where the minimum occurs."), (h + k, "The minimum comes from the constant alone.")]
    elif d == "medium":
        which = rng.choice(["x", "value"])
        word = "minimum" if a > 0 else "maximum"
        if which == "x":
            prompt = f"For what value of x does f(x) = {rule} reach its {word} value?"
            val = h
            expl = f"The absolute value is 0 exactly when {_sh(-h)} = 0, i.e. x = {_m(h)}."
            ds = [(-h, f"{_sh(-h)} is 0 at x = {_m(h)}, not at x = {_m(-h)}."), (k, "That is the {0} value, not where it occurs.".format(word)), (-k, "That is the opposite of the {0} value.".format(word)), (h + k, "Don't add the two constants.")]
        else:
            prompt = f"What is the {word} value of f(x) = {rule}?"
            val = k
            expl = f"{_t(a, f'|{_sh(-h)}|')} is {'at least' if a > 0 else 'at most'} 0, so f(x) is {'at least' if a > 0 else 'at most'} {_m(k)}."
            ds = [(h, "That is where the {0} occurs.".format(word)), (-k, "The constant keeps its sign."), (a + k, f"At x = {_m(h)} the absolute value is 0, so the {_m(a)} in front adds nothing."), (a * h + k, f"At x = {_m(h)} the absolute value is 0; it does not equal {_m(h)}.")]
    else:
        # f(x) = a|x - h| + k ; find x-intercept count or intercept values
        kk = -a * rng.randint(1, 6)   # k opposite sign to a -> two x-intercepts
        rule = ("" if a == 1 else "−" if a == -1 else _m(a)) + f"|{_sh(-h)}| {_pm(kk)}"
        w = -kk // a if (-kk) % a == 0 else None
        if w is None:
            return ab_vertex(rng, d)
        x1, x2 = h - w, h + w
        prompt = f"The graph of y = {rule} in the xy-plane crosses the x-axis at two points. What is the sum of the x-coordinates of these points?"
        val = x1 + x2
        expl = f"Set y = 0: |{_sh(-h)}| = {w}, so x = {_m(x1)} or x = {_m(x2)}; their sum is {_m(val)}."
        ds = [(x2, "That is one intercept, not the sum."), (x2 - x1, "That is the distance between the two points."), (-val, "The size is right, but the sign is wrong."), (h, "That is halfway between the two points; the sum is twice as much.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="solve_equations", explanation=expl,
                       tags=["algebra", "absolute-value", "graph"], est=80 if d != "hard" else 95, verify=f"h={h},k={k}")


def ab_distance_form(rng, d):
    """Distance between numbers; write an interval as an absolute-value inequality."""
    if d == "easy":
        a, b = rng.randint(-30, 30), rng.randint(-30, 30)
        if a == b:
            b += 7
        prompt = rng.choice([f"On a number line, what is the distance between the points {_m(a)} and {_m(b)}?",
                             f"One city has a temperature of {_m(a)}°, and another has a temperature of {_m(b)}°. By how many degrees do the two temperatures differ?"])
        val = abs(a - b)
        expl = f"Distance = |{_m(a)} − {_br(b)}| = |{_m(a - b)}| = {val}."
        ds = [(abs(a + b), "Subtract the two numbers; don't add them."), (abs(a) + abs(b), "This is right only when the numbers lie on opposite sides of 0."), (max(abs(a), abs(b)), "That is the distance of one of the numbers from 0."), (min(abs(a), abs(b)), "That is the distance of one of the numbers from 0."), (-val, "A distance is never negative.")]
        ds = [(v, why) for v, why in ds if v]
        return _numeric_mc(rng, prompt, val, ds, subskill="solve_equations", explanation=expl, tags=["algebra", "absolute-value", "distance"], est=65, verify=f"|{a}-{b}|={val}")
    lo = rng.randint(-20, 20)
    w = rng.choice([2, 4, 6, 8, 10, 12, 14, 16]) if d == "medium" else rng.choice([1, 3, 5, 7, 9, 11, 13])
    hi = lo + w
    mid, rad = Fraction(lo + hi, 2), Fraction(w, 2)
    prompt = rng.choice([f"Which equation has the solutions x = {_m(lo)} and x = {_m(hi)}?",
                         f"The solutions of an equation are x = {_m(lo)} and x = {_m(hi)}. Which of the following could be the equation?"])
    if mid == 0:
        return ab_distance_form(rng, d)
    correct = f"|{_sh(-mid)}| = {num_str(rad)}"
    ds = [(f"|{_sh(mid)}| = {num_str(rad)}", f"The solutions of this are {_m(-mid - rad)} and {_m(-mid + rad)}, centered at {_m(-mid)}."),
          (f"|{_sh(-mid)}| = {num_str(2 * rad)}", f"The solutions of this are {_m(mid - w)} and {_m(mid + w)}. Each solution lies {num_str(rad)} from the middle, not {w}."),
          (f"|{_sh(-lo)}| = {num_str(2 * rad)}", f"The solutions of this are {_m(lo - w)} and {_m(hi)}. The equation must be centered at the middle, {_m(mid)}."),
          (f"|{_sh(-hi)}| = {num_str(2 * rad)}", f"The solutions of this are {_m(lo)} and {_m(hi + w)}. The equation must be centered at the middle, {_m(mid)}.")]
    expl = (f"The middle of the two solutions is ({_joined(_m(lo), _m(hi)) if lo and hi else f'{_m(lo)} + {_m(hi)}'})/2 = {_m(mid)}, and each lies {num_str(rad)} from it. "
            f"So the distance of x from {_m(mid)} is {num_str(rad)}: {correct}.")
    return _text_mc(rng, prompt, correct, ds, subskill="solve_equations", explanation=expl, tags=["algebra", "absolute-value", "interval"], est=85, verify=correct)


# ---- exponential ------------------------------------------------------------ #
def ex_compound(rng, d):
    """Compound interest / growth with a formula to evaluate."""
    P = rng.choice([500, 800, 1000, 1200, 1500, 2000, 2500, 3000, 4000, 5000, 6000, 8000, 10000])
    name = rng.choice(NAMES)
    if d == "easy":
        r = rng.choice([2, 3, 4, 5, 6, 8, 10])
        t = rng.choice([1, 2])
        A = P * Fraction(100 + r, 100) ** t
        prompt = f"{name} deposits ${P} in an account that earns {r}% interest, compounded annually. What is the balance, in dollars, after {t} year{'s' if t > 1 else ''}?"
        val = _rounded(A, 2)
        expl = f"Each year multiplies the balance by 1.{r:02d}: {P}(1.{r:02d})" + (f"^{t}" if t > 1 else "") + f" = {float(A):.2f}."
        rate = Fraction(r, 100)
        ds = [(P + r, f"This adds {r} dollars, not {r}% of {P} dollars."), (_rounded(P * rate * t, 2), "That is about the interest earned, not the balance." if t > 1 else "That is only the interest earned, not the balance."), (_rounded(P * (1 + rate) ** (t + 1), 2), f"That is the balance after {t + 1} years.")]
        if t > 1:
            ds.insert(0, (_rounded(P * (1 + rate * t), 2), f"This adds {r}% of the first {P} dollars each year. In the second year, the interest earns interest too."))
    elif d == "medium":
        r = rng.choice([2, 3, 4, 5, 6, 8, 10, 12])
        t = rng.randint(2, 4)
        prompt = f"An investment of ${P} grows by {r}% per year, compounded annually. Which expression gives the value, in dollars, of the investment after {t} years?"
        correct = f"{P}(1.{r:02d})^{t}"
        ds = [(f"{P}(0.{r:02d})^{t}", f"Multiply by 1.{r:02d}, which keeps the old value and adds {r}% of it."), (f"{P}(1 + {t}·0.{r:02d})", "Compound growth is repeated multiplication, not repeated addition."), (f"{P}·{t}·1.{r:02d}", "The number of years is an exponent."), (f"{P}(1.{r:02d})·{t}", "Raise the factor to the power {0}.".format(t))]
        expl = f"Each year multiplies the value by 1 + {r}/100 = 1.{r:02d}; after {t} years: {correct}."
        return _text_mc(rng, prompt, correct, ds, subskill="growth_decay", explanation=expl, tags=["advanced-math", "exponential", "compound"], est=80, verify=correct)
    else:
        r = rng.choice([4, 6, 8, 12])
        n = rng.choice([2, 4, 12])
        t = rng.randint(1, 3)
        prompt = (f"${P} is invested at an annual rate of {r}%, compounded {'semiannually' if n == 2 else 'quarterly' if n == 4 else 'monthly'}. "
                  f"Which expression gives the value, in dollars, after {_count(t, 'years')}?")
        correct = f"{P}(1 + 0.{r:02d}/{n})^({n}·{t})" if t > 1 else f"{P}(1 + 0.{r:02d}/{n})^{n}"
        ds = [(f"{P}(1 + 0.{r:02d})^{t}" if t > 1 else f"{P}(1 + 0.{r:02d})^1", "That compounds once a year; divide the rate by {0} and multiply the exponent by {0}.".format(n)),
              (f"{P}(1 + 0.{r:02d}/{n})^{t}", "The exponent counts compounding periods: {0}·{1}.".format(n, t)),
              (f"{P}(1 + 0.{r:02d}·{n})^({n}·{t})" if t > 1 else f"{P}(1 + 0.{r:02d}·{n})^{n}", "Divide the annual rate by the number of periods; don't multiply."),
              (f"{P}(1 + 0.{r:02d}/{n})·{n}·{t}", "The number of periods is an exponent.")]
        expl = f"A = P(1 + r/n)^(nt) with r = 0.{r:02d}, n = {n}, t = {t}: {correct}."
        return _text_mc(rng, prompt, correct, ds, subskill="growth_decay", explanation=expl, tags=["advanced-math", "exponential", "compound"], est=95, verify=correct)
    return _numeric_mc(rng, prompt, val, ds, subskill="growth_decay", explanation=expl, tags=["advanced-math", "exponential", "compound"], est=85, fmt=lambda v: _money(v), verify=f"A={float(A):.2f}")


def ex_identify_type(rng, d):
    """Identify growth/decay/linear from equations or descriptions (text options)."""
    n0 = rng.choice([50, 100, 200, 250, 400, 500, 800, 1000, 1500])
    if d == "easy":
        want = rng.choice(["exponential growth", "exponential decay"])
        g = rng.choice([1.02, 1.05, 1.1, 1.25, 1.5, 2, 3])
        dc = rng.choice([0.5, 0.75, 0.8, 0.9, 0.95, 0.98])
        m = rng.randint(2, 30)
        exp_g, exp_d = f"f(t) = {n0}({g:g})^t", f"f(t) = {n0}({dc:g})^t"
        lin_g, lin_d = f"f(t) = {n0} + {m}t", f"f(t) = {n0} − {m}t"
        correct = exp_g if want == "exponential growth" else exp_d
        ds = [(exp_d if want == "exponential growth" else exp_g, "A base {0} 1 gives exponential {1}.".format("less than" if want == "exponential growth" else "greater than", "decay" if want == "exponential growth" else "growth")),
              (lin_g, "Adding a fixed amount each period is linear growth."), (lin_d, "Subtracting a fixed amount each period is linear decay."), (f"f(t) = {n0}t^2", "A power of t is not exponential.")]
        prompt = f"Which of the following functions models {want}?"
        expl = f"Exponential functions have t in the exponent; the base {'above' if want == 'exponential growth' else 'below'} 1 gives {want}: {correct}."
    elif d == "medium":
        pct = rng.choice([3, 5, 8, 10, 12, 15, 20, 25])
        up = rng.random() < 0.5
        if n0 * pct % 100:                                   # the notes give the first year's change as a whole number
            return ex_identify_type(rng, d)
        f = (100 + pct) / 100 if up else (100 - pct) / 100
        desc = rng.choice([f"The number of trees in a forest is {n0} and {'increases' if up else 'decreases'} by {pct}% each year",
                           f"A town's population is {n0} and {'grows' if up else 'shrinks'} by {pct}% per year",
                           f"A {'painting' if up else 'machine'} worth ${n0} {'gains' if up else 'loses'} {pct}% of its value each year"])
        prompt = f"{desc}. Which statement best describes the quantity over time?"
        correct = f"It changes exponentially: it is multiplied by {f:g} each year."
        ds = [(f"It changes linearly: it changes by exactly {n0 * pct // 100} every year.", "A percent change is proportional to the current amount, so the yearly change is not constant."),
              (f"It changes exponentially: it changes by exactly {n0 * pct // 100} every year.", "Exponential change is a constant factor, not a constant amount."),
              (f"It changes linearly: the same percent is applied every year.", "A constant percent is a constant multiplier, which is exponential."),
              (f"It stays essentially constant, because {pct}% is a small change.", "Any nonzero percent change compounds over time.")]
        expl = f"A {pct}% {'increase' if up else 'decrease'} multiplies by {f:g} every year, so the model is exponential."
    else:
        xs = [0, 1, 2, 3]
        kind = rng.choice(["exp", "lin"])
        r = rng.choice([2, 3, 4, Fraction(1, 2)])
        a = rng.choice([4, 8, 16, 32, 64, 5, 10, 20, 40, 80]) if r != Fraction(1, 2) else rng.choice([64, 80, 96, 128, 160, 200, 320])
        m = rng.randint(3, 25)
        ys = [a * r ** x for x in xs] if kind == "exp" else [a + m * x for x in xs]
        shown = ", ".join(num_str(v) for v in ys)
        prompt = f"A quantity is measured at times t = 0, 1, 2, 3 and takes the values {shown}. Which function best models the quantity Q(t)?"
        if kind == "exp":
            correct = f"Q(t) = {a}({num_str(r)})^t"
            ds = [(f"Q(t) = {a} {_pm(ys[1] - ys[0])}t", "The differences are not constant, so the model is not linear."), (f"Q(t) = {a}({num_str(r)})t", "t belongs in the exponent."), (f"Q(t) = {num_str(ys[1])}({num_str(r)})^t", "Q(0) = {0}, so the coefficient is {0}.".format(a)), (f"Q(t) = {a}({num_str(1 / r)})^t", "The ratio of consecutive values is {0}.".format(num_str(r)))]
            expl = f"Consecutive values have constant ratio {num_str(r)}, so Q(t) = {a}·({num_str(r)})^t."
        else:
            correct = f"Q(t) = {a} + {m}t"
            ds = [(f"Q(t) = {a}({num_str(Fraction(ys[1], ys[0]))})^t", "The ratios are not constant, so the model is not exponential."), (f"Q(t) = {m} + {a}t", "The starting value is {0} and the rate is {1}.".format(a, m)), (f"Q(t) = {a} − {m}t", "The values increase."), (f"Q(t) = {ys[1]} + {m}t", "Q(0) = {0}.".format(a))]
            expl = f"Consecutive values differ by a constant {m}, so Q(t) = {a} + {m}t."
    return _text_mc(rng, prompt, correct, ds, subskill="growth_decay", explanation=expl, tags=["advanced-math", "exponential", "identify"], est=85, verify=correct)


# ---- two_way_tables --------------------------------------------------------- #
def tw_build(rng, d):
    """Reconstruct a two-way table from a description; find a cell / total / probability."""
    # where they are, the two groups, what some of them did, and what the rest did
    where, g0, g1, did, did_not, who = rng.choice([
        ("in a survey", "seniors", "juniors", "voted for the new schedule", "did not vote for the new schedule", "who"),
        ("at a company", "managers", "clerks", "attended a workshop", "did not attend a workshop", "who"),
        ("at a shelter last year", "cats", "dogs", "were adopted", "were not adopted", "that"),
        ("at a gym", "morning classes", "evening classes", "were full", "were not full", "that")])
    a, b, c, e = (rng.randint(5, 60) for _ in range(4))
    total = a + b + c + e
    desc = f"There were {total} {g0} and {g1} {where}, {a + b} of them {g0}. Of the {g0}, {a} {did}, and of the {g1}, {c} {did}."
    if d == "easy":
        prompt = f"{desc} How many of the {g1} {did_not}?"
        val = e
        expl = f"There were {total} − {a + b} = {c + e} {g1}. Of these, {c} {did}, so {c + e} − {c} = {e} {did_not}."
        ds = [(b, f"That is the number of {g0} {who} {did_not}."), (c, f"That is the number of {g1} {who} {did}."), (c + e, f"That is all the {g1}."), (b + e, f"This counts the {g0} {who} {did_not} as well.")]
    elif d == "medium":
        prompt = f"{desc} If one of the {total} is chosen at random, what is the probability that it is one of the {g1} {who} {did}?"
        val = Fraction(c, total)
        expl = f"{c} of the {total} are {g1} {who} {did}, so the probability is {c}/{total}{f' = {num_str(val)}' if val.denominator != total else ''}."
        ds = [(Fraction(c, c + e), f"This chooses only among the {g1}. The choice is made from all {total}."), (Fraction(a + c, total), f"This counts the {g0} {who} {did} as well."), (Fraction(c, a + c), f"This chooses only among those {who} {did}. The choice is made from all {total}."), (Fraction(e, total), f"That is the probability of one of the {g1} {who} {did_not}.")]
    else:
        prompt = f"{desc} If one of those {who} {did_not} is chosen at random, what is the probability that it is one of the {g0}?"
        val = Fraction(b, b + e)
        expl = (f"{a + b} − {a} = {b} of the {g0} and {total} − {a + b} − {c} = {e} of the {g1} {did_not}, {b + e} in all. "
                f"The probability is {b}/{b + e}{f' = {num_str(val)}' if val.denominator != b + e else ''}.")
        ds = [(Fraction(b, total), f"The choice is made only from the {b + e} {who} {did_not}, not from all {total}."), (Fraction(b, a + b), f"This chooses among the {g0}. The choice is made from those {who} {did_not}."), (Fraction(e, b + e), f"That is the probability of one of the {g1}."), (Fraction(a, a + c), f"This chooses among those {who} {did}.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="conditional_probability", explanation=expl, qtype="multi_step_math",
                       tags=["data", "table", "build"], est=100, verify=f"cells {a},{b},{c},{e}")


def tw_relative_freq(rng, d):
    """Relative-frequency (decimal) two-way tables."""
    rcat, ccat, a, b, c, e, total, _ = _two_way(rng)
    # scale to a 'nice' total
    total = rng.choice([50, 100, 200, 250, 400, 500])
    pa = rng.choice([0.1, 0.12, 0.15, 0.18, 0.2, 0.24, 0.25, 0.3])
    pb = rng.choice([0.1, 0.12, 0.15, 0.2, 0.22, 0.25, 0.3])
    pc = rng.choice([0.1, 0.14, 0.15, 0.2, 0.25])
    pe = round(1 - pa - pb - pc, 2)
    if pe <= 0.04:
        return tw_relative_freq(rng, d)
    # The asked count must be a whole number of responses (0.25 × 250 = 62.5 is
    # not). Proportions are in hundredths, so a multiple of 100 always works
    # (not 100 itself, which would collide with the "times 100" distractor).
    asked = {"easy": pb, "medium": pa + pc}.get(d)
    if asked is not None and round(asked * total, 6) % 1:
        total = {50: 200, 250: 500}[total]
    rows = [[rcat[0], f"{pa:.2f}", f"{pb:.2f}", f"{pa + pb:.2f}"], [rcat[1], f"{pc:.2f}", f"{pe:.2f}", f"{pc + pe:.2f}"], ["Total", f"{pa + pc:.2f}", f"{pb + pe:.2f}", "1.00"]]
    stim = _table(f"Relative frequencies (n = {total})", ["", ccat[0], ccat[1], "Total"], rows)
    if d == "easy":
        prompt = f"The table shows relative frequencies for {total} responses. How many responses were “{rcat[0]}” and “{ccat[1]}”?"
        val = round(pb * total)
        expl = f"{pb:.2f} × {total} = {val}."
        ds = [(round(pa * total), "That is the other cell in the row."), (round((pa + pb) * total), "That is the whole row."), (round(pb * 100), "Multiply by the total {0}, not 100.".format(total)), (round(pe * total), "That is the other cell in the column.")]
    elif d == "medium":
        prompt = f"The table shows relative frequencies for {total} responses. How many responses in total were “{ccat[0]}”?"
        val = round((pa + pc) * total)
        expl = f"Column total {pa + pc:.2f} × {total} = {val}."
        ds = [(round((pa + pb) * total), "That is a row total."), (round(pa * total), "That is one cell only."), (round((pb + pe) * total), "That is the other column."), (round((pa + pc) * 100), "Multiply by {0}.".format(total))]
    else:
        prompt = f"The table shows relative frequencies for {total} responses. Given that a response is “{rcat[1]}”, what is the probability that it is “{ccat[0]}”? (Round to the nearest hundredth.)"
        qa, qc, qe = (Fraction(f"{v:.2f}") for v in (pa, pc, pe))
        exact = qc / (qc + qe)
        val = float(_rounded(exact, 2))
        expl = f"The “{rcat[1]}” row has a relative frequency of {pc:.2f} + {pe:.2f} = {float(qc + qe):.2f}. Of it, {pc:.2f} is “{ccat[0]}”: {pc:.2f}/{float(qc + qe):.2f} {_is(exact)}."
        ds = [(pc, f"That is the share of all responses. The response is known to be “{rcat[1]}”, so divide by {float(qc + qe):.2f}."), (float(_rounded(qc / (qa + qc), 2)), f"This divides by the “{ccat[0]}” column. Divide by the “{rcat[1]}” row."),
              (float(_rounded(qe / (qc + qe), 2)), "That is the probability of the other column."), (float(qc + qe), f"That is the share of “{rcat[1]}” among all responses.")]
    return _numeric_mc(rng, prompt, val, ds, subskill="conditional_probability", explanation=expl, qtype="data_interpretation",
                       tags=["data", "table", "relative-frequency"], est=90, stimulus=stim, verify=f"{pa},{pb},{pc},{pe}")


# ---- scatterplots ------------------------------------------------------------ #
def _ols_slope(pts):
    n = len(pts)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    return (sum((p[0] - mx) * (p[1] - my) for p in pts) / sum((p[0] - mx) ** 2 for p in pts))


def sp_outlier_point(rng, d):
    """Which data point is farthest from / closest to the line of best fit (text options)."""
    m = rng.choice([v for v in range(-6, 7) if v])
    b = rng.randint(0, 30)
    xs = sorted(rng.sample(range(1, 14), 5))
    # Distinct residual sizes, so "closest to the line" has one answer (the old
    # draw from ±1, ±2, ... could tie, e.g. residuals −2 and +2).
    res = [mag * rng.choice([-1, 1]) for mag in rng.sample([1, 2, 3, 4, 5, 6], 5)]
    big = rng.choice([8, 9, 10, 11, 12]) * rng.choice([-1, 1])
    i = rng.randrange(5)
    res[i] = big
    pts = [[x, m * x + b + r] for x, r in zip(xs, res)]
    fig = {"type": "figure", "figure": {"kind": "scatter", "caption": "Scatterplot with line of best fit", "points": pts, "line": {"m": m, "b": b}, "xlabel": "x"}}
    eq = f"y = {_lin(m, b)}"
    if d == "easy":
        prompt = f"The scatterplot shows five data points and the line of best fit {eq}. Which data point is farthest from the line?"
        correct = f"({pts[i][0]}, {_m(pts[i][1])})"
        ds = [(f"({p[0]}, {_m(p[1])})", f"Its y-value is {abs(r)} from the line's prediction, less than {abs(big)}.") for p, r in zip(pts, res) if p is not pts[i]]
        expl = f"Compare each point with the line: at x = {pts[i][0]} the line predicts {_m(m * pts[i][0] + b)}, and the point is {abs(big)} away, the largest gap."
    elif d == "medium":
        j = min(range(5), key=lambda k: abs(res[k]))
        prompt = f"The line of best fit for the scatterplot is {eq}. For which data point is the actual y-value closest to the value predicted by the line?"
        correct = f"({pts[j][0]}, {_m(pts[j][1])})"
        ds = [(f"({p[0]}, {_m(p[1])})", f"Its y-value differs from the prediction by {abs(r)}, more than {abs(res[j])}.") for p, r in zip(pts, res) if p is not pts[j]]
        expl = f"At x = {pts[j][0]} the line predicts {_m(m * pts[j][0] + b)}; the point is only {abs(res[j])} away, the smallest gap."
    else:
        # State the ACTUAL least-squares line of the plotted points (rounded to
        # tenths); a line drawn through the non-outlier trend is not "the line of
        # best fit" and can disagree with the refit direction.
        ls_m = _ols_slope(pts)
        ls_b = sum(p[1] for p in pts) / 5 - ls_m * sum(p[0] for p in pts) / 5
        lm, lb = round(ls_m, 1), round(ls_b, 1)
        lm, lb = (int(lm) if lm == int(lm) else lm), (int(lb) if lb == int(lb) else lb)
        resid = [p[1] - (ls_m * p[0] + ls_b) for p in pts]
        others = [abs(r) for k, r in enumerate(resid) if k != i]
        if abs(resid[i]) < 1.5 * max(others) or abs(lm) < 0.3:
            return sp_outlier_point(rng, d)
        eq = f"y = {_lin(lm, lb)}"
        fig = {"type": "figure", "figure": {**fig["figure"], "line": {"m": lm, "b": lb}}}
        prompt = f"The line of best fit for the scatterplot is {eq}. If the point ({pts[i][0]}, {_m(pts[i][1])}) were removed and the line refit, how would the slope most likely change?"
        above = resid[i] > 0
        mean_x = sum(xs) / 5
        right = pts[i][0] > mean_x
        # Check against an actual least-squares refit: a point near the mean x
        # barely moves the slope, so redraw those.
        before, after = _ols_slope(pts), _ols_slope([p for p in pts if p is not pts[i]])
        if before * after <= 0 or abs(pts[i][0] - mean_x) < 2 or abs(after - before) < 0.2 or (after < before) != ((above and right) or (not above and not right)):
            return sp_outlier_point(rng, d)
        # outlier above on the right pulls slope up; removing it lowers slope
        if (above and right) or (not above and not right):
            correct = "The slope would decrease."
            why = f"The outlier is {'above' if above else 'below'} the line on the {'right' if right else 'left'}, which tilts the line upward; removing it lowers the slope."
        else:
            correct = "The slope would increase."
            why = f"The outlier is {'above' if above else 'below'} the line on the {'right' if right else 'left'}, which tilts the line downward; removing it raises the slope."
        other = "The slope would increase." if correct.endswith("decrease.") else "The slope would decrease."
        ds = [(other, f"The point lies {'above' if above else 'below'} the line on the {'right' if right else 'left'}, so it tilts the line the other way."), ("The slope would not change, because one point cannot affect the line.", "Every point affects the line of best fit."), ("The slope would become 0.", "The remaining points still show a clear trend."), ("The slope would change sign.", "The other points keep the same direction of association.")]
        expl = why
        return _text_mc(rng, prompt, correct, ds, subskill="model_interpret", explanation=expl, qtype="data_interpretation", tags=["data", "scatterplot", "outlier"], est=95, stimulus=fig, verify=f"outlier ({pts[i][0]},{pts[i][1]})")
    return _text_mc(rng, prompt, correct, ds, subskill="model_interpret", explanation=expl, qtype="data_interpretation", tags=["data", "scatterplot", "residual"], est=85, stimulus=fig, verify=f"res={res}")


def sp_line_from_points(rng, d):
    """Line of best fit passes through two given points -> slope / equation / prediction."""
    m = rng.choice([v for v in range(-8, 9) if v])
    b = rng.randint(1, 40)
    if b == abs(m):
        b += 10
    x1 = rng.randint(1, 6)
    x2 = x1 + rng.randint(2, 8)
    y1, y2 = m * x1 + b, m * x2 + b
    pts, fig = _scatter(rng, m, b)
    lead = f"The line of best fit for the scatterplot passes through the points ({x1}, {_m(y1)}) and ({x2}, {_m(y2)})."
    slope = f"({_m(y2)} − {_br(y1)})/({x2} − {x1}) = {_m(y2 - y1)}/{x2 - x1} = {_m(m)}"
    if d == "easy":
        prompt = f"{lead} What is the slope of the line?"
        ds = [(Fraction(x2 - x1, y2 - y1), "This is run over rise; the slope is rise over run."), (-m, "The size is right, but the sign is wrong."), (y2 - y1, f"That is the change in y. Divide it by the change in x, {x2 - x1}."), (Fraction(y2, x2), "This uses only one of the two points.")]
        return _numeric_mc(rng, prompt, m, ds, subskill="model_interpret", explanation=f"The slope is {slope}.", qtype="data_interpretation", tags=["data", "scatterplot", "slope"], est=80, stimulus=fig, verify=f"m={m}")
    if d == "medium":
        prompt = f"{lead} Which equation represents the line?"
        correct = f"y = {_lin(m, b)}"
        ds = [(f"y = {_lin(-m, b)}", f"The line {'rises' if m > 0 else 'falls'} from left to right, so its slope is {'positive' if m > 0 else 'negative'}."), (f"y = {_lin(m, y1)}", f"{_m(y1)} is y at x = {x1}, not at x = 0."),
              (f"y = {_lin(b, m)}", "The slope and the constant are swapped."), (f"y = {_lin(y2 - y1, b)}", f"{_m(y2 - y1)} is the change in y. Divide it by the change in x, {x2 - x1}.")]
        expl = f"The slope is {slope}. Then {_m(y1)} = {_t(m, f'({x1})')} + b gives b = {_m(b)}, so {correct}."
        return _text_mc(rng, prompt, correct, ds, subskill="model_interpret", explanation=expl, qtype="data_interpretation", tags=["data", "scatterplot", "equation"], est=90, stimulus=fig, verify=f"y={m}x+{b}")
    k = x2 + rng.randint(3, 10)
    prompt = f"{lead} Based on the line, what value of y is predicted when x = {k}?"
    val = m * k + b
    expl = f"The slope is {slope}. From x = {x2} to x = {k}, y changes by {_m(m)}·{k - x2} = {_m(m * (k - x2))}, so it is {_m(y2)} + {_br(m * (k - x2))} = {_m(val)}."
    ds = [(m * k, f"This leaves out the constant of the line, {b}."), (y2 - m * (k - x2), f"This changes y in the wrong direction; the slope is {_m(m)}."), (val + m, f"That is the prediction for x = {k + 1}.")]
    if abs(m) > 1:
        ds.insert(1, (y2 + (k - x2), f"Each step of 1 in x changes y by {_m(m)}, not by 1."))
    return _numeric_mc(rng, prompt, val, ds, subskill="model_interpret", explanation=expl, qtype="multi_step_math", tags=["data", "scatterplot", "predict"], est=95, stimulus=fig, verify=f"y={val}")


_NEW_EXTRA = {
    "word_problems": [wp_interest, wp_meeting],
    "absolute_value": [ab_vertex, ab_distance_form],
    "exponential": [ex_compound, ex_identify_type],
    "two_way_tables": [tw_build, tw_relative_freq],
    "scatterplots": [sp_outlier_point, sp_line_from_points],
}
for _skill, _fns in _NEW_EXTRA.items():
    for _d in ("easy", "medium", "hard"):
        FAMILIES[_skill][_d].extend(_fns)
