"""Why each written wrong answer of AP U.S. History is wrong (v3.21).

One block for each development of apush_gen.PERIODS, headed by the short form of its name, with nine notes in the
order of wrong_apush.WRONG: three for the wrong descriptions (d), three for the wrong causes (c), three for the wrong
effects (e). "=the Pequot War" stands for "That describes the Pequot War (1637)."; the year is filled in from the table.

A note says what the student may have confused. What it states as fact was compared with the English Wikipedia article
of the thing it names (December 2026); content/reviews/log/apush.jsonl names the pages for each development. Until v3.21
every one of these answers had the same three stock lines.
"""
from __future__ import annotations

import re


def slug(name):
    return "-".join(re.findall(r"[a-z0-9]+", name.lower().replace("'", "").replace("’", "")))


def parse(block):
    out, name = {}, None
    for line in block.strip().splitlines():
        line = line.strip()
        if line.startswith("#"):
            name = line[1:].strip()
            assert name not in out, name
            out[name] = {}
        elif line:
            kind, _, rest = line.partition(":")
            notes = [n.strip() for n in rest.split("|")]
            assert kind in "dce" and len(notes) == 3 and all(notes), (name, line)
            out[name][kind] = notes
    return out


NOTES = {}

NOTES.update(parse("""
# the-first-meeting-of-the-house-of-burgesses
d: Town meetings grew up in New England, and this assembly met in Virginia. | Burgesses were elected by the colonists. They were not appointed governors. | Only Virginia took part. It was no meeting of several colonies.
c: The company still ran Virginia in 1619. Direct royal rule came later, and it was no reason to call an assembly. | There was no revolt. The company offered the assembly to make the colony more attractive. | Virginia was not a Puritan colony. The company wanted settlers and profit.
e: Virginians elected their own assembly. They never had members in Parliament. | The company did not leave. It was trying to make the colony grow. | The company let the settlers elect the burgesses. It did not open every office to servants.

# the-founding-of-jamestown
d: This is Plymouth, founded in 1620. | Roanoke came first and did not last. | The colony was English. Spain's lasting settlement was in Florida.
c: This was the aim of Massachusetts Bay. | This idea belongs to Georgia, more than a century later. | This was the aim of Maryland.
e: The first years brought hunger, not profit. | The colony nearly failed but was not given up. | The settlers hoped for gold and found none. Tobacco paid instead.

# the-founding-of-massachusetts-bay
d: This is Plymouth. The Puritans of Massachusetts Bay were a larger and later group. | The Puritans wanted one reformed church and sent dissenters away. | This is Maryland.
c: Tobacco was the crop of the Chesapeake. | The settlers came for religious reasons, not to block the Dutch. | They wanted a state that upheld their church, not one that was separate from it.
e: This describes the Chesapeake. | Families came together in large numbers. Single young men were typical of Virginia. | Toleration drew people to Pennsylvania. Massachusetts punished dissent.

# the-headright-system
d: The land went to the person who paid for the voyage, not to the servant. | The law was about land for bringing people over, not about what they planted. | In New England land went to towns. This was Virginia.
c: The company did hope to sell goods other than tobacco. The grants had another purpose: to bring in people. | The grants rewarded those who brought workers, not soldiers. | The assembly was a separate step, taken in 1619.
e: Most servants got little or no good land. Wealth became less equal, not more. | Tobacco spread as more workers arrived. | The system brought more migrants, because someone else paid their passage.

# the-maryland-toleration-act
d: It covered only Christians who believed in the Trinity. | It protected Catholics and Protestants alike. | It gave no group political rights of its own.
c: The Puritans were rivals of the colony's Catholic founders. The act was meant to hold them off. | The act did not even protect Jews. | There was no such order. The Church of England was not made official by this act.
e: The act protected some kinds of worship. It did not separate church and state. | Protestants kept their rights. | The quarrel went on, and the act was overturned and restored more than once.

# the-mayflower-compact
d: The settlers wrote it themselves. It was no royal charter and gave no title to land. | The Wampanoag were not a party to it. It bound the settlers to one another. | It set up a civil government for Plymouth, not a church.
c: No assembly was required of them. They wrote the agreement themselves, on board the ship. | The settlers had left that church. They swore to obey laws that they made themselves. | It was signed before they had met the Wampanoag.
e: They still called themselves subjects of the king. | Women did not sign it or vote. | Plymouth governed itself for decades.

# the-navigation-acts
d: =the Stamp Act | This was the Proclamation of 1763. | The acts did the reverse. They limited trade with other nations.
c: Pirates were not the reason. The aim was to bring profit to England. | That war ended in 1763, more than a century after the first of these acts. | The acts were about trade, not religion.
e: Trade with the West Indies went on, some of it by smuggling. | The acts took choices about trade away from the colonies. | The acts were written to shut Dutch ships out.

# the-salem-witch-trials
d: Anne Hutchinson was tried and banished for her religious views in the 1630s, not for witchcraft. | =the First Great Awakening | The trials took place in Massachusetts.
c: The Awakening came about forty years later. | There was no such order. The first charges came from a group of girls in Salem Village. | Quakers were not the accused in 1692. The strains were inside a Puritan community.
e: The ministers lost standing because of the trials. | Courts became more careful about such evidence, not less. | No one was expelled in this way.

# bacons-rebellion
d: =the Stono Rebellion | The rebels were small farmers, servants and enslaved people, and their quarrel was with the governor. | =the Pueblo Revolt
c: The governor had no such plan. It was Bacon who promised freedom to those who joined him. | Virginia was not a Puritan colony, and the quarrel was over land and Native attacks. | The rebels wanted land. The headright system was not their target.
e: Slavery grew after the rebellion. | The large planters stayed in power and made slavery harsher. | The change went the other way, from servants to enslaved Africans.

# king-philips-war
d: =Bacon's Rebellion | =the Pequot War | The colonists fought Native nations of New England, not the French.
c: The conflict grew out of land and sovereignty in New England. France did not start it. | Trade went on for years. There was no such ban. | Quakers had been punished earlier, but this did not set off the war.
e: Native nations lost land and power. | Twelve towns were destroyed, but the colonies stayed and settlement went on. | The Wampanoag were defeated and lost their lands.

# the-first-great-awakening
d: This describes the Enlightenment, which put reason first. | =the Second Great Awakening | The revivals grew outside official control and often divided the established churches.
c: The governors did not lead the revivals. Traveling preachers did. | That war began in 1754, after the height of the revivals. | Preachers such as Whitefield drew huge crowds. The cause was a wish for a warmer, more personal faith.
e: The revivals split many churches into rival camps and weakened the old order. | Some colonies went on taxing people for churches until after independence. | Religious feeling grew, above all among Baptists and Methodists.

# the-founding-of-georgia
d: This is Maryland. | This is New York, taken from the Dutch in 1664. | This is Pennsylvania.
c: The founders at first banned slavery. | Gold played no part in the plan of the 1730s. | That war came twenty years later.
e: At first the founders banned slavery and limited the size of farms. | Spain held Florida until 1763. | Georgia was the last of the thirteen colonies to be founded. It did not become the largest.

# the-founding-of-pennsylvania
d: This is Maryland. | This is New Netherland, later New York. | Penn was a Quaker and welcomed people of many faiths.
c: This was one purpose of Georgia. | This was the aim of Massachusetts Bay. | Penn sought a refuge for Quakers, not gold.
e: Pennsylvania grew grain on family farms. | Penn's fair dealing kept the peace for many years, and immigrants came. | Settlers of many faiths were welcome.

# the-pequot-war
d: This took place in Virginia. The Pequot lived in Connecticut. | The Pequot, not the Dutch, were the target of the war. | =King Philip's War
c: Spain had no part in New England's wars. | Rhode Island's dissenters were not the cause. Land and trade were. | The Puritans themselves had left the Church of England's ways behind.
e: The English won, and more settlers came. | The Pequot were nearly destroyed as a nation. | Settlement spread faster after the war.

# the-pueblo-revolt
d: The Spanish came back after about twelve years. | The revolt was in New Mexico, not Florida. | At Acoma it was the Spanish who destroyed a town, and that was in 1599.
c: The Pueblo rose against forced labor and attacks on their religion, not against such a plan. | France had no part in the revolt. | The missions were still at work. Their pressure on Native religion was the complaint.
e: Spain retook New Mexico in the 1690s. | They were more careful than before and let many practices go on. | The English were far away on the Atlantic coast.

# the-stono-rebellion
d: =Bacon's Rebellion | This was Gabriel's plan of 1800, and it was stopped before it began. | The rising in New York came in 1712. Stono is in South Carolina.
c: No such law existed. The code passed after the revolt forbade teaching them to write. | Planters were buying more enslaved Africans, not fewer. | The rebels were drawn by Spain's promise of freedom in Florida.
e: The colony made slavery harsher. It did not begin to end it. | Spain had offered freedom to people who reached Florida. | The new code tightened the rules.

# the-trial-of-john-peter-zenger
d: This was James Otis, in 1761, on searches by customs officers. | The jury found Zenger not guilty. | This was the trial after the Boston Massacre.
c: This tax, the Stamp Act, came thirty years later. | The case began with articles against the governor, not with a license law. | The quarrel was about a newspaper, not about churches.
e: The verdict changed no law, but it encouraged printers. | The verdict went against the governor, and Zenger became a symbol of a free press. | He was acquitted and went on printing.
"""))

NOTES.update(parse("""
# the-battle-of-saratoga
d: This is Yorktown, in 1781. | This was the loss of New York in 1776. | This was Trenton, at the end of 1776.
c: The army at Saratoga came south from Canada. Yorktown was fought four years later. | The Americans had invaded Canada in 1775 and failed. Here the British were the invaders. | France had not yet entered the war. Its alliance was a result of the battle.
e: Britain fought on for years. Peace came in 1783. | Spain got Florida back in 1783 and gave it up only in 1819. | The British held New York City until the end of the war.

# the-boston-massacre
d: This was Lexington and Concord, in 1775. | =the Boston Tea Party | No such attack took place in 1770. It was a street clash with soldiers.
c: This was the Tea Act of 1773. | This was in 1775, at Lexington. | The port was closed in 1774, as a punishment for the tea.
e: Two soldiers were found guilty of a lesser crime, and Britain did not apologize. | This was the answer to the Tea Party, four years later. | Independence came six years later.

# the-boston-tea-party
d: Boycotts were an older protest. Here the tea itself was destroyed. | Protests against stamps belong to 1765. | =the Boston Massacre
c: The act made tea cheaper. The tax that stayed on it was the grievance. | A new law on housing soldiers came afterward, in 1774. | The protest was about tea and taxes, not courts.
e: Parliament punished Massachusetts. It did not give way. | The company went on trading. | Other colonies sent food and called the First Continental Congress.

# the-declaration-of-independence
d: =the Articles of Confederation | This was the Olive Branch Petition of 1775. | =the Bill of Rights
c: France entered the war in 1778, after Saratoga. | Parliament made no such offer in time. | Yorktown was fought five years later.
e: Seven more years passed before Britain accepted it. | Some northern states began to end slavery, and the southern states kept it. | The first national government was weak and could not tax.

# the-french-and-indian-war
d: The war was fought against France, over the Ohio country and Canada. | This is the quarrel that followed the war and led to the Revolution. | The war was between Britain and France. The Iroquois were courted by both.
c: Britain and France were rivals for land. No such tax was the cause. | Spain was not the cause. The fighting began near the Ohio River. | The question of representation came up after the war, when Britain began to tax.
e: France lost Canada. | Britain tightened its rules and added taxes. | Britain kept an army in America and asked the colonies to help pay for it.

# the-proclamation-of-1763
d: It closed those lands to settlers. | This was the Quartering Act. | This was one of the Coercive Acts of 1774.
c: The order kept settlers off the land. It was not a plan to sell it. | France had just been beaten and had given up its lands there. | The Stamp Act came two years later.
e: Many settlers already lived beyond the line, and the order angered people who wanted land there. | Native nations did not give up the valley in this way. | Britain kept troops there, which was one reason for new taxes.

# the-publication-of-common-sense
d: This was The Federalist, in 1787 and 1788. | Dickinson hoped to mend the quarrel. Paine wanted to end the tie. | =the Declaration of Independence
c: The alliance came two years later, in 1778. | Congress did not ask for it. Paine wrote it on his own. | Saratoga was fought more than a year later.
e: The pamphlet turned many people against the king. | Congress declared independence six months later. | Britain made no such offer.

# the-stamp-act
d: These were the Townshend duties of 1767. | =the Navigation Acts | This was the Sugar Act of 1764.
c: The tea was destroyed in 1773, eight years later. | The tax was meant to raise money for troops, not to help merchants. | The money was for soldiers, not for the clergy.
e: Protest was so strong that the tax was repealed in a year. | The colonies never had seats in Parliament. That was the complaint. | No assemblies were closed by troops over the stamps.

# the-treaty-of-paris-of-1783
d: This was the Treaty of Paris of 1763. | This was the alliance of 1778. | This was the Treaty of Ghent.
c: The Americans tried to take Quebec in 1775 and failed. | This was a British victory and did not lead to peace. | Spain fought against Britain, not for it.
e: Britain gave up the land as far as the Mississippi. | Florida went to Spain, and Canada stayed British. | France did not get this land back.

# jays-treaty
d: This was Pinckney's Treaty of 1795. | This was the Convention of 1800 with France. | This was the Treaty of Ghent, twenty years later.
c: Hamilton favored good relations with Britain, not a tie with France. | Spain controlled New Orleans. This was the subject of a treaty with Spain. | Congress did not declare war. The treaty was meant to avoid one.
e: Britain went on seizing sailors, and Republicans hated the treaty. | France was angry with the treaty, and relations grew worse. | Spain opened the river to American trade in the same year.

# shays-rebellion
d: =the Whiskey Rebellion | =Bacon's Rebellion | Unpaid soldiers did threaten Congress in 1783. These were farmers in debt.
c: This tax led to the Whiskey Rebellion of 1794. | These seizures belong to the 1790s. | Hamilton's plan came in 1790, under the Constitution.
e: The state put the rising down and kept its courts. | Congress had no power to tax. That was the weakness people saw. | They concluded that it held too little.

# the-alien-and-sedition-acts
d: The import of captives was banned in 1808, by a different law. | The acts did the opposite on both counts. | These were the Virginia and Kentucky Resolutions, written in answer to the acts.
c: The Federalists passed the acts. This was the fear of their opponents. | The tax revolt was over by 1794. The fear was of France and of critics at home. | The quarrel of 1798 was with France.
e: The Court made no such ruling. The question was left to politics. | The Federalists lost the election of 1800. | The acts made the road to citizenship longer.

# the-articles-of-confederation
d: The Articles had no president and no national courts. The Constitution added them. | This was the Albany Plan of 1754. | =the Bill of Rights
c: A strong government with power to tax is what the Articles did not provide. | France did not shape the plan. | Each state had one vote. Large states got their way only later, in the House.
e: Congress could not tax, so it could not pay for this. | Congress had no power to do so. | There was no executive branch.

# the-bill-of-rights
d: The amendments did not set rules for voting. States did that. | The Declaration lists grievances against the king. | These were the Virginia and Kentucky Resolutions of 1798.
c: The critics who asked for these amendments feared too much power, not too little. | The Court had made no such ruling. | Those acts came in 1798, seven years later.
e: At first the amendments limited only the federal government. | They limited the federal government. | Property rules were set by the states and went away slowly.

# the-constitutional-convention
d: This was the Annapolis Convention of 1786. | This was the Continental Congress of 1776. | =the Hartford Convention
c: This demand came afterward, in the debate over ratifying the Constitution. | The delegates met because the Articles were too weak, not because of a war. | The complaint was that Congress was too weak, not that the states were.
e: This is close to the old Articles. The plan had two houses, a president and courts. | The Articles were replaced. | The trade in captives could be banned after twenty years. Slavery was left in place.

# the-northwest-ordinance
d: This was the Proclamation of 1763. | =the Missouri Compromise | =the Homestead Act
c: Louisiana was bought in 1803 and lies west of the Mississippi. | The law barred slavery there. | Britain kept Canada.
e: The law promised that they could become states equal to the old ones. | Slavery was barred there. | Native nations got no seats, and their land was taken.

# the-whiskey-rebellion
d: =Shays' Rebellion | The farmers rose against a tax, not against treaties. | New England merchants protested against the embargo of 1807.
c: These hardships led to Shays' Rebellion. | The British forts were a different quarrel. | Congress sold western land. There was no ban.
e: The tax stayed in force for years, and Hamilton was not dismissed. | The rebel leaders fled before the militia arrived, and there was no battle. | The federal government went on collecting its own taxes.

# washingtons-farewell-address
d: He warned against permanent alliances with anyone. | These were Hamilton's plans of 1790 and 1791. | =the Monroe Doctrine
c: Those acts were passed in 1798, under John Adams. | He was leaving office. | The address was advice to the people, not an answer to Congress.
e: The country stayed neutral, as he had advised. | The parties grew stronger in the next election. | A limit of two terms was added only in 1951.
"""))

NOTES.update(parse("""
# marbury-v-madison
d: =McCulloch v. Maryland | This was Gibbons v. Ogden, in 1824. | This was Worcester v. Georgia, in 1832.
c: Jefferson's party did try this, but it was not the start of the case. | This led to Gibbons v. Ogden. | There was no earlier ruling against him.
e: The Court, not Congress, got the last word. | The ruling gave this power to judges, not to states. | The Court said that it could not order this, so Marbury never got his post.

# mcculloch-v-maryland
d: =Marbury v. Madison | This was the Dartmouth College case, also in 1819. | The Court ruled that Congress did have this power.
c: Jackson's veto came in 1832. | The quarrel was over a tax on the national bank, not on state banks. | This was not at issue. The case was about a bank.
e: The ruling said that states may not tax or control federal agencies. | The Court upheld the bank. | Congress was allowed to charter a bank.

# the-election-of-1800
d: This was the election of 1824. | It was the other way round. | This was the election of 1860.
c: The embargo came in 1807. | The convention met in 1814. | The call for war with Britain came in the years before 1812.
e: The Federalists gave up office peacefully. | The Constitution stayed in force. | Parties went on, and the Republicans grew stronger.

# the-embargo-act
d: This was a protective tariff. The first came in 1816. | This belongs to the quarrel with France in 1798. | War was declared five years later, in 1812.
c: The merchants wanted to trade and hated the law. | Britain did not invade until the War of 1812. | The United States had owned New Orleans since 1803.
e: Neither country gave way, and the embargo was dropped in 1809. | Trade was shut off by law, and American ports suffered. | New England turned against Jefferson's party.

# the-hartford-convention
d: The War Hawks wanted the war. These delegates opposed it. | This was the Annapolis Convention of 1786. | =the Nullification Crisis
c: Tariffs were a later grievance, and a southern one. | New England opposed the war. | This was a reason for the war, not for a meeting against it.
e: The delegates did not vote to leave the Union. | They asked for such a change and did not get it. | The party never won the presidency again.

# the-louisiana-purchase
d: This was the treaty with Spain of 1819. | This followed the Mexican-American War. | This was the Oregon Treaty of 1846.
c: The concern was New Orleans and the river. Texas was not part of the plan. | Waterloo was fought in 1815. | The Federalists criticized the purchase.
e: Spain protested but did not go to war. | Jefferson's party was the one that favored growth to the west, and it only grew stronger. | The treaty left slavery alone. The question came to a head in 1820.

# the-missouri-compromise
d: =the Compromise of 1850 | =the Kansas–Nebraska Act | This was agreed on in 1787, when the Constitution was written.
c: This was the background to the Compromise of 1850. | This was the Dred Scott decision of 1857. | This anger followed the act of 1850.
e: Slavery was allowed south of the line and in Missouri. | The question came back with every new territory. | It was the other way round, and slavery was barred north of the line.

# the-monroe-doctrine
d: =Washington's Farewell Address | This was the Roosevelt Corollary of 1904, which added to the doctrine. | This was the Rush–Bagot agreement of 1817.
c: These seizures belong to the years before 1812. | Spain had already given up Florida by treaty in 1819. | There was no such plan. The fear was of Europe's plans.
e: European powers kept the colonies that they still held. | The United States acted alone and joined no alliance. | The statement said that the country would stay out of Europe's wars.

# the-war-of-1812
d: This was the undeclared war with France around 1798. | =the Mexican–American War | This quarrel was settled by a treaty in 1846.
c: New England's merchants opposed the war, which cut off their trade. | Florida belonged to Spain. | Britain did not start the war to win back its colonies.
e: The Americans tried to take Canada and failed. | Opposition to the war ruined the party. | The treaty restored things as they were and paid no damages.

# nat-turners-rebellion
d: =the Stono Rebellion | =John Brown's raid on Harpers Ferry | This was Denmark Vesey's plan of 1822.
c: Britain had made such offers in earlier wars, not in 1831. | Virginia had no such law. It debated the idea after the revolt and turned it down. | Union troops came to Virginia in the 1860s.
e: Virginia's lawmakers debated this and voted against it. | The laws were made harsher. | Virginia debated slavery that winter, and the side that defended it won.

# the-bank-war
d: This was over Worcester v. Georgia. | This was in 1791, in Washington's time. | =McCulloch v. Maryland
c: The bank held the government's money and dealt with it all the time. | The Court had upheld the bank in 1819. | Southern planters wanted lower tariffs.
e: The bank lost its charter. | The Democrats split over slavery in 1860, not over the bank. | The Federalists were gone. The new party was the Whigs.

# the-completion-of-the-erie-canal
d: The first western railroads came after the canal. | This was the National Road. | The canal ran from the Hudson to the Great Lakes, not to the Gulf.
c: New York State paid for the canal. Congress did not. | Southern cotton went by sea. | Railroads came later. The canal was the answer to costly wagon trips.
e: New York pulled ahead of every other port. | Cheap transport did the reverse and let farmers sell far away. | Costs fell, and trade between East and West grew.

# the-founding-of-the-liberator
d: Douglass founded his own paper in 1847. | This was the American Colonization Society, which Garrison attacked. | =the publication of Uncle Tom's Cabin
c: This law was passed in 1850. | This was the Dred Scott decision of 1857. | That war began in 1846.
e: Most northerners were slow to follow. A Boston mob seized Garrison in 1835. | Southern states tried to keep such papers out. | Slavery in the capital lasted until 1862.

# the-indian-removal-act
d: =the Dawes Act | The act took this land. It did not protect it. | This was a law of 1924.
c: In 1832 the Court ruled against Georgia. | Some reformers opposed removal, and they lost. | California's gold was found in 1848.
e: Nearly all of them were forced to leave. | Most of the Cherokee were driven west in 1838. | The land was opened to white settlers.

# the-nullification-crisis
d: =the Hartford Convention | Georgia's quarrel was over the Cherokee, not over a tariff. | South Carolina left the Union in 1860, after Lincoln's election.
c: This was McCulloch v. Maryland, and it was about a bank. | The bank was another quarrel of the same year. | The crisis was about a tariff. South Carolina had no complaint about removal.
e: It stayed in the Union and withdrew its order after the compromise. | Tariffs were lowered step by step, not ended. | The Court made no such ruling.

# the-rise-of-the-lowell-mills
d: The plantations grew the cotton. The mills turned it into cloth. | The mills took the work out of the home. | The first workers were mostly young women from farms. Immigrants came later.
c: The mills were in New England. | Large numbers of Irish immigrants came in the 1840s. | New machines and investment, not a fall in demand, brought the mills.
e: Cloth was made more and more in factories. | Owners cut wages, and the workers walked out. | Women in Massachusetts won the full right to vote only in 1920.

# the-second-great-awakening
d: =the First Great Awakening | This is the Enlightenment. | This is transcendentalism.
c: States were giving up such laws. | Congress gave no money to churches. | The number of churches grew.
e: Membership grew, above all among Methodists and Baptists. | The revivals taught that people could improve themselves and society. | The last states gave up official churches in these years.

# the-seneca-falls-convention
d: Slavery was not its subject, although many who came had worked against it. | No party did so at this meeting. It issued a declaration. | The temperance movement was a separate campaign.
c: This amendment came in 1870. | The leaders were reformers such as Elizabeth Cady Stanton and Lucretia Mott, not factory workers. | Congress passed no such act.
e: Women waited until 1920. | No such amendment was passed. | A few states began to change these laws, one at a time.

# the-trail-of-tears
d: This was the Long Walk of the Navajo in the 1860s. | The Cherokee were marched under guard, to what is now Oklahoma. | The flight of the Nez Perce was in 1877.
c: The Court had ruled in their favor. | The Cherokee used the courts, not war. | This gold was found in the 1870s, in the West.
e: They did not get their homeland back. | Jackson was never impeached. | Georgia gave the land to white settlers.
"""))

NOTES.update(parse("""
# the-attack-on-fort-sumter
d: Harpers Ferry was seized by John Brown in 1859 and again after the war began. | At Sumter the Confederates fired and the Union held the fort. | This was Bull Run, in July 1861.
c: The proclamation came in 1863. | The blockade was ordered after the attack. | Congress never declared war on them, because Lincoln denied that they had left the Union.
e: Four slave states stayed in the Union. | Britain stayed neutral. | Lincoln called for 75,000 men to put down the rebellion.

# the-battle-of-gettysburg
d: This was Vicksburg, which fell at the same time. | This was Antietam, in 1862. | This was Chancellorsville, two months before.
c: Grant was at Vicksburg in 1863. His march on Richmond came in 1864. | Lee marched into Pennsylvania. No such plan by sea existed. | Sherman's march took place in 1864.
e: The war went on for almost two more years. | Britain never did so. | Lee's army went back to Virginia and stayed on the defensive.

# the-black-codes
d: These were the Civil Rights Act and the Reconstruction Acts, passed in answer to the codes. | These were the Jim Crow laws. | These were the personal liberty laws of the 1850s.
c: The troops left in 1877. The codes came first. | Congress did not ask for them and acted against them. | Northern investors did not write these laws.
e: Republicans in Congress kept the southern states' new members out. | The codes turned many northerners against his plan. | The codes were written to prevent this.

# the-compromise-of-1877
d: =the Compromise of 1850 | The war had ended in 1865, with surrender and no bargain. | This was the Oregon Treaty of 1846.
c: The amendment had been ratified in 1870. | Johnson was impeached in 1868. | The Court did not stop these acts.
e: The troops were withdrawn. | The Republican, Rutherford Hayes, became president. | No new civil rights law was passed until 1957.

# the-creation-of-the-freedmens-bureau
d: Little land was ever given out, and most of it was taken back. | This was the American Colonization Society. | The Bureau dealt with food, schools and contracts, not elections.
c: The Bureau was to help freed people, not planters. | Johnson pardoned former Confederates, but the Bureau was set up before he was president. | The war was nearly over. The need was for food and schools.
e: Hopes for land were disappointed. | The states never took it over. Congress let it end in 1872. | Sharecropping spread in these years.

# the-emancipation-proclamation
d: It left out the loyal slave states. | =the Thirteenth Amendment | It freed people in the areas in rebellion. It did not make anyone a citizen or a voter.
c: The border states wanted to keep slavery. | The Court had made no such ruling. | Britain set no such condition, though the order did please many people there.
e: This took the Thirteenth, Fourteenth and Fifteenth Amendments. | Both countries stayed out of the war. | The border states stayed in the Union.

# the-fifteenth-amendment
d: =the Nineteenth Amendment | Poll taxes in federal elections were ended in 1964. | =the Fourteenth Amendment
c: Southern Democrats fought against Black voting. | There was no such ruling. | Johnson left voting to the states and vetoed a bill for Black voters in the capital.
e: The amendment split the women's movement. | These were used to get around the amendment. | Southern states took the vote away again by about 1900.

# the-fourteenth-amendment
d: =the Thirteenth Amendment | =the Nineteenth Amendment | =the Fifteenth Amendment
c: Johnson opposed the amendment and pardoned former Confederates. | They had to ratify it in order to return. They did not ask for it. | The Court had denied citizenship in Dred Scott. The amendment undid this ruling.
e: The Court allowed segregation in 1896. | Women waited until 1920. | The amendment gave the federal government more power over states.

# the-homestead-act
d: This was the Morrill Act, passed in the same year. | This was the Pacific Railroad Act, passed in the same year. | =the Dawes Act
c: Southern planters had opposed free homesteads. | Native nations did not agree to this. They were pushed off the land. | Gold was found in California in 1848. The act of 1862 was about farms.
e: Homesteads under this act were mostly in the West. Few freed people had the means to claim one. | The settlers took their land. | Settlement sped up, because the land was nearly free.

# the-thirteenth-amendment
d: =the Fourteenth Amendment | =the Fifteenth Amendment | =the Emancipation Proclamation
c: The Court made no such ruling, but people feared that a wartime order might not last. | The South did not offer this. | The Bureau did not ask for it. Congress and the states acted.
e: This took two more amendments. | The amendment ended slavery there too. | Owners were paid nothing.

# john-browns-raid-on-harpers-ferry
d: Brown did this in Kansas in 1856. The raid came three years later. | =Nat Turner's Rebellion | The raid came before the war.
c: Republicans denied any part in the raid. | Lincoln was elected a year later. | Congress passed no such law.
e: Few enslaved people were able to join, and the raid failed in two days. | Brown was hanged, and many northern leaders condemned the raid. | They left more than a year later, after Lincoln's election.

# the-annexation-of-texas
d: This was the Gadsden Purchase of 1853. | Texas had been independent since 1836. It was not won in this war. | The war followed the annexation.
c: Abolitionists opposed annexation, because Texas had slavery. | Mexico refused to sell and still claimed Texas. | Gold had no part in it.
e: Mexico had warned that it would break off relations, and war came in 1846. | Texas came in as a slave state. | Britain did not go to war over Texas.

# the-compromise-of-1850
d: =the Missouri Compromise | =the Kansas–Nebraska Act | California came in free, and slave sales ended only in the capital city.
c: The fighting in Kansas came after 1854. | This ruling came in 1857. | That crisis was in 1832.
e: The calm lasted only a few years. | Only the slave trade was ended there. | Northerners resisted, and several states passed laws against it.

# the-dred-scott-decision
d: The Court said that living on free soil had not made Scott free. | =Plessy v. Ferguson | The case was about territories and citizenship, not about paying for captures.
c: Congress did not admit Kansas until 1861, as a free state. | Scott was enslaved and asked for freedom, not for the vote. | Scott himself brought the case.
e: Republicans rejected the ruling and won the election of 1860. | The ruling made the quarrel worse. | The ruling said that they were not citizens.

# the-election-of-1860
d: =the Compromise of 1877 | There were four candidates, and Lincoln won no southern state. | This was the election of 1864.
c: Lincoln said that he would not touch slavery where it existed. | The attack came after he took office. | The Republicans won.
e: They did not wait. Seven had left before he took office. | The plans for a compromise failed. | It was the other way round.

# the-kansas-nebraska-act
d: Neither became a state by this law. The settlers were to decide. | =the Homestead Act | This was the old rule of 1820, which the act repealed.
c: Few leaders asked for this. The question was the western territories. | This ruling came three years later, in 1857. | Abolitionists opposed the act.
e: The Whig Party fell apart. | The act opened them to slavery if the settlers chose it. | The act did away with the line.

# the-mexican-american-war
d: This was the Texas Revolution of 1835 and 1836. | The dispute over Oregon was settled by treaty. | =the Spanish–American War
c: Mexican troops did not enter Louisiana. The clash was on the Rio Grande. | Most northern Whigs opposed the war. | Mexico had no such alliance.
e: Mexico lost the war and gave up its claim to Texas. | Slavery in the new lands was left open, and that is why the quarrel began. | The United States took about half of Mexico, not all of it.

# the-publication-of-uncle-toms-cabin
d: Douglass's Narrative came out in 1845. | =the founding of The Liberator | This was Hinton Helper's book of 1857.
c: This was in the Dred Scott case of 1857. | The raid was in 1859. | The violence began after 1854.
e: Importing captives had been illegal since 1808. | The act stayed in force until the war. | Southern readers were furious and wrote answers to it.

# the-wilmot-proviso
d: Some proposed this as a compromise. Wilmot wanted slavery banned everywhere in the new land. | It passed the House but never became law. | This was popular sovereignty.
c: This demand was met in 1850. | This ruling came in 1857. | The fighting there began in the 1850s.
e: The ban did not pass. | Each party split into northern and southern wings on the vote. | The war went on until 1848.
"""))

NOTES.update(parse("""
# the-completion-of-the-transcontinental-railroad
d: =the completion of the Erie Canal | The telegraph line was finished in 1861. | Private companies built the line, and it ran to California.
c: Private companies built it, with land and loans from the government. | Plains nations did not sell their land for it. | The Black Hills rush came in the 1870s, after the railroad.
e: Hunters who came by rail helped to wipe out the herds. | New towns grew up along the line. | They lost land and gained nothing from the railroad.

# the-dawes-act
d: =the Indian Removal Act | This was the Indian Reorganization Act of 1934, which ended the policy. | This came in 1924. Under the act of 1887 only those who took plots could become citizens.
c: Most Native leaders opposed it. | Ranchers wanted the land opened, not enlarged. | The act was about land and farming, not soldiers.
e: The act weakened them. | Many had poor land and no money for tools, and lost their plots. | About two-thirds of the land was lost by 1934.

# the-formation-of-the-standard-oil-trust
d: U.S. Steel was formed in 1901 by J. P. Morgan. | The Supreme Court ordered this in 1911. | There was no such agency.
c: No law asked for it. The owners wanted control of the market. | The great Texas fields were found in 1901. | Wages were not the aim.
e: Competition almost disappeared. | The refineries stayed private. | Rockefeller stayed in charge until he retired.

# the-founding-of-the-american-federation-of-labor
d: This was the Knights of Labor. | This was the Industrial Workers of the World, founded in 1905. | This was the Congress of Industrial Organizations of the 1930s.
c: The Federation spoke for skilled workers and kept out of party politics. | The strike came eight years later. | Gompers rejected socialism.
e: The Federation did not aim to win Congress. It bargained with employers. | It was an alliance of craft unions, made up mostly of skilled workers. | It used strikes to win better contracts, not a revolution.

# the-great-railroad-strike
d: =the Pullman Strike | =the Homestead Strike | These workers were on the railroads, not in textile mills.
c: There was no such law. | This was Eugene Debs, in 1894. | There was no such order. Few railroad workers had a union.
e: The strike was put down by militia and federal troops, with no such gains. | The railroads stayed in private hands. | This came in 1935.

# the-homestead-strike
d: =the Pullman Strike | =the Great Railroad Strike | The Lawrence strike was in 1912.
c: The union wanted to keep its contract, not to take over the mill. | It was the company, not a court, that set out to break the union. | The company brought in guards and new workers, but this was no quarrel over the Chinese.
e: The union lost. | The strike ended in defeat. Steel companies gave up the twelve-hour day only many years later. | He sent the militia, and the company won.

# the-massacre-at-wounded-knee
d: Sand Creek was in 1864. | This was the Little Bighorn, in 1876. | This was in 1877.
c: This was in a war with the Modoc in the 1870s. | The Lakota were already on reservations. | There was no such plan.
e: The Black Hills were not given back. | Reservations stayed. | The movement died down after the killings.

# the-publication-of-the-gospel-of-wealth
d: This was Progress and Poverty, of 1879. | This was Bellamy's Looking Backward, of 1888. | Carnegie argued that they did owe something: their fortunes.
c: The essay came from an owner, not from workers. | An income tax was not passed until 1894. | No court made such a ruling.
e: Carnegie gave to libraries and still agreed to break the union at Homestead. | Such taxes came in the twentieth century. | He sold his company to J. P. Morgan in 1901.

# the-pullman-strike
d: =the Homestead Strike | =the Great Railroad Strike | This was the coal strike of 1902, under Theodore Roosevelt.
c: The company cut the wages. | Immigrants were not the issue. Wages and rents were. | The factory stayed open.
e: The company gave way on neither. | The government sent troops. | The union was broken.

# plessy-v-ferguson
d: =the Dred Scott decision | =Brown v. Board of Education | The Court did this in 1898, in Williams v. Mississippi.
c: The case was about a railroad car, not about voting. | This was Brown, in the 1950s. | This was Dred Scott, in the 1850s.
e: States segregated schools, parks and much else. | Black schools got far less money. | The amendment stayed but gave little protection.

# the-chinese-exclusion-act
d: =the Immigration Act of 1924 | This was the literacy test of 1917. | This was the Gentlemen's Agreement of 1907.
c: The railroads had profited from Chinese workers. | There was no such war. | The pressure came from workers in the West.
e: The act also barred them from citizenship. | The act named only the Chinese. | Europeans were not covered.

# the-election-of-1896
d: This was in 1912. | It was the other way round. | =the Compromise of 1877
c: This was a main issue in 1900. | The party split in 1912. | Hawaii was annexed in 1898.
e: The Populists joined Bryan's campaign and faded. | McKinley kept the gold standard. | Republicans won most elections until 1932.

# the-founding-of-hull-house
d: This was the Henry Street Settlement in New York. | This was the Woman's Christian Temperance Union. | The Children's Bureau was set up in 1912.
c: Jane Addams and Ellen Starr founded it. The city did not. | Immigrants were the people whom it served. | The founders wanted to help neighbors, not to train workers for owners.
e: Immigration kept growing. Its peak at Ellis Island came in 1907. | The machines lasted for decades. | Aid to the poor stayed mostly private and local until the 1930s.

# the-interstate-commerce-act
d: =the Sherman Antitrust Act | This was a law of 1906. | The railroads stayed private.
c: The complaints were about rates, not wages. | The act limited the railroads. They did not ask for it. | In 1886 the Court said that states could not regulate this trade, so Congress had to act.
e: A commission was set up to watch the rates. | The act set rules for the railroads. It did not break them up. | Regulation went on and grew.

# the-omaha-platform
d: This was in 1912. | This was the policy of the American Federation of Labor. | This was the Cross of Gold speech of 1896.
c: Farmers wanted lower tariffs. | The war came six years later. | There was no such ruling.
e: Their candidate won about a million votes and lost. | The country stayed on gold. | The income tax and the direct election of senators became law.

# the-pendleton-act
d: =the Interstate Commerce Act | This is the spoils system, which the act cut back. | This was the Seventeenth Amendment.
c: The Populists were founded nearly ten years later. | There was no such ruling. | Party bosses opposed the act.
e: The act took jobs away from them. | At first it covered only about one job in ten. | Cabinet members are still chosen by the president.

# the-sherman-antitrust-act
d: =the Interstate Commerce Act | This was the Sherman Silver Purchase Act, also of 1890. | This came in 1914, in the Clayton Act.
c: The act was not about foreign trade. | Shorter hours were a separate cause. | The breakup came in 1911, under this act.
e: In 1895 the Supreme Court narrowed what the act could reach. | Courts used the act against unions. | A great wave of mergers came at the end of the 1890s.
"""))

NOTES.update(parse("""
# executive-order-9066
d: This was Executive Order 8802, in 1941. | This was President Truman's order of 1948. | This was a law of 1913.
c: No such proof was ever found. | The Court gave no such order. | Japan never landed there.
e: Some were held one by one, but not whole communities. | The Court upheld it in 1944. | About two-thirds of the people removed were citizens.

# the-attack-on-pearl-harbor
d: Germany did attack American ships in 1941, but this strike came from Japan. | Japan invaded the Philippines afterward. | This was in April 1942.
c: War with Germany came after the attack. | Midway was fought in 1942. | The United States sent aid to China, not an army.
e: Japan never landed in Hawaii. | The attack ended neutrality. | Congress declared war the next day.

# the-court-packing-plan
d: He won a third term in 1940. That was another matter. | The plan would have added justices. It set no such term. | This ruling came in 1935 and was one cause of the plan.
c: The Court heard them and ruled against several laws. | Roosevelt had not yet had the chance to name a single justice. | No justice was impeached.
e: Congress refused. | He won again in 1940. | The Court upheld both laws in 1937.

# the-dropping-of-atomic-bombs-on-japan
d: The raid on Tokyo came in March 1945, with ordinary bombs. | This was in 1952. | Germany had surrendered before the bomb was ready.
c: No Japanese army landed there. | The Soviet Union made no such demand. | The war went on, and an invasion of Japan was being planned.
e: Japan surrendered within days. | An arms race followed. | The Soviet Union kept its hold there.

# the-first-hundred-days-of-the-new-deal
d: This was the Great Society of 1964 and 1965. | Those rulings came in 1935 and 1936. | These belong to the Second World War.
c: This was in 1941. | Prices had fallen in the Depression. | The Court had struck down no such laws by 1933.
e: Unemployment stayed high through the 1930s. | The banks were closed for a few days and inspected. They stayed private. | The Court did not stop relief.

# the-gi-bill
d: This was the draft law of 1940. | =the Marshall Plan | =the creation of Medicare
c: That war began six years later. | Colleges were not the reason. The fear was of jobless veterans. | Unions did not ask for this law.
e: Veterans without work got weekly payments for up to a year, and many others went to college. | Black veterans were often shut out of loans and colleges. | Many went to college or bought homes in the suburbs.

# the-lend-lease-act
d: These were the Neutrality Acts of the 1930s. | This was cash-and-carry, in 1939. | =the Marshall Plan
c: The act came nine months before the attack. | Germany declared war in December 1941. | The United States never joined the League.
e: War came in December, after Pearl Harbor. | Britain was running out of money, which is why the act was passed. | The act moved away from neutrality.

# the-social-security-act
d: =the Wagner Act | This came in 1965, with Medicare and Medicaid. | This was a law of 1938.
c: The Court made no such demand. | The push came from the hardship of the Depression, not from business. | The war came later. Veterans got the GI Bill.
e: Farm and domestic workers were left out at first, and many of them were Black. | Health insurance was not part of the act. | It fell over decades, not in a year.

# the-stock-market-crash
d: This was the bank holiday of March 1933. | That panic was in 1907. | Farm prices did fall after 1920, but this was a crash in shares.
c: Taxes on the rich had been cut in the 1920s. | Such spending began after the crash. | Wages rose slowly, which left many people unable to buy.
e: It had been created in 1913. | Farm prices fell further, and many rural banks failed. | The slump lasted more than ten years.

# the-wagner-act
d: =the Social Security Act | This was the Taft–Hartley Act of 1947. | This was the National Industrial Recovery Act of 1933.
c: The act helped unions, not the companies. | That act was passed in the same year and stayed in force. | The war came several years later.
e: The act protected the right to strike. | It grew rapidly. | The act forbade this.

# american-entry-into-world-war-i
d: This was in December 1941. | Those troops went to Mexico in 1916. | The Senate voted against joining.
c: No German troops landed there. Germany only offered Mexico an alliance. | The British blockade did hamper American trade, but German submarine attacks brought on the war. | There was no such attack.
e: Hard fighting went on until November 1918. | Germany lost and had to accept the Allies' terms. | The Senate refused.

# the-federal-reserve-act
d: This was a law of 1933. | This too was a law of 1933. | It set up twelve regional banks, owned by their member banks.
c: The crash came sixteen years later. | The canal was nearly finished by 1913. | The war had not yet begun.
e: Insurance came in 1933. | The gold standard lasted into the 1930s. | Banks stayed private.

# the-immigration-act-of-1924
d: =the Chinese Exclusion Act | =the Immigration and Nationality Act of 1965 | This was the law of 1917.
c: The Depression began five years later. | Unions wanted fewer immigrants, not more. | There was no such treaty.
e: The Americas were left out of the quotas. | These were the arrivals that the law cut most. | The law shut out nearly all Asians.

# the-nineteenth-amendment
d: This was the Eighteenth Amendment. | This was the Seventeenth Amendment. | No such amendment has been passed.
c: In 1875 the Court had ruled that it did not. | Only one woman had sat in Congress before the amendment passed. | Most southern legislatures opposed it.
e: Women entered Congress one by one in the 1920s. | This amendment fell short in 1982. | Poll taxes, tests and threats still kept most of them from voting.

# the-pure-food-and-drug-act
d: This was Prohibition, in 1920. | The large packing companies were not broken up by this law. | The agency for railroads dates from 1887.
c: The law was about safe food and honest labels, not insurance. | There was no such ruling. | Farmers' anger at railroads led to other laws.
e: They were not banned. Makers had to put the active ingredients on the label. | The law dealt with purity, not prices. | The law did the reverse.

# the-scopes-trial
d: This was the case of Sacco and Vanzetti. | Limits on speech in wartime were upheld in 1919. This trial was about a school. | The law was about evolution, not prayer.
c: No federal law did this. | Prohibition was another quarrel of the decade. | This ruling came in the 1960s.
e: The Court did so only in 1968. | Fights over teaching evolution went on in the courts for decades. | The state kept the law until 1967.

# the-senates-rejection-of-the-treaty-of-versailles
d: The Senate voted for war in 1917. | The Senate approved this in 1945. | The country stayed neutral until 1917. No such alliance was voted on.
c: Wilson went to Paris himself. | Germany lost its colonies. The dispute was about the League. | Many senators wanted fewer ties to Europe, not more.
e: A separate peace was made in 1921. | Wilson was ill and did not run in 1920. | The League lasted until the 1940s, without the United States.

# the-spanish-american-war
d: =the Mexican–American War | This was the war in the Philippines that followed. | =American entry into World War I
c: Spain did not attack American bases. | Spain had no such ally in the war. | Puerto Rico already belonged to Spain.
e: Cuba became independent under American influence. | It kept them and took a larger part in world affairs. | Spain lost both, and Britain gained nothing.

# the-triangle-shirtwaist-fire
d: This was the Great Chicago Fire. | This was at Monongah, in 1907. | The strike came two years before the fire.
c: The workers were at their machines, and the doors were locked. | The fire was in a New York clothing factory. | The firefighters came, but their ladders were too short.
e: The owners were found not guilty. | The changes came in New York. A national law came in 1938. | The union went on organizing after the fire and grew.
"""))

NOTES.update(parse("""
# the-cuban-missile-crisis
d: This was in 1961, the year before. | The blockade of Berlin was in 1948 and 1949. | This was the U-2 affair of 1960.
c: American combat troops went to Vietnam in 1965. | Kennedy handled the crisis himself. He was killed a year later. | The United States had long had a base there. The missiles were the cause.
e: The United States promised not to invade. | The missiles were taken home. | They set up a direct line between their leaders.

# the-gulf-of-tonkin-resolution
d: This was the War Powers Resolution of 1973. | Congress never declared war there. | This was signed in Paris in 1973.
c: Tet came in 1968. | Saigon fell in 1975. | Fighting in Cambodia came later.
e: The resolution was used in place of a declaration. | More than 180,000 were sent by the end of 1965. | Congress limited the money only in the 1970s.

# the-interstate-highway-act
d: The law paid for roads. Passenger trains lost riders. | =the GI Bill | The New Deal did build roads, but twenty years before.
c: Railroads lost business because of the highways. | The oil crisis came in 1973. | Americans were buying more cars than ever.
e: Many white families moved out to the suburbs. | Railroads lost passengers. | They came to depend on cars more.

# the-korean-war
d: =the Tet Offensive | =the Persian Gulf War | The Chinese civil war ended in 1949, before this war.
c: China sent troops into Korea, not Taiwan. | France lost in Indochina in 1954. | The North attacked first.
e: The country is still divided. | The South was saved, and American troops stayed there. | Atomic weapons were considered but never used in this war.

# the-launch-of-sputnik
d: This was in 1949. | This was Yuri Gagarin, in 1961. | This was in 1969, and the astronauts were American.
c: The missiles in Turkey came later. | That treaty was signed in 1967. | The missile crisis was five years later.
e: Spending went up. | The two powers competed. | It built more of them.

# the-marshall-plan
d: =the Truman Doctrine | This was NATO, in 1949. | =the Lend-Lease Act
c: The Berlin airlift was a separate step, in 1948 and 1949. | Europe was short of food. It had none to sell. | That war began in 1950.
e: Much of the aid was spent on American goods, and Western Europe stayed in the American camp. | The Soviet Union kept them from taking part. | Europe recovered and bought more American goods.

# the-opec-oil-embargo
d: This was an American ban of 1980. | This was in 1979. | This was the second oil crisis, in 1979.
c: American troops left early in 1973, but this did not anger the oil producers. | Relations with China were not the cause. | The revolution in Iran came in 1979.
e: Prices went up, and drivers waited in lines. | Small cars sold better. | It kept its support, and prices stayed high.

# the-tet-offensive
d: This was Operation Rolling Thunder, from 1965. | This was in 1975. | This was in 1970.
c: This began after Tet. | The agreement was signed in 1973. | China sent aid but did not enter the war.
e: It lasted until 1975. | American forces beat back the attacks and stayed for years. | Confidence fell.

# the-truman-doctrine
d: =the Marshall Plan | This was the Eisenhower Doctrine of 1957. | This was NATO, in 1949.
c: The blockade came a year later. | That was in 1950. | That was in 1949.
e: American forces stayed. | The United States acted on its own. | Both stayed out of it, with American help.

# the-watergate-scandal
d: =the Iran–Contra affair | This was Teapot Dome. | This was the hostage crisis of 1979 to 1981.
c: Nixon went to China in 1972. The scandal grew out of a burglary, not out of the trip. | The end of money for the war came afterward. | The burglars worked for the president's own campaign.
e: He resigned before the House could vote to impeach him. | He left office in August 1974. | Congress tried to limit them.

# brown-v-board-of-education
d: =Plessy v. Ferguson | This was Miranda v. Arizona, in 1966. | =the Civil Rights Act of 1964
c: No such law was passed until 1957. | The Court ruled first. He sent troops to Little Rock three years later. | The marches in Alabama came in 1965.
e: Most southern schools stayed segregated for ten years or more. | This came with the act of 1964. | There was no such amendment.

# roe-v-wade
d: This was Griswold v. Connecticut, in 1965. | This was the Bakke case, in 1978. | This was the Equal Rights Amendment, which was not ratified.
c: The amendment was never ratified. | There was no such law. The rules had been set by the states. | The country has no national referendums.
e: The issue divided the parties more and more. | It fell three states short. | States could still set some rules, more of them later in pregnancy.

# the-civil-rights-act-of-1964
d: =the Voting Rights Act of 1965 | This was the Fair Housing Act of 1968. | This was the Twenty-fourth Amendment.
c: The Court had ruled on schools. It gave no such order to Congress. | King was killed in 1968. | Southern leaders fought the act.
e: This came with the act of 1965. | Housing was covered in 1968. | Busing came later, by order of the courts, in some districts.

# the-creation-of-medicare
d: =the Social Security Act | Only older people were covered, and poor people by Medicaid. | =the Affordable Care Act
c: The slump of the 1970s came later. | The doctors' association fought against the plan. | Democrats had the majority and wanted to do more.
e: Private insurance went on. | Costs kept rising. | Most people under 65 were not covered.

# the-creation-of-the-environmental-protection-agency
d: The National Park Service dates from 1916. | This was the Occupational Safety and Health Administration, also of these years. | This was a law of 1973.
c: The embargo came in 1973. | The accident was in 1979. | The Court gave no such order.
e: Federal rules grew. | Nuclear plants went on running. | New limits were set on smoke, sewage and lead.

# the-immigration-and-nationality-act-of-1965
d: =the Immigration Act of 1924 | This was the law of 1986. | The act opened the door to Asia.
c: This led to the bracero program of 1942. | This was the mood of the 1920s. | The Cold War ended about 1990.
e: The change went the other way. | Immigration increased after the act. | The first limits on it came with this law, but the numbers grew.

# the-little-rock-crisis
d: This was in Mississippi, in 1962. | This was in Birmingham, in 1963. | =the Montgomery Bus Boycott
c: The Court had ruled against segregation in 1954. | The act came seven years later. | The governor's soldiers, not a boycott, set off the crisis.
e: The Court held firm. | He stayed in office. | The governor closed the city's high schools for a year.

# the-march-on-washington
d: This was in 1967. | This was in 1965. | This was the Bonus Army of 1932.
c: King spoke at the march. He was killed in 1968. | That act came two years later. | Those riots came in 1965 and 1967.
e: That act came in 1965. | He supported the bill until his death, and Johnson carried it through. | It took an act of Congress, the next year.

# the-montgomery-bus-boycott
d: The sit-ins began in Greensboro in 1960. | These were the Freedom Rides of 1961. | This was in 1965.
c: The Court ruled against segregated buses in 1956. | There was no such law. | The Freedom Riders came in 1961.
e: The arrests failed, and the buses were desegregated. | The next great civil rights law came in 1964. | The company stayed in business.

# the-voting-rights-act-of-1965
d: =the Civil Rights Act of 1964 | This was the Twenty-sixth Amendment. | This was the Twenty-third Amendment.
c: King was killed in 1968. | Southern states did not give up such taxes by themselves. | There was no such ruling before the act.
e: The act suspended the tests, and the courts struck down poll taxes. | Turnout rose sharply. | They kept their seats.
"""))

NOTES.update(parse("""
# columbuss-first-voyage
d: This was Vasco da Gama's voyage of 1497 to 1499. | Cortés landed in Mexico in 1519. | This was John Cabot, in 1497.
c: Spain did not yet know of these empires. | Columbus sailed for Spain and hoped to reach Asia. | The goal was trade with Asia, not farmland.
e: The way west led to the Americas, not to Asia. | Portugal went on around Africa and reached India. | England's first lasting colony came in 1607.

# juan-de-o-ates-colonization-of-new-mexico
d: Spain's missions in California began in 1769. | This was Hernando de Soto, around 1540. | This was La Salle, in 1682.
c: The Pueblo did not ask for Spanish rule. | This was the reason for St. Augustine. | There was no such treaty.
e: Resentment grew and led to the revolt of 1680. | Explorers had hoped for cities of gold. New Mexico had none. | The Pueblo stayed in their towns.

# the-columbian-exchange
d: Spain found no such route. The exchange was between Europe, Africa and the Americas. | It was no treaty. It was the movement of plants, animals and diseases between two halves of the world. | The silver fleets were only one part of the traffic.
c: There was no such agreement. Spain conquered the Aztecs. | Portugal's sugar was grown in Brazil and on Atlantic islands. | No such passage was found.
e: Native populations fell steeply from disease. | It was the other way round. Europe's population grew. | They had no protection, which is why the epidemics were so deadly.

# the-encomienda-system
d: It gave colonists rights over Native labor. It gave Native people no title. | The work was forced, not freely chosen. | The system was about Native people, not captives from Africa.
c: Some priests attacked the system. They did not ask for it. | It was a way to get labor and tribute, not a defense plan. | The crown did not plan this. Colonists used the people who were there.
e: Native people did not gain ownership. | Forced labor went on for a long time under other names. | They were coerced, and the system rested on it.

# the-founding-of-st-augustine
d: This was Fort Caroline, which the Spanish destroyed. | This was in New Mexico, founded in 1598. | Roanoke came twenty years later.
c: Spain found no gold there. | Furs were the business of the French and the Dutch. | The rivals in Florida in 1565 were French.
e: The French were driven out, and Spain stayed. | Florida never became a rich farming colony and had trouble feeding itself. | Spain had a few missions, small forts and settlements there, and most were given up.

# the-new-laws-of-1542
d: The crown kept trade in its own hands. | The laws tried to stop encomiendas from being inherited. | The laws were about labor, not about moving people to missions.
c: Colonists wanted more labor. The laws were made against their wishes. | The Pueblo rose in 1680. | The laws were about Native people.
e: The colonists protested, and in Peru they rose in revolt. | It was a system for the colonies. | The import of Africans went on and grew.

# the-spanish-caste-system
d: Ancestry, not land, was the basis. | Such marriages took place, and the system ranked the children. | It ranked people by ancestry, not churches.
c: Contact and children of mixed families are what the system tried to put in order. | Marriages and children between Spaniards and Native and African people were common. | The system grew up inside the Spanish Empire.
e: The system made such differences matter. | They became a large part of the population. | Ancestry mattered a great deal.

# the-spanish-conquest-of-the-aztec-empire
d: This was in Peru, in the 1530s. | The city was taken after a siege. | The conquest was in central Mexico, far to the south.
c: The crown gave no such order. | The Aztecs did not attack Cuba. The Spanish sailed from there. | Gold and glory drove Cortés, not a port on the Pacific.
e: Spanish officials took their place. | Mexico became the center of Spain's empire. | The treaty gave Mexico to Spain.

# the-spanish-mission-system
d: Trading posts were the French way. Missions were for conversion. | Missions were run by priests. They did not tax ships. | They were meant to convert Native people, not to train colonists.
c: Spain sent priests in order to convert Native people. It was not waiting for an invitation. | There was no such order. Soldiers often went with the missions. | English colonies did not exist when the missions began.
e: Many people mixed the old and the new, or resisted. | Missions changed work, dress and worship. | They had to live and work under the priests' rule. They got no such seats.

# the-spread-of-maize-cultivation
d: Maize is an American plant. | It spread north, out of Mexico. | Horses came with the Spanish, long after maize.
c: Maize had spread many centuries before missionaries came. | Horses came with the Spanish. Native farmers used no plows. | This was long before any royal decree.
e: Farming let them settle in villages. | Harvests let the population grow. | They built irrigation works and larger towns.

# the-treaty-of-tordesillas
d: The treaty was about newly reached lands, not about those islands. | France and England were not part of it. | It was a treaty about territory. It said nothing against slavery.
c: Other powers came later. In 1494 the rivals were Spain and Portugal. | The Aztec Empire was conquered in 1521. | The pope did not act against that trade.
e: It was the other way round. | They paid no attention to the line. | The great silver mines were in Spain's part.

# the-valladolid-debate
d: This was settled in 1494, at Tordesillas. | It was a debate about justice, not a church council on missions. | The subject was the treatment of Native people, not trade.
c: That rivalry had been settled by treaty. | The subject was the treatment of Native people, not elections. | English attacks came later and were not discussed.
e: Forced labor went on in Spanish America under other names. | No such ruling was made, and neither side was declared the winner. | Spain went on to new conquests.

# the-affordable-care-act
d: =the creation of Medicare | People kept private plans, now with new rules. | This was a law of 2003.
c: The budget was in deficit in 2010. | The law kept private insurers and set new rules for them. | The Court made no such ruling.
e: The number fell. | Most people still had private insurance. | Medicare went on.

# the-americans-with-disabilities-act
d: =the Civil Rights Act of 1964 | =the creation of Medicare | This was the Family and Medical Leave Act of 1993.
c: The Court gave no such order. Activists and Congress acted. | Many employers worried about the cost. | That war began in 2003.
e: Employers have to make reasonable changes. | Shops, hotels and buses were covered too. | Benefits went on under other laws.

# the-economic-recovery-tax-act
d: The act cut taxes. | This was the Sixteenth Amendment. | Military spending rose in these years.
c: Reagan's advisers rejected this view. | The budget was in deficit. | Conservatives wanted to limit these programs.
e: The first surpluses since the 1960s came only in Clinton's second term. | The top rate was cut from 70 to 50 percent. | Defense spending rose.

# the-election-of-1980
d: This was in 1976. | This was in 2000. | This was in 1968.
c: Reagan's cuts came after he had won. | The Cold War ended about ten years later. | There had been no string of surpluses. The next ones came in the late 1990s.
e: Republicans won the Senate. | Many of its working-class voters went over to Reagan. | The new president tried to cut it.

# the-fall-of-the-berlin-wall
d: The wall was built in 1961. | The airlift was in 1948 and 1949. | This came two years later, in 1991.
c: NATO did not invade. | Gorbachev loosened Soviet control. | The two states were joined in 1990, after the wall had opened.
e: Its control was gone by the end of 1989. | Germany was reunited within a year. | The pact was dissolved in 1991.

# the-financial-crisis-of-2008
d: This was in 2000 and 2001. | That crisis came twenty years earlier. | This was the crash of October 1987.
c: That embargo was in 1973. | The trouble began with risky home loans, not with tariffs. | Loose lending, not strict rules, was the trouble.
e: Unemployment rose to about 10 percent. | It rescued many banks and passed a stimulus. | They fell sharply across the country.

# the-inf-treaty
d: This was the test-ban treaty of 1963. | This was SALT, in 1972. | Germany was reunited by other talks, in 1990.
c: The Soviet Union broke up in 1991. | The missile crisis was in 1962. | Reagan refused to give up the program.
e: Both kept thousands of other weapons. | Both sides took missiles away. | Soviet troops did no such thing.

# the-invasion-of-iraq
d: =the Persian Gulf War | This was in Afghanistan, in 2001. | This was in 1999.
c: Iraq had invaded Kuwait, in 1990. | No proof of this was found. | The head of the United Nations called the invasion illegal.
e: No such stocks were found. | Troops stayed for years as the violence grew. | By 2007 most people who were polled called the war a mistake.

# the-iran-contra-affair
d: This was the crisis of 1979 to 1981. | =the Watergate scandal | This was the Bay of Pigs, in 1961.
c: Congress had forbidden this aid. | Iran was at war with Iraq. | There was no such treaty. The two were enemies.
e: The House did not impeach him. | Congress had not been told. | Its standing fell.

# the-north-american-free-trade-agreement
d: Each country kept its own money. | This is the World Trade Organization, set up in 1995. | The pact removed tariffs.
c: The pact met strong opposition. Critics said that it would cost jobs. | Canada was a partner in it. | Those who wanted this were against the pact.
e: Most tariffs were taken away. | Trade among the partners increased. | Unions blamed it for lost jobs.

# the-persian-gulf-war
d: =the invasion of Iraq | This began in 2001. | That war ended in 1988, without American troops.
c: This was argued about in 2002 and 2003. | These came in 2001. | This was in 1979.
e: He stayed in power until 2003. | American troops stopped short of Baghdad in 1991 and pulled back. | Kuwait was set free.

# the-september-11-attacks
d: This was done by an American in 1995. | These were in 1998. | This was an earlier attack, in 1993.
c: That invasion came in 2003. | The act was passed after the attacks. | Oil prices were not the reason.
e: It sent more forces and spent more. | They were enlarged. | It invaded Afghanistan, not Iran.

# the-usa-patriot-act
d: This was a law of 2002. | Congress voted for this in 2002. | The act widened it.
c: Those findings led to a law of 1978 that set rules for such spying. | That invasion came in 2003. | There was no such ruling.
e: The act enlarged them. | Opponents said that it allowed searches without the owner's knowledge. | Most of it stayed in force for years.

# the-welfare-reform-law-of-1996
d: =the Social Security Act | The law did the reverse and set limits. | This was a law of 1997.
c: A welfare official in Clinton's own administration resigned in protest against the law. | The economy was growing, and unemployment was falling. | There was no such ruling.
e: The number of families on welfare fell by more than half. | States were given more control. | The law put them in.
"""))
