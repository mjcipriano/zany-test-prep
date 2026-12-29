"""ACT Science passage sets: an introduction, two or three tables, and six questions.

The Science bank asks each question about one table or one graph. The ACT asks its
Science questions in passages: a description of a study or of several experiments, two or
three tables or figures, and six or seven questions, some of which need two of the tables
at once (docs/gaps/act.md, G2). The test has three kinds of passage, and each is here:
Data Representation (six sets), Research Summaries (nine) and Conflicting Viewpoints (three),
a third of each kind here, a third with graphs in act_science_sets2.py, and a third in
act_science_sets3.py, which adds the engineering passages.

A set's stimulus has ``"type": "set"`` and a list of ``parts``, each an ordinary passage
or table stimulus; the app shows them one under another (lib/.../question_view.dart).
Every question of a set carries the same stimulus and the tag ``passage-set:<id>``, so
the practice test deals a set whole.

The data are invented for the app, apart from two tables of well-known values written
from general knowledge: the oxygen that fresh water holds at several temperatures, and
the distances, periods, temperatures and surface pressures of five planets. The pendulum
periods follow from the usual formula. Options are in authored order (numbers ascending)
and are not shuffled; in each set no letter is right more than twice.
"""
from __future__ import annotations

from .act_science_sets2 import SETS2
from .act_science_sets3 import SETS3
from .util import mc

SET_TAG_PREFIX = "passage-set:"
EST_SECONDS = 60  # 40 minutes for 40 questions

KIND_TAG = {"DR": "data-representation", "RS": "research-summaries", "CV": "conflicting-viewpoints"}


def _table(caption, headers, rows):
    return {"type": "table", "table": {"caption": caption, "headers": list(headers),
                                       "rows": [[str(c) for c in row] for row in rows]}}


def _text(title, text):
    return {"type": "passage", "title": title, "text": text}


# question: (skill, subskill, prompt, [options], index of the right one, [notes], explanation)
SETS = [
    {
        "id": "lake-oxygen", "kind": "DR", "title": "Oxygen in a Lake", "difficulty": "medium",
        "parts": [
            _text("Introduction",
                  "Students measured the water temperature and the concentration of dissolved oxygen (DO) at five "
                  "depths in Lake A, once in July (Table 1) and once in January (Table 2). Table 3 shows the "
                  "saturation concentration of DO in fresh water, which is the greatest concentration of oxygen "
                  "the water can hold, at six temperatures."),
            _table("Table 1. Lake A in July", ["Depth (m)", "Temp. (°C)", "DO (mg/L)"],
                   [[0, 24, "8.4"], [3, 23, "8.3"], [6, 17, "6.0"], [9, 11, "3.1"], [12, 8, "1.2"]]),
            _table("Table 2. Lake A in January", ["Depth (m)", "Temp. (°C)", "DO (mg/L)"],
                   [[0, 2, "12.8"], [3, 3, "12.1"], [6, 4, "11.0"], [9, 4, "9.6"], [12, 4, "8.5"]]),
            _table("Table 3. Saturation concentration of DO in fresh water",
                   ["Temperature (°C)", "Saturation DO (mg/L)"],
                   [[0, "14.6"], [5, "12.8"], [10, "11.3"], [15, "10.1"], [20, "9.1"], [25, "8.3"]]),
        ],
        "questions": [
            ("data_representation", "table_lookup",
             "According to Table 1, what was the DO concentration at a depth of 9 m?",
             ["1.2 mg/L", "3.1 mg/L", "6.0 mg/L", "9.6 mg/L"], 1,
             ["This is the value at 12 m.", "Correct. The row for 9 m in Table 1 gives 3.1 mg/L.",
              "This is the value at 6 m.", "This is the January value at 9 m, from Table 2."],
             "Find the row for 9 m in Table 1: 3.1 mg/L."),
            ("data_representation", "trend_direction",
             "According to Table 1, as depth increased from 0 m to 12 m, the water temperature:",
             ["decreased only.", "increased only.", "decreased, then increased.", "remained constant."], 0,
             ["Correct. The July temperatures are 24, 23, 17, 11 and 8°C: each lower than the one before.",
              "The temperature fell with depth; it did not rise.",
              "The temperature never rose from one depth to the next.",
              "The temperature fell from 24°C to 8°C."],
             "Read down the temperature column of Table 1: 24, 23, 17, 11, 8."),
            ("data_representation", "compare_entries",
             "Based on Tables 1 and 2, at which of the following depths was the difference between the January DO and the "
             "July DO greatest?",
             ["0 m", "6 m", "9 m", "12 m"], 3,
             ["At 0 m the difference is 12.8 − 8.4 = 4.4 mg/L.", "At 6 m the difference is 11.0 − 6.0 = 5.0 mg/L.",
              "At 9 m the difference is 9.6 − 3.1 = 6.5 mg/L.",
              "Correct. At 12 m the difference is 8.5 − 1.2 = 7.3 mg/L, the largest in the table."],
             "Subtract July from January at each depth: 4.4, 3.8, 5.0, 6.5 and 7.3 mg/L."),
            ("trends_extrapolation", "interpolation",
             "Based on Table 3, the saturation concentration of DO in fresh water at 12°C is most likely closest to:",
             ["10.8 mg/L", "11.6 mg/L", "12.2 mg/L", "13.0 mg/L"], 0,
             ["Correct. 12°C lies between 10°C (11.3 mg/L) and 15°C (10.1 mg/L), so the value lies between those two.",
              "This is greater than the value at 10°C, but saturation DO falls as temperature rises.",
              "This lies between the values at 5°C and 10°C.",
              "This is greater than the value at 5°C."],
             "The value at 12°C must fall between 11.3 mg/L (10°C) and 10.1 mg/L (15°C)."),
            ("trends_extrapolation", "proportional_reasoning",
             "Based on Tables 1 and 3, in July the water at a depth of 0 m held approximately what percent of the "
             "greatest DO concentration it could hold at its temperature?",
             ["50%", "75%", "100%", "125%"], 2,
             ["Half of saturation at 24°C would be about 4 mg/L; the water held 8.4 mg/L.",
              "Three-quarters of saturation at 24°C would be about 6.3 mg/L.",
              "Correct. At 24°C the saturation value is a little above 8.3 mg/L, and the water held 8.4 mg/L.",
              "That would be about 10.6 mg/L, more than the 8.4 mg/L the water held."],
             "Table 1 gives 24°C and 8.4 mg/L at 0 m in July; Table 3 puts saturation at 24°C between 9.1 and 8.3 mg/L, "
             "close to 8.4."),
            ("experimental_design", "hypothesis_support",
             "A student hypothesized that in January the water at a depth of 12 m was saturated with oxygen. Do "
             "Tables 2 and 3 support this hypothesis?",
             ["Yes; at 12 m the January DO was greater than the July DO.",
              "Yes; at 12 m the January DO equaled the saturation concentration at 4°C.",
              "No; at 12 m the January DO was well below the saturation concentration at 4°C.",
              "No; at 12 m the January temperature was higher than the July temperature."], 2,
             ["True, but being greater than in July does not make the water saturated.",
              "At 4°C the saturation value is about 13 mg/L; the water held 8.5 mg/L.",
              "Correct. Table 3 puts saturation at 4°C between 14.6 and 12.8 mg/L; the water held only 8.5 mg/L.",
              "At 12 m the January temperature (4°C) was lower than the July temperature (8°C)."],
             "Compare the measured DO (8.5 mg/L at 4°C) with the saturation value for that temperature (about 13 mg/L)."),
        ],
    },
    {
        "id": "planets", "kind": "DR", "title": "Five Planets", "difficulty": "medium",
        "parts": [
            _text("Introduction",
                  "Table 1 lists three properties of five planets: average distance from the Sun in astronomical "
                  "units (AU; 1 AU is Earth's average distance from the Sun), orbital period (the time for one trip "
                  "around the Sun), and mean temperature. Table 2 describes the atmospheres of the four planets in "
                  "Table 1 that have solid surfaces."),
            _table("Table 1. Properties of five planets",
                   ["Planet", "Distance from Sun (AU)", "Orbital period (yr)", "Mean temp. (°C)"],
                   [["Mercury", "0.39", "0.24", "167"], ["Venus", "0.72", "0.62", "464"],
                    ["Earth", "1.00", "1.00", "15"], ["Mars", "1.52", "1.88", "−65"],
                    ["Jupiter", "5.20", "11.86", "−110"]]),
            _table("Table 2. Atmospheres of four planets",
                   ["Planet", "Surface pressure (Earth = 1)", "Main gas"],
                   [["Mercury", "nearly 0", "none"], ["Venus", "92", "carbon dioxide"],
                    ["Earth", "1", "nitrogen"], ["Mars", "0.006", "carbon dioxide"]]),
        ],
        "questions": [
            ("data_representation", "table_lookup",
             "According to Table 1, which planet has an orbital period closest to 2 years?",
             ["Venus", "Earth", "Mars", "Jupiter"], 2,
             ["Venus's period is 0.62 yr.", "Earth's period is 1.00 yr.",
              "Correct. Mars's period is 1.88 yr, the closest to 2 yr.", "Jupiter's period is 11.86 yr."],
             "Read the orbital period column: 1.88 yr, for Mars, is nearest to 2."),
            ("data_representation", "trend_direction",
             "According to Table 1, as distance from the Sun increases, orbital period:",
             ["increases only.", "decreases only.", "increases, then decreases.", "does not change."], 0,
             ["Correct. The periods are 0.24, 0.62, 1.00, 1.88 and 11.86 yr, each longer than the one before.",
              "The periods grow with distance.", "The period never falls from one planet to the next.",
              "The periods range from 0.24 yr to 11.86 yr."],
             "The planets are listed in order of distance, and each period is longer than the last."),
            ("trends_extrapolation", "extrapolation",
             "Saturn's average distance from the Sun is 9.58 AU. Based on Table 1, Saturn's orbital period is most "
             "likely:",
             ["less than 1.00 yr.", "between 1.00 yr and 1.88 yr.", "between 1.88 yr and 11.86 yr.",
              "greater than 11.86 yr."], 3,
             ["Only planets closer to the Sun than Earth have periods this short.",
              "That range lies between Earth and Mars, and Saturn is far beyond both.",
              "That range lies between Mars and Jupiter, and Saturn is farther from the Sun than Jupiter.",
              "Correct. Period increases with distance, and Saturn is farther from the Sun than Jupiter (11.86 yr)."],
             "Saturn is beyond Jupiter, so by the trend its period is longer than Jupiter's 11.86 yr."),
            ("data_representation", "consistent_statement",
             "Which of the following statements about mean temperature is supported by Table 1?",
             ["Mean temperature decreases with each step away from the Sun for all five planets.",
              "Venus has a higher mean temperature than Mercury, although Venus is farther from the Sun.",
              "The planet closest to the Sun has the highest mean temperature.",
              "Earth and Mars both have mean temperatures below −50°C."], 1,
             ["From Mercury to Venus the temperature rises, from 167°C to 464°C.",
              "Correct. Venus is at 0.72 AU and 464°C; Mercury is at 0.39 AU and 167°C.",
              "Mercury is closest, but Venus is hotter.", "Earth's mean temperature is 15°C."],
             "Venus breaks the pattern: farther from the Sun than Mercury, and much hotter."),
            ("experimental_design", "hypothesis_support",
             "A student proposes that a dense atmosphere can raise a planet's temperature. Which comparison from "
             "Tables 1 and 2 best supports this proposal?",
             ["Venus is hotter than Mercury and has a far greater surface pressure.",
              "Mars is colder than Earth and has the same main gas as Venus.",
              "Jupiter is colder than Mars and has a longer orbital period.",
              "Earth is cooler than Mercury and is farther from the Sun."], 0,
             ["Correct. Distance alone would make Venus cooler than Mercury; Venus's far denser atmosphere is the difference Table 2 shows.",
              "This compares main gases, not how dense the atmospheres are, and it does not show a dense atmosphere raising a temperature.",
              "Orbital period says nothing about an atmosphere.",
              "This is what distance alone would predict; it needs no atmosphere to explain it."],
             "The proposal is supported where a planet is hotter than its distance suggests and has the denser atmosphere: Venus against Mercury."),
            ("trends_extrapolation", "proportional_reasoning",
             "Based on Table 2, the surface pressure on Venus is approximately how many times the surface pressure "
             "on Mars?",
             ["150", "1,500", "15,000", "150,000"], 2,
             ["92 ÷ 0.006 is far more than 150.", "92 ÷ 0.006 is about ten times this.",
              "Correct. 92 ÷ 0.006 is about 15,000.", "This is about ten times too large."],
             "Divide 92 by 0.006. The result, about 15,300, is closest to 15,000."),
        ],
    },
    {
        "id": "pendulum", "kind": "RS", "title": "The Period of a Pendulum", "difficulty": "medium",
        "parts": [
            _text("Introduction",
                  "Students studied the period of a pendulum, which is the time for one complete swing back and "
                  "forth. A metal ball was hung from a string, pulled aside to a release angle, and let go. The "
                  "time for 10 complete swings was measured with a stopwatch and divided by 10.\n\n"
                  "Experiment 1: Balls of four masses were hung from a 1.00 m string and released from 10°.\n\n"
                  "Experiment 2: A 100 g ball was hung from strings of four lengths and released from 10°.\n\n"
                  "Experiment 3: A 100 g ball on a 1.00 m string was released from four angles."),
            _table("Table 1. Results of Experiment 1", ["Mass (g)", "Period (s)"],
                   [[50, "2.01"], [100, "2.01"], [200, "2.00"], [400, "2.01"]]),
            _table("Table 2. Results of Experiment 2", ["Length (m)", "Period (s)"],
                   [["0.25", "1.00"], ["0.50", "1.42"], ["1.00", "2.01"], ["2.00", "2.84"]]),
            _table("Table 3. Results of Experiment 3", ["Release angle (°)", "Period (s)"],
                   [[5, "2.01"], [10, "2.01"], [15, "2.02"], [20, "2.02"]]),
        ],
        "questions": [
            ("experimental_design", "identify_variables",
             "Which factor did the students vary in Experiment 2?",
             ["The mass of the ball", "The length of the string", "The release angle",
              "The number of swings timed"], 1,
             ["The mass was 100 g in every trial of Experiment 2.",
              "Correct. Four string lengths were used, with the mass and angle kept the same.",
              "The release angle was 10° in every trial of Experiment 2.",
              "Ten swings were timed in every trial."],
             "Experiment 2 used one ball and one angle with strings of four lengths."),
            ("data_representation", "trend_direction",
             "Based on the results of Experiment 1, as the mass of the ball increased, the period:",
             ["increased steadily.", "decreased steadily.", "increased, then decreased.",
              "remained nearly constant."], 3,
             ["The periods are 2.01, 2.01, 2.00 and 2.01 s; they do not rise.",
              "The periods do not fall; three of the four are the same.",
              "A change of 0.01 s in one trial is not a rise and fall.",
              "Correct. All four periods are within 0.01 s of one another."],
             "From 50 g to 400 g the period stays at about 2.01 s."),
            ("trends_extrapolation", "proportional_reasoning",
             "Based on Table 2, when the length of the string was multiplied by 4, the period was multiplied by "
             "approximately:",
             ["2", "4", "8", "16"], 0,
             ["Correct. From 0.25 m to 1.00 m the period went from 1.00 s to 2.01 s; from 0.50 m to 2.00 m, from 1.42 s to 2.84 s.",
              "The period doubled; it did not become four times as long.",
              "The period doubled.", "The period doubled."],
             "Compare 0.25 m with 1.00 m (1.00 s and 2.01 s), or 0.50 m with 2.00 m (1.42 s and 2.84 s)."),
            ("experimental_design", "control_purpose",
             "The students timed 10 swings and divided by 10 instead of timing one swing. The most likely reason is "
             "that this procedure:",
             ["made the pendulum swing faster.", "kept the release angle constant.",
              "reduced the effect of errors in starting and stopping the stopwatch.",
              "increased the mass of the ball."], 2,
             ["How the swings are timed does not change how fast the pendulum swings.",
              "The release angle is set when the ball is let go, not by the timing.",
              "Correct. A small error in pressing the stopwatch is spread over ten swings instead of one.",
              "Timing does nothing to the ball's mass."],
             "A reaction-time error of a fraction of a second matters less in 20 s than in 2 s."),
            ("experimental_design", "predict_result",
             "A 200 g ball is hung from a 0.50 m string and released from 10°. Based on Experiments 1 and 2, its "
             "period will be closest to:",
             ["1.00 s", "1.42 s", "2.01 s", "2.84 s"], 1,
             ["This is the period for a 0.25 m string.",
              "Correct. Experiment 1 shows that mass does not matter, and Experiment 2 gives 1.42 s for 0.50 m.",
              "This is the period for a 1.00 m string.", "This is the period for a 2.00 m string."],
             "Mass has no effect (Experiment 1), so use the length: 0.50 m gives 1.42 s (Experiment 2)."),
            ("experimental_design", "experiment_comparison",
             "Which experiment or experiments support the claim that the period of a pendulum depends on the length "
             "of its string but not on the mass of the ball?",
             ["Experiment 1 only", "Experiment 2 only", "Experiments 1 and 3", "Experiments 1 and 2"], 3,
             ["Experiment 1 shows that mass has no effect, but it does not vary length.",
              "Experiment 2 shows that length matters, but it does not vary mass.",
              "Experiment 3 varies the release angle, not the length.",
              "Correct. Experiment 1 varies mass with no change in period; Experiment 2 varies length and the period changes."],
             "The claim has two parts, and each needs the experiment that varies that factor."),
        ],
    },
    {
        "id": "yeast", "kind": "RS", "title": "Yeast and Sugar", "difficulty": "medium",
        "parts": [
            _text("Introduction",
                  "Yeast cells break down sugar and release carbon dioxide (CO₂) gas. In each trial, students mixed "
                  "2 g of dry yeast with 50 mL of a sucrose solution in a flask, sealed the flask with a balloon, "
                  "and measured the volume of CO₂ in the balloon after 30 minutes.\n\n"
                  "Experiment 1: Five flasks of 5% sucrose solution were kept at five temperatures.\n\n"
                  "Experiment 2: Five flasks were kept at 35°C and held sucrose solutions of five concentrations."),
            _table("Table 1. Results of Experiment 1", ["Temperature (°C)", "CO₂ collected (mL)"],
                   [[5, 2], [20, 18], [35, 46], [50, 21], [65, 0]]),
            _table("Table 2. Results of Experiment 2", ["Sucrose (%)", "CO₂ collected (mL)"],
                   [[0, 0], [1, 12], [5, 46], [10, 61], [20, 63]]),
        ],
        "questions": [
            ("data_representation", "table_lookup",
             "In Experiment 1, what volume of CO₂ was collected at 20°C?",
             ["2 mL", "18 mL", "21 mL", "46 mL"], 1,
             ["This is the volume at 5°C.", "Correct. The row for 20°C gives 18 mL.",
              "This is the volume at 50°C.", "This is the volume at 35°C."],
             "Find 20°C in Table 1: 18 mL."),
            ("trends_extrapolation", "trend_shape",
             "According to Table 1, as temperature increased from 5°C to 65°C, the volume of CO₂ collected:",
             ["increased, then decreased.", "decreased, then increased.", "increased only.", "decreased only."], 0,
             ["Correct. The volumes are 2, 18, 46, 21 and 0 mL: up to 35°C, then down.",
              "The volume rose first and fell afterward.", "The volume fell after 35°C.",
              "The volume rose from 5°C to 35°C."],
             "2, 18, 46, 21, 0: a rise to 35°C and then a fall."),
            ("experimental_design", "control_purpose",
             "In Experiment 2, the flask with 0% sucrose was most likely included to show that:",
             ["yeast cells die at high temperatures.", "balloons leak gas over 30 minutes.",
              "water evaporates quickly at 35°C.", "the CO₂ collected came from the breakdown of sugar."], 3,
             ["The flask was at 35°C like the others, so it tests nothing about temperature.",
              "A flask with no gas in its balloon cannot show a leak.",
              "Evaporation is not what the experiment measures.",
              "Correct. With yeast and no sugar, no CO₂ was collected, so the gas in the other flasks depends on sugar."],
             "A trial without the factor being studied shows what happens in its absence: no sugar, no CO₂."),
            ("trends_extrapolation", "interpolation",
             "If a sixth flask in Experiment 2 had held a 15% sucrose solution, the volume of CO₂ collected would "
             "most likely have been:",
             ["less than 46 mL.", "between 46 mL and 61 mL.", "between 61 mL and 63 mL.", "greater than 63 mL."], 2,
             ["46 mL was collected at 5%; 15% lies above 10%.",
              "That range lies between the results for 5% and 10%.",
              "Correct. 15% lies between 10% (61 mL) and 20% (63 mL).",
              "Even at 20% only 63 mL was collected."],
             "15% is between 10% and 20%, so the volume should be between 61 mL and 63 mL."),
            ("experimental_design", "experiment_comparison",
             "Which flask in Experiment 2 was prepared under the same conditions as one of the flasks in "
             "Experiment 1?",
             ["The flask with 1% sucrose", "The flask with 5% sucrose", "The flask with 10% sucrose",
              "The flask with 20% sucrose"], 1,
             ["Experiment 1 used only 5% sucrose.",
              "Correct. 5% sucrose at 35°C appears in both experiments, and both collected 46 mL.",
              "Experiment 1 used only 5% sucrose.", "Experiment 1 used only 5% sucrose."],
             "Experiment 1 used 5% sucrose at five temperatures, one of them 35°C; Experiment 2 used 35°C at five concentrations, one of them 5%."),
            ("experimental_design", "hypothesis_support",
             "A student predicts that doubling the sucrose concentration always doubles the volume of CO₂ collected. "
             "Do the results of Experiment 2 support this prediction?",
             ["Yes; the volume rose from 12 mL at 1% to 46 mL at 5%.",
              "Yes; the greatest volume was collected at 20%.",
              "No; the volume fell as the concentration rose.",
              "No; from 10% to 20% the volume rose by only 2 mL."], 3,
             ["That rise is real, but it is not a doubling for a doubling, and other rows contradict the prediction.",
              "The greatest volume at the greatest concentration does not show doubling.",
              "The volume did not fall; it rose from 0 mL to 63 mL.",
              "Correct. Doubling from 10% to 20% took the volume from 61 mL to 63 mL, far short of double."],
             "One clear case against 'always' is enough: 10% to 20% gave 61 mL and 63 mL."),
        ],
    },
    {
        "id": "insulation", "kind": "RS", "title": "Keeping Water Warm", "difficulty": "medium",
        "parts": [
            _text("Introduction",
                  "Students tested how well several materials slow the cooling of hot water. In each trial, a metal "
                  "can was filled with 300 mL of water at 80°C, wrapped in a layer of one material, covered with a "
                  "lid, and left in a room at 20°C. The temperature of the water was recorded after 30 minutes.\n\n"
                  "Experiment 1: Four cans were wrapped in 1.0 cm layers of four materials. A fifth can was left "
                  "unwrapped.\n\n"
                  "Experiment 2: Four cans were wrapped in layers of wool of four thicknesses."),
            _table("Table 1. Results of Experiment 1", ["Material (1.0 cm)", "Temp. after 30 min (°C)"],
                   [["none", 46], ["aluminum foil", 50], ["cotton", 58], ["wool", 62], ["foam", 67]]),
            _table("Table 2. Results of Experiment 2", ["Thickness of wool (cm)", "Temp. after 30 min (°C)"],
                   [["0.5", 56], ["1.0", 62], ["2.0", 68], ["4.0", 72]]),
        ],
        "questions": [
            ("data_representation", "extreme_value",
             "According to Table 1, the water stayed warmest in the can wrapped in:",
             ["aluminum foil.", "cotton.", "wool.", "foam."], 3,
             ["The water in the foil-wrapped can was at 50°C, the lowest of the wrapped cans.",
              "The water in the cotton-wrapped can was at 58°C.", "The water in the wool-wrapped can was at 62°C.",
              "Correct. The water in the foam-wrapped can was at 67°C, the highest in Table 1."],
             "The highest temperature after 30 minutes is 67°C, for foam."),
            ("data_representation", "compare_entries",
             "In Experiment 1, by how many degrees did the water in the unwrapped can cool during the 30 minutes?",
             ["20°C", "34°C", "46°C", "60°C"], 1,
             ["20°C is the temperature of the room.", "Correct. The water went from 80°C to 46°C: 80 − 46 = 34.",
              "46°C is the final temperature, not the amount of cooling.",
              "60°C is the difference between the starting temperature and the room."],
             "The water started at 80°C and ended at 46°C, a fall of 34°C."),
            ("experimental_design", "identify_variables",
             "Which of the following was the same for all four cans in Experiment 2?",
             ["The thickness of the layer", "The temperature of the water after 30 minutes",
              "The material of the layer", "The amount by which the water cooled"], 2,
             ["The thickness was the factor the students varied.",
              "The final temperature was what the students measured, and it differed from can to can.",
              "Correct. Every can in Experiment 2 was wrapped in wool.",
              "The cooling differed from can to can."],
             "Experiment 2 changed only the thickness; the material was wool throughout."),
            ("trends_extrapolation", "extrapolation",
             "Based on Table 2, if a can were wrapped in an 8.0 cm layer of wool, the temperature of the water after "
             "30 minutes would most likely be:",
             ["less than 62°C.", "between 62°C and 68°C.", "between 68°C and 72°C.", "between 72°C and 80°C."], 3,
             ["A thicker layer kept the water warmer, not cooler.",
              "That range is for layers between 1.0 cm and 2.0 cm.",
              "That range is for layers between 2.0 cm and 4.0 cm.",
              "Correct. Each thicker layer gave a higher temperature, so 8.0 cm should beat 72°C; the water cannot be warmer than its starting 80°C."],
             "The trend continues upward past 72°C, and the starting temperature of 80°C is the ceiling."),
            ("experimental_design", "experiment_comparison",
             "Are the results of Experiment 2 consistent with the result for wool in Experiment 1?",
             ["Yes; a 1.0 cm layer of wool gave 62°C in both experiments.",
              "Yes; wool gave the highest temperature in both experiments.",
              "No; a 1.0 cm layer of wool gave 62°C in Experiment 1 and 56°C in Experiment 2.",
              "No; wool was not tested in Experiment 1."], 0,
             ["Correct. Table 1 gives 62°C for 1.0 cm of wool, and so does Table 2.",
              "In Experiment 1 foam, not wool, gave the highest temperature.",
              "56°C in Experiment 2 was for a 0.5 cm layer.", "Wool is the fourth material in Table 1."],
             "The same trial, 1.0 cm of wool, appears in both tables with the same result."),
            ("experimental_design", "design_change",
             "Suppose Experiment 1 were repeated in a room at 5°C instead of 20°C. The temperatures after 30 "
             "minutes would most likely be:",
             ["lower for every can, because heat flows faster to colder surroundings.",
              "higher for every can, because cold air is a better insulator.",
              "unchanged, because the water would still start at 80°C.",
              "lower for the unwrapped can only, because wrapped cans lose no heat."], 0,
             ["Correct. The greater the difference between the water and the room, the faster the water loses heat.",
              "Colder surroundings draw heat away faster, not more slowly.",
              "The starting temperature is the same, but the rate of cooling depends on the room.",
              "Table 1 shows that the wrapped cans cooled too, only more slowly."],
             "Every can loses heat to the room; a colder room takes it faster."),
        ],
    },
    {
        "id": "marsh-frogs", "kind": "CV", "title": "The Frogs of Marsh Pond", "difficulty": "medium",
        "parts": [
            _text("Introduction",
                  "Between 2010 and 2020 the number of adult frogs counted each spring at Marsh Pond fell sharply. "
                  "During the same years the pond's water became more acidic (its pH fell), and in 2014 trout were "
                  "released into the pond for fishing. Table 1 summarizes six surveys. Two students explain the "
                  "decline."),
            _table("Table 1. Surveys of Marsh Pond", ["Year", "Adult frogs counted", "Water pH", "Trout present"],
                   [[2010, 240, "6.8", "no"], [2012, 232, "6.5", "no"], [2014, 221, "6.2", "yes"],
                    [2016, 96, "6.0", "yes"], [2018, 41, "5.9", "yes"], [2020, 18, "5.8", "yes"]]),
            _text("Student 1",
                  "The frogs declined because of the trout. Trout eat tadpoles, so few young frogs survive to become "
                  "adults. The count fell only slightly while the pH dropped from 6.8 to 6.2, and it collapsed only "
                  "after the trout arrived. The eggs of this frog hatch normally in water as acidic as pH 5.5, so "
                  "the pond's acidity has not reached a harmful level."),
            _text("Student 2",
                  "The frogs declined because the water became more acidic. Acidic water damages frog eggs and slows "
                  "the growth of the algae that tadpoles eat. The damage builds up gradually, and adult frogs live "
                  "for several years, so a fall in the number of adults appears only some years after the acidity "
                  "begins to rise. Trout feed mostly in deep, open water, while tadpoles stay among the weeds in the "
                  "shallows, so trout eat few of them."),
        ],
        "questions": [
            ("conflicting_viewpoints", "scientist_claim",
             "According to Student 1, trout reduce the number of adult frogs mainly by:",
             ["eating tadpoles.", "eating adult frogs.", "making the water more acidic.",
              "eating the algae that tadpoles need."], 0,
             ["Correct. Student 1 says that trout eat tadpoles, so few young frogs survive to become adults.",
              "Student 1 does not say that trout eat adult frogs.", "Neither student says that trout change the pH.",
              "Algae are part of Student 2's explanation, and Student 2 does not say that trout eat them."],
             "Student 1: 'Trout eat tadpoles, so few young frogs survive to become adults.'"),
            ("conflicting_viewpoints", "main_difference",
             "The two students disagree most directly about:",
             ["whether the number of adult frogs fell between 2010 and 2020.",
              "whether trout were released into the pond in 2014.",
              "whether the pH of the pond changed.",
              "which change in the pond caused the decline."], 3,
             ["Both students accept the decline and try to explain it.",
              "Both students accept that trout were released.",
              "Both students accept that the water became more acidic.",
              "Correct. Student 1 blames the trout; Student 2 blames the acidity."],
             "The facts in Table 1 are common ground; the cause is what is disputed."),
            ("conflicting_viewpoints", "common_ground",
             "Both students would most likely agree that:",
             ["frog eggs are damaged in water of pH 6.0.", "trout eat large numbers of tadpoles.",
              "the fall in adult frogs reflects a problem that affects eggs or tadpoles.",
              "adult frogs live for only one year."], 2,
             ["Student 1 says the eggs hatch normally down to pH 5.5.",
              "Student 2 says that trout eat few tadpoles.",
              "Correct. Student 1 points to tadpoles being eaten; Student 2 points to damaged eggs and hungry tadpoles.",
              "Student 2 says adults live for several years, and Student 1 does not address it."],
             "Neither student says that adult frogs are being killed; both explain why fewer young frogs grow up."),
            ("conflicting_viewpoints", "supporting_evidence",
             "Which feature of Table 1 does Student 1 use to support the trout explanation?",
             ["The pH was lower in each survey than in the one before.",
              "The count fell far more from 2014 to 2016 than from 2010 to 2014.",
              "Only 18 adult frogs were counted in 2020.", "The pH in 2020 was 5.8."], 1,
             ["A steadily falling pH is the pattern Student 2's explanation relies on.",
              "Correct. From 2010 to 2014 the count fell by 19; from 2014 to 2016, after the trout arrived, it fell by 125.",
              "The low count is the thing to be explained; it does not favor either cause.",
              "Student 1 mentions pH only to say that it is not yet harmful."],
             "Student 1: the count 'fell only slightly' while the pH dropped 'and it collapsed only after the trout arrived.'"),
            ("conflicting_viewpoints", "weakening_finding",
             "Suppose that in a nearby pond with no trout, the pH fell from 6.8 to 5.8 over the same years and the "
             "number of adult frogs stayed nearly constant. This finding would most weaken the explanation of:",
             ["Student 2, because acidity rose there without a decline in frogs.",
              "Student 2, because it would show that trout were never in Marsh Pond.",
              "Student 1, because it would show that trout do not eat tadpoles.",
              "Student 1, because it would show that frogs cannot live without trout."], 0,
             ["Correct. If the same rise in acidity left frogs unharmed where there were no trout, acidity is an unlikely cause.",
              "A finding about another pond says nothing about whether trout were in Marsh Pond.",
              "A pond without trout cannot show what trout eat; and the finding fits Student 1's view.",
              "The frogs in the nearby pond did well without trout."],
             "The nearby pond has Student 2's cause without the effect, and lacks Student 1's cause."),
            ("conflicting_viewpoints", "new_observation",
             "Which of the following findings, if true, would best support Student 2's explanation?",
             ["Trout caught in Marsh Pond have stomachs full of tadpoles.",
              "Adult frogs are often seen at the edge of the pond's deep water.",
              "Trout grow faster in Marsh Pond than in other ponds.",
              "In laboratory tanks, far fewer eggs of this frog hatch at pH 6.0 than at pH 6.8."], 3,
             ["This would support Student 1 and contradict Student 2's claim that trout eat few tadpoles.",
              "Where adult frogs sit does not bear on eggs or acidity.",
              "How fast trout grow does not show what harmed the frogs.",
              "Correct. It would show that the pond's acidity is already harmful to eggs, as Student 2 claims and Student 1 denies."],
             "Student 2's explanation needs acidity at the pond's level to harm eggs; a hatching test at pH 6.0 would show it."),
        ],
    },
]
SETS += SETS2 + SETS3


def set_id(sset) -> str:
    return f"sci-{sset['id']}"


def stimulus(sset) -> dict:
    return {"type": "set", "title": sset["title"], "parts": [dict(p) for p in sset["parts"]]}


def tables(sset) -> list:
    return [p["table"] for p in sset["parts"] if p["type"] == "table"]


def build_sets() -> list:
    """Every set as {"id", "difficulty", "questions": [(skill, body), ...]}, in authored order."""
    out = []
    for sset in SETS:
        stim = stimulus(sset)
        questions = []
        for skill, subskill, prompt, options, ci, notes, why in sset["questions"]:
            tags = ["science", "science-set", KIND_TAG[sset["kind"]], *sset.get("tags", ()), SET_TAG_PREFIX + set_id(sset)]
            body = mc(prompt, list(options), ci, list(notes), subskill=subskill, qtype="data_interpretation",
                      explanation=why, est=EST_SECONDS, stimulus=stim, tags=tags)
            questions.append((skill, body))
        out.append({"id": set_id(sset), "file": f"set-{sset['id']}", "difficulty": sset["difficulty"],
                    "questions": questions})
    return out


# One more lesson screen per skill, on reading a passage set (ACT only).
SCREENS = {
    "data_representation": {
        "title": "Passages with several tables",
        "body": ("On the ACT, Science questions come in sets about one passage: an introduction and two or three "
                 "tables or figures. Skim the introduction to learn what was measured, then go to the questions; "
                 "each one names the table to use. When a question names two tables, find the value that links "
                 "them: the same temperature, the same trial, the same year."),
        "key_points": ["Read what each table measures, not every number.",
                       "The question names the table; go there.",
                       "For two tables, find the value they share."],
    },
    "experimental_design": {
        "title": "Several experiments, one passage",
        "body": ("A research passage describes two or three experiments. For each, find the one thing that was "
                 "changed and the one thing that was measured; everything else was held the same. A question "
                 "about a new trial is answered by combining them: if one experiment shows that a factor does "
                 "not matter, ignore it and read the answer from the experiment in which the other factor "
                 "changes."),
        "key_points": ["One factor changed, one result measured, the rest held the same.",
                       "A trial that two experiments share should give the same result in both.",
                       "A factor shown not to matter can be ignored."],
    },
    "conflicting_viewpoints": {
        "title": "Two explanations of the same facts",
        "body": ("Some passages give two students or scientists who explain the same facts differently. Before "
                 "the questions, put each view in one line and note what the two agree on. A finding supports a "
                 "view when that view predicted it. It weakens a view when it shows the view's cause without "
                 "the effect, or the effect without the cause."),
        "key_points": ["Put each view in one line.",
                       "Note what both accept; the questions ask about it.",
                       "Cause without effect, or effect without cause, weakens a view."],
    },
}
