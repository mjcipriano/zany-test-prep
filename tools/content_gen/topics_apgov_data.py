"""AP U.S. Government: questions on tables and graphs for topics that had none (v3.21).

Each family draws its data, works the answer out from what it drew, and asks a different thing at
each tier; see ``ap_data.py`` for the helpers and ``tools/tests/test_topics_apgov.py`` for a solver
that works from the printed question alone. All figures are invented and every table says so. Real
rules are the 435 seats of the House, a majority of 218, and the terms of the course description
(mandatory and discretionary spending, generational and life cycle effects, proportional and
winner-take-all systems).
"""
from __future__ import annotations

from . import figures as F
from .ap_core import Degenerate, dec, table
from .ap_data import ask, both_ways

CO, ID, PA, EL = "gov_congress", "gov_ideology", "gov_participation", "gov_elections"


def _gov(rng, prompt, right, wrong, why, stim, **kw):
    return ask(rng, prompt, right, wrong, why, stim, tags=["government"], **kw)


# ---------------------------------------------------------------- 2.2 the budget

def federal_budget(rng, d):
    """Mandatory, discretionary and interest spending in three years."""
    years = ["Year 1", "Year 10", "Year 20"]
    man = [rng.randrange(400, 560, 20)]
    dis = [rng.randrange(300, 460, 20)]
    inte = [rng.randrange(40, 120, 20)]
    surge = d == "medium" and rng.random() < 0.45        # a buildup that Congress votes for, so the share can rise too
    for _ in range(2):
        man.append(man[-1] + (rng.randrange(0, 80, 20) if surge else rng.randrange(140, 320, 20)))
        dis.append(dis[-1] + (rng.randrange(160, 340, 20) if surge else rng.randrange(-40, 80, 20)))
        inte.append(inte[-1] + rng.randrange(20, 140, 20))
    total = [a + b + c for a, b, c in zip(man, dis, inte)]
    stim = table("National spending ($ billions, invented figures)", ["Kind", *(y.replace("Year", "Yr") for y in years)],     # a phone is narrow
                 [[name, *(f"{v:,}" for v in row)] for name, row in (("Mandatory", man), ("Discretionary", dis), ("Interest", inte))])
    if d == "easy":
        i = rng.randrange(3)
        return _gov(rng, f"How much did the government spend in {years[i]} on programs that Congress must fund again every year?", f"${dis[i]:,} billion",
                    [(f"${man[i]:,} billion", "Mandatory spending goes out under laws already in force. Congress does not vote on it each year."),
                     (f"${inte[i]} billion", "Interest on the debt has to be paid. It is not a yearly choice."),
                     (f"${total[i]:,} billion", "This is all spending, including what is fixed by law."),
                     (f"${dis[(i + 1) % 3]:,} billion", f"This is the figure for {years[(i + 1) % 3]}.")],
                    f"Discretionary spending is the part approved each year: ${dis[i]:,} billion in {years[i]}.", stim, rank=False)
    if d == "medium":
        shares = [100 * x / t for x, t in zip(dis, total)]
        i, j = rng.choice([(0, 1), (0, 2), (1, 2)])
        a, b = round(shares[i]), round(shares[j])
        if a == b or abs(shares[i] - a) > 0.4 or abs(shares[j] - b) > 0.4 or abs(a - b) < 4:
            raise Degenerate
        ms, me = round(100 * man[i] / total[i]), round(100 * man[j] / total[j])
        way, back = ("fell", "rose") if b < a else ("rose", "fell")
        return _gov(rng, f"How did discretionary spending change as a share of all spending from {years[i]} to {years[j]}?", f"It {way} from about {a}% to about {b}%",
                    [(f"It {back} from about {b}% to about {a}%", "The two years are switched. Divide by the total for each year."),
                     (f"It {'rose' if me > ms else 'fell'} from about {ms}% to about {me}%", "This is the share of mandatory spending."),
                     (f"It stayed the same, at about {a}%", f"The total grew {'faster' if b < a else 'more slowly'} than discretionary spending did.")],
                    f"{years[i]}: {dis[i]:,} ÷ {total[i]:,} is about {a}%. {years[j]}: {dis[j]:,} ÷ {total[j]:,} is about {b}%. " + ("Mandatory spending and interest grew faster." if b < a else "Congress raised yearly programs faster than the rest grew."), stim)
    i = rng.choice([1, 2])
    gap = rng.randrange(40, dis[i] - 60, 20)
    rev = total[i] - gap
    if 0 in (dis[i] - gap, man[i] + inte[i] - rev, rev - man[i] - dis[i]):
        raise Degenerate
    return _gov(rng, f"In {years[i]} the government takes in ${rev:,} billion. Congress will not borrow, raise taxes or change the laws on mandatory programs. By how much must it cut discretionary spending?", f"${gap} billion",
                [(f"${dis[i] - gap} billion", "This is what would be left for discretionary programs, not the size of the cut."),
                 (f"${abs(man[i] + inte[i] - rev)} billion", "This leaves discretionary spending out of the total."),
                 (f"${gap + inte[i]} billion", "Interest is already part of the total. Count it once."),
                 (f"${abs(rev - man[i] - dis[i])} billion", "This leaves out interest, which has to be paid.")],
                f"Spending is {man[i]} + {dis[i]} + {inte[i]} = {total[i]:,}. {total[i]:,} − {rev:,} = {gap}. With the rest fixed by law, all of the cut falls on discretionary programs.", stim, rank=False)


# ---------------------------------------------------------------- 2.3 parties in Congress

def party_votes(rng, d):
    """How each party voted: partisan and bipartisan votes, and the distance between the parties."""
    bills = ["Bill 1", "Bill 2", "Bill 3", "Bill 4"]
    if d == "easy":
        gaps = rng.sample([rng.randint(82, 94), rng.randint(48, 62), rng.randint(20, 34), rng.randint(2, 12)], 4)
        rows = []
        for g in gaps:
            # only the closest pair has a majority of both parties; on the other bills one party is mostly for and one mostly against
            low = rng.randint(56, 98 - g) if g < 15 else rng.randint(max(3, 52 - g), min(48, 98 - g))
            pair = [low + g, low]
            rng.shuffle(pair)
            rows.append(pair)
        stim = table("Members voting yes on four bills (%, invented figures)", ["Bill", "Blue Party", "Gold Party"], [[b[-1], *r] for b, r in zip(bills, rows)])
        most = rng.random() < 0.5
        k = gaps.index(max(gaps) if most else min(gaps))
        return _gov(rng, f"Which vote is the best example of {'partisan' if most else 'bipartisan'} voting?", bills[k],
                    [(bills[i], f"The parties were {gaps[i]} points apart here, {'less' if most else 'more'} than on {bills[k]}.") for i in range(4) if i != k],
                    f"Compare the two parties on each bill. They were {gaps[k]} points apart on {bills[k]}, the {'largest' if most else 'smallest'} gap. " + ("In partisan voting nearly all members of one party oppose nearly all of the other." if most else "In bipartisan voting most members of both parties are on the same side."), stim)
    if d == "medium":
        blue = rng.randint(222, 240)
        gold = 435 - blue

        def bill(kind):
            for _ in range(400):
                b, g = rng.randint(20, blue), rng.randint(2, gold - 5)
                if kind == "needs" and 170 <= b < 215 and 222 <= b + g <= 270:
                    return b, g
                if kind == "alone" and b >= 220 and g < 60:
                    return b, g
                if kind == "fails" and b + g < 214 and b > 90:
                    return b, g
                if kind == "gold" and b < 60 and g > 150 and b + g < 214:
                    return b, g
            raise Degenerate
        kinds = rng.sample(["needs", "alone", "fails", "gold"], 4)
        votes = [bill(k) for k in kinds]
        stim = table(f"Yes votes in the House on four bills. The Blue Party has {blue} seats and the Gold Party {gold}; all 435 members voted (invented figures).",
                     ["Bill", "Blue", "Gold"], [[b[-1], *v] for b, v in zip(bills, votes)])
        k = kinds.index("needs")
        note = lambda i: {"alone": "It passed with Blue votes alone.", "fails": f"It had {sum(votes[i])} votes, short of 218.", "gold": f"It had {sum(votes[i])} votes, short of 218."}[kinds[i]]
        return _gov(rng, "Which bill passed only because members of the minority party voted for it?", bills[k],
                    [(bills[i], note(i)) for i in range(4) if i != k],
                    f"A majority of 435 is 218. {bills[k]} had {votes[k][0]} Blue votes, too few alone, and {votes[k][1]} Gold votes made it {sum(votes[k])}.", stim)
    marks = [1980, 1990, 2000, 2010, 2020]
    gap = [rng.randint(16, 24)]
    steps = rng.sample([2, 5, 8, 14], 4)
    if rng.random() < 0.4:
        steps[rng.choice([i for i, s in enumerate(steps) if s != 14])] *= -1
    for s in steps:
        gap.append(gap[-1] + s)
    mid = [rng.randint(46, 54) for _ in gap]
    left = [m - g // 2 for m, g in zip(mid, gap)]
    right_ = [a + g for a, g in zip(left, gap)]
    if min(gap) < 8:
        raise Degenerate
    stim = F.stimulus(F.bar_chart("Average voting score of each party in Congress (invented figures)", "", "0 to 100", marks, [("Blue", left), ("Gold", right_)], y=(0, 100, 20), show_values=True))
    k = steps.index(14)
    span = lambda i: f"From {marks[i]} to {marks[i + 1]}"
    return _gov(rng, "A score of 0 is the most liberal and 100 the most conservative. In which ten years did polarization between the parties grow the most?", span(k),
                [(span(i), f"The distance between the parties went from {gap[i]} to {gap[i + 1]} points.") for i in range(4) if i != k],
                f"Polarization is the distance between the parties, so subtract in each year: {', '.join(map(str, gap))}. The largest increase, 14 points, is {span(k).lower()}.", stim)


# ---------------------------------------------------------------- 5.5 third parties

def seats_by_rule(rng, d):
    """The same votes under single-member districts and under proportional representation."""
    seats = rng.choice([100, 200, 300])
    small = rng.randint(4, 9)
    third = rng.randint(12, 19)
    rest = 100 - small - third
    first = rest // 2 + rng.randint(1, 5)
    share = [first, rest - first, third, small]            # largest to smallest
    won3 = rng.randint(0, 3) * seats // 100
    won1 = seats // 2 + rng.randint(4, 10) * seats // 100
    won = [won1, seats - won1 - won3, won3, 0]
    size = rng.sample(range(4), 4)                         # which of them each party is, A to D
    share, won = [share[i] for i in size], [won[i] for i in size]
    fair = [s * seats // 100 for s in share]
    big, mid, low3, low4 = (size.index(i) for i in range(4))
    names = ["Party A", "Party B", "Party C", "Party D"]
    stim = table(f"An election for {seats} seats, one member from each district, winner take all (invented figures)", ["Party", "Votes (%)", "Seats won"],
                 [[n[-1], s, w] for n, s, w in zip(names, share, won)])
    if d == "easy":
        k = rng.choice([low3, low4])
        return _gov(rng, f"If seats were given out in proportion to votes, how many of the {seats} seats would {names[k]} have?", fair[k],
                    [(won[k], "This is what it won under the winner-take-all rule."), (fair[low3 + low4 - k], f"This is the number for {names[low3 + low4 - k]}."), (seats // 4, "Seats would follow votes, not be split evenly among the parties."), (fair[mid], f"This is the number for {names[mid]}."), (fair[k] + 5 * seats // 100, "Multiply the party's share of the votes by the number of seats.")],
                    f"{share[k]}% of {seats} is {fair[k]}.", stim, rank=False)
    diff = [f - w for f, w in zip(fair, won)]
    if d == "medium":
        if sorted(diff)[-1] == sorted(diff)[-2]:
            raise Degenerate
        k = diff.index(max(diff))
        return _gov(rng, "Which party would gain the most seats if the country changed to proportional representation?", names[k],
                    [(names[i], f"It would {'gain' if diff[i] > 0 else 'lose' if diff[i] < 0 else 'neither gain nor lose'}{'' if diff[i] == 0 else ' ' + str(abs(diff[i]))} seats: {fair[i]} in place of {won[i]}.") for i in range(4) if i != k],
                    f"Work out each party's proportional share and compare it with the seats it won. {names[k]} would go from {won[k]} to {fair[k]}, a gain of {diff[k]}.", stim)
    k = rng.choice([big, big, low3, low4])
    word = "more" if k == big else "less"
    pw = round(100 * won[k] / seats)
    rank = {big: "first", low3: "third", low4: "last"}[k]
    second = rng.choice([f"its {share[k]}% of the votes put it {rank}", f"its {share[k]}% of the votes put it {rank} among the four parties"])
    right, wrong = both_ways([f"{names[k]} is helped by the winner-take-all rule", f"{names[k]} is hurt by the winner-take-all rule"],
                             [f"its {share[k]}% of the votes brought {pw}% of the seats", second],
                             f"{names[k]} is {'helped' if word == 'more' else 'hurt'} by the winner-take-all rule", f"its {share[k]}% of the votes brought {pw}% of the seats",
                             lambda v, r: (f"{pw}% of the seats is {word} than {share[k]}%, so the rule {'helped' if word == 'more' else 'hurt'}." if "brought" in r else
                                          "The first half is right, but rank is no reason. Compare its share of the seats with its share of the votes." if ("helped" in v) == (word == "more") else
                                          f"Rank does not show what the rule did, and {pw}% of the seats is {word} than {share[k]}% of the votes."))
    return _gov(rng, f"Which statement about {names[k]} does the table support best?", right, wrong,
                f"{names[k]} won {won[k]} of {seats} seats, or {pw}%, with {share[k]}% of the votes. " + (f"The leading party usually gets a bonus of this kind; here it is {pw - share[k]} points." if k == big else "Small parties whose voters are spread out rarely come first in a district, so they win few seats or none."), stim)


# ---------------------------------------------------------------- 4.3 generations and stages of life

def cohorts(rng, d):
    """Three birth groups followed through three stages of life."""
    groups = ["1940s", "1960s", "1980s"]
    ages = ["At 25", "At 40", "At 55"]
    kind = rng.choice(["life", "generation"])
    if d == "hard":
        kind = "life"
    wob = lambda: rng.choice([-1, 0, 1])
    if kind == "life":
        start, a, b = rng.randint(58, 70), rng.randint(7, 11), rng.randint(5, 10)
        base = [start + (0 if d == "hard" else wob()) for _ in groups]
        if d == "hard":
            base = [start, start + rng.choice([-6, -4, 4, 6]), start + rng.choice([-9, 9, 11])]
        rows = [[x, x - a, x - a - b] for x in base]
        if d != "hard":
            rows = [[v + (wob() if j else 0) for j, v in enumerate(r)] for r in rows]
    else:
        levels = rng.sample([rng.randint(38, 42), rng.randint(50, 54), rng.randint(62, 66)], 3)
        rows = [[x + wob() for _ in ages] for x in levels]
    if d == "easy":
        i, j = rng.randrange(3), rng.choice([1, 2])
        if rows[i][0] == rows[i][j]:
            raise Degenerate
        stim = table("“Government should provide more services”: share who agreed, for people born in three decades, asked at three ages (%, invented figures)", ["Born in", *ages], [[g, *r] for g, r in zip(groups, rows)])
        ch = rows[i][j] - rows[i][0]
        say = lambda v: f"It {'rose' if v > 0 else 'fell'} by {abs(v)} point{'s' * (abs(v) != 1)}" if v else "It did not change"
        opts = [(-ch, "Check the direction: subtract the first figure from the later one."), (rows[i][3 - j] - rows[i][0], f"This compares the wrong ages."), (rows[(i + 1) % 3][j] - rows[(i + 1) % 3][0], f"This is the group born in the {groups[(i + 1) % 3]}."),
                (rows[(i + 2) % 3][j] - rows[(i + 2) % 3][0], f"This is the group born in the {groups[(i + 2) % 3]}."), (ch + (3 if ch > 0 else -3), "Subtract the two figures for this group.")]
        return _gov(rng, f"How did the share who agreed change among people born in the {groups[i]} between the ages of 25 and {ages[j][3:]}?", say(ch), [(say(v), n) for v, n in opts],
                    f"The figure went from {rows[i][0]}% to {rows[i][j]}%.", stim, rank=False)
    if d == "medium":
        stim = F.stimulus(F.bar_chart("Share who say that government should provide more services, by decade of birth (invented figures)", "Age when asked", "Agree (%)", ages, [(f"Born {g}", r) for g, r in zip(groups, rows)], y=(0, 80, 20), show_values=True))
        r1, r2 = "every group changed in the same way as it grew older", "each group kept its own view as it grew older"
        right, wrong = both_ways(["The pattern is a life cycle effect", "The pattern is a generational effect"], [r1, r2],
                                 "The pattern is a life cycle effect" if kind == "life" else "The pattern is a generational effect", r1 if kind == "life" else r2,
                                 lambda v, r: (("Every group changed, so none kept its own view." if kind == "life" else "Follow one group from left to right: its bars hardly change.") if r != (r1 if kind == "life" else r2) else
                                               f"That is what the chart shows, but it has the other name: a {'life cycle' if kind == 'life' else 'generational'} effect."))
        return _gov(rng, "Which conclusion does the chart support?", right, wrong,
                    ("Each group starts at about the same level and falls by about the same amount. The change goes with a stage of life." if kind == "life" else "The bars for each group stay nearly level, but the groups differ at every age. The difference goes with when people were born."), stim)
    ans = rows[2][2]
    if ans < 20 or ans in (rows[0][2], rows[1][2]):
        raise Degenerate
    shown = [[g, *map(str, r)] for g, r in zip(groups, rows)]
    shown[2][3] = "?"
    stim = table("“Government should provide more services”: share who agreed, for people born in three decades, asked at three ages (%, invented figures)", ["Born in", *ages], shown)
    return _gov(rng, "The youngest group has not reached 55. If the difference between groups is generational and the change with age is a life cycle effect, what share of this group should agree at 55?", f"{ans}%",
                [(f"{rows[2][1]}%", "This assumes that the group will not change again. The older groups did between 40 and 55."),
                 (f"{rows[1][2]}%", "This is the group born in the 1960s. It started from a different level."),
                 (f"{rows[0][2]}%", "This is the group born in the 1940s. It started from a different level."),
                 (f"{2 * rows[2][1] - rows[2][0]}%", "This repeats the change from 25 to 40. The older groups changed by a different amount after 40."),
                 (f"{rows[2][1] + b}%", "The older groups moved in the other direction after 40.")],
                f"Both older groups fell by {b} points between 40 and 55. {rows[2][1]} − {b} = {ans}, so {ans}%.", stim, rank=False)


# ---------------------------------------------------------------- 4.6 claims based on polls

def poll_claims(rng, d):
    """Which poll to believe, whose opinion will move Congress, and what a result supports."""
    if d == "easy":
        n = rng.choice([900, 1000, 1100, 1200, 1500])
        good = ("Adults picked at random", f"{n:,}")
        bad = rng.sample([("Visitors to a news site", f"{rng.randrange(20, 90) * 1000:,}", "Visitors to one site chose to answer. They may differ from other adults."),
                          ("Viewers who called in", f"{rng.randrange(5, 30) * 1000:,}", "People who call in chose themselves and often feel strongly."),
                          ("Members of one union", f"{rng.randrange(20, 60) * 100:,}", "Members of one union are not a sample of all adults."),
                          ("Shoppers at one mall", f"{rng.randrange(16, 40) * 100:,}", "Shoppers at one place on one day are not a sample of all adults."),
                          ("Followers of a senator", f"{rng.randrange(30, 99) * 1000:,}", "People who follow a senator are more likely to agree with her.")], 3)
        polls = ["Poll 1", "Poll 2", "Poll 3", "Poll 4"]
        rows = rng.sample([(*good, "")] + bad, 4)
        k = next(i for i, r in enumerate(rows) if r[2] == "")
        topic = rng.choice(["a new highway", "a longer school year", "a tax on sugary drinks", "a national park", "a higher minimum wage", "free city buses"])
        stim = table(f"Four polls on {topic} (invented)", ["Poll", "Who was asked", "Number"], [[p[-1], r[0], r[1]] for p, r in zip(polls, rows)])
        return _gov(rng, f"A reporter wants to say what all adults think about {topic}. Which poll gives the best evidence?", polls[k],
                    [(polls[i], rows[i][2]) for i in range(4) if i != k],
                    f"In {polls[k]} every adult had a chance of being asked. A random sample of {n:,} is more reliable than a far larger group of people who chose themselves.", stim)
    if d == "medium":
        bills = ["Bus fares", "Farm aid", "School lunches", "Phone privacy", "Gas prices", "Bank fees"]
        names = rng.sample(bills, 4)
        favor = rng.sample([rng.randint(74, 80), rng.randint(64, 71), rng.randint(56, 61), rng.randint(50, 54)], 4)
        care = rng.sample([rng.randint(24, 31), rng.randint(13, 18), rng.randint(7, 11), rng.randint(2, 5)], 4)
        k = care.index(max(care))
        if k == favor.index(max(favor)):
            raise Degenerate
        stim = table("Adults on four bills (%, invented figures). “Vote on it” is the share who favor the bill and say that it will decide their vote.", ["Bill", "In favor", "Vote on it"], [[a, f, c] for a, f, c in zip(names, favor, care)])
        return _gov(rng, "On which bill is a member of Congress who votes no most likely to pay for it at the next election?", names[k],
                    [(names[i], f"Only {care[i]}% would vote on it" + (", although more people favor it than any other." if favor[i] == max(favor) else ".")) for i in range(4) if i != k],
                    f"{care[k]}% of adults say that the {names[k].lower()} bill will decide their vote. Opinion moves lawmakers most when people care enough to act on it, not when the most people agree.", stim)
    case = rng.choice(["majority", "ahead", "close", "against"])
    m = rng.choice([2, 3, 4])
    if case == "majority":
        a = rng.randint(51 + m, 62)
        b = rng.randint(24, 97 - a)
    elif case == "ahead":
        a = rng.randint(43, 48)
        b = rng.randint(28, a - 2 * m - 1)
    elif case == "close":
        a = rng.randint(43, 48)
        b = a - rng.randint(-m + 1, m - 1)
    else:
        b = rng.randint(51 + m, 62)
        a = rng.randint(24, 97 - b)
    if a + b > 97 or b < 24 or a < 24:
        raise Degenerate
    claims = {"majority": "More than half of adults support the plan", "ahead": "Supporters outnumber opponents, but they may not be a majority",
              "close": "The poll cannot say whether supporters or opponents are ahead", "against": "More than half of adults oppose the plan"}
    topic = rng.choice(["a plan to raise the voting age", "a plan for a new holiday", "a plan to tax plastic bags", "a plan to lengthen the school day", "a plan to build a border road", "a plan to end daylight saving time"])
    stim = table(f"A random sample of adults on {topic} (invented figures)", ["", "Result"], [["Support", f"{a}%"], ["Oppose", f"{b}%"], ["Not sure", f"{100 - a - b}%"], ["Margin", f"±{m} points"]])
    low, high, lo2, hi2 = a - m, a + m, b - m, b + m
    notes = {"majority": f"The range for support is {low}% to {high}%." + (" It reaches below half." if a > 45 else ""),
             "ahead": f"The ranges are {low}% to {high}% for support and {lo2}% to {hi2}% for opposition.",
             "close": f"The ranges, {low}% to {high}% and {lo2}% to {hi2}%, do not overlap.", "against": f"The range for opposition is {lo2}% to {hi2}%."}
    if case == "close":
        notes["ahead"] += " They overlap."
    if case == "majority":
        notes["ahead"] += " All of the first range is above half."
    return _gov(rng, "Which claim does the poll support?", claims[case], [(claims[c], notes[c]) for c in claims if c != case],
                f"With the margin, support is between {low}% and {high}% and opposition between {lo2}% and {hi2}%. " +
                {"majority": "All of the range for support is above 50%.", "ahead": "The two ranges do not overlap, but support is not surely above 50%.",
                 "close": "The two ranges overlap.", "against": "All of the range for opposition is above 50%."}[case], stim)


# ---------------------------------------------------------------- 5.13 changing media

def media_trust(rng, d):
    """Trust in news outlets by party, and where people get political news over time."""
    outlets = ["Daily Post", "Channel 6", "The Ledger", "Radio North"]
    if d == "medium":
        xs = [2000, 2005, 2010, 2015, 2020]
        k = rng.randrange(4)
        for _ in range(4000):
            news = [rng.randrange(40, 66, 2)]
            soc = [rng.randrange(2, 34, 2)]
            for _ in range(4):
                news.append(news[-1] - rng.randrange(4, 16, 2))
                soc.append(soc[-1] + rng.randrange(4, 20, 2))
            signs = [s > n for s, n in zip(soc, news)]
            if signs == [False] * (k + 1) + [True] * (4 - k) and min(news) >= 6 and max(soc) <= 74 and all(abs(s - n) >= 4 for s, n in zip(soc, news)):
                break
        else:
            raise Degenerate
        stim = F.stimulus(F.line_graph("Adults who often get political news from each source (invented figures)", "Year", "Adults (%)", (2000, 2020, 5), (0, 80, 20), [("Newspapers", list(zip(xs, news))), ("Social media", list(zip(xs, soc)))]))
        span = lambda i: f"Between {xs[i]} and {xs[i + 1]}"
        return _gov(rng, "When did social media pass newspapers as a source of political news?", span(k),
                    [(span(i), "Newspapers were still ahead at the end of these years." if i < k else "Social media was already ahead when these years began.") for i in range(4) if i != k],
                    f"The two lines cross {span(k).lower()}: newspapers fall from about {news[k]}% to {news[k + 1]}% while social media rises from about {soc[k]}% to {soc[k + 1]}%.", stim)
    if d == "easy":
        gaps = rng.sample([rng.randint(46, 58), rng.randint(28, 36), rng.randint(14, 21), rng.randint(0, 5)], 4)
        rows = []
        for g in gaps:
            low = rng.randint(12, 82 - g)
            pair = [low + g, low]
            rng.shuffle(pair)
            rows.append(pair)
        most = rng.random() < 0.5
        k = gaps.index(max(gaps) if most else min(gaps))
        stim = table("People who trust four news outlets (%, invented figures)", ["Outlet", "Democrats", "Republicans"], [[o, *r] for o, r in zip(outlets, rows)])
        return _gov(rng, f"Trust in which outlet depends {'most' if most else 'least'} on a person's party?", outlets[k],
                    [(outlets[i], f"The two parties are {gaps[i]} point{'s' * (gaps[i] != 1)} apart here.") for i in range(4) if i != k],
                    f"Compare the two columns. For {outlets[k]} the parties are {gaps[k]} point{'s' * (gaps[k] != 1)} apart, the {'widest' if most else 'narrowest'} gap in the table.", stim)
    for _ in range(4000):
        rows = [[rng.randint(18, 84), rng.randint(18, 84)] for _ in outlets]
        lows, tops, sums = [min(r) for r in rows], [max(r) for r in rows], [sum(r) for r in rows]
        k = lows.index(max(lows))
        # the outlet trusted by most people in all is a different one
        if sorted(lows)[-1] - sorted(lows)[-2] >= 5 and k not in (tops.index(max(tops)), sums.index(max(sums))) and sorted(sums)[-1] > sorted(sums)[-2]:
            break
    else:
        raise Degenerate
    stim = table("People who trust four news outlets (%, invented figures)", ["Outlet", "Democrats", "Republicans"], [[o, *r] for o, r in zip(outlets, rows)])
    who = ["Democrats", "Republicans"]
    return _gov(rng, "Two candidates are choosing an outlet for a debate. Neither wants one that few people in his or her own party trust, so they judge each outlet by the party that trusts it less. Which should they choose?", outlets[k],
                [(outlets[i], f"Only {lows[i]}% of {who[rows[i].index(lows[i])]} trust it" + (", although it is the most trusted outlet of all on average." if sums[i] == max(sums) else ".")) for i in range(4) if i != k],
                f"Look at the lower of the two figures for each outlet: {', '.join(str(v) + '%' for v in lows)}. It is highest for {outlets[k]}. An outlet that is trusted more on average may be trusted by one party only.", stim)


# ---------------------------------------------------------------- 5.9 midterm elections

def midterms(rng, d):
    """Approval of the president and seats lost by the president's party in midterm elections."""
    s, top = rng.choice([(1, 70), (2, 60), (2, 62), (1, 66)])
    law = lambda x: s * (top - x)
    xs = rng.sample([38, 40, 42, 44, 46, 48, 50, 52, 54], 6)
    if d == "easy":
        ys = [max(3, law(x) + rng.choice([-5, -3, 2, 4, 6])) for x in xs]
        for i in rng.sample(sorted(range(6), key=lambda i: xs[i])[2:], rng.randint(1, 3)):
            ys[i] = -rng.randint(2, 9)
        order = sorted(range(6), key=lambda i: rng.random())
        yrs = [1, 2, 3, 4, 5, 6]
        rows = [[n, f"{xs[i]}%", f"lost {ys[i]}" if ys[i] > 0 else f"gained {-ys[i]}" if ys[i] < 0 else "no change"] for n, i in zip(yrs, order)]
        stim = table("Six midterm elections: the president's approval, and House seats of the president's party (invented figures)", ["Election", "Approval", "Seats"], rows)
        lost = sum(ys[i] > 0 for i in order)
        below = sum(xs[i] < 50 for i in order)
        if min(abs(y) for y in ys) == 0 or lost == below:
            raise Degenerate
        lo = min(max(1, lost - rng.randint(0, 3)), 3)
        return _gov(rng, "In how many of these midterm elections did the president's party lose seats?", lost,
                    [(v, "This is the number with approval below 50%." if v == below else "Count the rows that say “lost.”") for v in range(lo, lo + 4) if v != lost],
                    f"The last column says “lost” in {lost} of the six rows. In real midterm elections the president's party usually loses seats, but not always.", stim, rank=False)
    pts = []
    for x in sorted(xs):
        pts.append((x, law(x) + rng.choice([-4, -2, 0, 2, 4])))
    lo, hi = 36, 56
    if law(hi) < 0 or any(y < 0 for _, y in pts):
        raise Degenerate
    ymax = 40 if law(lo) <= 38 else 60
    fig = F.scatter_plot("Six midterm elections (invented figures)", "President's approval (%)", "Seats lost", (36, 56, 4), (0, ymax, 10), pts, fit=("Trend", [(lo, law(lo)), (hi, law(hi))]))
    stim = F.stimulus(fig)
    if d == "medium":
        x = rng.choice([v for v in (40, 44, 48, 52) if law(v) > 0 and law(v) % 2 == 0])
        y = law(x)
        near = [v for v in (y - 15, y - 8, y + 8, y + 15) if v > 0]
        if len(near) < 3:
            near.append(y + 22)
        return _gov(rng, f"The graph shows House seats lost by the president's party. If the trend holds, about how many seats would the party lose in a year when approval stands at {x}%?", f"About {y}",
                    [(f"About {v}", f"The trend line stands at {v} where approval is about {top - v / s:.0f}%, not {x}%." if lo <= top - v / s <= hi else f"No point of the trend line in the graph is {'as high' if v > y else 'as low'} as {v}.") for v in near],
                    f"At {x}% the trend line is at about {y} seats. The line slopes down: the higher the approval, the smaller the loss.", stim, rank=False)
    spare = rng.choice([v for v in range(law(54), law(38) + 1) if v > 0 and v % (2 * s) == 0] or [0])
    if not spare:
        raise Degenerate
    x = top - spare // s
    if not 40 <= x <= 54 or x % 2:
        raise Degenerate
    have = 218 + spare
    return _gov(rng, f"The graph shows House seats lost by the president's party. The party now has {have} of the 435 seats. If the trend holds, about what approval does the president need for the party to keep its majority?", f"About {x}%",
                [(f"About {x + v}%", f"At {x + v}% the trend shows a loss of about {law(x + v)} seats" + (", more than the party can afford." if v < 0 else ". The party would keep its majority with less approval than this.")) for v in ((-8, -4, 4) if x >= 50 else (-4, 4, 8) if x <= 42 else rng.choice([(-8, -4, 4), (-4, 4, 8)]))],
                f"A majority is 218, so the party can lose {have} − 218 = {spare} seats. The trend line is at {spare} where approval is about {x}%.", stim, rank=False)


# ---------------------------------------------------------------- 5.10 and 5.11 paying for campaigns

def campaign_money(rng, d):
    """Money given to two campaigns and money spent by outside groups."""
    v = lambda lo, hi: rng.randint(lo, hi)
    ada = [v(3, 9), v(1, 4), v(1, 3), v(2, 9)]
    ben = [v(3, 9), v(1, 4), v(1, 3), v(2, 9)]
    kinds = ["Individuals", "PACs", "Party", "Super PACs"]
    stim = table("Two candidates for the Senate ($ millions, invented figures). Individuals, PACs and the party gave to the campaign; super PACs spent on their own to support the candidate.",
                 ["Source", "Ada Ruiz", "Ben Cole"], [[k, a, b] for k, a, b in zip(kinds, ada, ben)])
    own_a, own_b = sum(ada[:3]), sum(ben[:3])
    all_a, all_b = sum(ada), sum(ben)
    if d == "easy":
        who, x = rng.choice([("Ada Ruiz", ada), ("Ben Cole", ben)])
        own = sum(x[:3])
        return _gov(rng, f"How much money did {who}'s own campaign receive?", f"${own} million",
                    [(f"${sum(x)} million", "Super PACs may not give to a campaign. They spend on their own."), (f"${x[0]} million", "Add what PACs and the party gave."), (f"${own - x[1]} million", "PACs may give limited amounts to campaigns, so count them."), (f"${own - x[2]} million", "Count the party's gift too."), (f"${x[3]} million", "This is what super PACs spent on their own.")],
                    f"{x[0]} + {x[1]} + {x[2]} = {own}. The ${x[3]} million from super PACs never went to the campaign.", stim, rank=False)
    if d == "medium":
        if own_a == own_b or all_a == all_b:
            raise Degenerate
        w1, w2 = "Ada Ruiz" if own_a > own_b else "Ben Cole", "Ada Ruiz" if all_a > all_b else "Ben Cole"
        if w1 == w2 and rng.random() < 0.7:
            raise Degenerate
        opts = {(x, y): (f"{x} on both counts" if x == y else f"{x} in campaign money, {y} in all money") for x in ("Ada Ruiz", "Ben Cole") for y in ("Ada Ruiz", "Ben Cole")}
        return _gov(rng, "Who was ahead in money given to the campaign, and who was ahead when all of the money in the table is counted?", opts[(w1, w2)],
                    [(o, " ".join([f"In campaign money, the first three rows, {w1} leads {max(own_a, own_b)} to {min(own_a, own_b)}."] * (key[0] != w1) + [f"With all four rows {w2} leads {max(all_a, all_b)} to {min(all_a, all_b)}."] * (key[1] != w2)))
                     for key, o in opts.items() if key != (w1, w2)],
                    f"Campaign money: {own_a} against {own_b} (Ruiz first). With super PACs: {all_a} against {all_b}. " + ("Independent spending changed who was ahead." if w1 != w2 else "Independent spending did not change who was ahead."), stim)
    who, x = rng.choice([("Ada Ruiz", ada), ("Ben Cole", ben)])
    votes = rng.choice([v_ for v_ in (400, 500, 800, 1000, 1200, 1600, 2000) if sum(x) * 1000 % v_ == 0 and x[3]] or [0])
    if not votes or sum(x) * 1000 // votes > 44:
        raise Degenerate
    per, own_per = sum(x) * 1000 / votes, sum(x[:3]) * 1000 / votes
    if dec(own_per, 1) == dec(per, 1):
        raise Degenerate
    money = lambda z: f"${z:.2f}"
    return _gov(rng, f"{who} received {votes * 1000:,} votes. Counting the campaign's money and the independent spending, how much was spent for each vote?", money(per),
                [(money(own_per), "This leaves out the independent spending."), (money(x[3] * 1000 / votes), "This counts only the independent spending."), (money(votes / (sum(x) * 10)), "Divide the dollars by the votes, not the votes by the dollars."), (money(per / 10), "Check the size of the numbers: millions of dollars divided by thousands of votes."), (money(per * 2), "Divide the total by the number of votes once.")],
                f"All spending is {' + '.join(map(str, x))} = {sum(x)} million dollars. ${sum(x)},000,000 ÷ {votes * 1000:,} = {money(per)}.", stim, rank=False)


COURSE = {"apgov": [(CO, federal_budget, 5), (CO, party_votes, 5), (PA, seats_by_rule, 5), (ID, cohorts, 5), (ID, poll_claims, 5),
                    (EL, media_trust, 5), (EL, midterms, 5), (EL, campaign_money, 4)]}
