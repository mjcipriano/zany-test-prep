# hist-us: source sets for AP U.S. History

`tools/content_gen/history_sets_apush.py`: 24 sets, 72 questions (6 easy, 10 medium, 8 hard sets). 14 single
primary texts, 3 pairs, 4 secondary passages written for the app, 2 bar charts and 1 table.
By period: 1 has 1 set, 2 has 2, 3 has 3, 4 has 3, 5 has 3, 6 has 4, 7 has 4, 8 has 3, 9 has 1. A question on a link to another
period is filed under that period's skill.

## Where the texts were read

Cut by script from these files and checked again afterward: all pieces between cuts are substrings of the file
(whitespace, quotation marks and dashes normalized; italics marks dropped). `--` is printed as a dash.

| Set | File (GITenberg mirror of Project Gutenberg unless stated) | First published |
|---|---|---|
| hariot-roanoke | 4247, the 1590 de Bry edition; 1588 first edition per Wikipedia | 1588 |
| equiano-crossing | 15399 | 1789 |
| paine-parent-country | 147 | 1776 |
| banneker-jefferson | 38479, L. M. Child, The Freedmen's Book. Child modernized the wording (Founders Online shows other wording), and the credit line says so | 1865 (letter 1791) |
| size-of-republic | 1404 (Federalist 10); 31891, P. L. Ford, Essays on the Constitution (Agrippa IV) | 1787 |
| cherokee-removal | 10858, Messages and Papers of the Presidents (Jackson, December 6, 1830); 50560, H. H. Jackson, A Century of Dishonor, which quotes the Cherokee Phoenix without a date ("about 1830" is ours, from its place in her account) | 1830; 1881 |
| grimke-appeal | 9915 | 1836 |
| freeport-alton | 15393, American Eloquence, vol. 3 (Douglas); 2656, Writings of Lincoln, vol. 4 (Lincoln) | 1858 |
| anderson-letter | 38479 | 1865 |
| zitkala-sa-school | 10376, American Indian Stories, 1921 (essay first printed 1900) | 1900 |
| wells-memphis | 14975 | 1892 |
| aguinaldo-appeal | 12996 | 1899 |
| newbern-minister | 21093, Journal of Negro History, vol. 4, no. 4, October 1919. "[thinks]" is our gloss | 1919 |
| hoover-relief | 5037, annual message of December 8, 1931 (federal work) | 1931 |
| fdr-manpower | 5767, fireside chat of October 12, 1942 (federal work) | 1942 |
| eisenhower-loyalty, johnson-voting | NLTK `state_union` corpus on GitHub (transcripts from C-SPAN; federal works). In Johnson's text "books-and" is printed with a dash | 1953, 1965 |

## Facts checked (page read, December 22, 2026)

| Claim | Page | Result |
|---|---|---|
| Hariot served Raleigh, was on the 1585-86 voyage, and answered bad reports by returned colonists | Wikipedia, Thomas Harriot; the last point in the text of 4247 itself | confirmed |
| Winthrop, 1634: God had cleared the colonists' title by smallpox | Winthrop Papers, masshist.org, PWF03p172 (letter to D'Ewes, July 21, 1634) | confirmed |
| Virginia, total population 1660 to 1760 | Wikipedia, List of colonial and pre-Federal U.S. historical population (cites Historical Statistics, chapter Z) | confirmed |
| Virginia, Black population 950; 3,000; 16,390; 26,559; 60,000; 140,570 in the six years shown | alansinger.net, 294-colonial_122.pdf; same totals as chapter Z, but the page names no source | shares computed (3.5, 6.9, 28.0, 30.3, 33.3, 41.4). Chapter Z itself could not be opened: the caption's credit for the Black counts rests on the match of the totals |
| Virginia code of 1705, white servants' protection, link to Bacon's Rebellion | Wikipedia, Virginia Slave Codes of 1705 | confirmed |
| Equiano's book 1789; Wilberforce's first speech May 1789 | Wikipedia, on the Narrative and on Wilberforce | confirmed. The date of the crossing was not confirmed and was cut |
| Banneker sent a manuscript almanac on August 19, 1791 | Wikipedia, Benjamin Banneker; text of 38479 | confirmed |
| Exports 1805 to 1811: 95.6, 101.5, 108.3, 22.4, 52.2, 66.8, 61.3 million dollars | Pitkin, A Statistical View of the Commerce of the United States, 1816, on distantreader.org (read through WebFetch, once); 1807 and 1808 also in Johnson, Union and Democracy (22461) | confirmed |
| Embargo: Federalist recovery, New England's losses | Wikipedia, Embargo Act of 1807 | confirmed |
| Cherokee Nation v. Georgia and Worcester v. Georgia, removal afterward | Wikipedia, Worcester v. Georgia | confirmed |
| Grimké's family, move and pamphlet; gag rule of May 26, 1836, repealed 1844 | Wikipedia, Angelina Grimké; Gag rule (United States) | confirmed |
| Freeport answer, southern reaction, split of 1860 | Wikipedia, Freeport Doctrine | confirmed |
| Homestead, Morrill and Pacific Railroad Acts of 1862, southern opposition before the war | Wikipedia, three pages | confirmed |
| Zitkala-Ša: nation, Carlisle, 1900 essay | Wikipedia, Zitkala-Ša | confirmed |
| Knights: 729,677 reported in 1886, about 100,000 in 1890, women and Black members; Federation: Gompers, craft unions, women and Black workers | Wikipedia, Knights of Labor; American Federation of Labor | confirmed |
| CIO organized auto and steel plants by industry | Wikipedia, Congress of Industrial Organizations | confirmed |
| Immigrants by country, 1880-89 and 1900-09 | DHS Yearbook 2019 (PDF), Table 2 | confirmed (read once) |
| 1924 quotas on the census of 1890 | Wikipedia, Immigration Act of 1924 | confirmed |
| Memphis lynching, destruction of the Free Speech | Wikipedia, Ida B. Wells | confirmed. The page does not mention the streetcar boycott; Wells's text does |
| Washington in Atlanta, 1895 | Wikipedia, Atlanta Exposition Speech | economics confirmed; "patience" not stated there |
| Philippines ceded for $20 million, fighting from February 4, 1899, the League's members | Wikipedia, Philippine-American War | confirmed |
| Great Migration: causes, housing, riots of 1917 and 1919 | Wikipedia, Great Migration (African American) | confirmed |
| Federal relief grants from May 1933; Hoover's loans | Wikipedia, Federal Emergency Relief Administration | confirmed |
| Hoover carried six states in 1932 | Wikipedia, 1932 presidential election | confirmed |
| Order 9066, camps | Wikipedia, Executive Order 9066 | page gives 112,000 and 125,000: ours says "more than 110,000", two-thirds citizens |
| Randolph's demands, 1941 | Wikipedia, March on Washington Movement | confirmed |
| About two million women lost jobs after the war, participation stayed higher | Wikipedia, Women in the workforce | confirmed |
| McCarthy's chairmanship, January 1953 | Wikipedia, Joseph McCarthy | confirmed |
| Palmer raids: dates, arrests, 556 deported | Wikipedia, Palmer Raids | confirmed |
| Levittown: potato fields, 26 steps, 30 houses a day, 17,447 homes, lease clause, federal loans | Wikipedia, Levittown, New York | confirmed |
| Voting Rights Act: examiners, tests; acts of 1957, 1960, 1964 | Wikipedia, Voting Rights Act of 1965; Civil Rights Act of 1957 | confirmed |
| Meatpacking moved to Iowa, Nebraska, Colorado; Chicago yards closed 1971; wages fell | Wikipedia, Meat-packing industry | confirmed |
| Storm Lake: refugees, 1982 sale, 1.2% and 40.8% Hispanic or Latino, languages | Wikipedia, Storm Lake, Iowa | confirmed |
| Tai Dam flight and resettlement; law of 1986 | Wikipedia, Tai Dam people; Immigration Reform and Control Act of 1986 | confirmed |
| Indian Reorganization Act | Wikipedia | confirmed |

## Not checked

- Standard course knowledge in notes and explanations was not looked up line by line (some of it was later: see Blind reading): Jefferson's remarks in Notes on the State
  of Virginia, kinship among enslaved people, the American System, the Burke Act, relocation, redlining, the unemployment rate of
  1932, the Hmong in Laos, and what the wrong options' laws did.
- Wikipedia pages were read through WebFetch, which summarizes.
- The two bar charts and the table have not been rendered in the app.

## Blind reading (December 22, 2026)

A second reader answered all 72 questions on the 24 sources without the keys: 72 of 72 agree with the key. No key was
found to be contestable; the doubts were about wrong options and cues, and these were changed (keys and item count are the same):

| Set | Change |
|---|---|
| eisenhower-loyalty | The excerpt began a sentence with "Their second purpose" and no first one. The sentence before it in the speech is now included, and the second question asks about the "two clear purposes" |
| virginia-population | An option of the first question named Bacon's Rebellion, the key of the second. "Leisler's Rebellion in New York" was the only option with a place. The explanation now says that some historians give more weight to the supply of servants |
| packing-town | The passage said the refugees came "after the Vietnam War", which answered the question about them. It now says "from Southeast Asia", and the wrong options (Korea, the Philippines, China in 1949) gave way to three from the 1960s and 1970s. The 1996 option in the third question was absurd |
| hoover-relief | Two silly options replaced (Congress removes Hoover; the Republicans nominate Roosevelt) |
| immigration-table | The Homestead Act was not later than the table; now the Indian Citizenship Act of 1924 |
| equiano-crossing | Two weak options replaced (tips for shipowners; the Catholic Church in Virginia) |
| anderson-letter | An option that had him thank the colonel replaced |
| zitkala-sa-school | Note on relocation cut down to what the page read supports |

Pages read for the changes (all through WebFetch):

| Claim | Page | Result |
|---|---|---|
| Elections of 1932: Hoover the nominee, 12 Senate seats and the majority lost, House Democratic before and after | senate.gov, 1932 Political Realignment; Wikipedia, 1932 United States elections | confirmed |
| Servants' supply falling from the 1660s and sharply about 1680; Bacon's Rebellion one of several explanations, historians disagree | Encyclopedia Virginia, Indentured Servants in Colonial Virginia | confirmed |
| Leisler: New York, 1689 to 1691 | Wikipedia, Leisler's Rebellion | confirmed |
| Marriages of enslaved people had no legal standing | Wikipedia, Slave marriages in the United States | confirmed |
| Paris agreement of 1973: no article on emigration to the United States | text at cvce.eu | confirmed |
| Law of 1965: seven preferences, relatives and skills, refugees last | Wikipedia, Immigration and Nationality Act of 1965 | confirmed |
| Hmong fought on the American side in Laos and fled in 1975; Tai Dam went from northwestern Vietnam to Laos and Thailand, and to Iowa in 1975 | pages.stolaf.edu/hmg/history; Iowa PBS, Iowa Invites Southeast Asian Refugees | confirmed |
| Law of 1996: enforcement, deportation, bars on return | Cornell LII | confirmed |
| Indian Citizenship Act, June 2, 1924; Burke Act and citizenship; relocation program; Enforcement Acts | Wikipedia, four pages | confirmed |
| Jefferson: "in reason much inferior", "as a suspicion only" | Query XIV at teachingamericanhistory.org | confirmed |
| Eisenhower's added sentence | same corpus file as the rest of the excerpt | cut by hand from the file, compared by script |

Kinship among enslaved people: the National Park Service's page on the Chesapeake confirms fictive kin formed after sales;
it does not mention shipmates or "aunt" and "uncle" as terms of address, so those details remain unchecked. The 12 new or reworded
options have not had a blind reading of their own.

Not changed: `history_sets.build_sets` never uses a letter twice in a set, so a student who notices can rule out a letter
on the second and third question. That is shared code for the three histories.
