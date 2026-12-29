"""Single-question short texts for the SAT suite, in the forms the test now uses.

The reading bank was built from 84 passages of 130 to 200 words, each asked about five
times. The digital SAT, PSAT/NMSQT and PSAT 8/9 give every Reading and Writing question
its own text of 25 to 150 words, and ask in forms the passages never used: a blank to
fill with the most precise word, a text to complete logically, a finding that would
support or weaken a claim, and notes to turn into a sentence for a stated goal
(docs/gaps/sat.md, G2 and G3). Everything here is written for the app; nothing is taken
from a real test. Facts about the real world were written from general knowledge and
are kept to well-established ones; people who are not historical figures are invented.

Each item states its own tier. Items go to the practice bank of their skill and tier
(``Generator.build_short_texts``) from their own random stream, so no existing question
changes. The PSAT 8/9 leaves out the hard ones.

Authoring rules, beyond docs/question-rules.md:
  * the right answer comes first in each tuple; the builder shuffles;
  * every wrong answer has its own note saying why it fails;
  * wrong answers to a notes question are accurate sentences from the same notes that
    miss the goal, never off-topic ones;
  * measure length before generating: ``tools/tests/test_short_texts.py``.
"""
from __future__ import annotations

import importlib
import random
import zlib
from pathlib import Path

from .util import mc

WIC_PROMPT = "Which choice completes the text with the most logical and precise word or phrase?"
COMPLETE_PROMPT = "Which choice most logically completes the text?"

# (tier, title, text with a blank, right word, [(wrong word, why it fails)], explanation)
WORDS = [
    ("easy", "Amber Streetlights",
     "When the town of Harlow replaced its streetlights with dimmer, amber lamps, some residents worried that the "
     "streets would feel unsafe. A survey a year later found the opposite: most people said they walked at night more "
     "often than before. The council took the result as evidence that the public had ______ the change.",
     "embraced",
     [("resisted", "People walked at night more often, which is the opposite of resisting."),
      ("overlooked", "Residents changed their habits, so they had noticed the change."),
      ("demanded", "Some residents worried beforehand; nothing says the public asked for the lamps.")],
     "Walking at night more often shows that people welcomed the new lamps: they embraced the change."),
    ("easy", "No Bones",
     "The octopus has no skeleton, so its body is remarkably ______: even a large one can pass through a gap little "
     "more than an inch wide.",
     "flexible",
     [("fragile", "Squeezing through a small opening shows that the body bends, not that it breaks easily."),
      ("rigid", "A rigid body could not pass through a hole much smaller than itself."),
      ("massive", "The example is about changing shape, not about great size or weight.")],
     "The example after the colon shows a body that bends and squeezes, so 'flexible' is the precise word."),
    ("easy", "High Wheels",
     "Early bicycles had no chains. The pedals turned the front wheel directly, so the only way to go faster was to "
     "make that wheel larger. Riders of these high-wheel machines sat more than four feet off the ground, and a fall "
     "could be serious. The chain-driven 'safety bicycle' of the 1880s was named for the danger it ______.",
     "removed",
     [("created", "The text presents the high wheel as the danger; the chain-driven design took it away."),
      ("measured", "A bicycle does not measure danger, and nothing in the text concerns measuring."),
      ("concealed", "The new design ended the long fall; it did not merely hide it.")],
     "A chain let both wheels be small, which ended the long fall: the new design removed the danger."),
    ("easy", "Hillside Notebooks",
     "Maya Castellanos spent three summers recording which wildflowers bloomed on a hillside near her school, and on "
     "what dates. Her notebooks were not written for scientists, but when a botanist compared them with records from "
     "the 1950s, they proved ______: they showed that several species now flower two weeks earlier.",
     "valuable",
     [("ordinary", "Notebooks that reveal a shift in flowering dates turned out to be more than ordinary."),
      ("mistaken", "The botanist drew a finding from the notebooks, which treats them as reliable."),
      ("decorative", "The notebooks mattered for the dates they recorded, not for how they looked.")],
     "The notebooks yielded a real finding, so they proved valuable."),
    ("easy", "Sourdough",
     "A sourdough starter is a ______ of wild yeast and bacteria: the yeast makes the bread rise, and the bacteria "
     "produce the acids that give it a sour taste. Neither could do the whole job alone.",
     "partnership",
     [("rivalry", "The two do different parts of one job; the text does not show them competing."),
      ("recipe", "A starter is a living mixture, and the sentence is about how its two members work together."),
      ("byproduct", "The yeast and bacteria make the starter work; they are not left over from something else.")],
     "Each organism does part of the job and neither could do it alone, which describes a partnership."),
    ("easy", "Numbering the Lines",
     "The first telephone directories listed no numbers. Operators knew every subscriber by name and connected calls "
     "by hand. In 1879, during a measles outbreak in Lowell, Massachusetts, a doctor feared that the town's operators "
     "might all fall ill at once. He ______ numbering the lines, so that substitutes could be trained quickly.",
     "suggested",
     [("opposed", "Numbers would let substitutes be trained quickly, which is what the doctor wanted."),
      ("postponed", "His fear called for acting soon, not for putting the change off."),
      ("regretted", "Numbering had not yet been tried, so there was nothing to regret.")],
     "The doctor wanted substitutes who could be trained quickly, so he suggested numbering the lines."),
    ("easy", "Ice in August",
     "Before refrigeration, cooks in cold climates kept winter ice in pits lined with straw. Straw is a poor "
     "conductor of heat, so it ______ the melting, and a well-packed pit could still hold ice in August.",
     "slowed",
     [("caused", "A poor conductor of heat keeps warmth out; it does not melt the ice."),
      ("finished", "Ice that lasts until August has not finished melting."),
      ("revealed", "The straw affected how fast the ice melted, not whether anyone could see it.")],
     "Because straw conducts heat poorly, the ice melted slowly enough to last into summer."),
    ("easy", "The Clock Shop",
     "Luis Ramírez repairs clocks in a shop his grandfather opened in 1961. He says the work has taught him to be "
     "______: a single hurried turn of a screwdriver can strip a brass screw that took an hour to reach.",
     "patient",
     [("ambitious", "The example warns against hurrying; it says nothing about large goals."),
      ("talkative", "Nothing in the example concerns speaking."),
      ("thrifty", "The lesson is about care and time, not about saving money.")],
     "The example shows the cost of hurrying, so the work has taught him to be patient."),
    ("medium", "Quilts on the Wall",
     "Critics once dismissed quilts as mere household goods. The curator Renata Flores argues that this view is "
     "______: the quilts made in one Alabama river community, she notes, use color and asymmetry as deliberately as "
     "any abstract painting of the same decades.",
     "shortsighted",
     [("impartial", "Flores disputes the critics' view; she does not praise it as fair."),
      ("widespread", "The view was once common, but her evidence is meant to show that it is wrong."),
      ("generous", "Calling quilts mere household goods undervalues them.")],
     "Flores offers evidence that the critics missed the quilts' artistry, so she finds their view shortsighted."),
    ("medium", "The Pump Handle",
     "In 1854 the physician John Snow mapped cholera deaths in a London neighborhood and found them clustered around "
     "a single water pump. The map did not prove how the disease spread, but it made the pattern too ______ for "
     "officials to dismiss, and the pump's handle was removed.",
     "conspicuous",
     [("ambiguous", "A pattern that was unclear would have been easy to dismiss."),
      ("trivial", "Officials acted on the pattern, so it was not too slight to matter."),
      ("gradual", "The map showed where deaths occurred, not how slowly they came.")],
     "A cluster around one pump was too plain to ignore: the pattern was conspicuous."),
    ("medium", "The Waggle Dance",
     "Honeybees returning from a rich patch of flowers perform a 'waggle dance' whose angle and length tell other "
     "workers where to fly. The dance is not perfectly accurate, and one might expect its errors to be a flaw. The "
     "biologist Ana Ferreira has proposed that the ______ may be useful, since it would spread foragers across a "
     "whole patch instead of sending them all to one flower.",
     "imprecision",
     [("persistence", "The text is about the dance's errors, not about how long bees keep dancing."),
      ("secrecy", "The dance tells other workers where to fly; it hides nothing."),
      ("efficiency", "The blank names what one might expect to be a flaw, which is the dance's inaccuracy.")],
     "The blank refers back to the dance's errors, so 'imprecision' is the word."),
    ("medium", "Better Dialogue",
     "The novelist's early reviewers praised her plots and complained about her dialogue, which they found stiff. "
     "Her later books ______ the criticism: the conversations in them are quick, funny, and full of interruptions.",
     "addressed",
     [("repeated", "The later dialogue is lively, so the fault was not repeated."),
      ("invited", "The later books fixed the fault; they did not ask for more complaints."),
      ("exaggerated", "Quick and funny conversations are the opposite of the stiffness reviewers disliked.")],
     "The later books fix the fault the reviewers named, so they addressed the criticism."),
    ("medium", "Every Gram",
     "Because the cost of sending a satellite into orbit depends heavily on its weight, engineers are ______ with "
     "mass. A bracket that would be cast in steel on Earth may be redesigned as a titanium lattice that does the same "
     "work at a third of the weight.",
     "economical",
     [("lavish", "Cutting a bracket to a third of its weight is the opposite of spending mass freely."),
      ("inconsistent", "The example shows a steady aim, saving weight."),
      ("secretive", "Nothing in the text concerns keeping designs hidden.")],
     "Redesigning a part to save weight shows engineers using as little mass as they can."),
    ("medium", "Tide Pools",
     "Tide pools look calm, but the animals in them live under ______ conditions. Twice a day the water that covers "
     "them drains away, and within a few hours a pool's temperature and saltiness can swing more widely than the "
     "open ocean's do in a year.",
     "volatile",
     [("uniform", "Wide swings in temperature and saltiness are the opposite of uniform."),
      ("sheltered", "Animals left exposed twice a day are not sheltered."),
      ("stagnant", "The water drains and returns twice a day, and conditions keep changing.")],
     "Conditions that swing widely within hours are volatile."),
    ("medium", "Late Fees",
     "When the city library stopped charging late fees, some of its staff predicted that books would vanish. "
     "Instead, more overdue items came back in the following year, and thousands of lapsed cardholders returned. The "
     "fees, it turned out, had not ______ lateness so much as kept embarrassed borrowers away.",
     "deterred",
     [("rewarded", "A fee is a penalty, and nothing suggests it paid people to be late."),
      ("measured", "The sentence is about what the fees did to behavior, not about counting it."),
      ("excused", "Charging for lateness does not excuse it.")],
     "Lateness did not get worse without fees, so the fees had not discouraged, or deterred, it."),
    ("medium", "Stage Directions",
     "The playwright's stage directions are famously ______. Where another writer might note that a character crosses "
     "to the window, she specifies the pace of the walk, the hand that parts the curtain, and how long the silence "
     "lasts.",
     "exacting",
     [("sparse", "Directions that specify pace, hand and timing are full, not thin."),
      ("improvised", "Such detail is planned in advance."),
      ("conventional", "The text contrasts her with what another writer might do.")],
     "Directions that fix every detail demand precision: they are exacting."),
    ("hard", "The Canal and the Mills",
     "The historian does not claim that the canal caused the town's growth; her argument is more ______. She shows "
     "that the canal lowered the cost of shipping grain, that cheaper shipping drew two mills to the riverbank, and "
     "that the mills, not the canal itself, drew workers.",
     "nuanced",
     [("sweeping", "A sweeping argument would credit the canal outright, which she declines to do."),
      ("tentative", "She 'shows' each step, which is not the language of a hesitant claim."),
      ("conventional", "Nothing says her account is the usual one; the text stresses how carefully it distinguishes causes.")],
     "She separates direct from indirect causes step by step, which makes the argument nuanced."),
    ("hard", "Lichen Clocks",
     "Lichens grow so slowly, and at such a steady rate, that geologists use them as clocks. By measuring the widest "
     "lichen on a boulder left by a retreating glacier, a researcher can estimate how long the rock has been exposed. "
     "The method assumes that the largest lichen ______ the surface soon after the ice withdrew.",
     "colonized",
     [("eroded", "The method depends on when the lichen began to grow on the rock, not on wearing it away."),
      ("resembled", "Looking like the surface would say nothing about how long the lichen had grown."),
      ("abandoned", "A lichen that had left the rock could not be measured on it.")],
     "The estimate works only if the lichen settled on the rock soon after it was exposed: it colonized the surface."),
    ("hard", "A Second Symphony",
     "Reviewers called the composer's second symphony ______, and they did not mean it kindly: nearly every theme in "
     "it, they pointed out, could be traced to a work by one of her teachers.",
     "derivative",
     [("ambitious", "The complaint is that the themes were borrowed, not that the work aimed too high."),
      ("austere", "Nothing is said about the music being plain or severe."),
      ("inventive", "Themes traced to her teachers are the opposite of inventive, and the word would be praise.")],
     "Themes traceable to her teachers make the work derivative, an unkind word for unoriginal."),
    ("hard", "Bleached Coral",
     "A coral reef's colors come from algae living inside the coral's tissue. When the water grows too warm, the "
     "coral expels the algae and turns white. The loss is not immediately fatal, but it is ______: without the sugars "
     "the algae supplied, the coral slowly starves unless cooler water returns.",
     "debilitating",
     [("cosmetic", "Slow starvation is more than a change in appearance."),
      ("deliberate", "The sentence describes the harm of the loss, not an intention behind it."),
      ("negligible", "A loss that leads to starvation is not too small to matter.")],
     "The loss weakens the coral until it starves, so it is debilitating."),
    ("hard", "A Coin-Flip Bet",
     "Economists once assumed that people weigh a gain and a loss of the same size equally. Experiments suggest "
     "otherwise: most subjects refuse a coin-flip bet that could cost them $100 unless it could win them about "
     "$200. The pain of losing appears to ______ the pleasure of winning.",
     "outweigh",
     [("mirror", "If the two feelings matched, a bet with the larger prize would be accepted."),
      ("postpone", "The experiment compares the strength of two feelings, not their timing."),
      ("produce", "Losing does not create the pleasure of winning.")],
     "People turn down a bet whose prize exceeds its cost, so losing must weigh more than winning."),
    ("hard", "The Border Clause",
     "The treaty's language was ______ by design. Each government could tell its own public that the border question "
     "had been settled in its favor, and for a decade neither tested the claim.",
     "ambiguous",
     [("meticulous", "Exact wording would not let both sides claim to have won."),
      ("hostile", "Wording that both governments could present as a victory was not unfriendly to either."),
      ("obsolete", "The treaty was new, and its wording served its purpose for a decade.")],
     "Only wording open to two readings lets each side claim victory: it was ambiguous."),
    ("hard", "Life at the Vents",
     "For most of the twentieth century, textbooks described the deep seafloor as a biological desert. The 1977 "
     "discovery of dense communities of tube worms and clams around hot vents on the Galápagos Rift ______ that "
     "picture: here was abundant life with no sunlight at all.",
     "overturned",
     [("confirmed", "Abundant life contradicts the idea of a desert."),
      ("anticipated", "A later discovery cannot come before the earlier picture it changed."),
      ("illustrated", "The communities were a counterexample to the old picture, not an example of it.")],
     "Dense life where a desert was expected reversed the old picture: the discovery overturned it."),
    ("hard", "Two Finches",
     "Because the two species of finch look nearly identical, early naturalists assumed they were one. Their songs, "
     "however, differ, and females respond only to the song of their own kind. The birds' similar appearance had "
     "______ a real division.",
     "masked",
     [("caused", "Looking alike did not create the division between the species."),
      ("narrowed", "The division was there all along; appearance only kept naturalists from seeing it."),
      ("imitated", "An appearance cannot copy a division between species.")],
     "The likeness hid a difference that was there all along: it masked the division."),
]

# (tier, title, text ending in a blank, right completion, [(wrong, why)], explanation)
COMPLETIONS = [
    ("easy", "Otters and Kelp",
     "Sea otters eat sea urchins, and sea urchins eat kelp. Along one stretch of coast, otters were hunted until none "
     "remained; a century later they were brought back. Divers who surveyed the area before and after the otters' "
     "return would therefore most likely have found that ______",
     "kelp was more plentiful once the otters were back.",
     [("urchins were more plentiful once the otters were back.", "Otters eat urchins, so urchins should have become fewer."),
      ("kelp had vanished because the otters fed on it.", "Otters eat urchins, not kelp."),
      ("the otters' return left the number of urchins unchanged.", "A returning predator of urchins should reduce them.")],
     "More otters means fewer urchins, and fewer urchins means more kelp."),
    ("easy", "Saturday Bread",
     "A bakery bakes the same number of loaves every day. It sells out by ten o'clock on Saturdays but has loaves "
     "left over on weekdays. The owner has checked her receipts: the average customer buys the same amount of bread "
     "on every day of the week. The Saturday shortage must therefore come from ______",
     "a larger number of customers on Saturdays.",
     [("customers buying more bread apiece on Saturdays.", "The receipts show the same average purchase every day."),
      ("fewer loaves being baked on Saturdays.", "The bakery bakes the same number every day."),
      ("higher prices keeping weekday customers away.", "Nothing is said about prices, and this would not explain selling out.")],
     "With the same supply and the same purchase per customer, only more customers can explain selling out."),
    ("easy", "Ink That Eats the Page",
     "Ink made from oak galls was used across Europe for more than a thousand years. It goes on pale and darkens as "
     "it reacts with air, and over centuries its acid can eat through the page. A manuscript whose letters have "
     "turned to holes was therefore probably ______",
     "written in this kind of ink long ago.",
     [("stored where no air could reach it.", "Air is what darkens the ink; keeping air out would not make holes."),
      ("copied recently from an older book.", "The acid needs centuries to eat through a page."),
      ("written in an ink that never darkened.", "The ink described does darken, and darkening is not what makes holes.")],
     "Holes in place of letters point to an acid ink that has had centuries to work."),
    ("easy", "A Night's Rest",
     "A hummingbird may visit a thousand or more flowers in a day. At night, when it cannot feed, its body "
     "temperature falls and its heartbeat slows dramatically. This nightly state most likely serves to ______",
     "save energy until the bird can feed again.",
     [("keep the bird warm when the night air turns cold.", "The bird's temperature falls in this state; it does not rise."),
      ("help the bird find flowers in the dark.", "The text says the birds cannot feed at night."),
      ("speed up the digestion of the last meal.", "A slowed body digests more slowly, and nothing suggests this aim.")],
     "A bird that cannot eat for hours lowers its energy use by slowing down."),
    ("medium", "Forty Words",
     "Researchers gave two groups of volunteers the same list of forty words to learn. One group studied the list "
     "four times. The other studied it once and then took three practice tests on it, without being told the "
     "answers. A week later the tested group remembered far more words. The result suggests that ______",
     "trying to recall material strengthens memory more than rereading it does.",
     [("reading a list four times is the most reliable way to commit it to memory.", "The group that reread remembered less."),
      ("practice tests help only when the answers are supplied afterward.", "The tested group was not told the answers and still did better."),
      ("words are forgotten at the same rate however they are learned.", "The two groups remembered different amounts after a week.")],
     "The group that practiced recalling remembered more than the group that reread."),
    ("medium", "Facing the River",
     "Most of the town's nineteenth-century houses face the river, with their grandest rooms and largest windows on "
     "that side. The road behind them, now the main street, was then a muddy track used for deliveries. A visitor who "
     "admires the plain street fronts today is therefore looking at ______",
     "what the builders treated as the backs of the houses.",
     [("the side that the builders meant visitors to see.", "The grand rooms and windows face the river, not the street."),
      ("walls that were added long after the houses were built.", "Nothing says the street side was built later."),
      ("the rooms in which the owners once received guests.", "The grandest rooms are on the river side.")],
     "The street was a delivery track, so the street side was the back."),
    ("medium", "Formed by Chance",
     "A vaccine trial enrolled 10,000 people. Half received the vaccine and half a placebo, and neither the "
     "volunteers nor the nurses knew who had received which. Because the two groups were formed by chance and were "
     "treated alike in every other way, a large difference in illness between them could most reasonably be "
     "attributed to ______",
     "the vaccine itself.",
     [("what the volunteers expected.", "No volunteer knew which shot he or she had received."),
      ("the nurses' choice of patients.", "Chance, not the nurses, decided who was in each group."),
      ("differences in the groups' ages.", "Groups formed by chance from 10,000 people will be alike in age.")],
     "Chance assignment and blinding rule out the other explanations, leaving the vaccine."),
    ("medium", "A Missionary's Word List",
     "The language of an island's first settlers survives in only a few hundred words written down by a missionary in "
     "1840. Many of the words concern fishing, canoes, and tides; almost none concern farming. Historians wary of "
     "such evidence point out that the list may tell us less about the settlers than about ______",
     "what the missionary happened to ask about.",
     [("how the settlers cleared and farmed their land.", "The list has almost no farming words."),
      ("which crops grew best in the island's soil.", "The list has almost no farming words, and the historians' doubt is about the list itself."),
      ("why the settlers later gave up fishing.", "Nothing says they gave up fishing.")],
     "A list made by one visitor reflects that visitor's questions as much as the speakers' lives."),
    ("medium", "Trees on Request",
     "Street trees cool a city, but not evenly. In one survey, wealthier districts had three times the tree cover of "
     "poorer ones and were several degrees cooler on summer afternoons. Under an earlier program that planted trees "
     "wherever residents asked for them, most requests came from the wealthier districts. Critics argue that a new "
     "program of the same kind would ______",
     "send most new trees to districts that already have the most.",
     [("give the poorer districts three times as many trees.", "Most requests came from wealthier districts, not poorer ones."),
      ("cool every district of the city by the same amount.", "Trees planted mostly in one kind of district would not cool all alike."),
      ("end the difference in summer temperature between rich and poor districts.", "Planting where cover is already greatest would widen the difference.")],
     "If requests come mostly from leafy districts, planting on request adds trees where they are already common."),
    ("medium", "Willows and Wolves",
     "Wolves were absent from the valley for seventy years. During that time elk browsed the young willows along the "
     "streams so heavily that few grew taller than a person's knee. If browsing by elk was what kept the willows "
     "short, then in the years after wolves returned and elk began avoiding the streams, the willows should have "
     "______",
     "grown taller along the streams.",
     [("died out along the streams.", "Less browsing would help the willows, not kill them."),
      ("stayed about knee-high.", "If browsing kept them short, less browsing should let them grow."),
      ("been browsed more heavily.", "The elk began avoiding the streams.")],
     "Remove the browsing and, if browsing was the cause, the willows grow."),
    ("hard", "Sponges Under the Ice",
     "Glass sponges on the Antarctic seafloor were thought to grow and multiply very slowly. Then an ice shelf "
     "collapsed. Sunlight reached water that had long been dark, the tiny algae on which seafloor life there depends "
     "for food could grow, and between two surveys made four years apart the sponges roughly tripled in number. The finding implies that the sponges' slow growth had been ______",
     "a response to scarce food, not a fixed trait.",
     [("a fixed trait that no change in their surroundings could alter.", "The sponges grew quickly once conditions changed."),
      ("caused by too much light under the ice.", "The water under the ice shelf was dark."),
      ("a sign that the sponges were dying out.", "The sponges multiplied when conditions changed, which dying animals would not do.")],
     "Once food arrived, the sponges multiplied quickly, so it was conditions, not the animals' nature, that had held them back."),
    ("hard", "The Jar of Coins",
     "In a well-known classroom auction, students bid for a jar of coins whose total value none of them knows. In "
     "one series of such auctions the students' average estimate of the jar's value was well below the true value, "
     "yet the average winning bid was above it. The winner, in other words, tends to be ______",
     "the bidder who most overestimated the jar's worth.",
     [("the bidder whose estimate was nearest the truth.", "The winning bid was above the true value, so the winner had not judged the jar most accurately."),
      ("the bidder who knew the most about coins.", "Nothing links winning to knowledge; the winning bid is too high."),
      ("the bidder who placed the final bid.", "The winner is the highest bidder, whatever the order of bidding.")],
     "When most guesses fall low and the winning bid is still too high, the winner is the one who overshot furthest."),
    ("hard", "Roundabouts",
     "A city replaced the traffic signals on a four-lane avenue with roundabouts. Crashes at the intersections became "
     "slightly more frequent, but injuries fell by two thirds. Since vehicles pass through a roundabout slowly and "
     "strike one another at shallow angles, the most plausible explanation is that ______",
     "the crashes that still occur are far less violent.",
     [("drivers now avoid the avenue altogether.", "Crashes became slightly more frequent, so traffic did not disappear."),
      ("roundabouts prevent nearly all collisions between vehicles.", "Crashes became more frequent, not fewer."),
      ("fewer people are riding in each vehicle.", "Nothing suggests a change in how many people ride; speed and angle are what the text names.")],
     "Slow, glancing collisions hurt fewer people even when there are more of them."),
    ("hard", "Scraped Parchment",
     "Medieval scribes sometimes scraped the ink from an old parchment and wrote a new text over it. Under "
     "ultraviolet light the erased writing can often be read again. A library that owns such a manuscript therefore "
     "possesses ______",
     "two texts, one of which its makers meant to discard.",
     [("a forgery made to pass for an older book.", "Reusing parchment was thrift, not deception."),
      ("one text copied twice by the same scribe.", "The new text replaced a different, older one."),
      ("a book in which neither text can be read.", "The new text is readable, and the old one often is under ultraviolet light.")],
     "The page carries the later text and, recoverably, the earlier one that was scraped away."),
    ("hard", "The Account Book",
     "Two historians read the same merchant's account book. One notes that it records no purchases of sugar after "
     "1791 and concludes that the merchant joined that year's boycott of sugar grown by enslaved workers. The other "
     "observes that the book's later pages are water-damaged and partly illegible. The second historian's point "
     "matters because it suggests that ______",
     "the missing sugar entries may reflect unreadable pages, not a choice.",
     [("the merchant sold more sugar after 1791 than before.", "Illegible pages cannot show that sales rose."),
      ("the boycott began earlier than the first historian assumed.", "The damage concerns what can be read in the book, not the date of the boycott."),
      ("the account book was kept by a clerk and not by the merchant himself.", "Water damage says nothing about who kept the book.")],
     "If later pages cannot be read, the absence of entries is not evidence that purchases stopped."),
]

SUPPORT = "Which finding, if true, would most directly support {whose}?"
WEAKEN = "Which finding, if true, would most directly weaken {whose}?"

# (tier, title, text, question, right finding, [(wrong, why)], explanation)
EVIDENCE = [
    ("easy", "Robins at Night",
     "Tamsin Okafor has noticed that the robins in her city often sing at night. She hypothesizes that they do so "
     "because daytime traffic drowns out their songs.",
     SUPPORT.format(whose="Okafor's hypothesis"),
     "Robins sing at night more often in the noisiest neighborhoods than in quiet ones.",
     [("Robins in the city are slightly heavier, on average, than robins in the nearby countryside.", "Body weight has no bearing on why the birds sing at night."),
      ("Night singing is equally common in the city's noisy neighborhoods and its quiet ones.", "This would count against noise as the cause."),
      ("Robins in the city sing more in spring than in autumn, both by day and by night.", "A seasonal pattern says nothing about daytime noise.")],
     "If noise is the cause, night singing should be most common where days are loudest."),
    ("easy", "Water in the Machines",
     "A school replaced the sodas in its vending machines with water. The principal argues that the change has "
     "reduced the amount of sugar its students consume.",
     WEAKEN.format(whose="the principal's argument"),
     "Soda sales at the shop across the street rose by about as much as the machines had sold.",
     [("Students bought far more water from the machines than the school had expected them to.", "Buying water is consistent with consuming less sugar."),
      ("A bottle of water from the machines costs students less than a can of soda once did.", "Price does not show whether students still drink soda."),
      ("A neighboring school made the same change a year earlier and has kept it in place since.", "Another school's change says nothing about these students' sugar.")],
     "If students simply buy their soda across the street, they consume as much sugar as before."),
    ("easy", "Coffee Grounds",
     "A gardener believes that a ring of used coffee grounds keeps slugs away from her lettuce. For two summers she "
     "has spread grounds around every row and has seen little damage.",
     SUPPORT.format(whose="the gardener's belief"),
     "In one bed, rows ringed with grounds lost far fewer leaves to slugs than rows left bare.",
     [("Slugs are most active in her garden on damp nights in late spring and early summer.", "When slugs are active says nothing about coffee grounds."),
      ("Her lettuce grew faster this year than it did in the year before she began.", "Faster growth could have many causes and is not about slugs."),
      ("Coffee grounds darken the soil where they are spread.", "The color of the soil is not evidence about slugs.")],
     "A side-by-side comparison in the same bed isolates the effect of the grounds."),
    ("medium", "Shell Beads",
     "Archaeologists found beads made from the shells of a sea snail at a site 400 kilometers inland. One researcher "
     "argues that the beads arrived as finished goods and were not made at the inland site from shells brought "
     "there whole.",
     SUPPORT.format(whose="the researcher's argument"),
     "Half-finished beads and shell scraps are common at coastal sites and absent from the inland one.",
     [("The beads were pierced with stone drills of a kind found at inland and coastal sites alike.", "A drill used in both places does not show where the beads were made."),
      ("The snail whose shells were used is still common along that stretch of the coast today, as it was then.", "The snail's abundance says nothing about where its shells were worked."),
      ("People lived at the inland site, on and off, for a period of several centuries.", "The length of occupation does not show where the beads were made.")],
     "Making beads leaves waste. Waste at the coast and none inland means the beads were made at the coast."),
    ("medium", "The Four-Day Week",
     "A company adopted a four-day workweek last year. Its managers claim that the shorter week has made employees "
     "more productive, pointing to a rise in output per employee.",
     WEAKEN.format(whose="the managers' claim"),
     "Output per employee rose just as much at similar companies that kept a five-day week.",
     [("Employees say in surveys that they enjoy the longer weekends and feel more rested.", "Enjoyment does not bear on whether the schedule raised output."),
      ("The company hired twenty new employees over the course of the year.", "Output per employee already allows for the number of employees."),
      ("Output per employee was measured in the same way in both years.", "Consistent measurement makes the rise more believable, not less.")],
     "If output rose just as much without the shorter week, the shorter week is not the reason."),
    ("medium", "A Red Warning",
     "A certain frog sits in the open on the forest floor and makes little effort to hide. The biologist Luiza "
     "Carvalho proposes that its bright red skin warns predators that the frog is poisonous.",
     SUPPORT.format(whose="Carvalho's proposal"),
     "Birds that have once tried to eat the frog later avoid red clay models but attack brown ones.",
     [("The frog is active mainly during the day, when most of the birds that hunt by sight are also active.", "Daytime activity would let the color be seen but does not show that predators heed it."),
      ("The frog's tadpoles, which live in small pools of rainwater, are a dull brown.", "The color of tadpoles is not evidence about what the adults' red does."),
      ("Red frogs of this species and brown frogs of another are found in the same streams.", "Sharing a stream says nothing about how predators treat red.")],
     "A warning works only if predators learn to avoid the color, which the models test."),
    ("medium", "I Goed",
     "Some linguists have argued that children learn grammar mainly by imitating the sentences they hear from "
     "parents and older children. On this view, a child's speech is a patchwork of remembered phrases.",
     WEAKEN.format(whose="these linguists' argument"),
     "Young children say 'I goed' and 'two mouses,' forms that the adults around them never use.",
     [("Children who hear more speech at home tend, on average, to begin speaking at an earlier age.", "This fits the idea that hearing speech matters."),
      ("Children repeat songs and nursery rhymes word for word, often before they understand them.", "Exact repetition is imitation, which the argument predicts."),
      ("Adults use shorter and simpler sentences when they talk to small children.", "How adults speak does not show how children learn.")],
     "Forms that children never hear cannot have been imitated; they show a rule being applied."),
    ("medium", "The Footbridge",
     "A city official claims that a footbridge opened last spring has brought more shoppers to the market on the "
     "river's east bank, noting that the market counted more visitors this year than last.",
     WEAKEN.format(whose="the official's claim"),
     "The market's visitor count had risen by the same amount in each of the three years before.",
     [("Shoppers interviewed at the market say that the bridge shortens their walk from the west bank.", "A shorter walk is consistent with the bridge drawing shoppers."),
      ("The bridge cost less to build than the city had planned, and it opened two months early.", "Its cost has nothing to do with the number of shoppers."),
      ("Several new stalls selling bread and vegetables opened at the market this year.", "New stalls do not show that the rise would have happened without the bridge.")],
     "A rise that was already under way at the same rate cannot be credited to the bridge."),
    ("hard", "Lanes or Weather",
     "Cycling in the city rose sharply last year. An economist argues that the city's new bike lanes, not the "
     "unusually mild winter, explain the rise.",
     SUPPORT.format(whose="the economist's argument"),
     "Cycling rose sharply on streets that got lanes and hardly at all on similar streets that did not.",
     [("Cycling rose as sharply in a nearby city that had the same mild winter and built no new bike lanes at all.", "This would point to the weather, not the lanes."),
      ("The winter was the mildest the city had recorded in more than a decade, with almost no snow.", "A mild winter is the rival explanation."),
      ("Most cyclists surveyed said that they approved of the new lanes and wanted more of them.", "Approval does not show that the lanes caused more cycling.")],
     "The same winter fell on every street, so a difference between streets points to the lanes."),
    ("hard", "Who Wrote the Pamphlet",
     "A historian contends that a pamphlet published anonymously in 1774 was written by its printer, Josiah Reed, "
     "and not by the lawyer usually credited with it.",
     SUPPORT.format(whose="the historian's contention"),
     "A corrected draft of the pamphlet's opening pages survives in Reed's handwriting.",
     [("Reed's shop printed several other pamphlets for the lawyer in the same year.", "Printing the lawyer's work does not show that Reed wrote this one."),
      ("The lawyer was known to agree with the views that the pamphlet expresses.", "Agreement fits the usual attribution to the lawyer."),
      ("The pamphlet sold more copies than anything else Reed's shop printed.", "Sales say nothing about authorship.")],
     "A corrected draft in Reed's own hand is direct evidence that he composed the text."),
    ("hard", "Folding Leaves",
     "The leaves of a certain bean plant fold together at night. Researchers proposed that folding keeps the leaves "
     "warm by exposing less of their surface to the cold night air.",
     WEAKEN.format(whose="the researchers' proposal"),
     "Leaves pinned open through the night were no colder by morning than leaves that had folded.",
     [("The leaves fold more tightly on cold nights than they do on mild ones.", "Tighter folding in the cold fits the idea that folding conserves warmth."),
      ("Related plants growing in the same field also fold their leaves together soon after the sun sets.", "That relatives fold says nothing about what folding does."),
      ("The leaves unfold within an hour of sunrise and stay open until the light begins to fade.", "When the leaves reopen does not test whether folding keeps them warm.")],
     "If open leaves stay as warm as folded ones, folding is not what conserves the heat."),
    ("hard", "The Gray Canvases",
     "The grays and dull blues of a painter's late canvases are usually read as expressions of grief after her "
     "sister's death in 1931. A critic argues instead that the change had a practical cause: the painter could no "
     "longer afford bright pigments.",
     SUPPORT.format(whose="the critic's argument"),
     "Her account books show that she stopped buying costly reds and yellows in 1929.",
     [("Her letters of 1931 and 1932 speak often of her sister and of the house they had shared.", "Letters about her sister fit the usual reading, grief."),
      ("Several painters she admired also worked mainly in grays and dull blues.", "Admired painters suggest influence, a third explanation, not cost."),
      ("Her late canvases are a good deal larger than the ones she painted when she was young.", "The size of the canvases says nothing about why the colors changed.")],
     "She gave up the costly colors two years before her sister died, which grief cannot explain and a shortage of money can."),
]

MAIN = "Which choice best states the main idea of the text?"
PURPOSE = "Which choice best states the main purpose of the text?"
STRUCTURE = "Which choice best describes the overall structure of the text?"

# (skill, tier, title, text, question, right, [(wrong, why)], explanation)
#   skill is "main_idea" or "structure" (text structure and purpose)
IDEAS = [
    ("main_idea", "easy", "Singing Dunes",
     "Certain desert dunes hum or boom, at times as loudly as 105 decibels. The sound does not come from the wind "
     "itself: it accompanies sand slumping or sliding down the dune, whether the wind or a person walking near the "
     "crest sets the sand moving. Only dunes whose grains are round, of a certain size, and at a certain humidity "
     "will sing.",
     MAIN,
     "Some dunes make sound when sand of a particular kind slides down them.",
     [("Wind blowing across the crests of desert dunes is itself what makes them hum.", "The text says the sound comes from sliding sand, not from the wind itself."),
      ("The booming of dunes reaches 105 decibels in every one of the world's deserts.", "Only certain dunes sing, and only at times so loudly."),
      ("People walking on dunes are the main cause of their sounds.", "A person can start the sound, but so can the wind.")],
     "The text explains what the sound is, what starts it, and which dunes can make it."),
    ("main_idea", "easy", "The Last Bookmobile",
     "Carmen Ibarra drives the last bookmobile in her county. Twice a month she parks at a crossroads store forty "
     "miles from the nearest library and stays until dark. She says the children come for the picture books, but "
     "their grandparents come to use the van's internet connection to see a doctor by video.",
     MAIN,
     "A bookmobile serves a remote community in more ways than lending books.",
     [("Children in a remote county prefer picture books to every other kind of book.", "The children's choice is one detail, not the point."),
      ("A county has closed every one of its libraries but one.", "The text mentions the nearest library, not closures."),
      ("Driving a bookmobile means working long hours after dark.", "She stays until dark, but her hours are not the subject.")],
     "The last sentence shows the van meeting a need that has nothing to do with books."),
    ("main_idea", "medium", "Paper Cuts",
     "Paper cuts hurt more than their size suggests. Fingers are crowded with pain receptors, and the thin edge of a "
     "sheet of paper stimulates many of them in a small area. The cut is also too shallow to bleed much, so the "
     "receptors stay exposed to the air and go on hurting.",
     MAIN,
     "Several features of paper cuts combine to make them unusually painful.",
     [("Paper cuts are more dangerous than deeper wounds are.", "The text is about pain, not danger."),
      ("Fingertips heal more slowly than the skin on other parts of the body does.", "Nothing is said about healing."),
      ("The edge of a sheet of paper is sharper than a knife's.", "The text calls the edge thin; it compares it with nothing.")],
     "Each sentence after the first gives one reason for the pain."),
    ("main_idea", "hard", "What a Map Keeps",
     "A map is often praised for being accurate, as though accuracy were a single thing. But a subway map that showed "
     "every curve of the track at true scale would be harder to use than the familiar diagram of straight lines and "
     "evenly spaced stops. The diagram distorts distance and direction in order to keep the one thing a rider needs: "
     "the order of the stations and where the lines cross.",
     MAIN,
     "A map can serve its users better by giving up some kinds of accuracy.",
     [("Subway maps are less accurate than maps of city streets.", "Street maps are not mentioned, and the point is not a ranking."),
      ("Riders would find a subway map drawn to true scale easier to use.", "The text says such a map would be harder to use."),
      ("A map that distorts distance cannot be relied on for travel.", "The diagram distorts distance and is still what a rider needs.")],
     "The subway diagram is the example: it is useful because of what it leaves out."),
    ("structure", "medium", "Why Honey Keeps",
     "Honey thousands of years old has been found by archaeologists and judged still fit to eat. Honey contains so "
     "little water, and so much sugar, that most microbes cannot grow in it. Bees also add an enzyme that produces small amounts "
     "of hydrogen peroxide. Few foods are so thoroughly protected against spoilage.",
     "Which choice best describes the function of the second sentence in the text as a whole?",
     "It gives a first reason for the claim made in the opening sentence.",
     [("It questions whether the claim made in the first sentence is true.", "The sentence supports the claim."),
      ("It describes how bees produce the honey named in the first sentence.", "It explains why honey keeps, not how it is made."),
      ("It names an exception to the statement made in the last sentence.", "It is an instance of that protection, not an exception.")],
     "The first sentence says honey can last; the second begins to explain why."),
    ("structure", "medium", "The Canal Opens",
     "When the Erie Canal opened in 1825, the cost of moving goods between the Great Lakes and New York City fell by "
     "about 95 percent. Farmers hundreds of miles inland could suddenly sell to the coast, and the port of New York "
     "became, in effect, the Atlantic port for the whole Midwest.",
     PURPOSE,
     "To show how a drop in shipping costs changed where goods could be sold",
     [("To explain how the Erie Canal was dug and how New York State paid for it", "Neither the digging nor the financing is described."),
      ("To argue that canals were cheaper to build than roads were", "The text compares the cost of shipping, not of building."),
      ("To compare the port of New York City with the ports of the Great Lakes", "The Great Lakes are where the goods came from; no ports there are compared.")],
     "Cost, then reach, then result: the text traces the effect of cheaper shipping."),
    ("structure", "medium", "After the Elms",
     "Elm trees once lined the streets of nearly every town in the eastern United States. A fungus carried by bark "
     "beetles killed most of them between the 1930s and the 1980s. Cities that had planted nothing else found whole "
     "avenues bare within a few summers. The lesson usually drawn is that a street planted with a single kind of "
     "tree can be emptied by a single disease.",
     "Which choice best describes the function of the last sentence in the text as a whole?",
     "It states a lesson drawn from the events described before it.",
     [("It explains how the fungus mentioned earlier is carried.", "The second sentence does that."),
      ("It offers evidence that the elms have since recovered.", "Recovery is not mentioned."),
      ("It questions whether the losses were as severe as they were first reported to be.", "The lesson takes the losses seriously.")],
     "The lesson follows from what happened to cities that planted only elms."),
    ("structure", "hard", "The Tongue Map",
     "For most of the twentieth century, textbooks showed a map of the tongue with separate zones for sweet, sour, "
     "salty, and bitter. The map grew out of a misreading of a German study of 1901, which had reported only slight "
     "differences in sensitivity. Experiments since then have shown that every taste can be detected wherever there "
     "are taste buds.",
     STRUCTURE,
     "It describes a long-accepted idea, traces it to an error, and reports what later experiments found.",
     [("It describes a discovery, explains why scientists rejected it, and predicts that they will accept it.", "The idea was accepted, not rejected, and nothing is predicted."),
      ("It lists four tastes, ranks them by how easily they are detected, and names the most sensitive zone.", "No ranking is given, and the zones are what the text denies."),
      ("It poses a question about taste, reviews two answers, and concludes that neither can be tested.", "The text reports experiments that settled the matter.")],
     "Accepted idea, source of the error, later finding: the three sentences in order."),
    ("structure", "hard", "Mary Anning",
     "It is tempting to call the nineteenth-century fossil collector Mary Anning an amateur, since she had no formal "
     "training and sold what she found to make a living. Yet the geologists who bought her fossils relied on her to "
     "identify the bones, and several of their published descriptions repeat her conclusions without naming her.",
     PURPOSE,
     "To suggest that a label often applied to Anning understates her expertise",
     [("To explain how Anning taught herself to find fossils and sell them", "How she learned is not described."),
      ("To argue that the fossils Anning sold were wrongly identified", "The geologists relied on her identifications."),
      ("To describe the geologists under whom Anning received her training", "She had no formal training.")],
     "'It is tempting ... Yet' sets up the label and then gives reasons to doubt it."),
]

# (tier, topic, notes, [(goal, right sentence, [wrong sentences])])
#   Every wrong sentence is accurate and drawn from the same notes; it misses the goal.
NOTES = [
    ("easy", "the Svalbard Global Seed Vault",
     ["The Svalbard Global Seed Vault opened in 2008 on a Norwegian island in the Arctic.",
      "It stores duplicate samples of seeds held by gene banks around the world.",
      "The vault is built into a mountain, where permafrost helps keep the seeds frozen.",
      "In 2015 seeds were withdrawn for the first time, to replace those of a gene bank in Syria that war had made "
      "unreachable."],
     [("explain the vault's purpose to an audience unfamiliar with it",
       "The Svalbard Global Seed Vault, in the Norwegian Arctic, stores duplicate samples of seeds from gene banks around the world.",
       [("The Svalbard Global Seed Vault, which opened in 2008, is built into a mountain on a Norwegian island in the Arctic.",
         "It says where the vault is and when it opened, but not what it is for."),
        ("In 2015, seven years after the Svalbard Global Seed Vault opened in the Arctic, seeds were withdrawn from it for the first time.",
         "A withdrawal is mentioned before a newcomer has been told what the vault keeps, or why."),
        ("Permafrost helps keep the seeds in the Svalbard Global Seed Vault frozen, since the vault is built into a mountain.",
         "This explains how the seeds stay frozen, not why anyone stores them.")]),
      ("give an example of the vault being used as intended",
       "In 2015 seeds were withdrawn from the vault to replace those of a Syrian gene bank that war had made unreachable.",
       [("The vault, which opened in 2008, holds duplicate samples of the seeds that are kept in gene banks around the world.",
         "This states the vault's purpose without an example of its being used."),
        ("Because the vault is built into an Arctic mountain, permafrost helps keep the seeds inside it frozen.",
         "Permafrost is a feature of the site, not a case in which the vault did its job."),
        ("The vault, on a Norwegian island in the Arctic, opened in 2008 and saw its first withdrawal in 2015.",
         "A first withdrawal is mentioned, but the sentence never says what the seeds were needed for.")])]),
    ("easy", "monarch butterflies",
     ["Monarch butterflies east of the Rocky Mountains fly south each autumn to forests in central Mexico.",
      "The trip can be as long as 3,000 miles.",
      "No single butterfly makes the round trip; the return north takes several generations.",
      "The butterflies that fly south live about eight times as long as the summer generations do."],
     [("emphasize the length of the monarchs' journey",
       "Each autumn, monarchs east of the Rockies fly as far as 3,000 miles to reach forests in central Mexico.",
       [("The monarchs that fly south in autumn live about eight times as long as the summer generations do.",
         "This measures how long the butterflies live, not how far they go."),
        ("The monarchs' return north from the forests of central Mexico is completed over several generations.",
         "The trip north is described by the number of generations, with no distance given."),
        ("Monarchs east of the Rocky Mountains leave each autumn for forests that lie in central Mexico.",
         "The start and the end of the journey are named, but nothing shows how long it is.")]),
      ("contrast the generation that migrates south with other generations",
       "Monarchs that fly south in autumn live about eight times as long as summer monarchs do.",
       [("Monarchs east of the Rockies fly as far as 3,000 miles each autumn to reach central Mexico.",
         "The distance of the flight is given, and no other generation is mentioned."),
        ("No single monarch completes the round trip between the north and the forests of central Mexico.",
         "This is about how the round trip is divided up, not about how the generations differ."),
        ("The monarchs' journey north from central Mexico is not made by one butterfly but is spread over several generations.",
         "Several generations share the journey, but nothing sets the southbound one apart from them.")])]),
    ("easy", "the Appalachian Trail",
     ["The Appalachian Trail runs about 2,200 miles from Georgia to Maine.",
      "It was completed in 1937.",
      "Most of the trail is maintained by volunteers from local hiking clubs.",
      "About one in four hikers who set out to walk the whole trail in one season finishes."],
     [("emphasize how hard it is to hike the whole trail",
       "Only about one in four hikers who set out to walk all 2,200 miles of the trail in one season finishes.",
       [("The Appalachian Trail, which runs from Georgia to Maine, has been complete since 1937.",
         "The trail's ends and the year it was finished say nothing about how hard it is to walk."),
        ("Volunteers from local hiking clubs maintain most of the 2,200 miles of the Appalachian Trail between Georgia and Maine.",
         "The length is here, but the sentence is about who maintains the trail."),
        ("The Appalachian Trail was completed in 1937 and is looked after mostly by volunteers.",
         "Neither the age of the trail nor its upkeep shows how few hikers finish it.")]),
      ("explain who looks after the trail",
       "Most of the Appalachian Trail is maintained by volunteers who belong to local hiking clubs.",
       [("The Appalachian Trail, completed in 1937, runs about 2,200 miles from Georgia to Maine.",
         "This describes the trail itself and names nobody who works on it."),
        ("About one in four hikers who try to walk the whole trail in a single season finishes.",
         "The hikers who finish are counted here; the people who maintain the trail are not mentioned."),
        ("Hikers who set out to walk the trail from Georgia to Maine face about 2,200 miles.",
         "It tells what hikers face, not who keeps the trail in order.")])]),
    ("medium", "the Great Molasses Flood",
     ["On January 15, 1919, a storage tank of molasses burst in Boston's North End.",
      "About 2.3 million gallons poured into the streets.",
      "The wave killed 21 people and injured about 150.",
      "Investigators found that the tank's steel walls were too thin for the load.",
      "The lawsuits that followed led Massachusetts to require that engineers approve building plans."],
     [("explain what caused the disaster",
       "The tank that burst in Boston in 1919 had steel walls too thin for the molasses it held, investigators found.",
       [("The tank that burst in January 1919 sent about 2.3 million gallons of molasses into Boston's North End.",
         "How much molasses came out is a result of the burst, not its cause."),
        ("The wave of molasses that swept Boston's North End in 1919 killed 21 people and injured about 150.",
         "The deaths and injuries are what the disaster did, not what caused it."),
        ("After the tank burst in 1919, the lawsuits that followed led Massachusetts to require that engineers approve building plans.",
         "The new requirement came after the flood and cannot explain it.")]),
      ("describe a lasting consequence of the disaster",
       "Lawsuits over the 1919 flood led Massachusetts to require that engineers approve building plans.",
       [("Investigators of the 1919 flood found that the steel walls of the tank were too thin for its load.",
         "Thin walls were the cause of the flood, not something that followed from it."),
        ("The 1919 flood released about 2.3 million gallons of molasses, killing 21 people and injuring about 150.",
         "The deaths and injuries happened on the day itself; the goal asks for a change that lasted."),
        ("The tank of molasses that burst on January 15, 1919, stood in the North End of Boston.",
         "This tells only when and where the tank burst.")])]),
    ("medium", "the painter Hilma af Klint",
     ["Hilma af Klint (1862-1944) was a Swedish painter.",
      "She began making abstract paintings in 1906, several years before Wassily Kandinsky, who is often called the "
      "first abstract painter.",
      "She asked that her abstract work not be shown until twenty years after her death.",
      "An exhibition of her work at the Guggenheim Museum in New York in 2018 and 2019 drew more than 600,000 "
      "visitors."],
     [("challenge a common claim about the history of abstract painting",
       "Although Kandinsky is often called the first abstract painter, af Klint was making abstract paintings by 1906, several years before him.",
       [("Af Klint, a Swedish painter born in 1862, asked that her abstract work be kept from view until twenty years after her death.",
         "Her wish to keep the work hidden does not say when she began, which is what the claim is about."),
        ("More than 600,000 people saw af Klint's paintings at the Guggenheim Museum in New York in 2018 and 2019.",
         "The size of a modern crowd does not show who painted abstract works first."),
        ("Kandinsky is often called the first abstract painter, and af Klint was a Swedish painter who lived from 1862 to 1944.",
         "The common claim is repeated here, and nothing in the sentence contradicts it.")]),
      ("explain why af Klint's abstract work went unseen for decades",
       "Af Klint, who died in 1944, asked that her abstract paintings not be shown until twenty years after her death.",
       [("Af Klint began making abstract paintings in 1906, several years before Kandinsky, who is often called the first to do so.",
         "This is about when she began to paint abstract works, not why people did not see them."),
        ("An exhibition of af Klint's work at the Guggenheim in 2018 and 2019 drew more than 600,000 visitors.",
         "The exhibition shows that the work is seen now; why it was hidden before is not explained."),
        ("Af Klint, a Swedish painter, was born in 1862 and was painting abstract works by 1906.",
         "Two dates in her life are given, but her request to keep the work from view is missing.")])]),
    ("medium", "why cities are warmer than the countryside",
     ["Cities are often several degrees warmer than the countryside around them.",
      "Asphalt and dark roofs absorb sunlight during the day and release the heat at night.",
      "Trees cool the air by shading surfaces and by releasing water vapor.",
      "Some cities coat roofs white so that they reflect more sunlight."],
     [("explain one cause of the difference in temperature",
       "Cities run warmer than the countryside partly because asphalt and dark roofs absorb sunlight and release it at night.",
       [("Cities are often several degrees warmer than the countryside around them, and some of them now coat their roofs white.",
         "The difference is stated again, together with a remedy, but no cause is given."),
        ("Trees cool the air around them in two ways, by shading surfaces and by releasing water vapor.",
         "This explains how trees cool the air, not what makes a city warm."),
        ("White roofs reflect more sunlight than dark ones, which is why some cities have begun to coat roofs.",
         "White roofs are a way to cool a city; the sentence does not say what heats it.")]),
      ("present two ways of cooling a city",
       "A city can be cooled by planting trees, which shade surfaces and release water vapor, and by coating roofs white to reflect sunlight.",
       [("A city is often several degrees warmer than the countryside because its asphalt and dark roofs absorb sunlight by day.",
         "This gives a reason that cities are warm, not a way to cool them."),
        ("The asphalt and dark roofs of a city absorb sunlight during the day and then release the heat at night.",
         "Asphalt and dark roofs are the source of the heat, so no way of cooling appears here."),
        ("Trees shade the surfaces beneath them and release water vapor, and both effects cool the surrounding air.",
         "Trees are only one way; the goal calls for two.")])]),
    ("medium", "New Caledonian crows",
     ["New Caledonian crows live on New Caledonia, a group of islands in the South Pacific.",
      "They shape twigs and leaves into tools, some of them with hooks.",
      "They use the tools to pull insects and their larvae out of logs and crevices.",
      "In one study, four crows raised by hand, none of which had seen an adult crow, all began to use twig tools."],
     [("suggest that the crows' tool use is partly inborn",
       "In one study, four New Caledonian crows raised by hand, none of which had seen an adult crow, all began to use twig tools.",
       [("New Caledonian crows shape twigs and leaves into tools, which they use for pulling insects and their larvae out of logs.",
         "What the crows use their tools for does not show whether the skill is inborn or learned."),
        ("The tools that New Caledonian crows make, some of them with hooks, are used to reach insects in crevices.",
         "The shape and the purpose of the tools leave open how the crows come to make them."),
        ("New Caledonian crows, which live on islands in the South Pacific, make some tools from twigs and others from leaves.",
         "Where the crows live and what they use as material say nothing about how the skill arises.")]),
      ("explain what the crows use their tools for",
       "New Caledonian crows use the tools they make to pull insects and their larvae out of logs and crevices.",
       [("New Caledonian crows, which live on a group of islands in the South Pacific, shape twigs and leaves into tools.",
         "It says what the tools are made of, but not what they are for."),
        ("Some of the tools that New Caledonian crows shape from twigs and leaves have hooks.",
         "The hooks are described without the job that they do."),
        ("Four New Caledonian crows raised by hand in one study all began to use twig tools.",
         "The crows began to use tools, but the sentence does not say for what.")])]),
    ("medium", "kudzu",
     ["Kudzu is a vine native to East Asia.",
      "In the 1930s and 1940s the United States government paid Southern farmers to plant it to control erosion.",
      "The vine can grow as much as a foot a day in summer.",
      "It climbs over trees and shrubs and kills them by blocking sunlight."],
     [("explain how kudzu came to be widespread in the American South",
       "Kudzu spread across the South after the government paid farmers in the 1930s and 1940s to plant it against erosion.",
       [("Kudzu, a vine native to East Asia, can grow as much as a foot a day in summer and climbs over the trees and shrubs near it.",
         "Fast growth helps a vine to spread, but this does not say how kudzu reached the South."),
        ("Kudzu kills the trees and shrubs it climbs over by blocking the sunlight that they need to live.",
         "This is the harm that kudzu does, not the way it came to be there."),
        ("Kudzu is a fast-growing vine from East Asia that blocks sunlight from the plants beneath it.",
         "The origin of the vine and its effect are given; who planted it in the South is missing.")]),
      ("explain how kudzu harms other plants",
       "Kudzu climbs over trees and shrubs and kills them by blocking the sunlight they need.",
       [("Kudzu, a vine native to East Asia, was planted in the South in the 1930s and 1940s.",
         "This tells when the vine was planted, not what it does to its neighbors."),
        ("In summer a kudzu vine can grow as much as a foot in a single day.",
         "The speed of its growth is not yet a harm; what the vine covers is not mentioned."),
        ("The government once paid Southern farmers to plant kudzu in order to control erosion.",
         "The government's purpose is given here, not the effect on other plants.")])]),
    ("hard", "the Antikythera mechanism",
     ["Sponge divers recovered the Antikythera mechanism from an ancient shipwreck off a Greek island in 1901.",
      "It is a set of at least 30 bronze gears, made about 2,100 years ago.",
      "X-ray scans in the 2000s revealed inscriptions that work like a user's manual.",
      "The device tracked the positions of the sun and moon and predicted eclipses.",
      "No geared device of similar complexity is known from the following thousand years."],
     [("emphasize how advanced the mechanism was for its time",
       "With at least 30 bronze gears, the mechanism was more complex than any geared device known from the next thousand years.",
       [("The mechanism, a set of at least 30 bronze gears, was recovered by sponge divers from an ancient shipwreck in 1901.",
         "How and when the gears were found does not show that they were ahead of their time."),
        ("X-ray scans made in the 2000s revealed inscriptions on the mechanism that work like a user's manual.",
         "Writing on the mechanism helped researchers later; it does not compare the device with others of its time."),
        ("The mechanism, made about 2,100 years ago, lay in a shipwreck off a Greek island until sponge divers recovered it in 1901.",
         "Its age and its rescue from the sea say nothing about how complex it was.")]),
      ("explain how researchers learned what the mechanism did",
       "X-ray scans in the 2000s revealed inscriptions on the mechanism that work like a user's manual.",
       [("The mechanism tracked the positions of the sun and moon and could be used to predict eclipses.",
         "This tells what the mechanism did, but not how anyone found that out."),
        ("Sponge divers recovered the mechanism in 1901 from an ancient shipwreck off a Greek island.",
         "The recovery came first; what the parts were for was still unknown."),
        ("No geared device as complex as the mechanism is known from the thousand years after it was made.",
         "This compares the mechanism with later devices and does not mention the research.")])]),
    ("hard", "the Green Belt Movement",
     ["Wangari Maathai founded the Green Belt Movement in Kenya in 1977.",
      "The movement paid rural women a small sum for each tree seedling they planted and kept alive.",
      "It has planted more than 50 million trees.",
      "In 2004 Maathai became the first African woman to receive the Nobel Peace Prize."],
     [("explain how the movement got trees planted",
       "The Green Belt Movement, founded by Maathai in 1977, paid rural Kenyan women for each seedling they planted and kept alive.",
       [("The Green Belt Movement, which Maathai founded in Kenya in 1977, has planted more than 50 million trees.",
         "The number of trees is a result; how people were persuaded to plant them is missing."),
        ("Maathai, who founded the Green Belt Movement in 1977, received the Nobel Peace Prize in 2004.",
         "The founder and her prize are named, but not the way in which the trees got planted."),
        ("In 2004 Maathai, a Kenyan, became the first African woman to be awarded the Nobel Peace Prize.",
         "This is about an honor that Maathai received, not about the planting.")]),
      ("emphasize the scale of what the movement has achieved",
       "Since Maathai founded it in 1977, the Green Belt Movement has planted more than 50 million trees.",
       [("The Green Belt Movement paid rural women a small sum for every seedling that they planted and kept alive.",
         "The payment explains the method, and no figure shows how much was planted."),
        ("Maathai founded the Green Belt Movement in Kenya in 1977 and won the Nobel Peace Prize in 2004.",
         "The dates of the founding and the prize do not show how large the achievement is."),
        ("The Green Belt Movement, founded in Kenya in 1977, worked through rural women who planted seedlings.",
         "Women planted seedlings, but the sentence does not say how many.")])]),
    ("hard", "the Dust Bowl",
     ["In the 1920s farmers plowed up millions of acres of grassland on the southern Great Plains to plant wheat.",
      "An unusually dry period began in 1930.",
      "With no grass roots to hold it, the dry topsoil blew away in dust storms.",
      "Between 1930 and 1940 about 3.5 million people moved out of the Plains states.",
      "In 1935 Congress created the Soil Conservation Service to teach farming methods that hold soil in place."],
     [("explain how farming contributed to the dust storms",
       "Plowing up grassland for wheat left the topsoil with no roots to hold it, so it blew away.",
       [("A dry period began in 1930, and by 1940 about 3.5 million people had moved out of the Plains states.",
         "Drought and departures are described, but not the part that farming played."),
        ("In 1935 Congress set up the Soil Conservation Service, which taught farmers methods that hold soil in place.",
         "This was the government's answer to the storms, not their cause."),
        ("Farmers planted wheat on millions of acres of the southern Great Plains in the 1920s, before the drought.",
         "The planting is mentioned without what it did to the soil.")]),
      ("describe the federal government's response",
       "In 1935 Congress created the Soil Conservation Service to teach farmers methods that hold soil in place.",
       [("In the 1920s farmers plowed up millions of acres of grassland on the southern Great Plains to plant wheat.",
         "This happened before the storms and was the work of farmers, not of the government."),
        ("Dry topsoil with no grass roots to hold it blew away in dust storms after the dry period began in 1930.",
         "This explains what caused the storms and does not mention any response."),
        ("Between 1930 and 1940 about 3.5 million people moved out of the Plains states, where the dry period had begun.",
         "People who left were responding too, but not on behalf of the government.")])]),
    ("hard", "the mathematician Katherine Johnson",
     ["Katherine Johnson worked as a mathematician at NASA and the agency that preceded it from 1953 to 1986.",
      "She calculated the trajectory for Alan Shepard's 1961 flight, the first by an American in space.",
      "Before John Glenn's orbital flight in 1962, he asked that Johnson check the computer's figures by hand.",
      "In 2015 she received the Presidential Medal of Freedom."],
     [("illustrate the trust that astronauts placed in Johnson's work",
       "Before his orbital flight in 1962, John Glenn asked that Johnson check the computer's figures by hand.",
       [("Johnson, who worked at NASA and its predecessor from 1953 to 1986, received the Presidential Medal of Freedom in 2015.",
         "Years of service and a medal show respect in general, not the trust of an astronaut."),
        ("Johnson calculated the trajectory for Alan Shepard's flight of 1961, the first by an American in space.",
         "She did the work for an astronaut's flight, but nothing is said of what he thought of it."),
        ("Johnson worked as a mathematician at NASA and the agency that preceded it for more than thirty years.",
         "The length of her career says nothing about the astronauts.")]),
      ("introduce Johnson and her work to an audience unfamiliar with her",
       "Katherine Johnson, a mathematician at NASA and its predecessor from 1953 to 1986, calculated trajectories for early spaceflights.",
       [("Before his orbital flight in 1962, John Glenn asked that Katherine Johnson check the computer's figures by hand.",
         "A reader who does not know Johnson would not learn who she was or where she worked."),
        ("In 2015, almost thirty years after she left NASA, Katherine Johnson received the Presidential Medal of Freedom.",
         "The medal is mentioned without the work that earned it."),
        ("Alan Shepard's flight of 1961, the first made by an American in space, followed a trajectory that Katherine Johnson had calculated.",
         "The sentence introduces Shepard's flight and mentions Johnson only at the end, without her position.")])]),
]


# Public-domain poems already held, checked and credited for AP Literature
# (lit_texts.py, lit_texts2.py), each short enough to stand as one SAT text.
# (skill, tier, key, question, right, [(wrong, why)], explanation)
_OLDER = {  # texts of the first batch, whose credit lines are in lit_reading.py
    "ozymandias": "Ozymandias · Percy Bysshe Shelley, 1818",
    "fears": "When I Have Fears That I May Cease to Be · John Keats, written 1818",
    "sonnet73": "Sonnet 73 · William Shakespeare, 1609",
    "death": "“Death, be not proud” · John Donne, published 1633",
    "astronomer": "When I Heard the Learn’d Astronomer · Walt Whitman, 1865",
    "mask": "We Wear the Mask · Paul Laurence Dunbar, 1895",
}

POEMS = [
    ("main_idea", "easy", "mother", MAIN,
     "A mother urges her son to keep going by telling him how she has kept climbing through hardship.",
     [("A mother warns her son that the comforts she has enjoyed in her own life will not be there for him.", "Her life, she says, has been hard; she describes no comforts."),
      ("A son recalls his mother's advice and regrets that he did not follow it when he was young.", "The mother is the speaker, and nothing expresses regret."),
      ("A mother describes a grand house she once lived in and the day she was made to leave it.", "The stair is a figure for her life, not a house she lost.")],
     "The stair with tacks and splinters is her hard life; her point is that she is still climbing, and so should he."),
    ("structure", "easy", "uphill", STRUCTURE,
     "It alternates a traveler's questions with reassuring answers from a second voice.",
     [("It describes a journey first from a traveler's point of view and then from an innkeeper's.", "The two voices alternate line by line; the poem is not split into two accounts."),
      ("It presents a traveler's complaint and then a friend's argument for turning back.", "The second voice promises rest at the end; it never advises turning back."),
      ("It lists the hardships of a road in order from the least severe to the most severe.", "The poem is a set of questions and answers, not a list.")],
     "Each question about the road and the inn is answered at once, and every answer reassures."),
    ("main_idea", "easy", "astronomer", MAIN,
     "The speaker finds more in looking silently at the stars than in a lecture that analyzes them.",
     [("The speaker admires an astronomer whose lecture makes the night sky much easier for him to understand.", "The lecture leaves the speaker tired and sick, and he walks out."),
      ("The speaker regrets that he lacks the training in mathematics to follow a lecture.", "He leaves because he is weary of the lecture, not because he cannot follow it."),
      ("The speaker argues that an astronomer's charts and diagrams are usually inaccurate.", "Nothing questions the accuracy of the charts.")],
     "He leaves the proofs and figures, goes out alone, and looks up in silence."),
    ("main_idea", "easy", "ozymandias", MAIN,
     "The wreck of a boastful king's statue shows how thoroughly time undoes worldly power.",
     [("A traveler praises a sculptor whose statue has stood whole in the desert for centuries.", "The statue is a wreck: two legs and a shattered face."),
      ("A king's inscription proves that his works outlasted those of the rulers who followed.", "Nothing of his works remains beside the statue."),
      ("The emptiness of a desert leads a traveler to doubt that an ancient king ever lived.", "The statue and its inscription show that he lived; what has vanished is his power.")],
     "The inscription boasts of works; around it there is only sand."),
    ("main_idea", "medium", "road", MAIN,
     "The speaker expects to claim one day that a choice between two nearly equal roads made all the difference.",
     [("The speaker took a road that was plainly rougher and less traveled, and he was rewarded for doing so.", "The poem says the two roads were worn about the same."),
      ("The speaker regrets that he did not travel both roads and wishes that he had stayed at home.", "He is sorry he cannot travel both, but nothing says he wishes he had stayed home."),
      ("The speaker returns to the fork many years later and takes the road he had first passed by.", "He doubts he will ever come back.")],
     "The roads were 'really about the same'; the claim of a great difference is what he will be 'telling' later."),
    ("main_idea", "medium", "mask", MAIN,
     "The speakers hide deep suffering behind a cheerful face that the world is content to accept.",
     [("The speakers wear masks at a celebration and are amused that nobody there knows who they are.", "The mask is a figure for a hidden grief, not a costume."),
      ("The speakers call on the world to look more closely at them and to see how much they suffer.", "They ask why the world should be 'over-wise' and choose to keep the mask on."),
      ("The speakers have come through their suffering and no longer have anything they need to hide.", "The suffering is present: they smile over 'tears and sighs.'")],
     "The grinning mask covers 'torn and bleeding hearts,' and the world is left to 'dream otherwise.'"),
    ("structure", "medium", "mustdie", PURPOSE,
     "To urge people who face a deadly attack to fight back and so die with honor",
     [("To mourn companions who were killed after they had refused to defend themselves", "The poem looks ahead to a fight; it does not mourn one that is over."),
      ("To persuade the attackers of an outnumbered group to show its members some mercy", "The speaker addresses his own side, his 'kinsmen,' not the attackers."),
      ("To argue that it is pointless to resist an enemy who has far greater numbers", "The poem calls for resistance although 'far outnumbered.'")],
     "'If we must die,' the speaker says to his own side, let it be 'fighting back.'"),
    ("main_idea", "medium", "bird", MAIN,
     "The speaker watches a bird's small, ordinary acts and then its graceful flight when she comes near.",
     [("The speaker tames a wild bird over many mornings by patiently holding out crumbs to it.", "She offers one crumb, and the bird flies away."),
      ("The speaker is frightened by a bird that attacks first a worm and then a passing beetle.", "The bird steps aside to let the beetle pass, and the speaker is not afraid."),
      ("The speaker judges that a bird in flight moves less gracefully than butterflies or fish in water do.", "The comparisons to oars and butterflies praise the smoothness of its flight.")],
     "Worm, dew, beetle, a nervous glance: then the offered crumb and a flight smoother than rowing."),
    ("main_idea", "medium", "fears", MAIN,
     "Fearing that he may die before he has written or loved fully, the speaker feels love and fame shrink to nothing.",
     [("Certain that his books will be read after he is gone, the speaker feels that he has nothing to fear from death.", "His books are not yet written; that is the fear."),
      ("Resolving to give up writing, the speaker plans to spend the time he has left with the person he loves.", "He makes no such plan; he stands alone and thinks."),
      ("Mourning someone he loved, the speaker finds that writing poems has lost its power to console him.", "No one has died in the poem; he fears his own death.")],
     "Three clauses beginning 'When' name the fears; the close leaves him alone until 'Love and Fame to nothingness do sink.'"),
    ("structure", "hard", "sonnet73", STRUCTURE,
     "It offers three images of something close to its end and then draws a conclusion about love.",
     [("It describes three parts of a single day in order and then asks a listener to remember them.", "Only the second image is a day; the others are a season and a fire."),
      ("It contrasts youth with age in each of its three parts and then advises a listener to stay young.", "Each image shows something ending, and the close is about love growing stronger, not about staying young."),
      ("It tells the story of a fire in three scenes and then explains to a listener how the fire began.", "Only the third image is a fire.")],
     "Late autumn, twilight, a dying fire; then the couplet: seeing this makes love 'more strong.'"),
    ("main_idea", "hard", "death", MAIN,
     "Death should not be feared, since it is weak, depends on others, and will itself come to an end.",
     [("Death has earned its name for might, since nobody, however great, has ever escaped from it.", "The speaker tells Death that it is not 'Mighty and dreadful.'"),
      ("Death ought to be welcomed by the old and the weary but resisted by people who are young.", "The poem draws no line between young and old."),
      ("Death cannot be understood by the living, and so there is no more point in defying it than in fearing it.", "The whole poem defies Death.")],
     "Death is 'slave to fate, chance, kings, and desperate men,' and at the end 'Death, thou shalt die.'"),
    ("main_idea", "hard", "lips", MAIN,
     "The speaker cannot recall her past lovers one by one, yet she feels the loss of the joy they brought.",
     [("The speaker remembers each of her past lovers clearly and believes that some of them will come back to her.", "She has 'forgotten' whose lips and arms they were."),
      ("The speaker is relieved to be alone at last after many years in which love made her unhappy.", "What she feels is 'a quiet pain,' not relief."),
      ("The speaker watches birds leave a tree as winter comes and resolves to go south as they have.", "The tree is a figure for herself; she plans no journey.")],
     "Like the winter tree that 'knows its boughs more silent than before,' she knows only that summer 'sang in me' and sings no more."),
    ("main_idea", "hard", "marvel", MAIN,
     "The speaker grants that God has reasons for much that is hard, yet marvels at being made a Black poet.",
     [("The speaker decides that God must be cruel, since moles are blind and every human being has to die.", "He says he does not doubt that 'God is good.'"),
      ("The speaker retells two Greek myths in order to show that the punishments described in them were deserved.", "Tantalus and Sisyphus are examples of what God could explain, not the subject."),
      ("The speaker is surprised to find, on reflection, that God has given him so little to write about.", "What he marvels at is the charge to 'sing' at all, given what a Black poet faces.")],
     "Twelve lines grant that God could explain; the last two name the one thing the speaker marvels at."),
    ("main_idea", "hard", "margaret", MAIN,
     "A child's sorrow over falling leaves is, the speaker suggests, unknowing grief for her own mortality.",
     [("A child is scolded for weeping over fallen leaves when there are real misfortunes for her to weep about.", "The speaker is gentle and takes her grief seriously."),
      ("A child will stop grieving over falling leaves once she has learned that they come back every spring.", "He says she will grieve still when she is older, and will know why."),
      ("A speaker remembers the griefs of his own childhood and envies a young girl who seems to feel none.", "The girl is grieving as the poem opens.")],
     "The last line names what she mourns: 'It is Margaret you mourn for.'"),
    ("main_idea", "hard", "pulley", MAIN,
     "God gives humankind every blessing but rest, so that weariness will draw people back to him.",
     [("God withholds strength and beauty from humankind, so that people will not become proud.", "Strength and beauty are among the gifts poured out."),
      ("God gives humankind rest before anything else, so that the other gifts can be enjoyed in peace.", "Rest is the one gift kept back."),
      ("God comes to regret having made humankind and takes back the blessings that he had poured out.", "No gift is taken back; one is withheld from the start.")],
     "Rest stays 'in the bottom' of the glass: 'If goodness lead him not, yet weariness / May toss him to My breast.'"),
]


def _poem(key):
    """The stimulus for a poem: its text exactly as held for AP Literature, under its credit line."""
    from . import lit_texts, lit_texts2
    if key in _OLDER:
        return _text(_OLDER[key], lit_texts.TEXTS[key])
    c = lit_texts2.CREDITS[key]
    assert c["year"] <= lit_texts2.PUBLIC_DOMAIN_THROUGH, key
    return _text(f"{c['title']} · {c['author']}, {c['year']}", lit_texts2.TEXTS[key])


def _shuffled(rng, right, wrong, why):
    """Options in a shuffled order, the index of the right one, and a note for each."""
    rows = [(right, "Correct. " + why)] + list(wrong)
    order = list(range(len(rows)))
    rng.shuffle(order)
    return [rows[i][0] for i in order], order.index(0), [rows[i][1] for i in order]


def _text(title, text):
    return {"type": "passage", "title": title, "text": text}


def bodies(rng, ceiling=1.0):
    """Every short-text question as ``(skill, tier, body)``, in a fixed order. With a
    reading ceiling below 1 (the PSAT 8/9) the hard ones are left out.

    The first batch comes first and the second (short_texts2.py) after it, from the same
    stream, so adding a batch leaves the questions of the earlier ones as they were."""
    from . import short_texts2 as second
    out = []

    def add(skill, tier, body):
        if tier == "hard" and ceiling < 1:
            return
        out.append((skill, tier, body))

    _batch(rng, add, WORDS, COMPLETIONS, EVIDENCE, IDEAS, POEMS, NOTES)
    _batch(rng, add, second.WORDS, second.COMPLETIONS, second.EVIDENCE, second.IDEAS, [], second.NOTES)
    _pairs(rng, add, second.PAIRS)
    # The third batch: one stream per module, so that a new module changes no earlier question.
    for part in _third_batch():
        name = part.__name__.rsplit(".", 1)[-1]
        own, start = random.Random(zlib.crc32(name.encode())), len(out)
        get = lambda name: getattr(part, name, [])
        _batch(own, add, get("WORDS"), get("COMPLETIONS"), get("EVIDENCE"), get("IDEAS"), [], get("NOTES"))
        _pairs(own, add, get("PAIRS"))
        _figures(own, add, get("GRAPHS"))
        _literature(own, add, get("LITERATURE"))
        for _, _, body in out[start:]:
            body["tags"].append("batch:" + name.split("_")[-1])
    return out


# Modules of the third batch, in order. Append new ones at the end.
THIRD = ["short_texts3_craft", "short_texts3_ideas", "short_texts3_evidence", "short_texts3_notes"]
# Written for one of the two PSATs, and on that test only (suite_split.short_owner).
THIRD += ["short_texts4_psat89", "short_texts4_psat"]


def _third_batch():
    here = Path(__file__).parent
    return [importlib.import_module(f"{__package__}.{name}") for name in THIRD if (here / f"{name}.py").exists()]


def _figures(rng, add, items):
    """A short text with a table, bar graph or line graph: which choice uses the data to complete the
    text, or to support or weaken a claim (Command of Evidence, quantitative)."""
    for tier, title, text, display, ask, right, wrong, why in items:
        options, ci, notes = _shuffled(rng, right, wrong, why)
        stimulus = {"type": "set", "title": title, "parts": [display, {"type": "passage", "text": text}]}
        add("quantitative_evidence", tier,
            mc(ask, options, ci, notes, subskill="quantitative_evidence", qtype="passage_reading", explanation=why,
               tags=["reading", "evidence", "short-text", "form:graph"], est=85, stimulus=stimulus))


def _literature(rng, add, items):
    """Excerpts of published fiction, drama and verse in the public domain, with a credit line."""
    for skill, tier, title, text, credit, ask, right, wrong, why in items:
        sub, tag = {"main_idea": ("central_idea", "main-idea"), "text_structure_purpose": ("overall_structure", "structure"),
                    "inferences": ("implied_meaning", "inference"), "command_of_evidence": ("textual_evidence", "evidence"),
                    "words_in_context": ("vocabulary", "vocabulary")}[skill]
        options, ci, notes = _shuffled(rng, right, wrong, why)
        add(skill, tier,
            mc(ask, options, ci, notes, subskill=sub, qtype="passage_reading", explanation=why,
               tags=["reading", tag, "short-text", "form:literature", "literature"], est=80,
               stimulus=_text(title, f"{text}\n\n{credit}")))


def _pairs(rng, add, pairs):
    for tier, title, one, two, ask, right, wrong, why in pairs:
        options, ci, notes = _shuffled(rng, right, wrong, why)
        stimulus = {"type": "paired_passages", "title": title, "text": one, "text_b": two}
        add("cross_text_connections", tier,
            mc(ask, options, ci, notes, subskill="compare_viewpoints", qtype="passage_reading", explanation=why,
               tags=["reading", "cross-text", "short-text", "form:pair"], est=90, stimulus=stimulus))


def _batch(rng, add, words, completions, evidence, ideas, poems, notes_sets):
    for tier, title, text, right, wrong, why in words:
        options, ci, notes = _shuffled(rng, right, wrong, why)
        add("words_in_context", tier,
            mc(WIC_PROMPT, options, ci, notes, subskill="vocabulary", qtype="passage_reading", explanation=why,
               tags=["reading", "vocabulary", "short-text", "form:blank"], est=55, stimulus=_text(title, text)))
    for tier, title, text, right, wrong, why in completions:
        options, ci, notes = _shuffled(rng, right, wrong, why)
        add("inferences", tier,
            mc(COMPLETE_PROMPT, options, ci, notes, subskill="implied_meaning", qtype="passage_reading", explanation=why,
               tags=["reading", "inference", "short-text", "form:completion"], est=70, stimulus=_text(title, text)))
    for tier, title, text, ask, right, wrong, why in evidence:
        options, ci, notes = _shuffled(rng, right, wrong, why)
        form = "form:support" if "support" in ask else "form:weaken"
        add("command_of_evidence", tier,
            mc(ask, options, ci, notes, subskill="textual_evidence", qtype="passage_reading", explanation=why,
               tags=["reading", "evidence", "short-text", form], est=75, stimulus=_text(title, text)))
    for skill, tier, title, text, ask, right, wrong, why in ideas:
        options, ci, notes = _shuffled(rng, right, wrong, why)
        if skill == "main_idea":
            target, sub, tag = "main_idea", "central_idea", "main-idea"
        else:
            target, sub, tag = "text_structure_purpose", "overall_structure", "structure"
        add(target, tier,
            mc(ask, options, ci, notes, subskill=sub, qtype="passage_reading", explanation=why,
               tags=["reading", tag, "short-text"], est=70, stimulus=_text(title, text)))
    for skill, tier, key, ask, right, wrong, why in poems:
        options, ci, notes = _shuffled(rng, right, wrong, why)
        if skill == "main_idea":
            target, sub, tag = "main_idea", "central_idea", "main-idea"
        else:
            target, sub, tag = "text_structure_purpose", "overall_structure", "structure"
        add(target, tier,
            mc(ask, options, ci, notes, subskill=sub, qtype="passage_reading", explanation=why,
               tags=["reading", tag, "short-text", "form:poem", "literature"], est=85, stimulus=_poem(key)))
    for tier, topic, notes, goals in notes_sets:
        block = "\n".join(f"• {n}" for n in notes)
        for goal, right, wrong in goals:
            why = f"The goal is to {goal}. Only this sentence uses the notes that do so."
            options, ci, rats = _shuffled(rng, right, wrong, why)
            prompt = (f"While researching {topic}, a student took the following notes:\n{block}\n\n"
                      f"The student wants to {goal}. Which choice most effectively uses relevant information from "
                      "the notes to accomplish this goal?")
            add("rhetorical_synthesis", tier,
                mc(prompt, options, ci, rats, subskill="synthesize_notes", qtype="multiple_choice", explanation=why,
                   tags=["expression", "synthesis", "short-text", "form:notes"], est=75))
