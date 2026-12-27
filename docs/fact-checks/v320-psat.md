# PSAT/NMSQT and PSAT 8/9: questions of their own (`v320-psat`)

Read 27 December 2026. The College Board and National Merit pages could not be opened in this
session, so nothing below was read on the page itself. Each line of the specification is marked:

- **S**: from the text of a web search limited to collegeboard.org or nationalmerit.org (the search
  quotes the page; the page was not opened);
- **G**: from the gap reports `docs/gaps/psat.md` and `docs/gaps/psat89.md` (their authors read the
  *Assessment Framework for the Digital SAT Suite*, version 4.0, September 2026, as extracted text) or
  from `hard-sat.md` (which read its tables A35 to A38).

To confirm when the pages can be opened: the lines marked **?**.

## The two tests

| Point | Source | Mark |
|---|---|---|
| Both have the SAT's layout: 27 Reading and Writing questions in 32 minutes, twice; 22 Math questions in 35 minutes, twice; 2 hours 14 minutes in all | https://satsuite.collegeboard.org/help-center/how-psat-nmsqt-different-psat-10-and-psat-8-9, framework | S, G |
| Section scores: PSAT/NMSQT 160 to 760 (total 320 to 1520); PSAT 8/9 120 to 720 (total 240 to 1440), all on the SAT's scale | https://satsuite.collegeboard.org/media/pdf/psat-nmsqt-understanding-scores.pdf, https://satsuite.collegeboard.org/media/pdf/psat-8-9-understanding-scores.pdf | S, G |
| Reading and Writing shares, the same for the SAT and both PSATs: 26, 28, 20 and 26 percent | https://satsuite.collegeboard.org/k12-educators/about/alignment/reading, framework Table 10 | S, G |
| The PSAT 8/9 has no text from the highest of three bands of complexity (grades 12 to 14); the other tests may use all three | framework, Reading and Writing | S |
| Math shares, PSAT/NMSQT: Algebra 35, Advanced Math 32.5, Problem-Solving and Data Analysis 20, Geometry and Trigonometry 12.5 | https://satsuite.collegeboard.org/k12-educators/about/alignment/math/psat-10-psat-nmsqt-sat, framework | S, G |
| Math shares, PSAT 8/9: 42.5, 20, 25 and 12.5 (Geometry) | https://satsuite.collegeboard.org/in-school-assessments/whats-on-the-test/psat-8-9/math, framework | S, G |
| PSAT/NMSQT: taken in grades 10 and 11, in the fall. PSAT 10: the same test for grade 10, in the spring. PSAT 8/9: grades 8 and 9 | help-center page above | S |
| National Merit uses the PSAT/NMSQT only, not the PSAT 10 or the PSAT 8/9 | help-center page above | S |
| Selection Index: double the Reading and Writing score, add the Math score, divide by 10; 48 to 228 | https://satsuite.collegeboard.org/media/pdf/understanding-scores-educators-psat-nmsqt-psat-8-9.pdf; National Merit student guide | S, G |
| "Semifinalist qualifying scores vary from state to state and from year to year" | https://www.nationalmerit.org/s/1758/interior.aspx?sid=1758&gid=2&pgid=434 | S |
| PSAT 8/9 benchmarks (Reading and Writing / Math): grade 8 390 / 430, grade 9 410 / 450. Used only for "whether you are on track for your grade" | PSAT 8/9 Understanding Scores, Fall 2026 | S |

The practice tests of the PSAT had the SAT's Math shares (35, 35, 15, 15); they now have its own.

## What each test leaves out, and what was done

| Topic | PSAT/NMSQT | PSAT 8/9 | Mark | In the app now |
|---|---|---|---|---|
| Circles (theorems, equations, arcs) | out | out | S, G | skill removed from both |
| Margin of error, evaluating statistical claims | out | out | S, G | skill `statistical_inference` removed from both |
| Estimates from a sample | in | out | S, G | on the PSAT, among the Statistics questions (`psat_math.py`) |
| Trigonometry | in | out | S, G | skill removed from the PSAT 8/9 |
| Radians | out | out | G | family removed |
| Rational and radical equations | in | out | S, G | skill removed from the PSAT 8/9; a line and a parabola moved to its Quadratics |
| Absolute value | in | out **?** | G; one search result says it is in the text for the PSAT 8/9, another (Skills Insight) that it is not | skill removed from the PSAT 8/9 |
| Standard deviation | in | out: "mean, median, and range" | S | families removed, with quartiles |
| Predictions from a line of best fit | in | out: "but not make predictions" | S, G | families removed |
| Angle theorems other than the angle sum of a triangle; similarity | in | out | S (Technical Manual, Skills Insight) | families removed; complements and angles on a line kept as definitions |
| Special right triangles | in **?** | out **?** | G (unconfirmed) | removed from the PSAT 8/9 |
| Radicals, rational exponents, discriminant, moved graphs, systems without one solution | in | out **?** | G (tables read as run-together text) | removed from the PSAT 8/9 |
| Concision, diagonals of a polygon | no skill of the suite | the same | G | removed from both |

The College Board's Math web pages list circles, trigonometry and margin of error where the framework
leaves them out (gap reports). The framework was followed.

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
