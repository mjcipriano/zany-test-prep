# fact-world: AP World History, all 148 rows of `world_gen.py`

22 December 2026. For each row the description, the "what led to it" and the "what followed"
clause were put to the page named, clause by clause, "from this page only". Pages are English
Wikipedia articles unless another source is named. The years had been checked in an earlier pass.

How far this goes:

- The page reader summarizes stored copies and saw only the first 100,000 characters of long
  articles, so "not found" means not found in that part.
- "Partly found" and "not found" clauses left unchanged are standard textbook statements that
  the pages do not say outright. They are not confirmed.
- Wrong options: two to four of the six wrong causes and effects of most rows, the ones a
  student might defend, were put to the page by name. The rest were judged from the page
  answers and were not put to it one by one. Every wrong option that a page gave some support
  as a real cause was replaced, and some others that were only doubtful.
- The replacement wrong options were written to be false by date or by plain contradiction with
  the pages. They were not each looked up.
- The passages in `SOURCES` (same file) were not part of this work and were not checked.

## Counts

444 clauses: 378 found, 23 partly found, 4 not found (kept as mainstream), 39 changed.
None of the 444 clauses was left without a page. 35 wrong options were changed, some only to
match a reworded answer or to keep the lengths even.

## Changes to the right text

| Development | Part | Before | After |
|---|---|---|---|
| the rise of the Mali Empire | cause | Control of the gold fields and caravan routes of West Africa | Control of caravan routes and tribute in gold |
| the commercial growth of Song China | effect | China's population and cities grew faster than anywhere else in the world | China's population doubled and its cities became some of the world's largest |
| the rise of the Sufi orders | cause | A desire for a more personal religious experience within Islam | A desire for direct, personal experience of God |
| the spread of the Black Death | description | An epidemic of plague killed a third or more of the population in much of Eurasia and North Africa | An epidemic of plague killed a third or more of the people in much of Europe and the Middle East |
| the voyages of Zheng He | effect | China ended the expeditions and left the Indian Ocean to other traders | China's court ended the voyages and turned away from the sea |
| the expansion of trans-Saharan trade | cause | The use of the camel and improved saddles | The spread of the camel as a pack animal |
| the spread of gunpowder and paper westward | description | Chinese technologies passed along the Silk Roads to the Islamic world and Europe | Chinese technologies passed across Asia to the Islamic world and later to Europe |
| the spread of gunpowder and paper westward | cause | Contacts among regions under Mongol rule | Contacts across Asia through trade and war, including Mongol conquests |
| the rise of the Songhai Empire | effect | Songhai became the largest state in West African history | Songhai became one of the largest empires in African history |
| the building of the Taj Mahal | effect | Monumental building became a symbol of Mughal legitimacy | The tomb became a symbol of Mughal wealth and power |
| the first voyage of Columbus | cause | The search for a sea route to Asian trade that avoided Muslim and Italian middlemen | The search for a new sea route to the trade and riches of Asia |
| the development of the caravel | description | A small, maneuverable ship combined square and triangular sails for ocean voyages | A small, maneuverable ship used triangular sails, sometimes with square ones, at sea |
| the development of the caravel | cause | The blending of European and Arab shipbuilding and navigational knowledge | The joining of Mediterranean triangular sails with Atlantic boatbuilding |
| the Pueblo Revolt | effect | Spain eased its religious and labor demands when it returned | Spain gave up the encomienda there and tolerated more Native religion |
| the Haitian Revolution | effect | The first Black-led republic was founded and slavery was abolished there | An independent Black-led state was founded and slavery was abolished there |
| James Watt's improved steam engine | description | A more efficient engine made steam power practical for factories and transport | A more efficient engine made steam power practical for factories as well as mines |
| the second industrial revolution | effect | Germany and the United States overtook Britain in industrial output | Germany and the United States grew into industrial rivals of Britain |
| the opening of the Suez Canal | effect | Britain took control of Egypt to protect the route to India | Britain occupied Egypt in 1882, partly to guard the new route |
| the Berlin Conference | effect | Almost all of Africa was divided among European powers | By 1914 almost all of Africa was under European rule |
| the creation of the Congo Free State | cause | European demand for rubber and a king's ambition | A king's wish for a colony of his own |
| the creation of the Congo Free State | effect | Millions of Congolese died under a brutal labor system | Vast numbers of Congolese died under forced labor |
| the Spanish-American War | cause | American support for Cuban rebels and the wish for overseas markets | American sympathy for Cuban rebels and the sinking of the Maine |
| the South African War | description | Britain fought Dutch-descended settlers for control of lands rich in gold and diamonds | Britain fought Dutch-descended settlers for control of lands rich in gold |
| the South African War | cause | The discovery of gold and diamonds in territory held by the Boers | The discovery of gold in a republic governed by the Boers |
| the South African War | effect | Britain gained control of all of South Africa | The Boer republics became British colonies |
| the Battle of Isandlwana | effect | Britain sent reinforcements and conquered the Zulu later that year | Britain sent reinforcements and defeated the Zulu later that year |
| the formation of ethnic enclaves | effect | Migrant cultures were preserved and spread in cities around the world | Migrant cultures were preserved in cities far from their homelands |
| the Armenian genocide | description | The Ottoman government deported and killed more than a million Armenians | The Ottoman government deported Armenians and killed about a million of them |
| the Armenian genocide | effect | The Armenian population of Anatolia was destroyed | Armenian life in eastern Anatolia was all but wiped out |
| the creation of the mandate system | description | Former Ottoman and German territories were placed under British and French control | Former Ottoman and German lands were placed under Britain, France and other Allies |
| the Nanjing Massacre | effect | It became a lasting symbol of wartime atrocity in Asia | It remains a sore point between China and Japan |
| the dropping of atomic bombs on Japan | effect | Japan surrendered and the nuclear age began | Japan announced its surrender within days |
| the independence of Algeria | effect | About a million European settlers left for France | Some 900,000 European settlers left for France |
| the Non-Aligned Movement | effect | Many states sought aid from both sides while staying independent | Both superpowers offered these states aid to win them over |
| the creation of the European Union | effect | Goods, money and people moved freely among member states | Goods, money and people moved more freely among member states |
| the Rwandan genocide | description | Extremists killed about 800,000 people, mostly Tutsi, in a hundred days | Extremists killed more than half a million people, mostly Tutsi, in a hundred days |
| the founding of the World Trade Organization | effect | Trade among countries expanded rapidly | Tariffs fell further and trade among member states grew |
| the Kyoto Protocol | description | Countries agreed to limit emissions of greenhouse gases | Industrialized countries agreed to limit their emissions of greenhouse gases |
| the Kyoto Protocol | effect | Climate change became a subject of international negotiation | Further climate talks led to the Paris Agreement of 2015 |

## Changes to wrong options

| Development | Part | Before | After |
|---|---|---|---|
| the founding of the Ming dynasty | effect | Mongol customs and officials were kept at the Chinese court | Government posts were reserved for Mongols and foreigners |
| the expansion of the Inca Empire | cause | A long drought that emptied rival kingdoms | A smallpox epidemic that emptied rival kingdoms |
| the commercial growth of Song China | effect | China's cities shrank as farmers returned to subsistence agriculture | China's cities shrank as farmers gave up trade and returned to subsistence agriculture |
| the rise of the Sufi orders | cause | The influence of Christian monasteries in Europe | The spread of printed books in the Muslim world |
| the Mongol sack of Baghdad | cause | A civil war within the caliphate | A Byzantine attack on Persia |
| the spread of gunpowder and paper westward | cause | Crusaders' conquests in Southwest Asia | The opening of a Portuguese sea route around Africa to the ports of China |
| the founding of the Safavid Empire | cause | The withdrawal of the Mongols from Persia | The Mughal conquest of western Persia and the city of Tabriz |
| the founding of the Mughal Empire | cause | A rebellion of Hindu princes against the Delhi Sultanate that opened the way to Delhi | A request from the sultan of Delhi for help against the Portuguese on the coast |
| the founding of the Mughal Empire | cause | An invitation from Portuguese traders on the coast | The collapse of the Safavid Empire in Persia |
| the Qing conquest of China | cause | A Mongol alliance with the Ming court | A Mongol restoration of the Yuan dynasty |
| the Protestant Reformation | cause | The Ottoman capture of Constantinople and the flight of Greek scholars to Italy | The Council of Trent's decision to change Catholic teaching on faith and salvation |
| the Protestant Reformation | cause | The pope's decision to move the papacy from Rome to France | The Holy Roman Emperor's wish for a national church free of Rome |
| the personal rule of Louis XIV | cause | A revolt of Paris merchants | The pope's order to dissolve the French parlements |
| the use of the divine right of kings | cause | Parliaments' efforts to limit royal taxation and control the army | The practice of electing kings by a vote of the nobles and the towns |
| the use of the divine right of kings | cause | The pope's claim to appoint and remove kings | The fall of monarchies after the French Revolution |
| the Columbian Exchange | cause | The opening of the Manila galleon route | Norse settlement in Greenland |
| the development of the caravel | description | A flat-bottomed Chinese junk used watertight compartments for ocean voyages | A flat-bottomed Chinese junk used stiffened sails and watertight compartments for ocean voyages |
| the development of the caravel | cause | The Viking shipbuilding traditions of the North Atlantic | Orders from the Dutch East India Company for large cargo ships |
| the Pueblo Revolt | effect | Spain banned all Native religion and ceremony when it returned | Spain banned all Native ceremony and restored the encomienda when it returned |
| the Haitian Revolution | cause | Spain's offer of independence to the colony | A vote by the planters to end slavery |
| the Haitian Revolution | effect | The first Black-led republic was founded but kept slavery in place for decades | An independent Black-led state was founded but kept slavery in place for decades |
| the unification of Germany | cause | A liberal revolution led by an elected parliament meeting in Frankfurt | A workers' revolt that put a republican government in power in Berlin |
| the Berlin Conference | description | European powers agreed to end the slave trade and withdraw from their posts on the African coast | European powers agreed to recognize African kingdoms and withdraw from their posts on the coast |
| the spread of Social Darwinism | cause | Darwin's own argument that empires were natural | The spread of Marx's ideas about class |
| the Battle of Isandlwana | cause | Boer attacks on the Zulu | A French alliance with the Zulu king |
| the Mexican Revolution | effect | The dictatorship was restored for decades | Porfirio Díaz returned and ruled for another decade |
| the Holocaust | description | The Ottoman government killed more than a million Armenians | The Ottoman government killed about a million Armenians |
| the founding of NATO | cause | The Korean War | The building of the Berlin Wall |
| the creation of Israel | cause | The founding of the League of Nations | Egypt's decision to nationalize the Suez Canal |
| the creation of the European Union | cause | American demands | The collapse of the euro |
| the Rwandan genocide | description | Extremists killed about 800,000 people, mostly Hutu, over ten years | Extremists killed more than half a million people, mostly Hutu, over a period of ten years |
| the founding of the World Trade Organization | effect | Trade among countries shrank | Trade among member states shrank as each closed its markets |
| the Kyoto Protocol | description | Countries agreed to ban nuclear weapons tests | Nuclear powers agreed to ban tests of their weapons |
| the Kyoto Protocol | description | Countries agreed to phase out chemicals that damage the ozone layer | Industrialized countries agreed to phase out chemicals that damage the ozone layer |
| the Kyoto Protocol | description | Countries agreed to lower tariffs | Industrialized countries agreed to lower tariffs on one another's goods |

## Rows, by unit

### Unit 1: The Global Tapestry

| Development | Pages read | Description, cause, effect | Remark |
|---|---|---|---|
| the founding of the Delhi Sultanate | Delhi Sultanate | found | - |
| the rise of the Mali Empire | Mali Empire | found, changed, found | page: the gold did not come mainly from ruling the gold fields but from tribute and trade |
| the founding of Tenochtitlan | Tenochtitlan; Aztecs; Aztec Empire | found | "Aztecs" prefers "taxes" to "tribute"; labor service is on "Aztec Empire" |
| the founding of the Ming dynasty | Ming dynasty | found | page: some Mongol customs and officers were kept, so a wrong effect was replaced |
| the expansion of the Inca Empire | Inca Empire | found, found, partly found | labor tax yes; "roads, farms and buildings" not itemized |
| the commercial growth of Song China | Economy of the Song dynasty; Song dynasty | found, found, changed | no comparison with the rest of the world on either page; doubling and city sizes are there |
| the spread of Neo-Confucianism | Neo-Confucianism; Women in Confucianism; Women in Joseon; Edo Neo-Confucianism | found, found, partly found | patriarchy: Korea yes, China as the view of some writers, Japan only hierarchy and filial piety |
| the growth of Great Zimbabwe | Great Zimbabwe | found | - |
| the development of feudalism in Europe | Feudalism | found | - |
| the rise of the Sufi orders | Sufism; Tariqa; Spread of Islam | partly found, changed, found | origin given as a reaction to luxury; "direct personal experience" is the page's phrase for its aim |

### Unit 2: Networks of Exchange

| Development | Pages read | Description, cause, effect | Remark |
|---|---|---|---|
| the unification of the Mongols under Chinggis Khan | Genghis Khan | found, partly found, found | page credits discipline and command more than cavalry skill |
| the Mongol sack of Baghdad | Siege of Baghdad (1258) | found | page reports Sunni-Shia violence in the city, so the wrong cause "a civil war" was replaced |
| the travels of Marco Polo | Marco Polo; Pax Mongolica | found, found, partly found | influence on Columbus and other travelers is there, "wealth of Asia" is not |
| the pilgrimage of Mansa Musa | Mansa Musa | found | - |
| the travels of Ibn Battuta | Ibn Battuta | found, not found, partly found | he served as judge and traveled in caravans; no page draws the general cause |
| the spread of the Black Death | Black Death | changed, found, found | China's losses are disputed, so "much of Eurasia" was cut to Europe and the Middle East |
| the voyages of Zheng He | Ming treasure voyages | found, found, changed | trade by Chinese merchants went on; what ended was the court's voyages |
| the growth of Indian Ocean trade | Indian Ocean trade; Kilwa Sultanate; Malacca Sultanate | found | - |
| the expansion of trans-Saharan trade | Trans-Saharan trade; Camel train | found, changed, found | no page mentioned saddles |
| the spread of gunpowder and paper westward | History of paper; History of gunpowder; Pax Mongolica | changed, changed, found | paper reached the Islamic world in the 8th century, long before the Mongols; the Silk Road is called a theory for gunpowder |

### Unit 3: Empires Expand

| Development | Pages read | Description, cause, effect | Remark |
|---|---|---|---|
| the Ottoman conquest of Constantinople | Fall of Constantinople | found | - |
| the rise of the Songhai Empire | Songhai Empire | found, found, changed | page: "one of the largest African empires in history" |
| the founding of the Safavid Empire | Safavid Iran; Safavid order; Ottoman-Persian Wars | found | a first reading denied the order was militant; "Safavid order" says it was, under Junayd and Haydar |
| the founding of the Mughal Empire | Babur | found, found, not found | the Hindu majority is not on the page (mainstream) |
| the crowning of Ivan IV as tsar | Ivan the Terrible; Grand Duchy of Moscow | found | - |
| the founding of the Tokugawa shogunate | Tokugawa shogunate; Edo period | found | - |
| the Qing conquest of China | Transition from Ming to Qing | found | a Mongol khan was allied with the Ming, so that wrong cause was replaced |
| the use of the devshirme system | Devshirme | found | - |
| the collection of taxes through zamindars | Zamindar | found, not found, found | no purpose stated on the page (mainstream) |

### Unit 3: Rulers & Belief Systems

| Development | Pages read | Description, cause, effect | Remark |
|---|---|---|---|
| the Battle of Chaldiran | Battle of Chaldiran; Ottoman-Persian Wars | found | - |
| the Protestant Reformation | Reformation; European wars of religion | found | page counts the Western Schism and the flight of Byzantine scholars as background, so two wrong causes were replaced |
| the Council of Trent | Council of Trent; Counter-Reformation | found | - |
| the reign of Akbar | Akbar | found, partly found, found | page says "diverse" empire, not "largely Hindu" |
| the building of the Taj Mahal | Taj Mahal | found, found, changed | page: symbol of the emperor's wealth and power; nothing on legitimacy |
| the personal rule of Louis XIV | Louis XIV | found | page: his policies were rooted in the Fronde, so "a revolt of Paris merchants" was replaced |
| the westernizing reforms of Peter the Great | Peter the Great | found | - |
| the rise of Sikhism | Sikhism | partly found, found, found | page: some Sikhs object to calling the faith syncretic; it says "Indic milieu with some Islamic influence" |
| the use of the divine right of kings | Divine right of kings | found | the claims of popes and parliaments are what the doctrine answered, so two wrong causes were replaced |

### Unit 4: Exploration & the Columbian Exchange

| Development | Pages read | Description, cause, effect | Remark |
|---|---|---|---|
| the first voyage of Columbus | Voyages of Christopher Columbus | found, changed, found | avoiding Muslim and Italian middlemen is not on the page |
| the Treaty of Tordesillas | Treaty of Tordesillas | found | the line gave Portugal only the east of today's Brazil |
| the voyage of Vasco da Gama | Vasco da Gama | found | - |
| the expedition of Magellan | Magellan expedition | found | one ship of the fleet finished |
| the Spanish conquest of the Aztec Empire | Spanish conquest of the Aztec Empire | found | - |
| the Spanish conquest of the Inca Empire | Spanish conquest of the Inca Empire | found | - |
| the opening of the Potosí mines | Potosí | found | - |
| the Manila galleon trade | Manila galleon | found, found, partly found | page: "an early instance of globalization" |
| the Columbian Exchange | Columbian exchange; Manila galleon | found | page gives the Manila galleons a part, so that wrong cause was replaced |
| the development of the caravel | Caravel | changed, changed, found | lateen or mixed rig; the page names Atlantic boatbuilding, not Arab shipbuilding |

### Unit 4: Colonial Economies & Societies

| Development | Pages read | Description, cause, effect | Remark |
|---|---|---|---|
| the founding of the British East India Company | East India Company; Joint-stock company | found | - |
| the founding of the Dutch East India Company | Dutch East India Company | found | - |
| the closing of Japan to most foreigners | Sakoku; Tokugawa shogunate; Edo period | found | - |
| the Pueblo Revolt | Pueblo Revolt; Po'pay; The History of New Mexico (mytext.cnm.edu) | found, found, changed | the encomienda was not restored, but other forced labor went on |
| the encomienda system | Encomienda | found | - |
| the Atlantic slave trade | Atlantic slave trade | found, found, partly found | - |
| the growth of sugar plantations | History of sugar | found | - |
| the policy of mercantilism | Mercantilism | found | "fixed" is implied by zero-sum trade |
| the casta system | Casta; Peninsulars | found, partly found, found | page: recent studies widely challenge the idea of a formal system; the row name still says "system" |
| the formation of Maroon communities | Maroons | found | - |

### Unit 5: Political Revolutions & Nationalism

| Development | Pages read | Description, cause, effect | Remark |
|---|---|---|---|
| the American Declaration of Independence | American Revolution | found, found, partly found | - |
| the French Revolution | French Revolution; Influence of the French Revolution | found, found, partly found | nationalism yes; "popular sovereignty" not in those words |
| the Haitian Revolution | Haitian Revolution | found, found, changed | the page has both "free republic" and an Empire of Haiti from 1804; Spain armed the rebels, so a wrong cause was replaced |
| the independence wars of Simón Bolívar | Spanish American wars of independence | found | the page's trigger is Napoleon's invasion of Spain |
| the British abolition of slavery | Slavery Abolition Act 1833 | found, found, partly found | - |
| the unification of Italy | Unification of Italy | found | - |
| the unification of Germany | Unification of Germany | found | page treats the Frankfurt Parliament as a step toward unity, so that wrong cause was replaced |
| the Enlightenment | Age of Enlightenment | found | - |
| the rise of nationalism | Rise of nationalism in Europe; Nationalism | found | - |
| the spread of liberalism | History of liberalism; Bourgeoisie | found | - |

### Unit 5: The Industrial Revolution

| Development | Pages read | Description, cause, effect | Remark |
|---|---|---|---|
| James Watt's improved steam engine | Watt steam engine | changed, partly found, found | transport is not on the page |
| the opening of the Liverpool and Manchester Railway | Liverpool and Manchester Railway | found | - |
| the Tanzimat reforms | Tanzimat | found | - |
| the publication of The Communist Manifesto | The Communist Manifesto; The Condition of the Working Class in England | found, partly found, found | - |
| the Self-Strengthening Movement | Self-Strengthening Movement | found | the page adds the Taiping Rebellion as a cause |
| the Meiji Restoration | Meiji Restoration | found | - |
| the start of industrialization in Britain | Industrial Revolution | found | - |
| the rise of the factory system | Factory system; Industrial Revolution | found, found, partly found | safety not mentioned |
| the growth of labor unions | Trade union; Labour movement; Factory Acts | found | - |
| the second industrial revolution | Second Industrial Revolution | found, found, changed | page: Britain still first in 1900; Germany "came to rival Britain" |

### Unit 6: Imperialism

| Development | Pages read | Description, cause, effect | Remark |
|---|---|---|---|
| the First Opium War | First Opium War | found | - |
| the Indian Rebellion | Indian Rebellion of 1857 | found | - |
| the opening of the Suez Canal | Suez Canal; Anglo-Egyptian War | found, found, changed | historians there disagree on whether the canal was the motive |
| the Berlin Conference | Berlin Conference | found, found, changed | the conference set rules and the Congo's borders, not the map; the powers did sign against the slave trade, so a wrong description was changed |
| the creation of the Congo Free State | Congo Free State | found, changed, changed | rubber demand rose in the 1890s, after 1885; death estimates run from about 1.2 to 10 million |
| the Battle of Adwa | Battle of Adwa | found | - |
| the Spanish-American War | Spanish-American War; USS Maine | found, changed, found | page: American business wanted stability, not war |
| the South African War | Second Boer War | changed, changed, changed | gold only; "all of South Africa" not supported |
| the spread of Social Darwinism | Social Darwinism | found | page: Darwin's writings can be read both ways, so "Darwin's own argument" was replaced as a wrong cause |
| the growth of export economies | Cash crop; Economic history of Africa; Economy of Africa; Strayer, chapter 18 (Macmillan) | found, not found, found | industrial demand is only implied |

### Unit 6: Resistance & Migration

| Development | Pages read | Description, cause, effect | Remark |
|---|---|---|---|
| the Irish Potato Famine | Great Famine (Ireland) | found | page: "mainly to North America" |
| the Taiping Rebellion | Taiping Rebellion | found | 20 to 30 million is the most cited range |
| the Xhosa cattle-killing movement | Nongqawuse; Xhosa Wars | found | - |
| the Battle of Isandlwana | Battle of Isandlwana; Anglo-Zulu War | found, found, changed | the kingdom was broken up in 1879 and annexed in 1887; a Boer border dispute was in the background, so a wrong cause was replaced |
| the Chinese Exclusion Act | Chinese Exclusion Act; History of Chinese Americans | found | arrivals halved from one decade to the next |
| the Ghost Dance movement | Ghost Dance | found | - |
| the Boxer Rebellion | Boxer Rebellion | found | - |
| the White Australia policy | White Australia policy | found | - |
| the migration of indentured laborers | Indentured servitude; Indian indenture system | found | - |
| the formation of ethnic enclaves | Ethnic enclave | found, found, changed | spread around the world is not on the page |

### Unit 7: World War I & Its Aftermath

| Development | Pages read | Description, cause, effect | Remark |
|---|---|---|---|
| the Mexican Revolution | Mexican Revolution | found | - |
| the fall of the Qing dynasty | 1911 Revolution | found | - |
| the outbreak of World War I | Causes of World War I; World War I | found | - |
| the Armenian genocide | Armenian genocide | changed, found, changed | about one million, estimates 600,000 to 1.5 million; Armenians remained in Constantinople |
| the Russian Revolution | Russian Revolution | found | the Soviet Union's date is not on the page |
| the Treaty of Versailles | Treaty of Versailles | found | - |
| the creation of the mandate system | League of Nations mandate; Arab nationalism | changed, found, partly found | Japan, Belgium, Australia, New Zealand and South Africa held mandates too |
| the founding of the Turkish Republic | Mustafa Kemal Atatürk | found | - |
| the use of total war | Total war; Home front during World War I | found, partly found, found | - |
| the use of trench warfare | Trench warfare | found | - |

### Unit 7: Depression, Dictatorship & World War II

| Development | Pages read | Description, cause, effect | Remark |
|---|---|---|---|
| Mussolini's rise to power | Italian fascism; Fascism | found | - |
| the first Soviet Five-Year Plan | First five-year plan (Soviet Union) | found | - |
| the Great Depression | Great Depression; Causes of the Great Depression | found | - |
| the Japanese invasion of Manchuria | Japanese invasion of Manchuria; League of Nations | found | - |
| Hitler's appointment as chancellor | Adolf Hitler | found | - |
| the Nanjing Massacre | Nanjing Massacre; its memorial hall | found, found, changed | "symbol" not found on either page; the quarrel over it is |
| the German invasion of Poland | Invasion of Poland; Appeasement | found | - |
| the dropping of atomic bombs on Japan | Atomic bombings of Hiroshima and Nagasaki; Atomic Age | found, found, changed | the page dates the age from the Trinity test, before the bombs |
| the founding of the United Nations | United Nations; League of Nations | found | - |
| the Holocaust | The Holocaust; Genocide Convention | found | - |

### Unit 8: The Cold War

| Development | Pages read | Description, cause, effect | Remark |
|---|---|---|---|
| the Truman Doctrine | Truman Doctrine | found | - |
| the founding of NATO | NATO; Berlin Blockade | found, partly found, found | the blockade is said to have prompted five countries to join; the Korean War led to NATO's organization, so that wrong cause was replaced |
| the Chinese Communist Revolution | Chinese Communist Revolution | found | - |
| the Korean War | Korean War | found | - |
| the Great Leap Forward | Great Leap Forward | found | 15 to 55 million |
| the Cuban Revolution | Cuban Revolution | found | - |
| the building of the Berlin Wall | Berlin Wall | found | - |
| the Cuban Missile Crisis | Cuban Missile Crisis | found | - |
| the Soviet invasion of Afghanistan | Soviet-Afghan War | found | - |
| the collapse of the Soviet Union | Dissolution of the Soviet Union | found | - |

### Unit 8: Decolonization

| Development | Pages read | Description, cause, effect | Remark |
|---|---|---|---|
| the independence and partition of India | Partition of India | found | 200,000 to 2 million deaths |
| the creation of Israel | Israeli Declaration of Independence | found, partly found, found | the Holocaust is not on the page as a cause (mainstream); the British mandate came from the League, so that wrong cause was replaced |
| the Mau Mau uprising | Mau Mau rebellion | found | - |
| the Battle of Dien Bien Phu | Battle of Dien Bien Phu | found | - |
| the Suez Crisis | Suez Crisis | found | - |
| the independence of Ghana | Kwame Nkrumah | found | - |
| the independence of Algeria | Algerian War | found, found, changed | the page's figure is 900,000 |
| the Iranian Revolution | Iranian Revolution | found | - |
| the end of apartheid | Apartheid; 1994 South African general election | found, partly found, found | resistance and sanctions are described, not named as the cause |
| the Non-Aligned Movement | Non-Aligned Movement; Third World | found, found, changed | - |

### Unit 9: Globalization

| Development | Pages read | Description, cause, effect | Remark |
|---|---|---|---|
| the Universal Declaration of Human Rights | Universal Declaration of Human Rights | found | - |
| the founding of OPEC | OPEC | found | - |
| the economic reforms of Deng Xiaoping | Reform and opening up | found | - |
| the Tiananmen Square protests | 1989 Tiananmen Square protests and massacre | found | - |
| the launch of the World Wide Web | History of the World Wide Web | found | - |
| the creation of the European Union | History of the European Union; European single market | found, partly found, changed | the Marshall Plan encouraged integration, so "American demands" was replaced |
| the Rwandan genocide | Rwandan genocide; United Nations background page | changed, found, found | 520,000 to 702,000 on Wikipedia, "more than 800,000" at the United Nations |
| the founding of the World Trade Organization | World Trade Organization | found, found, changed | - |
| the Kyoto Protocol | Kyoto Protocol | changed, found, changed | talks date from the 1992 convention and before |
| the Green Revolution | Green Revolution | found | - |

## Checks run

- `generate_content.py --exam apworld`, then `validate_content.py --exam apworld`: all content
  checks passed. `tools.tests.test_wrong_answers`: 13 tests, OK.
- A script compared the regenerated questions with the committed ones: 77 of 1,048 changed, each
  of them quotes a reworded text, and no question was added, lost or renumbered. The other changes
  are the lesson cards of six topics.
- Length over the 444 item types (ties shared): the right text is the longest in 31% of
  descriptions, 21% of causes and 24% of effects (32, 26 and 27% before). It is the shortest in
  only 2 to 3%. That was so before (0 to 3%), and it breaks the rule against "never the shortest";
  this pass did not set out to fix it.
