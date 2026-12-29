"""AP U.S. Government and AP Human Geography questions on data. See ap_data.py.

States, countries, candidates, cities and polls are invented. The rules they are measured
against are not: 435 House seats and 100 Senate seats, 60 votes for cloture, two thirds to
override a veto or propose an amendment, 38 states to ratify one.
"""
from __future__ import annotations

from . import figures as F
from .ap_core import Degenerate, dec, table
from .ap_data import ask, both_ways, course
from .util import count

AGES = ["18–29", "30–44", "45–64", "65+"]


def _gov(rng, prompt, right, wrong, why, stim, **kw):
    return ask(rng, prompt, right, wrong, why, stim, tags=["government"], **kw)


def _hug(rng, prompt, right, wrong, why, stim, **kw):
    return ask(rng, prompt, right, wrong, why, stim, tags=["human_geography"], **kw)


# =================================================================== Government

def turnout(rng, d):
    pres = [rng.randint(42, 50), rng.randint(56, 62), rng.randint(65, 69), rng.randint(72, 76)]
    drop = rng.sample([22, 18, 13, 9, 6], 4)
    mid = [p - x for p, x in zip(pres, drop)]
    state = rng.choice(["State A", "State B", "State C"])
    if d != "hard":
        stim = F.stimulus(F.bar_chart(f"Turnout by age in {state} (% of eligible voters)", "Age", "Turnout (%)", AGES, [("Presidential", pres), ("Midterm", mid)], y=(0, 80, 20), show_values=True))
        if d == "easy":
            i, j = rng.sample(range(4), 2)
            which, col = rng.choice([("presidential", pres), ("midterm", mid)])
            diff = abs(col[i] - col[j])
            a, b = (i, j) if col[i] > col[j] else (j, i)
            other = mid if which == "presidential" else pres
            return _gov(rng, f"In the {which} election, how many percentage points higher was turnout among people aged {AGES[a]} than among people aged {AGES[b]}?", diff,
                        [(abs(other[a] - other[b]), "That is the other election."), (abs(pres[a] - mid[a]), "That compares the two elections for one age group."), (col[a], "That is the turnout of the older or higher group itself."), (abs(pres[b] - mid[b]), "That compares the two elections for one age group.")],
                        f"{col[a]} − {col[b]} = {diff}.", stim, rank=False)
        k = drop.index(max(drop))
        return _gov(rng, "In which age group did turnout fall by the most percentage points from the presidential to the midterm election?", AGES[k],
                    [(AGES[i], f"There it fell by {drop[i]} points, less than {drop[k]}.") for i in range(4) if i != k],
                    f"Subtract the midterm bar from the presidential bar in each group: {', '.join(map(str, drop))}. The largest drop is among people aged {AGES[k]}.", stim)
    elig = rng.sample([300, 400, 500, 600, 700, 800], 4)
    votes = [e * p // 100 for e, p in zip(elig, mid)]
    k = votes.index(max(votes))
    rest = sorted(votes)
    if rest[-1] - rest[-2] < 12 or (k == mid.index(max(mid)) and rng.random() < 0.7):
        raise Degenerate
    stim = table(f"Midterm election in {state} (eligible voters in thousands)", ["Age", "Eligible", "Turnout (%)"], [[a, e, m] for a, e, m in zip(AGES, elig, mid)])
    return _gov(rng, "Which age group cast the most votes?", AGES[k],
                [(AGES[i], f"About {votes[i]} thousand of them voted, fewer than {votes[k]} thousand.") for i in range(4) if i != k],
                f"Votes cast are eligible voters times turnout: about {', '.join(map(str, votes))} thousand. The group with the highest turnout or the most people is not always the one with the most votes.", stim)


def polls(rng, d):
    n, moe = rng.choice([(400, 5), (625, 4), (1100, 3), (2500, 2)])
    a = rng.randint(45, 52)
    lead = rng.choice([1, 2, 3, 9, 10, 11, 12])
    b = a - lead
    if a + b > 97:                        # leave some undecided voters
        raise Degenerate
    stim = table("A poll of likely voters", ["", "Result"], [["Candidate Vega", f"{a}%"], ["Candidate Stone", f"{b}%"], ["Undecided", f"{100 - a - b}%"], ["People polled", f"{n:,}"], ["Margin of error", f"±{moe} points"]])
    if d == "easy":
        who, v = rng.choice([("Vega", a), ("Stone", b)])
        return _gov(rng, f"According to the poll, {who}'s true support most likely lies between which two values?", f"{v - moe}% and {v + moe}%",
                    [(f"{v}% and {v + moe}%", "The margin runs below the result as well as above it."), (f"{v - moe}% and {v}%", "The margin runs above the result as well as below it."), (f"{v - 2 * moe}% and {v + 2 * moe}%", "Count the margin once on each side."), (f"{b}% and {a}%", "Those are the results of the two candidates.")],
                    f"{v} − {moe} = {v - moe} and {v} + {moe} = {v + moe}.", stim)
    if d == "medium":
        if moe < lead < 2 * moe + 1:
            raise Degenerate
        clear = lead > 2 * moe
        x, y = "the two candidates' ranges overlap", "the two candidates' ranges do not overlap"
        right, wrong = both_ways(["Vega has a clear lead", "The race is too close to call"], [x, y], "Vega has a clear lead" if clear else "The race is too close to call", y if clear else x,
                                 lambda v, r: "Take the margin of error away from Vega's result and add it to Stone's, then compare.")
        return _gov(rng, "Which conclusion does the poll support?", right, wrong, f"Vega's range is {a - moe}% to {a + moe}% and Stone's is {b - moe}% to {b + moe}%. They {'do not overlap' if clear else 'overlap'}.", stim)
    if rng.random() < 0.5:
        pm = lambda v: f"±{v} point{'s' * (str(v) != '1')}"
        n2, m2 = rng.choice([x for x in [(100, 10), (400, 5), (2500, 2), (10000, 1)] if x[0] != n])
        return _gov(rng, f"The margin of error of a random sample is about 100 ÷ √n points. What would the margin be if {n2:,} people had been polled?", pm(m2),
                    [(pm(dec(moe * n / n2, 1) if moe * n / n2 >= 0.1 else 0.1), "The margin shrinks with the square root of n, not with n itself."), (pm(moe), "That is the margin for the poll in the table."), (pm(m2 * 2), "Check the square root."), (pm(dec(m2 / 2, 1)), "Check the square root.")],
                    f"√{n2:,} = {int(n2 ** 0.5)}, and 100 ÷ {int(n2 ** 0.5)} = {m2}.", stim)
    flaw, right, why = rng.choice([
        ("The people polled had all answered an advertisement on a news site.", "Those who chose to take part may differ from other voters", "A margin of error covers chance differences in a random sample. People who volunteer are not a random sample."),
        ("The question was, “Do you support the reckless plan backed by Stone?”", "The wording of the question may have pushed people toward one answer", "Loaded wording biases every answer in the same direction, and no margin of error corrects for it."),
        ("Only people with a landline telephone were called.", "Voters without a landline had no chance of being included", "If part of the population cannot be chosen, the sample does not represent it, however large it is."),
        ("The poll was taken seven weeks before the election.", "Opinions may have changed between the poll and the vote", "A poll is a picture of one moment. It does not measure what happens afterward.")])
    allr = ["Those who chose to take part may differ from other voters", "The wording of the question may have pushed people toward one answer", "Voters without a landline had no chance of being included", "Opinions may have changed between the poll and the vote"]
    return _gov(rng, f"{flaw} Which is the best reason for caution about this poll?", right, [(o, "Nothing in the description points to this problem.") for o in allr if o != right], why, stim)


def electoral_votes(rng, d):
    states = ["Avon", "Birch", "Cedar", "Delta", "Elm"]
    ev = rng.sample([4, 6, 8, 10, 11, 14, 16, 19, 20], 5)
    votes = [e * rng.choice([90, 100, 110]) for e in ev]             # thousands of votes, roughly in step with size
    pct = [rng.choice([38, 41, 44, 47, 48, 51, 52, 53, 56, 60, 64]) for _ in ev]
    A = sum(e for e, p in zip(ev, pct) if p > 50)
    total = sum(ev)
    popA = sum(v * p / 100 for v, p in zip(votes, pct)) / sum(votes) * 100
    if A in (0, total) or A * 2 == total:
        raise Degenerate
    if d == "easy":
        stim = table("Results in five states: electoral votes, and each candidate's share of the popular vote", ["State", "Electoral", "A (%)", "B (%)"], [[s, e, p, 100 - p] for s, e, p in zip(states, ev, pct)])
        return _gov(rng, "Each state gives all of its electoral votes to the candidate with the most popular votes. How many of these electoral votes does Candidate A win?", A,
                    [(total - A, "Those go to Candidate B."), (total, "That is every electoral vote in the table."), (sum(p > 50 for p in pct), "That is the number of states won."), (round(total * popA / 100), "The votes are not divided in proportion.")],
                    f"Candidate A leads in {', '.join(s for s, p in zip(states, pct) if p > 50)}: {' + '.join(str(e) for e, p in zip(ev, pct) if p > 50)} = {A}.", stim)
    stim = table("Results in five states: electoral votes, popular votes (thousands) and Candidate A's share of the popular vote", ["State", "Electoral", "Popular", "A (%)"], [[s, e, v, p] for s, e, v, p in zip(states, ev, votes, pct)])
    if d == "medium":
        if abs(popA - 50) < 1.5:
            raise Degenerate
        e_w, p_w = "A" if A * 2 > total else "B", "A" if popA > 50 else "B"
        if e_w == p_w and rng.random() < 0.6:
            raise Degenerate
        opts = {(x, y): (f"Candidate {x} wins both" if x == y else f"Candidate {x} wins the electoral votes and Candidate {y} the popular vote") for x in "AB" for y in "AB"}
        return _gov(rng, "Two candidates ran, and each state gives all of its electoral votes to its winner. Who wins the most electoral votes and who wins the most popular votes in these five states?", opts[(e_w, p_w)],
                    [(o, "Add electoral votes by state winner; then multiply each state's popular votes by the candidate's share and add.") for key, o in opts.items() if key != (e_w, p_w)],
                    f"Candidate A has {A} of {total} electoral votes and {dec(popA, 1)}% of the popular vote. " + ("Winning big in some states and losing narrowly in others can split the two results." if e_w != p_w else "Here both results point the same way."), stim)
    lead = abs(2 * A - total)
    loser = "B" if A * 2 > total else "A"
    held = [(s, e) for s, e, p in zip(states, ev, pct) if (p > 50) == (loser == "B")]
    flips = [s for s, e in held if 2 * e > lead]
    if len(flips) != 1 or len(held) < 2:
        raise Degenerate
    name = flips[0]
    return _gov(rng, f"Each state gives all of its electoral votes to its winner. Candidate {loser} has fewer electoral votes. Winning which one additional state would have put Candidate {loser} ahead?", name,
                [(s, f"Candidate {loser} already carries this state." if s not in dict(held) else f"Its {dict(held)[s]} electoral votes would not close a gap of {lead}.") for s in states if s != name],
                f"Candidate {loser} trails by {lead}. Moving a state changes the gap by twice its electoral votes, so it must have more than {lead / 2:g}: only {name}.", stim)


def congress_math(rng, d):
    house = rng.randint(220, 250)
    sen = rng.randint(51, 57)                       # never a tie
    pres = rng.choice(["Blue", "Gold"])
    house_p, sen_p = rng.choice(["Blue", "Gold"]), rng.choice(["Blue", "Gold"])
    hs = {house_p: house, ("Gold" if house_p == "Blue" else "Blue"): 435 - house}
    ss = {sen_p: sen, ("Gold" if sen_p == "Blue" else "Blue"): 100 - sen}
    stim = table(f"Seats in Congress (the president belongs to the {pres} Party)", ["Chamber", "Blue Party", "Gold Party"], [["House", hs["Blue"], hs["Gold"]], ["Senate", ss["Blue"], ss["Gold"]]])
    if d == "easy":
        united = pres == house_p == sen_p
        own = [c for c, p in (("the House", house_p), ("the Senate", sen_p)) if p == pres]
        right = {2: "Unified government, with the president's party in control of both chambers", 0: "Divided government, with the other party in control of both chambers"}.get(len(own)) or f"Divided government, with the president's party in control of {own[0]} only"
        opts = ["Unified government, with the president's party in control of both chambers", "Divided government, with the other party in control of both chambers",
                "Divided government, with the president's party in control of the House only", "Divided government, with the president's party in control of the Senate only"]
        return _gov(rng, "Which describes this situation?", right, [(o, "Find the majority party in each chamber, then compare it with the president's party.") for o in opts if o != right],
                    f"The {house_p} Party has the majority in the House and the {sen_p} Party in the Senate; the president is from the {pres} Party. {'All three match.' if united else 'Government is divided when they do not all match.'}", stim)
    if d == "medium":
        need = 60 - sen
        low = [(1, "A simple majority does not end a filibuster."), (need - 1, "That makes 59, one vote short.")]
        high = [(67 - sen, "Two thirds is the share needed to override a veto, not to end a filibuster."), (100 - sen, "Not every senator is needed."), (60, "Take away the votes the party already has.")]
        k = rng.randrange(3)
        options = rng.sample(low, k) + rng.sample(high, 3 - k)
        return _gov(rng, f"The {sen_p} Party wants to end a filibuster in the Senate. If all of its senators vote for cloture, how many votes does it need from the other party?", need,
                    options,
                    f"Cloture takes 60 votes: 60 − {sen} = {need}.", stim, rank=False)
    ch = rng.choice(["House", "Senate"])
    size, need = (435, 290) if ch == "House" else (100, 67)
    opp = "Gold" if pres == "Blue" else "Blue"
    have = hs[opp] if ch == "House" else ss[opp]
    low = [(v, n) for v, n in ((size // 2 + 1 - have, "A simple majority passes a bill but does not override a veto."), (-(-size * 6 // 10) - have, "Three fifths is the share for cloture in the Senate.")) if 0 < v < need - have]
    high = [(need, "Take away the votes the party already has."), (size - have, "Not every member is needed."), (have, "Those are the votes the party already has.")]
    if have <= need - have:
        raise Degenerate
    k = rng.randint(0, len(low))
    return _gov(rng, f"The president vetoes a bill that every {opp} Party member supports. If all {size} members of the {ch} vote, how many members of the president's party must join them to override the veto in that chamber?", need - have,
                rng.sample(low, k) + rng.sample(high, 3 - k),
                f"An override takes two thirds of each chamber: {need} of {size}. {need} − {have} = {need - have}.", stim, rank=False)


def districts(rng, d, ask_=_gov):
    """Ten thousand voters to a district, two parties; packing and cracking."""
    how = rng.choice(["packed", "cracked"])
    if how == "packed":
        x = [rng.randint(78, 88)] + [rng.randint(36, 46) for _ in range(4)]
        if rng.random() < 0.5:
            x[1] = rng.randint(76, 86)
    else:
        x = [rng.randint(40, 47) for _ in range(5)]
    rng.shuffle(x)
    seats = sum(v > 50 for v in x)
    share = sum(x) / 5
    stim = table("Votes in five districts with equal numbers of voters", ["District", "Party X (%)", "Party Y (%)"], [[i + 1, v, 100 - v] for i, v in enumerate(x)])
    if d == "easy":
        return ask_(rng, "One representative is elected in each district. How many seats does Party X win?", seats, [(5 - seats, "Those seats go to Party Y."), (5, "Party X does not lead everywhere."), (3, "Count the districts in which Party X has more than 50%."), (4, "Count the districts in which Party X has more than 50%."), (2, "Count the districts in which Party X has more than 50%."), (1, "Count the districts in which Party X has more than 50%.")],
                    f"Party X has more than half of the vote in {seats if seats else 'none'}{' of the' if not seats else ''} district{'s' * (seats != 1)}.", stim, rank=False)
    if d == "medium":
        if share != round(share, 1):
            raise Degenerate
        return ask_(rng, "What share of all the votes, and what share of the seats, does Party X win?", f"{dec(share, 1)}% of votes and {seats * 20}% of seats",
                    [(f"{dec(100 - share, 1)}% of votes and {100 - seats * 20}% of seats", "That is Party Y."), (f"{dec(share, 1)}% of votes and {dec(share, 1)}% of seats", "Seats are won district by district, not in proportion to votes."), (f"{seats * 20}% of votes and {seats * 20}% of seats", "Average the five vote shares; the districts are equal in size.")],
                    f"The districts are equal, so the vote share is the average, {dec(share, 1)}%. Party X wins {seats} of 5 seats, {seats * 20}%.", stim)
    a, b = "its voters are crowded into a few districts that it wins by far more than it needs", "its voters are spread so thinly that it falls short in every district"
    right, wrong = both_ways(["Party X has been packed", "Party X has been cracked"], [a, b], f"Party X has been {how}", a if how == "packed" else b, lambda v, r: "Packing piles a party's voters into few districts; cracking spreads them among many. See which the numbers show.")
    return ask_(rng, "Party Y drew these districts. Which method does the table suggest?", right.replace(", because", ":"), [(o.replace(", because", ":"), n) for o, n in wrong],
                (f"Party X wins {seats} seat{'s' * (seats != 1)} by a landslide and loses the others by modest margins, though it has {dec(share, 1)}% of the vote." if how == "packed" else f"Party X has {dec(share, 1)}% of the vote and between {min(x)}% and {max(x)}% everywhere, and wins nothing."), stim)


def approval(rng, d):
    vals = [rng.randint(54, 62)]
    for _ in range(7):
        vals.append(max(30, min(66, vals[-1] + rng.choice([-7, -5, -4, -2, -1, 1, 3]))))
    k = rng.randrange(2, 7)
    vals[k] = min(76, vals[k - 1] + rng.choice([9, 11, 13]))
    q = list(range(1, 9))
    if len(set(vals)) < 6:
        raise Degenerate
    stim = F.stimulus(F.line_graph("Approval of a president over two years", "Quarter in office", "Approve (%)", (1, 8, 1), (20, 80, 10), [("Approval", list(zip(q, vals)))]))
    steps = [b - a for a, b in zip(vals, vals[1:])]
    if d == "easy":
        if sorted(vals)[1] - min(vals) < 2:                   # one point apart cannot be read off the graph
            raise Degenerate
        lo = vals.index(min(vals)) + 1
        if lo == 8 and rng.random() < 0.93:                    # approval drifts down; do not let the end always be the answer
            raise Degenerate
        return _gov(rng, "In which quarter was approval lowest?", f"Quarter {lo}", [(f"Quarter {i}", f"Approval was about {vals[i - 1]}% then, above {min(vals)}%.") for i in q if i != lo], f"The lowest point of the line, about {min(vals)}%, is at quarter {lo}.", stim)
    if d == "medium":
        i = steps.index(max(steps))
        span = lambda j: f"From quarter {j + 1} to quarter {j + 2}"
        return _gov(rng, "A national crisis brought a “rally around the flag” effect. When did it most likely begin?", span(i), [(span(j), f"Approval changed by {steps[j]:+d} point{'s' * (abs(steps[j]) != 1)} then.".replace("-", "−")) for j in range(7) if j != i],
                    f"A rally effect is a sudden jump in approval. The only sharp rise, about {max(steps)} points, is {span(i).lower()}.", stim)
    net = vals[-1] - vals[0]
    ends = lambda i: vals[i]
    claims = [(f"Approval was lower in quarter 8 than in quarter 1", net < 0), (f"Approval was higher in quarter 8 than in quarter 1", net > 0), ("Approval fell in every quarter", all(s < 0 for s in steps)), ("Approval stayed above 50% throughout", min(vals) > 50),
              ("Approval was below 50% in at least one quarter", min(vals) < 50), ("Approval never rose from one quarter to the next", max(steps) <= 0), ("Approval was at its highest in quarter 1", vals[0] == max(vals)), ("Approval rose in every quarter after the first", all(s > 0 for s in steps))]
    true = [c for c, t in claims if t]
    false = [c for c, t in claims if not t]
    if not true or abs(net) < 3 or abs(min(vals) - 50) < 3 or abs(max(vals[1:]) - vals[0]) < 2:   # too close to read
        raise Degenerate
    right = rng.choice(true)
    return _gov(rng, "Which statement does the graph support?", right, [(c, "Check this against the line, point by point.") for c in rng.sample(false, 3)], f"Approval ran {', '.join(map(str, vals))}.", stim)


def court_votes(rng, d):
    maj = rng.choice([5, 6, 7])
    split = d == "hard" and rng.random() < 0.5
    lead = rng.choice([3, 4]) if split else rng.randint(5, maj)
    conc = maj - lead
    if split and maj != 5 and rng.random() < 0.5:
        raise Degenerate
    rows = [["Opinion 1", "Reyes", lead]]
    if conc:
        rows.append(["Opinion 2", "Reyes, other reason", conc])
    rows.append([f"Opinion {len(rows) + 1}", "State", 9 - maj])
    side = rng.choice(["Reyes", "the state"])
    if side == "the state":
        for r in rows:
            r[1] = r[1].replace("Reyes", "X").replace("State", "Reyes").replace("X", "State")
    loser = "the state" if side == "Reyes" else "Reyes"
    stim = table("Reyes v. State: the side each opinion took, and how many justices signed it", ["Opinion", "Side", "Signed"], [[r[0][-1], *r[1:]] for r in rows])
    if d == "easy":
        return _gov(rng, "How did the Court decide?", f"For {side}, by {maj} to {9 - maj}", [(f"For {loser}, by {maj} to {9 - maj}", "Add the justices on each side."), (f"For {side}, by {lead} to {9 - lead}", "Justices who agree for a different reason still vote for that side.") if conc else (f"For {side}, by 9 to 0", "Some justices took the other side."), (f"For {loser}, by {9 - maj} to {maj}", "The side with more justices wins.")],
                    f"{maj} justices sided with {side}" + (f" ({lead} + {conc})" if conc else "") + f" and {9 - maj} with {loser}.", stim)
    if d == "medium":
        i = rng.choice([0, len(rows) - 1] + ([1] if conc else []))
        kind = {0: "The majority opinion", len(rows) - 1: "A dissenting opinion"}.get(i, "A concurring opinion")
        return _gov(rng, f"What kind of opinion is Opinion {i + 1}?", kind, [(o, "See which side it takes, and how many justices signed it.") for o in ("The majority opinion", "A dissenting opinion", "A concurring opinion", "An advisory opinion") if o != kind],
                    {"The majority opinion": "At least five justices signed it, so it states the reasoning of the Court.", "A dissenting opinion": "It takes the losing side and explains why its authors disagree.", "A concurring opinion": "It agrees with the result but gives a different reason."}[kind], stim)
    a, b = "five or more justices signed one opinion", "no single opinion was signed by five justices"
    right, wrong = both_ways(["Lower courts have a majority opinion to follow", "Lower courts have no majority opinion to follow"], [a, b], "Lower courts have no majority opinion to follow" if split else "Lower courts have a majority opinion to follow", b if split else a,
                             lambda v, r: "Winning the case takes five votes; setting out a binding reason takes five signatures on one opinion.")
    return _gov(rng, f"The Court ruled for {side}. What does the table show about its reasoning as precedent?", right, wrong,
                (f"{maj} justices agreed on the result, but only {lead} on one line of reasoning. That is a plurality." if split else f"Opinion 1 has {lead} signatures, a majority of nine, so its reasoning is binding precedent."), stim)


def grants(rng, d):
    yrs = ["Year 1", "Year 5", "Year 10"]
    up = rng.random() < 0.5
    c = sorted(rng.sample([30, 40, 50, 60, 70, 80], 3), reverse=up)
    b = sorted(rng.sample([10, 20, 30, 40, 50, 60], 3), reverse=not up)
    if d == "medium":                     # any of the three years can be the extreme one
        order = rng.sample(range(3), 3)
        c, b = [c[i] for i in order], [b[i] for i in order]
    stim = F.stimulus(F.bar_chart("Federal grants to a state ($ millions)", "", "$ millions", yrs, [("Categorical", c), ("Block", b)], y=(0, 100, 20), show_values=True))
    if d == "easy":
        i = rng.choice([i for i in range(3) if c[i] != b[i]])
        return _gov(rng, f"How much did the state receive in all in {yrs[i]}?", f"${c[i] + b[i]} million", [(f"${c[i]} million", "Add the block grants."), (f"${b[i]} million", "Add the categorical grants."), (f"${abs(c[i] - b[i])} million", "Add the two kinds; do not subtract."), (f"${c[(i + 1) % 3] + b[(i + 1) % 3]} million", "That is another year.")], f"{c[i]} + {b[i]} = {c[i] + b[i]}.", stim)
    share = [y / (x + y) for x, y in zip(c, b)]
    if d == "medium":
        i = share.index(max(share)) if rng.random() < 0.5 else share.index(min(share))
        most = i == share.index(max(share))
        srt = sorted(share)
        if min(srt[1] - srt[0], srt[2] - srt[1]) < 0.04:
            raise Degenerate
        return _gov(rng, f"In which year did the state have the {'most' if most else 'least'} freedom to decide how its federal grants were spent, as a share of the total?", yrs[i], [(yrs[j], f"Block grants were {round(share[j] * 100)}% of the total then.") for j in range(3) if j != i] + [("The same in all three years", "The mix of grants changed.")],
                    f"Block grants leave the details to the state; categorical grants are tied to a stated purpose. Block grants were {', '.join(str(round(s * 100)) + '%' for s in share)} of the total.", stim)
    a, z = "block grants grew as categorical grants shrank", "categorical grants grew as block grants shrank"
    right, wrong = both_ways(["Power shifted toward the state", "Power shifted toward the national government"], [a, z], "Power shifted toward the state" if up else "Power shifted toward the national government", a if up else z,
                             lambda v, r: "Decide which kind of grant grew, then who sets the terms of that kind.")
    return _gov(rng, "What does the change from Year 1 to Year 10 suggest about federalism in this program?", right, wrong, "Categorical grants come with conditions set in Washington, and block grants let states set priorities. " + ("The mix moved toward block grants." if up else "The mix moved toward categorical grants."), stim)


def amendments(rng, d):
    names = ["Proposal 1", "Proposal 2", "Proposal 3", "Proposal 4"]
    good = lambda: [rng.randint(292, 350), rng.randint(68, 85), rng.randint(38, 46)]
    fails = [[rng.randint(240, 286), rng.randint(68, 85), None], [rng.randint(292, 350), rng.randint(52, 65), None], [rng.randint(292, 350), rng.randint(68, 85), rng.randint(26, 36)]]
    rows = [good()] + fails
    order = rng.sample(range(4), 4)
    rows = [rows[i] for i in order]
    show = [[n, r[0], r[1], "not sent" if r[2] is None else r[2]] for n, r in zip(names, rows)]
    if d == "easy":
        have = rng.randint(20, 36)
        stim = table("One proposed amendment", ["Step", "Votes for"], [["House (435 members)", rng.randint(292, 330)], ["Senate (100 members)", rng.randint(68, 80)], ["States that have ratified", have]])
        return _gov(rng, "How many more states must ratify the proposal before it becomes part of the Constitution?", 38 - have, [(26 - have if have < 26 else 50 - have, "Three fourths of the states are needed."), (34 - have if have < 34 else 45 - have, "Two thirds of the states can call for a convention; ratifying takes three fourths."), (50 - have, "Not every state is needed."), (38, "Take away the states that have already ratified.")],
                    f"Three fourths of 50 states is 38 (37.5, rounded up): 38 − {have} = {38 - have}.", stim, rank=False)
    stim = table("Votes for four proposed amendments. All 435 House members and all 100 senators voted; there are 50 states.", ["", "House", "Senate", "States"], show)
    if d == "medium":
        i = order.index(0)
        return _gov(rng, "Which proposal became part of the Constitution?", names[i], [(n, "It missed a two-thirds vote in one chamber." if r[2] is None else f"Only {r[2]} states ratified it, short of 38.") for n, r in zip(names, rows) if n != names[i]],
                    f"It takes two thirds of each chamber (290 and 67) and three fourths of the states (38). Only {names[i]} has all three.", stim)
    j = rng.choice([1, 2, 3])
    i = order.index(j)
    why = {1: "It fell short of two thirds in the House", 2: "It fell short of two thirds in the Senate", 3: "It fell short of three fourths of the states"}
    return _gov(rng, f"Why did {names[i]} fail?", why[j], [(w, "Check the vote at that stage against the share it needs.") for k, w in why.items() if k != j] + [("The president refused to sign it", "The president has no formal part in amending the Constitution.")],
                f"The House needs 290, the Senate 67 and the states 38. {names[i]} had {rows[i][0]} and {rows[i][1]}" + (f", then {rows[i][2]} states." if rows[i][2] else ", so it was never sent to the states."), stim)


# =================================================================== Human Geography

def _half(v, r, right_v, right_r, fact, means):
    """The note on a wrong option of a two-by-two (both_ways): which half is wrong, and what the data show."""
    if v == right_v:
        return f"The first half is right, but not the second: {fact}."
    if r == right_r:
        return f"The second half is right, but it points to {means}."
    return f"{fact[0].upper()}{fact[1:]}, which points to {means}."


LANDS = ["Country A", "Country B", "Country C", "Country D", "Country E"]      # the exam has five choices


def vital_rates(rng, d):
    prof = {1: (rng.randint(40, 45), rng.randint(33, 38)), 2: (rng.randint(36, 44), rng.randint(9, 14)), 3: (rng.randint(18, 24), rng.randint(6, 8)), 4: (rng.randint(11, 13), rng.randint(9, 11)), 5: (rng.randint(7, 8), rng.randint(12, 14))}
    order = rng.sample([1, 2, 3, 4, 5], 5)
    rows = [prof[s] for s in order]
    stim = table("Births and deaths per 1,000 people in a year, in five populations past and present", ["", "Birth rate", "Death rate"], [[n, b, m] for n, (b, m) in zip(LANDS, rows)])
    rate = lambda i: (rows[i][0] - rows[i][1]) / 10
    i = rng.randrange(5)
    f = lambda v: f"{dec(v, 1)}%".replace("-", "−")
    if d == "easy":
        return _hug(rng, f"What is the rate of natural increase of {LANDS[i]}?", f(rate(i)), [(f(rate(i) * 10), "Rates per 1,000 must be divided by 10 to give a percent."), (f((rows[i][0] + rows[i][1]) / 10), "Subtract the death rate; do not add it."), (f(-rate(i)) if rate(i) else "1%", "Subtract deaths from births, not the other way around.")] + [(f(rate(j)), f"That is {LANDS[j]}.") for j in range(5) if j != i],
                    f"({rows[i][0]} − {rows[i][1]}) ÷ 10 = {f(rate(i))}.", stim, rank=False)
    if d == "medium":
        r = rate(i)
        if r < 0.5:
            raise Degenerate
        t = 70 / r
        return _hug(rng, f"At its present rate of natural increase, about how many years would the population of {LANDS[i]} take to double? (Divide 70 by the percent rate.)", f"{dec(t, 0)} years",
                    [(f"{dec(70 / (r * 10), 0)} years", "Change the rate to a percent first."), (f"{dec(70 / (rows[i][0] / 10), 0)} years", "Use the natural increase, not the birth rate."), (f"{dec(t * 2, 0)} years", "Check the division."), (f"{dec(t / 2, 0)} years", "Check the division."), (f"{dec(r * 70, 0)} years", "Divide 70 by the rate; do not multiply.")],
                    f"The rate is {f(r)}, and 70 ÷ {dec(r, 1)} is about {dec(t, 0)}.", stim)
    s = order[i]
    say = {1: "Stage 1: birth and death rates both high", 2: "Stage 2: high birth rate, death rate already low", 3: "Stage 3: birth rate falling, death rate low", 4: "Stage 4: birth and death rates both low", 5: "Stage 5: more deaths than births"}
    return _hug(rng, f"In which stage of the demographic transition is {LANDS[i]}?", say[s], [(v, {1: "In stage 1 deaths nearly match births at a high level.", 2: "In stage 2 the death rate has dropped and the birth rate has not.", 3: "In stage 3 the birth rate is on its way down, below about 30 but not yet low.", 4: "In stage 4 both rates are low and close together, with births still at least equal to deaths.", 5: "In stage 5 deaths outnumber births."}[k]) for k, v in say.items() if k != s],
                f"Its birth rate is {rows[i][0]} and its death rate {rows[i][1]}. " + {1: "Both are high, so the population hardly grows.", 2: "Deaths have fallen and births have not, so it grows fast.", 3: "Births have begun to follow deaths downward, and growth is slowing.",
                                                                                      4: "Both are low, so the population changes little.", 5: "More people die than are born, so without migration it shrinks."}[s], stim)


def age_structure(rng, d):
    kinds = {"growing fast": [44, 28, 16, 8, 4], "growing slowly": [22, 21, 21, 20, 16], "shrinking": [12, 15, 20, 25, 28]}
    bands = ["0–14", "15–29", "30–44", "45–59", "60+"]
    if d != "medium":
        k = rng.choice(list(kinds))
        v = [x + e for x, e in zip(kinds[k], rng.choice([[1, 0, -1, 1, -1], [-1, 1, 0, -1, 1], [0, 0, 0, 0, 0], [2, -1, -1, 0, 0], [-2, 0, 1, 1, 0]]))]
        stim = F.stimulus(F.bar_chart("Population of a country by age (%)", "Age", "Share (%)", bands, v, y=(0, 50, 10), show_values=True))
        if d == "easy":
            shape = {"growing fast": "Then the youngest group would be by far the largest.", "growing slowly": "Then the groups would be about equal in size.", "shrinking": "Then the younger groups would be smaller than the older ones."}
            say = {"growing fast": "It will grow rapidly for decades", "growing slowly": "It will stay about the same size", "shrinking": "It will grow older and then shrink"}
            return _hug(rng, "If there is little migration, what will most likely happen to this population?", say[k], [(o, shape[q]) for q, o in say.items() if q != k] + [("It will double within ten years", "No human population grows that fast without migration."), ("It will grow younger as its oldest group dies out", "The next group takes the place of the oldest; only more births make a population younger.")],
                        {"growing fast": "Each age group is larger than the one above it, so many more people will soon reach the age of having children.", "growing slowly": "The groups are nearly equal, so each generation about replaces the last.", "shrinking": "Each younger group is smaller than the one above it, so there will be fewer parents and more old people."}[k], stim)
        need = {"growing fast": "More schools and more places in maternity wards", "shrinking": "More money for pensions and care of the old"}
        if k not in need:
            raise Degenerate
        opts = {**need, "x": "Fewer jobs for young adults in ten years' time" if k == "growing fast" else "More playgrounds and larger primary schools", "y": "Tighter limits on the number of retirement homes", "z": "Cash for couples who have a third child" if k == "growing fast" else "Campaigns that ask couples to have fewer children"}
        young = k == "growing fast"
        note = {"growing fast": "That is what a country with many children needs. Here children are the smallest group.", "shrinking": "That is what a country with many old people needs. Here they are the smallest group.",
                "x": "Many young people are about to look for work, so more jobs will be needed, not fewer." if young else "There are fewer children in each new group, so schools will have places to spare.",
                "y": "Few people here are old, so this is not a pressing matter." if young else "The number of old people is growing, so more homes for them will be needed.",
                "z": "Births are already high. Such payments are made where they are low." if young else "Births are already low. Such campaigns are run where they are high."}
        return _hug(rng, "Which demand on the government is this age structure most likely to create first?", need[k], [(o, note[q]) for q, o in opts.items() if q != k and o != need[k]],
                    f"The largest group is {bands[v.index(max(v))]}, {max(v)}% of the population. " + ("Children need schools and clinics now, before they need anything else." if young else "People of that age draw pensions and need more care."), stim)
    young, old = rng.choice([(40, 4), (36, 4), (30, 8), (20, 14), (18, 16), (15, 21), (14, 24), (26, 7), (24, 12), (42, 3)])
    work = 100 - young - old
    i = rng.randrange(3)
    rows = [[young, work, old]]
    while len(rows) < 3:
        y, o = rng.choice([(38, 5), (33, 6), (28, 9), (22, 13), (19, 17), (16, 20), (13, 25)])
        if [y, 100 - y - o, o] not in rows and abs((y + o) - (young + old)) > 1:
            rows.append([y, 100 - y - o, o])
    rng.shuffle(rows)
    y, w, o = rows[i]
    stim = table("Population by age (%)", ["", "0–14", "15–64", "65+"], [[n, *r] for n, r in zip(LANDS, rows)])
    r = round((y + o) / w * 100)
    return _hug(rng, f"The dependency ratio is the number of people under 15 or over 64 for every 100 people aged 15 to 64. What is it for {LANDS[i]}?", r, [(y + o, f"That is their share of the whole population; divide by the {w}% of working age."), (round(y / w * 100), "Count the people over 64 as well."), (round(o / w * 100), "Count the people under 15 as well."), (round(w / (y + o) * 100), "That is the ratio upside down.")],
                f"({y} + {o}) ÷ {w} × 100 is about {r}.", stim)


def migration_flows(rng, d):
    names = ["Northport", "Easton", "Weston", "Southfield", "Lakeview"]
    if d != "hard":
        rows = [[rng.randint(5, 40), rng.randint(5, 40), rng.choice([200, 250, 400, 500])] for _ in names]
        if len({a - b for a, b, _ in rows}) < 5 or any(a == b for a, b, _ in rows):
            raise Degenerate
        stim = table("People who moved in and out in one year (thousands)", ["City", "In", "Out", "Population"], [[n, *r] for n, r in zip(names, rows)])
        i = rng.randrange(5)
        a, b, p = rows[i]
        sg = lambda v: (f"+{dec(v, 1)}" if v > 0 else f"−{dec(-v, 1)}" if v < 0 else "0")
        if d == "easy":
            return _hug(rng, f"What was the net migration of {names[i]}?", f"{sg(a - b)} thousand", [(f"{sg(b - a)} thousand", "Take those who left away from those who arrived."), (f"{sg(a + b)} thousand", "Subtract; that is the total number of moves."), (f"{sg(a)} thousand", "Count those who left as well.")] + [(f"{sg(x - y)} thousand", f"That is {names[j]}.") for j, (x, y, _) in enumerate(rows) if j != i], f"{a} − {b} = {sg(a - b)}.", stim, rank=False)
        r = (a - b) / p * 1000
        return _hug(rng, f"What was the net migration rate of {names[i]}, per 1,000 people?", sg(r), [(sg(-r), "Take those who left away from those who arrived."), (sg(a - b), "Divide by the population and multiply by 1,000."), (sg((a + b) / p * 1000), "Subtract those who left; do not add them."), (sg(a / p * 1000), "Count those who left as well."), (sg(r / 10), "That is per 100 people.")], f"({a} − {b}) ÷ {p} × 1,000 = {sg(r)}.", stim, rank=False)
    pops = [rng.choice([1, 2, 3, 4, 6, 8]) for _ in names]
    dist = [rng.choice([1, 2, 3, 4]) for _ in names]
    pull = [p / q ** 2 for p, q in zip(pops, dist)]
    top = sorted(pull, reverse=True)
    if top[0] < top[1] * 1.25 or len(set(zip(pops, dist))) < 5 or (pops[pull.index(top[0])] == max(pops) and dist[pull.index(top[0])] == min(dist)):
        raise Degenerate
    k = pull.index(top[0])
    stim = table("Five cities that might attract migrants from Hill Town (population in millions, distance in hundreds of km)", ["City", "Population", "Distance"], [[n, p, q] for n, p, q in zip(names, pops, dist)])
    return _hug(rng, "The gravity model divides a city's population by the square of its distance. To which city does it predict the most migration from Hill Town?", names[k], [(names[i], f"{pops[i]} ÷ {dist[i]}² = {dec(pull[i])}, less than {dec(pull[k])}.") for i in range(5) if i != k],
                f"{pops[k]} ÷ {dist[k]}² = {dec(pull[k])}, the largest of the five. Size draws migrants, but distance counts twice over because it is squared.", stim)


def diffusion_table(rng, d):
    thing = rng.choice(["a coffee chain", "a new sport", "a clothing brand", "a style of music", "a kind of noodle shop"])
    kind = rng.choice(["contagious", "hierarchical"])
    towns = ["Ashby", "Brook", "Calder", "Dunmore", "Eskdale"]
    dist = rng.sample([20, 45, 80, 130, 190, 260, 340], 5)
    pop = rng.sample([8, 20, 55, 140, 320, 700, 1500], 5)
    key = dist if kind == "contagious" else [-p for p in pop]
    other = [-p for p in pop] if kind == "contagious" else dist
    rank = sorted(range(5), key=lambda i: key[i])
    if sum(sorted(range(5), key=lambda i: other[i])[j] == rank[j] for j in range(5)) > 1 or (dist.index(min(dist)) == pop.index(max(pop))):
        raise Degenerate
    year = [0] * 5
    y = 2001
    for i in rank:
        year[i] = y
        y += rng.choice([2, 3, 4])
    stim = table(f"When {thing} that began in Port City reached five towns (distance from Port City in km, people in thousands)", ["Town", "Distance", "People", "Year"], [[t, a, p, v] for t, a, p, v in zip(towns, dist, pop, year)])
    if d == "easy":
        return _hug(rng, "Which town was reached first?", towns[rank[0]], [(towns[i], f"It was reached in {year[i]}.") for i in rank[1:]], f"The earliest year in the table, {year[rank[0]]}, belongs to {towns[rank[0]]}.", stim)
    if d == "medium":
        return _hug(rng, "Which best describes the order in which the towns were reached?", "From the nearest to the farthest" if kind == "contagious" else "From the largest to the smallest", [(o, {"From the smallest to the largest": "The largest town was not reached last.", "From the farthest to the nearest": "The nearest town was not reached last.", "From the newest to the oldest town": "The table does not say how old the towns are.",
                    "From the largest to the smallest": "In order of year, the sizes go up and down.", "From the nearest to the farthest": "In order of year, the distances go up and down."}[o]) for o in ("From the nearest to the farthest", "From the largest to the smallest", "From the farthest to the nearest", "From the smallest to the largest", "From the newest to the oldest town") if o != ("From the nearest to the farthest" if kind == "contagious" else "From the largest to the smallest")],
                    "In order of year: " + ", ".join(f"{towns[i]} ({dist[i]} km, {pop[i]} thousand)" for i in rank) + ".", stim)
    a, b = "nearer towns were reached before farther ones", "larger towns were reached before smaller ones"
    right, wrong = both_ways(["Contagious diffusion", "Hierarchical diffusion"], [a, b], "Contagious diffusion" if kind == "contagious" else "Hierarchical diffusion", a if kind == "contagious" else b, lambda v, r: _half(v, r, "Contagious diffusion" if kind == "contagious" else "Hierarchical diffusion", a if kind == "contagious" else b,
                                              "in order of year, the distances rise from town to town" if kind == "contagious" else "in order of year, the towns get smaller and smaller", f"{kind} diffusion"))
    wrong.append(("Relocation diffusion, because people moved from town to town and took it along", "The table tells when the towns were reached. It says nothing of people who moved."))
    return _hug(rng, "Which kind of diffusion does the table show?", right, wrong, "Contagious diffusion spreads outward from neighbor to neighbor; hierarchical diffusion moves down from large places to small ones. " + ("Here distance sets the order." if kind == "contagious" else "Here size sets the order."), stim)


def languages(rng, d):
    names = ["Arvan", "Belic", "Corsa", "Dunish", "Esmar"]
    first = rng.sample([2, 5, 9, 14, 22, 30, 41], 5)
    second = rng.sample([1, 3, 4, 6, 8], 4) + [rng.choice([28, 35, 44])]
    rng.shuffle(second)
    if first.index(max(first)) == second.index(max(second)):
        raise Degenerate
    kids = rng.sample([6, 34, 41, 47, 52], 5)
    if d == "hard":
        stim = table("Languages of a country: first-language speakers (millions), and the share of their children who learn it at home (%)", ["Language", "Speakers", "Children (%)"], [[n, a, k] for n, a, k in zip(names, first, kids)])
        i = kids.index(6)
        if first[i] == min(first):
            raise Degenerate
        return _hug(rng, "Which language is most at risk of dying out in the long run?", names[i], [(n, "Children are still learning it at home in good numbers." if first[j] != min(first) else "It has the fewest speakers today, but children are still learning it at home.") for j, n in enumerate(names) if j != i],
                    f"A language lives on through children. Only {kids[i]}% learn {names[i]} at home, though it has {first[i]} million speakers now. A small number of speakers alone is not the best sign.", stim)
    stim = table("Millions of people who speak each language of a country as a first or a second language", ["Language", "First", "Second"], [[n, a, b] for n, a, b in zip(names, first, second)])
    i = second.index(max(second))
    if d == "medium":
        return _hug(rng, "Which language most likely serves as a lingua franca?", names[i], [(n, "Few people learn it in addition to their own language." + (" It has the most native speakers, which is not the same thing." if first[j] == max(first) else "")) for j, n in enumerate(names) if j != i],
                    f"A lingua franca is a common language between people with different first languages, so it has many second-language speakers. {names[i]} has {second[i]} million.", stim)
    k = rng.randrange(5)
    return _hug(rng, f"How many people in all speak {names[k]}?", f"{first[k] + second[k]} million", [(f"{first[k]} million", "Add those who speak it as a second language."), (f"{second[k]} million", "Add those who speak it as a first language."), (f"{abs(first[k] - second[k])} million", "Add the two columns; do not subtract.")] + [(f"{first[j] + second[j]} million", f"That is {names[j]}.") for j in range(5) if j != k],
                f"{first[k]} + {second[k]} = {first[k] + second[k]}.", stim)


def bid_rent(rng, d):
    """Rent that three uses of farmland can pay at each distance from the market."""
    a0, b0, c0 = rng.choice([100, 90]), rng.choice([60, 65]), rng.choice([30, 25])
    sa, sb, sc = rng.choice([8, 9, 10]), rng.choice([3, 3.5]), rng.choice([0.5, 1])
    uses = [("Dairy and vegetables", a0, sa), ("Grain", b0, sb), ("Ranching", c0, sc)]
    rent = lambda u, x: max(0, u[1] - u[2] * x)
    stim = F.stimulus(F.graph("Rent that farmers can pay, by distance from the market", "Distance (km)", "Rent ($ per hectare)", (0, 20, 4), (0, 100, 20),
                              lines=[F.line(n, [(0, r), (min(20, r / s), max(0, r - s * min(20, r / s)))]) if n == uses[0][0] else F.line(n, [(0, r), (min(20, r / s), max(0, r - s * min(20, r / s)))], style="dashed" if n == "Grain" else "dotted") for n, r, s in uses], legend=True))
    best = lambda x: max(uses, key=lambda u: rent(u, x))[0]
    cross = [(a0 - b0) / (sa - sb), (b0 - c0) / (sb - sc)]
    if not cross[0] + 3 < cross[1] < 18:
        raise Degenerate
    if d == "easy":
        x = rng.choice([v for v in range(1, 21) if min(abs(v - c) for c in cross) > 1.2])
        return _hug(rng, f"Which use of the land will most likely be found {x} km from the market?", best(x), [(u[0], "Its line is not the highest at that distance.") for u in uses if u[0] != best(x)] + [("None, since no use can pay any rent there", "At least one line is still above zero."), ("All three side by side, since each can pay some rent", "The land goes to the one use that can pay the most.")],
                    f"Land goes to whoever can pay the most. At {x} km the highest line is {best(x).lower()}.", stim)
    if d == "medium":
        i = rng.randrange(2)
        pair = (uses[0][0], uses[1][0]) if i == 0 else (uses[1][0], uses[2][0])
        return _hug(rng, f"At about what distance does the use of the land change from {pair[0].lower()} to {pair[1].lower()}?", f"{dec(cross[i], 0)} km", [(f"{dec(cross[1 - i], 0)} km", "That is where another pair of lines cross."), (f"{dec(uses[0][1] / uses[0][2], 0)} km", "That is where dairy and vegetables can pay nothing at all."), ("20 km", "That is the edge of the graph."), ("0 km", "That is the market itself.")],
                    f"The change comes where the two lines cross, at about {dec(cross[i], 0)} km.", stim, rank=False)
    if rng.random() < 0.5:
        cheap = rng.random() < 0.5
        out, down = "Farther from the market, because its line would fall less steeply", "Closer to the market, because its line would fall more steeply"
        right = out if cheap else down
        return _hug(rng, f"Suppose that moving dairy goods and vegetables became much {'cheaper' if cheap else 'more expensive'}, and nothing else changed. Where would the outer edge of the zone for dairy and vegetables move?", right,
                    [(o, "Cost of transport sets how fast a line falls with distance. The edge is where that line meets the line for grain.") for o in
                     (out, down, "Farther from the market, because its line would fall more steeply", "Closer to the market, because its line would fall less steeply") if o != right] + [("Nowhere, because the rent that grain can pay has not changed", "The edge is where two lines meet, so it moves when either line does.")],
                    f"With {'cheaper' if cheap else 'more expensive'} transport each kilometer costs {'less' if cheap else 'more'}, so the line falls {'less' if cheap else 'more'} steeply and meets the line for grain {'farther out' if cheap else 'closer in'}.", stim)
    who, why = rng.choice([("Dairy and vegetables", "They spoil quickly and cost much to carry"), ("Ranching", "It needs a great deal of cheap land, and animals can be moved easily")])
    steep = who.startswith("Dairy")
    opts = ["They spoil quickly and cost much to carry", "It needs a great deal of cheap land, and animals can be moved easily", "It can be done only where the soil is richest", "It is protected from competition by the government", "It is done on the largest farms, which can bargain for a lower rent"]
    note = dict(zip(opts, ["That would make the line fall fast with distance, not slowly.", "That would make distance matter little, and the line would be flat.", "The model assumes the same soil everywhere.", "The model leaves governments out.", "The model says nothing about the size of farms. What counts is the cost of reaching the market."]))
    return _hug(rng, f"In von Thünen's model, why is the line for {who.lower()} {'the steepest' if steep else 'the flattest'}?", why, [(o, note[o]) for o in opts if o != why],
                ("A steep line means that each extra kilometer cuts deeply into profit. Fresh milk and vegetables must reach the market fast." if steep else "A flat line means that distance hardly matters. Ranchers can pay little anywhere, so they take the land no one else will rent."), stim)


def city_ranks(rng, d):
    top = rng.choice([1200, 2400, 3600, 6000])
    if d == "easy":
        r = rng.choice([2, 3, 4, 5, 6])
        stim = table("The largest city of a country", ["Rank", "Population (thousands)"], [[1, f"{top:,}"]])
        return _hug(rng, f"By the rank-size rule, about how many people should live in the country's city of rank {r}?", f"{top // r:,} thousand", [(f"{top - r * 100:,} thousand", "Divide by the rank; do not subtract."), (f"{top // (r * r):,} thousand", "Divide by the rank once."), (f"{top // (r + 1):,} thousand", "That is the next city down."), (f"{top // (r - 1):,} thousand", "That is the city above it."), (f"{top // r * 2:,} thousand", "That is twice what the rule gives."), (f"{top // r * 10:,} thousand", "That is ten times what the rule gives.")],
                    f"The rule divides the largest city's population by the rank: {top:,} ÷ {r} = {top // r:,}.", stim)
    countries = LANDS[:]
    prim = rng.randrange(5)
    rows = []
    for i in range(5):
        t = rng.choice([1200, 1800, 2400, 3000, 4800])
        near = lambda k: round(t / k * rng.uniform(0.93, 1.07) / 10) * 10
        if i == prim:
            rows.append([t, round(t * rng.uniform(0.10, 0.18) / 10) * 10, round(t * rng.uniform(0.07, 0.09) / 10) * 10])
        else:
            rows.append([t, round(t / 2 * rng.uniform(1.02, 1.12) / 10) * 10, near(3)])       # never more than twice: that would be a primate city
    if d == "medium":
        stim = table("Populations of the three largest cities (thousands)", ["", "First", "Second", "Third"], [[n, *(f"{v:,}" for v in r)] for n, r in zip(countries, rows)])
        return _hug(rng, "Which country has a primate city?", countries[prim], [(c, f"Its largest city is only about {dec(r[0] / r[1], 1)} times the size of its second.") for j, (c, r) in enumerate(zip(countries, rows)) if j != prim],
                    f"A primate city is more than twice the size of the next one. In {countries[prim]} the largest is about {dec(rows[prim][0] / rows[prim][1], 0)} times the second.", stim)
    is_p = rng.random() < 0.5
    r = rows[prim] if is_p else rows[(prim + 1) % 5]
    stim = table("The three largest cities of a country (thousands)", ["Rank", "Population"], [[i + 1, f"{v:,}"] for i, v in enumerate(r)])
    a, b = "services and jobs are concentrated in that one city", "services and jobs are spread more evenly"
    right, wrong = both_ways(["It has a primate city", "It follows the rank-size rule"], [a, b], "It has a primate city" if is_p else "It follows the rank-size rule", a if is_p else b, lambda v, q: _half(v, q, "It has a primate city" if is_p else "It follows the rank-size rule", a if is_p else b, f"the first city is about {dec(r[0] / r[1], 1)} times as large as the second", "a primate city" if is_p else "the rank-size rule"))
    wrong.append(("It follows neither pattern, because its people live almost entirely in villages", "The three sizes fit one of the two patterns closely, and the table says nothing of villages."))
    fix = lambda s: s.replace(", because", ", which suggests that")
    return _hug(rng, "What does the table suggest about this country?", fix(right), [(fix(o), n) for o, n in wrong], f"The second city is about {dec(r[1] / r[0] * 100, 0)}% of the first and the third about {dec(r[2] / r[0] * 100, 0)}%. " + ("One city towers over the rest." if is_p else "That is close to one half and one third."), stim)


def development_table(rng, d):
    prof = [[rng.randint(45, 62), rng.choice([1.4, 1.6, 1.7]), rng.randint(1, 3), rng.randint(97, 99)], [rng.randint(20, 28), rng.choice([1.8, 1.9, 2.0]), rng.randint(6, 10), rng.randint(94, 96)],
            [rng.randint(13, 16), rng.choice([2.2, 2.3, 2.4]), rng.randint(14, 18), rng.randint(90, 92)],
            [rng.randint(6, 11), rng.choice([2.9, 3.1, 3.3]), rng.randint(24, 36), rng.randint(78, 88)], [rng.randint(1, 3), rng.choice([4.6, 5.0, 5.4]), rng.randint(58, 72), rng.randint(42, 60)]]
    order = rng.sample(range(5), 5)
    rows = [prof[i] for i in order]
    heads = ["", "Income", "Births", "Farm", "Read"]
    key = "income per person ($ thousands), births per woman, workers in farming (%) and adults who can read (%)"
    if d == "easy":
        stim = table(f"Countries A to E: {key}", heads, [[n[-1], *r] for n, r in zip(LANDS, rows)])
        want, k = rng.choice([("most", 0), ("least", 4)])
        i = order.index(k)
        return _hug(rng, f"Which country is most likely the {want} developed?", LANDS[i], [(LANDS[j], f"Its income is ${rows[j][0]} thousand, and {rows[j][2]}% of its workers farm. In {LANDS[i]} the figures are ${rows[i][0]} thousand and {rows[i][2]}%.") for j in range(5) if j != i],
                    f"{LANDS[i]} has the {'highest' if k == 0 else 'lowest'} income and literacy and the {'lowest' if k == 0 else 'highest'} share of workers in farming.", stim)
    if d == "medium":
        col = rng.choice([1, 2])
        hide = order.index(rng.choice([3, 4]))               # the richer countries are too alike to tell apart
        shown = [[n[-1], *("?" if (j == col and i == hide) else v for j, v in enumerate(r))] for i, (n, r) in enumerate(zip(LANDS, rows))]
        stim = table(f"Countries A to E, with one value missing: {key}", heads, shown)
        val = rows[hide][col]
        unit = "%" if col == 2 else " children"
        return _hug(rng, f"Which is the most likely value for the missing number for {LANDS[hide]}?", f"{val}{unit}", [(f"{p[col]}{unit}", f"That goes with an income of about ${p[0]} thousand, as in {LANDS[order.index(q)]}.") for q, p in enumerate(prof) if p[col] != val],
                    f"{LANDS[hide]} has an income of ${rows[hide][0]} thousand and {rows[hide][3]}% literacy. Countries like it have " + (f"about {val} children per woman." if col == 1 else f"about {val}% of workers in farming."), stim, rank=False)
    i = order.index(rng.choice([1, 2]))
    nat = rows[i][0]
    parts = [nat * 2 + rng.randint(0, 3), max(1, nat // 2), max(1, nat // 3)]
    if len(set(parts)) < 3:
        raise Degenerate
    stim = table("Income per person in one country ($ thousands)", ["Area", "Income"], [["Whole country", nat], ["Capital region", parts[0]], ["Northern region", parts[1]], ["Southern region", parts[2]]])
    right, wrong = both_ways(["The national figure hides wide differences", "The national figure describes every region well"], ["the regions differ far more than the average suggests", "the regions all lie close to the average"], "The national figure hides wide differences", "the regions differ far more than the average suggests",
                             lambda v, r: ("The first half is right, but the regions are far from the average." if v.endswith("differences") else "The second half is right, and it means that the national figure describes no region well." if "far more" in r else f"The regions run from ${min(parts)} to ${max(parts)} thousand, far from the average of ${nat} thousand."))
    wrong.append(("The regional figures cannot be right, because they do not add up to the national figure", "An average is not a sum: some regions lie above it and others below."))
    if rng.random() < 0.5:
        return _hug(rng, "A company wants to open shops for well-off customers. At which scale should it study income, and why?", "By region, since the national average fits none of the regions well", [("By region, since every region has the same income", "The regions differ widely."), ("Nationally, since the national average fits every region well", "No region is close to it."), ("Nationally, since regions cannot be compared with one another", "The table compares them."), ("By continent, since countries near one another have similar incomes", "That is a coarser scale still, and it would hide even more.")],
                    f"The country averages ${nat} thousand, but its regions run from ${min(parts)} to ${max(parts)} thousand. The scale of analysis changes the picture.", stim)
    return _hug(rng, "What does the table show about the scale of analysis?", right, wrong, f"The country averages ${nat} thousand; its regions run from ${min(parts)} to ${max(parts)} thousand.", stim)


def job_sectors(rng, d):
    names = LANDS
    prof = {"farming": [rng.randint(55, 70), rng.randint(8, 14)], "between": [rng.randint(28, 36), rng.randint(22, 27)], "nearly": [rng.randint(5, 8), rng.randint(26, 30)], "factory": [rng.randint(12, 20), rng.randint(38, 46)], "service": [rng.randint(1, 4), rng.randint(16, 22)]}
    order = rng.sample(list(prof), 5)
    rows = [[*prof[k], 100 - sum(prof[k])] for k in order]
    if d == "easy":
        stim = table("Workers in Countries A to E, by sector (%)", ["", "Primary", "Secondary", "Tertiary"], [[n[-1], *r] for n, r in zip(names, rows)])
        what, k = rng.choice([("a newly industrialized country whose factories supply the world", "factory"), ("a post-industrial economy of offices, shops and hospitals", "service"), ("a rural country where most families farm", "farming")])
        i = order.index(k)
        return _hug(rng, f"Which is most likely {what}?", names[i], [(names[j], f"There {rows[j][0]}% of workers are in the primary sector, {rows[j][1]}% in the secondary and {rows[j][2]}% in the tertiary.") for j in range(5) if j != i],
                    f"In {names[i]}, {rows[i][0]}% work in the primary sector, {rows[i][1]}% in the secondary and {rows[i][2]}% in the tertiary. " + {"farming": "No other country has so many in farming.", "factory": "No other country has so many in manufacturing.", "service": "No other country has so many in services."}[k], stim)
    if d == "medium":
        a = [rng.randint(6, 12), rng.randint(36, 44)]
        b = [rng.randint(2, 4), rng.randint(14, 20)]
        fwd = rng.random() < 0.5
        r1, r2 = [*a, 100 - sum(a)], [*b, 100 - sum(b)]
        if not fwd:
            r1 = [rng.randint(56, 68), rng.randint(8, 12)]
            r1.append(100 - sum(r1))
            r2 = [*a, 100 - sum(a)]
        stim = table("Workers in one country, by sector (%)", ["", "Primary", "Secondary", "Tertiary"], [["1970", *r1], ["2020", *r2]])
        right = "Deindustrialization" if fwd else "Industrialization"
        return _hug(rng, "Which process does the table show?", right, [(o, f"Then the share of workers in the secondary sector would have {'fallen' if o == 'Deindustrialization' else 'risen'}. It {'rose' if o == 'Deindustrialization' else 'fell'} from {r1[1]}% to {r2[1]}%.") for o in ("Deindustrialization", "Industrialization") if o != right] + [("Counterurbanization", "The table gives kinds of work, not where people live."), ("Subsistence farming", "That is a way of farming, not a change over time."), ("Agglomeration", "That is the clustering of firms in one place, and the table names no places.")],
                    f"The secondary sector, manufacturing, went from {r1[1]}% to {r2[1]}% of workers.", stim)
    raw, out = rng.choice([(10, 2), (8, 3), (6, 1), (2, 6), (1, 5), (3, 8)])
    km = rng.choice([100, 200])
    losing = raw > out
    src, stuff, made = ("mine", "ore", "metal") if losing else ("supplier", "syrup", "soft drinks")      # the drinks are mostly water, which is found everywhere
    stim = table("Moving one day's materials and products", ["", "Tons"], [[f"{stuff.capitalize()}, from the {src}", raw], [f"{made.capitalize()}, to the market", out]])
    if rng.random() < 0.4:
        cost = lambda x: raw * x + out * (km - x)
        best = 0 if losing else km
        val = cost(best)
        return _hug(rng, f"The {src} and the market are {km} km apart, and moving one ton one kilometer costs $1. What is the lowest possible daily cost of transport for a factory at the {src}, at the market or halfway between?", f"${val:,}", [(f"${cost(km - best):,}", "That is the cost at the other end."), (f"${cost(km // 2):,}", "That is the cost halfway between."), (f"${(raw + out) * km:,}", "Only one of the two loads must travel the whole way."), (f"${abs(raw - out) * km:,}", "Add up the ton-kilometers; do not subtract them.")],
                    f"At the {'mine' if losing else 'market'} only the {made if losing else stuff} must be moved: {count(min(raw, out), 'tons')} × {km} km = ${val:,}.", stim)
    a, b = "the product weighs less than the material it is made from", "the product weighs more than the material it is made from"
    right, wrong = both_ways([f"Near the {src}", "Near the market"], [a, b], f"Near the {src}" if losing else "Near the market", a if losing else b, lambda v, r: _half(v, r, "Near the mine" if losing else "Near the market", a if losing else b, f"{count(raw, 'tons')} of {stuff} {'makes' if raw == 1 else 'make'} {count(out, 'tons')} of {made}", "a site near the mine" if losing else "a site near the market"))
    wrong.append(("Halfway between them, because the two loads then travel the same distance", "Equal distances do not make the cost least when one load is heavier than the other."))
    return _hug(rng, "By Weber's least cost theory, where should the factory be built?", right, wrong, ("This is a bulk-reducing industry: it costs less to ship the light metal than the heavy ore." if losing else "This is a bulk-gaining industry: water is added at the factory, so the heavy drinks should travel as short a way as possible."), stim)


def scale_and_density(rng, d):
    """Arithmetic, physiological and agricultural density."""
    names = LANDS
    rows = []
    for density in rng.sample([20, 40, 50, 80, 100, 150], 5):
        area = rng.choice([100, 200, 400, 500])
        farm = area * rng.choice([5, 10, 20, 25, 40, 50]) // 100
        pop = area * density
        farmers = pop * rng.choice([5, 10, 20, 40]) // 100
        rows.append((pop, area, farm, farmers))
    ar, ph = [r[0] / r[1] for r in rows], [r[0] / r[2] for r in rows]
    comma = lambda v: f"{round(v):,}"
    if len(set(ar)) < 5 or len(set(ph)) < 5 or any(v != int(v) for v in ph):
        raise Degenerate
    stim = table("Countries A to E: people and farmers (thousands), land and the part of it that is farmland (thousands of km²)", ["", "People", "Land", "Farmed", "Farmers"], [[n[-1], *(f"{v:,}" for v in r)] for n, r in zip(names, rows)])
    i = rng.randrange(5)
    p, a, f, w = rows[i]
    if d == "easy":
        return _hug(rng, f"What is the arithmetic density of {names[i]}, in people per km²?", comma(p / a), [(comma(p / f), "That divides by farmland only: the physiological density."), (dec(w / f, 1), "That is farmers on farmland: the agricultural density."), *((comma(ar[(i + k) % 5]), f"That is {names[(i + k) % 5]}.") for k in (1, 2, 3, 4))], f"{p:,} ÷ {a:,} = {comma(p / a)}.", stim, rank=False)
    if d == "medium":
        return _hug(rng, f"What is the physiological density of {names[i]}, in people per km² of farmland?", comma(p / f), [(comma(p / a), "That divides by all of the land: the arithmetic density."), (dec(w / f, 1), "That counts farmers only: the agricultural density."), *((comma(ph[(i + k) % 5]), f"That is {names[(i + k) % 5]}.") for k in (1, 2, 3, 4))], f"{p:,} ÷ {f:,} = {comma(p / f)}.", stim, rank=False)
    k = ph.index(max(ph))
    if ar.index(max(ar)) == k:
        raise Degenerate
    return _hug(rng, "In which country does the population press hardest on the land that can feed it?", names[k], [(names[j], f"It has {comma(ph[j])} people for each km² of farmland, fewer than {comma(ph[k])}." + (" Its arithmetic density is the highest, but much of its land can be farmed." if j == ar.index(max(ar)) else "")) for j in range(5) if j != k],
                f"Physiological density, people per km² of farmland, is the measure to use: {', '.join(comma(v) for v in ph)}.", stim)


def hug_districts(rng, d):
    def five(rng, prompt, right, wrong, why, stim, **kw):
        """A fifth choice for the course that has five."""
        if d == "medium":
            votes, seats = right.split(" of votes and ")
            wrong = [*wrong, (f"{votes} of votes and {100 - int(seats.split('%')[0])}% of seats", "Those are Party X's votes but Party Y's seats.")]
        if d == "hard":
            fact = f"Party X wins {sum(float(x[1]) > 50 for x in stim['table']['rows'])} of the five districts, " + ("those by a landslide" if "packed" in right else "with about the same losing share in each")
            wrong = [(o, _half("packed" in o, "crowded" in o, "packed" in right, "crowded" in right, fact, "packing" if "packed" in right else "cracking")) for o, _ in wrong]
            wrong = [*wrong, ("Party X has been left out: its districts hold more voters than those of Party Y", "The caption says that the five districts have equal numbers of voters.")]
        return _hug(rng, prompt, right, wrong, why, stim, **kw)
    return districts(rng, d, five)


course("apgov", ("gov_foundations", amendments, 5), ("gov_federalism", grants, 5), ("gov_congress", congress_math, 6), ("gov_congress", districts, 5), ("gov_presidency", approval, 5), ("gov_judiciary", court_votes, 5),
       ("gov_ideology", polls, 6), ("gov_participation", turnout, 6), ("gov_elections", electoral_votes, 6))
course("aphug", ("hug_population", scale_and_density, 4), ("hug_population", vital_rates, 6), ("hug_population", age_structure, 4), ("hug_migration", migration_flows, 5), ("hug_culture", diffusion_table, 5), ("hug_language_religion", languages, 5),
       ("hug_political", hug_districts, 5), ("hug_agriculture", bid_rent, 5), ("hug_urban", city_ranks, 5), ("hug_development", development_table, 5), ("hug_industry", job_sectors, 5))
