"""AP English Literature and Composition.

Two kinds of topic:

* concept tables (poetic form and sound, figurative language, narration and
  structure, drama), built by concept_gen like the other concept courses;
* reading questions on poems and passages of prose fiction or drama: the first
  eighteen texts (lit_texts, lit_reading), a second list appended after them
  (lit_texts2, lit_reading2), and a third (lit_texts3, lit_original, lit_reading3,
  lit_reading4). All are in the public domain but the five texts of lit_original,
  which were written for the app and say so. The third list is built as whole sets,
  each in a file of its own (authored_sets), so it changes no earlier question; add
  later sets at its end.

Reading questions are written by hand, one function per question, so a lesson
serves them in order, grouped by text, and never repeats one. topics_aplit adds two to
each text of the first two lists.
"""
from __future__ import annotations

import random

from . import lit_reading4  # noqa: F401  (adds its passages to lit_reading3.SETS)
from . import topics_aplit
from .ap_core import table_of, text
from .concept_gen import topic
from .lit_reading import SETS as _FIRST
from .lit_reading2 import SETS as _SECOND
from .lit_reading3 import SETS as THIRD
from .teaching_ap import card

# The first list keeps its place, so its sets stay lit-1 to lit-18 and its questions keep their ids.
SETS = list(_FIRST) + list(_SECOND)

OVERLAPS = {
    "lit_poetics": ("blank verse ~ free verse, iambic pentameter; sonnet ~ volta, quatrain, couplet; "
                    "enjambment ~ caesura; alliteration ~ assonance, onomatopoeia"),
    "lit_figures": ("metaphor ~ simile, personification, conceit, symbol; simile ~ conceit; hyperbole ~ understatement; "
                    "paradox ~ verbal irony; understatement ~ verbal irony; symbol ~ imagery, allusion; "
                    "juxtaposition ~ antithesis, paradox, verbal irony, imagery; antithesis ~ paradox; "
                    "motif ~ symbol, imagery; ambiguity ~ paradox, symbol, verbal irony; "
                    "apostrophe ~ personification; allusion ~ metaphor"),
    "lit_narrative": ("first-person narrator ~ unreliable narrator; omniscient narrator ~ third-person limited narration; "
                      "protagonist ~ antagonist, foil; flashback ~ foreshadowing; antagonist ~ foil; "
                      "stream of consciousness ~ third-person limited narration, flashback, first-person narrator; "
                      "in medias res ~ flashback, conflict; conflict ~ antagonist, protagonist; "
                      "narrative distance ~ tone, first-person narrator, unreliable narrator, flashback, conflict"),
    "lit_drama": ("soliloquy ~ monologue, aside; monologue ~ dialogue; tragedy ~ tragic flaw, catharsis; "
                  "comedy ~ farce, comic relief; farce ~ comic relief"),
}


def _t(skill, title, intro, block):
    return topic(skill, title, intro, block, prefix="lt_" + skill.split("_", 1)[1][:6], tags=["english_literature"],
                 overlap=OVERLAPS.get(skill, ""))


TOPICS = [
    _t("lit_poetics", "Poetic Form & Sound",
       "A poem's shape is part of what it says. The exam will not ask you to name a form, a meter or a rhyme scheme. "
       "The names help you see what a poet has done, and then you can ask what it does for the poem.", """
sonnet | a fourteen-line poem, usually in five-beat lines, with a set rhyme scheme | A poet works a problem through in exactly fourteen rhymed lines. | A love poem's first eight lines pose a question that its last six answer, in a fixed pattern of rhymes. | form
blank verse | unrhymed lines of iambic pentameter | A play's nobles speak in five-beat lines that never rhyme. | An epic runs for thousands of ten-syllable lines with no rhymes at their ends. | form
free verse | poetry with no regular meter or rhyme scheme | A poem's lines vary from two words to twenty, following the rhythm of speech. | A poet breaks lines where a breath falls, with no pattern of stresses or rhymes. | form
couplet | two successive lines that rhyme with each other | A poem closes on a rhymed pair of lines, “strong” and “long,” that sums up its argument. | A satire moves two lines at a time: “know” with “show,” then “mind” with “find.” | form
quatrain | a stanza of four lines | A ballad is printed in groups of four lines rhyming abcb. | Each verse of a hymn has four lines, the second rhyming with the fourth. | form
volta | the turn in thought or feeling in a sonnet | After eight lines of complaint, a poem's ninth begins “Yet” and changes course. | A poem lists three fears and then, with the word “then,” lets them go. | form
enjambment | the running of a sentence past the end of a line with no pause | A line ends on “the shore” and the phrase is finished at the start of the next: “Of the wide world.” | A reader cannot stop at a line's last word because the verb does not arrive until the line below. | line
caesura | a strong pause within a line of verse | A line halts at a period after its third word and then begins a new sentence. | A dash in the middle of a line makes the reader stop before going on. | line
iambic pentameter | a line of five feet, each an unstressed syllable followed by a stressed one | “That time of year thou mayst in me behold” has ten syllables, with the weight on every second one. | A line is scanned da-DUM five times over. | line
alliteration | the repetition of initial consonant sounds in nearby words | A poem describes desert sands as “lone and level.” | A line reads, “The furrow followed free.” | sound
assonance | the repetition of vowel sounds in nearby words | The long “o” returns three times in “slow road home.” | A line lingers on “deep green sea,” the same vowel in each word. | sound
onomatopoeia | a word whose sound imitates what it names | Bees “buzz” and “murmur” in a poem about summer. | A poet writes of the “hiss” of rain and the “clang” of a gate. | sound
"""),
    _t("lit_figures", "Figurative Language",
       "Writers say one thing and mean another on purpose. The questions to ask are always the same: what two things "
       "are being brought together, and what does the comparison add that plain statement would not?", """
metaphor | a comparison that speaks of one thing as if it were another, without “like” or “as” | A poet calls his old age “the twilight of such day.” | A speaker says that his mind is a field ripe for harvest. | comparison
simile | a comparison of two unlike things that uses “like” or “as” | A miser is called “solitary as an oyster.” | Bare stems cross the sky “like strings from broken lyres.” | comparison
personification | giving human qualities to something that is not human | Daffodils are said to toss their heads in a dance. | A poem speaks of “the night's starr'd face.” | comparison
conceit | an elaborate, extended comparison between two very unlike things | Across a whole poem, two parted lovers are likened to the two legs of a drawing compass. | A poet spends many lines arguing that a flea is a marriage bed. | comparison
apostrophe | a direct address to someone absent or dead, or to a thing or idea | A speaker says, “Death, be not proud.” | A poet begins, “O wild West Wind,” and speaks to it throughout. | emphasis
symbol | an object, person or event that stands for something beyond itself | A ruined statue in a desert comes to stand for the fate of all power. | Throughout a story, a caged bird represents a woman's confined life. | meaning
imagery | language that appeals to the senses | A stanza dwells on gray frost, tangled stems and a weakening sun. | A paragraph makes the reader smell smoke and hear rain on a tin roof. | meaning
hyperbole | deliberate exaggeration for effect | A speaker claims to have seen “ten thousand” flowers “at a glance.” | A lover swears that he will love until the seas run dry. | emphasis
understatement | presenting something as less important than it is | After a flood ruins the town, a character remarks that it has been “a bit damp.” | A soldier describes a great battle as “some unpleasantness.” | emphasis
paradox | a statement that seems to contradict itself but holds a truth | A poem ends, “Death, thou shalt die.” | A character says that land “gives one position, and prevents one from keeping it up.” | meaning
allusion | a brief reference to a well-known person, text or event | A narrator likens a young woman's sleeves to those of the Virgin in Italian paintings. | A character in trouble is said to have “met his Waterloo.” | meaning
juxtaposition | the placing of two things side by side so that each changes how the other is seen | A story moves without a word of comment from a banquet to the beggars at its gate. | A poem sets a wedding song beside the tolling of a funeral bell. | emphasis
antithesis | the balancing of two opposite ideas in a matching form of words | A speaker says, “I come to bury Caesar, not to praise him.” | A novel begins, “It was the best of times, it was the worst of times.” | emphasis
motif | an object or image that keeps returning through a text and builds up one idea | In every chapter of a novel about a failing marriage, some clock stops, runs slow or breaks. | Cages, windows and open skies come back all through a story about a woman who longs to be free. | meaning
ambiguity | the quality of words that a text lets readers take in more than one way | A last line says that a widow “left the light on,” and nothing tells us whether from hope or from habit. | The “it” that a speaker fears may be the storm or the quarrel, and the poem makes sense either way. | meaning
verbal irony | saying one thing while meaning the opposite or something quite different | A narrator calls it “a truth universally acknowledged” that rich men need wives, meaning only that mothers think so. | Looking at a burnt dinner, the cook says, “Well, that went perfectly.” | emphasis
"""),
    _t("lit_narrative", "Narration & Structure",
       "Every story is told by someone, from somewhere, in some order. Who tells it decides what the reader can know; "
       "the order decides when the reader knows it.", """
first-person narrator | a storyteller who is a character in the story and tells it as “I” | “We four affectionately watched his back,” says a man aboard the boat. | A governess recounts her own life, beginning, “There was no possibility of taking a walk that day.” | narrator
omniscient narrator | a storyteller outside the story who can report any character's thoughts | A storyteller reports what a miser likes, what passers-by feel and even what their dogs seem to think. | In one chapter the telling enters the minds of a wife, her husband and their guest in turn. | narrator
third-person limited narration | telling from outside the story that stays within one character's thoughts | A story says “she” throughout yet reports only one woman's plans and worries. | The reader learns what a boy thinks of his teacher but never what the teacher thinks of him, though neither says “I.” | narrator
unreliable narrator | a storyteller whose account the reader has reason to doubt | A man insists that he is perfectly sane while describing how he hears a dead man's heart. | A storyteller keeps contradicting earlier details and excusing his own conduct. | narrator
protagonist | the central character of a story | A novel follows one young woman from its first page to its last. | Every scene of a play turns on a prince's struggle to act. | character
antagonist | the character or force that opposes the central character | A detective is matched against a criminal who blocks him at every step. | A sailor's survival is opposed throughout by the sea itself. | character
foil | a character whose contrast with another highlights that other's traits | A practical sister with “more common-sense” makes a heroine's high-mindedness stand out. | A cautious friend makes a hero's rashness plainer. | character
flashback | a scene that interrupts the story to show earlier events | In the middle of a trial, a chapter returns to the defendant's childhood. | A soldier's march is broken by a scene from the summer before the war. | structure
foreshadowing | a hint of what is to come later in the story | A storm gathers in chapter one of a novel that ends in shipwreck. | A character jokes about a loose stair that will later cause a fall. | structure
in medias res | the beginning of a story in the middle of its action, before anything has been explained | A novel opens on a man running across a roof; who is after him, and why, we learn much later. | An epic starts when its war is already years old and its heroes are quarreling. | structure
conflict | a struggle between opposing values or forces, inside a character or outside one | A doctor must choose between keeping a patient's secret and obeying the law. | A family fights to hold on to its farm through three years of drought. | structure
epiphany | a character's sudden moment of insight | Watching snow fall, a man suddenly understands how little he has known his wife. | A boy at a fair sees all at once that his errand was vanity. | structure
setting | the time, place and society in which a story happens | A novel opens with fog on a London river at dusk. | A tale unfolds in one farmhouse during a single winter. | structure
stream of consciousness | narration that follows a character's thoughts in the order and shape in which they come | As a woman crosses a street, one sentence runs from a squeaking hinge to a summer long ago to the price of flowers. | A man on a bus half remembers a tune, frets about the rent and drifts back to the tune, all in one breathless paragraph. | narrator
narrative distance | how far a storyteller stands from the events in time, place or feeling | A woman of seventy tells of a quarrel she had at school and can smile now at both girls. | A clerk reports, as coolly as if reading a list, a fire that he has only heard about. | narrator
tone | the attitude of a storyteller or speaker toward the subject | A miser is described with obvious relish and disapproval. | Dry asides show a storyteller's amusement at a talkative wife. | narrator
"""),
    _t("lit_drama", "Drama",
       "A play has no narrator to explain anyone. Everything must come through speech, action and what the audience "
       "is allowed to know, and the terms of drama name those means.", """
soliloquy | a speech in which a character alone on stage speaks his or her thoughts aloud | A prince, by himself, debates aloud whether to go on living. | With the stage empty, a thane wonders aloud whether the dagger he sees is real. | speech
aside | a brief remark a character makes to the audience, unheard by the others on stage | In mid-conversation, a villain turns and tells the spectators what he really intends. | A servant mutters a joke about his master that only the spectators are meant to catch. | speech
monologue | a long speech by one character to others on stage | A general addresses his troops for forty lines before battle. | At dinner, a mother lectures her guests without interruption for a full page. | speech
dialogue | the conversation between characters | A scene consists entirely of a suitor answering a mother's questions. | A page of script alternates between two sisters' short replies. | speech
stage direction | an instruction in a script about movement, manner or setting, not spoken aloud | A script notes “[Makes a note in her book.]” | A page reads “[Exit, pursued by a bear.]” | staging
dramatic irony | a situation in which the audience knows something a character does not | Spectators know that the stranger a king is hunting is the king himself. | The audience has seen the poison poured into the cup that a queen now lifts to drink. | effect
tragedy | a play in which a central character of stature comes to ruin | A play follows a respected general from honor to murder, tyranny and death. | A drama ends with its king mad, his daughters dead and his kingdom in pieces. | genre
comedy | a play that moves through confusion toward a happy ending, often marriage | After mistaken identities are cleared up, three couples are united in the final scene. | A plot of disguises and misdelivered letters ends in a wedding dance. | genre
farce | a humorous play built on absurd situations and exaggerated behavior | Characters hide in wardrobes and under tables as doors slam. | A man invents a sick friend to escape dinner parties, with ever more ridiculous results. | genre
tragic flaw | the weakness or error in a hero that leads to downfall | A hero's jealousy is the one weakness his enemy needs in order to destroy him. | A ruler's pride will not let him heed the warning that would have saved him. | effect
catharsis | the release of pity and fear that an audience feels as a serious play ends | Spectators leave a theater shaken yet strangely calmed by a hero's fall. | After the final deaths, an audience feels its tension drain away. | effect
comic relief | a humorous scene or character that eases tension in a serious work | A drunken porter jokes at the gate just after a murder. | Two clowns banter in a graveyard before a play's last, bloody scene. | staging
"""),
]

# ---- authored reading questions --------------------------------------------------------------------

READING = {"pm": "lit_poem_meaning", "pl": "lit_poem_language", "ps": "lit_poem_structure",
           "fc": "lit_prose_character", "fn": "lit_prose_narration", "fl": "lit_prose_language"}

_SUB = {"pm": "speaker_meaning", "pl": "figurative_language", "ps": "structure", "fc": "character",
        "fn": "narration_setting", "fl": "figurative_language"}

# The practice test deals questions that share this tag as one run, so a
# text's twelve questions arrive together, as on the exam.
SET_TAG = "passage-set:"


def _reading(rng, kind, stim, question, set_id, family):
    """The body of one reading question. The tag skill:4.C is the skill of the course
    description, category:4 its category."""
    code, prompt, right, wrong, why = question
    key, skill = code[:2], code[2:]
    return text(rng, prompt, right, wrong, sub=_SUB[key], why=why, est=85,
                tags=["english_literature", "poetry" if kind == "poem" else "prose", f"category:{skill[0]}", f"skill:{skill}",
                      SET_TAG + set_id, *([f"family:{family}"] if family else [])],
                stim=stim, qtype="passage_reading")


def _question(name, kind, stim, question, set_id):
    def fn(rng, d):
        return _reading(rng, kind, stim, question, set_id, None)
    fn.__name__ = name
    fn.__doc__ = question[1]
    return fn


def authored_sets(seed):
    """The third list, and then the questions that topics_aplit adds to the texts of the first
    two, as [{"id", "difficulty", "questions": [(skill, body), ...]}, ...]. Each set shuffles
    its options with a generator of its own, so adding a set changes no other question."""
    out = []
    for n, (tier, kind, stim, questions) in enumerate(THIRD, len(SETS) + 1):
        rng = random.Random(f"{seed}:lit-{n}")
        out.append({"id": f"text-{n}", "difficulty": tier, "questions": [
            (READING[q[0][:2]], _reading(rng, kind, stim, q, f"lit-{n}", f"lt_{kind[:2]}{n}_{q[0][:2]}{k}"))
            for k, q in enumerate(questions, 1)]})
    for n, questions in sorted(topics_aplit.MORE.items()):
        tier, kind, stim, written = SETS[n - 1]
        rng = random.Random(f"{seed}:lit-{n}-more")
        out.append({"id": f"text-{n}-more", "difficulty": tier, "questions": [
            (READING[q[0][:2]], _reading(rng, kind, stim, q, f"lit-{n}", f"lt_{kind[:2]}{n}_{q[0][:2]}{k}"))
            for k, q in enumerate(questions, len(written) + 1)]})
    return out


def _authored():
    """{skill: {tier: [one family per question, in text order]}}"""
    out = {skill: {"easy": [], "medium": [], "hard": []} for skill in READING.values()}
    for n, (tier, kind, stim, questions) in enumerate(SETS, 1):
        for k, q in enumerate(questions, 1):
            key = q[0][:2]
            out[READING[key]][tier].append(_question(f"lt_{kind[:2]}{n}_{key}{k}", kind, stim, q, f"lit-{n}"))
    return out


_READ = _authored()

FAMILIES = {**table_of(*TOPICS), **_READ}



def _per_tier(sets):
    """{skill: {tier: number of questions}} in a list of sets"""
    out = {skill: {"easy": 0, "medium": 0, "hard": 0} for skill in READING.values()}
    for tier, _kind, _stim, questions in sets:
        for q in questions:
            out[READING[q[0][:2]]][tier] += 1
    return out


# questions in each lesson, by tier (the concept topics use the usual 12): a lesson holds the first
# list's questions, which come first in each tier, so released lessons keep their questions and ids
TIERS = {skill: tuple((t, n[t]) for t in ("easy", "medium", "hard")) for skill, n in _per_tier(_FIRST).items()}
# practice-bank size per tier: 12 drawn for a concept topic; for a reading topic the second list's
# questions (a lesson may hold 25 at most, and the bank never repeats a lesson's question)
BANK = {skill: 12 for skill, _ in TOPICS}
BANK.update({skill: max(n.values()) for skill, n in _per_tier(_SECOND).items() if max(n.values())})

UNITS = [
    ("lit_u1", "Unit 1 · Reading Fiction", ["lit_narrative", "lit_prose_character", "lit_prose_narration"]),
    ("lit_u2", "Unit 2 · Reading Poetry", ["lit_poetics", "lit_poem_meaning", "lit_poem_structure"]),
    ("lit_u3", "Unit 3 · Figurative Language", ["lit_figures", "lit_poem_language", "lit_prose_language"]),
    ("lit_u4", "Unit 4 · Drama", ["lit_drama"]),
]

TITLES = {
    "lit_poem_meaning": "Poetry: Speaker & Meaning",
    "lit_poem_language": "Poetry: Imagery & Figures",
    "lit_poem_structure": "Poetry: Structure & Sound",
    "lit_prose_character": "Fiction & Drama: Character",
    "lit_prose_narration": "Fiction & Drama: Narration & Setting",
    "lit_prose_language": "Fiction & Drama: Language & Tone",
}

CARDS = {
    "lit_poem_meaning": card(
        TITLES["lit_poem_meaning"],
        "Start with the plain sense. Who is speaking, to whom, about what, and where does the speaker end up? A poem "
        "usually travels: the last lines rarely say what the first lines said.",
        ["The speaker is not the poet. Describe the voice the poem gives you.",
         "Put each sentence of the poem into your own words before you look at the choices.",
         "Find the place where the poem turns, and ask what has changed after it.",
         "A central idea covers the whole poem, not one striking line."],
        "A speaker walks alone, comes upon a great bank of daffodils, and enjoys them. The last stanza moves to later "
        "days, when the flowers come back to mind and cheer an empty hour. The poem's point lies in that second half: "
        "what the sight went on being worth."),
    "lit_poem_language": card(
        TITLES["lit_poem_language"],
        "A figure of speech brings two things together. Name both, then ask what the second lends the first: its size, "
        "its coldness, its age, its motion.",
        ["For a simile or metaphor, say what is compared to what before you say what it means.",
         "Ask which quality carries over. A cloud lends drifting and distance, not rain.",
         "Images come in groups. Several images of cold or of decay are doing one job together.",
         "Check a word's meaning in its line; poets use old and second senses."],
        "“Bare ruin’d choirs, where late the sweet birds sang.” The leafless boughs are compared to the ruined part of "
        "a church where singers stood. The church lends the trees age, emptiness and a memory of music."),
    "lit_poem_structure": card(
        TITLES["lit_poem_structure"],
        "Structure is the order of a poem's parts and the pattern of its lines. Questions ask where the poem turns, "
        "how its sections relate, and what a pattern of rhyme, rhythm or repetition does.",
        ["Count lines and look at the rhymes: fourteen lines usually means a sonnet.",
         "Three quatrains and a rhymed pair is the English sonnet; eight lines and six is the Italian. The exam asks what "
         "the pattern does, not its name.",
         "A repeated word or opening ties sections together; ask what changes each time it returns.",
         "Short, plain sentences after long ones are placed for force."],
        "A sonnet begins three sections with “When I …” and holds its main clause back until “then” in the twelfth "
        "line. The fears pile up, clause on clause, and the single conclusion answers all of them at once."),
    "lit_prose_character": card(
        TITLES["lit_prose_character"],
        "Writers seldom tell you outright what a character is like. You infer it from what the character says, does, "
        "wants and notices, and from how others respond.",
        ["Ask what a detail shows about the character, not only what it states.",
         "What a character plans to do with money or time shows what the character values.",
         "In dialogue, listen for what a speaker is trying to get from the other person.",
         "A second character is often there for contrast."],
        "A woman who comes into fifteen dollars lies awake deciding how to spend it, and every item on her list is "
        "for her children. No one says that she puts herself last. The list says it."),
    "lit_prose_narration": card(
        TITLES["lit_prose_narration"],
        "Ask who is telling the story and how much that teller can know. Then ask how the teller feels about the "
        "people described, and what the place and time contribute.",
        ["“I” or “we” means a first-person narrator, who can report only what one person could know.",
         "A narrator who enters one mind is limited; one who enters any mind is omniscient.",
         "A narrator's attitude shows in word choice and in small comments between the events.",
         "In a play there is no narrator: character comes through speech and stage directions."],
        "“This was invitation enough.” The husband has only said that he does not object to listening. The "
        "narrator's four dry words show amusement at how little encouragement the wife needs."),
    "lit_prose_language": card(
        TITLES["lit_prose_language"],
        "These questions ask what a word, an image or the shape of a sentence does. Name the effect on a reader "
        "first; the name of the device matters less.",
        ["For a comparison, ask which quality passes from one thing to the other.",
         "A list of near-synonyms adds force, not information.",
         "Humor often comes from applying a serious word to a trivial thing, or the reverse.",
         "Tone words in the choices must fit the whole passage, not one sentence."],
        "A miser is “Hard and sharp as flint, from which no steel had ever struck out generous fire.” Flint gives a "
        "spark when struck. This flint never has: no one has ever drawn warmth from the man."),
}
