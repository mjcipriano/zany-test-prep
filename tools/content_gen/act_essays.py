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

The enhanced test has no questions on idiom alone ("opposed to" or "opposed against"), so the
essays have none: ACT, "Design Framework for the ACT Enhancements" (R2519, February 2026),
1.5.1.2.4. Knowledge of Language is concision, precise words, tone and style; commonly
confused words count as Conventions.

The facts of the informative essays were checked against sources: docs/fact-checks.md and
docs/fact-checks/v321-act-texts.md.
"""
from __future__ import annotations

import re

from .act_essays2 import ESSAYS2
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
    "usage_idioms": ("conventions", "confused_words"),   # ACT counts confused words under Usage
}

SUBSKILL_BY_KIND = {"apostrophe": "apostrophes", "comma": "commas", "fragment": "fragments",
                    "comma-splice": "run_ons", "idiom": "idiomatic_prepositions", "comparative": "comparatives",
                    "relative-pronoun": "pronouns", "misplaced-modifier": "modifiers", "who-whom": "pronouns",
                    "unneeded-mark": "commas", "nonrestrictive": "commas", "verb-form": "verb_tense",
                    "precise": "precise_words", "tone": "tone_style", "style": "tone_style"}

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
            "[8: I retain the habit of commencing my day in advance of the general population], though no one requires it now. The world at four in the "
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
            (8, "concision", "tone", "Which choice for the portion marked [8] best keeps the plain, conversational tone of the "
             "essay? (Choose NO CHANGE if it is best as written.)",
             [NC,
              "My mornings, as ever, precede those of the majority",
              "I'm up way before everybody, trust me",
              "I still wake earlier than most people"], 3,
             ["'Commencing my day in advance of the general population' is the language of a report, not of "
              "this narrator.",
              "'Precede those of the majority' is stiff; the narrator speaks simply everywhere else.",
              "'Way before everybody, trust me' is chattier than anything else in the essay.",
              "Correct. It is as plain as 'I had to feel it several hundred times.'"],
             "The narrator uses short, everyday words, neither formal nor slangy; the new sentence should "
             "sound like the others."),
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
            "Her colleague Bruce Heezen at first dismissed the idea. A rift implied that continents move, a theory that most American geologists of the time [5: disproved]. [6: For instance,] Tharp checked "
            "her work and reached the same result. Later, another researcher in the same laboratory mapped "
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
            (5, "concision", "precise", "Which word is the most precise choice for the portion marked [5]? (Choose NO CHANGE if it is "
             "best as written.)",
             [NC, "disobeyed", "discontinued", "rejected"], 3,
             ["To disprove a theory is to show that it is false. They did not do that; the essay ends by "
              "saying that the rift is real.",
              "People disobey orders or rules, not theories.",
              "To discontinue something is to stop doing or making it.",
              "Correct. To reject a theory is to refuse to accept it, which is what most geologists did."],
             "Four words that all say 'no' in some way; only one says 'would not accept.'"),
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
            "plants had filled in. [6: I counted eleven kinds of butterflies in July.] Goldfinches hung from the "
            "seed heads in the fall.",
            "The native plot needs far less from me than the lawn did. Because these plants evolved here, they "
            "[7: survives] on rainfall once their roots are established. I do not fertilize them, and I cut them "
            "back only once a year. [8: The resultant diminution of my expenditure on water is considerable.]",
            "(1) I am not asking anyone to give up grass entirely. (2) But most yards have a corner that no one "
            "uses. (3) Children, after all, need somewhere to play, and a lawn is good for that. (4) Planting that corner with "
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
            (8, "concision", "tone", "Which choice for the portion marked [8] best keeps the plain, friendly tone of the essay? "
             "(Choose NO CHANGE if it is best as written.)",
             [NC,
              "My water bill has, no joke, totally tanked.",
              "My water bill has dropped, too.",
              "One observes, with some gratification, a smaller bill for water."], 2,
             ["'Resultant diminution of my expenditure' belongs in an accountant's report.",
              "'No joke, totally tanked' is slang, and the writer uses none anywhere else.",
              "Correct. It is short and direct, like 'I do not fertilize them.'",
              "'One observes, with some gratification' is far more formal than a writer who says 'I' and "
              "'my yard.'"],
             "Read the sentence before it aloud, then each choice; the right one sounds like the same "
             "person talking."),
            (9, "rhetorical_synthesis", "placement",
             "For the sake of logic and cohesion, Sentence 3 of the last paragraph should be placed:",
             ["where it is now.", "before Sentence 1.", "after Sentence 1.", "after Sentence 4."], 2,
             ["Where it is, it separates 'a corner that no one uses' from 'that corner' in Sentence 4.",
              "'After all' supports something already said; placed first, the sentence would have nothing to support.",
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
            "marks were a kind of witchcraft. Sequoyah persisted, and in the early 1820s he was ready to show the "
            "system to Cherokee leaders. He asked them to say words aloud, and he wrote the words down. Then his "
            "young daughter, Ayoka, who had been out of hearing, was called in and read them back.",
            "The syllabary spread with remarkable speed. Because each character stood for a sound that Cherokee "
            "speakers already knew, the system could be [7: accomplished] far more quickly than English spelling. "
            "[8: By 1825, most Cherokees could read and write their own language.] In 1828 the Cherokee Phoenix, a newspaper printed in both Cherokee and English, began "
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
            (7, "concision", "precise", "Which word is the most precise choice for the portion marked [7]? (Choose NO CHANGE if it is "
             "best as written.)",
             [NC, "discovered", "learned", "instructed"], 2,
             ["To accomplish something is to finish it, as one finishes a task; the sentence is about "
              "readers coming to know the system.",
              "Sequoyah had already made the system; no one else had to discover it.",
              "Correct. The sentence compares how quickly people could learn two ways of writing.",
              "People are instructed; a system is taught or learned."],
             "Ask who is doing what: Cherokee speakers are learning a system."),
            (8, "rhetorical_synthesis", "evidence",
             "Which choice most effectively supports the claim made in the first sentence of the paragraph, that the "
             "syllabary \"spread with remarkable speed\"? (Choose NO CHANGE if the portion marked [8] is best as "
             "written.)",
             [NC, "Sequoyah had worked on the characters for a long time.", "Many people found the characters handsome.",
              "Reading is a skill that is useful to almost everyone."], 0,
             ["Correct. Most of a people reading and writing within a few years is direct evidence of rapid spread.",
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
             ["Correct. The essay moves from the idea, through the failed first attempt and the test before the leaders, to a people who could read.",
              "Other writing systems are mentioned only in one general sentence.",
              "The newspaper appears in a single sentence.",
              "The second paragraph says that each character stands for a syllable."],
             "Creation fills the first three paragraphs and adoption the fourth."),
        ],
    },
    {
        "id": "telescope", "genre": "narrative", "title": "A Tube in a Closet", "difficulty": "medium",
        "paragraphs": [
            "My grandmother kept a telescope in her hall [1: closet. Behind] the winter coats. It had belonged to my "
            "grandfather, and after he died no one [2: touches] it for eleven years. The summer I stayed with her, "
            "I asked whether I could set it up in the yard.",
            "She did not answer right away. Then she carried the tripod outside herself, unfolded its legs, and "
            "[3: showing] me how to level it on the uneven grass. Her hands remembered the work. [4] I realized "
            "that she had done this many times before, standing beside him.",
            "The first night, I found nothing but [5: blurred streetlights that were out of focus]. [6: For "
            "example, on the second night] I found the Moon, which filled the eyepiece so brightly that I stepped "
            "back. My grandmother laughed. She told me to look along the line where the lit part met the dark, "
            "because the shadows there [7: make] the craters stand out.",
            "By August we had a routine. [8: I would carry the telescope out at dusk, and she would bring two "
            "chairs and a thermos of tea.] She knew the names of stars I could not find on my chart. When I asked "
            "how she had learned them, she said only that she had been a good listener.",
            "At the end of the summer she told me to take the telescope home. I said I could not accept it, because it was hers. [9: She shook her head and said that telescopes ought to be used.] It "
            "stands in my own yard now, and on clear nights I level it the way she taught me.",
        ],
        "questions": [
            (1, "sentence_boundaries", "fragment", None,
             [NC, "closet, behind", "closet; behind", "closet. It being behind"], 1,
             ["'Behind the winter coats' has no subject or verb and cannot stand as a sentence.",
              "Correct. The phrase tells where in the closet, so it joins the sentence after a comma.",
              "A semicolon needs a complete sentence after it.",
              "'It being behind the winter coats' has no full verb and is still a fragment."],
             "A phrase that only tells where belongs to the sentence it describes."),
            (2, "verb_tense", "tense", None,
             [NC, "has touched", "will touch", "touched"], 3,
             ["The account is in the past; 'touches' is present.",
              "'Has touched' reaches to the present, but the eleven years ended before that summer.",
              "'Will touch' is future; the events are past.",
              "Correct. 'Touched' matches 'died' and the past tense of the account."],
             "After 'he died', the story stays in the past: no one touched it."),
            (3, "parallel_structure", "parallelism", None,
             [NC, "to show", "showed", "had been showing"], 2,
             ["The series is 'carried ... unfolded ...'; 'showing' does not match.",
              "'To show' does not match 'carried' and 'unfolded'.",
              "Correct. 'Carried', 'unfolded' and 'showed' are three matching past-tense verbs.",
              "'Had been showing' does not match the simple past of the other two verbs."],
             "Three actions in a series take the same form: carried, unfolded, showed."),
            (4, "rhetorical_synthesis", "add",
             "At the point marked [4], the writer is considering adding the following true sentence:\n\n"
             "A tripod has three legs because three points always rest steadily on uneven ground.\n\n"
             "Should the writer make this addition?",
             ["Yes, because it explains why the tripod had to be leveled on the grass.",
              "Yes, because it shows how much the narrator's grandmother knew about telescopes.",
              "No, because the essay has already explained why a tripod has three legs.",
              "No, because it turns from the grandmother, at the moment the narrator understands her, to a general fact."], 3,
             ["It explains why a tripod is steady, not why it must be leveled, and the paragraph is not about tripods.",
              "The sentence is a general fact; it is not presented as something the grandmother said or knew.",
              "The essay says nothing else about why tripods have three legs.",
              "Correct. 'Her hands remembered the work' leads straight to what the narrator realizes; the fact would come between them."],
             "The two sentences around the point belong together: what her hands did, and what that told the narrator."),
            (5, "concision", "concision", None,
             [NC, "blurred streetlights", "streetlights that were blurred and unfocused",
              "blurry, out-of-focus streetlights that I could not see clearly"], 1,
             ["'Blurred' and 'out of focus' say the same thing.",
              "Correct. 'Blurred' says it once.",
              "'Blurred' and 'unfocused' say the same thing.",
              "This says three times that the streetlights were not clear."],
             "One word for the blur is enough."),
            (6, "transitions", "transition", None,
             [NC, "On the second night, however,", "On the second night, therefore,", "Similarly, on the second night"], 1,
             ["Finding the Moon is not an example of finding nothing but streetlights.",
              "Correct. The second night's success is set against the first night's failure.",
              "The failure of the first night did not cause the success of the second.",
              "The second night was unlike the first, not similar to it."],
             "Nothing but streetlights, then the Moon: the link must mark a contrast."),
            (7, "subject_verb_agreement", "agreement", None,
             [NC, "makes", "is making", "has made"], 0,
             ["Correct. The plural subject 'shadows' takes 'make'.",
              "'Makes' is singular; the subject 'shadows' is plural.",
              "'Is making' is singular; the subject 'shadows' is plural.",
              "'Has made' is singular; the subject 'shadows' is plural."],
             "The subject is 'shadows', not 'there', so the verb is plural: the shadows make."),
            (8, "rhetorical_synthesis", "evidence",
             "Which choice best illustrates the \"routine\" mentioned in the sentence before it? (Choose NO CHANGE if "
             "the portion marked [8] is best as written.)",
             [NC, "The weather that month was unusually clear.", "A routine can make an evening pass quickly.",
              "I had never been interested in astronomy before."], 0,
             ["Correct. It says what each of them did every evening, which is what a routine is.",
              "The weather is not something the two of them did.",
              "This is a general remark about routines; it does not say what theirs was.",
              "This is about the narrator's past, not about the evenings in August."],
             "To illustrate a routine, say what was done each time."),
            (9, "concision", "style", "Which choice uses a plain, striking image to give the grandmother's reason? (Choose NO CHANGE "
             "if the portion marked [9] is best as written.)",
             [NC,
              "She shook her head and said that it was of no further use to her.",
              "She shook her head and said that a telescope in a closet is only a tube.",
              "She shook her head and said that I would probably use it more than she would."], 2,
             ["This is a reason, but it is a general statement, with nothing to picture.",
              "This is a reason without an image.",
              "Correct. The reader sees the thing turn into something less, and understands why it has to "
              "be taken outside.",
              "This is sensible but gives the reader nothing to picture."],
             "The question asks for two things, a reason and an image; only one choice has both."),
            (10, "rhetorical_synthesis", "goal",
             "Suppose the writer's primary purpose had been to explain how a telescope gathers and focuses light. "
             "Would this essay accomplish that purpose?",
             ["Yes, because it describes how the Moon filled the eyepiece.",
              "Yes, because it explains how to level a tripod on uneven grass.",
              "No, because it is a personal account of a summer with the narrator's grandmother, not an explanation of the instrument.",
              "No, because the narrator never manages to see anything through the telescope."], 2,
             ["Seeing the Moon is an event in the story; nothing is said about how the telescope forms an image.",
              "The essay mentions leveling but does not explain it, and leveling is not how a telescope focuses light.",
              "Correct. The essay is about the grandmother, her memories and her gift; the optics are never discussed.",
              "The narrator finds the Moon on the second night."],
             "The telescope is the occasion of the essay; the grandmother is its subject."),
        ],
    },
    {
        "id": "leaves", "genre": "informative", "title": "What the Green Was Hiding", "difficulty": "medium",
        "paragraphs": [
            "Each autumn, the hills of New England turn yellow, orange, and red, and visitors drive hundreds of "
            "miles to see [1: them with their own eyes in person]. The display looks like an addition, as if the "
            "trees had been painted. [2: Much of it, for example,] is a subtraction.",
            "Through spring and summer, leaves are green because they are full of chlorophyll, the pigment that "
            "captures sunlight for making sugar. Chlorophyll is not [3: stable; a leaf] must keep producing it. As "
            "days shorten in autumn, a tree stops making chlorophyll and [4: began] to seal off its leaves. The "
            "green fades.",
            "What remains are the carotenoids, yellow and orange pigments that were in the leaf all along. Masked "
            "by the far more abundant chlorophyll, [5: no one could see them during the summer]. A birch that turns "
            "gold in October is showing colors it has carried since May. [6]",
            "Red is a different matter. The reds and purples come from anthocyanins, pigments that many trees make "
            "only in autumn. [7: It forms] from sugars trapped in the leaf after its veins begin to close. Sunny "
            "days produce more sugar, and cool nights keep it in the leaf, so a run of bright days and chilly "
            "nights yields the most [8: strenuous] reds.",
            "This is why no two autumns look alike. The yellows are dependable, since they are already present. "
            "The reds depend on the weather of a few weeks, [9: and a cloudy, warm September can leave the maples "
            "dull].",
        ],
        "questions": [
            (1, "concision", "concision", None,
             [NC, "them personally in person", "them", "them, which they do by driving"], 2,
             ["To see something is already to see it with one's own eyes and in person.",
              "'Personally' and 'in person' say the same thing.",
              "Correct. 'To see them' is complete.",
              "The sentence has already said that the visitors drive."],
             "'To see them' needs no help from 'in person'."),
            (2, "transitions", "transition", None,
             [NC, "Much of it, in fact,", "Much of it, likewise,", "Much of it, therefore,"], 1,
             ["A subtraction is not an example of an addition.",
              "Correct. 'In fact' corrects the impression given by the sentence before.",
              "'Likewise' would add something similar; this sentence says the opposite.",
              "Looking like an addition is not a reason for being a subtraction."],
             "The sentence before says what the display looks like; this one says what it really is."),
            (3, "sentence_boundaries", "semicolon", None,
             [NC, "stable, a leaf", "stable a leaf", "stable; and a leaf"], 0,
             ["Correct. A semicolon joins two complete, closely related sentences.",
              "A comma alone cannot join two complete sentences.",
              "With no punctuation, the two sentences run together.",
              "A semicolon already joins the two sentences; 'and' after it is an error."],
             "'Chlorophyll is not stable' and 'a leaf must keep producing it' are both complete sentences."),
            (4, "verb_tense", "tense", None,
             [NC, "had begun", "beginning", "begins"], 3,
             ["'Stops' is present, so its partner cannot be the past 'began'.",
              "'Had begun' is past; the sentence describes what happens every autumn.",
              "'Beginning' is not a full verb and does not match 'stops'.",
              "Correct. 'Stops ... and begins' are two matching present-tense verbs."],
             "The paragraph describes what happens every year, in the present tense: stops and begins."),
            (5, "modifiers", "dangling-modifier", None,
             [NC, "the summer kept anyone from seeing them", "it was impossible to see them during the summer",
              "they could not be seen during the summer"], 3,
             ["As written, the sentence says that 'no one' was masked by chlorophyll.",
              "This says that the summer was masked by chlorophyll.",
              "'It' follows the opening phrase, so nothing is said to be masked.",
              "Correct. The pigments were masked, so 'they' must follow the opening phrase."],
             "What was masked by chlorophyll? The pigments. They must come right after the opening phrase."),
            (6, "rhetorical_synthesis", "delete",
             "The writer is considering deleting the sentence just before the point marked [6] (\"A birch that turns "
             "gold in October is showing colors it has carried since May.\"). Should the sentence be kept or deleted?",
             ["Kept, because it explains why birches lose their leaves earlier than other trees.",
              "Kept, because it gives a concrete example of the point that the yellow pigments were present all along.",
              "Deleted, because it contradicts the claim that chlorophyll masks other pigments.",
              "Deleted, because birches are not mentioned anywhere else in the essay."], 1,
             ["The sentence says nothing about when birches lose their leaves.",
              "Correct. The birch turns the paragraph's general statement into something a reader can picture.",
              "It agrees with that claim: the gold was there, hidden, since May.",
              "An example need not be mentioned twice to be useful."],
             "The paragraph says the yellows were always there; the birch shows it."),
            (7, "pronoun_antecedent", "antecedent", None,
             [NC, "This forms", "They form", "Which form"], 2,
             ["'It' is singular, but it stands for 'anthocyanins', which is plural.",
              "'This' is singular and does not clearly stand for 'anthocyanins'.",
              "Correct. 'They' stands for the plural 'anthocyanins' and takes 'form'.",
              "'Which form from sugars ...' is not a complete sentence."],
             "A pronoun matches the noun it stands for: anthocyanins are 'they'."),
            (8, "concision", "precise", "Which word is the most precise choice for the portion marked [8]? (Choose NO CHANGE if it is "
             "best as written.)",
             [NC, "severe", "vivid", "strict"], 2,
             ["Exercise is strenuous; a color is not.",
              "Weather or a punishment is severe; the word suggests harshness, and the sentence means "
              "brightness.",
              "Correct. 'Vivid' is the word for a strong, bright color.",
              "Rules and teachers are strict."],
             "All four words can mean 'strong,' each of a different thing; only one is used of color."),
            (9, "rhetorical_synthesis", "conclusion",
             "Which choice best concludes the essay with a specific example of the point made in the first sentence "
             "of the paragraph? (Choose NO CHANGE if the portion marked [9] is best as written.)",
             [NC, "and many people prefer them to the yellows", "and scientists continue to study them",
              "which is true of many things in nature"], 0,
             ["Correct. A cloudy, warm September and dull maples show one way in which an autumn can differ from another.",
              "What people prefer does not show why autumns differ.",
              "That the reds are studied does not show why autumns differ.",
              "This is a vague remark, not a specific example."],
             "'No two autumns look alike' is best supported by naming a kind of autumn and what it does to the trees."),
            (10, "rhetorical_synthesis", "goal",
             "Suppose the writer's primary purpose had been to explain what causes the colors of autumn leaves. "
             "Would this essay accomplish that purpose?",
             ["Yes, because it lists the best places in New England to see the leaves.",
              "Yes, because it explains where the yellows, oranges, and reds come from and why the reds vary.",
              "No, because it discusses only why leaves are green.",
              "No, because it does not name every tree that changes color."], 1,
             ["No places to see the leaves are listed.",
              "Correct. The essay accounts for the fading green, the yellows that remain, and the reds that are newly made.",
              "The green is only the starting point; three paragraphs are about the other colors.",
              "Explaining the cause does not require a list of trees."],
             "Each of the middle paragraphs explains one part of the color: green fading, yellow revealed, red made."),
        ],
    },
    {
        "id": "repair", "genre": "argument", "title": "Fix It First", "difficulty": "medium",
        "paragraphs": [
            "Last winter my toaster stopped working. The fault was a single worn spring in the lever, a part that "
            "costs less than a dollar. I could not buy the spring [1: anywhere, the screws] that held the toaster "
            "together required a tool sold only to the manufacturer's own technicians. I bought a new toaster.",
            "[2: My experience is common.] Many products are now built so that they cannot easily be opened, and "
            "their makers often decline to sell parts or publish repair manuals. When something small fails, the "
            "whole machine [3: go] to the landfill.",
            "This habit is costly in three ways. It costs owners money, since a replacement is nearly always "
            "[4: more expensive and costs more than a part]. It wastes the metal, plastic, and [5: the using of "
            "energy] that went into the original. And it closes independent repair shops, [6: who] once kept whole "
            "neighborhoods' appliances running.",
            "Manufacturers reply that repairs by untrained people can be dangerous. That worry is reasonable for "
            "some products, such as those with high-voltage parts. [7] The concern does not explain, [8: however,] "
            "why a spring should be unavailable. Safety can be protected by clear manuals and warnings, as it is for "
            "cars, which owners have long been free to repair.",
            "Several states have begun to require companies to sell parts and share repair instructions. [9: These laws might be worth a look at some point.] A thing that can be mended should not have to be thrown away.",
        ],
        "questions": [
            (1, "sentence_boundaries", "comma-splice", None,
             [NC, "anywhere, and the screws", "anywhere the screws", "anywhere, the screws,"], 1,
             ["A comma alone cannot join two complete sentences.",
              "Correct. A comma with 'and' joins the two complete sentences.",
              "With no punctuation, the two sentences run together.",
              "A second comma does not mend the splice, and it cuts 'the screws' off from the words that describe them."],
             "'I could not buy the spring anywhere' and 'the screws ... required a tool' are both complete sentences."),
            (2, "rhetorical_synthesis", "introduction",
             "Which choice most effectively introduces the paragraph and links it to the story told in the first "
             "paragraph? (Choose NO CHANGE if the portion marked [2] is best as written.)",
             [NC, "Toasters were invented more than a century ago.", "I have always preferred toast to cereal.",
              "The new toaster works well."], 0,
             ["Correct. It moves from one person's toaster to the general problem that the paragraph describes.",
              "The history of toasters does not lead into a paragraph about products that cannot be repaired.",
              "What the writer likes to eat has nothing to do with repair.",
              "This stays with the story and does not lead to the general point."],
             "The paragraph generalizes from the toaster; its first sentence must make that step."),
            (3, "subject_verb_agreement", "agreement", None,
             [NC, "are going", "goes", "have gone"], 2,
             ["'Machine' is singular; 'go' is plural.",
              "'Are going' is plural; the subject 'machine' is singular.",
              "Correct. The singular subject 'machine' takes 'goes'.",
              "'Have gone' is plural; the subject 'machine' is singular."],
             "The subject is 'the whole machine', so the verb is singular: it goes."),
            (4, "concision", "concision", None,
             [NC, "more costly in price than a part", "expensive, costing more than a part",
              "more expensive than a part"], 3,
             ["'More expensive' and 'costs more' say the same thing.",
              "'Costly' is already about price.",
              "'Expensive' and 'costing more' say the same thing.",
              "Correct. The comparison is made once."],
             "'More expensive than a part' makes the comparison; nothing need be added."),
            (5, "parallel_structure", "parallelism", None,
             [NC, "energy", "it uses energy", "to use energy"], 1,
             ["The series is 'the metal, plastic, and ...'; 'the using of energy' does not match the two nouns.",
              "Correct. 'Metal, plastic, and energy' are three nouns.",
              "'It uses energy' is a clause, not a noun like the other two items.",
              "'To use energy' does not match the nouns 'metal' and 'plastic'."],
             "Items in a series take the same form: metal, plastic, energy."),
            (6, "pronouns", "relative-pronoun", None,
             [NC, "whom", "which", "they"], 2,
             ["'Who' refers to people; 'shops' are things.",
              "'Whom' refers to people and is an object form besides.",
              "Correct. 'Which' refers to the shops.",
              "'They' would begin a new sentence, and a comma cannot join it to the one before."],
             "'Which' is the relative pronoun for things: shops, which once kept appliances running."),
            (7, "rhetorical_synthesis", "add",
             "At the point marked [7], the writer is considering adding the following true sentence:\n\n"
             "A microwave oven, for instance, contains a transformer and a capacitor that produce a very high "
             "voltage.\n\nShould the writer make this addition?",
             ["Yes, because it gives a specific example of a product for which the manufacturers' concern is reasonable.",
              "Yes, because it proves that all repairs should be left to trained technicians.",
              "No, because it weakens the writer's argument so much that the essay fails.",
              "No, because the essay is about toasters and should not mention other appliances."], 0,
             ["Correct. The sentence before grants that the worry is reasonable for some products; this names one.",
              "One dangerous appliance does not prove that all repairs are dangerous, and the writer does not say so.",
              "Granting a fair point and then limiting it makes the argument more convincing, not less.",
              "The essay moves from the toaster to products in general in its second paragraph."],
             "A concession is stronger with an example, and the next sentence returns at once to the spring."),
            (8, "transitions", "transition", None,
             [NC, "therefore,", "for example,", "likewise,"], 0,
             ["Correct. The writer grants the concern and then turns against it: a contrast.",
              "The concern does not lead to the conclusion that it fails to explain the spring.",
              "The sentence is not an example of a dangerous product.",
              "The sentence does not add a similar point; it objects."],
             "'That worry is reasonable ... The concern does not explain, however': the writer concedes, then objects."),
            (9, "concision", "style", "Which choice states the writer's position most forcefully, in keeping with the direct style "
             "of the essay? (Choose NO CHANGE if the portion marked [9] is best as written.)",
             [NC,
              "There are things to be said on both sides of these laws.",
              "Such laws may, in certain respects, be thought not without merit.",
              "These laws deserve support."], 3,
             ["'Might be worth a look at some point' is a shrug, not a position.",
              "This takes no side, and the writer has been arguing for one side from the start.",
              "'May, in certain respects, be thought not without merit' hides the point in five hedges.",
              "Correct. Four words, no hedging, and a clear position."],
             "A forceful sentence has a plain subject, a strong verb and no escape routes."),
            (10, "rhetorical_synthesis", "goal",
             "Suppose the writer's primary purpose had been to argue that people should be able to repair the "
             "products they own. Would this essay accomplish that purpose?",
             ["Yes, because it explains step by step how to replace the spring in a toaster.",
              "Yes, because it describes what unrepairable products cost and answers the main objection to repair.",
              "No, because it admits that some repairs can be dangerous.",
              "No, because it is mainly a history of the toaster."], 1,
             ["The essay gives no instructions; the writer could not even open the toaster.",
              "Correct. It names three costs, answers the manufacturers' reply, and ends by supporting repair laws.",
              "Admitting a fair objection and limiting it is part of making the argument.",
              "The toaster is only the opening example."],
             "Story, general problem, three costs, objection answered, laws supported: the essay is an argument throughout."),
        ],
    },
    {
        "id": "quilts", "genre": "informative", "title": "Made to Be Used", "difficulty": "medium",
        "paragraphs": [
            "Gee's Bend is a small community in Alabama, enclosed on three sides by a large bend of the Alabama "
            "River. For years [1: it's only links] to the outside were a long road and a ferry, and from 1962 to "
            "2006 the ferry did not run. In that isolation, generations of women made quilts [2: that were different from "
            "and unlike any others in the country].",
            "The quilts were made to be used. Winters in unheated houses were cold, and families needed covers. "
            "[3: Because cloth was scarce. The quilters] cut up what they had: [4: worn work shirts, the legs of "
            "old trousers, flour sacks]. A faded patch of denim might sit beside a strip of bright cotton.",
            "What sets the quilts apart is their design. Traditional American quilts often repeat a small pattern "
            "with exact regularity. [5: Likewise, the quilters of Gee's Bend] preferred to improvise. They would "
            "begin with a familiar pattern and then bend it, widening one stripe, tilting another, and [6: they "
            "broke] the symmetry wherever the cloth or the eye suggested. Mothers taught daughters, and each maker "
            "was expected to find her own way of doing it.",
            "For decades art museums [7: mislaid] the quilts. Then, in 2002, an exhibition of "
            "dozens of them [8: open] at a museum in Houston and traveled to New York. Critics compared the bold, "
            "off-center compositions to modern abstract painting. Visitors who had come to see folk craft found "
            "themselves standing in front of art.",
            "The quilters themselves were less surprised. They had always known that a cover could be beautiful. "
            "[9: The quilts now hang on museum walls, but they were made to keep someone warm.]",
        ],
        "questions": [
            (1, "punctuation", "apostrophe", None,
             [NC, "its only links", "its' only links", "their only links"], 1,
             ["'It's' means 'it is'; the sentence needs the possessive.",
              "Correct. 'Its' is the possessive of 'it': the community's links.",
              "No English word is spelled with an apostrophe after 'its'.",
              "'Their' is plural, but it would stand for 'community', which is singular."],
             "'Its' shows possession; 'it's' is short for 'it is'."),
            (2, "concision", "concision", None,
             [NC, "unlike and different from any others in the country", "unlike any others in the country",
              "that, being unlike any others, were different in the country"], 2,
             ["'Different from' and 'unlike' say the same thing.",
              "'Unlike' and 'different from' say the same thing.",
              "Correct. 'Unlike any others' says it once.",
              "This says twice that the quilts were not like others, and awkwardly."],
             "'Unlike' already means 'different from'."),
            (3, "sentence_boundaries", "fragment", None,
             [NC, "Cloth was scarce, the quilters", "Because cloth was scarce; the quilters",
              "Because cloth was scarce, the quilters"], 3,
             ["'Because cloth was scarce' cannot stand alone as a sentence.",
              "A comma alone cannot join two complete sentences.",
              "A semicolon cannot follow a clause that begins with 'because' and is not a sentence.",
              "Correct. The 'because' clause is joined to its main clause with a comma."],
             "A clause that begins with 'because' needs a main clause to complete it."),
            (4, "rhetorical_synthesis", "evidence",
             "Which choice gives the most specific examples of the materials the quilters used? (Choose NO CHANGE if "
             "the portion marked [4] is best as written.)",
             [NC, "many different things from around the house", "materials of several kinds and colors",
              "whatever happened to be available at the time"], 0,
             ["Correct. It names three particular sources of cloth.",
              "'Many different things' names nothing in particular.",
              "'Several kinds and colors' names nothing in particular.",
              "This repeats 'what they had' without naming anything."],
             "Specific examples name the things: shirts, trouser legs, flour sacks."),
            (5, "transitions", "transition", None,
             [NC, "The quilters of Gee's Bend, by contrast,", "The quilters of Gee's Bend, for example,",
              "As a result, the quilters of Gee's Bend"], 1,
             ["'Likewise' would mean that these quilters also repeated a pattern exactly; they did the opposite.",
              "Correct. Improvising is set against exact repetition.",
              "The quilters are not an example of exact repetition.",
              "The tradition of exact repetition did not cause the quilters to improvise."],
             "Exact regularity in one sentence, improvisation in the next: the link is a contrast."),
            (6, "parallel_structure", "parallelism", None,
             [NC, "to break", "breaking", "had broken"], 2,
             ["The series is 'widening ... tilting ...'; 'they broke' does not match.",
              "'To break' does not match 'widening' and 'tilting'.",
              "Correct. 'Widening', 'tilting' and 'breaking' are three matching forms.",
              "'Had broken' does not match 'widening' and 'tilting'."],
             "Items in a series take the same form: widening, tilting, breaking."),
            (7, "concision", "precise", "Which word is the most precise choice for the portion marked [7]? (Choose NO CHANGE if it is "
             "best as written.)",
             [NC, "disowned", "foresaw", "overlooked"], 3,
             ["To mislay something is to put it down and forget where; the museums had never had the quilts.",
              "To disown something is to say that it is no longer one's own.",
              "To foresee something is to know of it before it happens.",
              "Correct. To overlook something is to fail to notice or value it, which is what changed in 2002."],
             "The next sentence begins 'Then, in 2002'; the missing word has to name what the museums had "
             "been doing until then."),
            (8, "verb_tense", "tense", None,
             [NC, "opened", "have opened", "were opening"], 1,
             ["'Open' is present and plural; the subject 'exhibition' is singular and the event is past.",
              "Correct. 'Opened' matches 'traveled' and the date 2002.",
              "'Have opened' is plural and reaches to the present; the exhibition opened in 2002.",
              "'Were opening' is plural and does not match 'traveled'."],
             "'In 2002 an exhibition opened ... and traveled': two past-tense verbs for one past event."),
            (9, "rhetorical_synthesis", "conclusion",
             "Which choice best concludes the essay by connecting the quilts' place in museums with the purpose for "
             "which they were first made? (Choose NO CHANGE if the portion marked [9] is best as written.)",
             [NC, "Museums in several other cities later asked to borrow the quilts.",
              "Quilting remains a popular hobby throughout the United States.",
              "Abstract painting developed in the first half of the twentieth century."], 0,
             ["Correct. It names both the museum wall and the original purpose, keeping someone warm.",
              "This mentions museums but not what the quilts were made for.",
              "This is about quilting in general, not about these quilts or their purpose.",
              "This is about painting, not about the quilts."],
             "The essay began with quilts 'made to be used'; the ending returns to that beside the museum wall."),
            (10, "rhetorical_synthesis", "goal",
             "Suppose the writer's primary purpose had been to give step-by-step instructions for making a quilt. "
             "Would this essay accomplish that purpose?",
             ["Yes, because it names the materials that the quilters used.",
              "Yes, because it explains how a traditional pattern is repeated.",
              "No, because it describes the history and design of one community's quilts, not a method a reader could follow.",
              "No, because it argues that quilts do not belong in museums."], 2,
             ["Naming materials is not the same as giving instructions.",
              "The essay mentions repeated patterns only to contrast them with improvisation.",
              "Correct. The essay tells where the quilts came from, how they look, and how they came to be seen as art.",
              "The essay reports the museum exhibition with approval."],
             "Nothing in the essay tells a reader how to cut, piece or stitch."),
        ],
    },
    {
        "id": "choir", "genre": "narrative", "title": "The Notes Beneath the Tune", "difficulty": "medium",
        "paragraphs": [
            "I joined the community choir because my friend Dalia needed a ride to rehearsals. I had not sung in "
            "front of anyone since elementary school, and I [1: plan] to stand in the last row and move my lips.",
            "The [2: director, Ms. Abara, had] other plans. At the first rehearsal she placed me between two strong "
            "altos and told me to listen to [3: they] more than to myself. For a month I did little else. I learned "
            "that the altos rarely sang the tune; they sang the notes beneath it, the ones that made the tune sound "
            "full. [4]",
            "Slowly I began to hear my own voice inside the sound. It was not a remarkable voice. [5: Therefore,] "
            "when I sang the right note at the right moment, the chord around me changed, the way a room changes "
            "when a lamp is switched on. No one in the audience would ever pick out that [6: note, singling it out "
            "from the others]. Everyone would notice if it were missing.",
            "[7: Cranked up to the ceiling, we sang our spring concert in the high school gym under basketball "
            "hoops.] I was nervous until the first chord. Then there was too much to listen to: the sopranos entering above us, the basses arriving below, [8: and Ms. Abara was conducting].",
            "Dalia has since moved away, and I drive to rehearsals alone. I still stand near the back. But I no "
            "longer move my lips and hope; [9: I sing the notes beneath the tune, and I listen].",
        ],
        "questions": [
            (1, "verb_tense", "tense", None,
             [NC, "will plan", "am planning", "planned"], 3,
             ["The account is in the past; 'plan' is present.",
              "'Will plan' is future; the events are past.",
              "'Am planning' is present; the events are past.",
              "Correct. 'Planned' keeps the past tense of 'joined' and 'had not sung'."],
             "The story is told in the past: I joined, I planned."),
            (2, "punctuation", "comma", None,
             [NC, "director Ms. Abara, had", "director, Ms. Abara had", "director Ms. Abara; had"], 0,
             ["Correct. The name renames 'the director' and is set off by a pair of commas.",
              "A name that renames the noun before it needs a comma on each side, not only after.",
              "A name that renames the noun before it needs a comma on each side, not only before.",
              "A semicolon cannot separate a subject from its verb."],
             "A name added after 'the director' is set off by two commas."),
            (3, "pronouns", "pronoun-case", None,
             [NC, "them", "their", "those ones"], 1,
             ["'They' is a subject form; after 'listen to' an object form is needed.",
              "Correct. 'Listen to them': the object form.",
              "'Their' shows possession and cannot follow 'listen to' by itself.",
              "'Those ones' is not standard English."],
             "After a preposition such as 'to', use the object form: them."),
            (4, "rhetorical_synthesis", "add",
             "At the point marked [4], the writer is considering adding the following true sentence:\n\n"
             "In printed music, the alto part is usually written on the same staff as the soprano part.\n\n"
             "Should the writer make this addition?",
             ["Yes, because it explains why the altos rarely sang the tune.",
              "Yes, because it shows that the narrator had learned to read music.",
              "No, because a detail about printed music interrupts the account of what the narrator learned by listening.",
              "No, because the essay has already described how the alto part is written."], 2,
             ["Where a part is printed does not explain what the altos sing.",
              "The sentence is a general fact; it shows nothing about what the narrator could read.",
              "Correct. The paragraph is about learning by ear, and the next paragraph continues it.",
              "The essay says nothing else about printed music."],
             "The paragraph ends on what the narrator heard; a fact about notation would lead away from it."),
            (5, "transitions", "transition", None,
             [NC, "For instance,", "In other words,", "Still,"], 3,
             ["An unremarkable voice is not the reason the chord changed.",
              "The changing chord is not an example of an unremarkable voice.",
              "The sentence does not restate the one before; it turns against it.",
              "Correct. The voice was nothing special, and yet it made a difference."],
             "'Not a remarkable voice' and 'the chord around me changed' pull in opposite directions."),
            (6, "concision", "concision", None,
             [NC, "note", "note from among the rest individually", "note, hearing it apart"], 1,
             ["To 'pick out' a note is already to single it out from the others.",
              "Correct. 'Pick out that note' is complete.",
              "'From among the rest' and 'individually' repeat 'pick out'.",
              "'Hearing it apart' repeats 'pick out'."],
             "'Pick out' already means 'single out'."),
            (7, "modifiers", "misplaced-modifier", None,
             [NC, "Under basketball hoops, we sang our spring concert, cranked up to the ceiling, in the high school gym.",
              "We sang our spring concert in the high school gym, under basketball hoops that had been cranked up to the ceiling.",
              "Cranked up to the ceiling in the high school gym, our spring concert was sung under basketball hoops."], 2,
             ["As written, the sentence says that the singers were cranked up to the ceiling.",
              "Here the concert, or the singers, seems to be cranked up to the ceiling.",
              "Correct. The words about being cranked up now sit beside 'hoops', the thing they describe.",
              "This says that the concert was cranked up to the ceiling."],
             "A describing phrase belongs next to what it describes: the hoops were cranked up."),
            (8, "concision", "style", "Which choice continues the pattern of the sentence and makes the director's gestures seem "
             "alive? (Choose NO CHANGE if the portion marked [8] is best as written.)",
             [NC,
              "Ms. Abara's hands asking for less, then more",
              "and the conducting that Ms. Abara was doing",
              "Ms. Abara, who as the director was directing us"], 1,
             ["'Ms. Abara was conducting' breaks the pattern of 'the sopranos entering ... the basses "
              "arriving' and only names what she did.",
              "Correct. It matches 'the sopranos entering' and 'the basses arriving,' and it gives her "
              "hands something to say.",
              "It has the form of a list item, but nothing in it moves.",
              "This says twice that she was the director and shows no gesture."],
             "The list runs 'the sopranos entering, the basses arriving'; the third item should have the "
             "same shape and the same life."),
            (9, "rhetorical_synthesis", "conclusion",
             "Which choice best concludes the essay by echoing what the narrator learned from the altos? (Choose NO "
             "CHANGE if the portion marked [9] is best as written.)",
             [NC, "I have memorized most of the words", "the choir has grown to forty members",
              "Ms. Abara still directs every rehearsal"], 0,
             ["Correct. 'The notes beneath the tune' and 'I listen' are the two things the altos taught.",
              "Memorizing words is not something the narrator learned from the altos.",
              "The size of the choir has nothing to do with what the narrator learned.",
              "This is about the director, not about what the narrator learned."],
             "The second paragraph taught two things, the notes beneath the tune and listening; the ending names both."),
            (10, "rhetorical_synthesis", "goal",
             "Suppose the writer's primary purpose had been to describe how taking a supporting part can be "
             "satisfying. Would this essay accomplish that purpose?",
             ["Yes, because the narrator comes to value singing notes that no listener would pick out but everyone would miss.",
              "Yes, because the narrator becomes the choir's best-known soloist.",
              "No, because the narrator leaves the choir after the spring concert.",
              "No, because the essay is mostly about Dalia's move to another town."], 0,
             ["Correct. The narrator finds meaning in the notes beneath the tune and keeps singing them.",
              "The narrator never sings a solo and still stands near the back.",
              "The narrator still drives to rehearsals.",
              "Dalia's move takes up half a sentence."],
             "The third paragraph is the center: a note no one hears alone, and everyone would miss."),
        ],
    },
    {
        "id": "fresnel", "genre": "informative", "title": "Rings of Glass", "difficulty": "medium",
        "paragraphs": [
            "Before the 1820s, a lighthouse was a weak thing. Its light came from oil lamps backed by metal "
            "mirrors, and much of that light was lost. On a hazy night a ship "
            "might not see the beam until [1: they were] nearly on the rocks.",
            "The obvious remedy was a lens that would gather the [2: lamps light] and send it out in a single "
            "beam. [3: But] a solid glass lens large enough for a lighthouse would have been extremely thick. It "
            "would have been enormously heavy, expensive to cast, and [4: its density meant that it absorbed] much "
            "of the light it was meant to deliver.",
            "A French physicist named Augustin-Jean Fresnel saw that most of that glass was [5: unnecessary and not "
            "needed]. A lens bends light at its surface, not in its interior. [6] Fresnel kept the curved surface "
            "and removed the glass behind it, dividing the lens into a series of concentric rings. Each ring was a "
            "prism angled to bend the light in the same direction.",
            "The first Fresnel lens was installed in 1823 at the Cordouan lighthouse, on the west coast of France. "
            "[7: You would not believe how far off sailors could spot that thing.] Within a few "
            "decades, lenses of this design stood in lighthouses around the world.",
            "Most lighthouses are automated now, and many of the great glass lenses [8: sits] in museums. The idea "
            "has outlived them. The ridged plastic over a car's tail light and the flat magnifying sheet sold for "
            "reading small print are both Fresnel lenses, [9: bending light with rings instead of bulk].",
        ],
        "questions": [
            (1, "pronoun_antecedent", "antecedent", None,
             [NC, "it was", "it were", "those were"], 1,
             ["'They' is plural, but it stands for 'a ship', which is singular.",
              "Correct. 'It' stands for the ship and takes 'was'.",
              "'It' is right, but it takes 'was', not 'were'.",
              "'Those' is plural and has nothing to stand for."],
             "A pronoun matches the noun it stands for: a ship is 'it'."),
            (2, "punctuation", "apostrophe", None,
             [NC, "lamps' light,", "lamps' light", "lamp's light,"], 2,
             ["Without an apostrophe 'lamps' is only a plural, not a possessive.",
              "The comma would separate 'gather the light' from 'and send it out', two verbs with one subject.",
              "Correct. The light belongs to the oil lamps, so the plural possessive is needed, and no comma follows.",
              "The passage speaks of oil lamps, more than one, and no comma belongs between the verbs 'gather' and 'send'."],
             "A plural noun ending in s takes only an apostrophe, and two verbs with one subject are not split by a comma."),
            (3, "transitions", "transition", None,
             [NC, "For example,", "Similarly,", "Therefore,"], 0,
             ["Correct. The sentence raises an obstacle to the 'obvious remedy': a contrast.",
              "A lens too thick to use is not an example of the remedy working.",
              "The sentence does not add a similar point; it raises a difficulty.",
              "The remedy being obvious is not a reason for the lens to be too thick."],
             "An obvious remedy, and then what stood in its way: 'But' marks the turn."),
            (4, "parallel_structure", "parallelism", None,
             [NC, "absorbing densely", "it was so dense as to absorb", "so dense that it absorbed"], 3,
             ["The series is 'heavy, expensive to cast, and ...'; a clause with its own subject does not match.",
              "'Absorbing densely' does not match the adjectives 'heavy' and 'expensive', and it changes the meaning.",
              "'It was' begins a new clause instead of continuing the series of adjectives.",
              "Correct. 'Heavy', 'expensive' and 'dense' are three adjectives after 'would have been'."],
             "Items in a series take the same form: heavy, expensive, dense."),
            (5, "concision", "concision", None,
             [NC, "unnecessary", "not necessary or needed", "unnecessary, being more than was required"], 1,
             ["'Unnecessary' and 'not needed' say the same thing.",
              "Correct. One word says it.",
              "'Not necessary' and 'not needed' say the same thing.",
              "'More than was required' repeats 'unnecessary'."],
             "'Unnecessary' already means 'not needed'."),
            (6, "rhetorical_synthesis", "delete",
             "The writer is considering deleting the sentence just before the point marked [6] (\"A lens bends light "
             "at its surface, not in its interior.\"). Should the sentence be kept or deleted?",
             ["Kept, because it describes how the oil lamps of early lighthouses were arranged.",
              "Kept, because it states the principle that allowed Fresnel to remove most of the glass.",
              "Deleted, because it repeats the description of the solid lens in the paragraph before.",
              "Deleted, because it has nothing to do with lighthouses."], 1,
             ["The sentence is about lenses, not lamps.",
              "Correct. If the bending happens at the surface, the glass behind the surface can go; the next sentence depends on it.",
              "The paragraph before describes the lens's size and weight, not how a lens bends light.",
              "It explains the lens that made lighthouses stronger."],
             "Without this sentence the reader cannot tell why the glass was unnecessary."),
            (7, "concision", "tone", "Which choice for the portion marked [7] best keeps the clear, serious tone of the essay? "
             "(Choose NO CHANGE if it is best as written.)",
             [NC,
              "Its beam was perceptible to mariners at distances in excess of twenty miles.",
              "Sailors were blown away, because it was, like, twenty miles off.",
              "Sailors could see its beam from more than twenty miles away."], 3,
             ["'You would not believe' and 'that thing' belong in a chat between friends.",
              "'Perceptible to mariners at distances in excess of' is needlessly formal; the essay prefers "
              "plain words.",
              "'Blown away' and 'like' are slang.",
              "Correct. It gives the fact in the plain words that the rest of the essay uses."],
             "The essay is serious but simple: 'a lighthouse was a weak thing.' Avoid both slang and stiff "
             "language."),
            (8, "subject_verb_agreement", "agreement", None,
             [NC, "is sitting", "sit", "has sat"], 2,
             ["The subject is 'many', which is plural; 'sits' is singular.",
              "'Is sitting' is singular; the subject 'many' is plural.",
              "Correct. 'Many of the lenses sit': a plural verb for a plural subject.",
              "'Has sat' is singular; the subject 'many' is plural."],
             "'Many of the lenses' is plural, so the verb is 'sit'."),
            (9, "rhetorical_synthesis", "conclusion",
             "Which choice best concludes the essay by restating the principle behind Fresnel's design? (Choose NO "
             "CHANGE if the portion marked [9] is best as written.)",
             [NC, "which are manufactured in great numbers", "though few people know the inventor's name",
              "and both are quite inexpensive"], 0,
             ["Correct. Rings in place of a thick mass of glass is the idea the third paragraph explained.",
              "How many are made is not the principle of the design.",
              "Whether people know Fresnel's name is not the principle of the design.",
              "What the lenses cost is not the principle of the design."],
             "The design's principle is that rings at the surface do the work of a solid lens."),
            (10, "rhetorical_synthesis", "goal",
             "Suppose the writer's primary purpose had been to explain how one invention solved a practical problem. "
             "Would this essay accomplish that purpose?",
             ["Yes, because it presents the weakness of early lighthouses and shows how Fresnel's lens overcame it.",
              "Yes, because it argues that lighthouses should never have been automated.",
              "No, because it never says what was wrong with early lighthouses.",
              "No, because it is mainly an account of Fresnel's childhood."], 0,
             ["Correct. Problem in the first two paragraphs, invention in the third, result in the fourth.",
              "The essay mentions automation in passing and makes no argument about it.",
              "The first paragraph says that their light was weak and that much of it was lost.",
              "Nothing is said of Fresnel's childhood."],
             "The essay is built as problem, obstacle, idea, result."),
        ],
    },
    *ESSAYS2,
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


# One more lesson screen per skill, naming the forms that essay questions take (ACT only).
SCREENS = {
    "rhetorical_synthesis": {
        "title": "Questions about the whole essay",
        "body": ("On the ACT, English questions sit beside an essay. Some ask what to do with a sentence: add it, "
                 "delete it, move it, or start a new paragraph there. Decide first what the paragraph is doing. A "
                 "sentence belongs if it serves that job, and a new paragraph starts where the subject changes. 'Would "
                 "primarily lose' asks what that one sentence gives the reader. In an argument, the best support is "
                 "about exactly what the claim says, and a good answer to an objection meets it where it stands. In a "
                 "'Yes or No' question two choices say Yes and two say No; the right one gives a true reason."),
        "key_points": ["Ask what the paragraph is doing before you judge a sentence.",
                       "Yes or No is half the answer; the reason must fit the essay.",
                       "A linking sentence looks back and ahead.",
                       "The writer's goal is what the essay mostly does."],
    },
    "transitions": {
        "title": "Transitions inside an essay",
        "body": ("In an essay, a transition links a sentence to the one before it. Read both sentences without "
                 "the transition and name the link yourself: a contrast, a result, an example, or one more of "
                 "the same. Then choose the word for that link. NO CHANGE is an answer like any other: neither "
                 "avoid it nor favor it."),
        "key_points": ["Name the link before you read the choices.",
                       "Contrast, result, example, addition: one of these four covers most cases.",
                       "NO CHANGE is sometimes right."],
    },
    "concision": {
        "title": "Exact words, steady tone",
        "body": ("Beside an essay, the ACT also asks for the most precise word and for the choice that keeps the "
                 "essay's tone. For a precise word, ask what each choice is usually said of: people reject a theory, "
                 "but they disobey a rule. For tone, read two sentences of the essay to yourself and then each choice; "
                 "the right one sounds like the same person, neither stiffer nor chattier. When a question asks for an "
                 "effect, such as an image or a comparison, choose the one that has it, not the one that only "
                 "describes it."),
        "key_points": ["Precise: the word that fits this noun or verb, not one that is only close.",
                       "Tone: too formal is as wrong as slang.",
                       "Effect: look for the choice that shows, not the one that tells."],
    },
}
