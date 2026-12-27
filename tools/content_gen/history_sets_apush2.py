"""AP U.S. History source sets, second module: 30 more sources, three questions each (see history_sets.py).

Primary texts, pictures, passages written for the app, and figures.
Every primary text was cut by script from a digital copy, never typed from memory; the pieces are kept in
tools/tests/data/us2/ with the address of the page, and docs/fact-checks/v320-hist-us.md records what was
looked up. Cuts are marked "...", double hyphens are printed as dashes, and italics are dropped. The records of the
pictures are in content/images/apush.json.
"""
from __future__ import annotations

from .figures import bar_chart, line_graph
from .history_sets import figure, image, several, text

FOR_APP = "Written for this app in the style of a modern historian"

SETS = [
    # ---------------------------------------------------------------- Period 1
    {"id": "coronado-pueblos", "difficulty": "medium",
     "source": text("A Spanish soldier on the towns of the Rio Grande",
                    "They are governed by the opinions of the elders. They all work together to build the villages, the women being engaged in making the mixture and "
                    "the walls, while the men bring the wood and put it in place. ... The houses belong to the women, the estufas to the men. ... The men spin and "
                    "weave. The women bring up the children and prepare the food. The country is so fertile that they do not have to break up the ground the year "
                    "round, but only have to sow the seed, ... In one year they gather enough for seven.",
                    "Pedro de Castañeda, a soldier in Francisco Vázquez de Coronado's expedition of 1540 to 1542, writing at least twenty years afterward, "
                    "translated by George Parker Winship, 1896. ('Estufas', now called kivas, are underground rooms where the men met and held ceremonies.)"),
     "questions": [
         ("apush_period_1", "causation",
          "The way of life described in the excerpt was made possible most directly by which earlier development?",
          "The spread of maize farming north from Mexico",
          [("The arrival of horses that had escaped from Spanish ranches", "Horses came with the Spanish and changed life on the Plains later. These towns were old when Coronado reached them."),
           ("The building of missions where friars taught European farming", "Missions came at the end of the century. The excerpt describes fields and towns that the Spanish found already there."),
           ("The growth of a trade in furs with ships on the Atlantic coast", "The fur trade was far to the east. These people lived from their fields.")],
          "Maize, first grown in Mexico, reached the Southwest long before Europeans did. Steady harvests let people settle in permanent towns, build in earth and store food for bad years."),
         ("apush_period_1", "source_analysis",
          "Which custom in the excerpt would have seemed least like life at home to a Spanish reader of the 1500s?",
          "Houses that were the property of women and not of their husbands",
          [("Women who brought up the children and cooked the meals", "Spaniards expected the same of women, so this would have surprised no one."),
           ("Men who fetched timber and helped to raise the walls", "Heavy building work was men's work in Spain as well."),
           ("Fields that were sown with seed and gathered once a year", "Spanish villages lived by a yearly grain harvest too. Only the size of the crop is remarkable here.")],
          "In Spain a husband normally had control of the household's property. Castañeda writes down the opposite rule, that 'the houses belong to the women', which shows how far ideas about men and women could differ."),
         ("apush_p2_society", "causation",
          "In the 1600s Spanish officials and friars in this region banned Pueblo dances and burned the masks and prayer sticks used in ceremonies. These acts contributed most directly to which event?",
          "The Pueblo Revolt",
          [("Metacom's War", "That war was fought in New England in 1675 and 1676, between the Wampanoag and their allies and English colonists."),
           ("The Beaver Wars", "These were wars over furs around the Great Lakes, in which the Iroquois fought their neighbors."),
           ("The Stono Rebellion", "This was a rising of enslaved Africans in South Carolina in 1739.")],
          "In 1680 the Pueblo towns rose together, led by Popé, one of the religious leaders whom the Spanish had punished. They drove the Spanish out of New Mexico for twelve years."),
     ]},
    {"id": "fishing-virginia", "difficulty": "easy",
     "source": image("apush-fishing-virginia", "Fishing on the Atlantic coast",
                     "An engraving of a wide stretch of shallow water, full of fish. In front, four Native people ride in a long, narrow dugout canoe. Two stand at the ends "
                     "and push with a pole and a paddle. Two sit in the middle beside a small smoking fire, with a catch of fish lying in the canoe. A net on a long handle "
                     "rests at one end. Behind them, people wade in the water and throw long spears at fish. Fences of reeds run out from the shore, and one leads into a "
                     "row of round pens. More canoes, a low wooded shore and flying birds are in the distance.",
                     "Theodor de Bry, 'Their Manner of Fishing in Virginia', engraved from a watercolor by John White, in an edition of Thomas Hariot's A Briefe and True "
                     "Report of the New Found Land of Virginia, Frankfurt, 1590. (The English used the name Virginia for this coast, now in North Carolina.)"),
     "questions": [
         ("apush_period_1", "source_analysis",
          "The picture is best used as evidence for which statement about Native people on this coast?",
          "They had made several tools and methods to suit the waters where they lived",
          [("They depended on metal hooks and nets that they got from European traders", "The picture shows spears, reed fences and a canoe made from a tree trunk. None of these came from Europe."),
           ("They followed the bison inland each year and came to the coast in winter", "Hunting bison was the way of life of some peoples on the Plains. Nothing here points to it."),
           ("They lived in one place because canals brought water to their fields", "Peoples of the Southwest dug canals for their crops. This picture is about taking food from the water.")],
          "The engraving shows a dugout canoe, spears, a hand net and fences that led fish into pens. Each suits a wide, shallow river or sound, so it is evidence of people who knew their surroundings well."),
         ("apush_period_1", "source_analysis",
          "The book in which the engraving appeared was meant to win support for English settlement. Which feature of the picture serves that purpose best?",
          "The many kinds of fish that crowd the water",
          [("The fire that burns in the middle of the canoe", "The fire shows how people cooked or kept warm. It gives a reader in London no reason to put money into a colony."),
           ("The birds that fly in small groups above the shore", "Birds fill the sky of many engravings. They are a small detail and promise much less than the water does."),
           ("The pole that one of the standing men pushes with", "This shows how a canoe was moved. It would interest a reader without persuading him to invest.")],
          "A coast with plenty of food looked like a safe place to send settlers. Pictures and texts that promoted colonies tended to show how rich the land and the water were."),
         ("apush_p2_founding", "causation",
          "The picture shows people who could feed themselves well. How did this matter to the first English colonists at Roanoke and Jamestown?",
          "They turned to Native towns for food, and their demands led to fighting",
          [("They learned the same methods within a season and no longer needed trade", "The colonists stayed short of food. At Jamestown most of them died in the winter of 1609 to 1610."),
           ("They paid Native crews to catch fish that was then dried and sold in London", "Neither colony built such a trade. Jamestown first made money from tobacco."),
           ("They agreed to divide the rivers with the towns, which kept the peace for decades", "Peace broke down within a year at Roanoke and within a few years at Jamestown.")],
          "Both colonies ran out of food and leaned on nearby towns for corn. When the towns had little to spare, the colonists used threats and force, and war followed."),
     ]},
    # ---------------------------------------------------------------- Period 2
    {"id": "canassatego-land", "difficulty": "medium",
     "source": text("A speech to the governor of Pennsylvania",
                    "We know our Lands are now become more valuable: The white People think we do not know their Value; but we are sensible that the Land is "
                    "everlasting, and the few Goods we receive for it are soon worn out and gone. ... Your People daily settle on these Lands, and spoil our "
                    "Hunting.—We must insist on your Removing them, as you know they have no Right to settle to the Northward of Kittochtinny-Hills. ... It is "
                    "Customary with us to make a Present of Skins whenever we renew our Treaties. We are ashamed to offer our Brethren so few; but your Horses and "
                    "Cows have eat the Grass our Deer used to feed on.",
                    "Canassatego, an Onondaga chief speaking for the Six Nations (Iroquois) at a treaty council in Philadelphia, July 1742, as printed at the time. "
                    "(The Kittochtinny Hills are a long ridge northwest of Philadelphia.)"),
     "questions": [
         ("apush_p2_society", "causation",
          "The complaint about people who 'daily settle on these Lands' is best understood in the context of which development?",
          "The arrival of many German and Scots-Irish families in search of farms",
          [("The spread of large rice plantations worked by enslaved Africans", "Rice was grown on the coast of South Carolina and Georgia. It was not a crop of the Pennsylvania hills."),
           ("The flight of Puritans from the rule of the Dominion of New England", "The Dominion fell in 1689, and Puritans did not move to Pennsylvania in large numbers."),
           ("The founding of French farm towns along the lower Susquehanna", "French settlement lay along the St. Lawrence and the Mississippi. The settlers here were the governor's 'People'.")],
          "Pennsylvania drew immigrants with cheap land and religious freedom. Newcomers who could not afford farms near Philadelphia moved west and north, often onto land that had never been bought from its Native owners."),
         ("apush_p2_society", "source_analysis",
          "What is the main purpose of the comparison between land that is 'everlasting' and goods that are 'soon worn out and gone'?",
          "To argue that past sales had cost his people far more than they were paid",
          [("To announce that the Six Nations would no longer trade with the colony", "He complains about prices and settlers, and then offers a present of skins to renew the treaty."),
           ("To admit that his people had not known what their land was worth to buyers", "He says the opposite. White people think 'we do not know their Value', and they are wrong."),
           ("To claim that land should belong to whoever would clear and farm it", "This was an argument that colonists used. He is asking for farmers to be removed.")],
          "Goods wear out in a few years, but the buyer has the land for good. The comparison supports the speaker's case that the Six Nations were owed better terms."),
         ("apush_p2_society", "source_analysis",
          "How did the position of the Six Nations in this excerpt differ from that of most Native peoples in southern New England by the same date?",
          "They were still strong enough to set terms when they dealt with a colony",
          [("They had given up hunting and lived by selling crops to the port cities", "The speech shows that they still hunted: settlers 'spoil our Hunting', and skins are their gift."),
           ("They had moved into towns run by ministers who hoped to convert them", "Praying towns were set up in Massachusetts. They were not the condition of the Six Nations in 1742."),
           ("They had promised to fight beside France whenever war broke out", "They dealt with both empires and tried to keep from being tied to either. Here they renew ties with Pennsylvania.")],
          "In New England, King Philip's War of the 1670s had broken Native military power. The Iroquois, placed between the French and the British, could still say 'We must insist' to a governor who needed their friendship."),
     ]},
    {"id": "flushing-remonstrance", "difficulty": "hard",
     "source": text("A town answers its governor",
                    "The law of love, peace and liberty in the states extending to Jews, Turks and Egyptians, as they are considered sonnes of Adam, which is the "
                    "glory of the outward state of Holland, soe love, peace and liberty, extending to all in Christ Jesus, condemns hatred, war and bondage. ... our "
                    "desire is not to offend one of his little ones, in whatsoever form, name or title hee appears in, whether Presbyterian, Independent, Baptist or "
                    "Quaker, ...",
                    "Petition of the inhabitants of Flushing, in the Dutch colony of New Netherland, to Governor Peter Stuyvesant, December 27, 1657. He had ordered "
                    "fines and prison for anyone who sheltered Quakers. ('Turks' was a word of the time for Muslims. 'Soe' is 'so', and 'hee' is 'he'.)"),
     "questions": [
         ("apush_p2_founding", "source_analysis",
          "The excerpt best reflects which characteristic of the Dutch colony?",
          "A mixed population, drawn by trade and land, that belonged to many faiths",
          [("A royal grant that had set the colony apart as a refuge for English Quakers", "That describes Pennsylvania, founded in 1681. In New Netherland the governor punished people who helped Quakers."),
           ("A majority of Puritans who wished to keep out everyone but their own church", "The petitioners say that they will be glad to receive people of several churches, Quakers among them."),
           ("A charter that let each town choose the governor and vote on his orders", "The Dutch West India Company chose the governor. The town could only ask him to change his mind.")],
          "The Dutch colony was run for profit and took in settlers from many parts of Europe. The petition names several churches as part of ordinary life and points to the freedom allowed in Holland."),
         ("apush_p2_founding", "source_analysis",
          "Whose view of religion was closest to that of the petitioners?",
          "Roger Williams, who held that no government should force a person's conscience",
          [("John Winthrop, who hoped that Massachusetts would be a model of a godly society", "Winthrop wanted leaders to uphold one form of worship. Dissenters were sent away from his colony."),
           ("John Cotton, who defended the right of a Christian state to punish serious error", "Cotton argued this against Williams in print. The petitioners say that they will not judge who is in error."),
           ("Peter Stuyvesant, who feared that rival churches would divide a small colony", "Stuyvesant was the governor whose order they refused to carry out.")],
          "Williams founded Rhode Island after Massachusetts banished him, and he wrote that forced worship was wrong. The people of Flushing likewise extend 'love, peace and liberty' to those of other faiths."),
         ("apush_p3_republic", "source_analysis",
          "Some historians see the petition as a forerunner of the First Amendment. Which feature of the excerpt supports them most strongly?",
          "It extends liberty even to people who are not Christians",
          [("It asks that the governor be chosen by the people's votes", "The petition does not ask for elections. It explains why the town will not obey one order."),
           ("It claims that Holland has always kept church and state apart", "It praises liberty in Holland and says nothing about how the Dutch state and church were joined."),
           ("It offers to pay for a church in which every group could worship", "No such offer is made. The petitioners speak of how strangers should be treated.")],
          "The first sentence includes 'Jews, Turks and Egyptians', far beyond the Protestant groups whom most English colonies were willing to put up with. A right that covers every faith is close to what the amendment later protected."),
     ]},
    # ---------------------------------------------------------------- Period 3
    {"id": "reed-sentiments", "difficulty": "medium",
     "source": text("A broadside for the soldiers",
                    "... if opinion and manners did not forbid us to march to glory by the same paths as the Men, we should at least equal, and sometimes surpass "
                    "them in our love for the public good. ... Shall we hesitate to wear a cloathing more simple; hair dressed less elegant, while at the price of "
                    "this small privation, we shall deserve your benedictions. ... The time is arrived to display the same sentiments which animated us at the "
                    "beginning of the Revolution, when we renounced the use of teas, however agreeable to our taste, rather than receive them from our persecutors; "
                    "... when our republican and laborious hands spun the flax, prepared the linen intended for the use of our soldiers; ...",
                    "'The Sentiments of an American Woman', broadside, Philadelphia, June 1780. It was signed only 'an American Woman'. The author was Esther Reed, wife of "
                    "the head of Pennsylvania's government, who was starting a drive to raise money for Washington's soldiers."),
     "questions": [
         ("apush_p3_independence", "causation",
          "The remark about giving up 'the use of teas' would have reminded readers of which earlier action?",
          "The boycotts by which colonists had resisted British taxes",
          [("The closing of the port of Boston by an act of Parliament", "This was Britain's punishment for the destruction of the tea in 1773. It was not something that women had chosen to do."),
           ("The refusal of colonial farmers to grow tea for export", "Tea was not a crop of the colonies. It came from China on British ships."),
           ("The order of Congress that ended trade with the Dutch islands", "Congress wanted that trade, which brought in gunpowder. The women gave up tea to resist 'our persecutors'.")],
          "In the 1760s and 1770s colonists refused to buy British goods in order to force Parliament to repeal its taxes. Because women bought and made much of what a household used, the boycotts could not work without them."),
         ("apush_p3_independence", "source_analysis",
          "Which statement best describes how the author deals with the limits placed on women in her time?",
          "She accepts that women will not fight and claims a public duty for them all the same",
          [("She denies the limits and calls on women to enlist in the army under their own officers", "She says that custom does 'forbid us to march' beside the men. She asks for money and simpler dress."),
           ("She accepts the limits and tells women to leave all public matters to their husbands", "The whole broadside urges women to act together in public for the army."),
           ("She blames the limits on Britain and expects independence to give women the vote", "She blames 'opinion and manners', and she makes no request for the vote.")],
          "The author grants that women cannot 'march to glory by the same paths as the Men'. She then points to their part in the boycotts and in making cloth, and asks for more of the same kind of service."),
         ("apush_p3_republic", "causation",
          "The view of women's patriotism in the broadside had most in common with which idea of the 1780s and 1790s?",
          "That mothers should be educated so that they could raise good citizens",
          [("That married women should own property and sign contracts in their own names", "States began to pass such laws in 1839. In these years a wife's property still came under her husband's control."),
           ("That the new federal Constitution should give the vote to women in every state", "No one proposed this at the Constitutional Convention. New Jersey alone let some women vote, until 1807."),
           ("That women should leave their homes to work for wages in the new cotton mills", "Large mills that hired young women came in the 1810s and 1820s, and their purpose was profit.")],
          "Historians call this idea republican motherhood. Like the broadside, it kept women in familiar roles and also said that the republic depended on what they did there. It helped to open schools for girls."),
     ]},
    {"id": "horse-america", "difficulty": "easy",
     "source": image("apush-horse-america", "A print sold in London in 1779",
                     "An engraving of a horse kicking up its back legs with its head down. The rider, a man in a fine coat with a star on his chest, is flying forward out of the "
                     "saddle. In his raised hand is a whip whose lashes end in swords, bayonets, a gun and an ax. In the distance a man in a uniform and cocked hat walks "
                     "toward the horse. He carries a large flag covered with small lilies. The words below read: The Horse America, throwing his Master.",
                     "The Horse America, Throwing His Master, print published by William White, Westminster, London, August 1, 1779. The rider is King George III."),
     "questions": [
         ("apush_p3_independence", "source_analysis",
          "The whip in the rider's hand best represents which complaint of the American colonists?",
          "That the king had tried to rule them by armed force",
          [("That the king had left the frontier without any soldiers", "The king's forts and troops in the West were one of the things that colonists were taxed for. The whip stands for too much force."),
           ("That the king had put a tax on guns made in the colonies", "Parliament taxed goods such as paper, glass and tea. The weapons in the print are being used to beat the horse."),
           ("That the king had sold weapons to France and Spain", "Britain armed neither country against the colonies. Both of them were its enemies in this war.")],
          "A rider uses a whip to make a horse obey. Here the lashes are weapons, so the print says that the king tried to govern through soldiers. The Declaration of Independence made the same charge in 1776."),
         ("apush_p3_independence", "source_analysis",
          "The man with the flag in the background is best understood as a reference to which development?",
          "The entry of France into the war on the side of the Americans",
          [("The hiring of German soldiers to fight in the British army", "These soldiers fought for the king. The lilies on the flag are the sign of the French crown."),
           ("The return of loyalists from Canada to retake their farms", "Loyalists fought under the British flag, and most who went to Canada stayed there."),
           ("The decision of the Dutch to lend money to Congress", "Dutch loans did help the United States, but the flag with lilies belongs to another country.")],
          "France signed an alliance with the United States in 1778, after the American victory at Saratoga. In the print a French officer comes up just as the horse has thrown its master."),
         ("apush_p3_independence", "source_analysis",
          "The print was made and sold in London. It is most useful to a historian as evidence of which development?",
          "Criticism inside Britain of the king and of the war in America",
          [("Efforts by Congress to win over British voters with cheap prints", "The publisher was a London printseller. Nothing ties the print to Congress."),
           ("Confidence among the British public that the war was almost won", "The rider is on his way to the ground. This is a picture of failure."),
           ("Control by the king's ministers over what London printers could sell", "A print that mocks the king, sold openly under the publisher's name, points the other way.")],
          "By 1779 the war had cost a great deal and brought France in as an enemy. Some people in Britain opposed it, and a printseller could expect customers for a joke at the king's expense."),
     ]},
    {"id": "cornplanter-washington", "difficulty": "hard",
     "source": text("A Seneca leader speaks to the president",
                    "When your army entered the country of the Six Nations, we called you the Town Destroyer; and to this day, when that name is heard, our women "
                    "look behind them and turn pale, and our children cling to the necks of their mothers. ... When you gave us peace, we called you father, because "
                    "you promised to secure us in the possession of our lands. ... You then told us that we were in your hand, and that by closing it you could crush "
                    "us to nothing, and you demanded from us a great country as the price of that peace which you had offered us—as if our want of strength had "
                    "destroyed our rights. ... we ask you to consider calmly, were the terms dictated to us by your commissioners reasonable and just?",
                    "Cornplanter, speaking for the Seneca, one of the Six Nations, to President George Washington, Philadelphia, December 1790. (The land was given up in the "
                    "Treaty of Fort Stanwix of 1784.)"),
     "questions": [
         ("apush_p3_independence", "causation",
          "The name 'Town Destroyer' refers most directly to which event?",
          "The campaign of 1779, in which American troops burned Iroquois towns and crops",
          [("The march of 1755, in which Washington fought beside General Braddock's army", "That army was beaten near the Ohio before it could reach its goal. It burned no towns of the Six Nations."),
           ("The rising of 1763, in which Pontiac's allies took British forts in the West", "In that war it was Native fighters who captured the forts, and Washington did not take part."),
           ("The march of 1794, in which militia put down the whiskey rebels of Pennsylvania", "This came four years after the speech and was aimed at white farmers who would not pay a tax.")],
          "Most of the Six Nations had sided with Britain. In 1779 Washington sent General John Sullivan to break them, and his soldiers destroyed about forty towns."),
         ("apush_p3_republic", "source_analysis",
          "Which argument does Cornplanter make when he speaks 'as if our want of strength had destroyed our rights'?",
          "That a treaty won by threats was unjust, even though it had been signed",
          [("That the treaty was not binding, because no Seneca had been present when it was made", "He does not claim this. He says that his people 'were in your hand' when the terms were demanded."),
           ("That the treaty had been broken first by the Seneca, who had gone back to their old towns", "He admits no breach by the Seneca. He asks the president to look again at the terms."),
           ("That the treaty was made with Britain and so could not bind the new federal government", "The terms came from 'your commissioners', the agents of the United States.")],
          "He says that the United States used its power to demand 'a great country as the price of that peace'. Being weak, in his view, does not take away a people's right to its land."),
         ("apush_p3_republic", "causation",
          "Which statement best describes federal policy toward the Six Nations and other Native peoples in the ten years after this speech?",
          "It promised by law and treaty to protect their land but did not keep settlers off it",
          [("It handed all dealings with Native peoples back to the states that claimed their land", "The Constitution and the Trade and Intercourse Acts put these dealings under federal control."),
           ("It bought no more land from Native peoples until after the War of 1812 had ended", "Purchases went on. The Treaty of Greenville alone opened most of Ohio in 1795."),
           ("It offered citizenship to Native families who agreed to settle on farms in the West", "The government did encourage farming, but it made no such general offer of citizenship in these years.")],
          "Laws passed from 1790 on barred private purchases of Native land, and a treaty of 1794 confirmed the Seneca in theirs. The government had few soldiers and many settlers to deal with, and the pressure on the land went on."),
     ]},
    {"id": "how-revolutionary", "difficulty": "hard",
     "source": several("How revolutionary was the American Revolution?", [
         text("Historian 1", "In 1775 the colonists still had a king, and in most colonies they paid taxes for a church whether they went to it or not. Twenty-five years later both facts "
                    "seemed strange. Virginia had given up its official church in 1786. Pennsylvania had passed a law to end slavery by stages. Farmers who had once taken off "
                    "their hats to a gentleman now ran against him for the assembly, and sometimes won. None of the men who signed the Declaration had planned "
                    "this. People had read its words and had taken them to mean themselves.",
              FOR_APP),
         text("Historian 2", "Ask who owned what. The families who led the colonies in 1774 mostly led the states in 1790. Loyalists lost their land, but some of it went to buyers who already had "
                    "plenty. A wife's property was still her husband's to manage. Almost 700,000 people were held in slavery when the first census was taken, more than "
                    "when the war began. Americans had changed their rulers and the language of their politics. The order of their society had come through the war in "
                    "good health.",
              FOR_APP),
     ]),
     "questions": [
         ("apush_p3_republic", "source_analysis",
          "Which statement best describes the main disagreement between the two historians?",
          "Whether independence changed relations among Americans or mainly who governed them",
          [("Whether the men who signed the Declaration meant from the start to remake society", "Historian 1 says that nobody planned the changes, and Historian 2 does not discuss what was intended."),
           ("Whether the taxes that Britain laid on the colonies were heavy enough to justify a war", "Neither passage weighs the causes of the war. Both are about its results."),
           ("Whether the states or the new federal government should have dealt with slavery", "Both mention slavery as a sign of how much changed. Neither asks which government should have acted.")],
          "Historian 1 points to churches, slavery in the North and the behavior of ordinary farmers. Historian 2 says that Americans 'changed their rulers' while 'the order of their society' stayed as it was."),
         ("apush_p3_republic", "source_analysis",
          "Which additional evidence would do most to support Historian 1?",
          "Many more farmers and craftsmen sat in the state legislatures than in the old assemblies",
          [("Many of the delegates at Philadelphia in 1787 were lawyers, planters or merchants", "This shows that wealthy men still led, which is Historian 2's point."),
           ("Most states kept a rule that a man had to own property or pay taxes in order to vote", "Keeping such rules is evidence that less had changed, so it helps Historian 2."),
           ("Several states printed so much paper money that prices rose faster than wages", "Rising prices were a real problem of the war years, but they do not show that ordinary people had gained power.")],
          "Historian 1 claims that ordinary men stopped deferring to gentlemen and began to win elections. A change in who sat in the legislatures would be direct proof of it."),
         ("apush_p3_republic", "source_analysis",
          "Which provision of the Constitution would Historian 2 be most likely to cite?",
          "The clause that let owners recover people who had escaped to other states",
          [("The clause that did away with religious tests for holding federal office", "This opened office to people of any faith. It fits the changes that Historian 1 describes."),
           ("The clause that barred the United States from granting titles of nobility", "A ban on titles is a break with the old order, which would help Historian 1."),
           ("The clause that gave each state two senators, whatever the size of its population", "This settled a quarrel between large and small states. It says little about ranks within society.")],
          "Historian 2 stresses that slavery grew and that property was protected. The fugitive slave clause used the new federal government to protect one kind of property, the ownership of people."),
     ]},
    # ---------------------------------------------------------------- Period 4
    {"id": "forten-resolutions", "difficulty": "hard",
     "source": text("A meeting at Bethel Church",
                    "Whereas our ancestors (not of choice) were the first successful cultivators of the wilds of America, we their descendants feel ourselves "
                    "entitled to participate in the blessings of her luxuriant soil, which their blood and sweat manured; ... Resolved, That we never will separate "
                    "ourselves voluntarily from the slave population in this country; they are our brethren by the ties of consanguinity, of suffering, and of wrong; "
                    "and we feel that there is more virtue in suffering privations with them, than fancied advantages for a season. ... to cast into the savage wilds "
                    "of Africa the free people of color, seems to us the circuitous route through which they must return to perpetual bondage.",
                    "Resolutions of a meeting of free Black Philadelphians at Bethel Church, with James Forten in the chair, January 1817, as printed in William Lloyd Garrison, "
                    "Thoughts on African Colonization, Boston, 1832"),
     "questions": [
         ("apush_p4_early_republic", "causation",
          "The resolutions were most directly a response to which development?",
          "The founding of a society to settle free Black Americans in Africa",
          [("The decision of Congress to end the import of captives from Africa", "That law took effect in 1808 and was welcomed by free Black communities. Here they object to being sent away."),
           ("The admission of Missouri with a constitution that shut out free Black settlers", "This quarrel came in 1820 and 1821, several years after the meeting."),
           ("The passage of a Pennsylvania constitution that limited the vote to white men", "Pennsylvania took the vote from Black men in 1838, long after these resolutions.")],
          "The American Colonization Society was founded in Washington in December 1816, with well-known politicians among its supporters. About a month later a large crowd at Bethel Church voted against the plan."),
         ("apush_p4_early_republic", "source_analysis",
          "What is the main purpose of the opening words about 'our ancestors (not of choice)'?",
          "To base the right to stay on labor that had helped to build the country",
          [("To ask for payment to the families of people who had been freed", "The meeting claims a share in the country's 'blessings'. It does not ask for money."),
           ("To show that Black Americans still felt closer to Africa than to America", "The resolutions reject Africa as a home and call the free states' land their own by right."),
           ("To remind white readers that Africans had come to America as servants", "The words 'not of choice' and 'blood and sweat' point to forced labor, not to service under a contract.")],
          "The speakers say that their forebears 'were the first successful cultivators' of American land, and that this gives them a claim to live on it. It was an answer to people who called them outsiders."),
         ("apush_p4_jacksonian", "source_analysis",
          "Garrison reprinted the resolutions fifteen years later. Which claim of his own did they best support?",
          "That free Black people opposed colonization, whatever its white friends said",
          [("That slavery should be ended slowly, with payment to the owners", "Garrison had called for immediate freedom since 1831 and rejected payment to slaveholders."),
           ("That free Black people should form a separate nation in the western territories", "He asked for equal rights in the United States. The resolutions also refuse to be separated."),
           ("That northern states had already given equal rights to their Black citizens", "Garrison attacked prejudice in the North, and the resolutions answer a plan that many northerners backed.")],
          "Supporters of the society said that it would help free Black people. A record of what the people concerned had said for themselves was strong evidence against that, and it helped to turn reformers toward immediate abolition."),
     ]},
    {"id": "camp-meeting", "difficulty": "easy",
     "source": image("apush-camp-meeting", "A gathering in the woods",
                     "A black-and-white print of a large crowd in a clearing among tall trees. At the left, under a wooden roof on posts, a preacher leans over a rail with both arms "
                     "raised, and other men sit behind him. In the open space in front of him, some women kneel or stand with their arms thrown up, and others sit on "
                     "benches with their heads in their hands. Men, women and children stand close together all around. At the front, well-dressed people look on, and "
                     "there are three dogs. A row of small tents stands among the trees. The title reads: Camp-Meeting.",
                     "Hugh Bridport, after a painting by Alexander Rider, Camp-Meeting, lithograph, Philadelphia, about 1829"),
     "questions": [
         ("apush_p4_jacksonian", "source_analysis",
          "The scene is best understood in the context of which development?",
          "The Second Great Awakening",
          [("The temperance crusade", "Temperance was a campaign against alcohol. Many of its members had been moved by meetings like this one, but the picture shows worship."),
           ("The transcendentalist movement", "Transcendentalists were a small circle of New England writers who looked for truth in nature and in themselves."),
           ("The nativist movement", "Nativists opposed immigrants, and Catholics above all. Nothing here concerns immigration.")],
          "Revivals drew great crowds from the 1790s to the 1830s, many of them outdoors, where families camped for several days. Baptists and Methodists gained the most members."),
         ("apush_p4_jacksonian", "causation",
          "The people in front of the platform are responding to a message that preachers of this time often gave. What was it?",
          "Every person was free to turn to God and be saved",
          [("God had chosen before their birth the few who would be saved", "This is predestination, the older Calvinist teaching that many revival preachers softened or gave up."),
           ("Reason, and not strong feeling, was the way to religious truth", "Deists and Unitarians put reason first. The figures who kneel and throw up their arms show strong feeling."),
           ("Only a priest of an ancient church could forgive their sins", "Revival preachers were Protestants who told people to seek God directly.")],
          "If salvation was open to anyone who repented, it made sense to preach to a mixed crowd and to call for a decision on the spot. The message suited a time that put faith in the common person."),
         ("apush_p4_jacksonian", "causation",
          "Which development of the following years owed most to meetings like this one?",
          "The spread of societies that set out to reform drinking, prisons and slavery",
          [("The passage of state laws that gave tax money to one official church", "The movement ran the other way. Massachusetts, the last state to support churches with taxes, stopped in 1833."),
           ("The decline of the Methodists, whose members left for older churches", "The Methodists grew into one of the largest churches in the country."),
           ("The withdrawal of women from church work and from public causes", "Women made up much of the crowd at revivals and filled many of the reform societies.")],
          "Converts were told that they could turn away from sin, and many came to believe that society could too. Volunteer groups of the 1820s and 1830s put that belief to work."),
     ]},
]
