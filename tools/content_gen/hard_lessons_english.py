"""Hard-tier teaching screens for AP English Language and AP English Literature: how to test two close
options against the text. The Language excerpts and the scenes for the literary terms are written for these
lessons. The Literature quotations are lines of texts already in the course; the test checks each against
its text (QUOTED names the text)."""
from __future__ import annotations

from .hard_lessons import screen

LANG = {
    "lang_appeals": [
        screen(
            "Exigence, context, purpose: three times",
            "These three are close because all of them surround the text. Put them in time. Context is what was already "
            "there. Exigence is the thing that just happened and made someone speak. Purpose is what the speaker wants "
            "to happen next.",
            ["Context: the long background. Exigence: the trigger. Purpose: the result wanted.",
             "Counterargument: the other side's point. Concession: “that is partly right.” Refutation: “here is why not.”",
             "Ethos: trust me. Logos: follow the reasons. Pathos: feel this.",
             "Qualifier: “most,” “often,” “in small towns.” It limits a claim so that it can be defended."]),
        screen(
            "Worked example: the flooded gym",
            "Written for this lesson: “Our gym is forty years old, and on Monday a pipe burst and flooded it. I grant that "
            "money is tight this year. But a patch costs $9,000 every winter, and a new pipe costs $30,000 once. Vote yes "
            "on Tuesday.” Label the exigence, the purpose and the move in the second sentence.",
            ["Two events are mentioned: the gym's age and Monday's flood.",
             "“I grant” is followed by “But.” Watch what each word does."],
            "1. What made the writer speak now? The burst pipe on Monday. That is the exigence.\n"
            "2. Reject the gym's age as the exigence. It has been old for years. That is context.\n"
            "3. What should happen next? People should vote yes. That is the purpose.\n"
            "4. “I grant that money is tight” admits an opposing point. That is a concession.\n"
            "5. Reject “refutation” for it. The refutation comes after “But,” with the costs: four winters of "
            "patches come to $36,000. That is logos.\n"
            "6. Answer: Monday's flood, a yes vote, a concession."),
    ],
    "lang_situation": [
        screen(
            "Two good options? Ask who is listening",
            "When two choices both describe the passage, one usually forgets the audience. Ask what these particular "
            "listeners already believe, and what the writer needs them to do. A detail that seems like a digression is "
            "often there for them.",
            ["Purpose is a verb aimed at the audience: to reassure, to warn, to win over.",
             "Topic is not purpose. “To describe nurses” is a topic with “to” in front.",
             "Praise near the start often prepares listeners for something hard to hear.",
             "Test an option on the last sentence. Purpose tends to show there."]),
        screen(
            "Worked example: thirty years of coffee",
            "Written for this lesson, a union steward to coworkers: “I have drunk this machine's coffee for thirty years, so "
            "do not tell me that I am soft on management. I read their offer twice. It is not a gift. It is the best we will "
            "get by standing outside in January.” What is the coffee line for?",
            ["What might the listeners suspect about a steward who praises an offer?",
             "Both close options mention experience. Only one says what it buys him."],
            "1. Audience: workers who may think that he has gone over to management.\n"
            "2. Purpose: to win their vote for an offer they do not love.\n"
            "3. Option one: “to show how long he has worked there.” True, but it only repeats the detail.\n"
            "4. Option two: “to answer the suspicion that he has taken the company's side.” It gives the detail a job "
            "with this audience.\n"
            "5. Check the words: “do not tell me that I am soft on management.” He names the suspicion himself.\n"
            "6. Answer: option two."),
    ],
    "lang_audience": [
        screen(
            "Which one moves this reader?",
            "Two openings or two endings can both be well written. The purpose decides between them. Name the reader, the "
            "one thing that this reader doubts, and what the writer wants done. Then ask of each choice: after this "
            "sentence, is that reader any closer to doing it?",
            ["Opening: gives this reader a reason to go on, and points toward the claim.",
             "Ending: an echo of the opening works when the draft has changed what that opening means.",
             "Read the goal in the question: to reassure, to win over, to call for action. Each needs a different ending.",
             "A choice can be true, kind or clever and still do nothing for the purpose."]),
        screen(
            "Worked example: the pool in September",
            "Written for this lesson. A student asks the manager of the town pool to stay open in September. Lifeguards are hard to find then. The draft opens: “The pool closed on the hottest day of the year.” Which ending "
            "is better? (a) “The sun does not own a calendar.” (b) “Open on Saturdays, when the guards are out of school.”",
            ["One reader decides this, and that reader has one worry.",
             "Both endings fit the subject. Only one of them could be acted on."],
            "1. Reader: the manager. Worry: lifeguards. Purpose: more days open.\n"
            "2. (a) tempts. It is neat, and it returns to the heat of the opening.\n"
            "3. What could the manager do after reading it? Smile, and lock the gate. The worry remains.\n"
            "4. (b) asks for something definite, and it answers the worry: on Saturdays the guards are free.\n"
            "5. Reject “Anyone who cares about children would stay open.” It accuses the one person who can say yes.\n"
            "6. Answer: (b). An echo of the opening is good only if it also does the draft's work."),
    ],
    "lang_claims": [
        screen(
            "Match the size of the claim",
            "Wrong answers about claims are often the right idea in the wrong size. Before you read the choices, note how far "
            "the writer goes: who is covered, how often, how surely. Then throw out any choice that says more than that, or "
            "much less.",
            ["Mark limiting words in the passage: some, usually, in this town, may.",
             "“Never,” “only” and “all” in a choice must be matched in the passage.",
             "The most vivid sentence is often evidence, not the claim.",
             "To find what evidence supports, cross it out and ask which claim just got weaker."]),
        screen(
            "Worked example: the night bus",
            "Written for this lesson: “The night bus loses money. So does the fire engine. Last winter 212 people rode it home "
            "from the hospital's late shift, and most of them have no car. A city can be thrifty and still keep one route that "
            "does not pay.” What is the writer's claim?",
            ["Which sentence do the others support?",
             "How many routes is the writer defending?"],
            "1. Sort the sentences. The riders are evidence. The fire engine is a comparison. The last one is the "
            "conclusion.\n"
            "2. Size it: one route that loses money may be worth keeping.\n"
            "3. Reject “cities should not worry about cost.” Too big. The writer says that a city can be thrifty.\n"
            "4. Reject “hospital workers often lack cars.” That is a fact used as support.\n"
            "5. Reject “fire engines are a waste.” The comparison says the opposite.\n"
            "6. Answer: some services deserve public money even at a loss."),
    ],
    "lang_evidence": [
        screen(
            "Which part of the claim needs proof?",
            "In a drafting question every choice may be true and on topic. Split the claim into its parts and ask which part a "
            "doubtful reader would question. The best addition proves that part. A sentence that proves something the reader "
            "already accepts does no work.",
            ["Underline the key word of the claim: cheaper, safer, more often.",
             "Evidence must measure that word, not something near it.",
             "A comparison (before and after, here and there) proves change. One number alone does not.",
             "A thesis must cover the whole draft, not only its best paragraph."]),
        screen(
            "Worked example: did the lights help?",
            "Draft sentence, written for this lesson: “New lights have made the river path safer at night.” Add one: (a) “The "
            "lights cost less than the city expected.” (b) “Last month 900 people used the path after dark.” (c) “In the year "
            "before the lights there were 14 night injuries. In the year after, there were 5.”",
            ["Key word: safer. What would measure it?",
             "“Made” claims a change, so look for a before and an after."],
            "1. The claim has two parts: a change, and in safety.\n"
            "2. (a) is about cost. Wrong subject.\n"
            "3. (b) tempts, because people do use a path that feels safe. But it measures use, not safety, and gives no "
            "earlier number.\n"
            "4. (c) measures injuries, and it compares before with after. Down by 14 − 5 = 9.\n"
            "5. A careful writer still limits the claim. One year on each side does not prove that the lights were the only "
            "cause.\n"
            "6. Answer: (c)."),
    ],
    "lang_fallacies": [
        screen(
            "Name the broken link",
            "A fallacy is a bad step from evidence to conclusion, so find the step before you hunt for a name. Several names "
            "live close together. Ask what went wrong: too few cases, a time order taken for a cause, a choice cut down to two, "
            "or a reply that never touched the point.",
            ["Too few cases: hasty generalization. “After” taken for “because”: false cause.",
             "Only two choices: false dilemma. One step leads to ruin: slippery slope.",
             "Attacks the person: ad hominem. Attacks a twisted version of the view: straw man.",
             "Changes the subject: red herring. Proves itself by repeating itself: circular reasoning."]),
        screen(
            "Worked example: two replies about homework",
            "Written for this lesson. Ms. Ortiz proposes no homework on Fridays. Mr. Hale: “So Ms. Ortiz wants children to stop "
            "learning at home.” Mr. Dunn: “Ms. Ortiz has never liked hard work herself.” Name the fallacy in each reply.",
            ["Go back to what she proposed: one night a week.",
             "Both replies avoid her idea, in different ways."],
            "1. Her real position: no homework on one day.\n"
            "2. Mr. Hale answers a different position, no learning at home at all. It is weaker and easier to hit. That is a "
            "straw man.\n"
            "3. Reject “slippery slope” for Mr. Hale. He does not say that one step will lead to others. He misreports the "
            "step.\n"
            "4. Mr. Dunn says nothing about the idea. He attacks her character. That is ad hominem.\n"
            "5. Reject “red herring” for Mr. Dunn. When the new subject is the person, the exact name is ad hominem.\n"
            "6. Answer: straw man, then ad hominem."),
    ],
    "lang_reasoning": [
        screen(
            "Say what the sentence does, not what it says",
            "Questions on reasoning offer two choices that both sound right: one repeats the content, one names the job. Write a "
            "two-word job beside each part before you look: grants point, gives case, draws rule, turns back. Then match the "
            "choice to your note.",
            ["“But,” “yet” and “still” mark a turn. What stands before may be a concession.",
             "“So” and “then” mark a conclusion. What stands before is its support.",
             "Ask what would break if the sentence were cut. That is its function.",
             "An unstated assumption is the step that you must supply to make the reasoning work."]),
        screen(
            "Worked example: the borrowed ladder",
            "Written for this lesson: “My neighbor returns every tool he borrows. He returned the ladder in a day. He even "
            "returned a pencil. So when he says that the town will pay back the park fund, I believe that he means it. But the town is not my neighbor.” What does the last sentence do?",
            ["Trace the steps: cases, then “so,” then a turn.",
             "Whose honesty has been proved?"],
            "1. The first three sentences give cases of his honesty. “So” draws a conclusion, but only about him.\n"
            "2. The last sentence will not carry that trust over to the town.\n"
            "3. “It introduces a new topic.” No. The town came up one sentence before.\n"
            "4. “It calls the neighbor dishonest.” No. The writer believes him.\n"
            "5. “It shows the limit of the evidence.” Yes. Proof about one person is not proof about a town.\n"
            "6. Answer: the third. It blocks a step that the reader was about to take."),
    ],
    "lang_organization": [
        screen(
            "Every sentence has two hooks",
            "A sentence belongs where it can hook backward and forward. Look for the backward hook first: words such as “this,” "
            "“such,” “another” and “that cost” need something already named. Then check that the next sentence still makes sense "
            "after it.",
            ["A pronoun with nothing to point to means the wrong place.",
             "Name the relation before you choose the transition: contrast, result, example, addition.",
             "“However” needs a real opposition. A new topic is not a contrast.",
             "Delete a sentence only if no other sentence leans on it."]),
        screen(
            "Worked example: where does it go?",
            "Written for this lesson: “(1) The library lends seeds. (2) In April people take packets of beans and squash. (3) In "
            "October they bring back seed from their own plants. (4) The drawer is fuller now than when we began.” Where should "
            "this go: “That return is the whole idea”?",
            ["The backward hook is “That return.” Which sentence mentions a return?",
             "Then check what follows."],
            "1. “That return” needs a return already described.\n"
            "2. After (1)? Nothing has been returned yet. No.\n"
            "3. After (2)? People have only taken seeds. This tempts, since lending makes us expect a return.\n"
            "4. After (3)? “They bring back seed” is the return. The hook holds.\n"
            "5. Check forward. (4) gives the result, a fuller drawer, and follows naturally.\n"
            "6. After (4)? “That return” would then have to reach back past the drawer. Weaker.\n"
            "7. Answer: between (3) and (4)."),
    ],
    "lang_devices": [
        screen(
            "Same shape, same word or opposite sense?",
            "Several devices can live in one sentence, and the question wants the one that the example shows best. Check three "
            "things in order: is a word repeated, is a structure repeated, and are the ideas opposed? Then ask whether the writer "
            "means the words as they stand.",
            ["Same opening words again and again: anaphora. Same grammar, any words: parallelism.",
             "Balanced and opposite: antithesis. Two things set side by side, no balance needed: juxtaposition.",
             "Says less than the truth: understatement. Says the opposite: verbal irony. Says too much: hyperbole.",
             "Main clause held back to the end: periodic sentence."]),
        screen(
            "Worked example: three lines on a storm",
            "Written for this lesson. (a) “It took the roof, it took the porch, it took the pear tree.” (b) “The storm that "
            "broke our house mended our street.” (c) “After the roof went, my uncle allowed that it was a little breezy.” Name "
            "the best term for each.",
            ["For (a), is it only the grammar that repeats, or the words too?",
             "For (c), does he say the opposite of the truth, or just less than the truth?"],
            "1. (a) repeats the same opening words, “it took.” That is anaphora. Its clauses are parallel too, but anaphora is "
            "the exact name when the first words repeat.\n"
            "2. (b) sets broke against mended and house against street in a balanced frame: antithesis.\n"
            "3. Reject “juxtaposition” for (b) as too loose. The balance is what makes it antithesis.\n"
            "4. (c) calls a violent wind “a little breezy.” There was wind, so he says too little, not the opposite. That is "
            "understatement.\n"
            "5. Answer: anaphora, antithesis, understatement."),
    ],
    "lang_style": [
        screen(
            "Two tone words, one passage",
            "On hard tone questions two choices lie on the same side, such as amused and scornful. The question is then one of "
            "strength. Find the harshest word and the kindest word in the passage. The right tone has to allow both of them.",
            ["Judge tone from word choice, not from your own view of the topic.",
             "Two-word choices fail if either word fails: “bitter but hopeful” needs both.",
             "A short sentence after long ones carries weight. Ask what it is made to carry.",
             "If a choice describes only one line, it is too small for the passage."]),
        screen(
            "Worked example: the mayor's fountain",
            "Written for this lesson: “The mayor has given us a fountain. It has four dolphins, which is four more than the river "
            "has. On Sundays he comes and looks at it with real love, and I have not the heart to ask him about the water bill.” "
            "Is the tone scornful or gently mocking?",
            ["Harsh evidence: a joke about dolphins, a hint about cost.",
             "Kind evidence: look at the last sentence."],
            "1. Both choices agree that the writer is laughing at the mayor. The issue is how hard.\n"
            "2. Harshest words: “four more than the river has,” “the water bill.” These tease.\n"
            "3. Kindest words: “real love,” “I have not the heart.” The writer spares him.\n"
            "4. Test “scornful.” Scorn has no such mercy. The last sentence breaks it.\n"
            "5. Test “gently mocking.” It allows the jokes and the kindness.\n"
            "6. Reject “admiring” as well. The bill is still there, unpaid and noticed.\n"
            "7. Answer: gently mocking."),
    ],
    "lang_revision": [
        screen(
            "All correct? Then ask what is stressed",
            "In hard revision questions every choice may be good grammar. The stem names a goal: emphasis, concision, a link, a "
            "limited claim. The end of a sentence is its strongest place, and the main clause outranks a subordinate one. Put the "
            "idea that matters there.",
            ["Read the goal in the stem twice. Reject choices that do a different good thing.",
             "Shorter wins only if nothing needed is lost.",
             "“Although” and “because” push an idea into second place. Choose which idea to push.",
             "Combine sentences by their relation, not by adding “and.”"]),
        screen(
            "Worked example: put the doctor last",
            "Written for this lesson: “The clinic saw 60 patients. It has one doctor.” Goal: combine the sentences to stress how "
            "little help the doctor had. (a) “The clinic, which has one doctor, saw 60 patients.” (b) “The clinic saw 60 patients "
            "with one doctor.” (c) “The clinic saw 60 patients, and it had one doctor to see them.”",
            ["Which idea should end the sentence?",
             "Check each version for a second meaning."],
            "1. The goal is stress on one doctor, so that idea should come last and stand clear.\n"
            "2. (a) is correct and short, but it tucks the doctor into the middle. The stress falls on 60 patients.\n"
            "3. (b) is shortest. But “60 patients with one doctor” can be read as patients who share a doctor. Unclear.\n"
            "4. (c) ends on the doctor, and “to see them” shows the size of the task.\n"
            "5. Reject “shorter is better” as a rule here. The goal was emphasis, not concision.\n"
            "6. Answer: (c)."),
    ],
}

LIT = {
    "lit_narrative": [
        screen(
            "How much can this teller know?",
            "Questions on narrators turn on access. Count whose thoughts are reported as fact. A narrator who says “seemed” or "
            "“perhaps” about everyone but one person is staying inside that person's view. Then ask whether the story gives you "
            "a reason to doubt the teller.",
            ["Thoughts of two or more characters, stated as fact: omniscient.",
             "One character's thoughts, others only guessed: third-person limited.",
             "Unreliable: the facts told do not fit the opinion offered.",
             "Tone is the teller's attitude. Setting is place, time and society. Foil is a character, not a fact."]),
        screen(
            "Worked example: the coins in the pocket",
            "Two versions, written for this lesson. (a) “Mr. Crane thought the boy sullen. The boy was counting the coins he "
            "owed.” (b) “Mr. Crane thought the boy sullen. The boy kept one hand in his pocket and seemed to be counting "
            "something.” What kind of narrator tells each?",
            ["Both begin with the same fact about Mr. Crane's mind.",
             "Compare the second sentences. What does “seemed” change?"],
            "1. Both versions are in the third person, so “first-person” is out for each.\n"
            "2. Version (a) states Mr. Crane's thought. It then states what the boy is really doing, which Mr. Crane does not know.\n"
            "3. A teller who can report what each of them knows is omniscient.\n"
            "4. Version (b) states one mind only. The boy is seen from outside: “seemed to be counting something.”\n"
            "5. Reject “omniscient” for (b). “Seemed” closes the door to the boy's mind.\n"
            "6. Answer: (a) omniscient, (b) third-person limited."),
    ],
    "lit_prose_character": [
        screen(
            "The option that goes one step too far",
            "Of two close choices about a character, one usually stops where the text stops and the other adds a step. Find the "
            "words that would prove each choice. If you have to supply a motive or an event of your own, you have left the "
            "passage.",
            ["Ask what the character does with an idea: says it, hides it, acts on it.",
             "“If,” “never” and “until” in a character's speech often hold the evidence.",
             "A character's view of himself is a claim. Check it against what he does.",
             "Reject a choice that is true at the end of the story but not in this passage."]),
        screen(
            "Worked example: Nora as a girl",
            "In A Doll's House, Nora says of her father: “he told me his opinion about everything, and so I had the same "
            "opinions; and if I differed from him I concealed the fact, because he would not have liked it.” Which is better: she "
            "had no views of her own, or she learned to hide them?",
            ["The first half of the speech seems to support the first choice.",
             "Read past the semicolon."],
            "1. Test choice one, “no views of her own.” “I had the same opinions” supports it. That is why it tempts.\n"
            "2. Keep reading: “if I differed from him.” So at times she did differ. Choice one is broken.\n"
            "3. Test choice two, “learned to hide them.” “I concealed the fact” says so outright.\n"
            "4. The motive is given too: “because he would not have liked it.”\n"
            "5. Reject “she was afraid of being punished.” Nothing in the lines says that.\n"
            "6. Answer: she had views at times and kept them quiet to please him."),
    ],
    "lit_prose_narration": [
        screen(
            "What the teller sees, and what he adds",
            "A first-person narrator gives you two things at once: what happened and what he makes of it. Separate them. Words "
            "such as “seemed” and “I thought” mark the second kind. Choices that report another character's secret feelings as "
            "fact are usually wrong.",
            ["Fact: she looked. Reading of it: “out of a sense of duty.”",
             "A look or a silence can stay unexplained. The author may want you to feel the gap.",
             "Setting details chosen by a narrator show his mood as well as the place.",
             "An older narrator may tell of his younger self with words the child did not have."]),
        screen(
            "Worked example: a glance over the shoulder",
            "In Joyce's “Araby,” the boy stands at a stall, says that he will not buy, and stays. The narrator reports: “Once or "
            "twice the young lady glanced at me over her shoulder.” Which is better: she suspects him of stealing, or he feels "
            "watched and out of place?",
            ["Who is telling this? Whose mind can he report?",
             "What has he just told us about his reason for staying?"],
            "1. Fact: she glanced once or twice. No reason is given.\n"
            "2. Test “she suspects him.” It is possible in life. But it is her thought, and this narrator cannot see into her. "
            "He does not even guess at it here.\n"
            "3. Test “he feels watched and out of place.” He has just said that he “knew my stay was useless.” He is only "
            "acting, and he notices who is looking.\n"
            "4. The second choice rests on the mind we do have.\n"
            "5. Answer: he feels watched and out of place."),
    ],
    "lit_poetics": [
        screen(
            "Count, then listen, then name",
            "Form questions punish guessing by feel. Count the lines, mark the end rhymes, then count the beats in two or three "
            "lines. Only then use a name. For pauses, look at two places: inside the line and at its end. They have different "
            "names.",
            ["Five beats, no rhyme: blank verse. No regular beat or rhyme: free verse.",
             "Strong pause inside a line: caesura. No pause at the end of a line: enjambment.",
             "Vowel sounds repeat: assonance. First consonants repeat: alliteration.",
             "Couplet: two rhymed lines. Quatrain: four lines. Volta: the turn in a sonnet."]),
        screen(
            "Worked example: rhymes you hardly hear",
            "From Browning's “My Last Duchess”: “Or blush, at least. She thanked men,—good! but thanked / Somehow—I know not "
            "how—as if she ranked / My gift of a nine-hundred-years-old name / With anybody’s gift.” Name the form of these lines "
            "and two devices that make them sound like talk.",
            ["Mark the end words: thanked, ranked, name.",
             "Look for stops inside lines and for line ends without a stop."],
            "1. Rhyme: “thanked” and “ranked” match, so these lines are in couplets. “Name” starts the next pair.\n"
            "2. Beats: read “My gift of a nine-hundred-years-old name.” There are about five.\n"
            "3. Reject “blank verse.” It tempts, because the rhymes are easy to miss. Blank verse has none.\n"
            "4. Inside the lines: “She thanked men,—good!” breaks in the middle. That is caesura.\n"
            "5. At the ends: “thanked / Somehow” runs on with no stop. That is enjambment.\n"
            "6. Answer: rhymed couplets, with caesura and enjambment covering the rhyme."),
    ],
    "lit_poem_meaning": [
        screen(
            "Let the poem leave some things open",
            "Hard questions on meaning often set a definite choice beside a careful one. If the poem does not say which feeling "
            "or which reason, a choice that decides for it is wrong. Paraphrase the line word by word, then see what your "
            "paraphrase had to add.",
            ["Speaker first: who talks, to whom, at what moment?",
             "Check the tense. A speaker may be predicting a feeling, not having it.",
             "A famous reading is not evidence. The lines are.",
             "If two choices differ by one word, look for that word's proof."]),
        screen(
            "Worked example: Frost's sigh",
            "In “The Road Not Taken” the speaker says, “I shall be telling this with a sigh / Somewhere ages and ages hence.” "
            "Which is better: he regrets the road he chose, or he expects to tell the story later with feeling, and does not say "
            "what the feeling is?",
            ["“Shall be telling” is future. Has he sighed yet?",
             "What kinds of feeling can a sigh show?"],
            "1. Paraphrase: long from now I will sigh when I tell this story.\n"
            "2. Test “regrets.” A sigh can show regret. It can also show relief, or an old man enjoying his tale. The line does "
            "not choose, so this answer adds something.\n"
            "3. It also gets the time wrong. He is imagining a later telling, not looking back on a mistake.\n"
            "4. Test the second choice. It keeps the future tense, and it keeps the sigh unexplained.\n"
            "5. Answer: the second. Many readers remember the poem as regret or as triumph. The sigh itself is not "
            "explained."),
    ],
    "lit_poem_structure": [
        screen(
            "What changes at the turn?",
            "Finding the turn is only half the job. Hard questions ask what it turns from and what it turns to. Read the lines on "
            "both sides and compare tense, sentence type and who is in view. “But” and “now” mark a change, but they do not tell "
            "you which change.",
            ["Compare tenses: past to present, or present to future?",
             "Compare sentences: statement to question, long to short.",
             "Compare who is in view: the scene, the speaker, someone addressed.",
             "A repeated line is rarely the same the second time. What stands around it now?"]),
        screen(
            "Worked example: “But now they drift”",
            "In “The Wild Swans at Coole,” stanza four says of the swans, “They paddle in the cold,” and ends, “Attend upon them "
            "still.” Stanza five opens, “But now they drift on the still water,” and asks where they will build when they “have "
            "flown away.” What does “But now” turn from, and to?",
            ["The tempting answer hears “now” and says “from past to present.”",
             "Check the verbs in stanza four before you agree."],
            "1. Test “from past to present.” Stanza four uses “paddle” and “attend.” Those are already present. So the turn is "
            "not into the present.\n"
            "2. Compare the sentences. Stanza four makes statements about what the swans keep. Stanza five moves into a "
            "question.\n"
            "3. Compare the time. The question looks ahead to a day when they “have flown away.”\n"
            "4. So the turn runs from what the swans still have to the speaker's coming loss of them.\n"
            "5. Answer: from lasting presence to expected absence. The verbs, not “now,” give it away."),
    ],
    "lit_figures": [
        screen(
            "Four neighbors that share a scene",
            "One subject can be treated as several figures, so the subject is no help. Ask what the words do: say that one thing "
            "is another, say that it is like another, give it human acts, or speak to it. Some lines do two at once. Then choose "
            "the one that the example shows best.",
            ["“Like” or “as” between unlike things: simile. No such word: metaphor. Carried on at length: conceit.",
             "It does what people do: personification. The speaker talks to it: apostrophe.",
             "A real thing in the story that also means more: symbol.",
             "Seems to contradict itself but makes sense: paradox. Points to a known story: allusion."]),
        screen(
            "Worked example: four kinds of fog",
            "Written for this lesson. (a) “The fog was wet wool.” (b) “The fog lay down like an old dog.” (c) “The fog read our "
            "mail and kept our secrets.” (d) “Fog, take your hands off the lighthouse.” Name the best term for each.",
            ["(b) compares the fog to an animal, not a person.",
             "(d) gives the fog hands. Is that the main thing it does?"],
            "1. (a) says that one thing is another, with no “like”: metaphor.\n"
            "2. (b) uses “like”: simile. Reject “personification.” Lying down like a dog is not a human act.\n"
            "3. (c) gives the fog human acts, reading and keeping secrets: personification.\n"
            "4. (d) speaks to the fog as “you”: apostrophe. It personifies too, since fog has no hands. But direct address is "
            "what sets this line apart from (c).\n"
            "5. Answer: metaphor, simile, personification, apostrophe."),
    ],
    "lit_poem_language": [
        screen(
            "The old sense and the second sense",
            "Poets use words in senses that have faded, and they like a word that does two jobs. When a choice gives the everyday "
            "meaning, test it by putting it into the line. Then look at the words around it: a second sense is real only if other "
            "words in the poem call it up.",
            ["Swap each choice into the line and read the whole sentence aloud.",
             "The modern sense is often the trap.",
             "For a comparison, name the quality that carries over, and drop the rest.",
             "A pun needs support nearby. Without it, you are inventing."]),
        screen(
            "Worked example: “unaccountable”",
            "Whitman's speaker leaves a lecture full of “charts and diagrams, to add, divide, and measure them.” He says, “How "
            "soon unaccountable I became tired and sick.” What does “unaccountable” mean here: not answerable to anyone, or for "
            "reasons he cannot explain?",
            ["Today the word is mostly used of people who escape blame.",
             "Look at the verbs near it: add, divide, measure."],
            "1. Swap in “answerable to no one.” It does not connect with being tired. This is the modern trap.\n"
            "2. Swap in “for no reason I could give.” It fits: he is surprised by his own weariness.\n"
            "3. Is there a second sense? “Account” also has to do with counting, and the lines before are full of figures.\n"
            "4. So the word can also hint at something that adding and dividing cannot reach.\n"
            "5. Answer: for reasons he cannot explain. The hint of counting is extra, and the poem's own words support it."),
    ],
    "lit_prose_language": [
        screen(
            "Whose joke is it?",
            "In comic or ironic prose, keep the speaker and the author apart. A character may be perfectly serious while the "
            "author laughs. Ask of each striking word: does the speaker know that this is funny? If not, the target is usually "
            "the speaker.",
            ["Find the one word that does not belong. The irony is often there.",
             "Then name the target: a person, a class, a habit of mind.",
             "A choice may name the right tone and the wrong target. Check both halves.",
             "Exaggeration spoken calmly is a sign that the author is behind it."]),
        screen(
            "Worked example: “Fortunately”",
            "In The Importance of Being Earnest, Lady Bracknell says, “Fortunately in England, at any rate, education produces no "
            "effect whatsoever. If it did, it would prove a serious danger to the upper classes.” Is Wilde's target bad schools, "
            "or a class that is glad of them?",
            ["Which word would you not expect in the first sentence?",
             "Who is said to be in danger, and from what?"],
            "1. Read the odd word. She calls it fortunate that education does nothing.\n"
            "2. Test “bad schools.” The line does say that schooling fails. But a critic of schools would say "
            "“unfortunately.”\n"
            "3. Read the next sentence. Real education would be a danger to the upper classes. So their position depends on ignorance.\n"
            "4. She means it seriously. Wilde does not. The joke is on the speaker and her class.\n"
            "5. Answer: a class that is glad of bad schools. The first choice has half the target."),
    ],
    "lit_drama": [
        screen(
            "Who hears it, and who knows more?",
            "The terms of drama depend on who is on the stage and who is meant to hear. Settle that before anything else. For "
            "irony, compare what the audience knows with what each character knows at that moment, not what they learn later.",
            ["Alone, thinking aloud: soliloquy. Others present but not hearing: aside.",
             "A long speech that others on stage do hear: monologue.",
             "We know and the character does not: dramatic irony.",
             "The character knows that the words mean the opposite: verbal irony."]),
        screen(
            "Worked example: the burned letter",
            "Scene written for this lesson: Alone, Vane burns a letter meant for Rosa. Rosa enters. ROSA: You are the only one I "
            "trust. VANE (to the audience): Then she trusts no one. (To Rosa.) And I will always deserve it. Name what is at work "
            "in Rosa's line and in Vane's two remarks.",
            ["What did we see that Rosa did not?",
             "Rosa is on stage when Vane speaks to us. That rules out one term."],
            "1. Rosa means her line. We saw the letter burn, and she did not. Our knowledge makes it dramatic irony.\n"
            "2. Reject “verbal irony” for Rosa. She does not intend a second meaning.\n"
            "3. Vane's first remark goes to the audience while Rosa stands there. That is an aside.\n"
            "4. Reject “soliloquy.” He is no longer alone.\n"
            "5. His second remark is heard by Rosa, and he knows that it is false. It is a lie to her, and for us it adds to the "
            "dramatic irony.\n"
            "6. Answer: dramatic irony, then an aside, then a lie that deepens the irony."),
    ],
}

# The Literature screens that quote a text of the course, and the start of that text's title there.
QUOTED = {
    "lit_prose_character": "from A Doll’s House",
    "lit_prose_narration": "from “Araby”",
    "lit_poetics": "My Last Duchess",
    "lit_poem_meaning": "The Road Not Taken",
    "lit_poem_structure": "The Wild Swans at Coole",
    "lit_poem_language": "When I Heard the Learn’d Astronomer",
    "lit_prose_language": "from The Importance of Being Earnest",
}

HARD = {**LANG, **LIT}
