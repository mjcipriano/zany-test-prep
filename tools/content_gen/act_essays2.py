"""Six more ACT English essays (v3.21), in the shape that act_essays.py describes.

Between them they ask the question forms that ACT lists and the first ten essays lacked: what
an essay would lose without a sentence, a sentence that links two paragraphs, where a new
paragraph starts, support for a claim, the other side of an argument, tone and style, and
the marks of punctuation that should not be there. The facts are in
docs/fact-checks/v321-act-texts.md; the narratives, the bench and the city council are invented.
"""
NC = "NO CHANGE"

ESSAYS2 = [
    {
        "id": "stepwell", "genre": "informative", "title": "Down to the Water", "difficulty": "medium",
        "paragraphs": [
            "In much of western India, fresh water is plentiful only during the monsoon, the season of heavy "
            "rain. For the rest of the year the streams dry up, and what water remains lies deep underground. "
            "For more than a thousand years, people there have met the problem with a kind of building [1: of "
            "their own; the stepwell].",
            "An ordinary well is a hole with a rope. [2] A stepwell is a staircase. Its builders dug down to "
            "the groundwater, lined the trench with blocks of stone, and [3: they were making] stairs from the "
            "street to the water's edge. When the water was high, a person went down a few steps; when it was "
            "low, the person went down [4: a larger number of them in quantity].",
            "One of the deepest is Chand Baori, in the village of Abhaneri, whose oldest parts date from about "
            "the eighth century. Some 3,500 narrow steps [5: descends] thirteen stories on three sides of a "
            "great square pit. At the bottom, the air is about ten degrees Fahrenheit [6: cooler than] at the "
            "surface.",
            "[7: That coolness made such wells more than a place to get water.] In the hot months people came "
            "down to sit as well as to fill their jars. Travelers rested on the landings. Some wells held "
            "shrines, and carvers covered the stone with gods and dancers. [8] Under British rule, officials "
            "who thought the wells unclean had pipes and pumps put in instead. Many of the staircases then led "
            "to nothing that anyone needed.",
            "(1) Lately some of them have gone back to work. (2) As water shortages have grown, old stepwells "
            "have been [9: recovered] to their first purpose. (3) But the old staircases still have one "
            "advantage: anyone who can walk down can reach the water. (4) Modern cities cannot depend on them "
            "alone, of course.",
        ],
        "questions": [
            (1, "punctuation", "sharp-break", None,
             [NC,
              "of their own, it was the stepwell",
              "of their own: the stepwell",
              "of their own the stepwell"], 2,
             ["A semicolon needs a complete sentence after it, and 'the stepwell' is not one.",
              "A comma alone cannot join two complete sentences.",
              "Correct. A colon can introduce a single thing that the sentence has led the reader to expect.",
              "Without a mark, 'their own the stepwell' runs together."],
             "The sentence promises 'a kind of building' and then names it; a colon marks that pause."),
            (2, "rhetorical_synthesis", "effect", "If the writer were to delete the sentence just before the point marked [2] (\"An ordinary "
             "well is a hole with a rope.\"), the paragraph would primarily lose:",
             ["a reason why ordinary wells were hard to dig.",
              "a familiar thing against which the stepwell can be understood.",
              "proof that stepwells are older than ordinary wells.",
              "a hint that the writer does not care for stepwells."], 1,
             ["The sentence says nothing about digging.",
              "Correct. Everyone can picture a hole with a rope; 'A stepwell is a staircase' means more "
              "beside it.",
              "The sentence says nothing about which came first.",
              "The sentence is about ordinary wells and passes no judgment on either kind."],
             "Read the paragraph without the sentence: 'A stepwell is a staircase' is still true, but there "
             "is nothing to compare it with."),
            (3, "parallel_structure", "parallelism", None,
             [NC, "making", "to make", "made"], 3,
             ["The series is 'dug ... lined ...'; 'they were making' starts over with a subject of its own.",
              "'Making' does not match 'dug' and 'lined.'",
              "'To make' does not match 'dug' and 'lined.'",
              "Correct. 'Dug,' 'lined' and 'made' are three matching past-tense verbs."],
             "Three things that the builders did: dug, lined, made."),
            (4, "concision", "concision", None,
             [NC,
              "more",
              "more steps than the few steps mentioned",
              "a number of additional steps that was greater"], 1,
             ["'Number' and 'quantity' say the same thing, and the sentence needs neither.",
              "Correct. 'A few steps' when the water was high, 'more' when it was low.",
              "The reader does not have to be reminded of the few steps; they are in the same sentence.",
              "'Additional' and 'greater' both mean 'more.'"],
             "The first half of the sentence has already said 'steps'; one word finishes the comparison."),
            (5, "subject_verb_agreement", "agreement", None,
             [NC, "has descended", "is descending", "descend"], 3,
             ["'Descends' is singular; the subject 'steps' is plural.",
              "'Has descended' is singular; the subject 'steps' is plural.",
              "'Is descending' is singular; the subject 'steps' is plural.",
              "Correct. The plural subject 'steps' takes 'descend.'"],
             "The subject is 'some 3,500 narrow steps,' so the verb is plural: they descend."),
            (6, "punctuation", "unneeded-mark", None,
             [NC, "cooler, than", "cooler; than", "cooler: than"], 0,
             ["Correct. Nothing should separate 'cooler' from the 'than' that completes it.",
              "A comma would split the comparison in two.",
              "A semicolon needs a complete sentence after it.",
              "A colon would introduce something; here it only interrupts the comparison."],
             "'Cooler than' is one unit; no mark belongs inside it."),
            (7, "rhetorical_synthesis", "link", "Which choice most effectively links this paragraph to the one before it? (Choose NO CHANGE if "
             "the portion marked [7] is best as written.)",
             [NC,
              "Rajasthan, the state in which Abhaneri lies, has many visitors.",
              "A stepwell was not a simple thing to build or to keep in repair.",
              "Dancers are often shown in the art of western India."], 0,
             ["Correct. 'That coolness' looks back to the air at the bottom of the pit, and 'more than a "
              "place to get water' looks ahead to the travelers and the shrines.",
              "Visitors to Rajasthan today are not the subject of either paragraph.",
              "Neither paragraph is about building or repairs.",
              "The dancers are one detail in this paragraph and have nothing to do with the one before."],
             "A linking sentence has to face both ways: back to what has been said and ahead to what is coming."),
            (8, "rhetorical_synthesis", "new-paragraph", "At the point marked [8], the writer is considering starting a new paragraph. Should the "
             "writer start one there?",
             ["Yes, because the essay turns there from India to the history of Britain.",
              "Yes, because the essay turns there from what the wells were for to why they fell out of use.",
              "No, because the sentences after that point continue the description of the carvings.",
              "No, because a paragraph should never begin with a phrase that tells the time."], 1,
             ["The sentences are still about stepwells in India.",
              "Correct. Up to this point the paragraph shows the wells full of people; from here on it "
              "tells how they were left behind.",
              "Pipes and pumps have nothing to do with the carvings.",
              "Many good paragraphs begin with a time."],
             "A new paragraph belongs where the subject changes. Ask what the sentences on each side are about."),
            (9, "concision", "precise", "Which word is the most precise choice for the portion marked [9]? (Choose NO CHANGE if it is "
             "best as written.)",
             [NC, "recalled", "restored", "repeated"], 2,
             ["One recovers a lost thing, or recovers from an illness; a building is not recovered 'to' a "
              "purpose.",
              "To recall something is to remember it or call it back.",
              "Correct. To restore something is to bring it back to an earlier state or use.",
              "To repeat something is to do it again."],
             "All four begin with 're-,' which means 'again' or 'back'; only one means 'put back to its "
             "earlier use.'"),
            (10, "rhetorical_synthesis", "placement", "For the sake of logic and cohesion, Sentence 4 of the last paragraph should be placed:",
             ["where it is now.", "before Sentence 1.", "after Sentence 1.", "after Sentence 2."], 3,
             ["Where it is, it takes back the advantage that Sentence 3 has just named and ends the essay "
              "on a doubt.",
              "'Them' would have nothing clear to refer to, and 'of course' would concede a point that no "
              "one had made yet.",
              "It would come between the wells that went back to work and the sentence that explains how.",
              "Correct. It grants a limit, and 'But the old staircases still have one advantage' then "
              "answers it."],
             "'But' in Sentence 3 needs something to push against, and Sentence 4 is that thing."),
        ],
    },
    {
        "id": "lunch", "genre": "informative", "title": "Lunch by Train", "difficulty": "medium",
        "paragraphs": [
            "Every working morning in Mumbai, India, men in white caps go from door to door collecting lunch. "
            "The meals are cooked at home, packed in round metal boxes, and [1: they deliver them] across the "
            "city by midday. The carriers are called dabbawalas, which means \"people who carry boxes.\" About "
            "5,000 of them move [2: as many as up to] 200,000 lunches a day.",
            "The service began in 1890, when Mahadeo Havaji Bachche hired about a hundred men. Newcomers were "
            "pouring into the city from all over India, and they came from communities that ate very different "
            "things. [3] A hot lunch from one's own kitchen was worth paying for.",
            "The boxes travel in relays. One dabbawala collects them by bicycle and hands them to another at "
            "the railway station, where [4: he] sorts them again by destination. They ride in the luggage car. "
            "[5] At the far end a third man loads them on a cart and leaves them, still warm, at the doors of "
            "offices. In the afternoon the empty boxes go home by the same route in reverse.",
            "[6: With so many hands involved, everything depends on the marks on the lid.] Each box [7: carry] "
            "a few painted signs: one for the station where it starts, one for the station where it is going, "
            "and others for the building and the floor. That is enough to bring it to one desk in a city of "
            "many millions.",
            "It is often said that dabbawalas make only one mistake in several million deliveries. [8: "
            "Therefore,] the figure began as one man's estimate and was never the result of a careful count. "
            "What is certain, though, is that the service has [9: lasted, for more than 130 years]. [10: It "
            "runs on bicycles, trains, and a little paint.]",
        ],
        "questions": [
            (1, "parallel_structure", "parallelism", None,
             [NC, "delivering them", "delivered", "delivery is made"], 2,
             ["The series is 'cooked ... packed ...'; 'they deliver them' starts over with a subject of its "
              "own.",
              "'Delivering them' does not match 'cooked' and 'packed.'",
              "Correct. The meals are 'cooked,' 'packed' and 'delivered': three matching forms.",
              "'Delivery is made' is a new clause and does not match 'cooked' and 'packed.'"],
             "Three things are done to the meals: they are cooked, packed, and delivered."),
            (2, "concision", "concision", None,
             [NC, "as many as", "a possible maximum of up to", "as many as a total of"], 1,
             ["'As many as' and 'up to' mean the same thing.",
              "Correct. It says once that 200,000 is the upper limit.",
              "'Possible maximum' and 'up to' say the same thing.",
              "'A total of' adds nothing to a number."],
             "One phrase is enough to mark an upper limit."),
            (3, "rhetorical_synthesis", "effect", "If the writer were to delete the sentence just before the point marked [3] (\"Newcomers were "
             "pouring ... different things.\"), the paragraph would primarily lose:",
             ["the date on which the service was started.",
              "an account of how the first hundred men were chosen.",
              "a comparison between old and new kinds of lunch.",
              "an explanation of why people wanted food from home."], 3,
             ["The date is in the first sentence of the paragraph.",
              "The sentence is about newcomers to the city, not about the men who were hired.",
              "The sentence says that people ate different things, not that lunches had changed.",
              "Correct. No one kitchen could please people with such different tastes, and that is why the "
              "last sentence follows."],
             "The last sentence of the paragraph is a conclusion; the sentence before the marker is the "
             "reason for it."),
            (4, "pronoun_antecedent", "ambiguous", None,
             [NC, "the second man", "him", "they"], 1,
             ["'He' could be the man who collects the boxes or the man who receives them.",
              "Correct. It leaves no doubt about which of the two sorts the boxes.",
              "'Him' is an object form and cannot be the subject of 'sorts'; it is also just as unclear.",
              "'They' is plural and could even mean the boxes."],
             "When a pronoun could stand for either of two people, name the one you mean."),
            (5, "rhetorical_synthesis", "new-paragraph", "At the point marked [5], the writer is considering starting a new paragraph. Should the "
             "writer start one there?",
             ["Yes, because the essay turns there from the boxes to the men who carry them.",
              "Yes, because the essay turns there from the present day to the past.",
              "No, because the sentences on both sides of the point follow the same boxes on one journey.",
              "No, because the paragraph would then be shorter than the others in the essay."], 2,
             ["The men have been in the paragraph from the start.",
              "The whole paragraph describes what happens every working day.",
              "Correct. Bicycle, train, cart, and the trip home are steps of one relay, as the first "
              "sentence of the paragraph promises.",
              "Length is not a reason to join or to split a paragraph; its subject is."],
             "Start a paragraph where the subject changes. Here the subject goes on: the boxes travel in "
             "relays."),
            (6, "rhetorical_synthesis", "link", "Which choice most effectively leads from the relays described in the paragraph before to the "
             "subject of this one? (Choose NO CHANGE if the portion marked [6] is best as written.)",
             [NC,
              "Mumbai's trains are among the most crowded in the world.",
              "The boxes themselves are made of metal and have several layers.",
              "Painting is a useful skill in many kinds of work."], 0,
             ["Correct. 'So many hands' looks back to the three men, and 'the marks on the lid' names what "
              "this paragraph explains.",
              "Crowded trains are not what this paragraph is about.",
              "This describes the boxes but says nothing of the marks or of the relay.",
              "This is a general remark about painting."],
             "The paragraph before is about people passing boxes along; this one is about signs. The link "
             "needs both."),
            (7, "subject_verb_agreement", "agreement", None,
             [NC, "are carrying", "have carried", "carries"], 3,
             ["'Carry' is plural; the subject 'each box' is singular.",
              "'Are carrying' is plural; the subject 'each box' is singular.",
              "'Have carried' is plural; the subject 'each box' is singular.",
              "Correct. 'Each box' is singular and takes 'carries.'"],
             "'Each' makes the subject one box at a time, so the verb is singular."),
            (8, "transitions", "transition", None,
             [NC, "For example,", "In fact, however,", "Similarly,"], 2,
             ["The figure's being repeated is not a reason for its being an estimate.",
              "The sentence is not an example of mistakes or of deliveries.",
              "Correct. The sentence before reports what is said, and this one corrects it.",
              "The sentence does not add a similar point; it casts doubt on the one before."],
             "What people say, and then what is really so: the link must turn the reader around."),
            (9, "punctuation", "unneeded-mark", None,
             [NC,
              "lasted for more than 130 years",
              "lasted; for more than 130 years",
              "lasted for more, than 130 years"], 1,
             ["The comma separates the verb from the words that say how long, and nothing calls for a pause "
              "there.",
              "Correct. No mark is needed anywhere in the phrase.",
              "A semicolon needs a complete sentence after it, and 'for more than 130 years' is not one.",
              "The comma splits 'more than' in two."],
             "Do not put a comma between a verb and the phrase that completes it."),
            (10, "concision", "style", "Which choice ends the essay with a short list that makes the simplicity of the system felt? "
             "(Choose NO CHANGE if the portion marked [10] is best as written.)",
             [NC,
              "It is a system that has a certain simplicity about it.",
              "Its methods, of which there are several, are not complicated.",
              "It would be hard to think of anything simpler than this service."], 0,
             ["Correct. Three ordinary things and nothing else: the reader sees how little the system needs.",
              "This says that the system is simple but lists nothing.",
              "This says that there are several methods without naming one.",
              "This claims simplicity instead of showing it."],
             "To make a reader feel something, show it. Bicycles, trains, and paint do the work that the "
             "word 'simple' cannot."),
        ],
    },
    {
        "id": "playground", "genre": "argument", "title": "Let Them Build It", "difficulty": "medium",
        "paragraphs": [
            "The playground near my house has a plastic slide, a plastic bridge, and a sign [1: who lists] "
            "eleven things that children may not do. It is clean and it is safe. On most afternoons it is also "
            "empty.",
            "[2: Denmark is a country in the north of Europe.] In 1931 the landscape architect Carl Theodor "
            "Sørensen, who had seen children play happily among piles of scrap, proposed a playground made of "
            "junk. The first one opened in Copenhagen in 1943. On an adventure playground, as such places are "
            "now called, children are given boards, old tires, hammers, and nails. Since no two days bring the "
            "same materials, [3: so no] two days bring the same fort.",
            "A slide has one use, and it does not take long to learn. [4: Slides come in many colors, though "
            "most of ours are red or yellow.] A pile of boards has no instructions. Children have to decide "
            "what it will be, find someone to hold the other end, and [5: try again when it falls down].",
            "[6: Hammers have been used by builders for thousands of years.] They are right that someone will "
            "hit a thumb. But [7: an adventure playground is not an empty lot: trained adults, called "
            "playworkers, are there all day]. They watch the tools, and they [8: refrain from interfering or "
            "meddling in the games]. A danger that a child can see is one that a child can learn to handle.",
            "Next month the city council [9: voted] on a plan to replace our slide with a bigger slide. It "
            "could put up a fence, hire two playworkers, and order a truckload of lumber instead. [10: It is "
            "submitted that the benefits to all concerned would be considerable.]",
        ],
        "questions": [
            (1, "pronouns", "relative-pronoun", None,
             [NC, "that lists", "whom lists", "it lists"], 1,
             ["'Who' refers to people; a sign is a thing.",
              "Correct. 'That' refers to the sign and is the subject of 'lists.'",
              "'Whom' refers to people and is an object form.",
              "'It lists' starts a new clause with nothing to join it to the sentence."],
             "'That' or 'which' is used for things: a sign that lists rules."),
            (2, "rhetorical_synthesis", "link", "Which choice most effectively links this paragraph to the one before it? (Choose NO CHANGE if "
             "the portion marked [2] is best as written.)",
             [NC,
              "Junk is a word for things that nobody wants.",
              "A Danish architect noticed the same thing nearly a century ago.",
              "Plastic was not yet in common use in 1931."], 2,
             ["This has nothing to do with the empty playground.",
              "This looks ahead to the junk but not back to the playground.",
              "Correct. 'The same thing' is the empty playground of the first paragraph, and the Danish "
              "architect is the subject of this one.",
              "Plastic is a detail in the first paragraph and is not the subject of this one."],
             "'On most afternoons it is also empty' is the last thing the reader has seen; the link should "
             "pick it up."),
            (3, "sentence_boundaries", "subordination", None,
             [NC, "and no", "but no", "no"], 3,
             ["'Since' already says that the second half follows from the first; 'so' says it again and "
              "leaves no main clause.",
              "'Since' makes the first half dependent, and 'and' cannot join a dependent clause to a main one.",
              "'But' sets up a contrast, and after a 'since' clause it leaves no main clause.",
              "Correct. The 'since' clause is followed directly by the main clause: 'no two days bring the "
              "same fort.'"],
             "Use one linking word, not two: 'Since A, B' or 'A, so B.'"),
            (4, "rhetorical_synthesis", "support", "Which choice gives the strongest support for the claim made in the sentence before it? "
             "(Choose NO CHANGE if the portion marked [4] is best as written.)",
             [NC,
              "One Saturday I timed the children on ours, and none of them stayed on it for more than two "
              "minutes.",
              "I have never liked slides, even when I was small.",
              "Our city has fourteen playgrounds, and eleven of them have slides."], 1,
             ["Color has nothing to do with how long a slide holds a child's interest.",
              "Correct. It is an observation, with a number, of just what the claim says: the slide is soon "
              "used up.",
              "What the writer likes is not evidence about children in general.",
              "How many slides there are does not show how long children play on them."],
             "The claim is that a slide 'does not take long to learn.' Support for it has to be about time."),
            (5, "parallel_structure", "parallelism", None,
             [NC,
              "trying again when it falls down",
              "they try again when it falls down",
              "to try again when it falls down"], 0,
             ["Correct. 'Decide,' 'find' and 'try' are three matching verbs after 'have to.'",
              "'Trying' does not match 'decide' and 'find.'",
              "'They try' starts over with a subject of its own.",
              "'To' is already given once, before 'decide'; it is not repeated before 'find,' so it should "
              "not be before 'try.'"],
             "Children 'have to decide, find, and try': one 'have to,' three matching verbs."),
            (6, "rhetorical_synthesis", "counterclaim", "Which choice best introduces the objection that the rest of the paragraph answers? (Choose NO "
             "CHANGE if the portion marked [6] is best as written.)",
             [NC,
              "Many parents will want to know what lumber costs.",
              "Some children would rather read than build.",
              "Some parents will say that hammers and nails are dangerous."], 3,
             ["This tells of hammers but raises no objection.",
              "Cost is not what the paragraph goes on to discuss.",
              "The paragraph does not go on to discuss children who would rather read.",
              "Correct. 'They are right that someone will hit a thumb' answers these parents, and so does "
              "the rest of the paragraph."],
             "Look at what follows: 'They' has to be people with a worry about getting hurt."),
            (7, "rhetorical_synthesis", "counterclaim", "Which choice best answers the objection that the paragraph has raised? (Choose NO CHANGE if "
             "the portion marked [7] is best as written.)",
             [NC,
              "children are hurt in many other places as well, such as kitchens and roads",
              "a sore thumb is soon forgotten, and most children have two of them",
              "hammers and nails are cheaper than plastic slides and last much longer"], 0,
             ["Correct. The worry is that children will be left alone with tools; trained adults on the "
              "spot are a direct answer.",
              "That there are other dangers does not make this one smaller.",
              "This jokes about the worry and does not answer it.",
              "The parents' worry is safety, not cost."],
             "A good answer meets the objection where it stands. This one is about safety, so the answer "
             "must be too."),
            (8, "concision", "concision", None,
             [NC,
              "do not interfere or get involved in a meddling way",
              "stay out of the games",
              "stay outside of the games and do not enter into them"], 2,
             ["'Interfering' and 'meddling' say the same thing.",
              "'Interfere' and 'get involved in a meddling way' say the same thing.",
              "Correct. It says once, and simply, that the adults leave the games to the children.",
              "'Stay outside of' and 'do not enter into' say the same thing."],
             "Two words for one idea are one too many."),
            (9, "verb_tense", "tense", None,
             [NC, "will vote", "has voted", "had voted"], 1,
             ["'Voted' is past, but 'next month' has not come yet.",
              "Correct. 'Next month' calls for the future.",
              "'Has voted' would mean that the vote is over.",
              "'Had voted' would put the vote before some other past event."],
             "'Next month' settles the tense: the council will vote."),
            (10, "concision", "tone", "Which choice for the portion marked [10] best keeps the plain, confident voice of the essay? "
             "(Choose NO CHANGE if it is best as written.)",
             [NC,
              "Perhaps, in some ways, it is an idea that might be thought about.",
              "Kids would be, like, so into it.",
              "The children will know what to do with it."], 3,
             ["'It is submitted that' is the language of a lawyer's letter.",
              "'Perhaps,' 'in some ways' and 'might' take back the confidence that the writer has shown so far.",
              "'Like, so into it' is slang, and the writer has used none.",
              "Correct. It is short, sure of itself, and as plain as 'A pile of boards has no instructions.'"],
             "Match both parts of the voice: plain, which rules out legal language and slang, and "
             "confident, which rules out hedging."),
        ],
    },
    {
        "id": "bench", "genre": "argument", "title": "Keep the Bench", "difficulty": "medium",
        "paragraphs": [
            "On the first of April, the bench outside the Fuller Street post [1: office which had stood there "
            "since 1961 was] taken away. People thought that it was a joke. The town's explanation was one "
            "sentence long: the bench had encouraged loitering.",
            "To loiter is to stand around for no reason. The people who used that bench had reasons. Mrs. Dunn "
            "rested there, halfway home with her groceries. Two retired brothers [2: who's] argument about "
            "baseball has lasted for thirty years met there every morning. The woman from the bakery ate her "
            "lunch there, because the bakery has no chairs. Each of them [3: were] there for a purpose, and the "
            "purpose was to sit down.",
            "A town that removes its seats is telling some people to stay home. [4: Benches can be made of "
            "wood, iron, stone, or plastic.] Nobody voted for that; it simply followed from the bench. [5] The "
            "town is right about one thing. Teenagers did gather there at night, and they did leave trash. [6] "
            "But a few noisy evenings are a reason to add a trash can or a brighter light. [7: Nobody takes "
            "down a streetlight because moths have found it.]",
            "Putting the bench back would cost almost nothing. It is in the town garage, where I [8: seen] it "
            "on Tuesday, and it needs one coat of paint.",
            "(1) So put it back. (2) Set a trash can beside it, and point a light at it. (3) If trouble "
            "returns, the town can always think again. (4) The two together will cost less than one new parking "
            "meter. (5) [9: In the meantime, there are people on Fuller Street who would like to sit down.]",
        ],
        "questions": [
            (1, "punctuation", "nonrestrictive", None,
             [NC,
              "office, which had stood there since 1961, was",
              "office, which had stood there since 1961 was",
              "office which had stood there since 1961, was"], 1,
             ["'Which had stood there since 1961' adds a fact that could be left out, so it needs a comma "
              "on each side.",
              "Correct. A pair of commas sets off the added clause.",
              "The clause has a comma before it but none after it.",
              "The clause has a comma after it but none before it."],
             "Take the clause out: 'the bench ... was taken away' is still complete. What can be lifted out "
             "goes between two commas."),
            (2, "usage_idioms", "confused-words", None,
             [NC, "whom", "whose", "that's"], 2,
             ["'Who's' means 'who is' or 'who has.'",
              "'Whom' is an object form and cannot show whose argument it is.",
              "Correct. 'Whose' shows possession: the argument is the brothers'.",
              "'That's' means 'that is.'"],
             "Try 'who is argument': it makes no sense, so the word must be the possessive 'whose.'"),
            (3, "subject_verb_agreement", "agreement", None,
             [NC, "are", "have been", "was"], 3,
             ["'Were' is plural; the subject 'each' is singular.",
              "'Are' is plural and in the present; the subject 'each' is singular.",
              "'Have been' is plural; the subject 'each' is singular.",
              "Correct. 'Each' is singular, whatever comes after 'of.'"],
             "Leave out 'of them': 'each was there for a purpose.'"),
            (4, "rhetorical_synthesis", "support", "Which choice gives the strongest support for the claim made in the sentence before it? "
             "(Choose NO CHANGE if the portion marked [4] is best as written.)",
             [NC,
              "The town has a library, a post office, a bank, and two churches.",
              "My neighbors have talked about little else since the first of April.",
              "My grandmother, who cannot walk four blocks without a rest, has stopped going to the library."], 3,
             ["What benches are made of has nothing to do with who stays home.",
              "A list of buildings does not show that anyone has stopped going to them.",
              "This shows that people are talking, not that anyone is staying home.",
              "Correct. Here is a particular person who used to go out and now does not, because there is "
              "nowhere to rest."],
             "The claim is that some people will stay home. The best support is someone who has."),
            (5, "rhetorical_synthesis", "new-paragraph", "At the point marked [5], the writer is considering starting a new paragraph. Should the "
             "writer start one there?",
             ["Yes, because the essay turns there from the harm that was done to the town's side of the matter.",
              "Yes, because the essay turns there from Fuller Street to another part of the town.",
              "No, because the sentences after the point give further proof that people are staying home.",
              "No, because the writer agrees with the town and does not need to say so separately."], 0,
             ["Correct. Before the point, the writer shows what the loss of the bench has done; after it, "
              "the writer takes up what the town can fairly say.",
              "The teenagers gathered at the same bench on the same street.",
              "Trash and noise have nothing to do with people staying home.",
              "The writer grants one point and then argues against what the town did."],
             "'The town is right about one thing' announces a new subject: the other side."),
            (6, "rhetorical_synthesis", "counterclaim", "At the point marked [6], the writer is considering adding the following true sentence:\n\nThe "
             "neighbors had to call the police about the noise twice in one winter.\n\nShould the writer "
             "make this addition?",
             ["Yes, because it proves that the town had no choice but to take the bench away.",
              "Yes, because it states the town's best reason fairly before the writer answers it.",
              "No, because it repeats what has just been said about the trash.",
              "No, because a writer should never mention a fact that helps the other side."], 1,
             ["The next sentence argues that the town did have other choices.",
              "Correct. The writer has just said that the town is right about one thing, and a fair example "
              "makes the 'But' that follows more convincing.",
              "It adds the noise, which the next sentence goes on to discuss.",
              "Granting a strong point and then answering it is a good way to argue."],
             "A writer who hides the other side's best point looks afraid of it. One who states it and "
             "answers it looks fair."),
            (7, "concision", "style", "Which choice uses a light comparison to make the town's solution look out of proportion? "
             "(Choose NO CHANGE if the portion marked [7] is best as written.)",
             [NC,
              "Taking the bench away was a very large answer to a small problem.",
              "There are other things that the town could have done about it.",
              "The noise, like the trash, was a problem mostly at night."], 0,
             ["Correct. No one would blame a streetlight for moths, and the reader sees that blaming a "
              "bench for teenagers is much the same.",
              "This says that the answer was out of proportion but compares it with nothing.",
              "This is true, but it is neither light nor a comparison.",
              "This compares the noise with the trash, not the town's solution with anything."],
             "The question asks for a comparison that makes a point with a smile. Look for the choice with "
             "a picture in it."),
            (8, "verb_tense", "verb-form", None,
             [NC, "seeing", "saw", "have saw"], 2,
             ["'Seen' needs a helping verb: 'I have seen.'",
              "'Seeing' is not a full verb by itself.",
              "Correct. 'Saw' is the simple past, and 'on Tuesday' names a finished time.",
              "After 'have,' the form is 'seen,' not 'saw.'"],
             "I see, I saw, I have seen. With 'on Tuesday,' use 'saw.'"),
            (9, "concision", "tone", "Which choice for the portion marked [9] best keeps the essay's dry, good-humored tone? "
             "(Choose NO CHANGE if it is best as written.)",
             [NC,
              "In the meantime, the officials responsible ought to be ashamed of themselves.",
              "In the interim, the public's requirement for seating continues to be unmet.",
              "In the meantime, everybody is super annoyed about it."], 0,
             ["Correct. It says a serious thing lightly, as the writer does with 'the purpose was to sit down.'",
              "The writer has been fair to the town; this is suddenly angry.",
              "'The public's requirement for seating' sounds like a town report.",
              "'Super annoyed' is more casual than anything else in the essay."],
             "The writer makes points by understatement. The right choice is the quietest one."),
            (10, "rhetorical_synthesis", "placement", "For the sake of logic and cohesion, Sentence 4 of the last paragraph should be placed:",
             ["where it is now.", "before Sentence 1.", "after Sentence 2.", "after Sentence 5."], 2,
             ["Where it is, 'the two together' has nothing near it to refer to; Sentence 3 is about trouble "
              "returning.",
              "'The two together' would come before either of the two things had been named.",
              "Correct. 'The two' are the trash can and the light of Sentence 2.",
              "It would follow the people who want to sit down, and it would end the essay on a price."],
             "'The two together' must follow the sentence that names two things."),
        ],
    },
    {
        "id": "first-gear", "genre": "narrative", "title": "First Gear", "difficulty": "medium",
        "paragraphs": [
            "My uncle Ray owns a 1988 pickup with a stick [1: shift, and] no patience, so my mother laughed "
            "when he offered to teach me to drive it. On the first Saturday in March he stopped in the empty "
            "lot behind the feed mill, got out, and walked around to the passenger side.",
            "I knew what to do. I had watched four videos. I pushed in the clutch, found first gear, let the "
            "pedal up, and gave the engine some gas. The truck [2: leaped, coughed, and died]. I tried again, "
            "with the same result. Ray studied the feed mill as though he might buy it. [3] \"Take your time,\" "
            "he said.",
            "By the ninth try my left leg was trembling. [4: For example,] I had stopped reciting the steps and "
            "begun to listen. Halfway up, the pedal pushed back against my shoe, and the engine's voice [5: "
            "drops] a little lower. I held my foot there. The truck rolled forward as if it had thought of the "
            "idea itself. \"That's it,\" said Ray, very quietly, so as not to scare it. [6] Two weeks later he "
            "had me take the truck into town. There is a stoplight halfway up the hill on Carver Street, and of "
            "course it turned red. A bus stopped behind us, so close that its windshield [7: fulfilled] my "
            "mirror.",
            "[8: Everything I had learned in an empty lot now had to work on a hill.] I found the place where "
            "the pedal pushes back, and I waited there, holding the whole truck on the edge of one shoe. The "
            "light turned green. Listening for the change in the engine, [9: the pedal came up slowly under my "
            "foot]. We went up Carver Street like anyone else.",
            "Ray did not say [10: nothing] until we were home. Then he told my mother that the truck had been "
            "no trouble at all.",
        ],
        "questions": [
            (1, "punctuation", "unneeded-mark", None,
             [NC, "shift and", "shift; and", "shift, and,"], 1,
             ["'A stick shift' and 'no patience' are only two things, and no comma goes between two.",
              "Correct. Two items joined by 'and' take no comma.",
              "A semicolon needs a complete sentence after it.",
              "Two commas cut 'and' off from the words that it joins."],
             "The uncle owns 'a pickup ... and no patience': two items, no comma."),
            (2, "concision", "style", "Which choice makes the truck seem most like a living creature? (Choose NO CHANGE if the "
             "portion marked [2] is best as written.)",
             [NC,
              "moved a little and then stopped",
              "went forward, made a noise, and stalled",
              "did not go very far before the engine quit"], 0,
             ["Correct. Animals leap, cough, and die, and the reader sees the truck do all three.",
              "This tells what happened in the plainest words.",
              "'Made a noise' and 'stalled' are said of machines.",
              "'The engine quit' reports a fault in a machine."],
             "Look at the verbs. In one choice every verb could be said of an animal."),
            (3, "rhetorical_synthesis", "effect", "If the writer were to delete the sentence just before the point marked [3] (\"Ray studied the "
             "feed mill as though he might buy it.\"), the paragraph would primarily lose:",
             ["an explanation of why Ray had chosen that lot.",
              "a sign that Ray did not know how to drive the truck.",
              "proof that the lesson was taking too long.",
              "a humorous sign that Ray was trying hard not to comment."], 3,
             ["The lot was chosen because it was empty; the sentence does not explain that.",
              "Ray owns the truck and is teaching the narrator to drive it.",
              "The sentence says nothing about time.",
              "Correct. A man with 'no patience' is looking very hard at something else, and 'Take your "
              "time' follows."],
             "Nobody studies a feed mill like that. The sentence shows, without saying so, that Ray is "
             "holding his tongue."),
            (4, "transitions", "transition", None,
             [NC, "In other words,", "Somewhere along the way, though,", "Therefore,"], 2,
             ["Beginning to listen is not an example of a trembling leg.",
              "The sentence does not say the same thing again.",
              "Correct. The leg was getting worse, yet something had begun to go right: a contrast.",
              "The trembling did not cause the narrator to stop reciting."],
             "One sentence is bad news and the next is good; the link has to turn from one to the other."),
            (5, "verb_tense", "tense", None,
             [NC, "dropped", "will drop", "is dropping"], 1,
             ["The story is told in the past; 'drops' is present.",
              "Correct. 'Dropped' matches 'pushed back' and 'held.'",
              "'Will drop' is future; this has already happened.",
              "'Is dropping' is present; the story is told in the past."],
             "'The pedal pushed back ... and the engine's voice dropped': two past-tense verbs for one moment."),
            (6, "rhetorical_synthesis", "new-paragraph", "At the point marked [6], the writer is considering starting a new paragraph. Should the "
             "writer start one there?",
             ["Yes, because the story moves there to another day and another place.",
              "Yes, because Ray stops being a character in the story at that point.",
              "No, because the sentences after the point describe the same afternoon.",
              "No, because the next sentence explains why the truck rolled forward."], 0,
             ["Correct. 'Two weeks later' and 'into town' leave the empty lot behind.",
              "Ray is in the truck on the hill, and he speaks at the end.",
              "The sentences after the point take place two weeks later.",
              "The next sentence is about a drive into town."],
             "In a story, a jump in time or place is a natural place for a new paragraph."),
            (7, "concision", "precise", "Which word is the most precise choice for the portion marked [7]? (Choose NO CHANGE if it is "
             "best as written.)",
             [NC, "completed", "stuffed", "filled"], 3,
             ["A person fulfills a promise or a wish; a windshield does not fulfill a mirror.",
              "To complete something is to finish it or to supply its last part.",
              "To stuff something is to pack it tightly by force.",
              "Correct. The windshield took up the whole of the mirror; it filled it."],
             "All four words have to do with making something full; only one is used of what can be seen in "
             "a mirror."),
            (8, "rhetorical_synthesis", "link", "Which choice most effectively links the scene in the empty lot with the scene on the hill? "
             "(Choose NO CHANGE if the portion marked [8] is best as written.)",
             [NC,
              "Carver Street is the steepest street in town and is often icy in March.",
              "Buses in our town run every twenty minutes, even on Saturdays.",
              "I wondered what my mother was doing at that moment."], 0,
             ["Correct. It names both places and says what one has to do with the other.",
              "This describes the hill and leaves the lot out.",
              "The bus is part of the scene on the hill only.",
              "This leads away from both scenes."],
             "The question names two scenes, so the right choice has to mention both."),
            (9, "modifiers", "dangling-modifier", None,
             [NC,
              "I let the pedal come up slowly",
              "my foot let the pedal up slowly",
              "the truck began to move slowly"], 1,
             ["As written, the sentence says that the pedal was listening.",
              "Correct. The narrator was the one listening, so 'I' must follow the opening phrase.",
              "A foot cannot listen.",
              "As written here, the sentence would say that the truck was listening."],
             "Who was listening for the change in the engine? That person must come right after the comma."),
            (10, "usage_idioms", "double-negative", None,
             [NC, "not anything", "anything", "hardly nothing"], 2,
             ["'Did not' and 'nothing' are two negatives where one is meant.",
              "'Did not' and 'not anything' are two negatives.",
              "Correct. 'Did not say anything' has one negative.",
              "'Did not,' 'hardly' and 'nothing' pile up three negatives."],
             "One 'not' is enough: he did not say anything."),
        ],
    },
    {
        "id": "page-turner", "genre": "narrative", "title": "The Page Turner", "difficulty": "medium",
        "paragraphs": [
            "[1: Nobody goes to a concert to watch the page turner.] I was fourteen when I became one, for a "
            "single night, because the regular one had sprained her wrist. Mr. Abruzzi, the pianist, needed a "
            "replacement by seven o'clock, and my piano teacher, [2: whom owed him a favor], sent me.",
            "(1) He gave me three rules while he buttoned his cuffs. (2) Stand when he nodded. (3) Turn from "
            "the top corner, so that my arm would not cross the music. (4) I wrote all three on the back of my "
            "hand. (5) Never breathe on the page. (6) None of it sounded difficult, and he seemed sorry to hear "
            "me say so.",
            "The first half went by without trouble. Then, in the slow movement, Mr. Abruzzi nodded, I turned, "
            "and two pages went over together. We were looking at music that the hall would not hear for "
            "another minute. [3] He played on. He kept his eyes on the wrong [4: page. While] I worked a damp "
            "thumb between the sheets. When the right page came back, Mr. Lund, the cellist, [5: glances] at me "
            "once and then at his strings.",
            "Afterward I found Mr. Abruzzi talking with Mr. Lund, and I told [6: him] that I was sorry. \"For "
            "what?\" he said. \"[7: Your contribution to this evening was a truly magical one!]\" It took me "
            "[8: years] to understand that this was praise.",
            "I have been to many concerts since then. I look first for the person on the left side of the piano "
            "bench, sitting very straight. When the pages go over cleanly, nobody claps. [9: Most of the people "
            "around me are looking at their programs.]",
        ],
        "questions": [
            (1, "rhetorical_synthesis", "introduction", "Which choice most effectively introduces the subject of the essay? (Choose NO CHANGE if the "
             "portion marked [1] is best as written.)",
             [NC,
              "Pianos have eighty-eight keys, and most pieces do not use all of them.",
              "My piano teacher lived two streets away from us.",
              "Seven o'clock is a common time for a concert to begin."], 0,
             ["Correct. It names the job that the essay is about and the reason why it is worth an essay: "
              "no one notices it.",
              "The essay is not about the piano's keys.",
              "The teacher only sends the narrator to the concert.",
              "The time of the concert is a detail."],
             "The next sentence says 'I became one.' 'One' has to be a page turner."),
            (2, "pronouns", "who-whom", None,
             [NC,
              "which owed him a favor",
              "who owed him a favor",
              "he was owed a favor"], 2,
             ["'Whom' is an object form, but the word is the subject of 'owed.'",
              "'Which' refers to things; the teacher is a person.",
              "Correct. 'Who' is the subject of 'owed.'",
              "This starts a new sentence in the middle of another, and it turns the favor around."],
             "Try 'she owed him a favor,' not 'her owed him a favor': a subject form is needed, and that is "
             "'who.'"),
            (3, "rhetorical_synthesis", "effect", "If the writer were to delete the sentence just before the point marked [3] (\"We were looking "
             "at music that the hall would not hear for another minute.\"), the paragraph would primarily "
             "lose:",
             ["a description of what the audience thought of the music.",
              "a clear sense of what the mistake meant for the player.",
              "an explanation of why the two pages had stuck together.",
              "a reason for the audience to feel sorry for the narrator."], 1,
             ["The audience does not know that anything has happened.",
              "Correct. A reader who has never turned pages learns here that the pianist now has the wrong "
              "notes in front of him.",
              "The sentence tells the result of the mistake, not its cause.",
              "The audience cannot see the page."],
             "Without it the reader knows only that two pages turned. With it the reader knows why that "
             "matters."),
            (4, "sentence_boundaries", "fragment", None,
             [NC, "page; while", "page while", "page, and while"], 2,
             ["'While I worked a damp thumb between the sheets' cannot stand alone as a sentence.",
              "A semicolon needs a complete sentence after it.",
              "Correct. The 'while' clause belongs to the sentence before it.",
              "After 'and while ...' the reader waits for a main clause that never comes."],
             "A clause that begins with 'while' needs a main clause to lean on."),
            (5, "verb_tense", "tense", None,
             [NC, "glanced", "will glance", "has glanced"], 1,
             ["The story is told in the past; 'glances' is present.",
              "Correct. 'Glanced' matches 'came back.'",
              "'Will glance' is future; the concert is long over.",
              "'Has glanced' reaches to the present; the concert is long over."],
             "'When the right page came back' puts the moment in the past, and so must the next verb."),
            (6, "pronoun_antecedent", "ambiguous", None,
             [NC, "himself", "them", "Mr. Abruzzi"], 3,
             ["'Him' could be either of the two men.",
              "'Himself' cannot be used when the subject is 'I.'",
              "'Them' is clear about who was told, but the answer that follows comes from one man and makes "
              "sense only if the apology was made to him.",
              "Correct. It leaves no doubt about which man the narrator spoke to."],
             "Two men are standing there. Name the one you mean."),
            (7, "concision", "tone", "Which choice best fits the dry, unfussy way in which Mr. Abruzzi behaves in the essay? "
             "(Choose NO CHANGE if the portion marked [7] is best as written.)",
             [NC,
              "Hey, no worries, kid, stuff happens!",
              "The error, though regrettable, was remedied with admirable dispatch.",
              "You fixed it before the loud part."], 3,
             ["A man who gives three short rules and plays on without a word would not say 'truly magical.'",
              "'Hey, no worries, kid' is breezier than anything else about him.",
              "This is dry, but it is a speech; he uses as few words as he can.",
              "Correct. It is short, exact, and kind only if you listen closely, which is why it took so "
              "long to understand."],
             "Use what the essay has shown you of him: short rules, no fuss, no visible worry."),
            (8, "concision", "concision", None,
             [NC,
              "years, which is a long time,",
              "a number of years in time",
              "several years of time passing"], 0,
             ["Correct. One word says how long it took.",
              "The reader knows that years are a long time.",
              "'In time' adds nothing to 'years.'",
              "'Of time passing' adds nothing to 'years.'"],
             "When a word is enough, stop."),
            (9, "rhetorical_synthesis", "conclusion", "Which choice ends the essay by showing that the narrator still respects an unnoticed job? "
             "(Choose NO CHANGE if the portion marked [9] is best as written.)",
             [NC,
              "The best seats are the ones near the front, on the left.",
              "I do, but softly.",
              "I have never learned to play the slow movement myself."], 2,
             ["This is about the audience, not about what the narrator feels.",
              "This is advice about seats.",
              "Correct. Among people who notice nothing, the narrator quietly thanks the page turner.",
              "This is about the narrator's playing, not about the page turner."],
             "The first sentence said that nobody watches the page turner; the last shows that someone does."),
            (10, "rhetorical_synthesis", "placement", "For the sake of logic and cohesion, Sentence 4 of the second paragraph should be placed:",
             ["where it is now.", "before Sentence 1.", "after Sentence 1.", "after Sentence 5."], 3,
             ["Where it is, only two of the rules have been given.",
              "'All three' would come before the reader knew that there were any rules.",
              "The rules would be written down before they had been given.",
              "Correct. The third rule is in Sentence 5, so 'all three' can come only after it."],
             "Count the rules. The narrator cannot write down all three until there are three."),
        ],
    },
]
