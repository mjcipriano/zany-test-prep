# v321-apworld: coverage, new source sets and notes on wrong answers for AP World History

28 December 2026. Written by the helper `world`. Three things were done: the official list of topics was read and mapped to the
app's questions (`content/coverage/apworld.json`); 53 source sets were written for the topics that had few questions or none
(`tools/content_gen/topics_apworld.py`, 159 questions); and every wrong answer in the table of 148 developments got a note of its
own (`tools/content_gen/notes_world.py`, 1,332 notes), 320 of them for a wrong answer that was rewritten.

## The course description

*AP World History: Modern Course and Exam Description*, V.1, effective Fall 2026
(https://apcentral.collegeboard.org/media/pdf/ap-world-history-modern-course-and-exam-description.pdf), read as extracted text: 71
topics in nine units, with their learning objectives, historical developments and illustrative examples. No sample question was used.

`review_log.py coverage` counts every question that uses a development, and a third of the course's questions only ask for the order of dates.
Counted without those, 11 of the 71 topics had fewer than four questions before this round: 1.7, 2.7, 4.8, 5.7, 5.9, 5.10, 8.1, 9.2, 9.6, 9.7 and 9.9.
All 71 now have six or more, counted the same way.

## Primary texts

Each excerpt was cut from the holder's page by script. The paragraphs are in `tools/tests/fixtures/topics_apworld_sources.json`, and
`tools/tests/test_topics_apworld.py` compares the two word for word. Cuts are "..."; square brackets are our glosses or a changed capital.

| Set | Text | Copy | English version first published |
|---|---|---|---|
| java-odoric | Odoric of Pordenone, in Hakluyt, Principal Navigations, 2nd edition | gutenberg.org/ebooks/10673 | 1599; spelling modernized by us, the list is in the test |
| mexica-tribute | Bernal Díaz, Memoirs, ch. 46, tr. Lockhart | 32474 | 1844 |
| lalibela-churches | Álvares, Narrative of the Portuguese Embassy to Abyssinia, tr. Lord Stanley of Alderley | 72622 | 1881 |
| golden-bull-1356 | Golden Bull, ch. 9 and 15, tr. Henderson | avalon.law.yale.edu/medieval/golden.asp | 1896 |
| laborers-after-the-plague | Edward III on laborers, tr. Henderson | avalon.law.yale.edu/medieval/statlab.asp | 1896 |
| paper-money-of-the-khan | Marco Polo, book 2, ch. 24, tr. Yule, 3rd edition | 10636 | 1903 |
| two-conversions, 1 | Marco Polo on Ferlec, tr. Yule, 3rd edition | 12410 | 1903 |
| two-conversions, 2 | Dubois, Timbuctoo the Mysterious, tr. Diana White | 78611 | 1896 |
| past-cape-bojador | Zurara, Chronicle of Guinea, ch. 7 and 8, tr. Beazley and Prestage | 35738 | 1896 |
| smith-two-greatest-events, the-invisible-hand | Smith, Wealth of Nations | 3300 | 1776 |
| montagu-on-ottoman-women | Lady Mary Wortley Montagu, letters | 17520 | 1763 |
| rights-of-women, 1 | Wollstonecraft, Vindication | 3420 | 1792 |
| rights-of-women, 2 | Declaration of Sentiments, in History of Woman Suffrage 1 | 28020 | 1848; the book 1881 |
| rousseau-on-force | Rousseau, Social Contract, tr. Cole | 46333 | 1913 |
| egypt-under-muhammad-ali | Lane, Manners and Customs of the Modern Egyptians | 70796 | 1836 |
| two-households, 1 | Engels, Condition of the Working-Class, tr. Wischnewetzky | 17306 | 1887 |
| two-households, 2 | Beeton, Household Management | 10136 | 1861 |
| two-secret-alliances | Dual Alliance, 1879; Franco-Russian Military Convention, 1892 | avalon.law.yale.edu/19th_century/dualalli.asp, frrumil.asp | treaties, published by 1918 |
| all-out-production | F. D. Roosevelt, State of the Union, January 6, 1942 | 5038 | US federal |
| atlantic-charter | Joint declaration, August 14, 1941 | avalon.law.yale.edu/wwii/atlantic.asp | official text |
| a-general-warns | Eisenhower, January 17, 1961 | avalon.law.yale.edu/20th_century/eisenhower001.asp | US federal; the page prints "militaryindustrial" |
| soul-force | Gandhi, Indian Home Rule, ch. 17 | 40461 | 1910, in his own English |
| after-september-11 | G. W. Bush, September 20, 2001 | avalon.law.yale.edu/sept11/president_025.asp | US federal |
| league-and-united-nations | Covenant, Articles 5 and 16; Charter, preamble | avalon.law.yale.edu/20th_century/leagcov.asp, unchart.asp | 1919; 1945, UN document |

Notes on single texts:
- The page calls the English law "The Statute of Laborers; 1351". Its words (wages of the twentieth year of the reign, names of trades) are those of the Ordinance of 1349, whose text Wikipedia,
  "Ordinance of Labourers 1349", prints. The credit line therefore says "issued after the plague reached the country in 1348" and names no act.
- Dubois gives the conversion of Jenne as about 1050. Other accounts put it later, so the date is cut.
- Hakluyt's Odoric was also checked against Wikipedia, "Majapahit", which cites the friar's seven vassal kings and the wars with the khan.

## Tables

| Set | Figures | Source, and how far it was seen |
|---|---|---|
| new-spain-by-ancestry | census of 1793, four provinces | Wikipedia, "New Spain" (table with its references); rounded |
| largest-city | Chandler, 1987 | Wikipedia, "List of largest cities throughout history", column Chandler; the book was not seen |
| from-empire-to-britain | 1951 to 1981 | Wikipedia, "British Indians" (Abbas 2005) and "British Pakistanis" (Peach) |
| children-per-woman | UN, 1950–55, 1980–85, 2000–05 | Wikipedia, "List of countries by past fertility rate" |
| influenza-in-the-pacific | deaths by territory | Wikipedia, "Spanish flu" (Denoon 2004; Kohn 2007) and "American Samoa" |
| forest-cleared | INPE, by year | Wikipedia, "Deforestation of the Amazon rainforest"; rounded to thousands |
| when-women-could-vote | years | the course description (six countries); Wikipedia, "Women's suffrage" (New Zealand, Switzerland) |
| olympic-teams | athletes and teams | Wikipedia, "Summer Olympic Games" (IOC figures); percentages worked out in the test |
| longer-lives | UN World Population Prospects | Wikipedia, "Demographics of Africa", "Demographics of China", "Demographics of the world" |
| five-states-compared, three-networks | summaries of our own | the rows rest on `fact-world.md`, "Mali Empire" (governors, vassal kings, tolls on gold, copper and salt) and "Aztec Empire" |

## Claims in the new sets

"W:" is the English Wikipedia page of that name, read as wikitext on December 28, 2026. "Search" means that only the summary of a web search was seen.

| Set | Claim | Page | Result |
|---|---|---|---|
| java-odoric | Majapahit from 1293; Hindu and Buddhist court; vassal kings; Kublai's fleet of 1293 beaten by Raden Wijaya | W: Majapahit; W: Mongol invasion of Java | confirmed |
| mexica-tribute | about 900 to 1,300 Spanish foot soldiers and 50,000 or more allies at the siege | W: Fall of Tenochtitlan | confirmed; "fewer than a thousand" is the lower count |
| lalibela-churches | eleven churches of about 1200; "a second Jerusalem"; Ethiopia Christian since Ezana (300s); its bishop came from Alexandria | W: Rock-Hewn Churches, Lalibela; W: Ezana of Axum; W: Ethiopian Empire | confirmed |
| golden-bull-1356 | ban on leagues aimed at town alliances; Hanseatic League a network of guilds and towns | W: Golden Bull of 1356; W: Hanseatic League | confirmed |
| laborers-after-the-plague | wages up, serfdom nearly gone in the west by the 1400s | W: Consequences of the Black Death | confirmed |
| five-states-compared | Mali: governors and vassal states; tolls on gold, copper and salt | W: Mali Empire | confirmed; the other rows in `fact-world.md` |
| paper-money-of-the-khan | overissue, inflation, notes nearly worthless by 1368 | search (a study by Guan, Palma and Wu, and its summaries) | confirmed, search only |
| paper-money-of-the-khan | bills of exchange among Italian merchants; Persia's paper money under Gaykhatu | W: Bill of exchange; W: Gaykhatu | confirmed |
| a-night-at-the-inn | inns a day's journey apart; routes round the desert meet at Kashgar; paper made at Samarkand | W: Caravanserai; W: Silk Road; W: Samarkand | confirmed |
| crops-that-traveled | Champa rice, two harvests, given out by officials under Zhenzong (997–1022) | W: Champa rice | confirmed; "1012" and "Yangzi" cut because the page does not give them |
| crops-that-traveled | lemons and sour oranges brought by Arabs; bananas in Africa | W: Citrus; W: Banana | confirmed |
| past-cape-bojador | rounded in 1434 by Gil Eanes; the turn out to sea; Elmina 1482; chronicle drafted about 1453 | W: Cape Bojador; W: Volta do mar; W: Elmina Castle; W: Gomes Eanes de Zurara | confirmed |
| the-king-of-kongo | 1483; Afonso from 1509; letter of 1526; board of inspectors; São Tomé | W: Kingdom of Kongo; W: Afonso I of Kongo | confirmed |
| who-ran-the-indian-ocean | Omani siege and capture of Fort Jesus, 1696–1698; Muscat 1650; Banda, about 14,000 of 15,000 dead, enslaved or fled | W: Fort Jesus; W: Muscat; W: Dutch conquest of the Banda Islands | confirmed |
| njinga-of-ndongo | 1622, 1624, Matamba 1631, Dutch 1641, peace 1656; refugees from slavery; the chair ("a popular story") | W: Nzinga of Ndongo and Matamba | confirmed; the passage says "the story goes" |
| montagu-on-ottoman-women | published 1763, a year after her death; wife's property under coverture | W: Lady Mary Wortley Montagu; W: Coverture | confirmed |
| useful-subjects | expulsion of 1492, Bayezid II, a press in 1493; Jews moved to Constantinople after 1453; the queue and massacres of those who refused; Ming hair rules | W: Alhambra Decree; W: History of the Jews in the Ottoman Empire; W: Queue (hairstyle) | confirmed |
| rights-of-women | Talleyrand; Gouges executed 1793; Mott and Stanton in London, 1840; French women's vote 1944 | W: A Vindication of the Rights of Woman; W: Olympe de Gouges; W: Seneca Falls Convention; W: Women's suffrage; clubs closed in 1793: `hist-eu.md` | confirmed |
| rousseau-on-force | only the general will may make laws | W: The Social Contract | confirmed |
| egypt-under-muhammad-ali | textile industry, state monopolies, end of monopolies after the treaty of Balta Liman | W: Muhammad Ali of Egypt | confirmed |
| the-invisible-hand | Corn Laws 1815 to 1846; Navigation Acts repealed 1849 | W: Corn Laws; W: Navigation Acts | confirmed |
| a-cake-of-soap | Lever Brothers 1884–85; vegetable oils; Congo concession 1911, forced labor; act of 1855; bank of 1865 | W: Lever Brothers; W: Huileries du Congo Belge; W: Limited liability; W: HSBC | confirmed |
| two-households | 60,000 copies in the first year | W: Isabella Beeton | confirmed |
| largest-city | cholera and the sewers of the 1860s | W: Great Stink | confirmed |
| was-industry-a-gain | wages up only 15% from the 1780s to the 1850s; life expectancy rose from the 1870s; half the world urban in 2007 | W: Industrial Revolution; W: Urbanization | confirmed |
| argentina-owned-from-abroad | British railroads; crisis of 1890; refrigerated beef; Italian and Spanish migrants | W: Rail transport in Argentina; W: Baring crisis; W: Economic history of Argentina | confirmed |
| all-out-production | more than 1,500 large factories moved east in 1941 | W: Evacuation in the Soviet Union | confirmed |
| cities-from-the-air | Guernica 1937; Rotterdam 1940; Hamburg 35,000 to 40,000; Tokyo more than 90,000; Chongqing from 1938 | W: Bombing of Guernica; W: German bombing of Rotterdam; W: Bombing of Hamburg in World War II; W: Bombing of Tokyo (10 March 1945); W: Bombing of Chongqing | confirmed |
| cities-from-the-air | share of civilians among the dead | W: World War I casualties; W: World War II casualties | first draft said that most of the dead of World War I were soldiers; the counts vary, so it now says "half or more by most counts" |
| two-famines | 3.5 to 5 million; quotas, blacklists, exports; Cambodia 1975 to 1979, about 2 million, a quarter; the Cham | W: Holodomor; W: Cambodian genocide; W: Khmer Rouge | confirmed |
| atlantic-charter | Churchill in 1941: meant for countries under Nazi rule | W: Atlantic Charter | confirmed |
| building-an-economy | land reform, canal, Aswan 1960–1970; Arusha 1967; forced villages 1973–1975; literacy 17% to 63% | W: Gamal Abdel Nasser; W: Aswan High Dam; W: Julius Nyerere; W: Ujamaa | confirmed |
| from-empire-to-britain | right of Commonwealth citizens to settle until 1962 | W: Commonwealth Immigrants Act 1962 | confirmed |
| land-to-the-tiller | China done by 1952, then cooperatives; Kerala 1969; Iran 1963 | W: Chinese Land Reform; W: Land reform in Kerala; W: White Revolution | confirmed |
| soul-force | Sharpeville, 69 killed; Mandela's 27 years; sabotage from 1961 | W: Nelson Mandela; W: Umkhonto we Sizwe | confirmed |
| order-they-said | Franco 1939–1975, languages; Amin 1971, ninety days in 1972, shops handed to supporters; Pinochet about 3,000 dead | W: Francisco Franco; W: Idi Amin; W: Augusto Pinochet | confirmed |
| after-september-11 | founded 1988; Shining Path from 1980 | W: Al-Qaeda; W: Shining Path | confirmed |
| one-rivalry-two-wars | Angola 1975–2002, Cuban and South African troops; contras paid and trained by the United States, election of 1990 | W: Angolan Civil War; W: Nicaraguan Revolution; W: Contras | confirmed |
| children-per-woman | Iran's change of policy in 1989, free services | W: Family planning in Iran | confirmed |
| influenza-in-the-pacific | the Talune; quarantine under Governor Poyer; the Mau, nonviolent | W: SS Talune; W: American Samoa; W: Mau movement | confirmed; Tonga had a queen by November 1918 (its king died that April), corrected |
| diseases-left-behind | smallpox gone 1980; streptomycin 1946; more than a million tuberculosis deaths a year; Haiti's cholera, about 10,000 dead | W: Smallpox; W: Tuberculosis; W: Haiti cholera outbreak | confirmed |
| diseases-left-behind | Soviet vaccine and American experts in the smallpox campaign | search (Manela; OSU Origins; Center for Global Development) | confirmed, search only |
| forest-cleared | cattle about 80% of clearing; soybeans | W: Deforestation of the Amazon rainforest | confirmed |
| trees-and-power | 1977; more than 51 million trees; Uhuru Park tower 1989; jailed; Nobel Prize 2004 | W: Wangari Maathai; W: Green Belt Movement | confirmed |
| olympic-teams | satellite broadcast in 1964 | W: 1964 Summer Olympics | confirmed |
| songs-that-traveled | Awaara in the Soviet Union 1954, its song known in the Soviet Union, Turkey and China; Marley at Zimbabwe's independence | W: Awaara; W: Bob Marley; versions in other languages: search | confirmed |
| caracas-1989 | took office February 2, terms announced February 16, riots February 27; 277 dead by the official count | W: Caracazo | confirmed |
| two-ways-to-say-no | about 40,000 marchers; Weibo opened August 14, 2009; Facebook blocked in China in 2009 | W: 1999 Seattle WTO protests; W: Weibo; W: Censorship of Facebook | confirmed |

Looked up afterwards (December 29, 2026): the inflation of the Yuan notes (W: Jiaochao); the Soviet proposal of 1958 and the American who led the smallpox campaign (W: Viktor Zhdanov; W: Donald Henderson); China as the source of at
least 90 percent of the aid to the Khmer Rouge (W: Khmer Rouge); sea turtle costumes and the ruling on shrimp and turtles (W: 1999 Seattle WTO protests; W: Shrimp-Turtle Case); about three months to India by steamer around the Cape,
and the cable of 1870 (W: Thomas Fletcher Waghorn; W: Submarine communications cable). Still from memory: that Samarkand sold cloth of its own (its paper is confirmed), and the general statements that say why a wrong answer
fails.

## The 1,332 notes on wrong answers

Every wrong answer in `wrong_world.py` has a note that says what is true instead. 317 of the 1,332 wrong answers were replaced at the same time: most were reversals of the right answer
that nobody would choose, and the right answer had been the second longest of the four in two questions out of three. Its place by length is now spread evenly (test:
`test_the_length_rank_of_the_right_answer_is_spread`).

How the notes were checked (December 28 and 29, 2026): the descriptions, causes, effects and years that the notes lean on are the confirmed rows of `fact-world.md`. For the rest, one line was written for every date, name or event
in a note that is not in the row itself: the page of that event, and the words that had to stand together on it. A script fetched the page as wikitext and printed the passage, and the passages were read. The lines that were
found are in `v321-apworld-notes.tsv` (development, note, page, words), so that none of this has to be looked up again. In that list d, c and e are the wrong answers on description, cause and effect, 0 to 2 their order in
`wrong_world.py`.

Reworded because the page did not support the note or said something else:

| Development, note | Before | Now |
|---|---|---|
| the Delhi Sultanate, e1 | "Horses, soldiers and scholars went on arriving" | nobles, soldiers and scholars (horses not on the page) |
| the Black Death, d2 | the famine of 1315 "killed far fewer" | "fewer": 10 to 25 percent in many towns |
| Louis XIV, c1 | England's beheaded king made him "more determined" | the fact alone |
| the Atlantic slave trade, d0 | "fewer than a million" indentured Europeans | "far fewer"; the pages give half a million for the Caribbean and shares only for the mainland |
| sugar plantations, c0 | demand rose "every decade" | "kept rising" |
| the casta system, e1 | most high offices "were closed to them" | they went to people born in Spain |
| Maroons, e1 | slavery went on "for a century or more" after the treaties | "about a century", in Jamaica |
| the Liverpool and Manchester Railway, c1 | the canal "could not keep up" | merchants complained of its charges |
| industrialization in Britain, d1 and e0 | "the largest maker of iron"; half of the British in towns by 1851 | "far more iron than before"; more than half of England and Wales in cities of 20,000 or more by 1891 |
| the second industrial revolution, e1 | both countries passed Britain in steel by 1900 | the United States did, by 1889 |
| the Five-Year Plan, c1 | "little help from the West" | western firms helped to build some factories |
| the Armenian genocide, d1 | Armenians "asked for more rights" | the government feared that they wanted self-rule |
| the Rwandan genocide, e1 | most soldiers "were withdrawn" | cut from 2,500 to 270 |

Not looked up: plain sentences that only deny the wrong answer ("Spain did not attack American ports") or draw a conclusion from the row.

## Older open points, now checked

`hist-world.md` and `v320-hist-world.md` ended with lists of facts that no page had been opened for. These were found on Wikipedia pages today: Edict of Nantes, Henry VIII as head of the church,
William of Orange, the Armada, Tordesillas, the king's execution in 1793, Guadalupe Hidalgo, the Monroe Doctrine, the Zimmermann telegram, New Deal jobs and banks, the Nuremberg Laws, the
Luddites, the Chartists, Menelik at Adwa, abolition in Brazil in 1888, the unification of Hawaii by 1810, Philippine independence in 1946, the Indian naval mutiny, Chernobyl, Bhopal, the date of the
WTO, the embargo of 1973, Muhammad Ali's mills, the Safavids to 1722, Goa in 1510, Akbar's house of worship of 1575, Talikota in 1565, the twelve years of the Pueblo Revolt, King Philip's War, abolition in
Suriname and the British Empire, the Treaty of Amiens, the Concordat, the coastal evacuation of the 1660s, the Uganda Railway, British railroads in Argentina, Japan's leaving the League, the Algerian war, the
Great Leap Forward, the Cambodian massacres, the withdrawal from Afghanistan in 1989 and the crown's patronage of the church in Spanish America.

## Lesson screens

The new screens (`SCREENS`) repeat claims of the new sets and rows of `fact-world.md`. Beyond those, looked up on December 28: lateen sails of the caravel (W: Caravel); Gujarati merchants (W: Indian Ocean trade);
firearms and the rise of Asante (W: Asante Empire); a league without an army whose council and assembly needed a unanimous vote (W: League of Nations); an Inca economy largely without money (W: Inca Empire); reggae
(W: Reggae). From the course description's own list of examples: heart disease, Alzheimer's disease, HIV/AIDS. Looked up on December 29: the
astrolabe, developed further in the Islamic world and brought to Europe from there (W: Astrolabe); Algerians who moved to France, above all from the 1960s (W: Algerians in France).

## The fifteen passages called "a historian's interpretation"

They were written for the app earlier and nobody had looked their statements up. Read on December 28 and 29, 2026, on Wikipedia pages:

| Passage | Statements | Page | Result |
|---|---|---|---|
| Mongols | merchants favored, postal relays (yam), engineers moved between countries, plague spread from the Mongol lands | W: Pax Mongolica; W: Mongol Empire | confirmed |
| religion and rulers | princes chose Lutheranism or Catholicism for their lands; Akbar's Hindu nobles; Shia Islam official in Persia | W: Peace of Augsburg; W: Akbar; W: Safavid Iran | confirmed |
| the cargo after 1492 | crops, animals, disease | W: Columbian exchange | confirmed |
| sugar | about 12.75 million loaded; of some 10.7 million landed, 4.86 million in Brazil, most of the others in the Caribbean, 389,000 in the United States; cut cane rots within a day; shippers and insurers | W: Atlantic slave trade; W: Triangular trade (the estimates of SlaveVoyages); W: Engenho; W: Sugar plantations in the Caribbean | confirmed |
| the peace of 1919 | self-determination "at least for European states"; mandates | W: Self-determination; `fact-world.md` | confirmed |
| dictatorships | control of the press, film and radio, one party, police | W: Totalitarianism; W: Fascism | confirmed; the page adds that some historians think that total control was never reached |
| Cold War | no direct fighting, support of opposite sides in other wars, Angola | W: Cold War | confirmed |
| independence | 200,000 to 2 million deaths at partition; general strike of 1950 in the Gold Coast; settlers in Algeria and Kenya | W: Partition of India; W: Kwame Nkrumah; W: Algerian War; W: Mau Mau rebellion | confirmed |
| globalization | standard containers; more than 850 million people in China out of extreme poverty | W: Containerization; W: Poverty in China | confirmed |
| Britain first | high wages and cheap coal (Allen); China's wealth, markets and learning; machines imported by Russia from the 1840s; Egypt's state mills; Western machines in Meiji Japan | W: Industrial Revolution; W: Great Divergence; W: High-level equilibrium trap; W: Industrialization in the Russian Empire; W: Muhammad Ali of Egypt; W: Meiji era | confirmed |
| migrants | Mauritius, Fiji, the Caribbean, the Uganda Railway; tin in Malaya; hard to get home; Chinatowns with shops and temples; the two laws | W: Indian indenture system; W: Coolie; W: Uganda Railway; W: Malaysian Chinese; W: Chinatown; W: White Australia policy; W: Chinese Exclusion Act | confirmed |
| tools of empire | steamships, quinine, the Maxim gun; markets and raw materials, rivalry, the "civilizing mission" | W: Scramble for Africa; W: Maxim gun; W: New Imperialism | confirmed |
| gunpowder empires | artillery that only a strong center could own (McNeill); revenue systems; officials who depended on the ruler | W: Gunpowder empires; W: Mughal Empire; W: Devshirme; W: Mansabdar; W: Safavid Iran | confirmed; the page adds that the old "gunpowder empire" theory is out of favor, which is what the passage says too |
| states of 1200 to 1450 | examinations since the Sui and Tang, kept by Song and Ming; Mali's Muslim jurists; Islamic rules and trust in trade; Delhi's nobles from Iran and Central Asia | W: Imperial examination; W: Mansa Musa; W: Trans-Saharan trade; W: Delhi Sultanate | confirmed |
| Atlantic revolutions | leaders in North America who held slaves; nobles and Church in France; Haiti | W: George Washington and slavery; W: Thomas Jefferson and slavery; W: Abolition of feudalism in France; W: Haitian Revolution | confirmed |

## Facts in the free-response tasks that were still open

`frq-history.md` ends with a list of standard facts that nobody had looked up. For World they were read on December 29, 2026: passenger trains in India from 1853 and the telegraph (W: Rail transport in India; W: British Raj);
the Congress and its educated founders, 1885 (W: Indian National Congress); quinine (W: Scramble for Africa); five ports, Hong Kong and an indemnity (W: Treaty of Nanking); the bombs of August 1945 (W: Atomic bombings of
Hiroshima and Nagasaki); the Soviet test of 1949 (W: RDS-1); outside help in Korea and Vietnam (W: Korean War; W: Vietnam War); West German television in the East (W: Valley of the Clueless); 1895 (W: Treaty of Shimonoseki);
Rajputs in Akbar's court and army (W: Akbar); religious communities with courts of their own, although not yet a fixed "system" before the 1800s (W: Millet (Ottoman Empire)); the Four Books in the Ming examinations (W: Imperial
examination); private Chinese trade that went on after the voyages (W: Haijin); Portuguese passes, which Muslim, Hindu and Malay ships had to buy (W: Cartaz); "Coloured" as an official class (W: Coloureds).

## Lesson screens

The new screens (`SCREENS`) repeat claims of the new sets and rows of `fact-world.md`. Beyond those, looked up on December 28: lateen sails of the caravel (W: Caravel); Gujarati merchants (W: Indian Ocean trade);
firearms and the rise of Asante (W: Asante Empire); a league without an army whose council and assembly needed a unanimous vote (W: League of Nations); an Inca economy largely without money (W: Inca Empire); reggae
(W: Reggae). From the course description's own list of examples: heart disease, Alzheimer's disease, HIV/AIDS. From memory: that the methods of finding latitude came to Europe through the Islamic world, and that
many Algerians moved to France.

## The fifteen passages called "a historian's interpretation"

They were written for the app earlier and nobody had looked their statements up. Read on December 28 and 29, 2026, on Wikipedia pages:

| Passage | Statements | Page | Result |
|---|---|---|---|
| Mongols | merchants favored, postal relays (yam), engineers moved between countries, plague spread from the Mongol lands | W: Pax Mongolica; W: Mongol Empire | confirmed |
| religion and rulers | princes chose Lutheranism or Catholicism for their lands; Akbar's Hindu nobles; Shia Islam official in Persia | W: Peace of Augsburg; W: Akbar; W: Safavid Iran | confirmed |
| the cargo after 1492 | crops, animals, disease | W: Columbian exchange | confirmed |
| sugar | about 12.75 million loaded; of some 10.7 million landed, 4.86 million in Brazil, most of the others in the Caribbean, 389,000 in the United States; cut cane rots within a day; shippers and insurers | W: Atlantic slave trade; W: Triangular trade (the estimates of SlaveVoyages); W: Engenho; W: Sugar plantations in the Caribbean | confirmed |
| the peace of 1919 | self-determination "at least for European states"; mandates | W: Self-determination; `fact-world.md` | confirmed |
| dictatorships | control of the press, film and radio, one party, police | W: Totalitarianism; W: Fascism | confirmed; the page adds that some historians think that total control was never reached |
| Cold War | no direct fighting, support of opposite sides in other wars, Angola | W: Cold War | confirmed |
| independence | 200,000 to 2 million deaths at partition; general strike of 1950 in the Gold Coast; settlers in Algeria and Kenya | W: Partition of India; W: Kwame Nkrumah; W: Algerian War; W: Mau Mau rebellion | confirmed |
| globalization | standard containers; more than 850 million people in China out of extreme poverty | W: Containerization; W: Poverty in China | confirmed |
| Britain first | high wages and cheap coal (Allen); the Yangtze delta comparable to Europe; Egypt's state mills | W: Industrial Revolution; W: Great Divergence; W: Muhammad Ali of Egypt | confirmed; Russia's imports of machines not looked up |
| migrants | Mauritius, Fiji, the Caribbean, the Uganda Railway | W: Indian indenture system; W: Uganda Railway | confirmed; tin in Malaya and the lost passage home not looked up |
| tools of empire | steamships, Omdurman | `frq-history.md` | quinine for European troops not confirmed on the page read |
| states of 1200–1450; gunpowder empires; Atlantic revolutions | general statements | `fact-world.md` in part | not looked up one by one |
