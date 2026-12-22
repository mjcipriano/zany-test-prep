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

## Second reader: U.S. History and Government

22 December 2026, a new Claude session that had not written the tasks. Read: the 7 U.S. History and 5 Government tasks.
An outline of each answer was made from the prompts and stimuli before the rubric rows and model answers were opened, but
these notes and the tests had been read first, so the reading was not fully blind. No teacher has read the tasks. Pages were
read through WebFetch, which returns a small model's account of a page. World and European History were not read.

### Problems found

| Task | Found | Now |
|---|---|---|
| Both Argument Essays | the directions and the last row allowed a concession and did not ask for the claim point; the CED (Fall 2026) and the 2025 guidelines ask for a rebuttal or refutation, and for the claim point first | both corrected; granting part of a view still works if it is then answered |
| Scott v. Illinois | "the dissenting justices" all said the right follows authorized imprisonment; Blackmun had his own rule (offenses punishable by more than six months, or actual imprisonment) | "three of the four" |
| Scott, A | not clear whether the number of the amendment was needed | not needed |
| Vetoes, B | "served before 2001" and "after 2001" were loose, since Clinton left and Bush came in during January 2001 | "took office before 2001", "in 2001 or later"; difference in total overrides (12 and 6) accepted |
| Vetoes, C | pocket vetoes are counted but cannot be overridden, and the answer gave the two-thirds rule as the only reason; one accepted conclusion (a threat may be enough) did not come from the data | caption and answer explain pocket vetoes; that conclusion replaced |
| Federal economy | "corporations grew larger than the states that chartered them" (no source); the ICC as "the first federal regulatory agency"; 1906 act tied to packing plants only; deregulation dated from 1978 | "too large for any one state to control"; railroads the first industry regulated; "unsafe food and medicines"; 1976 added |
| Native land | "many Cherokee adopted plantation farming": about 8% of households in a study of the 1835 census held enslaved people | "some of their leaders"; the treaty and the camps added |
| Immigration DBQ | "millions ... from China"; "some basis" for the strikebreaking charge; Saum Song Bo called a resident and "he"; "several years before 1914"; Antin's appeal to principle put after her case on wages, the reverse of the document | all reworded |
| Immigration, Document 7 | the extract opens with "The other", with no first policy in sight | the source line names the tariff |
| Suffrage DBQ | "opponents changed their ground as well", with no earlier opponent to compare; outside evidence row did not say that it must differ from the context | "met them on this ground"; row completed |
| War on Poverty, B | credited Johnson with a point (a rich nation can afford it) that is in his speech but not in the extract | reworded |
| Slavery, C | the Dred Scott decision and the annexation of Texas were not listed | listed |

Style: closing maxims were removed from both long essays, the suffrage essay and both Argument Essays, along with
most "X and not Y" sentences and a few abstract verdicts. Concrete statements took their place.

### Looked up

| Claim | Read | Result |
|---|---|---|
| U.S. History rubric rows and points | AP Central, 2026 U.S. History scoring guidelines | same as the rows used here (closes the first writer's gap) |
| Government points and Argument Essay rules | AP Central, 2025 and 2026 scoring guidelines; CED effective Fall 2026 | points agree; response row corrected |
| Pure Food and Drug Act | fda.gov, 1906 Food and Drugs Act, part I | signed 30 June 1906; journalists' exposures |
| Federal Reserve | senate.gov, Senate Passes the Federal Reserve Act | 23 December 1913; the panic of 1907 |
| Narrow reading of the Sherman Act | civics.supremecourthistory.org, U.S. v. E. C. Knight | confirmed: manufacturing apart from commerce, few cases for about a decade |
| Interstate Commerce Act | archives.gov milestone documents | first industry under federal regulation; not very effective at first |
| Relief before 1933 | WPA Final Report, "Relief Prior to the WPA" | many local governments nearly bankrupt by 1933 |
| Great Society: Medicare and Medicaid, Job Corps, school aid, Head Start | archives.gov; history.com, Great Society | confirmed; nearly 20 million enrolled in Medicare in three years. The page read gives no year for Head Start, and the row states none |
| Poverty rate | FRED, series HSTPOVARAPBPP | 19.0% in 1964, 11.1% in 1973, 13.0% in 1980 |
| Johnson's 1964 message | presidency.ucsb.edu | he asked for hospital insurance for older citizens |
| EPA, Clean Air Act | epa.gov, The Birth of EPA | both 1970 |
| Railroad deregulation 1976 | W: Railroad Revitalization and Regulatory Reform Act | confirmed |
| Know-Nothings | history.com, Know Nothing party | about 1849 to 1860, strongest 1854–56 |
| Chinese arrivals | W: 19th-century Chinese immigration to America | tens of thousands a decade; 105,465 residents in 1880 |
| AFL and Gompers on immigration | gompers.umd.edu finding aid; Cambridge, "American Labour and European Immigrants" | campaign for limits and the complaint about unskilled newcomers confirmed; the page's cases of strikebreaking are mostly of Chinese workers |
| Saum Song Bo | Project Gutenberg text of the American Missionary; herb.ashp.cuny.edu | home, sex and occupation not stated |
| Proclamation of 1763 and Pontiac | history.state.gov | confirmed |
| Cherokee: constitution, gold, treaty, deaths | nps.gov, Trail of Tears lesson; ebhsoc.org article on the 1835 census | confirmed; one estimate puts deaths near a fifth of the nation |
| Suffrage states by year | Rutgers, suffrage by state | agrees with every bar of the chart |
| Seneca Falls and antislavery; Married women's wages in 1848 | nps.gov, A Great Inheritance; W: Married Women's Property Acts | antislavery confirmed; temperance shown for a few only, so dropped; "property" dropped, since some states had changed that law |
| White suffragists and Southern support; Terrell | nps.gov, African American Women and the Nineteenth Amendment | confirmed |
| Burrill's job | Anti-Suffrage Essays, notes on the writers | cashier in the Sergeant-at-Arms Department of the state |
| Gideon: felony | uscourts.gov, Facts and Case Summary | confirmed; closes "from general knowledge" above |
| Scott v. Illinois | law.justia.com | see above |
| Vetoes | senate.gov vetoCounts | every row agrees. Trump's second term has its own row (3 vetoes, 1 overridden) and is left out |
| Pocket veto | law.cornell.edu, Constitution Annotated | cannot be overridden |
| 1964 filibuster | senate.gov | 60 working days; first cloture on a civil rights bill |
| Brutus No. 1 | wisc.pb.unizin.org; constitutioncenter.org | both points confirmed |

### Still open

- **Immigrants by year** were again not compared with the DHS table: three DHS pages would not open.
- The enslaved population by state rests on the one page the first writer read; a second page confirmed only Virginia in 1860.
- Not looked up: cheap steamship passage, the demand for labor after the Civil War, stagflation's effect on voters, and a
  few names given as acceptable in rubric rows (such as Muller v. Oregon and the Dillingham Commission).
