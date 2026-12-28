# v3.21: ACT Science, checked claim by claim (28 December 2026)

Scope: the scenarios and viewpoint passages of `tools/content_gen/science_gen.py` (their first check against
sources), the twelve older passage sets, the six new sets of `act_science_sets3.py`, the four lessons, and ACT's own
description of the section.

How to read the last column. **page**: a page was opened and says so. "W:" is the English Wikipedia article of that
title, read as wikitext on the day. **search**: only the summary of a web search says so; the page was not opened.
**memory**: not looked up. The data themselves are invented; what was checked is whether nature could give them.

## What ACT says about the section

"Design Framework for the ACT Enhancements" (ACT Research, R2519, February 2026) and the Exam Sections & Structure
page of act.org, both read as text.

- 40 questions in 40 minutes: 34 scored in six passages and a seventh passage of six that is being tried out.
- Reporting categories by scored questions: Interpretation of Data 13 to 17, Scientific Investigation 6 to 11,
  Evaluating Scientific Arguments and Models with Evidence 8 to 13. Skill areas in Table 1.12.
- Formats: two Data Representation, three Research Summaries, one Conflicting Viewpoints.
- Every form has at least one passage each of biology (two), physics, chemistry, and Earth and space science.
- New in the enhanced test: one to three passages on **engineering and design**, and 5 to 8 questions (15% to 24%)
  that need **background knowledge**. Our first twelve sets had no engineering passage; `act_science_sets3.py` has two.
- Topics are sampled from the eleven clusters of the national science standards (Table 1.14). We had none on waves,
  heredity or evolution.

## Numbers that were wrong, and are changed

| Scenario | It said | Now | Rests on |
|---|---|---|---|
| Catalyst and reaction time | hydrogen peroxide with **no** catalyst stops bubbling after 150 to 300 s | no zero trial; time falls as one over the mass, 0.1 to 0.6 g | page, W: Catalysis (manganese dioxide makes it "much more rapid"); search (rate rises with the mass of powder, chemguide.co.uk). The solution alone loses about 1% a year: search (Solvay, Evonik) |
| Wind turbine | 0.5 m blades giving 0.8v³ W and more, above what the wind holds | 1.2 m and 1.7 m blades at about 0.35 of the power in the wind | page, W: Betz's law (at most 59.3%), Wind turbine (power goes as the cube of the speed) |
| Dissolved oxygen | a parabola that gave 8.8 mg/L at 30°C | the published values, 12.8 to 7.6 mg/L; sea water 0.79 to 0.83 of that | `docs/fact-checks.md` for 5 to 25°C (page); search for sea water (8.26 and 6.72 mg/L at 25°C) and for 30°C (7.54, San Diego State University table) |
| Tire pressure | the gauge reading proportional to the absolute temperature | gauge reading = absolute pressure less that of the air outside | page, W: Gay-Lussac's law; search (about 1 psi for 10°F, AAA) |
| Titration | "0.10 M base" beside volumes that a 0.10 M base would not give | Base 1, and Base 2 twice as concentrated | worked out |
| Fertilizer | bean seedlings growing best at 12 to 18 g/L | best at 2.4 to 3.4 g/L, range 0 to 5 g/L | search (1.0 g/L used in a study of bean seedlings; beans are sensitive to salt); the exact best value is not confirmed |
| Launch angle | a denser ball going farther from the same spring | the spring compressed 4 cm or 5 cm | worked out (range goes with the energy, that is with the square of the compression) |
| Song pitch | songs lower in forest than in grassland | condition removed | search: two studies of about 500 genera and 5,085 species (Scientific Reports 2021, Ecology Letters 2020) found body mass matters and habitat does not |
| Pendulum in water | period 12% to 25% longer | 9% to 14% | worked out for steel, zinc and brass with the added mass of the water: 10% to 12% |
| Braking on a wet road | the whole stopping distance 30% to 60% longer | only the braking part, not the distance covered while reacting | page, W: Braking distance (reaction and braking parts; friction lower on wet asphalt) |
| Lake in September | deep water cooler too | the surface cools, the deep water hardly | page, W: Hypolimnion, Lake stratification |
| Ocean salinity near a river | fresher at every depth down to 600 m, 5 km from shore | fresher near the surface only | page, W: Halocline (fresh water lies over salt); that 600 m down the river no longer matters: memory |
| Speaker "at half volume" | half the intensity | half the power, half the intensity | worked out |
| Enzyme 10°C warmer | 1.3 to 1.6 times as active | 1.6 to 2.0 times | page, W: Q10 (2 to 3 for most biological systems) |
| 300 kg in a car | 10% to 20% less far on a liter | 5% to 10% | search, fueleconomy.gov (100 pounds, about 1%) |
| Radish seeds | 15% to 30% sprout unsoaked after 5 days | after 2 days | search (official radish tests count sprouts on days 4 and 6, so after 2 days many have not sprouted); the exact share: memory |
| Salt in boiling water | "30 g of salt", volume not said, +0.4 to 0.9°C | 30 g in each liter, +0.45 to 0.6°C | worked out (0.512°C per molal, two ions) |

Also: "twice as great" and percent changes are no longer asked of temperatures in °C or of pH, whose zero is not none.

## Scenarios that agree

| Scenario | What had to be true | Basis |
|---|---|---|
| Pendulum; bob mass | T = 2π√(L/g), independent of the mass | page, W: Pendulum |
| Solubility | rises with temperature for most salts; 133 g/L at 0°C for potassium nitrate | page, W: Solubility, Potassium nitrate; stirring changes the rate and not the amount: search (American Association of Chemistry Teachers) |
| Antibiotic | fewer colonies at higher concentration | page, W: Minimum inhibitory concentration |
| Boiling point and altitude | about 1°F lower for each 500 ft | page, W: High-altitude cooking |
| Spring; Ohm; syringe; falling ball | Hooke's law; V = IR; pressure inversely as the volume; all masses fall alike | page, W: Hooke's law, Ohm's law, Boyle's law, Free fall |
| Sound | intensity as one over the distance squared | page, W: Inverse-square law |
| Frogs | bullfrogs harm native amphibians | page, W: American bullfrog |
| Battery | 1.50 to 1.65 V when new, falling steadily, about 0.9 V when spent | page, W: Alkaline battery; lower in the cold: search (Energizer's alkaline handbook) |
| Erosion | more runoff energy on a steeper slope | page, W: Soil erosion, Universal Soil Loss Equation |
| Photosynthesis | rises with light, levels off; more with more CO₂ | page, W: Photosynthesis (depends on both; land plants are light-saturated below half of full sunlight) |
| Seeds | soaking wakes a seed; too long under water starves it of oxygen | page, W: Germination (waterlogged soil) |
| Cooling; insulation | loss proportional to the difference in temperature | page, W: Newton's law of cooling |
| Fuel | cars go farthest on a liter at 40 to 50 mph (64 to 80 km/h) | page, W: Fuel economy in automobiles |
| Knapweed | spreads as native grasses decline | page, W: Centaurea stoebe (invasive); search (density up sixfold in four years at a Montana site) |
| Decay | constant half-life | page, W: Half-life |
| River | more runoff from wet soil | search (USGS, 122 watersheds) |
| Glacier; seismic; paramecium | tens of meters a year; shaking weaker with distance; S-shaped growth | page, W: Retreat of glaciers since 1850, Logistic function; search (U.S. Geological Survey: amplitude falls with distance) |
| Glucose | peak within an hour or so, lower for foods digested slowly | page, W: Glycemic index; search (peak after 45 to 70 minutes at 120 to 145 mg/dL in people without diabetes) |
| Yeast; bread | carbon dioxide from sugar; faster when warm, slower when too hot | page, W: Baker's yeast; search (most gas near 35°C in several student experiments, one at 45°C) |
| Mayflies | nymphs show clean, highly oxygenated water; fewer on sand than on gravel | page, W: Mayfly; search (Idaho and Oregon stream studies) |
| Heart rate | rises with effort; lower after training | page, W: Heart rate (resting rates); search (linear with submaximal running speed) |
| Crickets | about 7 chirps a minute for each °C | page, W: Dolbear's law: T = 50 + (N − 40)/4 in °F, which is N = 7.2T − 32 in °C; the drawn lines lie around it |
| Tread | 8 mm when new; rough roads wear tires faster | search (8 mm; "extreme tire wear" on gravel, a highway research board paper) |
| Titration curve | pH jumps at the equivalence point | worked out for a strong acid and base |
| Airplane drag | induced drag falls with speed, parasitic drag rises | page, W: Drag (physics) |
| Amylase | fastest near 37°C; iodine turns blue-black in starch | search (several laboratory guides) |
| Aluminum, iron | 2.70 and 7.87 g/cm³ | page, W: Aluminium; W: Density (iron 7,870 kg/m³) |

## The viewpoint passages

Real debates were read against these pages: W: Cretaceous–Paleogene extinction event (10 to 15 km asteroid, iridium,
Deccan Traps), Outgassing, Origin of water on Earth (deuterium), Millennium Bridge, Vortex shedding, Till,
Imbrication, Glacial striation, Urban heat island, Origin of the Moon (isotopes, small core, few volatiles, capture),
Milankovitch cycles, Ice core, Bird migration ("nocturnal migrants minimize depredation, avoid overheating and can feed
during the day"), Chytridiomycosis, Decline in amphibian populations, Autumn leaf color, Sinkhole, Coral bleaching,
Monarch butterfly (milkweed, logging, insecticides), Soil salinity, Diel vertical migration, Water on Mars, Atmosphere
of Mars, Sailing stones, Wetland methane emissions, Permafrost, Mountain pine beetle, Bark beetle, Eutrophication,
Zander. From searches: bees lose a magnetic sense to a strong magnet and carry magnetite in the abdomen (Scientific
Reports 2016, and a 2017 study); 30% to 99% of early Mars's water may be in the crust (Scheller and others, Science, 2021).
Also read: Barley (tolerant of salt), Ethane (1% to 6% of natural gas), Autumn leaf color (brighter light, more red). The
energy-saving view of plankton is a real one that most biologists now reject (search); the passage gives it as one of two
views and does not say which is right.

Changed: the bees (kept in the dark, they set off in the **right** direction although the sun has moved, because they
allow for the time; the passage said the direction was "shifted by the amount the sun has moved"; search, the time-compensated
sun compass, and W: Sun compass in animals); Autumn colors (Scientist 1 said red is "revealed, not made" and in the next breath that it forms from trapped
sugars); the marsh (frozen ground "thawing from below as the climate warms"; methane "thousands of years" old with
"almost no radioactive carbon", now tens of thousands); the monarchs (the finding keyed for Scientist 2, winter deaths,
showed a loss **before** winter); the pebbles (rock "from mountains far upstream" fits a glacier as well as a river).

## The new passage sets

| Set | Facts | Basis |
|---|---|---|
| Light in three materials | indexes 1.33, 1.52, 2.42; sapphire 1.77; Snell's law | page, W: Refractive index |
| Snapdragons | red × white gives pink, less pigment, alleles not blended | page, W: Dominance (genetics) |
| Muddy water | flow through sand as the area over the thickness; finer sand cleans better | page, W: Darcy's law; search (sand filter guides; Hazen's formula, flow as the square of the grain size). The limits of the design are the passage's own |
| Magnesium in acid | gives hydrogen; 24.3 g/mol; 24.47 L/mol at 25°C | page, W: Magnesium; the "pop" test: search (several school chemistry guides) |
| Hot pack | heats of solution +25.69 (ammonium nitrate), +3.87 (sodium chloride), −81.3 kJ/mol (calcium chloride) | page, W: Enthalpy change of solution; calcium chloride: search (a LibreTexts table) and W: Calcium chloride (used in heating pads) |
| Giraffe | kudu feed up to about 2 m; bigger bites high up; males fight with their necks; long-necked adults died more in a drought (2010 study) | page, W: Giraffe; that females feed low: search (Simmons and Scheepers 1996) |

## The older passage sets

`lake-oxygen`, `planets`, `pendulum`, `tanner-boulders`: confirmed earlier, `docs/fact-checks.md`. The others, now:
- `sliding-block`: page, W: Friction (proportional to the load, not to the area; most dry pairs 0.3 to 0.6). The low values
  for ice and waxed wood: memory.
- `duckweed`: page, W: Lemnoideae (fronds; takes up nitrogen), Chlorophyll (reflects green light); search (faster growth with
  suitable nitrate, frond counts as the usual measure). The size of the effect of color: invented.
- `fizzing-tablets`: page, W: Alka-Seltzer (bicarbonate and citric acid give off carbon dioxide).
- `drying-soils`: page, W: Permanent wilting point; search (Cornell, Minnesota: sand 3% to 10%, loam 9% to 15%, clay about 20%;
  the passage has 26% for clay, at the top of what soils guides give).
- `two-harbors`: page, W: Tide (about twice a day; the passage uses 12 hours for 12 h 25 min).
- `yeast`: page, W: Baker's yeast; search (most gas near 35°C).
- `insulation`: page, W: Newton's law of cooling, List of thermal conductivities (foam and cotton low, metals high).
- `marsh-frogs`: search (acid water harms frog eggs, more so in very acid ponds); page, W: Acid rain (frogs stand more acid water
  than trout). The pond, the frog and its limit of pH 5.5 are the passage's own.

The four families on the purpose of a step rest on W: Scientific control, Observational error (random errors are reduced by repeated
measurements, constant ones are not), Dependent and independent variables.
