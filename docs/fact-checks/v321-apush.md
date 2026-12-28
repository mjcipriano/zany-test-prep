# v3.21, AP U.S. History: sets for thin topics, and the review of the whole course (28 December 2026)

`tools/content_gen/topics_apush.py`: 52 source sets, 156 questions, written for topics of the course description that had
fewer than four questions or rested on one source. 29 sets on primary texts (8 of them pairs), 2 paintings, 15 tables and
charts, 4 passages written for the app and 2 mixed. (Counted by the test: 40 cut texts.)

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
| slave-trade-arrivals | SlaveVoyages estimates | **memory and search**: the page itself could not be read. About 388,000 for North America, about 40 percent for Brazil and 29 percent for all British ports are confirmed by search (PBS, National Park Service pages). The other regional totals are the published estimates as known to the writer |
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
| McCarthy's speech of February 1950 | Joseph McCarthy |
| 88 percent of homes with television, 65 to 75 million viewers in 1960 | search result |
| No plot found; rioters lifelong residents | Kerner Commission |
| More than 100 tribes and bands terminated, 1953 to 1964 | Indian termination policy |
| Alcatraz, November 1969 to June 1971; AIM, 1968; law of 1975 | Occupation of Alcatraz; American Indian Movement; Indian Self-Determination Act |
| Strike of 8 September 1965, joined a week later; settled July 1970; farm workers outside the labor law | Delano grape strike; National Labor Relations Act |
| Three states short of 38; Schlafly; NOW, 1966; Friedan, 1963 | Equal Rights Amendment; National Organization for Women; The Feminine Mystique |
| Kameny dismissed in 1957; suits and dresses; groups in every major city within two years | Frank Kameny; Stonewall riots |
| Port Huron Statement, 1962; East Los Angeles walkouts, 1968 | their own pages |

## Not looked up

Standard course knowledge in notes to wrong options was written from memory: for example the dates of the XYZ affair, the reaper, the Twelfth and
Twenty-second Amendments, the Smith Act, the Freedom Riders, the sit-down strikes, Goldwater's election, Pinchot's own support for the dam, Douglass's last
day, half a million people at Woodstock, and the dismissal of the air traffic controllers.
