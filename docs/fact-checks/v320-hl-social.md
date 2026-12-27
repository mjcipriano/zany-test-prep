# Hard-tier teaching screens: Psychology, Government, Human Geography, the three histories, the two English courses (27 December 2026)

Scope: 192 screens for 96 skills in `tools/content_gen/hard_lessons_psych.py`, `_gov.py`, `_hug.py`,
`_history.py` and `_english.py`.

## How sources were read

The screens were written while no web page could be opened. On the evening of 27 December 2026 the pages of the College
Board, the Library of Congress, Avalon, the National Archives and Wikipedia could be, and every line that had rested on a
search summary was read on a page, except where a row still says "search". What was used:

- **OpenStax, read in full text.** The books' source files were cloned from github.com/openstax and searched
  locally: *U.S. History* (`osbooks-us-history`), *World History* volumes 1 and 2 (`osbooks-world-history`),
  *American Government 4e* (`osbooks-american-government`), *Psychology 2e* (`osbooks-psychology`). Section numbers
  below count the chapters of each book; the online edition is at openstax.org/books. No wording was taken from them.
- **Earlier checks in this repository**, made when pages could be read: `fact-us.md`, `fact-world.md`, `dec16-euro.md`,
  `hist-*.md`, `hard-ap.md`, `frq-social.md`, `frq-history.md`, and the reports in `docs/gaps/`.
- **The page itself**, marked "read" (Wikipedia unless another site is named), 27 December 2026.
- **WebSearch**, marked "search": the search tool's summary of the page named, not the page.

## The course descriptions and the exam pages (all read 27 December 2026)

PDFs at https://apcentral.collegeboard.org/media/pdf/...: `ap-psychology-` (effective Fall 2024, file of October 2025),
`ap-us-government-and-politics-` (Fall 2026), `ap-human-geography-` (Fall 2020, still the current one), `ap-us-history-`,
`ap-world-history-modern-`, `ap-european-history-` (all Fall 2026), `ap-english-language-and-composition-`,
`ap-english-literature-and-composition-course-and-exam-description.pdf` (Fall 2024). Exam pages:
https://apcentral.collegeboard.org/courses/ (course) `/exam`.

| Course | Multiple choice, May 2027 | Free response | App |
|---|---|---|---|
| Psychology (14 May) | 75 in 90 minutes; units 15-25% each; Concept Application 65%, Research Methods 25%, Data 10% | Article Analysis 7 points, 25 minutes, six parts; Evidence-Based 7 points, 45 minutes | **part D corrected**, see below |
| Government (4 May) | 55 in 80 minutes; five data sets of 2-3, two text sets of 3-4, three visual sets of 2, about 30 alone | 3, 4, 4 and 6 points; 20, 20, 20 and 40 minutes | agrees |
| Human Geography (3 May) | 60 in 60 minutes; unit 1 8-10%, others 12-17%; 30-40% with a stimulus; five skill categories, scale analysis 13-20% | three of 7 points, 75 minutes: no stimulus, one, two | **said now**: the sample questions have five choices, ours four |
| U.S. (7 May), World (6 May), European History (4 May) | 55 in 55 minutes, "typically appearing in sets of three to four" | three required short answers in 40 minutes; one document-based question (7 points, 60 minutes); one required long essay (6 points, 40 minutes) | **corrected**: the introduction to the three practice tests said that every question belongs to a set |
| Language (12 May) | 45 in 60 minutes, sets of 11-14, 11-14, 7-9, 7-9 and 4-6 | three essays, 1 + 4 + 1 points | agrees |
| Literature (5 May) | 55 in 60 minutes, five sets of 8-13, at least two of prose and two of poetry; more texts from the 20th century on than before it | three essays, 1 + 4 + 1 points | agrees |

- The clarifications to each description were read too (`...-course-and-exam-description-clarifications.pdf`). The histories: three required
  short answers and one required long essay from May 2027, as in the app. Psychology (October 2025): part D of the Article Analysis
  Question now asks for a guideline **and** how it was applied. Both of our tasks asked only for the second; the prompt now asks for both.
  Geography, Language and Literature: nothing that touches the app.
- Number of choices. https://apcentral.collegeboard.org/courses/how-ap-develops-courses-and-exams/course-changes-overview lists the change from
  five to four for the two English courses only. The Human Geography description has (A) to (E) in its samples; the other seven have
  (A) to (D). No page says how many the Geography exam of May 2027 will have. (Microeconomics and Macroeconomics: the same question, not
  looked at here.)
- The document-based rubric: thesis 1, context 1, evidence 3 (three documents; four in an argument; one fact from outside), sourcing of two
  documents 1, complexity 1. The long essay: thesis 1, context 1, evidence 2, reasoning 1, complexity 1. The essay for Government: claim
  1, evidence 3, reasoning 1, reply to another view 1. The app's guides have these rows.
- The shares by unit in each `exam.yaml` lie inside the ranges printed (U.S. History 4-6, 6-8, 10-17 and 4-6%; World 8-10 and 12-15%; European 10-15%).
- Small disagreement between two College Board texts: the Human Geography description says that two of the three free-response questions
  use scale analysis, the exam page says at least one. The app says neither.
- The skills behind the screens (four science practices; Government's SCOTUS application and source analysis; five categories in
  Geography; six historical thinking skills; eight categories in Language, seven in Literature) are as printed.

### Government: required cases and documents for 2026-27

- Required cases: 14, the ones in the app. *Shaw v. Reno* is one of them. The description (page 30) states its holding with "if race is the only
  factor used in creating the district", so the screen now says "a district that only race can explain".
- Required documents: 13. The clarifications "to be implemented for Fall 2026" (file of 19 May 2026,
  https://apcentral.collegeboard.org/media/pdf/ap-us-government-and-politics-course-and-exam-description-clarifications-effective-fall-2026.pdf) add the Emancipation
  Proclamation, *Federalist* No. 39, the Gettysburg Address and *The Wealth of Nations*. Twelve
  have a row in `gov_gen.py`; the thirteenth, the Constitution, runs through the whole course.
- Words that the course's questions and essays quote were found on https://avalon.law.yale.edu (*Federalist* Nos. 39, 51 and 78; the Maryland act of 1649,
  with its line on the Trinity) and https://www.archives.gov/milestone-documents/emancipation-proclamation ("are, and henceforward shall be free").
- Neither text mentions *Louisiana v. Callais* or a change to the Voting Rights Act. The description still says that the act "prohibits
  racial discrimination in voting" and speaks of "cases that limit and prohibit majority-minority districting" (3.12).
- *Louisiana v. Callais*, 29 April 2026, 6 to 3 (https://en.wikipedia.org/wiki/Louisiana_v._Callais, read): Louisiana's map with a second majority-Black
  district was an unconstitutional racial gerrymander, because the Voting Rights Act had not required it. Section 2 was not struck
  down, but claims under it became harder to win. *Shelby County v. Holder* (2013) had ended advance approval of
  election changes (https://en.wikipedia.org/wiki/Voting_Rights_Act_of_1965, read). The screens on Congress and on civil rights now
  say so, each in one neutral sentence. The questions on *Shaw* and on the act describe what was decided in 1993 and 1965 and stay as they were.
- Cloture is "a vote, requiring 60 senators, to end debate **on a bill**": for nominations a simple majority has been enough since
  2013 and 2017 (https://en.wikipedia.org/wiki/Filibuster_in_the_United_States_Senate, read).

## The screens

Every case, scene, person and data set in a worked example is invented and says so ("Invented case", "Written for this
lesson"), except where a row below names the source. Arithmetic is worked again in
`tools/tests/test_hard_lessons_social.py`.

## Years

Each year stands beside its event in the test's tables (GOV, US, WORLD, EURO), typed from these places. A year moved to
another event fails the test.

| Years | Source |
|---|---|
| Marbury 1803, McCulloch 1819, Schenck 1919, Brown 1954, Engel 1962, Gideon 1963, Civil Rights Act 1964, Voting Rights Act 1965, Tinker 1969, New York Times 1971, Yoder and Title IX 1972, Lopez 1995, McDonald and Citizens United 2010 | OpenStax American Government 2.3, 3.3, 4.2, 4.3, 6.1 to 6.3, 7.2, 7.3, 9.3, 15.1 |
| Baker v. Carr 1962, Shaw v. Reno 1993, Shelby County 2013, Callais 2026 | read: Government course description, page 30; Wikipedia |
| Tordesillas 1494, Aztec defeat 1521, New Laws 1542, St. Augustine 1565, Jamestown 1607, Burgesses 1619, Mayflower Compact 1620, Massachusetts Bay 1630, Navigation Ordinance 1651, King Philip's War 1675, Bacon 1676, Pueblo Revolt 1680, Stono 1739, code of 1740 | OpenStax U.S. History 2.1, 2.3, 3.1, 3.3, 4.1, 4.3; World History 8.1 |
| Headrights 1618 | OpenStax 3.3 (the system, fifty acres); the year from the app's checked row (`fact-us.md`) |
| Valladolid 1550, Maryland Toleration Act 1649 | read |
| 1754 to 1798: war with France, Proclamation 1763, Stamp Act 1765, Massacre 1770, Tea Act 1773, Coercive Acts 1774, fighting 1775, Common Sense January 1776, Declaration 1776, Saratoga 1777, Articles in force 1781, Paris 1783, Shays 1786, Convention and Ordinance 1787, Bill of Rights 1791, Whiskey Rebellion 1794, Sedition Act 1798 | OpenStax U.S. History 4.5, 5.0 to 5.4, 6.0 to 6.2, 7.3, 7.4, 8.1 to 8.3 |
| 1803 to 1848: Louisiana 1803, Embargo 1807, War of 1812, Hartford 1814, Missouri 1820, Monroe 1823, Removal Act 1830, Nullification 1832, Trail of Tears 1838, Wilmot 1846 | OpenStax U.S. History 8.3, 8.4, 10.3, 10.4, 11.2, 11.5; American Government 16.1 (Monroe). Bank veto 1832 and Texas 1845: the app's checked rows |
| 1850 to 1877: Compromise 1850, Kansas–Nebraska 1854, Dred Scott 1857, John Brown 1859, Sumter 1861, Proclamation 1863, Thirteenth ratified December 1865, Black Codes 1865, Fourteenth 1868, Fifteenth 1870, Compromise of 1877 | OpenStax U.S. History 11.5, 14.2 to 14.4, 15.1, 15.3, 16.1, 16.2, 16.4; American Government 4.1, 7.1 |
| 1877 to 1896: railroad strike 1877, Chinese Exclusion 1882, Pendleton 1883, Interstate Commerce 1887, Sherman 1890, Homestead and Omaha Platform 1892, Pullman 1894, Plessy 1896 | OpenStax U.S. History 17.5, 18.2, 18.3, 20.2, 20.3, 28.5 |
| 1906 to 1944: Food and Drug Act 1906, Triangle 1911, Federal Reserve 1913, war 1917, treaty fight 1919, Nineteenth 1920, quotas 1924, Scopes 1925, New Deal 1933 and 1935, court plan 1937, Lend-Lease March 1941, Order 9066 1942, GI Bill 1944 | OpenStax U.S. History 19.2, 21.2, 21.4, 23.1, 23.4, 24.2, 26.3, 27.1, 27.2, 28.1; quotas also `fact-us.md` |
| 1947 to 2010 (U.S.) | OpenStax U.S. History 28.2, 28.3, 28.5, 29.1 to 29.3, 31.1, 31.3, 31.4, 32.1, 32.4; Texas, NAFTA and welfare years also the app's checked rows |
| Constantinople 1453, da Gama 1498, Safavids 1501, Mughals 1526, Inca 1532, Trent 1545, companies 1600 and 1602, Tokugawa 1603, Qing 1644 | OpenStax World History 2: 3.1, 3.3, 5.2, 5.3, 6.1, 6.2, 8.1, 8.2 |
| Haiti 1791, creole revolts 1810, Opium War 1839, Taiping 1850, rebellion in India 1857, Italy 1861, Meiji 1868, Germany 1871, Berlin 1884, Adwa 1896, Boxers 1900 | OpenStax World History 2: 8.2, 10.1 to 10.3, 11.1, 11.3, 11.4, 12.4 |
| Potosí 1545, Tanzimat 1839, Jamaica's treaties 1739, end of the Congo Free State 1908 | read: Potosí; Tanzimat; Cudjoe; First Maroon War; Congo Free State |
| Xhosa 1856, Self-Strengthening 1861, Five-Year Plan 1928, OPEC 1960 | rows marked "found" in `fact-world.md` |
| 1914 to 1997 (World) | OpenStax World History 2: 14.0, 14.3, 15.1 to 15.4, 16.1, 17.1 to 17.5, 18.1, 18.2, 18.5; China's reforms of 1978 `fact-world.md` |
| Henry VIII 1534, Augsburg 1555, Nantes 1598, Thirty Years' War 1618, English Civil War 1642, Westphalia 1648, king executed 1649, Bill of Rights 1689, Spirit of the Laws 1748, Wealth of Nations 1776, Terror 1793, Directory to 1799, Factory Act 1833, Frankfurt 1848, NEP 1921, inflation 1923, Hitler 1933, Nuremberg Laws 1935, Munich 1938, Pact August 1939, Wannsee January 1942, D-Day 1944, Hungary 1956, Rome 1957, Prague 1968, Solidarity 1980 | OpenStax World History 2: 6.1, 6.3, 9.1, 9.3, 9.4, 12.1, 12.3, 15.1 to 15.3, 16.1, 16.2, 16.4, 17.4, 17.5, 18.1; U.S. History 3.3, 4.1, 4.2 (England), 8.3 (the Directory) |
| Press about 1450, The Prince 1532, Utrecht 1713, St. Petersburg 1703, Poland gone 1795, Code 1804, Continental System 1806, Russia 1812, Vienna 1815, Chartism 1838, Corn Laws 1846, Crimean War 1853, Dreyfus 1894 | `dec16-euro.md` |
| Erasmus's Greek New Testament 1516, The Social Contract 1762 | read: Novum Instrumentum omne; The Social Contract |

## Claims in the screens

| Screen | Claim | Source and result |
|---|---|---|
| psy_neurons | Impulse all or none; reuptake inhibitors keep the transmitter active longer and are not agonists in the strict sense | OpenStax Psychology 3.2 |
| psy_brain | Surgery took H.M.'s hippocampus; no new facts, but new skills without memory of learning them | OpenStax 3.4. Tracing a star in a mirror: read (Henry Molaison). Mr. Ellis is invented; "a man who meets you twice" is not H.M.'s story |
| psy_intelligence | A valid measure is reliable; the reverse need not hold | OpenStax 2.3 |
| psy_development | Cross-sectional studies mix age with cohort | OpenStax 2.2 |
| psy_social | Loafing: contributions pooled and not evaluated. Facilitation: performance can be evaluated | OpenStax 12.4. That an audience tends to hurt unpracticed work is the standard account (Zajonc 1965, cited there); worded "tends to" |
| psy_health | Alarm, resistance, exhaustion; learned helplessness; two kinds of coping | OpenStax 14.1, 14.4 |
| psy_disorders | Panic disorder: repeated unexpected attacks plus at least a month of worry | OpenStax 15.4 |
| psy_treatment | Desensitization: ranked fears paired with relaxation. Aversive conditioning: unpleasant stimulus | OpenStax 16.2 |
| gov_foundations | Federalist No. 10 and size; Brutus No. 1: people will not know or trust distant rulers | OpenStax 3.4, 22.7; Brutus: `frq-social.md` (confirmed at teachingamericanhistory.org and constitutioncenter.org); and read in the Wikipedia article on Brutus, which quotes it: citizens "will have very little acquaintance with those who may be chosen to represent them" |
| gov_federalism | Lopez: having a gun near a school is not commercial activity | read (United States v. Lopez: "not an economic activity") |
| gov_presidency | Ten days, Sundays excepted; a pocket veto cannot be overridden | `hard-ap.md`/`frq-social.md` (Constitution Annotated); read (Pocket veto) |
| gov_liberties | Schenck: people urging men to dodge the draft could be jailed. Tinker: substantial disruption | OpenStax 6.2 |
| gov_rights | Title II covers race, color, religion, national origin; hotels. The Fourteenth Amendment binds states | read: https://www.archives.gov/milestone-documents/civil-rights-act (section 201, the text of the act); OpenStax 4.1, 7.2 |
| gov_elections | Independent spending by corporations protected; gifts to candidates still limited or barred; coordinated spending counts as a contribution | OpenStax 9.3; coordination by outside groups: search (fec.gov). *NRSC v. FEC* (30 June 2026, read) struck down limits on coordinated spending by **parties**; the screen therefore speaks of "an outside group" |
| gov_congress | Shaw's holding as the course states it; Callais (2026) struck down another map | read, see the section on Government above |
| hug_agriculture | Assumptions of von Thünen's model | read (Von Thünen model); `hard-ap.md` |
| hug_urban | Burgess from Chicago, Hoyt's sectors, Harris and Ullman's nuclei | read (one article for each model) |
| hug_population | Model describes western Europe and leaves migration out | Europe: read (Demographic transition). Migration: search; `hard-ap.md` |
| hug_development | Rostow's five stages; first stage a farming society; dependency and world-systems replies | read (one article for each) |
| hug_industry | Weber: transport first, then labor and agglomeration can pull a plant away | transport and labor: read (Alfred Weber). Agglomeration: search; `hard-ap.md` |
| hug_political | "Geometric" describes shape, the other terms history, so a border can carry two | read (Border: geometric borders are straight lines; relic, subsequent and superimposed ones are named by origin). That one border can carry two labels follows from this |
| apush_p3_republic | Washington raised a militia of thirteen thousand | OpenStax 8.2 |
| apush_p5_civil_war | The Proclamation did not apply to Kentucky; the Thirteenth was ratified in December 1865 | OpenStax 15.3, 16.1 |
| apush_p6_industry_labor | Pullman cut wages in the depression of 1893 and kept rents high; injunction and troops | OpenStax 18.3 |
| apush_p6_politics_reform | Omaha Platform: government control of railroads, silver, income tax | OpenStax 20.3 |
| apush_p7_progressive_era | Reservationists, Irreconcilables, Article X | OpenStax 23.4 |
| apush_p7_depression_war | 25% to 14% by early 1937, then a rise of 5 points after spending was cut; historians debate the cause | OpenStax 26.3 |
| apush_p8_cold_war | Tet: nearly one hundred cities attacked, all points retaken | OpenStax 29.2 |
| apush_period_9 | Coalition of 34 freed Kuwait; Baghdad fell in 2003 and fighting went on | OpenStax 31.3, 32.1 |
| wh_tapestry | Aztec tribute in goods; Inca labor on roads, storehouses | OpenStax World History 1, 10.3 |
| wh_exchange | Ships waited for the monsoon to turn, and merchants settled in the ports | OpenStax 2, 3.1 |
| wh_empires | Devshirme: boys of eight to ten from Christian lands, loyal to the sultan | OpenStax 5.2 |
| wh_belief | Akbar ended the jizya. The book says 1568 and other works 1564, so no year is given | OpenStax 3.1 |
| wh_exploration | Galleons from Manila brought American silver; Ming taxes due in silver | OpenStax 3.3; read (Single whip law) |
| wh_colonial | Treaties of 1739 with the Maroons; duty to return runaways | read (First Maroon War) |
| wh_industrial | China built arsenals; Japan defeated China in 1895 | OpenStax 11.1, 11.3 |
| wh_responses | Boxers tore up rails and wires, blamed drought on foreigners, called for support of the Qing; Taiping leader and Christianity | OpenStax 11.4, 11.1; drought, floods and foreign railroads: read (Boxer Rebellion) |
| wh_wwi | Promise of independence, French in Damascus in July 1920 | OpenStax 14.3, 15.4; read (Battle of Maysalun: 24 July, Damascus the next day) |
| wh_wwii | Nazi vote 2.6% (1928) and 37.3% (July 1932) | read (the articles on the elections of 1928 and July 1932: 2.63% and 37.3%) |
| wh_decolonization | Algeria: about 984,000 settlers in 1954; war from 1954 to 1962 | OpenStax 17.4; the count (search) is not on the screen. "One person in ten" belongs to the invented Colony Q |
| eu_reformation | Augsburg left Calvinists out; Westphalia took them in | `dec16-euro.md`; read (Peace of Augsburg). The Calvinist prince is a supposition and is worded so |
| eu_industry | Chartists feared that cheap bread would bring lower wages; some workers did back repeal | read (Corn Laws: the Chartists thought that employers wanted repeal so as to cut wages) |
| eu_nationalism | Frankfurt Assembly failed in 1848; empire proclaimed at Versailles | OpenStax 9.4; `dec16-euro.md` |
| eu_wwi | Printing money for the Ruhr; savings wiped out | OpenStax 15.1; `dec16-euro.md` |
| eu_wwii | Why each side signed the pact | OpenStax 16.1 |
| eu_coldwar | Nagy announced that Hungary was leaving the Warsaw Pact; Dubček ended censorship; invasion | OpenStax 17.4 |
| English Literature | Lines of Ibsen, Joyce, Browning, Frost, Yeats, Whitman and Wilde | cut from the course's own texts; the test looks each one up |

## Not verified

- "Hard questions ask", "often" and similar remarks about the questions describe this app's hard tier (15 to 20 of each
  skill's hard questions were read before writing), not a count of released exams.
