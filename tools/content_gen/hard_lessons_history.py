"""Hard-tier teaching screens for AP U.S., World and European History: the chain of cause and effect in a
period, what gets confused with what, and one worked case (placing an undated source, testing a claim,
comparing two cases). A source line marked "Written for this lesson" is ours and imitates no real document.
Every date and claim is sourced in docs/fact-checks/v320-hl-social.md."""
from __future__ import annotations

from .hard_lessons import screen

US = {
    "apush_period_1": [
        screen(
            "Contact, conquest, then control",
            "Order questions get easier when you ask what each event needed. Columbus had to sail before anyone could "
            "divide the lands he reached. The Aztecs had to be defeated before Spaniards could argue over how to treat "
            "the conquered. Outposts in Florida and New Mexico came last.",
            ["1492 contact, 1494 Tordesillas, 1521 Aztec defeat, 1542 New Laws, 1550 Valladolid, 1565 St. Augustine.",
             "New Laws: a royal decree. Valladolid: a debate. Neither one ended forced labor.",
             "Encomienda: labor and tribute. Mission: conversion. Casta: rank by ancestry.",
             "Maize farming spread north from Mexico long before Europeans came."]),
        screen(
            "Worked example: the friar's question",
            "Written for this lesson, in the voice of a Spanish friar: “The wars are long over, and silver crosses the "
            "sea each year. Now I ask the king's learned men: by what right did we make war on people who had done "
            "Spain no harm?” Which development does this fit best?",
            ["“The wars are long over” sets the earliest date.",
             "Look at who is being asked: scholars, not soldiers or settlers."],
            "1. Date it. Conquest is finished and silver is flowing, so this is well after 1521.\n"
            "2. Find the issue: was the conquest just?\n"
            "3. Test the Treaty of Tordesillas (1494). It settled a quarrel between Spain and Portugal. Too early, "
            "and the wrong issue.\n"
            "4. Test the mission system. Missions tried to convert people. This writer is judging the wars.\n"
            "5. Test the Valladolid debate (1550). Scholars argued there over the right to conquer. It fits.\n"
            "6. Answer: Valladolid. Do not add “so conquest ended.” It did not."),
    ],
    "apush_p2_founding": [
        screen(
            "Who came, and what did they come for?",
            "A colony's laws follow from its purpose. Jamestown was a company looking for profit, so its rules reward "
            "anyone who brings workers. Plymouth and Massachusetts Bay were religious communities, so their documents "
            "speak of covenant and church. When a question quotes a law, ask which purpose it serves.",
            ["Virginia: Jamestown 1607, headrights 1618, House of Burgesses 1619.",
             "Plymouth: Separatists, Mayflower Compact, 1620. Massachusetts Bay: Puritans, 1630.",
             "Maryland Toleration Act (1649): for Christians who believed in the Trinity, not for all faiths.",
             "Navigation Acts (from 1651): passed to enrich England, not the colonies."]),
        screen(
            "Worked example: paid in acres",
            "Written for this lesson, as a planter's letter: “I paid the passage of six servants this spring, and I am "
            "owed three hundred acres for them. The leaf sells well, but two of the six are already dead of fever.” "
            "Which colony and which policy is this, and what did the policy lead to?",
            ["Do the arithmetic. It names the policy.",
             "“The leaf” is tobacco."],
            "1. 300 acres ÷ 6 people = 50 acres a head. That is the headright system.\n"
            "2. Tobacco and early death point to the Chesapeake, so Virginia.\n"
            "3. Reject Massachusetts Bay. It drew families into towns built around churches, not gangs of servants "
            "for an export crop.\n"
            "4. Who got the land? The person who paid the passage, not the servant. It is easy to reverse this.\n"
            "5. Answer: Virginia's headright system. Planters built large estates and kept wanting more bound labor."),
    ],
    "apush_p2_society": [
        screen(
            "Three uprisings, three different people",
            "Bacon's Rebellion, the Pueblo Revolt and the Stono Rebellion blur together. For each one, name who rose, "
            "whom they rose against, and what those in power did next. The last part is usually what a hard question "
            "asks for.",
            ["Bacon (1676): Virginia frontiersmen and servants. After it, planters relied more on enslaved Africans.",
             "Pueblo (1680): Native people drove out the Spanish, who later came back and eased their demands.",
             "Stono (1739): enslaved people in South Carolina. The answer was a stricter slave code.",
             "King Philip's War (1675): Native nations against the New England colonies."]),
        screen(
            "Worked example: a law made in fear",
            "Written for this lesson, as a colonial law: “No company of slaves shall go upon the roads without a "
            "ticket, nor shall any person teach them to write, that the late bloodshed be not repeated.” Which event "
            "most likely came shortly before it?",
            ["A law shows what its makers were afraid of.",
             "“Late” here means recent."],
            "1. The law limits enslaved people's travel, meetings and writing. Its makers fear an organized rising.\n"
            "2. “The late bloodshed” says that one has just happened.\n"
            "3. Test Bacon's Rebellion. Its leaders were free colonists, and its result was more slavery, not this "
            "kind of rule.\n"
            "4. Test King Philip's War. It was fought by Native nations in New England.\n"
            "5. Test Stono. Enslaved people rose in South Carolina in 1739, and a new code in 1740 limited travel, "
            "meetings and learning to write.\n"
            "6. Answer: the Stono Rebellion."),
    ],
    "apush_p3_independence": [
        screen(
            "Each act answered the last one",
            "From 1763 to 1776 each side reacted to the other, so the events form a chain. War debt led to taxes. Taxes "
            "led to boycotts. The Tea Party led to the Coercive Acts. Fighting began in 1775, and only after that did "
            "independence win wide support.",
            ["Stamp Act 1765, Boston Massacre 1770, Tea Party 1773, Coercive Acts 1774, Common Sense January 1776.",
             "“Our rights as English subjects” sounds like the 1760s. “A free and separate people” sounds like 1776.",
             "Proclamation of 1763: about western land. Stamp Act: about taxes.",
             "Saratoga (1777) brought France in. The Treaty of Paris (1783) ended the war."]),
        screen(
            "Worked example: loyal, but angry",
            "Written for this lesson, as a colonial petition: “We are the king's faithful subjects and want no other "
            "master. We ask only that we not be taxed by a Parliament in which we have no voice.” Which moment does it "
            "fit best: 1754, 1765 or July 1776?",
            ["Whom does the writer blame: the king or Parliament?",
             "Look for what the writer does not ask for."],
            "1. The complaint is a tax set by Parliament. That puts it after 1763, when Britain began to look for "
            "money to pay its war debt.\n"
            "2. So 1754 is out. The war that caused the debt was only starting.\n"
            "3. The writer is still loyal and asks for a change, not a break. So July 1776 is out. By then the "
            "Declaration had ended loyalty to the king.\n"
            "4. In 1765 the Stamp Act Congress made this case: no taxation without representation.\n"
            "5. Answer: 1765. Anger at Britain is not yet a demand for independence."),
    ],
    "apush_p3_republic": [
        screen(
            "Every fix answers a failure",
            "Read the 1780s and 1790s as problem and answer. The Articles gave Congress no power to tax. Shays' "
            "Rebellion made that weakness look dangerous. The Constitution added power, and its critics demanded a "
            "Bill of Rights. Then people fought over how far the new power reached.",
            ["Articles 1781, Shays 1786, Convention 1787, Bill of Rights 1791, Whiskey Rebellion 1794.",
             "The Northwest Ordinance (1787) was passed under the Articles, before the new government began.",
             "The Alien and Sedition Acts (1798) were answered by the Virginia and Kentucky Resolutions.",
             "Federalists wanted a strong national government. Anti-Federalists wanted limits in writing."]),
        screen(
            "Worked example: two farmers' uprisings",
            "Two uprisings by farmers short of money. In the first, farmers in Massachusetts close courts to stop the "
            "seizure of farms. In the second, farmers in western Pennsylvania resist a tax, and President Washington "
            "answers with some thirteen thousand militia. What does the difference show?",
            ["Name each uprising and the government of its time.",
             "Compare the responses, not only the causes."],
            "1. First: courts closed over debt, 1786. That is Shays' Rebellion, under the Articles.\n"
            "2. Second: a federal tax on whiskey, 1794. That is the Whiskey Rebellion, under the Constitution.\n"
            "3. The causes are alike: farmers, money, distant leaders.\n"
            "4. The responses are not. The first frightened leaders into seeking a stronger government. The second was put down by one.\n"
            "5. Reject “both show a weak national government.” That fits only the first.\n"
            "6. Answer: the Constitution gave the nation power to enforce its laws."),
    ],
    "apush_p4_early_republic": [
        screen(
            "Three threads: Court, sea and land",
            "From 1800 to 1823, sort events into threads before you order them. In the first, the Supreme Court makes the national government stronger. In the second, Britain and France interfere with American trade until war comes. In the third, new land in the West raises the question of slavery.",
            ["Court: Marbury (1803), judicial review. McCulloch (1819), federal law over state taxes.",
             "Trade: Embargo Act (1807), then the War of 1812, then the Hartford Convention (1814).",
             "West: Louisiana Purchase (1803), then the Missouri Compromise (1820).",
             "Monroe Doctrine (1823): a warning to Europe, not an alliance with Latin America."]),
        screen(
            "Worked example: bare masts",
            "Written for this lesson, as a letter from a Boston merchant: “The harbor is full of ships with bare masts, "
            "and the sailors beg in the street. No enemy did this to us. Our own Congress did.” Which event does it "
            "describe?",
            ["Whom does the writer blame? Start from that clue.",
             "Place matters: New England lived by trade."],
            "1. The ships are idle and trade has stopped.\n"
            "2. The cause is a law made at home, not an attack: “Our own Congress did.”\n"
            "3. Test the War of 1812. Trade suffered then too, but an enemy would get the blame. Tempting, and "
            "wrong.\n"
            "4. Test the Hartford Convention. That was a meeting of angry New Englanders, not a cause of idle ships.\n"
            "5. Test the Embargo Act of 1807. It barred American ships from leaving their ports. It fits.\n"
            "6. Answer: the Embargo Act. It was aimed at Britain and France, and it hurt American ports."),
    ],
    "apush_p4_jacksonian": [
        screen(
            "Jackson was not simply for states' rights",
            "Jackson vetoed a national bank and also threatened to use force against a state. If you give him one label, "
            "one of those facts will break it. Ask of each event: whose side did he take, and did national power "
            "grow or shrink?",
            ["Bank War (1832): a veto, defended as help for ordinary people against the rich.",
             "Nullification (1832): South Carolina voids a tariff, and Jackson defends federal law.",
             "Removal Act (1830), then the Trail of Tears (1838): the army forces Native nations west.",
             "Second Great Awakening: revivals that fed temperance, abolition and women's rights."]),
        screen(
            "Worked example: test the word “always”",
            "A student writes, “Andrew Jackson always wanted the national government to do less.” Three events could be "
            "used to test the claim: the veto of the national bank, the Nullification Crisis and the Indian Removal "
            "Act. Which one challenges it most directly?",
            ["“Always” can be broken by one clear exception.",
             "Sort the events: supports the claim, or weakens it."],
            "1. The bank veto (1832) closed off a national institution. It supports the claim.\n"
            "2. The Removal Act (1830) used national power against Native nations. It weakens the claim.\n"
            "3. In the Nullification Crisis a state said that it could cancel a federal law. Jackson was ready to use "
            "force to uphold the law.\n"
            "4. That is the most direct test: the quarrel was over whether nation or state had the last word.\n"
            "5. Reject the bank veto. It is well known, but it agrees with the student.\n"
            "6. Answer: the Nullification Crisis."),
    ],
    "apush_p5_sectional_crisis": [
        screen(
            "One question, asked again and again",
            "After 1846 the fight in Congress was mostly over whether slavery could spread west, and who had the right "
            "to decide. Each answer named a different judge: Congress, the settlers or the Supreme Court. Learn the "
            "three answers and most of this period falls into place.",
            ["Congress may ban it: Wilmot Proviso (1846, never passed).",
             "Settlers vote on it: Kansas–Nebraska Act (1854). It repealed the Missouri Compromise line.",
             "No one may ban it in a territory: Dred Scott decision (1857).",
             "Texas 1845, war with Mexico 1846, Compromise of 1850, John Brown 1859, Lincoln elected 1860."]),
        screen(
            "Worked example: not one new acre",
            "Written for this lesson, as an Ohio farmer's letter in the 1850s: “I would not touch slavery where the "
            "law has it now. But not one new acre of the West. That land is for my sons to work with their own hands.” "
            "Whose position is this?",
            ["He says two things. The right answer must fit both.",
             "Opposing slavery's spread is not the same as opposing slavery everywhere."],
            "1. Part one: leave slavery alone where it already exists.\n"
            "2. Part two: keep it out of new land, for the sake of free workers.\n"
            "3. Test Garrison and The Liberator. They demanded an immediate end everywhere. Part one rules them "
            "out.\n"
            "4. Test Stephen Douglas. He would let settlers vote slavery in. Part two rules him out.\n"
            "5. Test the Republican Party. It formed after the Kansas–Nebraska Act to stop the spread of slavery. "
            "Both parts fit.\n"
            "6. Answer: the Republicans. Calling them abolitionists goes too far."),
    ],
    "apush_p5_civil_war": [
        screen(
            "Three amendments, three jobs",
            "Date a wartime source by its aim. At first the Union fought to restore the nation. From January 1863 it "
            "also fought to end slavery. After the war, each new amendment closed a gap that the one before had left "
            "open.",
            ["13th (1865): ends slavery. 14th (1868): citizenship, equal protection. 15th (1870): race and the vote.",
             "Black Codes (1865) came after the 13th and help to explain the 14th.",
             "Seven states left before Fort Sumter (April 1861). Four more left after it.",
             "The Compromise of 1877 marks the end of Reconstruction."]),
        screen(
            "Worked example: free by which law?",
            "Kentucky was a slave state that stayed in the Union. Suppose that a woman was still held in slavery on a "
            "Kentucky farm in January 1865, two years after the Emancipation Proclamation. Which act finally made her "
            "free by law?",
            ["Read the reach of each document: where did it apply?",
             "Kentucky was not in rebellion."],
            "1. The Emancipation Proclamation (1863) applied to areas in rebellion. Kentucky was not one, so it did "
            "not free her. This is the tempting answer.\n"
            "2. The Fourteenth Amendment (1868) made people like her citizens. By then slavery had already ended.\n"
            "3. The Thirteenth Amendment abolished slavery everywhere in the country. It was ratified in December "
            "1865.\n"
            "4. Answer: the Thirteenth Amendment.\n"
            "5. The lesson for other questions: the Proclamation was a war measure with a limited map. The amendment "
            "had no such limit."),
    ],
    "apush_p6_industry_labor": [
        screen(
            "How did each strike end?",
            "The great strikes are told apart by their industry, their cause and who ended them. What they share is the "
            "larger point: government force usually helped the owners. Laws to control big business came in the same "
            "years, but they were weak at first.",
            ["Railroad strike (1877): pay cuts. It spread across the country, and troops were sent.",
             "Homestead (1892): Carnegie's steel plant. Pinkerton guards, then state militia.",
             "Pullman (1894): pay cut in a company town. A federal injunction and troops.",
             "Interstate Commerce Act (1887): railroad rates. Sherman Act (1890): trusts."]),
        screen(
            "Worked example: the landlord is the boss",
            "Written for this lesson, in the voice of a worker: “They have cut my pay again, but the rent on this house "
            "is not a cent lower. How could it be? The man who pays me owns the house.” Which strike does this explain, "
            "and how did that strike end?",
            ["Pay cuts happened before many strikes, so they cannot decide it.",
             "What is unusual here? One owner is both employer and landlord."],
            "1. The common clue is the pay cut. It fits 1877, Homestead and Pullman.\n"
            "2. The rare clue is the rent. The company owns the workers' homes.\n"
            "3. That is Pullman, Illinois, a company town. In the depression of 1893 the firm cut wages and kept the "
            "rents high.\n"
            "4. Reject Homestead. That fight was over a union contract at a steel plant.\n"
            "5. The railway union refused to handle Pullman cars. The federal government answered with a court order "
            "and troops.\n"
            "6. Answer: Pullman, 1894, broken by federal power."),
    ],
    "apush_p6_politics_reform": [
        screen(
            "Match the grievance to the group",
            "Many groups were angry between 1865 and 1898, and they wanted different things. Find the complaint first: "
            "prices, wages, jobs handed out by politicians, or newcomers. Then match it to the group and to the law or "
            "platform that answered it.",
            ["Farmers in debt: Populists, Omaha Platform (1892). Railroads, silver, an income tax.",
             "Government jobs as rewards: Pendleton Act (1883), after a job seeker killed President Garfield.",
             "Hostility to Chinese workers in the West: Chinese Exclusion Act (1882).",
             "Segregation: Plessy v. Ferguson (1896) approved it, and it took until 1954 to undo that for schools."]),
        screen(
            "Worked example: wheat at half price",
            "Written for this lesson, in the voice of a Kansas farmer: “Wheat brings half of what it did, and I still "
            "owe the bank every dollar. Let the people own the railroads. Let silver be coined as freely as gold.” "
            "Which group is speaking, and why would silver help him?",
            ["Two demands are named: railroads and silver.",
             "Think about what more money in use does to prices and to old debts."],
            "1. Falling crop prices, debt and railroads are farmers' complaints.\n"
            "2. Public ownership of railroads and free silver were both in the Omaha Platform of 1892.\n"
            "3. Why silver? More money in use would tend to raise prices. His wheat would bring more, and his debt "
            "would stay the same number of dollars.\n"
            "4. Reject the American Federation of Labor. It sought better wages and shorter hours for skilled "
            "workers.\n"
            "5. Answer: the Populists. Bankers, who were owed money, preferred gold for the same reason."),
    ],
    "apush_p7_progressive_era": [
        screen(
            "Reform, war, reaction",
            "Three moods follow one another. Before 1917, reformers used law to fix industry and politics. In 1917 and "
            "1918 the nation was at war. Afterward came fear of radicals and newcomers, and a retreat from Europe. Place "
            "a source by its mood, then confirm it with one fact.",
            ["Reform: Pure Food and Drug Act (1906), Triangle fire (1911), Federal Reserve (1913).",
             "War: submarine attacks and the Zimmermann Telegram bring the United States in (1917).",
             "Reaction: Senate rejects the Treaty of Versailles (1919), immigration quotas (1924), Scopes trial (1925).",
             "The Nineteenth Amendment (1920) came out of decades of organizing, not from the war alone."]),
        screen(
            "Worked example: one change to the treaty",
            "Written for this lesson, in the voice of a senator in 1919: “I could vote for this treaty tomorrow with "
            "one change. No foreign council may send our sons to war. Only Congress may do that.” Why does this senator "
            "hold back?",
            ["He would accept most of the treaty. Do not call him an enemy of all of it.",
             "Which part of the treaty set up a council of nations?"],
            "1. Find the objection: a body outside the country might commit American troops.\n"
            "2. That body is the League of Nations, created by the treaty. Article X, on defending members, was the "
            "sore point.\n"
            "3. Reject “he wanted Germany punished more.” Germany is not mentioned.\n"
            "4. Reject “he opposed the treaty on all grounds.” Some senators, the Irreconcilables, did. This one would "
            "sign with a change, so he is a Reservationist.\n"
            "5. Answer: he fears that the League could take the power to go to war away from Congress."),
    ],
    "apush_p7_depression_war": [
        screen(
            "First relief, then lasting reform, then war",
            "Split the New Deal in two. The first burst in 1933 tried to stop the collapse: banks, relief and jobs. The "
            "laws of 1935 were built to last. Then watch the road to war. American help for Britain came before Pearl Harbor, not after it.",
            ["1933: first hundred days. 1935: Social Security and the Wagner Act. 1937: court plan fails.",
             "1941: Lend-Lease in March, Pearl Harbor in December.",
             "1942: Executive Order 9066 removes Japanese Americans from the West Coast.",
             "1944: GI Bill, passed before the war ended to prepare for the veterans' return."]),
        screen(
            "Worked example: did the New Deal work?",
            "Data from the 1930s: unemployment fell from about 25% at its worst to about 14% early in 1937. Roosevelt "
            "then cut federal spending, and unemployment soon rose by about 5 points. A student writes, “The New Deal "
            "ended the Depression.” What do the numbers support?",
            ["“Ended” is a strong word. Does 14% fit it?",
             "The numbers show timing. Causes are still argued over."],
            "1. Test “ended.” At 14%, about one worker in seven had no job. That is better, not over.\n"
            "2. Then add 5 points: 14 + 5 = 19%. Part of the gain was lost.\n"
            "3. So the claim goes too far. Unemployment fell by 25 − 14 = 11 points, and then rose.\n"
            "4. Reject the opposite claim, “the New Deal did nothing.” An 11-point fall came while it was running.\n"
            "5. Be careful with cause. Historians still debate why the slump of 1937 happened.\n"
            "6. Answer: large improvement, but no full recovery by 1937."),
    ],
    "apush_p8_cold_war": [
        screen(
            "Contain first, then ask at what cost",
            "The thread is containment: stop communism from spreading. In the 1940s it means money and alliances. In "
            "Korea and Vietnam it means troops. By 1968 many Americans doubted the price. To place an event, ask which "
            "tool is being used and how much trust the public still has.",
            ["Truman Doctrine (1947): aid to Greece and Turkey. Marshall Plan (1948): rebuild western Europe.",
             "Korea (1950): war to hold a line. Sputnik (1957): science spending. Cuba (1962): missiles withdrawn.",
             "Gulf of Tonkin Resolution (1964): Congress gives Johnson wide power to use force in Vietnam.",
             "Tet (1968): the attacks were beaten back, yet support for the war fell."]),
        screen(
            "Worked example: we held the city",
            "Written for this lesson, in the voice of a war reporter: “Our troops took back every street. The enemy lost "
            "far more men than we did. And still I cannot tell my readers that this war is nearly won.” Which event is "
            "he most likely describing, and what was its effect?",
            ["Two facts pull in opposite directions: a battle won, and faith lost.",
             "Doubt about winning belongs to the middle of a war, not its start."],
            "1. The fighting is inside cities, and the attackers were driven out.\n"
            "2. The writer's hope has fallen all the same.\n"
            "3. Test the Gulf of Tonkin (1964). That was an incident at sea, before the large American war.\n"
            "4. Test the Tet Offensive (1968). Nearly one hundred cities and towns were attacked and retaken.\n"
            "5. Reject “public support rose, because the attack failed.” Officials had been saying that victory was "
            "near, and Tet made that hard to believe.\n"
            "6. Answer: Tet. Support for the war declined."),
    ],
    "apush_p8_rights_reform": [
        screen(
            "Court, streets, Congress",
            "The movement worked through three channels, often in this order: a court ruling, protest to make it real, "
            "then a law. When a question gives a problem, ask which kind of place it happened in. Schools, buses, lunch "
            "counters and voting offices each had their own remedy.",
            ["Brown (1954): schools. Montgomery boycott (1955): buses. Little Rock (1957): troops enforce Brown.",
             "Civil Rights Act (1964): public places and jobs. Voting Rights Act (1965): registration and elections.",
             "The March on Washington (1963) came before the 1964 act. Selma came just before the 1965 act.",
             "Other laws of 1965: Medicare, and an end to national-origins immigration quotas."]),
        screen(
            "Worked example: explain this page",
            "Written for this lesson, in the voice of a Black Alabama teacher: “The clerk handed me a page of the state "
            "constitution and told me to explain it. The white man ahead of me was asked only to sign his name.” Which "
            "federal law was aimed most directly at this?",
            ["Where is the teacher? At a registration office, trying to get on the voting rolls.",
             "Ask what was missing: a right on paper, or a way to enforce it."],
            "1. The problem is a literacy test used unfairly to keep Black people from registering.\n"
            "2. Test the Fifteenth Amendment. It already barred race as a reason to deny the vote. Tempting, but it "
            "had not stopped this.\n"
            "3. Test the Civil Rights Act of 1964. It is best known for public places and jobs.\n"
            "4. Test the Voting Rights Act of 1965. It suspended literacy tests and sent federal officials to oversee "
            "registration.\n"
            "5. Answer: the Voting Rights Act of 1965. The right existed. The act supplied enforcement."),
    ],
    "apush_period_9": [
        screen(
            "Same words, different decade",
            "This period repeats its themes, so a source on taxes, Iraq or trade may fit more than one president. Use the "
            "detail that belongs to only one of them: a goal, a partner, a year. Two wars with Iraq and two debates over "
            "welfare and health care are the usual traps.",
            ["1991: a broad coalition drives Iraq out of Kuwait. 2003: a U.S.-led invasion topples Saddam Hussein.",
             "Tax cuts (1981), then larger deficits as military spending rose.",
             "Berlin Wall opens (1989). NAFTA takes effect (1994). Welfare limits (1996).",
             "September 11 and the PATRIOT Act (2001). Financial crisis (2008). Affordable Care Act (2010)."]),
        screen(
            "Worked example: which war with Iraq?",
            "Written for this lesson, in a soldier's letter: “They told us that the hard part was over when his statue "
            "came down. That was eighteen months ago. We are still in Baghdad, and the roads get worse each week.” Which "
            "conflict is this?",
            ["Both wars were fought against Saddam Hussein's Iraq, so his name cannot decide.",
             "Where are the troops, and how long have they stayed?"],
            "1. Troops hold Baghdad, and the statue of the ruler has come down. His government is gone.\n"
            "2. Test the Persian Gulf War of 1991. Its goal was to free Kuwait. Saddam Hussein stayed in power. No "
            "match.\n"
            "3. Test the invasion of 2003. American troops took Baghdad, and statues of Saddam were pulled down.\n"
            "4. Check the timing. Quick success, then long fighting: the years after 2003.\n"
            "5. Reject the war in Afghanistan. It began after September 11, 2001, but Baghdad is in Iraq.\n"
            "6. Answer: the war that began in 2003."),
    ],
}

WORLD = {
    "wh_tapestry": [
        screen(
            "How did the state get what it needed?",
            "Every state between 1200 and 1450 needed food, soldiers and obedience. They got them in different ways, "
            "and the method is usually the clue. Ask who collected for the ruler, and whether people paid in goods, in "
            "work or in service.",
            ["Song China: officials picked by examination, paper money, fast-ripening rice.",
             "Aztecs: tribute in goods from conquered peoples. Inca: days of labor, called mit'a.",
             "Mali: gold and salt trade, with Islam at court. Delhi: Muslim rulers, mostly Hindu subjects.",
             "Feudal Europe: land in return for service, so power stayed local."]),
        screen(
            "Worked example: how many days?",
            "Written for this lesson, in the voice of a farmer: “The ruler's officer did not ask for cloth or gold. He "
            "asked how many days my sons would give to the new road, and the storehouse fed them while they worked.” "
            "Which state is this most likely to be?",
            ["What is being taken: goods, money or time?",
             "Roads and storehouses across mountains are a second clue."],
            "1. The state wants labor. The writer even rules out goods: “did not ask for cloth or gold.”\n"
            "2. Test the Aztec Empire. It also ruled conquered peoples, so it tempts. But it is known for tribute in goods such as cloth and food.\n"
            "3. Test feudal Europe. Lords took labor too, but on their own estates, not for an empire's roads.\n"
            "4. Test the Inca Empire. Subjects owed labor on roads, bridges and buildings, and food was kept in "
            "storehouses. It fits.\n"
            "5. Answer: the Inca Empire and its mit'a labor."),
    ],
    "wh_exchange": [
        screen(
            "Three routes, three engines",
            "Each trade network ran on something: a wind, an animal, an empire. A source seldom names its route, but it "
            "will mention the engine. Then look at what traveled along with the goods, because religions, tools and "
            "disease used the same roads.",
            ["Silk Roads: caravans across Asia, safer while the Mongols held the route.",
             "Indian Ocean: monsoon winds, bulk goods, and merchants who settled in foreign ports.",
             "Sahara: camels, gold and salt, and Islam moving into West Africa.",
             "The Black Death reached Europe by 1347 along the routes that trade had opened."]),
        screen(
            "Worked example: waiting for the wind",
            "Written for this lesson, in the voice of a merchant: “We came in with the summer wind and must wait months "
            "for it to turn. Some of us have married in this port, and our children speak both languages.” Which network "
            "is this, and what lasting effect does it show?",
            ["The wind blows one way for part of the year, then the other.",
             "The second sentence is about people, not goods."],
            "1. A wind that turns with the season is the monsoon, so this is the Indian Ocean.\n"
            "2. Reject the Silk Roads and the Sahara. Caravans did not wait for a wind to change.\n"
            "3. Reject the Atlantic. Regular crossings there began after 1492.\n"
            "4. Now the effect. Merchants had to stay for months, so they married locally and formed settled "
            "communities.\n"
            "5. Those communities (diasporas) carried languages and faiths with them. Islam spread this way in "
            "Southeast Asia.\n"
            "6. Answer: the Indian Ocean network, and merchant diasporas."),
    ],
    "wh_empires": [
        screen(
            "Same guns, different glue",
            "The land empires of 1450 to 1750 often conquered in the same way, with gunpowder. Questions ask how they "
            "ruled afterward. Look for three things: who ruled, whom they ruled, and which group did the daily work of "
            "collecting taxes and keeping order.",
            ["Ottomans: took Constantinople in 1453. Sunni. Used the devshirme for soldiers and officials.",
             "Safavids, from 1501: Shia Islam by order of the state. Rivals of the Ottomans.",
             "Mughals, from 1526: Muslim rulers, mostly Hindu subjects, zamindars collecting taxes.",
             "Qing, 1644: Manchu rulers over China. Tokugawa, 1603: a shogun over the regional lords."]),
        screen(
            "Worked example: taken at nine",
            "Written for this lesson: “I was born in a Christian village and taken at nine. Now I have a house, a horse "
            "and a command, and my own father bows to me. All of it comes from the sultan, and he can take it back.” "
            "What did the sultan gain from this system?",
            ["Name the system first, then ask what problem it solved for the ruler.",
             "The last sentence is the key: he owes everything to one man."],
            "1. A Christian boy is taken by the state, trained and raised to command. That is the Ottoman devshirme.\n"
            "2. Reject the zamindars. They were local landholders in Mughal India, with roots of their own.\n"
            "3. Reject “it shows that birth decided rank.” His birth was humble, and his rank is high.\n"
            "4. What did the sultan fear? Great families whose power did not depend on him.\n"
            "5. A man cut off from his family has no other master. His loyalty is safe.\n"
            "6. Answer: soldiers and officials who depended on the sultan alone."),
    ],
    "wh_belief": [
        screen(
            "To include, or to force?",
            "Rulers of this period used religion to hold a state together, in two opposite ways. Some made room for the "
            "faiths of their subjects. Others demanded one faith. In a comparison, look for the shared aim behind the "
            "different methods.",
            ["Akbar: ended the tax on non-Muslims and gave Hindus high office.",
             "Ismail: made Shia Islam the faith of the Safavid state. War with the Sunni Ottomans followed.",
             "Council of Trent (from 1545): ended abuses but kept Catholic doctrine. It was not a compromise.",
             "Divine right: a king answers to God, so not to nobles. A theory of power, not a new church."]),
        screen(
            "Worked example: Akbar and Louis XIV",
            "Akbar, the Muslim emperor of a mostly Hindu India, ended a special tax on non-Muslims. Louis XIV of France "
            "took away the legal protection of Protestants in 1685. What did the two rulers have in common, and what "
            "was different?",
            ["The methods are easy to see. The aim takes one more step.",
             "Compare: who were the religious minority and the majority in each state?"],
            "1. Methods: one gave a protection, the other removed one. Opposites.\n"
            "2. Akbar belonged to the minority faith and needed Hindu support.\n"
            "3. Louis wanted no minority outside the king's faith.\n"
            "4. The shared aim: a realm more firmly under one ruler.\n"
            "5. Reject “both believed in religious freedom.” Only one policy even points that way.\n"
            "6. The results differed too. Hindus served in Akbar's government. Many French Protestants left France.\n"
            "7. Answer: same goal, central power. Opposite means."),
    ],
    "wh_exploration": [
        screen(
            "Posts at sea, or land and labor?",
            "Portugal and Spain are often swapped. In Asia, Portugal mostly held ports and tried to control sea lanes. "
            "Spain conquered land empires in the Americas and lived on Native labor and silver. Ask of any source: is the "
            "wealth coming from trade or from rule?",
            ["Portugal: da Gama reaches India (1498). Trading posts around the Indian Ocean.",
             "Spain: Aztecs defeated (1521), Inca ruler seized (1532), silver mined at Potosí (from 1545).",
             "Treaty of Tordesillas (1494): why Brazil became Portuguese.",
             "Columbian Exchange: crops, animals and germs. Disease killed more Native people than guns did."]),
        screen(
            "Worked example: follow the silver coin",
            "Written for this lesson, in the voice of a merchant from China: “I sell silk at Manila and take nothing but silver. Why take anything else? At home the tax collector will not.” Where was most of this silver "
            "mined, and what does the scene show?",
            ["Trace the coin backward: Manila, then across an ocean, then a mine.",
             "Two needs meet here: Spanish wish for silk, Chinese need for silver."],
            "1. Manila was a Spanish base, reached by galleons from Mexico.\n"
            "2. The galleons carried silver from mines in Spanish America, such as Potosí.\n"
            "3. Why did China want it? Ming taxes had come to be paid in silver.\n"
            "4. Reject “Spain mined it in the Philippines.” The islands were the meeting point, not the source.\n"
            "5. Reject “China was forced to sell.” The merchant sets the terms.\n"
            "6. Answer: Spanish America. The Americas, Asia and Europe were now tied together by trade, and Chinese "
            "demand helped to drive it."),
    ],
    "wh_colonial": [
        screen(
            "Which kind of unfree labor?",
            "Coerced labor took several forms in the colonies, and wrong answers trade one for another. Ask who was "
            "forced to work, for how long, and whether the person was owned. Then ask how people pushed back: by revolt, "
            "by flight or by keeping their own ways.",
            ["Encomienda: a settler is granted the labor and tribute of a Native community.",
             "Plantation slavery: people owned as property, and their children too.",
             "Indenture: a contract to work for a set number of years.",
             "Dutch (1602) and English (1600) East India Companies: private investors with some powers of a state."]),
        screen(
            "Worked example: a paper to sign",
            "Written for this lesson, in the voice of a man in Jamaica: “We left the cane by night and built in the "
            "mountains. Twice the governor's soldiers climbed up for us, and twice they went home fewer. The third time "
            "they came with a paper to sign.” Who are these people?",
            ["“The cane” is sugar, so they left a plantation.",
             "What does it mean that the governor now offers a paper?"],
            "1. They escaped from slavery on sugar estates and live apart in the hills. That is a Maroon community.\n"
            "2. The soldiers failed twice, so the colony changes its method: a treaty.\n"
            "3. Test the Haitian Revolution. There the enslaved ended slavery and founded a country. Here the colony "
            "goes on.\n"
            "4. Test the Pueblo Revolt (1680). That was Native people in New Mexico, not sugar workers.\n"
            "5. Answer: Maroons. In 1739 Jamaica's government did sign treaties with them. One term asked them to "
            "return later runaways."),
    ],
    "wh_revolutions": [
        screen(
            "Who led, and who was left out?",
            "The Atlantic revolutions borrowed the same words: rights, liberty, the people. They meant different groups by "
            "“the people.” For each one, name who led it, what they wanted to keep, and who was still unfree when it "
            "was over.",
            ["United States, 1776: colonists break from Britain. Slavery continues.",
             "France, 1789: an attack on royal power and privilege at home, not a break from an empire.",
             "Haiti, from 1791: enslaved people rise, end slavery and win independence.",
             "Spanish America, from 1810: creoles lead. Italy (1861) and Germany (1871): states joined together."]),
        screen(
            "Worked example: just off the boat",
            "Written for this lesson: “We were born in this valley and own half of it. Yet every high office goes to a man "
            "just off the boat from Spain. Let us govern ourselves. As for the men who work my mines, let that stay as it "
            "is.” Who is speaking, and which revolution does he belong to?",
            ["Find the grievance: birthplace, not poverty.",
             "The last sentence tells you what he does not want to change."],
            "1. Born in America, rich, and shut out of office by men from Spain: he is a creole.\n"
            "2. His complaint matches the movements that Bolívar and others led from 1810.\n"
            "3. Test Haiti. There the enslaved led and slavery ended. This man wants his workers kept in their place. "
            "Reject.\n"
            "4. Test France. The quarrel there was with a king at home, not rule from overseas. Reject.\n"
            "5. Answer: a creole of Spanish America. The source also shows a limit: new rulers did not have to mean freedom for those who did the labor."),
    ],
    "wh_industrial": [
        screen(
            "Borrow the machines, or change the state?",
            "Many states outside western Europe met industrial power as a threat. Some bought machines and left the old "
            "order alone. Japan also changed its government, army and schools. When a question compares reforms, ask how "
            "deep the change went and who resisted it.",
            ["Britain first: coal, iron, cotton, steam. Later wave: steel, chemicals, electricity.",
             "Self-Strengthening in China (from 1861): Western arms, Confucian values kept.",
             "Meiji Japan (1868): lords' power ended, then rapid industrialization.",
             "Tanzimat (1839): Ottoman laws, army and schools recast on European models."]),
        screen(
            "Worked example: two states buy cannon",
            "State A builds a modern arsenal and shipyard but keeps the old values and the old ruling group. State B ends "
            "the rule of its regional lords, builds a national army and schools, and then builds factories. Both had been "
            "threatened by Western navies. Which is China, which is Japan, and why does it matter?",
            ["Both bought weapons, so weapons cannot separate them.",
             "Look at what happens to the people who were already in charge."],
            "1. State A keeps the old order: China's Self-Strengthening Movement.\n"
            "2. State B removes the lords and rebuilds the state: Japan after the Meiji Restoration.\n"
            "3. Reject “China refused all Western technology.” It built arsenals and shipyards.\n"
            "4. Reject “only Japan was threatened.” Both were. China had just lost the Opium Wars.\n"
            "5. Why it matters: by the 1890s Japan had grown strong enough to defeat China in a war.\n"
            "6. Answer: A is China, B is Japan. The depth of the reform, not the wish for arms, sets them apart."),
    ],
    "wh_imperialism": [
        screen(
            "Who ruled, and through whom?",
            "European control came in several forms. A company, a king, a government or a trade treaty could stand behind "
            "it. Read a source for the person who gives the orders and for what is being taken. That usually names the "
            "place.",
            ["India: ruled by a company until the rebellion of 1857, then directly by the British government.",
             "Congo Free State (1885): the private property of King Leopold II. Rubber by force.",
             "China after the First Opium War (1839): forced to open ports, but not made a colony.",
             "Berlin Conference (1884): rules for claims in Africa, with no Africans present."]),
        screen(
            "Worked example: the short basket",
            "Written for this lesson, in the voice of a villager: “They say that our river belongs to a king who has "
            "never seen it. His agent weighs the rubber we bring. For a short basket, they burn a house.” Where is this, "
            "and what makes the case unusual even for its time?",
            ["Two clues name the place: rubber, and a king as owner.",
             "Unusual compared with what? With colonies run by governments."],
            "1. Rubber collected under threat of violence, and land that belongs to a king in person.\n"
            "2. That is the Congo Free State under Leopold II of Belgium.\n"
            "3. Reject British India. A government ruled it in the monarch's name. The monarch did not own it.\n"
            "4. Reject Ethiopia. It defeated Italy at Adwa in 1896 and stayed independent.\n"
            "5. What is unusual: no parliament stood behind the orders. One man owned the state.\n"
            "6. Answer: the Congo. Belgium took it over from him in 1908, after an outcry abroad."),
    ],
    "wh_responses": [
        screen(
            "Fight, trust in a prophecy, or leave",
            "People answered foreign power and economic change in three broad ways: armed revolt, religious movements "
            "that promised to restore the old life, and migration. Many events mix the first two, so ask against whom "
            "the anger was aimed.",
            ["Taiping (from 1850): against the Qing, led by a man who claimed to be the brother of Jesus.",
             "Boxers (1900): against foreigners and Chinese Christians, with support from the Qing court.",
             "Xhosa cattle killing (1856) and Ghost Dance (1890): prophecies of renewal, then disaster.",
             "After slavery ended, contract workers from India and China filled plantations overseas."]),
        screen(
            "Worked example: tear up the rails",
            "Written for this lesson, as a poster on a wall in northern China: “Tear up the rails. Cut the wires. The "
            "foreign teaching has angered heaven, and that is why no rain falls. Protect the dynasty!” Which movement is "
            "this, and how do you know that it is not the Taiping?",
            ["Both movements were Chinese and violent, so neither fact decides.",
             "Check two things: the attitude to Christianity and the attitude to the Qing."],
            "1. The targets are railways, telegraph wires and “the foreign teaching,” Christianity.\n"
            "2. The last line supports the dynasty.\n"
            "3. Test the Taiping. Their leader preached a form of Christianity and tried to bring down the Qing. Both "
            "points are the wrong way around.\n"
            "4. Test the Boxers. They attacked foreigners and Chinese Christians, destroyed track and telegraph lines, "
            "and called for support of the Qing. Both points fit.\n"
            "5. Answer: the Boxer Rebellion, 1900. It ended with foreign troops in Beijing and heavy payments."),
    ],
    "wh_wwi": [
        screen(
            "Promises made in war, broken in peace",
            "The causes of the war get most of the attention, but hard questions often sit at its end. Four empires fell. Some peoples who had been promised freedom got something else. For any source from 1919 on, ask what the writer "
            "had been led to expect.",
            ["1914: a murder in Sarajevo becomes a general war through alliances.",
             "1917: Russia has its revolution and leaves the war. The United States enters it.",
             "1919: the Treaty of Versailles puts blame and payments on Germany.",
             "1920: Arab lands become mandates under Britain and France. 1923: Turkey becomes a republic."]),
        screen(
            "Worked example: an officer in Damascus",
            "Written for this lesson, in the voice of an Arab soldier: “We rose against the sultan because we were "
            "promised a country of our own. Now a French officer sits in Damascus, and the paper on his desk calls it a "
            "mandate.” What does the source best explain?",
            ["Order the events: revolt, promise, victory, French rule.",
             "A mandate was held under the League of Nations. Did it make the land independent?"],
            "1. He fought the Ottoman sultan during the war, trusting a promise of independence.\n"
            "2. After the war, France took control of Syria in 1920. That is the mandate system.\n"
            "3. Reject “the mandate gave Arabs self-rule.” A foreign officer is in charge.\n"
            "4. Reject “he resents the treaty that punished Germany.” Germany is not his subject.\n"
            "5. Answer: why many Arabs felt betrayed, and why nationalism grew under the mandates.\n"
            "6. Compare Turkey: it fought off the peace terms and founded its own republic in 1923."),
    ],
    "wh_wwii": [
        screen(
            "Check the dates before you name a cause",
            "Several things helped dictators rise: the peace terms, fear of communism and the Depression. To weigh them, "
            "set each cause beside a date. A cause that was already there while the dictator was still weak cannot "
            "explain his success alone.",
            ["Mussolini comes first (1922), well before the Depression (1929).",
             "Japan takes Manchuria (1931) and invades China (1937), so war in Asia starts before 1939.",
             "The League protested against aggression but had no army to stop it.",
             "Fascists attacked communism. Stalin's plan (1928) was state control of industry and farms."]),
        screen(
            "Worked example: 2.6% to 37.3%",
            "The Nazi Party won 2.6% of the vote in the German election of 1928 and 37.3% in July 1932. A student writes, "
            "“Hitler rose because Germans hated the Treaty of Versailles.” Do the numbers support this as the main cause "
            "of the rise?",
            ["Put three dates in order: the treaty, the low vote, the high vote.",
             "What changed between the two elections?"],
            "1. The treaty was signed in 1919. Resentment was there in 1928, yet the Nazis won only 2.6%.\n"
            "2. So resentment alone did not bring them to power.\n"
            "3. Between the two votes came the crash of 1929 and mass unemployment.\n"
            "4. The share grew by 37.3 − 2.6 = 34.7 points in four years.\n"
            "5. Reject “the treaty did not matter.” The Nazis used it in their appeals. The crisis made people listen.\n"
            "6. Answer: the numbers point to the Depression as the trigger, with the treaty as a grievance already in "
            "place."),
    ],
    "wh_coldwar": [
        screen(
            "One bloc, the other, or neither",
            "Most events here come from one contest, but the local story matters. Ask who acted first and what they "
            "wanted at home, then how the superpowers read it. Remember the third group: new states that took help from "
            "both sides and joined neither.",
            ["Truman Doctrine (1947) and NATO (1949): containment by aid, then by alliance.",
             "China (1949), Korea (1950), Cuba (1959): local struggles that drew in the superpowers.",
             "Soviet war in Afghanistan (from 1979): costly and long, a strain on the Soviet Union.",
             "Great Leap Forward (1958): a policy inside China, not a battle of the Cold War."]),
        screen(
            "Worked example: tractors and wheat",
            "Written for this lesson, in the voice of a minister in a new state: “We buy tractors from Moscow and wheat "
            "from Washington, and we thank them both. Our harbor we will lend to neither.” Which position is this, and "
            "why would a new state take it?",
            ["Trade is not alliance. What is refused?",
             "Think about what the country had been before independence."],
            "1. The state accepts goods from both superpowers.\n"
            "2. It refuses the thing an ally would give, a naval base.\n"
            "3. Reject NATO and the Warsaw Pact. Each was a military alliance on one side.\n"
            "4. Reject “isolationism.” The country trades and deals with everyone.\n"
            "5. Why refuse? A people who had just escaped one foreign ruler did not want another, and two rivals would "
            "both offer help to win a friend.\n"
            "6. Answer: non-alignment, the position of leaders such as Nehru of India and Nasser of Egypt."),
    ],
    "wh_decolonization": [
        screen(
            "Why talks here and war there?",
            "Some colonies became independent by negotiation and others after years of war. The best first question is "
            "how many settlers lived there and how much land they held. Then ask whether the end of empire also split "
            "the population along religious or ethnic lines.",
            ["Ghana (1957): a mass movement, strikes and boycotts, then a transfer of power.",
             "Algeria (1962) and Kenya: European settlers held the best land, and the struggle was violent.",
             "India (1947): independence with partition, and flight in both directions.",
             "Vietnam: defeat of France at Dien Bien Phu (1954), then division."]),
        screen(
            "Worked example: predict the path",
            "Colony P has a small European community of officials and traders. In Colony Q about one person in ten is of "
            "European descent, and settlers hold much of the best farmland. Both have strong nationalist parties. Which "
            "one is more likely to face a long war, and which real cases are they like?",
            ["Both have nationalists, so that fact cannot explain a difference.",
             "Who in each colony would lose the most from independence?"],
            "1. Find what differs: the number of settlers and their hold on land.\n"
            "2. In Q, settlers have homes, farms and votes to lose, and they press the mother country not to leave.\n"
            "3. In P, few people have such a stake, so the ruling power can leave at a lower price.\n"
            "4. Match them: P is like the Gold Coast, which became Ghana. Q is like Algeria, where war lasted from 1954 "
            "to 1962.\n"
            "5. Reject “P wanted independence less.” Its movement was just as strong.\n"
            "6. Answer: Q. Settlers raise the cost of leaving."),
    ],
    "wh_globalization": [
        screen(
            "Who gains, and who makes the rules?",
            "After 1945 goods, people and ideas crossed borders faster, and hard questions rarely let that be simply good "
            "or bad. For each development, name one group that gained and one that paid. Then separate bodies that states "
            "join from changes that spread by themselves.",
            ["OPEC (1960): sellers of oil acting together. WTO (1995): rules for trade among many states.",
             "China: market reforms from 1978, but protests crushed at Tiananmen in 1989.",
             "European Union (1993): members share rules. Kyoto (1997): targets for industrialized countries.",
             "Green Revolution: far more grain, along with more need for water, chemicals and money."]),
        screen(
            "Worked example: twice the wheat",
            "Written for this lesson, in the voice of a farmer in northern India: “The new seed doubled my wheat. It also "
            "drinks more water than my old well can give, and I borrowed for the fertilizer. My neighbor, with two acres, "
            "could not borrow. He sold out.” What is the best summary?",
            ["Count the effects. How many are good, and for whom?",
             "A summary must cover both farmers."],
            "1. The change is high-yield seed used with irrigation and fertilizer: the Green Revolution.\n"
            "2. Effect one: more food per acre. That is a real gain.\n"
            "3. Effect two: strain on water, and debt.\n"
            "4. Effect three: farmers who could borrow did better than those who could not.\n"
            "5. Reject “it failed.” The harvest doubled.\n"
            "6. Reject “it helped all farmers.” The neighbor lost his land.\n"
            "7. Answer: it raised harvests sharply, at a cost to water supplies and to some small farmers."),
    ],
}

EURO = {
    "eu_renaissance": [
        screen(
            "Same old texts, two uses",
            "Humanists in Italy and in the north both went back to ancient books. Many Italians looked for models of civic "
            "life, style and art. Northern scholars such as Erasmus turned the same skills on the Bible and the church. A "
            "source's use of the past tells you which it is.",
            ["Press (about 1450): what made northern humanism spread fast.",
             "Erasmus wanted to reform the church from within. He did not found a new one.",
             "Machiavelli's The Prince (1532 in print): judges rulers by results, not by Christian virtue.",
             "1492 Columbus, 1494 Tordesillas, 1498 da Gama: contact, division, then the sea route to India."]),
        screen(
            "Worked example: errors in the Latin",
            "Written for this lesson, in the voice of a scholar in 1516: “I set the old Greek beside the Latin that our "
            "priests read aloud, and found errors on every page. Let the farmer have it in his own tongue. I ask only "
            "that the church know its own book.” Which movement is this?",
            ["The method: comparing old texts. The subject: the Bible.",
             "Read the last sentence for what he does not want."],
            "1. He goes back to the sources and corrects them. That is humanism.\n"
            "2. His text is the New Testament, and he hopes for a better church. That is the northern, or Christian, kind.\n"
            "3. Reject the Italian civic humanists. Their favorite texts taught public life and style.\n"
            "4. Reject Luther. His Theses came in 1517, and he went on to deny the pope's authority.\n"
            "5. Answer: the Northern Renaissance. Erasmus printed his Greek New Testament in 1516."),
    ],
    "eu_reformation": [
        screen(
            "Who decides religion?",
            "The Reformation split over doctrine, but its settlements are about power: who may choose the faith of a land? "
            "For each treaty or law, ask who gets the choice (a king, a prince or a believer) and which faiths are on the "
            "list.",
            ["Act of Supremacy (1534): the king heads the English church. Doctrine changed less at first.",
             "Peace of Augsburg (1555): each prince picks Lutheran or Catholic. No Calvinists.",
             "Edict of Nantes (1598): limited rights for a Protestant minority inside Catholic France.",
             "Peace of Westphalia (1648): Calvinism added in the empire, after thirty years of war."]),
        screen(
            "Worked example: a prince turns Calvinist",
            "Suppose that in the 1560s the ruler of a German state becomes a Calvinist and orders his churches to follow. A Catholic "
            "neighbor says that this breaks the Peace of Augsburg. The ruler answers that Augsburg let every prince choose "
            "his religion. Who has the better case under the treaty?",
            ["Read the choice that was given: any faith, or one from a list?",
             "Ask what this gap would lead to later."],
            "1. What did Augsburg (1555) allow? A prince could choose between Lutheranism and Catholicism.\n"
            "2. Is Calvinism one of the two? No. Its followers were left out of the settlement.\n"
            "3. So the neighbor has the better case. The ruler's version, “any religion,” is a common mistake.\n"
            "4. What followed? Calvinist states grew without legal standing. That was one of the strains behind the "
            "Thirty Years' War (1618).\n"
            "5. When was the gap closed? In 1648, by the Peace of Westphalia.\n"
            "6. Answer: the neighbor."),
    ],
    "eu_absolutism": [
        screen(
            "Did the king win, or the assembly?",
            "In France the crown came out of the troubles of the mid-1600s stronger. In England it came out weaker. Sort each "
            "source by its answer to one question: can the ruler act without asking? Then look for the price paid, "
            "because even strong kings made bargains with their nobles.",
            ["France: Louis XIV rules in person from 1661. Nobles seek offices and honors at court.",
             "England: civil war (1642), king executed (1649), Glorious Revolution (1688).",
             "Prussia: the rulers' bargain with the Junkers. Russia: Peter's reforms and St. Petersburg (1703).",
             "Utrecht (1713): a balance of power. Poland: divided by its neighbors, gone by 1795."]),
        screen(
            "Worked example: unless Parliament agrees",
            "A summary written for this lesson: “The king may not set aside a law, raise a tax or keep an army in peacetime "
            "unless Parliament agrees.” It describes an English document of the 1600s. Does it belong to the time of the "
            "Civil War, the republic that followed, or the Glorious Revolution?",
            ["There is a king in it, and he accepts limits.",
             "Which moment ended with a monarch who had agreed to terms?"],
            "1. Three royal powers are limited: over laws, taxes and the army. Parliament is supreme.\n"
            "2. Test the republic. There was no king after 1649, so no rules for one. Reject.\n"
            "3. Test the Civil War. King and Parliament were still fighting over these very points. Nothing was settled.\n"
            "4. Test the Glorious Revolution. In 1688 and 1689 Parliament replaced the king and set out limits in the Bill of Rights. It fits.\n"
            "5. Answer: the Glorious Revolution. England kept its monarchy but not absolute rule."),
    ],
    "eu_enlightenment": [
        screen(
            "One method, many targets",
            "The Scientific Revolution looked for laws of nature by observation and mathematics. Enlightenment writers "
            "turned the same confidence on government, religion and trade. When two thinkers seem to say the same thing, ask "
            "what each one fears most: bad kings, undivided power, inequality or superstition.",
            ["Locke (1689): government by consent, to protect natural rights.",
             "Montesquieu (1748): divide power. Rousseau (1762): the general will of the people.",
             "Voltaire: toleration, against the power of the clergy. Smith (1776): freer markets.",
             "Enlightened absolutists: reform from above, with the throne kept as it was."]),
        screen(
            "Worked example: a kind king is not enough",
            "Written for this lesson: “Do not tell me that your king is kind. A people is free only when the one who makes "
            "the law cannot also carry it out, nor sit in judgment under it.” Whose idea is this: Locke, Montesquieu or "
            "Rousseau?",
            ["Three jobs are named: making, carrying out and judging.",
             "All three writers opposed absolute kings. That cannot decide."],
            "1. State the point: freedom depends on keeping the three powers in different hands.\n"
            "2. Test Locke. He also wrote about limits on rulers, so he tempts. But his center is consent and natural rights, and neither is here.\n"
            "3. Test Rousseau. He put authority in the general will. Not the point.\n"
            "4. Test Montesquieu. The Spirit of the Laws (1748) argued for separating legislative, executive and "
            "judicial power. It fits.\n"
            "5. Answer: Montesquieu. American constitution writers later used the idea."),
    ],
    "eu_revolution": [
        screen(
            "The Revolution changes sides",
            "Date a French source by asking which Revolution it defends. In 1789 the aim is a limited monarchy and equal "
            "laws. In 1793 it is a republic at war with its enemies. By 1799 many want order and to keep their gains. By "
            "1815 the victors want the old dynasties back.",
            ["1789: Bastille, Declaration of the Rights of Man. 1793: Terror. 1799: Napoleon's coup.",
             "Napoleon kept equality before the law (Code, 1804) and dropped free elections.",
             "Continental System (1806), then Spain, then Russia (1812): one policy that led to two wars.",
             "Vienna (1815): old dynasties and a balance of power, so that no state could dominate again."]),
        screen(
            "Worked example: one strong man",
            "Written for this lesson, in the voice of a Paris shopkeeper: “I will not give back what 1789 gave me: one law "
            "for all, and offices open to talent. But I am tired of plots and changes of government. Give us one strong "
            "man.” In which year does this fit best: 1789, 1793, 1799 or 1815?",
            ["He has two wishes. Find the year that offers both.",
             "Rule out the years that would break one of them."],
            "1. Wish one: keep legal equality. Wish two: order under a single ruler.\n"
            "2. 1789 is out. He speaks of it as the past.\n"
            "3. 1793 is out. The Committee of Public Safety ruled through fear, which is not the calm he wants.\n"
            "4. 1815 is out. The kings who returned stood for the old order that he does not want back.\n"
            "5. 1799 fits. The Directory was weak, and Napoleon took power promising order. His Code later kept "
            "equality before the law for men.\n"
            "6. Answer: 1799. He wants the gains of the Revolution without more revolution."),
    ],
    "eu_industry": [
        screen(
            "Same factory, different cure",
            "Everyone in this unit is answering the same new world of mills and crowded towns. They differ in the cure: a "
            "vote, a law, a free market or a revolution. Name the cure in the source, and the group usually follows.",
            ["Chartists (from 1838): the vote for all men. Factory Act (1833): state limits on child labor.",
             "Liberals and mill owners: free trade, won with the repeal of the Corn Laws (1846).",
             "Marx and Engels (1848): workers must overthrow the owners. Reform will not do.",
             "Concert of Europe: rulers acting together to put down revolts."]),
        screen(
            "Worked example: the price of a loaf",
            "Written for this lesson, in the voice of a Manchester weaver about 1840: “Cheap bread! says the mill owner. So "
            "that he may cut my wage to match the loaf, say I. Give me the vote, and I will see to the price of bread "
            "myself.” Is he for the repeal of the Corn Laws, and which group is his?",
            ["He is poor and wants cheap food. Does that settle it?",
             "Whose promise does he distrust, and what does he ask for instead?"],
            "1. The mill owner offers cheap bread. That is the free-trade case against the Corn Laws.\n"
            "2. The weaver fears that wages would fall along with prices, so the gain would go to the owner.\n"
            "3. His cure is the vote. That marks him as a Chartist.\n"
            "4. Reject “a worker would support repeal, because bread would cost less.” Some did. This one says why he "
            "does not trust it.\n"
            "5. Reject the socialists of 1848. He asks for a vote, not for an end to private ownership.\n"
            "6. Answer: a Chartist, wary of repeal."),
    ],
    "eu_nationalism": [
        screen(
            "From below in 1848, from above by 1871",
            "Nationalism changed hands. In 1848 liberals and crowds tried to build nations with constitutions, and failed. "
            "Then statesmen such as Cavour and Bismarck built them with diplomacy and armies. Ask of each source: is the "
            "nation being made by its people or by a government?",
            ["Crimean War (1853): ends great-power cooperation and shames Russia into reform.",
             "Russian serfs freed (1861). Italy (1861). Germany (1871), after three wars.",
             "Berlin Conference (1884): rules for the race in Africa.",
             "Dreyfus Affair (1894): shows that legal equality had not ended antisemitism."]),
        screen(
            "Worked example: half of what we asked",
            "Written for this lesson, in the voice of an old German lawyer in 1871: “In 1848 we asked for one Germany and a "
            "free constitution made by our own assembly. Today I have one Germany. Princes and generals proclaimed it in a "
            "French palace.” How does he judge the new empire?",
            ["He had two aims in 1848. Tick them off one at a time.",
             "Who made the empire, and where?"],
            "1. Aim one was unity. The German Empire has it.\n"
            "2. Aim two was a constitution made by the people's own assembly. The Frankfurt Assembly tried in 1848 and "
            "failed.\n"
            "3. The empire came from Bismarck's wars and was proclaimed at Versailles. It came from above.\n"
            "4. Reject “he is a conservative who welcomes Prussian power.” His regret is about who made it.\n"
            "5. Reject “he opposes unification.” He asked for it.\n"
            "6. Answer: with mixed feelings. A liberal nationalist, he got the nation without the liberal part."),
    ],
    "eu_wwi": [
        screen(
            "Two German crises, not one",
            "Weimar Germany had two economic disasters, and mixing them up costs points. In 1923 money lost its value and "
            "savers were ruined. After 1929 jobs vanished. Each had its own cause and its own political effect, so look for "
            "prices or for unemployment in the source.",
            ["1923: printing money to meet debts and pay for resistance in the Ruhr. Savings wiped out.",
             "After 1929: American loans withdrawn, mass unemployment, votes for extreme parties.",
             "Russia: Lenin's New Economic Policy (1921) let peasants sell. Stalin ended it and took the farms.",
             "Italy: Mussolini takes office in 1922, before either German crisis."]),
        screen(
            "Worked example: one loaf of bread",
            "Written for this lesson, in the voice of a German teacher: “My father saved for thirty years. This morning I "
            "took all of it to the shop, and it bought one loaf. My salary is paid twice a week now, and we run to spend "
            "it.” Which crisis is this, and whom did it hurt most?",
            ["Does the teacher still have a job?",
             "Who loses when money dies: a person with savings or a person with debts?"],
            "1. Prices rise so fast that savings are worthless. That is hyperinflation, 1923.\n"
            "2. Reject the Great Depression. Its mark in Germany was unemployment. This teacher is still paid.\n"
            "3. Reject “the treaty caused it by itself.” The government also printed money to pay for resistance in the Ruhr.\n"
            "4. Who lost most? People with savings, much of the middle class. Those in debt gained, since debts shrank too.\n"
            "5. Answer: 1923. It weakened the faith of the middle class in the Weimar Republic."),
    ],
    "eu_wwii": [
        screen(
            "Each step tested the one before",
            "Hitler's moves form a ladder. Each success made the next one easier, until Poland. Place an event by asking what "
            "had already been allowed. In the war itself, place it by who is advancing: Germany until late 1942, the Allies "
            "afterward.",
            ["1933 chancellor, 1935 Nuremberg Laws, 1938 Munich, 1939 pact with Stalin, then Poland.",
             "Munich gave Hitler the Sudetenland. The Soviet Union was not at the table.",
             "1940: France falls in six weeks. 1942: Stalingrad begins. 1944: D-Day.",
             "Persecution came in stages: laws (1935), mass shootings, then death camps (Wannsee, 1942)."]),
        screen(
            "Worked example: the editor's bad week",
            "Written for this lesson, in the voice of a French communist: “For six years our paper called the Nazis the "
            "enemy of every worker. This week Moscow has signed a paper with them, and I am told to explain why it is good "
            "news.” Which event is this, and why did each side sign?",
            ["Count six years on from 1933.",
             "Who signed? Moscow, so look for a deal with the Soviet Union in it."],
            "1. Hitler took office in 1933. Six years later is 1939.\n"
            "2. The deal is between Moscow and Berlin: the Nazi-Soviet Pact of August 1939.\n"
            "3. Reject Munich (1938). That was signed by Germany, Italy, Britain and France.\n"
            "4. Why did Hitler sign? To avoid war on two fronts when he attacked Poland.\n"
            "5. Why did Stalin? He distrusted the West and wanted time, and a secret part gave him land in eastern "
            "Europe.\n"
            "6. Answer: the Nazi-Soviet Pact. It was a bargain of interest, not a change of belief."),
    ],
    "eu_coldwar": [
        screen(
            "Three challenges and one refusal",
            "Eastern Europe challenged Soviet control in 1956, 1968 and 1980. Each time, ask what people wanted and what "
            "Moscow did. In 1989 Gorbachev refused to use force to save the communist governments. That refusal helps to "
            "explain why 1989 ended so differently.",
            ["Hungary (1956): a break with the Warsaw Pact. Soviet tanks.",
             "Prague Spring (1968): reform led by the party itself. Invasion all the same.",
             "Solidarity in Poland (1980): a workers' union, banned but not destroyed.",
             "In the West: Marshall Plan (1948), NATO (1949), Treaty of Rome (1957), the start of today's EU."]),
        screen(
            "Worked example: surely no tanks",
            "Written for this lesson, in the voice of a student: “The party itself has ended the censor. We are not leaving "
            "the alliance, and no one is storming the radio station. Surely no tanks will come this time.” Which country and "
            "year is this, and what did the student misjudge?",
            ["“This time” means that there was an earlier case.",
             "Who is leading the change: the crowd or the party?"],
            "1. The ruling party is loosening its own controls. That is Czechoslovakia under Dubček in 1968.\n"
            "2. The earlier case is Hungary, 1956. Its new leaders announced that they were leaving the Warsaw Pact, and tanks came.\n"
            "3. Reject Poland in 1980. There a workers' union, not the party, led the way.\n"
            "4. The reasoning: no break with the alliance, so no invasion.\n"
            "5. The mistake: Moscow feared that reform itself would spread.\n"
            "6. Answer: Prague, 1968. Invasion followed in August."),
    ],
}

HARD = {**US, **WORLD, **EURO}
