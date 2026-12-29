"""Seven more ACT-length passage sets (v3.21), in the shape of passages_long_sets.py and
passages_long_paired.py. They ask the question forms that ACT lists for its Reading
section and the first fifteen sets did not have: who tells the story and where that
changes, sweeping statements, connotation and figures of speech, the order of events,
claims, objections and evidence, fact and opinion, and how two passages are built.

Two sets have ``"tables"``, a list of (caption, headers, rows) shown under the passage.
The facts are in docs/fact-checks/v321-act-texts.md; the stories are invented.
"""

PASSAGES2 = [
    {
        "id": "quarry-road", "genre": "literary", "difficulty": "hard",
        "title": "The New People on Quarry Road",
        "paragraphs": [
            "Everyone in Pell Harbor knew that people from away did not last. They came in June, "
            "painted a porch, said the word “quiet” as if they had invented it, and were gone before "
            "the pipes froze. We had seen it happen four times on Quarry Road alone. So when the "
            "Lindqvists moved into the old net loft in September, with a piano and no snow shovel, we "
            "gave them until Thanksgiving. It was not unkindness, as we saw it. It was arithmetic.",

            "There were eleven of us at the Pell Harbor school that year, first grade through eighth, "
            "and we kept track. We noted that Mr. Lindqvist stacked his firewood outdoors with the bark "
            "side down, so that every stick held the rain. We noted that he waved at trucks before he "
            "knew whose they were. We noted that they put a candle in the window, though it was only "
            "October. We noted that his daughter, Signe, wore shoes with buckles, and that she answered "
            "questions nobody had asked her. We did not tease her, exactly. We only stopped talking "
            "when she sat down, the way birds stop when a cat comes into a yard.",

            "Thanksgiving came, and the Lindqvists were still there, so we moved the date to New "
            "Year's. In December the road iced over, and for nine days the plow could not get past the "
            "quarry. We watched their chimney from the schoolyard and reported each morning that there "
            "was smoke. The first graders were allowed to look first, because they could be trusted to "
            "say what they saw. Nobody said that we were worried. We said that it was interesting.",

            "In January there was a morning with no smoke. Somebody said that they had finally gone. "
            "Somebody else said that you could not blame them. We agreed about it, as we agreed about "
            "everything, and went in and did our fractions. The radiator knocked. Miss Hale said that "
            "snow was expected by dark, and nobody asked a question.",

            "I have been saying “we,” and for most of this story it is the right word. But it was I who "
            "walked up Quarry Road that afternoon, alone, and I have never told the others. It is most "
            "of two miles, uphill, and the wind comes off the harbor with nothing to stop it. I was "
            "twelve. I told myself that I wanted to see an empty house. What I saw, through the loft's "
            "one clear window, was Signe at the piano in her coat, and her father on his knees before a "
            "cold stove, feeding it wood that hissed and would not catch. On the windowsill they had "
            "set their shoes to dry, a row of teeth with buckles.",

            "I could have knocked. I stood there until my eyelashes froze, and then I went home, took "
            "our wheelbarrow, and filled it with split oak from the back of the shed, where it was "
            "driest. It took three trips. On the last one it was dark, and I could hear the piano, very "
            "slow, with wrong notes, as if her fingers would not bend. I stacked the wood against their "
            "door with the bark side up, every stick, so that he would see how it was done. Nobody saw "
            "me, or I thought that nobody did. The next morning there was smoke, and we reported it.",

            "Signe Lindqvist is my sister-in-law now. She has lived in Pell Harbor for forty-four "
            "years, which is longer than most of the eleven of us managed. Her father is buried there, "
            "on the hill, among people whose names are on the street signs. I live three hundred miles "
            "inland, in a city where people say “quiet” when they mean “slow.” When I visit, she plays "
            "the piano after supper, the same one, a little flat from the salt air. Last winter she "
            "stopped in the middle of a hymn. “Bark side up,” she said, not looking at me. “Every "
            "stick.” Then she found her place and went on.",
        ],
        "questions": [
            ("main_idea",
             "The passage mainly explores which of the following themes?",
             ["How newcomers must give up their old habits before a small town will accept them",
              "How a group's shared opinion can hide what one of its members feels and does",
              "How children understand a hard winter better than their parents do",
              "How friendships made in childhood tend to fade when people move away"],
             1,
             ["The Lindqvists keep their piano and their buckles; what changes is how the narrator sees them.",
              "Correct. “We” predict, watch, and agree; “I” walk up the road with a wheelbarrow and tell no "
              "one.",
              "The children know about firewood, but the passage does not set their understanding against "
              "their parents'.",
              "The last paragraph shows a tie that has lasted for more than forty years."],
             "The turn from “we” to “I” is the center of the story: what the group says is one thing, and "
             "what the narrator does is another."),
            ("narrator",
             "The passage is told from the point of view of a narrator who:",
             ["describes the events of a winter while they are still going on",
              "belongs to the Lindqvist family and remembers a first year in town",
              "stands outside the story and knows what each character thinks",
              "is an adult looking back on a winter of childhood"],
             3,
             ["The last paragraph is set forty-four years later, so the winter is long past.",
              "The narrator watched the Lindqvists from outside; Signe became a sister-in-law only later.",
              "The narrator is one of the eleven schoolchildren and has to guess what others know.",
              "Correct. “I was twelve,” the narrator says, and then describes visits made many years afterward."],
             "“That year,” “I was twelve,” and “now” show a grown person telling the story of a child."),
            ("pov_shift",
             "At the beginning of paragraph 5, the point of view from which the passage is told shifts from "
             "that of:",
             ["a group of children to that of one member of the group",
              "one child to that of the whole school",
              "the children of the town to that of Signe Lindqvist",
              "a character in the story to that of someone outside it"],
             0,
             ["Correct. The narrator says so: “I have been saying ‘we,’” but “it was I who walked up Quarry "
              "Road.”",
              "This reverses the shift; the whole school speaks first.",
              "Signe is seen through a window; her thoughts are not given.",
              "The narrator stays inside the story and only stops speaking for the others."],
             "Follow the pronouns: “we” in the first four paragraphs, “I” from the fifth."),
            ("pov_shift",
             "The change from “we” to “I” in paragraph 5 mainly allows the narrator to:",
             ["blame the other children for the way in which they had treated Signe",
              "show that the other children had lost interest in the Lindqvists",
              "admit to an act that the other children never knew about",
              "explain why the Lindqvists had chosen to live in Pell Harbor"],
             2,
             ["The narrator includes himself or herself in the silence around Signe and accuses no one.",
              "The group is still watching the chimney the next morning and reports the smoke.",
              "Correct. “I have never told the others,” the narrator says, and then describes the three "
              "trips with the wheelbarrow.",
              "No reason for the family's move is given."],
             "Only “I” can confess: the group could not tell this part of the story, because it did not "
             "know it."),
            ("generalization",
             "The belief in paragraph 1 that “people from away did not last” is best described as:",
             ["a fact that the rest of the passage confirms",
              "a sweeping rule drawn from a few earlier cases",
              "a warning that the adults of the town gave to the Lindqvists",
              "a joke that the children knew to be untrue"],
             1,
             ["Signe has stayed for forty-four years.",
              "Correct. The proof offered is that it had happened “four times on Quarry Road alone,” and "
              "the Lindqvists do not fit it.",
              "No one says it to the Lindqvists.",
              "The children believe it firmly enough to set a date."],
             "When “everyone” is said to know something, look for the evidence. Here it is four families."),
            ("sequence",
             "Which of the following events happened first?",
             ["The narrator took oak from the back of the family's shed.",
              "For nine days the plow could not get past the quarry.",
              "Signe's father tried to light the stove with wet wood.",
              "The children changed their prediction to New Year's."],
             3,
             ["This was in January, after the narrator had seen the cold stove.",
              "This was in December, after the prediction had been changed.",
              "This was in January, on the day with no smoke.",
              "Correct. When Thanksgiving passed, they “moved the date to New Year's,” before the ice of "
              "December."],
             "Put the months beside the events: Thanksgiving, December, then January."),
            ("connotation",
             "Which of the following words, as it is used in the passage, most clearly carries a note of "
             "disapproval?",
             ["“invented” (paragraph 1)",
              "“reported” (paragraph 3)",
              "“driest” (paragraph 6)",
              "“longer” (paragraph 7)"],
             0,
             ["Correct. The summer people say “quiet” “as if they had invented it”: the word makes fun of "
              "how proud they are of noticing it.",
              "The children only say what they have seen: smoke.",
              "This describes the best wood in the shed.",
              "This compares two lengths of time and judges no one."],
             "Ask which word would sting the person it is used about."),
            ("figurative",
             "Which of the following phrases from the passage is used more figuratively than literally?",
             ["“split oak” (paragraph 6)",
              "“one clear window” (paragraph 5)",
              "“a row of teeth” (paragraph 5)",
              "“a cold stove” (paragraph 5)"],
             2,
             ["This is real firewood.",
              "This is a pane that the narrator can see through.",
              "Correct. The things on the windowsill are shoes; the phrase says what they looked like.",
              "The fire has gone out, so the stove is cold in the plain sense."],
             "Only one of the phrases names something that is not there."),
            ("inference",
             "It can reasonably be inferred from the last paragraph that Signe:",
             ["still blames the narrator for the silence of the other children",
              "believes that her father had cut the oak himself",
              "wishes that she had moved to a city as the narrator did",
              "has known for some time who left the wood at the door"],
             3,
             ["She speaks quietly in the middle of a hymn and goes on playing; nothing in it sounds like blame.",
              "“Every stick” repeats how the narrator stacked the wood, so she knows that it did not come "
              "from her father.",
              "She has stayed for forty-four years, and no regret is mentioned.",
              "Correct. She names the one detail that only the person who stacked the wood would recognize."],
             "Compare her words with paragraph 6: “with the bark side up, every stick.”"),
        ],
    },
    {
        "id": "weigh-off", "genre": "literary", "difficulty": "medium",
        "title": "The Weigh-Off",
        "paragraphs": [
            "Dorothy Pruitt had grown giant pumpkins for twenty-six years, and in that time she had "
            "formed an opinion of everyone who tried to help her. Husbands overwatered. Neighbors gave "
            "advice. As for children, it was her settled view that no one born after about 1995 could "
            "wait for anything, and she saw no reason to make an exception for her grandson, who had "
            "been sent to her for the summer with a telephone and one pair of shoes.",

            "She put Eli on the night watch mostly to keep him out of the vines. In August a pumpkin "
            "that size could put on thirty pounds in a day, and it could split if the sun got to its "
            "skin or if the soil went from dry to wet too fast. Somebody had to check the shade cloth "
            "at ten at night and the soil at six in the morning. She showed him how to lay the hose so "
            "that the water reached the roots and not the leaves, and she showed him once. Dorothy "
            "expected the arrangement to last until the weekend.",

            "It lasted. She would wake at ten and hear the screen door, and when she came down in the "
            "morning there would be a line in the notebook by the sink: Soil ok. Cloth ok. 118 in. "
            "around. He had begun, without being told, to measure it. By the third week the pencil had "
            "worn down, and he had brought his own. She corrected his spelling of “circumference” and "
            "said nothing else. In her experience, praise made people careless.",

            "On the last Saturday in September they rolled it onto a pallet and strapped it to the bed "
            "of the truck. It was the best she had ever grown, long in the shoulder, sound all the way "
            "under, the color of a school bus. Driving to the fairground at nine miles an hour, Dorothy "
            "allowed herself to think the number that she had been thinking all month. She looked "
            "across at Eli. He was watching the road with no expression at all, and she decided, with "
            "some disappointment, that he was bored.",

            "Eli was trying not to be sick. He had checked the straps twice and wanted to check them "
            "again, but his grandmother would have said that straps did not get tighter from being "
            "looked at. For weeks he had known something that he had not told her. In the back of her "
            "own seed catalog there was a table that turned inches into pounds, and according to the "
            "table the pumpkin would come in at about 1,140. That was not going to be enough. He had "
            "measured again, hoping that he had read the tape wrong. Rudy Vance's was over 1,200; "
            "everybody at the feed store said so. Eli had kept this to himself because each morning, "
            "when she read the notebook, his grandmother hummed.",

            "The scale said 1,138. Rudy Vance's said 1,226. The man with the microphone read both "
            "numbers twice. There was clapping, and there was a ribbon, and then came the part that Eli "
            "had been dreading, when he had to look at her. She was studying the red numbers with her "
            "head on one side, the way she studied a leaf.",

            "“Well,” she said. “I suppose you had the tables out. What did you make it?”",

            "“Eleven forty,” he said.",

            "“Since when?”",

            "“August.” He waited for her to be angry. It seemed to him that a person who had been let "
            "hope for a month, for nothing, had a right to be.",

            "“August,” said his grandmother. She took out the notebook, which he had not known she "
            "carried, and turned past his columns of figures to a clean page at the back. Across the "
            "top she wrote the name of a seed, and next year's date, and under that, after a moment, "
            "two sets of initials. “That's a long time to sit on a thing,” she said. “I couldn't have "
            "done it.”",
        ],
        "questions": [
            ("main_idea",
             "Which of the following statements best describes the passage as a whole?",
             ["A boy persuades his grandmother to give up a contest that she cannot win.",
              "A grower loses a contest because her grandson has not watched the crop closely.",
              "A grandmother who thinks that young people cannot wait finds that her grandson can.",
              "A grandmother teaches her grandson that hard work matters more than a prize."],
             2,
             ["She plans next year's entry at the end, and he has not tried to talk her out of anything.",
              "He checked the cloth every night and the soil every morning; the pumpkin was sound, only smaller than another.",
              "Correct. The passage begins with her “settled view” and ends with “I couldn't have done it.”",
              "No such lesson is stated, and it is she who learns something."],
             "Set the first paragraph beside the last line: the opinion that she starts with is the one "
             "that she gives up."),
            ("detail",
             "According to the passage, Dorothy gave Eli the job of checking the pumpkin at night mostly in "
             "order to:",
             ["keep him away from the vines",
              "teach him to measure a growing pumpkin",
              "find out how long he could stay awake",
              "save herself from getting up at six"],
             0,
             ["Correct. Paragraph 2 says she did it “mostly to keep him out of the vines.”",
              "He began to measure “without being told.”",
              "She expects him to give up by the weekend, but that is not why she chose the job.",
              "She still comes down each morning and reads the notebook."],
             "The reason is given in the first sentence of paragraph 2."),
            ("narrator",
             "The passage is told from the point of view of a narrator who:",
             ["is outside the story and reports only what can be seen and heard",
              "is Eli, looking back on a summer of his childhood",
              "is Dorothy, describing her grandson as she saw him that year",
              "is outside the story and reports the thoughts of two characters in turn"],
             3,
             ["We are told what Dorothy thinks in the truck and what Eli is dreading; neither can be seen "
              "or heard.",
              "Eli is called “he,” and paragraphs 1 to 4 give thoughts that he could not know.",
              "Dorothy is called “she,” and paragraph 5 gives thoughts that she could not know.",
              "Correct. The first four paragraphs give Dorothy's thoughts, and the rest give Eli's."],
             "The narrator says “she” and “he” but knows what each of them is thinking."),
            ("pov_shift",
             "At the beginning of paragraph 5, the point of view from which the passage is told shifts from "
             "that of:",
             ["Eli to that of his grandmother",
              "Dorothy to that of her grandson",
              "Dorothy to that of Rudy Vance",
              "Eli to that of a stranger at the fair"],
             1,
             ["This is the right pair in the wrong order.",
              "Correct. Paragraph 4 ends with what Dorothy “decided,” and paragraph 5 opens with what Eli "
              "was feeling at the same moment.",
              "Rudy Vance is only mentioned; his thoughts are never given.",
              "No stranger's thoughts are given."],
             "Paragraph 4 ends inside Dorothy's head; paragraph 5 begins inside Eli's."),
            ("pov_shift",
             "The shift in point of view at paragraph 5 mainly helps the reader see that:",
             ["Eli no longer cares what becomes of the pumpkin",
              "Dorothy has known the weight of the pumpkin all along",
              "Dorothy has misunderstood Eli's silence in the truck",
              "Eli would be glad to see Rudy Vance win the ribbon"],
             2,
             ["He has checked the straps twice and feels sick with worry.",
              "She has been hoping; at the scale she asks what he had made it.",
              "Correct. She decides that he is bored, and the next sentence says that he “was trying not to "
              "be sick.”",
              "He is dreading his grandmother's disappointment."],
             "The same silence is described twice, first from outside and then from inside."),
            ("generalization",
             "In paragraph 1, Dorothy implies that people born after about 1995 are all:",
             ["impatient",
              "careless",
              "talkative",
              "timid"],
             0,
             ["Correct. Her “settled view” is that none of them “could wait for anything.”",
              "She thinks of carelessness later, as something that praise causes in anyone.",
              "It is neighbors whom she remembers for giving advice.",
              "Nothing in the paragraph suggests that she finds them fearful."],
             "“No one born after about 1995” takes in millions of people; “could wait for anything” says "
             "what she thinks of them."),
            ("contrast",
             "Based on the passage, compared with Dorothy on the drive to the fairground, Eli is:",
             ["more confident that they will win",
              "less hopeful about the result",
              "less careful of the pumpkin",
              "more eager to get there in time"],
             1,
             ["He has worked out that their pumpkin is lighter than Rudy Vance's.",
              "Correct. She lets herself think of the number she hopes for, while he knows that it is “not "
              "going to be enough.”",
              "He has checked the straps twice and wants to check them again.",
              "He is dreading what will happen there."],
             "She is hoping; he has done the arithmetic."),
            ("connotation",
             "Which of the following words from paragraph 4 is used to express praise?",
             ["“strapped”",
              "“sound”",
              "“bored”",
              "“nine”"],
             1,
             ["This says how the pumpkin was held in place.",
              "Correct. “Sound all the way under” means healthy, with no rot or cracks, and it comes in a "
              "list of reasons why this one was her best.",
              "This is what she wrongly thinks of Eli, and it disappoints her.",
              "This gives the speed of the truck."],
             "“Sound” can be a noise or a compliment; the words around it decide which."),
            ("function",
             "The last line of the passage, “I couldn't have done it,” mainly serves to:",
             ["show that Dorothy regrets having entered the contest",
              "suggest that Dorothy does not believe what Eli has told her",
              "hint that Dorothy is too tired to grow another pumpkin",
              "let Dorothy give Eli the praise that she had held back"],
             3,
             ["She has just written down next year's seed.",
              "She repeats “August” and turns to a clean page; she takes him at his word.",
              "She is already planning the next one, with him.",
              "Correct. In August she corrected his spelling and “said nothing else”; now she tells him "
              "that he can do something she cannot."],
             "She thinks that praise makes people careless, so one short sentence from her counts for a "
             "good deal."),
        ],
    },
    {
        "id": "drive-in", "genre": "social", "difficulty": "easy",
        "title": "Movies by Headlight",
        "paragraphs": [
            "In 1932 the neighbors of Richard Hollingshead, in Riverton, New Jersey, had something new "
            "to look at. Hollingshead, whose family owned a chemical company, had nailed a screen to "
            "the trees in his backyard, set a movie projector on the hood of his car, and put a radio "
            "behind the screen for sound. Then he sat and listened, first with the car windows up and "
            "then with the car windows down. He was trying to find out how loud a movie would have to "
            "be for someone sitting behind glass.",

            "What he wanted to know was whether people could enjoy a movie without getting out of their "
            "cars. The trouble was the car in front. Hollingshead put blocks under the wheels of cars "
            "in his driveway until he had worked out how to space a set of ramps so that every driver "
            "could see the screen. He received a patent in May 1933, and three weeks later he opened a "
            "theater near Camden with room for four hundred cars. The whole family was welcome, his "
            "advertisements said, “regardless of how noisy the children are.”",

            "The idea was better than the business. Hollingshead did not make a profit, and he sold the "
            "theater after three years. Sound was a stubborn problem. The speakers were on the screen "
            "tower, so far from the last row that the words arrived late. Not until 1941 did a company "
            "sell a small speaker, with its own volume control, that could be used inside a car. Then "
            "came the Second World War, and gasoline was rationed.",

            "When the war ended, everything that had been against the drive-in was suddenly for it. "
            "Gasoline was easy to buy. Families were growing, and more of them owned cars. Theaters "
            "opened by the hundreds every year. They cost less to build and run than indoor theaters "
            "did, so they could charge less, and they gave people things that an indoor theater could "
            "not. Parents could bring a baby and not worry about who heard it crying. Teenagers on a "
            "first date had a car to themselves. Some owners let children in free and built "
            "playgrounds, so that a family could come early and stay late. At the height of the craze, "
            "about one movie screen in every four in the United States stood in a field.",

            "Then, beginning in the late 1960s, the crowds thinned. Color television gave people a "
            "reason to stay home, and cable television and the videocassette gave them two more. In the "
            "1970s gasoline grew scarce and expensive. Daylight saving time spread, which moved sunset "
            "an hour later, and a theater that needs the dark had to start its movie an hour later too. "
            "Finally there was the land itself. A drive-in needs a large field, and as land prices "
            "rose, the field came to be worth more than the theater. None of these things alone would "
            "have closed very many, but together they closed thousands.",

            "It would be easy to call the drive-in a fad and leave it there. By the late 1980s fewer "
            "than two hundred were still open in the United States and Canada together. But the story "
            "did not stop at that point. Some owners found that people would pay for an evening that "
            "felt like the one their parents had described. When the drive-in in Lexington, Virginia, "
            "closed in 1999, a group of its fans raised the money to buy it and ran it themselves, not "
            "for profit but because they did not want it to be gone.",

            "Nobody goes to a drive-in today for the picture or the sound. Both are better at home. The "
            "screen is dimmer than the one in your pocket, and a good line is sometimes lost under a "
            "passing truck. People go, I think, for the reason that Hollingshead put in his "
            "advertisement. The children can be as noisy as they like, the night air comes in at the "
            "window, and you can be out in a crowd and alone with your family at the same time.",
        ],
        "tables": [
            ("Table 1. Drive-in theaters in the United States", ["Year", "Number open"],
             [["1947", "155"], ["1951", "4,151"], ["2006", "about 500"], ["2013", "389"], ["2019", "305"]]),
        ],
        "questions": [
            ("main_idea",
             "The main idea of the passage is that the drive-in theater:",
             ["failed because its inventor could not solve the problem of sound",
              "rose and fell as American life changed, but has not disappeared",
              "was ruined by color television before it had become popular",
              "is better liked today than it was in the 1950s"],
             1,
             ["Sound was one early problem, and it had been solved by 1941, before the great years.",
              "Correct. The passage goes from the invention to the boom to the decline, and then to the "
              "theaters that remain.",
              "Color television came after the boom, and it was only one of several causes.",
              "The passage says that some people still love drive-ins, but the great years were after the war."],
             "A main idea has to cover the whole passage: beginning, boom, decline, and what is left."),
            ("graphic",
             "According to Table 1, how many drive-in theaters were open in the United States in 2013?",
             ["155",
              "305",
              "389",
              "About 500"],
             2,
             ["This is the number for 1947.",
              "This is the number for 2019.",
              "Correct. The row for 2013 gives 389.",
              "This is the number for 2006."],
             "Find the row for 2013 and read across."),
            ("graphic",
             "According to Table 1, the number of drive-in theaters was greater in the second year than in "
             "the first for which of the following pairs of years?",
             ["1947 and 1951",
              "1951 and 2006",
              "2006 and 2013",
              "2013 and 2019"],
             0,
             ["Correct. The number went from 155 to 4,151.",
              "It went down, from 4,151 to about 500.",
              "It went down, from about 500 to 389.",
              "It went down, from 389 to 305."],
             "Compare each row with the one below it. Only the first pair goes up."),
            ("graphic_text",
             "The first two rows of Table 1 give the best support for which of the following statements in "
             "the passage?",
             ["Hollingshead “sold the theater after three years” (paragraph 3).",
              "“Parents could bring a baby” to a drive-in (paragraph 4).",
              "“Theaters opened by the hundreds every year” (paragraph 4).",
              "“The field came to be worth more than the theater” (paragraph 5)."],
             2,
             ["The table begins in 1947, long after Hollingshead had sold his theater.",
              "The table counts theaters; it does not say who went to them.",
              "Correct. About 4,000 theaters opened in four years, which is roughly a thousand a year.",
              "The table shows no prices, and in these rows the number is rising."],
             "From 155 in 1947 to 4,151 in 1951 is about 4,000 more in four years."),
            ("graphic_text",
             "Paragraph 6 says that by the late 1980s fewer than two hundred drive-ins were open in the "
             "United States and Canada together. Taken with Table 1, this suggests that the number of "
             "drive-ins in the United States:",
             ["fell without a break from 1951 to 2019",
              "stayed about the same from 1951 to the late 1980s",
              "was higher in 2019 than it was in 2006",
              "rose between the late 1980s and 2006"],
             3,
             ["If fewer than two hundred were open in the late 1980s, the count must have risen to reach "
              "about 500 in 2006.",
              "It fell from 4,151 to fewer than two hundred.",
              "The table shows 305 in 2019 and about 500 in 2006.",
              "Correct. Fewer than two hundred in the late 1980s and about 500 in 2006 can only mean that "
              "some opened, or opened again."],
             "Put the number from the passage between two rows of the table: 4,151, then fewer than 200, "
             "then about 500."),
            ("vocab",
             "As it is used in paragraph 3, the word “stubborn” most nearly means:",
             ["difficult to solve",
              "unwilling to listen",
              "proud",
              "slow-moving"],
             0,
             ["Correct. The problem of sound lasted for years before someone found an answer to it.",
              "This is what the word means of a person; a problem cannot listen.",
              "Pride belongs to people, not to problems.",
              "The words arrived late, but the problem itself was not slow."],
             "The next sentences show how long the problem went on, from 1933 to 1941."),
            ("paragraph_point",
             "The main point of paragraph 5 is that drive-ins lost customers because:",
             ["families had grown tired of going out to see movies",
              "several changes had made them less convenient and less profitable",
              "the owners would not spend money on newer movies",
              "the government had closed them to save gasoline"],
             1,
             ["The paragraph is about reasons outside the movies themselves.",
              "Correct. Television, the price of gasoline, later sunsets, and the value of the land are "
              "four such changes.",
              "The movies that owners chose are not mentioned.",
              "Gasoline was scarce, but no one is said to have closed the theaters."],
             "The paragraph is a list of causes, so its main point is the one statement that covers the "
             "whole list."),
            ("contrast",
             "According to the passage, compared with indoor theaters, the drive-ins of the years after the "
             "war were:",
             ["better in picture and in sound",
              "less welcoming to families with babies",
              "less expensive to build and to visit",
              "more often found in large cities"],
             2,
             ["The passage praises other things about drive-ins and says that today both are better at home.",
              "Parents could bring a baby without worrying about the noise.",
              "Correct. Paragraph 4 says that drive-ins cost less to build and run, “so they could charge "
              "less.”",
              "The passage does not say where most of them were."],
             "The comparison is made directly in paragraph 4."),
            ("function",
             "The author most likely describes the blocks in Hollingshead's driveway (paragraph 2) in order to:",
             ["show how he found an answer by trying things out",
              "suggest that his neighbors had thought of the idea first",
              "explain why his theater did not make a profit",
              "prove that no one had shown movies outdoors before"],
             0,
             ["Correct. He moved the blocks “until he had worked out” how to space the ramps.",
              "The neighbors only had something new to look at.",
              "The loss of money comes later and is not blamed on the ramps.",
              "The passage does not say that he was the first to show a movie outdoors."],
             "The detail shows a man testing an idea with what he had at hand."),
        ],
    },
    {
        "id": "surtsey", "genre": "natural", "difficulty": "medium",
        "title": "An Island With a Birthday",
        "paragraphs": [
            "Early on November 14, 1963, the cook of a fishing boat south of Iceland saw dark smoke "
            "rising from the sea. The captain thought that another boat might be on fire and gave "
            "orders to go and look. What the crew found was a volcano. It had been erupting on the sea "
            "floor, 130 meters down, and it had just reached the surface. Within a few days there was "
            "an island where the chart showed open water, and for the next week the explosions hardly "
            "stopped. Icelanders named it Surtsey, after Surtr, a fire giant of Norse myth.",

            "At first nobody could say how long it would last. The young island was a heap of loose ash "
            "and cinders, and the winter storms of the North Atlantic tore at it. Three French "
            "journalists who landed in December stayed for about fifteen minutes before the explosions "
            "persuaded them to leave. Two smaller islands that rose from the sea nearby in the next few "
            "years washed away within months. Surtsey was luckier. By early 1964 it had grown so large "
            "that seawater could no longer reach the vents easily. The explosions gave way to flowing "
            "lava, and the lava cooled into a hard cap over much of the ash. The eruption went on, with "
            "pauses, until June 1967.",

            "To biologists the island was a gift. Here was land on which nothing had ever lived, and "
            "its age was known to the day. On most islands the first plants and animals arrived long "
            "before anyone was there to see them, and the order in which they came has to be worked out "
            "from clues. On Surtsey it could be watched. Iceland made it a nature reserve in 1965, "
            "before the eruption was even over. To this day only a few scientists are permitted to "
            "land, and they check their clothes and bags for seeds, so that whatever comes to Surtsey "
            "comes without human help.",

            "The first flowering plant, a sea rocket, was found on the northern shore in the spring of "
            "1965. Others followed, but arriving was not the same as staying. The ground was sandy and "
            "held little for a plant to live on. Twenty kinds of plants were found on the island at one "
            "time or another in its first twenty years, and only half of them settled. Mosses came in "
            "1967 and lichens in 1970, and they have since spread over much of the island.",

            "What changed the island most was birds. Fulmars and guillemots began to nest there three "
            "years after the eruption ended, and since 1984 there has been a colony of gulls, the most "
            "numerous of all. Puffins, which crowd the older islands nearby, were first found nesting "
            "on Surtsey in 2004. Birds carry seeds. They also leave droppings, which feed the soil. "
            "Plants, in turn, give birds something to build with. Each made the island a better place "
            "for the other, and more kinds of plants were able to live there.",

            "Meanwhile the sea has not stopped working. Surtsey loses about one hectare of its surface "
            "each year. Loose ash goes first, and the lava lasts longer. If the present rate held, most "
            "of the island would be at or below sea level by about 2100. But the core is tougher than "
            "the edges, and one estimate gives the island many centuries more. Other islands in the "
            "same group rose from the sea in the same way several thousand years ago, and they show "
            "what may be in store. They are much smaller than they were, but they are still there.",

            "So two stories are being told on Surtsey, and they run in opposite directions. The island "
            "shrinks, and it fills. A visitor in the summer of 1965 would have had more ground to walk "
            "on, and almost nothing to look at. A visitor today would have half as much ground, and "
            "would have to watch where to step.",
        ],
        "tables": [
            ("Table 1. Area of Surtsey", ["Year", "Area (km²)"],
             [["1965", "2.5"], ["1967", "2.7"], ["2012", "1.3"]]),
            ("Table 2. Kinds of plants on Surtsey", ["Period", "Found so far", "Settled"],
             [["First 20 years", "20", "10"], ["By 2008", "69", "about 30"]]),
        ],
        "questions": [
            ("main_idea",
             "Which of the following best states the main idea of the passage?",
             ["Surtsey will be gone before many plants have had time to settle on it.",
              "Surtsey has gained living things even as it has lost land.",
              "Surtsey was too bare and sandy for plants until people brought better soil.",
              "Surtsey has been kept from washing away by the scientists who study it."],
             1,
             ["About thirty kinds had settled by 2008, and the island may last for centuries.",
              "Correct. The last paragraph says it in one line: “The island shrinks, and it fills.”",
              "People are kept away; it was birds that improved the soil.",
              "It was a cap of lava that saved the island, not its visitors."],
             "The passage tells two stories, and a statement of its main idea has to include both."),
            ("graphic",
             "According to Table 1, the area of Surtsey in 2012 was about:",
             ["one quarter of its area in 1967",
              "the same as its area in 1965",
              "twice its area in 1967",
              "half of its area in 1967"],
             3,
             ["A quarter of 2.7 square kilometers would be about 0.7.",
              "In 1965 the area was 2.5 square kilometers, almost twice as large.",
              "Twice 2.7 would be 5.4; the island grew smaller, not larger.",
              "Correct. Half of 2.7 is 1.35, and the table gives 1.3."],
             "Compare 1.3 with 2.7: a little less than half."),
            ("graphic",
             "Based on Table 2, between the end of the first twenty years and 2008, the number of kinds of "
             "plants that had settled on Surtsey:",
             ["roughly tripled",
              "roughly doubled",
              "stayed about the same",
              "fell by about half"],
             0,
             ["Correct. It went from 10 to about 30.",
              "Doubling would have brought it to 20, which is the number that had been found, not settled.",
              "It grew from 10 to about 30.",
              "Half as many settled as were found in the first twenty years; the number did not fall."],
             "Read down the “Settled” column: 10, then about 30."),
            ("graphic_text",
             "Which statement from the passage do Tables 1 and 2, taken together, best support?",
             ["“Only a few scientists are permitted to land” (paragraph 3)",
              "“Birds carry seeds” (paragraph 5)",
              "“The island shrinks, and it fills” (paragraph 7)",
              "“The lava lasts longer” (paragraph 6)"],
             2,
             ["Neither table says who may visit.",
              "Table 2 counts plants but does not say how they came.",
              "Correct. Table 1 shows the area falling after 1967, and Table 2 shows the number of plants "
              "rising.",
              "Table 1 gives the area of the whole island and does not tell ash from lava."],
             "Each table shows one half of the statement."),
            ("graphic_text",
             "Which of the following, if added to Table 2, would best help a reader test the claim in "
             "paragraph 5 that birds changed the island?",
             ["The number of kinds of plants found just before and just after the gulls formed their colony",
              "The number of kinds of plants found on the mainland of Iceland in each period",
              "The height of the island above the sea at the end of each period",
              "The names of the scientists who counted the plants in each period"],
             0,
             ["Correct. If birds made the difference, the number should climb faster once the gulls had come.",
              "The mainland had birds and plants all along, so its numbers would not show what the gulls "
              "did on Surtsey.",
              "The height bears on how long the island will last, not on its plants.",
              "Who did the counting does not show why the count changed."],
             "To test a cause, compare the time before it with the time after it."),
            ("vocab",
             "As it is used in paragraph 4, the word “settled” most nearly means:",
             ["reached an agreement",
              "sank to the bottom",
              "became calm",
              "took hold and stayed"],
             3,
             ["This is what the word means of people in a dispute.",
              "This is what the word means of sand in water.",
              "This is what the word means of a crowd or a stomach.",
              "Correct. “Arriving was not the same as staying,” and only half of the plants stayed."],
             "The sentence before sets “arriving” against “staying”; “settled” goes with “staying.”"),
            ("contrast",
             "Based on the passage, compared with the loose ash of Surtsey, the lava is:",
             ["easier for new plants to grow on",
              "more slowly worn away by the sea",
              "older, since it came out of the volcano first",
              "less useful in keeping the island above water"],
             1,
             ["The passage does not compare how well plants grow on the two.",
              "Correct. “Loose ash goes first, and the lava lasts longer.”",
              "The ash came first; the lava flowed later and covered it.",
              "The hard cap of lava is what kept the island from washing away."],
             "Paragraph 2 calls the lava “a hard cap,” and paragraph 6 says that it outlasts the ash."),
            ("paragraph_point",
             "The main point of paragraph 5 is that:",
             ["gulls were the first birds to nest on Surtsey",
              "birds and plants have helped each other on Surtsey",
              "plants grow only where birds have built their nests",
              "birds have done the plants of Surtsey more harm than good"],
             1,
             ["Fulmars and guillemots nested there first, and the order is only a detail.",
              "Correct. Birds bring seeds and feed the soil, plants give birds something to build with, and "
              "“each made the island a better place for the other.”",
              "The first plants came years before the first nests.",
              "The paragraph lists what the birds have done for the plants."],
             "The sentence that begins “Each made the island” gathers up the whole paragraph."),
            ("function",
             "The author mentions the two smaller islands that “washed away within months” (paragraph 2) "
             "mainly to:",
             ["explain where the first plants on Surtsey had come from",
              "show that the sea near Iceland is too rough for fishing boats",
              "show that Surtsey might easily have disappeared as well",
              "suggest that a new island will soon rise in the same place"],
             2,
             ["Nothing is said to have grown on them.",
              "A fishing boat discovered the eruption; the danger to boats is not the point.",
              "Correct. “Surtsey was luckier,” the next sentence says: the others show what could have "
              "happened to it.",
              "The passage makes no such prediction."],
             "The paragraph opens with a doubt about how long the island would last, and the lost islands "
             "show that the doubt was reasonable."),
        ],
    },
    {
        "id": "read-to-me", "genre": "humanities", "difficulty": "hard",
        "title": "Read to Me",
        "paragraphs": [
            "When I was nine, I was dismissed. I had learned to read, and so my father, who had read to "
            "me every night of my life, closed the book, congratulated me, and turned off the lamp. It "
            "was meant as a graduation, and I was proud of it for about a week. Nobody meant any harm "
            "by it. It is what families do. I want to argue that it is a mistake, and not only where "
            "children are concerned.",

            "The usual view is that being read to is a training wheel, something to be taken off as "
            "soon as we can manage without it. We do not think of other pleasures this way. No one says "
            "that a person who can play the piano has no further use for concerts. Nor do we tell "
            "someone who has learned to cook that dinner at a friend's table is now beneath him. "
            "Listening is not a lesser form of reading. It is a different thing to do with a book, and "
            "it deserves a place in a grown person's week.",

            "There were workers who knew this. In 1865, cigar makers in Cuba began to hire a reader, "
            "called a lector, to read to them while they rolled tobacco. He read them newspapers, and "
            "he read them books. The custom crossed to Tampa, Florida, where it lasted until 1931, and "
            "in Cuba it goes on still. These were grown men and women, and no one gave them the lector "
            "as a favor. They paid him themselves. A story is a small thing to set against a long day "
            "at a bench, and they set it there anyway. People do not go on paying, week after week, for "
            "a thing that does them no good.",

            "There are fair things to be said against me. A voice is slow; most of us can read a page "
            "to ourselves in less time than it takes to hear it. A listener cannot easily go back. And "
            "for anyone who has to study a text line by line, the eye will always beat the ear. I grant "
            "all of this. But slowness is only a fault if you are in a hurry, and I have never heard "
            "anyone boast of how quickly he got through a song. The same is true of a walk, a long "
            "dinner, and a talk with anyone worth talking to.",

            "The weaker objection is that nobody has the time. I am told that “families don't sit down "
            "together anymore.” All families? Mine does, more or less, at the sink. One of us washes, "
            "one of us dries, and one of us reads, and in this way we have got through three long "
            "novels and a history of salt, ten minutes at a time. The salt was my brother's choice, and "
            "he has been forgiven. We are not an unusual family, except about salt.",

            "What a reader gives you, besides the book, is attention. When my father read, he gave the "
            "villains the voice of our dentist. I heard where he slowed down. I heard which sentences "
            "he liked well enough to read twice. No quantity of silent reading would have told me that, "
            "about him or about the sentences, and I still cannot see certain pages without hearing "
            "where he took a breath. He has been dead for eleven years. I can still tell you how he "
            "read the word “harbor,” as if he were lowering it into the water.",

            "So I ask you to try it for a week. Choose something with short chapters. Read badly; it "
            "does not matter. Let the dishes wait if they must, though in our house they never have to. "
            "You will feel foolish for about a page. Then someone who has been drying the same plate "
            "for some time will put it down, and stand there holding the towel, and you will understand "
            "why the cigar makers paid.",
        ],
        "questions": [
            ("claim",
             "What is the central claim of the passage?",
             ["Being read to is worth doing at any age.",
              "Children should be read to until they are about nine.",
              "Hearing a book is a better way to know it than reading it.",
              "Families would be happier if they shared the housework."],
             0,
             ["Correct. The author calls it a mistake to stop, “and not only where children are concerned.”",
              "This is the habit that the author argues against.",
              "The author says that listening is different, not better, and grants that for study the eye "
              "beats the ear.",
              "The sink is where this family finds the time; housework is not what the passage argues about."],
             "The claim is made at the end of paragraph 1, and the last paragraph asks the reader to act on it."),
            ("claim",
             "Which of the following is an objection that the author raises and grants?",
             ["Reading aloud embarrasses people who do it badly.",
              "Books that are read aloud are too simple for adults.",
              "It takes longer to hear a page than to read it.",
              "Families no longer have time to sit down together."],
             2,
             ["The author says that reading badly “does not matter.”",
              "No such objection is raised; the family has listened to three long novels and a history of salt.",
              "Correct. Paragraph 4 says that a voice is slow and adds, “I grant all of this.”",
              "The author raises this objection but calls it “weaker” and answers it with an example."],
             "Two paragraphs raise objections. Look for the one whose objections are followed by “I grant "
             "all of this.”"),
            ("reasoning",
             "Which of the following, if true, would most weaken the author's use of the cigar makers in "
             "paragraph 3?",
             ["Some of the lectors read poetry as well as newspapers and books.",
              "Many of the cigar makers knew how to read for themselves.",
              "Lectors in Tampa and lectors in Cuba read different newspapers.",
              "Factory owners had made the workers pay for the lector."],
             3,
             ["What was read does not change who wanted to hear it.",
              "This would help the author: people who could read still chose to listen.",
              "The example does not depend on which papers were read.",
              "Correct. The argument is that the workers paid because they wanted to; if they had been made "
              "to pay, the payment would prove nothing."],
             "Find what the example is meant to prove, that people chose this and paid for it, and then the "
             "fact that would spoil the proof."),
            ("fact_opinion",
             "In the context of the passage, the statement “Listening is not a lesser form of reading” "
             "(paragraph 2) can best be described as:",
             ["a fact that could be checked in a history of reading",
              "an opinion that the author gives reasons for",
              "a report of what most readers believe",
              "a finding from a study of how people listen"],
             1,
             ["No history could settle whether one way of taking in a book is lesser than another.",
              "Correct. It is the author's own view, and the comparison with concerts just before it is one "
              "of the reasons.",
              "The author says that the usual view is the opposite.",
              "No study is mentioned."],
             "It cannot be checked, so it is not a fact; the author argues for it, so it is not a bare "
             "opinion either."),
            ("persuasion",
             "By mentioning “a person who can play the piano” (paragraph 2), the author tries to persuade "
             "the reader mainly by:",
             ["showing that the usual view would sound odd if it were applied to music",
              "naming a skill that is harder to learn than reading",
              "praising readers who have learned to play an instrument",
              "warning that people who stop listening will forget how to read"],
             0,
             ["Correct. We would laugh at the idea that pianists need no concerts, and so we begin to doubt "
              "the same idea about readers.",
              "The two skills are not compared for difficulty.",
              "The pianist is an example, not a compliment to the reader.",
              "No such warning is given."],
             "The author borrows a case that the reader already agrees about and sets it beside the one in "
             "dispute."),
            ("persuasion",
             "The author most likely says “There are fair things to be said against me” (paragraph 4) in "
             "order to:",
             ["admit that the argument has failed so far",
              "change the subject from books to songs",
              "seem reasonable before answering the objections",
              "show that experts on reading do not agree"],
             2,
             ["The author grants some points and then goes on with the argument.",
              "The song comes at the end of the paragraph, as part of the answer.",
              "Correct. A writer who states the other side fairly is easier to believe when the answer comes.",
              "No experts are mentioned."],
             "Granting a point is a way of winning trust: the “But” that follows is stronger for it."),
            ("generalization",
             "The author's reply “All families?” (paragraph 5) suggests that the people being answered have:",
             ["described a change that took place long ago",
              "said something about all families that is true only of some",
              "hidden the fact that they do not enjoy reading",
              "confused the author's family with someone else's"],
             1,
             ["The author does not ask when the change took place.",
              "Correct. The two-word question points at the sweeping part of the claim, and the author's "
              "own family is the exception.",
              "The author does not accuse them of hiding anything.",
              "They were speaking of families in general, not of the author's."],
             "One real exception is enough to upset a statement about everyone."),
            ("paraphrase",
             "Which of the following best paraphrases the statement that “slowness is only a fault if you "
             "are in a hurry” (paragraph 4)?",
             ["People in a hurry make more mistakes than people who take their time.",
              "Readers should slow down whenever they come to a mistake.",
              "Anyone who reads slowly will have to hurry in the end.",
              "Taking longer does no harm when there is no need to be quick."],
             3,
             ["The statement is about whether slowness is bad, not about who makes mistakes.",
              "“Fault” here means a drawback, not an error on the page.",
              "The statement does not say what happens to slow readers.",
              "Correct. The drawback exists only for someone who is short of time."],
             "Put a drawback in place of “a fault,” and short of time in place of “in a hurry.”"),
            ("figurative",
             "Which of the following phrases from the passage is used more figuratively than literally?",
             ["“turned off the lamp” (paragraph 1)",
              "“short chapters” (paragraph 7)",
              "“a training wheel” (paragraph 2)",
              "“rolled tobacco” (paragraph 3)"],
             2,
             ["The father really did turn off the light.",
              "The author means chapters that do not take long to read.",
              "Correct. Being read to is not a wheel; the phrase means a help that we expect to outgrow.",
              "This was the work that the cigar makers did."],
             "Only one of the phrases names a thing that is not really in the scene."),
        ],
    },
]

PAIRED2 = [
    {
        "id": "mill-dam", "genre": "natural", "difficulty": "medium",
        "title": "The Dam at the Mill",
        "paragraphs_a": [
            "A dam is easy to see. What it stops is not. When the Edwards Dam was built across the "
            "Kennebec River in Augusta, Maine, in 1837, it brought work to the town. It also closed the "
            "river. Salmon, sturgeon, and river herring had come up from the sea each year to lay their "
            "eggs, and now they met a wall twenty-four feet high. The dam had been given a ladder for "
            "the fish to climb, but a flood soon carried the ladder away. Thirty years later the local "
            "fishing trade that had depended on them was gone.",

            "The dam stood for 162 years. By the end it was supplying less than one thousandth of the "
            "electricity that Maine used. In 1999, after the federal government had refused to renew "
            "its license, it was taken down, and seventeen miles of river ran free again. It was the "
            "first time that the government had ordered a power dam removed against the wishes of its "
            "owners. Nobody had to tell the fish. A few had been waiting below the dam all along. River "
            "herring now climb the Kennebec and its branches by the million, and eagles and ospreys "
            "come to meet them.",

            "Many of the dams in the eastern United States were built for jobs that no longer exist. "
            "They turned the wheels of mills that closed long ago. They hold back sand and gravel as "
            "well as fish, so that the pond behind them slowly fills. Nor is an old dam a harmless "
            "relic. Most American dams are more than fifty years old, and a dam that no one looks after "
            "grows weaker every year.",

            "I do not say that every dam should go. Some of them control floods, and some of them light "
            "cities. Others hold water for farms. But when a dam does nothing except stand there, we "
            "should stop asking only what it would cost to take away. We should also ask what it costs "
            "to keep.",
        ],
        "paragraphs_b": [
            "The dam at Harlow is nine feet high and has not turned a wheel since 1926. I am told that "
            "this makes it useless. The people who tell me so have usually driven in from somewhere "
            "else. They stand on the bridge, look at the broken wheel, and shake their heads.",

            "Here is what the useless dam does. It holds back a pond of thirty acres. Children learn to "
            "swim in the pond in July and to skate on it in January. The fire department fills its "
            "trucks there. Herons fish the shallow end, and on a warm day there is a turtle on every "
            "log. The library has a photograph of a horse pulling a saw across the ice, and another, "
            "taken from the same spot, of four boys in long scarves who are now old men. All of this "
            "has grown up around the dam in two hundred years. It is an accident, if you like, but so "
            "is most of what people love.",

            "I have read about the Kennebec, and I do not doubt the fish. But Harlow is not Augusta. "
            "Our stream has two more dams below ours; open this one, and a herring from the sea would "
            "still be stopped before it reached us. Nor can anyone tell me what is in the mud behind "
            "our dam, or where it would go. When the Fort Edward Dam came out of the Hudson River in "
            "the 1970s, poisons that had settled behind it went down the river. I would like someone to "
            "test our mud before anyone talks about dynamite. The test would cost less than one day's "
            "work by a crew with a crane, and so far no one has offered to pay for it.",

            "What the visitors call restoring the stream, I call choosing one century over another. "
            "They want it as it was in 1800. I do not say that their century was a bad one. I say that "
            "it is over, and that mine is still going on. I want it as it was last Saturday, when my "
            "granddaughter jumped off the dock holding her nose.",
        ],
        "questions": [
            ("paraphrase",
             "Which of the following best paraphrases the last two sentences of Passage A?",
             ["Taking a dam away usually costs less than building it did.",
              "An unused dam has a price as well, and that price should be counted.",
              "No one can say what a dam costs until it has been taken away.",
              "Dams that make electricity should pay to remove the ones that do not."],
             1,
             ["The cost of building the dams is not mentioned.",
              "Correct. The author asks us to weigh the cost of keeping a dam and not “only what it would "
              "cost to take away.”",
              "The author wants both costs asked about now, while the dam is standing.",
              "The author does not say who should pay."],
             "Two costs are named, to remove and to keep. The author's point is that the second is left out."),
            ("vocab",
             "As it is used in paragraph 3 of Passage A, the word “relic” most nearly means:",
             ["a holy object",
              "a rare treasure",
              "a thing left over from the past",
              "a broken piece of a machine"],
             2,
             ["A relic can be this in a church, but a dam is not holy.",
              "The author is warning against old dams, not prizing them.",
              "Correct. The dams outlived the mills that they were built for.",
              "The dams are aging, but they are whole and still hold back water."],
             "The paragraph is about dams whose jobs “no longer exist.”"),
            ("claim",
             "Which of the following points does the author of Passage B grant before disagreeing with "
             "people who want the dam removed?",
             ["Fish came back to the Kennebec after its dam was taken down.",
              "The mud behind the Harlow dam holds no poisons.",
              "Fish from the sea would reach Harlow if its dam were removed.",
              "The dam at Harlow will soon be too weak to hold the pond."],
             0,
             ["Correct. “I do not doubt the fish,” the author says, and then explains why Harlow is a "
              "different case.",
              "The author says that no one knows what is in the mud.",
              "The author says the opposite: two more dams would still stop them.",
              "The condition of the dam is not discussed in Passage B."],
             "Look for the point that is accepted just before the word “But.”"),
            ("persuasion",
             "By ending with a picture of a child jumping off a dock, the author of Passage B most likely "
             "tries to persuade the reader by:",
             ["proving that the pond is a safe place to swim",
              "showing that children know more about streams than adults do",
              "reminding the reader of how old the dam is",
              "making a loss that sounds general feel personal"],
             3,
             ["The picture is meant to move the reader, not to prove anything about safety.",
              "The child is not said to know anything about streams.",
              "The picture is of last Saturday; the age of the dam comes earlier.",
              "Correct. A drained pond is only a plan on paper; a girl holding her nose is someone who "
              "would lose it."],
             "A writer who ends on one particular person is asking to be answered by the heart as well as "
             "the head."),
            ("generalization",
             "In paragraph 1 of Passage B, the author implies that people who call the dam useless are "
             "generally:",
             ["scientists who have studied the stream",
              "outsiders who do not know the town",
              "owners of the other dams on the stream",
              "neighbors who are tired of paying for repairs"],
             1,
             ["Nothing is said about their training.",
              "Correct. They “have usually driven in from somewhere else,” which hints that they have no "
              "right to an opinion.",
              "The other dams are mentioned later, and their owners are not.",
              "They are not neighbors; that is the author's complaint about them."],
             "“Usually” and “from somewhere else” sort people by where they live, before their reasons have "
             "been heard."),
            ("comparison",
             "The authors of both passages would most likely agree that:",
             ["a stream is always better for the people near it without a dam",
              "old mill dams should come down as soon as possible",
              "fish can pass most old dams without any help",
              "some dams do things that are worth keeping"],
             3,
             ["The author of Passage B thinks that Harlow is better off with its dam.",
              "The author of Passage B wants the dam at Harlow left alone.",
              "Passage A describes fish stopped by a dam, and Passage B says that dams below Harlow would "
              "stop them.",
              "Correct. Passage A says that some dams “control floods” and “light cities”; Passage B lists "
              "what the pond gives Harlow."],
             "Look in each passage for what its author says dams are good for."),
            ("comparison",
             "Which of the following statements best captures a main theme of both passages?",
             ["What a dam gives and what it takes away can be easy to overlook.",
              "The people who live beside a river are the best judges of its future.",
              "A river will always recover once its dams have been taken out.",
              "A town cannot move ahead until it lets go of its past."],
             0,
             ["Correct. Passage A begins with the harm that is not easy to see, and Passage B lists the "
              "good that visitors have not noticed.",
              "Only Passage B leans this way.",
              "Only Passage A tells of a recovery, and Passage B warns that removal can do harm.",
              "Neither author says this, and Passage B defends the past."],
             "Passage A says that we overlook the cost, and Passage B that we overlook the benefit."),
            ("approach",
             "Which of the following best describes a difference in how the two passages are developed?",
             ["Passage A begins with a general rule and ends with a story; Passage B sets out steps for "
              "removing a dam.",
              "Passage A compares several rivers in turn; Passage B follows one river from its source to "
              "the sea.",
              "Passage A goes from one past case to dams in general; Passage B stays with one place and "
              "resists the general case.",
              "Passage A reports two sides and chooses neither; Passage B quotes people who disagree with "
              "one another."],
             2,
             ["The story of the Edwards Dam comes first in Passage A, and Passage B is against removal.",
              "Passage A describes one river, and Passage B a pond on one stream.",
              "Correct. Augusta leads Passage A to “every dam”; Passage B answers, “Harlow is not Augusta.”",
              "Passage A takes a side, and Passage B gives only its author's view."],
             "Say what each passage begins with and where it goes from there."),
            ("parallel_detail",
             "The Kennebec River in Passage A and the Hudson River in Passage B function similarly in that "
             "each is:",
             ["offered as proof that fish return quickly to a river",
              "described from the author's own memory of it",
              "used to show that mills made rivers dirty",
              "used as an example of what can follow when a dam is removed"],
             3,
             ["The Hudson is mentioned for its poisons, not for fish.",
              "Neither author claims to have been there when the dam came out.",
              "Neither passage says that the mills had dirtied the water.",
              "Correct. On the Kennebec the fish came back; on the Hudson poisons were let loose. Each "
              "author chooses the case that helps."],
             "Ask what job each river does for its author. Both show a result of taking out a dam."),
        ],
    },
    {
        "id": "coloring-film", "genre": "humanities", "difficulty": "hard",
        "title": "The Color of Old Film",
        "paragraphs_a": [
            "In 2018 the director Peter Jackson finished a film made from footage a century old. The "
            "pictures, taken during the First World War, had been gray and jerky for as long as anyone "
            "could remember. In the film they are in color. The mud is brown. The grass is green. The "
            "faces, which had been smudges, have color in them, and some of the men grin at the camera "
            "like boys on a school trip, which some of them nearly were. There are voices too, of old "
            "soldiers recorded long afterward, but it is the color that people talk about on the way "
            "out.",

            "Jackson's reason was simple. The men in the pictures had not lived in black and white. "
            "They saw a war in color, and he wanted to reach them through what he called the fog of "
            "time. I think that he was right. Gray film makes the dead look as if they had always been "
            "dead. Color gives them back the look of people who had had breakfast that morning. You "
            "stop looking at history and start looking at somebody's brother.",

            "The work is not a matter of pouring paint over a picture. A technician starts with the "
            "best print that can be found. For each object in a scene the technician chooses a color "
            "that suits its shade of gray: blue for a sky, green for grass, and, where a costume or a "
            "prop has survived, the true color of that thing. A computer then follows the object from "
            "frame to frame until it leaves the scene. It is slow work, and it is only as good as the "
            "person who does the choosing.",

            "Some of those choices are guesses. But the old film is not harmed by them. It sits in its "
            "archive, as gray as ever, for anyone who asks. What color does is bring people to the "
            "door. I have watched a class of fourteen-year-olds lean toward pictures that they would "
            "have talked through a week before. Afterward they asked what had become of the man with "
            "the tin mug, and whether he had got home.",
        ],
        "paragraphs_b": [
            "When I was a student, a professor showed us a scene from an old crime film that a studio "
            "had colored. She asked what we had looked at. We all said the lamp, which was a handsome "
            "green. Then she showed us the same scene as it had been made. This time we had all looked "
            "at a hand on a doorknob, because that was where the light fell. Nobody remembered a lamp.",

            "People who made films in black and white were not simply doing without color. They lit "
            "their scenes for gray. They chose a dress for how dark it would look, and they left a "
            "corner in shadow when they wanted us to wonder what was there. Gray was not a lack. It was "
            "a language, and the best of them spoke it very well. Color added afterward answers "
            "questions that the picture was still asking.",

            "This is not a new quarrel. In the 1980s, when studios began to color old movies by "
            "computer, the actor James Stewart and the director John Huston were among those who "
            "objected. In 1988 Congress passed a law. It did not forbid the practice. It said that a "
            "film on the national registry could not be shown in a colored version unless the version "
            "was labeled as one. I have always liked that law. It does not say that you may not "
            "repaint. It says that you must sign your name. A colored film may still be sold, shown, "
            "and enjoyed, but it may not pretend.",

            "Newsreels, I am told, are different, because nobody composed a battle. Perhaps so. But "
            "somebody stood there and chose where to point the camera, and what he brought home was "
            "gray. When we color it, we do not see the past more clearly. We see our own guesses, with "
            "the pencil marks rubbed out. If young people will not look at gray pictures, let us teach "
            "them to look. My professor ran one scene twice and asked us one question. In my case it "
            "took one afternoon.",
        ],
        "questions": [
            ("summary",
             "Which of the following best summarizes the process described in paragraph 3 of Passage A?",
             ["A computer guesses the color of every frame, and a person paints over the mistakes.",
              "A person paints each frame by hand, copying costumes and props that have survived.",
              "A person chooses a color for each object, and a computer carries it through the scene.",
              "A computer compares several prints and keeps the colors on which they agree."],
             2,
             ["The person chooses first; the computer does not guess.",
              "The computer follows an object from frame to frame, so the frames are not painted one by one.",
              "Correct. The technician matches a color to each shade of gray, and the computer follows the "
              "object until it leaves.",
              "The best print is chosen at the start, and it is gray; there are no colors to compare."],
             "Two workers, two steps: the technician chooses, and the computer follows."),
            ("vocab",
             "As it is used in paragraph 4 of Passage B, the word “composed” most nearly means:",
             ["arranged",
              "calmed",
              "wrote music for",
              "was made up of"],
             0,
             ["Correct. No one placed the soldiers and the light as a film director would have.",
              "This is what the word means of a person who is steady.",
              "This is what the word means of a song.",
              "This would need “of” after the word."],
             "The next sentence, about someone who “chose where to point the camera,” is about arranging a "
             "picture."),
            ("fact_opinion",
             "The statement in paragraph 3 of Passage B that the 1988 law “did not forbid the practice” can "
             "best be described as:",
             ["an opinion that the author shares with James Stewart",
              "a fact that could be confirmed by reading the law",
              "a reasoned judgment about what the law ought to say",
              "a guess that the author admits may be mistaken"],
             1,
             ["Stewart objected to coloring; the statement says only what the law contains.",
              "Correct. The words of the law either forbid coloring or do not, so the statement can be checked.",
              "What the author thinks of the law comes afterward: “I have always liked that law.”",
              "The author states it without doubt."],
             "Two sentences stand close together: what the law said is a fact, and liking it is an opinion."),
            ("function",
             "The author of Passage B most likely begins with the professor's classroom in order to:",
             ["argue that students learn less about film today than they once did",
              "explain how the author came to work with old films",
              "suggest that most people like an old film better in color",
              "show that added color can draw the eye away from what matters"],
             3,
             ["Students of different times are not compared.",
              "The author's work is not mentioned.",
              "The students noticed the lamp; they are not said to have liked the scene better.",
              "Correct. In color they saw a green lamp, and in gray they saw the hand on the doorknob, "
              "where the light had been made to fall."],
             "The scene is a small experiment: the same film twice, with only the color changed."),
            ("view",
             "The attitude of the author of Passage B toward the law of 1988 is best described as:",
             ["disappointed that it let studios go on coloring films",
              "approving, because it asked for honesty and not for a ban",
              "doubtful that anyone would read the labels",
              "amused that it came too late to make a difference"],
             1,
             ["The author objects to coloring but does not wish that the law had stopped it.",
              "Correct. “I have always liked that law,” the author says, because it asks those who repaint "
              "to “sign” their names.",
              "The author does not wonder whether the labels are read.",
              "Nothing is said about the law's having come too late."],
             "The author's reason comes in the last two sentences of the paragraph."),
            ("comparison",
             "The authors of both passages would most likely agree that:",
             ["color added to old film rests partly on guesses",
              "old film should be shown only as it was first made",
              "young people cannot learn to enjoy gray pictures",
              "a colored film shows the past more truly than a gray one"],
             0,
             ["Correct. Passage A says that “some of those choices are guesses,” and Passage B that we see "
              "“our own guesses.”",
              "Only the author of Passage B leans this way.",
              "The author of Passage B learned to in one afternoon, and Passage A does not say that they "
              "cannot.",
              "This is close to the view of Passage A, and Passage B denies it."],
             "They disagree about whether to color old film, but one word turns up in both passages."),
            ("approach",
             "Which of the following best describes a difference in how the two passages are structured?",
             ["Passage A goes from the history of a quarrel to a memory; Passage B goes from a law to an "
              "account of how the work is done.",
              "Passage A gives two sides and chooses neither; Passage B gives one side and does not mention "
              "the other.",
              "Passage A goes from an example to an account of how the work is done; Passage B goes from a "
              "memory to the history of a quarrel.",
              "Passage A goes back in time from the present; Passage B follows one film from its making to "
              "its repair."],
             2,
             ["This has the parts of the two passages the wrong way round.",
              "Passage A takes a side, and Passage B answers what is said about newsreels.",
              "Correct. Jackson's film leads to the technician and the computer; the professor's lesson "
              "leads to the 1980s and the law.",
              "Neither passage is arranged in this way."],
             "Name what each paragraph does: example, reason, method, answer; then memory, principle, "
             "history, answer."),
            ("parallel_detail",
             "The class of fourteen-year-olds in Passage A and the professor's class in Passage B function "
             "similarly in that each:",
             ["shows that young people dislike films made in black and white",
              "is an audience that was shown a film about a war",
              "suggests that teachers should choose films with more care",
              "is a scene that the author saw and uses as evidence"],
             3,
             ["In Passage B the class learns what the gray version can do.",
              "The professor's film was about a crime.",
              "Neither passage gives advice about choosing films.",
              "Correct. “I have watched a class,” says one author; “When I was a student,” says the other. "
              "Each saw what color did to viewers."],
             "The two scenes lead to opposite conclusions, but each does the same job: it is something the "
             "author has seen for himself or herself."),
            ("parallel_detail",
             "The “fog of time” in paragraph 2 of Passage A and the “pencil marks” in paragraph 4 of "
             "Passage B function similarly in that both are:",
             ["technical terms used by the people who color old film",
              "images that help an author say how well we see the past",
              "examples of the damage that film suffers in an archive",
              "details that the authors noticed in footage of the war"],
             1,
             ["Neither is part of the process that Passage A describes.",
              "Correct. Fog hides the soldiers from us in one passage; in the other, the marks that would "
              "show us the guesswork have been rubbed out.",
              "There is no fog on the film and there are no marks on it; both phrases are figures of speech.",
              "They are the words of the director and of the author, not things in the pictures."],
             "Neither phrase can be taken word for word. Each stands for something between the viewer and "
             "the truth."),
        ],
    },
]
