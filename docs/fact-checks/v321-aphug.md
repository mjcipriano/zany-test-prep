# AP Human Geography, round v3.21 (28 December 2026)

What was read for the topic review of `aphug`: the number of answer choices, the list of topics, the new questions
(`topics_aphug.py`, `topics_aphug_sets.py`), the near misses (`wrong_more_hug.py`) and the changes to older pieces.
"W:" is the English Wikipedia article, read in full text on 28 December 2026. "Search" means that only the summary of a web
search was seen, not the page.

## Four or five answer choices in May 2027: five

| Page (read 28 December 2026) | What it shows |
|---|---|
| Course and Exam Description, https://apcentral.collegeboard.org/media/pdf/ap-human-geography-course-and-exam-description.pdf ("Effective Fall 2020"; the file was made 2 May 2026, changed 18 May 2026, keywords "fall 2026") | Fifteen sample questions, each with choices (A) to (E), for example "(A) Relict boundaries (B) Antecedent boundaries (C) Consequent boundaries (D) Superimposed boundaries (E) Subsequent boundaries"; the answer key has E for questions 3 and 8. "The multiple-choice questions will include both individual and set-based questions." "Approximately 30 to 40% of the multiple-choice questions will reference stimulus material" |
| AP Human Geography Course Overview, https://apcentral.collegeboard.org/media/pdf/ap-human-geography-course-overview.pdf (© 2026; made 7 July 2026, changed 9 July 2026) | "Sample Multiple-Choice Question" with choices (A) to (E) |
| AP Course and Exam Changes, https://apcentral.collegeboard.org/courses/how-ap-develops-courses-and-exams/course-changes-overview (columns "CED to Use for 2026-27", "Most Recent Change", "Future Changes Announced") | English Language and English Literature: "Fall 2024—MCQ answer choices reduced from 5 to 4". AP Human Geography: "CED (Effective Fall 2020)", no change named, none announced |
| Clarifications and Corrections, https://apcentral.collegeboard.org/media/pdf/ap-human-geography-course-and-exam-description-clarifications.pdf (changed 24 June 2026) | Three changes of June 2026: "About AP", links to resources, Progress Checks. Nothing on the exam. The changes page says that a change of the exam design would change the date on the cover of the description |
| Exam page, https://apcentral.collegeboard.org/courses/ap-human-geography/exam | "Mon, May 3, 2027"; "fully digital"; "question types and point values that will remain stable from year to year"; "60 Questions \| 1 Hour \| 50% of Exam Score". No number of choices |
| Coordinator's Manual 2026-27, part 1, https://apcentral.collegeboard.org/media/pdf/ap-coordinators-manual-part-1.pdf | Says nothing about the number of choices |

Not seen: the student site (apstudents.collegeboard.org cannot be reached from here) and the preview in Bluebook. No page says
"four" for this course.

## The topics

The 68 topics and their "essential knowledge" were read in the course description above; `content/coverage/aphug.json` lists them
with the pieces that test each. The skills by weight: concepts 25-36%, spatial relationships 16-25%, data, sources and scale
13-20% each.

## Facts in the new questions and lesson screens

| Statement | Source |
|---|---|
| Mercator keeps direction and enlarges lands near the poles; Greenland looks as large as Africa, which is 14 times as large | W: Mercator projection |
| Gall–Peters is equal-area and distorts shapes; Robinson is a compromise, neither equal-area nor conformal; every flat map distorts | W: Gall–Peters projection; Robinson projection; Map projection |
| GIS stores and combines map layers; remote sensing works from a distance, by satellite or aircraft; satellite navigation finds a position | W: Geographic information system; Remote sensing; Satellite navigation |
| Possibilism: the environment sets limits, culture decides within them | W: Possibilism (geography) |
| A census is recommended every ten years; undercounting is a known problem | W: Census |
| Agricultural density | W: Population density (it says "rural population"; the app keeps "farmers", as the course's textbooks do) |
| Epidemiological transition: Omran's ages of pestilence and famine, receding pandemics, degenerative diseases | W: Epidemiological transition |
| Order of falling death and birth rates and their causes; deaths fell first in northwestern Europe in the late 1700s | W: Demographic transition |
| Ravenstein: short moves, long moves to centers of activity, steps, countercurrents, townspeople move less, most migrants adults, more men over long distances | W: Ernst Georg Ravenstein; Human migration. Women more migratory than men, movement of women between counties greater: search |
| Aging comes from fewer births and longer lives | W: Population ageing |
| Boserup against Malthus; neo-Malthusians and resources | W: Ester Boserup; Malthusianism |
| One child, preference for sons, imbalance of the sexes | W: One-child policy (the question names no country) |
| Asylum seeker and refugee | W: Asylum seeker |
| Hearths and kinds of the six religions; Buddhism spread along the Silk Road and declined in the subcontinent; Sikhism from Punjab at the end of the 1400s | W: Buddhism; Sikhism; Judaism; Hinduism; course description, IMP-3.B.4 and 3.B.5 (which counts Sikhism as universalizing; W says that Sikhs do not actively seek converts, so no question says that they do) |
| Diaspora | W: Jewish diaspora |
| Number words in six languages; Finnish and Hungarian are Uralic; the steppe as the likeliest Indo-European homeland | W: Indo-European vocabulary; Finnish numerals; Hungarian language; Uralic languages; Proto-Indo-European homeland |
| Santa Fe, "Holy Faith", founded in 1610 | W: Santa Fe, New Mexico. San Antonio (named 1691, founded 1718), Los Angeles (1781), San Diego (1769): W, own articles |
| Great Mosque of Xi'an: Chinese forms, a pagoda-like tower, turned toward Mecca | W: Great Mosque of Xi'an |
| Berlin Conference 1884-85: rules for claims, fourteen states with the United States, no African ruler invited | W: Berlin Conference |
| Korean demilitarized zone: about 4 km wide, set up by the armistice of 1953 | W: Korean Demilitarized Zone |
| Sea zones of 12 and 200 nautical miles; passage free in the economic zone; overlapping zones, nearest state or median line | W: United Nations Convention on the Law of the Sea; Exclusive economic zone; Territorial waters; course description, sample question 15 |
| Navajo Nation: president, council, courts; limited tribal sovereignty under federal law | W: Navajo Nation; Indian reservation. Its police: W: Navajo Nation |
| Self-determination; failed state; ethnic nationalism; Nunavut | W, own articles |
| Consequent boundary as a kind of subsequent one; geometric boundary | search (study guides; they differ on whether consequent is a kind of subsequent); geometric: W: Border |
| Redistricting after each ten-year census | W: Redistricting |
| Long lots of French settlers; township squares; settlement patterns | W: Ribbon farm; Seigneurial system of New France; Public Land Survey System. Search for long lots (Canadian Encyclopedia) |
| Hearths of wheat, maize, potato, cassava and sugarcane, and where each spread | W: Neolithic Revolution; Maize; Potato; Cassava; Sugarcane; Columbian exchange |
| Horses among the peoples of the Plains | W: Columbian exchange |
| Second agricultural revolution: rotation with turnips and clover, enclosure, better plows, fewer workers for more food, link with industry | W: British Agricultural Revolution; Industrial Revolution |
| Green Revolution: seeds that need fertilizer and water, larger farms gaining more, harm to waterways | W: Green Revolution |
| Salt from irrigation and the need for drainage | W: Soil salinity |
| Food desert, community-supported agriculture, monoculture, genetically modified crops, aquaculture | W, own articles (GM crops: larger harvests and less insecticide on average) |
| Mediterranean climate: dry summers, wet winters; wheat, grapes and olives | W: Mediterranean climate |
| Women in farming: more than half of the farm workers in many countries of Africa; harder to get land, tools and credit | W: Gender roles in agriculture. Equal access would raise women's harvests (FAO 2011, by 20 to 30%): search |
| Megacity over 10 million | W: Megacity. Metacity over 20 million (UN-Habitat 2006): search |
| World city; boomburb; exurb | W: Global city; Boomburb; Commuter town |
| Burgess, Hoyt, Harris and Ullman | `v320-hl-social.md`; W: Urban structure |
| Latin American model (Griffin and Ford 1980: center, spine, elite sector, poorer rings outward) | search |
| Galactic city: a weakened center, suburbs with clusters along a ring highway | search (study guides; they differ on who proposed it) |
| Bid rent | W: Bid rent theory |
| Blockbusting, redlining, inclusionary zoning, brownfield, infill, urban growth boundary, New Urbanism, transit-oriented development, smart growth, environmental justice, ecological footprint, urban renewal | W, own articles. Contract buying in installments (the Elm Street text): W: Blockbusting |
| Informal settlement and security of tenure | W: Slum |
| Where and why industry began; its spread by about 1840 | W: Industrial Revolution |
| Containers and break-bulk cargo | W: Containerization; Break-bulk cargo |
| GNI = GDP + income from abroad − income paid abroad | W: Gross national income |
| HDI: life expectancy, education, income. GII: reproductive health, empowerment, labor market | W: Human Development Index; Gender Inequality Index |
| OPEC, Mercosur (Argentina, Bolivia, Brazil, Paraguay, Uruguay), WTO, IMF conditions, neoliberal policies | W, own articles |
| Export-processing zone, international division of labor, post-Fordism, just-in-time | W: Free-trade zone; New international division of labour; Post-Fordism; Just-in-time manufacturing |
| Growth pole: a leading industry whose links spread growth (Perroux) | search (transportgeography.org, San José State University) |
| Quinary sector: the highest level of decision making; writers differ on what else belongs to it | search |
| Economies of scale; local multiplier effect, and its reverse when a large employer leaves; comparative advantage; packing and cracking; rule of 70 | W: Economies of scale; Local multiplier effect; Comparative advantage; Gerrymandering; Doubling time |
| Dispersed, linear and clustered settlements; reference and thematic maps; types of diffusion | W: Dispersed settlement; Linear settlement; Nucleated village; Thematic map; Cultural diffusion |
| Members of the EU (27), NATO (32), ASEAN (11), the African Union (55) and the Arctic Council (8) | W: Member state of the European Union; Member states of NATO; ASEAN; Member states of the African Union; Arctic Council. Every name in `map_figures.py` was found on its page by code, and the totals agree |
| 17 Sustainable Development Goals, 2015 | W: Sustainable Development Goals |
| Coffee from Ethiopia, Brazil the largest grower; tomatoes from the Americas | W: Coffee; Columbian exchange |

## Changed in older pieces

- "Subsequent boundary" was defined as a border "to reflect cultural differences" and both of its situations showed what the course calls a
  consequent boundary. It is now "drawn after an area has been settled, as its peoples and states take shape", with new situations, and the
  hard lesson names both.
- The lesson said "African Union: all 55 states of Africa". One of the 55 is the Sahrawi Republic, whose land Morocco claims
  (W: African Union). The screen now says so.
- The three densities are Topic 2.1. Their question type and lesson screen stood under Unit 1 and now stand under Population.
- A question on city sizes offered, as a wrong answer to "Which country has a primate city?", a country whose first city was 2.1 times
  its second. The term means more than twice as large, so that answer was right as well. Such countries now stay below two times.
- Situations that showed two of the terms on offer: a map that shades counties (formal region, choropleth map), a radio station's
  listeners (functional region, distance decay), "Nearly everyone in Japan shares one language and identity" (nation-state, nation),
  "Hundreds of technology companies gather in one valley" (agglomeration, quaternary sector), a flood that drives people to another
  province (internally displaced person, push factor), and others. Those pairs are in `OVERLAPS` in `hug_gen.py` and are not offered
  side by side.
- A map question needed the Pythagorean theorem, which the course does not ask. It now asks for the scale of an enlarged copy.
