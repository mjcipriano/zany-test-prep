"""A third half-dozen ACT Science passage sets (v3.21), written to fill what the others left out.

ACT's framework of February 2026 (docs/fact-checks/v321-act-science.md) puts one to three
passages on engineering and design in every form, asks that 15% to 24% of the questions need
some basic science the passage does not give, and draws passages from eleven clusters of topics.
The first twelve sets had no engineering passage, one on chemistry, and none on waves, heredity
or evolution. Here are two design passages (goals, limits, trade-offs), two on chemistry, one on
light, one on inheritance and one on how a trait evolved, in the mix of the test: two Data
Representation, three Research Summaries, one Conflicting Viewpoints.

The numbers follow from laws and constants that were looked up (Snell's law, the heats of
solution, the gas that a mass of magnesium gives) or are invented and say so in the notes; the
tests work the keys out again from the tables.
"""
from __future__ import annotations

import math

from . import figures as F
from .act_science_sets2 import _curves, _table, _text

ENGINEERING = "engineering-design"

# ---- light: Snell's law with the published indexes of water, window glass and diamond
INDEX = {"Water": 1.33, "Glass": 1.52, "Diamond": 2.42}
INCIDENCE = [0, 20, 40, 60, 80]


def refracted(n, incidence):
    return math.degrees(math.asin(math.sin(math.radians(incidence)) / n))


REFRACTED = {k: [round(refracted(n, a)) for a in INCIDENCE] for k, n in INDEX.items()}
SPEED = {k: f"{2.998 / n:.2f}" for k, n in INDEX.items()}

# ---- snapdragons: counts near 1:2:1 and 1:1, as chance gives them
CROSSES = {"1: red × white": (0, 122, 0), "2: pink × pink": (31, 60, 29), "3: red × pink": (58, 62, 0), "4: pink × white": (0, 57, 61)}
PIGMENT = {"Red": 100, "Pink": 51, "White": 2}

# ---- sand filter: the flow falls as 1/thickness (Darcy's law) and rises as the square of the grain size
SAND_DEPTH = {10: (22, "2.4"), 20: (11, "1.2"), 30: (6, "0.8"), 40: (3, "0.6")}
SAND_GRAIN = {"0.25": (1, "0.2"), "0.50": (6, "0.8"), "1.00": (19, "3.2")}

# ---- magnesium: 24.305 mg to the millimole, two of acid for each of metal, 24.47 mL of gas to the millimole at 25°C


def gas(mg, acid):
    """mL of hydrogen from a mass of magnesium in 20 mL of acid of this concentration (mol/L)."""
    return round(min(mg / 24.305, acid * 20 / 2) * 24.47, 1)


MG_MASS = [6, 12, 18, 24, 30, 36]
ACID = [0.02, 0.04, 0.06, 0.08, 0.10, 0.12]

# ---- hot pack: heats of solution (kJ/mol) and molar masses; all the heat stays in the solution


def warmed(kj_per_mol, molar_mass, grams):
    return round(20 - kj_per_mol * 1000 * grams / molar_mass / ((100 + grams) * 4.18))


SALTS = {"ammonium nitrate": (25.69, 80.04), "sodium chloride": (3.87, 58.44), "calcium chloride": (-81.3, 110.98)}
CACL2_GRAMS = [5, 10, 15, 20]
SLEEVES = {"none": ("0", 33), "cloth": ("0.3", 38), "foam": ("1.2", 40)}

SETS3 = [
    {
        "id": "bending-light", "kind": "DR", "title": "Light in Three Materials", "difficulty": "medium",
        "parts": [
            _text("Introduction",
                  "A ray of light that passes from air into another material changes direction at the surface. Both rays "
                  "are measured from the normal, a line at right angles to the surface: the angle of incidence is the "
                  "angle between the normal and the ray in air, and the angle of refraction is the angle between the "
                  "normal and the ray inside the material. Students measured both angles for three materials "
                  "(Figure 1). Table 1 gives the speed of light in each material."),
            _curves("Figure 1. Angles in three materials", "Angle of incidence (°)", "Angle of refraction (°)",
                    (0, 80, 20), (0, 60, 10), INCIDENCE, REFRACTED),
            _table("Table 1. Speed of light", ["Material", "Speed (10⁸ m/s)"], list(SPEED.items())),
        ],
        "questions": [
            ("data_representation", "figure_reading",
             "According to Figure 1, when the angle of incidence was 60°, the angle of refraction in glass was closest to:",
             ["21°.", "35°.", "41°.", "60°."], 1,
             ["This is the angle in diamond.", "Correct. The curve for glass is halfway between 30° and 40° at 60°.",
              "This is the angle in water.", "This is the angle of incidence, not the angle inside the glass."],
             "Go up from 60° to the curve for glass and across to the axis: about 35°."),
            ("trends_extrapolation", "trend_shape",
             "Based on Figure 1, as the angle of incidence increased in steps of 20°, the angle of refraction in water:",
             ["increased by about the same amount with each step.", "increased by a larger amount with each step.",
              "increased by a smaller amount with each step.", "increased, then decreased."], 2,
             ["The first step added about 15° and the last only about 7°.",
              "The steps get smaller: the curve is steepest at the left.",
              "Correct. The angle rose by about 15°, 14°, 12° and 7°: the curve bends over to the right.",
              "The curve for water never turns down."],
             "Read the curve for water at each step: about 0°, 15°, 29°, 41° and 48°. The rises shrink."),
            ("data_representation", "consistent_statement",
             "Which statement is consistent with Figure 1 and Table 1?",
             ["The slower light travels in a material, the smaller the angle of refraction.",
              "The faster light travels in a material, the smaller the angle of refraction.",
              "Light travels at one speed in all three materials but bends by different amounts.",
              "The angle of refraction in each material is greater than the angle of incidence."], 0,
             ["Correct. Light is slowest in diamond and fastest in water, and at every angle of incidence above 0° the angle of "
              "refraction is smallest in diamond and greatest in water.",
              "Light is fastest in water, where the angle of refraction is the greatest of the three.",
              "Table 1 gives three different speeds.",
              "At 40°, for example, the three angles of refraction are all below 30°."],
             "Put the materials in order of speed (diamond, glass, water) and then in order of angle: the order is the same."),
            ("trends_extrapolation", "interpolation",
             "Light travels at 1.69 × 10⁸ m/s in sapphire. Based on Figure 1 and Table 1, when the angle of incidence is 60°, "
             "the angle of refraction in sapphire is most likely:",
             ["less than 21°.", "between 21° and 35°.", "between 35° and 41°.", "greater than 41°."], 1,
             ["That would need light to be slower than in diamond, 1.24 × 10⁸ m/s.",
              "Correct. 1.69 lies between the speeds in diamond (1.24) and glass (1.97), so the angle should lie between theirs.",
              "That range lies between glass and water, but light is slower in sapphire than in either.",
              "That would need light to be faster than in water, 2.25 × 10⁸ m/s."],
             "Find where 1.69 falls in Table 1, between diamond and glass, and read those two curves at 60°: 21° and 35°."),
            ("trends_extrapolation", "proportional_reasoning",
             "The index of refraction of a material is the speed of light in empty space, 3.00 × 10⁸ m/s, divided by the speed "
             "of light in the material. Based on Table 1, the index of refraction of diamond is closest to:",
             ["0.4.", "1.2.", "1.8.", "2.4."], 3,
             ["This divides the speed in diamond by the speed in empty space, upside down.",
              "This is the speed in diamond in units of 10⁸ m/s, not a ratio.",
              "This subtracts the two speeds (3.00 − 1.24) instead of dividing them.",
              "Correct. 3.00 ÷ 1.24 is about 2.4."],
             "Divide: 3.00 × 10⁸ ÷ 1.24 × 10⁸ ≈ 2.4."),
            ("experimental_design", "hypothesis_support",
             "A student claimed that whenever the angle of incidence doubles, the angle of refraction doubles too. Do the "
             "results for water support this claim?",
             ["Yes; both angles increased together over the whole range.",
              "Yes; from 20° to 40° the angle of refraction rose from about 15° to about 29°.",
              "No; from 40° to 80° the angle of refraction rose only from about 29° to about 48°.",
              "No; the angle of refraction decreased as the angle of incidence increased."], 2,
             ["Increasing together is not the same as doubling together.",
              "That step is close to a doubling, but the claim says 'whenever', and it fails at larger angles.",
              "Correct. The angle of incidence doubled, but 48° is well short of twice 29°.",
              "The angle of refraction rose at every step."],
             "One clear case against the claim is enough. Double 40° to 80°: the angle in water goes from 29° to 48°, not 58°."),
        ],
    },
    {
        "id": "snapdragons", "kind": "DR", "title": "The Colors of Snapdragons", "difficulty": "hard",
        "parts": [
            _text("Introduction",
                  "The color of a snapdragon flower depends on a gene with two forms, or alleles. Allele R leads to red "
                  "pigment; allele r does not. Every plant has two copies of the gene, one from each parent. Botanists "
                  "made four crosses and counted the offspring of each color (Table 1). They also measured the red "
                  "pigment in the petals of each kind of flower (Table 2)."),
            _table("Table 1. Offspring of four crosses", ["Cross", "Red", "Pink", "White"], [[k, *v] for k, v in CROSSES.items()]),
            _table("Table 2. Red pigment in the petals, as a percent of that in a red flower", ["Flower", "Pigment (%)"],
                   list(PIGMENT.items())),
        ],
        "questions": [
            ("data_representation", "compare_entries",
             "According to Table 1, which crosses had at least one white offspring?",
             ["Cross 1 only", "Cross 2 only", "Crosses 2 and 4 only", "Crosses 1, 2 and 4 only"], 2,
             ["Cross 1 had a white parent, but all 122 of its offspring were pink.",
              "Cross 2 had 29 white offspring, but Cross 4 had white offspring too.",
              "Correct. The White column has 29 for Cross 2 and 61 for Cross 4, and 0 for the others.",
              "The White column has 0 for Cross 1."],
             "Read down the White column: 0, 29, 0, 61."),
            ("trends_extrapolation", "proportional_reasoning",
             "Based on Tables 1 and 2, the average amount of red pigment in the offspring of Cross 3 was closest to:",
             ["25%.", "50%.", "75%.", "100%."], 2,
             ["This is near the average for Cross 4, whose offspring were pink and white.",
              "This is the amount in a pink flower, but about half of the offspring were red.",
              "Correct. About half of the offspring were red (100%) and half pink (51%); the average is about 75%.",
              "This would need every offspring to be red."],
             "Cross 3 gave 58 red and 62 pink offspring, nearly equal numbers, so average 100% and 51%: about 75%."),
            ("experimental_design", "hypothesis_support",
             "The two copies of the gene in a pink-flowered plant are most likely:",
             ["both R, the allele for red pigment.", "one R and one r.", "both r, the allele without pigment.",
              "neither R nor r, but a third allele."], 1,
             ["Two copies of R would give a red flower.",
              "Correct. Pink plants arise from a red (RR) and a white (rr) parent, so they have one copy from each, and about half the pigment.",
              "Two copies of r would give a white flower, with almost no pigment.",
              "Each copy comes from a parent, and the parents have only R and r."],
             "In Cross 1 every offspring gets R from the red parent and r from the white one, and all are pink."),
            ("trends_extrapolation", "extrapolation",
             "Suppose Cross 2 were repeated and gave 400 offspring. The number with white flowers would most likely be closest to:",
             ["100.", "200.", "300.", "400."], 0,
             ["Correct. About a quarter of the offspring of Cross 2 were white (29 of 120), and a quarter of 400 is 100.",
              "About half of the offspring were pink, not white.",
              "About three-quarters had some red pigment; only a quarter had none.",
              "Most of the offspring of Cross 2 were red or pink."],
             "29 of 120 is close to one-fourth. One-fourth of 400 is 100."),
            ("experimental_design", "hypothesis_support",
             "A student claimed that in a pink plant the red and the white have mixed for good, like two paints. Which result best "
             "shows that this claim is wrong?",
             ["Cross 1, because a red and a white parent had only pink offspring",
              "Cross 3, because a red and a pink parent had red and pink offspring",
              "Cross 4, because a pink and a white parent had pink and white offspring",
              "Cross 2, because two pink parents had some red and some white offspring"], 3,
             ["Mixing would also give only pink here, so this result fits the claim.",
              "One parent was red, so the red offspring need not have come out of the pink parent alone.",
              "One parent was white, so the white offspring need not have come out of the pink parent alone.",
              "Correct. Pure red and pure white came back from pink parents, so the alleles had not mixed."],
             "Paints that have mixed cannot be separated. Two pink parents with red and white offspring show that the alleles stayed apart."),
            ("data_representation", "consistent_statement",
             "A grower wants a packet of seeds that will all grow into pink-flowered plants. Based on Table 1, the grower should cross:",
             ["two pink-flowered plants.", "a red-flowered and a pink-flowered plant.",
              "a pink-flowered and a white-flowered plant.", "a red-flowered and a white-flowered plant."], 3,
             ["Only 60 of the 120 offspring of Cross 2 were pink.", "Only 62 of the 120 offspring of Cross 3 were pink.",
              "Only 57 of the 118 offspring of Cross 4 were pink.", "Correct. All 122 offspring of Cross 1 were pink."],
             "Look for the row with zeros under Red and White: Cross 1."),
        ],
    },
    {
        "id": "muddy-water", "kind": "RS", "title": "A Filter for Muddy Water", "difficulty": "medium", "tags": [ENGINEERING],
        "parts": [
            _text("Introduction",
                  "Engineers are designing a filter for muddy river water that works without electricity. Water runs down "
                  "through a layer of sand in an upright pipe. The design has two requirements: the cloudiness of the "
                  "water, 80 units in the river, must come down to 5 units or less, and at least 0.5 L of water must come "
                  "through each minute. (The clear water still has to be disinfected before anyone drinks it.)\n\n"
                  "Experiment 1: Four layers of sand with grains 0.50 mm wide were tested. The layers differed in thickness.\n\n"
                  "Experiment 2: Three layers of sand, each 30 cm thick, were tested. The sands differed in grain size."),
            _table("Table 1. Results of Experiment 1", ["Thickness (cm)", "Cloudiness", "Flow (L/min)"],
                   [[k, *v] for k, v in SAND_DEPTH.items()]),
            _table("Table 2. Results of Experiment 2", ["Grain size (mm)", "Cloudiness", "Flow (L/min)"],
                   [[k, *v] for k, v in SAND_GRAIN.items()]),
        ],
        "questions": [
            ("experimental_design", "identify_variables",
             "Which factor was varied in Experiment 1 but held constant in Experiment 2?",
             ["The size of the sand grains", "The thickness of the sand layer", "The cloudiness of the river water",
              "The amount of water that came through each minute"], 1,
             ["This was held constant in Experiment 1 (0.50 mm) and varied in Experiment 2.",
              "Correct. Experiment 1 used layers of 10 to 40 cm; every layer in Experiment 2 was 30 cm thick.",
              "The river water was the same, 80 units, in both experiments.",
              "The flow was measured in both experiments, not set."],
             "Compare the two descriptions: the thickness changes in the first and stays at 30 cm in the second."),
            ("experimental_design", "experiment_comparison",
             "Which filter was tested in both Experiments 1 and 2?",
             ["20 cm of sand with 0.50 mm grains", "30 cm of sand with 0.25 mm grains",
              "30 cm of sand with 0.50 mm grains", "40 cm of sand with 0.50 mm grains"], 2,
             ["Every layer in Experiment 2 was 30 cm thick.", "Every sand in Experiment 1 had 0.50 mm grains.",
              "Correct. It appears in both tables with the same results, 6 units and 0.8 L/min.",
              "Every layer in Experiment 2 was 30 cm thick."],
             "Experiment 1 has 0.50 mm grains, Experiment 2 has 30 cm layers; the filter with both is in each table."),
            ("experimental_design", "engineering_design",
             "Based on Experiments 1 and 2, which filter met both of the design's requirements?",
             ["30 cm of sand with 0.25 mm grains", "30 cm of sand with 0.50 mm grains",
              "30 cm of sand with 1.00 mm grains", "40 cm of sand with 0.50 mm grains"], 3,
             ["The water was clear enough (1 unit), but only 0.2 L came through each minute.",
              "Enough water came through (0.8 L/min), but its cloudiness was 6 units, above the limit of 5.",
              "Water came through fast (3.2 L/min), but its cloudiness was 19 units.",
              "Correct. The cloudiness was 3 units and the flow 0.6 L/min."],
             "Check each filter against both requirements: 5 units or less, and 0.5 L/min or more. Only one passes twice."),
            ("experimental_design", "engineering_design",
             "When the engineers used sand with finer grains, they gained one thing and gave up another. Which statement "
             "describes this trade-off?",
             ["The water was clearer, but less of it came through each minute.",
              "More water came through each minute, but it was cloudier.",
              "The water was clearer, and more of it came through each minute.",
              "The water was cloudier, and less of it came through each minute."], 0,
             ["Correct. From 1.00 mm to 0.25 mm the cloudiness fell from 19 to 1 and the flow from 3.2 to 0.2 L/min.",
              "This is what happened with coarser grains.",
              "The flow fell as the grains became finer; nothing was gained without a cost.",
              "Finer grains made the water clearer, not cloudier."],
             "Read Table 2 upward, from coarse to fine: both numbers fall. One fall is wanted, the other is the price."),
            ("experimental_design", "predict_result",
             "If a 60 cm layer of sand with 0.50 mm grains were tested, it would most likely:",
             ["meet the requirement for cloudiness but not the one for flow.",
              "meet the requirement for flow but not the one for cloudiness.",
              "meet both requirements.", "meet neither requirement."], 0,
             ["Correct. Thicker layers gave clearer but slower water. At 40 cm the flow was already down to 0.6 L/min; at 60 cm it should be below 0.5.",
              "The cloudiness was already 3 units at 40 cm, and it fell with every added layer.",
              "The flow fell with each thicker layer and was only just enough at 40 cm.",
              "The cloudiness would be below 3 units, well within the limit."],
             "Continue both columns of Table 1. Thickness times flow is 24 in every row, so 60 cm gives about 0.4 L/min."),
            ("experimental_design", "engineering_design",
             "The engineers want water as clear as the 40 cm filter gives, but more of it each minute. Which design is most "
             "worth testing next?",
             ["20 cm of sand with 0.50 mm grains in the same pipe", "40 cm of sand with 0.50 mm grains in a wider pipe",
              "40 cm of sand with 1.00 mm grains in the same pipe", "40 cm of sand with 0.25 mm grains in the same pipe"], 1,
             ["This gives more water, but at 20 cm its cloudiness was 11 units.",
              "Correct. The water still passes through 40 cm of the same sand, and a wider layer lets more of it through at once.",
              "Coarser grains give more water, but cloudier water.",
              "Finer grains give clear water, but less of it."],
             "Thickness and grain size decide how clear the water is, so keep both and change something else: the width of the pipe."),
        ],
    },
    {
        "id": "magnesium-acid", "kind": "RS", "title": "Magnesium in Acid", "difficulty": "hard",
        "parts": [
            _text("Introduction",
                  "When magnesium is put in hydrochloric acid, the metal is used up and bubbles of gas form. In each trial, "
                  "students dropped a strip of magnesium into 20 mL of the acid at 25°C, collected the gas, and measured its "
                  "volume when the bubbling had stopped.\n\n"
                  "Experiment 1: Six masses of magnesium were tested in acid with a concentration of 0.10 mol/L.\n\n"
                  "Experiment 2: 36 mg of magnesium was tested in acid of six concentrations."),
            _table("Table 1. Results of Experiment 1", ["Magnesium (mg)", "Gas (mL)", "Metal left?"],
                   [[m, f"{gas(m, 0.10):.1f}", "yes" if m / 24.305 > 1 else "no"] for m in MG_MASS]),
            F.stimulus(F.line_graph("Figure 1. Results of Experiment 2", "Acid (mol/L)", "Gas (mL)", (0, 0.12, 0.02), (0, 30, 5),
                                    [("36 mg", list(zip(ACID, [gas(36, c) for c in ACID])))])),
        ],
        "questions": [
            ("trends_extrapolation", "trend_shape",
             "Based on Table 1, as the mass of magnesium increased from 6 mg to 36 mg, the volume of gas:",
             ["increased by the same amount with each step.", "increased steadily, then leveled off.",
              "increased, then decreased.", "stayed about the same."], 1,
             ["That holds only up to 24 mg; after that the volume hardly changed.",
              "Correct. The volume rose by about 6 mL a step up to 24.2 mL and then stayed at 24.5 mL.",
              "The volume never fell from one row to the next.",
              "The volume rose from 6.0 mL to 24.5 mL."],
             "The volumes are 6.0, 12.1, 18.1, 24.2, 24.5 and 24.5 mL."),
            ("experimental_design", "hypothesis_support",
             "In the last two trials of Experiment 1, some of the metal was left when the bubbling stopped. The best "
             "explanation is that:",
             ["the gas had escaped before it could be measured.", "magnesium does not react with acid at 0.10 mol/L.",
              "all of the acid had been used up.", "the strips of metal were too light to react."], 2,
             ["Lost gas would lower the volume; it would not leave metal behind.",
              "Magnesium did react at this concentration, in all six trials.",
              "Correct. The same 20 mL of acid could use up only about 24 mg of metal; any more had nothing left to react with.",
              "These were the two heaviest strips."],
             "A reaction stops when either of its ingredients runs out. The metal had not run out, so the acid had."),
            ("trends_extrapolation", "interpolation",
             "Based on Figure 1, if 36 mg of magnesium were put in 20 mL of 0.05 mol/L acid, the volume of gas would be closest to:",
             ["5 mL.", "7 mL.", "10 mL.", "12 mL."], 3,
             ["This is the volume at 0.02 mol/L.", "This is the volume halfway between 0.02 and 0.04 mol/L.",
              "This is the volume at 0.04 mol/L.",
              "Correct. 0.05 is halfway between 0.04 (about 10 mL) and 0.06 (about 15 mL), and the graph is a straight line."],
             "Read the line halfway between 0.04 and 0.06 mol/L: about 12 mL."),
            ("experimental_design", "predict_result",
             "If 48 mg of magnesium were tested in Experiment 1, the volume of gas would most likely be closest to:",
             ["24.5 mL.", "29.4 mL.", "36.3 mL.", "48.4 mL."], 0,
             ["Correct. From 30 mg on, all of the acid is used up, so more metal gives no more gas.",
              "This is the volume in Experiment 2 with stronger acid, 0.12 mol/L.",
              "This would need the volume to go on rising by 6 mL a step until 36 mg.",
              "This doubles the volume at 24 mg, as if there were acid enough for all the metal."],
             "The volume had stopped rising at 24.5 mL because the acid ran out. Adding metal does not add acid."),
            ("experimental_design", "experiment_comparison",
             "Which acid concentration in Experiment 2 gave the same conditions as one of the trials of Experiment 1?",
             ["0.06 mol/L", "0.10 mol/L", "0.12 mol/L", "None; the two experiments share no trial."], 1,
             ["Every trial of Experiment 1 used acid of 0.10 mol/L.",
              "Correct. 36 mg of magnesium in 0.10 mol/L acid is in both experiments, with 24.5 mL of gas in each.",
              "Every trial of Experiment 1 used acid of 0.10 mol/L.",
              "36 mg of magnesium in 0.10 mol/L acid was tested in both."],
             "Experiment 1 has one concentration, 0.10 mol/L, and its last trial used 36 mg, the mass in Experiment 2."),
            ("experimental_design", "hypothesis_support",
             "A burning splint held at the mouth of a tube of the gas made it burn with a pop. The gas was most likely:",
             ["carbon dioxide.", "oxygen.", "chlorine.", "hydrogen."], 3,
             ["Carbon dioxide puts a flame out; it does not burn.",
              "Oxygen makes a splint burn more brightly, but it does not burn with a pop.",
              "Chlorine is a yellow-green gas and does not burn with a pop.",
              "Correct. Hydrogen burns with a pop, and a metal in an acid sets it free."],
             "Magnesium takes the place of the hydrogen in hydrochloric acid, and hydrogen gas is given off."),
        ],
    },
    {
        "id": "hot-pack", "kind": "RS", "title": "A Pack That Heats Itself", "difficulty": "medium", "tags": [ENGINEERING],
        "parts": [
            _text("Introduction",
                  "Engineers are designing a pack to warm sore muscles. Squeezing it breaks a pouch, and a salt dissolves in the "
                  "100 mL of water in the pack. The water starts at 20°C. The design has three goals: the water must warm to "
                  "between 40°C and 45°C; after 20 minutes it must still be at 38°C or above; and the finished pack must be no "
                  "more than 1.5 cm thick.\n\n"
                  "Experiment 1: 10 g of each of three salts was dissolved, and the temperature farthest from 20°C was recorded.\n\n"
                  "Experiment 2: Four masses of calcium chloride were dissolved.\n\n"
                  "Experiment 3: Packs 1.0 cm thick with 15 g of calcium chloride were put in sleeves of two materials. One pack "
                  "had no sleeve."),
            _table("Table 1. Results of Experiment 1", ["Salt (10 g)", "Temp. (°C)"],
                   [[k, warmed(h, m, 10)] for k, (h, m) in SALTS.items()]),
            _table("Table 2. Results of Experiment 2", ["Calcium chloride (g)", "Temp. (°C)"],
                   [[g, warmed(*SALTS["calcium chloride"], g)] for g in CACL2_GRAMS]),
            _table("Table 3. Results of Experiment 3: the thickness that the sleeve adds, and the temperature after 20 minutes",
                   ["Sleeve", "Adds (cm)", "After 20 min (°C)"],
                   [[k, *v] for k, v in SLEEVES.items()]),
        ],
        "questions": [
            ("data_representation", "compare_entries",
             "Based on Table 1, which salt would be the best choice for a pack meant to cool an injury?",
             ["Ammonium nitrate", "Sodium chloride", "Calcium chloride", "Any of the three, since each changed the temperature"], 0,
             ["Correct. It took the water from 20°C down to 13°C, the lowest temperature in the table.",
              "It cooled the water by only 1°C.", "It warmed the water, to 36°C.",
              "Calcium chloride warmed the water; only two of the salts cooled it."],
             "The water began at 20°C. Look for the temperature farthest below that: 13°C."),
            ("experimental_design", "identify_variables",
             "Which factor did the engineers vary in Experiment 2?",
             ["The kind of salt", "The mass of the salt", "The volume of the water", "The starting temperature of the water"], 1,
             ["The salt was calcium chloride in every trial of Experiment 2.",
              "Correct. Masses of 5, 10, 15 and 20 g were dissolved.",
              "The volume was 100 mL in every trial.", "The water started at 20°C in every trial."],
             "The first column of Table 2 shows what was changed: the mass of calcium chloride."),
            ("experimental_design", "engineering_design",
             "Based on Experiments 1 and 2, which of the following meets the first goal, water between 40°C and 45°C?",
             ["10 g of sodium chloride", "10 g of calcium chloride", "15 g of calcium chloride", "20 g of calcium chloride"], 2,
             ["This left the water at 19°C.", "This warmed the water to only 36°C.", "Correct. This warmed the water to 43°C.",
              "This warmed the water to 49°C, hotter than the design allows."],
             "Check each temperature against both ends of the range: 19°C and 36°C are too low, 49°C is too high."),
            ("trends_extrapolation", "interpolation",
             "Based on Table 2, if 12 g of calcium chloride were dissolved, the water would most likely warm to:",
             ["less than 36°C.", "between 36°C and 43°C.", "between 43°C and 49°C.", "more than 49°C."], 1,
             ["10 g already gave 36°C, and more salt gave a higher temperature.",
              "Correct. 12 g lies between 10 g (36°C) and 15 g (43°C).",
              "That range lies between the results for 15 g and 20 g.", "20 g gave 49°C, and 12 g is less than that."],
             "12 g falls between the rows for 10 g and 15 g, so the temperature falls between 36°C and 43°C."),
            ("experimental_design", "engineering_design",
             "Based on Experiment 3, which design meets the goals for time and for thickness?",
             ["No sleeve, because the pack is then only 1.0 cm thick",
              "The foam sleeve, because its pack was the warmest after 20 minutes",
              "Either sleeve, because both packs were at 38°C or above after 20 minutes",
              "The cloth sleeve, because its pack was at 38°C after 20 minutes and 1.3 cm thick"], 3,
             ["Thin enough, but without a sleeve the water was down to 33°C.",
              "Warm enough, but 1.0 + 1.2 = 2.2 cm is thicker than the 1.5 cm allowed.",
              "Both were warm enough, but the pack in foam was 2.2 cm thick.",
              "Correct. 38°C meets the goal for time, and 1.0 + 0.3 = 1.3 cm is within the limit."],
             "Add the 1.0 cm of the pack to each sleeve, then check both goals. Foam holds the heat better but makes the pack too thick."),
            ("experimental_design", "predict_result",
             "Skiers may use the pack outdoors, with the water starting at 0°C. Based on Experiment 2, 15 g of calcium chloride "
             "would then warm the water to about:",
             ["0°C.", "13°C.", "23°C.", "43°C."], 2,
             ["The salt gives off heat as it dissolves, whatever the starting temperature.",
              "This is the temperature that ammonium nitrate gave, starting from 20°C.",
              "Correct. The same salt warmed the water by 23°C, from 20°C to 43°C, so from 0°C it would reach about 23°C.",
              "This is the temperature reached from a start of 20°C."],
             "The heat given off depends on the salt and its mass, so the rise is the same: 43 − 20 = 23 degrees. The pack would miss its first goal."),
        ],
    },
    {
        "id": "giraffe-neck", "kind": "CV", "title": "The Neck of the Giraffe", "difficulty": "hard",
        "parts": [
            _text("Introduction",
                  "The neck of a giraffe is far longer than that of its closest living relative, the okapi. Where giraffes live, "
                  "antelopes such as the kudu eat leaves from the same trees, but only up to a height of about 2 m. Table 1 "
                  "gives observations of adult giraffes in one reserve: the mass of leaves in a bite at three heights, and the "
                  "share of their feeding time that females and males spent at each height. Two students explain how the long "
                  "neck came about."),
            _table("Table 1. Giraffes feeding at three heights", ["Height (m)", "Bite (g)", "Females (%)", "Males (%)"],
                   [["up to 2", "0.7", 53, 24], ["2 to 3", "1.3", 33, 35], ["above 3", "1.9", 14, 41]]),
            _text("Student 1",
                  "The neck became longer because it lets a giraffe reach food. Low on the trees many animals compete for "
                  "leaves, and a bite holds little. Higher up only giraffes can reach, and a bite holds more. In dry years, "
                  "giraffes with slightly longer necks ate better, lived longer and left more young, which inherited long "
                  "necks. Over a great many generations necks became longer."),
            _text("Student 2",
                  "The neck became longer because males fight with it. A male swings his neck and strikes his rival with his "
                  "heavy head, and the winner mates with the females nearby. Males with longer necks won more fights and "
                  "fathered more young, which inherited long necks. If the neck were mainly for reaching food, giraffes would "
                  "feed with it raised, yet females spend more than half of their feeding time low enough for a kudu."),
        ],
        "questions": [
            ("conflicting_viewpoints", "scientist_claim",
             "According to Student 2, males with longer necks left more young because they:",
             ["got more leaves in each bite.", "won more fights with other males.", "lived longer in dry years.",
              "could see lions from farther away."], 1,
             ["Bites of leaves are part of Student 1's explanation.",
              "Correct. Student 2 says that the winner of a fight mates with the females nearby.",
              "Living longer in dry years is part of Student 1's explanation.", "Neither student mentions lions."],
             "Student 2's third sentence: males with longer necks 'won more fights and fathered more young.'"),
            ("conflicting_viewpoints", "common_ground",
             "Both students would most likely agree that:",
             ["young giraffes inherited the length of their necks from their parents.",
              "giraffes with longer necks lived longer than other giraffes.",
              "adult giraffes feed mainly on leaves more than 3 m high.",
              "the long neck is of use to males only."], 0,
             ["Correct. Both say that the giraffes with long necks left more young and that the young inherited long necks.",
              "Only Student 1 says this; for Student 2 it is fights that matter.",
              "Table 1 shows less than half of the time spent there, by males and by females.",
              "Student 1 says that the neck helps any giraffe reach food."],
             "Both explanations need the trait to pass from parent to young; they differ on why it was an advantage."),
            ("conflicting_viewpoints", "supporting_evidence",
             "Which feature of Table 1 best supports Student 1's explanation?",
             ["Females spent 53% of their feeding time at heights up to 2 m.",
              "Males spent more of their feeding time above 3 m than females did.",
              "A bite held the most leaves above 3 m.",
              "Both females and males fed at all three heights."], 2,
             ["This is Student 2's evidence that the neck is not mainly for reaching food.",
              "A difference between males and females does not follow from an explanation that applies to both.",
              "Correct. Student 1 says that a giraffe gains by reaching high, where a bite holds more: 1.9 g against 0.7 g.",
              "Feeding at every height does not show an advantage in reaching high."],
             "Student 1 needs high leaves to be worth reaching. The Bite column shows it: 0.7, 1.3 and 1.9 g."),
            ("conflicting_viewpoints", "weakening_finding",
             "Suppose that females' necks were found to be just as long, for the size of the body, as males' necks. This finding "
             "would most weaken the explanation of:",
             ["Student 1, because females have to reach food too.",
              "Student 2, because females do not fight with their necks.",
              "Student 1, because females feed low more often than males do.",
              "Student 2, because it would show that males do not fight."], 1,
             ["Females need food as males do, so equal necks are what Student 1 would expect.",
              "Correct. If necks grew long as weapons for males, females would not be expected to have necks as long.",
              "Where females feed is in Table 1 already; the finding is about the length of their necks.",
              "The length of females' necks says nothing about whether males fight."],
             "Ask who gains from a long neck. For Student 1 it is every giraffe; for Student 2 it is the males that fight."),
            ("conflicting_viewpoints", "new_observation",
             "Suppose that in a long drought the adult giraffes with the longest necks died at a higher rate than the others. "
             "This finding would most likely:",
             ["support Student 1, because droughts are when the length of the neck matters.",
              "support both students, because both expect long necks to be an advantage.",
              "weaken Student 2, because males do not fight during droughts.",
              "weaken Student 1, because Student 1 says that long necks help giraffes through dry years."], 3,
             ["The length mattered, but in the wrong direction: long necks did worse.",
              "Student 2's advantage is in fights and not in droughts, and Student 1 predicts the opposite of the finding.",
              "Nothing in the finding is about fights.",
              "Correct. Student 1 predicts that long-necked giraffes eat better and survive when leaves are scarce."],
             "Turn the explanation into a prediction. Student 1's is that long necks survive dry years better; the finding is the reverse."),
            ("conflicting_viewpoints", "shared_assumption",
             "A third student says: 'Giraffes stretched their necks to reach high leaves, and their young were born with the "
             "stretched necks.' Students 1 and 2 would most likely both reject this because:",
             ["giraffes do not in fact eat the leaves high in the trees.",
              "giraffes are born with necks that are short for the size of the body.",
              "stretching a neck by several centimeters would take a whole lifetime or more.",
              "a change that an animal makes in its body by use is not passed on to its young."], 3,
             ["Table 1 shows giraffes feeding above 3 m, and both students accept it.",
              "Neither student says anything about the necks of newborn giraffes.",
              "How long it takes is not the problem; the change would still not be inherited.",
              "Correct. Both explain the neck by differences that giraffes were born with and that some passed on more often than others."],
             "In both explanations, giraffes differ from birth, some leave more young, and the young inherit the difference. That is natural "
             "selection; a neck stretched by use is not inherited."),
        ],
    },
]
