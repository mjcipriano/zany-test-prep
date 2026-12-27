"""Hard-tier teaching screens for AP Environmental Science: how to plan a problem of several steps.

For each skill: the plan for its hard questions, then a worked example in numbered steps that
ends with a check, and a third screen where the hard tier uses an idea the card does not teach.
All places and data are invented. Every number is worked out again in
tools/tests/test_hard_lessons_science.py; the facts are in docs/fact-checks/v320-hl-science.md.
"""
from .hard_lessons import screen

HARD = {
    "env_ecosystems": [
        screen("Plan: find what holds growth back",
               "Name the one thing that was changed, find the group where nothing was changed, and compare every other group with it. The nutrient that raises growth when added alone is the one in short supply. For a species and a site, check each condition in turn: a single one out of range keeps it out.",
               ["Only “both together” raises growth: both nutrients are short, and neither helps alone.",
                "Tolerance: write each species' range, keep the part where they overlap, then test the sites.",
                "A whole region: total = area × productivity per hectare. The richest land may not give the largest total.",
                "Food web: when a species is lost, look for the animal that eats nothing else."]),
        screen("Worked example: which nutrient is short?",
               "Algae grew for five days in four tanks of the same lake water. In thousands of cells per mL, the counts were 20 with nothing added, 22 with nitrogen, 95 with phosphorus and 240 with both. What do the data show about the two nutrients?",
               ["The tank with nothing added is the control. Compare with it, not with the tank next in line.",
                "“Both” had the largest count, but that alone does not tell you which nutrient ran short first."],
               "1. The control: 20.\n"
               "2. Nitrogen alone: 22 ÷ 20 = 1.1 times the control. Almost no effect.\n"
               "3. Phosphorus alone: 95 ÷ 20 = 4.8 times. Phosphorus was in short supply.\n"
               "4. Both, compared with phosphorus alone: 240 ÷ 95 = 2.5 times. Once there is plenty of phosphorus, nitrogen runs short next.\n"
               "5. Check: the claim “nitrogen limits these algae” would need growth with nitrogen alone, and there was none."),
    ],
    "env_cycles": [
        screen("Plan: in, out and in store",
               "Draw a box for the store and an arrow for each flow, with its number and its units. If the store does not change, the flows in add up to the flows out, and a missing arrow is found by subtraction. The average time in the store is the amount stored ÷ the flow through it.",
               ["Carbon to carbon dioxide: × 44/12. Carbon dioxide to carbon: × 12/44.",
                "Meat instead of grain: divide by the share of the feed's energy that ends up in the meat.",
                "NPP = GPP − respiration. Only NPP is there for consumers to eat.",
                "Common slip: adding a flow per hectare to a flow for the whole field."]),
        screen("Worked example: a lake in balance",
               "A lake holds 90 million m³ of water, and its level stays the same from year to year. Rivers bring in 25 million m³ a year and rain 5 million m³. Evaporation takes 12 million m³. The rest leaves through one stream. How much is that, and how long does water stay in the lake on average?",
               ["The level is steady. That sentence is what lets you set in equal to out.",
                "For the time, use the whole flow through the lake, not only the stream."],
               "1. In: 25 + 5 = 30 million m³ a year.\n"
               "2. A steady level means out = in = 30.\n"
               "3. Stream: 30 − 12 = 18 million m³ a year.\n"
               "4. Average stay: 90 ÷ 30 = 3 years.\n"
               "5. Check the units: million m³ ÷ (million m³ a year) = years. And 12 + 18 = 30."),
    ],
    "env_biodiversity": [
        screen("Plan: arrivals and losses",
               "On an island or in a patch of habitat, the number of species is a balance. Distance from a source controls how many arrive. Size controls how many die out. Compare two places that differ in only one of these, and give the reason that goes with that one.",
               ["Far away: fewer species arrive. Small: populations are small, so more die out.",
                "A rule such as “1/10 of the area keeps half the species”: use it once for each factor of 10.",
                "Disease or poison: work out how many of each type survive, then the share among the survivors.",
                "The evidence must fit the reason. For “too far away”, compare two islands of the same size."]),
        screen("Worked example: three islands",
               "Island A: 100 km², 10 km from the mainland, 60 species of birds. Island B: 100 km², 200 km away, 35 species. Island C: 5 km², 10 km away, 22 species. A student says that C has few species because it is far from other land. Do the data support that?",
               ["Look for the pair of islands that differ in one thing only.",
                "B and C differ in both size and distance, so that pair cannot settle anything."],
               "1. A and B have the same size. B is farther away and has 60 − 35 = 25 fewer species. That is the effect of distance: fewer arrive.\n"
               "2. A and C are equally far away. C is smaller and has 60 − 22 = 38 fewer. That is the effect of size: more die out.\n"
               "3. The claim is not supported. C is as close to the mainland as A.\n"
               "4. The claim the data do support: C has few species because it is small.\n"
               "5. Check: the reason names the thing that differs between A and C."),
    ],
    "env_populations": [
        screen("Plan: percent first, then doublings",
               "Turn birth and death rates into a percent, with migration if it is given. Doubling time is 70 ÷ that percent. Then step forward in doublings instead of years. If the question shows ages or a life table instead, ask who will have children and when most deaths come.",
               ["Rates per 1,000: subtract, then divide by 10 to get a percent.",
                "Two countries: write the size of each after every doubling until they match.",
                "Many people under 15: births exceed deaths for decades, even at replacement-level fertility.",
                "A cause that kills a larger share when animals are crowded can hold a population steady."]),
        screen("Worked example: how long until 48 million?",
               "A country has 12 million people. Each year there are 34 births and 10 deaths for every 1,000 people, and for every 1,000 people 4 more leave than arrive. If these rates hold, about how long will it take to reach 48 million?",
               ["Migration belongs in the rate. Without it the growth looks like 2.4%.",
                "Four times the size is two doublings, not four."],
               "1. Growth: 34 − 10 − 4 = 20 for every 1,000 people.\n"
               "2. That is 20 ÷ 10 = 2.0% a year.\n"
               "3. Doubling time: 70 ÷ 2.0 = 35 years.\n"
               "4. 12 → 24 → 48 million is 2 doublings, so 2 × 35 = 70 years.\n"
               "5. Check: at a steady 240,000 more people each year, adding 36 million would take 150 years. Growth on growth is faster, so 70 is reasonable."),
    ],
    "env_earth": [
        screen("Plan: cut it where the rule changes",
               "Hard questions here pass through parts that follow different rules: air below and inside a cloud, paved and open ground, soil gained and soil lost. Find the place where the rule changes and cut there. Work out each part by itself, then join the results.",
               ["Air over a mountain cools slowly inside a cloud and warms fast coming down dry. It arrives warmer and drier.",
                "Runoff: for each kind of ground, share of the area × share that runs off. Then add.",
                "Soil: yearly loss = erosion − formation. Mass = area × depth × density.",
                "Soil in a jar: subtract two marks to get the height of a layer, then divide by the total height."]),
        screen("Worked example: runoff from one storm",
               "A watershed of 40 ha is 25% pavement and roofs, where 90% of the rain runs off. The rest is grass, where 20% runs off. How many cubic meters run off when a storm brings 50 mm of rain? (1 ha = 10,000 m²)",
               ["Weight each runoff percent by its share of the land. Do not take the plain average of 90% and 20%.",
                "Depth and area must be in meters before you multiply them."],
               "1. Share that runs off: 0.25(0.90) + 0.75(0.20) = 0.225 + 0.150 = 0.375.\n"
               "2. Area: 40 × 10,000 = 400,000 m².\n"
               "3. Rain: 0.050 m × 400,000 m² = 20,000 m³.\n"
               "4. Runoff: 0.375 × 20,000 = 7,500 m³.\n"
               "5. Check: the share must lie between 20% and 90%, and closer to 20%, since most of the land is grass. 37.5% does."),
    ],
    "env_agriculture": [
        screen("Plan: how much must you start with?",
               "Many questions ask how much water or grain is needed at the start when only part of it arrives. Divide the amount needed by the share that gets through. Then multiply by the area or the people. For a drawback question, ask what the new method leaves behind.",
               ["If 85% of the water reaches the roots, pump the need ÷ 0.85, not the need × 1.15.",
                "Meat to land: kilograms of meat × kilograms of grain for each, then ÷ the yield of a hectare.",
                "Spraying: the few resistant pests live and breed. Find their share among the survivors.",
                "Little water drains down under drip lines, so salt can build up. No-till fields often need more herbicide."]),
        screen("Worked example: enough water?",
               "The crop on a 30 ha field needs 6,000 m³ of water per hectare in a season. A farmer may pump 210,000 m³. Spray irrigation loses 25% of the water before it reaches the roots, and drip irrigation 5%. Is there enough water with each method?",
               ["The need is at the roots. The limit is at the pump. Compare them at the same place.",
                "Losing 25% means dividing by 0.75, not adding 25%."],
               "1. Need at the roots: 30 × 6,000 = 180,000 m³.\n"
               "2. Spray: 180,000 ÷ 0.75 = 240,000 m³ at the pump. That is over 210,000, so it is not enough.\n"
               "3. Drip: 180,000 ÷ 0.95 = 189,474, or about 189,000 m³. That is under the limit.\n"
               "4. The change would save about 240,000 − 189,000 = 51,000 m³ a season.\n"
               "5. Check: 75% of 240,000 is 180,000, the amount that the crop needs."),
    ],
    "env_land": [
        screen("Plan: what is taken, what grows back",
               "Put the yearly take beside the yearly gain. If they are equal, the stock holds. If the take is larger, the stock shrinks, and the real question is what happens next: does a smaller stock add more each year, or less? Read that from the table before you choose.",
               ["Stock small, and the gain falls as it shrinks: the gap widens, and the stock collapses.",
                "Stock large, and the gain rises as it shrinks: the gap closes, and the stock settles.",
                "Aquifer: yearly loss = pumped − refilled. Years left = water that can still be used ÷ yearly loss.",
                "Drawback questions: ask what the method goes on to do to soil, water or other species."]),
        screen("Worked example: will the fishery last?",
               "A stock of 1,000 t of fish adds 300 t in a year. At 2,000 t it adds 480 t, at 3,000 t 540 t, and at 4,000 t 400 t. The stock is 4,000 t, and the fleet takes 500 t every year from now on. What happens? What if the stock were only 1,500 t?",
               ["Compare the catch with the gain at the present size first.",
                "Then look at the next smaller size in the table. The direction of the change decides."],
               "1. At 4,000 t: gain 400, catch 500. The stock shrinks by 100 t in the first year.\n"
               "2. At 3,000 t the gain is 540, more than the catch. There the stock would grow.\n"
               "3. So it settles between 3,000 and 4,000 t, where the gain is 500.\n"
               "4. At 1,500 t the gain is between 300 and 480, below the catch. A smaller stock adds even less, so it collapses.\n"
               "5. Check: a catch above 540 t would be too much at every size in the table."),
    ],
    "env_energy": [
        screen("Plan: build a chain of units",
               "Write the unit you have and the unit you want, and put every given number between them. Power × time = energy. Energy × kilograms of CO₂ per kWh = emissions. When energy passes through several machines, each efficiency is one more factor. Going back toward the fuel, divide.",
               ["1,000 W used for 1 hour is 1 kWh. Multiply the hours in a day by the number of days.",
                "Capacity factor: average output = greatest output × factor. Plants match when the averages match.",
                "Half-lives: time ÷ half-life says how many times to halve. Treat each isotope alone, then add.",
                "Write units in every step. On the free-response questions the setup can earn a point of its own."]),
        screen("Worked example: from the heater to the fuel",
               "A 2,000 W heater runs for 6 hours a day for 90 days. The power lines deliver 90% of the electricity that is sent out, and the power plant is 40% efficient. How much fuel energy does the plant use, in megajoules? (1 kWh = 3.6 MJ)",
               ["You are moving from the use back to the source, so every amount gets larger.",
                "Order: energy at the heater, energy leaving the plant, energy in the fuel."],
               "1. At the heater: 2 kW × 6 h × 90 = 1,080 kWh.\n"
               "2. Leaving the plant: 1,080 ÷ 0.90 = 1,200 kWh.\n"
               "3. In the fuel: 1,200 ÷ 0.40 = 3,000 kWh.\n"
               "4. In megajoules: 3,000 × 3.6 = 10,800 MJ.\n"
               "5. Check: going forward, 0.40 × 0.90 = 0.36 of the fuel's energy arrives, and 0.36 × 3,000 = 1,080 kWh."),
        screen("Which drawback belongs to this source?",
               "Some questions name a change and ask for its drawback. The wrong answers are often true of another source. Ask of this one: what does it burn, what does it leave behind, what does it move or flood, and does it run when it is needed?",
               ["Coal, oil, gas and biomass are burned, so carbon dioxide leaves the stack. Nuclear, wind, water and sun burn nothing.",
                "Nuclear: little carbon dioxide, but radioactive waste to guard and warm water to get rid of.",
                "Dams: land flooded, silt trapped behind the dam, fish blocked.",
                "Wind and sun: output changes with the weather and the hour. Turbines can kill birds and bats."]),
    ],
    "env_air": [
        screen("Plan: follow what is left",
               "Track what gets past each step, not what is taken out. After a device that removes 80%, only 20% goes on to the next one. For smog, compare the test in which one ingredient was cut with the test in which nothing was. For acid rain, remember that pH counts powers of ten.",
               ["Two devices in a row: multiply the shares that get through. 0.2 × 0.4 = 0.08, so 92% is removed.",
                "pH lower by 1 means 10 times the hydrogen ions. Lower by 2 means 100 times.",
                "No smokestack gives off ozone. To lower it, cut what it is made from: NOx and VOCs.",
                "Each device has its job: charged plates catch particles, limestone takes out sulfur dioxide."]),
        screen("Worked example: when the filter is off",
               "A factory makes 50 kg of dust every hour, day and night. A filter removes 90% of it. For 2 hours each day the filter is off for cleaning, and all of the dust escapes. How much dust escapes in a day, and what percent is really removed?",
               ["Two situations, so two sums: hours with the filter and hours without it.",
                "Do not subtract 2/24 from 90%. Work with kilograms."],
               "1. Filter on, 22 h: 50 × 22 = 1,100 kg is made and 10% gets through, 110 kg.\n"
               "2. Filter off, 2 h: 50 × 2 = 100 kg, and all of it escapes.\n"
               "3. In a day 110 + 100 = 210 kg escapes.\n"
               "4. Made in a day: 50 × 24 = 1,200 kg. Removed: 1,200 − 210 = 990 kg, or 82.5%.\n"
               "5. Check: the answer must be below 90%. The two hours without the filter let out almost as much as the other 22."),
    ],
    "env_pollution": [
        screen("Plan: amount = concentration × volume",
               "Concentrations cannot be added, and a dose depends on the body as well as the water. Turn each concentration into an amount: mg/L × L for a drink, g/m³ × m³/s for a river. Add or compare the amounts. Then divide by the total volume, or by the body mass.",
               ["1 mg/L is the same as 1 g/m³, so work on rivers in grams and cubic meters.",
                "After two streams mix, the result lies between their two values, closer to that of the larger flow.",
                "Oxygen keeps falling downstream while bacteria break down waste. The cure is to remove the waste.",
                "Bury 75% as much trash, and a landfill lasts 1 ÷ 0.75 = 1.33 times as long."]),
        screen("Worked example: trace the drain",
               "A stream carries 5.0 m³ of water a second with 2.0 mg/L of nitrate. A drain from a farm adds 0.50 m³ a second. After the two have mixed, the stream holds 3.0 mg/L. What is the concentration in the drain?",
               ["Here the mixture is known and one source is not, so the load is found by subtraction.",
                "The flow after mixing is 5.5 m³/s. Leaving out the drain's own water is a common slip."],
               "1. After mixing: 3.0 g/m³ × 5.5 m³/s = 16.5 g of nitrate a second.\n"
               "2. From upstream: 2.0 × 5.0 = 10.0 g a second.\n"
               "3. From the drain: 16.5 − 10.0 = 6.5 g a second.\n"
               "4. Concentration in the drain: 6.5 ÷ 0.50 = 13 g/m³, or 13 mg/L.\n"
               "5. Check: a small flow raised a stream ten times its size from 2.0 to 3.0, so the drain must be far above 3.0."),
    ],
    "env_global": [
        screen("Plan: write the chain with directions",
               "Global questions join a cause to a distant effect. Write each link with its direction: more of this, so less of that. If there are numbers, each link is one multiplication or division. Keep two chains apart: greenhouse gases hold heat in, and ozone loss lets ultraviolet through.",
               ["Emissions to ppm: only part stays in the air. Take that share first, then divide by the tons for 1 ppm.",
                "Methane: multiply its mass by its global warming potential. Then it can be added to carbon dioxide.",
                "Sea level: count ice that was on land, and water that expands as it warms. Floating ice hardly counts.",
                "A patch that spreads outward grows as the square of its radius."]),
        screen("Worked example: cutting methane",
               "In a year a country gives off 1,200 million tons of carbon dioxide and 10 million tons of methane. Over 100 years, 1 ton of methane warms as much as 30 tons of carbon dioxide. By what percent would the country's warming effect fall if it cut its methane by half?",
               ["Tons of methane and tons of carbon dioxide cannot be added until both are in the same unit.",
                "The percent is of the total effect, not of the methane."],
               "1. Methane as carbon dioxide: 10 × 30 = 300 million tons.\n"
               "2. Total: 1,200 + 300 = 1,500 million tons.\n"
               "3. Half of the methane part: 150 million tons less.\n"
               "4. Fall: 150 ÷ 1,500 = 10%.\n"
               "5. Check: methane is less than 1% of the tons but 20% of the effect. Half of 20% is 10%."),
    ],
    "env_data": [
        screen("Plan: what is compared with what?",
               "Name both axes or columns, their units, and the group that serves as the baseline. Then decide which kind of number the question wants: a total, an amount for each person, a change or a rate. The same table can put countries in two different orders, so read the wording again.",
               ["For each person: divide the total by the population. 1 billion t ÷ 100 million people is 10 t each.",
                "Two straight lines: years until they meet = the gap now ÷ how much it closes each year.",
                "Percent change: divide by the starting value. To find that value after a 10% rise, divide by 1.10.",
                "A claim about cause needs a comparison with a place or group that was not changed."]),
        screen("Worked example: did the ban work?",
               "Town A banned plastic bags. Counts of bags on its beach fell from 80 to 44. In Town B, which has no ban, they fell from 75 to 60 over the same time. How much of the fall in Town A can be put down to the ban?",
               ["Town B shows what would have happened anyway.",
                "The towns began at different counts, so compare percents, not numbers of bags."],
               "1. Town B: (75 − 60) ÷ 75 = 20% fewer without any ban.\n"
               "2. If Town A had changed in the same way: 80 × 0.80 = 64 bags.\n"
               "3. It had 44, so the ban goes with 64 − 44 = 20 fewer bags.\n"
               "4. The whole fall was 80 − 44 = 36, so the ban accounts for 20 of the 36.\n"
               "5. Check: Town A fell by 45% and Town B by 20%. Calling all 45% the effect of the ban would ignore Town B."),
        screen("How to mend a weak study",
               "First say what else could explain the result: the season, the weather, the place, or chance. Then choose the change that rules that explanation out. A change that only gives more of the same measurements leaves the other explanation standing.",
               ["Season or weather: add a site without the treatment, measured at the same times.",
                "Chance: more sites or more samples, chosen at random.",
                "Two things changed at once: change one and keep the other the same.",
                "Say what is changed, what is measured, and what is kept the same."]),
    ],
}
