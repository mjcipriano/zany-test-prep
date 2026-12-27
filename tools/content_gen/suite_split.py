"""Which question belongs to which test of the SAT suite (SAT, PSAT/NMSQT, PSAT 8/9).

The three tests share question families and one stock of hand-written texts, so until v3.20.0 a
student who went from the PSAT to the SAT met a third of the PSAT's questions again. Now no
question is on two of them:

* **Generated questions** are shared out by checksum. Of every possible question of a family the
  SAT may use four sixths, the PSAT/NMSQT one and the PSAT 8/9 one (:func:`owner`). Each test is
  still built on its own, in any order, and a change to one of them changes no question of
  another. (The multi-step math of ``hard_sat.py`` has shared its draws out in the same way since
  it was written.)
* **Hand-written texts** are shared out by the table below: a passage, a pair, a poem, a set of
  notes or a short text is on one test with all its questions. What the table does not name is
  the SAT's. The PSAT 8/9 has the plainest texts and none stated as hard; the SAT keeps the
  larger part and most of the hard ones. New texts for the two younger tests are in modules of
  their own (``short_texts4_psat.py``, ``short_texts4_psat89.py``) and need no line here.

``check`` compares finished exams; ``tools/validate_content.py`` runs it, and so does
``tools/tests/test_suite_split.py``.
"""
from __future__ import annotations

import random
import re
import zlib
from typing import Dict, List

from .util import item_signature_stem

SUITE = ("sat", "psat", "psat89")
# Checksum classes of the generated questions, out of SHARES.
SHARES = 6
OWNER = {4: "psat", 5: "psat89"}


def question_key(body) -> str:
    """What makes a question the same question to a student: what is asked, and of which text or
    data. Its wrong options do not count, nor whether the answer is typed, nor which stock
    sentence asks for the word in a blank. Where the prompt is a form of words that says nothing
    of its own ("Which sentence is punctuated correctly?"), the right answer is part of the question."""
    prompt, stim = body.get("prompt", ""), body.get("stimulus") or {}
    text, gap, _stem = prompt.rpartition("\n\n")
    if gap and "___" in text:
        prompt = text
    if gap or "___" in prompt or re.search(r"\d", prompt) or any(stim.get(k) for k in ("text", "table", "figure")):
        return item_signature_stem({"prompt": prompt, "stimulus": stim})
    return item_signature_stem(body)


def owner(body) -> str:
    """The one test of the suite that may use a generated question."""
    return OWNER.get(zlib.crc32(question_key(body).encode()) % SHARES, "sat")


# --------------------------------------------------------------------------- #
# Hand-written texts
# --------------------------------------------------------------------------- #
# Passages of passages*.py, by id. The SAT's lessons keep the 42 passages they had.
PASSAGES = {
    "psat": ["inventory", "blank_coast", "within_reach", "garnet_street", "railway_time", "wald_planes", "snow_pump",
             "lichen_rock", "anning", "guild_years", "one_face", "ice_core", "pharmacy", "ledger_zero", "reef_census",
             "maier", "fresco_clean", "nightingale"],
    "psat89": ["lighthouse", "endgame", "lamp_room", "soil", "canal_locks", "tardigrade", "violin", "bicycle", "echo_bat",
               "seedbank", "clock_towns", "almanac_farm", "microplastic", "spice_route", "seed_wind", "library_case",
               "kelp_otter", "moraine"],
}
# Paired passages, by id.
PAIRED = {
    "psat": ["tourism", "night_light", "uniforms", "zoos", "ancient_diet", "by_heart", "clock_change"],
    "psat89": ["grades", "remote", "cursive", "screens", "homework", "pen_keyboard"],
}
# Short texts, by form and title (a set of notes by its topic, a poem by its key).
SHORT = {
    "psat": {
        "word": [
            "The Page Turner", "The Pumpkin Patch at Night", "Upstairs", "White to Yellow", "The Weight in the Tower",
            "Night Market", "The Understudy", "The Lyrebird's Repertoire", "Nineteen to Eighteen", "Sweeping the Ice",
            "The Quiet Captain", "Tide Pools", "The Long Way Round", "The Strangler's Reputation", "Late Fees",
            "Stones That Stayed Put", "Quilts on the Wall", "The Upside-Down Church", "Salt Roads",
            "Nothing Underneath", "The Waggle Dance", "The Border Clause", "An Interesting Dress", "Bleached Coral",
            "One Slope", "Coral Records", "The Shopkeeper's Credit", "Life at the Vents", "The New Manager",
            "Sixteen Receptors", "Heat as a Fluid", "The Swallow Boxes", "Staying Put", "Peaches and Lemons",
            "The Line Outside"],
        "completion": [
            "Ink That Eats the Page", "Saturday Bread", "Otters and Kelp", "The Dog at Number Nine", "River River",
            "Twenty Years Married", "The Violet Bedroom", "Trees on Request", "Willows and Wolves", "No Old Age Yet",
            "Common and Odd", "Io Is Late", "Island Glass", "Scraped Parchment", "The Jar of Coins",
            "The Account Book", "The Hard Typeface", "This, Not That", "Mirror Stripes", "Words for Wheels",
            "The Whole Roll", "The Head Start"],
        "literature": [
            "A Trick He Had", "A Plan of Escape", "Shut Out", "The Schoolhouse", "Olenka Listens", "A Light in Spring",
            "A Five Shilling Dentist", "The Debt", "Small Pieces of Butter"],
        "evidence": [
            "November Orchard (an invented poem)", "The Cleaning Station", "Painted Crosswalks",
            "Oatmeal Before Class", "Doodles in the Margin", "Laundry at Midnight",
            "Leaving Harrow Farm (an invented novel)", "The Hilltop Village", "Circling the Block", "The Untidy Room",
            "Chess Memory", "Flowers Beside the Wheat", "Lanes or Weather", "Toward the Light",
            "Letters from the Balcony (an invented composer)", "The Gray Canvases", "The Faster Bus",
            "Who Teaches the Small Classes", "Six Years or Three", "Aunt Philippa's String (an invented story)"],
        "idea": [
            "Whistling Across the Valley", "A Long Day on Venus", "The Last Row", "Paying for Lighthouses",
            "One Cathedral", "Blue Seaweed", "Kober's Grid", "A Sea Cut Off", "On Translation",
            "The Planet That Was Not There", "A Pause for Thought", "The Trouble with 'Nice'", "The Missing Pages",
            "Ten Weeks in 1215", "The Bottom of the Pot", "Garden Gates", "Lumps in the Mortar", "Worn Paths",
            "After the Elms", "The Tip Screen", "A Very Full Letter", "Two Poles", "Captured", "First to Go"],
        "poem": [
            "ozymandias", "bird", "margaret", "marvel", "mustdie"],
        "notes": [
            "two forms of Japanese theater", "a Japanese craft", "the Voyager records", "the Globe Theatre in London",
            "the bar-tailed godwit", "the mathematician Sophie Germain", "a study of greetings",
            "two systems of raised dots", "the Green Belt Movement", "the poet Phillis Wheatley",
            "the quipus of the Inca", "old mathematics and its later uses", "Zora Neale Hurston",
            "a study of how actors remember lines", "two ways of recording a dance"],
        "pair": [
            "The Camera in the Aisle", "The Price at the Door", "Dinosaur Colors", "The Same Joke Twice",
            "Phones at Night", "The Parts on the Bench", "The Kessary Bowls", "The Hand Axe", "Five Paragraphs Each",
            "The Violin in the Case", "The Poet's Notebooks", "Six Minutes of Forty", "The Stepped Diamond",
            "Blue and Green"],
        "graph": [
            "Apartments by the Station", "Boxes in a Damp Warehouse", "Counting to Three", "Guess Your Grade",
            "Slow Is Not Weak", "Getting to Work in Varley", "Ten Minutes on Foot", "What the Water Takes",
            "Unlearning Salt", "Degrees by Decade", "Somewhere Sunnier", "Blaming the Battery", "Corn with Beans",
            "The Twelfth Hour", "Sipping Slowly"],
    },
    "psat89": {
        "word": [
            "The Bark Harvest", "Mr. Bello's Tomatoes", "Grandfather's Recipes", "Sold Out by Noon",
            "Last Across the Line", "Every Cough", "One Tree or Many", "Sourdough", "Fourth Floor", "Ice in August",
            "Baton Practice", "No Bones", "Three Red Threads", "The Clock Shop", "The Unmowed Verge",
            "The Smaller Cup", "No Phone Calls", "Camp Currency", "Uncle Rafa Apologizes", "A Tower for Hot Days",
            "Better Dialogue", "Reading a Pellet", "Leaning a Little Less", "A Matching Egg", "The Sweetest Lemon",
            "Stage Directions", "Yesterday's Loaves"],
        "completion": [
            "Old Light", "A Night's Rest", "Two Bus Routes", "Library Hours", "Second Ring", "Under the Floor",
            "Night Flowers", "Feather and Hammer", "Island Words", "Forty Words", "The Other Key", "The Hedge",
            "Shadow Sticks", "A Temporary Match", "Fossil Pollen", "Rhymes That Failed", "Facing the River"],
        "literature": [
            "Lord Goring Arrives", "At the Door", "The Old Pensioner", "Those Who Plod", "The Long Hill",
            "Mary and the Robin", "The Badger at Supper", "Minnie Foster"],
        "evidence": [
            "A Later Bell", "Robins at Night", "Water in the Machines", "Music in the Milking Barn", "Coffee Grounds",
            "Waiting for the 14", "Homework Club", "The Four-Day Week", "A Red Warning",
            "The Understairs (an invented play)", "I Goed", "The Bridge Toll", "Riding the Bow Wave",
            "Cracks and Seams (an invented artist)", "Shell Beads"],
        "idea": [
            "The Ferry Clerk", "Nine Drops", "Halley's Forecast", "Speaking Slowly", "The Last Bookmobile",
            "Dust from Afar", "Paper Cuts", "A Borrowed Tune", "The Umbrella", "Stones from Far Away", "Eighteen Days",
            "Older Than the Rock", "The Last of the Cake", "To All Singers", "Why Onions Sting", "Push",
            "Perfect Pitch", "Eleven Employees", "Why Honey Keeps", "Over Backward"],
        "poem": [
            "mother", "mask", "uphill"],
        "notes": [
            "the Appalachian Trail", "the Panama Canal", "the giant sequoia", "monarch butterflies",
            "Nellie Bly's trip around the world", "the Rosetta Stone", "kudzu",
            "why cities are warmer than the countryside", "a newspaper called the Sun", "the Great Molasses Flood",
            "the Gutenberg Bible", "two kinds of volcano", "two spacecraft that have orbited Jupiter",
            "New Caledonian crows", "the comet lander Philae", "two familiar products"],
        "pair": [
            "Two Bowls", "Boots on Mars", "The Shed", "Open Offices", "Seven Times Eight", "Ten Thousand Pages",
            "What the Score Left Out", "Four Thousand Two Hundred", "Asking at the Pool", "Translating Poems",
            "Gallery Labels"],
        "graph": [
            "Four Ways to Boil Water", "What the Box Says", "Following the Sun", "Walking Together",
            "Was It Baker or a Baker?", "Farms by Size", "At the Foot of the Bed", "Drops and Sprays",
            "Plugged In, Doing Nothing", "Bikes at Noon", "Two Coats of Blue", "The Refundable Deposit"],
    },
}


def _owners(table) -> Dict[str, str]:
    found = {}
    for exam, ids in table.items():
        for i in ids:
            if i in found:
                raise ValueError(f"{i} is given to {found[i]} and to {exam}")
            found[i] = exam
    return found


_PASSAGE_OWNER = _owners(PASSAGES)
_PAIRED_OWNER = _owners(PAIRED)
_SHORT_OWNER = {form: _owners({exam: SHORT[exam].get(form, []) for exam in SHORT})
                for form in sorted({f for forms in SHORT.values() for f in forms})}
_TOPIC = re.compile(r"While researching (.+?), a student took the following notes:")


def passage_owner(passage_id: str) -> str:
    return _PASSAGE_OWNER.get(passage_id, "sat")


def paired_owner(pair_id: str) -> str:
    return _PAIRED_OWNER.get(pair_id, "sat")


def _poem_keys() -> Dict[str, str]:
    from . import short_texts
    return {short_texts._poem(row[2])["title"]: row[2] for row in short_texts.POEMS}


def short_key(body, poems) -> tuple:
    """(form, title) of a short-text question, as SHORT names it."""
    tags = body["tags"]
    if "form:notes" in tags:
        return "notes", _TOPIC.search(body["prompt"]).group(1)
    title = body["stimulus"]["title"]
    for tag, form in (("form:poem", "poem"), ("form:literature", "literature"), ("form:graph", "graph"),
                      ("form:pair", "pair"), ("form:blank", "word"), ("form:completion", "completion"),
                      ("form:support", "evidence"), ("form:weaken", "evidence")):
        if tag in tags:
            return form, poems[title] if form == "poem" else title
    return "idea", title


def short_owner(body, poems) -> str:
    for exam in ("psat", "psat89"):
        if f"batch:{exam}" in body["tags"]:
            return exam
    form, title = short_key(body, poems)
    return _SHORT_OWNER.get(form, {}).get(title, "sat")


def short_texts_for(exam_id: str, rng: random.Random):
    """``(number, skill, tier, body)`` for each short-text question of a test, where ``number`` is
    its place among all of that skill and tier: the SAT numbers its questions by it, so those it
    keeps have the ids they had."""
    from . import short_texts
    poems, places = _poem_keys(), {}
    for skill, tier, body in short_texts.bodies(rng):
        places[skill, tier] = places.get((skill, tier), 0) + 1
        if short_owner(body, poems) == exam_id:
            yield places[skill, tier], skill, tier, body


# --------------------------------------------------------------------------- #
# The reading questions of the two younger tests
# --------------------------------------------------------------------------- #
TIERS = ("easy", "medium", "hard")
SOURCE = {"main_idea": "main_idea", "inferences": "inference", "command_of_evidence": "evidence",
          "text_structure_purpose": "structure", "words_in_context": "wic"}


def _density(body) -> float:
    from .passages import _passage_complexity
    stim = body.get("stimulus") or {}
    text = " ".join(filter(None, (stim.get("text"), stim.get("text_b")))) or body["prompt"].split("\n\n")[0]
    return _passage_complexity({"text": text})


def _thirds(bodies: List[dict]):
    """Easiest third, middle third, hardest third of a list in order of difficulty."""
    n = len(bodies)
    cuts = [0, round(n / 3), round(2 * n / 3), n]
    return zip(TIERS, (bodies[a:b] for a, b in zip(cuts, cuts[1:])))


def authored(exam_id: str, seed: int) -> Dict[str, Dict[str, List[dict]]]:
    """skill -> tier -> the hand-written reading questions of the PSAT or the PSAT 8/9, long
    passages and short texts mixed so that a lesson has both.

    Passages and paired passages state no tier: each test sorts its own by density, as the SAT
    does. A short text states its tier for the SAT; on the PSAT it keeps it. The PSAT 8/9 has
    only texts stated easy or medium, and grades them again among themselves, so that its hard
    tier is hard for that test. Texts written for the PSAT 8/9 state their own tier."""
    from . import passages
    rng = random.Random(seed ^ zlib.crc32(b"authored"))
    piles: Dict[str, Dict[str, List[List[dict]]]] = {}

    def pile(skill, tier, bodies):
        if bodies:
            piles.setdefault(skill, {t: [] for t in TIERS})[tier].append(list(bodies))

    for skill, source in SOURCE.items():
        items = passages.build_reading(source, rng)[::-1]          # easiest first
        texts = {p["text"] for p in passages.PASSAGES if passage_owner(p["id"]) == exam_id}
        for tier, part in _thirds([b for b in items if b["stimulus"]["text"] in texts]):
            pile(skill, tier, part)
    pairs = {p["text_a"] for p in passages.PAIRED if paired_owner(p["id"]) == exam_id}
    for tier, part in _thirds([b for b in passages.build_cross_text(rng)[::-1] if b["stimulus"]["text"] in pairs]):
        pile("cross_text_connections", tier, part)
    shorts: Dict[str, List[tuple]] = {}
    for _n, skill, tier, body in short_texts_for(exam_id, rng):
        if skill != "quantitative_evidence":                       # a family skill; see build_short_texts
            shorts.setdefault(skill, []).append((tier, body))
    for skill, rows in shorts.items():
        own = [(t, b) for t, b in rows if f"batch:{exam_id}" in b["tags"]]
        old = [(t, b) for t, b in rows if f"batch:{exam_id}" not in b["tags"]]
        if exam_id == "psat89":
            if any(t == "hard" for t, _ in old):
                raise ValueError(f"{skill}: a text stated as hard is given to the PSAT 8/9")
            ranked = sorted(old, key=lambda row: (TIERS.index(row[0]), _density(row[1])))
            old = [(tier, b) for tier, part in _thirds([b for _, b in ranked]) for b in part]
        for tier in TIERS:
            pile(skill, tier, [b for t, b in own if t == tier])
            pile(skill, tier, [b for t, b in old if t == tier])
    out = {}
    for skill, tiers in piles.items():
        out[skill] = {}
        for tier in TIERS:
            stacks = tiers[tier]
            for stack in stacks:
                rng.shuffle(stack)
            mixed = []
            while any(stacks):
                for stack in stacks:
                    if stack:
                        mixed.append(stack.pop())
            out[skill][tier] = mixed
    return out


# --------------------------------------------------------------------------- #
# The check
# --------------------------------------------------------------------------- #
def _texts(q) -> List[str]:
    """What a student reads before a hand-written question: one entry for each text or set of notes."""
    stim = q.get("stimulus") or {}
    found = [stim[k] for k in ("text", "text_b") if stim.get(k)]
    found += [p["text"] for p in stim.get("parts", []) if p.get("text")]
    if "form:notes" in q.get("tags", []) or "synthesis" in q.get("tags", []):
        found.append(q["prompt"].split("\n\n")[0])
    return [" ".join(t.split()) for t in found]


def check(exams: Dict[str, List[dict]]) -> List[str]:
    """Problems between tests of the suite: ``exams`` maps an exam id to its questions. The same
    question (prompt, data and right answer) on two tests, or the same text on two tests."""
    problems = []
    asked, read = {}, {}
    for exam in SUITE:
        for q in exams.get(exam, []):
            sig = question_key(q)
            first = asked.setdefault(sig, (exam, q["question_id"]))
            if first[0] != exam:
                problems.append(f"{q['question_id']} is the same question as {first[1]}")
            for text in _texts(q):
                before = read.setdefault(text, (exam, q["question_id"]))
                if before[0] != exam:
                    problems.append(f"{q['question_id']} has the text of {before[1]}")
    return problems
