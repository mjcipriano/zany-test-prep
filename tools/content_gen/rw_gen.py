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


# Names a reader might not read as "she" or "he": left out where the pronoun has to match.
_UNISEX = {"Sora", "Wren", "Yuki"}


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
# Predicates are written once, in the base form: (verb, rest of the sentence, times that make
# sense). The times are letters: p no time named, n "These days", t "Last summer" (was doing),
# s "since 2019" (has done). Every subject has predicates of its own, so that any draw is a
# sentence somebody might write: no orchestra "deserves a long vacation since 2019", and no
# list "in most years has puzzled the staff since last spring".
_IRREGULAR = {  # base form: (past, participle)
    "speak": ("spoke", "spoken"), "draw": ("drew", "drawn"), "grow": ("grew", "grown"), "hang": ("hung", "hung"),
    "come": ("came", "come"), "hold": ("held", "held"), "rise": ("rose", "risen"), "keep": ("kept", "kept"),
    "cost": ("cost", "cost"), "teach": ("taught", "taught"), "meet": ("met", "met"), "write": ("wrote", "written"),
    "wake": ("woke", "woken"), "lead": ("led", "led"), "give": ("gave", "given"), "take": ("took", "taken"),
    "make": ("made", "made"), "run": ("ran", "run"), "sit": ("sat", "sat"), "stand": ("stood", "stood"),
    "lie": ("lay", "lain"), "begin": ("began", "begun"), "fall": ("fell", "fallen"), "bring": ("brought", "brought"),
    "oversee": ("oversaw", "overseen"), "bear": ("bore", "borne"), "sell": ("sold", "sold"), 
    "eat": ("ate", "eaten"), "send": ("sent", "sent"), "deal": ("dealt", "dealt"), "fly": ("flew", "flown"),
    "know": ("knew", "known"),
}
_DOUBLED = {"run", "sit", "begin", "sag", "span", "prefer"}
_PP = dict(_IRREGULAR.values())


def _forms(base):
    """(singular, plural, past, -ing) of a verb."""
    soft_y = base.endswith("y") and base[-2] not in "aeiou"
    sing = base[:-1] + "ies" if soft_y else base + ("es" if base.endswith(("s", "sh", "ch", "x", "o")) else "s")
    stem = base + base[-1] if base in _DOUBLED else base
    past = _IRREGULAR[base][0] if base in _IRREGULAR else \
        base[:-1] + "ied" if soft_y else base + "d" if base.endswith("e") else stem + "ed"
    ing = base[:-2] + "ying" if base.endswith("ie") else \
        base[:-1] + "ing" if base.endswith("e") and not base.endswith("ee") else stem + "ing"
    return sing, base, past, ing


_KINDS = {"p": "plain", "n": "now", "t": "then", "s": "since"}


def _kinds(letters):
    return tuple(_KINDS[x] for x in letters)


_BE = ("is", "are", "was", "being")
_OUT_OF_TOWN = ("attract", "visitors from other towns", "pnts")
_REPAIR = ("need", "repair", "ps")


# (subject phrase, is_plural, person or thing, predicates) — the noun nearest the blank is the
# opposite number from the head noun, which is the whole point of the trap.
_SVA_OF = [
    ("The collection of rare coins", False, "t", [_OUT_OF_TOWN, ("draw", "praise from experts", "pnts"), ("belong", "to the county", "ps")]),
    ("The list of approved vendors", False, "t", [("grow", "longer every month", "pns"), ("confuse", "new employees", "pnts")]),
    ("The box of old photographs", False, "t", [("gather", "dust in the storeroom", "pnts"), ("belong", "to the museum", "ps")]),
    ("The team of researchers", False, "p", [("work", "with three local schools", "pnts"), ("train", "new volunteers", "pnts"), ("share", "an office near the harbor", "pnts")]),
    ("The set of instructions", False, "t", [("confuse", "new employees", "pnts"), ("hang", "beside the machine", "pnts")]),
    ("A bouquet of fresh flowers", False, "t", [("brighten", "the front desk", "pnt"), ("stand", "by the cash register", "pnt")]),
    ("The leader of the expeditions", False, "p", [("write", "a weekly column", "pnts"), ("speak", "at local schools", "pnts"), ("train", "new guides", "pnts")]),
    ("The sound of the church bells", False, "t", [("carry", "across the valley", "pn"), ("wake", "the whole street", "pnts")]),
    ("The captain of the rowers", False, "p", [("train", "new members", "pnts"), ("arrive", "before sunrise", "pns"), ("work", "at the boathouse", "pnts")]),
    ("The author of the essays", False, "p", [("write", "a weekly column", "pnts"), ("receive", "letters from readers", "pnts"), ("teach", "at the college", "pnts")]),
    ("The results of the experiment", True, "t", [("puzzle", "the researchers", "pnts"), ("support", "the original theory", "p")]),
    ("The shelves near the entrance", True, "t", [("hold", "books in eleven languages", "ps"), ("sag", "in the middle", "pnt"), _REPAIR]),
    ("The players on the team", True, "p", [("practice", "in the old gym", "pnts"), ("travel", "by bus", "pnts"), ("live", "in three different towns", "p")]),
    ("The paintings in the gallery", True, "t", [_OUT_OF_TOWN, ("draw", "praise from critics", "pnts"), ("belong", "to the county", "ps")]),
    ("The windows of the old house", True, "t", [("rattle", "in the wind", "pnts"), _REPAIR]),
    ("The ingredients in the sauce", True, "t", [("come", "from local farms", "ps"), ("cost", "more every year", "pn")]),
    ("The editors of the magazine", True, "p", [("meet", "above the bakery", "pnts"), ("work", "from home", "pnts"), ("answer", "letters from readers", "pnts")]),
    ("The trails through the forest", True, "t", [("attract", "runners from the city", "pnts"), ("lead", "to a small lake", "p"), _REPAIR]),
    ("The nurses on the night shift", True, "p", [("share", "an office near the elevator", "pnts"), ("train", "new volunteers", "pnts"), ("eat", "dinner at midnight", "pns")]),
    ("The founders of the company", True, "p", [("share", "an office near the harbor", "pnts"), ("speak", "at local schools", "pnts"), ("answer", "calls from customers", "pnts")]),
    ("The price of the tickets", False, "t", [("rise", "faster than wages", "pnt"), ("keep", "many families away", "pnts")]),
    ("The flavor of the peppers", False, "t", [("change", "from year to year", "pn"), ("draw", "praise from local cooks", "pnts")]),
    ("The history of the islands", False, "t", [("fill", "three thick volumes", "p"), ("attract", "scholars from abroad", "pnts")]),
    ("The manager of the stores", False, "p", [("train", "new cashiers", "pnts"), ("meet", "with suppliers on Fridays", "pnts")]),
    ("The spokesperson for the unions", False, "p", [("answer", "questions from reporters", "pnts"), ("write", "a weekly column", "pnts")]),
    ("The owner of the gliders", False, "p", [("give", "lessons on weekends", "pnts"), ("live", "beside the airfield", "pnts")]),
    ("The keys to the cabinet", True, "t", [("hang", "behind the desk", "pnts"), ("belong", "to the night guard", "ps")]),
    ("The branches of the old oak", True, "t", [("shade", "the whole yard", "pnts"), ("scrape", "the roof", "pnts")]),
    ("The members of the council", True, "p", [("meet", "in the town hall", "pnts"), ("answer", "letters from residents", "pnts")]),
    ("The guards at the gate", True, "p", [("share", "a small office", "pnts"), ("check", "every bag", "pnts")]),
    ("The photographs in the album", True, "t", [("show", "the town before the flood", "p"), ("puzzle", "the archivists", "pnts")]),
    ("The ferries across the bay", True, "t", [("carry", "trucks and bicycles", "pnts"), ("attract", "visitors from the city", "pnts")]),
]
# Asides that fit any subject, any verb and any time.
_ASIDES_MED = ["according to the report", "by most accounts", "it turns out", "as the newsletter points out",
               "as it happens", "as the town's website notes"]
_ASIDES_HARD = [
    "as a short article in the newspaper explained",
    "as the reporter learned on her first visit",
    "according to two longtime residents of the town",
    "contrary to what several visitors had heard",
    "according to a story in the local papers",
]
_ASIDES_PEOPLE = {              # an addition that does not change the number of the subject
    False: ["together with two assistants from the main office", "along with several friends from the coast"],
    True: ["together with a colleague from the coast", "along with one assistant from the main office"],
}


# A time cue fixes the tense, so that two of the wrong verbs can have the right number: with
# every wrong verb of the other number, the right one could be found as the odd one out.
_SVA_CUES = {"now": ["These days", "Nowadays"], "then": ["In 1995", "Last summer", "A decade ago"],
             "since": ["since 2019", "since last spring", "since the new year"]}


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
    kind = rng.choices(kinds, weights=[2 if k == "plain" else 3 for k in kinds])[0]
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
    subj, plural, sort, preds = rng.choice(_SVA_OF)
    base, tail, times = rng.choice(preds)
    asides = _ASIDES_HARD + (_ASIDES_PEOPLE[plural] if sort == "p" else [])
    mid = {"easy": "", "medium": f", {rng.choice(_ASIDES_MED)},", "hard": f", {rng.choice(asides)},"}[difficulty]
    text, correct, ds, pool, when = _agree(rng, f"{subj}{mid} ___ {tail}.", plural, _forms(base), kinds=_kinds(times))
    head = subj.split(" of ")[0] if " of " in subj else " ".join(subj.split()[:2])
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=(f"The verb agrees with the head of the subject ('{head}'), "
                              f"not with the noun closest to it, so '{correct[0]}' is correct.{when}"),
                 tags=["conventions", "agreement"])


# Two subjects and what either of them, or both, could do: "or", "neither ... nor", "and" and
# "as well as" must all make sense.
_SVA_PAIRS = [
    ("the director", "the actors", [("speak", "to the audience after the show", "pns"), ("give", "interviews to the local radio station", "pnts")]),
    ("the coach", "the players", [("lead", "the warm-up", "pns"), ("lock", "up the gym after practice", "pns"), ("raise", "money for new uniforms", "pnts")]),
    ("the chef", "the servers", [("explain", "the menu to new customers", "pns"), ("park", "behind the restaurant", "pnts")]),
    ("the editor", "the reporters", [("check", "the facts in every story", "pns"), ("answer", "letters from readers", "pnts")]),
    ("the mayor", "the council members", [("visit", "the schools every fall", "pn"), ("lead", "tours of the town hall", "pnts")]),
    ("the guide", "the hikers", [("carry", "the first-aid kit", "pns"), ("keep", "a record of the weather", "pnts")]),
    ("the bridge", "the tunnels", [_REPAIR, ("slow", "the morning traffic", "pnts")]),
    ("the mural", "the sculptures", [_OUT_OF_TOWN, ("draw", "praise from critics", "pnts")]),
    ("the engine", "the brakes", [_REPAIR, ("make", "a grinding noise", "pnts")]),
    ("the lobby", "the hallways", [("flood", "after heavy rain", "pns"), ("need", "new lighting", "ps")]),
    ("the recipe", "the photographs", [("draw", "praise from readers", "pnts"), ("appear", "on the back cover", "ps")]),
    ("the budget", "the schedules", [("change", "from month to month", "pns"), ("confuse", "new employees", "pnts")]),
]


def _sva_pair(rng):
    """(singular subject, plural subject, a predicate) for a pair of people or of things."""
    a, b, preds = rng.choice(_SVA_PAIRS)
    return a, b, rng.choice(preds)


@family(fill_in=True)
def sva_compound(rng, difficulty):
    """Compound subjects: and (plural), or/nor (nearer noun), as well as (first)."""
    a, b, (base, tail, times) = _sva_pair(rng)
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
    text, correct, ds, pool, when = _agree(rng, f"{subj} ___ {tail}.", plural, _forms(base), kinds=_kinds(times))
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


# Whatever "each of the", "both of the", "few of the" or "not one of the" can say of them.
_SVA_GROUPS = [
    ("office workers", [("take", "the early train", "pnts"), ("eat", "lunch in the courtyard", "pnts")]),
    ("visiting scholars", [("stay", "in the old dormitory", "pnts"), ("speak", "at local schools", "pnts")]),
    ("student volunteers", [("help", "at the food bank", "pnts"), ("tutor", "younger children", "pnts")]),
    ("festival musicians", [("practice", "in the old gym", "pnts"), ("play", "more than one instrument", "p")]),
    ("junior architects", [("work", "on the library plans", "pnts"), ("share", "a studio near the harbor", "pnts")]),
    ("exchange students", [("stay", "with local families", "pnts"), ("study", "in the evening", "pnts")]),
    ("proposals", [("come", "from outside the city", "p"), ("deal", "with traffic", "p")]),
    ("old manuscripts", [("attract", "scholars from abroad", "pnts"), ("puzzle", "the archivists", "pnts"), ("belong", "to the county", "ps")]),
    ("wooden bridges", [("carry", "heavy trucks", "pnts"), _REPAIR]),
    ("solar panels", [("face", "south", "p"), _REPAIR]),
    ("sample jars", [("arrive", "by overnight mail", "pns"), ("sit", "in the cold room", "pnts")]),
    ("harbor lamps", [("flicker", "in high winds", "pns"), _REPAIR]),
    ("weather stations", [("send", "data to the university", "pnts"), ("run", "on solar power", "pnts")]),
]
_SVA_EVERYONE = [
    ("on the night shift", [("eat", "dinner at midnight", "pns"), ("take", "the first bus home", "pns")]),
    ("in the brass section", [("practice", "in the old gym", "pnts"), ("arrive", "an hour early", "pns")]),
    ("at the front desk", [("speak", "at least two languages", "p"), ("answer", "calls from tenants", "pnts")]),
    ("from the harbor office", [("eat", "lunch on the pier", "pnts"), ("know", "the tide tables by heart", "p")]),
]
_SVA_NUMBER_OF = (["office workers", "visiting scholars", "student volunteers", "exchange students", "weather stations", "proposals"],
                  [("rise", "every year", "pn"), ("grow", "from month to month", "pnts"), ("surprise", "the organizers", "pnts"),
                   ("keep", "the staff busy", "pnts")])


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
    if quant == "The number of":
        group, preds = rng.choice(_SVA_NUMBER_OF[0]), _SVA_NUMBER_OF[1]
    else:
        group, preds = rng.choice(_SVA_EVERYONE if quant == "Everyone" else _SVA_GROUPS)
    base, tail, times = rng.choice(preds)
    text, correct, ds, pool, when = _agree(rng, f"{quant} {group} ___ {tail}.", plural, _forms(base), kinds=_kinds(times))
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=f"Here {_SVA_INDEF_RULE[quant]}, so '{correct[0]}' is correct.{when}",
                 tags=["conventions", "agreement", "indefinite-pronoun"])


# After "There": (noun phrase (after the verb), plural, times that make sense)
_SVA_THERE = [
    ("several reasons for the delay", True, "p"), ("a simple reason for the delay", False, "p"),
    ("several errors in the first draft", True, "p"), ("a serious error in the first draft", False, "p"),
    ("two entrances to the garden", True, "pnt"), ("only one entrance to the garden", False, "pnt"),
    ("a long line outside the bakery", False, "pnt"), ("no shortage of volunteers", False, "pnt"),
    ("two trails to the summit", True, "pnt"), ("three candidates for the position", True, "pn"),
    ("a map of the old quarry in the lobby", False, "pnt"), ("two photographs from the expedition on the wall", True, "pnt"),
    ("one key to the storeroom", False, "pnt"), ("three bakeries on Elm Street", True, "pnt"),
    ("a single bridge across the river", False, "pnt"), ("eight students in the evening class", True, "pnt"),
]
# (opening, noun phrase, plural, a verb of place or None, a clause that sets the scene in the past)
_SVA_INV = [
    ("Across the valley", "the ruins of a stone mill", True, "lie", "When the surveyors arrived in 1995"),
    ("Across the valley", "a single stone mill", False, "stand", "When the surveyors arrived in 1995"),
    ("Inside the envelope", "two faded tickets", True, None, "When the clerk opened the desk last May"),
    ("Inside the envelope", "a single faded ticket", False, None, "When the clerk opened the desk last May"),
    ("Next to the fountain", "the statues of the founders", True, "stand", "When the square reopened last May"),
    ("Next to the fountain", "a statue of the founder", False, "stand", "When the square reopened last May"),
    ("Among the exhibits", "a rare map of the harbor", False, None, "When the museum opened its doors in 1995"),
    ("Among the exhibits", "three maps of the harbor", True, None, "When the museum opened its doors in 1995"),
    ("Beneath the floorboards", "a bundle of letters", False, "lie", "When the carpenters began work last May"),
    ("Beneath the floorboards", "dozens of letters", True, "lie", "When the carpenters began work last May"),
    ("At the end of the hallway", "the offices of the two deans", True, None, "When the college moved here in 1995"),
    ("At the end of the hallway", "the office of the dean", False, None, "When the college moved here in 1995"),
    ("Above the fireplace", "the portraits of two sea captains", True, "hang", "When the inn changed hands in 1995"),
    ("Above the fireplace", "a portrait of the first owner", False, "hang", "When the inn changed hands in 1995"),
    ("Along the harbor wall", "the nets of the morning crew", True, "hang", "When the reporters arrived last May"),
    ("On the shelf by the window", "a row of glass jars", False, "sit", "When the shop closed in 1995"),
    ("At the edge of the field", "two rusted tractors", True, "stand", "When the family sold the farm in 1995"),
    ("At the edge of the field", "an old water tower", False, "stand", "When the family sold the farm in 1995"),
]


_SVA_PLACE = {verb: _forms(verb) for verb in ("stand", "lie", "sit", "hang")}


@family(fill_in=True)
def sva_inverted(rng, difficulty):
    """Inverted order: the subject follows the verb ('There ___ several...')."""
    cue = None
    if difficulty == "easy":
        opening = "There"
        many = rng.random() < 0.6                   # "is" is the shortest option
        np_, plural, times = rng.choice([x for x in _SVA_THERE if x[1] == many])
        text, correct, ds, pool, when = _agree(rng, f"There ___ {np_}.", plural, _BE, kinds=_kinds(times))
    else:
        wants = rng.random() < (0.38 if difficulty == "hard" else 0.45)      # the plural verb is the longest of its set
        opening, np_, plural, place, scene = rng.choice([x for x in _SVA_INV if x[2] == wants])
        sentence = f"{opening} ___ {np_}."
        if place and rng.random() < 0.6:
            kind = rng.choice(["plain", "since"])
            if kind == "since":
                cue = rng.choice(["since 1990", "since the flood"])
                sentence = f"{sentence[:-1]} {cue}."
            text, correct, ds, pool, when = _agree(rng, sentence, plural, _SVA_PLACE[place], kinds=(kind,), cue=cue)
        elif difficulty == "hard":
            text, correct, ds, pool, when = _agree(rng, f"{scene}, {low(sentence)}", plural, _BE, kinds=("then",), cue=scene)
        else:
            kinds = ("plain",) if opening in ("Inside the envelope", "Beneath the floorboards") else ("plain", "now", "then")
            text, correct, ds, pool, when = _agree(rng, sentence, plural, _BE, kinds=kinds)
    num = "plural" if plural else "singular"
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=(f"When a sentence opens with '{opening}', the subject follows "
                              f"the verb. That subject, '{np_}', is {num}, so '{correct[0]}' is correct.{when}"),
                 tags=["conventions", "agreement", "inverted-order"])


# (noun, relative pronoun, verb, object, people or things, times)
_SVA_REL = [
    ("researchers", "who", "oversee", "the study", "p", "ps"),
    ("architects", "who", "advise", "the city on new buildings", "p", "ps"),
    ("volunteers", "who", "run", "the shelter", "p", "ps"),
    ("engineers", "who", "maintain", "the dam", "p", "ps"),
    ("gardeners", "who", "tend", "the rose beds", "p", "ps"),
    ("pilots", "who", "fly", "the rescue helicopter", "p", "ps"),
    ("novels", "that", "describe", "the harbor town", "t", "p"),
    ("bridges", "that", "span", "the river", "t", "ps"),
    ("theories", "that", "explain", "the data", "t", "p"),
    ("murals", "that", "decorate", "the station", "t", "ps"),
    ("tunnels", "that", "connect", "the two valleys", "t", "ps"),
]


@family(fill_in=True)
def sva_relative(rng, difficulty):
    """Relative clauses: the verb agrees with the noun that 'who' or 'that' stands for.

    'One of the X who ___' is left out: many careful writers use a singular verb there."""
    nouns, rel, base, obj, cat, times = rng.choice(_SVA_REL)
    noun = "theory" if nouns == "theories" else nouns[:-1]
    name, other = rng.sample(NAMES, 2)
    form = rng.choice({"easy": ["plain", "plural"], "medium": ["plain", "plain", "plural", "subject"],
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
    text, correct, ds, pool, when = _agree(rng, f"{lead} {rel} ___ {obj}{{s}}{rest}", plural, _forms(base), kinds=_kinds(times))
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=(f"Find what the relative pronoun stands for: {rule}. "
                              f"So '{correct[0]}' is correct.{when}"),
                 tags=["conventions", "agreement", "relative-clause"])


# Groups that act as one body, what each does, and phrases that name its people. "Faculty",
# "cast", "crew", "family" and "audience" are left out: their members often act separately,
# and a plural verb is then standard too.
_SVA_COLL = [
    ("committee", "members", ["of twelve volunteers", "of retired judges"],
     [("meet", "in the town hall", "pnts"), ("review", "every grant request", "pns"), ("look", "for a new site", "nt")]),
    ("panel", "members", ["of twelve experts", "of retired judges"],
     [("judge", "the baking contest", "pnt"), ("meet", "behind closed doors", "pnts")]),
    ("orchestra", "members", ["of forty musicians", "of young performers"],
     [("rehearse", "in the old theater", "pnts"), ("play", "for schoolchildren", "pnts"), ("tour", "the valley each spring", "pn")]),
    ("board", "members", ["of twelve trustees", "of parents and teachers"],
     [("meet", "in the library", "pnts"), ("look", "for a new director", "nt"), ("oversee", "the school's budget", "pns")]),
    ("council", "members", ["of twelve residents", "of volunteers from three towns"],
     [("meet", "in the town hall", "pnts"), ("oversee", "the parks", "pns")]),
    ("choir", "members", ["of forty singers", "of young performers"],
     [("rehearse", "in the chapel", "pnts"), ("perform", "in four languages", "pns"), ("travel", "by bus", "pnts")]),
    ("company", "employees", ["of forty mechanics", "with offices in three towns"],
     [("repair", "bicycles", "pnts"), ("train", "apprentices", "pnts"), ("work", "with two colleges", "pnts")]),
    ("agency", "employees", ["with offices in three towns", "of forty tutors"],
     [("place", "teachers in rural schools", "pnts"), ("handle", "complaints from tenants", "pnts")]),
    ("club", "members", ["of forty volunteers", "of retired pilots"],
     [("restore", "old radios", "pnts"), ("race", "model boats", "pnts"), ("meet", "above the bakery", "pnts")]),
]
_SVA_FIELDS = ["Economics", "Physics", "Statistics", "Mathematics", "Linguistics"]
_SVA_FIELD_TAILS = [("a popular elective", "popular electives"), ("offered only in the spring term", "offered only in the spring term"),
                    ("taught in the oldest building on campus", "taught in the oldest building on campus")]


@family(fill_in=True)
def sva_collective(rng, difficulty):
    """Collective nouns and -ics subjects are singular; 'the members of' one, or two
    fields, are plural, so the singular verb is not right every time."""
    noun, people, phrases, preds = rng.choice(_SVA_COLL)
    base, tail, times = rng.choice(preds)
    verbs = _forms(base)
    plural = rng.random() < 0.45
    field = rng.choice(_SVA_FIELD_TAILS)
    if plural and not (difficulty == "hard" and rng.random() < 0.5):
        subj = f"The {people} of the {noun}"
        if difficulty != "easy":
            subj += f", {rng.choice(_ASIDES_MED)},"
        rule = f"the subject is the plural '{people}'; '{noun}' is inside the phrase after 'of'"
    elif plural:
        one, two = rng.sample(_SVA_FIELDS, 2)
        verbs, tail, times = _BE, field[1], "pnts"
        subj = f"{one} and {low(two)}"
        rule = "two fields of study joined by 'and' form a plural subject"
    elif difficulty == "easy":
        subj = f"The {noun}"
        rule = f"a collective noun like '{noun}' acting as a unit is singular"
    elif difficulty == "medium":
        subj = f"The {noun} {rng.choice(phrases)}"
        rule = (f"the collective noun '{noun}' is singular even though the "
                "phrase after it has a plural noun")
    elif rng.random() < 0.5:
        subject = rng.choice(_SVA_FIELDS)
        verbs, tail, times = _BE, field[0], "pnts"
        subj = f"{subject}, like several other courses that end with the letter s,"
        rule = f"'{subject}' names one field of study and is singular despite its -s ending"
    else:
        subj = f"The {noun}, whose {people} {rng.choice(['come from six countries', 'live in four different towns', 'speak five languages'])},"
        rule = (f"'{noun}' is a singular collective noun; the plural "
                f"'{people}' inside the clause is not the subject")
    text, correct, ds, pool, when = _agree(rng, f"{subj} ___ {tail}.", plural, verbs, kinds=_kinds(times))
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
     "A belt of reeds along the eastern shore ___ cover for nesting pairs.", False,
     ("provides", "provide", "provided", "providing"), "plain", "", "Local birders count the nests from a wooden platform."),
    ("The bakery on Elm Street opened in 1962.",
     "Its recipes for rye bread, unchanged through three owners, ___ customers from neighboring towns since opening day.", True,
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
     "The set of gears inside a typical mantel clock ___ cleaning every few years.", False,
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
     "In those days, the ticket sellers at the main dock ___ more than a thousand fares a day.", True,
     ("collects", "collect", "collected", "collecting"), "then", "In those days", "In summer the line reached the church."),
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
        sentence = sentence.replace(" ___", rng.choice([", it turns out, ___", ", as it happens, ___",
                                                        ", as a recent article explains, ___"]))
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
    "The spokesperson for the unions": "the unions' spokesperson", "The owner of the gliders": "the gliders' owner",
    "The keys to the cabinet": "the cabinet keys", "The branches of the old oak": "the old oak branches",
    "The members of the council": "the council members",
    "The guards at the gate": "the gate guards", "The photographs in the album": "the album photographs",
    "The ferries across the bay": "the bay ferries",
}


@family(fill_in=True)
def sva_clause_options(rng, difficulty):
    """The blank covers subject + verb; each option is a whole clause opener."""
    subj, plural, _sort, preds = rng.choice(_SVA_OF)
    base, tail, times = rng.choice(preds)
    sing, plur, past, ing = _forms(base)
    pp = _PP.get(past, past)
    aux_r, aux_w = ("have", "has") if plural else ("has", "have")
    right, wrong = (plur, sing) if plural else (sing, plur)
    if "s" in times and rng.random() < 0.45:
        right, wrong = f"{aux_r} {pp}", f"{aux_w} {pp}"
    num = "plural" if plural else "singular"
    head = subj.split(" of ")[0] if " of " in subj else " ".join(subj.split()[:2])
    frame = rng.choice(["According to the newsletter, ___ {t}.",
                        "As the report notes, ___ {t}.",
                        "It is no secret that ___ {t}.",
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
    ("The novel received glowing reviews", "sales in the first year were disappointing", "contrast", ["Although", "Even though", "While"],
     ("Sales of the novel were disappointing", "even though it received glowing reviews")),
    ("The trail is only four miles long", "it climbs nearly two thousand feet", "contrast", ["Although", "Even though", "While"],
     ("The trail climbs nearly two thousand feet", "even though it is only four miles long")),
    ("The recipe for the sauce looked simple", "it took three attempts to get right", "contrast", ["Although", "Even though", "While"],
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


# A sentence that can stand before a pair, and one that can follow it, by the pair's first clause.
_BND_LEAD = {
    "The museum extended its hours for the festival": "The town was full of visitors in June.",
    "The new bridge cut the commute in half": "The two halves of the city used to be an hour apart.",
    "Volunteers planted three hundred saplings along the river": "Floods had been eating away at the shore.",
    "The orchestra rehearsed the symphony for weeks": "The composer flew in for opening night.",
    "Solar panels now cover the school's roof": "The principal is pleased with last year's project.",
    "The bakery sells out of sourdough by noon": "The shop on Elm Street has a loyal following.",
    "Migrating cranes stop at the wetland each autumn": "The refuge is busiest in October.",
    "The committee approved the revised budget": "The long debate is finally over.",
    "Heavy rain delayed the construction schedule": "The theater had to be ready by September.",
    "The athletes trained at high altitude for months": "The coach had a plan.",
    "The startup designed an award-winning app": "The company began with four people in a garage.",
    "The ferry runs only twice a day in winter": "Life on the island follows the timetable.",
    "The archive digitized its oldest maps": "The city's collection has a new audience.",
    "The garden club planted milkweed along the fence": "The schoolyard used to have no butterflies at all.",
    "The telescope sits on a remote plateau": "The site was chosen for its dark skies.",
    "The marathon course climbs two long hills": "The spring race is not an easy one.",
    "The clinic extended its evening hours": "The hospital has noticed a change.",
    "The forecast called for clear skies": "The picnic was planned for a Saturday in June.",
    "The novel received glowing reviews": "Critics and readers do not always agree.",
    "The trail is only four miles long": "Do not judge the hike by the map.",
    "The recipe for the sauce looked simple": "The cooking class chose a dish from Naples.",
    "The team lost its first six games": "The town still talks about that basketball season.",
    "The lighthouse was automated in 1987": "Gull Rock is not as empty as it looks.",
    "The violinist broke a string during the finale": "The concert ended with a small surprise.",
    "The town repaved Main Street last spring": "Drivers have started to complain again.",
    "The storm knocked out power for two days": "January's weather was the worst in years.",
    "The lecture hall seats three hundred": "The university had not expected such interest.",
    "The museum's new wing cost twice the estimate": "Taxpayers here are not easily discouraged.",
    "The robotics team practiced for six months": "The state finals were held in May.",
    "The tower clock is more than a century old": "Visitors often photograph the old town hall.",
    "The documentary premiered to a packed theater": "The film festival opened on Friday.",
    "The glacier has retreated a mile since 1950": "Scientists have photographed the valley for decades.",
    "The new library has a rooftop garden": "The building opened in March.",
    "The river ferry carries bicycles for free": "The crossing is popular with cyclists.",
    "The workshop repairs old violins": "The door on Mill Street is easy to miss.",
    "The lab measures air quality every hour": "The university built a station on the roof.",
    "The new filter removes sand and silt": "The water plant changed its equipment in May.",
    # a verb and its object
    "Engineers now believe": "Inspectors spent a week under the deck.",
    "The latest report shows": "Harlan is no longer a quiet village.",
    "Many residents hope": "The pier has been quiet for two years.",
    "The curator suspects": "The envelope has no stamp and no postmark.",
    "A small label explains": "A thin gold line runs around the vase's neck.",
    "Most visitors assume": "The bell tower leans a little to the east.",
    "Local farmers say": "The apple harvest was small this year.",
    "The logbook proves": "Historians had doubted the captain's story.",
    "The new coach thinks": "The team now trains for only an hour.",
    "Few students realize": "The equipment room is on the second floor.",
    "The mayor's letter claims": "Not everyone trusts the new plan.",
    "Biologists have learned": "The study followed two hundred tagged frogs.",
    # a list
    "The exhibit features three local artists": "The gallery reopens on Saturday.",
    "The committee approved three projects": "The town has money to spend this year.",
    "The hike passes four landmarks": "The loop takes about three hours.",
    "The recipe calls for only three ingredients": "The secret of these rolls is simplicity.",
    "The course covers three periods": "The class meets twice a week.",
    "The lab studies three kinds of pollinators": "The greenhouse is in bloom from May to October.",
    "The festival awards prizes in three categories": "Entries are due in March.",
    "The clinic offers three services at no cost": "A bus with two nurses visits the market on Fridays.",
    "The orchestra performed works by three composers": "Saturday's concert ran late.",
    "The report identifies three risks": "The company's directors met on Monday.",
    "The shop repairs three instruments": "Musicians drive for hours to reach Mill Street.",
    "The grant pays for two things": "The science department had good news in May.",
    # a statement and its explanation
    "The results surprised the team": "The lab tested forty samples of sediment.",
    "The decision was easy for the board members": "The school could be built in either of two places.",
    "The bridge cannot carry the new trucks": "The fire department has a problem.",
    "The plan had a flaw": "The company wanted to open by June.",
    "The crew faced a new problem": "Work on the dam stopped in April.",
    "The data told a clear story": "The seabirds were counted again last spring.",
    "The audience had one complaint": "The theater sent out a survey after the play.",
    "The coach made an unusual request": "The season had started badly.",
    "Her answer surprised the panel": "The cellist was asked where she had studied.",
    "The experiment had an obvious limitation": "The study has been widely shared.",
    "The town made a bold choice": "Traffic had spoiled the old center.",
    "The storm did one good thing": "The wind tore the roofs off three barns.",
}
_BND_CLOSE = {
    "The forecast called for clear skies": "Everyone moved into the barn.",
    "The novel received glowing reviews": "The paperback did better.",
    "The trail is only four miles long": "Bring plenty of water.",
    "The recipe for the sauce looked simple": "The secret was patience.",
    "The team lost its first six games": "The players still meet every summer.",
    "The lighthouse was automated in 1987": "She welcomes visitors on Sundays.",
    "The violinist broke a string during the finale": "The applause lasted five minutes.",
    "The town repaved Main Street last spring": "Repairs will not be cheap.",
    "The storm knocked out power for two days": "Neighbors came for bread by candlelight.",
    "The lecture hall seats three hundred": "Latecomers listened from the stairs.",
    "The museum's new wing cost twice the estimate": "Work begins in the spring.",
    "The robotics team practiced for six months": "A loose wire was to blame.",
    "The tower clock is more than a century old": "It is wound by hand every Monday.",
    "The exhibit features three local artists": "Admission is free.",
    "The committee approved three projects": "Work will start in April.",
    "The hike passes four landmarks": "The last mile is steep.",
    "The recipe calls for only three ingredients": "The rest is patience.",
    "The course covers three periods": "There is no final exam.",
    "The lab studies three kinds of pollinators": "The results will be published next year.",
    "The festival awards prizes in three categories": "The winners are announced on Sunday.",
    "The clinic offers three services at no cost": "No appointment is needed.",
    "The orchestra performed works by three composers": "The hall was full.",
    "The report identifies three risks": "The directors promised to act.",
    "The shop repairs three instruments": "Most repairs take a month.",
    "The grant pays for two things": "The first students start in June.",
}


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
_JOIN_STEM = "Which version follows the conventions of Standard English?"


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
    structure = rng.choice({"easy": ["full", "opening", "object"], "medium": ["full", "opening", "object"],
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
        text = f"{_BND_LEAD[left if structure == 'object' else a]} {text}"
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
    ("Most members of the orchestra are professionals.", "The harpist is a dairy farmer", "she milks forty cows before every rehearsal"),
    ("The clinic's old wing is always crowded.", "The new one has room to spare", "it opened only last month"),
    ("Most of the paintings in the hall are copies.", "The portrait by the door is an original", "it was painted in this very room"),
    ("The map of 1850 shows a village here.", "The map of 1900 shows none", "a flood had emptied it in 1872"),
    ("The other schools start at eight.", "Ours starts at nine", "its buses serve the farthest farms"),
]


# The adverb interrupts one clause: (sentence, subject of the next one, its predicate, relation)
_BND_ADV_INSIDE = [(*x, "contrast") for x in [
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
]] + [(*x, "cause") for x in [
    ("The bridge was closed for repairs.", "The bus", "took the long way round the lake"),
    ("The harvest was the smallest in years.", "The price of flour", "rose before winter"),
    ("The main road had flooded.", "The wedding guests", "arrived by boat"),
    ("The only key was lost.", "The locksmith", "had to drill out the lock"),
    ("The old roof leaked in three places.", "The concert", "was moved to the gym"),
    ("The two towns share one doctor.", "Patients", "sometimes wait a week"),
    ("The soil on the hill is thin.", "The farmers there", "raise sheep"),
    ("The lamp could be seen for twenty miles.", "Fishermen", "used it to find the harbor"),
    ("The mine had closed in 1958.", "Half the houses", "stood empty by 1965"),
]] + [(*x, "addition") for x in [
    ("The new hall has excellent sound.", "Its seats", "are the most comfortable in the city"),
    ("The bakery makes the best rye in town.", "Its prices", "have not changed in five years"),
    ("The route is the shortest way to the coast.", "The view from the pass", "is worth the climb"),
    ("The witness gave the wrong date.", "Her account of the weather", "does not fit the records"),
    ("The clinic is open every evening.", "Its nurses", "visit patients at home"),
    ("The cloth is warm and light.", "Its colors", "do not fade in the sun"),
    ("The guidebook is ten years out of date.", "Its maps", "leave out two villages"),
]]


@family(fill_in=True)
def bnd_conjunctive_adverb(rng, difficulty):
    """Marks around 'however', 'therefore': the adverb may open the second clause, close the
    first one, or interrupt a clause, so the same four options have three possible answers."""
    kind = rng.choice({"easy": ["opens", "inside"], "medium": ["opens", "inside", "closes"],
                       "hard": ["opens", "inside", "closes"]}[difficulty])
    if kind == "opens":
        rel = rng.choice(["contrast", "cause", "addition"])
        a, b, *_ = rng.choice([x for x in _BND if x[2] == rel])
        adv = rng.choice(_BND_ADV[rel] + ["however"] * 3 * (rel == "contrast"))
        lead, left, right = "", a, b
    else:
        if kind == "closes":
            lead, left, right = rng.choice(_BND_ADV_BEFORE)
            adv = "however"
        else:
            rel = rng.choice(["contrast", "cause", "addition"])
            lead, left, right, _ = rng.choice([x for x in _BND_ADV_INSIDE if x[3] == rel])
            adv = "however" if rel == "contrast" else rng.choice(_BND_ADV[rel])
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
    ("The recipe calls for only three ingredients", ["bread flour", "butter", "sea salt"], "The recipe calls for only"),
    ("The course covers three periods", ["the early republic", "the industrial age", "the postwar decades"], "The course begins with"),
    ("The lab studies three kinds of pollinators", ["honey bees", "moths", "hummingbirds"], "The lab studies pollinators such as"),
    ("The festival awards prizes in three categories", ["short documentaries", "animation", "student films"], "The festival awards prizes for"),
    ("The clinic offers three services at no cost", ["vision screening", "flu shots", "dental checkups"], "The clinic's free services include"),
    ("The orchestra performed works by three composers", ["Joseph Haydn", "Florence Price", "Toru Takemitsu"], "The orchestra performed works by"),
    ("The report identifies three risks", ["rising costs", "staff turnover", "aging equipment"], "The report warns of"),
    ("The shop repairs three instruments", ["old violins", "cellos", "guitars"], "The shop specializes in"),
    ("The grant pays for two things", ["new microscopes", "summer internships"], "The grant will pay for"),
]
# (clause, a clause that explains it, a phrase that only describes its last words)
_BND_EXPLAIN = [
    ("The results surprised the team", "every sample contained traces of copper", "had expected no metal at all"),
    ("The decision was easy for the board members", "the second site was closer to the river", "had visited both sites twice"),
    ("The bridge cannot carry the new trucks", "its deck was built for wagons", "weigh twice as much as the old ones"),
    ("The plan had a flaw", "it depended on a single supplier", "went unnoticed for months"),
    ("The crew faced a new problem", "the only road to the site had washed out", "took three weeks to solve"),
    ("The data told a clear story", "the colony had doubled in size", "surprised even the biologists"),
    ("The audience had one complaint", "the hall was far too cold", "has come up before"),
    ("The coach made an unusual request", "the team would practice in silence", "puzzled the players"),
    ("Her answer surprised the panel", "she had never taken a formal lesson", "had praised her technique all morning"),
    ("The experiment had an obvious limitation", "it lasted only a single week", "is mentioned only in a footnote"),
    ("The town made a bold choice", "it banned cars from the main square", "has drawn visitors ever since"),
    ("The storm did one good thing", "it filled the empty reservoir", "surprised the forecasters"),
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
        who = "who" if a in ("team", "members", "panel") else "which"
        if clause:
            correct = (f"{a}: {first}", "Correct. A colon after a complete clause introduces the explanation that follows.")
            ds = [(f"{a}, {first}", _SPLICE), (f"{a} {first}", _FUSED),
                  (f"{a}, {who} {first}", f"'{who}' has nothing to do here: the words after it already have a subject and a verb.")]
        else:
            correct = (f"{a}, {who} {first}", f"Correct. The words after the blank are not a sentence of their own; '{who}' ties them to '{a}'.")
            ds = [(f"{a}: {first}", "A colon could introduce an explanation, but these words are missing the noun that they describe."),
                  (f"{a}, {first}", f"Without '{who}', nothing connects the second part to '{a}'."),
                  (f"{a} {first}", "With no mark and no joining word, the second verb has no subject.")]
        expl = ("A colon can join two independent clauses when the second explains the first. A clause that only describes the noun before "
                "it begins with 'which' or 'who', after a comma.")
        left = lead
    text = f"{' '.join(left.split()[:-1])} ___ {' '.join(right.split()[1:])}."
    if difficulty == "hard":
        text = f"{_BND_LEAD[lead]} {text}"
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


# A clause that can follow the second half of a pair, as its main clause or as a sentence of its own.
_BND_THEN = {
    "Attendance doubled within a week": "the café hired two more cooks",
    "Local businesses reported a surge in customers": "house prices began to rise",
    "The river banks are already more stable": "herons have begun to return",
    "The premiere drew a standing ovation": "even the hardest passages sounded easy",
    "The school's energy bills have dropped sharply": "the science classes have real data to study",
    "Regular customers arrive before nine": "latecomers have to settle for rye",
    "Birdwatchers gather at the wetland each autumn": "the inn is full every October",
    "The new plan takes effect next month": "work on the playground can begin",
    "The crew worked double shifts": "the opening was moved to May",
    "The athletes' endurance improved dramatically": "they won five of their next six races",
    "Investors took notice almost immediately": "the founders moved to a larger office",
    "Islanders plan their errands carefully": "the general store stocks up in October",
    "Scholars abroad can now consult the oldest maps": "the originals can stay in the vault",
    "Monarch butterflies returned within a month": "the neighbors planted some too",
    "Astronomers travel for days to reach the telescope": "the night sky there is almost perfectly dark",
    "Most runners slow down after mile twenty": "the water tables are set closer together",
    "Fewer patients now use the emergency room": "parents no longer have to miss work",
    "A thunderstorm rolled in by noon": "the organizers had put up a tent",
    "Sales of the novel were disappointing": "few bookstores kept it in stock",
    "The trail climbs nearly two thousand feet": "most hikers need three hours to finish it",
    "The sauce took three attempts to get right": "the instructions left out a step",
    "The team finished the season with a winning record": "the fans kept coming",
    "A keeper still lives on the island": "the lens is polished every week",
    "The violinist finished the piece on three strings": "the audience noticed nothing",
    "The potholes on Main Street are already returning": "truck drivers have begun to avoid the street",
    "The bakery kept its wood oven running": "nobody on Elm Street went without bread",
    "Six hundred people came to the talk": "no one was turned away",
    "The council has approved another new wing": "the voters seem pleased",
    "The team's robot stalled in the first round": "the students were not discouraged",
    "The tower clock still keeps perfect time": "its gears have never been replaced",
}


def _dependent_second(rng, back):
    """A dependent clause in the middle: does it finish this sentence or open the next one?"""
    main, dep = back
    word = next(w for w in ("because", "after", "even though") if dep.startswith(w))
    opens = rng.random() < 0.5
    a, rest = main.split()[-1], dep[len(word):].strip()
    b = f"{word} {rest.split()[0]}"
    tail = " ".join(rest.split()[1:])
    third = _BND_THEN[main]
    text = f"{' '.join(main.split()[:-1])} ___ {tail}{', ' + third if opens else ''}."
    if not opens:
        text += f" {cap(third)}."
    stop = rng.choice([";", "."])
    second = f"{a}{stop} {b if stop == ';' else cap(b)}"
    none = f"{a} {b}"
    ds = [(f"{a} {rest.split()[0]}", f"Without '{word}' two clauses run together with nothing between them."),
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


_OWNERS_IRREGULAR = [("child", "children"), ("woman", "women"), ("man", "men"), ("fisherman", "fishermen")]


# =========================================================================== #
# PUNCTUATION
# =========================================================================== #
# (words before the owner, words after it when it owns something, words after it when it owns
# nothing). What is owned is singular: "these editor's plans" can be read as plans of a kind.
_POSS_FRAMES = [
    ("The", "design won several awards", "won several awards"),
    ("The", "request was approved after a short debate", "made one request after a short debate"),
    ("The", "report was published online in March", "published a report online in March"),
    ("Judges praised the", "performance twice", "twice for a careful performance"),
    ("Reporters described the", "answer as brief and clear", "as calm and well prepared"),
    ("Everyone in the hall admired the", "patience", "for staying so patient"),
    ("Nobody expected the", "schedule to change", "to change the schedule"),
    ("The newspaper printed the", "letter on the front page", None),
    ("The council thanked the", None, "for months of work"),
]


# A sentence that fixes how many owners there are; the later ones put a noun of the other
# number in between. Without it "The ___ reputation" took "player's" or "players'".
_POSS_LEADS = {
    "easy": [("Only one {one} worked on the project.", "Three {many} worked on the project."),
             ("A single {one} took part.", "Two {many} took part.")],
    "medium": [("Only one {one} worked on the project, with help from several friends.", "Three {many} worked on the project, which lasted a year."),
               ("Of all the people invited, a single {one} took part.", "Two {many} took part in the event, the first of its kind.")],
}


@family(fill_in=True)
def punct_possessive(rng, difficulty):
    """One owner, several owners, or no owner at all: the same four forms of the noun."""
    irregular = difficulty == "hard" and rng.random() < 0.6
    one, many = rng.choice(_OWNERS_IRREGULAR if irregular else _OWNERS)
    plural, owns = rng.random() < 0.5, rng.random() < 0.6
    lead, owned, plain = rng.choice([f for f in _POSS_FRAMES if f[1 if owns else 2]])
    first = rng.choice(_POSS_LEADS["easy" if difficulty == "easy" else "medium"])[plural].format(one=one, many=many)
    forms = {"one's": f"{one}'s", "many's": f"{many}'s" if irregular else f"{many}'", "one": one, "many": many}
    good = {(True, False): "one's", (True, True): "many's", (False, False): "one", (False, True): "many"}[owns, plural]
    count = "more than one" if plural else "one"
    none = "An apostrophe shows ownership, and nothing here is owned."
    why = {"one's": f"This is the form for one owner, but the first sentence speaks of {count}." if owns else none,
           "many's": f"This is the form for several owners, but the first sentence speaks of {count}." if owns else none,
           "one": "The plain noun does not show who owns what comes next." if owns else f"The first sentence speaks of {count}.",
           "many": "A plain plural does not show ownership." if owns else f"The first sentence speaks of {count}."}
    rule = ("a plural that does not end in -s takes 's" if irregular and plural else "a plural that ends in -s takes only an apostrophe"
            if plural else "a singular noun takes 's")
    correct = (forms[good], f"Correct. There is one owner here, and {rule}." if owns and not plural else
               f"Correct. There are several owners here, and {rule}." if owns else
               f"Correct. The first sentence speaks of {count}, and nothing here is owned, so there is no apostrophe.")
    return build(rng, fill(f"{first} {lead} ___ {owned if owns else plain}.", conv_stem(rng)), correct,
                 [(forms[k], why[k]) for k in forms if k != good], subskill="punctuation",
                 explanation=(f"Ask two questions. How many people are meant? The first sentence says {count}. Does the "
                              f"noun own what follows? {'Yes, so it needs an apostrophe' if owns else 'No, so it has no apostrophe'}: "
                              f"'{forms[good]}'."),
                 tags=["conventions", "punctuation", "possessive"])


_TWO_OWNERS = [x for x in _OWNERS if x[0] not in ("neighbor", "player", "student")]
# (lead for one owner, for several, two ways to go on at the higher tiers)
_TWO_LEADS = [("Only one {one} rented the studio last year.", "Two {many} shared the studio last year.",
               [", from March to October.", ", according to the landlord."]),
              ("A single {one} lived in the house after the war.", "Three {many} lived in the house after the war.",
               [", when rooms were hard to find.", ", according to the old records."])]
_TWO_RESTS = [("were on display in the lobby", "Visitors may not touch them."), ("were lost in the flood", "Nobody had thought to move them."),
              ("were sold at the spring fair", "The money went to the school."), ("are kept in a glass case", "The key hangs in the office.")]
_TWO_THINGS = [("notebook", "cover"), ("letter", "envelope"), ("painting", "frame"), ("map", "border"), ("photograph", "caption"),
               ("report", "title page"), ("recipe", "last step"), ("violin", "case"), ("poem", "opening line"), ("lamp", "shade")]


@family(fill_in=True)
def punct_two_nouns(rng, difficulty):
    """Two nouns in a row, plural or possessive: "the two singers' letters", "this singer's letter's envelope"."""
    one, many = rng.choice(_TWO_OWNERS)
    thing, part = rng.choice(_TWO_THINGS)
    kind = rng.choice(["many", "many", "one", "one", "one", "part"])       # "part" is the longest of the four
    good = {"many": f"{many}' {thing}s", "one": f"{one}'s {thing}s", "part": f"{one}'s {thing}'s"}[kind]
    options = {f"{many}' {thing}s": f"This speaks of several {many}, but the first sentence names one.",
               f"{one}'s {thing}s": (f"This speaks of one {one}, but the first sentence names several." if kind == "many" else
                                     f"Without an apostrophe, '{thing}s' does not own the {part}."),
               f"{one}'s {thing}'s": f"The apostrophe in '{thing}'s' claims that the {thing} owns the next word, and it does not.",
               f"{many} {thing}'s": (f"The first apostrophe is missing: the {thing}{'s belong' if kind != 'part' else ' belongs'} to the "
                                     f"{many if kind == 'many' else one}.")}
    rest, close = (f"{part} was missing", "A dealer found it years later.") if kind == "part" else rng.choice(_TWO_RESTS)
    single, several, more = rng.choice(_TWO_LEADS)
    lead = (several if kind == "many" else single).format(one=one, many=many)
    if difficulty != "easy":
        lead = lead[:-1] + rng.choice(more)
    text = f"{lead} The ___ {rest}."
    if difficulty == "hard":
        text += f" {close}"
    word = {"many": f"There are several {many}, so the owner is '{many}'' with the apostrophe after the -s; '{thing}s' is only a plural.",
            "one": f"There is one {one}, so the owner is '{one}'s'; '{thing}s' is only a plural.",
            "part": f"There is one {one}, who owns the {thing}, and the {part} belongs to the {thing}: both nouns show ownership."}[kind]
    return build(rng, fill(text, conv_stem(rng)), (good, f"Correct. {word}"), [(t, w) for t, w in options.items() if t != good],
                 subskill="punctuation", explanation=f"Take the two nouns one at a time and ask whether each owns something. {word}",
                 tags=["conventions", "punctuation", "possessive", "plural"], est=50)


# (sentence, the form that fits it, what the pronoun stands for, a phrase that puts a noun of the
# other number in between, a sentence that can stand before it)
_ITS = [
    ("The museum{x} reopened ___ east wing after a two-year renovation", "its", "museum", "unlike the galleries nearby", "Visitors have the whole building to explore again."),
    ("The spacecraft{x} adjusted ___ course as it approached the moon", "its", "spacecraft", "guided by two small computers", "The last week of the flight was the busiest."),
    ("The city{x} repaved ___ oldest streets last summer", "its", "city", "with help from three neighboring towns", "Cyclists are pleased."),
    ("The novel{x} earned praise for ___ vivid descriptions of the coast", "its", "novel", "unlike the author's earlier books", "The judges had read two hundred books."),
    ("The river{x} changed ___ course after the flood", "its", "river", "swollen by weeks of storms", "The old maps of the valley are no longer right."),
    ("The old oak{x} dropped most of ___ leaves in a single night", "its", "oak", "unlike the maples beside it", "The first hard frost came in October."),
    ("The bridge{x} lost part of ___ north railing in the storm", "its", "bridge", "like many others in the county", "Drivers should expect delays."),
    ("The divers{x} stored ___ tanks in the boathouse", "their", "divers", "after a long day at the reef", "The boat was back before dark."),
    ("The two church towers{x} lost ___ bells in the war", "their", "towers", "built by a single mason", "The square is quieter than it once was."),
    ("Both rivers{x} have changed ___ courses since 1900", "their", "rivers", "fed by the same glacier", "The county line no longer follows the water."),
    ("The cranes{x} build ___ nests among the reeds", "their", "cranes", "once a rare sight in this marsh", "Please stay on the boardwalk in spring."),
    ("The old maps{x} have lost most of ___ color", "their", "maps", "kept for years in a damp cellar", "The archive no longer lends everything out."),
    ("The volunteers{x} planted ___ last trees at dusk", "their", "volunteers", "led by a retired teacher", "The long day was nearly over."),
    ("The two novels{x} owe ___ success to one critic", "their", "novels", "written by the same author", "Neither book sold well at first."),
    ("The lab reported that ___ unlikely the samples were contaminated", "it's", "", "", "The tests were repeated twice."),
    ("Residents say ___ been years since the fountain last worked", "it's", "", "", "The square is quiet in summer."),
    ("The forecast suggests ___ going to rain all weekend", "it's", "", "", "The picnic may have to be moved."),
    ("The guide warned that ___ easy to lose the trail in fog", "it's", "", "", "The hikers stayed close together."),
    ("Nobody can believe that ___ already December", "it's", "", "", "The last leaves have only just come down."),
    ("The notes explain why ___ unwise to plant before May", "it's", "", "", "Cold air settles in this garden at night."),
    ("The guides admit that ___ not sure of the way", "they're", "guides", "", "The group has stopped at a fork."),
    ("The players know ___ the youngest team in the league", "they're", "players", "", "Nobody expects much this season."),
    ("The two witnesses insist ___ telling the truth", "they're", "witnesses", "", "The police report says something else."),
    ("The farmers say ___ tired of waiting for rain", "they're", "farmers", "", "The reservoir is half empty."),
    ("The critics agree that ___ the director's best films", "they're", "films", "", "The festival will show two comedies from the 1970s."),
    ("The sisters joke that ___ the only plumbers in town who sing", "they're", "sisters", "", "The white van is easy to spot."),
]


@family(fill_in=True)
def punct_its(rng, difficulty):
    """its, it's, their, they're: an owner or a contraction, one thing or several."""
    want = rng.choice(["its", "it's", "their", "they're"])
    text, _, noun, bait, lead = rng.choice([x for x in _ITS if x[1] == want])
    text = text.format(x=f", {bait}," if difficulty == "hard" and bait else "") + "."
    if difficulty == "medium" or (difficulty == "hard" and not bait):
        text = f"{lead} {text}"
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


# Four look-alikes at a time, and each of the eight is right in five sentences. The official list for
# "Genitives and Plurals" names the pairs: its, their, your; it's, they're, you're; there.
# Each row: a sentence before (medium and hard), the sentence itself, a sentence after (hard).
_THERE = {
    "their": [("The cliff path is closed in May.", "The gulls guard ___ nests fiercely", "Binoculars are the safer choice."),
              ("The inn keeps a guest book by the door.", "Both sisters signed ___ names on the last page", "The ink has faded since."),
              ("The game was over by noon.", "The players hung ___ jerseys on the fence", "Nobody felt like going home."),
              ("Nobody on Elm Street needs to buy a ladder.", "The neighbors share ___ tools with anyone who asks", "A list hangs in the garage."),
              ("The play was chosen at the last minute.", "The actors learned ___ lines in a week", "Nobody forgot a word.")],
    "there": [("The best walk starts behind the school.", "The path ends at a lake, and swimmers meet ___ at dawn", "The water is cold until July."),
              ("Mill Street has changed.", "The old mill burned down, and a school now stands ___", "Its bell came from the mill."),
              ("The town is easy to reach by water.", "It has a small harbor, and three ferries dock ___", "The last one leaves at ten."),
              ("The hotel makes its own honey.", "Take the stairs to the roof; the beehives are kept ___", "Visitors may look but not touch."),
              ("The farm was built into a hillside.", "The cellar is cool all year, so the cheese is stored ___", "Each wheel is turned once a week.")],
    "they're": [("The orchard is open all fall.", "Pick the apples when ___ sweetest, in late October", "Baskets are free."),
                ("The letters must go out today.", "Ask the twins for help, since ___ the fastest typists in the office", "The stamps are in the drawer."),
                ("The park has miles of tunnels.", "The caves are closed in winter because ___ full of sleeping bats", "The tours begin again in May."),
                ("The old house is noisy at night.", "Two of the windows rattle when ___ left unlocked", "The stairs creak too."),
                ("The building has thin walls.", "The musicians practice at noon, when ___ least likely to wake the baby", "Nobody has complained.")],
    "there's": [("Pack for more than one season.", "Bring a coat, because ___ always a cold wind on the pass", "Sunglasses help as well."),
                ("People drive an hour for the rye bread.", "The baker says that ___ no secret in the recipe", "The oven, though, is a hundred years old."),
                ("Turn left at the church.", "At the end of the lane ___ a stone bridge", "The farm is on the other side."),
                ("The trunk has been locked since the war.", "Nobody knows whether ___ a second key", "The lock is too fine to break."),
                ("The ski club watches the sky all fall.", "If ___ enough snow, the slope opens in November", "Last year it opened in January.")]}
_YOUR = {
    "you": [("The tour leaves on time.", "The guide will meet ___ at the gate at nine", "Sturdy shoes are a must."),
            ("The mail was early today.", "A letter came for ___ this morning", "It is on the kitchen table."),
            ("The tests take two days.", "The nurse will call ___ when the results are in", "The office opens at eight."),
            ("The old town is a maze.", "This map shows ___ the shortest way to the river", "The red line is the bus route."),
            ("There is no need to drive.", "The bus drops ___ at the door of the museum", "It runs every ten minutes.")],
    "your": [("The tunnels have no lights.", "Bring ___ own lamp to the cave", "A spare battery is wise."),
             ("The floors were polished this morning.", "Please leave ___ boots by the door", "Slippers are in the basket."),
             ("The notebooks all look the same.", "Write ___ name on the first page", "Lost ones end up in the office."),
             ("The library has pictures of every block in town.", "A photograph of ___ street hangs near the stairs", "It was taken in 1912."),
             ("Forged tickets have been sold online.", "Hold ___ ticket up to the light to see the mark", "It looks like a small bird.")],
    "yours": [("Two umbrellas were left in the hall.", "The blue one is mine, so the green one must be ___", "The rain has stopped anyway."),
              ("The boats at the pier are easy to tell apart.", "Ours is blue, and ___ is red", "The white one belongs to the mayor."),
              ("The teacher read the answers aloud.", "Mine was wrong, but ___ was right", "The next question was harder."),
              ("The shed door sticks.", "If my key does not fit, try ___", "The lock may need oil."),
              ("The seats are numbered.", "This seat is taken, and that one is ___", "The show starts in a minute.")],
    "you're": [("The office closes at six.", "Call the front desk if ___ running late", "Someone will wait."),
               ("Two trains go to the airport.", "Take the early one when ___ in a hurry", "It makes no stops."),
               ("The team list goes up on Friday.", "The coach thinks that ___ ready for the final", "The other players agree."),
               ("The lake has thin spots.", "Stay with the group when ___ on the ice", "The guide knows the way."),
               ("The paper is four hundred years old.", "Wear gloves while ___ handling the letters", "The pages tear easily.")]}
_THERE_WHY = {
    "their": "'their' shows that people or things own what follows", "there": "'there' names a place",
    "they're": "'they're' stands for 'they are'", "there's": "'there's' stands for 'there is'",
    "you": "'you' names the person, as a subject or an object", "your": "'your' shows ownership and stands before a noun",
    "yours": "'yours' shows ownership and stands alone, without a noun after it", "you're": "'you're' stands for 'you are'"}


@family(fill_in=True)
def punct_there_your(rng, difficulty):
    """their, there, they're, there's; you, your, yours, you're: owner, place, person or contraction."""
    rows = rng.choice([_THERE, _YOUR])
    want = rng.choice(list(rows))
    before, text, after = rng.choice(rows[want])
    text = {"easy": f"{text}.", "medium": f"{before} {text}.", "hard": f"{before} {text}. {after}"}[difficulty]
    need = {"their": "The sentence needs a word that shows who owns the thing named next", "there": "The sentence needs a word for a place",
            "they're": "The sentence needs a subject and a verb, 'they are'", "there's": "The sentence needs 'there is'",
            "you": "The sentence needs the person, and nothing is owned", "your": "The sentence needs a word that shows ownership before a noun",
            "yours": "Something is owned, but no noun follows, so the word must stand alone", "you're": "The sentence needs a subject and a verb, 'you are'"}[want]
    return build(rng, fill(text, conv_stem(rng)), (want, f"Correct. {need}: {_THERE_WHY[want]}."),
                 [(w, f"{_THERE_WHY[w]}. {need}.") for w in rows if w != want], subskill="punctuation",
                 explanation=(f"{need}. Test a word with an apostrophe by reading it in full: 'they are', 'there is', 'you are'. "
                              f"Here the right word is '{want}': {_THERE_WHY[want]}."),
                 tags=["conventions", "punctuation", "its-its"])


def _marks(rng, left, right, good, why, right_why):
    """Four options that differ only in the mark between two words: comma, semicolon, colon, none."""
    a, b = left.split()[-1], right.split()[0]
    after = b[-1] if b[-1] in ",;:" else ""        # a mark after the second word stays in the sentence
    b = b[:len(b) - len(after)]
    text = {",": f"{a}, {b}", ";": f"{a}; {b}", ":": f"{a}: {b}", "": f"{a} {b}"}
    return ((text[good], f"Correct. {right_why}"), [(text[m], why[m]) for m in (",", ";", ":", "") if m != good],
            f"{' '.join(left.split()[:-1])} ___{after} {' '.join(right.split()[1:])}".strip())


# (subject and first action, second action of the same subject, a full clause with its own subject,
# a sentence that can stand before it). Both clauses are of five words or more: between two very
# short ones careful editors let the comma go ("Hana tuned the cello and Omar arranged the chairs").
_AND_PAIRS = [
    ("The crew secured the sails before dawn", "checked the radio", "the captain checked the radio twice", "A storm was forecast for noon."),
    ("The bakery on Elm Street opens at six", "closes at noon", "the café next door opens at eight", "There is no reason to skip breakfast."),
    ("The swollen river rose again overnight", "flooded the lower road", "the old bridge was closed by morning", "The rain did not stop until Sunday."),
    ("Hana tuned the borrowed cello carefully", "warmed up with scales", "Omar arranged the chairs in a circle", "The rehearsal room was cold."),
    ("The museum bought the captain's letters in May", "put them on display", "a historian is reading them now", "The auction lasted an hour."),
    ("The students mapped the whole site on Monday", "photographed each layer", "their teacher labeled every single find", "The dig began with four square meters of clay."),
    ("The storm knocked down the old oak", "tore the roof off the barn", "the goats escaped into the orchard", "The farm was hit hard in August."),
    ("The council approved the budget on Tuesday", "hired two planners", "work on the park begins in May", "The meeting ran past midnight."),
    ("The volunteers dried the prints by hand", "rebuilt the shelves", "the library reopened within a week", "The flood had reached the second shelf."),
    ("The guide unlocked the heavy iron gate", "led the group inside", "the visitors stepped into the dark", "The tour of the mine begins on the hill."),
    ("The orchestra tuned for several minutes on stage", "waited for the conductor", "the restless audience slowly grew quiet", "The concert was sold out."),
    ("The farmer plowed the lower field in March", "planted barley", "the first shoots appeared in April", "Spring came early to the valley."),
]


# (noun, extra information about it, rest of the sentence, a rest that fits only if the phrase
#  tells which one is meant, so that no commas belong around it; None if it cannot)
_APPOS = [
    ("The bridge", "built in 1902", "still carries traffic every day", "is stronger than the one built in 1950"),
    ("The novel", "the author's third in five years", "was finished in a rented cabin", None),
    ("The violin", "made in 1721", "sold at auction for a record price", "sounds warmer than the one made in 1950"),
    ("The mural", "painted by students", "was restored this summer", "is livelier than the one painted by professionals"),
    ("The engine", "rebuilt by volunteers", "started on the first try", None),
    ("The orchard", "planted after the war", "still bears fruit every autumn", None),
    ("The recipe", "handed down from the baker's aunt", "calls for a pinch of nutmeg", "is better than the one printed in the newspaper"),
    ("The telescope", "the largest in the hemisphere", "sits on a remote plateau", None),
    ("Our guide", "a retired geologist", "pointed out fossils in the cliff", None),
    ("The festival", "now in its twentieth year", "draws visitors from three states", None),
    ("The tunnel", "dug entirely by hand", "is nearly a mile long", "took longer than the one dug by machine"),
    ("The author", "a former journalist", "grew up in a fishing village", None),
    ("The letter", "written in pencil", "has almost faded away", "is harder to read than the one written in ink"),
    ("The library", "designed by a local firm", "opened to the public in May", "cost less than the one designed by a famous architect"),
    ("The harbor master", "a quiet man of seventy", "checks the tide boards at dawn", None),
    ("The old radio", "a wedding gift from 1948", "plays only one station", None),
    ("The ferry's cook", "once a sailor herself", "makes soup for two hundred", None),
    ("The north stairs", "worn smooth by visitors", "are closed on rainy days", None),
    ("The state's oldest elm", "more than two centuries old", "shades the town green", None),
    ("The quarry", "silent since 1970", "is now a swimming hole", None),
    ("The winning pie", "a simple blend of apples and quince", "won again this year", None),
]


# A sentence that can follow either version of the row (hard).
_APPOS_CLOSE = {
    "The bridge": "It is repainted every ten years.", "The novel": "The sequel took even longer.", "The violin": "The maker's name is inside.",
    "The mural": "It covers the whole north wall.", "The engine": "It once pulled a mail train.", "The orchard": "The cider is famous.",
    "The recipe": "The bread never lasts long.", "The telescope": "The road to it closes in winter.", "Our guide": "The oldest was the size of a coin.",
    "The festival": "Rooms are hard to find that week.", "The tunnel": "Trains still use it.", "The author": "The new book is about the sea.",
    "The letter": "It was never mailed.", "The library": "It stays open until nine.",
    "The harbor master": "He retires in June.", "The old radio": "The dial has not moved in years.", "The ferry's cook": "The recipe fills a whole page.",
    "The north stairs": "A new railing is planned.", "The state's oldest elm": "It has survived two lightning strikes.",
    "The quarry": "The water is forty feet deep.", "The winning pie": "The judges asked for seconds."}


_PAIR = {",": ("comma", "a pair of commas"), " —": ("dash", "a pair of dashes"), ")": ("parenthesis", "a pair of parentheses")}


_OPEN = {",": ", ", " —": " — ", ")": " ("}


def _pair_marks(rng, head, inner, pred, kinds, side, bare=None):
    """An interruption with one of its two marks shown; the blank asks for the other one.

    ``side``: "close" (blank after the interruption) or "open" (blank before it). ``bare``:
    a rest of the sentence for which the phrase needs no marks at all."""
    kind = rng.choice(kinds + [""] * (len(kinds) // 2 if bare else 0))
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
    text, correct, ds, expl = _pair_marks(rng, head, inner, pred, [","] * 3 + [" —"] * 2, "close", bare)
    if difficulty == "hard":
        text += f" {_APPOS_CLOSE[head]}"
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation", explanation=expl,
                 tags=["conventions", "punctuation", "nonrestrictive"], est=50)


# (lead, items, rest, a sentence that can stand before it)
_SERIES = [
    ("At the market Lena bought", ["apples", "fresh bread", "a jar of honey"], "", "The picnic was Lena's idea."),
    ("The expedition carried", ["two tents", "a satellite phone", "a week of dried food"], "", "Nobody had crossed the plateau in winter."),
    ("The course covers", ["grammar", "composition", "public speaking"], "", "The evening class fills up fast."),
    ("The garden attracts", ["bees", "butterflies", "hummingbirds"], " all summer", "The school stopped mowing one corner of its lawn."),
    ("The museum's collection includes", ["maps", "ship models", "sailors' letters"], "", "The old customs house has a new use."),
    ("Before the storm the crew", ["secured the sails", "checked the radio", "closed the hatches"], "", "The radio warned of high winds."),
    ("For the recital Omar practiced", ["scales", "two sonatas", "a short piece of his own"], "", "The hall had been booked for months."),
    ("The trail passes", ["a waterfall", "an old mill", "a stone chapel"], "", "The walk to the lake takes two hours."),
    ("The report recommends", ["smaller classes", "longer lunch periods", "a new gym"], "", "Parents and teachers were asked for ideas."),
    ("The documentary features", ["farmers", "fishermen", "lighthouse keepers"], " from the coast", "The film took four years to make."),
    ("The workshop teaches", ["welding", "basic carpentry", "small-engine repair"], "", "The community college has a new building."),
    ("The exhibit traces the history of", ["the harbor", "the cannery", "the ferry line"], "", "Old photographs line the walls of the town hall."),
    ("The hikers packed", ["a compass", "two liters of water", "an extra sweater"], "", "The ranger had warned of a cold night."),
    ("The playlist mixes", ["jazz", "folk ballads", "early electronic music"], "", "The radio hour has no theme."),
    ("The clinic treats", ["sprains", "minor burns", "seasonal allergies"], "", "The tent at the fair is staffed by two doctors."),
    ("The grant funds", ["new microscopes", "summer internships", "a visiting lecturer"], "", "The science department had good news in May."),
    ("The ferry carries", ["cars", "bicycles", "the island's mail"], " every morning", "The island has no bridge."),
    ("The archive preserves", ["letters", "ledgers", "hand-drawn maps"], "", "The basement of city hall is kept cool and dry."),
    ("The bakery's shelves hold", ["rye loaves", "seeded rolls", "a single wheel of cheese"], "", "By noon there is not much left."),
    ("The clinic's staff includes", ["two nurses", "a dentist", "a visiting pediatrician"], "", "The valley finally has a clinic of its own."),
]


@family(fill_in=True)
def punct_series(rng, difficulty):
    """What separates the items of a list: commas, or semicolons when the items hold commas
    of their own; and whether a comma belongs before 'and' when only two things are joined."""
    kind = rng.choice({"easy": ["three", "pair", "clause"], "medium": ["three", "complex", "pair", "clause"],
                       "hard": ["three", "complex", "complex", "pair", "clause"]}[difficulty])
    if kind in ("pair", "clause"):
        first, same, new, before = rng.choice(_AND_PAIRS)
        second = same if kind == "pair" else new
        a, b = first.split()[-1], second.split()[0]
        forms = {"none": f"{a} and {b}", "before": f"{a}, and {b}", "after": f"{a} and, {b}", "both": f"{a}, and, {b}"}
        good = "none" if kind == "pair" else "before"
        why = {"none": f"'{second}' is a full clause with its own subject, so a comma goes before 'and'.",
               "before": f"'{second}' has no subject of its own; no comma separates two actions of one subject.",
               "after": "A comma never belongs right after 'and' here.", "both": "'and' is not an interruption, so it is not set off by commas."}
        right_why = ("One subject does both things, so no comma comes before 'and'." if kind == "pair" else
                     "Two full clauses are joined by a comma and 'and'.")
        correct, ds = (forms[good], f"Correct. {right_why}"), [(forms[k], why[k]) for k in forms if k != good]
        text = f"{' '.join(first.split()[:-1])} ___ {' '.join(second.split()[1:])}."
        expl = ("Look at the words after 'and'. If they have a subject of their own, two full clauses meet, and a comma goes before 'and'. "
                "If they only name a second action of the same subject, there is no comma.")
    elif kind == "complex":
        lead, items, _, before = rng.choice(_SEMI_LISTS)
        (a1, a2), (b1, b2), (c1, c2) = items
        left, right = f"{lead} {a1}, {a2}", f"{b1}, {b2}; and {c1}, {c2}."
        good, right_why = ";", "The items have commas inside them, so semicolons separate them, here as before the last one."
        why = {",": "A comma here does not match the semicolon before the last item, and it hides where one item ends.",
               ":": "A colon introduces a list; it cannot separate the items of one.", "": "Without a mark, two items run together."}
        expl = "Look at the rest of the list. Its items contain commas, and a semicolon stands before the last one, so a semicolon separates the first two as well."
        correct, ds, text = _marks(rng, left, right, good, why, right_why)
    else:
        lead, (a, b, c), tail, before = rng.choice(_SERIES)
        good, right_why = ",", "Commas separate the items of a simple list."
        why = {";": "Semicolons separate items only when the items themselves contain commas.",
               ":": "A colon introduces a list; it cannot separate the items of one.", "": "Without a mark, the first two items run together."}
        expl = "The list has three simple items. A comma separates the first from the second, just as one separates the second from the third."
        correct, ds, text = _marks(rng, f"{lead} {a}", f"{b}, and {c}{tail}.", good, why, right_why)
    if difficulty == "hard":
        text = f"{before} {text}"
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation", explanation=expl,
                 tags=["conventions", "punctuation", "series"])


# (subject, verb, the rest, a sentence that can stand before it)
_NO_COMMA = [
    ("The students who finished early", "left", "the hall quietly", "The exam was held in the old gym."),
    ("The researchers at the marine station", "measured", "the water temperature daily", "The bay has been warming for years."),
    ("A sudden change in the wind", "pushed", "the sailboat toward the rocks", "The race had barely begun."),
    ("The bakery on the corner", "sells", "pastries until noon", "The square wakes up early."),
    ("The committee that reviewed the plan", "rejected", "its original budget", "The first vote surprised everyone."),
    ("Visitors to the observatory", "can see", "four planets on a clear night", "The dome is open on Fridays."),
    ("The engineers who designed the dam", "monitored", "its sensors around the clock", "The spring floods were the first real test."),
    ("The letters discovered in the attic", "describe", "life on the frontier", "The house was built in 1840."),
    ("The mural outside the station", "shows", "the town's founding families", "The small station is worth a stop."),
    ("Everyone on the night shift", "praised", "the new schedule", "The hospital tried something new in June."),
    ("The sculptures along the waterfront", "attract", "photographers at sunset", "The harbor is busiest in the evening."),
    ("The first bus of the morning", "leaves", "the depot at five", "The route starts at the edge of town."),
    ("Whoever wins the raffle", "receives", "two tickets to the concert", "Tickets cost a dollar."),
    ("The apples from the upper orchard", "ripen", "a week earlier than the rest", "The picking begins in August."),
    ("The old map in the lobby", "marks", "the location of the original well", "The hotel is older than the town."),
    ("The violinist who joined last year", "performs", "the solo in the second movement", "The orchestra has a new star."),
    ("The ferry that leaves at dawn", "carries", "the island's mail", "The islanders count on the early boat."),
    ("A thick fog over the harbor", "delayed", "the morning crossings", "The ticket office opened to a long line."),
    ("The bakers on the early shift", "shape", "three hundred loaves before six", "The ovens are lit at two."),
    ("The marker hidden in the tall grass", "dates", "from the first survey", "The surveyors left more than a map."),
]


# (opening dependent clause, main clause, a sentence that can stand before them)
_ONE_COMMA = [
    ("When the storm finally passed", "the crew returned to the dock", "The boat had waited behind the island for two days."),
    ("Because the road had flooded", "the school opened two hours late", "It rained all night."),
    ("As the tide rose", "the divers climbed back into the boat", "The wreck can be reached only at low water."),
    ("After the last guests left", "the staff folded the chairs", "The wedding ended at midnight."),
    ("Although the trail is short", "it takes most hikers an hour", "The sign says one mile."),
    ("Once the glue has dried", "it can hold a heavy mirror", "Patience is the hardest part of the job."),
    ("If the test batch fails", "the baker starts over with new yeast", "The first loaf of the day is never sold."),
    ("While the orchestra rehearsed", "the stagehands hung the lights", "Opening day left no time to lose."),
    ("Before the museum opens", "the guards check every window", "The day starts at seven for the staff."),
    ("Since the new bridge opened", "the ferry has carried half as many cars", "The harbor is quieter than it used to be."),
    ("Until the parts arrive", "the old pump will run at half speed", "The water plant ordered a new motor."),
    ("When the whistle blew", "the players left the field", "The score was tied."),
    ("Because the soil was dry", "the seeds sprouted a week late", "The spring was warm and windless."),
    ("Although the letter was short", "the reply ran to six pages", "The two poets wrote to each other for years."),
    ("Whenever the river rises", "the farmers move their cattle uphill", "The valley floods nearly every spring."),
    ("Because the only key was lost", "the locksmith drilled out the lock", "The strongbox had not been opened since 1950."),
    ("Although the engine was cold", "it started on the first try", "The night had been the coldest of the year."),
    ("When the second bell rang", "the actors took their places", "The curtain was still down."),
    ("If the wind shifts", "the balloon crew waits another day", "The flight is planned for dawn."),
    ("As the lights dimmed", "the audience stopped talking", "The theater was full."),
    ("Unless the snow melts", "the upper trail stays closed until June", "The park opens its roads in April."),
    ("Because the map was old", "it showed a bridge that no longer exists", "The drivers had borrowed an atlas from 1962."),
    ("Although the tower leans", "engineers say that it is safe", "Visitors may climb to the top."),
    ("When the last bus had gone", "the square fell silent", "Market day ends at six."),
    ("Because the paint was still wet", "a rope kept visitors away from the door", "The hall reopened on Monday."),
    ("Before the ship sails", "the cook checks every barrel", "The voyage takes nine days."),
    ("If the berries are green", "they need another week in the sun", "The first picking is in July."),
    ("After the votes were counted", "the losing side asked for a second count", "The election was the closest in years."),
    ("Since the well ran dry", "the village has pumped its water from the lake", "The summer of 2012 changed everything."),
    ("While the bread cools", "the baker writes the day's prices on a board", "The shop opens at seven."),
    ("As the fog lifted", "a row of islands came into view", "The crew had seen nothing since dawn."),
    ("Until the new roof is finished", "the library will lend books from a tent", "The storm did more damage than expected."),
]


# (clause, a clause that goes against it, a sentence that can stand before them). A colon would promise
# an explanation, and the second clause gives none.
_TWO_CLAUSES = [
    ("The path looks level on the map", "it climbs four hundred feet in the first mile", "Read the contour lines before setting out."),
    ("The shop closed its doors in 1970", "its painted sign still hangs above the street", "Elm Street remembers its past."),
    ("The first engine was loud and slow", "the second could hardly be heard", "The inventor built two models."),
    ("The novel sold poorly at first", "a film made it famous ten years later", "Some books have to wait."),
    ("The garden needs little water", "the lawn beside it drinks all day", "The school planted cactus and sage in 2019."),
    ("The rain stopped before noon", "the field was too wet for a game", "The tournament had been planned for a year."),
    ("The letter was mailed in 1944", "it arrived in the spring of 2004", "The envelope has two postmarks."),
    ("The young cellist had never played in public", "she did not miss a note", "The soloist fell ill on the day of the concert."),
    ("The bridge was designed for horses", "trains crossed it for sixty years", "The stone arch has stood since 1790."),
    ("The soup smells of ginger and lime", "the recipe lists neither", "The cook will not explain."),
    ("The island has no doctor", "a nurse visits every second week", "Four hundred people live there."),
    ("The northern road is shorter", "most drivers take the coast", "Two roads lead to the ferry."),
    ("The actors knew their lines", "the lights failed in the second act", "Opening night was a near disaster."),
    ("The paint dries within an hour", "the varnish needs three days", "The chairs will be ready next week."),
    ("The twins look exactly alike", "their voices are easy to tell apart", "New teachers are often confused."),
    ("The early maps show a lake here", "the valley has been dry for centuries", "The travelers carried copies from 1650."),
    ("The bakery has three ovens", "only one of them works", "The morning rolls come out in small batches."),
    ("The choir rehearses in English", "it sings in nine languages", "The singers come from all over the city."),
]


@family(fill_in=True)
def punct_no_comma(rng, difficulty):
    """No mark inside subject + verb + object; a comma after an opening clause; a semicolon
    between two full clauses. The same four marks are offered every time."""
    kind = rng.choices(["core", "opening", "clauses"], weights=[5, 7, 7])[0]      # "no mark" is the shortest option
    if kind == "core":
        subj, verb, obj, before = rng.choice(_NO_COMMA)
        if len(subj) % 3 == 0:          # one place in each sentence, so that these are not half of the distinct questions
            left, right, what = subj, f"{verb} {obj}.", "the subject from its verb"
        else:
            left, right, what = f"{subj} {verb}", f"{obj}.", "the verb from the words that complete it"
        good, right_why = "", f"Nothing separates {what}."
        why = {m: f"A {n} must not separate {what}." for m, n in ((",", "comma"), (";", "semicolon"), (":", "colon"))}
        expl = f"Take away the extra words and the sentence is one simple clause. No mark may separate {what}, however long the subject is."
    elif kind == "opening":
        left, right, before = rng.choice(_ONE_COMMA)
        right += "."
        good, right_why = ",", "One comma marks the end of the opening dependent clause."
        why = {";": "A semicolon needs an independent clause on each side; the opening clause is dependent.",
               ":": "A colon must follow a complete sentence; the opening clause is not one.",
               "": "Without a comma the opening clause runs straight into the main clause."}
        expl = f"'{left}' cannot stand alone, so a comma ties it to the main clause that follows."
    else:
        left, right, before = rng.choice(_TWO_CLAUSES)
        right += "."
        good, right_why = ";", "A semicolon joins two independent clauses."
        why = {",": _SPLICE, "": _FUSED, ":": "A colon introduces a list or an explanation; the second clause here goes against the first."}
        expl = "Both parts could stand as sentences, so a semicolon joins them. A comma alone is not strong enough."
    correct, ds, text = _marks(rng, left, right, good, why, right_why)
    if difficulty != "easy":
        text = f"{before} {text}"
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
    aside = {"easy": "", "medium": "", "hard": rng.choice(["As it happens, ", "According to a recent article, "])}[difficulty]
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
        text += f" {_APPOS_CLOSE[head]}"
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation", explanation=expl,
                 tags=["conventions", "punctuation", "paired-punctuation"], est=50)


# =========================================================================== #
# PRONOUNS (case)
# =========================================================================== #
_PRON_SETS = {  # pronoun -> (subject, object, possessive before a noun, reflexive, a wrong possessive form beside the object)
    "I": ("I", "me", "my", "myself", "my"), "he": ("he", "him", "his", "himself", "his"),
    "she": ("she", "her", "her", "herself", "hers"), "we": ("we", "us", "our", "ourselves", "our"),
    "they": ("they", "them", "their", "themselves", "their"),
}


def _case_options(key, role, tested):
    """The four forms of a pronoun: (right one with its reason, the other three).

    ``role`` is "subject", "object" or "possessive"; ``tested`` is the clause with the
    pronoun alone, which lets the ear decide."""
    subj, obj, poss, refl, other = _PRON_SETS[key]
    forms = {"subject": subj, "object": obj, "possessive": poss, "reflexive": refl}
    if poss == obj:
        forms["possessive" if role != "possessive" else "object"] = other
    why = {"subject": f"'{subj}' can only be a subject, and here the pronoun is {'an object' if role == 'object' else 'the owner of what follows'}.",
           "object": f"'{forms['object']}' {'cannot be a subject' if role == 'subject' else 'cannot come before a noun to show its owner'}.",
           "possessive": f"'{forms['possessive']}' shows ownership, but nothing here is owned.",
           "reflexive": f"'{refl}' needs '{subj}' as the subject of the same clause; it is not a careful way to say '{forms[role]}'."}
    right_why = {"subject": "The pronoun is part of the subject", "object": "The pronoun is an object",
                 "possessive": "The pronoun shows who owns the noun after it"}[role]
    return (forms[role], f"Correct. {right_why}. Say it alone: '{tested}'."), [(forms[k], why[k]) for k in forms if k != role]


_PRON_OWN = [("praised", "careful sketch", "bright sculpture", ["The judges", "The curator"]), ("quoted", "first letter", "short reply", ["The editor", "The reporter"]),
             ("admired", "quick start", "strong finish", ["The coach", "The announcers"]), ("photographed", "old workshop", "new studio", ["The curator", "The reporter"]),
             ("described", "calm voice", "sharp questions", ["The reporter", "The mayor"])]
_PRON_VERBS_OBJ = ["thanked", "invited", "called", "emailed", "congratulated", "interviewed",
                   "photographed", "greeted"]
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
    """Two people joined by 'and': test the pronoun alone to hear its case."""
    role = rng.choice(["subject", "object", "possessive"])
    key = rng.choice([k for k in _PRON_SETS if (k, role) != ("they", "subject")])      # nobody writes "Noah and they"
    subj, obj, poss = _PRON_SETS[key][:3]
    name = rng.choice(NAMES)
    agent = rng.choice(_PRON_AGENTS)
    if role == "object":
        verb, time = rng.choice(_PRON_VERBS_OBJ), rng.choice(_PRON_TIMES)
        text = f"{agent} {verb} {name} and ___ {time}."
        tested = f"{agent} {verb} {obj}"
    elif role == "possessive":
        verb, one, two, agents = rng.choice(_PRON_OWN)
        agent = rng.choice(agents)
        text = f"{agent} {verb} {name}'s {one} and ___ {two}."
        tested = f"{agent} {verb} {poss} {two}"
    else:
        verb, thing = rng.choice(_PRON_SUBJ_PAIRS)
        text = f"{name} and ___ {verb} {thing} {rng.choice(['ahead of schedule', 'over the weekend', 'without any help', 'in record time'])}."
        tested = f"{cap(subj)} {verb} {thing}"
    correct, ds = _case_options(key, role, tested)
    if difficulty != "easy":
        text = rng.choice(["According to the newsletter, ", "As everyone expected, ",
                           "To nobody's surprise, "]) + soft_low(text)
    if difficulty == "hard":
        text = text + " " + rng.choice(["The local paper printed a photograph.", "The newsletter comes out on Fridays."])
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="pronouns",
                 explanation=(f"Leave out {name} and say the sentence with the pronoun alone: '{tested}'. The form that sounds right "
                              "there is right in the pair as well."),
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


@family(fill_in=True)
def pron_who_whom(rng, difficulty):
    """who / whom / whose / which: the same four choices, one context for each."""
    kind = rng.choice({"easy": ["who"] * 2 + ["whose", "which"] * 3, "medium": ["who", "whom", "whose", "which"],
                       "hard": ["who", "whom", "whose", "which", "to"]}[difficulty])
    person = rng.choice(_PERSONS)
    expl = {"who": "Look inside the clause: the pronoun does the action, so it is the subject, 'who'.",
            "whom": "Look inside the clause: it has a subject already, and the pronoun receives the action, so it is the object, 'whom'.",
            "to": "The pronoun follows the preposition 'to', so it is an object: 'whom'.",
            "whose": "The noun after the blank belongs to the person, so the word is the possessive 'whose'.",
            "which": "The noun before the comma is a thing, not a person, so the clause begins with 'which'."}[kind]
    if kind == "which":
        thing, acts = rng.choice([("the mural", ["was finished last year", "covers an entire wall"]), ("the bridge", ["took a decade to complete", "opened in 1902"]),
                                  ("the novel", ["won a national prize", "took a decade to complete"]), ("the telescope", ["sits on a remote plateau", "opened to visitors in 1902"]),
                                  ("the recipe", ["calls for rye flour", "won first prize at the fair"]), ("the ferry", ["runs only in summer", "was built in 1964"])])
        text = rng.choice(["Visitors still ask about {p}, ___ {a}.", "The article describes {p}, ___ {a}.", "Two of the photographs show {p}, ___ {a}."]).format(
            p=thing, a=rng.choice(acts))
        why = {"who": f"'who' refers to people, and {thing} is a thing.", "whom": f"'whom' refers to people, and {thing} is a thing.",
               "whose": "'whose' needs a noun after it that belongs to someone or something."}
        right = ("which", f"Correct. 'which' refers to a thing, here {thing}.")
    else:
        frame = rng.choice(["Few people know {p} to ___ {a}.", "The article names {p} to ___ {a}.", "Reporters found {p} to ___ {a}."]
                           if kind == "to" else _WHO_FRAMES)
        act = rng.choice({"who": _WHO_ACTS, "whom": _WHOM_ACTS, "whose": _WHOSE_THINGS,
                          "to": ["the letter was addressed", "the medal was given", "the team owed its success", "the lab was handed over"]}[kind])
        text = frame.format(p=person, P=cap(person), a=act)
        good = "whom" if kind == "to" else kind
        right = (good, {"who": "Correct. The pronoun is the subject of the verb that follows.",
                        "whom": "Correct. The clause already has a subject, and the pronoun is its object." if kind == "whom" else
                        "Correct. After a preposition the pronoun is an object.",
                        "whose": "Correct. The noun that follows belongs to the person."}[good])
        why = {"who": "'who' is a subject, but here the pronoun is an object." if good == "whom" else "'who' does not show ownership of the noun that follows.",
               "whom": "'whom' is an object, but here the pronoun is the subject of the verb." if good == "who" else "'whom' does not show ownership of the noun that follows.",
               "whose": "'whose' shows ownership, and nothing here is owned.", "which": "'which' refers to things, not to people."}
    return build(rng, fill(text, conv_stem(rng)), right, [(w, r) for w, r in why.items() if w != right[0]], subskill="pronouns",
                 explanation=expl, tags=["conventions", "pronouns", "relative"])


# (sentence, the word before the pair, does a full clause follow it?)
_PREP_FRAMES = [
    ("The invitation was addressed to {n} and ___", "to", False), ("The bus left without {n} and ___", "without", False),
    ("Everyone except {n} and ___ had already left", "except", False), ("The manager saved the best seats for {n} and ___", "for", False),
    ("Nobody besides {n} and ___ knew the combination", "besides", False), ("The award was shared by {n} and ___", "by", False),
    ("The bus left before {n} and ___ reached the stop", "before", True), ("Nobody ate until {n} and ___ sat down", "until", True),
    ("The lights went out after {n} and ___ had left", "after", True), ("The room was quiet when {n} and ___ came in", "when", True),
    ("The report was finished early because {n} and ___ stayed late", "because", True), ("The plan was approved while {n} and ___ were away", "while", True),
]


@family(fill_in=True)
def pron_preposition(rng, difficulty):
    """After a preposition the object form; after a conjunction the subject of a new clause;
    before a noun ("we volunteers") the form that would stand alone."""
    key = rng.choice(["I", "he", "she", "they", "we"])
    name = rng.choice(NAMES)
    if difficulty == "hard" and rng.random() < 0.35:
        group = rng.choice(["volunteers", "students", "residents", "cyclists", "musicians"])
        role = rng.choice(["subject", "object"])
        if role == "subject":
            text, tested = f"By noon ___ {group} had finished the cleanup.", "By noon we had finished the cleanup"
        else:
            text, tested = f"The mayor thanked ___ {group} for finishing the cleanup before noon.", "The mayor thanked us"
        correct, ds = _case_options("we", role, tested)
        # "our residents had finished" would be good English, so the possessive offered is "ours"
        ds = [("ours", f"'ours' stands alone; it cannot come before '{group}'.") if w == "our" else (w, why) for w, why in ds]
        expl = f"Leave out '{group}' and listen: '{tested}'. The form that works alone is right before the noun too."
    else:
        frame, word, clause = rng.choice(_PREP_FRAMES)
        text = frame.format(n=name) + "."
        role = "subject" if clause else "object"
        shown = _PRON_SETS[key][0 if clause else 1]
        rest = text.split("___")[1].strip(" .")
        tested = f"{word} {shown} {rest}" if clause else f"{word} {shown}"
        if clause and word == "while" and key == "I":
            text, tested = text.replace(" were ", " spent the week "), tested.replace(" were ", " spent the week ")
        correct, ds = _case_options(key, role, tested)
        expl = (f"Here '{word}' opens a new clause with its own verb, so the pronoun is a subject: '{tested}'." if clause else
                f"'{word}' is a preposition, and a pronoun after it is an object: '{tested}'.")
        if difficulty != "easy":
            text = rng.choice(["As it turned out, ", "In the end, ", "To nobody's surprise, "]) + low(text)
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="pronouns",
                 explanation=expl, tags=["conventions", "pronouns", "preposition"])


# Reflexive frames spell out that the subject acts on itself (no teacher, alone, "{P} own"
# mistake): with a bare "{N} taught ___ to read music", the object "him" or "her" (someone
# else) was just as grammatical as "himself". In the object frames other people act.
_REFL = [                       # with a sentence that can stand before it and one that can follow
    ("With no teacher in town, {N} taught ___ to read music from library books", "reflexive", "The church had an old piano.", "It took two winters."),
    ("Since the missed step had been {P} own mistake, {N} blamed ___ for the delay", "reflexive", "The recital began an hour late.", "Nobody else gave it a thought."),
    ("Having met the deadline on {P} own, {N} treated ___ to a day off", "reflexive", "The grant proposal ran to ninety pages.", "The beach was nearly empty."),
    ("Alone backstage, {N} quietly reminded ___ to breathe before the speech", "reflexive", "The hall was full.", "The first sentence came out perfectly."),
    ("When {N} forgot the chords, two friends showed ___ the pattern again", "object", "The band had one hour to rehearse.", "By evening nobody could tell."),
    ("{N} was late, so the others left without ___", "object", "The van was due to leave at six.", "There was another at noon."),
    ("Since {N} was new, two guards let ___ in by the side door", "object", "The museum has a strict rule about badges.", "The badge arrived that afternoon."),
    ("After {N} missed the first question, the judges gave ___ a second chance", "object", "The quiz was shown live on local television.", "The answer was Lisbon."),
    ("Although {N} was tired, ___ finished the last mile", "subject", "The course climbed three hills.", "Most of the crowd had gone home."),
    ("{N} stayed late because ___ had promised to lock up", "subject", "The library closed at nine.", "The last bus had left by then."),
    ("{N} said that ___ had seen the painting before", "subject", "The guide called the canvas a recent discovery.", "It had hung in a café for years."),
]


@family(fill_in=True)
def pron_reflexive(rng, difficulty):
    """he, him, his, himself for one named person: who acts on whom?"""
    want = rng.choices(["reflexive", "object", "subject"], weights=[5, 7, 7])[0]      # the reflexive is the longest
    frame, role, before, after = rng.choice([x for x in _REFL if x[1] == want])
    name = rng.choice([n for n in NAMES if n not in _UNISEX])
    key = pron(name)[0]
    s, o, p, r, other = _PRON_SETS[key]
    text = frame.format(N=name, P=p) + "."
    forms = {"subject": s, "object": o, "possessive": other, "reflexive": r}
    why = {"subject": f"'{s}' can only be a subject, and here the pronoun is an object.",
           "object": f"'{o}' would be someone other than {name}." if role == "reflexive" else f"'{o}' cannot be the subject of a verb.",
           "possessive": f"'{other}' shows ownership, but nothing here is owned.",
           "reflexive": f"'{r}' is right only when {name} is also the subject of the same verb." if role == "object" else f"'{r}' cannot be the subject of a verb."}
    correct = (forms[role], {"reflexive": f"Correct. {name} is both the one who acts and the one acted on, so the pronoun is '{r}'.",
                             "object": f"Correct. Other people act here, and {name} is the object: '{o}'.",
                             "subject": f"Correct. The pronoun is the subject of its own clause: '{s}'."}[role])
    if difficulty != "easy":
        text = f"{before} {text}"
    if difficulty == "hard":
        text = f"{text} {after}"
    return build(rng, fill(text, conv_stem(rng)), correct, [(forms[k], why[k]) for k in forms if k != role], subskill="pronouns",
                 explanation=(f"Find the verb and ask who does it to whom. If {name} does it to {name}, use '{r}'. If someone else does it, "
                              f"use '{o}'. If the pronoun itself is the doer, use '{s}'."),
                 tags=["conventions", "pronouns", "reflexive"])


# (first sentence, sentence with the blank, role, pronouns that fit the people named, the clause with the pronoun alone, last sentence)
_PRON_PASS = [
    ("Lena and her brother run a small bookshop near the station.", "Customers often ask Lena and ___ for recommendations", "object", ["he"],
     "Customers often ask {x}", "Both of them are happy to oblige."),
    ("The debate team traveled to the state finals in April.", "The coach praised Omar and ___ for the closing argument", "object",
     ["I", "she", "we", "they"], "The coach praised {x}", "The trophy now sits in the school lobby."),
    ("Priya and Diego restored a 1950s radio over the winter.", "By March, Diego and ___ had it playing again", "subject", ["she"],
     "By March {x} had it playing", "They sold it at the spring fair."),
    ("Theo organizes the neighborhood cleanup every spring.", "This year, Theo and ___ collected forty bags of litter", "subject",
     ["I", "she", "we"], "This year {x} collected forty bags", "The city sent a thank-you note."),
    ("Two students, Hana and Felix, mapped every tree on campus.", "The dean invited Hana and ___ to present the map to the trustees", "object", ["he"],
     "The dean invited {x}", "The map is now posted at the main gate."),
    ("Nadia and I entered the robotics contest as a team of two.", "In the final round, Nadia and ___ repaired a broken sensor in under a minute",
     "subject", ["I"], "In the final round {x} repaired a sensor", "We finished third."),
    ("Samir and his sister gave a concert in May.", "The critic admired Samir's singing and ___ piano playing", "possessive", ["she"],
     "The critic admired {x} piano playing", "The review ran on Monday."),
    ("Ivy and her cousin Jonas share a workbench.", "Visitors can tell Ivy's careful joints from ___ rough ones", "possessive", ["he"],
     "Visitors know {x} rough ones", "Both kinds hold."),
    ("My cousins and I keep bees on the roof.", "Last fall the inspector thanked my cousins and ___ for our careful records", "object", ["I"],
     "The inspector thanked {x}", "We gave her a jar of honey."),
    ("The twins and their father rebuilt the porch.", "Neighbors brought the twins and ___ lemonade", "object", ["he"],
     "Neighbors brought {x} lemonade", "The work took a week."),
    ("Amara and her uncle opened a repair shop.", "On the first day, Amara and ___ fixed nine bicycles", "subject", ["he"],
     "On the first day {x} fixed nine bicycles", "The tenth had to wait."),
    ("Victor teaches, and his wife, Elena, keeps the accounts.", "Parents trust Victor and ___ completely", "object", ["she"],
     "Parents trust {x} completely", "The school has grown every year."),
    ("Chloe and her uncle run the ferry in summer.", "In fog, passengers listen for Chloe's bell and ___ calm voice", "possessive", ["he"],
     "Passengers listen for {x} calm voice", "Nobody has ever missed the dock."),
    ("Idris and I wrote the play together.", "The director liked Idris's opening scene and ___ last act", "possessive", ["I"],
     "The director liked {x} last act", "She cut nearly everything between them."),
    ("The mayor and her deputy walk the whole route every May.", "This year the deputy and ___ found eleven broken lamps", "subject", ["she"],
     "This year {x} found eleven broken lamps", "All of them were fixed by June."),
    ("Tariq and his students dig at the old fort each summer.", "The museum gave Tariq and ___ a room for their finds", "object", ["they"],
     "The museum gave {x} a room", "It is open on Sundays."),
]


@family(fill_in=True, small_space=True)
def pron_passage(rng, difficulty):
    """Mini passage: the sentences around it say who is meant, its own clause decides the case."""
    lead, mid, role, keys, tested, close = rng.choice(_PRON_PASS)
    key = rng.choice(keys)
    form = _PRON_SETS[key][("subject", "object", "possessive").index(role)]
    correct, ds = _case_options(key, role, tested.format(x=form))
    if difficulty == "hard" and not mid.startswith(("By ", "This ", "In ", "Last ", "On ")):
        mid = rng.choice(["Not surprisingly, ", "As the local paper reported, ", "By all accounts, "]) + soft_low(mid)
    text = f"{lead} {mid}." if difficulty == "easy" else f"{lead} {mid}. {close}"
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="pronouns",
                 explanation=(f"Leave out the other person and say the clause with the pronoun alone: '{tested.format(x=form)}'. The form "
                              "that works alone is right in the pair as well."),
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
# (opening modifier, the noun it describes, three nouns it cannot describe, predicate, first
#  sentence, last sentence, something that belongs to the right noun but cannot be described
#  by the opening either). No wrong noun may stand for people ("the office worked late").
_MODIFIERS = [
    ("Walking through the old town,", "the travelers", "the cobblestones", "the photographs", "the afternoon",
     "admired the architecture", "The tour began at the harbor gate.", "They reached the cathedral by dusk.", "the travelers' cameras"),
    ("Built more than a century ago,", "the stone bridge", "the engineer", "the traffic", "the river",
     "still carries thousands of cars each day", "The river has three crossings.", "Inspectors check it every spring.", "the bridge's daily traffic"),
    ("Having studied all night,", "Maya", "the exam", "the textbook", "the classroom",
     "felt ready for the exam", "The chemistry final was scheduled for eight.", "She finished with ten minutes to spare.", "Maya's notes"),
    ("Painted a bright shade of blue,", "the corner house", "the painter", "the neighbors", "the weather",
     "stood out on the quiet street", "Every other home on the block was white.", "Visitors used it as a landmark.", "the house's address"),
    ("After finishing the marathon,", "the runner", "the medal", "the finish line", "the route",
     "could barely stand", "The course climbed two long hills.", "A volunteer handed him water.", "the runner's shoes"),
    ("Hidden beneath layers of dust,", "the manuscript", "the librarian", "the reading room", "the search",
     "had gone unread for decades", "The library's basement held forgotten boxes.", "It is now on display upstairs.", "the manuscript's author"),
    ("Excited about the discovery,", "the scientists", "the data", "the equipment", "the announcement",
     "published their findings at once", "The sensor had recorded an unexpected signal.", "Other labs rushed to confirm it.", "the scientists' report"),
    ("Carefully wrapped in paper,", "the gift", "the child", "the birthday song", "the party",
     "sat waiting on the table", "The birthday party started at noon.", "Nobody guessed what was inside.", "the gift's giver"),
    ("Running low on fuel,", "the young pilot", "the runway", "the storm", "the control tower",
     "decided to land early", "The flight had been diverted around a storm.", "The passengers never noticed.", "the pilot's map"),
    ("Translated into a dozen languages,", "the short novel", "the author", "the readers", "the prize",
     "reached readers worldwide", "The book was first printed in a run of five hundred.", "It has never gone out of print.", "the novel's author"),
    ("Worried about the deadline,", "the managing editor", "the article", "the printing press", "the front page",
     "worked late into the night", "The magazine goes to press on Thursdays.", "The issue shipped on time.", "the editor's desk"),
    ("Frozen solid after weeks of cold,", "the mountain lake", "the skater", "the shovel", "the morning",
     "was safe to walk across", "A cold front had arrived in early December.", "Children were skating by noon.", "the lake's name"),
    ("Trained for years in the studio,", "the dancer", "the routine", "the music", "the stage",
     "moved with effortless grace", "The company's new season opened in May.", "Critics singled her out.", "the dancer's costume"),
    ("Buried in the garden for centuries,", "the silver coins", "the gardener", "the museum", "the discovery",
     "gleamed when finally unearthed", "A gardener was digging a new bed.", "The coins now belong to the museum.", "the coins' new owner"),
    ("Eager to begin,", "the students", "the lesson", "the bell", "the classroom",
     "raced into the room", "The first day of the robotics course had arrived.", "The teacher could barely keep up.", "the students' backpacks"),
    ("Damaged by the flood,", "the records", "the clerk", "the weather report", "the summer",
     "had to be carefully restored", "Water rose two feet in the archive.", "The work took eighteen months.", "the records' keeper"),
    ("Covered in fresh snow,", "the empty field", "the storm", "the morning", "the forecast",
     "looked completely transformed", "The storm ended just before dawn.", "By noon the snow had melted.", "the field's price"),
    ("Sealed for a hundred years,", "the forgotten letter", "the historian", "the mail carrier", "the attic light",
     "revealed a forgotten secret", "The envelope was found in an attic trunk.", "The family had never heard the story.", "the letter's writer"),
    ("Startled by the noise,", "the deer", "the trail", "the fallen branch", "the silence",
     "bolted into the trees", "A branch snapped on the trail.", "The hikers waited quietly for a minute.", "the deer's tracks"),
    ("Printed in bold letters,", "the headline", "the editor", "the readers", "the morning",
     "caught every reader's eye", "The paper's front page was redesigned.", "Sales rose that week.", "the headline's writer"),
    ("Exhausted after the climb,", "the hikers", "the summit", "the gear", "the weather",
     "rested at the top", "The ascent took eleven hours.", "They came down the next morning.", "the hikers' tents"),
    ("Polished to a shine,", "the silver trophy", "the winner", "the speech", "the ceremony",
     "gleamed under the lights", "The awards dinner was held in the gym.", "It now sits in the lobby case.", "the trophy's history"),
    ("Lost in thought,", "the writer", "the deadline", "the clock", "the afternoon",
     "barely noticed the time", "The chapter had stalled for days.", "She finished it that night.", "the writer's lamp"),
    ("Wrapped in fog,", "the harbor", "the weather report", "the noise", "the schedule",
     "was almost invisible at dawn", "A thick fog settled overnight.", "The ferries ran late all morning.", "the harbor's history"),
    ("Soaked by the sudden downpour,", "the hikers", "the forecast", "the thunder", "the afternoon",
     "took shelter under a ledge", "The forecast had promised sun.", "The rain stopped within an hour.", "the hikers' plans"),
    ("Restored by local volunteers,", "the carousel", "the children", "the riders", "the summer",
     "reopened in June", "The carousel had sat idle for a decade.", "Lines formed on the first day.", "the carousel's first riders"),
    ("Known for her patience,", "the teacher", "the lesson", "the classroom", "the bell",
     "waited for every hand to go down", "The class was unusually restless.", "The quiet lasted the rest of the hour.", "the teacher's lesson plan"),
    ("Forged from a single piece of iron,", "the gate", "the blacksmith", "the garden", "the century",
     "has never needed repair", "The estate dates from the 1700s.", "It still swings without a sound.", "the gate's maker"),
    ("Tired of the long commute,", "Samir", "the train", "the ticket", "the schedule",
     "moved closer to the city", "The trip took ninety minutes each way.", "He now walks to work.", "Samir's apartment"),
    ("Praised by every critic,", "the slender novel", "the bookstore", "the readers", "the printing press",
     "sold out its first printing in a week", "The publisher had printed only a few thousand copies.", "A second printing followed.", "the novel's price"),
    ("Left in the sun all afternoon,", "the chocolate", "the heat", "the recipe", "the forecast",
     "melted into a puddle", "Nobody had thought to pack a cooler.", "The sandwiches survived.", "the chocolate's sweet smell"),
    ("Written in haste,", "the letter", "the clerk", "the mailbox", "the deadline",
     "contained three spelling errors", "The deadline fell on a Friday.", "The errors were caught the next morning.", "the letter's reader"),
    ("Warned about the ice,", "the drivers", "the road", "the bridge", "the night",
     "slowed to a crawl", "A cold front had arrived at dusk.", "No accidents were reported.", "the drivers' headlights"),
    ("Fed twice a day,", "the goats", "the hay", "the barn", "the winter",
     "grew fat by spring", "The hay came from the upper field.", "The kids were born in April.", "the goats' wool"),
    ("Carved from a single log,", "the slender canoe", "the carver", "the river", "the village",
     "weighs less than fifty pounds", "The log came from a fallen cedar.", "It has crossed the lake many times.", "the canoe's owner"),
    ("Alarmed by the smoke,", "the neighbors", "the fire", "the kitchen", "the toaster",
     "called the fire department", "The smoke turned out to be burnt toast.", "Everyone laughed about it later.", "the neighbors' telephone"),
    ("Delayed by fog,", "the ferries", "the lighthouse", "the harbor", "the tide",
     "ran two hours late", "A thick fog settled over the bay at dawn.", "The last boat left after dark.", "the ferries' timetable"),
    ("Hoping to attract younger readers,", "the travel magazine", "the headline", "the deadline", "the newsstand",
     "redesigned its cover", "Sales had slipped for three years.", "Subscriptions rose that fall.", "the magazine's price"),
    ("Perched on the cliff,", "the lighthouse", "the ocean", "the waves", "the storm",
     "can be seen for twenty miles", "The cliff rises three hundred feet above the surf.", "Its lamp still turns each night.", "the lighthouse's long history"),
    ("Weakened by years of flooding,", "the old pier", "the fishing season", "the tide", "the forecast",
     "was finally torn down", "The pier had stood since 1902.", "A new one opened the next summer.", "the old pier's builder"),
    ("Grateful for the rain,", "the farmers", "the fields", "the crops", "the forecast",
     "postponed the irrigation", "The spring had been the driest in decades.", "The barley recovered within weeks.", "the farmers' pumps"),
    ("Stacked to the ceiling,", "the cardboard boxes", "the movers", "the hallway", "the afternoon",
     "blocked the only window", "The archive had run out of shelf space.", "Volunteers sorted them over the winter.", "the boxes' weight"),
    ("Famous for its sourdough,", "the bakery", "the customer", "the oven", "the morning",
     "sells out by ten", "The shop has stood on Elm Street since 1962.", "Regulars arrive before the doors open.", "the bakery's front door"),
    ("Nervous before the audition,", "Chloe", "the violin", "the music stand", "the hall",
     "practiced the opening bars one more time", "The audition was held in the old concert hall.", "She won the seat.", "Chloe's violin"),
    ("Hidden by tall grass,", "the stone marker", "the survey", "the map", "the summer",
     "went unnoticed for years", "The marker dates from the first survey of the valley.", "A ranger found it last July.", "the stone marker's age"),
    ("Rebuilt after the fire,", "the red barn", "the farmer", "the horse", "the winter",
     "now has a metal roof", "Lightning struck the old barn in August.", "The horses moved back in by spring.", "the barn's insurance"),
    ("Impressed by the design,", "the three judges", "the bridge", "the drawings", "the ceremony",
     "awarded first prize to the students", "The competition drew entries from six schools.", "The bridge will be built next year.", "the judges' scores"),
]


def _mod_wrong(row, shape="{}"):
    """The wrong subjects of a row of ``_MODIFIERS``: (text, rationale) pairs."""
    mod, right, w1, w2, w3, *_, owned = row
    out = [(shape.format(w), f"'{mod[:-1]}' cannot describe {w}, so the phrase is left without its noun.") for w in (w1, w2, w3)]
    return out + [(shape.format(owned), f"The phrase describes {right}, but the subject here is '{owned.split(chr(39), 1)[1].lstrip('s ')}', "
                                        f"which only belongs to {right}.")]
_MOD_STEM = ("Which choice completes the sentence so that the introductory phrase modifies "
             "the correct noun?")


@family(fill_in=False, small_space=True)
def mod_whole_sentence(rng, difficulty):
    """Whole-sentence options; the subject after the modifier changes."""
    row = rng.choice(_MODIFIERS)
    mod, right, *_, pred, lead, close, _owned = row
    correct = (f"{mod} {right} {pred}.", f"Correct. '{mod[:-1]}' describes {right}, the noun that follows it.")
    pool = _mod_wrong(row, f"{mod} {{}} {pred}.")
    prompt = rng.choice([_MOD_STEM, "Which choice places the noun that the opening phrase describes "
                                    "directly after that phrase?"]) if difficulty == "easy" else (
        f"{lead}\n\nWhich choice gives the sentence that should come next, so that its "
        "introductory phrase modifies the correct noun?")
    return build(rng, prompt, correct, pool[3:] if difficulty == "hard" else [], pool=pool, subskill="modifiers",
                 explanation=(f"The noun right after an opening phrase is the one the phrase describes. Ask who or what was "
                              f"'{low(mod[:-1])}': {right}."),
                 tags=["conventions", "modifiers"], est=50)


@family(fill_in=True)
def mod_blank_subject(rng, difficulty):
    """The blank is the subject right after the modifier; options are nouns."""
    row = rng.choice(_MODIFIERS)
    mod, right, *_, pred, lead, close, _owned = row
    correct = (right, f"Correct. '{mod[:-1]}' describes {right}, so that noun comes right after the phrase.")
    pool = _mod_wrong(row)
    text = f"{mod} ___ {pred}."
    if difficulty == "medium" or (difficulty == "easy" and rng.random() < 0.5):
        text = f"{lead} {text}"
    elif difficulty == "hard":
        text = f"{lead} {text} {close}"
    return build(rng, fill(text, conv_stem(rng)), correct, pool[3:] if difficulty != "easy" and rng.random() < 0.5 else [], pool=pool, subskill="modifiers",
                 explanation=(f"Ask who or what the words '{low(mod[:-1])}' describe: {right}. That noun must "
                              "immediately follow the opening phrase."),
                 tags=["conventions", "modifiers", "blank-subject"], est=50)


# (phrase that describes the thing, phrase that describes the people who acted, a full clause,
#  a wrong short form; three ways to go on: with the thing as subject, with the people as
#  subject, and with a conjunction, after which only the full clause can stand)
_MOD_OPENINGS = [
    ("Built in a single year", "Having built it in a single year", "Workers built it in a single year", "Building it in one year",
     "the bridge still carries heavy trucks", "the workers named the bridge after their foreman", "and the bridge still carries heavy trucks"),
    ("Written in a single week", "Having written it in a single week", "The author wrote it in a single week", "Writing it in a week",
     "the novel reads like a long letter", "the author never changed a word of the novel", "and the novel reads like a long letter"),
    ("Delayed by fog", "Having delayed them because of fog", "Fog delayed them", "Delaying fog",
     "the ferries ran two hours late", "the harbormaster apologized to the passengers", "so the ferries ran two hours late"),
    ("Trained as a chemist", "Having trained her as a chemist", "She was trained as a chemist", "Train as a chemist",
     "Rosa treats cooking like a laboratory experiment", "the professor recommended Rosa for the job", "so Rosa treats cooking like a laboratory experiment"),
    ("Restored by volunteers", "Having restored it over the summer", "Volunteers restored it over the summer", "Restoring volunteers",
     "the old carousel reopened in June", "the volunteers took the first ride on the old carousel", "and the old carousel reopened in June"),
    ("Startled by the thunder", "Having startled them with its roar", "The thunder startled them", "Startling the thunder",
     "the horses bolted across the field", "the train slowed down until the horses were calm", "and the horses bolted across the field"),
    ("Discovered in a flea market", "Having discovered it in a flea market", "A teacher discovered it in a flea market", "Finding it at a market",
     "the painting turned out to be worth a fortune", "a teacher gave the painting to the town museum", "but the painting turned out to be worth a fortune"),
    ("Raised on a farm", "Having raised her on a farm", "She was raised on a farm", "Raise on a farm",
     "Imani was comfortable around large animals", "her parents taught Imani to handle large animals", "so Imani was comfortable around large animals"),
    ("Hidden behind a false wall", "Having hidden it behind a false wall", "The owner hid it behind a false wall", "Hiding a false wall",
     "the staircase went unnoticed for decades", "the owner never spoke of the staircase again", "and the staircase went unnoticed for decades"),
    ("Praised by every critic", "Having praised it in every review", "Every critic praised it", "Praising every critic",
     "the novel sold out in a week", "the critics gave the novel their yearly prize", "so the novel sold out in a week"),
    ("Fed twice a day", "Having fed them twice a day", "The farmer fed them twice a day", "Daily feeding",
     "the goats grew fat by spring", "the farmer was proud of how the goats had grown", "so the goats grew fat by spring"),
    ("Carved from a single log", "Having carved it from a single log", "The maker carved it from a single log", "Carving a single log",
     "the canoe weighs less than fifty pounds", "the maker signed the canoe near the bow", "and the canoe weighs less than fifty pounds"),
    ("Grounded by heavy fog", "Having grounded them because of fog", "Heavy fog grounded them", "Grounding heavy fog",
     "the planes sat on the runway until noon", "the airport closed the runway until noon", "so the planes sat on the runway until noon"),
    ("Rebuilt after the fire", "Having rebuilt it after the fire", "The farmer rebuilt it after the fire", "Rebuilding the fire",
     "the barn now has a metal roof", "the farmer gave the barn a metal roof", "and the barn now has a metal roof"),
    ("Impressed by the design", "Having impressed them with the design", "The design impressed them", "Impressing the design",
     "the judges awarded first prize to the students", "the students won first prize from the judges", "so the judges awarded first prize to the students"),
    ("Chosen from two hundred entries", "Having chosen it from two hundred entries", "The jury chose it from two hundred entries", "Choosing two hundred entries",
     "the poster will hang in every station", "the jury sent the poster to every station", "and the poster will hang in every station"),
    ("Printed on blue paper", "Having printed them on blue paper", "The club printed them on blue paper", "Printing blue paper",
     "the tickets were easy to spot", "the club could tell its tickets from the copies", "so the tickets were easy to spot"),
    ("Tuned before every concert", "Having tuned it before every concert", "She tuned it before every concert", "Tuning every concert",
     "the piano kept its warm sound", "the pianist knew the piano's every fault", "so the piano kept its warm sound"),
]


@family(fill_in=True)
def mod_opening_phrase(rng, difficulty):
    """Options are openings; the words after the comma decide which one fits: a phrase that
    describes the thing, a phrase that describes the people, or a full clause."""
    thing, people, clause, brief, *rests = rng.choice(_MOD_OPENINGS)
    k = rng.randrange(3)
    good = (thing, people, clause)[k]
    rest = rests[k]
    words = rest.split()
    subj = " ".join(words[:2]) if words[0] in ("the", "a", "her") else words[0]
    conj = words[0]
    if k == 2:
        subj = " ".join(words[1:3]) if words[1] == "the" else words[1]
        why = {thing: f"'{conj}' joins two full clauses, and this phrase is not one.", people: f"'{conj}' joins two full clauses, and this phrase is not one.",
               brief: "This is neither a clause nor a sensible phrase."}
        right_why = f"Correct. '{conj}' joins two full clauses, so the opening must have a subject and a verb of its own."
        expl = f"Look at the word after the comma. '{conj}' joins one full clause to another, so the sentence must open with a full clause, not with a phrase."
    else:
        why = {thing: f"These words describe something that was acted on, but the subject after the comma, {subj}, did the acting.",
               people: f"This says that {subj} did something to someone or something else, so the phrase describes the wrong noun.",
               clause: "This is a full clause, and a comma alone cannot join it to the next one.",
               brief: f"Set beside '{subj}', these words say something that makes no sense."}
        right_why = f"Correct. The phrase describes {subj}, the noun right after the comma."
        expl = f"An opening phrase describes the noun that comes right after the comma. Here that noun is '{subj}'. Try each phrase beside it."
    text = f"___, {rest}."
    return build(rng, fill(text, conv_stem(rng)), (good, right_why), [(t, why[t]) for t in (thing, people, clause, brief) if t != good],
                 subskill="modifiers", explanation=expl,
                 tags=["conventions", "modifiers", "opening-phrase"], est=50)


# (correct sentence, three sentences with the phrase in the wrong place, each with what it says)
_MOD_MISPLACED = [
    ("The chef served the guests a cake covered in chocolate.", [
        ("The chef served the guests covered in chocolate a cake.", "This covers the guests in chocolate."),
        ("Covered in chocolate, the chef served the guests a cake.", "The opening phrase describes the noun after the comma, so this covers the chef in chocolate."),
        ("The chef, covered in chocolate, served the guests a cake.", "The words between the commas describe the chef, not the cake."),
    ]),
    ("Wearing a bright scarf, the guide led the group through the market.", [
        ("The guide led the group through the market wearing a bright scarf.", "The phrase follows 'the market', so the market seems to wear the scarf."),
        ("The guide led the group through a market that was wearing a bright scarf.", "This says outright that the market wore the scarf."),
        ("Wearing a bright scarf, the market was where the guide led the group.", "The noun after the comma is 'the market', and a market wears no scarf."),
    ]),
    ("Inside the atlas, the librarian found a letter written in 1880.", [
        ("The librarian, written in 1880, found a letter inside the atlas.", "The words between the commas say that the librarian was written in 1880."),
        ("Written in 1880, the librarian found a letter inside the atlas.", "The opening phrase describes 'the librarian', the noun after the comma."),
        ("The librarian found a letter inside, written in 1880, the atlas.", "The phrase cuts 'inside' off from 'the atlas' and seems to give the date of the atlas."),
    ]),
    ("Tessa sold the bicycle with the flat tire to a neighbor.", [
        ("Tessa sold the bicycle to a neighbor with the flat tire.", "The phrase follows 'a neighbor', so the neighbor seems to have the flat tire."),
        ("With the flat tire, Tessa sold the bicycle to a neighbor.", "The opening phrase goes with 'Tessa', as if the tire were hers and not the bicycle's."),
        ("Tessa, with the flat tire, sold the bicycle to a neighbor.", "The words between the commas describe Tessa, not the bicycle."),
    ]),
    ("The museum displayed a vase that was nearly three thousand years old.", [
        ("The museum, nearly three thousand years old, displayed a vase.", "This gives the age of the museum."),
        ("Nearly three thousand years old, the museum displayed a vase.", "The opening phrase describes 'the museum', the noun after the comma."),
        ("The museum displayed, nearly three thousand years old, a vase.", "The phrase cuts the verb off from its object and could describe the museum."),
    ]),
    ("The farmer sold the tractor, which no longer ran, for scrap.", [
        ("The farmer, which no longer ran, sold the tractor for scrap.", "The clause follows 'the farmer', so it is the farmer that no longer ran."),
        ("No longer running, the farmer sold the tractor for scrap.", "The opening phrase describes 'the farmer', the noun after the comma."),
        ("The farmer sold the tractor for scrap, which no longer ran.", "The clause follows 'scrap', and it was the tractor that no longer ran."),
    ]),
    ("Humming softly, Chloe finished the painting in a single afternoon.", [
        ("Chloe finished the painting humming softly in a single afternoon.", "The phrase follows 'the painting', so the painting seems to hum."),
        ("Chloe finished the painting in a single afternoon, which was humming softly.", "The clause follows 'afternoon', and an afternoon does not hum."),
        ("Humming softly, the painting was finished by Chloe in a single afternoon.", "The noun after the comma is 'the painting', and it was Chloe who hummed."),
    ]),
    ("The guide showed us a cave with ancient drawings on its walls.", [
        ("With ancient drawings on its walls, the guide showed us a cave.", "The opening phrase goes with 'the guide', the noun after the comma."),
        ("The guide, with ancient drawings on its walls, showed us a cave.", "The words between the commas describe the guide, who has no walls."),
        ("The guide showed us, with ancient drawings on its walls, a cave.", "The phrase cuts 'showed us' off from 'a cave' and has no noun before it to describe."),
    ]),
    ("From the bridge above, Ravi photographed a heron standing in the shallow water.", [
        ("Standing in the shallow water, Ravi's camera caught a heron from the bridge above.", "The noun after the comma is 'camera', so the camera stands in the water."),
        ("Standing in the shallow water, the bridge above gave Ravi a view of a heron.", "The noun after the comma is 'the bridge', and it was the heron that stood in the water."),
        ("Ravi photographed, standing in the shallow water, a heron from the bridge above.", "The phrase describes Ravi, who was on the bridge, not in the water."),
    ]),
    ("Nina gave the puppy that had been shivering a warm blanket.", [
        ("Nina gave the puppy a warm blanket that had been shivering.", "The clause follows 'blanket', so the blanket shivers."),
        ("Shivering, a warm blanket was given to the puppy by Nina.", "The noun after the comma is 'blanket', so the blanket shivers."),
        ("Nina gave, that had been shivering, the puppy a warm blanket.", "The clause stands before the noun that it describes, and it cuts the verb off from its objects."),
    ]),
    ("Covered in frost, the windshield took Diego ten minutes to clear.", [
        ("Covered in frost, Diego took ten minutes to clear the windshield.", "The noun after the comma is 'Diego', so Diego is covered in frost."),
        ("Diego, covered in frost, took ten minutes to clear the windshield.", "The words between the commas describe Diego, not the windshield."),
        ("Covered in frost, ten minutes were needed by Diego to clear the windshield.", "The noun after the comma is 'minutes', and minutes gather no frost."),
    ]),
    ("The students handed the teacher essays stapled at the corner.", [
        ("The students handed the teacher stapled at the corner essays.", "The phrase follows 'the teacher', so the teacher seems to be stapled."),
        ("Stapled at the corner, the students handed the teacher essays.", "The opening phrase describes 'the students', the noun after the comma."),
        ("The students, stapled at the corner, handed the teacher essays.", "The words between the commas describe the students, not the essays."),
    ]),
]


@family(fill_in=False, small_space=True)
def mod_misplaced(rng, difficulty):
    """Misplaced modifiers inside the sentence; options are whole sentences."""
    good, ds = rng.choice(_MOD_MISPLACED)
    correct = (good, "Correct. Every modifier sits next to the word it describes.")
    stem = rng.choice(["Which choice places every modifier so that the sentence's meaning is clear?",
                       "In which choice is the sentence free of misplaced modifiers?"])
    return build(rng, stem, correct, ds, subskill="modifiers",
                 explanation=("Place each descriptive phrase directly beside the word it "
                              "describes; a phrase that drifts attaches to the wrong noun."),
                 tags=["conventions", "modifiers", "misplaced"], est=55)


@family(fill_in=True)
def mod_passage(rng, difficulty):
    """Three-sentence passage; the main clause after an opening phrase is missing."""
    row = rng.choice(_MODIFIERS)
    mod, right, *_, pred, lead, close, _owned = row
    correct = (f"{right} {pred}", f"Correct. '{mod[:-1]}' describes {right}, which follows it directly.")
    pool = _mod_wrong(row, f"{{}} {pred}")
    text = f"{lead} {mod} ___. {close}" if not (difficulty == "easy" and rng.random() < 0.5) else f"{lead} {mod} ___."
    return build(rng, fill(text, conv_stem(rng)), correct, pool[3:] if difficulty != "easy" and rng.random() < 0.5 else [], pool=pool, subskill="modifiers",
                 explanation=(f"Read the opening phrase and ask who or what it describes: {right}. That noun "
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
    # contrast: the second idea goes against the first, and is no result, example or further point of the same kind
    ("The new policy promised faster service.", "wait times grew longer in the first month.", "contrast"),
    ("The committee expected the plan to save money.", "costs rose in the first quarter.", "contrast"),
    ("Most planets in the system are rocky.", "the outermost one is a gas giant.", "contrast"),
    ("The argument seemed convincing at first.", "nobody in the room changed sides.", "contrast"),
    ("Bees are vital pollinators for many crops.", "farmers have done little to protect them.", "contrast"),
    ("The startup struggled to find customers early on.", "it became profitable within three years.", "contrast"),
    ("Glass can be recycled almost indefinitely.", "recycling rates remain surprisingly low.", "contrast"),
    ("The species looks fragile.", "it survives in some of the harshest deserts.", "contrast"),
    ("Critics praised the film's visuals.", "they found the plot thin.", "contrast"),
    ("The bakery doubled its staff.", "lines at the counter grew even longer.", "contrast"),
    ("The theory explained the early results.", "it failed to predict the later ones.", "contrast"),
    ("The lecture was long and technical.", "nobody in the audience left early.", "contrast"),
    ("The author writes for adults.", "her latest book delights children.", "contrast"),
    ("The plan looked promising on paper.", "it collapsed at the first real test.", "contrast"),
    ("The tunnel shortens the drive by an hour.", "most trucks keep using the mountain road.", "contrast"),
    ("The robot's arm jammed in the first round.", "the team finished in the top ten.", "contrast"),
    ("The lighthouse was automated decades ago.", "its lens is cleaned by hand every spring.", "contrast"),
    ("The orchestra rehearsed the finale a dozen times.", "two of the players missed their entrance.", "contrast"),
    ("The mill had made a profit for forty years.", "its owners closed it in 1983.", "contrast"),
    ("The new filter removes nearly all the sediment.", "the water tastes faintly of iron.", "contrast"),
    # cause: the second idea follows from the first
    ("Sea otters eat large numbers of sea urchins.", "kelp forests thrive where otters are present.", "cause"),
    ("Some metals expand significantly when heated.", "bridges are built with expansion joints.", "cause"),
    ("The recipe calls for very ripe bananas.", "the loaf turns out moist and naturally sweet.", "cause"),
    ("The museum lacked space for its collection.", "it opened a second gallery downtown.", "cause"),
    ("The team practiced the play for weeks.", "they carried it out perfectly in the final.", "cause"),
    ("The drought reduced the harvest.", "food prices climbed across the region.", "cause"),
    ("The bridge was closed for repairs.", "commuters had to take a long detour.", "cause"),
    ("The city installed hundreds of new bike lanes.", "cycling rose by nearly forty percent.", "cause"),
    ("The factory switched to solar power.", "its emissions fell dramatically.", "cause"),
    ("The heat wave bleached most of the reef's coral.", "dive shops that depended on the reef lost much of their business.", "cause"),
    ("The river rose above its banks.", "nearby roads were closed for days.", "cause"),
    ("The vaccine reached remote villages.", "infection rates there dropped sharply.", "cause"),
    ("The hikers underestimated the trail.", "they reached the peak hours late.", "cause"),
    ("The clinic added evening hours in March.", "fewer patients now visit the emergency room.", "cause"),
    ("The bakery's rye loaf sold out by noon.", "the owners doubled the batch the next day.", "cause"),
    ("The archive's letters were scanned last year.", "researchers in three countries have already cited them.", "cause"),
    ("The telescope's mirror was replaced in 2021.", "it can now detect far fainter galaxies.", "cause"),
    ("The ferry company added a third boat.", "weekend crossings carry twice as many bicycles.", "cause"),
    # addition: a second fact that points the same way, true at the same time as the first
    ("The new alloy weighs half as much as steel.", "it does not rust.", "addition"),
    ("The app is simple to use.", "it is free for students.", "addition"),
    ("The factory pays the highest wages in the county.", "it gives its workers free lunches.", "addition"),
    ("The old theater has a leaking roof.", "its wiring is unsafe.", "addition"),
    ("The path is too steep for wheelchairs.", "it is covered with loose gravel.", "addition"),
    ("The glacier has lost a mile of its length since 1950.", "it is two hundred feet thinner than it was.", "addition"),
    ("The library lends out musical instruments.", "it offers free lessons on most of them.", "addition"),
    ("The witness could not describe the car.", "she was unsure of the date.", "addition"),
    ("The apartment is close to the station.", "its rent is the lowest on the street.", "addition"),
    ("The beetle's shell is hard enough to turn a needle.", "its colors warn birds that it is poisonous.", "addition"),
    # example: one case of the general statement before it
    ("Renewable energy use has grown quickly.", "wind farms make nearly three times as much electricity as they did in 2015.", "example"),
    ("Many desert plants store water in their stems.", "a cactus can be as much as 90 percent water.", "example"),
    ("Kite festivals draw crowds in many coastal towns.", "the one in Harlan fills every hotel.", "example"),
    ("Some animals change color with the season.", "the snowshoe hare turns white in winter.", "example"),
    ("Many everyday words began as names of places.", "'jeans' comes from the French name for Genoa.", "example"),
    ("Several of the town's street names recall its old trades.", "Tanner Street once held four leather workshops.", "example"),
    ("The museum's visitors ask surprising questions.", "one asked whether the mammoth had been friendly.", "example"),
    ("The new rules changed small details of daily life.", "shops could no longer open before nine.", "example"),
    # sequence: the next event in a story
    ("The volunteers cleared the trail of debris.", "they repaired the wooden footbridge.", "sequence"),
    ("The professor outlined the theory on the board.", "she tested it with a simple experiment.", "sequence"),
    ("The lecture covered the basics of the method.", "the class moved to the lab to try it out.", "sequence"),
    ("The farmers sowed the lower field with wheat.", "they put up a fence to keep out the deer.", "sequence"),
    ("The choir warmed up backstage.", "they walked out to perform.", "sequence"),
    ("The choir auditioned new members in September.", "it added a second rehearsal night.", "sequence"),
    ("The potter centered the clay on the wheel.", "she opened a hole in the middle with her thumbs.", "sequence"),
    ("The surveyors measured the valley floor.", "they climbed the ridge to fix the last two points.", "sequence"),
]


def _trans_item(rng, items, at=2):
    """One item, its relation (field ``at``) drawn first: with contrasts in half the items, a word
    of contrast was the best guess whatever the sentences said."""
    rel = rng.choice(sorted({x[at] for x in items}))
    return rng.choice([x for x in items if x[at] == rel])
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


_TRANS_LINK = {
    "contrast": "goes against what the first one leads the reader to expect", "cause": "tells what followed from the first one",
    "addition": "adds another fact that points the same way", "example": "gives one case of what the first one says in general",
    "sequence": "tells what happened next",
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
    s1, s2, rel = _trans_item(rng, _TRANS_ITEMS)
    word = rng.choice(_TRANS_BANK[rel])
    used = {word.lower()}
    ds = _trans_distractors(rng, rel, difficulty, used, right=word)
    correct = (word, f"Correct. The second sentence {_TRANS_LINK[rel]}, and '{word}' signals that.")
    text = f"{s1} ___, {s2}"
    return build(rng, fill(text, rng.choice(_TRANS_STEMS)), correct, ds,
                 subskill="logical_transitions", qtype="multiple_choice",
                 explanation=f"Read both sentences without the transition. The second one {_TRANS_LINK[rel]}, so the word must signal {_TRANS_REL_NAMES[rel]}.",
                 tags=["expression", "transitions"], est=50)


@family(fill_in=True)
def trans_opener(rng, difficulty):
    """Options carry their comma ('However,'); blank opens the second sentence."""
    s1, s2, rel = _trans_item(rng, _TRANS_ITEMS)
    word = rng.choice(_TRANS_BANK[rel])
    used = {word.lower()}
    ds = _trans_distractors(rng, rel, difficulty, used, fmt=lambda w: f"{w},", right=word)
    correct = (f"{word},", f"Correct. The second part {_TRANS_LINK[rel]}, and '{word}' signals that.")
    if difficulty != "easy":
        # semicolon version: options are lowercase
        ds = [(low(t), r) for t, r in ds]
        correct = (low(correct[0]), correct[1])
        text = f"{s1[:-1]}; ___ {s2}"
    else:
        text = f"{s1} ___ {s2}"
    return build(rng, fill(text, rng.choice(_TRANS_STEMS[:2])), correct, ds,
                 subskill="logical_transitions", qtype="multiple_choice",
                 explanation=f"Read the two parts without the transition. The second one {_TRANS_LINK[rel]}, so the word must signal {_TRANS_REL_NAMES[rel]}.",
                 tags=["expression", "transitions", "opener"], est=50)


@family(fill_in=False)
def trans_sentence_options(rng, difficulty):
    """Whole-sentence options: the same second sentence with different transitions."""
    s1, s2, rel = _trans_item(rng, _TRANS_ITEMS)
    word = rng.choice(_TRANS_BANK[rel])
    used = {word.lower()}
    ds = _trans_distractors(rng, rel, difficulty, used, fmt=lambda w: f"{w}, {s2}")
    correct = (f"{word}, {s2}", f"Correct. The sentence {_TRANS_LINK[rel]}, and '{word}' signals that.")
    prompt = (f"{s1}\n\nWhich choice most logically follows the sentence above?")
    return build(rng, prompt, correct, ds, subskill="logical_transitions", qtype="multiple_choice",
                 explanation=f"The next sentence {_TRANS_LINK[rel]}, so only a word that signals {_TRANS_REL_NAMES[rel]} fits.",
                 tags=["expression", "transitions", "sentence-options"], est=55)


# (lead, s1, s2, relation, close) coherent 3-4 sentence passages
_TRANS_PASS = [
    ("For decades, the harbor town relied on a single cannery.", "The cannery closed in 2003.",
     "the town had to find a new way to make a living.", "cause", "Today its old warehouses hold cafés and repair shops."),
    ("Desert tortoises spend most of the year underground.", "Their burrows stay cool even in July.",
     "many other animals shelter in the burrows during the hottest months.", "cause", "Biologists call the tortoise an engineer of its ecosystem."),
    ("The school's garden began as a single raised bed.", "Students added a bed each spring.",
     "the garden now supplies the cafeteria with salad greens.", "cause", "A greenhouse is planned for next year."),
    ("Lichens grow on bare rock where little else survives.", "They release acids that slowly break the rock apart.",
     "they help create the first thin layer of soil on new ground.", "cause", "Mosses and grasses follow within a few decades."),
    ("Many migrating birds travel at night.", "Bright city lights can draw them off course.",
     "several cities now dim their skylines during peak migration.", "cause", "Volunteers count the birds that pass."),
    ("Vanilla comes from the pod of an orchid.", "Outside its native range, the orchid has no natural pollinator.",
     "farmers must pollinate each flower by hand.", "cause", "This is one reason real vanilla is so expensive."),
    ("Octopuses have no bones.", "Their bodies can squeeze through any gap wider than their beaks.",
     "aquarium keepers must seal even the smallest openings in a tank.", "cause", "Escapes still happen from time to time."),
    ("Early radio operators had to learn Morse code.", "The code is slow by modern standards.",
     "it can be sent with almost any equipment, even a flashlight.", "contrast", "Amateur operators still practice it today."),
    ("The city's oldest bridge was built for horse carts.", "Engineers reinforced it twice last century.",
     "heavy trucks are banned from crossing it.", "contrast", "A second bridge now carries most freight."),
    ("The clock tower's mechanism dates from 1884.", "Its worn gears must be wound by hand twice a week.",
     "the old mechanism keeps time to within a few seconds a month.", "contrast", "A volunteer has climbed the stairs to wind it for thirty years."),
    ("Venice was built on wooden posts driven into mud.", "Wood left in damp ground usually rots.",
     "the posts have held for centuries because the mud keeps air away from them.", "contrast", "Engineers still study them."),
    ("The town's weekly newspaper lost half its advertisers in two years.", "The owner expected to close it by spring.",
     "a group of readers bought the paper and now runs it as a nonprofit.", "contrast", "It has since hired two reporters."),
    ("The old mill stopped grinding grain in 1950.", "For years its owners planned to tear it down.",
     "the building now houses a library and a small theater.", "contrast", "Its water wheel still turns on festival days."),
    ("The desert looks empty at noon.", "A visitor might think that nothing lives there.",
     "the ground is busy with foxes, owls, and mice after dark.", "contrast", "Researchers do much of their fieldwork at night."),
    ("Amara's grandmother kept bees behind the house.", "Amara helped with the harvest each August.",
     "she started a hive of her own at fourteen.", "sequence", "She now sells honey at the Saturday market."),
    ("The library's photograph archive was nearly lost in a flood.", "Volunteers dried each print by hand.",
     "they scanned every image so the collection could be viewed online.", "sequence", "The digital archive now receives thousands of visits a month."),
    ("Rosa wanted to learn woodworking.", "She spent a winter building a simple bench from scrap pine.",
     "she moved on to a rocking chair that took her most of a year.", "sequence", "Both pieces now sit on her porch."),
    ("The road over the pass was built in stages.", "The first crew cut down the trees in the spring of 1931.",
     "a second crew blasted a shelf into the cliff.", "sequence", "The first cars crossed two years later."),
    ("The new stadium was designed to save water.", "The field is planted with grass that needs little rain.",
     "every faucet in the building shuts itself off.", "addition", "Water use is half that of the old stadium."),
    ("The abbey's cheese is hard to copy.", "The milk comes from a single herd that grazes on the hill.",
     "the cellar walls carry a mold found nowhere else in the valley.", "addition", "Several dairies have tried and given up."),
    ("The committee had two objections to the site.", "The soil was too soft for a tall building.",
     "the only road to it floods every spring.", "addition", "A second site was chosen in May."),
    ("Bamboo is a grass, but builders treat it like timber.", "Its stalks bear heavy loads without breaking.",
     "a new crop is ready to cut within a few years.", "addition", "Whole scaffolds are made of it."),
    ("Some tools have hardly changed since ancient times.", "Their shape was right from the beginning.",
     "a modern sewing needle looks much like one made of bone thousands of years ago.", "example", "Only the material is different."),
    ("The town's old buildings have found new uses.", "Few of them stand empty.",
     "the former fire station is now a school of dance.", "example", "Its brass pole is still in place."),
    ("Weather can change the course of a battle.", "Generals have often planned for everything except rain.",
     "deep mud slowed the French knights at Agincourt in 1415.", "example", "The smaller English army won the day."),
]


@family(fill_in=True, small_space=True)
def trans_passage(rng, difficulty):
    """Multi-sentence passage with the transition blank in the middle."""
    lead, s1, s2, rel, close = _trans_item(rng, _TRANS_PASS, at=3)
    word = rng.choice(_TRANS_BANK[rel])
    used = {word.lower()}
    ds = _trans_distractors(rng, rel, difficulty, used, right=word)
    correct = (word, f"Correct. The sentence after the blank {_TRANS_LINK[rel]}, and '{word}' signals that.")
    text = f"{lead} {s1} ___, {s2}" if difficulty == "easy" else f"{lead} {s1} ___, {s2} {close}"
    return build(rng, fill(text, rng.choice(_TRANS_STEMS)), correct, ds,
                 subskill="logical_transitions", qtype="multiple_choice",
                 explanation=(f"Compare the sentences on either side of the blank. The second one {_TRANS_LINK[rel]}, so the word must signal "
                              f"{_TRANS_REL_NAMES[rel]}."),
                 tags=["expression", "transitions", "passage"], est=60)


# (opening of a process, a step, what comes next, how the two are linked, last sentence)
_TRANS_PROCESS = [
    ("To press flowers, lay the blooms between sheets of paper.", "set a heavy book on top for two weeks.", "sequence", "Finally, mount the dried flowers on card stock."),
    ("To aim the telescope, point it at a bright star.", "adjust the focus until the star is a sharp point.", "sequence", "Finally, lock the mount in place."),
    ("Before a performance, the choir warms up with scales.", "it sings the opening number once.", "sequence", "Finally, the singers file onto the stage."),
    ("To make the dye, boil the onion skins for an hour.", "strain out the skins and add the wool.", "sequence", "Finally, rinse the wool in cold water."),
    ("When the alarm sounds, the crew secures the hatches.", "it checks the radio.", "sequence", "Finally, it reports to the bridge."),
    ("To reset the router, unplug it for thirty seconds.", "plug it back in and wait for the lights.", "sequence", "Finally, reconnect each device."),
    ("To build the kite, cut two thin spars from bamboo.", "tie them into a cross and stretch paper over the frame.", "sequence", "Finally, attach the line and a long tail."),
    ("At the start of each shift, the baker feeds the sourdough starter.", "she mixes the first batch of dough.", "sequence", "Finally, she lights the ovens."),
    ("The dough must rest in a cold room overnight.", "it rises slowly and gains more flavor.", "cause", "It is shaped at dawn and baked by six."),
    ("The kiln stays shut for a full day after the fire goes out.", "the pots cool slowly and do not crack.", "cause", "They are lifted out with bare hands the next evening."),
    ("The seeds are soaked in warm water before planting.", "their hard shells soften, and the shoots break through sooner.", "cause", "The first leaves appear in about a week."),
    ("The printer locks each line of type tightly in a frame.", "the letters cannot shift under the press.", "cause", "A single frame can print a thousand sheets."),
    ("The cheese is turned by hand every morning.", "it dries evenly on both sides.", "cause", "After sixty days it is ready to sell."),
    ("The nets are dyed dark green.", "the fish do not see them in deep water.", "cause", "The dye has to be renewed every spring."),
    ("Most cooks salt the water for pasta.", "this one adds no salt at all.", "contrast", "The sauce, she says, has enough for both."),
    ("The manual says to let the glue dry overnight.", "it holds firmly after an hour.", "contrast", "The old carpenters never waited."),
    ("The first coat of paint looks thin and streaky.", "it is the one that makes the others last.", "contrast", "A good painter never skips it."),
    ("The recipe calls for a hot oven.", "the loaves brown better at a low heat.", "contrast", "Bake them for an hour and a half."),
    ("Every step of the work can now be done by machine.", "the workshop still cuts each spoon by hand.", "contrast", "Two carvers finish about thirty a day."),
    ("The guide tells beginners to follow the marked route.", "nearly all of them leave it before the first hour is up.", "contrast", "The rangers keep extra lamps at the hut."),
]


@family(fill_in=True, small_space=True)
def trans_sequence(rng, difficulty):
    """How something is done: is the second statement the next step, a result, or a surprise?"""
    # "Next" before "Finally" is an easy question, so the hard tier asks for results and surprises only
    a, b, rel, close = _trans_item(rng, [x for x in _TRANS_PROCESS if difficulty != "hard" or x[2] != "sequence"])
    words = {"sequence": ["Next", "Then", "After that", "Afterward"], "cause": ["As a result", "Thus", "Consequently", "For this reason"],
             "contrast": ["However", "Still", "Even so", "Nevertheless"]}
    others = {"sequence": ["contrast", "cause"], "cause": ["contrast"], "contrast": ["cause", "sequence"]}[rel]
    link = {"sequence": "names the next step", "cause": "tells what the step brings about", "contrast": "goes against what the first one leads the reader to expect"}
    word = rng.choice(words[rel])
    notes = [(w, f"'{w}' signals {_TRANS_REL_NAMES[r]}, but the second sentence {link[rel]}.") for r in others for w in words[r]]
    extra = {"For example": "'For example' would make this one case of the sentence before, and it is not.",
             "In other words": "'In other words' promises the same idea again, and this is a new one.",
             "Instead": "'Instead' would mean that this happens in place of the first step.",
             "Meanwhile": "'Meanwhile' would make two things happen side by side, and nothing in the text says so."}
    if rel != "sequence":
        del extra["Instead"]
    pool = notes + [(w, n) for w, n in extra.items() if not (difficulty == "easy" and w == "Meanwhile")]
    must = [rng.choice(notes)]
    text = f"{a} ___, {b} {close}"
    return build(rng, fill(text, rng.choice(_TRANS_STEMS[1:])), (word, f"Correct. The second sentence {link[rel]}, and '{word}' signals that."), must,
                 pool=[p for p in pool if p[0] != must[0][0]], subskill="logical_transitions", qtype="multiple_choice",
                 explanation=(f"Ask what the second sentence does. Here it {link[rel]}, so the word must signal {_TRANS_REL_NAMES[rel]}."),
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
        lead = a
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
        text = f"{_BND_LEAD[lead]} {text}"
    if difficulty == "hard":
        text += f" {_BND_CLOSE[lead]}"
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
#  sentence that is already complete, the phrase that may follow it, "ing" or "which",
#  a sentence that can stand before either, one that can stand after)
_BND_FRAG = [
    ("After the committee had reviewed the budget for a week,", "it approved the plan without changes", "approved the plan without changes",
     "The committee voted on the budget last night,", "approving the plan without changes", "ing",
     "The town will have new sidewalks.", "Work begins in the fall."),
    ("Because the lighthouse stood on a high bluff,", "it guided ships for a century", "guided ships for a century",
     "The town is proud of its lighthouse,", "which guided ships for a century", "which",
     "Sailors knew this coast by one light.", "It was switched off in 1961."),
    ("When the magazine wanted younger readers,", "it redesigned its cover", "redesigned its cover",
     "The magazine made one last change before the anniversary,", "redesigning its cover", "ing",
     "Sales had been falling for years.", "The first new issue sold out."),
    ("Because the farmers had lost a month to the flood,", "they waited until June to plant", "waited until June to plant",
     "The farmers lost a month to the flood,", "waiting until June to plant", "ing",
     "The river rose in April and covered the lower fields.", "The corn was late but good."),
    ("Although the harbor was wrapped in fog,", "it stayed open all morning", "stayed open all morning",
     "The captain steered by sound toward the harbor,", "which stayed open all morning", "which",
     "The ferry was due at nine.", "The passengers were twenty minutes late."),
    ("Once the painters had finished the mural,", "they held a small ceremony", "held a small ceremony",
     "The painters thanked the city in May,", "holding a small ceremony", "ing",
     "The wall beside the station is bright again.", "The mayor brought flowers."),
    ("Since Rosa was trained as a chemist,", "she treats cooking like an experiment", "treats cooking like an experiment",
     "Rosa brings her chemistry training to the kitchen,", "treating cooking like an experiment", "ing",
     "The new chef has an unusual background.", "Every ingredient is weighed twice."),
    ("While the audience could hear the orchestra tuning,", "it waited in silence", "waited in silence",
     "The audience sat down without a word,", "waiting in silence", "ing",
     "The concert began ten minutes late.", "Then the lights went down."),
    ("Although the painting came from a flea market,", "it turned out to be worth a fortune", "turned out to be worth a fortune",
     "A teacher paid ten dollars for the painting,", "which turned out to be worth a fortune", "which",
     "The canvas showed two boats at anchor.", "Today it hangs in a museum."),
    ("Because the storm moved faster than expected,", "it soaked the whole parade", "soaked the whole parade",
     "Nobody had expected the storm,", "which soaked the whole parade", "which",
     "The Founders' Day crowd had come without umbrellas.", "The band played on anyway."),
    ("When the last visitors had left the island,", "it fell silent again", "fell silent again",
     "At dusk the last visitors left the island,", "which fell silent again", "which",
     "The season ended on a Sunday.", "The next boat would come in April."),
    ("After the mill had stood empty for a decade,", "it opened as a theater", "opened as a theater",
     "The town spent a decade on the old mill,", "which opened as a theater", "which",
     "The brick building by the river has a new life.", "The first play drew a full house."),
    ("Before the curators opened the gallery,", "they dimmed the lights", "dimmed the lights",
     "The curators changed the look of the gallery,", "dimming the lights", "ing",
     "The old drawings fade easily.", "Visitors were asked not to use a flash."),
    ("Although the hikers were exhausted,", "they cheered at the summit", "cheered at the summit",
     "The hikers reached the top at noon,", "cheering at the summit", "ing",
     "The climb had taken nine hours.", "Then they had to walk back down."),
]


_ING = {"approved": "approving", "guided": "guiding", "redesigned": "redesigning", "waited": "waiting", "stayed": "staying",
        "held": "holding", "treats": "treating", "turned": "turning", "soaked": "soaking", "fell": "falling", "opened": "opening",
        "dimmed": "dimming", "cheered": "cheering"}


@family(fill_in=True)
def bnd_fragment_clause(rng, difficulty):
    """After an opening phrase the sentence still needs a main clause; after a complete
    clause and a comma, a second main clause would be a splice."""
    opening, main, bare, whole, follow, how, before, after = rng.choice(_BND_FRAG)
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
        text = f"{before} {text}"
    if difficulty == "hard":
        text = f"{text} {after}"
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
# (amount, tail, what it is, times); an amount taken as one whole is singular.
_SVA_QTY = [
    ("Twenty dollars", "a fair price for the tour", "amount of money", "nt"),
    ("Three hours", "the usual wait at the clinic", "span of time", "nt"),
    ("Five miles", "the length of the parade route", "distance", "nt"),
    ("Ten percent of the budget", "set aside for repairs", "share", "pnt"),
    ("Six weeks", "the usual wait for a permit", "span of time", "pnt"),
    ("Forty acres", "enough land for the orchard", "area", "nt"),
    ("Half a ton of gravel", "needed for the path", "quantity", "pt"),
    ("Thirty minutes", "plenty of time to reach the gate", "span of time", "pnt"),
    ("Two hundred pages", "a lot to read in one night", "quantity", "p"),
    ("Fifteen dollars", "the usual fee for the ferry", "amount of money", "nt"),
    ("Three quarters of the orchard", "planted with apples", "share", "pnt"),
    ("Sixty feet", "the legal limit for a new tower", "height", "nt"),
]
# Amounts that are counted one by one: plural, so that the singular is not right every time.
_SVA_QTY_PL = [
    ("Twenty silver dollars", "on display in the lobby case", "separate coins", "pnt"),
    ("Three dozen lanterns", "needed for the parade", "separate lanterns", "pnt"),
    ("Two hundred pages of the diary", "missing from the archive", "separate pages", "pnt"),
    ("Ten percent of the seats", "reserved for students", "seats that can be counted", "pnt"),
    ("Three quarters of the apples", "shipped north by rail", "apples that can be counted", "pnt"),
    ("Half of the houses", "heated with wood", "houses that can be counted", "pnt"),
    ("Forty of the acres", "planted with wheat", "separate acres", "pnt"),
    ("Two thirds of the farms", "run by families", "farms that can be counted", "pnt"),
    ("Nine of the old wells", "safe to drink from", "separate wells", "pnt"),
    ("A dozen of the shops", "open on Sundays", "separate shops", "pnt"),
    ("Most of the shutters", "painted green", "shutters that can be counted", "pnt"),
    ("Sixty of the letters", "still unopened", "separate letters", "pnt"),
]


# A title or a name that looks plural, with something that can be true of it now or was once.
_SVA_TITLES = [
    ("'Tales of the Harbor'", "out of print"),
    ("'The Gardeners'", "the author's best-known play"),
    ("The Hollow Hills", "a village of two hundred people"),
    ("'Notes on Weather'", "assigned in every section of the course"),
    ("Mathematics", "taught at eight in the morning"),
    ("'Letters from the Mill'", "available in most libraries"),
    ("'Bridges of the North'", "the museum's most popular exhibit"),
    ("The United Islands", "home to fewer than a thousand people"),
    ("'The Three Lanterns'", "performed every spring by the drama club"),
    ("Economics", "taught in the oldest building on campus"),
]


@family(fill_in=True)
def sva_quantity(rng, difficulty):
    """Amounts and titles take singular verbs; things counted one by one take plural ones."""
    plural = rng.random() < 0.5
    if plural:
        subj, tail, kind, times = rng.choice(_SVA_QTY_PL)
        rule = f"'{subj}' names {kind}, so it takes a plural verb"
    elif difficulty == "easy" or rng.random() < 0.6:
        subj, tail, kind, times = rng.choice([x for x in _SVA_QTY if difficulty != "hard" or "t" in x[3]])
        rule = f"'{subj}' names one {kind}, so it takes a singular verb"
    else:
        (subj, tail), times = rng.choice(_SVA_TITLES), "nt"         # "is" is the shortest option, "was" is not
        rule = f"{subj} is a single title or name even though it looks plural, so the verb is singular"
    cue = None
    sentence = f"{subj} ___ {tail}."
    kinds = _kinds(times)
    if difficulty == "hard":
        kinds, cue = rng.choice([(("now",), "As things stand today"), (("then",), "Thirty years ago"),
                                 (("then",), "In my grandmother's day")][0 if "n" in times else 1:])
        sentence = f"{cue}, {low(sentence)}"
    text, correct, ds, pool, when = _agree(rng, sentence, plural, _BE, kinds=kinds, cue=cue)
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="subject_verb_agreement",
                 explanation=f"{cap(rule)}.{when}", tags=["conventions", "agreement", "quantity-title"])


_SVA_GERUND = [
    # (gerund phrase, plural noun in it, verb, rest of the sentence, times)
    ("Running marathons", "marathons", "require", "months of training", "pn"),
    ("Collecting old maps", "maps", "remain", "her favorite pastime", "pns"),
    ("Restoring antique clocks", "clocks", "demand", "patience and a steady hand", "p"),
    ("Reading the letters aloud", "letters", "bring", "the history to life", "p"),
    ("Counting the nests", "nests", "take", "up most of the morning", "pnt"),
    ("Mapping the sea caves", "caves", "be", "the expedition's main goal", "pnt"),
    ("Baking the festival loaves", "loaves", "begin", "before dawn", "pn"),
    ("Grading the essays", "essays", "keep", "the teachers busy on weekends", "pnts"),
    ("Photographing the migrating cranes", "cranes", "be", "harder than it looks", "p"),
    ("Repairing the stone walls", "walls", "cost", "the county a small fortune", "pnts"),
    ("Translating the diaries", "diaries", "take", "up most of the team's time", "pnts"),
    ("Feeding the goats", "goats", "fill", "the first hour of the day", "pnt"),
    ("Sorting the donated books", "books", "keep", "six volunteers busy", "pnts"),
    ("Tuning the organ's pipes", "pipes", "require", "a specialist from the city", "pn"),
    ("Painting the lighthouses", "lighthouses", "cost", "more than the county can spare", "pn"),
    ("Growing tomatoes", "tomatoes", "take", "more water than most people think", "p"),
]
# The contrast case: the -ing phrase only describes a plural noun, which is the subject.
_SVA_ING_NOUN = [
    ("Runners preparing for a marathon", "runners", "need", "months of training", "p"),
    ("Volunteers counting the nests", "volunteers", "camp", "on the marsh", "pnts"),
    ("Divers mapping the sea caves", "divers", "carry", "two lights each", "pnts"),
    ("Bakers shaping the festival loaves", "bakers", "begin", "before dawn", "pn"),
    ("Teachers grading the final essay", "teachers", "work", "through the weekend", "pnt"),
    ("Masons repairing the stone wall", "masons", "charge", "by the hour", "pnts"),
    ("Students translating the diary", "students", "meet", "in the archive on Fridays", "pnts"),
    ("Farmers replanting the hillside", "farmers", "prefer", "native grasses", "pn"),
    ("Workers sorting the donated books", "workers", "sit", "at long tables", "pnt"),
]


@family(fill_in=True)
def sva_gerund(rng, difficulty):
    """A gerund phrase is a singular subject, whatever plural noun it contains; a plural
    noun described by an -ing phrase is still plural."""
    plural = rng.random() < 0.33        # the plural verb is often the shortest option
    ger, bait, base, tail, times = rng.choice(_SVA_ING_NOUN if plural else _SVA_GERUND)
    if plural:
        rule = (f"the subject is the plural noun '{bait}'; the -ing phrase only says which {bait} are meant")
    else:
        rule = (f"the subject is the whole activity '{low(ger)}', which is one thing; '{bait}' is only part of it")
    mid = {"easy": "", "medium": f", {rng.choice(_ASIDES_MED)},", "hard": f", {rng.choice(_ASIDES_HARD)},"}[difficulty]
    text, correct, ds, pool, when = _agree(rng, f"{ger}{mid} ___ {tail}.", plural, _BE if base == "be" else _forms(base),
                                           kinds=_kinds(times))
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="subject_verb_agreement",
                 explanation=("An activity named by an -ing phrase is one thing and takes a singular verb. When the "
                              f"-ing phrase only describes a noun, the verb agrees with that noun. Here {rule}.{when}"),
                 tags=["conventions", "agreement", "gerund-subject"])


@family(fill_in=True)
def sva_either_or(rng, difficulty):
    """either...or / neither...nor / not only...but also: agree with the nearer subject."""
    a, b, (base, tail, times) = _sva_pair(rng)
    pair = rng.choice({"easy": ["either", "neither"], "medium": ["either", "neither", "not only"],
                       "hard": ["either", "neither", "not only"]}[difficulty])
    near_plural = rng.random() < 0.45
    first, second = (a, b) if near_plural else (b, a)
    subj = {"either": f"Either {first} or {second}", "neither": f"Neither {first} nor {second}",
            "not only": f"Not only {first} but also {second}"}[pair]
    if difficulty == "hard":
        subj += f", {rng.choice(_ASIDES_MED)},"
    text, correct, ds, pool, when = _agree(rng, f"{subj} ___ {tail}.", near_plural, _forms(base), kinds=_kinds(times))
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="subject_verb_agreement",
                 explanation=(f"With '{pair}...', the verb agrees with the subject nearer to it "
                              f"('{second.split()[-1]}'), which is {'plural' if near_plural else 'singular'}: "
                              f"'{correct[0]}'.{when}"),
                 tags=["conventions", "agreement", "proximity-rule"])


# =========================================================================== #
# v2.1 ADDITIONS — PUNCTUATION
# =========================================================================== #


# (lead, items, a full clause that announces them, a sentence that can stand before either)
_SEMI_LISTS = [
    ("The tour stops in", [("Lyon", "France"), ("Turin", "Italy"), ("Basel", "Switzerland")], "The tour has three stops",
     "The band leaves on the first of May."),
    ("The panel includes", [("Lena Marsh", "a marine biologist"), ("Omar Haddad", "an architect"), ("Priya Sen", "a historian")], "The panel has three members",
     "The debate is open to the public."),
    ("The orchestra will perform in", [("Portland", "Maine"), ("Austin", "Texas"), ("Boise", "Idaho")], "The orchestra will play in three cities",
     "The autumn schedule is out."),
    ("The judges were", [("Rosa Ibarra", "a chef"), ("Victor Lane", "a baker"), ("Hana Sato", "a food writer")], "The contest had three judges",
     "The baking contest drew forty entries."),
    ("The expedition visited", [("Tromsø", "Norway"), ("Nuuk", "Greenland"), ("Reykjavík", "Iceland")], "The expedition visited three northern cities",
     "The ship left Bergen in June."),
    ("The grant funds", [("new microscopes", "ordered in May"), ("a visiting lecturer", "arriving in fall"), ("two internships", "starting in June")], "The grant pays for three things",
     "The science department had good news in May."),
    ("The festival honored", [("Mateo Ruiz", "a sculptor"), ("Wren Adler", "a poet"), ("Idris Bello", "a filmmaker")], "The festival honored three artists",
     "The closing ceremony was short."),
    ("The relay passed through", [("Dover", "Delaware"), ("Salem", "Oregon"), ("Helena", "Montana")], "The relay passed through three state capitals",
     "The runners needed nineteen days."),
    ("The museum acquired", [("a map", "drawn in 1790"), ("a ledger", "kept by the first mayor"), ("a quilt", "sewn by mill workers")], "The museum acquired three objects",
     "The spring auction went well."),
    ("The crew included", [("Chloe Park", "the navigator"), ("Felix Moreau", "the cook"), ("Nadia Rahman", "the medic")], "The boat had a crew of three",
     "The boat left at dawn."),
]


@family(fill_in=True, small_space=True)
def punct_semicolon_list(rng, difficulty):
    """Items that contain commas are separated by semicolons; the comma inside an item stays."""
    lead, items, whole, before = rng.choice(_SEMI_LISTS)
    (a1, a2), (b1, b2), (c1, c2) = items
    kind = rng.choice(["between", "inside", "plain", "announced", "open"] if difficulty != "hard" else ["between", "last", "inside", "announced", "open"])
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
    elif kind in ("announced", "open"):
        left, right = whole if kind == "announced" else lead, f"{a1}, {a2}; {b1}, {b2}; and {c1}, {c2}."
        last = left.split()[-1]
        good, right_why = (":", "A complete clause announces the list, so a colon introduces it.") if kind == "announced" else \
            ("", f"The words up to '{last}' are not complete without the list, so no mark comes between them.")
        why = {",": "A comma cannot introduce a list." if kind == "announced" else f"No comma goes between '{last}' and what completes it.",
               ";": "The semicolons in this sentence separate the items; none belongs before the first one.",
               ":": f"A colon must follow a complete clause, and the words up to '{last}' are not one.",
               "": "With no mark, the announcement runs straight into the list."}
    else:
        left, right = f"{lead} {a1}", f"{b1}, and {c1}."
        good, right_why = ",", "These items have no commas inside them, so commas separate them."
        why = {";": "Semicolons separate items only when the items themselves contain commas.", ":": colon, "": "Without a mark, two items run together."}
    correct, ds, text = _marks(rng, left, right, good, why, right_why)
    if difficulty != "easy":
        text = f"{before} {text}"
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation",
                 explanation=("Find where each item begins and ends. When items have commas inside them, semicolons separate one item from the "
                              "next, and the commas stay inside the items. A colon comes before a list only after a complete clause."),
                 tags=["conventions", "punctuation", "semicolon-list"], est=55)


_DASH_PAREN = [
    ("The three founders", "Lena, Omar, and Priya", "met in a college chemistry lab", "Today the company employs ninety people."),
    ("Two of the bridges", "the oldest and the longest", "closed for repairs last spring", "The others stayed open."),
    ("The main ingredients", "flour, butter, and sea salt", "cost almost nothing", "The oven costs a good deal more."),
    ("Several instruments", "a cello, two violins, and a harp", "were donated to the school", "A retired teacher tunes them for free."),
    ("The winning entries", "a mural, a short film, and a poem", "will tour the county", "The tour starts in April."),
    ("The three largest towns", "Harlan, Weston, and Mill Creek", "share a single hospital", "A second one has been promised."),
    ("Four of the volunteers", "Tessa, Bruno, Esme, and Gavin", "stayed until midnight", "The last chairs were stacked at one."),
    ("The oldest trees", "two oaks, an elm, and a beech", "predate the village", "One was struck by lightning in 1911."),
    ("The band's instruments", "a fiddle, a banjo, and an upright bass", "fit in one small van", "The drummer takes the train."),
    ("Several crops", "barley, oats, and rye", "survived the late frost", "The corn did not."),
    ("Three of the paintings", "the harbor scene, the portrait, and the storm", "were sold at auction", "The buyer has not been named."),
    ("The island's exports", "wool, honey, and smoked fish", "travel by ferry twice a week", "The boat brings back flour and mail."),
    ("Two of the letters", "the first and the last", "were never answered", "The rest came back by return mail."),
    ("The winter vegetables", "leeks, kale, and turnips", "are sold from a shed by the road", "Payment goes into a tin box."),
    ("The four seasons of the garden", "bulbs, roses, asters, and bare branches", "are painted on the wall", "The artist worked from photographs."),
    ("Three of the languages", "Spanish, Hmong, and Somali", "are taught after school", "The fourth is taught online."),
    ("The night shift's regulars", "two nurses, a baker, and a cab driver", "meet at the diner at five", "The cook knows every order."),
    ("Several old tools", "a plane, two chisels, and a brace", "hang above the workbench", "The plane still cuts cleanly."),
]


@family(fill_in=True, small_space=True)
def punct_dash_paren(rng, difficulty):
    """An interrupting list needs a matched pair of dashes or parentheses.

    A pair of commas around the list is never shown or asked for: many guides call that less clear
    rather than wrong ("The oldest trees, two oaks, an elm, and a beech, predate the
    village"). See docs/fact-checks/v320-grammar.md."""
    head, inner, pred, after = rng.choice(_DASH_PAREN)
    # A dash with its spaces is the longest of the marks. Each row is asked with dashes on one side
    # only and with parentheses on both, so that even in a bank that keeps every distinct question
    # once the longest option is right in about a third.
    mark, side = rng.choice([(" —", ("open", "close")[len(head + inner) % 2]), (")", "open"), (")", "close")])
    text, correct, ds, expl = _pair_marks(rng, head, inner, pred, [mark], side)
    if difficulty == "hard":
        text = f"{text} {after}"
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation", explanation=expl,
                 tags=["conventions", "punctuation", "dash-paren"], est=50)


# (title used like part of the name, the same person described by a phrase of its own, rest of the
#  sentence, a sentence after it); then the title at the end of an opening phrase: (first words, main
#  clause, a sentence before, a sentence after)
_TITLES = [
    ("Marine biologist", "A marine biologist from Maine", "has mapped the reef twice", "A third survey is planned.",
     ("After a talk with", "the town closed the reef to anchors", "The coral was in poor health.", "Divers have already seen new growth.")),
    ("Landscape architect", "A landscape architect from Oregon", "designed the riverside park", "The benches face the water.",
     ("With help from", "the school turned its parking lot into a garden", "Nobody misses the asphalt.", "The sunflowers are taller than the fence.")),
    ("Jazz pianist", "A jazz pianist from the valley", "opened the festival", "The hall was full by seven.",
     ("With help from", "the choir recorded its first album", "The singers had performed for forty years.", "It has sold four hundred copies.")),
    ("Documentary filmmaker", "A documentary filmmaker from Chicago", "spent a year on the island", "The film has no narrator.",
     ("With help from", "the students finished their film", "The project took all winter.", "It runs for eleven minutes.")),
    ("Volcano expert", "An expert on volcanoes", "led the first expedition", "Nobody was hurt.",
     ("After a talk with", "the hikers changed their route", "The mountain had been rumbling for a week.", "The summit would have to wait.")),
    ("Children's author", "The author of nine books for children", "visited the school in May", "The line for autographs was long.",
     ("After a visit from", "the library ran out of picture books", "Reading is popular again.", "More are on order.")),
    ("Retired judge", "A judge who retired last spring", "will chair the committee", "The first meeting is in June.",
     ("After a talk with", "the two neighbors settled their dispute", "The fence had stood a foot too far east.", "They now share a gate.")),
    ("Textile historian", "A historian of textiles", "dated the quilt to 1840", "The thread was the clue.",
     ("With help from", "the quilters copied a pattern from 1840", "The guild meets on Thursdays.", "Each square takes a month to sew.")),
    ("Chess champion", "The state's youngest chess champion", "gives free lessons on Saturdays", "No experience is needed.",
     ("After a lesson with", "the whole class wanted to play", "The boards had sat unused for years.", "Two of the students can now beat their teacher.")),
    ("Bridge engineer", "The engineer in charge of the bridge", "warned the council in 2015", "Nothing was done for years.",
     ("After a warning from", "the county closed the bridge", "The cracks had grown since spring.", "Repairs will take a year.")),
    ("Pastry chef", "A pastry chef from Lyon", "teaches the evening class", "The croissants are the hardest part.",
     ("Thanks to", "the café sells out by nine", "There is often a line before sunrise.", "The almond tarts go first.")),
    ("Local historian", "A retired postman with a love of history", "found the letters in an attic", "The oldest is from 1862.",
     ("Thanks to", "the letters were saved", "The attic was about to be cleared.", "They are now in the town archive.")),
]
_LAST_NAMES = ["Marsh", "Haddad", "Sen", "Ibarra", "Lane", "Sato", "Ruiz", "Adler", "Bello", "Park", "Moreau", "Rahman", "Okafor", "Lindqvist"]


@family(fill_in=True)
def punct_title_name(rng, difficulty):
    """No commas between a title and a name ("marine biologist Lena Marsh"); a pair around a
    name that is added to a full phrase ("A marine biologist from Maine, Lena Marsh, ...")."""
    title, phrase, rest, close, (first, main, before, after) = rng.choice(_TITLES)
    name = f"{rng.choice(NAMES)} {rng.choice(_LAST_NAMES)}"
    kind = rng.choices(["phrase", "title", "opening"], weights=[27, 28, 45])[0]
    lead = phrase if kind == "phrase" else title
    if kind == "opening":           # the title and name end an opening phrase, and one comma closes that
        lead, rest, close = f"{first} {low(title)}", main, after
    if difficulty != "easy":
        lead = f"{before} {lead}" if kind == "opening" else (
            f"{rng.choice(['According to the program,', 'As the newspaper reported,', 'As the newsletter noted,'])} {low(lead)}")
    a, (b, *_), z = lead.split()[-1], name.split(), rest.split()[0]
    whole = {"none": f"{a} {name} {z}", "both": f"{a}, {name}, {z}", "first": f"{a}, {name} {z}", "last": f"{a} {name}, {z}"}
    good = {"title": "none", "phrase": "both", "opening": "last"}[kind]
    why = {"none": f"The words '{name}' are added to a phrase that is already complete, so they need a comma on each side.",
           "both": f"'{low(title)}' works as a title, part of the name, so no comma divides them.",
           "first": "One comma alone opens an interruption that is never closed." if kind == "phrase" else "No comma divides a title from the name.",
           "last": "One comma alone separates the subject from its verb."}
    if kind == "opening":
        why["none"] = "Without a comma the opening phrase runs into the main clause."
    correct = (whole[good], f"Correct. A title that comes straight before a name is part of it, so there are no commas." if kind == "title" else
               "Correct. The added words are set off by a comma on each side." if kind == "phrase" else
               "Correct. No comma divides the title from the name; the one after the name closes the opening phrase.")
    text = f"{' '.join(lead.split()[:-1])} ___ {' '.join(rest.split()[1:])}.".strip()
    if difficulty == "hard":
        text += f" {close}"
    return build(rng, fill(text, conv_stem(rng)), correct, [(whole[k], why[k]) for k in whole if k != good], subskill="punctuation",
                 explanation=("A title without 'a' or 'the' belongs to the name: no commas. When a full noun phrase already names the person, "
                              "the second one is extra information and takes a comma on each side. An opening phrase ends with a comma of its own."),
                 tags=["conventions", "punctuation", "title-and-name"], est=50)


# =========================================================================== #
# v2.1 ADDITIONS — PRONOUNS
# =========================================================================== #
# (first clause, rest of the second one, point of view). The verbs after the blank fit every
# person, so agreement does not give the answer away.
_SHIFT = [                      # with a sentence that can stand before it and one that can follow
    ("If one wants to master the cello,", "must practice every day", "one", "The teacher is strict.", "Talent alone is not enough."),
    ("If one reads the manual carefully,", "will find the answer on the first page", "one", "The new printer is easier than it looks.", "The drawings help too."),
    ("Once one has tasted the rye loaf,", "will not go back to white bread", "one", "The bakery deserves its fame.", "The crust alone is worth the trip."),
    ("When one volunteers at the shelter,", "must learn patience quickly", "one", "The dogs arrive frightened.", "The work is worth it."),
    ("If one studies the tide tables,", "can predict the best time to launch", "one", "Kayakers here carry a small blue book.", "The wind is harder to guess."),
    ("Once one has learned the knots,", "will never forget them", "one", "Every sailor starts with a short piece of rope.", "The hands remember."),
    ("When you reach the summit,", "can see three states", "you", "The last mile of the trail is steep.", "On hazy days there are only two."),
    ("When you plant tomatoes too early,", "might lose them to frost", "you", "April is still cold in this valley.", "A sheet of plastic helps."),
    ("When you enter the archive,", "must sign the register", "you", "The oldest papers in town are kept here.", "Bags stay at the front desk."),
    ("If you want the best seats,", "should arrive an hour early", "you", "The outdoor concerts are free.", "A blanket is useful."),
    ("When you taste the rye loaf,", "will see why the line is so long", "you", "There is a crowd outside the bakery by eight.", "The cinnamon rolls are good too."),
    ("When we crossed the pass,", "could see the whole valley", "we", "The fog lifted at last.", "The village looked like a toy."),
    ("Because we had missed the last ferry,", "spent the night on the island", "we", "The wedding ran late.", "The inn had two rooms left."),
    ("When we opened the trunk,", "found a stack of old letters", "we", "The attic had not been cleaned in years.", "The oldest was from 1911."),
    ("Although we had studied the map,", "took the wrong turn twice", "we", "The drive should have taken an hour.", "It took four."),
    ("Once we had learned the song,", "sang it at every campfire", "we", "The counselor knew only one round.", "By August the birds knew it too."),
    ("When visitors arrive after noon,", "will find the gates locked", "they", "The garden closes early in winter.", "A sign by the road gives the hours."),
    ("If students miss the deadline,", "will forfeit the deposit", "they", "The trip must be paid for by Friday.", "The office makes no exceptions."),
    ("Once the hikers reach the ridge,", "can see the whole valley", "they", "The forest path is dark and close.", "It is a good place for lunch."),
    ("If travelers miss the last ferry,", "must stay the night on the island", "they", "There is no bridge to the mainland.", "The inn keeps two rooms free."),
    ("When new members sign the book,", "will receive a key to the workshop", "they", "The woodworking club is growing.", "The tools stay in the building."),
    ("When I drive through the valley,", "can smell the orchards for miles", "I", "The county road is at its best in September.", "The cider stands open at ten."),
    ("Because I had planned ahead,", "lost no time during the storm", "I", "The power went out at seven.", "The lanterns were already filled."),
    ("Once I had learned to sail,", "went out in every kind of weather", "I", "The lake is calm only in the morning.", "The boat was small but steady."),
    ("If I miss the early train,", "must wait two hours for the next one", "I", "The village has one station and few trains.", "The waiting room is cold."),
    ("If a visitor arrives after closing,", "will find the gates locked", "he or she", "The castle keeps short hours.", "The guard goes home at five."),
    ("Once a person has learned to sail,", "will never forget the feel of the wind", "he or she", "Some skills stay in the body.", "The same is true of riding a bicycle."),
]
# Never offer "they" beside "he or she": singular "they" is standard for "a visitor", so
# both would be right. Nor "one" beside "he or she", "we" or "they", where a general "one"
# can be defended, nor "they" beside "one".
_SHIFT_WRONG = {"one": ["you", "I", "we"], "you": ["one", "I", "we", "they", "he or she"], "we": ["you", "I", "they"], "they": ["you", "I", "we"],
                "I": ["you", "we", "one", "they", "he or she"], "he or she": ["you", "I", "we"]}


@family(fill_in=True)
def pron_shift(rng, difficulty):
    """Keep the point of view consistent (one / you / we / they / I)."""
    lead, pred, right, before, after = rng.choice(_SHIFT)
    who = {"he or she": "one unnamed person", "they": "a group of other people"}.get(right, f"'{right}'")
    note = {"you": "'you' turns to the reader", "one": "'one' speaks of people in general", "they": "'they' brings in other people",
            "we": "'we' brings in the writer and others", "I": "'I' brings in the writer alone",
            "he or she": "'he or she' brings in one other person"}
    left_out = rng.choice(["they", "he or she"])
    pool = [(w, f"{note[w]}, but the first part of the sentence is about {who}.") for w in _SHIFT_WRONG[right] if w != left_out or right == "we"]
    text = f"{lead} ___ {pred}."
    if difficulty != "easy":
        text = f"{before} {text}"
    if difficulty == "hard":
        text = f"{text} {after}"
    # "When we opened the trunk, I found ..." is good English and still the first person, so beside
    # "we" and "I" the question has to say what it asks: the same people from beginning to end.
    stem = rng.choice(["Which choice keeps the whole sentence about the same person or people?",
                       "Which choice completes the sentence so that it stays with the same person or people?"] if right in ("we", "I") else
                      ["Which choice keeps the point of view of the first part of the sentence?",
                       "Which choice completes the sentence without a shift in point of view?"])
    return build(rng, fill(text, stem), (right, f"Correct. The first part is about {who}, and '{right}' keeps that point of view."), [], pool=pool,
                 subskill="pronouns",
                 explanation=(f"A sentence keeps one point of view. This one begins with {who}, so the second part uses '{right}' and does not "
                              "turn to someone else halfway."),
                 tags=["conventions", "pronouns", "shift"])


# Form 1. (two clauses, noun phrase that sums them up, its noun, plural?, what it did)
_VAGUE = [
    ("The ferry was canceled and the road flooded", "a combination", "combination", False,
     "stranded the island for two days"),
    ("The company cut prices and doubled its staff", "two moves", "moves", True, "paid off within a year"),
    ("The orchestra lost its conductor and its hall in the same month", "two blows", "blows", True,
     "nearly ended the season"),
    ("The river rose and the levee held", "an outcome", "outcome", False, "surprised the engineers"),
    ("The bakery raised its prices and shortened its hours", "two changes", "changes", True, "cost it several regulars"),
    ("The team practiced in silence for a week", "an experiment", "experiment", False, "pleased the coach"),
    ("The library closed on Mondays and opened later on Saturdays", "a schedule", "schedule", False,
     "confused many patrons"),
    ("The storm toppled the old oak and spared the barn", "a result", "result", False, "still puzzles the farmer"),
    ("The clinic added evening hours and hired two nurses", "two steps", "steps", True, "cut waiting times in half"),
    ("The mural was finished a week early and under budget", "a finish", "finish", False, "delighted the council"),
    ("The glacier retreated and the valley greened", "a shift", "shift", False, "puzzled the first surveyors"),
    ("The team lost its first six games and then won nine straight", "a turnaround", "turnaround", False,
     "stunned the league"),
    ("The museum lowered its fee and stayed open until nine", "two decisions", "decisions", True,
     "doubled its evening crowd"),
    ("The printer jammed and the backup had no ink", "a pair of failures", "failures", True,
     "delayed the program by an hour"),
    ("The town rerouted trucks and planted trees along Main Street", "two improvements", "improvements", True,
     "brought shoppers back"),
    ("The guide forgot the map and took the wrong fork", "two mistakes", "mistakes", True, "added four miles to the hike"),
]
# (sentence with two nouns, clause after the blank, the noun meant, the other one, sentence that settles it)
_VAGUE_TWO = [
    ("The truck clipped the gate on its way into the yard, and", "had to be replaced", "the gate", "the truck", "The truck had only a scratch."),
    ("The kite struck the lantern as it fell, and", "was torn beyond repair", "the kite", "the lantern", "The lantern was not even dented."),
    ("When the canoe hit the dock,", "cracked along one side", "the canoe", "the dock", "The dock showed no mark at all."),
    ("The ladder fell against the window, but", "did not break", "the window", "the ladder", "The ladder lost two rungs."),
    ("The new pump was joined to the old pipe, and by morning", "was leaking", "the old pipe", "the new pump", "The pump itself was dry."),
    ("The clock stood beside the mirror until", "was sold", "the clock", "the mirror", "The mirror is still in the hall."),
    ("The ferry passed the tanker just before", "ran aground", "the tanker", "the ferry", "The ferry docked on time."),
    ("The letter had been hidden inside the atlas, so", "was found first", "the atlas", "the letter", "The letter slipped out a week later."),
    ("The piano arrived on the same truck as the stage curtain, but", "was too wide for the door", "the piano", "the curtain", "The curtain was hung that night."),
    ("The bridge replaced a wooden crossing, and", "washed out twice in its first ten years", "the crossing", "the bridge", "The bridge has never closed."),
    ("The sculpture stood next to the fountain until", "had to be moved indoors", "the sculpture", "the fountain", "The fountain still runs all summer."),
    ("The seedling was planted beside the old oak, but", "blew down in the first storm", "the oak", "the seedling", "The seedling is now thirty feet tall."),
]


@family(fill_in=True)
def pron_vague(rng, difficulty):
    """A pronoun needs one clear noun. Two forms: sum up two events with a noun that fits the
    grammar of the sentence; name which of two things is meant. No option begins with a broad
    'which', which many editors accept."""
    stem = conv_stem(rng)
    if rng.random() < 0.48:
        lead, phrase, noun, plural, tail = rng.choice(_VAGUE)
        it, this = ("they", "these") if plural else ("it", "this")
        full = rng.random() < 0.5          # a new clause after a semicolon, or a phrase after a comma
        named, clause = f"{phrase} that {tail}", f"{this} {noun} {tail}"
        text = f"{lead}{';' if full else ','} ___."
        if difficulty != "easy":
            text = rng.choice(["Last winter, ", "In 2019, ", "That spring, "]) + low(text)
        if difficulty == "hard":
            text = text + " " + rng.choice(["The local paper ran a story about it.", "People still bring it up."])
        if full:
            correct = (clause, f"Correct. '{cap(this)} {noun}' names the idea, and the words form a full clause after the semicolon.")
            ds = [(named, "After a semicolon there must be a full clause; this is only a noun with a description."),
                  (f"{it} {tail}", f"'{it}' has no one noun to refer to: it could be either event, or both."),
                  (f"{this} {tail}", f"'{this}' alone does not say what is meant; it needs a noun after it.")]
        else:
            correct = (named, f"Correct. '{cap(phrase)}' names the idea, and 'that' ties the rest to it, so the sentence keeps one main clause.")
            ds = [(clause, "The noun is clear, but this is a full sentence, so the comma before it makes a splice."),
                  (f"{it} {tail}", f"'{it}' has no one noun to refer to, and the comma joins two sentences."),
                  (f"{this} {tail}", f"'{this}' has no one noun to refer to, and the comma joins two sentences.")]
        expl = ("When a pronoun would have to stand for a whole idea, name the idea with a noun. Then look at the mark before the blank: a "
                "semicolon needs a full clause after it, and a comma must not have one.")
        if full:
            stem = "Which choice completes the text with a clear reference and in keeping with the conventions of Standard English?"
    else:
        lead, clause, meant, other, settle = rng.choice(_VAGUE_TWO)
        stem = rng.choice(["Which choice leaves no doubt about what the text means?", "Which choice makes the meaning of the text clear?"])
        correct = (meant, f"Correct. Two things have been named, and the last sentence shows that {meant} is meant.")
        ds = [(other, "This is clear, but it goes against the last sentence."), ("it", f"'it' could be {meant} or {other}."),
              (rng.choice(["one of the two", "one of these two things"]), "This still does not say which of the two is meant.")]
        text = f"{lead} ___ {clause}. {settle}"
        if difficulty == "hard":
            text = rng.choice(["The account is brief. ", "Here is how it went. "]) + text
        expl = "When two nouns could be the one a pronoun stands for, repeat the noun that is meant. The rest of the text says which one that is."
    return build(rng, fill(text, stem), correct, ds, subskill="pronouns", explanation=expl,
                 tags=["conventions", "pronouns", "vague-reference"], est=50)


_REFL_COMP = [
    ("The director gave the award to {N} and ___", "object", "The director gave the award to {x}", "The trophy is a small brass owl."),
    ("The invitation was meant for {N} and ___", "object", "The invitation was meant for {x}", "The envelope had been opened by mistake."),
    ("The coach chose {N} and ___ to lead the drills", "object", "The coach chose {x}", "The first one starts at seven."),
    ("Please return the keys to {N} or ___", "object", "Please return the keys to {x}", "The side door sticks."),
    ("The tickets were reserved for {N} and ___", "object", "The tickets were reserved for {x}", "They are in an envelope at the desk."),
    ("Questions about the trip can go to {N} or ___", "object", "Questions can go to {x}", "The brochure has both numbers."),
    ("{N} and ___ will present the plan on Monday", "subject", "{X} will present the plan", "The trustees have set aside an hour."),
    ("Neither {N} nor ___ expected the storm", "subject", "{X} did not expect the storm", "The tent was already up."),
    ("Only {N} and ___ knew where the spare key was", "subject", "{X} knew where the key was", "It hung behind the calendar."),
    ("Last year {N} and ___ painted the whole fence", "subject", "{X} painted the whole fence", "It took three weekends."),
]


@family(fill_in=True)
def pron_reflexive_compound(rng, difficulty):
    """'Myself' and 'himself' are not careful words for 'me' and 'he' beside another name."""
    frame, role, tested, after = rng.choice(_REFL_COMP)
    key = rng.choice(["I", "he", "she", "we"] + ["they"] * (role == "object"))
    form = _PRON_SETS[key][role == "object"]
    correct, ds = _case_options(key, role, tested.format(x=form, X=cap(form)))
    text = frame.format(N=rng.choice(NAMES)) + "."
    if difficulty != "easy" and not text.startswith(("Please", "Questions", "Last")):
        text = rng.choice(["In the end, ", "To nobody's surprise, "]) + soft_low(text)
    if difficulty == "hard":
        text = f"{text} {after}"
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="pronouns",
                 explanation=("A form in -self is right only when the subject of the clause acts on itself. Leave out the other name and listen: "
                              f"'{tested.format(x=form, X=cap(form))}'."),
                 tags=["conventions", "pronouns", "reflexive-compound"])


# =========================================================================== #
# v2.1 ADDITIONS — MODIFIERS
# =========================================================================== #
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
      ("Maya answered all but three", "This says that she left just three questions out.")]),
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
    ("The lab's grant covers equipment and nothing else.", "Put simply, ___ equipment.",
     "the grant covers only",
     [("only the grant covers", "This says that no other fund covers equipment."),
      ("the only grant covers", "This says that there is just one grant."),
      ("only grants cover", "This says that nothing but grants covers equipment."),
      ("the grant nearly covers", "This says that the money falls a little short.")]),
    ("Theo has read the first chapter and no more.", "In other words, ___ the first chapter.",
     "Theo has read only",
     [("only Theo has read", "This says that nobody else has read the chapter."),
      ("Theo has not read", "This contradicts the first sentence."),
      ("Theo has almost read", "This says that he has not quite finished the chapter."),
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
      ("the hall was only half", "This says that half of the seats in one hall were empty."),
      ("the hall was not at all", "This says the opposite: that the hall was empty."),
      ("no hall was", "This says that every hall had empty seats.")]),
    ("Nearly all the tickets were sold; a dozen remained.", "That is, ___ sold.",
     "almost every ticket was",
     [("every ticket was almost", "This says that no ticket was quite sold."),
      ("almost no ticket was", "This says the opposite: that hardly any were sold."),
      ("every ticket was", "This says that no tickets remained."),
      ("every ticket but one was", "This says that a single ticket remained.")]),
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


# The same second sentences after a first sentence that means something else, so that no
# wording is right in itself.
_ONLY.extend([
    ("Nobody on the team except Maya answered three questions.", "In other words, ___ questions.",
     "only Maya answered three",
     [("Maya answered only three", "This says that she answered three questions and no more."),
      ("only three answered", "This says that three people answered questions."),
      ("Maya answered almost three", "This says that she answered fewer than three."),
      ("Maya answered all but three", "This says that she left just three questions out.")]),
    ("On Saturdays every other place in town is closed, but the museum is open.", "That is, ___ Saturdays.",
     "only the museum opens on",
     [("the museum opens only on", "This says that the museum is closed on every other day."),
      ("the only museum opens on", "This says that there is just one museum."),
      ("only museums open on", "This speaks of museums in general, not of this one."),
      ("the museum almost opens on", "This says that the museum does not quite open.")]),
    ("No boat but the ferry crosses to the island.", "That is, ___ to the island.",
     "only the ferry crosses",
     [("the ferry crosses only", "This says that the ferry goes nowhere else."),
      ("the only ferry crosses", "This says that there is just one ferry."),
      ("only ferries cross", "This speaks of ferries in general, not of this one."),
      ("the ferry almost crosses", "This says that the ferry does not quite get there.")]),
    ("Two of the bridges carry trucks and nothing else.", "In other words, ___ to trucks.",
     "two bridges are open only",
     [("only two bridges are open", "This says that trucks may cross no other bridge, which the first sentence does not say."),
      ("the only two bridges are open", "This says that there are just two bridges in all."),
      ("almost two bridges are open", "This says that fewer than two bridges are open."),
      ("only bridges are open", "This says that nothing but bridges is open to trucks.")]),
    ("Of all the lab's funds, the grant is the one that covers equipment.", "Put simply, ___ equipment.",
     "only the grant covers",
     [("the grant covers only", "This says that the grant pays for nothing except equipment."),
      ("the only grant covers", "This says that there is just one grant."),
      ("only grants cover", "This speaks of grants in general, not of this one."),
      ("the grant nearly covers", "This says that the money falls a little short.")]),
    ("Nobody in the class but Theo has read the first chapter.", "In other words, ___ the first chapter.",
     "only Theo has read",
     [("Theo has read only", "This says that Theo has read the first chapter and no more."),
      ("Theo has not read", "This contradicts the first sentence."),
      ("Theo has almost read", "This says that he has not quite finished the chapter."),
      ("Theo has read all but", "This says that he has read everything except the first chapter.")]),
    ("Every Friday, rye bread is the one thing that the bakery sells.", "That is, ___ Fridays.",
     "the bakery sells only rye bread on",
     [("the bakery sells rye bread only on", "This says that the bakery sells rye bread on no other day."),
      ("only the bakery sells rye bread on", "This says that no other shop sells rye bread on Fridays."),
      ("the only bakery sells rye bread on", "This says that there is just one bakery."),
      ("the bakery sells the only rye on", "This says that no other shop has rye on Fridays.")]),
    ("Two divers reached the lower deck and went no farther.", "Put another way, ___ the lower deck.",
     "two divers reached only",
     [("only two divers reached", "This says that no third diver got there; the first sentence says how far the two went."),
      ("the only two divers reached", "This says that there were just two divers in all."),
      ("two divers almost reached", "This says that the two divers did not quite get there."),
      ("only divers reached", "This says that nobody but divers got there.")]),
    ("Staff may use the telescope but none of the other instruments.", "In other words, ___ staff.",
     "only the telescope can be used by",
     [("the telescope can be used only by", "This says that nobody except staff can use the telescope."),
      ("the only telescope can be used by", "This says that there is just one telescope."),
      ("only telescopes can be used by", "This speaks of telescopes in general, not of this one."),
      ("the telescope can be used by all but", "This says that everyone except the staff can use it.")]),
    ("Every hall in the county was full that night, with one or two exceptions.", "In other words, ___ full.",
     "almost every hall was",
     [("the hall was almost", "This speaks of one hall with a few empty seats."),
      ("the hall was only half", "This says that half of the seats in one hall were empty."),
      ("the hall was not at all", "This says the opposite, and only of one hall."),
      ("no hall was", "This says the opposite: that every hall had empty seats.")]),
    ("In May the orchestra plays the symphony and nothing else.", "In short, ___ in May.",
     "the orchestra plays only the symphony",
     [("the orchestra plays the symphony only", "This says that it plays the symphony in no other month."),
      ("only the orchestra plays the symphony", "This says that no other group plays the symphony in May."),
      ("the only orchestra plays the symphony", "This says that there is just one orchestra."),
      ("only orchestras play the symphony", "This says that no other kind of group plays it.")]),
    ("Nobody but the ranger checks the north trail.", "That is, ___ the north trail.",
     "only the ranger checks",
     [("the ranger checks only", "This says that the ranger checks no other trail."),
      ("the only ranger checks", "This says that there is just one ranger."),
      ("only rangers check", "This speaks of rangers in general, not of this one."),
      ("the ranger almost checks", "This says that the ranger stops short of checking it.")]),
])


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


# Each row: three clauses with different subjects, the opening phrase that fits each of them, and
# a fourth clause that fits none. "To protect the seedlings, the beds were covered" is left out:
# careful writers accept a purpose with a passive clause.
_PASSIVE_DANGLE = [
    ("the students handed in their papers", "the papers were handed in by the students", "the classroom was locked for the night",
     "Having finished the exam,", "Written in pencil,", "Empty at last,", "it was time to go home",
     "The bell rang at three.", "The building was quiet by four."),
    ("the jury agreed on a verdict", "the verdict was met with silence", "the courtroom was hot all afternoon",
     "After reviewing the evidence,", "Read aloud by the clerk,", "Packed with reporters,", "there was nothing left to discuss",
     "The trial had lasted two weeks.", "The judge thanked everyone."),
    ("the climbers left camp at four", "the camp was left at four by the climbers", "the last slope took three hours to climb",
     "Hoping to reach the summit before noon,", "Pitched beside a frozen lake,", "Steep and covered with loose rock,", "an early start was needed",
     "The last day was the hardest.", "The summit was clear."),
    ("the carpenter found a wasp nest", "a wasp nest was found by the carpenter", "the shingles had to be replaced",
     "While repairing the roof,", "No bigger than a walnut,", "Nailed down in 1950,", "there was a sudden buzzing sound",
     "The roof had leaked all winter.", "The work took another day."),
    ("the family canceled the trip", "the trip was canceled by the family", "the tickets were sold to a neighbor",
     "Hoping to save money,", "Planned for the first week of June,", "Printed on blue card,", "it was better to stay home",
     "The ferry fares had gone up again.", "There was always next year."),
    ("visitors must sign the register", "the register must be signed by visitors", "the maps may be touched only with gloves",
     "Before entering the archive,", "Kept on a stand by the door,", "Drawn by hand in 1740,", "a signature is required",
     "The archive keeps papers from the city's first years.", "The staff can answer questions."),
    ("Hana spotted the comet first", "the comet was spotted first by Hana", "the old telescope showed every crater on the moon",
     "Using a borrowed telescope,", "Visible for only three nights,", "Dented but still sharp,", "there was a faint light in the east",
     "The astronomy club met on the hill.", "Nobody went home before two."),
    ("the chef added more pepper", "more pepper was added by the chef", "the sauce thickened slowly",
     "After tasting the sauce,", "Ground by hand that morning,", "Simmering over a low flame,", "there was something missing",
     "The kitchen opened at five.", "Dinner was served at seven."),
    ("the crew secured the hatches", "the hatches were secured by the crew", "the alarm woke the whole harbor",
     "Upon hearing the alarm,", "Swinging open in the wind,", "Sounding for ten minutes without a pause,", "there was a rush to the deck",
     "The storm struck just after midnight.", "Nobody slept again that night."),
    ("Omar noticed the broken streetlight", "the broken streetlight was noticed by Omar", "the dog pulled at its leash",
     "While walking home,", "Flickering since the storm,", "Wagging its tail,", "it was dark on the corner",
     "It was nearly midnight.", "The street was empty."),
    ("the captain delayed the crossing", "the crossing was delayed by the captain", "the tide covered the lower dock",
     "After checking the tide tables,", "Scheduled for six o'clock,", "Rising faster than usual,", "there was an hour to wait",
     "The ferry was loaded by five.", "The last passengers came aboard at seven."),
    ("the divers published their survey", "the survey was published by the divers", "the caves can be reached only in August",
     "Having mapped the caves,", "Printed on waterproof paper,", "Flooded for most of the year,", "it was time to share the results",
     "The expedition took three summers.", "A second trip is planned."),
    ("the gardeners covered the seedlings", "the seedlings were covered by the gardeners", "the cloth kept the beds warm",
     "Worried about the frost,", "Sprouted indoors in March,", "Woven from old sheets,", "there was no time to lose",
     "The forecast called for a cold night.", "Not one plant was lost."),
    ("the technician found a damaged pipe", "a damaged pipe was found by the technician", "the organ still fills the hall with sound",
     "While tuning the organ,", "No longer than a pencil,", "Played every Sunday since 1820,", "there was a low hum",
     "The church had called for help in May.", "The next concert is on Sunday."),
]


@family(fill_in=True, small_space=True)
def mod_passive_dangle(rng, difficulty):
    """The opening phrase decides which clause can follow: active, passive, or about something else."""
    row = rng.choice(_PASSIVE_DANGLE)
    clauses, opens, (filler, before, after) = row[:3], row[3:6], row[6:]
    k = rng.choice([0, 0, 1, 2, 2])          # the passive clause is the longest
    def subject(c):
        words = c.split()
        for n in range(1, 5):
            if n < len(words) and words[n] in ("handed", "were", "was", "agreed", "left", "took", "found", "had", "canceled", "must", "may", "spotted",
                                               "showed", "added", "thickened", "secured", "woke", "noticed", "pulled", "delayed", "covered", "published",
                                               "can", "kept", "still"):
                return " ".join(words[:n])
        return words[0]
    opening, right = opens[k], clauses[k]
    phrase = low(opening.strip(","))
    text = f"{opening} ___."
    if difficulty != "easy":
        text = f"{before} {text}"
    if difficulty == "hard":
        text = f"{text} {after}"
    ds = [(c, f"The subject here is '{subject(c)}', and '{phrase}' cannot describe it.") for i, c in enumerate(clauses) if i != k]
    ds.append((filler, f"This does not name {subject(right)}, so the opening phrase has nothing to describe."))
    return build(rng, fill(text, conv_stem(rng)), (right, f"Correct. '{cap(phrase)}' describes {subject(right)}, which comes right after the phrase."), ds,
                 subskill="modifiers",
                 explanation=(f"Ask who or what the opening phrase describes: {subject(right)}. The clause must begin with that noun, whether its verb is "
                              "active or passive."),
                 tags=["conventions", "modifiers", "passive-dangling"], est=55)


_SQUINT = [
    ("Riding a bicycle", "quickly", "improves fitness", "the benefit comes fast",
     "Riding a bicycle improves fitness quickly.", "Riding a bicycle quickly improves fitness.",
     "Quickly riding a bicycle improves fitness.", "Riding quickly a bicycle improves fitness."),
    ("Students who review their notes", "often", "pass the exam", "the reviewing is frequent",
     "Students who often review their notes pass the exam.", "Students who review their notes often pass the exam.",
     "Often students who review their notes pass the exam.", "Students who review their notes pass often the exam."),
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

# (paragraph 1, paragraph 2 without its opening transition, relation)
_TRANS_PARA = [
    ("For most of the twentieth century, the harbor town depended on a single cannery. The plant employed "
     "nearly half the adults in town, and its whistle set the rhythm of every day.",
     "the cannery closed in 2003, and the town had to reinvent itself. Today its warehouses hold cafés, "
     "a climbing gym, and a bicycle repair shop.", "contrast"),
    ("Desert tortoises spend most of the year underground. Their burrows stay cool through the hottest "
     "afternoons and hold warmth on winter nights.",
     "many other animals shelter in those burrows during the hottest months. Biologists call the tortoise an engineer "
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
     "every faucet in the building shuts itself off. Water use is half what it was in the old stadium, "
     "and the lawns stay green in August.", "addition"),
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
    ("The printing press reached the town in 1610. Its first jobs were hymnbooks for the church and notices "
     "for the court.",
     "the printer hired two apprentices and began to sell almanacs. By 1640 his song sheets could be bought "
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
    ("The bus line to the hospital was planned in two stages. The first buses, in 2019, ran from the railway "
     "station to the river.",
     "the city extended the route across the bridge to the hospital's front door. Ridership on the line rose by "
     "a third within months.", "sequence"),
    ("Glassblowers in the old quarter still shape each piece by hand. A single vase can take an afternoon.",
     "the workshop's prices are several times those of factory glass. Customers who visit rarely seem to "
     "mind.", "cause"),
]


_TRANS_PARA.extend([
    ("The old theater needs a new roof before winter. Buckets stand in the aisles, and three rows of seats have been "
     "roped off since the last storm.",
     "its wiring dates from 1931 and trips whenever the stage lights are at full strength. The owners have asked the "
     "city for a loan.", "addition"),
    ("The island's only school has eleven students and one teacher. She covers every subject from algebra to art, and "
     "she plans each lesson for five different ages.",
     "she drives the boat that brings four of the children to class. In rough weather they study at her kitchen table.",
     "addition"),
    ("Small design choices can decide whether a public space is used. People avoid a square that makes them feel "
     "watched or out of place.",
     "the benches in Mill Square once faced a parking lot, and they stood empty for years. Turned toward the river, they "
     "are now full by noon.", "example"),
    ("The town's habits still follow the old mill's timetable, although the mill closed forty years ago.",
     "shops on Main Street open at seven, the hour when the first shift used to end. Visitors find the streets busy "
     "long before breakfast.", "example"),
    ("Folk songs change a little every time they are sung. A forgotten word is replaced, or a verse is added for a "
     "new audience.",
     "one ballad about a shipwreck exists in at least nine versions along this coast. In some of them the captain "
     "survives.", "example"),
])


@family(fill_in=True, small_space=True)
def trans_paragraph(rng, difficulty):
    """Transition opening a second paragraph."""
    p1, p2, rel = _trans_item(rng, _TRANS_PARA)
    word = rng.choice(_TRANS_BANK[rel])
    used = {word.lower()}
    ds = _trans_distractors(rng, rel, difficulty, used, right=word)
    correct = (word, f"Correct. The second paragraph {_TRANS_LINK[rel]}, and '{word}' signals that.")
    text = f"{p1}\n\n___, {p2}"
    stem = rng.choice(["Which transition most logically begins the second paragraph?",
                       "Which choice completes the text with the most logical transition?"])
    # keep the stem as the final paragraph: the paragraph break inside the text is fine
    return build(rng, fill(text, stem), correct, ds, subskill="logical_transitions", qtype="multiple_choice",
                 explanation=(f"Sum up each paragraph in a few words and compare. The second one {_TRANS_LINK[rel]}, so the word must signal "
                              f"{_TRANS_REL_NAMES[rel]}."),
                 tags=["expression", "transitions", "paragraph"], est=70)


# (sentence 1, sentence 2 that simply continues with no logical connector)
_TRANS_DELETE = [
    ("The bakery sits on Harbor Street.", "A blue awning shades its front window."),
    ("The trail begins behind the ranger station.", "A wooden sign marks the first turn."),
    ("The museum's new wing holds the textile collection.", "A tapestry of woven silk hangs at the far end."),
    ("Nadia restores antique clocks in a small workshop.", "The workshop has a single window facing the river."),
    ("The orchestra toured three cities over spring break.", "Recordings of the concerts are posted online."),
    ("The coral nursery sits in a shallow lagoon.", "Divers check the frames twice a month."),
    ("The city archive holds thousands of letters from the 1890s.", "Its reading room is on the second floor."),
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
    if rng.random() < 0.42:
        s1, s2 = rng.choice(_TRANS_DELETE)
        shown = rng.choice(["Therefore", "However", "Consequently"] if difficulty == "easy"
                           else ["Therefore", "However", "As a result", "Consequently", "Nevertheless"])
        # Only relations a plain continuation clearly lacks: an addition word ("Moreover"), a sequence
        # word ("Next") or an example marker ("For instance, a tapestry hangs ...") could arguably stay.
        correct = (_DELETE_TEXT, "Correct. The second sentence simply adds a detail of the description; no link needs to be named.")
        ds = [(f"{w},", f"'{w}' signals {_TRANS_REL_NAMES[rel]}, a relationship the two sentences do not have.")
              for rel, n in (("contrast", 1), ("cause", 2)) for w in rng.sample([w for w in _TRANS_BANK[rel] if w != shown], n)]
        expl = ("A transition must name a real relationship between two ideas. The second sentence only goes on with the "
                "description, so no transition is needed.")
    else:
        # Keep-a-transition items use contrasts only: dropping the connector
        # from a cause/addition/example pair still reads acceptably, which made
        # "DELETE it" defensible too.
        s1, s2, rel = rng.choice([t for t in _TRANS_ITEMS if t[2] == "contrast"])
        word = rng.choice(_TRANS_BANK[rel])
        shown = rng.choice([w for r in _TRANS_DISTRACTOR_RELS[rel] for w in _TRANS_BANK[r]])
        used = {word.lower(), shown.lower()}
        if rng.random() < 0.7:          # the same mixture as beside "DELETE it", so the mixture tells nothing
            ds = [(f"{w},", f"'{w}' signals {_TRANS_REL_NAMES['cause']}, but the sentences need {_TRANS_REL_NAMES[rel]}.")
                  for w in rng.sample([w for w in _TRANS_BANK["cause"] if w != shown], 2)]
        else:
            ds = _trans_distractors(rng, rel, difficulty, used, fmt=lambda w: f"{w},", n=2, right=word, beside=[_DELETE_TEXT])
        ds.append((_DELETE_TEXT, "Without a transition the reader meets a surprise with no warning: the second sentence goes against the first."))
        correct = (f"{word},", f"Correct. The second sentence goes against what the first one leads the reader to expect, and '{word}' signals that.")
        expl = ("The second sentence goes against what the first one leads the reader to expect. The bracketed word signals something else, so "
                "it must be replaced by a word of contrast.")
    prompt = (f"{s1} [{shown},] {low(s2)}\n\nThe writer is considering the bracketed transition. "
              "Which choice is best?")
    return build(rng, prompt, correct, ds, subskill="logical_transitions", qtype="multiple_choice",
                 explanation=expl, tags=["expression", "transitions", "delete"], est=55)


# (clause A, clause B that goes against it, a noun phrase for A)
_CONCESSION = [
    ("the trail is short", "it climbs nearly two thousand feet", "the trail's short length"),
    ("the museum is free", "few people in the neighborhood have visited it", "the museum's free admission"),
    ("the recipe looks simple", "the sauce took three attempts to get right", "the recipe's simple look"),
    ("the novel received glowing reviews", "its sales were disappointing", "the novel's glowing reviews"),
    ("the team lost its first six games", "it finished with a winning record", "the team's six early losses"),
    ("the lighthouse has been automated", "a keeper still lives on the island", "the lighthouse's automatic lamp"),
    ("the glacier has retreated a mile", "it still fills the head of the valley", "the glacier's long retreat"),
    ("the forecast called for clear skies", "a thunderstorm rolled in by noon", "the forecast of clear skies"),
    ("the bakery doubled its staff", "the lines grew even longer", "the bakery's larger staff"),
    ("the tunnel shortens the drive by an hour", "most trucks still use the mountain road", "the tunnel's advantages"),
    ("the bridge is a century old", "it needs no repairs", "the bridge's great age"),
    ("the plant gets almost no sun", "it flowers all summer", "the plant's lack of sun"),
]


# (clause A, clause B that follows from it)
_BECAUSE = [
    ("the trail is steep", "most hikers carry poles"), ("the museum is free", "school groups visit it every week"),
    ("the novel received glowing reviews", "the first printing sold out"), ("the ferry stops running at six", "islanders shop in the morning"),
    ("the glacier feeds the river", "the water stays cold all summer"), ("the bakery doubled its staff", "the lines are shorter now"),
    ("the bridge is a century old", "engineers inspect it twice a year"), ("the well ran dry", "the village pipes its water from the lake"),
    ("the soil is sandy", "the farmers grow carrots"), ("the hall has poor lighting", "the painters work near the windows"),
]


@family(fill_in=True)
def trans_concession(rng, difficulty):
    """although / however / despite / because: the grammar after the blank and the logic of the
    two ideas decide together. The same four kinds of word are offered every time."""
    kind = rng.choice({"easy": ["clause", "because"], "medium": ["clause", "adverb", "phrase", "because"],
                       "hard": ["clause", "adverb", "phrase", "because"]}[difficulty])
    words = {"clause": ["Although", "Though"] if difficulty != "hard" else ["Although", "Even though", "Though"],
             "adverb": ["However"] if difficulty != "hard" else ["However", "Nevertheless", "Even so"],
             "phrase": ["Despite"] if difficulty != "hard" else ["Despite", "In spite of"],
             "because": ["Because"] if difficulty != "hard" else ["Because", "Since"]}
    w = {k: rng.choice(v) for k, v in words.items()}
    if kind == "because":
        a, b = rng.choice(_BECAUSE)
        text = f"___ {a}, {b}."
        why = {"clause": f"'{w['clause']}' announces a surprise, but the second idea follows from the first.",
               "adverb": f"'{w['adverb']}' is an adverb; it cannot tie this clause to the next one.",
               "phrase": f"'{w['phrase']}' must be followed by a noun phrase, not a full clause."}
        right_why = f"Correct. '{w[kind]}' gives the reason, and the second clause is the result."
        expl = "The blank must turn the first clause into a dependent one, and the second idea is the result of the first: the word is one of reason."
    else:
        a, b, phrase = rng.choice(_CONCESSION)
        text = {"clause": f"___ {a}, {b}.", "adverb": f"{cap(a)}; ___, {b}.", "phrase": f"___ {phrase}, {b}."}[kind]
        why = {"clause": {"adverb": f"'{w['clause']}' makes the second clause dependent, and a semicolon cannot come before a dependent clause.",
                          "phrase": f"'{w['clause']}' must be followed by a clause, with a verb of its own."}.get(kind),
               "adverb": {"clause": f"'{w['adverb']}' is an adverb; it cannot tie this clause to the next one.",
                          "phrase": f"'{w['adverb']}' is an adverb; it cannot be followed by a noun phrase like this."}.get(kind),
               "phrase": {"clause": f"'{w['phrase']}' must be followed by a noun phrase, not a full clause.",
                          "adverb": f"'{w['phrase']}' needs a noun phrase after it; it cannot join two clauses."}.get(kind),
               "because": f"'{w['because']}' would make the first idea the reason for the second, but the second goes against it."}
        right_why = {"clause": f"Correct. '{w['clause']}' concedes the first point and lets the main clause go against it.",
                     "adverb": f"Correct. After a semicolon, the adverb '{w['adverb'].lower()}' signals the contrast between two full clauses.",
                     "phrase": f"Correct. '{w['phrase']}' is followed by a noun phrase and signals the contrast."}[kind]
        expl = {"clause": "The words after the blank are a full clause that must be made dependent, and the second idea goes against the first.",
                "adverb": "A semicolon stands before the blank, so a full clause must follow it; an adverb of contrast fits, a conjunction does not.",
                "phrase": "The words after the blank are only a noun phrase, so a preposition is needed, one that signals contrast."}[kind]
    case = low if kind == "adverb" else (lambda t: t)
    stem = rng.choice(["Which choice completes the sentence logically and in keeping with the conventions of Standard English?",
                       "Which choice makes a logical link and fits the grammar of the sentence?"])
    return build(rng, fill(text, stem), (case(w[kind]), right_why), [(case(w[k]), why[k]) for k in words if k != kind],
                 subskill="logical_transitions", qtype="multiple_choice", explanation=expl,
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
    "Consequently": "a result", "Therefore": "a result", "Thus": "a result",
    "For example": "an example", "For instance": "an example", "Specifically": "a specific case",
    "However": "a contrast", "Nevertheless": "a contrast", "Still": "a contrast",
}
# (text before the blank, text after it, best transition, words that cannot fit)
_TRANS_NUANCED = [
    ("The café stopped printing paper menus.", "customers scan a code at the table to see the day's dishes.",
     "Instead", ["Similarly", "Granted", "Otherwise", "For example"]),
    ("Honeybees dance to tell hive mates where flowers are.", "some ants lay scent trails that lead nest mates to food.",
     "Similarly", ["Instead", "As a result", "Thus", "In other words", "Otherwise", "To that end"]),
    ("The drug lowered blood pressure in only 3 of the 200 patients.", "it had almost no effect.",
     "In other words", ["However", "Still", "Similarly", "Instead", "To that end", "Alternatively"]),
    ("The orchestra tuned on stage.", "ushers led the last few guests to their seats.",
     "Meanwhile", ["Therefore", "Thus", "In other words", "For instance", "Otherwise", "Granted"]),
    ("Seal the jar tightly before storing the sauce.", "air will reach the sauce and it will spoil within days.",
     "Otherwise", ["Likewise", "For example", "Meanwhile", "In other words", "To that end"]),
    ("The council wants fewer cars downtown.", "it has cut bus fares in half and added forty bike racks.",
     "To that end", ["Nevertheless", "Still", "Similarly", "In other words", "Otherwise", "Granted"]),
    ("The first reviewers found the novel slow.", "its opening chapter spends forty pages on a single dinner.",
     "Indeed", ["However", "Still", "Instead", "Otherwise", "Alternatively", "To that end"]),
    ("The team could ship the bridge sections by rail.", "it could float them down the river on barges.",
     "Alternatively", ["Consequently", "Thus", "In other words", "For example", "To that end"]),
    ("The study's critics have a point.", "the experiment used only twelve volunteers. Even so, its results "
     "were striking enough to justify a larger trial.", "Granted", ["Therefore", "Thus", "Instead", "Similarly", "Otherwise", "Alternatively"]),
    ("The museum's attendance fell for five straight years, its roof leaked, and two curators resigned.",
     "the institution was in trouble.", "In short", ["Instead", "Meanwhile", "For example", "Alternatively", "To that end"]),
    ("A hummingbird burns energy faster than almost any other animal.", "it must feed many times an hour.",
     "Accordingly", ["Likewise", "Instead", "In other words", "Otherwise", "Alternatively"]),
    ("The trail guide lists several hazards.", "it warns that the river crossing at mile four is impassable after heavy rain.",
     "Specifically", ["Instead", "Similarly", "Otherwise", "Alternatively", "Meanwhile"]),
    ("The author never visited the islands she describes.", "she relied on sailors' letters and a single borrowed map.",
     "Instead", ["Likewise", "For example", "Meanwhile", "Otherwise", "Granted"]),
    ("Octopuses can open jars and solve simple mazes.", "crows have been seen bending wire into hooks to reach food.",
     "Likewise", ["Instead", "As a result", "Thus", "In other words", "Otherwise", "To that end"]),
    ("The city's old water pipes lose a fifth of what they carry.", "one of every five gallons never reaches a faucet.",
     "That is", ["However", "Still", "Likewise", "Instead", "Alternatively", "To that end"]),
    ("Tickets must be claimed before noon on Friday.", "the seats will be released to the public.",
     "Otherwise", ["Similarly", "In other words", "For instance", "To that end", "Granted"]),
    ("The crew spent the morning repairing the mast.", "the cook was below deck salting the last of the fish.",
     "Meanwhile", ["As a result", "Thus", "In other words", "For example", "Otherwise", "To that end"]),
    ("The committee did not reject the proposal.", "it asked the authors to return with a clearer budget.",
     "Rather", ["Likewise", "For example", "Meanwhile", "Otherwise", "Granted"]),
    ("The startup hopes to double its sales next year.", "it has hired six new sales representatives and opened an office in Denver.",
     "To that end", ["However", "Still", "Likewise", "In other words", "Otherwise", "Alternatively"]),
    ("The bridge is narrow, its surface is cracked, and it floods every spring.", "it needs to be replaced.",
     "In short", ["Meanwhile", "For instance", "Instead", "Alternatively", "Likewise"]),
    ("Critics say the tax would burden small shops.", "shops with fewer than ten employees would pay nothing under the bill's current wording.",
     "In fact", ["Similarly", "Therefore", "Thus", "For example", "Otherwise", "To that end"]),
    ("The garden's tomatoes ripened three weeks early this year.", "its peppers were ready for picking by mid-July rather than August.",
     "Likewise", ["Instead", "In other words", "Otherwise", "Alternatively", "To that end"]),
    ("The hikers could wait at the hut for the storm to pass.", "they could turn back and try again tomorrow.",
     "Alternatively", ["Consequently", "Thus", "In other words", "For example", "To that end"]),
    ("Only one seed in a thousand grows into a mature tree.", "almost every seed the tree drops is lost.",
     "Put differently", ["However", "Still", "Instead", "Likewise", "Alternatively", "To that end"]),
    ("The new line will not please everyone.", "it skips two villages that had stations a century ago. Still, it will cut the journey to the coast by half.",
     "Granted", ["Therefore", "Thus", "Instead", "Similarly", "Otherwise", "To that end"]),
    ("The last bus leaves the square at ten o'clock.", "the theater ends every play by nine forty-five.",
     "Accordingly", ["In other words", "Otherwise", "For example", "Alternatively", "Granted"]),
    ("The bridge was built to last fifty years.", "it has now carried traffic for ninety.",
     "However", ["Likewise", "In other words", "To that end", "Otherwise", "For example"]),
    ("The village is hard to reach in winter.", "the only road is closed by snow for up to ten weeks.",
     "Indeed", ["However", "Still", "Instead", "Otherwise", "Alternatively", "To that end"]),
]


@family(fill_in=True)
def trans_nuanced(rng, difficulty):
    """Less common links (replacement, restatement, similarity, purpose, condition...)."""
    before, after, word, wrong = rng.choice(_TRANS_NUANCED)
    link = _TRANS_SIGNALS[word]
    correct = (word, f"Correct. The second idea is {link}, which '{word}' signals.")
    pool = [(w, f"'{w}' signals {_TRANS_SIGNALS[w]}, but the second idea is {link}.") for w in wrong]
    return build(rng, fill(f"{before} ___, {after}", rng.choice(_TRANS_STEMS[1:])), correct, [], pool=pool,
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
        "easy": [punct_possessive, punct_its, punct_there_your, punct_series, punct_no_comma, punct_nonrestrictive,
                 punct_two_nouns, punct_title_name, punct_semicolon_list],
        "medium": [punct_possessive, punct_its, punct_there_your, punct_nonrestrictive, punct_series, punct_passage, punct_paired,
                   punct_two_nouns, punct_title_name, punct_semicolon_list, punct_dash_paren, punct_no_comma],
        "hard": [punct_possessive, punct_its, punct_there_your, punct_nonrestrictive, punct_paired, punct_passage, punct_no_comma, punct_series,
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


def pool_synthesis(rng: random.Random):
    from . import rw_synthesis
    return rw_synthesis.pool(rng, mc, shuffle_with_correct)


# Extend the authored pools with additional original items (kept in a separate
# module so it can be generated/expanded independently).
from .pools_extra import TRANS2  # noqa: E402
_TRANS_ITEMS.extend(TRANS2)
