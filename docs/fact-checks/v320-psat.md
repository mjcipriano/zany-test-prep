# PSAT/NMSQT and PSAT 8/9: questions of their own (`v320-psat`)

Written 27 December 2026 from search results; every line on the specification was then checked on the
official pages, opened the same day. What was read:

| Short name | Page | Edition |
|---|---|---|
| **AF** | [Assessment Framework for the Digital SAT Suite](https://satsuite.collegeboard.org/media/pdf/assessment-framework-for-digital-sat-suite.pdf), 245 pages; Appendix B (pp. 181 to 194) read column by column, pp. 187 and 191 as page images | version 4, September 2026 |
| **SI** | [Skills Insight for the SAT Suite](https://satsuite.collegeboard.org/media/pdf/skills-insight-digital-sat-suite.pdf) | July 2026 |
| **AL** | [Math alignment page](https://satsuite.collegeboard.org/k12-educators/about/alignment/math), three tables, one for each test | read 27 December 2026 |
| **WT** | "What's on the test", Math, of the [PSAT/NMSQT](https://satsuite.collegeboard.org/in-school-assessments/whats-on-the-test/psat-nmsqt/math) and the [PSAT 8/9](https://satsuite.collegeboard.org/in-school-assessments/whats-on-the-test/psat-8-9/math) | read 27 December 2026 |
| **PT** | the official paper practice tests, [list](https://satsuite.collegeboard.org/practice/practice-tests/paper): PSAT/NMSQT 1 (2023), 2 (2024), 3 (May 2026), PSAT 8/9 1 (2023), 2 (2024), 3 (April 2026). Read only to see which topics occur; no question was used | |
| **US** | Understanding Scores, [PSAT/NMSQT](https://satsuite.collegeboard.org/media/pdf/psat-nmsqt-understanding-scores.pdf) and [PSAT 8/9](https://satsuite.collegeboard.org/media/pdf/psat-8-9-understanding-scores.pdf) | Fall 2026 |
| **HC** | [How is the PSAT/NMSQT different from the PSAT 10 and PSAT 8/9?](https://satsuite.collegeboard.org/help-center/how-psat-nmsqt-different-psat-10-and-psat-8-9) | read 27 December 2026 |
| **KY**, **TX** | alignment to the [Kentucky](https://satsuite.collegeboard.org/media/pdf/ky-sat-suite-alignment-kentucky-standards.pdf) and [Texas](https://satsuite.collegeboard.org/media/pdf/tx-sat-suite-alignment-texas-standards.pdf) standards | August 2025, July 2024 |

nationalmerit.org could not be opened (it redirects to a host this session does not allow).

## The two tests

| Point | Source |
|---|---|
| Both have the SAT's layout: 27 Reading and Writing questions in 32 minutes, twice; 22 Math questions in 35 minutes, twice; 2 hours 14 minutes in all. Two questions of each module are pretest and do not count | AF Table 7, 2.3.2 to 2.3.5 |
| Scores, in steps of 10: PSAT/NMSQT and PSAT 10, sections 160 to 760, total 320 to 1520; PSAT 8/9, 120 to 720 and 240 to 1440; SAT 200 to 800 and 400 to 1600. All on one scale: a 500 means the same on each | AF Table 2, 2.2.8.2; US |
| Reading and Writing shares, the same for the SAT and both PSATs: Information and Ideas 26, Craft and Structure 28, Expression of Ideas 20, Standard English Conventions 26 percent | AF Table 10, 3.4.1 |
| The PSAT 8/9 has no text from the highest of three bands of complexity (grades 12 to 14); the other tests may use all three. That is the only difference in Reading and Writing | AF 2.3.12, 3.4.1 |
| Math shares, PSAT/NMSQT: Algebra 35, Advanced Math 32.5, Problem-Solving and Data Analysis 20, Geometry and Trigonometry 12.5 | AF Tables 17, 19 |
| Math shares, PSAT 8/9: 42.5, 20, 25 and 12.5 (Geometry) | AF Tables 18, 19 |
| PSAT/NMSQT: "11th graders (and some 10th graders)", in October. PSAT 10: the same test for grade 10, in the spring. PSAT 8/9: grades 8 and 9 | HC |
| National Merit "will not consider scores from the PSAT 10 or PSAT 8/9" | HC |
| Selection Index: "double the Reading and Writing section score and add it to the Math section score. The Selection Index score is the sum divided by 10"; 48 to 228 | US (PSAT/NMSQT), pp. 5, 6, 8; [Student Guide](https://satsuite.collegeboard.org/media/pdf/psat-nmsqt-student-guide.pdf), 2026, p. 28 |
| "Semifinalist qualifying scores vary from state to state and from year to year"; the score for Commended Students is national and "may vary from year to year" | Student Guide, p. 28 |
| To enter, a student takes the test in the third year of high school (grade 11) | Student Guide, p. 26 |
| PSAT 8/9 benchmarks (Reading and Writing / Math): grade 8 390 / 430, grade 9 410 / 450; reaching them is being "on track to be college ready". Used only for "whether you are on track for your grade" | AF Table 3; US (PSAT 8/9) |

The practice tests of the PSAT had the SAT's Math shares (35, 35, 15, 15) before v3.20.0; they now have its own.
**Changed after reading:** the results screen said that the index National Merit asks for "changes every year"; it
now says that Semifinalist cut-offs vary from state to state and from year to year. The PSAT's introduction now names
the third year of high school.

## What each test leaves out, and what was done

"Changed" marks what the first version of this file, or the app, had wrong.

| Topic | PSAT/NMSQT | PSAT 8/9 | Where it says so | In the app now |
|---|---|---|---|---|
| Circles (theorems, equations, arcs), radians, unit circle | out | out | AF 4.4.1 and A38: "assessed only on the SAT" | skill removed from both |
| Evaluating statistical claims (study design, to whom a result extends) | out | out | AF Tables 17, 18, A37; SI: "SAT only" | removed from both |
| Margin of error | **the papers disagree** | out | Out: AF Tables 17, 23, A32, A37 and AL. In: SI band 5, "(SAT, PSAT/NMSQT, and PSAT 10 only)"; WT; one question in PT 1 and one in PT 3 (May 2026) | **Changed:** its plain reading (the plausible range, a plausible value) is back on the PSAT, among the Statistics questions. "A larger sample has a smaller margin" stays with the SAT |
| Estimates from a sample | in | out | AF A37 | among the PSAT's Statistics questions |
| Trigonometry | in | out | AF 4.4.1 | removed from the PSAT 8/9 |
| Sine and cosine of complementary angles | out | out | AF A38, SI band 7: SAT only | **Changed:** removed from the PSAT |
| Special right triangles | in | out | AF A38 (confirmed; Table 17's summary leaves them out) | as before |
| Rational and radical equations | in | out | AF 4.4.1, A36; SI band 2 | removed from the PSAT 8/9; a line and a parabola are among its Quadratics |
| Rational expressions, rational exponents, factors of polynomials beyond the quadratic | out | out | AF A36, Equivalent expressions: SAT column only. (SI band 5 has "Identify equivalent radical or rational expressions" with no limit) | **Changed:** removed from the PSAT, with division of polynomials and x⁴ equations |
| Exponent rules, simplifying a square root | not in AF's columns | rules for whole-number exponents: KY (Table 26) ties them to the PSAT 8/9, TX does not | none in PT 1 to 3 of either test | kept, with half the questions; PSAT 8/9: exponents only |
| Absolute value | in | out | AF A36 has "linear absolute value equations" for the SAT and PSAT/NMSQT only; SI band 2 the same; none in the three PT. AF Table 18 and AL name it in the PSAT 8/9's summary | removed from the PSAT 8/9, as before |
| ... its domain | Advanced Math | | AF Tables 16 to 18, A36 | **Changed:** it was filed under Algebra on the SAT and the PSAT |
| A quadratic that needs the formula or completing the square | in | in | AF A36, all three columns; PT 8/9 2 and 3 | **Changed:** neither had one; new family `qs_solve` |
| A formula solved for one of its letters | in | in | AF A36, all three columns; one in each PT 8/9 | **Changed:** it had been removed from the PSAT 8/9; new family `pl_formula` |
| Discriminant; systems and equations with no solution or infinitely many | in | out | AF A35, A36; SI band 6. (PT 8/9 1, of 2023, has one such system) | removed from the PSAT 8/9 |
| Graphs that are moved | in | out | AF A36: "does not involve a transformation" | removed from the PSAT 8/9 |
| An exponential or quadratic model the student makes; linear against exponential growth | in | out | AF A36, A37; SI band 4 | **Changed:** removed from the PSAT 8/9 (reading a given model stays) |
| Standard deviation | in | nearly out | AF Table 18: "mean, median, and range"; SI band 4: not on the PSAT 8/9; A37 has one line, "different means and the same standard deviations" | left out of the PSAT 8/9 |
| Quartiles, interquartile range | on no list | on no list | AF A37 has "box plots" and "mean, median, and range" | removed from both |
| Predictions from a line of best fit | in | out | AF A37: "but do not make predictions". (PT 8/9 1 and 2, of 2023 and 2024, read a value off a line) | removed from the PSAT 8/9 |
| Vertical angles, parallel lines, congruence, similarity | in | out | AF A38: "Know and directly apply the triangle angle sum theorem"; SI bands 1, 2, 4. Linear pairs are in (SI band 3) | removed from the PSAT 8/9; angles on a line kept |
| Scale factor k on lengths, areas, volumes | in | in | AF A38 | in both |
| Diagonals of a polygon, counting without a probability, Concision | on no list | on no list | AF A34 to A38 | removed from both |

Where the papers disagree, the framework's own table for the test was followed, except where both Skills
Insight and an official practice test of 2026 have the topic (margin of error on the PSAT).

Not on any list of the suite, and still in the app: absolute value inequalities (SAT, PSAT); quartiles,
diagonals of polygons and counting (SAT); pronoun case and parallel structure (all three; see
`v320-grammar.md`). Linear functions belong to Algebra; the app files the skill Functions, which has both
linear and other functions, under Advanced Math.

## Facts in the new texts

115 questions in `short_texts4_psat89.py` (63) and `short_texts4_psat.py` (52). Undated schools, towns,
companies, studies and people are invented. The facts below were first looked up with a web search. On the evening of
27 December 2026 they were checked again on the Wikipedia articles, which could then be opened; the third column keeps
the pages of the search. Where sources differ, the text says only what they share.

**Read and agreeing** (article in brackets where its name differs): Kernel by Kernel (Popcorn), Changing Colors (Chameleon), Cubes in the Bush
(Wombat), Round Covers (Manhole cover), Fifty Words (Green Eggs and Ham), A Coin for Water (Hero of Alexandria), Cold Sand
(Desert climate), Pink by Dinner (Flamingo), Supper in Orbit (Rodolfo Neri Vela), The Green Statue (Statue of Liberty), Big Ears
(Elephant), Rivets (Jacob W. Davis), The Goldfish's Reputation (Goldfish), Rolling In (Salsola tragus), An Extra Day (Leap year),
Counting by Stain (Emperor penguin), Four Letters Fewer (Hollywood Sign), Wilson Bentley, the windshield wiper (Mary Anderson), the
Cherokee writing system (Sequoyah; Cherokee syllabary; Cherokee Phoenix), the 1925 serum run, basketball, the first Ferris wheel,
Blue Without Blue (Blue jay), the two on cashews, Forty Thousand Columns (Giant's Causeway), Word-Cross (Crossword), Marie Tharp,
the origins of Monopoly (Lizzie Magie), Maria Mitchell, Mary Golda Ross, Cahokia (and Monks Mound), Charts made in 1900
(The Exhibit of American Negroes), An invention of 1942 (Hedy Lamarr).

**Changed.** Taller Than Everest gave Mauna Kea "nearly 33,500 feet" from its base (the USGS figure). Wikipedia gives 30,610 feet,
measured from a different base. The text now says "more than 30,000 feet", which is true of both.

**Still a search summary only:** that goldfish memory was known since the 1950s; that black and gray were the usual colors for a
bridge; the "few weeks" that Word-Cross waited for its slip, and that it was an accident (Wikipedia: "an illustrator later
reversed" the name); the year 1929 for the digging at Great Zimbabwe (Wikipedia: invited in 1928) and the names Mauch and Bent;
that ground blue feathers lose their color; that the ice on a lake slows the loss of heat; that Bentley's was the first photograph
of a single snow crystal.

| Text | Fact used | Source |
|---|---|---|
| Kernel by Kernel | water turns to steam, the hull holds it, bursts at about 180°C | student.societyforscience.org, "How popcorn got its pop"; scientificamerican.com |
| Changing Colors | boldest changes are signals; dark when cold. "Mostly" a misconception, since some matching exists | nationalgeographic.com, chameleon color myth |
| Cubes in the Bush | cubes left on rocks and logs, to mark territory. Why they are cubes is not settled (pbs.org, NOVA: "no complete consensus"), so the text says "some scientists have suggested" | smithsonianmag.com, pbs.org (NOVA) |
| Under the Ice | ice is less dense, lakes freeze from the top, the ice slows the loss of heat, fish survive | iowadnr.gov, wtamu.edu, worldatlas.com |
| Round Covers | cannot fall in, can be rolled, need no lining up | livescience.com, mentalfloss.com |
| Fifty Words | Cerf's bet of $50; 50 words; "anywhere" the only one of more than one syllable; 1960 | marketplace.org, snopes.com. The year of the bet differs, so it is not given |
| A Coin for Water | Hero's coin-operated water machine: coin, lever, valve | mentalfloss.com, 99percentinvisible.org |
| Cold Sand | dry, clear air lets heat escape at night | livescience.com, theweathernetwork.com |
| Pink by Dinner | gray chicks; carotenoids from algae and shrimp; paler without them | smithsonianmag.com, livescience.com |
| Supper in Orbit | Neri Vela, tortillas, 1985; crumbs | npr.org (21 July 2019), Wikipedia |
| The Green Statue | brown as a penny in 1886; green in 20 to 30 years (sources: 1906, or about 30); the layer protects | nps.gov/stli FAQ; acs.org |
| Big Ears | thin skin, vessels, flapping cools the blood | sites.nd.edu (Biomechanics in the Wild), popsci.com |
| Rivets | Davis of Reno, 1872 letter, copper rivets, patent he could not pay for, the start of blue jeans | history.com, npr.org (21 May 2023), prologue.blogs.archives.gov |
| Taller Than Everest | Mauna Kea more than 30,000 ft from its base; Everest more than 29,000 | usgs.gov FAQ (33,500 ft); Wikipedia, Mauna Kea (30,610 ft; Everest 29,032 ft) |
| The Goldfish's Reputation | known since the 1950s; lever for food; used in studies of memory | livescience.com. The claim of "three months" is disputed and not used |
| Rolling In | seeds in flaxseed, in what is now South Dakota (Dakota Territory then), 1870s | nationalgeographic.com, nhm.ac.uk |
| An Extra Day | 365.2422 days; exceptions | scientificamerican.com, pbs.org. "Winter in July after 700 years" is computed in the test |
| Counting by Stain | stains seen by satellite; unknown colonies found | esa.int, smithsonianmag.com |
| The Color of the Bridge | red primer, Morrow, hills and sea; black and gray rejected | goldengate.org. The Navy's stripes could not be confirmed and are not used |
| Four Letters Fewer | HOLLYWOODLAND 1923; LAND removed 1949 | history.com, dornsife.usc.edu |
| Wilson Bentley | January 1885; camera and microscope; more than 5,000 from then until his death in 1931; a book in 1931 | siarchives.si.edu, guinnessworldrecords.com |
| The windshield wiper | Anderson, New York streetcar, lever, patent November 1903, never produced | invent.org, lemelson.mit.edu, encyclopediaofalabama.org |
| The Cherokee writing system | finished 1821; signs for syllables; a few weeks to learn; Cherokee Phoenix 1828 | history.com, nps.gov. The number of signs differs (85 or 86) and is not given |
| The 1925 serum run | train to Nenana, 674 miles, 20 drivers, Togo and Balto | neh.gov, gi.alaska.edu, smithsonianmag.com |
| The first basketball game | December 1891, Springfield, peach baskets, balcony rail at 10 feet, soccer ball | smithsonianmag.com, mcgill.ca, lemelson.mit.edu |
| The first Ferris wheel | 1893, Chicago, 264 feet, 36 cars of 60, answer to the Eiffel Tower | smithsonianmag.com, lemelson.mit.edu |
| Blue Without Blue | no blue pigment; ground feathers lose the blue | mos.org, nps.gov, physicstoday.aip.org |
| Never in the Shell; The Fruit and the Nut | nut below the cashew apple; caustic oil in the shell; not sold in the shell | ask.ifas.ufl.edu, livescience.com |
| Forty Thousand Columns | 40,000 columns, five to eight sides, cooling lava, about 60 million years | bgs.ac.uk, unesco.org.uk, nationaltrust.org.uk |
| Word-Cross | 21 December 1913, Wynne, diamond; name switched by accident, he did not object | smithsonianmag.com, guinnessworldrecords.com. Who made the slip differs and is not said |
| Walls Without Mortar | 11th to 15th centuries; Mauch and Bent; Caton-Thompson 1929. Corrected after the blind reading: the first draft said that her answer "was ignored" (so worldhistory.org), but archaeologists accepted it (cambridge.org, *Antiquity*); it was the settlers who refused it | pbs.org/wgbh/nova, "Mysteries of Great Zimbabwe" (found by the second reader); worldhistory.org |
| Marie Tharp | the notch, "girl talk," earthquakes in the valley | aip.org, smithsonianmag.com. That she was kept off ships did not come up and is not said |
| The origins of Monopoly | patent 1904; Parker Brothers and Darrow 1935; $500; credited late | history.com, womenshistory.org |
| Maria Mitchell | 1 October 1847, roof, medal, Vassar 1865 | nps.gov, siarchives.si.edu. Which king gave the medal differs; he is not named |
| Mary Golda Ross | Cherokee, Lockheed 1942 to 1973, Skunk Works, coin of 2019 | nps.gov, airandspace.si.edu, okhistory.org |
| Cahokia | largest north of Mexico, about 1050 to 1150, Monks Mound about 100 feet, abandoned by the mid-1300s | worldhistory.org, nationalgeographic.com. The population is disputed and is not given |
| Charts made in 1900 | Du Bois, Atlanta University, about sixty charts by hand, Library of Congress | blogs.loc.gov, loc.gov. Counts of 60 to 63 are given |
| An invention of 1942 | Lamarr and Antheil, patent of 1942, Navy: too bulky; Bluetooth jumps too | aps.org, lemelson.mit.edu. "88 frequencies" was not found and is not used |

## Blind reading (27 December 2026)

A second reader answered all 115 without the keys and agreed with every key. His doubts led to these changes:
Marcus now counts his socks as they go into the washer; the notes on Bentley, on the lunch survey and on Ross
say what the keys rest on; seven pairs of notes questions no longer give each other's answer (a test keeps it
so); eight PSAT notes questions ask for two facts to be joined or a goal to be weighed; three keys that stood
out were rewritten; three questions moved a tier. He listed ten science texts as not searched by him: Kernel
by Kernel, Changing Colors, Pink by Dinner, Big Ears, Cold Sand, An Extra Day, Under the Ice, Blue Without Blue
and the two on cashews. All ten had been searched before they were written; the sources are in the table.

## Not done

- The level of the PSAT 8/9 texts was judged by sentence and word length, not by an official measure.
