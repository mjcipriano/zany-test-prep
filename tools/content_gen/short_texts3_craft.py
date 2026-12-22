"""A third batch of single-question short texts for the SAT suite: craft and structure.

Seventy-five blanks to fill with the most precise word or phrase (WORDS), twenty-five questions on
purpose, structure, and the function of a sentence (IDEAS, skill "structure"), and ten on excerpts of
published fiction, drama, and verse (LITERATURE). See short_texts.py for the shape of each tuple and
the rules; the right answer comes first and the builder shuffles.

Written for the app; nothing is taken from a real test. Subjects: biology and ecology, music,
architecture and engineering, economics, sport, food, and scenes of daily life. Claims about the real
world were checked, and the pages read are listed in docs/fact-checks/sat-craft.md. Researchers, critics,
shopkeepers, and characters who are not named there are invented. An option here may be a phrase, as on
the test, and not only a single word.

The excerpts were cut by script from Project Gutenberg editions (GITenberg mirrors); only line wrapping
and dashes were normalized. ``SOURCES`` names the file and the year of first publication for each. Do
not retype them by hand.
"""
from __future__ import annotations

from .short_texts import PURPOSE, STRUCTURE
from .short_texts2 import LAST, SECOND

FIRST = "Which choice best describes the function of the first sentence in the text as a whole?"

# title -> (file in the GITenberg mirror, year of first publication)
SOURCES = {
    "The Badger at Supper": ("The-Wind-in-the-Willows_289/289.txt", 1908),
    "Small Pieces of Butter": ("Cranford_394/394-0.txt", 1853),
    "Mary and the Robin": ("The-Secret-Garden_113/113.txt", 1911),
    "The Judge's Nephew": ("A-Lost-Lady_65636/65636-0.txt", 1923),
    "Minnie Foster": ("Plays_10623/10623.txt", 1916),
    "A Kindness Far Off": ("Silas-Marner_550/550.txt", 1861),
    "A Five Shilling Dentist": ("You-Never-Can-Tell_2175/2175.txt", 1898),
    "The Solitude Awaiting Her": ("Bunner-Sisters_311/311.txt", 1916),
    "Hyla Brook": ("Mountain-Interval_29345/29345.txt", 1916),
    "The Debt": ("The-Complete-Poems-of-Paul-Laurence-Dunbar_18338/18338.txt", 1903),
}

# (tier, title, text with a blank, right word or phrase, [(wrong, why it fails)], explanation)
WORDS = [
    # Easy
    ("easy", "The Lyrebird's Repertoire",
     "The superb lyrebird of Australia sings a song that is mostly not its own. An estimated 70 to 80 percent of the "
     "male's calls ______ those of other species, and the copies can fool the originals: one lyrebird's version of a "
     "kookaburra's laugh drew an answer from a kookaburra nearby.",
     "imitate",
     [("interrupt", "The kookaburra answered a copy of its own laugh; nothing shows the lyrebird cutting in on other birds."),
      ("ignore", "Calls that are copies of other birds' calls cannot be said to ignore them."),
      ("frighten", "The kookaburra answered; it was not scared away.")],
     "The next clause calls the lyrebird's sounds 'copies', so its calls imitate those of other species."),
    ("easy", "Hands in the Air",
     "Most instruments must be plucked, struck, bowed, or blown. The theremin, invented by a Russian physicist in 1920, "
     "is played without being touched. The player moves one hand near an antenna to change the pitch and the other hand "
     "near a second antenna to change the volume. To someone who has never seen it done, the performance can look almost "
     "______, as if the sound were being pulled out of nothing.",
     "magical",
     [("painful", "Nothing in the description suggests that playing hurts."),
      ("ordinary", "Drawing sound out of nothing is the opposite of an ordinary sight."),
      ("careless", "The player controls pitch and volume with each hand, which takes care.")],
     "Sound that seems to come from nothing, with no hand on the instrument, looks like magic."),
    ("easy", "Pans and Lids",
     "In Trinidad in the 1930s, musicians made orchestras out of frying pans, dustbin lids, and oil drums. The materials "
     "were ______, but the music soon traveled a long way: in 1951 a steel band from the island performed at the "
     "Festival of Britain.",
     "humble",
     [("rare", "Frying pans and dustbin lids are found in most homes."),
      ("fragile", "Pans, lids, and drums are made of metal and are not easily broken."),
      ("imported", "The text does not say where the metal goods came from; the contrast is with the music's success.")],
     "'But' sets the band's success against its plain beginnings in pans and lids, so the materials were humble."),
    ("easy", "The Grass Bridge",
     "Near Huinchiri, Peru, a bridge of woven grass rope crosses the Apurímac River. It does not last, and it is not "
     "meant to. Every June, families from several nearby communities come together to ______ it, twisting and "
     "stringing new ropes to take the place of the old.",
     "rebuild",
     [("abandon", "People who had given the bridge up would not be making new ropes for it."),
      ("measure", "New ropes are needed to replace a bridge, not to find out its size."),
      ("photograph", "The families are working on the bridge, not taking pictures of it.")],
     "New ropes take the place of the old ones every year, so the families are making the bridge again."),
    ("easy", "Three Red Threads",
     "Each saffron crocus holds only three of the red threads that cooks prize, and the flowers must be picked by hand. "
     "It takes about 150 flowers to yield a single gram of dried threads. Anyone who has done the work can explain why "
     "the spice is so ______.",
     "costly",
     [("colorful", "The threads are red, but the work of picking them does not explain their color."),
      ("popular", "The hours of picking do not explain why people like the spice."),
      ("mild", "Nothing in the text concerns how strong the spice tastes.")],
     "A great deal of handwork for a single gram explains a high price: the spice is costly."),
    ("easy", "The Weight in the Tower",
     "Near the top of the Taipei 101 skyscraper hangs a steel pendulum weighing 660 metric tons. When strong gusts push "
     "against the tower, the pendulum swings and offsets part of the movement, so that the building ______ less than it "
     "otherwise would.",
     "sways",
     [("shrinks", "Wind does not make a building smaller, and a pendulum could not prevent it."),
      ("costs", "The pendulum's effect is on movement; the text says nothing about money."),
      ("shines", "The text concerns wind and movement, not light.")],
     "The pendulum offsets movement caused by wind, so the building sways less."),
    ("easy", "White to Yellow",
     "Tennis balls were usually white until 1972, when the sport's international federation introduced yellow ones, which "
     "were easier to see on television. The new balls quickly caught on with players. The change was not at first ______, "
     "however: Wimbledon kept using white balls until 1986.",
     "universal",
     [("popular", "The text says that the new balls quickly caught on."),
      ("visible", "Yellow balls were chosen because they were easier to see."),
      ("deliberate", "The federation made the change on purpose and for a stated reason.")],
     "One important tournament held out until 1986, so the change had not yet happened everywhere."),
    ("easy", "One Tree or Many",
     "From a distance, Pando looks like any other grove of aspens in the forests of Utah. In fact its stems, about "
     "47,000 of them, rise from one connected root system and are genetically ______. The whole grove is a single living thing.",
     "identical",
     [("unrelated", "Stems that share roots and make up one living thing are as closely related as they can be."),
      ("damaged", "Nothing in the text suggests that the stems' genes have been harmed."),
      ("unknown", "The text could not call the grove a single living thing if nothing were known of its genes.")],
     "If the grove is one living thing, each stem is a part of it and carries the same genes."),
    ("easy", "Grandfather's Recipes",
     "The recipe cards were not much help. 'Some flour,' said one. 'Bake until done,' said another. Anika, who had never "
     "made bread before, found the directions too ______ to follow, and she called her aunt to ask for real numbers.",
     "vague",
     [("strict", "Directions that say 'some' and 'until done' leave almost everything open."),
      ("long", "The directions quoted are only a few words each."),
      ("modern", "Nothing is said about the age of the directions that would make them hard to follow.")],
     "'Some flour' gives no amount and 'until done' gives no time, so the directions are vague."),
    ("easy", "Fourth Floor",
     "The new apartment was on the fourth floor, and the elevator was broken. The brothers had begun the morning joking. "
     "By the ninth trip up the stairs, they had stopped talking altogether. Their father saw how ______ they were, sat "
     "down on a box, and sent out for sandwiches.",
     "exhausted",
     [("cheerful", "They were joking at the start; by the ninth trip the joking had stopped."),
      ("stubborn", "They have not refused to do anything."),
      ("curious", "Nothing suggests that they wanted to find something out.")],
     "Nine trips up to the fourth floor have worn them out, which is why their father calls a rest."),
    ("easy", "Baton Practice",
     "For two weeks Coach Abara had the relay team practice nothing but handing off the baton. The runners grumbled that "
     "this would never make them faster. At the first meet they faced a team with four quicker runners, and they won. "
     "Every one of the other team's handoffs was ______.",
     "clumsy",
     [("smooth", "Smooth handoffs would have helped the quicker team to win."),
      ("legal", "Handoffs that merely followed the rules would not explain why the quicker team lost."),
      ("brief", "A handoff that took little time would have been an advantage.")],
     "The quicker team lost time in its handoffs, which is what Abara's runners had practiced, so its handoffs were clumsy."),
    ("easy", "The Page Turner",
     "A page turner sits beside a pianist during a concert and tries to be ______. Noor Haddad, who has done the job for "
     "twenty years, wears black, keeps still, and reaches across only when the pianist nods. 'If anyone in the audience "
     "remembers me,' Haddad says, 'I have made a mistake.'",
     "unnoticed",
     [("applauded", "Haddad does not want the audience to remember the page turner at all."),
      ("replaced", "Haddad has kept the job for twenty years."),
      ("hurried", "A page turner who keeps still and waits for a nod is not rushing.")],
     "Black clothes, stillness, and the wish not to be remembered all describe someone trying to go unnoticed."),
    ("easy", "Sold Out by Noon",
     "On Saturday Theo sold lemonade outside the pool for two dollars a cup and had none left by noon. On Sunday he "
     "charged three dollars and still sold every cup. He decided that his first price had been too ______.",
     "modest",
     [("steep", "A price that is too high drives buyers away; Theo sold out."),
      ("confusing", "Nobody seems to have had trouble understanding two dollars."),
      ("secret", "Customers knew the price, since they paid it.")],
     "People were willing to pay three dollars, so two dollars had been lower than it needed to be: too modest."),
    ("easy", "The Pumpkin Patch at Night",
     "Rosa Lindqvist wanted to know why her neighbor's pumpkins did so well when no one ever saw a bee in the garden. She "
     "set a camera beside the flowers. Nearly all the bees came before sunrise, while the neighbor was asleep. They had "
     "been ______ all along; people had simply never been awake to see them.",
     "active",
     [("idle", "The camera showed the bees visiting flowers, which is work."),
      ("harmful", "The pumpkins did well, so the visits did them no harm."),
      ("rare", "The bees came regularly; it was the people who were missing.")],
     "The camera showed bees at work before sunrise, so they had been active the whole time."),
    ("easy", "Every Cough",
     "When the library reopened, readers complained that they could hear every cough in the new reading room. The "
     "architect hung thick panels of felt from the ceiling. The felt ______ much of the sound, and the complaints stopped.",
     "absorbed",
     [("amplified", "Louder coughs would have brought more complaints, not fewer."),
      ("recorded", "Felt panels cannot store sound, and storing it would not quiet the room."),
      ("produced", "The sound came from the readers, not from the panels.")],
     "The complaints stopped because less sound reached the readers: the felt had absorbed it."),
    ("easy", "Mr. Bello's Tomatoes",
     "The tomatoes at Mr. Bello's stand are lumpy, cracked, and sometimes green at the shoulders. Shoppers who judge by "
     "______ walk past them. Shoppers who have tasted one come back early, before the crate is empty.",
     "appearance",
     [("flavor", "Those who know the flavor are the ones who come back early."),
      ("price", "The first sentence is about how the tomatoes look, not about what they cost."),
      ("reputation", "The shoppers who walk past are reacting to what they see, not to what they have heard.")],
     "The first sentence lists faults that can be seen, and the shoppers who walk past are put off by them."),
    ("easy", "Last Across the Line",
     "At seventy-one, Wen Zhao finished the town's ten-mile race last, forty minutes behind the runner ahead. Zhao was not "
     "______. Two years earlier, just after an operation, the walk to the mailbox had been too far.",
     "disappointed",
     [("proud", "The comparison with two years earlier gives Zhao a good reason to be proud."),
      ("grateful", "Someone who has gone from struggling to reach the mailbox to racing ten miles might well be grateful."),
      ("careful", "Nothing in the text suggests that Zhao ran carelessly.")],
     "Finishing last might disappoint most runners, but the last sentence shows how far Zhao has come."),
    ("easy", "The Bark Harvest",
     "Most trees that are harvested are cut down. The cork oak is an exception. Workers strip away only its bark, and the "
     "tree goes on living. About nine years later it can be stripped again. One tree can therefore be harvested ______.",
     "repeatedly",
     [("cheaply", "Nothing is said about what the harvest costs."),
      ("secretly", "The work is described openly; no one is hiding it."),
      ("accidentally", "The bark is stripped on purpose, on a regular schedule.")],
     "The tree survives and can be stripped again about every nine years, so it is harvested repeatedly."),
    ("easy", "Upstairs",
     "Every evening at nine, something rolled across the floor above Julia's bedroom. She pictured bowling balls, and then "
     "barrels. When she finally climbed the stairs to complain, the explanation turned out to be ______: a small boy in "
     "pajamas was pushing a wooden train.",
     "innocent",
     [("alarming", "A small boy with a toy train is nothing to be alarmed by."),
      ("incomplete", "The boy and his train explain the noise fully."),
      ("familiar", "Julia had imagined bowling balls and barrels, so the train was news to her.")],
     "After bowling balls and barrels, a child with a toy is a harmless answer: the explanation is innocent."),

    # Medium
    ("medium", "Nothing Underneath",
     "Masons building an arch or a dome usually rested it on a wooden frame until it could stand by itself. For the dome "
     "of Florence's cathedral, begun in 1420, Filippo Brunelleschi ______ the frame. He laid the bricks in a herringbone "
     "pattern that passed the weight of each new row to the nearest ribs, and the dome rose with nothing beneath it.",
     "dispensed with",
     [("insisted on", "The dome rose 'with nothing beneath it', so he did not require a frame."),
      ("improved upon", "He did not build a better frame; he built without one."),
      ("borrowed from", "A frame that was not used gave him nothing to borrow.")],
     "'With nothing beneath it' shows that he did without the frame, which is what 'dispensed with' means."),
    ("medium", "The Upside-Down Church",
     "To design a church near Barcelona, Antoni Gaudí hung ropes from a ceiling and tied small sacks of lead to them. The "
     "ropes showed him the loads that the real building would carry. He photographed the model, turned the picture upside "
     "down, and drew the church over it. Gravity had done for him what would otherwise have taken a great deal of ______ "
     "calculation.",
     "laborious",
     [("careless", "The method replaced calculation that had to be done well, not badly."),
      ("fruitless", "Calculation could have given him the loads; the model spared him the effort."),
      ("secretive", "Nothing suggests that Gaudí was hiding his figures.")],
     "The model saved him work, so the calculation it replaced would have been long and hard: laborious."),
    ("medium", "A Tower for Hot Days",
     "The tall towers called windcatchers cool houses in the hot, dry parts of Iran. Despite the name, a windcatcher does "
     "not ______ wind. On a still day warm air rises and leaves through the top of the tower, and the movement draws fresh "
     "air through the rooms below.",
     "require",
     [("resist", "The text gives an example of the tower working without wind, not of its standing up to wind."),
      ("welcome", "The name suggests that a tower catches wind when there is some; the example shows only that it can do without."),
      ("resemble", "No comparison between a tower and the wind is being made.")],
     "The still-day example shows the tower working with no wind at all, so it does not require wind."),
    ("medium", "Leaning a Little Less",
     "By 1990 the Tower of Pisa leaned 5.5 degrees. Most earlier attempts to correct it had failed, and some had made the "
     "tilt worse. The remedy that finally worked was ______. Instead of adding support beneath the low side, engineers dug "
     "soil out from beneath the high side, and the tower settled back by about 45 centimeters.",
     "counterintuitive",
     [("conventional", "'Instead of' introduces something other than the step one would expect."),
      ("hasty", "Nothing is said about how quickly the work was done."),
      ("destructive", "The tower was left straighter, not harmed.")],
     "Digging under a leaning tower sounds like the way to topple it, so the successful remedy went against intuition."),
    ("medium", "Nineteen to Eighteen",
     "In 1950 the Fort Wayne Pistons beat the Minneapolis Lakers 19 to 18, largely by holding the ball for minutes at a "
     "time. This was within the rules, and it was dull to watch. Four years later the league gave each team 24 seconds to "
     "shoot. The rule did not mention stalling, but it was plainly meant to ______ it.",
     "discourage",
     [("reward", "A limit of 24 seconds takes away the advantage of holding the ball."),
      ("define", "The rule 'did not mention stalling', so it could not say what stalling was."),
      ("excuse", "A rule that makes stalling impossible does not forgive it.")],
     "A team that must shoot within 24 seconds cannot hold the ball for minutes, so the rule works against stalling."),
    ("medium", "The Sweetest Lemon",
     "The West African berry called miracle fruit is not very sweet. What it contains is a protein that coats the "
     "tongue. For as long as half an hour after eating the berry, a person who bites into a lemon will find it sweet, "
     "though nothing about the lemon is different. The berry ______ the taster, not the food.",
     "alters",
     [("nourishes", "The effect described is on taste, not on nutrition."),
      ("protects", "Nothing harmful is kept away; a sour taste is made to seem sweet."),
      ("imitates", "The berry coats the tongue; it does not copy the person.")],
     "The lemon is the same as before and the tongue is not, so the berry has changed the taster."),
    ("medium", "Who Can Take the Heat",
     "The burn of a chili pepper keeps mammals away, which suits the plant, since mammals' molars crush its seeds. Birds do "
     "not feel the burn. They eat the peppers, and the seeds pass through them and can still sprout. The plant's defense is "
     "______, then: it turns away the animals that would destroy its seeds and admits the ones that spread them.",
     "selective",
     [("temporary", "The text says nothing about the burn wearing off."),
      ("ineffective", "The burn does keep mammals away."),
      ("excessive", "The defense stops just the animals that do harm, which is not too much.")],
     "A defense that keeps some animals out and lets others in is selective."),
    ("medium", "Stones That Stayed Put",
     "On the Pacific island of Yap, large stone disks served as a kind of money, though many were too heavy to move easily. "
     "When a stone changed hands, it often stayed where it was, and people simply agreed that it now belonged to someone "
     "else. One stone went on being traded after it had sunk to the bottom of the sea. Ownership rested on ______.",
     "common knowledge",
     [("physical custody", "A stone at the bottom of the sea was in no one's hands, yet it could still be owned."),
      ("careful measurement", "Nothing in the text says that the stones were measured to decide who owned them."),
      ("written contracts", "The text mentions agreement among people, not documents.")],
     "'People simply agreed' who the owner was, so ownership depended on what everyone knew."),
    ("medium", "Camp Currency",
     "In a prisoner-of-war camp during the Second World War, the economist R. A. Radford watched cigarettes turn into "
     "money. Prices were set in cigarettes, and goods were sold for them. As a currency, though, they had an obvious ______: "
     "unlike coins, they could be smoked, and then the money was gone.",
     "drawback",
     [("precedent", "The text names no earlier money that worked in the same way."),
      ("advantage", "Money that can go up in smoke is a problem, and 'though' signals one."),
      ("substitute", "The clause after the colon describes a weakness, not something used in place of cigarettes.")],
     "Money that its owners may burn has a weakness, or drawback."),
    ("medium", "The Yellow Question",
     "In the early 1900s, American dairy interests won laws against coloring margarine yellow, so that it could not pass for "
     "butter. Manufacturers soon found a way to ______ the laws: they sold the margarine white, with a packet of yellow "
     "coloring for the customer to mix in at home.",
     "get around",
     [("bring about", "The dairy interests had already won the laws."),
      ("do away with", "The laws were still in force, which is why the margarine was sold white."),
      ("live up to", "The packet defeated the purpose of the laws; it did not honor it.")],
     "Selling the color separately obeyed the letter of the laws while defeating their purpose: it got around them."),
    ("medium", "The Fifth Taste",
     "In 1908 the Japanese chemist Kikunae Ikeda traced the savory taste of a seaweed broth to a substance called glutamate, "
     "and he named the taste umami. Recognition was ______. Scientists went on debating whether umami was a basic taste, and "
     "receptors for it on the tongue were not identified until 2000.",
     "slow to come",
     [("hard to refuse", "The debate shows that many scientists did withhold recognition."),
      ("quickly granted", "The debate lasted for decades."),
      ("soon regretted", "Nothing suggests that anyone recognized umami and then wished otherwise.")],
     "Decades of debate and receptors found only in 2000 show that recognition took a long time."),
    ("medium", "The Hinged Blade",
     "On a clap skate, the blade is hinged at the toe, so it stays on the ice longer at the end of each stroke. When the "
     "modern version was first offered to elite speed skaters, many were ______ and kept their old skates. In the late 1990s a "
     "run of world records on hinged blades settled the argument.",
     "skeptical",
     [("eager", "Eager skaters would not have kept their old skates."),
      ("ineligible", "They were offered the design, and the choice to refuse it was theirs."),
      ("victorious", "The word must explain why they kept their old skates, and winning is never mentioned.")],
     "They declined the new design until records proved it, so at first they doubted it."),
    ("medium", "By Heart",
     "When the young Clara Wieck, later known as Clara Schumann, played in public from memory in the 1830s, reviewers "
     "remarked on it as something exceptional. Partly through her example, it became ______. Today it is the concert pianist "
     "who brings the printed music on stage who may be asked to explain.",
     "customary",
     [("controversial", "Today it is playing with the music that needs explaining, so playing from memory is accepted."),
      ("old-fashioned", "The last sentence says that the practice is what audiences now expect."),
      ("impractical", "Pianists still do it, so it has not proved unworkable.")],
     "What was once exceptional is now expected, so it became customary."),
    ("medium", "A Gardener's Building",
     "The Crystal Palace, put up in London for the Great Exhibition of 1851, was designed by Joseph Paxton, who was best known "
     "as a head gardener. It was made of identical parts manufactured in advance. Such repetition might have seemed "
     "______ to an architect who prized variety, but it allowed an enormous building to be finished in thirty-nine weeks.",
     "monotonous",
     [("ingenious", "'But' sets the advantage of repetition against an objection, so the word must be a criticism."),
      ("unstable", "Someone who prized variety would object to sameness, not to weakness."),
      ("extravagant", "Repeating one part is the opposite of extravagant.")],
     "An architect who prized variety would find a building made of identical parts dull: monotonous."),
    ("medium", "A Matching Egg",
     "A female cuckoo lays her eggs in the nests of other birds and usually favors one species, whose eggs hers resemble. "
     "The resemblance matters. In nests of the great reed warbler, eggs that matched poorly were more often ______ by the "
     "warblers than eggs that matched well.",
     "rejected",
     [("overlooked", "A poor match is easier to spot, not harder."),
      ("hatched", "If poorly matched eggs hatched more often, the resemblance would be no help to the cuckoo."),
      ("warmed", "If the warblers cared more for poorly matched eggs, the resemblance would be a disadvantage.")],
     "The resemblance matters because it helps the egg to be accepted, so poor matches were more often rejected."),
    ("medium", "Trading Up",
     "A hermit crab lives in a shell that some other animal has left behind, and it must find a larger one as it grows. When a "
     "large shell turns up empty, crabs may gather and form a line. The first moves into the new shell, the second into the "
     "shell the first has left, and so on. A single vacancy can thus ______ a whole line of crabs.",
     "benefit",
     [("endanger", "Each crab ends up with a larger shell, which is what it needs."),
      ("confuse", "The crabs trade in an orderly sequence."),
      ("divide", "The crabs gather and take turns; the empty shell does not split them up.")],
     "Every crab in the line gets the larger shell it needs, so one empty shell helps them all."),
    ("medium", "The Long Way Round",
     "Arctic terns that nest in Iceland and Greenland travel about 70,900 kilometers in a year, on average, as they fly south "
     "and back again. It was once assumed that the birds took a fairly straight path. Tracking them has shown a far more "
     "______ one, which bends to make use of the prevailing winds.",
     "roundabout",
     [("hazardous", "The contrast is with 'straight', so the word concerns the path's shape, not its danger."),
      ("familiar", "Whether the birds know the path already is not at issue."),
      ("northerly", "The birds fly south and back; the contrast is with a straight path, not a southern one.")],
     "The path bends instead of running straight, so it is roundabout."),
    ("medium", "Behind the Singer",
     "Listeners seldom mention Lena Osei's drumming, and the critic Paul Drescher considers this a compliment. Osei never "
     "______ the singer. When the words matter most, she plays so softly that one feels the beat more than one hears it, and "
     "she saves her loudest playing for the measures in which no one is singing.",
     "competes with",
     [("listens to", "She matches her playing to the words, so she must be listening closely."),
      ("makes room for", "Playing softly under the words is exactly how she makes room."),
      ("learns from", "The text describes how she plays, not whom she studied.")],
     "She is quiet when the singer has something to say and loud only when the singer is silent: she does not compete."),
    ("medium", "The Smaller Cup",
     "When the price of coffee beans rose, the owner of a campus coffee cart went on charging two dollars but switched to a "
     "smaller cup. Few customers complained, because few of them noticed. It was a price increase all the same, only a "
     "______ one.",
     "disguised",
     [("generous", "Customers got less coffee for their two dollars."),
      ("temporary", "Nothing suggests that the larger cup came back."),
      ("mistaken", "The owner made the change on purpose, to meet the cost of beans.")],
     "Paying the same for less is paying more, but few customers noticed, so the increase was disguised."),
    ("medium", "The Quiet Captain",
     "Ji-woo Han never gave a speech in the locker room. When teammates describe Han's leadership they call it ______, and "
     "they mean this as praise. They talk about the captain who picked up stray balls before anyone asked and who "
     "stayed late with whoever wanted to practice. By midseason most of the team was doing the same.",
     "understated",
     [("forceful", "A captain who never made speeches and simply set an example was not forceful."),
      ("reluctant", "Han acted before being asked, which is the opposite of holding back."),
      ("ineffective", "Most of the team followed the example, and the teammates mean the word as praise.")],
     "Han led without announcing it, and it worked: the leadership was understated."),
    ("medium", "Uncle Rafa Apologizes",
     "Uncle Rafa's apologies were rare, and when they came they were ______. He would not say that he had been wrong. He would "
     "appear at the kitchen door with a bag of oranges, ask how the car was running, and spend an hour repairing something "
     "that was not broken.",
     "unspoken",
     [("eloquent", "He would not say that he had been wrong, so his words were not what made the apology."),
      ("hurried", "He asks about the car and stays for an hour, so he is in no rush."),
      ("immediate", "Nothing is said about how soon after a quarrel he came.")],
     "He shows that he is sorry by what he does and never says it, so the apologies are unspoken."),
    ("medium", "What the Cookbook Leaves Out",
     "The historian Adaeze Nwosu reads old cookbooks for what they do not explain. When a recipe says only 'make a pastry in "
     "the usual way,' she concludes that the skill was so widely shared that instructions would have been ______. A cookbook's "
     "silences, she says, are a list of what everyone knew.",
     "superfluous",
     [("inaccurate", "Whether instructions would have been right is not the point; they were not needed."),
      ("controversial", "'The usual way' suggests that cooks agreed about how to do it."),
      ("invaluable", "Instructions would have been of great use only to cooks who lacked the skill.")],
     "Where everyone has a skill, there is no need to explain it, so instructions would have been superfluous."),
    ("medium", "The Unmowed Verge",
     "For years the county mowed its roadsides every two weeks. Then a cut in the budget ______ the crews to mow only twice a "
     "year. Wildflowers came back, and butterflies followed them. When the money was restored, the county kept the new "
     "schedule anyway.",
     "compelled",
     [("inspired", "A cut in the budget leaves no choice; it does not give people an idea they are eager to try."),
      ("trained", "Losing money does not teach a crew to mow less often."),
      ("forbade", "The crews still mowed twice a year, so mowing was not forbidden.")],
     "The first change was made for lack of money, and only the second by choice, so the cut compelled the crews."),
    ("medium", "Eleven Feet Wide",
     "The lot on Pell Street was only eleven feet wide, and three architects turned it down. Farida Rahimi accepted. Where "
     "the others had seen an obstacle, Rahimi saw ______: with just one room on each floor, every room in the house could have "
     "windows at both the front and the back.",
     "an opportunity",
     [("an extravagance", "One room to a floor is modest, not lavish."),
      ("a contradiction", "Nothing about the narrow lot conflicts with itself."),
      ("a compromise", "Rahimi names a gain that the narrow lot makes possible, not something given up.")],
     "The narrowness that put the others off is what lets every room have light from two sides."),
    ("medium", "The Strangler's Reputation",
     "A strangler fig begins life high in another tree, where a bird has dropped its seed, and sends down roots that enclose "
     "the trunk. The name suggests a relationship that is wholly ______. Yet some researchers believe that the fig's lattice "
     "of roots can help its host remain standing through a storm.",
     "destructive",
     [("beneficial", "'Yet' introduces a benefit, so the name must suggest the reverse."),
      ("accidental", "The name points to harm, not to chance."),
      ("temporary", "Nothing in the name 'strangler' concerns how long the relationship lasts.")],
     "To strangle is to kill, and 'yet' contrasts that suggestion with a possible benefit to the host."),
    ("medium", "No Phone Calls",
     "The waiting room had one rule, taped to the wall in three languages: no phone calls. It was ______. A man in a blue coat "
     "was describing his knee to someone in another city, and the receptionist answered questions with a phone held against "
     "one ear.",
     "widely ignored",
     [("strictly enforced", "Neither the man nor the receptionist has been stopped."),
      ("easily misread", "A rule in three languages is hard to misunderstand."),
      ("newly posted", "Nothing is said about how long the sign had been there.")],
     "Both a patient and the receptionist are on the phone, so people are paying the rule no attention."),
    ("medium", "Sweeping the Ice",
     "People new to curling often assume that the sweepers are cleaning the ice. They do clear away debris, but their main "
     "purpose is to reduce friction, so that the stone travels farther and curls less. Good sweepers can therefore ______ a "
     "stone that was thrown a little too softly.",
     "rescue",
     [("penalize", "Making a stone travel farther helps a weak throw; it does not punish it."),
      ("replace", "The sweepers work on the ice in front of the same stone."),
      ("overtake", "Moving ahead of the stone is not what carries it farther.")],
     "A stone thrown too softly would stop short, and sweeping carries it farther: the sweepers rescue it."),
    ("medium", "Judging Old Violins",
     "In blind tests reaching back to 1817, listeners have not been able to tell the violins of Antonio Stradivari from fine "
     "ones by other makers. Defenders of Stradivari reply that many of the tests were poorly designed and that the judges "
     "were often not experts. For them, at least, the question is far from ______.",
     "settled",
     [("important", "People who answer the tests point by point care about the question."),
      ("heated", "The text describes a dispute that is still going on."),
      ("obscure", "Nothing in the reply concerns how well known the question is.")],
     "The defenders do not accept the tests as final, so to them the question is still open."),
    ("medium", "Yesterday's Loaves",
     "A bakery began selling day-old loaves at half price, hoping to attract people who found its bread too expensive. Few new "
     "faces appeared. Instead, several regulars took to arriving at closing time. The bargain had not brought in new customers "
     "so much as ______ the old ones away from the full-priced shelf.",
     "lured",
     [("barred", "The regulars were free to buy fresh bread; they preferred the lower price."),
      ("frightened", "The regulars came for a bargain; nothing had scared them."),
      ("ordered", "The bakery hoped for new customers and gave the old ones no such instruction.")],
     "The low price drew regulars from fresh bread to day-old bread, so it lured them away."),
    ("medium", "Reading a Pellet",
     "An owl cannot digest fur or bone, so it coughs them up in a tight gray packet called a pellet. Most hikers step around "
     "pellets in disgust. To the ecologist Sunita Rao they are ______: by picking one apart, she can list the small animals "
     "that the owl has recently eaten.",
     "informative",
     [("repulsive", "That is how the hikers see them; Rao's view is set against theirs."),
      ("puzzling", "Rao can read the contents of a pellet without difficulty."),
      ("interchangeable", "Each pellet tells her what a particular owl has eaten.")],
     "A pellet gives Rao a list of what the owl ate, so to her it is full of information."),

    # Hard
    ("hard", "Sixteen Receptors",
     "The human eye has four types of photoreceptor cell; the mantis shrimp's has between 12 and 16. It is tempting to infer "
     "that the animal can distinguish shades too subtle for us, but the inference is ______. In tests, mantis shrimp could not tell "
     "apart colors that lie fairly close together in wavelength. Their many receptors may serve quick recognition, not fine "
     "discrimination.",
     "unsound",
     [("untested", "The tests described are what count against the inference."),
      ("unoriginal", "Whether others have drawn the inference before has no bearing on the tests."),
      ("understated", "The tests suggest that the inference claims too much, not too little.")],
     "More receptors did not mean finer color vision when the animals were tested, so the inference does not hold."),
    ("hard", "Two Bitter Butterflies",
     "The viceroy butterfly was long the textbook example of a harmless species protected by its likeness to a distasteful one, "
     "the monarch. But birds that were offered both, with the wings removed, found the viceroy just as unpalatable. The "
     "likeness now looks less like one species living off another's reputation than like a ______ arrangement, in which each "
     "strengthens the warning that the other gives.",
     "reciprocal",
     [("deceptive", "Deception describes the older view, in which a harmless insect passed for a distasteful one."),
      ("one-sided", "If each strengthens the other's warning, both gain."),
      ("precarious", "Nothing suggests that the protection is likely to fail.")],
     "'Each strengthens the warning that the other gives' describes a benefit that runs both ways."),
    ("hard", "What the Fungi Carry",
     "The idea that trees send one another food and warnings through underground fungi has charmed a wide public. Its critics do "
     "not deny that fungi connect the roots of trees. They object that the confidence with which the story is told is ______ "
     "the evidence, which often cannot show whether a nutrient moved directly from plant to plant or by some other path.",
     "out of proportion to",
     [("in keeping with", "Confidence that suited the evidence would give the critics nothing to object to."),
      ("at the root of", "The critics say that the evidence is weak, not that confidence produced it."),
      ("made modest by", "The confidence they object to is anything but modest.")],
     "The evidence leaves the main point unclear, so the critics find the confidence greater than it warrants."),
    ("hard", "Slightly Out of Tune",
     "In equal temperament, the system by which pianos are now usually tuned, the octave is divided into twelve equal steps. No "
     "interval except the octave is perfectly pure; fifths are off by a hair, and thirds by rather more. What the system offers "
     "in return is that its impurities are ______, so that a piece may wander into any key without arriving at one that sounds "
     "worse than the rest.",
     "the same in every key",
     [("too small to be measured", "The text says how far off the fifths and thirds are in relation to each other, so they can be measured."),
      ("confined to a few keys", "If a few keys held all the impurities, those keys would sound worse than the rest."),
      ("corrected by the player", "The impurities belong to the tuning; the text gives the player no way to remove them.")],
     "No key sounds worse than another because every key has the same small impurities."),
    ("hard", "The Quartet Problem",
     "Four musicians need as long to play a Schubert quartet today as four musicians did in the nineteenth century, while a "
     "factory worker makes far more in an hour than a predecessor did. Yet musicians' pay must ______ wages elsewhere, or players "
     "will leave for other work. From this the economist William Baumol reasoned that live performance would grow steadily more "
     "expensive in comparison with manufactured goods, and through no fault of its own.",
     "keep pace with",
     [("hold down", "Musicians' pay does not set wages in other work; it has to respond to them."),
      ("make up for", "Players leave when their own pay falls behind; higher pay for them would not repair low wages elsewhere."),
      ("break away from", "Pay that went its own way, and fell behind, is what would drive players out.")],
     "Players will leave if other work pays much better, so their pay has to rise along with wages elsewhere."),
    ("hard", "Peaches and Lemons",
     "George Akerlof's 1970 paper on used cars supposes that sellers know which cars are bad and buyers do not. Buyers will then "
     "offer only what an average car is worth; owners of good cars, unwilling to accept that, withdraw; the average falls, and more "
     "owners withdraw. Part of the argument's force is that nobody in it behaves ______. The market fails although every person in "
     "it does what makes sense for that person.",
     "irrationally",
     [("predictably", "Each step follows from the one before, so everyone's behavior can be predicted."),
      ("cautiously", "Offering only an average price is a cautious response to not knowing."),
      ("selfishly", "Doing what makes sense for oneself is, if anything, selfish.")],
     "Everyone 'does what makes sense', so the market's failure cannot be blamed on irrational behavior."),
    ("hard", "The Better Engine",
     "In 1865 William Stanley Jevons argued that more efficient use of coal would not save coal: once each task took less fuel, "
     "people would find so many more tasks for it that the total would rise. Economists still disagree about how often this "
     "happens. Many hold that gains in efficiency are usually eroded by extra use but seldom ______ by it, so that some saving "
     "remains.",
     "erased",
     [("accompanied", "Gains that are 'eroded by extra use' are accompanied by it."),
      ("reduced", "To be eroded is to be reduced, and the text says that this usually happens."),
      ("prompted", "Extra use follows from the gains; the contrast here is between losing some of them and losing them all.")],
     "'Some saving remains' means that the extra use takes away part of the gain, not the whole of it."),
    ("hard", "Falling into Step",
     "On the day that London's Millennium Bridge opened in June 2000, it began to sway from side to side under the crowd. No one "
     "was marching. People steadied themselves by fitting their steps to the movement, and each step, so timed, pushed the bridge "
     "a little further. The sway was ______: what people did in response to it was what kept it going.",
     "self-reinforcing",
     [("self-correcting", "The walkers' response made the movement larger, not smaller."),
      ("self-explanatory", "The cause has to be spelled out, and it is not what one would guess."),
      ("self-contained", "The sway was not complete in itself; it depended on what the walkers did.")],
     "The sway produced a response, and the response increased the sway."),
    ("hard", "Born in January",
     "Youth hockey leagues commonly group players by the year of their birth, so a child born in January may play beside one born "
     "eleven months later. At nine years old, that is a large difference. The older child, being bigger, is picked for the better "
     "team, gets the better coaching, and in a few years really is the better player. What the selectors take for the ______ of "
     "talent may be, in part, its manufacture.",
     "discovery",
     [("waste", "The selectors believe that they are picking talented players, not squandering them."),
      ("absence", "The children picked are thought to have talent, not to lack it."),
      ("imitation", "Nobody supposes that the children who are picked are only pretending to have talent.")],
     "'Manufacture' means that the talent was made by the selection; the selectors think that they merely found it."),
    ("hard", "Staying Put",
     "Facing a penalty kick, soccer goalkeepers nearly always dive left or right, and some psychologists have called this a bias: "
     "keepers would rather be seen to act than to stand still. Others reply that the charge ______ the speed of the game. A keeper who "
     "waits to see where the ball is going will not reach it in time, so guessing early is not vanity but necessity.",
     "fails to reckon with",
     [("depends entirely on", "The speed of the game is the reason for doubting the charge, not its basis."),
      ("makes too much of", "The reply is that the psychologists leave speed out, not that they stress it."),
      ("draws attention to", "It is the reply that points to the game's speed; the charge does not mention it.")],
     "The reply brings in a fact that the charge has left out: there is no time to wait."),
    ("hard", "What Was Left Behind",
     "Corn spread from the Americas to Europe; the Mesoamerican practice of cooking it in an alkaline solution did not. Without that "
     "step the grain supplies little niacin, and outbreaks of pellagra, a disease caused by the lack of it, followed in many areas. "
     "Anyone who had taken the cooking method for a mere local custom, ______ to the value of the grain, would have had no way of "
     "knowing what had been left behind.",
     "incidental",
     [("indispensable", "The method did prove necessary, but a 'mere local custom' is what someone would call it who did not know that."),
      ("equivalent", "A cooking method is not a rival to the grain's value that could be equal to it."),
      ("detrimental", "People who thought the method harmful would have had a reason to drop it; 'mere' says that it seemed not to matter.")],
     "'Mere' shows that the custom was thought to have no bearing on the value of the grain: it seemed incidental."),
    ("hard", "Priced to Be Wanted",
     "According to the law of demand, a higher price means fewer sales, other things being equal. Certain luxury goods seem to ______ "
     "that law: raise the price of the handbag, and more people want it. The exception may be only apparent. If what buyers are "
     "after is not a bag so much as visible proof of having paid a great deal for one, then a costlier bag is a better product.",
     "flout",
     [("flaunt", "To flaunt is to show off; buyers may flaunt the bag, but the goods do not show off the law."),
      ("confirm", "Sales that rise with the price are the reverse of what the law predicts."),
      ("presuppose", "Nothing in the example shows the goods taking the law for granted.")],
     "Sales that rise with price appear to defy the law, which is what 'flout' means."),
    ("hard", "Rumors of Madness",
     "Benjamin Franklin's glass harmonica, invented in 1761, had largely vanished from concert halls by 1820. The favorite "
     "explanation is that the instrument was believed to drive its players mad. Such warnings were indeed printed. Still, glass "
     "bowls break easily, a quiet instrument is lost among larger orchestras, and fashions change; these duller causes may be "
     "______ to account for what happened.",
     "sufficient",
     [("inadequate", "'Still' introduces the duller causes as a serious answer to the favorite one."),
      ("unwilling", "Causes have no will, and the sentence weighs how much they can explain."),
      ("indebted", "The causes owe nothing to the event; the question is whether they explain it.")],
     "The duller causes are offered as enough by themselves, without the rumors of madness."),
    ("hard", "Four Notes",
     "Reviewers who called Ilse Brandt's score for the film slight have mistaken ______ for poverty of invention. Brandt gives "
     "herself a single figure of four notes. It returns nine times, never quite the same, and always at a moment when a character is "
     "saying something other than what he or she means.",
     "economy",
     [("excess", "One figure of four notes is very little material, and that is what misled the reviewers."),
      ("indifference", "The careful placing of the figure shows that Brandt was anything but indifferent."),
      ("popularity", "Nothing is said about how many people like the score.")],
     "Brandt makes a great deal out of very little, which is a skill (economy) and not a lack of ideas."),
    ("hard", "Honest Beams",
     "Modernist architects liked to praise buildings as honest when their structure was left in plain view. The critic Teodoro Vance "
     "distrusts the word. It ______ a matter of taste as a matter of morals, Vance argues: one may prefer the look of bare steel, but "
     "a beam that has been covered with plaster has not told a lie.",
     "misrepresents",
     [("recognizes", "Vance denies that morals are involved, so the word cannot be right to see them."),
      ("dismisses", "To call a building honest is to praise it, not to brush the matter aside."),
      ("ridicules", "Modernists used 'honest' as praise, and it is Vance who finds fault.")],
     "For Vance, 'honest' makes a preference sound like a moral judgment, which it is not."),
    ("hard", "The Shopkeeper's Credit",
     "Edith Farrow's shop books for 1911 show that one customer in ten never paid what was owed. It would be easy to call Farrow "
     "careless. Beside the unpaid sums, however, are notes of illnesses, births, and weeks without work, and the customers whose credit was "
     "cut off have no such notes beside their names. Farrow's generosity seems to have been ______.",
     "discriminating",
     [("indiscriminate", "Farrow cut some customers off and carried others, and the notes show on what grounds."),
      ("inadvertent", "Farrow wrote the reasons down, so the unpaid debts were no oversight."),
      ("ungrudging", "The notes show how Farrow chose whom to help; they do not record how willingly.")],
     "The notes show that Farrow told one case from another before extending credit, which is what 'discriminating' means here."),
    ("hard", "An Interesting Dress",
     "'What an interesting dress,' said Mrs. Loomis, and Harriet, who had sewn it herself, felt the word settle on her like a cold "
     "hand. No one could have repeated the remark as an insult; that was the skill of it. Mrs. Loomis's cruelties were always ______. "
     "They left a person certain of having been hurt and unable to say by what.",
     "deniable",
     [("unmistakable", "Harriet is sure she was hurt but could not prove it, so the cruelty can be mistaken for politeness."),
      ("impulsive", "'The skill of it' suggests that the remark was well judged."),
      ("forgivable", "That an insult cannot be proved does not make it easier to forgive.")],
     "An insult that cannot be repeated as an insult is one that the speaker can always deny."),
    ("hard", "The New Manager",
     "The team began to win soon after its manager was replaced, and the new manager got the credit. The analyst Marcus Thiele is not "
     "convinced. Clubs change managers when results are unusually bad, and an unusually bad run tends to be followed by something closer "
     "to normal whoever is in charge. The improvement is ______ what he would have expected had nobody been dismissed.",
     "hard to distinguish from",
     [("impossible to square with", "Thiele's point is that the improvement fits what usually follows a bad run."),
      ("more impressive than", "If the improvement went beyond the usual recovery, the new manager might deserve the credit."),
      ("no guide to", "Thiele is comparing the improvement with the usual recovery, not using one to predict the other.")],
     "A bad run is usually followed by a recovery in any case, so this recovery looks like any other."),
    ("hard", "One Slope",
     "Dr. Oyelaran has declined to announce the orchid as a new species. Its petals are unlike those of its known relatives, but in "
     "this group petal shape varies with altitude, and every specimen so far has come from a single slope. This is not a denial that "
     "the plant is new. Oyelaran simply regards the claim as ______ until plants from other heights can be compared.",
     "premature",
     [("preposterous", "Oyelaran does not deny that the plant may be new."),
      ("immaterial", "Someone waiting for more specimens thinks that the question matters."),
      ("irrefutable", "Specimens from other heights might well refute the claim, which is why they are needed.")],
     "The claim may prove true but cannot yet be supported, so it comes too early."),
    ("hard", "Authentic Stew",
     "Diners who ask for authentic cooking, the food writer Amara Quist suggests, usually mean cooking as it was when they first met "
     "it. The dishes themselves have never stood still. A stew now defended as ancient may have gained its tomatoes in one century and "
     "its name in another. To call one version the authentic one is to ______ a single moment in a long history for the whole of it.",
     "mistake",
     [("trade", "Diners who defend one version hold on to a moment; they do not give it up for the whole history."),
      ("praise", "The diners may praise the version they know, but not for being the whole of a long history, which they have forgotten."),
      ("search", "The diners are not looking for the rest of the history; they do not notice that it is missing.")],
     "They take one stage of the stew's history to be all of it: they mistake a part for the whole."),
    ("hard", "The Collector's Margins",
     "The collector's transcriptions of village songs are invaluable, and they are not neutral. When a singer's pitch fell between two notes "
     "of the scale in which the collector had been trained, he wrote down the nearer note and added in the margin, 'sung out of tune.' The "
     "notebooks thus ______ his assumptions even as they preserve the songs.",
     "betray",
     [("abandon", "The marginal note applies his assumptions; it does not give them up."),
      ("correct", "The notebooks repeat his mistake, and the text, not the collector, points it out."),
      ("conceal", "The assumptions are in plain sight in the margin.")],
     "The marginal note shows, without his meaning it to, that he took his own scale to be the standard: it betrays his assumptions."),
    ("hard", "In Defense of the Weather",
     "We are apt to call talk about the weather empty, and it is true that it tells neither party anything new. But a handshake tells nobody "
     "anything new either, and no one faults it on that account. Both are ways of settling that whatever comes next will be friendly. To "
     "condemn small talk for its lack of content is to apply a standard that is not ______ to it.",
     "germane",
     [("hostile", "The complaint is not that the standard is too kind; it is that the standard does not belong."),
      ("superior", "Whether one thing outranks another is not at issue."),
      ("unfamiliar", "Critics of small talk apply the standard constantly, so it is hardly new.")],
     "Small talk is not meant to inform, so judging it by how much it informs is beside the point."),
    ("hard", "The Margin of Safety",
     "An engineer who designs a footbridge to hold five times the heaviest crowd it is likely to see is not confessing ignorance of steel. "
     "Materials vary, crowds exceed forecasts, and inspectors miss cracks. The margin is an allowance for troubles that cannot be ______ one by "
     "one, made by somebody who is quite sure that a few of them will occur.",
     "foreseen",
     [("forgiven", "The engineer is providing against trouble, not deciding whom to excuse for it."),
      ("endured", "The margin is there so that the bridge can endure such troubles."),
      ("exaggerated", "Nothing suggests that the engineer is worried about overstating the troubles.")],
     "The engineer knows that something will go wrong but not what, so the troubles cannot be foreseen one by one."),
    ("hard", "The Swallow Boxes",
     "After nest boxes were put up along the river, counts of swallows tripled. The ornithologist Petra Halloran advises restraint. The birds "
     "had always nested in barns and under bridges, where nobody counted them. The boxes may simply have ______ swallows that were already "
     "in the valley, in which case the census has measured the convenience of the counters and not the number of the birds.",
     "gathered",
     [("multiplied", "Halloran's point is that the number of birds may not have grown."),
      ("disturbed", "Birds that were disturbed would tend to leave, and the counts went up."),
      ("mislabeled", "Halloran does not doubt that the birds counted were swallows.")],
     "Birds that had been scattered through barns and bridges may now nest where they are easy to count."),
    ("hard", "Early Starters",
     "Guppies in streams with many predators mature faster and breed earlier than guppies in safer streams. The biologist Inês Duarte wondered "
     "whether each fish ______ this pattern on sensing danger or was simply born to it. She raised both kinds in identical tanks, without "
     "predators, for two generations. The difference between them did not shrink.",
     "adopts",
     [("inherits", "Being born to the pattern is the other possibility, and 'or' sets the two against each other."),
      ("outgrows", "Losing the pattern in response to danger would leave guppies in dangerous streams breeding later, not earlier."),
      ("conceals", "Nothing in the experiment concerns fish that hide when they breed.")],
     "The two possibilities are a pattern taken up in response to danger and one present from birth."),
    ("hard", "The Line Outside",
     "The bakery could raise its prices until the morning line disappeared, and most textbooks would advise it to. Mirela Costa, the owner, "
     "counts the line every day and asks the people in it what brought them, but she leaves her prices alone. The line, she says, is the only "
     "advertising she has ever needed, and people are not sure about a shop that nobody has to wait for. What looks like a failure to ______ demand may be a way of keeping it alive.",
     "profit from",
     [("give rise to", "The line is there, so the bakery has plainly created demand."),
      ("take note of", "Costa counts the line every day, so she has plainly noticed the demand."),
      ("inquire into", "Costa asks people what brought them; what she will not do is charge them more.")],
     "A higher price would turn the demand into money; Costa seems to pass this up, but the line brings customers."),
]

# (skill, tier, title, text, question, right, [(wrong, why it fails)], explanation)
IDEAS = [
    ("structure", "easy", "The Rope Gives Way",
     "An elevator that hangs from a rope is only as safe as the rope. In 1854, at the Crystal Palace in New York, Elisha Otis showed the "
     "public an elevator that stopped by itself if its hoisting rope broke. Demand began to rise. In 1857 a building in New York City "
     "installed one of his safety elevators for passengers.",
     FIRST,
     "It states the problem that Otis's elevator was designed to solve.",
     [("It explains how Otis's elevator stopped when its rope broke.", "The text never says how the elevator stopped itself."),
      ("It gives the reason that Otis chose to show his elevator in New York.", "No reason for the choice of place is given."),
      ("It argues that passengers should not have trusted his elevators.", "The danger comes from elevators without his device.")],
     "The danger is a broken rope, and the next sentence introduces an elevator that stops when the rope breaks."),
    ("structure", "easy", "To All Singers",
     "Thursday's rehearsal will be in the gym, not the music room. The music room's ceiling leaked on Sunday, and the piano is under a "
     "tarp. Since the gym has no piano, please learn your part from the recordings before you come. We expect to be back in the music "
     "room the week after next.",
     PURPOSE,
     "To tell singers about a temporary change and how to prepare for it",
     [("To ask singers to help repair the ceiling of the music room", "The leak is given as a reason; no one is asked to repair it."),
      ("To announce that the choir will sing without a piano from now on", "The choir expects to be back in the music room soon."),
      ("To persuade singers that recordings are better than rehearsals", "The recordings are for use before the rehearsal, not instead of it.")],
     "The notice gives the new place, the reason, what singers should do, and when things will return to normal."),
    ("structure", "easy", "The Last of the Cake",
     "Rina cut the last of the cake in two and let her little brother choose. He studied both pieces for so long that the ice cream "
     "began to melt. Finally he took the smaller one. 'This one has the cherry,' he explained.",
     LAST,
     "It gives the reason for a choice that might seem odd.",
     [("It shows that the two pieces were really the same size.", "The text says that one piece was smaller."),
      ("It reveals that Rina had cut the cake unfairly.", "Rina let her brother choose, and he is pleased with his piece."),
      ("It suggests that the brother regrets taking so long to choose.", "He explains his choice; he does not regret anything.")],
     "Taking the smaller piece is puzzling until the brother points out the cherry."),
    ("structure", "easy", "Twenty-Six Miles and a Bit",
     "Why is a marathon 26 miles and 385 yards long? The first Olympic marathons were about 40 kilometers, and the distance changed from one "
     "to the next. For the 1908 Games in London, the organizers laid out a course of 26 miles from Windsor Castle to the stadium and "
     "added 385 yards inside it to reach the finish. In 1921 that distance became the standard.",
     STRUCTURE,
     "It asks a question and then answers it by telling what happened.",
     [("It states a common belief and then shows that the belief is wrong.", "The text begins with a question, not a belief, and corrects nobody."),
      ("It compares two races and then explains which was the harder one to run.", "No race is called harder than another."),
      ("It describes a rule and then argues that the rule ought to be changed.", "The text explains the distance; it does not object to it.")],
     "The opening question is answered by the events of 1908 and 1921."),
    ("structure", "easy", "Learning to Fall",
     "The first thing Coach Medina teaches new skaters is how to fall: knees bent, hands in, onto the hip. Parents at the rail sometimes ask "
     "when the real lessons will start. Medina's answer is that a child who is not afraid of falling will try a jump a hundred times, "
     "and a child who is afraid will try it twice.",
     LAST,
     "It explains why Medina's lessons begin the way they do.",
     [("It describes the safest way for a new skater to fall.", "The first sentence does that."),
      ("It admits that the lessons are too hard for some children.", "Medina is defending the lessons, not finding fault with them."),
      ("It shows that the parents have misjudged their children's talent.", "The parents ask about the lessons, not about talent.")],
     "Children who can fall without fear practice more, so falling comes first."),
    ("structure", "easy", "The Bottom of the Pot",
     "Cooks in many countries prize the crust that forms where rice meets the bottom of the pan. In Iran it is called tahdig and is served "
     "to guests. In Spain, the crust under a paella is socarrat. In Korea it is nurungji. What looks like a mistake to a beginner is, in all "
     "three places, the part that people hope to be given.",
     "Which choice best describes the function of the second, third, and fourth sentences in the text as a whole?",
     "They give examples of the general statement made in the first sentence.",
     [("They describe the steps by which a crust forms on the rice.", "They name the crust in three places; they do not explain how it forms."),
      ("They explain why beginners tend to burn rice.", "Beginners are mentioned only in the last sentence."),
      ("They present exceptions to the claim that cooks prize the crust, one for each country.", "Each country supports the claim.")],
     "Iran, Spain, and Korea are three of the 'many countries' mentioned at the start."),

    ("structure", "medium", "Railways by Slime Mold",
     "The slime mold Physarum polycephalum is a large single cell with no nervous system. In a study published in 2010, researchers set out "
     "oat flakes in the positions of Tokyo and 36 nearby towns and let the organism grow among them. It joined the flakes in a network "
     "much like the real railway system, and about as efficient. This does not mean that the slime mold plans. It spreads, and then it "
     "gives up the paths that do not lead to food.",
     "Which choice best describes the function of the fourth sentence ('This does not mean that the slime mold plans') in the text as a whole?",
     "It rules out an interpretation that the result of the study might invite.",
     [("It casts doubt on whether the network was as efficient as the researchers claimed.", "The text accepts the result; it limits what the result means."),
      ("It explains why the researchers used flakes of oat to stand for towns.", "Nothing is said about why oats were used."),
      ("It introduces a weakness that kept the slime mold from finishing the network.", "The slime mold did join all the flakes in a network.")],
     "A network as good as a planned railway might suggest a planner, and the sentence heads that idea off."),
    ("structure", "medium", "Lumps in the Mortar",
     "Ancient Roman concrete is dotted with small white lumps of lime. For a long time they were taken as a sign that the builders had mixed "
     "it badly. A study published in 2023 proposed that the lumps are part of the reason the concrete has lasted. When water enters "
     "a crack, it reacts with the lime, and new crystals form and seal the gap.",
     STRUCTURE,
     "It describes a feature, gives an older view of it, and presents a newer view.",
     [("It describes a problem, gives a solution that failed, and presents one that succeeded.", "The lumps turn out not to be a problem, and no failed solution is described."),
      ("It states a theory, gives the evidence for it, and lists the objections to it.", "The newer view is explained, but no objections to it are given."),
      ("It names a material, traces its history, and compares it with materials in use today.", "Modern materials are not mentioned.")],
     "The lumps come first, then 'for a long time they were taken as', then what the 2023 study proposed."),
    ("structure", "medium", "More Than a Messenger",
     "Washington Roebling, chief engineer of the Brooklyn Bridge, was confined to bed for much of its construction. Accounts of the "
     "bridge say that his wife, Emily Warren Roebling, carried his instructions to the site. So she did. She had also learned a good "
     "deal about materials and cable construction, and for more than ten years she helped to supervise the work from day to day, and dealt "
     "with politicians and rival engineers besides.",
     PURPOSE,
     "To show that a familiar account of Emily Roebling's role is incomplete",
     [("To explain how Emily Roebling came to be named chief engineer of the bridge", "The text calls Washington Roebling the chief engineer and says nothing of her taking the title."),
      ("To describe how an illness delayed the building of the Brooklyn Bridge", "The illness is mentioned, but no delay in the work is."),
      ("To argue that Washington Roebling had little to do with the bridge", "He was giving the instructions that she carried.")],
     "'So she did' accepts the usual account, and 'also' adds the larger part that it leaves out."),
    ("structure", "medium", "The Tip Screen",
     "When Dominic Ferrante replaced the tip jar in his café with a screen that suggested 20 percent, the average tip went up. So did the "
     "number of customers who left nothing. Ferrante had expected the first result, and the second puzzled him for weeks. Then a woman "
     "who came in every morning told him that she had always dropped her change in the jar, and that the screen had no button for change.",
     LAST,
     "It offers an explanation for a result that Ferrante had not foreseen.",
     [("It shows that Ferrante's customers had stopped tipping because the coffee cost more.", "No change in the price of coffee is mentioned."),
      ("It gives evidence that the average tip had not really gone up.", "The rise in the average is not questioned."),
      ("It explains why Ferrante had decided to replace the jar.", "The woman is describing what happened after the change.")],
     "Customers who gave small change had no way to do so on the screen, which accounts for the puzzling second result."),
    ("structure", "medium", "Perfect Pitch",
     "Dalia could name any note she heard, and she did. The refrigerator hummed a B-flat. The bus braked on an F-sharp. She told all "
     "this to her new teacher, who nodded and asked her to play the lullaby again. 'This time,' said Mr. Osgood, 'don't tell me what the "
     "notes are. Tell me whether the baby is asleep.'",
     LAST,
     "It suggests that Mr. Osgood cares less about naming notes than about what music does.",
     [("It suggests that Mr. Osgood doubts that Dalia can really name the notes she hears.", "He nods; nothing shows that he doubts her."),
      ("It reveals that Dalia has been playing too loudly and has kept a baby awake.", "There is no baby in the room; he is asking what the lullaby would do."),
      ("It shows that Mr. Osgood finds the lullaby too simple for a student of her ability.", "He asks her to play the lullaby again.")],
     "Asking whether 'the baby is asleep' turns her from the names of the notes to the purpose of a lullaby."),
    ("structure", "medium", "Over Backward",
     "Dick Fosbury won the Olympic high jump in 1968 by going over the bar backward. A generation earlier, that would have been reckless. "
     "Jumpers then came down in sandpits or on low piles of matting and had to land on their feet, or at least with care. Deep foam mats let "
     "them take more risks in the air. The 'Fosbury flop' went on to become the leading style.",
     "Which choice best describes the function of the third sentence in the text as a whole?",
     "It supports the claim that the style would once have been dangerous.",
     [("It gives the main reason that the flop became the leading style.", "The third sentence describes the older landings, which would have discouraged the flop."),
      ("It shows that earlier jumpers were less skilled than Fosbury was.", "It concerns what they landed on, not how skilled they were."),
      ("It explains how Fosbury came to think of going over backward.", "The origin of his idea is not discussed.")],
     "Sandpits and low mats are the reason that landing any other way than on the feet would have been 'reckless'."),
    ("structure", "medium", "Eleven Employees",
     "The rancher Lyle Whitcomb used to tear out the beaver dams on his creek as fast as he found them. Then came a summer so dry that the only "
     "green grass on his land lay beside a dam he had missed. He has not torn one out since. Whitcomb now tells visitors that he employs "
     "eleven beavers and has yet to pay one.",
     LAST,
     "It conveys, by means of a joke, how much Whitcomb's opinion has changed.",
     [("It shows that Whitcomb still regrets the money that the beavers have cost him.", "The joke is that the beavers cost him nothing."),
      ("It gives the reason that Whitcomb used to tear out the dams on his creek.", "No reason for that is given."),
      ("It suggests that Whitcomb's visitors do not believe his story about the dry summer.", "The visitors' reaction is not described.")],
     "A man who once destroyed the beavers' work now speaks of them as unpaid employees."),
    ("structure", "medium", "Push",
     "A door with a handle asks to be pulled. A door with a flat plate asks to be pushed. No one has to be told. Yet our new clinic has "
     "put handles on both sides of a door that opens only one way, and has then taped up a sign that says PUSH. That sign is not "
     "information. It is an apology.",
     PURPOSE,
     "To criticize a design that cannot be understood without instructions",
     [("To recommend that public buildings put up larger and clearer signs", "The author thinks that a well-made door would need no sign."),
      ("To explain why doors with handles are easier to use than doors with plates", "Each kind is said to be clear; neither is ranked above the other."),
      ("To report that patients have been unable to get into a new clinic", "The door is confusing, but nobody is said to have been kept out.")],
     "Good doors need no words, so a sign is an admission that this one was badly designed."),
    ("structure", "medium", "The Third Refill",
     "Free refills look like generosity. Marisol Vega, who runs a diner beside a highway, says that they are arithmetic. The soda in a refill "
     "costs her a few cents. What costs money is the table, and a family lingering over its third refill is a family whose table she "
     "cannot give to anyone else. So she refills glasses gladly on slow Tuesdays, and brings the check early on Saturdays.",
     STRUCTURE,
     "It sets aside an obvious cost and names a less obvious one that explains a practice.",
     [("It describes a practice, lists the complaints made about it, and answers each in turn.", "No one is said to complain."),
      ("It compares two diners and shows why one of them earns more than the other does.", "Only Vega's diner is described."),
      ("It presents a customer's view of a practice and shows that the owner shares it.", "Vega rejects the view that refills are generosity.")],
     "The soda is dismissed as nearly free, the table is named as the real cost, and that explains Tuesdays and Saturdays."),
    ("structure", "medium", "Before Rock and Roll",
     "Sister Rosetta Tharpe sang gospel and played it on an electric guitar. Her record 'Strange Things Happening Every Day' was a hit in 1945. "
     "Little Richard, Chuck Berry, and Elvis Presley are "
     "among the musicians she influenced. The Rock and Roll Hall of Fame, which opened its rolls to all three of them in 1986, elected "
     "Tharpe in 2017.",
     PURPOSE,
     "To suggest that a musician's importance was recognized later than it should have been",
     [("To explain why gospel singers of the 1940s began to play the electric guitar", "Tharpe did so, but the text gives no reasons and mentions no other gospel singers."),
      ("To argue that Tharpe's records outsold those of the musicians she influenced", "One record is called a hit; sales are not compared."),
      ("To describe how the Rock and Roll Hall of Fame chooses its members", "Two dates of election are given, but not the method of choosing.")],
     "She came first and influenced the others, yet she was elected 31 years after them; the order of the facts makes the point."),

    ("structure", "hard", "Prime Years",
     "Periodical cicadas emerge every 13 or 17 years, and the fact that both numbers are prime has proved irresistible. A predator with a "
     "shorter cycle, one argument runs, would seldom find its good years falling in step with the cicadas'. Another holds that prime cycles "
     "keep broods from interbreeding. Either advantage might explain why such cycles lasted once they had appeared. Whether it explains how "
     "they appeared is a separate question.",
     STRUCTURE,
     "It introduces a striking fact, outlines two explanations, and marks the limit of what they could account for.",
     [("It introduces a striking fact, outlines two explanations, and shows that the second is better supported.", "The two explanations are treated alike; neither is preferred."),
      ("It describes a puzzle, dismisses two explanations of it, and proposes a third in their place.", "Neither explanation is dismissed, and no third one is offered."),
      ("It states a widely held belief, tests it against two examples, and concludes that it is mistaken.", "The two arguments are explanations, not tests, and the fact that they address is not denied.")],
     "The last two sentences allow that the explanations may work for one question and point out that another remains."),
    ("structure", "hard", "Paid by the Fault",
     "The company began paying its testers for every fault they found in its software, and the number of faults found went up at once. "
     "Management was delighted by this proof of diligence. The bonus had been in place for eight months before anyone remarked that "
     "the testers and the programmers had started having lunch together.",
     LAST,
     "It hints at an explanation that would undermine management's view of the results.",
     [("It illustrates the good relations that the bonus had been intended to create.", "The bonus was for finding faults; friendship was not its aim."),
      ("It confirms that management was right to see the results as proof of diligence.", "The lunches suggest something other than diligence."),
      ("It suggests that the bonus had left the testers with too little time for their work.", "Nothing suggests that they were short of time.")],
     "If the people who make the faults were in league with the people paid to find them, the rise proves nothing about diligence."),
    ("structure", "hard", "Captured",
     "A recording, we say, captures a performance. The verb deserves a second look. What has been captured is no longer at large. The tempo that "
     "the pianist might have chosen on another night, in a colder hall, before a more restless crowd, is fixed forever at the one she "
     "happened to choose in a studio on a Tuesday. We have gained the performance and lost sight of the fact that it was one of many.",
     STRUCTURE,
     "It takes up a familiar expression and draws from it a meaning that usually goes unnoticed.",
     [("It takes up a familiar expression and replaces it with one that the author finds more accurate.", "The author keeps the word 'captures' and presses its meaning."),
      ("It recounts a pianist's experience and draws from it a rule about how recordings should be made.", "The pianist is an imagined example, and no rule is proposed."),
      ("It lists the advantages of recordings and then sets against them a longer list of drawbacks.", "One gain and one loss are named, and only at the end.")],
     "The text turns on the word 'captures': a thing captured is held, and so is no longer free to be otherwise."),
    ("structure", "hard", "The Station Mural",
     "Those who would return the railway station to its original state of 1908 will have to decide what to do about the mural. It was painted "
     "in 1937, straight onto the old tile, by people who also thought of the station as theirs. To strip it away in the name of history "
     "would be to decide that history had stopped in 1908.",
     PURPOSE,
     "To expose a difficulty in the idea of returning a building to its original state",
     [("To urge that the station be returned to the state in which it was built in 1908", "The author questions that plan."),
      ("To argue that the mural is a finer piece of work than the tile beneath it", "The two are never compared for quality."),
      ("To explain how the painters of the mural came to choose the station for it", "They are said to have thought of it as theirs, but the choice is not explained.")],
     "The mural is part of the station's history too, so removing it to restore 'history' contradicts itself."),
    ("structure", "hard", "The Price of a Snail",
     "It has been objected that saving the spring snail will cost more than any snail can be worth. The objection supposes that a snail is what "
     "the money would buy. In fact it would buy a flowing spring, and the spring waters two farms, a marsh, and the lower end of "
     "town. The snail is merely the only one of these that the law has undertaken to protect.",
     SECOND,
     "It identifies an assumption on which the objection depends.",
     [("It restates the objection in terms that its supporters would prefer.", "The sentence begins the author's reply; it is not a friendlier version of the objection."),
      ("It concedes that the objection is reasonable as far as it goes.", "The sentence prepares to show that the objection rests on a mistake."),
      ("It provides evidence that the cost of saving the snail has been overstated.", "The cost is not disputed, only what the money would pay for.")],
     "'Supposes that' names what the objectors take for granted, and 'In fact' then denies it."),
    ("structure", "hard", "Two Poles",
     "A record invites us to compare athletes who never met. In the pole vault the invitation is a doubtful one. Poles were made of ash, then "
     "of bamboo, then of aluminum and steel, then of fiberglass. Each change was allowed because it seemed a reasonable improvement, "
     "and each was. It is only when they are added together that we find ourselves comparing not two vaulters but two poles.",
     LAST,
     "It argues that changes that were acceptable one at a time have together weakened the meaning of a record.",
     [("It argues that changes to the pole should have been forbidden from the start, however reasonable they seemed.", "The author grants that each change was reasonable and does not say it should have been banned."),
      ("It concludes that the vaulters of the past were more skilled than those of the present.", "The author's point is that the comparison cannot be made fairly."),
      ("It concedes that the pole matters less to a vault than the skill of the vaulter does.", "The sentence says nearly the reverse.")],
     "'Only when they are added together' contrasts the harmless single steps with their combined effect on the comparison."),
    ("structure", "hard", "A Very Full Letter",
     "Mr. Pell read the letter of recommendation twice. It praised the young man's punctuality, his handwriting, and the excellent condition in "
     "which he kept his coat. Mr. Pell folded it along its creases and remarked that it was a very full letter. 'Thank you, sir,' said the young "
     "man, who had not been shown it.",
     PURPOSE,
     "To present a recommendation that does harm by what it leaves out",
     [("To portray an employer who is won over by evidence of neat habits", "Mr. Pell's dry remark is not the response of a man who has been won over."),
      ("To show that a young man has written his own letter of recommendation", "He had not even been shown the letter."),
      ("To describe the qualities that employers of the period valued most", "The qualities praised are trivial, and that is the point.")],
     "A letter that praises a coat has found nothing better to praise, and only the young man fails to see it."),
    ("structure", "hard", "First to Go",
     "The cheapest seats on the morning train are always the first to sell, and the railway cites this as proof that its passengers care about "
     "price above everything else. But the cheapest seats go on sale three months ahead, and the others only three weeks ahead. That they are the first to "
     "be sold may show nothing except that they are the first to be offered.",
     STRUCTURE,
     "It reports a pattern, gives one reading of it, and shows why the pattern need not mean that.",
     [("It reports a pattern, questions whether it exists, and gives figures that point to another.", "The author agrees that the cheap seats sell first."),
      ("It describes a policy, gives the reasons behind it, and recommends one that would be fairer.", "The author questions a conclusion and recommends no new policy."),
      ("It presents two readings of a pattern and argues that both of them may well be correct.", "The second reading is offered as a reason to doubt the first.")],
     "The pattern is accepted; what is questioned is the railway's conclusion, since the timing of sales would produce the same pattern."),
    ("structure", "hard", "After Supper",
     "My grandfather sharpened his knives before he put them away, not before he used them. I took this for one more of his peculiarities until I had a "
     "kitchen of my own, a dull knife in my hand, and guests due in an hour. The person who needs a sharp knife is never the person with time to "
     "sharpen one. Every evening of his life, it turned out, he had been doing a favor for whoever would be cooking the next day.",
     PURPOSE,
     "To show how the narrator came to see the sense in a habit that had once seemed odd",
     [("To explain to inexperienced cooks how knives ought to be sharpened and put away", "When the grandfather sharpened his knives matters here; how he did it is never described."),
      ("To express regret that the narrator never thanked a relative for his help", "The narrator admires the habit but expresses no regret about thanks."),
      ("To suggest that the narrator has become a more careful cook than the grandfather was", "The narrator is the one caught with a dull knife.")],
     "'I took this for one more of his peculiarities until' marks the change from finding the habit odd to understanding it."),
]

# (skill, tier, title, excerpt, credit line, question, right, [(wrong, why it fails)], explanation)
LITERATURE = [
    ("words_in_context", "easy", "The Badger at Supper",
     "It was the Badger, who, having finished his pie, had turned round in his chair and was looking at them "
     "severely. When he saw that he had secured their attention, and that they were evidently waiting for him "
     "to address them, he turned back to the table again and reached out for the cheese. And so great was the "
     "respect commanded by the solid qualities of that admirable animal, that not another word was uttered "
     "until he had quite finished his repast and brushed the crumbs from his knees. The Toad fidgeted a good "
     "deal, but the Rat held him firmly down.",
     "From The Wind in the Willows, a novel by Kenneth Grahame, 1908. The animals are at supper in the Badger's kitchen.",
     "As used in the text, what does the word 'commanded' most nearly mean?",
     "inspired",
     [("ordered", "The Badger gives no order; the others are silent because they respect him."),
      ("overlooked", "The silence at the table shows that the respect was felt, not missed."),
      ("imitated", "Nobody is copying the Badger or his 'solid qualities'.")],
     "The Badger's 'solid qualities' made the others respect him so much that no one spoke: they inspired respect."),
    ("words_in_context", "easy", "Small Pieces of Butter",
     "Small pieces of butter grieve others. They cannot attend to conversation because of the annoyance "
     "occasioned by the habit which some people have of invariably taking more butter than they want. Have you "
     "not seen the anxious look (almost mesmeric) which such persons fix on the article? They would feel it a "
     "relief if they might bury it out of their sight by popping it into their own mouths and swallowing it "
     "down; and they are really made happy if the person on whose plate it lies unused suddenly breaks off a "
     "piece of toast (which he does not want at all) and eats up his butter. They think that this is not "
     "waste.",
     "From Cranford, a novel by Elizabeth Gaskell, 1853. The narrator is describing people's private economies.",
     "As used in the text, what does the word 'attend' most nearly mean?",
     "pay attention",
     [("be present", "These people are already in the room; it is their minds that are elsewhere."),
      ("offer help", "They are failing to follow the conversation, not refusing to assist with it."),
      ("wait patiently", "The trouble is that the butter distracts them, not that they are kept waiting.")],
     "They cannot follow the conversation 'because of the annoyance' of watching butter go to waste."),
    ("text_structure_purpose", "easy", "Mary and the Robin",
     "She chirped, and talked, and coaxed and he hopped, and flirted his tail and twittered. It was as if he "
     "were talking. His red waistcoat was like satin and he puffed his tiny breast out and was so fine and so "
     "grand and so pretty that it was really as if he were showing her how important and like a human person a "
     "robin could be. Mistress Mary forgot that she had ever been contrary in her life when he allowed her to "
     "draw closer and closer to him, and bend down and talk and try to make something like robin sounds.",
     "From The Secret Garden, a novel by Frances Hodgson Burnett, 1911. Mary is a lonely and bad-tempered child.",
     LAST,
     "It shows the change that the robin's trust makes in Mary.",
     [("It explains why the robin had been afraid of Mary at first.", "The robin's earlier feelings are not described."),
      ("It describes the looks and habits that make the robin seem human.", "The third sentence does that."),
      ("It suggests that Mary had only been pretending to be contrary.", "She forgot that she had been contrary; nothing says that it was pretense.")],
     "When the robin lets her come near, Mary 'forgot that she had ever been contrary'."),
    ("words_in_context", "medium", "The Judge's Nephew",
     "The Judge was proud of his nephew. Niel was now nineteen, a tall, straight, deliberate boy. His features "
     "were clear-cut, his grey eyes, so dark that they looked black under his long lashes, were rather moody "
     "and challenging. The world did not seem over-bright to young people just then. His reserve, which did "
     "not come from embarrassment or vanity, but from a critical habit of mind, made him seem older than he "
     "was, and a little cold.",
     "From A Lost Lady, a novel by Willa Cather, 1923.",
     "As used in the text, what does the word 'reserve' most nearly mean?",
     "restraint",
     [("supply", "A reserve can be a stock kept for later, but here it is a manner that makes Niel seem 'a little cold'."),
      ("resentment", "The reserve comes from 'a critical habit of mind', not from a grievance."),
      ("daydreaming", "Someone with 'a critical habit of mind' is alert, not lost in dreams.")],
     "The reserve makes Niel seem older and 'a little cold': he keeps his feelings and opinions to himself."),
    ("words_in_context", "medium", "Minnie Foster",
     "Wright was close. I think maybe that's why she kept so much to herself. She didn't even belong to the "
     "Ladies Aid. I suppose she felt she couldn't do her part, and then you don't enjoy things when you feel "
     "shabby. She used to wear pretty clothes and be lively, when she was Minnie Foster, one of the town girls "
     "singing in the choir. But that—oh, that was thirty years ago.",
     "From Trifles, a play by Susan Glaspell, 1916. Mrs. Hale is looking at a skirt that belongs to her neighbor, Wright's wife.",
     "As used in the text, what does the word 'close' most nearly mean?",
     "unwilling to spend",
     [("living nearby", "That Wright lived near would not explain why his wife felt 'shabby'."),
      ("easy to talk to", "A friendly husband would not explain why his wife 'kept so much to herself'."),
      ("nearly finished", "Mrs. Hale is describing what kind of man Wright was, not something coming to an end.")],
     "Mrs. Wright 'used to wear pretty clothes' and came to feel 'shabby', so her husband was tight with money."),
    ("text_structure_purpose", "medium", "A Kindness Far Off",
     "During this discursive address Silas had continued motionless in his previous attitude, leaning his "
     "elbows on his knees, and pressing his hands against his head. Mr. Macey, not doubting that he had been "
     "listened to, paused, in the expectation of some appreciatory reply, but Marner remained silent. He had a "
     "sense that the old man meant to be good-natured and neighbourly; but the kindness fell on him as "
     "sunshine falls on the wretched—he had no heart to taste it, and felt that it was very far off him.",
     "From Silas Marner, a novel by George Eliot, 1861. A neighbor has called on Silas, a weaver whose savings have been stolen.",
     LAST,
     "It shows that Silas recognizes a kindness but cannot take comfort in it.",
     [("It reveals that Silas suspects Mr. Macey of only pretending to be kind.", "Silas 'had a sense that the old man meant to be good-natured'."),
      ("It explains why Mr. Macey had expected Silas to answer him.", "The second sentence does that: he did not doubt 'that he had been listened to'."),
      ("It suggests that Silas has begun to recover from his loss.", "He 'had no heart to taste' the kindness, so he is as low as before.")],
     "Silas senses that the old man means well, but the kindness 'was very far off him'."),
    ("text_structure_purpose", "medium", "A Five Shilling Dentist",
     "And yet my heart tells me I should—my fool of a heart. But I'll argue with my heart and bring it to "
     "reason. If I loved you a thousand times, I'll force myself to look the truth steadily in the face. After "
     "all, it's easy to be sensible: the facts are the facts. What's this place? it's not heaven: it's the "
     "Marine Hotel. What's the time? it's not eternity: it's about half past one in the afternoon. What am I? "
     "a dentist—a five shilling dentist!",
     "From You Never Can Tell, a play by George Bernard Shaw, 1898. Valentine is speaking to Gloria, whom he has just met.",
     "Which choice best describes the function of the three questions near the end of the text?",
     "They let Valentine use plain facts to argue himself out of a feeling.",
     [("They show that Valentine has lost track of the place and the time.", "He answers each question at once and exactly."),
      ("They press Gloria to say whether she returns Valentine's love.", "He asks about the place, the time, and himself, and he supplies the answers."),
      ("They invite Gloria to admire what Valentine has achieved in his work.", "'A five shilling dentist' is meant to make him sound ordinary.")],
     "He has promised to 'argue with my heart', and the hotel, the hour, and his trade are his arguments."),
    ("words_in_context", "hard", "The Solitude Awaiting Her",
     "She was then passing, as she thought, through the novitiate of her pain; preparing, in a hundred "
     "experimental ways, for the solitude awaiting her when Evelina left. It was true that it would be a "
     "tempered loneliness. They would not be far apart. Evelina would \"run in\" daily from the clock-maker's; "
     "they would doubtless take supper with her on Sundays. But already Ann Eliza guessed with what growing "
     "perfunctoriness her sister would fulfill these obligations; she even foresaw the day when, to get news "
     "of Evelina, she should have to lock the shop at nightfall and go herself to Mr. Ramy's door.",
     "From Bunner Sisters, a short novel by Edith Wharton, 1916. Ann Eliza's sister, Evelina, is soon to marry Mr. Ramy, a clockmaker.",
     "As used in the text, what does the word 'tempered' most nearly mean?",
     "made less severe",
     [("made stronger", "Steel is tempered to strengthen it, but visits from Evelina would make the loneliness weaker."),
      ("put off until later", "The loneliness begins when Evelina leaves; the visits ease it but do not delay it."),
      ("mixed with anger", "Ann Eliza expects pain and solitude, and the next sentences describe visits, not a quarrel.")],
     "'They would not be far apart', and Evelina would visit, so the loneliness would be softened."),
    ("text_structure_purpose", "hard", "Hyla Brook",
     "By June our brook's run out of song and speed.\n"
     "Sought for much after that, it will be found\n"
     "Either to have gone groping underground\n"
     "(And taken with it all the Hyla breed\n"
     "That shouted in the mist a month ago,\n"
     "Like ghost of sleigh-bells in a ghost of snow)—\n"
     "Or flourished and come up in jewel-weed,\n"
     "Weak foliage that is blown upon and bent\n"
     "Even against the way its waters went.\n"
     "Its bed is left a faded paper sheet\n"
     "Of dead leaves stuck together by the heat—\n"
     "A brook to none but who remember long.\n"
     "This as it will be seen is other far\n"
     "Than with brooks taken otherwhere in song.\n"
     "We love the things we love for what they are.",
     "'Hyla Brook' by Robert Frost, from Mountain Interval, 1916. A hyla is a small tree frog.",
     STRUCTURE,
     "It traces what becomes of a brook, sets it apart from the brooks of poetry, and affirms a way of loving.",
     [("It describes a brook in spring, laments its loss in summer, and looks forward to the time when it will return.", "The poem does not look ahead to the brook's return; it ends by accepting the brook as it is."),
      ("It compares two brooks, prefers the one praised in songs, and gives reasons for the choice.", "The speaker says that this brook is unlike those 'taken otherwhere in song', and loves it all the same."),
      ("It recalls a brook, finds it changed, and concludes that memory is not to be trusted.", "The brook is one for those 'who remember long'; memory is not blamed.")],
     "Most of the poem follows the brook in June; then come the brooks 'taken otherwhere in song', and then 'We love the things we love for what they are.'"),
    ("text_structure_purpose", "hard", "The Debt",
     "This is the debt I pay\n"
     "Just for one riotous day,\n"
     "Years of regret and grief,\n"
     "Sorrow without relief.\n"
     "\n"
     "Pay it I will to the end—\n"
     "Until the grave, my friend,\n"
     "Gives me a true release—\n"
     "Gives me the clasp of peace.\n"
     "\n"
     "Slight was the thing I bought,\n"
     "Small was the debt I thought,\n"
     "Poor was the loan at best—\n"
     "God! but the interest!",
     "'The Debt' by Paul Laurence Dunbar, from Lyrics of Love and Laughter, 1903.",
     PURPOSE,
     "To present long regret as the price of a brief pleasure",
     [("To warn that borrowing even a little money can lead to ruin", "The 'debt' and the 'loan' are figures of speech; what is paid is 'regret and grief'."),
      ("To celebrate a single day that was worth all that it cost", "The last line cries out at how much more was paid than the day was worth."),
      ("To thank a friend whose loyalty has made a hard life easier", "'My friend' is only the person addressed; relief is to come from the grave.")],
     "'Years of regret and grief' are owed for 'one riotous day', and the 'interest' far outweighs the loan."),
]
