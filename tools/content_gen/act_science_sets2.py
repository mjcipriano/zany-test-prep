"""A second half-dozen ACT Science passage sets, with line graphs and bar charts.

Read blind by a second reader before release (docs/second-reading.md). Same shape as the sets in act_science_sets.py, and in the same mix as the test: two Data
Representation, three Research Summaries, one Conflicting Viewpoints. The first six used
tables only; here every data set has a graph with two or three curves, or a bar chart,
beside a table. Four questions rest on basic science the passage does not give, as some
do on the test.

All the data are invented for the app. The friction values follow from force = coefficient
x mass x 9.8. What the boulder passage says about ice and running water was looked up
(docs/fact-checks.md).
"""
from __future__ import annotations

from . import figures as F


def _table(caption, headers, rows):
    return {"type": "table", "table": {"caption": caption, "headers": list(headers),
                                       "rows": [[str(c) for c in row] for row in rows]}}


def _text(title, text):
    return {"type": "passage", "title": title, "text": text}


# The numbers behind the graphs, by set; the tests recompute the keys from these.
SOIL_DAYS = [0, 2, 4, 6, 8, 10]
SOIL = {"Sand": [20, 12, 8, 6, 5, 5], "Loam": [34, 29, 25, 21, 18, 15], "Clay": [44, 41, 38, 35, 32, 30]}
WILT = {"Sand": 6, "Loam": 14, "Clay": 26}
TIDE_HOURS = [0, 3, 6, 9, 12, 15, 18, 21, 24]
TIDE = {"Harbor A": [12, 8, 4, 8, 12, 8, 4, 8, 12], "Harbor B": [8, 7, 6, 7, 8, 7, 6, 7, 8]}
SHIPS = {"Fishing boat": 3, "Ferry": 5, "Freighter": 7, "Tanker": 10}
FRICTION = {"Ice": "0.6", "Waxed wood": "2.0", "Wood": "5.9", "Carpet": "9.8", "Sandpaper": "13.7"}
DUCKWEED_LIGHT = {"Blue": 65, "Green": 25, "Red": 70, "White": 80}
DUCKWEED_DAYS = [0, 7, 14, 21]
DUCKWEED = {"0 mg/L": [10, 15, 18, 20], "5 mg/L": [10, 30, 80, 120], "20 mg/L": [10, 40, 100, 180]}
TABLET_TEMPS = [10, 20, 30, 40, 50]
TABLET = {"Whole": [120, 80, 56, 40, 30], "Crushed": [60, 40, 28, 20, 15]}


def _curves(caption, x_label, y_label, x, y, xs, data):
    return F.stimulus(F.line_graph(caption, x_label, y_label, x, y, [(k, list(zip(xs, v))) for k, v in data.items()]))


SETS2 = [
    {
        "id": "drying-soils", "kind": "DR", "title": "Three Drying Soils", "difficulty": "hard",
        "parts": [
            _text("Introduction",
                  "Plants take up water from the soil, but not all of it: when the water content of a soil falls to its "
                  "wilting level, the water left is held so tightly that roots cannot draw it out. Students soaked "
                  "three soils and measured the water content of each, as a percent of its volume, for 10 days "
                  "without rain (Figure 1). Table 1 gives the wilting level of each soil for wheat."),
            _curves("Figure 1. Water content after soaking", "Days", "Water content (%)", (0, 10, 2), (0, 50, 10),
                    SOIL_DAYS, SOIL),
            _table("Table 1. Wilting levels for wheat", ["Soil", "Wilting level (%)"], list(WILT.items())),
        ],
        "questions": [
            ("data_representation", "figure_reading",
             "According to Figure 1, the water content of the loam on day 4 was closest to:",
             ["8%", "25%", "34%", "38%"], 1,
             ["This is the sand on day 4.", "Correct. On day 4 the loam curve is halfway between 20% and 30%.",
              "This is the loam on day 0.", "This is the clay on day 4."],
             "Go up from day 4 to the loam curve and across to the axis: about 25%."),
            ("data_representation", "compare_entries",
             "According to Figure 1, which soil lost the most water, in percentage points, from day 0 to day 10?",
             ["Sand", "Loam", "Clay", "Sand and clay lost equal amounts, more than loam did."], 1,
             ["Sand fell from about 20% to 5%, a loss of about 15.",
              "Correct. Loam fell from about 34% to 15%, a loss of about 19.",
              "Clay fell from about 44% to 30%, a loss of about 14.",
              "Sand lost about 15 and clay about 14, both less than the 19 that loam lost."],
             "Subtract the day 10 value from the day 0 value for each curve: about 15, 19 and 14."),
            ("trends_extrapolation", "trend_shape",
             "Based on Figure 1, during which of the following periods did the sand lose water fastest?",
             ["Day 0 to day 2", "Day 2 to day 4", "Day 4 to day 6", "Day 8 to day 10"], 0,
             ["Correct. The curve for sand is steepest here: it falls about 8 points in 2 days.",
              "The sand fell only about 4 points in this period.", "The sand fell only about 2 points in this period.",
              "The curve is flat here: the sand lost almost no water."],
             "The steepest part of a curve is its fastest change; for sand that is the first two days."),
            ("data_representation", "compare_entries",
             "Based on Figure 1 and Table 1, wheat planted in the sand would first have reached the wilting level on about:",
             ["day 2.", "day 4.", "day 6.", "day 10."], 2,
             ["On day 2 the sand still held about 12%, twice its wilting level.",
              "On day 4 the sand still held about 8%, above its wilting level of 6%.",
              "Correct. Table 1 gives 6% for sand, and the sand curve reaches 6% on day 6.",
              "By day 10 the sand had already been at or below 6% for about four days."],
             "Take the wilting level for sand from Table 1 (6%) and find where the sand curve reaches it: day 6."),
            ("trends_extrapolation", "extrapolation",
             "If no rain fell, the water content of the loam on day 12 would most likely have been:",
             ["about 0%.", "between 5% and 8%.", "between 10% and 15%.", "between 18% and 21%."], 2,
             ["The loam was losing about 3 points every two days, not 15.",
              "That would need a drop of 7 to 10 points in two days, faster than at any time in the 10 days.",
              "Correct. The loam fell about 3 points in each of the last two periods, which gives about 12%.",
              "The curve was falling; the loam was already below 18% on day 10."],
             "Continue the curve: 21, 18, 15, so about 12% on day 12."),
            ("experimental_design", "hypothesis_support",
             "A student claimed that on day 0 the soil with the greatest water content was also the soil with the most "
             "water above its wilting level. Do Figure 1 and Table 1 support this claim?",
             ["Yes; clay had the greatest water content and the highest wilting level.",
              "Yes; clay had the greatest water content and the most water above its wilting level.",
              "No; sand had the least water content and the lowest wilting level.",
              "No; clay had the greatest water content, but loam had more water above its wilting level."], 3,
             ["Both facts are true, but a high wilting level leaves less water for the plant, not more.",
              "Clay had about 44 − 26 = 18 points above its wilting level; loam had more.",
              "True of sand, but the claim is about the soil with the most water.",
              "Correct. Loam had about 34 − 14 = 20 points above its wilting level and clay about 44 − 26 = 18."],
             "Subtract each wilting level from the day 0 value: sand 14, loam 20, clay 18."),
        ],
    },
    {
        "id": "two-harbors", "kind": "DR", "title": "Tides in Two Harbors", "difficulty": "medium",
        "parts": [
            _text("Introduction",
                  "The depth of the water in a harbor rises and falls with the tide. Figure 1 shows the depth at the "
                  "entrances of two harbors, measured every 3 hours for a day. A ship can enter a harbor only when "
                  "the water at the entrance is at least as deep as the ship requires. Table 1 gives the depth that "
                  "four ships require."),
            _curves("Figure 1. Depth at two harbor entrances", "Time (hours)", "Depth (m)", (0, 24, 6), (0, 14, 2),
                    TIDE_HOURS, TIDE),
            _table("Table 1. Depth required by four ships", ["Ship", "Depth required (m)"], list(SHIPS.items())),
        ],
        "questions": [
            ("data_representation", "figure_reading",
             "According to Figure 1, the depth at the entrance of Harbor A at hour 6 was:",
             ["4 m.", "6 m.", "8 m.", "12 m."], 0,
             ["Correct. The Harbor A curve is at its lowest, 4 m, at hour 6.", "This is Harbor B at hour 6.",
              "This is Harbor A at hours 3 and 9.", "This is Harbor A at high tide, hours 0, 12 and 24."],
             "Find hour 6 and read the Harbor A curve: 4 m."),
            ("trends_extrapolation", "proportional_reasoning",
             "The tidal range is the greatest depth minus the least depth. Based on Figure 1, how did the tidal range of "
             "Harbor A compare with that of Harbor B?",
             ["The two ranges were equal.", "It was 1.5 times as great.", "It was twice as great.", "It was 4 times as great."], 3,
             ["Harbor A varied by 8 m and Harbor B by only 2 m.",
              "This compares the greatest depths, 12 m and 8 m, not the ranges.",
              "Harbor A's range is 8 m; twice Harbor B's range would be 4 m.",
              "Correct. Harbor A: 12 − 4 = 8 m. Harbor B: 8 − 6 = 2 m."],
             "Range of A is 12 − 4 = 8 m; range of B is 8 − 6 = 2 m; 8 is 4 times 2."),
            ("data_representation", "compare_entries",
             "Based on Figure 1 and Table 1, which of the ships could have entered Harbor B at any time during the day?",
             ["The fishing boat only", "The fishing boat and the ferry only",
              "The fishing boat, the ferry and the freighter only", "All four ships"], 1,
             ["The ferry requires 5 m, and Harbor B was never shallower than 6 m.",
              "Correct. Harbor B was never shallower than 6 m, enough for ships that require 3 m or 5 m.",
              "The freighter requires 7 m, and Harbor B was 6 m deep at hours 6 and 18.",
              "The tanker requires 10 m, more than Harbor B ever had."],
             "The least depth of Harbor B was 6 m; only ships that require 6 m or less could enter at any time."),
            ("data_representation", "consistent_statement",
             "Which statement about the tanker is consistent with Figure 1 and Table 1?",
             ["It could have entered either harbor at hour 12.", "It could have entered Harbor A at any time.",
              "It could have entered Harbor A at hour 12 but not at hour 6.",
              "It could not have entered either harbor during the day."], 2,
             ["Harbor B was only 8 m deep at hour 12, and the tanker requires 10 m.",
              "Harbor A was only 4 m deep at hours 6 and 18.",
              "Correct. The tanker requires 10 m; Harbor A had 12 m at hour 12 and 4 m at hour 6.",
              "Harbor A was 12 m deep at hours 0, 12 and 24."],
             "Compare 10 m with the curves: only Harbor A near high tide was deep enough."),
            ("trends_extrapolation", "extrapolation",
             "If the pattern in Figure 1 continued, the depth at the entrance of Harbor A at hour 30 was most likely:",
             ["4 m.", "6 m.", "8 m.", "12 m."], 0,
             ["Correct. The pattern repeats every 12 hours, so hour 30 is like hours 6 and 18: low tide, 4 m.",
              "Harbor B, not Harbor A, is at 6 m at low tide.", "Harbor A passes 8 m midway between high and low tide.",
              "High tide comes at hours 0, 12, 24 and 36."],
             "The depth repeats every 12 hours: 30 − 12 = 18, and at hour 18 the depth was 4 m."),
            ("trends_extrapolation", "series_crossing",
             "Based on Figure 1, between hour 0 and hour 12, Harbor A was shallower than Harbor B:",
             ["at no time.", "from about hour 4 to about hour 8.", "from about hour 0 to about hour 6.",
              "from about hour 6 to about hour 12."], 1,
             ["At hour 6 Harbor A was 4 m deep and Harbor B 6 m.",
              "Correct. The Harbor A curve drops below the Harbor B curve at about hour 4 and rises above it at about hour 8.",
              "At hours 0 and 3 Harbor A was the deeper of the two.", "At hours 9 and 12 Harbor A was the deeper of the two."],
             "Look for where the curves cross: about hour 4 and about hour 8. Between them Harbor A is lower."),
        ],
    },
    {
        "id": "sliding-block", "kind": "RS", "title": "Pulling a Block", "difficulty": "medium",
        "parts": [
            _text("Introduction",
                  "Students used a spring scale to measure the force needed to keep a wooden block sliding at a steady "
                  "speed across a level surface.\n\n"
                  "Experiment 1: Weights were added to the block, and it was pulled across a wooden table at four total "
                  "masses.\n\n"
                  "Experiment 2: The block, at one total mass, was pulled across five surfaces.\n\n"
                  "Experiment 3: The block, at a total mass of 2 kg, was pulled across the wooden table on three of its "
                  "faces, which had different areas."),
            _table("Table 1. Results of Experiment 1", ["Total mass (kg)", "Force (N)"],
                   [[1, "2.9"], [2, "5.9"], [3, "8.8"], [4, "11.8"]]),
            F.stimulus(F.bar_chart("Figure 1. Results of Experiment 2", "Surface", "Force (N)", list(FRICTION),
                                   [float(v) for v in FRICTION.values()], y=(0, 16, 4), show_values=True)),
            _table("Table 2. Results of Experiment 3", ["Area of face (cm²)", "Force (N)"],
                   [[50, "5.9"], [100, "5.9"], [200, "5.8"]]),
        ],
        "questions": [
            ("experimental_design", "identify_variables",
             "Which factor did the students vary in Experiment 3?",
             ["The total mass of the block", "The kind of surface", "The speed at which the block was pulled",
              "The area of the face touching the table"], 3,
             ["The total mass was varied in Experiment 1; in Experiment 3 it was always 2 kg.",
              "The surface was varied in Experiment 2; in Experiment 3 it was always the wooden table.",
              "The students did not vary the speed.",
              "Correct. The block was pulled on three faces of 50, 100 and 200 cm²."],
             "Table 2 lists areas in its first column: that is what was changed."),
            ("trends_extrapolation", "extrapolation",
             "Based on Table 1, the force needed to pull the block across the wooden table at a total mass of 6 kg would "
             "be closest to:",
             ["11.8 N.", "14.7 N.", "17.6 N.", "23.5 N."], 2,
             ["This is the force at 4 kg.", "This is about the force at 5 kg.",
              "Correct. The force is about 2.94 N for each kilogram, and 6 × 2.94 is about 17.6.",
              "This is about the force at 8 kg."],
             "The force rises in step with the mass, about 2.9 N per kilogram; twice the force at 3 kg is 17.6 N."),
            ("experimental_design", "experiment_comparison",
             "Based on Table 1 and Figure 1, the total mass of the block in Experiment 2 was most likely:",
             ["1 kg.", "2 kg.", "3 kg.", "4 kg."], 1,
             ["At 1 kg the force on wood was 2.9 N, not 5.9 N.",
              "Correct. On wood the force was 5.9 N in Experiment 2, and Table 1 gives 5.9 N at 2 kg.",
              "At 3 kg the force on wood was 8.8 N.", "At 4 kg the force on wood was 11.8 N."],
             "Find the wood bar in Figure 1 (5.9 N), then the same force on wood in Table 1: 2 kg."),
            ("experimental_design", "predict_result",
             "Based on Experiments 1 and 2, the force needed to pull the block across the carpet at a total mass of 4 kg "
             "would be closest to:",
             ["9.8 N.", "11.8 N.", "19.6 N.", "27.4 N."], 2,
             ["This is the force on carpet at the mass used in Experiment 2, 2 kg.", "This is the force on wood at 4 kg.",
              "Correct. Doubling the mass doubles the force, and at 2 kg the force on carpet was 9.8 N.",
              "This is twice the force on sandpaper."],
             "Experiment 1 shows that doubling the mass doubles the force: 2 × 9.8 = 19.6 N."),
            ("experimental_design", "control_purpose",
             "The students pulled the block at a steady speed, not at an increasing one. The most likely reason is that at a "
             "steady speed:",
             ["the pull on the scale equals the force of friction on the block.", "the force of friction on the block is zero.",
              "the mass of the block does not change.", "the block touches the table on only one face."], 0,
             ["Correct. When the speed is steady the forces are balanced, so the scale reads the friction. To speed the block "
              "up, the pull would have to be greater than the friction.",
              "If there were no friction, no pull would be needed to keep the block moving.",
              "The mass of the block is the same at any speed.", "The block rests on one face at any speed."],
             "Steady speed means balanced forces, so the reading is the force of friction."),
            ("experimental_design", "hypothesis_support",
             "A student hypothesized that a wider block needs a greater force because more of it rubs on the table. Do the "
             "results support this hypothesis?",
             ["Yes; in Experiment 1 the force increased as the mass increased.",
              "Yes; in Experiment 2 the force was greatest on the roughest surface.",
              "No; in Experiment 1 the area of the face was not measured.",
              "No; in Experiment 3 the force was nearly the same on all three faces."], 3,
             ["Experiment 1 changed the mass, not the area.", "Experiment 2 changed the surface, not the area.",
              "Experiment 1 did not test the area, but Experiment 3 did.",
              "Correct. The area was 4 times as great on the largest face, and the force hardly changed: 5.9, 5.9 and 5.8 N."],
             "Only Experiment 3 changed the area, and the force stayed the same."),
        ],
    },
    {
        "id": "duckweed", "kind": "RS", "title": "Growing Duckweed", "difficulty": "hard",
        "parts": [
            _text("Introduction",
                  "Duckweed is a tiny green plant that floats on ponds and spreads by making new leaflike fronds. Students "
                  "placed 10 fronds in each of several dishes of water that held the same minerals, except as described.\n\n"
                  "Experiment 1: Four dishes with equal concentrations of nitrate were kept under lamps of equal "
                  "brightness but different colors. The fronds were counted after 14 days.\n\n"
                  "Experiment 2: Three dishes with different concentrations of nitrate were kept under white light. The "
                  "fronds were counted each week for 3 weeks."),
            F.stimulus(F.bar_chart("Figure 1. Experiment 1: fronds after 14 days", "Color of light", "Number of fronds",
                                   list(DUCKWEED_LIGHT), list(DUCKWEED_LIGHT.values()), y=(0, 100, 20), show_values=True)),
            _curves("Figure 2. Experiment 2: fronds at three nitrate levels", "Day", "Number of fronds", (0, 21, 7), (0, 200, 20),
                    DUCKWEED_DAYS, DUCKWEED),
        ],
        "questions": [
            ("data_representation", "extreme_value",
             "According to Figure 1, the duckweed produced the fewest fronds under:",
             ["blue light.", "green light.", "red light.", "white light."], 1,
             ["Blue light gave 65 fronds, more than green light did.", "Correct. Green light gave 25 fronds, the lowest bar.",
              "Red light gave 70 fronds.", "White light gave 80 fronds, the most of all."],
             "The shortest bar is the one for green light."),
            ("trends_extrapolation", "trend_shape",
             "According to Figure 2, from day 7 to day 14 the number of fronds in the dish with 20 mg/L of nitrate increased "
             "by about:",
             ["20.", "40.", "60.", "100."], 2,
             ["That is less than half of the increase the curve shows.", "This is the number on day 7, not the increase.",
              "Correct. The number rose from about 40 to about 100.", "This is the number on day 14, not the increase."],
             "Read both days on the 20 mg/L curve and subtract: 100 − 40 = 60."),
            ("experimental_design", "experiment_comparison",
             "Based on Figures 1 and 2, the concentration of nitrate in the dishes of Experiment 1 was most likely:",
             ["0 mg/L.", "5 mg/L.", "20 mg/L.", "greater than 20 mg/L."], 1,
             ["With 0 mg/L there were only about 18 fronds on day 14 under white light.",
              "Correct. The dish under white light had 80 fronds after 14 days in Experiment 1, and so did the 5 mg/L dish "
              "in Experiment 2.",
              "With 20 mg/L there were about 100 fronds on day 14 under white light.",
              "More nitrate gave more fronds, and even 20 mg/L gave more than 80 on day 14."],
             "Match the shared condition, white light on day 14: 80 fronds, which is the 5 mg/L curve."),
            ("experimental_design", "hypothesis_support",
             "Which of the following best explains the result for green light in Experiment 1?",
             ["Green light carries no energy.", "The dish under green light held no nitrate.",
              "Green light heated the water more than the other colors did.",
              "The green pigment in the fronds absorbs green light poorly, so less photosynthesis took place."], 3,
             ["All light carries energy.", "The four dishes had equal concentrations of nitrate.",
              "Nothing in the passage says that the water differed in temperature.",
              "Correct. Chlorophyll looks green because it absorbs red and blue light better than green light."],
             "A green plant reflects much of the green light that reaches it, so it has less energy for growth."),
            ("experimental_design", "control_purpose",
             "In Experiment 2, the dish with 0 mg/L of nitrate made it possible to:",
             ["see how much the duckweed would grow without added nitrate.", "measure how brightly the white lamp shone.",
              "show that duckweed grows best in green light.", "keep the number of fronds the same in every dish."], 0,
             ["Correct. The other two dishes can be compared with it to see what the nitrate adds.",
              "All three dishes were under the same light; the 0 mg/L dish does not measure it.",
              "Experiment 2 used white light only.", "The number of fronds is the result, and it differed from dish to dish."],
             "The dish without nitrate is the control that the others are compared with."),
            ("trends_extrapolation", "extrapolation",
             "If Experiment 2 had gone on for another week, the number of fronds in the dish with 0 mg/L of nitrate on day 28 "
             "would most likely have been closest to:",
             ["0.", "10.", "21.", "60."], 2,
             ["The number was rising, slowly; nothing suggests that the fronds would all die within a week.",
              "This is the number at the start; there were already about 20 on day 21.",
              "Correct. The increases were about 5, 3 and 2, getting smaller, so the next is about 1.",
              "The number had risen by only about 10 in three weeks."],
             "The curve is leveling off just above 20."),
        ],
    },
    {
        "id": "fizzing-tablets", "kind": "RS", "title": "Fizzing Tablets", "difficulty": "medium",
        "parts": [
            _text("Introduction",
                  "When an antacid tablet is dropped into water, substances in it react and give off carbon dioxide gas. "
                  "Students timed the reaction from the moment a tablet touched the water until the fizzing stopped. The water "
                  "had been saturated with carbon dioxide beforehand, so that none of the gas would dissolve in it.\n\n"
                  "Experiment 1: Whole tablets and crushed tablets of the same brand were dropped into 100 mL of water at five "
                  "temperatures.\n\n"
                  "Experiment 2: Whole tablets were dropped into four volumes of water at one temperature. The volume of gas "
                  "given off was also measured."),
            _curves("Figure 1. Results of Experiment 1", "Water temperature (°C)", "Time (s)", (10, 50, 10), (0, 120, 20),
                    TABLET_TEMPS, TABLET),
            _table("Table 1. Results of Experiment 2", ["Water (mL)", "Time (s)", "Gas (mL)"],
                   [[50, 81, 238], [100, 80, 240], [200, 80, 241], [400, 79, 239]]),
        ],
        "questions": [
            ("data_representation", "figure_reading",
             "According to Figure 1, a whole tablet in water at 30°C took about how long to stop fizzing?",
             ["28 s", "40 s", "56 s", "80 s"], 2,
             ["This is the time for a crushed tablet at 30°C.", "This is the time for a whole tablet at 40°C.",
              "Correct. The curve for whole tablets is just below 60 s at 30°C.",
              "This is the time for a whole tablet at 20°C."],
             "Go up from 30°C to the curve for whole tablets: a little under 60 s."),
            ("trends_extrapolation", "trend_shape",
             "Which of the following best describes the results for whole tablets in Experiment 1? As the temperature "
             "increased, the time:",
             ["decreased by the same amount with each further 10°C.", "decreased by a smaller amount with each further 10°C.",
              "decreased by a larger amount with each further 10°C.", "decreased, then increased."], 1,
             ["The first drop is about 40 s and the last about 10 s.",
              "Correct. The drops are about 40, 24, 16 and 10 s: the curve is steep at first and then levels off.",
              "The drops shrink; they do not grow.", "The time never rose."],
             "Compare neighboring points on the curve: 120, 80, 56, 40, 30."),
            ("experimental_design", "experiment_comparison",
             "Based on Experiments 1 and 2, the temperature of the water in Experiment 2 was most likely:",
             ["20°C.", "30°C.", "40°C.", "50°C."], 0,
             ["Correct. In Experiment 2 a whole tablet in 100 mL took 80 s, which matches the whole tablet at 20°C in Figure 1.",
              "At 30°C a whole tablet took about 56 s.", "At 40°C a whole tablet took about 40 s.",
              "At 50°C a whole tablet took about 30 s."],
             "Use the shared trial, a whole tablet in 100 mL: 80 s in Table 1, which is the 20°C point in Figure 1."),
            ("experimental_design", "predict_result",
             "A crushed tablet is dropped into 400 mL of water at 50°C. Based on Experiments 1 and 2, it would most likely stop "
             "fizzing after about:",
             ["15 s.", "30 s.", "60 s.", "79 s."], 0,
             ["Correct. A crushed tablet at 50°C took about 15 s in 100 mL, and Table 1 shows that the volume makes no difference.",
              "This is the time for a whole tablet at 50°C.",
              "This is four times the time in 100 mL, but the volume of water did not change the time.",
              "This is the time for a whole tablet in 400 mL at the lower temperature of Experiment 2."],
             "The volume does not matter, so read the crushed tablet at 50°C from Figure 1: about 15 s."),
            ("experimental_design", "hypothesis_support",
             "Which of the following best explains why crushed tablets reacted in less time than whole ones?",
             ["Crushing a tablet increases its mass.", "Crushing a tablet warms the water.",
              "Crushed tablets give off a different gas.", "Crushing a tablet exposes more of its surface to the water."], 3,
             ["Crushing breaks a tablet into pieces; its mass stays the same.",
              "The whole and crushed tablets were compared in water at the same temperatures.",
              "The tablets were the same brand; nothing suggests a different reaction.",
              "Correct. The reaction takes place where tablet and water meet, and small pieces have more surface in all."],
             "Breaking a solid into small pieces gives it more surface, so the reaction goes faster."),
            ("experimental_design", "hypothesis_support",
             "A student concluded that tablets give off more gas in warm water than in cold water. Do the experiments support "
             "this conclusion?",
             ["Yes; in Experiment 1 the time decreased as the temperature increased.",
              "Yes; in Experiment 2 the volume of gas was about 240 mL in every trial.",
              "No; the experiments show that tablets give off less gas in warm water.",
              "No; the volume of gas was measured at only one temperature."], 3,
             ["Experiment 1 shows that the reaction is faster in warm water, not that it gives off more gas.",
              "Those trials were all at one temperature.", "Gas was not measured at different temperatures, so this is not shown either.",
              "Correct. Only Experiment 2 measured gas, and all of its trials were at the same temperature."],
             "To test the conclusion, the gas would have to be measured at two or more temperatures."),
        ],
    },
    {
        "id": "tanner-boulders", "kind": "CV", "title": "The Boulders of Tanner Field", "difficulty": "hard",
        "parts": [
            _text("Introduction",
                  "Large granite boulders lie scattered over Tanner Field, a plain where the solid rock underground is "
                  "limestone. The nearest granite is in a mountain range to the north. Geology students studied boulders at "
                  "four sites on the plain (Table 1). In every place the boulders lay in a mixture of clay, sand and stones. "
                  "Two students explain how the boulders got there."),
            _table("Table 1. Boulders at four sites", ["Distance from mountains (km)", "Largest boulder (m)", "Boulders with scratches (%)"],
                   [[10, "2.1", 35], [20, "2.4", 30], [30, "1.9", 38], [40, "2.2", 33]]),
            _text("Student 1",
                  "A glacier carried the boulders. Ice flowing south from the mountains picked up blocks of granite, froze them "
                  "into its base and dragged them over other rock, which scratched them. Ice carries large and small pieces "
                  "together, so when the glacier melted it dropped everything where it was: boulders, stones, sand and clay in "
                  "one mixture."),
            _text("Student 2",
                  "A flood carried the boulders. A lake in the mountains was held back by a natural dam; when the dam broke, the "
                  "water swept granite blocks out over the plain in a few days. The boulders were scratched when they struck one "
                  "another. The flood was so muddy that clay and sand settled around the boulders as the water drained away."),
        ],
        "questions": [
            ("conflicting_viewpoints", "scientist_claim",
             "According to Student 1, the boulders were scratched when they:",
             ["rolled down from the mountains into a lake.", "struck one another in fast-moving water.",
              "were dragged over other rock by moving ice.", "were worn by sand blown across the plain."], 2,
             ["Neither student says this.", "This is Student 2's explanation.",
              "Correct. Student 1 says that blocks frozen into the base of the glacier were dragged over other rock.",
              "Neither student mentions wind."],
             "Student 1's second sentence gives the cause of the scratches."),
            ("conflicting_viewpoints", "common_ground",
             "Both students would most likely agree that the boulders:",
             ["came from the mountains to the north.", "were carried over many thousands of years.",
              "formed from the limestone under the plain.", "were scratched after they reached the plain."], 0,
             ["Correct. Both have the granite blocks start in the mountains; they differ about what moved them.",
              "Student 2 says that the flood took a few days.", "The boulders are granite, and the rock under the plain is limestone.",
              "Both say that the scratches were made while the boulders were being carried."],
             "Ice from the mountains or a flood from the mountains: the starting place is the same."),
            ("conflicting_viewpoints", "weakening_finding",
             "Moving water drops the heaviest stones first, as it slows down. Given this fact, which feature of Table 1 most "
             "weakens Student 2's explanation?",
             ["Some boulders at every site have scratches.",
              "The largest boulders 40 km from the mountains are about as big as those 10 km away.",
              "The site at 20 km has the lowest percent of boulders with scratches.",
              "The sites were chosen at every 10 km of distance from the mountains."], 1,
             ["Student 2 also accounts for scratches.",
              "Correct. If a slowing flood had carried them, the largest boulders should be found near the mountains and "
              "smaller ones farther out.",
              "The percents are all alike, and Student 2's view does not predict a pattern in them.",
              "The students chose the sites; the spacing says nothing about how the boulders moved."],
             "The flood view predicts that size falls with distance. Table 1 shows 2.1, 2.4, 1.9 and 2.2 m: no fall."),
            ("conflicting_viewpoints", "new_observation",
             "Which of the following discoveries would best support Student 1's explanation?",
             ["Granite blocks lying loose on the slopes of the mountains",
              "The shoreline of an ancient lake high in the mountains",
              "Clay on the beds of streams that cross the plain",
              "Long, straight, parallel grooves in the limestone under the plain, running north and south"], 3,
             ["Both explanations begin with loose granite in the mountains.", "This would support Student 2, whose flood came from a mountain lake.",
              "Streams lay down clay today; this does not tell the two explanations apart.",
              "Correct. Stones held in the base of a glacier moving south would cut grooves like these in the rock beneath."],
             "Ask what each view predicts. Ice full of stones scrapes the rock it moves over, in the direction it moves."),
            ("conflicting_viewpoints", "supporting_evidence",
             "Which of the following discoveries would best support Student 2's explanation?",
             ["Giant ripples of gravel across the plain and the broken remains of a dam in the mountains",
              "Boulders of the same granite on a plain north of the mountains",
              "Scratches on the solid granite high in the mountains", "A small glacier in the mountains today"], 0,
             ["Correct. Large ripples form under deep, fast water, and a broken dam would be the source of the flood.",
              "A flood to the south would not explain boulders to the north.",
              "Scratched solid rock points to moving ice, which is Student 1's view.", "A glacier in the mountains fits Student 1's view better."],
             "Student 2 needs a lake, a dam that failed and signs of fast water on the plain."),
            ("conflicting_viewpoints", "main_difference",
             "The main point on which the two students disagree is:",
             ["whether the boulders are granite.", "whether the boulders moved at all.", "what carried the boulders to the plain.",
              "whether the boulders have scratches."], 2,
             ["Both call the blocks granite.", "Both say that the boulders came from the mountains.",
              "Correct. Student 1 says ice, and Student 2 says a flood.", "Both explain the scratches."],
             "Same boulders, same source, same scratches: a different carrier."),
        ],
    },
]
