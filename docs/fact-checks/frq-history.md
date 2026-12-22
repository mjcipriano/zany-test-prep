# Notes: free-response tasks for the AP histories and Government (frq-history)

`tools/content_gen/frq_history.py`, tests in `tools/tests/test_frq_history.py`. Written 22 December 2026.
26 tasks: seven for each history course, five for Government. In each list the first tasks are one full
section in exam order; the extras follow (a second long essay and a second DBQ; a second Argument Essay).

## The format, and where it was read

All pages were read through WebFetch, which returns a small model's account of a page and not its text.
Rubric rows follow the official number and kind of points; the wording is ours.

| Exam | Format for May 2027 | Pages |
|---|---|---|
| U.S., World, European History | Short answer: 3 questions, all required, 40 minutes, 20%; Q1 secondary text(s), Q2 primary text, Q3 a source that is not a text; each on a different period; 3 points each (parts A to C). DBQ: seven documents, 60 minutes with 15 of reading, 25%, 7 points (thesis 1, context 1, documents 2, outside evidence 1, sourcing 1, complexity 1); topics 1754–1980 (U.S.), 1200–2001 (World), 1450–2001 (Europe). Long essay: one required broad prompt on about half the course, opened by a statement, 40 minutes, 15%, 6 points (1, 1, 2, 2) | AP Central "AP History Exam Updates"; the three exam pages; European History CED effective Fall 2026 (points, by offset); U.S. History CED clarifications |
| Government | Concept Application 3 points, 20 minutes; Quantitative Analysis 4, 20; SCOTUS Comparison 4, 20; Argument Essay 6, 40 (claim 1, evidence 3, reasoning 1, response 1) | AP Central exam page; CED effective Fall 2026 |

- The point structure of the DBQ and long essay was read in the European CED only; the updates page says
  the rubrics are unchanged. It was not read separately for U.S. and World.
- 13 minutes for a short answer is ours (40 minutes for three). The 1-1-1 split is from the European CED.
- The European CED's sample long essay (political revolutions, 1650–2001) was seen in summary; our prompts avoid it.
- The Argument Essay gives no third evidence point without the claim point (CED); the row says so.

## Quoted texts

Cut by script from the GITenberg copy of the Project Gutenberg file (number given) and compared with it after
normalizing spaces, dashes and quotation marks. "..." marks every cut. All were published in 1930 or earlier or
are works of the federal government.

| Key | File | Key | File |
|---|---|---|---|
| fiske | 27430 | gandhi | 40461 |
| beard | 70677 | plaatje | 1452 |
| lbj | 5042 | sun | 45188 |
| arthur | 12754 | rubruck, edward | 7466, 7182 (Hakluyt) |
| songbo | 36350 (American Missionary, Oct. 1885, reprinting the New York Sun) | polo, batuta | 10636, 12410 (Yule; the Ibn Battuta passage is quoted in his note) |
| tr1901, coolidge | 5032, 5036 | gama, barbosa | 46440, 38253 |
| ross, antin | 47954, 40535 | burckhardt, pater | 2074, 2398 |
| sentiments, stanton, terrell | 28020, 29870 | woll | 3420 |
| addams, wilson | 29878 | engels, smiles | 17306, 935 |
| burrill | 35689 | lassalle, bismarck | 13056 |
| wells, tr_mongol | 45368, 72183 | black, guild | 75467, 50077 |
| equiano | 15399 | eikon, hobbes, locke | 32188, 3207, 7370 |
| rizal, aguinaldo | 35899, 12996 | simon, voltaire, rousseau | 3875, 2445, 46333 |
| guangxu | 72032 (Bland and Backhouse 1910) | | |

- **Spelling modernized** in rubruck, edward, eikon and hobbes, word for word; the source lines say so. A script that
  ignores spelling matched them, except "bisket" (biscuit) and "priuiledge" (privilege), checked by eye. The source has
  "accgrdmg" and "bankeof of", scanning errors read as "according" and "bank of".
- **Guangxu decree.** Bland and Backhouse's book also prints a diary now held to be forged. The decree is a public
  edict quoted in their narrative, but the translation is theirs and was not checked against another.

## Data

| Data | Read | Result |
|---|---|---|
| Immigrants by year, 1880–1928 | johnstonsarchive.net (its table of DHS figures); the DHS page would not open | used; credited to the DHS Yearbook, **not compared with it** |
| Enslaved population by state, 1820–1860 | wisc.pb.unizin.org, ch. 2.2 | used |
| States with full woman suffrage | History of Woman Suffrage vols. 5 (1911, 1912, 1914, 1918; "fifteen full suffrage States") ; W: Women's suffrage in states of the U.S. | used |
| UN members by year | W: Enlargement of the United Nations | used |
| Reichstag seats 1928–1932 | W: 1930 election, November 1932 election, Nazi Party election results | used |
| South Africa 1911 | W: Demographics of South Africa; W: Natives Land Act (about 7%) | used |
| Social insurance dates | ssa.gov/history pre1935table2, 1600; W: Workers' compensation, National Insurance Act 1911, Old-Age Pensions Act 1908 | SSA's table was garbled for some rows: Denmark dropped; French dates (1898, 1910) rest on it alone |
| Ming voyages | W: Ming treasure voyages | used |
| Kings and assemblies | W: Estates General, Personal Rule, Absolute monarchy (1665), Bill of Rights 1689, Riksdag | used |
| Vetoes and overrides | senate.gov vetoCounts; W: List of presidential vetoes | agree for the rows used |

## Claims in stimuli and model answers

"W:" is the English Wikipedia article of that title.

| Claim | Read | Result |
|---|---|---|
| Scott v. Illinois: theft under $150, bench trial, $50 fine, up to a year or $500, 5–4, reasons | Justia, 440 U.S. 367 | confirmed; whether he asked for a lawyer is not stated, so left out |
| Gideon: breaking and entering, asked for counsel, five years, unanimous | W: Gideon v. Wainwright | confirmed; "felony" is from general knowledge |
| Brutus 1 on courts and distant rulers | teachingamericanhistory.org | confirmed |
| Federalist 51 and 78 quotations | GITenberg 1404 | exact |
| Arthur's veto; ten-year act of 1882; no naturalization | W: Chinese Exclusion Act | confirmed |
| 1924 act signed in May by Coolidge; quotas; northern and western Europe favored | W: Immigration Act of 1924 | confirmed |
| AFL "supported a literacy test" | W: American Federation of Labor | changed to a campaign for tighter limits |
| Massachusetts men voted suffrage down in 1915 | Anti-Suffrage Essays, front matter | confirmed |
| Minor v. Happersett 1875; split 1869; merger 1890 | W: Women's suffrage in the U.S. | confirmed |
| Shays' Rebellion; New Deal laws, 25% unemployment, rulings of 1935–36; Employment Act; airlines 1978; The Other America; Civil Rights Act filibuster and votes | W: each article | confirmed |
| Sherman Act used against railroad strikers | W: Pullman Strike (argued by the government) | confirmed; "narrow reading" by the courts **not confirmed** on the page read |
| Powhatan attacks 1622, 1644; Metacom's War; Proclamation of 1763; St. Clair 1791; Fallen Timbers; Greenville; Tecumseh; Covenant Chain; Cherokee removal | W: each article | confirmed |
| Persian astronomers under Kublai; Baghdad 1258; 17 new states in 1960; Non-Aligned Movement | W: Islamic astronomy, Siege of Baghdad, Year of Africa, Non-Aligned Movement | confirmed |
| Opium War steamships; Omdurman; Maji Maji; cheap radios | W: each article | confirmed |
| Mansa Musa; Akbar 1564; Aurangzeb 1679; Ismail 1501; Chaldiran | W: each article, W: Jizya | confirmed; Rajput revolt reworded (it began over a succession) |
| Gandhi's law training; Tolstoy and Ruskin | W: Mahatma Gandhi; the reading list in his own book | confirmed |
| Teller Amendment; Malacca 1511 | W: each article | confirmed; "much trade moved to other ports" cut down |
| Eikon Basilike date and Gauden; Hobbes in France 1640–51; Voltaire in England and the Bastille; Saint-Simon's memoirs | W: each article | confirmed; three source lines corrected |
| Ten Hours Act: women and young people in textile mills; Anti-Socialist Law; Self-Help sales | W: each article, W: Samuel Smiles | confirmed; "children" corrected |
| Philosophical Transactions | W | changed: begun by the Society's secretary |
| Hus, Luther's New Testament, Galileo's Dialogue abroad (Latin, 1635), Index 1559 | W: each article | confirmed |
| Frankfurt Parliament, Italy 1859–60, Greece 1830, Frederick "first servant", Bossuet | W: each article | confirmed |

**Not looked up** (general knowledge, for a fact pass): Pure Food and Drug Act, Federal Reserve, Great Society programs, EPA and Clean Air
Act of 1970, Know-Nothings; Indian railways from 1853, quinine, Vietnam and Korea, East German television, the atomic bombs;
Ottoman treatment of non-Muslims, Ming examinations; Cellini, Aquinas and Aristotle; the Compromise of 1867, Sarajevo, the peace
treaties, the coal and steel community and EEC, 1989–91 and Yugoslavia; the Napoleonic Code's rules on wives' property (the page
confirms the husband's authority only); the recall of American loans from Germany (no page read stated it); names given as acceptable
in rubric rows.

## Invented material

The bus rule, the bus association and the survivors' group are invented, and the scenario says so.

## Limits

- No task was looked at in the app. The charts pass `figures.validate`; the two-line chart, the grouped bars and the tables with
  a long third column should be seen on a phone.
- Seven-document essays run from about 670 to 710 words, a little over the 700 asked for in some cases.
- No cartoon, photograph or map is used: every source that is not a text is a chart or a table.
- One reader wrote and reread everything. The tasks have not had a blind reading by someone else.

## Second reader: World and European History

22 December 2026. Read: the seven World and the seven European tasks, by someone who did not write them. **Offline**: no
page was opened, so nothing below is a new source check. Claims were compared with the tables above, the other files in
this folder and the tasks' own sources. The module was opened as a whole, so rubrics and answers were in view while the
prompts were read: this was not a blind reading.

**Errors fixed**

| Task | Problem | Change |
|---|---|---|
| dbq-state-and-workers | Dashes in the table said that a country had no law. The reader recalls a Norwegian sickness law of 1909, and the first writer's source table was garbled | The table lists laws only and says that it does not show every one |
| dbq-critics-of-empire | The rubric accepted the Ghost Dance (North America) for a prompt on Asia and Africa | The Mahdist state in Sudan |
| dbq-critics-of-empire | The table called its group names "those of the time"; "Black" was not the census's word | Only "Coloured" is explained |
| dbq-critics-of-empire | Sun Yat-sen stood under "rulers of states"; the essay said the emperor had no interest in elected government | Reworded; the essay says what the passage does not mention |
| saq-united-nations-growth | The answer gave exact figures (127, 159) that the graph does not print | Rounded |
| saq-united-nations-growth | OPEC was accepted without limit, though several founders were old states | Only for a newly independent member |
| saq-mongol-historians | The answer and rubric used Baghdad, which Roosevelt names, while the tip asked for facts from outside | Rubric and tip say what must be added |
| dbq-state-and-workers | Outside evidence included laws from before 1845; the Poor Law served as context too | 1833 act dropped, Poor Law moved to context |
| three DBQs | The row on outside evidence did not say that it must differ from the context | Added |
| dbq-royal-power | The Estates-General of 1789 was accepted as outside evidence, but Document 6 names it | Only what happened there counts |
| saq-wollstonecraft | The tip said that all three parts had time frames | Reworded |
| dbq-rulers-and-trade | The essay gave the ruler of Calicut customs income and said that da Gama's writer blamed the merchants; the documents do not | Cut or reworded |
| leq-nationalism-states | "Liberals and students" wrote the Frankfurt constitution | "An elected parliament" |

**Claims cut or reduced because nobody had looked them up:** wives' property under the Napoleonic Code; American loans called
back (model answer only); Chinese knowledge sent west; "other travelers" on paper money; film in homes; speed of troops and
orders in India (Gandhi's own passage on the railways is used); 1989 as the year of East German viewing; who was left out
of insurance and who paid for it; print and belief in witchcraft.

**Style.** The essays read as good student work for the most part. Sentences that did not (closing maxims, "not X but Y" turns,
general claims without a case) were rewritten in seven essays; dbq-critics-of-empire was changed only for accuracy. The essays run
from 565 to 713 words.

**Left in, not looked up** (standard course knowledge that an answer or a rubric row needs):

- World: Indian railways from 1853, telegraph, trains and the Congress; quinine; the terms after the First Opium War; the atomic bombs
  (the bombings are in fact-world.md) and the Soviet test of 1949; Korea and Vietnam; West German television in the 1980s; Japan's defeat
  of China in 1895; Mughal office for Rajputs; Ottoman religious communities; Ming officials examined in Confucian texts (hist-world.md confirms the
  examinations in general); private Chinese trade after 1433; Portuguese passes and Muslim trade after 1500; "Coloured" as an official term.
- Europe: Cellini; Aquinas and Aristotle; Rousseau on girls' education; the wife's obedience as a legal duty in the Code (the page confirmed the
  husband's authority); decrees under Hindenburg and the advisers of January 1933; Engels in Manchester; Bismarck's motive;
  Gutenberg at Mainz; the speed and woodcuts of Luther's pamphlets; Frederick of Saxony; the catechism, Jesuit schools and Dutch presses;
  low literacy; Austrian and Russian troops in Hungary; Bismarck's three wars; the Compromise of 1867; Sarajevo; the peace treaties;
  1938; the coal and steel community and the EEC; 1989–91 and Yugoslavia; taxes under Charles I.
- Names in rubric rows, among them the recall of American loans, the Constitution of 1791 and Olympe de Gouges (the closing of women's clubs in 1793 is
  confirmed in hist-eu.md).

**For someone with a connection:** the insurance dates against a clean copy of the SSA table (Norway and Austria above all), and the
list above.
