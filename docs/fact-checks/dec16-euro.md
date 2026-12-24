# AP European History (`apeuro`): fact check against sources

Agent run of 16 December 2026 (second attempt; the first agent left nothing).
Files edited: `tools/content_gen/euro_gen.py`, `tools/content_gen/wrong_euro.py`. Nothing committed or pushed.
Copies of both files as found: `(workspace) verify/eurotools/*.before.py`.

Method. Each row was checked against at least one source that loaded here (britannica.com is refused):
the AP European History Course and Exam Description (CED) on AP Central for what the course expects,
OpenStax *World History* vol. 2 (cloned from github.com/openstax/osbooks-world-history, searched locally with
`(workspace) verify/eurotools/wg.py`; read online at openstax.org/books/world-history-volume-2),
Wikipedia articles fetched one by one, and museum, archive and university pages named below.
Order of work: (1) rows, (2) wrong answers, (3) passages, (4) chronology, (5) coverage.

Baseline before any edit: right answer longest d 0.27, c 0.28, e 0.27 (n 90); EuropeanHistoryTests pass.

(Correction to the baseline line above: right answer longest d 0.27, c 0.22, e 0.22.)

What the CED expects (read in four parts from
https://apcentral.collegeboard.org/media/pdf/ap-european-history-course-and-exam-description.pdf , topics 1.1 to 9.15):
used below for "is this what the course wants" and in the coverage section.

## Topic 1. Renaissance & Exploration (9 rows checked)

| Row | Verdict | Sources |
|---|---|---|
| printing press, 1450 | Kept. Wikipedia dates the invention "around 1440"; the press was at work by about 1450 and the 42-line Bible followed. The date is a convention, so the row is now kept out of chronology questions against the fall of Constantinople (see section 4). Cause (demand for books, goldsmith's metalworking) and effect (authorities' licensing and Indexes "only partly successful") confirmed. | https://en.wikipedia.org/wiki/Printing_press ; CED topic 1.4 |
| fall of Constantinople, 1453 | **Effect changed.** 29 May 1453, Mehmed II, heavy guns: confirmed. The old effect said Europeans "looked for new routes to Asian trade". OpenStax states that; Wikipedia's article on the sea route to India calls it a popular theory and disputes it (Portugal had been working down Africa for decades). Historians disagree, so the row no longer says it. New effect: scholars and manuscripts moved west in greater numbers, and the Ottomans became the leading power of southeastern Europe. | https://en.wikipedia.org/wiki/Fall_of_Constantinople ; https://en.wikipedia.org/wiki/Portuguese_discovery_of_the_sea_route_to_India ; OpenStax World History 2, "India and International Connections" |
| voyage of Columbus, 1492 | Kept. Genoese, sailed for the Catholic Monarchs, 3 Aug 1492, landfall 12 Oct in the Bahamas, aim a westward route to the Indies. | https://en.wikipedia.org/wiki/Voyages_of_Christopher_Columbus |
| Treaty of Tordesillas, 1494 | Kept. 7 June 1494; a line west of the Cape Verde Islands (the row gives no distance; OpenStax's "one hundred leagues" is the papal bull's line); Brazil to Portugal; England, France and the Dutch did not accept it. | https://en.wikipedia.org/wiki/Treaty_of_Tordesillas ; CED 1.7 |
| voyage of Vasco da Gama, 1498 | Kept. Left July 1497, reached Calicut 17 May 1498. Trading posts, Venice's spice monopoly fell. | https://en.wikipedia.org/wiki/Portuguese_discovery_of_the_sea_route_to_India ; OpenStax, same section |
| publication of The Prince, 1532 | Kept. Written 1513, printed 1532; on the Index 1559. The name says "publication", so 1532 is right. | https://en.wikipedia.org/wiki/The_Prince ; CED 1.2 |
| rise of Italian humanism | Kept. Studia humanitatis = grammar, rhetoric, history, poetry, moral philosophy; Petrarch in holy orders; chancellors such as Salutati. | https://en.wikipedia.org/wiki/Renaissance_humanism ; CED 1.2 ; OpenStax "The Protestant Reformation" |
| Columbian Exchange | Kept. Potato and population, 80 to 95% fall in the Indigenous population, wheat taken to the Americas. | https://en.wikipedia.org/wiki/Columbian_exchange ; CED 1.8 |
| rise of the new monarchies | **Description changed.** It said "standing armies" for France, England and Spain; the source gives a permanent army for France only, and England had none under Henry VII. Now follows the CED's wording (monopolies on tax collection, military force, justice). | https://en.wikipedia.org/wiki/New_Monarchs ; CED 1.5 |

Wrong answers replaced in topic 1 (6):
- fall of Constantinople, description 1: "Crusaders ... captured the Byzantine capital and set up a Latin empire" is true of 1204, which is also called a fall of Constantinople. Now a false recapture.
- voyage of Columbus, description 1: was da Gama's voyage word for word in substance (another row of the course). Now a false Brazil landing.
- The Prince, effect 3: "writers returned to the view that rulers answer first to God" can be defended (Gentillet's Anti-Machiavel 1576 and the Counter-Reformation replies, per the Wikipedia article). Now a false recall of Machiavelli, who died in 1527.
- Italian humanism, cause 2: "decline of trade after the Black Death" is a real thesis (hard times and investment in culture). Replaced.
- Columbian Exchange, cause 3: better ships did contribute to regular crossings. Replaced with an invented law.
- new monarchies, cause 2: popes did grant kings church revenues and appointments (Concordat of Bologna 1516; the Spanish crown's church taxes and the 1493 bulls). Replaced with the reverse.

## Topic 2. The Age of Reformation (9 rows checked)

| Row | Verdict | Sources |
|---|---|---|
| Ninety-five Theses, 1517 | Kept. 31 Oct 1517; indulgence for St Peter's preached by Tetzel; the Theses did not call for abolishing the papacy. | https://en.wikipedia.org/wiki/Ninety-five_Theses ; OpenStax "The Protestant Reformation" |
| Diet of Worms, 1521 | **Effect reworded.** "German princes sheltered Luther" was loose: it was Frederick III of Saxony who had him taken to the Wartburg. | https://en.wikipedia.org/wiki/Diet_of_Worms |
| German Peasants' War, 1525 | Kept. 1524 to 1525; up to 100,000 killed; Luther's tract of May 1525; serfdom not abolished. | https://en.wikipedia.org/wiki/German_Peasants%27_War ; CED 2.2 |
| English Act of Supremacy, 1534 | Kept. | https://en.wikipedia.org/wiki/Acts_of_Supremacy ; OpenStax, same section |
| founding of the Jesuits, 1540 | **Cause changed.** The row said the order answered "the gains of Protestantism". The Wikipedia article says the order was "not initially formed for the purpose" of stopping Protestantism; that came later. New cause: Ignatius's conversion and the movement for renewal in the church. Approval 27 Sept 1540 (Regimini militantis ecclesiae). The 1534 vows at Montmartre make the date overlap the Act of Supremacy, so the two are kept apart in chronology questions. | https://en.wikipedia.org/wiki/Jesuits ; CED 2.5 |
| Council of Trent, 1545 | **Effect changed.** 1545 to 1563 confirmed. The effect named "the sale of church offices"; the source lists limits on indulgence sales, bishops' residence and plural benefices, so the row now names absentee bishops and the sale of indulgences. | https://en.wikipedia.org/wiki/Council_of_Trent ; OpenStax, same section |
| Peace of Augsburg, 1555 | Kept. Lutheran or Catholic only; Calvinists excluded until 1648. | https://en.wikipedia.org/wiki/Peace_of_Augsburg ; OpenStax, same section |
| Edict of Nantes, 1598 | Kept. | https://en.wikipedia.org/wiki/Edict_of_Nantes ; CED 2.4 |
| Peace of Westphalia, 1648 | **Description and effect changed.** "Recognized the sovereignty of the German states" is the "Westphalian myth" that most historians now dispute, and the emperor's loss of power is called overstated. The row now says what the CED says: princes' control of religion and government confirmed, Calvinism given legal standing, religion fading as a cause of war. | https://en.wikipedia.org/wiki/Peace_of_Westphalia ; CED 2.4 and 3.6 |

Wrong answers replaced in topic 2 (4):
- Act of Supremacy, cause 3: Parliament's complaints against the clergy (1529 to 1532) are a cause some historians give. Replaced.
- Peace of Augsburg, cause 3: the Ottoman threat did push the Habsburgs to concede to the Lutherans. Replaced.
- Edict of Nantes, description 2: was the revocation, a row of topic 3. Replaced. Cause 3 (pressure from England and the Dutch): Henry IV's Protestant allies did press him. Replaced.

(Run interrupted here by the usage limit and resumed. State on resuming: files import, `generate_content.py --exam apeuro`,
`validate_content.py --exam apeuro` and `EuropeanHistoryTests` all pass.)

Note on the "wrong answers replaced" lists: the reason a wrong answer was judged defensible is given each time. Where the
reason rests on a page fetched in this run the page is named; where it rests on general knowledge of the period it says
"(not looked up)". Every replacement is a statement that is false on the sources cited for its row.

## Topic 3. Absolutism & Constitutionalism (9 rows checked)

| Row | Verdict | Sources |
|---|---|---|
| English Civil War, 1642 | Kept. August 1642 to 1651; ship money, eleven years without Parliament, Laud, Scotland; Charles beheaded 30 Jan 1649, Commonwealth, Restoration 1660. | https://en.wikipedia.org/wiki/English_Civil_War ; CED 3.2 |
| personal rule of Louis XIV, 1661 | **Effect reworded.** Began March 1661 on Mazarin's death; policies "rooted in his experiences during the Fronde"; court at Versailles from 1682. The old effect ("drawn to court and away from independent power") states the older "gilded cage" view as fact, and the app's own passage for this topic argues against it. The new effect (nobles came to court to seek offices, pensions and honors) is true on either view. The reign ran to 1715, so the row is kept out of chronology questions against anything between 1661 and 1715. | https://en.wikipedia.org/wiki/Louis_XIV ; CED 3.7 |
| revocation of the Edict of Nantes, 1685 | Kept. Edict of Fontainebleau, Oct 1685; about 200,000 fled (the Edict of Nantes article says up to 400,000) to Britain, Prussia, the Dutch Republic and elsewhere. "Many thousands" is safe. | https://en.wikipedia.org/wiki/Louis_XIV ; https://en.wikipedia.org/wiki/Edict_of_Nantes |
| Glorious Revolution, 1688 | Kept. William landed Nov 1688, James fled Dec; a Convention made William and Mary joint monarchs in 1689; Bill of Rights; Catholics not emancipated until 1829. The article calls William's landing an invasion; the row's "Parliament replaced" is the usual short form and the wrong answers no longer lean on the difference. | https://en.wikipedia.org/wiki/Glorious_Revolution ; CED 3.2 |
| founding of St. Petersburg, 1703 | Kept. 27 May 1703 on land taken from Sweden; a seaport for trade with Europe; capital from 1712. | https://en.wikipedia.org/wiki/Saint_Petersburg ; CED 3.7 |
| Peace of Utrecht, 1713 | Kept. Treaties April 1713 to Feb 1715; Philip V keeps Spain and renounces France; Britain gains Gibraltar, Minorca, the asiento, Nova Scotia. | https://en.wikipedia.org/wiki/Peace_of_Utrecht ; CED 1.7, 3.6 |
| Dutch Golden Age | Kept. About 1588 to 1672; fleet, VOC 1602, Bank of Amsterdam 1609; merchants dominant, landed nobility of little weight. CED: "an oligarchy of urban gentry and rural landholders". | https://en.wikipedia.org/wiki/Dutch_Golden_Age ; CED 3.5 |
| rise of Prussia | Kept. Standing army from 1653 paid for by the estates in return for the nobles' privileges over their peasants; half the population of Brandenburg lost in the war; scattered lands (Cleves, Mark 1614; Prussia 1618). | https://en.wikipedia.org/wiki/Brandenburg-Prussia ; CED 4.6 |
| development of mercantilism | Kept. Zero-sum view of trade, bullion, colonies, Navigation Acts, Anglo-Dutch wars. | https://en.wikipedia.org/wiki/Mercantilism ; CED 3.4 |

Wrong answers replaced in topic 3 (8):
- English Civil War, cause 1 ("Parliament's attempt to abolish the Church of England"): the Long Parliament's attack on bishops did divide it and helped form the king's party; episcopacy was abolished in 1646 (same article). Replaced.
- Glorious Revolution, description 1: was the outcome of the Civil War row (execution of Charles I, republic). Cause 1 ("James II's refusal to make war on France"): the article says William's main aim was to bring England into the alliance against France. Cause 3 ("William's conquest ... against Parliament's wishes"): the article calls 1688 an invasion. All three replaced.
- Peace of Utrecht, description 1: was the Peace of Westphalia (a row). Description 3: was the treaty that ended the Seven Years' War (a row). Cause 2 ("the death of the last Habsburg emperor"): the death of Emperor Joseph I in 1711 is a standard cause of the peace (not looked up: the article fetched names the Tory victory of 1710 only). Replaced with the death of Louis XIV, which came in September 1715, after the treaties.
- rise of Prussia, cause 2 ("an alliance with France"): the Great Elector took a French subsidy treaty in 1673 (Brandenburg-Prussia article). Replaced.

## Topic 4. Scientific Revolution & Enlightenment (9 rows checked)

| Row | Verdict | Sources |
|---|---|---|
| Copernicus, 1543 | Kept. Nuremberg 1543; circles and epicycles kept; no telescope; suspended by the Index only in 1616. | https://en.wikipedia.org/wiki/De_revolutionibus_orbium_coelestium ; CED 4.2 |
| trial of Galileo, 1633 | **Effect changed.** Sentenced 22 June 1633, "vehemently suspect of heresy"; house arrest for life; the Dialogue left the Index in 1835. The old effect ("the conflict between the new science and the church became plain") is an interpretation; the new one states what happened. | https://en.wikipedia.org/wiki/Galileo_affair |
| Newton's Principia, 1687 | Kept. | https://en.wikipedia.org/wiki/Philosophi%C3%A6_Naturalis_Principia_Mathematica |
| Locke's Two Treatises, 1689 | Kept. Appeared December 1689 with 1690 on the title page (OpenStax gives 1690); written mostly during the Exclusion Crisis. | https://en.wikipedia.org/wiki/Two_Treatises_of_Government ; OpenStax World History 2, "The Enlightenment" |
| The Spirit of the Laws, 1748 | Kept. | https://en.wikipedia.org/wiki/The_Spirit_of_Law ; CED 4.3 |
| the Encyclopédie, 1751 | Kept. 1751 to 1772, so kept apart from The Social Contract (1762) in chronology questions. Privilege suspended 1759; about 25,000 sets sold by 1789. | https://en.wikipedia.org/wiki/Encyclop%C3%A9die ; CED 4.5 |
| The Social Contract, 1762 | Kept. | https://en.wikipedia.org/wiki/The_Social_Contract |
| The Wealth of Nations, 1776 | Kept. 9 March 1776. | https://en.wikipedia.org/wiki/The_Wealth_of_Nations |
| enlightened absolutists | **Name completed** ("Joseph of Austria" to "Joseph II of Austria", in the row and in the wrong answer that copies it). Reforms "to build stronger national states". | https://en.wikipedia.org/wiki/Enlightened_absolutism ; CED 4.6 |

Wrong answers replaced in topic 4 (2, plus the name in one):
- Principia, cause 3 ("the invention of the telescope by Newton himself"): Newton did build the first reflecting telescope (not looked up). Replaced.
- enlightened absolutists, cause 1 (peasant demands that monarchs feared to refuse): the Bohemian rising of 1775 did push Habsburg agrarian reform (not looked up; the article fetched is silent). Replaced.

## Topic 5. The French Revolution & Napoleon (9 rows checked)

| Row | Verdict | Sources |
|---|---|---|
| Seven Years' War, 1756 | Kept. 1756 to 1763; Britain and Prussia against France and Austria, Russia with them until 1762; Canada and dominance in India to Britain. The article does not cover French debt; the CED gives "fiscal crises" among the Revolution's causes. | https://en.wikipedia.org/wiki/Seven_Years%27_War ; CED 5.3, 5.4 |
| storming of the Bastille, 1789 | Kept. 14 July; Necker dismissed 11 July, troops round Paris, food prices; Great Fear 20 July to 5 August. | https://en.wikipedia.org/wiki/Storming_of_the_Bastille |
| Declaration of the Rights of Man, 1789 | Kept. 26 August 1789. Same year as the Bastille, so the two are never asked against each other. | https://en.wikipedia.org/wiki/Declaration_of_the_Rights_of_Man_and_of_the_Citizen |
| Haitian Revolution, 1791 | Kept. 21 Aug 1791 to 1 Jan 1804, so kept apart in chronology from the Terror, Brumaire and the Code. | https://en.wikipedia.org/wiki/Haitian_Revolution ; CED 5.5 |
| Reign of Terror, 1793 | Kept. Sept 1793 to July 1794; 16,594 official death sentences, more without trial. | https://en.wikipedia.org/wiki/Reign_of_Terror ; CED 5.4 |
| coup of Brumaire, 1799 | Kept. 9 Nov 1799. | https://en.wikipedia.org/wiki/Coup_of_18_Brumaire |
| Napoleonic Code, 1804 | Kept. 21 March 1804; husband's supremacy over wife. | https://en.wikipedia.org/wiki/Napoleonic_Code ; CED 5.6 |
| invasion of Russia, 1812 | Kept. Russia left the blockade 31 Dec 1810; Moscow 14 Sept 1812; Sixth Coalition followed. | https://en.wikipedia.org/wiki/French_invasion_of_Russia |
| Congress of Vienna, 1815 | Kept. Sept 1814 to June 1815; Final Act 9 June 1815. | https://en.wikipedia.org/wiki/Congress_of_Vienna ; CED 5.7 |

Wrong answers replaced in topic 5 (3):
- coup of Brumaire, description 3: was the fall of Robespierre, which is the stated effect of the Terror row. Cause 3 ("the demand of the Paris crowds for a return to the Terror and the army's defeat in Italy"): the article gives a claimed Jacobin plot as the pretext and Joubert's death in the defeat at Novi (Italy, August 1799). Both replaced.
- Congress of Vienna, description 3: was the Versailles settlement and the League (rows of topic 8). Replaced.

(Run interrupted a second time, by a server restart, and resumed. The coordinator committed the work to that point as 3.6.0.
WebSearch in this environment returns titles and links without text, so it could not confirm anything; the checks below
were made by fetching pages from wikipedia.org, parliament.uk and apcentral.collegeboard.org, which load without a prompt.
Fetches of encyclopedia.ushmm.org stalled and were not retried.)

## Topic 6. Industrialization & Its Effects (9 rows checked)

| Row | Verdict | Sources |
|---|---|---|
| Watt's steam engine, 1769 | Kept. Idea 1765, patent 1769, engines at work 1776, rotary motion 1780s; pumping first, mills later. | https://en.wikipedia.org/wiki/Watt_steam_engine ; CED 6.2 |
| Liverpool and Manchester Railway, 1830 | Kept. Opened 15 Sept 1830; first inter-city line worked by steam locomotives, built to carry cotton and goods between port and mills. | https://en.wikipedia.org/wiki/Liverpool_and_Manchester_Railway |
| Factory Act, 1833 | Kept. No children under 9; hours limits for 9 to 13 and 13 to 18; four inspectors; textile mills. | https://www.parliament.uk/about/living-heritage/transformingsociety/livinglearning/19thcentury/overview/factoryact/ ; CED 6.9 |
| repeal of the Corn Laws, 1846 | **Effect changed.** "Food became cheaper" is not what the source records as the result (grain prices did not fall much until later decades); the sourced results are the move to free trade and the split of Peel's party. New effect says those. | https://en.wikipedia.org/wiki/Corn_Laws ; CED 6.9 |
| Communist Manifesto, 1848 | Kept. London, late February 1848, on the eve of the revolutions and with little part in them. | https://en.wikipedia.org/wiki/The_Communist_Manifesto ; CED 6.7 |
| Great Exhibition, 1851 | Kept. 1 May to 15 Oct 1851, Crystal Palace, Hyde Park; about six million visits. | https://en.wikipedia.org/wiki/Great_Exhibition |
| growth of industrial cities | Kept. Overcrowding, disease, and the public health response: Public Health Act 1848 (General Board of Health, local boards for sewers, drainage, water), passed at Chadwick's urging after cholera. | https://en.wikipedia.org/wiki/Public_Health_Act_1848 ; https://en.wikipedia.org/wiki/Edwin_Chadwick ; CED 6.4, 6.9 |
| rise of the middle class | Kept on the CED's wording (bourgeois families, separate spheres, "cult of domesticity"). No second source fetched. | CED 6.4 |
| Second Industrial Revolution | **Effect narrowed.** "Overtook Britain in several industries" is true of steel for the United States (by 1889) and of chemicals for Germany; the source gives no single year for German steel. The row now says they caught up and led in newer industries such as chemicals. | https://en.wikipedia.org/wiki/Second_Industrial_Revolution ; https://en.wikipedia.org/wiki/History_of_the_steel_industry_(1850%E2%80%931970) ; CED 6.3 |

Wrong answers replaced in topic 6 (2):
- Watt, description 1: was the Liverpool and Manchester Railway row (a locomotive pulling passengers between two cities). Now Newcomen's engine, which is not a row.
- rise of the middle class, cause 1 ("the redistribution of noble estates after the French Revolution"): buyers of confiscated land in France were largely bourgeois (not looked up). Replaced.

## Topic 7. Nationalism & Imperialism (9 rows checked)

| Row | Verdict | Sources |
|---|---|---|
| revolutions of 1848 | Kept. France, the German and Italian states, the Habsburg lands; bad harvests and slump; most put down by 1849; serfdom ended in Austria and Hungary. | https://en.wikipedia.org/wiki/Revolutions_of_1848 ; CED 6.6 |
| Crimean War, 1853 | Kept. Oct 1853 to March 1856. The effect (cooperation dating from Vienna broke down) is the CED's own statement. | https://en.wikipedia.org/wiki/Crimean_War ; CED 7.3 |
| On the Origin of Species, 1859 | Kept. 24 Nov 1859; Beagle, Malthus, Lyell. | https://en.wikipedia.org/wiki/On_the_Origin_of_Species ; CED 7.4 |
| emancipation of the Russian serfs, 1861 | Kept. Over 23 million freed; 49 years of redemption payments; nobles reluctant; Crimean defeat the spur. Same year as the Italian row, so the two are never asked against each other. | https://en.wikipedia.org/wiki/Emancipation_reform_of_1861 ; CED 7.3 |
| unification of Italy, 1861 | Kept. Kingdom proclaimed 17 March 1861; Venetia 1866, Rome 1870. | https://en.wikipedia.org/wiki/Unification_of_Italy |
| unification of Germany, 1871 | Kept. 18 Jan 1871 at Versailles; Alsace and part of Lorraine annexed. | https://en.wikipedia.org/wiki/Unification_of_Germany |
| Berlin Conference, 1884 | **Effect reworded.** Nov 1884 to Feb 1885; no African ruler invited. Historians warn against saying the conference itself partitioned Africa (only the Congo borders were set there). The row now says the race for claims quickened and that by 1914 nearly all of Africa was under European rule (about 90 per cent). | https://en.wikipedia.org/wiki/Berlin_Conference ; CED 7.6 |
| Dreyfus affair, 1894 | Kept, with one part resting on the CED only: conviction Dec 1894, exoneration 1906; the article fetched mentions the 1905 separation law in passing and not Zionism. The CED names Zionism and Herzl as a response to antisemitism of this kind. | https://en.wikipedia.org/wiki/Dreyfus_affair ; CED 7.2 |
| new imperialism | Kept. Markets and materials, rivalry, new technology; China in spheres of influence, not colonies. | https://en.wikipedia.org/wiki/New_Imperialism ; CED 7.6 |

Wrong answers replaced in topic 7 (4):
- Origin of Species, description 1 ("Darwin argued that living things inherit the traits their parents acquire in life"): Darwin did accept this in the Origin, chapter V, and more in later editions (same article). Replaced with catastrophism, which he did not hold.
- unification of Germany, cause 1 ("the liberal revolutions of the Frankfurt Parliament"): a failed attempt that historians still count as a step. Replaced with a false success.
- Berlin Conference, cause 3 ("Britain's wish to abolish slavery within Africa"): the General Act carries an anti-slavery article that helped win public support. Replaced.
- new imperialism, cause 2: was a part of cause 1 word for word (rulers' invitation), so two choices said the same thing. Replaced.

## Topic 8. World War I & the Interwar Years (9 rows checked)

| Row | Verdict | Sources |
|---|---|---|
| assassination of Franz Ferdinand, 1914 | **Description corrected.** Princip was a Bosnian Serb, a subject of Austria-Hungary, not a Serbian; the victim was heir to the Austro-Hungarian throne. | https://en.wikipedia.org/wiki/Assassination_of_Archduke_Franz_Ferdinand ; CED 8.2 |
| Battle of the Somme, 1916 | Kept. 1 July to 18 Nov 1916; 57,470 British casualties on the first day; about six miles gained. "Became a symbol of futility" is how it was remembered; historians such as Sheffield dispute that it was futile, and the row does not say it was. | https://en.wikipedia.org/wiki/Battle_of_the_Somme |
| Bolshevik Revolution, 1917 | Kept. 7 Nov 1917 (25 Oct old style). | https://en.wikipedia.org/wiki/October_Revolution ; OpenStax World History 2 ch. 11 |
| Treaty of Versailles, 1919 | Kept. Signed 28 June 1919, in force 10 Jan 1920; article 231; reparations; 65,000 square km and 7 million people lost. | https://en.wikipedia.org/wiki/Treaty_of_Versailles ; CED 8.4 |
| League of Nations, 1920 | Kept. Founded 10 Jan 1920, but the Covenant was Part I of the treaty signed in June 1919, so the League and the treaty are kept apart in chronology questions. Germany joined 1926, the USSR 1934. | https://en.wikipedia.org/wiki/League_of_Nations |
| March on Rome, 1922 | Kept. 28 to 31 Oct 1922; the king refused the state of siege; Fascists had 35 seats in 1921. | https://en.wikipedia.org/wiki/March_on_Rome ; CED 8.6 |
| German hyperinflation, 1923 | **Cause reworded.** The article says historians disagree about how far reparations caused it; agreed is that the state printed money to cover war debt, reparations and the Ruhr struggle. The row now says that. Began 1922, peak Nov 1923, so kept apart from the March on Rome in chronology. The effect (savings wiped out, faith in Weimar weakened) is the usual account; the article says debts were wiped out and politics unstable but does not discuss savers. | https://en.wikipedia.org/wiki/Hyperinflation_in_the_Weimar_Republic |
| Great Depression, 1929 | Kept. The cause given (crash, American loans withdrawn) is the CED's. The article says causes are disputed (gold standard, money supply); the row gives the channel to Europe, which is not disputed. | https://en.wikipedia.org/wiki/Great_Depression ; CED 8.5 |
| collectivization of Soviet agriculture | Kept. Main drive from Nov 1929; 5.7 to 8.7 million famine deaths 1932 to 1933, centred on Ukraine, with Kazakhstan. | https://en.wikipedia.org/wiki/Collectivization_in_the_Soviet_Union ; CED 8.6 |

Wrong answers replaced in topic 8 (8):
- Somme, effect 1 ("the German army was forced to retreat from France"): Germany did pull back some 25 miles to the Hindenburg Line in March 1917 (same article). Now plainly false.
- Versailles, description 1 ("divided Germany into zones occupied by the victors"): the Rhineland was occupied in zones for fifteen years (same article). Description 3 ("dissolved the Austrian and Ottoman empires"): true of the Paris settlement as a whole. Both replaced.
- League of Nations, description 1: was NATO (a row of topic 10). Replaced.
- March on Rome, cause 2: repeated cause 1. Replaced with a false 1921 landslide.
- hyperinflation, description 1: was the Depression in Germany (falling prices, millions jobless). Replaced.
- Great Depression, description 1: was the hyperinflation row. Cause 1: named "the collapse of the British pound", and sterling's fall in 1931 was part of the crisis. Both replaced.

## Topic 9. World War II & the Holocaust (9 rows checked)

| Row | Verdict | Sources |
|---|---|---|
| Hitler appointed chancellor, 1933 | Kept. 30 Jan 1933 by Hindenburg; Papen and the conservatives thought they could "tame" him; 37.3 per cent in July 1932, never a majority. | https://en.wikipedia.org/wiki/Adolf_Hitler%27s_rise_to_power ; CED 8.6 |
| Nuremberg Laws, 1935 | Kept. 15 Sept 1935; citizenship law and the ban on marriage. | https://en.wikipedia.org/wiki/Nuremberg_Laws ; CED 8.9 |
| Spanish Civil War, 1936 | Kept. 17 July 1936 to 1 April 1939, so kept apart in chronology from Munich (1938) and the Nazi-Soviet Pact (August 1939). | https://en.wikipedia.org/wiki/Spanish_Civil_War ; CED 8.7 |
| Munich Agreement, 1938 | Kept. 30 Sept 1938; about three million people in the Sudetenland; Prague occupied 15 March 1939. | https://en.wikipedia.org/wiki/Munich_Agreement ; https://en.wikipedia.org/wiki/Appeasement |
| Nazi-Soviet Pact, 1939 | Kept. 23 Aug 1939; secret protocol; Poland invaded 1 and 17 Sept. | https://en.wikipedia.org/wiki/Molotov%E2%80%93Ribbentrop_Pact |
| Wannsee Conference, 1942 | Kept. 20 Jan 1942; the decision had been taken, the meeting coordinated the ministries; hundreds of thousands already shot. | https://en.wikipedia.org/wiki/Wannsee_Conference ; CED 8.9 |
| Battle of Stalingrad, 1942 | Kept. 17 July 1942 to 2 Feb 1943. Same year as Wannsee, so the two are never asked against each other. | https://en.wikipedia.org/wiki/Battle_of_Stalingrad |
| D-Day landings, 1944 | Kept. 6 June 1944; second front promised at Tehran. The article fetched does not mention Paris; "France was liberated" in the months after is common knowledge and was not separately looked up. | https://en.wikipedia.org/wiki/Normandy_landings |
| Yalta Conference, 1945 | Kept. 4 to 11 Feb 1945; zones for Germany, Poland, free elections promised and not held. | https://en.wikipedia.org/wiki/Yalta_Conference ; CED 9.3 |

Wrong answers replaced in topic 9 (5):
- Hitler as chancellor, description 1: reworded (it said he "seized power in a failed uprising", which contradicts itself). Cause 3: contained cause 1 (the prosperity of the 1920s). Trimmed.
- Spanish Civil War, cause 2 ("an invasion of Spain by Italian and German armies"): Italy and Germany did send troops and aircraft (same article). Replaced.
- Munich Agreement, description 3: was the Nazi-Soviet Pact row. Replaced.
- Wannsee, cause 2 ("Germany's need for Jewish labor"): the minutes do speak of labor columns in the East (same article). Replaced; the article says Hungary resisted German interference until 1944, so the new one is false.

## Topic 10. The Cold War & Contemporary Europe (9 rows checked)

| Row | Verdict | Sources |
|---|---|---|
| Marshall Plan, 1948 | **Effect reworded.** Speech 5 June 1947, act signed 3 April 1948, about 13.3 billion dollars. The article says most historians hold that recovery was already under way and the plan sped it; the row now says so. Aid ran to 1951 or 1952, so the row is kept apart from NATO (1949) in chronology. | https://en.wikipedia.org/wiki/Marshall_Plan ; CED 9.2 |
| NATO, 1949 | Kept. 4 April 1949, twelve members; Brussels treaty and the Czech coup in the background; Warsaw Pact 1955. The Berlin blockade is not on the page fetched; the CED and OpenStax (ch. 14) give it. | https://en.wikipedia.org/wiki/NATO ; CED 9.3 |
| Hungarian uprising, 1956 | Kept. 23 Oct to Nov 1956; Nagy announced withdrawal from the Warsaw Pact 1 Nov; second Soviet attack 4 Nov. | https://en.wikipedia.org/wiki/Hungarian_Revolution_of_1956 ; CED 9.4 |
| Treaty of Rome, 1957 | Kept. 25 March 1957, six states, in force 1958. | https://en.wikipedia.org/wiki/Treaty_of_Rome ; CED 9.10 |
| building of the Berlin Wall, 1961 | Kept. 13 Aug 1961; about 3.5 million had left by then. | https://en.wikipedia.org/wiki/Berlin_Wall |
| Prague Spring, 1968 | Kept. Jan to 21 Aug 1968; Dubček pledged loyalty to the Warsaw Pact; Brezhnev Doctrine. | https://en.wikipedia.org/wiki/Prague_Spring ; CED 9.4 |
| Solidarity, 1980 | Kept. Gdańsk, August 1980; price rises; martial law Dec 1981 imposed by the Polish government, no Soviet invasion. | https://en.wikipedia.org/wiki/Solidarity_(Polish_trade_union) |
| fall of the Berlin Wall, 1989 | Kept. 9 Nov 1989; the Soviet Union did not intervene; reunification 3 Oct 1990. | https://en.wikipedia.org/wiki/Berlin_Wall ; CED 9.7 |
| Maastricht Treaty, 1992 | Kept. Signed 7 Feb 1992 by twelve states, in force 1 Nov 1993; euro 1 Jan 1999; British and Danish opt-outs. | https://en.wikipedia.org/wiki/Maastricht_Treaty ; CED 9.10 |

Wrong answers replaced in topic 10 (6):
- Marshall Plan, cause 1 ("western Europe's rapid recovery"): too close to the row's new effect. Replaced.
- Hungarian uprising, description 1: was the Prague Spring row. Replaced.
- Treaty of Rome, description 2: was the euro (the stated effect of the Maastricht row). Description 3: was NATO (a row). Replaced, the second with the Coal and Steel Community of 1951, which is not a row.
- building of the Berlin Wall, description 3: was the fall of the Wall (a row). Replaced.
- Prague Spring, description 3: was Solidarity (a row). Replaced.

**Step 1 and 2 totals: 90 rows checked, 15 rows corrected (16 fields), 48 wrong answers replaced** (7 more were replaced in step 5, see there). All 810 wrong answers were read
against the row's sources; those not listed were judged false on those sources.

## Step 3. The ten source passages and their questions

Each passage is labelled in the app as "a historian's interpretation, written for this practice set", so it may argue a case;
the facts it rests on were checked. All ten read as a single historian's argument with a thesis in the last or first sentence;
none was found to read as machine-written, and none copies a published text that I could find. Every question was re-read for
a single defensible answer after the changes below.

| Passage | Claims checked | Change |
|---|---|---|
| Renaissance | Petrarch in orders; humanists as secretaries and chancellors; the five subjects; Erasmus and the New Testament. https://en.wikipedia.org/wiki/Renaissance_humanism | None. |
| Reformation | Hus burned 1415 (https://en.wikipedia.org/wiki/Martin_Luther). "Some three hundred states" and "hundreds of editions within three years" could not be confirmed from any page that loaded. | **Two sentences changed** to what the sources say: a patchwork of principalities, bishoprics and free cities (OpenStax World History 2, "The Long-Term Effects of Global Transformation": "a patchwork of semiautonomous principalities"); and the theses read across Germany within weeks of translation (Martin Luther article: "within two weeks"). |
| Absolutism | Offices bought and multiplied by Louis XIV to raise money (https://en.wikipedia.org/wiki/Venal_office); nobles "compelled and seduced" to court (https://en.wikipedia.org/wiki/Louis_XIV). That office-holders could not be dismissed without repayment is the standard account and was not on the page fetched. | None. |
| Enlightenment | Geoffrin's salon 1750 to 1777; Wollstonecraft 1792; de Gouges 1791; Rousseau on girls' education (Émile) not looked up. The claim that Geoffrin "helped pay for the Encyclopédie when its publishers ran short" is not on her page or the Encyclopédie's or Diderot's. | **Sentence changed** to what her page records: she paid allowances to d'Alembert and other writers (https://en.wikipedia.org/wiki/Madame_Geoffrin). In question 3, three wrong options now rest on fetched facts: Catherine bought Diderot's library in 1766 (https://en.wikipedia.org/wiki/Denis_Diderot); the first volume of the Encyclopédie; Joseph II's toleration. The Pompadour and Maria Theresa options were unsourced here and were dropped. |
| French Revolution | Third Estate: two-thirds with legal training, almost half office-holders, no peasants (https://en.wikipedia.org/wiki/French_Revolution); cahiers asked for regular Estates and equal taxes and "were not meant to directly challenge the Ancien Régime" (https://en.wikipedia.org/wiki/Estates_General_of_1789 , https://en.wikipedia.org/wiki/Cahiers_de_dol%C3%A9ances); Great Fear 22 July to 6 August, a rumoured aristocratic "famine plot", manor records burned, 4 August to calm the countryside (https://en.wikipedia.org/wiki/Great_Fear). | **Four changes.** "The men who met at Versailles" were not mostly lawyers (half of them were clergy and nobles): now "the deputies of the Third Estate". "An end to arbitrary arrest" (not on the pages) dropped. "Bread cost more than in living memory" (not confirmed) is now "two bad harvests had made bread dear". The rumour is now the plot to starve the people and burn the crops, which the source gives, in place of "hired brigands", which it does not. Question 3's answer no longer claims the cahiers "expressed loyalty to the king" (not on the pages) but that they proposed reforms and did not call for an end to the monarchy. |
| Industry | Real wages flat 1790 to 1840 (Allen), up 12 per cent 1780 to 1840 (Feinstein): https://en.wikipedia.org/wiki/Engels%27_pause . Public Health Act 1848. The figure "about half as long" for a laborer's child in Manchester or Liverpool comes from Chadwick's 1842 tables, but no page that loaded gives the numbers. | **Sentence changed**: it now cites cholera and typhoid in crowded, undrained streets and Chadwick's finding that life expectancy varied with class and residence (https://www.parliament.uk/about/living-heritage/transformingsociety/livinglearning/coll-9-health1/health-02/ ; https://en.wikipedia.org/wiki/Life_in_Great_Britain_during_the_Industrial_Revolution). Question 3's answer ("more meat, sugar and cloth by 1850", unconfirmed) is now Lindert and Williamson's estimate that real wages nearly doubled between 1819 and 1851 (same Wikipedia page). Two option notes and one stem reworded to match. |
| Nationalism | Three wars; 18 Jan 1871; SPD first in votes in 1890 with 19.75 per cent but 35 seats to the Centre's 107 (https://en.wikipedia.org/wiki/1890_German_federal_election). | **Sentence corrected**: "the largest party in Germany was socialist" was true of votes, not seats (not until 1912). Now "the socialists were winning more votes than any other party". Question 3 asked how Bismarck "responded" to a result that came a month before his dismissal; it now asks how he responded to the growth of the party. |
| World War I | 65,000 square km and 7 million people (about an eighth and a tenth of 1913 Germany); Brest-Litovsk took 34 per cent of Russia's population; about 20 billion marks paid of 132 billion, with 27 to 38 billion borrowed, mostly American. https://en.wikipedia.org/wiki/Treaty_of_Versailles ; https://en.wikipedia.org/wiki/Treaty_of_Brest-Litovsk ; https://en.wikipedia.org/wiki/World_War_I_reparations | None. |
| World War II | Military advisers' pessimism and fear of bombing in 1938; the dominions except New Zealand against war over Czechoslovakia; three million in the Sudetenland; Prague 15 March 1939. https://en.wikipedia.org/wiki/Neville_Chamberlain%27s_European_Policy ; https://en.wikipedia.org/wiki/Munich_Agreement | None. |
| Cold War | Schuman Declaration 9 May 1950; Treaty of Paris 18 April 1951, six states; Britain applied 1961 and 1967, vetoed both times, joined 1973. West Germany's motive (equality) is the standard account, not on the page. https://en.wikipedia.org/wiki/European_Coal_and_Steel_Community ; https://en.wikipedia.org/wiki/Accession_of_the_United_Kingdom_to_the_European_Communities | None. |

Passages changed: 5 of 10 (9 sentences), with 7 question lines changed to match.

## Step 4. Chronology questions

How the family picks: it samples 4 developments of one topic that carry a year and have no digits in their names (3 for the
hard tier); easy keeps the draw with the widest gap between first and second, medium the narrowest. It skipped a draw only
when two years were equal. That left pairs whose real dates overlap although their listed years differ, and the medium tier
prefers close pairs. Found by reading the rows against their sources:

- Council of Trent (1545 to 1563) against the Peace of Augsburg (1555): "latest" had two answers.
- personal rule of Louis XIV (1661 to 1715) against the revocation (1685), the Glorious Revolution (1688), St. Petersburg (1703) and Utrecht (1713 to 1715).
- the Encyclopédie (1751 to 1772) against The Social Contract (1762).
- Haitian Revolution (1791 to 1804) against the Terror, Brumaire and the Napoleonic Code.
- Treaty of Versailles (signed June 1919) against the League (Covenant signed with it; founded January 1920).
- German hyperinflation (1922 to 1923) against the March on Rome (October 1922).
- Spanish Civil War (1936 to 1939) against Munich (1938) and the Nazi-Soviet Pact (August 1939).
- Marshall Plan (1947 to 1952) against NATO (1949).
- printing press (about 1440 to 1455) against the fall of Constantinople (1453); founding of the Jesuits (vows 1534, approval 1540) against the Act of Supremacy (1534); unification of Italy (wars from 1859, Rome 1870) against the Origin of Species (1859).

Fix: `euro_gen.py` now carries `_SPAN`, the real first and last year of each development that lasted longer than its listed
year (30 rows, each from the sources above), and `_overlap()`. A draw is skipped when any two spans touch, which also covers
equal years. Checked by `(workspace) verify/eurotools/chrono_check.py`: 300 draws for each tier of each topic,
9,000 questions, none with an overlapping pair. One consequence: "the personal rule of Louis XIV" overlaps everything in its
topic but the Civil War, so it no longer appears in chronology questions (it still appears in the other three families).

## Step 5. Coverage against the nine units of the CED, and 20 rows added

Compared the ten topics with CED topics 1.1 to 9.15. Required developments that had no row:

| Unit | Missing before | Added now (source) |
|---|---|---|
| 1 | Northern Renaissance and Christian humanism (1.3); the slave trade (1.9); the commercial revolution and price rise (1.10) | **the Northern Renaissance** (https://en.wikipedia.org/wiki/Northern_Renaissance ; CED 1.3). **the Atlantic slave trade**: about 12.5 million embarked; labor for plantations after Indigenous deaths (https://en.wikipedia.org/wiki/Atlantic_slave_trade ; CED 1.9) |
| 2 | Calvin and Calvinism, Anabaptists (2.3); the wars of religion themselves, above all the Thirty Years' War (2.4); witchcraft, family and popular culture (2.6); Mannerism and Baroque (2.7) | **Calvin's reform of Geneva, 1541**: return and Ecclesiastical Ordinances, Consistory, over 100 ministers sent to France (https://en.wikipedia.org/wiki/John_Calvin). **the Thirty Years' War, 1618**: 1618 to 1648, 4.5 to 8 million dead, France against the Habsburgs from 1635 (https://en.wikipedia.org/wiki/Thirty_Years%27_War). **the European witch hunts**: about 100,000 tried, 40,000 to 60,000 executed, about 80 per cent women (https://en.wikipedia.org/wiki/Witch_trials_in_the_early_modern_period) |
| 3 | Agricultural Revolution and the putting-out system (3.3); Poland's partition and the siege of Vienna (3.6); Peter the Great's reforms beyond the new capital (3.7) | **the Agricultural Revolution** (https://en.wikipedia.org/wiki/British_Agricultural_Revolution). **the partitions of Poland, 1772**: 1772, 1793, 1795; liberum veto; gone for 123 years (https://en.wikipedia.org/wiki/Partitions_of_Poland) |
| 4 | Bacon and Descartes on method, anatomy and medicine (4.2); Voltaire, Diderot, Beccaria, Wollstonecraft as rows (4.3); population, consumption and inoculation (4.4) | **Bacon's Novum Organum, 1620** (https://en.wikipedia.org/wiki/Novum_Organum). **Voltaire's campaign for toleration**: Calas, the Treatise on Tolerance, verdict overturned 1765; a deist, not an atheist (https://en.wikipedia.org/wiki/Voltaire) |
| 5 | Britain's commercial rise (5.2, 5.3); the Civil Constitution, the levée en masse, women in the Revolution (5.4, 5.5); the Continental System and nationalist reaction (5.6); Romanticism (5.8) | **the rise of Romanticism** (https://en.wikipedia.org/wiki/Romanticism). **the Continental System, 1806**: Berlin Decree 21 Nov 1806 to April 1814 (https://en.wikipedia.org/wiki/Continental_System) |
| 6 | The Concert of Europe and conservatism (6.5); revolts of the 1820s and 1830 (6.6); liberalism, Chartism, early feminism, abolition (6.7); the Irish famine | **the Concert of Europe** (https://en.wikipedia.org/wiki/Concert_of_Europe). **the Chartist movement, 1838**: six points, three petitions rejected, five points later enacted (https://en.wikipedia.org/wiki/Chartism) |
| 7 | Mass politics, parties and women's suffrage (7.2); Russia's reforms and 1905 (7.3); Freud, Nietzsche, Einstein and modernism (7.5, 7.8); the Balkan crises and the alliance system | **the Russian Revolution of 1905** (https://en.wikipedia.org/wiki/1905_Russian_Revolution). **the campaign for women's suffrage**: NUWSS 1897, WSPU 1903, votes in 1918 and 1928 (https://en.wikipedia.org/wiki/Women%27s_suffrage_in_the_United_Kingdom) |
| 8 | Total war and the home front; the Russian civil war and NEP (8.3); the Five-Year Plans and the purges (8.6); the war of 1939 to 1941 in the west (8.8); culture between the wars (8.10) | **the New Economic Policy, 1921** (https://en.wikipedia.org/wiki/New_Economic_Policy). **the Great Purge**: 1936 to 1938, 681,692 recorded executions, 3 of 5 marshals (https://en.wikipedia.org/wiki/Great_Purge). **the fall of France, 1940** (https://en.wikipedia.org/wiki/Battle_of_France) |
| 9 | Decolonization (9.9); the welfare state (9.6); Khrushchev and Gorbachev's reforms and the end of the USSR (9.4, 9.7); Yugoslavia (9.5); feminism (9.8); migration (9.11) | **the independence of Algeria, 1962**: 1954 to 1962, Évian, about 900,000 settlers left (https://en.wikipedia.org/wiki/Algerian_War). **the dissolution of the Soviet Union, 1991**: 26 Dec 1991, fifteen states (https://en.wikipedia.org/wiki/Dissolution_of_the_Soviet_Union) |

Still missing after this round (not added; the cap was 20): the commercial and price revolution; Baroque art; the consumer
revolution and population growth of the eighteenth century; the Civil Constitution of the Clergy and the levée en masse; the
revolutions of 1830 and Greek independence; the Irish famine; Freud, Nietzsche and modernism in the arts; the alliance system
and Balkan wars before 1914; the home front of 1914 to 1918; the Five-Year Plans; Gorbachev's reforms as a row of their own;
the wars in Yugoslavia; the welfare state; second-wave feminism; postwar migration.

Each new row has three wrong descriptions, causes and effects in `wrong_euro.py` (180 new wrong answers), each false on the
page cited for its row. Groups after the additions: every topic keeps at least three groups and no group holds more than
five rows. Five of the new rows last several years and were given spans, so the chronology rule covers them
(Thirty Years' War 1618 to 1648, partitions 1772 to 1795, Continental System 1806 to 1814, Chartism 1838 to 1848, NEP 1921 to 1928).

Seven older wrong answers were replaced because the new rows made them true of a row: Ninety-five Theses descriptions 2 and 3
(Calvin; Erasmus), Principia description 3 (Bacon), Spirit of the Laws description 3 (Voltaire), industrial cities
description 3 (slave-trade ports), collectivization description 1 (NEP), revolutions of 1848 description 3 (the 1905 revolution).

## Final state

- Rows: 90 checked, 15 corrected (16 fields), 20 added: 110 rows.
- Wrong answers: 810 read against sources, 55 replaced (48 in steps 1 and 2, 7 in step 5); 180 written for the new rows. Three others reworded without change of sense.
- Passages: 10 checked, 5 changed (9 sentences, 7 question lines).
- Chronology: `_SPAN` (35 rows) and `_overlap()` added; 9,000 drawn questions, none with overlapping dates.
- Balance (`hstat.py euro_gen wrong_euro`): right answer longest d 0.24, c 0.18, e 0.24 (n 110); shortest d 0.15, c 0.04, e 0.08.
- `python3 tools/generate_content.py --exam apeuro`: 720 questions written. `validate_content.py --exam apeuro`: all checks passed. `tools.tests.test_batch3.EuropeanHistoryTests`: 4 tests OK.
- `content/exams/apeuro/` was regenerated by those runs and shows as modified; `assets/content/` was not touched. Nothing committed or pushed.

## What remains uncertain or was not done

- One source per row in most cases. Wikipedia was the main source because britannica.com is refused, WebSearch returns no text here, and fetches of ushmm.org stalled. The CED and OpenStax were second sources where they cover the point. Rows resting on the CED alone for part of their content: rise of the middle class; Dreyfus affair (the Zionism and church-and-state half of its effect).
- Not confirmed on any page that loaded, kept as standard account: French debt after the Seven Years' War; "France was liberated" after D-Day; savings wiped out by the German hyperinflation; office-holders under Louis XIV could not be dismissed; West Germany's motive in 1950; Rousseau on girls' education; the Maginot Line in the fall-of-France cause.
- Reasons marked "(not looked up)" in the replaced-wrong-answer lists are judgments from general knowledge that the old wrong answer was defensible. Removing a doubtful wrong answer is safe either way; each replacement was checked false.
- The 755 wrong answers left unchanged were each read against the facts gathered for their row, not each looked up separately.
- Chadwick's figures (laborers' average age at death in Manchester against a rural county) could not be loaded, so the industry passage no longer gives a ratio. If the owner can supply the 1842 table, the sharper sentence could return.
- "The personal rule of Louis XIV" now appears in chronology only with the Civil War and the partitions of Poland.
- New rows sit at the end of each topic's table, so lesson cards (first eight rows) are unchanged and do not show them.
- Docs: `PROGRESS.md` line 96 ("The 90 European History dates and descriptions re-read; six passage ...") is out of date. `docs/question-rules.md` could gain a rule: a chronology question must not pair developments whose real dates overlap, not only those with equal listed years.
