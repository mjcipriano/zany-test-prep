# v320-hist-us: thirty more source sets for AP U.S. History

`tools/content_gen/history_sets_apush2.py`: 30 sets, 90 questions (9 easy, 12 medium, 9 hard sets). 16 sets on primary
texts (17 texts, one pair), 8 pictures, 3 sets on passages written for the app (two are pairs of opposing historians) and 3 charts.
With the first module the course has 54 sets: 3, 4, 7, 7, 6, 8, 9, 7 and 3 for Periods 1 to 9, which is 5.6, 7.4, 13.0,
13.0, 11.1, 14.8, 16.7, 13.0 and 5.6 percent. All pages below were read on December 27, 2026.

## The exam

*AP U.S. History Course and Exam Description*, effective Fall 2026 (apcentral.collegeboard.org, PDF, read directly): 55
multiple-choice questions in sets of three or four on "one or more stimuli, including primary texts, secondary texts, images
(artwork, photos, posters, cartoons, etc.), charts or other quantitative data, and maps"; at least one set of paired texts;
units 4 to 6, 6 to 8, 10 to 17 (Units 3 to 8) and 4 to 6 percent; skills 1 to 5. The 17 sample questions were read for the form of
the stems. None was copied, and none of their sources is used here.

## Where the texts were read

Cut by `cuts.py` (session script) from the downloaded page. The words around every cut are kept in `tools/tests/data/us2/`, and
`test_history_sets_us2.py` compares each piece with them. White space, quotation marks and dashes are normalized, note numbers and
italics marks are dropped, and words broken at a line end in the scanned court reports are joined.

| Set | Page | First published |
|---|---|---|
| coronado-pueblos | Gutenberg 50448, Winship's translation in the 14th report of the Bureau of American Ethnology (a federal work) | 1896 |
| canassatego-land | Gutenberg 18635, The Treaty Held with the Indians of the Six Nations at Philadelphia, in July 1742 | 1743 |
| flushing-remonstrance | English Wikipedia, Flushing Remonstrance, which quotes the end of the petition. Not the holder's own page: the New York State Archives could not be reached. The old spelling is as quoted there | 1657 |
| reed-sentiments | Library of Congress, rbpe.14600300, the Library's transcription (tile.loc.gov) | 1780 |
| cornplanter-washington | Gutenberg 52347, The Cornplanter Memorial, which prints the speech. American State Papers has it under December 1, 1790 | 1832; 1867 |
| forten-resolutions | Gutenberg 31178, Garrison, Thoughts on African Colonization | 1832 |
| robinson-turnout | Gutenberg 72757 | 1898 |
| guadalupe-hidalgo | avalon.law.yale.edu, guadhida.asp | 1848 |
| elliott-civil-rights | Gutenberg 22240, Masterpieces of Negro Eloquence, "extracts from a speech" | 1874; 1914 |
| yick-wo | Library of Congress, United States Reports 118 U.S. 356 (scanned text) | 1886 |
| ford-wages | Gutenberg 7213. The two cuts stand far apart in the book (chapters on wages and on prices) | 1922 |
| hughes-epilogue | Gutenberg 74745 | 1926 |
| fdr-neutral | Gutenberg 5767 (federal work) | 1939 |
| tonkin-war-powers | avalon.law.yale.edu, tonkin-g.asp and warpower.asp (federal works) | 1964, 1973 |
| hernandez-texas | Library of Congress, United States Reports 347 U.S. 475 (scanned text) | 1954 |
| bush-ada | archives.gov, transcript NAID 6037492. "To gain elusive promise" is what the transcript prints | 1990 |

## Pictures

Records in `content/images/apush.json`. Each picture was looked at 320 pixels wide, as a phone shows it, and again at full size
against its `alt`.

| Picture | Holder's record | Note |
|---|---|---|
| fishing-virginia, horse-america, camp-meeting, protectors, food-poster | loc.gov items 2001695730, 97514739, 96510018, 94507245, 2002720472 | "No known restrictions on publication" |
| road-los-angeles | loc.gov item 2017769825 | Farm Security Administration collection, a federal work |
| caution-boston | loc.gov rbpe.06002200; the Library's transcription compared with the picture | The Library's record for broadsides says only that copyright status was not determined. The rights line in the ledger is the public domain statement on the National Park Service's copy at Wikimedia Commons. Printed in 1851 |
| gas-shortage | archives.gov, Seattle exhibit "Picturing the Century", NAID 555519 | Environmental Protection Agency, a federal work; the exhibit gives May 1974. The rights line is the general one of the National Archives |

- The British Museum's record (search result) describes the man in the background of the Horse America as a French officer with a large
  fleur-de-lis flag, and the rider as George III.
- The Library's summary of the Puck cartoon names Cornelius Vanderbilt; its subject heading is William H. Vanderbilt (1821 to 1885).
  Cornelius had died in 1877, so the credit says William.
- The English words of the food poster are those of the Library's title for the Yiddish poster and for a second record of the design. The
  Yiddish was not translated by us.
- Theodore Parker as the author of the Boston notice: teachinghistory.org and a catalog record (search results).

## Charts

| Chart | Source | State |
|---|---|---|
| People in towns by region, 1820 to 1860 | Census Bureau figures as given in Wikipedia, Urbanization in the United States | read directly; census.gov could not be reached |
| Women in office work, 1870 to 1920 | officemuseum.com, citing Kwolek-Folland, Engendering Business, 1994, p. 4 | **search result only**: 2.5, 4.4, 19, 30, 38, 49, rounded in the chart. The definition is the one given there. Other definitions differ: a working paper that cites Goldin has 15 percent for 1890; an NBER paper agrees on about 50 percent for 1920 |
| People born abroad, 1910 to 2010 | Wikipedia, Immigration to the United States, table (read directly); Census Bureau working paper 81 (search result) for 1910, 1930, 1950, 1970, 1990; working paper 96 (search result) for 2010 | confirmed twice |

## Facts in the questions and notes

| Claim | Page | Result |
|---|---|---|
| Maize spread north from Mexico into the Southwest | Course and Exam Description, KC-1.1.I.A | confirmed |
| Castañeda wrote "twenty years and more" after the expedition | his own preface in Gutenberg 50448 | confirmed |
| In Castile the husband administered the household's property | search, articles on the Laws of Toro, 1505 | confirmed; the dowry stayed the wife's, so the note says "control" |
| Dances banned, masks and prayer sticks burned; 1675 arrests; revolt of 1680; twelve years | Wikipedia, Pueblo Revolt | confirmed |
| Roanoke and Jamestown short of food, demands and fighting; 60 of 214 alive after the winter of 1609 to 1610 | Wikipedia, Roanoke Colony; Jamestown, Virginia | confirmed |
| Canassatego's part in 1742; Kittochtinny Hills are Blue Mountain | Wikipedia, Canassatego; Blue Mountain (Pennsylvania); the text itself | confirmed |
| Stuyvesant's order against sheltering Quakers; signers not Quakers; Holland's freedom | Wikipedia, Peter Stuyvesant; Flushing Remonstrance; history.nycourts.gov (second reader) | a fine of 50 pounds is confirmed by both; prison as the set penalty only by Wikipedia, so the credit says "a heavy fine" |
| Reed's broadside, June 1780; husband president of Pennsylvania's council | Wikipedia, Esther de Berdt | confirmed |
| Married women's property laws from 1839; New Jersey's women voters until 1807 | Wikipedia, two pages | confirmed |
| French alliance, February 1778 | Wikipedia, France in the American Revolutionary War | confirmed |
| Sullivan's campaign of 1779, 40 villages; Fort Stanwix, 1784; treaty of Canandaigua, 1794; purchases only by federal treaty | Wikipedia, four pages | confirmed |
| 697,697 enslaved people in 1790; Virginia statute of January 1786; Pennsylvania act of 1780 | Wikipedia, three pages | confirmed ("almost 700,000") |
| Colonization Society, December 1816; 3,000 people at Bethel, January 1817 | Wikipedia, American Colonization Society; James Forten | confirmed |
| Camp meetings, free will against predestination, reform after the revivals; Massachusetts, 1833 | Wikipedia, Camp meeting; Second Great Awakening; Separation of church and state | confirmed |
| Lowell strikes; Robinson's age and suffrage work | Wikipedia, Harriet Hanson Robinson; her book | confirmed. The page says the strike of 1836 was over the price of board; she also names a wage cut. The questions name neither |
| California land law of 1851; New Mexico a territory until 1912 | Wikipedia, three pages | confirmed |
| The name Town Destroyer given to Washington in 1753 | Wikipedia, Town Destroyer | confirmed; the question now asks what Cornplanter makes of it |
| Arrivals of 805,228 in the year before the first quota law, 309,556 in the next; literacy test of 1917; bracero program 1942 to 1964 | Wikipedia, Emergency Quota Act; Immigration Act of 1917; Bracero program | confirmed |
| Texas gave up its claim in New Mexico in 1850 for payment of its debts; Arizona a territory of its own in 1863 | Wikipedia, Compromise of 1850; Arizona Territory | confirmed |
| Church taxes in Connecticut to 1818, New Hampshire to 1819, Massachusetts to 1833 | second reader (three pages); Massachusetts also Wikipedia | confirmed; the passage says "in most states" |
| Sims arrested April 3 and sent off April 13, 1851 | Wikipedia, Thomas Sims | confirmed |
| Civil Rights Act of 1875, weak enforcement, 1883 decision | Wikipedia, Civil Rights Act of 1875 | confirmed |
| Yick Wo: 1886, Matthews, non-citizens protected | Wikipedia, Yick Wo v. Hopkins; the opinion | confirmed |
| Grady in New York, 1886, with J. P. Morgan and H. M. Flagler present; Birmingham founded in 1871 | Wikipedia, two pages | confirmed |
| Southern income 51 percent of the average in 1880 and 1900 | search, a chapter by Mandle and an article by Reid, both on Easterlin's figures | confirmed (search result) |
| A quarter of southern mill workers under sixteen, 1880 to 1910; Black workers kept out of the spinning rooms | search, historians.org, "Mill Village and Factory" | confirmed (search result). Some Black men had other jobs at the mills, so the passage speaks only of the spinning rooms |
| 47 percent of southern farms worked by tenants in 1900 | search, article on archive.org | confirmed (search result); the passage says "nearly half" |
| Food Administration: voluntary pledges, no ration books | search, National Archives at Fort Worth and Boston | confirmed (search result) |
| Hughes's poem first printed March 1925; Harlem about 10 percent Black in 1910 | Wikipedia, I, Too; Harlem | confirmed. His year of birth is disputed, so his age was cut |
| Ford: about 53,000 men hired a year to keep 14,000; "a kind of profit-sharing plan" with a five-dollar minimum "under certain conditions", January 1914 | his own book, Gutenberg 7213 | confirmed |
| Neutrality Acts, Nye Committee, act of November 4, 1939; fleet moved to Hawaii in 1940; Lend-Lease, March 1941 | Wikipedia, four pages | confirmed |
| Wilson, August 19, 1914: "impartial in thought as well as in action" | search, American Presidency Project and Miller Center | confirmed |
| Lange worked for the Resettlement Administration, later the Farm Security Administration | Wikipedia, Dorothea Lange | confirmed |
| War Powers Resolution passed over a veto, November 7, 1973 | Wikipedia, War Powers Resolution | confirmed |
| GI Forum, 1948; its lawyers and those of LULAC in Hernandez; school walkouts of 1968; grape boycott | Wikipedia, four pages | confirmed |
| Two homes in three with a television in 1955 (Census survey of June 1955, 67.2 percent, found by the second reader in Broadcasting-Telecasting, 1958; Wikipedia's 75 percent was dropped); "under God", 1954; "Howl" read October 1955; bus boycott from December 5, 1955 | Wikipedia, four pages | confirmed |
| Women married "just over 20" in the 1950s | search, Miller Center | confirmed (search result) |
| Oil embargo of October 1973, price up nearly 300 percent by March 1974; fuel economy law of 1975 | Wikipedia, two pages | confirmed |
| Immigrants of 2010: 53 percent from Latin America, 28 percent from Asia | search, Census Bureau, ACS-19 | confirmed (search result). The European share for 1910 was not found, so the note says "the great majority" |
| ADA: votes of 377 to 28 and 91 to 6; roots in the act of 1973; Capitol climb of March 1990 | Wikipedia, two pages | confirmed |

## Not checked, or checked only in part

- Standard course knowledge in the notes to wrong options was not all looked up line by line: for example the Beaver Wars, Dorothea
  Dix, In re Debs, E. C. Knight, the Refugee Act of 1980, the Southern Homestead Act, the crash of 1920 to 1921 in farm prices, "California tried to turn some of
  them away" (1936), and the views of Marcus Garvey and Madison Grant.
- Wikipedia pages were read as downloaded text and searched for the claim; they were not read from end to end.
- The three charts and the picture questions have not been looked at in the running app.

## Blind reading (December 27, 2026)

A second reader answered all 90 questions without the keys: 90 agree. The doubts led to these changes; no key letter changed its meaning.

| Set | Change |
|---|---|
| how-revolutionary | Church taxes "in most states"; "many" loyalists; stem of the second question reworded, since fifties-conformity asked it in the same words |
| horse-america | Fleurs-de-lis named under the picture; three wrong options are now real complaints of the colonists |
| fifties-conformity | "Two homes in three"; the keys of the second and third questions no longer repeat the passage; a clearer option on novels |
| ford-wages | Credit line describes the plan of 1914; the second question asks about "this excerpt" and uses Ford's own figures |
| foreign-born-share | First question now reads the chart against a claim; the other two no longer name quotas in both keys, and use real causes of other dates. The question on where people came from went into an explanation |
| gas-shortage | A question on why the photographer framed the sign and the cyclist replaces the one on the speed limit |
| cornplanter-washington, hughes-epilogue, caution-boston, flushing-remonstrance, guadalupe-hidalgo, forten-resolutions, new-south-mills, protectors-industries | Wording of a stem, title, credit, gloss, description or option |
| urban-regions, road-los-angeles, women-office-work, hernandez-texas, bush-ada | Weak options replaced |

Kept: the first question on the food poster. The credit line has to give the English words, and the student must still turn them into an appeal.

The reader could not open some full texts. They were read here, on the pages named under "Where the texts were read": Cornplanter, Elliott,
the Bethel resolutions (Gutenberg), Reed (Library of Congress transcription), Yick Wo and Hernandez (Library of Congress, scanned reports), each
checked around the cuts and not from end to end. The Puck date, February 7, 1883, is in the Library's record 94507245, read directly. The shares of
people born abroad are in a table on Wikipedia, read directly, and in two Census Bureau papers seen as search results. **Still search results only:** the
47 percent of southern farms worked by tenants, southern income at 51 percent of the average, the quarter of mill workers under sixteen, and
the women in office work.

The changed questions have not had a second blind reading.
