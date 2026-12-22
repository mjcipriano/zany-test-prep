# sat-evidence: Command of Evidence, third batch of short texts

Files: `tools/content_gen/short_texts3_evidence.py` (EVIDENCE 45, GRAPHS 50) and
`tools/tests/test_short_texts3_evidence.py`.

## What is there

- EVIDENCE: 11 easy, 18 medium, 16 hard. Twelve are about invented works or artists; the title of
  each says "(an invented novel)" and so on, and the quotations were written for the app.
- GRAPHS: 12 easy, 20 medium, 18 hard; 16 tables, 18 grouped bar charts, 16 two-line graphs.
- Two displays hold real data ("Farms by Size", "Degrees by Decade"). All other data, studies,
  researchers and places are invented, including data about real materials and foods
  (concrete with ash, paper, aluminum, broccoli, electric cars), which were kept plausible.
- The Assessment Framework for the Digital SAT Suite (College Board) was read for the form: the
  section uses only tables, bar graphs and line graphs, and asks for no calculation. No official
  question was read or copied.

## Facts checked (December 2026)

Pages were read through WebFetch, which answers questions about a page and does not show it whole.

| Claim in the text | Page read | Result |
|---|---|---|
| U.S. farms by size, 2017 and 2022; total fell by more than 100,000 | USDA NASS, "Farms and Farmland" highlights, 2022 Census of Agriculture (Census22_HL_FarmsFarmland.pdf) | Confirmed; the size classes add up to the totals on the same page (2,042,220 and 1,900,487) |
| The census of farms is taken every five years | Wikipedia, United States Census of Agriculture | Confirmed |
| Share of men and women 25 and older with a bachelor's degree, 1970 to 2020 | NCES, Digest of Education Statistics 2023, table 104.10 | Confirmed; men's row asked for twice, women's once |
| Cleaner shrimp remove parasites from fish at cleaning stations | Wikipedia, Cleaner shrimp | Confirmed |
| Turtles hatch mostly at night and head for the brightest horizon | Wikipedia, Sea turtle | Confirmed; the slope of the beach is not on the page and is only the rival idea in the item |
| Dolphins ride bow waves; it is called play | Wikipedia, Bow riding | Confirmed; saving effort is an invented biologist's suggestion |
| Young hoverflies and ladybugs eat aphids; hoverflies visit flowers | Wikipedia, Hoverfly; Coccinellidae | Confirmed; "by the hundred" cut, and the effect of flower strips is given to one group of farms |
| Cold turns starch to sugar in plants; carrots sweeten after frost | Michigan State University Extension (kale, collards, chard); Discover magazine (carrots) | Confirmed as an explanation that is offered, which is how the item puts it |
| Lime lumps in old mortar: once put down to poor mixing; can seal cracks | Wikipedia, Roman concrete | Confirmed; the harbor wall in the item is invented |
| Grip strength is measured in older patients | Wikipedia, Grip strength | Confirmed; a line about falls and longer illnesses was not on the page and was cut |
| Seagrass needs a lot of light | Wikipedia, Seagrass | Confirmed |
| Low-frequency ship noise overlaps the calls of baleen whales | CBC News report of a 2024 study | Confirmed |
| Rings in crab traps let small crabs escape | South Carolina Department of Natural Resources | Confirmed |
| Making cement releases much carbon dioxide | Wikipedia, Cement | Confirmed |
| Concrete with fly ash is weaker early and can be stronger later | Federal Highway Administration, Fly Ash Facts, ch. 3 | Confirmed |
| Vitamin C dissolves in water and leaches into cooking water | Wikipedia, Vitamin C | Confirmed; the page also names other causes, so the "mostly water" view is an invented chemist's |
| An electric car loses range in the cold, more with the heater on | AAA, Electric Vehicle Range Testing Report (12% without, 41% with, at 20°F) | Confirmed; the item's data are invented and show a larger loss |
| Drip lines water the roots, lose less to the air, and cost more at first | Wikipedia, Drip irrigation | Confirmed |
| Cows eat less and give less milk in heat; shade helps | University of Minnesota and University of Missouri Extension | Confirmed; the first draft's loss (over half at 100°F) was too large and was redrawn |
| Aluminum can be recycled again and again; paper fibers grow too short | Wikipedia, Aluminium recycling; Paper recycling | Confirmed; the strengths in the graph are invented |
| Idle devices draw power that adds up | Wikipedia, Standby power | Confirmed |
| Young cod eat copepods | Wikipedia, Atlantic cod | Confirmed; the link to a spring bloom is not on the page and is part of the item's scene |

Cut down to an invented setting because no source was read: hospital windows and recovery,
interrupted tasks, slow reporting of smoke in a crowd, class size, nurses' mistakes, teachers'
pauses, old and new wheat, objections to marine reserves. Each now happens in an invented
experiment, hospital, school or station.

Not checked: that sprinklers and drip lines give the yields shown, that sugar, fiber and
watt-hour figures match any product, and general statements such as "clay often cracks in the kiln".

## Not done

- No figure was looked at in the app; there is no Flutter here. Sizes are checked in the test.
- The author reread the questions in shuffled order; a second reader then answered them blind (below).

## Blind reading

A second reader answered all 95 questions from a sheet without keys and wrote down every doubt
before seeing them. Agreement: 95 of 95. The doubts led to four changes; no key changed:

- "Letters from the Balcony": the biographer was said to explain the composer's withdrawal, and a
  wrong option (failing hands) gave a rival cause, so it could be defended. The passage now states
  only the claim that he disliked audiences, and that option was replaced.
- "The Edge of the Reserve": the text said "fourteen years later" beside a table of 2005 and 2020.
  It now names the two years.
- "Ten Minutes on Foot": the text spoke of how far residents travel; the table shows only the share
  of homes within a ten-minute walk. The text now says that groceries are harder to reach on foot.
- "A Bridge on Their Backs": a wrong option used 1,000 pounds, a figure not in the table, and could
  be struck out at sight. It now misreads the 900 that is there.
