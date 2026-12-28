"""Additional SAT/ACT Reading & Writing generators (combinatorial, high-volume).

Family tables (see registry.py) for Standard English Conventions skills not in
rw_gen.py — verb tense/form, parallel structure, pronoun-antecedent agreement —
plus quantitative Command of Evidence (claims checked against a small data
table whose numbers are computed, so the key is verifiably true).

Fill-in families follow the "<text with one ___>\\n\\n<stem>" convention and
are marked ``fn.fill_in = True``; the table-based evidence families contain no
blank and are marked ``fn.fill_in = False``.
"""
from __future__ import annotations

import random
import re

from .util import count, mc
from .rw_gen import (NAMES, build, cap, conv_stem, dispatch, family, fill, low, pron, soft_low)

_NAMES = NAMES


# =========================================================================== #
# VERB TENSE / FORM
# =========================================================================== #
# (base, 3rd-person singular, past, past participle, -ing)
_VERBS = [
    ("travel", "travels", "traveled", "traveled", "traveling"),
    ("study", "studies", "studied", "studied", "studying"),
    ("present", "presents", "presented", "presented", "presenting"),
    ("repair", "repairs", "repaired", "repaired", "repairing"),
    ("design", "designs", "designed", "designed", "designing"),
    ("publish", "publishes", "published", "published", "publishing"),
    ("complete", "completes", "completed", "completed", "completing"),
    ("explore", "explores", "explored", "explored", "exploring"),
    ("record", "records", "recorded", "recorded", "recording"),
    ("organize", "organizes", "organized", "organized", "organizing"),
    ("review", "reviews", "reviewed", "reviewed", "reviewing"),
    ("measure", "measures", "measured", "measured", "measuring"),
]
_IRREG = [
    ("begin", "begins", "began", "begun", "beginning"),
    ("write", "writes", "wrote", "written", "writing"),
    ("see", "sees", "saw", "seen", "seeing"),
    ("take", "takes", "took", "taken", "taking"),
    ("go", "goes", "went", "gone", "going"),
    ("choose", "chooses", "chose", "chosen", "choosing"),
    ("drive", "drives", "drove", "driven", "driving"),
    ("speak", "speaks", "spoke", "spoken", "speaking"),
    ("break", "breaks", "broke", "broken", "breaking"),
    ("grow", "grows", "grew", "grown", "growing"),
    ("run", "runs", "ran", "run", "running"),
    ("swim", "swims", "swam", "swum", "swimming"),
    ("ring", "rings", "rang", "rung", "ringing"),
    ("forget", "forgets", "forgot", "forgotten", "forgetting"),
]


# Who does what: every verb has subjects that can do it ("the museum swims across the harbor"
# came out of one list for all verbs), things to do once, and a habit for the present tense.
_VT_DO = {
    "travel": (["the researchers", "the dancers", "the mayor", "the choir"], ["to the coast for the survey", "across the northern valley"], ["to the coast every weekend", "by train three times a week"]),
    "study": (["the students", "the engineers", "the pilot", "the chef"], ["the old harbor maps", "the effects of the new fertilizer"], ["the same notes every evening", "the weather reports each morning"]),
    "present": (["the scientists", "the students", "the mayor", "the committee"], ["the annual report", "a plan for the new exhibit"], ["a short report every Monday", "one new idea at each meeting"]),
    "repair": (["the volunteers", "the engineers", "the crew", "the potter"], ["the old bridge", "the greenhouse roof"], ["a few bicycles every Saturday", "something in the workshop every day"]),
    "design": (["the architects", "the students", "the studio", "the engineer"], ["the new exhibit", "the festival posters"], ["two posters every month", "a new cover for each issue"]),
    "publish": (["the editors", "the historians", "the museum", "the lab"], ["a guide to the city archive", "the wetland survey"], ["a new issue every month", "a page of photographs each week"]),
    "explore": (["the divers", "the hikers", "the geologist", "the club"], ["the sea caves", "the ruins north of town"], ["a different cave each summer", "a new trail every Sunday"]),
    "record": (["the musicians", "the rangers", "the station", "the farmer"], ["the harvest totals", "every bird call on the trail"], ["the temperature at dawn each day", "one song every week"]),
    "organize": (["the teachers", "the volunteers", "the council", "the library"], ["the harvest festival", "a coat drive"], ["a street fair every June", "two concerts each season"]),
    "review": (["the editors", "the judges", "the board", "the coach"], ["the safety plan", "the entire collection"], ["the schedule every Friday", "ten applications a day"]),
    "measure": (["the scientists", "the farmers", "the surveyor", "the station"], ["the snowpack", "the width of the river"], ["the snowpack every morning", "the river's depth twice a day"]),
    "complete": (["the engineers", "the students", "the council", "the crew"], ["the wetland survey", "the renovation of the lobby"], ["one small project each month", "the same form every week"]),
    "go": (["the twins", "the volunteers", "the captain", "the choir"], ["on a tour of the archive", "to the harvest festival"], ["to the market every Saturday", "for a walk before breakfast"]),
    "break": (["the workers", "the students", "the crew", "the owner"], ["the old attendance record", "ground on the new library"], ["the ice on the pond each morning", "at least one plate a week"]),
    "run": (["the sisters", "the volunteers", "the coach", "the nurse"], ["a summer workshop", "a marathon"], ["a repair shop on weekends", "five miles every morning"]),
    "forget": (["the twins", "the actors", "the pilot", "the baker"], ["the way to the site", "the end of the story"], ["a line or two at every rehearsal", "something at home every day"]),
    "begin": (["the farmers", "the players", "the orchestra", "the baker"], ["the season early", "a new project"], ["the day at five", "each practice with a song"]),
    "write": (["the students", "the historians", "the mayor", "the captain"], ["a history of the mill", "a letter to the editor"], ["one page every night", "a column each week"]),
    "see": (["the hikers", "the children", "the pilot", "the ranger"], ["the comet from the ridge", "the first cranes of the season"], ["the ferry pass every evening", "deer near the barn most mornings"]),
    "take": (["the divers", "the students", "the chemist", "the nurse"], ["the ferry to the island", "a shorter route home"], ["the early bus every day", "a long walk each evening"]),
    "choose": (["the judges", "the players", "the committee", "the chef"], ["a new director", "a site for the garden"], ["one new book every month", "a different route each time"]),
    "drive": (["the farmers", "the volunteers", "the nurse", "the coach"], ["the supplies up the mountain", "across the salt flats"], ["to the coast every weekend", "the late shift home each night"]),
    "speak": (["the historians", "the students", "the mayor", "the author"], ["at the opening ceremony", "to the city council"], ["at a local school every month", "on the radio each morning"]),
    "grow": (["the farmers", "the neighbors", "the chef", "the school"], ["wheat on the upper field", "herbs for the kitchen"], ["tomatoes behind the station every summer", "most of the food for the café"]),
    "swim": (["the players", "the lifeguards", "the pilot", "the nurse"], ["across the harbor", "to the far shore"], ["in the cold lake every morning", "a mile before breakfast"]),
    "ring": (["the monks", "the children", "the sailor", "the keeper"], ["the old tower bell", "the bell at midnight"], ["the bell at noon every day", "the bell before each meal"]),
}


def _vt_who(rng, base):
    """(subject, is it plural?) for a verb; a person's name now and then."""
    subj = rng.choice(_VT_DO[base][0])
    return subj, subj.endswith("s") and not subj.endswith("ss")


# Cues that fit one tense only. "Each day" and "Routinely" fit the past and the future as well, "Soon" several
# tenses, "By next month" the future perfect; "Currently the team explores" is not idiomatic. The present
# cues go with a habit ("every Saturday").
_VT_TIME = {
    "past": ["Last year", "Yesterday", "A decade ago", "Last summer", "In 2009", "Two weeks ago"],
    "present": ["These days", "Nowadays"],
    "future": ["Next year", "Next month", "In the coming weeks", "Tomorrow", "Later this year"],
    "perfect": ["Since last spring", "Since the renovation", "Ever since the flood"],
}
_VT_NEED = {"past": "the simple past", "present": "the simple present", "future": "the future",
            "perfect": "the present perfect"}


_VT_WHY = {"past": "names a finished time in the past", "present": "speaks of a habit of the present", "future": "names a time still to come",
           "perfect": "marks a period that began in the past and reaches the present"}


def _tense_forms(plural, base, s3, past, pp, ing):
    """Every form offered, by the time it expresses; all of them agree with the subject."""
    have, be = ("have", "were") if plural else ("has", "was")
    return {"past": past, "present": base if plural else s3, "future": f"will {base}", "perfect": f"{have} {pp}",
            "earlier": f"had {pp}", "going": f"{be} {ing}", "by then": f"will have {pp}"}


_TENSE_NOTE = {"past": "the simple past places the action in a finished time", "present": "the simple present describes a habit or a general fact",
               "future": "'will' places the action in the time to come", "perfect": "the present perfect links the past with the present",
               "earlier": "the past perfect needs a later past event to look back from", "going": "the past progressive describes something under way in the past",
               "by then": "the future perfect looks back from a point in the future"}


# The four forms offered together. Each set holds the right form of two or three different times, so
# the set does not give the time away. Left out because they could be defended: the simple present
# for a planned future ("Tomorrow the pilot travels"), "will" for a habit ("Most afternoons,
# students will skate"), the past perfect or progressive beside a finished time.
_TENSE_SETS = {"past": [("past", "present", "perfect", "by then")] * 2 + [("past", "present", "perfect", "future")],
               "present": [("past", "present", "perfect", "by then")],
               "future": [("past", "perfect", "earlier", "future")],
               "perfect": [("past", "perfect", "earlier", "future")] * 2 + [("past", "present", "perfect", "future"),
                                                                           ("past", "present", "perfect", "by then")]}


_TENSES = ["past", "past", "present", "present", "future", "future", "perfect", "perfect", "perfect"]


def _tense_options(rng, tense, plural, forms5, sets):
    """(right form, [(wrong form, note), ...]) for a time that the sentence fixes."""
    forms = _tense_forms(plural, *forms5)
    wrong = [k for k in rng.choice(_TENSE_SETS[tense]) if k != tense]
    return forms[tense], [(forms[k], f"{cap(_TENSE_NOTE[k])}, but {sets}.") for k in wrong]


def _tense_pool(tense, plural, base, s3, past, pp, ing, sets):
    """Wrong forms for a verb whose tense is fixed: (text, rationale) pairs, shorter and
    longer than the right form. For a future time the simple present of the right number
    is never offered: English uses it for plans ("Tomorrow the pilot travels to ..."). For a
    present habit "will" is not offered either ("Most afternoons, students will skate")."""
    present, clash = (base, s3) if plural else (s3, base)
    be, have = ("were", "have") if plural else ("was", "has")
    num = "plural" if plural else "singular"
    label = {"past": "the past tense", "present": "the present tense", "future": "the future tense"}
    need = _VT_NEED[tense]
    forms = {"past": past, "present": present, "future": f"will {base}"}
    pool = [(forms[k], f"'{forms[k]}' is {label[k]}, but {sets} requires {need}.")
            for k in forms if k != tense and {k, tense} != {"present", "future"}]
    pool += [(ing, "An -ing form alone cannot be the main verb of the sentence."),
             (f"to {base}", "An infinitive cannot be the main verb of the sentence."),
             (clash, f"'{clash}' does not agree with the {num} subject.")]
    if tense == "past":
        pool.append((f"{have} {pp}", f"The present perfect does not go with a finished past time; {sets} requires "
                                     f"{need}."))
    elif tense == "present":
        pool += [(f"had {pp}", f"The past perfect places the action before another past event, but {sets} requires "
                               f"{need}."),
                 (f"{be} {ing}", f"The past progressive describes a past action, but {sets} requires {need}.")]
    else:
        pool += [(f"had {pp}", f"The past perfect looks back from a past moment, but {sets} requires {need}."),
                 (f"{be} {ing}", f"The past progressive describes a past action, but {sets} requires {need}.")]
    return forms[tense], pool


@family(fill_in=True)
def vt_time_cue(rng, difficulty):
    """A time marker fixes the tense; the forms all agree with the subject, so only time decides."""
    tense = rng.choice(_TENSES)
    base, s3, past, pp, ing = forms = rng.choice(_VERBS if difficulty == "easy" else _VERBS + _IRREG)
    subj, plural = _vt_who(rng, base)
    if rng.random() < 0.25:
        subj, plural = rng.choice(NAMES), False
    cue = rng.choice(_VT_TIME[tense])
    tail = rng.choice(_VT_DO[base][2 if tense in ("present", "perfect") else 1])
    right, ds = _tense_options(rng, tense, plural, forms, f"'{cue}' {_VT_WHY[tense]}")
    mid = "" if difficulty != "hard" else " " + rng.choice(["as the newsletter reports,", "to everyone's surprise,", "despite the weather,"])
    text = f"{cue}, {subj}{',' + mid if mid else ''} ___ {tail}."
    return build(rng, fill(text, conv_stem(rng)), (right, f"Correct. '{cue}' {_VT_WHY[tense]}, which calls for {_VT_NEED[tense]}."), ds,
                 subskill="verb_tense",
                 explanation=f"Look for the words that set the time. '{cue}' {_VT_WHY[tense]}, so the verb is in {_VT_NEED[tense]}: '{right}'.",
                 tags=["conventions", "verb-tense"])


# (opening with the later event, subject of the earlier action, its verb forms, rest, last sentence)
_VT_SEQ = [
    ("By the time the guests arrived", "{N}", ("set", "sets", "set", "set", "setting"), "the table", "The dinner began at eight."),
    ("Before the bridge opened in 1931", "commuters", ("cross", "crosses", "crossed", "crossed", "crossing"), "the river by ferry for a century", "The trip took forty minutes."),
    ("When the inspectors finally came", "the crew", ("finish", "finishes", "finished", "finished", "finishing"), "most of the repairs", "Only the roof remained."),
    ("By the time the rain stopped", "the river", ("flood", "floods", "flooded", "flooded", "flooding"), "the lower fields", "Farmers lost the early crop."),
    ("When the orchestra took the stage", "the audience", ("wait", "waits", "waited", "waited", "waiting"), "for nearly an hour", "The applause was still warm."),
    ("Before the museum reopened", "the curators", ("clean", "cleans", "cleaned", "cleaned", "cleaning"), "every painting in the east wing", "Visitors noticed the difference at once."),
    ("By the time {N} reached the summit", "the fog", ("roll", "rolls", "rolled", "rolled", "rolling"), "in across the valley", "The view was gone."),
    ("When the printing press arrived in the town", "the monks", ("copy", "copies", "copied", "copied", "copying"), "books by hand for centuries", "The change was swift."),
    ("By the time the ferry docked", "the storm", ("pass", "passes", "passed", "passed", "passing"), "over the island", "Passengers stepped off into sunshine."),
    ("When the archivist retired", "she", ("catalog", "catalogs", "cataloged", "cataloged", "cataloging"), "more than ninety thousand letters", "Her successor inherited a tidy index."),
    ("Long before the town had a doctor", "the midwives", ("deliver", "delivers", "delivered", "delivered", "delivering"), "three generations of children", "Their notebooks are in the library."),
    ("When the first snow fell", "the farmers", ("bring", "brings", "brought", "brought", "bringing"), "the cattle down from the hills", "The barns were already full."),
]


@family(fill_in=True)
def vt_sequence(rng, difficulty):
    """Past perfect for the earlier of two past events, beside other perfect forms."""
    return _perfect_item(rng, difficulty, "earlier")


_VT_IRREG_FRAMES = [
    ("The orchestra has ___ rehearsing the final movement.", "begin"),
    ("By noon the volunteers had ___ every letter in the box.", "write"),
    ("Nobody on the team had ___ the ocean before the trip.", "see"),
    ("The committee has ___ a different approach this year.", "take"),
    ("The last ferry had already ___ when we reached the dock.", "go"),
    ("The jury has ___ a winner from the twelve finalists.", "choose"),
    ("{N} had ___ the old truck across three states.", "drive"),
    ("The guest lecturer has ___ at the college twice before.", "speak"),
    ("The cold snap had ___ a water main under the square.", "break"),
    ("The colony has ___ to nearly a thousand birds.", "grow"),
    ("The river had ___ dry by the end of August.", "run"),
    ("{N} has ___ across the lake every summer since childhood.", "swim"),
    ("The bell had ___ before anyone reached the door.", "ring"),
    ("The crew had nearly ___ about the spare key.", "forget"),
    ("{N} has ___ the same route to work for a decade.", "take"),
    ("The valley had ___ dark long before the climbers returned.", "grow"),
    ("The students have ___ their letters to the mayor.", "write"),
    ("The glass had ___ into a hundred pieces.", "break"),
]
_VT_IRREG_PAST_FRAMES = [
    ("Last spring the orchestra ___ rehearsing a new symphony.", "begin"),
    ("In 1890 the diarist ___ the last of her entries.", "write"),
    ("Yesterday the hikers ___ the whole valley from the ridge.", "see"),
    ("The committee ___ a different approach last year.", "take"),
    ("The jury ___ a winner after two days of debate.", "choose"),
    ("{N} ___ the old truck across three states in 2015.", "drive"),
    ("The guest lecturer ___ to a packed hall yesterday.", "speak"),
    ("The cold snap ___ a water main under the square.", "break"),
    ("The river ___ dry by the end of last August.", "run"),
    ("{N} ___ across the lake every summer as a child.", "swim"),
    ("The bell ___ twice before the doors opened.", "ring"),
    ("Last night the crew ___ the rope ladder down to the dock.", "take"),
    ("Last night the storm ___ out to sea just after midnight.", "go"),
    ("Last year the vines ___ over the fence by midsummer.", "grow"),
    ("Yesterday {N} ___ to lock the garden shed.", "forget"),
    ("Last night the lecturer ___ for nearly two hours without notes.", "speak"),
]


@family(fill_in=True, small_space=True)
def vt_irregular(rng, difficulty):
    """Irregular past vs. past participle (began/begun, saw/seen)."""
    forms = {v[0]: v for v in _IRREG}
    name = rng.choice(NAMES)
    if rng.random() < {"easy": 0.48, "medium": 0.44, "hard": 0.42}[difficulty]:
        frame, base = rng.choice(_VT_IRREG_PAST_FRAMES)
        b, s3, past, pp, ing = forms[base]
        correct = (past, f"Correct. With no helping verb, the simple past '{past}' is needed.")
        ds = [(pp, f"'{pp}' is the past participle; it needs a helping verb such as 'had' or 'has'.")]
        pool = [(ing, "An -ing form alone cannot serve as the main verb."), (f"has {past}", f"After 'has' the participle '{pp}' would be needed, not '{past}'."),
                (f"been {ing}", "'been' needs a helping verb before it."), (f"had {past}", f"After 'had' the participle '{pp}' would be needed, not '{past}'.")]
        expl = f"There is no helping verb, so the verb must be the simple past form '{past}'."
    else:
        frame, base = rng.choice(_VT_IRREG_FRAMES)
        b, s3, past, pp, ing = forms[base]
        correct = (pp, f"Correct. After 'has' or 'had,' the past participle '{pp}' is required.")
        ds = [(past, f"'{past}' is the simple past; after a helping verb the participle '{pp}' is needed.")]
        pool = [(ing, f"'{ing}' cannot follow 'has' or 'had' without 'been'."), (s3, "A present-tense form cannot follow 'has' or 'had.'"),
                (f"to {base}", "An infinitive after 'has' or 'had' would mean 'must', and the sentence tells what happened."),
                (base, "The base form cannot follow 'has' or 'had.'")]
        if base == pp:
            pool = pool[:3]
        expl = f"'has' and 'had' are followed by the past participle, which for '{base}' is '{pp}'."
    text = frame.format(N=name)
    if difficulty == "hard":
        text = rng.choice(["According to the program notes, ", "As the logbook shows, ",
                           "By every account, "]) + soft_low(text)
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="verb_tense",
                 explanation=expl, tags=["conventions", "verb-tense", "irregular"])


# (words that reach the present, subject, verb forms, rest)
_VT_SINCE = [
    ("Since 2015", "the lab", ("publish", "publishes", "published", "published", "publishing"), "more than forty papers"),
    ("For the past decade", "the festival", ("attract", "attracts", "attracted", "attracted", "attracting"), "visitors from across the country"),
    ("Since the renovation", "the library", ("host", "hosts", "hosted", "hosted", "hosting"), "more than sixty lectures"),
    ("Ever since the flood", "the residents", ("keep", "keeps", "kept", "kept", "keeping"), "a wall of sandbags along the river"),
    ("Since the war", "one family", ("run", "runs", "ran", "run", "running"), "the mill on the hill"),
    ("Since the group's first recital", "the singers", ("perform", "performs", "performed", "performed", "performing"), "in more than twenty cities"),
    ("Over the last five years", "the reef", ("recover", "recovers", "recovered", "recovered", "recovering"), "much of its lost coral"),
    ("Since the merger", "the two companies", ("open", "opens", "opened", "opened", "opening"), "offices in four countries"),
    ("Since the trail opened", "hikers", ("report", "reports", "reported", "reported", "reporting"), "nine sightings of the rare orchid"),
    ("In the three years since the fire", "the volunteers", ("plant", "plants", "planted", "planted", "planting"), "nearly ten thousand trees"),
    ("Since her retirement", "the judge", ("write", "writes", "wrote", "written", "writing"), "two novels about the sea"),
    ("Since the last census", "the village", ("grow", "grows", "grew", "grown", "growing"), "by almost two hundred people"),
]


@family(fill_in=True)
def vt_present_perfect(rng, difficulty):
    """'Since' and 'over the last years' reach the present, beside other perfect forms."""
    return _perfect_item(rng, difficulty, "perfect")


_VT_PASS = [
    ("In 1911 a crew of six set out to map the northern coast.", "past",
     "Along the way, the team", "record", "the location of every inlet", "Their charts were used for decades."),
    ("Every autumn the village holds a harvest fair on the green.", "present",
     "Each year, the head baker", "sell", "hundreds of apple tarts before noon", "The recipe has not changed in a century."),
    ("The new observatory will open to the public next spring.", "future",
     "On clear nights, visitors", "view", "the rings of Saturn through the main telescope", "Tickets go on sale in March."),
    ("Last summer Hana spent two months at a marine station.", "past",
     "Most mornings, she", "count", "the fish along a stretch of reef", "The data went into a regional survey."),
    ("The city's streetcar line reopened in 2019 after a long closure.", "present",
     "Today the line", "carry", "about nine thousand riders a day", "A second line is planned."),
    ("The bakery plans to move to a larger shop next year.", "future",
     "After the move, the ovens", "run", "around the clock", "The owners expect to hire six more bakers."),
    ("In the 1950s the mill employed half the town.", "past",
     "Each shift, the workers", "produce", "miles of cotton cloth", "The mill closed in 1983."),
    ("Mateo coaches a youth soccer team on weekends.", "present",
     "Before each match, he", "walk", "the field to check for holes", "The players rarely notice."),
    # The planetarium must be gone, or present-habitual "fill" fits as well as "filled".
    ("In 1962 the town built a small planetarium beside the library.", "past",
     "In its first years, families", "fill", "every seat under the dome on Friday nights",
     "The planetarium closed in 1985."),
    ("The ferry company will add a third boat next summer.", "future",
     "With the extra boat, crews", "carry", "twice as many bicycles on weekend crossings", "Cyclists have asked for this for years."),
    ("Every winter the pond behind the school freezes solid.", "present",
     "Most afternoons, students", "skate", "until the light fades", "A custodian checks the ice each morning."),
    ("Last spring a late frost hit the orchard.", "past",
     "For a week, the growers", "keep", "small fires burning between the rows at night", "Most of the blossoms survived."),
    ("The museum bought its first painting in 1920.", "perfect",
     "Since then, the collection", "grow", "to more than nine thousand works", "Only a tenth of them are on display."),
    ("The bridge was closed to trucks in 2012.", "perfect",
     "Since that day, drivers", "take", "the long road through the valley", "A new bridge is still only a drawing."),
    ("The two choirs first sang together in 1998.", "perfect",
     "Since that concert, they", "perform", "in eleven countries", "This year's tour begins in Lisbon."),
    ("The river was cleaned up thirty years ago.", "perfect",
     "In the years since, otters", "return", "to every one of its streams", "Children now know them by sight."),
]
_VT_FORMS = {"record": ("records", "record", "recorded", "will record", "recording"),
             "sell": ("sells", "sell", "sold", "will sell", "selling"),
             "view": ("views", "view", "viewed", "will view", "viewing"),
             "count": ("counts", "count", "counted", "will count", "counting"),
             "carry": ("carries", "carry", "carried", "will carry", "carrying"),
             "run": ("runs", "run", "ran", "will run", "running"),
             "produce": ("produces", "produce", "produced", "will produce", "producing"),
             "walk": ("walks", "walk", "walked", "will walk", "walking"),
             "fill": ("fills", "fill", "filled", "will fill", "filling"),
             "skate": ("skates", "skate", "skated", "will skate", "skating"),
             "keep": ("keeps", "keep", "kept", "will keep", "keeping"),
             "grow": ("grows", "grow", "grew", "will grow", "growing"),
             "take": ("takes", "take", "took", "will take", "taking"),
             "perform": ("performs", "perform", "performed", "will perform", "performing"),
             "return": ("returns", "return", "returned", "will return", "returning")}
_VT_SING_SUBJ = {"she", "he", "baker", "line", "team", "collection"}


_VT_PARTICIPLE = {"ran": "run", "grew": "grown", "took": "taken"}


@family(fill_in=True, small_space=True)
def vt_passage(rng, difficulty):
    """Mini passage: the lead sentence sets the time frame for the blank."""
    tense = rng.choice(_TENSES)
    lead, _, pre, base, obj, close = rng.choice([x for x in _VT_PASS if x[1] == tense])
    s3, pl, past, fut, ing = _VT_FORMS[base]
    plural = pre.split()[-1] not in _VT_SING_SUBJ
    frame = {"past": "the first sentence sets a finished time in the past", "present": "the passage describes how things are now",
             "future": "the first sentence speaks of what is still to come", "perfect": "the period runs from that past event up to now"}[tense]
    right, ds = _tense_options(rng, tense, plural, (pl, s3, past, _VT_PARTICIPLE.get(past, past), ing), frame)
    correct = (right, f"Correct. {cap(frame)}, so the verb is in {_VT_NEED[tense]}.")
    if difficulty == "easy":
        text = f"{lead} {pre} ___ {obj}."
    elif difficulty == "medium":
        text = f"{lead} {pre} ___ {obj}. {close}"
    else:
        aside = {"past": ["as the records show,", "according to the logbook,"], "present": ["as anyone in town can tell you,", "whatever the weather,"],
                 "future": ["weather permitting,", "if all goes well,"], "perfect": ["to many people's surprise,", "year after year,"]}[tense]
        text = f"{lead} {pre}, {rng.choice(aside)} ___ {obj}. {close}"
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="verb_tense",
                 explanation=f"Find the time frame in the sentences around the blank: {frame}. The verb that fits is '{right}'.",
                 tags=["conventions", "verb-tense", "passage"], est=55)


@family(fill_in=True)
def vt_clause_options(rng, difficulty):
    """Options are whole clauses that differ in verb tense or form."""
    tense = rng.choice(_TENSES)
    base, s3, past, pp, ing = forms = rng.choice(_VERBS)
    subj, plural = _vt_who(rng, base)
    cue = rng.choice(_VT_TIME[tense])
    tail = rng.choice(_VT_DO[base][2 if tense in ("present", "perfect") else 1])
    right, ds = _tense_options(rng, tense, plural, forms, f"'{cue}' {_VT_WHY[tense]}")
    if rng.random() < 0.5:          # one wrong option is not a clause at all
        ds[rng.randrange(3)] = rng.choice([(ing, "An -ing form alone cannot be the main verb of the clause."),
                                           (f"to {base}", "An infinitive cannot be the main verb of the clause.")])
    frame = rng.choice(["{cue}, ___.", "As planned, {low}, ___.", "According to the newsletter, {low}, ___."] if tense == "future" else
                       ["{cue}, ___.", "According to the newsletter, {low}, ___.", "As far as anyone knows, {low}, ___."])
    text = frame.format(cue=cue, low=cue[0].lower() + cue[1:])
    return build(rng, fill(text, conv_stem(rng)), (f"{subj} {right} {tail}", f"Correct. '{cue}' {_VT_WHY[tense]}, which calls for {_VT_NEED[tense]}."),
                 [(f"{subj} {form} {tail}", why) for form, why in ds], subskill="verb_tense",
                 explanation=f"'{cue}' {_VT_WHY[tense]}, so the clause needs {_VT_NEED[tense]}: '{right}'.",
                 tags=["conventions", "verb-tense", "clause-options"], est=50)


# =========================================================================== #
# PARALLEL STRUCTURE
# =========================================================================== #
# (gerund phrase, base phrase, past phrase, noun phrase)
_PAR_ACTS = [
    ("managing the budget", "manage the budget", "managed the budget", "budget management"),
    ("writing weekly reports", "write weekly reports", "wrote weekly reports", "weekly reports"),
    ("training new staff", "train new staff", "trained new staff", "staff training"),
    ("scheduling interviews", "schedule interviews", "scheduled interviews", "interview scheduling"),
    ("analyzing the data", "analyze the data", "analyzed the data", "data analysis"),
    ("editing the manuscript", "edit the manuscript", "edited the manuscript", "manuscript editing"),
    ("planning the events", "plan the events", "planned the events", "event planning"),
    ("testing the software", "test the software", "tested the software", "software testing"),
    ("designing the posters", "design the posters", "designed the posters", "poster design"),
    ("tracking expenses", "track expenses", "tracked expenses", "expense tracking"),
    ("leading discussions", "lead discussions", "led discussions", "discussion leadership"),
    ("reviewing applications", "review applications", "reviewed applications", "application review"),
    ("mapping the trails", "map the trails", "mapped the trails", "trail mapping"),
    ("cataloging the fossils", "catalog the fossils", "cataloged the fossils", "fossil cataloging"),
]


# The same task as (-ing phrase, base phrase, past phrase, noun phrase); a frame decides which form
# its items take. Every question offers the same four forms, so none of them is always right.
_PAR_FORMS = ("ing", "to", "bare", "past")


_PAR_NAMES = {"ing": "an -ing phrase", "to": "an infinitive with 'to'", "bare": "a verb in its base form", "past": "a verb in the past tense"}


_PAR_PLURAL = {"ing": "-ing phrases", "to": "infinitives with 'to'", "bare": "verbs in their base form", "past": "verbs in the past tense"}


def _par_forms(act):
    g, b, p, _noun = act
    return {"ing": g, "to": f"to {b}", "bare": b, "past": p}


def _par_options(act, kind, sample):
    """(right form of the third item, the three other forms) for a list of ``kind`` items."""
    forms = _par_forms(act)
    return ((forms[kind], f"Correct. The other items are like '{sample}', and this is {_PAR_NAMES[kind]} too."),
            [(forms[k], f"This is {_PAR_NAMES[k]}, but the other items are like '{sample}'.") for k in _PAR_FORMS if k != kind])


_PAR_FRAMES = {
    "ing": ["The internship involves {a}, {b}, and ___.", "Most of the job consists of {a}, {b}, and ___.", "{N} spent the summer {a}, {b}, and ___."],
    "to": ["The internship requires students {a}, {b}, and ___.", "{N} was hired {a}, {b}, and ___.", "The new assistant agreed {a}, {b}, and ___."],
    "bare": ["At the internship, {N} learned how to {a}, {b}, and ___.", "Each assistant must {a}, {b}, and ___.", "The program helps students {a}, {b}, and ___."],
    "past": ["In her first month, the intern {a}, {b}, and ___.", "Last summer {N} {a}, {b}, and ___.", "Before the deadline, the staff {a}, {b}, and ___."],
}


@family(fill_in=True)
def par_series(rng, difficulty):
    """Third item of a series must match the form of the first two."""
    one, two, three = rng.sample(_PAR_ACTS, 3)
    kind = rng.choice(["ing", "to", "bare"] if difficulty == "easy" else _PAR_FORMS)
    a, b = _par_forms(one)[kind], _par_forms(two)[kind]
    text = rng.choice(_PAR_FRAMES[kind]).format(a=a, b=b, N=rng.choice(NAMES))
    if difficulty == "hard":
        text = rng.choice(["The notice is short. ", "The report gives a few details. ", "The interview covers the early years. "]) + text
    correct, ds = _par_options(three, kind, a)
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="parallel_structure",
                 explanation=(f"Items in a series share one form. '{cap(a)}' and '{b}' are {_PAR_PLURAL[kind]}, so the third item is "
                              f"'{correct[0]}'."),
                 tags=["conventions", "parallelism", "series"], est=50)


# "Both ... and", "not only ... but also", "either ... or": what follows the two words must match.
# (noun phrase, adjective, -ing phrase, clause) for two good points of one thing
_PAR_TRAITS = [
    ("its clarity", "clear", "being clear", "that it was clear"), ("its humor", "funny", "being funny", "that it was funny"),
    ("its simplicity", "simple", "being simple", "that it was simple"), ("its accuracy", "accurate", "being accurate", "that it was accurate"),
    ("its boldness", "bold", "being bold", "that it was bold"), ("its honesty", "honest", "being honest", "that it was honest"),
    ("its originality", "original", "being original", "that it was original"), ("its strength", "strong", "being strong", "that it was strong"),
]


_PAR_TRAIT_NAMES = ["a noun phrase", "an adjective", "an -ing phrase", "a clause with 'that'"]


_PAR_TRAIT_FRAMES = [
    ["The judges praised the entry not only for {a} but also for ___.", "The {t} won the prize both for {a} and for ___."],
    ["The {t} was not only {a} but also ___.", "Reviewers found the {t} both {a} and ___."],
    ["The {t} was praised not only for {a} but also for ___.", "The {t} is known both for {a} and for ___."],
    ["Of the {t}, the judges said not only {a} but also ___.", "Of the {t}, one critic wrote both {a} and ___."],
]


@family(fill_in=True)
def par_correlative(rng, difficulty):
    """Correlative pairs (not only...but also, both...and) need matching forms."""
    one, two = rng.sample(_PAR_TRAITS, 2)
    k = rng.choice([0, 1, 2] if difficulty == "easy" else [0, 1, 2, 3])
    text = rng.choice(_PAR_TRAIT_FRAMES[k]).format(a=one[k], t=rng.choice(["design", "essay", "speech", "film"]))
    if difficulty == "hard":
        text = text + " " + rng.choice(["Few disagreed.", "The decision was unanimous.", "The article explains why."])
    pair = "not only ... but also" if "not only" in text else "both ... and"
    return build(rng, fill(text, conv_stem(rng)), (two[k], f"Correct. '{one[k]}' and '{two[k]}' have the same form: each is {_PAR_TRAIT_NAMES[k]}."),
                 [(two[j], f"This is {_PAR_TRAIT_NAMES[j]}, but the first half has {_PAR_TRAIT_NAMES[k]}: '{one[k]}'.") for j in range(4) if j != k],
                 subskill="parallel_structure",
                 explanation=(f"With '{pair}', the words after each half must have the same form. The first half has {_PAR_TRAIT_NAMES[k]}, "
                              f"'{one[k]}', so the second half needs one too: '{two[k]}'."),
                 tags=["conventions", "parallelism", "correlative"], est=50)


# (-ing phrase, infinitive, noun, clause) for two things that can be compared. Neither verb fits the other
# noun: "It was harder to learn the guitar than the piano" is good English, so the noun would be right.
_PAR_COMP = [
    (("reading the novel", "to read the novel", "the novel", "when they read the novel"),
     ("watching the film", "to watch the film", "the film", "when they watched the film")),
    (("climbing the tower", "to climb the tower", "the tower", "when they climbed the tower"),
     ("crossing the bay", "to cross the bay", "the bay", "when they crossed the bay")),
    (("knitting the scarf", "to knit the scarf", "the scarf", "when they knitted the scarf"),
     ("baking the bread", "to bake the bread", "the bread", "when they baked the bread")),
    (("paddling the canoe", "to paddle the canoe", "the canoe", "when they paddled the canoe"),
     ("driving the truck", "to drive the truck", "the truck", "when they drove the truck")),
    (("writing the report", "to write the report", "the report", "when they wrote the report"),
     ("painting the fence", "to paint the fence", "the fence", "when they painted the fence")),
    (("milking the goat", "to milk the goat", "the goat", "when they milked the goat"),
     ("mowing the lawn", "to mow the lawn", "the lawn", "when they mowed the lawn")),
    (("solving the puzzle", "to solve the puzzle", "the puzzle", "when they solved the puzzle"),
     ("carrying the trunk", "to carry the trunk", "the trunk", "when they carried the trunk")),
    (("cooking the soup", "to cook the soup", "the soup", "when they cooked the soup"),
     ("washing the pot", "to wash the pot", "the pot", "when they washed the pot")),
    (("tuning the piano", "to tune the piano", "the piano", "when they tuned the piano"),
     ("folding the tent", "to fold the tent", "the tent", "when they folded the tent")),
    (("writing the letter", "to write the letter", "the letter", "when they wrote the letter"),
     ("flying the kite", "to fly the kite", "the kite", "when they flew the kite")),
]


_PAR_COMP_KINDS = ["an -ing phrase", "an infinitive with 'to'", "a plain noun phrase"]


def _par_compare(rng, difficulty, adjs, tag, lead_ins, closers):
    """Both sides of a comparison in the same form: -ing phrase, infinitive or noun."""
    one, two = rng.choice(_PAR_COMP)
    if rng.random() < 0.5:
        one, two = two, one
    k = rng.randrange(3)
    if k == 2:                  # what can be said of a truck and a goat as well as of a novel ("less tiring than the tent" cannot)
        adjs = ["as memorable as", "as interesting as"] if adjs[0].startswith("as ") else [
            "more memorable than", "less memorable than", "more interesting than", "less interesting than"]
    adj, than = rng.choice(adjs).rsplit(" ", 1)
    text = f"It was {adj} {one[1]} {than} ___." if k == 1 else f"{cap(one[k])} was {adj} {than} ___."
    if difficulty != "easy":
        text = rng.choice(lead_ins) + low(text)
    if difficulty == "hard":
        text = text + " " + rng.choice(closers)
    ds = [(two[j], f"This is {_PAR_COMP_KINDS[j]}, but the other side of the comparison is {_PAR_COMP_KINDS[k]}: '{one[k]}'.") for j in range(3) if j != k]
    ds.append((two[3], f"This is a clause, but the other side of the comparison is {_PAR_COMP_KINDS[k]}: '{one[k]}'."))
    return build(rng, fill(text, conv_stem(rng)), (two[k], f"Correct. '{cap(one[k])}' and '{two[k]}' have the same form: each is {_PAR_COMP_KINDS[k]}."), ds,
                 subskill="parallel_structure",
                 explanation=(f"The two things compared must have the same form. One side is {_PAR_COMP_KINDS[k]}, '{one[k]}', so the other must be "
                              f"one too: '{two[k]}'."),
                 tags=["conventions", "parallelism", tag], est=50)
_PAR_COMP_ADJ = ["more rewarding than", "far slower than", "less expensive than", "more tiring than",
                 "just as satisfying as", "no harder than"]


@family(fill_in=True)
def par_comparison(rng, difficulty):
    """Compared items must share a form ('Reading X is better than watching Y')."""
    return _par_compare(rng, difficulty, ["harder than", "easier than", "more interesting than", "less tiring than"], "comparison",
                        ["In the end, ", "For most of the group, ", "As it turned out, "],
                        ["Nobody regretted the choice.", "The difference was striking.", "The group agreed."])


# (who, two verb phrases, the third as (past, plain present, -ing, base), the noun alone, how the list is built)
_PAR_VERB_SERIES = [
    ("The volunteers", ("cleared the trail", "clear the trail", "clearing the trail"), ("repaired the footbridge", "repair the footbridge", "repairing the footbridge"),
     ("painted the signs", "paint the signs", "painting the signs"), "the signs"),
    ("The crew members", ("secured the sails", "secure the sails", "securing the sails"), ("checked the radio", "check the radio", "checking the radio"),
     ("closed the hatches", "close the hatches", "closing the hatches"), "the hatches"),
    ("The bakers", ("fed the starter", "feed the starter", "feeding the starter"), ("mixed the dough", "mix the dough", "mixing the dough"),
     ("lit the ovens", "light the ovens", "lighting the ovens"), "the ovens"),
    ("The students", ("mapped the site", "map the site", "mapping the site"), ("photographed each layer", "photograph each layer", "photographing each layer"),
     ("labeled every find", "label every find", "labeling every find"), "every find"),
    ("The musicians", ("played two sets", "play two sets", "playing two sets"), ("signed posters", "sign posters", "signing posters"),
     ("packed the van", "pack the van", "packing the van"), "the van"),
    ("The farmers", ("plowed the lower field", "plow the lower field", "plowing the lower field"), ("planted barley", "plant barley", "planting barley"),
     ("mended the fences", "mend the fences", "mending the fences"), "the fences"),
    ("The librarians", ("dried the prints", "dry the prints", "drying the prints"), ("rebuilt the shelves", "rebuild the shelves", "rebuilding the shelves"),
     ("scanned the letters", "scan the letters", "scanning the letters"), "the letters"),
    ("The rangers", ("unlocked the gates", "unlock the gates", "unlocking the gates"), ("checked the trail cameras", "check the trail cameras", "checking the trail cameras"),
     ("logged the night's temperatures", "log the night's temperatures", "logging the night's temperatures"), "the night's temperatures"),
    ("The lifeguards", ("repainted the towers", "repaint the towers", "repainting the towers"), ("tied new ropes", "tie new ropes", "tying new ropes"),
     ("tested the rescue boats", "test the rescue boats", "testing the rescue boats"), "the rescue boats"),
    ("The curators", ("unlocked the archive", "unlock the archive", "unlocking the archive"), ("cleaned the glass cases", "clean the glass cases", "cleaning the glass cases"),
     ("turned the fragile pages", "turn the fragile pages", "turning the fragile pages"), "the fragile pages"),
]


@family(fill_in=True)
def par_verb_series(rng, difficulty):
    """Verbs in a series keep the same tense and form: past, present or -ing."""
    who, one, two, three, noun = rng.choice(_PAR_VERB_SERIES)
    k = rng.randrange(3)
    text = {0: f"{rng.choice(['Last week', 'Before the storm', 'On the first day'])} {low(who)} {one[0]}, {two[0]}, and ___.",
            1: f"{rng.choice(['Every spring', 'On most mornings', 'These days'])} {low(who)} {one[1]}, {two[1]}, and ___.",
            2: f"{who} spent the {rng.choice(['day', 'weekend', 'morning'])} {one[2]}, {two[2]}, and ___."}[k]
    kinds = ["verbs in the past tense", "verbs in the present tense", "-ing phrases"]
    pool = [(three[j], f"The first two items are {kinds[k]}, and this is not.") for j in range(3) if j != k]
    pool += [(f"to {three[1]}", f"The first two items are {kinds[k]}, and an infinitive does not match them."),
             (noun, "The third item has no verb, so it does not match the first two.")]
    if difficulty == "hard":
        text = text + " " + rng.choice(["The list is on the wall.", "Nothing was left to chance.", "Nobody complained."])
    return build(rng, fill(text, conv_stem(rng)), (three[k], f"Correct. All three items are {kinds[k]}."), pool[:2] if difficulty != "easy" else [pool[0]], pool=pool,
                 subskill="parallel_structure",
                 explanation=f"The items of a series share one form. The first two are {kinds[k]}, '{one[k]}' and '{two[k]}', so the third is '{three[k]}'.",
                 tags=["conventions", "parallelism", "verb-series"], est=50)


@family(fill_in=False)
def par_whole_sentence(rng, difficulty):
    """Whole-sentence options: only one keeps the series parallel."""
    one, two, three = (_par_forms(x) | {"noun": x[3]} for x in rng.sample(_PAR_ACTS, 3))
    kind = rng.choice(["ing", "to", "past"])
    lead = rng.choice({"ing": ["The job involves", "Her duties include", "The internship mostly consists of"],
                       "to": ["The new assistant was hired", "The program teaches students", "The interns were asked"],
                       "past": ["In her first month, the intern", "Last spring the editor", "Before the opening, the staff"]}[kind])
    a, b, c = one[kind], two[kind], three[kind]
    other = {"ing": "to", "to": "ing", "past": "ing"}[kind]
    names = {"ing": "-ing phrases", "to": "infinitives", "past": "verbs in the past tense"}[kind]
    correct = (f"{lead} {a}, {b}, and {c}.", f"Correct. All three items are {names}.")
    pool = [(f"{lead} {a}, {b}, and {three[other]}.", f"The first two items are {names}, but the third is not."),
            (f"{lead} {a}, {two[other]}, and {c}.", f"The first and third items are {names}, but the second is not."),
            (f"{lead} {a}, {two['noun']}, and {c}.", f"The second item is a plain noun phrase, but the others are {names}."),
            (f"{lead} {a}, {b}, and {'she' if 'assistant' in lead or 'intern' in lead.split() or 'editor' in lead or 'job' in lead or 'Her' in lead else 'they'} {three['past']}.", "The third item is a clause with its own subject."),
            (f"{lead} {a}, {two[other]}, and {three[other]}.", f"The first item does not have the form of the other two.")]
    stem = rng.choice(["Which choice keeps the items in the series parallel?",
                       "Which version of the sentence conforms to the conventions of Standard English?"])
    return build(rng, stem, correct, [], pool=pool, subskill="parallel_structure",
                 explanation=f"Every item in a series takes the same grammatical form. Here '{a}', '{b}' and '{c}' are all {names}.",
                 tags=["conventions", "parallelism", "whole-sentence"], est=55)


# (opening, sentence with the series, its form, closing, [(-ing, base, past, noun phrase with no verb), ...])
_PAR_PASS = [
    ("The community garden opened with twelve plots.", "Members spend their Saturdays {a}, {b}, and ___.", 0, "Surplus vegetables go to a food bank.",
     [("weeding the beds", "weed the beds", "weeded the beds", "the weeds"), ("watering seedlings", "water seedlings", "watered seedlings", "seedlings"),
      ("trading tips with neighbors", "trade tips with neighbors", "traded tips with neighbors", "neighbors' tips"), ("mending the fence", "mend the fence", "mended the fence", "the fence")]),
    ("The expedition reached base camp on the third day.", "From there, the climbers planned to {a}, {b}, and ___.", 1, "Weather delayed them a week.",
     [("resting for a day", "rest for a day", "rested for a day", "a day's rest"), ("sorting their gear", "sort their gear", "sorted their gear", "their gear"),
      ("scouting the upper route", "scout the upper route", "scouted the upper route", "the upper route"), ("storing extra food", "store extra food", "stored extra food", "extra food")]),
    ("The museum's conservation lab is open to visitors on Fridays.", "Guests can watch the staff {a}, {b}, and ___.", 1, "Tours fill up weeks ahead.",
     [("cleaning old canvases", "clean old canvases", "cleaned old canvases", "old canvases"), ("mending torn pages", "mend torn pages", "mended torn pages", "torn pages"),
      ("rebinding damaged books", "rebind damaged books", "rebound damaged books", "damaged books"), ("testing pigments", "test pigments", "tested pigments", "pigments")]),
    ("Rosa's bakery runs on a strict morning routine.", "By six she has {a}, {b}, and ___.", 2, "The doors open at seven.",
     [("shaping the loaves", "shape the loaves", "shaped the loaves", "the loaves"), ("lighting the ovens", "light the ovens", "lit the ovens", "the ovens"),
      ("brewing the first coffee", "brew the first coffee", "brewed the first coffee", "the first coffee"), ("sweeping the front step", "sweep the front step", "swept the front step", "the front step")]),
    ("The old theater was saved by its neighbors.", "Over one winter they {a}, {b}, and ___.", 2, "The first play opened in April.",
     [("patching the roof", "patch the roof", "patched the roof", "the roof"), ("painting the lobby", "paint the lobby", "painted the lobby", "the lobby"),
      ("sewing new curtains", "sew new curtains", "sewed new curtains", "new curtains"), ("rewiring the stage lights", "rewire the stage lights", "rewired the stage lights", "the stage lights")]),
    ("The school newspaper has a staff of five.", "Each week they take turns {a}, {b}, and ___.", 0, "The paper comes out on Fridays.",
     [("interviewing teachers", "interview teachers", "interviewed teachers", "teachers"), ("checking facts", "check facts", "checked facts", "facts"),
      ("drawing the cartoon", "draw the cartoon", "drew the cartoon", "the cartoon"), ("folding the copies", "fold the copies", "folded the copies", "the copies")]),
    ("The river cleanup starts at eight.", "Volunteers are asked to {a}, {b}, and ___.", 1, "Lunch is served on the bank at noon.",
     [("wearing boots", "wear boots", "wore boots", "boots"), ("bringing gloves", "bring gloves", "brought gloves", "gloves"),
      ("staying in pairs", "stay in pairs", "stayed in pairs", "pairs"), ("sorting the trash by type", "sort the trash by type", "sorted the trash by type", "the trash by type")]),
    ("The lighthouse keeper left a detailed diary.", "On a single day in 1902 he {a}, {b}, and ___.", 2, "The entry ends with a remark about the wind.",
     [("rowing to shore", "row to shore", "rowed to shore", "a boat to shore"), ("repairing the lamp", "repair the lamp", "repaired the lamp", "the lamp"),
      ("counting thirty ships", "count thirty ships", "counted thirty ships", "thirty ships"), ("writing four letters", "write four letters", "wrote four letters", "four letters")]),
]


@family(fill_in=True)
def par_passage(rng, difficulty):
    """Mini passage; the series with the blank sits in the middle sentence."""
    lead, mid, k, close, items = rng.choice(_PAR_PASS)
    one, two, three = rng.sample(items, 3)
    text = mid.format(a=one[k], b=two[k])
    names = ["an -ing phrase", "a verb in its base form", "a verb in the past tense" if "has" not in mid else "a participle after 'has'"]
    correct = (three[k], f"Correct. '{three[k]}' has the form of '{one[k]}' and '{two[k]}'.")
    pool = [(three[j], f"The first two items are like '{one[k]}', and this form does not match them.") for j in range(3) if j != k]
    pool += [(three[3], "The third item has no verb, so it does not match the first two."),
             (f"to {three[1]}", f"The first two items are like '{one[k]}'; adding 'to' here breaks the pattern.")]
    full = f"{lead} {text}" if difficulty == "easy" else f"{lead} {text} {close}"
    return build(rng, fill(full, conv_stem(rng)), correct, [rng.choice(pool[:2])], pool=pool, subskill="parallel_structure",
                 explanation=(f"The blank completes a series. The first two items, '{one[k]}' and '{two[k]}', each have {names[k]}, so the "
                              f"third is '{three[k]}'."),
                 tags=["conventions", "parallelism", "passage"], est=55)


# (one activity as -ing form, infinitive, base form, a noun or a clause that does not match)
_PAR_SKILLS = [
    ("drawing", "to draw", "draw", "a drawing"), ("cooking", "to cook", "cook", "good cooks"), ("sewing", "to sew", "sew", "a sewing machine"),
    ("planning meals", "to plan meals", "plan meals", "a meal plan"), ("speaking in public", "to speak in public", "speak in public", "public speeches"),
    ("reading maps", "to read maps", "read maps", "maps"), ("painting", "to paint", "paint", "paintings"), ("sailing", "to sail", "sail", "a sailboat"),
    ("keeping bees", "to keep bees", "keep bees", "bees"), ("baking bread", "to bake bread", "bake bread", "bread"),
    ("fixing bicycles", "to fix bicycles", "fix bicycles", "bicycles"), ("playing chess", "to play chess", "play chess", "chess games"),
]


_PAR_SKILL_FRAMES = [
    ["The residents enjoy {a}, {b}, and ___.", "The evening classes cover {a}, {b}, and ___.", "{N}'s hobbies include {a}, {b}, and ___."],
    ["The program teaches people {a}, {b}, and ___.", "Over the winter {N} learned {a}, {b}, and ___.", "Many visitors come {a}, {b}, and ___."],
    ["The camp lets children {a}, {b}, and ___.", "On rainy days we can {a}, {b}, and ___.", "On rainy days the campers {a}, {b}, and ___."],
]


# =========================================================================== #
# PRONOUN-ANTECEDENT AGREEMENT
# =========================================================================== #
# Organizations and places, not groups of people ("the team", "the orchestra"): American
# Organizations and places, not groups of people ("the team", "the orchestra"): American
# writing often follows those with "their", so they appear only where the sentence says that
# the group acts as one (pa_collective).
_PA_SING = ["The company", "The library", "The bakery", "The school", "The city",
            "The foundation", "The museum", "The agency", "The university", "The theater",
            "The clinic", "The hospital"]
_PA_PLUR = ["The scientists", "The engineers", "The volunteers", "The students", "The historians", "The divers",
            "The teachers", "The artists", "The farmers", "The designers", "The residents", "The photographers"]


_PA_TAILS = {"sing": ["released ___ annual report on time", "celebrated ___ fiftieth birthday in May", "updated ___ website",
                      "defended ___ final decision", "expanded ___ summer program", "opened ___ doors an hour early"],
             "plur": ["celebrated ___ hard-won victory", "published ___ findings in May", "defended ___ final decision",
                      "changed ___ plans at the last minute", "shared ___ notes with the visitors", "packed ___ bags before dawn"]}


# Clauses that need a subject and a verb: "it's" for one thing, "they're" for several people. "It" cannot be tired
# or proud, and "they" cannot be too small for the crowds when only one building is named.
_PA_TAILS_BE = {"sing": ["is closed this week because ___ being repainted", "will move in May because ___ too small for the crowds",
                         "is hard to find because ___ behind the old mill"],
                "plur": ["asked for help because ___ new to the area", "went home early because ___ tired of waiting",
                         "speak to every class because ___ proud of the project"]}
_PA_BAIT_SHORT = {"plural": ["between the two rivers", "near the twin bridges", "beside the railroad tracks"],
                  "singular": ["on the night shift", "from the coast", "in the northern valley"]}
_PA_BAIT_LONG = {"plural": ["after several weeks of delays", "after two false starts",
                            "despite objections from two neighboring towns"],
                 # used after PLURAL antecedents (often people): no "which"/"it" clauses,
                 # which would need a singular thing to attach to ("The members, which...")
                 "singular": ["after a long meeting with the director",
                              "despite a short delay",
                              "with the help of a single veteran guide"]}


def _poss_opts(plural, noun, own=True):
    """its / their / it's / they're: (right, wrong options). ``own`` False: the blank needs a
    subject and a verb, so a contraction is right. The same four forms are offered every time."""
    num, anti = ("plural", "singular") if plural else ("singular", "plural")
    right = ("their" if plural else "its") if own else ("they're" if plural else "it's")
    why = {"its": f"'its' is singular, but '{noun}' is plural." if own else "'its' shows ownership, and the blank needs a subject and a verb.",
           "their": f"'their' is plural, but '{noun}' is singular." if own else "'their' shows ownership, and the blank needs a subject and a verb.",
           "it's": "'it's' means 'it is' or 'it has'; it does not show ownership." if own else f"'it's' is singular, but '{noun}' is plural.",
           "they're": "'they're' means 'they are'; it does not show ownership." if own else f"'they're' is plural, but '{noun}' is singular."}
    return right, [(w, why[w]) for w in why if w != right], []


def _subj_opts(plural, noun, sing, plur, ing):
    """it / they with its verb: (right, must, pool). ``sing`` and ``plur`` are the verb's forms
    after 'it' and 'they'. The other options do not depend on the number."""
    good, bad = ("they", "it") if plural else ("it", "they")
    verb, other = (plur, sing) if plural else (sing, plur)
    num, anti = ("plural", "singular") if plural else ("singular", "plural")
    must = [(f"{bad} {other}", f"'{noun}' is {num}, but '{bad}' is {anti}.")]
    pool = [(plur, "Without a pronoun this part of the sentence has no subject."),
            (ing, "Without a subject and a finite verb this is only a fragment."),
            (f"them {plur}", "'them' cannot be the subject of a verb."),
            (f"its {sing}", "'its' cannot be the subject of a verb.")]
    return f"{good} {verb}", must, pool


@family(fill_in=True)
def pa_possessive(rng, difficulty):
    """its / their / it's / they're, with an opposite-number noun between antecedent and pronoun."""
    plural = rng.random() < 0.52
    side = "plur" if plural else "sing"
    ante = rng.choice(_PA_PLUR if plural else _PA_SING)
    own = rng.random() < 0.62
    mid = ""
    if own and difficulty != "easy":
        bait = "singular" if plural else "plural"
        mid = " " + rng.choice(_PA_BAIT_SHORT[bait]) if difficulty == "medium" else ", " + rng.choice(_PA_BAIT_LONG[bait]) + ","
    tail = rng.choice((_PA_TAILS if own else _PA_TAILS_BE)[side])
    right, ds, pool = _poss_opts(plural, ante, own)
    num = "plural" if plural else "singular"
    correct = (right, f"Correct. '{ante}' is {num}, " + (f"and what follows belongs to {'them' if plural else 'it'}: '{right}'." if own else
                                                         f"and the clause needs a subject and a verb: '{right}'."))
    text = f"{ante}{mid} {tail}."
    if difficulty != "easy" and not own:
        text = rng.choice(["The notice on the door is clear. ", "The newsletter explains it. ", "The reason is simple. "]) + text
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="pronoun_antecedent",
                 explanation=(f"The pronoun stands for '{low(ante)}', which is {num}. " +
                              (f"It shows ownership here, so it has no apostrophe: '{right}'." if own else
                               f"Read the clause with '{'they are' if plural else 'it is'}' in the blank: it works, so '{right}' is right.")),
                 tags=["conventions", "pronoun-antecedent"])


# (opening clause, verb after the pronoun, its -ing form, rest of the sentence)
_PA_SUBJ_FRAMES = [
    ("After {A} reviewed the plans,", "asked", "asking", "for a second survey"),
    ("Although {A} expected delays,", "finished", "finishing", "ahead of schedule"),
    ("Because {A} needed more space,", "moved", "moving", "to a larger building"),
    ("As soon as {A} received the grant,", "ordered", "ordering", "new equipment"),
    ("Once {A} had raised enough money,", "hired", "hiring", "a second architect"),
    ("When {A} ran short of paper,", "borrowed", "borrowing", "a few boxes from a neighbor"),
    ("Although {A} had never entered a contest,", "won", "winning", "first prize in June"),
    ("Because {A} had planned ahead,", "lost", "losing", "no time during the storm"),
]


_PA_SUBJ_SING = ["the bakery", "the library", "the company", "the agency",
                 "the foundation", "the startup", "the clinic", "the museum", "the school", "the theater"]


_PA_SUBJ_PLUR = ["the engineers", "the founders", "the volunteers", "the curators", "the scientists",
                 "the owners", "the teachers", "the designers", "the editors", "the researchers"]
# The bait has the other number but cannot itself do what the sentence says: "the startup of the
# two founders ... they moved" would let "they" mean the founders.
_PA_SUBJ_BAIT = {"plural": {"short": ["between the two rivers", "near the twin bridges", "beside the railroad tracks"],
                            "long": ["which had grown out of two small workshops downtown",
                                     "which sat between two busy streets", "after two long winters without heat"]},
                 "singular": {"short": ["from the main office", "on the night shift", "in the northern valley"],
                              "long": ["after a long meeting with the regional director",
                                       "despite a cold and rainy spring"]}}


@family(fill_in=True)
def pa_subject(rng, difficulty):
    """it / they as the subject referring back to a singular or plural noun."""
    plural = rng.random() < 0.5
    ante = rng.choice(_PA_SUBJ_PLUR if plural else _PA_SUBJ_SING)
    frame, verb, ing, rest = rng.choice(_PA_SUBJ_FRAMES)
    num = "plural" if plural else "singular"
    right, ds, pool = _subj_opts(plural, ante, verb, verb, ing)
    pronoun = right.split()[0]
    correct = (right, f"Correct. '{cap(ante)}' is {num}, so the subject pronoun is '{pronoun}'.")
    bait_num = "singular" if plural else "plural"
    named = ante
    if difficulty == "medium":
        named = f"{ante} {rng.choice(_PA_SUBJ_BAIT[bait_num]['short'])}"
    elif difficulty == "hard":
        named = f"{ante}, {rng.choice(_PA_SUBJ_BAIT[bait_num]['long'])},"
    text = f"{cap(frame.format(A=named))} ___ {rest}."
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="pronoun_antecedent",
                 explanation=f"The main clause needs a subject. It refers to '{ante}', which is {num}, so '{pronoun}' is required.",
                 tags=["conventions", "pronoun-antecedent", "subject-pronoun"])


# (text with three people, predicate, who is meant, a sentence that rules out the other two).
# With two names the only name offered beside "she" and "her" was always the answer.
_PA_AMBIG = [
    ("After {A} called {B} and {C} about the schedule,", "agreed to switch shifts", "B", "{C} kept her usual hours, and {A} had only asked."),
    ("When {A} handed the report to {B} and {C},", "noticed a mistake on the first page", "C", "Neither {A} nor {B} had seen it."),
    ("Before {A} interviewed {B} and {C},", "read both applications twice", "A", "{B} and {C} knew nothing about that."),
    ("Although {A} had coached both {B} and {C},", "never mentioned the award", "B", "{A} and {C} heard about it from a neighbor."),
    ("Once {A} had sent {B} and {C} the directions,", "left for the airport", "C", "{A} and {B} were not flying until the next day."),
    ("While {A} was teaching {B} and {C} the dance,", "kept checking the clock", "A", "{B} and {C} were in no hurry."),
    ("When {A} and {B} visited {C} at the farm,", "was asleep in the barn", "C", "{A} and {B} waited by the gate."),
    ("As soon as {A} introduced {B} to {C},", "started to laugh", "B", "{A} and {C} had no idea why."),
    ("Because {A} had lent {B} and {C} the car,", "walked to work all week", "A", "{B} and {C} drove past and waved."),
    ("After {A}, {B}, and {C} had finished the climb,", "wrote a book about it", "B", "{A} and {C} appear on almost every page."),
    ("When {A} and {B} asked {C} for help,", "was already on the way", "C", "{A} and {B} did not have to wait long."),
    ("Since {A} was older than {B} and {C},", "was allowed to steer the boat", "A", "{B} and {C} had to sit in the bow."),
]


# Names a reader might not read as "she": left out of ambiguous-pronoun items.
_UNISEX_NAMES = {"Sora", "Wren", "Yuki"}


@family(fill_in=True)
def pa_ambiguous(rng, difficulty):
    """Three people who could be 'she': name the one the rest of the text points to."""
    frame, pred, who, follow = rng.choice(_PA_AMBIG)
    # All three take the same pronoun, or "he"/"she" alone would settle the reference.
    subj = rng.choice(["she", "he"])
    group = [n for n in _NAMES if pron(n)[0] == subj and n not in _UNISEX_NAMES]
    three = dict(zip("ABC", rng.sample(group, 3)))
    target = three[who]
    others = [three[k] for k in "ABC" if k != who]
    text = f"{frame.format(**three)} ___ {pred}. {follow.format(**three).replace('her usual', pron(target)[2] + ' usual')}"
    if difficulty == "medium":
        text = rng.choice(["Later that week, ", "On Monday, ", "That afternoon, "]) + low(text)
    elif difficulty == "hard":
        text = rng.choice(["The diary tells it this way. ", "Nobody remembers the exact day. ", "The story is short. "]) + text
    correct = (target, f"Correct. The last sentence leaves only {target}, and naming {target} makes that clear.")
    ds = [(o, f"The last sentence rules {o} out.") for o in others] + [(subj, f"'{subj}' could be any of the three.")]
    stem = rng.choice(["Which choice makes clear who is meant?", "Which choice leaves no doubt about who is meant?"])
    return build(rng, fill(text, stem), correct, ds, subskill="pronoun_antecedent",
                 explanation=("A pronoun must point to one noun. When several people could be meant, name the right one. The last sentence says "
                              f"something about {others[0]} and {others[1]}, so {target} is meant."),
                 tags=["conventions", "pronoun-antecedent", "ambiguous"], est=50)


# (first sentence, sentence with the blank, "poss", "be" or the verb after the pronoun
#  as (singular, plural, -ing), plural?, noun meant, closing sentence)
_PA_PASS = [
    ("The bakery closed for six weeks last spring.", "By the reopening, ___ ovens had all been replaced", "poss", False,
     "bakery", "Customers noticed the new crust at once."),
    ("The city's three public pools open on the first of June.", "An inspector checks ___ filters every morning", "poss",
     True, "pools", "Attendance peaks in late July."),
    ("The town council met for nine hours on Tuesday.", "At midnight, voting as one body, ___ the budget",
     ("approved", "approved", "approving"), False, "council", "The vote was unanimous."),
    ("Two rival bakeries share a wall on Elm Street.", "Every morning ___ ovens heat the whole block", "poss", True,
     "bakeries", "Neighbors say they do not mind."),
    ("The research station sits above the Arctic Circle.", "During the winter ___ crew drops to six people", "poss", False,
     "station", "Supplies arrive twice a year."),
    ("The volunteers arrived before sunrise.", "Within an hour ___ the entire beach",
     ("had cleared", "had cleared", "having cleared"), True, "volunteers", "The city sent a thank-you note."),
    ("The museum's oldest gallery was closed for a year.", "In May ___ with a restored ceiling",
     ("reopened", "reopened", "reopening"), False, "gallery", "Visitors lined up around the block."),
    ("The founders of the company still work in the original garage.", "For thirty years ___ before the staff",
     ("has arrived", "have arrived", "having arrived"), True, "founders", "The garage is now a small museum."),
    ("The town's weather station has operated since 1952.", "Every morning ___ readings are posted at the post office",
     "poss", False, "station", "Farmers still check them before planting."),
    ("The twin lighthouses guard the northern channel.", "On foggy nights ___ horns sound every thirty seconds", "poss",
     True, "lighthouses", "Ships still rely on them."),
    ("The old mill beside the falls was sold in 1998.", "By the next summer ___ a small theater",
     ("had become", "had become", "becoming"), False, "mill", "The stage stands where the wheel once turned."),
    ("The divers mapped the sunken ferry over two summers.", "By the second August ___ every deck",
     ("had photographed", "had photographed", "having photographed"), True, "divers",
     "A museum has asked to display the images."),
    ("The old ferry will not sail this week.", "The captain says ___ still waiting for a new propeller", "be", False, "ferry",
     "Smaller boats will carry the mail."),
    ("The first strawberries are at the market.", "The growers say ___ smaller than usual this year", "be", True, "strawberries",
     "The rain came late."),
    ("The town's clock has been taken down.", "According to the mayor, ___ being cleaned for the first time since 1950", "be", False, "clock",
     "It will be back in the tower by fall."),
    ("Two young owls have moved into the barn.", "The farmer says ___ already hunting on their own", "be", True, "owls",
     "The mice have noticed."),
]


@family(fill_in=True, small_space=True)
def pa_passage(rng, difficulty):
    """Antecedent in the previous sentence; pronoun in the middle sentence."""
    lead, mid, what, plural, noun, close = rng.choice(_PA_PASS)
    num = "plural" if plural else "singular"
    right, ds, pool = _poss_opts(plural, noun, what == "poss") if isinstance(what, str) else _subj_opts(plural, noun, *what)
    correct = (right, f"Correct. The pronoun refers to '{noun}' in the previous sentence, which is {num}, "
                      f"so '{right.split()[0]}' agrees.")
    text = f"{lead} {mid}." if difficulty == "easy" else f"{lead} {mid}. {close}"
    if difficulty == "hard" and not re.search(r"\b(say|says|According)\b", mid):
        text = f"{lead} " + rng.choice(["As the local paper reported, ", "Not surprisingly, ",
                                        "According to the newsletter, "]) + low(mid) + f". {close}"
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="pronoun_antecedent",
                 explanation=("Find the noun the pronoun stands for, even when it is in the previous "
                              f"sentence. Here it is '{noun}', which is {num}, so the pronoun must be {num} too." +
                              (" The blank also needs a verb, so the contraction is right." if what == "be" else "")),
                 tags=["conventions", "pronoun-antecedent", "passage"], est=55)


@family(fill_in=False)
def pa_whole_sentence(rng, difficulty):
    """Whole-sentence options; only one keeps every pronoun agreeing with its noun."""
    plural = rng.random() < 0.5
    side = "plur" if plural else "sing"
    ante = rng.choice(_PA_PLUR if plural else _PA_SING)
    own = rng.random() < 0.62
    tail = rng.choice((_PA_TAILS if own else _PA_TAILS_BE)[side])
    mid = "" if difficulty == "easy" or not own else " " + rng.choice(_PA_BAIT_SHORT["singular" if plural else "plural"])
    def sent(pr):
        return f"{ante}{mid} {tail.replace('___', pr)}."
    right, ds, pool = _poss_opts(plural, ante, own)
    correct = (sent(right), f"Correct. '{right}' agrees with the {'plural' if plural else 'singular'} '{ante}'.")
    stem = rng.choice(["Which version of the sentence conforms to the conventions of Standard English?",
                       "In which choice is every pronoun right?"])
    return build(rng, stem, correct, [(sent(p), w) for p, w in ds], pool=[(sent(p), w) for p, w in pool],
                 subskill="pronoun_antecedent",
                 explanation=(f"The pronoun must match '{ante}' in number. " + ("It shows ownership, so it has no apostrophe." if own else
                                                                               "It also needs a verb, so the contraction is right.")),
                 tags=["conventions", "pronoun-antecedent", "whole-sentence"], est=50)


# =========================================================================== #
# QUANTITATIVE COMMAND OF EVIDENCE (table stimulus; numbers are computed)
# =========================================================================== #
_QE_TOPICS = [
    ("Annual rainfall", "the city", "millimeters", "rose"),
    ("Library visits", "the downtown area", "thousand", "increased"),
    ("Solar installations", "the county", "units", "grew"),
    ("Recycling rate", "the town", "percent", "climbed"),
    ("Average commute", "the metro area", "minutes", "fell"),
    ("Wetland bird species", "the reserve", "species", "increased"),
    ("Ticket sales", "the theater district", "thousand", "rose"),
    ("Coral cover", "the bay", "percent", "declined"),
    ("Bicycle trips", "the river district", "thousand", "rose"),
    ("Water use", "the harbor towns", "million liters", "fell"),
]
# (label, plural label, category names, measure, unit)
_QE_CATS = [
    ("Region", "regions", ["North", "South", "East", "West", "Central"], "share of households with solar panels", "percent"),
    ("Species", "species", ["Oak", "Maple", "Birch", "Pine", "Elm"], "seedling survival rate", "percent"),
    ("Branch", "branches", ["Harbor", "Hillside", "Downtown", "Riverside", "Eastgate"], "monthly visitor count", "thousand"),
    ("Crop", "crops", ["Wheat", "Barley", "Oats", "Rye", "Corn"], "yield per acre", "bushels"),
    ("Team", "teams", ["Falcons", "Otters", "Comets", "Herons", "Badgers"], "points scored", "points"),
    ("Material", "materials", ["Glass", "Paper", "Plastic", "Metal", "Textiles"], "share recycled", "percent"),
]


_QE_SUPPORT = ["Which choice best uses data from the table to support the claim?",
               "Which finding from the table most directly supports the claim?",
               "Which choice supports the claim with accurate data from the table?"]


def _qe_wrong(rng, misread, beside):
    """Three wrong options for a question that asks for support: one or two that say what the claim
    needs but misread the table, and the rest true facts that do not support it. When the right
    answer was the only option that agreed with the claim, nobody needed the table."""
    n = 2 if len(misread) > 1 and rng.random() < 0.65 else 1
    n = max(n, 3 - len(beside))
    ds, seen = [], set()
    for source, want in ((misread, n), (beside, 3 - n)):
        for text, why in rng.sample(source, len(source)):
            if want and text not in seen:
                seen.add(text)
                ds.append((text, why))
                want -= 1
    return ds


def _metric(name):
    """A measure inside a sentence: "the recycling rate", but "water use"."""
    low = name.lower()
    return f"the {low}" if low in ("recycling rate", "average commute") else low


def _poss(name):
    return name + ("'" if name.endswith("s") else "'s")


def _gap_unit(unit):
    """A difference between two percents is in percentage points."""
    return "percentage points" if unit == "percent" else unit


def _qe_table(caption, headers, rows):
    return {"type": "table", "table": {"caption": caption, "headers": headers,
                                       "rows": [[str(c) for c in r] for r in rows]}}


def _qe_mc(rng, prompt, correct, ds, stimulus, explanation, est=80, pool=()):
    return build(rng, prompt, correct, ds, pool=pool, subskill="quantitative_evidence",
                 qtype="data_interpretation", explanation=explanation,
                 tags=["reading", "evidence", "quantitative"], est=est, stimulus=stimulus)


@family(fill_in=False)
def qe_trend(rng, difficulty):
    """A claim that something moved the same way every year, and the figures that show it."""
    metric, place, unit, verb = rng.choice(_QE_TOPICS)
    rising = verb in ("rose", "increased", "grew", "climbed")
    n = {"easy": 4, "medium": 5, "hard": 6}[difficulty]
    y0 = 2016 + rng.randint(0, 3)
    years = [y0 + i for i in range(n)]
    percent = unit == "percent"
    start = rng.randint(10, 35) if percent else rng.randint(*{"easy": (20, 60), "medium": (40, 120), "hard": (120, 400)}[difficulty])
    steps = [rng.choice([2, 3, 4, 5, 6] if percent else [4, 6, 7, 8, 9, 11, 15]) for _ in range(n - 1)]
    if len(set(steps)) == 1:          # equal steps would make "the same amount every year" true
        steps[rng.randrange(n - 1)] += 1
    asc = [start]
    for st in steps:
        asc.append(asc[-1] + st)
    vals = asc if rising else asc[::-1]
    moves = [abs(b - a) for a, b in zip(vals, vals[1:])]
    went, by, first, last = ("rose" if rising else "fell"), _gap_unit(unit), vals[0], vals[-1]
    claim = f"A researcher claims that {_metric(metric)} in {place} {went} in every year from {years[0]} to {years[-1]}."
    said = [lambda a, b: f"The value {went} each year, from {a} {unit} in {years[0]} to {b} in {years[-1]}.",
            lambda a, b: f"Year after year the value {went}: it stood at {a} {unit} in {years[0]} and at {b} in {years[-1]}.",
            lambda a, b: f"From {years[0]} to {years[-1]} the value {went} every year, by {abs(b - a)} {by} in all."]
    k = rng.randrange(3)
    total = abs(last - first)
    ends = [(first, vals[-2]), (vals[1], last), (first, last + (6 if rising else -min(6, last - 1)))]
    misread = [(said[k](a, b), f"The table gives {first} for {years[0]} and {last} for {years[-1]}." if k < 2 else
                f"From {first} to {last} is a change of {total}, not {abs(b - a)}.") for a, b in ends]
    same = round(total / (n - 1))
    misread.append((f"The value {went} by the same amount, {same} {by}, in every one of the years.",
                    f"The changes were not equal: they ranged from {min(moves)} to {max(moves)} {by}."))
    big = moves.index(max(moves)) + 1
    beside = [(f"In {years[-1]} the value was {'higher' if rising else 'lower'} than it had been in {years[0]}.",
               "True, but this compares only the two ends; it does not show what happened in each year between them."),
              (f"The value {went} from {vals[1]} to {vals[2]} {unit} between {years[1]} and {years[2]}.",
               "True, but one year's change does not show that the value moved the same way in every year."),
              (f"The largest one-year change, {max(moves)} {by}, came in {years[big]}.",
               "True, but the size of one change does not show the direction of all of them."),
              (f"In {years[n // 2]} the value stood at {vals[n // 2]} {unit}.",
               "True, but a single figure cannot show a change at all.")]
    if moves.count(max(moves)) > 1:
        beside.pop(2)
    correct = (said[k](first, last), "Correct. Every row moves the same way, and these are the figures of the first and last years.")
    return _qe_mc(rng, f"{claim}\n\n{rng.choice(_QE_SUPPORT)}", correct, _qe_wrong(rng, misread, beside),
                  _qe_table(f"{metric} in {place} ({unit})", ["Year", metric], [[y, v] for y, v in zip(years, vals)]),
                  f"The claim is about every year, so the support must cover them all, and its figures must match the table: {first} in {years[0]} and "
                  f"{last} in {years[-1]}, with each year {'above' if rising else 'below'} the one before.")


@family(fill_in=False)
def qe_category_max(rng, difficulty):
    """A claim about the spread of the values: which two figures show it?"""
    label, plural, cats, measure, unit = rng.choice(_QE_CATS)
    k = {"easy": 3, "medium": 4, "hard": 5}[difficulty]
    names = rng.sample(cats, k)
    while True:
        vals = rng.sample(range(12, 90), k)
        srt = sorted(vals)
        if srt[-1] - srt[0] > 25 and min(b - a for a, b in zip(srt, srt[1:])) <= 8:
            break
    rows = list(zip(names, vals))
    order = sorted(rows, key=lambda r: r[1])
    lo, hi = order[0], order[-1]
    gap, by = hi[1] - lo[1], _gap_unit(unit)
    claim = f"A report claims that the {measure} differed widely from one {label.lower()} to another."
    def spread(a, va, b, vb, d):
        return (f"{a} recorded {va} {unit} and {b} only {vb}, a difference of {d} {by}." if form == 0 else
                f"At {va} {unit}, {a} was {d} {by} ahead of {b}, at {vb}." if form == 1 else
                f"The figure for {a}, {va} {unit}, was {d} {by} above the figure for {b}, {vb}.")
    form = rng.randrange(3)
    mids = order[1:-1]
    m = rng.choice(mids)
    correct = (spread(*hi, *lo, gap), "Correct. These are the highest and the lowest figures in the table, and they are far apart.")
    misread = [(spread(m[0], hi[1], *lo, gap), f"The table gives {hi[1]} {unit} for {hi[0]}, not for {m[0]}."),
               (spread(*hi, m[0], lo[1], gap), f"The table gives {lo[1]} {unit} for {lo[0]}, not for {m[0]}."),
               (spread(lo[0], hi[1], hi[0], lo[1], gap), f"This turns the table around: {hi[0]} had {hi[1]} and {lo[0]} had {lo[1]}.")]
    near = min(zip(order, order[1:]), key=lambda p: p[1][1] - p[0][1])
    d = near[1][1] - near[0][1]
    beside = [(f"{near[1][0]} and {near[0][0]} were close, with {near[1][1]} and {near[0][1]} {unit}.",
               "True, but two figures that are close together do not show a wide difference."),
              (f"{hi[0]} had the highest {measure} of the {plural}, {hi[1]} {unit}.",
               "True, but the highest figure alone does not say how far the others were from it."),
              (f"The {measure} was recorded for {k} {plural}, and {m[0]} came to {m[1]} {unit}.",
               "True, but one figure from the middle says nothing about how widely they differed.")]
    return _qe_mc(rng, f"{claim}\n\n{rng.choice(_QE_SUPPORT)}", correct, _qe_wrong(rng, misread, beside),
                  _qe_table(f"{cap(measure)} by {label.lower()} ({unit})", [label, cap(measure)], rows),
                  f"To show a wide difference, set the highest figure beside the lowest: {hi[0]} at {hi[1]} and {lo[0]} at {lo[1]}, {gap} {by} apart. "
                  "Then check that each name has its own number.")


@family(fill_in=False)
def qe_compare_two(rng, difficulty):
    """Two categories over the same years: did the gap close, or did one overtake the other?"""
    label, plural, cats, measure, unit = rng.choice(_QE_CATS)
    a, b = rng.sample(cats, 2)
    n = {"easy": 3, "medium": 4, "hard": 5}[difficulty]
    y0 = 2017 + rng.randint(0, 3)
    years = [y0 + i for i in range(n)]
    crossed = difficulty != "easy" and rng.random() < 0.5
    av = [rng.randint(30, 50)]
    bv = [av[0] + 4 * (n - 1) + rng.randint(6, 14)]
    for _ in range(n - 1):
        av.append(av[-1] + rng.choice([2, 3, 4]))
        bv.append(bv[-1] - rng.choice([1, 2]) if rng.random() < 0.7 else bv[-1] + 1)
    if crossed:
        bv[-1] = av[-1] - rng.randint(2, 6)
    by = _gap_unit(unit)
    g = [y - x for x, y in zip(av, bv)]
    if not crossed and (min(g) <= 0 or any(q >= p for p, q in zip(g, g[1:]))):
        return qe_compare_two(rng, difficulty)
    if crossed and min(g[:-1]) <= 0:
        return qe_compare_two(rng, difficulty)
    if crossed:
        claim = f"A researcher claims that by {years[-1]} {a} had overtaken {b} in {measure}."
        form = rng.randrange(2)
        def said(x1, y1, x2, y2):
            return (f"{a} trailed {b} in {years[0]}, {x1} to {y1} {unit}, but led in {years[-1]}, {x2} to {y2}." if form == 0 else
                    f"In {years[0]} {b} was ahead, {y1} to {x1} {unit}; in {years[-1]} {a} was, {x2} to {y2}.")
        right = said(av[0], bv[0], av[-1], bv[-1])
        misread = [(said(av[0], bv[0], bv[-2] + 1, av[-2]) if bv[-2] + 1 > av[-2] else said(av[0], bv[0], av[-1], bv[-1] - 5),
                    f"The figures for {years[-1]} are {av[-1]} for {a} and {bv[-1]} for {b}."),
                   (said(av[1], bv[1], av[-1], bv[-1]), f"The figures for {years[0]} are {av[0]} for {a} and {bv[0]} for {b}."),
                   (said(av[0], bv[0], av[-1] + 4, bv[-1]), f"The figure for {a} in {years[-1]} is {av[-1]}, not {av[-1] + 4}.")]
        beside = [(f"{a} rose in every year shown, from {av[0]} to {av[-1]} {unit}.",
                   f"True, but a rise by itself does not show that {a} passed {b}."),
                  (f"In {years[0]} {b} was ahead of {a} by {g[0]} {by}.", "True, but this describes only the start, before any overtaking."),
                  (f"In {years[-2]} {b} was still ahead, {bv[-2]} to {av[-2]} {unit}.", f"True, but this shows that {a} had not yet passed {b}.")]
        expl = f"Compare the first row with the last: {av[0]} to {bv[0]} in {years[0]}, and {av[-1]} to {bv[-1]} in {years[-1]}. The support needs both, with the right figures."
        ok = "Correct. The two rows show the order reversed, and the figures match the table."
    else:
        claim = f"A researcher claims that the gap between {b} and {a} in {measure} has been closing."
        form = rng.randrange(2)
        def said(p, q):
            return (f"{b} led {a} by {p} {by} in {years[0]} but by only {q} in {years[-1]}." if form == 0 else
                    f"Between {years[0]} and {years[-1]} the gap between {b} and {a} shrank from {p} to {q} {by}.")
        right = said(g[0], g[-1])
        misread = [(said(g[0], max(1, g[-1] - rng.choice([2, 3]))), f"In {years[-1]} the gap was {bv[-1]} − {av[-1]} = {g[-1]} {by}."),
                   (said(g[0] + rng.choice([3, 5]), g[-1]), f"In {years[0]} the gap was {bv[0]} − {av[0]} = {g[0]} {by}."),
                   (said(bv[0], bv[-1]) if bv[-1] < bv[0] else said(g[0] + 7, g[-1] + 2),
                    f"The gap is the difference between the two columns: {g[0]} in {years[0]} and {g[-1]} in {years[-1]}.")]
        beside = [(f"{b} was ahead of {a} in every year shown.", "True, but this shows who led, not whether the lead was getting smaller."),
                  (f"{a} rose from {av[0]} to {av[-1]} {unit} over the period.", f"True, but {b} may have risen just as much; one column cannot show the gap."),
                  (f"In {years[-1]} {b} stood at {bv[-1]} {unit} and {a} at {av[-1]}.", "True, but one year's figures cannot show a change in the gap.")]
        expl = f"The gap is one column minus the other: {bv[0]} − {av[0]} = {g[0]} in {years[0]}, and {bv[-1]} − {av[-1]} = {g[-1]} in {years[-1]}."
        ok = "Correct. The gap was smaller at the end than at the start, and both differences are right."
    misread = [m for m in misread if m[0] != right]
    return _qe_mc(rng, f"{claim}\n\n{rng.choice(_QE_SUPPORT)}", (right, ok), _qe_wrong(rng, misread, beside),
                  _qe_table(f"{cap(measure)} ({unit})", ["Year", a, b], [[y, p, q] for y, p, q in zip(years, av, bv)]), expl)


def _qe_moves(who, a, b, unit, y1, y2):
    """The same change said four ways, so that wording never separates true from false."""
    went, cmp_ = ("rose", "higher") if b > a else ("fell", "lower")
    by = f"{abs(b - a)} {_gap_unit(unit)}"
    return [f"{who} {went} by {by} over the period.",
            f"{who} {went} from {a} to {b} {unit}.",
            f"For {who}, the {y2} figure ({b} {unit}) is {cmp_} than the {y1} figure ({a} {unit}).",
            f"{who} {went} from {a} to {b} {unit} between {y1} and {y2}, a change of {by}."]


@family(fill_in=False)
def qe_undermine(rng, difficulty):
    """Which data point most directly weakens a sweeping claim?

    At least one wrong option goes against the claim too, but misreads the table: with the
    exception as the only option that fell, all questions could be answered without the table.
    """
    label, plural, cats, measure, unit = rng.choice(_QE_CATS)
    k = {"easy": 3, "medium": 4, "hard": 5}[difficulty]
    names = rng.sample(cats, k)
    y1, y2 = 2019 + rng.randint(0, 2), 2022 + rng.randint(0, 2)
    rising = rng.random() < 0.6
    sign = 1 if rising else -1
    # different sizes, so that "only 3, while Oak changed by 12" can be said of two of them
    moves = rng.sample(range(3, 16), k)
    odd = rng.randrange(k)
    # smaller than the others together, so that the average moves the way the claim says
    back = rng.randint(2, min(9, sum(moves) - moves[odd] - 1))
    rows = []
    for i, nm in enumerate(names):
        v1 = rng.randint(20, 70) if rising else rng.randint(30, 80)
        rows.append([nm, v1, v1 + sign * moves[i] if i != odd else v1 - sign * back])
    o = rows[odd]
    claimed, went, against = ("improved", "rose", "fell") if rising else ("declined", "fell", "rose")
    claim = f"A columnist claims that the {measure} {claimed} for every {label.lower()} between {y1} and {y2}."
    correct = (rng.choice(_qe_moves(*o, unit, y1, y2)),
               f"Correct. {o[0]} went from {o[1]} to {o[2]} {unit}, the opposite way, so the {measure} did not "
               f"{'improve' if rising else 'decline'} for every {label.lower()}.")
    others = [r for i, r in enumerate(rows) if i != odd]
    rng.shuffle(others)

    def misread(r):
        truth = f"the table shows that {r[0]} {went} from {r[1]} to {r[2]} {unit}."
        return ([(s, f"This reads the two years backward: {truth}", r[0]) for s in _qe_moves(r[0], r[2], r[1], unit, y1, y2)]
                + [(s, f"This gives {_poss(o[0])} change to {r[0]}: {truth}", r[0])
                   for s in _qe_moves(r[0], o[1], o[2], unit, y1, y2)])

    must = [rng.choice(misread(others[0]))]
    pool = []
    for r in others[1:]:
        agrees = f"True, but {r[0]} moved the way the columnist says. This supports the claim."
        pool += rng.sample(misread(r), 4) + [(s, agrees, r[0]) for s in _qe_moves(*r, unit, y1, y2)]
    small, large = sorted(others[:2], key=lambda r: abs(r[2] - r[1]))
    pool.append((f"{small[0]} {went} by only {abs(small[2] - small[1])} {_gap_unit(unit)}, while {large[0]} {went} by "
                 f"{abs(large[2] - large[1])}.",
                 f"True, but both of them {went}. A smaller change in the same direction does not go against the claim.", "size"))
    s1, s2 = sum(r[1] for r in rows), sum(r[2] for r in rows)
    true_avg = "True, but an average can move one way while one category moves the other; it does not test the word 'every'."
    false_avg = f"The average {went}: the {k} figures add up to {s1} in {y1} and to {s2} in {y2}."
    for moved, cmp_, why in ((went, "higher" if rising else "lower", true_avg), (against, "lower" if rising else "higher", false_avg)):
        pool += [(f"The average for all {k} {plural} {moved}.", why, "average"),
                 (f"The average across all {k} {plural} was {cmp_} in {y2} than it had been in {y1}.", why, "average")]
    prompt = (f"{claim}\n\n" + rng.choice([
        "Which choice uses data from the table to most directly challenge the columnist's claim?",
        "Which finding from the table most effectively undermines the claim?"]))
    return _qe_mc(rng, prompt, correct, must,
                  _qe_table(f"{cap(measure)} ({unit})", [label, str(y1), str(y2)], rows),
                  "A claim about 'every' category is disproved by a single category that moved the other way. "
                  "Check each choice against its row: some of them do not match the table.", pool=pool)


@family(fill_in=False)
def qe_support_point(rng, difficulty):
    """One category leads or lags the rest: which comparison shows it?"""
    label, plural, cats, measure, unit = rng.choice(_QE_CATS)
    k = {"easy": 3, "medium": 4, "hard": 5}[difficulty]
    names = rng.sample(cats, k)
    low_end = rng.random() < 0.5
    while True:
        vals = rng.sample(range(15, 85), k)
        srt = sorted(vals, reverse=not low_end)
        if abs(srt[1] - srt[0]) >= 9 and abs(srt[2] - srt[1]) != abs(srt[1] - srt[0]):
            break
    rows = list(zip(names, vals))
    order = sorted(rows, key=lambda r: r[1], reverse=not low_end)
    t, nxt, third = order[:3]
    by, d = _gap_unit(unit), abs(nxt[1] - t[1])
    side, rank = ("below", "lowest") if low_end else ("above", "highest")
    claim = (f"A writer argues that {t[0]} lagged far behind every other {label.lower()} in {measure}." if low_end else
             f"A writer argues that {t[0]} was far ahead of every other {label.lower()} in {measure}.")
    form = rng.randrange(2)
    def said(who, v, gap, other):
        return (f"{who} recorded {v} {unit}, {gap} {side} {other}, the next-{rank} {label.lower()}." if form == 0 else
                f"The next-{rank} {label.lower()}, {other}, was {gap} {by} away from {who}, which recorded {v} {unit}.")
    right = said(t[0], t[1], d, nxt[0])
    off = d + rng.choice([-4, 5, 6])
    far = order[-1]
    misread = [(said(t[0], t[1], off, nxt[0]), f"The difference between {t[1]} and {nxt[1]} is {d}, not {off}."),
               (said(t[0], nxt[1], abs(third[1] - nxt[1]), third[0]), f"{nxt[1]} is the figure for {nxt[0]}; {t[0]} recorded {t[1]}."),
               (said(t[0], t[1], d, third[0]) if k > 3 or third != far else said(t[0], t[1], off + 2, nxt[0]),
                f"The next-{rank} {label.lower()} is {nxt[0]}, with {nxt[1]} {unit}.")]
    beside = [(f"{nxt[0]} recorded {nxt[1]} {unit} and {third[0]} {third[1]}, a difference of {abs(third[1] - nxt[1])}.",
               f"True, but it says nothing about {t[0]}."),
              (f"The {plural} in the table recorded between {min(vals)} and {max(vals)} {unit}.",
               f"True, but it does not say which {label.lower()} stood at the end, or how far from the next."),
              (f"{far[0]} was {'highest' if low_end else 'lowest'}, with {far[1]} {unit}.", f"True, but the claim is about {t[0]}, at the other end of the table.")]
    correct = (right, f"Correct. {t[0]} is compared with the {label.lower()} nearest to it, and even that one is far away.")
    return _qe_mc(rng, f"{claim}\n\n{rng.choice(_QE_SUPPORT)}", correct, _qe_wrong(rng, misread, beside),
                  _qe_table(f"{cap(measure)} by {label.lower()} ({unit})", [label, cap(measure)], rows),
                  f"To stand apart from every other {label.lower()}, {t[0]} must be far from the nearest one. That is {nxt[0]}: {t[1]} against {nxt[1]}, "
                  f"a difference of {d}.")


# =========================================================================== #
# v2.1 ADDITIONS — VERB TENSE
# =========================================================================== #
# Conditions, demands, facts and results, asked with the same four verbs: (sentence, right form,
# kind). "Was" is not offered beside a contrary-to-fact "were", nor the simple past beside an unreal
# past condition: both are common in edited writing.
_COND = [(*x, k) for k, rows in {
    "unreal": [("If the bridge ___ wider, trucks would not have to go around it.", "were"), ("If {N} ___ here now, we would start the meeting.", "were"),
               ("If the soil ___ less sandy, the farmers would plant beans.", "were"),
               ("I would take the earlier train if it ___ not so crowded.", "were")],
    "real": [("If the bridge ___ closed tomorrow, trucks will use the valley road.", "is"), ("If the sample ___ dry in the morning, the test can begin.", "is"),
             ("If the store ___ out of rye flour, the baker uses barley instead.", "is")],
    "demand": [("The coach demands that every player ___ on time.", "be"), ("It is essential that the sample ___ frozen immediately.", "be"),
               ("The rules require that each entry ___ original.", "be"), ("The board has asked that the museum ___ free on Sundays.", "be")],
    "fact": [("The coach sees that every player ___ on the field now.", "is"), ("The lab knows that the sample ___ frozen at the moment.", "is"),
             ("The sign says that the museum ___ closed today for repairs.", "is")],
    "past": [("If {N} ___ the last deadline, the grant would have been approved.", "had met"),
             ("If the ferry ___ on time, we would have caught the last bus.", "had left"),
             ("If the crew ___ the forecast, the boat would have stayed in the harbor.", "had read")],
    "result": [("Because {N} ___ the last deadline, the grant can be approved today.", "has met"),
               ("Because the ferry ___ already, we need another way to the island.", "has left"),
               ("Because the crew ___ the forecast, the boat will stay in the harbor tonight.", "has read")],
    "open": [("If {N} ___ the next deadline, the grant will be approved.", "meets"), ("If the ferry ___ on time tomorrow, we will catch the last bus.", "leaves"),
             ("If the crew ___ a bad forecast tonight, the boat will stay in the harbor.", "reads")]}.items() for x in rows]


_COND_FORMS = [("were", "is", "be", "will be"), ("had met", "has met", "would have met", "meets"), ("had left", "has left", "would have left", "leaves"),
               ("had read", "has read", "would have read", "reads")]


_COND_RULE = {
    "unreal": "The sentence imagines something that is not so now ('would' shows it), and the verb of such a condition is 'were'.",
    "real": "The condition is a real possibility, and the main clause does not imagine anything, so the 'if' clause takes the simple present.",
    "demand": "After a demand, a request or a rule with 'that', the verb takes its base form: 'be'.",
    "fact": "The 'that' clause states a fact of the present, not a demand, so the verb is 'is'.",
    "past": "The sentence imagines a different past ('would have' shows it), and such a condition takes 'had' and the participle.",
    "result": "The action is complete, and its result matters now, so the verb is in the present perfect.",
    "open": "The condition is a real possibility in the future; after 'if' the simple present stands for the future."}


@family(fill_in=True)
def vt_conditional(rng, difficulty):
    """Real and imagined conditions, facts and demands (if I were, that he be, had met)."""
    kinds = ["unreal", "real", "demand", "fact"] if difficulty == "easy" else list(_COND_RULE)
    kind = rng.choice(kinds)
    frame, right, _ = rng.choice([c for c in _COND if c[2] == kind])
    wrongs = [w for w in next(f for f in _COND_FORMS if right in f) if w != right]
    rule = _COND_RULE[kind]
    text = frame.format(N=rng.choice(NAMES))
    note = {"be": "'be' is the form for a demand or a rule.", "were": "'were' is the form for something imagined.", "is": "'is' states a plain fact."}
    ds = [(w, f"{note.get(w, chr(39) + w + chr(39) + ' does not fit this kind of clause.')} {rule}") for w in wrongs]
    if difficulty != "easy":
        text = rng.choice(["The notes are clear. ", "One line in the letter stands out. ", "Here is the last sentence of the report. "]) + text
    if difficulty == "hard":
        text += " " + rng.choice(["Nobody argued with that.", "The point was made twice.", "There was not much to add."])
    return build(rng, fill(text, conv_stem(rng)), (right, f"Correct. {rule}"), ds, subskill="verb_tense",
                 explanation=rule, tags=["conventions", "verb-tense", "subjunctive"])


# (a point in the future, subject, verb forms, rest)
_FUT_PERF = [
    ("By the year 2050", "the lab", ("publish", "publishes", "published", "published", "publishing"), "its thousandth paper"),
    ("By the time the ferry docks tomorrow", "the storm", ("pass", "passes", "passed", "passed", "passing"), "over the island"),
    ("By next spring", "the volunteers", ("plant", "plants", "planted", "planted", "planting"), "ten thousand trees"),
    ("By the end of next summer's tour", "the choir", ("sing", "sings", "sang", "sung", "singing"), "in twelve cities"),
    ("By noon tomorrow", "the crew", ("repair", "repairs", "repaired", "repaired", "repairing"), "the last section of track"),
    ("By the middle of next week", "the comet", ("fade", "fades", "faded", "faded", "fading"), "from view"),
    ("By the end of next season", "the goalkeeper", ("play", "plays", "played", "played", "playing"), "two hundred matches"),
    ("By the time the exhibit opens next May", "the curators", ("label", "labels", "labeled", "labeled", "labeling"), "every case"),
    ("By midnight tomorrow", "the bakers", ("shape", "shapes", "shaped", "shaped", "shaping"), "three hundred loaves"),
    ("By the end of the next decade", "the town", ("replace", "replaces", "replaced", "replaced", "replacing"), "every wooden bridge"),
    ("Before the next eclipse", "the engineers", ("finish", "finishes", "finished", "finished", "finishing"), "the new telescope"),
    ("By this time next year", "the students", ("learn", "learns", "learned", "learned", "learning"), "to read the old script"),
]


_VT_HABIT = [
    ("Every Friday nowadays", "the baker", ("make", "makes", "made", "made", "making"), "forty loaves of rye"),
    ("These days", "the twins", ("walk", "walks", "walked", "walked", "walking"), "to school along the canal"),
    ("These days", "the archive", ("close", "closes", "closed", "closed", "closing"), "at noon on Saturdays"),
    ("Nowadays", "the lighthouse", ("run", "runs", "ran", "run", "running"), "without a keeper"),
    ("Nowadays", "most farmers in the valley", ("grow", "grows", "grew", "grown", "growing"), "two crops a year"),
    ("These days", "the night bus", ("stop", "stops", "stopped", "stopped", "stopping"), "at the hospital every half hour"),
]


def _perfect_item(rng, difficulty, main):
    """had done / has done / will have done / does: the time that the sentence names decides.

    Each of the three families that call this leads with its own case and takes the others
    as contrasts, so that the form a family is named for is not always its answer."""
    kind = main if rng.random() < (0.32 if main == "by then" else 0.45) else rng.choice([k for k in ("earlier", "perfect", "by then", "present") if k != main])
    row = rng.choice({"earlier": _VT_SEQ, "perfect": _VT_SINCE, "by then": _FUT_PERF, "present": _VT_HABIT}[kind])
    cue, subj, forms, rest = row[:4]
    name = rng.choice(NAMES)
    cue, subj = cue.format(N=name), subj.format(N=name)
    plural = subj == "most farmers in the valley" or subj.endswith("s") and subj not in (name, "the night bus")
    why = {"earlier": f"'{cue}' names a past event, and this action was over before it", "perfect": f"'{cue}' marks a period that reaches the present",
           "by then": f"'{cue}' names a point in the future, and the action will be over by then", "present": f"'{cue}' sets the sentence in the present, and this is a habit"}[kind]
    names = {"earlier": "the past perfect", "perfect": "the present perfect", "by then": "the future perfect", "present": "the simple present"}
    all_forms = _tense_forms(plural, *forms)
    ds = [(all_forms[k], f"{cap(_TENSE_NOTE[k])}. Here {why}.") for k in ("earlier", "perfect", "by then", "present") if k != kind]
    text = f"{cue}, {subj} ___ {rest}."
    if difficulty != "easy":
        text = f"{text} {row[4]}" if kind == "earlier" else rng.choice(["The newsletter keeps count. ", "The town is proud of it. ", "The notice on the door says so. "]) + text
    if difficulty == "hard" and kind != "earlier":
        text += " " + rng.choice(["Few people expected it.", "Nobody seems surprised.", "The details are on the website."])
    return build(rng, fill(text, conv_stem(rng)), (all_forms[kind], f"Correct. {cap(why)}, which calls for {names[kind]}."), ds,
                 subskill="verb_tense",
                 explanation=(f"Place the action in time. {cap(why)}. That is {names[kind]}: '{all_forms[kind]}'."),
                 tags=["conventions", "verb-tense", {"earlier": "past-perfect", "perfect": "present-perfect", "by then": "future-perfect"}[main]], est=50)


@family(fill_in=True, small_space=True)
def vt_future_perfect(rng, difficulty):
    """'By <future time>' + an action complete by then, beside other perfect forms."""
    return _perfect_item(rng, difficulty, "by then")


# (who is quoted, words of telling, subject, base form, past participle, rest) — each row gives three
# sentences. The time named in the sentence leaves one tense: after "In 2015 X announced" and "the
# following year" the future shifts back to "would"; after "X now says" and "next year" it is
# "will"; after "X says" and "last month" the act is past.
_REPORTED = [
    ("the bakery", "open", "opened", "a second shop"), ("the council", "build", "built", "a footbridge over the canal"),
    ("the museum", "move", "moved", "its oldest paintings to the new wing"), ("the ferry company", "add", "added", "a third boat"),
    ("the school", "plant", "planted", "an orchard behind the gym"), ("the choir", "record", "recorded", "an album of sea songs"),
    ("the library", "buy", "bought", "the house next door"), ("the farm", "stop", "stopped", "using plastic crates"),
    ("the town", "restore", "restored", "the old clock"), ("the theater", "replace", "replaced", "every seat in the balcony"),
]


@family(fill_in=True)
def vt_reported(rng, difficulty):
    """Tense in reported speech: would / will / simple past, fixed by the times the sentence names."""
    subj, base, past, rest = rng.choice(_REPORTED)
    name = rng.choice(NAMES)
    kind = rng.choice(["would", "will", "past", "would", "will", "past", "would"])
    if kind == "would":
        text = f"In {rng.choice(['2009', '2012', '2015'])} {name} {rng.choice(['announced', 'promised', 'told a reporter'])} that {subj} ___ {rest} {rng.choice(['the following year', 'within a few months'])}."
        why = "The telling is in the past, and what was promised still lay ahead at that time, so 'will' becomes 'would'."
    elif kind == "will":
        text = f"{name} now {rng.choice(['says', 'promises', 'believes'])} that {subj} ___ {rest} {rng.choice(['next year', 'next summer'])}."
        why = "The telling is in the present and the event is still to come, so the verb is 'will' and the base form."
    else:
        text = f"{name} {rng.choice(['reports', 'says', 'explains'])} that {subj} ___ {rest} {rng.choice(['last month', 'two years ago'])}."
        why = "The event belongs to a finished time that the sentence names, so the verb is in the simple past."
    forms = {"would": f"would {base}", "will": f"will {base}", "past": past, "perfect": f"has {_VT_PARTICIPLE.get(past, past)}"}
    note = {"would": f"'would {base}' looks ahead from a time in the past.", "will": f"'will {base}' looks ahead from the present.",
            "past": f"'{past}' places the event in a finished time.", "perfect": f"'{forms['perfect']}' links a past event with the present."}
    if difficulty == "hard":
        text = rng.choice(["The article ends on this point. ", "There is one more line in the notes. "]) + text
    if difficulty != "easy":
        text = text + " " + rng.choice(["Nobody questioned it.", "The remark was repeated later.", "The newspaper printed the statement."])
    return build(rng, fill(text, conv_stem(rng)), (forms[kind], f"Correct. {why}"), [(forms[k], f"{note[k]} {why}") for k in forms if k != kind],
                 subskill="verb_tense", explanation=why, tags=["conventions", "verb-tense", "reported-speech"])


# =========================================================================== #
# v2.1 ADDITIONS — PARALLEL STRUCTURE
# =========================================================================== #


@family(fill_in=True)
def par_as_as(rng, difficulty):
    """'as ... as' comparisons need matching forms on both sides."""
    return _par_compare(rng, difficulty, ["as difficult as", "as pleasant as", "as useful as", "as exciting as"], "as-as",
                        ["In the end, ", "To her surprise, ", "For once, "],
                        ["Few would argue otherwise.", "Nobody had expected that.", "The diary says so twice."])


@family(fill_in=True)
def par_infinitive_gerund(rng, difficulty):
    """Lists of -ing forms, infinitives or base verbs: match the form that the first items take."""
    one, two, three = rng.sample(_PAR_SKILLS, 3)
    k = rng.randrange(3)
    names = ["-ing forms", "infinitives with 'to'", "verbs in the base form"]
    text = rng.choice(_PAR_SKILL_FRAMES[k]).format(a=one[k], b=two[k], N=rng.choice(NAMES))
    if difficulty != "easy":
        text = rng.choice(["The leaflet has a photograph of the hall. ", "The schedule is on the door. ", "The center opened in May. "]) + text
    if difficulty == "hard":
        text = text + " " + rng.choice(["The schedule rarely changes.", "Most people enjoy it.", "Everyone is welcome."])
    ds = [(three[j], f"The first two items are {names[k]}, and this is not.") for j in range(3) if j != k]
    ds.append((three[3], f"This names a thing, not an activity, so it does not match '{one[k]}'."))
    return build(rng, fill(text, conv_stem(rng)), (three[k], f"Correct. All three items are {names[k]}."), ds, subskill="parallel_structure",
                 explanation=f"All items of a list share one form. '{cap(one[k])}' and '{two[k]}' are {names[k]}, so the last item is '{three[k]}'.",
                 tags=["conventions", "parallelism", "infinitive-gerund"], est=50)


# (who, the pair of words that makes sense: "either", "not only" or "any", two actions as (base, past, -ing))
_PAR_PAIRS = [
    ("the committee", "either", ("approve the plan", "approved the plan", "approving the plan"), ("reject it", "rejected it", "rejecting it")),
    ("the storm", "not only", ("flood the road", "flooded the road", "flooding the road"), ("topple the old oak", "toppled the old oak", "toppling the old oak")),
    ("the crew", "not only", ("repair the engine", "repaired the engine", "repairing the engine"), ("repaint the hull", "repainted the hull", "repainting the hull")),
    ("the farmers", "either", ("plow the lower field", "plowed the lower field", "plowing the lower field"), ("leave it to rest", "left it to rest", "leaving it to rest")),
    ("the library", "not only", ("extend its hours", "extended its hours", "extending its hours"), ("add a reading room", "added a reading room", "adding a reading room")),
    ("the ranger", "any", ("close the trail", "closed the trail", "closing the trail"), ("post a warning", "posted a warning", "posting a warning")),
    ("the choir", "any", ("record an album", "recorded an album", "recording an album"), ("tour the coast", "toured the coast", "touring the coast")),
    ("the coach", "any", ("change the lineup", "changed the lineup", "changing the lineup"), ("cancel the practice", "canceled the practice", "canceling the practice")),
    ("the owners", "either", ("sell the mill", "sold the mill", "selling the mill"), ("turn it into a school", "turned it into a school", "turning it into a school")),
    ("the museum", "any", ("lower its fee", "lowered its fee", "lowering its fee"), ("stay open on Mondays", "stayed open on Mondays", "staying open on Mondays")),
]


@family(fill_in=True)
def par_correlative_verbs(rng, difficulty):
    """either ... or, not only ... but also, joining verb phrases of one form."""
    who, pair, one, two = rng.choice(_PAR_PAIRS)
    k = rng.randrange(4)               # base, past, -ing, infinitive
    first, link = rng.choice([x for x in (("either", "or"), ("not only", "but also")) if pair in ("any", x[0])])
    a = (*one, f"to {one[0]}")[k]
    forms = [two[0], two[1], two[2], f"to {two[0]}"]
    names = ["a verb in its base form", "a verb in the past tense", "an -ing phrase", "an infinitive with 'to'"]
    text = {0: f"{cap(who)} will {first} {a} {link} ___.", 1: f"Last year {who} {first} {a} {link} ___.",
            2: f"{rng.choice(['The article speaks of', 'The newspaper reported on'])} {who} {first} {a} {link} ___.",
            3: f"{cap(who)} {'were' if who.endswith('s') else 'was'} expected {first} {a} {link} ___."}[k]
    if difficulty != "easy":
        text = rng.choice(["The minutes are short. ", "The newsletter has the story. ", "The first page sums it up. "]) + text
    if difficulty == "hard":
        text = text + " " + rng.choice(["The vote was close.", "Nobody was surprised.", "It was a long summer."])
    return build(rng, fill(text, conv_stem(rng)), (forms[k], f"Correct. '{a}' and '{forms[k]}' have the same form: each is {names[k]}."),
                 [(forms[j], f"This is {names[j]}, but the first half has {names[k]}: '{a}'.") for j in range(4) if j != k], subskill="parallel_structure",
                 explanation=(f"With '{first} ... {link}', the words after each half must have the same form. After '{first}' stands '{a}', so after "
                              f"'{link}' comes '{forms[k]}'."),
                 tags=["conventions", "parallelism", "correlative-verbs"], est=50)


# =========================================================================== #
# v2.1 ADDITIONS — PRONOUN-ANTECEDENT
# =========================================================================== #


# Bodies that act as one unit (vote, announce, approve). "Cast", "crew" and
# "faculty" are left out: their members usually act individually ("their
# bows"), and plural "they" is standard there too.
_PA_COLL = [("The jury", "verdict"), ("The committee", "recommendation"), ("The orchestra", "program"),
            ("The team", "lineup"), ("The council", "budget"), ("The board", "decision"),
            ("The choir", "repertoire")]


_PA_PLURAL = [("The jurors", "verdict"), ("The trustees", "decision"), ("The players", "lineup"),
              ("The musicians", "program"), ("The editors", "policy"), ("The judges", "ruling"),
              ("The directors", "budget"), ("The senators", "proposal")]


@family(fill_in=True)
def pa_collective(rng, difficulty):
    """A collective noun acting as one body takes 'it' and 'its'; a plural noun for the same
    people takes 'they' and 'their'."""
    plural = rng.random() < 0.55
    ante, thing = rng.choice(_PA_PLURAL if plural else _PA_COLL)
    noun = ante.split()[1]
    # each interrupter keeps the group acting as ONE body (the old "whose members rarely agree"
    # invited a plural reading)
    mid = (rng.choice(["after a long debate", "meeting for the third time", "to no one's surprise", "with one exception"]) if plural else
           rng.choice(["voting as a single body", "acting as one group", "speaking with one voice", "deciding as a single body"]))
    if rng.random() < 0.5:
        pred = rng.choice([f"announced ___ {thing} at noon", f"revised ___ {thing} twice", f"defended ___ {thing}"])
        right, ds, pool = _poss_opts(plural, noun)
        text = f"{ante}, {mid}, {pred}." if difficulty != "easy" else f"{ante} {pred}." if plural else f"{ante} as a whole {pred}."
        if difficulty == "hard":
            text = text + " " + rng.choice(["The announcement surprised no one.", "Reporters had waited all day."])
    else:
        # No other singular/plural noun may sit near the blank: "The hall fell silent
        # when ___ announced..." let "it" mean the hall (and "they" the reporters).
        verb, ing = rng.choice([("announced", "announcing"), ("revised", "revising"), ("approved", "approving")])
        right, ds, pool = _subj_opts(plural, noun, verb, verb, ing)
        when = rng.choice(["Shortly before midnight,", "Late that evening,", "At last,"])
        text = f"{ante}, {mid}, met for nine hours. {when} ___ the {thing}."
    correct = (right, f"Correct. '{noun}' is a plural noun, so '{right.split()[0]}' agrees with it." if plural else
               f"Correct. '{ante}' is a collective noun acting as one unit, so '{right.split()[0]}' agrees with it.")
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="pronoun_antecedent",
                 explanation=("A collective noun such as 'jury' or 'board', acting as one body, takes a singular pronoun; a plural noun such as "
                              f"'jurors' or 'trustees' takes a plural one. Here the noun is '{noun}'."),
                 tags=["conventions", "pronoun-antecedent", "collective"])


# "Neither of the" and "either of the" are left out: a plural after them is common in edited
# writing (docs/fact-checks/v320-grammar.md).


_PA_INDEF = [("Just one of the companies", "released ___ annual report"), ("Each of the branches", "updated ___ hours"),
             ("One of the ferries", "changed ___ schedule"), ("Each of the proposals", "was judged on ___ own merits"),
             ("Every one of the clinics", "posted ___ address at the gate"), ("Only one of the bridges", "has had ___ deck replaced"),
             ("Each of the orchards", "sells ___ harvest at the market"), ("One of the museums", "reopened ___ east wing"),
             ("Not one of the libraries", "has changed ___ hours"), ("Each of the ferries", "carries ___ own mechanic"),
             ("One of the bakeries", "doubled ___ staff"), ("Every one of the lighthouses", "still has ___ original lens")]


_PA_INDEF_PLURAL = [("Both of the companies", "released ___ annual reports"),
                    ("Several of the branches", "updated ___ hours"), ("Many of the ferries", "changed ___ schedules"),
                    ("A few of the clinics", "posted ___ addresses at the gate"),
                    ("Both of the bridges", "have had ___ decks replaced"),
                    ("Several of the orchards", "sell ___ harvests at the market"),
                    ("Many of the museums", "reopened ___ east wings"), ("Both of the choirs", "have chosen ___ programs")]


# the same antecedents where a contraction is right: {plural?: [(antecedent, rest)]}
_PA_INDEF_BE = {
    False: [("One of the ferries", "stays in port because ___ low on fuel"), ("Each of the rooms", "is locked when ___ empty"),
            ("Only one of the bridges", "is closed, since ___ being repainted"), ("Every one of the ovens", "is cleaned when ___ cool"),
            ("One of the bakeries", "has moved because ___ too large for the old shop"), ("Each of the paintings", "is insured while ___ on loan")],
    True: [("Both of the bridges", "are closed because ___ being repainted"), ("Several of the rooms", "are locked when ___ empty"),
           ("Many of the ferries", "stay in port because ___ low on fuel"), ("A few of the lamps", "flicker when ___ cold"),
           ("Both of the bakeries", "have moved because ___ too large for their old shops"), ("Several of the paintings", "are insured while ___ on loan")]}


@family(fill_in=True)
def pa_indefinite(rng, difficulty):
    """Indefinite pronouns (each, one of, every one of) are singular antecedents."""
    leads = ["According to the newsletter, ", "As of this month, ", "To the surprise of many, "]
    if rng.random() < 0.3:              # the clause needs a subject and a verb, so a contraction is right
        plural = rng.random() < 0.5
        ante, frame = rng.choice(_PA_INDEF_BE[plural])
        head = "A few" if ante.startswith("A few") else ante.split(" of ")[0]
        text = f"{ante} {frame}."
        if difficulty != "easy":
            text = rng.choice(leads) + low(text)
        if difficulty == "hard":
            text += " " + rng.choice(["The decision drew little notice.", "Nobody noticed at first.", "The sign on the door says so."])
        right, ds, pool = _poss_opts(plural, head, False)
        num = "plural" if plural else "singular"
        return build(rng, fill(text, conv_stem(rng)),
                     (right, f"Correct. '{head}' is {num}, and the clause needs a subject and a verb: '{right}'."), ds, pool=pool,
                     subskill="pronoun_antecedent",
                     explanation=(f"'{head}' is {num}, whatever noun follows 'of'. Read the clause with '{'they are' if plural else 'it is'}' in "
                                  f"the blank: it works, so '{right}' is right."),
                     tags=["conventions", "pronoun-antecedent", "indefinite"])
    if rng.random() < 0.52:
        # the contrast case, so that "its" is not right every time: both, several, many, a few are plural
        ante, pred = rng.choice(_PA_INDEF_PLURAL)
        head = "A few" if ante.startswith("A few") else ante.split()[0]
        text = f"{ante} {pred}."
        if difficulty != "easy":
            text = rng.choice(leads) + low(text)
        right, ds, pool = _poss_opts(True, head)
        return build(rng, fill(text, conv_stem(rng)),
                     (right, f"Correct. '{head}' is plural, so the pronoun is 'their'."), ds, pool=pool,
                     subskill="pronoun_antecedent",
                     explanation=("'Each', 'one' and 'every one' are singular; 'both', 'several', 'many' and 'a few' "
                                  "are plural, whatever noun follows 'of'."),
                     tags=["conventions", "pronoun-antecedent", "indefinite"])
    ante, pred = rng.choice(_PA_INDEF)
    head = ante.split(" of ")[0]
    plural_noun = ante.split()[-1]
    pred = pred + (rng.choice(["", ", as the newsletter reports", ", to nobody's surprise"]) if difficulty != "hard" else "")
    right, ds, pool = _poss_opts(False, head)
    correct = (right, f"Correct. '{head}' is singular, so the pronoun is 'its'; the plural '{plural_noun}' "
                      "is the object of 'of', not the antecedent.")
    ds = [("their", f"'their' agrees with '{plural_noun}', but the antecedent is the singular '{head}'.")] + ds[1:]
    text = f"{ante} {pred}."
    if difficulty == "medium":
        text = rng.choice(leads) + low(text)
    elif difficulty == "hard":
        text = f"{ante}, {rng.choice(['as the newsletter reports', 'to nobody\'s surprise', 'at least for now'])}, {pred}. " + \
            rng.choice(["The decision drew little notice.", "Nobody noticed at first.", "The change was overdue."])
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="pronoun_antecedent",
                 explanation=f"'{head}' is singular, whatever plural noun follows 'of'.",
                 tags=["conventions", "pronoun-antecedent", "indefinite"])


# (first sentence, a sentence with a nearer noun of the other number, sentence with the
#  blank, "poss" or the verb forms, plural?, noun meant)
_PA_DISTANT = [
    ("The lighthouse was built in 1874.", "Ships bound for the harbor steered by the light for a century.",
     "Today ___ lamp switches on by itself at dusk", "poss", False, "lighthouse"),
    ("The three founders still meet every Friday.", "The company they started has grown to four hundred employees.",
     "For thirty years ___ the same corner table at the diner", ("has kept", "have kept", "keeping"), True, "founders"),
    ("The theater closed for repairs last spring.", "Three rival stages in town stayed open.",
     "By the reopening ___ seats had all been rebuilt", "poss", False, "theater"),
    ("The divers mapped the sunken ferry over two summers.", "The wreck lies in forty feet of murky water.",
     "By the second August ___ every deck", ("had photographed", "had photographed", "having photographed"), True, "divers"),
    ("The weather station has operated since 1952.", "Farmers in the valley check the readings before planting.",
     "Every morning ___ roof sensors are inspected at six", "poss", False, "station"),
    ("The twin lighthouses guard the northern channel.", "The water between them is deep enough for tankers.",
     "On foggy nights ___ horns sound every thirty seconds", "poss", True, "lighthouses"),
    ("The bakery's starter is more than forty years old.", "Customers line up before the doors open.",
     "Every morning ___ with rye flour before dawn", ("is mixed", "are mixed", "being mixed"), False, "starter"),
    ("The volunteers arrived before sunrise.", "The beach was littered with debris from the storm.",
     "Within an hour ___ the entire shoreline", ("had cleared", "had cleared", "having cleared"), True, "volunteers"),
    ("The two old bridges were repainted in the fall.", "The river was low enough to wade across.",
     "Since then ___ railings have not rusted", "poss", True, "bridges"),
    ("The library opened a second branch in March.", "Eleven villages had asked for one.",
     "By summer ___ twice as many books", ("was lending", "were lending", "lending"), False, "library"),
]


_PA_DISTANT.extend([
    ("The old mill beside the falls was sold in 1998.", "Two brothers had run it for forty years.",
     "By the next summer ___ a small theater", ("had become", "had become", "becoming"), False, "mill"),
    ("The new ferry entered service in May.", "The two older boats were sold.",
     "By August ___ the lake a thousand times", ("had crossed", "had crossed", "having crossed"), False, "ferry"),
    ("The stone pier was built in 1902.", "Storms had carried away two wooden ones.",
     "By the time of the last survey ___ a dozen hurricanes", ("had survived", "had survived", "having survived"), False, "pier"),
    ("The youngest violinists sat near the door.", "The hall was cold, and the concert ran late.",
     "By ten o'clock ___ asleep", ("was", "were", "being"), True, "violinists"),
    ("The beekeepers sell honey at the Saturday market.", "The square is crowded by nine.",
     "By noon ___ every jar", ("has sold", "have sold", "having sold"), True, "beekeepers"),
    ("The town clock was repaired in June.", "Two clockmakers had given up on it.",
     "Since then ___ hands have moved without a pause", "poss", False, "clock"),
    ("The rowing teams train on the upper lake.", "The boathouse was rebuilt after the fire.",
     "Every evening ___ boats are washed and dried", "poss", True, "teams"),
    ("The comet could be seen for nine nights.", "Crowds gathered on the hills to watch.",
     "On the last night ___ behind the ridge", ("sank", "sank", "sinking"), False, "comet"),
])


@family(fill_in=True, small_space=True)
def pa_distant(rng, difficulty):
    """The antecedent is two sentences back, with a closer noun of the other number as bait."""
    s1, s2, s3, what, plural, ante = rng.choice(_PA_DISTANT)
    num = "plural" if plural else "singular"
    right, ds, pool = _poss_opts(plural, ante) if what == "poss" else _subj_opts(plural, ante, *what)
    wrong = ds[0][0].split()[0]
    rest = ds[1:]; ds = [(ds[0][0], f"'{wrong}' agrees with a nearer noun, but the pronoun refers to '{ante}', which is {num}.")] + rest
    correct = (right, f"Correct. The pronoun refers to '{ante}' in the first sentence, which is {num}.")
    text = f"{s1} {s2} {s3}." if difficulty != "easy" else f"{s1} {s3}."
    if difficulty == "easy":
        ds = [(ds[0][0], f"'{wrong}' does not agree with '{ante}', which is {num}.")] + rest
    if difficulty == "hard":
        text = text + " " + rng.choice(["Visitors rarely notice.", "The local paper ran a story on it.", "Few people know this."])
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="pronoun_antecedent",
                 explanation=("Trace the pronoun back to the noun it really stands for, even when another "
                              "noun sits closer to it."),
                 tags=["conventions", "pronoun-antecedent", "distant"], est=55)


# =========================================================================== #
# v2.1 ADDITIONS — QUANTITATIVE EVIDENCE
# =========================================================================== #
@family(fill_in=False)
def qe_percent_change(rng, difficulty):
    """Percent change computed from two table values."""
    # Counts only: for a measure already in percent, growth "of 10 percent" could
    # mean percentage points, and values like 80 → 120 percent are impossible.
    label, plural, cats, measure, unit = rng.choice([c for c in _QE_CATS if c[4] != "percent"])
    k = {"easy": 3, "medium": 4, "hard": 5}[difficulty]
    names = rng.sample(cats, k)
    y1, y2 = 2018 + rng.randint(0, 2), 2022 + rng.randint(0, 2)
    rows = []
    for nm in names:
        v1 = rng.choice([20, 25, 40, 50, 60, 80])
        pct = rng.choice([10, 20, 25, 50] if difficulty != "hard" else [15, 25, 30, 35, 40, 60, 75])
        rows.append([nm, v1, v1 + (v1 * pct + 50) // 100])
    nm, v1, v2 = rows[rng.randrange(k)]
    diff = v2 - v1
    pct = round(diff / v1 * 100)
    tmpl = rng.choice([
        lambda v: f"{nm} rose from {v1} to {v2} {unit}, an increase of about {v} percent.",
        lambda v: f"From {y1} to {y2}, {nm} climbed from {v1} to {v2} {unit}, up roughly {v} percent.",
        lambda v: f"{_poss(nm)} figure grew by about {v} percent, from {v1} to {v2} {unit}.",
    ])
    slips = {diff: f"{diff} is the change in {unit}; as a part of {v1} it is {pct}%.",
             round(diff / v2 * 100): f"This divides the change by the later figure, {v2}, instead of the starting one.",
             round(v2 / v1 * 100): f"{v2} is about {round(v2 / v1 * 100)}% of {v1}, but the change is only the part above 100%.",
             pct * 2: f"The change is {diff} out of {v1}, which is {pct}%, not twice that.",
             round(pct / 2): f"The change is {diff} out of {v1}, which is {pct}%, not half of that.",
             pct + 10: f"The change is {diff} out of {v1}, which is {pct}%."}
    slips = {v: why for v, why in slips.items() if abs(v - pct) >= 3 and v > 0}
    below, above = sorted(v for v in slips if v < pct), sorted(v for v in slips if v > pct)
    need = rng.randint(max(0, 3 - len(above)), min(3, len(below)))
    ds = [(tmpl(v), slips[v]) for v in rng.sample(below, need) + rng.sample(above, 3 - need)]
    return _qe_mc(rng, f"A journalist wants to describe the growth of {nm} between {y1} and {y2} in {measure}.\n\n" + rng.choice(
                      ["Which choice describes the change accurately with data from the table?",
                       "Which statement does the table support?"]),
                  (tmpl(pct), f"Correct. ({v2} − {v1}) ÷ {v1} is about {pct}%."), ds,
                  _qe_table(f"{cap(measure)} ({unit})", [label, str(y1), str(y2)], rows),
                  f"Percent change = (new − old) ÷ old × 100. Here ({v2} − {v1}) ÷ {v1} × 100 is about {pct}.")


def _qe_steps(y, a, b, unit):
    """The change into year ``y``, from ``a`` to ``b``, said three ways."""
    went, cmp_ = ("rose", "higher") if b > a else ("fell", "lower")
    return [f"From {y - 1} to {y} the value {went} by {abs(b - a)} {_gap_unit(unit)}.",
            f"In {y} the value {went} to {b} {unit} from {a} {unit} the year before.",
            f"The figure for {y} ({b} {unit}) is {cmp_} than the figure for {y - 1} ({a} {unit})."]


@family(fill_in=False)
def qe_contradict_year(rng, difficulty):
    """Which year's data contradicts a 'rose every year' claim?

    As in ``qe_undermine``, at least one wrong option also goes against the claim and
    misreads the table.
    """
    metric, place, unit, verb = rng.choice(_QE_TOPICS)
    rising = verb in ("rose", "increased", "grew", "climbed")
    n = {"easy": 4, "medium": 5, "hard": 6}[difficulty]
    y0 = 2016 + rng.randint(0, 3)
    years = [y0 + i for i in range(n)]
    while True:
        start = rng.randint(40, 120) if unit != "percent" else rng.randint(12, 35)
        vals = [start]
        for _ in range(n - 1):
            vals.append(vals[-1] + (rng.choice([4, 6, 8, 10]) if unit != "percent" else rng.choice([2, 3, 4, 5])))
        if not rising:
            vals = vals[::-1]
        dip = rng.randrange(1, n)  # index of the year that reverses
        rev = rng.choice([2, 3, 5])
        vals[dip] = vals[dip - 1] - rev if rising else vals[dip - 1] + rev
        # restore monotone after the dip relative to the dip value
        for j in range(dip + 1, n):
            vals[j] = max(vals[j], vals[j - 1] + 2) if rising else min(vals[j], vals[j - 1] - 2)
        others = [i for i in range(1, n) if i != dip]
        size = {i: abs(vals[i] - vals[i - 1]) for i in others}
        # the whole period agrees with the claim, and two of the other years differ in size
        if (vals[-1] > vals[0]) == rising and vals[-1] != vals[0] and len(set(size.values())) > 1:
            break
    rows = [[y, v] for y, v in zip(years, vals)]
    went, against = ("rose", "fell") if rising else ("fell", "rose")
    claim = f"A report claims that {_metric(metric)} in {place} {went} every single year from {years[0]} to {years[-1]}."
    correct = (rng.choice(_qe_steps(years[dip], vals[dip - 1], vals[dip], unit)),
               f"Correct. {years[dip]} breaks the pattern: the value {against} that year, from {vals[dip - 1]} to {vals[dip]} {unit}.")
    rng.shuffle(others)

    def misread(i):
        truth = f"the table shows that the value {went} from {vals[i - 1]} in {years[i - 1]} to {vals[i]} in {years[i]}."
        return ([(s, f"This reads the two years backward: {truth}", i) for s in _qe_steps(years[i], vals[i], vals[i - 1], unit)]
                + [(s, f"This is the change of {years[dip]}, not of {years[i]}: {truth}", i)
                   for s in _qe_steps(years[i], vals[dip - 1], vals[dip], unit)])

    must = [rng.choice(misread(others[0]))]
    pool = []
    for i in others[1:]:
        pool += rng.sample(misread(i), 3) + [(s, f"True, but the value {went} in {years[i]}, as the report says.", i)
                                             for s in _qe_steps(years[i], vals[i - 1], vals[i], unit)]
    small, large = min(others, key=size.get), max(others, key=size.get)
    pool += [(f"The value {went} by only {size[small]} {_gap_unit(unit)} in {years[small]}, compared with {size[large]} in {years[large]}.",
              f"True, but the value {went} in both years. A smaller change in the same direction does not contradict the report.", "size"),
             (f"Over the whole period the value {went} from {vals[0]} to {vals[-1]} {unit}.",
              "True, but the overall change agrees with the report; only a single year's reversal contradicts 'every year'.", "whole"),
             (f"Over the whole period the value {against} from {vals[-1]} to {vals[0]} {unit}.",
              f"This reads the table backward: the value was {vals[0]} in {years[0]} and {vals[-1]} in {years[-1]}.", "whole")]
    prompt = (f"{claim}\n\n" + rng.choice(["Which choice uses data from the table to identify the year that contradicts the report?",
                                           "Which finding from the table most directly contradicts the claim?"]))
    return _qe_mc(rng, prompt, correct, must,
                  _qe_table(f"{metric} in {place} ({unit})", ["Year", metric], rows),
                  "A claim about 'every year' is refuted by any single year that moves the other way. Check each choice "
                  "against its two rows: some of them do not match the table.", pool=pool)


@family(fill_in=False)
def qe_two_groups(rng, difficulty):
    """Two groups measured in two years; compare their changes, not their final figures."""
    label, plural, cats, measure, unit = rng.choice(_QE_CATS)
    a, b = rng.sample(cats, 2)
    y1, y2 = 2017 + rng.randint(0, 2), 2022 + rng.randint(0, 2)
    while True:
        a1, b1 = rng.randint(20, 50), rng.randint(20, 60)
        da, db = rng.choice([8, 9, 10, 12, 14]), rng.choice([1, 2, 3, 4, -2, -4] if difficulty != "easy" else [1, 2, 3])
        a2, b2 = a1 + da, b1 + db
        if len({a1, a2, b1, b2}) == 4:
            break
    by = _gap_unit(unit)
    claim = f"A researcher argues that {a} improved far more than {b} in {measure} between {y1} and {y2}."
    form = rng.randrange(2)
    def move(d):
        return f"{'rose' if d > 0 else 'fell'} by {abs(d)}"
    def said(p, q):
        return (f"{a} {move(p)} {by} while {b} {move(q)}." if form == 0 else f"From {y1} to {y2}, {a} {move(p)} {by} and {b} {move(q)}.")
    misread = [(said(da + rng.choice([3, 4, 5]), db), f"{a} went from {a1} to {a2}, a change of {da}."),
               (said(da, -db), f"{b} went from {b1} to {b2}: the figure {move(db)}."),
               (said(max(a2 - b2, 6) if a2 - b2 != da else da + 6, db), f"The change in {a} is {a2} − {a1} = {da}; compare each group with itself, not with the other."),
               (said(da, 5 if db != 5 else 6), f"{b} went from {b1} to {b2}: the figure {move(db)}.")]
    right = said(da, db)
    misread = [m for m in misread if m[0] != right]
    top, under = ((a, a2), (b, b2)) if a2 > b2 else ((b, b2), (a, a2))
    beside = [(f"In {y2}, {top[0]} recorded {top[1]} {unit} and {under[0]} {under[1]}.", "True, but figures from one year cannot show how much either one changed."),
              (f"{a} went from {a1} {unit} in {y1} to {a2} in {y2}.", f"True, but without {b} there is nothing to compare the change with."),
              (f"In {y1} the two were {abs(a1 - b1)} {by} apart.", "True, but this is the distance at the start, not the change in either one.")]
    if abs(a1 - b1) == 1:
        beside.pop()
    correct = (right, "Correct. Each change comes from that group's own two figures, and the first is much larger.")
    return _qe_mc(rng, f"{claim}\n\n{rng.choice(_QE_SUPPORT)}", correct, _qe_wrong(rng, misread, beside),
                  _qe_table(f"{cap(measure)} ({unit})", ["Year", a, b], [[y1, a1, b1], [y2, a2, b2]]),
                  f"Work out each change from its own two figures: {a2} − {a1} = {da} for {a}, and {b1} to {b2} for {b}. Then compare the two changes.")


# =========================================================================== #
# FAMILY TABLE + LEGACY DISPATCHERS
# =========================================================================== #
FAMILIES = {
    "verb_tense": {
        "easy": [vt_time_cue, vt_irregular, vt_present_perfect, vt_passage, vt_sequence,
                 vt_conditional, vt_future_perfect, vt_reported],
        "medium": [vt_time_cue, vt_sequence, vt_irregular, vt_present_perfect, vt_passage, vt_clause_options,
                   vt_conditional, vt_future_perfect, vt_reported],
        "hard": [vt_time_cue, vt_sequence, vt_irregular, vt_present_perfect, vt_passage, vt_clause_options,
                 vt_conditional, vt_future_perfect, vt_reported],
    },
    "parallel_structure": {
        "easy": [par_series, par_verb_series, par_correlative, par_whole_sentence, par_passage,
                 par_infinitive_gerund, par_correlative_verbs],
        "medium": [par_series, par_correlative, par_comparison, par_verb_series, par_passage, par_whole_sentence,
                   par_as_as, par_infinitive_gerund, par_correlative_verbs],
        "hard": [par_series, par_correlative, par_comparison, par_verb_series, par_passage, par_whole_sentence,
                 par_as_as, par_infinitive_gerund, par_correlative_verbs],
    },
    "pronoun_antecedent": {
        "easy": [pa_possessive, pa_subject, pa_passage, pa_ambiguous, pa_whole_sentence,
                 pa_collective, pa_indefinite, pa_distant],
        "medium": [pa_possessive, pa_subject, pa_ambiguous, pa_passage, pa_whole_sentence,
                   pa_collective, pa_indefinite, pa_distant],
        "hard": [pa_possessive, pa_subject, pa_ambiguous, pa_passage, pa_whole_sentence,
                 pa_collective, pa_indefinite, pa_distant],
    },
    "quantitative_evidence": {
        "easy": [qe_trend, qe_category_max, qe_compare_two, qe_support_point, qe_undermine,
                 qe_percent_change, qe_contradict_year, qe_two_groups],
        "medium": [qe_trend, qe_category_max, qe_compare_two, qe_undermine, qe_support_point,
                   qe_percent_change, qe_contradict_year, qe_two_groups],
        "hard": [qe_trend, qe_category_max, qe_compare_two, qe_undermine, qe_support_point,
                 qe_percent_change, qe_contradict_year, qe_two_groups],
    },
}


def gen_verb_tense(rng: random.Random, difficulty: str = "medium"):
    return dispatch(FAMILIES["verb_tense"], rng, difficulty)


def gen_parallelism(rng: random.Random, difficulty: str = "medium"):
    return dispatch(FAMILIES["parallel_structure"], rng, difficulty)


def gen_pronoun_antecedent(rng: random.Random, difficulty: str = "medium"):
    return dispatch(FAMILIES["pronoun_antecedent"], rng, difficulty)


def gen_quantitative_evidence(rng: random.Random, difficulty: str = "medium"):
    return dispatch(FAMILIES["quantitative_evidence"], rng, difficulty)
