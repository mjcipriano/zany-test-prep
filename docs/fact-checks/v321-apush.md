# v3.21, AP U.S. History: sets for thin topics, and the review of the whole course (28 December 2026)

`tools/content_gen/topics_apush.py`: 52 source sets, 156 questions, written for topics of the course description that had
fewer than four questions or rested on one source. 33 sets on primary texts (8 of them pairs; 41 texts), 14 on tables
and charts, 3 on passages written for the app (one a pair) and 2 on paintings.

## The list of topics

*AP U.S. History Course and Exam Description*, effective Fall 2026
(apcentral.collegeboard.org/media/pdf/ap-us-history-course-and-exam-description.pdf), read directly: 105 topics with their key
concepts. `content/coverage/apush.json` names the pieces that test each one. First and last topics of a unit
("Contextualizing", "Causation", "Comparison", "Continuity and Change") are matched with pieces that ask for that kind of reasoning.

## Where the texts were read

Cut by script; the words around every cut are in `tools/tests/data/topics_us/`, with the address in the first line, and
`tools/tests/test_topics_apush.py` compares them. Quotation marks, dashes and white space are normalized; italics and page numbers are
dropped. In the Schenck opinion two specks of the scan ("to. create", "will ,bring") were removed.

| Page | Sets |
|---|---|
| Project Gutenberg 50448, 8419, 51262, 1404, 45738, 16781, 15394, 21829, 815, 16643, 1067, 2654, 2658, 28039, 2376, 408, 819, 45502, 624, 18603, 19926, 62636, 7091, 11238 | plains-and-river to hetch-hetchy, as in the first line of each saved text |
| avalon.law.yale.edu | treaty-greenville, tariff-two-views (2), kellogg-pact, bretton-woods, eisenhower-farewell |
| tile.loc.gov, 249 U.S. 47 (scan) | schenck-danger |
| English Wikipedia, which quotes the document | virginia-1662, calhoun-positive-good, destiny-and-conscience (1), bombing-survey, smith-conscience, vast-wasteland, kerner-report, nixon-indian-policy, equality-and-sex. **Not the holders' own pages**, which could not be reached |

Published before 1931, or works of the federal government (Minow, Eisenhower, Kerner, Nixon, the Survey, the Court, Congress; Smith's speech is
in the Congressional Record).

## Pictures

`content/images/apush.json`: Cole, The Oxbow (1836) and Bingham, The County Election (1852), both from Wikimedia Commons, public domain. Each was
looked at in full and at 320 points. A Puck cartoon on empire was tried and dropped because of its racial caricatures.

## Tables and charts

| Set | Source | State |
|---|---|---|
| slave-trade-arrivals | SlaveVoyages estimates, in the table of Wikipedia, Triangular trade, read | confirmed: 4,864,372; 2,318,251; 1,292,911; 1,120,216; 388,747 |
| cotton-and-slavery | bales: Gray, as given in a textbook table (search result, 3,135; 73,145; 177,638; 334,378; 731,452); enslaved people: Wikipedia, List of U.S. states by historical population (census), read | bales are a search result |
| slaveholding-families | Wikipedia, Slavery in the United States, table after Bonekemper, read | confirmed |
| north-south-resources | Wikipedia, American Civil War, comparison table, read | confirmed |
| steel-share, price of rails | Encyclopaedia Britannica 1911, Iron and Steel | search results only (10, 30, 36, 40 percent; $67.52 in 1880, $31.78 in 1890) |
| cars-and-radios | Historical Statistics (8,131.5 and 23,120.9 thousand); homes with radio under 1 percent in 1922, 45.8 in 1930 (a paper at reading.ac.uk) | search results only. The census of 1930 has 40.3 percent; the paper counts later in the year |
| war-deaths | Wikipedia, World War II casualties, table, read | confirmed; middle of the ranges |
| baby-boom | Wikipedia, Demographics of the United States, read; 1935 also in a table of the National Center for Health Statistics (search) | confirmed |
| sun-belt | Wikipedia, historical population by state (census), read | confirmed |
| vietnam-polls | Wikipedia, Opposition to United States involvement in the Vietnam War, read | confirmed (24, 41, 53, 58, 56) |
| trust-in-washington | Pew Research Center's list of National Election Study polls | search result (77, 62, 53, 33, 25) |
| factories-and-unions | Bureau of Labor Statistics | search result |
| computers-at-home | Census Bureau, Current Population Survey | search result |
| house-seats | Wikipedia, United States congressional apportionment, read | confirmed; the sums are worked out in the test |

## Facts in the questions and notes that were looked up

All on English Wikipedia (read as text and searched for the claim), unless said otherwise.

| Claim | Page |
|---|---|
| Salmon at the falls of the Columbia | Celilo Falls |
| Destruction of the Huron towns, 1649; Dutch guns; Innu on the French side | Beaver Wars |
| Child's status after the father in English law; act of 1667 on baptism; code of 1705 | Partus sequitur ventrem; Slave codes |
| Congress could not pay for troops against Shays | Shays's Rebellion |
| Capitol of Virginia after the Maison Carrée | Virginia State Capitol |
| The fort's gates closed after Fallen Timbers | Battle of Fallen Timbers |
| Gin of 1793; about a million people moved from the Upper South in all | Cotton gin; Slave trade in the United States |
| South Carolina's grievance over dearer imports and Britain's purchases of cotton | Tariff of Abominations |
| Property rules dropped by the mid-1820s in most old states; free Black men lost the vote in several; turnout of 80.2 percent in 1840 | Voter turnout in United States presidential elections |
| Words of the banner; all ranks shown; Bingham a Whig | George Caleb Bingham |
| Thoreau's night in jail, 1846 | Henry David Thoreau |
| Nationalism and Romanticism of the painters; wild and settled halves of the picture | Hudson River School; The Oxbow |
| Spot resolutions | Spot Resolutions |
| 21 years for citizenship | Know Nothing |
| 2.5 million Europeans arrived 1845 to 1854 | search result; so the question says "more than two million" |
| Cotton from Egypt and India | Cotton diplomacy |
| 178,000 men in Black regiments | United States Colored Troops |
| Two associations of 1869, joined in 1890 | National Woman Suffrage Association; American Equal Rights Association |
| Mississippi, 1890 | Disfranchisement after the Reconstruction era |
| Steel in minutes instead of a day | Bessemer process |
| Tenement law of 1901 | How the Other Half Lives |
| Dam approved in December 1913 | Hetch Hetchy |
| About 2,000 arrests under the wartime speech laws | search result, docsteach.org (National Archives) |
| NBC, 1926; most cars bought on credit | NBC; search results |
| Senate vote of 85 to 1 | Kellogg–Briand Pact |
| About 12,500 American dead | Battle of Okinawa |
| More than half of the world's manufactures | search results (NBER; National WWII Museum) |
| 13.3 billion dollars | Marshall Plan |
| Roman models chosen for their link with the Republic | Federal architecture |
| Slavery and the rank of poor white southerners | search result (OpenStax 12.3 and others). That they hoped to own slaves was not found, and was cut |
| Kin networks of enslaved people; 6.5 million women into paid work; unemployment of 14.6 percent in 1940; Cahokia larger than any later city until the 1780s; more than 1,500 Black officeholders (the passage had said two thousand); salutary neglect until 1763; redlining and the gap in wealth | African-American family structure; United States home front during World War II; Bureau of Labor Statistics (search result); Cahokia; Reconstruction era; Salutary neglect; Redlining |
| McCarthy's speech of February 1950 | Joseph McCarthy |
| 88 percent of homes with television, 65 to 75 million viewers in 1960 | search result |
| No plot found; rioters lifelong residents | Kerner Commission |
| More than 100 tribes and bands terminated, 1953 to 1964 | Indian termination policy |
| Alcatraz, November 1969 to June 1971; AIM, 1968; law of 1975 | Occupation of Alcatraz; American Indian Movement; Indian Self-Determination Act |
| Strike of 8 September 1965, joined a week later; settled July 1970; farm workers outside the labor law | Delano grape strike; National Labor Relations Act |
| Three states short of 38; Schlafly; NOW, 1966; Friedan, 1963 | Equal Rights Amendment; National Organization for Women; The Feminine Mystique |
| Kameny dismissed in 1957; suits and dresses; groups in every major city within two years | Frank Kameny; Stonewall riots |
| Port Huron Statement, 1962; East Los Angeles walkouts, 1968 | their own pages |

## The facts behind the right answers, second pass

The pages below were downloaded and searched for the statement that a right answer depends on: Shays's Rebellion, Anti-Federalists, John Trumbull, L'Enfant
Plan, American System, Culture of Domesticity, Republican motherhood, Second Party System, Transcendentalism, King Cotton, Copperheads, Fifteenth
Amendment, NAACP, Haymarket affair, William Graham Sumner, Palmer raids, Kellogg–Briand Pact, Japanese invasion of Manchuria, Bretton Woods Conference,
McCarthyism, Sun Belt, Kerner Commission, Montgomery bus boycott, Title IX, Lavender Scare, Tet Offensive, Watergate scandal, Ronald Reagan (the
inaugural address), Labor unions in the United States, Digital divide, Immigration to the United States. The causes of the baby boom are a search result
(put-off marriages, good jobs, help for veterans); historians and economists weigh them differently.

This pass found one fault. A question on the chart of births tied "the years when births were highest" to the students of the 1960s, but
children born in the peak years of 1955 to 1960 were still at school then. It now asks about the first children of the boom.

## Not looked up

- Four right answers rest on general knowledge that no page read states outright: why the treaty of 1928 suited the United States, the usual reply to
  Sumner, television and suburbs as one complaint about sameness, and that the Confederacy could win by holding out.
- Standard course knowledge in the notes to wrong options, in all sets, was written from memory. Some dates in them were checked later (below).
- The lessons were read for truth, but sentences that go beyond the table of developments were not looked up one by one.

For these reasons the log gives `memory` as the basis of the facts of nearly every piece: by the rule of `docs/review-guide.md` one unchecked
statement is enough. The `answer` column says how the right answer itself was checked. The new sets have been read by their writer only.

## Notes on wrong answers (`tools/content_gen/notes_apush.py`)

Each of the 1,395 written wrong answers of the table of 155 developments now has its own note; before, all shared three stock lines. Most
notes rest on the table itself, which was checked in December (`fact-us.md`). A note that names something outside the table (Bull Run, the Townshend
duties, Griswold v. Connecticut and so on) was checked by script: the English Wikipedia article was downloaded and the date or the word that the
note relies on was looked for in its text. 173 articles were checked in this way and every one agreed. They are, with the word or year looked for:

Province of Maryland (Catholic); Writs of assistance (Otis…1761); Gabriel's Rebellion (1800); New York slave revolt of 1712 (1712); Dominion
of New England (1686); Anne Hutchinson (163[78]); Siege of Yorktown (1781) (1781); Battle of Trenton (December 26, 1776); Battles of
Lexington and Concord (April 19, 1775); Boston Massacre (manslaughter); Olive Branch Petition (1775); Quartering Acts (1774); Coercive Acts
(1774); Townshend Acts (1767); Sugar Act (1764); Tea Act (1773); Treaty of Alliance (1778) (1778); Invasion of Quebec (1775) (1775);
Pinckney's Treaty (1795); Convention of 1800 (1800); Treaty of Ghent (1814); Pennsylvania Mutiny of 1783 (1783); Virginia and Kentucky
Resolutions (1798); Albany Plan (1754); Annapolis Convention (1786) (1786); Whiskey Rebellion (repealed); Gibbons v. Ogden (1824); Worcester
v. Georgia (1832); Dartmouth College v. Woodward (1819); 1824 United States presidential election (contingent); Adams–Onís Treaty (1819);
Oregon Treaty (1846); Roosevelt Corollary (1904); Rush–Bagot Treaty (1817); Denmark Vesey (1822); American Colonization Society (1816); The
North Star (anti-slavery newspaper) (1847); Indian Citizenship Act (1924); Long Walk of the Navajo (1864); Nez Perce War (1877); Black Hills
gold rush (1874); First Battle of Bull Run (July 21, 1861); Siege of Vicksburg (July 4, 1863); Battle of Antietam (1862); Battle of
Chancellorsville (1863); Sherman's March to the Sea (1864); Personal liberty laws (1850); Twenty-fourth Amendment to the United States
Constitution (1964); Morrill Land-Grant Acts (1862); Pacific Railroad Acts (1862); Pottawatomie massacre (1856); Gadsden Purchase (1853);
Texas Revolution (1836); Narrative of the Life of Frederick Douglass, an American Slave (1845); The Impending Crisis of the South (1857);
First transcontinental telegraph (1861); Indian Reorganization Act (1934); Dawes Act ((two[- ]thirds); U.S. Steel (1901); Spindletop (1901);
Industrial Workers of the World (1905); Congress of Industrial Organizations (1935); 1912 Lawrence textile strike (1912); Homestead strike
(twelve); Sand Creek massacre (1864); Battle of the Little Bighorn (1876); Edward Canby (Modoc); Progress and Poverty (1879); Coal strike of
1902 (1902); Williams v. Mississippi (1898); Immigration Act of 1917 (literacy); Gentlemen's Agreement of 1907 (1907); Henry Street
Settlement (Wald); Woman's Christian Temperance Union (temperance); United States Children's Bureau (1912); Wabash, St. Louis & Pacific
Railway Co. v. Illinois (1886); Cross of Gold speech (1896); 1892 United States presidential election (1,0\d\d,\d{3}); Pendleton Civil
Service Reform Act (10%); Sherman Silver Purchase Act (1890); Clayton Antitrust Act of 1914 (labor); Executive Order 8802 (1941); Executive
Order 9981 (1948); California Alien Land Law of 1913 (1913); Korematsu v. United States (1944); Doolittle Raid (April 18, 1942); Bombing of
Tokyo (10 March 1945) (March 1945); Ivy Mike (1952); Emergency Banking Act (1933); Panic of 1907 (1907); Taft–Hartley Act (1947); National
Industrial Recovery Act of 1933 (1933); Fair Labor Standards Act of 1938 (1938); Revenue Act of 1926 (tax); Banking Act of 1933 (deposit
insurance); Eighteenth Amendment to the United States Constitution (1919); Seventeenth Amendment to the United States Constitution (1913);
Minor v. Happersett (1875); Jeannette Rankin (1916); Sacco and Vanzetti (murder); Epperson v. Arkansas (1968); Butler Act (1967); Great
Chicago Fire (1871); Monongah mining disaster (1907); New York shirtwaist strike of 1909 (1909); Triangle Shirtwaist Factory fire (acquitt);
Bay of Pigs Invasion (1961); Berlin Blockade (1948); 1960 U-2 incident (1960); Fall of Saigon (1975); RDS-1 (1949); Yuri Gagarin (1961);
Outer Space Treaty (1967); NATO (1949); 1979 oil crisis (1979); United States grain embargo against the Soviet Union (1980); Operation
Rolling Thunder (1965); Cambodian campaign (1970); Eisenhower Doctrine (1957); Teapot Dome scandal (oil); Iran hostage crisis (1981); Civil
Rights Act of 1957 (1957); Griswold v. Connecticut (1965); Regents of the University of California v. Bakke (1978); Three Mile Island
accident (1979); Occupational Safety and Health Act (United States) (1970); National Park Service (1916); James Meredith (1962); Birmingham
campaign (1963); Bonus Army (1932); March on the Pentagon (1967); Greensboro sit-ins (1960); Freedom Riders (1961); Browder v. Gayle (1956);
Twenty-sixth Amendment to the United States Constitution (1971); Twenty-third Amendment to the United States Constitution (1961); Vasco da
Gama (1497); John Cabot (1497); Spanish missions in California (1769); Hernando de Soto (Mississippi); René-Robert Cavelier, Sieur de La
Salle (1682); Fort Caroline (destroy); Acoma Massacre (1599); Medicare Part D (2003); Family and Medical Leave Act of 1993 (1993); Balanced
Budget Act of 1997 (1997); Economic Recovery Tax Act of 1981 (50%); Dissolution of the Soviet Union (1991); Savings and loan crisis (198);
Black Monday (1987) (1987); Partial Nuclear Test Ban Treaty (1963); Strategic Arms Limitation Talks (1972); NATO bombing of Yugoslavia
(1999); World Trade Organization (1995); Oklahoma City bombing (1995); 1998 United States embassy bombings (1998); 1993 World Trade Center
bombing (1993); Homeland Security Act (2002); Authorization for Use of Military Force Against Iraq Resolution of 2002 (2002); Church
Committee (1975); Children's Health Insurance Program (1997); XYZ Affair (179[78]); Reaper (183); Twelfth Amendment to the United States
Constitution (1804); Twenty-second Amendment to the United States Constitution (1951); Smith Act (1940); Barry Goldwater (1953); Gifford
Pinchot (Hetch); Frederick Douglass (National Council of Women); Woodstock (400,000); Flint sit-down strike (1936); Navigation Acts (1651);
Compromise of 1877 (Hayes).

The check shows that the article has the date or the word, not that every phrase of a note was read against it. Common knowledge without a date
("The peace treaty left slavery out", "Britain stayed neutral") was not looked up one by one.
