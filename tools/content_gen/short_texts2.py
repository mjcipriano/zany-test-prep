"""A second batch of single-question short texts for the SAT suite (see short_texts.py),
with one form the first batch lacked: two short texts and a question about how they
relate, in the stem the test uses ("Based on the texts, how would ... respond to ...?").

The same rules apply: written for the app, nothing taken from a real test; the right
answer first in each tuple; a note for every wrong answer; facts about the real world kept
to well-established ones and written from general knowledge; researchers, critics and
characters are invented. Several items are short scenes of original fiction, so that
literary prose is asked about as well as verse.

``SCREENS`` holds one extra lesson screen for each of three skills, naming the forms these
questions take. The builder adds them to SAT-suite lessons only; the ACT uses the same
cards and does not have these forms.
"""
from __future__ import annotations

from .short_texts import MAIN, PURPOSE, STRUCTURE, SUPPORT, WEAKEN

SECOND = "Which choice best describes the function of the second sentence in the text as a whole?"
LAST = "Which choice best describes the function of the last sentence in the text as a whole?"

# (tier, title, text with a blank, right word, [(wrong word, why it fails)], explanation)
WORDS = [
    ("easy", "The Ice Harvest",
     "Before electric refrigeration, ice was a crop. Each winter, crews cut blocks from frozen ponds in New England, "
     "packed them in sawdust, and shipped them as far as India. The sawdust was ______: it slowed melting so well "
     "that much of a cargo could survive months at sea.",
     "essential",
     [("useless", "Sawdust that kept a cargo frozen for months was doing its job."),
      ("fragrant", "The clause after the colon concerns melting, not smell."),
      ("costly", "Nothing is said about what the sawdust cost.")],
     "Without sawdust to slow the melting, the ice could not have survived the voyage: it was essential."),
    ("easy", "Night Market",
     "Every Friday the parking lot behind the old cannery becomes a night market. By dusk the air is ______ with the "
     "smells of grilled corn, frying dough, and charcoal, and regular visitors like to say that they could find the "
     "place with their eyes closed.",
     "thick",
     [("empty", "Visitors could find the market by smell alone, so the air is full of smells."),
      ("silent", "The sentence is about smells; 'silent' describes sound."),
      ("bright", "The sentence is about smells; 'bright' describes light.")],
     "Air so full of smells that people could follow them is 'thick' with those smells."),
    ("easy", "Loanwords",
     "English has never been shy about taking words from other languages. 'Piano' came from Italian, 'kindergarten' "
     "from German, and 'pajamas' from Hindi and Urdu. Linguists call such words loanwords, though the name is "
     "misleading: a language that ______ a word rarely gives it back.",
     "borrows",
     [("invents", "The examples are words that came from other languages, not words made up in English."),
      ("forgets", "The words named are still in use; nothing has been forgotten."),
      ("translates", "The words were taken over as they were, not turned into English ones.")],
     "A 'loan' implies return, and the joke depends on the matching verb: a language that borrows a word keeps it."),
    ("easy", "Frozen Frogs",
     "Wood frogs in Alaska spend the winter frozen: their hearts stop, and as much as two-thirds of the water in "
     "their bodies turns to ice. When spring comes they thaw and hop away, apparently ______ by months that would "
     "kill almost any other animal with a backbone.",
     "unharmed",
     [("destroyed", "The frogs thaw and hop away, so the cold has not destroyed them."),
      ("warmed", "Months of being frozen do not warm an animal."),
      ("frightened", "Nothing in the text concerns fear; the point is that the frogs survive.")],
     "The frogs survive what would kill other animals and simply hop away: they are unharmed."),
    ("easy", "The Understudy",
     "For six weeks Delia had been the understudy, learning every line of a part she never expected to play. When "
     "the lead lost her voice an hour before the curtain, the director did not hesitate. Delia's preparation, which "
     "had seemed ______ all autumn, was suddenly the only thing standing between the company and a canceled show.",
     "pointless",
     [("indispensable", "'Suddenly' marks a change: until that night the preparation had not seemed needed."),
      ("careless", "Delia learned every line, which is the opposite of careless."),
      ("public", "Nothing suggests that her preparation was done in view of others.")],
     "She never expected to play the part, so the work had seemed to have no use until the night it was needed."),
    ("easy", "Counting Rings",
     "A tree adds one ring of wood each year, wide in wet years and narrow in dry ones. Because trees in the same "
     "region ______ the same weather, the pattern of wide and narrow rings in one tree can be matched against the "
     "pattern in another, even in a beam cut centuries ago.",
     "experience",
     [("predict", "Rings record the weather of past years; they do not foretell it."),
      ("escape", "The rings show that the weather affects every tree in the region."),
      ("cause", "Trees do not make the weather; their rings respond to it.")],
     "Trees in one region live through the same wet and dry years, so their ring patterns match."),

    ("medium", "Salt Roads",
     "In the ancient Mediterranean, salt was valuable enough that roads were built to carry it; Rome's Via Salaria, "
     "the 'salt road,' is one. Its importance was not a matter of taste alone. Before refrigeration, salting was "
     "one of the most ______ means of keeping meat and fish from spoiling, and a city's food supply depended on it.",
     "reliable",
     [("decorative", "Keeping food from spoiling is a practical use, not an ornament."),
      ("recent", "The text concerns the ancient world, long before refrigeration."),
      ("wasteful", "A method on which a city's food supply depended is being praised, not faulted.")],
     "A city could depend on salting to preserve its food, so the method was reliable."),
    ("medium", "First Drafts",
     "The novelist Ines Marchetti keeps every draft of her books, and scholars who compare them find the early "
     "versions surprisingly ______: scenes that take a paragraph in the published novel may run for pages in the "
     "first draft, crowded with detail that she later cut.",
     "expansive",
     [("concise", "Scenes that run for pages are the opposite of concise."),
      ("accurate", "The example concerns how long the scenes are, not whether they are correct."),
      ("predictable", "The example concerns length, not whether a reader can guess what will happen.")],
     "Scenes that run for pages and are crowded with detail make the early drafts expansive."),
    ("medium", "Deep Light",
     "Sunlight fades quickly in seawater, and below a few hundred meters the ocean is dark. Yet the darkness is "
     "not ______: many of the animals that live there make their own light, flashing it to find mates, to lure "
     "prey, or to startle predators.",
     "absolute",
     [("natural", "Whether the darkness is natural is not at issue; the animals' light is natural too."),
      ("harmless", "The clause after the colon is about light, not about danger."),
      ("lasting", "The animals' flashes interrupt the dark; they do not show that it will end.")],
     "'Yet' sets up a limit on 'dark': the animals' own light means the darkness is not complete."),
    ("medium", "Six Questions",
     "When the United States took its first census, in 1790, the count was made by federal marshals, and the "
     "results were ______ by modern standards: the form asked only six questions, and some "
     "leaders, the president among them, believed that many residents had been missed.",
     "crude",
     [("lavish", "A form with six questions is the opposite of lavish."),
      ("secret", "Nothing suggests that the results were hidden."),
      ("prompt", "The examples concern how rough the count was, not how quickly it was made.")],
     "Few questions and missed residents make the count rough and incomplete: crude."),
    ("medium", "Echo Maps",
     "Bats that hunt at night send out high-pitched calls and listen for the echoes. The delay before an echo "
     "returns tells the bat how far away an object is, and tiny shifts in the echo's pitch ______ whether the "
     "object is moving toward the bat or away from it. A moth cannot hide in the dark from a hunter that sees with "
     "sound.",
     "reveal",
     [("disguise", "The shifts give the bat information; they do not hide it."),
      ("exaggerate", "Nothing is overstated; the shifts simply show the direction of movement."),
      ("postpone", "A shift in pitch does not put anything off until later.")],
     "Like the delay, the shift in pitch tells the bat something: it reveals the direction of movement."),
    ("medium", "Paper Towns",
     "Mapmakers once protected their work with deliberate errors: a street that did not exist, or a town with an "
     "invented name. If the same error turned up on a rival's map, the copying was hard to ______. One such "
     "invented place, Agloe, New York, later appeared on another company's map.",
     "dispute",
     [("detect", "The planted error makes copying easy to detect, not hard."),
      ("repeat", "The sentence concerns showing that copying took place, not doing it again."),
      ("encourage", "A trap for copyists is not meant to urge anyone to copy.")],
     "An invented town on a rival's map could only have been copied, so the rival could hardly argue otherwise."),

    ("hard", "Heat as a Fluid",
     "Historians of science caution against treating discarded theories as mere mistakes. The idea that heat was a "
     "weightless fluid, for instance, was not ______; it explained why hot objects warm cool ones, and it guided "
     "decades of fruitful experiments before the evidence turned against it.",
     "arbitrary",
     [("provisional", "The theory was later given up, so it was provisional."),
      ("influential", "A theory that guided decades of experiments was influential."),
      ("coherent", "A theory that explained what was observed was coherent.")],
     "The theory had reasons behind it: it explained observations and guided work. It was not arbitrary."),
    ("hard", "Quiet Reforms",
     "Accounts of the city's school reforms usually credit the mayor, whose speeches drew the headlines. The archives "
     "suggest a less ______ story: the changes were drafted over several years by a committee of teachers whose "
     "names appeared in no newspaper.",
     "glamorous",
     [("plausible", "The archives make the committee's story more believable, not less."),
      ("obscure", "A story about teachers whom no newspaper named is more obscure, not less."),
      ("collaborative", "Work done by a committee is more collaborative than one mayor's, not less.")],
     "Years of committee work by unnamed teachers is a duller story than a mayor's speeches: less glamorous."),
    ("hard", "The Reluctant Host",
     "Mr. Abernathy greeted his guests with every outward sign of welcome, taking their coats and pressing tea upon "
     "them. Yet his hospitality was ______: his eyes kept drifting to the clock on the mantel, and he answered each "
     "remark a moment too late, like a man listening for a train.",
     "perfunctory",
     [("effusive", "'Yet' signals that the welcome fell short; an effusive host would not be watching the clock."),
      ("belligerent", "He is distracted, not hostile."),
      ("spontaneous", "A host going through the motions is the opposite of spontaneous.")],
     "He performs the gestures of welcome while his attention is elsewhere: the hospitality is perfunctory."),
    ("hard", "Coral Records",
     "Like trees, some corals lay down yearly bands as they grow, and the chemistry of each band holds clues to the "
     "climate in which it formed. Such records are valuable because they are ______: a single core can give an "
     "unbroken, year-by-year account of the past.",
     "continuous",
     [("speculative", "The bands are a physical record that can be measured."),
      ("redundant", "A year-by-year account of the past adds information; it does not repeat what is already known."),
      ("fleeting", "A record that survives in the coral, band after band, is the opposite of fleeting.")],
     "'Unbroken' after the colon restates the word in the blank: the record is continuous."),
    ("hard", "A Merchant's Letters",
     "The letters of the merchant Tomás Reyes were long read as a plain record of prices and cargoes. A recent study "
     "argues that their dry tone was ______: writing at a time when mail was routinely opened by officials, Reyes "
     "had every reason to keep his opinions out of his correspondence.",
     "calculated",
     [("accidental", "The study gives Reyes a reason for the tone, so it was not an accident."),
      ("ornamental", "A dry record of prices is the opposite of ornament."),
      ("careless", "A tone chosen with officials in mind is deliberate, not careless.")],
     "Reyes had a reason to write dryly, so the tone was chosen on purpose: calculated."),
    ("hard", "Rules of Thumb",
     "Psychologists once treated mental shortcuts mainly as sources of error. More recent work is less ______: in "
     "situations where time and information are scarce, a simple rule such as 'choose the option you recognize' can "
     "match or beat a careful calculation.",
     "dismissive",
     [("enthusiastic", "The recent work thinks better of shortcuts, so it is more enthusiastic, not less."),
      ("rigorous", "Nothing suggests that the recent work is done with less care."),
      ("tolerant", "The recent work accepts shortcuts more readily, so it is more tolerant, not less.")],
     "The earlier view wrote shortcuts off as error; work that finds them useful is less dismissive."),
]

# (tier, title, text ending in a blank, right completion, [(wrong, why)], explanation)
COMPLETIONS = [
    ("easy", "Two Bus Routes",
     "A city ran two bus routes between the same two neighborhoods. Route A was faster, but only Route B stopped at "
     "the hospital. When the city canceled Route B to save money, ridership on Route A barely rose. Most of Route "
     "B's riders, it seems, ______",
     "had wanted the hospital stop, which Route A could not offer them.",
     [("moved over to Route A within days of losing their own route.", "Ridership on Route A barely rose, so few riders moved over."),
      ("had cared more about a quick trip than about where the bus stopped.", "Riders who wanted speed would already have been taking Route A."),
      ("would have ridden Route A all along if it had cost them less.", "The text says nothing about fares.")],
     "The riders did not switch to the route between the same neighborhoods, so the hospital stop was what they needed."),
    ("medium", "Shadow Sticks",
     "At noon on the same day, a vertical stick in one city casts no shadow, while a stick of the same height in a "
     "city far to the north casts a short one. The sun's rays arrive nearly parallel at both places. The difference "
     "between the shadows therefore suggests that ______",
     "the ground at the two cities lies at different angles to the sun.",
     [("the sun is a good deal closer to the northern city than to the southern one.", "Parallel rays from a distant sun rule out a difference in distance."),
      ("the two sticks, though alike, were measured at different hours of the day.", "Both shadows were observed at noon on the same day."),
      ("shadows grow shorter the farther north a stick is placed.", "The northern stick has the longer shadow, not the shorter.")],
     "Parallel rays can strike two upright sticks differently only if the ground beneath them is tilted differently, as on a curved surface."),
    ("easy", "Library Hours",
     "A town library extended its hours into the evening and expected more visitors. The total number of visits "
     "did not change, but the busiest hour moved from four in the afternoon to seven in the evening. The longer "
     "hours seem to have ______",
     "changed when people came rather than how many came.",
     [("brought in a large number of people who had never visited.", "Total visits did not change."),
      ("persuaded most regular visitors to stop using the library.", "Total visits did not fall."),
      ("made the afternoon busier than it had ever been before.", "The busiest hour moved away from the afternoon.")],
     "The same number of visits at a later hour means the timing shifted and the total did not."),
    ("easy", "Night Flowers",
     "A certain desert cactus opens its flowers only at night and closes them by the middle of the morning. The "
     "flowers are pale and strongly scented, and they offer no bright color. The animals that pollinate this cactus "
     "are therefore most likely ______",
     "ones that are active after dark and find flowers by smell.",
     [("bees that visit by day and are drawn to vivid petals.", "The flowers are closed for most of the day and are not vivid."),
      ("birds that feed at noon, when the desert is hottest.", "The flowers have closed by the middle of the morning."),
      ("insects that have no sense of smell and find flowers only by sight.", "Pale flowers open in the dark are hard to see; scent is what they offer.")],
     "Flowers open at night, pale and scented, suit visitors that come in the dark and follow scent."),

    ("easy", "Shorter Letters",
     "A researcher counted the words in letters written by one family across the nineteenth century. The letters "
     "grew shorter after the family moved near a railway that brought mail every day. Since the family's news did "
     "not become any less plentiful, the researcher concluded that ______",
     "they wrote more often once mail was frequent, putting less in each letter.",
     [("the family had less to say to one another after the move.", "The text says their news was no less plentiful."),
      ("paper became too costly for the family to write at length.", "Nothing in the text concerns the price of paper."),
      ("railway mail limited the length of any letter it carried.", "No such limit is mentioned.")],
     "The same amount of news in shorter letters, with daily mail, points to more letters with less in each."),
    ("medium", "Fossil Pollen",
     "Pollen grains survive for thousands of years in lake mud, and each kind of plant makes a distinctive grain. In "
     "one lake, the deep layers of mud hold mostly spruce pollen, while the layers near the top hold mostly oak "
     "pollen. Spruce favors cold climates and oak mild ones. The mud therefore indicates that ______",
     "the region around the lake grew warmer as the centuries passed.",
     [("spruce trees have recently replaced the oaks near the lake.", "Spruce pollen is in the deep, older layers; oak came later."),
      ("the lake is far older than the forests that surround it.", "The pollen tells which trees grew nearby, not the age of the lake."),
      ("the climate around the lake was milder long ago than it is today.", "The older layers hold the cold-climate tree.")],
     "Deeper mud is older. Cold-climate pollen below and mild-climate pollen above means the region warmed."),
    ("medium", "The Hedge",
     "For forty years Mrs. Okonjo had measured her neighbors by their hedges. A ragged hedge meant a careless "
     "household; a clipped one, a sound one. So when the new family next door let theirs grow wild and then, in the "
     "same month, nursed her through a fever without being asked, she found that ______",
     "her old way of judging people no longer fit what she had seen.",
     [("her neighbors had finally learned to keep a proper hedge.", "The family let the hedge grow wild."),
      ("a careless household could never be trusted in a real emergency.", "The family with the ragged hedge is the one that helped her."),
      ("she had been right all along about the family next door.", "By her rule a ragged hedge meant a careless household, and this one was kind.")],
     "A ragged hedge and an act of care together contradict her rule, so the rule fails her."),
    ("medium", "Island Words",
     "On a remote island settled three centuries ago, people still use words that vanished long ago from the "
     "speech of the mainland towns their ancestors left. Linguists do not think that the islanders revived these "
     "words. More probably, ______",
     "the words stayed in use on the island while they died out elsewhere.",
     [("the islanders invented the words themselves some time after they had settled there.", "The words were once used on the mainland, so they are older than the settlement."),
      ("mainland speakers borrowed the words from visiting islanders.", "The words vanished from the mainland; they were not taken up there."),
      ("the words were brought to the island by recent arrivals.", "The words vanished from the mainland long ago, so recent arrivals would not know them.")],
     "If the words were not revived, they were never lost on the island: the settlers brought them and kept them."),

    ("hard", "The Hard Typeface",
     "In an experiment, proofreaders caught more errors in texts printed in an unfamiliar, slightly hard-to-read "
     "typeface than in the same texts set in a familiar one. They also read the unfamiliar typeface more slowly. "
     "Before concluding that the typeface itself sharpened attention, the researchers would need to rule out the "
     "possibility that ______",
     "extra time on each line, not the typeface, exposed the errors.",
     [("the readers found the unfamiliar typeface less pleasant to look at than the familiar one.", "Whether the readers liked the typeface does not offer another cause for catching errors."),
      ("the texts set in the two typefaces contained exactly the same errors.", "That is how the experiment was designed; it is not a rival explanation."),
      ("familiar typefaces appear in far more books than unfamiliar ones do.", "How common a typeface is does not explain the difference found in the experiment.")],
     "The readers were slower as well as more accurate, so the extra time is a second possible cause."),
    ("hard", "Ships' Logs",
     "Historians of climate use old ships' logbooks, in which officers recorded the wind several times a day. A "
     "critic objects that officers of different navies described the wind in different terms. But within "
     "each navy the officers kept to a small set of terms, and by comparing thousands of entries historians have "
     "worked out how strong a wind each term stood for. The differences between navies are therefore ______",
     "a difficulty that can be removed by translating each navy's terms into a common scale.",
     [("proof that logbooks of this kind cannot be used to study the climate of the past.", "The strength behind each term is now known, so the objection does not rule the logbooks out."),
      ("evidence that the winds were stronger in the waters where some navies sailed.", "The differences are in vocabulary, not in the winds."),
      ("a sign that officers recorded the wind far less often than is believed.", "The objection concerns the terms used, not how often entries were made.")],
     "Because each navy's terms were few and their meanings are known, they can be converted and compared."),
    ("hard", "The Broadside",
     "Two scholars, working separately, each dated an unsigned broadside by its typeface, and each concluded that it "
     "was printed in the 1640s. A third scholar notes that printers often went on using old type for decades. If "
     "she is right, the agreement between the first two scholars ______",
     "shows only that they used the same method, not that the date is correct.",
     [("proves that the broadside could not have been printed any later than the 1640s.", "If old type stayed in use, a later printing is possible."),
      ("suggests that one of them must have copied the other's conclusion.", "They worked separately; the same method explains the same result."),
      ("makes it likely that the broadside was printed in more than one city.", "Nothing in the text bears on where the broadside was printed.")],
     "Two people using one flawed method will agree whether or not the answer is right."),
    ("hard", "Season Tickets",
     "A theater sold season tickets at full price to some buyers and, by lottery, at a discount to others. All had "
     "the same seats for the same plays. Over the season, those who had paid full price attended more performances. "
     "Because the two groups differed only in what they had paid, the result suggests that ______",
     "the more people pay for something, the more they feel obliged to use it.",
     [("discounts attract the kind of buyer who enjoys the theater more than other buyers do.", "A lottery decided who paid less, so the groups did not differ in taste; and the discounted group attended less."),
      ("people who attend many plays are willing to pay more for tickets.", "The price was set by lottery, not by the buyers' willingness to pay."),
      ("the plays early in the season were better than the later ones.", "Both groups had tickets to the same plays.")],
     "Only the price differed, and those who paid more went more often: paying more made them use the tickets."),
]

# (tier, title, text, question, right finding, [(wrong, why)], explanation)
EVIDENCE = [
    ("easy", "Painted Crosswalks",
     "A city painted some of its crosswalks in bright patterns designed by local artists. Traffic engineer Dalia "
     "Whitcombe claims that the painted crosswalks make drivers more likely to stop for people on foot.",
     SUPPORT.format(whose="Whitcombe's claim"),
     "Drivers stopped for pedestrians more often at the painted crosswalks than at similar unpainted ones nearby.",
     [("Most residents who answered a city survey said that they liked the look of the painted crosswalks.", "Liking the look of a crosswalk is not the same as stopping at it."),
      ("The painted crosswalks cost the city less to maintain than its engineers had expected.", "Cost has no bearing on whether drivers stop."),
      ("More people walked downtown in the year after the crosswalks were painted than had done so in the year before it.", "The claim is about what drivers do, not about how many people walk.")],
     "The claim predicts more stopping at painted crosswalks than at comparable plain ones."),
    ("easy", "Homework Club",
     "Students who attend a school's after-school homework club earn higher grades than students who do not. The "
     "club's organizer argues that attending the club raises students' grades.",
     WEAKEN.format(whose="the organizer's argument"),
     "Students who joined the club already had higher grades than their classmates before they attended a single session.",
     [("The club meets in the school library on three afternoons a week, from the last bell until five o'clock.", "When and where the club meets does not bear on its effect."),
      ("Students in the club say that they finish their homework sooner than they did before joining.", "If anything, this fits the organizer's argument."),
      ("Some students who have never attended the club also earn high grades.", "The argument is about the club's effect on those who attend; other good students do not count against it.")],
     "If the members had higher grades before joining, the club need not be the cause of the difference."),
    ("easy", "Garden Snails",
     "Piotr Halvorsen, a gardener and amateur naturalist, suspects that the snails in his garden find their way "
     "back to it by following their own slime trails.",
     SUPPORT.format(whose="Halvorsen's idea"),
     "Snails moved a short distance returned to the garden far less often when the trails behind them were washed away.",
     [("Snails in the garden are most active on damp nights.", "When snails are active says nothing about how they find their way."),
      ("Snails moved a short distance returned to the garden just as often whether or not the trails behind them had been washed away.", "This would count against the idea: the trails would make no difference."),
      ("The garden's snails eat lettuce more readily than they eat kale.", "What the snails eat has no bearing on how they return.")],
     "If the trails guide the snails, removing the trails should keep many of them from returning."),
    ("easy", "A Later Bell",
     "A high school moved the start of its first class from 7:30 to 8:30. The superintendent claims that the later "
     "start has given students more sleep.",
     WEAKEN.format(whose="the superintendent's claim"),
     "Students now go to bed about an hour later than they did under the old schedule.",
     [("Fewer students arrive late to their first class than did before the change was made.", "Arriving on time does not show how long students slept."),
      ("Teachers report that students are more alert in morning classes than they used to be.", "More alert students would fit the claim."),
      ("The school's buses now travel the same roads at a much busier time of the morning.", "Traffic has no bearing on how long students sleep.")],
     "If bedtimes moved an hour later too, the later start has not added any sleep."),

    ("medium", "The Hilltop Village",
     "Archaeologist Noor Vandersee argues that a ruined hilltop village was abandoned gradually, over a generation "
     "or more, rather than all at once in a single emergency.",
     SUPPORT.format(whose="Vandersee's argument"),
     "Houses had been emptied of tools, and some were taken apart for timber while others were still lived in.",
     [("Cooking pots were found still sitting on the hearths, and stored grain had been left behind in sealed jars.", "Goods left where they were used suggest that people left in a hurry."),
      ("The village stood on a steep hill that could be reached from the valley by only one narrow path.", "How the village was reached does not show how it was left."),
      ("Pottery in the village closely resembles pottery made in the valley below during the same period.", "Similar pottery shows contact, not how the village was left.")],
     "People who pack their tools, and who reuse the timber of empty houses while neighbors stay, are leaving over time."),
    ("medium", "Loud Restaurants",
     "A restaurant critic claims that restaurants have grown louder over the past thirty years because their owners "
     "now prefer hard surfaces such as concrete and bare wood, which reflect sound.",
     WEAKEN.format(whose="the critic's explanation"),
     "Restaurants that kept their carpets and curtains have grown just as loud as those that removed them.",
     [("Diners in loud restaurants tend to order less and to finish their meals more quickly than diners in quiet ones do.", "What noise does to diners does not bear on what causes the noise."),
      ("Concrete floors are cheaper to clean, and last longer, than carpeted ones.", "This explains why owners choose hard surfaces; it does not question their effect."),
      ("Many of the loudest restaurants in the critic's survey opened within the past ten years.", "Newer restaurants being loud fits the critic's account.")],
     "If rooms with soft surfaces are just as loud, hard surfaces cannot be the reason."),
    ("medium", "Chess Memory",
     "Psychologist Ansel Durojaiye holds that expert chess players remember board positions well not because their "
     "memories are better in general but because they recognize familiar patterns of pieces.",
     SUPPORT.format(whose="Durojaiye's view"),
     "Experts recall positions from real games far better than beginners do, but not pieces placed at random.",
     [("Experts recall positions from real games, and also pieces placed at random, far better than beginners do.", "An advantage even with random pieces would point to better memory in general."),
      ("Experts spend many more hours each week studying chess than beginners do.", "Hours of study do not show which kind of memory the experts have."),
      ("Beginners who study for a year recall positions better than they did at the start.", "Improvement with study fits either account.")],
     "Random arrangements contain no familiar patterns. If the experts' advantage disappears there, patterns are what they remember."),
    ("medium", "The Bridge Toll",
     "After a toll was introduced on a city's main bridge, the number of cars crossing it each day fell by a fifth. "
     "A council member concludes that the toll has reduced the number of car trips made in the city.",
     WEAKEN.format(whose="the council member's conclusion"),
     "Daily traffic on the city's two untolled bridges rose by about the number of cars that the main bridge lost.",
     [("Revenue from the toll in its first year was higher than the council had forecast.", "Revenue does not show whether drivers gave up trips or took another route."),
      ("The number of people crossing the main bridge by bus rose after the toll was introduced.", "More bus riders would fit the conclusion that some car trips ended."),
      ("The toll is charged only on weekdays, between six in the morning and seven in the evening.", "The hours of the toll do not show where the missing cars went.")],
     "If the cars simply moved to other bridges, the trips were rerouted, not reduced."),

    ("hard", "Painted Chambers",
     "Some researchers propose that the people who painted certain ancient caves chose where to paint for the sake "
     "of sound: they favored the places where the cave echoes most strongly.",
     SUPPORT.format(whose="the researchers' proposal"),
     "The paintings are densest in the chambers with the strongest echoes, even where the walls there are rough.",
     [("The paintings are most numerous on the smooth walls near the cave entrances, which daylight reaches for part of the day.", "This points to light and a good surface, not to sound."),
      ("Paintings in caves hundreds of miles apart show many of the same animals.", "What was painted does not show why a place was chosen."),
      ("Chambers with strong echoes occur in most large caves, whether or not the caves were painted.", "That echoing chambers are common does not show that painters sought them out.")],
     "Paintings concentrated where echoes are strongest, in spite of poor walls, are what the proposal predicts."),
    ("hard", "Wide Mesh",
     "To protect a fish population, regulators required nets with a wider mesh, which let small, young fish escape. "
     "Biologist Ilse Brandvold warns that the rule may backfire: by removing only large fish, it could favor fish "
     "that mature while still small, shrinking the population's average size over generations.",
     WEAKEN.format(whose="Brandvold's warning"),
     "Where such nets have been required for fifty years, fish mature at the same size as before.",
     [("Large fish produce many times more eggs in a season than small fish of the same species do.", "This makes the loss of large fish costly, which does not count against the warning."),
      ("Fishing crews report that the wide-mesh nets are heavier and harder to haul in than the old ones.", "How hard the nets are to use does not bear on the fish."),
      ("In a heavily fished lake where wide-mesh nets are used, the size at which fish mature has fallen steadily.", "This is what the warning predicts.")],
     "The warning predicts earlier, smaller maturity over generations; fifty years with no change counts against it."),
    ("hard", "The Roadside Hoard",
     "Historian Rafael Quintero-Hale argues that a hoard of coins found buried near an old road was hidden by a "
     "traveling merchant rather than by someone who lived nearby.",
     SUPPORT.format(whose="Quintero-Hale's argument"),
     "The hoard contains coins minted in a dozen distant cities that lie along a single trade route.",
     [("The hoard was buried in a clay jar of a kind made only in the nearest village.", "A local jar points, if anywhere, to a local owner."),
      ("Nearly all of the coins were minted in the town nearest the place where the hoard was found buried.", "Local coins are what a resident would hold."),
      ("The coins in the hoard are worn, as if they had passed through many hands before being buried.", "Worn coins could belong to a merchant or to a resident.")],
     "Coins gathered city by city along one route are what a person traveling that route would collect."),
    ("hard", "The Poetry Table",
     "A chain of bookstores moved its poetry section from the back of each store to a table by the entrance, and "
     "its sales of poetry rose by a third that season. The chain's manager credits the new location.",
     WEAKEN.format(whose="the manager's explanation"),
     "Poetry sales rose by a similar amount that season at rival stores that had not moved their poetry sections.",
     [("Customers at the chain's stores spent no more time browsing than they had before.", "Time spent browsing does not show why poetry sold better."),
      ("The table by the entrance had previously displayed cookbooks, whose sales fell after the move.", "If the table's old occupants sold less once they left it, location seems to matter."),
      ("Poetry sales rose most at the chain's stores with the heaviest foot traffic past the entrance.", "This is what the manager's explanation predicts.")],
     "If poetry sold better everywhere, with or without a move, something other than the table explains the rise."),
]

# (skill, tier, title, text, question, right, [(wrong, why)], explanation)
IDEAS = [
    ("main_idea", "easy", "The Ferry Clerk",
     "Every morning Odile sold tickets for the first ferry, and every morning the same old man asked her whether "
     "the crossing would be rough. She had no way of knowing, and at first she said so. Later she understood that "
     "he was not asking about the sea. Now she looks at the sky, considers, and tells him, 'A little, at the start. "
     "Then calm.' He nods and boards.",
     MAIN,
     "Odile learns that the man wants reassurance, not a forecast, and gives it.",
     [("Odile becomes skilled, over many mornings, at predicting the weather on the crossing.", "She has no way of knowing the weather; her answer is meant to comfort."),
      ("The old man is afraid of the ferry and finally refuses to board it.", "He nods and boards."),
      ("Odile grows tired of answering a question she cannot answer.", "She comes to understand the question and answers it kindly.")],
     "The turn is 'he was not asking about the sea': she sees what he needs and supplies it."),
    ("main_idea", "easy", "Dust from Afar",
     "The soil of the Amazon rainforest is poor in phosphorus, a nutrient that plants need, and heavy rain washes "
     "more of it away every year. Much of the loss is made up from an unlikely source. Winds lift dust from the "
     "Sahara, carry it across the Atlantic, and drop it on the forest, and that dust is rich in phosphorus.",
     MAIN,
     "Dust blown from the Sahara helps replace a nutrient that the Amazon loses.",
     [("Heavy rain in the Amazon carries phosphorus across the Atlantic.", "Rain washes the nutrient away; wind carries the dust that replaces it."),
      ("The Sahara was once a forest as rich in plant life as the Amazon is today.", "The text says nothing about the Sahara's past."),
      ("Plants in the Amazon need less phosphorus than plants that grow in other forests.", "The text says the plants need the nutrient and the soil is poor in it.")],
     "The text states a loss and then its unlikely remedy: phosphorus-rich dust from the Sahara."),
    ("structure", "easy", "Why Onions Sting",
     "Cutting an onion makes people cry, but the onion's juice is not what stings. Slicing breaks the onion's cells "
     "and lets two substances that were stored apart mix. The mixture gives off a gas. When that gas reaches the "
     "eye, it irritates the nerves there, and the eye makes tears to wash it away.",
     STRUCTURE,
     "It names a familiar effect and then traces, step by step, how it comes about.",
     [("It describes a problem and then compares several ways of solving it.", "No solutions are offered."),
      ("It states a popular belief and then gives evidence that the belief is true.", "The text sets a belief aside rather than confirming it."),
      ("It tells a personal story and then draws a general lesson from it.", "There is no story and no lesson, only an explanation.")],
     "After the first sentence, each sentence gives the next step from the cut to the tears."),
    ("structure", "easy", "Garden Gates",
     "The Lakeview Community Garden will close its gates at sunset beginning Monday. Members who water in the "
     "evening have asked why. The reason is the deer: they have learned to walk in through gates left open at dusk, "
     "and they ate most of the beans last week. Until the fence is finished, an early closing is the only "
     "protection the garden has.",
     PURPOSE,
     "To explain why a change in the garden's hours is being made.",
     [("To persuade members to help finish building the garden's fence.", "The fence is mentioned, but members are not asked to do anything about it."),
      ("To describe how the deer learned to enter the garden at dusk.", "The deer are the reason given, not the subject of the notice."),
      ("To announce that evening watering has damaged the garden's bean crop.", "The deer ate the beans; watering did no harm.")],
     "The notice announces a change and spends the rest of its length giving the reason."),
    ("main_idea", "medium", "A Borrowed Tune",
     "When Wendell played the fiddle at the harvest dance, people said he sounded exactly like his grandfather, and "
     "they meant it kindly. He thanked them and went on playing the old tunes the old way. Alone in the barn, "
     "though, he played differently: slower, with long bent notes nobody had taught him. He was not sure the music "
     "was good. He was sure it was his.",
     MAIN,
     "Wendell values music of his own making, though he plays it only in private.",
     [("Wendell resents being compared with his grandfather and stops playing at dances.", "He thanks people and goes on playing."),
      ("Wendell's neighbors prefer his new style of playing to the old tunes.", "The neighbors never hear the new style."),
      ("Wendell doubts that he will ever play as well as his grandfather did.", "His doubt is about whether his own music is good, not about matching his grandfather.")],
     "The last two sentences carry the point: unsure of its worth, he is sure the private music is his own."),
    ("main_idea", "medium", "Paying for Lighthouses",
     "Economists long used the lighthouse as the standard example of a service that only a government can provide: "
     "every passing ship benefits, yet none can be made to pay. The history is less tidy. In England, many "
     "lighthouses were for centuries built and run by private owners, who collected fees from ships when they "
     "docked at nearby ports.",
     MAIN,
     "Lighthouse history complicates a standard claim about what only governments can do.",
     [("Lighthouses show that governments provide services better than private owners do.", "The text gives an example of private owners succeeding."),
      ("Ships docking in English ports regularly refused to pay the fees charged for lighthouses they had passed.", "The text says that the owners collected the fees."),
      ("Economists have always agreed that lighthouses should be privately owned.", "Economists used the lighthouse as an example of the opposite.")],
     "'The history is less tidy' turns from the textbook example to the facts that unsettle it."),
    ("structure", "medium", "The Wrong Bird",
     "For centuries the dodo was drawn as a fat, clumsy bird, too slow to escape the sailors who hunted it. The "
     "image came largely from paintings, and the painters may have worked from overfed captive birds or from badly "
     "stuffed skins. Skeletons tell a different story: the leg bones are those of a strong, fairly quick animal.",
     SECOND,
     "It explains where a mistaken impression may have come from.",
     [("It presents the evidence that finally corrected a long-held mistake.", "The third sentence, about skeletons, does that."),
      ("It states the view that the rest of the text sets out to defend.", "The text goes on to question the image, not to defend it."),
      ("It gives an example of how sailors hunted the bird for food.", "The sentence is about painters, not sailors.")],
     "The second sentence traces the fat, clumsy image to its likely sources in paintings."),
    ("structure", "medium", "Worn Paths",
     "Planners in one city noticed dirt paths worn across the lawns of a new park, cutting corners that the paved "
     "walks did not. Their first response was to put up low fences. The paths simply moved. In the end the city "
     "paved the worn routes and removed the fences, reasoning that the people walking had already shown where the "
     "walks belonged.",
     STRUCTURE,
     "It describes a problem, a response that failed, and the approach finally adopted.",
     [("It presents two competing designs and explains why neither was built.", "One approach was carried out in the end."),
      ("It describes a plan and then lists the objections that defeated it.", "No objections are listed; the fences simply did not work."),
      ("It introduces a rule and gives examples of people who obeyed it.", "The walkers did the opposite of obeying.")],
     "Paths appear, fences fail, and the city paves the paths: problem, failed response, solution."),
    ("main_idea", "hard", "On Translation",
     "It is often said that a translation should read as though the work had been written in the new language. The "
     "standard sounds modest, but it asks the translator to erase every sign that the work came from somewhere "
     "else. A reader of such a version meets nothing unfamiliar, and may never suspect how much of the original's "
     "strangeness was smoothed away for the sake of ease.",
     MAIN,
     "Making a translation read naturally can hide what was foreign in the original.",
     [("A good translation should read as though it had first been written in the new language.", "This is the common view that the text examines and finds costly."),
      ("Readers generally prefer translations that keep unfamiliar features.", "The text says nothing about what readers prefer."),
      ("Translators cannot avoid making errors when they work quickly.", "The text concerns a deliberate standard, not mistakes or haste.")],
     "The text grants the standard's appeal and then names its cost: the original's strangeness disappears."),
    ("structure", "hard", "The Inventory",
     "After the funeral, Clara was asked to list the contents of her aunt's house for the lawyers. She wrote: one "
     "oak table; six chairs, one mended; a clock that had not run in years. The list was accurate, and it was "
     "useless. Nowhere on it could she put the smell of the hall, or the way the third stair announced every "
     "visitor.",
     PURPOSE,
     "To show that a factual record cannot hold what a place meant to someone.",
     [("To explain how the contents of a house are divided after a death.", "The list is made for the lawyers, but dividing the contents is never described."),
      ("To suggest that Clara's aunt had neglected her house for years.", "A mended chair and a stopped clock are items on a list, not a complaint."),
      ("To describe how difficult it is to make an accurate list of a relative's belongings.", "The list was accurate; its accuracy is not the difficulty.")],
     "'Accurate, and it was useless' is the hinge: what mattered about the house has no line on the list."),
    ("structure", "hard", "Counting Tigers",
     "Tigers are counted by their stripes: no two animals share a pattern, so photographs from automatic cameras "
     "let researchers tell individuals apart. A rise in the number of tigers photographed is usually reported as a "
     "rise in the number of tigers. But cameras have also multiplied, and they are now placed in forests that were "
     "never surveyed before.",
     LAST,
     "It gives a reason to doubt a common reading of the figures.",
     [("It explains how researchers are able to tell one tiger from another.", "The first sentence does that."),
      ("It offers evidence that tiger numbers have fallen.", "It questions a reported rise; it does not say that numbers fell."),
      ("It describes a new method that has replaced the cameras.", "The cameras are still the method; there are simply more of them.")],
     "More cameras in more forests would photograph more tigers even if their number were unchanged."),
    ("main_idea", "hard", "The Island of California",
     "Early printed maps often show California as an island, an error that persisted for more than a century "
     "although explorers had reported otherwise long before. The mistake is usually told as a tale of stubbornness. It is better "
     "understood as a matter of copying: mapmakers seldom traveled, and each new map was drawn largely from older "
     "ones, so that an error, once engraved, was inherited rather than chosen.",
     MAIN,
     "The error lasted because maps were copied from older maps, not out of stubbornness.",
     [("Explorers were slow to report that California was not an island.", "The explorers had reported it; the maps did not follow."),
      ("Mapmakers went on showing California as an island because that image of it sold well.", "The text gives copying, not sales, as the reason."),
      ("Early printed maps were more accurate than the reports of explorers.", "The maps repeated an error that the explorers had corrected.")],
     "'It is better understood as a matter of copying' states the main idea, and the last clause restates it."),
]

# (tier, topic, notes, [(goal, right sentence, [wrong sentences])])
#   Every wrong sentence is accurate and drawn from the same notes; it misses the goal.
NOTES = [
    ("easy", "the Rosetta Stone",
     ["The Rosetta Stone is a slab of dark stone carved in 196 BCE.",
      "It carries the same decree in three scripts: Egyptian hieroglyphs, Egyptian demotic, and ancient Greek.",
      "French soldiers found it in Egypt in 1799.",
      "Scholars of the time could already read ancient Greek.",
      "Jean-François Champollion announced in 1822 that he had deciphered the hieroglyphs."],
     [("explain why the stone made it possible to read hieroglyphs",
       "The stone repeats one decree in hieroglyphs and in ancient Greek, which scholars could already read.",
       [("The Rosetta Stone, a slab of dark stone carved in 196 BCE, was found in Egypt by French soldiers in 1799.",
         "When the stone was carved and who found it do not explain how it helped."),
        ("Jean-François Champollion announced in 1822 that he had deciphered the hieroglyphs on the stone.",
         "This is the result, not the reason that it was possible."),
        ("The stone carries a decree in three scripts, two of which are Egyptian: hieroglyphs and demotic.",
         "Three scripts are mentioned, but not the Greek one that scholars could already read.")]),
      ("emphasize how long the decipherment took after the stone was found",
       "Although the stone was found in 1799, it was not until 1822 that Champollion announced he had deciphered its hieroglyphs.",
       [("The stone, which French soldiers found in Egypt in 1799, had been carved in 196 BCE and carries a decree in three scripts.",
         "The gap that is easy to see here is between the carving and the find, not between the find and the reading."),
        ("Champollion's announcement in 1822 concerned the hieroglyphs, which are one of the three scripts carved on the stone.",
         "The year of the announcement is given, but not the year of the find."),
        ("Scholars could already read ancient Greek when French soldiers found the stone in Egypt.",
         "This explains what helped the scholars and leaves out how long they took.")])]),
    ("easy", "the giant sequoia",
     ["Giant sequoias grow naturally only on the western slopes of California's Sierra Nevada.",
      "They are the largest trees on Earth by volume.",
      "Their bark can be more than a foot thick and resists fire.",
      "Their cones may stay closed for years and open when heated by a fire.",
      "Fire also clears the ground, giving seedlings bare soil and sunlight."],
     [("explain how fire helps giant sequoias reproduce",
       "Fire helps giant sequoias reproduce: its heat opens their cones, and the cleared ground gives seedlings bare soil and sunlight.",
       [("Giant sequoias, the largest trees on Earth by volume, have bark that can be more than a foot thick.",
         "The size of the tree and its bark have nothing to do with its seeds."),
        ("Thick bark that resists fire protects giant sequoias, which grow naturally only in California's Sierra Nevada.",
         "Here fire is something that the tree survives, not something that helps it reproduce."),
        ("The cones of giant sequoias, which are the largest trees on Earth by volume, may stay closed for years.",
         "The cones stay closed in this sentence, and the fire that opens them is missing.")]),
      ("introduce the giant sequoia to an audience unfamiliar with the tree",
       "The giant sequoia, the largest tree on Earth by volume, grows naturally only in California's Sierra Nevada.",
       [("Because its bark can be more than a foot thick, the giant sequoia resists fire.",
         "This explains one feature of the tree before a newcomer knows what the tree is or where it grows."),
        ("The giant sequoia's cones may stay closed for years, opening only when the heat of a fire reaches them.",
         "A detail about the cones does not tell a newcomer what kind of tree this is."),
        ("Fire clears the ground beneath giant sequoias, which gives their seedlings the bare soil and sunlight they need.",
         "This is about how fire helps the seedlings; the tree itself is not introduced.")])]),
    ("easy", "the Panama Canal",
     ["The Panama Canal opened in 1914.",
      "It links the Atlantic and Pacific Oceans across the Isthmus of Panama.",
      "Ships that use it avoid the long voyage around the southern tip of South America.",
      "Much of the route crosses Gatun Lake, which lies 85 feet above sea level.",
      "Locks raise ships to the level of the lake and lower them again."],
     [("emphasize the canal's effect on travel by sea",
       "Ships that use the canal avoid the long voyage around the southern tip of South America.",
       [("The Panama Canal, which opened in 1914, crosses the Isthmus of Panama from one ocean to the other.",
         "The canal's date and place are given, but not what it changed for ships."),
        ("Locks raise the ships in the canal to the level of Gatun Lake, which lies 85 feet above sea level.",
         "How ships are raised inside the canal does not show what the canal saves them."),
        ("Opened in 1914, the canal crosses Gatun Lake on its way across the Isthmus of Panama.",
         "This describes the route of the canal, not its effect on longer voyages.")]),
      ("explain why the canal has locks",
       "The canal crosses a lake 85 feet above sea level, so locks raise and lower the ships.",
       [("The canal, which has locks, links the Atlantic and Pacific Oceans across the Isthmus of Panama.",
         "The locks are mentioned only in passing, and no reason is given for them."),
        ("Since 1914, ships have been able to avoid the long voyage around the southern tip of South America.",
         "This is the reason for the canal, not for its locks."),
        ("The canal's locks have raised and lowered ships since it opened in 1914.",
         "It says that the locks have been in use since 1914, not why they are needed.")])]),

    ("medium", "two kinds of volcano",
     ["Shield volcanoes, such as Mauna Loa in Hawaii, have broad, gentle slopes.",
      "They are built by runny lava that flows a long way before it hardens.",
      "Stratovolcanoes, such as Mount Fuji in Japan, are steep cones.",
      "They are built of layers of thick lava and ash.",
      "Eruptions of stratovolcanoes tend to be more explosive than those of shield volcanoes."],
     [("contrast the shapes of the two kinds of volcano",
       "Shield volcanoes have broad, gentle slopes, whereas stratovolcanoes are steep cones.",
       [("Mauna Loa, in Hawaii, is a shield volcano, and Mount Fuji, in Japan, is a stratovolcano.",
         "One example of each kind is named, but no shape is described."),
        ("Shield volcanoes are built by runny lava, whereas stratovolcanoes are built of layers of thick lava and ash.",
         "The contrast is in the lava, and the shapes that it produces are left out."),
        ("Eruptions of stratovolcanoes tend to be more explosive than those of shield volcanoes.",
         "The contrast is in how the volcanoes erupt, not in how they look.")]),
      ("explain why shield volcanoes have gentle slopes",
       "Shield volcanoes have gentle slopes because the runny lava that builds them flows a long way before it hardens.",
       [("Shield volcanoes such as Mauna Loa have broad, gentle slopes, unlike steep stratovolcanoes such as Mount Fuji.",
         "The slopes are described and compared, but not explained."),
        ("Shield volcanoes, which have gentle slopes, tend to erupt less explosively than stratovolcanoes.",
         "Gentle eruptions are mentioned beside gentle slopes; the runny lava that causes the slopes is not."),
        ("Mauna Loa, a shield volcano in Hawaii, was built by runny lava.",
         "The lava is here, but it is not linked to the slope of the mountain.")])]),
    ("medium", "the Gutenberg Bible",
     ["Johannes Gutenberg completed his Bible in Mainz, Germany, around 1455.",
      "It was the first major book printed in Europe with movable metal type.",
      "About 180 copies were printed; 49 survive, complete or in part.",
      "Before printing, a scribe might need a year or more to copy a Bible by hand.",
      "Some copies were printed on vellum, but most were on paper."],
     [("emphasize how many more books printing could produce than copying by hand",
       "A scribe might need a year or more to copy a single Bible by hand, whereas Gutenberg printed about 180.",
       [("Gutenberg completed his Bible, the first major book printed in Europe with movable metal type, around 1455.",
         "Being the first major book of its kind does not show how many copies were made."),
        ("Most copies of the Gutenberg Bible were printed on paper, though some were on vellum.",
         "What the copies were printed on says nothing about their number."),
        ("Of the copies of the Gutenberg Bible that were printed in Mainz around 1455, 49 survive, complete or in part.",
         "Only the copies that survive are counted, and there is no comparison with copying by hand.")]),
      ("specify how many copies of the Gutenberg Bible still exist",
       "Of the roughly 180 copies of the Gutenberg Bible that were printed, 49 survive, complete or in part.",
       [("About 180 copies of the Gutenberg Bible were printed in Mainz, Germany, around 1455.",
         "This is the number that were printed, not the number that are left."),
        ("The Gutenberg Bible was printed around 1455, some copies on vellum and most on paper.",
         "The material of the copies is given, but no number of any kind."),
        ("Before the Gutenberg Bible, of which about 180 copies were printed, a scribe might need a year or more to copy a Bible.",
         "The number printed is mentioned again; how many still exist is missing.")])]),
    ("medium", "the bar-tailed godwit",
     ["The bar-tailed godwit is a shorebird that breeds in Alaska.",
      "Each autumn it flies to New Zealand without stopping to eat or rest.",
      "The flight crosses about 7,000 miles of the Pacific Ocean and takes about eight days.",
      "Before leaving, the bird builds up the greatest load of fat of any migratory bird that has been studied.",
      "Its digestive organs shrink before the flight, which reduces the weight it must carry."],
     [("explain how the godwit's body prepares for the flight",
       "Before the flight, the godwit builds up a great load of fat, and its digestive organs shrink.",
       [("The godwit, which breeds in Alaska, flies to New Zealand each autumn without stopping to eat or rest.",
         "The flight itself is described, not what happens in the body before it."),
        ("The godwit's flight crosses about 7,000 miles of the Pacific Ocean and takes the bird about eight days.",
         "The length of the flight shows why the bird must prepare, not how it does so."),
        ("The godwit does not stop to eat or rest during its flight to New Zealand, which takes about eight days.",
         "Going without food is part of the flight, not of the preparation.")]),
      ("emphasize the distance of the godwit's flight",
       "Without stopping, the godwit flies about 7,000 miles across the Pacific Ocean, from Alaska to New Zealand.",
       [("The godwit, a shorebird, builds up a great load of fat before it leaves Alaska each autumn.",
         "Fat is part of the preparation, and no distance is mentioned."),
        ("The godwit's flight from Alaska to New Zealand takes about eight days, during which it does not eat or rest.",
         "The flight is measured in days here, not in miles."),
        ("Before its flight across the Pacific Ocean, the godwit's digestive organs shrink, reducing the weight it must carry.",
         "The ocean is mentioned without its width; the sentence is about the bird's organs.")])]),

    ("hard", "the Hubble Space Telescope",
     ["The Hubble Space Telescope was launched in 1990.",
      "Its first images were blurred because its main mirror had been ground to slightly the wrong shape.",
      "The edge of the mirror was too flat by about 0.002 millimeters.",
      "In 1993, astronauts installed corrective optics during a series of spacewalks.",
      "After the repair, the telescope produced the sharp images for which it is known."],
     [("emphasize how small the flaw in the mirror was",
       "The edge of Hubble's main mirror was too flat by only about 0.002 millimeters.",
       [("Hubble's first images were blurred because its main mirror had been ground to slightly the wrong shape.",
         "The flaw is described only as slight; no measurement shows how small it was."),
        ("Astronauts installed corrective optics on Hubble in 1993, during a series of spacewalks.",
         "The repair is described, not the size of what had to be repaired."),
        ("Launched in 1990, Hubble produced sharp images only after it had been repaired.",
         "Before and after are compared, but nothing is said of the mirror.")]),
      ("explain how the problem with the telescope was solved",
       "Astronauts solved the problem in 1993 by installing corrective optics during a series of spacewalks.",
       [("The problem was a main mirror that had been ground to slightly the wrong shape, which blurred the first images.",
         "This explains what the problem was, not how it was solved."),
        ("The telescope, which was launched in 1990, is known for the sharp images that it produced after its repair.",
         "It says that there was a repair without saying what was done."),
        ("The mirror's error, about 0.002 millimeters, was at its edge, which was too flat.",
         "The error is measured and located, but the repair is missing.")])]),
    ("hard", "a study of note-taking",
     ["Psychologist Lena Vasquez-Holt studied how 120 college students took notes during a lecture.",
      "Half typed their notes on laptops; half wrote by hand.",
      "Students who typed recorded about twice as many words.",
      "On questions about facts, the two groups scored about the same.",
      "On questions that required applying ideas, students who wrote by hand scored higher.",
      "Vasquez-Holt suggests that writing by hand forces students to summarize rather than copy."],
     [("present the study's main finding and the researcher's explanation for it",
       "Students who wrote by hand did better at applying ideas, which Vasquez-Holt attributes to summarizing rather than copying.",
       [("Vasquez-Holt studied 120 college students, half of whom typed their notes on laptops and half of whom wrote by hand.",
         "This describes how the study was set up, not what it found."),
        ("Students who typed their notes recorded about twice as many words as students who wrote by hand.",
         "One result is given, but it is not the main finding, and it comes without the researcher's explanation."),
        ("On questions about facts, Vasquez-Holt found, the students who typed and those who wrote by hand scored about the same.",
         "On facts the two groups did not differ, so this is not the main finding.")]),
      ("indicate a similarity between the two groups of students",
       "Students who typed their notes and students who wrote them by hand scored about the same on questions about facts.",
       [("Students who typed recorded about twice as many words as those who wrote by hand.",
         "Here the two groups differ: one wrote down twice as much as the other."),
        ("Students who wrote by hand scored higher than those who typed on questions that required applying ideas.",
         "This is the main difference between the groups, not a similarity."),
        ("Of the 120 students in the study, half typed their notes on laptops and half wrote them by hand.",
         "The groups were equal in size, but they are told apart here by what they did.")])]),
    ("hard", "the poet Phillis Wheatley",
     ["Phillis Wheatley was brought from West Africa to Boston in 1761, as a child, and enslaved.",
      "Her book Poems on Various Subjects, Religious and Moral appeared in 1773.",
      "It was the first book of poetry published by an African American.",
      "It was published in London because an attempt to publish it in Boston had failed.",
      "She was freed shortly after the book appeared."],
     [("emphasize the historical significance of Wheatley's book",
       "Wheatley's Poems on Various Subjects, Religious and Moral was the first book of poetry published by an African American.",
       [("Wheatley's book was published in London, in 1773, after an attempt to publish it in Boston had failed.",
         "Where the book was printed does not show why it matters in history."),
        ("Wheatley, who had been brought to Boston in 1761, was freed shortly after her book appeared.",
         "This tells what happened to Wheatley, not what the book meant."),
        ("Wheatley was brought from West Africa to Boston as a child in 1761 and enslaved, and her book of poems appeared in 1773.",
         "Her life and the date of the book are given, but nothing marks the book as a first.")]),
      ("explain where the book was published and why",
       "Wheatley's book was published in London because an attempt to publish it in Boston had failed.",
       [("Wheatley's book, which appeared in 1773, was the first book of poetry published by an African American.",
         "Its place in history is described here, not the place where it was published."),
        ("Wheatley, enslaved in Boston from 1761, was freed shortly after her book appeared in 1773.",
         "This is about Wheatley's freedom; the place of publication is missing."),
        ("Poems on Various Subjects, Religious and Moral is the title of the book that Wheatley published in 1773.",
         "The title and the year are given without the place or the reason.")])]),
]

RESPOND = "Based on the texts, how would {who} most likely respond to {what}?"
AGREE = "Based on the texts, the authors of Text 1 and Text 2 would most likely agree with which statement?"

# (tier, title, Text 1, Text 2, question, right, [(wrong, why)], explanation)
PAIRS = [
    ("easy", "Rooftop Hives",
     "City officials should encourage beekeeping on rooftops. Honeybees pollinate the trees and gardens that make "
     "a city livable, and a hive takes up no more room than a few flowerpots. More hives can only help urban "
     "nature.",
     "Biologist Marguerite Oyelaran counted insects in a city's parks. Where rooftop hives were most numerous, she "
     "found fewer wild bees, and the wild bees she caught there were smaller. A city has only so many flowers, she "
     "notes, and honeybees kept by people compete with wild species for them.",
     RESPOND.format(who="Oyelaran (Text 2)", what="the claim in Text 1 that more hives 'can only help urban nature'"),
     "By pointing out that added honeybees may harm the wild bees that share a city's flowers.",
     [("By agreeing that hives take up too little room to matter to wildlife.", "Her counts suggest that hives do matter to wild bees."),
      ("By arguing that honeybees do little to pollinate the trees and gardens that make a city livable.", "She does not question what honeybees pollinate; her concern is competition."),
      ("By proposing that hives be moved from rooftops into the city's parks.", "She proposes nothing of the kind, and parks are where the wild bees were counted.")],
     "Oyelaran found fewer and smaller wild bees near many hives, so more hives do not 'only help.'"),
    ("easy", "Letters and Screens",
     "The handwritten letter is dying, and something is dying with it. An e-mail is written in a minute and "
     "forgotten in another. A letter takes an evening; the writer must choose what matters, and the choosing is a "
     "kind of care that the reader can feel.",
     "People have always mourned older ways of writing. When the telephone spread, critics said it would end "
     "thoughtful correspondence. Yet anyone who has kept a long message from a friend, rereading it for years, "
     "knows that care does not depend on paper. What matters is the attention a writer gives, and attention can be "
     "given on a screen.",
     RESPOND.format(who="the author of Text 2", what="the view of e-mail expressed in Text 1"),
     "A message written on a screen can carry as much care as one written on paper.",
     [("E-mail has made people into better and more careful writers than letters ever made them.", "Text 2 says care is possible on a screen, not that screens improve writing."),
      ("Letters were never as thoughtful as people now remember them to be.", "Text 2 does not belittle letters; it defends other forms."),
      ("The telephone did more harm to correspondence than e-mail has done.", "The telephone is an example of an earlier fear, not a harm the author accepts.")],
     "Text 2's point is that care 'does not depend on paper,' which answers Text 1's dismissal of e-mail."),
    ("easy", "Dinosaur Colors",
     "Museum murals long showed dinosaurs in grays and dull greens, like large lizards. The choice was a guess. "
     "Skin color does not fossilize, artists reasoned, so the colors of dinosaurs could never be known.",
     "Some fossils of feathered dinosaurs preserve microscopic structures that once held pigment. Because the "
     "shapes of these structures differ with the color they produced, researchers who compared them with those of "
     "living birds have inferred that one small dinosaur had a reddish crest and another a striped tail.",
     RESPOND.format(who="the researchers in Text 2", what="the artists' reasoning described in Text 1"),
     "For at least some dinosaurs, fossils do hold evidence of color.",
     [("The grays and greens of the old murals have turned out to be correct.", "The colors inferred are a reddish crest and a striped tail."),
      ("Color can now be inferred for every dinosaur whose bones survive.", "The evidence comes from some feathered fossils, not from every dinosaur."),
      ("Living birds give no useful clues about animals that are extinct.", "The researchers relied on a comparison with living birds.")],
     "The artists assumed that color leaves no trace; the pigment structures in some fossils show that it can."),
    ("easy", "Open Offices",
     "When a company removes the walls between desks, people talk more. Ideas pass from one team to another in "
     "chance conversations that closed doors would prevent. The open office is, above all, a machine for "
     "collaboration.",
     "Two researchers studied the employees of a firm before and after it moved to an open plan. Face-to-face "
     "conversation fell sharply after the move, while messages sent by computer rose. Surrounded by listeners, the employees seem to have retreated into their "
     "screens.",
     RESPOND.format(who="the researchers in Text 2", what="the claim made in Text 1"),
     "At the firm they studied, removing walls reduced conversation instead of increasing it.",
     [("Open offices work only in firms that forbid messages sent by computer.", "The researchers report what happened at one firm; they propose no rule."),
      ("Employees in open offices send fewer messages by computer.", "Messages sent by computer rose."),
      ("Chance conversations produce fewer ideas than planned meetings do.", "The researchers measured how much people talked, not the worth of their ideas.")],
     "Text 1 says that open plans make people talk more; the researchers measured the opposite."),
    ("easy", "At the Zoo",
     "A zoo's best argument is the look on a child's face. No film can match the size of a living elephant ten "
     "feet away, and a child who has stood that close is more likely to grow into an adult who cares whether "
     "elephants survive.",
     "Surveys taken at zoo exits find that visitors say they care more about wildlife than they did on arriving. "
     "Follow-up surveys months later are less encouraging: few visitors have changed what they buy, give, or do. "
     "Zoos may stir feeling, but feeling fades unless something turns it into habit.",
     AGREE,
     "Seeing animals at a zoo affects how visitors feel about wildlife.",
     [("A visit to a zoo reliably changes how adults behave toward wildlife.", "Text 2 reports that few visitors changed what they did."),
      ("Films about animals teach visitors more than zoos do.", "Text 1 says no film can match the living animal, and Text 2 does not mention films."),
      ("Surveys taken at zoo exits cannot be trusted.", "Text 2 relies on those surveys, and Text 1 does not discuss them.")],
     "Text 1 describes a child moved by an elephant; Text 2 grants that 'zoos may stir feeling.'"),

    ("medium", "The Hand Axe",
     "The stone hand axe kept the same basic form for well over a million years. Some archaeologists have taken this "
     "sameness as a sign "
     "that its makers lacked the capacity to innovate: they copied what they had seen and could imagine nothing "
     "else.",
     "Anthropologist Kwame Lindqvist warns against reading minds from stone. A design that works, he argues, need "
     "not be changed. The hand axe cut, scraped, and chopped; it could be resharpened and carried. Its long life "
     "may show not a failure of imagination but a tool so well suited to its users' needs that nothing better was "
     "called for.",
     RESPOND.format(who="Lindqvist (Text 2)", what="the archaeologists' interpretation in Text 1"),
     "The unchanging design may reflect how well it worked, not a limit on its makers' minds.",
     [("The hand axe changed far more over time than archaeologists admit.", "Lindqvist accepts that the design lasted; he disputes what that means."),
      ("Its makers must have used other tools that have not survived.", "He makes no claim about lost tools."),
      ("A tool that lasts a million years proves that its makers were more inventive than later peoples.", "He says the sameness need not show a lack of imagination, not that it proves superior invention.")],
     "Lindqvist offers another reading of the same fact: a design that works need not be changed."),
    ("medium", "Phones at Night",
     "Teenagers who use phones late at night sleep less, a pattern found in survey after survey. The conclusion "
     "seems plain: screens are stealing sleep, and limiting them at night would give it back.",
     "Psychologist Aditi Brennan-Cole asked teenagers to keep sleep diaries for a month. Many reported that they "
     "picked up their phones because they could not fall asleep, not the reverse. Surveys that record only that "
     "phone use and short sleep occur together, she observes, cannot say which one comes first.",
     RESPOND.format(who="Brennan-Cole (Text 2)", what="the conclusion drawn in Text 1"),
     "The surveys cannot show whether phone use causes poor sleep or results from it.",
     [("Teenagers who use their phones late at night actually sleep more than those who do not use them.", "She does not dispute that phone use and short sleep go together."),
      ("Sleep diaries are less accurate than surveys about phone use.", "She uses diaries to learn what the surveys cannot show."),
      ("Limiting screens at night would harm teenagers' friendships.", "Friendships are not mentioned in either text.")],
     "Her diaries suggest that sleeplessness can come first, so the surveys cannot settle the direction of cause."),
    ("medium", "Translating Poems",
     "A translator of poetry owes the reader the poem's meaning first. Rhyme and meter are ornaments; when they "
     "cannot be kept without bending the sense, they should be dropped. A plain version that says what the poet "
     "said is the honest one.",
     "What a poem says cannot be separated from how it sounds. A sonnet turned into unrhymed prose lines is a "
     "report on a poem, not a poem. The translator's task is to make something that works on the ear as the "
     "original did, even when a word here or there must change to allow it.",
     "Which choice best describes a difference in how the authors of Text 1 and Text 2 view the translation of poetry?",
     "Text 1 puts literal meaning first; Text 2 holds that sound is part of what must be carried over.",
     [("Text 1 thinks that poems cannot be translated; Text 2 thinks that they can.", "Both authors assume that translation is possible and say how to do it."),
      ("Text 1 favors keeping rhyme at any cost; Text 2 favors dropping it.", "This reverses the two positions."),
      ("Text 1 addresses translators; Text 2 addresses poets who translate their own work.", "Neither text mentions poets translating themselves.")],
     "Text 1 would drop rhyme to keep the sense; Text 2 would change a word to keep the sound."),
    ("medium", "Brainstorming",
     "The surest way to produce new ideas is to gather people in a room and let them call out whatever comes to "
     "mind. In a group, one person's suggestion sparks another's, and the total far exceeds what the same people "
     "could think of alone.",
     "Psychologist Henrik Adeyemi-Strand compared groups that brainstormed aloud with equal numbers of people who "
     "wrote down ideas separately. Pooled afterward, the separate lists held more ideas, and more varied ones. In "
     "the groups, he found, people waited for a turn to speak, forgot what they had meant to say, and drifted "
     "toward whatever was suggested first.",
     RESPOND.format(who="Adeyemi-Strand (Text 2)", what="the claim about groups made in Text 1"),
     "Working separately, people produce more ideas than they do in a group.",
     [("Groups do produce more ideas in total, but people working alone produce better ones.", "He found that the separate lists held more ideas, not fewer."),
      ("Brainstorming fails only when a group has too few members.", "He compared equal numbers of people; group size is not his explanation."),
      ("Writing ideas down is slower than calling them out.", "He says nothing about speed.")],
     "His comparison found more, and more varied, ideas from people working apart, the opposite of Text 1's claim."),
    ("medium", "Gallery Labels",
     "A painting should be met without a label. The visitor who reads first sees only what the card says is there. "
     "Let people look for five minutes with nothing but their eyes; the facts can wait at the exit.",
     "Curator Solveig Halloran tested two versions of a gallery, one with labels beside the works and one with the "
     "labels gathered near the door. Visitors in the second gallery looked at each work longer. But they also "
     "skipped the labels entirely, and in interviews many had misunderstood what several works showed.",
     RESPOND.format(who="Halloran (Text 2)", what="the proposal in Text 1"),
     "Moving labels away may lengthen looking, but it can leave visitors misinformed.",
     [("Visitors look at works longer when labels hang beside them.", "Visitors looked longer when the labels were moved away."),
      ("Labels gathered at the exit are read more carefully than labels hung beside the works.", "Visitors skipped the labels gathered near the door."),
      ("Visitors should be interviewed before they are allowed to read labels.", "The interviews were her way of measuring; she does not propose them as a rule.")],
     "Her test bears out one hope of Text 1, longer looking, and shows a cost it ignores."),

    ("hard", "Blue and Green",
     "Languages divide the spectrum differently: some have one word covering both blue and green. It was once "
     "argued that speakers of such languages therefore perceive the two colors as the same. On this view, "
     "vocabulary sets the limits of what the eye can tell apart.",
     "In one experiment, speakers of a language that has a single word for blue and green sorted blue chips from "
     "green ones without error. Vocabulary did have an effect, but a subtle one: speakers of a second language, "
     "which has two words, were a fraction of a second faster at telling the colors apart when the shades were "
     "close.",
     "Based on the texts, how would the author of Text 2 most likely characterize the view described in Text 1?",
     "As an overstatement: words affect how quickly colors are told apart, not whether they can be.",
     [("As correct: speakers with one word cannot distinguish blue from green.", "Those speakers sort the chips without error."),
      ("As irrelevant: language has no measurable effect on the perception of color.", "Text 2 reports a small effect on speed."),
      ("As outdated: all languages now have separate words for blue and green.", "Text 2 describes speakers whose language has a single word.")],
     "Text 2 grants vocabulary 'a subtle' effect while denying that it limits what the eye can distinguish."),
    ("hard", "The Granaries",
     "The great granaries of the hill city, historian Bao Ferreira-Lund argues, are evidence of a powerful central "
     "state. Only a ruler able to command the harvest of a whole region could have filled storehouses so large.",
     "Excavation shows that the granaries were built in dozens of small stages over two centuries, each addition "
     "matching the style of a nearby cluster of houses. Historian Mirela Oduya concludes that neighborhoods built "
     "and filled their own sections, and that the scale which impresses visitors was the sum of many local "
     "decisions.",
     RESPOND.format(who="Oduya (Text 2)", what="Ferreira-Lund's argument in Text 1"),
     "Large storehouses need not imply one ruler; many local efforts could have produced them.",
     [("The granaries were too small to have held a whole region's harvest.", "Oduya accepts their impressive scale; she explains it differently."),
      ("A central state built the granaries but left each neighborhood to fill a section of its own.", "She concludes that neighborhoods both built and filled their sections."),
      ("The granaries were built later than the houses that stand near them.", "The matching styles link each addition to nearby houses; they are not used to date one after the other.")],
     "Oduya explains the size as the sum of local decisions, which removes the need for a commanding ruler."),
    ("hard", "Novels and Faces",
     "Reading novels makes people kinder. Several experiments have found that subjects who read a passage of "
     "literary fiction scored higher, minutes later, on a test of recognizing emotions in photographs of faces "
     "than subjects who read nonfiction.",
     "A large attempt to repeat the best-known of these experiments found no difference between readers of fiction "
     "and readers of nonfiction. And even if lifelong readers of fiction should prove better at reading faces, "
     "that would not show which came first: the books may build the skill, or people with the skill may prefer "
     "the books.",
     RESPOND.format(who="the author of Text 2", what="the opening claim of Text 1"),
     "The quick effect is doubtful, and a lasting link would have more than one explanation.",
     [("Reading nonfiction improves the recognition of emotions more than reading fiction does.", "The repeated experiment found no difference, not an advantage for nonfiction."),
      ("Lifelong readers of fiction are no better than other people at recognizing emotions.", "Text 2 leaves that question open; it says only what such a link would fail to show."),
      ("The experiments prove the claim, but only for readers who already enjoy novels.", "Text 2 says that a large repetition of the best-known experiment found no difference.")],
     "Text 2 doubts the short-term experiments and notes that a long-term link would not show which causes which."),
    ("hard", "Shared Pastures",
     "A pasture open to all will be ruined, the argument runs, because each herder gains the whole benefit of "
     "adding an animal while the cost of overgrazing is shared by everyone. Without private ownership or "
     "government control, shared resources are doomed.",
     "Field studies of mountain pastures, irrigation canals, and fishing grounds have documented communities that "
     "managed shared resources for centuries. They did so with rules of their own making: who may use the "
     "resource, when, and how much, with neighbors watching one another and penalties that grow for repeat "
     "offenders.",
     "Based on the texts, the field studies described in Text 2 most directly challenge which part of the argument in Text 1?",
     "The assumption that only private ownership or government control can prevent overuse.",
     [("The observation that a herder benefits from adding an animal.", "Text 2 does not deny the temptation; the rules it describes exist to restrain it."),
      ("The idea that overgrazing does lasting harm to a pasture that many people share in common.", "The communities' rules assume that overuse does harm."),
      ("The claim that communities sometimes write rules for themselves.", "That claim is made by Text 2, not by Text 1.")],
     "Text 1 allows two remedies; Text 2 documents a third, rules that the users make and enforce themselves."),
    ("hard", "The Poet's Notebooks",
     "The poet's notebooks should have been burned as she asked. Her finished poems are what she chose to show the "
     "world; the false starts and crossed-out lines were private, and printing them satisfies only curiosity.",
     "I sympathize with the poet's wish, and I am glad it was ignored. The drafts show a line everyone knows "
     "arriving only at the ninth attempt. Far from diminishing her, they reveal the labor behind an ease that "
     "readers had mistaken for a gift, and they make the finished poems more remarkable.",
     AGREE,
     "The poet did not want her drafts to be published.",
     [("The drafts make the finished poems seem less accomplished.", "Text 2 says the drafts make the poems more remarkable."),
      ("Publishing the drafts served no purpose beyond curiosity.", "Text 2 finds that the drafts reveal the poet's labor."),
      ("The poet's best-known lines came to her without effort.", "Text 2 describes a famous line reached at the ninth attempt.")],
     "Text 1 says she asked that the notebooks be burned; Text 2 speaks of 'the poet's wish' and is glad it was ignored."),
]

# One more lesson screen per skill, naming the forms these questions take (SAT suite only).
SCREENS = {
    "inferences": {
        "title": "Complete the text",
        "body": ("Many inference questions end in a blank and ask: 'Which choice most logically completes the "
                 "text?' The text gives the facts and stops just before its conclusion. Say the conclusion in "
                 "your own words before you read the choices, then pick the choice that the stated facts support best. "
                 "A choice that reverses a cause and its effect, or that depends on something the text never "
                 "mentioned, is wrong even when it sounds sensible."),
        "key_points": ["List the two or three facts the text gives.",
                       "State the conclusion yourself, then match it.",
                       "Reject reversed causes and new information."],
    },
    "command_of_evidence": {
        "title": "Support or weaken",
        "body": ("A common form states a claim or hypothesis and asks: 'Which finding, if true, would most "
                 "directly support it?' or '...weaken it?' Treat every choice as true. To support, look for the "
                 "result that the claim predicts. To weaken, look for a result that should not happen if the "
                 "claim were right, or for another cause of the same facts. A finding on the same topic that "
                 "fits either way does neither."),
        "key_points": ["Every choice is true; ask what it does to the claim.",
                       "Support: the result the claim predicts.",
                       "Weaken: a result it forbids, or a rival cause."],
        "worked_example": ("Claim: robins sing at night because days are noisy. Support: night singing is most "
                           "common in the noisiest neighborhoods. Weaken: it is just as common in quiet ones."),
    },
    "text_structure_purpose": {
        "title": "Poems, stories, one sentence",
        "body": ("Some texts are poems or short scenes from stories. Ask the same questions as for any text: "
                 "what comes first, where does it turn, and what does the ending do? When a question asks for "
                 "the function of one sentence, describe what the sentence does for the text (gives a reason, "
                 "raises a doubt, offers an example), not what it says."),
        "key_points": ["Find the turn: 'but', 'yet', 'though', a change of scene.",
                       "Function = the job a sentence does, not its content.",
                       "In a poem, read the last lines twice."],
    },
    "cross_text_connections": {
        "title": "How would they respond?",
        "body": ("The usual question names someone in Text 2 and asks how that person would most likely respond "
                 "to a claim in Text 1. Find the claim, find the sentence in Text 2 that bears on it, and put "
                 "the response in your own words first. Wrong choices make Text 2 reject more than it does, "
                 "agree where it objects, or say something neither text contains."),
        "key_points": ["Quote the claim in Text 1 to yourself.",
                       "Answer only from what Text 2 states.",
                       "Watch for choices that overstate the disagreement."],
    },
}
