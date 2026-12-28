"""Third batch of short texts: Command of Evidence, textual (EVIDENCE) and quantitative (GRAPHS).

EVIDENCE has the shape used in short_texts.py: (tier, title, text, question, right finding,
[(wrong, why)], explanation). Twelve items make a claim about a novel, a play, a poem or an
artist, and their options are quotations. The works and their authors do not exist: they were
made up for the app, the quotations were written here, and each title says "invented".

GRAPHS adds a display: (tier, title, text, display, question, right, [(wrong, why)], explanation).
Displays are tables, bar charts and line graphs from figures.py. Among the wrong options of every
item there is at least one that reads the display correctly and does not serve the claim, and at
least one that misreads it. Two displays hold real figures and name their source in the caption
("Degrees by Decade", "Farms by Size"); the rest are invented, with invented researchers and
places. A number an option takes from a graph lies on a grid line.

``tools/tests/test_short_texts3_evidence.py`` works out every reading again from the stored
display. Facts checked against sources are listed in docs/fact-checks/sat-evidence.md.
"""
from __future__ import annotations

from . import figures as F
from .short_texts import SUPPORT, WEAKEN

NOVEL = "Which quotation from the novel most effectively supports {whose}?"
STORY = "Which quotation from the story most effectively supports {whose}?"
POEM = "Which quotation from the poem most effectively supports {whose}?"
PLAY = "Which quotation from the play most effectively supports {whose}?"

EVIDENCE = [
    # ------------------------------------------------------------------ easy
    ("easy", "Oatmeal Before Class",
     "A cafeteria manager wants to know what to serve students who come in at 7:30 and will not eat again until noon. "
     "Dietitian Amara Lindqvist recommends oatmeal. She claims that it keeps people from getting hungry before lunch "
     "better than sweetened cereal does.",
     SUPPORT.format(whose="Lindqvist's claim"),
     "People given oatmeal ate fewer snacks before noon than people given sweetened cereal with the same number of calories.",
     [("Most people in a survey said that they liked the taste of sweetened cereal better than the taste of plain oatmeal.", "Which breakfast tastes better does not show which one holds off hunger."),
      ("People ate about the same number of snacks before noon whichever of the two breakfasts they had been given.", "This would count against the claim: the oatmeal would make no difference."),
      ("Oatmeal takes several minutes to cook, while cereal can be eaten as soon as it is poured.", "The time a breakfast takes to prepare has no bearing on hunger later.")],
     "If oatmeal keeps hunger away longer, people who eat it should snack less before lunch than people who eat as much cereal."),
    ("easy", "Doodles in the Margin",
     "Teachers have long told students to put down their pens and pay attention. Psychologist Benicio Farrow argues "
     "that this is a mistake. Drawing small, aimless pictures helps listeners remember what they hear, he says, "
     "because it keeps their minds from wandering.",
     WEAKEN.format(whose="Farrow's argument"),
     "Listeners told to doodle recalled no more of a recorded message than listeners told to sit still.",
     [("Listeners told to doodle drew mostly spirals, boxes, and other simple shapes in the margins of their paper.", "What people drew does not show how much they remembered."),
      ("People doodle more during long talks than during short ones, and more after lunch than before it.", "When people doodle says nothing about what doodling does for memory."),
      ("Listeners who said that they had always doodled recalled more of a recorded message than those who never did.", "This fits the argument, though weakly, since habitual doodlers may differ from others in other ways.")],
     "If doodling helped memory, the listeners who doodled should have remembered more. They did not."),
    ("easy", "Waiting for the 14",
     "The No. 14 bus runs every quarter of an hour, yet some of its riders complain far more than others about the "
     "wait. Transit planner Teo Marchand believes that waiting feels longer to people who have no shelter to wait in.",
     SUPPORT.format(whose="Marchand's belief"),
     "After a wait of ten minutes, riders at bare stops guessed that they had waited fifteen; riders in shelters guessed eleven.",
     [("Buses reach the stops that have shelters no more often than they reach the stops that have none.", "How often the buses come does not show how long a wait feels."),
      ("Riders said that they would like the city to build more shelters.", "Wanting shelters is not the same as finding a wait without one longer."),
      ("Riders at bare stops and riders in shelters both guessed, on average, that a wait of ten minutes had lasted twelve.", "Equal guesses would mean that a shelter makes no difference to how long the wait feels.")],
     "The two groups waited for the same time, and those without a shelter thought that it had been longer."),
    ("easy", "Music in the Milking Barn",
     "A dairy farmer began to play slow music in the barn on the first of March, after reading that it calms animals. "
     "By April her cows were giving noticeably more milk. She claims that the music is the reason.",
     WEAKEN.format(whose="the farmer's claim"),
     "In the same week that the music began, the farmer switched the cows to a richer feed.",
     [("The cows gave more milk on days when the music was playing than on days when it was off.", "This would strengthen the claim that the music matters."),
      ("Several farmers in the next county also play slow music in their barns at milking time.", "What other farmers do does not show whether the music works."),
      ("The farmer weighs each cow's milk every morning and writes the amount down in a notebook that hangs by the door.", "Careful records make the rise in milk easier to believe, but they do not explain it.")],
     "A richer feed that began at the same time could explain the extra milk without the music."),
    ("easy", "The Cleaning Station",
     "On some reefs, fish line up near a small striped shrimp and let it climb over their bodies. Biologist Kaito "
     "Brennan thinks that the fish visit the shrimp to have parasites removed from their skin.",
     SUPPORT.format(whose="Brennan's idea"),
     "Fish carried far fewer parasites after a visit to the shrimp than they had carried before it.",
     [("The shrimp is most often found under ledges, at depths that divers can reach easily.", "Where the shrimp lives does not show why fish come to it."),
      ("Large fish that eat other kinds of shrimp have been seen on the same reef.", "What else the large fish eat does not explain their visits to this shrimp."),
      ("Fish that carried many parasites visited the shrimp no more often than fish that carried hardly any at all.", "If parasites were the reason for the visits, fish with many of them should come more often.")],
     "If the shrimp removes parasites, a fish should have fewer of them after a visit."),
    ("easy", "Twenty Minutes with the Cards",
     "Many students prepare for a vocabulary quiz by rereading the chapter. Biology teacher Roshni Calloway tells hers "
     "to write the words on cards and test themselves instead. She says that the cards will teach them more in the "
     "same amount of time.",
     SUPPORT.format(whose="Calloway's claim"),
     "Students who spent twenty minutes with the cards did better on a quiz a week later than students who spent twenty minutes rereading.",
     [("Students who made their own cards said that the job took them most of an evening to finish.", "The time needed to make the cards does not show how much they teach."),
      ("The chapter introduces more than forty new words.", "The number of words does not show which way of studying them is better."),
      ("Students who used the cards for an hour did better on a quiz than students who used them for ten minutes.", "This compares more practice with less; it does not compare the cards with rereading.")],
     "Both groups studied for twenty minutes, one with cards and one by rereading, and the group with cards remembered more."),
    ("easy", "The White Roof",
     "Last spring the owner of a bakery had its black roof painted white. Her electric bills that summer were much lower "
     "than they had been the summer before, and she concludes that the white roof kept the building cooler.",
     WEAKEN.format(whose="the owner's conclusion"),
     "The summer after the roof was painted was a much cooler one than the summer before it.",
     [("On sunny afternoons the white roof was forty degrees cooler to the touch than the black roof next door.", "A cooler roof fits the owner's conclusion."),
      ("Painting the roof cost the owner of the bakery about as much as three months of electricity had.", "The cost of the paint does not show what the paint did."),
      ("The bakery used its ovens for the same number of hours, and kept the same opening times, in both summers.", "This rules out one other explanation, which makes the owner's conclusion stronger.")],
     "In a cooler summer the bakery would have needed less cooling whatever color its roof was."),
    ("easy", "Why the Bags Tear",
     "The paper bags at a grocery store often tear on the way home. Idris Valcourt, who works there, thinks that they "
     "tear because cold bottles make the paper damp, not because shoppers load the bags too heavily.",
     SUPPORT.format(whose="Valcourt's explanation"),
     "Dry bags held twenty pounds without tearing, but damp bags tore with only eight pounds in them.",
     [("Bags that held three bottles tore more often than bags that held one.", "More bottles make a bag both heavier and damper, so this does not tell the two causes apart."),
      ("The store pays slightly less for its paper bags than it used to pay for plastic ones.", "What the bags cost does not explain why they tear."),
      ("Most shoppers at the store put fewer than ten items in a bag, and many bring bags of their own from home.", "The number of items does not show whether damp or weight tears the paper.")],
     "A dry bag survives a heavy load and a damp bag fails with a light one, so the damp is what matters."),
    ("easy", "The Lamp at Quarry End (an invented novel)",
     "In Orla Penhallow's novel The Lamp at Quarry End, Tess Garrity takes over a village bakery from her uncle and "
     "learns the trade by herself, mostly at night. A reviewer claims that Tess is proud of what she has learned to "
     "do.",
     NOVEL.format(whose="the reviewer's claim"),
     "“She set the loaf where the morning light would fall on it, and found reasons to walk past it all day.”",
     [("“Her uncle had left the flour, two cracked bowls, and a debt to the miller that nobody had mentioned.”", "This describes what Tess was left, not how she feels about her baking."),
      ("“By four the ovens were lit, and by five the whole of Quarry End could smell what day of the week it was.”", "This shows that the bakery keeps to a routine; it does not show pride."),
      ("“She burned the first batch, and the second, and told the boy to say that the shop was shut.”", "Hiding two burned batches suggests embarrassment, not pride.")],
     "Tess puts the loaf where it looks its best and keeps going back to admire it, which shows pride in her work."),
    ("easy", "November Orchard (an invented poem)",
     "“November Orchard” is a short poem by Casimir Boyle about a visit to an orchard after the harvest. A student "
     "writes that the speaker of the poem enjoys being alone among the bare trees.",
     POEM.format(whose="the student's claim"),
     "“No one to answer, and nothing to mend: / I have the whole gray morning for a friend.”",
     [("“The ladder leans where the pickers let it lie, / one rung gone, against a pewter sky.”", "These lines describe the empty orchard but not how the speaker feels in it."),
      ("“I called your name as far as the lower gate / and heard it come back, hollow, thin, and late.”", "Calling for someone who does not answer suggests loneliness, not enjoyment."),
      ("“The frost has been here, tree by tree by tree, / and taken what the wasps had left for me.”", "These lines are about lost fruit, not about being alone.")],
     "The speaker calls the empty morning “a friend,” so being alone is welcome."),
    ("easy", "Room Nine (an invented story)",
     "In Delphine Asare's short story “Room Nine,” Marcus waits to be called in for a job interview. A critic notes that "
     "Marcus is nervous but tries to hide it from the other people in the room.",
     STORY.format(whose="the critic's observation"),
     "“He turned a page of the magazine now and then, for show, and kept his other hand in his pocket until it stopped shaking.”",
     [("“There were six chairs, and he had taken the one nearest the window, where there was at least a tree to look at.”", "Choosing a seat with a view does not show nerves or an effort to hide them."),
      ("“‘I'm scared to death,’ he told the woman beside him, and she laughed and said that she was too.”", "Here Marcus tells someone that he is afraid, so he is not hiding it."),
      ("“The clock over the door was four minutes fast; he had checked it against his watch.”", "Checking the clock may show impatience, but nothing is being hidden.")],
     "The shaking hand shows nerves, and the pocket and the magazine “for show” are how he hides them."),

    # ------------------------------------------------------------------ medium
    ("medium", "Grip",
     "Doctors often ask older patients to squeeze a small device that measures the strength of their grip, and "
     "they treat a weak reading as a warning. Physician Solveig Adeyemi contends that a "
     "weak grip is a sign that muscles all over the body have weakened, and not merely a sign of trouble in the hands.",
     SUPPORT.format(whose="Adeyemi's contention"),
     "Patients with weak grips and healthy hands were also slower than other patients to rise from a chair without using their arms.",
     [("Patients with arthritis in their fingers had weaker grips than patients of the same age without it.", "This ties a weak grip to trouble in the hands, which is the view Adeyemi rejects."),
      ("Patients' grips were a little stronger, on average, when they were measured in the afternoon than when they were measured soon after breakfast.", "The time of day does not show what a weak grip is a sign of."),
      ("The device gives nearly the same reading when a patient squeezes it twice.", "This shows that the device is reliable, not what a weak grip means.")],
     "Rising from a chair depends on the legs. If people with sound hands and weak grips also have weak legs, the weakness is general."),
    ("medium", "Red Capsule, Blue Capsule",
     "The same drug can be sold in capsules of any color, and makers usually choose the color for the look of the "
     "package. Pharmacologist Anselm Whitlock thinks that the choice matters. He proposes that the color of a sleeping "
     "pill affects how well patients feel that they have slept, whatever drug the pill contains.",
     SUPPORT.format(whose="Whitlock's proposal"),
     "Patients given a drug in blue capsules reported better sleep than patients given the same dose of it in red ones.",
     [("Patients given a strong drug in blue capsules reported better sleep than patients given a weak one in red capsules.", "The drugs differed as well as the colors, so either could be the cause."),
      ("When asked which capsules looked more likely to help them sleep, most patients could not decide between the blue and the red.", "This gives no sign that color matters to patients, and it does not concern pills they took."),
      ("Most of the sleeping pills sold in the country where Whitlock works are blue or white.", "Which colors are common does not show what a color does.")],
     "The drug and the dose were the same, so only the color can account for the difference in what patients reported."),
    ("medium", "Berry Syrup",
     "People who take a certain berry syrup every day in winter catch fewer colds than people who do not. The "
     "difference has held up in three large surveys, each in a different region. The company that sells the syrup "
     "therefore claims, in its advertisements, that the syrup prevents colds.",
     WEAKEN.format(whose="the company's claim"),
     "People who take the syrup every day are also more likely than others to sleep eight hours and to wash their hands often.",
     [("People who take the syrup every day say that they would recommend it to a friend.", "Satisfied customers are not evidence for or against an effect on colds."),
      ("When volunteers were assigned by lottery to take the syrup or a look-alike, those who took the syrup caught fewer colds.", "A lottery makes the groups alike in other ways, so this would strengthen the claim."),
      ("The syrup is made from berries that are gathered by hand in late summer.", "How the syrup is made does not bear on whether it works.")],
     "If the people who take the syrup also sleep more and wash their hands, those habits could explain why they catch fewer colds."),
    ("medium", "The Untidy Room",
     "Psychologist Lorcan Mbeki claims that an untidy room saps the persistence of the people who work in it. For "
     "evidence, he points to a study of college students: those who kept messy desks in their own rooms gave up on a "
     "hard puzzle sooner than those who kept neat ones.",
     WEAKEN.format(whose="Mbeki's claim"),
     "Students sent at random to work in an untidy room kept at the puzzle as long as students sent to a tidy one.",
     [("Students who keep messy desks were as likely as the others to say that they enjoy puzzles.", "Enjoying puzzles is a different matter from what a room does to persistence."),
      ("The puzzle was so hard that fewer than one student in ten managed to solve it.", "The difficulty was the same for everyone and does not bear on the room."),
      ("Students who tidied a messy room before they began the puzzle kept at it longer than students who left the room as they had found it.", "This fits the idea that untidiness reduces persistence.")],
     "Mbeki's students chose their own desks. When rooms are assigned at random and make no difference, the untidiness is not the cause."),
    ("medium", "The Nine-Hundred-Dollar Coat",
     "Most shoppers know what a loaf of bread ought to cost, but few know what a coat should. How, then, do they "
     "decide whether a coat is a bargain? Marketing researcher Ximena Torvald argues that they judge its price mainly "
     "by comparing it with whatever price they happened to see just before.",
     SUPPORT.format(whose="Torvald's argument"),
     "Shoppers called a $200 coat cheap after seeing one for $900 and expensive after seeing one for $60.",
     [("Shoppers who were shown a $900 coat and a $200 coat could seldom say which of the two had been made with better cloth.", "Judging the cloth is not the same as judging the price."),
      ("Shoppers with higher incomes were more willing than others to pay $900 for a coat.", "This concerns what people can afford, not what they compare a price with."),
      ("Shoppers called a $200 coat fairly priced whether they had just seen a coat for $900 or one for $60.", "If the earlier price made no difference, the argument would be weaker.")],
     "The same $200 looked cheap or expensive depending only on the price seen just before it."),
    ("medium", "Circling the Block",
     "Visitors to a city's center often blame its traffic on commuters who drive straight through. Economist Priyanka "
     "Oduya holds that much of the traffic has another source: drivers who have already arrived and are circling in "
     "search of a cheap place to park at the curb.",
     SUPPORT.format(whose="Oduya's position"),
     "When curb prices were raised until every block had an empty space or two, traffic thinned, though just as many cars parked each day.",
     [("When a new road let drivers go around the center instead of through it, traffic in the center fell by nearly a third.", "This suggests that many of the drivers had been passing through, which is the opposite of Oduya's view."),
      ("Parking garages in the center charge more per hour than the meters at the curb do.", "This may be why drivers want the curb, but it does not show how much traffic they make."),
      ("Drivers in the center say that finding a place to park is harder than it was ten years ago.", "A complaint about parking does not show how much of the traffic is looking for it.")],
     "As many cars parked as before, yet there was less traffic, so the cars that vanished must have been the ones circling."),
    ("medium", "Shade and Speed",
     "Engineers who want drivers to slow down usually put in speed bumps. Landscape architect Hollis Yamada recommends "
     "trees. Measuring traffic on forty residential streets, Yamada found that drivers go more slowly on streets lined "
     "with trees than on streets without them, and concludes that the trees cause drivers to slow down.",
     WEAKEN.format(whose="Yamada's conclusion"),
     "Streets with trees tend to be narrow, and drivers go just as slowly on narrow streets that have none.",
     [("On one wide avenue, drivers slowed after a double row of trees was planted, though nothing else about the avenue was changed.", "This is what the conclusion predicts."),
      ("People who live on streets with trees rate their neighborhoods as more pleasant than other people do.", "How residents feel about a street does not show why drivers slow down."),
      ("Trees along a street can lower the temperature of the pavement on summer afternoons.", "The temperature of the pavement is a separate benefit and has no bearing on speed.")],
     "If narrow streets slow drivers with or without trees, the width of the street, and not the trees, may explain the difference."),
    ("medium", "Flowers Beside the Wheat",
     "On one group of farms, fields of wheat with a strip of wildflowers along one edge lose less of their crop to "
     "aphids, small insects that suck the sap from plants. Entomologist Bram Okonjo attributes this to hoverflies and "
     "ladybugs, which are drawn to the flowers and whose young eat aphids.",
     SUPPORT.format(whose="Okonjo's explanation"),
     "Where fine mesh kept hoverflies and ladybugs off the wheat, aphids were as numerous beside the flowers as in fields without them.",
     [("Fields with a strip of flowers on two edges lost even less of their crop to aphids than fields with a strip on one.", "This shows again that flowers help, but not that the insects are the reason."),
      ("Hoverflies visit the flowers most often in the morning, before the wind rises.", "The hour at which the insects visit does not show that they protect the wheat."),
      ("Wheat beside the flowers grew slightly taller than wheat in the middle of the field.", "The height of the wheat does not show what became of the aphids.")],
     "Take the insects away and the flowers do no good, so the insects must be what protects the wheat."),
    ("medium", "Riding the Bow Wave",
     "Dolphins often swim just ahead of a moving ship, in the wave that its bow pushes forward. They may stay there "
     "for miles and then leave without any clear reason. Some observers call this play. Biologist Marguerite Finley "
     "suggests instead that the dolphins ride the wave in order to travel with less effort.",
     WEAKEN.format(whose="Finley's suggestion"),
     "Dolphins in the bow wave breathed as often, and their hearts beat as fast, as when they swam alone at the same speed.",
     [("Dolphins that had ridden the bow wave for an hour were less tired than dolphins that had swum the same distance on their own.", "This would support the suggestion that riding saves effort."),
      ("Dolphins left the bow wave when the ship slowed down to enter a harbor.", "A slow ship pushes a small wave, so this fits the suggestion as well as it fits any other."),
      ("Young dolphins were seen in the bow wave as often as older ones.", "The ages of the dolphins do not show why they ride.")],
     "Breathing and heart rate rise with effort. If both are the same in the wave as out of it, the wave saves the dolphins nothing."),
    ("medium", "Questions in the Margin",
     "A teacher can write “This paragraph needs an example” in the margin of an essay, or can write “What would an "
     "example look like here?” Education researcher Tobiah Reinholt argues that the second kind of comment is better: "
     "students revise their essays more thoroughly when comments are written as questions than when they are written "
     "as corrections.",
     SUPPORT.format(whose="Reinholt's argument"),
     "When one teacher wrote questions on half the essays, chosen at random, and corrections on the rest, the first half were changed more.",
     [("Students whose teacher wrote only questions made more changes to their essays than they had made to their essays in the year before.", "A year passed and there is no group with corrections to compare, so other causes are possible."),
      ("Most students told Reinholt that they would rather receive comments than a grade alone.", "This compares comments with grades, not questions with corrections."),
      ("Teachers needed about twice as long to write a question as to write a correction.", "The teacher's time does not show how the students revised.")],
     "The teacher and the assignment were the same and chance decided which essays got questions, so the kind of comment explains the difference."),
    ("medium", "Reading to Biscuit",
     "On Saturdays, children who dislike reading aloud can come to the town library and read to a calm old dog named "
     "Biscuit. After two months of this, most of the children read aloud in class more confidently than they did "
     "before. The librarian credits the dog, who, she says, is the one listener who cannot criticize them.",
     WEAKEN.format(whose="the librarian's explanation"),
     "Children who spent as many minutes reading to an adult volunteer gained just as much confidence.",
     [("Children who read to Biscuit asked to come back the next week more often than the librarian had expected.", "Eagerness to return fits the idea that the dog helps."),
      ("Biscuit had been trained to lie still for an hour before the library's program began.", "The dog's training explains its calm, not the children's progress."),
      ("Children who were nervous around animals gained less confidence than the rest.", "If the children who feared the dog gained least, the dog seems to matter.")],
     "If reading to a person does as much good, practice in reading aloud, and not the dog, may explain the gain."),
    ("medium", "Laundry at Midnight",
     "Power companies would like their customers to use less electricity in the early evening, when demand is highest. "
     "One company began to charge less for electricity used after 10 p.m., and within a few months much of its "
     "customers' laundry was being done at night. The company's analyst claims that the lower price is the reason.",
     SUPPORT.format(whose="the analyst's claim"),
     "Customers who were kept on the old, flat price went on running their machines at the same hours as before.",
     [("In a town nearby where the price never changed, customers also began to run their machines later that year.", "If people elsewhere did the same without a lower price, the price is probably not the reason."),
      ("New washing machines use less electricity for each load than the machines of ten years ago did.", "This concerns how much electricity a load needs, not the hour at which it is washed."),
      ("Customers used more electricity in the winter after the change than in the summer.", "Seasonal use does not show when people do their laundry or why.")],
     "Only customers offered the lower price changed their hours, which ties the change to the price."),
    ("medium", "Salt on the Bridge",
     "The concrete deck of a busy bridge is full of cracks. Most people in the city blame the heavy trucks that cross "
     "it on the way to the port. Engineer Wendell Achterberg argues that the trucks have done little harm, and that "
     "the salt spread on the deck each winter to melt the ice is the cause.",
     SUPPORT.format(whose="Achterberg's argument"),
     "The bridge's footpath, which is salted but carries no vehicles, is as badly cracked as the lanes.",
     [("The cracks in the deck are widest, and closest together, in the lane that the heaviest trucks use.", "This points to the trucks, which is the explanation Achterberg rejects."),
      ("The amount of salt spread on the bridge varies from one winter to the next, depending on how much snow and ice there is.", "A changing amount of salt shows nothing unless the cracks are compared with it."),
      ("Repairs to the deck cost the city more last year than repairs to all of its other bridges together.", "The cost of repairs does not show what made them necessary.")],
     "The footpath has the salt and not the trucks. If it cracks just as badly, the trucks are not needed to explain the cracks."),
    ("medium", "The Cartographer's Niece (an invented novel)",
     "Ruth, the narrator of Emeka Lundgren's novel The Cartographer's Niece, comes to the small port of Vessel to "
     "settle her aunt's estate and stays for a winter. A critic claims that Lundgren uses the town's buildings, more "
     "than its people, to suggest how little the place welcomes strangers.",
     NOVEL.format(whose="the critic's claim"),
     "“Every house on the quay stood with its back to the water, as if whoever came by sea had best keep going.”",
     [("“The houses were blue and yellow and a red that had been repainted so often it had grown a skin.”", "The colors are vivid, but nothing in the description turns strangers away."),
      ("“‘We don't get many visitors,’ said the woman at the inn, and did not say it as though she were sorry.”", "This does show an unfriendly town, but through what a person says and not through its buildings."),
      ("“The church had lost its bell in some war, and the hour was called out from the tower by a boy with a cold.”", "The detail about the church is odd and a little comic; it does not concern strangers.")],
     "Houses that turn their backs on the sea, and tell those who arrive to keep going, make the buildings themselves unwelcoming."),
    ("medium", "The Understairs (an invented play)",
     "In Fenella Drabwell's play The Understairs, Mr. Pell rents out the cold rooms at the bottom of his house. He has "
     "a good deal to say about generosity, especially to his tenant Mrs. Tully. A director argues that the audience "
     "should notice the gap between what Pell says and what he does.",
     PLAY.format(whose="the director's argument"),
     "“PELL: What's mine is yours, Mrs. Tully, always has been. (He counts the coal in her bucket and takes two lumps back.)”",
     [("“PELL: I never gave a man a penny in my life, and I'll tell you why: he'd only have spent it.”", "Pell openly admits that he is not generous here, so his words and deeds would match."),
      ("“MRS. TULLY: He's a hard man on a Friday, when the rent is due, and I've not known him much softer on a Monday.”", "This is another character's opinion of Pell; it gives none of his talk of generosity."),
      ("“PELL: A warm hearth wants sharing, I always say. (He pulls out the good chair and helps Mrs. Tully into it.)”", "Here Pell does what he says, so there is no gap.")],
     "Pell says that all he has is hers while he takes back two lumps of her coal, so his act contradicts his words."),
    ("medium", "Cracks and Seams (an invented artist)",
     "The sculptor Dagny Falkenrath worked in fired clay, a material that often cracks or bursts in the kiln. Her "
     "notebooks cover thirty years of such mishaps. An art historian claims that Falkenrath came to treat accidents in "
     "the studio as part of her work and not as damage to it.",
     "Which quotation from Falkenrath's notebooks most effectively supports the art historian's claim?",
     "“The kiln split the shoulder last night. I have moved the lamp so that the split is the first thing one sees.”",
     [("“Third firing lost. I have swept up the pieces and ordered more clay, and shall begin the figure again on Monday.”", "Throwing the pieces away and starting over treats the accident as damage."),
      ("“Visitors ask why there are no faces. I tell them that a face does all the talking and I would like to hear the hands.”", "This explains a choice she made on purpose, not an accident."),
      ("“Clay remembers. Press a thumb into it, smooth it over, and the fire will find the thumb again.”", "This describes how clay behaves; it does not say what she makes of a mishap.")],
     "She arranges the light to show off the split, so an accident has become the center of the piece."),
    ("medium", "To My Father's Truck (an invented poem)",
     "“To My Father's Truck,” by Rosalind Achebe-Stroud, is spoken by a grown daughter who must decide what to do with "
     "the pickup that her father drove for most of his life. In an essay, a student claims that the speaker describes "
     "the truck as though it were a tired but loyal worker.",
     POEM.format(whose="the student's claim"),
     "“You coughed, and cleared your throat, and went to work, / as he did, in the dark, without a word.”",
     [("“Your key still hangs beside the kitchen door / between the calendar and his good hat.”", "The key is an object among others; nothing makes the truck seem a worker."),
      ("“They offered me four hundred and a tow. / I said I'd think about it, and I have.”", "These lines are about selling the truck, not about its character."),
      ("“You left us twice on Route 11 in the snow, / and twice he walked the seven miles home.”", "A truck that breaks down and leaves the family stranded does not seem loyal.")],
     "The truck coughs, clears its throat, and goes to work in the dark, as a tired and faithful worker would."),
    ("medium", "Leaving Harrow Farm (an invented novel)",
     "Harriet Sloane, the heroine of Augustin Merrow's novel Leaving Harrow Farm, moves to the city at nineteen, "
     "against the wishes of her parents. Readers have admired her certainty. One critic goes so far as to assert that "
     "Harriet, once she has decided to go, never doubts that she is right.",
     "Which quotation from the novel would most directly weaken the critic's assertion?",
     "“She had the ticket out twice before the junction, and both times looked to see what it would cost to turn back.”",
     [("“Her mother wept at the gate, and her father, who did not, asked three times whether she had her gloves.”", "These are her parents' feelings about her going, not a doubt of her own."),
      ("“The city was louder than she had been told and smelled of hot iron, and she stood in the middle of it and laughed.”", "Laughing with pleasure at the city fits the idea that she has no doubts."),
      ("“For a year before she spoke of it, she had lain awake and argued both sides of the matter with the ceiling.”", "This doubt came before she decided; the critic speaks only of the time afterward.")],
     "On the train, after her decision, Harriet twice looks up the price of going back, which shows that she is unsure."),

    # ------------------------------------------------------------------ hard
    ("hard", "The Window and the Wall",
     "At one hospital, surgical patients whose rooms look out on trees tend to go home sooner than patients in rooms "
     "without windows. The staff put this down to daylight. Physician Halima Strand maintains instead that what helps "
     "is the sight of the trees itself, and that light alone would do little.",
     SUPPORT.format(whose="Strand's view"),
     "Patients whose windows faced a blank wall across a sunny courtyard stayed as long as patients who had no window.",
     [("Patients whose windows faced trees went home sooner in June, when the days are long, than in December.", "Longer days and faster recovery would fit the staff's explanation, which Strand rejects."),
      ("Patients whose windows faced south, and got the most sun, went home sooner than patients whose windows faced north.", "More sun and a faster recovery would fit the staff's explanation, not Strand's."),
      ("Patients in rooms with a view of trees asked their nurses to raise the blinds more often than patients in the other rooms did.", "Wanting to see out does not show whether the light or the trees speeds recovery.")],
     "These patients had the light but not the trees and did no better than patients with neither, so light alone does little."),
    ("hard", "Six Years or Three",
     "A regional health office offers a scan that can find a certain slow illness before a patient feels anything. Patients "
     "whose illness is found by the scan live, on average, six years after the diagnosis; those diagnosed after symptoms "
     "appear live three. The office concludes that being found by the scan adds three years to a patient's life.",
     WEAKEN.format(whose="the office's conclusion"),
     "Patients in the two groups died, on average, at the same age.",
     [("Patients whose illness was found by the scan began treatment sooner after the diagnosis than the other patients did.", "Prompt treatment is a way in which the scan might lengthen life, so this does not count against the conclusion."),
      ("The scan fails to find the illness in about one of every ten patients who have it.", "The conclusion is about patients whose illness the scan does find."),
      ("Some patients diagnosed after symptoms appeared lived longer than some patients whose illness was found by the scan.", "Exceptions on both sides are compatible with a difference between the averages.")],
     "If both groups died at the same age, the scan started the count of years earlier without adding any years to it."),
    ("hard", "Interrupted",
     "In a series of experiments, people remembered tasks they had been made to abandon better than tasks they had "
     "finished. Psychologist Ferran Osei, who ran the experiments, attributes this to a lingering wish to complete the "
     "abandoned task. Skeptics reply that an interruption is simply an unusual event, and that unusual events are easy "
     "to remember.",
     SUPPORT.format(whose="Osei's explanation"),
     "The advantage vanished when people were interrupted in the same way but told that the task had already served its purpose.",
     [("The advantage was larger when the interruption was a loud alarm than when it was a quiet request.", "A more striking interruption having a larger effect is what the skeptics would expect."),
      ("People recalled abandoned tasks better than finished ones even when they had disliked both kinds.", "This shows that the effect is general but does not choose between the two explanations."),
      ("The advantage was as large for people told that they need not return to the task as for people told that they would soon resume it.", "If the prospect of finishing made no difference, the wish to finish would seem not to matter.")],
     "The interruption was as unusual as ever, yet with no reason left to finish, the effect was gone. That favors the wish to finish."),
    ("hard", "Smoke Under the Door",
     "In an experiment, people who smelled smoke were slower to report it in a crowded waiting room than when alone. "
     "One reading of this is divided responsibility: each person assumes that someone else will act. Psychologist "
     "Nadezhda Quill offers another account, in which people read the calm faces around them as proof that nothing is "
     "wrong.",
     SUPPORT.format(whose="Quill's account"),
     "People in full rooms who could not see one another's faces reported the smoke as quickly as people who were alone.",
     [("People in full rooms who were told that another person had been put in charge reported the smoke more slowly still.", "This shows the effect of believing that someone else will act, which is the account Quill disputes."),
      ("People in full rooms later said that they had not been influenced by the others around them.", "People may not know what influenced them, and as it stands this counts against Quill's account."),
      ("People reported the smoke more slowly the larger the number of others in the room.", "Both accounts predict this: more people means more calm faces and more people who might act.")],
     "With the faces hidden, others were still present to share the responsibility, yet the delay disappeared. Calm faces must have caused it."),
    ("hard", "The Faster Bus",
     "In a single month a transit agency gave Route 9 a lane of its own and began to let riders on the route pay "
     "before boarding. Trips from one end to the other became a fifth shorter. The agency credits the new lane, which "
     "cost far more than the ticket machines did, and plans to build others like it.",
     WEAKEN.format(whose="the agency's explanation"),
     "On Route 22, where riders began to pay before boarding but no lane was built, trips also became a fifth shorter.",
     [("On Route 9, trips became shorter by the same amount at noon as during the evening rush.", "A steady gain through the day does not show which of the two changes produced it."),
      ("On Route 31, which got a lane but kept its old way of paying, trips became almost a fifth shorter.", "A lane that works by itself would support the agency."),
      ("Riders on Route 9, asked which of the two changes they valued more, chose paying before boarding by a wide margin over the new lane.", "What riders value is not evidence of what shortened the trips.")],
     "Paying in advance produced the same gain with no lane at all, so the lane need not be the reason."),
    ("hard", "Old Wheat, New Wheat",
     "On the test plots of a research station, modern varieties of wheat yield far more than varieties of a century "
     "ago, and visitors are told that the old ones are simply inferior. Agronomist Casper Nwosu disagrees. The old "
     "varieties, he argues, were suited to poor, unfertilized soil, and they look feeble only because they are tested "
     "on ground prepared for their successors.",
     SUPPORT.format(whose="Nwosu's argument"),
     "On unfertilized plots, the old varieties yielded slightly more than the modern ones.",
     [("On fertilized plots, the modern varieties yielded about twice as much as the old ones did, in wet years and dry years alike.", "This is the comparison that Nwosu calls unfair; it does not show how the old varieties do on poor soil."),
      ("Both the old varieties and the modern ones yielded more on fertilized plots than on unfertilized plots.", "That fertilizer helps every variety does not show that the old ones suit poor soil."),
      ("Flour milled from the old varieties contained more protein than flour from the modern ones.", "Protein is a different merit; the argument concerns yield and soil.")],
     "If the old varieties do better where the soil is poor, their weakness on rich soil reflects the test and not the wheat."),
    ("hard", "Sweet After Frost",
     "Gardeners say that carrots taste sweeter after a frost. One explanation is that the plant answers cold by turning "
     "starch into sugar. A botanist, Eleni Marchetti-Boone, suspects a duller cause: carrots pulled after a frost have "
     "simply been in the ground longer than carrots pulled before it.",
     SUPPORT.format(whose="Marchetti-Boone's suspicion"),
     "Carrots pulled in December tasted as sweet from a warm greenhouse as from a frosty field sown on the same day.",
     [("Carrots pulled in December, after the frosts, tasted sweeter than carrots pulled from the same rows in September.", "The December carrots were both older and colder, so either cause would fit."),
      ("Carrots of one age, stored for a month, grew sweeter in a cold cellar than in a warm kitchen.", "Here age is the same and cold makes the difference, which favors the other explanation."),
      ("Parsnips and turnips, according to the same gardeners, also taste sweeter when they are pulled after a frost.", "Other roots that follow the rule may do so for either reason.")],
     "The carrots were the same age and only some had met the cold. Equal sweetness means that age, not frost, was responsible."),
    ("hard", "Toward the Light",
     "Newly hatched sea turtles climb out of the sand at night and head for the water. On most beaches the sea is both the "
     "lowest and the brightest thing in view. Biologist Thandiwe Karlsson contends that hatchlings steer by the light and "
     "not by the slope of the sand.",
     SUPPORT.format(whose="Karlsson's contention"),
     "On sand that sloped down away from a lamp, hatchlings crawled uphill to reach it.",
     [("On a dark beach with a gentle slope, hatchlings took longer to reach the sea than on a dark beach with a steep one.", "This suggests that the slope matters, which is the possibility Karlsson rejects."),
      ("On nights with a bright moon over the sea, hatchlings on sloping beaches reached the water without wandering.", "Light and slope pointed the same way, so either could have guided them."),
      ("Hatchlings that had crawled down to the water once were able, a day later, to do so again.", "Repeating the trip does not show which cue they followed.")],
     "Here the two cues pointed in opposite directions, and the hatchlings followed the light."),
    ("hard", "Who Teaches the Small Classes",
     "In one state, students in small classes learn more in a year than students in large ones. Economist Obadiah "
     "Finch cautions that in the schools there, experienced teachers are given first choice of classes and usually "
     "choose small ones. Experience, he suggests, and not class size, may account for the difference.",
     SUPPORT.format(whose="Finch's suggestion"),
     "Among classes taught by teachers with equal experience, students learned as much in large classes as in small ones.",
     [("Among small classes, students learned more from experienced teachers than from new ones.", "Experience may matter without being the reason for the gap between small and large classes."),
      ("Experienced teachers assigned at random to small classes saw their students learn more than experienced teachers assigned to large ones did.", "With experience held equal, this would credit the size of the class."),
      ("Schools that made all their classes smaller had to hire many new teachers within a year.", "This describes a consequence of small classes, not the cause of the difference that Finch discusses.")],
     "If the gap disappears once teachers of equal experience are compared, the size of the class was not producing it."),
    ("hard", "Warmer Rooms",
     "When a housing association replaced old heaters with models that need a fifth less fuel to produce the same warmth, "
     "fuel use barely changed. Engineer Sunniva Paulson denies that the new heaters failed to perform as designed. The "
     "savings, she proposes, were spent by the residents on comfort.",
     SUPPORT.format(whose="Paulson's proposal"),
     "Homes with the new heaters were kept several degrees warmer than before.",
     [("Homes with the new heaters used less fuel in a mild winter than they did in a severe one.", "Any heater burns less fuel in mild weather; this does not show where the savings went."),
      ("In the laboratory, the new heaters needed a fifth less fuel than the old ones to warm a room to the same temperature.", "This restates the design; it does not show what residents did with the savings."),
      ("Residents told the association that the new heaters were quieter and simpler to use than the ones they had replaced.", "Quiet and simplicity are improvements, but they would not use up the fuel that was saved.")],
     "Better heaters set to a higher temperature would burn about as much fuel as before, which is what the proposal says."),
    ("hard", "White Lumps",
     "The mortar in an old harbor wall is full of white lumps of lime. They were long taken for a sign of careless mixing. "
     "Because water can dissolve lime and leave it behind in a crack, sealing it, archaeologist Pilar Venkataraman argues "
     "that the builders put the lumps there on purpose.",
     SUPPORT.format(whose="Venkataraman's argument"),
     "The same builders used smooth mortar, made with the same lime, in storerooms that seawater never reached.",
     [("Several hairline cracks in the wall have been filled, from one side to the other, with lime from lumps beside them.", "This shows that the lumps seal cracks, not that anyone intended them to."),
      ("The lumps are larger, and less evenly spread, in the parts of the wall that were built in the greatest hurry.", "This would suggest haste, which fits the idea of careless mixing."),
      ("Mortar with white lumps was used by other builders on the same coast both before and after the wall was built.", "Others may have mixed carelessly or by design; their mortar does not settle the question.")],
     "Builders who could make smooth mortar, and who kept the lumpy kind for places where water would crack it, chose the lumps."),
    ("hard", "The New Reef",
     "Two years after a reef of oyster shells was laid on the muddy floor of a bay, divers counted hundreds of young "
     "fish living among the shells, where before there had been only a few. The reef's sponsors, who hope to build "
     "more, claim that it has increased the number of fish in the bay.",
     WEAKEN.format(whose="the sponsors' claim"),
     "As fish gathered at the reef, their numbers on the mud around it fell by about as much.",
     [("Fish that lived at the reef had fuller stomachs, and grew faster, than fish of the same age elsewhere in the bay.", "Better feeding would help a population to grow, which fits the claim."),
      ("The number of young fish at the reef was lower in the second winter than in the second summer.", "A seasonal dip is compatible with an increase over the two years."),
      ("Most of the young fish counted at the reef belonged to only three of the bay's many species.", "Even if few species benefited, the number of fish in the bay could have risen.")],
     "If each fish at the reef is one fewer on the mud, the reef has moved the bay's fish without adding to them."),
    ("hard", "The Winter Ledger (an invented novel)",
     "In Tomasz Ellery-Vance's novel The Winter Ledger, an old clerk writes the history of his family. A scholar "
     "claims that the clerk does more than forget: he knows that he alters the past as he records it, and he lets the "
     "reader see that he knows.",
     NOVEL.format(whose="the scholar's claim"),
     "“I have given my brother the gray horse here. He never had it; but he wanted it so, and who is left to object?”",
     [("“Whether it was the spring of the flood or the spring after, I can no longer say, and there is nobody to ask.”", "The clerk admits that he has forgotten; he does not admit that he has changed anything."),
      ("“My sister says that there was no dog. I set down what I saw, and I saw a dog, and it was brown.”", "The clerk may be wrong, but he insists that he is telling the truth."),
      ("“A ledger is an honest book. Every figure in it must be answered for by some other figure, and in the end the page forgives nothing.”", "This praises honest records in general; it admits no change to the family's past.")],
     "The clerk says outright that his brother never had the horse and that he has written it in regardless."),
    ("hard", "Tide Table (an invented poem)",
     "Ansel Kirkbride's poem “Tide Table” follows the keeper of a small harbor through the routine of one day, from "
     "the first reading of the tide to the last. Most readers have found the poem bleak. A critic argues, on the "
     "contrary, that the keeper takes comfort in repetition and does not merely put up with it.",
     POEM.format(whose="the critic's argument"),
     "“High water, six-oh-nine. I write it down / and am let in again, like someone known.”",
     [("“High water, six-oh-nine. The pencil's worn / to half the length it had when I was sworn.”", "The worn pencil marks how long the routine has lasted, not how the keeper feels about it."),
      ("“Low water, noon. The mud has nothing new / to tell the glass, and I have nothing, too.”", "Having nothing new to tell sounds weary; it gives no comfort."),
      ("“Low water, noon. One does the thing one must: / the glass, the gauge, the brass, the bread, the dust.”", "Doing what one must is putting up with the routine, which the critic says is not the whole of it.")],
     "To be “let in again, like someone known” is to be welcomed, so the daily entry is a comfort to the keeper."),
    ("hard", "Aunt Philippa's String (an invented story)",
     "The narrator of Beatrix Oyelowo-Hart's story “Aunt Philippa's String” recalls, with a good deal of mockery, an "
     "aunt who saved string, wrapping paper, and the ends of candles. A critic contends that by the close of the story "
     "the mockery has given way, in spite of the narrator, to admiration.",
     STORY.format(whose="the critic's contention"),
     "“It was absurd, that drawer; and when the river took the road that March, it was the only drawer in the village with anything in it.”",
     [("“She had string for parcels, string for beans, and a ball labeled, in her upright hand, Pieces Too Short to Use.”", "The label is part of the joke; the narrator does not yet admire anything."),
      ("“I have always thought well of thrift, and I told her so, and she looked at me as if I had asked her for money.”", "The narrator claims to have admired thrift all along, so no mockery gives way."),
      ("“We laughed about the string for years, my cousins and I, and when she was gone we threw it out by the armful.”", "The mockery lasts to the end here; it never turns into respect.")],
     "The sentence begins by calling the drawer absurd and ends by granting that it alone was of use when the road was lost."),
    ("hard", "Letters from the Balcony (an invented composer)",
     "The composer Lev Arrandale gave his last performance at forty. For the remaining thirty years of his life he "
     "seldom appeared in public, refused every invitation to play, and left the premieres of his own works to others. "
     "Arrandale, his biographer claims, had come to dislike audiences.",
     "Which quotation from Arrandale's letters would most directly weaken the biographer's claim?",
     "“I sit in the balcony now, behind a pillar, for the pleasure of hearing them hold their breath.”",
     [("“They cough in the slow movement. They have always coughed in the slow movement. I begin to think they save it up for me.”", "Complaining about coughing listeners fits the biographer's claim."),
      ("“I played the new sonata through last night for the cat, who left, I thought, at a well-chosen moment.”", "Playing at home for a cat fits a man who avoids audiences; it does not show that he likes them."),
      ("“You ask whether I miss the applause. I miss the piano in Trieste, and the man who used to tune it.”", "He passes over the applause and names other things, which does not show any fondness for audiences.")],
     "He still goes to concerts, out of sight, for the pleasure of listening to an audience listen; that is not dislike."),
]


# ------------------------------------------------------------------ displays

GRAPH = "Which choice most effectively uses data from the graph to complete the text?"
TABLE = "Which choice most effectively uses data from the table to complete the text?"
G_SUPPORT = "Which choice best describes data from the graph that support {whose}?"
T_SUPPORT = "Which choice best describes data from the table that support {whose}?"
G_WEAKEN = "Which choice best describes data from the graph that weaken {whose}?"
T_WEAKEN = "Which choice best describes data from the table that weaken {whose}?"


def _table(caption, headers, *rows):
    return {"type": "table", "table": {"caption": caption, "headers": list(headers),
                                       "rows": [[str(c) for c in row] for row in rows]}}


def _bars(caption, x_label, y_label, categories, y, **series):
    """Grouped bars; a series is named by its keyword, with _ for a space."""
    return F.stimulus(F.bar_chart(caption, x_label, y_label, categories,
                                  [(name.replace("_", " "), values) for name, values in series.items()], y=y))


def _lines(caption, x_label, y_label, x, y, **series):
    """A value for each tick of the horizontal axis ``x = (first, last, step)``."""
    lo, hi, step = x
    xs = range(lo, hi + step, step)
    return F.stimulus(F.line_graph(caption, x_label, y_label, x, y,
                                   [(name.replace("_", " "), list(zip(xs, values, strict=True))) for name, values in series.items()]))


GRAPHS = [
    # ------------------------------------------------------------------ easy
    ("easy", "Rye Before Corn",
     "Rain washes soil away from fields that are left bare over the winter. Agronomist Lucille Abara compared bare fields "
     "with fields planted in rye, on slopes of three kinds. The rye reduced the loss everywhere, but it saved the most soil "
     "on steep slopes, where ______",
     _bars("Soil lost in one winter, in tons per acre", "Slope", "Tons per acre", ["Gentle", "Moderate", "Steep"], (0, 14, 2),
           Bare=[4, 8, 14], Rye=[2, 4, 6]),
     GRAPH,
     "the loss was 14 tons per acre on bare fields but only 6 tons on fields with rye.",
     [("the loss on bare fields was 14 tons per acre, compared with 8 tons on moderate slopes.", "This is accurate, but it compares two bare slopes and leaves the rye out."),
      ("the loss was 14 tons per acre on bare fields but only 2 tons on fields with rye.", "The bar for rye on steep slopes stands at 6; the 2 belongs to gentle slopes."),
      ("fields with rye lost 6 tons per acre, more than fields with rye lost on slopes of any other kind.", "This is accurate, but without the bare fields it does not show what the rye saved.")],
     "The sentence is about what rye saves on steep slopes, so it needs the loss there with rye and without it: 6 tons against 14."),
    ("easy", "Following the Sun",
     "A solar panel that is fixed in place faces the sun squarely for only part of the day. A panel on a motor can turn to "
     "follow it. Engineer Dov Castellane measured one of each on a clear day in June. The motor made no difference at noon, "
     "but it helped a good deal in the morning: at 8 a.m., ______",
     _lines("Power from two solar panels on one day", "Hour (24-hour clock)", "Watts", (6, 18, 2), (0, 600, 100),
            Fixed=[0, 200, 500, 600, 500, 200, 0], Turning=[0, 400, 600, 600, 600, 400, 0]),
     GRAPH,
     "the turning panel produced 400 watts and the fixed one only 200.",
     [("each of the two panels produced 600 watts, the most that either reached.", "That is the reading for noon, when the motor made no difference."),
      ("the turning panel produced 400 watts, which is 200 watts less than it did at noon.", "This is accurate, but it says nothing about the fixed panel."),
      ("the turning panel produced 500 watts and the fixed one only 200.", "The line for the turning panel stands at 400 at 8 a.m., not at 500.")],
     "To show that the motor helped at 8 a.m., the sentence must compare the two panels at that hour: 400 watts against 200."),
    ("easy", "The Book Cart",
     "Last fall an elementary school put a cart of books by its front door and let children take one home every night "
     "without signing it out. Children in every grade read more at home afterward. The librarian, Ottoline Baptiste, claims "
     "that the youngest children changed their habits the most.",
     _table("Minutes of reading at home per day, before and after the cart arrived", ["Grade", "Before", "After"],
            ["First", 12, 21], ["Third", 18, 24], ["Fifth", 22, 23]),
     T_SUPPORT.format(whose="Baptiste's claim"),
     "First graders went from 12 minutes a day to 21, while fifth graders went only from 22 to 23.",
     [("After the cart arrived, third graders read for 24 minutes a day, longer than the other grades did.", "This is accurate, but it describes one moment, not a change in habits."),
      ("After the cart arrived, first graders read for more minutes a day than third or fifth graders did.", "At 21 minutes, first graders still read less than third graders (24) and fifth graders (23)."),
      ("Before the cart arrived, fifth graders read for 22 minutes a day and first graders for only 12.", "This is accurate, but it describes the time before the cart, so it shows no change.")],
     "A claim about who changed most needs each group's figures before and after. First graders gained nine minutes and fifth graders one."),
    ("easy", "Was It Baker or a Baker?",
     "Psychologist Imre Solano showed people photographs of strangers along with each stranger's name and job. Later he "
     "showed them the photographs again and asked what they remembered. Names, he found, fade from memory much faster than "
     "jobs do: ______",
     _bars("Names and jobs remembered, by time since the photographs were shown", "Time since", "Percent remembered",
           ["1 hour", "1 day", "1 week"], (0, 80, 10), Names=[60, 40, 20], Jobs=[80, 70, 60]),
     GRAPH,
     "over the week, memory for names fell from 60 percent to 20, while memory for jobs fell from 80 percent only to 60.",
     [("an hour after they saw the photographs, people remembered 60 percent of the names and 80 percent of the jobs.", "This is accurate, but a single moment cannot show how fast anything fades."),
      ("after a week, people remembered 40 percent of the names that they had been shown and 70 percent of the jobs.", "Those are the bars for one day, not for one week."),
      ("over the week, memory for names and memory for jobs both fell, and by about the same number of points.", "Names fell by 40 points and jobs by 20.")],
     "“Fade faster” is a claim about change over time, so it needs the first and last figures for both names and jobs."),
    ("easy", "What the Box Says",
     "The name of a breakfast cereal may tell a shopper very little about what is inside. Dietitian Gwendolyn Sato "
     "warns that a cereal with a wholesome name can hold as much sugar as one that sounds like candy. For instance, "
     "______",
     _table("Grams in one serving of four cereals", ["Cereal", "Sugar", "Fiber"],
            ["Candy Loops", 12, 1], ["Farm Harvest", 12, 6], ["Bran Squares", 5, 7], ["Corn Crisps", 3, 1]),
     TABLE,
     "a serving of Farm Harvest contains 12 grams of sugar, the same as a serving of Candy Loops.",
     [("a serving of Farm Harvest contains 6 grams of fiber, but a serving of Candy Loops contains only 1.", "This is accurate, but Sato's warning is about sugar, not fiber."),
      ("a serving of Bran Squares contains 12 grams of sugar, as much as a serving of Candy Loops.", "Bran Squares has 5 grams of sugar, not 12."),
      ("a serving of Bran Squares contains 5 grams of sugar, fewer than half as many as a serving of Candy Loops.", "This is accurate, but here the wholesome name goes with less sugar, not with as much.")],
     "The example has to pair a wholesome name with a candy-like one and show equal sugar: Farm Harvest and Candy Loops both have 12 grams."),
    ("easy", "Two Bays",
     "Seagrass needs clear water, since it cannot live without light. In 2005 the towns around South Bay began to "
     "clean their wastewater before releasing it, which made the bay clearer. The towns around North Bay made no such "
     "change. Marine ecologist Itziar Holm argues that cleaner water allowed the seagrass in South Bay to recover.",
     _lines("Area of seagrass in two bays", "Year", "Acres", (2000, 2020, 5), (0, 500, 100),
            North_Bay=[400, 300, 200, 200, 100], South_Bay=[500, 300, 300, 400, 500]),
     G_SUPPORT.format(whose="Holm's argument"),
     "From 2005 to 2020, seagrass spread from 300 acres to 500 in South Bay but shrank from 300 to 100 in North Bay.",
     [("In 2005, the two bays held equal areas of seagrass, about 300 acres each, though South Bay had once held more.", "This is accurate, but it describes the bays before the cleaner water could have an effect."),
      ("From 2005 to 2020, seagrass spread in both of the bays, though it spread faster in South Bay.", "Seagrass in North Bay shrank over those years; it did not spread."),
      ("In 2020, North Bay held only 100 acres of seagrass, the smallest area shown for either bay in any year.", "This is accurate, but by itself it does not show a recovery in South Bay.")],
     "The two bays were alike in 2005. Afterward the seagrass grew only where the water was cleaned."),
    ("easy", "Boxes in a Damp Warehouse",
     "Engineer Paloma Reyes-Ivers stacked weights on boxes made of four materials until the boxes gave way. She tested some "
     "of the boxes dry and others after a week in damp air. The strongest material when dry, she found, was not the best "
     "choice for a damp warehouse: ______",
     _bars("Weight held by four kinds of box", "Material", "Pounds", ["Thin card", "Thick card", "Waxed card", "Plastic"],
           (0, 100, 20), Dry=[40, 100, 80, 80], Damp=[20, 40, 60, 80]),
     GRAPH,
     "thick card held 100 pounds when dry but only 40 when damp, half of what damp plastic held.",
     [("thin card held only 40 pounds when dry and 20 when damp, less than any other material did.", "This is accurate, but thin card was not the strongest material when dry."),
      ("waxed card held 100 pounds when dry but only 60 when damp, less than damp plastic held.", "Waxed card held 80 pounds when dry; the 100 belongs to thick card."),
      ("plastic held 80 pounds when dry and the same 80 pounds after a week in damp air.", "This is accurate and shows a strength of plastic, but it does not mention the material that was strongest when dry.")],
     "Thick card was the strongest when dry. Its drop to 40 pounds, below damp plastic's 80, shows why it is a poor choice in the damp."),
    ("easy", "Walking Together",
     "Advice to walk for half an hour a day is easy to follow for a week and hard to follow for six months. Physician "
     "Tendai Brightwater assigned patients at random to walk alone or to walk with a group. She claims that a group "
     "helps people to keep going.",
     _bars("Patients who were still walking every day", "Weeks since the start", "Percent", ["Week 4", "Week 8", "Week 12", "Week 24"],
           (0, 100, 20), Alone=[80, 60, 40, 20], Group=[100, 80, 80, 60]),
     G_SUPPORT.format(whose="Brightwater's claim"),
     "At week 24, 60 percent of the patients in groups were still walking, compared with 20 percent of those on their own.",
     [("Among patients who walked alone, the share still walking fell from 80 percent at week 4 to 20 at week 24.", "This is accurate, but without the groups it does not show that company helps."),
      ("At week 24, 80 percent of the patients in groups were still walking, compared with 40 percent of the others.", "Those are the bars for week 12; at week 24 the figures are 60 and 20."),
      ("The share of patients in groups who were still walking was the same at week 12 as it had been at week 8.", "This is accurate, but it does not compare the groups with patients who walked alone.")],
     "The claim compares groups with people walking alone over the long run, and at week 24 three times as many in groups were still walking."),
    ("easy", "Apartments by the Station",
     "For years, only parking lots surrounded Harbor station. In 2018 the city changed its rules so that apartments "
     "could be built there. The rules around Mill Street station, on the same line, were left alone. City planner "
     "Rowena Diaz claims that the new apartments have brought riders to Harbor.",
     _lines("Riders per day at two stations, in thousands", "Year", "Riders (1,000s)", (2015, 2023, 2), (0, 25, 5),
            Harbor=[5, 5, 10, 15, 20], Mill_Street=[15, 15, 15, 15, 15]),
     G_SUPPORT.format(whose="Diaz's claim"),
     "Daily riders at Harbor rose from 5,000 in 2017 to 20,000 in 2023, while those at Mill Street held at 15,000.",
     [("In 2015, Mill Street had 15,000 riders a day, three times as many as Harbor had in the same year.", "This is accurate, but it describes a time before the rules were changed."),
      ("Between 2017 and 2023, daily riders rose at both stations, but they rose by a larger number at Harbor.", "The line for Mill Street is flat; its riders did not increase."),
      ("In 2021, the two stations had the same number of riders, about 15,000 a day at each of them.", "This is accurate, but one year does not show that riders were brought to Harbor.")],
     "Riders rose at the station where apartments went up and not at the one where nothing changed."),
    ("easy", "A Door for Small Crabs",
     "A crab trap catches small crabs, which must be thrown back, along with large ones, which may be sold. A ring set "
     "in the wall of the trap lets small crabs walk out again. Some crews fear that the rings will cost them large "
     "crabs too. A trial by biologist Femi Grayling suggests that they need not worry: ______",
     _table("Crabs caught in 100 traps of each kind", ["Trap", "Small", "Large"],
            ["No ring", 210, 95], ["One ring", 90, 96], ["Two rings", 40, 94]),
     TABLE,
     "traps with two rings caught 94 large crabs, almost the same number as the 95 caught by traps with none.",
     [("traps with two rings caught only 40 small crabs, far fewer than the 210 caught by traps with no ring.", "This is accurate and shows that the rings work, but the crews' fear is about large crabs."),
      ("traps with two rings caught 210 large crabs, more than twice as many as traps with no ring caught.", "The 210 is the number of small crabs in traps with no ring."),
      ("traps with one ring caught 96 large crabs and 90 small ones, so nearly half of the catch had to be thrown back.", "This is accurate, but it does not compare the catch of large crabs with and without rings.")],
     "The fear is that rings lose large crabs. Traps with two rings caught 94 of them and traps without rings 95."),
    ("easy", "Counting to Three",
     "In the schools that researcher Beatriz Kowalczyk visited, most teachers called on a student about one second "
     "after asking a question. She asked teachers of two grades to wait longer and counted the students who raised "
     "their hands. A longer pause helped students of both ages: ______",
     _bars("Students who raised a hand, by length of the teacher's pause", "Pause", "Percent of students",
           ["1 second", "3 seconds", "5 seconds"], (0, 60, 10), Grade_4=[30, 50, 60], Grade_8=[20, 40, 50]),
     GRAPH,
     "a pause of 5 seconds instead of 1 raised the share from 30 percent to 60 in grade 4 and from 20 to 50 in grade 8.",
     [("after a pause of 3 seconds, 50 percent of the students in grade 4 raised a hand, compared with 40 percent of those in grade 8.", "This is accurate, but it compares the grades with each other, not a long pause with a short one."),
      ("after a pause of 5 seconds instead of 1, the share rose from 30 percent to 60 in grade 4 but stayed at 50 percent in grade 8.", "In grade 8 the share rose too, from 20 percent to 50."),
      ("a larger share of students raised a hand in grade 4 than in grade 8, whatever the length of the pause.", "This is accurate, but it is about the difference between the grades, not about waiting.")],
     "To show that waiting helped both ages, the sentence needs a short pause and a long one for each grade."),
    ("easy", "Four Ways to Boil Water",
     "Hana Wieczorek boiled a liter of water in four different ways and measured the time and the electricity or gas "
     "that each one used. She had expected the slowest way to waste the most energy. It did not: ______",
     _table("Time and energy needed to boil one liter of water", ["Method", "Minutes", "Watt-hours"],
            ["Kettle", 4, 110], ["Induction", 5, 125], ["Gas stove", 8, 290], ["Microwave", 11, 190]),
     TABLE,
     "the microwave took 11 minutes, longer than the gas stove did, but used 190 watt-hours to the stove's 290.",
     [("the kettle took only 4 minutes and used 110 watt-hours, less energy than any of the other methods.", "This is accurate, but the kettle was the fastest method, not the slowest."),
      ("the gas stove took 11 minutes, longer than any other method, but used less energy than the microwave.", "The gas stove took 8 minutes and used more energy than the microwave, not less."),
      ("the induction stove took a minute longer than the kettle and used slightly more energy, 125 watt-hours to 110.", "This is accurate, but neither of these methods was the slowest.")],
     "The slowest method was the microwave, at 11 minutes, and the gas stove used more energy than it did."),

    # ------------------------------------------------------------------ medium
    ("medium", "Getting to Work in Varley",
     "Between 2010 and 2020 the city of Varley built ninety miles of protected bike paths, hoping that commuters would "
     "leave their cars at home. One council member had worried that the paths would merely turn bus riders and walkers "
     "into cyclists. Surveys taken in the two years suggest that this did not happen: ______",
     _bars("How commuters in Varley travel to work", "Way of traveling", "Percent", ["Car", "Bus", "Bike", "Walk"], (0, 60, 10),
           **{"2010": [60, 20, 10, 10], "2020": [40, 20, 30, 10]}),
     GRAPH,
     "in 2020, as in 2010, 20 percent of commuters took the bus and 10 percent walked.",
     [("the share of commuters who biked tripled between the two surveys, from 10 percent to 30.", "This is accurate, but it does not show where the new cyclists came from, which is what the council member asked."),
      ("the share who drove fell from 60 percent to 40, and the share who took the bus fell from 20 to 10.", "The share who took the bus was 20 percent in both years."),
      ("in both of the surveys, driving to work was more common than taking the bus, biking, or walking.", "This is accurate, but it does not show whether bus riders and walkers had changed their ways.")],
     "The worry was about bus riders and walkers. Their shares did not change, so the new cyclists were not drawn from them."),
    ("medium", "Tablet or Patch",
     "A tablet releases a painkiller all at once; a patch on the skin releases the same drug little by little. Odile "
     "Nakagawa, who studies nursing, compared the two in patients recovering from minor surgery. The tablet brought "
     "relief sooner. For patients who hope to sleep through the night, however, she recommends the patch, because "
     "______",
     _lines("Average pain rating after treatment (0 = none)", "Hours after treatment", "Pain rating", (0, 8, 2), (0, 10, 2),
            Tablet=[8, 4, 2, 6, 8], Patch=[8, 6, 4, 4, 4]),
     GRAPH,
     "eight hours after treatment, pain stood at 4 with the patch but had returned to 8 with the tablet.",
     [("four hours after treatment, pain stood at 2 with the tablet, lower than it ever stood with the patch.", "This is accurate, but it is a reason to choose the tablet."),
      ("pain was lower with the patch than with the tablet at every point from the second hour to the eighth.", "At two hours and at four, pain was lower with the tablet."),
      ("two hours after treatment, pain had fallen from 8 to 4 with the tablet and from 8 to 6 with the patch.", "This is accurate, but it shows the tablet working sooner, which the text has already granted.")],
     "Sleep lasts for hours, so what matters is the end of the period: by then the tablet had worn off and the patch had not."),
    ("medium", "Unlearning Salt",
     "Is a liking for salty food something people are born with, or is it a habit? For twelve weeks, nutrition "
     "scientist Leopold Anand kept one group of volunteers on a diet low in salt while a second group ate as usual. "
     "Every four weeks each volunteer salted a bowl of plain soup to taste. Anand concludes that a taste for salt is "
     "largely a habit, and one that can be changed.",
     _lines("Salt that volunteers added to their soup", "Week of the study", "Grams per liter", (0, 12, 4), (0, 12, 2),
            Low_salt_diet=[10, 8, 6, 6], Usual_diet=[10, 10, 10, 10]),
     G_SUPPORT.format(whose="Anand's conclusion"),
     "By week 12, the volunteers on the low-salt diet added 6 grams of salt per liter, and the others still added 10.",
     [("At the start of the study, the volunteers in the two groups added the same amount of salt to their soup, 10 grams per liter.", "This is accurate and shows that the groups began alike, but not that anyone's taste changed."),
      ("Between week 8 and week 12, the amount of salt that volunteers added did not change in either group.", "This is accurate, but a period without change does not show that a taste can be changed."),
      ("By week 12, the volunteers on the low-salt diet added 6 grams of salt per liter, and the others had come down to 8.", "The line for the usual diet stays at 10 grams for the whole study.")],
     "People who ate less salt came to want less, while those whose diet stayed the same did not. That is how a habit behaves."),
    ("medium", "Guess Your Grade",
     "Before an exam, psychologist Yusra Fennimore asked each student in a large class to predict a score. The weakest "
     "students proved to be the worst judges, expecting far more than they earned. The strongest students also "
     "misjudged themselves, Fennimore notes, but in the opposite direction: ______",
     _table("Average predicted and earned scores, by quarter of the class", ["Quarter", "Predicted", "Earned"],
            ["Lowest", 71, 48], ["Second", 74, 63], ["Third", 77, 76], ["Highest", 82, 89]),
     TABLE,
     "the highest quarter predicted an average score of 82 and earned an average of 89.",
     [("the lowest quarter predicted an average score of 71 and earned an average of only 48.", "This is accurate, but it repeats the point about the weakest students."),
      ("the highest quarter predicted an average score of 77 and earned an average of 76.", "Those are the third quarter's figures; the highest quarter's are 82 and 89."),
      ("the highest quarter both predicted and earned higher average scores than any other quarter did.", "This is accurate, but it does not compare what those students predicted with what they earned.")],
     "The opposite of expecting too much is expecting too little: the top students predicted 82 and earned 89."),
    ("medium", "By Rail or by Road",
     "A truck can carry freight from door to door. A railroad must gather the cars, make up a train, and unload it at "
     "the other end, and it has to do all of this whether the train goes fifty miles or two thousand. Logistics "
     "analyst Radomir Eze argues that shipping by rail therefore makes sense only for long trips.",
     _bars("Cost of shipping one ton of freight", "Distance (miles)", "Dollars", ["100", "400", "1,000"], (0, 140, 20),
           Truck=[20, 60, 140], Train=[40, 60, 80]),
     G_SUPPORT.format(whose="Eze's argument"),
     "Over 100 miles, a train costs $40 a ton and a truck $20; over 1,000 miles, a train costs $80 and a truck $140.",
     [("Shipping a ton by truck costs $20 over 100 miles, $60 over 400 miles, and as much as $140 over 1,000 miles.", "This is accurate, but it leaves out the cost by rail."),
      ("Over a distance of 400 miles, it costs the same to ship a ton of freight by train as it does by truck, $60.", "This is accurate, but at one middle distance neither way has the advantage, so it does not show that long trips favor rail."),
      ("Shipping a ton by train costs less than shipping it by truck over each of the three distances shown.", "Over 100 miles the train costs more, and over 400 miles the costs are equal.")],
     "The argument has two sides: rail loses on short trips and wins on long ones. Only this choice shows both."),
    ("medium", "Drops and Sprays",
     "Drip lines carry water straight to the roots of a plant, while sprinklers lose some of it to the air. Drip lines "
     "are also expensive. Agronomist Salome Whitford tells tomato growers who have plenty of water that they have "
     "nothing to gain by buying them.",
     _lines("Tomatoes harvested with two ways of watering", "Water applied (inches)", "Tons per acre", (10, 30, 5), (0, 50, 10),
            Sprinkler=[10, 20, 30, 40, 50], Drip=[30, 40, 50, 50, 50]),
     G_SUPPORT.format(whose="Whitford's advice"),
     "With 30 inches of water, both methods produced 50 tons per acre.",
     [("With 10 inches of water, drip lines produced 30 tons per acre and sprinklers only 10.", "This is accurate, but it shows what drip lines offer where water is scarce."),
      ("With 20 inches of water, both methods produced 50 tons per acre.", "With 20 inches, sprinklers produced only 30 tons per acre."),
      ("Drip lines produced as much with 20 inches of water as with 30.", "This is accurate, but it leaves out the sprinklers, so it does not show whether the growers would gain.")],
     "Growers with plenty of water are at the right-hand end of the graph, where the two lines meet at 50 tons."),
    ("medium", "Calling Over Engines",
     "The engines of large ships rumble at low pitches, the same pitches that many whales use to call to one another. "
     "Listening through underwater microphones, acoustician Leilani Prakash counted the calls of one group of whales "
     "as ships came and went. The whales, she proposes, do not fall silent when a ship is near; they raise the pitch "
     "of their calls.",
     _bars("Whale calls recorded per hour", "Nearest ship", "Calls per hour", ["None", "Far off", "Near"], (0, 40, 10),
           Low_calls=[40, 20, 10], High_calls=[10, 20, 30]),
     G_SUPPORT.format(whose="Prakash's proposal"),
     "With a ship near, the whales made 10 low calls an hour instead of 40, but 30 high calls instead of 10.",
     [("With a ship near, the whales made 10 low calls an hour, down from 20 with a ship far off and 40 with none.", "This is accurate, but fewer low calls would also be heard if the whales were falling silent."),
      ("With no ship in the area, the whales made 40 low calls an hour and only 10 high ones.", "This is accurate, but it does not show what the whales do when a ship comes."),
      ("With a ship far off, the whales already made more high calls each hour than low ones.", "With a ship far off, low calls and high calls were equally common, at 20 an hour.")],
     "The proposal is that calls shift from low to high. Only this choice shows the low calls falling and the high ones rising together."),
    ("medium", "The Refundable Deposit",
     "A college offered one online course in three versions. The first was free. The others required a deposit, which was "
     "returned to anyone who finished. A dean was impressed that most of the students who paid the $50 deposit finished. "
     "Economist Zubin Ferreira was not. As a way of teaching more people, he observed, the $50 deposit did no better than "
     "charging nothing: ______",
     _table("Students in three versions of one course", ["Deposit", "Enrolled", "Finished"],
            ["None", "5,000", "300"], ["$10", "1,200", "480"], ["$50", "400", "300"]),
     TABLE,
     "300 students finished the version with a $50 deposit, and 300 finished the free one.",
     [("of the 400 students who enrolled in the version with a $50 deposit, 300 finished it.", "This is accurate, but it is the fact that impressed the dean."),
      ("480 students finished the version with a $10 deposit, more than finished either of the other two versions.", "This is accurate, but it is about the $10 deposit, not the $50 one."),
      ("400 students finished the version with a $50 deposit, far fewer than the 5,000 who finished the free one.", "The figures 400 and 5,000 are the numbers who enrolled, not the numbers who finished.")],
     "Ferreira counts the people who learned the material: 300 finished with the $50 deposit and 300 without any."),
    ("medium", "Slow Is Not Weak",
     "Concrete is made with cement, and making cement releases a great deal of carbon dioxide. Replacing some of the "
     "cement with ash from power plants would reduce the total. Many builders avoid ash, having seen how soft the "
     "concrete is after a few days. Engineer Tamar Halloway says that they have mistaken a slow material for a weak "
     "one: ______",
     _bars("Strength of two kinds of concrete as they age", "Age", "Megapascals", ["3 days", "7 days", "28 days", "90 days"], (0, 50, 10),
           Plain=[20, 30, 40, 40], With_ash=[10, 20, 40, 50]),
     GRAPH,
     "at 90 days, the concrete with ash had a strength of 50 megapascals and the plain concrete one of 40.",
     [("at 3 days, the concrete with ash had a strength of 10 megapascals, only half that of the plain concrete.", "This is accurate, but it is what the builders have seen, not an answer to them."),
      ("at 28 days, the concrete with ash had a strength of 50 megapascals and the plain concrete one of 40.", "At 28 days both kinds stood at 40; the concrete with ash reached 50 at 90 days."),
      ("the plain concrete had the same strength at 90 days as it had at 28 days, about 40 megapascals.", "This is accurate, but it says nothing about the concrete with ash.")],
     "If ash concrete is slow and not weak, it should catch up in time. By 90 days it was the stronger of the two."),
    ("medium", "Ten Minutes on Foot",
     "A real-estate company ranks neighborhoods by the share of homes that lie within a ten-minute walk of a park. "
     "Planner Cosima Adjei warns against judging a neighborhood by its greenery. Eastgate comes first on the company's "
     "list, yet groceries are much harder to reach on foot there than in the other two areas: ______",
     _table("Percent of homes within a ten-minute walk of each", ["Area", "Park", "Grocery", "Bus"],
            ["Eastgate", 92, 35, 88], ["Old Town", 61, 97, 93], ["Hillcrest", 85, 78, 40]),
     TABLE,
     "only 35 percent of homes in Eastgate are near a grocery, compared with 78 percent in Hillcrest and 97 percent in Old Town.",
     [("92 percent of homes in Eastgate are near a park, compared with 85 percent in Hillcrest and 61 percent in Old Town.", "This is accurate, but it is the reason Eastgate comes first on the list."),
      ("only 40 percent of homes in Eastgate are near a grocery, compared with 93 percent in Old Town and 88 percent in Hillcrest.", "These figures come from the column for buses, and two of them are matched with the wrong areas."),
      ("a smaller share of homes in Hillcrest are near a bus stop than in either Eastgate or Old Town.", "This is accurate, but it is about buses, and about Hillcrest's shortcoming instead of Eastgate's.")],
     "The sentence contrasts Eastgate's parks with its groceries, so it needs the grocery column for all three areas."),
    ("medium", "At the Foot of the Bed",
     "In Wards A and B of a hospital, bottles of hand gel were moved from the hallway to the foot of every bed. In "
     "Ward C they stayed in the hallway. Nurse manager Ignatius Rowe argues that moving the bottles reduced "
     "infections.",
     _bars("Infections per 1,000 patients, before and after the move", "Ward", "Infections", ["Ward A", "Ward B", "Ward C"], (0, 14, 2),
           Before=[12, 10, 12], After=[4, 6, 12]),
     G_SUPPORT.format(whose="Rowe's argument"),
     "Infections fell from 12 to 4 in Ward A and from 10 to 6 in Ward B but remained at 12 in Ward C.",
     [("Infections fell in all three wards after the bottles were moved, though they fell the least in Ward C.", "Infections in Ward C did not fall; the figure is 12 both times."),
      ("Before the bottles were moved, infections were as common in Ward C as in Ward A and a little less common in Ward B.", "This is accurate, but it describes the wards before anything was changed."),
      ("After the bottles were moved, infections were somewhat more common in Ward B, at 6, than in Ward A, at 4.", "This is accurate, but both of these wards had the bottles moved, so it does not show what the move did.")],
     "Infections dropped in both wards where the gel was moved and not at all in the ward where it was not."),
    ("medium", "Four Short Evenings",
     "Two groups of students learned a list of Spanish words. One group spent a single long evening on it; the other "
     "spread the same number of hours over four evenings. The first group did better when tested the next day, and "
     "most of its members said that they would study in the same way again. Psychologist Rhiannon Adebowale advises "
     "them not to. The advantage, she points out, does not last: ______",
     _lines("Spanish words remembered by two groups", "Weeks after studying", "Words", (0, 8, 2), (0, 60, 10),
            One_evening=[60, 40, 30, 20, 10], Four_evenings=[50, 50, 40, 40, 40]),
     GRAPH,
     "after eight weeks, the students who had studied for one evening knew 10 words, and the others knew 40.",
     [("soon after studying, the students who had studied for one evening knew 60 words, and the others knew 50.", "This is accurate, but it is the early advantage itself, not evidence that it passes."),
      ("after two weeks, the students who had studied for one evening still knew more of the words than the others did.", "By the second week they knew fewer: 40 words against 50."),
      ("the students who had studied for four evenings knew no fewer words after eight weeks than after four.", "This is accurate, but without the other group it does not show what became of the advantage.")],
     "An advantage that does not last must turn into a tie or a deficit. After eight weeks the one-evening group was 30 words behind."),
    ("medium", "Farms by Size",
     "Every five years the U.S. Department of Agriculture counts the nation's farms. Between the counts of 2017 and "
     "2022 the number of farms fell by more than a hundred thousand. The decline was not shared by farms of every "
     "size, however: ______",
     _table("U.S. farms, in thousands, by size in acres. Source: USDA, 2022 Census of Agriculture", ["Acres", "2017", "2022"],
            ["1–49", 856, 802], ["50–179", 565, 531], ["180–499", 315, 288], ["500–999", 133, 120], ["1,000–4,999", 147, 133],
            ["5,000+", 26, 27]),
     TABLE,
     "the number of farms with 5,000 acres or more rose slightly, from 26,000 to 27,000.",
     [("the number of farms with fewer than 50 acres fell from 856,000 to 802,000.", "This is accurate, but these farms shared in the decline."),
      ("the number of farms with 1,000 to 4,999 acres rose, from 133,000 to 147,000.", "The columns are reversed here: the number fell from 147,000 to 133,000."),
      ("there were more farms with fewer than 50 acres than farms of any other size, both in 2017 and in 2022.", "This is accurate, but it does not show a group that escaped the decline.")],
     "The sentence needs a size of farm that did not decline, and only the largest grew in number."),
    ("medium", "Shade for the Herd",
     "Cows eat less in hot weather, and so they give less milk. Cloth sails stretched over a pasture keep the sun off, "
     "but they cost a good deal. Whether they are worth the money, says Yevgenia Rourke, who studies livestock, "
     "depends on where the farm is. On a farm where summer days seldom pass 70 degrees, the sails would never earn "
     "back their price: ______",
     _lines("Milk from cows in two pastures, by the day's highest temperature", "Temperature (°F)", "Pounds per cow", (60, 100, 10), (40, 80, 5),
            Open=[70, 70, 65, 60, 50], Shaded=[70, 70, 70, 65, 60]),
     GRAPH,
     "on days of 60 and of 70 degrees, cows gave the same 70 pounds of milk whether or not they had shade.",
     [("on days of 100 degrees, cows with shade gave 60 pounds of milk and cows without it only 50.", "This is accurate, but such days would hardly ever come on the farm described."),
      ("on days of 80 degrees, cows with shade gave 70 pounds of milk, as much as on days of 60.", "This is accurate, but it leaves out the open pasture, so it does not show what shade adds."),
      ("on days of 70 and of 80 degrees, cows gave 70 pounds of milk whether or not they had shade.", "At 80 degrees, cows without shade gave only 65 pounds.")],
     "Where days stay at 70 degrees or below, the readings that matter are at the left of the graph, and there shade adds nothing."),
    ("medium", "Gone or Gone North",
     "The shrimp boats of Southport have been coming home with less every year, and their crews believe that the "
     "shrimp along the coast are dying out. Biologist Anneke Siddiqui, who has compared the harbor's records with "
     "those of Northport, two hundred miles up the coast, thinks that the crews are mistaken.",
     _lines("Shrimp landed at two ports", "Year", "Tons", (2000, 2020, 5), (0, 50, 10),
            Southport=[50, 40, 30, 20, 10], Northport=[10, 10, 20, 40, 50]),
     G_WEAKEN.format(whose="the crews' belief"),
     "As the catch at Southport fell from 50 tons to 10, the catch at Northport rose from 10 tons to 50.",
     [("The catch at Southport fell by 10 tons in every period of five years, from 50 tons in 2000 to 10 in 2020.", "This is accurate, but it is the very decline that led the crews to their belief."),
      ("The catch at Northport overtook the catch at Southport in 2010 and stayed ahead of it for the next ten years.", "In 2010 Southport still landed more, 30 tons to 20; Northport was ahead by 2015."),
      ("The catch at Northport was the same in 2005 as it had been in 2000, only 10 tons in each of those years.", "This is accurate, but a small, steady catch in the early years does not count against the belief.")],
     "If the shrimp were dying out along the whole coast, the northern catch should have fallen too. It rose by as much as the southern one fell."),
    ("medium", "Examples First",
     "Should students learn algebra by studying problems that someone else has solved or by solving problems for "
     "themselves? Kwabena Lindholm, who studies education, tried both methods with beginners and with advanced "
     "students, then gave everyone the same test. Neither method, he reports, is best for all students: ______",
     _bars("Average test score after learning by each method", "Students", "Percent correct", ["Beginners", "Advanced"], (0, 80, 10),
           Studying=[70, 60], Solving=[40, 80]),
     GRAPH,
     "beginners scored higher after studying solved problems, 70 percent to 40, but advanced students did better after solving their own, 80 percent to 60.",
     [("beginners who had studied solved problems scored 70 percent, which was higher than the 60 percent scored by advanced students who had done the same.", "This is accurate, but it compares two groups that used one method, so it cannot show which method suits whom."),
      ("advanced students scored 80 percent after solving problems for themselves, the highest average score that either group earned by either of the two methods.", "This is accurate, but alone it might suggest that solving problems is best for everyone."),
      ("beginners and advanced students alike scored higher after studying problems that someone else had solved.", "Advanced students scored lower that way, 60 percent against 80.")],
     "The claim that neither method is best for all students needs one group that did better with each."),
    ("medium", "Plugged In, Doing Nothing",
     "Many devices go on drawing a little power when nobody is using them. Because they sit idle for most of the day, "
     "the little can add up. For some devices, engineer Bettina Szabo tells homeowners, a year of doing nothing costs "
     "more than a year of use: ______",
     _bars("Electricity used by four devices in a year", "Device", "Kilowatt-hours", ["TV", "Game box", "Printer", "Speaker"],
           (0, 120, 20), In_use=[120, 80, 20, 40], Idle=[20, 60, 40, 40]),
     GRAPH,
     "the printer consumed 40 kilowatt-hours while idle and only 20 while in use.",
     [("the TV consumed 120 kilowatt-hours while in use and only 20 while idle.", "This is accurate, but it is an example of the opposite: use costs more than idling."),
      ("the speaker consumed 40 kilowatt-hours while idle and only 20 while in use.", "The speaker consumed 40 kilowatt-hours in each state."),
      ("the game box consumed 60 kilowatt-hours while idle, more than any of the other three devices did.", "This is accurate, but the game box consumed still more in use, 80 kilowatt-hours.")],
     "The example must be a device whose idle bar is taller than its other bar, and the printer is the only one."),
    ("medium", "Two Coats of Blue",
     "The owner of a wooden house must choose between two paints. Oil paint costs less by the gallon. The owner means "
     "to repaint as soon as less than half of the wood is still covered, and a painter advises that latex paint will "
     "put that day off longer. A test on boards left outdoors bears the painter out: ______",
     _lines("Share of each board still covered by paint", "Years outdoors", "Percent covered", (0, 8, 2), (0, 100, 20),
            Oil=[100, 80, 60, 40, 20], Latex=[100, 100, 80, 80, 60]),
     GRAPH,
     "after 6 years, oil paint covered only 40 percent of its board, while latex paint covered 80 percent of its own.",
     [("after 4 years, oil paint covered only 40 percent of its board and latex paint covered 80 percent.", "After 4 years oil paint still covered 60 percent; it reached 40 percent in the sixth year."),
      ("after 2 years, latex paint covered the whole of its board, while oil paint covered 80 percent of its own.", "This is accurate, but both boards were still more than half covered, so neither would need new paint."),
      ("oil paint lost its hold at an even rate, giving up 20 percent of the surface of its board every two years.", "This is accurate, but it does not compare oil paint with latex paint.")],
     "The owner's rule is half covered. By the sixth year oil paint had fallen below half and latex paint had not."),
    ("medium", "What the Water Takes",
     "Vegetables lose some of their vitamin C when they are cooked. Vitamin C dissolves in water, and food chemist "
     "Esperanza Dahl argues that most of the loss happens because the vitamin passes into the cooking water, not "
     "because heat destroys it. Steaming and microwaving also heat vegetables, but without covering them in water.",
     _bars("Vitamin C left after cooking", "Method", "Percent left", ["Boiled", "Steamed", "Microwaved"], (0, 100, 20),
           Broccoli=[40, 80, 80], Potatoes=[60, 80, 100]),
     G_SUPPORT.format(whose="Dahl's argument"),
     "Broccoli kept only 40 percent of its vitamin C when it was boiled but 80 percent when it was steamed or microwaved.",
     [("Potatoes kept 60 percent of their vitamin C when they were boiled, while boiled broccoli kept only 40 percent.", "This is accurate, but both were boiled, so it cannot separate the effect of water from the effect of heat."),
      ("Broccoli lost some of its vitamin C however it was cooked, even when it was not covered in water.", "This is accurate, but it points to a loss that water does not explain."),
      ("Potatoes kept more of their vitamin C when they were boiled than when they were steamed.", "Potatoes kept 60 percent when boiled and 80 percent when steamed.")],
     "All three methods heat the food and only boiling covers it in water. The large loss appears only with boiling."),
    ("medium", "Bikes at Noon",
     "The company that rents out bicycles in Ellery Falls used to think of its customers as one crowd. Its records for "
     "weekdays suggest two. Members seem to ride to work and back; visitors, who buy a pass for the day, seem to ride "
     "for pleasure once the day has warmed up: ______",
     _lines("Trips begun per hour on weekdays", "Hour (24-hour clock)", "Trips", (8, 18, 2), (0, 60, 10),
            Members=[60, 20, 20, 20, 40, 60], Visitors=[10, 20, 40, 50, 30, 20]),
     GRAPH,
     "members' trips peaked at 8 a.m. and 6 p.m., at 60 an hour, while visitors' trips peaked at 2 p.m., at 50.",
     [("at 10 a.m., members and visitors began the same number of trips, 20 an hour each.", "This is accurate, but an hour at which the groups match does not show that they differ."),
      ("members' trips and visitors' trips both peaked at 2 p.m., though visitors began more of them.", "Members began only 20 trips an hour at 2 p.m.; their peaks came at 8 a.m. and 6 p.m."),
      ("visitors began 40 trips an hour at noon, four times as many as they had begun at 8 a.m.", "This is accurate, but it leaves out the members, so it does not show two kinds of customer.")],
     "Peaks at the start and end of the workday suggest commuting, and a peak in the afternoon suggests pleasure. The sentence needs both."),

    # ------------------------------------------------------------------ hard
    ("hard", "Two Hospitals",
     "A newspaper ranked Valley Hospital above City Hospital because a larger share of Valley's patients survived. "
     "Statistician Noemi Vasquez-Thorne objects that the ranking rewards Valley for the patients it does not see: "
     "ambulances take most severe cases to City. When patients who are equally ill are compared, she maintains, City "
     "is the better hospital.",
     _table("Percent of patients who survived", ["Patients", "City", "Valley"],
            ["Mild cases", 98, 96], ["Severe cases", 80, 70], ["All patients", 84, 93]),
     T_SUPPORT.format(whose="Vasquez-Thorne's position"),
     "City's survival rate was higher than Valley's for mild cases, 98 percent to 96, and for severe ones, 80 percent to 70.",
     [("When all patients are counted together, 93 percent survived at Valley, compared with only 84 percent at City.", "This is accurate, but it is the comparison behind the newspaper's ranking, which she rejects."),
      ("Severe cases made up 80 percent of the patients at City but only 70 percent of the patients at Valley.", "The table gives the percent of severe cases that survived, not the share of patients who were severe cases."),
      ("At each hospital, patients with mild cases were a good deal more likely to survive than patients with severe ones.", "This is accurate, but it compares kinds of patient, not the two hospitals.")],
     "She asks for equally ill patients to be compared. In each of the two groups, City's survival rate is the higher one."),
    ("hard", "Quite Certain",
     "Suppose that a jury is inclined to believe a witness who is certain. Psychologist Aurelio Banda would not think "
     "it foolish, for in his experiments certainty was a good guide to accuracy when witnesses were questioned at "
     "once. His complaint is that juries hear witnesses months later, by which time certainty has ceased to separate "
     "the reliable from the unreliable: ______",
     _bars("How often witnesses identified the right person", "How certain the witness was", "Percent right", ["Certain", "Fairly certain", "Unsure"],
           (0, 100, 10), At_once=[90, 70, 50], Months_later=[60, 60, 50]),
     GRAPH,
     "months later, certain witnesses were right 60 percent of the time, little more often than unsure ones, at 50 percent.",
     [("certain witnesses were right 90 percent of the time when they were questioned at once but only 60 percent of the time months later.", "This is accurate, but it follows the certain witnesses alone; it does not show whether they can still be told from the rest."),
      ("when they were questioned at once, certain witnesses were right 90 percent of the time and unsure ones only 50 percent.", "This is accurate, but it shows certainty working as a guide, which Banda grants for early questioning."),
      ("months later, unsure witnesses were right more often than those who were certain, 60 percent of the time to 50.", "The figures are attached to the wrong groups: certain witnesses were right 60 percent of the time and unsure ones 50.")],
     "Certainty separates witnesses only if the certain ones are right more often than the unsure ones. Months later the two are nearly equal."),
    ("hard", "The Wider Road",
     "Route 60 was widened in 2011. The following year the highway department announced that the project had cured the "
     "road's congestion and recommended that the neighboring county widen its own highway. A planner, Mirela "
     "Osterhaus, thinks that the department declared victory too early.",
     _lines("Minutes needed to cross the county at rush hour", "Year", "Minutes", (2010, 2018, 2), (0, 50, 10),
            Route_60=[40, 20, 30, 40, 40], Back_road=[30, 10, 20, 30, 30]),
     G_WEAKEN.format(whose="the department's announcement"),
     "By 2016, crossing the county on Route 60 took 40 minutes, as long as it had taken in 2010.",
     [("In 2012, crossing the county on Route 60 took 20 minutes, half as long as it had taken in 2010.", "This is accurate, but it is the improvement on which the announcement was based."),
      ("In 2018, crossing the county took longer on Route 60 than it did on the back road, as it had in every earlier year shown.", "This is accurate, but a lasting difference between the roads does not show whether the widening worked."),
      ("By 2018, crossing the county on Route 60 took 50 minutes, longer than it had taken before the road was widened.", "In 2018 the trip took 40 minutes, the same as in 2010; it was never longer than that.")],
     "A cure should last. Four years after the announcement the trip was as slow as it had been before the work began."),
    ("hard", "Corn with Beans",
     "Corn and beans grown in the same rows compete for light and water, and each yields less than it would if it had "
     "the field to itself. A skeptic concludes that mixing the two is a waste of land. Agronomist Fiorella Mbatha "
     "finds the comparison unfair. A farmer who wants both crops does not choose between corn and a mixture, she says, "
     "but between a mixture and a field divided in half.",
     _table("Tons harvested from one acre planted in four ways", ["Planting", "Corn", "Beans"],
            ["All corn", "6.0", "0"], ["All beans", "0", "2.0"], ["Divided", "3.0", "1.0"], ["Mixed", "4.2", "1.3"]),
     T_WEAKEN.format(whose="the skeptic's conclusion"),
     "The mixed acre yielded 4.2 tons of corn and 1.3 of beans; the divided acre yielded 3.0 and 1.0.",
     [("The mixed acre yielded 4.2 tons of corn, well short of the 6.0 tons that came from the acre planted only in corn.", "This is accurate, but it is the comparison on which the skeptic relies."),
      ("The mixed acre yielded as much corn as the acre planted only in corn, and 1.3 tons of beans besides.", "The acre of corn alone yielded 6.0 tons, and the mixed acre 4.2."),
      ("The divided acre yielded half as much corn as the acre planted only in corn, and half as many beans as the acre of beans.", "This is accurate, but it leaves out the mixed acre, whose value is what the two people dispute.")],
     "Against the choice that a farmer really has, the mixture wins on both crops, so it saves land and does not waste it."),
    ("hard", "The Edge of the Reserve",
     "When a marine reserve was proposed at Corliss, skeptics argued that it would not reduce fishing but only move "
     "it. Boats shut out of one place would crowd into the next, so that whatever fish were gained inside the line "
     "would be lost just beyond it. When biologist Ruairi Banerjee compared counts made in 2005, before the reserve "
     "was closed to fishing, with counts made in 2020, he found no such loss: ______",
     _table("Fish counted per dive. Only the reserve is closed to fishing", ["Waters", "2005", "2020"],
            ["Reserve", 40, 90], ["Next to it", 38, 62], ["Far away", 41, 39]),
     TABLE,
     "in the waters next to the reserve, the count rose from 38 fish per dive to 62.",
     [("in the reserve itself, the count rose from 40 fish per dive to 90, more than doubling.", "This is accurate, but the skeptics granted a gain inside the line."),
      ("in waters far away from the reserve, the count was nearly the same in 2020 as it had been in 2005, 39 fish per dive to 41.", "This is accurate, but the skeptics predicted a loss just beyond the line, not far away."),
      ("in the waters next to the reserve, the count was the same in 2020 as it had been in 2005, at 38 fish per dive.", "The count next to the reserve did not stay at 38; it rose to 62.")],
     "The predicted loss should appear just outside the reserve. The count there went up."),
    ("hard", "While School Is Out",
     "By the third grade, children from wealthier families in the Brookmere district read better than children from "
     "poorer ones, and it is natural to suppose that the schools have served them better. Sociologist Delroy "
     "Winterbourne tested the same children every fall and every spring. He contends that the schools are not where "
     "the gap opens.",
     _bars("Points gained on a reading test, by period", "Period", "Points gained", ["Grade 1", "First summer", "Grade 2", "Second summer"],
           (0, 50, 10), Poorer=[50, 0, 40, 0], Wealthier=[50, 10, 40, 20]),
     G_SUPPORT.format(whose="Winterbourne's contention"),
     "The two groups gained equally in each grade, 50 points and then 40, but only the wealthier children gained over the summers.",
     [("The wealthier children gained 50 points in grade 1 and 40 in grade 2, far more than the 10 and 20 they gained over the summers.", "This is accurate, but without the poorer children it does not show where a gap opens."),
      ("The poorer children lost points over both of the summers, while the wealthier children gained 10 points and then 20.", "The graph shows the poorer children gaining nothing over the summers; it does not show them losing points."),
      ("The poorer children gained fewer points in grade 2, when they gained 40, than in grade 1, when they gained 50.", "This is accurate, but the wealthier children's gains fell in the same way, so it does not explain the gap.")],
     "Equal gains during school and unequal gains during vacation place the opening of the gap outside the classroom."),
    ("hard", "Better Than Average",
     "A power company began to print on each bill how the customer's use compared with the average in the "
     "neighborhood. It hoped that nobody would wish to look wasteful, and heavy users did cut back. But a comparison "
     "with the average, as psychologist Lavinia Tremaine points out, tells a thrifty household that it could use more "
     "and still be normal. The company's figures suggest that thrifty households drew that lesson: ______",
     _lines("Electricity used per day by two groups of customers", "Months since the first new bill", "Kilowatt-hours", (0, 8, 2), (0, 50, 10),
            Heavy_users=[50, 40, 40, 40, 40], Light_users=[10, 10, 20, 20, 20]),
     GRAPH,
     "light users, who had been using 10 kilowatt-hours a day, were using 20 by the fourth month.",
     [("heavy users, who had been using 50 kilowatt-hours a day, were using only 40 by the second month.", "This is accurate, but it shows the effect that the company wanted, not the one Tremaine points out."),
      ("light users, who had been using 10 kilowatt-hours a day, were using 40 by the eighth month.", "At eight months light users stood at 20; the 40 belongs to heavy users."),
      ("light users were still using only half as much electricity as heavy users by the eighth month, 20 kilowatt-hours a day to 40.", "This is accurate, but it does not show that the light users' own use had risen.")],
     "The lesson was that a thrifty household could use more. Light users did: their use doubled, from 10 to 20."),
    ("hard", "A Bridge on Their Backs",
     "The parts of a footbridge for a mountain trail will have to be carried up by hand, so the total weight is as "
     "serious a concern as strength. A volunteer proposes steel rods, since they hold the most. Engineer Akosua "
     "Fairweather grants the point and recommends aluminum rods all the same: a bridge can be built with more rods, "
     "and ______",
     _table("Rods of one size: weight, and load held, in pounds", ["Rod", "Weight", "Load"],
            ["Steel", 30, 900], ["Aluminum", 10, 500], ["Oak", 4, 100]),
     TABLE,
     "an aluminum rod holds more than half as much as a steel rod, 500 pounds to 900, at a third of its weight.",
     [("a steel rod holds 900 pounds, nearly twice what an aluminum rod holds and nine times what an oak rod holds.", "This is accurate, but it is the volunteer's reason for choosing steel."),
      ("an aluminum rod holds just as much as a steel rod does, 900 pounds in each case, at a third of its weight.", "The 900 pounds is the load of a steel rod; an aluminum rod holds 500."),
      ("an oak rod weighs only 4 pounds, less than half of what an aluminum rod weighs and far less than a steel rod does.", "This is accurate, but if low weight alone decided the matter, it would favor oak and not aluminum.")],
     "What counts is load for weight. Three aluminum rods weigh as much as one steel rod and would hold 1,500 pounds to its 900."),
    ("hard", "The Emptiest Bus",
     "To close a gap in its budget, a city means to drop whichever of three bus routes has the fewest riders. Jerome "
     "Takahashi-Bell, who speaks for a riders' association, objects to the rule and not merely to the result. Counting "
     "heads, he says, treats a passenger who left a car at home and a passenger who has no car as if they stood to "
     "lose the same thing.",
     _table("Riders per day on three routes, and the percent of them with no car", ["Route", "Riders", "No car (%)"],
            ["3", "2,400", "18"], ["8", "650", "81"], ["12", "1,100", "35"]),
     T_SUPPORT.format(whose="Takahashi-Bell's objection"),
     "Route 8 has the fewest riders of the three routes, 650 a day, but 81 percent of those riders have no car.",
     [("Route 3 has the most riders of the three routes, 2,400 a day, and is therefore in no danger of being dropped.", "This is accurate, but it applies the city's rule and does not question it."),
      ("Route 8 carries 650 riders a day who have no car, and it runs with 81 percent of its seats filled.", "The 650 is the number of all riders, and the 81 percent is the share of them without a car."),
      ("Route 12 has fewer than half as many riders as Route 3 but carries several hundred more of them each day than Route 8.", "This is accurate, but it only counts heads, which is the practice he objects to.")],
     "The rule would drop the very route whose riders are least able to do without it, which is what counting heads hides."),
    ("hard", "Somewhere Sunnier",
     "People who are about to move to a sunnier city expect to be happier there, and those who study them have found "
     "that at first they are. Psychologist Oluwaseun Hartigan does not dispute the finding, only the conclusion "
     "usually drawn from it. The sunshine stays, he says, but the happiness it brings does not.",
     _lines("Average rating of life (0 to 10) by people who moved and people who stayed", "Months after the move", "Rating", (0, 24, 6), (0, 10, 2),
            Moved=[10, 8, 8, 8, 6], Stayed=[6, 6, 6, 6, 6]),
     G_SUPPORT.format(whose="Hartigan's view"),
     "Two years after moving, people rated their lives at 6, no higher than the people who had stayed.",
     [("Just after moving, people rated their lives at 10, well above the 6 reported by the people who had stayed.", "This is accurate, but it is the finding that Hartigan does not dispute."),
      ("Six months after moving, people rated their lives at 6, no higher than the people who had stayed.", "At six months the people who had moved still gave a rating of 8."),
      ("The people who had stayed rated their lives at 6 when the study began, and they gave the same rating two years later.", "This is accurate, but it does not show what became of the happiness of those who moved.")],
     "If the happiness does not last, those who moved should end up no happier than those who stayed. After two years they were level."),
    ("hard", "The Twelfth Hour",
     "In one group of hospitals, nurses who work long shifts make more mistakes toward the end of them. Some of the "
     "directors blame fatigue and would shorten the shifts; others blame crowded wards and would hire more nurses. "
     "Evander Choi, who studies hospitals, argues that the two causes multiply each other: long hours do much more "
     "harm on a ward that is short of staff.",
     _bars("Mistakes per 1,000 doses of medicine, by hour of the shift", "Hours into the shift", "Mistakes", ["1 to 4", "5 to 8", "9 to 12"],
           (0, 10, 2), Full_staff=[2, 2, 4], Short_staff=[2, 4, 10]),
     G_SUPPORT.format(whose="Choi's argument"),
     "From the first hours of the shift to the last, mistakes rose from 2 to 4 with a full staff but from 2 to 10 with a short one.",
     [("In the last hours of the shift, mistakes on wards with a full staff stood at 4, twice as many as in the first hours.", "This is accurate, but it shows the effect of long hours alone, without comparing short-staffed wards."),
      ("From the first hours of the shift to the last, mistakes rose by the same number on wards with a full staff as on those with a short one.", "Mistakes rose by 2 with a full staff and by 8 with a short one."),
      ("In the first hours of the shift, mistakes were as common on wards with a full staff as on those with a short one, at 2.", "This is accurate, but before anyone is tired it cannot show how long hours and short staff combine.")],
     "Two causes multiply if one has a larger effect when the other is present. Long hours added 2 mistakes on full wards and 8 on short-staffed ones."),
    ("hard", "Sipping Slowly",
     "Volunteers were given apples in three forms, each with the same number of calories, and the ones who ate slices "
     "felt fullest afterward. A simple explanation is that slices take the longest to eat, and that it is the time "
     "spent eating that satisfies. To test it, nutrition scientist Priya Vandermeer had a fourth group sip their juice "
     "slowly through a narrow straw. The simple explanation, she concluded, will not do: ______",
     _table("Minutes taken, and fullness afterward (1 to 10)", ["Food", "Minutes", "Fullness"],
            ["Slices", 9, 8], ["Applesauce", 6, 5], ["Juice", 2, 3], ["Slow juice", 9, 3]),
     TABLE,
     "volunteers who sipped juice for 9 minutes felt no fuller than those who drank it in 2, giving a rating of 3 in each case.",
     [("volunteers who ate slices took 9 minutes and gave a rating of 8, while those who drank juice took 2 minutes and gave a rating of 3.", "This is accurate, but it is just what the simple explanation predicts."),
      ("volunteers who ate applesauce took 6 minutes and gave a rating of 5, both of which fall between the figures for slices and for juice.", "This is accurate, but a middling time with a middling rating fits the simple explanation."),
      ("volunteers who sipped juice slowly gave a rating of 9, higher even than the 8 given by those who ate slices.", "The 9 is the number of minutes that the slow sippers took; their rating was 3.")],
     "If time were what satisfied, juice sipped for as long as slices take to eat should fill people as slices do. It filled them no more than juice drunk quickly."),
    ("hard", "Late to the Table",
     "Young cod feed on tiny animals that multiply after the spring bloom of algae. The timing of the bloom depends on "
     "the water, which is warming; the timing of the hatch, marine biologist Signe Abubakar believes, depends on "
     "something else, perhaps the length of the day. If she is right, the danger to the cod is not warm water as such "
     "but the loss of a meeting that both sides once kept.",
     _lines("Day of the year on which algae bloomed and cod hatched", "Year", "Day of the year", (1980, 2020, 10), (80, 140, 10),
            Bloom=[120, 110, 100, 90, 90], Hatch=[130, 130, 130, 130, 130]),
     G_SUPPORT.format(whose="Abubakar's belief about the hatch"),
     "The bloom moved from day 120 in 1980 to day 90 in 2020, but the hatch came on day 130 in every year shown.",
     [("The bloom came on day 120 in 1980, on day 110 in 1990, on day 100 in 2000, and on day 90 in 2010 and 2020.", "This is accurate, but it says nothing about the hatch, which is what the belief concerns."),
      ("In 1980, the bloom came on day 120 and the hatch on day 130, so that the cod hatched only a short time after the algae had bloomed.", "This is accurate, but one year does not show whether the hatch follows the changing water."),
      ("By 2020, the bloom and the hatch both came on earlier days of the year than they had come on in 1980, by about 30 days each.", "The hatch did not move; it came on day 130 throughout.")],
     "The bloom shifted as the water warmed and the hatch did not shift at all, so the hatch must be timed by something other than the water."),
    ("hard", "Degrees by Decade",
     "In 1970 an American man was far more likely than an American woman to have finished college. By 2020 women were "
     "slightly ahead. Told so briefly, the story sounds like a race in which one runner stopped. The figures tell it "
     "differently. Women did not catch up because men stood still: ______",
     _table("Percent of U.S. adults 25 and older with a bachelor's degree or higher. Source: National Center for Education Statistics",
            ["Year", "Men", "Women"],
            ["1970", "14.1", "8.2"], ["1980", "20.9", "13.6"], ["1990", "24.4", "18.4"], ["2000", "27.8", "23.6"],
            ["2010", "30.3", "29.6"], ["2020", "36.7", "38.3"]),
     TABLE,
     "in every decade shown, the share of men with a degree rose, from 14.1 percent in 1970 to 36.7 percent in 2020.",
     [("in 1970, 14.1 percent of men and only 8.2 percent of women had a degree, but by 2020 women were ahead, 38.3 percent to 36.7.", "This is accurate, but it only repeats that the order was reversed; it does not say whether men stood still."),
      ("in every decade shown, the share of women with a degree rose, from 8.2 percent in 1970 to 38.3 percent in 2020.", "This is accurate, but the sentence before the blank is about men."),
      ("between 2000 and 2010, the share of men with a degree fell from 30.3 percent to 27.8 percent.", "The share rose from 27.8 percent to 30.3; and a fall would not show that men kept moving ahead.")],
     "To deny that men stood still, the sentence must show men's share rising, as it did in each decade."),
    ("hard", "Blaming the Battery",
     "An electric car does not go as far on a charge in winter as in summer. Drivers generally blame the battery, "
     "which performs poorly in the cold. Engineer Casimira Boateng does not deny that it does. She argues, however, "
     "that most of the loss has another cause, the electricity spent on heating the cabin, and that it is therefore "
     "largely within the driver's control.",
     _bars("Miles driven on one charge, by outdoor temperature", "Temperature", "Miles", ["20°F", "45°F", "70°F"], (0, 250, 50),
           Heater_off=[200, 250, 250], Heater_on=[100, 200, 250]),
     G_SUPPORT.format(whose="Boateng's argument"),
     "At 20°F the car went 200 miles with the heater off, only 50 fewer than at 70°F, but 100 miles with the heater on.",
     [("With the heater on, the car went 250 miles at 70°F, 200 miles at 45°F, and no more than 100 miles at 20°F.", "This is accurate, but it does not separate the effect of the heater from the effect of the cold."),
      ("With the heater off, the car went 250 miles at 70°F but only 200 miles at 20°F, through no fault of the heater.", "This is accurate, but it shows the battery's part in the loss, which Boateng already grants."),
      ("At 20°F the car went 200 miles whether the heater was on or off, only 50 miles fewer than it went at 70°F.", "At 20°F with the heater on, the car went 100 miles, not 200.")],
     "Cold alone cost 50 miles, and the heater cost another 100, so the heater accounts for most of the loss."),
    ("hard", "One Word on the Label",
     "The label on a package may say that it can be recycled. It does not say how many times. Materials scientist "
     "Gideon Amara complains that the word, by treating all materials alike, hides a difference between those that "
     "recycling merely delays on the way to the dump and those that it can keep in use indefinitely.",
     _lines("Strength left after repeated recycling", "Times recycled", "Percent of original", (0, 4, 1), (0, 100, 20),
            Paper=[100, 80, 60, 40, 20], Aluminum=[100, 100, 100, 100, 100]),
     G_SUPPORT.format(whose="Amara's complaint"),
     "After being recycled four times, paper had 20 percent of its original strength; aluminum had all of it.",
     [("Each time that it was recycled, paper lost strength equal to 20 percent of what it had had at the start.", "This is accurate, but it describes only one material, and the complaint is about a difference between materials."),
      ("After being recycled once, paper had only 20 percent of its original strength; aluminum had all of it.", "After one round paper still had 80 percent; it fell to 20 percent after four."),
      ("Aluminum had as much strength after being recycled four times as it had had after being recycled once.", "This is accurate, but without a material that weakens it shows no difference for the word to hide.")],
     "The complaint needs one material that wears out and one that does not. Four rounds left paper weak and aluminum unchanged."),
    ("hard", "Close to Home",
     "Most car crashes in one county happen within five miles of the driver's home. A columnist drew the conclusion "
     "that the streets around our own houses are the most dangerous ones we drive. Before accepting it, a reader ought "
     "to ask how much of anyone's driving is done on those streets.",
     _table("Crashes in one year, and crashes per million trips, by distance from home", ["Miles away", "Crashes", "Rate"],
            ["Under 5", "840", "2.1"], ["5 to 20", "310", "3.4"], ["Over 20", "150", "5.0"]),
     T_WEAKEN.format(whose="the columnist's conclusion"),
     "Trips of more than 20 miles from home had the highest rate of crashes, 5.0 per million trips, and trips under 5 miles the lowest, 2.1.",
     [("There were 840 crashes within 5 miles of home, more than the other two distances had between them, and only 150 beyond 20 miles.", "This is accurate, but it is the fact from which the columnist reasoned."),
      ("There were 310 crashes between 5 and 20 miles from home, about twice as many as the 150 that took place more than 20 miles away.", "This is accurate, but it only counts crashes, without asking how many trips were made."),
      ("Trips within 5 miles of home had the highest rate of crashes, 840 per million trips, and trips of more than 20 miles the lowest, 150.", "The 840 and the 150 are numbers of crashes; the rates are 2.1 and 5.0 per million trips.")],
     "Danger is the chance of a crash on a given trip. By that measure the streets near home are the safest, and they have many crashes only because they have many trips."),
    ("hard", "Paid to Play",
     "It seems self-evident that people will do more of a thing if they are paid for it. Psychologist Marisela Quint "
     "believes that this holds for work people would rather not do. Where they enjoy the task for its own sake, she "
     "suggests, a token payment can turn a pleasure into a poorly paid job, and they will do less.",
     _bars("Tasks finished in an hour, by the pay offered", "Pay", "Tasks finished", ["None", "Small", "Large"], (0, 40, 10),
           Fun_tasks=[30, 20, 40], Dull_tasks=[10, 20, 40]),
     G_SUPPORT.format(whose="Quint's suggestion about tasks that people enjoy"),
     "People who were offered small pay finished 20 fun tasks, and people who were offered none finished 30.",
     [("People who were offered large pay finished 40 fun tasks, and people who were offered none finished 30.", "This is accurate, but it shows pay increasing the work, not reducing it."),
      ("People who were offered small pay finished 20 dull tasks, and people who were offered none finished 10.", "This is accurate, but it concerns tasks that people do not enjoy."),
      ("People who were offered small pay finished fewer tasks of either kind than people who were offered none.", "With small pay people finished more dull tasks, 20 against 10.")],
     "The suggestion is that a token payment reduces enjoyable work. Small pay brought the number of fun tasks down from 30 to 20."),
]
