"""AP Microeconomics by topic (v3.21): questions on a table or a graph for the topics of the course
description that had few or none. The hand-written questions are in topics_apmicro_sets.py; see topics.py.

Every answer is worked out from the numbers shown; ``tools/tests/test_topics_apmicro.py`` works each one
out again from the printed question. The exam has five answer choices, so each family writes four wrong
ones, each from a slip that students make and with its own note.
"""
from __future__ import annotations

from . import figures as F
from . import util
from .ap_core import Degenerate
from .ap_reason import ask as _ask
from .econ_graphs import _SCALES, _fits, _seg, graph, spread
from .history_sets import table


def usd(v):
    """$12, $12.50, −$3; a half cent rounds up."""
    cents = int(abs(v) * 100 + 0.5 + 1e-9)
    body = f"{cents // 100:,}" + (f".{cents % 100:02d}" if cents % 100 else "")
    return ("−$" if v < 0 and cents else "$") + body


def num(v):
    s = f"{abs(v):,.2f}".rstrip("0").rstrip(".")
    return ("−" if v < 0 else "") + s


def units(v):
    return f"{num(v)} unit{'' if v == 1 else 's'}"


def ask(rng, prompt, right, wrong, why, stim=None, est=90):
    """A question answered in words. ``wrong`` holds at least as many different options as the course shows."""
    seen, kept = {str(right)}, []
    for option, note in wrong:
        if str(option) not in seen:
            seen.add(str(option))
            kept.append((option, note))
    if len(kept) < util.OPTION_COUNT - 1:
        raise Degenerate("too few different wrong answers")
    return _ask(rng, prompt, right, kept[:util.OPTION_COUNT - 1], why, stim, rank=False, est=est)


def pick(rng, prompt, value, show, cands, why, stim=None, est=90):
    """A question answered by a number: wrong values from ``cands`` (value, note), best first, placed so
    that the right one is now the smallest choice and now the largest."""
    return ask(rng, prompt, show(value), spread(rng, value, show(value), [(v, show(v), note) for v, note in cands]), why, stim, est=est)


# ==================================================================== Unit 1

_PLACES = [("Concert", (50, 90), (20, 45)), ("Museum", (25, 45), (5, 20)), ("Kayaking", (45, 85), (15, 40)), ("Movie", (20, 40), (8, 18)),
           ("Climbing", (40, 75), (15, 35)), ("Bowling", (22, 45), (8, 20)), ("Ball game", (45, 80), (18, 40)), ("Skating", (24, 48), (8, 20)),
           ("Zoo", (28, 55), (10, 25)), ("Mini golf", (18, 38), (6, 15))]


def one_choice(rng, d):
    """1.5: choices that cannot be split into steps, compared by total benefit and total cost."""
    who, she = rng.choice([("Nadia", "she"), ("Priya", "she"), ("Marcus", "he"), ("Theo", "he")])
    rows = [(n, rng.randint(*b), rng.randint(*c)) for n, b, c in rng.sample(_PLACES, 5)]
    net = {n: b - c for n, b, c in rows}
    if min(net.values()) < 3 or len(set(net.values())) < 5:
        raise Degenerate
    order = sorted(net, key=net.get, reverse=True)
    ben, cost = {n: b for n, b, _ in rows}, {n: c for n, _, c in rows}
    stim = table(f"{who} is free for one afternoon and can do only one of these. Dollars", ["Outing", "Worth", "Price"], rows)
    told = f"“Worth” is the most {who} would pay for each outing. "
    if d == "easy":
        best, dear, cheap = order[0], max(ben, key=ben.get), min(cost, key=cost.get)
        ratio = max(ben, key=lambda k: ben[k] / cost[k])
        def note(n):
            why = f"Its net benefit is {usd(ben[n])} − {usd(cost[n])} = {usd(net[n])}."
            if n == dear:
                return why + " It has the largest total benefit, but its price is high as well."
            if n == cheap:
                return why + " It has the lowest price, but the benefit is small as well."
            if n == ratio:
                return why + " The ratio of worth to price does not decide it. The difference does."
            return why + " Another outing leaves more."
        if best == dear and best == cheap:
            raise Degenerate("the best must not win on both counts")
        return ask(rng, told + f"Which outing should {she} choose?", best, [(n, note(n)) for n in order[1:]],
                   f"Subtract the price from the worth. {best} leaves {usd(ben[best])} − {usd(cost[best])} = {usd(net[best])}, the largest net benefit.", stim)
    if d == "medium":
        a, b = order[0], order[1]
        if rng.random() < 0.5:
            return pick(rng, told + f"{who} chooses {a}, the best outing. Counting the price and the net benefit of the next-best alternative, what does {a} cost in all?", cost[a] + net[b], usd,
                        [(cost[a], f"That is only the price. {who} also gives up the net benefit of {b}, {usd(net[b])}."), (net[b], f"That is only what {she} gives up by not doing {b}. The price counts as well."),
                         (cost[a] + ben[b], f"That adds the whole worth of {b}. Doing it would also have cost {usd(cost[b])}."), (ben[a], f"That is what {a} is worth, a benefit and not a cost."), (net[a], f"That is what {a} leaves after its price."),
                         (cost[a] + sum(net[n] for n in order[1:]), "Only one other outing could have been done, so only the best of them is given up."), (cost[a] + cost[b], f"The price of {b} is not paid, so it is not part of the cost.")],
                        f"The next-best outing is {b}, with a net benefit of {usd(ben[b])} − {usd(cost[b])} = {usd(net[b])}. The price is {usd(cost[a])}: {cost[a]} + {net[b]} = {usd(cost[a] + net[b])}.", stim)
        return pick(rng, told + f"{who} chooses {a}, the best outing. What net benefit from the next-best alternative does {she} give up?", net[b], usd,
                    [(ben[b], f"That is what {b} is worth. Doing it would also have cost {usd(cost[b])}."), (cost[a], f"That is the money {she} pays for {a}. It is a cost too, but it is not the alternative given up."),
                     (net[a], f"That is the net benefit of {a}, the outing {she} chooses."), (sum(net[n] for n in order[1:]), f"{who} could have done only one of the others, so only the best of them is given up."),
                     (net[order[2]], f"That is the net benefit of {order[2]}. {b} is a better alternative."), (cost[b], f"That is the price of {b}, which {she} does not have to pay."),
                     (net[a] - net[b], f"That is how much better {a} is than {b}.")],
                    f"The best choice is {a}, with a net benefit of {usd(net[a])}. The next best is {b}: {usd(ben[b])} − {usd(cost[b])} = {usd(net[b])}.", stim)
    paid = rng.choice([n for n in order[1:4]])
    now = {n: ben[n] - (0 if n == paid else cost[n]) for n in net}
    rank = sorted(now, key=now.get, reverse=True)
    if now[rank[0]] - now[rank[1]] < 2:
        raise Degenerate("too close")
    best = rank[0]
    def note(n):
        if n == paid:
            return f"Going gives {usd(ben[n])} with nothing more to pay, but {best} still leaves {usd(now[best])}. The money already spent is gone either way."
        if n == order[0] and best == paid:
            return f"It was the best plan before {she} paid. Now {paid} costs nothing more and leaves {usd(now[paid])}, against {usd(now[n])}."
        return f"It leaves {usd(ben[n])} − {usd(cost[n])} = {usd(now[n])}. Another outing leaves more."
    return ask(rng, told + f"{who} has already paid the price of {paid}, and the money cannot be returned. Which outing should {she} choose now?", best, [(n, note(n)) for n in rank[1:]],
               f"The {usd(cost[paid])} is a sunk cost, so leave it out. {paid} now gives {usd(ben[paid])} for nothing more. " +
               (f"That is more than any other outing leaves; {rank[1]} leaves {usd(now[rank[1]])}." if best == paid else f"{best} still leaves more: {usd(ben[best])} − {usd(cost[best])} = {usd(now[best])}."), stim)


_HOURS = [("A tutor chooses how many hours to work on a Saturday", "Hours", "hour"), ("A food truck chooses how many hours to stay open", "Hours", "hour"),
          ("A gardener chooses how many bags of compost to use", "Bags", "bag"), ("A student chooses how many practice sessions to book", "Sessions", "session"),
          ("A band chooses how many days to rent a studio", "Days", "day")]


def how_much(rng, d):
    """1.6: total benefit and total cost at each level, and the level at which they are farthest apart."""
    told, head, one = rng.choice(_HOURS)
    mb = sorted(rng.sample(range(12, 60, 2), 6), reverse=True)
    mc = sorted(rng.choices(range(10, 50, 2), k=6))
    best = sum(b > c for b, c in zip(mb, mc))
    if not 2 <= best <= 5 or any(b == c for b, c in zip(mb, mc)):
        raise Degenerate
    tb, tc = [0], [0]
    for b, c in zip(mb, mc):
        tb.append(tb[-1] + b)
        tc.append(tc[-1] + c)
    if d == "easy":
        n, kind = rng.randint(2, 6), rng.choice(["benefit", "cost"])
        tot, mar = (tb, mb) if kind == "benefit" else (tc, mc)
        other = (tc, mc) if kind == "benefit" else (tb, mb)
        stim = table(f"{told}. Total benefit and total cost in dollars", [head, "Benefit", "Cost"], list(zip(range(7), tb, tc)))
        return pick(rng, f"What is the marginal {kind} of {one} {n}?", mar[n - 1], usd,
                    [(tot[n], f"That is the total {kind} of {n} {head.lower()}."), (other[1][n - 1], f"That is the marginal {'cost' if kind == 'benefit' else 'benefit'} of {one} {n}."),
                     (tot[n] / n, f"That is the average {kind} of {n} {head.lower()}."), (mar[n - 2], f"That is the marginal {kind} of {one} {n - 1}."), (tot[n - 1], f"That is the total {kind} of {n - 1} {head.lower()}."),
                     (mar[n % 6], f"That is the marginal {kind} of {one} {n % 6 + 1}."), (abs(tb[n] - tc[n]), f"That is the total benefit less the total cost of {n} {head.lower()}.")],
                    f"The total goes from {usd(tot[n - 1])} to {usd(tot[n])}, a change of {usd(mar[n - 1])}.", stim)
    if d == "medium":
        stim = table(f"{told}. Total benefit and total cost in dollars", [head, "Benefit", "Cost"], list(zip(range(7), tb, tc)))
        most = lambda j: (f"{one.capitalize()} {j + 1} would add {usd(mb[j])} to benefit and {usd(mc[j])} to cost, so one more is worth it." if j < best else
                          f"{one.capitalize()} {j} adds {usd(mc[j - 1])} to cost and only {usd(mb[j - 1])} to benefit.")
        return pick(rng, "Which quantity gives the largest net benefit?", best, num, [(j, most(j)) for j in (best + 1, best - 1, 6, best + 2, best - 2, 0) if 0 <= j <= 6 and j != best],
                    f"Net benefit is {usd(tb[best])} − {usd(tc[best])} = {usd(tb[best] - tc[best])} at {best}. The next {one} would add {usd(mb[best])} to benefit and {usd(mc[best])} to cost.", stim)
    fee = rng.choice([10, 15, 20, 25, 30])
    if tb[best] - tc[best] <= fee + 4:
        raise Degenerate("the fee must not close the business")
    stim = table(f"{told}. The benefit and the cost of each one, in dollars", [one.capitalize(), "Benefit", "Cost"], list(zip(range(1, 7), mb, mc)))
    net = tb[best] - tc[best] - fee
    say = lambda q, v: f"{q}, with a net benefit of {usd(v)}"
    less = max(1, best - 1)
    wrong = [(say(best, net + fee), f"The quantity is right. Subtract the {usd(fee)} as well."), (say(less, tb[less] - tc[less] - fee), f"The {usd(fee)} is the same at every quantity, so it does not change the best one. {one.capitalize()} {less + 1} still adds more benefit than cost."),
             (say(best + 1, tb[best + 1] - tc[best + 1] - fee), f"{one.capitalize()} {best + 1} adds {usd(mc[best])} to cost and only {usd(mb[best])} to benefit."),
             (say(less, tb[less] - tc[less]), f"The {usd(fee)} counts as a cost, but it is the same at every quantity and does not change the best one."),
             (say(6, tb[6] - tc[6] - fee), "The largest total benefit is not the largest net benefit.")]
    return ask(rng, f"There is also a fee of {usd(fee)} that must be paid once, whatever the quantity, as long as it is above zero. Which quantity is best, and what does it leave?", say(best, net), wrong if best < 5 else wrong[:4],
               f"Go on while the next {one} adds more benefit than cost: {best}. The totals are {usd(tb[best])} and {usd(tc[best])}, and the fee is {usd(fee)}: {tb[best]} − {tc[best]} − {fee} = {usd(net)}.", stim)


_PAIRS = [("Trucks", "Corn", "corn"), ("Robots", "Rice", "rice"), ("Boats", "Wool", "wool"), ("Tractors", "Fruit", "fruit"), ("Looms", "Fish", "fish")]


def bowed_curve(rng, d):
    """1.3: a production possibilities curve that is bowed outward, and one that moves."""
    X, Y, y = rng.choice(_PAIRS)
    x = X.lower()
    step = rng.choice([10, 20, 50])
    drops = rng.choice([(1, 2, 3, 4), (1, 1, 3, 5), (1, 2, 2, 5), (1, 1, 2, 6), (1, 2, 4, 4), (1, 1, 3, 6), (1, 3, 3, 4), (2, 2, 3, 3)])
    k = rng.choice([10, 20])
    ys = [sum(drops) * k]
    for v in drops:
        ys.append(ys[-1] - v * k)
    pts = [(i * step, v) for i, v in enumerate(ys)]
    y_step = 2 * k if d == "hard" else k                    # the hard tier reads no value off the curve

    def fig(second=None):
        lines = [F.line("PPC1" if second else "PPC", pts, curve=True)] + ([F.line("PPC2", second, curve=True, dashed=True)] if second else [])
        said = " ".join(f"{name} passes through " + ", ".join(f"({a:g}, {b:g})" for a, b in p) + "." for name, p in ([("PPC1", pts), ("PPC2", second)] if second else [("PPC", pts)]))
        x_top = max(a for p in ([pts, second] if second else [pts]) for a, _ in p)
        return F.stimulus(F.graph("Production possibilities in one year", X, f"{Y} (tons)", (0, x_top + step, step), (0, max(b for p in ([pts, second] if second else [pts]) for _, b in p) + y_step, y_step),
                                  lines=lines, alt=f"{said} Horizontal axis: {X}. Vertical axis: {Y} in tons."))
    if d == "easy":
        i = rng.randrange(0, 4)
        a, b = pts[i], pts[i + 1]
        return pick(rng, f"The economy moves along the curve from {a[0]} {x} to {b[0]} {x}. What is the opportunity cost of the additional {x}?", a[1] - b[1], lambda v: f"{num(v)} tons of {y}",
                    [(b[1], f"That is the {y} still produced with {b[0]} {x}."), (a[1], f"That is the {y} produced before the move."), (ys[0] - b[1], f"That is all the {y} given up since the curve began at 0 {x}."),
                     (a[1] + b[1], "That adds the two amounts. Subtract them."), (step, f"That is the number of {x} gained."), (drops[(i + 1) % 4] * k, f"That is the cost of a different {step} {x}."),
                     ((a[1] - b[1]) * 2, f"Read the height of the curve above {a[0]} and above {b[0]}, and subtract."), ((a[1] - b[1]) / 2, f"Read the height of the curve above {a[0]} and above {b[0]}, and subtract.")],
                    f"Output of {y} falls from {a[1]} to {b[1]} tons: {a[1] - b[1]} tons given up.", fig())
    if d == "medium":
        i, j = 0, 3
        first, last = drops[0] * k, drops[3] * k
        say = lambda word, p, q: f"It {word}: the first {step} {x} cost {p} tons of {y}, and the last {step} cost {q}"
        same = lambda v: f"It stays the same: each {step} {x} cost {v} tons of {y}"
        return ask(rng, f"What happens to the opportunity cost of {x} as the economy makes more of them?", say("rises", first, last),
                   ([(say("falls", last, first), f"Read the graph from left to right. The first {step} {x} take the economy from {ys[0]} to {ys[1]} tons."),
                             (say("falls", ys[1], ys[3]), f"Those are amounts of {y} still produced, not amounts given up."),
                             (same(num(ys[0] / 4)), f"That is the average over the whole curve. A curve that bows outward has a different cost at each step."),
                             (say("rises", first, ys[0]), f"{ys[0]} tons is the fall over the whole curve. The last {step} {x} take it from {ys[3]} to 0.")]),
                   f"The first {step} {x} lower {y} from {ys[0]} to {ys[1]} tons, and the last {step} from {ys[3]} to {ys[4]}. The cost rises because resources are not equally good at making both, so the curve bows outward.", fig())
    kind = rng.choice(["both", "x", "y"])
    second = [(a * (1 if kind == "y" else 1.5), b * (1 if kind == "x" else 1.5)) for a, b in pts]
    causes = {"both": rng.choice(["The labor force grows, and both industries use labor", f"New power stations supply more energy to makers of both goods"]),
              "x": rng.choice([f"A new machine doubles what a worker can do in making {x}, and it has no use for {y}", f"Engineers find a faster way to build {x}. The way {y} is produced does not change"]),
              "y": rng.choice([f"A new method raises the {y} that each worker brings in. The way {x} are built does not change", f"Better seed, feed and nets raise output of {y} and have no use in building {x}"])}
    wrong = {"both": "That would move both ends of the curve outward.", "x": f"That would move the curve out along the {x} axis and leave its end on the {y} axis where it was.", "y": f"That would move the curve out along the {y} axis and leave its end on the {x} axis where it was."}
    opts = [(causes[c], wrong[c]) for c in causes if c != kind]
    opts += [("Workers who had been unemployed find jobs", "That moves the economy from a point inside the curve toward the curve. It does not move the curve."),
             (f"Buyers come to want more {x} and less {y}", "That would move the economy to another point on the same curve.")]
    return ask(rng, "Which event would move the curve from PPC1 to PPC2?", causes[kind], opts,
               {"both": f"Both ends of the curve have moved outward, so more of either good can be made. Only something that helps both industries does that.",
                "x": f"The most {x} the economy can make has risen, and the most {y} has not. So the change helps only the makers of {x}.",
                "y": f"The most {y} the economy can produce has risen, and the most {x} has not. So the change helps only the producers of {y}."}[kind], fig(second))


_MAKERS = [("Ada", "Ben"), ("Rosa", "Tom"), ("Mia", "Noah"), ("Ivy", "Sam"), ("Lena", "Omar")]
_JOBS = [("Table", "Chair", "hours"), ("Shirt", "Hat", "hours"), ("Loaf", "Pie", "minutes"), ("Vase", "Bowl", "hours"), ("Kite", "Lamp", "hours")]


def hours_each(rng, d):
    """1.4: absolute and comparative advantage from the time each unit takes (an input table)."""
    a, b = rng.choice(_MAKERS)
    G, H, unit = rng.choice(_JOBS)
    g, h = G.lower(), H.lower()
    gs, hs = {"loaf": "loaves"}.get(g, g + "s"), h + "s"
    many = lambda v: f"{num(v)} {h if v == 1 else hs}"
    (ag, ah), (bg, bh) = rng.sample([(2, 4), (3, 6), (4, 4), (6, 3), (6, 2), (5, 5), (4, 8), (8, 4), (3, 9), (6, 6), (10, 5), (2, 6), (9, 3), (8, 2)], 2)
    if d == "easy" and rng.random() < 0.4:                  # now and then both are equally fast at one good
        ag, bg = rng.choice([(ag, ag), (bg, bg)])
    f = 10 if unit == "minutes" else 1
    ag, ah, bg, bh = (v * f for v in (ag, ah, bg, bh))
    ca, cb = ag / ah, bg / bh                               # what one g costs, in h
    if ca == cb or ah == bh or d != "easy" and ag == bg:
        raise Degenerate
    stim = table(f"{unit.capitalize()} each person needs to make one", ["", G, H], [[a, ag, ah], [b, bg, bh]])
    if d == "easy":
        who_g, who_h = ("neither" if ag == bg else a if ag < bg else b), (a if ah < bh else b)
        say = lambda x, y: (f"{x} in both" if x == y else f"{x} in {gs} and {y} in {hs}") if x != "neither" else f"Neither in {gs}, and {y} in {hs}"
        other = b if who_h == a else a
        if who_g == "neither":
            g2, g3, h2, h3 = *rng.sample([a, b], 2), other, "neither"
        else:
            rest = b if who_g == a else a
            g2, g3, h2, h3 = rng.choice([(rest, "neither", "neither", other), ("neither", rest, other, "neither")])
        def note(x, y):
            out = []
            if x != who_g:
                out.append(f"One {g} takes both of them {ag} {unit}." if ag == bg else f"One {g} takes {a} {ag} {unit} and {b} {bg}, and less time means more made in a day.")
            if y != who_h:
                out.append(f"One {h} takes {a} {ah} {unit} and {b} {bh}.")
            return " ".join(out)
        return ask(rng, f"Who has the absolute advantage in making {gs} and in making {hs}?", say(who_g, who_h), [(say(x, y), note(x, y)) for x, y in ((g2, who_h), (who_g, h2), (g2, h2), (g3, h3))],
                   f"Absolute advantage goes to the one who can make more in the same time, and so to the one who needs less time for each. For a {h} that is {who_h}, and for a {g} " + ("they are equal." if ag == bg else f"it is {who_g}."), stim)
    if d == "medium":
        who, x, y, z, w = rng.choice([(a, ag, ah, bg, bh), (b, bg, bh, ag, ah)])
        return pick(rng, f"What is {who}'s opportunity cost of making one {g}?", x / y, many,
                    [(y / x, f"That is the cost of one {h}, measured in {gs}."), (z / w, "That is the other person's opportunity cost."), (x, f"That is the time one {g} takes. Ask how many {hs} could be made in that time."),
                     (w / z, "That is the other person's cost, turned upside down."), (abs(x - y) or 2 * x, f"Divide the time for one {g} by the time for one {h}."), (x / y * 2, f"Divide the time for one {g}, {x}, by the time for one {h}, {y}."),
                     (x / y / 2, f"Divide the time for one {g}, {x}, by the time for one {h}, {y}.")],
                    f"One {g} takes {x} {unit}. In that time {who} could make {x} ÷ {y} = {many(x / y)}.", stim)
    lo, hi = sorted([ca, cb])
    maker, other = (a, b) if ca < cb else (b, a)
    mid, high, low = (lo + hi) / 2, hi + (hi - lo) / 2, lo / 2
    if any(abs(v * 100 - round(v * 100)) > 1e-9 for v in (lo, hi, mid, high, low)):
        raise Degenerate("the prices must print exactly")
    say = lambda who, p: f"{who} makes the {gs} and trades each one for {many(p)}"
    return ask(rng, "Which plan would leave both people better off than making everything for themselves?", say(maker, mid),
               [(say(other, mid), f"To make one {g}, {other} gives up {many(hi)} and {maker} only {many(lo)}. The {gs} should come from {maker}."),
                (say(maker, high), f"{other} can make a {g} by giving up {many(hi)}, and would not pay more than that."), (say(maker, low), f"One {g} costs {maker} {many(lo)}. Selling it for fewer is a loss."),
                (say(other, high), f"The {gs} should come from {maker}, who gives up fewer {hs} for each. The price is above both costs as well.")],
               f"One {g} costs {maker} {many(lo)} and costs {other} {many(hi)}. {maker} has the lower cost, and both gain at any price between the two.", stim)


# ==================================================================== consumer choice

_TREATS = [("Tacos", "Juices", "taco", "juice"), ("Muffins", "Teas", "muffin", "tea"), ("Songs", "Games", "song", "game"), ("Pens", "Pads", "pen", "pad"), ("Rides", "Snacks", "ride", "snack")]


def best_bundle(rng, d):
    """1.6: marginal utility schedules, prices and a budget."""
    A, B, a, b = rng.choice(_TREATS)
    pa, pb = rng.sample([1, 2, 3, 4, 5, 6], 2)
    ra = sorted(rng.sample(range(2, 13), 4), reverse=True)     # utils per dollar of each unit
    rb = sorted(rng.sample(range(2, 13), 4), reverse=True)
    ma, mb = [pa * r for r in ra], [pb * r for r in rb]
    stim = table(f"Marginal utility of each unit. A {a} costs ${pa} and a {b} ${pb}", ["Unit", A, B], list(zip(range(1, 5), ma, mb)))
    if d == "easy":
        n, (g, p, m, r, p2) = rng.randint(1, 4), rng.choice([(a, pa, ma, ra, pb), (b, pb, mb, rb, pa)])
        return pick(rng, f"What is the marginal utility per dollar of {g} number {n}?", r[n - 1], num,
                    [(m[n - 1], f"That is its marginal utility. Divide it by the price, ${p}."), (m[n - 1] * p, "Divide by the price; do not multiply."), (r[n % 4], f"That is {g} number {n % 4 + 1}."),
                     (sum(m[:n]) / p, f"That uses the total utility of {n}. Use the utility of number {n} alone."), (m[n - 1] / p2, "That divides by the price of the other good."), (r[n - 2], f"That is {g} number {(n - 2) % 4 + 1}."),
                     (max(m[n - 1] - p, 1), "Divide by the price; do not subtract."), (r[n - 1] / 2, f"Divide {m[n - 1]} by {p}.")],
                    f"{m[n - 1]} utils ÷ ${p} = {r[n - 1]} utils per dollar.", stim)
    if set(ra) & set(rb) and d == "medium":
        raise Degenerate
    combos = [(i, j) for i in range(5) for j in range(5)]
    cost = lambda c: c[0] * pa + c[1] * pb
    use = lambda c: sum(ma[:c[0]]) + sum(mb[:c[1]])
    name = lambda c: f"{c[0]} {a if c[0] == 1 else A.lower()} and {c[1]} {b if c[1] == 1 else B.lower()}"
    if d == "medium":
        budget = pa + pb + min(pa, pb) + rng.choice([0, 1, 2])
        first = a if ra[0] > rb[0] else b
        order = sorted([(r, a, i + 1) for i, r in enumerate(ra)] + [(r, b, i + 1) for i, r in enumerate(rb)], reverse=True)[:3]
        seq = lambda s: ", then ".join(s)
        right = seq(f"a {g}" for _, g, _ in order)
        alts = {seq(f"a {g}" for g in s) for s in [(a, a, a), (b, b, b), (a, b, a), (b, a, b), (a, a, b), (b, b, a), (a, b, b), (b, a, a)]} - {right}
        def note(o):
            goods = [w.replace("a ", "", 1) for w in o.split(", then ")]
            have = {a: 0, b: 0}
            for i, g in enumerate(goods):
                ga, gb = (ra[have[a]], rb[have[b]])
                best = a if ga > gb else b
                if g != best:
                    return f"At purchase {i + 1} a {best} gives {max(ga, gb)} utils per dollar and a {g} only {min(ga, gb)}."
                have[g] += 1
            return ""
        wrong = [(o, note(o)) for o in sorted(alts)]
        return ask(rng, "With each dollar this buyer gets the most utility possible. In what order are the first three units bought?", right, rng.sample(wrong, 4),
                   "Divide each marginal utility by the price and take the largest left each time: " + ", ".join(f"{g} {i} gives {r}" for r, g, i in order) + " utils per dollar.", stim, est=110)
    budget = rng.randint(max(pa, pb) * 2, 3 * (pa + pb))
    fit = [c for c in combos if cost(c) <= budget]
    top = sorted(fit, key=use, reverse=True)
    best = top[0]
    if use(best) == use(top[1]) or cost(best) != budget or min(best) < 1 or max(best) > 3:
        raise Degenerate("one best bundle that spends the budget")
    full = [c for c in fit if c != best and cost(c) == budget]
    over = [c for c in combos if cost(c) > budget and use(c) > use(best) and c not in fit]
    most = max((c for c in fit if c != best), key=sum)
    cand = [(c, f"It costs ${cost(c)} and gives {use(c)} utils, fewer than {use(best)}.") for c in full] + \
           [(c, f"It gives {use(c)} utils but costs ${cost(c)}, more than the budget.") for c in rng.sample(over, min(2, len(over)))] + \
           [(most, f"It has as many units as the money can buy, but gives {use(most)} utils, fewer than {use(best)}.")] + \
           [(c, f"It costs ${cost(c)} and gives {use(c)} utils, fewer than {use(best)}.") for c in top[1:4]]
    seen, wrong = {best}, []
    for c, note in cand:
        if c not in seen and sum(c):
            seen.add(c)
            wrong.append((name(c), note))
    return ask(rng, f"The buyer has ${budget} to spend on these two goods. Which combination gives the most utility?", name(best), wrong[:4],
               f"Buy in order of utils per dollar until the ${budget} is spent: {best[0]} × ${pa} + {best[1]} × ${pb} = ${budget}, for {use(best)} utils in all. No other combination within the budget gives as many.", stim, est=120)


# ==================================================================== Unit 2

_GOODS = ["honey", "candles", "scarves", "mugs", "jam", "soap", "kites", "belts"]


def market_sum(side):
    """2.1 and 2.2: the market schedule is the sum of the individual ones."""
    def family(rng, d):
        good = rng.choice(_GOODS)
        names = rng.sample(["Ann", "Bo", "Cy", "Di", "Ed", "Flo"], 3)
        P = [2, 4, 6, 8, 10]
        up = side == "supply"
        cols = []
        for _ in range(3):
            start, step = rng.randint(0, 6) if up else rng.randint(9, 20), rng.randint(1, 4)
            cols.append([max(0, start + (i if up else -i) * step) for i in range(5)])
        i = rng.randint(1, 3)
        total = [sum(c[j] for c in cols) for j in range(5)]
        word = "supplied" if up else "demanded"
        who = "sellers" if up else "buyers"
        stim = table(f"Units of {good} that each of three {who} would {'offer' if up else 'buy'} in a week", ["Price", *names], [[f"${p}", *(c[j] for c in cols)] for j, p in enumerate(P)])
        if len({c[i] for c in cols}) < 3 or min(c[i] for c in cols) == 0:
            raise Degenerate
        if d == "easy":
            return pick(rng, f"These are the only {who} in the market. What is the market quantity {word} at a price of ${P[i]}?", total[i], units,
                        [(max(c[i] for c in cols), "That is one person's quantity. Add all three."), (total[i] / 3 if total[i] % 3 == 0 else total[i] + 1, "That is the average of the three. The market quantity is their sum." if total[i] % 3 == 0 else "Add the three quantities in the row again."),
                         (total[i + 1], f"That is the market quantity at ${P[i + 1]}."), (total[i - 1], f"That is the market quantity at ${P[i - 1]}."), (total[i] * P[i], f"That multiplies by the price, which gives {'what the sellers take in' if up else 'what the buyers spend'}, in dollars, and not a quantity."),
                         (min(c[i] for c in cols), "That is one person's quantity. Add all three."), (total[i] - min(c[i] for c in cols), "That leaves one of the three out.")],
                        f"At ${P[i]}: {' + '.join(str(c[i]) for c in cols)} = {total[i]} units.", stim)
        if d == "medium":
            j = i + 1
            a, b = total[i], total[j]
            if a == b:
                raise Degenerate
            move = "rises" if b > a else "falls"
            back = "falls" if b > a else "rises"
            say = lambda w, v, how: f"It {w} by {units(v)}, {how}"
            along, shift = f"a movement along the market {side} curve", f"a shift of the whole market {side} curve"
            other = abs(cols[0][j] - cols[0][i]) or abs(cols[1][j] - cols[1][i])
            if other == abs(b - a) or not other:
                raise Degenerate
            return ask(rng, f"The price rises from ${P[i]} to ${P[j]}. What happens to the market quantity {word}?", say(move, abs(b - a), along),
                       [(say(move, abs(b - a), shift), f"The amount is right. A change in the good's own price moves the market along the curve and does not shift it."),
                        (say(back, abs(b - a), along), f"The row for ${P[j]} adds up to {b} units, and the row for ${P[i]} to {a}."), (say(move, other, along), "That is the change for one person. Add the three."),
                        (say(back, abs(b - a), shift), f"The market quantity goes from {a} to {b} units, and only the price has changed, so the curve stays where it is.")],
                       f"The rows add up to {a} units at ${P[i]} and {b} at ${P[j]}. Only the good's own price has changed, so this is {along}.", stim)
        extra = [rng.randint(3, 9) for _ in range(1)][0]
        gone = rng.choice([0, 1, 2])
        now = total[i] - cols[gone][i] + 3 * extra
        if now == total[i]:
            raise Degenerate
        plus = f"three new {who} arrive, each of whom would {'offer' if up else 'buy'} {extra} units at ${P[i]}"
        return pick(rng, f"{names[gone]} leaves the market, and {plus}. What is the market quantity {word} at ${P[i]} now?", now, units,
                    [(total[i] + 3 * extra, f"{names[gone]} has left, so {units(cols[gone][i])} must come off."), (total[i], "That is the quantity before anyone left or arrived."), (total[i] - cols[gone][i] + extra, f"Three new {who} arrived, not one."),
                     (total[i] - cols[gone][i], f"That leaves out the new {who}."), (3 * extra, f"That counts only the new {who}. Two of the first three are still there."), (total[i + 1] - cols[gone][i + 1] + 3 * extra, f"That uses the row for ${P[i + 1]}."),
                     (total[i - 1] - cols[gone][i - 1] + 3 * extra, f"That uses the row for ${P[i - 1]}."), (total[i] + cols[gone][i] + 3 * extra, f"That adds {names[gone]}'s units in place of taking them off.")],
                    f"The two who stay add up to {total[i] - cols[gone][i]} units at ${P[i]}. The new {who} add 3 × {extra} = {3 * extra}. The total is {now}, and the whole {side} curve has shifted {'right' if now > total[i] else 'left'}.", stim)
    family.__name__ = f"{side}_sum"
    family.__doc__ = f"{'2.2' if side == 'supply' else '2.1'}: market {side} as the sum of three schedules, and what moves it."
    return family


demand_sum, supply_sum = market_sum("demand"), market_sum("supply")


def _schedule(rng):
    """Prices with the quantities demanded and supplied; they are equal at one row that is not at an end."""
    unit = rng.choice([1, 2, 5])
    k = rng.randint(2, 3)
    low = rng.choice([v for v in range(1, 9)]) * unit
    P = [low + i * unit for i in range(6)]
    sd, ss, q = rng.choice([4, 5, 10, 20]), rng.choice([4, 5, 10, 20]), rng.choice([60, 80, 100, 120, 150])
    return P, [q - (i - k) * sd for i in range(6)], [q + (i - k) * ss for i in range(6)], k


def two_schedules(rng, d):
    """2.6 to 2.8: equilibrium, a legal price, and a change in demand, read from a schedule."""
    P, D, S, k = _schedule(rng)
    good = rng.choice(_GOODS)
    stim = table(f"The market for {good}: units per week", ["Price", "Demanded", "Supplied"], [[f"${p}", a, b] for p, a, b in zip(P, D, S)])
    if d == "easy":
        j = rng.choice([x for x in range(6) if x != k])
        gap = abs(D[j] - S[j])
        kind, other = ("shortage", "surplus") if j < k else ("surplus", "shortage")
        way, back = ("rise", "fall") if j < k else ("fall", "rise")
        say = lambda a, v, w: f"A {a} of {v} units, and the price tends to {w}"
        big = max(D[j], S[j])
        return ask(rng, f"The price is ${P[j]} at first, and no law limits it. What is the result?", say(kind, gap, way),
                   [(say(other, gap, back), f"At ${P[j]} buyers want {D[j]} units and sellers offer {S[j]}."), (say(kind, gap, back), f"A {kind} pushes the price toward equilibrium, so it {way}s."),
                    (say(kind, big, way), f"{big} units is one of the two quantities. The {kind} is the gap between them."), (say(other, big, back), f"At ${P[j]} the quantity {'demanded' if j < k else 'supplied'} is the larger one, and the gap is {gap}.")],
                   f"At ${P[j]} the quantity demanded is {D[j]} and the quantity supplied is {S[j]}: a {kind} of {gap}. The price moves toward ${P[k]}, where the two are equal.", stim)
    if d == "medium":
        j = rng.choice([x for x in range(6) if x != k])
        legal = rng.choice(["ceiling", "floor"])
        binds = (j < k) == (legal == "ceiling")
        sold = min(D[j], S[j]) if binds else D[k]
        eq = D[k]
        c = [(eq, "That is the equilibrium quantity. " + (f"At ${P[j]} one side of the market wants less." if binds else "")), (max(D[j], S[j]), f"That is the larger of the two quantities at ${P[j]}. A sale needs both a buyer and a seller."),
             (min(D[j], S[j]), f"The {legal} does not hold the market at ${P[j]}: the equilibrium price, ${P[k]}, is legal."), (abs(D[j] - S[j]), f"That is the gap between the two quantities at ${P[j]}."),
             (D[j] + S[j], "That adds the two quantities."), (min(D[5], S[5]), f"That is the smaller quantity at ${P[5]}."), (min(D[0], S[0]), f"That is the smaller quantity at ${P[0]}.")]
        why = (f"At ${P[j]} buyers want {D[j]} and sellers offer {S[j]}. Only the smaller number can be traded: {sold}." if binds else
               f"The equilibrium price is ${P[k]}. A {legal} of ${P[j]} allows it, so nothing changes and {eq} units are sold.")
        return pick(rng, f"The law sets a price {legal} of ${P[j]}. How many units are sold each week?", sold, units, [x for x in c if x[0] > 0], why, stim)
    step = P[1] - P[0]
    side = rng.choice(["demand", "supply"])
    m = rng.choice([x for x in range(6) if x != k])          # the new equilibrium row
    shift = S[m] - D[m] if side == "demand" else D[m] - S[m]
    q2 = S[m] if side == "demand" else D[m]
    more = "more" if shift > 0 else "fewer"
    who = "Buyers want" if side == "demand" else "Sellers offer"
    say = lambda p, q: f"${p} and {q} units"
    fixed = D if side == "supply" else S                     # the curve that stays
    if min(D[m] + (shift if side == "demand" else 0), S[m] + (shift if side == "supply" else 0)) <= 0 or D[k] + shift <= 0:
        raise Degenerate
    mirror = 2 * k - m
    wrong = [(say(P[k], D[k] + shift), f"At ${P[k]} the two quantities are no longer equal, so the price moves."), (say(P[m], D[k]), f"At ${P[m]} the quantity {'supplied' if side == 'demand' else 'demanded'} is {fixed[m]}, not {fixed[k]}."),
             (say(P[k], D[k]), f"That is the old equilibrium. At ${P[k]} there is now a {'shortage' if (side == 'demand') == (shift > 0) else 'surplus'}.")]
    if 0 <= mirror < 6:
        wrong.append((say(P[mirror], fixed[mirror]), f"That moves the price the wrong way. {'More demand raises' if side == 'demand' and shift > 0 else 'Less demand lowers' if side == 'demand' else 'More supply lowers' if shift > 0 else 'Less supply raises'} it."))
    wrong.append((say(P[m], D[k] + shift), f"The price is right. At ${P[m]} the quantity is {fixed[m]} units on both sides."))
    return ask(rng, f"{who} {abs(shift)} {more} units at every price than the table shows. What are the new equilibrium price and quantity?", say(P[m], q2), wrong,
               f"Add {shift} to the column for {side}." .replace("Add -", "Take ").replace(" to the", " from the" if shift < 0 else " to the") + f" The two columns are then equal at ${P[m]}, with {q2} units.", stim)


def price_points(rng, d):
    """2.3: elasticity from two points of a schedule, and total revenue along it."""
    good = rng.choice(["posters", "T-shirts", "candles", "phone cases", "tote bags"])
    if d == "easy":
        p, q = rng.choice([10, 20, 40, 50]), rng.choice([100, 200, 400, 500])
        dp, e = rng.choice([10, 20, 50]), rng.choice([0.2, 0.4, 0.5, 1, 1.5, 2, 2.5])
        up = rng.random() < 0.5
        p2, q2 = p * (1 + (dp if up else -dp) / 100), q * (1 - (dp if up else -dp) * e / 100)
        dq = dp * e
        if p2 != int(p2) or q2 != int(q2) or q2 <= 0 or dq != int(dq):
            raise Degenerate
        stim = table(f"Weekly sales of {good} at one shop", ["", "Before", "After"], [["Price", usd(p), usd(p2)], ["Quantity", num(q), num(q2)]])
        word = "elastic" if e > 1 else "inelastic" if e < 1 else "unit elastic"
        say = lambda v, w: f"{v:.2f}, so demand is {w}"
        slope = abs(q2 - q) / abs(p2 - p)
        sort = lambda v: "elastic" if v > 1 else "inelastic" if v < 1 else "unit elastic"
        others = [w for w in ("elastic", "inelastic", "unit elastic") if w != word]
        wrong = [(say(e, others[0] if e != 1 else rng.choice(others)), "The number is right. Demand is elastic above 1, inelastic below 1 and unit elastic at exactly 1.")]
        if e != 1:
            wrong += [(say(1 / e, sort(1 / e)), "That is the percent change in price over the percent change in quantity. Turn it over."),
                      (say(1 / e, word), "The description is right, but the number is upside down: put the change in quantity on top.")]
        wrong += [(say(slope, sort(slope)), "That divides the change in units by the change in dollars. Use percent changes."), (say(dq, sort(dq)), f"That is only the percent change in quantity. Divide it by the {dp}% change in price."),
                  (say(dp, sort(dp)), "That is only the percent change in price."), (say(e * 10, sort(e * 10)), f"{num(dq)}% ÷ {dp}% is {num(e)}: check the decimal point.")]
        return ask(rng, "What is the price elasticity of demand, in size? Measure each percent change from the starting value.", say(e, word), wrong,
                   f"Price: {num(abs(p2 - p))} ÷ {p} = {dp}%. Quantity: {num(abs(q2 - q))} ÷ {q} = {num(dq)}%. {num(dq)} ÷ {dp} = {num(e)}.", stim)
    a, step = rng.choice([(12, 2), (14, 2), (6, 1), (7, 1), (30, 5), (35, 5), (24, 4), (28, 4)])
    f = rng.choice([1, 5, 10, 20])
    P = [step * i for i in range(1, a // step)][:6]
    Q = [(a - p) // step * f * 10 for p in P]
    TR = [p * q for p, q in zip(P, Q)]
    stim = table(f"Demand for {good} at one shop, per week", ["Price", "Quantity"], [[f"${p}", num(q)] for p, q in zip(P, Q)])
    if d == "medium":
        i = rng.randrange(len(P) - 1)
        x, y = TR[i], TR[i + 1]
        word = "inelastic" if y > x else "elastic" if y < x else "unit elastic"
        say = lambda w, v, z: f"Revenue {w}{' by ' + usd(v) if v else ''}, so demand is {z} in this range"
        move = "rises" if y > x else "falls" if y < x else "does not change"
        flip = {"rises": "falls", "falls": "rises"}
        kinds = [k for k in ("elastic", "inelastic", "unit elastic") if k != word]
        opts = [(say(move, abs(y - x), k), "The change in revenue is right. " + ("When price and revenue move the same way, demand is inelastic." if y > x else "When price and revenue move opposite ways, demand is elastic." if y < x else "When a change in price leaves revenue as it was, demand is unit elastic.")) for k in kinds]
        if y != x:
            opts += [(say(flip[move], abs(y - x), "elastic" if word == "inelastic" else "inelastic"), f"Multiply price by quantity in both rows: {usd(x)} at ${P[i]} and {usd(y)} at ${P[i + 1]}."),
                     (say(flip[move], abs(y - x), word), f"Multiply price by quantity in both rows: {usd(x)} at ${P[i]} and {usd(y)} at ${P[i + 1]}.")]
        else:
            opts += [(say("rises", (P[i + 1] - P[i]) * Q[i], "inelastic"), f"That keeps the old quantity. At ${P[i + 1]} only {Q[i + 1]} are sold."), (say("falls", (Q[i] - Q[i + 1]) * P[i], "elastic"), f"That keeps the old price. The {Q[i + 1]} still sold bring in ${P[i + 1]} each.")]
        return ask(rng, f"The shop raises its price from ${P[i]} to ${P[i + 1]}. What happens to total revenue, and what does that show?", say(move, abs(y - x), word), opts,
                   f"Revenue is {P[i]} × {Q[i]} = {usd(x)} before and {P[i + 1]} × {Q[i + 1]} = {usd(y)} after. " +
                   ("Price and revenue move the same way, so demand is inelastic." if y > x else "Price and revenue move opposite ways, so demand is elastic." if y < x else "The two percent changes offset each other, so demand is unit elastic."), stim)
    steps = [(P[i], P[i + 1], TR[i + 1] - TR[i]) for i in range(len(P) - 1)]
    el, inel = [s for s in steps if s[2] < 0], [s for s in steps if s[2] > 0]
    if not el or not inel:
        raise Degenerate
    lo, hi = max(s[1] for s in inel), min(s[0] for s in el)
    A = f"Elastic above ${hi}, inelastic below ${lo}" if lo != hi else f"Elastic above ${hi} and inelastic below it"
    B = f"Inelastic above ${hi}, elastic below ${lo}" if lo != hi else f"Inelastic above ${hi} and elastic below it"
    slope, up_, low_ = "The same at every price, as the slope is", "Elastic at every price", "Inelastic at every price"
    return ask(rng, "How does the price elasticity of demand change along this schedule?", A,
               [(B, f"Revenue rises with the price up to ${lo} and falls beyond ${hi}. Revenue that moves with the price means inelastic demand."), (slope, f"The slope is the same: each ${step} changes sales by {num(Q[0] - Q[1])} units. Elasticity compares percent changes, and the same step is a larger percent of a small number."),
                (up_, f"From ${P[0]} to ${P[1]} revenue rises from {usd(TR[0])} to {usd(TR[1])}, so demand is inelastic there."), (low_, f"From ${P[-2]} to ${P[-1]} revenue falls from {usd(TR[-2])} to {usd(TR[-1])}, so demand is elastic there.")],
               "Work out revenue at each price: " + ", ".join(usd(t) for t in TR) + f". It rises with the price up to ${lo}, so demand is inelastic there, and it falls with the price beyond ${hi}, so demand is elastic there.", stim)


def supply_response(rng, d):
    """2.4: the price elasticity of supply, and how it grows with time."""
    good, one, prices, first, later = rng.choice([("apartments", "the monthly rent of an apartment", (800, 1000, 1200, 2000), "In 1 month", "In 3 years"), ("peaches", "a crate of peaches", (10, 20, 40), "In 1 month", "In 5 years"),
                                                  ("oil", "a barrel of oil", (40, 50, 80), "In 1 week", "In 4 years"), ("handmade chairs", "a handmade chair", (40, 50, 80, 200), "In 1 week", "In 1 year"), ("electricity", "a megawatt-hour of electricity", (20, 40, 50), "In 1 day", "In 6 years")])
    p, q = rng.choice(prices), rng.choice([200, 400, 500, 1000])
    dp = rng.choice([10, 20, 25, 50])
    e1, e2 = rng.choice([(0, 0.8), (0.1, 1), (0.2, 1.5), (0.2, 2), (0.4, 1.2), (0.5, 2), (0, 1.5), (0.4, 2.5)])
    p2, qa, qb = p * (1 + dp / 100), q * (1 + dp * e1 / 100), q * (1 + dp * e2 / 100)
    if any(abs(v - round(v)) > 1e-9 for v in (p2, qa, qb)):
        raise Degenerate
    p2, qa, qb = round(p2), round(qa), round(qb)
    stim = table(f"{'The price of ' if one[:3] != 'the' else ''}{one} rises. Quantity supplied before, soon after and later".replace("the monthly", "The monthly"), ["", "Price", "Quantity"], [["Before", usd(p), num(q)], [first, usd(p2), num(qa)], [later, usd(p2), num(qb)]])
    pct = lambda e: num(dp * e)
    ask_e = "Measure percent changes from the first row."
    if d == "easy":
        return pick(rng, f"What is the price elasticity of supply {later[0].lower() + later[1:]}? {ask_e}", e2, num,
                    [(1 / e2, "Divide the percent change in quantity by the percent change in price, not the other way round."), (e1, f"That is the elasticity {first[0].lower() + first[1:]}."), (dp * e2, f"That is the percent change in quantity. Divide it by {dp}%."),
                     (round((qb - q) / (p2 - p), 2), "That divides units by dollars. Use percent changes."), (dp, "That is the percent change in price."), (e2 * 2, f"{pct(e2)}% ÷ {dp}%: work it out again."), (e2 / 2, f"{pct(e2)}% ÷ {dp}%: work it out again."), (round(qb / q, 2), "That is the new quantity over the old one. Use the percent change.")],
                    f"Quantity rises by {num(qb - q)} ÷ {num(q)} = {pct(e2)}% and price by {num(p2 - p)} ÷ {num(p)} = {dp}%. {pct(e2)} ÷ {dp} = {num(e2)}.", stim)
    kind = lambda e: "perfectly inelastic" if e == 0 else "inelastic" if e < 1 else "elastic" if e > 1 else "unit elastic"
    if d == "medium":
        say = lambda x, y: f"{x.capitalize()} at first and {y} later"
        k1, k2 = kind(e1), kind(e2)
        pool = [z for z in ("perfectly inelastic", "inelastic", "unit elastic", "elastic") if z not in (k1, k2)]
        if e1 == 0:                                         # "inelastic at first" is true of a supply that does not respond at all
            pool.sort(key=lambda z: z == "inelastic")
        n1 = f"At first the quantity rises {pct(e1)}% when the price rises {dp}%, an elasticity of {num(e1)}."
        n2 = f"Later the quantity rises {pct(e2)}%, an elasticity of {num(e2)}."
        if k1 == k2:
            raise Degenerate
        return ask(rng, f"How is the supply of {good} described? {ask_e}", say(k1, k2), [(say(k2, k1), n1 + " " + n2), (say(k1, pool[-1]), n2), (say(pool[0], k2), n1), (say(pool[-1], pool[0]), n1 + " " + n2)], n1 + " " + n2, stim)
    dq2 = rng.choice([10, 20, 30, 40, 50])
    if e2 == 1 or dq2 / e2 != int(dq2 / e2) or dq2 / e2 == dp or e1 and dq2 / e1 > 400:
        raise Degenerate
    need = dq2 / e2
    pc = lambda v: f"{num(v)}%"
    return pick(rng, f"The elasticity {later[0].lower() + later[1:]} stays the same for other changes in price. By what percent would the price have to rise from {usd(p)} to raise the quantity supplied by {dq2}% over that time?", need, pc,
                [(dq2 * e2, "Divide by the elasticity; do not multiply."), (dq2, "That would be right only for an elasticity of 1."), (dp, "That is the rise in price in the table."), (dq2 / e1 if e1 else dq2 * 3, f"That uses the elasticity {first[0].lower() + first[1:]}." if e1 else "Divide the percent change you want by the elasticity."),
                 (need * 2, f"The elasticity is {num(e2)}: divide {dq2} by it."), (need / 2, f"The elasticity is {num(e2)}: divide {dq2} by it."), (e2, "That is the elasticity itself, not a percent change in price."),
                 (need / 4, f"The elasticity is {num(e2)}: divide {dq2} by it.")],
                f"The elasticity is {pct(e2)} ÷ {dp} = {num(e2)}. To get {dq2}% more, the price must rise {dq2} ÷ {num(e2)} = {num(need)}%.", stim)


_W = ["bus rides", "coffee", "gasoline", "printers", "pizza"]


def five_goods(rng, d):
    """2.5: income and cross-price elasticities of five goods, from how each one responded."""
    w = rng.choice(_W)
    di, dw = rng.choice([5, 10]), rng.choice([10, 20])
    zero = [] if d == "hard" else [0]                       # an unrelated good fits neither description
    inc = rng.sample([-2, -1.2, -0.5, *zero, 0.4, 0.5, 1.2, 1.5, 2, 3], 5)
    cro = rng.sample([-1.5, -1, -0.6, -0.2, *zero, 0.2, 0.4, 0.8, 1.2], 5)
    names = list("ABCDE")
    I, C = [e * di for e in inc], [e * dw for e in cro]
    pct = lambda v: ("+" if v > 0 else "") + num(v) + "%"
    stim = table(f"Change in the quantity demanded of five goods when incomes rise {di}% and, in another year, when the price of {w} rises {dw}%", ["Good", f"Income +{di}%", f"Price +{dw}%"], [[n, pct(a), pct(b)] for n, a, b in zip(names, I, C)])
    signs = lambda e: "inferior" if e < 0 else "normal" if e > 0 else "neither"
    rel = lambda e: "substitute" if e > 0 else "complement" if e < 0 else "unrelated"
    if d == "easy":
        q, test, say = rng.choice([("Which good is inferior?", lambda i: inc[i] < 0, None), (f"Which good is a substitute for {w}?", lambda i: cro[i] > 0, None), (f"Which good is a complement to {w}?", lambda i: cro[i] < 0, None)])
        hit = [i for i in range(5) if test(i)]
        if len(hit) != 1 or 0 in inc and "inferior" in q or 0 in cro and "inferior" not in q:
            raise Degenerate("one good must fit")
        i = hit[0]
        def note(j):
            if "inferior" in q:
                return f"Its quantity rises when incomes rise, so it is a normal good." + (" The other column is about a price, not income." if cro[j] < 0 else "")
            return f"Its quantity {'rises' if cro[j] > 0 else 'falls'} when {w} cost{'' if w.endswith('s') else 's'} more, so it is a {rel(cro[j])}."
        return ask(rng, q, f"Good {names[i]}", [(f"Good {names[j]}", note(j)) for j in range(5) if j != i],
                   (f"Good {names[i]} is the only one whose quantity falls when incomes rise." if "inferior" in q else f"Good {names[i]} is the only one whose quantity {'rises' if cro[i] > 0 else 'falls'} when the price of {w} rises: buyers {'use it in place of' if cro[i] > 0 else 'use it together with'} {w}."), stim)
    i = rng.randrange(5)
    if d == "medium":
        income = rng.random() < 0.5
        e, base, change = (inc[i], di, I[i]) if income else (cro[i], dw, C[i])
        other_e, other_change = (cro[i], C[i]) if income else (inc[i], I[i])
        if e == 0:
            raise Degenerate
        what = "income elasticity of demand" if income else f"cross-price elasticity of demand with respect to the price of {w}"
        return pick(rng, f"What is the {what} for good {names[i]}?", e, num,
                    [(-e, f"The size is right. The quantity {'rose' if e > 0 else 'fell'}, so the elasticity is {'positive' if e > 0 else 'negative'}."), (round(1 / e, 2), "Divide the percent change in quantity by the percent change that caused it, not the other way round."), (change, f"That is the percent change in quantity. Divide it by {base}%."),
                     (other_e, "That uses the other column."), (e * 2, f"{num(change)}% ÷ {base}%: work it out again."), (e / 2, f"{num(change)}% ÷ {base}%: work it out again."), (-round(1 / e, 2), "That is upside down and has the wrong sign.")],
                    f"{num(change)}% ÷ {base}% = {num(e)}.", stim)
    pairs = [(signs(a), rel(b)) for a, b in zip(inc, cro)]
    alone = [j for j in range(5) if pairs.count(pairs[j]) == 1]
    if not alone:
        raise Degenerate
    i = rng.choice(alone)
    big = lambda s: {"substitute": f"a substitute for {w}", "complement": f"a complement to {w}"}[s]
    return ask(rng, f"Which good is both {'an inferior good' if pairs[i][0] == 'inferior' else 'a normal good'} and {big(pairs[i][1])}?", f"Good {names[i]}",
               [(f"Good {names[j]}", f"It is {'an inferior' if pairs[j][0] == 'inferior' else 'a normal'} good and {big(pairs[j][1])}: its income elasticity is {num(inc[j])} and its cross-price elasticity {num(cro[j])}.") for j in range(5) if j != i],
               f"Good {names[i]}: when incomes rise its quantity {'falls' if inc[i] < 0 else 'rises'}, and when {w} cost{'' if w.endswith('s') else 's'} more its quantity {'rises' if cro[i] > 0 else 'falls'}.", stim)


def subsidy_graph(rng, d):
    """2.8: a subsidy to sellers in a competitive market: two prices, who gains, its cost and the deadweight loss."""
    t = rng.choice(_SCALES)
    sd, ss, move = rng.choice([(1, 1, 1), (2, 1, 1), (1, 2, 1), (1, 1, 2), (3, 1, 1), (1, 3, 1)])
    k0, p0 = rng.choice([2, 3, 4]), rng.choice([4, 5, 6, 7])
    s, k1 = (sd + ss) * move, k0 + move
    pb, ps = p0 - sd * move, p0 + ss * move
    d0, s0 = p0 + sd * k0, p0 - ss * k0
    if not (k1 <= 5 and _fits(d0) and s0 - s >= -6 and s0 >= 0 and pb >= 1 and ps <= 11):
        raise Degenerate("the lines do not fit the axes")
    q0, q1 = k0 * t, k1 * t
    stim = graph("A market before and after a subsidy to sellers", "Quantity (units)", "Price ($)", 6 * t, 12,
                 [("D", _seg(d0, -sd / t, 6 * t, 12)), ("S1", _seg(s0, ss / t, 6 * t, 12)), ("S2", _seg(s0 - s, ss / t, 6 * t, 12), {"dashed": True})], x_step=t, y_step=1)
    told = f"The government pays sellers {usd(s)} for each unit sold, which moves supply from S1 to the dashed line, S2."
    if d == "easy":
        say = lambda a, b, q: f"Buyers pay {usd(a)}, sellers receive {usd(b)} with the subsidy, and {q:,} units are sold"
        return ask(rng, f"{told} What price do buyers pay, what do sellers receive for each unit, and how much is sold?", say(pb, ps, q1),
                   [(say(p0 - s, p0, q1) if p0 - s >= 0 else say(p0, p0 + s, q1), "The price buyers pay changes by less than the whole subsidy. Read it where D meets S2."),
                    (say(pb, ps, q0), "The prices are right. The lower price brings in more buyers: read the quantity where D meets S2."),
                    (say(p0, p0 + s, q0), f"The larger supply lowers the market price from {usd(p0)} to {usd(pb)}, so buyers gain as well."), (say(p0, ps, q1), f"Buyers no longer pay {usd(p0)}: D meets S2 at {usd(pb)}."),
                    (say(ps, pb, q1), "Those two prices are turned round. Sellers receive the buyers' price plus the subsidy.")],
                   f"D meets S2 at {q1:,} units and {usd(pb)}. Sellers receive {usd(pb)} + {usd(s)} = {usd(ps)}, the height of S1 at {q1:,} units.", stim)
    if d == "medium":
        b, w = p0 - pb, ps - p0
        say = lambda x, y: f"Buyers gain {usd(x)} a unit and sellers {usd(y)}"
        uneven = rng.choice([1, 3]) * s / 4
        wrong = [(say(s, 0), f"Sellers receive {usd(ps)} for each unit, up from {usd(p0)}."), (say(0, s), f"Buyers pay {usd(pb)}, down from {usd(p0)}."),
                 (say(w, b) if b != w else say(uneven, s - uneven), f"Compare each side's price with {usd(p0)}, the price before the subsidy."), (say(s / 2, s / 2) if b != w else say(s - uneven, uneven), "The two sides gain equally only when the curves are equally steep." if b != w else f"Compare each side's price with {usd(p0)}, the price before the subsidy."),
                 (say(s, s), f"The whole subsidy is {usd(s)} a unit, so the two gains must add up to that.")]
        return ask(rng, f"{told} How is the benefit of the subsidy divided?", say(b, w), wrong,
                   f"The price was {usd(p0)}. Buyers now pay {usd(pb)}, and sellers receive {usd(ps)}. " + ("The curves are equally steep, so the sides share it equally." if b == w else f"The side with the steeper curve, here the {'buyers' if b > w else 'sellers'}, gains more."), stim)
    cost, dwl = s * q1, s * (q1 - q0) / 2
    if rng.random() < 0.5:
        return pick(rng, f"{told} What does the subsidy cost the government?", cost, usd,
                    [(s * q0, f"The subsidy is paid on every unit sold with it, {q1:,}, not on the old quantity."), (dwl, "That is the deadweight loss."), (s * (q1 - q0), "The subsidy is paid on every unit, not only on the additional ones."), (ps * q1, "That is everything sellers receive, the buyers' payments included."),
                     (pb * q1, "That is what buyers pay."), (cost / 2, "This is a rectangle: the subsidy times the quantity sold."), (cost * 2, f"Multiply {usd(s)} by {q1:,}.")], f"{usd(s)} × {q1:,} units = {usd(cost)}.", stim)
    return pick(rng, f"{told} Without the subsidy this market is efficient. What deadweight loss does the subsidy cause?", dwl, usd,
                [(dwl * 2, "The loss is a triangle: half of base times height."), (cost, "That is what the subsidy costs. Most of it goes to buyers and sellers and is not lost."), (0, "Units beyond the old equilibrium cost more to make than they are worth to their buyers. That is a loss."),
                 (s * q0 / 2, "The triangle is as wide as the rise in quantity, not as the old quantity."), ((p0 - pb) * (q1 - q0) / 2, "The triangle's height is the whole subsidy, not only the fall in the buyers' price."), (cost / 2, f"The triangle is only {q1 - q0:,} units wide."), (dwl * 3, "Take half of the rise in quantity times the subsidy.")],
                f"The quantity rises from {q0:,} to {q1:,} units, and each additional unit costs more than it is worth: ½ × {q1 - q0:,} × {num(s)} = {usd(dwl)}.", stim)


def tariff_graph(rng, d):
    """2.9: a small country that imports at the world price, with and without a tariff."""
    t = rng.choice(_SCALES)
    slope = rng.choice([1, 1, 2])
    k0, p0 = 3, rng.choice([6, 7, 8] if slope == 1 else [6])
    d0, s0 = p0 + slope * k0, p0 - slope * k0
    pw, tar = rng.choice([(p0 - 2 * slope, slope), (p0 - 3 * slope, slope), (p0 - 3 * slope, 2 * slope)])
    if pw < 1 or not _fits(d0, s0):
        raise Degenerate
    pt = pw + tar
    qd, qs = (lambda p: round((d0 - p) / slope * t)), (lambda p: round((p - s0) / slope * t))
    if qd(pw) > 6 * t or qs(pw) < 0:
        raise Degenerate
    dash = [{"y": pw, "label": "World"}] + ([{"y": pt, "label": "Tariff"}] if d != "easy" else [])
    stim = graph("A small country's market for one good", "Quantity (units)", "Price ($)", 6 * t, 12, [("D", _seg(d0, -slope / t, 6 * t, 12)), ("S", _seg(s0, slope / t, 6 * t, 12))], x_step=t, y_step=1, hlines=dash)
    if d == "easy":
        if qs(pw) == 0:
            raise Degenerate
        say = lambda a, b: f"Home sellers supply {a:,} units, and {b:,} are imported"
        m = qd(pw) - qs(pw)
        return ask(rng, f"D and S are demand and supply at home. The country can buy any amount at the world price, {usd(pw)}, and trades freely. Which statement is correct?", say(qs(pw), m),
                   [(say(qd(pw), 0), f"At {usd(pw)} home sellers offer only {qs(pw):,} units."), (say(k0 * t, 0), f"That is the outcome without trade. No buyer at home pays {usd(p0)} when the good costs {usd(pw)} abroad."),
                    (say(0, qd(pw)), f"Home sellers still offer {qs(pw):,} units at {usd(pw)}."), (say(qs(pw), qd(pw)), f"{qd(pw):,} units is all that buyers take, home output included."), (say(m, qs(pw)), "Those two numbers are turned round.")],
                   f"At {usd(pw)} buyers want {qd(pw):,} units and home sellers offer {qs(pw):,}. Imports fill the gap: {qd(pw):,} − {qs(pw):,} = {m:,}.", stim)
    imp, free = qd(pt) - qs(pt), qd(pw) - qs(pw)
    if imp <= 0 or d == "medium" and qs(pw) == 0:
        raise Degenerate
    told = f"D and S are demand and supply at home. The country buys at the world price, {usd(pw)}. It then puts a tariff of {usd(tar)} on each unit imported, and the price at home rises to {usd(pt)}."
    if d == "medium":
        say = lambda a, b: f"Home output rises to {a:,} units, and imports fall to {b:,}"
        return ask(rng, f"{told} What happens to home output and to imports?", say(qs(pt), imp),
                   [(say(qd(pt), imp), f"{qd(pt):,} units is what buyers take at {usd(pt)}. Read home output from S."), (say(qs(pt), qd(pt)), "That counts everything buyers take as imports. Take away what home sellers supply."),
                    (say(k0 * t, 0), f"Imports end only if the price reaches {usd(p0)}, where D and S cross."), (say(qs(pt), free - (qs(pt) - qs(pw))), "Imports fall for two reasons: home output rises, and buyers take less at the higher price."), (say(qs(pw), imp), f"That is home output at the world price. At {usd(pt)} home sellers offer more.")],
                   f"At {usd(pt)} home sellers offer {qs(pt):,} units and buyers want {qd(pt):,}. Imports are {qd(pt):,} − {qs(pt):,} = {imp:,}, down from {free:,}.", stim)
    rev, loss = tar * imp, tar * (qs(pt) - qs(pw) + qd(pw) - qd(pt)) / 2
    cs, ps = tar * (qd(pw) + qd(pt)) / 2, tar * (qs(pw) + qs(pt)) / 2
    which = rng.choice(["revenue", "loss", "cs"])
    if which == "revenue":
        return pick(rng, f"{told} How much revenue does the tariff raise?", rev, usd,
                    [(tar * free, "Use the units imported after the tariff, not before."), (tar * qd(pt), "The tariff is paid only on imports, not on what home sellers supply."), (pt * imp, "That is what buyers pay for the imports. The government gets only the tariff."), (loss, "That is the deadweight loss."), (rev / 2, "Revenue is a rectangle: the tariff times the units imported."),
                     (pw * imp, "That is what foreign sellers receive.")], f"{usd(tar)} × {imp:,} units imported = {usd(rev)}.", stim)
    if which == "loss":
        return pick(rng, f"{told} What is the deadweight loss of the tariff?", loss, usd,
                    [(loss * 2, "There are two triangles, and each is half of base times height."), (loss / 2, "That is one of the two triangles. There is one on each side of the imports."), (rev, "That is the tariff revenue, which is transferred to the government and not lost."), (cs, "That is the fall in consumer surplus. Part of it goes to home sellers and to the government."), (rev + loss, "Leave out the revenue: it is a transfer.")],
                    f"Home output rises by {qs(pt) - qs(pw):,} units and purchases fall by {qd(pw) - qd(pt):,}. ½ × {num(tar)} × ({qs(pt) - qs(pw):,} + {qd(pw) - qd(pt):,}) = {usd(loss)}.", stim)
    return pick(rng, f"{told} By how much does consumer surplus fall?", cs, usd,
                [(ps, "That is the gain in producer surplus at home."), (rev, "That is the tariff revenue, only a part of what buyers lose."), (tar * qd(pw), "Not every unit is still bought. Take the average of the two quantities buyers want."), (tar * qd(pt), "That leaves out the units buyers give up."), (loss, "That is the deadweight loss, only a part of what buyers lose."), (cs * 2, "The area is a strip whose length is the average of the two quantities.")],
                f"The lost area is a strip {usd(tar)} high between the two price lines, as long as buyers' quantity: {num(tar)} × ({qd(pw):,} + {qd(pt):,}) ÷ 2 = {usd(cs)}.", stim)


# ==================================================================== Unit 3

_SHOPS = [("Lia", "a bakery", "Flour"), ("Omar", "a bike shop", "Parts"), ("June", "a nail salon", "Supplies"), ("Ravi", "a print shop", "Paper"), ("Tess", "a pet shop", "Stock"), ("Hugo", "a food truck", "Food")]


def ledger(rng, d):
    """3.4: accounting and economic profit from one year's figures, implicit costs among them."""
    who, shop, stuff = rng.choice(_SHOPS)
    she = "he" if who in ("Omar", "Ravi", "Hugo") else "she"
    th = lambda a, b: rng.randint(a, b) * 1000
    wages, rent, stock, job, interest = th(20, 60), th(10, 30), th(10, 40), th(30, 70), th(1, 8)
    explicit, implicit = wages + rent + stock, job + interest
    econ = rng.choice([-20, -15, -10, -5, 5, 10, 15, 20, 25]) * 1000
    revenue = explicit + implicit + econ
    acc = revenue - explicit
    rows = [["Revenue", num(revenue)], ["Wages paid", num(wages)], ["Rent paid", num(rent)], [f"{stuff} bought", num(stock)], ["Pay given up", num(job)], ["Interest lost", num(interest)]]
    stim = table(f"{who} runs {shop}. One year, in dollars. “Pay given up” is what {she} could earn in another job. “Interest lost” is what the savings {she} put into the business would have earned in a bank", ["", "Amount"], rows)
    if d == "easy":
        return pick(rng, f"What is {who}'s accounting profit for the year?", acc, usd,
                    [(econ, "That is economic profit. Accounting profit subtracts only what was paid out."), (revenue - wages - rent, f"Subtract the {stuff.lower()} bought as well."), (explicit, "That is the total paid out. Subtract it from revenue."), (revenue, "That is revenue, before any cost."), (acc - interest, "The interest lost was never paid out, so an accountant does not count it."),
                     (acc - job, f"The pay {who} gave up was never paid out, so an accountant does not count it."), (acc + rent, "Subtract the rent as well.")],
                    f"Paid out: {num(wages)} + {num(rent)} + {num(stock)} = {num(explicit)}. {num(revenue)} − {num(explicit)} = {usd(acc)}.", stim)
    if d == "medium":
        return pick(rng, f"What is {who}'s economic profit for the year?", econ, usd,
                    [(acc, "That is accounting profit. Subtract the implicit costs too."), (acc - job, "Subtract the interest lost as well: the savings had another use."), (acc - interest, f"Subtract the pay {who} gave up as well."), (-implicit, "Those are the implicit costs alone."), (-econ, "Set the total cost against revenue again to find the sign."), (revenue - implicit, "That leaves out what was paid out."),
                     (econ - 10000, "Add up the five costs again."), (econ + 10000, "Add up the five costs again."), (econ - 20000, "Add up the five costs again.")],
                    f"Paid out: {num(explicit)}. Given up: {num(job)} + {num(interest)} = {num(implicit)}. {num(revenue)} − {num(explicit)} − {num(implicit)} = {usd(econ)}.", stim)
    stay = econ > 0
    say = lambda a, b: f"{a}: {b}"
    keep, leave = "Keep the business", "Close it when the lease ends"
    more = lambda v, w: f"{she} earns {usd(v)} {w} than in the next-best use of the same time and savings"
    right = say(keep, more(econ, "more")) if stay else say(leave, more(-econ, "less"))
    wrong = [(say(leave if stay else keep, more(abs(econ), "less" if stay else "more")), f"Set all the costs, {usd(explicit + implicit)}, against revenue of {usd(revenue)}."),
             (say(keep, more(acc, "more")), f"{usd(acc)} is what is left after the bills. It leaves out the pay and the interest given up, {usd(implicit)}.")]
    wrong.append((say(leave, f"the pay given up, {usd(job)}, is more than the interest lost"), "Both are costs of staying in business. Comparing them with each other decides nothing."))
    wrong.append((say(keep, f"{she} has already paid out {usd(explicit)} this year, and closing would waste all of that money"), "What was paid this year is gone. Next year's choice compares next year's revenue with next year's costs."))
    return ask(rng, f"{who} expects every year to be like this one. In the long run, what should {she} do?", right, wrong,
               f"All costs: {num(explicit)} paid and {num(implicit)} given up, {num(explicit + implicit)} in all, against revenue of {num(revenue)}. Economic profit is {usd(econ)}, so {'the business does better than the next-best use' if stay else 'the next-best use does better than the business'}.", stim, est=110)


# ==================================================================== Unit 4

def each_buyer(rng, d):
    """4.3: one price for all against perfect price discrimination, from what each buyer would pay."""
    good = rng.choice(["a private tour", "a custom ring", "a portrait", "a boat trip", "a piano lesson", "a cooking class"])
    top, step = rng.choice([40, 45, 50, 60, 70]), rng.choice([4, 5, 6, 8])
    W = [top - i * step for i in range(6)]
    c = rng.randint(max(3, W[5] - 6), W[3] - 1)
    if c in W or W[5] <= 0:
        raise Degenerate
    stim = table(f"The most each of six buyers would pay for {good}. Each one costs the seller ${c} to provide, and there is no fixed cost", ["Buyer", "Would pay"], [[i + 1, f"${w}"] for i, w in enumerate(W)])
    n = sum(w > c for w in W)
    single = [(W[i] - c) * (i + 1) for i in range(6)]
    best = max(range(6), key=lambda i: single[i])
    if sorted(single)[-1] == sorted(single)[-2]:
        raise Degenerate("one best price")
    pd = sum(w - c for w in W[:n])
    cs1 = sum(w - W[best] for w in W[:best + 1])
    if d == "easy":
        return pick(rng, "The seller can charge each buyer a different price, the most that buyer would pay. How much profit does it earn?", pd, usd,
                    [(single[best], f"That is the most it could earn with one price for everyone, {usd(W[best])}."), (sum(W[:n]), f"That is revenue. Take off the cost of {n}, {usd(n * c)}."), (sum(W) - 6 * c, f"It does not sell to buyers who would pay less than ${c}.") if n < 6 else (sum(W), "That is revenue. Take off the costs."),
                     ((W[0] - c) * n, "Only the first buyer would pay that much."), ((W[n - 1] - c) * n, "That is one price for all of them. Here each pays a different price."), (pd - (W[n - 1] - c), f"Buyer {n} would also pay more than the cost."), (sum(W) if n < 6 else sum(W) + c, f"That adds up what all six would pay and takes off no costs.") if n < 6 else ((W[0] - c) * 6 + c, "Each buyer pays a different price. Add up the six gaps."),
                     ((W[0] - c) * 6, "Only the first buyer would pay that much."), (cs1, "That is what buyers would keep under one price.")],
                    f"It sells to buyers 1 to {n}, who would pay more than ${c}: " + " + ".join(f"({w} − {c})" for w in W[:n]) + f" = {usd(pd)}.", stim)
    if d == "medium":
        say = lambda q, v: f"{q} sold and {usd(v)} of consumer surplus"
        alt = sum(w - W[n - 1] for w in W[:n])
        return ask(rng, "Compare two ways of selling. With one price for everyone the seller picks the most profitable price. With perfect price discrimination each buyer pays the most he or she would pay. What does discrimination lead to?", say(n, 0),
                   [(say(best + 1, cs1), f"That is the result with one price, {usd(W[best])}."), (say(best + 1, 0), f"Surplus does fall to zero. But the seller no longer cuts the price for others when it adds a buyer, so it sells to everyone who would pay more than ${c}."),
                    (say(n, cs1), "Each buyer pays the most he or she would pay, so none of them keeps any surplus."), (say(n, alt), "That would be the surplus if all of them paid the price of the last buyer."), (say(6, 0), f"Some buyers would pay less than the ${c} it costs.")],
                   f"The seller serves every buyer who would pay more than ${c}, {n} in all, and keeps the whole difference. With one price, {usd(W[best])}, it would sell {best + 1} and leave buyers {usd(cs1)}.", stim)
    lost = sum(w - c for w in W[best + 1:n])
    if not lost:
        raise Degenerate("no deadweight loss to remove")
    kind = rng.choice(["profit", "loss"])
    if kind == "profit":
        return pick(rng, "The seller now charges one price, the one that earns the most. By how much would profit rise if it could charge each buyer the most that buyer would pay?", pd - single[best], usd,
                    [(pd, "That is the whole profit under price discrimination. Subtract the profit it earns now."), (single[best], "That is the profit with one price."), (cs1, f"That is what the first {best + 1} buyers keep now. Price discrimination also adds buyers."), (lost, f"That comes from the additional buyers only. The first {best + 1} would also pay more than now."),
                     (sum(W[:n]) - W[best] * (best + 1), "That is the rise in revenue. The additional units cost something too."), (pd - single[best] + c, "Work out both profits again."), (max(pd - single[best] - c, 1), "Work out both profits again.")],
                    f"One price: {usd(W[best])}, {best + 1} sold, profit {usd(single[best])}. A price for each: {n} sold, profit {usd(pd)}. The rise is {usd(pd - single[best])}.", stim, est=120)
    return pick(rng, "The seller charges one price, the one that earns the most. How large is the deadweight loss?", lost, usd,
                [(cs1, "That is the consumer surplus of those who buy."), (single[best], "That is the seller's profit. It is gained by someone, so it is not lost."), (sum(W[best + 1:n]), "Subtract what it would cost to serve those buyers."), (pd, "That is all the surplus the market could give. Only a part of it is lost."), (lost + cs1, "The consumer surplus of those who buy is not lost."),
                 (W[best + 1] - c, "That counts one buyer. Others would also pay more than the cost.") if n - best - 1 > 1 else (lost * 2, "Add up the gap between what each unserved buyer would pay and the cost."), (max(lost - c, 1), "Add up the gap between what each unserved buyer would pay and the cost.")],
                f"The best single price is {usd(W[best])}, and {best + 1} are sold. " + (f"Buyer {n}" if n - best - 1 == 1 else f"Buyers {best + 2} {'and' if n - best == 3 else 'to'} {n}") + f" would pay more than ${c} and {'gets' if n - best - 1 == 1 else 'get'} none: " + " + ".join(f"({w} − {c})" for w in W[best + 1:n]) + f" = {usd(lost)}.", stim, est=120)


_RIVALS = [("Alto", "Boro", "gas stations on an island"), ("Mora", "Pike", "cement makers in a valley"), ("Onda", "Tarn", "ferry lines on one lake"), ("Kell", "Vane", "quarries in one region")]


def cheating(rng, d):
    """4.5: two firms that agree to keep the price high, and the gain from breaking the agreement."""
    a, b, what = rng.choice(_RIVALS)
    good, low = rng.sample(range(40, 100, 5), 1)[0], rng.choice([20, 25, 30, 35])
    tempt, sucker = good + rng.choice([10, 15, 20, 25, 30]), low - rng.choice([5, 10, 15])
    if not good > low + 5 or tempt + sucker >= 2 * good or sucker < 5:
        raise Degenerate
    cell = lambda x, y: f"${x}, ${y}"
    stim = table(f"Monthly profit in thousands of dollars: {a}'s, then {b}'s", ["", f"{b}: Keep", f"{b}: Drop"], [[f"{a}: Keep", cell(good, good), cell(sucker, tempt)], [f"{a}: Drop", cell(tempt, sucker), cell(low, low)]])
    told = f"{a} and {b} are the only two {what}. Each can keep its price high (“Keep”) or cut it (“Drop”). "
    k = lambda v: f"${num(v * 1000)}"
    if d == "easy":
        return pick(rng, f"{told}They have agreed that both will keep the price high. How much more would {a} earn each month by secretly cutting its price, if {b} keeps its word?", tempt - good, k,
                    [(tempt, f"That is {a}'s whole profit when it cheats. Subtract what it earns by keeping the agreement."), (good - low, "That is what each loses when both cut the price."), (good, "That is what it earns by keeping the agreement."), (good - sucker, f"That is what {b} would lose."), (tempt - low, f"That compares cheating with both cutting the price. {b} still keeps its price high."),
                     (tempt - sucker, "That is the gap between the two firms' profits when one cheats."), (low - sucker, f"That is what {a} would gain from cutting its price if {b} cut too."), ((tempt - good) * 2, f"Compare ${tempt} with ${good}."), ((tempt - good) / 2, f"Compare ${tempt} with ${good}.")],
                    f"While {b} keeps its price high, {a} earns ${tempt},000 by cutting and ${good},000 by keeping: {tempt} − {good} = {tempt - good}, or {k(tempt - good)}.", stim)
    if d == "medium":
        say = lambda p, q, x, y: f"{a}: {p}; {b}: {q}, for " + (f"{k(x)} each" if x == y else f"{k(x)} and {k(y)}")
        return ask(rng, f"{told}They cannot make an agreement that anyone would enforce, and each chooses without knowing the other's choice. What is the likely outcome?", say("Drop", "Drop", low, low),
                   [(say("Keep", "Keep", good, good), f"That is the best result for the two together. But whatever {b} does, {a} earns more by cutting its price, and the same is true of {b}."), (say("Drop", "Keep", tempt, sucker), f"{b} would earn {k(low)} by cutting its price as well, more than {k(sucker)}."),
                    (say("Keep", "Drop", sucker, tempt), f"{a} would earn {k(low)} by cutting its price as well, more than {k(sucker)}."), (say("Drop", "Drop", good, good), f"Both do cut the price, but in that cell each earns only {k(low)}.")],
                   f"“Drop” is the dominant strategy of each firm: ${tempt} against ${good} if the other keeps its price high, and ${low} against ${sucker} if the other cuts. Both end up with {k(low)}, though each would earn {k(good)} if both held their prices.", stim, est=110)
    need = max(tempt - good, low - sucker)
    small = min(tempt - good, low - sucker)
    if need == small:
        raise Degenerate
    return pick(rng, f"{told}A trade group plans to fine any firm that cuts its price. The fine must be larger than what amount to make “Keep” {a}'s dominant strategy?", need, k,
                [(small, f"That is enough only when {b} chooses “{'Drop' if tempt - good > low - sucker else 'Keep'}.” A dominant strategy is better in both cases."), ((tempt - good) + (low - sucker), "The two gains never happen together. The fine has to outweigh the larger one."), (tempt, f"The fine has to cancel the gain from cutting the price, not the whole profit."), (good - low, "That compares the two outcomes in which the firms do the same. Hold the rival's choice fixed."),
                 (tempt - low, f"That compares two different choices by {b}. Hold {b}'s choice fixed."), (abs((tempt - good) - (low - sucker)), "That is the difference between the two gains."), (good - sucker, f"That is what {a} loses when {b} cheats."), (need * 2, "Compare the two rows in each column."), (need / 2, "Compare the two rows in each column.")],
                f"If {b} keeps its price high, cutting gains {a} {tempt} − {good} = {tempt - good}. If {b} cuts, it gains {low} − {sucker} = {low - sucker}. The fine must outweigh both, so it must be more than ${need},000.", stim, est=120)


# ==================================================================== Unit 5

_LABOR = {("D", 1): ["The price of what these workers make rises", "New tools raise the output of each worker", "Buyers want more of the product these workers make"],
          ("D", -1): ["The price of what these workers make falls", "Firms buy cheaper robots that do the same work", "Buyers turn away from the product these workers make"],
          ("S", 1): ["Many workers with this skill move into the area", "A free course trains many more people for the job", "Pay falls in another job open to the same workers"],
          ("S", -1): ["Many people in this job reach retirement age", "Pay rises in another job open to the same workers", "The state adds a costly license that new workers must have"]}
_TRADES = ["welders", "nurses", "bakers", "drivers", "painters", "weavers"]


def labor_market(rng, d):
    """5.2: a competitive labor market when demand or supply shifts."""
    t = rng.choice([10, 20, 50, 100, 200])
    who = rng.choice(_TRADES)
    k0, w0 = 3, rng.choice([14, 16, 18, 20])
    sl = 2
    line = lambda name, up, shift=0, **kw: (name, _clip(w0 + (-sl if up else sl) * (k0 + shift), (sl if up else -sl) / t, 6 * t, 8, 28), kw)
    move = lambda side, by: (k0 + by / 2, w0 + (sl if side == "D" else -sl) * by / 2)
    curve, sign = rng.choice([("D", 1), ("D", -1), ("S", 1), ("S", -1)])
    by = 2 * sign
    k1, w1 = move(curve, by)
    lines = [line("D1", False), line("D2", False, by, dashed=True), line("S", True)] if curve == "D" else [line("D", False), line("S1", True), line("S2", True, by, dashed=True)]
    if d == "hard":
        other = -2 if rng.random() < 0.5 else 2
        ds, ss = rng.choice([(by, other), (other, by)])
        lines = [line("D1", False), line("D2", False, ds, dashed=True), line("S1", True), line("S2", True, ss, dashed=True)]
        k1, w1 = k0 + (ds + ss) / 2, w0 + sl * (ds - ss) / 2
    stim = graph(f"The labor market for {who} in one region", "Workers", "Wage ($ per hour)", 6 * t, 28, lines, x_step=t, y_step=2, y_min=8)
    q0, q1 = k0 * t, int(k1 * t)
    say = lambda w, q: ("The wage stays at " + usd(w0) if w == w0 else f"The wage {'rises' if w > w0 else 'falls'} from {usd(w0)} to {usd(w)}") + (f", and employment stays at {num(q0)}" if q == q0 else f", and employment {'rises' if q > q0 else 'falls'} from {num(q0)} to {num(q)}")
    name = {"D": "demand for", "S": "supply of"}
    if d == "easy":
        flip = "S" if curve == "D" else "D"
        kf, wf = move(flip, by)
        return ask(rng, f"The {name[curve]} labor shifts from {curve}1 to {curve}2. What happens to the wage and to the number of {who} employed?", say(w1, q1),
                   [(say(2 * w0 - w1, q1), "Read the wage where the new curve crosses the one that did not move."), (say(w1, 2 * q0 - q1), "Read the number of workers straight down from the new crossing."), (say(w0, q0 + by * t), f"That holds the wage at {usd(w0)}. There the two sides no longer match, so the wage moves."),
                    (say(2 * w0 - w1, 2 * q0 - q1), f"That is a shift the other way. {curve}2 lies to the {'right' if sign > 0 else 'left'} of {curve}1.")],
                   f"The curves first cross at {usd(w0)} and {num(q0)} workers, and after the shift at {usd(w1)} and {num(q1)}.", stim)
    if d == "medium":
        right = rng.choice(_LABOR[(curve, sign)])
        wrong = [(rng.choice(v), f"That would shift the {'demand for' if key[0] == 'D' else 'supply of'} labor to the {'right' if key[1] > 0 else 'left'}.") for key, v in _LABOR.items() if key != (curve, sign)]
        wrong.append((f"The wage of {who} {'falls' if (curve == 'D') == (sign > 0) else 'rises'}", f"A change in the wage itself is a movement along the curve. It does not shift the {name[curve]} labor."))
        return ask(rng, f"Which event would cause the shift from {curve}1 to {curve}2?", right, wrong,
                   f"The {name[curve]} labor has shifted to the {'right' if sign > 0 else 'left'}: at every wage " + (f"firms want {'more' if sign > 0 else 'fewer'} {who}." if curve == "D" else f"{'more' if sign > 0 else 'fewer'} people offer to work as {who}."), stim)
    ev = lambda c, v: rng.choice(_LABOR[(c, 1 if v > 0 else -1)])
    one, two = ev("D", ds), ev("S", ss)
    lower = lambda x: x[0].lower() + x[1:]
    at = lambda x, y: (w0 + sl * (x - y) / 2, int((k0 + (x + y) / 2) * t))
    opts = [(say(*at(ds, 0)), "That is the effect of the demand shift alone."), (say(*at(0, ss)), "That is the effect of the supply shift alone."), (say(*at(-ds, ss)), "Check which way demand shifts."), (say(*at(ds, -ss)), "Check which way supply shifts.")]
    return ask(rng, f"Two things happen at once. {one}, and {lower(two)}. What happens to the wage and to employment?", say(w1, q1), opts,
               f"Demand shifts from D1 to D2 and supply from S1 to S2. D2 and S2 cross at {usd(w1)} and {num(q1)} workers. The two shifts push {'the wage the same way and employment opposite ways' if (ds > 0) != (ss > 0) else 'employment the same way and the wage opposite ways'}.", stim, est=110)


def _clip(at_zero, slope, x_max, y_lo, y_hi):
    """The part of a line that lies between y_lo and y_hi."""
    xs = [0.0, float(x_max), (y_lo - at_zero) / slope, (y_hi - at_zero) / slope]
    inside = sorted({round(x, 6) for x in xs if 0 <= x <= x_max and y_lo - 1e-9 <= at_zero + slope * x <= y_hi + 1e-9})
    return [(x, round(at_zero + slope * x, 6)) for x in (inside[0], inside[-1])]


def falling_price(rng, d):
    """5.1 and 5.3: marginal revenue product when the firm has power over the price of its product."""
    good = rng.choice(["surfboards", "guitars", "lamps", "tents", "rugs"])
    p0, step = rng.choice([40, 50, 60, 80]), rng.choice([1, 2, 3, 4])
    gain = [rng.randint(8, 12)]
    for _ in range(4):
        gain.append(gain[-1] - rng.randint(1, 2))
    if min(gain) < 2:
        raise Degenerate
    Q = [sum(gain[:i + 1]) for i in range(5)]
    P = [p0 - step * i for i in range(5)]
    TR = [p * q for p, q in zip(P, Q)]
    mrp = [TR[0]] + [b - a for a, b in zip(TR, TR[1:])]
    if any(m <= 0 for m in mrp) or any(a <= b for a, b in zip(mrp, mrp[1:])):
        raise Degenerate
    stim = table(f"A firm that must lower its price to sell more {good}. Output and price for each day", ["Workers", "Output", "Price"], [[i + 1, q, f"${p}"] for i, (q, p) in enumerate(zip(Q, P))])
    n = rng.randint(2, 5)
    if d == "easy":
        return pick(rng, f"How much total revenue does the firm take in with {n} workers?", TR[n - 1], usd,
                    [(TR[n - 2], f"That is the revenue with {n - 1} worker{'' if n == 2 else 's'}."), (mrp[n - 1], f"That is what worker {n} adds to revenue."), (P[0] * Q[n - 1], f"With {n} workers the price is ${P[n - 1]}, for every unit."), (P[n - 1] * gain[n - 1], f"That counts only the units that worker {n} adds."),
                     (TR[n] if n < 5 else TR[n - 1] + P[4] * 2, f"That is the revenue with {n + 1} workers." if n < 5 else f"Multiply {Q[4]} by ${P[4]}."), (sum(p * g for p, g in zip(P[:n], gain[:n])), "All the units of a day sell at the same price."), (TR[n - 1] + P[n - 1] * 5, f"Multiply {Q[n - 1]} by ${P[n - 1]}.")],
                    f"{Q[n - 1]} × ${P[n - 1]} = {usd(TR[n - 1])}.", stim)
    if d == "medium":
        return pick(rng, f"What is the marginal revenue product of worker {n}?", mrp[n - 1], usd,
                    [(gain[n - 1] * P[n - 1], f"That is the added output times the price. To sell it the firm also lowered the price of the first {Q[n - 2]} units."), (gain[n - 1] * P[n - 2], f"That uses the old price. With {n} workers every unit sells for ${P[n - 1]}."), (TR[n - 1], f"That is the total revenue with {n} workers."), (mrp[n - 2], f"That is the marginal revenue product of worker {n - 1}."),
                     (mrp[n] if n < 5 else mrp[n - 1] - 2 * step, f"That is the marginal revenue product of worker {n + 1}." if n < 5 else "Take the change in total revenue."), (TR[n - 1] / n, "That is revenue for each worker, an average."), (max(mrp[n - 1] - gain[n - 1] * step, 1), "Take the change in total revenue from one row to the next."), (max(mrp[n - 1] - 2 * gain[n - 1] * step, 2), "Take the change in total revenue from one row to the next.")],
                    f"Revenue goes from {Q[n - 2]} × ${P[n - 2]} = {usd(TR[n - 2])} to {Q[n - 1]} × ${P[n - 1]} = {usd(TR[n - 1])}: {usd(mrp[n - 1])} more.", stim)
    k = rng.randint(2, 4)
    if mrp[k - 1] - mrp[k] < 6:
        raise Degenerate
    wage = rng.randint(mrp[k] + 2, mrp[k - 1] - 2)
    simple = sum(g * p >= wage for g, p in zip(gain, P))    # what marginal product times price would suggest
    if simple == k:
        raise Degenerate("the trap must show")
    note = lambda j: (f"Worker {j + 1} would add {usd(mrp[j])} to revenue, more than the wage." if j < k else f"Worker {j} adds only {usd(mrp[j - 1])} to revenue, less than the wage." +
                      (" Marginal product times price leaves out the lower price on the other units." if j == simple else "")) if j else f"Worker 1 would add {usd(mrp[0])}, more than the wage."
    return pick(rng, f"The firm hires in a competitive labor market at ${wage} a day. How many workers should it hire?", k, num, [(j, note(j)) for j in dict.fromkeys([simple, k - 1, k + 1, 5, 1, 0, 2, 3, 4]) if j != k],
                "Revenue is " + ", ".join(usd(t) for t in TR) + f". Worker {k} adds {usd(mrp[k - 1])}, more than ${wage}, and worker {k + 1} would add only {usd(mrp[k])}.", stim, est=120)


def input_mix(rng, d):
    """5.3: five ways to make the same output, and the cheapest at given input prices."""
    thing = rng.choice(["100 crates an hour", "50 doors a day", "200 meals a day", "80 lamps a day"])
    L = [rng.randint(2, 4)]
    K = [rng.randint(12, 16)]
    for drop in (rng.randint(4, 5), rng.randint(2, 3), rng.randint(1, 2), 1):
        L.append(L[-1] + rng.randint(2, 4))
        K.append(K[-1] - drop)
    if K[-1] < 1:
        raise Degenerate
    names = list("ABCDE")
    w, r = rng.choice([10, 15, 20, 25]), rng.choice([10, 20, 30, 40, 50])
    cost = lambda w, r: [l * w + k * r for l, k in zip(L, K)]
    C = cost(w, r)
    best = min(range(5), key=lambda i: C[i])
    if sorted(C)[0] == sorted(C)[1]:
        raise Degenerate
    stim = table(f"Five ways to make {thing}", ["Plan", "Workers", "Machines"], [[n, l, k] for n, l, k in zip(names, L, K)])
    told = f"A worker costs ${w} an hour and a machine ${r}. "
    if d == "easy":
        i = rng.randrange(5)
        j = (i + rng.choice([1, 4])) % 5
        return pick(rng, f"{told}What does plan {names[i]} cost for each hour?", C[i], usd,
                    [(L[i] * r + K[i] * w, "That gives the workers the price of machines and the machines the wage."), (L[i] * w, "That leaves out the machines."), (K[i] * r, "That leaves out the workers."), (C[j], f"That is plan {names[j]}."), ((L[i] + K[i]) * (w + r), "Multiply each input by its own price, and then add."), (C[i] + 10, "Add the two products again."), (C[i] - 10, "Add the two products again.")],
                    f"{L[i]} × ${w} + {K[i]} × ${r} = {usd(C[i])}.", stim)
    note = lambda costs, w, r: (lambda i: f"It costs {L[i]} × ${w} + {K[i]} × ${r} = {usd(costs[i])}." + (" It has the fewest units of input, but what counts is what they cost." if L[i] + K[i] == min(a + b for a, b in zip(L, K)) else ""))
    if d == "medium":
        f = note(C, w, r)
        return ask(rng, f"{told}Which plan costs the least?", f"Plan {names[best]}", [(f"Plan {names[i]}", f(i)) for i in range(5) if i != best],
                   "The costs are " + ", ".join(f"{n} {usd(c)}" for n, c in zip(names, C)) + ".", stim)
    up_w = rng.random() < 0.5
    w2, r2 = (w * rng.choice([2, 3]), r) if up_w else (w, r * rng.choice([2, 3]))
    C2 = cost(w2, r2)
    new = min(range(5), key=lambda i: C2[i])
    if sorted(C2)[0] == sorted(C2)[1] or new == best:
        raise Degenerate
    f = note(C2, w2, r2)
    return ask(rng, f"{told}Then the {'wage rises to $' + str(w2) if up_w else 'cost of a machine rises to $' + str(r2)}, with the other price unchanged. Which plan costs the least now?", f"Plan {names[new]}",
               [(f"Plan {names[i]}", ("That was the cheapest before. " if i == best else "") + f(i)) for i in range(5) if i != new],
               "The costs are now " + ", ".join(f"{n} {usd(c)}" for n, c in zip(names, C2)) + f". When {'labor' if up_w else 'the machine'} costs more, the firm uses less of it and more of the other input.", stim, est=120)


def one_employer(rng, d):
    """5.4: a monopsony's wage schedule, marginal factor cost and hiring."""
    w1, dw = rng.randint(8, 14), rng.choice([1, 2, 3])
    W = [w1 + i * dw for i in range(6)]
    bill = [w * (i + 1) for i, w in enumerate(W)]
    mfc = [bill[0]] + [b - a for a, b in zip(bill, bill[1:])]
    k = rng.randint(2, 4)                                   # hires this many
    m0 = mfc[k - 1] + rng.randint(1, 2 * dw - 1)            # MRP at k lies between MFC at k and at k + 1
    fall = rng.choice([1, 2, 3, 4])
    M = [m0 + (k - 1 - i) * fall for i in range(6)]
    if M[k] >= mfc[k] or M[5] <= 0 or any(m == c for m, c in zip(M, mfc)):
        raise Degenerate
    comp = sum(m >= w for m, w in zip(M, W))                # what a competitive market would employ
    stim = table("One firm is the only employer in a town. To hire this many workers it must pay all of them the wage shown. Dollars per hour", ["Workers", "Wage", "MRP"], [[i + 1, f"${w}", f"${m}"] for i, (w, m) in enumerate(zip(W, M))])
    told = "MRP is the marginal revenue product of the last worker. "
    if d == "easy":
        n = rng.randint(2, 6)
        return pick(rng, f"What is the marginal factor cost of worker {n}?", mfc[n - 1], usd,
                    [(W[n - 1], f"That is the wage. The other {n - 1} must be paid more as well."), (bill[n - 1], f"That is the wage bill for {n} workers. Take the change from {n - 1}."), (M[n - 1], "That is what the worker brings in, not what the worker costs."), (W[n - 1] + dw, f"The raise of ${dw} goes to each of the first {n - 1} workers, not to one."), (mfc[n - 2], f"That is the marginal factor cost of worker {n - 1}."),
                     (bill[n - 2], f"That is the wage bill for {n - 1} workers."), (W[n - 1] - W[n - 2], "That is only the rise in the wage of one worker.")],
                    f"The wage bill goes from {n - 1} × ${W[n - 2]} = ${bill[n - 2]} to {n} × ${W[n - 1]} = ${bill[n - 1]}: ${mfc[n - 1]} more.", stim)
    say = lambda n, w: f"{n} worker{'' if n == 1 else 's'} at ${w} an hour"
    if d == "medium":
        if comp == k or comp > 6:
            raise Degenerate
        return ask(rng, f"{told}How many workers does the firm hire to earn the most profit, and what does it pay them?", say(k, W[k - 1]),
                   [(say(comp, W[comp - 1]), f"That goes on until the wage passes MRP. But worker {k + 1} adds ${mfc[k]} to the wage bill, more than the ${M[k]} the worker brings in."), (say(k, M[k - 1]), f"The number is right. {k} workers will come for ${W[k - 1]}, so the firm does not pay them their MRP."),
                    (say(k, mfc[k - 1]), f"The number is right. ${mfc[k - 1]} is what the last worker adds to the wage bill, not the wage."), (say(k - 1, W[k - 2]), f"Worker {k} brings in ${M[k - 1]} and adds only ${mfc[k - 1]} to the wage bill.")],
                   f"Worker {k} adds {k} × ${W[k - 1]} − {k - 1} × ${W[k - 2]} = ${mfc[k - 1]} to the wage bill and brings in ${M[k - 1]}. Worker {k + 1} would add ${mfc[k]} and bring in ${M[k]}. So the firm hires {k} and pays the wage that brings in {k}.", stim, est=120)
    m = rng.choice([v for v in (k + 1, k + 2) if v <= comp] or [0])
    if not m or m > 6:
        raise Degenerate
    floor = W[m - 1]
    hire = sum(v >= floor for v in M[:m])                   # at the floor m workers come forward
    if hire <= k or m < 6 and hire < m and W[hire - 1] > floor:
        raise Degenerate
    more = lambda n: f"{n} worker{'' if n == 1 else 's'}, {'more than' if n > k else 'fewer than' if n < k else 'the same as'} before"
    top = lambda n: f"Worker {n} would bring in less than the ${floor} wage." if n <= 6 and M[n - 1] < floor else f"At ${floor} only {m} workers come forward."
    cands = [(k, more(k), f"With the wage fixed at ${floor}, worker {k + 1} adds just ${floor} to the wage bill and brings in ${M[k]}."), (k - 1, more(k - 1), "In a competitive market a higher wage would cut jobs. Here it also removes the reason to hold hiring down."),
             (hire + 1, more(hire + 1), top(hire + 1)), (k - 2, more(k - 2), "In a competitive market a higher wage would cut jobs. Here it also removes the reason to hold hiring down."), (hire + 2, more(hire + 2), top(hire + 2)), (hire - 1, more(hire - 1), f"Worker {hire} still brings in ${M[hire - 1]}, at least as much as the wage of ${floor}.")]
    picks = spread(rng, hire, more(hire), [c for c in cands if 1 <= c[0] <= 7])
    return ask(rng, f"{told}The firm hires {k} at ${W[k - 1]}. Then a law sets a minimum wage of ${floor}. How many workers does it hire now?", more(hire), picks,
               f"Up to {m} workers will come for ${floor}, so each one hired adds ${floor} to the wage bill. Worker {hire} brings in ${M[hire - 1]}, at least that much." + (f" Worker {hire + 1} would bring in only ${M[hire]}." if hire < 6 and M[hire] < floor else ""), stim, est=120)


# ==================================================================== Unit 6

def last_unit(rng, d):
    """6.1: the efficient quantity from marginal benefit and marginal cost, and what a wrong quantity loses."""
    good = rng.choice(["park benches", "bike racks", "bridges", "wells", "street trees", "ferries"])
    b0, c0, sb, sc = rng.randint(30, 60), rng.randint(4, 12), rng.randint(3, 8), rng.randint(2, 6)
    B, C = [b0 - i * sb for i in range(7)], [c0 + i * sc for i in range(7)]
    if B[6] <= 0 or any(b == c for b, c in zip(B, C)):
        raise Degenerate
    q = sum(b > c for b, c in zip(B, C))
    if not 2 <= q <= 5:
        raise Degenerate
    if d != "hard":
        stim = table(f"Benefit and cost to society of each unit: {good}, in thousands of dollars", ["Unit", "Benefit", "Cost"], list(zip(range(1, 8), B, C)))
    if d == "easy":
        f = lambda j: (f"Unit {j + 1} is worth {B[j]} and costs {C[j]}, so making it adds to total surplus." if j < q else f"Unit {j} is worth only {B[j - 1]} and costs {C[j - 1]}.")
        return pick(rng, "How many units should be made to give the largest total surplus?", q, num, [(j, f(j)) for j in (q + 1, q - 1, 7, q + 2, q - 2, 0) if 0 <= j <= 7 and j != q],
                    f"Every unit up to {q} is worth more than it costs. Unit {q + 1} would cost {C[q]} and is worth {B[q]}.", stim)
    k = lambda v: f"${num(v * 1000)}"
    if d == "medium":
        made = rng.choice([j for j in range(max(0, q - 2), min(7, q + 2) + 1) if abs(j - q) >= 1])
        lost = sum(B[i] - C[i] for i in range(made, q)) if made < q else sum(C[i] - B[i] for i in range(q, made))
        last = min(made, q)
        return pick(rng, f"In fact {made} are made. How much total surplus is lost, compared with the efficient quantity?", lost, k,
                    [(abs(B[last] - C[last]) if abs(made - q) > 1 else lost * 2, f"That is the loss on one unit. There are {abs(made - q)} to count." if abs(made - q) > 1 else "Count each unit once."), (sum(B[min(made, q):max(made, q)]), "That is the benefit of those units. Set their cost against it."), (sum(C[min(made, q):max(made, q)]), "That is the cost of those units. Set their benefit against it."),
                     (sum(B[:q]) - sum(C[:q]), "That is the largest total surplus the market can give, not the part that is lost."), (abs(sum(B[:made]) - sum(C[:made])), "That is the total surplus that is left."), (lost + 5, "Add up the gap between benefit and cost for each unit again."), (max(lost - 5, 1), "Add up the gap between benefit and cost for each unit again.")],
                    f"The efficient quantity is {q}. " + (f"Units {made + 1} {'and' if q - made == 2 else 'to'} {q}" if q - made > 1 else f"Unit {q}" if made < q else f"Units {q + 1} {'and' if made - q == 2 else 'to'} {made}" if made - q > 1 else f"Unit {made}") + (" would be worth more than " + ("they cost" if q - made > 1 else "it costs") if made < q else " cost" + ("" if made - q > 1 else "s") + " more than " + ("they are" if made - q > 1 else "it is") + " worth") + ": " +
                    " + ".join(f"({max(B[i], C[i])} − {min(B[i], C[i])})" for i in range(min(made, q), max(made, q))) + f" = {lost}, or {k(lost)}.", stim)
    e = rng.randint(3, 14)
    qs = sum(b > c + e for b, c in zip(B, C))
    if qs == q or qs < 1 or any(b == c + e for b, c in zip(B, C)):
        raise Degenerate
    stim = table("A market in which each unit made also does harm to people outside it. Dollars", ["Unit", "To buyer", "To seller"], list(zip(range(1, 8), [f"${b}" for b in B], [f"${c}" for c in C])))
    say = lambda x, y: f"The market makes {x}, and {y} would be best for society"
    lost = sum(C[i] + e - B[i] for i in range(qs, q))
    return ask(rng, f"“To buyer” is what the unit is worth to its buyer and “To seller” what it costs its seller. Each unit also does ${e} of harm to others. Which statement is correct?", say(q, qs),
               [(say(qs, q), "The market takes no account of the harm, so it makes the larger number."), (say(q, q), f"Unit {q} is worth ${B[q - 1]} and costs ${C[q - 1]} + ${e} once the harm is counted."), (say(qs, qs), f"Buyers and sellers do not count the harm. Unit {qs + 1} is worth ${B[qs]} to its buyer and costs its seller only ${C[qs]}."),
                (say(q, 0), f"The harm is a cost to weigh, not a reason to stop. Unit 1 is worth ${B[0]} and costs society ${C[0] + e}.")],
               f"The market goes on while a unit is worth more to its buyer than it costs its seller: {q}. For society each unit costs ${e} more, and then only the first {qs} {'is' if qs == 1 else 'are'} worth making.", stim, est=110)


_NOISE = [("Noise", "a carpenter's saw", "a violin teacher next door", "the carpenter", "the teacher", "sound panels"), ("Smoke", "a bakery's oven", "a yoga studio upstairs", "the bakery", "the studio", "a better chimney"),
          ("Noise", "a dog kennel", "an inn across the road", "the kennel", "the inn", "a sound wall"), ("Dirty water", "a car wash", "a plant nursery downhill", "the car wash", "the nursery", "a drain filter")]


def bargain(rng, d):
    """6.2: two neighbors, one external cost, clear property rights and free bargaining."""
    what, src, victim, A, B, fix = rng.choice(_NOISE)
    it = what.lower()
    harm, cost = rng.randint(4, 20) * 100, rng.randint(4, 20) * 100
    if abs(harm - cost) < 300:
        raise Degenerate
    solve = harm > cost
    cap = lambda s: s[0].upper() + s[1:]
    told = f"{what} from {src} costs {victim} {usd(harm)} a month. {cap(A)} could end it with {fix}, at {usd(cost)} a month. "
    lo, hi = sorted([harm, cost])
    if d == "easy":
        return ask(rng, told + "Which outcome is efficient?", f"{cap(fix)} should be used, saving {usd(harm - cost)}" if solve else f"The {it} should go on, saving {usd(cost - harm)}",
                   [(f"{cap(fix)} should be used, saving {usd(harm)}" if solve else f"The {it} should go on, saving {usd(cost)}", f"Set the harm against the cost of ending it: {usd(harm)} and {usd(cost)}."),
                    (f"The {it} should go on, saving {usd(cost)}" if solve else f"{cap(fix)} should be used, saving {usd(harm)}", f"The harm, {usd(harm)}, is {'more' if solve else 'less'} than the cost of ending it, {usd(cost)}."),
                    (f"{cap(A)} should close", f"The harm is {usd(harm)} a month. The efficient answer compares it with the cheapest way to end it, not with blame."),
                    (f"{cap(A)} and {B} should each pay {usd(cost / 2)} for {fix}" if not solve else f"{cap(B)} should move, since {fix} cost{'' if fix.endswith('panels') else 's'} money", f"Who pays does not decide it. Ending the {it} costs {usd(cost)} and saves {usd(harm)}." if not solve else f"Ending the {it} costs {usd(cost)}, less than the {usd(harm)} it saves.")],
                   f"Ending the {it} costs {usd(cost)} a month and saves {usd(harm)}. " + ("It is worth doing." if solve else "It is not worth doing."), est=80)
    if d == "medium":
        right_of_A = rng.random() < 0.5
        law = f"By law {A} may go on as it is" if right_of_A else f"By law {B} has a right to be free of the {it}"
        if right_of_A and solve:
            payer, taker, end = B, A, f"{A} puts in {fix}"
        elif not right_of_A and not solve:
            payer, taker, end = A, B, f"the {it} goes on"
        else:
            raise Degenerate("no payment is needed")
        say = lambda who, whom, v, e: f"{cap(who)} pays {whom} about {usd(v)}, and {e}"
        mid = (lo + hi) / 2
        other_end = f"the {it} goes on" if solve else f"{A} puts in {fix}"
        return ask(rng, told + f"{law}, and the two can bargain at no cost. Which deal would both accept?", say(payer, taker, mid, end),
                   [(say(payer, taker, hi + (hi - lo) / 2, end), f"{cap(payer)} would rather {'bear the harm' if right_of_A else f'pay for {fix}'}, which costs {usd(hi)}."), (say(payer, taker, lo / 2, end), f"{cap(taker)} would turn that down: it is less than the {usd(lo)} {'the change costs' if right_of_A else 'of harm'}."),
                    (say(taker, payer, mid, end), f"{cap(taker)} has the law on its side and has no reason to pay."), (say(payer, taker, mid, other_end), f"That leaves the costlier of the two outcomes in place, and {payer} gets nothing for the money.")],
                   f"The law favors {taker}, so {payer} must pay. The deal is worth up to {usd(hi)} to {payer}, and {taker} needs at least {usd(lo)}. Any payment between the two leaves both better off.", est=110)
    say = lambda x, y: f"{x} under either law, but {y}"
    out = f"{cap(fix)} {'are' if fix.endswith('panels') else 'is'} used" if solve else f"The {it} goes on"
    nout = f"The {it} goes on" if solve else f"{cap(fix)} {'are' if fix.endswith('panels') else 'is'} used"
    diff = "which law holds decides who has to pay"
    return ask(rng, told + f"The law may let {A} go on, or it may give {B} the right to be free of the {it}. If bargaining costs nothing, how do the two laws compare?", say(out, diff),
               [(say(nout, diff), f"The harm is {usd(harm)} and the cost of ending it {usd(cost)}. The two will not settle on the outcome that costs more."), (f"The {it} goes on under the first law and ends under the second", "That would be so if they could not bargain. With free bargaining the one who gains more can pay the other."),
                (f"{out} under either law, and no money changes hands", "The one without the law on its side has to pay whenever it wants something that the law does not give."), (f"The {it} ends only if {B} has the right, and {A} then pays a tax", "No tax is involved. Clear rights let the two settle it between themselves.")],
               f"The cheaper outcome costs {usd(lo)} and the other {usd(hi)}. Whoever has the right, both can gain by moving to the cheaper outcome and sharing the {usd(hi - lo)} saved. The law decides only who must pay.", est=120)


def one_supplier(rng, d):
    """6.4: a natural monopoly under price rules, with its demand and average total cost in a table."""
    qc, sl, qf = rng.choice([(4, 2, 3), (4, 4, 3), (6, 3, 4), (6, 3, 5), (8, 2, 5), (8, 2, 6), (8, 2, 7), (8, 1, 6), (8, 3, 6)])     # so that the losses print exactly
    c, t = rng.randint(2, 9), rng.choice([10, 100, 1000])
    Q = list(range(1, qc + 1 + (c > sl)))
    P = [c + sl * (qc - q) for q in Q]                      # price equals marginal cost at qc homes
    F_ = (P[qf - 1] - c) * qf                               # and average total cost at qf
    atc = [c + F_ / q for q in Q]
    profit = [(p - c) * q - F_ for p, q in zip(P, Q)]
    qm = max(Q, key=lambda q: profit[q - 1])
    assert sorted(profit)[-1] > sorted(profit)[-2] and profit[qm - 1] > 0 and qm != qf
    u = f" (in {'tens' if t == 10 else 'hundreds' if t == 100 else 'thousands'})"
    stim = table(f"One firm supplies all of a town's water. Homes served{u}, the price at which that many buy, and average total cost, to the cent. Marginal cost is ${c} at every quantity", ["Homes", "Price", "ATC"], [[q, f"${p}", usd(v)] for q, p, v in zip(Q, P, atc)])
    at = lambda q: f"${P[q - 1]}, with {num(q * t)} homes served"
    if d == "easy":
        return ask(rng, "A regulator sets the lowest price at which the firm still breaks even. What are the price and the number of homes served?", at(qf),
                   [(at(qc), f"That price equals marginal cost. ATC there is {usd(atc[qc - 1])}, so the firm would lose money."), (at(qm), "That is what the firm would choose without regulation: it earns the most there."), (at(qc - qf), f"The firm breaks even there too, but it also does at ${P[qf - 1]}, with more homes served."),
                    (f"${P[qf - 1]}, with {num(qc * t)} homes served", f"At ${P[qf - 1]} only {num(qf * t)} homes buy.")],
                   f"The firm breaks even where price equals ATC: at ${P[qc - qf - 1]} and at ${P[qf - 1]}. The lower one is ${P[qf - 1]}, with {num(qf * t)} homes. There price is still above marginal cost, so output is short of the efficient quantity.", stim)
    if d == "medium":
        return ask(rng, "Which price and output give the largest total surplus in this market?", at(qc),
                   [(at(qf), f"There the firm breaks even, but the next homes would pay more than the ${c} it costs to serve them."), (at(qm), "There the firm earns the most, by holding output down."), (f"${P[qm - 1]}, with {num(qc * t)} homes served", f"At ${P[qm - 1]} only {num(qm * t)} homes buy."), (f"${c}, with {num(qm * t)} homes served", f"At ${c} there are {num(qc * t)} homes that want the service, and each is worth serving.")],
                   f"Total surplus is largest where price equals marginal cost, ${c}: every home that would pay at least what it costs to serve is served. ATC there is {usd(atc[qc - 1])}, so the firm would need help to cover its fixed cost.", stim)
    subs = F_ * t
    return pick(rng, f"The town orders the efficient price, equal to marginal cost, and gives the firm a lump sum so that it breaks even. How large must the lump sum be?", subs, usd,
                [((atc[qc - 1] - c), f"That is the loss on each home. Multiply it by the {num(qc * t)} homes served."), (atc[qc - 1] * qc * t, "That is the whole cost. Buyers pay part of it."), (profit[qm - 1] * t, "That is the profit the firm would earn without regulation."), (c * qc * t, "That is what buyers pay. The lump sum covers the rest."),
                 (subs * 2, f"The loss on each home is {usd(atc[qc - 1])} − ${c}. Multiply it by {num(qc * t)}."), (subs / 2, f"The loss on each home is {usd(atc[qc - 1])} − ${c}. Multiply it by {num(qc * t)}."), ((atc[qc - 1] - c) * qm * t, f"At ${c} the firm serves {num(qc * t)} homes, not {num(qm * t)}."), (subs + c * t * 5, f"Set the cost of serving {num(qc * t)} homes against what they pay.")],
                f"At ${c} it serves {num(qc * t)} homes, and ATC is {usd(atc[qc - 1])}. The loss is ({num(atc[qc - 1])} − {c}) × {num(qc * t)} = {usd(subs)}, the firm's fixed cost. A lump sum does not change marginal cost, so output stays efficient.", stim, est=120)


def three_taxes(rng, d):
    """6.5: average and marginal rates, and whether a tax is progressive, proportional or regressive."""
    base = rng.choice([20, 25, 40, 50])
    inc = [base, 2 * base, 4 * base]
    kinds = ["progressive", "regressive", "proportional"]
    def tax(kind):
        if kind == "proportional":
            r = rng.choice([5, 10, 15, 20])
            return [i * r / 100 for i in inc]
        r = sorted(rng.sample([4, 5, 6, 8, 10, 12, 15, 20, 25, 30], 3), reverse=kind == "regressive")
        return [i * x / 100 for i, x in zip(inc, r)]
    T = {}
    for k in kinds:                                         # whole thousands that rise with income
        T[k] = next((t for t in (tax(k) for _ in range(300)) if t[0] < t[1] < t[2] and all(v == int(v) for v in t)), None)
        if T[k] is None:
            raise Degenerate("taxes must rise with income, in whole thousands")
    labels = rng.sample("XYZ", 3)
    of = dict(zip(labels, rng.sample(kinds, 3)))
    names = sorted(labels)
    stim = table("Tax owed at three incomes under three plans, in thousands of dollars", ["Income", *(f"Plan {n}" for n in names)], [[num(i), *(num(T[of[n]][j]) for n in names)] for j, i in enumerate(inc)])
    rate = lambda n, j: T[of[n]][j] * 100 / inc[j]
    pc = lambda v: f"{num(v)}%"
    if d == "easy":
        n, j = rng.choice(names), rng.randrange(3)
        o = rng.choice([x for x in names if x != n])
        r = rate(n, j)
        return pick(rng, f"Under Plan {n}, what share of income does a person who earns {usd(inc[j] * 1000)} pay in tax?", r, pc,
                    [(T[of[n]][j], "That is the tax in thousands of dollars. Divide it by income."), (rate(n, (j + 1) % 3), f"That is the share at an income of {usd(inc[(j + 1) % 3] * 1000)}."), (rate(o, j), f"That is Plan {o}."), (rate(n, (j + 2) % 3), f"That is the share at an income of {usd(inc[(j + 2) % 3] * 1000)}."), (100 - r, "That is the share the person keeps."), (r * 2, f"Divide {num(T[of[n]][j])} by {inc[j]}."), (r / 2, f"Divide {num(T[of[n]][j])} by {inc[j]}.")],
                    f"{num(T[of[n]][j])} ÷ {inc[j]} = {pc(r)}.", stim)
    if d == "medium":
        want = rng.choice(["progressive", "regressive"])
        n = next(x for x in names if of[x] == want)
        rates = lambda x: ", ".join(pc(rate(x, j)) for j in range(3))
        move = {"progressive": "rises", "regressive": "falls"}[want]
        a, b = [x for x in names if x != n]
        return ask(rng, f"Which plan is {want}, and why?", f"Plan {n}, because the share of income paid {move} as income rises",
                   [(f"Plan {a}, because the share of income paid {move} as income rises", f"Under Plan {a} the shares are {rates(a)}: it is {of[a]}."), (f"Plan {b}, because the share of income paid {move} as income rises", f"Under Plan {b} the shares are {rates(b)}: it is {of[b]}."),
                    ("All three, because people with higher incomes pay more dollars", "Compare shares of income, not dollars. The dollars rise under all three plans."), (f"Plan {n}, because it raises the most dollars from the highest income", f"The plan is right. What makes it {want} is how the share changes with income: {rates(n)}.")],
                   f"Divide each tax by income. Under Plan {n} the shares are {rates(n)}, so the share {move} with income.", stim)
    n, j = rng.choice(names), rng.choice([0, 1])
    lo, hi = inc[j], inc[j + 1]
    m = (T[of[n]][j + 1] - T[of[n]][j]) * 100 / (hi - lo)
    if abs(m * 100 - round(m * 100)) > 1e-9 or of[n] == "proportional":
        raise Degenerate
    return pick(rng, f"Under Plan {n}, income rises from {usd(lo * 1000)} to {usd(hi * 1000)}. What part of the additional income goes to tax: the marginal tax rate over this range?", m, pc,
                [(rate(n, j + 1), "That is the average rate at the higher income. Use only the additional tax and the additional income."), (rate(n, j), "That is the average rate at the lower income."), (T[of[n]][j + 1] - T[of[n]][j], "That is the additional tax in thousands of dollars. Divide it by the additional income."), (round((T[of[n]][j + 1] - T[of[n]][j]) * 100 / hi, 2), "Divide by the additional income, not by the whole of it."),
                 (rate(n, j + 1) - rate(n, j) if rate(n, j + 1) > rate(n, j) else rate(n, j) - rate(n, j + 1), "That is the change in the average rate."), (m * 2, f"Divide the additional tax by {hi - lo}."), (m / 2, f"Divide the additional tax by {hi - lo}.")],
                f"Tax rises by {num(T[of[n]][j + 1])} − {num(T[of[n]][j])} = {num(T[of[n]][j + 1] - T[of[n]][j])} thousand and income by {hi - lo} thousand: {pc(m)}. The average rate at the higher income is {pc(rate(n, j + 1))}.", stim, est=110)


COURSE = {"apmicro": [
    ("mic_basics", one_choice, 3), ("mic_basics", how_much, 3), ("mic_basics", bowed_curve, 3), ("mic_basics", hours_each, 3),
    ("mic_elasticity", best_bundle, 3), ("mic_elasticity", price_points, 4), ("mic_elasticity", supply_response, 3), ("mic_elasticity", five_goods, 3),
    ("mic_markets", demand_sum, 2), ("mic_markets", supply_sum, 2), ("mic_markets", two_schedules, 4), ("mic_markets", subsidy_graph, 3),
    ("mic_costs", ledger, 3), ("mic_imperfect", each_buyer, 4), ("mic_imperfect", cheating, 4),
    ("mic_factors", labor_market, 4), ("mic_factors", falling_price, 3), ("mic_factors", input_mix, 3), ("mic_factors", one_employer, 3),
    ("mic_failure", last_unit, 4), ("mic_failure", bargain, 3), ("mic_policy", tariff_graph, 4), ("mic_policy", one_supplier, 4), ("mic_policy", three_taxes, 3),
]}

# One screen for each thing the lessons had not taught. A lesson shows five at most.
SCREENS = {
    "mic_basics": [
        ("Three kinds of economic system", "Every economy settles three questions: what to produce, how to produce it, and who gets it. Systems differ in who decides, and in what tells people what to do.",
         ["Command economy: a central authority decides, and orders move resources.", "Market economy: buyers and sellers decide, and prices move resources.", "Mixed economy: markets allocate most goods, and the government allocates some. Most real economies are mixed.",
          "A price set far from the cost of a good sends a false signal, and people act on it."]),
        ("Total or marginal?", "First ask whether the choice can be made one step at a time. If it can, go on while the next step adds more benefit than cost. If it is all or nothing, compare total benefit with total cost.",
         ["Net benefit = total benefit − total cost. The best choice makes it as large as possible.", "Total cost includes what you give up, not only what you pay.", "Money that is already spent and cannot be returned is a sunk cost. Leave it out.", "A fee that is the same at every quantity does not change the best quantity."]),
        ("When the table gives hours", "Some tables show output per hour, and others show the hours each unit takes. Read the caption first, because in one the larger number is better and in the other the smaller.",
         ["Hours per unit: the smaller number has the absolute advantage.", "Cost of one table in chairs = hours for a table ÷ hours for a chair.", "The producer with the lower cost makes the good. Both gain at any price between the two costs."]),
    ],
    "mic_markets": [
        ("Why demand slopes down, and what moves supply", "Two effects of a lower price raise the quantity demanded. The substitution effect: the good is now cheaper than others. The income effect: the same income buys more.",
         ["Market demand and market supply: add up the quantities of all buyers, or of all sellers, at each price.", "Supply shifts with input prices, technology, taxes on sellers, the number of sellers, expected prices and what else the producer could make.", "The good's own price moves the market along the curves. It shifts neither."]),
        ("A subsidy, step by step", "A subsidy to sellers adds to supply: the curve moves down by the amount of the subsidy. Read the new quantity where the lower curve meets demand.",
         ["Buyers pay the price at the new crossing. Sellers receive that price plus the subsidy.", "Cost to the government = subsidy × new quantity.", "In an efficient market it leads to too much output: deadweight loss = ½ × subsidy × rise in quantity.", "The steeper curve belongs to the side that gains more."]),
    ],
    "mic_elasticity": [
        ("Elasticity from two rows of a table", "Turn both changes into percents of the starting values, then divide: percent change in quantity ÷ percent change in price. The change in units ÷ the change in dollars is a slope, not an elasticity.",
         ["Price $20 to $22 is up 10%. Quantity 400 to 320 is down 20%. Elasticity: 20 ÷ 10 = 2, elastic.", "On a straight demand line elasticity changes: elastic at high prices, inelastic at low ones.", "Revenue rises with the price where demand is inelastic, and falls where it is elastic."]),
        ("Elasticity of supply", "Percent change in quantity supplied ÷ percent change in price. It is large when producers can make more quickly and cheaply.",
         ["Good alternatives for inputs and idle machines make supply more elastic.", "So does time: a grower can plant more trees in five years, not in five weeks.", "Perfectly inelastic: the quantity is fixed, so a change in demand moves only the price."]),
        ("Two more elasticities, and their signs", "Divide by whatever caused the change: income, or the price of the other good. Keep the sign.",
         ["Income elasticity: above 0, a normal good; below 0, an inferior good.", "Cross-price elasticity: above 0, substitutes; below 0, complements; 0, not related."]),
    ],
    "mic_costs": [
        ("From a ledger to economic profit", "Sort the year's figures into money paid out and money given up. Accounting profit subtracts only the first. Economic profit subtracts both.",
         ["Paid out: wages, rent, materials. Given up: pay from another job, interest on savings put into the firm.", "Economic profit above zero: this is the best use of the owner's time and money.", "Below zero: the next-best use would do better, even if the books show a profit."]),
    ],
    "mic_competition": [
        ("Three kinds of industry in the long run", "In the long run the price returns to the lowest average total cost. So ask what growth of the industry does to that cost.",
         ["Constant costs: the lowest ATC stays the same. The price returns to where it was, and long-run supply is flat.", "Increasing costs: growth bids up input prices. The long-run price is higher, and long-run supply slopes up.", "Decreasing costs: growth makes inputs cheaper. The long-run price is lower, and long-run supply slopes down."]),
    ],
    "mic_imperfect": [
        ("Agreements, and the reason to cheat", "Two firms could earn the most together by keeping the price high. Hold the rival's choice fixed and compare your two payoffs: if a price cut pays in both cases, it is dominant, and the agreement breaks.",
         ["Gain from cheating = payoff from cutting − payoff from keeping, while the rival keeps.", "To make “keep” dominant, a fine must be larger than the gain from cutting in both cases.", "Price and output end up between the competitive level and the monopoly level."]),
        ("One price, or a price for each buyer", "A seller with one price must lower it for everyone to sell one more, so it stops early. A seller that can charge each buyer the most he or she would pay sells to all who would pay at least marginal cost.",
         ["Consumer surplus falls to zero, and so does deadweight loss. Profit rises.", "It needs power over price, a way to tell buyers apart and no resale between them.", "With two groups, the one with less elastic demand pays more."]),
    ],
    "mic_factors": [
        ("What shifts the labor market", "Labor demand comes from firms, and labor supply from people. Decide which side an event touches, and then read the wage and employment from the new crossing.",
         ["Demand: the price of the product, output per worker, and the price of machines that replace workers or work with them.", "Supply: pay and conditions in other jobs, training, licenses, migration, age and the value people put on free time.", "The wage itself moves the market along the curves."]),
        ("The cheapest mix of inputs", "Several mixes can make the same output. Multiply each input by its price and add, or compare output per dollar for the last unit of each input.",
         ["Marginal product ÷ price should be equal for every input. If not, use more of the one that gives more per dollar.", "When one input gets dearer, the cheapest mix uses less of it and more of the other.", "A firm that is the only employer adds the raise it gives to all its workers: marginal factor cost is above the wage."]),
    ],
    "mic_failure": [
        ("Is the last unit worth it?", "Output is efficient when the last unit is worth to society exactly what it costs society. Too few or too many units both lose surplus: add up the gap between benefit and cost, unit by unit.",
         ["Market power: too little is made.", "A cost to outsiders: too much is made. A benefit to outsiders: too little.", "One side knows more than the other (asymmetric information): good trades are not made. Inspections, labels and warranties help."]),
        ("Property rights and bargaining", "External costs arise where no one has a right that must be paid for, or where making a deal costs too much. With clear rights and cheap bargaining, neighbors can reach the efficient outcome themselves.",
         ["Compare the harm with the cost of ending it. The cheaper of the two is the efficient outcome.", "The law decides who has to pay, not which outcome is efficient.", "With thousands of people involved, a tax or a rule usually works better than a deal."]),
        ("Where unequal incomes come from", "People earn what their labor, skills, land and capital bring in. They own different amounts of each.",
         ["Human capital: schooling and training raise pay.", "Inheritance: wealth brings income year after year.", "Discrimination, access to credit, bargaining power and the tax system matter as well."]),
    ],
    "mic_policy": [
        ("Reading a graph of trade", "Draw the world price across the graph. Home sellers supply up to S, buyers want as much as D, and trade fills the gap. A tariff raises the line.",
         ["World price below the home price: imports. Above it: exports.", "Tariff revenue = tariff × the units still imported.", "Deadweight loss: two triangles, one for the extra home output and one for the purchases given up.", "A quota with free licenses raises the price in the same way, but the license holders get the revenue."]),
        ("Two prices for a natural monopoly", "Average total cost falls over the whole market, so one firm is cheapest. The regulator has to choose between two prices.",
         ["P = MC: the efficient quantity, but the firm loses its fixed cost. A lump sum can cover the loss without changing output.", "P = ATC: the firm breaks even, and output is a little too small."]),
        ("Which kind of tax is it?", "Divide the tax by income at each level, and watch the share.",
         ["Share rises with income: progressive. Falls: regressive. Stays the same: proportional.", "Marginal rate = additional tax ÷ additional income. Average rate = total tax ÷ total income."]),
    ],
}
