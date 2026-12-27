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
# the sentences stay plausible (people vs. things).
_SVA_VERBS_T = [
    ("requires", "require", "required", "requiring", "careful attention"),
    ("remains", "remain", "remained", "remaining", "a subject of debate"),
    ("appears", "appear", "appeared", "appearing", "in the final report"),
    ("reflects", "reflect", "reflected", "reflecting", "decades of change"),
    ("attracts", "attract", "attracted", "attracting", "attention every year"),
    ("belongs", "belong", "belonged", "belonging", "to the county"),
    ("seems", "seem", "seemed", "seeming", "surprisingly plain"),
    ("matches", "match", "matched", "matching", "the old description"),
    ("needs", "need", "needed", "needing", "a second look"),
    ("deserves", "deserve", "deserved", "deserving", "closer study"),
]
# Things that cannot be handled, owned or matched with a description (a price, a history).
_SVA_ABSTRACT = ("The sound of", "The price of", "The flavor of", "The history of", "The ingredients in", "The results of",
                 "The list of", "The set of")


def _sva_verb(rng, cat, subj=""):
    """A verb that makes sense for a person, a thing or an abstract subject."""
    if cat == "p":
        return rng.choice(_SVA_VERBS_P)
    if subj.startswith(_SVA_ABSTRACT):
        return rng.choice([v for v in _SVA_VERBS_T if v[0] not in ("belongs", "seems", "matches")])
    return rng.choice(_SVA_VERBS_T)


_SVA_VERBS_P = [
    ("arrives", "arrive", "arrived", "arriving", "before the deadline"),
    ("works", "work", "worked", "working", "late during the festival"),
    ("receives", "receive", "received", "receiving", "a detailed schedule"),
    ("meets", "meet", "met", "meeting", "every Thursday afternoon"),
    ("expects", "expect", "expected", "expecting", "a busy season"),
    ("plans", "plan", "planned", "planning", "to present in May"),
    ("prefers", "prefer", "preferred", "preferring", "the earlier start time"),
    ("deserves", "deserve", "deserved", "deserving", "more credit"),
    ("hopes", "hope", "hoped", "hoping", "to finish by spring"),
    ("speaks", "speak", "spoke", "speaking", "at the opening ceremony"),
]
# (subject phrase, is_plural, category) — the noun nearest the blank is the
# opposite number from the head noun, which is the whole point of the trap.
_SVA_OF = [
    ("The collection of rare coins", False, "t"),
    ("The list of approved vendors", False, "t"),
    ("The box of old photographs", False, "t"),
    ("The team of researchers", False, "p"),
    ("The set of instructions", False, "t"),
    ("A bouquet of fresh flowers", False, "t"),
    ("The leader of the expeditions", False, "p"),
    ("The sound of the church bells", False, "t"),
    ("The captain of the rowers", False, "p"),
    ("The author of the essays", False, "p"),
    ("The results of the experiment", True, "t"),
    ("The shelves near the entrance", True, "t"),
    ("The players on the team", True, "p"),
    ("The paintings in the gallery", True, "t"),
    ("The windows of the old house", True, "t"),
    ("The ingredients in the sauce", True, "t"),
    ("The editors of the magazine", True, "p"),
    ("The trails through the forest", True, "t"),
    ("The nurses on the night shift", True, "p"),
    ("The founders of the company", True, "p"),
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
       "took": "taken", "became": "become"}
# Verbs that name a state: "is belonging" is wrong for two reasons, so it is not offered.
_STATIVE = {"belong", "seem", "need", "deserve", "prefer", "appear", "remain", "hold", "include", "require",
            "own", "contain"}


def _be_opts(rng, plural, forms=("simple", "past", "perfect"), tense=None):
    """The verb 'be' for a subject of known number: (correct, must, pool, right).

    The finite wrong options all have the other number, so none of them fits in any
    tense. With ``tense`` ("past") the sentence names a past time, and a present form of
    the right number is wrong as well."""
    table = {"simple": ("is", "are"), "past": ("was", "were"), "perfect": ("has been", "have been")}
    num, anti = ("plural", "singular") if plural else ("singular", "plural")
    # 'is' is the shortest verb there is, so it is right a little less often than the other forms
    form = "past" if tense == "past" else rng.choices(
        forms, weights=[1 if f == "simple" and not plural else 2 for f in forms])[0]
    right, wrong = table[form][plural], table[form][not plural]
    correct = (right, f"Correct. The subject is {num}, so the verb must be '{right}'.")
    must = [(wrong, f"Agreement error: '{wrong}' is {anti}, but the subject is {num}.")]
    pool = [(table[f][not plural], f"Agreement error: '{table[f][not plural]}' is {anti}, but the subject is {num}.")
            for f in table if f != form]
    pool += [("being", "'being' cannot stand alone as the main verb."),
             ("to be", "An infinitive cannot serve as the main verb."),
             ("having been", "'having been' has no helping verb that could make it the main verb.")]
    if tense == "past":
        now = table["simple"][plural]
        pool.append((now, f"'{now}' agrees with the subject, but the sentence describes a past time."))
    return correct, must, pool, right


def _sva_opts(rng, plural, verbs, perfect=None, since=False):
    """Options for a verb whose subject has a known number: (correct, must, pool, right).

    The right form is the simple present or the present perfect; the wrong ones have the
    other number or are not finite, so no wrong option fits in any tense. ``since``: the
    sentence has a 'since ...' phrase, which rules out the simple past and present too."""
    sing, plur, past, ing = verbs[:4]
    if sing == "is":
        return _be_opts(rng, plural, forms=("simple", "past"))
    pp = _PP.get(past, past)
    num, anti = ("plural", "singular") if plural else ("singular", "plural")
    aux_r, aux_w = ("have", "has") if plural else ("has", "have")
    be_w = "is" if plural else "are"
    right_s, wrong_s = (plur, sing) if plural else (sing, plur)
    if perfect is None:                 # the plural simple form is the shortest there is: use it a little less often
        perfect = rng.random() < (0.65 if plural else 0.4)
    clash = f"Agreement error: '{{}}' is {anti}, but the subject is {num}."
    finite = {"simple": (wrong_s, clash.format(wrong_s)),
              "perfect": (f"{aux_w} {pp}", clash.format(aux_w))}
    pool = [(ing, "An -ing form alone cannot serve as the main verb of the sentence."),
            (f"to {plur}", "An infinitive cannot serve as the main verb here."),
            (f"having {pp}", "'having' plus a participle cannot serve as the main verb.")]
    if plur not in _STATIVE:
        pool.append((f"{be_w} {ing}", clash.format(be_w)))
    if perfect or since:
        right = f"{aux_r} {pp}"
        must, pool = [finite["perfect"]], pool + [finite["simple"]]
        why = f"Correct. The subject is {num}, so the verb must be '{right}'."
        if since:
            why = (f"Correct. The subject is {num}, and 'since' marks a period that reaches the present, "
                   f"which calls for the present perfect: '{right}'.")
            pool += [(past, "'Since' describes a period reaching to the present, which needs the "
                            "present perfect, not the simple past.")]
    else:
        right = right_s
        must, pool = [finite["simple"]], pool + [finite["perfect"]]
        why = f"Correct. The subject is {num}, so the verb must be '{right}'."
    return (right, why), must, pool, right


@family(fill_in=True)
def sva_of_phrase(rng, difficulty):
    """Head noun + 'of' phrase whose nearer noun has the opposite number."""
    subj, plural, cat = rng.choice(_SVA_OF)
    verbs = _sva_verb(rng, cat, subj)
    hard = difficulty == "hard"
    if difficulty == "easy":
        mid = ""
    elif difficulty == "medium":
        mid = ", " + rng.choice(_SVA_INTER_MED) + ","
    else:
        mid = ", " + rng.choice(_SVA_INTER_HARD_P if cat == "p" else _SVA_INTER_HARD) + ","
    correct, ds, pool, right = _sva_opts(rng, plural, verbs, since=hard)
    tail = verbs[4]
    if hard:
        # 'since' only: with 'for several years' the simple past offered among the options is
        # also correct English ("it seemed fragile for several years")
        tail = tail + " " + rng.choice(["since 2019", "since last spring", "since the renovation"])
    head = subj.split(" of ")[0] if " of " in subj else " ".join(subj.split()[:2])
    text = f"{subj}{mid} ___ {tail}."
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=(f"The verb agrees with the head of the subject ('{head}'), "
                              f"not with the noun closest to it, so '{right}' is correct."),
                 tags=["conventions", "agreement"])


_SVA_PAIRS_P = [("the director", "the actors"), ("the coach", "the players"),
                ("the chef", "the servers"), ("the editor", "the reporters"),
                ("the mayor", "the council members"), ("the guide", "the hikers")]
_SVA_PAIRS_T = [("the bridge", "the tunnels"), ("the mural", "the sculptures"),
                ("the engine", "the brakes"), ("the lobby", "the hallways"),
                ("the recipe", "the photographs"), ("the budget", "the schedules")]


@family(fill_in=True)
def sva_compound(rng, difficulty):
    """Compound subjects: and (plural), or/nor (nearer noun), as well as (first)."""
    cat = rng.choice(["p", "t"])
    pairs = _SVA_PAIRS_P if cat == "p" else _SVA_PAIRS_T
    a, b = rng.choice(pairs)
    verbs = rng.choice(_SVA_VERBS_P if cat == "p" else _SVA_VERBS_T)
    kinds = {"easy": ["and", "and", "or_near_plural", "or_near_sing"],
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
    correct, ds, pool, right = _sva_opts(rng, plural, verbs)
    text = f"{subj} ___ {verbs[4]}."
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=f"Here {rule}, so '{right}' is correct.",
                 tags=["conventions", "agreement", "compound-subject"])


# Left out on purpose because careful writers disagree about the verb: "neither of the" and
# "either of the" (a plural verb is common after the plural noun), "none of the", and
# "more than one of the". See docs/fact-checks/v320-grammar.md.
_SVA_INDEF = {
    "easy": [("Each of the", True, False), ("Everyone among the", True, False),
             ("Every one of the", True, False), ("Several of the", True, True),
             ("Both of the", True, True), ("Many of the", True, True)],
    "medium": [("Just one of the", True, False), ("Few of the", True, True),
               ("One of the", True, False), ("A few of the", True, True),
               ("Each of the", True, False), ("Most of the", True, True)],
    "hard": [("A number of the", True, True), ("The number of", True, False),
             ("Not one of the", True, False), ("Only one of the", True, False),
             ("A majority of the", True, True), ("Quite a few of the", True, True)],
}


_SVA_GROUPS_P = ["new employees", "visiting scholars", "student volunteers",
                 "festival musicians", "junior architects", "exchange students"]
_SVA_GROUPS_T = ["proposals", "old manuscripts", "sample jars", "wooden bridges",
                 "lighthouse lamps", "solar panels"]
_SVA_INDEF_RULE = {
    "Each of the": "'each' is singular even when it is followed by a plural noun",
    "Everyone among the": "'everyone' is singular",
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
    quant, _, plural = rng.choice(_SVA_INDEF[difficulty])
    cat = "p" if quant.startswith("Everyone") else rng.choice(["p", "t"])
    group = rng.choice(_SVA_GROUPS_P if cat == "p" else _SVA_GROUPS_T)
    verbs = rng.choice(_SVA_VERBS_P if cat == "p" else _SVA_VERBS_T)
    if quant == "The number of":
        verbs = rng.choice([("grows", "grow", "grew", "growing", "every year"),
                            ("surprises", "surprise", "surprised", "surprising", "the organizers"),
                            ("remains", "remain", "remained", "remaining", "small")])
    correct, ds, pool, right = _sva_opts(rng, plural, verbs)
    text = f"{quant} {group} ___ {verbs[4]}."
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=f"Here {_SVA_INDEF_RULE[quant]}, so '{right}' is correct.",
                 tags=["conventions", "agreement", "indefinite-pronoun"])


_STAND = ("stands", "stand", "stood", "standing")
_LIE = ("lies", "lie", "lay", "lying")
_SIT = ("sits", "sit", "sat", "sitting")
_HANG = ("hangs", "hang", "hung", "hanging")
_PP["lay"] = "lain"
_SVA_INV = [
    # (opening, noun phrase (after verb), plural, a verb of place or None for 'be' only)
    ("There", "several reasons for the delay", True, None),
    ("There", "a simple reason for the delay", False, None),
    ("There", "two entrances to the garden", True, None),
    ("There", "only one entrance to the garden", False, None),
    ("Here", "the keys to the storeroom", True, None),
    ("Here", "the key to the storeroom", False, None),
    ("There", "a long line outside the bakery", False, None),
    ("There", "many ways to reach the summit", True, None),
    ("There", "no shortage of volunteers", False, None),
    ("There", "three candidates for the position", True, None),
    ("Here", "the photographs from the expedition", True, None),
    ("Here", "a map of the old quarry", False, None),
    ("There", "a reason the bridge is closed", False, None),
    ("There", "several errors in the first draft", True, None),
    ("Across the valley", "the ruins of a stone mill", True, _LIE),
    ("Across the valley", "a single stone mill", False, _STAND),
    ("Inside the envelope", "two faded tickets", True, None),
    ("Inside the envelope", "a single faded ticket", False, None),
    ("Next to the fountain", "the statues of the founders", True, _STAND),
    ("Next to the fountain", "a statue of the founder", False, _STAND),
    ("Among the exhibits", "a rare map of the harbor", False, None),
    ("Among the exhibits", "three maps of the harbor", True, None),
    ("Beneath the floorboards", "a bundle of letters", False, _LIE),
    ("Beneath the floorboards", "dozens of letters", True, _LIE),
    ("At the end of the hallway", "the offices of the dean", True, None),
    ("At the end of the hallway", "the office of the dean", False, None),
    ("On the committee", "two former mayors", True, _SIT),
    ("On the committee", "a former mayor", False, _SIT),
    ("Behind the curtain", "the musicians", True, _STAND),
    ("Behind the curtain", "the conductor", False, _STAND),
    ("Above the fireplace", "the portraits of two sea captains", True, _HANG),
    ("Above the fireplace", "a portrait of the first owner", False, _HANG),
    ("Along the harbor wall", "the nets of the morning crew", True, _HANG),
    ("On the shelf by the window", "a row of glass jars", False, _SIT),
]


@family(fill_in=True)
def sva_inverted(rng, difficulty):
    """Inverted order: the subject follows the verb ('There ___ several...')."""
    pool = [x for x in _SVA_INV if (x[0] in ("There", "Here")) == (difficulty == "easy")]
    opening, np_, plural, place = rng.choice(pool)
    num = "plural" if plural else "singular"
    if difficulty == "hard" and rng.random() < 0.5:
        np_ = np_ + rng.choice([" at the time", " when the inspectors visited"])
        correct, ds, more, right = _be_opts(rng, plural, tense="past")
    elif place and rng.random() < 0.8:
        correct, ds, more, right = _sva_opts(rng, plural, place, perfect=rng.random() < (0.5 if plural else 0.35))
    elif opening in ("There", "Here"):
        # "Here has been the key" is not English, and "is" is the shortest word there is
        forms = ("simple",) if opening == "Here" else ("simple", "past", "perfect")
        if "bridge is closed" in np_:
            forms = ("simple",)
        correct, ds, more, right = _be_opts(rng, plural, forms=forms)
    else:
        correct, ds, more, right = _be_opts(rng, plural, forms=("simple", "past"))
    text = f"{opening} ___ {np_}."
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=more,
                 subskill="subject_verb_agreement",
                 explanation=(f"When a sentence opens with '{opening}', the subject follows "
                              f"the verb. That subject is {num}, so '{right}' is correct."),
                 tags=["conventions", "agreement", "inverted-order"])


# (noun, relative pronoun, verb forms (singular, plural, past, -ing), past participle, object, category)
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
_PP.update({"oversaw": "overseen", "ran": "run"})


@family(fill_in=True)
def sva_relative(rng, difficulty):
    """Relative clauses: the verb agrees with the noun that 'who' or 'that' stands for.

    'One of the X who ___' is left out: many careful writers use a singular verb there."""
    nouns, rel, verbs, obj, cat = rng.choice(_SVA_REL)
    noun = "theory" if nouns == "theories" else nouns[:-1]
    name, other = rng.sample(NAMES, 2)
    form = rng.choice({"easy": ["plain", "plural"], "medium": ["plain", "plural", "subject"],
                       "hard": ["only_one", "subject", "the_one"]}[difficulty])
    plural = form in ("plural", "subject")
    rest = "."
    if form == "plain":
        lead = f"{name} is the {noun}" if cat == "p" else f"{name} chose the {noun}"
        rule = f"the pronoun '{rel}' refers to the singular '{noun}'"
    elif form == "plural":
        lead = f"{name} and {other} are the {nouns}" if cat == "p" else f"{name} chose the {nouns}"
        rule = f"the pronoun '{rel}' refers to the plural '{nouns}'"
    elif form == "subject":
        lead = f"The {nouns}"
        rest = f" include {name}." if cat == "p" else f" were {name}'s choice."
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
    text = f"{lead} {rel} ___ {obj}{rest}"
    correct, ds, pool, right = _sva_opts(rng, plural, verbs)
    correct = (right, f"Correct. In this clause {rule}, so '{right}' is required.")
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=(f"Find what the relative pronoun stands for: {rule}. "
                              f"So '{right}' is correct."),
                 tags=["conventions", "agreement", "relative-clause"])


# Groups that act as one body. "Faculty", "cast", "crew", "family" and "audience" are left
# out: their members often act separately, and a plural verb is then standard too.


_SVA_COLL = [("The committee", "p"), ("The jury", "p"), ("The orchestra", "p"),
             ("The board", "p"), ("The council", "p"), ("The choir", "p"),
             ("The company", "p"), ("The agency", "p"), ("The club", "p")]
_SVA_COLL_PH = ["of twelve members", "of retired judges",
                "of volunteers from three towns", "of young performers",
                "of parents and teachers"]
_SVA_COLL_FITS = {"The jury": ["of twelve members", "of volunteers from three towns"],
                  "The orchestra": ["of forty musicians", "of young performers"],
                  "The choir": ["of forty singers", "of young performers"],
                  "The company": ["of forty employees", "with offices in three towns"],
                  "The agency": ["with offices in three towns", "of forty employees"]}
_SVA_FIELDS = ["Economics", "Physics", "Statistics", "Mathematics", "Linguistics",
               "Gymnastics"]
_SVA_FIELD_TAILS = ["a demanding subject for first-year students",
                    "the department's most popular elective",
                    "offered only in the spring term"]
_SVA_FIELD_TAILS_PL = ["demanding subjects for first-year students",
                       "the department's most popular electives",
                       "offered only in the spring term"]


@family(fill_in=True)
def sva_collective(rng, difficulty):
    """Collective nouns and -ics subjects are singular; 'the members of' one, or two
    fields, are plural, so the singular verb is not right every time."""
    subj, cat = rng.choice(_SVA_COLL)
    noun = subj.split()[1]
    verbs = rng.choice(_SVA_VERBS_P)
    plural = rng.random() < 0.35
    if plural and not (difficulty == "hard" and rng.random() < 0.5):
        text_subj = f"The members of {low(subj)}" if difficulty == "easy" else \
            f"The members of {low(subj)}, " + rng.choice(["according to the notice", "in most years", "as a rule"]) + ","
        rule = f"the subject is the plural 'members'; '{noun}' is inside the phrase after 'of'"
    elif plural:
        one, two = rng.sample(_SVA_FIELDS, 2)
        verbs = ("is", "are", "was", "being", rng.choice(_SVA_FIELD_TAILS_PL))
        text_subj = f"{one} and {low(two)}"
        rule = "two fields of study joined by 'and' form a plural subject"
    elif difficulty == "easy":
        text_subj = subj
        rule = f"a collective noun like '{noun}' acting as a unit is singular"
    elif difficulty == "medium":
        text_subj = f"{subj} {rng.choice(_SVA_COLL_FITS.get(subj, _SVA_COLL_PH))}"
        rule = (f"the collective noun '{noun}' is singular even though the "
                "phrase after it names many people")
    elif rng.random() < 0.5:
        field = rng.choice(_SVA_FIELDS)
        verbs = ("is", "are", "was", "being", rng.choice(_SVA_FIELD_TAILS))
        text_subj = f"{field}, like most of the courses that end with the letter s,"
        rule = f"'{field}' names one field of study and is singular despite its -s ending"
    else:
        text_subj = (f"{subj}, whose members {rng.choice(['come from six countries', 'were chosen by lottery', 'serve for three years'])},")
        rule = (f"'{noun}' is a singular collective noun; the plural "
                "'members' inside the clause is not the subject")
    correct, ds, pool, right = _sva_opts(rng, plural, verbs)
    text = f"{text_subj} ___ {verbs[4]}."
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=f"Here {rule}, so '{right}' is correct.",
                 tags=["conventions", "agreement", "collective-noun"])


# Mini-passage scenarios: (lead sentence, subject phrase, plural, be-forms used?,
# verb forms (sing, plur, past, ing, tail), closing sentence)
_SVA_PASSAGES = [
    ("The city archive holds thousands of letters from the 1890s.",
     "The handwriting in many of the letters", False,
     ("is", "are", "was", "being", "difficult to read without magnification"),
     "Volunteers have begun transcribing them one page at a time."),
    ("Every spring, the marsh fills with migrating birds.",
     "The reeds along the eastern shore", True,
     ("provides", "provide", "provided", "providing", "cover for nesting pairs"),
     "Local birders count the nests from a wooden platform."),
    ("The bakery on Elm Street opened in 1962.",
     "Its recipe for rye bread, unchanged for sixty years,", False,
     ("draws", "draw", "drew", "drawing", "customers from neighboring towns"),
     "The owners still mill part of the flour themselves."),
    ("The robotics club meets after school on Tuesdays.",
     "The students who built last year's winning robot", True,
     ("mentors", "mentor", "mentored", "mentoring", "the newer members"),
     "Their next competition is in March."),
    ("Jupiter's moon Europa is covered by a shell of ice.",
     "The cracks that crisscross its surface", True,
     ("hints", "hint", "hinted", "hinting", "at an ocean hidden below"),
     "A planned mission will fly past the moon dozens of times."),
    ("The town's annual kite festival takes place on the first Saturday in June.",
     "The field behind the elementary school", False,
     ("fills", "fill", "filled", "filling", "with families by midmorning"),
     "Prizes go to the largest kite and the most unusual design."),
    ("Nadia restores antique clocks in a small workshop downtown.",
     "The gears inside a typical mantel clock", True,
     ("requires", "require", "required", "requiring", "cleaning every few years"),
     "She keeps a drawer of spare parts sorted by century."),
    ("The documentary follows a team of cave divers in Mexico.",
     "The footage from the deepest chambers", False,
     ("reveals", "reveal", "revealed", "revealing", "formations no one had mapped"),
     "The film premiered at a festival last fall."),
    ("Olive trees can live for more than a thousand years.",
     "The oldest trees in the grove, planted long before the village existed,", True,
     ("yields", "yield", "yielded", "yielding", "fruit every other autumn"),
     "Farmers harvest them by hand with long wooden rakes."),
    ("The library's reading room was renovated last year.",
     "The tall windows, each one framed in oak,", True,
     ("lets", "let", "let", "letting", "in light until late afternoon"),
     "Students now compete for the seats nearest the glass."),
    ("The museum's new wing is devoted to textiles.",
     "A tapestry of woven silk threads", False,
     ("hangs", "hang", "hung", "hanging", "at the far end of the main hall"),
     "Curators rotate the pieces to limit their exposure to light."),
    ("The high school orchestra toured three cities over spring break.",
     "The set of pieces chosen for the tour", False,
     ("includes", "include", "included", "including", "two student compositions"),
     "Recordings of the concerts are posted on the school's website."),
    ("Theo repairs bicycles out of his garage on weekends.",
     "The tools hanging above his workbench", True,
     ("belongs", "belong", "belonged", "belonging", "to his grandfather"),
     "He refuses to replace them with newer models."),
    ("The coral nursery sits in a shallow lagoon.",
     "Each of the frames anchored to the seafloor", False,
     ("holds", "hold", "held", "holding", "about forty coral fragments"),
     "Divers check the frames twice a month."),
]


@family(fill_in=True)
def sva_passage(rng, difficulty):
    """Two- or three-sentence passage with the agreement blank in the middle."""
    lead, subj, plural, verbs, close = rng.choice(_SVA_PASSAGES)
    tail = verbs[4]
    num = "plural" if plural else "singular"
    correct, ds, pool, right = _sva_opts(rng, plural, verbs)
    correct = (right, f"Correct. The subject of this sentence is {num}, so '{right}' agrees with it.")
    if difficulty == "easy":
        text = f"{lead} {subj} ___ {tail}."
    elif difficulty == "medium":
        text = f"{lead} {subj} ___ {tail}. {close}"
    else:
        extra = rng.choice([", as the staff often point out,", ", perhaps surprisingly,",
                            ", at least according to the records,"])
        s = subj.rstrip(",")
        text = f"{lead} {s}{extra} ___ {tail}. {close}"
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool,
                 subskill="subject_verb_agreement",
                 explanation=(f"Locate the subject of the sentence with the blank: it is "
                              f"{num}, so the verb is '{right}'."),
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
    subj, plural, cat = rng.choice([x for x in _SVA_OF if x[0] in _SVA_OF_SHORT])
    sing, plur, past, ing, tail = _sva_verb(rng, cat, subj)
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
_BND = [
    ("The museum extended its hours for the festival", "attendance doubled within a week", "cause"),
    ("Coral reefs support a quarter of all marine species", "their loss would ripple through the food web", "cause"),
    ("The new bridge cut the commute in half", "local businesses reported a surge in customers", "cause"),
    ("Volunteers planted three hundred saplings along the river", "the banks are already more stable", "cause"),
    ("The orchestra rehearsed the symphony for weeks", "the premiere drew a standing ovation", "cause"),
    ("Solar panels now cover the school's roof", "the building's energy bills dropped sharply", "cause"),
    ("The bakery sells out of sourdough by noon", "regular customers arrive early to be sure", "cause"),
    ("Migrating cranes stop at the wetland each autumn", "birdwatchers gather to count them", "cause"),
    ("The committee approved the revised budget", "the new plan takes effect next month", "cause"),
    ("Heavy rain delayed the construction schedule", "the crew worked double shifts to catch up", "cause"),
    ("The library digitized its oldest manuscripts", "researchers can now study them remotely", "cause"),
    ("The athletes trained at high altitude for months", "their endurance improved dramatically", "cause"),
    ("The documentary premiered to a packed theater", "critics praised its honest storytelling", "addition"),
    ("Engineers tested the rover in the desert", "every system performed flawlessly", "addition"),
    ("The startup designed an award-winning app", "investors took notice almost immediately", "cause"),
    ("The forecast called for clear skies", "a thunderstorm rolled in by noon", "contrast"),
    ("The novel received glowing reviews", "sales were disappointing", "contrast"),
    ("The trail is only four miles long", "it climbs nearly two thousand feet", "contrast"),
    ("The recipe looked simple", "the sauce took three attempts to get right", "contrast"),
    ("The team lost its first six games", "it finished the season with a winning record", "contrast"),
    ("The old theater seats only two hundred people", "its shows sell out months in advance", "contrast"),
    ("The glacier has retreated a mile since 1950", "scientists expect the trend to continue", "addition"),
    ("The market opens at dawn", "the best produce is gone by eight", "addition"),
    ("The lighthouse was automated in 1987", "a keeper still lives on the island", "contrast"),
]
# B clauses whose subject is longer than one word (default is one word).
_BND_SUBJ_WORDS = {"their loss": 2, "local businesses": 2, "the banks": 2, "the premiere": 2,
                   "the building's energy bills": 4, "regular customers": 2, "the crew": 2,
                   "their endurance": 2, "every system": 2, "the new plan": 3,
                   "a thunderstorm": 2, "the sauce": 2, "its shows": 2, "the best produce": 3,
                   "a keeper": 2, "it": 1}


def _split_subject(b: str):
    words = b.split()
    n = 1
    for k, v in _BND_SUBJ_WORDS.items():
        if b.startswith(k + " "):
            n = v
    return " ".join(words[:n]), " ".join(words[n:])


_BND_SUB = {"cause": ["Because", "Since", "After"], "contrast": ["Although", "While", "Even though"],
            "addition": ["When", "After", "Once"]}
_BND_ADV = {"cause": ["therefore", "as a result", "consequently"],
            "contrast": ["however", "nevertheless", "even so"],
            "addition": ["moreover", "in addition", "furthermore"]}
_BND_CONJ = {"cause": "so", "contrast": "but", "addition": "and"}
_JOIN_STEM = ("Which choice most effectively joins the two ideas while following the "
              "conventions of standard English?")


@family(fill_in=False)
def bnd_join_whole(rng, difficulty):
    """Whole-sentence options: period / semicolon / dependent-clause joins."""
    a, b, rel = rng.choice(_BND)
    b_cap = cap(b)
    if difficulty == "hard":
        sub = rng.choice(_BND_SUB[rel])
        dep = f"{sub} {low(a)}"
        correct = (f"{dep}, {b}.", "Correct. A dependent (subordinate) clause is joined to "
                                   "the main clause with a comma.")
        ds = [(f"{dep}. {b_cap}.", "The first part is a dependent clause; ending it with a "
                                  "period leaves a sentence fragment."),
              (f"{dep}; {b}.", "A semicolon joins two independent clauses, but the first "
                               "part here is dependent, not independent."),
              (f"{dep}, and {b}.", "A dependent clause cannot be joined to the main clause "
                                   "with 'and'; that leaves the sentence without a main clause.")]
        expl = ("The opening is a dependent clause, so it attaches to the main clause with "
                "a comma; a period makes a fragment and a semicolon wrongly treats it as "
                "independent.")
    elif difficulty == "medium":
        conj = _BND_CONJ[rel]
        variant = rng.choice(["semi", "conj"])
        if variant == "semi":
            correct = (f"{a}; {b}.", "Correct. A semicolon links two closely related "
                                     "independent clauses.")
        else:
            correct = (f"{a}, {conj} {b}.", f"Correct. A comma plus the coordinating "
                                            f"conjunction '{conj}' joins two independent clauses.")
        ds = [(f"{a}, {b}.", "Comma splice: a comma alone cannot join two independent clauses."),
              (f"{a} {b}.", "Run-on (fused sentence): the clauses need punctuation between them."),
              (f"{a}; {conj} {b}.", f"Don't pair a semicolon with the coordinating conjunction '{conj}'.")]
        expl = ("Both clauses are independent, so they need a semicolon or a comma plus a "
                "coordinating conjunction; a comma alone makes a splice and nothing makes a run-on.")
    else:
        conj = _BND_CONJ[rel]
        if rng.random() < 0.5:
            correct = (f"{a}. {b_cap}.", "Correct. Two independent clauses can stand as two "
                                         "separate sentences joined by a period.")
        else:
            correct = (f"{a}, {conj} {b}.", f"Correct. A comma plus the coordinating conjunction "
                                            f"'{conj}' joins two independent clauses.")
        ds = [(f"{a}, {b}.", "Comma splice: a comma alone cannot join two independent clauses."),
              (f"{a} {b}.", "Run-on (fused sentence): the two clauses need punctuation between them."),
              (f"{a}; {conj} {b}.", f"Don't pair a semicolon with a coordinating conjunction like '{conj}'.")]
        expl = ("Each clause is independent (it could stand alone), so separate them with a "
                "period or join them with a comma plus a conjunction, not a comma alone "
                "(splice) or nothing (run-on).")
    return build(rng, _JOIN_STEM, correct, ds, subskill="clause_joining",
                 explanation=expl, tags=["conventions", "boundaries"])


@family(fill_in=True)
def bnd_blank_junction(rng, difficulty):
    """The blank sits at the junction; options carry punctuation plus words."""
    a, b, rel = rng.choice(_BND)
    aw = a.split()
    bw = b.split()
    a_last, a_rest = aw[-1], " ".join(aw[:-1])
    b_first, b_rest = bw[0], " ".join(bw[1:])
    conj = _BND_CONJ[rel]
    kinds = {"easy": ["period", "semi"], "medium": ["semi", "conj"],
             "hard": ["conj", "semi_adv", "period_adv"]}[difficulty]
    kind = rng.choice(kinds)
    adv = rng.choice(_BND_ADV[rel])
    if kind == "period":
        correct = (f"{a_last}. {cap(b_first)}", "Correct. A period separates the two independent clauses.")
    elif kind == "semi":
        correct = (f"{a_last}; {b_first}", "Correct. A semicolon joins two related independent clauses.")
    elif kind == "conj":
        correct = (f"{a_last}, {conj} {b_first}", f"Correct. A comma and the coordinating "
                                                  f"conjunction '{conj}' join two independent clauses.")
    elif kind == "semi_adv":
        correct = (f"{a_last}; {adv}, {b_first}", f"Correct. A conjunctive adverb like '{adv}' "
                                                  "needs a semicolon before it and a comma after it.")
    else:
        correct = (f"{a_last}. {cap(adv)}, {b_first}", f"Correct. The clauses are separated by a "
                                                       f"period, and '{adv}' opens the new sentence.")
    pool = [
        (f"{a_last}, {b_first}", "Comma splice: a comma alone cannot join two independent clauses."),
        (f"{a_last} {b_first}", "Run-on: two independent clauses are fused with no punctuation."),
        (f"{a_last}; {conj} {b_first}", f"A semicolon should not be paired with the conjunction '{conj}'."),
        (f"{a_last}, {adv}, {b_first}", f"'{adv}' is a conjunctive adverb, not a conjunction; "
                                        "commas alone leave a comma splice."),
        (f"{a_last}; {conj}, {b_first}", f"A semicolon plus '{conj}' plus a comma piles up "
                                         "punctuation that does not belong together."),
        (f"{a_last}, {conj}, {b_first}", f"No comma should follow the conjunction '{conj}'."),
    ]
    pool.append((f"{a_last}, {conj} {adv}, {b_first}", f"'{conj}' and '{adv}' signal the same link; "
                                                       "pairing them is redundant and the comma "
                                                       "after the conjunction is wrong."))
    if kind in ("semi_adv", "period_adv"):
        ds = [pool[3], pool[0], pool[6]]
    elif kind == "conj":
        ds = [pool[0], pool[2], pool[5]]
    else:
        ds = [pool[0], pool[1], pool[2]]
    text = f"{a_rest} ___ {b_rest}."
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="clause_joining",
                 explanation=("Both halves are independent clauses, so they must be joined with a "
                              "period, a semicolon, or a comma plus a coordinating conjunction."),
                 tags=["conventions", "boundaries", "junction"])


@family(fill_in=True)
def bnd_conjunctive_adverb(rng, difficulty):
    """Conjunctive adverbs (however, therefore) need a semicolon, not a comma."""
    a, b, rel = rng.choice(_BND)
    adv = rng.choice(_BND_ADV[rel])
    sub = rng.choice(_BND_SUB[rel])
    conj = _BND_CONJ[rel]
    if difficulty == "easy":
        correct = (f"; {adv},", f"Correct. '{adv}' is a conjunctive adverb, so a semicolon "
                                "comes before it and a comma after it.")
        ds = [(f", {adv},", "Comma splice: a conjunctive adverb does not have the joining "
                            "power of a conjunction."),
              (f" {adv},", "Run-on: nothing separates the two independent clauses."),
              (f", {conj} {adv},", f"'{conj}' and '{adv}' both signal the same link; "
                                   "the pairing is redundant and awkward.")]
        text = f"{a}___ {b}."
    elif difficulty == "medium":
        bw = b.split()
        b_first, b_rest = bw[0], " ".join(bw[1:])
        correct = (f"; {adv}, {b_first}", f"Correct. A semicolon joins the clauses and '{adv}' "
                                          "is set off with a comma.")
        ds = [(f", {adv}, {b_first}", "Comma splice: a conjunctive adverb cannot join clauses with commas alone."),
              (f", {conj} {adv}, {b_first}", f"'{conj}' and '{adv}' signal the same relationship; "
                                             "the pairing is redundant."),
              (f" {adv}, {b_first}", "Run-on: the independent clauses are fused.")]
        text = f"{a}___ {b_rest}."
    else:
        # adverb inside the second clause: "A. B-subject, however, rest."
        b_subj, b_rest = _split_subject(b)
        correct = (f". {cap(b_subj)}, {adv}, {b_rest}", f"Correct. A period ends the first "
                                                        f"sentence, and '{adv}' inside the "
                                                        "second is set off by commas.")
        ds = [(f", {b_subj}, {adv}, {b_rest}", "Comma splice between two independent clauses."),
              (f"; {b_subj}, {adv} {b_rest}", f"The semicolon is fine, but '{adv}' needs a "
                                              "comma on both sides when it interrupts a clause."),
              (f", {conj} {b_subj}, {adv}, {b_rest}", f"'{conj}' and '{adv}' both signal the same "
                                                      "relationship; one of them is redundant.")]
        text = f"{a}___."
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="clause_joining",
                 explanation=(f"Words like '{adv}' are conjunctive adverbs, not conjunctions: "
                              "they cannot join two independent clauses with a comma, so a "
                              "semicolon or period is required."),
                 tags=["conventions", "boundaries", "conjunctive-adverb"], est=50)


_BND_LISTS = [
    ("The exhibit features three local artists", ["Lena Marsh", "Omar Haddad", "Priya Sen"]),
    ("The committee approved three projects", ["a new footbridge", "a riverside park", "a branch library"]),
    ("The hike passes four landmarks", ["a waterfall", "an abandoned mill", "a stone chapel", "a lookout tower"]),
    ("The recipe calls for only three ingredients", ["flour", "butter", "sea salt"]),
    ("The course covers three periods", ["the early republic", "the industrial age", "the postwar decades"]),
    ("The lab studies three kinds of pollinators", ["bees", "moths", "hummingbirds"]),
    ("The festival awards prizes in three categories", ["documentary", "animation", "short fiction"]),
    ("The clinic offers three services at no cost", ["vision screening", "flu shots", "dental checkups"]),
    ("The orchestra performed works by three composers", ["Haydn", "Price", "Takemitsu"]),
    ("The report identifies three risks", ["rising costs", "staff turnover", "aging equipment"]),
]
_BND_EXPLAIN = [
    ("The results surprised the team", "every sample contained traces of copper"),
    ("The decision was easy", "the second site was closer to the river"),
    ("One detail stood out", "none of the witnesses had heard the alarm"),
    ("The reason is simple", "the bridge cannot bear heavy trucks"),
    ("The verdict was unanimous", "the design clearly deserved the prize"),
    ("The plan had a flaw", "it depended on a single supplier"),
    ("The crew faced a new problem", "the only road to the site had washed out"),
    ("The data told a clear story", "the colony had doubled in size"),
    ("The audience had one complaint", "the hall was far too cold"),
    ("The coach made an unusual request", "the team would practice in silence"),
    ("Her answer surprised the panel", "she had never taken a formal lesson"),
    ("The experiment had an obvious limitation", "it lasted only a single week"),
]


@family(fill_in=True)
def bnd_colon(rng, difficulty):
    """A colon after a complete clause introduces a list or an explanation."""
    if difficulty == "easy" or (difficulty == "medium" and rng.random() < 0.5):
        lead, items = rng.choice(_BND_LISTS)
        lst = ", ".join(items[:-1]) + f", and {items[-1]}"
        first = items[0]
        rest = lst[len(first):]
        correct = (f"{lead.split()[-1]}: {first}", "Correct. A colon follows a complete "
                                                   "clause to introduce the list.")
        ds = [(f"{lead.split()[-1]}; {first}", "A semicolon must have an independent clause "
                                                "on each side; a list is not a clause."),
              (f"{lead.split()[-1]}. {cap(first)}", "A period leaves the list standing alone "
                                                      "as a fragment."),
              (f"{lead.split()[-1]}, including: {first}", "A colon cannot follow 'including'; "
                                                           "the colon must come directly after "
                                                           "a complete clause.")]
        text = f"{' '.join(lead.split()[:-1])} ___{rest}."
        expl = ("The words before the blank form a complete sentence, so a colon can "
                "introduce the list that follows; a semicolon or period would leave a fragment.")
    else:
        lead, expl_clause = rng.choice(_BND_EXPLAIN)
        w = expl_clause.split()
        correct = (f"{lead.split()[-1]}: {w[0]}", "Correct. A colon after a complete clause "
                                                  "introduces the explanation that follows.")
        ds = [(f"{lead.split()[-1]}, {w[0]}", "Comma splice: two independent clauses cannot "
                                               "be joined by a comma alone."),
              (f"{lead.split()[-1]} {w[0]}", "Run-on: the two independent clauses are fused."),
              (f"{lead.split()[-1]}: and {w[0]}", "A colon should not be followed by 'and'; "
                                                   "the colon alone does the introducing.")]
        if difficulty == "hard":
            ds[1] = (f"{lead.split()[-1]} being {w[0]}",
                     "'being' is not a connector; this leaves a run-on with a dangling participle.")
        text = f"{' '.join(lead.split()[:-1])} ___ {' '.join(w[1:])}."
        expl = ("A colon can join two independent clauses when the second explains the first; "
                "a comma alone makes a splice.")
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="clause_joining",
                 explanation=expl, tags=["conventions", "boundaries", "colon"], est=50)


@family(fill_in=True)
def bnd_dependent(rng, difficulty):
    """Subordinate clause + main clause: fragment vs. correct comma join."""
    a, b, rel = rng.choice(_BND)
    sub = rng.choice(_BND_SUB[rel])
    conj = _BND_CONJ[rel]
    pool = ()
    if difficulty == "easy":
        correct = (f"{low(a)}, {b}", f"Correct. The clause beginning with '{sub}' is dependent "
                                     "and is joined to the main clause with a comma.")
        ds = [(f"{low(a)}. {cap(b)}", "The first part is a dependent clause; a period leaves it "
                                      "as a fragment."),
              (f"{low(a)}; {b}", "A semicolon needs an independent clause on both sides."),
              (f"{low(a)}, {conj} {b}", f"A dependent clause cannot be joined with ', {conj}'; "
                                       "the sentence would have no main clause.")]
        text = f"{sub} ___."
    elif difficulty == "medium":
        # dependent clause second: no comma before most subordinators
        aw = a.split()
        a_first, a_rest = low(aw[0]), " ".join(aw[1:])
        correct = (f"{low(sub)} {a_first}", f"Correct. When the '{low(sub)}' clause comes second, "
                                            "it attaches without extra punctuation.")
        ds = [(f". {sub} {a_first}", f"'{sub} {low(a)}' cannot stand alone; it is a fragment.")]
        pool = [(f"; {low(sub)} {a_first}", "A semicolon cannot precede a dependent clause."),
                (f", {conj} {low(sub)} {a_first}", f"'{conj}' plus '{low(sub)}' doubles the connector "
                                                    "and leaves the structure muddled."),
                (f", {a_first}", "Comma splice: with no connecting word, a comma alone cannot join two independent clauses."),
                (f"{a_first}", "With no punctuation or connecting word, two sentences run together.")]
        text = f"{cap(b)} ___ {a_rest}."
    else:
        # relative clause fragment: "which" trap
        bw = b.split()
        b_first, b_rest = bw[0], " ".join(bw[1:])
        correct = (f"{conj} {b_first}", f"Correct. Two independent clauses joined by a comma and the "
                                        f"coordinating conjunction '{conj}'.")
        ds = [(f"which {b_first}", "Adding 'which' turns the second half into a relative clause "
                                   "that has nothing sensible to modify."),
              (f"{b_first}", "Comma splice: a comma alone cannot join independent clauses."),
              (f"being that {b_first}", "'being that' is nonstandard and does not properly join "
                                        "the two clauses.")]
        text = f"{a}, ___ {b_rest}."
    prompt = fill(text, conv_stem(rng))
    est = 45
    return build(rng, prompt, correct, ds, pool=pool, subskill="clause_joining",
                 explanation=("A dependent clause cannot stand alone as a sentence and cannot be "
                              "attached with a semicolon; it joins the main clause with a comma "
                              "(or no punctuation when it comes second)."),
                 tags=["conventions", "boundaries", "dependent-clause"], est=est)


# (lead, clause A, clause B, relation, close) — coherent 3-sentence mini-passages
_BND_PASS = [
    ("Honeybees communicate the location of flowers with a dance.",
     "A scout performs a looping figure eight on the comb", "the angle of the loop points toward the food", "addition",
     "Other bees then fly off in that direction."),
    ("The town library was built in 1911 with a gift from a local merchant.",
     "The reading room still has its original oak tables", "the lighting was replaced last year", "contrast",
     "Visitors rarely notice the change."),
    ("Mangrove forests line much of the island's southern coast.",
     "Their tangled roots slow incoming waves", "the shoreline behind them erodes far less", "cause",
     "Planners now protect the forests as a flood defense."),
    ("Nina spent the summer cataloging her grandmother's recipes.",
     "Many of the cards were written in pencil", "a few had faded almost completely", "addition",
     "She scanned each one before the writing disappeared."),
    ("The city's bike-share program launched in April.",
     "Riders took twelve thousand trips in the first week", "most of those trips replaced short car rides", "addition",
     "Officials plan to add fifty more stations by fall."),
    ("The telescope's original mirror measured two meters across.",
     "Engineers replaced it with a four-meter mirror", "the instrument's resolution doubled", "cause",
     "Astronomers immediately requested more observing time."),
    ("The marsh had lost nearly half its area since 1990.",
     "Volunteers replanted native grasses two springs ago", "bird sightings rose the following year", "cause",
     "The count is repeated every May."),
    ("Caleb's robotics team entered its first regional competition in March.",
     "The robot's arm jammed during the opening round", "the team finished in the top ten anyway", "contrast",
     "They have already started redesigning the arm."),
    ("The bakery's sourdough starter is more than forty years old.",
     "The owners feed it every morning before dawn", "the loaves it produces sell out by noon", "addition",
     "Regulars arrive early to be sure of a loaf."),
    ("A small startup designed the city's new transit app.",
     "The app was free to download", "it earned revenue through partnerships with cafés near each stop", "contrast",
     "Investors took notice within months."),
    ("The old lighthouse stopped operating in 1987.",
     "Its lamp was automated decades ago", "a keeper still lives on the island", "contrast",
     "She leads tours for visitors every summer."),
    ("The coral nursery was built in a shallow lagoon.",
     "Divers grow fragments on underwater frames", "they replant the fragments on damaged reefs", "sequence",
     "More than seventy percent survive."),
]


@family(fill_in=True)
def bnd_passage(rng, difficulty):
    """Three-sentence passage; the junction blank is in the middle sentence."""
    lead, a, b, rel, close = rng.choice(_BND_PASS)
    conj = {"cause": "so", "contrast": "but", "addition": "and", "sequence": "and then"}[rel]
    adv = {"cause": "as a result", "contrast": "however", "addition": "in addition",
           "sequence": "then"}[rel]
    aw, bw = a.split(), b.split()
    a_last, a_rest = aw[-1], " ".join(aw[:-1])
    b_first, b_rest = bw[0], " ".join(bw[1:])
    kind = rng.choice({"easy": ["period", "semi"], "medium": ["semi", "conj", "period"],
                       "hard": ["conj", "semi_adv"]}[difficulty])
    if kind == "period":
        correct = (f"{a_last}. {cap(b_first)}", "Correct. A period separates the two independent clauses.")
    elif kind == "semi":
        correct = (f"{a_last}; {b_first}", "Correct. A semicolon joins two related independent clauses.")
    elif kind == "conj":
        correct = (f"{a_last}, {conj} {b_first}", f"Correct. A comma plus '{conj}' joins the two "
                                                  "independent clauses.")
    else:
        correct = (f"{a_last}; {adv}, {b_first}", f"Correct. '{adv}' is a conjunctive adverb, so "
                                                  "it follows a semicolon and takes a comma.")
    ds_all = [(f"{a_last}, {b_first}", "Comma splice: a comma alone cannot join two independent clauses."),
              (f"{a_last} {b_first}", "Run-on: the independent clauses are fused."),
              (f"{a_last}; {conj} {b_first}", f"A semicolon should not be paired with '{conj}'."),
              (f"{a_last}, {adv}, {b_first}", f"'{adv}' does not have the joining power of a "
                                              "conjunction; this is a comma splice.")]
    if rel == "sequence":                   # "and then then"
        ds_all.append((f"{a_last} {adv}, {b_first}", f"'{adv}' does not join two clauses, so nothing ends the first one."))
    else:
        ds_all.append((f"{a_last}, {conj} {adv}, {b_first}", f"'{conj}' and '{adv}' signal the same "
                                                             "link; pairing them is redundant."))
    ds = ds_all[:3] if kind != "semi_adv" else [ds_all[3], ds_all[0], ds_all[4]]
    if difficulty == "hard" and kind == "conj":
        ds = [ds_all[0], ds_all[3], ds_all[2]]
    text = f"{lead} {a_rest} ___ {b_rest}. {close}"
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="clause_joining",
                 explanation=("The middle sentence contains two independent clauses, which must be "
                              "separated by a period or semicolon or joined with a comma and a "
                              "coordinating conjunction."),
                 tags=["conventions", "boundaries", "passage"], est=55)


# =========================================================================== #
# PUNCTUATION
# =========================================================================== #
_SING_NOUNS = [
    ("scientist", "scientist's"), ("city", "city's"), ("author", "author's"),
    ("company", "company's"), ("teacher", "teacher's"), ("gardener", "gardener's"),
    ("artist", "artist's"), ("coach", "coach's"), ("school", "school's"),
    ("engineer", "engineer's"), ("designer", "designer's"), ("committee", "committee's"),
]
_PLUR_NOUNS = [
    ("students", "students'"), ("workers", "workers'"), ("birds", "birds'"),
    ("teachers", "teachers'"), ("players", "players'"), ("residents", "residents'"),
    ("artists", "artists'"), ("companies", "companies'"), ("neighbors", "neighbors'"),
    ("divers", "divers'"),
]
_IRREG_PLUR = [("children", "children's"), ("women", "women's"), ("people", "people's"),
               ("mice", "mice's")]
_POSS_FRAMES = [
    "The {n} ___ discovery surprised everyone",
    "Nobody expected the {n} ___ schedule to change at the last minute",
    "The {n} ___ design won several awards",
    "Over the years the {n} ___ reputation grew steadily",
    "The {n} ___ results were published online in March",
    "Judges praised the {n} ___ performance",
    "The {n} ___ request was approved after a short debate",
]
# Determiners that fix the owner's number, so exactly one possessive form fits
# ("this player's", "the three players'"). Without them "The ___ reputation"
# took either "player's" or "players'" and the key was a coin flip.
_POSS_DET = {"singular": ["this", "each"],
             "plural": ["the two", "the three", "the four", "both", "these"]}
_POSS_ITEMS = ["discovery", "schedule", "design", "reputation", "results", "performance",
               "request"]


@family(fill_in=True)
def punct_possessive(rng, difficulty):
    """Possessive apostrophes: singular, plural, irregular plural."""
    if difficulty == "easy":
        base, poss = rng.choice(_SING_NOUNS)
        kind = "singular"
    elif difficulty == "medium":
        base, poss = rng.choice(_SING_NOUNS + _PLUR_NOUNS)
        kind = "plural" if base.endswith("s") else "singular"
    else:
        base, poss = rng.choice(_PLUR_NOUNS + _IRREG_PLUR)
        kind = "irregular plural" if base in dict(_IRREG_PLUR) else "plural"
    frame = rng.choice(_POSS_FRAMES)
    item = frame.split("___ ")[1].split()[0]
    pre, post = frame.split(" ___ ")
    lead, _the = pre.replace(" {n}", "").rsplit(" ", 1) if " the {n}" in pre else ("", pre)
    det = rng.choice(_POSS_DET["singular" if kind == "singular" else "plural"])
    pre = f"{lead} {det}" if lead else cap(det)
    if kind == "singular":
        ds = [(f"{base}s", "A plain -s makes a plural, not a possessive."),
              (f"{base}s'", "This puts the apostrophe after a plural -s, but the owner is singular."),
              (f"{base}", "The plain noun does not show possession.")]
    elif kind == "plural":
        ds = [(f"{base[:-1]}'s", "This marks a single owner, but the owner here is plural."),
              (f"{base}'s", "Do not add 's to a plural that already ends in -s."),
              (f"{base}", "The plain plural does not show possession.")]
    else:
        ds = [(f"{base}s'", f"'{base}' is already plural; adding -s' is a double plural."),
              (f"{base}'", f"'{base}' does not end in -s, so it takes 's, not a bare apostrophe."),
              (f"{base}", "The plain noun does not show possession.")]
    correct = (poss, f"Correct. A {kind} noun shows possession with "
                     f"{'just an apostrophe after the -s' if kind == 'plural' else chr(39) + 's'}.")
    text = f"{pre} ___ {post}."
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation",
                 explanation=(f"The noun owns the {item}, so it needs a possessive form: "
                              f"'s for a singular (or irregular plural) noun, a bare apostrophe "
                              "after a plural -s."),
                 tags=["conventions", "punctuation", "possessive"])


_ITS = [
    ("The company announced that ___ profits had doubled", "poss"),
    ("The museum reopened ___ east wing after a two-year renovation", "poss"),
    ("The spacecraft adjusted ___ course as it approached the moon", "poss"),
    ("The orchestra tuned ___ instruments before the concert began", "poss"),
    ("The city repaved ___ oldest streets last summer", "poss"),
    ("The novel earned praise for ___ vivid descriptions of the coast", "poss"),
    ("The committee defended ___ decision at the public meeting", "poss"),
    ("The river changed ___ course after the flood", "poss"),
    ("The lab reported that ___ unlikely the samples were contaminated", "contr"),
    ("Residents say ___ been years since the fountain last worked", "contr"),
    ("The forecast suggests ___ going to rain all weekend", "contr"),
    ("Critics agree that ___ the director's most ambitious film", "contr"),
    ("The guide warned that ___ easy to lose the trail in fog", "contr"),
    ("Everyone knows ___ the first warm day of spring", "contr"),
]


@family(fill_in=True)
def punct_its(rng, difficulty):
    """its (possessive) vs. it's (it is / it has)."""
    text, kind = rng.choice(_ITS)
    nonword = ("its'", "'its'' is not a word.")
    if kind == "poss":
        correct = ("its", "Correct. The possessive 'its' has no apostrophe.")
        ds = [("it's", "'it's' means 'it is' or 'it has,' which makes no sense here.")]
        pool = [nonword,
                ("it", "'it' names the owner but does not show that the owner has anything."),
                ("their", "'their' is plural, but the owner is a singular noun."),
                ("they're", "'they're' means 'they are,' which makes no sense here."),
                ("there", "'there' points to a place; it does not show ownership.")]
        expl = "The pronoun shows ownership, so it is the possessive 'its' (no apostrophe)."
    else:
        correct = ("it's", "Correct. 'it's' is the contraction of 'it is' or 'it has.'")
        ds = [("its", "The possessive 'its' cannot replace 'it is' or 'it has.'")]
        pool = [nonword,
                ("it", "'it' alone leaves the clause without a verb."),
                ("they're", "'they're' means 'they are,' but nothing plural is meant here."),
                ("their", "'their' shows ownership; the clause needs a subject and a verb.")]
        expl = "Read the sentence with 'it is' or 'it has' in the blank: it works, so 'it's' is correct."
    if difficulty != "easy":
        close = rng.choice(["The announcement surprised no one.", "Few people noticed at first.",
                            "The news spread quickly."])
        lead = rng.choice(["According to the latest newsletter, ", "As the report explains, ",
                           "By most accounts, "])
        text = lead + low(text)
        if difficulty == "hard":
            text = f"{text}. {close}"
            text = text.replace(". .", ".")
        else:
            text = f"{text}."
    else:
        text = f"{text}."
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="punctuation",
                 explanation=expl, tags=["conventions", "punctuation", "its-its"])


_APPOS = [
    ("The author", "a former journalist", "grew up in a fishing village"),
    ("The bridge", "the longest in the region", "closed for repairs last spring"),
    ("Priya Sen", "the lab's youngest researcher", "presented the findings"),
    ("The festival", "now in its twentieth year", "draws visitors from three states"),
    ("The violin", "made in 1721", "sold at auction for a record price"),
    ("Mount Harlan", "the tallest peak in the park", "is hidden by clouds most mornings"),
    ("The new library", "designed by a local firm", "opened to the public in May"),
    ("Coach Ruiz", "who retired last year", "returned to lead the final practice"),
    ("The recipe", "handed down from her grandmother", "calls for a pinch of nutmeg"),
    ("The mural", "painted by students in 1998", "was restored this summer"),
    ("The telescope", "the largest of its kind", "can detect planets around distant stars"),
    ("Theo Alvarez", "a second-year architecture student", "won the design competition"),
]


@family(fill_in=True)
def punct_nonrestrictive(rng, difficulty):
    """A nonessential appositive needs a matching pair of commas (or dashes)."""
    head, app, pred = rng.choice(_APPOS)
    style = "comma" if difficulty == "easy" else rng.choice(["comma", "dash"])
    if style == "comma":
        correct = (f", {app},", "Correct. A nonessential phrase is set off by a comma on each side.")
        ds = [(f", {app}", "The phrase needs a closing comma as well as an opening one."),
              (f" {app},", "The phrase needs an opening comma as well as a closing one."),
              (f", being {app},", "Adding 'being' is wordy and unidiomatic; the appositive "
                                   "stands on its own between commas.")]
    else:
        correct = (f" — {app} —", "Correct. A pair of dashes can set off a nonessential phrase, "
                                  "as long as both dashes are present.")
        ds = [(f" — {app},", "The punctuation must match on both sides: a dash cannot be "
                              "paired with a comma."),
              (f", {app} —", "The punctuation must match on both sides: a comma cannot be "
                              "paired with a dash."),
              (f" — being {app} —", "Adding 'being' is wordy and unidiomatic; the phrase "
                                     "stands on its own between the dashes.")]
    text = f"{head}___ {pred}."
    if difficulty == "hard":
        text = text + " " + rng.choice(["Few people know the story.", "The detail is easy to miss.",
                                        "Guides mention it on every tour."])
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation",
                 explanation=(f"'{app}' is extra information that could be lifted out, so it "
                              "is enclosed by a matched pair of commas or dashes."),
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
    """Commas in a series of three (and the no-comma-before-the-first-item rule)."""
    lead, items, tail = rng.choice(_SERIES)
    a, b, c = items
    correct = (f"{a}, {b}, and {c}", "Correct. Items in a series are separated by commas, "
                                     "with 'and' before the last item.")
    ds = [(f"{a} {b} and {c}", "A series of three needs commas between the items."),
          (f"{a}, {b} and, {c}", "A comma never follows 'and' in a series."),
          (f"{a}, {b}, and, {c}", "No comma belongs after 'and' in a series.")]
    if difficulty != "easy":
        ds[0] = (f", {a}, {b}, and {c}", "No comma should separate the verb from the list that "
                                          "follows it.")
    if difficulty == "hard":
        ds[1] = (f"{a}; {b}; and {c}", "Semicolons separate list items only when the items "
                                       "themselves contain commas; plain items take commas.")
    text = f"{lead} ___{tail}."
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation",
                 explanation=("Separate the items of a simple series with commas; do not put a "
                              "comma before the first item or after 'and'."),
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


# (opening dependent clause without its last word, that word, main subject, rest). The
# contrast case for the family: here one comma is needed, so "no comma" is not a rule
# that works, and the right answer is not always the option with the fewest marks.
_ONE_COMMA = [
    ("When the storm finally", "passed", "the crew", "returned to the dock"),
    ("Because the road had", "flooded", "the school", "opened two hours late"),
    ("As the tide", "rose", "the divers", "climbed back into the boat"),
    ("After the last guests", "left", "the staff", "folded the chairs"),
    ("Although the trail is", "short", "the climb", "takes most hikers an hour"),
    ("Once the glue has", "dried", "the frame", "can hold a heavy mirror"),
    ("If the test batch", "fails", "the baker", "starts over with new yeast"),
    ("While the orchestra", "rehearsed", "the stagehands", "hung the lights"),
    ("Before the museum", "opens", "the guards", "check every window"),
    ("Since the new bridge", "opened", "the ferry", "has carried half as many cars"),
    ("Until the parts", "arrive", "the old pump", "will run at half speed"),
    ("When the whistle", "blew", "the players", "left the field"),
    ("Because the soil was", "dry", "the seeds", "sprouted a week late"),
    ("Although the letter was", "short", "the reply", "ran to six pages"),
    ("Whenever the river", "rises", "the farmers", "move their cattle uphill"),
    ("Because the only key was", "lost", "the locksmith", "drilled out the lock"),
    ("Although the engine was", "cold", "the truck", "started on the first try"),
    ("When the second bell", "rang", "the actors", "took their places"),
    ("If the wind", "shifts", "the balloon crew", "waits another day"),
    ("After the last frost", "ended", "the growers", "moved the trays outside"),
    ("As the lights", "dimmed", "the audience", "stopped talking"),
    ("Unless the snow", "melts", "the upper trail", "stays closed until June"),
    ("Because the map was", "old", "the route", "took them past a missing bridge"),
    ("Before the paint", "dried", "a gust", "covered the porch with leaves"),
]


@family(fill_in=True)
def punct_no_comma(rng, difficulty):
    """Commas only where they belong: none inside subject-verb-object, one after an
    opening dependent clause."""
    if rng.random() < 0.3:
        subj, verb, obj = rng.choice(_NO_COMMA)
        correct = (f"{verb}", "Correct. No comma separates a subject from its verb or a verb "
                              "from its object.")
        ds = [(f", {verb}", "A comma must not separate the subject from its verb."),
              (f"{verb},", "A comma must not separate the verb from its object."),
              (f", {verb},", "Commas around the verb wrongly cut it off from both subject and object.")]
        pool = ()
        if difficulty == "easy":
            text = f"{subj} ___ {obj}."
        else:
            lead = rng.choice(["Despite the forecast, ", "As the records show, ", "In the end, "])
            text = f"{lead}{low(subj)} ___ {obj}."
        expl = ("Commas set off extra material; they never split the core of a "
                "clause (subject, verb, object).")
    else:
        opening, word, subj, rest = rng.choice(_ONE_COMMA)
        correct = (f"{word}, {subj}", "Correct. One comma marks the end of the opening dependent clause, and "
                                      "nothing separates the main subject from its verb.")
        ds = [(f"{word}, {subj},", "The first comma is right, but the second one splits the main subject from its verb.")]
        pool = [(f"{word} {subj}", "Without a comma the opening clause runs straight into the main clause."),
                (f"{word}; {subj}", "A semicolon needs an independent clause on each side; the opening clause is dependent."),
                (f"{word}. {cap(subj)}", "A period leaves the opening clause as a fragment."),
                (f"{word} {subj},", "The comma is in the wrong place: it splits the main subject from its verb and "
                                    "leaves the opening clause unmarked.")]
        text = f"{opening} ___ {rest}."
        if difficulty == "hard":
            text = text + " " + rng.choice(["The log records the exact time.", "Nobody had planned for it.",
                                            "It has happened twice since then."])
        expl = ("An opening dependent clause ends with one comma. No comma goes between the main subject "
                "and its verb.")
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="punctuation",
                 explanation=expl,
                 tags=["conventions", "punctuation", "unnecessary-comma"])


@family(fill_in=True, small_space=True)
def punct_passage(rng, difficulty):
    """Mini passage mixing possessives and its/it's with the blank mid-passage."""
    cases = [
        ("The city's oldest bakery sits at the end of Harbor Street.",
         "ovens, built in 1931, still work", "its", "Its",
         "Tourists line up outside before the doors open."),
        ("Many sea turtles return to the beach where they hatched.",
         "sense of direction depends on Earth's magnetic field", "turtle's", "A turtle's",
         "Researchers tag the females to track their journeys."),
        ("The school's robotics team meets in a converted woodshop.",
         "designs have won three regional titles", "students'", "The students'",
         "A fourth competition is scheduled for March."),
        ("The lighthouse was automated in 1987.",
         "lamp now switches on by itself at dusk", "its", "Its",
         "A keeper still lives on the island."),
        ("Three companies bid on the harbor contract.",
         "proposals were reviewed over the summer", "companies'", "The companies'",
         "The council chose the lowest bid."),
        ("The children planted a vegetable garden behind the library.",
         "beans climbed the fence by July", "children's", "The children's",
         "The harvest was donated to a food bank."),
        ("Mateo's grandmother taught him to carve wooden birds.",
         "tools now hang above his own workbench", "grandmother's", "His grandmother's",
         "He has carved more than two hundred birds."),
        ("The orchestra's spring tour visited six cities.",
         "final concert sold out in an hour", "orchestra's", "The orchestra's",
         "Recordings will be released next year."),
        ("The coastal trail reopened after a year of repairs.",
         "new footbridges were built by local carpenters", "trail's", "The trail's",
         "Hikers returned within days."),
        ("Two divers mapped the sunken ferry last summer.",
         "photographs were published in a regional magazine", "divers'", "The divers'",
         "A museum has asked to display them."),
        ("The weather station on the ridge has operated since 1952.",
         "instruments are checked every morning at six", "its", "Its",
         "Records from the station fill forty binders."),
        ("The women who founded the clinic were all nurses.",
         "names are carved above the entrance", "women's", "The women's",
         "A plaque inside tells their story."),
    ]
    lead, rest, poss, opener, close = rng.choice(cases)
    pre = opener[:-len(poss)] if opener.endswith(poss) else ""
    if poss == "its":
        c = cap if difficulty != "hard" else low
        correct = (c("its"), "Correct. The possessive 'its' takes no apostrophe.")
        ds = [(c("it's"), "'It's' means 'it is,' which does not fit."),
              (c("its'"), "'Its'' is not a word."),
              (c("their"), "'Their' is plural, but the owner is singular.")]
        pre = ""
    else:
        base = poss[:-1] if poss.endswith("s'") else poss[:-2]
        if poss.endswith("s'"):
            correct = (poss, "Correct. A plural noun ending in -s takes a bare apostrophe to show possession.")
            ds = [(f"{base[:-1]}'s", "This marks one owner, but the owner here is plural."),
                  (f"{base}'s", "Do not add 's to a plural that already ends in -s."),
                  (f"{base}", "The plain plural does not show possession.")]
        else:
            correct = (poss, "Correct. A singular noun shows possession with 's.")
            ds = [(f"{base}s", "A plain -s makes a plural, not a possessive."),
                  (f"{base}s'", "The apostrophe-after-s form is for plural owners."),
                  (f"{base}", "The plain noun does not show possession.")]
    mid = f"{pre}___ {rest}."
    if difficulty == "easy":
        text = f"{lead} {mid}"
    elif difficulty == "medium":
        text = f"{lead} {mid} {close}"
    else:
        filler = rng.choice([" As visitors soon learn, ", " Perhaps surprisingly, ", " As the staff like to point out, "])
        text = f"{lead}{filler}{low(mid) if not mid.startswith('___') else mid} {close}"
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation",
                 explanation=("Decide who owns what and whether the owner is singular or plural; "
                              "then place the apostrophe accordingly (and remember 'its' has none)."),
                 tags=["conventions", "punctuation", "passage"], est=55)


_DASH_PAIR = [
    ("The bridge", "built in 1902", "still carries traffic every day"),
    ("The novel", "her third in five years", "was finished in a rented cabin"),
    ("The reef", "once nearly lifeless", "now shelters dozens of fish species"),
    ("Our guide", "a retired geologist", "pointed out fossils in the cliff"),
    ("The engine", "rebuilt by volunteers", "started on the first try"),
    ("The mural", "forty feet long", "covers the entire north wall"),
    ("The festival", "now in its tenth year", "fills every hotel in town"),
    ("The telescope", "the largest in the hemisphere", "sits on a remote plateau"),
    ("The recipe", "handed down for four generations", "uses no sugar at all"),
    ("Her cousin", "a pilot for a regional airline", "flew in for the ceremony"),
    ("The orchard", "planted after the war", "still produces every autumn"),
    ("The tunnel", "nearly a mile long", "was dug entirely by hand"),
]


@family(fill_in=True)
def punct_paired(rng, difficulty):
    """Interrupting phrase: punctuation must match on both sides."""
    head, phrase, pred = rng.choice(_DASH_PAIR)
    kind = rng.choice(["comma", "dash", "paren"]) if difficulty != "easy" else "comma"
    opts = {"comma": (f", {phrase},", "a pair of commas"),
            "dash": (f" — {phrase} —", "a pair of dashes"),
            "paren": (f" ({phrase})", "parentheses")}
    ctext, label = opts[kind]
    correct = (ctext, f"Correct. {cap(label)} enclose the interrupting phrase, matching on both sides.")
    mism = [(f", {phrase} —", "A comma cannot be paired with a dash; the punctuation must match."),
            (f" — {phrase},", "A dash cannot be paired with a comma; the punctuation must match."),
            (f" ({phrase},", "A parenthesis cannot be closed with a comma."),
            (f", {phrase}", "The closing punctuation is missing, so the phrase runs into the verb."),
            (f" — {phrase}", "The closing dash is missing."),
            (f"; {phrase};", "Semicolons cannot enclose a phrase; they join independent clauses.")]
    rng.shuffle(mism)
    ds = [m for m in mism if m[0] != ctext][:2]
    ds.append((f", {phrase}, which", "Adding 'which' turns the rest of the sentence into a "
                                     "relative clause and leaves no main verb."))
    if difficulty == "hard":
        pred = pred + rng.choice([", much to everyone's relief", ", as the plaque explains",
                                  ", or so the story goes"])
    text = f"{head}___ {pred}."
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation",
                 explanation=("Whatever opens an interruption must also close it: two commas, "
                              "two dashes, or a pair of parentheses."),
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


_BND_MORE = [
    ("The ferry runs only twice a day in winter", "islanders plan their errands carefully", "cause"),
    ("The violinist broke a string during the finale", "she finished the piece on three strings", "contrast"),
    ("The town repaved Main Street last spring", "the potholes are already returning", "contrast"),
    ("The archive digitized its oldest maps", "scholars abroad can now consult them", "cause"),
    ("The storm knocked out power for two days", "the bakery kept its wood oven running", "contrast"),
    ("The garden club planted milkweed along the fence", "monarch butterflies returned within a month", "cause"),
    ("The lecture hall seats three hundred", "the talk drew twice that many", "contrast"),
    ("The river ferry was replaced by a bridge", "the old pilings still stand in the shallows", "addition"),
    ("The choir rehearses in a converted barn", "the acoustics are surprisingly good", "addition"),
    ("The telescope sits on a remote plateau", "astronomers travel for days to reach it", "cause"),
    ("The bakery introduced a rye loaf in March", "it outsold every other bread by June", "cause"),
    ("The marathon course climbs two long hills", "most runners slow dramatically after mile twenty", "cause"),
    ("The museum's new wing cost twice the estimate", "attendance has more than doubled", "contrast"),
    ("The clinic extended its evening hours", "fewer patients now use the emergency room", "cause"),
    ("The lighthouse keeper retired in 1987", "a volunteer still climbs the stairs each night", "contrast"),
    ("The robotics team practiced for six months", "its robot stalled in the first round", "contrast"),
]
_BND.extend(_BND_MORE)
_BND_SUBJ_WORDS.update({"she": 1, "the potholes": 2, "scholars abroad": 2, "the bakery": 2,
                        "monarch butterflies": 2, "the talk": 2, "the old pilings": 3,
                        "the acoustics": 2, "astronomers": 1, "it": 1, "most runners": 2,
                        "attendance": 1, "fewer patients": 2, "a volunteer": 2, "its robot": 2,
                        "islanders": 1})


@family(fill_in=True)
def bnd_mark_choice(rng, difficulty):
    """Semicolon vs. colon vs. dash vs. comma: only one mark fits the structure."""
    if rng.random() < 0.5:
        # a list follows a complete clause -> colon
        lead, items = rng.choice(_BND_LISTS)
        lst = ", ".join(items[:-1]) + f", and {items[-1]}"
        first = items[0]
        rest = lst[len(first):]
        last = lead.split()[-1]
        correct = (f"{last}: {first}", "Correct. A colon after a complete clause introduces a list.")
        ds = [(f"{last}; {first}", "A semicolon must have an independent clause on each side."),
              (f"{last} — {first}", "A dash can introduce a list only when the list is a short, "
                                    "emphatic afterthought; here the formal introduction of a "
                                    "numbered set calls for a colon.") if difficulty == "hard" else
              (f"{last}, {first}", "A comma cannot introduce a list that has been announced by a "
                                   "number ('three ...')."),
              (f"{last}. {cap(first)}", "A period leaves the list standing alone as a fragment.")]
        text = f"{' '.join(lead.split()[:-1])} ___{rest}."
        expl = "A complete clause followed by an announced list takes a colon."
    else:
        a, b, rel = rng.choice(_BND)
        adv = rng.choice(_BND_ADV[rel])
        aw, bw = a.split(), b.split()
        a_last, a_rest = aw[-1], " ".join(aw[:-1])
        b_first, b_rest = bw[0], " ".join(bw[1:])
        correct = (f"{a_last}; {adv}, {b_first}", f"Correct. Two independent clauses linked by the "
                                                  f"conjunctive adverb '{adv}' take a semicolon.")
        ds = [(f"{a_last}: {adv}, {b_first}", "A colon introduces an explanation or list; it does not "
                                              "join clauses through a conjunctive adverb."),
              (f"{a_last}, {adv}, {b_first}", "Comma splice: a conjunctive adverb cannot join clauses with commas."),
              (f"{a_last} — {adv} — {b_first}", "Dashes set off an interruption; they cannot join two "
                                                "independent clauses this way.")]
        text = f"{a_rest} ___ {b_rest}."
        expl = ("Two independent clauses joined by a conjunctive adverb need a semicolon before the "
                "adverb; colons, commas, and dashes do not do that job.")
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="clause_joining",
                 explanation=expl, tags=["conventions", "boundaries", "mark-choice"], est=50)


@family(fill_in=False)
def bnd_splice_repair(rng, difficulty):
    """Repair a comma splice; options are whole sentences, one uses the adverb correctly."""
    a, b, rel = rng.choice(_BND)
    adv = rng.choice(_BND_ADV[rel])
    conj = _BND_CONJ[rel]
    correct = (f"{a}; {adv}, {b}.", f"Correct. A semicolon joins the clauses and '{adv}' is set off by a comma.")
    ds = [(f"{a}, {adv}, {b}.", "Comma splice: '" + adv + "' is an adverb, not a conjunction."),
          (f"{a}, {adv}; {b}.", "The semicolon is in the wrong place; it must come before the adverb."),
          (f"{a} {adv}, {b}.", "Run-on: nothing separates the two independent clauses.")]
    if difficulty == "hard":
        ds[2] = (f"{a}, {conj} {adv}, {b}.", f"'{conj}' and '{adv}' signal the same link; pairing them is redundant.")
    if difficulty != "easy":
        ds[0] = (f"{a}; {conj} {adv}, {b}.", f"A semicolon should not be followed by the conjunction '{conj}'.")
    prompt = (f"{a}, {adv}, {b}.\n\nThe sentence above contains a comma splice. Which choice "
              "corrects it while keeping the transition?")
    return build(rng, prompt, correct, ds, subskill="clause_joining",
                 explanation=("A conjunctive adverb such as '" + adv + "' needs a semicolon (or period) "
                              "before it and a comma after it."),
                 tags=["conventions", "boundaries", "splice-repair"], est=50)


_BND_FRAG = [
    ("Having reviewed the budget for a week,", "the committee approved it without changes",
     "approving it without changes", "which the committee approved without changes",
     "the committee approving it without changes"),
    ("Built on a bluff above the harbor,", "the lighthouse is visible for twenty miles",
     "visible for twenty miles", "which is visible for twenty miles",
     "the lighthouse visible for twenty miles"),
    ("After the last ferry had left,", "the island fell silent",
     "the island falling silent", "which left the island silent",
     "the silence of the island"),
    ("Hoping to attract younger readers,", "the magazine redesigned its cover",
     "redesigning its cover", "which redesigned its cover",
     "the magazine redesigning its cover"),
    ("Although the trail is short,", "it climbs nearly two thousand feet",
     "climbing nearly two thousand feet", "which climbs nearly two thousand feet",
     "its climb of nearly two thousand feet"),
    ("Because the river had flooded the lower fields,", "the farmers planted on the ridge",
     "the farmers planting on the ridge", "who planted on the ridge",
     "planting on the ridge instead"),
    ("Wrapped in a fog that lasted all morning,", "the harbor was nearly invisible",
     "nearly invisible", "which was nearly invisible",
     "the harbor nearly invisible"),
    ("Once the mural was finished,", "the city held a small ceremony",
     "the city holding a small ceremony", "which the city celebrated with a ceremony",
     "a small ceremony by the city"),
    ("Trained as a chemist,", "Rosa approaches cooking like an experiment",
     "approaching cooking like an experiment", "who approaches cooking like an experiment",
     "Rosa's approach to cooking as an experiment"),
    ("While the orchestra tuned,", "the audience settled into its seats",
     "the audience settling into its seats", "which settled the audience into its seats",
     "the settling of the audience"),
    ("Discovered in a flea market,", "the painting turned out to be worth a fortune",
     "turning out to be worth a fortune", "which turned out to be worth a fortune",
     "the painting worth a fortune"),
    ("Even though the forecast promised sun,", "a thunderstorm rolled in by noon",
     "a thunderstorm rolling in by noon", "which rolled in by noon",
     "the arrival of a thunderstorm by noon"),
]


@family(fill_in=True)
def bnd_fragment_clause(rng, difficulty):
    """Fragment repair: the blank must hold a complete main clause."""
    opening, main, w_ing, w_which, w_noun = rng.choice(_BND_FRAG)
    correct = (main, "Correct. This supplies a subject and a finite verb, giving the sentence a main clause.")
    ds = [(w_ing, "An -ing phrase has no finite verb, so the sentence remains a fragment."),
          (w_which, "A 'which'/'who' clause is subordinate; the sentence still has no main clause."),
          (w_noun, "A noun phrase alone cannot serve as the main clause.")]
    text = f"{opening} ___."
    if difficulty != "easy":
        text = rng.choice(["Few people know the story. ", "The reason is simple. ",
                           "The details are worth recalling. "]) + text
    if difficulty == "hard":
        text = text + " " + rng.choice(["Nobody objected.", "The decision was unanimous.",
                                        "The story is still told today."])
    stem = rng.choice(["Which choice completes the text so that it is a complete sentence?",
                       conv_stem(rng)])
    return build(rng, fill(text, stem), correct, ds, subskill="clause_joining",
                 explanation=("The opening phrase is subordinate, so what follows the comma must be an "
                              "independent clause with its own subject and verb."),
                 tags=["conventions", "boundaries", "fragment"], est=50)


# =========================================================================== #
# v2.1 ADDITIONS — SUBJECT-VERB AGREEMENT
# =========================================================================== #
_SVA_OF.extend([
    ("The price of the tickets", False, "t"), ("The flavor of the peppers", False, "t"),
    ("The history of the islands", False, "t"), ("The manager of the stores", False, "p"),
    ("The spokesperson for the unions", False, "p"), ("The pilot of the gliders", False, "p"),
    ("The keys to the cabinet", True, "t"), ("The branches of the old oak", True, "t"),
    ("The members of the council", True, "p"), ("The guards at the gate", True, "p"),
    ("The photographs in the album", True, "t"), ("The ferries across the bay", True, "t"),
])
_SVA_QTY = [
    ("Twenty dollars", "a fair price for the tour", "amount of money"),
    ("Three hours", "not enough time for the climb", "span of time"),
    ("Five miles", "a long way to walk in the heat", "distance"),
    ("Ten percent of the budget", "set aside for repairs", "single share"),
    ("Six weeks", "the usual wait for a permit", "span of time"),
    ("Forty acres", "enough land for the orchard", "area"),
    ("Half a ton of gravel", "needed for the path", "quantity"),
    ("Thirty minutes", "plenty of time to reach the gate", "span of time"),
    ("Two hundred pages", "a lot to read in one night", "quantity"),
    ("Fifteen dollars", "the usual fee for the ferry", "amount of money"),
    ("Three quarters of the orchard", "planted with apples", "single share"),
    ("Nine innings", "the standard length of a game", "span"),
    ("Sixty feet", "the height of the old mast", "distance"),
    ("Ten years", "a long time to wait for a harvest", "span of time"),
]
# Amounts that are counted one by one: plural, so that the singular is not right every time.
_SVA_QTY_PL = [
    ("Twenty silver dollars", "displayed in the lobby case", "separate coins"),
    ("Three dozen lanterns", "needed for the parade", "separate lanterns"),
    ("Two hundred pages of the diary", "missing from the archive", "separate pages"),
    ("Ten percent of the seats", "reserved for students", "seats that can be counted"),
    ("Three quarters of the apples", "shipped north by rail", "apples that can be counted"),
    ("Half of the tickets", "sold by noon", "tickets that can be counted"),
    ("Forty of the acres", "too steep to plow", "separate acres"),
    ("Most of the hours on the timesheet", "spent on repairs", "hours that can be counted"),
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
    title = False
    if plural:
        subj, tail, kind = rng.choice(_SVA_QTY_PL)
        rule = f"'{subj}' names {kind}, so it takes a plural verb"
    elif difficulty == "easy" or rng.random() < 0.6:
        subj, tail, kind = rng.choice(_SVA_QTY)
        rule = f"'{subj}' names one {kind}, so it takes a singular verb"
    else:
        title = True
        subj, tail = rng.choice(_SVA_TITLES)
        rule = f"{subj} is a single title or name even though it looks plural, so the verb is singular"
    forms = ("simple", "past", "perfect") if title or plural else ("simple", "past")
    correct, ds, pool, right = _be_opts(rng, plural, forms=forms)
    correct = (right, f"Correct. {cap(rule)}.")
    text = f"{subj} ___ {tail}."
    if difficulty == "hard":
        text = rng.choice(["According to the guide, ", "As the clerk explained, ", "In the end, "]) + \
            (low(text) if not subj.startswith("'") else text)
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="subject_verb_agreement",
                 explanation=f"{cap(rule)}.", tags=["conventions", "agreement", "quantity-title"])


_PP["became"] = "become"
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
    plural = rng.random() < 0.4
    ger, bait, verbs, tail = rng.choice(_SVA_ING_NOUN if plural else _SVA_GERUND)
    if plural:
        rule = (f"the subject is the plural noun '{bait}'; the -ing phrase only says which {bait} are meant")
    else:
        rule = (f"the subject is the whole activity '{low(ger)}', which is one thing; '{bait}' is only part of it")
    if difficulty == "easy":
        text = f"{ger} ___ {tail}."
    elif difficulty == "medium":
        text = f"{ger}, {rng.choice(['as the newsletter points out', 'for better or worse', 'in most years'])}, ___ {tail}."
    else:
        text = f"{ger}, " + rng.choice(["whatever the older books may say", "as the newspaper's long article explained",
                                         "despite the claims of several experts", "to the surprise of most visitors"]) + \
            f", ___ {tail}."
    correct, ds, pool, right = _sva_opts(rng, plural, verbs)
    correct = (right, f"Correct. Here {rule}, so the verb is {'plural' if plural else 'singular'}.")
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="subject_verb_agreement",
                 explanation=("An activity named by an -ing phrase is one thing and takes a singular verb. When the "
                              f"-ing phrase only describes a noun, the verb agrees with that noun. Here {rule}."),
                 tags=["conventions", "agreement", "gerund-subject"])


_SVA_EO_P = [("the manager", "the clerks"), ("the coach", "the players"), ("the editor", "the reporters"),
             ("the conductor", "the musicians"), ("the captain", "the rowers"), ("the mayor", "the council members")]
_SVA_EO_T = [("the bridge", "the tunnels"), ("the mural", "the sculptures"), ("the engine", "the brakes"),
             ("the lobby", "the hallways"), ("the budget", "the schedules"), ("the recipe", "the photographs")]


@family(fill_in=True)
def sva_either_or(rng, difficulty):
    """either...or / neither...nor / not only...but also: agree with the nearer subject."""
    cat = rng.choice(["p", "t"])
    a, b = rng.choice(_SVA_EO_P if cat == "p" else _SVA_EO_T)
    verbs = rng.choice(_SVA_VERBS_P if cat == "p" else _SVA_VERBS_T)
    pair = rng.choice({"easy": ["either", "neither"], "medium": ["either", "neither", "not only"],
                       "hard": ["either", "neither", "not only"]}[difficulty])
    near_plural = rng.random() < 0.5
    first, second = (a, b) if near_plural else (b, a)
    frames = {"either": f"Either {first} or {second}", "neither": f"Neither {first} nor {second}",
              "not only": f"Not only {first} but also {second}"}
    subj = frames[pair]
    correct, ds, pool, right = _sva_opts(rng, near_plural, verbs)
    text = f"{subj} ___ {verbs[4]}."
    if difficulty == "hard":
        text = f"{subj}, " + rng.choice(["according to the report,", "as a rule,", "for better or worse,"]) + f" ___ {verbs[4]}."
    nearer = second.split()[-1]
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="subject_verb_agreement",
                 explanation=(f"With '{pair}...', the verb agrees with the subject nearer to it "
                              f"('{nearer}'), which is {'plural' if near_plural else 'singular'}: '{right}'."),
                 tags=["conventions", "agreement", "proximity-rule"])


# =========================================================================== #
# v2.1 ADDITIONS — PUNCTUATION
# =========================================================================== #
_POSS_FRAMES.extend(["Everyone admired the {n} ___ garden",
                     "Reporters described the {n} ___ response as swift",
                     "The {n} ___ archive was opened to researchers last spring"])
_SING_NOUNS.extend([("mayor", "mayor's"), ("village", "village's"), ("pilot", "pilot's"),
                    ("library", "library's")])
_PLUR_NOUNS.extend([("sailors", "sailors'"), ("farmers", "farmers'"), ("singers", "singers'")])

_HYPHEN = [
    ("a", "well-known", "author", "well known", "well-known-author"),
    ("a", "twelve-year-old", "violinist", "twelve year old", "twelve-year old"),
    ("a", "long-term", "plan", "long term", "long-term-plan"),
    ("a", "state-of-the-art", "laboratory", "state of the art", "state-of-the art"),
    ("a", "fast-moving", "storm", "fast moving", "fast-moving-storm"),
    ("a", "high-speed", "rail line", "high speed", "high-speed-rail"),
    ("a", "first-rate", "performance", "first rate", "first-rate-performance"),
    ("a", "last-minute", "change", "last minute", "last-minute-change"),
    ("a", "hard-won", "victory", "hard won", "hard-won-victory"),
    ("a", "world-famous", "orchestra", "world famous", "world-famous-orchestra"),
    ("an", "open-air", "market", "open air", "open-air-market"),
    ("a", "part-time", "job", "part time", "part-time-job"),
    ("a", "once-in-a-lifetime", "chance", "once in a lifetime", "once-in-a-lifetime-chance"),
    ("a", "slow-moving", "river", "slow moving", "slow-moving-river"),
    ("a", "nineteenth-century", "map", "nineteenth century", "nineteenth-century-map"),
    ("a", "two-hour", "delay", "two hour", "two-hour-delay"),
    ("a", "salt-crusted", "pier", "salt crusted", "salt-crusted-pier"),
    ("a", "hand-carved", "canoe", "hand carved", "hand-carved-canoe"),
]
_HYPHEN_TAILS = ["drew a large crowd", "was announced yesterday", "surprised the critics",
                 "is described in the report", "impressed the judges", "appears in the brochure"]


@family(fill_in=True)
def punct_hyphen(rng, difficulty):
    """Compound adjectives before a noun are hyphenated."""
    art, comp, noun, bare, overhyph = rng.choice(_HYPHEN)
    tail = rng.choice(_HYPHEN_TAILS)
    correct = (f"{comp} {noun}", f"Correct. '{comp}' works as a single adjective before '{noun}', so its "
                                 "parts are joined with hyphens.")
    ds = [(f"{bare} {noun}", "Without hyphens the words do not read as one compound adjective."),
          (overhyph, "A hyphen must not attach the adjective to the noun it modifies."),
          (f"{comp}, {noun}", "No comma separates a compound adjective from its noun.")]
    if difficulty == "hard":
        ds[2] = (f"{comp.replace('-', ' ', 1)} {noun}", "Every part of the compound must be hyphenated, "
                                                         "not just the last pair.") if comp.count("-") > 1 else \
                (f"{comp.replace('-', '- ')} {noun}", "A space after the hyphen breaks the compound apart.")
    text = f"The newspaper praised {art} ___ that {tail}." if difficulty == "easy" else \
        rng.choice([f"According to the brochure, {art} ___ {tail}.",
                    f"Critics agree that {art} ___ {tail}.",
                    f"Nobody expected {art} ___, but one {tail}."])
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation",
                 explanation="Hyphenate the words of a compound adjective that comes before its noun.",
                 tags=["conventions", "punctuation", "hyphen"])


_QUOTES = [
    ("The results", "she said", "are final"), ("The bridge", "the engineer warned", "cannot bear heavy trucks"),
    ("This recipe", "my grandmother insisted", "needs more salt"), ("The ferry", "the captain announced", "will leave at dawn"),
    ("Our budget", "the mayor admitted", "is already spent"), ("The fog", "the guide explained", "lifts by noon"),
    ("The map", "Omar said", "is a century old"), ("The exhibit", "the curator added", "closes on Sunday"),
    ("The tide", "the harbormaster said", "turns at four"), ("Your essay", "the teacher wrote", "needs a stronger ending"),
    ("The vote", "the chair declared", "is unanimous"), ("This loaf", "the baker promised", "will keep for a week"),
    ("The comet", "Hana whispered", "is brighter than last night"), ("The road", "the ranger warned", "closes at dusk"),
]


@family(fill_in=True, small_space=True)
def punct_quotation(rng, difficulty):
    """Commas and periods go inside closing quotation marks; a split quotation needs two commas."""
    first, attr, rest = rng.choice(_QUOTES)
    if difficulty == "easy":
        text = f'"{first} {rest}___ {attr}.'
        correct = (',"', "Correct. The comma that separates the quotation from its attribution goes inside the closing quotation mark.")
        ds = [('",', "In American English the comma goes inside the closing quotation mark, not after it."),
              ('"', "A comma is needed to separate the quotation from the words that attribute it."),
              ('."', "A period would end the sentence before the attribution, leaving a fragment.")]
        expl = "Put the comma inside the closing quotation mark, before the attribution."
    else:
        text = f'"{first}___{rest}."'
        correct = (f'," {attr}, "', f"Correct. An interrupting attribution ('{attr}') is set off by commas, "
                                     "each placed inside the quotation marks it belongs with.")
        ds = [(f'" {attr}, "', "A comma must come before the attribution, inside the first closing quotation mark."),
              (f'," {attr} "', "A comma is needed after the attribution as well as before it."),
              (f'," {attr}; "', "A semicolon cannot set off an attribution inside a quotation.")]
        expl = "A quotation interrupted by an attribution takes a comma on each side of the attribution."
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation",
                 explanation=expl, tags=["conventions", "punctuation", "quotation"], est=50)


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
    """Items that contain commas are separated by semicolons."""
    lead, items = rng.choice(_SEMI_LISTS)
    (a1, a2), (b1, b2), (c1, c2) = items
    correct = (f"{a1}, {a2}; {b1}, {b2}; and {c1}, {c2}", "Correct. Because each item contains a comma, "
                                                           "semicolons separate the items.")
    ds = [(f"{a1}, {a2}, {b1}, {b2}, and {c1}, {c2}", "With commas everywhere, the reader cannot tell "
                                                        "where one item ends and the next begins."),
          (f"{a1}, {a2}; {b1}, {b2}; and, {c1}, {c2}", "No comma follows 'and' in a series."),
          (f"{a1}; {a2}, {b1}; {b2}, and {c1}; {c2}", "The semicolons split items apart instead of separating them.")]
    if difficulty == "hard":
        ds[1] = (f"{a1}, {a2}; {b1}, {b2}, and {c1}, {c2}", "The separator must be consistent: the last "
                                                             "item also needs a semicolon before 'and'.")
    text = f"{lead} ___."
    if difficulty != "easy":
        text = rng.choice(["As the program notes, ", "According to the brochure, ", "This year, "]) + low(text)
    return build(rng, fill(text, conv_stem(rng)), correct, ds, subskill="punctuation",
                 explanation=("When list items themselves contain commas, separate the items with "
                              "semicolons, including before the final 'and'."),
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
    ("Three of the paintings", "the harbor scenes, the portrait, and the storm", "were sold at auction"),
    ("The island's exports", "wool, honey, and smoked fish", "travel by ferry twice a week"),
]


@family(fill_in=True, small_space=True)
def punct_dash_paren(rng, difficulty):
    """An interrupting list needs a matched pair of dashes or parentheses.

    A pair of commas around the list is never offered: many guides call that less clear
    rather than wrong ("The oldest trees, two oaks, an elm, and a beech, predate the
    village"). Every wrong option leaves the pair unmatched or unfinished, or uses a mark
    that cannot enclose a phrase. See docs/fact-checks/v320-grammar.md."""
    head, inner, pred = rng.choice(_DASH_PAREN)
    use_paren = difficulty != "easy" and rng.random() < 0.4
    no_close = "The interruption is opened but never closed, so the list runs into the verb."
    if use_paren:
        correct = (f" ({inner})", "Correct. A pair of parentheses encloses the interrupting list.")
        ds = [(f" ({inner},", "The parenthesis is never closed; a comma cannot close it.")]
        pool = [(f" ({inner}", no_close),
                (f" {inner})", "The parenthesis is closed but never opened."),
                (f" ({inner} —", "A dash cannot close a parenthesis; the marks must match."),
                (f": {inner}", "A colon here cuts the subject off from its verb."),
                (f" ({inner}) which", "Adding 'which' turns the rest of the sentence into a relative clause "
                                      "with no main verb.")]
    else:
        correct = (f" — {inner} —", "Correct. A pair of dashes sets off the interrupting list.")
        ds = [(f" — {inner},", "The marks must match: an interruption opened with a dash is closed with a dash.")]
        pool = [(f" — {inner}", no_close),
                (f", {inner} —", "The marks must match: a comma cannot be paired with a dash."),
                (f"; {inner};", "Semicolons cannot enclose a phrase; they join independent clauses."),
                (f": {inner}", "A colon here cuts the subject off from its verb."),
                (f" — {inner} — which", "Adding 'which' turns the rest of the sentence into a relative "
                                        "clause with no main verb."),
                (f" — {inner}) —", "The parenthesis is closed but never opened.")]
    text = f"{head}___ {pred}."
    if difficulty == "hard":
        text = text + " " + rng.choice(["The story is well known locally.", "Few people remember the details.",
                                        "A plaque marks the spot."])
    return build(rng, fill(text, conv_stem(rng)), correct, ds, pool=pool, subskill="punctuation",
                 explanation=("Whatever opens an interruption must also close it. Here the interruption is a list, "
                              "and a matched pair of dashes or parentheses shows where it begins and ends."),
                 tags=["conventions", "punctuation", "dash-paren"], est=50)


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
                 bnd_fragment_clause, bnd_mark_choice, bnd_splice_repair],
        "medium": [bnd_join_whole, bnd_blank_junction, bnd_conjunctive_adverb, bnd_colon, bnd_passage, bnd_dependent,
                   bnd_fragment_clause, bnd_mark_choice, bnd_splice_repair],
        "hard": [bnd_join_whole, bnd_blank_junction, bnd_conjunctive_adverb, bnd_colon, bnd_passage, bnd_dependent,
                 bnd_fragment_clause, bnd_mark_choice, bnd_splice_repair],
    },
    "subject_verb_agreement": {
        "easy": [sva_of_phrase, sva_compound, sva_indefinite, sva_inverted, sva_passage, sva_collective,
                 sva_gerund, sva_quantity],
        "medium": [sva_of_phrase, sva_compound, sva_indefinite, sva_inverted, sva_relative, sva_collective, sva_passage,
                   sva_quantity, sva_gerund, sva_either_or],
        "hard": [sva_of_phrase, sva_compound, sva_indefinite, sva_inverted, sva_relative, sva_collective, sva_passage,
                 sva_clause_options, sva_either_or, sva_quantity, sva_gerund],
    },
    "punctuation": {
        "easy": [punct_possessive, punct_its, punct_series, punct_no_comma, punct_nonrestrictive,
                 punct_hyphen, punct_quotation, punct_semicolon_list],
        "medium": [punct_possessive, punct_its, punct_nonrestrictive, punct_series, punct_passage, punct_paired,
                   punct_hyphen, punct_quotation, punct_semicolon_list, punct_dash_paren],
        "hard": [punct_possessive, punct_its, punct_nonrestrictive, punct_paired, punct_passage, punct_no_comma, punct_series,
                 punct_hyphen, punct_quotation, punct_semicolon_list, punct_dash_paren],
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
        # mod_opening_phrase is an easy-tier form: its right answer is the one tidy phrase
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
