"""Hard-tier teaching screens for AP Human Geography: scale, the limits of the models, and the terms the
hard questions set against each other. Places and data are invented unless a line says otherwise; the models
are sourced in docs/fact-checks/v320-hl-social.md and the arithmetic is worked again in
tools/tests/test_hard_lessons_social.py."""
from __future__ import annotations

from .hard_lessons import screen

HARD = {
    "hug_thinking": [
        screen(
            "Two meanings of scale",
            "The word “scale” does two jobs, and hard questions count on you to mix them up. Map scale is a fraction: "
            "distance on the map over distance on the ground. Scale of analysis is the level at which data are grouped: "
            "local, national, global. A pattern at one level can vanish at another.",
            ["Large-scale map: small area, much detail. Small-scale map: large area, little detail.",
             "A national average can hide a poor region. Ask for the data at a finer scale.",
             "Site: what is on the spot. Situation: what it is near and connected to.",
             "Formal region: one shared trait. Functional: tied to a center. Perceptual: in people's minds."]),
        screen(
            "Worked example: which map is large scale?",
            "Invented maps: Map A has a scale of 1:25,000. Map B has a scale of 1:5,000,000. On each map a road "
            "measures 4 cm. How long is the real road in each case, and which map would you use to choose where to "
            "put a bus stop?",
            ["1:25,000 means that 1 cm on the map is 25,000 cm on the ground.",
             "100,000 cm = 1 km."],
            "1. Map A: 4 × 25,000 = 100,000 cm = 1 km.\n"
            "2. Map B: 4 × 5,000,000 = 20,000,000 cm = 200 km.\n"
            "3. Compare the fractions. 1/25,000 is bigger than 1/5,000,000, so Map A is the large-scale map.\n"
            "4. Reject “Map B, because 5,000,000 is the larger number.” The larger number under the 1 makes the "
            "smaller fraction.\n"
            "5. A bus stop needs street detail, and Map A shows a small area closely.\n"
            "6. Answer: 1 km and 200 km. Use Map A."),
    ],
    "hug_population": [
        screen(
            "What the transition model leaves out",
            "The demographic transition model describes how birth and death rates changed in western Europe. It does "
            "not count migration, and it does not promise that every country will follow at the same speed. When a "
            "country's growth does not match its births and deaths, look for people moving in or out.",
            ["Stage 2: deaths fall first, so growth is fastest while births are still high.",
             "Stage 3: births fall too. Stage 4: both are low and growth is small.",
             "A pyramid that bulges at working ages, mostly on one side, suggests labor migration.",
             "Fertility rate: children per woman. Birth rate: births per 1,000 people."]),
        screen(
            "Worked example: growth from nowhere",
            "Invented data: Country K has a birth rate of 11 and a death rate of 8 per 1,000. Yet its population grew "
            "1.5% last year. Its pyramid bulges at ages 25 to 39, mostly on the male side. What best explains the "
            "growth?",
            ["Natural increase in percent = (births − deaths) ÷ 10.",
             "Total growth = natural increase + net migration."],
            "1. Natural increase: (11 − 8) ÷ 10 = 0.3%.\n"
            "2. Real growth was 1.5%. That leaves 1.5 − 0.3 = 1.2 points that births and deaths do not explain.\n"
            "3. The rest must be net migration, people moving in minus people moving out.\n"
            "4. Check with the pyramid. Extra men of working age fit workers who came for jobs.\n"
            "5. Reject “Stage 2, with fast growth.” Stage 2 has a high birth rate. This one is low.\n"
            "6. Answer: the arrival of foreign workers."),
    ],
    "hug_migration": [
        screen(
            "Put the cause on the map",
            "Place each fact at the origin, the destination or somewhere between. The same fact, such as war or jobs, "
            "changes its name with its place. Then check the border: whether it was crossed decides between two terms "
            "that describe the same suffering.",
            ["At the origin: push. At the destination: pull. In between: obstacle.",
             "Crossed an international border to escape: refugee. Fled inside the country: internally displaced.",
             "Many small moves by one person: step. Many people following family: chain.",
             "The gravity model uses only population and distance. It cannot see family, language or law."]),
        screen(
            "Worked example: where the model misses",
            "Invented data: Workers are leaving Oakton. Port City has 2 million people and is 100 km away. Metro has "
            "8 million and is 400 km away. A survey finds that 70% of the leavers went to Metro, most of them to a "
            "district where people from Oakton already live. Does the gravity model fit?",
            ["Gravity model: divide population by distance squared, then compare.",
             "Use the same units for both: millions of people, hundreds of km."],
            "1. Port City: 2 ÷ 1² = 2.\n"
            "2. Metro: 8 ÷ 4² = 0.5.\n"
            "3. The model gives Port City four times the pull, so it predicts Port City.\n"
            "4. The survey says Metro. Do not force the data to fit. Ask what the model leaves out.\n"
            "5. The clue is the district of earlier migrants. Relatives and neighbors helped others to follow: chain "
            "migration.\n"
            "6. Reject “Metro is bigger, so the model is right.” Distance is squared, and it outweighs size here.\n"
            "7. Answer: the model misses. Chain migration explains why."),
    ],
    "hug_culture": [
        screen(
            "Did the people move, or only the idea?",
            "That one question separates relocation diffusion from the rest. If the people stayed put, look at the "
            "order in which places got the trait. Nearest first suggests contagious diffusion. Biggest or most "
            "influential first suggests hierarchical. If the idea arrived but its form changed, it is stimulus.",
            ["People carry it with them: relocation.",
             "Spreads to neighbors in all directions: contagious. Skips from big places down to small: hierarchical.",
             "Idea kept, details changed: stimulus.",
             "Keeps own culture and adds traits: acculturation. Loses its own: assimilation. Blends: syncretism."]),
        screen(
            "Worked example: the noodle dish that traveled",
            "Invented case: Emigrants take a noodle dish from a small port to a capital overseas. Famous chefs in the "
            "capital copy it. Restaurants in other big cities follow, and small towns years later. In a country where "
            "few people eat pork, cooks make the dish with beans. Name each kind of diffusion.",
            ["The story has three stages, so do not look for one label.",
             "For each stage, ask who or what moved."],
            "1. Port to capital: the people moved and took the dish along. That is relocation diffusion.\n"
            "2. Capital to big cities to small towns: the chefs stayed put. The order runs from influential places "
            "down. That is hierarchical diffusion.\n"
            "3. Reject “contagious” for stage 2. A contagious spread would reach the villages near the capital before "
            "distant cities.\n"
            "4. Beans for pork: the idea spread, but its form changed. That is stimulus diffusion.\n"
            "5. Answer: relocation, hierarchical, stimulus."),
    ],
    "hug_language_religion": [
        screen(
            "Ask who speaks it at home",
            "Language terms are separated by their speakers. A pidgin has no native speakers. Once children grow up "
            "with it as a full language, it is a creole. A lingua franca is any language used between people whose own "
            "languages differ. For religions, ask whether the faith seeks converts.",
            ["No native speakers, simplified: pidgin. Mother tongue made from a mixture: creole.",
             "Shared second language: lingua franca. Regional form of one language: dialect.",
             "Seeks followers everywhere: universalizing. Tied to one people and place: ethnic.",
             "A language's future depends on children learning it, not on its number of speakers today."]),
        screen(
            "Worked example: three kinds of speech",
            "Invented case: On one island, dock workers from four countries trade in a small set of mixed words. Forty "
            "years later, island children grow up speaking a much fuller version at home. Ship captains, few of them "
            "native English speakers, use English with each other. Name each kind of speech.",
            ["Test each one with the same question: does anyone learn it at home first?",
             "“Mixed” is true of two of the three, so it cannot decide."],
            "1. The dock workers' speech is simplified and is no one's first language: a pidgin.\n"
            "2. The children learn theirs at home, and it has grown into a full language: a creole.\n"
            "3. The captains share English though it is few people's first language: a lingua franca.\n"
            "4. Reject “dialect” for the children's speech. A dialect is a regional form of one language. This grew "
            "out of several.\n"
            "5. Reject “creole” for the captains. English was not made on the island from a mixture.\n"
            "6. Answer: pidgin, creole, lingua franca."),
    ],
    "hug_political": [
        screen(
            "One border can have two labels",
            "Some boundary words describe when and by whom a line was drawn. Others describe what it looks like. A "
            "straight line is geometric in shape, and it may also be antecedent or superimposed by history. For "
            "peoples, remember that a nation is a group and a state is a government with territory.",
            ["Drawn before many people settled: antecedent. After: subsequent, or consequent if it follows a cultural divide.",
             "Drawn by outsiders who ignored the people there: superimposed. No longer in force: relic.",
             "Nation without its own state: stateless nation. State with several nations: multinational.",
             "Packed: crowded into a few districts. Cracked: spread too thin to win any."]),
        screen(
            "Worked example: a line through the pasture",
            "Invented case: Two overseas empires settle a quarrel by drawing a straight line across a plain where "
            "herders have grazed cattle for centuries. A hundred years later the line is an international border. The "
            "herders share one language, live on both sides and govern neither. Label the border and the herders.",
            ["Was the land empty when the line was drawn?",
             "“Govern neither” tells you what the herders lack."],
            "1. Shape: a straight line, so geometric.\n"
            "2. History: outsiders drew it without regard to the herders. That is superimposed.\n"
            "3. Reject “antecedent.” That needs land with few people. The herders were already there.\n"
            "4. Reject “consequent.” That kind of line follows a cultural divide. This one cuts a people in two.\n"
            "5. The herders share a culture and identity, so they are a nation. They have no state.\n"
            "6. Answer: a superimposed boundary, geometric in shape, and a stateless nation."),
    ],
    "hug_governance": [
        screen(
            "Watch where the power goes",
            "Hard items describe power moving and ask for the name of the move. Down from the center to a region is "
            "devolution. Up from states to a shared body is supranational. A state breaking into pieces is "
            "balkanization. A state reaching over a border for its kin is irredentism.",
            ["Unitary or federal is how the state is set up. Devolution is a change.",
             "Centripetal pulls people together. Centrifugal pushes them apart.",
             "One thing can be either force: a shared language unites, and a second language may divide.",
             "Rule over a distant territory: colonialism. Influence through trade and debt later: neocolonialism."]),
        screen(
            "Worked example: Norland and its east",
            "Invented case: Norland's capital has always run every school. In the east most people speak Estian. After "
            "protests, the capital gives the east its own assembly with power over schools. Next door, the state of "
            "Estia says that the east should belong to it because Estians live there. What does each part show?",
            ["Take the sentences one at a time: before, protest, change, claim.",
             "Has Norland broken up? Check before you use a word that says so."],
            "1. Before: the center decided for everyone. Norland was a unitary state.\n"
            "2. The protests: a language divide is pulling the state apart. That is a centrifugal force.\n"
            "3. The assembly: power moved from the center to a region. That is devolution.\n"
            "4. Estia's claim to land where its kin live is irredentism.\n"
            "5. Reject “balkanization.” Norland is still one state.\n"
            "6. Reject “Norland is now federal.” One region gaining power over schools does not show that.\n"
            "7. Answer: unitary, centrifugal force, devolution, irredentism."),
    ],
    "hug_agriculture": [
        screen(
            "Question the model's assumptions",
            "Von Thünen pictured one city on a flat, even plain with no trade beyond it, and farmers hauling goods by "
            "cart. The rings follow from that. When a real place differs, do not say that the model is wrong. Say "
            "which assumption changed, and which way the ring moves.",
            ["Cheaper transport: the crop's zone can reach farther out.",
             "A river, a second city or poor soil bends the rings.",
             "Intensive or extensive: labor and capital per acre. Subsistence or commercial: who eats the crop.",
             "The same farm needs both labels, for example intensive subsistence rice."]),
        screen(
            "Worked example: milk against wheat",
            "Invented data: At the market, land in milk can pay a rent of $100 a hectare, and wheat $60. Each km from "
            "the market takes $10 off milk and $2 off wheat. Then refrigerated trucks cut milk's loss to $4 per km. "
            "Where does milk give way to wheat, before and after?",
            ["The use that can pay the higher rent wins the land.",
             "Land use changes where the two rents are equal."],
            "1. Before: set 100 − 10d = 60 − 2d.\n"
            "2. Then 40 = 8d, so d = 5 km. Milk holds the first 5 km.\n"
            "3. After: 100 − 4d = 60 − 2d.\n"
            "4. Then 40 = 2d, so d = 20 km.\n"
            "5. Reject “distance no longer matters.” Milk still loses more per km than wheat, so it stays closer in.\n"
            "6. Answer: 5 km before, 20 km after. The reasoning of the model holds. One of its costs changed."),
    ],
    "hug_urban": [
        screen(
            "Every city model comes from somewhere",
            "The three classic models were drawn from cities in the United States, and Burgess worked from Chicago. "
            "They describe a pattern, not a rule. To choose one, look at the shape the land uses make on the ground "
            "and count the centers before you read the choices.",
            ["Rings around one center: concentric zone (Burgess).",
             "Wedges running out along rail lines or roads: sector (Hoyt).",
             "Several separate centers: multiple nuclei (Harris and Ullman).",
             "Size and spacing of towns in a region: central place theory, not a model of one city."]),
        screen(
            "Worked example: read a city's shape",
            "Invented city: Factories stretch from downtown to the edge along a railroad. Costly homes stretch from "
            "downtown to the edge along a lakeshore. Cheaper homes lie beside the factories the whole way out. There "
            "is one main business district. Which model fits best?",
            ["Walk outward from downtown along the railroad. Does the land use change?",
             "Count the business districts."],
            "1. Walk out along the tracks. It is factories all the way, so land use does not change with distance.\n"
            "2. In a ring model it would change: factories near the center, then housing. Reject concentric zone.\n"
            "3. Count centers. There is one. Multiple nuclei needs several. Reject it.\n"
            "4. Look at the shape. Each use runs outward as a wedge along a rail line or a shore.\n"
            "5. Do not be drawn off by “downtown.” All three models have one. It is the shape around it that differs.\n"
            "6. Answer: Hoyt's sector model."),
    ],
    "hug_development": [
        screen(
            "Is the cause inside or outside?",
            "The theories disagree about why a country is poor. Rostow looks inside: each country climbs the same five "
            "stages at its own time. Dependency and world-systems theory look outside: trade with rich countries keeps "
            "others behind. Match the theory to where the evidence puts the cause.",
            ["Rostow: same path for all. Critics say that it ignores colonial rule and unequal power.",
             "Dependency: raw materials go out, costly goods come in, and the gap stays.",
             "World-systems: core, semi-periphery, periphery. A country can move between them.",
             "HDI adds health and schooling to income, so it can rank a country far from its income."]),
        screen(
            "Worked example: sixty years of copper",
            "Invented case: For sixty years Belmora has sold raw copper to rich countries and bought machines from them. "
            "When the price of copper falls, its government cuts schools and clinics. It has roads, mines, banks and a "
            "port, but income per person has hardly risen. Which theory explains this best?",
            ["Sixty years is long enough to test a prediction.",
             "Ask what is setting Belmora's income: its own choices, or prices abroad?"],
            "1. The evidence: raw goods out, machines in, and income tied to a price set abroad.\n"
            "2. Test Rostow. He expects a country with banks, mines and transport to take off into steady growth. "
            "Sixty years on, it has not.\n"
            "3. Reject “Belmora is in Rostow's first stage.” That is a traditional society of mostly subsistence "
            "farming.\n"
            "4. Test dependency theory. It says that unequal trade itself keeps such a country poor. That fits.\n"
            "5. Answer: dependency theory. In world-systems terms, Belmora is in the periphery."),
    ],
    "hug_industry": [
        screen(
            "Weigh both ends, then add wages",
            "Weber's least-cost theory begins with transport: haul the heavier thing the shorter distance. Labor and "
            "agglomeration can then pull a factory away from that point if they save more than the extra hauling "
            "costs. An answer that stops at transport is often the tempting one.",
            ["Inputs heavier than the product: bulk-reducing, near the materials.",
             "Product heavier than the inputs brought in: bulk-gaining, near the market.",
             "Cheap labor wins only if the wages saved are more than the extra transport.",
             "Firms that cluster share suppliers and skilled workers: agglomeration."]),
        screen(
            "Worked example: the paper mill moves",
            "Invented data: One ton of paper takes 2.5 tons of wood. The forest and the market are 150 km apart. Moving "
            "a ton one km costs $1. Valley Town is 100 km from each, and wages there save $220 per ton of paper. Where "
            "is a ton of paper cheapest to make and deliver?",
            ["At the forest you haul only paper. At the market you haul only wood.",
             "At Valley Town you haul both."],
            "1. Forest: haul 1 ton of paper 150 km = $150.\n"
            "2. Market: haul 2.5 tons of wood 150 km = $375.\n"
            "3. Valley Town: wood 2.5 × 100 = $250, paper 1 × 100 = $100, total $350.\n"
            "4. Take off the wages saved: 350 − 220 = $130.\n"
            "5. Reject “the forest, because paper is bulk-reducing.” That is right on transport alone. Weber also "
            "counts labor.\n"
            "6. Answer: Valley Town at $130, just under the forest at $150. If the wage saving fell below $200, the "
            "forest would win."),
    ],
}
