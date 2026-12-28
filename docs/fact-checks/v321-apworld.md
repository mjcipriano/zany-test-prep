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

