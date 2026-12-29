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


# Who does what: for every verb, subjects (any one person can do these things too), things to do
# once, and a habit for the present tense. Each subject fits each ending, and no habit is rarer
# than once a month, so that it goes with "since last spring" ("the museum swims across the
# harbor" and "the farmer records one song every week" came out of looser lists).
_VT_DO = {
    "travel": (["the researchers", "the dancers", "the mayor", "the choir"], ["to Lisbon by train", "to the coast for a conference"], ["to the capital twice a month", "by train most weekends"]),
    "study": (["the students", "the engineers", "the geologists", "the surveyor"], ["the old harbor maps", "the effects of the flood"], ["the tide records each morning", "new photographs of the valley every week"]),
    "present": (["the scientists", "the students", "the mayor", "the committee"], ["the annual report", "a plan for the new park"], ["a short report every Monday", "one new idea at each meeting"]),
    "repair": (["the volunteers", "the scouts", "the crew", "the neighbors"], ["the old footbridge", "the greenhouse roof"], ["a few bicycles every Saturday", "a stretch of the trail each month"]),
    "design": (["the students", "the studio", "the artists", "the printer"], ["the festival posters", "a cover for the magazine"], ["a new poster every month", "the cover of every issue"]),
    "publish": (["the editors", "the historians", "the museum", "the lab"], ["a guide to the city archive", "a survey of the wetlands"], ["a newsletter every month", "new photographs each week"]),
    "explore": (["the hikers", "the geologist", "the club", "the photographers"], ["the sea caves", "the ruins north of town"], ["a new trail every Sunday", "a different valley each month"]),
    "record": (["the rangers", "the biologists", "the volunteers", "the station"], ["every bird call on the trail", "the return of the cranes"], ["the temperature at dawn each day", "the number of nests each week"]),
    "organize": (["the teachers", "the volunteers", "the council", "the library"], ["the harvest festival", "a coat drive"], ["a street cleanup every month", "a concert on the first Friday of each month"]),
    "review": (["the board", "the committee", "the trustees", "the director"], ["the safety plan", "the budget for the new wing"], ["the schedule every Friday", "new applications each month"]),
    "measure": (["the scientists", "the farmers", "the surveyors", "the ranger"], ["the snowpack", "the width of the river"], ["the rainfall every morning", "the river's depth twice a day"]),
    "complete": (["the engineers", "the students", "the council", "the crew"], ["the wetland survey", "the renovation of the lobby"], ["one small project each month", "a safety check every week"]),
    "go": (["the twins", "the volunteers", "the captain", "the neighbors"], ["on a tour of the archive", "to the harvest festival"], ["to the market every Saturday", "for a walk before breakfast"]),
    "run": (["the sisters", "the students", "the volunteers", "the neighbors"], ["a summer workshop", "the food stand at the fair"], ["a repair shop on weekends", "the snack bar on Fridays"]),
    "begin": (["the coach", "the orchestra", "the choir", "the dancers"], ["the season early", "a new project"], ["each practice with a song", "the day with a short meeting"]),
    "write": (["the students", "the historians", "the mayor", "the captain"], ["a history of the mill", "a letter to the editor"], ["one page every night", "a column each week"]),
    "see": (["the hikers", "the children", "the pilot", "the ranger"], ["the comet from the ridge", "the first cranes of the season"], ["the ferry pass every evening", "deer near the barn most mornings"]),
    "take": (["the students", "the chemist", "the nurses", "the clerks"], ["the ferry to the island", "a shorter route home"], ["the early bus every day", "a long walk each evening"]),
    "choose": (["the committee", "the trustees", "the members", "the council"], ["a new director", "a site for the garden"], ["one new book every month", "a different topic each week"]),
    "drive": (["the farmers", "the volunteers", "the nurse", "the coach"], ["the supplies up the mountain", "across the salt flats"], ["to the market every Saturday", "the supplies to the hut each week"]),
    "speak": (["the historians", "the students", "the mayor", "the author"], ["at the opening ceremony", "to the city council"], ["at a local school every month", "on the radio every Friday"]),
    "grow": (["the neighbors", "the chef", "the school", "the sisters"], ["sunflowers along the fence", "two rows of corn"], ["herbs for the kitchen", "vegetables on the roof"]),
    "swim": (["the lifeguards", "the sisters", "the coach", "the scouts"], ["across the harbor", "to the far shore"], ["in the cold lake every morning", "a mile before breakfast"]),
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
    "past": ["Last year", "A decade ago", "Last summer", "In 2009", "Two summers ago"],
    "present": ["These days", "Nowadays"],
    "future": ["Next year", "Next summer", "In the coming weeks", "Later this year"],
    "perfect": ["Since last spring", "Since the new year", "Ever since the flood"],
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
    base, s3, past, pp, ing = forms = rng.choice([v for v in (_VERBS if difficulty == "easy" else _VERBS + _IRREG) if v[0] in _VT_DO])
    subj, plural = _vt_who(rng, base)
    if rng.random() < 0.25:
        subj, plural = rng.choice(NAMES), False
    cue = rng.choice(_VT_TIME[tense])
    tail = rng.choice(_VT_DO[base][2 if tense in ("present", "perfect") else 1])
    right, ds = _tense_options(rng, tense, plural, forms, f"'{cue}' {_VT_WHY[tense]}")
    mid = "" if difficulty != "hard" else " " + rng.choice(["as the newsletter notes,", "according to the minutes,", "to everyone's surprise,"])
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
    ("By noon the volunteers had ___ all forty invitations.", "write"),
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
        pool = [(ing, "An -ing form alone cannot serve as the main verb."), (base, f"'{base}' is the base form; it does not show that the action is past."), (f"has {past}", f"After 'has' the participle '{pp}' would be needed, not '{past}'."),
                (f"been {ing}", "'been' needs a helping verb before it."), (f"had {past}", f"After 'had' the participle '{pp}' would be needed, not '{past}'.")]
        expl = f"There is no helping verb, so the verb must be the simple past form '{past}'."
    else:
        frame, base = rng.choice(_VT_IRREG_FRAMES)
        b, s3, past, pp, ing = forms[base]
        correct = (pp, f"Correct. After 'has' or 'had,' the past participle '{pp}' is required.")
        ds = [(past, f"'{past}' is the simple past; after a helping verb the participle '{pp}' is needed.")]
        pool = [(ing, f"'{ing}' cannot follow 'has' or 'had' without 'been'."), (s3, "A present-tense form cannot follow 'has' or 'had.'"),
                (base, "The base form cannot follow 'has' or 'had.'")]
        # "to choose" is never offered: "The jury has to choose a winner" is good English
        if base == pp:
            pool = pool[:2] + [(f"been {past}", f"After 'been' comes an -ing form or a participle, and '{past}' is neither.")]
        expl = f"'has' and 'had' are followed by the past participle, which for '{base}' is '{pp}'."
    text = frame.format(N=name)
    if difficulty == "hard":
        text = rng.choice(["As the letter says, ", "As the newspaper reported, ",
                           "By every account, "]) + soft_low(text)
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="verb_tense",
                 explanation=expl, tags=["conventions", "verb-tense", "irregular"])


# (words that reach the present, subject, verb forms, rest, a sentence before, one after)
_VT_SINCE = [
    ("Since 2015", "the lab", ("publish", "publishes", "published", "published", "publishing"), "more than forty papers", "The marine station started small.", "Most of them are about seals."),
    ("For the past decade", "the festival", ("attract", "attracts", "attracted", "attracted", "attracting"), "visitors from across the country", "The town has four hundred residents and two hotels.", "Tents fill the lower field."),
    ("Since the renovation", "the library", ("host", "hosts", "hosted", "hosted", "hosting"), "more than sixty lectures", "The reading room was rebuilt in 2018.", "All of them were free."),
    ("Ever since the flood", "the residents", ("keep", "keeps", "kept", "kept", "keeping"), "a wall of sandbags along the river", "The river is calm this spring.", "Nobody wants to be surprised again."),
    ("Since the war", "one family", ("run", "runs", "ran", "run", "running"), "the mill on the hill", "The flour is still ground between two stones.", "The sign above the door has never changed."),
    ("Since the group's first recital", "the singers", ("perform", "performs", "performed", "performed", "performing"), "in more than twenty cities", "The choir began in a church basement.", "The next concert is in Oslo."),
    ("Over the last five years", "the reef", ("recover", "recovers", "recovered", "recovered", "recovering"), "much of its lost coral", "Fishing was banned in the bay.", "The parrotfish are back."),
    ("Since the merger", "the two companies", ("open", "opens", "opened", "opened", "opening"), "offices in four countries", "The deal was signed in 2016.", "The largest is in Toronto."),
    ("Since the trail opened", "hikers", ("report", "reports", "reported", "reported", "reporting"), "nine sightings of the rare orchid", "The north loop is new.", "The rangers keep its location secret."),
    ("In the three years since the fire", "the volunteers", ("plant", "plants", "planted", "planted", "planting"), "nearly ten thousand trees", "The hills were black for a whole winter.", "Most of them are pines."),
    ("Since her retirement", "the judge", ("write", "writes", "wrote", "written", "writing"), "two novels about the sea", "The courtroom was only her first career.", "The second won a prize."),
    ("Since the last census", "the village", ("grow", "grows", "grew", "grown", "growing"), "by almost two hundred people", "Young families are moving in.", "A new classroom is being built."),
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
                 "future": ["weather permitting,", "if all goes well,"], "perfect": ["to many people's surprise,", "as the records show,"]}[tense]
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
# (gerund phrase, base phrase, past phrase, noun phrase), in groups of tasks that one job could
# hold: nobody catalogs fossils, tests software and trains staff in one summer. With each group,
# a sentence that can stand before the list.
_PAR_JOBS = [
    ("The company is opening a second office.", [
        ("managing the budget", "manage the budget", "managed the budget", "budget management"),
        ("writing weekly reports", "write weekly reports", "wrote weekly reports", "weekly reports"),
        ("training new staff", "train new staff", "trained new staff", "staff training"),
        ("scheduling interviews", "schedule interviews", "scheduled interviews", "interview scheduling"),
        ("tracking expenses", "track expenses", "tracked expenses", "expense tracking"),
        ("reviewing applications", "review applications", "reviewed applications", "application review")]),
    ("The book is due at the printer in June.", [
        ("editing the manuscript", "edit the manuscript", "edited the manuscript", "manuscript editing"),
        ("checking the facts", "check the facts", "checked the facts", "fact checking"),
        ("designing the cover", "design the cover", "designed the cover", "cover design"),
        ("writing the captions", "write the captions", "wrote the captions", "the captions"),
        ("choosing the photographs", "choose the photographs", "chose the photographs", "photograph selection")]),
    ("The dig is in its third year.", [
        ("cataloging the fossils", "catalog the fossils", "cataloged the fossils", "fossil cataloging"),
        ("analyzing the data", "analyze the data", "analyzed the data", "data analysis"),
        ("drawing the maps", "draw the maps", "drew the maps", "the maps"),
        ("cleaning the tools", "clean the tools", "cleaned the tools", "tool cleaning"),
        ("labeling the samples", "label the samples", "labeled the samples", "sample labels")]),
    ("The app has ten thousand users.", [
        ("testing the software", "test the software", "tested the software", "software testing"),
        ("answering customers' questions", "answer customers' questions", "answered customers' questions", "customers' questions"),
        ("fixing small bugs", "fix small bugs", "fixed small bugs", "small bugs"),
        ("writing the manual", "write the manual", "wrote the manual", "the manual"),
        ("translating the menus", "translate the menus", "translated the menus", "menu translation")]),
    ("The spring festival is two months away.", [
        ("planning the events", "plan the events", "planned the events", "event planning"),
        ("designing the posters", "design the posters", "designed the posters", "poster design"),
        ("booking the bands", "book the bands", "booked the bands", "band bookings"),
        ("finding volunteers", "find volunteers", "found volunteers", "volunteers"),
        ("ordering the tents", "order the tents", "ordered the tents", "tent orders")]),
    ("The state park has a small staff.", [
        ("mapping the trails", "map the trails", "mapped the trails", "trail mapping"),
        ("clearing fallen trees", "clear fallen trees", "cleared fallen trees", "fallen trees"),
        ("repairing the signs", "repair the signs", "repaired the signs", "sign repair"),
        ("leading school groups", "lead school groups", "led school groups", "school groups"),
        ("counting the visitors", "count the visitors", "counted the visitors", "visitor counts")]),
]


def _par_tasks(rng):
    """(a sentence about the job, three of its tasks in random order)."""
    lead, tasks = rng.choice(_PAR_JOBS)
    return lead, rng.sample(tasks, 3)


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
    lead, (one, two, three) = _par_tasks(rng)
    kind = rng.choice(["ing", "to", "bare"] if difficulty == "easy" else _PAR_FORMS)
    a, b = _par_forms(one)[kind], _par_forms(two)[kind]
    text = rng.choice(_PAR_FRAMES[kind]).format(a=a, b=b, N=rng.choice(NAMES))
    if difficulty == "hard":
        text = f"{lead} {text}"
    correct, ds = _par_options(three, kind, a)
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="parallel_structure",
                 explanation=(f"Items in a series share one form. '{cap(a)}' and '{b}' are {_PAR_PLURAL[kind]}, so the third item is "
                              f"'{correct[0]}'."),
                 tags=["conventions", "parallelism", "series"], est=50)


# "Not only for being clear but also for its humor" and "less interesting than watching the film" pass in
# much edited prose, so the questions that turn on such pairs ask for parallel form by name.
_PAR_STEMS = ["Which choice makes the two parts of the sentence parallel in form?",
              "Which choice completes the sentence so that its two parts are parallel?"]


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
    k = rng.choice([0, 0, 0, 1, 1, 2, 2, 2] + ([] if difficulty == "easy" else [3, 3, 3]))     # the adjective is the shortest option
    text = rng.choice(_PAR_TRAIT_FRAMES[k]).format(a=one[k], t=rng.choice(["play", "essay", "speech", "film"]))
    if difficulty == "hard":
        text = text + " " + rng.choice(["Few disagreed.", "Nobody was surprised."])
    pair = "not only ... but also" if "not only" in text else "both ... and"
    return build(rng, fill(text, rng.choice(_PAR_STEMS)), (two[k], f"Correct. '{one[k]}' and '{two[k]}' have the same form: each is {_PAR_TRAIT_NAMES[k]}."),
                 [(two[j], f"This is {_PAR_TRAIT_NAMES[j]}, but the first half has {_PAR_TRAIT_NAMES[k]}: '{one[k]}'.") for j in range(4) if j != k],
                 subskill="parallel_structure",
                 explanation=(f"With '{pair}', the words after each half must have the same form. The first half has {_PAR_TRAIT_NAMES[k]}, "
                              f"'{one[k]}', so the second half needs one too: '{two[k]}'."),
                 tags=["conventions", "parallelism", "correlative"], est=50)


# (-ing phrase, infinitive, noun, clause) for two things that someone might well compare: a novel and its
# film, two days of a trip, two crafts, two jobs at the same school play. Neither verb fits the other
# noun: "It was harder to learn the guitar than the piano" is good English, so the noun would be right.
_PAR_COMP = [
    (("reading the novel", "to read the novel", "the novel", "when they read the novel"),
     ("watching the film", "to watch the film", "the film", "when they watched the film")),
    (("climbing the ridge", "to climb the ridge", "the ridge", "when they climbed the ridge"),
     ("paddling the river", "to paddle the river", "the river", "when they paddled the river")),
    (("knitting the sweater", "to knit the sweater", "the sweater", "when they knitted the sweater"),
     ("carving the spoon", "to carve the spoon", "the spoon", "when they carved the spoon")),
    (("writing the script", "to write the script", "the script", "when they wrote the script"),
     ("building the set", "to build the set", "the set", "when they built the set")),
    (("planting the orchard", "to plant the orchard", "the orchard", "when they planted the orchard"),
     ("building the fence", "to build the fence", "the fence", "when they built the fence")),
    (("solving the riddle", "to solve the riddle", "the riddle", "when they solved the riddle"),
     ("building the tower", "to build the tower", "the tower", "when they built the tower")),
    (("writing the poem", "to write the poem", "the poem", "when they wrote the poem"),
     ("drawing the portrait", "to draw the portrait", "the portrait", "when they drew the portrait")),
    (("memorizing the speech", "to memorize the speech", "the speech", "when they memorized the speech"),
     ("sewing the costume", "to sew the costume", "the costume", "when they sewed the costume")),
    (("exploring the cave", "to explore the cave", "the cave", "when they explored the cave"),
     ("riding the ferry", "to ride the ferry", "the ferry", "when they rode the ferry")),
]


_PAR_COMP_KINDS = ["an -ing phrase", "an infinitive with 'to'", "a plain noun phrase"]


def _par_compare(rng, difficulty, adjs, tag, lead_ins, closers):
    """Both sides of a comparison in the same form: -ing phrase, infinitive or noun."""
    one, two = rng.choice(_PAR_COMP)
    if rng.random() < 0.5:
        one, two = two, one
    k = rng.choices((0, 1, 2), weights=(7, 7, 6))[0]      # the noun is the shortest option
    if k == 2:                  # what can be said of a spoon and a ferry as well as of a novel ("less tiring than the spoon" cannot)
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
    return build(rng, fill(text, rng.choice(_PAR_STEMS)), (two[k], f"Correct. '{cap(one[k])}' and '{two[k]}' have the same form: each is {_PAR_COMP_KINDS[k]}."), ds,
                 subskill="parallel_structure",
                 explanation=(f"The two things compared must have the same form. One side is {_PAR_COMP_KINDS[k]}, '{one[k]}', so the other must be "
                              f"one too: '{two[k]}'."),
                 tags=["conventions", "parallelism", tag], est=50)


@family(fill_in=True)
def par_comparison(rng, difficulty):
    """Compared items must share a form ('Reading X is better than watching Y')."""
    return _par_compare(rng, difficulty, ["harder than", "easier than", "more interesting than", "less tiring than"], "comparison",
                        ["In the end, ", "For most of the group, ", "As it turned out, "],
                        ["Nobody had expected that.", "The difference was striking."])


# (who, two verb phrases, the third as (past, plain present, -ing, base), the noun alone, when they do it nowadays)
_PAR_VERB_SERIES = [
    ("The volunteers", ("cleared the trail", "clear the trail", "clearing the trail"), ("repaired the footbridge", "repair the footbridge", "repairing the footbridge"),
     ("painted the signs", "paint the signs", "painting the signs"), "the signs", "Every spring"),
    ("The crew members", ("secured the sails", "secure the sails", "securing the sails"), ("checked the radio", "check the radio", "checking the radio"),
     ("closed the hatches", "close the hatches", "closing the hatches"), "the hatches", "Before each storm"),
    ("The bakers", ("fed the starter", "feed the starter", "feeding the starter"), ("mixed the dough", "mix the dough", "mixing the dough"),
     ("lit the ovens", "light the ovens", "lighting the ovens"), "the ovens", "Every morning"),
    ("The students", ("mapped the site", "map the site", "mapping the site"), ("photographed each layer", "photograph each layer", "photographing each layer"),
     ("labeled every find", "label every find", "labeling every find"), "every find", "On every dig"),
    ("The musicians", ("played two sets", "play two sets", "playing two sets"), ("signed posters", "sign posters", "signing posters"),
     ("packed the van", "pack the van", "packing the van"), "the van", "On most weekends"),
    ("The farmers", ("plowed the lower field", "plow the lower field", "plowing the lower field"), ("planted barley", "plant barley", "planting barley"),
     ("mended the fences", "mend the fences", "mending the fences"), "the fences", "Every spring"),
    ("The librarians", ("dried the prints", "dry the prints", "drying the prints"), ("rebuilt the shelves", "rebuild the shelves", "rebuilding the shelves"),
     ("scanned the letters", "scan the letters", "scanning the letters"), "the letters", "After every flood"),
    ("The rangers", ("unlocked the gates", "unlock the gates", "unlocking the gates"), ("checked the trail cameras", "check the trail cameras", "checking the trail cameras"),
     ("logged the night's temperatures", "log the night's temperatures", "logging the night's temperatures"), "the night's temperatures", "Every morning"),
    ("The lifeguards", ("repainted the towers", "repaint the towers", "repainting the towers"), ("tied new ropes", "tie new ropes", "tying new ropes"),
     ("tested the rescue boats", "test the rescue boats", "testing the rescue boats"), "the rescue boats", "Every spring"),
    ("The curators", ("unlocked the archive", "unlock the archive", "unlocking the archive"), ("cleaned the glass cases", "clean the glass cases", "cleaning the glass cases"),
     ("turned the fragile pages", "turn the fragile pages", "turning the fragile pages"), "the fragile pages", "Every morning"),
]


@family(fill_in=True)
def par_verb_series(rng, difficulty):
    """Verbs in a series keep the same tense and form: past, present or -ing."""
    who, one, two, three, noun, often = rng.choice(_PAR_VERB_SERIES)
    k = rng.randrange(3)
    text = {0: f"{rng.choice(['Last week', 'Before the holiday', 'On the first day'])} {low(who)} {one[0]}, {two[0]}, and ___.",
            1: f"{rng.choice([often, often, 'As a rule'])} {low(who)} {one[1]}, {two[1]}, and ___.",
            2: f"{who} spent the {rng.choice(['day', 'weekend', 'morning'])} {one[2]}, {two[2]}, and ___."}[k]
    kinds = ["verbs in the past tense", "verbs in the present tense", "-ing phrases"]
    pool = [(three[j], f"The first two items are {kinds[k]}, and this is not.") for j in range(3) if j != k]
    pool += [(f"to {three[1]}", f"The first two items are {kinds[k]}, and an infinitive does not match them."),
             (noun, "The third item has no verb, so it does not match the first two.")]
    if difficulty == "hard":
        text = text + " " + rng.choice(["It is hard work.", "The work is harder than it looks."])
    return build(rng, fill(text, conv_stem(rng)), (three[k], f"Correct. All three items are {kinds[k]}."), pool[:2] if difficulty != "easy" else [pool[0]], pool=pool,
                 subskill="parallel_structure",
                 explanation=f"The items of a series share one form. The first two are {kinds[k]}, '{one[k]}' and '{two[k]}', so the third is '{three[k]}'.",
                 tags=["conventions", "parallelism", "verb-series"], est=50)


@family(fill_in=False)
def par_whole_sentence(rng, difficulty):
    """Whole-sentence options: only one keeps the series parallel."""
    one, two, three = (_par_forms(x) | {"noun": x[3]} for x in _par_tasks(rng)[1])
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
    ["The camp lets children {a}, {b}, and ___.", "All summer long, members can {a}, {b}, and ___.", "On weekends the residents {a}, {b}, and ___."],
]


# =========================================================================== #
# PRONOUN-ANTECEDENT AGREEMENT
# =========================================================================== #
# Organizations and places, not groups of people ("the team", "the orchestra"): American
# writing often follows those with "their", so they appear only where the sentence says that
# the group acts as one (pa_collective).
_PA_SING = ["The company", "The library", "The bakery", "The school", "The city",
            "The foundation", "The museum", "The agency", "The university", "The theater",
            "The clinic", "The hospital"]
_PA_PLUR = ["The scientists", "The engineers", "The volunteers", "The students", "The historians", "The divers",
            "The teachers", "The artists", "The farmers", "The designers", "The residents", "The photographers"]


# What each of them could do: "the city opened its doors an hour early" is not one of the things.
_PA_TAILS = {"sing": [("released ___ annual report on time", ["company", "foundation", "agency", "hospital", "university"]),
                      ("celebrated ___ fiftieth birthday in May", ["library", "school", "museum", "theater", "bakery", "clinic"]),
                      ("updated ___ website", ["company", "library", "agency", "museum", "hospital", "city"]),
                      ("defended ___ decision", ["city", "foundation", "agency", "school", "company", "university"]),
                      ("expanded ___ summer program", ["library", "school", "museum", "university", "theater"]),
                      ("opened ___ doors an hour early", ["library", "museum", "theater", "clinic", "bakery"])],
             "plur": [("celebrated ___ hard-won victory", ["volunteers", "students", "teachers", "farmers", "residents"]),
                      ("published ___ findings in May", ["scientists", "engineers", "historians", "divers"]),
                      ("defended ___ decision", ["engineers", "teachers", "designers", "residents", "farmers"]),
                      ("changed ___ plans at the last minute", ["scientists", "volunteers", "divers", "artists", "photographers", "students"]),
                      ("shared ___ notes with the visitors", ["scientists", "historians", "divers", "photographers", "artists"]),
                      ("packed ___ bags before dawn", ["scientists", "volunteers", "divers", "students", "photographers", "historians"])]}


# Clauses that need a subject and a verb: "it's" for one building, "they're" for several people. "It" cannot be tired
# or proud, and "they" cannot be too small for the crowds when only one building is named.
_PA_TAILS_BE = {"sing": [("is closed this week because ___ being repainted", ["library", "bakery", "museum", "theater", "clinic"]),
                         ("will move in May because ___ too small for the crowds", ["library", "bakery", "museum", "theater", "clinic"]),
                         ("is hard to find because ___ behind the old mill", ["library", "bakery", "museum", "theater", "clinic"])],
                "plur": [("asked for help because ___ new to the area", ["volunteers", "students", "teachers", "farmers", "photographers"]),
                         ("went home early because ___ tired of waiting", ["volunteers", "students", "residents", "photographers", "divers"]),
                         ("speak to every class because ___ proud of the project", ["scientists", "engineers", "volunteers", "divers", "designers"])]}
_PA_BAIT_SHORT = {"plural": ["between the two rivers", "near the twin bridges", "beside the railroad tracks"],
                  "singular": ["from the island", "from the coast", "in the northern valley"]}
_PA_BAIT_LONG = {"plural": ["after several weeks of delays", "after two false starts",
                            "despite objections from two neighboring towns"],
                 # used after PLURAL antecedents (often people): no "which"/"it" clauses,
                 # which would need a singular thing to attach to ("The members, which...")
                 "singular": ["after a long meeting with the director",
                              "despite a short delay",
                              "with the help of a single veteran guide"]}


def _who_did(rng, plural, own):
    """(antecedent, the rest of the sentence with the blank) for one of the rows above."""
    tail, who = rng.choice((_PA_TAILS if own else _PA_TAILS_BE)["plur" if plural else "sing"])
    return f"The {rng.choice(who)}", tail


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
    own = rng.random() < 0.62
    ante, tail = _who_did(rng, plural, own)
    mid = ""
    if own and difficulty != "easy":
        bait = "singular" if plural else "plural"
        mid = " " + rng.choice(_PA_BAIT_SHORT[bait]) if difficulty == "medium" else ", " + rng.choice(_PA_BAIT_LONG[bait]) + ","
    right, ds, pool = _poss_opts(plural, ante, own)
    num = "plural" if plural else "singular"
    correct = (right, f"Correct. '{ante}' is {num}, " + (f"and what follows belongs to {'them' if plural else 'it'}: '{right}'." if own else
                                                         f"and the clause needs a subject and a verb: '{right}'."))
    text = f"{ante}{mid} {tail}."
    if difficulty != "easy" and not own:
        text = rng.choice(["The newsletter explains it. ", "The reason is simple. "]) + text
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="pronoun_antecedent",
                 explanation=(f"The pronoun stands for '{low(ante)}', which is {num}. " +
                              (f"It shows ownership here, so it has no apostrophe: '{right}'." if own else
                               f"Read the clause with '{'they are' if plural else 'it is'}' in the blank: it works, so '{right}' is right.")),
                 tags=["conventions", "pronoun-antecedent"])


# (opening clause, verb after the pronoun, its -ing form, rest of the sentence, a sentence before it (hard)
#  whose nouns are plural, and the same for a plural antecedent with a singular noun)
_PA_SUBJ_FRAMES = [
    ("After {A} reviewed the plans,", "asked", "asking", "for a second survey", "Three builders had sent in drawings.", "The valley had never been properly mapped."),
    ("Although {A} expected delays,", "finished", "finishing", "ahead of schedule", "Two storms had closed the roads in March.", "A storm had closed the road in March."),
    ("Because {A} needed more space,", "moved", "moving", "to a larger building", "Boxes stood in the hallways.", "The old studio was full."),
    ("As soon as {A} received the grant,", "ordered", "ordering", "new equipment", "The forms had taken weeks to fill out.", "The application had taken a week to write."),
    ("Once {A} had raised enough money,", "hired", "hiring", "a second architect", "The first drawings pleased nobody.", "The first drawing pleased nobody."),
    ("When {A} ran short of paper,", "borrowed", "borrowing", "a few boxes from a neighbor", "The trucks were late again.", "The delivery was late again."),
    ("Although {A} had never entered a contest,", "won", "winning", "first prize in June", "Forty teams had signed up.", "The competition was strong."),
    ("Because {A} had planned ahead,", "lost", "losing", "no time during the storm", "The lights went out at seven.", "The power went out at seven."),
]


_PA_SUBJ_SING = ["the bakery", "the library", "the company", "the agency",
                 "the foundation", "the startup", "the clinic", "the museum", "the school", "the theater"]


_PA_SUBJ_PLUR = ["the engineers", "the founders", "the volunteers", "the curators", "the scientists",
                 "the owners", "the teachers", "the designers", "the editors", "the researchers"]
# The bait has the other number but cannot itself do what the sentence says: "the startup of the
# two founders ... they moved" would let "they" mean the founders.
_PA_SUBJ_BAIT = {"plural": ["between the two rivers", "near the twin bridges", "beside the railroad tracks"],
                 "singular": ["from the main office", "from the coast", "in the northern valley"]}


@family(fill_in=True)
def pa_subject(rng, difficulty):
    """it / they as the subject referring back to a singular or plural noun."""
    plural = rng.random() < 0.5
    ante = rng.choice(_PA_SUBJ_PLUR if plural else _PA_SUBJ_SING)
    frame, verb, ing, rest, *before = rng.choice(_PA_SUBJ_FRAMES)
    num = "plural" if plural else "singular"
    right, ds, pool = _subj_opts(plural, ante, verb, verb, ing)
    pronoun = right.split()[0]
    correct = (right, f"Correct. '{cap(ante)}' is {num}, so the subject pronoun is '{pronoun}'.")
    bait_num = "singular" if plural else "plural"
    named = ante if difficulty == "easy" else f"{ante} {rng.choice(_PA_SUBJ_BAIT[bait_num])}"
    text = f"{cap(frame.format(A=named))} ___ {rest}."
    if difficulty == "hard":
        text = f"{before[plural]} {text}"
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
    own = rng.random() < 0.62
    ante, tail = _who_did(rng, plural, own)
    mid = "" if difficulty == "easy" else " " + rng.choice(_PA_BAIT_SHORT["singular" if plural else "plural"])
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
    ("Hotel stays", "the valley", "thousand", "rose"),
    ("Library visits", "the downtown area", "thousand", "increased"),
    ("Solar installations", "the county", "units", "grew"),
    ("Recycling rate", "the town", "percent", "climbed"),
    ("Bus delays", "the metro area", "hours", "fell"),
    ("Bird count", "the reserve", "birds", "increased"),
    ("Ticket sales", "the theater district", "thousand", "rose"),
    ("Coral cover", "the bay", "percent", "declined"),
    ("Bicycle trips", "the river district", "thousand", "rose"),
    ("Water use", "the harbor towns", "million liters", "fell"),
]
# (label, plural label, category names, measure, unit)
_QE_CATS = [            # any order of the names has to be believable, and any figure from 12 to 90
    ("County", "counties", ["Harlan", "Weston", "Marlow", "Ridley", "Ashford"], "share of new homes with solar panels", "percent"),
    ("Species", "species", ["Oak", "Maple", "Birch", "Pine", "Elm"], "seedling survival rate", "percent"),
    ("Branch", "branches", ["Harbor", "Hillside", "Downtown", "Riverside", "Eastgate"], "monthly visitor count", "thousand"),
    ("Field", "fields", ["Hilltop", "Meadow", "Orchard", "Millpond", "Quarry"], "wheat yield per acre", "bushels"),
    ("School", "schools", ["Lincoln", "Ashby", "Fairview", "Northside", "Lakeview"], "average quiz score", "points"),
    ("Town", "towns", ["Dunmore", "Kelso", "Norwood", "Selby", "Garrick"], "share of glass recycled", "percent"),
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
    return f"the {low}" if low in ("recycling rate", "bird count") else low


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
# a sentence before it, one after it, kind). "Was" is not offered beside a contrary-to-fact "were",
# nor the simple past beside an unreal past condition: both are common in edited writing. Beside
# "meets" in an open condition the present perfect is not offered: "If she has met the next
# deadline" is good English too.
_COND = [(*x, k) for k, rows in {
    "unreal": [("If the bridge ___ wider, trucks would not have to go around it.", "were", "The detour adds nine miles.", "A new one has been promised for years."),
               ("If {N} ___ here now, we would start the meeting.", "were", "It is already ten past nine.", "The agenda is long."),
               ("If the soil ___ less sandy, the farmers would plant beans.", "were", "Carrots do well in the lower field.", "They have tried it twice."),
               ("I would take the earlier train if it ___ not so crowded.", "were", "The ride into the city takes an hour.", "The later one has empty seats.")],
    "real": [("If the bridge ___ closed tomorrow, trucks will use the valley road.", "is", "The painters are expected at six.", "The detour adds ten minutes."),
             ("If the sample ___ dry in the morning, the test can begin.", "is", "The glue needs twelve hours.", "The results will be ready by noon."),
             ("If the store ___ out of rye flour, the baker uses barley instead.", "is", "The recipe is more than a century old.", "The loaves come out lighter.")],
    "demand": [("The coach demands that every player ___ on time.", "be", "Practice starts at six.", "Nobody has been late this month."),
               ("It is essential that the sample ___ frozen immediately.", "be", "The cells live for only a few minutes.", "The freezer is next to the microscope."),
               ("The rules require that each entry ___ original.", "be", "The poetry contest opens in May.", "The judges check every line."),
               ("The board has asked that the museum ___ free on Sundays.", "be", "Many families in the city cannot afford a ticket.", "The council will vote in June.")],
    "fact": [("The coach sees that every player ___ on the field now.", "is", "The break is over.", "She blows her whistle."),
             ("The lab knows that the sample ___ frozen at the moment.", "is", "There is no need to hurry.", "The test can wait until Friday."),
             ("The sign says that the museum ___ closed today for repairs.", "is", "The doors are locked.", "It opens again on Thursday.")],
    "past": [("If {N} ___ the last deadline, the grant would have been approved.", "had met", "The application arrived a day late.", "The next round is in the fall."),
             ("If the ferry ___ on time, we would have caught the last bus.", "had left", "It was almost midnight when we reached the pier.", "We walked four miles to the inn."),
             ("If the crew ___ the forecast, the boat would have stayed in the harbor.", "had read", "The wind rose just after noon.", "The repairs took a month.")],
    "result": [("Because {N} ___ the last deadline, the grant can be approved today.", "has met", "The committee meets at three.", "The money will arrive in June."),
               ("Because the ferry ___ already, we need another way to the island.", "has left", "The pier is empty.", "A neighbor has a small boat."),
               ("Because the crew ___ the forecast, the boat will stay in the harbor tonight.", "has read", "A storm is on its way.", "The nets can wait.")],
    "open": [("If {N} ___ the next deadline, the grant will be approved.", "meets", "The first draft was a week late.", "There will be no third chance."),
             ("If the ferry ___ on time tomorrow, we will catch the last bus.", "leaves", "The bus does not wait for passengers.", "The next one runs on Monday."),
             ("If the crew ___ a bad forecast tonight, the boat will stay in the harbor.", "reads", "The nets are ready.", "The captain takes no chances.")]}.items() for x in rows]


_COND_BE = ("were", "is", "be", "will be")
_COND_FORMS = {"meet": ("had met", "has met", "would have met", "meets", "will meet"), "leave": ("had left", "has left", "would have left", "leaves", "will leave"),
               "read": ("had read", "has read", "would have read", "reads", "will read")}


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
    frame, right, before, after, _ = rng.choice([c for c in _COND if c[-1] == kind])
    if right in _COND_BE:
        forms = _COND_BE
    else:               # beside an imagined past either set may stand, so the set does not give the kind away
        had, has, would, now, will = next(f for f in _COND_FORMS.values() if right in f)
        forms = (had, now, would, will) if kind == "open" or (kind == "past" and rng.random() < 0.5) else (had, has, would, now)
    wrongs = [w for w in forms if w != right]
    rule = _COND_RULE[kind]
    text = frame.format(N=rng.choice(NAMES))
    note = {"be": "'be' is the form for a demand or a rule.", "were": "'were' is the form for something imagined.", "is": "'is' states a plain fact."}
    ds = [(w, f"{note.get(w, chr(39) + w + chr(39) + ' does not fit this kind of clause.')} {rule}") for w in wrongs]
    if difficulty != "easy":
        text = f"{before} {text}"
    if difficulty == "hard":
        text = f"{text} {after}"
    return build(rng, fill(text, conv_stem(rng)), (right, f"Correct. {rule}"), ds, subskill="verb_tense",
                 explanation=rule, tags=["conventions", "verb-tense", "subjunctive"])


# (a point in the future, subject, verb forms, rest, a sentence before, one after)
_FUT_PERF = [
    ("By the year 2050", "the lab", ("publish", "publishes", "published", "published", "publishing"), "its thousandth paper", "The institute is only ten years old.", "The first one described a beetle."),
    ("By the time the ferry docks tomorrow", "the storm", ("pass", "passes", "passed", "passed", "passing"), "over the island", "The passengers need not worry.", "The beaches should be sunny."),
    ("By next spring", "the volunteers", ("plant", "plants", "planted", "planted", "planting"), "ten thousand trees", "The hills are still brown.", "Half of them will be oaks."),
    ("By the end of next summer's tour", "the choir", ("sing", "sings", "sang", "sung", "singing"), "in twelve cities", "The first concert is in May.", "The last one is in Lisbon."),
    ("By noon tomorrow", "the crew", ("repair", "repairs", "repaired", "repaired", "repairing"), "the last section of track", "The line has been closed since the landslide.", "Trains will run again on Monday."),
    ("By the middle of next week", "the comet", ("fade", "fades", "faded", "faded", "fading"), "from view", "There are only a few clear nights left this week.", "It will not return for six thousand years."),
    ("By the end of next season", "the goalkeeper", ("play", "plays", "played", "played", "playing"), "two hundred matches", "She joined the club at seventeen.", "Only one player has a longer record."),
    ("By the time the exhibit opens next May", "the curators", ("label", "labels", "labeled", "labeled", "labeling"), "every case", "There are three hundred objects to describe.", "The catalog will take longer."),
    ("By midnight tomorrow", "the bakers", ("shape", "shapes", "shaped", "shaped", "shaping"), "three hundred loaves", "The festival opens at sunrise.", "The ovens will not be turned off."),
    ("By the end of the next decade", "the town", ("replace", "replaces", "replaced", "replaced", "replacing"), "every wooden bridge", "The county's oldest bridge dates from 1890.", "The new ones will be steel."),
    ("Before the next eclipse", "the engineers", ("finish", "finishes", "finished", "finished", "finishing"), "the new telescope", "The mirror arrived in March.", "It will be the largest in the region."),
    ("By this time next year", "the students", ("learn", "learns", "learned", "learned", "learning"), "to read the old script", "The first lesson covered only the alphabet.", "The oldest letters date from 1640."),
]


_VT_HABIT = [
    ("Every Friday nowadays", "the baker", ("make", "makes", "made", "made", "making"), "forty loaves of rye", "Rye has come back into fashion.", "They are gone by ten."),
    ("These days", "the twins", ("walk", "walks", "walked", "walked", "walking"), "to school along the canal", "The school bus no longer stops on Mill Street.", "It takes them half an hour."),
    ("These days", "the archive", ("close", "closes", "closed", "closed", "closing"), "at noon on Saturdays", "Check the hours before the trip.", "On weekdays it stays open until six."),
    ("Nowadays", "the lighthouse", ("run", "runs", "ran", "run", "running"), "without a keeper", "The cottage beside the tower is a small hotel now.", "A computer turns on the lamp."),
    ("Nowadays", "most farmers in the valley", ("grow", "grows", "grew", "grown", "growing"), "two crops a year", "The canal changed everything.", "The second is usually beans."),
    ("These days", "the night bus", ("stop", "stops", "stopped", "stopped", "stopping"), "at the hospital every half hour", "The nurses asked for a change.", "The last one leaves at four."),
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
        text = f"{text} {row[4]}" if kind == "earlier" else f"{row[4]} {text}"
    if difficulty == "hard" and kind != "earlier":
        text = f"{text} {row[5]}"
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
        text = f"In {rng.choice(['2009', '2012', '2015'])} {name} {rng.choice(['announced', 'promised', 'told a reporter'])} that {subj} ___ {rest} {rng.choice(['the following year', 'the next spring'])}."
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
    return _par_compare(rng, difficulty, ["as difficult as", "as pleasant as", "as rewarding as", "as exciting as"], "as-as",
                        ["In the end, ", "To her surprise, ", "For once, "],
                        ["Nobody had expected that.", "The diary says so twice."])


@family(fill_in=True)
def par_infinitive_gerund(rng, difficulty):
    """Lists of -ing forms, infinitives or base verbs: match the form that the first items take."""
    one, two, three = rng.sample(_PAR_SKILLS, 3)
    k = rng.randrange(3)
    names = ["-ing forms", "infinitives with 'to'", "verbs in the base form"]
    frame = rng.choice(_PAR_SKILL_FRAMES[k])
    own = "{N}" in frame                     # one person's hobbies, or what a place offers
    text = frame.format(a=one[k], b=two[k], N=rng.choice(NAMES))
    if difficulty != "easy":
        text = ("The apartment is full of half-finished projects. " if own else
                rng.choice(["The community center opened in May. ", "The brochure has something for every age. "])) + text
    if difficulty == "hard":
        text += " Television is not on the list." if own else rng.choice([" The schedule rarely changes.", " Everyone is welcome."])
    ds = [(three[j], f"The first two items are {names[k]}, and this is not.") for j in range(3) if j != k]
    ds.append((three[3], f"This names a thing, not an activity, so it does not match '{one[k]}'."))
    return build(rng, fill(text, conv_stem(rng)), (three[k], f"Correct. All three items are {names[k]}."), ds, subskill="parallel_structure",
                 explanation=f"All items of a list share one form. '{cap(one[k])}' and '{two[k]}' are {names[k]}, so the last item is '{three[k]}'.",
                 tags=["conventions", "parallelism", "infinitive-gerund"], est=50)


# (who, the pair of words that makes sense: "either", "not only" or "any", two actions as (base, past, -ing),
# a sentence before, one after)
_PAR_PAIRS = [
    ("the committee", "either", ("approve the plan", "approved the plan", "approving the plan"), ("reject it", "rejected it", "rejecting it"),
     "The budget was on the agenda for the third time.", "The chair has the deciding vote."),
    ("the storm", "not only", ("flood the road", "flooded the road", "flooding the road"), ("topple the old oak", "toppled the old oak", "toppling the old oak"),
     "The valley lies open to the west wind.", "The farm stands at the foot of the hill."),
    ("the crew", "not only", ("repair the engine", "repaired the engine", "repairing the engine"), ("repaint the hull", "repainted the hull", "repainting the hull"),
     "The boat is forty years old.", "The paint alone costs a fortune."),
    ("the farmers", "either", ("plow the lower field", "plowed the lower field", "plowing the lower field"), ("leave it to rest", "left it to rest", "leaving it to rest"),
     "The soil is tired after ten years of corn.", "The upper field is too steep to plant."),
    ("the library", "not only", ("extend its hours", "extended its hours", "extending its hours"), ("add a reading room", "added a reading room", "adding a reading room"),
     "The town has grown quickly.", "The director wants to hire two more librarians."),
    ("the ranger", "any", ("close the trail", "closed the trail", "closing the trail"), ("post a warning", "posted a warning", "posting a warning"),
     "The path along the cliff is crumbling.", "Two hikers have already been hurt."),
    ("the choir", "any", ("record an album", "recorded an album", "recording an album"), ("tour the coast", "toured the coast", "touring the coast"),
     "The singers have never been more popular.", "The money pays for music lessons."),
    ("the coach", "any", ("change the lineup", "changed the lineup", "changing the lineup"), ("cancel the practice", "canceled the practice", "canceling the practice"),
     "The team has been tired and slow.", "The players have asked for a rest."),
    ("the owners", "either", ("sell the mill", "sold the mill", "selling the mill"), ("turn it into a school", "turned it into a school", "turning it into a school"),
     "The building has been empty since 1990.", "The neighbors would like a say."),
    ("the museum", "any", ("lower its fee", "lowered its fee", "lowering its fee"), ("stay open on Mondays", "stayed open on Mondays", "staying open on Mondays"),
     "Attendance fell by a third.", "The director wants families to come back."),
]


@family(fill_in=True)
def par_correlative_verbs(rng, difficulty):
    """either ... or, not only ... but also, joining verb phrases of one form."""
    who, pair, one, two, before, after = rng.choice(_PAR_PAIRS)
    k = rng.randrange(4)               # base, past, -ing, infinitive
    first, link = rng.choice([x for x in (("either", "or"), ("not only", "but also")) if pair in ("any", x[0])])
    a = (*one, f"to {one[0]}")[k]
    forms = [two[0], two[1], two[2], f"to {two[0]}"]
    names = ["a verb in its base form", "a verb in the past tense", "an -ing phrase", "an infinitive with 'to'"]
    text = {0: f"{cap(who)} will {first} {a} {link} ___.", 1: f"Last year {who} {first} {a} {link} ___.",
            2: f"{rng.choice(['The article speaks of', 'The newspaper reported on'])} {who} {first} {a} {link} ___.",
            3: f"{cap(who)} {'were' if who.endswith('s') else 'was'} expected {first} {a} {link} ___."}[k]
    if difficulty != "easy":
        text = f"{before} {text}"
    if difficulty == "hard":
        text = f"{text} {after}"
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
# (the group, two things it did with something of its own, how a meeting of it ended: (first sentence, verb, -ing, rest))
_PA_COLL = [
    ("The jury", ["announced ___ verdict at noon", "gave ___ reasons in writing"], ("met for nine hours", "reached", "reaching", "a verdict")),
    ("The committee", ["published ___ recommendation in May", "defended ___ choice"], ("met for nine hours", "approved", "approving", "the plan")),
    ("The orchestra", ["changed ___ program at the last minute", "announced ___ program in April"], ("met after the last concert", "elected", "electing", "a new leader")),
    ("The team", ["picked ___ captain before the first game", "changed ___ lineup for the final"], ("met after practice", "chose", "choosing", "a new captain")),
    ("The council", ["approved ___ budget before midnight", "defended ___ decision"], ("met until midnight", "passed", "passing", "the budget")),
    ("The board", ["announced ___ decision at noon", "published ___ reasons in full"], ("met for nine hours", "rejected", "rejecting", "the offer")),
    ("The choir", ["picked ___ next program in June", "changed ___ name in 2012"], ("met in the chapel", "chose", "choosing", "a new director")),
]


_PA_PLURAL = [
    ("The jurors", ["announced ___ verdict at noon", "gave ___ reasons in writing"], ("met for nine hours", "reached", "reaching", "a verdict")),
    ("The trustees", ["announced ___ decision at noon", "published ___ reasons in full"], ("met for nine hours", "rejected", "rejecting", "the offer")),
    ("The players", ["picked ___ captain before the first game", "changed ___ lineup for the final"], ("met after practice", "chose", "choosing", "a new captain")),
    ("The musicians", ["changed ___ program at the last minute", "announced ___ program in April"], ("met after the last concert", "elected", "electing", "a new leader")),
    ("The editors", ["published ___ guidelines in May", "defended ___ choice"], ("met until midnight", "approved", "approving", "the front page")),
    ("The judges", ["announced ___ ruling at noon", "explained ___ ruling in writing"], ("met for nine hours", "reached", "reaching", "a decision")),
    ("The directors", ["approved ___ budget before midnight", "defended ___ decision"], ("met until midnight", "passed", "passing", "the budget")),
    ("The senators", ["changed ___ proposal twice", "defended ___ proposal"], ("met until midnight", "rejected", "rejecting", "the amendment")),
]


@family(fill_in=True)
def pa_collective(rng, difficulty):
    """A collective noun acting as one body takes 'it' and 'its'; a plural noun for the same
    people takes 'they' and 'their'."""
    plural = rng.random() < 0.55
    ante, own, (met, verb, ing, rest) = rng.choice(_PA_PLURAL if plural else _PA_COLL)
    noun = ante.split()[1]
    # each of these keeps the group acting as ONE body (the old "whose members rarely agree"
    # invited a plural reading)
    one = rng.choice(["voting as a single body", "acting as one group", "speaking with one voice"])
    if rng.random() < 0.5:
        pred = rng.choice(own)
        right, ds, pool = _poss_opts(plural, noun)
        mid = rng.choice(["after a long debate", "to no one's surprise", "with one exception"]) if plural else one
        text = f"{ante}, {mid}, {pred}." if difficulty != "easy" else f"{ante} {pred}." if plural else f"{ante} as a whole {pred}."
        if difficulty == "hard":
            text = text + " " + rng.choice(["The announcement surprised no one.", "Reporters had waited all day."])
    else:
        # No other noun near the blank may do what the sentence says: "The hall fell silent
        # when ___ announced..." let "it" mean the hall (and "they" the reporters).
        right, ds, pool = _subj_opts(plural, noun, verb, verb, ing)
        when = rng.choice(["That night,", "In the end,", "After a long debate,"])
        if not plural:
            when = f"{when[:-1]}, {one}," if when.startswith("After") else f"{when} {one},"
        text = f"{ante} {met}. {when} ___ {rest}."
        if difficulty == "hard":
            text = text + " " + rng.choice(["Reporters had waited all day.", "The newspapers printed the news in the morning."])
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
             ("Every one of the clinics", "posted ___ hours at the gate"), ("Only one of the bridges", "has had ___ deck replaced"),
             ("Each of the orchards", "sells ___ harvest at the market"), ("One of the museums", "reopened ___ east wing"),
             ("Not one of the libraries", "has changed ___ hours"), ("Each of the ferries", "carries ___ own mechanic"),
             ("One of the bakeries", "doubled ___ staff"), ("Every one of the lighthouses", "still has ___ original lens")]


_PA_INDEF_PLURAL = [("Both of the companies", "released ___ annual reports"),
                    ("Several of the branches", "updated ___ hours"), ("Many of the ferries", "changed ___ schedules"),
                    ("A few of the clinics", "posted ___ hours at the gate"),
                    ("Both of the bridges", "have had ___ decks replaced"),
                    ("Several of the orchards", "sell ___ harvests at the market"),
                    ("Many of the museums", "reopened ___ east wings"), ("Both of the choirs", "have chosen ___ programs"),
                    ("A few of the bakeries", "doubled ___ staffs"), ("Several of the lighthouses", "still have ___ original lenses")]

# the same antecedents where a contraction is right
_PA_INDEF_BE = [("One of the ferries", "stays in port because ___ low on fuel"), ("Each of the rooms", "is locked when ___ empty"),
                ("Only one of the bridges", "is closed, since ___ being repainted"), ("Every one of the ovens", "is cleaned when ___ cool"),
                ("One of the bakeries", "has moved because ___ too large for the old shop"), ("Each of the paintings", "is insured while ___ on loan"),
                ("Just one of the wells", "is covered, because ___ too deep to fill"), ("Every one of the lifeboats", "is tested before ___ used")]
_PA_INDEF_BE_PLURAL = [("Both of the bridges", "are closed because ___ being repainted"), ("Several of the rooms", "are locked when ___ empty"),
                       ("Many of the ferries", "stay in port because ___ low on fuel"), ("A few of the lamps", "flicker when ___ cold"),
                       ("Both of the bakeries", "have moved because ___ too large for the old shops"),
                       ("Several of the paintings", "are insured while ___ on loan"), ("Many of the wells", "are covered because ___ too deep to fill"),
                       ("Both of the lifeboats", "are tested before ___ used")]


@family(fill_in=True)
def pa_indefinite(rng, difficulty):
    """Each, one of and every one of are singular; both, several, many and a few are plural.
    A pronoun that owns something and one that needs a verb are asked with the same four forms."""
    plural, own = rng.random() < 0.52, rng.random() < 0.58
    ante, pred = rng.choice((_PA_INDEF_PLURAL if plural else _PA_INDEF) if own else (_PA_INDEF_BE_PLURAL if plural else _PA_INDEF_BE))
    head, noun = ante.split(" of ")[0], ante.split()[-1]
    if difficulty == "easy":
        text = f"{ante} {pred}."
    elif difficulty == "medium":
        text = rng.choice(["According to the newsletter, ", "As it happens, ", "According to a recent article, "]) + low(f"{ante} {pred}.")
    else:
        text = f"{ante}, {rng.choice(['as the newsletter reports', 'as it happens', 'according to a recent article'])}, {pred}."
    right, ds, pool = _poss_opts(plural, head, own)
    num = "plural" if plural else "singular"
    if own and not plural:
        ds = [(w, f"'their' agrees with '{noun}', but the antecedent is the singular '{head}'." if w == "their" else why) for w, why in ds]
    why = (f"'{head}' is {num}, " + (f"and what follows belongs to {'them' if plural else 'it'}: '{right}'." if own else
                                     f"and the clause needs a subject and a verb: '{right}'."))
    return build(rng, fill(text, conv_stem(rng)), (right, f"Correct. {why}"), ds, pool=pool, subskill="pronoun_antecedent",
                 explanation=(f"'Each', 'one' and 'every one' are singular; 'both', 'several', 'many' and 'a few' are plural, whatever noun follows "
                              f"'of'. Here {why[0].lower() + why[1:]}"),
                 tags=["conventions", "pronoun-antecedent", "indefinite"])


# (first sentence, a sentence with a nearer noun of the other number, sentence with the
#  blank, "poss" or the verb forms, plural?, noun meant, a sentence to end with)
_PA_DISTANT = [
    ("The lighthouse was built in 1874.", "Ships bound for the harbor steered by the light for a century.",
     "Today ___ lamp switches on by itself at dusk", "poss", False, "lighthouse",
     "Nobody has lived there since 1962."),
    ("The three founders still meet every Friday.", "The company they started has grown to four hundred employees.",
     "For thirty years ___ the same corner table at the diner", ("has kept", "have kept", "keeping"), True, "founders",
     "The waiter no longer brings a menu."),
    ("The theater closed for repairs last spring.", "Three rival stages in town stayed open.",
     "By the reopening ___ seats had all been rebuilt", "poss", False, "theater",
     "The stage, though, is the original one."),
    ("The divers mapped the sunken ferry over two summers.", "The wreck lies in forty feet of murky water.",
     "By the second August ___ every deck", ("had photographed", "had photographed", "having photographed"), True, "divers",
     "The pictures are now in a museum."),
    ("The weather station has operated since 1952.", "Farmers in the valley check the readings before planting.",
     "Every morning ___ roof sensors are inspected at six", "poss", False, "station",
     "The data go to the university."),
    ("The twin lighthouses guard the northern channel.", "The water between them is deep enough for tankers.",
     "On foggy nights ___ horns sound every thirty seconds", "poss", True, "lighthouses",
     "Captains still listen for the sound."),
    ("The bakery's starter is more than forty years old.", "Customers line up before the doors open.",
     "Since 1980 ___ in the same clay jar", ("has grown", "have grown", "growing"), False, "starter",
     "The bread tastes the same as ever."),
    ("The volunteers arrived before sunrise.", "The beach was littered with debris from the storm.",
     "Within an hour ___ the entire shoreline", ("had cleared", "had cleared", "having cleared"), True, "volunteers",
     "Lunch was served on the rocks."),
    ("The two old bridges were repainted in the fall.", "The river was low enough to wade across.",
     "Since then ___ railings have not rusted", "poss", True, "bridges",
     "The next coat is due in ten years."),
    ("The library opened a second branch in March.", "Eleven villages had asked for one.",
     "By summer ___ twice as many books", ("had lent", "had lent", "lending"), False, "library",
     "A third branch is planned."),
]


_PA_DISTANT.extend([
    ("The old mill beside the falls was sold in 1998.", "Two brothers had run it for forty years.",
     "By the next summer ___ a small theater", ("had become", "had become", "becoming"), False, "mill",
     "The first play was a comedy."),
    ("The new ferry entered service in May.", "The two older boats were sold.",
     "By August ___ the lake a thousand times", ("had crossed", "had crossed", "having crossed"), False, "ferry",
     "The engine is nearly silent."),
    ("The stone pier was built in 1902.", "Storms had carried away two wooden ones.",
     "By the time of the last survey ___ a dozen hurricanes", ("had survived", "had survived", "having survived"), False, "pier",
     "Only the railing has been replaced."),
    ("The youngest violinists sat near the door.", "The hall was cold, and the concert ran late.",
     "By ten o'clock ___ asleep", ("had fallen", "had fallen", "falling"), True, "violinists",
     "The cellos played on."),
    ("The beekeepers sell honey at the Saturday market.", "The square is crowded by nine.",
     "By noon ___ every jar", ("has sold", "have sold", "having sold"), True, "beekeepers",
     "The empty stall smells of wax."),
    ("The town clock was repaired in June.", "Two clockmakers had given up on it.",
     "Since then ___ hands have moved without a pause", "poss", False, "clock",
     "The bell has a deeper sound now."),
    ("The rowing teams train on the upper lake.", "The boathouse was rebuilt after the fire.",
     "Every evening ___ boats are washed and dried", "poss", True, "teams",
     "The last one is put away by seven."),
    ("The comet could be seen for nine nights.", "Crowds gathered on the hills to watch.",
     "By the tenth ___ behind the ridge", ("had sunk", "had sunk", "sinking"), False, "comet",
     "The hills were empty by morning."),
])


@family(fill_in=True, small_space=True)
def pa_distant(rng, difficulty):
    """The antecedent is two sentences back, with a closer noun of the other number as bait."""
    s1, s2, s3, what, plural, ante, close = rng.choice(_PA_DISTANT)
    num = "plural" if plural else "singular"
    right, ds, pool = _poss_opts(plural, ante) if what == "poss" else _subj_opts(plural, ante, *what)
    wrong = ds[0][0].split()[0]
    rest = ds[1:]; ds = [(ds[0][0], f"'{wrong}' agrees with a nearer noun, but the pronoun refers to '{ante}', which is {num}.")] + rest
    correct = (right, f"Correct. The pronoun refers to '{ante}' in the first sentence, which is {num}.")
    text = f"{s1} {s2} {s3}." if difficulty != "easy" else f"{s1} {s3}."
    if difficulty == "easy":
        ds = [(ds[0][0], f"'{wrong}' does not agree with '{ante}', which is {num}.")] + rest
    if difficulty == "hard":
        text = f"{text} {close}"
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
