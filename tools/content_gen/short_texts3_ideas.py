"""Third batch of single-question short texts for the SAT suite: central ideas and details,
logical completions, and excerpts of published literature.

Loaded by ``short_texts.py`` (see THIRD there, and its helpers for the tuple shapes; the right
answer comes first and the builder shuffles). The subjects are astronomy and physics, geology and
climate, archaeology and ancient history, linguistics, painting and photography, law and
government, and short scenes of fiction, all written for the app.

Claims about the real world were checked against the pages listed in docs/fact-checks/sat-ideas.md.
Studies that could not be tied to a source have invented researchers, towns or sites, and
nothing is attributed to a real person that a source does not give.

LITERATURE holds excerpts first published in 1930 or earlier, cut by script from the
Project Gutenberg files (GITenberg mirrors) named in the same notes. Only line wrapping,
quotation marks, dashes and italic markers were normalized. Do not retype them by hand.
"""
from __future__ import annotations

MAIN = "Which choice best states the main idea of the text?"


# (skill, tier, title, text, question, right, [(wrong, why it fails)], explanation)
IDEAS = [
    ("main_idea", "easy", "A Long Day on Venus",
     "Venus takes about 225 Earth days to travel once around the sun. It turns on its axis even more slowly: a full "
     "turn takes about 243 Earth days. It also turns in the direction opposite to that of its orbit, and for this "
     "reason sunrises on Venus come closer together than the slow turning alone would suggest. From one sunrise to the "
     "next is about 117 Earth days.",
     "According to the text, what is true about Venus?",
     "It goes around the sun in less time than it takes to turn once on its axis.",
     [("It turns on its axis in the same direction in which it travels around the sun.", "The text says that the two directions are opposite."),
      ("It needs about 117 Earth days to travel once around the sun.", "That is the time between sunrises; the trip around the sun takes about 225 days."),
      ("It has exactly one sunrise for each full turn that it makes on its axis.", "A turn takes about 243 days and sunrises are about 117 days apart, so there is more than one.")],
     "The orbit takes about 225 Earth days and a full turn about 243, so the orbit is the shorter of the two."),
    ("main_idea", "easy", "Nine Drops",
     "Pitch, a tarry black substance, seems solid. In 1927 Thomas Parnell, a professor in Australia, set out to show "
     "his students that it is not. He poured hot pitch into a glass funnel, let it settle for three years, and then cut "
     "open the bottom of the funnel. The pitch began to drip. By 2014, long after Parnell's death, nine drops had "
     "fallen.",
     MAIN,
     "An experiment that has run for decades shows that pitch, though it seems solid, very slowly flows.",
     [("An experiment with pitch had to be given up because the substance proved too hard to drip.", "It did drip: nine drops had fallen by 2014."),
      ("A professor's students found that pitch turns into a solid once it has settled in a funnel.", "The experiment showed the opposite, that the settled pitch still flows."),
      ("A professor proved that most substances that seem solid are in fact liquid.", "The experiment concerned pitch, not most solids.")],
     "Parnell wanted to show that pitch only seems solid, and the slow drops bear him out."),
    ("main_idea", "easy", "Halley's Forecast",
     "Edmond Halley noticed that the comets seen in 1531, 1607, and 1682 had followed nearly the same path. He concluded "
     "that they were a single comet that came back every 75 or 76 years, and he predicted that it would return in 1758. "
     "Halley died in 1742. On the night of December 25, 1758, Johann Georg Palitzsch saw the comet.",
     "According to the text, why did Halley think that the three earlier comets were one?",
     "Their paths were nearly the same.",
     [("They had all been seen on the same date of the year.", "The only date given is that of the sighting in 1758."),
      ("Palitzsch had seen the comet on all three occasions.", "Palitzsch saw the comet in 1758, after Halley's death."),
      ("They had appeared in the years that Halley predicted.", "Halley predicted only the return in 1758; the other three had already been seen.")],
     "The first two sentences link the shared path to the conclusion that the comets were a single one."),
    ("main_idea", "easy", "A Birthday at the Fort",
     "Around the year 100, Claudia Severa, the wife of a Roman officer in Britain, invited her friend Sulpicia Lepidina "
     "to her birthday celebration. The invitation, written in ink on a thin piece of wood, lasted for centuries in the "
     "airless soil of the fort where Lepidina lived. Most of it is in the neat hand of a scribe. The closing words are "
     "in another hand, which is almost certainly Severa's own. They are among the earliest known Latin written by a woman.",
     MAIN,
     "A birthday invitation has preserved some of the earliest known writing in Latin by a woman.",
     [("A birthday invitation shows that Roman officers' wives in Britain could not write for themselves.", "Severa wrote the closing words with her own hand."),
      ("A letter found at a Roman fort explains how scribes in Britain were trained to write.", "A scribe wrote most of the letter, but nothing is said about training."),
      ("A piece of wood lasted for centuries because Roman ink protected it.", "The airless soil preserved the wood, and the wood is not the main point.")],
     "The text describes the invitation and ends with what makes it remarkable: a few lines in Severa's own hand."),
    ("main_idea", "easy", "A Customer Complains",
     "In about 1750 BCE a man named Nanni sent an angry letter, pressed into clay, to Ea-nasir, a copper merchant in "
     "the city of Ur. Nanni had been promised copper of good quality. His servant was shown poor copper instead and was "
     "told to take it or leave it. Messengers sent for Nanni's money came back with nothing. From now on, the letter "
     "warns, Nanni will accept no copper until he has inspected it.",
     "According to the text, what does Nanni say that he will do in the future?",
     "Look over any copper before he accepts it",
     [("Buy his copper from a different merchant in Ur", "He sets a condition for accepting copper; he does not say that he will go elsewhere."),
      ("Send his servant to choose the copper on his behalf", "The servant's visit is part of the complaint, not the plan."),
      ("Pay Ea-nasir only half of the price that they had agreed on", "Nothing is said about paying part of a price.")],
     "The last sentence gives the warning: no copper will be accepted until Nanni has inspected it."),
    ("main_idea", "easy", "Whistling Across the Valley",
     "La Gomera, one of the Canary Islands, is cut by deep ravines. A neighbor on the next slope may be easy to see and "
     "take an hour to reach. For such distances the islanders have long used Silbo Gomero, in which the sounds of "
     "spoken Spanish are turned into whistles. A whistled message can carry as far as five kilometers. Since 1999 the "
     "island's schools have been required to teach it.",
     "According to the text, what is true about Silbo Gomero?",
     "It turns the sounds of an existing language into whistles.",
     [("It is a language of its own that has no connection with Spanish.", "The whistles stand for the sounds of spoken Spanish."),
      ("It can be understood only by people who can see the whistler.", "The text says how far the whistles carry, not that the listener must see anyone."),
      ("It was invented in 1999 so that pupils on the island could talk between schools.", "That is the year in which schools had to begin teaching it; the islanders had long used it.")],
     "Silbo Gomero is described as a way of turning the sounds of spoken Spanish into whistles."),
    ("main_idea", "easy", "The Man Who Stood Still",
     "In about 1838 Louis Daguerre photographed a busy Paris street from his window. The picture took several minutes to "
     "form, and nothing that kept moving during that time left a mark on it. The carriages and the crowds are missing. "
     "The street looks deserted, except at one corner, where a man appears to be having his boots cleaned. He had "
     "stayed in one spot long enough to be recorded.",
     MAIN,
     "Because the picture formed slowly, a man who stayed in one place is the only person who shows plainly in it.",
     [("Because Daguerre worked early in the day, he was able to photograph a street that was almost empty.", "The street was busy; the people who kept moving were not recorded."),
      ("Daguerre asked a man to stand still so that his photograph would have a person in it.", "Nothing says that the man was asked to pose."),
      ("Daguerre's photograph of a Paris street was spoiled by the traffic that passed.", "The traffic left no mark on the picture.")],
     "The slow process erased everything that moved and kept the one man who did not."),
    ("main_idea", "easy", "A Very Late Amendment",
     "In 1789 Congress sent the states an amendment about its own pay: no raise or cut could take effect until after the "
     "next election of representatives. Too few states approved it, and it was largely forgotten. It had no deadline, "
     "however. In 1982 a college student, Gregory Watson, argued in a paper that the states could still approve it, and "
     "he began writing to their legislatures. In 1992 it became part of the Constitution.",
     "According to the text, what is true about the amendment?",
     "It was adopted more than two hundred years after Congress proposed it.",
     [("It was written in 1982 by a college student, who then sent it to the states.", "Watson argued for an amendment that Congress had proposed in 1789."),
      ("It prevents the members of Congress from ever raising their own pay.", "It delays a change in pay until after an election; it does not forbid one."),
      ("It was rejected at first because the deadline for approving it had passed.", "The amendment had no deadline.")],
     "Congress proposed it in 1789, and it became part of the Constitution in 1992."),
    ("main_idea", "easy", "Speaking Slowly",
     "Ramón had been told that the new boy, Pavel, spoke no English, so at lunch he talked slowly and loudly and pointed "
     "at things. 'Apple,' he said. 'Milk.' Pavel listened politely until Ramón had named everything on the tray. Then he "
     "remarked, in perfectly good English, that the milk was two days past its date. Ramón laughed so hard that he had "
     "to put his head down on the table.",
     MAIN,
     "Ramón is amused to learn that he was wrong about a new classmate.",
     [("Ramón grows impatient with a new classmate who won't answer him.", "He laughs at the end; nothing shows impatience."),
      ("Ramón teaches a new classmate several words of English over lunch.", "Pavel already speaks English well."),
      ("Ramón is embarrassed when a new classmate corrects the way that he pronounces a word.", "Pavel's remark is about the milk, not about pronunciation.")],
     "Ramón's belief that Pavel spoke no English is overturned in one remark, and he laughs at himself."),
    ("main_idea", "easy", "The Last Row",
     "Every seat in the last row of the Orpheum creaked, and Mr. Adeyemi, who had run the projector for thirty-one years, "
     "knew each creak from the others. Without looking down he could tell when someone had come in late, and which seat "
     "they had taken. Then the owner bought new seats. The customers were delighted, and Mr. Adeyemi agreed that they "
     "were very fine. But now, once or twice in an evening, he got up and looked through the little window.",
     "Based on the text, why does Mr. Adeyemi now look through the window?",
     "The new seats make no sound to tell him who has come in.",
     [("He wants to be sure that nobody damages the new seats.", "He calls the seats fine, but nothing suggests that he is guarding them."),
      ("The customers in the last row have complained about the picture.", "The customers are delighted, and no complaint is mentioned."),
      ("He has grown tired of the films after thirty-one years of showing them.", "Nothing is said about the films; what has changed is the seats.")],
     "He used to know by ear who had come in. The quiet seats took that away, so he has to look."),

    ("main_idea", "medium", "The Planet with Companions",
     "When Galileo turned his telescope on Saturn in 1610, he saw what looked like a large body between two smaller ones. "
     "Two years later the smaller ones had vanished, and he confessed that he did not know what to say. In the 1650s "
     "Christiaan Huygens proposed that a thin, flat ring surrounds the planet and touches it nowhere. Such a ring, seen "
     "at a slant through a weak telescope, might pass for a pair of companions. Seen edge-on, it would all but disappear.",
     MAIN,
     "The idea of a thin ring accounted for what had puzzled Galileo.",
     [("The two bodies that Galileo saw beside Saturn were moons that later passed behind the planet.", "What he saw was a ring; no moons are mentioned."),
      ("Saturn's ring disappeared in 1612 and then formed again some forty years later.", "The ring only seemed to vanish when it was seen edge-on."),
      ("Galileo's failure to explain Saturn led other astronomers to doubt the telescope.", "Huygens explained the sight; nobody is said to have doubted the instrument.")],
     "Galileo's two puzzles, the companions and their disappearance, are both explained by Huygens's ring."),
    ("main_idea", "medium", "Older Than the Rock",
     "The oldest known pieces of Earth are grains of a hard mineral, zircon, found in the Jack Hills of Western "
     "Australia. The oldest of them crystallized about 4.4 billion years ago. The rock that holds them formed much later, "
     "about 3 billion years ago. The grains had begun in some earlier rock. When it wore away, they were carried off with "
     "the sand and pebbles that would one day harden into the rock in which they are found.",
     "According to the text, what is true about the rock that holds the zircon grains?",
     "It is made partly of material that was worn from older rock.",
     [("It is the oldest rock that has so far been found on Earth.", "The grains are the oldest known pieces of Earth; the rock around them is much younger."),
      ("It is the rock in which the zircon grains first crystallized.", "The grains began in an earlier rock, which wore away."),
      ("It has been wearing away for about 4.4 billion years.", "That is the age of the oldest grains, and the rock itself is about 3 billion years old.")],
     "The grains came from an earlier rock that wore away, and they ended up in the sediment that hardened into this one."),
    ("main_idea", "medium", "Snow in June",
     "In June 1816 snow fell in Albany, New York, and frosts ruined crops across New England. The cause lay on the other "
     "side of the world and more than a year in the past. In April 1815 Mount Tambora, in what is now Indonesia, had "
     "erupted with enormous force and driven sulfur dioxide high into the atmosphere. There it formed fine particles that "
     "stayed aloft for many months and turned back part of the sun's light. Few scientists accepted that volcanoes could "
     "affect climate until another eruption, that of Krakatoa in 1883.",
     "According to the text, how did the eruption of Mount Tambora affect weather in New York?",
     "Particles that came from it kept some sunlight from reaching the ground.",
     [("Ash from it fell on North American farms and buried the crops.", "Frost ruined the crops, and no ash is said to have fallen there."),
      ("Heat from it changed the direction of the winds over North America.", "The text says nothing about winds or about heat from the volcano."),
      ("Sulfur dioxide from it joined with gas from Krakatoa to block the sun's light.", "Krakatoa erupted in 1883, long after the cold summer.")],
     "The sulfur dioxide formed particles that 'turned back part of the sun's light,' and so the summer was cold."),
    ("main_idea", "medium", "A Sea Cut Off",
     "Beneath the floor of the Mediterranean lie enormous beds of salt, of the kind left behind when seawater "
     "evaporates. Under the Nile, far below the level of the present sea, runs a buried gorge that the river once cut on "
     "its way down to a much lower shore. Geologists conclude that about six million years ago movements of the land "
     "closed the Mediterranean's link to the Atlantic, and that the sea largely dried up. About 5.3 million years ago the "
     "Atlantic broke through near Gibraltar and filled it again.",
     MAIN,
     "Salt beds and a buried gorge show that the Mediterranean once nearly dried up and was later refilled.",
     [("The Mediterranean is saltier than the Atlantic because it has been cut off from it for six million years.", "The link was reopened about 5.3 million years ago, and the two are not compared for saltiness."),
      ("The Nile carried so much salt into the Mediterranean that thick beds of it formed on the seafloor.", "The salt came from evaporating seawater, not from the river."),
      ("Geologists disagree about whether the Mediterranean was ever cut off.", "The text reports a conclusion, not a dispute.")],
     "The first two sentences give the evidence, and the last two give the history that it points to."),
    ("main_idea", "medium", "Kober's Grid",
     "When Michael Ventris announced in 1952 that the ancient script called Linear B recorded an early form of Greek, much "
     "of the groundwork was not his. Alice Kober, who taught classics at Brooklyn College, had declined to guess what "
     "language the script might hold. Instead she studied the signs themselves. She showed that words changed their "
     "endings in regular ways, and she grouped signs that seemed to share a consonant or a vowel. Kober died in 1950. "
     "Ventris extended the method that she had begun.",
     MAIN,
     "Kober's patient study of patterns in the signs prepared the way for the script to be read.",
     [("Kober was the first to read Linear B, although she did not live to announce it.", "Ventris worked out the language; Kober supplied groundwork."),
      ("Kober guessed that Linear B recorded an early form of Greek, and Ventris later proved that she was right.", "She declined to guess at the language."),
      ("Ventris succeeded where Kober had failed because he set her method aside.", "He extended the method that she had begun.")],
     "The first sentence says that much of the groundwork was not Ventris's; the rest says what Kober contributed."),
    ("main_idea", "medium", "Stones from Far Away",
     "The largest stones at Stonehenge, the sarsens, weigh about 25 tons and came from woods some 16 miles off. The "
     "bluestones are smaller, at about two tons each, but many of them were brought about 140 miles, from hills in "
     "southwest Wales. How they were moved is not known. One stone may have made a longer journey still. In 2024 "
     "researchers matched the Altar Stone to rock in northeast Scotland.",
     "According to the text, what is true about the bluestones?",
     "They are lighter than the sarsens but came from farther away.",
     [("They came from farther away than any other stone at Stonehenge.", "The Altar Stone may have come from northeast Scotland, a longer journey."),
      ("They were dragged on sledges for most of the way from Wales.", "The text says that nobody knows how they were moved."),
      ("They were traced in 2024 to the same hills in Wales as the Altar Stone.", "The Altar Stone was matched to rock in Scotland.")],
     "The bluestones weigh about two tons against 25, and they traveled about 140 miles against 16."),
    ("main_idea", "medium", "Eighteen Days",
     "The men who built the royal tombs at Thebes were paid in grain. In about 1158 BCE, in the reign of Ramesses III, the "
     "grain was late. The men appealed to the officials on the site, who ignored them. Then they put down their tools, "
     "walked to a temple, and sat there. 'We are hungry,' they said, 'for 18 days have already elapsed this month.' Part "
     "of the grain was found, and work began again. When the next payments failed, so did the work.",
     "According to the text, what did the men do before they stopped working?",
     "They took their complaint to the officials in charge.",
     [("They occupied a temple until their grain was paid.", "They sat down at the temple after putting down their tools."),
      ("They asked to be paid in something other than grain.", "They wanted the grain that they were owed."),
      ("They waited 18 days so that the officials would have time to find more grain.", "They mention the 18 days to show their hunger, not as time that they had granted.")],
     "They 'appealed to the officials on the site' first; only after being ignored did they put down their tools."),
    ("main_idea", "medium", "A Language in the Schoolyard",
     "Until the 1970s most deaf children in Nicaragua grew up apart from one another, each using gestures worked out at "
     "home. Beginning in 1977, schools in Managua brought hundreds of them together. The teachers concentrated on spoken "
     "Spanish and lipreading, with little success. In the schoolyard and on the bus, meanwhile, the pupils pooled their "
     "gestures. Younger children who came later took up this shared system and made it more complex. Linguists who came to "
     "study it found a new language.",
     MAIN,
     "Once deaf children in Nicaragua were brought together, they created a language that nobody had taught them.",
     [("Teachers in Managua developed a new sign language after they had failed to teach their pupils Spanish.", "The children made the language, outside the classroom."),
      ("Deaf children in Nicaragua learned Spanish more easily once they shared a set of gestures.", "The teaching of Spanish had little success, and no later improvement is mentioned."),
      ("Linguists taught the pupils of the Managua schools to turn their gestures into a language.", "The linguists came to study a language that already existed.")],
     "The teachers' plan failed, but the children's own pooled gestures grew into a language."),
    ("main_idea", "medium", "Spelled as It Was Said",
     "Why does 'bite' end in a letter that nobody pronounces? The spelling is a record of older speech. Between about 1400 "
     "and 1700 the long vowels of English all changed: 'mite,' for instance, had sounded much like the modern word 'meet.' "
     "During the same centuries English spelling was settling into standard forms. It did not keep up with the change, and "
     "many of the spellings that became standard belonged to sounds that speakers were giving up.",
     MAIN,
     "Many odd English spellings reflect how words sounded before a great change in the language's vowels.",
     [("English spelling became standard only after the long vowels of the language had stopped changing.", "The two happened during the same centuries, which is why they do not match."),
      ("The long vowels of English changed because spelling had not yet become standard.", "The text gives no cause for the change in the vowels."),
      ("Speakers of English changed their vowels to match the way that words were spelled.", "Speech moved away from the spellings, not toward them.")],
     "Spelling was fixed while the sounds were moving, so it preserves older pronunciations."),
    ("main_idea", "medium", "One Cathedral",
     "In 1892 and 1893 Claude Monet rented rooms across from the cathedral of Rouen, in France, and painted its front "
     "again and again. More than thirty pictures came of it. The building is the same in all of them. What differs is the "
     "hour and the weather: the stone is blue in a picture made on a clear morning, gold at sunset, and gray on a dull "
     "day. A visitor who saw one of the pictures would say that Monet had painted a cathedral. In 1895 he showed twenty "
     "together.",
     MAIN,
     "Seen side by side, Monet's pictures of a building turn out to be about light.",
     [("Monet painted the cathedral of Rouen many times because he was never satisfied with how he had drawn it.", "The pictures differ in hour and weather; nothing says that he was correcting a drawing."),
      ("Monet's pictures of Rouen record the changes made to its cathedral in the 1890s.", "The building is the same in all of them."),
      ("Monet's visitors preferred his pictures of the cathedral at sunset to those of it on dull days.", "No preference is reported.")],
     "The building never changes and the light always does, so the set shows what a single picture would hide."),
    ("main_idea", "medium", "Blue Seaweed",
     "In 1843 Anna Atkins began to publish a book on the algae of Britain. For the pictures she used a process invented "
     "the year before. She laid a dried specimen on specially treated paper and left it in the light. The paper turned "
     "deep blue wherever the light struck it and stayed pale wherever the specimen lay. Atkins's text was handwritten, and "
     "only seventeen copies are known today, but hers is considered the first book to be illustrated with photographs.",
     "According to the text, what is true about the pictures in Atkins's book?",
     "They were made without the use of a camera.",
     [("They show the algae in deep blue on pale paper.", "The colors are the other way around: pale algae on blue."),
      ("They were made by a process that Atkins had invented the year before.", "The process had been invented the year before, but the text does not say that Atkins invented it."),
      ("They were drawn by hand, like the lettering of the text.", "The text was handwritten; the pictures were made by light.")],
     "She laid the plants on the treated paper itself and let the light do the rest, with no camera between."),
    ("main_idea", "medium", "Young Faces",
     "In Roman Egypt the wrappings of a mummy might hold a portrait of the dead person, painted on a thin wooden panel and "
     "set over the face. Most of the faces are young. It was long supposed that the portraits had been painted in the "
     "sitters' youth, hung at home, and used at burial many years later. But when mummies that still had their portraits "
     "were examined with CT scans, the age of the body matched the age of the face. In Roman Egypt, the scholar Susan "
     "Walker points out, few people lived to be old.",
     MAIN,
     "The faces in the portraits look young because many of the people shown in them died young.",
     [("The portraits were painted in the sitters' youth and kept at home until they were needed.", "The CT scans tell against this older view."),
      ("The painters flattered people who had died old by giving them young faces.", "The ages of the bodies match the ages of the faces."),
      ("The portraits were often placed on the wrong mummies, as scans of the bodies have shown.", "The scans showed a match between body and portrait.")],
     "The scans replace one explanation of the young faces with another: the sitters had died at about that age."),
    ("main_idea", "medium", "The Twelve Tables",
     "Rome's early law was not written down. Priests from the upper class interpreted it, and an ordinary citizen who lost "
     "a case could not look up the rule that had defeated him. The common people pressed for a written code, and around 450 "
     "BCE Rome drew up the Twelve Tables and set them up in public. The code did not make all Romans equal; one rule forbade "
     "marriage between the classes. But a rule that anyone may read is harder to bend, and it can no longer be the private knowledge of a few.",
     MAIN,
     "The Twelve Tables mattered because they opened to everyone a knowledge of the law that a few had held.",
     [("The Twelve Tables mattered because they gave the poor of Rome the same rights as the rich.", "The text says that the code did not make all Romans equal."),
      ("The Twelve Tables were written by priests, who hoped to protect their control of the law.", "The common people pressed for the code, and it weakened the priests' control."),
      ("The Twelve Tables were soon ignored, since few ordinary Romans could look up the rules.", "Nothing says that the code was ignored; it was set up where people could read it.")],
     "The change that the text stresses is one of access: what had been private knowledge became public."),
    ("main_idea", "medium", "The Umbrella",
     "The woman beside Halina had got off the tram in the rain and left her umbrella. For three weeks Halina carried it to work "
     "and back, on the same tram at the same hour, in case. It was a nuisance, she told her friends. It was too long for "
     "her bag, and there had been no rain since. Then one morning the woman sat down across from her and said, 'Oh! You "
     "have it.' Halina handed it over. For the rest of the ride she could not think what to do with her hands.",
     MAIN,
     "Halina finds that she misses a task that she had complained about.",
     [("Halina is sorry to give up an umbrella that has kept her dry for three weeks.", "There had been no rain since the first day."),
      ("Halina is hurt that a stranger takes back an umbrella without a word of thanks.", "The text does not say whether the woman thanked her, and nothing shows that Halina is hurt."),
      ("Halina learns from her friends that a kindness is not worth so much trouble.", "Her friends give no opinion, and she carries on until the umbrella is returned.")],
     "She calls the umbrella a nuisance, yet once it is gone her hands feel empty."),
    ("main_idea", "medium", "Taking the Minutes",
     "Desmond took the minutes of the tenants' meetings because nobody else would. He had meant to write down everything, "
     "but by the third meeting he was leaving things out. When the minutes went around, Mrs. Kaur turned at once to the "
     "place where she had stood up to speak about her kitchen ceiling and had begun, to her own dismay, to cry. 'Mrs. Kaur "
     "described the leak,' it said. She folded the page and put it in her bag. After that she always sat next to Desmond.",
     MAIN,
     "By leaving something out of a record, Desmond does a kindness that Mrs. Kaur understands.",
     [("By taking careless notes, Desmond leaves out a complaint that Mrs. Kaur wanted recorded.", "The complaint about the leak is recorded; what is missing is that she cried."),
      ("Mrs. Kaur sits next to Desmond so that she can be sure his minutes are complete.", "She keeps the page and seeks his company, which suggests gratitude, not distrust."),
      ("Desmond gives up taking full notes because the meetings have become too long.", "Nothing is said about how long the meetings are.")],
     "He records the leak and not the tears. She sees what he has done, and she sits beside him from then on."),
    ("main_idea", "medium", "North of the Plate",
     "In English a cup may stand to the left of a plate, and a person who walks around the table will find it on the "
     "right. Guugu Yimithirr, an Aboriginal language of Australia, is known for giving positions by the compass. The cup is "
     "north of the plate, and it is still north of the plate when seen from the other side. To talk about even small "
     "things in this way, a speaker has to know at every moment which way north lies, and speakers are said to have an "
     "unusually good sense of direction.",
     "Based on the text, how does the usual way of giving positions in Guugu Yimithirr differ from the English way?",
     "It does not depend on where the speaker is standing.",
     [("It can be used only for things that are small and close at hand.", "Small things are given as an example; nothing limits the system to them."),
      ("It requires a speaker to carry a compass when giving directions.", "Speakers keep track of direction themselves."),
      ("It places the speaker, and not the plate, at the center of the description.", "That describes 'left' and 'right,' which change as the speaker moves.")],
     "The cup's place is 'still north of the plate when seen from the other side,' while left and right trade places."),

    ("main_idea", "hard", "Why the Night Is Dark",
     "That the sky is dark at night seems to need no explanation. Yet suppose that the universe were endless, infinitely "
     "old, unchanging, and sprinkled evenly with stars. Every line of sight would then end, sooner or later, on the surface "
     "of a star, and the whole sky would blaze. Dust between the stars would not save the darkness, for the light that it "
     "absorbed would heat it until it glowed as well. At least one of the suppositions must therefore be false; and "
     "astronomers now think that the universe had a beginning.",
     MAIN,
     "The darkness of the night sky tells us something about the nature of the universe.",
     [("The night sky is dark because dust absorbs most of the light that distant stars give off.", "The text argues that dust would heat up and glow, so it cannot be the reason."),
      ("The night sky would be darker if the stars were spread more evenly.", "In the argument, evenly spread stars belong to a sky that blazes."),
      ("Astronomers have not yet found a supposition about the universe that could account for the dark sky at night.", "A universe with a beginning is offered as the current account.")],
     "A familiar fact is turned into evidence: because the sky is dark, one of four suppositions about the universe must fail."),
    ("main_idea", "hard", "The Planet That Was Not There",
     "Uranus strayed from its predicted path, and Urbain Le Verrier inferred that an unseen planet was pulling on it. In "
     "1846 Neptune was found close to where he had said it would be. Mercury strayed too. Le Verrier reasoned as before, "
     "and astronomers spent decades looking for a planet nearer the sun, which he named Vulcan. They never confirmed one. "
     "Nothing was amiss with the form of the inference. What had failed was the theory of gravity from which Mercury's path "
     "had been predicted, as Einstein's work of 1915 made clear.",
     MAIN,
     "Reasoning that had once revealed a planet later misled because the theory behind it was incomplete.",
     [("Le Verrier failed to find Vulcan because he reasoned with less care than he had taken over Neptune.", "The text says that nothing was amiss with the form of the inference."),
      ("Mercury strays from its path because of a small planet that is too close to the sun to be seen.", "That was Le Verrier's inference, which proved false."),
      ("Einstein's work of 1915 showed that Neptune's discovery had been a matter of luck.", "Einstein's work bears on Mercury; the success with Neptune is not called luck.")],
     "The same inference worked for Uranus and failed for Mercury, and the text puts the fault in the theory of gravity."),
    ("main_idea", "hard", "The Trouble with 'Nice'",
     "People who know a little of the history of English enjoy pointing out that 'nice' once meant 'foolish,' and a few "
     "conclude that this is what the word really means. The conclusion does not survive a second step. The word came into "
     "English through French from a Latin word for 'ignorant,' so that 'foolish' was itself a departure. If age conferred "
     "authority, we should have to keep going back, to a point at which nobody would understand us. A word means what its "
     "speakers can rely on one another to understand by it.",
     MAIN,
     "A word's older meaning has no special claim to be its true one.",
     [("A word's meaning changes when speakers forget the history behind it.", "The text does not say why meanings change."),
      ("A word's first meaning is the only one on which speakers can finally rely.", "The text argues against treating age as authority."),
      ("A word such as 'nice' has changed so often that its early meanings can no longer be known.", "Two of its early meanings are given.")],
     "The appeal to age is followed one step further back, where it defeats itself; current understanding is what counts."),
    ("main_idea", "hard", "What Marshall Gave Up",
     "In 1803 William Marbury asked the Supreme Court to order the delivery of his commission as a justice of the peace. "
     "Chief Justice John Marshall's opinion held that Marbury had a right to the commission and that it was unlawful to "
     "withhold it. It then held that the Court could not give the order, because the act of Congress under which Marbury "
     "had applied was contrary to the Constitution. Marbury went away with nothing. The Court had declined a small power, "
     "and in the act of declining it had exercised a far larger one.",
     "According to the text, what larger power did the Court exercise?",
     "That of setting aside an act of Congress as contrary to the Constitution",
     [("That of deciding who had a right to be made a justice of the peace", "The opinion did find that Marbury had a right, but the larger power lies in the reason for refusing the order."),
      ("That of ordering an officer of the government to deliver a commission", "This is the small power that the Court declined."),
      ("That of refusing to hear a case brought by a person who had no legal right", "The Court heard the case and held that Marbury did have a right.")],
     "The Court refused the order because the act was 'contrary to the Constitution'; to say so was to exercise the larger power."),
    ("main_idea", "hard", "Ten Weeks in 1215",
     "Judged by what it achieved at the time, Magna Carta was a failure. It was sealed in June 1215 to make peace between "
     "King John and his rebellious barons. Ten weeks later the pope annulled it, and the country was soon at war. John died "
     "the next year. Those who governed for his nine-year-old son issued the charter again, with changes, to win back the "
     "barons; it was issued yet again in 1217, in 1225, and in 1297, when it became part of the statute law. It has lasted "
     "less because of what was agreed in 1215 than because later governments, for reasons of their own, found it useful to "
     "revive.",
     MAIN,
     "Magna Carta owes its importance to its later revivals more than to anything that it achieved in 1215.",
     [("Magna Carta failed because the barons who had demanded it would not keep to its terms.", "The text names the pope's annulment, not the barons' conduct."),
      ("Magna Carta kept the peace in England until a pope, ten weeks after it was sealed, declared that it had no force.", "Its failure to make peace is the text's point, and what the text adds is the story of its revivals."),
      ("Magna Carta was reissued so often that its first purpose was forgotten.", "The later governments had their own reasons; nothing says that the first purpose was forgotten.")],
     "The charter failed in 1215, and the last sentence credits its survival to the governments that revived it."),
    ("main_idea", "hard", "On Precedent",
     "A judge who follows an earlier decision only when she agrees with it is not following it at all; she is remarking "
     "that someone else got there first. The duty has content only in those cases that she would, left to herself, have "
     "decided otherwise. For that reason it can look absurd from outside, as though courts were being asked to repeat what "
     "they take to be mistakes. Its defenders need not claim that old decisions are wise. They need only point out that "
     "people have signed contracts, built houses, and made wills in the belief that the law would stay where it was.",
     MAIN,
     "The duty to follow precedent matters where a judge disagrees, and people's reliance on it is its defense.",
     [("The duty to follow precedent rests on the likelihood that earlier judges were wise.", "Its defenders, the text says, need not claim that old decisions are wise."),
      ("The duty to follow precedent asks courts to repeat their mistakes and so cannot be defended.", "It can look absurd from outside, but the text goes on to defend it."),
      ("The duty to follow precedent is met most fully when a judge finds that she agrees with an earlier decision.", "In that case, the text says, she is not following it at all.")],
     "The first half says when the duty has content; the second half gives its defense, which is that people rely on settled law."),
    ("main_idea", "hard", "Migrant Mother",
     "Dorothea Lange spent about ten minutes in the pea pickers' camp at Nipomo, California, in March 1936, and one of the "
     "pictures that she took there became one of the best-known images of the Great Depression. It has been asked to stand for all "
     "mothers and all migrants. Lange, by her own account, did not ask the woman's name or her history. Nor, it "
     "seems, did the picture's admirers feel the lack. Not until 1978 did a newspaper identify her as Florence Owens "
     "Thompson, who told an interviewer that she wished the photograph had never been taken.",
     MAIN,
     "A picture admired for what it represented left the actual person in it unknown for decades.",
     [("A picture became famous because its admirers were moved by the life story of the woman whom it showed.", "Her history was not known, and the text says that admirers did not seem to miss it."),
      ("A photographer hid the name of a woman who had asked not to be identified.", "Lange did not ask for the name; nothing says that she hid it."),
      ("A picture taken in haste misled the public about conditions in the camps.", "The text questions what was left unasked, not the picture's accuracy about the camps.")],
     "The picture stood for 'all mothers and all migrants,' while the one woman in it went unnamed until 1978."),
    ("main_idea", "hard", "Where the Picture Stops",
     "It is often said that a painter chooses and that a camera merely records. The critic Leila Haddad finds the contrast "
     "too easy. A painter, she writes, begins with an empty surface and adds to it, whereas a photographer begins with "
     "everything and takes away: by standing here and not there, by waiting, above all by deciding where the picture will "
     "stop. What lies outside the frame has been refused as firmly as anything that a painter declines to paint. The "
     "difference is that viewers, who take the photograph for a piece of the world, seldom think to ask about it.",
     MAIN,
     "Haddad holds that photographs depend on choices as paintings do, though viewers are slower to notice them.",
     [("Haddad holds that photographs are less truthful than paintings, since something is always left out of them.", "She says that painters refuse things too; she does not rank the two by truthfulness."),
      ("Haddad holds that a camera records whatever is before it, while a painter must choose.", "This is the contrast that she finds too easy."),
      ("Haddad holds that viewers ought to prefer paintings, whose makers' choices are easier to see.", "She says what viewers seldom ask, not what they should prefer.")],
     "She replaces 'chooses' against 'records' with adding against taking away, and says that only the second kind of choice goes unnoticed."),
    ("main_idea", "hard", "Knots",
     "The officials of the Inca Empire kept records on quipus, cords hung with knotted strings. Leslie Leland Locke is "
     "credited with showing that on many quipus the kind of knot and its position on the string stand for numbers, written, "
     "like ours, in tens. The achievement is easily overstated. Some quipus do not fit the pattern, and the colors and "
     "fibers of the cords may have carried a meaning that no one can now read. Even where the numbers are clear, to learn "
     "that a string says 731 is not to learn what there were 731 of.",
     "According to the text, what is true about Locke's work?",
     "It made quantities on many quipus readable without revealing what had been counted.",
     [("It showed that the colors of the strings stood for the kinds of things being counted.", "The meaning of the colors, if they had one, cannot now be read."),
      ("It established that Inca officials used quipus for numbers and for nothing else.", "Some quipus do not fit the numerical pattern."),
      ("It has been shown to be mistaken, since some quipus do not follow the pattern he described.", "The work holds for many quipus; it is overstated, not refuted.")],
     "The last sentence draws the limit: a string may be read as 731 while the thing counted stays unknown."),
    ("main_idea", "hard", "The Missing Pages",
     "In parts of the Grand Canyon, a layer of sandstone lies directly on rock that is more than a billion years older. "
     "Nothing in between records the time that passed. One is tempted to say that nothing happened. But rock does not fail "
     "to accumulate over a billion years without a reason, and what had accumulated does not remove itself. The gap "
     "resembles a place in a book where pages have been torn out more than it does a place where pages were left blank. On "
     "what did the tearing, whether glaciers or a long series of smaller upheavals, geologists have yet to agree.",
     MAIN,
     "The gap in the rocks is itself a sign of events, though which ones is disputed.",
     [("The gap in the rocks marks a time of more than a billion years in which little happened.", "The text presents this as a temptation and then argues against it."),
      ("The gap in the rocks was left by glaciers, which scraped the missing layers away.", "Glaciers are one of two explanations on which geologists do not agree."),
      ("The gap in the rocks has led geologists to doubt the ages that they had given to the layers above and below it.", "The dispute is over the cause of the gap, not the ages of the rocks.")],
     "Pages torn out, not left blank: something removed the record, and what it was remains in dispute."),
    ("main_idea", "hard", "The Colonel's Postscript",
     "Colonel Prewitt's letter of apology was, his niece thought, a model of its kind. It regretted that words had been "
     "spoken. It regretted that they had been taken as they had been taken. It expressed a confidence, which she had done "
     "nothing to encourage, that the matter might now be considered closed; and only in the postscript, where he asked "
     "whether her roses had come through the frost, did she hear a man who had lain awake. Harriet sat down at once and "
     "answered the postscript.",
     MAIN,
     "Harriet finds in an afterthought the feeling that the formal apology lacks, and she replies to that.",
     [("Harriet is so offended by a formal apology that she writes back about her roses in order to insult its author.", "She answers at once because the postscript has touched her."),
      ("Harriet is persuaded by the careful phrases of a letter that her uncle regrets what he said.", "The careful phrases avoid saying so; the postscript is what moves her."),
      ("Harriet's uncle admits in a postscript that he, and not she, had been at fault.", "The postscript only asks about her roses.")],
     "The body of the letter regrets without admitting anything; the question about the roses is where she hears him."),
    ("main_idea", "hard", "Pencil",
     "It had always been Vikram's practice to mark the errors in an examination paper in pencil, and lightly, as though they "
     "might yet be withdrawn. His colleagues used ink. In his twenty-sixth year at the board a new clerk, meaning to be "
     "helpful, mentioned that the candidates never saw their papers again; the marks were copied onto a form and the papers "
     "burned. He might as well use whatever came to hand. Vikram thanked her, and he thought about it through most of the "
     "afternoon. Then he sharpened three pencils for the morning.",
     MAIN,
     "Vikram keeps to a gentle habit although he has learned that no candidate will ever benefit from it.",
     [("Vikram decides to change a habit after he learns that it has been a waste of effort.", "He sharpens pencils for the morning, so he means to go on as before."),
      ("Vikram discovers that candidates have been hurt by the way in which he marked their errors.", "The candidates never see the marks."),
      ("Vikram resents the advice of a new clerk who thinks that his work is careless.", "He thanks her, and she means to be helpful; she does not call his work careless.")],
     "The clerk's news removes any practical reason for the light pencil marks, and he sharpens his pencils anyway."),
    ("main_idea", "hard", "A Date in Charcoal",
     "The eruption that buried Pompeii was long dated to August 24 of the year 79. Autumn fruit and heavy clothing found in "
     "the ruins had already raised doubts when, in 2018, archaeologists announced a note in charcoal on the wall of a house, "
     "with a date that corresponds to October 17. Charcoal, it was said, soon rubs away, and so the note must have been "
     "fresh when the ash fell. But the note does not name the year; and a study at the site has since found that such "
     "writing can last for more than twelve months.",
     MAIN,
     "A note that seemed to settle the date of an eruption turns out to leave it open.",
     [("A note found in 2018 proves that the eruption took place in October and not in August.", "The last sentence gives two reasons why the note does not prove this."),
      ("The discovery of a note in charcoal has shown that evidence from fruit and clothing was misleading.", "The note, if anything, agreed with that evidence for autumn."),
      ("A study of charcoal has confirmed that the eruption took place on August 24.", "The study weakens an argument for October; it does not establish August.")],
     "The turn at 'But' undoes the argument: with no year given and charcoal that lasts, the note could be from an earlier October."),
    ("main_idea", "hard", "A Pause for Thought",
     "Speakers are advised to rid themselves of 'um.' The linguist Tomasz Wilk asked what listeners make of it. His "
     "volunteers sat before pictures of two objects, one just mentioned and one new, and followed recorded instructions. "
     "When the voice said 'Click on the, um,' their eyes moved toward the new object before it was named. Wilk does not "
     "conclude that hesitation is a virtue, or that speakers put it there as a signal. His claim is narrower. People tend to "
     "hesitate before what is hard to say, and those who listen to them have learned as much.",
     MAIN,
     "Listeners treat a hesitation as a clue to what is coming, whether or not the speaker meant it as one.",
     [("Speakers hesitate on purpose in order to warn their listeners that something new is about to be named.", "Wilk does not conclude that speakers put the hesitation there as a signal."),
      ("Speakers who say 'um' are easier to follow than speakers who do not.", "Wilk does not conclude that hesitation is a virtue."),
      ("Listeners lose track of what a speaker has mentioned when an instruction is interrupted.", "The hesitation helped them: their eyes moved to the new object early.")],
     "The volunteers looked toward the new object on hearing 'um,' which shows them using the hesitation as evidence."),
]


# (tier, title, text ending in a blank, right completion, [(wrong, why)], explanation)
COMPLETIONS = [
    ("easy", "Scars on the Moon",
     "Rocks from space have struck both Earth and the moon throughout their history. On Earth, wind, water, and the slow "
     "movement of the crust wear old craters away or bury them. The moon has no wind and no flowing water, and its crust "
     "stays where it is. This difference helps to explain why ______",
     "the moon's surface shows far more craters than Earth's does.",
     [("fewer rocks from space have ever fallen on Earth than on the moon.", "The difference described is in what happens to craters afterward, not in how many rocks fall."),
      ("the craters on the moon are wearing away faster than those on Earth.", "The moon lacks the wind and water that wear craters away."),
      ("craters are easier to find on Earth.", "Craters on Earth are worn away or buried, which makes them harder to find.")],
     "Earth loses its craters and the moon keeps them, so the moon shows more."),
    ("easy", "Feather and Hammer",
     "On Earth a dropped feather drifts down slowly because the air pushes against it. In 1971 the astronaut David Scott "
     "stood on the moon, where there is almost no air at all. He held out a hammer and a feather at the same height and let "
     "go of both at once. People watching the broadcast saw ______",
     "the two objects land side by side at the same time.",
     [("the hammer land well before the feather did.", "That would happen on Earth, where air slows the feather."),
      ("the feather land first because it was so much lighter than the hammer.", "Being light does not make an object fall faster."),
      ("both objects stay where he had let go of them.", "The moon has gravity, so dropped objects fall.")],
     "Only air makes the feather lag behind. Without it, the two fall together."),
    ("easy", "Old Light",
     "Light from the Andromeda Galaxy takes about 2.5 million years to reach Earth. On a dark night with no moon, the "
     "galaxy can be seen without a telescope as a faint smudge. A person who finds it tonight is therefore seeing it ______",
     "as it was about 2.5 million years ago.",
     [("as it will look some 2.5 million years from now.", "The light left the galaxy in the past; it cannot show the future."),
      ("exactly as it is at the moment of looking.", "Light that is leaving the galaxy now has not yet arrived."),
      ("as it looked to the first people who used telescopes.", "They saw light that arrived in their own time, and the text gives the age of the light in millions of years.")],
     "The light that arrives tonight set out 2.5 million years ago and shows the galaxy as it was then."),
    ("easy", "Shells on the Summit",
     "Near the top of Mount Everest, climbers walk on limestone that contains broken pieces of trilobites and other animals "
     "that lived in the sea. Rock of this kind forms from material that settles to the seafloor and hardens there. The rock "
     "at the top of the world's highest mountain must therefore once have been ______",
     "part of the floor of a sea, in which the remains of these animals were buried.",
     [("under a sea deep enough to cover the mountain at its present height.", "The rock formed on a seafloor and was raised later; no sea needed to be that deep."),
      ("the home of animals that had left the sea to live on land.", "The text says that these animals lived in the sea."),
      ("carried up the mountain by the people who first climbed it.", "The limestone is part of the mountain itself.")],
     "Limestone with sea animals in it forms on the seafloor, so the summit rock began there."),
    ("easy", "River River",
     "Several rivers in Britain are called the Avon. In Welsh, which comes down from the language spoken in much of Britain "
     "before English arrived, the word for 'river' is 'afon.' The newcomers who spoke English seem to have heard this word "
     "and taken it for a name. A person who says 'the River Avon' today is therefore, in a way, ______",
     "saying the word 'river' twice.",
     [("using the oldest English word for a river.", "The word came from the language that was spoken before English arrived."),
      ("naming the first people who settled beside it.", "The word meant 'river'; it was not the name of a people."),
      ("speaking of a different river from the one that the newcomers saw.", "The name has stayed with the river; only its meaning was lost.")],
     "'Avon' comes from a word that already meant 'river,' so the full name repeats it."),
    ("easy", "The Wrong Blue",
     "Prussian blue, a deep blue paint, was first made in Berlin in about 1706. A dealer offers a museum a landscape that he "
     "says was painted in Holland in 1650. Tests at the museum's laboratory show that the artist used Prussian blue for the "
     "sky, and that nothing in the picture was added later. The museum should conclude that ______",
     "the picture is not as old as the dealer says.",
     [("the dealer painted the picture himself.", "The tests show only that the date is wrong, not who the painter was."),
      ("the paint must have been invented in Holland.", "The text says that it was first made in Berlin, in about 1706."),
      ("the picture was painted in Berlin and then taken to Holland.", "Once it had been invented, the paint could have been used anywhere.")],
     "A picture that contains a paint first made in about 1706 cannot date from 1650."),
    ("easy", "Five of Nine",
     "By the rules of the Elm Grove town council, a vote counts only if at least five of the nine members are in the room when "
     "it is taken. On Tuesday six members came. Before the vote on a new playground, two of them left to catch a train. The "
     "four who remained all voted in favor. Under the council's rules, the playground ______",
     "has not been approved, because too few members took part in the vote.",
     [("has been approved, because six members had come to the meeting that evening.", "The rule counts the members in the room when the vote is taken, and only four were left."),
      ("has been approved, because nobody voted against it.", "A vote without five members present does not count, whatever its result."),
      ("has been rejected, because two members walked out to show that they were against it.", "They left to catch a train, and a vote that does not count cannot reject anything.")],
     "Four members are fewer than the five required, so the vote does not count."),
    ("easy", "Second Ring",
     "Tunde told his sister that he didn't care at all whether he got the part. Then the phone rang. He knocked over a chair "
     "and a glass of water and had the phone in his hand before the second ring. His sister went to get a towel. She said "
     "nothing. She had known for years that when Tunde said he didn't care, ______",
     "he cared very much.",
     [("he was hoping that someone else would answer the phone.", "He rushes to answer it himself."),
      ("he had already forgotten the matter.", "He knocks over a chair to reach the phone, so the matter is on his mind."),
      ("he wanted to be left alone.", "Nothing in the scene shows him avoiding his sister or the caller.")],
     "His dash for the phone gives him away, and his sister is not surprised by it."),
    ("easy", "The Dog at Number Nine",
     "The dog at number nine barked at the mail carrier, at the neighbors, and at the wind. On the night that a pipe burst in "
     "the cellar, he barked for an hour, and nobody got up to look. 'But he barks at everything,' the family said in the "
     "morning, standing in the water. The trouble with a dog that barks at everything is that ______",
     "nobody can tell when something is really wrong.",
     [("he falls silent just when he is needed.", "On the night of the burst pipe he barked for an hour."),
      ("he cannot hear a pipe burst over the noise that he makes.", "He seems to have noticed the pipe, since he barked for an hour."),
      ("his family has to get up several times a night to look for the cause.", "The family did not get up.")],
     "The family had stopped listening, so the one bark that mattered meant nothing to them."),
    ("easy", "Cracks in the Stone",
     "When a muddy puddle dries, its surface shrinks and splits into many-sided plates. A geologist breaks open a slab of "
     "ancient rock and finds the same pattern of cracks preserved inside it, filled in with sand. The most likely explanation "
     "is that, long before it became rock, the mud ______",
     "was wet for a time and then dried out in the open air.",
     [("lay at the bottom of a deep lake that never dried.", "Cracks of this kind form when mud dries out."),
      ("was broken into plates by the feet of passing animals.", "Feet would leave prints; the pattern is the one that drying mud makes."),
      ("was melted by the heat of a volcano that erupted nearby.", "The pattern matches mud that has dried, and nothing suggests a volcano.")],
     "The pattern is the one that drying mud makes today, so the ancient mud must have dried."),
    ("easy", "What to Call a Fizzy Drink",
     "A researcher asked five hundred people in one county what they call a sweet, fizzy drink. Most of those over sixty said "
     "'tonic.' Nearly everyone under thirty said 'soda,' and few of them had ever heard 'tonic' used in this way. Suppose that "
     "people keep the word that they learned when they were young. Fifty years from now, the word most often heard in the "
     "county will probably be ______",
     "soda, because most of the people who say 'tonic' will no longer be there.",
     [("tonic, because the young will take it up as they grow older.", "The text supposes that people keep the word that they learned when young."),
      ("tonic, because more than half of those asked in the survey used it.", "Most of those over sixty used it; nothing says that most of all those asked did."),
      ("either word, because each of them is used by about half of the county.", "Use is divided by age, and only one of the two groups will still be there.")],
     "If nobody changes words, today's young speakers will carry 'soda' with them as the older speakers pass away."),
    ("easy", "Under the Floor",
     "Workers who lifted the stone floor of a ruined house found a coin pressed into the clay beneath it. The coin had been "
     "struck in the year 214. The clay showed no sign that the floor had ever been taken up and laid again. The coin tells "
     "archaeologists that the floor was laid ______",
     "no earlier than the year 214.",
     [("some years before the year 214.", "A coin made in 214 could not lie beneath a floor that was already in place."),
      ("in the year 214 and at no other time.", "The coin might have been old when it was lost."),
      ("by the same people who had struck the coin.", "A coin passes through many hands and says nothing about who laid a floor.")],
     "The coin must have existed before the floor covered it, but it could have been in use for years by then."),

    ("medium", "No Old Age Yet",
     "Red dwarfs are small, dim stars that burn their fuel very slowly. Such a star is expected to last many times longer than "
     "the 13.8 billion years for which the universe has existed. Astronomers have worked out how one ought to change as it "
     "finally runs down, but nobody has ever observed the process. This is not because the stars are scarce, for they are the "
     "most common kind in the sun's neighborhood. It is because ______",
     "the universe is still too young for any red dwarf to have reached that stage.",
     [("red dwarfs burn too fast to be watched as they change.", "The text says that they burn their fuel very slowly."),
      ("a red dwarf does not change at all, however long it lasts.", "Astronomers have worked out how one ought to change in the end."),
      ("most red dwarfs ran down before there were astronomers to see them.", "They last many times longer than the universe has existed, so none has run down.")],
     "If the stars outlast the present age of the universe many times over, not one of them can have run down so far."),
    ("medium", "Which Way the Tail Points",
     "A comet's tail looks like the smoke of a passing train, but the comparison misleads. The tail is gas and dust pushed off "
     "the comet by the sun's light and by a stream of particles from the sun. It therefore points away from the sun, whichever "
     "way the comet is traveling. When a comet has swung around the sun and is heading back into deep space, its tail "
     "generally ______",
     "stretches out in front of it, in the direction of its travel.",
     [("trails behind it and marks the way that it has come.", "That is how smoke behaves; the tail points away from the sun, which is now behind the comet."),
      ("points back at the sun that it has just passed.", "The sun's light and particles push the tail away from the sun."),
      ("disappears, since the sun is no longer in front of the comet.", "Sunlight still reaches the comet from behind and pushes the tail outward.")],
     "The sun is behind the departing comet, and away from the sun is the direction in which the comet is moving."),
    ("medium", "A Temporary Match",
     "Seen from Earth, the moon and the sun look almost the same size. That is why the moon can sometimes hide the sun "
     "completely. The match will not last. Each year the moon moves about 3.8 centimeters farther from Earth, and the farther "
     "away it is, the smaller it looks. A time will come, hundreds of millions of years from now, when the moon ______",
     "can no longer cover the whole of the sun.",
     [("no longer passes between Earth and the sun.", "The moon's path will still take it between the two; it will only look smaller."),
      ("hides the sun for much longer than it does at present.", "A smaller-looking moon covers less of the sun, not more."),
      ("looks the same size as the sun from every place on Earth.", "The match in size is what is being lost.")],
     "As the moon looks smaller and smaller, it must at last look too small to cover the sun."),
    ("medium", "Io Is Late",
     "Io, one of Jupiter's moons, slips into the planet's shadow at regular intervals. In the 1670s the astronomer Ole Rømer "
     "found that the interval seemed to grow longer whenever Earth was moving away from Jupiter and shorter whenever it was "
     "approaching. Io could hardly be adjusting its motion to suit Earth's. Rømer concluded that the news of each eclipse was "
     "sometimes delayed, because light ______",
     "needs more time to cross the distance when the planets are farther apart.",
     [("reaches Earth in the same instant in which it leaves Jupiter.", "If light arrived at once, the distance would make no difference."),
      ("slows down when it has passed through a planet's shadow.", "The change goes with the distance to Earth, not with the shadow."),
      ("travels faster toward Earth than it does away from it.", "The text offers no comparison of directions; the distance alone explains the delay.")],
     "The farther Earth has moved, the farther the light must travel, and the later the eclipse seems to happen."),
    ("medium", "A Wave from Nowhere",
     "In January 1700 a tsunami flooded towns on the coast of Japan. Such waves usually follow an earthquake, but nobody there "
     "had felt one. On the other side of the Pacific, in what is now Washington State, stands of red cedar were killed when "
     "the land beneath them suddenly dropped and the tide came in. The last ring that the trees grew was that of 1699. Taken "
     "together, the two pieces of evidence suggest that the wave in Japan ______",
     "was sent across the ocean by an earthquake in North America.",
     [("crossed the Pacific and killed the cedars of Washington.", "The cedars were killed when the land beneath them dropped, which points to an earthquake on their own coast."),
      ("was caused by a storm that struck both coasts in the same month.", "A storm would not make the land drop."),
      ("came long before the cedars of Washington were killed.", "The last ring is that of 1699, so the trees died at about the time of the wave.")],
     "Sudden sinking of the land is a sign of a great earthquake, and its date fits a wave whose earthquake nobody in Japan felt."),
    ("medium", "The Young Seafloor",
     "Some rocks of the continents are about four billion years old, but hardly any part of the ocean floor is older than 200 "
     "million years. New ocean floor is always forming along undersea ridges. Elsewhere, old floor sinks beneath the edges of "
     "neighboring plates and returns to Earth's interior. The ocean floor is young, then, not because the oceans are young "
     "but because ______",
     "it is destroyed as steadily as it is made.",
     [("it forms far more slowly than the continents did.", "The text says that new floor is always forming, and slow growth would not remove the old floor."),
      ("the oldest parts of it have been raised to form continents.", "The text says that old floor sinks into the interior."),
      ("the ridges have only recently begun to make it.", "Nothing suggests that the ridges are new; what is missing is the old floor.")],
     "Old floor is continually carried down into the interior, so little of it survives for long."),
    ("medium", "The Harbor in the Field",
     "During the last ice age, a thick sheet of ice pressed down the land that is now Finland. The ice melted thousands of "
     "years ago, but the land, freed of the weight, is still rising out of the sea, in some places by nearly a centimeter a "
     "year. On such a coast, a harbor that was built at the water's edge seven hundred years ago would today most likely be "
     "______",
     "some distance inland, on dry ground.",
     [("deep under the water of the sea.", "The land has been rising out of the sea, not sinking into it."),
      ("still at the water's edge, since the ice melted before it was built.", "The land has gone on rising long after the ice melted."),
      ("covered once more by a sheet of ice.", "The ice melted thousands of years ago, and nothing suggests that it returned.")],
     "Seven centuries at nearly a centimeter a year lifts the old shore by several meters and leaves the harbor high and dry."),
    ("medium", "Island Glass",
     "Obsidian, a natural glass that makes sharp blades, can be traced to its source by its chemistry. In Franchthi Cave, on "
     "the mainland of Greece, archaeologists have found pieces that came from Melos, an island, in layers about fifteen "
     "thousand years old. No obsidian could have reached the mainland from Melos without crossing open water. The find is "
     "therefore early evidence that people in the region ______",
     "had some kind of boat in which they could cross a stretch of sea.",
     [("had settled permanently on the island of Melos.", "People could have visited the island for its glass without living there."),
      ("made better tools than people living farther inland did.", "The find shows where the glass came from, not how the tools compared."),
      ("had learned to make glass of their own from sand.", "Obsidian is a natural glass, and this obsidian came from Melos.")],
     "Glass from an island in a mainland cave means that somebody carried it across the water."),
    ("medium", "Ten to One",
     "In the fourteenth century BCE a merchant ship sank off the coast of what is now Turkey. Divers have recovered from it "
     "about ten tons of copper and one ton of tin. Bronze, the metal of the age's best tools and weapons, was made by melting "
     "roughly nine or ten parts of copper with one part of tin. The proportions of the cargo suggest that whoever ordered it "
     "______",
     "meant to have the two metals melted together to make bronze.",
     [("had asked for more tin than the ship could carry.", "Nothing shows that the tin fell short of what was ordered."),
      ("wanted to sell the two metals to different buyers.", "The match with the recipe for bronze suggests that the metals were to be used together."),
      ("did not know which of the two metals was worth more.", "The text says nothing about what the metals were worth.")],
     "Ten parts to one is the recipe for bronze, and a buyer is unlikely to have reached it by accident."),
    ("medium", "The Child in Grave Nine",
     "In an ancient cemetery the archaeologist Miriam Oyelaran found that most graves held nothing but bones. Grave nine held "
     "two hundred shell beads and a copper pin, and the person buried in it was a child of about three. An adult may be given a "
     "rich burial because of what he or she did in life. A child of three has had no time to earn one. Oyelaran suggests that "
     "in this community high rank was, at least sometimes, ______",
     "passed down from parents to children instead of being earned.",
     [("given only to people who had lived long lives.", "The child had lived about three years."),
      ("shown by burying the dead with nothing at all.", "The child's rich grave is taken as the sign of rank, and the empty graves are the ordinary ones."),
      ("lost by a family when one of its children died.", "The child was buried with honor, which does not suggest a loss of rank.")],
     "If the child could not have earned the honor, it must have come from the family."),
    ("medium", "Rhymes That Failed",
     "Shakespeare rhymed 'haste,' 'taste,' and 'waste' with 'last.' To most listeners today these pairs do not rhyme at all. He "
     "wrote for the ear, and for audiences who would have noticed a clumsy rhyme as quickly as we do. It is hard to believe "
     "that he failed to find a better word on each of these occasions. The simpler explanation is that ______",
     "the words sounded more alike to his audiences than they do to listeners today.",
     [("his audiences paid less attention to sound than audiences do now.", "The text says that they would have noticed a clumsy rhyme as quickly as we do."),
      ("the words were spelled in a different way when his works were first printed.", "Rhyme depends on sound, and a change of spelling alone would not explain it."),
      ("he chose words that did not rhyme in order to surprise his listeners.", "The text calls these pairs rhymes and offers no sign that he meant them to jar.")],
     "If neither the poet nor the audience was careless, then it is the pronunciation that has changed."),
    ("medium", "Cupid Under the Paint",
     "In 1979 art historians learned that a painted Cupid lay hidden under the blank wall in a picture by Johannes Vermeer. "
     "They assumed that Vermeer had changed his mind and covered it. When the picture was cleaned some forty years later, "
     "conservators found that the Cupid had been varnished, as a finished painting is, and that dirt had gathered on the "
     "varnish before the wall was painted over it. The new evidence indicates that the Cupid was covered ______",
     "by somebody else, long after Vermeer had finished the picture.",
     [("by Vermeer, while he was still at work on the picture.", "The varnish shows that the picture was finished before the Cupid was covered."),
      ("before the paint of the rest of the picture had time to dry.", "Varnish and a layer of dirt had come first, and dirt takes time to gather."),
      ("in 1979, by the art historians who had found it.", "They found the Cupid already hidden under the paint.")],
     "Varnish marks a finished picture, and dirt on the varnish means that years had gone by."),
    ("medium", "The Violet Bedroom",
     "Vincent van Gogh painted his bedroom three times. In a letter about the first of the pictures he called the walls pale "
     "violet. In the one that hangs in Chicago today they are blue. Conservators examined a tiny flake of its paint. The upper "
     "side was blue. The underside, which no light had reached for more than a century, was purple. The likeliest explanation "
     "of the mismatch between letter and painting is that ______",
     "light has gradually turned the surface of the paint from violet to blue.",
     [("the painter went over the walls in blue after sending the letter.", "A coat of blue over violet would be a second layer; one flake that differs from top to bottom suggests a change in the paint."),
      ("the letter uses 'violet' for the color that most people call blue.", "The underside of the flake is purple, which agrees with his description."),
      ("the painting in Chicago is a copy made by someone who had not read the letter.", "The hidden purple shows that this painting was made with the color that the letter describes.")],
     "The paint is still purple where no light could reach it, so the surface must once have been purple too."),
    ("medium", "The Bargain in a Patent",
     "An inventor who keeps a process secret may profit from it for as long as the secret lasts. An inventor who wants a patent "
     "has to publish a description clear enough for others to follow. In return, he or she may stop anyone else from using the "
     "invention for a limited term, commonly twenty years. The law's bet is that when the term is over, the public will "
     "______",
     "be free to use an invention that it might otherwise never have learned of.",
     [("have to find out for itself how the invention works.", "The published description explains how it works."),
      ("go on paying the inventor for as long as the invention is useful.", "The inventor's control lasts only for a limited term."),
      ("prefer inventions that were kept secret to those that were patented.", "The bargain is meant to bring secrets into the open; nothing is said about what people prefer.")],
     "The inventor trades a secret for a limited term of control; when the term ends, the public has both the knowledge and the use of it."),
    ("medium", "Fireworks in June",
     "The Constitution of the United States forbids both Congress and the states to make an act a crime after it has been done. "
     "Suppose that a state passes a law making it a crime, from July 1 on, to sell a certain kind of firework. A shopkeeper "
     "sold a case of them on June 20, in full view of the street, and never sold any again. For the sale in June, the "
     "shopkeeper ______",
     "cannot be convicted, since the sale was not a crime when it was made.",
     [("can be convicted, since the sale was made openly and would be easy to prove.", "How easily a sale can be proved does not matter if it was no crime when it was made."),
      ("can be convicted only if the trial begins after July 1.", "What matters is the date of the sale, not the date of the trial."),
      ("must pay a smaller fine than people who sold fireworks in July.", "The sale was not a crime when it was made, so the new law allows no punishment for it.")],
     "The sale came before the law took effect, and a later law may not turn it into a crime."),
    ("medium", "The Forgotten Clause",
     "The town's emergency water law had a last line that few people read: the law would expire after three years unless the "
     "council voted to renew it. The drought broke in the second winter, and the council turned to other things. Nobody spoke "
     "against the law or moved to repeal it. In the fourth summer a woman was charged with watering her roses. To have the "
     "charge dismissed, her lawyer had only to show that ______",
     "the council had let three years go by without voting to renew the law.",
     [("the council had voted to repeal the law once the drought was over.", "Nobody moved to repeal it, and no repeal was needed."),
      ("the drought had been less serious than the council had feared.", "The law expired because of its last line, not because of the weather."),
      ("few people in the town had read the last line of the law.", "The law expired whether or not anyone had read the line.")],
     "Without a vote to renew it, the law ended after three years, so by the fourth summer there was no law to break."),
    ("medium", "Fourteen Hands",
     "The citizens of ancient Athens could vote to send a man away for ten years, each scratching a name on a broken piece of "
     "pottery. In one well archaeologists found 190 of these pieces, all with the name of the politician Themistocles. A study "
     "of the handwriting showed that only fourteen people had done the writing. The pieces, it seems, had been prepared in "
     "advance to be handed out. They suggest that at least some of the opposition to Themistocles was ______",
     "organized by a group that had made its plans before the vote.",
     [("limited to the fourteen citizens who had done the writing.", "The pieces were made to be handed out, so others were expected to use them."),
      ("so strong that 190 citizens wrote his name without being asked.", "Fourteen people wrote all 190 pieces."),
      ("invented long afterward by writers who disliked him.", "The pieces themselves are evidence of opposition at the time.")],
     "Ready-made votes in a few hands point to a group that planned its campaign."),
    ("medium", "Common and Odd",
     "When an English verb is rarely used, its past form is rarely heard, and speakers who are unsure of it fall back on the "
     "usual '-ed.' In this way irregular verbs become regular over the years. A form that people hear every day, on the other "
     "hand, is hardly likely to be forgotten or replaced. It should be no surprise, then, that the verbs with the oddest forms "
     "in English today are ______",
     "among the ones that people use most, such as 'be,' 'have,' and 'go.'",
     [("mostly words that few people have occasion to use, except in writing.", "Rarely used verbs are the ones that tend to become regular."),
      ("mainly recent additions that have not yet had time to become regular.", "The argument is about how often verbs are used, not about when they entered the language."),
      ("about as common, on the whole, as verbs that take the usual '-ed.'", "If daily use protects odd forms, the verbs that keep them should be more common than most.")],
     "Constant use protects an irregular form, so the irregular verbs that survive should be very common ones."),
    ("medium", "The Other Key",
     "Mr. Lindqvist gave the new tenant a key and told her, as he told all of them, that there was no other. In October she "
     "locked herself out. He came down in his slippers, looked at her for some time, and took a second key from his own ring. "
     "'There is no other key,' he said again, as he opened her door. From this she understood that ______",
     "she was being trusted to keep his secret.",
     [("he had forgotten what he told her when she moved in.", "He repeats the same words, so he has not forgotten them."),
      ("he meant to charge her for the second key.", "He says nothing about money."),
      ("she would have to find another place to live before long.", "He lets her in; nothing in his manner threatens her.")],
     "He says what is plainly untrue while holding the key, which amounts to asking her to say the same to others."),
    ("medium", "Twenty Years Married",
     "In rehearsal the two actors quarreled about everything: the pace, the pauses, who should cross the stage first. The "
     "director, Anjali Rao, listened with her chin on her hand. Her assistant offered to calm them down. 'Please don't,' said "
     "Rao. The scene was between a husband and wife who had been quarreling for twenty years, and until that week it had been "
     "______",
     "too polite to be believed.",
     [("the one scene in the play that needed no more work.", "Rao is glad of a change, so the scene had been lacking something."),
      ("cut short each time the two actors began to argue.", "The arguments are what is new this week."),
      ("so full of anger that the audience might be upset by it.", "If it had already been full of anger, Rao would not have needed the actors' quarrels.")],
     "Rao lets the quarrel run because it gives the scene what it had been missing: a couple who sound as if they fight."),

    ("hard", "Four in a Thousand",
     "When a planet passes in front of its star, the star dims slightly, and a telescope can record the dip. We see such a "
     "passage only if the planet's orbit happens to lie almost edge-on to us. For a planet as far from its star as Earth is "
     "from the sun, the chance of this is about one in two hundred. Suppose, then, that a survey of a thousand stars like the "
     "sun records four such planets. The sensible conclusion is that ______",
     "planets of this kind are common, and that the survey missed most of them.",
     [("only about four in a thousand stars like the sun have a planet of this kind.", "This treats the planets that were seen as if they were all that there are."),
      ("planets of this kind usually have orbits that lie edge-on to us.", "Edge-on orbits are the rare ones, about one in two hundred."),
      ("the survey was at fault, since it ought to have recorded about two hundred.", "One chance in two hundred for each planet means about five in a thousand stars even if every star had one.")],
     "If each planet has one chance in two hundred of being seen, four sightings among a thousand stars point to hundreds of planets."),
    ("hard", "A New Star in 1054",
     "Photographs taken some years apart show that the cloud of gas called the Crab Nebula is spreading. Early in the "
     "twentieth century, astronomers used the rate of its spreading to work out when the cloud must have been a single point, "
     "and arrived at a time about nine hundred years earlier. In 1054 Chinese observers had recorded a new star in the same "
     "part of the sky, bright enough to be seen by day. Neither date was derived from the other, and so their agreement is "
     "good reason to think that ______",
     "what the observers recorded in 1054 was the explosion from which the nebula came.",
     [("the Chinese observers saw the nebula much as it appears in photographs today.", "They recorded a bright star; the cloud had not yet spread."),
      ("the nebula has spread more slowly since photographs of it were first taken.", "The agreement of the two dates says nothing about a recent change of speed."),
      ("the astronomers had chosen a rate of spreading that would fit the Chinese record.", "The text says that neither date was derived from the other.")],
     "Two independent lines of evidence give the same place and about the same time, which suggests a single event."),
    ("hard", "The Head Start",
     "When the core of a massive star collapses, it releases a flood of tiny particles called neutrinos, which pass through the "
     "rest of the star almost unhindered. Visible light appears only when the shock of the explosion has worked its way out "
     "to the star's surface. In February 1987 detectors on Earth recorded a burst of neutrinos two to three hours before the "
     "light of an exploding star arrived from some 168,000 light-years away. The neutrinos had not outrun the light on the "
     "way; rather, ______",
     "they had set out sooner.",
     [("they had come from a different star, much nearer to Earth.", "The text traces both the neutrinos and the light to one collapsing star."),
      ("the light had been slowed by the detectors on Earth.", "The detectors recorded the neutrinos; they had no effect on the light."),
      ("they had followed a shorter path through space than the light had.", "The text explains the lead by what happens inside the star, not by the route.")],
     "Neutrinos leave when the core collapses and light only when the shock reaches the surface, so the neutrinos had a head start."),
    ("hard", "Mirror Stripes",
     "Molten rock that cools at an undersea ridge records the direction of Earth's magnetic field at the time, and the field "
     "has reversed itself again and again. Surveys of the seafloor have found stripes of rock, magnetized now one way and now "
     "the other, running alongside the ridges. The order and width of the stripes on one side of a ridge are repeated, in "
     "reverse, on the other. A seafloor that had formed all at once could show no such symmetry. The pattern implies that "
     "______",
     "new seafloor forms at the ridge and is carried away from it in both directions.",
     [("the magnetic field points one way on one side of a ridge and the opposite way on the other side.", "Both sides carry the same series of stripes; the field changed over time, not from side to side."),
      ("the ridge pushed up through an older seafloor that had already been magnetized in stripes.", "That would not explain why the two sides mirror each other."),
      ("the rock nearest to a ridge is older than the rock that lies far from it.", "Rock cools at the ridge and moves off, so the nearest rock is the youngest.")],
     "Matching stripes on both sides are what a two-way conveyor would leave as it recorded each reversal."),
    ("hard", "The Thermometer at Dunmore",
     "The yearly averages from the airport at Dunmore jump by nearly a degree in 1971 and stay high. The climatologist Arash "
     "Behzadi noticed that stations twenty miles to the east and to the west show no such jump. In the airport's files he then "
     "found an order, dated that spring, for moving the thermometer from a lawn to the edge of a paved runway. Behzadi does not "
     "deny that the region has warmed; all three stations show a slow rise. The jump of 1971, however, he takes to be evidence "
     "of ______",
     "a change in where the temperature was measured, not in the climate of the region.",
     [("a sudden warming of the whole region, which the other two stations failed to record.", "He sets the jump against the other stations and explains it by the move."),
      ("a mistake that makes every figure from the airport useless, those before 1971 included.", "The move explains one jump; it does not spoil the earlier figures, and the airport shares the slow rise."),
      ("a slow rise in temperature that was the same at all three of the stations.", "The slow rise is a separate matter, and the jump appears at one station only.")],
     "A jump at one station, in the year in which its thermometer was moved to a paved runway, points to the move."),
    ("hard", "What Was Left to Find",
     "The Stone Age takes its name from the objects by which we chiefly know it. Stone, however, lasts almost forever, while "
     "wood, hide, and plant fiber rot within a few centuries in most soils. At one waterlogged site, where rot could not take "
     "hold, the archaeologist Elif Demir counted nineteen tools and vessels of wood or fiber for every one of stone. If that "
     "site is at all typical, then the prominence of stone in our picture of the period is due mainly to ______",
     "the fact that it lasts, and not to any larger part that it played in daily life.",
     [("the skill of its toolmakers, who worked stone better than they worked wood.", "The text compares numbers and survival, not skill."),
      ("the value that people of the time set on it above all other materials.", "Nineteen objects of wood or fiber for each one of stone suggests no such preference."),
      ("the kind of ground that they chose to live on, which was too dry for wood to grow.", "The site is waterlogged, and wood was plentiful enough to outnumber stone.")],
     "Where everything survived, stone was in the minority, so its prominence elsewhere comes from outlasting the rest."),
    ("hard", "Eleven Ordinances",
     "Between 1410 and 1475 the council of a certain port passed the same ordinance eleven times: no one was to throw refuse "
     "into the harbor, on pain of a fine. A reader might take the series as proof of a town that was unusually careful of its "
     "water. The historian Beatriz Salgado draws a different lesson. A rule that is generally obeyed, she remarks, need not be "
     "announced again every few years. For her, the eleven ordinances are the best evidence we have that ______",
     "townspeople went on throwing refuse into the harbor in spite of them.",
     [("the council valued clean water more than the councils of other ports did.", "This is close to the reading that she sets aside."),
      ("the fine for breaking the ordinance rose each time that it was passed.", "The same ordinance was passed each time, and no change in the fine is mentioned."),
      ("the harbor was cleaner in 1475 than it had been in 1410.", "Repeated orders suggest a problem that had not gone away.")],
     "If the rule had been obeyed, it would not have had to be repeated, so the repetition is a sign of disobedience."),
    ("hard", "No Vehicles",
     "The sign at the gate of the park says NO VEHICLES. An ambulance drives in to reach an injured runner. One official holds "
     "that the driver broke the rule, for by any dictionary an ambulance is a vehicle. Another replies that the rule was made "
     "so that people could walk in safety, and that nobody who made it would have wished to keep an ambulance out. Now a farmer "
     "proposes to drive forty cattle through the park. No dictionary calls a cow a vehicle. By the reasoning of the second "
     "official, however, the cattle ______",
     "might be kept out under the very rule that did not stop the ambulance.",
     [("would have to be let in, since the sign does not mention them.", "This follows the first official, who goes by the words of the sign."),
      ("should be treated in the same way as the ambulance was.", "The ambulance is excused because it did not defeat the rule's purpose; forty cattle would."),
      ("could be kept out only after the council had changed the wording of the sign.", "The second official looks to the purpose of a rule and is not held to its wording.")],
     "The second official asks what the rule is for. Forty cattle threaten people's safety on foot, whatever a dictionary says."),
    ("hard", "Words for Wheels",
     "No one ever wrote down Proto-Indo-European, the ancestor of languages as far apart as Hindi and English. Linguists "
     "reconstruct its words by comparing its descendants, and among the words that they have reconstructed is one for a wheel. "
     "The earliest signs of wheeled vehicles are about six thousand years old. If the word was truly inherited from the "
     "ancestor, and not borrowed by the descendants from one another at some later time, then the ancestor ______",
     "had not yet broken up into separate languages when wheels came into use.",
     [("must have been spoken by the people who invented the wheel.", "Having a word for a wheel shows that the speakers knew of wheels, not that they invented them."),
      ("had already broken up into separate languages before there were any wheels to name.", "Then the descendants could not have inherited one word for a wheel."),
      ("took its word for a wheel from one of the languages that descended from it.", "An ancestor cannot borrow from languages that did not yet exist.")],
     "A single inherited word requires a single language that already had something to call a wheel."),
    ("hard", "This, Not That",
     "An ancient document known as the Appendix Probi lists more than two hundred corrections for people who wrote Latin, each "
     "in the same form: this, not that. Its author wished to stamp out the wrong spellings. But writers seldom misspell at "
     "random; as a rule they put down what they hear. And nobody takes the trouble to condemn a mistake that no one is making. "
     "The part of the list that is most useful to historians of the spoken language is therefore ______",
     "the wrong spellings, since these are hints of how Latin was actually being pronounced.",
     [("the wrong spellings, since these prove that few people of the time had learned to write.", "People who misspelled words were writing; the list says nothing about how many could."),
      ("the right spellings, since these show how all careful speakers pronounced their words.", "The right spellings record a standard for writing, not the speech of the time."),
      ("the author's own mistakes, since even a teacher of spelling makes some.", "The argument concerns the mistakes that the author condemned in others.")],
     "People misspell by ear, and only common errors get condemned, so the condemned forms are the ones that record speech."),
    ("hard", "Clouds Over the Sea",
     "The negatives of the 1850s did not respond equally to all colors, and an exposure long enough to record the land or the "
     "sea usually left the sky a blank. Gustave Le Gray's photographs of waves under towering clouds therefore astonished the "
     "people who saw them. His method was to make two negatives, one exposed for the water and one for the sky, sometimes on "
     "different occasions and in different places, and to print them together on one sheet. The clouds in such a photograph "
     "are real clouds, but they ______",
     "may never have hung over the stretch of sea that is shown beneath them.",
     [("must have been painted onto the print by hand.", "They were recorded on a negative of their own; that is why they are called real."),
      ("were recorded at the same instant as the waves below them.", "The sky and the water were taken on two negatives, sometimes on different occasions."),
      ("would have looked brighter if he had used a single negative for both.", "With a single negative, the sky usually came out blank.")],
     "The sky could come from another day and another place, so the clouds and the sea need never have met."),
    ("hard", "The First Juror",
     "Suppose that each of twelve jurors, judging alone, would be right about the facts two times in three. If they reach their "
     "views independently, the majority will be right more often than any one of them would be, since their separate errors "
     "tend to cancel. The argument is a favorite with those who defend large juries. It rests on a condition that is easily "
     "passed over. If eleven jurors merely adopt the opinion of the one who happens to speak first, the verdict will be right "
     "______",
     "no more often than that one juror is.",
     [("more often than any one juror would be, since all twelve agree.", "Agreement helps only when the views were formed independently."),
      ("less often than that one juror is, since the others add errors of their own.", "The others only repeat the first opinion, so they add no errors of their own."),
      ("only when the first juror to speak is wrong.", "The verdict simply repeats the first juror's opinion, so it is right when that juror is right.")],
     "With one opinion repeated twelve times there are no separate errors to cancel, and the jury is only as good as its first speaker."),
    ("hard", "Counting Tables",
     "A city wished to tax its restaurants according to how much business they did. Since takings are easy to hide, it decided "
     "to tax each restaurant by the number of its tables, reasoning, correctly, that busy restaurants had more of them. Within "
     "two years small tables had all but disappeared from the city, and diners who were strangers to one another sat side by "
     "side at a few enormous ones. The number of tables had been a fair sign of a restaurant's business until ______",
     "the tax on them gave every owner a good reason to have as few as possible.",
     [("restaurants began to do less business than they had done before.", "Nothing says that business fell; the diners were still there, at larger tables."),
      ("the city found a more accurate way to count them.", "The counting did not change; what was being counted did."),
      ("diners came to prefer eating at large tables with people whom they did not know.", "The owners changed the tables in answer to the tax, and no such preference is mentioned.")],
     "Once tables were taxed, owners had a reason to reduce them, and the number stopped reflecting how busy they were."),
    ("hard", "The Whole Roll",
     "The picture that made Nadia Ferhat's name shows a dockworker shouting into the wind during the strike of 1974. For years "
     "it illustrated books on the anger of those months. Her archive has since been opened, and it holds the whole roll of "
     "film. In the frames before and after the famous one, the man is lighting a cigarette, laughing, waving to someone out of "
     "sight. The books were not wrong that there was a strike, nor that many of the strikers were angry. But in choosing this "
     "picture to show it, they had perhaps mistaken ______",
     "a single instant of one man's morning for his settled state of mind.",
     [("an actor hired by the photographer for a real dockworker.", "Nothing suggests that the man was not a dockworker."),
      ("a picture of some later strike for one that was taken in 1974.", "The date of the picture is not in question."),
      ("a photographer's private view of the strike for the opinion of the public.", "The other frames tell us about the man, not about what Ferhat thought.")],
     "The frames on either side show him laughing and waving, so the shout may have been a moment and not a mood."),
    ("hard", "Some Evening Soon",
     "When Lady Ashcombe remarked that the Merediths really must come to dinner some evening soon, everyone in the room "
     "understood that a dinner was the one thing that would not follow. Everyone, that is, but Mr. Meredith, who had been "
     "brought up abroad, and who now took out his diary and asked her which evening would suit. There was a silence, of the "
     "kind that comes after the breaking of a plate. He had not misheard her. He had merely ______",
     "supposed that she meant what she said.",
     [("forgotten that he already had an engagement for that evening.", "No evening had been named, and that is why he asked for one."),
      ("declined an invitation that had been sincerely offered.", "He tried to accept, and the invitation was not sincere."),
      ("guessed what the others were too polite to say.", "He is the only one in the room who does not understand.")],
     "The words were a politeness that nobody was to act on, and he took them literally."),
    ("hard", "Never Keeping Count",
     "Old Ferdinand said often that he never kept count of what he lent. He said it to Ruiz, who had owed him for a saddle since "
     "the spring of the late frost; to the Okafors, who had had the use of his plow for two Aprils running and part of a third; "
     "to the schoolmaster, whose roof he had helped to mend on a Tuesday, in the rain. Nobody in the valley doubted that he was "
     "generous. But it was noticed that a man who could name the season, the tool, and the weather ______",
     "had been keeping some kind of count, if only in his own memory.",
     [("must have lent a good deal less than he claimed.", "The details suggest an exact memory, and nobody doubted his generosity."),
      ("would soon forget who it was that owed him for the saddle.", "He remembers every loan in detail."),
      ("could not have done as much of the work as people said.", "The text questions his claim not to count, not his work.")],
     "Someone who truly kept no count would not recall each loan to the day; his memory is his ledger."),
    ("hard", "The Honest Thermometer",
     "Put a cold thermometer into a small cup of warm water, and heat flows out of the water and into the glass until the two are "
     "at one temperature. The number that you then read is not mistaken. It is the temperature of the water, exactly. But the "
     "water has given up some of its warmth in order to supply the number, and no skill in the making of thermometers can wholly "
     "prevent this. The reading is therefore ______",
     "true of the water only as the measurement has left it.",
     [("a little higher than the temperature of the water when it is read.", "The text says that the number is the temperature of the water, exactly."),
      ("true of the glass but not of the water around it.", "The two have come to one temperature, so the number is true of both."),
      ("an average of the temperatures that the water had before and after.", "The number gives the temperature at the end, not a middle value.")],
     "Measuring cooled the water a little, so the number describes the water after that change and not the water as it was."),
    ("hard", "The Neighbors Arrived Later",
     "Basque, spoken around the western end of the Pyrenees, has no proven relation to any other living language. Spanish and "
     "French, which surround it, belong to the great Indo-European family. It is natural to ask how so solitary a language "
     "found its way there. Most scholars think that the question is put backward. Basque, or its ancestor, was probably in the "
     "region before the first Indo-European languages reached western Europe. What calls for an explanation, then, is not how "
     "Basque arrived but how it ______",
     "managed to survive when those languages spread across the land around it.",
     [("came to be spoken so far from the languages to which it is most closely related.", "It has no proven relatives, and it is not thought to have come from elsewhere."),
      ("developed out of the same ancestor as Spanish and French.", "It does not belong to their family."),
      ("replaced the Indo-European languages that had been spoken there first.", "The order is the reverse: Basque was probably there before them.")],
     "If Basque was there first, the puzzle is no longer its arrival but why it did not give way to the newcomers."),
]


# Excerpts of published fiction, drama and verse, cut by script (see the docstring).
_TEXTS = {
    "schoolhouse": (
        "Selfish as it may appear, the retired situation seemed to possess great advantages, and I spent many days "
        "there quite undisturbed, with the sea-breeze blowing through the small, high windows and swaying the heavy "
        "outside shutters to and fro. I hung my hat and luncheon-basket on an entry nail as if I were a small "
        "scholar, but I sat at the teacher’s desk as if I were that great authority, with all the timid empty "
        "benches in rows before me. Now and then an idle sheep came and stood for a long time looking in at the door."),
    "goring": (
        "MABEL CHILTERN. You are very late!\n"
        "LORD GORING. Have you missed me?\n"
        "MABEL CHILTERN. Awfully!\n"
        "LORD GORING. Then I am sorry I did not stay away longer. I like being missed.\n"
        "MABEL CHILTERN. How very selfish of you!\n"
        "LORD GORING. I am very selfish.\n"
        "MABEL CHILTERN. You are always telling me of your bad qualities, Lord Goring.\n"
        "LORD GORING. I have only told you half of them as yet, Miss Mabel!\n"
        "MABEL CHILTERN. Are the others very bad?\n"
        "LORD GORING. Quite dreadful! When I think of them at night I go to sleep at once.\n"
        "MABEL CHILTERN. Well, I delight in your bad qualities. I wouldn’t have you part with one of them.\n"
        "LORD GORING. How very nice of you!"),
    "flowergirl": (
        "HIGGINS. She’s coming to see you.\n"
        "MRS. HIGGINS. I don’t remember asking her.\n"
        "HIGGINS. You didn’t. I asked her. If you’d known her you wouldn’t have asked her.\n"
        "MRS. HIGGINS. Indeed! Why?\n"
        "HIGGINS. Well, it’s like this. She’s a common flower girl. I picked her off the kerbstone.\n"
        "MRS. HIGGINS. And invited her to my at-home!\n"
        "HIGGINS [rising and coming to her to coax her] Oh, that’ll be all right. I’ve taught her to speak properly; "
        "and she has strict orders as to her behavior. She’s to keep to two subjects: the weather and everybody’s "
        "health—Fine day and How do you do, you know—and not to let herself go on things in general. That will be "
        "safe.\n"
        "MRS. HIGGINS. Safe! To talk about our health! about our insides! perhaps about our outsides! How could you "
        "be so silly, Henry?"),
    "pensioner": (
        "I had a chair at every hearth,\n"
        "When no one turned to see,\n"
        "With “Look at that old fellow there,\n"
        "“And who may he be?”\n"
        "And therefore do I wander now,\n"
        "And the fret lies on me.\n"
        "\n"
        "The road-side trees keep murmuring\n"
        "Ah, wherefore murmur ye,\n"
        "As in the old days long gone by,\n"
        "Green oak and poplar tree?\n"
        "The well-known faces are all gone\n"
        "And the fret lies on me."),
    "violinist": (
        "M’sieu Fortier had played first violin in the orchestra ever since—well, no one remembered his not playing "
        "there. Sometimes there would come breaks in the seasons, and for a year the great building would be dark "
        "and silent. Then M’sieu Fortier would do jobs of playing here and there, one night for this ball, another "
        "night for that soiree dansante, and in the day, work at his trade,—that of a cigar-maker. But now for seven "
        "years there had been no break in the season, and the little old violinist was happy. There is nothing "
        "sweeter than a regular job and good music to play, music into which one can put some soul, some expression, "
        "and which one must study to understand. Dance music, of the frivolous, frothy kind deemed essential to "
        "soirees, is trivial, easy, uninteresting."),
    "lynde": (
        "There are plenty of people in Avonlea and out of it, who can attend closely to their neighbor’s business by "
        "dint of neglecting their own; but Mrs. Rachel Lynde was one of those capable creatures who can manage their "
        "own concerns and those of other folks into the bargain. She was a notable housewife; her work was always "
        "done and well done; she “ran” the Sewing Circle, helped run the Sunday-school, and was the strongest prop "
        "of the Church Aid Society and Foreign Missions Auxiliary. Yet with all this Mrs. Rachel found abundant time "
        "to sit for hours at her kitchen window, knitting “cotton warp” quilts—she had knitted sixteen of them, as "
        "Avonlea housekeepers were wont to tell in awed voices—and keeping a sharp eye on the main road that crossed "
        "the hollow and wound up the steep red hill beyond."),
    "kukin": (
        "Olenka listened to Kukin with silent gravity, and sometimes tears came into her eyes. In the end his "
        "misfortunes touched her; she grew to love him. He was a small thin man, with a yellow face, and curls "
        "combed forward on his forehead. He spoke in a thin tenor; as he talked his mouth worked on one side, and "
        "there was always an expression of despair on his face; yet he aroused a deep and genuine affection in her. "
        "She was always fond of some one, and could not exist without loving. In earlier days she had loved her "
        "papa, who now sat in a darkened room, breathing with difficulty; she had loved her aunt who used to come "
        "every other year from Bryansk; and before that, when she was at school, she had loved her French master."),
    "orange": (
        "“The colder,” she laughed. But she was thinking how well she remembered that trick of his—the trick of "
        "interrupting her—and of how it used to exasperate her six years ago. She used to feel then as though he, "
        "quite suddenly, in the middle of what she was saying, put his hand over her lips, turned from her, attended "
        "to something different, and then took his hand away, and with just the same slightly too broad smile, gave "
        "her his attention again."),
    "reuben": (
        "Because he was a butcher and thereby\n"
        "Did earn an honest living (and did right),\n"
        "I would not have you think that Reuben Bright\n"
        "Was any more a brute than you or I;\n"
        "For when they told him that his wife must die,\n"
        "He stared at them, and shook with grief and fright,\n"
        "And cried like a great baby half that night,\n"
        "And made the women cry to see him cry.\n"
        "\n"
        "And after she was dead, and he had paid\n"
        "The singers and the sexton and the rest,\n"
        "He packed a lot of things that she had made\n"
        "Most mournfully away in an old chest\n"
        "Of hers, and put some chopped-up cedar boughs\n"
        "In with them, and tore down the slaughter-house."),
    "longhill": (
        "I must have passed the crest a while ago\n"
        " And now I am going down—\n"
        "Strange to have crossed the crest and not to know,\n"
        " But the brambles were always catching the hem of my gown.\n"
        "\n"
        "All the morning I thought how proud I should be\n"
        " To stand there straight as a queen,\n"
        "Wrapped in the wind and the sun with the world under me—\n"
        " But the air was dull, there was little I could have seen.\n"
        "\n"
        "It was nearly level along the beaten track\n"
        " And the brambles caught in my gown—\n"
        "But it’s no use now to think of turning back,\n"
        " The rest of the way will be only going down."),
    "plod": (
        "Not they who soar, but they who plod\n"
        "Their rugged way, unhelped, to God\n"
        "Are heroes; they who higher fare,\n"
        "And, flying, fan the upper air,\n"
        "Miss all the toil that hugs the sod.\n"
        "’Tis they whose backs have felt the rod,\n"
        "Whose feet have pressed the path unshod,\n"
        "May smile upon defeated care,\n"
        "  Not they who soar.\n"
        "\n"
        "High up there are no thorns to prod,\n"
        "Nor boulders lurking ’neath the clod\n"
        "To turn the keenness of the share,\n"
        "For flight is ever free and rare;\n"
        "But heroes they the soil who ’ve trod,\n"
        "  Not they who soar!"),
    "oak": (
        "This instrument being several years older than Oak’s grandfather, had the peculiarity of going either too "
        "fast or not at all. The smaller of its hands, too, occasionally slipped round on the pivot, and thus, "
        "though the minutes were told with precision, nobody could be quite certain of the hour they belonged to. "
        "The stopping peculiarity of his watch Oak remedied by thumps and shakes, and he escaped any evil "
        "consequences from the other two defects by constant comparisons with and observations of the sun and stars, "
        "and by pressing his face close to the glass of his neighbours’ windows, till he could discern the hour "
        "marked by the green-faced timekeepers within."),
    "blessing": (
        "MAURYA [Crying out as he is in the door.]\n"
        "He’s gone now, God spare us, and we’ll not see him again. He’s gone now, and when the black night is "
        "falling I’ll have no son left me in the world.\n"
        "CATHLEEN Why wouldn’t you give him your blessing and he looking round in the door? Isn’t it sorrow enough "
        "is on every one in this house without your sending him out with an unlucky word behind him, and a hard word "
        "in his ear?"),
    "fanny": (
        "Sir Thomas and Lady Bertram received her very kindly; and Sir Thomas, seeing how much she needed "
        "encouragement, tried to be all that was conciliating: but he had to work against a most untoward gravity of "
        "deportment; and Lady Bertram, without taking half so much trouble, or speaking one word where he spoke ten, "
        "by the mere aid of a good-humoured smile, became immediately the less awful character of the two."),
    "silas": (
        "The sight of the empty hole made his heart leap violently, but the belief that his gold was gone could not "
        "come at once—only terror, and the eager effort to put an end to the terror. He passed his trembling hand "
        "all about the hole, trying to think it possible that his eyes had deceived him; then he held the candle in "
        "the hole and examined it curiously, trembling more and more. At last he shook so violently that he let fall "
        "the candle, and lifted his hands to his head, trying to steady himself, that he might think. Had he put his "
        "gold somewhere else, by a sudden resolution last night, and then forgotten it? A man falling into dark "
        "waters seeks a momentary footing even on sliding stones; and Silas, by acting as if he believed in false "
        "hopes, warded off the moment of despair."),
    "postmaster": (
        "At times he tried his hand at writing a verse or two. That the movement of the leaves and the clouds of the "
        "sky were enough to fill life with joy—such were the sentiments to which he sought to give expression. But "
        "God knows that the poor fellow would have felt it as the gift of a new life, if some genie of the Arabian "
        "Nights had in one night swept away the trees, leaves and all, and replaced them with a macadamised road, "
        "hiding the clouds from view with rows of tall houses."),
    "talk": (
        "It was hard to get back into the easy current of everyday talk. Cora Albright’s question had too rudely "
        "pulled them out of it, disturbing the quiet flow of inconsequential things. Even when they had recovered "
        "and were safely flowing along on the fact that the new hotel was to cost two hundred thousand dollars, "
        "after they had moved with apparent serenity to lamentation over a neighbor who was sick in bed and without "
        "a cook, it was as if they were making a display of the ease with which they could move on those commonplace "
        "things, as if thus to deny the consciousness of whirlpools near by."),
    "arden": (
        "CELIA.\n"
        "I’ll put myself in poor and mean attire,\n"
        "And with a kind of umber smirch my face;\n"
        "The like do you; so shall we pass along,\n"
        "And never stir assailants.\n"
        "ROSALIND.\n"
        "Were it not better,\n"
        "Because that I am more than common tall,\n"
        "That I did suit me all points like a man?\n"
        "A gallant curtle-axe upon my thigh,\n"
        "A boar spear in my hand; and,—in my heart\n"
        "Lie there what hidden woman’s fear there will,—\n"
        "We’ll have a swashing and a martial outside,\n"
        "As many other mannish cowards have\n"
        "That do outface it with their semblances."),
    "shutout": (
        "A shadowless spirit kept the gate,\n"
        "  Blank and unchanging like the grave.\n"
        "  I peering through said: “Let me have\n"
        "Some buds to cheer my outcast state.”\n"
        "\n"
        "He answered not. “Or give me, then,\n"
        "  But one small twig from shrub or tree;\n"
        "  And bid my home remember me\n"
        "Until I come to it again.”\n"
        "\n"
        "The spirit was silent; but he took\n"
        "  Mortar and stone to build a wall;\n"
        "  He left no loophole great or small\n"
        "Through which my straining eyes might look:\n"
        "\n"
        "So now I sit here quite alone\n"
        "  Blinded with tears; nor grieve for that,\n"
        "  For naught is left worth looking at\n"
        "Since my delightful land is gone.\n"
        "\n"
        "A violet bed is budding near,\n"
        "  Wherein a lark has made her nest:\n"
        "  And good they are, but not the best;\n"
        "And dear they are, but not so dear."),
    "springlight": (
        "A light exists in spring\n"
        "  Not present on the year\n"
        "At any other period.\n"
        "  When March is scarcely here\n"
        "\n"
        "A color stands abroad\n"
        "  On solitary hills\n"
        "That science cannot overtake,\n"
        "  But human nature feels.\n"
        "\n"
        "It waits upon the lawn;\n"
        "  It shows the furthest tree\n"
        "Upon the furthest slope we know;\n"
        "  It almost speaks to me.\n"
        "\n"
        "Then, as horizons step,\n"
        "  Or noons report away,\n"
        "Without the formula of sound,\n"
        "  It passes, and we stay:\n"
        "\n"
        "A quality of loss\n"
        "  Affecting our content,\n"
        "As trade had suddenly encroached\n"
        "  Upon a sacrament."),
}

# (skill, tier, title, text, credit, question, right, [(wrong, why it fails)], explanation)
LITERATURE = [
    ("main_idea", "easy", "The Schoolhouse", _TEXTS["schoolhouse"],
     "From Sarah Orne Jewett, The Country of the Pointed Firs, 1896",
     "Based on the text, what does the narrator value about the schoolhouse?",
     "She can spend her days there without being disturbed.",
     [("She can teach the children of the village in it.", "The benches are empty; she sits at the teacher's desk only 'as if' she were a teacher."),
      ("She can watch over a flock of sheep from its windows.", "A stray sheep looks in at the door, but she isn't minding any."),
      ("She can enjoy its old furniture, which reminds her of the school that she attended.", "She compares herself to a small scholar but says nothing about her own school.")],
     "She lists as an advantage its 'retired situation,' where she spent her days 'quite undisturbed.'"),
    ("inferences", "easy", "Lord Goring Arrives", _TEXTS["goring"],
     "From Oscar Wilde, An Ideal Husband, a play first performed in 1895",
     "What can most reasonably be inferred about the two characters?",
     "They enjoy teasing each other.",
     [("They have only just been introduced.", "She says that he is 'always telling' her of his bad qualities, so they have met often."),
      ("They are both offended by what the other has said.", "He finds her last remark 'very nice,' and she delights in his faults."),
      ("They are quarreling about how late one of them has come home.", "She remarks that he is late, but the exchange at once becomes a game.")],
     "Her complaints and his confessions are both jokes, and they end in a compliment: 'I delight in your bad qualities.'"),
    ("inferences", "easy", "Two Safe Subjects", _TEXTS["flowergirl"],
     "From Bernard Shaw, Pygmalion, a play first published in English in 1914",
     "What does Mrs. Higgins's last speech suggest about her son's plan?",
     "She expects that one of the two subjects he has chosen will lead to embarrassing remarks.",
     [("She believes that the weather and health are the two subjects that her guests like best to talk about.", "She is alarmed at the choice of health, not pleased by it."),
      ("She is sorry that he did not teach the girl to speak properly before inviting her.", "He says that he has taught her to speak properly; the worry is about what she will say."),
      ("She thinks that the girl will be too shy to say anything to the other guests.", "Her fear is that the girl will say too much.")],
     "She repeats his word 'Safe!' in disbelief and imagines the talk moving from 'our health' to 'our insides.'"),
    ("main_idea", "easy", "The Old Pensioner", _TEXTS["pensioner"],
     "From W. B. Yeats, “The Lamentation of the Old Pensioner,” in Poems, a collection of 1895",
     MAIN,
     "The speaker, once welcome everywhere, grieves that he has outlived the people who knew him.",
     [("The speaker, who has always lived alone, is glad to find company at last among the trees.", "He once had a chair 'at every hearth,' and the trees only add to his distress."),
      ("The speaker is angry at the old friends who now pretend that they no longer recognize him.", "The faces that he knew 'are all gone'; no one is pretending."),
      ("The speaker plans to travel until he finds a new home.", "He wanders because he is troubled, and he mentions no plan.")],
     "In the first lines he belongs at every fireside; by the end 'the well-known faces are all gone.'"),
    ("main_idea", "easy", "The First Violin", _TEXTS["violinist"],
     "From Alice Dunbar-Nelson, “M’sieu Fortier’s Violin,” in The Goodness of St. Rocque and Other Stories, 1899",
     "According to the text, why has M'sieu Fortier been happy for the last seven years?",
     "He has had steady work playing music that he finds worth studying.",
     [("He has earned more money from making cigars than from his violin.", "He makes cigars when there is no season; the seven years are those with no such break."),
      ("He has been asked to play dance music at the best balls in the city.", "Dance music, the text says, is 'trivial, easy, uninteresting.'"),
      ("He has been able to rest for part of each year while the theater is closed.", "For seven years 'there had been no break in the season.'")],
     "The text explains his happiness at once: nothing is sweeter than 'a regular job and good music to play.'"),
    ("main_idea", "medium", "Mrs. Lynde at the Window", _TEXTS["lynde"],
     "From L. M. Montgomery, Anne of Green Gables, 1908",
     "According to the text, how does Mrs. Lynde differ from many other people who attend to their neighbors' business?",
     "She does not neglect her own affairs in order to do it.",
     [("She has little work of her own to occupy her time.", "She runs a house and helps to run several societies."),
      ("She tells her neighbors openly that she is watching them.", "The text says that she keeps 'a sharp eye' on the road, not that she announces it."),
      ("She learns about her neighbors at meetings and not from her window.", "She sits 'for hours at her kitchen window' watching the road.")],
     "Others manage it 'by dint of neglecting their own'; she can manage 'their own concerns and those of other folks' as well."),
    ("main_idea", "medium", "Olenka Listens", _TEXTS["kukin"],
     "From Anton Chekhov, “The Darling,” 1899, translated by Constance Garnett, 1916",
     MAIN,
     "Olenka's love for Kukin owes less to any charm of his than to her pity and her need to love somebody.",
     [("Olenka comes to love Kukin because he is more cheerful than the other people whom she has loved.", "His face always shows 'an expression of despair.'"),
      ("Olenka loves Kukin for reasons that she hides from her father and her aunt.", "Father and aunt are named as people she has loved, not as people from whom she hides anything."),
      ("Olenka's love for Kukin is stronger than any that she has felt before.", "The earlier loves are listed to show a habit; the text doesn't rank them.")],
     "He is described as unattractive and miserable. What moves her is 'his misfortunes' and the fact that she 'could not exist without loving.'"),
    ("inferences", "medium", "A Trick He Had", _TEXTS["orange"],
     "From Katherine Mansfield, “A Dill Pickle,” 1917",
     "What can most reasonably be inferred from the text about the man?",
     "He has not lost a habit that used to annoy the woman.",
     [("He has forgotten how he used to behave six years ago.", "The text gives the woman's memories; it does not say what he remembers."),
      ("He interrupts the woman because he is angry with her.", "He gives her his attention again with a smile, and nothing shows anger."),
      ("He is a better listener than he was when the woman first knew him.", "He has just done again what used to exasperate her.")],
     "She is reminded of 'the trick of interrupting her' because he has just interrupted her in the same way."),
    ("inferences", "medium", "Reuben Bright", _TEXTS["reuben"],
     "Edwin Arlington Robinson, “Reuben Bright,” in The Children of the Night, 1897",
     "What does the poem suggest about Reuben Bright?",
     "He feels his wife's death so deeply that he can no longer go on with his trade.",
     [("He is as rough and unfeeling as people suppose a butcher to be.", "The speaker denies that he is 'any more a brute than you or I.'"),
      ("He hides his grief from the people around him until the funeral is over.", "He cries 'like a great baby' and makes the women cry to see him."),
      ("He gives up his trade because he has come to think that it was dishonest.", "The speaker says that he earned 'an honest living.'")],
     "After the funeral he packs away the things that she had made and then tears down the slaughterhouse, the place of his work."),
    ("main_idea", "medium", "The Long Hill", _TEXTS["longhill"],
     "Sara Teasdale, “The Long Hill,” in Flame and Shadow, 1920",
     MAIN,
     "The speaker realizes that the high point of her life went by without her noticing it.",
     [("The speaker regrets that she turned back before she had reached the top of the hill and seen the view.", "She has passed the crest, and it is now 'no use' to think of turning back."),
      ("The speaker is proud to have stood on the crest and looked down at the world.", "She had expected to be proud, but she did not know when she was there."),
      ("The speaker hopes that the way down will be easier to walk than the climb was.", "She says only that the rest will be 'going down'; she does not look forward to it.")],
     "She finds it 'strange to have crossed the crest and not to know,' and what is left is all downhill."),
    ("main_idea", "medium", "Those Who Plod", _TEXTS["plod"],
     "Paul Laurence Dunbar, “Not They Who Soar,” in The Complete Poems of Paul Laurence Dunbar, 1913",
     MAIN,
     "Those who struggle along a hard road deserve more honor than those who rise with ease.",
     [("Those who rise above others have usually had to struggle harder than people suppose.", "Those who soar, the poem says, 'miss all the toil.'"),
      ("Those who struggle through life would be wiser to envy the freedom of those who fly.", "The poem calls the ones who plod 'heroes.'"),
      ("Those who help others along the road are the true heroes.", "The ones who plod go 'unhelped'; helping others is not mentioned.")],
     "Flight meets 'no thorns' and no boulders, so the heroes are the ones who have trodden the soil."),
    ("main_idea", "medium", "Oak's Watch", _TEXTS["oak"],
     "From Thomas Hardy, Far from the Madding Crowd, 1874",
     "According to the text, how does Oak learn the correct time?",
     "He looks at the sky and at his neighbors' clocks.",
     [("He relies on the hour hand of his watch but not on its minute hand.", "It is the smaller hand, for the hours, that slips; the minutes are told 'with precision.'"),
      ("He thumps and shakes his watch until it shows the right hour.", "The thumps start the watch when it has stopped; they do not correct the hour."),
      ("He asks his neighbors, who own better watches than his.", "He looks through their windows at their clocks and does not ask them.")],
     "He observes 'the sun and stars' and presses his face to his neighbors' windows to read the timekeepers inside."),
    ("inferences", "medium", "At the Door", _TEXTS["blessing"],
     "From John Millington Synge, Riders to the Sea, a play first performed in 1904. A young man, Maurya’s last living son and Cathleen’s brother, has just left to cross the sea.",
     "What can most reasonably be inferred about Cathleen from the text?",
     "She thinks that her mother's fears should not have been spoken in her brother's hearing.",
     [("She is certain that her brother will be lost and wants her mother to accept it.", "She objects to the 'unlucky word'; she does not say that he'll be lost."),
      ("She is angry with her brother for leaving the house without a blessing.", "Her reproach is for her mother, who did not give one."),
      ("She believes that her mother does not care what happens to him.", "She asks why her mother added to the sorrow of the house, not whether she cares.")],
     "She asks why her mother did not give a blessing and instead sent him out with 'a hard word in his ear.'"),
    ("main_idea", "hard", "Sir Thomas and Lady Bertram", _TEXTS["fanny"],
     "From Jane Austen, Mansfield Park, 1814. A shy girl of ten arrives at the house of her uncle and aunt.",
     "According to the text, what is true about the welcome that the girl receives?",
     "Her aunt puts her at ease with far less effort than her uncle makes.",
     [("Her uncle's long speeches are what first make her feel at home.", "He speaks ten words to his wife's one, but she is the one who soon seems less alarming."),
      ("Her aunt's silence frightens her more than her uncle's solemn manner does.", "Her aunt becomes 'the less awful character of the two.'"),
      ("Her uncle takes little trouble over her because he sees that she is timid.", "Seeing that she needs encouragement, he tries to be 'all that was conciliating.'")],
     "Sir Thomas works hard against his own gravity, while Lady Bertram succeeds 'by the mere aid of a good-humoured smile.'"),
    ("inferences", "hard", "The Empty Hole", _TEXTS["silas"],
     "From George Eliot, Silas Marner, 1861",
     "What does the text suggest about Silas when he wonders whether he has moved the gold himself?",
     "He is putting off a truth that he already half knows.",
     [("He now remembers that he hid the gold somewhere else the night before.", "He asks whether he might have done so; he does not remember it."),
      ("He is calm enough to think of the likeliest explanation.", "He is shaking so hard that he has dropped the candle."),
      ("He suspects that someone has been watching him in order to learn where he keeps it.", "No other person enters his thoughts in the text.")],
     "He acts 'as if he believed in false hopes,' like a drowning man stepping on 'sliding stones,' to delay 'the moment of despair.'"),
    ("inferences", "hard", "The Postmaster's Verses", _TEXTS["postmaster"],
     "From Rabindranath Tagore, “The Postmaster,” in Stories from Tagore, 1918. The postmaster, a man from the city, has been sent to a remote village.",
     "What does the text suggest about the postmaster's verses?",
     "They express a contentment with country life that he does not feel.",
     [("They describe the city streets for which he secretly longs.", "The verses are about leaves and clouds; the longing for streets is what they leave out."),
      ("They have taught him to find joy in the trees and the clouds of the village.", "He would welcome a genie who swept the trees away."),
      ("They are better than he supposes, since he writes them from his own experience.", "The text does not judge how good they are, and they do not match his experience.")],
     "The verses praise leaves and clouds, yet it would be 'the gift of a new life' to him if both were hidden by a road and tall houses."),
    ("inferences", "hard", "A Question on the Porch", _TEXTS["talk"],
     "From Susan Glaspell, Fidelity, 1915",
     "What can most reasonably be inferred from the text about the people on the porch?",
     "They are taking care to seem untroubled by a subject that disturbs them.",
     [("They have quickly forgotten a question that did not interest them.", "The question pulled them 'too rudely' from their talk, and they are aware of 'whirlpools near by.'"),
      ("They are more upset by a neighbor's illness than they are willing to admit.", "The neighbor is one of the 'commonplace things' to which they turn for safety."),
      ("They find it hard to talk because they have little in common with one another.", "They had been talking easily until the question was asked.")],
     "Their ease is 'a display,' put on 'as if thus to deny the consciousness of whirlpools near by.'"),
    ("inferences", "hard", "A Plan of Escape", _TEXTS["arden"],
     "From William Shakespeare, As You Like It, first published in 1623. Two young women are planning a dangerous journey.",
     "What does Rosalind's speech suggest about men who look brave?",
     "Some of them are hiding fear, just as she will be.",
     [("They are the ones most likely to attack two women traveling alone.", "She means to look like such a man, and she does not say that they are the attackers."),
      ("They would see at once that she was only pretending to be a man.", "Her plan rests on the belief that the disguise will work."),
      ("Most of them owe their courage to the weapons that they carry.", "The weapons belong to the show; she says that some who make it are cowards underneath.")],
     "She will hide her fear behind 'a martial outside,' just as 'many other mannish cowards' do."),
    ("inferences", "hard", "Shut Out", _TEXTS["shutout"],
     "From Christina Rossetti, “Shut Out,” in Goblin Market and Other Poems, 1862. The speaker has been barred from a garden that was once hers.",
     "What does the last stanza suggest about the speaker?",
     "She recognizes that beauty remains near her but cannot value it as she did the garden's.",
     [("She has begun to forget the garden, now that violets and a lark have taken its place.", "The new things are 'not the best' and 'not so dear,' because she still measures them by the garden."),
      ("She does not notice the violets or the lark because she has been blinded by her tears.", "She describes both and calls them good."),
      ("She believes that the spirit has sent the violets and the lark to console her.", "Nothing connects them with the spirit, who never answers her.")],
     "She grants that the violets and the lark are good and dear, and at once adds 'but not the best' and 'but not so dear.'"),
    ("main_idea", "hard", "A Light in Spring", _TEXTS["springlight"],
     "Emily Dickinson, “A light exists in spring,” in Poems, Third Series, 1896",
     MAIN,
     "A certain light of early spring can be felt but not explained, and its going leaves a sense of loss.",
     [("A certain light of early spring is loved because it promises that summer will soon come to the hills.", "The poem does not look ahead to summer; it ends with the passing of the light."),
      ("A certain light of early spring can be understood only by people who have studied it closely.", "The light is something 'that science cannot overtake.'"),
      ("A certain light of early spring reminds the speaker of the trade that is carried on in churches.", "The comparison with trade and a sacrament describes the feeling when the light has gone.")],
     "Science 'cannot overtake' the light, though 'human nature feels' it; when it passes, what stays is 'a quality of loss.'"),
]
