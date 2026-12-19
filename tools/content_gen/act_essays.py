"""ACT English essays: questions that sit beside a text, as on the test.

The English bank was built from single sentences. The ACT asks its English questions
beside essays (about 340 words with ten questions, or about 185 with five), and about two
in five of them are Production of Writing: whether to add or delete a sentence, where a
sentence belongs, which transition fits, how to end, whether the essay does what the
writer set out to do (docs/gaps/act.md, G1). Nothing like that can be asked of one
sentence.

Each essay here is original and carries ten questions in the official mix: four
Conventions of Standard English, two Knowledge of Language, four Production of Writing.
A tested portion is shown in the text as ``[3: wording as written]``; a point in the text
that a question refers to is shown as ``[3]``; sentences are numbered ``(1)`` where a
question is about their order. Every question keeps the whole essay as its stimulus and
is tagged ``passage-set:<id>``, so the practice test deals an essay with all its
questions (TestAssembler; the English module's ``sets`` rule in exam.yaml says how many).

Options are in authored order, NO CHANGE first where the question has it, and are not
shuffled: within each essay the right answer falls on A, B, C and D about equally often,
and NO CHANGE is right for two of the eight or so questions that offer it.

Facts in the two informative essays (Marie Tharp, Sequoyah) were written from general
knowledge and kept to well-established ones.
"""
from __future__ import annotations

import re

from .util import mc

SET_TAG_PREFIX = "passage-set:"
EST_SECONDS = 42  # 35 minutes for 50 questions
PORTION = "Which choice is the best version of the portion marked [{n}]? (Choose NO CHANGE if it is best as written.)"
NC = "NO CHANGE"

# skill -> (section tag, default subskill)
SKILLS = {
    "punctuation": ("conventions", "punctuation"),
    "sentence_boundaries": ("conventions", "clause_joining"),
    "verb_tense": ("conventions", "tense_consistency"),
    "pronouns": ("conventions", "pronoun_case"),
    "pronoun_antecedent": ("conventions", "antecedent_agreement"),
    "subject_verb_agreement": ("conventions", "agreement"),
    "modifiers": ("conventions", "dangling_modifiers"),
    "parallel_structure": ("conventions", "parallelism"),
    "transitions": ("production", "logical_transitions"),
    "rhetorical_synthesis": ("production", "synthesize_notes"),
    "concision": ("language", "eliminate_redundancy"),
    "usage_idioms": ("language", "confused_words"),
}

SUBSKILL_BY_KIND = {"apostrophe": "apostrophes", "comma": "commas", "fragment": "fragments",
                    "comma-splice": "run_ons", "idiom": "idiomatic_prepositions", "comparative": "comparatives"}

# question: (n, skill, kind, stem or None, [options], index of the right one, [notes], explanation)
ESSAYS = [
    {
        "id": "bakery", "genre": "narrative", "title": "Four in the Morning", "difficulty": "medium",
        "paragraphs": [
            "The summer I turned sixteen, I took a job at [1: Marchetti's Bakery, where] the workday began at four "
            "in the morning. I had imagined bread as something that simply appeared on [2: shelves, I did not know] "
            "that someone had to be awake to make it.",
            "My teacher was Mr. Osei, who had been baking for thirty years and rarely spoke before sunrise. On my "
            "first morning he handed me an apron, pointed to a tub of dough, and went back to his own work. I "
            "watched him shape a loaf in four quick motions. My first attempt looked like a deflated football. [3] "
            "He glanced at it, [4: says] nothing, and slid the tub closer to me.",
            "For weeks I shaped loaves that were lopsided, flat, or both. [5: Therefore,] my hands began to learn "
            "what my mind could not explain. The dough was ready when it pushed back slightly against my palm; it "
            "needed more time when it felt slack. No recipe could have told me [6: this fact that I am describing "
            "here]. I had to feel it several hundred times.",
            "By August, Mr. Osei had stopped checking my work. One morning a delivery driver told Mr. Osei and "
            "[7: I] that the rolls were the best on his route. Mr. Osei nodded toward me. \"Hers,\" he said. It was "
            "the longest compliment I ever received from him.",
            "I still wake earlier [8: then] most people, though no one requires it now. The world at four in the "
            "morning is quiet and unfinished, [9: and I like being there while it rises].",
        ],
        "questions": [
            (1, "punctuation", "apostrophe", None,
             [NC, "Marchettis Bakery, where", "Marchetti's Bakery where,", "Marchettis' Bakery; where"], 0,
             ["Correct. The bakery belongs to one Marchetti, so the apostrophe comes before the s, and the comma sets off the clause that describes the bakery.",
              "Without an apostrophe the name is not possessive.",
              "The comma belongs before 'where', at the start of the describing clause, not after it.",
              "The apostrophe after the s would mean several Marchettis, and a semicolon cannot be followed by a clause that begins with 'where'."],
             "One owner takes 's, and a comma comes before the clause that begins with 'where'."),
            (2, "sentence_boundaries", "comma-splice", None,
             [NC, "shelves; I did not know", "shelves I did not know", "shelves, and not knowing"], 1,
             ["A comma alone cannot join two complete sentences.",
              "Correct. A semicolon joins two complete sentences that are closely related.",
              "With no punctuation at all, the two sentences run together.",
              "'And not knowing' leaves the second half without a subject and a full verb."],
             "'I had imagined ... shelves' and 'I did not know ...' are both complete sentences, so they need a semicolon or a period between them."),
            (3, "rhetorical_synthesis", "add", "At the point marked [3], the writer is considering adding the following true sentence:\n\n"
             "Footballs were first made from inflated animal bladders.\n\nShould the writer make this addition?",
             ["Yes, because it explains the comparison made in the sentence before it.",
              "Yes, because it adds a historical fact that supports the essay's main point.",
              "No, because it distracts from the account of the narrator's first morning.",
              "No, because the essay has already explained how footballs were made."], 2,
             ["The comparison to a deflated football needs no explanation, and the history of footballs does not give one.",
              "The essay's point is about learning to bake; the history of footballs does not support it.",
              "Correct. The paragraph is about the first morning at the bakery, and the sentence leads away from it.",
              "The essay says nothing else about footballs."],
             "A true sentence still does not belong if it leads away from what the paragraph is about."),
            (4, "verb_tense", "tense", None,
             [NC, "saying", "had been saying", "said"], 3,
             ["The other verbs in the series, 'glanced' and 'slid', are in the past tense; 'says' is present.",
              "'Saying' is not a full verb and breaks the series of three past-tense verbs.",
              "'Had been saying' describes something continuing before another past event, which does not fit a single quick action.",
              "Correct. 'Glanced', 'said' and 'slid' are three past-tense verbs in a row."],
             "Three actions in a series take the same tense as the story around them: glanced, said, slid."),
            (5, "transitions", "transition", None,
             [NC, "Gradually, however,", "For example,", "Likewise,"], 1,
             ["'Therefore' would mean that the bad loaves caused the learning; the sentence marks a change, not a result.",
              "Correct. After weeks of failure the hands slowly begin to learn: a contrast that comes little by little.",
              "The sentence is not an example of lopsided loaves; it turns away from them.",
              "'Likewise' would add something similar, but this sentence reports a change."],
             "The sentence before reports failure and this one reports slow improvement, so the link must show contrast."),
            (6, "concision", "concision", None,
             [NC, "this piece of information about dough", "this", "this, which no recipe told me"], 2,
             ["'Fact that I am describing here' adds nothing to 'this'.",
              "The reader already knows that the sentence concerns dough.",
              "Correct. One word says everything the longer versions say.",
              "The clause repeats what the sentence itself has just said."],
             "When a shorter version loses no meaning, it is the better one."),
            (7, "pronouns", "pronoun-case", None,
             [NC, "myself", "me", "mine"], 2,
             ["'I' is a subject form, but here the pronoun is an object of 'told'. Try the sentence without 'Mr. Osei and'.",
              "'Myself' is used only when the subject of the clause is 'I'; the subject here is the driver.",
              "Correct. The driver told me: an object form is needed.",
              "'Mine' shows possession and cannot be the object of 'told'."],
             "Take away 'Mr. Osei and': 'a driver told me' is right, so 'Mr. Osei and me' is right."),
            (8, "usage_idioms", "confused-words", None,
             [NC, "then do", "as", "than"], 3,
             ["'Then' is about time; a comparison takes 'than'.",
              "'Then' is still the wrong word, and 'do' does not mend it.",
              "'Earlier as' is not English; 'as' needs 'as early as'.",
              "Correct. 'Earlier than' makes the comparison."],
             "'Than' compares; 'then' tells when."),
            (9, "rhetorical_synthesis", "conclusion",
             "Which choice best concludes the essay with an image that recalls the narrator's work at the bakery? "
             "(Choose NO CHANGE if the portion marked [9] is best as written.)",
             [NC, "and most people are still asleep at that hour", "which is one reason bakeries open so early",
              "although I sometimes go back to sleep"], 0,
             ["Correct. A world that 'rises' recalls the dough and the bread of the bakery.",
              "This is true of the hour but recalls nothing of the narrator's work.",
              "This explains bakeries' hours; it is not an image, and it turns from the narrator to bakeries in general.",
              "This undercuts the ending and has nothing to do with the bakery."],
             "'Rises' is the word bakers use of dough; it ties the last line to the work the essay describes."),
            (10, "rhetorical_synthesis", "goal",
             "Suppose the writer's primary purpose had been to describe how a skill can be learned through repeated "
             "practice rather than through explanation. Would this essay accomplish that purpose?",
             ["Yes, because it shows the narrator learning to shape dough by feel over many weeks.",
              "Yes, because it lists the steps of the recipe that Mr. Osei taught the narrator.",
              "No, because it is mainly about the history of Marchetti's Bakery.",
              "No, because the narrator never learns to shape a loaf properly."], 0,
             ["Correct. Mr. Osei explains nothing, and the narrator learns by feeling the dough 'several hundred times'.",
              "No recipe is listed; the essay says that no recipe could have taught the skill.",
              "The essay gives none of the bakery's history.",
              "By August the narrator's rolls are praised."],
             "The essay's center is the third paragraph: hands learning what the mind could not explain."),
        ],
    },
    {
        "id": "tharp", "genre": "informative", "title": "Exploring on Paper", "difficulty": "medium",
        "paragraphs": [
            "In 1952, Marie Tharp was working at a drafting table in New York, turning columns of numbers into "
            "pictures. The numbers [1: was] depth measurements gathered by research ships crossing the Atlantic. At "
            "the time, women were not permitted aboard those ships, so Tharp did her exploring [2: on paper, without "
            "ever going aboard the ships].",
            "As she plotted six parallel profiles of the ocean floor, she noticed something unexpected. Each profile "
            "showed a deep notch running down the center of the Mid-Atlantic [3: Ridge, the long mountain chain] "
            "beneath the ocean. The notches lined up. [4] Tharp concluded that a valley ran the length of the ridge, "
            "a rift where the seafloor was pulling apart.",
            "Her colleague Bruce Heezen at first dismissed the idea. A rift implied that continents move, a theory "
            "that most American geologists of the time were opposed [5: against]. [6: For instance,] Tharp checked "
            "her work and reached the same result. Months later, another researcher in the same laboratory mapped "
            "the locations of undersea earthquakes. They fell along the very valley Tharp had drawn.",
            "In 1957 Tharp and Heezen published their first map of the North Atlantic floor. Painted by the "
            "Austrian artist Heinrich Berann, [7: Tharp and Heezen completed a map of the entire ocean floor twenty "
            "years later]. It showed the public, for the first time, a continuous range of mountains winding "
            "through every ocean.",
            "Tharp's name was left off some of the early papers based on her [8: work. Although recognition came "
            "late. Today] her 1977 map hangs in classrooms and museums, and the rift she found is understood as "
            "[9: a place where new seafloor is made].",
        ],
        "questions": [
            (1, "subject_verb_agreement", "agreement", None,
             [NC, "is", "has been", "were"], 3,
             ["'Numbers' is plural, and 'was' is singular.",
              "'Is' is singular and in the present; the subject is plural and the account is in the past.",
              "'Has been' is singular; the subject is plural.",
              "Correct. The plural subject 'numbers' takes 'were'."],
             "The subject is 'numbers', so the verb is plural: the numbers were measurements."),
            (2, "concision", "concision", None,
             [NC, "on paper, since she was not permitted aboard", "on paper",
              "on paper and not aboard a ship, where she could not go"], 2,
             ["The sentence has already said that women were not permitted aboard.",
              "This repeats the first half of the same sentence.",
              "Correct. The sentence has already given the reason; 'on paper' completes it.",
              "This says twice more what the sentence has already said."],
             "The first half of the sentence explains why; the second half need not say it again."),
            (3, "punctuation", "comma", None,
             [NC, "Ridge the long mountain chain", "Ridge; the long mountain chain", "Ridge. The long mountain chain"], 0,
             ["Correct. A comma sets off the phrase that renames the Mid-Atlantic Ridge.",
              "A phrase that renames a noun needs a comma before it.",
              "A semicolon needs a complete sentence after it; 'the long mountain chain beneath the ocean' is not one.",
              "A period would leave 'The long mountain chain beneath the ocean' as a fragment."],
             "A phrase that renames the noun beside it is set off with a comma."),
            (4, "rhetorical_synthesis", "delete",
             "The writer is considering deleting the sentence just before the point marked [4] (\"The notches lined "
             "up.\"). Should the sentence be kept or deleted?",
             ["Kept, because it gives the observation that leads to Tharp's conclusion.",
              "Kept, because it explains how the depth measurements were gathered.",
              "Deleted, because it repeats information given in the first paragraph.",
              "Deleted, because it contradicts the description of the six profiles."], 0,
             ["Correct. A notch in each profile means little until the notches line up; that is what suggests one long valley.",
              "The sentence says nothing about how measurements were gathered.",
              "The first paragraph does not mention notches.",
              "It adds to the description of the profiles; it does not contradict it."],
             "The next sentence, 'Tharp concluded that a valley ran the length of the ridge', depends on this one."),
            (5, "usage_idioms", "idiom", None,
             [NC, "with", "from", "to"], 3,
             ["'Opposed against' is not idiomatic English.",
              "'Opposed with' is not idiomatic English.",
              "'Opposed from' is not idiomatic English.",
              "Correct. The idiom is 'opposed to'."],
             "English says 'opposed to' a theory."),
            (6, "transitions", "transition", None,
             [NC, "Nevertheless,", "As a result,", "Similarly,"], 1,
             ["Checking her work is not an example of geologists rejecting a theory.",
              "Correct. In spite of the dismissal and the general opposition, Tharp checked her work and stood by it.",
              "Her result did not come about because others rejected the theory.",
              "Tharp's action is contrasted with her colleagues' view, not likened to it."],
             "The sentences before describe opposition; this one describes Tharp holding to her finding in spite of it."),
            (7, "modifiers", "dangling-modifier", None,
             [NC, "a map of the entire ocean floor was completed by Tharp and Heezen twenty years later",
              "twenty years later Tharp and Heezen completed a map of the entire ocean floor",
              "the entire ocean floor was mapped by Tharp and Heezen twenty years later"], 1,
             ["As written, the sentence says that Tharp and Heezen were painted by Berann.",
              "Correct. What Berann painted was the map, so 'a map' must come right after the opening phrase.",
              "'Twenty years later' now follows the opening phrase, and Tharp and Heezen are still what the phrase seems to describe.",
              "This says that the ocean floor itself was painted by Berann."],
             "The thing described by an opening phrase must come directly after it: Berann painted the map."),
            (8, "sentence_boundaries", "fragment", None,
             [NC, "work, although recognition came late, today", "work. Recognition came late, but today",
              "work, recognition came late, but today"], 2,
             ["'Although recognition came late' cannot stand alone as a sentence.",
              "This strings three statements together with commas, and 'although' has nothing clear to attach to.",
              "Correct. Two complete sentences, the second joining its two halves with a comma and 'but'.",
              "A comma alone cannot join 'Tharp's name was left off ...' to 'recognition came late'."],
             "A clause that begins with 'although' needs a main clause; a comma cannot join two sentences."),
            (9, "rhetorical_synthesis", "conclusion",
             "Which choice best concludes the essay by indicating the lasting scientific importance of Tharp's "
             "discovery? (Choose NO CHANGE if the portion marked [9] is best as written.)",
             [NC, "one of the many features that she drew", "something that Heezen had once doubted",
              "a valley deep beneath the Atlantic"], 0,
             ["Correct. It says what the rift is now known to be, which is why the discovery matters.",
              "This makes the rift one feature among many and says nothing of its importance.",
              "This looks back to a doubt, not forward to the discovery's importance.",
              "This only says again where the rift is."],
             "Only 'a place where new seafloor is made' tells the reader what the discovery came to mean."),
            (10, "rhetorical_synthesis", "goal",
             "Suppose the writer's primary purpose had been to explain the methods by which research ships of the "
             "1950s measured the depth of the ocean. Would this essay accomplish that purpose?",
             ["Yes, because it describes the six profiles that Tharp plotted from the ships' data.",
              "Yes, because it explains why women were not permitted aboard the ships.",
              "No, because it focuses on what Tharp found in the measurements, not on how they were made.",
              "No, because it argues that the ships' measurements were inaccurate."], 2,
             ["The profiles are what Tharp made from the data; the essay does not say how the ships took their measurements.",
              "The essay mentions the rule but does not explain it, and the rule is not a method of measuring.",
              "Correct. The essay is about Tharp's discovery and its reception; the ships' methods are never described.",
              "The essay treats the measurements as sound; Tharp's finding rests on them."],
             "The essay begins after the measuring is done, with Tharp at her drafting table."),
        ],
    },
    {
        "id": "lawn", "genre": "argument", "title": "Half a Lawn", "difficulty": "medium",
        "paragraphs": [
            "Every Saturday from April to October, my street [1: fills] with the sound of mowers. My neighbors are "
            "tending their lawns, and for years I tended mine. Then I added up what the grass was costing me, and I "
            "let half of it go.",
            "A lawn asks for a great deal. [2: They] must be watered through dry weeks, fed with fertilizer, and "
            "[3: you have to cut it] before it grows taller than a few inches. [4: For example,] it offers almost nothing "
            "to the insects and birds that share the neighborhood. A clipped lawn has no flowers for bees and no "
            "seeds for sparrows.",
            "Three years ago I replaced the back half of my yard with plants [5: that are native plants originally "
            "from this region]: coneflower, milkweed, and little bluestem grass. The first summer, the plot looked "
            "ragged, and one neighbor asked whether I had given up on the yard. By the second summer, however, the "
            "plants had filled in. [6: I counted eleven kinds of butterflies in July.] Goldfinches came for the "
            "coneflower seeds in the fall.",
            "The native plot needs far less from me than the lawn did. Because these plants evolved here, they "
            "[7: survives] on rainfall once their roots are established. I do not fertilize them, and I cut them "
            "back only once a year. The change has had a visible [8: affect] on my water bill.",
            "(1) I am not asking anyone to give up grass entirely. (2) But most yards have a corner that no one "
            "uses. (3) Children need somewhere to play, and a lawn is good for that. (4) Planting that corner with "
            "natives costs little, saves work, and gives the neighborhood's wildlife a place to live.",
        ],
        "questions": [
            (1, "sentence_boundaries", "fragment", None,
             [NC, "filling", "which fills", "having filled"], 0,
             ["Correct. 'Fills' gives the sentence its main verb.",
              "'Filling' is not a full verb, so the sentence would have none.",
              "'Which fills' turns the rest of the sentence into a describing clause and leaves no main verb.",
              "'Having filled' is not a full verb, so the sentence would be a fragment."],
             "Every sentence needs a main verb; only 'fills' supplies one."),
            (2, "pronoun_antecedent", "antecedent", None,
             [NC, "It", "These", "Those lawns"], 1,
             ["'They' is plural, but it stands for 'a lawn', which is singular; the rest of the sentence says 'it grows'.",
              "Correct. 'It' stands for 'a lawn' and matches 'it grows' later in the sentence.",
              "'These' is plural and has no plural noun to stand for.",
              "'Those lawns' is plural and clashes with 'it grows' later in the sentence."],
             "A pronoun matches the noun it stands for: a lawn is 'it'."),
            (3, "parallel_structure", "parallelism", None,
             [NC, "cutting it", "cut", "to be cutting it"], 2,
             ["The series is 'watered ... fed ... cut'; 'you have to cut it' breaks the pattern.",
              "'Cutting it' does not match 'watered' and 'fed'.",
              "Correct. 'It must be watered, fed, and cut': three matching forms.",
              "'To be cutting it' does not match 'watered' and 'fed'."],
             "Items in a series take the same form: watered, fed, cut."),
            (4, "transitions", "transition", None,
             [NC, "In return,", "Similarly,", "Because of this,"], 1,
             ["What follows is not an example of what a lawn asks for; it is what a lawn gives.",
              "Correct. After what a lawn asks comes what it gives back, which is almost nothing.",
              "The sentence contrasts giving with asking; it does not add a similar point.",
              "The lawn's needs do not cause it to offer nothing to wildlife."],
             "The paragraph weighs what a lawn takes against what it returns, and 'In return' marks the turn."),
            (5, "concision", "concision", None,
             [NC, "native to and originating in this region", "that are regionally native to this region",
              "native to this region"], 3,
             ["'Native' and 'originally from this region' say the same thing, and 'plants' is repeated.",
              "'Native to' and 'originating in' say the same thing.",
              "'Regionally' repeats 'to this region'.",
              "Correct. It says once what the others say twice."],
             "'Native to this region' is complete; every longer version repeats part of it."),
            (6, "rhetorical_synthesis", "evidence",
             "Which choice provides the most specific evidence that the plot attracted wildlife? (Choose NO CHANGE "
             "if the portion marked [6] is best as written.)",
             [NC, "The plot was much more interesting to look at.", "Many living things seemed to enjoy it.",
              "I spent most of July outdoors."], 0,
             ["Correct. A count of butterflies, with a number and a month, is specific evidence of wildlife.",
              "This is about how the plot looked, not about wildlife.",
              "This is about wildlife but is vague: no kind, no number.",
              "This is about the writer, not about wildlife."],
             "Specific evidence names what was seen and how much: eleven kinds of butterflies in July."),
            (7, "subject_verb_agreement", "agreement", None,
             [NC, "is surviving", "has survived", "survive"], 3,
             ["'They' is plural; 'survives' is singular.",
              "'Is surviving' is singular; the subject 'they' is plural.",
              "'Has survived' is singular; the subject 'they' is plural.",
              "Correct. The plural 'they' takes 'survive'."],
             "The subject is 'they', so the verb is plural: they survive."),
            (8, "usage_idioms", "confused-words", None,
             [NC, "affecting", "effect", "effected"], 2,
             ["'Affect' is usually a verb; after 'a visible' the sentence needs a noun.",
              "'Affecting' is not a noun that can follow 'a visible' here.",
              "Correct. 'Effect' is the noun: the change has had an effect.",
              "'Effected' is a verb form and cannot follow 'a visible'."],
             "'Effect' is the noun and 'affect' the verb: a change affects the bill; it has an effect on it."),
            (9, "rhetorical_synthesis", "placement",
             "For the sake of logic and cohesion, Sentence 3 of the last paragraph should be placed:",
             ["where it is now.", "before Sentence 1.", "after Sentence 1.", "after Sentence 4."], 2,
             ["Where it is, it separates 'a corner that no one uses' from 'that corner' in Sentence 4.",
              "Placed first, it would give a reason for keeping grass before the writer has said that grass may be kept.",
              "Correct. It gives the reason for Sentence 1, and it lets 'But most yards have a corner' lead straight into 'that corner'.",
              "Placed last, it would end an argument for native plants with a point in favor of lawns."],
             "Sentence 3 explains why no one is asked to give up grass, and Sentences 2 and 4 belong together."),
            (10, "rhetorical_synthesis", "goal",
             "Suppose the writer's primary purpose had been to persuade readers to replace part of a lawn with native "
             "plants. Would this essay accomplish that purpose?",
             ["Yes, because it sets the costs of a lawn against the benefits the writer has seen from a native plot.",
              "Yes, because it proves that lawns are harmful to the children who play on them.",
              "No, because it admits that the plot looked ragged during its first summer.",
              "No, because it describes only what the writer's neighbors do with their yards."], 0,
             ["Correct. The essay weighs what a lawn costs, reports what the plot brought, and ends by urging readers to plant a corner.",
              "The essay says a lawn is good for children's play.",
              "Admitting a drawback does not defeat the argument; the essay goes on to show the plot recovering.",
              "Most of the essay is about the writer's own yard."],
             "The essay argues from experience and ends with a modest request: plant the corner no one uses."),
        ],
    },
    {
        "id": "sequoyah", "genre": "informative", "title": "Eighty-Six Characters", "difficulty": "medium",
        "paragraphs": [
            "In the early 1800s, a Cherokee silversmith named Sequoyah became fascinated by the marks that American "
            "settlers made on paper. He could not read English, but he understood what the marks [1: accomplished, "
            "they] carried a person's words across distance and time. He decided that the Cherokee language should "
            "have the same power.",
            "His first idea was to invent a symbol for every word. Before long he [2: has] more symbols than anyone "
            "could remember. [3: In addition,] he tried a different approach. Listening closely to Cherokee speech, "
            "[4: the words were found by him to be] built from a limited set of syllables. He created one character "
            "for each syllable, [5: eighty-six in total number altogether].",
            "The work took about twelve years, and it was not admired. [6] Some neighbors suspected that the strange "
            "marks were a kind of witchcraft. Sequoyah persisted, and in 1821 he was ready to show the system to the "
            "leaders of the Cherokee Nation. He and his young daughter, Ayoka, were placed in separate rooms. Each "
            "wrote down messages dictated by the leaders, and each read the other's messages aloud without error.",
            "The syllabary spread with remarkable speed. Because each character stood for a sound that Cherokee "
            "speakers already knew, a person could learn to read in weeks, far [7: more quicker] than was possible "
            "in English. [8: Within a few years, thousands of Cherokee people could read and write their own "
            "language.] In 1828 the Cherokee Phoenix, a newspaper printed in both Cherokee and English, began "
            "publication.",
            "Writing systems usually [9: develop] over centuries, shaped by many hands. Sequoyah's is one of the "
            "very few known to have been created by a single person who could not already read. It is still in use "
            "today.",
        ],
        "questions": [
            (1, "sentence_boundaries", "comma-splice", None,
             [NC, "accomplished they", "accomplished: they", "accomplished; and they"], 2,
             ["A comma alone cannot join two complete sentences.",
              "With no punctuation, the two sentences run together.",
              "Correct. A colon introduces the explanation of what the marks accomplished.",
              "A semicolon already joins the two sentences; adding 'and' after it is an error."],
             "The second sentence explains the first, and a colon is the mark for that."),
            (2, "verb_tense", "tense", None,
             [NC, "will have", "is having", "had"], 3,
             ["The account is in the past tense; 'has' is present.",
              "'Will have' is future; the events are long past.",
              "'Is having' is present; the events are long past.",
              "Correct. 'Had' keeps the past tense of the sentences around it."],
             "The paragraph tells of past events, so its verbs stay in the past: was, had, tried."),
            (3, "transitions", "transition", None,
             [NC, "For this reason,", "For example,", "In the same way,"], 1,
             ["He did not add a second approach to the first; he gave the first one up.",
              "Correct. Because the symbols were too many to remember, he tried something else.",
              "The new approach is not an example of having too many symbols.",
              "The new approach differed from the first; it was not like it."],
             "Too many symbols is the cause; trying a different approach is the result."),
            (4, "modifiers", "dangling-modifier", None,
             [NC, "the words, he found, were", "it was found that the words were", "he found that the words were"], 3,
             ["As written, the sentence says that the words were listening to Cherokee speech.",
              "'The words' still follows the opening phrase, as if the words were listening.",
              "'It' follows the opening phrase, so no one is said to be listening.",
              "Correct. Sequoyah was the one listening, so 'he' must follow the opening phrase."],
             "The person doing the listening must come directly after 'Listening closely to Cherokee speech'."),
            (5, "concision", "concision", None,
             [NC, "eighty-six in all", "a total sum of eighty-six in all", "eighty-six, counting each one"], 1,
             ["'In total', 'number' and 'altogether' all say the same thing.",
              "Correct. 'In all' says once that eighty-six is the total.",
              "'Total', 'sum' and 'in all' say the same thing three times.",
              "'Counting each one' adds nothing to a count."],
             "A total needs to be called a total only once."),
            (6, "rhetorical_synthesis", "add",
             "At the point marked [6], the writer is considering adding the following true sentence:\n\n"
             "Silversmiths of the period often marked their work with a personal stamp.\n\n"
             "Should the writer make this addition?",
             ["Yes, because it explains why Sequoyah became interested in writing.",
              "Yes, because it shows that the Cherokee already had a system of writing.",
              "No, because it interrupts the account of how Sequoyah's work was received.",
              "No, because the essay never mentions that Sequoyah was a silversmith."], 2,
             ["The first paragraph gives his reason: the marks that settlers made on paper.",
              "A maker's stamp is not a writing system, and the essay says the language had none.",
              "Correct. The sentence before says the work was not admired, and the sentence after says how; the addition would come between them.",
              "The first sentence of the essay calls him a silversmith."],
             "'It was not admired' is followed at once by its illustration; nothing should come between them."),
            (7, "usage_idioms", "comparative", None,
             [NC, "quickest", "more quickly", "most quick"], 2,
             ["'More' and the ending '-er' both mark the comparison; only one is needed, and the adverb is 'quickly'.",
              "'Quickest' compares three or more, and 'than' calls for a comparison of two.",
              "Correct. 'More quickly than' compares two things with an adverb.",
              "'Most' compares three or more, and 'quick' is an adjective where an adverb is needed."],
             "Before 'than', use the comparative; to describe how a person learns, use the adverb: more quickly than."),
            (8, "rhetorical_synthesis", "evidence",
             "Which choice most effectively supports the claim made in the first sentence of the paragraph, that the "
             "syllabary \"spread with remarkable speed\"? (Choose NO CHANGE if the portion marked [8] is best as "
             "written.)",
             [NC, "Sequoyah had worked on the characters for a long time.", "Many people found the characters handsome.",
              "Reading is a skill that is useful to almost everyone."], 0,
             ["Correct. Thousands of readers within a few years is direct evidence of rapid spread.",
              "How long the work took says nothing about how fast it spread.",
              "Whether people admired the characters does not show how fast their use spread.",
              "This is a general remark about reading, not evidence about the syllabary."],
             "A claim about speed is supported by a number of people and a span of time."),
            (9, "subject_verb_agreement", "agreement", None,
             [NC, "develops", "is developing", "has developed"], 0,
             ["Correct. The plural subject 'systems' takes 'develop'.",
              "'Develops' is singular; the subject 'systems' is plural.",
              "'Is developing' is singular; the subject 'systems' is plural.",
              "'Has developed' is singular; the subject 'systems' is plural."],
             "The subject is 'writing systems', so the verb is plural: systems develop."),
            (10, "rhetorical_synthesis", "goal",
             "Suppose the writer's primary purpose had been to describe how one person created a writing system and "
             "how it came to be adopted. Would this essay accomplish that purpose?",
             ["Yes, because it follows Sequoyah's work from his first idea to the syllabary's rapid spread.",
              "Yes, because it compares the Cherokee syllabary in detail with several other writing systems.",
              "No, because it is mainly a history of the Cherokee Phoenix newspaper.",
              "No, because it never explains what the characters of the syllabary stand for."], 0,
             ["Correct. The essay moves from the idea, through the failed first attempt and the test of 1821, to thousands of readers.",
              "Other writing systems are mentioned only in one general sentence.",
              "The newspaper appears in a single sentence.",
              "The second paragraph says that each character stands for a syllable."],
             "Creation fills the first three paragraphs and adoption the fourth."),
        ],
    },
]

_MARK = re.compile(r"\[(\d+)(?:: ([^\]]+))?\]")


def essay_text(essay) -> str:
    return "\n\n".join(essay["paragraphs"])


def portions(essay) -> dict:
    """n -> the wording shown for it in the text (None for a bare point marker)."""
    return {int(n): wording for n, wording in _MARK.findall(essay_text(essay))}


def corrected(essay) -> str:
    """The essay as it reads with every right answer in place and the markers removed."""
    right = {}
    for n, skill, kind, stem, options, ci, notes, why in essay["questions"]:
        if options[0] == NC:
            right[n] = options[ci]
    shown = portions(essay)

    def put(match):
        n = int(match.group(1))
        if match.group(2) is None:
            return ""
        return shown[n] if right.get(n, NC) == NC else right[n]
    text = _MARK.sub(put, essay_text(essay))
    return re.sub(r" +", " ", re.sub(r"\(\d\) ", "", text)).replace(" .", ".")


def set_id(essay) -> str:
    return f"essay-{essay['id']}"


def build_sets() -> list:
    """Every essay as {"id", "difficulty", "questions": [(skill, body), ...]}, in authored order."""
    out = []
    for essay in ESSAYS:
        stim = {"type": "passage", "title": essay["title"], "text": essay_text(essay)}
        questions = []
        for n, skill, kind, stem, options, ci, notes, why in essay["questions"]:
            section, subskill = SKILLS[skill]
            subskill = SUBSKILL_BY_KIND.get(kind, subskill)
            prompt = stem or PORTION.format(n=n)
            tags = [section, "essay", kind, f"genre:{essay['genre']}", SET_TAG_PREFIX + set_id(essay)]
            if options[0] == NC:
                tags.append("act-no-change")
            body = mc(prompt, list(options), ci, list(notes), subskill=subskill, qtype="passage_reading",
                      explanation=why, est=EST_SECONDS, stimulus=stim, tags=tags)
            questions.append((skill, body))
        out.append({"id": set_id(essay), "difficulty": essay["difficulty"], "questions": questions})
    return out
