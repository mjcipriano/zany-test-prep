"""Original SAT/ACT-style Reading & Writing question generators.

Three kinds of content live here:
  * Combinatorial conventions (sentence boundaries, subject-verb agreement,
    punctuation, pronoun case, modifiers) and transitions — every skill is a
    *family table* (see registry.py): several recognizable question forms per
    difficulty, each built from clause/noun pools so items are unique and have
    exactly one defensible answer.
  * Legacy dispatchers (gen_sva, gen_boundaries, ...) that pick a random family
    so the current orchestrator keeps working until it switches to FAMILIES.
  * Authored pools (concision, rhetorical synthesis, transitions pool).

Fill-in convention: a family whose choices fill a blank builds its prompt as
"<text with exactly one ___>\\n\\n<instruction stem>" and is marked
``fn.fill_in = True``; families whose options are whole sentences/clauses are
marked ``fn.fill_in = False`` and never contain ``___``.

Reading-comprehension items live in passages.py.
"""
from __future__ import annotations

import random
import re
from itertools import combinations

from . import util
from .util import mc, shuffle_with_correct

NAMES = ["Maya", "Liam", "Aria", "Noah", "Priya", "Diego", "Ivy", "Omar",
         "Lena", "Theo", "Zoe", "Caleb", "Nina", "Ravi", "Sora", "Jonas",
         "Elena", "Marcus", "Yuki", "Tariq", "Amara", "Felix", "Hana", "Mateo",
         "Nadia", "Oscar", "Rosa", "Samir", "Tessa", "Victor", "Wren", "Idris",
         "Leila", "Bruno", "Chloe", "Dmitri", "Esme", "Gavin", "Imani", "Kenji"]

# Pronoun sets keyed by a name: (subject, object, possessive, reflexive)
_FEM = {"Maya", "Aria", "Priya", "Ivy", "Lena", "Zoe", "Nina", "Sora", "Elena",
        "Amara", "Hana", "Nadia", "Rosa", "Tessa", "Wren", "Leila", "Chloe",
        "Esme", "Imani", "Yuki"}


def pron(name):
    return ("she", "her", "her", "herself") if name in _FEM else ("he", "him", "his", "himself")


CONV_STEMS = [
    "Which choice completes the text so that it conforms to the conventions of "
    "Standard English?",
    "Which choice completes the sentence so that it conforms to the conventions "
    "of standard English?",
    "Which choice best completes the text in keeping with the conventions of "
    "Standard English?",
]


def conv_stem(rng):
    return rng.choice(CONV_STEMS)


def cap(s: str) -> str:
    return s[0].upper() + s[1:] if s else s


def low(s: str) -> str:
    return s[0].lower() + s[1:] if s else s


def soft_low(s: str) -> str:
    """Lowercase the first letter unless the text opens with a proper name."""
    first = s.split()[0].strip(",.'") if s.strip() else ""
    return s if first in NAMES else low(s)


def fill(text: str, stem: str) -> str:
    """Prompt for a blank-filling item (one ___, stem on its own paragraph)."""
    assert text.count("___") == 1, text
    return f"{text}\n\n{stem}"


def family(fill_in: bool, small_space: bool = False):
    """Decorator stamping the family-contract attributes on a family fn."""
    def deco(fn):
        fn.fill_in = fill_in
        fn.small_space = small_space
        return fn
    return deco


def by_length(rng, right, must, pool, n=None):
    """Choose the wrong options so that the length of the right one says nothing.

    ``must`` (the trap the question is about) is always offered; the rest come from
    ``pool``. Every choice of the rest makes the right answer the shortest option, the
    longest one, or neither; the outcome is drawn first, in the proportions 1 : 1 : 2
    that chance gives four options, from the outcomes this question allows, and then one
    of the choices that gives it. Both lists hold (text, rationale) pairs; a pool entry may
    carry a third item, the name of its idea, and two wordings of one idea are never
    offered together. Write the pool with options shorter *and* longer than the right
    answer, all of them plainly wrong.
    """
    n = (util.OPTION_COUNT - 1) if n is None else n
    seen = {right.strip()}
    keep, spare = [], []
    idea = {}
    for source, out in ((must, keep), (pool, spare)):
        for text, why, *name in source:
            if text.strip() not in seen:
                seen.add(text.strip())
                out.append((text, why))
                idea[text] = name[0] if name else text
    need = min(n - len(keep), len({idea[t] for t, _ in spare}))
    if need <= 0:
        return keep
    outcomes = {"shortest": [], "longest": [], "neither": []}
    for rest in combinations(spare, need):
        if len({idea[t] for t, _ in rest}) < need:
            continue
        lens = [len(t) for t, _ in (*keep, *rest)]
        outcomes["shortest" if len(right) < min(lens) else
                 "longest" if len(right) > max(lens) else "neither"].append(rest)
    names = [k for k, v in outcomes.items() if v]
    outcome = rng.choices(names, weights=[2 if k == "neither" else 1 for k in names])[0]
    return keep + list(rng.choice(outcomes[outcome]))


def build(rng, prompt, correct, distractors, *, subskill, explanation, tags,
          est=45, qtype="grammar_editing", stimulus=None, pool=()):
    """Shuffle (correct, rationale) with [(text, rationale)...] into an MC body.
    Distractors that duplicate the key or each other are dropped (the family
    pools are written so at least three survive). With a ``pool``, ``distractors``
    are always offered and the rest are drawn from the pool by ``by_length``."""
    if pool:
        distractors = by_length(rng, correct[0], distractors, pool)
    seen = {correct[0].strip()}
    clean = []
    for t, r in distractors:
        if t.strip() in seen:
            continue
        seen.add(t.strip())
        clean.append((t, r))
    assert len(clean) >= 3, (prompt, correct, distractors)
    options, ci, rats = shuffle_with_correct(rng, correct, clean[:4])
    return mc(prompt, options, ci, rats, subskill=subskill, qtype=qtype,
              explanation=explanation, tags=tags, est=est, stimulus=stimulus)


def dispatch(table, rng, difficulty):
    """Legacy entry point: run a random family of ``table`` for ``difficulty``."""
    from . import registry
    fns = table.get(difficulty) or table["medium"]
    return registry.run_family(rng.choice(fns), rng, difficulty)


# =========================================================================== #
# SUBJECT-VERB AGREEMENT
# =========================================================================== #
# Verb forms: (singular, plural, past, -ing, tail) split by subject category so
# Verb forms: (singular, plural, past, -ing, rest of the sentence). Every subject below names
# the predicates that make sense for it, so no bouquet "belongs to the county".
_SVA_VERBS_T = {
    "attract": ("attracts", "attract", "attracted", "attracting", "visitors from other towns"),
    "praise": ("draws", "draw", "drew", "drawing", "steady praise"),
    "repair": ("needs", "need", "needed", "needing", "repair"),
    "county": ("belongs", "belong", "belonged", "belonging", "to the county"),
    "puzzle": ("puzzles", "puzzle", "puzzled", "puzzling", "the new staff"),
    "dust": ("gathers", "gather", "gathered", "gathering", "dust in the storeroom"),
    "grow": ("grows", "grow", "grew", "growing", "longer every month"),
    "change": ("changes", "change", "changed", "changing", "too often"),
    "brighten": ("brightens", "brighten", "brightened", "brightening", "the front desk"),
    "sound": ("carries", "carry", "carried", "carrying", "across the valley"),
    "wake": ("wakes", "wake", "woke", "waking", "the whole street"),
    "support": ("supports", "support", "supported", "supporting", "the original theory"),
    "hold": ("holds", "hold", "held", "holding", "books in eleven languages"),
    "rattle": ("rattles", "rattle", "rattled", "rattling", "in the wind"),
    "come": ("comes", "come", "came", "coming", "from local farms"),
    "lead": ("leads", "lead", "led", "leading", "to a small lake"),
    "rise": ("rises", "rise", "rose", "rising", "faster than wages"),
    "fill": ("fills", "fill", "filled", "filling", "three thick volumes"),
    "hang": ("hangs", "hang", "hung", "hanging", "behind the desk"),
    "shade": ("shades", "shade", "shaded", "shading", "the whole yard"),
    "scrape": ("scrapes", "scrape", "scraped", "scraping", "the roof"),
    "show": ("shows", "show", "showed", "showing", "the town before the flood"),
    "ferry": ("carries", "carry", "carried", "carrying", "trucks and bicycles"),
    "fail": ("fails", "fail", "failed", "failing", "in cold weather"),
    "smell": ("smells", "smell", "smelled", "smelling", "of fresh paint"),
    "cover": ("appears", "appear", "appeared", "appearing", "on the back cover"),
    "cloudy": ("works", "work", "worked", "working", "even on cloudy days"),
    "boxes": ("arrives", "arrive", "arrived", "arriving", "in padded boxes"),
    "flicker": ("flickers", "flicker", "flickered", "flickering", "in high winds"),
    "outside": ("comes", "come", "came", "coming", "from outside the city"),
    # people
    "city": ("works", "work", "worked", "working", "with three other cities"),
    "train": ("trains", "train", "trained", "training", "new volunteers"),
    "meet": ("meets", "meet", "met", "meeting", "in the town hall"),
    "write": ("writes", "write", "wrote", "writing", "a weekly column"),
    "speak": ("speaks", "speak", "spoke", "speaking", "at local schools"),
    "share": ("shares", "share", "shared", "sharing", "an office near the harbor"),
    "practice": ("practices", "practice", "practiced", "practicing", "in the old gym"),
    "expect": ("expects", "expect", "expected", "expecting", "a busy week"),
    "deserve": ("deserves", "deserve", "deserved", "deserving", "more credit"),
    "letters": ("receives", "receive", "received", "receiving", "letters from readers"),
    "notices": ("receives", "receive", "received", "receiving", "a weekly schedule"),
    "door": ("arrives", "arrive", "arrived", "arriving", "by the side door"),
}


_SVA_ANYONE = ["meet", "speak", "expect", "deserve", "notices", "door"]       # true of any group of people


_BE = ("is", "are", "was", "being")


# (subject phrase, is_plural, predicates) — the noun nearest the blank is the
# opposite number from the head noun, which is the whole point of the trap.
_SVA_OF = [
    ("The collection of rare coins", False, ["attract", "praise", "county"]),
    ("The list of approved vendors", False, ["grow", "change", "puzzle"]),
    ("The box of old photographs", False, ["dust", "county", "puzzle"]),
    ("The team of researchers", False, ["city", "train", "meet"]),
    ("The set of instructions", False, ["puzzle", "change"]),
    ("A bouquet of fresh flowers", False, ["brighten"]),
    ("The leader of the expeditions", False, ["write", "speak", "train"]),
    ("The sound of the church bells", False, ["sound", "wake"]),
    ("The captain of the rowers", False, ["train", "speak", "practice"]),
    ("The author of the essays", False, ["write", "speak", "letters"]),
    ("The results of the experiment", True, ["puzzle", "support"]),
    ("The shelves near the entrance", True, ["hold", "repair"]),
    ("The players on the team", True, ["practice", "meet"]),
    ("The paintings in the gallery", True, ["attract", "praise", "county"]),
    ("The windows of the old house", True, ["repair", "rattle"]),
    ("The ingredients in the sauce", True, ["come"]),
    ("The editors of the magazine", True, ["meet", "city", "letters"]),
    ("The trails through the forest", True, ["attract", "lead", "repair"]),
    ("The nurses on the night shift", True, ["share", "train", "meet"]),
    ("The founders of the company", True, ["share", "speak", "city"]),
    ("The price of the tickets", False, ["rise", "puzzle"]), ("The flavor of the peppers", False, ["praise", "change"]),
    ("The history of the islands", False, ["fill"]), ("The manager of the stores", False, ["train", "meet"]),
    ("The spokesperson for the unions", False, ["speak", "write", "meet"]), ("The pilot of the gliders", False, ["train", "speak"]),
    ("The keys to the cabinet", True, ["hang"]), ("The branches of the old oak", True, ["shade", "scrape"]),
    ("The members of the council", True, ["meet", "letters", "city"]), ("The guards at the gate", True, ["share", "train"]),
    ("The photographs in the album", True, ["show", "puzzle"]), ("The ferries across the bay", True, ["ferry", "attract"]),
]
_SVA_INTER_MED = ["according to the report", "in most years", "as a rule",
                  "for better or worse", "at least on paper", "in the curator's view"]
_SVA_INTER_HARD = [
    "along with several related items noted earlier",
    "unlike the examples discussed in the previous chapter",
    "despite what the introduction seemed to promise",
    "which the committee reviewed at length last spring",
    "much to the surprise of the visiting inspectors",
    "together with the notes that accompanied the original donation",
]
_SVA_INTER_HARD_P = [           # ... and for people
    "together with a colleague from the coast",
    "unlike the visitors who came the week before",
    "despite what the newspaper had predicted",
    "along with two assistants from the main office",
    "much to the surprise of the visiting inspectors",
]
# Past participles that differ from the simple past (the verb rows carry the past only).
_PP = {"spoke": "spoken", "drew": "drawn", "grew": "grown", "began": "begun", "fell": "fallen",
       "took": "taken", "became": "become", "woke": "woken", "came": "come", "rose": "risen", "showed": "shown",
       "wrote": "written", "bore": "borne", "lay": "lain", "oversaw": "overseen", "ran": "run"}
# Verbs that name a state: "is belonging" is wrong for two reasons, so it is not offered.
_STATIVE = {"belong", "seem", "need", "deserve", "prefer", "appear", "remain", "hold", "include", "require",
            "own", "contain", "expect", "support", "show", "smell", "demand", "lead", "come", "be"}


# A time cue fixes the tense, so that two of the wrong verbs can have the right number: with
# every wrong verb of the other number, the right one could be found as the odd one out.
_SVA_CUES = {"now": ["These days", "Nowadays"], "then": ["In 1995", "Last summer", "A decade ago"],
             "since": ["since 2019", "since last spring", "since the renovation"]}


def _agree(rng, sentence, plural, verbs, kinds=("plain", "now", "then", "since"), cue=None):
    """A sentence whose verb must fit the number of its subject and, where the sentence has a
    time cue, its time: (text, (right, why), wrong options, pool, explanation of the tense).

    plain  no cue: one finite verb of the other number, and forms that are not finite
    now    "These days, ...": attracts / attract / was attracting / were attracting
    then   "Last summer, ...": the same four verbs, the past ones right
    since  "... since 2019": has attracted / have attracted / attracts / attract
    ``cue`` None: a cue is drawn and added; otherwise the sentence already holds one."""
    sing, plur, past, ing = verbs[:4]
    be = sing == "is"
    pp = "been" if be else _PP.get(past, past)
    if plur in _STATIVE:
        kinds = [k for k in kinds if k in ("plain", "since")] or ["plain"]
    kind = rng.choice(kinds)
    num, anti = ("plural", "singular") if plural else ("singular", "plural")
    simple = (plur, sing) if plural else (sing, plur)                      # (right number, other number)
    perfect = (f"have {pp}", f"has {pp}") if plural else (f"has {pp}", f"have {pp}")
    past_be = ("were", "was") if plural else ("was", "were")
    past_ = past_be if be else tuple(f"{b} {ing}" for b in past_be)
    right, wrong, other = {"plain": (simple[0], simple[1], ()), "now": (*simple, past_), "then": (*past_, simple),
                           "since": (*perfect, simple)}[kind]
    if cue is None and kind != "plain":
        cue = rng.choice(["Today", "These days"]) if be and kind == "now" else rng.choice(_SVA_CUES[kind])
        if kind == "since":
            sentence = sentence.replace("{s}", f" {cue}") if "{s}" in sentence else f"{sentence[:-1]} {cue}."
        else:
            sentence = f"{cue}, {soft_low(sentence)}"
    text = sentence.replace("{s}", "")
    clash = f"Agreement error: '{wrong}' is {anti}, but the subject is {num}."
    if kind == "plain":
        ds = [(wrong, clash)]
        pool = [(ing, "An -ing form alone cannot serve as the main verb of the sentence."),
                (f"to {'be' if be else plur}", "An infinitive cannot serve as the main verb here."),
                (f"having {pp}", "'having' plus a participle cannot serve as the main verb.")]
        if not re.match(r"(There|Across|Inside|Next|Among|Beneath|At|On|Above|Along) ", text) and not re.search(r"(who|that) ___", text):
            pool.append((f"that {right}", f"'that' turns the rest into a description of the subject, and the sentence is "
                                          "left without a main verb."))
        return text, (right, f"Correct. The subject is {num}, so the verb must be '{right}'."), ds, pool, ""
    time = {"now": f"'{cue}' sets the sentence in the present", "then": f"'{cue}' sets the sentence in the past",
            "since": f"'{cue}' marks a period that reaches the present"}[kind]
    ds = [(wrong, clash),
          (other[0], f"The number is right, but {time}, and '{other[0]}' does not fit that time."),
          (other[1], f"Wrong number and wrong time: the subject is {num}, and {time}.")]
    return text, (right, f"Correct. The subject is {num}, and {time}: '{right}'."), ds, (), f" {time[0]}{time[1:]}."


@family(fill_in=True)
def sva_of_phrase(rng, difficulty):
    """Head noun + 'of' phrase whose nearer noun has the opposite number."""
    subj, plural, preds = rng.choice(_SVA_OF)
    pred = rng.choice(preds)
    verbs = _SVA_VERBS_T[pred]
    people = pred in ("city", "train", "meet", "write", "speak", "share", "practice", "letters")
    mid = {"easy": "", "medium": f", {rng.choice(_SVA_INTER_MED)},",
           "hard": f", {rng.choice(_SVA_INTER_HARD_P if people else _SVA_INTER_HARD)},"}[difficulty]
    text, correct, ds, pool, when = _agree(rng, f"{subj}{mid} ___ {verbs[4]}.", plural, verbs)
    head = subj.split(" of ")[0] if " of " in subj else " ".join(subj.split()[:2])
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=(f"The verb agrees with the head of the subject ('{head}'), "
                              f"not with the noun closest to it, so '{correct[0]}' is correct.{when}"),
                 tags=["conventions", "agreement"])


_SVA_PAIRS_P = [("the director", "the actors"), ("the coach", "the players"),
                ("the chef", "the servers"), ("the editor", "the reporters"),
                ("the mayor", "the council members"), ("the guide", "the hikers")]
_SVA_PAIRS_T = [("the bridge", "the tunnels", ["repair", "attract", "county"]), ("the mural", "the sculptures", ["attract", "praise", "county"]),
                ("the engine", "the brakes", ["repair", "fail"]), ("the lobby", "the hallways", ["repair", "smell"]),
                ("the recipe", "the photographs", ["cover", "praise"]), ("the budget", "the schedules", ["change", "puzzle"])]


def _sva_pair(rng):
    """(singular subject, plural subject, verb forms) for a pair of people or of things."""
    if rng.random() < 0.5:
        return (*rng.choice(_SVA_PAIRS_P), _SVA_VERBS_T[rng.choice(_SVA_ANYONE)])
    a, b, preds = rng.choice(_SVA_PAIRS_T)
    return a, b, _SVA_VERBS_T[rng.choice(preds)]


@family(fill_in=True)
def sva_compound(rng, difficulty):
    """Compound subjects: and (plural), or/nor (nearer noun), as well as (first)."""
    a, b, verbs = _sva_pair(rng)
    kinds = {"easy": ["and", "and", "or_near_plural", "or_near_sing", "or_near_sing"],
             "medium": ["or_near_plural", "or_near_sing", "nor", "with"],
             "hard": ["as_well_as", "nor_sing", "or_near_sing", "nor"]}[difficulty]
    kind = rng.choice(kinds)
    if kind == "and":
        subj = f"{cap(a)} and {b}"
        plural, rule = True, "two subjects joined by 'and' form a plural subject"
    elif kind == "or_near_plural":
        subj = f"{cap(a)} or {b}"
        plural, rule = True, "with 'or' the verb agrees with the nearer subject, which is plural"
    elif kind == "or_near_sing":
        subj = f"{cap(b)} or {a}"
        plural, rule = False, "with 'or' the verb agrees with the nearer subject, which is singular"
    elif kind == "nor":
        subj = f"Neither {a} nor {b}"
        plural, rule = True, "with 'neither...nor' the verb agrees with the nearer subject, which is plural"
    elif kind == "nor_sing":
        subj = f"Neither {b} nor {a}"
        plural, rule = False, "with 'neither...nor' the verb agrees with the nearer subject, which is singular"
    else:
        link = "together with" if kind == "with" else "as well as"
        first, second = (b, a) if rng.random() < 0.4 else (a, b)
        subj = f"{cap(first)}, {link} {second},"
        plural = first == b
        rule = (f"'{link}' does not make a compound subject, so the verb "
                f"agrees with the first subject, which is {'plural' if plural else 'singular'}")
    text, correct, ds, pool, when = _agree(rng, f"{subj} ___ {verbs[4]}.", plural, verbs)
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=f"Here {rule}, so '{correct[0]}' is correct.{when}",
                 tags=["conventions", "agreement", "compound-subject"])


# Left out on purpose because careful writers disagree about the verb: "neither of the" and
# "either of the" (a plural verb is common after the plural noun), "none of the", and
# "more than one of the". See docs/fact-checks/v320-grammar.md.
_SVA_INDEF = {
    "easy": [("Each of the", False), ("Everyone", False), ("Every one of the", False),
             ("Several of the", True), ("Both of the", True), ("Many of the", True)],
    "medium": [("Just one of the", False), ("Few of the", True), ("One of the", False),
               ("A few of the", True), ("Each of the", False), ("Most of the", True)],
    "hard": [("A number of the", True), ("The number of", False), ("Not one of the", False),
             ("Only one of the", False), ("A majority of the", True), ("Quite a few of the", True)],
}


_SVA_GROUPS = [("new employees", _SVA_ANYONE), ("visiting scholars", _SVA_ANYONE), ("student volunteers", _SVA_ANYONE),
               ("festival musicians", _SVA_ANYONE), ("junior architects", _SVA_ANYONE), ("exchange students", _SVA_ANYONE),
               ("proposals", ["outside", "puzzle"]), ("old manuscripts", ["attract", "puzzle", "county"]),
               ("wooden bridges", ["attract", "repair", "county"]), ("solar panels", ["cloudy", "repair"]),
               ("sample jars", ["boxes"]), ("harbor lamps", ["flicker", "repair"])]


_SVA_INDEF_RULE = {
    "Each of the": "'each' is singular even when it is followed by a plural noun",
    "Everyone": "'everyone' is singular",
    "Every one of the": "'every one' is singular",
    "Several of the": "'several' is plural",
    "Both of the": "'both' is plural",
    "Many of the": "'many' is plural",
    "Just one of the": "'one' is singular; the plural noun after 'of' is not the subject",
    "One of the": "'one' is singular; the plural noun after 'of' is not the subject",
    "Few of the": "'few' is plural",
    "A few of the": "'a few' is plural",
    "Most of the": "'most' takes the number of the noun it refers to, which is plural here",
    "A number of the": "'a number of' means 'several' and is plural",
    "The number of": "'the number of' names a single quantity and is singular",
    "Not one of the": "'not one' is singular",
    "Only one of the": "'only one' is singular",
    "A majority of the": "'a majority of' takes the number of the following plural noun",
    "Quite a few of the": "'quite a few' means 'many' and is plural",
}


@family(fill_in=True)
def sva_indefinite(rng, difficulty):
    """Indefinite pronouns and quantity phrases (each, several, a number of)."""
    quant, plural = rng.choice(_SVA_INDEF[difficulty])
    group, preds = rng.choice(_SVA_GROUPS)
    verbs = _SVA_VERBS_T[rng.choice(preds)]
    if quant == "Everyone":
        group = rng.choice(["on the night shift", "in the brass section", "at the front desk", "from the harbor office"])
        verbs = _SVA_VERBS_T[rng.choice(_SVA_ANYONE)]
    if quant == "The number of":
        verbs = rng.choice([("grows", "grow", "grew", "growing", "faster than anyone expected"),
                            ("surprises", "surprise", "surprised", "surprising", "the organizers"),
                            ("falls", "fall", "fell", "falling", "in winter")])
    text, correct, ds, pool, when = _agree(rng, f"{quant} {group} ___ {verbs[4]}.", plural, verbs)
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=f"Here {_SVA_INDEF_RULE[quant]}, so '{correct[0]}' is correct.{when}",
                 tags=["conventions", "agreement", "indefinite-pronoun"])


# (opening, noun phrase (after the verb), plural, a verb of place or None for 'be' only)
_SVA_INV = [
    ("There", "several reasons for the delay", True, None),
    ("There", "a simple reason for the delay", False, None),
    ("There", "two entrances to the garden", True, None),
    ("There", "only one entrance to the garden", False, None),
    ("There", "a long line outside the bakery", False, None),
    ("There", "many ways to reach the summit", True, None),
    ("There", "no shortage of volunteers", False, None),
    ("There", "three candidates for the position", True, None),
    ("There", "several errors in the first draft", True, None),
    ("There", "a map of the old quarry in the lobby", False, None),
    ("There", "two photographs from the expedition on the wall", True, None),
    ("There", "one key to the storeroom", False, None),
    ("Across the valley", "the ruins of a stone mill", True, "lie"),
    ("Across the valley", "a single stone mill", False, "stand"),
    ("Inside the envelope", "two faded tickets", True, None),
    ("Inside the envelope", "a single faded ticket", False, None),
    ("Next to the fountain", "the statues of the founders", True, "stand"),
    ("Next to the fountain", "a statue of the founder", False, "stand"),
    ("Among the exhibits", "a rare map of the harbor", False, None),
    ("Among the exhibits", "three maps of the harbor", True, None),
    ("Beneath the floorboards", "a bundle of letters", False, "lie"),
    ("Beneath the floorboards", "dozens of letters", True, "lie"),
    ("At the end of the hallway", "the offices of the dean", True, None),
    ("At the end of the hallway", "the office of the dean", False, None),
    ("On the committee", "two former mayors", True, "sit"),
    ("On the committee", "a former mayor", False, "sit"),
    ("Above the fireplace", "the portraits of two sea captains", True, "hang"),
    ("Above the fireplace", "a portrait of the first owner", False, "hang"),
    ("Along the harbor wall", "the nets of the morning crew", True, "hang"),
    ("On the shelf by the window", "a row of glass jars", False, "sit"),
]


_SVA_PLACE = {"stand": ("stands", "stand", "stood", "standing"), "lie": ("lies", "lie", "lay", "lying"),
              "sit": ("sits", "sit", "sat", "sitting"), "hang": ("hangs", "hang", "hung", "hanging")}


@family(fill_in=True)
def sva_inverted(rng, difficulty):
    """Inverted order: the subject follows the verb ('There ___ several...')."""
    opening, np_, plural, place = rng.choice([x for x in _SVA_INV if (x[0] == "There") == (difficulty == "easy")])
    sentence = f"{opening} ___ {np_}."
    cue = None
    if place and rng.random() < 0.6:
        kind = rng.choice(["plain", "since"])
        if kind == "since":
            cue = rng.choice(["since 1990", "since the last renovation"])
            sentence = f"{sentence[:-1]} {cue}."
        text, correct, ds, pool, when = _agree(rng, sentence, plural, _SVA_PLACE[place], kinds=(kind,), cue=cue)
    else:
        kinds = ("plain", "now", "then")
        if difficulty == "hard":
            cue = rng.choice(["When the inspectors visited last May", "At the time of the 1995 survey"])
            sentence, kinds = f"{cue}, {low(sentence)}", ("then",)
        text, correct, ds, pool, when = _agree(rng, sentence, plural, _BE, kinds=kinds, cue=cue)
    num = "plural" if plural else "singular"
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=(f"When a sentence opens with '{opening}', the subject follows "
                              f"the verb. That subject, '{np_}', is {num}, so '{correct[0]}' is correct.{when}"),
                 tags=["conventions", "agreement", "inverted-order"])


# (noun, relative pronoun, verb forms (singular, plural, past, -ing), object, people or things)
_SVA_REL = [
    ("researchers", "who", ("oversees", "oversee", "oversaw", "overseeing"), "the study", "p"),
    ("architects", "who", ("designs", "design", "designed", "designing"), "the plazas", "p"),
    ("volunteers", "who", ("runs", "run", "ran", "running"), "the shelter", "p"),
    ("engineers", "who", ("maintains", "maintain", "maintained", "maintaining"), "the dam", "p"),
    ("gardeners", "who", ("waters", "water", "watered", "watering"), "the rose beds", "p"),
    ("novels", "that", ("describes", "describe", "described", "describing"), "the harbor town", "t"),
    ("bridges", "that", ("spans", "span", "spanned", "spanning"), "the river", "t"),
    ("theories", "that", ("explains", "explain", "explained", "explaining"), "the data", "t"),
    ("murals", "that", ("decorates", "decorate", "decorated", "decorating"), "the station", "t"),
    ("tunnels", "that", ("connects", "connect", "connected", "connecting"), "the two valleys", "t"),
]


@family(fill_in=True)
def sva_relative(rng, difficulty):
    """Relative clauses: the verb agrees with the noun that 'who' or 'that' stands for.

    'One of the X who ___' is left out: many careful writers use a singular verb there."""
    nouns, rel, verbs, obj, cat = rng.choice(_SVA_REL)
    noun = "theory" if nouns == "theories" else nouns[:-1]
    name, other = rng.sample(NAMES, 2)
    form = rng.choice({"easy": ["plain", "plural"], "medium": ["plain", "plural", "subject"],
                       "hard": ["only_one", "subject", "subject", "the_one"]}[difficulty])
    plural = form in ("plural", "subject")
    rest = "."
    if form == "plain":
        lead = f"{name} is the {noun}" if cat == "p" else f"{name} wrote about the {noun}"
        rule = f"the pronoun '{rel}' refers to the singular '{noun}'"
    elif form == "plural":
        lead = f"{name} and {other} are the {nouns}" if cat == "p" else f"{name} wrote about the {nouns}"
        rule = f"the pronoun '{rel}' refers to the plural '{nouns}'"
    elif form == "subject":
        lead = f"The {nouns}"
        rest = f" include {name}." if cat == "p" else f" are the subject of {name}'s essay."
        rule = f"the pronoun '{rel}' refers to the plural '{nouns}'"
    elif form == "the_one":
        lead = (f"Of all the {nouns} on the staff, {name} is the one" if cat == "p"
                else f"Of the four {nouns} on the list, {name} chose the one")
        rule = f"the pronoun '{rel}' refers to 'the one', not to the group named earlier, so it is singular"
    else:
        lead = (f"{name} is the only one of the {nouns}" if cat == "p"
                else f"{name} chose the only one of the {nouns}")
        rule = (f"'the only one' makes '{rel}' refer to a single {noun}, so the "
                "verb is singular")
    kinds = ("plain", "since") if cat == "p" or nouns in ("bridges", "murals", "tunnels") else ("plain",)
    text, correct, ds, pool, when = _agree(rng, f"{lead} {rel} ___ {obj}{{s}}{rest}", plural, verbs, kinds=kinds)
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=(f"Find what the relative pronoun stands for: {rule}. "
                              f"So '{correct[0]}' is correct.{when}"),
                 tags=["conventions", "agreement", "relative-clause"])


# Groups that act as one body. "Faculty", "cast", "crew", "family" and "audience" are left
# out: their members often act separately, and a plural verb is then standard too.


# Groups that act as one body. "Faculty", "cast", "crew", "family" and "audience" are left
# out: their members often act separately, and a plural verb is then standard too.
_SVA_COLL = ["committee", "jury", "orchestra", "board", "council", "choir", "company", "agency", "club"]
_SVA_COLL_FITS = {"committee": ["of twelve members", "of retired judges"], "board": ["of twelve members", "of parents and teachers"],
                  "council": ["of twelve members", "of volunteers from three towns"], "club": ["of forty members", "of retired pilots"],
                  "jury": ["of twelve members", "of volunteers from three towns"],
                  "orchestra": ["of forty musicians", "of young performers"], "choir": ["of forty singers", "of young performers"],
                  "company": ["of forty employees", "with offices in three towns"],
                  "agency": ["with offices in three towns", "of forty employees"]}
_SVA_FIELDS = ["Economics", "Physics", "Statistics", "Mathematics", "Linguistics", "Gymnastics"]
_SVA_FIELD_TAILS = [("a popular elective", "popular electives"), ("a graduation requirement", "graduation requirements"),
                    ("offered only in the spring term", "offered only in the spring term")]


@family(fill_in=True)
def sva_collective(rng, difficulty):
    """Collective nouns and -ics subjects are singular; 'the members of' one, or two
    fields, are plural, so the singular verb is not right every time."""
    noun = rng.choice(_SVA_COLL)
    verbs = _SVA_VERBS_T[rng.choice(["meet", "expect", "deserve", "notices"])]
    plural = rng.random() < 0.45
    field = rng.choice(_SVA_FIELD_TAILS)
    if plural and not (difficulty == "hard" and rng.random() < 0.5):
        subj = f"The members of the {noun}"
        if difficulty != "easy":
            subj += rng.choice([", according to the notice,", ", in most years,", ", as a rule,"])
        rule = f"the subject is the plural 'members'; '{noun}' is inside the phrase after 'of'"
    elif plural:
        one, two = rng.sample(_SVA_FIELDS, 2)
        verbs = (*_BE, field[1])
        subj = f"{one} and {low(two)}"
        rule = "two fields of study joined by 'and' form a plural subject"
    elif difficulty == "easy":
        subj = f"The {noun}"
        rule = f"a collective noun like '{noun}' acting as a unit is singular"
    elif difficulty == "medium":
        subj = f"The {noun} {rng.choice(_SVA_COLL_FITS[noun])}"
        rule = (f"the collective noun '{noun}' is singular even though the "
                "phrase after it names many people")
    elif rng.random() < 0.5:
        subject = rng.choice(_SVA_FIELDS)
        verbs = (*_BE, field[0])
        subj = f"{subject}, like several other courses that end with the letter s,"
        rule = f"'{subject}' names one field of study and is singular despite its -s ending"
    else:
        subj = f"The {noun}, whose members {rng.choice(['come from six countries', 'were chosen by lottery', 'serve for three years'])},"
        rule = (f"'{noun}' is a singular collective noun; the plural "
                "'members' inside the clause is not the subject")
    text, correct, ds, pool, when = _agree(rng, f"{subj} ___ {verbs[4]}.", plural, verbs)
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=f"Here {rule}, so '{correct[0]}' is correct.{when}",
                 tags=["conventions", "agreement", "collective-noun"])


# Mini-passages: (first sentence, sentence with the blank, plural, verb forms, how its time is
# fixed, the cue that fixes it, closing sentence)
_SVA_PASSAGES = [
    ("The city archive holds thousands of letters from the 1890s.",
     "Even today, the handwriting in many of the letters ___ difficult to read.", False, _BE, "now", "Even today",
     "Volunteers have begun copying them out one page at a time."),
    ("Every spring, the marsh fills with migrating birds.",
     "The reeds along the eastern shore ___ cover for nesting pairs.", True,
     ("provides", "provide", "provided", "providing"), "plain", "", "Local birders count the nests from a wooden platform."),
    ("The bakery on Elm Street opened in 1962.",
     "Its recipe for rye bread, unchanged through three owners, ___ customers from neighboring towns since opening day.", False,
     ("draws", "draw", "drew", "drawing"), "since", "since opening day", "The owners still mill part of the flour themselves."),
    ("The robotics club won its first title last spring.",
     "These days, the students who built the winning robot ___ the newer members after school.", True,
     ("mentors", "mentor", "mentored", "mentoring"), "now", "These days", "The next competition is in March."),
    ("Jupiter's moon Europa is covered by a shell of ice.",
     "The cracks that crisscross its surface ___ at an ocean hidden below.", True,
     ("hints", "hint", "hinted", "hinting"), "plain", "", "A spacecraft launched in 2024 will fly past the moon dozens of times."),
    ("The town's kite festival was a small affair in its early years.",
     "In 1995, the row of parked cars behind the school ___ short enough to count at a glance.", False, _BE, "then", "In 1995",
     "Last June the cars filled three fields."),
    ("Nadia restores antique clocks in a small workshop downtown.",
     "The gears inside a typical mantel clock ___ cleaning every few years.", True,
     ("requires", "require", "required", "requiring"), "plain", "", "She keeps a drawer of spare parts sorted by century."),
    ("The documentary follows a team of cave divers in Mexico.",
     "The footage from the deepest chambers ___ praise from critics since the premiere.", False,
     ("draws", "draw", "drew", "drawing"), "since", "since the premiere", "The library will show the film in May."),
    ("The olive grove is older than the village beside it.",
     "The oldest trees, planted along the southern wall, ___ fruit every other autumn.", True,
     ("bears", "bear", "bore", "bearing"), "plain", "", "Farmers harvest them by hand with long wooden rakes."),
    ("The library's reading room was renovated last year.",
     "Today, the tall windows, each one framed in oak, ___ the brightest in the building.", True, _BE, "now", "Today",
     "Students compete for the seats nearest the glass."),
    ("The museum's new wing is devoted to textiles.",
     "A tapestry of woven silk threads ___ at the far end of the main hall since the opening.", False,
     ("hangs", "hang", "hung", "hanging"), "since", "since the opening", "Curators keep the lights low to protect its colors."),
    ("The high school orchestra toured three cities last spring.",
     "During the tour, the set of pieces by student composers ___ the loudest applause.", False,
     ("draws", "draw", "drew", "drawing"), "then", "During the tour", "Recordings of the concerts are posted on the school's website."),
    ("Theo repairs bicycles in his garage on weekends.",
     "The tools hanging above his workbench ___ to his grandfather.", True,
     ("belongs", "belong", "belonged", "belonging"), "plain", "", "He refuses to replace them with newer models."),
    ("The coral nursery sits in a shallow lagoon.",
     "Each of the frames anchored to the seafloor ___ about forty coral fragments.", False,
     ("holds", "hold", "held", "holding"), "plain", "", "Divers check the frames twice a month."),
    ("The island once had four ferries.",
     "In those days, the captains of the largest boat ___ their own timetable.", True,
     ("keeps", "keep", "kept", "keeping"), "then", "In those days", "Passengers simply waited on the pier."),
    ("The clinic began as a single room above a pharmacy.",
     "Nowadays, its network of nurses and volunteers ___ patients in four languages.", False,
     ("greets", "greet", "greeted", "greeting"), "now", "Nowadays", "A fifth language will be added in the fall."),
    ("The observatory opened its dome to the public in 2019.",
     "The telescopes on the upper floor ___ crowds on clear nights since that first season.", True,
     ("attracts", "attract", "attracted", "attracting"), "since", "since that first season", "Tickets are free but must be booked."),
    ("For thirty years the mill stood empty.",
     "At that time, the wheels beneath the building ___ slowly in the current.", True,
     ("turns", "turn", "turned", "turning"), "then", "At that time", "The mill now houses a theater."),
]


@family(fill_in=True)
def sva_passage(rng, difficulty):
    """Two- or three-sentence passage with the agreement blank in the middle."""
    lead, sentence, plural, verbs, kind, cue, close = rng.choice(_SVA_PASSAGES)
    num = "plural" if plural else "singular"
    if difficulty == "hard" and ", ___" not in sentence:
        sentence = sentence.replace(" ___", rng.choice([", perhaps surprisingly, ___", ", as the guides like to say, ___",
                                                        ", to the surprise of many, ___"]))
    text, correct, ds, pool, when = _agree(rng, sentence, plural, verbs, kinds=(kind,), cue=cue)
    text = f"{lead} {text}" if difficulty == "easy" else f"{lead} {text} {close}"
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=(f"Locate the subject of the sentence with the blank: it is "
                              f"{num}, so the verb is '{correct[0]}'.{when}"),
                 tags=["conventions", "agreement", "passage"], est=55)


# The same subject said more briefly, for a wrong option that is shorter than the right one.
_SVA_OF_SHORT = {
    "The collection of rare coins": "the rare coin collection", "The list of approved vendors": "the approved vendor list",
    "The box of old photographs": "the old photograph box", "The team of researchers": "the research team",
    "The set of instructions": "the instruction set", "A bouquet of fresh flowers": "a fresh flower bouquet",
    "The leader of the expeditions": "the expedition leader", "The sound of the church bells": "the church bell sound",
    "The captain of the rowers": "the rowers' captain", "The author of the essays": "the essays' author",
    "The results of the experiment": "the experiment results", "The shelves near the entrance": "the entrance shelves",
    "The players on the team": "the team's players", "The paintings in the gallery": "the gallery paintings",
    "The windows of the old house": "the old house windows", "The ingredients in the sauce": "the sauce ingredients",
    "The editors of the magazine": "the magazine editors", "The trails through the forest": "the forest trails",
    "The nurses on the night shift": "the night shift nurses", "The founders of the company": "the company founders",
    "The price of the tickets": "the ticket price", "The flavor of the peppers": "the pepper flavor",
    "The history of the islands": "the island history", "The manager of the stores": "the store manager",
    "The spokesperson for the unions": "the unions' spokesperson", "The pilot of the gliders": "the glider pilot",
    "The keys to the cabinet": "the cabinet keys", "The branches of the old oak": "the old oak branches",
    "The members of the council": "the council members",
    "The guards at the gate": "the gate guards", "The photographs in the album": "the album photographs",
    "The ferries across the bay": "the bay ferries",
}


@family(fill_in=True)
def sva_clause_options(rng, difficulty):
    """The blank covers subject + verb; each option is a whole clause opener."""
    subj, plural, preds = rng.choice([x for x in _SVA_OF if x[0] in _SVA_OF_SHORT])
    sing, plur, past, ing, tail = _SVA_VERBS_T[rng.choice(preds)]
    pp = _PP.get(past, past)
    aux_r, aux_w = ("have", "has") if plural else ("has", "have")
    right, wrong = (plur, sing) if plural else (sing, plur)
    if rng.random() < 0.4:
        right, wrong = f"{aux_r} {pp}", f"{aux_w} {pp}"
    num = "plural" if plural else "singular"
    head = subj.split(" of ")[0] if " of " in subj else " ".join(subj.split()[:2])
    frame = rng.choice(["According to the newsletter, ___ {t}.",
                        "As the report notes, ___ {t}.",
                        "Visitors soon learn that ___ {t}.",
                        "By all accounts, ___ {t}."])
    sl = low(subj)
    short = _SVA_OF_SHORT[subj]
    correct = (f"{sl} {right}", f"Correct. The head of the subject ('{low(head)}') is {num} "
                                f"and takes '{right}'.")
    ds = [(f"{sl} {wrong}", f"The verb '{wrong}' agrees with the nearer noun, not with the "
                            f"{num} head noun '{low(head)}'.")]
    pool = [(f"{short} {wrong}", f"The rewording does not change the number: '{short}' is {num}, and "
                                 f"'{wrong}' is not."),
            (f"{short} {ing}", "An -ing form alone cannot be the main verb of the clause."),
            (f"{sl}, {right}", "A comma must not separate a subject from its verb."),
            (f"{sl}, which {right}", "Adding 'which' turns the clause into a fragment with no main verb."),
            (f"{sl} {ing}", "An -ing form alone cannot be the main verb of the clause.")]
    text = frame.format(t=tail)
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=(f"The subject's head noun is '{low(head)}' ({num}), so the "
                              f"clause needs '{right}' with no comma between subject and verb."),
                 tags=["conventions", "agreement", "clause-options"], est=55)


# =========================================================================== #
# SENTENCE BOUNDARIES
# =========================================================================== #
# (clause A, clause B, relation) — B logically follows A; both are independent.
# Two independent clauses: (A, B, relation, words that can open A as a dependent clause,
# the same two ideas with the dependent clause second or None). An "addition" pair has no
# such opening. "After the glacier has retreated a mile since 1950, scientists expect ..."
# and "After coral reefs support a quarter ..." came out of one list for all pairs.
_BND = [
    ("The museum extended its hours for the festival", "attendance doubled within a week", "cause", ["After", "Because"],
     ("Attendance doubled within a week", "after the museum extended its hours")),
    ("The new bridge cut the commute in half", "local businesses reported a surge in customers", "cause", ["After", "Because"],
     ("Local businesses reported a surge in customers", "after the new bridge cut the commute in half")),
    ("Volunteers planted three hundred saplings along the river", "the banks are already more stable", "cause", ["Because"],
     ("The river banks are already more stable", "because volunteers planted three hundred saplings there")),
    ("The orchestra rehearsed the symphony for weeks", "the premiere drew a standing ovation", "cause", ["Because", "After"],
     ("The premiere drew a standing ovation", "because the orchestra had rehearsed for weeks")),
    ("Solar panels now cover the school's roof", "the building's energy bills have dropped sharply", "cause", ["Because", "Since"],
     ("The school's energy bills have dropped sharply", "because solar panels now cover its roof")),
    ("The bakery sells out of sourdough by noon", "regular customers arrive early to be sure of a loaf", "cause", ["Because", "Since"],
     ("Regular customers arrive before nine", "because the bakery sells out of sourdough by noon")),
    ("Migrating cranes stop at the wetland each autumn", "birdwatchers gather to count them", "cause", ["When", "Because"],
     ("Birdwatchers gather at the wetland each autumn", "because thousands of migrating cranes stop there")),
    ("The committee approved the revised budget", "the new plan takes effect next month", "cause", ["Because", "Since"],
     ("The new plan takes effect next month", "because the committee approved the revised budget")),
    ("Heavy rain delayed the construction schedule", "the crew worked double shifts to catch up", "cause", ["Because", "After"],
     ("The crew worked double shifts", "because heavy rain had delayed the construction schedule")),
    ("The athletes trained at high altitude for months", "their endurance improved dramatically", "cause", ["Because", "After"],
     ("The athletes' endurance improved dramatically", "after they trained at high altitude for months")),
    ("The startup designed an award-winning app", "investors took notice almost immediately", "cause", ["Because", "After"],
     ("Investors took notice almost immediately", "after the startup won an award for its app")),
    ("The ferry runs only twice a day in winter", "islanders plan their errands carefully", "cause", ["Because", "Since"],
     ("Islanders plan their errands carefully", "because the ferry runs only twice a day in winter")),
    ("The archive digitized its oldest maps", "scholars abroad can now consult them", "cause", ["Because", "Since"],
     ("Scholars abroad can now consult the oldest maps", "because the archive has digitized them")),
    ("The garden club planted milkweed along the fence", "monarch butterflies returned within a month", "cause", ["After", "Because"],
     ("Monarch butterflies returned within a month", "after the garden club planted milkweed along the fence")),
    ("The telescope sits on a remote plateau", "astronomers travel for days to reach it", "cause", ["Because", "Since"],
     ("Astronomers travel for days to reach the telescope", "because it sits on a remote plateau")),
    ("The marathon course climbs two long hills", "most runners slow down after mile twenty", "cause", ["Because", "Since"],
     ("Most runners slow down after mile twenty", "because the marathon course climbs two long hills there")),
    ("The clinic extended its evening hours", "fewer patients now use the emergency room", "cause", ["Because", "Since"],
     ("Fewer patients now use the emergency room", "because the clinic has extended its evening hours")),
    ("The forecast called for clear skies", "a thunderstorm rolled in by noon", "contrast", ["Although", "Even though"],
     ("A thunderstorm rolled in by noon", "even though the forecast had called for clear skies")),
    ("The novel received glowing reviews", "sales were disappointing", "contrast", ["Although", "Even though", "While"],
     ("Sales of the novel were disappointing", "even though it received glowing reviews")),
    ("The trail is only four miles long", "it climbs nearly two thousand feet", "contrast", ["Although", "Even though", "While"],
     ("The trail climbs nearly two thousand feet", "even though it is only four miles long")),
    ("The recipe looked simple", "the sauce took three attempts to get right", "contrast", ["Although", "Even though", "While"],
     ("The sauce took three attempts to get right", "even though the recipe looked simple")),
    ("The team lost its first six games", "it finished the season with a winning record", "contrast", ["Although", "Even though"],
     ("The team finished the season with a winning record", "even though it lost its first six games")),
    ("The lighthouse was automated in 1987", "a keeper still lives on the island", "contrast", ["Although", "Even though", "While"],
     ("A keeper still lives on the island", "even though the lighthouse was automated in 1987")),
    ("The violinist broke a string during the finale", "she finished the piece on three strings", "contrast", ["Although", "Even though"],
     ("The violinist finished the piece on three strings", "even though she broke one during the finale")),
    ("The town repaved Main Street last spring", "the potholes are already returning", "contrast", ["Although", "Even though"],
     ("The potholes on Main Street are already returning", "even though the town repaved it last spring")),
    ("The storm knocked out power for two days", "the bakery kept its wood oven running", "contrast", ["Although", "Even though"],
     ("The bakery kept its wood oven running", "even though the storm knocked out power for two days")),
    ("The lecture hall seats three hundred", "the talk drew twice that many", "contrast", ["Although", "Even though"],
     ("Six hundred people came to the talk", "even though the lecture hall seats half that many")),
    ("The museum's new wing cost twice the estimate", "the council has already approved another one", "contrast", ["Although", "Even though"],
     ("The council has approved another new wing", "even though the last one cost twice the estimate")),
    ("The robotics team practiced for six months", "its robot stalled in the first round", "contrast", ["Although", "Even though"],
     ("The team's robot stalled in the first round", "even though they had practiced for six months")),
    ("The tower clock is more than a century old", "it still keeps perfect time", "contrast", ["Although", "Even though", "While"],
     ("The tower clock still keeps perfect time", "even though it is more than a century old")),
    ("The documentary premiered to a packed theater", "critics praised its honest storytelling", "addition", [], None),
    ("The glacier has retreated a mile since 1950", "its lower edge has thinned by two hundred feet", "addition", [], None),
    ("The new library has a rooftop garden", "it rents out tools and cooking equipment", "addition", [], None),
    ("The river ferry carries bicycles for free", "students pay only half the regular fare", "addition", [], None),
    ("The workshop repairs old violins", "its owner trains two apprentices a year", "addition", [], None),
    ("The lab measures air quality every hour", "the results are posted online each evening", "addition", [], None),
    ("The new filter removes sand and silt", "it costs less to replace than the old one", "addition", [], None),
]


_BND_ADV = {"cause": ["therefore", "as a result", "consequently"],
            "contrast": ["however", "nevertheless", "even so"],
            "addition": ["moreover", "in addition", "furthermore"]}
_BND_CONJ = {"cause": "so", "contrast": "but", "addition": "and"}


# A verb and the clause that is its object: nothing goes between them.
_BND_OBJECT = [
    ("Engineers now believe", "the old bridge will last another century"),
    ("The latest report shows", "the town's population has doubled since 1980"),
    ("Many residents hope", "the summer ferry will return next year"),
    ("The curator suspects", "the letter was never mailed"),
    ("A small label explains", "the vase was mended in 1850"),
    ("Most visitors assume", "the tower has always leaned"),
    ("Local farmers say", "the frost came two weeks early"),
    ("The logbook proves", "the ship reached the harbor before the storm"),
    ("The new coach thinks", "short practices work better than long ones"),
    ("Few students realize", "the library lends out cameras"),
    ("The mayor's letter claims", "the park will cost nothing to maintain"),
    ("Biologists have learned", "the frogs return to the pond where they hatched"),
]
_JOIN_STEM = ("Which choice most effectively joins the two ideas while following the "
              "conventions of standard English?")


_SPLICE = "Comma splice: a comma alone cannot join two independent clauses."


_FUSED = "Run-on: two independent clauses are fused with no punctuation."


def _no_comma(conj):
    return f"Before '{conj}', the joint between two full clauses needs a comma."


def _junction(rng, structure, left, right, conj):
    """The options for the place where two parts of a sentence meet: (correct, wrong ones).

    ``structure`` says what the parts are, and with it which mark is right:
      full     two independent clauses: a period or semicolon, or a comma with the conjunction
      opening  a dependent clause, then the main clause: a comma
      object   a verb and the clause that is its object: no mark
    All three are offered the same four marks, so no mark is always the answer. A period and a
    semicolon are never offered together: they do the same job, so neither could be right."""
    a, b = left.split()[-1], right.split()[0]
    stop = rng.choice([";", "."])
    joined = rng.random() < 0.5
    marks = {"stop": f"{a}{stop} {b if stop == ';' else cap(b)}", "comma": f"{a}, {b}", "none": f"{a} {b}",
             "conj": f"{a}, {conj} {b}", "bare": f"{a} {conj} {b}"}
    mark = "semicolon" if stop == ";" else "period"
    if structure == "full":
        good, offered = ("conj" if joined else "stop"), ["comma", "none", "bare"]
        why = {"comma": _SPLICE, "none": _FUSED, "bare": _no_comma(conj)}
        right_why = (f"Correct. A comma and the conjunction '{conj}' join two independent clauses." if joined else
                     f"Correct. A {mark} {'joins' if stop == ';' else 'separates'} two independent clauses.")
    elif structure == "opening":
        good, offered = "comma", ["none", "bare", "conj" if joined else "stop"]
        why = {"none": "Without a comma the opening clause runs straight into the main clause.",
               "bare": f"The first part is a dependent clause; '{conj}' leaves the sentence without a main clause.",
               "conj": f"The first part is a dependent clause; with '{conj}' the sentence has no main clause.",
               "stop": f"The first part is a dependent clause, so it cannot stand before a {mark}."}
        right_why = "Correct. A comma marks the end of the opening dependent clause."
    else:
        good, offered = "none", ["comma", "bare", "conj" if joined else "stop"]
        why = {"comma": "A comma must not separate a verb from the clause that is its object.",
               "bare": f"The second part is the object of the verb; '{conj}' cuts it off.",
               "conj": f"The second part is the object of the verb; a comma and '{conj}' cut it off.",
               "stop": f"The words before the {mark} are not complete: the verb still needs its object."}
        right_why = "Correct. The second part is the object of the verb, so no mark goes between them."
    return (marks[good], right_why), [(marks[k], why[k]) for k in offered]


_JUNCTION_WHY = {
    "full": ("Both parts are independent clauses, so they are joined with a period, a semicolon, or a comma and a "
             "conjunction such as 'and', 'but' or 'so'."),
    "opening": "The first part is a dependent clause: it cannot stand alone, and one comma ties it to the main clause.",
    "object": "The clause after the blank completes the verb before it (it says what is shown, hoped or believed), so no mark or "
              "conjunction comes between them."}


@family(fill_in=False)
def bnd_join_whole(rng, difficulty):
    """Whole-sentence options: period / semicolon / dependent-clause joins."""
    a, b, rel, subs, _ = rng.choice([x for x in _BND if x[3]] if difficulty == "hard" else _BND)
    conj = _BND_CONJ[rel]
    full = [(f"{a}, {b}.", _SPLICE), (f"{a} {b}.", _FUSED), (f"{a} {conj} {b}.", _no_comma(conj))]
    kind = rng.choice({"easy": ["period", "conj"], "medium": ["semi", "conj"], "hard": ["sub", "sub", "semi"]}[difficulty])
    if subs:
        sub = rng.choice(subs)
        dep = f"{sub} {low(a)}"
        part = [(f"{dep}. {cap(b)}.", "The first part is a dependent clause; ending it with a period leaves a fragment."),
                (f"{dep}; {b}.", "A semicolon joins two independent clauses, but the first part here is dependent."),
                (f"{dep}, {conj} {b}.", f"With '{sub.lower()}' and '{conj}' both in place, the sentence has no main clause.")]
    else:
        part = []
    if kind == "sub":
        correct = (f"{dep}, {b}.", "Correct. A comma ties the opening dependent clause to the main clause.")
        ds = part if rng.random() < 0.5 else [rng.choice(part), *rng.sample(full, 2)]
        expl = "The opening is a dependent clause, so it attaches to the main clause with a comma, not a period or a semicolon."
    else:
        correct = {"period": (f"{a}. {cap(b)}.", "Correct. Two independent clauses can stand as two sentences."),
                   "semi": (f"{a}; {b}.", "Correct. A semicolon links two closely related independent clauses."),
                   "conj": (f"{a}, {conj} {b}.", f"Correct. A comma and the conjunction '{conj}' join two independent clauses.")}[kind]
        ds = full if not part or rng.random() < 0.5 else [rng.choice(part), *rng.sample(full, 2)]
        expl = ("Each clause could stand alone, so the two need a period, a semicolon, or a comma with a conjunction. A comma "
                "alone makes a splice, and no mark at all makes a run-on.")
    return build(rng, _JOIN_STEM, correct, ds, subskill="clause_joining",
                 explanation=expl, tags=["conventions", "boundaries"])


@family(fill_in=True)
def bnd_blank_junction(rng, difficulty):
    """The blank sits where two parts of a sentence meet; the structure decides the mark."""
    structure = rng.choice({"easy": ["full", "full", "opening"], "medium": ["full", "opening", "object"],
                            "hard": ["full", "opening", "object"]}[difficulty])
    if structure == "object":
        left, right = rng.choice(_BND_OBJECT)
        conj = "and"
    else:
        a, b, rel, subs, _ = rng.choice([x for x in _BND if x[3]] if structure == "opening" else _BND)
        conj = _BND_CONJ[rel]
        left, right = (f"{rng.choice(subs)} {low(a)}" if structure == "opening" else a), b
    correct, ds = _junction(rng, structure, left, right, conj)
    text = f"{' '.join(left.split()[:-1])} ___ {' '.join(right.split()[1:])}."
    if difficulty == "hard":
        text = rng.choice(["The town newsletter told the story in March. ", "Here is what the notes say. ",
                           "One line in the report stands out. "]) + text
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="clause_joining",
                 explanation=_JUNCTION_WHY[structure],
                 tags=["conventions", "boundaries", "junction"])


# The adverb belongs to the clause before it, which goes against the sentence before that one:
# (sentence, clause that contrasts with it, clause that explains the second one)
_BND_ADV_BEFORE = [
    ("Most lighthouses on this coast run by themselves.", "The one on Gull Rock still has a keeper", "she polishes the lens every evening"),
    ("The city's newer bridges carry trucks.", "The oldest one is closed to them", "its wooden deck cannot bear the weight"),
    ("Most of the students wrote about a novel.", "Omar wrote about a cookbook", "it had belonged to his great-grandmother"),
    ("The other ferries stop running in winter.", "The mail boat crosses every day", "the islanders depend on it for food"),
    ("Most plants in this valley bloom in spring.", "This one flowers in late August", "it waits for the autumn rain"),
    ("The first two samples were useless.", "The third was almost perfect", "it had been frozen within an hour"),
    ("The first printing sold only two hundred copies.", "The second sold out in a week", "a critic had praised the book on the radio"),
    ("Most members of the orchestra are professionals.", "The harpist is a dairy farmer", "she practices after the evening milking"),
    ("The clinic's old wing is always crowded.", "The new one has room to spare", "it opened only last month"),
    ("Most of the paintings in the hall are copies.", "The portrait by the door is an original", "the family refused to sell it"),
    ("The map of 1850 shows a village here.", "The map of 1900 shows none", "a flood had emptied it in 1872"),
    ("The other schools start at eight.", "Ours starts at nine", "its buses serve the farthest farms"),
]


# The adverb interrupts one clause: (sentence, subject of the next one, its predicate)
_BND_ADV_INSIDE = [
    ("Most shops on Elm Street close at five.", "The bakery", "stays open until midnight"),
    ("The north tower burned in 1910.", "The south tower", "was never touched by the flames"),
    ("The first volume took her ten years to write.", "The second", "took only two"),
    ("The council wanted a parking lot.", "The neighbors", "wanted a park"),
    ("The morning ferry is always crowded.", "The evening boat", "often leaves half empty"),
    ("Most of the letters are in French.", "The last three", "are in Breton"),
    ("The river froze in January.", "The harbor", "stayed open all winter"),
    ("The older violins came from Italy.", "This one", "was made in Vermont"),
    ("The drums were too loud for the small hall.", "The flutes", "could hardly be heard"),
    ("The recipe from 1910 calls for lard.", "The modern version", "uses butter"),
    ("Most of the team wanted to turn back.", "The guide", "was sure the storm would pass"),
    ("The upper fields flood every spring.", "The orchard", "has stayed dry for a century"),
]


@family(fill_in=True)
def bnd_conjunctive_adverb(rng, difficulty):
    """Marks around 'however', 'therefore': the adverb may open the second clause, close the
    first one, or interrupt a clause, so the same four options have three possible answers."""
    kind = rng.choice({"easy": ["opens", "opens", "inside"], "medium": ["opens", "inside", "closes"],
                       "hard": ["opens", "inside", "closes", "closes"]}[difficulty])
    if kind == "opens":
        a, b, rel, _, _ = rng.choice(_BND)
        adv = rng.choice(_BND_ADV[rel])
        lead, left, right = "", a, b
    else:
        adv = "however" if kind == "closes" else rng.choice(["however", "by contrast"])
        lead, left, right = rng.choice(_BND_ADV_BEFORE if kind == "closes" else _BND_ADV_INSIDE)
        lead += " "
    good = {"opens": "before", "closes": "after", "inside": "around"}[kind]
    marks = {"before": f"; {adv},", "after": f", {adv};", "around": f", {adv},", "one": f", {adv}"}
    if kind == "inside":
        why = {"before": "The words before the semicolon are only a subject; they cannot stand alone.",
               "after": "The words after the semicolon have no subject, so they cannot stand alone.",
               "one": f"A second comma is needed after '{adv}', which interrupts the sentence."}
        right_why = f"Correct. '{adv}' interrupts a single clause, so it has a comma on each side."
    else:
        why = {"around": "Comma splice: there are two full clauses here, and an adverb between commas cannot join them.",
               "one": "Two full clauses meet here, and a comma cannot join them.",
               "before": f"This ties '{adv}' to the clause after it, but that clause explains the one before. The contrast is "
                         "with the first sentence.",
               "after": f"This ties '{adv}' to the first clause, but it is the second clause that "
                        f"{'goes against' if kind == 'opens' and rel == 'contrast' else 'follows from' if kind == 'opens' and rel == 'cause' else 'adds to'} the first."}
        right_why = (f"Correct. '{adv}' opens the second clause, so a semicolon comes before it and a comma after it." if kind == "opens"
                     else f"Correct. '{adv}' sets the first clause of this sentence against the sentence before it, so it stays with "
                          "that clause, and the semicolon follows it.")
    text = f"{lead}{left}___ {right}."
    expl = {"opens": f"Two independent clauses meet here. '{adv}' is an adverb, not a conjunction: it needs a semicolon (or a period) before it.",
            "closes": f"Decide which clause '{adv}' belongs to. It marks the contrast with the first sentence, so it goes with the "
                      "clause before the semicolon.",
            "inside": f"There is only one clause after the first sentence: '{left}' is the subject of '{right.split()[0]}'. A word that "
                      "interrupts a clause is set off by two commas."}[kind]
    return build(rng, fill(text, conv_stem(rng)), (marks[good], right_why), [(marks[k], why[k]) for k in marks if k != good],
                 subskill="clause_joining", explanation=expl,
                 tags=["conventions", "boundaries", "conjunctive-adverb"], est=50)


# (complete clause that announces the list, its items); with the words that lead into the list
# without completing a sentence, so that no colon belongs there.
_BND_LISTS = [
    ("The exhibit features three local artists", ["Lena Marsh", "Omar Haddad", "Priya Sen"], "The exhibit features works by"),
    ("The committee approved three projects", ["a new footbridge", "a riverside park", "a branch library"], "The committee has approved"),
    ("The hike passes four landmarks", ["a waterfall", "an abandoned mill", "a stone chapel", "a lookout tower"], "The hike goes past"),
    ("The recipe calls for only three ingredients", ["flour", "butter", "sea salt"], "The recipe calls for only"),
    ("The course covers three periods", ["the early republic", "the industrial age", "the postwar decades"], "The course begins with"),
    ("The lab studies three kinds of pollinators", ["bees", "moths", "hummingbirds"], "The lab studies pollinators such as"),
    ("The festival awards prizes in three categories", ["documentary", "animation", "short fiction"], "The festival awards prizes for"),
    ("The clinic offers three services at no cost", ["vision screening", "flu shots", "dental checkups"], "The clinic's free services include"),
    ("The orchestra performed works by three composers", ["Haydn", "Price", "Takemitsu"], "The orchestra performed works by"),
    ("The report identifies three risks", ["rising costs", "staff turnover", "aging equipment"], "The report warns of"),
    ("The shop repairs three instruments", ["violins", "cellos", "guitars"], "The shop specializes in"),
    ("The grant pays for two things", ["new microscopes", "summer internships"], "The grant will pay for"),
]
# (clause, a clause that explains it, a phrase that only describes its last words)
_BND_EXPLAIN = [
    ("The results surprised the team", "every sample contained traces of copper", "had expected no metal at all"),
    ("The decision was easy for the board", "the second site was closer to the river", "had visited both sites twice"),
    ("The bridge cannot carry the new trucks", "its deck was built for wagons", "weigh twice as much as the old ones"),
    ("The plan had a flaw", "it depended on a single supplier", "nobody had noticed in time"),
    ("The crew faced a new problem", "the only road to the site had washed out", "took three weeks to solve"),
    ("The data told a clear story", "the colony had doubled in size", "surprised even the biologists"),
    ("The audience had one complaint", "the hall was far too cold", "the manager has heard before"),
    ("The coach made an unusual request", "the team would practice in silence", "the players soon came to enjoy"),
    ("Her answer surprised the panel", "she had never taken a formal lesson", "had praised her technique all morning"),
    ("The experiment had an obvious limitation", "it lasted only a single week", "the authors admit in a footnote"),
    ("The town made a bold choice", "it banned cars from the main square", "has drawn visitors ever since"),
    ("The storm did one good thing", "it filled the empty reservoir", "the forecasters had not predicted"),
]


@family(fill_in=True)
def bnd_colon(rng, difficulty):
    """A colon after a complete clause introduces a list or an explanation, and nothing else does."""
    if rng.random() < 0.55:
        lead, items, stub = rng.choice(_BND_LISTS)
        lst = (" and " if len(items) == 2 else ", and ").join([", ".join(items[:-1]), items[-1]])
        whole = rng.random() < 0.5
        left, right = (lead if whole else stub), lst
        a, b = left.split()[-1], right.split()[0]
        correct = ((f"{a}: {b}", "Correct. A colon follows a complete clause and introduces the list.") if whole else
                   (f"{a} {b}", f"Correct. The words up to '{a}' are not a complete clause, so the list follows with no mark."))
        ds = [(f"{a}; {b}", "A semicolon needs an independent clause on each side; a list is not a clause."),
              (f"{a}, {b}", "A comma cannot introduce a list that the sentence has already counted." if whole else
               f"No comma goes between '{a}' and what it needs to be complete."),
              ((f"{a} {b}", "With no mark, the announcement runs straight into the list.") if whole else
               (f"{a}: {b}", f"A colon must follow a complete clause, and the words up to '{a}' are not one."))]
        expl = "Read only the words before the blank. If they form a complete sentence, a colon can introduce the list; if they do not, no mark is needed."
    else:
        lead, why, phrase = rng.choice(_BND_EXPLAIN)
        clause = rng.random() < 0.5
        a = lead.split()[-1]
        right = why if clause else phrase
        first = right.split()[0]
        who = "who" if a in ("team", "board", "panel") else "which"
        if clause:
            correct = (f"{a}: {first}", "Correct. A colon after a complete clause introduces the explanation that follows.")
            ds = [(f"{a}, {first}", _SPLICE), (f"{a} {first}", _FUSED),
                  (f"{a}, {who} {first}", f"'{who}' has nothing to do here: the words after it already have a subject and a verb.")]
        else:
            correct = (f"{a}, {who} {first}", f"Correct. The words after the blank are not a sentence of their own; '{who}' ties them to '{a}'.")
            ds = [(f"{a}: {first}", "A colon could introduce an explanation, but these words are missing the noun that they describe."),
                  (f"{a}, {first}", f"Without '{who}', nothing connects the second part to '{a}'."),
                  (f"{a}; {first}", "A semicolon needs an independent clause on each side.")]
            if first in ("nobody", "the"):          # "a flaw nobody had noticed" is good English
                ds[1] = (f"{a}: {who} {first}", f"A colon cannot come before a clause that begins with '{who}'.")
        expl = ("A colon can join two independent clauses when the second explains the first. A clause that only describes the noun before "
                "it begins with 'which' or 'who', after a comma.")
        left = lead
    text = f"{' '.join(left.split()[:-1])} ___ {' '.join(right.split()[1:])}."
    if difficulty == "hard":
        text = rng.choice(["The newsletter ran a short report. ", "The minutes from May are brief. "]) + text
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="clause_joining",
                 explanation=expl, tags=["conventions", "boundaries", "colon"], est=50)


@family(fill_in=True)
def bnd_dependent(rng, difficulty):
    """A dependent clause changes the join: beside 'because' a comma is enough, without it not."""
    a, b, rel, subs, back = rng.choice([x for x in _BND if x[3]])
    sub, conj = rng.choice(subs), _BND_CONJ[rel]
    dependent = rng.random() < 0.5
    if difficulty == "easy":
        # the whole pair is in the options; one word before the blank decides
        shown = low(a)
        text = f"{sub if dependent else rng.choice(['As the newsletter reported,', 'According to the article,'])} ___."
        stop = rng.choice(["semi", "conj"])
        parts = {"comma": f"{shown}, {b}", "none": f"{shown} {b}", "bare": f"{shown} {conj} {b}",
                 "stop": f"{shown}; {b}" if stop == "semi" else f"{shown}, {conj} {b}"}
        expl_dep = f"'{sub}' makes the first clause dependent, so a comma joins it to the main clause."
    elif difficulty == "medium" or not back:
        left = f"{sub} {low(a)}" if dependent else a
        aw, first = left.split(), b.split()[0]
        stop = rng.choice(["semi", "conj"])
        text = f"{' '.join(aw[:-1])} ___ {' '.join(b.split()[1:])}."
        parts = {"comma": f"{aw[-1]}, {first}", "none": f"{aw[-1]} {first}", "bare": f"{aw[-1]} {conj} {first}",
                 "stop": f"{aw[-1]}; {first}" if stop == "semi" else f"{aw[-1]}, {conj} {first}"}
        expl_dep = f"'{sub}' makes the first clause dependent, so a comma joins it to the main clause."
    else:
        return _dependent_second(rng, back)
    if dependent:
        correct = (parts["comma"], f"Correct. The clause beginning with '{sub}' is dependent, and a comma joins it to the main clause.")
        ds = [(parts["none"], "The opening clause needs a comma after it."),
              (parts["bare"], f"With '{sub}' and '{conj}' both in place, the sentence has no main clause."),
              (parts["stop"], "A semicolon needs an independent clause on both sides." if stop == "semi" else
               f"With '{sub}' and '{conj}' both in place, the sentence has no main clause.")]
        expl = f"{expl_dep} A dependent clause cannot stand alone, so no semicolon and no '{conj}' may follow it."
    else:
        correct = (parts["stop"], "Correct. A semicolon joins two related independent clauses." if stop == "semi" else
                   f"Correct. A comma and '{conj}' join two independent clauses.")
        ds = [(parts["comma"], _SPLICE), (parts["none"], _FUSED), (parts["bare"], _no_comma(conj))]
        expl = ("Nothing makes either clause dependent, so both are independent: they need a semicolon, a period, or a comma with "
                "a conjunction. A comma alone would be enough only after an opening such as 'because' or 'although'.")
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="clause_joining", explanation=expl,
                 tags=["conventions", "boundaries", "dependent-clause"], est=45)


_BND_THIRD = {"because": ["few people were surprised", "the matter needed no explanation"],
              "after": ["few people were surprised", "the town sent a letter of thanks"],
              "even though": ["few people complained", "nobody lost heart"]}


def _dependent_second(rng, back):
    """A dependent clause in the middle: does it finish this sentence or open the next one?"""
    main, dep = back
    word = next(w for w in _BND_THIRD if dep.startswith(w))
    opens = rng.random() < 0.5
    a, rest = main.split()[-1], dep[len(word):].strip()
    b = f"{word} {rest.split()[0]}"
    tail = " ".join(rest.split()[1:])
    third = rng.choice(_BND_THIRD[word])
    text = f"{' '.join(main.split()[:-1])} ___ {tail}{', ' + third if opens else ''}."
    if not opens:
        text += f" {cap(rng.choice(_BND_THIRD[word]))}."
    stop = rng.choice([";", "."])
    second = f"{a}{stop} {b if stop == ';' else cap(b)}"
    none = f"{a} {b}"
    ds = [(f"{a}: {b}", f"A colon cannot come before a clause that begins with '{word}' here."),
          (f"{a} and {b}", f"'and' joins like parts, but what follows '{word}' is not a match for what comes before it.")]
    if opens:
        correct = (second, f"Correct. The '{word}' clause belongs to the statement after it, so the first sentence ends before '{word}'.")
        ds.append((none, f"This ties the '{word}' clause to the first statement and leaves the last part joined by a comma alone."))
    else:
        correct = (none, f"Correct. The '{word}' clause comes second and completes the first statement, so it attaches with no mark.")
        ds.append((second, f"The '{word}' clause is dependent; cut off from the main clause, it is a fragment."))
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="clause_joining",
                 explanation=(f"A clause that begins with '{word}' cannot stand alone. Look at what follows it: if another full clause comes "
                              "after a comma, the dependent clause opens that new sentence; if not, it belongs to the clause before it."),
                 tags=["conventions", "boundaries", "dependent-clause"], est=55)


# (first sentence, clause A, clause B, relation, a word that makes A dependent or None, last sentence)
_BND_PASS = [
    ("Honeybees communicate the location of flowers with a dance.",
     "A scout performs a looping figure eight on the comb", "the angle of the dance points toward the food", "addition", "When",
     "Other bees then fly off in that direction."),
    ("The town library was built in 1911 with a gift from a local merchant.",
     "The reading room still has its original oak tables", "the lamps were replaced last year", "contrast", "While",
     "Visitors rarely notice the change."),
    ("Mangrove forests line much of the island's southern coast.",
     "Their tangled roots slow incoming waves", "the shoreline behind them erodes far less", "cause", "Because",
     "Planners now protect the forests as a flood defense."),
    ("Nina spent the summer cataloging her grandmother's recipes.",
     "Many of the cards were written in pencil", "a few had faded almost completely", "cause", "Because",
     "She scanned each one before the writing disappeared."),
    ("The city's bike-share program began in April.",
     "Riders took twelve thousand trips in the first week", "the city ordered two hundred more bicycles", "cause", "After",
     "They will be on the streets by fall."),
    ("The telescope's original mirror measured two meters across.",
     "Engineers replaced it with a four-meter mirror", "distant galaxies came into view for the first time", "cause", "After",
     "Astronomers immediately asked for more observing time."),
    ("The marsh had lost nearly half its area since 1990.",
     "Volunteers replanted native grasses two springs ago", "bird sightings rose the following year", "cause", "After",
     "The count is repeated every May."),
    ("Caleb's robotics team entered its first regional competition in March.",
     "The robot's arm jammed during the opening round", "the team finished in the top ten", "contrast", "Although",
     "They have already started to redesign the arm."),
    ("The bakery's sourdough starter is more than forty years old.",
     "The owners feed it every morning before dawn", "it has never once failed to rise", "cause", "Because",
     "Regulars say they can taste its age."),
    ("A small startup designed the city's new transit app.",
     "The app was free to download", "it earned money from cafés near each stop", "contrast", "Although",
     "Investors took notice within months."),
    ("The old lighthouse stopped operating in 1987.",
     "Its lamp has been dark for decades", "a keeper still lives on the island", "contrast", "Although",
     "She leads tours for visitors every summer."),
    ("The coral nursery was built in a shallow lagoon.",
     "The fragments grow quickly on underwater frames", "divers can move them to damaged reefs within a year", "cause", "Because",
     "More than two thirds of them survive the move."),
]


@family(fill_in=True)
def bnd_passage(rng, difficulty):
    """Three-sentence passage; the junction blank is in the middle sentence."""
    lead, a, b, rel, sub, close = rng.choice(_BND_PASS)
    structure = rng.choice(["full", "opening"])
    left = f"{sub} {low(a)}" if structure == "opening" else a
    correct, ds = _junction(rng, structure, left, b, _BND_CONJ[rel])
    text = f"{lead} {' '.join(left.split()[:-1])} ___ {' '.join(b.split()[1:])}. {close}"
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="clause_joining",
                 explanation=f"Look at the middle sentence. {_JUNCTION_WHY[structure]}",
                 tags=["conventions", "boundaries", "passage"], est=55)


# People only: "the mice's reputation" and "the city's discovery" came out of a list of mixed nouns.
_OWNERS = [("teacher", "teachers"), ("coach", "coaches"), ("architect", "architects"), ("farmer", "farmers"), ("singer", "singers"),
           ("pilot", "pilots"), ("editor", "editors"), ("gardener", "gardeners"), ("player", "players"), ("neighbor", "neighbors"),
           ("artist", "artists"), ("engineer", "engineers"), ("designer", "designers"), ("student", "students"), ("sailor", "sailors")]


_OWNERS_IRREGULAR = [("child", "children"), ("woman", "women"), ("man", "men"), ("person", "people")]


# =========================================================================== #
# PUNCTUATION
# =========================================================================== #
# (words before the owner, words after it when it owns something, words after it when it owns nothing)
_POSS_FRAMES = [
    ("{D}", "design won several awards", "won several awards"),
    ("{D}", "request was approved after a short debate", "made a request after a short debate"),
    ("{D}", "results were published online in March", "published the results online in March"),
    ("Judges praised {d}", "performance twice", "twice for a careful performance"),
    ("Reporters described {d}", "answer as brief and clear", "as calm and well prepared"),
    ("Everyone in the hall admired {d}", "patience", "for staying so patient"),
    ("Nobody expected {d}", "plans to change", "to change the plans"),
    ("The newspaper printed {d}", "letter on the front page", None),
    ("The council thanked {d}", None, "for organizing the cleanup"),
]
# Determiners that fix the owner's number, so exactly one form fits
# ("this player's", "the three players'"). Without them "The ___ reputation"
# took either "player's" or "players'" and the key was a coin flip.
_POSS_DET = {"singular": ["this", "that"], "plural": ["the two", "the three", "both", "these"]}


@family(fill_in=True)
def punct_possessive(rng, difficulty):
    """One owner, several owners, or no owner at all: the same four forms of the noun."""
    pool = _OWNERS_IRREGULAR if difficulty == "hard" and rng.random() < 0.6 else _OWNERS
    one, many = rng.choice(pool)
    irregular = pool is _OWNERS_IRREGULAR
    plural = rng.random() < 0.5
    owns = rng.random() < 0.6
    lead, owned, plain = rng.choice([f for f in _POSS_FRAMES if f[1 if owns else 2]])
    det = rng.choice(_POSS_DET["plural" if plural else "singular"])
    lead = lead.format(D=cap(det), d=det)
    forms = {"one's": f"{one}'s", "many's": f"{many}'s" if irregular else f"{many}'", "one": one, "many": many}
    good = {(True, False): "one's", (True, True): "many's", (False, False): "one", (False, True): "many"}[owns, plural]
    owner = "plural" if plural else "singular"
    why = {"one's": f"This is the form for one owner, but '{det}' points to more than one." if owns else
           "An apostrophe shows ownership, and nothing here is owned: the noun is followed by "
           f"{'its verb' if lead == cap(det) else 'the words that describe it'}.",
           "many's": f"This is the form for more than one owner, but '{det}' points to one." if owns else
           "An apostrophe shows ownership, and nothing here is owned.",
           "one": "The plain noun does not show who owns what comes next." if owns else f"'{det}' calls for a plural noun.",
           "many": "A plain plural does not show ownership." if owns else f"'{det}' calls for a singular noun."}
    rule = ("a plural that does not end in -s takes 's" if irregular and plural else "a plural that ends in -s takes only an apostrophe"
            if plural else "a singular noun takes 's")
    correct = (forms[good], f"Correct. {cap(det)} is followed by a {owner} noun, and {rule} to show ownership." if owns else
               f"Correct. '{cap(det)}' needs a {owner} noun, and nothing here is owned, so there is no apostrophe.")
    text = f"{lead} ___ {owned if owns else plain}."
    if difficulty != "easy":
        text = rng.choice(["The article is short but fair. ", "The story ran in Sunday's paper. ", "The newsletter tells the rest. "]) + text
    return build(rng, fill(text, conv_stem(rng)), correct, [(forms[k], why[k]) for k in forms if k != good], subskill="punctuation",
                 explanation=(f"Ask two questions. How many people are meant? '{cap(det)}' says {'more than one' if plural else 'one'}. Does the "
                              f"noun own what follows? {'Yes, so it needs an apostrophe' if owns else 'No, so it has no apostrophe'}: "
                              f"'{forms[good]}'."),
                 tags=["conventions", "punctuation", "possessive"])


_TWO_THINGS = [("notebook", "cover"), ("letter", "envelope"), ("painting", "frame"), ("map", "border"), ("photograph", "caption"),
               ("report", "title page"), ("recipe", "last step"), ("violin", "case"), ("poem", "opening line"), ("boat", "hull")]


@family(fill_in=True)
def punct_two_nouns(rng, difficulty):
    """Two nouns in a row, plural or possessive: "the two singers' letters", "this singer's letter's envelope"."""
    one, many = rng.choice(_OWNERS)
    thing, part = rng.choice(_TWO_THINGS)
    kind = rng.choice(["many", "one", "part"])
    det = rng.choice(["the two", "both", "these"] if kind == "many" else ["this", "that"])
    good = {"many": f"{many}' {thing}s", "one": f"{one}'s {thing}s", "part": f"{one}'s {thing}'s"}[kind]
    options = {f"{many}' {thing}s": (f"This speaks of several {many}, but '{det}' points to one."),
               f"{one}'s {thing}s": (f"This speaks of one {one}, but '{det}' points to more than one." if kind == "many" else
                                     f"Without an apostrophe, '{thing}s' does not own the {part}."),
               f"{one}'s {thing}'s": (f"The apostrophe in '{thing}'s' claims that the {thing} owns the next word, and it does not."),
               f"{many} {thing}'s": f"The apostrophe is on the wrong noun: the {thing}{'s belong' if kind != 'part' else ' belongs'} to the {many if kind == 'many' else one}."}
    rest = f"{part} was missing" if kind == "part" else rng.choice(["were on display in the lobby", "were lost in the flood",
                                                                     "were sold at the spring fair", "are kept in a glass case"])
    lead = "" if difficulty == "easy" else rng.choice(["According to the program, ", "After the move, ", "To everyone's surprise, "])
    text = f"{lead}{det if lead else cap(det)} ___ {rest}."
    if difficulty == "hard":
        text += " " + rng.choice(["The curator wrote a note about it.", "Nobody could say why.", "The local paper ran a short story."])
    word = {"many": f"There are several {many}, so the owner is '{many}'' with the apostrophe after the -s; '{thing}s' is only a plural.",
            "one": f"There is one {one}, so the owner is '{one}'s'; '{thing}s' is only a plural.",
            "part": f"There is one {one}, who owns the {thing}, and the {part} belongs to the {thing}: both nouns show ownership."}[kind]
    return build(rng, fill(text, conv_stem(rng)), (good, f"Correct. {word}"), [(t, w) for t, w in options.items() if t != good],
                 subskill="punctuation", explanation=f"Take the two nouns one at a time and ask whether each owns something. {word}",
                 tags=["conventions", "punctuation", "possessive", "plural"], est=50)


# (sentence, the form that fits it, what the pronoun stands for, a phrase that puts a noun of the other number in between)
_ITS = [
    ("The museum{x} reopened ___ east wing after a two-year renovation", "its", "museum", "unlike the galleries nearby"),
    ("The spacecraft{x} adjusted ___ course as it approached the moon", "its", "spacecraft", "guided by two small computers"),
    ("The city{x} repaved ___ oldest streets last summer", "its", "city", "with help from three neighboring towns"),
    ("The novel{x} earned praise for ___ vivid descriptions of the coast", "its", "novel", "unlike the author's earlier books"),
    ("The river{x} changed ___ course after the flood", "its", "river", "swollen by weeks of storms"),
    ("The old oak{x} dropped most of ___ leaves in a single night", "its", "oak", "unlike the maples beside it"),
    ("The bridge{x} lost part of ___ north railing in the storm", "its", "bridge", "like many others in the county"),
    ("The divers{x} stored ___ tanks in the boathouse", "their", "divers", "after a long day at the reef"),
    ("The twin towers{x} lost ___ bells in the war", "their", "towers", "built by a single mason"),
    ("Both rivers{x} have changed ___ courses since 1900", "their", "rivers", "fed by the same glacier"),
    ("The cranes{x} build ___ nests among the reeds", "their", "cranes", "once a rare sight in this marsh"),
    ("The old maps{x} have lost most of ___ color", "their", "maps", "kept for years in a damp cellar"),
    ("The volunteers{x} planted ___ last trees at dusk", "their", "volunteers", "led by a retired teacher"),
    ("The two novels{x} owe ___ success to one critic", "their", "novels", "written by the same author"),
    ("The lab reported that ___ unlikely the samples were contaminated", "it's", "", ""),
    ("Residents say ___ been years since the fountain last worked", "it's", "", ""),
    ("The forecast suggests ___ going to rain all weekend", "it's", "", ""),
    ("The guide warned that ___ easy to lose the trail in fog", "it's", "", ""),
    ("Nobody can believe that ___ already December", "it's", "", ""),
    ("The notes explain why ___ unwise to plant before May", "it's", "", ""),
    ("The guides admit that ___ not sure of the way", "they're", "guides", ""),
    ("The players know ___ the youngest team in the league", "they're", "players", ""),
    ("The two witnesses insist ___ telling the truth", "they're", "witnesses", ""),
    ("The farmers say ___ tired of waiting for rain", "they're", "farmers", ""),
    ("The critics agree that ___ the director's best films", "they're", "films", ""),
    ("The sisters joke that ___ the only plumbers in town who sing", "they're", "sisters", ""),
]


@family(fill_in=True)
def punct_its(rng, difficulty):
    """its, it's, their, they're: an owner or a contraction, one thing or several."""
    want = rng.choice(["its", "it's", "their", "they're"])
    text, _, noun, bait = rng.choice([x for x in _ITS if x[1] == want])
    text = text.format(x=f", {bait}," if difficulty == "hard" and bait else "") + "."
    if difficulty == "medium" or (difficulty == "hard" and not bait):
        text = rng.choice(["The article in Sunday's paper is short. ", "The report leaves no doubt. ", "The notes from May are clear. "]) + text
    owner = want in ("its", "their")
    correct = (want, {"its": "Correct. 'its' shows that one thing owns what follows, and it has no apostrophe.",
                      "their": "Correct. 'their' shows that several people or things own what follows.",
                      "it's": "Correct. 'it's' stands for 'it is' or 'it has', which the sentence needs here.",
                      "they're": "Correct. 'they're' stands for 'they are', which the sentence needs here."}[want])
    why = {"its": f"'its' is singular, but the owner is '{noun}'." if owner else "'its' shows ownership; the sentence needs a subject and a verb.",
           "their": f"'their' is plural, but the owner is '{noun}'." if owner else "'their' shows ownership; the sentence needs a subject and a verb.",
           "it's": "'it's' means 'it is' or 'it has', and neither fits here." if owner else "'it's' is singular, but the subject is plural.",
           "they're": "'they're' means 'they are', which does not fit here." if owner else "'they're' is plural, but nothing plural is meant here."}
    expl = {"its": f"One thing, the {noun}, owns what follows, so the word is 'its'. The apostrophe in 'it's' marks a contraction.",
            "their": f"'{cap(noun)}' is plural and owns what follows, so the word is 'their'.",
            "it's": "Read the sentence with 'it is' or 'it has' in the blank: it works, so 'it's' is right.",
            "they're": "Read the sentence with 'they are' in the blank: it works, so 'they're' is right."}[want]
    return build(rng, fill(text, conv_stem(rng)), correct, [(w, why[w]) for w in why if w != want], subskill="punctuation",
                 explanation=expl, tags=["conventions", "punctuation", "its-its"])


def _marks(rng, left, right, good, why, right_why):
    """Four options that differ only in the mark between two words: comma, semicolon, colon, none."""
    a, b = left.split()[-1], right.split()[0]
    text = {",": f"{a}, {b}", ";": f"{a}; {b}", ":": f"{a}: {b}", "": f"{a} {b}"}
    return ((text[good], f"Correct. {right_why}"), [(text[m], why[m]) for m in (",", ";", ":", "") if m != good],
            f"{' '.join(left.split()[:-1])} ___ {' '.join(right.split()[1:])}".strip())


# (noun, extra information about it, rest of the sentence, a rest that fits only if the phrase
#  tells which one is meant, so that no commas belong around it; None if it cannot)
_APPOS = [
    ("The bridge", "built in 1902", "still carries traffic every day", "is stronger than the one built in 1950"),
    ("The novel", "her third in five years", "was finished in a rented cabin", None),
    ("The violin", "made in 1721", "sold at auction for a record price", "sounds warmer than the one made in 1950"),
    ("The mural", "painted by students", "was restored this summer", "is livelier than the one painted by professionals"),
    ("The engine", "rebuilt by volunteers", "started on the first try", "runs better than the one rebuilt at the factory"),
    ("The orchard", "planted after the war", "still bears fruit every autumn", "gives twice as much as the one planted before it"),
    ("The recipe", "handed down from her aunt", "calls for a pinch of nutmeg", "is better than the one printed in the newspaper"),
    ("The telescope", "the largest in the hemisphere", "sits on a remote plateau", None),
    ("Our guide", "a retired geologist", "pointed out fossils in the cliff", None),
    ("The festival", "now in its twentieth year", "draws visitors from three states", None),
    ("The tunnel", "dug entirely by hand", "is nearly a mile long", "took longer than the one dug by machine"),
    ("The author", "a former journalist", "grew up in a fishing village", None),
    ("The letter", "written in pencil", "has almost faded away", "is harder to read than the one written in ink"),
    ("The library", "designed by a local firm", "opened to the public in May", "cost less than the one designed by a famous architect"),
]


_PAIR = {",": ("comma", "a pair of commas"), " —": ("dash", "a pair of dashes"), ")": ("parenthesis", "a pair of parentheses")}


_OPEN = {",": ", ", " —": " — ", ")": " ("}


def _pair_marks(rng, head, inner, pred, kinds, side, bare=None):
    """An interruption with one of its two marks shown; the blank asks for the other one.

    ``side``: "close" (blank after the interruption) or "open" (blank before it). ``bare``:
    a rest of the sentence for which the phrase needs no marks at all."""
    kind = rng.choice(kinds + ([""] if bare else []))
    names = {",": "comma", " —": "dash", ")": "parenthesis", "": "no mark"}
    if side == "close":
        a, b = inner.split()[-1], (bare or pred if kind == "" else pred).split()[0]
        opts = {",": f"{a}, {b}", " —": f"{a} — {b}", ")": f"{a}) {b}", "": f"{a} {b}"}
        start = f"{head}{_OPEN[kind]}" if kind else f"{head} "
        rest = (bare if kind == "" else pred).split()[1:]
        text = f"{start}{' '.join(inner.split()[:-1])} ___ {' '.join(rest)}."
        shown = {",": "a comma opens", " —": "a dash opens", ")": "a parenthesis opens", "": "no mark opens"}[kind]
    else:
        a, b = head.split()[-1], inner.split()[0]
        opts = {",": f"{a}, {b}", " —": f"{a} — {b}", ")": f"{a} ({b}", "": f"{a} {b}"}
        end = {",": ",", " —": " —", ")": ")", "": ""}[kind]
        text = f"{' '.join(head.split()[:-1])} ___ {' '.join(inner.split()[1:])}{end} {bare if kind == '' else pred}."
        shown = {",": "a comma closes", " —": "a dash closes", ")": "a parenthesis closes", "": "no mark closes"}[kind]
    text = re.sub(r" +", " ", text).strip()
    if kind:
        correct = (opts[kind], f"Correct. In this sentence {shown} the interruption, so its partner must be {_PAIR[kind][1].replace('a pair of commas', 'a comma').replace('a pair of dashes', 'a dash').replace('a pair of parentheses', 'a parenthesis')} too.")
        why = {m: (f"With no mark here, the interruption is {'never closed' if side == 'close' else 'never opened'}." if m == "" else
                   f"The two marks must match: a {names[m]} cannot be paired with the {names[kind]}.") for m in opts if m != kind}
        expl = (f"The words '{inner}' interrupt the sentence and need the same kind of mark on both sides. Here {shown} them, so the "
                f"other side takes {'a ' + names[kind]}.")
    else:
        correct = (opts[""], "Correct. These words tell which one is meant, so no marks set them off.")
        why = {m: f"A {names[m]} on one side only would leave the pair unfinished, and these words tell which one is meant, so they take no marks."
               for m in opts if m}
        expl = (f"The sentence compares two of a kind, and '{inner}' tells which one is meant. Words that the reader needs are not set off: no mark "
                f"{'opens' if side == 'close' else 'closes'} them, and none belongs on the other side.")
    return text, correct, [(opts[m], why[m]) for m in opts if m != kind], expl


@family(fill_in=True)
def punct_nonrestrictive(rng, difficulty):
    """Extra information is set off on both sides; information the reader needs is not."""
    head, inner, pred, bare = rng.choice(_APPOS if difficulty == "easy" or rng.random() < 0.4 else [x for x in _APPOS if x[3]])
    text, correct, ds, expl = _pair_marks(rng, head, inner, pred, [",", " —"] if difficulty != "easy" else [",", ","], "close", bare)
    if difficulty == "hard":
        text += " " + rng.choice(["The guidebook gives it a full page.", "Few visitors know the difference.", "The newsletter tells the whole story."])
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation", explanation=expl,
                 tags=["conventions", "punctuation", "nonrestrictive"], est=50)


_SERIES = [
    ("At the market Lena bought", ["apples", "fresh bread", "a jar of honey"], ""),
    ("The expedition carried", ["two tents", "a satellite phone", "a week of dried food"], ""),
    ("The course covers", ["grammar", "composition", "public speaking"], ""),
    ("The garden attracts", ["bees", "butterflies", "hummingbirds"], " all summer"),
    ("The museum's collection includes", ["maps", "ship models", "sailors' letters"], ""),
    ("Before the storm the crew", ["secured the sails", "checked the radio", "closed the hatches"], ""),
    ("For the recital Omar practiced", ["scales", "two sonatas", "a short piece of his own"], ""),
    ("The trail passes", ["a waterfall", "an old mill", "a stone chapel"], ""),
    ("The report recommends", ["smaller classes", "longer lunch periods", "a new gym"], ""),
    ("The documentary features", ["farmers", "fishermen", "lighthouse keepers"], " from the coast"),
    ("The workshop teaches", ["welding", "basic carpentry", "small-engine repair"], ""),
    ("The exhibit traces the history of", ["the harbor", "the cannery", "the ferry line"], ""),
    ("The hikers packed", ["a compass", "two liters of water", "an extra sweater"], ""),
    ("The playlist mixes", ["jazz", "folk ballads", "early electronic music"], ""),
    ("The clinic treats", ["sprains", "minor burns", "seasonal allergies"], ""),
    ("The grant funds", ["new microscopes", "summer internships", "a visiting lecturer"], ""),
    ("The ferry carries", ["cars", "bicycles", "the island's mail"], " every morning"),
    ("The archive preserves", ["letters", "ledgers", "hand-drawn maps"], ""),
    ("The bakery's shelves hold", ["rye loaves", "seeded rolls", "a single wheel of cheese"], ""),
    ("The clinic's staff includes", ["two nurses", "a dentist", "a visiting pediatrician"], ""),
]


@family(fill_in=True)
def punct_series(rng, difficulty):
    """What separates the items of a list: commas, semicolons when the items hold commas
    of their own, and nothing between two items joined by 'and'."""
    kind = rng.choice({"easy": ["three", "three", "two"], "medium": ["three", "two", "complex"], "hard": ["three", "two", "complex"]}[difficulty])
    if kind == "complex":
        lead, items = rng.choice(_SEMI_LISTS)
        (a1, a2), (b1, b2), (c1, c2) = items
        left, right = f"{lead} {a1}, {a2}", f"{b1}, {b2}; and {c1}, {c2}."
        good, right_why = ";", "The items have commas inside them, so semicolons separate them, here as before the last one."
        why = {",": "A comma here does not match the semicolon before the last item, and it hides where one item ends.",
               ":": "A colon introduces a list; it cannot separate the items of one.", "": "Without a mark, two items run together."}
        expl = "Look at the rest of the list. Its items contain commas, and a semicolon stands before the last one, so a semicolon separates the first two as well."
    else:
        lead, items, tail = rng.choice(_SERIES)
        a, b, c = items
        if kind == "three":
            left, right = f"{lead} {a}", f"{b}, and {c}{tail}."
            good, right_why = ",", "Commas separate the items of a simple list."
            why = {";": "Semicolons separate items only when the items themselves contain commas.",
                   ":": "A colon introduces a list; it cannot separate the items of one.", "": "Without a mark, the first two items run together."}
            expl = "The list has three simple items. A comma separates the first from the second, just as one separates the second from the third."
        else:
            left, right = f"{lead} {a}", f"and {b}{tail}."
            good, right_why = "", "Two items joined by 'and' need no mark between them."
            why = {",": "A comma is not used between two items joined by 'and'.", ";": "A semicolon cannot stand between two items joined by 'and'.",
                   ":": "A colon introduces a list; it cannot come before 'and'."}
            expl = "Only two items are joined here, and 'and' does that alone. Commas come in when there are three or more."
    correct, ds, text = _marks(rng, left, right, good, why, right_why)
    if difficulty == "hard":
        text = rng.choice(["The program is printed on the back. ", "The notice went up on Monday. ", "The report is one page long. "]) + text
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation", explanation=expl,
                 tags=["conventions", "punctuation", "series"])


_NO_COMMA = [
    ("The students who finished early", "left", "the hall quietly"),
    ("The researchers at the marine station", "measured", "the water temperature daily"),
    ("A sudden change in the wind", "pushed", "the sailboat toward the rocks"),
    ("The bakery on the corner", "sells", "pastries until noon"),
    ("The committee that reviewed the plan", "rejected", "its original budget"),
    ("Visitors to the observatory", "can see", "four planets on a clear night"),
    ("The engineers who designed the dam", "monitored", "its sensors around the clock"),
    ("The letters discovered in the attic", "describe", "life on the frontier"),
    ("The mural outside the station", "shows", "the town's founding families"),
    ("Everyone on the night shift", "praised", "the new schedule"),
    ("The sculptures along the waterfront", "attract", "photographers at sunset"),
    ("The first bus of the morning", "leaves", "the depot at five"),
    ("Whoever wins the raffle", "receives", "two tickets to the concert"),
    ("The apples from the upper orchard", "ripen", "a week earlier than the rest"),
    ("The old map in the lobby", "marks", "the location of the original well"),
    ("The violinist who joined last year", "performs", "the solo in the second movement"),
    ("The ferry that leaves at dawn", "carries", "the island's mail"),
    ("A thick fog over the harbor", "delayed", "the morning crossings"),
    ("The bakers on the early shift", "shape", "three hundred loaves before six"),
    ("The marker hidden in the tall grass", "dates", "from the first survey"),
]


# (opening dependent clause, main clause)
_ONE_COMMA = [
    ("When the storm finally passed", "the crew returned to the dock"),
    ("Because the road had flooded", "the school opened two hours late"),
    ("As the tide rose", "the divers climbed back into the boat"),
    ("After the last guests left", "the staff folded the chairs"),
    ("Although the trail is short", "the climb takes most hikers an hour"),
    ("Once the glue has dried", "the frame can hold a heavy mirror"),
    ("If the test batch fails", "the baker starts over with new yeast"),
    ("While the orchestra rehearsed", "the stagehands hung the lights"),
    ("Before the museum opens", "the guards check every window"),
    ("Since the new bridge opened", "the ferry has carried half as many cars"),
    ("Until the parts arrive", "the old pump will run at half speed"),
    ("When the whistle blew", "the players left the field"),
    ("Because the soil was dry", "the seeds sprouted a week late"),
    ("Although the letter was short", "the reply ran to six pages"),
    ("Whenever the river rises", "the farmers move their cattle uphill"),
    ("Because the only key was lost", "the locksmith drilled out the lock"),
    ("Although the engine was cold", "the truck started on the first try"),
    ("When the second bell rang", "the actors took their places"),
    ("If the wind shifts", "the balloon crew waits another day"),
    ("As the lights dimmed", "the audience stopped talking"),
    ("Unless the snow melts", "the upper trail stays closed until June"),
    ("Because the map was old", "the route took them past a missing bridge"),
]


@family(fill_in=True)
def punct_no_comma(rng, difficulty):
    """No mark inside subject + verb + object; a comma after an opening clause; a semicolon
    between two full clauses. The same four marks are offered every time."""
    kind = rng.choice({"easy": ["core", "core", "opening"], "medium": ["core", "opening", "clauses"], "hard": ["core", "opening", "clauses"]}[difficulty])
    if kind == "core":
        subj, verb, obj = rng.choice(_NO_COMMA)
        if rng.random() < 0.6:
            left, right, what = subj, f"{verb} {obj}.", "the subject from its verb"
        else:
            left, right, what = f"{subj} {verb}", f"{obj}.", "the verb from the words that complete it"
        good, right_why = "", f"Nothing separates {what}."
        why = {m: f"A {n} must not separate {what}." for m, n in ((",", "comma"), (";", "semicolon"), (":", "colon"))}
        expl = f"Take away the extra words and the sentence is one simple clause. No mark may separate {what}, however long the subject is."
    elif kind == "opening":
        left, right = rng.choice(_ONE_COMMA)
        right += "."
        good, right_why = ",", "One comma marks the end of the opening dependent clause."
        why = {";": "A semicolon needs an independent clause on each side; the opening clause is dependent.",
               ":": "A colon must follow a complete sentence; the opening clause is not one.",
               "": "Without a comma the opening clause runs straight into the main clause."}
        expl = f"'{left}' cannot stand alone, so a comma ties it to the main clause that follows."
    else:
        left, right, _, _, _ = rng.choice([x for x in _BND if x[2] == "contrast"])
        right += "."
        good, right_why = ";", "A semicolon joins two independent clauses."
        why = {",": _SPLICE, "": _FUSED, ":": "A colon introduces a list or an explanation; the second clause here goes against the first."}
        expl = "Both parts could stand as sentences, so a semicolon joins them. A comma alone is not strong enough."
    correct, ds, text = _marks(rng, left, right, good, why, right_why)
    if difficulty != "easy":
        text = rng.choice(["The local paper had the story. ", "The notes are short. ", "The report says little more. "]) + text
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation", explanation=expl,
                 tags=["conventions", "punctuation", "unnecessary-comma"])


# (first sentence, words before the blank, words after it, noun in every form (one, one's, many, many's), the right form, last sentence)
_POSS_PASS = [
    ("Many sea turtles return to the beach where they hatched.", "A", "sense of direction depends on Earth's magnetic field.",
     ("turtle", "turtle's", "turtles", "turtles'"), 1, "Researchers tag the females to track their journeys."),
    ("The school's robotics club meets in a converted woodshop.", "The", "have won three regional titles.",
     ("student", "student's", "students", "students'"), 2, "A fourth competition is scheduled for March."),
    ("Three builders bid on the harbor contract.", "All three", "proposals were reviewed over the summer.",
     ("builder", "builder's", "builders", "builders'"), 3, "The council chose the lowest bid."),
    ("The children planted a vegetable garden behind the library.", "One", "beans climbed the fence by July.",
     ("child", "child's", "children", "children's"), 1, "The harvest went to a food bank."),
    ("Mateo learned to carve wooden birds at the age of ten.", "Both of his", "tools now hang above his workbench.",
     ("grandmother", "grandmother's", "grandmothers", "grandmothers'"), 3, "He has carved more than two hundred birds."),
    ("Two divers mapped the sunken ferry last summer.", "Both", "photographs were published in a regional magazine.",
     ("diver", "diver's", "divers", "divers'"), 3, "A museum has asked to display them."),
    ("The clinic was founded by nurses from the valley.", "The five", "are named on a plaque above the entrance.",
     ("woman", "woman's", "women", "women's"), 2, "A photograph inside shows them on opening day."),
    ("Every ferry on this route carries a mechanic.", "The oldest", "engine room is no bigger than a closet.",
     ("ferry", "ferry's", "ferries", "ferries'"), 1, "The mechanic keeps the tools in a lunch box."),
    ("The library's photograph archive was nearly lost in a flood.", "Several", "dried each print by hand.",
     ("volunteer", "volunteer's", "volunteers", "volunteers'"), 2, "The work took most of a winter."),
    ("The coastal trail reopened after a year of repairs.", "Two local", "footbridges replaced the old stepping stones.",
     ("carpenter", "carpenter's", "carpenters", "carpenters'"), 3, "Hikers returned within days."),
    ("The orchestra has only one harpist.", "This", "also plays the organ on Sundays.",
     ("musician", "musician's", "musicians", "musicians'"), 0, "She has never missed a concert."),
    ("The town's oldest newspaper closed in 2009.", "Its last", "still writes a column for a weekly in the next county.",
     ("editor", "editor's", "editors", "editors'"), 0, "Readers send letters every week."),
]


@family(fill_in=True, small_space=True)
def punct_passage(rng, difficulty):
    """Mini passage: plural, possessive or neither, with the blank in the second sentence."""
    lead, before, after, forms, k, close = rng.choice(_POSS_PASS)
    owns, plural = k in (1, 3), k in (2, 3)
    why = ["The plain noun does not show who owns what follows." if owns else f"'{before}' calls for a plural noun.",
           f"This is the form for one owner, but '{before}' points to more than one." if owns else "Nothing here is owned, so there is no apostrophe.",
           "A plain plural does not show ownership." if owns else f"'{before}' calls for a singular noun.",
           f"This is the form for more than one owner, but '{before}' points to one." if owns else "Nothing here is owned, so there is no apostrophe."]
    correct = (forms[k], ["Correct. One person is meant, and nothing is owned here.", "Correct. One owner: the singular noun takes 's.",
                          "Correct. More than one is meant, and nothing is owned here.",
                          f"Correct. More than one owner: {'a plural in -s takes an apostrophe alone' if forms[3].endswith(chr(39)) else 'a plural without -s takes ' + chr(39) + 's'}."][k])
    aside = {"easy": "", "medium": "", "hard": rng.choice(["As visitors soon learn, ", "Perhaps surprisingly, ", "By all accounts, "])}[difficulty]
    text = f"{lead} {aside}{low(before) if aside else before} ___ {after}" + ("" if difficulty == "easy" else f" {close}")
    return build(rng, fill(text, conv_stem(rng)), correct, [(forms[i], why[i]) for i in range(4) if i != k], subskill="punctuation",
                 explanation=(f"'{cap(before)}' points to {'more than one' if plural else 'one'}, and the noun "
                              f"{'owns what follows' if owns else 'does not own what follows'}, so the form is '{forms[k]}'."),
                 tags=["conventions", "punctuation", "passage"], est=55)


@family(fill_in=True)
def punct_paired(rng, difficulty):
    """Interrupting phrase: the opening mark must match the closing one that is shown."""
    head, inner, pred, bare = rng.choice(_APPOS)
    text, correct, ds, expl = _pair_marks(rng, head, inner, pred, [",", " —", ")"], "open", bare)
    if difficulty == "hard":
        text = f"{text[:-1]}{rng.choice([', as the plaque explains', ', or so the story goes', ', according to the brochure'])}."
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation", explanation=expl,
                 tags=["conventions", "punctuation", "paired-punctuation"], est=50)


# =========================================================================== #
# PRONOUNS (case)
# =========================================================================== #
_PRON_SETS = {  # pronoun -> (subject, object, possessive, reflexive, label)
    "I": ("I", "me", "my", "myself"), "he": ("he", "him", "his", "himself"),
    "she": ("she", "her", "her", "herself"), "we": ("we", "us", "our", "ourselves"),
    "they": ("they", "them", "their", "themselves"),
}
_PRON_VERBS_OBJ = ["thanked", "invited", "called", "emailed", "congratulated", "interviewed",
                   "photographed", "reminded"]
_PRON_SUBJ_PAIRS = [("finished", "the survey"), ("presented", "the final report"),
                    ("organized", "the fundraiser"), ("led", "the cleanup"),
                    ("rehearsed", "the duet"), ("mapped", "the trail"),
                    ("planted", "the garden"), ("repaired", "the mural")]
_PRON_AGENTS = ["The coach", "The editor", "The mayor", "The curator", "The principal",
                "The judges", "The reporter", "The director"]
_PRON_TIMES = ["after the match", "before the ceremony", "at the end of the tour",
               "once the results were posted", "during the intermission"]


@family(fill_in=True)
def pron_compound(rng, difficulty):
    """Compound subjects/objects: test the pronoun alone to hear the case."""
    key = rng.choice(list(_PRON_SETS))
    subj, obj, poss, refl = _PRON_SETS[key]
    name = rng.choice(NAMES)
    role = rng.choice(["subject", "object"])
    if role == "object":
        agent = rng.choice(_PRON_AGENTS)
        verb = rng.choice(_PRON_VERBS_OBJ)
        time = rng.choice(_PRON_TIMES)
        order = rng.random() < 0.5
        pair = f"{name} and ___" if order else f"___ and {name}"
        text = f"{agent} {verb} {pair} {time}."
        correct = (obj, f"Correct. The pronoun is an object of '{verb},' so it takes the "
                        f"objective case '{obj}'. Test it alone: '{agent} {verb} {obj}.'")
        ds = [(subj, f"'{subj}' is subjective case; drop '{name}' and you would not say "
                     f"'{agent} {verb} {subj}.'"),
              (refl, "A reflexive pronoun needs the same person as the subject earlier in the clause."),
              (poss if poss != obj else "mine", "A possessive cannot be the object of the verb here.")]
        if poss == obj:
            ds[2] = ("hers" if key == "she" else "mine", "A possessive pronoun cannot be the object here.")
    else:
        verb, thing = rng.choice(_PRON_SUBJ_PAIRS)
        tail = rng.choice(["ahead of schedule", "over the weekend", "without any help",
                           "in record time"])
        text = f"{name} and ___ {verb} {thing} {tail}."
        correct = (subj, f"Correct. The pronoun is part of the subject, so it takes the "
                         f"subjective case '{subj}'. Test it alone: '{cap(subj)} {verb} {thing}.'")
        ds = [(obj, f"'{obj}' is objective case; you would not say '{cap(obj)} {verb} {thing}.'"),
              (refl, "A reflexive pronoun cannot serve as a subject."),
              (poss, f"'{poss}' is possessive and cannot act as the subject.")]
        if poss == obj:
            ds[2] = ("hers" if key == "she" else poss, "A possessive pronoun cannot act as the subject.")
    if difficulty != "easy":
        text = rng.choice(["According to the newsletter, ", "As everyone expected, ",
                           "To nobody's surprise, "]) + soft_low(text)
    if difficulty == "hard":
        text = text + " " + rng.choice(["The photograph ran in the paper the next day.",
                                        "Nobody mentioned it again.",
                                        "The story was retold for years."])
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="pronouns",
                 explanation=("Remove the other person from the compound and say the sentence "
                              "with the pronoun alone; the case that sounds right is the right one."),
                 tags=["conventions", "pronouns", "compound"])


_PERSONS = ["the scientist", "the author", "the candidate", "the musician", "the engineer",
            "the teacher", "the architect", "the journalist", "the volunteer", "the researcher",
            "the coach", "the director"]
_WHO_ACTS = ["designed the experiment", "wrote the report", "led the project", "won the award",
             "solved the puzzle", "organized the event", "restored the mural"]
_WHOM_ACTS = ["the committee selected", "the judges praised", "the editor hired",
              "the students admired", "the panel interviewed", "everyone trusted"]
_WHOSE_THINGS = ["first novel became a bestseller", "research changed the field",
                 "design won the competition", "voice carried across the hall",
                 "idea launched the company", "photographs toured the country"]
_WHO_FRAMES = ["The prize went to {p} ___ {a}.", "Reporters interviewed {p} ___ {a}.",
               "{P} ___ {a} spoke briefly at the ceremony.", "Few people know {p} ___ {a}."]
_WHICH_FRAMES = ["Visitors still ask about {p}, ___ {a}.", "The article describes {p}, ___ {a}.",
                 "Two of the photographs show {p}, ___ {a}."]


@family(fill_in=True)
def pron_who_whom(rng, difficulty):
    """who / whom / whose / which, chosen so no wording tell appears ('who' is always
    the shortest option, so it is right in a little over a quarter of the questions)."""
    person = rng.choice(_PERSONS)
    kinds = {"easy": ["who", "whose", "which"], "medium": ["who", "whom", "whose"],
             "hard": ["who", "whom", "whose", "whom_prep"]}[difficulty]
    kind = rng.choices(kinds, weights=[3 if k == "who" else 4 for k in kinds])[0]
    frame = rng.choice(_WHO_FRAMES)
    if kind == "who":
        act = rng.choice(_WHO_ACTS)
        correct = ("who", "Correct. The pronoun is the subject of the verb that follows, so 'who' is required.")
        ds = [("whom", "'whom' is for objects; here the pronoun is the subject of the verb."),
              ("which", "'which' refers to things, not people."),
              ("whose", "'whose' is possessive and does not fit as the subject.")]
        expl = f"The pronoun does the action '{act}', so it is a subject: 'who'."
    elif kind == "whom":
        act = rng.choice(_WHOM_ACTS)
        correct = ("whom", "Correct. The pronoun is the object of the verb that follows, so 'whom' is required.")
        ds = [("who", "'who' is subjective; here the pronoun is the object of the verb."),
              ("which", "'which' refers to things, not people."),
              ("whose", "'whose' is possessive and does not fit as the object.")]
        expl = f"Rewrite the clause: '{act} him/her' — an object, so 'whom'."
    elif kind == "whom_prep":
        act = rng.choice(["the award was given", "the letter was addressed", "the lab was named",
                          "the team owed its success"])
        if act == "the lab was named":
            act = "the lab was handed over"
        correct = ("to whom", "Correct. After a preposition the pronoun is an object: 'to whom'.")
        ds = [("to who", "'who' is subjective and cannot be the object of a preposition."),
              ("whom", "The preposition 'to' is needed to complete the idiom with the verb that follows."),
              ("to which", "'which' refers to things, not people.")]
        expl = "A pronoun that is the object of a preposition takes the objective case: 'to whom'."
    elif kind == "which":
        frame = rng.choice(_WHICH_FRAMES)
        person = rng.choice(["the mural", "the bridge", "the novel", "the telescope", "the recipe"])
        act = rng.choice({"the mural": ["was finished last year", "covers an entire wall"],
                          "the bridge": ["took a decade to complete", "opened in 1902"],
                          "the novel": ["won a national prize", "took a decade to complete"],
                          "the telescope": ["sits on a remote plateau", "opened in 1902"],
                          "the recipe": ["calls for rye flour", "won first prize at the fair"]}[person])
        correct = ("which", "Correct. 'which' refers to a thing.")
        ds = [("who", "'who' refers to people, not things."),
              ("whom", "'whom' refers to people, not things."),
              ("whose", "'whose' is possessive and does not fit here.")]
        expl = f"'{person}' is a thing, so the relative pronoun is 'which'."
    else:
        act = rng.choice(_WHOSE_THINGS)
        correct = ("whose", "Correct. The pronoun shows possession of the noun that follows, so 'whose' is required.")
        ds = [("who's", "'who's' means 'who is'; possession needs 'whose'."),
              ("who", "'who' is subjective and cannot show possession."),
              ("whom", "'whom' is objective and cannot show possession.")]
        expl = "The pronoun owns the noun after it, so the possessive 'whose' is needed."
    text = frame.format(p=person, P=cap(person), a=act)
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="pronouns",
                 explanation=expl, tags=["conventions", "pronouns", "relative"])


_PREP_FRAMES = [
    ("The invitation was addressed to {n} and ___", "to"),
    ("Just between you and ___, the plan has a flaw", "between"),
    ("The award will be shared among the finalists and ___", "among"),
    ("Everyone except {n} and ___ had already left", "except"),
    ("The manager saved the best seats for {n} and ___", "for"),
    ("Nobody besides {n} and ___ knew the combination", "besides"),
]


@family(fill_in=True)
def pron_preposition(rng, difficulty):
    """Objects of prepositions, including 'between you and me' and we/us + noun."""
    key = rng.choice(["I", "he", "she", "they", "we"])
    subj, obj, poss, refl = _PRON_SETS[key]
    name = rng.choice(NAMES)
    if difficulty == "hard" and rng.random() < 0.5:
        # we/us + noun appositive
        role = rng.choice(["subject", "object"])
        group = rng.choice(["volunteers", "students", "residents", "cyclists", "musicians"])
        if role == "subject":
            text = f"___ {group} finished the cleanup before noon."
            correct = ("We", f"Correct. Drop '{group}': 'We finished the cleanup.' The pronoun is the subject.")
            ds = [("Us", f"Drop '{group}' and 'Us finished' is clearly wrong; the subject needs 'We'."),
                  ("Ourselves", "A reflexive pronoun cannot be a subject."),
                  ("Our", "A possessive cannot be the subject of the sentence.")]
        else:
            text = f"The mayor thanked ___ {group} for finishing the cleanup before noon."
            correct = ("us", f"Correct. Drop '{group}': 'The mayor thanked us.' The pronoun is an object.")
            ds = [("we", f"Drop '{group}' and 'thanked we' is clearly wrong; an object needs 'us'."),
                  ("ourselves", "The subject is 'the mayor,' so a reflexive pronoun does not fit."),
                  ("our", "A possessive cannot be the object here.")]
        expl = "Say the sentence without the noun that follows the pronoun; the case that works is correct."
    else:
        frame, prep = rng.choice(_PREP_FRAMES)
        text = frame.format(n=name) + "."
        correct = (obj, f"Correct. The pronoun is an object of the preposition '{prep}', so it "
                        f"takes the objective case '{obj}'.")
        ds = [(subj, f"'{subj}' is subjective; a preposition's object needs the objective case."),
              (refl, "A reflexive pronoun is used only when the subject acts on itself."),
              (poss if poss != obj else ("hers" if key == "she" else "mine"),
               "A possessive cannot be the object of a preposition here.")]
        expl = (f"'{prep}' is a preposition, and every pronoun that follows it is an object: "
                f"'{prep} {name} and {obj}'.")
        if difficulty != "easy":
            text = rng.choice(["As it turned out, ", "In the end, ", "Strangely enough, "]) + low(text)
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="pronouns",
                 explanation=expl, tags=["conventions", "pronouns", "preposition"])


# Reflexive frames spell out that the subject acts on itself (no teacher, alone,
# "{P} own" mistake): with a bare "{N} taught ___ to read music", the object
# "him"/"her" (someone else) was just as grammatical as "himself"/"herself".
_REFL = [
    ("With no teacher in town, {N} taught ___ to read music from library books", True),
    ("Since the missed step had been {P} own mistake, {N} blamed ___ for the delay", True),
    ("Having met the deadline on {P} own, {N} treated ___ to a day off", True),
    ("Alone backstage, {N} quietly reminded ___ to breathe before the speech", True),
    ("Please send the revised forms to {N} or ___", False),
    ("The committee invited {N} and ___ to present the plan", False),
    ("The tickets were reserved for {N} and ___", False),
    ("Questions should be directed to {N} or ___", False),
]


@family(fill_in=True)
def pron_reflexive(rng, difficulty):
    """Reflexive pronouns only when the subject acts on itself; 'myself' is not a polite 'me'."""
    frame, needs_refl = rng.choice(_REFL)
    name = rng.choice(NAMES)
    s, o, p, r = pron(name)
    if needs_refl:
        correct = (r, f"Correct. {name} is both the subject and the object, so the reflexive "
                      f"'{r}' is required.")
        ds = [(o, f"'{o}' would refer to a different person; the subject acts on {r}."),
              (s, f"'{s}' is subjective case and cannot be the object."),
              (f"{s} {r}", f"'{s}' is subjective, and doubling the pronoun is ungrammatical here.")]
        expl = "When the subject and the object are the same person, use the reflexive pronoun."
    else:
        correct = ("me", "Correct. The pronoun is an object, so 'me' is needed; a reflexive "
                         "pronoun requires 'I' as the subject of the clause.")
        ds = [("myself", "'myself' is reflexive and needs 'I' as the subject earlier in the clause; "
                         "it is not a formal substitute for 'me'."),
              ("I", "'I' is subjective, but the pronoun here is an object."),
              ("my", "A possessive cannot stand alone as an object here.")]
        expl = ("A reflexive pronoun reflects the subject; when the subject is someone else, "
                "the plain object form 'me' is correct.")
    text = frame.format(N=name, P=p) + "."
    if difficulty != "easy" and not needs_refl:
        text = rng.choice(["Before the recital, ", "After the vote, ", "That winter, "]) + soft_low(text)
    if difficulty == "hard":
        text = text + " " + rng.choice(["It made a surprising difference.", "No one argued.",
                                        "The change was permanent."])
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="pronouns",
                 explanation=expl, tags=["conventions", "pronouns", "reflexive"])


_PRON_PASS = [
    ("Lena and her brother run a small bookshop near the station.",
     "Customers often ask {X} and ___ for recommendations", "object", "Lena",
     "Both of them are happy to oblige."),
    ("The debate team traveled to the state finals in April.",
     "The coach praised Omar and ___ for the closing argument", "object", "Omar",
     "The trophy now sits in the school lobby."),
    ("Priya and Diego restored a 1950s radio over the winter.",
     "By March, Diego and ___ had it playing again", "subject", "Diego",
     "They sold it at the spring fair."),
    ("Theo organizes the neighborhood cleanup every spring.",
     "This year, Theo and ___ collected forty bags of litter", "subject", "Theo",
     "The city sent a thank-you note."),
    ("Two students, Hana and Felix, mapped every tree on campus.",
     "The dean invited Hana and ___ to present the map to the trustees", "object", "Hana",
     "The map is now posted at the main gate."),
    ("Nadia and I entered the robotics contest as a team of two.",
     "In the final round, Nadia and ___ repaired a broken sensor in under a minute", "subject", "Nadia",
     "We finished third."),
]


@family(fill_in=True)
def pron_passage(rng, difficulty):
    """Mini passage: the pronoun's case depends on the middle sentence's structure."""
    lead, mid, role, partner, close = rng.choice(_PRON_PASS)
    key = rng.choice(["I", "he", "she", "we", "they"])
    if "I " in lead or "Nadia and I" in lead:
        key = "I"
    subj, obj, poss, refl = _PRON_SETS[key]
    if role == "subject":
        correct = (subj, f"Correct. '{partner} and ___' is the subject of the sentence, so the "
                         f"subjective case '{subj}' is needed.")
        ds = [(obj, f"'{obj}' is objective; test it alone: '{cap(obj)} had it playing' sounds wrong."),
              (refl, "A reflexive pronoun cannot be part of a subject."),
              (poss if poss != obj else ("hers" if key == "she" else "mine"),
               "A possessive cannot act as the subject.")]
    else:
        correct = (obj, f"Correct. '{partner} and ___' is an object of the verb, so the objective "
                        f"case '{obj}' is needed.")
        ds = [(subj, f"'{subj}' is subjective; test it alone and the sentence would read "
                     f"'...{subj}', which is wrong."),
              (refl, "A reflexive pronoun needs the same person as the subject of the clause."),
              (poss if poss != obj else ("hers" if key == "she" else "mine"),
               "A possessive cannot be the object here.")]
    mid_s = mid.format(X=partner) + "."
    if difficulty == "easy":
        text = f"{lead} {mid_s}"
    else:
        text = f"{lead} {mid_s} {close}"
    if difficulty == "hard":
        text = text.replace(mid_s, rng.choice(["Not surprisingly, ", "As the local paper reported, ",
                                               "By all accounts, "]) + soft_low(mid_s))
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="pronouns",
                 explanation=("Find the pronoun's job in its own sentence (subject or object) and "
                              "choose the matching case; test by dropping the other name."),
                 tags=["conventions", "pronouns", "passage"], est=55)


@family(fill_in=True)
def pron_clause_options(rng, difficulty):
    """Whole relative clauses as options (who/whom inside a longer clause)."""
    person = rng.choice(_PERSONS)
    name = rng.choice(NAMES)
    if rng.random() < 0.5:
        act = rng.choice(_WHO_ACTS)
        correct = (f"who {act}", "Correct. 'who' is the subject of the verb in the clause.")
        ds = [(f"whom {act}", "'whom' is objective, but the pronoun is doing the action.")]
        pool = [(act, "With no 'who,' a second verb is added to a sentence that already has one."),
                (f"which {act}", "'which' cannot refer to a person."),
                (f"whose {act}", "'whose' is possessive and leaves the clause without a subject."),
                (f"who they {act}", "The clause already has 'who' as its subject; 'they' is one too many.")]
    else:
        act = rng.choice(_WHOM_ACTS)
        correct = (f"whom {act}", "Correct. The pronoun is the object of the clause's verb, so 'whom'.")
        ds = [(f"who {act}", "'who' is subjective, but the clause already has a subject; the pronoun is its object.")]
        pool = [(f"which {act}", "'which' cannot refer to a person."),
                (f"whose {act}", "'whose' is possessive, and nothing here belongs to the person."),
                (f"that {act}, whom", "This doubles the relative pronoun and makes the clause ungrammatical."),
                (f"whom {act} them", "'whom' is already the object of the verb; 'them' repeats it.")]
    frames = [f"{name} introduced {person} ___.", f"Everyone wanted to meet {person} ___.",
              f"The documentary profiles {person} ___."]
    text = rng.choice(frames)
    if difficulty == "hard":
        text = text.replace(" ___", ", a longtime friend of the family, ___")
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="pronouns",
                 explanation=("Look inside the relative clause: if the pronoun performs the verb, "
                              "use 'who'; if it receives the action, use 'whom'."),
                 tags=["conventions", "pronouns", "clause-options"], est=50)


# =========================================================================== #
# MODIFIERS
# =========================================================================== #
# (opening modifier, correct noun, wrong noun 1, wrong noun 2, wrong noun 3,
#  predicate, lead sentence, closing sentence)
_MODIFIERS = [
    ("Walking through the old town,", "the travelers", "the cobblestones", "the photographs", "the afternoon",
     "admired the architecture", "The tour began at the harbor gate.", "They reached the cathedral by dusk."),
    ("Built more than a century ago,", "the bridge", "the engineers", "the traffic", "the commuters",
     "still carries thousands of cars each day", "The river has three crossings.", "Inspectors check it every spring."),
    ("Having studied all night,", "Maya", "the exam", "the results", "the room",
     "felt ready for the exam", "The chemistry final was scheduled for eight.", "She finished with ten minutes to spare."),
    ("Painted a bright shade of blue,", "the house", "the painter", "the neighbors", "the weather",
     "stood out on the quiet street", "Every other home on the block was white.", "Visitors used it as a landmark."),
    ("After finishing the marathon,", "the runner", "the medal", "the crowd", "the route",
     "could barely stand", "The course climbed two long hills.", "A volunteer handed him water."),
    ("Hidden beneath layers of dust,", "the manuscript", "the librarian", "the shelves", "the search",
     "had gone unread for decades", "The library's basement held forgotten boxes.", "It is now on display upstairs."),
    ("Excited about the discovery,", "the scientists", "the data", "the equipment", "the announcement",
     "published their findings at once", "The sensor had recorded an unexpected signal.", "Other labs rushed to confirm it."),
    ("Carefully wrapped in paper,", "the gift", "the child", "the table", "the party",
     "sat waiting on the table", "The birthday party started at noon.", "Nobody guessed what was inside."),
    ("Running low on fuel,", "the pilot", "the runway", "the storm", "the cargo",
     "decided to land early", "The flight had been diverted around a storm.", "The passengers never noticed."),
    ("Translated into a dozen languages,", "the novel", "the author", "the readers", "the prize",
     "reached readers worldwide", "The book was first printed in a run of five hundred.", "It has never gone out of print."),
    ("Worried about the deadline,", "the editor", "the article", "the printing press", "the office",
     "worked late into the night", "The magazine goes to press on Thursdays.", "The issue shipped on time."),
    ("Frozen solid overnight,", "the lake", "the skaters", "the town", "the morning",
     "was safe to walk across", "A cold front arrived in late December.", "Children were skating by noon."),
    ("Trained for years in the studio,", "the dancer", "the routine", "the audience", "the stage",
     "moved with effortless grace", "The company's new season opened in May.", "Critics singled her out."),
    ("Buried in the garden for centuries,", "the coins", "the gardener", "the museum", "the discovery",
     "gleamed when finally unearthed", "A gardener was digging a new bed.", "The coins now belong to the museum."),
    ("Eager to begin,", "the students", "the lesson", "the bell", "the classroom",
     "raced into the room", "The first day of the robotics course had arrived.", "The teacher could barely keep up."),
    ("Damaged by the flood,", "the records", "the clerk", "the weather report", "the summer",
     "had to be carefully restored", "Water rose two feet in the archive.", "The work took eighteen months."),
    ("Covered in fresh snow,", "the field", "the storm", "the morning", "the forecast",
     "looked completely transformed", "The storm ended just before dawn.", "By noon the snow had melted."),
    ("Sealed for a hundred years,", "the letter", "the historian", "the mail carrier", "the family",
     "revealed a forgotten secret", "The envelope was found in an attic trunk.", "The family had never heard the story."),
    ("Startled by the noise,", "the deer", "the trail", "the forest", "the silence",
     "bolted into the trees", "A branch snapped on the trail.", "The hikers waited quietly for a minute."),
    ("Printed in bold letters,", "the headline", "the editor", "the readers", "the morning",
     "caught every reader's eye", "The paper's front page was redesigned.", "Sales rose that week."),
    ("Exhausted after the climb,", "the team", "the summit", "the gear", "the weather",
     "rested at the summit", "The ascent took eleven hours.", "They descended the next morning."),
    ("Polished to a shine,", "the trophy", "the winner", "the speech", "the ceremony",
     "gleamed under the lights", "The awards dinner was held in the gym.", "It now sits in the lobby case."),
    ("Lost in thought,", "the writer", "the deadline", "the office", "the afternoon",
     "barely noticed the time", "The chapter had stalled for days.", "She finished it that night."),
    ("Wrapped in fog,", "the harbor", "the weather report", "the noise", "the dawn",
     "was almost invisible at dawn", "A thick fog settled overnight.", "The ferries ran late all morning."),
]
_MOD_STEM = ("Which choice completes the sentence so that the introductory phrase modifies "
             "the correct noun?")


def _possessive(np_):
    return np_ + ("'" if np_.endswith("s") else "'s")


_NO_DOER = "'there' names nothing, so the opening phrase has no noun to describe and the verb has no subject."


@family(fill_in=False, small_space=True)
def mod_whole_sentence(rng, difficulty):
    """Whole-sentence options; the subject after the modifier changes."""
    mod, right, w1, w2, w3, pred, lead, close = rng.choice(_MODIFIERS)
    correct = (f"{mod} {right} {pred}.", f"Correct. The modifier '{mod[:-1]}' logically describes "
                                         f"'{right}', which directly follows it.")
    pool = [(f"{mod} {w1} {pred}.", f"Dangling modifier: '{mod[:-1]}' cannot logically describe '{w1}'."),
            (f"{mod} {w2} {pred}.", f"The opening phrase does not sensibly modify '{w2}'."),
            (f"{mod} {w3} {pred}.", f"The opening phrase does not sensibly modify '{w3}'."),
            (f"{mod} there {pred}.", _NO_DOER)]
    ds = []
    if difficulty == "hard" or (difficulty == "easy" and rng.random() < 0.5):
        pool.append((f"{mod} {_possessive(right)} {w2.split()[-1]} {pred}.",
                     f"The modifier must describe '{right}', not something that belongs to them."))
    prompt = rng.choice([_MOD_STEM, "Which choice places the noun that the opening phrase describes "
                                    "directly after that phrase?"]) if difficulty == "easy" else (
        f"{lead}\n\nWhich choice gives the sentence that should come next, so that its "
        "introductory phrase modifies the correct noun?")
    return build(rng, prompt, correct, ds, pool=pool, subskill="modifiers",
                 explanation=("An introductory modifier must be immediately followed by the noun "
                              "it describes; otherwise it 'dangles.'"),
                 tags=["conventions", "modifiers"], est=50)


@family(fill_in=True)
def mod_blank_subject(rng, difficulty):
    """The blank is the subject right after the modifier; options are nouns."""
    mod, right, w1, w2, w3, pred, lead, close = rng.choice(_MODIFIERS)
    correct = (right, f"Correct. '{mod[:-1]}' describes '{right}', so that noun must come right after the phrase.")
    ds = []
    pool = [(w1, f"'{mod[:-1]}' cannot describe '{w1}'; the modifier would dangle."),
            (w2, f"The opening phrase does not sensibly describe '{w2}'."),
            (w3, f"The opening phrase does not sensibly describe '{w3}'.")]
    owned = (f"{_possessive(right)} {w2.split()[-1]}",
             f"The modifier describes '{right}', not something belonging to them; the "
             "possessive makes the wrong noun the subject.")
    pool += [owned, ("there", _NO_DOER)]
    if difficulty != "easy" and rng.random() < 0.6:
        ds = [owned]
    if difficulty == "hard":
        pool.append((f"it was {right} that", "This rewrites the clause so that 'it' follows the "
                                             "modifier, leaving the phrase dangling."))
    text = f"{mod} ___ {pred}."
    if difficulty == "medium" or (difficulty == "easy" and rng.random() < 0.5):
        text = f"{lead} {text}"
    elif difficulty == "hard":
        text = f"{lead} {text} {close}"
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="modifiers",
                 explanation=(f"Ask who or what '{mod[:-1]}' describes: '{right}'. That noun must "
                              "immediately follow the opening phrase."),
                 tags=["conventions", "modifiers", "blank-subject"], est=50)


# (opening that describes the subject, an opening that does not, a full clause, a shorter
# wrong opening, rest of the sentence). An opening such as "After volunteers had restored it"
# or "With fog delaying them" is not a wrong answer: it is good English before the same
# subject. The wrong ones make the subject do something it did not do ("Having restored it,
# the carousel ..."), name a thing where a description is needed, or use the wrong form.
_MOD_OPENINGS = [
    ("Built more than a century ago", "Having built it more than a century ago", "Engineers built it more than a century ago",
     "Building it a century ago", "the bridge still carries thousands of cars each day"),
    ("Hoping to finish before dark", "High hopes of finishing before dark", "The crew hoped to finish before dark",
     "Hoped to finish by dark", "the crew skipped its afternoon break"),
    ("Exhausted after the climb", "Having exhausted them on the climb", "The climb exhausted them",
     "Exhausting the climb", "the hikers rested at the summit"),
    ("Written in a single week", "Having written it in a single week", "The author wrote it in a single week",
     "Writing it in a week", "the novel reads like a long letter"),
    ("Delayed by fog", "Having delayed them because of fog", "Fog delayed them",
     "Delaying fog", "the ferries ran two hours late"),
    ("Trained as a chemist", "Having trained her as a chemist", "She was trained as a chemist",
     "Train as a chemist", "Rosa approached cooking like a laboratory experiment"),
    ("Unsure of the route", "His unsureness about the route", "He was unsure of the route",
     "Not sure the route", "Samir stopped to check the map"),
    ("Restored by volunteers", "Having restored it over the summer", "Volunteers restored it over the summer",
     "Restoring volunteers", "the old carousel reopened in June"),
    ("Startled by the thunder", "Having startled them with its thunder", "The thunder startled them",
     "Startling the thunder", "the horses bolted across the field"),
    ("Discovered in a flea market", "Having discovered it in a flea market", "A collector discovered it in a flea market",
     "Finding it at a market", "the painting turned out to be worth a fortune"),
    ("Raised on a farm", "Having raised her on a farm", "She was raised on a farm",
     "Raise on a farm", "Imani was comfortable around large animals"),
    ("Hidden behind a false wall", "Having hidden it behind a false wall", "A false wall hid it for decades",
     "Hiding it with a wall", "the staircase went unnoticed for decades"),
    ("Worried about the forecast", "Having worried them about the forecast", "They worried about the forecast",
     "Worrying the forecast", "the organizers moved the concert indoors"),
    ("Praised by every critic", "Having praised it in every review", "Every critic praised it",
     "Praising every critic", "the novel sold out in a week"),
    ("Fed twice a day", "Having fed them twice a day", "The farmer fed them twice a day",
     "Daily feeding", "the goats grew fat by spring"),
    ("Alarmed by the smoke", "Having alarmed them with its smoke", "The smoke alarmed them",
     "Alarming the smoke", "the neighbors called the fire department"),
    ("Known for her patience", "Having known her for her patience", "She was known for her patience",
     "Known her patience", "the teacher waited for the room to settle"),
    ("Carved from a single log", "Having carved it from a single log", "The maker carved it from a single log",
     "Carving a single log", "the canoe weighs less than fifty pounds"),
    ("Grounded by heavy fog", "Having grounded them because of fog", "Heavy fog grounded them",
     "Grounding heavy fog", "the planes sat on the runway until noon"),
    ("Perched on the cliff", "Having perched it on the cliff", "Its builders perched it on the cliff",
     "Perching the cliff", "the lighthouse can be seen for twenty miles"),
    ("Nervous before the audition", "Having made her nervous before the audition", "She was nervous before the audition",
     "Nerves before the audition", "Chloe practiced the opening bars once more"),
    ("Impressed by the design", "Having impressed them with the design", "The design impressed them",
     "Impressing the design", "the judges awarded first prize to the students"),
    ("Rebuilt after the fire", "Having rebuilt it after the fire", "The farmer rebuilt it after the fire",
     "Rebuilding the fire", "the barn now has a metal roof"),
    ("Grateful for the rain", "Having made them grateful for the rain", "The rain was welcome to them",
     "Gratitude for rain", "the farmers postponed the irrigation"),
]


@family(fill_in=True)
def mod_opening_phrase(rng, difficulty):
    """Options are the opening phrase itself; only one fits the subject that follows."""
    good, dangling, splice, brief, rest = rng.choice(_MOD_OPENINGS)
    subj = " ".join(rest.split()[:2]) if rest.startswith("the ") else rest.split()[0]
    person = not rest.startswith("the ") or rest.split()[1] in ("crew", "hikers", "organizers", "neighbors", "teacher",
                                                                "judges", "farmers")
    many = subj.endswith("s") or subj == "the crew"
    correct = (good, f"Correct. '{good}' describes '{subj}', the noun that follows the comma.")
    pool = [(dangling, f"This says that '{subj}' did something to someone or something else, so the phrase dangles."
             if dangling.startswith("Having") else f"This names a thing; it does not describe '{subj}'."),
            (f"{'Who' if person else 'Which'} {'were' if many else 'was'} {low(good)}",
             f"A clause that begins with '{'who' if person else 'which'}' has to follow the noun it describes; it "
             "cannot open the sentence."),
            (splice, "This is an independent clause, so a comma alone creates a comma splice."),
            (brief, f"This is not a form that can describe '{subj}': set beside that noun, it "
                    "says something impossible or breaks the grammar.")]
    text = f"___, {rest}."
    return build(rng, fill(text, conv_stem(rng)), correct, [], pool=pool, subskill="modifiers",
                 explanation=(f"The phrase before the comma must describe the subject that follows "
                              f"it ('{subj}'), and it must be a phrase, not a complete clause."),
                 tags=["conventions", "modifiers", "opening-phrase"], est=50)


# (correct sentence, misplaced 1, misplaced 2, misplaced 3)
_MOD_MISPLACED = [
    ("The chef served the guests a cake covered in chocolate.",
     "The chef served the guests covered in chocolate a cake.",
     "Covered in chocolate, the chef served the guests a cake.",
     "The chef, covered in chocolate, served the guests a cake."),
    ("Wearing a bright scarf, the guide led the group through the market.",
     "The guide led the group through the market wearing a bright scarf.",
     "The guide led the group wearing a bright scarf through the market.",
     "Wearing a bright scarf, the market was where the guide led the group."),
    ("The librarian found a letter written in 1880 inside the atlas.",
     "The librarian, written in 1880, found a letter inside the atlas.",
     "Written in 1880, the librarian found a letter inside the atlas.",
     "The librarian found a letter inside the atlas written in 1880."),
    ("Tessa sold the bicycle with the flat tire to a neighbor.",
     "Tessa sold the bicycle to a neighbor with the flat tire.",
     "With the flat tire, Tessa sold the bicycle to a neighbor.",
     "Tessa, with the flat tire, sold the bicycle to a neighbor."),
    ("The museum displayed a vase that was nearly three thousand years old.",
     "The museum, nearly three thousand years old, displayed a vase.",
     "Nearly three thousand years old, the museum displayed a vase.",
     "The museum displayed, nearly three thousand years old, a vase."),
    ("The farmer sold the tractor, which no longer ran, for scrap.",
     "The farmer, which no longer ran, sold the tractor for scrap.",
     "No longer running, the farmer sold the tractor for scrap.",
     "The farmer sold the tractor for scrap, which no longer ran."),
    ("Humming softly, Chloe finished the painting in a single afternoon.",
     "Chloe finished the painting humming softly in a single afternoon.",
     "Chloe finished the painting in a single afternoon, which was humming softly.",
     "Humming softly, the painting was finished by Chloe in a single afternoon."),
    ("The guide showed us a cave with ancient drawings on its walls.",
     "With ancient drawings on its walls, the guide showed us a cave.",
     "The guide, with ancient drawings on its walls, showed us a cave.",
     "The guide showed us, with ancient drawings on its walls, a cave."),
    ("Ravi photographed a heron standing in the shallow water.",
     "Standing in the shallow water, Ravi's camera captured a heron from the bridge above.",
     "Ravi, standing on the bridge above, photographed a heron in the shallow water that was standing.",
     "Ravi photographed, standing in the shallow water, a heron from the bridge above."),
    ("Nina gave the puppy that had been shivering a warm blanket.",
     "Nina gave the puppy a warm blanket that had been shivering.",
     "Shivering, a warm blanket was given to the puppy by Nina.",
     "Nina gave, that had been shivering, the puppy a warm blanket."),
    ("Covered in frost, the windshield took Diego ten minutes to clear.",
     "Covered in frost, Diego took ten minutes to clear the windshield.",
     "Diego, covered in frost, took ten minutes to clear the windshield.",
     "Covered in frost, ten minutes were needed by Diego to clear the windshield."),
    ("The students handed the teacher essays stapled at the corner.",
     "The students handed the teacher stapled at the corner essays.",
     "Stapled at the corner, the students handed the teacher essays.",
     "The students, stapled at the corner, handed the teacher essays."),
]


@family(fill_in=False, small_space=True)
def mod_misplaced(rng, difficulty):
    """Misplaced modifiers inside the sentence; options are whole sentences."""
    good, m1, m2, m3 = rng.choice(_MOD_MISPLACED)
    correct = (good, "Correct. Every modifier sits next to the word it describes.")
    ds = [(m1, "A modifier is separated from the word it describes, so the sentence says "
               "something illogical."),
          (m2, "The modifying phrase attaches to the wrong noun."),
          (m3, "The placement of the modifier makes the meaning absurd or unclear.")]
    stem = rng.choice(["Which choice places every modifier so that the sentence's meaning is clear?",
                       "In which choice is the sentence free of misplaced modifiers?"])
    if difficulty == "easy":
        ds = ds[:2] + [(m3, ds[2][1])]
    return build(rng, stem, correct, ds, subskill="modifiers",
                 explanation=("Place each descriptive phrase directly beside the word it "
                              "describes; a phrase that drifts attaches to the wrong noun."),
                 tags=["conventions", "modifiers", "misplaced"], est=55)


@family(fill_in=True)
def mod_passage(rng, difficulty):
    """Three-sentence passage; the dangling-modifier blank is in the middle."""
    mod, right, w1, w2, w3, pred, lead, close = rng.choice(_MODIFIERS)
    correct = (f"{right} {pred}", f"Correct. '{mod[:-1]}' describes '{right}', which follows it directly.")
    ds = []
    pool = [(f"{w1} {pred}", f"'{mod[:-1]}' cannot describe '{w1}'; the modifier dangles."),
            (f"{w2} {pred}", f"The opening phrase does not sensibly describe '{w2}'."),
            (f"{w3} {pred}", f"The opening phrase does not sensibly describe '{w3}'.")]
    if difficulty != "easy":
        owned = (f"{_possessive(right)} {w2.split()[-1]} {pred}",
                 f"The possessive makes '{w2.split()[-1]}' the subject, which the modifier does not describe.")
        ds = [owned] if rng.random() < 0.6 else []
        pool += [owned, (f"there {pred}", _NO_DOER)]
        pool.append((f"there was {right} that {pred}", "Beginning with 'there was' leaves the modifier with "
                                                      "nothing sensible to describe."))
    text = f"{lead} {mod} ___. {close}" if not (difficulty == "easy" and rng.random() < 0.5) else f"{lead} {mod} ___."
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="modifiers",
                 explanation=("Read the opening phrase and ask who or what it describes; that noun "
                              "must be the subject that comes right after the comma."),
                 tags=["conventions", "modifiers", "passage"], est=55)


# =========================================================================== #
# TRANSITIONS
# =========================================================================== #
_TRANS_BANK = {
    # Concession words only: "By contrast"/"On the other hand" compare two subjects
    # and read oddly for "expected X; Y happened" items (audit phase 3, round 2).
    "contrast": ["However", "Nevertheless", "Still", "Even so", "In spite of this"],
    "cause": ["Therefore", "As a result", "Consequently", "Thus", "For this reason", "Hence"],
    "addition": ["Moreover", "In addition", "Furthermore", "Additionally", "What is more"],
    "example": ["For example", "For instance", "To illustrate", "Specifically"],
    "sequence": ["Subsequently", "Later", "Afterward", "Next", "Soon after"],
    "emphasis": ["Indeed", "In fact", "Above all"],
}
_TRANS_ITEMS = [
    ("The new policy promised faster service.", "wait times grew longer in the first month.", "contrast"),
    ("Sea otters eat large numbers of sea urchins.", "kelp forests thrive where otters are present.", "cause"),
    ("The biography is meticulously researched.", "it is written in lively, accessible prose.", "addition"),
    ("Some metals expand significantly when heated.", "bridges are built with expansion joints.", "cause"),
    ("Many songbirds navigate using the stars.", "some species also sense the Earth's magnetic field.", "addition"),
    ("The committee expected the plan to save money.", "costs rose in the first quarter.", "contrast"),
    ("The recipe calls for very ripe bananas.", "the loaf turns out moist and naturally sweet.", "cause"),
    ("Renewable energy use has grown quickly.", "wind power capacity tripled in a decade.", "example"),
    ("The museum lacked space for its collection.", "it opened a second gallery downtown.", "cause"),
    ("The team practiced the play for weeks.", "they executed it perfectly in the final.", "cause"),
    ("Most planets in the system are rocky.", "the outermost one is a gas giant.", "contrast"),
    ("The volunteers cleared the trail of debris.", "they repaired the wooden footbridge.", "sequence"),
    ("The argument seemed convincing at first.", "it rested on a single, untested assumption.", "contrast"),
    ("Bees are vital pollinators for many crops.", "their populations have declined sharply.", "contrast"),
    ("The startup struggled to find customers early on.", "it became profitable within three years.", "contrast"),
    ("The novel explores themes of memory.", "it examines how stories shape identity.", "addition"),
    ("The drought reduced the harvest.", "food prices climbed across the region.", "cause"),
    ("Glass can be recycled almost indefinitely.", "recycling rates remain surprisingly low.", "contrast"),
    ("The professor outlined the theory in the first half of the lecture.", "she spent the second half demonstrating it with a simple experiment.", "sequence"),
    ("The bridge was closed for repairs.", "commuters had to take a long detour.", "cause"),
    ("Many readers found the ending abrupt.", "the author defended it as intentional.", "contrast"),
    ("The city installed hundreds of new bike lanes.", "cycling rose by nearly forty percent.", "cause"),
    ("The data supported the first hypothesis.", "it cast doubt on the second.", "contrast"),
    ("The species looks fragile.", "it survives in some of the harshest deserts.", "contrast"),
    ("The factory switched to solar power.", "its emissions fell dramatically.", "cause"),
    ("The lecture covered the basics of the method.", "the class moved to the lab to try it out.", "sequence"),
    ("The trail offers stunning views.", "it passes three historic landmarks.", "addition"),
    ("Critics praised the film's visuals.", "they found the plot thin.", "contrast"),
    ("The report identified several risks.", "it also listed the agencies responsible for each one.", "addition"),
    ("The bakery doubled its staff.", "lines at the counter grew even longer.", "contrast"),
    ("The heat wave bleached most of the reef's coral.", "dive shops that depended on the reef lost much of their business.", "cause"),
    ("The app is simple to use.", "it is free for students.", "addition"),
    ("The river rose above its banks.", "nearby roads were closed for days.", "cause"),
    ("The theory explained the early results.", "it failed to predict the later ones.", "contrast"),
    ("The farmers sowed the wheat in early spring.", "they harvested it in late summer.", "sequence"),
    ("The lecture was dense and technical.", "the audience followed it closely.", "contrast"),
    ("The vaccine reached remote villages.", "infection rates there dropped sharply.", "cause"),
    ("The museum is free to enter.", "it relies entirely on donations.", "cause"),
    ("The hikers underestimated the trail.", "they reached the peak hours late.", "cause"),
    ("The author writes for adults.", "her latest book delights children too.", "contrast"),
    ("The factory cut its water use.", "it also lowered its electricity bills.", "addition"),
    ("The plan looked promising on paper.", "it collapsed at the first real test.", "contrast"),
    ("The choir warmed up backstage.", "they walked out to perform.", "sequence"),
]
# Relations whose transitions are safe WRONG answers for an item keyed to the
# given relation. Neighboring relations are left out on purpose: a "cause"
# item usually also reads as a time sequence ("The drought withered the corn.
# Later, yields fell") and an "addition" item as emphasis or an example, so
# offering those made two choices defensible (answer-key audit, phase 3).
# Nothing is keyed "emphasis": "Indeed"/"In fact" fit too many additions.
_TRANS_DISTRACTOR_RELS = {
    # no emphasis: "In fact" also means "actually, contrary to expectation"
    "contrast": ["addition", "cause", "example"],
    "cause": ["contrast", "example"],
    "addition": ["contrast", "sequence"],
    "example": ["contrast", "sequence"],
    "sequence": ["contrast", "example"],
}
_TRANS_REL_NAMES = {
    "contrast": "a contrast", "cause": "a cause-and-effect relationship",
    "addition": "an additional, similar idea", "example": "an example",
    "sequence": "a sequence of events", "emphasis": "emphasis",
}
_TRANS_STEMS = [
    "Which transition best fits the relationship between the two ideas?",
    "Which choice completes the text with the most logical transition?",
    "Which transition most logically connects the two sentences?",
]


def _trans_distractors(rng, rel, difficulty, used, fmt=lambda w: w, n=3, right=None, beside=()):
    """Wrong transitions for an item keyed to ``rel`` (see ``_draw_transitions``). With the
    ``right`` one given, eight draws are made and one is kept so that the right word is
    the shortest or the longest option about as often as chance would make it.
    ``beside`` holds options already fixed ("DELETE it")."""
    if right is None:
        return _draw_transitions(rng, rel, difficulty, used, fmt, n)
    outcomes = {"shortest": [], "longest": [], "neither": []}
    for _ in range(8):
        ds = _draw_transitions(rng, rel, difficulty, set(used), fmt, n)
        lens = [len(t) for t, _ in ds] + [len(t) for t in beside]
        size = len(fmt(right))
        outcomes["shortest" if size < min(lens) else "longest" if size > max(lens) else "neither"].append(ds)
    names = [k for k, v in outcomes.items() if v]
    return outcomes[rng.choices(names, weights=[2 if k == "neither" else 1 for k in names])[0]][0]


def _draw_transitions(rng, rel, difficulty, used, fmt, n):
    """``n`` wrong transitions for an item keyed to ``rel``, drawn only from
    relations that cannot also fit (see ``_TRANS_DISTRACTOR_RELS``). Each
    allowed relation is used once before any repeats; on hard items the first
    listed (most tempting) relation leads."""
    allowed = list(_TRANS_DISTRACTOR_RELS[rel])
    if difficulty != "hard":
        rng.shuffle(allowed)
    ds = []
    while len(ds) < n:
        progressed = False
        for r in allowed:
            if len(ds) == n:
                break
            choices = [w for w in _TRANS_BANK[r] if w.lower() not in used]
            if not choices:
                continue
            w = rng.choice(choices)
            used.add(w.lower())
            progressed = True
            ds.append((fmt(w), f"This signals {_TRANS_REL_NAMES[r]}, but the sentences need "
                               f"{_TRANS_REL_NAMES[rel]}."))
        if not progressed:
            break
    return ds


@family(fill_in=True)
def trans_blank(rng, difficulty):
    """'<S1>. ___, <S2>' with single-word/phrase transitions."""
    s1, s2, rel = rng.choice(_TRANS_ITEMS)
    word = rng.choice(_TRANS_BANK[rel])
    used = {word.lower()}
    ds = _trans_distractors(rng, rel, difficulty, used, right=word)
    correct = (word, f"Correct. The link between the ideas is {_TRANS_REL_NAMES[rel]}.")
    text = f"{s1} ___, {s2}"
    return build(rng, fill(text, rng.choice(_TRANS_STEMS)), correct, ds,
                 subskill="logical_transitions", qtype="multiple_choice",
                 explanation=(f"The second idea expresses {_TRANS_REL_NAMES[rel]} relative to the "
                              f"first, so a {rel}-signaling transition is needed."),
                 tags=["expression", "transitions"], est=50)


@family(fill_in=True)
def trans_opener(rng, difficulty):
    """Options carry their comma ('However,'); blank opens the second sentence."""
    s1, s2, rel = rng.choice(_TRANS_ITEMS)
    word = rng.choice(_TRANS_BANK[rel])
    used = {word.lower()}
    ds = _trans_distractors(rng, rel, difficulty, used, fmt=lambda w: f"{w},", right=word)
    correct = (f"{word},", f"Correct. '{word}' signals {_TRANS_REL_NAMES[rel]}, which is how the "
                           "second sentence relates to the first.")
    if difficulty != "easy":
        # semicolon version: options are lowercase
        ds = [(low(t), r) for t, r in ds]
        correct = (low(correct[0]), correct[1])
        text = f"{s1[:-1]}; ___ {s2}"
    else:
        text = f"{s1} ___ {s2}"
    return build(rng, fill(text, rng.choice(_TRANS_STEMS)), correct, ds,
                 subskill="logical_transitions", qtype="multiple_choice",
                 explanation=(f"Decide how the second sentence relates to the first "
                              f"({_TRANS_REL_NAMES[rel]}), then pick the transition that signals it."),
                 tags=["expression", "transitions", "opener"], est=50)


@family(fill_in=False)
def trans_sentence_options(rng, difficulty):
    """Whole-sentence options: the same second sentence with different transitions."""
    s1, s2, rel = rng.choice(_TRANS_ITEMS)
    word = rng.choice(_TRANS_BANK[rel])
    used = {word.lower()}
    ds = _trans_distractors(rng, rel, difficulty, used, fmt=lambda w: f"{w}, {s2}")
    correct = (f"{word}, {s2}", f"Correct. '{word}' expresses {_TRANS_REL_NAMES[rel]}, matching "
                                "the logic of the two ideas.")
    prompt = (f"{s1}\n\nWhich choice most logically follows the sentence above?")
    return build(rng, prompt, correct, ds, subskill="logical_transitions", qtype="multiple_choice",
                 explanation=(f"The idea that follows stands in {_TRANS_REL_NAMES[rel]} to the "
                              "first sentence, so only that transition fits."),
                 tags=["expression", "transitions", "sentence-options"], est=55)


# (lead, s1, s2, relation, close) coherent 3-4 sentence passages
_TRANS_PASS = [
    ("For decades, the harbor town relied on a single cannery.", "The cannery closed in 2003.",
     "the town had to find a new way to make a living.", "cause",
     "Today its old warehouses hold cafés and repair shops."),
    ("Desert tortoises spend most of the year underground.", "Their burrows stay cool even in July.",
     "dozens of other species shelter in the burrows during the hottest months.", "cause",
     "Biologists call the tortoise an engineer of its ecosystem."),
    ("The school's garden began as a single raised bed.", "Students added a bed each spring.",
     "the garden now supplies the cafeteria with salad greens.", "cause",
     "A greenhouse is planned for next year."),
    ("Early radio operators had to learn Morse code.", "The code is slow by modern standards.",
     "it can be sent with almost any equipment, even a flashlight.", "contrast",
     "Amateur operators still practice it today."),
    ("The city's oldest bridge was built for horse carts.", "Engineers reinforced it twice last century.",
     "heavy trucks are banned from crossing it.", "contrast",
     "A second bridge now carries most freight."),
    ("Amara's grandmother kept bees behind the house.", "Amara helped with the harvest each August.",
     "she started a hive of her own at fourteen.", "sequence",
     "She now sells honey at the Saturday market."),
    ("Lichens grow on bare rock where little else survives.", "They release acids that slowly break the rock apart.",
     "they help create the first thin layer of soil on new ground.", "cause",
     "Mosses and grasses follow within a few decades."),
    ("The library's photograph archive was nearly lost in a flood.", "Volunteers dried each print by hand.",
     "they scanned every image so the collection could be viewed online.", "sequence",
     "The digital archive now receives thousands of visits a month."),
    ("Many migrating birds travel at night.", "Bright city lights can draw them off course.",
     "several cities now dim their skylines during peak migration.", "cause",
     "Early counts suggest fewer collisions."),
    ("The clock tower's mechanism dates from 1884.", "Its worn gears must be wound by hand twice a week.",
     "the old mechanism keeps time to within a few seconds a month.", "contrast",
     "A volunteer has climbed the stairs to wind it for thirty years."),
    ("The new stadium was designed to use less water.", "Rain is collected from the roof.",
     "the field is irrigated with recycled water from the concession stands.", "addition",
     "Water use has fallen by half since the stadium opened."),
    ("Vanilla comes from the pod of an orchid.", "Outside its native range, the orchid has no natural pollinator.",
     "farmers must pollinate each flower by hand.", "cause",
     "This is one reason real vanilla is so expensive."),
    ("Sourdough bread needs no packaged yeast.", "Wild yeast and bacteria live in the baker's starter.",
     "the dough rises slowly and takes on a tangy flavor.", "cause",
     "Some bakeries have kept the same starter alive for decades."),
    ("Venice was built on wooden posts driven into mud.", "Wood usually rots within a few years in wet ground.",
     "the posts have held for centuries because the mud keeps oxygen away from them.", "contrast",
     "Many are now as hard as stone."),
    ("The first bicycles had no pedals.", "Riders pushed themselves along with their feet.",
     "inventors attached cranks to the front wheel so that riders could keep their feet off the ground.", "sequence",
     "The chain drive arrived a few decades after that."),
    ("Octopuses have no bones.", "Their bodies can squeeze through any gap wider than their beaks.",
     "aquarium keepers must seal even the smallest openings in a tank.", "cause",
     "Escapes still happen from time to time."),
    ("The town's weekly newspaper lost half its advertisers in two years.", "The owner expected to close it by spring.",
     "a group of readers bought the paper and now runs it as a nonprofit.", "contrast",
     "It has since hired two reporters."),
    ("Bamboo is technically a grass.", "It can grow nearly a meter in a single day.",
     "its stalks are strong enough to be used as scaffolding on tall buildings.", "addition",
     "Builders in several countries still rely on it."),
    ("Sea turtle hatchlings find the ocean by heading toward the brightest horizon.",
     "Streetlights near a beach can outshine the moonlit water.",
     "hatchlings on lit beaches often crawl inland instead of toward the waves.", "cause",
     "Some coastal towns now switch to dim red bulbs in nesting season."),
    ("Honey found in ancient tombs is still safe to eat.", "Honey contains very little water and is slightly acidic.",
     "bacteria that would spoil other foods cannot grow in it.", "cause",
     "A sealed jar can last for thousands of years."),
    ("The old mill stopped grinding grain in 1950.", "For years its owners planned to tear it down.",
     "the building now houses a library and a small theater.", "contrast",
     "Its water wheel still turns on festival days."),
    ("Rosa wanted to learn woodworking.", "She spent a winter building a simple bench from scrap pine.",
     "she moved on to a rocking chair that took her most of a year.", "sequence",
     "Both pieces now sit on her porch."),
    ("The desert looks empty at noon.", "Most of its animals wait out the heat in burrows.",
     "the same ground is busy with foxes, owls, and mice after dark.", "contrast",
     "Researchers do much of their fieldwork at night."),
    ("The orchestra's summer series is free.", "Concerts are held outdoors in the city park.",
     "audiences are welcome to bring picnics and blankets.", "addition",
     "The series draws thousands each July."),
]


@family(fill_in=True, small_space=True)
def trans_passage(rng, difficulty):
    """Multi-sentence passage with the transition blank in the middle."""
    lead, s1, s2, rel, close = rng.choice(_TRANS_PASS)
    word = rng.choice(_TRANS_BANK[rel])
    used = {word.lower()}
    ds = _trans_distractors(rng, rel, difficulty, used, right=word)
    correct = (word, f"Correct. The sentence after the blank expresses {_TRANS_REL_NAMES[rel]} "
                     "relative to the one before it.")
    text = f"{lead} {s1} ___, {s2}" if difficulty == "easy" else f"{lead} {s1} ___, {s2} {close}"
    return build(rng, fill(text, rng.choice(_TRANS_STEMS)), correct, ds,
                 subskill="logical_transitions", qtype="multiple_choice",
                 explanation=(f"Read the sentences on either side of the blank: the second gives "
                              f"{_TRANS_REL_NAMES[rel]} relative to the first."),
                 tags=["expression", "transitions", "passage"], est=60)


_TRANS_STEPS = [
    ("To press flowers,", "lay the blooms between sheets of paper.", "set a heavy book on top for two weeks.",
     "mount the dried flowers on card stock."),
    ("To calibrate the telescope,", "point it at a bright star.", "adjust the focus until the star is a sharp point.",
     "lock the mount in place."),
    ("Before a performance,", "the choir warms up with scales.", "it rehearses the opening number once.",
     "the singers file onto the stage."),
    ("To make the dye,", "boil the onion skins for an hour.", "strain out the skins and add the wool.",
     "rinse the wool in cold water."),
    ("When the alarm sounds,", "the crew secures the hatches.", "it checks the radio.",
     "it reports to the bridge."),
    ("To reset the router,", "unplug it for thirty seconds.", "plug it back in and wait for the lights.",
     "reconnect each device."),
    ("Each spring,", "the farmers plow the lower field.", "they plant barley along the river.",
     "they repair the fences before the cattle return."),
    ("To build the kite,", "cut two thin spars from bamboo.", "tie them into a cross and stretch paper over the frame.",
     "attach the line and a long tail."),
    ("To test the sample,", "the technician heats it to two hundred degrees.", "she measures how much mass it loses.",
     "she records the result in the log."),
    ("At the start of each shift,", "the baker feeds the sourdough starter.", "she mixes the first batch of dough.",
     "she lights the ovens."),
]
_SEQ_WORDS = ["Next", "Then", "After that", "Afterward"]
_SEQ_FINAL = ["Finally", "Lastly"]


@family(fill_in=True, small_space=True)
def trans_sequence(rng, difficulty):
    """Steps of a process: the middle step needs a sequence transition."""
    lead, a, b, c = rng.choice(_TRANS_STEPS)
    fin = rng.choice(_SEQ_FINAL)
    word = rng.choice(_SEQ_WORDS)
    correct = (word, f"Correct. '{word}' marks the next step in the sequence of actions.")
    notes = {"However": "'However' signals a contrast, but this is simply the next step.",
             "Still": "'Still' signals a contrast, but this is simply the next step.",
             "Yet": "'Yet' signals a contrast, but this is simply the next step.",
             "Even so": "'Even so' signals a contrast, but this is simply the next step.",
             "Thus": "'Thus' signals a result, but this step is not caused by the one before it.",
             "Hence": "'Hence' signals a result, but this step is not caused by the one before it.",
             "Consequently": "The second step is not a result of the first; it just follows it.",
             "For example": "The step is not an example of the previous one.",
             "That is": "'That is' introduces a restatement, but this is a new action.",
             "In other words": "The step restates nothing; it adds a new action.",
             "In conclusion": "The passage continues after this step; it is not the conclusion.",
             "In short": "'In short' introduces a summary, but the passage is still listing steps.",
             "Previously": "'Previously' points backward in time, but this step comes after the first.",
             "Earlier": "'Earlier' points backward in time, but this step comes after the first.",
             "Likewise": "'Likewise' signals a similar idea, not the next step in a process.",
             "Instead": "'Instead' would mean that this step replaces the first one."}
    pool = {"easy": ["However", "For example", "In conclusion", "Still", "Yet", "Thus", "In short"],
            "medium": ["Consequently", "However", "In other words", "Thus", "Instead", "That is"],
            "hard": ["Previously", "Likewise", "Consequently", "Earlier", "Even so", "Hence", "Thus"]}[difficulty]
    text = f"{lead} {a} ___, {b} {fin}, {c}"
    return build(rng, fill(text, rng.choice(_TRANS_STEMS)), correct, [], pool=[(w, notes[w]) for w in pool],
                 subskill="logical_transitions", qtype="multiple_choice",
                 explanation=(f"The passage lists steps in order (ending with '{fin}'), so the middle "
                              "step takes a sequence transition."),
                 tags=["expression", "transitions", "sequence"], est=50)


# =========================================================================== #
# v2.1 ADDITIONS — SENTENCE BOUNDARIES
# =========================================================================== #


@family(fill_in=True)
def bnd_mark_choice(rng, difficulty):
    """Colon, semicolon, comma or no mark: the same four marks, four structures."""
    kind = rng.choice(["list", "stub", "clauses", "opening"])
    if kind in ("list", "stub"):
        lead, items, stub = rng.choice(_BND_LISTS)
        left = lead if kind == "list" else stub
        right = (" and " if len(items) == 2 else ", and ").join([", ".join(items[:-1]), items[-1]])
    else:
        # only contrasts: a colon would promise an explanation, and the second clause gives none
        a, right, rel, subs, _ = rng.choice([x for x in _BND if x[2] == "contrast"])
        left = a if kind == "clauses" else f"{rng.choice(subs)} {low(a)}"
    a, b = left.split()[-1], right.split()[0]
    marks = {":": f"{a}: {b}", ";": f"{a}; {b}", ",": f"{a}, {b}", "": f"{a} {b}"}
    good, right_why = {"list": (":", "Correct. A complete clause announces the list, so a colon introduces it."),
                       "stub": ("", f"Correct. The words up to '{a}' are not complete without the list, so no mark divides them."),
                       "clauses": (";", "Correct. A semicolon joins two independent clauses."),
                       "opening": (",", "Correct. A comma ends the opening dependent clause.")}[kind]
    why = {"list": {";": "A semicolon needs an independent clause on each side; a list is not a clause.",
                    ",": "A comma cannot introduce a list that the sentence has already counted.",
                    "": "With no mark, the announcement runs straight into the list."},
           "stub": {":": f"A colon must follow a complete clause, and the words up to '{a}' are not one.",
                    ";": "A semicolon needs an independent clause on each side.",
                    ",": f"No comma goes between '{a}' and what it needs to be complete."},
           "clauses": {":": "A colon introduces a list or an explanation; the second clause here goes against the first.",
                       ",": _SPLICE, "": _FUSED},
           "opening": {":": "A colon must follow a complete clause; the opening clause is dependent.",
                       ";": "A semicolon needs an independent clause on each side; the opening clause is dependent.",
                       "": "The opening clause needs a mark to separate it from the main clause."}}[kind]
    text = f"{' '.join(left.split()[:-1])} ___ {' '.join(right.split()[1:])}."
    if difficulty != "easy":
        text = rng.choice(["The article is short. ", "The notes are plain enough. ", "One sentence says it all. "]) + text
    if difficulty == "hard":
        text += " " + rng.choice(["Nobody has disputed that.", "The details came later.", "Few readers were surprised."])
    return build(rng, fill(text, conv_stem(rng)), (marks[good], right_why), [(marks[m], why[m]) for m in marks if m != good],
                 subskill="clause_joining",
                 explanation=("Decide what stands on each side of the blank. Two full clauses take a semicolon; an opening dependent clause "
                              "takes a comma; a full clause that announces a list takes a colon; words that are not complete "
                              "without what follows take no mark."),
                 tags=["conventions", "boundaries", "mark-choice"], est=50)


@family(fill_in=False)
def bnd_splice_repair(rng, difficulty):
    """Repair a comma splice; options are whole sentences, one uses the adverb correctly."""
    a, b, rel, _, _ = rng.choice(_BND)
    adv = rng.choice(_BND_ADV[rel])
    bond = {"contrast": "goes against", "cause": "follows from", "addition": "adds to"}[rel]
    period = difficulty != "easy" and rng.random() < 0.5
    correct = ((f"{a}. {cap(adv)}, {b}.", f"Correct. A period ends the first sentence, and '{adv}' opens the second.") if period else
               (f"{a}; {adv}, {b}.", f"Correct. A semicolon joins the clauses, and a comma follows '{adv}'."))
    ds = [(f"{a}, {adv}; {b}.", f"This ties '{adv}' to the first clause, but it is the second clause that {bond} the first."),
          (f"{a} {adv}, {b}.", f"Nothing marks the end of the first clause, so '{adv}' runs on from it."),
          (f"{a}, {adv} {b}.", f"Still a splice: '{adv}' is an adverb, not a conjunction, so a comma before it cannot join two clauses.")]
    prompt = (f"{a}, {adv}, {b}.\n\nThe sentence above contains a comma splice. Which choice "
              "corrects it while keeping the transition?")
    return build(rng, prompt, correct, ds, subskill="clause_joining",
                 explanation=("An adverb such as '" + adv + "' cannot join two clauses. It needs a semicolon or a period "
                              "before it and a comma after it."),
                 tags=["conventions", "boundaries", "splice-repair"], est=50)


# (opening that needs a main clause, the main clause, its verb phrase without a subject, first
#  sentence that is already complete, the phrase that may follow it, "ing" or "which")
_BND_FRAG = [
    ("Having reviewed the budget for a week,", "the committee approved it without changes", "approved it without changes",
     "The committee voted on the budget last night,", "approving it without changes", "ing"),
    ("Built on a bluff above the harbor,", "the lighthouse guided ships for a century", "guided ships for a century",
     "The town is proud of its lighthouse,", "which guided ships for a century", "which"),
    ("Hoping to attract younger readers,", "the magazine redesigned its cover", "redesigned its cover",
     "The magazine made one last change before the anniversary,", "redesigning its cover", "ing"),
    ("Because the river had flooded the lower fields,", "the farmers waited until June to plant", "waited until June to plant",
     "The farmers lost a month to the flood,", "waiting until June to plant", "ing"),
    ("Wrapped in a fog that lasted all morning,", "the harbor was nearly invisible", "was nearly invisible",
     "The captain steered by sound toward the harbor,", "which was nearly invisible", "which"),
    ("Once the mural was finished,", "the city held a small ceremony", "held a small ceremony",
     "The city thanked the painters in May,", "holding a small ceremony", "ing"),
    ("Trained as a chemist,", "Rosa treats cooking like an experiment", "treats cooking like an experiment",
     "Rosa brings her chemistry training to the kitchen,", "treating cooking like an experiment", "ing"),
    ("While the orchestra tuned,", "the audience waited in silence", "waited in silence",
     "The audience sat down without a word,", "waiting in silence", "ing"),
    ("Discovered in a flea market,", "the painting turned out to be worth a fortune", "turned out to be worth a fortune",
     "A teacher paid ten dollars for the painting,", "which turned out to be worth a fortune", "which"),
    ("Even though the forecast promised sun,", "a thunderstorm soaked the parade", "soaked the parade",
     "Nobody had expected the thunderstorm,", "which soaked the parade", "which"),
    ("When the last ferry had left,", "the island fell silent", "fell silent",
     "At dusk the last tourists left the island,", "which fell silent", "which"),
    ("After a decade of repairs,", "the old mill opened as a theater", "opened as a theater",
     "The town spent a decade on the old mill,", "which opened as a theater", "which"),
    ("To keep the paintings from fading,", "the curators dimmed the lights", "dimmed the lights",
     "The curators changed the look of the gallery,", "dimming the lights", "ing"),
    ("Although the climb had been long,", "the hikers cheered at the summit", "cheered at the summit",
     "The hikers reached the top at noon,", "cheering at the summit", "ing"),
]


_ING = {"approved": "approving", "guided": "guiding", "redesigned": "redesigning", "waited": "waiting", "was": "being",
        "held": "holding", "treats": "treating", "turned": "turning", "soaked": "soaking",
        "fell": "falling", "opened": "opening", "dimmed": "dimming", "cheered": "cheering"}


@family(fill_in=True)
def bnd_fragment_clause(rng, difficulty):
    """After an opening phrase the sentence still needs a main clause; after a complete
    clause and a comma, a second main clause would be a splice."""
    opening, main, bare, whole, follow, how = rng.choice(_BND_FRAG)
    verb, rest = bare.split(" ", 1)
    ing = f"{_ING[verb]} {rest}"
    needs_main = rng.random() < 0.5
    ds = [(bare, "This verb has no subject, and nothing joins it to the words before the comma.")]
    if needs_main:
        text = f"{opening} ___."
        correct = (main, "Correct. This gives the sentence a subject and a verb: a main clause.")
        ds += [(ing if how == "ing" else f"which {bare}", "This is not a main clause, so the sentence remains a fragment."),
               (f"and {ing}", "'and' has nothing to join here, and the sentence still has no main clause.")]
        expl = "The words before the comma cannot stand alone, so the blank must supply an independent clause, with its own subject and verb."
    else:
        text = f"{whole} ___."
        correct = (follow, "Correct. The words before the comma are already a complete sentence, and this phrase adds to it.")
        ds += [(main, _SPLICE), (f"and {ing}", "'and' would have to join two like parts, and the first part has no -ing form to match.")]
        expl = ("The words before the comma are already a complete sentence. A second full clause after a comma would be a splice, so what "
                "follows must depend on the first part.")
    if difficulty != "easy":
        text = rng.choice(["Few people know the story. ", "The archive has the whole account. ",
                           "The town still talks about it. "]) + text
    if difficulty == "hard":
        text = text + " " + rng.choice(["There is a photograph of that day.", "A newspaper told the rest.",
                                        "The story is still told today."])
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="clause_joining", explanation=expl,
                 tags=["conventions", "boundaries", "fragment"], est=50)


# (question word, subject, helping verb, rest of the question)
_BND_ASK = [
    ("why", "the bees", "had", "left the hive"), ("how", "the bridge", "had", "survived the flood"),
    ("where", "the first settlers", "had", "found fresh water"), ("why", "the bell", "had", "rung at midnight"),
    ("how", "the birds", "could", "find their way at night"), ("when", "the river", "would", "freeze again"),
    ("who", "the woman in the photograph", "was", ""), ("why", "the letters", "were", "never mailed"),
    ("how", "the glassmakers", "had", "made such a deep blue"), ("where", "the old road", "had", "once led"),
    ("why", "the museum", "had", "hidden the painting"), ("how long", "the seeds", "could", "stay alive in the ice"),
    ("what", "the carved signs", "might", "mean"), ("why", "the town", "had", "moved its cemetery"),
    ("whether", "the well", "would", "run dry"), ("whether", "the tower", "was", "safe to climb"),
]


@family(fill_in=True)
def bnd_end_mark(rng, difficulty):
    """Direct questions take a question mark and question order; indirect ones take neither."""
    word, subj, aux, rest = rng.choice(_BND_ASK)
    direct = rng.random() < 0.5
    ask = " ".join(filter(None, [f"{aux} {subj}" if word == "whether" else f"{word} {aux} {subj}", rest]))
    tell = " ".join(filter(None, [f"{word} {subj} {aux}", rest]))
    who = rng.choice({"easy": ["A visitor", "One student", "A reporter"],
                      "medium": ["The new curator", "A team of historians", "Two graduate students"],
                      "hard": ["In her notes, the surveyor", "After a week in the archive, the biographer",
                               "In the last chapter, the author"]}[difficulty])
    text = f"{who} {rng.choice(['asked a simple question:', 'raised a new question:', 'put the question plainly:'])} ___" if direct else \
        f"{who} {rng.choice(['wanted to know', 'wondered', 'tried to find out'])} ___"
    direct_order = "The question is asked directly, so the helping verb comes before the subject and a question mark ends the sentence."
    told = "The sentence only reports the question, so it keeps the order of a statement and ends with a period."
    options = {"ask?": f"{ask}?", "ask.": f"{ask}.", "tell.": f"{tell}.", "tell?": f"{tell}?"}
    good = "ask?" if direct else "tell."
    why = {"ask?": "This asks the question directly, but the sentence only reports that it was asked.",
           "ask.": "A direct question cannot end with a period." if direct else "The word order is that of a direct question, but the sentence only reports one.",
           "tell.": "After the colon the question itself is asked, so it needs the order and the mark of a question.",
           "tell?": "The mark is right, but the order is that of a reported question." if direct else "A sentence that only reports a question ends with a period."}
    return build(rng, fill(text, conv_stem(rng)), (options[good], f"Correct. {direct_order if direct else told}"),
                 [(options[k], why[k]) for k in options if k != good], subskill="clause_joining",
                 explanation=direct_order if direct else told, tags=["conventions", "boundaries", "end-mark"], est=45)


# =========================================================================== #
# v2.1 ADDITIONS — SUBJECT-VERB AGREEMENT
# =========================================================================== #
# (amount, tail, what it is); an amount taken as one whole is singular.
_SVA_QTY = [
    ("Twenty dollars", "a fair price for the tour", "amount of money"),
    ("Three hours", "not enough time for the climb", "span of time"),
    ("Five miles", "a long way to walk in the heat", "distance"),
    ("Ten percent of the budget", "set aside for repairs", "share"),
    ("Six weeks", "the usual wait for a permit", "span of time"),
    ("Forty acres", "enough land for the orchard", "area"),
    ("Half a ton of gravel", "needed for the path", "quantity"),
    ("Thirty minutes", "plenty of time to reach the gate", "span of time"),
    ("Two hundred pages", "a lot to read in one night", "quantity"),
    ("Fifteen dollars", "the usual fee for the ferry", "amount of money"),
    ("Three quarters of the orchard", "planted with apples", "share"),
    ("Sixty feet", "the legal limit for a new tower", "height"),
    ("Ten years", "a long time to wait for a harvest", "span of time"),
]
# Amounts that are counted one by one: plural, so that the singular is not right every time.
_SVA_QTY_PL = [
    ("Twenty silver dollars", "on display in the lobby case", "separate coins"),
    ("Three dozen lanterns", "needed for the parade", "separate lanterns"),
    ("Two hundred pages of the diary", "missing from the archive", "separate pages"),
    ("Ten percent of the seats", "reserved for students", "seats that can be counted"),
    ("Three quarters of the apples", "shipped north by rail", "apples that can be counted"),
    ("Half of the houses", "heated with wood", "houses that can be counted"),
    ("Forty of the acres", "too steep to plow", "separate acres"),
    ("Two thirds of the farms", "run by families", "farms that can be counted"),
]


_SVA_TITLES = [
    ("'Tales of the Harbor'", "a collection of twelve stories"),
    ("'The Gardeners'", "the author's best-known play"),
    ("The Hollow Hills", "a village of two hundred people"),
    ("'Notes on Weather'", "assigned in every section of the course"),
    ("Mathematics", "offered at eight in the morning"),
    ("'Letters from the Mill'", "available in most libraries"),
    ("'Bridges of the North'", "the museum's most popular exhibit"),
    ("The United Islands", "home to fewer than a thousand people"),
    ("'Three Sisters'", "performed every spring by the drama club"),
    ("Economics", "taught in the oldest building on campus"),
]


@family(fill_in=True)
def sva_quantity(rng, difficulty):
    """Amounts and titles take singular verbs; things counted one by one take plural ones."""
    plural = rng.random() < 0.45
    if plural:
        subj, tail, kind = rng.choice(_SVA_QTY_PL)
        rule = f"'{subj}' names {kind}, so it takes a plural verb"
    elif difficulty == "easy" or rng.random() < 0.6:
        subj, tail, kind = rng.choice(_SVA_QTY)
        rule = f"'{subj}' names one {kind}, so it takes a singular verb"
    else:
        subj, tail = rng.choice(_SVA_TITLES)
        rule = f"{subj} is a single title or name even though it looks plural, so the verb is singular"
    cue = None
    sentence = f"{subj} ___ {tail}."
    kinds = ("plain", "now", "then")
    if difficulty == "hard":
        kinds, cue = rng.choice([(("now",), "As things stand today"), (("then",), "Thirty years ago"),
                                 (("then",), "In my grandmother's day")])
        sentence = f"{cue}, {low(sentence)}"
    text, correct, ds, pool, when = _agree(rng, sentence, plural, _BE, kinds=kinds, cue=cue)
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="subject_verb_agreement",
                 explanation=f"{cap(rule)}.{when}", tags=["conventions", "agreement", "quantity-title"])


_SVA_GERUND = [
    # (gerund phrase, plural noun in it, verb forms (singular, plural, past, -ing), rest of the sentence)
    ("Running marathons", "marathons", ("requires", "require", "required", "requiring"), "months of training"),
    ("Collecting old maps", "maps", ("remains", "remain", "remained", "remaining"), "her favorite pastime"),
    ("Restoring antique clocks", "clocks", ("demands", "demand", "demanded", "demanding"), "patience and a steady hand"),
    ("Reading the letters aloud", "letters", ("brings", "bring", "brought", "bringing"), "the history to life"),
    ("Counting the nests each spring", "nests", ("takes", "take", "took", "taking"), "the volunteers a full week"),
    ("Mapping the sea caves", "caves", ("is", "are", "was", "being"), "the expedition's main goal"),
    ("Baking the festival loaves", "loaves", ("begins", "begin", "began", "beginning"), "before dawn"),
    ("Grading the essays", "essays", ("keeps", "keep", "kept", "keeping"), "the teachers busy all weekend"),
    ("Photographing the migrating cranes", "cranes", ("is", "are", "was", "being"), "harder than it looks"),
    ("Repairing the stone walls", "walls", ("falls", "fall", "fell", "falling"), "to the oldest farmers"),
    ("Translating the diaries", "diaries", ("takes", "take", "took", "taking"), "three translators a whole summer"),
    ("Feeding the goats", "goats", ("starts", "start", "started", "starting"), "the day on the farm"),
    ("Sorting the donated books", "books", ("fills", "fill", "filled", "filling"), "most of the volunteers' morning"),
    ("Tuning the organ's pipes", "pipes", ("requires", "require", "required", "requiring"), "a specialist from the city"),
    ("Painting the lighthouses", "lighthouses", ("costs", "cost", "cost", "costing"), "the county a small fortune"),
    ("Replanting the dunes", "dunes", ("protects", "protect", "protected", "protecting"), "the road behind them"),
]
# The contrast case: the -ing phrase only describes a plural noun, which is the subject.
_SVA_ING_NOUN = [
    ("Runners preparing for a marathon", "runners", ("needs", "need", "needed", "needing"), "months of training"),
    ("Volunteers counting the nests", "volunteers", ("spends", "spend", "spent", "spending"), "a full week on the marsh"),
    ("Divers mapping the sea caves", "divers", ("carries", "carry", "carried", "carrying"), "two lights each"),
    ("Bakers shaping the festival loaves", "bakers", ("begins", "begin", "began", "beginning"), "before dawn"),
    ("Teachers grading the final essay", "teachers", ("works", "work", "worked", "working"), "through the weekend"),
    ("Masons repairing the stone wall", "masons", ("charges", "charge", "charged", "charging"), "by the hour"),
    ("Students translating the diary", "students", ("meets", "meet", "met", "meeting"), "in the archive on Fridays"),
    ("Farmers replanting the hillside", "farmers", ("prefers", "prefer", "preferred", "preferring"), "native grasses"),
]


@family(fill_in=True)
def sva_gerund(rng, difficulty):
    """A gerund phrase is a singular subject, whatever plural noun it contains; a plural
    noun described by an -ing phrase is still plural."""
    plural = rng.random() < 0.45
    ger, bait, verbs, tail = rng.choice(_SVA_ING_NOUN if plural else _SVA_GERUND)
    if plural:
        rule = (f"the subject is the plural noun '{bait}'; the -ing phrase only says which {bait} are meant")
    else:
        rule = (f"the subject is the whole activity '{low(ger)}', which is one thing; '{bait}' is only part of it")
    mid = {"easy": "", "medium": f", {rng.choice(['as the newsletter points out', 'for better or worse', 'as a rule'])},",
           "hard": f", {rng.choice(['whatever the older books may say', 'as the article in the newspaper explained', 'despite the claims of several experts', 'to the surprise of most visitors'])},"}[difficulty]
    text, correct, ds, pool, when = _agree(rng, f"{ger}{mid} ___ {tail}.", plural, verbs, kinds=("plain", "now", "then"))
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="subject_verb_agreement",
                 explanation=("An activity named by an -ing phrase is one thing and takes a singular verb. When the "
                              f"-ing phrase only describes a noun, the verb agrees with that noun. Here {rule}.{when}"),
                 tags=["conventions", "agreement", "gerund-subject"])


@family(fill_in=True)
def sva_either_or(rng, difficulty):
    """either...or / neither...nor / not only...but also: agree with the nearer subject."""
    a, b, verbs = _sva_pair(rng)
    pair = rng.choice({"easy": ["either", "neither"], "medium": ["either", "neither", "not only"],
                       "hard": ["either", "neither", "not only"]}[difficulty])
    near_plural = rng.random() < 0.5
    first, second = (a, b) if near_plural else (b, a)
    subj = {"either": f"Either {first} or {second}", "neither": f"Neither {first} nor {second}",
            "not only": f"Not only {first} but also {second}"}[pair]
    if difficulty == "hard":
        subj += rng.choice([", according to the report,", ", as a rule,", ", for better or worse,"])
    text, correct, ds, pool, when = _agree(rng, f"{subj} ___ {verbs[4]}.", near_plural, verbs)
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="subject_verb_agreement",
                 explanation=(f"With '{pair}...', the verb agrees with the subject nearer to it "
                              f"('{second.split()[-1]}'), which is {'plural' if near_plural else 'singular'}: "
                              f"'{correct[0]}'.{when}"),
                 tags=["conventions", "agreement", "proximity-rule"])


# =========================================================================== #
# v2.1 ADDITIONS — PUNCTUATION
# =========================================================================== #


_SEMI_LISTS = [
    ("The tour stops in", [("Lyon", "France"), ("Turin", "Italy"), ("Basel", "Switzerland")]),
    ("The panel includes", [("Lena Marsh", "a marine biologist"), ("Omar Haddad", "an architect"), ("Priya Sen", "a historian")]),
    ("The orchestra will perform in", [("Portland", "Maine"), ("Austin", "Texas"), ("Boise", "Idaho")]),
    ("The judges were", [("Rosa Ibarra", "a chef"), ("Victor Lane", "a baker"), ("Hana Sato", "a food writer")]),
    ("The expedition visited", [("Tromsø", "Norway"), ("Nuuk", "Greenland"), ("Reykjavík", "Iceland")]),
    ("The grant funds", [("new microscopes", "ordered in May"), ("a visiting lecturer", "arriving in fall"), ("two internships", "starting in June")]),
    ("The festival honored", [("Mateo Ruiz", "a sculptor"), ("Wren Adler", "a poet"), ("Idris Bello", "a filmmaker")]),
    ("The relay passed through", [("Dover", "Delaware"), ("Salem", "Oregon"), ("Helena", "Montana")]),
    ("The museum acquired", [("a map", "drawn in 1790"), ("a ledger", "kept by the first mayor"), ("a quilt", "sewn by mill workers")]),
    ("The crew included", [("Chloe Park", "the navigator"), ("Felix Moreau", "the cook"), ("Nadia Rahman", "the medic")]),
]


@family(fill_in=True, small_space=True)
def punct_semicolon_list(rng, difficulty):
    """Items that contain commas are separated by semicolons; the comma inside an item stays."""
    lead, items = rng.choice(_SEMI_LISTS)
    (a1, a2), (b1, b2), (c1, c2) = items
    kind = rng.choice(["between", "inside", "plain"] if difficulty != "hard" else ["between", "last", "inside", "plain"])
    colon = "A colon introduces a list; it cannot stand inside one."
    if kind == "between":
        left, right = f"{lead} {a1}, {a2}", f"{b1}, {b2}; and {c1}, {c2}."
        good, right_why = ";", "Each item contains a comma, so semicolons separate the items."
        why = {",": "With a comma here, the reader cannot tell where the first item ends.", ":": colon, "": "Without a mark, two items run together."}
    elif kind == "last":
        left, right = f"{lead} {a1}, {a2}; {b1}, {b2}", f"and {c1}, {c2}."
        good, right_why = ";", "A semicolon separates the first two items, so one separates the last two as well."
        why = {",": "The separator must stay the same: a semicolon stands between the first two items.", ":": colon,
               "": "Without a mark, the last two items run together."}
    elif kind == "inside":
        left, right = f"{lead} {a1}", f"{a2}; {b1}, {b2}; and {c1}, {c2}."
        good, right_why = ",", "Inside an item, a comma sets off the words that describe it; the semicolons separate the items."
        why = {";": "A semicolon separates one item from the next, but these words describe the item before them.", ":": colon,
               "": "The words that describe the item need a comma before them, as in the other items."}
    else:
        left, right = f"{lead} {a1}", f"{b1}, and {c1}."
        good, right_why = ",", "These items have no commas inside them, so commas separate them."
        why = {";": "Semicolons separate items only when the items themselves contain commas.", ":": colon, "": "Without a mark, two items run together."}
    correct, ds, text = _marks(rng, left, right, good, why, right_why)
    if difficulty != "easy":
        text = rng.choice(["The program is printed on the back. ", "The notice went up on Monday. ", "The details were announced in May. "]) + text
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation",
                 explanation=("Find where each item begins and ends. When items have commas inside them, semicolons separate one item from the "
                              "next, and the commas stay inside the items. When they have none, commas are enough."),
                 tags=["conventions", "punctuation", "semicolon-list"], est=55)


_DASH_PAREN = [
    ("The three founders", "Lena, Omar, and Priya", "met in a college chemistry lab"),
    ("Two of the bridges", "the oldest and the longest", "closed for repairs last spring"),
    ("The main ingredients", "flour, butter, and sea salt", "cost almost nothing"),
    ("Several instruments", "a cello, two violins, and a harp", "were donated to the school"),
    ("The winning entries", "a mural, a short film, and a poem", "will tour the county"),
    ("The three largest towns", "Harlan, Weston, and Mill Creek", "share a single hospital"),
    ("Four of the volunteers", "Tessa, Bruno, Esme, and Gavin", "stayed until midnight"),
    ("The oldest trees", "two oaks, an elm, and a beech", "predate the village"),
    ("The band's instruments", "a fiddle, a banjo, and an upright bass", "fit in one small van"),
    ("Several crops", "barley, oats, and rye", "survived the late frost"),
    ("Three of the paintings", "the harbor scene, the portrait, and the storm", "were sold at auction"),
    ("The island's exports", "wool, honey, and smoked fish", "travel by ferry twice a week"),
]


@family(fill_in=True, small_space=True)
def punct_dash_paren(rng, difficulty):
    """An interrupting list needs a matched pair of dashes or parentheses.

    A pair of commas around the list is never shown or asked for: many guides call that less clear
    rather than wrong ("The oldest trees, two oaks, an elm, and a beech, predate the
    village"). See docs/fact-checks/v320-grammar.md."""
    head, inner, pred = rng.choice(_DASH_PAREN)
    text, correct, ds, expl = _pair_marks(rng, head, inner, pred, [" —", ")"], rng.choice(["open", "close"]))
    if difficulty == "hard":
        text = text + " " + rng.choice(["The story is well known locally.", "Few people remember the details.",
                                        "A short article explains why."])
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation", explanation=expl,
                 tags=["conventions", "punctuation", "dash-paren"], est=50)


# (title used like part of the name, the same person described by a phrase of its own, rest of the sentence)
_TITLES = [
    ("Marine biologist", "A marine biologist from Maine", "has mapped the reef twice"),
    ("Landscape architect", "A landscape architect from Oregon", "designed the riverside park"),
    ("Jazz pianist", "A jazz pianist from the valley", "opened the festival"),
    ("Documentary filmmaker", "A documentary filmmaker from Chicago", "spent a year on the island"),
    ("Volcano expert", "An expert on volcanoes", "led the first expedition"),
    ("Children's author", "The author of nine books for children", "visited the school in May"),
    ("Retired judge", "A judge who retired last spring", "will chair the committee"),
    ("Textile historian", "A historian of textiles", "dated the quilt to 1840"),
    ("Chess champion", "The state's youngest chess champion", "gives free lessons on Saturdays"),
    ("Bridge engineer", "The engineer in charge of the bridge", "warned the council in 2015"),
    ("Pastry chef", "A pastry chef from Lyon", "teaches the evening class"),
    ("Local historian", "A retired postman with a love of history", "found the letters in an attic"),
]


_LAST_NAMES = ["Marsh", "Haddad", "Sen", "Ibarra", "Lane", "Sato", "Ruiz", "Adler", "Bello", "Park", "Moreau", "Rahman", "Okafor", "Lindqvist"]


@family(fill_in=True)
def punct_title_name(rng, difficulty):
    """No commas between a title and a name ("marine biologist Lena Marsh"); a pair around a
    name that is added to a full phrase ("A marine biologist from Maine, Lena Marsh, ...")."""
    title, phrase, rest = rng.choice(_TITLES)
    name = f"{rng.choice(NAMES)} {rng.choice(_LAST_NAMES)}"
    kind = rng.choice(["title", "phrase", "after"])
    if kind == "after":          # the name comes first, the phrase after it
        name, phrase = low(phrase), name
    lead = title if kind == "title" else phrase
    if difficulty != "easy" and kind != "after":
        lead = f"{rng.choice(['According to the program,', 'In the last chapter,', 'That same year,'])} {low(lead)}"
    a, (b, *_), z = lead.split()[-1], name.split(), rest.split()[0]
    whole = {"none": f"{a} {name} {z}", "both": f"{a}, {name}, {z}", "first": f"{a}, {name} {z}", "last": f"{a} {name}, {z}"}
    good = "none" if kind == "title" else "both"
    why = {"none": f"The words '{name}' are added to a phrase that is already complete, so they need a comma on each side.",
           "both": f"'{lead.split(', ')[-1]}' works as a title, part of the name, so no commas divide them.",
           "first": "One comma alone opens an interruption that is never closed." if kind != "title" else "No comma divides a title from the name.",
           "last": "One comma alone separates the subject from its verb."}
    correct = (whole[good], f"Correct. A title that comes straight before a name is part of it, so there are no commas." if kind == "title" else
               "Correct. The added words are set off by a comma on each side.")
    text = f"{' '.join(lead.split()[:-1])} ___ {' '.join(rest.split()[1:])}.".strip()
    if difficulty == "hard":
        text += " " + rng.choice(["The interview is online.", "A photograph shows the event.", "The town still talks about it."])
    return build(rng, fill(text, conv_stem(rng)), correct, [(whole[k], why[k]) for k in whole if k != good], subskill="punctuation",
                 explanation=("A title without 'a' or 'the' belongs to the name: no commas. When a full noun phrase already names the person, "
                              "the second one is extra information and takes a comma on each side."),
                 tags=["conventions", "punctuation", "title-and-name"], est=50)


# =========================================================================== #
# v2.1 ADDITIONS — PRONOUNS
# =========================================================================== #
_SHIFT = [
    ("If one wants to master the cello,", "must practice every day", "one"),
    ("When you reach the summit,", "can see three states", "you"),
    ("If one reads the manual carefully,", "will find the answer on the first page", "one"),
    ("When you plant tomatoes too early,", "risk losing them to frost", "you"),
    ("Once one has tasted the rye loaf,", "rarely goes back to white bread", "one"),
    ("When you enter the archive,", "must sign the register", "you"),
    ("When one volunteers at the shelter,", "learns patience quickly", "one"),
    ("If you want the best seats,", "should arrive an hour early", "you"),
    ("If one studies the tide tables,", "can predict the best time to launch", "one"),
    ("When you taste the rye loaf,", "understand why the line is so long", "you"),
    ("Once one has learned the knots,", "never forgets them", "one"),
    ("When we crossed the pass,", "could see the whole valley", "we"),
    ("Because we had missed the last ferry,", "spent the night on the island", "we"),
    ("When we opened the trunk,", "found a stack of old letters", "we"),
    ("If we leave before dawn,", "will reach the reef by noon", "we"),
    ("Although we had studied the map,", "took the wrong turn twice", "we"),
    ("Once we had learned the song,", "sang it at every campfire", "we"),
    ("When visitors arrive after noon,", "will find the gates locked", "they"),
    ("If students miss the deadline,", "forfeit the deposit", "they"),
    ("Once the hikers reach the ridge,", "can see the whole valley", "they"),
    ("If travelers miss the last ferry,", "must stay the night on the island", "they"),
    ("When new members sign the book,", "receive a key to the workshop", "they"),
    ("If divers stay down too long,", "run short of air", "they"),
    ("If a visitor arrives after closing,", "will find the gates locked", "he or she"),
    ("Once a person learns to sail,", "never forgets the feel of the wind", "he or she"),
]
# Never offer "they" beside "he or she": singular "they" is standard for "a visitor", so
# both would be right. Nor "one" beside "he or she", "we" or "they", where a general "one"
# can be defended. "I" is the shortest option there is and an unmistakable shift.
_SHIFT_WRONG = {"one": ["you", "I", "we", "people"], "you": ["one", "I", "we", "he or she", "people"],
                "we": ["you", "I", "they", "people"], "they": ["you", "I", "we", "a person"],
                "he or she": ["you", "I", "we", "people"]}


@family(fill_in=True)
def pron_shift(rng, difficulty):
    """Keep the point of view consistent (one / you / we / they)."""
    lead, pred, right = rng.choice(_SHIFT)
    rationale = {"you": "Shifting to 'you' changes the point of view set in the first clause.",
                 "one": "Shifting to 'one' changes the point of view set in the first clause.",
                 "they": "'they' brings in other people; the first clause is about 'we'.",
                 "we": "'we' brings in the writer, who is not part of the first clause.",
                 "I": "'I' shifts to the first person singular, a point of view the first clause does not use.",
                 "people": "'people' starts over with a new, general noun instead of keeping the point of view "
                           "of the first clause.",
                 "a person": "'a person' is singular and general, but the first clause is about a plural group.",
                 "he or she": "'he or she' changes the point of view: the first clause speaks to 'you'."}
    if right in ("he or she", "they"):
        correct = (right, "Correct. The first clause is in the third person "
                          f"{'singular' if right == 'he or she' else 'plural'}, so the second clause keeps that "
                          "point of view.")
    else:
        correct = (right, f"Correct. The first clause uses '{right}', so the second clause keeps the same "
                          "point of view.")
    pool = [(w, rationale[w]) for w in _SHIFT_WRONG[right]]
    text = f"{lead} ___ {pred}."
    story = right == "we" and " had " in f"{lead} " or lead.startswith(("When we crossed", "When we opened"))
    if difficulty != "easy":
        text = rng.choice(["It happened last summer. ", "The story is told often. ", "The trip began badly. "] if story else
                          ["The guidebook has a section on this. ", "Ask anyone who has done it. ",
                           "The advice is old but sound. "]) + text
    if difficulty == "hard":
        text = text + " " + rng.choice(["Nobody minded.", "There is a photograph of that day.",
                                        "The whole trip took a week."] if story else
                                       ["It happens every year.", "The lesson is quickly learned.",
                                        "Most people find this out the hard way."])
    return build(rng, fill(text, conv_stem(rng)), correct, [], pool=pool, subskill="pronouns",
                 explanation=("A sentence keeps one point of view: if it begins with 'one', 'you', 'we' or a "
                              "third-person noun, it does not switch partway through."),
                 tags=["conventions", "pronouns", "shift"])


# Form 1. (two clauses, noun phrase that sums them up, its noun, plural?, what it did)
_VAGUE = [
    ("The ferry was canceled and the road flooded", "a combination", "combination", False,
     "stranded the island for two days"),
    ("The company cut prices and doubled its staff", "moves", "moves", True, "paid off within a year"),
    ("The orchestra lost its conductor and its hall in the same month", "two blows", "blows", True,
     "nearly ended the season"),
    ("The river rose and the levee held", "an outcome", "outcome", False, "surprised the engineers"),
    ("The bakery raised its prices and shortened its hours", "changes", "changes", True, "cost it several regulars"),
    ("The team practiced in silence for a week", "an experiment", "experiment", False, "pleased the coach"),
    ("The library closed on Mondays and opened later on Saturdays", "a schedule", "schedule", False,
     "confused many patrons"),
    ("The storm toppled the old oak and spared the barn", "a result", "result", False, "still puzzles the farmer"),
    ("The clinic added evening hours and hired two nurses", "steps", "steps", True, "cut waiting times in half"),
    ("The mural was finished a week early and under budget", "a finish", "finish", False, "delighted the council"),
    ("The glacier retreated and the valley greened", "a shift", "shift", False, "puzzled the first surveyors"),
    ("The team lost its first six games and then won nine straight", "a turnaround", "turnaround", False,
     "stunned the league"),
    ("The museum lowered its fee and stayed open until nine", "two decisions", "decisions", True,
     "doubled its evening crowd"),
    ("The printer jammed and the backup had no ink", "a pair of failures", "failures", True,
     "delayed the program by an hour"),
    ("The town rerouted trucks and planted trees along Main Street", "improvements", "improvements", True,
     "brought shoppers back"),
    ("The guide forgot the map and took the wrong fork", "mistakes", "mistakes", True, "added four miles to the hike"),
]
# Form 2. (sentence with two nouns, clause after the blank, the noun meant, sentence that settles it)
_VAGUE_TWO = [
    ("The truck clipped the gate on its way into the yard, and", "had to be replaced", "the gate",
     "The truck had only a scratch."),
    ("The kite struck the lantern as it fell, and", "was torn beyond repair", "the kite",
     "The lantern was not even dented."),
    ("When the canoe hit the dock,", "cracked along one side", "the canoe", "The dock showed no mark at all."),
    ("The ladder fell against the window, but", "did not break", "the window", "The ladder lost two rungs."),
    ("The new pump was joined to the old pipe, and by morning", "was leaking", "the old pipe",
     "The pump itself was dry."),
    ("The clock stood beside the mirror until", "was sold", "the clock", "The mirror is still in the hall."),
    ("The ferry passed the tanker just before", "ran aground", "the tanker", "The ferry docked on time."),
    ("The letter was tucked inside the atlas, so", "was found first", "the atlas",
     "The letter slipped out a week later."),
    ("The piano arrived on the same truck as the stage curtain, but", "was too wide for the door",
     "the piano", "The curtain was hung that night."),
    ("The bridge replaced a wooden crossing, and", "washed out twice in its first ten years", "the wooden crossing",
     "The bridge has never closed."),
]
# Form 3. (source, verb, plural?, rest of the sentence)
_VAGUE_SOURCE = [
    ("report", "states", "that the bridge is safe for another decade"),
    ("letter", "explains", "why the family left the valley in 1911"),
    ("guidebook", "claims", "that the trail takes three hours"),
    ("weather map", "shows", "that the front will pass by noon"),
    ("manual", "recommends", "that the filter be changed twice a year"),
    ("newspaper", "reports", "that the mill will reopen in the spring"),
    ("map legend", "explains", "what the dotted lines mean"),
    ("ship's log", "records", "that the crew saw land on the ninth day"),
    ("park brochure", "warns", "that the lower falls are closed in winter"),
    ("exhibit label", "says", "that the vase was mended in 1850"),
]


@family(fill_in=True)
def pron_vague(rng, difficulty):
    """A pronoun needs one clear noun. Three forms: sum up two events with a noun phrase
    that fits the grammar; name which of two things is meant; name a source without an
    extra pronoun. No option begins with a broad 'which', which many editors accept."""
    form = rng.choices([1, 2, 3], weights=[4, 3, 3] if difficulty == "hard" else [5, 3, 2])[0]
    stem = conv_stem(rng)
    lead_ins = ["Last winter, ", "In 2019, ", "That spring, "]
    if form == 1:
        lead, phrase, noun, plural, tail = rng.choice(_VAGUE)
        it, this = ("they", "these") if plural else ("it", "this")
        correct = (f"{phrase} that {tail}", f"Correct. '{cap(phrase)}' names the idea, and 'that' ties the rest to it, so "
                                            "the sentence keeps one main clause.")
        ds = [(f"{phrase} {tail}", "The noun is there, but without 'that' this is a second complete sentence joined "
                                   "by a comma: a comma splice.")]
        pool = [(f"{it} {tail}", f"'{it}' has no one noun to refer to, and the comma joins two sentences."),
                (f"{this} {tail}", f"'{this}' has no one noun to refer to, and the comma joins two sentences."),
                (f"{this} {noun} {tail}", "The noun is clear, but this is a complete sentence, so the comma before it "
                                          "makes a splice."),
                (f"{phrase} that {it} {tail}", f"'that' is already the subject of the verb; '{it}' is one too many."),
                (f"and {phrase} that {tail}", "After 'and' the reader expects a second main clause, but this part has "
                                              "no main verb.")]
        text = f"{lead}, ___."
        if difficulty != "easy":
            text = rng.choice(lead_ins) + low(text)
        if difficulty == "hard":
            text = text + " " + rng.choice(["Nobody had predicted it.", "The town still talks about that year.",
                                            "A reporter wrote about it in May."])
        expl = ("A pronoun must point to one noun. When it would have to stand for a whole idea, name the idea with a "
                "noun phrase, and attach that phrase to the sentence without making a comma splice.")
    elif form == 2:
        lead, clause, meant, settle = rng.choice(_VAGUE_TWO)
        stem = rng.choice(["Which choice makes the sentence clearest?",
                           "Which choice leaves no doubt about what the sentence means?"])
        correct = (meant, f"Correct. The sentence names two things, so repeating '{meant}' shows which one is meant.")
        vague = "This could be either of the two things just named."
        pool = [("it", vague), ("that", vague), ("that one", vague), ("this one", vague),
                ("one of them", "This does not say which of the two is meant."),
                ("one or the other", "This does not say which of the two is meant."),
                ("something there", "This is vaguer still: it does not say that either of the two things is meant.")]
        ds = []
        text = f"{lead} ___ {clause}. {settle}"
        if difficulty == "hard":
            text = text + " " + rng.choice(["That was in March.", "A neighbor saw it happen.",
                                            "The whole street heard about it."])
        expl = "When two nouns could be the one a pronoun stands for, repeat the noun that is meant."
    else:
        source, verb, rest = rng.choice(_VAGUE_SOURCE)
        base = {"says": "say", "claims": "claim"}.get(verb, verb[:-1])
        correct = (f"The {source} {verb}", f"Correct. '{cap(source)}' is the subject, so no extra pronoun is needed.")
        ds = [(f"The {source}, it {verb}", f"'it' repeats the subject: '{source}' and 'it' are the same thing.")]
        pool = [(f"In the {source}, they {base}", "'they' has no noun to refer to; nobody has been named."),
                (f"In the {source} {verb}", f"The verb has no subject: '{source}' is inside the phrase after 'In'."),
                (f"The {source} it {verb}", "'it' is one subject too many, and the sentence has no main verb."),
                (f"It {verb}", "'It' has no noun to refer to, so the reader cannot tell what the source is."),
                (f"They {base}", "'They' has no noun to refer to, so the reader cannot tell who is meant.")]
        text = f"___ {rest}."
        if difficulty != "easy":
            text = text + " " + rng.choice(["Two readers wrote in to disagree.", "Few people noticed.",
                                            "A second source says the same."])
        expl = "Make the source the subject of the verb. A pronoun beside it repeats the subject or points to nothing."
    return build(rng, fill(text, stem), correct, ds, pool=pool, subskill="pronouns",
                 explanation=expl,
                 tags=["conventions", "pronouns", "vague-reference"], est=50)


_REFL_COMP = [
    ("The director gave the award to {N} and ___", "object"),
    ("The invitation was meant for {N} and ___", "object"),
    ("The coach chose {N} and ___ to lead the drills", "object"),
    ("Please return the keys to {N} or ___", "object"),
    ("{N} and ___ will present the plan on Monday", "subject"),
    ("Neither {N} nor ___ expected the storm", "subject"),
]


@family(fill_in=True)
def pron_reflexive_compound(rng, difficulty):
    """Reflexives misused in compound subjects and objects (him/her/us/them, not -self)."""
    frame, role = rng.choice(_REFL_COMP)
    key = rng.choice(["he", "she", "we", "they"])
    subj, obj, poss, refl = _PRON_SETS[key]
    name = rng.choice(NAMES)
    text = frame.format(N=name) + "."
    if role == "object":
        correct = (obj, f"Correct. The pronoun is an object, so '{obj}' is needed; a reflexive is wrong "
                        "because the subject is someone else.")
        ds = [(refl, f"'{refl}' is reflexive; it needs '{subj}' as the subject of the same clause."),
              (subj, f"'{subj}' is subjective case, but the pronoun is an object here."),
              (poss if poss != obj else ("hers" if key == "she" else poss),
               "A possessive cannot be the object here.")]
        if poss == obj:
            ds[2] = ("hers", "A possessive cannot be the object here.")
    else:
        correct = (subj, f"Correct. The pronoun is part of the subject, so the subjective '{subj}' is needed.")
        ds = [(refl, "A reflexive pronoun can never be a subject."),
              (obj, f"'{obj}' is objective case, but the pronoun is part of the subject."),
              (poss if poss != obj else ("hers" if key == "she" else poss), "A possessive cannot be the subject.")]
        if poss == obj:
            ds[2] = ("hers", "A possessive cannot be the subject.")
    if difficulty != "easy":
        text = rng.choice(["In the end, ", "To nobody's surprise, ", "As planned, "]) + soft_low(text)
    if difficulty == "hard":
        text = text + " " + rng.choice(["No one objected.", "The announcement came on Friday.",
                                        "The decision was final."])
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="pronouns",
                 explanation=("A reflexive pronoun ('himself', 'ourselves') is used only when the subject "
                              "acts on itself; in a compound subject or object, use the plain subjective or "
                              "objective form."),
                 tags=["conventions", "pronouns", "reflexive-compound"])


# =========================================================================== #
# v2.1 ADDITIONS — MODIFIERS
# =========================================================================== #
_MODIFIERS.extend([
    ("Soaked by the sudden downpour,", "the hikers", "the trail", "the map", "the afternoon",
     "took shelter under a ledge", "The forecast had promised sun.", "The rain stopped within an hour."),
    ("Restored by local volunteers,", "the carousel", "the children", "the riders", "the summer",
     "reopened in June", "The carousel had sat idle for a decade.", "Lines formed on the first day."),
    ("Known for her patience,", "the teacher", "the lesson", "the classroom", "the bell",
     "waited for every hand to go down", "The class was unusually restless.", "The quiet lasted the rest of the hour."),
    ("Forged from a single piece of iron,", "the gate", "the blacksmith", "the garden", "the century",
     "has never needed repair", "The estate dates from the 1700s.", "It still swings without a sound."),
    ("Tired of the long commute,", "Samir", "the train", "the office", "the schedule",
     "moved closer to the city", "The trip took ninety minutes each way.", "He now walks to work."),
    ("Praised by every critic,", "the novel", "the author", "the readers", "the prize",
     "sold out its first printing in a week", "The publisher had printed only a few thousand copies.", "A second printing followed."),
    ("Left in the sun all afternoon,", "the chocolate", "the picnic", "the children", "the basket",
     "melted into a puddle", "Nobody had thought to pack a cooler.", "The sandwiches survived."),
    ("Written in haste,", "the letter", "the clerk", "the office", "the deadline",
     "contained three spelling errors", "The deadline fell on a Friday.", "The errors were caught the next morning."),
    ("Warned about the ice,", "the drivers", "the road", "the bridge", "the night",
     "slowed to a crawl", "A cold front had arrived at dusk.", "No accidents were reported."),
    ("Fed twice a day,", "the goats", "the hay", "the barn", "the winter",
     "grew fat by spring", "The hay came from the upper field.", "The kids were born in April."),
    ("Carved from a single log,", "the canoe", "the carver", "the river", "the village",
     "weighs less than fifty pounds", "The log came from a fallen cedar.", "It has crossed the lake many times."),
    ("Alarmed by the smoke,", "the neighbors", "the fire", "the kitchen", "the alarm",
     "called the fire department", "The smoke turned out to be burnt toast.", "Everyone laughed about it later."),
    ("Delayed by fog,", "the ferries", "the lighthouse", "the harbor", "the gulls",
     "ran two hours late", "A thick fog settled over the bay at dawn.", "The last boat left after dark."),
    ("Hoping to attract younger readers,", "the magazine", "the readers", "the cover", "the newsstand",
     "redesigned its cover", "Sales had slipped for three years.", "Subscriptions rose that fall."),
    ("Perched on the cliff,", "the lighthouse", "the sailors", "the waves", "the storm",
     "can be seen for twenty miles", "The cliff rises three hundred feet above the surf.", "Its lamp still turns each night."),
    ("Weakened by years of flooding,", "the old pier", "the fishermen", "the tide", "the forecast",
     "was finally torn down", "The pier had stood since 1902.", "A new one opened the next summer."),
    ("Grateful for the rain,", "the farmers", "the fields", "the crops", "the forecast",
     "postponed the irrigation", "The spring had been the driest in decades.", "The barley recovered within weeks."),
    ("Stacked to the ceiling,", "the boxes", "the movers", "the hallway", "the afternoon",
     "blocked the only window", "The archive had run out of shelf space.", "Volunteers sorted them over the winter."),
    ("Famous for its sourdough,", "the bakery", "the customers", "the street", "the morning",
     "sells out by ten", "The shop has stood on Elm Street since 1962.", "Regulars arrive before the doors open."),
    ("Nervous before the audition,", "Chloe", "the violin", "the judges", "the hall",
     "practiced the opening bars one more time", "The audition was held in the old concert hall.", "She won the seat."),
    ("Hidden by tall grass,", "the stone marker", "the hikers", "the ranger", "the summer",
     "went unnoticed for years", "The marker dates from the first survey of the valley.", "A ranger found it last July."),
    ("Rebuilt after the fire,", "the barn", "the farmer", "the horses", "the winter",
     "now has a metal roof", "Lightning struck the old barn in August.", "The horses moved back in by spring."),
    ("Impressed by the design,", "the judges", "the bridge", "the drawings", "the ceremony",
     "awarded first prize to the students", "The competition drew entries from six schools.", "The bridge will be built next year."),
])
# The first sentence fixes the meaning; each wrong option moves the limiting word so that the
# second sentence says something else, or breaks the word order. "Only" directly before the
# verb ("Maya only answered three") is never offered: it is standard English in edited prose
# (docs/fact-checks/v320-grammar.md), so it could be defended.
# (first sentence, second sentence, right wording, [(wrong wording, what it says instead), ...])
_ONLY = [
    ("Of the ten questions on the quiz, Maya answered three.", "In other words, ___ questions.",
     "Maya answered only three",
     [("only Maya answered three", "This says that nobody except Maya answered three."),
      ("only three answered", "This says that three people answered questions."),
      ("Maya answered almost three", "This says that she answered fewer than three."),
      ("the only Maya answered three", "This says that there is just one person named Maya.")]),
    ("The museum opens on Saturdays and on no other day.", "That is, ___ Saturdays.",
     "the museum opens only on",
     [("only the museum opens on", "This says that every other place is closed on Saturdays."),
      ("the only museum opens on", "This says that there is just one museum."),
      ("only museums open on", "This says that no other kind of place is open on Saturdays."),
      ("the museum almost opens on", "This says that the museum does not quite open.")]),
    ("The recipe calls for one egg, not two.", "Put another way, ___ one egg.",
     "the recipe calls for only",
     [("only the recipe calls for", "This says that nothing else calls for an egg."),
      ("the only recipe calls for", "This says that there is just one recipe."),
      ("only recipes call for", "This says that nothing but recipes calls for an egg."),
      ("the recipe almost calls for", "This says that the recipe does not quite call for an egg.")]),
    ("The ferry crosses to the island and goes nowhere else.", "That is, ___ to the island.",
     "the ferry crosses only",
     [("only the ferry crosses", "This says that nothing else crosses to the island."),
      ("the only ferry crosses", "This says that there is just one ferry."),
      ("only ferries cross", "This says that no other kind of boat crosses to the island."),
      ("the ferry almost crosses", "This says that the ferry does not quite get there.")]),
    ("Of the five bridges, two are open to trucks.", "In other words, ___ to trucks.",
     "only two bridges are open",
     [("two bridges are open only", "This says that the two bridges are closed to everything except trucks."),
      ("the only two bridges are open", "This says that there are just two bridges in all."),
      ("almost two bridges are open", "This says that fewer than two bridges are open."),
      ("only bridges are open", "This says that nothing but bridges is open to trucks.")]),
    ("The lab's budget covers equipment and nothing else.", "Put simply, ___ equipment.",
     "the budget covers only",
     [("only the budget covers", "This says that no other fund covers equipment."),
      ("the only budget covers", "This says that there is just one budget."),
      ("only budgets cover", "This says that nothing but budgets covers equipment."),
      ("the budget nearly covers", "This says that the money falls a little short.")]),
    ("Theo has read the first chapter and no more.", "In other words, ___ the first chapter.",
     "Theo has read only",
     [("only Theo has read", "This says that nobody else has read the chapter."),
      ("Theo has not read", "This contradicts the first sentence."),
      ("the only Theo has read", "This says that there is just one person named Theo."),
      ("Theo has read all but", "This says that he has read everything except the first chapter.")]),
    ("The bakery sells rye bread on Fridays and on no other day.", "That is, ___ Fridays.",
     "the bakery sells rye bread only on",
     [("the bakery sells only rye bread on", "This says that rye bread is all the bakery sells on Fridays."),
      ("only the bakery sells rye bread on", "This says that no other shop sells rye bread on Fridays."),
      ("the only bakery sells rye bread on", "This says that there is just one bakery."),
      ("the bakery sells the only rye on", "This says that no other shop has rye on Fridays.")]),
    ("Two of the twelve divers reached the lower deck.", "Put another way, ___ the lower deck.",
     "only two divers reached",
     [("two divers reached only", "This says that the two divers reached nothing except the lower deck."),
      ("the only two divers reached", "This says that there were just two divers in all."),
      ("two divers almost reached", "This says that the two divers did not quite get there."),
      ("only divers reached", "This says that nobody but divers got there.")]),
    ("The telescope can be used by staff and by nobody else.", "In other words, ___ staff.",
     "the telescope can be used only by",
     [("only the telescope can be used by", "This says that staff can use nothing except the telescope."),
      ("the only telescope can be used by", "This says that there is just one telescope."),
      ("only telescopes can be used by", "This says that staff can use nothing except telescopes."),
      ("the telescope can be used by all but", "This says that everyone except the staff can use it.")]),
    ("Nearly every seat was taken; a handful were empty.", "In other words, ___ full.",
     "the hall was almost",
     [("almost every hall was", "This speaks of many halls, but the first sentence is about one."),
      ("the almost hall was", "'almost' cannot describe the noun 'hall'."),
      ("the hall was not at all", "This says the opposite: that the hall was empty."),
      ("no hall was", "This says that every hall had empty seats.")]),
    ("Nearly all the tickets were sold; a dozen remained.", "That is, ___ sold.",
     "almost every ticket was",
     [("every ticket was almost", "This says that no ticket was quite sold."),
      ("almost no ticket was", "This says the opposite: that hardly any were sold."),
      ("every ticket was", "This says that no tickets remained."),
      ("every single almost ticket was", "'almost' cannot describe the noun 'ticket'.")]),
    ("The orchestra plays the symphony in May and at no other time.", "In short, ___ in May.",
     "the orchestra plays the symphony only",
     [("the orchestra plays only the symphony", "This says that the orchestra plays nothing else in May."),
      ("only the orchestra plays the symphony", "This says that no other group plays the symphony in May."),
      ("the only orchestra plays the symphony", "This says that there is just one orchestra."),
      ("only orchestras play the symphony", "This says that no other kind of group plays it.")]),
    ("The ranger checks the north trail and leaves the south one alone.", "That is, ___ the north trail.",
     "the ranger checks only",
     [("only the ranger checks", "This says that nobody else checks the north trail."),
      ("the only ranger checks", "This says that there is just one ranger."),
      ("only rangers check", "This says that nobody but rangers checks the north trail."),
      ("the ranger almost checks", "This says that the ranger stops short of checking it.")]),
]


@family(fill_in=True, small_space=True)
def mod_only(rng, difficulty):
    """Place 'only'/'almost' next to the word it limits (meaning fixed by a context sentence)."""
    context, frame, right, wrongs = rng.choice(_ONLY)
    correct = (right, "Correct. The limiting word sits directly before the word it limits, matching "
                      "the meaning of the first sentence.")
    text = f"{context} {frame}"
    if difficulty == "hard":
        text = text + " " + rng.choice(["The distinction matters.", "Nobody disputes this.",
                                        "The point is easy to miss."])
    stem = rng.choice(["Which choice completes the second sentence so that it matches the meaning of the first?",
                       "Which choice gives the second sentence the same meaning as the first?"])
    return build(rng, fill(text, stem), correct, [], pool=wrongs, subskill="modifiers",
                 explanation=("Words like 'only' and 'almost' limit what comes right after them, so moving them "
                              "changes what the sentence says. Read each choice and ask what it claims."),
                 tags=["conventions", "modifiers", "only-placement"], est=50)


_PASSIVE_DANGLE = [
    ("Having finished the exam,", "the students handed in their papers",
     "the papers were handed in by the students", "the papers were collected",
     "their papers having been handed in"),
    ("After reviewing the evidence,", "the jury reached a verdict",
     "a verdict was reached by the jury", "a verdict was announced",
     "the verdict was reached"),
    ("To reach the summit before noon,", "the climbers left camp at four",
     "camp was left at four by the climbers", "an early start was needed",
     "the camp was abandoned at four"),
    ("While repairing the roof,", "the carpenter found a wasp nest",
     "a wasp nest was found by the carpenter", "a wasp nest was discovered",
     "there was a wasp nest found"),
    ("Hoping to save money,", "the family canceled the trip",
     "the trip was canceled by the family", "the trip was called off",
     "the cancellation of the trip was decided"),
    ("Before entering the archive,", "visitors must sign the register",
     "the register must be signed by visitors", "the register must be signed",
     "signing the register is required"),
    ("Using a borrowed telescope,", "Hana spotted the comet first",
     "the comet was spotted first by Hana", "the comet was seen first",
     "the first sighting of the comet was Hana's"),
    ("After tasting the sauce,", "the chef added more salt",
     "more salt was added by the chef", "more salt was needed",
     "the sauce was given more salt"),
    ("Upon hearing the alarm,", "the crew secured the hatches",
     "the hatches were secured by the crew", "the hatches were closed",
     "securing the hatches was done by the crew"),
    ("While walking the dog,", "Omar noticed the broken streetlight",
     "the broken streetlight was noticed by Omar", "the streetlight was found broken",
     "the broken streetlight came to Omar's attention"),
    ("After checking the tide tables,", "the captain delayed the crossing",
     "the crossing was delayed by the captain", "the crossing was postponed",
     "a delay of the crossing was decided"),
    ("Having mapped the caves,", "the divers published their survey",
     "the survey was published by the divers", "the survey was released",
     "the publication of the survey followed"),
    ("To protect the seedlings,", "the gardeners covered the beds",
     "the beds were covered by the gardeners", "the beds were covered",
     "covers were placed on the beds"),
    ("While tuning the organ,", "the technician found a cracked pipe",
     "a cracked pipe was found by the technician", "a cracked pipe was discovered",
     "there was a cracked pipe found"),
]


@family(fill_in=True, small_space=True)
def mod_passive_dangle(rng, difficulty):
    """Passive main clauses leave an opening modifier dangling; options are whole clauses."""
    opening, right, w_by, w_agentless, w_other = rng.choice(_PASSIVE_DANGLE)
    doer = right.split()[0] if not right.startswith("the ") else " ".join(right.split()[:2])
    correct = (right, f"Correct. '{doer}' is the one who {opening.strip(',').lower()}, and it sits right after the modifier.")
    ds = [(w_by, "The passive puts the wrong noun next to the modifier, so the phrase dangles."),
          (w_agentless, "With no doer named, the opening phrase has nothing it can logically describe."),
          (w_other, "This rewording still fails to place the doer of the opening action next to the phrase.")]
    text = f"{opening} ___."
    if difficulty != "easy":
        text = rng.choice(["The rest of the story is short. ", "Here is what happened next. ",
                           "The sequence was simple. "]) + text
    if difficulty == "hard":
        text = text + " " + rng.choice(["No one was surprised.", "The rest followed quickly.",
                                        "It was over in minutes."])
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="modifiers",
                 explanation=("Rewriting the main clause in the passive moves the doer away from the opening "
                              "phrase, which then dangles; keep the doer as the subject."),
                 tags=["conventions", "modifiers", "passive-dangling"], est=55)


_SQUINT = [
    ("Riding a bicycle", "quickly", "improves fitness", "the benefit comes fast",
     "Riding a bicycle improves fitness quickly.", "Riding a bicycle quickly improves fitness.",
     "Quickly riding a bicycle improves fitness.", "Riding quickly a bicycle improves fitness."),
    ("Students who review their notes", "often", "pass the exam", "the reviewing is frequent",
     "Students who often review their notes pass the exam.", "Students who review their notes often pass the exam.",
     "Students who review their notes pass often the exam.", "Often students who review their notes pass the exam."),
    # Time phrases at the END of "told X to rest on Friday" still attach to either verb,
    # so these items key the fronted version (the telling/saying/promising time).
    ("The coach told the players", "on Friday", "to rest", "the telling happened on Friday",
     "On Friday the coach told the players to rest.", "The coach told the players on Friday to rest.",
     "The coach told the players to rest on Friday.", "The coach told on Friday the players to rest."),
    # "Walking the trail slowly reveals..." is itself squinting: the adverb goes first.
    ("Walking the trail", "slowly", "reveals its beauty", "the walking is slow",
     "Slowly walking the trail reveals its beauty.", "Walking the trail slowly reveals its beauty.",
     "Walking the trail reveals its beauty slowly.", "Walking slowly the trail reveals its beauty."),
    ("The manager said", "on Monday", "the store would close", "the announcement was made on Monday",
     "On Monday the manager said the store would close.", "The manager said on Monday the store would close.",
     "The manager said the store would close on Monday.", "The manager said the store on Monday would close."),
    ("Teachers who grade essays", "carefully", "help their students", "the grading is careful",
     "Teachers who carefully grade essays help their students.", "Teachers who grade essays carefully help their students.",
     "Teachers who grade essays help carefully their students.", "Carefully teachers who grade essays help their students."),
    ("Nina promised", "after the concert", "to call", "the promise was made after the concert",
     "After the concert Nina promised to call.", "Nina promised after the concert to call.",
     "Nina promised to call after the concert.", "Nina promised to after the concert call."),
]


@family(fill_in=False, small_space=True)
def mod_squinting(rng, difficulty):
    """A squinting modifier; the intended meaning is stated and only one sentence conveys it."""
    base, mod, rest, intent, good, squint, other, bad = rng.choice(_SQUINT)
    correct = (good, f"Correct. '{mod}' sits where it can modify only the intended idea ({intent}).")
    ds = [(squint, f"Placed between two verbs, '{mod}' 'squints': it could modify either one."),
          (other, f"This placement makes '{mod}' modify the wrong part of the sentence."),
          (bad, "This word order is awkward or ungrammatical.")]
    prompt = (f"A writer wants to say that {intent}.\n\n"
              + rng.choice(["Which choice places the modifier so that the sentence has only that meaning?",
                            "Which version of the sentence expresses that meaning unambiguously?"]))
    return build(rng, prompt, correct, ds, subskill="modifiers",
                 explanation=("A modifier placed between two things it could describe is ambiguous; move "
                              "it next to the one word or phrase it should modify."),
                 tags=["conventions", "modifiers", "squinting"], est=55)


# =========================================================================== #
# v2.1 ADDITIONS — TRANSITIONS
# =========================================================================== #
_TRANS_ITEMS.extend([
    ("The clinic added evening hours in March.", "fewer patients now visit the emergency room.", "cause"),
    ("The tunnel shortens the drive by an hour.", "most trucks keep using the mountain road.", "contrast"),
    ("The robot's arm jammed in the first round.", "the team finished in the top ten.", "contrast"),
    ("The lighthouse was automated decades ago.", "its lens is cleaned by hand every spring.", "contrast"),
    ("The bakery's rye loaf sold out by noon.", "the owners doubled the batch the next day.", "cause"),
    ("The archive's letters were scanned last year.", "researchers in three countries have already cited them.", "cause"),
    ("The marsh lost half its area after 1990.", "bird counts have risen since the grasses were replanted.", "contrast"),
    ("The telescope's mirror was replaced in 2021.", "its resolution doubled.", "cause"),
    ("Many desert plants store water in their stems.", "the barrel cactus can hold a gallon.", "example"),
    ("The orchestra rehearsed the finale a dozen times.", "the performance ran long.", "contrast"),
    ("The choir auditioned new members in September.", "it added a second rehearsal night.", "sequence"),
    ("Kite festivals draw crowds in many coastal towns.", "the one in Harlan fills every hotel.", "example"),
    ("The ferry company added a third boat.", "weekend crossings carry twice as many bicycles.", "cause"),
    ("The mill employed half the town in the 1950s.", "it closed in 1983.", "contrast"),
    ("The new filter removes nearly all the sediment.", "the water tastes faintly of iron.", "contrast"),
    ("The glacier has retreated a mile since 1950.", "it has thinned by nearly two hundred feet.", "addition"),
])

# (paragraph 1, paragraph 2 without its opening transition, relation)
_TRANS_PARA = [
    ("For most of the twentieth century, the harbor town depended on a single cannery. The plant employed "
     "nearly half the adults in town, and its whistle set the rhythm of every day.",
     "the cannery closed in 2003, and the town had to reinvent itself. Today its warehouses hold cafés, "
     "a climbing gym, and a bicycle repair shop.", "contrast"),
    ("Desert tortoises spend most of the year underground. Their burrows stay cool through the hottest "
     "afternoons and hold warmth on winter nights.",
     "dozens of other species shelter in those burrows during the hottest months. Biologists call the tortoise an engineer "
     "of its ecosystem.", "cause"),
    ("The school garden began as a single raised bed behind the cafeteria. Each spring a new class added "
     "another bed, and by the fifth year the beds filled the whole courtyard.",
     "the garden now supplies the cafeteria with salad greens from April to October. A greenhouse is "
     "planned for next year.", "cause"),
    ("Early radio operators had to master Morse code. The code is slow by modern standards, and learning "
     "it took months of nightly practice.",
     "it can be sent with almost any equipment, even a flashlight. Amateur operators still practice it "
     "today for exactly that reason.", "contrast"),
    ("The clock tower's mechanism dates from 1884, and its gears are worn smooth with age. It must be "
     "wound by hand twice a week, a job that "
     "takes a volunteer up two hundred stairs.",
     "the old mechanism keeps time to within a few seconds a month. The volunteer who winds it has done so for "
     "thirty years.", "contrast"),
    ("Lichens grow on bare rock where little else survives. They release weak acids that slowly break the "
     "rock's surface into grains.",
     "they help create the first thin layer of soil on new ground. Mosses and grasses follow within a few "
     "decades.", "cause"),
    ("Vanilla comes from the pod of an orchid. Outside its native range, the orchid has no natural "
     "pollinator, and its flowers open for only a single day.",
     "farmers must pollinate each flower by hand during that one day. This is one reason real vanilla "
     "costs so much.", "cause"),
    ("The library's photograph archive was nearly lost in a flood. Volunteers dried each print by hand "
     "over a long winter.",
     "they scanned every image so that the collection could be viewed online. The digital archive now "
     "receives thousands of visits a month.", "sequence"),
    ("The new stadium was designed to use as little water as possible. Rain is collected from the roof and "
     "stored in tanks beneath the stands.",
     "the field is irrigated with recycled water from the concession stands. Water use has fallen by half "
     "since the stadium opened.", "addition"),
    ("Many migrating birds travel at night, navigating by the stars. Bright city lights can draw them off "
     "course and into windows.",
     "several cities now dim their skylines during peak migration. Early counts suggest far fewer "
     "collisions.", "cause"),
    ("Amara's grandmother kept bees behind the house and let Amara help with the harvest every August. "
     "By ten, Amara could lift a frame without gloves.",
     "she started a hive of her own at fourteen. She now sells honey at the Saturday market.", "sequence"),
    ("The city's oldest bridge was built for horse carts. Engineers reinforced it twice last century, "
     "adding steel beneath the original stone.",
     "heavy trucks are banned from crossing it. A second bridge now carries most freight.", "contrast"),
    ("Coral reefs cover less than one percent of the ocean floor. They are built slowly, over centuries, by "
     "animals smaller than a fingernail.",
     "reefs shelter roughly a quarter of all marine species. Fish, crabs, and sea turtles all depend on them "
     "for food or cover.", "contrast"),
    ("The village well ran dry for the first time in living memory. Two summers of poor rain had lowered the "
     "water table by several meters.",
     "the council voted to pipe water from a reservoir twenty kilometers away. Work on the line began the "
     "following spring.", "cause"),
    ("When the printing press reached the town in 1610, only the church and the court could afford its books. "
     "A single volume cost a craftsman a month's wages.",
     "paper mills multiplied and prices fell. By the end of the century, almanacs and song sheets were sold "
     "at every market.", "sequence"),
    ("The marsh at the edge of town was long seen as wasted land. Developers proposed draining it for a "
     "shopping center.",
     "a study showed that the marsh absorbs floodwater that would otherwise reach hundreds of homes. The "
     "council now protects it as a park.", "contrast"),
    ("The cafeteria began composting its food scraps in September. Students sort their trays into three "
     "labeled bins.",
     "the school sends about half as much trash to the landfill as it did last year. The compost goes to the "
     "garden behind the gym.", "cause"),
    ("The observatory's main telescope gathers light with a mirror eight meters wide. It can detect galaxies "
     "billions of light-years away.",
     "its instruments can measure the chemical makeup of the atmospheres of planets orbiting other stars. "
     "Few telescopes on the ground can do both.", "addition"),
    ("For years the bus line ended at the river. Riders bound for the hospital on the far bank had to walk "
     "across the bridge.",
     "the city extended the route to the hospital's front door. Ridership on the line rose by a third within "
     "months.", "sequence"),
    ("Glassblowers in the old quarter still shape each piece by hand. A single vase can take an afternoon.",
     "the workshop's prices are several times those of factory glass. Customers who visit rarely seem to "
     "mind.", "cause"),
]


@family(fill_in=True, small_space=True)
def trans_paragraph(rng, difficulty):
    """Transition opening a second paragraph."""
    p1, p2, rel = rng.choice(_TRANS_PARA)
    word = rng.choice(_TRANS_BANK[rel])
    used = {word.lower()}
    ds = _trans_distractors(rng, rel, difficulty, used, right=word)
    correct = (word, f"Correct. The second paragraph stands in {_TRANS_REL_NAMES[rel]} to the first.")
    text = f"{p1}\n\n___, {p2}"
    stem = rng.choice(["Which transition most logically begins the second paragraph?",
                       "Which choice completes the text with the most logical transition?"])
    # keep the stem as the final paragraph: the paragraph break inside the text is fine
    return build(rng, fill(text, stem), correct, ds, subskill="logical_transitions", qtype="multiple_choice",
                 explanation=(f"Compare the main idea of each paragraph: the second expresses "
                              f"{_TRANS_REL_NAMES[rel]} relative to the first."),
                 tags=["expression", "transitions", "paragraph"], est=70)


# (sentence 1, sentence 2 that simply continues with no logical connector)
_TRANS_DELETE = [
    ("The bakery sits on Harbor Street.", "A blue awning shades its front window."),
    ("The trail begins behind the ranger station.", "A wooden sign marks the first turn."),
    ("The museum's new wing holds the textile collection.", "A tapestry of woven silk hangs at the far end."),
    ("Nadia restores antique clocks in a small workshop.", "The workshop has a single window facing the river."),
    ("The orchestra toured three cities over spring break.", "Recordings of the concerts are posted online."),
    ("The coral nursery sits in a shallow lagoon.", "Divers check the frames twice a month."),
    ("The city archive holds thousands of letters from the 1890s.", "The letters are stored in acid-free boxes."),
    ("The kite festival takes place on the first Saturday in June.", "Prizes go to the largest kite and the most unusual design."),
    ("The robotics club meets after school on Tuesdays.", "Its next competition is in March."),
    ("The lighthouse was built in 1874.", "A keeper's cottage stands beside it."),
    ("The ferry crosses to the island four times a day.", "Tickets are sold at a booth on the pier."),
    ("The olive grove covers the hillside above the village.", "Its oldest trees were planted more than two centuries ago."),
]
_DELETE_TEXT = "DELETE it"


@family(fill_in=False, small_space=True)
def trans_delete(rng, difficulty):
    """Decide whether a bracketed transition should be kept, replaced, or deleted."""
    delete_case = rng.random() < 0.35      # "DELETE it" is offered every time; it should not be right half the time
    if delete_case:
        s1, s2 = rng.choice(_TRANS_DELETE)
        shown = rng.choice(["Therefore", "However", "Consequently"] if difficulty == "easy"
                           else ["Therefore", "However", "As a result", "Consequently", "Nevertheless"])
        # Only relations a plain continuation clearly lacks: an addition word
        # ("Moreover"), a sequence word ("Next") or an example marker ("For instance,
        # a tapestry hangs...") could arguably stay.
        others = [w for r in ("contrast", "cause") for w in _TRANS_BANK[r] if w != shown]
        correct = (_DELETE_TEXT, "Correct. The second sentence simply adds a detail; no cause, contrast, or "
                                 "example is being signaled, so any transition word is misleading.")
        ds = []
        for w in others:
            rel = [r for r in _TRANS_BANK if w in _TRANS_BANK[r]][0]
            ds.append((f"{w},", f"'{w}' signals {_TRANS_REL_NAMES[rel]}, a relationship the two sentences do not have."))
        ds = by_length(rng, _DELETE_TEXT, [], ds)
        expl = ("Transitions must signal a real relationship between ideas; when the second sentence merely "
                "continues the description, no transition is needed.")
    else:
        # Keep-a-transition items use contrasts only: dropping the connector
        # from a cause/addition/example pair still reads acceptably, which made
        # "DELETE it" defensible too.
        s1, s2, rel = rng.choice([t for t in _TRANS_ITEMS if t[2] == "contrast"])
        word = rng.choice(_TRANS_BANK[rel])
        shown = rng.choice([w for r in _TRANS_DISTRACTOR_RELS[rel] for w in _TRANS_BANK[r]])
        used = {word.lower(), shown.lower()}
        ds = _trans_distractors(rng, rel, difficulty, used, fmt=lambda w: f"{w},", n=2, right=word, beside=[_DELETE_TEXT])
        ds.append((_DELETE_TEXT, f"Deleting the transition hides the {_TRANS_REL_NAMES[rel]} between the sentences."))
        correct = (f"{word},", f"Correct. The second sentence expresses {_TRANS_REL_NAMES[rel]}, which '{word}' signals.")
        expl = (f"The second sentence stands in {_TRANS_REL_NAMES[rel]} to the first, so a transition that "
                "signals that relationship should be kept.")
    prompt = (f"{s1} [{shown},] {low(s2)}\n\nThe writer is considering the bracketed transition. "
              "Which choice is best?")
    return build(rng, prompt, correct, ds, subskill="logical_transitions", qtype="multiple_choice",
                 explanation=expl, tags=["expression", "transitions", "delete"], est=55)


_CONCESSION = [
    ("the trail is short", "it climbs nearly two thousand feet"),
    ("the museum is free", "few people in the neighborhood have visited it"),
    ("the recipe looks simple", "the sauce took three attempts to get right"),
    ("the novel received glowing reviews", "sales were disappointing"),
    ("the team lost its first six games", "it finished with a winning record"),
    ("the lighthouse was automated in 1987", "a keeper still lives on the island"),
    ("the glacier has retreated a mile", "it still fills the head of the valley"),
    ("the forecast called for clear skies", "a thunderstorm rolled in by noon"),
    ("the bakery doubled its staff", "the lines grew even longer"),
    ("the tunnel shortens the drive by an hour", "most trucks still use the mountain road"),
]


@family(fill_in=True)
def trans_concession(rng, difficulty):
    """Concession (although/even though) vs. contrast adverbs (however) and wrong logic."""
    a, b = rng.choice(_CONCESSION)
    hard = difficulty == "hard"
    adverb = "it cannot introduce a dependent clause joined with a comma."
    phrase = "must be followed by a noun phrase, not a full clause."
    if difficulty == "easy" or rng.random() < 0.5:
        word = rng.choice(["Although", "Even though", "Though", "While"])
        correct = (word, f"Correct. '{word}' concedes the first point and lets the main clause contrast with it.")
        ds = [("However", f"'However' is a conjunctive adverb; {adverb}")]
        pool = [("Because", "'Because' claims a cause-and-effect link that the ideas do not have."),
                ("In spite of", f"'In spite of' {phrase}"),
                ("But", "'But' joins two main clauses; at the start it leaves the sentence as two clauses held "
                        "together by a comma."),
                ("Yet", "'Yet' joins two main clauses; at the start it leaves the sentence as two clauses held "
                        "together by a comma.")]
        if hard:
            # every choice signals contrast; only the grammar separates them
            pool = [("Despite", f"'Despite' {phrase}"),
                    ("Nevertheless", f"'Nevertheless' is an adverb; {adverb}"),
                    ("Even so", f"'Even so' is an adverb phrase; {adverb}"),
                    ("In spite of", f"'In spite of' {phrase}"), pool[2], pool[3]]
        text = f"___ {a}, {b}."
        expl = "A concession clause begins with a subordinator such as 'although'; 'however' cannot do that job."
    else:
        # "still" would stand beside the "still" that some of the second clauses already have
        word = rng.choice(["however", "nevertheless", "even so"] + ([] if " still " in f" {b} " else ["still"]))
        correct = (word, f"Correct. After a semicolon, the adverb '{word}' signals the contrast between two "
                         "independent clauses.")
        ds = [("although", "'although' makes the second clause dependent, which cannot follow a semicolon.")]
        pool = [("therefore", "'therefore' signals a result, but the second idea contrasts with the first."),
                ("for example", "'for example' signals an illustration, not a contrast."),
                ("thus", "'thus' signals a result, but the second idea contrasts with the first."),
                ("in other words", "'in other words' signals a restatement, not a contrast.")]
        if hard:
            pool = [("despite", "'despite' needs a noun phrase after it; it cannot join two clauses."),
                    ("whereas", "'whereas' makes the second clause dependent, which cannot follow a semicolon."),
                    ("even though", "'even though' makes the second clause dependent, which cannot follow a semicolon."),
                    ("in spite of", "'in spite of' needs a noun phrase after it; it cannot join two clauses."),
                    ("but", "'but' joins two clauses by itself; it does not take a comma after it.")]
        text = f"{cap(a)}; ___, {b}."
        expl = ("Two independent clauses joined by a semicolon take a contrast adverb; a subordinator like "
                "'although' cannot follow a semicolon.")
    return build(rng, fill(text, rng.choice(_TRANS_STEMS)), correct, ds, pool=pool, subskill="logical_transitions",
                 qtype="multiple_choice", explanation=expl,
                 tags=["expression", "transitions", "concession"], est=50)


# (text before the blank, text after it, best transition, three that cannot fit, what the link is)
_TRANS_SIGNALS = {
    "Instead": "a replacement for the first idea", "Rather": "a replacement for the first idea",
    "Similarly": "a similar case", "Likewise": "a similar case",
    "In other words": "a restatement", "That is": "a restatement", "Put differently": "a restatement",
    "Meanwhile": "something happening at the same time",
    "Otherwise": "what happens if the first idea is not carried out",
    "To that end": "a step taken toward the goal just named",
    "Indeed": "a confirmation of the point just made", "In fact": "a correction of what was just said",
    "Alternatively": "a second option", "Granted": "a point conceded to the other side",
    "In short": "a summary", "Accordingly": "a result", "As a result": "a result",
    "Consequently": "a result", "Therefore": "a result",
    "For example": "an example", "For instance": "an example", "Specifically": "a specific case",
    "However": "a contrast", "Nevertheless": "a contrast",
}
_TRANS_NUANCED = [
    ("The café stopped printing paper menus.", "customers scan a code at the table to see the day's dishes.",
     "Instead", ["Similarly", "For example", "Nevertheless"]),
    ("Honeybees dance to tell hive mates where flowers are.",
     "some ants lay scent trails that lead nest mates to food.",
     "Similarly", ["Instead", "As a result", "In other words"]),
    ("The drug lowered blood pressure in only 3 of the 200 patients.", "it had almost no effect.",
     "In other words", ["However", "Similarly", "Instead"]),
    ("The orchestra tuned on stage.", "ushers led the last few guests to their seats.",
     "Meanwhile", ["Therefore", "In other words", "For instance"]),
    ("Seal the jar tightly before storing the sauce.", "air will reach the sauce and it will spoil within days.",
     "Otherwise", ["Likewise", "For example", "Meanwhile"]),
    ("The council wants fewer cars downtown.", "it has cut bus fares in half and added forty bike racks.",
     "To that end", ["Nevertheless", "Similarly", "In other words"]),
    ("The first reviewers found the novel slow.", "its opening chapter spends forty pages on a single dinner.",
     "Indeed", ["However", "Instead", "Otherwise"]),
    ("The team could ship the bridge sections by rail.", "it could float them down the river on barges.",
     "Alternatively", ["Consequently", "In other words", "Indeed"]),
    ("The study's critics have a point.", "the experiment used only twelve volunteers. Even so, its results "
     "were striking enough to justify a larger trial.", "Granted", ["Therefore", "Instead", "Similarly"]),
    ("The museum's attendance fell for five straight years, its roof leaked, and two curators resigned.",
     "the institution was in trouble.", "In short", ["Instead", "Meanwhile", "For example"]),
    ("A hummingbird's heart can beat more than a thousand times a minute.",
     "the bird must eat about every fifteen minutes to fuel its body.",
     "Accordingly", ["Likewise", "Instead", "In other words"]),
    ("The trail guide lists several hazards.",
     "it warns that the river crossing at mile four is impassable after heavy rain.",
     "Specifically", ["Instead", "Similarly", "Otherwise"]),
    ("The author never visited the islands she describes.",
     "she relied on sailors' letters and a single borrowed map.",
     "Instead", ["Likewise", "For example", "Meanwhile"]),
    ("Octopuses can open jars and solve simple mazes.",
     "crows have been seen bending wire into hooks to reach food.",
     "Likewise", ["Instead", "As a result", "In other words"]),
    ("The city's old water pipes lose a fifth of what they carry.",
     "one of every five gallons never reaches a faucet.", "That is", ["However", "Likewise", "Instead"]),
    ("Tickets must be claimed before noon on Friday.", "the seats will be released to the public.",
     "Otherwise", ["Similarly", "In other words", "For instance"]),
    ("The crew spent the morning repairing the mast.",
     "the cook was below deck salting the last of the fish.",
     "Meanwhile", ["As a result", "In other words", "For example"]),
    ("The committee did not reject the proposal.", "it asked the authors to return with a clearer budget.",
     "Rather", ["Likewise", "For example", "Meanwhile"]),
    ("The startup hopes to double its sales next year.",
     "it has hired six new sales representatives and opened an office in Denver.",
     "To that end", ["However", "Likewise", "In other words"]),
    ("The bridge is narrow, its surface is cracked, and it floods every spring.", "it needs to be replaced.",
     "In short", ["Meanwhile", "For instance", "Instead"]),
    ("Critics say the tax would burden small shops.",
     "shops with fewer than ten employees would pay nothing under the bill's current wording.",
     "In fact", ["Similarly", "Therefore", "For example"]),
    ("The garden's tomatoes ripened three weeks early this year.",
     "its peppers were ready for picking by mid-July rather than August.",
     "Likewise", ["Instead", "In other words", "Otherwise"]),
    ("The hikers could wait at the hut for the storm to pass.", "they could turn back and try again tomorrow.",
     "Alternatively", ["Consequently", "In other words", "For example"]),
    ("Only one seed in a thousand grows into a mature tree.", "almost every seed the tree drops is lost.",
     "Put differently", ["However", "Instead", "Likewise"]),
]


@family(fill_in=True)
def trans_nuanced(rng, difficulty):
    """Less common links (replacement, restatement, similarity, purpose, condition...)."""
    before, after, word, wrong = rng.choice(_TRANS_NUANCED)
    link = _TRANS_SIGNALS[word]
    correct = (word, f"Correct. The second idea is {link}, which '{word}' signals.")
    ds = [(w, f"'{w}' signals {_TRANS_SIGNALS[w]}, but the second idea is {link}.") for w in wrong]
    return build(rng, fill(f"{before} ___, {after}", rng.choice(_TRANS_STEMS[1:])), correct, ds,
                 subskill="logical_transitions", qtype="multiple_choice",
                 explanation=(f"Ask what the second idea does to the first. Here it is {link}, so only "
                              f"'{word}' fits."),
                 tags=["expression", "transitions", "nuanced"], est=60)


# =========================================================================== #
# FAMILY TABLE + LEGACY DISPATCHERS
# =========================================================================== #
FAMILIES = {
    "sentence_boundaries": {
        "easy": [bnd_join_whole, bnd_blank_junction, bnd_dependent, bnd_passage, bnd_conjunctive_adverb,
                 bnd_fragment_clause, bnd_mark_choice, bnd_end_mark],
        "medium": [bnd_join_whole, bnd_blank_junction, bnd_conjunctive_adverb, bnd_colon, bnd_passage, bnd_dependent,
                   bnd_fragment_clause, bnd_mark_choice, bnd_splice_repair, bnd_end_mark],
        "hard": [bnd_join_whole, bnd_blank_junction, bnd_conjunctive_adverb, bnd_colon, bnd_passage, bnd_dependent,
                 bnd_fragment_clause, bnd_mark_choice, bnd_splice_repair, bnd_end_mark],
    },
    "subject_verb_agreement": {
        "easy": [sva_of_phrase, sva_compound, sva_indefinite, sva_inverted, sva_passage, sva_collective,
                 sva_gerund, sva_quantity],
        "medium": [sva_of_phrase, sva_compound, sva_indefinite, sva_inverted, sva_relative, sva_collective, sva_passage,
                   sva_quantity, sva_gerund, sva_either_or],
        "hard": [sva_of_phrase, sva_compound, sva_indefinite, sva_inverted, sva_relative, sva_collective, sva_passage,
                 sva_clause_options, sva_either_or, sva_quantity, sva_gerund],
    },
    # Hyphens in compound adjectives and the comma inside a closing quotation mark were here until
    # v3.21. No list of the SAT suite or of the ACT names them, and no question of eight official
    # practice tests asks them (docs/fact-checks/v321-satrw.md).
    "punctuation": {
        "easy": [punct_possessive, punct_its, punct_series, punct_no_comma, punct_nonrestrictive,
                 punct_two_nouns, punct_title_name, punct_semicolon_list],
        "medium": [punct_possessive, punct_its, punct_nonrestrictive, punct_series, punct_passage, punct_paired,
                   punct_two_nouns, punct_title_name, punct_semicolon_list, punct_dash_paren, punct_no_comma],
        "hard": [punct_possessive, punct_its, punct_nonrestrictive, punct_paired, punct_passage, punct_no_comma, punct_series,
                 punct_two_nouns, punct_title_name, punct_semicolon_list, punct_dash_paren],
    },
    "pronouns": {
        "easy": [pron_compound, pron_who_whom, pron_reflexive, pron_preposition, pron_passage,
                 pron_shift, pron_reflexive_compound],
        "medium": [pron_compound, pron_who_whom, pron_preposition, pron_reflexive, pron_passage,
                   pron_shift, pron_vague, pron_reflexive_compound],
        "hard": [pron_compound, pron_who_whom, pron_preposition, pron_reflexive, pron_passage, pron_clause_options,
                 pron_shift, pron_vague, pron_reflexive_compound],
    },
    "modifiers": {
        "easy": [mod_whole_sentence, mod_blank_subject, mod_opening_phrase, mod_passage,
                 mod_only, mod_passive_dangle],
        "medium": [mod_whole_sentence, mod_blank_subject, mod_misplaced, mod_passage,
                   mod_only, mod_passive_dangle, mod_squinting],
        "hard": [mod_whole_sentence, mod_blank_subject, mod_misplaced, mod_passage,
                 mod_only, mod_passive_dangle, mod_squinting],
    },
    # Easy: two or three sentences and a plain link. Medium: a longer passage, a semicolon
    # join, or a transition that should be cut. Hard: less common links and
    # choices that differ only in grammar.
    "transitions": {
        "easy": [trans_blank, trans_opener, trans_sentence_options, trans_sequence, trans_concession,
                 trans_passage],
        "medium": [trans_passage, trans_opener, trans_paragraph, trans_sequence, trans_delete,
                   trans_concession],
        "hard": [trans_nuanced, trans_paragraph, trans_concession, trans_delete, trans_sequence,
                 trans_nuanced],
    },
}


def gen_boundaries(rng: random.Random, difficulty: str = "medium"):
    return dispatch(FAMILIES["sentence_boundaries"], rng, difficulty)


def gen_sva(rng: random.Random, difficulty: str = "medium"):
    return dispatch(FAMILIES["subject_verb_agreement"], rng, difficulty)


def gen_punctuation(rng: random.Random, difficulty: str = "medium"):
    return dispatch(FAMILIES["punctuation"], rng, difficulty)


def gen_pronouns(rng: random.Random, difficulty: str = "medium"):
    return dispatch(FAMILIES["pronouns"], rng, difficulty)


def gen_modifiers(rng: random.Random, difficulty: str = "medium"):
    return dispatch(FAMILIES["modifiers"], rng, difficulty)


def gen_transition(rng: random.Random, difficulty: str = "medium"):
    return dispatch(FAMILIES["transitions"], rng, difficulty)


def pool_transitions(rng: random.Random):
    items = []
    for s1, s2, rel in _TRANS_ITEMS:
        correct_word = rng.choice(_TRANS_BANK[rel])
        distractors = _trans_distractors(rng, rel, "medium", {correct_word.lower()})
        correct = (correct_word, f"Correct. The relationship is {_TRANS_REL_NAMES[rel]}.")
        options, ci, rats = shuffle_with_correct(rng, correct, distractors)
        prompt = (f"{s1} ___, {s2}\n\nWhich transition best fits the relationship "
                  "between the two ideas?")
        items.append(mc(prompt, options, ci, rats, subskill="logical_transitions",
                        qtype="multiple_choice",
                        explanation=(f"The second sentence expresses {_TRANS_REL_NAMES[rel]} "
                                     f"relative to the first, so a {rel}-signaling "
                                     f"transition is needed."),
                        tags=["expression", "transitions"], est=50))
    return items


# --------------------------------------------------------------------------- #
# Authored pool: concision (the items are in rw_concision.py)
# --------------------------------------------------------------------------- #
def pool_concision(rng: random.Random):
    """48 items in tier order (the plan draws 16 per tier). Each shows a wordy
    original and asks for the revision that is concise and still complete: the
    shortest choice may drop a fact, and on hard items the padding is a subtle
    repeated idea ("collaborate together")."""
    from . import rw_concision
    items = []
    for tier, choices, est in ((rw_concision.EASY, rw_concision.easy_choices, 45),
                               (rw_concision.MEDIUM, rw_concision.choices, 60),
                               (rw_concision.HARD, rw_concision.choices, 60)):
        for item in tier:
            best, wrong = choices(item)
            options, ci, rats = shuffle_with_correct(
                rng, (best, "Correct. Every repeated idea is gone and every fact is still there."), wrong)
            items.append(mc(rw_concision.PROMPT.format(original=item[0]), options, ci, rats,
                            subskill="eliminate_redundancy", qtype="multiple_choice",
                            explanation=("Cut words that repeat an idea already stated, but keep every fact "
                                         "the original gives: the best revision is the shortest one that "
                                         "is still complete."),
                            tags=["expression", "concision", "revision"], est=est))
    return items


# --------------------------------------------------------------------------- #
# Authored pool: rhetorical synthesis
# --------------------------------------------------------------------------- #
# (topic, notes[list], goal, correct_sentence, distractors[list])
# Each distractor is a full sentence of length comparable to the key, but it
# fails the stated goal (wrong emphasis, mere listing, or an off-goal point).
_SYNTHESIS = [
    ("a hummingbird study",
     ["Hummingbirds beat their wings up to 80 times per second.",
      "They have the fastest metabolism of any bird.",
      "A researcher recorded their heart rates in the wild."],
     "emphasize the birds' extreme physiology",
     "With wings beating up to 80 times per second and the fastest metabolism of any bird, hummingbirds push avian physiology to its limits.",
     ["A researcher who recorded hummingbirds' heart rates in the wild found that they have the fastest metabolism of any bird.",
      "Although hummingbirds beat their wings quickly, the study focused mainly on how a researcher recorded their heart rates outdoors.",
      "Hummingbirds, which a researcher studied in the wild, are among the many bird species that beat their wings to stay aloft."]),
    ("a coastal restoration project",
     ["The marsh lost 40% of its area since 1990.",
      "Volunteers replanted native grasses in 2023.",
      "Bird sightings rose the following spring."],
     "present the project's result",
     "After volunteers replanted native grasses, bird sightings in the marsh rose the following spring.",
     ["Having lost 40% of its area since 1990, the marsh had clearly declined long before volunteers ever arrived to help.",
      "In 2023, a group of dedicated volunteers who care deeply about the coast decided to replant native grasses in the marsh.",
      "The marsh, which had lost much of its area since 1990, is the kind of place where native grasses can be replanted."]),
    ("a telescope upgrade",
     ["The old mirror was 2 meters wide.",
      "The new mirror is 4 meters wide.",
      "The upgrade doubled the telescope's resolution."],
     "highlight the improvement",
     "By replacing the 2-meter mirror with a 4-meter one, the upgrade doubled the telescope's resolution.",
     ["The telescope, once fitted with a 2-meter mirror, was changed at some point so that it now carries a wider mirror instead.",
      "The old 2-meter mirror was fairly small, which is one of several reasons astronomers decided the telescope was due for work.",
      "Astronomers rely on large telescopes like this one to gather light and study faint, distant objects across the night sky."]),
    ("a community garden",
     ["The garden has 30 plots.",
      "Residents grow vegetables and herbs.",
      "Surplus produce is donated to a food bank."],
     "explain how the garden benefits others",
     "Beyond its 30 plots of vegetables and herbs, the garden donates surplus produce to a local food bank.",
     ["Across its 30 plots, the residents of the neighborhood grow a wide variety of fresh vegetables and fragrant herbs.",
      "The garden is divided into 30 separate plots, each tended by a different resident who grows their own produce.",
      "A food bank, which gathers and distributes donated food, is one of many organizations that serve people in need."]),
    ("an ancient road discovery",
     ["Archaeologists found a stone road buried under a field.",
      "The road is about 2,000 years old.",
      "It connected two former market towns."],
     "introduce the discovery to readers",
     "Archaeologists have uncovered a 2,000-year-old stone road, buried beneath a field, that once linked two market towns.",
     ["The road that the archaeologists studied, now roughly 2,000 years old, must have seemed quite modern when it was first built.",
      "Long ago, the stone road connected two market towns whose traders likely carried goods back and forth along its surface.",
      "Archaeologists, the scientists who study the human past, often spend years carefully excavating sites buried under fields."]),
    ("a recycling program",
     ["The town added curbside glass pickup.",
      "Glass recycling rose 60% in one year.",
      "Landfill waste dropped noticeably."],
     "emphasize the program's impact",
     "After the town added curbside glass pickup, glass recycling jumped 60% and landfill waste dropped noticeably.",
     ["The town decided to add curbside glass pickup so that residents would no longer need to haul their bottles to a center.",
      "Glass recycling in the town rose by 60% over a single year, a figure that the program's organizers found encouraging.",
      "Recycling, the process of collecting used materials so they can be remade, is practiced by many towns in different ways."]),
    ("a language preservation effort",
     ["Only 200 fluent speakers of the language remain.",
      "A school began teaching it to children in 2020.",
      "Enrollment has grown each year since."],
     "convey both the threat and the response",
     "With only 200 fluent speakers left, a school began teaching the language to children in 2020, and enrollment has grown every year since.",
     ["In 2020 a local school began teaching the language to children, and the number of students enrolling in those classes has grown each year since.",
      "With only about 200 fluent speakers still living, the language is in real danger of disappearing within a generation.",
      "A language, which is a shared system that lets a community communicate, can fade once its fluent speakers grow few."]),
    ("a solar farm",
     ["The farm covers 50 acres.",
      "It powers about 9,000 homes.",
      "It replaced a closed coal plant."],
     "stress the shift from fossil fuels",
     "Built on the site of a closed coal plant, the 50-acre solar farm now powers about 9,000 homes.",
     ["Stretching across 50 acres, the solar farm is large enough to supply electricity to roughly 9,000 nearby homes.",
      "The solar farm, which now occupies 50 acres of open land, delivers enough power for about 9,000 households in the area.",
      "Solar farms such as this one generate electricity by capturing sunlight with rows of panels spread across the ground."]),
    ("a bicycle-sharing launch",
     ["The city placed 500 bikes at 60 stations.",
      "Riders took 12,000 trips in the first week.",
      "Most trips replaced short car rides."],
     "show that the program changed how people travel",
     "In its first week, the 500-bike program logged 12,000 trips, most of them replacing short car rides.",
     ["To launch the program, the city carefully placed a fleet of 500 bicycles at 60 docking stations across the downtown area.",
      "In just its first week of operation, the new bike-sharing program recorded an impressive total of 12,000 separate trips.",
      "Bicycles, a common and affordable form of city transportation, are used by commuters and visitors alike in many places."]),
    ("a coral nursery",
     ["Divers grow coral fragments on underwater frames.",
      "Fragments are replanted on damaged reefs.",
      "Survival rates exceed 70%."],
     "explain the method and its success",
     "Divers grow coral fragments on underwater frames and replant them on damaged reefs, where more than 70% survive.",
     ["More than 70% of the transplanted coral fragments survive, a rate the nursery's divers consider a genuine success.",
      "Working below the surface, divers carefully grow small coral fragments on specially built underwater frames.",
      "Coral reefs, which shelter a quarter of all marine species, are among the most important ecosystems in the ocean."]),
    ("a library renovation",
     ["The library added a quiet study wing.",
      "Weekly visits rose by a third.",
      "Evening hours were extended."],
     "report the effect of the changes",
     "After the library added a quiet study wing and extended evening hours, weekly visits rose by a third.",
     ["As part of the renovation, the library added a brand-new quiet study wing and kept its doors open later into the evening.",
      "Weekly visits to the library rose by a full third, a jump the staff were pleased to see after months of construction.",
      "A public library, which lends books and other materials at no charge, serves readers of every age in its community."]),
    ("a wetland bird census",
     ["Counters logged 84 species in spring.",
      "That is up from 61 a decade ago.",
      "Restored marshland likely drove the gain."],
     "highlight the increase over time",
     "Spring counts have climbed from 61 species a decade ago to 84 today, a gain likely driven by restored marshland.",
     ["This spring, the volunteer counters carefully logged a total of 84 different bird species across the wetland.",
      "The gain in the number of species is most likely the result of the marshland that was restored in recent years.",
      "A census, which is a careful count of a population, is repeated regularly so that changes can be tracked over time."]),
    ("a 3D-printed housing project",
     ["A printer builds each wall in under 24 hours.",
      "Material costs are roughly half those of brick.",
      "The first ten homes were occupied this year."],
     "emphasize speed and cost",
     "Printing each wall in under a day and at roughly half the material cost of brick, the project delivered its first ten homes this year.",
     ["The very first ten homes built by the project were finished and occupied by families earlier this year.",
      "Using a large printer mounted on rails, crews are able to build each individual wall of a house in well under twenty-four hours of work.",
      "3D printing, which forms objects by adding material layer upon layer, is now being applied to houses as well."]),
]


def pool_synthesis(rng: random.Random):
    items = []
    # Order easy -> hard by prose density so the tiers (drawn in order) ramp.
    ordered = sorted(
        _SYNTHESIS,
        key=lambda it: len(it[3]) + sum(len(n) for n in it[1]),
    )
    for topic, notes, goal, correct_s, wrongs in ordered:
        note_block = "\n".join(f"• {n}" for n in notes)
        correct = (correct_s, f"Correct. This sentence uses the notes to {goal}.")
        distractors = [(w, f"This is accurate but does not {goal} as the prompt asks.")
                       for w in wrongs]
        options, ci, rats = shuffle_with_correct(rng, correct, distractors)
        prompt = (f"While researching {topic}, a student took the following notes:\n"
                  f"{note_block}\n\n"
                  f"The student wants to {goal}. Which choice most effectively uses "
                  "the relevant information to accomplish this goal?")
        items.append(mc(prompt, options, ci, rats, subskill="synthesize_notes",
                        qtype="multiple_choice",
                        explanation=(f"The goal is to {goal}; only the correct choice "
                                     "selects and combines the notes to do that."),
                        tags=["expression", "synthesis"], est=70))
    return items


# Extend the authored pools with additional original items (kept in a separate
# module so it can be generated/expanded independently).
from .pools_extra import TRANS2, SYNTH2  # noqa: E402
_TRANS_ITEMS.extend(TRANS2)
_SYNTHESIS.extend(SYNTH2)
