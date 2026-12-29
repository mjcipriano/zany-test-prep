"""AP Psychology by official topic, part 2: Unit 2 (topics 2.1 to 2.8) and Unit 3 (3.1 to 3.9).

See topics_appsych.py. Every study described here is invented for practice unless a name and a
date say otherwise."""
from __future__ import annotations

import math

from . import figures as F
from .ap_core import Degenerate, dec
from .ap_core import table as data_table
from .ap_data import ask
from .topics import table
from .topics_appsych import APPLY, one, report, report_and_table, scene, study

TAGS = ["psychology"]

# ==================================================================== computed families


def forgetting_curve(rng, d):
    """How much of a list is left after some days: fast at first, then slowly."""
    left, k = rng.choice([18, 20, 22, 24]), rng.choice([0.75, 0.9, 1.1])
    n = rng.choice([40, 50, 60])
    days = list(range(0, 9))
    ys = [round(left + (100 - left) * math.exp(-k * t)) for t in days]
    what = rng.choice(["word pairs in a new language", "made-up syllables", "names of strangers", "facts about a country", "steps of a dance"])
    stim = F.stimulus(F.line_graph(f"Recall of {n} {what}, each tested once", "Days since learning", "Recalled (%)", (0, 8, 1), (0, 100, 20), [("Recalled", list(zip(days, ys)))]))
    if d == "easy":
        a = rng.choice([1, 2])
        return ask(rng, f"About what percent had been forgotten after {a} day{'s' * (a > 1)}?", f"{100 - ys[a]}%", [(f"{ys[a]}%", "That is what was still recalled."), (f"{100 - ys[3 - a]}%", f"That is what had been forgotten after {3 - a} day{'s' * (a == 1)}."),
                   (f"{100 - ys[5]}%", "That is what had been forgotten after 5 days."), (f"{ys[a - 1] - ys[a]}%", "That is the loss on the second day alone.")],
                   f"After {a} day{'s' * (a > 1)} the line is at about {ys[a]}%, so {100 - ys[a]}% had been forgotten.", stim, tags=TAGS, rank=False)
    if d == "medium":
        early, late = ys[0] - ys[1], ys[3] - ys[6]
        return ask(rng, "Which statement fits the curve?", f"More was lost on the first day ({early} points) than from day 3 to day 6 ({late} points)",
                   [(f"More was lost from day 3 to day 6 ({early} points) than on the first day ({late} points)", "Read the two drops again. The curve is steepest at the start."), (f"The same amount was lost on each day, about {round((ys[0] - ys[8]) / 8)} points", "That would be a straight line."),
                    (f"Nothing at all was left after day 8, a loss of {ys[0]} points", f"On day 8 about {ys[8]}% is still there.")],
                   f"The line falls from {ys[0]}% to {ys[1]}% in one day, and only from {ys[3]}% to {ys[6]}% in the three days from day 3 to day 6. Forgetting is fast at first and then levels off.", stim, tags=TAGS)
    if rng.random() < 0.5:
        kept = [round(n * ys[i] / 100) for i in (1, 7)]
        gap = kept[0] - kept[1]
        if gap < 4 or any(abs(v - gap) < 3 for v in (ys[1] - ys[7], *kept, n - kept[1])):
            raise Degenerate                          # "about how many" needs options well apart
        return ask(rng, f"There were {n} items. About how many fewer were recalled after 7 days than after 1 day?", kept[0] - kept[1],
                   [(ys[1] - ys[7], "That is the difference in percentage points. Turn it into items."), (kept[0], "That is the number recalled after 1 day."), (kept[1], "That is the number recalled after 7 days."), (n - kept[1], "That is the number forgotten after 7 days.")],
                   f"After 1 day {ys[1]}% of {n} is about {kept[0]}; after 7 days {ys[7]}% is about {kept[1]}. The difference is {kept[0] - kept[1]}.", stim, tags=TAGS, rank=False)
    day = rng.choice([1, 2, 3])
    return ask(rng, f"A student reviews the list once, {day} day{'s' * (day > 1)} after learning it. How would the rest of the curve most likely change?", "It would jump up on that day and then fall more slowly",
               [("It would jump up on that day and then fall more quickly", "A review slows later forgetting. It does not speed it up."), ("It would stay flat from that day on, with no more forgetting", "One review slows forgetting. It does not stop it."),
                ("It would not change, since the list was learned only once", "A review is a second chance to encode the list and to practice retrieving it.")],
               f"After {day} day{'s' * (day > 1)} recall is at about {ys[day]}%. A review brings it back up, and each spaced review makes the next stretch of the curve less steep.", stim, tags=TAGS)


def _pecks(rng, kind):
    """[(minute, total responses)] and the reinforced points for one schedule over 10 minutes."""
    pts, marks, total = [(0, 0)], [], 0
    if kind == "FI":
        gap = 2.5
        for c in range(4):
            top = rng.choice([44, 48, 52])
            for f, share in ((0.4, 0.04), (0.6, 0.14), (0.8, 0.42), (1.0, 1.0)):
                pts.append((round(c * gap + f * gap, 2), total + round(top * share)))
            total += top
            marks.append(pts[-1])
    elif kind == "VI":
        for t in range(1, 11):
            total += rng.choice([15, 16, 17])
            pts.append((t, total))
        marks = [pts[i] for i in rng.choice([(1, 4, 6, 9), (2, 3, 7, 10), (1, 5, 8, 10), (3, 4, 8, 9)])]
    elif kind == "FR":
        t = 0.0
        while t < 9.2:
            t += 1.3
            total += 80
            pts.append((round(t, 2), total))
            marks.append(pts[-1])
            t += 0.7
            pts.append((round(min(t, 10), 2), total))
    else:
        for t in range(1, 11):
            total += rng.choice([56, 58, 60])
            pts.append((t, total))
        marks = [pts[i] for i in rng.choice([(1, 2, 5, 6, 9), (2, 3, 4, 7, 10), (1, 4, 5, 8, 9), (1, 3, 6, 7, 10)])]
    return pts, marks


_NAMES = {"FI": "Fixed-interval", "VI": "Variable-interval", "FR": "Fixed-ratio", "VR": "Variable-ratio"}
_SHAPE = {"FI": "a pause after each reward and then faster and faster responses as the next one comes due, which gives a scalloped line",
          "VI": "a slow, steady climb, because a reward may come at any moment and responding faster does not bring it sooner",
          "FR": "a fast run to each reward and then a short, flat pause, which gives a line like steps",
          "VR": "a fast, steady climb with no pauses, because the very next response may be the one that pays"}
# Both variable schedules give a steady line. Only its steepness tells them apart, and a single line has nothing to
# compare it with, so the two are never offered for the same line.
_STEADY = {"VI": "VR", "VR": "VI"}
_JOBS = {"FR": [("A baker earns a bonus for every {n} loaves he shapes.", "loaves", "He has shaped {t}. How many bonuses has he earned?"), ("A shop gives a free coffee after every {n} coffees bought.", "coffees", "A customer has bought {t}. How many free coffees has she earned?"),
                ("A game gives a new life for every {n} stars collected.", "stars", "A player has collected {t}. How many new lives has he earned?")]}


def schedule_graph(rng, d):
    """Cumulative records of the four partial schedules (essential knowledge 3.8.A.5)."""
    if d == "medium" and rng.random() < 0.4:
        story, unit, tail = rng.choice(_JOBS["FR"])
        n, times = rng.choice([8, 10, 12, 15, 20]), rng.randint(4, 9)
        extra = rng.randint(2, n - 1)
        total = n * times + extra
        stim = data_table("Two ways of paying for the same work", ["Plan", "Paid"], [["A", f"every {n} {unit}"], ["B", "every Friday"]])
        return ask(rng, f"Plan A: {story.format(n=n)} {tail.format(t=f'{total} {unit}')} Which kind of schedule is plan A?", f"{times}, on a fixed-ratio schedule",
                   [(f"{times}, on a fixed-interval schedule", "The number is right. The reward depends on how much is done, not on time."), (f"{times + 1}, on a fixed-ratio schedule", f"The last {extra} {unit} do not make up a full {n}."),
                    (f"{times + 1}, on a variable-ratio schedule", f"The number needed is always {n}, so it is fixed, and the last {extra} do not make up a full {n}.")],
                   f"{n} × {times} = {n * times}, which leaves {extra} over. A set number of responses for each reward is a fixed-ratio schedule. Plan B, paid by time, is closer to an interval schedule.", stim, tags=TAGS)
    kind = rng.choice(list(_NAMES))
    if d == "hard":
        a, b = rng.sample(["FI", "VI", "FR", "VR"], 2)
        (pa, _), (pb, _) = _pecks(rng, a), _pecks(rng, b)
        top = math.ceil(max(pa[-1][1], pb[-1][1]) / 100) * 100
        stim = F.stimulus(F.graph("Lever presses of two rats, added up over 10 minutes", "Minutes", "Total", (0, 10, 2), (0, top, 100 if top <= 500 else 200), lines=[F.line("Rat A", pa, label_at="none"), F.line("Rat B", pb, label_at="none", dashed=True)], legend=True,
                                  alt="Rat A: " + ", ".join(f"({x}, {y})" for x, y in pa) + ". Rat B: " + ", ".join(f"({x}, {y})" for x, y in pb) + "."))
        lab = lambda x, y: f"Rat A: {_NAMES[x].lower()}; Rat B: {_NAMES[y].lower()}"
        c, e = [k for k in _NAMES if k not in (a, b)]
        if c == _STEADY.get(a) or e == _STEADY.get(b):                 # see _STEADY
            c, e = e, c
        note = lambda x, y: ("Rat A is right. " if x == a else f"Rat A's line shows {_SHAPE[a]}: {_NAMES[a].lower()}. ") + ("Rat B is right." if y == b else f"Rat B's line shows {_SHAPE[b]}: {_NAMES[b].lower()}.")
        return ask(rng, "Which schedules of reinforcement best fit the two lines?", lab(a, b), [(lab(x, y), note(x, y)) for x, y in ((a, e), (c, b), (c, e))],
                   f"Rat A shows {_SHAPE[a]} ({_NAMES[a].lower()}). Rat B shows {_SHAPE[b]} ({_NAMES[b].lower()}).", stim, tags=TAGS)
    pts, marks = _pecks(rng, kind)
    top = math.ceil(pts[-1][1] / 100) * 100
    stim = F.stimulus(F.graph("Pecks of one pigeon, added up over 10 minutes", "Minutes", "Total", (0, 10, 2), (0, top, 50 if top <= 200 else 100), lines=[F.line("", pts, label_at="none")], points=[F.point(x, y) for x, y in marks],
                              alt="Total pecks: " + ", ".join(f"({x}, {y})" for x, y in pts) + ". Dots mark a delivery of grain at " + ", ".join(f"minute {x}" for x, _ in marks) + "."))
    if d == "easy":
        wrong = [(_NAMES[k], f"That schedule gives {_SHAPE[k]}.") for k in _NAMES if k != kind and k != _STEADY.get(kind)]
        if kind in _STEADY:
            wrong.append(("Continuous", f"Then every peck would bring grain. Here there are {len(marks)} deliveries for {pts[-1][1]} pecks."))
        return ask(rng, "Each dot marks a delivery of grain. Which schedule of reinforcement gives a record of this shape?", _NAMES[kind], wrong,
                   f"The line shows {_SHAPE[kind]}.", stim, tags=TAGS)
    why = {"FI": ("Pecking early brings nothing, since the grain comes only after a set time", "a set time has to pass"), "VI": ("The time until the next grain keeps changing, so it pays to keep checking", "the time keeps changing"),
           "FR": ("The bird rests after grain, since a full set of pecks lies ahead again", "a set number of pecks is needed"), "VR": ("Any peck may be the one that pays, and faster pecking brings grain sooner", "the number of pecks needed keeps changing")}
    return ask(rng, "Each dot marks a delivery of grain. What best explains the shape of the line?", why[kind][0],
               [(why[k][0], f"That is the pattern of a {_NAMES[k].lower()} schedule, in which {why[k][1]}. It gives {_SHAPE[k]}.") for k in _NAMES if k != kind and k != _STEADY.get(kind)]
               + ([("Every single peck brings grain, so the bird has no reason to stop or to slow down", f"That would be continuous reinforcement. Here there are only {len(marks)} deliveries for {pts[-1][1]} pecks.")] if kind in _STEADY else []),
               f"This is a {_NAMES[kind].lower()} record: {_SHAPE[kind]}.", stim, tags=TAGS)


def ratio_iq(rng, d):
    """The early formula: mental age divided by chronological age, times 100."""
    names = rng.sample(["Ada", "Ben", "Cora", "Dev", "Elif", "Finn"], 3)
    ages, mental = [], []
    for _ in names:
        for _ in range(200):
            c = rng.choice([5, 8, 10, 12])
            m = rng.randint(c - 2, c + 3)
            if m != c and (m * 100) % c == 0 and (m, c) not in zip(mental, ages):
                break
        else:
            raise Degenerate
        ages.append(c)
        mental.append(m)
    iq = [m * 100 // c for m, c in zip(mental, ages)]
    if len(set(iq)) < 3:
        raise Degenerate
    stim = data_table("Results of an early intelligence test", ["Child", "Age", "Mental age"], [[n, c, m] for n, c, m in zip(names, ages, mental)])
    say = "Early tests gave IQ as mental age divided by actual (chronological) age, times 100. "
    i = rng.randrange(3)
    if d == "easy":
        return ask(rng, say + f"What is {names[i]}'s IQ?", iq[i], [(dec(ages[i] * 100 / mental[i], 0), "That divides actual age by mental age. Turn it around."), (100 + (mental[i] - ages[i]), "That adds the difference in years to 100."), (100, "That is the IQ of a child whose mental age and actual age are the same."), (mental[i] * 10, "Divide by the actual age, then multiply by 100.")],
                   f"{mental[i]} ÷ {ages[i]} × 100 = {iq[i]}.", stim, tags=TAGS, rank=False)
    if d == "medium":
        hi, lo = iq.index(max(iq)), iq.index(min(iq))
        big = max(range(3), key=lambda k: mental[k])
        if big == hi:
            raise Degenerate
        return ask(rng, say + "Which child has the highest IQ?", f"{names[hi]}, with {iq[hi]}", [(f"{names[big]}, with {iq[big]}", f"The mental age of {mental[big]} is the highest, but it has to be compared with the child's age."), (f"{names[({0, 1, 2} - {hi, big}).pop()]}, with {iq[({0, 1, 2} - {hi, big}).pop()]}", "Work out the other two as well."),
                   (f"{names[big]}, with {mental[big] * 10}", "Divide the mental age by the actual age before multiplying by 100.")],
                   f"The scores are {', '.join(f'{n} {q}' for n, q in zip(names, iq))}. What counts is mental age compared with actual age, not mental age alone.", stim, tags=TAGS)
    m, c = mental[i], ages[i]
    old = rng.choice([40, 50, 60])
    adult = rng.choice([20, 24])
    return ask(rng, say + f"Suppose a person of {old} has a “mental age” of {adult}, because skills on the test level off at about that age. What IQ does the formula give, and what does this show?", f"{adult * 100 // old}; the formula does not work for adults",
               [(f"{round(old * 100 / adult)}; the formula does not work for adults", "The conclusion is right, but the division is upside down."), (f"{adult * 100 // old}; ability falls by half or more in adult life", "The number falls because the person's age goes up while the score stays level, not because ability is lost."),
                (f"{round(old * 100 / adult)}; ability goes on rising through adult life", "The division is upside down, and the score has stayed level.")],
               f"{adult} ÷ {old} × 100 = {adult * 100 // old}, for someone who does as well as ever. That is why today's tests compare people with others of their own age, with the average set at 100.", stim, tags=TAGS)


COURSE = {"appsych": [("psy_memory", forgetting_curve, 3), ("psy_learning", schedule_graph, 5), ("psy_intelligence", ratio_iq, 2)]}

# ==================================================================== Unit 2

_P, _M, _I = "psy_perception", "psy_memory", "psy_intelligence"
PERCEPTION = [
    study("road-in-the-painting", "easy", scene(
        "A road in a painting",
        "A painter wants a flat canvas to look deep. The two edges of her road draw together toward the top. Pebbles in front are painted one by one, and farther up they blend into a smooth gray. A fence post covers part of a cow. The hills at the back are pale and blurred."),
        (_P, "Which depth cue do the edges of the road give?", "Linear perspective",
         [("Texture gradient", "That is the change from separate pebbles to smooth gray."), ("Interposition", "That is the fence post in front of the cow."), ("Retinal disparity", "That needs two eyes and a real scene. A flat canvas looks the same to both.")],
         "Parallel lines seem to meet in the distance. The closer together they are, the farther away they look."),
        (_P, "Why does the cow look farther away than the post?", "The post covers part of it",
         [("It is painted with less detail", "That is relative clarity, the cue used for the hills."), ("It takes up more of the canvas", "Between things of a similar kind, a larger image looks closer, not farther."), ("The two eyes turn inward to see it", "That is convergence, a cue for real objects close to the face.")],
         "When one thing blocks the view of another, it is seen as closer. The cue is called interposition."),
        (_P, "Would the painting lose its depth for a viewer who covers one eye?", "No, because each of these cues works with a single eye",
         [("No, because retinal disparity works with a single eye", "The answer is right, but retinal disparity compares the images of two eyes."), ("Yes, because each of these cues needs both of the eyes", "Perspective, texture, interposition and clarity are monocular cues."),
          ("Yes, because one eye alone cannot see any color or detail", "One eye sees both.")],
         "Monocular cues can be drawn on a flat surface. Binocular cues cannot, because both eyes get the same picture from a canvas.")),
    one("thread-the-needle", "medium", _P, "With one eye closed, threading a needle is harder. Which cue is lost?", "Retinal disparity, the small difference between the two eyes' images",
        [("Relative size, the smaller image that an object far away gives", "One eye is enough for this cue."), ("Apparent movement, the sense that a still object is moving", "This is not a cue to depth."), ("Linear perspective, the meeting of parallel lines far away", "One eye is enough for this cue, and it is of no use with a needle.")],
        "The eyes are a few centimeters apart, so each gets a slightly different view. The brain uses the difference to judge depth, above all close to the face."),
    one("groups-of-dots", "easy", _P, "Twelve identical dots are printed in three clusters of four, with wide gaps between the clusters. People say that they see “three groups,” not “twelve dots.” Which Gestalt principle is at work?", "Proximity",
        [("Similarity", "All twelve dots look the same, so likeness cannot sort them into groups."), ("Closure", "Closure fills in the gaps of an incomplete shape."), ("Figure and ground", "That is the splitting of a scene into an object and its background.")],
        "Things that are close together are seen as belonging together."),
    one("broken-circle", "easy", _P, "A logo is made of four curved strokes with gaps between them, yet everyone calls it a circle. Which Gestalt principle explains this?", "Closure",
        [("Proximity", "Proximity groups things that are near one another. It does not fill in a missing outline."), ("Similarity", "Similarity groups things that look alike."), ("Interposition", "That is a cue to depth: the nearer object hides part of the farther one.")],
        "The mind fills in the gaps and sees a complete, familiar shape."),
    one("faces-or-vase", "medium", _P, "In a black-and-white picture people see a white vase one moment and two black faces the next, but never both at once. What changes from one moment to the next?", "Which part is taken as the figure and which as the ground",
        [("Which of the two eyes sends its image to the brain", "The picture flips with one eye closed as well."), ("How much light the white part of the picture gives back", "The picture itself does not change."), ("How far away from the viewer the picture seems to be", "The distance stays the same.")],
        "We see a scene as an object (the figure) against a background (the ground). When either part can be the object, perception switches back and forth."),
    one("white-shirt-at-dusk", "medium", _P, "As the evening gets dark, far less light reaches your eyes from a friend's white shirt, but the shirt still looks white. What is this called?", "Perceptual constancy",
        [("Sensory adaptation", "That is a loss of sensitivity to something that does not change. Here the light does change."), ("Apparent movement", "Nothing seems to move."), ("Change blindness", "That is missing a change in a scene because attention was elsewhere.")],
        "The image on the retina changes all the time, but we go on seeing objects with the same size, shape and color. The brain allows for the light, the distance and the angle."),
    one("arrow-of-lights", "easy", _P, "Lamps along a road sign switch on and off one after another, and drivers see an arrow gliding to the left. What is this?", "Apparent movement",
        [("Convergence", "That is the turning inward of the eyes toward a near object."), ("Texture gradient", "That is a cue to depth."), ("Selective attention", "That is concentrating on one thing out of many.")],
        "Nothing moves. Still images shown one after another at the right speed are seen as movement. Films work in the same way."),
    study("the-new-clerk", "medium", report_and_table(
        "The new clerk",
        "At a hotel desk a clerk hands a guest a form, bends down behind the desk and stays there. A different person stands up and takes the form back. Half of the guests, chosen at random, had been told to remember a six-digit booking number.",
        "Guests who noticed the new person", ["Task", "Guests", "Noticed"], [["No number", "60", "31"], ["Remember number", "60", "16"]]),
        (_P, "What do the guests who noticed nothing show?", "Change blindness",
         [("The cocktail party effect", "That is noticing something that matters to you, such as your name, in a crowd."), ("Hindsight bias", "That is believing afterward that one knew it all along."), ("Perceptual constancy", "That is seeing an object as the same while its image changes. Here the person really was a different one.")],
         "People often miss even a large change in a scene when attention is somewhere else, for example on a form."),
        (_P, "What is the independent variable in the hotel study?", "Whether a guest had to remember a number",
         [("Whether a guest noticed the new person", "That is the dependent variable, the outcome that was measured."), ("Whether the clerk was replaced by another", "The clerk was replaced for everyone, so this did not vary."), ("Whether a guest was staying at the hotel", "Every guest in the study was staying there, so this did not vary.")],
         "The researchers decided by chance who would carry a number in mind. That is the one thing that differed between the groups by design."),
        (_P, "Which conclusion do the results support?", "A load on memory leaves less attention for the scene",
         [("Most people notice when someone they talk to is replaced", "Without the task, 31 of 60 noticed, and with it, 16 of 60."), ("People with good memories are the ones who notice changes", "Nobody's memory was tested."),
          ("A six-digit number makes people see worse than before", "Their eyes were not affected. Their attention was.")],
         "About half noticed without the extra task (31 of 60) and about a quarter with it (16 of 60). Since chance formed the groups, the task is the likely cause.")),
    one("name-across-the-room", "easy", _P, "Deep in a conversation at a loud wedding, Tariq suddenly hears his own name from another table. What does this show?", "The cocktail party effect",
        [("Bottom-up processing alone", "Many louder words reached his ears and were ignored. What the word meant to him mattered."), ("Sensory adaptation", "That would make him stop noticing the noise."), ("Change blindness", "He noticed something. He did not miss it.")],
        "Selective attention keeps out most of the noise, but things that matter to us, such as our own name, can break through."),
    one("thirteen-or-b", "medium", _P, "The same handwritten shape is read as “13” between 12 and 14, and as “B” between A and C. What does this show?", "Context and expectation shape what we perceive",
        [("The shape on the retina is different in the two cases", "The shape is the same. Only its neighbors change."), ("Letters are perceived more slowly than numbers are", "Speed was not measured."), ("Perception depends only on the details of the image", "Then the shape would be read in the same way both times.")],
        "This is top-down processing. What we expect, here from the neighboring signs, decides between two readings of the same image."),
    one("two-readings-of-a-gesture", "hard", _P, "People from two countries watch the same clip of two men who stand close together and talk loudly in a language that none of the viewers knows. Viewers from one country say that the men are arguing. Viewers from the other say that they are friends. What is the best explanation?",
        "Cultural experience gives each group a different schema for such talk", [("The two groups received different sensory information from the clip", "The clip was the same for both."), ("One of the groups used top-down processing and the other did not", "Both used what they knew. They knew different things."),
                                                                                 ("The viewers who saw an argument were paying closer attention", "Nothing suggests this. The two groups read the same details differently.")],
        "A schema is a framework built from experience. Where people usually stand close and speak loudly, the scene looks friendly. Culture filters perception."),
]

THINKING = [
    study("concert-in-the-storm", "medium", report_and_table(
        "A concert in a storm",
        "Adults read a short story and said what they would do: “You have a ticket for a concert tonight. A storm makes the drive slow and unpleasant, and the ticket cannot be sold or returned.” By chance, half read that the ticket had been free and half that it had cost $90.",
        "Would drive to the concert", ["Ticket", "People", "Would go"], [["Free", "120", "38%"], ["Cost $90", "120", "63%"]]),
        (_P, "What does the difference between the groups show?", "The sunk-cost fallacy",
         [("The gambler's fallacy", "That is believing that a chance event is “due.”"), ("The availability heuristic", "That is judging how likely something is by how easily examples come to mind."), ("Functional fixedness", "That is failing to see a new use for a familiar object.")],
         "The $90 is gone whether they go or stay. Only tonight matters: is the concert worth the drive? People who let money already spent decide are caught by the sunk-cost fallacy."),
        (_P, "Which feature allows a conclusion about cause?", "Chance decided which version each person read",
         [("All of the people were adults and read the same language", "That does not separate the effect of the price from other differences."), ("The two groups were large and equal in size", "Size makes the result steadier. It does not make it causal."),
          ("The story described a real problem that people know", "A lifelike story helps, but it does not show cause.")],
         "Random assignment makes the groups alike on average, so the price in the story is the likely reason for the difference."),
        (_P, "Which thought would best protect a person from this error?", "“If the ticket had been free, would I go?”",
         [("“How long did I have to work to pay for this ticket?”", "That turns attention to the money that is gone."), ("“How many of my friends have paid for tickets too?”", "What others have paid does not matter for this choice."), ("“What did I do the last time that there was a storm?”", "An old habit may not suit this case. That would be closer to a mental set.")],
         "The question takes the past cost out of the decision and leaves only what lies ahead.")),
    one("six-heads-in-a-row", "easy", _P, "A fair coin has come up heads six times in a row. Nadia bets on tails, because “tails is due.” What is her mistake?", "The gambler's fallacy",
        [("The sunk-cost fallacy", "That is going on with something because of what has already been put into it."), ("The availability heuristic", "That is judging how likely something is by how easily examples come to mind."), ("Confirmation bias", "That is looking for evidence that agrees with a belief.")],
        "The coin has no memory. The chance of tails is one half on every toss, whatever has happened before."),
    one("best-example-of-a-bird", "easy", _P, "Asked to name a bird, most people say “robin” or “sparrow,” and almost nobody says “penguin.” What does this show?", "People judge a category by its prototype",
        [("People have no schema for birds that cannot fly", "They know that a penguin is a bird. It is just not the best example."), ("People use an algorithm to search their memory", "An algorithm would go through every bird."), ("People are primed by the last bird that they saw", "Few of them have just seen a robin.")],
        "A prototype is the best example of a concept. The more something resembles it, the faster we recognize it as a member."),
    one("yellow-then-fruit", "medium", _P, "People read a list of colors that includes “yellow.” Asked afterward to name any fruit, they say “banana” far more often than people who did not read the list. What explains this?", "Priming",
        [("Framing", "That is presenting the same facts in a different way."), ("Chunking", "That is grouping items to remember more of them."), ("A mental set", "That is sticking to a method that has worked before.")],
        "Something seen or heard earlier makes related ideas easier to reach, often without the person knowing."),
    one("uses-for-a-parking-lot", "medium", _P, "A town asks its residents to send in every idea they can think of for an empty parking lot, however odd. Which kind of thinking does it hope for?", "Divergent thinking",
        [("Convergent thinking", "That is narrowing down to the one right answer."), ("Crystallized intelligence", "That is stored knowledge and vocabulary."), ("Functional fixedness", "That would be seeing the lot only as a place for cars.")],
        "Divergent thinking goes off in many directions, and it is a part of creativity. Choosing the one plan that fits the budget afterward takes convergent thinking."),
    one("planning-the-party", "medium", _P, "Since an injury to his frontal lobes, Mr. Hale knows how to cook each dish but cannot plan a dinner: he starts at random, forgets the goal and cannot stop himself from snacking. What has been affected?", "His executive functions",
        [("His semantic memory", "He still knows facts, including how each dish is made."), ("His crystallized intelligence", "What he learned in the past is still there."), ("His perceptual constancy", "Nothing is wrong with how he sees objects.")],
        "Executive functions let us set a goal, plan, keep on track and hold back impulses. They depend mainly on the frontal lobes."),
    one("old-schema-new-app", "medium", _P, "Dana believed that all librarians were strict. After a year of working with four easygoing ones, she thinks of librarians as people of all kinds. What has happened to her schema?", "Accommodation: the schema has changed to fit new information",
        [("Assimilation: new information has been fitted into the old schema", "Then she would still think librarians strict and explain the four away."), ("Priming: an earlier event has made one idea easier to reach", "Priming is short-lived. She has changed what she believes."),
         ("Extinction: the schema has faded away because it was not rewarded", "Extinction is about conditioned responses. Her idea has been revised, not lost.")],
        "Adults form and change schemas just as children do. Assimilation leaves the framework as it is; accommodation changes it."),
    one("news-of-burglaries", "hard", _P, "After a week of news about burglaries, residents of a town put the yearly number at about 900. The true figure is 210, lower than the year before. Which explanation fits, and what would a better judgment rest on?", "The availability heuristic; the actual count of burglaries",
        [("The representativeness heuristic; the actual count of burglaries", "That would be judging by likeness to a typical burglar or burglary. Here vivid news stories came to mind easily."), ("The availability heuristic; stories told by the victims", "The name is right. More stories would make the error worse."),
         ("The gambler's fallacy; the count for the year before", "Nobody claimed that a burglary was due.")],
        "Events that are easy to recall seem common. News reports make burglaries vivid but do not say how rare they are. A count does."),
]

MEMORY = [
    study("three-questions-about-a-word", "medium", report_and_table(
        "Three questions about a word",
        "Students saw 45 words, one at a time, and answered a question about each. For some words it was “Is it in capital letters?”, for some “Does it rhyme with train?” and for some “Would it fit in the sentence ‘He met a ___ in the street’?” Nobody was told about the memory test that followed.",
        "Words recognized later", ["Question about", "Recognized"], [["Letters", "17%"], ["Sound", "36%"], ["Meaning", "64%"]]),
        (_M, "Which model of memory do the results support?", "Levels of processing",
         [("The multi-store model", "It describes sensory, short-term and long-term stores. It does not predict this order."), ("Long-term potentiation", "That is a change at the synapses. The study did not look at neurons."), ("The forgetting curve", "It shows how memory falls with time. Here all words were tested at the same time.")],
         "The model predicts better memory for deeper processing: structural (how a word looks), then phonemic (how it sounds), then semantic (what it means)."),
        (_M, "Why did the researchers say nothing about a test beforehand?", "So that students would not rehearse the words in ways of their own",
         [("So that the study would count as naturalistic observation", "The researchers set the questions, so it is an experiment."), ("So that the students would feel that they had been treated fairly", "Holding back information is a small deception, and the students should be told of it afterward."),
          ("So that all three kinds of question would be equally difficult", "The surprise does not change how hard the questions are.")],
         "A student who expects a test might think about the meaning of every word, and the three conditions would no longer differ as planned."),
        (_M, "A classmate wants to use this result to study for biology. Which plan fits it best?", "Explain each term in her own words and link it to an example",
         [("Copy each term from the book five times in her best handwriting", "Copying is shallow: attention goes to the letters."), ("Say each term aloud until it sounds familiar", "This is about sound, the middle level."), ("Mark each term in the text with a bright color", "Color changes how the word looks. It does nothing for meaning.")],
         "Working with meaning is the deepest level. It gives a memory more connections by which to find it again.")),
    one("three-stores", "easy", _M, "According to the multi-store model, in which order does information pass through memory?", "Sensory, short-term, long-term",
        [("Short-term, sensory, long-term", "The senses come first."), ("Sensory, long-term, short-term", "Information reaches the short-term store before the long-term one."), ("Long-term, short-term, sensory", "That is the reverse order.")],
        "Sensory memory holds a great deal for a moment. What we attend to goes into short-term memory, and some of that is stored for the long term."),
    one("sparkler-in-the-dark", "medium", _M, "A child waves a sparkler in the dark, and you see a glowing line that is no longer there. A moment later you can still “hear” the last word that someone said. Which kinds of memory are these?", "Iconic memory, then echoic memory",
        [("Echoic memory, then iconic memory", "The names are right and the order is not. An icon is a picture; an echo is a sound."), ("Episodic memory, then semantic memory", "Those are long-term memories of events and of facts."), ("Procedural memory, then prospective memory", "Those are memories of skills and of plans.")],
        "Both are forms of sensory memory. The iconic trace of a sight lasts less than a second, and the echoic trace of a sound a few seconds."),
    study("two-things-at-once", "hard", report_and_table(
        "Two things at once",
        "While remembering seven digits by saying them over silently, students also did a second task. Baddeley's model of working memory has a phonological loop for sounds and words, a visuospatial sketchpad for images and places, and a central executive that directs attention.",
        "Digits remembered in order", ["Second task", "Mean (of 7)"], [["None", "6.6"], ["Say “the, the”", "4.1"], ["Track a dot", "6.3"]]),
        (_M, "Why did repeating “the, the” hurt memory for the digits more than tracking a dot?", "Both the digits and the word use the phonological loop",
         [("Both the digits and the word use the visuospatial sketchpad", "The sketchpad deals with images and places. The digits were held as sounds."), ("Saying a word takes more effort than following a moving dot", "Saying “the” is very easy. What matters is that it uses the same part."),
          ("The dot was tracked with long-term memory, which has no limit", "Following a dot in the moment uses working memory, the sketchpad.")],
         "Two tasks get in each other's way when they need the same part of working memory. Digits held as inner speech compete with spoken words."),
        (_M, "Which second task would most disturb a student who is remembering where seven chess pieces stand?", "Picturing a walk through a familiar building",
         [("Whispering the days of the week in order", "That uses the phonological loop and leaves the sketchpad free."), ("Humming a simple tune under her breath", "That is about sound."), ("Listening to a long list of names being read aloud", "Heard words go to the phonological loop.")],
         "The places of the pieces are held in the visuospatial sketchpad. Imagining a route needs the same part.")),
    one("call-at-noon", "easy", _M, "At breakfast Mr. Diaz tells himself to call his sister at noon, and at noon he does. Which kind of memory did he use?", "Prospective memory",
        [("Procedural memory", "That is memory for how to do something."), ("Episodic memory", "That is memory of events in one's own past."), ("Echoic memory", "That is the brief trace of a sound.")],
        "Prospective memory is remembering to do something in the future."),
    one("tie-a-shoe", "easy", _M, "Lin can tie her shoes in seconds but finds it nearly impossible to explain the steps in words. Which kind of memory is this?", "Procedural memory, a form of implicit memory",
        [("Semantic memory, a form of explicit memory", "Semantic memory is knowledge of facts, which can be put into words."), ("Episodic memory, a form of explicit memory", "Episodic memory is of events that one can describe."), ("Procedural memory, a form of explicit memory", "The kind is right, but it is implicit: hard to describe to others.")],
        "Skills are stored as procedural memories. We show that we have them by doing, not by telling."),
    one("synapses-that-strengthen", "medium", _M, "Two neurons fire together again and again, and afterward a weaker signal from the first is enough to set off the second. What is this called, and why does it matter?", "Long-term potentiation; it is thought to be how the brain stores memories",
        [("The refractory period; it keeps a neuron from firing again too soon", "The refractory period is a pause of a few thousandths of a second. It does not strengthen a connection."), ("Reuptake; it clears the messenger out of the gap between the two neurons", "Reuptake ends a signal. It does not make the next one stronger."),
         ("Neural pruning; it removes the connections that are not used", "Here a connection that is used grows stronger.")],
        "Learning changes the connections between neurons. A synapse that is used often passes signals on more easily, for hours, days or longer."),
    one("lunch-and-lecture", "medium", _M, "Without trying, Vera remembers what she ate for lunch and where she was sitting. The dates in the lecture afterward she had to repeat and write down. What is the difference?", "Lunch was processed automatically; the dates took effort",
        [("Lunch went into implicit memory; the dates into explicit memory", "Both can be described in words, so both are explicit."), ("Lunch was stored by its sound; the dates by the way they looked", "Nothing suggests this."), ("Lunch went into long-term memory; the dates stayed in sensory memory", "Sensory memory lasts a moment. She was able to write the dates down.")],
        "We encode place, time and everyday events automatically. New facts usually need effortful processing: attention, rehearsal, a link to what we know."),
    # 2.4 encoding
    one("rooms-of-the-house", "easy", _M, "To remember a speech, Iris pictures its first point at her front door, the second on the stairs and the third in the kitchen, and then walks through the house in her mind. Which strategy is this?", "The method of loci",
        [("Chunking", "Chunking groups items into units. She links each item to a place."), ("Distributed practice", "That is spreading study over several days."), ("The testing effect", "That is learning by retrieving. She has not tested herself yet.")],
        "“Loci” means places. Familiar places come in a fixed order, so each one brings back the point that was put there."),
    one("animals-in-a-tree", "medium", _M, "Two groups study the same 60 animals for ten minutes. One group gets a mixed list. The other gets a tree: birds, mammals and fish, each divided into smaller kinds. The second group recalls twice as many. Why?", "A hierarchy gives each item a place among related items",
        [("A tree takes less time to read, so items are seen more often", "Both groups had ten minutes, and the number of animals was the same."), ("A tree puts more of the items at the start and end of the list", "That is the serial position effect. A tree does not have more ends."), ("A mixed list is held in sensory memory and lost in a second", "They had ten minutes and recalled some of it.")],
        "Organizing is a form of encoding. When items are sorted into categories and smaller categories, recalling one brings back its neighbors."),
    one("grocery-list-without-paper", "medium", _M, "Marta reads a list of 15 groceries once and leaves it at home. Going by the serial position effect alone, which items is she most likely to forget?", "Those in the middle of the list",
        [("Those at the beginning of the list", "These get the most rehearsal: the primacy effect."), ("Those at the end of the list", "These are the freshest, at least if she shops at once: the recency effect."), ("Every third item on the list", "The effect follows position from either end, not a count of three.")],
        "First and last items are recalled best. If the walk to the store takes a while, the last items lose their advantage too, and the first ones hold up."),
    # 2.5 storing
    study("two-kinds-of-rehearsal", "medium", report_and_table(
        "Two ways to rehearse",
        "Students learned 24 facts about a town they had never visited. By chance, half were told to repeat each fact to themselves until the next one came. The others were told to think why each fact might be true. Everyone had the same time.",
        "Facts recalled (mean of 24)", ["Rehearsal", "At once", "A week later"], [["Repeat", "15.2", "5.1"], ["Think why", "16.0", "11.4"]]),
        (_M, "What are the two kinds of rehearsal called?", "Maintenance (repeat) and elaborative (think why)",
         [("Elaborative (repeat) and maintenance (think why)", "The names are the wrong way round. To elaborate is to add meaning."), ("Automatic (repeat) and procedural (think why)", "Those words describe kinds of processing and of memory, not of rehearsal."), ("Massed (repeat) and distributed (think why)", "Those describe the timing of study, and here it was the same.")],
         "Maintenance rehearsal keeps information in mind by repeating it. Elaborative rehearsal links it to what one already knows."),
        (_M, "Which statement fits both columns of the table?", "The two ways are about equal at first, but only one lasts",
         [("Thinking why is better at once and also a week later, by the same amount", "At once the difference is less than 1 fact; a week later it is more than 6."), ("Repeating is better at once, and thinking why is better a week later", "At once the two are nearly the same, and thinking why is slightly ahead."),
          ("Both groups forgot about the same number of facts in the week", "The first lost about 10 facts, the second fewer than 5.")],
         "Recall at once is 15.2 against 16.0. A week later it is 5.1 against 11.4. Repeating keeps facts available for a while and stores little."),
        (_M, "The researcher wants to rule out that the “think why” group simply had better memories to begin with. What has she already done about this?", "She let chance decide who used which kind",
         [("She gave the two groups an equal amount of time", "That keeps study time from being a confounding variable. It does not make the people alike."), ("She used facts about a town that nobody knew", "That keeps earlier knowledge from mattering. It does not even out memory ability."),
          ("She tested the two groups again after a week", "A second test shows how long the learning lasts.")],
         "Random assignment spreads good and poor memories over both groups.")),
    one("before-or-after-the-crash", "easy", _M, "Since a bicycle crash, Paul cannot remember the two years before it. He learns new names and new songs as easily as ever. What does he have?", "Retrograde amnesia",
        [("Anterograde amnesia", "Then he would be unable to form new memories. He can."), ("Infantile amnesia", "That is the lack of memories from the first years of life, and everyone has it."), ("Source amnesia", "That is forgetting where a memory came from.")],
        "“Retro” means back. Retrograde amnesia is the loss of memories from before an injury; anterograde amnesia is trouble forming new ones after it."),
    one("no-memory-of-being-two", "easy", _M, "Few adults can remember anything from before the age of about three. What is this called?", "Infantile amnesia",
        [("Retrograde amnesia", "That follows an injury or illness. This happens to everyone."), ("Encoding failure", "That is never having paid attention to something. Toddlers do pay attention."), ("Alzheimer's disease", "That is a disease of later life in which memory fails little by little.")],
        "The parts of the brain that store personal events, and the language to describe them, are still developing in the first years."),
    one("which-memory-fails-first", "medium", _M, "Mrs. Abara has Alzheimer's disease. She asks the same question five times in an hour, yet she plays hymns on the piano that she learned as a girl. What does this pattern show?", "New explicit memories suffer first; old skills can last longer",
        [("Old explicit memories suffer first; new skills can last longer", "It is the recent events that she loses, while something learned long ago remains."), ("Procedural memory suffers first; memory for facts can last longer", "Playing the piano is procedural, and she can still do it."),
         ("All of her memories suffer to the same degree from the start", "Then she could not play the hymns.")],
        "Alzheimer's disease damages the hippocampus early on, and new events are not stored. Skills depend on other parts of the brain and often hold up for longer."),
    one("every-day-since-1998", "hard", _M, "Given any date in the last 25 years, a woman can say what day of the week it was, what she did and what the weather was like, and diaries prove her right. On lists of random words she does no better than others. What does her case suggest?",
        "Autobiographical memory can be exceptional while other memory is ordinary", [("Highly superior memory of one's life comes from training with word lists", "On word lists she is ordinary."), ("Everyone stores each day in full, but few people try to recall it", "One unusual case does not show what is true of everyone."),
                                                                                      ("People with superior memory of their lives have no working memory", "She does as well as others on lists, so her working memory is there.")],
        "This is highly superior autobiographical memory, which is very rare. Because it is limited to a person's own life, it hints that there are biological processes for storing personal events."),
    one("how-much-how-long", "medium", _M, "Which row describes short-term memory?", "Row 2",
        [("Row 1", "Very large capacity for about a second describes sensory memory."), ("Row 3", "Nearly unlimited capacity for up to a lifetime describes long-term memory."), ("Row 4", "No store holds a few items for a lifetime and no more.")],
        "Without rehearsal, short-term memory holds a handful of items for about 15 to 30 seconds. The three stores differ in capacity, duration and content.",
        source=table("Stores of memory", ["Row", "Holds", "For about"], [["1", "very much", "a second"], ["2", "a few items", "half a minute"], ["3", "no known limit", "a lifetime"], ["4", "a few items", "a lifetime"]])),
    # 2.6 retrieving
    study("under-water-and-on-land", "medium", report_and_table(
        "The room where you learned it",
        "Eighty students learned 36 words, half of them in a small green office and half in a noisy cafeteria. The next day each group was split by chance: half took the test where they had learned the words, half in the other place.",
        "Words recalled (mean of 36)", ["Learned in", "Office test", "Cafe test"], [["Office", "19", "13"], ["Cafeteria", "12", "17"]]),
        (_M, "Which effect do the results show?", "Context-dependent memory",
         [("State-dependent memory", "That is about the state of the body, such as being tired. Here it is the place that matches or not."), ("Mood-congruent memory", "That is about a mood that matches the memory."), ("The serial position effect", "That is about the order of the items in a list.")],
         "Recall was better when the place of the test was the place of learning: 19 and 17 against 13 and 12. The surroundings serve as retrieval cues."),
        (_M, "Which comparison rules out the idea that the office is simply a better place to take a test?", "Students who learned in the cafeteria did worse on the office test",
         [("Students who learned in the office did better on the office test", "Taken alone, this would fit the idea that the office is better for everyone."), ("Students in the office learned more words than those in the cafeteria", "The table shows recall on the test, not learning."),
          ("Students were split into two groups by chance on the second day", "That makes the groups alike. It is not a comparison of results.")],
         "If the office were better for everybody, both rows would be higher in the office column. For the cafeteria learners it is lower: 12 against 17."),
        (_M, "The exam will be in a hall where a student cannot study. What advice fits the finding best?", "Study in several places, so that no single place becomes the cue",
         [("Study only in the noisiest place that can be found", "Noise is not what helped. A match between the places did."), ("Study in one quiet place, and learn to picture nothing but the page", "Then recall may lean on that one place."), ("Study less, since the hall will block what was learned", "Students tested in the other place still recalled a third of the words.")],
         "Learning in varied places ties the material to many cues. Picturing the place of study during the exam can help as well.")),
    one("essay-or-choice", "easy", _M, "Which of these tasks asks for recall and not for recognition?", "Writing down the names of the seven continents",
        [("Picking a suspect out of a line of six people", "The face is there to be recognized."), ("Choosing the right word from four options on a test", "The options are cues, so this is recognition."), ("Telling which songs on a list you have heard before", "The titles are shown. You only have to know them again.")],
        "Recall brings something back with few or no cues. Recognition only asks whether something that is shown was met before, and it is usually easier."),
    one("sad-day-sad-memories", "medium", _M, "On a day when she feels low, Greta keeps thinking of old disappointments. When she is cheerful, happy holidays come to mind. What does this show?", "Mood-congruent memory",
        [("Context-dependent memory", "That is about place. Nothing is said about where she is."), ("Repression", "That is keeping painful memories out of mind. She is flooded with them."), ("Proactive interference", "That is old learning getting in the way of new learning.")],
        "A mood brings back memories that match it. This can keep a low mood going, because sad memories feed it."),
    one("tired-both-times", "medium", _M, "Volunteers who learned a list when very sleepy recall more of it when they are very sleepy again than when they are wide awake. What is this called, and what does it NOT mean?", "State-dependent memory; it does not mean that being sleepy is good for learning",
        [("Mood-congruent memory; it does not mean that being sleepy is good for learning", "Sleepiness is a state of the body, not a mood."), ("State-dependent memory; it does not mean that the state at the test has any effect", "It has: that is the finding."),
         ("Context-dependent memory; it does not mean that the place of the test matters", "Nothing is said about places. The match is in the state of the body.")],
        "A match between the state at learning and at the test helps retrieval. But people who are rested both times learn most of all."),
    study("test-or-reread", "hard", report_and_table(
        "Test yourself or read again?",
        "After reading a page on volcanoes, students were placed by chance in two groups. One read the page three more times. The other closed the book and wrote down what they remembered, three times. All then guessed how much they would know in a week.",
        "Percent recalled after 5 minutes and after a week, and what they had guessed for the week", ["Group", "5 min", "Guess", "Week"], [["Read again", "82", "72", "41"], ["Test yourself", "73", "58", "60"]]),
        (_M, "Which effect does the last column show?", "The testing effect",
         [("The spacing effect", "That needs study spread over several days. Both groups did everything in one sitting."), ("The primacy effect", "That is about the first items on a list."), ("The misinformation effect", "Nobody was given false details.")],
         "Retrieving something from memory strengthens it more than reading it again: 60% against 41% after a week."),
        (_M, "What does the column “Guess” show about the students' metacognition?", "Those who reread overrated how much they would remember",
         [("Those who tested themselves overrated what they would remember", "They guessed 58 and got 60, very close."), ("Both groups knew exactly how much they would remember", "The first group was off by 31 points."), ("Those who reread forgot less in a week than they expected", "They forgot more: they expected 72 and got 41.")],
         "Metacognition is thinking about one's own thinking. Rereading makes a page feel familiar, and the feeling is mistaken for knowledge. A self-test shows what is really there."),
        (_M, "Which result might lead a student to pick the worse method?", "The scores after 5 minutes",
         [("The scores after a week", "They favor the self-test, the better method."), ("The guesses of the second group", "They are close to the truth."), ("The number of times each group worked with the page", "It was the same for both, three times.")],
         "After 5 minutes the rereaders are ahead, 82 to 73. Judging by how well it went at first, a student would choose the method that loses more later.")),
    # 2.7 forgetting
    one("on-the-tip-of-the-tongue", "easy", _M, "Sofia knows that the actor's name begins with M and has three syllables, but the name will not come. An hour later it does. What does this show?", "A failure of retrieval, not of storage",
        [("A failure of encoding, not of retrieval", "The name was in memory all along, since it came back."), ("Memory lost through decay over time", "If it had faded away, it would not have come back an hour later."), ("A false memory put there by a question", "Nobody suggested a name to her.")],
        "This is the tip-of-the-tongue phenomenon. The memory is stored, and for the moment the right cue is missing."),
    one("elevator-buttons", "medium", _M, "Most people cannot draw the buttons of the elevator they use every day in the right places. What is the most likely reason?", "Encoding failure: they never paid attention to the details",
        [("Retrograde amnesia: they lost the details after an injury", "Nothing suggests an injury."), ("Repression: the details are upsetting, so they are kept out of mind", "Buttons are not upsetting."), ("Retroactive interference: other buttons have replaced the details", "The details were most likely never stored, so nothing was replaced.")],
        "Seeing something often is not enough. What we do not attend to does not get into long-term memory."),
    one("who-told-me-that", "medium", _M, "Aaron tells a friend a story about a shipwreck as something he read in the news. In fact it comes from a novel he read last year. What has happened?", "Source amnesia",
        [("Anterograde amnesia", "He remembers the story, so he can form new memories."), ("Encoding failure", "The story itself was stored well."), ("Proactive interference", "That is older learning getting in the way of newer learning.")],
        "He remembers the content and has forgotten, or mixed up, where it came from. False stories spread easily in this way."),
    study("balloon-ride", "hard", report(
        "A ride that never happened",
        "A psychologist asks the parents of 40 college students for true childhood events. She then tells each student about three true events and one false one: getting lost at a county fair. Over two weeks the students are asked three times to picture each event as vividly as they can. By the third session, 11 of the 40 describe the fair in detail. At the end she tells them which event was false."),
        (_M, "What best explains the detailed “memories” of the fair?", "Imagining an event again and again can make it feel remembered",
         [("The students had really been at the fair, and their parents forgot", "The event was chosen because the parents said that it had not happened."), ("Painful memories come back once a person feels safe enough", "This was not a hidden memory. It was a false one."),
          ("The students' memories of true events had faded with time", "That would explain missing memories, not a new one.")],
         "This is imagination inflation. Memory is constructive: each time we recall an event we rebuild it, and details that were only imagined can slip in."),
        (_M, "How should this finding affect the way a police officer questions a witness?", "Ask open questions, and do not suggest details",
         [("Ask the witness to imagine each detail that might have been there", "This is just what produced false memories here."), ("Repeat the same leading question until the witness is sure", "Repeating a suggestion makes it feel familiar, and the witness surer, but not more accurate."),
          ("Trust a memory more when it comes with many vivid details", "The false memories were vivid too.")],
         "Suggestions and repeated imagining can change what a witness remembers. An open question, such as “What did you see?”, puts nothing into the memory."),
        (_M, "Which ethical step did the psychologist take at the end?", "Debriefing",
         [("Random assignment", "That is a way to form groups. It is part of the design, not of ethics."), ("Informed assent", "That is the agreement of a child who is too young to consent."), ("Peer review", "That is the checking of a report by other experts.")],
         "The study used deception, so the participants had to be told the truth about it, and in particular which memory was false.")),
    one("kept-out-of-mind", "medium", _M, "A psychodynamic therapist says that a client cannot remember a frightening year because the memory would threaten the ego. Which explanation of forgetting is this, and what do critics say?", "Repression; it is hard to test, and extreme stress often makes memories stronger",
        [("Repression; it has been well tested, and most painful memories are lost for good", "People who have been through terrible events usually remember them all too well."), ("Encoding failure; the client paid no attention during the whole year", "The therapist says that the memory is there and is kept out of awareness."),
         ("Interference; later years have replaced the memory of that one", "The explanation given is defense, not competition between memories.")],
        "Repression is the idea that the mind pushes painful memories out of awareness. It belongs to psychodynamic theory. Memories “recovered” under suggestion can be false."),
]

INTELLIGENCE = [
    study("a-test-for-bus-drivers", "medium", report_and_table(
        "A test for bus drivers",
        "A city gives a written test to everyone who applies to drive a bus. A psychologist checks the test with 150 drivers.",
        "Correlations", ["Test score with", "r"], [["Same test, a month later", ".91"], ["Other half of the test", ".88"], ["Safety record after a year", ".08"]]),
        (_I, "What do the first two rows show?", "The test is reliable",
         [("The test is valid", "Agreeing with itself does not show that a test measures what it should."), ("The test is standardized", "That means that everyone takes it under the same conditions. The table does not say."), ("The test is free of bias", "Correlations of a test with itself cannot show this.")],
         "The first row is test-retest reliability, the second split-half reliability. Both are high, so the scores are consistent."),
        (_I, "What does the last row show?", "The test has little predictive validity",
         [("The test has little split-half reliability", "That is the second row, and it is high."), ("The test has little test-retest reliability", "That is the first row, and it is high."), ("The test has little to do with writing", "The last row is about safety, not writing.")],
         "The test is meant to pick safe drivers. Scores say almost nothing about later safety (r = .08), so it does not predict what it is supposed to predict."),
        (_I, "The city says, “Our test is consistent, so it is fair to hire by it.” What is the best reply?", "Consistent scores can be consistently beside the point",
         [("Consistent scores are proof that a test measures ability", "Reliability is needed for that, but it is not enough."), ("A test with 150 drivers is too small to show consistency", "150 people are enough for correlations as high as these."), ("A test that is consistent cannot be given more than once", "It was given twice. That is how the first row was found.")],
         "A bathroom scale that always reads 10 pounds too much is consistent and wrong. A test has to be reliable and valid.")),
    one("end-of-course-or-future", "easy", _I, "Which of these is an achievement test?", "A chemistry exam on what was taught in the fall",
        [("A test meant to predict who will do well in pilot training", "It looks ahead, so it is an aptitude test."), ("A test meant to show which students could learn languages easily", "It is about what they could learn, not about what they have learned: aptitude."), ("A questionnaire on which jobs a person would enjoy doing", "It measures interests, not knowledge.")],
        "Achievement tests measure what a person has learned. Aptitude tests try to predict how well a person will learn or perform later."),
    one("test-of-worry", "hard", _I, "A new scale is supposed to measure test anxiety. Which finding is evidence of its construct validity?", "High scorers also have faster heartbeats while waiting for an exam",
        [("People who take the scale again in two weeks get similar scores", "That is test-retest reliability."), ("Scores on odd and even items of the scale agree with one another", "That is split-half reliability."), ("Everyone takes the scale in the same room with the same instructions", "That is standardization.")],
        "Construct validity asks whether a test really measures the idea it is named after. If the scale measures test anxiety, its scores should go with other signs of it."),
    one("words-that-some-children-know", "medium", _I, "An intelligence test for children asks what a “toboggan” is. Children from warm regions miss the item more often, though they do as well as others on the rest of the test. What is the problem?", "The item depends on experience that not all children have",
        [("The item is too easy to tell the children apart", "It is easy for some and hard for others, for the wrong reason."), ("The children from warm regions have less general intelligence", "On the rest of the test they do as well as the others."), ("The test has not been given to the same children twice", "A second testing would give the same unfair result.")],
        "A test item can measure what a child has met with and not how the child thinks. Researchers try to build tests that are socio-culturally responsive and to remove such items."),
    one("worry-and-lift", "hard", _I, "Before a hard test, one group is told, “People like you usually do badly on this.” A second group is told, “The other group usually does badly on this.” Compared with a neutral group, the first scores lower and the second a little higher. What are the two effects called?", "Stereotype threat, then stereotype lift",
        [("Stereotype lift, then stereotype threat", "Threat lowers scores and lift raises them."), ("The Flynn effect, then the testing effect", "The Flynn effect is a rise in scores over generations; the testing effect is learning by retrieval."), ("Social loafing, then social facilitation", "Those are about working in groups and being watched.")],
        "Worry about confirming a stereotype may take up attention. Hearing that others are expected to do badly may give a small boost. Both can widen a gap between groups that is not a gap in ability."),
    one("spread-inside-the-group", "medium", _I, "The mean score of Group A on an intelligence test is 101 and of Group B 99. In each group scores run from below 70 to above 130. Which conclusion is justified?", "Knowing a person's group tells you almost nothing about that person's score",
        [("Nearly everyone in Group A scores higher than nearly everyone in Group B", "The ranges are the same, and the means differ by 2 points."), ("The difference between the groups must have been caused by their genes", "Nothing here shows a cause. Schooling, poverty and discrimination affect scores too."),
         ("The test cannot be a valid one, because the two groups have different means", "A difference of 2 points does not show that a test is invalid.")],
        "Scores vary far more within groups than between them. An average says little about any one member."),
    one("scores-that-closed-doors", "medium", _I, "During World War I, intelligence tests that assumed English were given to army recruits, many of them recent immigrants. Their low scores were then used as an argument for keeping other immigrants out. What was the main scientific error?", "The scores measured language and familiarity with American life",
        [("The scores were not compared with the age of the person", "Even a perfect comparison by age would not help a person who could not read the questions."), ("The scores were much too consistent from one testing to the next", "Consistency is not an error."), ("The scores were given for a group and not for each person", "Each recruit had a score of his own. That did not make the scores fair.")],
        "A test that needs English cannot measure the intelligence of someone who does not speak it. Scores have also been used to limit access to jobs, military ranks and schools."),
    one("grandparents-scores", "easy", _I, "Average scores on intelligence tests rose in many countries during the 20th century. Which explanation do most psychologists give?", "Better nutrition, health and schooling",
        [("A change in human genes over a few generations", "Genes do not change so fast in a whole population."), ("A rise in the number of gifted children being born", "The rise was in the average, across the whole population."), ("Tests that have become easier with every new edition", "The rise shows when people of different generations take the same test.")],
        "This is the Flynn effect. It shows that scores depend on living conditions and are not fixed by birth."),
    study("two-messages", "medium", report_and_table(
        "Two messages to students",
        "At a middle school 180 seventh graders were placed by chance in two online lessons. One said that the brain grows new connections when we work at hard problems. The other described the parts of the brain. Teachers did not know who had seen which lesson.",
        "Mean mathematics grade (0 to 100)", ["Lesson", "Fall", "Spring"], [["Brain grows", "74", "78"], ["Brain parts", "74", "73"]]),
        (_I, "Which belief did the first lesson try to build?", "A growth mindset",
         [("A fixed mindset", "That is the belief that ability is set at birth, the opposite of the message."), ("An external locus of control", "That is the belief that outside forces decide."), ("Crystallized intelligence", "That is stored knowledge, not a belief about it.")],
         "With a growth mindset a student sees ability as something that can be developed, and so a hard problem is a reason to try and not to give up."),
        (_I, "What was the purpose of the lesson on the parts of the brain?", "To make the groups alike in everything except the message",
         [("To teach the second group as much about growth as the first", "Its lesson said nothing about growth."), ("To find out which students already knew about the brain", "It was a lesson, not a test."), ("To keep the students from being placed in groups by chance", "They were placed by chance.")],
         "Without a comparison lesson, a gain might come from the attention alone or from an ordinary rise during the year. The control group shows what happens without the message."),
        (_I, "How should a careful reader put the result?", "The lesson raised grades by a few points in this school",
         [("The lesson shows that intelligence has no limits at all", "The study measured mathematics grades in one year, not the limits of intelligence."), ("The lesson proves that effort alone decides every grade", "A difference of 5 points in the spring leaves much to other causes."),
          ("The lesson had no effect, since the fall grades were equal", "Equal grades in the fall are the starting point. The effect shows in the spring.")],
         "The groups began at 74 and ended at 78 and 73. Chance formed the groups, so the lesson is the likely cause, but the gain is modest and comes from one school.")),
]

# ==================================================================== Unit 3

_D, _L = "psy_development", "psy_learning"
DEVELOPMENT = [
    # 3.1 themes and methods
    study("ten-years-of-shyness", "medium", report(
        "Ten years of shyness",
        "A research team rated how 240 children behaved with strangers at age 4, then rated the same children at 9 and at 14. The shyest at 4 were usually still among the shyer ones at 14, although nearly all had become more outgoing. By the last visit 71 families had moved away or dropped out."),
        (_D, "Which research design is this?", "Longitudinal",
         [("Cross-sectional", "That would compare children of 4, 9 and 14 at one time."), ("Experimental", "The researchers changed nothing."), ("A case study", "A case study looks closely at one person or a few, not at 240.")],
         "The same children were studied again as they grew older."),
        (_D, "Which theme of developmental psychology does the main finding speak to?", "Stability and change",
         [("Nature and nurture", "To separate these, one would compare relatives, such as twins or adopted children."), ("Continuous and discontinuous stages", "That asks whether growth is gradual or comes in steps. The finding is about whether a trait lasts."), ("Sensation and perception", "That is not a theme of development.")],
         "The children kept their place relative to others (stability) and grew more outgoing as a group (change). Both are true at once."),
        (_D, "Why might the 71 lost families weaken the conclusion?", "The families who left may have differed from those who stayed",
         [("The children who stayed must have been rated with a different scale", "Nothing says so. The same behavior was rated each time."), ("A study needs at least 200 children to show anything", "There is no such number. 169 children are still many."), ("The families who left can no longer give their consent", "They have used their right to withdraw.")],
         "People drop out of long studies for reasons, such as moving house often, that may be linked to what is being studied. Those who remain are then no longer typical.")),
    one("three-ages-one-week", "easy", _D, "In one week a team tests the reaction times of groups aged 20, 40, 60 and 80. What kind of design is this?", "Cross-sectional",
        [("Longitudinal", "That would test the same people as they grow older."), ("Naturalistic observation", "The people are tested, not watched in daily life."), ("Meta-analysis", "The team collects its own data and does not combine earlier studies.")],
        "People of different ages are compared at one time. It is quick, but the groups also grew up in different times, which can be mistaken for an effect of age."),
    one("ladder-or-ramp", "medium", _D, "One psychologist says that children's thinking grows like a plant, a little every day. Another says that it changes like a caterpillar into a butterfly, in steps. On which theme do they differ?", "Continuous and discontinuous development",
        [("The influence of nature and of nurture", "Neither says whether genes or experience are the cause."), ("Stability and change", "Both agree that thinking changes. They disagree about how."), ("Heredity and environment", "That is another name for nature and nurture.")],
        "The plant stands for continuous growth and the butterfly for discontinuous stages. Piaget's stages are an example of the second view."),
    one("which-design-for-which-question", "hard", _D, "A researcher has eight months and wants to know whether 6-year-olds and 12-year-olds solve a riddle in different ways. A second has twenty years and wants to know whether people who are cheerful at 15 are still cheerful at 35. Which designs suit them?",
        "Cross-sectional for the first, longitudinal for the second", [("Longitudinal for the first, cross-sectional for the second", "The first cannot wait six years, and the second has to follow the same people."), ("Cross-sectional for both", "A comparison of 15-year-olds with 35-year-olds today would not show whether anyone stayed cheerful."),
                                                                      ("Longitudinal for both", "To follow 6-year-olds until they are 12 takes six years, not eight months.")],
        "A difference between age groups can be found at one time. Whether individuals change or stay the same can be seen only by following them."),
    # 3.2 physical development
    one("alcohol-before-birth", "easy", _D, "Why are pregnant women advised not to drink any alcohol?", "Alcohol is a teratogen: it can harm the baby's development before birth",
        [("Alcohol is a hormone: it can bring on the child's puberty at too early an age", "Alcohol is a drug, and its harm before birth is to the brain and body."), ("Alcohol is a stimulant: it can make the baby move too much to grow", "Alcohol is a depressant."), ("Alcohol is a reflex: it can keep the baby from learning to feed", "A reflex is an automatic movement.")],
        "Teratogens are substances or infections that can damage a developing baby. Alcohol can cause lasting problems with growth, learning and behavior."),
    one("cheek-and-mouth", "easy", _D, "A nurse strokes a newborn's cheek, and the baby turns that way and opens its mouth. What is this?", "The rooting reflex",
        [("Imprinting", "That is a bond that some young animals form with the first moving thing they see."), ("Habituation", "That is a weaker response to something repeated."), ("Fine motor coordination", "That is control of small movements, such as picking up a pea, and it comes later.")],
        "The rooting reflex helps a baby to find milk. Reflexes such as this one show that the nervous system is developing as expected."),
    study("edge-of-the-glass", "medium", report(
        "The edge of the glass",
        "A strong sheet of glass runs over a table and on past its edge. Under the second half the floor lies far below, covered with the same checkered cloth. Ten-month-old babies are placed on the table side, and their mothers call from the other end. Most of the 30 babies crawl toward her, reach the edge and stop."),
        (_D, "What does the result suggest?", "Babies who can crawl can perceive depth",
         [("Babies are born with a fear of high places", "These babies are ten months old. They may have learned it, for example by crawling."), ("Babies do not recognize a mother's voice", "They crawled toward her until they reached the edge."), ("Babies cannot see the pattern on the cloth", "The pattern is the clue to depth, and they reacted to it.")],
         "They stopped where the floor seemed to drop. The apparatus is called a visual cliff."),
        (_D, "Why is this a clever way to study babies?", "Their behavior answers a question that they cannot answer in words",
         [("Their behavior at this age shows what they will be like as adults", "The study does not follow them."), ("They can be placed at random into different ages", "Age cannot be assigned."), ("They do not have to be protected from harm", "They do. The glass keeps them safe, and the parents have to agree.")],
         "Infants cannot tell us what they see. Researchers read it from what they do: crawling, sucking, turning the head, looking longer.")),
    one("sit-before-walk", "medium", _D, "Three healthy babies in one family sat, crawled and walked in the same order, but walked at 10, 12 and 15 months. What does this show about motor development?", "The order is much the same for all, while the timing varies",
        [("The timing is much the same for all, while the order varies", "It is the other way round: 10, 12 and 15 months are far apart."), ("The third baby has missed a critical period for learning to walk", "Fifteen months is well within the normal range."), ("Babies learn to walk only when an older child shows them how", "The order depends mainly on the maturing of the body.")],
        "Bodies mature in a similar sequence, from sitting to crawling to walking. Practice and genes affect how soon each step comes."),
    one("pea-and-ball", "easy", _D, "Which of these is a milestone of fine motor development?", "Picking up a raisin with thumb and finger",
        [("Kicking a ball across a yard", "This uses the large muscles of the leg: gross motor."), ("Climbing the stairs with one hand on the rail", "This uses the large muscles: gross motor."), ("Rolling over from back to front", "This moves the whole body: gross motor.")],
        "Fine motor skills use small muscles, above all in the hands. Gross motor skills use large ones, as in crawling and jumping."),
    one("goslings-behind-the-farmer", "medium", _D, "Newly hatched goslings see a farmer before they see any goose. They follow him around for weeks. What is this called, and what purpose does it serve?", "Imprinting; it keeps young animals close to a protector",
        [("Imprinting; it teaches young animals to find food by trial and error", "The name is right. The bond forms at once, without trial and error."), ("Rooting; it keeps young animals close to a protector", "The rooting reflex is a human baby's turning toward a touch on the cheek."),
         ("Conditioning; it rewards young animals for staying in a group", "No reward is needed. The first moving thing they see is enough.")],
        "Some birds bond with the first moving thing they see during a short period after hatching. In nature that is nearly always the mother."),
    one("ages-of-puberty", "medium", _D, "A class of 12-year-olds is measured. The girls are on average a little taller than the boys; four years later it is the reverse. What explains this?", "The growth spurt of puberty usually begins earlier in girls",
        [("The growth spurt of puberty happens only in girls", "Boys have it too, about two years later on average."), ("Girls stop growing taller as soon as their puberty begins", "The spurt comes with puberty. Growth ends some years later."), ("Boys have a longer childhood because they are taller", "This turns the cause and the result around.")],
        "Puberty is the period in which the body becomes able to reproduce. It brings a growth spurt and the sex characteristics, and its timing varies a good deal from person to person."),
    one("what-slows-with-age", "easy", _D, "Which change is typical of healthy aging in later adulthood?", "Slower reactions and less sharp hearing",
        [("A steady loss of vocabulary from about age 40", "Vocabulary holds steady or grows through most of adult life."), ("A second growth spurt in height", "Older people tend to become slightly shorter."), ("Loss of all memories from childhood", "That is not part of healthy aging.")],
        "Reaction time, flexibility, eyesight and hearing decline little by little, at different rates in different people. The ability to have children declines too, in women with menopause."),
    # 3.3 gender and sexual orientation
    study("toys-for-the-baby", "medium", report_and_table(
        "Which toy would you hand the baby?",
        "Eighty adults each spent ten minutes with the same nine-month-old. By chance, half were told that the baby was named Emma and half that the baby was named Jack. Hidden from view, an observer who could not hear the name noted which toy each adult offered first.",
        "Toy offered first", ["Told", "Doll", "Truck", "Ball"], [["Emma", "24", "5", "11"], ["Jack", "7", "22", "11"]]),
        (_D, "What does the study suggest about how gender influences development?", "Adults treat a child differently according to the gender they believe it has",
         [("Babies choose different toys to play with according to the sex they were born with", "The baby chose nothing. The adults did the choosing, and it was the same baby."), ("Adults who like dolls prefer to spend time with girls", "Chance decided which name an adult heard."),
          ("Babies behave differently as soon as they hear their own names", "It was the same baby, and the difference lies in what the adults did.")],
         "The baby was the same, so only the name can explain the difference. Being offered different toys, words and activities is one way in which children are socialized into gender roles."),
        (_D, "Which feature shows that this was an experiment and not an observation alone?", "The researchers decided by chance which name an adult was told",
         [("The observer stayed hidden and wrote down what the adults did", "This would be so in an observational study too."), ("The adults did not know that the choice of a toy was of interest", "This keeps them from acting to please. It does not make an experiment."),
          ("The toys were things that the adults could choose between freely", "A free choice is the outcome that was measured.")],
         "The name was the independent variable, set by the researchers and given out at random."),
        (_D, "Why was it important that the observer could not hear the name?", "Expectations about gender might have affected what was written down",
         [("The adults might have felt watched and offered no toy at all", "They did not know of the observer, whether or not the observer heard."), ("The baby might have looked at the observer and not at the toys", "The observer was hidden."),
          ("Knowing the name would have broken the rule of confidentiality", "The names were invented.")],
         "An observer who expects a doll for Emma might count an unclear case that way. Keeping the observer blind to the condition prevents this.")),
    one("sex-gender-role", "easy", _D, "In many places people expect women to care for sick relatives and men to repair the car. What are such expectations called?", "Gender roles",
        [("Secondary sex characteristics", "Those are changes of the body at puberty, such as a deeper voice."), ("Sexual orientation", "That is a person's lasting pattern of attraction to others."), ("Gender identity", "That is a person's own sense of being a man, a woman or another gender.")],
        "Gender roles are a culture's expectations of how men and women should act. They differ from place to place and change over time, which shows that they are learned."),
    one("boys-who-cook", "medium", _D, "When Leo, 5, plays at cooking, his uncle laughs and his grandmother says, “Good for you!” He goes on cooking at his grandmother's and stops when his uncle visits. Which theory explains this best?", "Learning theory: he learns from the reactions to what he does",
        [("Biological theory: his hormones decide what he likes to play", "His hormones do not change when his uncle visits."), ("Piaget's theory: he cannot yet think about abstract ideas", "That is true of 5-year-olds, but it does not explain why he plays in one place and not in the other."),
         ("Attachment theory: he is afraid to be apart from his caregiver", "Nothing shows fear of separation.")],
        "Children learn what is expected of their gender through approval and disapproval, and by watching others."),
    one("same-job-two-countries", "medium", _D, "In one country most computer programmers are men. In another about half are women, although the two countries test boys and girls equally well in mathematics. What does this suggest?", "Culture has a large part in the paths that men and women take",
        [("Women in the first country lack the ability to write programs", "The tests show equal ability in mathematics."), ("Men and women have the same interests in every country", "Then the shares would be alike, and they are not."), ("Biology decides who becomes a programmer in both countries", "Biology does not differ between the two countries in this way.")],
        "When the same occupation is shared out so differently, expectations, schooling and opportunity are more likely causes than anything fixed by sex."),
    one("volunteers-from-a-support-center", "hard", _D, "To learn how gay, lesbian and bisexual teenagers feel, a researcher surveys 90 who come to a counseling center. Two thirds report serious stress. Why can she not say that this is true of gay, lesbian and bisexual teenagers in general?",
        "Teenagers who come for counseling are likely to be under more stress than others", [("Teenagers were not placed at random into the group that was studied by the researcher", "Sexual orientation cannot be assigned, but even so the main fault lies in where she found them."), ("Teenagers cannot describe their own stress on a questionnaire", "They can, and such scales are widely used."),
                                                                                              ("Ninety teenagers are too few to work out a percentage", "A percentage can be worked out. The trouble is who the 90 are.")],
        "The sample was convenient and biased toward those who were looking for help. A sample drawn from schools across a region would come closer to the whole group."),
    one("family-acceptance", "hard", _D, "In a survey of 1,100 gay, lesbian and bisexual young adults, those whose families had been more accepting reported higher self-esteem (r = .37). Which statement is justified?", "Acceptance and self-esteem go together, but the study cannot show which leads to which",
        [("Acceptance raises self-esteem, because the correlation is positive and the sample large", "A large sample does not turn a correlation into a cause."), ("Self-esteem and acceptance are unrelated, because .37 is closer to 0 than to 1", ".37 is a moderate correlation, and in a sample of 1,100 it is far from chance."),
         ("Self-esteem would fall to zero in anyone whose family is not accepting", "A correlation of .37 leaves room for many exceptions.")],
        "Acceptance may well help. It is also possible that confident young people talk more openly at home, or that a third factor affects both. Researchers would follow the same people over time to learn more."),
    one("two-different-things", "medium", _D, "A student writes, “Gender identity is who you are attracted to.” What is the best correction?", "That is sexual orientation; gender identity is one's sense of one's own gender",
        [("That is a gender role; gender identity is what a culture expects of one's gender", "A gender role is the expectation of the culture. Neither is about attraction."), ("That is right; gender identity and sexual orientation are two names for one thing", "They are different. One is about oneself, the other about attraction to others."),
         ("That is biological sex; gender identity is the body with which one was born", "Biological sex refers to the body. It is neither attraction nor a sense of oneself.")],
        "Psychologists keep three things apart: sex (biological characteristics), gender identity (one's sense of one's own gender) and sexual orientation (one's pattern of attraction to others)."),
    # 3.4 cognitive development
    one("banana-telephone", "easy", _D, "Mia, 3, holds a banana to her ear and says, “Hello, Grandpa!” Which ability shows that she has reached Piaget's preoperational stage?", "She lets one thing stand for another",
        [("She can think about ideas that are purely abstract", "That comes with the formal operational stage."), ("She understands that an amount stays the same when its shape changes", "That is conservation, which comes with the concrete operational stage."),
         ("She searches for an object that has been hidden from her", "That is object permanence, which develops earlier, in the sensorimotor stage.")],
        "Pretend play uses mental symbols: the banana stands for a phone. Symbols are the great advance of the preoperational stage."),
    one("the-sun-is-tired", "easy", _D, "“The sun is going to bed because it's tired,” says a 4-year-old. What does Piaget call this way of thinking?", "Animism",
        [("Egocentrism", "That is trouble with taking another person's point of view."), ("Conservation", "That is knowing that an amount stays the same when its shape changes."), ("Accommodation", "That is changing a schema to fit new information.")],
        "Animism is the belief that lifeless things have feelings and intentions. It is typical of the preoperational stage."),
    study("juice-and-riddles", "medium", report(
        "Three children, two tasks",
        "Ana, Ben and Cal are tested one after another. Task 1: juice is poured from a wide glass into a tall, thin one. “Is there more juice now?” Task 2: “If all glorps are green, and Zed is a glorp, what color is Zed? What if all green things were made of glass?” Ana says that the tall glass has more. Ben says, “It's the same, you could pour it back,” but of task 2 he says, “There's no such thing as a glorp.” Cal enjoys both and invents a harder riddle."),
        (_D, "In which of Piaget's stages is Ben?", "Concrete operational",
         [("Preoperational", "That is Ana's stage. She goes by how the glass looks."), ("Formal operational", "That is Cal's stage. He reasons about things that do not exist."), ("Sensorimotor", "That is the stage of babies, before they use words and symbols easily.")],
         "Ben understands conservation and can reverse the pouring in his mind, but he needs real things to think about."),
        (_D, "What does “you could pour it back” show that Ben understands?", "Reversibility",
         [("Object permanence", "That is knowing that a hidden thing still exists."), ("Animism", "That is giving feelings to lifeless things."), ("Theory of mind", "That is knowing that others have thoughts of their own.")],
         "He can undo an action in his mind. This is what lets him see that nothing was added or taken away."),
        (_D, "What sets Cal's thinking apart from Ben's?", "He can reason about ideas that have no example in the real world",
         [("He can sort things into groups by their color and their size", "A child at the concrete stage can do this too."), ("He can remember much more of what the tester has just said to him", "Memory is not what the riddle tests."), ("He can see that the amount of juice has not changed", "Ben can do this too.")],
         "Formal operational thinking is abstract and hypothetical. Piaget held that not everyone reaches it.")),
    one("just-out-of-reach", "medium", _D, "Alone, Nora can solve 6-piece puzzles. With hints from her brother she manages 12 pieces. Even with help, 50 pieces are too many. According to Vygotsky, which puzzle will teach her the most now?", "One of about 12 pieces, done with some help",
        [("One of about 6 pieces, done without any help", "She can already do these. There is little left to learn."), ("One of about 50 pieces, done with some help", "This is beyond her even with help."), ("One of about 12 pieces, done without any help", "Alone she cannot yet do it.")],
        "The zone of proximal development lies between what a learner can do alone and what is out of reach even with help. Good help is scaffolding: it is taken away as skill grows."),
    one("lost-on-the-way-home", "medium", _D, "Mr. Kim, 81, sometimes searches for a word. Mr. Roy, 79, has gotten lost on the street where he has lived for 40 years and no longer knows what a key is for. Which statement is right?", "Mr. Roy's changes suggest dementia; Mr. Kim's are common in healthy aging",
        [("Mr. Kim's changes suggest dementia; Mr. Roy's are common in healthy aging", "Searching for a word now and then is common. Forgetting what a key is for is not."), ("Both show the ordinary loss of crystallized intelligence with age", "Stored knowledge holds up well in healthy aging."), ("Both show that fluid intelligence grows in the last years of life", "Fluid intelligence tends to decline.")],
        "Dementia is a loss of memory and thinking that is severe enough to interfere with daily life. It is caused by disease and is not a normal part of growing old."),
    one("two-kinds-of-smart", "medium", _D, "In a quiz team, Grandma answers most of the history questions and her grandson solves the new kind of number puzzle. Which pair of terms describes their strengths?", "Hers is crystallized intelligence, his is fluid",
        [("Hers is fluid intelligence, his is crystallized", "Fluid intelligence is for problems that are new. Crystallized intelligence is stored knowledge."), ("Hers is formal operational thinking, his is concrete", "The puzzle shows quick reasoning, not a lower stage."), ("Hers is an achievement, his is an aptitude test", "Those are kinds of test, not kinds of ability.")],
        "Crystallized intelligence stays fairly stable through adulthood, while fluid intelligence tends to wane."),
    one("where-will-max-look", "hard", _D, "Max puts his chocolate in a blue box and goes out. His mother moves it to a red box. Asked where Max will look, a 3-year-old says, “In the red box.” What does the child not yet understand?", "Max can believe something that is not true",
        [("The chocolate still exists while it is out of sight", "The child knows where it is, so object permanence is there."), ("The amount of chocolate is the same in either box", "The question is not about amounts."), ("Max is able to feel hungry when he comes back", "The question is about what Max thinks, not what he feels.")],
        "Theory of mind is the understanding that other people have their own beliefs, which may be wrong. Most children pass this task at about 4 or 5."),
]

LANGUAGE = [
    study("first-words-first-sentences", "medium", scene(
        "Notes of a mother",
        "At 3 months: “Long vowel sounds, ‘ooo’ and ‘aah,’ when she is happy.” At 7 months: “‘Ba-ba-ba’ and ‘da-da-da,’ over and over.” At 13 months: “She points at the dog and says ‘dah.’” At 22 months: “‘Want juice’ and ‘Daddy go car.’” At 3 years: “‘I goed to the park and my foots got wet.’”"),
        (_D, "Which stage of language does the note at 22 months show?", "Telegraphic speech",
         [("Cooing", "That is the first note: long vowel sounds."), ("Babbling", "That is the second note: strings of syllables without meaning."), ("The one-word stage", "That is closer to the third note, where one word does the work of a sentence.")],
         "“Want juice” leaves out the small words, as people once did in telegrams, and keeps the ones that carry the meaning."),
        (_D, "What does the note at 3 years show?", "Overgeneralization: she applies a rule where it does not belong",
         [("Imitation: she repeats exactly what she hears from adults", "Adults do not say “goed” or “foots.”"), ("Babbling: she plays with sounds that do not have any meaning yet", "Her sentence has a clear meaning."), ("Conservation: she knows that two feet are still two feet", "That is about amounts, not about language.")],
         "“Goed” and “foots” are errors that show learning. She has worked out the rules for the past tense and the plural and uses them everywhere."),
        (_D, "What does the pointing at 13 months show?", "Babies use gestures to communicate before they have many words",
         [("Babies who point learn to speak later than babies who do not", "Pointing is a normal step on the way to speech."), ("Babies use gestures only when they cannot hear", "Hearing babies all over the world point."), ("Babies understand grammar before they say their first words", "Pointing does not need grammar.")],
         "Children in all cultures point and wave. Gestures with the hands come before and alongside first words.")),
    one("cat-and-bat", "easy", _D, "“Cat” and “bat” differ in one sound, and that sound changes the meaning. What is such a smallest unit of sound called?", "A phoneme",
        [("A morpheme", "That is the smallest unit that carries meaning, such as “un-” or “dog.”"), ("A syntax", "Syntax is the set of rules for ordering words."), ("A schema", "A schema is a mental framework.")],
        "Phonemes are the basic sounds of a language. They carry no meaning alone, but changing one can change a word."),
    one("count-the-meaning-units", "medium", _D, "How many morphemes are there in the word “unhelpful”?", "Three",
        [("One", "The word can be split into smaller parts that carry meaning."), ("Two", "Count “un,” “help” and “ful” separately."), ("Nine", "That is the number of letters.")],
        "Un + help + ful. A morpheme is the smallest unit that carries meaning, and it can be a whole word or a part of one."),
    one("dog-bites-man", "medium", _D, "“The dog chased the girl” and “The girl chased the dog” use the same words and mean different things. Which part of language makes the difference?", "Syntax, the rules for putting words in order",
        [("Semantics, the sounds that make up each word", "Semantics is about meaning, and the sounds are the same."), ("Phonemes, the units that carry the meaning", "The phonemes are the same in both. Units of meaning are called morphemes."), ("Babbling, the free play with parts of words", "Babbling belongs to babies before their first words.")],
        "Grammar and syntax govern how words are combined. Semantics is the meaning that comes out of it."),
    one("a-sentence-never-heard", "medium", _D, "“My purple submarine is allergic to Tuesdays.” You have surely never heard this sentence, yet you understand it. Which feature of language does this show?", "Language is generative: a limited set of parts makes endless sentences",
        [("Language is arbitrary: each word sounds like the thing it names", "Arbitrary means the reverse: “dog” does not sound like a dog."), ("Language is innate: every child on earth is born knowing the same few words", "Children learn the words of the people around them."), ("Language is fixed: the number of sentences was set long ago", "New ones are made all the time.")],
        "With a few dozen sounds, some thousands of words and a set of rules, speakers can say things that nobody has said before."),
    one("why-dog-is-perro", "easy", _D, "The same animal is called “dog,” “perro” and “inu” in three languages. What does this show about words?", "The link between a word and its meaning is arbitrary and shared by agreement",
        [("The link between a word and its meaning is the same for every group", "Then the three words would be alike."), ("The sounds of a word are chosen because they resemble the thing that it names", "None of the three resembles a dog more than the others."), ("The people of each group see a different animal", "It is the same animal.")],
        "Nothing about a dog calls for the sound “dog.” Speakers of a language agree on it, and children learn the agreement."),
    one("all-the-worlds-sounds", "hard", _D, "At 6 months, babies in Tokyo and in Chicago can both tell “r” from “l.” By 12 months, babies who hear only Japanese do much worse at it, and babies in Chicago do better than before. What does this suggest?", "Experience tunes the ear to the sounds of the language around a child",
        [("Babies in Japan are born with a weaker sense of hearing", "At 6 months they do as well as the others."), ("Children learn to hear the sounds of speech only after they can say them", "At 6 months neither group can say “r” or “l.”"), ("Babies forget most of what they have heard during the first year", "They keep the sounds they go on hearing.")],
        "Infants start with a wide range and grow better at the sounds they hear and worse at others. Early life is a sensitive period for the sounds of language."),
    one("late-signers", "hard", _D, "Among deaf adults who have all used sign language every day for many years, those who learned it in early childhood use its grammar better than those who had little language of any kind until they met it as teenagers. Which idea does this support?", "There is a sensitive period for learning a first language",
        [("Sign language has a simpler grammar than spoken language", "Sign languages have full grammars. And both groups use the same one."), ("Practice matters more than the age at which one begins", "Both groups have had many years of practice, and they still differ."), ("Adults can no longer learn anything about a language", "They have learned it. They use its grammar less well.")],
        "The years of practice are the same, so the age at the start must matter. Language is learned most completely when it is met early in life."),
    one("recordings-of-toddlers", "medium", _D, "A researcher leaves small recorders in the homes of 20 toddlers for a week, to count the words that they hear. The parents have agreed. Which ethical point needs the most care?", "The privacy of everyone who can be heard on the recordings",
        [("The random assignment of toddlers to talkative homes", "Toddlers cannot be assigned to homes, and this study does not try to."), ("The debriefing of the toddlers about the purpose of the study", "Nobody was deceived, and toddlers could not follow it."), ("The placebo that is given to the families without a recorder", "There is no treatment here and so no placebo.")],
        "The recorder picks up visitors and private talks. The recordings must be kept confidential, and parents need to be able to switch it off or delete parts."),
]

SOCIAL_LIFE = [
    study("rosas-world", "medium", scene(
        "Rosa's year",
        "Rosa is 11. (1) Her teacher moves her into an advanced reading group. (2) Her mother and her teacher begin to write to each other every week. (3) Her father's company closes a factory, and he now works nights. (4) Her country starts to celebrate a holiday for her grandparents' culture. (5) She changes from elementary to middle school."),
        (_D, "In the ecological systems theory, to which system does event 2 belong?", "The mesosystem",
         [("The microsystem", "Mother and teacher each belong to it. Event 2 is about the link between them."), ("The exosystem", "That holds things that affect Rosa without her being part of them."), ("The macrosystem", "That is the wider culture.")],
         "The mesosystem is made of the relationships between the groups in a child's life, here home and school."),
        (_D, "Which event belongs to the exosystem?", "Event 3, the change at her father's company",
         [("Event 1, the move into a new reading group", "Rosa is there in person, so it is part of the microsystem."), ("Event 4, the new holiday in her country", "That is a change in the culture: the macrosystem."), ("Event 5, the move to a middle school", "That is a change that comes with her stage of life: the chronosystem.")],
         "Rosa does not work at the factory, but the decision made there changes her evenings with her father. The exosystem affects a child indirectly."),
        (_D, "What is the main idea of the theory?", "Development is shaped by several layers of surroundings at once",
         [("Development follows a plan in the genes, whatever the surroundings", "The theory is about surroundings."), ("Development depends on parents, and other people have little effect", "Parents are one part of the first layer."), ("Development ends when a child leaves the first of the layers", "The layers are not steps to be left behind.")],
         "From family and school to culture and time of life, the systems lie around the child like rings, and a change in one is felt in the others.")),
    study("the-strange-room", "medium", report(
        "The strange room",
        "One-year-olds play in a new room. The parent goes out for three minutes and comes back. Baby A cries, is picked up, calms down and plays on. Baby B hardly looks up when the parent leaves or returns. Baby C clings from the start, screams, and on the parent's return reaches out and pushes away at once."),
        (_D, "What attachment style does Baby B show?", "Avoidant",
         [("Secure", "That is Baby A, who misses the parent and is comforted."), ("Anxious", "That is Baby C, who wants comfort and cannot settle."), ("Disorganized", "That shows as confused behavior with no clear pattern, such as freezing.")],
         "A baby with an avoidant attachment seems not to care whether the parent is there. It is one of the insecure styles."),
        (_D, "In a country where babies are hardly ever apart from their mothers, more babies react like Baby C. What should a psychologist conclude first?", "A short separation may mean something different to these babies",
         [("Mothers in this country are less caring than mothers elsewhere", "The result does not show this. They spend more time with their babies, not less."), ("Babies in this country are born with a more difficult temperament", "Nothing shows this, and there is a simpler explanation."),
          ("Attachment does not matter in the development of these babies", "They react strongly, so it matters.")],
         "What is an everyday event in one culture is alarming in another. The shares of the attachment styles vary by culture, and the test has to be read with this in mind."),
        (_D, "Besides the care a baby receives, what else is related to how it attaches?", "Its temperament, such as how easily it is upset",
         [("Its ability to solve one of Piaget's conservation problems", "That comes years later."), ("Its sense of who it wants to be as an adult", "That is a task of adolescence."), ("Its knowledge of the rules of grammar", "One-year-olds speak in single words.")],
         "Some babies are calm and others intense from birth. A sensitive caregiver adapts, and the two together shape the attachment.")),
    one("cloth-or-milk", "easy", _D, "In a famous series of studies, baby monkeys had two artificial “mothers”: one of bare wire that gave milk, and one covered in soft cloth that did not. Where did they spend most of the day?", "Clinging to the cloth mother",
        [("Clinging to the wire mother", "They went to it for milk and then left."), ("Moving equally between both", "They showed a clear preference."), ("Staying away from both of them", "They sought contact, above all when they were frightened.")],
        "Comfort mattered more than food. The studies changed ideas about attachment. They also caused the animals lasting harm and would face strict review today."),
    one("side-by-side-with-blocks", "easy", _D, "Two 2-year-olds sit next to each other, each building a tower. They do not talk or share, but each looks over now and then. What is this called?", "Parallel play",
        [("Pretend play", "There one thing stands for another, or children take on roles."), ("Social loafing", "That is putting in less effort in a group."), ("Object permanence", "That is knowing that a hidden thing still exists.")],
        "Young children first play beside others, and later with them."),
    one("everyone-saw-the-stain", "easy", _D, "Priya, 14, refuses to go to school because of a small stain on her sleeve: “Everyone will be looking at it.” What does this show?", "The imaginary audience",
        [("The personal fable", "That is the belief that one is unique and that harm will not happen to one."), ("The social clock", "That is a culture's timetable for events such as marriage."), ("Separation anxiety", "That is a young child's distress when a caregiver leaves.")],
        "Many adolescents feel that others watch them as closely as they watch themselves. It is a form of adolescent egocentrism."),
    one("wont-happen-to-me", "medium", _D, "“Other people crash when they drive that fast. I won't,” says a 17-year-old. Which term fits, and how does it differ from the imaginary audience?", "The personal fable; it is about being special, not about being watched",
        [("The personal fable; it is about being watched, not about being special", "The name is right and the difference is turned round."), ("The social clock; it is about being on time, not about being watched", "The social clock is about when life events are expected."),
         ("Identity diffusion; it is about having no plans, not about being watched", "He says nothing about who he wants to be.")],
        "The personal fable is the sense of being unique and beyond ordinary risks. Both ideas belong to adolescent egocentrism."),
    one("late-at-thirty", "medium", _D, "In Ivo's village, people who are not married at 25 are asked what is wrong. In the city where he works, nobody asks at 35. What differs between the two places?", "The social clock",
        [("The chronosystem of each person", "That is a person's own stage of life. He is the same age in both places."), ("The critical period for bonding", "That is a biological window early in life."), ("The stage of generativity", "Erikson's stages are described as the same for all.")],
        "The social clock is a culture's timetable for major events of adult life. Being “late” is a judgment of the culture, not of nature."),
    one("not-quite-an-adult", "medium", _D, "At 22, Kai says that he feels “in between.” He has left home, changes jobs and studies, and is not ready to settle. In which societies is this period of emerging adulthood most common?", "Societies where schooling is long and people marry late",
        [("Societies where people marry and begin work in their teens", "There young people pass straight from adolescence to adult duties."), ("All societies to the same degree, since it depends on the brain", "The brain matures everywhere, but not every culture has this period."), ("Societies in which adults no longer live with their parents", "Living alone does not create the period.")],
        "Emerging adulthood is a transition between adolescence and adulthood that some cultures allow for. It depends on culture and on money as much as on age."),
    study("four-students-four-futures", "medium", scene(
        "Who will I be?",
        "Four 17-year-olds talk about their future. Ada: “I'll be a dentist like my mother. I never thought about anything else.” Bo: “I tried the paper, the lab and the theater. I'm still looking.” Cruz: “No idea. I don't really think about it.” Dee: “I worked at a clinic, I looked into law, and now I know that I want to be a nurse.”"),
        (_D, "Whose statement shows foreclosure?", "Ada's",
         [("Bo's", "Bo is searching and has not decided: moratorium."), ("Cruz's", "Cruz is neither searching nor deciding: diffusion."), ("Dee's", "Dee has searched and decided: achievement.")],
         "Foreclosure is a commitment without exploring, often to what parents have chosen."),
        (_D, "What do Bo and Dee have in common that Ada and Cruz do not?", "They have explored several possible selves",
         [("They have settled on what they want to become", "Dee has. Bo has not."), ("They have taken over a plan that their parents made", "That is Ada, who wants to be a dentist like her mother."), ("They have given up on finding an answer", "Neither of them has. Bo is still looking, and Dee has found one.")],
         "Exploration and commitment make the four statuses. Achievement has both, moratorium only exploration, foreclosure only commitment and diffusion neither."),
        (_D, "To which of Erikson's conflicts do these processes belong?", "Identity and role confusion",
         [("Industry and inferiority", "That is the conflict of the school years, about being good at things."), ("Intimacy and isolation", "That is the conflict of young adults, about close relationships."), ("Autonomy and shame and doubt", "That is the conflict of toddlers, about doing things by themselves.")],
         "In adolescence, Erikson says, the question is “Who am I?” It covers work, beliefs, ethnicity, gender and more.")),
    one("i-can-do-it-myself", "easy", _D, "A 2-year-old insists on putting on his own shoes and gets angry when his father does it for him. Which of Erikson's conflicts is he working on?", "Autonomy and shame and doubt",
        [("Trust and mistrust", "That is the conflict of the first year: are others reliable?"), ("Initiative and guilt", "That comes next, at about 3 to 6: making plans and starting things."), ("Industry and inferiority", "That comes with school: learning to do things well.")],
        "Toddlers want to do things on their own. If they are always stopped or mocked, they may come to doubt themselves."),
    one("mentor-at-fifty", "medium", _D, "At 52, Sam trains young coworkers and coaches a children's team. “I want to leave something behind,” he says. Which conflict is he resolving, and in which direction?", "Generativity and stagnation, toward generativity",
        [("Integrity and despair, toward integrity", "That is the task of late adulthood: looking back on one's life."), ("Intimacy and isolation, toward intimacy", "That is about close relationships in young adulthood."), ("Generativity and stagnation, toward stagnation", "Stagnation would be feeling that one adds nothing.")],
        "In middle adulthood people look for ways to help the next generation, at work, in the family or in the community."),
    one("looking-back-at-eighty", "easy", _D, "Two women of 82 look back. One says, “I would do most of it again.” The other says, “I wasted it.” Which of Erikson's conflicts do they show?", "Integrity and despair",
        [("Generativity and stagnation", "That is the conflict of middle adulthood, about helping the next generation."), ("Identity and role confusion", "That is the conflict of adolescence."), ("Trust and mistrust", "That is the conflict of the first year.")],
        "In late adulthood people judge their life as a whole. Acceptance brings a sense of integrity, and regret brings despair."),
    one("no-rules-at-home", "easy", _D, "Jon's parents are warm and loving but set no bedtime, no limits on screens and no chores. Which parenting style is this?", "Permissive",
        [("Authoritarian", "That style has many rules, little warmth and few reasons."), ("Authoritative", "That style is warm as well, but it has firm limits that are explained."), ("Avoidant", "That is a style of attachment, not of parenting.")],
        "Permissive parents give warmth without demands."),
    one("strict-and-doing-well", "hard", _D, "In one community, children of parents with a strict, authoritarian style do as well at school and feel as loved as children of authoritative parents. In another community they do worse. What is the best conclusion?", "The effect of a parenting style depends on what it means in a culture",
        [("The authoritarian style of parenting is best for children in every culture", "In the second community the children did worse."), ("Parenting style has no effect on children in any community", "In the second community it was linked to school results."), ("The children in the first community must be hiding their problems", "Nothing in the results shows this.")],
        "Where strictness is seen as a sign of care, children may take it that way. Studies carried out in one culture should not be applied to all."),
    study("hard-childhoods", "hard", report_and_table(
        "Hard childhoods and later health",
        "A clinic asked 4,200 adults how many kinds of adverse childhood experiences (ACEs) they had lived through, such as violence at home, a parent in prison or losing a parent. It then looked up their health records.",
        "Adults who later had depression", ["ACEs", "People", "Share"], [["0", "1,600", "11%"], ["1 to 3", "1,900", "19%"], ["4 or more", "700", "38%"]]),
        (_D, "Which statement do the data support?", "The more kinds of ACEs people reported, the more often they had depression",
         [("Most of the people with four or more kinds of ACEs later had depression", "38% did, so most did not."), ("People without any ACEs did not have depression", "11% of them did."), ("Depression in adults is caused by ACEs and by nothing else", "The study shows a link. It cannot show that ACEs are the only cause.")],
         "The share rises from 11% to 19% to 38%. The risk is higher, but for most people hard experiences did not lead to depression."),
        (_D, "Why do the adults' memories of childhood pose a problem?", "People with depression may recall bad events more readily",
         [("People cannot remember anything from before they were 18", "They remember a good deal, though not with perfect accuracy."), ("People were told which answers the clinic was hoping for", "Nothing suggests this."), ("People with no ACEs were not asked about their childhood", "All 4,200 were asked.")],
         "Memory is congruent with mood: a person who feels low finds sad memories more easily. A study that follows children as they grow up avoids this."),
        (_D, "What use of these numbers would be a mistake?", "Telling a person with four ACEs that depression is certain",
         [("Offering help at an early stage to children who live with violence", "This is a sensible use: the risk is higher."), ("Asking what protected the 62% who had no depression", "This is a good question for further study."), ("Comparing the results with those from another culture", "What counts as an ACE, and what it does, can differ between cultures.")],
         "A risk for a group is not a prediction for one person. Support from even one steady adult, good schools and treatment can change the outcome.")),
]

LEARNING = [
    study("the-dentists-drill", "easy", scene(
        "The sound of the drill",
        "When Ravi was 6, a dentist's drill hurt him badly, and he cried and tensed up. After two such visits, the sound of a drill made him tense at once, even from the waiting room. Now, at 16, he tenses at the sound of his neighbor's electric mixer too."),
        (_L, "In terms of classical conditioning, what is the sound of the drill?", "The conditioned stimulus",
         [("The unconditioned stimulus", "That is the pain, which makes anyone tense without any learning."), ("The conditioned response", "That is the tensing at the sound alone."), ("The unconditioned response", "That is the tensing and crying when it hurt.")],
         "At first the sound meant nothing. After being paired with pain, it sets off the tension by itself."),
        (_L, "What does his reaction to the mixer show?", "Stimulus generalization",
         [("Stimulus discrimination", "Then he would react to the drill and stay calm at the mixer."), ("Extinction", "Then the reaction would have faded."), ("Observational learning", "He learned from his own experience, not by watching someone.")],
         "He responds to a sound that resembles the one he learned to fear.")),
    one("fear-by-order", "medium", _L, "A lab rat hears a tone, and a mild shock follows. It soon freezes at the tone. Another rat gets the shock first and the tone afterward, equally often. It hardly reacts to the tone. Why?", "The tone tells the first rat that a shock is coming; it tells the second nothing",
        [("The shock that the first rat gets is stronger than the shock that the second rat gets", "The shocks are the same."), ("The first rat has heard the tone more often than the second rat has", "The number of pairings is the same."), ("The second rat has been rewarded for keeping still when it hears the tone", "Neither rat was rewarded.")],
        "The order matters. A conditioned stimulus works best when it comes just before the unconditioned one and signals it."),
    one("light-then-tone", "hard", _L, "A dog salivates at a tone that has been paired with food. Now a light comes just before the tone, several times, with no food at all. The dog begins to salivate at the light. What has happened?", "Higher-order conditioning: the tone served as the unconditioned stimulus",
        [("Stimulus generalization: the light is similar to the tone", "A light is not similar to a tone."), ("Spontaneous recovery: an old response has come back after a rest", "The dog had never reacted to the light before."), ("Operant conditioning: the dog was rewarded for salivating at the light", "It got no food for it.")],
        "A conditioned stimulus that works well can be used to condition a new one. The effect is weaker than the first, since the food never comes with the light."),
    study("the-bad-shrimp", "medium", scene(
        "The bad shrimp",
        "On a trip, Elena ate shrimp at noon, listened to a new song on the bus and was sick in the evening. She later learned that half of the group had caught a stomach virus. To this day the smell of shrimp makes her feel ill. The song does not."),
        (_L, "How does this case differ from most classical conditioning?", "One pairing was enough, and hours lay between the food and the illness",
         [("No unconditioned stimulus took part, since the shrimp was not spoiled", "The illness was the unconditioned stimulus, whatever caused it."), ("The response had to be rewarded several times before it lasted", "Reward belongs to operant conditioning."),
          ("The response faded as soon as she knew the true cause of the illness", "She knows about the virus, and the smell still makes her feel ill.")],
         "Taste aversions are a case of one-trial learning, and they form even when the illness comes hours later."),
        (_L, "Why did she come to dislike the shrimp and not the song?", "Animals are biologically prepared to link illness with taste",
         [("The song was not heard on the same day as the illness", "It was heard on the bus that same day."), ("The shrimp was the only thing that she met with that day", "She heard the song and met with many other things."), ("Songs can never become a conditioned stimulus for people or animals", "Sounds often do, as with Pavlov's dogs.")],
         "Linking tastes with sickness helps animals to avoid poison. This readiness to learn certain pairs more easily than others is called biological preparedness.")),
    one("clock-in-the-guest-room", "easy", _L, "The ticking of a clock keeps Uma awake on her first night at her aunt's. By the fourth night she no longer reacts to it. What has happened?", "Habituation",
        [("Extinction", "That is the fading of a learned response when the pairing stops. Her reaction to the noise was never learned."), ("Negative reinforcement", "No behavior became more frequent because it took something away."), ("Shaping", "That is building up a behavior by rewarding steps toward it.")],
        "Habituation is a weaker and weaker response to something that is repeated and turns out not to matter. It is one of the simplest forms of learning."),
    one("rabbit-and-cookies", "medium", _L, "A boy is afraid of rabbits. While he eats his favorite cookies, a rabbit is brought in at the far end of the room, a little closer each day. After some weeks he pets it. What is this called?", "Counterconditioning",
        [("Higher-order conditioning", "There one conditioned stimulus is used to set up another."), ("Negative punishment", "Nothing was taken away to stop a behavior."), ("Taste aversion", "The food was pleasant, and nobody fell ill.")],
        "The rabbit, once linked with fear, is now linked with something pleasant that does not go together with fear. This is the basis of exposure therapies."),
    one("bell-again-after-a-week", "easy", _L, "A dog no longer salivates at a bell, because for days no food has come with it. A week later the bell rings, and the dog salivates a little. What is this?", "Spontaneous recovery",
        [("Acquisition", "That is the first learning of the link."), ("Stimulus discrimination", "There is only one bell."), ("Habituation", "That is a response that grows weaker with repetition.")],
        "An extinguished response can come back after a pause. Extinction holds the response back and does not wipe out what was learned."),
    one("teach-a-child-to-fear", "medium", _L, "In 1920 researchers made a baby afraid of a white rat by striking a steel bar behind his head whenever he touched it. The fear was never removed. Which of today's ethical rules does this break most clearly?", "Participants must be protected from harm",
        [("Participants must be chosen by random sampling", "That is a matter of design. It affects who the result covers."), ("Participants must be told the results of the study", "This would not have undone the fear."), ("Participants must not know which group they are in", "That is about blinding, and there was only one child.")],
        "The study showed that emotions can be conditioned. It would not be approved now: it frightened a child on purpose and left him with the fear."),
    # 3.8 operant conditioning
    one("teaching-a-dog-to-spin", "easy", _L, "To teach her dog to turn in a circle, Ana first gives a treat when it turns its head, then only for a quarter turn, then a half turn, then the full circle. What is this method called?", "Shaping",
        [("Latent learning", "That is learning that shows only later. Here each step is rewarded at once."), ("Continuous punishment", "Nothing is punished."), ("Classical conditioning", "The dog's own actions bring the treats.")],
        "Shaping rewards successive approximations, steps that come closer and closer to the behavior that is wanted."),
    one("what-money-is", "medium", _L, "Why is money called a secondary reinforcer, while food is a primary one?", "Money has value only because we have learned what it can bring",
        [("Money comes after the work, while food comes before it", "Both kinds of reinforcer follow the behavior."), ("Money is a weaker reinforcer than food for all people", "Many people work harder for money. The words do not refer to strength."), ("Money is always given on a schedule, while food never is", "Either can be given on a schedule.")],
        "A primary reinforcer satisfies a biological need. A secondary one, such as money, praise or a gold star, gets its power by being linked with others."),
    one("raccoon-and-coins", "hard", _L, "Trainers reward a raccoon with food for dropping coins into a box. It learns the trick, but after some weeks it rubs the coins together and holds on to them, as raccoons do with food in a stream, and it loses its rewards. What is this called?", "Instinctive drift",
        [("Extinction", "The coins in the box are still rewarded. The behavior changed although the reward did not."), ("Spontaneous recovery", "That is the return of an extinguished conditioned response."), ("Latent learning", "That is learning that shows only when there is a reason.")],
        "Behavior slides back toward an animal's instincts. Reinforcement cannot shape just any behavior in just any animal."),
    one("lucky-socks", "easy", _L, "Before one game Theo happened to wear mismatched socks, and he played brilliantly. Now he wears mismatched socks to every game. What does this show?", "Superstitious behavior",
        [("Learned helplessness", "That is giving up after events that could not be controlled."), ("Stimulus discrimination", "He does not respond differently to two stimuli."), ("Negative punishment", "Nothing was taken away, and the behavior became more frequent.")],
        "A behavior was followed by a reward by accident, and he repeats it as though it had brought the reward about."),
    study("which-habit-lasts", "hard", report_and_table(
        "Which habit lasts?",
        "Twenty pigeons learned to peck a key. By chance, ten got grain for every peck and ten for one peck in about twenty, at unpredictable points. Then the grain stopped for all of them.",
        "Pecks after the grain stopped (mean)", ["Group", "First hour", "Third hour"], [["Every peck", "110", "4"], ["Some pecks", "640", "310"]]),
        (_L, "Which statement fits the results?", "Behavior that was reinforced only sometimes is slower to extinguish",
         [("Behavior that was reinforced every single time is slower to extinguish", "That group had almost stopped by the third hour."), ("Behavior stops at once when it is no longer reinforced", "Both groups went on pecking in the first hour."), ("Behavior does not depend on how it was reinforced before", "The two groups differ greatly.")],
         "Birds used to going without grain for many pecks take long to notice that it has stopped for good. This is why habits kept up by partial reinforcement are hard to break."),
        (_L, "On which schedule was the second group trained?", "Variable-ratio",
         [("Fixed-ratio", "Then the grain would come after exactly every twentieth peck."), ("Variable-interval", "Then the grain would depend on time, not on the number of pecks."), ("Continuous", "That is the first group: grain for every peck.")],
         "The number of pecks needed keeps changing around an average of twenty."),
        (_L, "A father gives in to begging for candy about one time in ten. What do the results suggest?", "The begging will be hard to stop, even when he decides never to give in again",
         [("The begging will stop sooner than if he had given in every time", "It is the other way round."), ("The begging will stop by itself, as long as he gives in no more than one time in ten", "One time in ten is a reward on a partial schedule. It keeps the begging going."),
          ("The begging is not learned, because it is not rewarded every time", "Behavior can be learned and kept up by occasional rewards.")],
         "Giving in now and then is partial reinforcement, the kind that makes behavior last.")),
    one("only-when-grandma-is-there", "medium", _L, "Nico whines for cookies at his grandmother's, where it works, and never at home, where it does not. What does this show?", "Discrimination in operant conditioning",
        [("Generalization in operant conditioning", "Then he would whine in both places."), ("Discrimination in classical conditioning", "Whining is an action with a consequence, not a reflex set off by a stimulus."), ("Extinction in classical conditioning", "The behavior has not faded. It is limited to one place.")],
        "He has learned in which situation the behavior is reinforced, and he behaves accordingly."),
    # 3.9 social, cognitive and neurological factors
    one("watching-a-sister-pay", "easy", _L, "Jamal watches his older sister lose her phone for a week because she lied. He becomes more careful to tell the truth himself. What is this called?", "Vicarious conditioning",
        [("Negative punishment of Jamal himself", "It was his sister who lost something. He learned from what happened to her."), ("Classical conditioning", "He did not learn a reflex through pairing."), ("Shaping", "Nobody rewarded him step by step.")],
        "Social learning theory says that we can learn from the consequences that others meet with. We do not have to experience them ourselves."),
    study("who-to-copy", "medium", report_and_table(
        "Who gets copied?",
        "Nine-year-old girls each watched one film of a person using a new climbing wall in an unusual way, hands crossed. Chance decided which film a girl saw. Then each had a turn on the wall.",
        "Girls who crossed their hands", ["Person in the film", "Girls", "Copied"], [["Girl of 9", "30", "22"], ["Woman of 40", "30", "13"], ["Man of 40", "30", "8"]]),
        (_L, "Which principle of social learning do the results support?", "The more a model resembles the learner, the more likely it is to be copied",
         [("The more often a model is rewarded, the more likely it is to be copied", "This may be true, but nobody in the films was rewarded."), ("The older and more experienced a model is, the more likely it is to be copied", "The adults were copied less than the girl."),
          ("Children copy what they see only if they are rewarded for it at once", "They copied without any reward.")],
         "A girl of the same age was copied by 22 of 30, a woman by 13 and a man by 8."),
        (_L, "Before saying that age matters, what else should the researchers check?", "Whether the 9-year-old in the film also seemed to have more fun",
         [("Whether the girls had been put into three groups by chance", "The report says that they were."), ("Whether the 9-year-old in the film had given informed consent", "That is an ethical question. It does not affect what the result means."), ("Whether the very same girls had been shown all three of the films", "Each saw one film, so the films cannot have influenced one another.")],
         "The films may differ in more than the age of the person. Liveliness, skill and clothes could be confounding variables, so several people of each kind should be filmed.")),
    one("box-and-stick", "medium", _L, "A crow looks at food in a tube, hops about, stops, and then bends a wire into a hook and pulls the food out. It has never been shown this or rewarded for it. Which kind of learning is this?", "Insight learning",
        [("Observational learning", "It had no model to watch."), ("Shaping", "It was not rewarded for steps toward the solution."), ("Classical conditioning", "No two stimuli were paired.")],
        "In insight learning the solution appears without trial, reward or model. It suggests that the animal thinks about the problem."),
    one("knows-the-mall", "easy", _L, "Gia has often walked through a mall with friends and never paid attention to where things are. Asked by a stranger for the shoe store, she finds that she can give directions. What has she formed without knowing it?", "A cognitive map",
        [("A conditioned response", "Giving directions is not a reflex."), ("A token economy", "That is a system of rewards."), ("A fixed-interval schedule", "That is a pattern of reinforcement.")],
        "A cognitive map is a mental picture of a place. It is an example of latent learning: she learned without a reward, and it showed only when it was needed."),
]

SETS = {"appsych": PERCEPTION + THINKING + MEMORY + INTELLIGENCE + DEVELOPMENT + LANGUAGE + SOCIAL_LIFE + LEARNING}

SCREENS = {
    "psy_perception": [
        ("How we see depth, shape and change", "The eyes send flat, changing images. The brain organizes them with a few reliable habits.",
         ["Gestalt: near things group (proximity), alike things group (similarity), gaps are filled (closure), an object stands out from its background (figure and ground).",
          "Two eyes: retinal disparity and convergence. One eye: linear perspective, texture gradient, interposition, relative size, relative clarity.", "Constancy: an object keeps its size, shape and color although its image changes.",
          "Attention is limited: we miss changes (change blindness) but catch our own name (cocktail party effect)."]),
        ("Traps in everyday decisions", "Besides the two heuristics there are other ways in which good thinkers go wrong.",
         ["Gambler's fallacy: “tails is due.” Chance has no memory.", "Sunk-cost fallacy: going on because of money or time already spent.", "Priming: something met earlier makes related ideas come faster. Framing: the wording changes the choice.",
          "Prototype: the best example of a concept. Divergent thinking: many ideas. Convergent thinking: the one right answer.", "Executive functions: planning, keeping to a goal, holding back impulses."]),
    ],
    "psy_memory": [
        ("Models of memory", "Three models describe different sides of memory. A question usually shows which one it is about.",
         ["Multi-store: sensory memory (iconic for sights, echoic for sounds), then short-term, then long-term.", "Working memory: a phonological loop for words, a visuospatial sketchpad for images, a central executive that directs attention.",
          "Levels of processing: structure (looks), phonemes (sounds), semantics (meaning). Deeper lasts longer.", "Long-term potentiation: synapses that are used often grow stronger.", "Procedural memory: skills. Prospective memory: things to do later."]),
        ("Keeping it, finding it, losing it", "Memory can fail at every step, and each failure has its own name.",
         ["Maintenance rehearsal repeats; elaborative rehearsal adds meaning and lasts longer.", "Same place (context), same bodily state, same mood: easier retrieval. Testing yourself beats rereading.",
          "Retrograde amnesia: the past before the injury is lost. Anterograde: no new memories. Infantile: the first years, for everyone.", "Not noticed: encoding failure. On the tip of the tongue: retrieval failure. Right story, wrong origin: source amnesia.",
          "Memories are rebuilt each time, so imagining an event can make it feel real."]),
    ],
    "psy_intelligence": [
        ("Tests: what for, and how good?", "Before you trust a score, ask what the test is for, how it was checked and what else might have affected it.",
         ["Achievement test: what you have learned. Aptitude test: how well you may do later.", "Reliable: test-retest and split-half scores agree. Valid: it measures the idea (construct) and predicts what it should (predictive).",
          "Early IQ: mental age ÷ actual age × 100. Today: a comparison with people of the same age.", "Scores differ more within groups than between them. Poverty, schooling, discrimination and stereotype threat all affect them.",
          "Fixed mindset: ability is set. Growth mindset: ability can be developed."]),
    ],
    "psy_development": [
        ("Methods, body and mind", "Developmental psychology asks what stays the same, what changes, and whether change is gradual or comes in stages.",
         ["Cross-sectional: different ages at one time. Longitudinal: the same people over years.", "Teratogens can harm development before birth. Motor skills come in the same order, at different ages.",
          "Piaget: sensorimotor (object permanence), preoperational (symbols, egocentrism, animism), concrete operational (conservation, reversibility), formal operational (abstract ideas).",
          "Vygotsky: learning happens in the zone of proximal development, with scaffolding.", "Language: cooing, babbling, one word, telegraphic speech. “Goed” is overgeneralization."]),
        ("Growing up among other people", "Family, friends and culture shape a person, and a person's sense of self develops with them.",
         ["Attachment: secure, or insecure (avoidant, anxious, disorganized). It varies by culture.", "Ecological systems: micro (direct contact), meso (links between groups), exo (indirect), macro (culture), chrono (stage of life).",
          "Erikson's eight conflicts run from trust in the first year, through identity in adolescence, to integrity in old age.", "Identity: diffusion, foreclosure, moratorium, achievement.",
          "Sex, gender identity, gender roles and sexual orientation are four different things. Gender roles are learned and vary by culture."]),
        ("Units of language", "Language is a shared system of symbols with rules, and it can express endless new ideas.",
         ["Phoneme: the smallest unit of sound. Morpheme: the smallest unit of meaning.", "Semantics: meaning. Syntax: word order. Grammar: the whole set of rules.", "Babies everywhere point and gesture before they speak.", "The first years are a sensitive period for language."]),
    ],
    "psy_learning": [
        ("Special cases in conditioning", "The basic rules have interesting exceptions, and the exam likes them.",
         ["Higher-order conditioning: a conditioned stimulus is used to condition another.", "Taste aversion: one pairing is enough, even hours apart. Animals are biologically prepared for it.", "Habituation: less and less response to something repeated.",
          "Shaping rewards steps toward a goal. Instinctive drift pulls behavior back to instinct.", "Primary reinforcers meet a need; secondary ones, such as money, are learned."]),
        ("Schedules and what they look like", "A cumulative graph adds up the responses. The steeper the line, the faster the responding.",
         ["Fixed-ratio: fast runs with a short pause after each reward, like steps.", "Variable-ratio: fast and steady. Gambling machines work this way.", "Fixed-interval: slow after a reward, fast before the next: scallops.", "Variable-interval: slow and steady.",
          "Behavior on a partial schedule takes longer to extinguish than behavior rewarded every time."]),
    ],
}
