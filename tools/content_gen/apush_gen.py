"""Question families for AP United States History: one or two topics per period.

Each period has a table of developments (what it was, what led to it, what
followed from it) from which four kinds of question are generated:
identification, causation in both directions, and chronology. Periods 2-8
are split into two topics (SPLITS), each drawing on its own developments. A
short original secondary-source passage per topic adds stimulus-based questions.
Everything here is original text; no exam or textbook material is quoted.
"""
from __future__ import annotations

from .ap_core import Item, passage, text
from .notes_apush import NOTES, slug
from .wrong_apush import WRONG

# (name as it reads mid-sentence, year or None, description, a main cause, a direct effect, group)
# Entries in the same group are never offered as wrong answers for one another.
PERIODS = {
    1: [("the Columbian Exchange", None, "The transfer of plants, animals, people and diseases between the Eastern and Western Hemispheres after 1492.",
         "Sustained contact between Europe and the Americas beginning with Spanish voyages",
         "Epidemics devastated Native populations while American crops such as the potato spurred population growth in Europe", "exchange"),
        ("the encomienda system", None, "A Spanish colonial arrangement granting colonists the labor and tribute of Native people in a given area.",
         "Spain's desire to extract wealth from its American colonies using Native labor",
         "Native workers were coerced into farming and mining, and Spain later turned increasingly to enslaved Africans", "labor"),
        ("Columbus's first voyage", 1492, "A Spanish-sponsored expedition that reached the Caribbean while seeking a westward sea route to Asia.",
         "European competition for direct access to Asian trade, aided by new maritime technology",
         "Spain began colonizing the Caribbean and other European powers started exploring the Americas", "voyages"),
        ("the Treaty of Tordesillas", 1494, "An agreement dividing newly encountered lands outside Europe between Spain and Portugal.",
         "Rival Spanish and Portuguese claims to lands reached by their explorers",
         "Portugal gained a claim to Brazil while Spain claimed most of the rest of the Americas", "voyages"),
        ("the Spanish conquest of the Aztec Empire", 1521, "The overthrow of the Mexica capital of Tenochtitlan by a small Spanish force and its Native allies.",
         "Spanish pursuit of gold and glory, aided by Native allies and epidemic disease",
         "Spain established the colony of New Spain and gained access to vast silver wealth", "conquest"),
        ("the New Laws of 1542", 1542, "Royal decrees intended to limit the enslavement and abuse of Native people in Spain's colonies.",
         "Criticism of colonists' treatment of Native people by clergy such as Bartolomé de las Casas",
         "Colonists resisted the reforms, and the crown soon withdrew the ban on inheriting encomiendas", "labor"),
        ("the Valladolid debate", 1550, "A formal dispute in Spain over whether Native Americans could rightly be conquered and enslaved.",
         "Conflicting Spanish views about the humanity and rights of Native peoples",
         "Arguments for and against the subjugation of Native people were set out, without ending colonial exploitation", "labor"),
        ("the founding of St. Augustine", 1565, "The establishment by Spain of the oldest continuously occupied European settlement in the contiguous United States.",
         "Spain's wish to protect its treasure fleets and block French claims in Florida",
         "Spain secured a lasting military and mission presence on the Atlantic coast of Florida", "outposts"),
        ("the Spanish mission system", None, "A network of religious outposts through which Spain sought to convert Native people to Catholicism.",
         "Spain's aim of spreading Christianity while tightening control over its frontier",
         "Native communities were pressed to adopt Spanish religion and labor, and many blended or resisted the new practices", "outposts"),
        ("Juan de Oñate's colonization of New Mexico", 1598, "A Spanish expedition that founded settlements among the Pueblo peoples of the upper Rio Grande.",
         "Spanish hopes of finding wealth and converts north of New Spain",
         "Spanish rule and forced labor in the Southwest bred lasting Pueblo resentment", "outposts"),
        ("the spread of maize cultivation", None, "The northward diffusion of a staple crop from present-day Mexico into the American Southwest and beyond.",
         "Trade and contact among Native societies of Mesoamerica and North America",
         "Societies such as the Pueblo developed settled farming, irrigation and larger, more complex communities", "native"),
        ("the Spanish caste system", None, "A colonial hierarchy that ranked people by their mix of European, Native and African ancestry.",
         "Intermarriage and unions among Spaniards, Native people and Africans in the colonies",
         "Tribute and social standing came to depend partly on racial categories that could be fluid in practice", "exchange")],
    2: [("the founding of Jamestown", 1607, "The establishment of the first permanent English settlement in North America, in Virginia.",
         "A joint-stock company's search for profit in the Chesapeake",
         "After early starvation, the colony found a source of income in tobacco grown for export", "chesapeake"),
        ("the headright system", 1618, "A Virginia policy granting 50 acres of land to anyone who paid for a settler's passage to the colony.",
         "The Virginia Company's need to attract labor for tobacco cultivation",
         "Planters amassed large estates by importing indentured servants", "chesapeake"),
        ("the first meeting of the House of Burgesses", 1619, "The gathering of the first elected representative assembly in England's American colonies.",
         "The Virginia Company's effort to attract settlers by offering a voice in local government",
         "Virginia colonists gained a tradition of self-government through elected representatives", "chesapeake"),
        ("the Mayflower Compact", 1620, "An agreement among Plymouth's settlers to form a government and obey its laws.",
         "Separatists landing outside the bounds of their charter needed a basis for order",
         "The Plymouth colonists set an early precedent for government by consent of the governed", "new_england"),
        ("the founding of Massachusetts Bay", 1630, "The creation by Puritans of a colony intended as a model religious community.",
         "Puritans' desire to build a reformed society free of the Church of England's practices",
         "Tightly knit towns of families grew up around churches, with a mixed economy of farming and trade", "new_england"),
        ("the Pequot War", 1637, "A conflict in which Puritan colonists and their Native allies destroyed a powerful nation of what is now eastern Connecticut.",
         "Competition over land and trade as English settlement spread into Connecticut",
         "English control of southern New England expanded after the near-destruction of one Native nation", "conflict"),
        ("the Maryland Toleration Act", 1649, "A colonial law granting freedom of worship to all Christians who believed in the Trinity.",
         "The Catholic proprietor's wish to secure toleration in a colony with many Protestants",
         "Catholics and Protestants in the colony received limited legal protection for their worship", "chesapeake"),
        ("the Navigation Acts", 1651, "English laws requiring colonial trade to travel on English ships and pass through English ports.",
         "England's mercantilist aim of making colonial commerce enrich the mother country",
         "Colonial trade was tied more closely to England, and smuggling became widespread", "empire"),
        ("King Philip's War", 1675, "A devastating conflict in New England between colonists and a coalition led by the Wampanoag leader Metacom.",
         "Colonial expansion onto Native lands and pressure on Native sovereignty in New England",
         "Native power in southern New England was broken, opening more land to English settlement", "conflict"),
        ("Bacon's Rebellion", 1676, "An uprising of Virginia frontiersmen and former servants against the colony's governor.",
         "Landless settlers' anger at the governor's refusal to back attacks on Native people on the frontier",
         "Planters grew wary of discontented servants and relied more heavily on enslaved Africans", "conflict"),
        ("the Pueblo Revolt", 1680, "An uprising that drove Spanish colonists out of New Mexico for more than a decade.",
         "Spanish suppression of Native religion and demands for forced labor",
         "When the Spanish returned, they made greater accommodation for Native religious practices", "conflict"),
        ("the founding of Pennsylvania", 1681, "The creation by William Penn of a colony offering religious toleration and fair dealings with Native people.",
         "Quakers' search for a refuge from persecution in England",
         "A diverse population of immigrants was drawn to a prosperous colony known for religious freedom", "middle"),
        ("the Salem witch trials", 1692, "A wave of accusations and executions for witchcraft in a Massachusetts community.",
         "Religious anxiety, local rivalries and social strain in Puritan New England",
         "The episode discredited the use of spectral evidence and weakened clerical authority", "new_england"),
        ("the founding of Georgia", 1732, "The creation of the last of the thirteen colonies as a buffer against Spanish Florida and an intended refuge for debtors.",
         "British concern about Spanish Florida and reformers' plans to resettle the poor",
         "A southern frontier colony was established that at first banned slavery and later permitted it", "middle"),
        ("the First Great Awakening", 1739, "A wave of emotional religious revivals that swept the colonies, led by preachers such as George Whitefield.",
         "A sense that established churches had grown formal and spiritually cold",
         "Colonists challenged traditional religious authority, and new denominations and colleges were founded", "culture"),
        ("the Stono Rebellion", 1739, "An uprising of enslaved people in South Carolina who tried to march to freedom in Spanish Florida.",
         "The heavy labor forced on enslaved people in rice country and Spain's offer of freedom to runaways",
         "South Carolina passed a stricter slave code limiting movement, assembly and literacy", "slavery"),
        ("the trial of John Peter Zenger", 1735, "A court case in which a New York printer was acquitted of libel for criticizing the royal governor.",
         "A newspaper's published attacks on a colonial governor's conduct",
         "The verdict encouraged the idea that the press should be free to criticize officials", "culture")],
    3: [("the French and Indian War", 1754, "A conflict between Britain and France, with their Native allies, for control of the Ohio Valley and North America.",
         "Rival British and French claims to the Ohio River Valley",
         "Britain gained vast territory but took on heavy debts that it sought to pay by taxing the colonies", "imperial"),
        ("the Proclamation of 1763", 1763, "A British order barring colonial settlement west of the Appalachian Mountains.",
         "Britain's wish to avoid costly wars with Native peoples, made urgent by Pontiac's Rebellion",
         "Colonists who wanted western land resented the limit and often ignored it", "imperial"),
        ("the Stamp Act", 1765, "A British tax on newspapers, legal documents and other printed materials in the colonies.",
         "Britain's need for revenue to pay for troops kept in America after a costly war",
         "Colonists organized boycotts and a congress protesting taxation without representation, and the tax was repealed", "imperial"),
        ("the Boston Massacre", 1770, "A clash in which British soldiers fired into a crowd, killing five colonists.",
         "Resentment of British troops stationed in a colonial port to enforce customs laws",
         "Patriot leaders used the deaths to stir opposition to British rule", "imperial"),
        ("the Boston Tea Party", 1773, "A protest in which colonists dumped a shipment of British East India Company cargo into a harbor.",
         "Colonial objection to a law that kept a tax on tea while favoring one British company",
         "Parliament passed the Coercive Acts, closing Boston's port and tightening control of Massachusetts", "imperial"),
        ("the publication of Common Sense", 1776, "The appearance of a widely read pamphlet by Thomas Paine arguing in plain language for a break with Britain.",
         "Growing frustration with the king after fighting had already begun",
         "Public support for independence and republican government grew rapidly", "independence"),
        ("the Declaration of Independence", 1776, "A document announcing the colonies' separation from Britain and asserting natural rights.",
         "The failure of reconciliation and the spread of Enlightenment ideas about government",
         "The colonies committed to independence, and its language of equality inspired later reform movements", "independence"),
        ("the Battle of Saratoga", 1777, "An American victory in New York that forced the surrender of a British army.",
         "A British plan to cut New England off from the other states",
         "France agreed to an alliance with the United States", "independence"),
        ("the Treaty of Paris of 1783", 1783, "The agreement that ended the Revolutionary War and recognized American independence.",
         "The American and French victory at Yorktown",
         "Britain recognized the United States and ceded land as far west as the Mississippi River", "independence"),
        ("the Articles of Confederation", 1781, "The first national framework of government, which created a weak central authority with no power to tax.",
         "Fear of centralized power after the experience of British rule",
         "Congress struggled to pay debts, regulate trade and respond to unrest", "founding"),
        ("Shays' Rebellion", 1786, "An uprising of indebted Massachusetts farmers who closed courts to stop foreclosures.",
         "Heavy state taxes and debts that fell hard on farmers after the Revolution",
         "Many leaders became convinced that a stronger national government was needed", "founding"),
        ("the Northwest Ordinance", 1787, "A law setting out how territory north of the Ohio River would be governed and admitted as states.",
         "The need to organize western lands ceded to the national government",
         "A process for admitting new states on equal terms was established, and slavery was barred from that territory", "founding"),
        ("the Constitutional Convention", 1787, "A meeting in Philadelphia that drafted a new framework of national government.",
         "Widespread belief that the existing national government was too weak to function",
         "A federal system with separated powers was proposed, built on compromises over representation and slavery", "founding"),
        ("the Bill of Rights", 1791, "The first ten amendments to the Constitution, protecting individual liberties and limiting federal power.",
         "Anti-Federalists' demands for explicit protections as a condition of supporting the Constitution",
         "Freedoms such as speech, religion and trial by jury gained written constitutional protection", "founding"),
        ("the Whiskey Rebellion", 1794, "An uprising of western Pennsylvania farmers against a federal excise tax.",
         "A federal tax on distilled spirits adopted as part of Hamilton's financial program",
         "The federal government showed that it could enforce its laws by sending a militia force", "1790s"),
        ("Jay's Treaty", 1795, "An agreement with Britain that settled some disputes left over from the Revolution but did not end the seizure of American sailors.",
         "Washington's wish to avoid war with Britain while it fought France",
         "Britain agreed to leave its western forts, and the treaty's unpopularity sharpened party divisions", "1790s"),
        ("Washington's Farewell Address", 1796, "A message from the departing first president warning against political factions and permanent foreign alliances.",
         "Rising partisan conflict and pressure to take sides in European wars",
         "Its advice shaped a long American tradition of avoiding entangling alliances", "1790s"),
        ("the Alien and Sedition Acts", 1798, "Federal laws that made it harder for immigrants to become citizens and criminalized criticism of the government.",
         "Federalists' fear of foreign influence and domestic opposition during a crisis with France",
         "Jefferson and Madison responded with resolutions claiming states could judge federal laws unconstitutional", "1790s")],
    4: [("the election of 1800", 1800, "A contest in which power passed peacefully from the Federalists to the Democratic-Republicans.",
         "Opposition to Federalist policies such as the Alien and Sedition Acts",
         "The young republic showed that a governing party could be replaced without violence", "politics"),
        ("Marbury v. Madison", 1803, "A Supreme Court decision that established the power of judicial review.",
         "A dispute over undelivered judicial appointments made by the outgoing Adams administration",
         "Federal courts gained the authority to strike down laws that conflict with the Constitution", "court"),
        ("the Louisiana Purchase", 1803, "The acquisition from France of a vast territory west of the Mississippi River.",
         "Jefferson's wish to secure New Orleans and the Mississippi for western farmers",
         "The nation roughly doubled in size, raising new questions about expansion and slavery", "expansion"),
        ("the Embargo Act", 1807, "A law halting American exports in an attempt to pressure Britain and France.",
         "British and French interference with American shipping during the Napoleonic Wars",
         "American merchants and ports suffered badly, and domestic manufacturing received a boost", "foreign"),
        ("the War of 1812", 1812, "A conflict with Britain over maritime rights and frontier tensions.",
         "British impressment of sailors and support for Native resistance in the Northwest",
         "National pride surged, the Federalist Party collapsed and Native resistance east of the Mississippi was weakened", "foreign"),
        ("the Hartford Convention", 1814, "A meeting of New England Federalists who discussed their grievances over the war with Britain.",
         "New England's opposition to a war that damaged its trade",
         "Federalists appeared disloyal when the war ended, and their party collapsed", "foreign"),
        ("McCulloch v. Maryland", 1819, "A Supreme Court ruling that a state could not tax the national bank.",
         "A state's attempt to tax a branch of the Bank of the United States",
         "Implied federal powers were upheld and federal law was confirmed as supreme over state law", "court"),
        ("the Missouri Compromise", 1820, "An agreement admitting one slave state and one free state and drawing a line across the Louisiana territory.",
         "A dispute over whether a new western state would permit slavery",
         "Sectional balance in the Senate was preserved for a time, and slavery was barred north of 36°30′ in the territory", "sectional"),
        ("the Monroe Doctrine", 1823, "A presidential statement warning European powers against new colonization in the Western Hemisphere.",
         "Concern that European monarchies might try to regain newly independent Latin American nations",
         "The United States asserted a special role in the affairs of the Americas", "foreign"),
        ("the completion of the Erie Canal", 1825, "The opening of an artificial waterway linking the Great Lakes to the Hudson River.",
         "New York's desire for cheap transportation between the interior and the Atlantic",
         "Shipping costs fell sharply, New York City boomed and the Northeast and Midwest were bound together economically", "market"),
        ("the Indian Removal Act", 1830, "A law authorizing the relocation of Native nations, chiefly those of the Southeast, to lands west of the Mississippi.",
         "White settlers' demand for the Native nations' rich farmland, backed by President Jackson",
         "Tens of thousands of Cherokee and others were forced west, many dying on the journey", "removal"),
        ("Nat Turner's Rebellion", 1831, "An uprising of enslaved people in Virginia that killed about sixty white residents.",
         "The brutality of slavery and one enslaved preacher's religious conviction",
         "Southern states tightened slave codes and restricted the movement and education of Black people", "slavery"),
        ("the founding of The Liberator", 1831, "The launch of an abolitionist newspaper by William Lloyd Garrison demanding the immediate end of slavery.",
         "The growth of a moral reform movement that judged slavery a sin",
         "A more radical abolitionist movement took shape in the North", "slavery"),
        ("the Nullification Crisis", 1832, "A confrontation in which South Carolina declared a federal tariff void within its borders.",
         "Southern anger at protective tariffs that raised the price of manufactured goods",
         "Jackson threatened force, a compromise tariff eased the standoff and the question of states' rights remained open", "jackson"),
        ("the Bank War", 1832, "A political struggle in which Andrew Jackson vetoed the recharter of the Second Bank of the United States.",
         "Jackson's belief that the national bank favored wealthy elites",
         "The national bank was destroyed, and opposition to Jackson coalesced into the Whig Party", "jackson"),
        ("the Trail of Tears", 1838, "The forced march of the Cherokee from the Southeast to territory west of the Mississippi.",
         "Enforcement of removal policy despite a Supreme Court ruling in favor of the Cherokee",
         "Thousands of Cherokee died, and their eastern homeland was opened to white settlement", "removal"),
        ("the Second Great Awakening", None, "A wave of Protestant revivals in the early 1800s stressing individual salvation and moral improvement.",
         "A democratic culture that favored emotional preaching and personal choice in religion",
         "Reform movements such as temperance and abolition gained energy and new members", "reform"),
        ("the Seneca Falls Convention", 1848, "A meeting in New York that issued a declaration calling for women's rights, including the vote.",
         "Women reformers' frustration at being excluded from full participation in public life",
         "An organized women's rights movement took shape", "reform"),
        ("the rise of the Lowell mills", None, "The growth of New England textile factories that employed young women from farm families.",
         "New machinery and investment that moved cloth production out of the home",
         "Wage labor spread, and some of the first labor protests by factory workers took place", "market")],
    5: [("the annexation of Texas", 1845, "The admission to the Union of a republic that had broken away from Mexico.",
         "Belief in Manifest Destiny and southern interest in adding slave territory",
         "Relations with Mexico worsened, helping to bring on war", "expansion"),
        ("the Mexican–American War", 1846, "A conflict that began after a border dispute along the Rio Grande.",
         "American expansionism and a disputed boundary following the annexation of Texas",
         "The United States acquired California and the Southwest, reigniting the debate over slavery in the territories", "expansion"),
        ("the Wilmot Proviso", 1846, "A proposal to ban slavery from any land taken from Mexico; it never became law.",
         "Northern fears that war with Mexico would spread slavery westward",
         "Congress divided along sectional rather than party lines", "sectional"),
        ("the Compromise of 1850", 1850, "A package of laws admitting California as a free state and strengthening the return of fugitives from slavery.",
         "A crisis over the status of slavery in lands won from Mexico",
         "The stricter Fugitive Slave Act angered many northerners and increased resistance to slavery", "sectional"),
        ("the publication of Uncle Tom's Cabin", 1852, "The appearance of a best-selling novel by Harriet Beecher Stowe portraying the cruelty of slavery.",
         "Outrage among northern reformers over the Fugitive Slave Act",
         "Antislavery feeling in the North deepened, and southerners denounced the book", "sectional"),
        ("the Kansas–Nebraska Act", 1854, "A law letting settlers in two territories decide the slavery question by popular sovereignty.",
         "A desire to organize western territory for a transcontinental railroad",
         "The Missouri Compromise line was repealed, violence broke out in Kansas and the Republican Party formed", "road_to_war"),
        ("the Dred Scott decision", 1857, "A Supreme Court ruling that Black Americans were not citizens and that Congress could not bar slavery from the territories.",
         "An enslaved man's lawsuit claiming freedom after living in free territory",
         "Northern opinion was inflamed and compromise over slavery in the territories became harder", "road_to_war"),
        ("John Brown's raid on Harpers Ferry", 1859, "An abolitionist's attempt to seize a federal arsenal in Virginia and start a slave uprising.",
         "A militant abolitionist's conviction that slavery would end only through violence",
         "Southern fears of northern intentions deepened, and the raid's leader became a martyr to many northerners", "road_to_war"),
        ("the election of 1860", 1860, "A four-way presidential contest won by Abraham Lincoln without any southern electoral votes.",
         "Sectional conflict over the expansion of slavery, which split the Democratic Party",
         "Seven states of the Deep South seceded before the new president took office", "road_to_war"),
        ("the attack on Fort Sumter", 1861, "The Confederate bombardment of a federal fort in Charleston harbor.",
         "The new president's decision to hold and resupply a federal post in a seceded state",
         "The Civil War began, and four more states of the Upper South seceded", "wartime"),
        ("the Homestead Act", 1862, "A wartime law offering 160 acres of western public land to settlers who farmed it for five years.",
         "The absence of southern opposition in Congress to free land in the West",
         "Settlement of the western territory accelerated", "wartime"),
        ("the Emancipation Proclamation", 1863, "A presidential order declaring enslaved people in areas under rebellion to be free.",
         "The Union's need to weaken the Confederacy and give the war a moral purpose",
         "The war became a fight against slavery, Black men enlisted in the Union army and European recognition of the Confederacy became unlikely", "wartime"),
        ("the Battle of Gettysburg", 1863, "A three-day Union victory in Pennsylvania that ended Robert E. Lee's second invasion of the North.",
         "Robert E. Lee's decision to carry the war onto northern soil",
         "Lee's army never launched another strategic offensive, and the war turned in the Union's favor", "wartime"),
        ("the Thirteenth Amendment", 1865, "A constitutional change abolishing slavery throughout the United States, except as punishment for a crime.",
         "Union victory and the belief that wartime emancipation needed a permanent legal basis",
         "Slavery was ended everywhere in the nation, including the border states", "reconstruction"),
        ("the creation of the Freedmen's Bureau", 1865, "The founding of a federal agency to assist formerly enslaved people with food, schools and labor contracts.",
         "The need to aid millions of newly freed people and refugees at the war's end",
         "Schools for Black southerners were established, though the agency had little land to distribute", "reconstruction"),
        ("the Black Codes", 1865, "Laws passed by southern states to restrict the labor and movement of freed people.",
         "White southerners' determination to keep control of Black labor after emancipation",
         "Congress responded with stronger Reconstruction measures, including a civil rights law", "reconstruction"),
        ("the Fourteenth Amendment", 1868, "A constitutional change defining citizenship and guaranteeing equal protection of the laws.",
         "Congressional Republicans' aim of protecting the rights of freed people from state action",
         "A constitutional basis for later civil rights claims was created", "reconstruction"),
        ("the Fifteenth Amendment", 1870, "A constitutional change barring the denial of the vote on the basis of race.",
         "Republicans' aim of securing voting rights for Black men",
         "Black men voted and held office during Reconstruction, until southern states later found ways around the guarantee", "reconstruction"),
        ("the Compromise of 1877", 1877, "An informal bargain that settled a disputed presidential election.",
         "Contested electoral returns, chiefly from three southern states, in the election of 1876",
         "The last federal troops were withdrawn from the South, and Reconstruction came to an end", "reconstruction")],
    6: [("the completion of the transcontinental railroad", 1869, "The joining of rail lines from east and west at Promontory Summit, Utah.",
         "Federal land grants and loans to private companies, with much of the labor done by immigrants",
         "A national market grew, western settlement sped up and the lives of Plains peoples were disrupted", "west"),
        ("the Great Railroad Strike", 1877, "A wave of walkouts that began after wage cuts and spread along rail lines across the country.",
         "Repeated pay cuts during an economic depression",
         "Federal troops were used against strikers, revealing deep conflict between labor and capital", "labor"),
        ("the formation of the Standard Oil trust", 1882, "The combining of many oil companies under a single board of trustees led by John D. Rockefeller.",
         "The drive to end competition and win a monopoly of the refining industry",
         "One company dominated the oil industry, fueling public demands for antitrust action", "business"),
        ("the Chinese Exclusion Act", 1882, "The first federal law to bar immigration by a specific nationality.",
         "Nativist hostility and fears of job competition in the West",
         "Immigration of laborers from China was halted for decades", "immigration"),
        ("the Pendleton Act", 1883, "A law requiring some federal jobs to be filled by competitive examination.",
         "Public outrage after a disappointed office seeker assassinated President Garfield",
         "The spoils system was reduced as a professional civil service began to grow", "politics"),
        ("the founding of the American Federation of Labor", 1886, "The creation of a national alliance of craft unions led by Samuel Gompers.",
         "Skilled workers' desire for higher wages and shorter hours through collective bargaining",
         "A lasting labor organization focused on practical gains for skilled workers emerged", "labor"),
        ("the Interstate Commerce Act", 1887, "A law creating the first federal agency to oversee railroad rates.",
         "Public complaints, above all from farmers, about unfair pricing by rail companies",
         "A precedent was set for federal regulation of private industry", "regulation"),
        ("the Dawes Act", 1887, "A law dividing tribal lands into individual family plots.",
         "Reformers' belief that Native people should be assimilated as individual farmers",
         "Native nations lost much of their land, and tribal authority was undermined", "west"),
        ("the founding of Hull House", 1889, "The opening by Jane Addams and Ellen Gates Starr of a settlement house serving immigrants in Chicago.",
         "Middle-class reformers' concern about poverty in crowded industrial cities",
         "Immigrant neighborhoods gained classes and social services, and the settlement became a model for urban reform", "immigration"),
        ("the publication of The Gospel of Wealth", 1889, "The appearance of an essay by Andrew Carnegie arguing that the rich should use their fortunes for the public good.",
         "Concern about the gap between rich and poor in the new industrial economy",
         "Philanthropy by industrialists funded libraries, universities and other institutions", "business"),
        ("the Sherman Antitrust Act", 1890, "The first federal law to outlaw combinations in restraint of trade.",
         "Public alarm at the power of trusts such as Standard Oil",
         "Monopolies were made illegal in principle, though early enforcement was weak", "regulation"),
        ("the massacre at Wounded Knee", 1890, "The killing of between 250 and 300 Lakota by the U.S. Army in South Dakota.",
         "Army alarm at the spread of the Ghost Dance movement on reservations",
         "Large-scale armed Native resistance on the Plains came to an end", "west"),
        ("the Homestead Strike", 1892, "A violent labor dispute at a Carnegie steel plant in Pennsylvania.",
         "A company's determination to cut wages and break a skilled workers' union",
         "The steelworkers' union was crushed, weakening organized labor in the industry for decades", "labor"),
        ("the Omaha Platform", 1892, "A statement of Populist demands including free silver, a graduated income tax and public ownership of railroads.",
         "Farmers' distress over falling crop prices, debt and high shipping rates",
         "A third party carried several western states in 1892, and a number of its ideas were later adopted", "politics"),
        ("the Pullman Strike", 1894, "A nationwide railroad boycott that began in a company town near Chicago.",
         "Wage cuts without matching reductions in company-town rents",
         "A federal injunction and troops ended the strike, and its leader, Eugene Debs, was jailed", "labor"),
        ("Plessy v. Ferguson", 1896, "A Supreme Court ruling that upheld racial segregation under the doctrine of 'separate but equal'.",
         "A challenge to a Louisiana law requiring separate railroad cars",
         "Jim Crow segregation received constitutional approval for more than half a century", "south"),
        ("the election of 1896", 1896, "A presidential contest in which William McKinley defeated William Jennings Bryan.",
         "A bitter national debate over gold, silver and the causes of economic depression",
         "The Populist movement faded, and Republicans dominated national politics for a generation", "politics")],
    7: [("the Spanish–American War", 1898, "A brief conflict that began after the sinking of the USS Maine in Havana harbor.",
         "Sympathy for Cuban rebels, sensational journalism and expansionist ambitions",
         "The United States acquired Puerto Rico, Guam and the Philippines and emerged as an imperial power", "empire"),
        ("the Pure Food and Drug Act", 1906, "A law requiring accurate labeling and banning adulterated food and medicine.",
         "Muckraking exposés of unsanitary conditions, including Upton Sinclair's The Jungle",
         "The federal government took on responsibility for protecting consumers", "progressive"),
        ("the Triangle Shirtwaist fire", 1911, "A blaze in a New York garment factory that killed 146 workers, most of them young immigrant women.",
         "Locked exits and a lack of basic fire precautions in the workplace",
         "New York passed dozens of new workplace safety and labor laws", "progressive"),
        ("the Federal Reserve Act", 1913, "A law creating a central banking system for the United States.",
         "Financial panics that exposed the weakness of the nation's banking system",
         "A system of regional banks gained power to manage the money supply and credit", "progressive"),
        ("American entry into World War I", 1917, "The decision by Congress to declare war on Germany.",
         "Germany's unrestricted submarine warfare and the Zimmermann Telegram",
         "American troops and supplies helped tip the balance toward the Allies", "ww1"),
        ("the Senate's rejection of the Treaty of Versailles", 1919, "The failure of a peace settlement to win the two-thirds vote it needed for ratification.",
         "Senators' fears that the League of Nations could draw the country into war without Congress's consent",
         "The United States never joined the League of Nations", "ww1"),
        ("the Nineteenth Amendment", 1920, "A constitutional change barring the denial of the vote on account of sex.",
         "Decades of organizing by suffragists and women's contributions during World War I",
         "The electorate was greatly enlarged", "progressive"),
        ("the Immigration Act of 1924", 1924, "A law setting national-origins quotas that sharply limited arrivals from southern and eastern Europe and barred most Asians.",
         "Postwar nativism and fears of radicalism",
         "Immigration fell steeply, and national-origins quotas lasted until the 1960s", "twenties"),
        ("the Scopes Trial", 1925, "A court case in Tennessee over the teaching of evolution in public schools.",
         "A new state law that forbade teaching that humans descended from animals",
         "The dispute between religious fundamentalists and modernists was put on national display", "twenties"),
        ("the stock market crash", 1929, "A sudden collapse of share prices on Wall Street.",
         "Speculation with borrowed money and underlying weaknesses in the economy",
         "Confidence collapsed, helping to bring on the unemployment and hardship of the Great Depression", "depression"),
        ("the first hundred days of the New Deal", 1933, "A burst of legislation at the start of Franklin Roosevelt's presidency creating relief and recovery programs.",
         "Mass unemployment and the collapse of the banking system",
         "Federal agencies began providing jobs, relief and bank regulation", "depression"),
        ("the Social Security Act", 1935, "A law creating old-age pensions and unemployment insurance.",
         "Widespread poverty among the elderly and jobless during the Depression",
         "The federal government took on responsibility for the economic security of older Americans", "depression"),
        ("the Wagner Act", 1935, "A law guaranteeing workers the right to organize and bargain collectively.",
         "Labor unrest and New Dealers' wish to raise workers' purchasing power",
         "Union membership grew rapidly", "depression"),
        ("the court-packing plan", 1937, "A proposal by Franklin Roosevelt to add justices to the Supreme Court.",
         "Supreme Court rulings that struck down key New Deal programs",
         "The plan failed in Congress and cost the president political support", "depression"),
        ("the Lend-Lease Act", 1941, "A law allowing the United States to supply arms to nations fighting the Axis powers.",
         "Britain's inability to keep paying for American weapons",
         "The United States became the 'arsenal of democracy' and in effect gave up its neutrality", "ww2"),
        ("the attack on Pearl Harbor", 1941, "A surprise Japanese strike on a U.S. naval base in Hawaii.",
         "Rising tension over Japanese expansion in Asia and American economic sanctions",
         "The United States entered World War II", "ww2"),
        ("Executive Order 9066", 1942, "A presidential directive that led to the removal and confinement of Japanese Americans from the West Coast.",
         "Wartime fear and long-standing prejudice after the attack on Pearl Harbor",
         "More than 100,000 people, most of them citizens, were held in camps", "ww2"),
        ("the GI Bill", 1944, "A law providing education benefits and home loans to returning veterans.",
         "Fear of mass unemployment when millions of soldiers came home",
         "College enrollment and home ownership expanded, feeding postwar middle-class growth", "ww2"),
        ("the dropping of atomic bombs on Japan", 1945, "The use of a new weapon against the cities of Hiroshima and Nagasaki.",
         "The wish to end the war quickly without an invasion of the Japanese home islands",
         "Japan surrendered within days, and the war came to an end", "ww2")],
    8: [("the Truman Doctrine", 1947, "A pledge of American aid to nations resisting communist pressure.",
         "Fear that Greece and Turkey would fall under Soviet influence",
         "Containment became the guiding principle of American policy toward the Soviet Union", "early_cold_war"),
        ("the Marshall Plan", 1948, "A program of large-scale American economic aid to rebuild Western Europe.",
         "Concern that poverty and instability would strengthen communist parties in Europe",
         "The aid contributed to Western Europe's recovery, and ties with the United States grew stronger", "early_cold_war"),
        ("the Korean War", 1950, "A conflict that began when communist forces crossed the 38th parallel.",
         "North Korea's invasion of the South and the American policy of containment",
         "The fighting ended in stalemate near the original border, and American military spending rose sharply", "early_cold_war"),
        ("Brown v. Board of Education", 1954, "A Supreme Court ruling that racial segregation in public schools is unconstitutional.",
         "A legal campaign led by the NAACP against 'separate but equal'",
         "The legal basis for segregated schools was overturned, and massive resistance arose in much of the South", "civil_rights"),
        ("the Montgomery Bus Boycott", 1955, "A year-long protest against segregated seating on a city's public transportation.",
         "The arrest of Rosa Parks for refusing to give up her seat",
         "The buses were desegregated, and Martin Luther King Jr. rose to national prominence", "civil_rights"),
        ("the Interstate Highway Act", 1956, "A law funding a national network of limited-access roads.",
         "Cold War defense concerns and the growth of automobile ownership",
         "Suburban growth and long-distance trucking expanded", "postwar"),
        ("the Little Rock crisis", 1957, "A confrontation over the enrollment of nine Black students at a formerly all-white high school in Arkansas.",
         "A governor's use of the National Guard to block court-ordered desegregation",
         "President Eisenhower sent federal troops to enforce the students' admission", "civil_rights"),
        ("the launch of Sputnik", 1957, "The Soviet Union's placing of the first artificial satellite in orbit.",
         "Soviet advances in rocket technology during the arms race",
         "The United States increased spending on science education and created NASA", "space"),
        ("the Cuban Missile Crisis", 1962, "A tense standoff over Soviet nuclear weapons placed about ninety miles from Florida.",
         "The Soviet decision to install missiles on an allied island",
         "The missiles were withdrawn, and the superpowers later set up a hotline and a limited test-ban treaty", "sixties_cold_war"),
        ("the March on Washington", 1963, "A mass demonstration at which Martin Luther King Jr. delivered his 'I Have a Dream' speech.",
         "Civil rights leaders' effort to press for federal legislation and jobs",
         "Pressure on Congress for a federal civil rights law grew", "civil_rights"),
        ("the Civil Rights Act of 1964", 1964, "A law banning discrimination in public accommodations and employment.",
         "Mass protests such as those in Birmingham and the March on Washington",
         "Legal segregation in public places was ended", "civil_rights"),
        ("the Gulf of Tonkin Resolution", 1964, "A congressional measure giving the president broad authority to use force in Southeast Asia.",
         "Reports of attacks on American destroyers off the coast of North Vietnam",
         "The American military commitment in Vietnam escalated sharply", "sixties_cold_war"),
        ("the Voting Rights Act of 1965", 1965, "A law suspending literacy tests and providing federal oversight of elections in parts of the South.",
         "Violence against marchers in Selma, Alabama",
         "Black voter registration in the South rose dramatically", "civil_rights"),
        ("the creation of Medicare", 1965, "The establishment of federal health insurance for older Americans.",
         "President Johnson's Great Society agenda and large Democratic majorities in Congress",
         "Health coverage for the elderly expanded greatly", "reform"),
        ("the Immigration and Nationality Act of 1965", 1965, "A law that ended national-origins quotas in immigration.",
         "Criticism of quotas as discriminatory during the civil rights era",
         "Immigration from Asia and Latin America increased substantially", "reform"),
        ("the Tet Offensive", 1968, "A coordinated series of attacks by communist forces on cities across South Vietnam.",
         "North Vietnam's hope of provoking an uprising and breaking American will",
         "American public support for the war declined", "sixties_cold_war"),
        ("the creation of the Environmental Protection Agency", 1970, "The founding of a federal agency to set and enforce pollution standards.",
         "A growing environmental movement, spurred by works such as Silent Spring",
         "Federal regulation of air and water pollution expanded", "reform"),
        ("the Watergate scandal", 1972, "A political crisis that grew out of a break-in at Democratic Party offices and its cover-up.",
         "Secret operations against opponents by the president's re-election campaign",
         "President Nixon resigned, and public trust in government fell", "seventies"),
        ("the OPEC oil embargo", 1973, "A cutoff of petroleum exports to the United States by Arab producers.",
         "American support for Israel during the Yom Kippur War",
         "Gasoline shortages and rising prices worsened inflation and exposed dependence on foreign oil", "seventies"),
        ("Roe v. Wade", 1973, "A Supreme Court ruling that recognized a constitutional right to abortion.",
         "Challenges to state abortion laws, building on earlier rulings about privacy",
         "Abortion became a lasting focus of national political conflict", "reform")],
    9: [("the election of 1980", 1980, "A presidential contest in which Ronald Reagan defeated the incumbent, Jimmy Carter.",
         "Economic stagnation, the Iran hostage crisis and a growing conservative movement",
         "A conservative era in national politics began", "conservative"),
        ("the Economic Recovery Tax Act", 1981, "A law sharply cutting federal income tax rates.",
         "Supply-side arguments that lower taxes would spur investment and growth",
         "Federal budget deficits grew as revenue fell behind spending, above all on defense", "conservative"),
        ("the Iran–Contra affair", 1986, "A scandal involving secret arms sales and the diversion of the proceeds to rebels in Nicaragua.",
         "Administration efforts to free hostages and to aid anticommunist forces despite a congressional ban",
         "Several officials were investigated and convicted, damaging the administration's credibility", "cold_war_end"),
        ("the INF Treaty", 1987, "An agreement between the United States and the Soviet Union to eliminate a class of nuclear missiles.",
         "Improved relations between Reagan and the reforming Soviet leader Mikhail Gorbachev",
         "Intermediate-range missiles were removed from Europe, easing Cold War tensions", "cold_war_end"),
        ("the fall of the Berlin Wall", 1989, "The opening of the barrier that had divided a German city since 1961.",
         "Popular protests in Eastern Europe and the weakening of Soviet control",
         "Germany was soon reunified, and the Cold War drew to a close", "cold_war_end"),
        ("the Americans with Disabilities Act", 1990, "A law barring discrimination against people with disabilities and requiring public accommodations to be accessible.",
         "Advocacy by the disability rights movement",
         "Public buildings, transportation and workplaces were required to become more accessible", "domestic"),
        ("the Persian Gulf War", 1991, "A conflict in which a U.S.-led coalition drove Iraqi forces out of Kuwait.",
         "Iraq's invasion of a small oil-rich neighbor",
         "Kuwait was liberated, and American forces stayed on in Saudi Arabia for more than a decade", "foreign"),
        ("the North American Free Trade Agreement", 1994, "A pact removing most trade barriers among the United States, Canada and Mexico.",
         "National leaders' hopes that freer trade would bring growth and investment",
         "Trade among the three countries grew, while critics blamed the pact for losses of manufacturing jobs", "economy"),
        ("the welfare reform law of 1996", 1996, "A law that replaced an open-ended aid program with time-limited assistance and work requirements.",
         "Conservative criticism of public assistance and a Democratic president's pledge to change it",
         "Welfare rolls fell, and states gained more control over aid programs", "domestic"),
        ("the September 11 attacks", 2001, "Coordinated strikes by al-Qaeda using hijacked airliners against targets in New York and near Washington.",
         "A terrorist network's hostility to the American role in the Middle East",
         "The United States launched a war in Afghanistan and expanded domestic security measures", "terror"),
        ("the USA PATRIOT Act", 2001, "A law broadening the government's surveillance and investigative powers.",
         "Demands for stronger counterterrorism tools after attacks on American soil",
         "Federal surveillance authority expanded, prompting debate over civil liberties", "terror"),
        ("the invasion of Iraq", 2003, "A U.S.-led military campaign that toppled Saddam Hussein's government.",
         "Claims that Iraq possessed weapons of mass destruction",
         "A long occupation and insurgency followed, and the war became increasingly unpopular", "foreign"),
        ("the financial crisis of 2008", 2008, "A collapse of major banks and credit markets.",
         "The bursting of a housing bubble built on risky mortgage lending",
         "A deep recession followed, and the federal government rescued banks and passed a stimulus", "economy"),
        ("the Affordable Care Act", 2010, "A law expanding health insurance through subsidies, marketplaces and a broader Medicaid program.",
         "Rising health-care costs and tens of millions of uninsured Americans",
         "The share of Americans without health insurance fell", "economy")],
}

TITLES = {1: "1491–1607", 2: "1607–1754", 3: "1754–1800", 4: "1800–1848", 5: "1844–1877", 6: "1865–1898", 7: "1890–1945",
          8: "1945–1980", 9: "1980–present"}


def _cap(s):
    return s[0].upper() + s[1:]


def _when(entry):
    """' (1765)', or nothing when there is no single year or the name already has it."""
    name, year = entry[0], entry[1]
    return f" ({year})" if year and str(year) not in name else ""


def _names(rng, period, entry, near):
    """Wrong options for a question answered by a development's name: other
    developments of the same period from a different group. ``near`` takes
    the ones closest to it in the period's sequence, which are the ones a
    student is most likely to confuse it with."""
    rows = PERIODS[period]
    pool = [e for e in rows if e[5] != entry[5]]
    rng.shuffle(pool)
    if near:
        at = rows.index(entry)
        pool.sort(key=lambda e: abs(rows.index(e) - at))
        pool = pool[:5]
        rng.shuffle(pool)
    return pool[:4]


def _is(entry):
    """What a development was, as a note on its name: 'That was a British tax on ... (1765).'"""
    desc = entry[2].rstrip(".")
    verb = "was" if desc.split()[0] in ("A", "An", "The") else "were"
    return f"That {verb} {desc[0].lower()}{desc[1:]}{_when(entry)}." if verb == "was" else f"Those were {_lower(desc)}{_when(entry)}."


def _lower(s):
    return s if s.split()[0] in ("English", "Laws") and s.startswith("English") else s[0].lower() + s[1:]


def _note(note):
    """A note of notes_apush.py; '=X' names another development of the table."""
    if not note.startswith("="):
        return note
    entry = next(e for rows in PERIODS.values() for e in rows if e[0] == note[1:])
    return f"That describes {entry[0]}{_when(entry)}."


def _wrong(rng, entry, kind):
    """The three wrong answers written for this development, in random order, each with its own note."""
    opts = list(zip(WRONG[entry[0]][kind], NOTES[slug(entry[0])][kind]))
    rng.shuffle(opts)
    return [(w, _note(n)) for w, n in opts]


# Periods 2-8 are each taught as two topics. An entry belongs to the second
# topic when its group is listed here; wrong options still come from the
# whole period.
SPLITS = {
    2: (("founding", "Founding the Colonies"), ("society", "Colonial Society & Conflict"),
        {"conflict", "middle", "culture", "slavery"}),
    3: (("independence", "The Road to Independence"), ("republic", "Building the Republic"), {"founding", "1790s"}),
    4: (("early_republic", "The Early Republic"), ("jacksonian", "Jacksonian America & Reform"),
        {"market", "slavery", "reform", "jackson", "removal"}),
    5: (("sectional_crisis", "Expansion & Sectional Crisis"), ("civil_war", "Civil War & Reconstruction"),
        {"wartime", "reconstruction"}),
    6: (("industry_labor", "Industry, Labor & the West"), ("politics_reform", "Politics, Immigration & Reform"),
        {"immigration", "politics", "regulation", "south"}),
    7: (("progressive_era", "Progressivism, Empire & the 1920s"), ("depression_war", "Depression, New Deal & World War II"),
        {"depression", "ww2"}),
    8: (("cold_war", "Cold War America"), ("rights_reform", "Civil Rights & Liberal Reform"), {"civil_rights", "reform"}),
}


def topics():
    """(skill id, period, title or None, entries) for every APUSH skill, in course order."""
    out = []
    for period, entries in PERIODS.items():
        if period not in SPLITS:
            out.append((f"apush_period_{period}", period, None, entries))
            continue
        (a, ta), (b, tb), second = SPLITS[period]
        out.append((f"apush_p{period}_{a}", period, ta, [e for e in entries if e[5] not in second]))
        out.append((f"apush_p{period}_{b}", period, tb, [e for e in entries if e[5] in second]))
    return out


# Developments that ran for years, or whose start is reckoned in more than one way. They are not set beside another
# development of the same years when a question asks for the order (docs/gaps/apush.md, G7).
SPANS = {
    "the headright system": (1618, 1624), "the Navigation Acts": (1651, 1673), "the First Great Awakening": (1730, 1745),
    "the Pequot War": (1636, 1638), "King Philip's War": (1675, 1678), "Bacon's Rebellion": (1676, 1677),
    "the French and Indian War": (1754, 1763), "the Articles of Confederation": (1777, 1781), "Jay's Treaty": (1794, 1795),
    "the Whiskey Rebellion": (1791, 1794), "the Bill of Rights": (1789, 1791), "the Nullification Crisis": (1828, 1833),
    "the Bank War": (1832, 1836), "the Hartford Convention": (1814, 1815), "the Emancipation Proclamation": (1862, 1863),
    "the formation of the Standard Oil trust": (1879, 1882), "the Senate's rejection of the Treaty of Versailles": (1919, 1920),
    "the Marshall Plan": (1947, 1948), "the Korean War": (1950, 1953), "the Watergate scandal": (1972, 1974),
    "the OPEC oil embargo": (1973, 1974), "the Montgomery Bus Boycott": (1955, 1956), "the Iran–Contra affair": (1985, 1987),
    "the Persian Gulf War": (1990, 1991), "the North American Free Trade Agreement": (1992, 1994),
}


def _dated(entry, right, first):
    """The note on a development that is not the earliest (or the latest)."""
    gap = abs(entry[1] - right[1])
    return f"This dates from {entry[1]}, {gap} years {'later' if first else 'earlier'} than the right answer."


def _slip(order):
    """The first pair that a wrong order puts the wrong way round."""
    a, b = next((a, b) for a, b in zip(order, order[1:]) if a[1] > b[1])
    return f"This puts {a[0]} ({a[1]}) before {b[0]} ({b[1]})."


def _make(period, entries=None):
    entries = entries or PERIODS[period]
    # developments whose names give away their year stay out of ordering questions
    dated = [e for e in entries if e[1] and not any(ch.isdigit() for ch in e[0])]

    def apart(a, b):
        """Two developments whose order no careful student could dispute: at least three years lie between them."""
        (a0, a1), (b0, b1) = (SPANS.get(e[0], (e[1], e[1])) for e in (a, b))
        return b0 - a1 >= 3 or a0 - b1 >= 3
    span = TITLES[period]

    def us_identify(rng, d):
        e = rng.choice(entries)
        name, year, desc = e[0], e[1], e[2]
        when = _when(e)
        if d == "hard" or (d == "medium" and rng.random() < 0.5):
            return text(rng, f"Which statement best describes {name}?", desc.rstrip("."), _wrong(rng, e, "d"),
                        sub="identification", tags=["apush", f"period_{period}", "identification"],
                        why=f"{_cap(name)}{when}: {desc}")
        wrong = _names(rng, period, e, near=(d != "easy"))
        return text(rng, f"{desc} Which development does this describe?", _cap(name),
                    [(_cap(w[0]), _is(w)) for w in wrong],
                    sub="identification", tags=["apush", f"period_{period}", "identification"],
                    why=f"The description fits {name}{when}.")

    def us_effect(rng, d):
        e = rng.choice(entries)
        when = _when(e)
        return text(rng, f"Which of the following was a direct result of {e[0]}?", e[4], _wrong(rng, e, "e"),
                    sub="causation", tags=["apush", f"period_{period}", "effects"],
                    why=f"{_cap(e[0])}{when}: {e[2]} What followed: {e[4]}.")

    def us_cause(rng, d):
        e = rng.choice(entries)
        when = _when(e)
        return text(rng, f"Which of the following most directly contributed to {e[0]}?", e[3], _wrong(rng, e, "c"),
                    sub="causation", tags=["apush", f"period_{period}", "causes"],
                    why=f"{_cap(e[0])}{when}: {e[2]} What lay behind it: {e[3]}.")

    def us_chronology(rng, d):
        # Easy asks for the earliest of four developments, and the answer stands
        # clear of the rest. Medium asks for the earliest or the latest and the
        # answer has a close rival. Hard asks for the whole order.
        first = d == "easy" or (d == "medium" and rng.random() < 0.5)
        found = []
        for _ in range(300):
            picks = rng.sample(dated, 3 if d == "hard" else 4)
            years = sorted(e[1] for e in picks)
            by_year = sorted(picks, key=lambda e: e[1])
            ends = zip(by_year, by_year[1:]) if d == "hard" else [(by_year[0], e) for e in by_year[1:]] if first else [(by_year[-1], e) for e in by_year[:-1]]
            if len(set(years)) != len(years) or not all(apart(a, b) for a, b in ends):
                continue
            found.append((years[1] - years[0] if first else years[-1] - years[-2], len(found), picks))
            if d == "hard" or len(found) == min(5, max(1, len(dated) - 4)):
                break
        assert found, "no developments far enough apart"
        if d != "hard":                # of up to five draws: the widest gap (easy) or the narrowest (medium)
            picks = (max if d == "easy" else min)(found)[2]
        picks.sort(key=lambda e: e[1])
        listing = "; ".join(f"{_cap(e[0])}, {e[1]}" for e in picks)
        if d == "hard":
            order = lambda es: " → ".join(_cap(e[0]) for e in es)
            a, b, c = picks
            wrong = [[b, a, c], [a, c, b], [c, b, a], [b, c, a], [c, a, b]]
            rng.shuffle(wrong)
            return text(rng, "Which sequence places these developments in the correct chronological order, from "
                             "earliest to latest?", order(picks),
                        [(order(x), _slip(x)) for x in wrong[:4]],
                        sub="chronology", tags=["apush", f"period_{period}", "chronology"],
                        why=f"In order: {listing}.")
        right = picks[0] if first else picks[-1]
        shown = sorted(picks, key=lambda e: e[0])
        return text(rng, f"Which of these developments occurred {'earliest' if first else 'latest'}? "
                         + "; ".join(_cap(e[0]) for e in shown) + ".", _cap(right[0]),
                    [(_cap(e[0]), _dated(e, right, first)) for e in picks if e is not right],
                    sub="chronology", tags=["apush", f"period_{period}", "chronology"],
                    why=f"In order: {listing}.")

    for fn in (us_identify, us_effect, us_cause, us_chronology):
        fn.__doc__ = f"{fn.__name__} for {span}"
    return [us_identify, us_effect, us_cause, us_chronology]


# --------------------------------------------------------------------------- source-based sets
# One short secondary-source passage per period, written for this app, with
# questions that ask for the argument, its evidence and its wider context.

_SRC = "A historian's interpretation, written for this practice set"


def _p(body):
    return passage(body, title=_SRC)


_P1 = _p("Contact between Europeans and Native Americans is often told as a story of sudden conquest. Yet for many Native "
         "societies the first and most destructive arrival was not an army but disease, which passed from one community to "
         "the next, sometimes before any European had settled there. Communities weakened by epidemics then faced newcomers who depended on "
         "Native knowledge, food and alliances to survive. Spanish power in the Americas was therefore built as much on "
         "Native labor and Native rivalries as on Spanish arms.")
_P2 = _p("The English colonies on the Chesapeake and those in New England were founded within a generation of each other, "
         "but they grew into very different societies. Tobacco drew young, mostly male servants to scattered Chesapeake "
         "plantations, where death rates were high and land was the measure of success. New England attracted families "
         "who settled in compact towns around a church and a school. By 1700 the first region was turning to enslaved "
         "labor on a large scale, while the second lived by mixed farming, fishing and trade.")
_P3 = _p("The American Revolution was not caused by taxes alone. For a century and a half the colonists had largely "
         "governed themselves through their own assemblies while Britain looked the other way. When Parliament tried "
         "after 1763 to tighten control and raise revenue, colonists experienced the change not as a modest new burden "
         "but as an attack on rights they believed they already possessed. Resistance began as a defense of the old "
         "order; only later did it become a demand for a new one.")
_P4 = _p("Between 1815 and 1848 a revolution in transportation remade American life. Canals, steamboats and then "
         "railroads cut the cost of moving goods so sharply that farmers who had once grown food mainly for their own "
         "families began raising crops for distant markets. The same changes pulled the Northeast and the Old Northwest "
         "into a single commercial region, even as the cotton South was drawn ever more tightly to slavery and to "
         "customers across the Atlantic.")
_P5 = _p("What freedpeople wanted most from freedom was land. In 1865 General Sherman set aside a strip of the coast of "
         "Georgia and South Carolina for them, and about forty thousand people settled there and planted. Before the year "
         "was out President Andrew Johnson had pardoned the old owners and given the land back. What came instead was a "
         "bargain that neither side had wanted. A family worked a piece of the owner's land and paid with half of the "
         "crop. No overseer stood over them, and that mattered. But tools, seed and food came on credit, and the price of "
         "the credit was set by the man who sold it. When cotton fell, the debt stayed.")
_P6 = _p("The late nineteenth century made the United States the world's leading industrial producer, but it did not "
         "distribute the rewards evenly. Corporations grew to a scale no earlier business had approached, and their "
         "owners defended great fortunes as the natural result of competition. Workers who faced long hours, wage "
         "cuts and dangerous conditions turned to unions and strikes, while farmers squeezed by debt and railroad "
         "rates built their own political movement. Both asked a question new to American politics: should government "
         "restrain private economic power?")
_P7 = _p("The New Deal did not end the Great Depression; full recovery came only with the spending of the Second World "
         "War. Its lasting importance lies elsewhere. By insuring bank deposits, regulating the stock market, "
         "guaranteeing workers' right to organize and creating old-age pensions, it changed what Americans expected of "
         "the federal government. After the 1930s, voters of both parties assumed that Washington bore some "
         "responsibility for the security of ordinary people.")
_P8 = _p("The civil rights movement succeeded when it did in part because of where the nation stood in the world. "
         "Locked in a contest with the Soviet Union for the loyalty of newly independent nations in Asia and Africa, "
         "American leaders found that images of segregation and of violence against peaceful protesters damaged the "
         "country's claim to lead the free world. Activists understood this and used television and nonviolent "
         "confrontation to force the federal government to act.")
_P9 = _p("The conservative movement that brought Ronald Reagan to power in 1980 was a coalition, not a single cause. "
         "Business leaders wanted lower taxes and lighter regulation; religious conservatives were mobilized by "
         "cultural changes they traced to the 1960s; anticommunists called for a firmer stance against the Soviet "
         "Union. What united them was distrust of the federal government as it had grown since the New Deal, and a "
         "conviction that it had become a cause of the nation's problems more often than a solution to them.")

SOURCES = {
    1: {"easy": [Item("Which claim is the author's main argument?",
                      "Spanish power depended heavily on disease, Native labor and Native alliances",
                      [("Spanish armies alone overwhelmed Native societies", "The author argues against a story of simple military conquest."),
                       ("Native societies had little contact with one another before 1492", "The passage says that disease passed from one community to the next, so they were in touch."),
                       ("Europeans needed no help to survive in the Americas", "The passage says the newcomers depended on Native knowledge and food.")],
                      "The passage argues that epidemics and Native labor and rivalries, more than arms, underlay Spanish power.", _P1)],
        "medium": [Item("Which piece of evidence would best support the author's argument?",
                        "Thousands of Native allies fought alongside the Spanish in the campaign against the Aztec capital",
                        [("Spanish soldiers carried steel weapons and firearms", "That supports the conquest-by-arms story the author questions."),
                         ("Columbus made four voyages across the Atlantic", "That says nothing about how Spanish power was built."),
                         ("The Spanish crown financed expeditions in search of gold", "Motives for exploration do not show a reliance on Native peoples.")],
                        "Native allies in the conquest of Tenochtitlan illustrate Spanish dependence on Native rivalries.", _P1)],
        "hard": [Item("The process described in the passage's second sentence was one part of which larger development?",
                      "The Columbian Exchange", [("The encomienda system", "That was a labor arrangement, not the transfer of disease."),
                                                 ("The Protestant Reformation", "That was a religious movement in Europe."),
                                                 ("The Valladolid debate", "That was a dispute over the treatment of Native people.")],
                      "The spread of Old World diseases was part of the transfer of organisms known as the Columbian Exchange.", _P1),
                 Item("Which later development is most consistent with the author's point about Spanish reliance on Native labor?",
                      "The growth of forced labor in the silver mines and on the estates of New Spain",
                      [("The founding of Puritan towns in New England", "That concerns English family settlement."),
                       ("The French fur trade in the Great Lakes region", "That relied on trade partnerships rather than coerced labor in Spanish colonies."),
                       ("The Dutch purchase of Manhattan", "That was a Dutch commercial settlement.")],
                      "Spanish colonial wealth rested on coerced Native labor in mining and agriculture.", _P1)]},
    2: {"easy": [Item("According to the passage, what most distinguished early New England from the early Chesapeake?",
                      "New England was settled by families living in compact towns",
                      [("New England depended on tobacco exports", "Tobacco was the Chesapeake's crop."),
                       ("New England had far higher death rates", "The passage assigns high death rates to the Chesapeake."),
                       ("New England was settled mainly by young male servants", "That describes the Chesapeake.")],
                      "The passage contrasts family-centered towns in New England with scattered plantations worked by servants.", _P2)],
        "medium": [Item("Which factor best explains the Chesapeake pattern of settlement described in the passage?",
                        "The labor demands of a profitable export crop",
                        [("A religious mission to build a model community", "That motive belonged to the Puritans of New England."),
                         ("A cold climate and rocky soil", "Those conditions describe New England."),
                         ("Royal bans on town building", "No such policy existed.")],
                        "Tobacco required large amounts of land and labor, which drew indentured servants to dispersed plantations.", _P2)],
        "hard": [Item("Which event contributed most directly to the shift in labor described in the passage's final sentence?",
                      "Bacon's Rebellion", [("The Salem witch trials", "Those took place in New England and did not concern plantation labor."),
                                            ("The Pequot War", "That was a New England conflict with Native people."),
                                            ("The First Great Awakening", "That was a religious revival of the 1730s and 1740s.")],
                      "After the 1676 uprising of servants and former servants, Chesapeake planters relied increasingly on enslaved Africans.", _P2),
                 Item("Which development would most complicate the author's sharp contrast between the two regions?",
                      "Both regions took part in Atlantic trade and both displaced Native peoples from their lands",
                      [("New England towns were built around churches", "That fits the author's contrast."),
                       ("Chesapeake planters measured success in land", "That fits the author's contrast."),
                       ("Tobacco was grown for export", "That fits the author's contrast.")],
                      "Shared participation in Atlantic commerce and conflict with Native nations shows similarities the contrast leaves out.", _P2)]},
    3: {"easy": [Item("According to the passage, how did colonists view Parliament's new policies after 1763?",
                      "As an attack on rights they already held",
                      [("As a fair price for British protection", "The passage says the opposite."),
                       ("As a minor inconvenience", "The passage says colonists did not see the change as modest."),
                       ("As a chance to gain seats in Parliament", "Nothing in the passage suggests this.")],
                      "The author says colonists saw the measures as an assault on existing rights.", _P3)],
        "medium": [Item("The period in which 'Britain looked the other way' is usually known by which name?",
                        "Salutary neglect", [("Mercantilism", "That is the economic theory behind the trade laws, not the lax enforcement."),
                                             ("Virtual representation", "That was Parliament's claim to represent all British subjects."),
                                             ("Manifest Destiny", "That is a nineteenth-century idea about expansion.")],
                        "Salutary neglect describes Britain's loose enforcement of colonial regulations before 1763.", _P3)],
        "hard": [Item("Which piece of evidence best supports the author's claim that resistance 'began as a defense of the old order'?",
                      "Early protests demanded the rights of Englishmen rather than independence",
                      [("Thomas Paine called for a republic in 1776", "That is the later demand for a new order."),
                       ("France allied with the United States in 1778", "That concerns wartime diplomacy."),
                       ("The Articles of Confederation created a weak central government", "That came after independence.")],
                      "In the 1760s colonists argued from the traditional rights of British subjects, not for separation.", _P3),
                 Item("Which development most directly caused the change in British policy that the passage describes?",
                      "Debts from the French and Indian War",
                      [("The publication of Common Sense", "That came after the change in policy."),
                       ("The Battle of Saratoga", "That occurred during the Revolutionary War."),
                       ("Shays' Rebellion", "That occurred after independence.")],
                      "The costly war of 1754–1763 led Britain to tax the colonies and enforce its laws more strictly.", _P3)]},
    4: {"easy": [Item("What change does the passage identify as the cause of farmers' move toward growing crops for sale?",
                      "Cheaper transportation",
                      [("Higher tariffs", "The passage does not discuss tariffs."), ("The end of slavery", "Slavery expanded in this period."),
                       ("A decline in population", "Population grew rapidly in these years.")],
                      "The author says canals, steamboats and railroads cut shipping costs and linked farms to distant markets.", _P4)],
        "medium": [Item("Historians usually give which name to the transformation the passage describes?",
                        "The Market Revolution", [("The Second Great Awakening", "That was a religious movement."),
                                                  ("The Era of Good Feelings", "That refers to a brief period of one-party politics."),
                                                  ("The Columbian Exchange", "That belongs to the era of first contact.")],
                        "The shift from local, household production to production for distant markets is called the Market Revolution.", _P4)],
        "hard": [Item("Which of the following best illustrates the regional link described in the passage's final sentence?",
                      "The completion of the Erie Canal",
                      [("The Louisiana Purchase", "That added territory but did not itself join the two regions commercially."),
                       ("The Monroe Doctrine", "That was a statement of foreign policy."),
                       ("Nat Turner's Rebellion", "That was an uprising against slavery in Virginia.")],
                      "The Erie Canal tied the Great Lakes region to New York City and the Northeast.", _P4),
                 Item("The passage's last sentence most directly helps to explain which later development?",
                      "Growing sectional conflict between the North and the South",
                      [("The decline of immigration to the United States", "Immigration rose in the following decades."),
                       ("The collapse of the cotton economy before 1860", "Cotton production kept growing until the Civil War."),
                       ("The end of westward expansion", "Expansion accelerated.")],
                      "Diverging economies, one based on free labor and one on slavery, sharpened sectional tensions.", _P4)]},
    5: {"easy": [Item("According to the passage, why did freedpeople lose the land that they had settled on the coast?",
                      "The president returned it to its former owners",
                      [("They could not pay the taxes on it", "The passage names no tax. It says that Johnson gave the land back."),
                       ("They sold it in order to move to the cities", "They had 'settled there and planted'. The land was taken from them."),
                       ("The Supreme Court ruled that Sherman's order was void", "The passage speaks of the president, not of the Court.")],
                      "President Johnson pardoned the old owners before the end of 1865 and restored the land to them.", _P5)],
        "medium": [Item("Which system does the author call a 'bargain that neither side had wanted'?",
                        "Sharecropping",
                        [("Indentured servitude", "This was a labor contract of the colonial period. No share of a crop was paid for land."),
                         ("Homesteading", "Homesteaders got public land in the West. These families worked another man's land."),
                         ("Convict leasing", "This hired out prisoners. The passage describes free families who paid with a crop.")],
                        "A family that works the owner's land and pays 'with half of the crop' is sharecropping.", _P5)],
        "hard": [Item("Which fact best supports the author's claim that planters had not wanted this arrangement either?",
                      "They had first tried to hire freedpeople in gangs for wages",
                      [("They had bought more cotton land in the years before the war", "This shows that they expected to profit from slavery. It says nothing of what they wanted afterward."),
                       ("They had asked President Johnson for pardons in 1865", "They wanted their land back. This does not show how they hoped to have it worked."),
                       ("They had sold goods to their tenants on credit", "Credit was part of the new system, and it brought some of them a profit.")],
                      "Planters hoped to keep large gangs under an overseer. Freedpeople refused to work in that way, and dividing the land into family plots was the compromise.", _P5),
                 Item("The situation in the last two sentences helped most to bring about which later development?",
                      "The support of many poor farmers for the Populists in the 1890s",
                      [("The passage of the Homestead Act during the Civil War", "The act came in 1862, before there were sharecroppers."),
                       ("The growth of the Knights of Labor in northern cities", "The Knights organized wage workers. The debts described here were those of farm families."),
                       ("The ratification of the Fifteenth Amendment", "This came in 1870 and was about voting.")],
                      "Low cotton prices and debt to merchants trapped Black and white families alike. The Populists promised easier credit and higher prices.", _P5)]},
    6: {"easy": [Item("According to the passage, what new question did workers and farmers raise?",
                      "Whether government should limit private economic power",
                      [("Whether the United States should acquire colonies", "The passage does not discuss empire."),
                       ("Whether slavery should expand westward", "Slavery had been abolished."),
                       ("Whether women should vote", "The passage does not discuss suffrage.")],
                      "The final sentence states the question directly.", _P6)],
        "medium": [Item("Which idea was used to make the defense of great fortunes that the passage describes?",
                        "Social Darwinism", [("The Social Gospel", "That called on Christians to address poverty."),
                                             ("Populism", "That criticized concentrated wealth."),
                                             ("Transcendentalism", "That was an earlier philosophical movement.")],
                        "Social Darwinism applied 'survival of the fittest' to justify inequality as natural.", _P6)],
        "hard": [Item("Which law was an early federal answer to the question the passage poses?",
                      "The Interstate Commerce Act",
                      [("The Chinese Exclusion Act", "That restricted immigration."),
                       ("The Dawes Act", "That divided tribal lands."),
                       ("The Homestead Act", "That distributed western land.")],
                      "The 1887 act created the first federal agency to regulate a private industry, the railroads.", _P6),
                 Item("The farmers' 'political movement' in the passage most directly influenced which later reform?",
                      "The adoption of a federal income tax in the Progressive Era",
                      [("The abolition of slavery", "That preceded the movement."),
                       ("The creation of the national bank in 1791", "That preceded the movement by a century."),
                       ("The purchase of Alaska", "That was unrelated to farmers' demands.")],
                      "The Populists' call for a graduated income tax was realized with the Sixteenth Amendment.", _P6)]},
    7: {"easy": [Item("What does the author identify as the New Deal's most lasting effect?",
                      "It changed what Americans expected of the federal government",
                      [("It ended the Great Depression by 1935", "The author says recovery came with wartime spending."),
                       ("It reduced the size of the federal government", "It enlarged the government's role."),
                       ("It broke up most of the largest companies", "It regulated business. Large companies went on.")],
                      "The author locates the New Deal's importance in changed expectations of government.", _P7)],
        "medium": [Item("Which program is an example of the 'old-age pensions' mentioned in the passage?",
                        "Social Security", [("The Civilian Conservation Corps", "That provided jobs for young men."),
                                            ("The Tennessee Valley Authority", "That built dams and supplied electricity."),
                                            ("The Agricultural Adjustment Act", "That paid farmers to limit production.")],
                        "The Social Security Act of 1935 created old-age pensions.", _P7)],
        "hard": [Item("Which evidence best supports the author's first sentence?",
                      "Unemployment remained high through the late 1930s and fell sharply only after 1941",
                      [("Franklin Roosevelt won re-election in 1936", "That shows popularity, not economic recovery."),
                       ("Congress passed many laws in the first hundred days", "That shows activity, not recovery."),
                       ("The Supreme Court struck down some New Deal laws", "That concerns constitutional limits.")],
                      "Persistently high unemployment until wartime mobilization supports the claim.", _P7),
                 Item("Which later program most clearly reflects the assumption described in the passage's last sentence?",
                      "Medicare", [("The Marshall Plan", "That aided foreign economies."),
                                   ("The Immigration Act of 1924", "That restricted immigration and predates the New Deal."),
                                   ("The Taft–Hartley Act", "That limited the power of unions.")],
                      "Medicare extended federal responsibility for citizens' security to health care for the elderly.", _P7)]},
    8: {"easy": [Item("According to the passage, why did segregation matter to American foreign policy?",
                      "It undermined the nation's claim to lead the free world",
                      [("It strengthened ties with European allies", "The passage says it damaged the nation's image."),
                       ("It led allies to leave NATO", "The passage is about the loyalty of new nations in Asia and Africa. The allies stayed."),
                       ("It had no effect abroad", "The author argues the opposite.")],
                      "The author says images of segregation and violence damaged America's standing in the Cold War.", _P8)],
        "medium": [Item("Which event best illustrates the tactic described in the passage's final sentence?",
                        "The televised use of police dogs and fire hoses against demonstrators in Birmingham",
                        [("The Supreme Court's ruling in Plessy v. Ferguson", "That upheld segregation in 1896."),
                         ("The passage of the Interstate Highway Act", "That concerned transportation."),
                         ("The launch of Sputnik", "That was a Soviet achievement in space.")],
                        "The Birmingham campaign of 1963 used nonviolent confrontation and television to build pressure for federal action.", _P8)],
        "hard": [Item("The 'contest' described in the passage was shaped most directly by which development?",
                      "Decolonization in Asia and Africa",
                      [("The closing of the western frontier", "That occurred in the nineteenth century."),
                       ("The rise of the Populist Party", "That occurred in the 1890s."),
                       ("The passage of the Social Security Act", "That was a New Deal measure.")],
                      "Newly independent nations became the audience for which the superpowers competed.", _P8),
                 Item("Which federal action is best explained by the argument of the passage?",
                      "The passage of the Civil Rights Act of 1964",
                      [("The creation of the Federal Reserve", "That occurred in 1913."),
                       ("The Gulf of Tonkin Resolution", "That concerned the war in Vietnam."),
                       ("The Camp David Accords", "Those concerned peace between Egypt and Israel.")],
                      "Pressure from protest at home and from Cold War opinion abroad helped produce the 1964 law.", _P8)]},
    9: {"easy": [Item("According to the passage, what united the different groups in the conservative coalition?",
                      "Distrust of the federal government",
                      [("Support for higher taxes", "The passage says business leaders wanted lower taxes."),
                       ("Opposition to all religious involvement in politics", "Religious conservatives were part of the coalition."),
                       ("A desire for closer ties with the Soviet Union", "Anticommunists wanted a firmer stance.")],
                      "The final sentence names distrust of the federal government as the common thread.", _P9)],
        "medium": [Item("Which policy best reflects the goals of the 'business leaders' described in the passage?",
                        "The tax cuts of 1981", [("The creation of Medicare", "That expanded a federal program."),
                                                 ("The Clean Air Act", "That added regulation."),
                                                 ("The Wagner Act", "That strengthened unions in 1935.")],
                        "The Economic Recovery Tax Act of 1981 sharply reduced income tax rates.", _P9)],
        "hard": [Item("The view of government described in the passage's last sentence was most directly a reaction against which earlier developments?",
                      "The New Deal and the Great Society",
                      [("The Articles of Confederation", "Those created a weak national government in the 1780s."),
                       ("The Gilded Age policy of laissez-faire", "That policy limited government's economic role."),
                       ("The isolationism of the 1930s", "That concerned foreign policy.")],
                      "Conservatives criticized the growth of federal programs since the 1930s and 1960s.", _P9),
                 Item("Which piece of evidence would most challenge the idea that the conservative era shrank the federal government?",
                      "Federal spending and budget deficits grew during the 1980s",
                      [("Income tax rates were cut in 1981", "That is consistent with conservative goals."),
                       ("Some industries were deregulated", "That is consistent with conservative goals."),
                       ("Reagan criticized big government in his speeches", "Rhetoric does not show what happened to the size of government.")],
                      "Rising spending, especially on defense, and large deficits show the government did not shrink overall.", _P9)]},
}


# ---- a second passage for each period that is taught as two topics ----------------------------

_Q2 = _p("By the middle of the eighteenth century the mainland colonies were bound to Britain more closely than ever. "
         "Colonists bought British cloth, china and tea, read the same books and newspapers, and were swept by "
         "religious revivals that crossed colonial boundaries. Yet the same decades taught them to manage their own "
         "affairs: elected assemblies held the power of the purse and seldom met resistance from London.")
_Q3 = _p("Independence did not settle how Americans would govern themselves. The first national government could "
         "not tax or regulate trade, and unrest among indebted farmers convinced many leaders that it was too weak "
         "to survive. The Constitution created a far stronger government, but ratification did not end the argument: "
         "throughout the 1790s Americans quarreled over how much power that government should actually use.")
_Q4 = _p("Thomas Jefferson took office in 1801 promising a small and frugal national government. In practice the "
         "years that followed enlarged national power. Jefferson himself doubled the size of the country by purchase, "
         "the Supreme Court claimed the authority to strike down laws, and a second war with Britain ended in a wave "
         "of national feeling that, for a moment, seemed to leave the country with a single party.")
_Q5 = _p("Victory over Mexico brought the United States a vast new domain and an old question: would slavery follow "
         "the flag? Each attempt at an answer, whether a line drawn across the map, a bargain struck in Congress or a "
         "promise to let settlers decide for themselves, satisfied fewer people than the one before. By the middle of "
         "the 1850s the old party system had broken apart along sectional lines.")
_Q6 = _p("American cities of the late nineteenth century grew faster than their governments could manage. Newcomers "
         "from southern and eastern Europe crowded into tenements near the factories. Political machines offered "
         "them jobs and help in hard times and asked for their votes in return. Reformers answered with settlement "
         "houses and demands for honest government, while nativists called for closing the gates.")
_Q7 = _p("Progressives shared a faith rather than a program. They believed that an industrial society's problems, "
         "from unsafe food to corrupt city halls, could be solved by informed citizens and by government guided by "
         "experts. That faith produced reforms at every level of government and several constitutional amendments. "
         "It also had limits: most progressives did little to challenge racial segregation.")
_Q8 = _p("For a generation after 1945 one idea organized American foreign policy: Soviet power had to be contained. "
         "Containment meant economic aid to rebuild allies, permanent military alliances and, twice, long wars in "
         "Asia. It reached into domestic life as well, justifying larger defense budgets and feeding fears that "
         "disloyal Americans were working against the country from within.")

SOURCES_B = {
    2: {"easy": [Item("According to the passage, what bound the colonies more closely to Britain in the eighteenth century?",
                      "Trade in British goods and a shared culture of print and religion",
                      [("New taxes imposed by Parliament", "The passage says London seldom interfered in these decades."),
                       ("The arrival of large British armies", "The passage does not mention armies."),
                       ("The end of the colonial assemblies", "The passage says the assemblies were powerful.")],
                      "The author points to British consumer goods, books and newspapers, and revivals shared across the colonies.", _Q2)],
        "medium": [Item("The 'religious revivals that crossed colonial boundaries' are known as",
                        "The First Great Awakening",
                        [("The Second Great Awakening", "That movement belongs to the early nineteenth century."),
                         ("The Enlightenment", "That was an intellectual movement stressing reason."),
                         ("The Salem witch trials", "Those were confined to one Massachusetts community in 1692.")],
                        "The revivals of the 1730s and 1740s, led by preachers such as George Whitefield, are called the First Great Awakening.", _Q2)],
        "hard": [Item("Which piece of evidence best supports the author's claim that colonists learned 'to manage their own affairs'?",
                      "Colonial assemblies controlled taxation and the salaries of royal governors",
                      [("Colonists imported increasing amounts of British manufactured goods", "That supports the claim about closer ties to Britain."),
                       ("Parliament passed laws regulating colonial trade", "That shows imperial control, not self-government."),
                       ("Many colonists were members of the Church of England", "That shows a cultural tie to Britain.")],
                      "Control of money gave elected assemblies real power over royal officials.", _Q2),
                 Item("The experience described in the passage's last sentence most directly helps to explain which later development?",
                      "Colonial resistance to taxes imposed by Parliament after 1763",
                      [("The outbreak of war between Britain and France in 1754", "That war grew out of rival claims to the Ohio Valley, not out of self-government."),
                       ("The growth of the transatlantic slave trade", "That is not connected to the power of the assemblies."),
                       ("The decline of colonial trade with Britain", "Trade with Britain grew.")],
                      "Colonists used to taxing themselves through their own assemblies objected when Parliament began taxing them directly.", _Q2)]},
    3: {"easy": [Item("According to the passage, why did many leaders want to replace the first national government?",
                      "It was too weak to tax or to regulate trade",
                      [("It had raised taxes that farmers could not pay", "It had no power to tax. The taxes that hurt farmers were those of the states."),
                       ("It had abolished the state governments", "The states remained powerful."),
                       ("It had built an army that threatened the states", "It had almost no army and no money to pay for one.")],
                      "The author says the government 'could not tax or regulate trade' and seemed too weak to survive.", _Q3)],
        "medium": [Item("Which event is an example of the 'unrest among indebted farmers' the passage mentions?",
                        "Shays' Rebellion",
                        [("The Boston Tea Party", "That was a protest against British policy before independence."),
                         ("The Stono Rebellion", "That was an uprising of enslaved people in colonial South Carolina."),
                         ("Bacon's Rebellion", "That took place in Virginia a century earlier.")],
                        "In 1786 and 1787 indebted Massachusetts farmers closed courts to stop foreclosures, alarming national leaders.", _Q3)],
        "hard": [Item("Which piece of evidence best supports the author's claim that ratification 'did not end the argument'?",
                      "The dispute over Alexander Hamilton's plan for a national bank",
                      [("The signing of the Declaration of Independence", "That came before the Constitution was written."),
                       ("The victory at Saratoga", "That was a military event of the Revolution."),
                       ("The passage of the Northwest Ordinance", "That was enacted under the earlier government.")],
                      "The bank raised the question of whether the federal government could use powers not listed in the Constitution.", _Q3),
                 Item("Critics who feared that the new government described in the passage would be too powerful were most directly answered by",
                      "The addition of the Bill of Rights",
                      [("The Proclamation of 1763", "That was a British policy before independence."),
                       ("The Alien and Sedition Acts", "Those laws increased such fears."),
                       ("Washington's Farewell Address", "That was advice about parties and foreign alliances.")],
                      "The first ten amendments guaranteed individual liberties and reserved powers to the states and the people.", _Q3)]},
    4: {"easy": [Item("According to the passage, how did the years after 1801 differ from what Jefferson had promised?",
                      "National power grew instead of shrinking",
                      [("The country lost territory", "The passage says the country doubled in size."),
                       ("The states took back powers from the nation", "The passage describes the reverse: national power was enlarged."),
                       ("The United States avoided all wars", "The passage mentions a second war with Britain.")],
                      "Jefferson promised small government, but the purchase of Louisiana, the Court and the war all enlarged national power.", _Q4)],
        "medium": [Item("In which case did the Supreme Court first claim 'the authority to strike down laws'?",
                        "Marbury v. Madison",
                        [("McCulloch v. Maryland", "That case upheld the national bank and limited state power."),
                         ("Dred Scott v. Sandford", "That case was decided in 1857."),
                         ("Plessy v. Ferguson", "That case was decided in 1896.")],
                        "In 1803 the Court asserted judicial review: the power to declare an act of Congress unconstitutional.", _Q4)],
        "hard": [Item("Which piece of evidence best supports the author's description of the country after the second war with Britain?",
                      "The collapse of the Federalist Party",
                      [("The passage of the Embargo Act", "That came before the war."),
                       ("The election of 1800", "That was a contest between two parties."),
                       ("The founding of the Whig Party", "That created a second party in the 1830s.")],
                      "Discredited by their opposition to the war, the Federalists faded, leaving one national party in the 'Era of Good Feelings.'", _Q4),
                 Item("Which development most directly challenged the national unity described at the end of the passage?",
                      "The dispute over admitting Missouri as a slave state",
                      [("The purchase of Louisiana", "That came before the war and added territory."),
                       ("The Monroe Doctrine", "That was a statement of foreign policy with broad support."),
                       ("The completion of the Erie Canal", "That linked regions commercially.")],
                      "The Missouri controversy of 1819 to 1820 revealed a deep sectional division over the expansion of slavery.", _Q4)]},
    5: {"easy": [Item("What does the author identify as the cause of renewed conflict over slavery?",
                      "The acquisition of new territory from Mexico",
                      [("The end of the cotton economy", "Cotton production was growing."),
                       ("A sharp decline in immigration", "Immigration was rising."),
                       ("The abolition of slavery in the South", "Slavery remained legal in the South.")],
                      "The passage says victory over Mexico raised the question of whether slavery would spread into the new lands.", _Q5)],
        "medium": [Item("Which law is an example of the 'promise to let settlers decide for themselves' whether to allow slavery?",
                        "The Kansas-Nebraska Act",
                        [("The Missouri Compromise", "That drew a line across the Louisiana territory."),
                         ("The Fugitive Slave Act", "That concerned the return of people who escaped slavery."),
                         ("The Homestead Act", "That offered western land to settlers during the Civil War.")],
                        "The 1854 law applied popular sovereignty to Kansas and Nebraska, repealing the Missouri Compromise line.", _Q5)],
        "hard": [Item("Which piece of evidence best supports the author's claim that each answer 'satisfied fewer people than the one before'?",
                      "Fighting between proslavery and antislavery settlers in Kansas",
                      [("The admission of California as a free state", "That was part of a bargain that held for a few years."),
                       ("The annexation of Texas", "That came before the war with Mexico."),
                       ("The discovery of gold in California", "That drew settlers west but was not an attempt to settle the slavery question.")],
                      "'Bleeding Kansas' showed that popular sovereignty produced violence rather than agreement.", _Q5),
                 Item("The collapse of 'the old party system' described in the passage led most directly to",
                      "The rise of the Republican Party",
                      [("The founding of the Federalist Party", "That party had disappeared decades earlier."),
                       ("The end of the two-party system in the United States", "A new two-party alignment emerged."),
                       ("The strengthening of the Whig Party", "The Whig Party broke apart over slavery.")],
                      "The Whigs split and a new, northern party opposed to the expansion of slavery took their place.", _Q5)]},
    6: {"easy": [Item("According to the passage, how did political machines win the support of immigrants?",
                      "By offering jobs and help in exchange for votes",
                      [("By restricting further immigration", "That was the nativists' goal."),
                       ("By founding settlement houses", "The passage credits reformers with those."),
                       ("By moving factories out of the cities", "The passage says nothing of the kind.")],
                      "The author says machines 'offered them jobs and help in hard times and asked for their votes in return.'", _Q6)],
        "medium": [Item("Which institution is an example of the 'settlement houses' mentioned in the passage?",
                        "Hull House",
                        [("Tammany Hall", "That was a political machine."),
                         ("The Knights of Labor", "That was a labor organization."),
                         ("The Grange", "That was an organization of farmers.")],
                        "Jane Addams founded Hull House in Chicago in 1889 to serve immigrant neighborhoods.", _Q6)],
        "hard": [Item("Which law best reflects the goals of the nativists described in the passage's last sentence?",
                      "The Chinese Exclusion Act",
                      [("The Pendleton Act", "That reformed the hiring of federal employees."),
                       ("The Interstate Commerce Act", "That regulated railroads."),
                       ("The Dawes Act", "That concerned Native American lands.")],
                      "The 1882 law barred Chinese laborers, the first major federal restriction on immigration.", _Q6),
                 Item("Which reform was aimed most directly at the kind of exchange the passage attributes to political machines?",
                      "Civil service laws that awarded government jobs by examination",
                      [("Higher protective tariffs", "Tariffs concerned imported goods."),
                       ("The free coinage of silver", "That was a demand of indebted farmers."),
                       ("Literacy tests for voters in the South", "Those were meant to disfranchise Black voters.")],
                      "Merit hiring reduced the supply of patronage jobs that machines traded for political support.", _Q6)]},
    7: {"easy": [Item("According to the passage, what did progressives believe could solve the problems of industrial society?",
                      "Informed citizens and government guided by experts",
                      [("A return to an economy of small farms", "Progressives accepted industrial society and sought to reform it."),
                       ("The end of all government regulation", "They wanted more regulation."),
                       ("A socialist revolution", "Most progressives wanted reform, not revolution.")],
                      "The author says they trusted 'informed citizens' and 'government guided by experts.'", _Q7)],
        "medium": [Item("Which law is an example of the progressive response to 'unsafe food'?",
                        "The Pure Food and Drug Act",
                        [("The Sherman Antitrust Act", "That law, from 1890, targeted monopolies."),
                         ("The Social Security Act", "That was a New Deal program."),
                         ("The Espionage Act", "That was a wartime law restricting dissent.")],
                        "Passed in 1906 after exposés of the meatpacking industry, it barred mislabeled and adulterated food and drugs.", _Q7)],
        "hard": [Item("Which piece of evidence best supports the author's statement about the limits of progressivism?",
                      "Jim Crow laws spread across the South during the Progressive Era with little national opposition",
                      [("Several states adopted the initiative and the referendum", "That shows progressive success in expanding democracy."),
                       ("Muckraking journalists exposed corporate abuses", "That shows progressive energy, not its limits."),
                       ("Congress created the Federal Reserve System", "That was a progressive economic reform.")],
                      "Segregation and disfranchisement deepened in these years while most white reformers looked away.", _Q7),
                 Item("Which constitutional change best reflects the progressive goal of making government answer to 'informed citizens'?",
                      "The direct election of senators",
                      [("The repeal of Prohibition", "That came in 1933, after the Progressive Era."),
                       ("The abolition of slavery", "That came in 1865."),
                       ("The limit of two terms for presidents", "That came in 1951.")],
                      "The Seventeenth Amendment (1913) took the choice of senators from state legislatures and gave it to voters.", _Q7)]},
    8: {"easy": [Item("According to the passage, what idea organized American foreign policy after 1945?",
                      "Containing Soviet power",
                      [("Avoiding all alliances", "The passage mentions permanent military alliances."),
                       ("Acquiring colonies overseas", "The passage does not describe that."),
                       ("Reducing the size of the military", "Defense budgets grew.")],
                      "The author says 'Soviet power had to be contained.'", _Q8)],
        "medium": [Item("Which program is an example of the 'economic aid to rebuild allies' mentioned in the passage?",
                        "The Marshall Plan",
                        [("The New Deal", "That was a domestic program of the 1930s."),
                         ("The Great Society", "That was a domestic program of the 1960s."),
                         ("The GI Bill", "That aided American veterans.")],
                        "Beginning in 1948 the United States sent billions of dollars to rebuild Western Europe.", _Q8)],
        "hard": [Item("Which development best illustrates the fears described in the passage's last sentence?",
                      "Senator Joseph McCarthy's accusations of communists in the government",
                      [("The launch of Sputnik", "That raised fears about Soviet technology, not about disloyal Americans."),
                       ("The Montgomery bus boycott", "That was a civil rights protest."),
                       ("The construction of interstate highways", "That was a public works program.")],
                      "The Second Red Scare brought loyalty investigations and unproven charges of subversion.", _Q8),
                 Item("Which event most seriously weakened public support for the policy described in the passage?",
                      "The Vietnam War",
                      [("The Berlin Airlift", "That was widely seen as a success."),
                       ("The formation of NATO", "That alliance had broad support."),
                       ("The Cuban Missile Crisis", "Its peaceful end strengthened confidence in American leadership.")],
                      "A long, costly war without victory led many Americans to question containment.", _Q8)]},
}

# which topic of each split period the first passage (SOURCES) belongs to
# A third set: a second passage for periods 1 and 9 and a third for periods 5 and 7.
_R1 = _p("Before 1492 there was no single 'Native America.' The peoples of the continent lived in very different ways "
         "because they lived in very different places. In the Southwest, the Pueblo irrigated maize in permanent "
         "towns. On the Great Plains and in the Great Basin, where farming was unreliable, bands moved with the "
         "seasons and the game. Along the Mississippi, maize supported cities; Cahokia, near present-day St. Louis, "
         "may have held more people around 1100 than any city in what became the United States would until the late "
         "1700s. Europeans who described 'the Indians' as one people were describing their own unfamiliarity.")
_R5 = _p("Reconstruction is often remembered as a failure, and by 1877 its enemies had indeed undone much of it. That "
         "judgment can hide how radical the attempt was. Within five years of the end of slavery, the Constitution "
         "had been amended to make the freedpeople citizens and to bar states from denying men the vote because of "
         "race; more than fifteen hundred Black men held public office in the South, from county sheriff to "
         "United States senator. No other society that abolished slavery in the nineteenth century went so far so quickly. The "
         "amendments survived the retreat, unenforced, and a later generation of lawyers would build the civil "
         "rights movement's case on them.")
_R7 = _p("The Second World War did what the New Deal had not: it ended the Depression. Federal spending during the "
         "war was many times what it had been in 1939, and unemployment, still above fourteen percent in 1940, all "
         "but disappeared. The mobilization changed who worked and where. Some six million women took jobs outside "
         "the home, many in factories; Black Americans left the rural South for war plants in Detroit, Los Angeles "
         "and Oakland, and pressed, with some success, for an end to discrimination in defense hiring. The same "
         "government that opened these doors confined more than a hundred thousand Japanese Americans in camps.")
_R9 = _p("The end of the Cold War did not bring the quiet many Americans expected. The Berlin Wall fell in 1989 and "
         "the Soviet Union dissolved two years later, leaving the United States without a rival of comparable "
         "power. In those same years American forces led a coalition that drove Iraq out of Kuwait. The decade that "
         "followed was one of arguments about what that power was for: intervention in Somalia and the Balkans, "
         "trade agreements such as NAFTA, an economy tied ever more closely to others. The attacks of September 11, "
         "2001, ended the argument for a time. They replaced it with wars in Afghanistan and Iraq, and with a new "
         "one at home, over how much liberty a government may trade for security.")

SOURCES_C = {
    1: {"easy": [Item("According to the passage, why did Native societies differ so much from one another?",
                      "They adapted to very different environments",
                      [("They spoke the same language", "The passage stresses difference, not a shared language."),
                       ("They had been separated by European settlement", "The passage describes the period before 1492."),
                       ("They all depended on hunting bison", "Only some Plains peoples did; others farmed maize.")],
                      "The author says they lived in different ways because they lived in different places.", _R1)],
        "medium": [Item("Which crop does the passage identify as the basis of settled life in the Southwest and along the Mississippi?",
                        "Maize",
                        [("Wheat", "Wheat came to the Americas with Europeans."),
                         ("Sugar", "Sugar was a plantation crop introduced after contact."),
                         ("Tobacco", "Tobacco became the Chesapeake's cash crop in the 1600s.")],
                        "The passage names maize for both the Pueblo towns and the Mississippian cities.", _R1)],
        "hard": [Item("Which evidence best supports the author's claim about Cahokia?",
                      "Large earthen mounds and the remains of dense housing near the Mississippi",
                      [("Spanish missions built among the Pueblo", "Those date from after European contact."),
                       ("Horses used by hunters on the Great Plains", "Horses arrived with the Spanish."),
                       ("Fur-trading posts along the St. Lawrence", "Those were French and came centuries later.")],
                      "Archaeological remains of a large settlement are direct evidence of a city.", _R1),
                 Item("The last sentence of the passage most directly challenges the idea that",
                      "Native Americans shared a single culture and way of life",
                      [("maize cultivation spread north from Mexico", "The passage does not dispute that."),
                       ("Europeans carried new diseases to the Americas", "Disease is not discussed."),
                       ("the Pueblo practiced irrigation", "The passage states that they did.")],
                      "Calling 'the Indians' one people is described as a sign of European unfamiliarity.", _R1)]},
    5: {"easy": [Item("What is the main point of the passage?",
                      "Reconstruction, though largely reversed, was a bold experiment with lasting constitutional results",
                      [("Reconstruction achieved nothing of importance", "The author calls the attempt radical and its amendments lasting."),
                       ("Reconstruction ended because its goals had been met", "The passage says its enemies undid much of it."),
                       ("Reconstruction was less ambitious than emancipation elsewhere", "The passage says no other society went so far so quickly.")],
                      "The author grants the reversal and insists on how far the attempt went.", _R5)],
        "medium": [Item("Which amendment barred states 'from denying men the vote because of race'?",
                        "The Fifteenth Amendment",
                        [("The Thirteenth Amendment", "That abolished slavery."),
                         ("The Fourteenth Amendment", "That defined citizenship and guaranteed equal protection."),
                         ("The Nineteenth Amendment", "That guaranteed women the vote in 1920.")],
                        "The Fifteenth Amendment, ratified in 1870, concerned voting and race.", _R5)],
        "hard": [Item("Which evidence best supports the claim that by 1877 Reconstruction's enemies 'had undone much of it'?",
                      "The withdrawal of the last federal troops from the South after a disputed election",
                      [("The creation of the Freedmen's Bureau", "That was an early Reconstruction measure."),
                       ("The ratification of the Fourteenth Amendment", "That was one of Reconstruction's achievements."),
                       ("The election of Black senators from Mississippi", "That shows Reconstruction at work.")],
                      "The Compromise of 1877 ended federal protection of Reconstruction governments.", _R5),
                 Item("The last sentence of the passage refers most directly to which later development?",
                      "Brown v. Board of Education, decided under the Fourteenth Amendment",
                      [("Plessy v. Ferguson", "That decision upheld segregation."),
                       ("The Dawes Act", "That concerned Native American land."),
                       ("The Social Security Act", "That created old-age pensions.")],
                      "Twentieth-century civil rights cases rested on the Reconstruction amendments.", _R5)]},
    7: {"easy": [Item("According to the passage, what ended the Great Depression?",
                      "Government spending on the war",
                      [("The first hundred days of the New Deal", "The passage says the war did what the New Deal had not."),
                       ("The stock market's recovery in 1930", "No such recovery is described."),
                       ("A sharp cut in federal spending", "Spending rose many times over.")],
                      "The first sentence credits the war, and the second points to federal spending.", _R7)],
        "medium": [Item("The pressure 'for an end to discrimination in defense hiring' led most directly to",
                        "an executive order banning discrimination in defense industries",
                        [("the Civil Rights Act of 1964", "That came more than twenty years later."),
                         ("the Wagner Act", "That 1935 law protected the right to organize unions."),
                         ("the GI Bill", "That gave benefits to returning veterans.")],
                        "In 1941 Franklin Roosevelt issued such an order after A. Philip Randolph threatened a march on Washington.", _R7)],
        "hard": [Item("Which evidence best supports the claim that mobilization 'changed who worked and where'?",
                      "The movement of Black southerners to industrial cities in the North and West",
                      [("The Japanese attack on Pearl Harbor", "That brought the United States into the war."),
                       ("The passage of the Social Security Act", "That was a New Deal law of 1935."),
                       ("The use of atomic bombs against Japan", "That ended the war.")],
                      "Wartime migration to defense plants changed both the workforce and its location.", _R7),
                 Item("The final sentence of the passage refers to a policy carried out under",
                      "Executive Order 9066",
                      [("the Lend-Lease Act", "That supplied arms to nations fighting the Axis."),
                       ("the Immigration Act of 1924", "That set national-origins quotas."),
                       ("the court-packing plan", "That was a 1937 proposal to enlarge the Supreme Court.")],
                      "The 1942 order led to the removal and confinement of Japanese Americans.", _R7)]},
    9: {"easy": [Item("According to the passage, what followed the end of the Cold War?",
                      "Debate over how the United States should use its power abroad",
                      [("A long period of quiet in foreign affairs", "The passage says the quiet many expected did not come."),
                       ("The rise of a new rival of equal strength", "The passage says there was no comparable rival."),
                       ("An end to American trade with other countries", "The passage describes closer economic ties.")],
                      "The decade is described as one of arguments about what American power was for.", _R9)],
        "medium": [Item("The 'new one at home' in the last sentence refers most directly to debate over",
                        "the USA PATRIOT Act and government surveillance",
                        [("the Americans with Disabilities Act", "That 1990 law barred discrimination."),
                         ("the welfare reform law of 1996", "That concerned aid to poor families."),
                         ("the Affordable Care Act", "That concerned health insurance.")],
                        "After 2001 Congress broadened surveillance powers, raising questions about liberty and security.", _R9)],
        "hard": [Item("Which evidence best supports the claim that the economy became 'tied ever more closely to others'?",
                      "The removal of most trade barriers among the United States, Canada and Mexico",
                      [("Sharp cuts in federal income tax rates in 1981", "That was domestic tax policy."),
                       ("Secret arms sales in the Iran–Contra affair", "That was a political scandal."),
                       ("Time limits on welfare benefits", "That was domestic social policy.")],
                      "NAFTA is the passage's own example of closer economic ties.", _R9),
                 Item("Which earlier development most resembles the debate described in the final sentence?",
                      "The Alien and Sedition Acts, passed amid fear of war with France",
                      [("The Homestead Act", "That offered western land to settlers."),
                       ("The Pure Food and Drug Act", "That regulated food and medicine."),
                       ("The Interstate Highway Act", "That funded a road network.")],
                      "In 1798, as after 2001, fear of a foreign threat led to limits on liberties at home.", _R9)]},
}
for _per, _tiers in SOURCES_C.items():
    for _d, _items in _tiers.items():
        SOURCES[_per][_d] = SOURCES[_per][_d] + _items

SOURCE_TOPIC = {2: "founding", 3: "independence", 4: "jacksonian", 5: "civil_war", 6: "industry_labor",
                7: "depression_war", 8: "rights_reform"}


def _sources(period, pools=None):
    pools = pools or SOURCES[period]

    def us_sources(rng, d):
        it = rng.choice(pools[d])
        return text(rng, it.prompt, it.right, list(it.wrong), sub="source_analysis", why=it.why, est=90,
                    tags=["apush", f"period_{period}", "source"], stim=it.stim, qtype="passage_reading")
    return us_sources


FAMILIES = {}
for _skill, _period, _title, _entries in topics():
    _first = _period not in SPLITS or _skill.endswith("_" + SOURCE_TOPIC[_period])
    _fns = _make(_period, _entries) + [_sources(_period, None if _first else SOURCES_B[_period])]
    FAMILIES[_skill] = {d: list(_fns) for d in ("easy", "medium", "hard")}

# One map of real places: the states in 1861, whose borders today's state outlines can give (map_figures.py says why
# no other period has a map yet).
from . import map_figures as _mf  # noqa: E402

# The map shares a place with the topic's first family, so that about one question in nine of the topic shows it.
mf_states_1861 = _mf.mixed("mf_states_1861", _mf.mf_union_1861, FAMILIES["apush_p5_civil_war"]["easy"][0])
for _d in ("easy", "medium", "hard"):
    FAMILIES["apush_p5_civil_war"][_d].append(mf_states_1861)
