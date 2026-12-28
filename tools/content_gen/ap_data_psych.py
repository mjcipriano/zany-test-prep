"""AP Psychology questions on data: studies, scores, scatterplots and curves. See ap_data.py."""
from __future__ import annotations

import math
import statistics

from . import figures as F
from .ap_core import Degenerate, dec, table
from .ap_data import ask, both_ways, course

TAGS = ["psychology"]


def _ask(rng, prompt, right, wrong, why, stim, **kw):
    return ask(rng, prompt, right, wrong, why, stim, tags=TAGS, **kw)


# ------------------------------------------------------------------- studies

# what was varied, the two groups, what was measured, its unit, a range for the lower mean, the gap,
# a factor that would confound the groups if people chose them, who took part
STUDIES = [
    ("the kind of break taken", ("Walk outdoors", "Phone break"), "errors on a proofreading task", "errors", (10, 14), 4, "how tired they already were", "office workers at one company"),
    ("background music", ("Silence", "Loud music"), "sentences recalled from a passage", "sentences", (9, 13), -4, "how much they like to study", "first-year students at one college"),
    ("the length of a nap", ("No nap", "20-minute nap"), "reaction time to a flashing light", "ms", (275, 310), -35, "how much they had slept the night before", "nurses on night shifts"),
    ("the format of a lesson", ("Lecture", "Practice quizzes"), "score on a test a week later", "points", (60, 72), 11, "how well they knew the subject", "tenth graders at one school"),
    ("the size of a plate", ("Small plate", "Large plate"), "pasta eaten at lunch", "grams", (230, 280), 60, "how hungry they were", "adults who answered an advertisement"),
    ("a daily breathing exercise", ("No exercise", "Breathing exercise"), "self-rated stress after a month", "points", (25, 31), -7, "how much spare time they had", "teachers in one district"),
    ("the wording of a request", ("Plain request", "Request with a reason"), "people who agreed to help", "people", (20, 28), 13, "how friendly they were to begin with", "shoppers at one mall"),
    ("caffeine", ("Decaf coffee", "Regular coffee"), "words recalled from a list", "words", (9, 13), 4, "how much coffee they usually drank", "volunteers aged 18 to 25"),
    ("the color of a room", ("White room", "Blue room"), "puzzles solved in ten minutes", "puzzles", (8, 12), 3, "how much they enjoy puzzles", "members of a puzzle club"),
    ("feedback on a task", ("No feedback", "Praise for effort"), "minutes spent on a hard problem", "minutes", (6, 10), 5, "how confident they were at the start", "fifth graders at one school"),
    ("the time of a class", ("8:00 a.m. class", "11:00 a.m. class"), "score on the final exam", "points", (68, 74), 7, "whether they were early risers", "students in one course"),
    ("a pet's presence", ("No dog", "Dog in the room"), "heart rate during a speech", "beats/min", (87, 95), -9, "how much they like animals", "graduate students in one program"),
]


def study_design(rng, d):
    iv, groups, dv, unit, (lo, hi), gap, confound, who = rng.choice(STUDIES)
    n = rng.choice([20, 25, 30, 40, 50])
    base = rng.randint(lo, hi)
    m = [base, base + gap]
    if gap > 0 and unit == "people":
        n = rng.choice([50, 60])
    chance = rng.random() < 0.5
    how = "A coin toss decided which group each person joined." if chance else "Each person chose which group to join."
    label = "People who agreed" if unit == "people" else f"Mean ({unit})"
    stim = table(f"Results: {dv} ({n} people in each group)", ["Group", label.replace("People who agreed", "Agreed")], [[g, x] for g, x in zip(groups, m)])
    intro = f"Researchers compared two groups of {who}: “{groups[0]}” and “{groups[1]}.” {how} "
    if d == "easy":
        ask_dv = rng.random() < 0.5
        right = dv if ask_dv else iv
        return _ask(rng, intro + f"What is the {'dependent' if ask_dv else 'independent'} variable?", right,
                    [(iv if ask_dv else dv, "That is the other variable: " + ("what the researchers varied." if ask_dv else "what the researchers measured.")),
                     (confound, "The researchers neither set nor measured this."), (f"the number of people in each group", "That is a detail of the design, the same for both groups."),
                     ("how the groups were formed", "That is part of the procedure, not a variable of the study.")],
                    (f"The dependent variable is what is measured: {dv}." if ask_dv else f"The independent variable is what differs between the groups by design: {iv}."), stim)
    if d == "medium":
        yes, no = "people were assigned to the groups by chance", "people chose their own groups"
        right, wrong = both_ways(["Yes", "No"], [yes, no], "Yes" if chance else "No", yes if chance else no,
                                 lambda v, r: "Read how the groups were formed. Only assignment by chance makes the groups alike at the start.")
        return _ask(rng, intro + f"The difference between the groups is statistically significant. Can the researchers conclude that {iv} caused the difference?", right, wrong,
                    ("Random assignment makes the groups alike on average before the study, so the difference can be put down to what was varied."
                     if chance else f"People who chose one group may already have differed from the others, for example in {confound}."), stim)
    if chance:
        return _ask(rng, intro + "Which is the most important limit on what this study shows?",
                    f"The results may not hold for people unlike the {who}",
                    [("The groups may have differed before the study in ways that people chose", "Chance decided the groups, so choice cannot explain the difference."),
                     ("The study has no dependent variable that can be compared across groups", f"The dependent variable is {dv}."),
                     ("The two groups had different numbers of people, so means cannot be compared", "The groups were the same size."),
                     ("The researchers did not vary anything, so there is no independent variable", f"They varied {iv}.")],
                    f"Random assignment supports a causal conclusion, but the people were not a random sample of any larger population: all were {who}.", stim)
    return _ask(rng, intro + "Which change would best allow the researchers to draw a conclusion about cause?", "Assign people to the two groups by chance",
                [("Let each person take part in the group they prefer", "That is what was done, and it lets the groups differ from the start."),
                 ("Survey twice as many people about their preferences", "A larger sample does not remove differences between groups that people chose."),
                 ("Leave out the people whose results were far from the mean", "Dropping results adds bias; it does not make the groups alike."),
                 ("Tell each group in advance what the study expects to find", "That would add an effect of expectations.")],
                f"Because people chose, the groups may differ in {confound}. Random assignment evens out such differences.", stim)


# ------------------------------------------------------------------- scores

def score_sets(rng, d):
    what = rng.choice(["Scores on a memory test", "Hours of sleep last week", "Anxiety ratings", "Friends named on a survey", "Minutes spent on a puzzle"])
    lo = {"Hours of sleep last week": 45, "Scores on a memory test": 10}.get(what, 4)
    if d == "easy":
        xs = sorted(rng.randint(lo, lo + 14) for _ in range(rng.choice([7, 9])))
        mode = statistics.multimode(xs)
        if len(mode) != 1:
            raise Degenerate
        mean, med, rg = sum(xs) / len(xs), xs[len(xs) // 2], xs[-1] - xs[0]
        shown = xs[:]
        rng.shuffle(shown)
        which = rng.choice(["median", "mode", "range"])
        val = {"median": med, "mode": mode[0], "range": rg}
        if len({med, mode[0], rg, round(mean, 1)}) < 4 or shown[len(xs) // 2] == med:
            raise Degenerate
        notes = {"median": "That is the median, the middle score in order.", "mode": "That is the mode, the most frequent score.", "range": "That is the range, highest minus lowest."}
        return _ask(rng, f"What is the {which} of these scores?", val[which],
                    [(v, notes[k]) for k, v in val.items() if k != which] + [(dec(mean, 1), "That is the mean."), (shown[len(xs) // 2], "Put the scores in order first.")],
                    f"In order: {', '.join(map(str, xs))}. The {which} is {val[which]}.",
                    table(what, ["Person", "Score"], [[i + 1, x] for i, x in enumerate(shown)]), rank=False)
    if d == "medium":
        xs = sorted(rng.randint(lo + 6, lo + 14) for _ in range(5))
        up = rng.random() < 0.5
        old = xs[-1] if up else xs[0]
        new_value = old + rng.choice([20, 25, 30, 35, 40]) if up else rng.randint(0, lo // 2)
        new = xs[:-1] + [new_value] if up else [new_value] + xs[1:]
        m0, m1, med = sum(xs) / 5, sum(new) / 5, xs[2]
        if xs.count(old) > 1:
            raise Degenerate
        moves = lambda w: f"The mean {w}"
        options = [f"{moves(w)}{tail}" for w in ("rises", "falls") for tail in (" and the median stays the same", f" and the median {w} as well")]
        word = "rises" if up else "falls"
        right = f"The mean {word} and the median stays the same"
        shown = xs[:]
        rng.shuffle(shown)
        return _ask(rng, f"The {'highest' if up else 'lowest'} score, {old}, was recorded by mistake and should have been {new_value}. What happens when it is corrected?", right,
                    [(o, "Work out both measures with the old and the new score.") for o in options if o != right],
                    f"The mean goes from {dec(m0, 1)} to {dec(m1, 1)}. The middle score stays {med}, because the order of the others does not change.",
                    table(what, ["Person", "Score"], [[i + 1, x] for i, x in enumerate(shown)]))
    skew = rng.choice(["positively", "negatively"])
    base = rng.choice([[10, 8, 5, 3, 2, 1], [12, 9, 6, 3, 1, 1], [9, 11, 6, 4, 2, 1], [14, 8, 4, 2, 1, 1], [8, 12, 7, 4, 2, 1]])
    counts = base if skew == "positively" else base[::-1]
    w = rng.choice([5, 10])
    edges = [i * w for i in range(7)]
    stim = F.stimulus(F.histogram(what, "Score", "Number of people", edges, counts))
    right, wrong = both_ways(["It is positively skewed", "It is negatively skewed"], ["the mean is probably above the median", "the mean is probably below the median"],
                             f"It is {skew} skewed", f"the mean is probably {'above' if skew == 'positively' else 'below'} the median", lambda v, r: "The skew is named for the side with the long tail, and the tail pulls the mean toward it.")
    right, wrong = right.replace(", because", ", and"), [(o.replace(", because", ", and"), n) for o, n in wrong]
    return _ask(rng, "Which statement best describes the distribution?", right, wrong,
                f"The tail stretches toward the {'high' if skew == 'positively' else 'low'} scores, so the distribution is {skew} skewed, and those few scores pull the mean that way.", stim)


# ------------------------------------------------------------------- correlation

# a third factor that could plausibly raise or lower both measures
THIRD = {"Hours of sleep": "a heavy workload", "Hours of practice": "a love of the sport", "Daily screen time (h)": "worry about school", "Stress rating": "a crowded home", "Social support rating": "an outgoing nature",
         "Hours of exercise": "a flexible work schedule", "Vocabulary at age 5": "books in the home", "Noise level": "the time of day"}
PAIRS = [("Hours of sleep", "Memory score", 1), ("Hours of practice", "Free throws made", 1), ("Daily screen time (h)", "Hours of sleep", -1), ("Stress rating", "Days sick last year", 1),
         ("Social support rating", "Loneliness rating", -1), ("Hours of exercise", "Anxiety rating", -1), ("Vocabulary at age 5", "Reading score at age 8", 1), ("Noise level", "Puzzles solved", -1)]


def scatterplots(rng, d, pairs=PAIRS):
    x_name, y_name, sign = rng.choice(pairs)
    target = {"easy": rng.choice([0.85, 0.9, 0.0]), "medium": rng.choice([0.0, 0.45, 0.9]), "hard": rng.choice([0.7, 0.8])}[d]
    n, pts = 14, []
    for i in range(n):
        x = rng.uniform(1, 9)
        z = (x - 5) / 2.3
        y = 5 + 2 * sign * (target * z + math.sqrt(1 - target ** 2) * rng.gauss(0, 1))
        pts.append((round(x, 1), round(min(9.6, max(0.4, y)), 1)))
    r = statistics.correlation([p[0] for p in pts], [p[1] for p in pts])
    if abs(abs(r) - target) > (0.06 if target else 0.12):
        raise Degenerate
    stim = F.stimulus(F.scatter_plot(f"{y_name} and {x_name[0].lower() + x_name[1:]}", x_name, y_name, (0, 10, 2), (0, 10, 2), pts))
    if d == "easy":
        kind = "no correlation" if target == 0 else ("a positive correlation" if sign > 0 else "a negative correlation")
        opts = {"a positive correlation": "People high on one measure tend to be high on the other", "a negative correlation": "People high on one measure tend to be low on the other",
                "no correlation": "A person's place on one measure says little about the other"}
        extra = "Everyone has about the same score on both of the measures"
        return _ask(rng, "Which statement best describes the scatterplot?", opts[kind],
                    [(v, "Look at whether the points rise, fall or do neither from left to right.") for k, v in opts.items() if k != kind] + [(extra, "The points are spread widely along both axes.")],
                    f"The points {'rise from left to right' if kind.startswith('a pos') else 'fall from left to right' if kind.startswith('a neg') else 'show no slope'}: {kind}.", stim)
    f = lambda v: (f"+{dec(v)}" if v > 0 else f"−{dec(-v)}" if v < 0 else "0")
    if d == "medium":
        near = {0.0: 0.0, 0.45: 0.45 * sign, 0.9: 0.9 * sign}[target]
        others = [v for v in (0.9, 0.45, 0.0, -0.45, -0.9) if abs(v - near) > 0.01]
        return _ask(rng, "Which value is closest to the correlation coefficient, r, for these data?", f(near), [(f(v), "Check the direction of the slope first, then how closely the points follow a line.") for v in others],
                    f"The computed value is {f(round(r, 2))}. The sign gives the direction, and the distance from 0 the strength.", stim, rank=False)
    right = "The two measures are related, but the data do not show which, if either, causes the other"
    a, b = x_name.split(" (")[0].lower(), y_name.lower()
    if rng.random() < 0.6:
        third = THIRD[x_name]
        return _ask(rng, f"A reader concludes that differences in {a} cause the differences in {b}. Which point is the best objection?", f"Something else, such as {third}, could affect both measures",
                    [("The correlation is too weak for the two to be related at all", f"At {f(round(r, 2))} it is a strong correlation."), ("A correlation can be trusted only when it is a positive one", "The sign shows the direction, not how far to trust it."),
                     ("The sample should have been assigned to groups by its scores", "Grouping people by their scores would not show cause either.")],
                    f"In a correlational study nothing is manipulated, so a third factor could produce the pattern. {third[0].upper() + third[1:]} might go with both.", stim)
    return _ask(rng, f"The correlation is {f(round(r, 2))}. Which conclusion is justified?", right,
                [(f"A change in {a} causes a change in {b}, because the correlation is a strong one", "A strong correlation does not show cause."),
                 (f"The two measures are not related, because no experiment was carried out", "A correlation can be found without an experiment; it is cause that needs one."),
                 (f"Anyone's {b} can be worked out exactly once that person's {a} is known", "Only a correlation of +1 or −1 would allow that.")],
                "A correlation describes a relationship. A third factor, or an effect in the other direction, could produce it.", stim)


def health_scatter(rng, d):
    return scatterplots(rng, d, [p for p in PAIRS if p[0] in ("Stress rating", "Social support rating", "Hours of exercise", "Daily screen time (h)")])


# ------------------------------------------------------------------- the normal curve

TESTS = [("an intelligence test", 100, 15), ("a memory test", 50, 10), ("an anxiety scale", 40, 8), ("a reading test", 500, 100), ("a test of spatial skill", 60, 12), ("an attention test", 200, 20)]


def normal_scores(rng, d):
    name, mu, sd = rng.choice(TESTS)
    pdf = lambda x: 100 * math.exp(-((x - mu) / sd) ** 2 / 2)
    lo, hi = mu - 3 * sd, mu + 3 * sd
    stim = F.stimulus(F.graph(f"Scores on {name} (mean {mu}, SD {sd})", "Score", "Relative frequency", F.axis(lo, hi, sd), F.axis(0, 120, ticks=[(0, "0")]), lines=[F.fn("", pdf, lo, hi, n=48, label_at="none")],
                              alt=f"A normal curve centered at {mu}, with a tick at every {sd} points from {lo} to {hi}."))
    rule = "In a normal distribution about 68% of scores lie within one standard deviation of the mean and about 95% within two. "
    if d == "easy":
        k, p = rng.choice([(1, 68), (2, 95)])
        return _ask(rng, f"The scores follow a normal curve. About what percent of people score between {mu - k * sd} and {mu + k * sd}?", f"{p}%",
                    [("34%", "That is the share between the mean and one standard deviation above it."), ("50%", "That is the share above the mean."), ("68%", "That is the share within one standard deviation."),
                     ("95%", "That is the share within two standard deviations."), ("99.7%", "That is the share within three standard deviations.")],
                    f"{mu - k * sd} and {mu + k * sd} are {k} standard deviation{'s' * (k > 1)} from the mean on each side: about {p}%.", stim, rank=False)
    cum = {-2: 2.5, -1: 16, 0: 50, 1: 84, 2: 97.5}
    if d == "medium":
        k = rng.choice([-2, -1, 1, 2])
        return _ask(rng, rule + f"A person scores {mu + k * sd}. What is that person's approximate percentile rank?", dec(cum[k], 1),
                    [(dec(v, 1), "Add up all of the curve to the left of the score.") for c, v in cum.items() if c != k] + [("68", "That is the share within one standard deviation, on both sides."), ("34", "Add the half of the curve below the mean.")],
                    f"{mu + k * sd} is {abs(k)} standard deviation{'s' * (abs(k) > 1)} {'above' if k > 0 else 'below'} the mean, and about {dec(cum[k], 1)}% of scores lie below it.", stim, rank=False)
    a, b = rng.choice([(-1, 2), (0, 2), (1, 2), (-2, 1), (-1, 0), (-2, 0), (-2, -1)])
    n = rng.choice([200, 400, 1000, 2000])
    val = n * (cum[b] - cum[a]) / 100
    return _ask(rng, rule + f"If {n:,} people take the test, about how many score between {mu + a * sd} and {mu + b * sd}?", f"{dec(val, 0)}",
                [(dec(n * cum[b] / 100, 0), "That is everyone below the higher score."), (dec(n * (1 - (cum[b] - cum[a]) / 100), 0), "That is everyone outside the interval."),
                 (dec(n * 0.68, 0), "That is the number within one standard deviation of the mean."), (dec(n * 0.95, 0), "That is the number within two standard deviations."), (dec(n * (cum[b] - cum[a]) / 200, 0), "Check the area once more.")],
                f"About {dec(cum[b], 1)}% score below {mu + b * sd} and {dec(cum[a], 1)}% below {mu + a * sd}, which leaves {dec(cum[b] - cum[a], 1)}% of {n:,}: {dec(val, 0)}.", stim)


# ------------------------------------------------------------------- brain: sleep and the action potential

_STAGE = {"N3": 0, "N2": 1, "N1": 2, "REM": 3, "Awake": 4}


def hypnogram(rng, d):
    """Four or five cycles of about 90 minutes: N3 early in the night, longer REM periods later."""
    cycles = rng.choice([4, 5])
    deep = rng.choice([[0.75, 0.5, 0.25, 0, 0], [0.75, 0.5, 0, 0, 0], [0.5, 0.5, 0.25, 0, 0]])
    dream = rng.choice([[0.25, 0.25, 0.5, 0.5, 0.75], [0.25, 0.25, 0.25, 0.5, 0.75], [0.25, 0.25, 0.5, 0.75, 1.0]])
    t, segs = 0.0, [("Awake", 0.25)]
    for c in range(cycles):
        n3 = deep[c]
        rem = dream[c]
        n2 = 1.5 - n3 - rem - (0.25 if c == 0 else 0)
        if c == 0:
            segs.append(("N1", 0.25))
        segs.append(("N2", n2 / 2 if n3 else n2))
        if n3:
            segs += [("N3", n3), ("N2", n2 / 2)]
        segs.append(("REM", rem))
    pts, spans = [], []
    for s, w in segs:
        pts += [(round(t, 3), _STAGE[s]), (round(t + w, 3), _STAGE[s])]
        spans.append((s, t, t + w))
        t += w
    end = math.ceil(t)
    hm = lambda h: f"{int(h)} h {round((h % 1) * 60):02d} min"
    alt = "Stages of sleep through one night. " + "; ".join(f"{s} from {hm(a)} to {hm(b)}" for s, a, b in spans) + "."
    stim = F.stimulus(F.graph("One night of sleep", "Hours after going to bed", "Stage", (0, end, 1), F.axis(0, 4.4, ticks=[(v, k) for k, v in _STAGE.items()]),
                              lines=[F.line("", pts, label_at="none")], alt=alt))
    if d == "easy":
        s, a, b = rng.choice([x for x in spans if x[2] - x[1] >= 0.45 and x[0] != "Awake"])
        mid = (a + b) / 2
        if not any(abs(mid - q) < 0.13 for q in [i / 2 for i in range(2 * end)]):
            raise Degenerate
        when = round(mid * 2) / 2
        now = next(x[0] for x in spans if x[1] < when < x[2] or x[1] == when)
        if any(abs(when - e) < 0.05 for x in spans for e in x[1:]):
            raise Degenerate
        return _ask(rng, f"In which stage was the sleeper {dec(when, 1)} hour{'s' * (when != 1)} after going to bed?", now, [(k, "Go up from the hour to the line, then across to the stage.") for k in _STAGE if k != now],
                    f"Above {dec(when, 1)} on the horizontal axis, the line is level with {now}.", stim)
    rems = [(a, b) for s, a, b in spans if s == "REM"]
    if d == "medium":
        which = rng.choice(["total", "count"])
        total = round(sum(b - a for a, b in rems) * 60)
        if which == "count":
            return _ask(rng, "How many separate periods of REM sleep did the sleeper have?", len(rems), [(k, "Count each level stretch of the line at REM.") for k in (2, 3, 4, 5, 6) if k != len(rems)],
                        f"The line reaches the level of REM {len(rems)} times.", stim, rank=False)
        n3 = round(sum(b - a for s, a, b in spans if s == "N3") * 60)
        first = round((rems[-1][1] - rems[-1][0]) * 60)
        return _ask(rng, "About how long, in all, did the sleeper spend in REM sleep?", f"{total} minutes",
                    [(f"{n3} minutes", "That is the time spent in N3."), (f"{first} minutes", "That is the last REM period alone."), (f"{total + 30} minutes", "Add the lengths of the REM periods only."), (f"{total - 30} minutes", "One of the REM periods is missing.")],
                    "The REM periods last " + ", ".join(str(round((b - a) * 60)) for a, b in rems) + f" minutes, {total} in all.", stim, rank=False)
    if rng.random() < 0.5:
        cutoff = 3
        after = {k: sum(max(0, b - max(a, cutoff)) for s, a, b in spans if s == k) / sum(b - a for s, a, b in spans if s == k) for k in ("N3", "REM", "N1")}
        if after["REM"] < 0.6 or after["N3"] > 0.4:
            raise Degenerate
        return _ask(rng, f"Suppose the sleeper had been woken for good after {cutoff} hours. Which kind of sleep would have been cut the most, as a share of the whole night's amount?", "REM sleep",
                    [("N3 sleep", "Most N3 comes early in the night."), ("N1 sleep", "The N1 on this chart comes at the very start."), ("All stages by the same share", "The stages are not spread evenly over the night.")],
                    f"REM periods lengthen toward morning: {round(after['REM'] * 100)}% of the REM sleep on this chart comes after hour {cutoff}, against {round(after['N3'] * 100)}% of the N3.", stim)
    right, wrong = both_ways(["REM periods grew longer", "REM periods grew shorter"], ["N3 came mostly early", "N3 came mostly late"], "REM periods grew longer", "N3 came mostly early",
                             lambda v, r: "Compare the first hours of the night with the last.")
    fix = lambda s: s.replace(", because", ", and")
    return _ask(rng, "Which statement describes how this sleeper's night changed from its first half to its second?", fix(right), [(fix(o), n) for o, n in wrong],
                "The first REM period is short and the last is the longest, while deep N3 sleep is confined to the first cycles. That is the usual pattern of a night.", stim)


def action_potential(rng, d):
    rest, thr, peak, under = rng.choice([-70, -65]), rng.choice([-55, -50]), rng.choice([30, 40]), rng.choice([-80, -78])
    shift = rng.choice([0, 0.5, 1])
    T = lambda x: round(x + shift, 2)
    pts = [(0, rest), (T(1), rest), (T(1.6), thr), (T(2), peak), (T(2.8), rest), (T(3.3), under), (T(4.2), rest), (6, rest)]
    marks = {"A": (T(0.6), rest), "B": (T(1.8), (thr + peak) / 2), "C": (T(2.4), (peak + rest) / 2), "D": (T(3.3), under)}
    g = lambda v: f"−{abs(v)} mV" if v < 0 else f"+{v} mV"
    stim = F.stimulus(F.graph("Voltage across a neuron's membrane", "Time (ms)", "Voltage (mV)", (0, 6, 1), (-100, 60, 20), lines=[F.line("", pts, label_at="none")],
                              points=[F.point(x, y, k) for k, (x, y) in marks.items()],
                              alt=f"The voltage rests at {rest} mV, rises to {thr} mV, shoots up to {peak} mV, falls back past {rest} mV to {under} mV and returns to rest. Point A is at rest, B on the steep rise, C on the steep fall and D at the lowest point."))
    if d == "easy":
        what, val = rng.choice([("resting potential", rest), ("peak voltage of the action potential", peak)])
        return _ask(rng, f"According to the graph, what is the {what} of this neuron?", g(val), [(g(v), n) for v, n in ((rest, "That is the voltage at rest."), (peak, "That is the peak."), (under, "That is the lowest point, just after the impulse."), (thr, "That is about where the steep rise begins."), (0, "The line only passes through 0 mV.")) if v != val and v != 0]
                    + [("0 mV", "The line only passes through 0 mV.")], f"The {what} is read from the {'level line at the start' if val == rest else 'top of the spike'}: {g(val)}.", stim, rank=False)
    if d == "medium":
        terms = {"A": ("The resting potential", "At A the voltage is level, and nothing has set the neuron off yet: the resting potential."),
                 "B": ("Depolarization", "At B the voltage is shooting up from below zero past zero. That sudden loss of the negative charge is depolarization."),
                 "D": ("The refractory period", f"At D the impulse has just passed and the voltage is below its resting level of {g(rest)}. In this refractory period it is hard to set off another impulse.")}
        k = rng.choice(list(terms))
        others = [(name, f"That describes point {q}.") for q, (name, _) in terms.items() if q != k]
        return _ask(rng, f"Which term names what point {k} shows?", terms[k][0], [*others, ("Reuptake", "Reuptake takes a neurotransmitter back from the synapse. A graph of voltage does not show it.")], terms[k][1], stim)
    strong = rng.random() < 0.5
    stim_v = rng.choice([5, 6, 8]) if not strong else rng.choice([20, 25, 30])
    gap = thr - rest
    if strong and stim_v <= gap or not strong and stim_v >= gap:
        raise Degenerate
    fires = f"An impulse with a peak of about {g(peak)}"
    opts = [(fires, "The membrane would not reach threshold."), ("No impulse, because threshold is not reached", "The membrane would pass threshold."),
            (f"An impulse with a higher peak than the one shown", "The size of an impulse does not depend on the strength of the stimulus."), ("An impulse with a lower peak than the one shown", "The size of an impulse does not depend on the strength of the stimulus.")]
    right = fires if strong else opts[1][0]
    return _ask(rng, f"The threshold of this neuron is {g(thr)}. While it is at rest, a new stimulus raises its voltage by {stim_v} mV. What happens?", right, [o for o in opts if o[0] != right],
                f"From {g(rest)}, a rise of {stim_v} mV reaches {g(rest + stim_v)}, {'past' if strong else 'short of'} the threshold. A neuron fires fully or not at all.", stim)


# ------------------------------------------------------------------- perception, memory, learning

DETECT = [("a tone", "Loudness (dB)", "dB", (5, 10), "Listener"), ("a flash of light", "Brightness (units)", "units", (10, 20, 50), "Viewer"),
          ("sugar in water", "Sugar (g/L)", "g/L", (1, 2), "Taster"), ("a scent in the air", "Strength (units)", "units", (5, 10, 20), "Person"), ("a touch on the hand", "Pressure (units)", "units", (2, 5), "Person")]


def _detected(rng, at):
    """Percent detected at seven rising levels, 0 at the first and exactly 50 at place ``at``."""
    low = sorted(rng.sample([4, 8, 12, 16, 22, 28, 34], at - 1))
    high = sorted(rng.sample([66, 72, 78, 84, 88, 92], 6 - at))
    return [0, *low, 50, *high]


def threshold_curve(rng, d):
    thing, axis, unit, steps, who = rng.choice(DETECT)
    step = rng.choice(steps)
    xs = [i * step for i in range(7)]
    say = lambda v: f"{v} {unit}"
    if d != "hard":
        at = rng.choice([2, 3, 4, 5])
        ys = _detected(rng, at)
        stim = F.stimulus(F.line_graph(f"How often {thing} was detected", axis, "Detected (%)", (0, 6 * step, step), (0, 100, 25), [("Detected", list(zip(xs, ys)))]))
        if d == "easy":
            k = rng.choice([i for i in range(1, 7) if ys[i] == 50 or i in (at - 1, at + 1)])
            ask_for = "more than half" if ys[k] > 50 else "less than half" if ys[k] < 50 else "about half"
            return _ask(rng, f"At {say(xs[k])}, on what share of the trials was {thing} detected?", ask_for[0].upper() + ask_for[1:],
                        [(o, f"Go up from {say(xs[k])} to the line, then across to the percent.") for o in ("More than half", "Less than half", "About half", "None at all") if o.lower() != ask_for],
                        f"Above {say(xs[k])} the line stands at about {ys[k]}%.", stim)
        first = next(i for i, y in enumerate(ys) if y)
        wrong = [(say(xs[6]), f"That is where {thing} was detected most often. The threshold is where detection reaches 50%."), (say(xs[at - 1]), "At that level it was missed on more than half of the trials."),
                 (say(xs[at + 1]) if at < 5 else say(xs[at - 2]), "The threshold is the weakest level detected at least half of the time." if at < 5 else "At that level it was missed on more than half of the trials.")]
        if first < at - 1:
            wrong.append((say(xs[first]), "It was detected now and then at that level, on fewer than half of the trials."))
        return _ask(rng, f"What is this person's absolute threshold for {thing}?", say(xs[at]), wrong,
                    f"The absolute threshold is the weakest stimulus detected at least 50% of the time. The line reaches 50% at {say(xs[at])}.", stim, rank=False)
    i, j = rng.sample([2, 3, 4, 5], 2)
    names = (f"{who} A", f"{who} B")
    stim = F.stimulus(F.line_graph(f"How often {thing} was detected", axis, "Detected (%)", (0, 6 * step, step), (0, 100, 25), [(n, list(zip(xs, _detected(rng, k)))) for n, k in zip(names, (i, j))]))
    if rng.random() < 0.5:
        better = names[0] if i < j else names[1]
        right, wrong = both_ways([f"{names[0]} is more sensitive", f"{names[1]} is more sensitive"], ["that person's threshold is lower", "that person's threshold is higher"], f"{better} is more sensitive", "that person's threshold is lower",
                                 lambda v, r: "Find where each line crosses 50%. The more sensitive person reaches it with a weaker stimulus.")
        return _ask(rng, "Which person is more sensitive, and how does the graph show it?", right, wrong, f"The lines cross 50% at {say(xs[i])} for {names[0]} and at {say(xs[j])} for {names[1]}. The lower the threshold, the greater the sensitivity.", stim)
    gap = abs(i - j) * step
    return _ask(rng, "How far apart are the two people's absolute thresholds?", say(gap), [(say(max(i, j) * step), "That is the higher of the two thresholds."), (say(min(i, j) * step), "That is the lower of the two thresholds."), (say((i + j) * step), "Take the difference, not the sum."), (say(6 * step), "That is the range of the whole axis.")],
                f"The lines reach 50% at {say(xs[i])} and {say(xs[j])}, and the difference is {say(gap)}.", stim, rank=False)


# who chooses, what, the wording that stresses the good side and the one that stresses the bad side
FRAMES = [("Patients", "a surgery", "{}% survive", "{}% die"), ("Shoppers", "a pack of ground beef", "{}% lean", "{}% fat"), ("Travelers", "an airline", "{}% on time", "{}% late"),
          ("Voters", "a plan for a factory", "{}% keep jobs", "{}% lose jobs"), ("Parents", "a new cold medicine", "Helps {}% of users", "Fails {}% of users"), ("Farmers", "a kind of seed", "{}% sprout", "{}% fail to sprout")]


def framing_table(rng, d):
    who, what, good, bad = rng.choice(FRAMES)
    g = rng.choice([95, 90, 85, 80, 70])
    same = d != "hard" or rng.random() < 0.5
    b = 100 - g if same else rng.choice([x for x in (5, 10, 20, 25, 30, 40) if x > 100 - g])
    hi, lo = rng.choice([64, 68, 71, 75, 78]), rng.choice([38, 42, 45, 49, 53])
    pos, neg = good.format(g), bad.format(b)
    if d == "medium":
        return _ask(rng, f"Two groups of {who.lower()} read about {what}. Group 1 read “{pos}.” Which wording for Group 2 would give the same facts in a different frame?", f"“{neg}”",
                    [(f"“{bad.format(g)}”", f"That changes the facts: {g}% is the share with the good result."), (f"“{good.format(100 - g)}”", "That changes the facts and keeps the frame."), (f"“{bad.format(g - 50 if g - 50 != 100 - g else g - 40)}”", "The two shares have to add up to 100%.")],
                    f"If {g}% have the good result, {100 - g}% do not. “{pos}” and “{neg}” say the same thing, one in terms of the gain and one in terms of the loss. A difference in people's choices would then be an effect of framing.",
                    table(f"Share of Group 1 that chose {what}", ["Group", "Read", "Chose it"], [["1", pos, f"{hi}%"]]))
    stim = table(f"Share of each group that chose {what}", ["Description", "Chose it"], [[pos, f"{hi}%"], [neg, f"{lo}%"]])
    if d == "easy":
        return _ask(rng, f"{who} were put into two groups at random, and each group read one description of {what}. How many percentage points more chose it after reading “{pos}”?", hi - lo,
                    [(hi, "That is the whole share of that group."), (lo, "That is the share of the other group."), (100 - hi, "That is the share of that group that did not choose it."), (g - b, "Those numbers are in the descriptions, not in the results.")],
                    f"{hi} − {lo} = {hi - lo}.", stim, rank=False)
    right, wrong = both_ways(["Yes", "No"], ["the two descriptions give the same facts", "the two descriptions give different facts"], "Yes" if same else "No", f"the two descriptions give {'the same' if same else 'different'} facts",
                             lambda v, r: "Work out what each description says about both outcomes, then compare the two.")
    return _ask(rng, f"{who} were put into two groups at random, and each group read one description of {what}. Can the difference between the groups be put down to framing alone?", right, wrong,
                (f"{g}% and {100 - g}% add up to 100%, so “{pos}” and “{neg}” describe the same thing. Only the wording differed." if same else
                 f"“{pos}” leaves {100 - g}% with the bad result, but the other group read “{neg}.” The facts differed as well as the wording, so either could explain the choices."), stim)


def weber(rng, d):
    sense, unit, k = rng.choice([("weight", "g", 0.02), ("weight", "g", 0.05), ("line length", "mm", 0.03), ("brightness", "units", 0.08), ("loudness", "units", 0.05), ("sweetness", "g/L", 0.20)])
    std = rng.sample([100, 200, 300, 400, 500], 3)
    std.sort()
    j = [round(s * k, 2) for s in std]
    stim = table(f"Smallest noticeable difference in {sense}", [f"Start ({unit})", f"Difference ({unit})"], [[s, dec(x)] for s, x in zip(std, j)])
    if d == "easy":
        i = rng.randrange(3)
        return _ask(rng, f"Starting from {std[i]} {unit}, by what percent must the {sense} change for people to notice half of the time?", f"{dec(k * 100)}%",
                    [(f"{dec(j[i])}%", "That is the difference itself; divide it by the starting value.") if j[i] <= 100 else (f"{dec(k * 1000)}%", "Check the decimal point."), (f"{dec(k * 200)}%", "Check the division."), (f"{dec(k * 50)}%", "Check the division."),
                     (f"{dec(100 - k * 100)}%", "That is what is left after the change is taken away.")],
                    f"{dec(j[i])} ÷ {std[i]} = {dec(k * 100)}%, the same in every row. That constant proportion is Weber's law.", stim, rank=False)
    if d == "medium":
        s = rng.choice([x for x in (150, 250, 600, 800, 1000) if x not in std])
        return _ask(rng, f"By Weber's law, what is the just noticeable difference for a starting value of {s:,} {unit}?", f"{dec(s * k)} {unit}",
                    [(f"{dec(j[-1])} {unit}", "That is for the largest value in the table."), (f"{dec(j[0])} {unit}", "The difference is a constant proportion, not a constant amount."), (f"{dec(s * k * 2)} {unit}", "Check the ratio."), (f"{dec(s * k / 2)} {unit}", "Check the ratio.")],
                    f"The ratio in every row is {dec(k)}, and {dec(k)} × {s:,} = {dec(s * k)}.", stim)
    s = rng.choice([x for x in (150, 250, 600, 800) if x not in std])
    need = s * k
    seen = rng.random() < 0.5
    add = round(need * (rng.choice([1.5, 2]) if seen else rng.choice([0.4, 0.5])), 2)
    right, wrong = both_ways(["Yes", "No"], [f"the change is more than {dec(k * 100)}% of the starting value", f"the change is less than {dec(k * 100)}% of the starting value"],
                             "Yes" if seen else "No", f"the change is {'more' if seen else 'less'} than {dec(k * 100)}% of the starting value", lambda v, r: "Find the ratio from the table, then apply it to the new starting value.")
    return _ask(rng, f"A stimulus of {s} {unit} is increased by {dec(add)} {unit}. Will a typical person notice?", right, wrong,
                f"The table gives a ratio of {dec(k * 100)}%, which is {dec(need)} {unit} at {s} {unit}. An increase of {dec(add)} is {'above' if seen else 'below'} that.", stim)


def serial_position(rng, d):
    n = rng.choice([12, 14, 16, 20])
    lo = rng.choice([30, 35, 40])
    first, last = rng.choice([70, 75, 80]), rng.choice([85, 90, 95])
    xs = list(range(1, n + 1))
    now = [round(lo + (first - lo) * math.exp(-(x - 1) / 1.7) + (last - lo) * math.exp(-(n - x) / 1.7)) for x in xs]
    late = [round(lo + (first - lo) * math.exp(-(x - 1) / 1.7) - 3) for x in xs]
    series = [("Usual test" if d == "hard" else "Recalled", list(zip(xs, now)))]
    delay = rng.random() < 0.5                 # hard: a delay removes recency, a fast list removes primacy
    if d == "hard":
        fast = [round(lo + (last - lo) * math.exp(-(n - x) / 1.7) - 3) for x in xs]
        series.append(("30 s of counting first", list(zip(xs, late))) if delay else ("Words read very fast", list(zip(xs, fast))))
    stim = F.stimulus(F.line_graph("Words recalled from a list", "Position in the list", "Recalled (%)", F.axis(1, n, ticks=[1] + list(range(4, n + 1, 4))), (0, 100, 20), series, markers=d != "hard"))
    if d == "easy":
        names = {"first": "The primacy effect", "last": "The recency effect"}
        k = rng.choice(list(names))
        return _ask(rng, f"What is the name for the high recall of the {k} few words on this {n}-word list?", names[k], [(names["last" if k == "first" else "first"], f"That is the name for the {'last' if k == 'first' else 'first'} few words."), ("The spacing effect", "That concerns study spread out over time."), ("The misinformation effect", "That concerns misleading information after an event.")],
                    f"The curve is high at both ends and sags in the middle. Better recall of the {k} items is {names[k][0].lower() + names[k][1:]}.", stim)
    if d == "medium":
        end = rng.choice(["first", "last"])
        opts = {"first": "They were rehearsed more, and so reached long-term memory", "last": "They were still in short-term memory at the time of the test"}
        return _ask(rng, f"The test came right after the {n}th word. What best explains recall of the {end} few words?", opts[end],
                    [(opts["last" if end == "first" else "first"], f"That explains the {'last' if end == 'first' else 'first'} few words."), ("They were easier words, and so needed no memory at all", "The effect depends on position, whatever the words are."), ("They were read again later, and so were seen a second time", "Each word was presented once.")],
                    ("Early words get the most rehearsal: the primacy effect." if end == "first" else "Nothing has yet pushed the latest words out of short-term memory: the recency effect."), stim)
    a, b = "counting drove the last words out of short-term memory", "a fast list left no time to rehearse the first words"
    right, wrong = both_ways(["The recency effect", "The primacy effect"], [a, b], "The recency effect" if delay else "The primacy effect", a if delay else b,
                             lambda v, r: "Compare the right ends of the two curves, then the left ends, and read what was changed.")
    how = "had to count backward for 30 seconds before they recalled the list" if delay else "heard the words read very fast, one right after another"
    return _ask(rng, f"Some people {how}. Which effect did this remove, and why?", right.replace(", because", ":"), [(o.replace(", because", ":"), n) for o, n in wrong],
                ("Both curves start high, but only the usual one rises at the end. The last words were held in short-term memory, and counting displaced them." if delay else
                 "Both curves rise at the end, but only the usual one starts high. Early words are remembered because they get extra rehearsal, and a fast list leaves no time for it."), stim)


def practice_schedules(rng, d):
    topic = rng.choice(["Spanish words", "bones of the hand", "capital cities", "piano pieces", "chemical symbols"])
    now = [rng.choice([84, 86, 88, 90]), rng.choice([80, 82, 84])]
    wk = [rng.choice([36, 40, 44, 48]), rng.choice([62, 66, 70, 72])]
    stim = table(f"Recall of {topic} (%) after four hours of study: all in one evening, or one hour on each of four days", ["Studied", "Same day", "A week later"], [["One evening", now[0], wk[0]], ["Four days", now[1], wk[1]]])
    if d == "easy":
        i = rng.randrange(2)
        who = ["studied in one evening", "studied over four days"][i]
        drop = now[i] - wk[i]
        return _ask(rng, f"By how many percentage points did recall fall in a week for the group that {who}?", drop, [(now[1 - i] - wk[1 - i], "That is the other group."), (wk[i], "That is what they still recalled."), (abs(now[0] - now[1]), "That compares the groups on the same day."), (abs(wk[0] - wk[1]), "That compares the groups a week later.")],
                    f"{now[i]} − {wk[i]} = {drop}.", stim, rank=False)
    if d == "medium" and rng.random() < 0.6:
        gain = wk[1] - wk[0]
        return _ask(rng, "Both groups studied for four hours in all. After a week, how many percentage points higher was recall in the group that spread its study out?", gain,
                    [(now[0] - now[1], "That compares the groups on the same day."), (now[1] - wk[1], "That is how far this group fell in a week."), (wk[1], "That is the group's own score."), (now[0] - wk[0], "That is how far the other group fell in a week.")],
                    f"{wk[1]} − {wk[0]} = {gain}. For the same total time, spaced study lasts longer: the spacing effect.", stim, rank=False)
    if d == "medium":
        return _ask(rng, "Which effect do the results a week later illustrate?", "The spacing effect", [("The serial position effect", "That concerns the order of items in a list."), ("The misinformation effect", "No misleading information was given."), ("The testing effect", "Both groups were tested in the same way; what differed was when they studied.")],
                    "Study spread over several days led to better long-term recall than the same time in one sitting.", stim)
    if rng.random() < 0.5:
        return _ask(rng, "Why might a student wrongly judge that studying in one evening is the better plan?", "It gives the higher score on the same day",
                    [("It gives the higher score one week later", "The table shows the reverse."), ("It leaves the smaller drop over the week", "That group lost far more."), ("It takes less study time than the other plan", "Both plans take four hours.")],
                    f"On the same day the one-evening group leads, {now[0]}% to {now[1]}%. A week later it trails, {wk[0]}% to {wk[1]}%. Judging by the first test hides the loss.", stim)
    return _ask(rng, "The final exam is a week away, and a student has four hours to study. What do the data suggest?", "Study for an hour on each of four days",
                [("Study for all four hours this evening", "Recall a week later was lowest for that plan."), ("Either plan will do, since the hours are the same", "The hours were the same, but recall a week later was not."), ("Study less, since most of it is forgotten anyway", "The group that spread its study out kept most of it.")],
                f"What counts is recall after a week, and there the spread-out plan leads {wk[1]}% to {wk[0]}%.", stim)


def conditioning_curve(rng, d):
    animal, cs, us, cr, unit = rng.choice([("a dog", "a bell", "food", "saliva", "Drops of saliva"), ("a rabbit", "a tone", "a puff of air to the eye", "blinks", "Blinks per 10 tones"), ("a fish", "a light", "food", "swims to the surface", "Swims per 10 lights")])
    top = rng.choice([8, 9, 10])
    a = rng.choice([6, 8])
    acq = [round(top * (1 - math.exp(-t / 2)), 1) for t in range(a + 1)]
    ext = [round(top * math.exp(-t / 1.8), 1) for t in range(1, a + 1)]
    rec = round(top * rng.choice([0.4, 0.5]), 1)
    pts1 = list(enumerate(acq)) + [(a + i, v) for i, v in enumerate(ext, 1)]
    pts2 = [(2 * a + 1, rec), (2 * a + 2, round(rec * 0.5, 1)), (2 * a + 3, round(rec * 0.2, 1)), (2 * a + 4, 0)]
    x = {"A": a / 2, "B": a * 1.5, "C": 2 * a + 2}
    stim = F.stimulus(F.graph(f"{unit} of {animal} over a series of trials", "Trial", unit, F.axis(0, 2 * a + 4, 2), (0, 12, 2), lines=[F.line("", pts1, markers=True, label_at="none"), F.line("", pts2, markers=True, label_at="none", color="accent")],
                              notes=[{"x": v, "y": 11.4, "text": k} for k, v in x.items()], vlines=[{"x": a, "label": ""}, {"x": 2 * a + 0.5, "label": ""}],
                              alt=f"In part A, trials 0 to {a}, responses rise from 0 to about {acq[-1]}. In part B, trials {a} to {2 * a}, they fall to about {ext[-1]}. In part C, after a day of rest, they start at {rec} and fall to 0 again."))
    say = f"In part A, {cs} was followed by {us} on every trial. In part B, it was presented alone. Part C came after a day of rest. "
    names = {"A": "Acquisition", "B": "Extinction", "C": "Spontaneous recovery"}
    if d == "easy":
        k = rng.choice(["A", "B"])
        return _ask(rng, say + f"Which process does part {k} show?", names[k], [(v, f"That is part {q}.") for q, v in names.items() if q != k] + [("Stimulus generalization", "Only one stimulus was used.")],
                    ("The response grows as the two stimuli are paired." if k == "A" else "The response fades when the conditioned stimulus comes alone."), stim)
    if d == "medium":
        role = {"conditioned stimulus": cs, "unconditioned stimulus": us}
        k = rng.choice(list(role))
        cap = lambda s: s[0].upper() + s[1:]
        return _ask(rng, say + f"What is the {k}?", cap(role[k]), [(cap(v), f"That is the {q}.") for q, v in role.items() if q != k] + [("The response counted on each trial", "That is a response, not a stimulus."), ("The day of rest before part C", "That is a pause between trials, not a stimulus.")],
                    (f"{cap(us)} brings on the response without any learning." if k.startswith("un") else f"{cap(cs)} comes to bring on the response only after it has been paired with {us}."), stim)
    if rng.random() < 0.5:
        return _ask(rng, say + f"After part C, {cs} is again followed by {us} on every trial. What will most likely happen?", "The response will return in fewer trials than it took in part A",
                    [("The response will take more trials to return than it took in part A", "Earlier learning helps; it does not get in the way."), ("The response will not return, because extinction has removed it", "The rebound in part C shows that it was not removed."), ("The response will return only after another full day of rest", "Pairing brings the response back; rest alone brings back only part of it.")],
                    "The learning survived extinction, as its return in part C shows, so relearning is faster than the first learning.", stim)
    right, wrong = both_ways(["Extinction does not erase the learning", "Extinction erases the learning"], ["the response comes back after a rest", "the response starts again from zero after a rest"], "Extinction does not erase the learning", "the response comes back after a rest",
                             lambda v, r: "Compare the end of part B with the start of part C. Nothing was paired in between.")
    return _ask(rng, say + "What does the start of part C suggest?", right, wrong, f"No new pairings took place, yet the response begins part C at about {rec}. This is spontaneous recovery: extinction suppresses the response and does not delete what was learned.", stim)


# ------------------------------------------------------------------- development, social, personality, health, treatment

def age_designs(rng, d):
    # measures that hold up with age: a study that follows people must not show reactions or reasoning staying level
    what = rng.choice(["Vocabulary score", "General knowledge score", "Spelling score", "Life satisfaction score"])
    base = rng.randint(50, 60)
    ages = [30, 50, 70]
    cross = [base + rng.randint(8, 12), base + rng.randint(3, 6), base - rng.randint(4, 8)]
    longi = [cross[0], cross[0] + rng.randint(0, 3), cross[0] - rng.randint(1, 3)]
    y = rng.choice([1980, 1982, 1985])
    stim = table(f"{what} by age and design", ["Age", "Study 1", "Study 2"], [[a, c, l] for a, c, l in zip(ages, cross, longi)])
    intro = f"Study 1 tested people aged 30, 50 and 70 in one year. Study 2 tested one group at 30, in {y}, and again at 50 and at 70. "
    if d == "easy":
        i = rng.choice([1, 2])
        right = "Cross-sectional" if i == 1 else "Longitudinal"
        return _ask(rng, intro + f"What kind of design is Study {i}?", right, [("Longitudinal" if i == 1 else "Cross-sectional", "That is the other study."), ("Experimental", "Age cannot be assigned, and nothing was manipulated."), ("Case study", "A case study examines one person or a very small group in depth.")],
                    ("It compares people of different ages at one time." if i == 1 else "It follows the same people as they age."), stim)
    if d == "medium":
        i = rng.choice([1, 2])
        col = cross if i == 1 else longi
        drop = col[0] - col[2]
        other = (longi if i == 1 else cross)
        pts = lambda v: f"{v} point{'s' * (v != 1)}"
        return _ask(rng, intro + f"How much lower was the score at 70 than at 30 in Study {i}?", pts(drop), [(pts(abs(other[0] - other[2])), "That is the other study."), (pts(abs(col[0] - col[1])), "That compares 30 with 50."), (pts(abs(col[1] - col[2])), "That compares 50 with 70."), (pts(drop + 10), "Check the subtraction."), (pts(drop + 5), "Check the subtraction.")],
                    f"{col[0]} − {col[2]} = {drop}.", stim, rank=False)
    if rng.random() < 0.5:
        return _ask(rng, intro + "Which is a drawback of the design of Study 2 that Study 1 does not share?", "It takes decades, and people may drop out along the way",
                    [("It compares people who were born in different decades", "That is a drawback of Study 1."), ("It cannot show how any one person changes with age", "It is the only one of the two that can."), ("It mixes the effect of age with the effect of schooling", "That is a drawback of Study 1, whose age groups were schooled in different times.")],
                    "A longitudinal study follows the same people for years. That removes differences between generations, at the price of time, money and lost participants.", stim)
    return _ask(rng, intro + "What best explains why Study 1 shows a larger decline with age than Study 2?", "In Study 1 the age groups also grew up in different times",
                [("In Study 2 the people were assigned to their ages by chance", "No one can be assigned an age."), ("In Study 1 the same people were tested three times over", "That describes Study 2."), ("In Study 2 each age group had different schooling and diets", "Study 2 followed a single group, so its schooling is the same at every age.")],
                "A cross-sectional study compares people born decades apart. Differences in schooling, health and experience between generations (cohort effects) are mixed with the effect of age.", stim)


def twin_table(rng, d):
    names = ["Disorder P", "Disorder Q", "Disorder R", "Disorder S"]
    mz = rng.sample([24, 32, 40, 48, 56, 64], 4)
    gap = rng.sample([2, 10, 18, 30], 4)
    dz = [max(2, m - g) for m, g in zip(mz, gap)]
    if len({m - z for m, z in zip(mz, dz)}) < 4 or mz.index(max(mz)) == gap.index(30):
        raise Degenerate
    if max(range(4), key=lambda q: mz[q] / dz[q]) != gap.index(30):    # the widest gap is also the largest ratio
        raise Degenerate
    stim = table("When one twin has a disorder, how often does the other? (%)", ["Disorder", "Identical", "Fraternal"], [[n, a, b] for n, a, b in zip(names, mz, dz)])
    i = gap.index(30)
    if d == "easy":
        k = rng.randrange(4)
        return _ask(rng, f"If one of two identical twins has {names[k]}, how likely is the other to have it?", f"{mz[k]}%", [(f"{dz[k]}%", "That is for fraternal twins."), (f"{mz[k] - dz[k]}%", "That is the difference between the two kinds of twin.")] + [(f"{mz[q]}%", "That is another disorder.") for q in range(4) if q != k],
                    f"Read the row for {names[k]} under identical twins: {mz[k]}%.", stim, rank=False)
    if d == "medium":
        return _ask(rng, "For which disorder do the data suggest the strongest influence of genes?", names[i], [(names[q], f"Its rates differ by {mz[q] - dz[q]} points, less than the {mz[i] - dz[i]} for {names[i]}.") for q in range(4) if q != i],
                    "Identical twins share all of their genes and fraternal twins about half. The larger the gap between the two kinds of twin, the more the genes seem to matter; the size of either rate alone does not show it.", stim)
    q = gap.index(2)
    if rng.random() < 0.5:
        right, wrong = both_ways(["Genes play a small part in it", "Genes play a large part in it"], ["both kinds of twin share it about equally often", "identical twins share it far more often"], "Genes play a small part in it", "both kinds of twin share it about equally often",
                                 lambda v, r: "Compare the two rates in that row. Sharing twice as many genes should raise the rate if genes matter.")
        return _ask(rng, f"What do the rates for {names[q]} suggest?", right, wrong, f"Identical twins share twice as many genes as fraternal twins, yet the rates are {mz[q]}% and {dz[q]}%. What the twins have in common here is more likely their surroundings.", stim)
    right, wrong = both_ways(["Environment matters as well", "Genes alone decide it"], ["identical twins often do not share it", "identical twins almost always share it"], "Environment matters as well", "identical twins often do not share it", lambda v, r: "Ask what the rate for identical twins would be if genes decided everything.")
    return _ask(rng, f"What does the rate of {mz[i]}% for identical twins suggest about {names[i]}?", right, wrong, f"Identical twins have the same genes. If genes alone decided, the rate would be 100%; at {mz[i]}%, something else must play a part.", stim)


SOCIAL = [
    ("Bystanders and helping", "People present", "Helped (%)", ["1", "2", "3", "5"], [85, 62, 45, 31], "Diffusion of responsibility",
     "Each person feels less responsible as the number present rises", "helping"),
    ("Pulling on a rope", "People pulling", "Force per person (N)", ["1", "2", "4", "8"], [600, 560, 470, 310], "Social loafing", "Each person puts in less effort as the group grows", "effort"),
    ("Agreeing with a wrong answer", "People giving the wrong answer", "Agreed (%)", ["1", "2", "3", "4"], [4, 14, 32, 34], "Conformity", "People go along with a group even when it is plainly wrong", "agreement"),
    ("Laps cycled on an easy course", "People watching", "Laps in 10 minutes", ["0", "1", "4", "8"], [20, 23, 26, 28], "Social facilitation", "People do an easy, practiced task better when others watch", "laps"),
]


def group_effects(rng, d):
    title, xl, yl, cats, base, term, plain, _ = rng.choice(SOCIAL)
    big = max(base) > 100
    vals = [v + rng.randint(-3, 3) * (5 if big else 1) for v in base]
    if vals != sorted(vals, reverse=base[0] > base[-1]) or len(set(vals)) < 4 or min(vals) < 0:
        raise Degenerate
    stim = F.stimulus(F.bar_chart(title, xl, yl, cats, vals, show_values=True))
    if d == "easy":
        i, j = 0, rng.choice([1, 2, 3])
        diff = abs(vals[j] - vals[i])
        word = "lower" if vals[j] < vals[i] else "higher"
        return _ask(rng, f"How much {word} is the bar for {cats[j]} than the bar for {cats[i]}?", diff, [(abs(vals[k] - vals[i]), f"That compares {cats[k]} with {cats[i]}.") for k in (1, 2, 3) if k != j] + [(vals[j], "That is the bar itself."), (abs(vals[3] - vals[1]), f"That compares {cats[3]} with {cats[1]}.")],
                    f"{max(vals[i], vals[j])} − {min(vals[i], vals[j])} = {diff}.", stim, rank=False)
    if d == "medium":
        others = [s for s in SOCIAL if s[5] != term]
        return _ask(rng, "Which concept does the graph best illustrate?", term, [(s[5], "Look at what was counted and how it changes with the number of people.") for s in others] + [("Group polarization", "That is a shift of a group's opinion after discussion.")], f"{plain}: {term.lower()}.", stim)
    down = vals[-1] < vals[0]
    steps = [abs(b - a) for a, b in zip(vals, vals[1:])]
    options = [s[6] for s in SOCIAL]
    return _ask(rng, "Which statement best accounts for the pattern in the graph?", plain, [(o, "This describes another finding about groups. Check what was measured.") for o in options if o != plain],
                f"The bars {'fall' if down else 'rise'} from {vals[0]} to {vals[-1]} as the number of people grows. This is {term.lower()}.", stim)


def arousal_curves(rng, d):
    e, h = rng.choice([(7, 3), (8, 4), (7, 4), (8, 3)])
    pe, ph = rng.choice([90, 95]), rng.choice([80, 85])
    bell = lambda top, c: (lambda x: top * math.exp(-((x - c) / 2.8) ** 2))
    easy_one = rng.choice([1, 2])                 # the easier task peaks at higher arousal
    E, H = f"Task {easy_one}", f"Task {3 - easy_one}"
    stim = F.stimulus(F.graph("Arousal and performance on two tasks", "Level of arousal", "Performance", (0, 10, 2), (0, 100, 20), lines=[F.fn(n, bell(t, c), 0, 10, n=40, **s) for (n, t, c), s in zip(sorted([(E, pe, e), (H, ph, h)]), ({}, {"style": "dashed"}))], legend=True))
    if d == "easy":
        who, c, o = rng.choice([(easy_one, e, h), (3 - easy_one, h, e)])
        return _ask(rng, f"At about what level of arousal is performance on Task {who} best?", c, [(o, "That is the other task."), (0, "Performance is low when arousal is lowest."), (10, "Performance has fallen by then."), ((e + h) / 2 if (e + h) % 2 else (e + h) // 2, "Neither curve peaks there.")], f"The curve for Task {who} is highest at about {c}.", stim, rank=False)
    if d == "medium":
        right, wrong = both_ways(["Task 1 is the easier task", "Task 2 is the easier task"], ["it is done best at high arousal", "it is done best at low arousal"], f"{E} is the easier task", "it is done best at high arousal", lambda v, r: "Compare the peaks. Hard tasks suffer sooner as arousal rises.")
        return _ask(rng, "According to the Yerkes-Dodson law, which task is easier for these people?", right, wrong, f"Easy or well-practiced tasks peak at higher arousal than hard ones. {E} peaks near {e}, {H} near {h}.", stim)
    up = rng.random() < 0.5
    better, worse = (E, H) if up else (H, E)
    a, b = (h, e) if up else (e, h)
    return _ask(rng, f"A person's arousal {'rises' if up else 'falls'} from {a} to {b}. What happens to performance?", f"{better} improves and {worse} gets worse", [(f"{better} gets worse and {worse} improves", "Follow each curve from the first level to the second."), ("Performance improves on both tasks", "One curve moves away from its peak."), ("Performance gets worse on both tasks", "One curve moves toward its peak.")],
                f"Between {a} and {b} the curve for {better} climbs to its peak while the curve for {worse} falls away from its own.", stim)


def trait_profiles(rng, d):
    traits = {"Openness": ("tries unfamiliar foods and likes abstract ideas", "prefers routine and familiar things"), "Conscientiousness": ("plans ahead and finishes work early", "misplaces things and misses deadlines"),
              "Extraversion": ("seeks out parties and talks easily with strangers", "tires of crowds and likes quiet evenings"), "Agreeableness": ("trusts others and is quick to help", "is critical of others and competes hard"),
              "Emotional stability": ("stays calm when things go wrong", "worries often and is easily upset")}
    names = list(traits)
    vals = rng.sample([8, 15, 24, 38, 50, 63, 76, 88, 95], 5)
    who = rng.choice(["Dana", "Luis", "Amara", "Kenji", "Priya", "Tomas"])
    stim = table(f"{who}'s scores on a Big Five test (percentile)", ["Trait", "Percentile"], list(zip(names, vals)))
    hi, lo = vals.index(max(vals)), vals.index(min(vals))
    if vals[hi] < 76 or vals[lo] > 24:
        raise Degenerate
    if d == "easy":
        k = rng.choice([i for i in range(5) if vals[i] != 50])       # at 50, "lower than 50%" would be right as well
        v = vals[k]
        return _ask(rng, f"What does {who}'s score for {names[k].lower()} mean?", f"{who} scored higher than about {v}% of people", [(f"{who} answered about {v}% of the items correctly", "A percentile compares people; it is not a percent correct."), (f"{who} scored lower than about {v}% of people", f"That would be a percentile of {100 - v}."), (f"{who} shows the trait about {v}% of the time", "A percentile compares people; it does not measure how often.")],
                    f"A percentile rank of {v} means that about {v}% of people scored lower.", stim)
    if d == "medium":
        k, side = rng.choice([(hi, 0), (lo, 1)])
        right = f"{who} {traits[names[k]][side]}"
        wrong = [(f"{who} {traits[names[k]][1 - side]}", "That is the other end of the same trait.")]
        for q in range(5):
            if q != k and (vals[q] >= 76 or vals[q] <= 24):
                wrong.append((f"{who} {traits[names[q]][1 if vals[q] >= 76 else 0]}", f"{who} is at the {vals[q]}th percentile for {names[q].lower()}, the opposite of this."))
        return _ask(rng, f"Which description best fits {who}'s scores?", right, wrong, f"{who}'s {'highest' if side == 0 else 'lowest'} score is for {names[k].lower()}, at percentile {vals[k]}.", stim)
    again = [min(99, max(1, v + rng.randint(-3, 3))) for v in vals]
    steady = rng.random() < 0.5
    if not steady:
        again = vals[:]
        while max(abs(a - b) for a, b in zip(again, vals)) < 40:
            rng.shuffle(again)
    stim = table(f"{who}'s Big Five percentiles, tested twice", ["Trait", "May", "June"], [[a, b, c] for a, b, c in zip(names, vals, again)])
    right, wrong = both_ways(["The test looks reliable", "The test looks unreliable"], ["the two sets of scores are close", "the two sets of scores are far apart"], "The test looks reliable" if steady else "The test looks unreliable", "the two sets of scores are close" if steady else "the two sets of scores are far apart",
                             lambda v, r: "Compare the columns row by row. A reliable test gives similar results each time.")
    return _ask(rng, f"{who} took the same test twice, a month apart. What do the scores suggest?", right, wrong, "Reliability is consistency. " + ("The scores hardly move, so on this evidence the test is reliable. Whether it is valid is a separate question." if steady else "Personality changes little in a month, so scores that jump this much point to an unreliable test."), stim)


def drug_trial(rng, d):
    cond, meas = rng.choice([("depression", "Improved (%)"), ("social anxiety", "Improved (%)"), ("insomnia", "Improved (%)"), ("panic attacks", "Improved (%)")])
    none, plac = rng.choice([12, 14, 16, 18, 20]), rng.choice([32, 34, 36, 38])
    works = d != "hard" or rng.random() < 0.5
    drug = plac + (rng.choice([18, 21, 24, 27]) if works else rng.choice([1, 2]))
    stim = table(f"A trial of a new drug for {cond}", ["Group", meas], [["No treatment", none], ["Placebo pill", plac], ["Drug", drug]])
    if d == "easy":
        return _ask(rng, "How large was the placebo effect, compared with no treatment?", f"{plac - none} points", [(f"{plac} points", "Take away the people who improved with no treatment."), (f"{drug - plac} points", "That is what the drug adds to the placebo."), (f"{drug - none} points", "That compares the drug with no treatment."), (f"{none} points", "That is improvement without any treatment.")],
                    f"{plac} − {none} = {plac - none}: the part of the improvement that comes from expecting to improve.", stim, rank=False)
    if d == "medium":
        return _ask(rng, "How much improvement is due to the drug itself, beyond what people's expectations produce?", f"{drug - plac} points", [(f"{drug - none} points", "Part of that comes from expecting to improve."), (f"{plac - none} points", "That is the placebo effect."), (f"{drug} points", "Take away the improvement in the placebo group."), (f"{plac} points", "That is the improvement in the placebo group.")],
                    f"The placebo group had the same expectations but no active drug, so the drug's own effect is {drug} − {plac} = {drug - plac}.", stim, rank=False)
    right, wrong = both_ways(["The drug works better than a placebo", "The drug works no better than a placebo"], ["its group clearly did better than the placebo group", "its group did about as well as the placebo group"],
                             "The drug works better than a placebo" if works else "The drug works no better than a placebo", "its group clearly did better than the placebo group" if works else "its group did about as well as the placebo group",
                             lambda v, r: "Compare the drug with the placebo, not with no treatment.")
    return _ask(rng, "People were assigned to the groups at random, and neither they nor their doctors knew which pill was which. What do the results suggest?", right, wrong,
                f"The drug group improved {drug}% and the placebo group {plac}%. " + ("The gap is the drug's own effect." if works else "Beating “no treatment” is not enough: the placebo did that too."), stim)


course("appsych", ("psy_research", study_design, 8), ("psy_research", score_sets, 5), ("psy_research", scatterplots, 4), ("psy_neurons", action_potential, 4), ("psy_brain", hypnogram, 2), ("psy_brain", threshold_curve, 4), ("psy_brain", weber, 4), ("psy_perception", framing_table, 5),
       ("psy_memory", serial_position, 3), ("psy_memory", practice_schedules, 3), ("psy_intelligence", normal_scores, 5), ("psy_development", age_designs, 4), ("psy_learning", conditioning_curve, 4), ("psy_social", group_effects, 4),
       ("psy_personality", trait_profiles, 4), ("psy_personality", arousal_curves, 2), ("psy_health", health_scatter, 3), ("psy_disorders", twin_table, 4), ("psy_treatment", drug_trial, 4))
