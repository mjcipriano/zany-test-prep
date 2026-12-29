"""ACT English "Knowledge of Language" generators: usage and idioms.

One skill, ``usage_idioms``, with several families per difficulty (see
registry.py for the FAMILIES contract). Subskills:

  * confused_words        — affect/effect, than/then, fewer/less, among/between,
                            accept/except, lie/lay, principal/principle,
                            complement/compliment, farther/further, ...
  * idiomatic_prepositions — different from, capable of, interested in,
                            prefer ... to, ...
  * comparatives          — -er/more with two items, -est/most with three or more
  * precision_redundancy  — the most precise word for the register; no redundancy

Every family here fills a blank, so each prompt is
"<text with one ___>\\n\\n<instruction stem>" and ``fn.fill_in`` is True.
(who/whom lives in rw_gen pronouns and its/it's in punctuation, so they are
deliberately absent here.)
"""
from __future__ import annotations

import random

from .rw_gen import NAMES, build, cap, conv_stem, dispatch, family, fill, low, soft_low

SUBSKILLS = {
    "usage_idioms": ["confused_words", "idiomatic_prepositions", "comparatives",
                     "precision_redundancy"],
}
# v2.1: confused_words also covers whether/if, number/amount, who/that and double
# negatives; idiomatic_prepositions covers prepositions after comparison words;
# precision_redundancy covers wordy-to-precise substitutions.

_ACT_STEMS = [
    "Which choice completes the text so that it conforms to the conventions of Standard English?",
    "Which choice best completes the text in keeping with standard written English?",
    "Which choice completes the sentence with the correct word?",
]


def _stem(rng):
    return rng.choice(_ACT_STEMS)


# --------------------------------------------------------------------------- #
# Commonly confused words
# (text with ___, correct, [(wrong, rationale)...], why-correct, tier)
# --------------------------------------------------------------------------- #
_CONF = [
    # than / then
    ("{N} finished the puzzle faster ___ anyone expected.", "than",
     [("then", "'then' refers to time or sequence; a comparison needs 'than'."),
      ("that", "'that' does not complete the comparison 'faster ___'."),
      ("as", "'faster as' is not idiomatic; 'faster than' is.")],
     "The sentence compares two speeds, so it needs 'than'.", "easy"),
    ("First the batter rests for an hour; ___ it is poured into the pan.", "then",
     [("than", "'than' makes comparisons; a sequence in time needs 'then'."),
      ("so", "'so' would signal a result, but the sentence lists steps in order."),
      ("thus", "'thus' signals a conclusion, not the next step in a process.")],
     "The sentence describes what happens next in time, so 'then' is correct.", "easy"),
    # accept / except
    ("Everyone ___ {N} had already left the lab by six.", "except",
     [("accept", "'accept' means to receive willingly; the sentence means 'other than'."),
      ("excepting for", "'excepting for' is nonstandard here; 'except' alone is idiomatic."),
      ("excepted", "'excepted' would have to follow the name ('Lena excepted'); it cannot come before it.")],
     "'Except' means 'other than,' which is the meaning needed.", "easy"),
    ("The committee voted to ___ the revised proposal without changes.", "accept",
     [("except", "'except' means 'other than'; the committee receives the proposal, so 'accept'."),
      ("accede", "'accede' needs 'to' and means to agree to a demand; it is awkward here."),
      ("excerpt", "'excerpt' means to take a passage from a text.")],
     "The committee agrees to receive the proposal, which is 'accept'.", "easy"),
    # affect / effect
    ("The late frost did not ___ the apple harvest as much as farmers feared.", "affect",
     [("effect", "As a verb, 'effect' means to bring about; the frost influences the harvest, so 'affect'."),
      ("affects", "The verb follows 'did not,' so it must be the base form."),
      ("effected", "'effected' means 'brought about,' and the tense is wrong after 'did not'.")],
     "'Affect' is the verb meaning 'to influence.'", "medium"),
    ("Researchers measured the ___ of the new fertilizer on root growth.", "effect",
     [("affect", "'affect' is a verb; after 'the' a noun is needed, and the noun is 'effect'."),
      ("affects", "'affects' is a verb form, but the sentence needs a noun."),
      ("affection", "'affection' means fondness, which makes no sense here.")],
     "'Effect' is the noun meaning 'result.'", "medium"),
    ("The new schedule ___ a complete change in the way the clinic handles walk-ins.", "effected",
     [("affected", "'affected' means 'influenced'; the sentence means the schedule brought the change about."),
      ("effects", "The tense is wrong, and the verb needs the past form 'effected'."),
      ("had affect on", "'had affect on' is not idiomatic; the noun is 'effect'.")],
     "As a verb, 'effect' means 'to bring about,' which is the sense here.", "hard"),
    # fewer / less
    ("This lane has ___ customers in it than the other two.", "fewer",
     [("less", "'less' is for amounts that cannot be counted; customers are counted, so careful writers use 'fewer'."),
      ("lesser", "'lesser' means 'smaller in importance,' not 'a smaller number.'"),
      ("few", "'few customers than' is ungrammatical; the comparative is needed.")],
     "Countable nouns like 'customers' take 'fewer.'", "easy"),
    ("The reservoir held ___ water in August than at any time since 1988.", "less",
     [("fewer", "'fewer' is for things you count; water is measured, not counted, so 'less'."),
      ("lesser", "'lesser' means 'smaller in importance,' not a smaller amount."),
      ("least", "'least' is a superlative, but only two times are being compared.")],
     "Uncountable nouns like 'water' take 'less.'", "medium"),
    ("The survey took ___ than fifteen minutes, so most students completed it.", "less",
     [("least", "'least' is the superlative; 'than' needs the comparative."),
      ("lesser", "'lesser' is not used for amounts of time."),
      ("few", "'few than' is ungrammatical.")],
     "Periods of time, money, and distance are treated as amounts and take 'less.'", "hard"),
    # among / between
    ("The prize money was divided ___ the three finalists.", "among",
     [("amid", "'amid' means 'surrounded by'; it does not show sharing."),
      ("amongst of", "'amongst of' is ungrammatical."),
      ("in between", "'in between' is for physical position, not sharing among a group.")],
     "'Among' shows that something is shared by a group.", "easy"),
    ("The agreement ___ the two villages has lasted for a century.", "between",
     [("among", "'among' is for three or more; two villages take 'between'."),
      ("amid", "'amid' means 'surrounded by,' not a relationship of two parties."),
      ("besides", "'besides' means 'in addition to', which makes no sense of an agreement.")],
     "Two villages have made the agreement, so it stands between them.", "easy"),
    # lie / lay
    ("Exhausted, the hikers decided to ___ down beside the stream.", "lie",
     [("lay", "'lay' needs an object (you lay something down); the hikers themselves recline, so 'lie'."),
      ("laid", "'laid' is the past tense of 'lay' and needs an object."),
      ("lain", "'lain' is a past participle and needs a helping verb such as 'had.'")],
     "'Lie' means to recline and takes no object.", "medium"),
    ("Please ___ the wet towels on the railing so they can dry.", "lay",
     [("lie", "'lie' takes no object, but here the towels are being placed, so 'lay'."),
      ("lain", "'lain' is a past participle of 'lie' and cannot be a command."),
      ("laying", "An -ing form cannot serve as the main verb of a command.")],
     "'Lay' means to place something and takes an object.", "medium"),
    ("The dog had ___ in the shade all afternoon before the storm broke.", "lain",
     [("laid", "'laid' is the past participle of 'lay' and needs an object."),
      ("lay", "After 'had,' the past participle 'lain' is needed, not the past tense 'lay'."),
      ("lied", "'lied' means 'told a falsehood.'")],
     "The dog reclines (no object), and after 'had' the participle of 'lie' is 'lain.'", "hard"),
    ("Yesterday {N} ___ the blueprints across the table for everyone to see.", "laid",
     [("lay", "'lay' as a past tense means 'reclined'; placing blueprints needs 'laid'."),
      ("lied", "'lied' means 'told a falsehood.'"),
      ("lain", "'lain' is a participle of 'lie' and cannot take an object.")],
     "Placing an object in the past is 'laid.'", "hard"),
    # principal / principle
    ("The ___ reason for the delay was a shortage of steel.", "principal",
     [("principle", "'principle' is a rule or belief; the adjective meaning 'main' is 'principal'."),
      ("principled", "'principled' means 'having strong morals.'"),
      ("principally", "An adverb cannot modify the noun 'reason.'")],
     "'Principal' as an adjective means 'main.'", "medium"),
    ("The judge based her ruling on a simple ___: contracts must be honored.", "principle",
     [("principal", "'principal' means 'main' or 'head of a school'; a rule or belief is a 'principle'."),
      ("principality", "'principality' is a small state ruled by a prince."),
      ("principled", "'principled' is an adjective and cannot follow 'a simple'.")],
     "'Principle' is a fundamental rule.", "medium"),
    # complement / compliment
    ("The tart cherries ___ the richness of the chocolate.", "complement",
     [("compliment", "'compliment' means to praise; to complete or go well with is 'complement'."),
      ("complements", "The subject 'cherries' is plural, so the verb needs no -s."),
      ("compliments", "Wrong word and wrong number.")],
     "'Complement' means to go well with or complete.", "medium"),
    ("The critic paid the young cellist a rare ___ after the concert.", "compliment",
     [("complement", "'complement' means something that completes; praise is a 'compliment'."),
      ("complementary", "This is an adjective, but a noun is needed after 'a rare'."),
      ("complimenting", "An -ing form cannot be the object of 'paid.'")],
     "'Compliment' is an expression of praise.", "medium"),
    # farther / further
    ("The trailhead is two miles ___ down the valley than the map shows.", "farther",
     [("more far", "'more far' is not standard English; the comparative is 'farther'."),
      ("farthest", "A comparison of two points needs the comparative, not the superlative."),
      ("far", "'far down the valley than' is ungrammatical; the comparative is needed.")],
     "The comparative of 'far' for a distance is 'farther' ('further' is also used).", "hard"),
    ("The board refused to discuss the merger any ___ until the audit was complete.", "further",
     [("farther", "'farther' is for physical distance; degree or extent takes 'further'."),
      ("furthest", "Only two situations are compared, so the comparative is needed."),
      ("more far", "'more far' is not standard English.")],
     "Degree or extent (not distance) takes 'further.'", "hard"),
    # cite / site / sight ; allude / elude ; ensure / insure ; precede / proceed
    ("The report fails to ___ a single source for its most surprising figure.", "cite",
     [("site", "'site' is a place; to refer to a source is to 'cite' it."),
      ("sight", "'sight' is vision; the report should 'cite' sources."),
      ("sites", "'sites' is a noun and the wrong word.")],
     "'Cite' means to refer to a source.", "medium"),
    ("The sprinter's record ___ every challenger for a decade.", "eluded",
     [("alluded", "'alluded' means 'referred indirectly to'; escaping someone is 'eluded'."),
      ("illuded", "'illuded' is not a standard word."),
      ("eluding", "An -ing form cannot be the main verb here.")],
     "'Elude' means to escape or evade.", "hard"),
    ("The speaker made an ___ to a play that few listeners knew.", "allusion",
     [("illusion", "An 'illusion' is a false impression; an indirect reference is an 'allusion'."),
      ("elusion", "'elusion' means an escape; an indirect reference is an 'allusion'."),
      ("allude", "'allude' is a verb, and a noun is needed after 'an'.")],
     "An 'allusion' is an indirect reference.", "medium"),
    ("A short film will ___ the main feature at tonight's screening.", "precede",
     [("proceed", "'proceed' means to go forward; coming before is 'precede'."),
      ("proceeds", "'proceeds' means money earned and is the wrong word."),
      ("preceed", "This is a misspelling.")],
     "'Precede' means to come before.", "hard"),
    ("The warm weather had little ___ on the early blooms.", "effect",
     [("affect", "As a noun, 'affect' is a technical psychology term; the ordinary noun is 'effect'."),
      ("effecting", "An -ing form cannot follow 'little' as a noun here."),
      ("affects", "This is a verb form, but a noun is required after 'little'.")],
     "After 'little,' a noun is needed, and the noun is 'effect.'", "easy"),
    ("Most of the volunteers were ___ than twenty years old.", "younger",
     [("more young", "'more young' is not standard; the comparative is 'younger'."),
      ("youngest", "Only the volunteers' ages are compared with twenty, so the comparative is needed."),
      ("young", "'young than' is ungrammatical.")],
     "A comparison with 'than' takes the comparative form.", "easy"),
    ("The grant was awarded to ___ of the two teams had the stronger proposal.", "whichever",
     [("whoever", "'whoever' refers to people; the subject is a team, and the sentence refers to teams as things."),
      ("which ever", "'whichever' is one word."),
      ("whatever", "'whatever' does not refer to one member of a specified pair.")],
     "'Whichever' selects one of a stated set of things.", "hard"),
]


@family(fill_in=True)
def ui_confused(rng, difficulty):
    """Commonly confused word pairs in a single sentence."""
    tiers = {"easy": ["easy"], "medium": ["easy", "medium"], "hard": ["medium", "hard"]}[difficulty]
    pool = [c for c in _CONF + _CONF_MORE if c[4] in tiers]
    text, right, wrongs, why, _ = rng.choice(pool)
    name = rng.choice(NAMES)
    text = text.format(N=name)
    if difficulty == "hard":
        if not text.startswith("Please"):
            text = rng.choice(["As it turned out, ", "As the newsletter notes, ", "In the end, "]) + soft_low(text)
    correct = (right, f"Correct. {why}")
    return build(rng, fill(text, _stem(rng)), correct, wrongs, subskill="confused_words",
                 explanation=why, tags=["usage", "confused-words"])


# --------------------------------------------------------------------------- #
# Idiomatic prepositions
# (frame with ___, correct preposition, wrong preps, rule)
# --------------------------------------------------------------------------- #
_PREP = [
    ("The new recipe is different ___ the one my grandmother used.", "from", ["of", "by", "with"],
     "'different from' is the standard idiom."),
    ("The intern proved capable ___ running the lab on her own.", "of", ["to", "for", "in"],
     "'capable of' is the idiom."),
    ("{N} has always been interested ___ the history of bridges.", "in", ["on", "about", "for"],
     "'interested in' is the idiom."),
    ("Most of the committee preferred the shorter proposal ___ the longer one.", "to", ["than", "over than", "from"],
     "'prefer X to Y' is the standard idiom."),
    ("The guide insisted ___ checking every harness twice.", "on", ["in", "to", "for"],
     "'insist on' is the idiom."),
    ("The results are consistent ___ last year's survey.", "with", ["to", "of", "for"],
     "'consistent with' is the idiom."),
    ("The town is famous ___ its covered bridges.", "for", ["of", "by", "with"],
     "'famous for' is the idiom."),
    ("The researchers were surprised ___ how quickly the moss recovered.", "by", ["of", "for", "on"],
     "'surprised by' is the idiom; 'surprised at' also occurs, but it is not offered."),
    ("The new policy complies ___ state regulations.", "with", ["to", "by", "for"],
     "'comply with' is the idiom."),
    ("{N} apologized ___ arriving late to the rehearsal.", "for", ["of", "on", "at"],
     "'apologize for' is the idiom."),
    ("The design was based ___ sketches from the 1920s.", "on", ["at", "from", "in"],
     "'based on' is the idiom."),
    ("The bakery is adjacent ___ the old post office.", "to", ["of", "with", "from"],
     "'adjacent to' is the idiom."),
    ("The coach was pleased ___ the team's effort in the second half.", "with", ["of", "for", "to"],
     "'pleased with' is the idiom."),
    ("The museum was named in honor ___ its first curator.", "of", ["for", "to", "by"],
     "'in honor of' is the idiom."),
    ("The scientists agreed ___ a single method for counting the nests.", "on", ["with", "for", "in"],
     "'agree on (a plan)' is the idiom; 'agree with' takes a person."),
    ("The sculpture consists ___ three bronze rings.", "of", ["by", "with", "from"],
     "'consist of' is the idiom."),
    ("The town has been independent ___ the county since 1902.", "of", ["to", "by", "with"],
     "'independent of' is the idiom."),
    ("The mayor is responsible ___ approving the final budget.", "for", ["of", "to", "with"],
     "'responsible for' is the idiom."),
]


@family(fill_in=True)
def ui_preposition(rng, difficulty):
    """Idiomatic prepositions after common adjectives and verbs."""
    frame, right, wrongs, rule = rng.choice(_PREP)
    name = rng.choice(NAMES)
    text = frame.format(N=name)
    correct = (right, f"Correct. {rule}")
    ds = [(w, f"'{w}' is not the preposition this expression takes in standard English.") for w in wrongs]
    if difficulty == "medium":
        text = rng.choice(["As the brochure explains, ", "By all accounts, ", "As it happens, "]) + soft_low(text)
    elif difficulty == "hard":
        close = rng.choice(["No one disputed the point.", "The wording was never in doubt.",
                            "The detail is easy to miss."])
        text = rng.choice(["As the brochure explains, ", "As it happens, "]) + soft_low(text) + " " + close
    return build(rng, fill(text, _stem(rng)), correct, ds, subskill="idiomatic_prepositions",
                 explanation=rule, tags=["usage", "idiom", "preposition"])


_PREP_PASS = [
    ("The harbor festival began in 1961 as a one-day boat parade.",
     "Today's event is very different ___ that first parade", "from", ["of", "by", "with"], "It now runs for three days and fills every dock."),
    ("Amara joined the observatory as a volunteer at sixteen.",
     "Within a year she was capable ___ operating the main telescope alone", "of", ["to", "in", "for"], "She now trains the newer volunteers."),
    ("The mill's water wheel has turned since the 1840s.",
     "Engineers were surprised ___ how little the oak gears had worn", "by", ["of", "on", "for"], "The wheel still grinds flour every Saturday."),
    ("The town council debated the park plan for months.",
     "Members finally agreed ___ a design with two playgrounds", "on", ["with", "for", "in"], "Construction begins in the spring."),
    ("The new bakery opened beside the station in May.",
     "Its owners prefer local flour ___ imported brands", "to", ["than", "from", "before"], "Customers say they can taste the difference."),
    ("Nadia's documentary follows three lighthouse keepers.",
     "The film is based ___ interviews she recorded over two winters", "on", ["at", "from", "in"], "It was first shown at a festival last fall."),
    ("The museum's oldest clock stopped in 1955.",
     "The curator insists ___ winding it every morning anyway", "on", ["in", "to", "for"], "Visitors like the sound."),
    ("The new ferry was tested for a month.",
     "Its engine complies ___ every rule on noise", "with", ["to", "by", "for"], "People on the shore can hardly hear it."),
    ("The orchard lies at the edge of town.",
     "It is adjacent ___ the old railroad station", "to", ["of", "with", "from"], "Apples are sold on the platform in October."),
    ("Two teams dug at opposite ends of the hill.",
     "Their findings are consistent ___ each other", "with", ["to", "of", "for"], "Both point to a fire around 1200."),
    ("The library lends more than books.",
     "One librarian is responsible ___ a collection of four hundred tools", "for", ["of", "to", "with"], "The most popular item is a ladder."),
    ("Few people outside the valley know the village by name.",
     "It is famous ___ a cheese that ripens in caves", "for", ["of", "by", "with"], "The caves stay cold all year."),
    ("The bell tower has five bells.",
     "The smallest was cast in honor ___ a ship's cook", "of", ["for", "to", "by"], "It rings at noon."),
    ("The choir's new hall opened in May.",
     "Singers are pleased ___ the way it carries their voices", "with", ["of", "for", "to"], "The old hall had carpet on the walls."),
    ("The island governs itself.",
     "It has been independent ___ the mainland since 1948", "of", ["to", "by", "with"], "Only its mail still comes from there."),
]


_ADVERB = {"scenic": "scenically", "famous": "famously", "comfortable": "comfortably", "reliable": "reliably", "expensive": "expensively",
           "ambitious": "ambitiously"}


@family(fill_in=True, small_space=True)
def ui_prep_passage(rng, difficulty):
    """Mini passage with an idiomatic preposition in the middle sentence."""
    lead, mid, right, wrongs, close = rng.choice(_PREP_PASS)
    correct = (right, f"Correct. The idiom requires '{right}' here.")
    ds = [(w, f"'{w}' does not form the standard idiom with the word before the blank.") for w in wrongs]
    if difficulty == "easy":
        text = f"{lead} {mid}."
    elif difficulty == "medium":
        text = f"{lead} {mid}. {close}"
    else:
        text = f"{lead} " + rng.choice(["As regulars will tell you, ", "As it happens, ",
                                        "According to the staff, "]) + soft_low(mid) + f". {close}"
    return build(rng, fill(text, _stem(rng)), correct, ds, subskill="idiomatic_prepositions",
                 explanation="Certain adjectives and verbs pair with a fixed preposition; memorize the idiom.",
                 tags=["usage", "idiom", "preposition", "passage"], est=50)


# --------------------------------------------------------------------------- #
# Comparatives and superlatives
# --------------------------------------------------------------------------- #
_ADJ = {
    "routes": [("short", "shorter", "shortest"), ("steep", "steeper", "steepest"),
               ("busy", "busier", "busiest"), ("scenic", "more scenic", "most scenic")],
    "towers": [("tall", "taller", "tallest"), ("old", "older", "oldest"),
               ("narrow", "narrower", "narrowest"), ("famous", "more famous", "most famous")],
    "trains": [("fast", "faster", "fastest"), ("early", "earlier", "earliest"),
               ("comfortable", "more comfortable", "most comfortable"), ("cheap", "cheaper", "cheapest"),
               ("reliable", "more reliable", "most reliable")],
    "bridges": [("old", "older", "oldest"), ("long", "longer", "longest"),
                ("busy", "busier", "busiest"), ("expensive", "more expensive", "most expensive")],
    "ovens": [("hot", "hotter", "hottest"), ("reliable", "more reliable", "most reliable"),
              ("expensive", "more expensive", "most expensive"), ("old", "older", "oldest")],
    "drafts": [("short", "shorter", "shortest"), ("good", "better", "best"),
               ("clear", "clearer", "clearest"), ("ambitious", "more ambitious", "most ambitious")],
}
_CMP_PAIRS = [("the coastal route", "the mountain route", "routes"), ("the north tower", "the south tower", "towers"),
              ("the morning train", "the evening train", "trains"), ("the old bridge", "the new bridge", "bridges"),
              ("the brick oven", "the gas oven", "ovens"), ("the first draft", "the second draft", "drafts")]
_CMP_GROUPS = [("the three routes", "the coastal route", "routes"), ("the four towers", "the north tower", "towers"),
               ("the five trains", "the morning train", "trains"), ("all the bridges in the county", "the old bridge", "bridges"),
               ("the six ovens in the bakery", "the brick oven", "ovens"), ("the many drafts", "the first draft", "drafts")]


@family(fill_in=True)
def ui_comparative(rng, difficulty):
    """as tall as, taller than, the tallest of: the words around the blank ask for one form.

    "The tallest of the two" is not offered as an error: usage guides record it in good writers."""
    kind = rng.choices(["plain", "more", "most"], weights=[5, 7, 7])[0]       # the plain form is the shortest
    a, b, key = rng.choice(_CMP_PAIRS)
    group, item, gkey = rng.choice(_CMP_GROUPS)
    base, cmp_, sup = rng.choice([w for w in _ADJ[gkey if kind == "most" else key] if (w[0], a) != ("old", "the old bridge")])
    if kind == "plain":
        text = rng.choice([f"{cap(a)} is just as ___ as {b}.", f"{cap(a)} is not as ___ as {b}."])
        rule = "Between 'as' and 'as' stands the plain form of the adjective."
    elif kind == "more":
        text = rng.choice([f"{cap(a)} is ___ than {b}.", f"{cap(a)} turned out to be ___ than {b}."])
        rule = "Before 'than' stands the comparative (-er, or 'more' with a longer adjective)."
    else:
        text = rng.choice([f"Of {group}, {item} is the ___.", f"{cap(item)} is the ___ of {group}.", f"Among {group}, {item} is by far the ___."])
        rule = "One of three or more is singled out here, so the superlative is needed (-est, or 'most' with a longer adjective)."
    double = f"most {sup}" if " " not in sup else f"more {_ADVERB[base]}"
    forms = {"plain": base, "more": cmp_, "most": sup, "double": double}
    why = {"plain": f"'{base}' is the plain form.", "more": f"'{cmp_}' is the comparative, which goes with 'than'.",
           "most": f"'{sup}' is the superlative, which picks one out of three or more.", "double": f"'{double}' marks the degree twice, which is not standard." if " " not in sup else
           f"'{_ADVERB[base]}' is an adverb; after 'is' an adjective describes the thing."}
    if difficulty != "easy":
        who = {"drafts": "the editor", "ovens": "the baker"}.get(gkey if kind == "most" else key)
        text = rng.choice([f"According to {who}, ", f"As {who} says, "] if who else ["According to the guidebook, ", "As most visitors agree, "]) + low(text)
    if difficulty == "hard":
        text = text + " " + rng.choice(["Few would argue the point.", "It was not always so."])
    return build(rng, fill(text, _stem(rng)), (forms[kind], f"Correct. {rule}"), [(forms[k], f"{why[k]} {rule}") for k in forms if k != kind],
                 subskill="comparatives", explanation=rule, tags=["usage", "comparative"])


# --------------------------------------------------------------------------- #
# Precision and redundancy
# (text, precise word, [(wrong, rationale)], why, a sentence that can follow). "Says", "looks at" and
# "puts in seedlings" are plain good English, so they are not offered as errors.
# --------------------------------------------------------------------------- #
_PRECISE = [
    ("The study ___ that the moss can survive months without water.", "demonstrates",
     [("suspects", "People suspect something; a study shows it or fails to."),
      ("shows off", "'shows off' means to display proudly, which does not fit the register."),
      ("tells", "'tells' needs a listener and is imprecise here.")],
     "'Demonstrates' precisely states that the study provides evidence for the finding.", "The samples came from a cave in Norway."),
    ("The architect ___ the damaged wing rather than demolishing it.", "restored",
     [("fixed up", "'fixed up' is informal and vague for a formal description of architectural work."),
      ("redid", "'redid' is imprecise; it does not say the wing was returned to its original state."),
      ("remade", "'remade' suggests building something new, not returning it to its former condition.")],
     "'Restored' precisely means returned to its original condition.", "The original stone came from a local quarry."),
    ("Because the data were ___, the team repeated the experiment.", "inconsistent",
     [("weird", "'weird' is informal and vague for a scientific report."),
      ("off", "'off' is slang and imprecise."),
      ("inconsistently", "An adverb cannot follow 'were' as a description of the data.")],
     "'Inconsistent' precisely describes data that do not agree with one another.", "The second set of figures agreed."),
    ("The treaty ___ the border dispute that had simmered for decades.", "resolved",
     [("got rid of", "'got rid of' is informal and imprecise."),
      ("answered", "'answered' is used for questions; disputes are 'resolved'."),
      ("dissolved", "'dissolved' means broke up or melted, not settled.")],
     "'Resolved' precisely means settled or brought to an end.", "The two countries now share a river port."),
    ("Volunteers ___ more than two hundred native seedlings along the creek.", "planted",
     [("set up", "'set up' goes with equipment or a meeting, not with living plants."),
      ("installed", "'installed' is for equipment, not living plants."),
      ("inserted", "'inserted' is imprecise for placing plants in soil.")],
     "'Planted' is the precise verb for placing seedlings in the ground.", "Most of them are willows."),
    ("The committee will ___ the proposal before voting next week.", "review",
     [("check up on", "'check up on' means to make sure that a person or a job is all right, and a proposal is neither."),
      ("peek at", "'peek at' suggests a quick, casual glance, which does not fit a formal process."),
      ("overlook", "'overlook' means to fail to notice, the opposite of the intended meaning.")],
     "'Review' precisely means to examine carefully.", "The chair has asked for two more copies."),
    ("The curator ___ the painting to the early 1600s based on its pigments.", "dated",
     [("guessed", "'guessed' suggests no evidence, but the curator used the pigments."),
      ("figured", "'figured' is informal."),
      ("aged", "'aged' means grew older; it does not mean assigned a date.")],
     "'Dated' precisely means assigned a date to.", "The frame is much younger."),
    ("Rising fuel costs ___ the ferry company to raise its fares.", "compelled",
     [("made it so", "'made it so' is wordy and informal."),
      ("told", "A cost cannot 'tell' a company anything."),
      ("compelling", "An -ing form cannot be the main verb.")],
     "'Compelled' precisely means forced by circumstances.", "A return ticket now costs nine dollars."),
    ("The lighthouse keeper ___ the weather in a logbook every evening.", "recorded",
     [("signed", "'signed' means wrote a name under something."),
      ("jotted", "'jotted' suggests hasty notes, which does not fit a daily official log."),
      ("recited", "'recited' means spoke aloud from memory.")],
     "'Recorded' precisely describes keeping a written log.", "The book is now in the museum."),
    ("The new filter ___ nearly all of the sediment from the river water.", "removes",
     [("gets out", "'gets out' is informal and imprecise."),
      ("kills", "Sediment is not alive; 'kills' is the wrong word."),
      ("moves", "'moves' does not say the sediment is taken out.")],
     "'Removes' precisely states that the sediment is taken out.", "It has to be cleaned once a month."),
    ("The biologist ___ the frogs by the pattern of spots on their backs.", "identified",
     [("found out", "'found out' is informal and vague."),
      ("noticed", "'noticed' means became aware of; it does not say that the frogs were told apart."),
      ("identifying", "An -ing form cannot be the main verb.")],
     "'Identified' precisely means recognized and named.", "No two of them were alike."),
    ("The drought ___ the region's wheat harvest by nearly half.", "reduced",
     [("shrunk down", "'shrunk down' is informal and redundant."),
      ("shortened", "'shortened' is used for length or time, not harvests."),
      ("deducted", "'deducted' means subtracted from a total, which is the wrong sense.")],
     "'Reduced' precisely describes making the harvest smaller.", "The price of bread rose by winter."),
]


_CONF_MORE = [
    ("The coach gave {N} some good ___ before the race.", "advice",
     [("advise", "'advise' is a verb; after 'some good' a noun is needed."), ("advices", "'advice' is not counted, so it has no plural."),
      ("advised", "'advised' is a verb form; after 'some good' a noun is needed.")],
     "'Advice' is the noun, 'advise' the verb.", "easy"),
    ("The riders ___ the old mill on their way to the coast.", "passed",
     [("past", "'past' is not a verb; the sentence needs the past tense of 'pass'."), ("passes", "'passes' does not agree with the plural subject 'riders'."),
      ("passing", "An -ing form alone cannot be the main verb.")],
     "'Passed' is the verb; 'past' is a noun, an adjective or a preposition.", "medium"),
    ("Last night the narrow path ___ us straight to the hidden lake.", "led",
     [("lead", "The past tense of 'lead' is spelled 'led'."), ("leaded", "'leaded' describes glass or gasoline; the past tense of 'lead' is 'led'."),
      ("leading", "An -ing form alone cannot be the main verb.")],
     "'Led' is the past tense of 'lead'.", "easy"),
    ("The bolts on the gate had come ___ after years of use.", "loose",
     [("lose", "'lose' is a verb that means to misplace or not to win."), ("loosely", "After 'had come' an adjective describes the bolts; 'loosely' is an adverb."),
      ("losing", "'losing' is a form of 'lose', which means to misplace.")],
     "'Loose' means not tight; 'lose' means to misplace.", "easy"),
    ("The weights kept the platform ___ while the crane moved.", "stationary",
     [("stationery", "'stationery' is writing paper; 'stationary' means not moving."), ("stationed", "'stationed' means assigned to a post, like a soldier."),
      ("station", "'station' is a noun or a verb; an adjective is needed here.")],
     "'Stationary' means standing still.", "hard"),
    ("After a long debate, the town ___ voted to repair the pier.", "council",
     [("counsel", "'counsel' is advice, or a lawyer; a group that votes is a 'council'."), ("consul", "A 'consul' looks after a country's citizens abroad."),
      ("consult", "'consult' is a verb that means to ask for advice.")],
     "A 'council' is a group that meets and decides.", "medium"),
    ("She led the walkers ___ the tunnel with a lantern.", "through",
     [("threw", "'threw' is the past tense of 'throw'."), ("thorough", "'thorough' is an adjective that means complete."), ("though", "'though' introduces a contrast.")],
     "'Through' means from one side to the other.", "easy"),
]
# (text with ___, concise correct, [(redundant/imprecise, rationale)], why). Most rows have a
# wrong choice shorter than the right one: a word that says something else or breaks the
# sentence, so "take the shortest" is not a rule that works.
_REDUND = [
    ("The two companies ___ to share the cost of the new bridge.", "agreed",
     [("mutually agreed together", "'mutually' and 'together' repeat what 'agreed' already says."),
      ("came to a mutual agreement together", "This is wordy and doubly redundant."),
      ("agreeable", "'agreeable' is an adjective; the sentence needs a verb."),
      ("OK'd", "'OK'd' is informal, and it cannot be followed by 'to share'.")],
     "'Agreed' states the idea once, without repetition.", "Work begins in May."),
    ("The archive ___ every photograph before last year's move.", "cataloged",
     [("made a list and catalog of", "'list' and 'catalog' say the same thing twice."),
      ("cataloged and listed in order", "'listed in order' repeats what 'cataloged' means."),
      ("catalogs", "The present tense does not fit an action finished before last year's move."),
      ("orderly", "'orderly' describes something; the sentence needs a verb.")],
     "'Cataloged' is precise and complete on its own.", "There were ninety thousand of them."),
    ("The museum will ___ its east wing in the spring.", "reopen",
     [("reopen again", "'reopen' already means 'open again.'"),
      ("open back up again", "'back up again' is doubly redundant with 'open'."),
      ("unclose", "'unclose' is not standard English."),
      ("opens", "After 'will,' the base form of the verb is needed.")],
     "'Reopen' already contains the idea of 'again.'", "Admission will be free that week."),
    ("Not one plank was left after the storm ___ the harbor's wooden pier.", "destroyed",
     [("completely and totally destroyed", "'completely' and 'totally' add nothing to 'destroyed'."),
      ("destroyed to the point of ruin", "'to the point of ruin' repeats what 'destroyed' means."),
      ("damaged", "'damaged' understates it: not one plank was left."),
      ("hurt", "'hurt' is used for people and animals, and it understates the loss.")],
     "'Destroyed' is already absolute; intensifiers are redundant.", "A new one is planned."),
    ("The council ___ the plan after a brief debate.", "approved",
     [("approved and gave its approval to", "This states the same action twice."),
      ("gave the go-ahead and approval for", "'go-ahead' and 'approval' are the same idea."),
      ("approve", "'approve' does not agree with the singular subject 'council'."),
      ("nodded", "'nodded' cannot take 'the plan' as its object.")],
     "'Approved' is the precise formal word.", "Only one member voted no."),
    ("The ___ chapter of the novel takes place in a lighthouse.", "final",
     [("final and last", "'final' and 'last' mean the same thing."),
      ("last final", "This doubles the same idea."),
      ("terminal", "'terminal' is used for stations or illnesses, not chapters."),
      ("end", "'end' is a noun or a verb; it does not describe a chapter.")],
     "'Final' alone is precise.", "The sequel begins there too."),
    ("Scientists ___ the comet in 1986.", "observed",
     [("observed and saw", "'observed' and 'saw' are redundant together."),
      ("made observations and looked at", "This is wordy and repetitive."),
      ("eyeballed", "'eyeballed' is slang and does not fit a scientific sentence."),
      ("peeped", "'peeped' suggests a quick, secret look, and it needs 'at' before 'the comet'.")],
     "'Observed' is precise and sufficient.", "The photographs are in the library."),
    ("The new rule ___ to every employee.", "applies",
     [("applies to each and every one of", "'each and every one of' is redundant with 'every.'"),
      ("is applicable and applies", "This repeats the same idea."),
      ("belongs", "'belongs to' means ownership, not being governed by a rule."),
      ("apply", "'apply' does not agree with the singular subject 'rule'.")],
     "'Applies' states the relationship once.", "It takes effect on Monday."),
    ("The committee ___ its decision until spring.", "postponed",
     [("postponed until later", "'until later' repeats what 'postponed' means, and the sentence already gives the time."),
      ("put off and postponed", "'put off' and 'postponed' say the same thing."),
      ("canceled", "'canceled' means the decision will not happen at all, which contradicts 'until spring'."),
      ("ended", "'ended' does not go with 'until spring'.")],
     "'Postponed' says it once and precisely.", "Two members are still abroad."),
    ("The guide ___ the route on a map before the group set out.", "outlined",
     [("outlined and sketched an outline of", "'outlined' and 'sketched an outline of' are the same idea."),
      ("traced and outlined the line of", "'traced,' 'outlined,' and 'the line of' repeat one another."),
      ("lined", "'lined' means stood along the edge of or marked with lines, which is not what a guide does to a route."),
      ("out lined", "The verb is one word.")],
     "'Outlined' says it once.", "Each hiker got a copy."),
    ("The orchestra ___ the concert with a waltz.", "concluded",
     [("concluded and ended", "'concluded' and 'ended' mean the same thing."),
      ("brought to a final conclusion", "A conclusion is already final."),
      ("conclude", "'conclude' does not agree with the singular 'orchestra'."),
      ("ended up finishing off", "Three expressions for ending the concert are two too many.")],
     "'Concluded' is complete on its own.", "The audience asked for one more."),
    ("The mill ___ in 1983, and the building is now a school.", "closed",
     [("closed down and shut", "'closed down' and 'shut' are the same idea."),
      ("ceased to go on operating any longer", "'any longer' and 'go on' repeat what 'ceased' says."),
      ("close", "The past tense is needed for 1983."),
      ("closing", "An -ing form alone cannot be the main verb.")],
     "'Closed' says it once.", "The bell still rings at noon."),
    ("The city ___ the two parks with a footbridge.", "connected",
     [("connected together", "'together' repeats what 'connected' means."),
      ("joined and connected", "'joined' and 'connected' are the same idea."),
      ("connect", "'connect' does not agree with the singular subject 'city'."),
      ("linked up together", "'up' and 'together' add nothing to 'linked'.")],
     "'Connected' is complete on its own.", "It is lit at night."),
    ("The children were ___ to see the snow.", "delighted",
     [("happy and delighted", "'delighted' already means very happy."),
      ("delighted with joy and happiness", "'joy' and 'happiness' repeat what 'delighted' means."),
      ("delight", "'delight' is a noun or a base verb; after 'were' an adjective is needed."),
      ("full of glad delight", "'glad' repeats what 'delight' means.")],
     "'Delighted' says it once.", "Most of them had never seen any."),
]


@family(fill_in=True)
def ui_precision(rng, difficulty):
    """Choose the most precise word for the register."""
    text, right, wrongs, why, after = rng.choice(_PRECISE)
    correct = (right, f"Correct. {why}")
    if difficulty != "easy":
        text = rng.choice(["According to the article, ", "As the report explains, "]) + low(text) \
            if not text.startswith("Because") else text
    if difficulty == "hard":
        text = f"{text} {after}"
    return build(rng, fill(text, rng.choice([
        "Which choice provides the most precise word in the context of the sentence?",
        "Which choice best fits the formal tone and precise meaning of the sentence?"])),
                 correct, wrongs, subskill="precision_redundancy",
                 explanation=why, tags=["usage", "precision"], est=50)


@family(fill_in=True, small_space=True)
def ui_redundancy(rng, difficulty):
    """Avoid redundant and wordy phrasing."""
    text, right, wrongs, why, after = rng.choice(_REDUND)
    correct = (right, f"Correct. {why}")
    if difficulty != "easy":
        text = rng.choice(["According to the newsletter, ", "As it happens, "]) + low(text)
    if difficulty == "hard":
        text = f"{text} {after}"
    return build(rng, fill(text, rng.choice([
        "Which choice states the idea once, in a word that fits the sentence?",
        "Which choice completes the sentence correctly and without redundancy?"])),
                 correct, [], pool=wrongs, subskill="precision_redundancy",
                 explanation=why, tags=["usage", "redundancy", "concision"], est=50)


# --------------------------------------------------------------------------- #
# Mini passages: usage and idioms in the middle sentence
# --------------------------------------------------------------------------- #


_CONF_PASS = [
    ("Two routes lead to the summit.", "The western trail is ___ than the eastern one, but it is steeper", "shorter",
     [("shortest", "Only two trails are compared, so the superlative is wrong."),
      ("more short", "'more short' is nonstandard; the comparative is 'shorter'."),
      ("short", "'short than' is ungrammatical.")],
     "Most hikers choose it anyway."),
    ("The clinic switched to an online booking system last year.", "Since ___, missed appointments have fallen by a third", "then",
     [("than", "'than' is for comparisons; a point in time needs 'then'."),
      ("that", "'since that' is vague and does not mark the time."),
      ("when", "'since when' does not fit a statement.")],
     "Staff say the phones are finally quiet."),
    ("The cannery once employed most of the town.", "Its closing had a lasting ___ on the harbor district", "effect",
     [("affect", "A noun is needed after 'lasting'; the noun is 'effect'."),
      ("effecting", "An -ing form cannot be the object of 'had'."),
      ("affection", "'affection' means fondness.")],
     "Several warehouses stood empty for a decade."),
    ("The reading room seats forty people.", "On exam weeks there are far ___ seats than students", "fewer",
     [("less", "Seats are counted, so 'fewer' is correct."),
      ("lesser", "'lesser' means lower in importance."),
      ("few", "'few than' is ungrammatical.")],
     "The library adds folding tables in the hall."),
    ("Three bakeries entered the county fair's bread contest.", "The judges divided the top prize ___ all three", "among",
     [("amid", "'amid' means 'surrounded by'; it does not show sharing."),
      ("in between", "'in between' describes physical position."),
      ("amongst of", "'amongst of' is ungrammatical.")],
     "None of the bakers objected."),
    ("The fence along the ridge was built in 1911.", "Hikers often ___ their packs against it while they rest", "lay",
     [("lie", "'lie' takes no object; placing packs needs 'lay'."),
      ("lain", "'lain' is a participle and cannot be the main verb here."),
      ("laying", "An -ing form cannot be the main verb.")],
     "The posts are worn smooth."),
    ("The orchestra's conductor retired after thirty years.", "Her replacement's style is very different ___ hers", "from",
     [("of", "'different of' is not idiomatic."),
      ("by", "'different by' is not idiomatic here."),
      ("with", "'different with' is not idiomatic.")],
     "Audiences have warmed to it slowly."),
    ("The mill pond froze early this year.", "Skaters were ___ to try the ice before the town tested it", "eager",
     [("avid", "'avid' goes before a noun or with 'for'; it is not followed by 'to' and a verb."),
      ("eagerly", "An adverb cannot follow 'were' to describe the skaters."),
      ("eagerness", "A noun cannot complete 'were ___ to try'.")],
     "The town posted warnings on the bank."),
]


_CONF_PASS.extend([
    ("The bus route changed in March.", "It now runs ___ the old market square", "past",
     [("passed", "'passed' is a verb; after 'runs' a preposition is needed."), ("passing", "'runs passing' is not idiomatic; the preposition is 'past'."),
      ("pass", "'pass' is a verb or a noun; after 'runs' a preposition is needed.")],
     "Riders had asked for the change."),
    ("The hikers followed the stream for an hour.", "It ___ them to a pool under a cliff", "led",
     [("lead", "The past tense of 'lead' is spelled 'led'."), ("leaded", "The past tense of 'lead' is 'led'."), ("leading", "An -ing form cannot be the main verb.")],
     "They swam until dusk."),
    ("The two novels share a hero.", "The second is ___ than the first but twice as long", "better",
     [("best", "'than' needs the comparative, not the superlative."), ("good", "'good than' is ungrammatical; the comparative is 'better'."),
      ("more good", "The comparative of 'good' is 'better'.")],
     "Most readers finish it anyway."),
    ("The hinge on the gate was old.", "One winter storm worked it ___", "loose",
     [("lose", "'lose' is a verb that means to misplace."), ("losing", "'losing' is a form of 'lose', which means to misplace."),
      ("loosely", "The word describes the hinge, so an adjective is needed, not an adverb.")],
     "The gate now hangs by a rope."),
    ("The town had one doctor.", "Patients trusted his ___ on everything from colds to crops", "advice",
     [("advise", "'advise' is a verb; after 'his' a noun is needed."), ("advices", "'advice' is not counted, so it has no plural."),
      ("advising", "The noun for what a doctor gives is 'advice'.")],
     "He rarely sent a bill."),
    ("The play was written in a week.", "Its last line is an ___ to an old folk song", "allusion",
     [("illusion", "An 'illusion' is a false impression; an indirect reference is an 'allusion'."), ("elusion", "'elusion' means an escape."),
      ("allude", "'allude' is a verb; after 'an' a noun is needed.")],
     "Half the audience hums along."),
])


@family(fill_in=True, small_space=True)
def ui_passage(rng, difficulty):
    """Mini passage with a usage/idiom blank in the middle sentence."""
    lead, mid, right, wrongs, close = rng.choice(_CONF_PASS)
    correct = (right, f"Correct. '{right}' is the standard choice in this context.")
    if difficulty == "easy":
        text = f"{lead} {mid}."
    elif difficulty == "medium":
        text = f"{lead} {mid}. {close}"
    else:
        text = f"{lead} " + rng.choice(["As it happens, ", "According to the newsletter, "]) + soft_low(mid) + f". {close}"
    return build(rng, fill(text, _stem(rng)), correct, wrongs, subskill="confused_words",
                 explanation=("Read the sentence around the blank for its meaning, then pick the word "
                              "whose standard meaning and form match it."),
                 tags=["usage", "passage"], est=50)


# --------------------------------------------------------------------------- #
# v2.1 ADDITIONS
# --------------------------------------------------------------------------- #
_CONF.extend([
    ("The council has not decided ___ to extend the deadline.", "whether",
     [("if", "'if' introduces a condition; a choice between alternatives takes 'whether'."),
      ("weather", "'weather' refers to the climate."),
      ("whether or not if", "This piles up connectors and is ungrammatical.")],
     "'Whether' introduces alternatives ('whether to extend or not').", "easy"),
    ("Please let us know ___ you can attend the ceremony.", "whether",
     [("if or not", "'if or not' is not standard; 'whether or not' is."),
      ("weather", "'weather' refers to the climate."),
      ("that whether", "Two connectors cannot be stacked here.")],
     "'Whether' is the standard choice before an alternative ('can attend or cannot').", "medium"),
    ("The ___ of volunteers doubled after the article appeared.", "number",
     [("amount", "'amount' is for things that cannot be counted; volunteers are counted, so 'number'."),
      ("degree", "'degree' speaks of how strong or how hot something is."),
      ("sum", "'sum' speaks of money or of an addition.")],
     "Countable nouns take 'number of'.", "easy"),
    ("A surprising ___ of rain fell in a single afternoon.", "amount",
     [("number", "'number' is for countable things; rain is measured, so 'amount'."),
      ("quantities", "The plural is wrong after 'a surprising'."),
      ("sum", "'sum' refers to money or a total of numbers.")],
     "Uncountable nouns like 'rain' take 'amount of'.", "medium"),
    ("The engineer ___ designed the dam retired last year.", "who",
     [("which", "'which' refers to things, not people."),
      ("whom", "'whom' is objective, but the pronoun is the subject of 'designed'."),
      ("what", "'what' cannot introduce a clause describing a person here.")],
     "Use 'who' for people.", "easy"),
    ("The bridge ___ spans the gorge was finished in 1902.", "that",
     [("who", "'who' refers to people, not things."),
      ("whom", "'whom' refers to people and is objective."),
      ("what", "'what' cannot introduce a relative clause here.")],
     "Use 'that' or 'which' for things; 'who' is reserved for people.", "easy"),
    ("The crew could ___ see the buoy through the fog.", "hardly",
     [("not hardly", "'not hardly' is a double negative."),
      ("hardly not", "'hardly' is already negative; adding 'not' creates a double negative."),
      ("scarcely not", "'scarcely not' is a double negative.")],
     "'Hardly' is itself negative, so it is not paired with 'not'.", "medium"),
    ("The clinic does not have ___ appointments left this week.", "any",
     [("no", "'does not have no' is a double negative."),
      ("none", "'none' cannot modify 'appointments' here, and it doubles the negative."),
      ("no more of", "This is both a double negative and unidiomatic.")],
     "After a negative verb, use 'any', not 'no'.", "medium"),
    ("Nobody on the committee ___ the proposal before the vote.", "had read",
     [("hadn't read", "'Nobody ... hadn't' is a double negative."),
      ("had not never read", "'not never' is a double negative."),
      ("hadn't never read", "This stacks two negatives.")],
     "'Nobody' is already negative; the verb must stay positive.", "hard"),
    ("The new policy is quite different ___ the one it replaced.", "from",
     [("of", "'different of' is not idiomatic; 'different from' is the idiom."),
      ("against", "'different against' is not idiomatic."),
      ("with", "'different with' is not idiomatic.")],
     "'Different from' is the standard comparison idiom.", "medium"),
    ("Compared ___ last year's harvest, this year's is small.", "with",
     [("than", "'compared than' is not idiomatic."),
      ("of", "'compared of' is not idiomatic."),
      ("by", "'compared by' changes the meaning (who did the comparing).")],
     "'Compared with' (or 'compared to') is the idiom.", "medium"),
    ("The new sauce is superior ___ the old recipe in every way.", "to",
     [("than", "'superior' is not a comparative with 'than'; it takes 'to'."),
      ("over", "'superior over' is not idiomatic."),
      ("from", "'superior from' is not idiomatic.")],
     "'Superior to' and 'inferior to' take 'to'.", "hard"),
    ("The results differ sharply ___ those reported in 2019.", "from",
     [("than", "'differ than' is not idiomatic; 'differ from' is."),
      ("to", "'differ to' is not standard."),
      ("against", "'differ against' is not idiomatic.")],
     "'Differ from' is the idiom.", "hard"),
])

# (text, concise right answer, wordy wrong answers and, where one exists, a shorter one that
# breaks the sentence, a sentence that can follow)
_WORDY = [
    ("___ the storm, the ferry stayed in port.", "Because of",
     [("Due to the fact of", "This phrase is padded; 'because of' says the same thing in two words."),
      ("In light of the fact that there was", "Wordy and awkward."),
      ("On account of the reason of", "Redundant and unidiomatic."),
      ("Because", "'Because' needs a clause with a verb after it, not just 'the storm'.")],
     "The passengers slept in the terminal."),
    ("The committee will meet ___ to review the plan.", "tomorrow",
     [("at a later point in time tomorrow", "'At a later point in time' adds nothing to 'tomorrow'."),
      ("in the near future of tomorrow", "Padded and unidiomatic."),
      ("tomorrow at some point in time", "'At some point in time' is empty filler.")],
     "The room is already booked."),
    ("___ the trail is closed, hikers must use the ridge road.", "If",
     [("In the event that", "'In the event that' is a wordy substitute for 'if'."),
      ("Under circumstances in which", "Wordy and stiff."),
      ("Should it be the case that", "Padded phrasing for a simple condition.")],
     "It is two miles longer."),
    ("The library ___ its hours during exam week.", "extends",
     [("makes an extension of", "A noun phrase where a single verb does the job."),
      ("has a policy of extending", "Padded; the simple verb is clearer."),
      ("is in the practice of extending", "Wordy and indirect."),
      ("extend", "'extend' does not agree with the singular subject 'library'.")],
     "The doors then close at midnight."),
    ("The report ___ three risks.", "identifies",
     [("makes an identification of", "A padded noun phrase for a simple verb."),
      ("serves to identify", "'serves to' adds nothing."),
      ("is identifying the existence of", "Wordy and vague."),
      ("identify", "'identify' does not agree with the singular subject 'report'.")],
     "The first is the most serious."),
    ("___, the harvest was small.", "This year",
     [("At this point in time this year", "'At this point in time' is filler."),
      ("In the current year that we are in", "Redundant."),
      ("During the course of this present year", "Padded."),
      ("Year", "'Year' alone needs a word such as 'this' or 'last' before it.")],
     "The price of flour has risen."),
    ("The mayor spoke ___ about the budget.", "briefly",
     [("for a short period of time", "Six words where one adverb will do."),
      ("in a brief manner of speaking", "'Manner of speaking' is filler."),
      ("in a way that was brief", "Wordy."),
      ("brief", "'brief' is an adjective; an adverb is needed to describe how the mayor spoke.")],
     "Nobody asked a question."),
    ("The divers ___ the wreck twice a month.", "inspect",
     [("conduct an inspection of", "A padded noun phrase for a simple verb."),
      ("make it a point to carry out inspections of", "Wordy."),
      ("are responsible for the inspecting of", "Indirect and wordy."),
      ("look", "'look' needs 'at' before 'the wreck'.")],
     "Each dive takes forty minutes."),
    ("___ the price, the tickets sold out.", "Despite",
     [("In spite of the fact of", "'Despite' says it in one word."),
      ("Regardless of the fact that there was", "Wordy and ungrammatical here."),
      ("Notwithstanding the consideration of", "Stiff and padded."),
      ("Though", "'Though' needs a clause with a verb after it, not just 'the price'.")],
     "A second show was added."),
    ("The band ___ for two hours.", "rehearsed",
     [("held a rehearsal session lasting", "A padded noun phrase for a simple verb."),
      ("engaged in the activity of rehearsing", "Wordy."),
      ("did some rehearsing over a period of", "Vague and padded."),
      ("rehearse", "'rehearse' does not agree with the singular subject 'band'.")],
     "The neighbors did not complain."),
    ("The trail is closed ___ the winter.", "during",
     [("for the whole entire duration of", "'whole,' 'entire,' and 'duration' repeat one another."),
      ("throughout the full length of", "Wordy; one preposition does the job."),
      ("over the course of the time of", "'the course of' and 'the time of' are filler."),
      ("while", "'while' needs a clause with a verb after it, not just 'the winter'.")],
     "The gate opens again in April."),
    ("The museum ___ the painting in 1988.", "bought",
     [("made a purchase of", "A padded noun phrase for a simple verb."),
      ("went ahead and purchased", "'went ahead and' adds nothing."),
      ("completed the act of buying", "Wordy and indirect."),
      ("buyed", "'buyed' is not a word; the past tense of 'buy' is 'bought'.")],
     "It hangs in the east wing."),
    ("The council ___ the plan in May of last year.", "approved",
     [("gave its approval to", "Four words where one verb does the job."),
      ("came to a decision to approve", "Padded; the simple verb is clearer."),
      ("expressed its approval with regard to", "Wordy and indirect."),
      ("approve", "The past tense is needed for an action in May of last year.")],
     "Work began in the fall."),
    ("Visitors must register ___ entering the archive.", "before",
     [("prior to the time of", "'the time of' is filler."),
      ("in advance of the moment of", "Six words for 'before'."),
      ("at a time previous to", "Padded and stiff."),
      ("until", "'until entering' reverses the order: visitors register first and then go in.")],
     "The book lies on a table by the door."),
    ("The samples were stored in ice ___ the lab reopened.", "until",
     [("until such time as", "'such time as' is filler."),
      ("up to the point in time when", "Wordy; one word does the job."),
      ("for the period of time before", "Padded and indirect."),
      ("by", "'by' cannot introduce a clause such as 'the lab reopened'.")],
     "Not one of them was lost."),
]


@family(fill_in=True, small_space=True)
def ui_wordy(rng, difficulty):
    """Replace a padded phrase with the precise short form."""
    text, right, wrongs, after = rng.choice(_WORDY)
    # brevity is the idea tested, but the shortest choice must not simply be the right one
    brief = [w for w in wrongs if len(w[0]) < len(right)]
    must = brief if rng.random() < 0.4 else []
    correct = (right, f"Correct. '{right}' states the idea directly, without filler.")
    if difficulty != "easy" and not text.startswith("___"):
        text = rng.choice(["According to the newsletter, ", "As the notes show, ", "According to the article, "]) + low(text)
    if difficulty == "hard":
        text = f"{text} {after}"
    stem = rng.choice(["Which choice states the idea directly and fits the grammar of the sentence?",
                       "Which choice completes the sentence correctly and without extra words?"])
    return build(rng, fill(text, stem), correct, must, pool=wrongs, subskill="precision_redundancy",
                 explanation=("Prefer the direct word or phrase; padding such as 'due to the fact that' adds length, not "
                              "meaning. The word still has to fit the grammar: the shortest choice is not always right."),
                 tags=["usage", "wordiness", "concision"], est=45)


# (a person or a thing, what the clause says of it, which word opens the clause)
_WHO_THAT = [
    ("the engineer", "designed the dam", "who"), ("the violinist", "won the audition", "who"), ("the baker", "opened the second shop", "who"),
    ("the guide", "led us through the caves", "who"), ("the historian", "cataloged the letters", "who"),
    ("the engineer", "the council hired", "whom"), ("the violinist", "the judges chose", "whom"), ("the baker", "the whole town knows", "whom"),
    ("the guide", "our group trusted", "whom"), ("the pilot", "the reporters admired", "whom"),
    ("the engineer", "design saved the dam", "whose"), ("the violinist", "solo won the audition", "whose"), ("the baker", "second shop opened in May", "whose"),
    ("the guide", "maps show every cave", "whose"), ("the historian", "letters fill two shelves", "whose"), ("the pilot", "log survived the crash", "whose"),
    ("the bridge", "spans the gorge", "which"), ("the recipe", "calls for rye flour", "which"), ("the mural", "covers the north wall", "which"),
    ("the ferry", "crosses to the island", "which"), ("the telescope", "sits on the plateau", "which"),
]


@family(fill_in=True)
def ui_who_that(rng, difficulty):
    """who, whom, whose, which: the same four words, one context for each."""
    want = rng.choice(["who", "whom", "whose", "which"] if difficulty != "easy" else ["who", "whose", "which"])
    noun, act, _ = rng.choice([x for x in _WHO_THAT if x[2] == want])
    name = rng.choice(NAMES)
    comma = "," if want == "which" else ""
    text = rng.choice([f"{name} photographed {noun}{comma} ___ {act}.", f"Everyone remembers {noun}{comma} ___ {act}.",
                       f"The article describes {noun}{comma} ___ {act}."])
    rule = {"who": f"'{cap(noun)}' is a person and the subject of the clause, so the word is 'who'.",
            "whom": "The clause has a subject of its own, and the person is its object, so the word is 'whom'.",
            "whose": f"The noun after the blank belongs to {noun}, so the word is the possessive 'whose'.",
            "which": f"'{cap(noun)}' is a thing, so the clause begins with 'which'."}[want]
    why = {"who": "'who' is a subject and refers to people.", "whom": "'whom' is an object and refers to people.",
           "whose": "'whose' shows ownership of the noun after it.", "which": "'which' refers to things."}
    if difficulty != "easy":
        text = rng.choice(["As it happens, ", "By all accounts, ", "In the end, "]) + soft_low(text)
    if difficulty == "hard":
        text = text + " " + rng.choice(["The story is well known.", "Few people know the details.", "The full account is in the library."])
    return build(rng, fill(text, _stem(rng)), (want, f"Correct. {rule}"), [(w, f"{n} {rule}") for w, n in why.items() if w != want], subskill="confused_words",
                 explanation=rule, tags=["usage", "who-that"])


_CMP_PREP = [
    ("The study compares the new vaccine ___ the older formula.", "with", ["than", "of", "by"]),
    ("The guide contrasted the limestone caves ___ the lava tubes to the south.", "with", ["than", "of", "by"]),
    ("Her second novel differs ___ her first in almost every way.", "from", ["than", "of", "against"]),
    ("The committee weighed the new plan ___ the old one for a month.", "against", ["than", "to", "from"]),
    ("The lab contrasted the morning samples ___ those taken at dusk.", "with", ["than", "of", "by"]),
    ("The new schedule varies ___ the old one only on Fridays.", "from", ["than", "to", "of"]),
    ("The copy is identical ___ the original in every detail.", "to", ["of", "than", "as"]),
    ("The brick oven is superior ___ the gas oven for bread.", "to", ["than", "from", "against"]),
    ("The valley's climate is similar ___ that of the coast.", "to", ["with", "than", "as"]),
    ("Nothing in the archive is comparable ___ the 1890 letters.", "to", ["than", "of", "from"]),
    ("The new route is preferable ___ the old one in winter.", "to", ["than", "of", "from"]),
    ("The sketch bears little resemblance ___ the finished mural.", "to", ["with", "of", "than"]),
    ("Measured ___ last year's total, the harvest was small.", "against", ["than", "to", "of"]),
    ("The reviewer compared the sequel ___ the first film.", "with", ["than", "of", "from"]),
    ("The bill is separate ___ the plan approved in May.", "from", ["than", "to", "of"]),
]


@family(fill_in=True)
def ui_compare_prep(rng, difficulty):
    """Prepositions after verbs and adjectives of comparison."""
    text, right, wrongs = rng.choice(_CMP_PREP)
    correct = (right, f"Correct. This expression of comparison takes '{right}'.")
    ds = [(w, f"'{w}' does not form the standard comparison idiom here.") for w in wrongs]
    if difficulty != "easy":
        text = rng.choice(["According to the report, ", "As the guide explained, ", "In short, "]) + low(text)
    if difficulty == "hard":
        text = text + " " + rng.choice(["The difference is striking.", "Few would disagree.", "The point is rarely disputed."])
    return build(rng, fill(text, _stem(rng)), correct, ds, subskill="idiomatic_prepositions",
                 explanation="Comparison words carry fixed prepositions: compare with, differ from, identical to, superior to.",
                 tags=["usage", "idiom", "comparison-preposition"])


_AGREE = "The verb does not agree with its subject."
# (text, right, [wrong or (wrong, rationale), ...]); a plain string is a double negative. Several
# rows have a shorter wrong option that breaks the sentence in another way.
_DOUBLE_NEG = [
    ("The crew ___ the buoy through the fog.", "could hardly see",
     ["couldn't hardly see", "could not hardly see", "not hardly saw",
      ("could hard see", "'hard' cannot stand for 'hardly': the sentence needs the adverb that means 'almost not'.")],
     "The horn on the pier guided them in."),
    ("The clinic ___ appointments left this week.", "doesn't have any",
     ["doesn't have no", "doesn't have none", "hasn't got no", ("don't have any", _AGREE)],
     "The next opening is on Monday."),
    ("{N} ___ to the island.", "has never been",
     ["hasn't never been", "has not never been", "never hasn't been",
      ("never been", "The helping verb 'has' is missing.")],
     "The ferry costs forty dollars."),
    ("There ___ left in the hall by midnight.", "was scarcely anyone",
     ["wasn't scarcely anyone", "wasn't no one", "wasn't hardly no one", "was not scarcely no one"],
     "The band was still playing."),
    ("The guide ___ about the closed trail.", "said nothing",
     ["didn't say nothing", "never said nothing", "said not nothing",
      ("say nothing", _AGREE)],
     "The group found out at the gate."),
    ("The mayor ___ about the budget.", "didn't say anything",
     ["didn't say nothing", "never said nothing", "didn't say not a thing",
      ("don't say anything", _AGREE)],
     "The reporters had come for little else."),
    ("We ___ the key anywhere.", "couldn't find",
     ["couldn't never find", "couldn't hardly not find", "didn't never find",
      ("not find", "The helping verb is missing.")],
     "It was in the lock."),
    ("The ferry ___ late in winter.", "rarely runs",
     ["doesn't rarely run", "rarely doesn't never run", "don't rarely run", ("rarely run", _AGREE)],
     "Sailors keep the channel free of ice."),
    ("The first letter was read aloud in class, but ___ the second one.", "nobody had seen",
     ["nobody hadn't seen", "nobody hadn't never seen", "not nobody had seen",
      ("nobody seen", "The helping verb 'had' is missing.")],
     "It is still in its envelope."),
    ("The valley ___ rain all summer.", "got hardly any",
     ["didn't get hardly any", "got hardly no", "didn't get no", "hadn't got hardly any"],
     "The wells held out until October."),
    ("The bakery ___ flour left by noon on Saturday.", "had barely any",
     ["hadn't barely any", "had barely no", "didn't have barely any", "hadn't no"],
     "The oven was cold by one."),
    ("{N} ___ a word during the meeting.", "scarcely said",
     ["didn't scarcely say", "scarcely didn't say", "never scarcely said", ("scarcely say", _AGREE)],
     "The minutes list only one question."),
    ("The old radio in the kitchen ___ anymore.", "doesn't work",
     ["doesn't hardly work", "doesn't never work", "don't never work", ("don't work", _AGREE)],
     "Nobody has the heart to throw it out."),
    ("Climbers who leave late ___ the summit before noon.", "seldom reach",
     ["don't seldom reach", "don't never reach", "seldom don't reach",
      ("not reach", "The helping verb is missing.")],
     "The snow is soft by then."),
]


@family(fill_in=True)
def ui_double_negative(rng, difficulty):
    """Avoid double negatives (hardly, never, any vs. no)."""
    text, right, wrongs, after = rng.choice(_DOUBLE_NEG)
    name = rng.choice(NAMES)
    text = text.format(N=name)
    correct = (right, "Correct. A single negative expresses the meaning; adding another would cancel or muddle it.")
    pool = [(w, f"'{w}' is a double negative.") if isinstance(w, str) else w for w in wrongs]
    if difficulty != "easy":
        text = rng.choice(["As it turned out, ", "By all accounts, ", "In short, "]) + soft_low(text)
    if difficulty == "hard":
        text = f"{text} {after}"
    return build(rng, fill(text, rng.choice(_ACT_STEMS[:2])), correct, [], pool=pool, subskill="confused_words",
                 explanation=("Words like 'hardly', 'never', and 'nobody' are already negative; pair them with "
                              "positive forms ('any', 'anything'), not with 'no' or 'not'."),
                 tags=["usage", "double-negative"])


_NUM_AMT = [
    ("The ___ of visitors doubled after the bridge opened.", "number", "visitors", "The hotel had to hire more cooks."),
    ("A large ___ of sand washed onto the road overnight.", "amount", "sand", "Plows were sent out at six."),
    ("The ___ of applicants surprised the committee.", "number", "applicants", "There was only one position."),
    ("The ___ of water in the reservoir fell by a third.", "amount", "water", "The old church tower came into view."),
    ("The ___ of coins found under the floor surprised everyone.", "number", "coins", "The oldest was from 1712."),
    ("The ___ of sunlight the garden receives varies by season.", "amount", "sunlight", "The roses are planted along the south wall."),
    ("The ___ of bridges in the county has not changed since 1950.", "number", "bridges", "Most of them are made of stone."),
    ("The ___ of flour in the recipe can be halved.", "amount", "flour", "The cake will be flatter but richer."),
    ("The ___ of volunteers grew every year.", "number", "volunteers", "The kitchen had to be enlarged."),
    ("A surprising ___ of rain fell in a single afternoon.", "amount", "rain", "The gutters overflowed."),
    ("The ___ of ferries crossing each day doubled in summer.", "number", "ferries", "A second dock was built."),
    ("The ___ of honey from the hives varies with the weather.", "amount", "honey", "The best year was 2016."),
    ("A record ___ of kites filled the sky on Saturday.", "number", "kites", "The largest needed six people to hold it."),
    ("The ___ of gravel needed for the path surprised the crew.", "amount", "gravel", "Four trucks were not enough."),
    ("The ___ of letters in the archive exceeds ninety thousand.", "number", "letters", "Only a third of them have been read."),
    ("The ___ of snow on the ridge is measured every morning.", "amount", "snow", "The ski patrol depends on it."),
]


_NUM_AMT_WHY = {"number": "'number' goes with things that are counted", "amount": "'amount' goes with what is measured as a whole",
                "degree": "'degree' speaks of how strong or how hot something is", "sum": "'sum' speaks of money or of an addition"}


@family(fill_in=True)
def ui_number_amount(rng, difficulty):
    """number (countable) vs. amount (measured)."""
    text, right, noun, after = rng.choice(_NUM_AMT)
    countable = right == "number"
    correct = (right, f"Correct. '{noun}' is {'counted' if countable else 'measured, not counted'}, so '{right}' is the word.")
    ds = [(w, f"{cap(why)}, and '{noun}' is {'counted' if countable else 'measured as a whole'}.") for w, why in _NUM_AMT_WHY.items() if w != right]
    if difficulty != "easy":
        # (no "Last year, ": several sentences are in the present tense)
        text = rng.choice(["According to the report, ", "As the newsletter notes, "]) + low(text)
    if difficulty == "hard":
        text = f"{text} {after}"
    return build(rng, fill(text, _stem(rng)), correct, ds, subskill="confused_words",
                 explanation="'Number' goes with things you count; 'amount' goes with things you measure.",
                 tags=["usage", "number-amount"])


FAMILIES = {
    "usage_idioms": {
        "easy": [ui_confused, ui_preposition, ui_comparative, ui_redundancy, ui_passage,
                 ui_who_that, ui_number_amount, ui_wordy],
        "medium": [ui_confused, ui_preposition, ui_comparative, ui_precision, ui_redundancy, ui_prep_passage, ui_passage,
                   ui_who_that, ui_number_amount, ui_compare_prep, ui_double_negative, ui_wordy],
        "hard": [ui_confused, ui_preposition, ui_precision, ui_comparative, ui_redundancy, ui_prep_passage, ui_passage,
                 ui_compare_prep, ui_double_negative, ui_wordy, ui_number_amount],
    },
}


def gen_usage_idioms(rng: random.Random, difficulty: str = "medium"):
    return dispatch(FAMILIES["usage_idioms"], rng, difficulty)
