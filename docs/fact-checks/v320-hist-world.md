# v320-hist-world: thirty more source sets for AP World History

`tools/content_gen/history_sets_world2.py`: 30 sets of three questions (8 easy, 13 medium, 9 hard), read and checked on 27 December
2026. With the first 24 sets the course has 54 sets and 162 questions, three tests of 18 sets. By unit, counted by the topic each question is
filed under: 15, 13, 20, 21, 24, 24, 15, 16 and 14, all within the bands of the exam (test: `test_units_are_in_the_bands_of_the_exam`).

The format is that of the *AP World History: Modern Course and Exam Description*, V.1, effective fall 2026
(https://apcentral.collegeboard.org/media/pdf/ap-world-history-modern-course-and-exam-description.pdf, read as extracted text): "typically
appearing in sets of three to four questions, each with one or more stimuli", with "at least one set of paired text-based stimuli"; unit weights 8–10% for
units 1, 2, 7, 8 and 9 and 12–15% for units 3 to 6. None of its sample sources is used here.

## Primary texts and where they were read

Each excerpt was cut by script from the holder's page. The paragraphs it comes from are saved in
`tools/tests/fixtures/hist_world2_sources.json`, and `test_primary_texts_are_the_saved_copies` compares them word for word. Cuts are marked
"..."; square brackets are our glosses. Footnote numbers, marginal notes and underscores were dropped, and a capital letter was changed where a cut starts mid-sentence.

| Set | Text | Copy | English version first published |
|---|---|---|---|
| kabir-songs | Kabir, Songs II and LXIX, tr. Tagore | gutenberg.org/ebooks/6519 | 1915 |
| ibn-khaldun-learning | Ibn Khaldun, Muqaddimah, two passages in Nicholson, A Literary History of the Arabs | 37985 | 1907 |
| polo-quanzhou | Marco Polo, book 2, ch. 82, tr. Yule, 3rd edition | 12410 | 1903 |
| babur-panipat | Baburnama, tr. A. S. Beveridge | 44608 | 1922 |
| hideyoshi-missionaries | Letter of 1591, in Brinkley, A History of the Japanese People | 27604 | 1915 |
| suriname-maroons | Stedman, Narrative of a Five Years' Expedition, vol. 1 | 65715 | 1796 |
| asante-king-slave-trade | Dupuis, Journal of a Residence in Ashantee | 79736 | 1824 |
| leclerc-proclamation | Bonaparte, in Franklin, The Present State of Hayti | 48920 | 1828 |
| qing-reform-decree | Bland and Backhouse, China under the Empress Dowager | 72032 | 1910 |
| casement-rubber | Casement's report (Parliamentary Paper, Africa No. 1, 1904) | 50573 | 1904 |
| kartini-letters | Letters of a Javanese Princess, tr. Symmers, letter of January 12, 1900 | 34647 | 1920 |
| mandates-national-pact, 1 | Covenant of the League of Nations, Article 22 | avalon.law.yale.edu/20th_century/leagcov.asp | 1919 |
| mandates-national-pact, 2 | National Pact, Articles 1 and 6, in Gibbons, Europe Since 1918 | gutenberg.org/ebooks/59573 | 1923 |
| tripartite-pact | Three-Power Pact, preamble and Article 3 | avalon.law.yale.edu/wwii/triparti.asp | 1940, official text of a treaty |
| human-rights-1948 | Universal Declaration of Human Rights, preamble and Article 2 | avalon.law.yale.edu/20th_century/unrights.asp | 1948, resolution of the UN General Assembly |

Notes on single texts:
- Kabir: the songs were passed on by singers, and many scholars doubt that all are his; the credit says "attributed to", and the third question is about it.
- Gibbons prints "armistice in October, 1919" (it was 1918); those words are cut.
- Bland and Backhouse: Backhouse is known to have forged a diary used in the book. The decree is a published edict of January 1901 (Wikipedia, "Late Qing reforms", dates the reform to 1901);
  the diary is not used. The Cambridge History of China (Ichiko, "Political and institutional reform, 1901-11") dates it January 29, 1901, and cites it as genuine; the forgery is chapter 17 of the same book. A second English version (Alpha History) has the same sense. Both were read in search summaries only, so the credit says "a free translation of the published edict".
- Tripartite Pact: the rule for texts after 1930 is a United States or United Nations document. This is the official English text of a treaty. The page states no terms and no source.
- Universal Declaration: Wikimedia Commons, template PD-UN-doc, quotes the UN's instruction ST/AI/189/Add.9/Rev.2, which leaves official records and
  documents with a symbol in the public domain. Avalon prints "nonselfgoverning"; that word is cut.

## Pictures

The ledger is `content/images/apworld.json`. Each was looked at 360 points wide.

| Id | Holder's page | Rights, in the holder's words |
|---|---|---|
| apworld-star-chart | loc.gov/item/2004633695 (Wu bei zhi, image 22, left page) | "free to use and reuse unless a Rights Advisory statement is present"; none is |
| apworld-golconda-siege | loc.gov/item/2021670161 | "unaware of any copyright or other restrictions in the World Digital Library Collection" |
| apworld-smallpox-codex | loc.gov/item/2021667857 (Florentine Codex, book 12, folio 53 verso) | the same |
| apworld-osuna-staffs | loc.gov/item/2021667702 (Codex Osuna, folio 9 verso) | the same |
| apworld-ueno-station-1885 | loc.gov/item/2002700137 | "No known restrictions on publication." |
| apworld-guano-1865 | Commons, "Guano Mining in Chincha Islands Peru (1865) Moulton.jpg" (Bibliothèque nationale de France) | public domain |
| apworld-colonial-troops-1917 | loc.gov/item/99613600; the item states no rights, so they are taken from the Commons page of the same scan | public domain in France (author died 1947) and the United States |
| apworld-haiphong-1954 | Commons, National Archives 521001 | public domain, work of the U.S. Navy |

Words in the pictures: the heading of the star chart (忽魯謨斯回古里國過洋牽星圖) and the label 北辰星十一指平水 were read and translated by us; Wikipedia, "Mao Kun map",
captions the same page "Stellar diagram with instructions for navigation from Hormuz to Calicut". The Spanish line on the Osuna page was read by us ("La orden que tenía el visorrey don Luis de Velasco en dar las varas a los alcaldes y alguaciles ...").
Wikipedia, "Codex Osuna", names the viceroy, the Indigenous lords and the interpreter.

## Maps

`history_maps.py` (checked in `v320-images.md`): khanates about 1300, Eurasia about 1700, Africa in 1914. No question turns on a border listed there as approximate.

## Data

| Set | Figures | Source, and how far it was seen |
|---|---|---|
| soviet-growth-table | Soviet and CIA growth rates, 1960–1985 | Wikipedia, "Era of Stagnation" (table, citing Bacon and Sandle, 2002, p. 40). The book itself was not seen |
| internet-users-table | ITU, 2005, 2010, 2023 | Wikipedia, "Template:Internet users by region"; the 2023 row and Africa's 37% confirmed in a search result that quotes the ITU report. |
| carbon-dioxide-graph | CDIAC, edition 1750–2022 | github.com/datasets/co2-fossil-by-nation (README: "freely and publicly available without copyright restrictions"); thousand tons of carbon times 44.01/12.011, worked out again in the test |

## Claims looked up ("W:" is the English Wikipedia page of that name, read as wikitext on December 27, 2026)

| Claim | Page | Result |
|---|---|---|
| Kabir: weaver, Bhakti, oral transmission, disputed dates | W: Kabir; introduction to Songs of Kabir | confirmed |
| Ibn Khaldun: born Tunis 1332; Fez, Granada; judge in Cairo 1384; book 1377 | W: Ibn Khaldun; W: Muqaddimah | confirmed |
| Great Zimbabwe: walls without mortar, Chinese pottery, beads, cattle, gold through Sofala | W: Great Zimbabwe | confirmed; a coin of Kilwa from W: Kilwa Kisiwani. One coin, according to S. Wynne-Jones citing Huffman (eprints.whiterose.ac.uk/id/eprint/142682, seen by the second reader in search), so the passage says "a coin" |
| Decline when traders opened a route along the Zambezi | W: Great Zimbabwe | confirmed; the page puts the end of the city later than older books do, so the passage says it "shrank" |
| Settlers' claim that others built it; pressure on archaeologists in Rhodesia | W: Great Zimbabwe | confirmed |
| Quanzhou: Hindu temples, mosque, Arab and Indian merchants | W: Quanzhou; W: Qingjing Mosque | confirmed |
| Sea ban of 1371 | W: Haijin | confirmed |
| Fleets to Calicut and Hormuz, 1405 to 1433 | W: Ming treasure voyages | confirmed; reasons for the end are the usual ones |
| Stars measured in fingers by Arab and Chinese sailors | W: Kamal (navigation) | confirmed |
| Ghazan's conversion, 1295; Tibetan Buddhism at the Yuan court | W: Ghazan; W: Yuan dynasty | confirmed |
| Plague: inner Asia, Caffa, the Mediterranean | W: Black Death; W: Pax Mongolica | confirmed |
| Panipat, April 21, 1526, against Ibrahim Lodi | W: First Battle of Panipat | confirmed |
| Kazan, 1552, and artillery; Moroccan victory over Songhai, 1591; retreat from Korea | W: Siege of Kazan; W: Battle of Tondibi; W: Japanese invasions of Korea | confirmed |
| Hideyoshi's unification, 1590 to 1591; Dutch and Chinese trade under the Tokugawa | W: Toyotomi Hideyoshi; W: Sakoku | confirmed |
| Golconda 1687; empire at its largest; painting made about 1750 to 1790 | Library of Congress record; W: Aurangzeb | confirmed |
| Nerchinsk 1689; Delhi sacked 1739; end of the Mughal Empire after 1857 | W: Treaty of Nerchinsk; W: Nader Shah's invasion of India; W: Mughal Empire | confirmed |
| Ndyuka treaty, October 1760; Jamaican treaties, 1738 and 1739 | W: Ndyuka people; W: Jamaican Maroons | confirmed; return of runaways also in the first |
| Stedman in Suriname, 1773 to 1777; book used by abolitionists | W: John Gabriel Stedman | confirmed |
| Britain the largest slave trader for most of the 1700s; act of 1807 | W: Atlantic slave trade; W: Slave Trade Act 1807 | confirmed |
| After abolition, slave labor in Africa for exports | W: Slavery in Africa | confirmed |
| Osei Bonsu's wars with the Fante and Gyaman | W: Osei Bonsu | confirmed |
| Smallpox before the siege of Tenochtitlan; Spanish mostly immune | W: Fall of Tenochtitlan | confirmed; Cuitláhuac "perhaps" died of it, so "probably" |
| Codex Osuna: evidence for the inquiry of 1563 to 1566, unpaid goods and work | W: Codex Osuna; Library of Congress record | confirmed |
| Toussaint's constitution of 1801, governor for life | W: Saint-Domingue expedition; W: Toussaint Louverture | confirmed |
| News of slavery's return on Guadeloupe set off revolt in 1802 | W: Haitian Revolution | confirmed |
| Boxer war, eight powers, reforms from 1901 | W: Boxer Rebellion; W: Late Qing reforms | confirmed |
| Self-strengthening: arsenals, language schools; end in 1895 | W: Self-Strengthening Movement | confirmed |
| Ueno station line 1883, first private railroad company | W: Nippon Railway | confirmed |
| Trans-Siberian, 1891 | W: Trans-Siberian Railway | confirmed |
| Guano: Chinese labor, exhaustion about 1874, main revenue of the state | W: Chincha Islands; W: Guano; W: Coolie; W: Chinese Peruvians | confirmed |
| Congo: Leopold's own state to 1908; Morel and the guns | W: Congo Free State; W: Casement Report; W: E. D. Morel | confirmed; a line on agents' pay was cut |
| Kartini: school, seclusion, letters published 1911 by J. H. Abendanon | W: Kartini; foreword of the 1920 edition | confirmed |
| Adwa 1896; one tenth of Africa in the 1870s; quinine and steam | W: Battle of Adwa; W: Scramble for Africa | confirmed |
| Cape to Cairo blocked by German East Africa | W: Cape to Cairo Railway | confirmed |
| West African soldiers: about 200,000, more than 135,000 in Europe | W: Senegalese Tirailleurs | confirmed |
| "Journée" as a fund-raising event | dealers' and museum catalogs, search results | confirmed, search only |
| Mandates 1920; Iraq in the League 1932; Lausanne 1923 | W: Mandate for Mesopotamia; W: Iraq; W: Treaty of Lausanne | confirmed |
| Pact aimed at the United States; raw materials | W: Tripartite Pact; W: Greater East Asia Co-Prosperity Sphere | confirmed |
| Accra boycott 1948; Nkrumah's election from prison 1951; railroad strike 1947 | W: 1948 Accra riots; W: 1951 Gold Coast general election; W: Dakar–Niger Railway | confirmed |
| Britain owed India about £1.3 billion | search results (Economic History Society, Graduate Institute) | confirmed, search only |
| American threat to stop aid to the Dutch; four years of war | W: Indonesian National Revolution | confirmed |
| Indian naval mutiny, February 1946, over 10,000 sailors; Suez Canal nationalized July 1956 | W: Royal Indian Navy mutiny; W: Suez Crisis | confirmed |
| Madiun rising of 1948 and the American view of the Indonesian republic | W: Indonesian National Revolution | confirmed |
| Portugal's wars to 1974; Angola 1975 to 2002 with Cuban, Soviet, American help | W: Portuguese Colonial War; W: Angolan Civil War | confirmed |
| Dien Bien Phu, Geneva, 300 days, 600,000 to one million, CIA campaign | W: Battle of Dien Bien Phu; W: Operation Passage to Freedom; W: 1954 Geneva Conference | confirmed |
| Official Soviet growth overstated: overreporting and hidden inflation; Selyunin and Khanin 1987 | search results (cia.gov reading room) | confirmed, search only |
| Eight abstentions in 1948, South Africa and apartheid | W: Universal Declaration of Human Rights | confirmed |
| Kyoto limits only for developed countries | W: Kyoto Protocol | confirmed |

## Second reading (December 27, 2026)

A reader who had not seen the keys agreed with 90 of 90. The doubts led to these changes; no key turned out wrong.

| Set | Change |
|---|---|
| carbon-dioxide-graph | "More than a third of the world's people" also supported the case of China and India; replaced by the growth of China's own emissions, 1970 to 1990. A weak option on "predictions" replaced |
| guano-islands | The description now has the wheelbarrows and the man with a long gun and bayonet at the right, seen when the picture is enlarged. No question rests on it; who he was is not known |
| leclerc-proclamation | "Ended slavery for good": slavery had first been abolished in 1793 and 1794 |
| great-zimbabwe-argument | One coin, not coins |
| internet-users-table | Five of six regions; the gap is in percentage points; 2017 taken out because the table was wider than a phone |
| kabir-songs | "Between 1200 and 1500", since his dates are disputed |
| smallpox-codex | Three of the sick lie side by side, so "no one tends the sick" |
| soviet-growth-table | The explanation names the two measures: net material product and gross national product |
| casement-rubber | "Bicycles and, soon, cars" |
| why-empires-ended | The third question now starts from the passage (American aid to the Dutch); two options that gave away an answer of haiphong-1954 replaced |
| osuna-staffs | The first and third questions rewritten, because the credit line and the stem nearly stated their answers |
| tripartite-pact | The explanation names Article 5, which leaves the Soviet Union out |
| mandates-national-pact | The explanation names Armenians, Greeks and Kurds |
| ibn-khaldun-learning, africa-1914-map | One weak option each replaced |

Left as it is: great-zimbabwe-argument, first question. The reader found the key "still clearly the best of the four"; a stem about one sentence of the passage could be answered by reading alone.

## Not checked against a page

Familiar course facts used in single notes: the Safavids to 1722, Goa 1510 and Akbar's debates, Vijayanagara 1565, the Pueblo Revolt and Metacom's War, abolition in Suriname 1863 and
British colonies 1833, slavery in Peru to 1854, the Amiens peace and the Concordat, the coastal evacuation of the 1660s, the Uganda Railway and British money in Argentina, Japan leaving
the League in 1933, Mau Mau, the Algerian war, the Great Leap Forward, the Cambodian massacres, Nasser's radio, the withdrawal from Afghanistan in 1989, the crown's powers over the church in Spanish America.
