"""Concept tables for AP Human Geography."""
from __future__ import annotations

from .ap_core import table_of
from .concept_gen import CARDS as CONCEPT_CARDS, topic
from . import map_figures as _mf


# Pairs of concepts too close to be offered against each other (one is a kind
# of the other, or a situation showing one fairly shows both).
OVERLAPS = {
    "hug_thinking": ("relative location ~ situation; formal region ~ choropleth map; "      # a map shades the counties where ...
                     "functional region ~ distance decay"),                                  # a radio station's listeners
    "hug_population": "Malthusian theory ~ carrying capacity",
    "hug_migration": ("forced migration ~ refugee, internally displaced person; "
                      "push factor ~ forced migration, refugee, internally displaced person; "   # war and flood push people out
                      "pull factor ~ brain drain, chain migration; remittances ~ guest worker"),
    "hug_culture": ("cultural landscape ~ sequent occupance, placelessness; "
                    "stimulus diffusion ~ syncretism, acculturation"),                       # a burger chain's Indian menu
    "hug_language_religion": "lingua franca ~ pidgin",
    "hug_political": ("state ~ sovereignty, nation-state, multinational state; "
                      "nation ~ stateless nation, nation-state"),                            # "nearly everyone in Japan ..."
    # the course description uses "devolution" for states that break up as well
    "hug_governance": "devolution ~ centrifugal force, balkanization, federal state; centrifugal force ~ balkanization",
    "hug_agriculture": ("commercial agriculture ~ plantation agriculture, agribusiness, extensive agriculture, "
                        "intensive agriculture; "
                        "subsistence agriculture ~ shifting cultivation, intensive agriculture, extensive agriculture; "
                        "intensive agriculture ~ von Thünen model; "
                        "extensive agriculture ~ shifting cultivation, von Thünen model, plantation agriculture; "
                        "desertification ~ intensive agriculture, extensive agriculture; "
                        "plantation agriculture ~ intensive agriculture, agribusiness"),
    "hug_urban": "suburbanization ~ urban sprawl, edge city; edge city ~ multiple nuclei model",
    "hug_development": ("dependency theory ~ world-systems theory, commodity dependence; "
                        "world-systems theory ~ commodity dependence; sustainable development ~ ecotourism"),
    # "hundreds of technology companies in one valley" shows a sector as well as a cluster
    "hug_industry": ("least-cost theory ~ bulk-reducing industry, bulk-gaining industry, agglomeration; "
                     "quaternary sector ~ agglomeration; primary sector ~ bulk-reducing industry; "
                     "secondary sector ~ bulk-reducing industry, bulk-gaining industry, agglomeration; "
                     "outsourcing ~ deindustrialization, tertiary sector"),
}


# Two of the five places among the families of Unit 1 go to maps, the subject of its first topics: one to
# reading a map (shading classes, dots, scale and direction) and one to maps of every kind, the question of
# which kind a map is and what it can and cannot show among them.
mf_reading_maps = _mf.mixed("mf_reading_maps", _mf.mf_choropleth, _mf.mf_dot_map, _mf.mf_scale)
mf_kinds_of_map = _mf.mixed("mf_kinds_of_map", _mf.mf_map_type, _mf.mf_map_type, _mf.mf_scale, _mf.mf_choropleth, _mf.mf_dot_map)
# Unit 4 names six supranational organizations; four of them have members that a map of one region can show.
EXTRA = {"hug_thinking": [mf_reading_maps, mf_kinds_of_map], "hug_governance": [_mf.mf_org_map]}


def _t(skill, title, intro, block):
    return topic(skill, title, intro, block, prefix="hg_" + skill.split("_", 1)[1][:6], tags=["human_geography"],
                 overlap=OVERLAPS.get(skill, ""), extra=EXTRA.get(skill, ()))


TOPICS = [
    # ---- Unit 1 ---------------------------------------------------------------------------------
    _t("hug_thinking", "Thinking Geographically",
       "Geographers ask where things are and why they are there. Maps, scale and regions are the tools for answering.", """
absolute location | the exact position of a place, given by coordinates such as latitude and longitude | A ship reports its position as 40° N, 70° W. | A hiker uses a GPS reading to tell rescuers exactly where she is. | location
relative location | the position of a place described in relation to other places | A town is described as "two hours north of the capital, on the river." | A shop advertises that it is next to the train station. | location
site | the physical characteristics of the place where a settlement is located | A city grew on a hill beside a deep natural harbor. | A village was founded where fertile soil met a reliable spring. | location
situation | the location of a place relative to its surroundings and its connections to other places | A city prospered because it lay where two major trade routes crossed. | A port thrives because it sits between a farming interior and overseas markets. | location
formal region | an area defined by a shared, measurable characteristic | A map shades all the counties where more than half the people speak French. | A country is treated as one unit because the same laws apply throughout it. | regions
functional region | an area organized around a central point and the connections to it | A map shows the area from which commuters travel into a city each day. | A newspaper's circulation area surrounds the city where it is published. | regions
perceptual region | an area defined by people's shared feelings and ideas, with no agreed boundary | People disagree about exactly which states make up "the South." | Residents speak of "the Midwest" although no two maps of it match. | regions
choropleth map | a map that uses shading or color to show the value of a variable in each area | A map colors each country darker as its income per person rises. | Counties are shaded by the percentage of residents over 65. | maps
map scale | the relationship between a distance on a map and the corresponding distance on the ground | A map notes that one centimeter represents ten kilometers. | A city street map shows far more detail than a map of the whole continent. | maps
distance decay | the weakening of interaction between places as the distance between them increases | Shoppers visit a nearby mall weekly and a distant one once a year. | A radio station's listeners become fewer the farther one travels from its tower. | concepts
time-space compression | the shrinking of the effective distance between places as transport and communication improve | A journey that took weeks by ship now takes hours by air. | A company holds meetings with offices on three continents by video call. | concepts
environmental determinism | the belief that the physical environment shapes and limits human societies | A nineteenth-century writer claims that climate fixes the character of a nation. | A theory holds that people in hot regions could never develop industry. | concepts
"""),
    # ---- Unit 2 ---------------------------------------------------------------------------------
    _t("hug_population", "Population",
       "Where people live, how fast populations grow and how they are structured by age shape almost everything else "
       "in human geography.", """
arithmetic density | the total number of people divided by the total land area | A country of 10 million people on 100,000 square kilometers has 100 people per square kilometer. | A planner divides a county's population by its area. | density
physiological density | the number of people per unit of arable land | Egypt's figure is very high because nearly everyone depends on the narrow strip of farmland along the Nile. | A report divides a country's population by its area of cropland. | density
crude birth rate | the number of live births in a year per 1,000 people | A country records 30 births for every 1,000 residents. | A demographer compares yearly births per thousand across regions. | rates
total fertility rate | the average number of children a woman is expected to have in her lifetime | Women in a country have, on average, 1.4 children. | Demographers report that women in one region now average 5.2 births each, down from 6.8 a generation ago. | rates
rate of natural increase | the percentage by which a population grows in a year, not counting migration | A birth rate of 25 per 1,000 and a death rate of 10 per 1,000 give growth of 1.5%. | A demographer subtracts deaths from births to see how fast a population grows by itself. | rates
demographic transition model | a model of how birth and death rates fall as a country develops | A country moves from high birth and death rates to low ones over a century. | A model's second stage shows death rates dropping while birth rates stay high. | models
population pyramid | a graph showing the age and sex structure of a population | A graph with a wide base shows that a country has many children. | A bar chart of males and females in five-year age groups narrows at the bottom in an aging society. | models
dependency ratio | the number of people too young or too old to work compared with the number of working age | A country with many retirees has few workers to support each one. | A region where half the population is under 15 has many dependents per worker. | models
Malthusian theory | the argument that population grows faster than the food supply, leading to crisis | A writer in 1798 warned that people would multiply until famine checked their numbers. | A commentator predicts mass starvation because births outpace farm output. | theories
pronatalist policy | a government program that encourages people to have more children | A government pays families a bonus for each child and extends parental leave. | A country worried about its shrinking workforce offers tax breaks for larger families. | theories
antinatalist policy | a government program that discourages people from having children | A government limits most couples to one child. | A state funds campaigns urging smaller families and penalizes large ones. | theories
carrying capacity | the largest population an environment can support over the long term | An island's water supply can sustain only a few thousand residents. | Herders find that the grassland cannot feed any more animals without being degraded. | theories
"""),
    _t("hug_migration", "Migration",
       "People move because conditions push them out of one place and pull them toward another. Who moves, how far "
       "and by what steps follows recognizable patterns.", """
push factor | a condition that drives people to leave a place | Drought ruins harvests, and farming families leave the region. | Young people move away from a town where the only factory has closed. | causes
pull factor | a condition that attracts people to a place | High wages in a booming city draw workers from across the country. | Families move to a district known for its good schools. | causes
intervening obstacle | a barrier that hinders migration between origin and destination | Migrants are turned back because they cannot obtain visas. | A mountain range and the cost of travel prevent villagers from reaching the coast. | causes
chain migration | movement in which migrants follow relatives or members of their community to the same destination | A man settles abroad, and over ten years his brothers and cousins join him in the same neighborhood. | Most of a village's emigrants end up in one foreign city where earlier villagers live. | patterns
step migration | migration made as a series of smaller moves | A family moves from a farm to a small town, then to a regional city, and finally to the capital. | A worker moves to a nearby market town before saving enough to reach a major port. | patterns
forced migration | movement in which people have no choice but to relocate | Millions of Africans were carried across the Atlantic against their will. | Families are expelled from their homes during a war. | types
refugee | a person who crosses an international border to escape persecution or conflict | A family flees civil war and seeks safety in a neighboring country. | A journalist threatened for her reporting escapes abroad and asks for protection. | types
internally displaced person | a person forced to leave home who remains within his or her own country | After a flood destroys their town, residents shelter in another province. | Villagers escaping fighting move to a camp near their own capital. | types
guest worker | a migrant allowed into a country temporarily to work | A laborer holds a two-year permit to work on construction sites abroad. | A country recruits seasonal farmhands from overseas who must return home afterward. | types
remittances | money sent home by migrants working elsewhere | A nurse working abroad sends part of her salary to her parents each month. | Transfers from citizens overseas make up a fifth of a small country's income. | effects
brain drain | the loss of educated and skilled people through emigration | Many of a country's newly trained doctors leave for better-paid jobs abroad. | Engineers educated at public expense emigrate, leaving local firms short of staff. | effects
transhumance | the seasonal movement of herders and livestock between pastures | Herders take their flocks to mountain meadows in summer and back to the valleys in winter. | Each dry season a pastoral community drives its cattle to distant grazing land. | types
"""),
    # ---- Unit 3 ---------------------------------------------------------------------------------
    _t("hug_culture", "Culture & Diffusion",
       "Culture is the shared way of life of a group. Cultural traits spread from the places where they begin, and "
       "they change as they travel.", """
cultural landscape | the visible imprint of human activity on the land | Terraced hillsides, temples and village layouts reveal how a people have used a valley. | Street signs in two languages show the mix of groups in a neighborhood. | landscape
sequent occupance | the idea that successive societies each leave their mark on a place | A city has a Roman street grid, a medieval cathedral and modern office towers. | Layers of colonial forts and later apartment blocks stand in the same port. | landscape
relocation diffusion | the spread of a trait through the movement of people | Immigrants bring their cuisine to a new country. | Settlers carry their language across an ocean. | diffusion
contagious diffusion | the rapid spread of a trait from person to person among those nearby | A new slang word passes from student to student through a school. | A video spreads as friends share it with friends. | diffusion
hierarchical diffusion | the spread of a trait from larger or more influential places or people to others | A fashion appears in major world cities before reaching small towns. | A new technology is adopted first by large companies and later by small ones. | diffusion
stimulus diffusion | the spread of an underlying idea even though the specific trait is changed | A fast-food chain in India keeps its format but serves vegetarian burgers. | A people who saw another group's writing invent an alphabet of their own. | diffusion
acculturation | the adoption of some traits of another culture while keeping one's own | An immigrant family learns the local language but keeps its holidays and cooking. | Newcomers wear local clothing at work and traditional dress at home. | change
assimilation | the process by which a group loses its distinct culture and is absorbed into another | By the third generation, a family no longer speaks its ancestral language or follows its customs. | A minority's traditions disappear as its members blend into the majority. | change
syncretism | the blending of two or more cultural traditions into something new | A religion combines the saints of one faith with the spirits of another. | A musical style fuses African rhythms with European instruments. | change
cultural relativism | the practice of judging a culture by its own standards | A researcher tries to understand a custom in terms of the beliefs of those who practice it. | A traveler avoids calling a local practice strange merely because it differs from his own. | attitudes
ethnocentrism | the practice of judging other cultures by the standards of one's own | A visitor describes another country's food as "wrong" because it differs from his own. | Colonial officials assume their customs are superior to those of the people they rule. | attitudes
placelessness | the loss of local distinctiveness as landscapes become alike | The same chain stores and signs line highways in distant cities. | A traveler finds identical shopping malls in every country she visits. | landscape
"""),
    _t("hug_language_religion", "Language, Religion & Ethnicity",
       "Language and religion are central markers of cultural identity. Their distributions record past migrations, "
       "conquests and trade.", """
language family | a group of languages descended from a common ancestral language | English, Hindi and Russian share distant origins in one ancient tongue. | Linguists group hundreds of related languages across Europe and South Asia together. | language
dialect | a regional variety of a language with its own vocabulary and pronunciation | Speakers in two regions use different words for the same soft drink. | People in the north and south of a country pronounce the same words differently. | language
lingua franca | a common language used between speakers of different native languages | Traders from many countries bargain in English. | Swahili lets people from different East African groups communicate. | language
pidgin | a simplified mixture of languages used for limited communication, with no native speakers | Sailors and local merchants develop a basic shared vocabulary for trade. | Workers from many backgrounds use a stripped-down mix of languages on a plantation. | language
creole | a stable, full language that develops from a mixture of languages and is learned as a mother tongue | Children in Haiti grow up speaking a language formed from French and African languages. | A trade jargon becomes the first language of the next generation. | language
universalizing religion | a religion that seeks converts and appeals to all people | Missionaries carry Christianity to every continent. | Islam spreads along trade routes far from where it began. | religion
ethnic religion | a religion closely tied to a particular people and place, which does not seek converts | Hinduism remains concentrated in South Asia. | A faith is passed down within one community and is rarely adopted by outsiders. | religion
pilgrimage | a journey to a place considered sacred | Millions of Muslims travel to Mecca. | Worshippers walk for days to bathe in a holy river. | religion
ethnic enclave | a neighborhood where one ethnic group is concentrated and maintains its culture | A city district has shops, signs and newspapers in Chinese. | Immigrants from one country cluster in a few blocks with their own restaurants and places of worship. | ethnicity
ethnic cleansing | the forced removal of an ethnic group from a territory | Militias drive all members of a minority out of a region. | A government expels an entire people to make an area ethnically uniform. | ethnicity
toponym | a place name | A town is called "New Amsterdam" by its Dutch founders. | Street names in a city record the heroes of a past era. | language
secularism | a way of life or a policy in which religion plays little part in public affairs | Church attendance falls and laws are made without reference to religion. | A state removes religious instruction from its public schools. | religion
"""),
    # ---- Unit 4 ---------------------------------------------------------------------------------
    _t("hug_political", "States, Nations & Boundaries",
       "The world is divided into states, but peoples and borders rarely match neatly. How boundaries are drawn "
       "explains many conflicts.", """
state | a politically organized territory with a permanent population, a government and sovereignty | A country controls its borders, makes its own laws and is recognized by others. | A territory gains independence and takes a seat among the world's governments. | units
nation | a group of people with a shared culture and identity | A people share a language, history and sense of belonging, whether or not they govern themselves. | A community across several countries thinks of itself as one people. | units
nation-state | a state whose territory corresponds closely to the area occupied by one nation | Nearly everyone in Japan shares one language and identity. | For most of its history, Iceland's borders have held a single people with one language. | units
stateless nation | a nation that does not have a state of its own | The Kurds live across several countries without a country of their own. | A people with a distinct identity are a minority in every state where they live. | units
multinational state | a state that contains more than one nation | A country includes several peoples with their own languages and homelands. | The former Soviet Union governed dozens of national groups. | units
sovereignty | a state's authority to govern its territory without outside interference | A government rejects another country's attempt to dictate its laws. | Only the national government may tax and police within its borders. | concepts
superimposed boundary | a boundary drawn by outside powers without regard to existing cultural patterns | European diplomats drew straight lines across Africa that split ethnic groups. | Colonial rulers divide a territory with a ruler on a map. | boundaries
relic boundary | a boundary that no longer functions but can still be seen in the landscape | Stretches of a wall still stand where a city was once divided. | An ancient frontier wall crosses farmland far inside a modern country. | boundaries
antecedent boundary | a boundary established before the area was heavily settled | A border was fixed along a line of latitude through nearly empty land. | Two powers agree on a line across a wilderness that settlers reach only later. | boundaries
subsequent boundary | a boundary drawn after an area has been settled, as its peoples and states take shape | The border between two kingdoms shifted for centuries as towns and farms grew up on both sides of it. | Two states that had each grown outward from an old city agreed on a line through the farmland where they met. | boundaries
gerrymandering | drawing electoral district boundaries to give one party an advantage | Legislators draw a district with a winding shape to pack opponents' voters into it. | A map splits a city's voters among several districts so that they are outnumbered in each. | concepts
exclusive economic zone | the area up to 200 nautical miles from a coast in which a state has rights to marine resources | A country claims the fish and oil found within 200 nautical miles of its shore. | Two neighbors dispute who may drill beneath waters far off their coasts. | concepts
"""),
    _t("hug_governance", "Political Power & Its Challenges",
       "States are organized in different ways, and forces both hold them together and pull them apart.", """
unitary state | a state in which most power is held by the central government | The national government sets school curricula and policing for the whole country. | Regional officials are appointed by, and answer to, the capital. | forms
federal state | a state in which power is shared between a central government and regional governments | Provinces run their own schools and police while the national government handles defense. | States may set their own sales taxes and traffic laws. | forms
devolution | the transfer of power from a central government to regional governments | A national parliament grants a region its own legislature. | A region wins the right to set its own education and health policies. | forces
centripetal force | something that unifies a state's people | A shared national language and popular national team bring citizens together. | A common history and a trusted constitution strengthen loyalty to a country. | forces
centrifugal force | something that divides a state's people | Deep religious and linguistic divisions fuel calls to split a country. | A region that feels economically neglected demands independence. | forces
supranational organization | an association of states that give up some sovereignty for common goals | Member countries of the European Union accept shared trade rules. | Several states form a body whose decisions bind all of them. | forces
balkanization | the breakup of a state into smaller, often hostile, units along ethnic lines | Yugoslavia split into several countries amid ethnic conflict. | A multiethnic empire dissolves into rival small states. | forces
irredentism | a state's claim to territory in another state inhabited by people it considers its own | A government demands a neighboring province where its ethnic kin live. | Nationalists call for annexing a border region whose people share their language. | forces
colonialism | the practice of a state controlling another territory, imposing its rule and sometimes sending settlers | A European power governs a distant land and sends settlers there. | A foreign government controls a territory's laws, trade and resources directly. | power
neocolonialism | the use of economic and political pressure by powerful states to influence other countries without direct rule | A poor country's policies are shaped by the foreign companies and lenders it depends on. | A former colony remains reliant on exporting raw materials to its old ruler. | power
choke point | a narrow passage whose control can restrict trade or military movement | In a normal year, about a fifth of the world's oil passes through one narrow strait. | A canal's closure forces ships to sail around a continent. | power
shatterbelt | a region caught between stronger rival powers and under persistent stress | Eastern Europe was contested by larger powers on either side for much of the twentieth century. | A zone of small states is repeatedly fought over by neighboring empires. | power
"""),
    # ---- Unit 5 ---------------------------------------------------------------------------------
    _t("hug_agriculture", "Agriculture & Rural Land Use",
       "How people farm depends on climate, markets and technology. Two revolutions and one famous model explain "
       "much of the modern farm landscape.", """
subsistence agriculture | farming in which families grow food mainly for their own use | A household raises just enough maize and beans to feed itself. | Farmers consume nearly all of their harvest and sell little. | types
commercial agriculture | farming in which crops and livestock are produced for sale | A farm grows thousands of acres of wheat for export. | A company raises cattle to supply supermarkets. | types
intensive agriculture | farming that uses large amounts of labor or capital on small areas of land | Families work tiny rice paddies by hand to harvest several crops a year. | Vegetables are grown in greenhouses close to a city. | types
extensive agriculture | farming that uses little labor or capital on large areas of land | Cattle graze across huge ranches with few workers. | Nomadic herders move animals over wide dry grasslands. | types
shifting cultivation | farming in which land is cleared, cropped for a few years and then left to recover | Villagers burn a forest plot, plant it for three seasons and move on. | A field is abandoned to regrow once its soil is exhausted. | types
plantation agriculture | large-scale farming of one cash crop, usually in the tropics, for export | A vast estate grows only bananas for foreign markets. | Workers harvest tea on a large tropical estate owned by a foreign company. | types
Green Revolution | the spread of high-yield seeds, fertilizers and irrigation to developing countries in the mid-twentieth century | New wheat varieties raised India's harvests sharply from the late 1960s. | Farmers adopt improved rice seeds along with chemical fertilizer and pumps. | change
von Thünen model | a model in which types of farming form rings around a market according to transport cost and land rent | Dairy and vegetables are produced nearest a city, and ranching farthest away. | A model predicts that perishable goods are grown closest to the market. | change
agribusiness | the large-scale system that links farming with processing, distribution and sales | One corporation owns the feed mills, chicken farms and packaging plants. | A food company contracts with farmers and controls how crops are processed and sold. | change
desertification | the degradation of land in dry regions through overuse and drought | Overgrazing at the edge of the Sahara leaves soil bare. | Farmland in a dry region turns to dust after years of intensive cultivation. | effects
metes and bounds | a survey system that describes property using natural features, distances and directions | A deed describes a boundary running "from the old oak to the creek, then north 300 feet." | Irregular fields in an old settlement follow streams and stone walls. | patterns
township and range | a survey system that divides land into a regular grid of squares | Roads and fields across the American Midwest form a checkerboard. | Land was sold to settlers in square sections measured by the government. | patterns
"""),
    # ---- Unit 6 ---------------------------------------------------------------------------------
    _t("hug_urban", "Cities & Urban Land Use",
       "Cities grow in recognizable patterns, described by models of their internal layout and of how they are "
       "spaced across a country.", """
central business district | the commercial core of a city, with the highest land values | Office towers, banks and department stores crowd a city's downtown. | Land at the center of a city is too expensive for single-family houses. | structure
concentric zone model | a model in which a city grows outward from its center in rings | A diagram shows a downtown surrounded by a zone of factories and then by rings of housing. | Wealthier residents live farther from the center in each successive ring. | models
sector model | a model in which land uses extend outward from the center in wedges along transport routes | Industry follows a rail line out of a city while high-rent housing follows a boulevard. | A diagram shows pie-slice zones spreading from downtown. | models
multiple nuclei model | a model in which a city develops around several separate centers | A university, an airport and a port each attract their own cluster of activity. | A city has several business districts instead of one. | models
central place theory | a theory that explains the size and spacing of settlements by the goods and services they offer | Many small towns provide groceries, while a few large cities offer specialist hospitals. | A model arranges market areas in a pattern of hexagons. | systems
primate city | a city that is more than twice as large as the next largest in its country and dominates its national life | One capital holds a quarter of its country's people and most of its industry. | A country's largest city is ten times the size of its second city. | systems
rank-size rule | the pattern in which the nth largest city has about 1/n the population of the largest | A country's second city is half the size of its first, and its third is one-third. | City populations fall off in a regular series down a country's urban hierarchy. | systems
gentrification | the renewal of a run-down neighborhood by wealthier newcomers, which raises costs for existing residents | Old warehouses become expensive apartments and long-time tenants can no longer afford the rent. | Cafés and boutiques replace corner shops as higher-income buyers move into an inner-city district. | change
suburbanization | the movement of people and businesses from a city to its outskirts | Families leave city apartments for houses with yards beyond the city limits. | Shopping centers and offices follow residents outward along highways. | change
urban sprawl | the low-density, car-dependent spread of a city over surrounding land | Housing developments spread across farmland miles from the city center. | Residents must drive long distances between scattered homes, shops and jobs. | change
redlining | the practice of refusing loans or insurance in certain neighborhoods, often on racial grounds | Maps used by lenders marked minority districts as risky, and families there were denied mortgages. | Lenders refused to finance homes in a neighborhood because of who lived there. | change
edge city | a concentration of offices, shops and entertainment on the fringe of a metropolitan area | A cluster of office parks and a mall grows up at a highway interchange outside the old city. | Thousands commute to a business center that did not exist forty years ago beside a suburban beltway. | structure
"""),
    # ---- Unit 7 ---------------------------------------------------------------------------------
    _t("hug_development", "Economic Development",
       "Development means rising standards of living, measured by more than income. Theories disagree about why some "
       "countries are richer than others.", """
gross domestic product | the total value of goods and services produced within a country in a year | Economists add up everything made inside a country's borders. | A report ranks countries by the value of their yearly output. | measures
Human Development Index | a measure that combines life expectancy, education and income | A country with modest income ranks high because its people live long and are well schooled. | An index scores countries from 0 to 1 using health, schooling and earnings. | measures
Gender Inequality Index | a measure of the gap between women and men in health, political power and work | A country scores poorly because few women hold seats in parliament or paid jobs. | An index compares women's and men's opportunities. | measures
Rostow's stages of growth | a model in which all countries pass through the same five stages from traditional society to high mass consumption | A theory says a poor country will "take off" as others did once it invests in industry. | A model treats development as a single ladder every country climbs. | theories
dependency theory | the argument that poor countries remain poor because of their unequal relationship with rich ones | A writer argues that former colonies stay poor because they export cheap raw materials and import costly goods. | A theory blames underdevelopment on the structure of world trade. | theories
world-systems theory | a theory that divides the world into core, semi-periphery and periphery linked by trade | Wealthy countries with advanced industry draw on labor and resources from poorer ones. | A model places newly industrialized countries between the richest and poorest. | theories
microfinance | small loans and other financial services for people without access to banks | A woman borrows a small sum to buy a sewing machine and start a business. | A lender offers tiny loans to village traders with no collateral. | strategies
fair trade | a system that guarantees producers in developing countries a minimum price and decent conditions | Coffee growers in a cooperative are paid a set price even when the world price falls below it. | A label certifies that farmers received a set minimum for their cocoa. | strategies
sustainable development | development that meets present needs without reducing the ability of future generations to meet theirs | A country expands its economy while protecting forests and limiting pollution. | A city plans growth around renewable energy and public transport. | strategies
ecotourism | travel to natural areas that conserves the environment and benefits local people | Visitors pay to see wildlife in a reserve run by a nearby community. | A village earns income by guiding small groups through a protected forest. | strategies
informal economy | economic activity that is not taxed, regulated or counted in official statistics | Street vendors sell goods for cash without licenses. | Day laborers are paid in cash and appear in no government records. | measures
commodity dependence | reliance of a country's exports on one or a few raw materials | A country earns most of its foreign income from copper, so a price drop causes a crisis. | An economy built on oil exports shrinks when oil prices fall. | theories
"""),
    _t("hug_industry", "Industry, Services & Trade",
       "Where industries locate depends on the costs of materials, labor and transport. Globalization has rearranged "
       "the map of who makes what.", """
primary sector | the part of the economy that extracts natural resources | Workers in mining, fishing and farming. | A country where most people grow crops or cut timber. | sectors
secondary sector | the part of the economy that manufactures goods | Workers in car factories and steel mills. | A town's main employer turns cotton into cloth. | sectors
tertiary sector | the part of the economy that provides services | Workers in shops, restaurants and banks. | Most jobs in a city are in retail, health care and education. | sectors
quaternary sector | the part of the economy based on information and research | Software developers, scientists and financial analysts. | A district of laboratories and technology firms. | sectors
least-cost theory | Weber's theory that a factory locates where transport, labor and agglomeration costs are lowest | A firm chooses a site by comparing the cost of moving raw materials and finished goods. | A model predicts where a steel mill should be built from the weights of its inputs and product. | location
bulk-reducing industry | an industry whose product weighs less than its inputs, so it locates near its raw materials | A copper smelter is built beside the mine. | A sawmill stands at the edge of the forest. | location
bulk-gaining industry | an industry whose product weighs more than its inputs, so it locates near its market | A soft-drink bottling plant is built in the city where the drinks are sold. | Car assembly plants are placed close to large numbers of buyers. | location
agglomeration | the clustering of firms in one place to share suppliers, workers and services | Hundreds of technology companies gather in one valley. | Parts makers set up near a large car plant. | location
outsourcing | contracting work to an outside firm, often in another country | A company hires a firm overseas to answer its customer calls. | A clothing brand pays factories abroad to make its shirts. | global
special economic zone | an area with lower taxes and looser rules meant to attract foreign investment | A government creates a coastal district where foreign firms pay reduced taxes. | Factories in a designated area may import parts without paying duties. | global
comparative advantage | the ability to produce a good at a lower opportunity cost than others, which is the basis for trade | A country exports coffee, which it grows efficiently, and imports machinery. | Two countries both gain by each specializing in what it gives up least to make. | global
deindustrialization | the decline of manufacturing activity and jobs in a region | Steel mills close and a city's factory workforce shrinks. | A former textile town loses its mills to lower-cost producers elsewhere. | global
"""),
]

# A screen on reading maps for the lesson of Unit 1, whose questions now include maps.
CONCEPT_CARDS["hug_thinking"]["screens"].append({
    "title": "Reading a map",
    "body": "Read the key before the map. It tells you what a shade, a dot or a symbol stands for, and whether the map shows a "
            "rate or a total. Then find the scale bar and the north arrow.",
    "key_points": [
        "Choropleth map: each area is shaded by the class its rate falls in. It cannot show totals or differences inside an area.",
        "Dot distribution map: each dot stands for a fixed number. Count the dots and multiply; clusters show where the thing is concentrated.",
        "Graduated symbol map: a bigger symbol means a bigger total at that place. Isoline map: each line joins places with the same value.",
        "Cartogram: each place is drawn at a size that matches its value, so shapes and positions are distorted.",
        "Scale bar: measure the distance on the map against the bar. It grows or shrinks with a copy of the map; a printed ratio such as 1 : 50,000 does not.",
    ]})

CONCEPT_CARDS["hug_governance"]["screens"].append({
    "title": "Who belongs to what",
    "body": "The exam expects you to know the main supranational organizations and roughly who is in them. A map of members is "
            "read like any other: the key first, then the states.",
    "key_points": [
        "European Union: 27 states that share a single market. Norway, Switzerland, Türkiye and the United Kingdom (which left in 2020) are outside it.",
        "NATO: a military alliance of 32 states in Europe and North America. Norway, Türkiye and the United Kingdom are in it; Austria, Ireland and Switzerland are not.",
        "ASEAN: the states of Southeast Asia, eleven since Timor-Leste joined in 2025.",
        "African Union: 55 members, all of Africa. One is the Sahrawi Republic, whose land, Western Sahara, Morocco claims.",
        "Arctic Council: the eight states with land in the Arctic. United Nations: nearly every state in the world.",
    ]})

FAMILIES = table_of(*TOPICS)

UNITS = [
    ("hug_u1", "Unit 1 · Thinking Geographically", ["hug_thinking"]),
    ("hug_u2", "Unit 2 · Population & Migration", ["hug_population", "hug_migration"]),
    ("hug_u3", "Unit 3 · Cultural Patterns & Processes", ["hug_culture", "hug_language_religion"]),
    ("hug_u4", "Unit 4 · Political Patterns & Processes", ["hug_political", "hug_governance"]),
    ("hug_u5", "Unit 5 · Agriculture & Rural Land Use", ["hug_agriculture"]),
    ("hug_u6", "Unit 6 · Cities & Urban Land Use", ["hug_urban"]),
    ("hug_u7", "Unit 7 · Industry & Economic Development", ["hug_development", "hug_industry"]),
]
