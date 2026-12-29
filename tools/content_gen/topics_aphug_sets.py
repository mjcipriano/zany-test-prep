"""AP Human Geography, topic by topic: hand-written questions, singly or in sets of three on a table,
a figure or a short text (see topics.py). Each has four wrong answers, for the exam has five choices.

Places, people and figures in the tables and texts are invented for the app, and a title line says so
where a reader might think otherwise. Real places and events are named only where a source was read:
docs/fact-checks/v321-aphug.md.
"""
from __future__ import annotations

from . import figures as F
from .topics import figure, table, text

SETS = {"aphug": []}
_ALL = SETS["aphug"]
APP, CMP, DATA, DEF = "applications", "comparisons", "data_analysis", "definitions"
WRITTEN = "Written for this app, 2026."


def one(id, tier, skill, sub, prompt, right, why, *wrong, source=None):
    assert len(wrong) == 4, id
    _ALL.append({"id": id, "difficulty": tier, "source": source, "questions": [(skill, sub, prompt, right, list(wrong), why)]})


def three(id, tier, source, *questions):
    assert len(questions) == 3 and all(len(q[5:]) == 4 for q in questions), id
    _ALL.append({"id": id, "difficulty": tier, "source": source, "seconds": 80,
                 "questions": [(skill, sub, prompt, right, list(wrong), why) for skill, sub, prompt, right, why, *wrong in questions]})


T, P, M, C, L = "hug_thinking", "hug_population", "hug_migration", "hug_culture", "hug_language_religion"
S, G, A, U, D, I = "hug_political", "hug_governance", "hug_agriculture", "hug_urban", "hug_development", "hug_industry"

# =================================================================== Unit 1: Thinking Geographically

three("three-projections", "medium",
      table("What three projections of the world map keep true, and what they distort", ["Projection", "Keeps", "Distorts"],
            [["Mercator", "Direction", "Area"], ["Gall–Peters", "Area", "Shape"], ["Robinson", "None fully", "All a little"]]),
      (T, DATA, "A reader wants to compare how much land each country has. Which projection should she choose, and why?",
       "Gall–Peters, because it shows countries at their true relative size", "Only an equal-area projection such as Gall–Peters keeps the sizes of countries in proportion. The price is that shapes look stretched.",
       ("Mercator, because a straight line on it keeps one compass direction", "That helps a navigator. It does nothing for a comparison of areas."),
       ("Robinson, because its distortions are too small to matter for sizes", "It distorts area as well, though less than Mercator does."),
       ("Mercator, because it draws the lands near the poles in more detail", "It makes those lands larger than they are, so the comparison would be wrong."),
       ("Gall–Peters, because it shows the coastline of each country in its true shape", "Shape is what it distorts.")),
      (T, APP, "On a Mercator map Greenland looks about as large as Africa. Africa is really about 14 times as large. What explains the difference?",
       "The projection stretches lands more and more toward the poles", "To keep directions true, the Mercator projection enlarges everything as it nears the poles. Greenland lies far north, and Africa lies across the equator.",
       ("The map was drawn before Greenland had been properly surveyed", "A new survey would not help. The stretching comes from the projection."),
       ("The projection shrinks every country that lies on the equator", "Sizes are true at the equator. It is the lands near the poles that are enlarged."),
       ("The map uses one scale bar for islands and another for continents", "The scale changes with distance from the equator, not with the kind of land."),
       ("The map counts Greenland's sea ice as a part of the island", "The outline is that of the land. It is drawn too large.")),
      (T, CMP, "Which statement is true of all three projections?",
       "Each changes shape, area, distance or direction in some way", "A round surface cannot be laid flat without stretching, so every flat map of the world distorts something. A mapmaker chooses what to keep.",
       ("Each could be made exact with the help of satellite images", "The trouble is not a lack of data. A globe cannot be flattened without distortion."),
       ("Each shows the distance between any two cities correctly", "None of them does. Distances are among the things that are distorted."),
       ("Each shows Greenland and Africa at their true relative size", "Mercator does not, and Robinson does so only roughly."),
       ("Each is a thematic map, since it was made for one purpose", "A projection is a way of flattening the globe. Any kind of map can be drawn on it.")))

three("harlow-bus", "easy",
      text("Where the bus should stop", "Last spring the town of Harlow had money for one new bus route. Dana Ortiz, who looks after the town's digital maps, began with three layers: the census count of households without a car, block by block; the streets wide enough for a bus; and the doors of every clinic, school and grocery store.\n\n"
           "Then she opened a satellite image. On the east side stood a housing estate that was newer than the census. She spent two mornings there, asking people at the gate where they were going.\n\n“The map said forty households,” she told the council. “The gate said two hundred.”", WRITTEN),
      (T, APP, "Which of Ortiz's sources is an example of remote sensing?",
       "The image that showed the new housing estate", "Remote sensing collects information about a place from a distance, by satellite or aircraft. The image of the east side was taken that way.",
       ("The count of households without a car", "That comes from a census, for which households are asked questions."), ("The answers of the people at the gate", "That is fieldwork: she went there and spoke with them."),
       ("The list of clinics, schools and stores", "The text does not say that it was made from the air. It is a layer of the town's own map."), ("The town's own layer of streets wide enough for a bus", "That is a layer of the town's own map.")),
      (T, APP, "What did the geographic information system let Ortiz do with her three layers?",
       "See how several kinds of data fit together in the same places", "A geographic information system stores, combines and displays data tied to places. Laying one layer over another shows where need, streets and services meet.",
       ("Learn why people on the east side travel as they do", "She learned that by asking them."), ("Take new pictures of the town whenever she wanted", "Satellites and aircraft take pictures. The system stores and compares data."),
       ("Correct the mistakes in the census without leaving her desk", "She found the gap only with a newer image and a visit."), ("Count the households that had moved in since the census", "The layers were older than the estate. The gate told her that.")),
      (T, APP, "What does Ortiz's last remark show about geographic data?",
       "Data gathered in the field can bring older figures up to date", "The census was correct when it was taken, but the estate is newer. Her visit filled the gap.",
       ("A census is of no use when a town plans a bus route", "She began with it, and it showed need in the older blocks."), ("Numbers are always more reliable than what people at a gate say", "Here the people at the gate were closer to the truth than the older count."),
       ("Satellite images cannot show where people have built", "The image is what drew her to the new estate."), ("Interviews should replace maps in the work of planners", "She used both, and each supplied what the other lacked.")))

three("three-scales", "hard",
      table("Unemployment in Norvell, an invented country (%)", ["Area", "Rate"], [["Whole country", 6], ["North", 4], ["South", 9], ["Adler (South)", 3], ["Bray (South)", 8], ["Cole (South)", 17]]),
      (T, DATA, "Adler, Bray and Cole are the three counties of the South. Which statement can be made only with data at the scale of the county?",
       "One part of the South has less unemployment than the North does", "Adler's rate of 3% is below the North's 4%. The figure for the South as a whole, 9%, hides that.",
       ("The South has more than twice the unemployment rate of the North", "The regional figures, 9% and 4%, show that."), ("The rate of the whole country lies between those of its two regions", "The national and regional figures show that."),
       ("The North has a lower unemployment rate than the country as a whole", "The regional and national figures show that."), ("Three of the country's six counties lie in the southern region", "The table does not say how many counties the North has.")),
      (T, APP, "The government sends aid for the jobless to every county of the South, because the region's rate is high. Which problem do the data suggest?",
       "Adler gets aid that it hardly needs, while Cole may get too little", "A decision made at the scale of the region treats three very different counties alike.",
       ("The North has more people without work, so the aid goes to the wrong region", "The table gives rates, not numbers of people, and the North's rate is lower."), ("Bray gets no aid at all, though its rate is close to the average", "It lies in the South, so it gets aid too."),
       ("The aid will raise the national rate above that of the South", "Nothing in the table suggests that."), ("Cole's rate must be an error, since no region has a rate so high", "A region's rate is an average. One county can be far above it.")),
      (T, APP, "Which conclusion goes beyond what the table can show?",
       "People in Cole are less willing to work than people in Adler", "A figure for an area says nothing about the motives of the people in it. The mine may have closed. To explain the rate, other evidence is needed.",
       ("Unemployment differs more within the South than between the two regions", "The counties run from 3% to 17%, the regions from 4% to 9%."), ("The average for the South hides a county with little unemployment", "Adler's rate is 3%."),
       ("The pattern looks different at the scale of the county and of the region", "That is what comparing the rows shows."), ("Cole's unemployment rate is almost three times that of the whole country", "17% is almost three times 6%.")))

three("two-views-valley", "medium",
      text("Two descriptions of the Oro Valley", "**1.** From a traveler's report: “The valley gets four inches of rain in a good year. Such a land makes its people what they are: slow, patient and poor. No other life was ever open to them.”\n\n"
           "**2.** From a guide to the region today: “The valley still gets four inches of rain. Its farms draw on a canal from the mountains, its greenhouses are cooled with sea water, and the university rents out land for solar panels. The older farms still pump from wells, which are sinking by three feet a year.”", "An invented place. " + WRITTEN),
      (T, APP, "Which idea does the first description express?",
       "Environmental determinism", "The traveler claims that the climate fixes the character and the future of the people. That is environmental determinism, a view that most geographers have given up.",
       ("Possibilism", "Possibilism holds that people choose among the options that an environment offers."), ("Cultural relativism", "That means judging a culture by its own standards. The traveler does the opposite."),
       ("Time-space compression", "That is about faster travel and communication."), ("Distance decay", "That is about contact becoming weaker with distance.")),
      (T, APP, "Which fact in the second description best supports the view called possibilism?",
       "Greenhouses in the dry valley are cooled with sea water", "Possibilism holds that nature sets limits and that people find different ways to live within them. The rain has not changed, but what people do has.",
       ("The valley still gets only four inches of rain in a year", "That is the limit set by nature. It does not show how people respond."), ("The wells on the older farms are sinking year by year", "That shows a cost of one choice, not the range of choices."),
       ("The valley lies within reach of mountains and of the sea", "That describes where it is, not what people make of it."), ("The older farms are found in the same valley as the new", "That says nothing about how people deal with the climate.")),
      (T, APP, "Which fact raises the clearest doubt about whether life in the valley is sustainable?",
       "Older farms take water from the ground faster than it is replaced", "Sinking wells mean that the farms use up a resource faster than nature renews it. What is used today will not be there later.",
       ("The university earns rent from land that is covered with solar panels", "Sunlight is a renewable resource, so its use can go on."), ("The canal brings water that has fallen as rain and snow elsewhere", "The text gives no sign that the canal takes more than the mountains supply."),
       ("The valley gets less rain than most of the world's farming regions", "Little rain is a condition. The question is whether use keeps within what is there."), ("The greenhouses need sea water, which has to be pumped from the coast", "Pumping has a cost, but the sea will not run out.")))

one("thematic-map", "easy", T, DEF, "Which of these is a thematic map?",
    "A map that shades each state by its share of farm workers", "A thematic map shows one subject, such as farm work, language or rainfall. A reference map shows where things are.",
    ("A page of a road atlas with highways, towns and rivers", "That is a reference map, made for finding places."), ("A map of a national park with its trails and campsites", "That is a reference map, made for finding the way."),
    ("A wall map of a continent with its borders and capitals", "That is a reference map, which shows where countries and cities lie."), ("A street map of a city with its squares, its parks and its museums", "That is a reference map, made for finding places in the city."))

one("clustered-shops", "easy", T, APP, "Of the 52 coffee shops in a city, 41 stand within six blocks of the university. Which term best describes the pattern?",
    "Clustered", "The shops are bunched in one part of the city. Geographers ask why: here, students are steady customers.",
    ("Dispersed", "Then the shops would be spread far apart across the city."), ("Linear", "Then the shops would follow a line, such as a road or a river."),
    ("Absolute", "That word describes an exact location or distance, not a pattern."), ("Evenly spaced", "Then each shop would be about as far from the next."))

one("satnav", "easy", T, APP, "A phone in a delivery van shows the van's position to within a few meters and the way to the next address. Which technology finds the position?",
    "A satellite navigation system", "A receiver works out its position from the signals of several satellites. The Global Positioning System is one such system.",
    ("Remote sensing by satellite", "That gathers information about the land from above. It does not tell a phone where it is."), ("A census of households", "That counts people. It does not follow a van."),
    ("A choropleth map", "That shades areas by the value of something."), ("A field survey by geographers", "People on foot do not guide the van from moment to moment."))

one("relative-distance", "medium", T, APP, "Which statement describes relative distance rather than absolute distance?",
    "The port is three hours away when the pass is closed by snow", "Relative distance is measured in time, cost or effort, so it changes with roads, weather and prices. Absolute distance is a fixed length.",
    ("The port is 84 kilometers from the capital by the shortest line", "A length in kilometers is an absolute distance."), ("The port lies at 41 degrees north and 72 degrees west", "That is an absolute location, not a distance."),
    ("The port is the only town on the northern side of the island", "That describes relative location, not distance."), ("The port stands four meters above the level of the sea", "That is an elevation."))

one("corn-country", "medium", T, APP, "Two atlases draw the western edge of the same corn-growing region 60 kilometers apart, though both used good data. Which explanation is best?",
    "Corn gives way to other crops gradually, so any line is a choice", "The edges of regions are usually zones of transition. Where 60% of fields are corn and where 40% are can be far apart, and each mapmaker must pick a cutoff.",
    ("One of the atlases must have measured the area with a wrong scale", "Both used good data. The difference lies in where they chose to draw the line."), ("A formal region has no boundary, so neither line should be drawn", "A formal region does have an edge. It is only hard to place exactly."),
    ("The region is a functional one, and its center must have moved", "Nothing here is organized around a center. The land shares a crop."), ("Farmers disagree about whether they feel that they belong to it", "That would matter for a perceptual region. This one is based on what is grown."))

one("night-lights", "hard", T, APP, "An aid agency has no reports from a region at war. Satellite pictures taken at night show half as many lights as a year ago. What can the agency reasonably conclude?",
    "Power has failed or people have left, so it should seek more evidence", "Lights show the use of electricity. Fewer lights can mean ruined power lines, people who fled or people who hide. Remote sensing raises the question, and other sources must settle it.",
    ("Half of the people have been killed, so it should send medicine", "Lights do not count people, and there are other reasons why they go out."), ("The pictures are useless, since they show no roads or buildings", "They show a real change over a large area that no one can visit."),
    ("Half of the people have moved to the nearest city, where they are safe", "The pictures do not show where anyone went."), ("The fighting is over, because people now sleep through the night", "Lights would not fall by half for that reason."))

one("undercount", "hard", T, APP, "In a crowded district several families often share one apartment, and a census counts only one of them. Which effect is most likely in the ten years that follow?",
    "The district gets fewer school places and clinics than its people need", "Governments use census data to share out money, services and seats. People who are not counted are planned for as if they were not there.",
    ("The district is given more seats on the council than its size deserves", "Seats follow the count, and the count is too low."), ("Businesses open more stores there than the district can support", "Firms read the same low count and expect too few customers."),
    ("The national population is reported as larger than it really is", "People were missed, so the total is too small."), ("Other districts lose money, because the count makes them look smaller", "Their own counts did not change. They look larger beside this one."))

one("village-letters", "medium", T, APP, "A geographer wants to know how farmers felt about a railroad that reached their valley in 1874. Which source is the best place to begin?",
    "Letters and diaries that the farmers wrote in those years", "Attitudes are qualitative information. Personal accounts from the time come closest to what the farmers thought.",
    ("The census of 1880, with the number of people on each farm", "It counts people. It does not record what they thought."), ("A map of the valley's railroad lines and stations today", "It shows where the lines are now, not what people felt then."),
    ("A satellite image that shows the old railroad bed", "It shows a trace on the land, not an opinion."), ("A table of the railroad's freight for its first ten years", "It shows how much the line was used, not how it was seen."))

one("island-tunnel", "hard", T, APP, "A tunnel cuts the trip from an island to the city from 90 minutes to 20. Which change on the island is most likely over the next ten years?",
    "More islanders work in the city, and house prices on the island rise", "The island is now closer in time, though not in kilometers. Daily trips become possible, and people from the city can live there as well.",
    ("The island's own stores gain customers, because shoppers stay at home", "Stores in the city are now easier to reach, so local stores face more competition."), ("Fewer people visit the island, because distance matters more than before", "The tunnel lowers the friction of distance."),
    ("The island's dialect spreads through the city and replaces the city's own", "Contact will grow in both directions, but influence tends to run from the larger place."), ("The island loses its ties with the city, since the ferry stops running", "The tunnel is a stronger tie than the ferry was."))

# =================================================================== Unit 2: Population and Migration

three("school-and-births", "medium",
      table("Four countries: girls who attend secondary school (%), births per woman, and infant deaths per 1,000 births", ["", "School", "Births", "Infants"], [["A", 28, 5.4, 61], ["B", 55, 3.6, 38], ["C", 81, 2.2, 14], ["D", 96, 1.5, 3]]),
      (P, DATA, "Which relationship does the table show?",
       "Where more girls attend secondary school, women have fewer children", "From A to D the share of girls in school rises from 28% to 96% while births per woman fall from 5.4 to 1.5.",
       ("Where more infants die, women have fewer children", "Country A has the most infant deaths and the most births."), ("Where more girls attend school, more infants die", "Infant deaths fall from 61 to 3 as schooling rises."),
       ("Where women have more children, more of their girls attend secondary school", "It is the other way around: A has the most births and the least schooling."), ("Births per woman are about the same at every level of schooling", "They run from 5.4 down to 1.5.")),
      (P, APP, "Which is the best reason why births per woman tend to fall once fewer infants die?",
       "Parents no longer need extra births to be sure that some children live", "Where many infants die, parents have more children than they hope to raise. When survival becomes likely, they can choose a smaller family.",
       ("Fewer women reach the age at which they can have children", "More girls survive, so more of them reach that age."), ("Governments stop counting births so carefully once most infants survive their first year", "Births are counted either way. The numbers in the table are lower because women have fewer children."),
       ("Healthy children leave home sooner, so houses stand empty", "That would not lead couples to have fewer children."), ("Families grow richer and can therefore afford more children", "Richer families can afford more, yet births fall as incomes rise.")),
      (P, APP, "Country A wants slower population growth. Which plan do the data of the other countries support most strongly?",
       "Build secondary schools for girls and clinics for mothers", "Countries B, C and D, with more schooling and healthier infants, have far fewer births per woman. Educated women tend to marry later and to have paid work and more say in family size.",
       ("Pay each family a sum of money for every new child", "That is a pronatalist policy. It aims at more births."), ("Send more young men abroad to work for several years", "It would lower growth for a time, but nothing in the table supports it."),
       ("Raise the age at which people may stop working", "That eases the cost of old age. It does not lower births."), ("Move families from the cities back to the countryside", "Rural families tend to be larger, not smaller.")))

three("older-country", "hard",
      table("Population of one country by age (%); 2050 is a projection", ["Age", "1990", "2020", "2050"], [["Under 15", 22, 14, 11], ["15 to 64", 68, 62, 52], ["65 and over", 10, 24, 37]]),
      (P, DATA, "Which two changes most likely produced the pattern from 1990 to 2020?",
       "Women had fewer children, and people lived longer", "Fewer births make the youngest group smaller, and longer lives make the oldest group larger. Both raise the share of old people.",
       ("Women had more children, and fewer people reached old age", "Then the young group would have grown and the old group shrunk."), ("Young workers moved in, and the birth rate rose", "Then the groups under 65 would have grown."),
       ("Many retired people moved away, and more children were born", "Then the share of people over 65 would have fallen."), ("The death rate of infants rose, and old people died younger", "Then the share of people over 65 would not have more than doubled.")),
      (P, DATA, "About how many people of 65 and over will there be for every 100 people aged 15 to 64 in 2050?",
       "71", "37 ÷ 52 × 100 is about 71. In 1990 the figure was 10 ÷ 68 × 100, or about 15. Each worker will have to support far more old people.",
       ("37", "That is the share of the whole population, not a comparison with people of working age."), ("92", "That adds the people under 15 as well: 48 ÷ 52 × 100."),
       ("39", "That is the figure for 2020: 24 ÷ 62 × 100."), ("141", "That is the ratio upside down: 52 ÷ 37 × 100.")),
      (P, APP, "Which policy could ease the shortage of workers in this country the soonest?",
       "Admit people of working age from other countries", "Migrants of working age join the labor force at once. A child born today will not work for some twenty years.",
       ("Pay parents a yearly sum for each child under ten", "It may raise the birth rate, but those children will not work for some twenty years."), ("Lower the age at which people can draw a pension", "That would take workers out of the labor force."),
       ("Limit the number of children in each family to one", "That would make the shortage worse."), ("Build more homes for people who can no longer live alone", "That may be needed, but it takes workers. It does not add any.")))

three("two-journeys", "medium",
      text("Two journeys", "**Amal.** When the shelling reached Rasheen, Amal's family drove through the night to the border and walked across. They have applied for protection in the country where they are now. A judge will hear their case in the spring. Until then they may not work.\n\n"
           "**Joaquín.** He left his village at sixteen for a job in a bakery in the market town. Four years later he moved to the state capital, and at twenty-six to the national capital, where he drives a bus. Each month he sends money home. His parents have put a new roof on the house, and they now pay a neighbor to help with the harvest.", "Invented people. " + WRITTEN),
      (M, APP, "Which term describes Amal's family while they wait for the judge?",
       "Asylum seekers", "They have asked for protection in another country, and no decision has been made yet. If the judge agrees, they will be recognized as refugees.",
       ("Internally displaced persons", "They crossed a border. An internally displaced person stays inside his or her own country."), ("Guest workers", "They were not let in to work, and they may not do so."),
       ("Transnational migrants", "That means people who keep up a life in two countries. This family fled one of them."), ("Return migrants", "They have left their home. They have not gone back to it.")),
      (M, APP, "Which kind of migration does Joaquín's story show?",
       "Step migration from the countryside to larger and larger cities", "He moved from a village to a town, then to a state capital and then to the national capital. Each move was a stage.",
       ("Chain migration in which relatives follow one another", "The text names no relative who went before him or came after him."), ("Transhumance between two homes in different seasons", "He did not move back and forth with herds or seasons."),
       ("Forced migration caused by the loss of his family's farm in the village", "He left for a job, and the family still has its farm."), ("International migration through a series of countries", "All of his moves were inside one country.")),
      (M, APP, "Which pair of effects on the village does the second story show?",
       "Money comes in, but there are fewer family hands for the farm", "The money that he sends home paid for the roof. With their son gone, the parents have to hire help for the harvest.",
       ("Money comes in, and more people arrive to work on the farms", "One neighbor is hired. The story does not say that anyone moved to the village."), ("Money goes out, because the parents must support their son", "He supports them. The money comes from him."),
       ("The farm is given up, and the house is left to fall down", "The house has a new roof and the harvest is still brought in."), ("New skills come back, since he returns to teach his neighbors", "He has not returned.")))

one("scattered-clinics", "medium", P, APP, "Most people of a mountain country live in some 4,000 small villages, many of them a day's walk apart. What will the health ministry most likely find when it plans its clinics?",
    "Each clinic serves few people, so care for each patient costs more", "Services are cheap to provide where people live close together. Where a population is scattered, the same nurse and building serve far fewer people.",
    ("One large hospital in the capital can serve everyone equally well", "People who live days away could not reach it in time."), ("The villages need no clinics, because disease cannot spread there", "Low density slows some diseases. It does not stop illness, births or injuries."),
    ("The clinics will be too crowded, since the country is so densely settled", "A scattered population means few patients near each clinic."), ("The number of clinics matters less than the total population", "Distance decides whether people can use a clinic at all."))

one("human-factor", "easy", P, APP, "Which is a human factor, rather than a physical one, in where people live?",
    "A government opens a port and moves its offices to a small coastal town", "Human factors come from politics, economics, culture and history. Climate, landforms and water are physical factors.",
    ("A desert basin gets almost no rain and has no rivers", "Climate and water are physical factors."), ("A river leaves rich soil on its banks in every flood", "Soil and rivers are physical factors."),
    ("High mountains make farming impossible above a certain height", "Landforms are a physical factor."), ("A deep bay gives ships shelter from the winter storms", "The shape of the coast is a physical factor."))

one("aquifer-town", "hard", P, APP, "A desert town of 40,000 draws all of its water from one aquifer, which refills enough to supply about 40,000 people. The town plans houses for 30,000 more. Which statement applies the idea of carrying capacity correctly?",
    "The town can grow without harm only if it uses less water or finds more", "Carrying capacity depends on how a resource is used as well as on how much there is. With more people at the same rate of use, the aquifer would run down.",
    ("The town can grow as planned, because 70,000 people is a small city", "Size alone decides nothing. The question is how many people the water can support."), ("The town cannot grow at all, because carrying capacity never changes", "New sources, recycling or lower use can raise it."),
    ("The town can grow as planned, because the aquifer fills up again in every year", "It refills enough for 40,000 at the present rate of use, not for 70,000."), ("The town must shrink, because it has reached its carrying capacity", "At 40,000 its use matches what the aquifer gains, so it can stay as it is."))

one("boserup", "hard", P, APP, "The population of a hill district doubled in two generations. Over the same years its farmers built terraces, spread manure and began to harvest twice a year. Whose view does this support best?",
    "Boserup's view that growing numbers push people to farm more intensively", "Ester Boserup argued that population pressure drives people to find ways to grow more food on the same land.",
    ("Malthus's view that numbers grow until hunger and disease cut them back", "Here the food supply grew along with the people."), ("The neo-Malthusian view that growth must use up resources such as soil", "The story shows no such loss. It might come later, but this is not evidence for it."),
    ("The view that a district's people cannot grow more than its climate allows", "The climate stayed the same, and people changed how they farmed."), ("Ravenstein's view that most people who move go only a short distance", "That is about migration, and nobody here moved."))

one("neo-malthusian", "medium", P, APP, "Which statement comes closest to a neo-Malthusian view?",
    "A growing world population will outrun its fresh water, soil and fuel", "Malthus feared for the food supply. Neo-Malthusians extend the argument to other resources and to the environment as a whole.",
    ("A growing population is good, because more people have more ideas", "That is close to the view of Malthus's critics."), ("Famines are caused by bad government and never by a lack of food", "That is a common reply to Malthus."),
    ("Every country will pass through the same stages of birth and death rates", "That is an assumption of the demographic transition model."), ("New seeds and machines have ended the danger that Malthus described", "That is another reply to Malthus."))

one("one-child-result", "hard", P, APP, "For a generation a country allowed most couples only one child. By custom, sons there support their parents in old age, and many couples made sure that their one child was a boy. Which pair of effects is most likely a generation later?",
    "More men than women of marrying age, and few workers for each old person", "The limit makes each new generation smaller than the one before, so the population ages. The preference for sons leaves too few women.",
    ("More women than men of marrying age, and many workers for each old person", "Both halves are the wrong way around."), ("As many women as men, and a larger share of children in the population", "The limit cuts the share of children, and the preference for sons upsets the balance."),
    ("More men than women among the old, and a rising number of births", "The imbalance is among the young, and fewer mothers mean fewer births."), ("Fewer people of working age, and no change in the ratio of men to women", "The first half is right, but the preference for sons changes the ratio."))

one("skilled-visas", "medium", P, APP, "A country with an aging population starts to give visas to nurses, builders and engineers under the age of 35. What is the most direct effect on its population?",
    "The share of people of working age becomes larger", "An immigration policy is also a population policy. Young adults join the working-age groups at once, and some will later have children there.",
    ("The share of people over 65 grows more quickly than before", "New young adults make that share smaller."), ("The death rate rises, because more people live in the country", "Young adults have low death rates, so the rate would tend to fall."),
    ("The birth rate drops, because the newcomers are adults", "People under 35 are likely to have children, so it would sooner rise."), ("The country moves back to stage 2 of the demographic transition", "That stage has high birth rates and falling death rates. Some visas do not bring it back."))

one("mine-men", "medium", P, APP, "A mining region has 148 men for every 100 women, while the country as a whole has 98. What best explains the difference?",
    "Men came from other regions for jobs in the mines", "Sex ratios vary with scale. Work that draws mostly men, such as mining or building, changes the balance of a region while the country's stays even.",
    ("Many more boys than girls are born in the region", "Slightly more boys than girls are born everywhere. That does not give a ratio of 148."), ("Women in the region live much longer than men", "Then there would be more women than men."),
    ("The country's census left out most of its men", "Then the country's figure, not the region's, would look odd."), ("Women left the cities and moved to the mining region", "Then the region would have more women."))

one("aging-market", "easy", P, APP, "The share of people over 70 in a region will double in the next fifteen years. Which local business is most likely to gain customers because of this change?",
    "A service that sends nurses to people's homes", "Age structure helps to predict markets. More very old people means more demand for care, medicine and homes without stairs.",
    ("A store that sells cribs and strollers", "It depends on the number of births."), ("A summer camp for school children", "It depends on the number of children."),
    ("A driving school for new drivers", "Most new drivers are young."), ("A company that rents rooms to students", "It depends on the number of young adults."))

one("stopped-halfway", "medium", M, APP, "A family sets out for the capital, 600 kilometers away. In a town on the way they find steady work and good schools, and they stay. Which concept does the town illustrate?",
    "An intervening opportunity", "Something attractive between the start and the goal ended the journey early. An intervening obstacle, by contrast, blocks the way.",
    ("An intervening obstacle", "An obstacle is a barrier, such as a closed border. The town drew them in."), ("A push factor", "A push factor drives people out of the place that they leave."),
    ("A counterstream", "That is movement back toward the place that migrants come from."), ("A choke point", "That is a narrow passage that can be closed to ships or armies."))

one("salt-fields-push", "easy", M, APP, "Which is an environmental push factor?",
    "Sea water creeps into the rice fields of a delta and ruins the harvest", "A push factor drives people away from home. Here the cause is a change in the environment.",
    ("A mild climate draws retired people to a town by the sea", "That is environmental, but it attracts people: a pull factor."), ("A new government jails people who speak against it", "That is a political push factor."),
    ("A factory in the city pays three times what a farm worker earns", "That is an economic pull factor."), ("A family joins an aunt and three cousins who settled abroad ten years earlier", "That is a social pull factor."))

one("two-lives", "easy", M, APP, "Teresa lives and works in one country. In the country where she was born she votes, owns a shop with her brother and spends two months of every year. Which term fits her best?",
    "A transnational migrant", "Transnational migrants keep up homes, work or politics in two countries at once. Cheap travel and communication make this easier.",
    ("An internally displaced person", "She crossed a border, and nothing says that she was forced out."), ("An asylum seeker", "She has not asked for protection. She goes home freely."),
    ("A nomadic herder", "She does not move with animals from pasture to pasture."), ("A step migrant", "Nothing says that she moved through a series of larger places."))

one("empty-valley", "medium", M, APP, "Half of the young adults of a farming valley work abroad. Which description of the valley a few years later is most likely?",
    "Grandparents raise children, some fields lie idle, and new houses go up", "Those who stay are the old and the young, so there are fewer hands for the fields. Money sent home often goes into building.",
    ("Wages fall, because there are more workers than there are jobs", "Workers have left, so farm wages would sooner rise."), ("The birth rate jumps, because young couples have more land", "Many young couples are apart or abroad, so births fall."),
    ("The population becomes younger, because the old move away with the young", "It is mostly the young who leave, so the valley ages."), ("Income falls to nothing, since no one is left who earns wages", "Money sent home is often a large part of a valley's income."))

# =================================================================== Unit 3: Cultural Patterns

three("six-religions", "medium",
      table("Where six religions began (U: universalizing; E: ethnic)", ["Religion", "Hearth", "Type"], [["Buddhism", "South Asia", "U"], ["Christianity", "Southwest Asia", "U"], ["Hinduism", "South Asia", "E"], ["Islam", "Southwest Asia", "U"], ["Judaism", "Southwest Asia", "E"], ["Sikhism", "South Asia", "U"]]),
      (L, DATA, "Which pattern does the table show?",
       "All six religions began in one of two parts of Asia", "Buddhism, Hinduism and Sikhism began in South Asia, and Judaism, Christianity and Islam in Southwest Asia. These are two of the world's great cultural hearths.",
       ("The universalizing religions began in one region and the ethnic ones in the other", "Each region was the hearth of two universalizing religions and one ethnic religion."), ("Each religion is still found mostly in the region where it began", "The table gives origins, not where followers live today."),
       ("The oldest of the six religions began in Southwest Asia", "The table gives no dates."), ("Ethnic religions have more followers than universalizing ones", "The table gives no numbers of followers.")),
      (L, APP, "Judaism is an ethnic religion, yet Jewish communities have lived on several continents for centuries. Which process best explains this?",
       "Relocation diffusion, as families moved or were driven out and kept their faith", "Ethnic religions seldom seek converts, so they spread mainly when their followers move. The scattering of a people in this way is called a diaspora.",
       ("Contagious diffusion, as neighbors took up the faith from one another", "Few outsiders joined. The faith traveled with families."), ("Hierarchical diffusion, as kings made it the faith of their empires", "That happened with some universalizing religions, not as the main path of this one."),
       ("Stimulus diffusion, as other peoples changed the faith to suit their own older customs", "The communities kept their own faith and law."), ("Expansion diffusion, as missionaries preached it on every continent", "Judaism does not generally send out missionaries.")),
      (L, APP, "Most Buddhists today live in East and Southeast Asia, not in the region where the religion began. What best explains this?",
       "Traders and monks carried it abroad, and it later declined at home", "Buddhism spread along trade routes to China, Japan and Southeast Asia. In the Indian subcontinent it lost ground in later centuries.",
       ("It began in China, and the table names the wrong hearth", "It began on the plain of the Ganges, in South Asia."), ("Its followers were not allowed to convert people of other nations", "It is a universalizing religion, open to all."),
       ("It spread only through the movement of South Asian families", "Most of its followers are descended from people who adopted it."), ("It is tied to one people, who moved from South Asia to the east", "That would describe an ethnic religion.")))

three("counting-words", "hard",
      table("The words for “two” and “three” in six languages", ["Language", "Two", "Three"], [["English", "two", "three"], ["Latin", "duo", "tres"], ["Lithuanian", "du", "trys"], ["Sanskrit", "dva", "trayas"], ["Finnish", "kaksi", "kolme"], ["Hungarian", "kettő", "három"]]),
      (L, DATA, "What do the first four rows suggest?",
       "The four languages descend from one ancestral language", "Basic words such as low numbers are seldom borrowed. When they match across many languages, the likeliest cause is a common ancestor. These four belong to the Indo-European family.",
       ("The four languages are dialects of one modern language", "Speakers of dialects understand one another. Speakers of English and Lithuanian do not."), ("The four peoples used one lingua franca for their trade", "A lingua franca is learned beside people's own languages. It does not replace their words for “two.”"),
       ("English speakers taught the others to count to ten", "Latin and Sanskrit are far older than English."), ("Languages in cold countries come to sound alike", "Sanskrit was spoken in South Asia, and Finnish, from a cold country, does not match.")),
      (L, APP, "Finland and Hungary are surrounded by countries whose languages belong to the Indo-European family. What do the last two rows show?",
       "Living side by side does not put two languages in one family", "Finnish and Hungarian belong to a different family, Uralic. A family is a matter of descent. Neighbors may borrow words from each other, but their languages keep separate origins.",
       ("Finnish and Hungarian are the ancestors of the other four", "Their number words share nothing with those of the other four."), ("Finnish and Hungarian are pidgins with no native speakers", "Both are full languages, learned at home by millions."),
       ("Finnish and Hungarian must be the newest of the six", "The table says nothing about age."), ("Finnish and Hungarian speakers have had no contact with others", "They have had close contact with their neighbors for centuries.")),
      (L, APP, "Languages of the Indo-European family were spoken from Ireland to India long before modern empires. Which process best explains this?",
       "Speakers spread out from a hearth, and their speech changed in each new land", "Most scholars place the hearth on the grasslands north of the Black and Caspian seas. As groups moved apart, one language became many.",
       ("One government ruled the whole area and made its language the law", "No state ever ruled from Ireland to India."), ("Peoples with no contact happened to choose similar words", "Chance cannot explain matches in so many basic words."),
       ("Merchants carried a trade language, which everyone from Ireland to India then adopted", "That would give a lingua franca, not a family with hundreds of languages."), ("Printed books spread a standard language from city to city", "The spread took place thousands of years before printing.")))

three("quay-street", "medium",
      text("Quay Street", "Rope makers built Quay Street in the 1820s, and its houses are still long and narrow, because rope has to be laid out straight. In the 1920s families from the Greek islands moved in. They painted the doors blue and opened bakeries. Since the 1980s most new shopkeepers have come from Vietnam, and in the smell of the street bread now competes with broth.\n\n"
           "Last year the city put up signs in three languages, hung lanterns made by local children and marked the old ropewalk in brass on the sidewalk. “It was always a street,” says Eleni Vu, who grew up there. “Now it knows its own name.”", "An invented street. " + WRITTEN),
      (C, APP, "The long houses, the blue doors and the Vietnamese shops on one street together show which concept?",
       "Sequent occupance", "One group after another has left its mark, and the marks of the earlier ones can still be seen. Read together, they tell the history of the street.",
       ("Environmental determinism", "No one claims that the climate or the land decided how people lived there."), ("Stimulus diffusion", "That is the spread of an idea whose form is changed. Here people moved in."),
       ("Placelessness", "The street looks like no other. Placelessness is the opposite."), ("Ethnocentrism", "Nobody in the text judges one culture by the standards of another.")),
      (C, APP, "What was the city doing when it put up the signs, the lanterns and the brass marks?",
       "Placemaking, by giving people a stronger sense of the street", "Placemaking shapes a public space so that people feel tied to it. These changes draw on the history and the languages of the people who live there.",
       ("Assimilation, by making the residents give up their customs", "The signs are in three languages. They keep the customs in view."), ("Gentrification, by bringing richer residents to live in the street", "The text says nothing about rents or new residents."),
       ("Relocation diffusion, by moving residents to other parts of the city", "No one was moved."), ("Zoning, by deciding which businesses may open in the street", "The city decorated the street. It set no rules for its shops.")),
      (C, APP, "Which change would do the most to weaken the sense of place that the text describes?",
       "A chain buys the shops and gives them all its standard front", "Sense of place rests on what makes a place unlike others. The same front in a thousand towns would erase it.",
       ("A family from Ethiopia opens a coffee house in an old rope store", "That would add one more layer to the street."), ("The city translates its signs into a fourth language", "That would recognize another group of residents."),
       ("A museum shows how rope was made in the houses", "That would remind people of the street's history."), ("Residents repaint the doors in the same blue as before", "That would keep one of the marks that people know.")))

three("island-teral", "hard",
      table("Who speaks Teral, the old language of an invented island (%)", ["Age", "Speaks it", "Uses it daily"], [["Over 60", 84, 71], ["30 to 59", 51, 22], ["Under 30", 12, 5]]),
      (L, DATA, "What does the table suggest about the future of Teral?",
       "It is likely to disappear unless young people begin to learn it", "A language lives on through children. Only 12% of people under 30 speak Teral, against 84% of those over 60.",
       ("It is safe, because most of the islanders over 60 speak it", "Those speakers will not be there in fifty years, and few young people replace them."), ("It is spreading, because more people speak it than use it daily", "The gap shows that even speakers mostly use another language."),
       ("It will become a pidgin, because fewer people speak it each year", "A pidgin is a simple mix made for contact between groups, not a language in decline."), ("It is a new language, because each age group speaks it less", "The old speak it most, so it is older than its youngest speakers.")),
      (L, APP, "School, television and most jobs on the island use the national language. Which process best explains the pattern in the table?",
       "Cultural convergence, as islanders take up the language of the larger society", "Media, schooling and work tie the island to the rest of the country. As contact grows, habits become more alike, and small languages lose ground.",
       ("Cultural divergence, as the island cuts its ties with the mainland", "Its ties have grown stronger. The language is giving way for that reason."), ("Relocation diffusion, as Teral speakers settle in other countries", "The table is about people on the island, not emigrants."),
       ("Syncretism, as the two languages blend into a third", "Nothing says that a mixed language has formed."), ("Secularism, as religion loses its place in public life", "The question is about language, not religion.")),
      (L, APP, "Which action would use new technology to push against this trend?",
       "Teenagers post songs in Teral and design a keyboard for it", "The internet speeds up the spread of large languages, but small groups can also use it to keep their own culture apart. That is cultural divergence.",
       ("The island's school buys tablets with lessons in the national language", "That would speed up the shift away from Teral."), ("A streaming service adds more shows from the capital", "That brings in still more of the larger culture."),
       ("Shopkeepers translate their web pages from Teral into English", "That makes Teral less useful, not more."), ("A scholar records old speakers for an archive in another country", "It keeps a record of the language, but no one there would learn or use it.")))

three("cane-island", "easy",
      text("The music of Sainte-Ondine", "Sainte-Ondine was a sugar colony for two hundred years. French officials ran it, and Africans from a dozen peoples were brought there in chains to cut the cane. On Sundays they were allowed to gather. African drums met French dance tunes, and a new music came out of it, with words in a language that was neither French nor any one African tongue.\n\n"
           "The children of the island grew up with that language, and it is what people speak there today. The saints in the island's churches have African names as well as French ones.", "An invented island, with a history like that of several in the Caribbean. " + WRITTEN),
      (C, APP, "Which historical process brought these cultures together on the island?",
       "Colonial rule and the trade in enslaved people", "The text names French officials, a sugar colony and Africans brought in chains. Colonialism and trade moved peoples and cultures around the world, often by force.",
       ("Voluntary migration by families in search of land", "The Africans were brought in chains."), ("The spread of ideas through radio and television", "All of this happened long before them."),
       ("Missionary work by the followers of an ethnic religion", "Ethnic religions seldom seek converts, and no mission is named."), ("The seasonal movement of herders and their animals", "The island grew sugar cane, and the people did not come and go.")),
      (L, APP, "What kind of language do the people of the island speak today?",
       "A creole", "It grew out of a mixture of languages and became the mother tongue of the children. That is what makes it a creole.",
       ("A pidgin", "A pidgin has no native speakers. This one is learned at home."), ("A dialect of French", "The text says that it is neither French nor any one African tongue."),
       ("A lingua franca", "That is a second language used between groups. This is people's first language."), ("An extinct language", "People speak it today.")),
      (C, APP, "The saints with African and French names are an example of which effect of diffusion?",
       "Syncretism", "Two traditions blended into something new. The same is true of the music.",
       ("Assimilation", "Then the African tradition would have disappeared into the French one."), ("Placelessness", "That is the loss of what makes a place distinct. The island became more distinct."),
       ("Ethnic cleansing", "That is the removal of a group by force."), ("Cultural relativism", "That is an attitude, judging a culture by its own standards.")))

one("women-park", "medium", C, APP, "After a survey showed that women avoided a city park in the evening, the city added lights, cut back hedges and moved the path to the street side. What does this show?",
    "Ideas about gender affect how public space is used and designed", "The same park was a different place for women and for men. Geographers study how roles and attitudes shape who uses which spaces, and when.",
    ("A park is a functional region, organized around its center", "The story is about who feels safe there, not about links to a center."), ("The culture of a city is fixed by its physical environment", "Here people changed the environment to suit their needs."),
    ("New customs spread from large cities to smaller ones", "No custom spreads from one place to another in this case."), ("Women and men in the city belong to different ethnic groups", "Gender is not ethnicity."))

one("burial-hills", "easy", C, APP, "In one farming district, families leave every hilltop unplowed because their ancestors are buried there. What does this show?",
    "Beliefs can shape the way a people uses its land", "Good land is left alone for a religious reason. Land use, like food or building style, is a trait by which geographers recognize a culture.",
    ("The soil on hilltops is always too poor for crops", "The reason given is respect for the dead, not poor soil."), ("The district has more land than its farmers need", "Nothing in the story says so."),
    ("Farming methods spread from one hilltop to the next", "Nothing spreads here."), ("The families have given up their own customs for new ones", "They keep a custom, even at a cost."))

one("mine-hearing", "hard", C, APP, "Before a hearing about a new mine, an indigenous community draws a map of its burial places, berry grounds, trails and place names. The company's map showed the same land as empty. What is the community's map meant to show?",
    "The land is used and valued in ways that property records leave out", "Every map selects. A map of owners and buildings can make land look empty although a people has lived with it for centuries. Its own map puts that use on record.",
    ("The company measured the area of the land incorrectly", "The dispute is about what the land means, not about how large it is."), ("The mine would bring more jobs than farming does", "The map shows places that matter to the community, not jobs."),
    ("The community has bought the land from its earlier owners", "Burial places, trails and names are signs of long use, not a deed of sale."), ("The land is a formal region because it has only one use", "The map shows many uses side by side."))

one("one-school-language", "medium", L, APP, "A government makes the language of the largest group the only language of schools and courts. In the south, where another language is spoken, shopkeepers close their doors in protest. What does the case show?",
    "One policy can bind some citizens together and drive others away", "A shared language can be a centripetal force. Forced on a group with a language of its own, it becomes a centrifugal one.",
    ("A shared language always makes a country more united", "In the south the policy caused protest."), ("Language has no part in politics as long as trade goes on", "The protest is political, and trade has stopped because of it."),
    ("The south has become a separate state with its own courts", "People protest. The state has not split."), ("The two groups now speak dialects of the same language", "The text calls the southern one another language."))

one("spanish-names", "hard", L, APP, "San Antonio, Los Angeles, Santa Fe and San Diego are cities in the southwestern United States. What do their names record?",
    "Spanish-speaking Catholics settled there before U.S. rule", "Santa Fe means “holy faith,” and San means “saint.” Place names, or toponyms, often outlast the governments of the people who chose them.",
    ("Spanish became the lingua franca of U.S. trade in the 1900s", "The names are centuries older than that."), ("English-speaking settlers translated older English names", "The names are Spanish and were given by Spanish speakers."),
    ("The cities were founded by recent migrants from Mexico", "The names were in use long before today's migration."), ("The names mark an official border between two languages", "The cities lie far apart and inside the country. No language border runs through them."))

one("many-in-one", "medium", C, APP, "A city pays for the festivals of all its large ethnic groups, provides interpreters in its hospitals and lets schools teach in several languages. Which idea guides its policy?",
    "Multiculturalism", "Multiculturalism holds that several cultures can live side by side in one society and keep their own traditions.",
    ("Assimilation", "Then the city would expect newcomers to give up their languages and customs."), ("Ethnocentrism", "Then the city would treat one culture as the measure of the others."),
    ("Irredentism", "That is a state's claim to land where its kin live in another state."), ("Sequent occupance", "That is the layering of traces left by one group after another."))

one("xian-mosque", "hard", C, APP, "The Great Mosque of Xi'an, in China, has courtyards and curved roofs like those of Chinese temples, and a tower shaped like a pagoda. Inside, worshippers face Mecca. What does the building show about diffusion?",
    "A faith that spreads can take on the forms of the place that adopts it", "Islam reached China along trade routes. The belief stayed the same, but the building follows local style. The cultural landscape shows both.",
    ("A faith stays the same only where its buildings look the same", "The worship is that of other mosques, though the building is not."), ("Chinese builders invented the religion that is practiced in it", "Islam began in Southwest Asia. The building style is Chinese."),
    ("Buildings show climate and materials but say nothing about belief", "This one shows both its place and its faith."), ("The people of Xi'an gave up their own culture and arts when Islam arrived there", "The Chinese style of the mosque shows the opposite."))

one("empire-tongues", "easy", L, APP, "Most people in Brazil speak Portuguese, most people in Mexico speak Spanish, and French is an official language of Senegal. What best explains this pattern?",
    "European colonial rule", "Each language is that of the country that once ruled there. Colonialism spread languages, religions and laws across oceans.",
    ("Trade between the three countries", "Trade among them does not explain why each has a different European language."), ("The spread of the internet", "The languages arrived centuries earlier."),
    ("Migration from Africa to Europe", "The languages came from Europe, not the other way around."), ("A common ancestral people", "The peoples of the three countries have different origins."))

one("dance-clip", "medium", C, APP, "A dance invented in a schoolyard in Lagos is filmed on a phone. Three days later teenagers in Oslo and Lima are doing it. What does the case illustrate?",
    "Time-space convergence, which speeds up the spread of culture", "The internet has cut the time that an idea needs to cross the world almost to nothing. Distance matters far less than it did when customs traveled with people.",
    ("Distance decay, which keeps customs close to where they began", "The dance reached far cities as fast as near ones."), ("Relocation diffusion, in which migrants bring customs with them", "The clip traveled. The dancers stayed at home."),
    ("Hierarchical diffusion, in which a trait moves down from the powerful", "It started with schoolchildren, not with leaders or large firms."), ("Assimilation, in which one group gives up its own culture", "Learning a dance does not mean giving up a culture."))

# =================================================================== Unit 4: Political Patterns

three("three-lines", "medium",
      text("Three borders", "**A.** In 1878 surveyors marked a border along a line of longitude across a plain where only a few hundred herders lived.\n\n**B.** After a war, officials held a vote in every village of the disputed valley. The new border runs between the villages that speak Orish and those that speak Talvish.\n\n"
           "**C.** A stone wall with towers crosses a potato field. No one guards it. Both sides of it have belonged to the same state for ninety years.", "Invented places. " + WRITTEN),
      (S, APP, "Which kind of boundary is Border B?",
       "Consequent", "A consequent boundary is drawn to match a cultural divide that already exists, such as language or religion. The vote was held to find that divide.",
       ("Antecedent", "An antecedent boundary comes before settlement. The valley was full of villages."), ("Superimposed", "A superimposed boundary ignores the people who live there. This one follows their answers."),
       ("Relic", "A relic boundary is no longer in use. This one is new."), ("Geometric", "A geometric boundary is a straight line or an arc. This one winds between villages.")),
      (S, CMP, "Which statement about Border A is correct?",
       "It is geometric in shape and antecedent in history", "It follows a line of longitude, so its shape is geometric. It was drawn before many people had settled there, so it is antecedent. The two words answer different questions.",
       ("It is geometric in shape, so it cannot be antecedent as well", "Shape and history are separate matters. One border can carry both labels."), ("It is consequent, because it separates two peoples", "It takes no account of peoples. It follows a meridian."),
       ("It is relic, because it was marked more than a century ago", "Age does not make a border relic. It would have to be out of use."), ("It is physical, because it crosses a plain", "It follows a line on the globe, not a river or a mountain range.")),
      (S, APP, "Why would a geographer still study Border C?",
       "It left traces in the landscape, and perhaps in how people live", "A relic boundary no longer divides states, but its walls, roads and habits can last. Areas once divided often still differ in wealth, buildings or votes.",
       ("It still marks the limit of the sovereignty of two states", "Both sides have belonged to one state for ninety years."), ("It shows where the next war between the states will be fought", "There is only one state here now."),
       ("It proves that the two sides always spoke different languages", "The text says nothing about language."), ("It is the only kind of border that can still be seen on the ground today", "Many borders in use have fences, posts or walls.")))

three("sund", "hard",
      text("The island of Sund", "Sund has its own flag, parliament and language, and its schools teach in Sundish. The kingdom to which it belongs controls its army and its foreign policy and pays a third of its budget.\n\n"
           "At the last election the Free Sund party won 41% of the vote. “A people has the right to govern itself,” its leader said on the party's video channel, which has more viewers than the island has voters. The kingdom answered with an offer: Sund may keep the income from its fish farms.", "An invented island. " + WRITTEN),
      (S, APP, "Which term describes Sund as it is governed today?",
       "An autonomous region of a state", "It runs its own schools and has its own parliament, but defense and foreign policy belong to the kingdom. It has self-rule without sovereignty.",
       ("An independent nation-state", "It does not control its own defense or foreign policy."), ("A multistate nation", "That is a people spread over several states. The Sundish live in one."),
       ("A supranational organization", "That is an association of states."), ("A failed state", "A failed state can no longer govern. Sund and the kingdom both do.")),
      (S, APP, "To which principle does the party leader appeal?",
       "Self-determination", "Self-determination is the idea that a people has the right to choose its own government. It has been used to justify independence movements since the First World War.",
       ("Irredentism", "That is a state's claim to land in another state where its kin live."), ("Territoriality", "That is the tie between a people and its land. It is not a claim to a right."),
       ("Neocolonialism", "That is influence by economic pressure after formal rule has ended."), ("Gerrymandering", "That is drawing districts to favor one party.")),
      (G, APP, "Which statement best describes the effect of the video channel and of the kingdom's offer?",
       "The channel helps the movement grow, and the offer tries to weaken it", "Cheap communication lets a small party reach people without the state's own media. By sharing more power and money, a state hopes to take away the reasons for leaving.",
       ("Both strengthen the unity of the kingdom, since both reach voters", "The channel calls for independence, which is a centrifugal force."), ("The channel weakens the movement, and the offer grants independence", "The channel spreads its message, and the offer leaves Sund in the kingdom."),
       ("Both are steps by which the kingdom takes back control of the island", "The offer gives the island more income of its own, not less."), ("The channel is a form of gerrymandering, and the offer is a tariff on the island's fish", "No districts are drawn and no import is taxed.")))

three("veldia", "hard",
      table("The five regions of Veldia, an invented state: share of the people, share of the country's output, and main language", ["Region", "People", "Output", "Language"], [["Nor", "16%", "27%", "Its own"], ["Este", "22%", "20%", "Veldian"], ["Sur", "30%", "18%", "Veldian"], ["Oeste", "8%", "8%", "Veldian"], ["Centro", "24%", "27%", "Veldian"]]),
      (G, APP, "In which region is a movement for more self-rule most likely, and why?",
       "Nor, because it is richer than the rest and has a language of its own", "Two centrifugal forces meet there: a separate identity, and the feeling of paying more into the state than it gets back. Catalonia in Spain is a well-known case of this mix.",
       ("Oeste, because it has the smallest share of the people", "Its share of output matches its share of people, and it speaks the national language."), ("Centro, because it produces as much as any other region", "It speaks the national language, and its output is close to its share of people."),
       ("Sur, because it has the largest share of the people", "It may complain of neglect, but it has no separate language in the table."), ("Este, because its output is close to its share of the people", "That gives it little reason to break away.")),
      (G, APP, "Which fact in the table could become a centrifugal force of another kind?",
       "Sur has 30% of the people but only 18% of the output", "Uneven development can divide a state. People in a poor region may feel neglected by the capital, just as people in a rich one may feel overtaxed.",
       ("Oeste has 8% of the people and 8% of the output", "Its share is even, so it gives no special reason for complaint."), ("Four of the five regions speak the same language", "A shared language tends to hold those regions together."),
       ("Este and Centro have nearly equal shares of the people", "Equal size is not a reason for conflict."), ("The five shares of the output add up to 100%", "That is true of any country.")),
      (G, APP, "Which policy is most likely to act as a centripetal force in Veldia?",
       "Rail lines that link Nor and Sur with the other regions", "Better links make it easier to work, trade and marry across regions, and they show that every region counts.",
       ("A law that closes schools which teach in the language of Nor", "It would give Nor a new reason to want to leave."), ("A tax on Nor whose income is spent only in the capital", "It would deepen the sense of being overtaxed."),
       ("A plan to spend less on roads in Sur because it produces little", "It would make the gap between the regions wider."), ("A rule that only speakers of Veldian may work for the state", "It would shut out the people of Nor.")))

three("river-tamm", "medium",
      text("The line along the Tamm", "In 1921 two states signed a treaty: their border would follow “the middle of the river Tamm as far as the old mill.” The next year mapmakers drew the line on a map. In 1923 workers set white posts along both banks. Since then each state has kept customs officers at the bridge.\n\n"
           "In 1998 a flood cut a new channel, and 300 hectares of good farmland changed sides. One state says that the border moved with the river. The other says that it runs where the posts stand.", "Invented places. " + WRITTEN),
      (S, APP, "Which step in the making of a boundary was taken in 1923?",
       "Demarcation", "To demarcate a boundary is to mark it on the ground with posts, walls or signs.",
       ("Definition", "That was the wording of the treaty in 1921."), ("Delimitation", "That was the line drawn on the map in 1922."),
       ("Administration", "That is the daily control of the border, such as the customs officers at the bridge."), ("Devolution", "That is the passing of power from a central government to regions.")),
      (S, APP, "Why did the flood of 1998 lead to a dispute?",
       "The words of the treaty no longer match the posts on the ground", "The treaty names the middle of the river, and the river has moved. Each state picks the reading that gives it the farmland.",
       ("The two states had never agreed on where the border should run", "They agreed in 1921 and kept to it for more than seventy years."), ("The border had been drawn without regard to the people of the valley", "The text says nothing of the sort. The quarrel began with the flood."),
       ("The river had become too wide for customs officers to control", "The quarrel is about who owns the farmland, not about control of the bridge."), ("The old mill belonged to one state and the bridge to the other", "The text does not say so.")),
      (S, APP, "What does this case suggest about rivers as boundaries?",
       "They are easy to see but can shift, so agreements should allow for that", "Rivers make clear lines on a map and in the landscape. Because they move, many treaties say what happens when the channel changes.",
       ("They are the only boundaries that peoples accept without a treaty", "This one needed a treaty and still led to a quarrel."), ("They always separate peoples who speak different languages", "Rivers often join people, who trade across them and settle on both banks."),
       ("They should never be used, because water cannot be marked on a map", "The line was drawn on a map without trouble."), ("They are geometric, since the middle of a river can be measured with great precision", "A geometric boundary is a straight line or an arc.")))

one("two-koreas", "easy", S, APP, "North Koreans and South Koreans share a language and most of a history, but they live in two states. Which term fits the Korean people best?",
    "A multistate nation", "A nation whose people form the main population of more than one state is a multistate nation. A multinational state is the reverse: one state with several nations.",
    ("A multinational state", "That is one state with several nations."), ("A stateless nation", "Koreans have two states, not none."),
    ("An autonomous region", "That is a part of a state that governs many of its own affairs."), ("A supranational organization", "That is an association of states."))

one("navajo", "medium", S, APP, "The Navajo Nation has its own president, council, courts and police on its reservation in the southwestern United States. Its powers can be limited by the U.S. Congress. Which term fits best?",
    "A semiautonomous region", "It governs many of its own affairs but is not sovereign in the full sense, because the federal government stands above it.",
    ("An independent state", "An independent state does not answer to another state's legislature."), ("A nation-state", "A nation-state is a sovereign state with one nation."),
    ("A colony", "A colony is ruled from outside by a distant power and does not elect its own government in this way."), ("A shatterbelt", "That is a region caught between rival great powers."))

one("herders-marks", "medium", G, APP, "Herding families carve the same sign on the trees around their valley, tell their children the story of each spring and drive off strangers' cattle. Which concept does this illustrate?",
    "Territoriality", "Territoriality is the tie of a people, its culture and its economy to a piece of land, and the effort to control it. States show it with borders and flags. Families can show it with marks on trees.",
    ("Neocolonialism", "That is the influence of a powerful state over the economy of a poorer one."), ("Devolution", "That is the transfer of power from a central government to regions."),
    ("Supranationalism", "That is cooperation between states that share some of their powers."), ("Ethnic cleansing", "That is the removal of a whole people from a territory."))

one("berlin-map", "hard", S, APP, "At the Berlin Conference of 1884 and 1885 the states of Europe and the United States met to agree on rules for claiming land in Africa. No African ruler was invited. Which result can still be seen in Africa?",
    "Borders that split some peoples and join others with little in common", "Outsiders set the rules and divided the land among themselves. The states that became independent in the twentieth century mostly kept those superimposed borders.",
    ("Borders that follow the lines between languages almost exactly", "The people who drew them paid little attention to languages."), ("A single government that rules most of the continent", "The continent was divided among several powers and is now home to more than fifty states."),
    ("Borders that were drawn long before anyone had settled in the regions they cross", "People had lived there for thousands of years."), ("A lack of any borders between the former colonies", "The colonial borders became state borders."))

one("korean-dmz", "medium", S, APP, "The border zone between North and South Korea is about four kilometers wide. It was set up in 1953, when the fighting in the Korean War stopped. What does it show about boundaries?",
    "Some are created by a military agreement, not by a cultural divide", "The people on both sides are Korean. The line lies near the place where two armies stopped, and the zone keeps them apart.",
    ("Most follow the line between two peoples with different languages", "Both sides speak Korean."), ("They lose their function once the fighting has stopped", "This one has been guarded ever since."),
    ("They are always agreed on by both sides before people settle in a region", "People had lived there for thousands of years."), ("They mark the end of a state's exclusive economic zone", "That zone is in the sea."))

one("two-new-seats", "medium", S, APP, "After a census a growing U.S. state gains two seats in the House of Representatives. What must the state do before the next election?",
    "Redraw its districts so that each has about the same number of people", "This is redistricting. It follows every ten-year census. When lines are drawn to favor one party, it becomes gerrymandering.",
    ("Hold a vote on whether it wants to accept the new seats", "Seats are shared out by population. No vote is needed."), ("Give the two seats to the counties that grew the fastest", "Members are elected from districts of equal population, not from counties."),
    ("Ask its neighbors to give up part of their territory", "State borders do not change when seats do."), ("Let the governor name two people to fill the new seats", "Members of the House are elected."))

one("citywide-seats", "hard", S, APP, "One fifth of a city's voters belong to a minority group, and most of them live on the south side. The council's five members are all elected by the whole city, and no one from the group has ever won. Which change would most likely give the group a seat?",
    "Dividing the city into five districts, one of which is the south side", "At the scale of the city the group is a fifth of the voters and is outvoted each time. At the scale of a south-side district it can be a majority. The way space is divided affects who wins.",
    ("Spreading the south side over all five of the new districts", "That would make the group a minority in each district. It is called cracking."), ("Adding the suburbs to the city, so that more people can vote", "The group would become a smaller share of the voters."),
    ("Electing the members by the whole city every two years, not every four", "The same majority would win more often."), ("Raising the number of members from five to seven, all elected citywide", "The group would still be outvoted in every race."))

one("school-calendars", "easy", G, APP, "In one country each province sets its own school calendar, speed limits and sales tax. In its neighbor the ministry in the capital sets them for everyone. What explains the difference?",
    "The first is a federal state and the second a unitary state", "In a federal state regional governments have powers of their own. In a unitary state the center decides, and its decisions apply everywhere.",
    ("The first is a unitary state and the second a federal state", "It is the other way around."), ("The first is a nation-state and the second a multinational state", "Those terms describe peoples, not the division of power."),
    ("The first is a stateless nation and the second a colony", "Both have governments of their own."), ("The first is a core country and the second a periphery country", "Those terms describe places in the world economy."))

one("smoke-and-trade", "medium", G, APP, "Why might several neighboring states choose to give some of their powers to a joint organization?",
    "Problems such as smoke that drifts over borders cannot be solved alone", "Pollution, crime and trade cross borders. States accept common rules, and lose some freedom of action, to get results that none could reach by itself.",
    ("Membership lets each state overrule the decisions of the others", "Members accept common rules. They do not gain power over one another."), ("The organization takes the place of their armies and governments", "Members remain states with governments of their own."),
    ("States with fewer people are required by law to join a larger group", "Membership is voluntary."), ("It allows a region of one state to break away and join another", "Such organizations are made up of states, not of regions that have broken away."))

one("un-order", "hard", G, APP, "A state is a member of the United Nations. When the Security Council bans the sale of weapons to one of the state's trading partners, the state has to stop its sales. What does the case show?",
    "Membership in a supranational organization can limit a state's sovereignty", "By joining, the state agreed to follow such decisions. It kept its government and its borders but gave up part of its freedom to act.",
    ("Membership in the United Nations ends a state's sovereignty", "The state still governs itself. Only some of its choices are limited."), ("The Security Council now governs the state's trade and army as if it were a colony", "The council made one decision about weapons. It does not rule the state."),
    ("The state has become a federal state within a larger country", "The United Nations is an organization of states, not a country."), ("Trade between states is a centrifugal force within each of them", "The case is about outside limits, not about divisions inside a state."))

one("no-longer-governs", "easy", G, APP, "A government can no longer collect taxes, run courts or control most of its territory, where armed groups now make the rules. Which term describes the country?",
    "A failed state", "It has lost the ability to do what a state does: keep order, provide services and control its land.",
    ("A stateless nation", "That is a people without a state of its own, not a state that has broken down."), ("A unitary state", "That is a state in which the center holds most of the power. This center has lost its power."),
    ("A buffer state", "That is a state that lies between two rivals and keeps them apart."), ("A primate city", "That is a city that dominates its country."))

one("ethnic-party", "hard", G, APP, "A leader wins votes by saying that only people of the largest ethnic group are true members of the nation. Members of that group march with flags. Members of the others begin to leave. What does the case show about ethnonationalism?",
    "It can unite one group and at the same time divide the state", "The same message is a centripetal force inside the group and a centrifugal force for the country, because it leaves out everyone else.",
    ("It strengthens a state only if the state has several ethnic groups", "In a state with several groups it tends to divide them."), ("It is another word for loyalty to a constitution and its laws", "That is civic nationalism, which any citizen can share."),
    ("It turns a multinational state into a supranational organization", "Such an organization is made up of states."), ("It has no effect on the borders of states or on migration", "In this case people have already begun to leave."))

# =================================================================== Unit 5: Agriculture

three("crop-hearths", "medium",
      table("Five crops: where each was first grown, and a region where it later became important", ["Crop", "Hearth", "Later in"], [["Wheat", "Southwest Asia", "N. America"], ["Maize", "Mexico", "Africa"], ["Potato", "Andes", "Europe"], ["Cassava", "S. America", "Africa"], ["Sugarcane", "Asia, Pacific", "Caribbean"]]),
      (A, DATA, "Which crops in the table crossed the Atlantic from the Americas to the Old World in the Columbian Exchange?",
       "Maize, potatoes and cassava", "Their hearths are in Mexico and South America, and they became important in Africa and Europe. Wheat and sugarcane went the other way.",
       ("Wheat and sugarcane", "They came from the Old World to the Americas."), ("Wheat, maize and potatoes", "Wheat has its hearth in Southwest Asia."),
       ("Potatoes, cassava and sugarcane", "Sugarcane came from Asia and the Pacific."), ("Maize and sugarcane", "Maize did, but sugarcane went from the Old World to the Americas.")),
      (A, APP, "In the two centuries after 1700 the population of Europe grew quickly. How did the potato contribute?",
       "It fed more people from each field than the grain that many had relied on", "Potatoes give much food energy from little land and grow in poor, cool soils. Better and steadier food supplies helped numbers to grow.",
       ("It could be sold at a high price in the Americas, which paid for European factories", "It came from the Americas. Europe did not need to sell it there."), ("It allowed farmers to leave the soil unplanted for several years", "It was planted on land that would otherwise have lain idle."),
       ("It replaced meat, so that all pastures could be turned into cities", "It was food for ordinary people, not a reason to build on pastures."), ("It drew people to Europe from the Andes, where it was first grown", "The crop moved. The people of the Andes did not follow it.")),
      (A, APP, "Cassava is a staple food in much of tropical Africa, but it did not become one in northern Europe. What is the best explanation?",
       "It needs a warm climate, so the physical environment limits where it spreads", "Crops travel with people, but they take root only where the climate suits them. Cassava is a plant of the tropics and does not survive hard frost.",
       ("Europeans had never heard of it, because only Africans traded with Brazil", "Portuguese ships carried it to Africa."), ("It was spread by relocation diffusion, which works only between warm countries", "That process works anywhere people move. The climate is what stopped the plant."),
       ("African farmers kept the plant secret from traders of other countries", "It came to Africa from South America on European ships."), ("It yields far less food than wheat wherever the two are grown", "In the tropics it often does better than wheat, and it stands drought well.")))

three("ashcombe", "medium",
      table("Ashcombe, an invented English parish: workers and wheat per hectare of farmland, and people who left for the towns in the ten years before", ["", "1740", "1840"], [["Workers per 100 ha", 18, 10], ["Wheat (tons per ha)", 1.1, 1.9], ["Left for the towns", 6, 212]]),
      (A, DATA, "What happened to the wheat grown by each farm worker, if the area of wheat stayed the same?",
       "It roughly tripled, since fewer workers grew more on the same land", "The harvest rose from 1.1 to 1.9 tons per hectare, and the workers fell from 18 to 10. Output per worker went up by 1.9/1.1 × 18/10, or about 3 times.",
       ("It fell, since there were fewer workers to bring in the harvest", "The harvest grew although there were fewer workers."), ("It stayed the same, since both numbers changed by about half", "One went up and the other went down, so the effects add to each other."),
       ("It rose by about 70%, the same as the harvest per hectare", "That leaves out the fall in the number of workers."), ("It cannot have changed, since the area of wheat did not change", "Output per worker depends on the harvest and on the number of workers.")),
      (A, APP, "Which changes of the second agricultural revolution best explain the first two rows?",
       "Clover and turnips in place of fallow, better plows and enclosed fields", "Rotation with fodder crops kept the soil fertile, better tools saved labor, and enclosure let owners work the land in larger blocks.",
       ("Genetically modified seeds, tractors and chemical pesticides", "Those belong to the twentieth century."), ("The first planting of wild grasses and the taming of sheep and goats", "Those belong to the first agricultural revolution, some ten thousand years ago."),
       ("High-yield rice, pumps and loans from international banks", "Those belong to the Green Revolution."), ("The burning of forest plots, which were left to grow back after a few harvests", "That is shifting cultivation.")),
      (A, APP, "How did changes like those in Ashcombe help the Industrial Revolution?",
       "They fed more people and freed workers for the new factories", "More food from fewer hands meant that towns could be fed and that people without farm work moved to them. The last row shows the movement.",
       ("They raised the price of food, so that only factory owners could eat", "Larger harvests tend to lower the price of food."), ("They drew workers out of the towns and back to the land", "The last row shows the opposite."),
       ("They ended farming in England, so the land could be used for mills", "Farming went on and produced more than before."), ("They made each farm need more hands, which kept wages low", "Farms needed fewer hands.")))

three("two-farms-rice", "hard",
      table("Two farms in one district before and after new rice seeds arrived: harvest, how each pays for fertilizer, and where its water comes from", ["", "Large farm", "Small farm"], [["Tons/ha before", 2.0, 2.0], ["Tons/ha after", 4.8, 3.0], ["Pays with", "Savings", "A loan"], ["Water from", "Own pump", "Canal"]]),
      (A, DATA, "Which statement about the new seeds does the table support?",
       "Both farms harvest more, but the gap between them has grown", "The large farm went from 2.0 to 4.8 tons per hectare and the small one from 2.0 to 3.0. They were equal before.",
       ("Only the large farm gained, and the small farm harvests less than before", "The small farm went up from 2.0 to 3.0."), ("Both farms gained the same amount, since they used the same seeds", "One gained 2.8 tons per hectare and the other 1.0."),
       ("The small farm gained more, since it started with the lower harvest", "They started at the same level."), ("The seeds made no difference that chance could not explain", "One harvest more than doubled and the other rose by half.")),
      (A, APP, "Why did the same seeds do better on the large farm?",
       "They need fertilizer and water at the right time, which cost money", "High-yield seeds come as part of a package. A farm with savings and its own pump can give them what they need. A farm that waits for a loan and a turn at the canal cannot always do so.",
       ("They grow only on land that has been left fallow for several years", "They were bred for heavy use of the land, not for fallow."), ("They were bred for machines and cannot be planted by hand", "They can be planted by hand. Water and fertilizer matter more."),
       ("They need less water than the older kinds, which suits a pump", "They need a steady supply of water."), ("They were given only to farms above a certain size", "Both farms planted them.")),
      (A, APP, "Thirty years later the wells of the district are deeper and fish have vanished from the canal. Which judgment of the Green Revolution fits all of this evidence best?",
       "It raised the food supply but at a cost to equality and the environment", "Harvests rose, the gap between farms widened, and pumping and chemicals harmed the water. A fair judgment names all three.",
       ("It failed, since farmers would have harvested more with the old seeds", "Both farms harvest more than before."), ("It succeeded in full, since more food makes up for every other effect", "That leaves out the falling wells, the fish and the small farm's debt."),
       ("It had no lasting effect, since the district still grows the same crop as before", "Harvests, incomes and the water all changed."), ("It harmed the environment, but it did nothing for the food supply", "The table shows larger harvests.")))

three("price-of-coffee", "medium",
      table("Where the money goes: a $12 bag of coffee sold in a rich country (invented figures)", ["Step", "Where", "Share"], [["Growing", "Periphery", "$1.20"], ["Exporting", "Periphery", "$0.90"], ["Shipping", "At sea", "$0.60"], ["Roasting, brand", "Core", "$4.80"], ["Store", "Core", "$4.50"]]),
      (A, DATA, "What part of the price stays in the country that grows the coffee?",
       "About 18%", "Growing and exporting bring in $1.20 + $0.90 = $2.10, and 2.10 ÷ 12 is 17.5%.",
       ("About 10%", "That is the grower's part alone. The exporter is in the same country."), ("About 23%", "That adds shipping, which is done at sea."),
       ("About 40%", "That is the part for roasting and the brand."), ("About 78%", "That is the part that goes to the core.")),
      (A, APP, "What does the whole table show?",
       "A commodity chain that links a farm to a buyer through many steps", "A commodity chain is the series of links from production to consumption. Following it shows who does the work and who earns the most.",
       ("A von Thünen landscape with rings of farming around a market", "The steps are stages in a trade, not rings of land around a city."), ("A subsistence economy in which families use what they grow", "The coffee is grown to be sold abroad."),
       ("A primate city that takes in most of a country's trade", "No city is named."), ("A choke point that controls the movement of goods", "Shipping is one step, and no passage is closed.")),
      (A, APP, "Which change would do the most to raise the income of the growing country from each bag?",
       "Roasting and packing the coffee before it is exported", "The most valuable steps, roasting and the brand, are done in the core. Moving them to the growing country would keep that value there.",
       ("Growing more coffee, so that the world has a larger supply", "A larger supply tends to push the price down."), ("Selling the beans to a single foreign buyer instead of ten", "One buyer could press the price down."),
       ("Asking the stores in the core to raise the price of a bag", "The store would keep most of the difference."), ("Shipping the beans in larger bags to save space on the deck", "Shipping is the smallest share of the price.")))

three("salt-crust", "hard",
      text("The white fields", "For forty years the Merrin project has brought river water to a dry plain. In the first ten years cotton harvests tripled. Then farmers at the lower end noticed a white crust on the soil after each watering. Salt, dissolved in the river water, stays behind when the sun dries the fields. A third of the plain now grows nothing.\n\n"
           "An engineer, Ilse Baran, wants to dig drains that would carry the salty water away. The drains would cost more than the canals did. “We paid for half a system,” she says.", "Invented places and people. " + WRITTEN),
      (A, APP, "Which environmental effect of farming does the text describe?",
       "Soil salinization", "Irrigation water carries dissolved salts. In a dry climate the water evaporates and the salts build up until crops cannot grow.",
       ("Deforestation", "The plain was dry and had no forest to clear."), ("Soil erosion by water", "The soil has stayed in place. It has been spoiled by salt."),
       ("Loss of soil under suburbs", "Nothing has been built on the fields."), ("Runoff of fertilizer into a river", "The text speaks of salt in the soil, not of fertilizer in the water.")),
      (A, APP, "What does the engineer mean by “half a system”?",
       "The project brought water in but built nothing to carry salty water away", "Good irrigation needs drainage as well. The project saved money at the start, and the farmers are paying for it now.",
       ("The project watered only half of the plain and left the rest dry", "The trouble is not land without water. It is watered land that has turned salty."), ("The canals were dug by half as many workers as the plan called for", "The text does not speak of workers."),
       ("The farmers paid only half of what the canals and the water had cost the state", "She is speaking of what was not built, not of the price of water."), ("The river carries only half as much water as it did forty years ago", "The text says nothing of that.")),
      (A, APP, "Which lesson about sustainability does the case teach best?",
       "A practice that raises harvests at first may lower them in the long run", "The first ten years looked like a success. The damage took longer to show, and it is costly to repair.",
       ("Irrigation should never be used in a dry climate", "With drainage it can work for a long time. The fault was in how it was done."), ("Cotton is the only crop that can harm the soil of a dry plain in the long run", "Any crop watered in this way would leave salt behind."),
       ("New technology always repairs the damage done by old technology", "The drains may never be built, because they cost so much."), ("Farmers at the upper end of a canal should pay for those below", "The text does not say who should pay.")))

three("thursday-box", "medium",
      text("A box every Thursday", "In March two hundred households in Port Lowell each pay the Nakamura farm $480. From June to October they collect a box every Thursday with whatever is ripe. Last year hail ruined the tomatoes, and the boxes were half empty in August. Nobody got a refund. “That was the deal,” says Ben Nakamura. “They eat what I eat.”\n\n"
           "Four miles away, in Dockside, the corner stores sell chips and canned soup. The bus to the supermarket takes fifty minutes. The farm has no members there.", "Invented places and people. " + WRITTEN),
      (A, APP, "What is the arrangement between the farm and its members called?",
       "Community-supported agriculture", "Members buy a share of the harvest before the season starts and share the risk of a bad year with the farmer.",
       ("Fair trade", "That guarantees a minimum price to producers in developing countries."), ("Subsistence agriculture", "Then the family would eat most of what it grows. It sells to two hundred households."),
       ("Aquaculture", "That is the farming of fish and other water life."), ("Agribusiness", "That is the large-scale system of farming, processing and selling. Here the farmer sells straight to his neighbors.")),
      (A, APP, "How does the arrangement help the farmer most?",
       "He has money in spring and does not carry the risk of hail alone", "The members pay in March, when he must buy seed, and they accept smaller boxes in a bad year.",
       ("He can charge more in years when the harvest is small", "The price is set in March, before anyone knows the harvest."), ("He sells to a large company that takes the whole harvest", "He sells to households, with no company in between."),
       ("He grows one crop only, so that he can use large machines", "The box holds whatever is ripe, so he grows many crops."), ("He is paid by the government for land that he leaves unplanted", "The text does not mention the government.")),
      (A, APP, "What does the second paragraph suggest about food in Port Lowell?",
       "A farm nearby does not end a food desert where people lack money or transport", "Dockside has little fresh food and poor transport, and $480 in March is a great deal for a poor household. Access depends on income and distance, not only on how much food is grown.",
       ("Dockside has plenty of fresh food, because the farm is only four miles away", "Its stores sell chips and canned soup, and nobody there is a member."), ("People in Dockside choose the corner stores because the food is better", "The bus to the supermarket takes fifty minutes. They have little choice."),
       ("Local farms are the main cause of food deserts in nearby neighborhoods", "The farm did not cause the lack of stores in Dockside."), ("Food deserts are found only in the countryside, far from any city", "Dockside is part of the city.")))

three("who-owns-land", "hard",
      table("Women in the farming of three countries (%)", ["", "Workers", "Owners", "Loans"], [["Country A", 61, 14, 9], ["Country B", 43, 21, 17], ["Country C", 24, 26, 25]]),
      (A, DATA, "The columns give women's share of farm workers, of landowners and of farm loans. In which way does Country A differ most from Country C?",
       "Women do most of the farm work there but own little of the land", "In Country A women are 61% of the workers, 14% of the owners and get 9% of the loans. In Country C the three figures are close to one another.",
       ("Women own more of the land there but do less of the farm work", "Women own 14% in Country A and 26% in Country C."), ("Women get as many of the loans there as men do", "They get only 9% of the loans."),
       ("More women work on farms there because more of them own land", "They own less land than in the other two countries."), ("Fewer women live in the countryside there than in the other two", "The table does not say where people live.")),
      (A, APP, "Country A grows mostly food for the family, and Country C mostly wheat for sale on large farms with machines. What does this suggest?",
       "Women's part in farm work depends on the kind of farming", "Where families grow their own food by hand, women often do much of the planting, weeding and processing. On large mechanized farms few people of either sex are needed, and men hold most of the paid jobs.",
       ("Women prefer to grow wheat, and men prefer to grow vegetables", "The table says the opposite about where women work."), ("Large farms employ more women, since machines need many hands", "Machines replace hands, and Country C has the lowest share of women."),
       ("Women's part in farm work is the same all over the world", "It runs from 24% to 61% in the table."), ("Women work on farms only where they own the land themselves", "In Country A they work the most and own the least.")),
      (A, APP, "The government of Country A gives women the same access to land, seed and loans as men. What is the most likely effect on harvests?",
       "They rise, because women can buy the same seed and tools", "Women farmers often harvest less because they have smaller plots and less seed, fertilizer and credit, not because they farm less well. The Food and Agriculture Organization of the UN expects larger harvests from equal access.",
       ("They fall, because loans must be paid back after the harvest", "A loan for seed pays for itself if the harvest grows."), ("They fall, because women then leave the farms for the towns", "Secure land and credit give them a reason to stay."),
       ("They do not change, because the same people work the same land", "The people and the land are the same, but the seed and tools are not."), ("They do not change, because women in Country A seldom farm", "They are 61% of the farm workers.")))

one("olive-climate", "easy", A, APP, "A coast has hot, dry summers and mild, wet winters. Which crops are farmers there most likely to have grown for centuries?",
    "Olives and grapes", "That is a Mediterranean climate. Olives and grapevines stand the dry summer, and wheat is sown in the wet months.",
    ("Bananas and cocoa", "They need warmth and rain in every season, as in the tropics."), ("Rice and jute", "They need a great deal of water in a hot season."),
    ("Potatoes and rye", "They are typical of cooler lands with rain in summer."), ("Dates and nothing else", "Dates are a crop of desert oases. This coast has a wet winter."))

one("first-farmers", "easy", A, DEF, "Which region was an early hearth of farming, where wheat and barley were among the first crops?",
    "The Fertile Crescent of Southwest Asia", "People there began to grow wheat and barley and to keep sheep and goats some ten thousand years ago. Farming also began on its own in several other parts of the world.",
    ("The Great Plains of North America", "Wheat came there from the Old World after 1492."), ("The Pampas, the grasslands of South America", "Wheat and cattle came there from Europe."),
    ("The coast of Australia", "Wheat came there with British settlers."), ("The plains of Northern Europe", "Farming spread there from Southwest Asia."))

one("horses-plains", "medium", A, APP, "By the 1700s many peoples of the North American plains hunted buffalo on horseback. In 1491 there had been no horses in the Americas. Which concept explains the change?",
    "The Columbian Exchange", "Spanish ships brought horses across the Atlantic. The exchange of plants, animals, diseases and people after 1492 changed ways of life on both sides of the ocean.",
    ("The Green Revolution", "That is the spread of high-yield seeds and fertilizer in the twentieth century."), ("The first agricultural revolution", "That is the beginning of farming, thousands of years earlier."),
    ("Transhumance", "That is the seasonal movement of herds between pastures."), ("The von Thünen model", "That explains how land is used around a market."))

one("one-crop-risk", "medium", A, APP, "Every farm in a district grows the same kind of banana. Which risk grows because of this?",
    "One disease or one fall in the price can hurt every farm at once", "Growing a single crop, or monocropping, makes planting and selling cheaper. It also means that nothing else is left if that crop fails.",
    ("The farms will need more kinds of machines than they can afford", "One crop needs fewer kinds of machines."), ("The soil will gain too many different nutrients", "The same crop year after year tends to use up certain nutrients."),
    ("The farmers will produce too little of the crop to export any", "They specialize in order to export."), ("The families will have to eat a wider range of local foods", "They must buy other food, since they grow only one."))

one("greenhouse-rent", "hard", A, APP, "Just outside a city, growers heat greenhouses and harvest five crops a year. Three hundred kilometers away, ranchers keep one cow on every ten hectares. Which explanation does bid-rent theory give?",
    "Land near the city costs more, so growers must earn more from each hectare", "Land close to the market is wanted by many, which drives up its price. Only intensive use pays for it. Far away land is cheap, so it can be used extensively.",
    ("Land near the city is more fertile, so it can support a greenhouse in winter", "The theory is about cost and distance, not about soil."), ("City people dislike the smell of cattle, so the law sends ranchers away", "The theory needs no law. Price sorts out the uses."),
    ("Ranchers earn more from each hectare, so they can choose to live far away", "They earn less from each hectare. That is why they need cheap land."), ("Land far away costs more, because each rancher needs so much of it", "Large holdings are possible there because each hectare is cheap."))

one("far-vineyard", "hard", A, APP, "A valley famous for its wine lies 900 kilometers from the nearest large city, between ranches and forests. Why does it not fit von Thünen's rings?",
    "Its soil, climate and name let it sell at a price that covers the distance", "Von Thünen assumed the same land everywhere and let the cost of transport decide. Regions of specialty farming depend on special conditions and a reputation, so they can be far from the market.",
    ("Wine is so cheap that its makers cannot pay for good land near a large city", "The wine is famous and sells at a high price."), ("Wine spoils faster than milk and has to be made far from people", "Wine keeps well. Milk is the one that spoils."),
    ("The model says that vineyards belong in the ring farthest out", "The model puts ranching farthest out and does not deal with vineyards."), ("The model applies only to countries that have no large cities", "It is built around a city."))

one("closed-canal", "medium", A, APP, "Drought lowers the water in a canal, and half as many grain ships can pass. Within a month bread costs more in a country on another continent. What does this show?",
    "Food is part of a global supply chain that depends on infrastructure", "Many countries eat what others grow. A canal, a port or a trade rule far away can change what people pay for food.",
    ("Each country now grows the food that its own people eat", "Then the canal would not matter."), ("The price of food depends on the cost of farmland alone", "Here the farmland did not change. The transport did."),
    ("Countries that import grain are in the core of the world economy", "Countries of every kind import grain."), ("Droughts affect only the farmers and the prices of the country in which they happen", "Here the effect crossed an ocean."))

one("shorter-fallow", "hard", A, APP, "In a forest district families used to farm a plot for three years and then leave it for twenty. The population has grown, and plots now rest for only six years. What is most likely to happen?",
    "Harvests shrink, because the soil has too little time to recover", "Shifting cultivation works while there are few people and much land. When plots are used again too soon, the soil loses its fertility and the forest does not come back.",
    ("Harvests grow, because the ash of the burned trees is fresher", "Younger trees leave less ash, and the soil is poorer."), ("The forest spreads, because fewer plots are cleared each year", "More plots are cleared, since each comes back into use sooner."),
    ("Families leave farming, because they have more land than they need", "They have less land for each family, not more."), ("The soil turns salty, because the plots are flooded each spring", "Nothing in the story is irrigated."))

one("terraces", "medium", A, APP, "Farmers in a steep, rainy land have cut its hillsides into steps held up by stone walls. What is the main purpose?",
    "To make level fields that hold water and keep soil from washing away", "Terraces turn slopes into fields. They slow the water, so that rice can be flooded and the soil stays in place.",
    ("To mark the border between the land of one village and the next", "The steps run across the slope to make fields. They do not follow borders."), ("To let cattle climb to the high meadows in the summer", "The steps are fields for crops."),
    ("To drain the hillside quickly, because rice must be kept dry", "Rice is often grown in flooded fields, and the steps hold the water back."), ("To let large machines plow up and down the slope", "Narrow steps are hard for large machines."))

one("gm-debate", "hard", A, APP, "One farmer plants maize whose genes were changed so that insects do not eat it. Her neighbor plants a dozen older kinds. Which argument could a critic of the first farmer fairly make?",
    "If most farms plant one kind, a new pest could threaten the whole crop", "Critics worry about the loss of variety and about dependence on seed companies. Supporters point to larger harvests and less insecticide. Both kinds of claim can be tested with evidence.",
    ("Such crops always give smaller harvests than the older kinds", "Studies have found larger harvests on average, not smaller ones."), ("Such crops need more insecticide, since insects prefer them", "This maize was made to resist insects, so it needs less."),
    ("Such crops can be grown only by hand and on very small plots", "They are grown on large farms with machines."), ("Such crops were first grown in the Fertile Crescent during the first agricultural revolution", "Changing genes in a laboratory began in the twentieth century."))

one("shrimp-ponds", "medium", A, APP, "A coastal village cuts down its mangrove swamp and digs ponds in which it raises shrimp for export. Which statement describes both sides of this change?",
    "It earns more money, but it loses the trees that shelter fish and break storms", "Aquaculture can supply food and income where wild fish are becoming scarce. It can also pollute water and destroy habitats, so its costs have to be counted too.",
    ("It catches more wild fish, but it earns less from what it sells", "It raises shrimp in ponds. It does not catch more wild fish."), ("It saves the swamp, but it has to buy its food from abroad", "The swamp was cut down."),
    ("It earns less money, but it protects the coast from storms", "The shrimp are sold abroad, and the trees that broke the storms are gone."), ("It uses no land at all, but it needs more workers than fishing", "The ponds took the place of the swamp."))

one("goat-cheese", "easy", A, APP, "A farmer used to sell goat's milk to a dairy. Now she makes it into cheese on the farm and sells it at a market for five times as much. What is this an example of?",
    "A value-added product", "Turning a raw product into something worth more lets the farmer keep income that used to go to processors and stores.",
    ("A subsistence crop", "She sells the cheese. Her family does not live on it."), ("A food desert", "That is an area where fresh food is hard to get."),
    ("Double cropping", "That is growing two crops on the same land in one year."), ("Extensive ranching", "That is raising animals over large areas of land."))

one("houses-on-orchards", "medium", A, APP, "Around a growing city, houses now cover 9,000 hectares that used to be orchards and vegetable farms. Which effect on the food supply is most direct?",
    "Good farmland near the market is lost, and food has to come from farther away", "Cities often grew up in fertile areas, so their suburbs spread over some of the best land. The farms that remain are farther off.",
    ("Food becomes cheaper, because there are more people to buy it", "More buyers and less farmland do not make food cheaper."), ("Farmers outside the city must return to subsistence farming", "They have a larger market than before."),
    ("The city gains farmland, because each house has a garden", "Gardens replace only a little of what the orchards produced."), ("The region becomes a food desert, because orchards need water", "A food desert depends on access to stores, not on how much water orchards use."))

# =================================================================== Unit 6: Cities

three("four-cities", "medium",
      table("Four cities: people (millions), head offices of large international firms, and flights abroad each day", ["City", "People", "Offices", "Flights"], [["Port Ada", 21, 12, 90], ["Linden", 9, 188, 640], ["Maro", 14, 25, 160], ["Kesk", 2, 31, 210]]),
      (U, DATA, "Which city stands highest in the world urban hierarchy?",
       "Linden, because the most decisions and connections come together there", "World cities are ranked by their part in finance, business and communication, not by their size. Linden has fewer people than Port Ada but fifteen times as many head offices.",
       ("Port Ada, because more people live there than in the other three", "Size makes it a metacity, not a center of the world economy."), ("Maro, because it is second in population and third in flights", "It is well behind Linden in offices and in flights."),
       ("Kesk, because it has the most offices and flights for the number of its people", "For its size it is well connected, but in all it has far fewer offices than Linden."), ("None of them, because no city leads in all three columns", "Offices and flights measure what makes a world city, and Linden leads in both.")),
      (U, APP, "What does Port Ada's row show?",
       "A city can be very large and still have little power over the world economy", "Port Ada has more than 20 million people, few head offices and few flights. Many of today's largest cities are in countries of the periphery and semiperiphery.",
       ("A city cannot have more than 20 million people without many head offices", "Port Ada has 21 million people and only 12 offices."), ("A city's flights abroad and its head offices rise and fall with the number of its people", "Kesk has 2 million people and more than twice as many flights."),
       ("A city with few head offices must be losing population", "The table does not say how the population is changing."), ("A city's population is the best measure of its place in the hierarchy", "The table shows why it is a poor measure.")),
      (U, APP, "A failure of the computer network closes the banks of Linden for three days. Which effect best shows how cities are linked?",
       "Companies on three continents cannot pay their suppliers", "World cities pass on the money and information that others need. A break in one of them spreads through the whole network.",
       ("Shops in Linden sell less, because people have no cash", "That is an effect inside the city. It does not show links with other cities."), ("People in Linden read about the failure in the local newspaper", "That is local news. It does not show what other cities need from Linden."),
       ("The population of Port Ada stops growing for three days", "Nothing links the two."), ("The mayor of Linden asks the city's engineers for a report", "That is a matter for the city itself.")))

_LAND = F.stimulus(F.graph("What different users would pay for land in one city", "Kilometers from the center", "Rent", (0, 12, 2), (0, 100, 20),
                           lines=[F.line("Stores and offices", [(0, 100), (5, 0)]), F.line("Apartments", [(0, 60), (10, 0)], style="dashed"), F.line("Houses with yards", [(0, 30), (12, 6)], style="dotted")], legend=True))

three("urban-bid-rent", "hard", _LAND,
      (U, DATA, "Which use is most likely to be found four kilometers from the center?",
       "Apartments, because they can pay the most there", "At four kilometers apartments can pay 36, stores and offices 20 and houses with yards 22. The land goes to the highest bid.",
       ("Stores and offices, because they pay the most at the center", "They pay the most at the center, but their line falls quickly and is lowest at four kilometers."), ("Houses with yards, because their line falls the least", "Their line is flat, but at four kilometers it is still below that of apartments."),
       ("All three in equal shares, because all can pay something there", "The highest bid takes the land."), ("None of them, because the land there is worth nothing", "All three lines are above zero there.")),
      (U, APP, "Why is the line for stores and offices the steepest?",
       "They lose customers and contacts quickly as they move away from the center", "Stores and offices live from being easy to reach for as many people as possible. Every kilometer away costs them more than it costs a family.",
       ("They need more land for each customer than the other users, so they must move outward", "They use land intensively, often in tall buildings."), ("They are not allowed to build beyond the first five kilometers", "The graph shows what they would pay, not what the law allows."),
       ("They pay higher taxes at the center than they do at the edge", "The line shows rent, which they pay because the center is worth more to them."), ("They can move to any place at no cost, unlike families in apartments", "If place did not matter to them, their line would be flat.")),
      (U, APP, "A highway ring opens ten kilometers from the center, and a mall is built at an interchange. How would the real pattern of rents differ from the graph?",
       "Rents would rise again around the interchange", "Bid-rent curves assume that the center is the easiest place to reach. A highway makes some places at the edge just as easy to reach, so a second peak forms there.",
       ("Rents would fall to zero around the interchange", "Land becomes more valuable where many people can reach it."), ("Rents would become equal over the whole of the city", "Places still differ in how easy they are to reach."),
       ("Rents would fall in a straight line from the center to the interchange", "There would be a new peak, not an even slope."), ("Rents would rise only for farmland that lies beyond the city", "The change would be greatest near the interchange itself.")))

three("growth-line", "hard",
      table("Two cities over twenty years; Elder drew an urban growth boundary, Sparrow did not (change in %)", ["", "Elder", "Sparrow"], [["Population", 30, 31], ["Built-up area", 9, 52], ["Farmland nearby", -2, -23], ["House prices", 96, 47]]),
      (U, DATA, "What does the comparison suggest that the boundary did?",
       "It held the city's growth inside a smaller area", "Both cities gained about 30% more people, but Elder's built-up area grew by 9% and Sparrow's by 52%.",
       ("It kept people from moving to Elder", "Elder grew as fast as Sparrow."), ("It made Elder spread over farmland faster than Sparrow", "Elder's built-up area grew far less."),
       ("It lowered the price of a house in Elder", "Prices there rose by 96%."), ("It turned farmland around Elder into parks", "The table shows only that little farmland was lost.")),
      (U, APP, "Which criticism of the boundary does the table support?",
       "Families with low incomes may be priced out of Elder", "With less land to build on, prices rose twice as fast as in Sparrow. Other causes are possible, but this is the drawback that critics point to.",
       ("Elder lost more farmland than a city without a boundary", "It lost 2% against 23%."), ("Elder's people have to drive farther than those of Sparrow", "Its built-up area grew less, so distances should be shorter."),
       ("Elder stopped growing because builders went elsewhere", "Its population grew by 30%."), ("Elder is no denser than it was twenty years before", "30% more people on 9% more land means a denser city.")),
      (U, APP, "Elder wants to keep its boundary and make housing more affordable. Which policy fits both aims best?",
       "Allow more homes per hectare inside the line, some at limited rents", "More homes on the same land raise the supply without sprawl, and a share of cheaper homes helps families with low incomes.",
       ("Move the boundary outward whenever a builder asks for it", "That would give up the first aim."), ("Forbid apartment buildings so that every family has a yard", "Fewer homes inside the line would push prices up."),
       ("Close the bus lines so that fewer people move to the city", "That would hurt those who have no car and add no homes."), ("Buy cheap farmland beyond the line and build a new suburb of single houses on it", "That would be the sprawl that the boundary is meant to prevent.")))

three("pipes-and-buses", "medium",
      table("Four districts of one city: income per household, minutes between buses, and homes with piped water", ["District", "Income", "Buses", "Water"], [["Hillcrest", "$61,000", "6", "100%"], ["Old Town", "$38,000", "8", "99%"], ["Lakeside", "$22,000", "35", "81%"], ["Tanneries", "$9,000", "None", "34%"]]),
      (U, DATA, "Which pattern does the table show?",
       "The poorer the district, the worse its public services", "From Hillcrest to Tanneries income falls, buses become rarer and fewer homes have piped water.",
       ("The poorest district has the best public transport, since few own cars", "Tanneries has no bus at all."), ("Services are the same in all districts, since one city provides them", "Piped water runs from 100% down to 34%."),
       ("Richer districts have fewer buses, since people there drive", "Hillcrest has a bus every 6 minutes."), ("Income and services rise and fall without any clear link", "All three columns run in the same order.")),
      (U, APP, "How might the lack of services keep Tanneries poor?",
       "Residents spend hours fetching water and cannot easily reach jobs", "Infrastructure shapes where development happens. Without water and transport, time and money go into daily needs, and few firms move in.",
       ("Residents pay higher taxes there than in any other district", "The table does not show taxes, and incomes there are low."), ("Firms prefer the district, because land without pipes is cheap", "Most firms need water, power and workers who can get there."),
       ("Residents move there from Hillcrest to live close to the lake", "Nothing in the table suggests that."), ("The city closes its schools once a district has a bus line", "The table says nothing about schools, and Tanneries has no bus.")),
      (U, APP, "The city plans a waste incinerator and picks a site in Tanneries, because land is cheap and few residents are likely to object. Which issue does this raise?",
       "Environmental injustice", "Poor neighborhoods often carry more than their share of pollution, because they have less money and less political influence.",
       ("Gentrification", "That is the arrival of richer residents, which an incinerator does not bring."), ("Suburban sprawl", "That is the spread of low-density building at the edge."),
       ("Redlining", "That is the refusal of loans or insurance in certain neighborhoods."), ("Smart growth", "That is planning for compact, walkable development.")))

three("elm-street", "hard",
      text("Elm Street, 1958", "The card came in the mail, addressed to every owner on Elm Street. “Prices in this area are changing. Sell now, while you can.” A week earlier a Black family had bought number 40. The man who sent the cards was the agent who had sold it to them. By Christmas he had bought eleven houses from worried white owners at low prices and sold them to Black families for almost twice as much.\n\n"
           "The Hales, who bought number 22, first asked the bank for a loan. The clerk opened a map. Elm Street was inside a red line. They paid the agent in monthly installments instead, and owned nothing until the last one was paid.", "An invented street; both practices were common in U.S. cities of the time. " + WRITTEN),
      (U, APP, "What is the agent's practice called?",
       "Blockbusting", "Blockbusters used fear of racial change to buy houses cheaply from white owners and then sold them at high prices to Black buyers, who had few other choices.",
       ("Gentrification", "Then richer newcomers would be raising the rents and prices of a poor district."), ("Inclusionary zoning", "That is a rule that a share of new homes must be affordable."),
       ("Urban renewal", "That is the clearing and rebuilding of a district by the city."), ("Infill development", "That is building on empty lots inside the city.")),
      (U, APP, "What does the clerk's map stand for in this story?",
       "Redlining, which cut whole neighborhoods off from ordinary loans", "Lenders marked districts as risky, often because of who lived there. A family could be turned down for its address, whatever it earned.",
       ("Zoning, which kept factories, warehouses and stores away from streets of houses", "Zoning sets how land may be used. The map decided who could borrow."), ("Gerrymandering, which moved voters into other districts", "The map is a bank's, not a map of electoral districts."),
       ("A township survey, which divided the land into squares", "The red line marked risk in the eyes of lenders, not property."), ("A growth boundary, which stopped building beyond the line", "The street was already built up.")),
      (U, APP, "Which long-term effect of these two practices is most likely?",
       "Black families built up less wealth, and the city stayed segregated", "A house is the main form of savings for many families. High prices, risky contracts and denied loans kept those savings from growing, and white owners had moved away.",
       ("White families who sold early made large profits on Elm Street", "They sold at low prices. The agent made the profit."), ("Neighborhoods became more mixed, since every group could buy", "White owners left as Black families arrived."),
       ("Banks lost money, because Black families had borrowed and could not repay their loans", "The banks did not lend to them."), ("House prices across the country fell to the level of 1958", "Nothing suggests an effect of that kind.")))

three("hill-settlement", "medium",
      text("Above the ravine", "Rosa Quispe's first house on the hill was made of cardboard and straw mats. That was in the week when four hundred families moved onto the empty land above the ravine, in a city that had grown by a million people in ten years. Today her house is brick, with a shop in the front room. Water still comes by truck.\n\n"
           "In 2015 the city gave some families papers for their land. Rosa got hers in May. In June she poured a concrete floor. Her neighbor Víctor, on the steeper side, got none. “Why would I pour a floor,” he says, “for a house they can knock down?”", "Invented places and people. " + WRITTEN),
      (U, APP, "What do geographers call the place where Rosa lives?",
       "A squatter settlement", "Families built homes on land that they did not own, without permits or services. Such settlements are common around fast-growing cities of the periphery and semiperiphery.",
       ("An edge city", "That is a cluster of offices and stores on the fringe of a metropolitan area."), ("A gated community", "That is a planned and guarded neighborhood, usually for people with money."),
       ("An exurb", "That is a thinly built area beyond the suburbs, where people commute from."), ("A central business district", "That is the commercial core of a city.")),
      (U, APP, "What does the difference between Rosa and Víctor show?",
       "People invest in their homes once their right to the land is secure", "This is a question of land tenure. With papers, Rosa risked her savings on a floor. Without them, Víctor may lose whatever he builds.",
       ("People on steep land earn less than people on flat land", "The text does not compare their incomes."), ("People with a shop have no need of papers for their land", "Rosa has a shop and used her papers at once."),
       ("People build better homes when the city takes over the work", "Both build for themselves. The city gave papers, not houses."), ("People who live longer in a place care less about their homes", "Rosa has improved hers for years.")),
      (U, APP, "Which cause of the settlement does the text point to?",
       "The city grew faster than it could provide affordable homes", "A million new people in ten years needed somewhere to live. Those who could not pay for the housing on offer built their own.",
       ("Families left the suburbs in order to live closer to nature", "They came because they needed homes, and they built with straw mats."), ("The city tore down its center to build a highway", "The text does not mention that."),
       ("The government paid families to settle on empty land", "They moved onto it without papers."), ("Factories closed, and workers went back to their villages", "The city was growing.")))

one("railroad-bypass", "medium", U, APP, "For a century Millport was the busiest town on its river. In 1870 the railroad was built through a village 20 miles away. By 1900 the village was a city, and Millport had lost half its people. What changed?",
    "Millport's situation", "Its site, the riverbank, was the same. Its situation, its links with other places, became worse once trade moved from boats to trains.",
    ("Millport's site", "The physical place did not change."), ("Millport's absolute location", "Its coordinates were the same as before."),
    ("The region's climate", "Nothing in the story points to it."), ("The river's course", "The river still ran past the town. It was no longer the main route."))

one("moved-capital", "medium", U, APP, "A government moves its ministries from the crowded coast to a new city in the empty interior. Within twenty years the new city has 900,000 people. What does this show about urbanization?",
    "Government policy can cause a city to grow", "Cities grow with trade and industry, but also by decision. Offices brought jobs, and jobs brought people.",
    ("Cities grow only where there is a good harbor", "This one is in the interior."), ("A city's growth depends on its climate more than anything else", "The ministries came first, and people followed."),
    ("Large cities appear only in countries of the core", "The story does not say where the country stands, and policy works anywhere."), ("Growth in the interior means that the coast loses its people", "The story does not say that the coast shrank."))

one("exurb", "easy", U, DEF, "Beyond the last suburbs, among fields and woods, people live in houses on large lots and drive an hour to work in the metropolitan area. What is such an area called?",
    "An exurb", "An exurb lies beyond the suburbs, is thinly built and is still tied to the city by commuting.",
    ("An edge city", "That is a cluster of offices and stores, where people come to work."), ("A megacity", "That is a city of more than 10 million people."),
    ("A disamenity zone", "That is an area of a city that lacks services and is hard to live in."), ("A hamlet", "That is a very small settlement. The word does not imply commuting."))

one("boomburb", "hard", U, CMP, "Mesa Vista has 260,000 people and has grown by more than 10% in every census since 1970. It has no downtown to speak of: its people live in single-family houses and shop at malls. Which term fits it best?",
    "A boomburb, a large and fast-growing city that is still suburban in character", "It is larger than many old cities, but it looks and works like a suburb. The word was coined for places of this kind in the United States.",
    ("An edge city, a center of offices at a highway interchange with few residents", "It is made up of homes, not mostly of offices."), ("An exurb, a thinly settled area beyond the suburbs that people commute from", "A city of 260,000 is not thinly settled."),
    ("A primate city, one that dominates the economy and politics of its country", "Nothing suggests that it dominates a country."), ("A world city, one that directs the finance and business of many countries", "Malls and houses do not make a center of world finance."))

one("heart-surgeon", "medium", U, APP, "Every small town in a region has a bakery. Only one city has a heart surgeon. Which idea from central place theory explains this?",
    "A heart surgeon needs far more people nearby to have enough patients", "The number of customers that a service needs is its threshold. Bread has a low threshold, so bakeries are everywhere. Services with a high threshold are found only in large places.",
    ("People will travel farther for bread than for an operation", "It is the other way around. The distance people will travel is called the range."), ("Heart surgeons need cheap land, which is found only in cities", "Land costs more in cities."),
    ("Small towns have laws that keep surgeons and other specialists from working there", "The theory explains the pattern without any law."), ("A bakery needs more customers than a surgeon does to stay open", "Few people need surgery, so a surgeon must draw on a much larger population."))

one("infill", "easy", U, APP, "A city lets builders put townhouses on empty lots and old parking lots near its center. What is this called?",
    "Infill", "Infill uses gaps inside the built-up area. Pipes, streets and buses are already there, and no farmland is lost.",
    ("Sprawl", "That is low-density building that spreads outward."), ("Redlining", "That is the refusal of loans in certain neighborhoods."),
    ("Blockbusting", "That is frightening owners into selling cheaply."), ("Suburbanization", "That is movement from the city to its outskirts."))

one("big-houses-divided", "hard", U, APP, "In 1900 the rich lived in large houses near the factories. By 1950 they had moved to the suburbs, and each house held six families. Today young professionals buy the same houses and turn them back into single homes. What does the story of the houses show?",
    "Neighborhoods pass through cycles as groups with different incomes move", "First the houses passed to poorer tenants, and later richer buyers returned. Buildings last longer than the pattern of use for which they were made.",
    ("Neighborhoods keep the same residents as long as the buildings stand", "The residents changed twice."), ("Neighborhoods near a city's center always become poorer with time", "The last step shows the opposite."),
    ("Neighborhoods change only when the city tears down old housing and builds something new", "The houses were never torn down."), ("Neighborhoods with large houses attract no one but the rich", "For decades each house held six families."))

one("corner-store-law", "easy", U, APP, "A town changes its zoning so that stores, offices and apartments may stand on the same street, close enough to walk between them. Which principle is it following?",
    "Mixed land use", "When homes, stores and jobs share a street, people can walk instead of driving. It is a common part of smart growth and New Urbanism.",
    ("Urban sprawl", "Sprawl keeps uses apart and makes people drive."), ("A greenbelt", "That is a ring of open land around a city where building is limited."),
    ("Exclusionary zoning", "That uses rules such as large lots to keep some people out."), ("The rank-size rule", "That describes the sizes of a country's cities."))

one("station-towers", "medium", U, APP, "Around each new rail station a city allows ten-story buildings with stores below and homes above. Farther away the limit is three stories. What is the city trying to do?",
    "Put many people within walking distance of public transportation", "This is transit-oriented development. Dense building near stations gives the trains riders and gives people a way to live without a car.",
    ("Keep homes as far as possible from the noise of the trains", "The tallest buildings with the most homes stand beside the stations."), ("Spread the population evenly over the whole of the city", "It concentrates people near the stations."),
    ("Protect the views of people who live beside the stations", "The tallest buildings go up there."), ("Lower the price of land around the stations", "Permission to build ten stories makes that land more valuable."))

one("new-town-critics", "hard", U, APP, "A New Urbanist development has front porches, corner stores and a train station. Ten years on, a study finds that its homes cost 40% more than those nearby and that nine out of ten residents belong to one ethnic group in a city where no group has a majority. Which criticism does the study support?",
    "A walkable design can still lead to segregation by price", "No law keeps anyone out, but prices do. Critics call this de facto segregation. Rules that set aside some homes at lower prices are one answer.",
    ("A walkable design makes people use their cars more often", "The study does not deal with driving, and there is a station."), ("A walkable design wastes more farmland than a suburb of large lots", "Such designs are denser, so they use less land."),
    ("A walkable design has no buyers, because people want large yards", "High prices suggest that many people want to live there."), ("A walkable design works only where the law separates ethnic groups", "The study does not mention such a law, and such laws are not needed for this result."))

one("thirty-eight-towns", "medium", U, APP, "A metropolitan area is made up of 38 towns, and each has its own bus company, police force and building rules. Which problem is most likely?",
    "No one can plan transportation or housing for the region as a whole", "This is the fragmentation of government. Traffic, pollution and housing costs cross town lines, but no single body can deal with them.",
    ("The central government controls every detail of local life", "Power here is split among 38 towns."), ("The towns cannot collect taxes, because they are too small", "The story does not say so. Small towns do collect taxes."),
    ("The region has too few police officers to patrol its streets", "It has 38 police forces. The difficulty is to make them work together."), ("The towns must merge into one large city whenever one of them grows past the others", "They may cooperate or merge, but nothing forces them to."))

one("one-in-eight", "easy", U, APP, "A city rules that in every new building with more than 40 apartments, one in eight must be rented at a price that a family with a low income can pay. What is this policy called?",
    "Inclusionary zoning", "It includes homes for people with lower incomes in new private buildings, so that the district does not become a place for the rich alone.",
    ("Blockbusting", "That is a way of frightening owners into selling cheaply."), ("Redlining", "That is the refusal of loans in certain districts."),
    ("An urban growth boundary", "That limits how far a city may spread."), ("Suburbanization", "That is the movement of people to the outskirts."))

one("renewal-1960", "medium", U, APP, "In 1960 a city cleared 14 blocks of old housing and built a concert hall, offices and a highway. Its center gained visitors and tax income. About 9,000 people had to move, and most got no help. Which statement judges this urban renewal fairly?",
    "It improved the center but put much of the cost on poor residents", "Renewal can bring new buildings, jobs and income. It has also broken up communities, often those of poor or minority residents.",
    ("It failed, because no one came to the center after it was rebuilt", "Visitors and tax income rose."), ("It succeeded, because every resident was given a better home", "Most of the 9,000 got no help."),
    ("It was gentrification, because richer families bought the old houses", "The old houses were torn down."), ("It had no effect on the city, because only 14 blocks were changed", "Thousands moved, and the center changed for good."))

one("old-gasworks", "easy", U, APP, "A city removes poisoned soil from the site of an old gasworks and builds a park and 200 homes there. What was the site before the work began?",
    "A brownfield", "A brownfield is former industrial or commercial land that may be polluted. Reusing it saves open land at the edge of the city.",
    ("A greenbelt", "That is protected open land around a city."), ("An exurb", "That is a thinly built area beyond the suburbs."),
    ("A floodplain", "That is low land beside a river."), ("A suburb", "That is a residential area at the edge of a city."))

one("footprint-tower", "hard", U, APP, "People in a dense, rich city drive little and live in small apartments. Yet the land and water needed to supply the city and absorb its waste cover an area 200 times as large as the city. Which conclusion follows?",
    "A compact city can still have a large ecological footprint", "A footprint counts what people consume wherever it comes from. Compact building saves land and fuel, but food, goods and energy still come from elsewhere.",
    ("A compact city uses no land beyond its own borders", "It needs an area 200 times its size."), ("A compact city must have a larger footprint than one that sprawls", "Nothing here compares the two. Sprawl adds more driving and larger homes."),
    ("The people of the city should move to houses with large yards", "That would add driving and land use."), ("The city's footprint depends only on how many people live there", "It depends on how much they consume as well."))

one("commute-table", "medium", U, DATA, "Which conclusion do the figures support?",
    "The farther out a zone lies, the more of its people depend on cars", "Density falls from 95 to 12 people per hectare, and the share who drive rises from 24% to 93%. Where homes are far apart, buses find too few riders.",
    ("The densest zone has the longest trips to work", "Its average trip is 19 minutes, the shortest."), ("People in the outer zone drive because their trips to work are shorter than others", "Their trips are the longest, at 47 minutes."),
    ("Density has no link with the way people travel to work", "The two change together from zone to zone."), ("More people live in the outer zone than in the inner one", "The table gives density, not the number of people."),
    source=table("Three zones of one city: people per hectare, workers who drive (%) and average trip to work (minutes)", ["Zone", "Density", "Drive", "Trip"], [["Inner", 95, "24%", 19], ["Middle", 41, "66%", 31], ["Outer", 12, "93%", 47]]))

# =================================================================== Unit 7: Industry and Development

three("mill-valley", "easy",
      text("Why the mills came to Calderbrook", "In 1770 Calderbrook had sheep, a stream and ninety people. The stream fell fast enough to turn a wheel, and in 1781 a wheel was turning a cotton mill. When steam engines came, the owners did not have to move, because there was coal in the next valley and a canal to bring it.\n\n"
           "The cotton came from farther off, at first from the Caribbean and later from the United States and India. By 1840 eleven thousand people lived in Calderbrook. Most of them had grown up on farms. The three families that owned the mills lived on the hill, above the smoke.", "An invented English town. " + WRITTEN),
      (I, APP, "Which natural resources drew industry to Calderbrook?",
       "Falling water and coal", "The stream turned the first wheel, and coal from the next valley fed the later steam engines. Britain had both, and that is one reason why industry began there.",
       ("Cotton and good soil", "The cotton came from overseas."), ("Wool and iron ore", "There were sheep, but the mills spun cotton, and no iron is mentioned."),
       ("Timber and gold", "Neither is mentioned."), ("Oil and natural gas", "These came into wide use much later.")),
      (I, APP, "What does the second paragraph show about industry and the wider world?",
       "Factories needed raw materials from overseas, often from colonies", "The search for raw materials and for markets was one of the forces behind colonialism and imperialism.",
       ("Factories used only what could be grown or dug near the town", "The coal was near, but the cotton was not."), ("Factories bought their cotton from the farms on which their workers grew up", "The workers came from English farms, and the cotton from other continents."),
       ("Factories brought industry to India and the Caribbean at the same time", "Those places supplied raw cotton. The mills stood in England."), ("Factories ended trade between Britain and other continents", "Trade grew: cotton came in and cloth went out.")),
      (I, APP, "How did industry change society in Calderbrook?",
       "It drew farm families into wage work and set owners apart from workers", "The town grew from ninety to eleven thousand people. A class of factory workers and a class of owners took shape, and they lived in different places.",
       ("It sent people back to the land, since the mills needed few hands", "Eleven thousand people came to live there."), ("It made all the families equal, since everyone worked in the mills", "Three families owned the mills and lived above the smoke."),
       ("It emptied the town, since work moved to the next valley", "Coal came from the next valley. The town grew."), ("It kept the way of life of 1770, since the stream still ran", "Almost everything else had changed.")))

three("two-countries-hdi", "hard",
      table("Two invented countries", ["", "Peral", "Quill"], [["Income per person", "$58,000", "$19,000"], ["Life expectancy", 71, 80], ["Years of school", 7.9, 12.4], ["Income of richest 10%", "52%", "24%"]]),
      (D, DATA, "On the Human Development Index, Quill ranks above Peral. How is that possible?",
       "The index also counts health and schooling, in which Quill is ahead", "The Human Development Index combines life expectancy, education and income. Peral is ahead in income only.",
       ("The index leaves out income, in which Peral is ahead", "Income is one of its three parts."), ("The index counts only the income of the poorest families", "It uses the average income of the country."),
       ("The index ranks countries by the size of their population and their economy", "It measures health, education and income."), ("The index must be wrong, since richer countries always rank higher", "Income is only a part of development.")),
      (D, APP, "Why is income per person a poor guide to how most people live in Peral?",
       "The richest tenth of the people receive more than half of the income", "An average says nothing about how income is shared. If one tenth gets 52%, most people earn far less than $58,000.",
       ("The average leaves out the richest tenth of the people", "It includes them. That is why it is so high."), ("People in Peral live longer than people in Quill", "They live nine years less, and that says nothing about how income is shared."),
       ("Income per person counts only the income from what is sold to other countries", "It counts income from all work and property."), ("Peral has more people, so its income is divided among more of them", "Income per person already allows for the number of people.")),
      (D, APP, "Half of the workers in Quill are street vendors, day laborers and family farmers who keep no accounts. How does this affect the figure for its income?",
       "The true income is probably higher than the table shows", "Work in the informal economy is hard to count, so official figures for GDP and income tend to be too low where it is large.",
       ("The true income is probably lower than the table shows", "Work that is left out makes the official figure too small, not too large."), ("The figure is exact, since informal work produces nothing of value", "The food, goods and services are real, though they are not recorded."),
       ("The figure cannot be compared with that of any other country", "It can be compared with care. All such figures have limits."), ("The figure is too high, since vendors pay more tax than others", "Most of them pay no tax on what they sell.")))

three("loan-group", "medium",
      text("The Tuesday group", "Every Tuesday twenty women meet under the mango tree in Banfora Road. Each has borrowed about $150. No one was asked for property as security. If one cannot pay, the others cover her share that week.\n\n"
           "Awa Traoré bought a freezer with her first loan and sells cold juice to students. Two of her daughters are now in secondary school. Mariam Sana bought cloth. The market already had eight cloth sellers, and she is still paying back what she lost. “The loan was small,” she says. “The debt is not.”", "Invented people. " + WRITTEN),
      (D, APP, "What makes this lending possible for women without property?",
       "The group's promise takes the place of security for the loan", "Ordinary banks ask for property that they can take if a loan is not repaid. In microfinance, trust and pressure within the group do that work.",
       ("The government repays the loans of all the women who fail", "The other members cover a missed payment."), ("The loans are gifts that never have to be repaid", "Mariam is still paying hers back."),
       ("The bank takes the women's houses and shops if they cannot pay", "No one was asked for property."), ("The women all sell the same product at a fixed price", "One sells juice and another cloth.")),
      (D, APP, "Which effect of Awa's loan do supporters of microfinance hope for?",
       "Her income lets her daughters stay in school longer", "Supporters expect that money in the hands of women goes into health and education, and so improves the standard of living over time.",
       ("Her business puts the other women of the group out of work", "They sell other things, and the group shares its risk."), ("Her loan makes her leave the village for a job in the city", "She runs a business where she lives."),
       ("Her freezer lets the bank lend to large companies instead", "Such lending is meant for people whom large lenders ignore."), ("Her daughters leave school to work beside her", "They are in secondary school.")),
      (D, APP, "Which limit of microfinance does Mariam's story show?",
       "A loan helps only if there are customers for what is sold", "Credit removes one barrier. It does not create a market, and a business that fails leaves a debt behind.",
       ("A loan is given only to women who already own a shop", "The women had no property to offer."), ("A loan of $150 is too small to buy anything of use", "Awa bought a freezer and built a business on it."),
       ("A loan is of no use to women who have young children to look after", "Awa has daughters, and her loan helped them."), ("A loan from a group never has to be paid back", "She is still paying hers back.")))

three("four-economists", "hard",
      text("Four views of Tamar", "Tamar exports copper and imports machines. After sixty years of independence, its income per person has hardly risen.\n\n**Speaker 1.** “It has not yet saved and invested enough. When it builds its own industry, it will take off as others did.”\n\n**Speaker 2.** “Its poverty and the wealth of its customers are two sides of one trade. The rules were set to keep it that way.”\n\n"
           "**Speaker 3.** “Look at the whole system. Tamar is in the periphery. Some countries have moved from there to the middle, but the core still takes the largest share.”\n\n**Speaker 4.** “The trouble is copper. When its price falls by a third, so does everything else.”", "An invented country. " + WRITTEN),
      (D, APP, "Which speaker's view is closest to Rostow's stages of economic growth?",
       "Speaker 1", "Rostow saw one path for all countries, from a traditional society through a take-off to mass consumption. The cause of poverty lies inside the country: too little saving and investment.",
       ("Speaker 2", "That is dependency theory: poor countries are kept poor by unequal trade."), ("Speaker 3", "That is Wallerstein's world-systems theory, with its core, semiperiphery and periphery."),
       ("Speaker 4", "That is an argument about dependence on one commodity."), ("Speakers 2 and 3 together", "Both look for the cause outside the country, in the world economy.")),
      (D, APP, "Which fact about Tamar would be hardest for Speaker 1 to explain?",
       "It has invested heavily in industry for decades and is still poor", "Rostow expected heavy investment to lead to steady growth. A country that has invested and not taken off speaks against a single path for all.",
       ("It had a traditional farming society before independence", "That is Rostow's first stage."), ("Its people have saved very little in all of the sixty years", "That is exactly the reason that Speaker 1 gives."),
       ("Its neighbor built factories with foreign loans and now has a much higher income", "That fits the idea of a take-off."), ("Its government has only recently begun to build roads and ports", "That fits the stage of preparing for take-off.")),
      (D, CMP, "On which point do Speakers 2 and 3 agree, against Speaker 1?",
       "Tamar's poverty cannot be understood by looking at Tamar alone", "Dependency theory and world-systems theory both see development as part of a system. What happens in one country depends on its ties with others.",
       ("Tamar will grow rich if it follows the example of older industrial countries", "That is the view of Speaker 1."), ("Tamar can never change its place in the world economy", "Speaker 3 says that some countries have moved up."),
       ("Tamar is poor because of its climate and the character of its people", "None of the speakers says so."), ("Tamar should export more copper, because trade helps both sides equally", "Both think that the trade is unequal.")))

three("port-zone", "medium",
      text("Shirts from the zone", "The shirts are drawn on a screen in Milan and sewn in a fenced zone beside the port of San Telmo. Cloth and buttons come in without duty, and the shirts go out the same way. The zone has its own power plant, 60 factories and 41,000 workers, most of them young women from the countryside. They earn more than they could at home and about a tenth of what a sewing worker earns in Italy.\n\n"
           "The factories keep no stock. A truck brings the zippers on the morning when they are needed. In March, when a ship was stuck for six days, 9,000 people were sent home.", "San Telmo is invented. " + WRITTEN),
      (I, APP, "What kind of place is the zone at San Telmo?",
       "An export-processing zone", "Materials enter without duty, are worked up by low-wage labor, and leave again as exports. Governments set up such zones to attract foreign firms.",
       ("A free-market city-state", "It is a fenced area beside a port, not a state."), ("A central business district", "That is the commercial core of a city, with offices and stores."),
       ("A growth boundary", "That limits where a city may build."), ("A commodity-dependent region", "It sews shirts. It does not live by one raw material.")),
      (I, APP, "Design is done in Milan and sewing in San Telmo. What is this pattern called?",
       "The international division of labor", "Firms split their work among countries. Tasks that need research and design tend to stay in the core, and tasks that need many low-paid hands move to newly industrializing countries.",
       ("The demographic transition", "That is about birth and death rates."), ("The multiplier effect", "That is the extra work that new jobs bring to an area."),
       ("Deindustrialization in San Telmo", "Factories have come to San Telmo. It is older industrial regions that lost them."), ("Subsistence production", "The shirts are made for export.")),
      (I, APP, "What does the week in March show about the way the factories work?",
       "Just-in-time delivery saves the cost of storage but makes delays dangerous", "Without stock, money and space are not tied up. But one late ship stops the line. Flexible production of this kind is typical of the post-Fordist economy.",
       ("Economies of scale make a factory safe from any delay", "All of the factories stood still, large and small."), ("Workers were sent home because machines had taken their place", "They were sent home because the materials did not come."),
       ("Trade without duty makes goods arrive later than before", "The delay came from a ship, not from the lack of a duty."), ("Factories near a port have no need to plan their deliveries", "They depend on their deliveries more than others do.")))

three("forest-choice", "medium",
      table("Two plans for the Ibo forest (invented)", ["", "Mine", "Lodges"], [["Jobs, first 10 years", 1400, 310], ["Jobs after 30 years", 0, 420], ["Profit kept nearby", "8%", "55%"], ["Forest left after 30 years", "20%", "94%"]]),
      (D, DATA, "In which way is the mine the better plan?",
       "It gives more people work in the first ten years", "The mine offers 1,400 jobs at the start, against 310. After thirty years it offers none.",
       ("It keeps more of the profit in the area", "It keeps 8%, against 55%."), ("It gives more people work after thirty years", "By then it has no jobs left."),
       ("It leaves more of the forest standing", "It leaves 20%, against 94%."), ("It is better in every row of the table", "It leads only in the first row.")),
      (D, APP, "The lodges are run by villages and take small groups to see the forest and its animals. Which term fits this plan?",
       "Ecotourism", "Ecotourism depends on a natural environment, helps to protect it and gives work to the people who live there.",
       ("Mass tourism", "That brings large numbers of visitors, often to resorts owned by outside firms."), ("Commodity dependence", "That is reliance on the export of raw materials, as the mine might bring."),
       ("Deindustrialization", "That is the loss of factories."), ("Import substitution", "That is making at home the goods that a country used to buy abroad.")),
      (D, APP, "Which reason for choosing the lodges rests on the idea of sustainable development?",
       "The forest that earns money today will still be there for the next generation", "Sustainable development meets present needs without making it harder for later generations to meet theirs.",
       ("The lodges bring in more money in the first year than the mine does", "The table does not say so, and the idea is about the long run."), ("The lodges can be built and closed again within ten years", "That is about speed, not about what is left for later."),
       ("The mine would need workers with more schooling than the lodges", "That is about skills, not about what is left for later."), ("The mine would sell its metal to several countries at once, so it does not depend on one buyer", "That is about markets, not about what is left for later.")))

one("hospital-director", "easy", I, DEF, "In which sector of the economy do the heads of large companies, universities and governments work, whose decisions affect many others?",
    "Quinary", "The quinary sector is the part of the economy made up of the highest level of decision making. It is often treated as the top of the quaternary sector.",
    ("Primary", "That is the extraction of raw materials: farming, fishing, mining."), ("Secondary", "That is manufacturing."),
    ("Tertiary", "That is services such as stores, transportation and banking."), ("Informal", "That is work which is not recorded or taxed. It is not a level of the economy in this sense."))

one("container-port", "medium", I, APP, "In 1955 it took a hundred dockworkers several days to unload a ship, sack by sack and crate by crate. Today a few crane operators lift its containers onto trucks in a day. Which effect on world industry followed?",
    "Factories could move far from their customers, since shipping cost so little", "When the cost of moving goods between ship, train and truck fell, low wages far away came to matter more than nearness to the market.",
    ("Factories moved closer to their customers, since shipping cost more", "Shipping became much cheaper."), ("Ports hired far more dockworkers than before to load the containers onto trucks and trains", "They needed far fewer."),
    ("Most goods began to be sent by air, since ships had become too slow", "Containers made sea transport faster and cheaper, and most goods go by sea."), ("Countries stopped trading, since each could make its own goods at home", "Trade between countries grew."))

one("call-center", "medium", I, APP, "Firms in London and New York send their customer calls to offices in a country where many people speak English and wages are lower. What does this show about services?",
    "Some service jobs can move abroad once distance hardly affects their cost", "Manufacturing moved first. With cheap communication, services that need no face-to-face contact can move as well.",
    ("Service jobs always stay in the city where the customers live", "The callers are on another continent."), ("Services belong to the secondary sector once a firm has moved them to another country", "They remain services wherever they are done."),
    ("Countries of the periphery have no workers in the tertiary sector", "Here is an example of such work."), ("Firms move abroad only in order to be close to raw materials", "Phone calls need no raw materials."))

one("steel-tariff", "medium", I, APP, "A country puts a 25% tax on imported steel. Who is most likely to gain and who to lose inside the country?",
    "Its steelmakers gain, and its carmakers, who buy steel, lose", "A tariff raises the price of imports, so home producers face less competition. Firms and people who use the product pay more.",
    ("Its carmakers gain, and its steelmakers lose", "It is the other way around: steel becomes more expensive."), ("Everyone gains, since the tax is paid by foreigners only", "Buyers at home pay higher prices."),
    ("No one gains or loses, since the price of steel is set abroad", "The tax raises the price inside the country."), ("Its steelmakers lose, since they must pay the tax as well", "The tax is on imports only."))

one("oil-meeting", "easy", I, APP, "Ministers from several oil-exporting countries meet to agree on how much oil each will produce. To which organization do they most likely belong?",
    "OPEC", "The Organization of the Petroleum Exporting Countries was set up so that its members could influence the price of oil by coordinating what they produce.",
    ("Mercosur", "That is a trade bloc in South America."), ("The World Trade Organization", "It sets rules for trade among most of the world's countries."),
    ("The International Monetary Fund", "It lends to governments in financial trouble."), ("The European Union", "That is a union of European states with a single market."))

one("mercosur-tariff", "hard", I, APP, "Brazil and Argentina belong to Mercosur. Which trade is the bloc meant to make easier?",
    "The sale of Argentine wheat in Brazil", "A trade bloc lowers barriers between its members and sets common rules toward others. Trade inside the bloc therefore tends to grow.",
    ("The sale of Canadian wheat in Brazil", "Canada is not a member, so its goods face the bloc's common tariff."), ("The sale of Brazilian soybeans within Brazil", "Trade inside one country needs no trade bloc."),
    ("The movement of factories from Brazil to China", "The bloc is about trade among its members."), ("The setting of a world price for oil", "That is closer to the aim of OPEC."))

one("imf-terms", "hard", D, APP, "A country cannot pay its foreign debts. The International Monetary Fund lends it money on condition that it cuts spending, sells state companies and lowers its tariffs. What would a critic of these conditions say?",
    "They limit the country's own choices and fall hardest on the poor", "Such reforms, often called neoliberal, are meant to restore growth. Critics answer that cuts to clinics, schools and food subsidies hurt those who have the least.",
    ("They cut the country off from trade with the rest of the world", "Lower tariffs open it to more trade."), ("They make the government larger and more costly than before", "They call for lower spending and fewer state companies."),
    ("They forbid foreign companies to invest in the country", "The sale of state companies often brings in foreign investors."), ("They cancel the debt, so the country has no reason to reform", "The Fund lends money. The debt remains."))

one("growth-pole", "hard", I, APP, "A government puts a large car plant in a poor region, hoping that suppliers, training schools and stores will follow. Which idea is it relying on?",
    "A growth pole, from which development spreads to the area around it", "A leading industry attracts related firms and creates a multiplier effect. The plan can fail if suppliers and profits stay elsewhere.",
    ("A choke point, where the movement of goods can be stopped", "That is a narrow passage on a trade route."), ("A primate city, which is far larger than the next city in rank", "A car plant does not make a primate city."),
    ("Deindustrialization, in which factories leave an old region for places with lower wages", "This is the arrival of a factory."), ("Distance decay, by which contact weakens with distance", "That describes how contact falls off. It is not a plan for growth."))

one("small-batches", "medium", I, CMP, "A plant of the 1950s made 800,000 identical cars a year on one long line. A plant today makes 30 models to order, buys most parts from other firms and moves its workers from task to task. How do geographers describe the change?",
    "From Fordist to post-Fordist production", "Fordism is mass production of standard goods in one large plant. Post-Fordism is flexible: smaller batches, outside suppliers and workers with several skills.",
    ("From the primary to the secondary sector", "Both plants manufacture cars."), ("From a bulk-reducing to a bulk-gaining industry", "Cars gain bulk in both cases."),
    ("From comparative to absolute advantage", "The change is in how work is organized, not in the basis of trade."), ("From formal to informal employment", "Nothing says that the workers are unrecorded."))

one("two-bakeries", "medium", I, CMP, "Firm X builds one huge bakery, which makes each loaf cheaper. Firm Y builds a small bakery beside a flour mill, a packaging plant and a trucking company that also serve its rivals. Which terms describe their advantages?",
    "Firm X has economies of scale, and Firm Y gains from agglomeration", "Economies of scale come from the size of one firm's own output. Agglomeration brings savings from being close to other firms.",
    ("Firm X gains from agglomeration, and Firm Y has economies of scale", "It is the other way around."), ("Both have a comparative advantage, since both can export bread", "That is about opportunity costs between countries."),
    ("Firm X is a bulk-reducing industry, and Firm Y is a bulk-gaining one", "Both bake bread, so their products change weight in the same way."), ("Both have outsourced their work to a special economic zone", "Neither has done so."))

one("sdg-bus", "easy", D, APP, "The United Nations adopted 17 Sustainable Development Goals in 2015. Which project would help a city to meet them?",
    "Clean buses that link poor districts with jobs", "The goals join economic, social and environmental aims. Affordable, low-pollution transportation serves all three.",
    ("A new coal plant beside a crowded district", "It would supply power but add to pollution and harm health."), ("A law that closes schools to girls over twelve", "Education and gender equality are among the goals."),
    ("A golf course on the last wetland near the city", "It would destroy a habitat and serve few people."), ("A tax cut for the owners of large private cars", "It would add to traffic and pollution."))

one("factory-river", "hard", D, APP, "A country lets factories release waste into its rivers, because it wants to grow quickly and clean up later. Which argument for sustainable development answers this plan best?",
    "Some damage, such as lost species or poisoned wells, cannot be undone later", "The plan assumes that a richer country can buy back what it has lost. Where harm is permanent or very costly, prevention is cheaper than repair.",
    ("Growth is always harmful, so the country should close its factories", "Sustainable development seeks growth that can last. It does not reject growth."), ("Pollution stops at the border, so only one country has to deal with it", "Rivers carry waste into other countries."),
    ("Factories always earn more in the end when the law makes them pay for clean technology", "Clean technology often costs a firm more, at least at first."), ("Only rich countries need clean rivers, since poor ones use wells", "Everyone needs clean water, and dirty rivers seep into wells."))

one("literacy-gap", "medium", D, DATA, "Which conclusion do the figures support best?",
    "Oil income has not reached the schools and clinics of Country B", "Country B earns three times as much per person as Country A, but fewer of its adults can read and more of its infants die. Social measures can tell a different story from income.",
    ("Country A is more developed than Country B by every measure", "Country B has the higher income."), ("Country B's income is too low to pay for schools and clinics", "It is three times that of Country A."),
    ("Income alone shows which country is healthier", "The richer country has more infant deaths."), ("Country A earns more from oil than Country B does", "The caption says that it is Country B that exports oil."),
    source=table("Two countries, of which only Country B exports oil", ["", "A", "B"], [["Income per person", "$7,000", "$21,000"], ["Adults who can read", "94%", "71%"], ["Infant deaths per 1,000", 11, 34]]))

one("wage-gap-jobs", "medium", D, APP, "In a country where half of all workers are women, women earn 22% less than men on average. Most nurses and child-care workers are women, and most engineers and managers are men. What does this suggest?",
    "Equal numbers at work do not mean equal pay or equal opportunity", "Women are in the workforce, but many are in lower-paid occupations, and fewer reach the top. Counting workers alone would hide this.",
    ("Women earn less because fewer of them than men have jobs", "Half of all workers are women."), ("The gap will close as soon as more women begin to work", "They are already half of the workforce."),
    ("Men and women are paid the same, since both work full time", "Women earn 22% less on average."), ("Development has given women the same opportunities at work and in politics as men", "The occupations are still divided, and so is the pay."))

# =================================================================== a second round for the thinnest topics

one("dikes-or-boats", "medium", T, APP, "Two peoples live on the same kind of low, flooded coast. One built dikes and drained the land for cattle. The other raised its houses on stilts and lives from fishing. Which view does this comparison support?",
    "Possibilism, since the same environment allowed different ways of life", "If the environment alone decided, the two coasts would look alike. Culture, technology and choice made the difference.",
    ("Environmental determinism, since both peoples had to deal with floods", "Both met the same limit, but they answered it differently. Determinism would expect the same result."), ("Malthusian theory, since low coasts cannot feed a large population", "Nothing is said about the size of the population or a lack of food."),
    ("Distance decay, since the two coasts are far apart and have no contact", "The question is how nature and culture relate, not how contact weakens."), ("Cultural relativism, since neither people judges the other's customs", "That is an attitude toward other cultures. The comparison is about how people use land."))

one("forest-harvest", "easy", T, APP, "A village cuts only as many trees each year as grow back in a year. Which term describes this use of a natural resource?",
    "Sustainable", "What is taken is replaced, so the same use can go on for later generations.",
    ("Extensive", "That describes farming with little labor or capital for each hectare."), ("Nonrenewable", "That describes resources such as coal, which are not replaced in a human lifetime."),
    ("Perceptual", "That describes a region that exists in people's minds."), ("Stimulus", "That is a kind of diffusion."))

one("scale-by-rows", "easy", T, DATA, "At which scale of analysis are the data grouped?",
    "National", "Each row is a whole country. The table cannot show differences between regions or cities inside them.",
    ("Local", "Then each row would be a city, a county or a neighborhood."), ("Regional", "Then each row would be a group of countries or a part of a country."),
    ("Global", "Then there would be one figure for the whole world."), ("Personal", "Then each row would be a single person."),
    source=table("Share of people who live in cities (%)", ["", "1980", "2020"], [["Country A", 21, 38], ["Country B", 44, 71], ["Country C", 76, 84]]))

one("map-by-state", "medium", T, APP, "A map colored by state shows that most of a country votes for the Blue Party. A map colored by county shows blue cities in a sea of red. Both use the same votes. What explains the difference?",
    "The states' totals hide the split between city and countryside", "Grouping the same data in smaller areas brings out a pattern that the larger areas average away. Neither map is wrong.",
    ("One of the two maps must have used votes from another year", "Both use the same votes. Only the units differ."), ("The map by county is more accurate, since red covers more land", "Land does not vote. The areas in red may have few people."),
    ("The map by state has a larger map scale than the map by county", "The difference lies in how the data are grouped, not in the scale of the drawing."), ("People in cities changed their votes after the first map was made", "Nothing says so. The votes are the same."))

one("rich-country-poor-county", "hard", T, APP, "At the national scale, countries with higher incomes have lower birth rates. A student concludes that in any town the richer families must have fewer children than the poorer ones. What is wrong with this reasoning?",
    "A pattern among countries need not hold among families in one town", "What is true at one scale of analysis may not be true at another. To know about families, the student needs data on families.",
    ("Birth rates cannot be compared from one country to the next", "They can. A rate per 1,000 people is made for such comparisons."), ("Countries with higher incomes in fact have higher birth rates", "The pattern stated for countries is a real one."),
    ("Families in a town all have about the same income and size", "They differ. The student has no data about how."), ("Data for countries are always less exact than data for towns", "The trouble is the change of scale, not the quality of the figures."))

one("rice-both-ways", "medium", A, APP, "Farming began on its own in the Fertile Crescent, in the Indus Valley, in Southeast Asia and in Central America. What did these places have in common?",
    "Wild plants that could be tamed, in a climate where they grew well", "Each hearth had its own useful wild plants, such as wheat in one and maize in another. People there learned to plant them, and the idea and the seeds spread outward.",
    ("Contact with one another, through which farming was passed on", "They began on their own. The hearths in the Americas had no contact with the others."), ("The same wild grasses, from which all of the world's crops descend", "Each hearth tamed different plants."),
    ("Large cities, whose people needed a steady supply of food", "Cities came after farming, not before it."), ("Iron plows, without which the first fields could not be worked", "Iron came thousands of years later."))

one("tomato-sauce", "easy", A, APP, "Tomatoes come from the Americas, and coffee from Africa. Today tomatoes are at the heart of Italian cooking, and Brazil grows more coffee than any other country. What do these facts show?",
    "Crops can become important far from the place where they were first grown", "Trade, migration and colonial rule carried plants to new lands with a suitable climate, where they became part of the local economy and culture.",
    ("Crops grow best in the place where they were first grown", "Coffee and tomatoes both did well far from home."), ("Countries grow only the crops that their own ancestors tamed", "Neither Italy nor Brazil did."),
    ("Crops spread only when the people who tamed them move away", "Traders and colonists carried them as well."), ("Cooking is the one part of culture that does not change over time", "Italian cooking changed when the tomato arrived."))

one("clover-field", "medium", A, APP, "In 1700 an English farmer left a third of his land bare each year to rest it. His grandson plants clover there, which feeds cattle and returns nitrogen to the soil. To which change does this belong?",
    "The second agricultural revolution", "New crop rotations replaced the bare fallow. The same land gave more food, more fodder and more manure.",
    ("The first agricultural revolution", "That was the first taming of plants and animals, thousands of years before."), ("The Green Revolution", "That spread high-yield seeds and chemical fertilizer in the twentieth century."),
    ("The Columbian Exchange", "That moved plants and animals across the Atlantic. Clover was an Old World plant."), ("The demographic transition", "That is a change in birth and death rates."))

one("fewer-farmers", "easy", A, APP, "Between 1750 and 1850 English farms produced much more food with a smaller share of the country's workers. Which result was most important for the growth of industry?",
    "People who were no longer needed on farms could work in factories", "Better harvests fed the growing towns, and farm workers without work went there to find it.",
    ("Factories had to close in summer so that workers could help with the harvest", "Farms needed fewer hands than before."), ("Food became so expensive that people had to grow their own in the towns", "More food tends to make it cheaper."),
    ("Farmers bought up the factories in order to turn them into barns", "Nothing of the kind happened on a large scale."), ("Families stayed on the land, because farm wages were higher than any other", "Many left the land for the towns."))

one("diet-and-death", "hard", A, APP, "Death rates in northwestern Europe began to fall in the 1700s, before doctors could cure most diseases. How do geographers link this fall to changes in farming?",
    "More regular harvests and better diets left people stronger", "Well-fed people resist infection better, and fewer die in years of bad harvest. The early part of the demographic transition owes much to food.",
    ("Farmers began to move to towns, where the air and water were cleaner", "Early industrial towns were crowded and dirty."), ("Farms began to use chemicals that killed the germs in people's food", "Such chemicals came much later."),
    ("Families began to have fewer children, so there were fewer deaths", "Birth rates fell later than death rates."), ("Machines did all of the farm work, so people no longer caught diseases", "Most work was still done by hand and with animals."))

one("seed-and-plow", "medium", A, APP, "In a dry farming region, women save seed, plant and weed. The government's advisers speak only with the men, who own the land. A new kind of millet is offered, and few fields are planted with it. Which explanation is best?",
    "The advisers left out the people who choose and plant the seed", "Programs that overlook who does the work often fail. Knowing the roles of women in farming is part of understanding a farming system.",
    ("Women in the region refuse any change to their customs", "No one asked them, so the case does not show that."), ("Men in the region cannot understand what the advisers say", "The advisers spoke with them. The men do not do the planting."),
    ("Millet cannot be grown in a dry region without irrigation", "Millet is a crop of dry lands."), ("The new seed was too expensive for anyone but large companies", "The story says nothing about its price."))

one("market-women", "medium", A, APP, "In one West African town women run most of the food stalls, set the prices and hire the trucks that bring yams from the villages. What does this add to the usual picture of women in agriculture?",
    "Women also take part in the distribution and sale of food", "Women's roles run through the whole food system, from planting and processing to trade. They vary from place to place.",
    ("Women take part in farming only as unpaid workers in the fields", "These women run businesses."), ("Women own most of the farmland in the villages near the town", "The case is about stalls and trucks, not about land."),
    ("Women's work in food is the same in every part of the world", "It varies a great deal."), ("Women trade only goods that are made for export", "They sell yams to the people of the town."))

one("combine-crew", "hard", A, APP, "In 1950 most families of a wheat district worked their own farms, and women made up 40% of the farm labor. By 2010 a few companies farmed the land with combines, and women made up 15%. What best explains the change?",
    "Machines replaced family labor, and most of the paid jobs went to men", "The role of women depends on the kind of production. When family farms give way to large commercial ones, fewer hands are needed, and custom and hiring often favor men.",
    ("Women moved into farm management, which is not counted as farm labor", "Nothing in the story shows that. A few companies run the farms."), ("Wheat needs more labor than other crops, which suits larger families", "With combines it needs very little labor."),
    ("Women's share fell because the number of women in the country fell", "The story is about farm work, not about the population."), ("The law gave every family more land, so women no longer had to work", "The land passed to a few companies."))

one("market-crossing", "easy", U, APP, "Two caravan routes met at a spring in a dry plain. Merchants built inns there, then a wall, and in time a city. Which factors explain where the city grew?",
    "Its site beside water and its situation at a crossing of routes", "The spring is part of the site, the physical place. The crossing is part of the situation, the links with other places.",
    ("Its situation beside water and its site at a crossing of routes", "The two terms are the wrong way around."), ("Its size beside the towns of the plain and its rank among them", "There was no city there to have a size or a rank."),
    ("Its distance from the sea and its height above the plain", "Neither is mentioned."), ("Its government and the laws that it made for merchants", "They came after the inns and the wall."))

one("steam-streetcar-car", "hard", U, DATA, "Which statement about the growth of this city does the table support?",
    "Each new form of transport let people live farther from the center", "At about an hour's travel, people can live 3 miles away on foot, 10 by streetcar and 30 by car. The edge of the city moved outward each time.",
    ("Each new form of transport brought people closer to the center", "The edge moved from 3 to 30 miles."), ("The city grew outward only after the arrival of the automobile", "It had grown from 3 to 10 miles before that."),
    ("The city's population grew ten times as large as it had been", "The table gives distance, not population."), ("Travel to the center took longer after each change", "The time stayed close to an hour."),
    source=table("One invented U.S. city: main way to travel, distance from the center to the edge (miles), and time for that trip (minutes)", ["", "Edge", "Time"], [["On foot, 1870", 3, 60], ["Streetcar, 1910", 10, 55], ["Automobile, 1980", 30, 60]]))

one("law-firm-branches", "medium", U, APP, "One law firm has offices in 24 cities. Contracts from 19 of them are checked in Singapore before they are signed. What does Singapore's role in the firm show about world cities?",
    "They direct work that is carried out in many other places", "World cities house the people who make decisions and provide advanced services. Smaller centers depend on them.",
    ("They grow because factories need cheap land close to a port", "Checking contracts is a service. It needs skills and connections, not cheap land."), ("They have to be the capital of a large and populous country", "Singapore is a small state."),
    ("They deal mainly with firms and people of their own country", "The contracts come from 19 other cities."), ("They lose their importance as soon as work can be sent by computer", "The work is sent by computer, and it goes to Singapore."))

one("film-week", "easy", U, APP, "Fashion shows in Paris, stock prices set in New York and films financed in Los Angeles affect people on every continent. What do geographers call cities with this kind of reach?",
    "World cities", "World cities, or global cities, stand at the top of the urban hierarchy. Their influence comes from finance, business, media and culture.",
    ("Primate cities", "Those dominate one country. New York and Los Angeles are in the same one."), ("Edge cities", "Those are clusters of offices and stores on the fringe of a metropolitan area."),
    ("Boomburbs", "Those are large, fast-growing cities that are still suburban."), ("Colonial cities", "Those were built or rebuilt by a ruling power. That is not the source of this reach."))

one("cable-landing", "hard", U, APP, "Two cities in the same poor region each have 6 million people. One has an airport with flights to 60 countries, a stock exchange and the landing point of undersea cables. Which is most likely true of that city ten years later?",
    "It has drawn more foreign firms and links the region with the world", "Networks build on themselves. A city that is already well connected attracts the firms that need connections, and they bring still more.",
    ("It has fallen behind, because firms prefer cities with fewer links", "Firms that trade across borders look for good links."), ("It has stopped growing, because its links let people work from elsewhere", "Well-connected cities tend to draw people and jobs."),
    ("It has become the same as the other, because both began with 6 million", "Size was equal, but connections were not."), ("It has cut its ties with the region, because its trade is with other continents", "Such cities pass goods, money and news on to the region around them."))

one("bridge-east-bank", "medium", U, APP, "For fifty years a city's only bridges led to the west bank. In 2012 it opened a bridge and a train line to the east bank. By 2022 there were twice as many businesses on the east bank. What does this show?",
    "Where a city puts its infrastructure helps to decide where it develops", "Transport changes how easy a place is to reach. Firms and builders follow, so choices about bridges and rail lines shape a city for decades.",
    ("A city's businesses move only when land on one side becomes full", "Nothing says that the west bank was full. The change followed the bridge."), ("A city's growth depends on its climate and soil, not on what it builds", "Both banks have the same climate."),
    ("A city's center always moves toward the side with more people", "The bridge came first, and the businesses followed."), ("A city's trains matter only to people who have no car", "They mattered to the whole of the east bank."))

one("sewers-votes", "hard", U, APP, "A city mends pipes within a day in districts where many people vote, and after nine days in districts where few do. The pipes are of the same age. What does this suggest?",
    "Local politics can shape the quality of infrastructure", "Who has a voice in the city's decisions affects where money and repair crews go. Unequal services are often a political question as much as a technical one.",
    ("Older pipes always take longer to mend than newer ones", "The pipes are of the same age."), ("People who do not vote use less water than people who do", "Nothing in the story shows that, and use would not explain nine days."),
    ("Infrastructure breaks down more often where people vote", "The story is about the time that repairs take."), ("Repair crews cannot reach districts where few people vote", "The crews do come, only later."))

one("power-cuts", "easy", U, APP, "In a fast-growing city the electricity fails for several hours a day. Which effect on the city's economy is most likely?",
    "Factories buy their own generators or choose another city", "Reliable power, water and roads are part of what firms look for. Poor infrastructure raises their costs and slows development.",
    ("Firms move in, because power cuts keep wages high", "Power cuts add to costs and offer nothing to a firm."), ("Workers earn more, because they work only when there is light", "Shorter working hours mean less output."),
    ("The city stops growing at once, because no one can live there", "Many cities have grown in spite of poor services."), ("Nothing changes, because factories need only labor and land", "They need power as well."))

one("greenbelt-jump", "hard", U, APP, "A city is ringed by a greenbelt where nothing may be built. Its population keeps growing, and new housing appears in towns just beyond the belt, whose residents drive through it to work. Which conclusion is fair?",
    "The belt saved open land but moved some of the growth beyond it", "A greenbelt limits building in one ring. If the city does not also allow more homes inside, growth can jump over the belt and lengthen trips to work.",
    ("The belt stopped the growth of the city and of the towns around it", "The population keeps growing, and so do the towns."), ("The belt has failed, since houses have been built on the land inside it", "The new housing is beyond the belt, not on it."),
    ("The belt shortened trips to work, since people now live closer to jobs", "They drive through the belt, so their trips are longer."), ("The belt lowered the price of homes, since it made less land available", "Less land for building tends to raise prices."))

one("coal-and-canals", "medium", I, APP, "Early factories in Britain clustered near coalfields. By 1900 many new factories in the same country stood near large cities instead. Which change best explains the shift?",
    "Railroads and electric power made it less necessary to be near coal", "While coal was hard to move, power tied factories to it. Once power and goods could travel, nearness to workers and customers counted for more.",
    ("Coal had run out, so factories had to go back to water wheels", "Coal was still mined on a large scale in 1900."), ("Cities had begun to mine coal under their own streets", "The power was brought to them."),
    ("Factories no longer needed workers, so they could stand anywhere", "They needed many workers, and cities had them."), ("Governments had forbidden factories to use coal for power", "Coal still made much of the power, some of it as electricity."))

one("spread-of-mills", "easy", I, APP, "Industrialization began in Britain in the 1700s. By the 1840s it had reached Belgium, parts of Germany and France, and the northeastern United States. What did these places share?",
    "Coal or water power, money to invest, and trade links", "Industry spread first to places with conditions like Britain's. Regions without them, or under colonial rule, industrialized much later or not in this period.",
    ("The same king, whose laws required factories to be built", "They were ruled by different governments."), ("Colonies that already had factories older than Britain's", "The factories in Britain came first."),
    ("A tropical climate, in which cotton could be grown", "None of these places grows cotton. They imported it."), ("Few people, so that machines had to do all the work", "They had growing populations, who worked in the factories."))

one("mill-town-table", "medium", I, DATA, "Which conclusion about the town does the table support?",
    "Its people moved from farm work into factories as the town grew", "The share in farming fell from 71% to 9% while the share in factories rose from 8% to 62%, and the population grew sixteen times as large.",
    ("Its people left the town when the factories were opened", "The population rose from 2,100 to 34,000."), ("Its farms grew more food because more people worked on them", "The table gives shares of workers, not harvests, and the share in farming fell."),
    ("Its service jobs disappeared once the factories had come", "They rose from 21% to 29% of workers."), ("Its people had fewer children after the factories had come", "The table says nothing about births."),
    source=table("One English town during the Industrial Revolution (invented figures)", ["", "1780", "1850"], [["People", "2,100", "34,000"], ["In farming", "71%", "9%"], ["In factories", "8%", "62%"], ["In services", "21%", "29%"]]))
