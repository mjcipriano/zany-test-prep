"""ACT Science question generators.

ACT Science tests scientific *reasoning* over short descriptions of
experiments and their data, not memorised facts. This module covers four
skills:

* ``data_representation``  -- read a table or scatter figure: look up a value,
  spot which variable rose or fell, find the greatest/least entry, compare two
  entries, pick the statement the data support.
* ``trends_extrapolation`` -- describe the shape of a trend, interpolate
  between rows, extrapolate beyond them, reason about doubling, find where two
  series cross or a target value is reached.
* ``experimental_design``  -- research summaries: independent / dependent /
  controlled variables, why a control was used, what changed between two
  experiments, which design tests a new hypothesis, what the results support.
* ``conflicting_viewpoints`` -- authored Scientist 1 / Scientist 2 passages
  with questions about what each would agree with, common ground, supporting
  evidence, the effect of a new observation and the main point of difference.

Every table is COMPUTED from a templated scenario in :data:`SCENARIOS` (a
value function plus sensible rounding), so each answer is provably correct
and the unit tests can recompute it from the emitted table. Families attach a
compact ``answer_verification`` spec (``science:<kind>;k=v;...``) that the
tests use to do exactly that.

Contract: ``FAMILIES[skill][difficulty]`` is a list of
``fn(rng, difficulty) -> body`` (see registry.py). Families that draw from a
limited authored pool are flagged ``fn.small_space = True``.
"""
from __future__ import annotations

import functools
import math
import re
import random

from .util import count as _count, mc, shuffle_with_correct

SUBSKILLS = {
    "data_representation": [
        "table_lookup", "trend_direction", "extreme_value", "compare_entries",
        "consistent_statement", "figure_reading",
    ],
    "trends_extrapolation": [
        "trend_shape", "interpolation", "extrapolation",
        "proportional_reasoning", "series_crossing",
    ],
    "experimental_design": [
        "identify_variables", "control_purpose", "experiment_comparison",
        "design_change", "hypothesis_support", "predict_result",
        "engineering_design",             # asked in the passage sets only (act_science_sets3.py)
    ],
    "conflicting_viewpoints": [
        "scientist_claim", "common_ground", "supporting_evidence",
        "new_observation", "main_difference", "shared_assumption", "weakening_finding",
    ],
}

QT_TABLE = "data_interpretation"
QT_PASSAGE = "passage_reading"
QT_MC = "multiple_choice"


# --------------------------------------------------------------------------- #
# Scenario library
# --------------------------------------------------------------------------- #
# Each scenario describes one templated experiment. Keys:
#   id, title, summary        -- labels for captions
#   x = (name, unit), xs      -- independent variable and its grid of values
#   x_desc / x_short          -- prose forms ("the length of the string")
#   series                    -- [{name, unit, desc, short, shape, fn}] (1 or 2)
#   dec                       -- decimals to round values to
#   params(rng)               -- draws the value-function parameters
#   method                    -- procedure text
#   controlled, unrelated     -- phrases for variable-identification items
#   cond / null_cond          -- a second experimental condition (optional):
#       var, labels (2), phrases (a sentence on Experiment 1; what Experiment 2 was
#       "repeated ..." with), factor=(lo,hi), offset=(lo,hi) or
#       pmod(p, rng) -> p2, numeric (bool), mid (phrase for a value between)
#   zero_ok                   -- the x = 0 row is a genuine control
#   loose                     -- which of ``controlled`` the method leaves open, so that a
#                                sentence saying they changed contradicts nothing
#   rep                       -- how measurements were repeated, as "they ..." and "why did they ..."
#   seen                      -- x was observed or was time; nobody "set" it
def _S(**kw):
    return kw


def _strong_acid_ph(x, ve):
    """pH of 25 mL of a strong acid after x mL of a base as concentrated (0.1 mol/L); ve mL neutralize it."""
    d = 0.1 * (ve - x) / (25 + x)
    return -math.log10((d + math.sqrt(d * d + 4e-14)) / 2)


def _quad_peak(base, k, xp):
    """Rise-then-fall curve peaking near x = xp (asymmetric for xp off-grid)."""
    return lambda x: base + k * x - (k / (2.0 * xp)) * x * x


SCENARIOS = [
    _S(id="pendulum", title="Pendulum Period",
       summary="Period of a pendulum measured at several string lengths.",
       x=("Length of string", "cm"), xs=[20, 40, 60, 80, 100, 120],
       x_desc="the length of the string", x_short="string length",
       y=("Period", "s"), y_desc="the period of the pendulum", y_short="period",
       shape="inc", dec=2,
       params=lambda r: {"g": r.uniform(9.65, 9.98)},
       fn=lambda x, p: 2 * math.pi * math.sqrt(x / 100.0 / p["g"]),
       method=("Students hung a metal bob from a string, pulled the bob 10° to "
               "one side, and released it. They timed 10 complete swings with a "
               "stopwatch and divided by 10 to find the period. The procedure was "
               "repeated for several string lengths."),
       controlled=["the angle from which the bob was released", "the mass of the bob",
                   "the type of string"], loose=(1, 2),
       rep=("timed 10 complete swings and divided by 10, rather than timing a single swing",
            "time 10 complete swings and divide by 10 rather than time a single swing"),
       unrelated="the color of the bob",
       cond=dict(var="the medium the bob swung through", labels=("air", "water"),
                 phrases=("The bob swung in air.",
                          "with the bob swinging in a tank of water"),
                 factor=(1.09, 1.14)),
       null_cond=dict(var="the mass of the bob", labels=("50 g bob", "100 g bob"),
                      phrases=("The bob had a mass of 50 g.",
                          "with a 100 g bob"))),
    _S(id="fertilizer", title="Fertilizer and Plant Growth",
       summary="Average height of bean seedlings after 4 weeks at several fertilizer concentrations.",
       x=("Fertilizer concentration", "g/L"), xs=[0, 1, 2, 3, 4, 5],
       x_desc="the fertilizer concentration", x_short="fertilizer concentration",
       y=("Seedling height", "cm"), y_desc="the height of the seedlings",
       y_short="seedling height", shape="peak", dec=1,
       params=lambda r: {"base": r.uniform(10, 16), "k": r.uniform(4.5, 7.5),
                         "xp": r.choice([2.4, 2.6, 3.2, 3.4])},
       fn=lambda x, p: _quad_peak(p["base"], p["k"], p["xp"])(x),
       method=("Students planted bean seeds in identical pots of potting soil and "
               "watered each pot with 100 mL of fertilizer solution every other day"
               ". After 4 weeks they measured the height of each seedling. Each "
               "concentration was tested with five pots, and the average height was "
               "recorded."),
       controlled=["the volume of solution given to each pot", "the type of soil",
                   "the hours of light each day"], loose=(1, 2),
       rep=("tested each concentration with five pots and recorded the average height",
            "test each concentration with five pots and record the average height"),
       unrelated="the color of the pots", zero_ok=True,
       cond=dict(var="the hours of light per day", labels=("6 h of light", "10 h of light"),
                 phrases=("The plants got 6 hours of lamp light per day.",
                          "with 10 hours of lamp light per day"),
                 factor=(1.15, 1.30), numeric=True, mid="8 hours of light per day")),
    _S(id="solubility", title="Solubility and Temperature",
       summary="Mass of a salt that dissolves in 100 g of water at several temperatures.",
       x=("Water temperature", "°C"), xs=[0, 20, 40, 60, 80, 100],
       x_desc="the temperature of the water", x_short="water temperature",
       y=("Mass dissolved", "g"), y_desc="the mass of salt that dissolved",
       y_short="mass dissolved", shape="inc", dec=0,
       params=lambda r: {"a": r.uniform(12, 20), "b": r.uniform(0.25, 0.5),
                         "c": r.uniform(0.012, 0.02)},
       fn=lambda x, p: p["a"] + p["b"] * x + p["c"] * x * x,
       method=("Students heated 100 g of distilled water to a set temperature in a "
               "beaker and added the salt one gram at a time, stirring after each "
               "addition, until no more would dissolve. They recorded the total mass "
               "dissolved at each temperature."),
       controlled=["the mass of water", "the purity of the water",
                   "the time allowed for dissolving",
                   "the size of the salt crystals"], loose=(2, 3),
       unrelated="the shape of the beaker",
       cond=dict(var="the salt used", labels=("Salt A", "Salt B"),
                 phrases=("The salt was Salt A.",
                          "with Salt B"), factor=(0.55, 0.75)),
       null_cond=dict(var="the stirring rate", labels=("stirred slowly", "stirred rapidly"),
                      phrases=("They stirred slowly.",
                          "with rapid stirring"))),
    _S(id="catalyst", title="Catalyst and Reaction Time",
       summary="Time for a reaction to finish with several masses of catalyst.",
       x=("Mass of catalyst", "g"), xs=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6],
       x_desc="the mass of catalyst", x_short="catalyst mass",
       y=("Reaction time", "s"), y_desc="the time for the reaction to finish",
       y_short="reaction time", shape="dec", dec=0,
       params=lambda r: {"ti": r.uniform(8, 20), "A": r.uniform(15, 30)},
       fn=lambda x, p: p["ti"] + p["A"] / x,
       method=("Students mixed 50 mL of hydrogen peroxide solution from a single "
               "bottle with a measured mass of powdered catalyst and timed how "
               "long it took for the bubbling to stop."),
       controlled=["the volume of hydrogen peroxide", "the concentration of the "
                   "hydrogen peroxide", "the size of the flask",
                   "the temperature of the solution"], loose=(2, 3),
       unrelated="the brand of the stopwatch",        cond=dict(var="the temperature of the solution", labels=("20°C", "30°C"),
                 phrases=("The flask stood in a water bath at 20°C.",
                          "in a water bath at 30°C"),
                 factor=(0.5, 0.7), numeric=True, mid="a water bath at 25°C")),
    _S(id="antibiotic", title="Antibiotic Dose and Bacterial Growth",
       summary="Number of bacterial colonies on plates with several antibiotic concentrations.",
       x=("Antibiotic concentration", "µg/mL"), xs=[0, 5, 10, 15, 20, 25],
       x_desc="the antibiotic concentration", x_short="antibiotic concentration",
       y=("Colony count", "colonies"), y_desc="the number of colonies",
       y_short="colony count", shape="dec", dec=0,
       params=lambda r: {"n0": r.uniform(240, 400), "k": r.uniform(5, 8)},
       fn=lambda x, p: p["n0"] * math.exp(-x / p["k"]),
       method=("Students spread 0.1 mL of a bacterial culture onto agar plates "
               "containing a known concentration of an antibiotic. After 24 "
               "hours they counted the colonies on each plate. Three plates were "
               "prepared for each concentration and the average count was recorded."),
       controlled=["the volume of culture spread on each plate", "the type of agar",
                   "the incubation time",
                   "the temperature of incubation"], loose=(1, 3),
       rep=("prepared three plates for each concentration and recorded the average count",
            "prepare three plates for each concentration and record the average count"),
       unrelated="the color of the plate lids", zero_ok=True,
       cond=dict(var="the incubation temperature", labels=("30°C", "37°C"),
                 phrases=("The plates were kept at 30°C.",
                          "with the plates kept at 37°C"),
                 factor=(1.3, 1.6), numeric=True, mid="an incubation temperature of 34°C")),
    _S(id="braking", title="Speed and Stopping Distance",
       summary="Distance needed for a car to stop from several speeds.",
       x=("Speed", "km/h"), xs=[20, 40, 60, 80, 100, 120],
       x_desc="the speed of the car", x_short="speed",
       y=("Stopping distance", "m"), y_desc="the stopping distance",
       y_short="stopping distance", shape="inc", dec=1,
       params=lambda r: {"a": r.uniform(0.2, 0.3), "b": r.uniform(0.0049, 0.0062)},
       fn=lambda x, p: p["a"] * x + p["b"] * x * x,
       method=("On a closed test track, a driver brought the same car to each test "
               "speed, then braked as hard as possible when a signal light "
               "flashed. The distance from the signal to the stopping point was "
               "measured. Each speed was tested three times and the average "
               "distance recorded."),
       controlled=["the car and its tires", "the load carried by the car",
                   "the braking method",
                   "the condition of the road surface"], loose=(1, 3),
       rep=("tested each speed three times and recorded the average distance",
            "test each speed three times and record the average distance"),
       unrelated="the color of the car",
       cond=dict(var="the condition of the road surface",
                 labels=("dry pavement", "wet pavement"),
                 phrases=("The pavement was dry.",
                          "on pavement sprayed with water"),
                 pmod=lambda p, r: {**p, "b": p["b"] * r.uniform(1.4, 1.7)})),
    _S(id="boiling", title="Altitude and Boiling Point",
       summary="Boiling point of water measured at several altitudes.",
       x=("Altitude", "m"), xs=[0, 500, 1000, 1500, 2000, 2500, 3000],
       x_desc="the altitude of the station", x_short="altitude",
       y=("Boiling point", "°C"), y_desc="the boiling point of the water",
       y_short="boiling point", shape="dec", dec=1,
       params=lambda r: {"s": r.uniform(0.0031, 0.0036)},
       fn=lambda x, p: 100 - p["s"] * x,
       method=("A team carried the same kettle, thermometer, and a measured volume "
               "of distilled water to stations at several altitudes. At each "
               "station the water was heated until it boiled steadily and the "
               "temperature was recorded."),
       controlled=["the kettle and thermometer", "the purity of the water",
                   "the heating method"], loose=(2,),
       unrelated="the time of day",
       cond=dict(var="the amount of salt dissolved in the water",
                 labels=("pure water", "salt water"),
                 phrases=("Nothing was dissolved in the water.",
                          "with 30 g of salt dissolved in each liter of water"),
                 factor=(1.0, 1.0), offset=(0.45, 0.6)),
       null_cond=dict(var="the volume of water", labels=("500 mL", "1000 mL"),
                      phrases=("They used 500 mL of water.",
                          "with 1000 mL of water"))),
    _S(id="spring", title="Spring Stretch",
       summary="Stretch of a spring when several masses are hung from it.",
       x=("Mass", "g"), xs=[50, 100, 150, 200, 250, 300],
       x_desc="the mass hung from the spring", x_short="mass",
       y=("Stretch", "cm"), y_desc="the stretch of the spring", y_short="stretch",
       shape="inc", dec=1,
       params=lambda r: {"k": r.uniform(0.03, 0.06)},
       fn=lambda x, p: p["k"] * x,
       method=("Students hung a spring from a stand and measured its unstretched "
               "length. They hung a mass from the spring, waited for it to stop "
               "moving, and measured the new length. The stretch is the difference "
               "between the two lengths. Masses were added in steps."),
       controlled=["the way the length was measured", "the ruler used",
                   "the time allowed for the mass to stop moving"], loose=(0, 1),
       unrelated="the color of the spring",
       cond=dict(var="the spring used", labels=("Spring A", "Spring B"),
                 phrases=("The spring was Spring A, made of thin wire.",
                          "with Spring B, made of thicker wire"),
                 factor=(0.45, 0.65))),
    _S(id="sound", title="Distance and Sound Intensity",
       summary="Sound intensity measured at several distances from a speaker.",
       x=("Distance", "m"), xs=[1, 2, 3, 4, 5, 6],
       x_desc="the distance from the speaker", x_short="distance",
       y=("Intensity", "µW/m²"), y_desc="the sound intensity", y_short="intensity",
       shape="dec", dec=1,
       params=lambda r: {"P": r.uniform(80, 130)},
       fn=lambda x, p: p["P"] / (x * x),
       method=("In an open field, students placed a speaker playing a steady tone "
               "and used a sound meter to measure the intensity at several "
               "distances along a straight line from the speaker. Readings were "
               "taken at the same height above the ground."),
       controlled=["the height of the sound meter", "the tone played",
                   "the location of the test",
                   "the power sent to the speaker"], loose=(1, 3),
       unrelated="the brand of the speaker",
       cond=dict(var="the power sent to the speaker",
                 labels=("full power", "half power"),
                 phrases=("The speaker ran at full power.",
                          "with the speaker at half power"),
                 factor=(0.49, 0.51))),
    _S(id="enzyme", title="Enzyme Activity and pH",
       summary="Activity of an enzyme in solutions of several pH values.",
       x=("pH", "pH"), xs=[3, 4, 5, 6, 7, 8, 9],
       x_desc="the pH of the solution", x_short="pH",
       y=("Enzyme activity", "µmol/min"), y_desc="the activity of the enzyme",
       y_short="enzyme activity", shape="peak", dec=0,
       params=lambda r: {"A": r.uniform(40, 90), "w": r.uniform(1.1, 1.5),
                         "p0": r.choice([5.7, 6.3, 6.7, 7.3])},
       fn=lambda x, p: p["A"] * math.exp(-((x - p["p0"]) ** 2) / (2 * p["w"] ** 2)),
       method=("Students added 1 mL of enzyme solution to tubes containing a "
               "substrate solution buffered to a set pH. They measured how much "
               "product formed in 5 minutes to find the activity. Each pH was tested "
               "three times, and the average was recorded."),
       controlled=["the volume of enzyme solution", "the concentration of the substrate",
                   "the reaction time",
                   "the temperature of the tubes"], loose=(1, 3),
       rep=("tested each pH three times and recorded the average",
            "test each pH three times and record the average"),
       unrelated="the color of the test-tube rack",
       cond=dict(var="the temperature of the tubes", labels=("25°C", "35°C"),
                 phrases=("The tubes were kept at 25°C.",
                          "with the tubes kept at 35°C"),
                 factor=(1.6, 2.0), numeric=True, mid="a temperature of 30°C")),
    _S(id="frogs", title="Two Frog Species",
       summary="Counts of two frog species in a pond in the years after bullfrogs first appeared there.",
       x=("Year", ""), xs_fn=lambda p: [p["y0"] + i for i in range(7)],
       x_desc="the year of the survey", x_short="year",
       series=[dict(name="Leopard frogs", unit="", desc="the number of leopard frogs counted",
                    short="leopard frog count", shape="dec",
                    fn=lambda x, p: p["A0"] - p["a"] * (x - p["y0"])),
               dict(name="Bullfrogs", unit="", desc="the number of bullfrogs counted",
                    short="bullfrog count", shape="inc",
                    fn=lambda x, p: p["B0"] + p["b"] * (x - p["y0"]))],
       dec=0,
       params=lambda r: {"y0": r.randint(2009, 2018), "A0": r.randint(150, 220),
                         "a": r.randint(12, 20), "B0": r.randint(20, 60), "b": r.randint(14, 24)},
       method=("Each June, volunteers walked the shore of a pond and counted every "
               "leopard frog and every bullfrog they saw or heard during two hours."),
       controlled=["the month of the survey", "the length of the survey",
                   "the survey route"],
       unrelated="the age of the volunteers"),
    _S(id="battery", title="Battery Voltage Over Time",
       summary="Voltage of a battery after several hours of powering a lamp.",
       x=("Time", "h"), xs=[0, 2, 4, 6, 8, 10],
       x_desc="the time the lamp had been lit", x_short="time",
       y=("Voltage", "V"), y_desc="the voltage of the battery", y_short="voltage",
       shape="dec", dec=2,
       params=lambda r: {"V0": r.uniform(1.50, 1.62), "a": r.uniform(0.015, 0.03),
                         "b": r.uniform(0.003, 0.005)},
       fn=lambda x, p: p["V0"] - p["a"] * x - p["b"] * x * x,
       method=("Students connected a fresh AA battery to a small lamp and "
               "measured the battery's voltage with a voltmeter at regular intervals "
               "while the lamp stayed on."),
       controlled=["the lamp used", "the type of battery", "the voltmeter",
                   "the temperature of the room"], loose=(2, 3), seen=True,
       unrelated="the color of the wires",
       cond=dict(var="the temperature of the room", labels=("20°C", "0°C"),
                 phrases=("The room was at 20°C.",
                          "in a cold room at 0°C"),
                 factor=(0.86, 0.94), numeric=True, mid="a room temperature of 10°C")),
    _S(id="erosion", title="Slope and Soil Erosion",
       summary="Mass of soil washed from trays set at several slope angles.",
       x=("Slope angle", "°"), xs=[5, 10, 15, 20, 25, 30],
       x_desc="the slope angle of the tray", x_short="slope angle",
       y=("Soil eroded", "g"), y_desc="the mass of soil eroded", y_short="soil eroded",
       shape="inc", dec=0,
       params=lambda r: {"a": r.uniform(2, 4), "b": r.uniform(0.15, 0.3)},
       fn=lambda x, p: p["a"] * x + p["b"] * x * x,
       method=("Students filled identical trays with 5 kg of the same soil, tilted "
               "each tray to a set angle, and sprinkled water evenly over it from a "
               "watering can. They collected the soil that washed out of the "
               "tray, dried it, and found its mass."),
       controlled=["the type of soil", "the mass of soil in each tray",
                   "the height from which the water was poured",
                   "the volume of water sprinkled"], loose=(2, 3),
       unrelated="the color of the trays",
       cond=dict(var="the volume of water sprinkled", labels=("2 L of water", "4 L of water"),
                 phrases=("They used 2 L of water on each tray.",
                          "with 4 L of water on each tray"),
                 factor=(1.6, 2.0), numeric=True, mid="3 L of water")),
    _S(id="photosynthesis", title="Light and Photosynthesis",
       summary="Rate of photosynthesis of a water plant at several light intensities.",
       x=("Light intensity", "µmol/m²/s"), xs=[100, 200, 300, 400, 500, 600],
       x_desc="the light intensity", x_short="light intensity",
       y=("Bubbles per minute", "bubbles/min"), y_desc="the rate of photosynthesis",
       y_short="photosynthesis rate", shape="inc", dec=1,
       params=lambda r: {"Pm": r.uniform(25, 40), "K": r.uniform(80, 150)},
       fn=lambda x, p: p["Pm"] * x / (p["K"] + x),
       method=("Students placed a sprig of pondweed in a test tube of water and "
               "set a lamp at distances giving several light intensities. They "
               "counted the oxygen bubbles released in one minute at each intensity "
               "three times, and recorded the average."),
       controlled=["the temperature of the water", "the size of the pondweed sprig",
                   "the counting time"], loose=(0, 1),
       rep=("made each count three times and recorded the average",
            "make each count three times and record the average"),
       unrelated="the brand of the lamp",
       cond=dict(var="the concentration of dissolved carbon dioxide",
                 labels=("low CO₂", "high CO₂"),
                 phrases=("The water held 0.5 g/L of sodium bicarbonate, a source of carbon dioxide (low CO₂).",
                          "with 2.0 g/L of sodium bicarbonate in the water (high CO₂)"),
                 factor=(1.3, 1.6), numeric=True,
                 mid="a sodium bicarbonate concentration of 1.2 g/L")),
    _S(id="tire", title="Temperature and Tire Pressure",
       summary="Pressure in a sealed tire at several air temperatures.",
       x=("Air temperature", "°C"), xs=[0, 10, 20, 30, 40, 50],
       x_desc="the air temperature", x_short="temperature",
       y=("Pressure", "kPa"), y_desc="the tire pressure", y_short="pressure",
       shape="inc", dec=1,
       params=lambda r: {"P0": r.uniform(200, 240)},
       fn=lambda x, p: (p["P0"] + 101.3) * (x + 273.15) / 293.15 - 101.3,
       method=("A sealed bicycle tire was placed in a chamber whose temperature "
               "could be set. At each temperature the tire was left for 30 minutes "
               "and its pressure was then read with a tire gauge."),
       controlled=["the time the tire was left at each temperature", "the gauge used",
                   "the tire's volume"], loose=(1,),
       unrelated="the color of the tire",
       cond=dict(var="the amount of air in the tire", labels=("less air", "more air"),
                 phrases=("The tire had been pumped up a little (less air).",
                          "with the same tire pumped up further (more air)"),
                 pmod=lambda p, r: {**p, "P0": p["P0"] * r.uniform(1.2, 1.4)})),
    _S(id="lake", title="Lake Temperature and Depth",
       summary="Water temperature of a lake measured at several depths.",
       x=("Depth", "m"), xs=[0, 2, 4, 6, 8, 10, 12],
       x_desc="the depth below the surface", x_short="depth",
       y=("Water temperature", "°C"), y_desc="the water temperature",
       y_short="temperature", shape="dec", dec=1,
       params=lambda r: {"Ts": r.uniform(22, 26), "Td": r.uniform(6, 9),
                         "k": r.uniform(3.6, 5)},
       fn=lambda x, p: p["Td"] + (p["Ts"] - p["Td"]) * math.exp(-x / p["k"]),
       method=("From a boat anchored over the deepest part of a lake, students "
               "lowered a thermometer probe on a marked cable and recorded the water "
               "temperature at several depths. All readings were taken within one "
               "hour at midday."),
       controlled=["the location of the boat", "the probe used", "the time of day"], loose=(), seen=True,
       unrelated="the color of the boat",
       cond=dict(var="the month of the measurements", labels=("July", "September"),
                 phrases=("The readings were taken in July.",
                          "in September"), pmod=lambda p, r: {**p, "Ts": p["Ts"] - r.uniform(3.5, 5.0)})),
    _S(id="seeds", title="Seed Soaking and Germination",
       summary="Percent of radish seeds that sprouted after soaking for several lengths of time.",
       x=("Soaking time", "h"), xs=[0, 4, 8, 12, 16, 20, 24],
       x_desc="the soaking time", x_short="soaking time",
       y=("Seeds sprouted", "%"), y_desc="the percent of seeds that sprouted",
       y_short="germination rate", shape="peak", dec=0, vmax=100,
       params=lambda r: {"base": r.uniform(15, 30), "A": r.uniform(35, 50),
                         "w": r.uniform(7, 10), "xp": r.choice([9, 11, 13, 15])},
       fn=lambda x, p: p["base"] + p["A"] * math.exp(-((x - p["xp"]) / p["w"]) ** 2),
       method=("Students soaked batches of 50 radish seeds in water for a set number "
               "of hours, then placed each batch on damp paper towels in a covered "
               "tray. After 2 days they counted the seeds that had sprouted and "
               "converted the count to a percent."),
       controlled=["the number of seeds in each batch", "the kind of seed",
                   "the time allowed for sprouting",
                   "the amount of light on the trays"], loose=(3,),
       unrelated="the brand of paper towel", zero_ok=True,
       cond=dict(var="the temperature of the tray", labels=("15°C", "25°C"),
                 phrases=("The trays were kept at 15°C.",
                          "with the trays kept at 25°C"),
                 factor=(1.2, 1.4), numeric=True, mid="a tray temperature of 20°C")),
    _S(id="cooling", title="Cooling Curve",
       summary="Temperature of hot water in an open cup at several times after pouring.",
       x=("Time since pouring", "min"), xs=[5, 10, 15, 20, 25, 30, 35],
       x_desc="the time since pouring", x_short="time",
       y=("Water temperature", "°C"), y_desc="the temperature of the water",
       y_short="water temperature", shape="dec", dec=1,
       params=lambda r: {"Tr": r.uniform(20, 23), "T0": r.uniform(85, 92),
                         "k": r.uniform(18, 28)},
       fn=lambda x, p: p["Tr"] + (p["T0"] - p["Tr"]) * math.exp(-x / p["k"]),
       method=("Students poured hot water into a cup and recorded the water's "
               "temperature with a digital thermometer every five minutes. The cup "
               "sat on a table in a room at a constant temperature."),
       controlled=["the starting temperature of the water", "the room temperature",
                   "the thermometer"], loose=(), seen=True,
       unrelated="the color of the cup",
       cond=dict(var="the type of cup", labels=("ceramic cup", "foam cup"),
                 phrases=("The cup was ceramic.",
                          "with an insulated foam cup"),
                 pmod=lambda p, r: {**p, "k": p["k"] * r.uniform(1.3, 1.6)})),
    _S(id="insulation", title="Insulation and Heat Loss",
       summary="Rate of heat loss from a heated box wrapped in several thicknesses of foam.",
       x=("Foam thickness", "cm"), xs=[0, 2, 4, 6, 8, 10],
       x_desc="the thickness of the insulation", x_short="insulation thickness",
       y=("Heat loss", "W"), y_desc="the rate of heat loss", y_short="heat loss",
       shape="dec", dec=0,
       params=lambda r: {"Q0": r.uniform(100, 160), "k": r.uniform(2, 3.5)},
       fn=lambda x, p: p["Q0"] / (1 + x / p["k"]),
       method=("Students wrapped a metal box containing an electric heater in foam "
               "sheets of a set total thickness. They adjusted the heater power until "
               "the inside temperature held steady in a 20°C room and recorded "
               "that power as the rate of heat loss."),
       controlled=["the room temperature", "the size of the box", "the type of foam"], loose=(2,),
       unrelated="the color of the foam", zero_ok=True,
       cond=dict(var="the inside temperature", labels=("60°C inside", "80°C inside"),
                 phrases=("The inside temperature was 60°C.",
                          "with an inside temperature of 80°C"), factor=(1.47, 1.53), numeric=True,
                 mid="an inside temperature of 70°C")),
    _S(id="fuel", title="Speed and Fuel Efficiency",
       summary="Fuel efficiency of a car driven at several steady speeds.",
       x=("Speed", "km/h"), xs=[40, 50, 60, 70, 80, 90, 100],
       x_desc="the steady speed of the car", x_short="speed",
       y=("Fuel efficiency", "km/L"), y_desc="the fuel efficiency",
       y_short="fuel efficiency", shape="peak", dec=1,
       params=lambda r: {"E": r.uniform(14, 18), "c": r.uniform(0.002, 0.004),
                         "xp": r.choice([68, 72, 78, 82])},
       fn=lambda x, p: p["E"] - p["c"] * (x - p["xp"]) ** 2,
       method=("A test driver drove the same car around a flat track at a steady "
               "speed for 20 km and measured the fuel used. Fuel efficiency was "
               "calculated as kilometers traveled per liter of fuel."),
       controlled=["the car used", "the distance driven", "the track",
                   "the load in the car"], loose=(3,),
       unrelated="the radio station playing in the car",
       cond=dict(var="the load in the car", labels=("driver only", "driver plus 300 kg"),
                 phrases=("Only the driver was aboard.",
                          "with 300 kg of sandbags added to the car"),
                 factor=(0.90, 0.95))),
    _S(id="energy", title="Electricity Sources",
       summary="Percent of a region's electricity generated from coal and from solar power each year.",
       x=("Year", ""), xs_fn=lambda p: [p["y0"] + i for i in range(7)],
       x_desc="the year", x_short="year",
       series=[dict(name="Coal", unit="%", desc="the percent of electricity from coal",
                    short="coal share", shape="dec",
                    fn=lambda x, p: p["C0"] - p["a"] * (x - p["y0"])),
               dict(name="Solar", unit="%", desc="the percent of electricity from solar",
                    short="solar share", shape="inc",
                    fn=lambda x, p: p["S0"] + p["b"] * (x - p["y0"]))],
       dec=0,
       params=lambda r: {"y0": r.randint(2010, 2018), "C0": r.randint(55, 70),
                         "a": r.randint(4, 7), "S0": r.randint(5, 12), "b": r.randint(4, 7)},
       method=("A regional utility reported the percent of its electricity that came "
               "from coal and from solar power in each year."),
       controlled=["the region reported on", "the reporting method", "the units used"],
       unrelated="the name of the utility"),
    _S(id="plot", title="Native and Invasive Plants",
       summary="Stems of a native grass and of an invasive knapweed counted in a 1 m² plot each summer.",
       x=("Year", ""), xs_fn=lambda p: [p["y0"] + i for i in range(7)],
       x_desc="the year of the count", x_short="year",
       series=[dict(name="Native grass stems", unit="", desc="the number of native grass stems",
                    short="native grass count", shape="dec",
                    fn=lambda x, p: p["G0"] - p["g"] * (x - p["y0"])),
               dict(name="Knapweed stems", unit="", desc="the number of knapweed stems",
                    short="knapweed count", shape="inc",
                    fn=lambda x, p: p["K0"] + p["k"] * (x - p["y0"]))],
       dec=0,
       params=lambda r: {"y0": r.randint(2008, 2017), "G0": r.randint(90, 140),
                         "g": r.randint(8, 14), "K0": r.randint(5, 25), "k": r.randint(9, 16)},
       method=("Each July, ecologists counted every stem of native grass and every stem of "
               "knapweed inside the same marked 1 m² plot."),
       controlled=["the location of the plot", "the month of the count", "the size of the plot"],
       unrelated="the number of ecologists on the team"),
    # ---- second batch of scenarios (v2.1 bank growth) ----------------------
    _S(id="titration", title="Acid Concentration and Titration",
       summary="Volume of base solution needed to neutralize 25 mL of acid at several acid concentrations.",
       x=("Acid concentration", "mol/L"), xs=[0.05, 0.10, 0.15, 0.20, 0.25, 0.30], xdec=2,
       x_desc="the concentration of the acid", x_short="acid concentration",
       y=("Volume of base", "mL"), y_desc="the volume of base needed", y_short="base volume",
       shape="inc", dec=1,
       params=lambda r: {"k": 25.0 / r.uniform(0.16, 0.30)},
       fn=lambda x, p: p["k"] * x,
       method=("Students placed 25 mL of an acid solution of known concentration in a flask with "
               "a few drops of indicator and added base solution from a burette, swirling, "
               "until the indicator changed color. They recorded the volume of base added."),
       controlled=["the volume of acid in the flask", "the indicator used",
                   "the rate at which base was added",
                   "the concentration of the base"], loose=(1, 2, 3),
       unrelated="the color of the flask",
       cond=dict(var="the concentration of the base", labels=("Base 1", "Base 2"),
                 phrases=("The base was Base 1.",
                          "with Base 2, which is twice as concentrated"),
                 factor=(0.5, 0.5))),
    _S(id="decay", title="Radioactive Decay",
       summary="Counts per minute recorded from a radioactive sample at several times.",
       x=("Time", "min"), xs=[0, 10, 20, 30, 40, 50, 60],
       x_desc="the time since the first reading", x_short="time",
       y=("Counts per minute", "counts/min"), y_desc="the count rate", y_short="count rate",
       shape="dec", dec=0,
       params=lambda r: {"N0": r.uniform(1600, 4000), "T": r.uniform(14, 26)},
       fn=lambda x, p: p["N0"] * 2 ** (-x / p["T"]),
       method=("Students placed a detector 5 cm from a small radioactive sample and recorded "
               "the number of counts in one minute at regular intervals. Background counts "
               "measured with no sample present were subtracted from every reading."),
       controlled=["the distance between the detector and the sample", "the counting time",
                   "the detector used"], loose=(), seen=True,
       unrelated="the color of the sample holder", zero_ok=False,
       cond=dict(var="the sample used", labels=("Sample A", "Sample B"),
                 phrases=("This sample was Sample A.",
                          "with Sample B, a larger piece of the same material"),
                 factor=(1.6, 2.4))),
    _S(id="projectile", title="Launch Angle and Range",
       summary="Horizontal distance traveled by a ball launched at several angles.",
       x=("Launch angle", "°"), xs=[20, 30, 40, 50, 60, 70],
       x_desc="the launch angle", x_short="launch angle",
       y=("Range", "m"), y_desc="the horizontal distance the ball traveled", y_short="range",
       shape="peak", dec=1,
       params=lambda r: {"A": r.uniform(6, 12), "c": r.uniform(0.05, 0.15)},
       fn=lambda x, p: p["A"] * math.sin(math.radians(2 * x)) * (1 - p["c"] * math.sin(math.radians(x))),
       method=("Students used a spring launcher to fire the same ball at a set angle above the "
               "horizontal. They "
               "measured the horizontal distance from the launcher to the landing point. Each "
               "angle was fired three times and the average distance recorded."),
       controlled=["the compression of the spring", "the ball used", "the launch height"], loose=(0, 2),
       rep=("fired the ball three times at each angle and recorded the average distance",
            "fire the ball three times at each angle and record the average distance"),
       unrelated="the color of the ball",
       cond=dict(var="the compression of the spring", labels=("4 cm compression", "5 cm compression"),
                 phrases=("The spring was compressed 4 cm.",
                          "with the spring compressed 5 cm"),
                 factor=(1.45, 1.55), numeric=True, mid="the spring compressed 4.5 cm")),
    _S(id="ohm", title="Current and Voltage",
       summary="Voltage across a resistor at several currents.",
       x=("Current", "A"), xs=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6],
       x_desc="the current through the resistor", x_short="current",
       y=("Voltage", "V"), y_desc="the voltage across the resistor", y_short="voltage",
       shape="inc", dec=1,
       params=lambda r: {"R": r.uniform(12, 40)},
       fn=lambda x, p: p["R"] * x,
       method=("Students connected a resistor to a variable power supply and an ammeter. "
               "They adjusted the supply to set the current to each test value and read the "
               "voltage across the resistor with a voltmeter."),
       controlled=["the resistor used", "the temperature of the circuit", "the meters used"], loose=(1, 2),
       unrelated="the color of the connecting wires",
       cond=dict(var="the resistor used", labels=("Resistor 1", "Resistor 2"),
                 phrases=("The resistor was Resistor 1.",
                          "with Resistor 2"), factor=(1.5, 2.5))),
    _S(id="river", title="Rainfall and River Flow",
       summary="Flow rate of a river measured the day after several amounts of rain.",
       x=("Rainfall", "mm"), xs=[10, 20, 30, 40, 50, 60],
       x_desc="the rainfall on the previous day", x_short="rainfall",
       y=("Flow rate", "m³/s"), y_desc="the flow rate of the river", y_short="flow rate",
       shape="inc", dec=1,
       params=lambda r: {"a": r.uniform(4, 9), "b": r.uniform(0.15, 0.3), "c": r.uniform(0.004, 0.008)},
       fn=lambda x, p: p["a"] + p["b"] * x + p["c"] * x * x,
       method=("Hydrologists measured the flow rate of a river at a gauging station the "
               "morning after rainfall events of several sizes. Rainfall was recorded at a "
               "weather station in the river's drainage basin."),
       controlled=["the location of the gauging station", "the time of day of the measurement",
                   "the method of measuring flow",
                   "the season of the measurements"], loose=(2, 3), seen=True,
       unrelated="the name of the river",
       cond=dict(var="the season", labels=("summer", "winter"),
                 phrases=("The measurements were made in summer, when the soil was dry.",
                          "in winter, when the soil was already wet"),
                 factor=(1.3, 1.7))),
    _S(id="birdsong", title="Body Size and Song Pitch",
       summary="Average pitch of the song of several songbird species of different body mass.",
       x=("Body mass", "g"), xs=[10, 20, 30, 40, 50, 60],
       x_desc="the body mass of the species", x_short="body mass",
       y=("Song pitch", "kHz"), y_desc="the pitch of the song", y_short="song pitch",
       shape="dec", dec=2,
       params=lambda r: {"k": r.uniform(9, 16)},
       fn=lambda x, p: p["k"] / x ** 0.4,
       method=("Researchers recorded the songs of male birds of several species and measured "
               "the average pitch of each species' song. Body mass was taken as the average "
               "for adult males of the species."),
       controlled=["the recording equipment", "the time of day of the recordings",
                   "the distance from the bird to the microphone"], loose=(0, 1, 2), seen=True,
       unrelated="the color of the birds' feathers"),
    _S(id="glacier", title="Glacier Length Over Time",
       summary="Length of a mountain glacier measured each summer.",
       x=("Year", ""), xs_fn=lambda p: [p["y0"] + 2 * i for i in range(7)],
       x_desc="the year of the survey", x_short="year",
       y=("Glacier length", "km"), y_desc="the length of the glacier", y_short="glacier length",
       shape="dec", dec=2,
       params=lambda r: {"y0": r.randint(2000, 2010), "L0": r.uniform(8, 14),
                         "a": r.uniform(0.04, 0.09), "b": r.uniform(0.002, 0.004)},
       fn=lambda x, p: p["L0"] - p["a"] * (x - p["y0"]) - p["b"] * (x - p["y0"]) ** 2,
       method=("Every second summer, surveyors measured the length of a mountain glacier from "
               "a fixed marker to the end of the ice."),
       controlled=["the marker used as the starting point", "the season of the survey",
                   "the surveying method"], loose=(), seen=True,
       unrelated="the number of surveyors"),
    _S(id="salinity", title="Ocean Salinity and Depth",
       summary="Salinity of seawater measured at several depths at one station.",
       x=("Depth", "m"), xs=[0, 100, 200, 300, 400, 500, 600],
       x_desc="the depth below the surface", x_short="depth",
       y=("Salinity", "g/kg"), y_desc="the salinity of the water", y_short="salinity",
       shape="inc", dec=2,
       params=lambda r: {"S0": r.uniform(32.0, 33.5), "Sm": r.uniform(34.6, 35.4), "k": r.uniform(150, 260)},
       fn=lambda x, p: p["Sm"] - (p["Sm"] - p["S0"]) * math.exp(-x / p["k"]),
       method=("From a research ship, scientists lowered a probe that measures salinity on a "
               "cable and recorded the salinity at several depths. All readings were taken "
               "within one hour."),
       controlled=["the location of the ship", "the probe used", "the time of day"], loose=(), seen=True,
       unrelated="the color of the ship",
       cond=dict(var="the distance from a river mouth", labels=("near river mouth", "open ocean"),
                 phrases=("The ship was anchored 40 km from the mouth of a large river.",
                          "with the ship anchored 400 km offshore"),
                 pmod=lambda p, r: {**p, "S0": p["S0"] + r.uniform(0.4, 0.6) * (p["Sm"] - p["S0"])})),
    _S(id="glucose", title="Blood Glucose After a Meal",
       summary="Blood glucose of a volunteer at several times after eating a meal.",
       x=("Time after meal", "min"), xs=[15, 30, 45, 60, 90, 120, 150],
       x_desc="the time after the meal", x_short="time",
       y=("Blood glucose", "mg/dL"), y_desc="the blood glucose level", y_short="blood glucose",
       shape="peak", dec=0,
       params=lambda r: {"base": r.uniform(80, 95), "A": r.uniform(40, 65),
                         "tp": r.choice([35, 40, 50, 55])},
       fn=lambda x, p: p["base"] + p["A"] * (x / p["tp"]) * math.exp(1 - x / p["tp"]),
       method=("A volunteer ate a measured meal after fasting overnight. A small blood sample "
               "was taken at set times afterward and its glucose concentration measured with "
               "a glucose meter."),
       controlled=["the length of the overnight fast", "the glucose meter used",
                   "the volunteer's activity after the meal"], loose=(), seen=True,
       unrelated="the color of the plate",
       cond=dict(var="the type of meal", labels=("sugary drink", "whole-grain meal"),
                 phrases=("The meal was a sugary drink.",
                          "with a meal of whole-grain bread that had the same number of calories"),
                 pmod=lambda p, r: {**p, "A": p["A"] * r.uniform(0.45, 0.65)})),
    _S(id="seismic", title="Earthquake Distance and Shaking",
       summary="Maximum ground motion recorded by seismographs at several distances from an earthquake.",
       x=("Distance from epicenter", "km"), xs=[50, 100, 150, 200, 250, 300],
       x_desc="the distance from the epicenter", x_short="distance",
       y=("Ground motion", "mm"), y_desc="the ground motion", y_short="ground motion",
       shape="dec", dec=2,
       params=lambda r: {"A": r.uniform(900, 2200)},
       fn=lambda x, p: p["A"] / x ** 1.5,
       method=("Seismologists compared the maximum ground motion recorded by identical seismographs "
               "at several distances from the epicenter of an earthquake. All stations stood "
               "on the same type of bedrock."),
       controlled=["the type of seismograph", "the type of bedrock beneath each station",
                   "the earthquake being recorded"], loose=(), seen=True,
       unrelated="the color of the station buildings",
       cond=dict(var="the earthquake recorded", labels=("Quake 1", "Quake 2"),
                 phrases=("This earthquake was Quake 1.",
                          "for Quake 2, a larger earthquake at the same location"),
                 factor=(2.5, 3.5))),
    _S(id="yeast", title="Sugar and Yeast Fermentation",
       summary="Volume of carbon dioxide produced in 30 minutes by yeast given several amounts of sugar.",
       x=("Sugar", "g"), xs=[0, 2, 4, 6, 8, 10],
       x_desc="the mass of sugar", x_short="sugar mass",
       y=("CO₂ produced", "mL"), y_desc="the volume of carbon dioxide produced", y_short="CO₂ volume",
       shape="inc", dec=0,
       params=lambda r: {"Vm": r.uniform(60, 110), "K": r.uniform(2.5, 5)},
       fn=lambda x, p: p["Vm"] * x / (p["K"] + x),
       method=("Students mixed 5 g of dry yeast with 100 mL of warm water and a measured mass of "
               "sugar in a bottle. A balloon over the bottle's mouth collected the gas, and "
               "after 30 minutes the volume of carbon dioxide was measured. Each mass of sugar was "
               "tested in three bottles, and the average volume was recorded."),
       controlled=["the mass of yeast", "the volume of water", "the fermentation time",
                   "the brand of yeast"], loose=(3,),
       rep=("tested each mass of sugar in three bottles and recorded the average volume",
            "test each mass of sugar in three bottles and record the average volume"),
       unrelated="the color of the balloon", zero_ok=True,
       cond=dict(var="the water temperature", labels=("25°C", "35°C"),
                 phrases=("The water was at 25°C.",
                          "with the water at 35°C"),
                 factor=(1.4, 1.8), numeric=True, mid="a water temperature of 30°C")),
    _S(id="mayfly", title="Dissolved Oxygen and Mayflies",
       summary="Number of mayfly nymphs found in stream samples with several dissolved-oxygen levels.",
       x=("Dissolved oxygen", "mg/L"), xs=[2, 4, 6, 8, 10, 12],
       x_desc="the dissolved oxygen concentration", x_short="dissolved oxygen",
       y=("Mayfly count", "nymphs"), y_desc="the number of mayfly nymphs", y_short="mayfly count",
       shape="inc", dec=0,
       params=lambda r: {"a": r.uniform(1, 4), "b": r.uniform(0.6, 1.4)},
       fn=lambda x, p: p["a"] * x + p["b"] * x * x,
       method=("Ecologists sampled streams with a range of dissolved-oxygen levels, scooping "
               "the same area of streambed with a net at each site and counting the mayfly "
               "nymphs collected."),
       controlled=["the area of streambed sampled", "the type of net", "the season of sampling",
                   "the type of streambed"], loose=(1, 2, 3), seen=True,
       unrelated="the names of the streams",
       cond=dict(var="the streambed type", labels=("gravel bed", "sand bed"),
                 phrases=("These sites had gravel streambeds.",
                          "at sites with sandy streambeds"),
                 factor=(0.45, 0.65))),
    _S(id="turbine", title="Wind Speed and Turbine Power",
       summary="Electrical power produced by a wind turbine at several wind speeds.",
       x=("Wind speed", "m/s"), xs=[3, 4, 5, 6, 7, 8],
       x_desc="the wind speed", x_short="wind speed",
       y=("Power output", "W"), y_desc="the power output of the turbine", y_short="power output",
       shape="inc", dec=0,
       params=lambda r: {"k": r.uniform(0.80, 1.12)},
       fn=lambda x, p: p["k"] * x ** 3,
       method=("Engineers mounted a wind turbine in a large wind tunnel and measured its "
               "electrical power output at several steady wind speeds. The turbine faced "
               "directly into the wind in every trial."),
       controlled=["the direction the turbine faced", "the electrical load connected",
                   "the air temperature in the tunnel"], loose=(1, 2),
       unrelated="the color of the blades",
       cond=dict(var="the blade length", labels=("short blades", "long blades"),
                 phrases=("The blades were 1.2 m long (the short blades).",
                          "with blades 1.7 m long (the long blades)"),
                 factor=(1.95, 2.05), numeric=True, mid="1.45 m blades")),
    _S(id="bread", title="Proofing Temperature and Dough Rise",
       summary="Height of bread dough after rising for one hour at several temperatures.",
       x=("Temperature", "°C"), xs=[15, 20, 25, 30, 35, 40, 45],
       x_desc="the proofing temperature", x_short="temperature",
       y=("Dough height", "cm"), y_desc="the height of the dough", y_short="dough height",
       shape="peak", dec=1,
       params=lambda r: {"base": r.uniform(3, 5), "A": r.uniform(4, 7), "w": r.uniform(10, 13),
                         "xp": r.choice([31, 33, 34, 36])},
       fn=lambda x, p: p["base"] + p["A"] * math.exp(-((x - p["xp"]) / p["w"]) ** 2),
       method=("Students prepared identical batches of bread dough and placed each batch in a "
               "measuring cylinder in an oven set to a fixed temperature. After one hour they "
               "recorded the height of the dough."),
       controlled=["the recipe for the dough", "the mass of dough in each cylinder",
                   "the rising time"], loose=(1,),
       unrelated="the brand of the oven",
       cond=dict(var="the amount of sugar in the dough", labels=("no added sugar", "10 g of sugar"),
                 phrases=("The dough had no added sugar.",
                          "with 10 g of sugar added to each batch"),
                 factor=(1.15, 1.30), numeric=True, mid="5 g of sugar added to each batch")),
    _S(id="heartrate", title="Exercise Intensity and Heart Rate",
       summary="Heart rate of a volunteer walking or running on a treadmill at several speeds.",
       x=("Treadmill speed", "km/h"), xs=[2, 4, 6, 8, 10, 12],
       x_desc="the treadmill speed", x_short="speed",
       y=("Heart rate", "beats/min"), y_desc="the heart rate", y_short="heart rate",
       shape="inc", dec=0,
       params=lambda r: {"h0": r.uniform(60, 75), "a": r.uniform(7, 9.5)},
       fn=lambda x, p: p["h0"] + p["a"] * x,
       method=("A volunteer walked or ran on a treadmill at a set speed for 5 minutes, and "
               "the heart rate at the end of the 5 minutes was recorded from a chest monitor. "
               "The volunteer rested until the heart rate returned to normal before the next trial."),
       controlled=["the duration of each trial", "the rest period between trials",
                   "the incline of the treadmill",
                   "the temperature of the room"], loose=(2, 3),
       unrelated="the color of the volunteer's shoes",
       cond=dict(var="the volunteer's training", labels=("before training", "after training"),
                 phrases=("The volunteer had not yet begun a training program.",
                          "after the volunteer had finished eight weeks of a running program"),
                 factor=(0.84, 0.92))),
    _S(id="oxygen", title="Water Temperature and Dissolved Oxygen",
       summary="Amount of oxygen that dissolves in water at several temperatures.",
       x=("Water temperature", "°C"), xs=[5, 10, 15, 20, 25, 30],
       x_desc="the temperature of the water", x_short="water temperature",
       y=("Dissolved oxygen", "mg/L"), y_desc="the dissolved oxygen concentration",
       y_short="dissolved oxygen", shape="dec", dec=1,
       params=lambda r: {"u": r.uniform(0.96, 1.01)},
       fn=lambda x, p: p["u"] * {5: 12.77, 10: 11.29, 15: 10.08, 20: 9.09, 25: 8.26, 30: 7.56}[x],
       method=("Students bubbled air through a beaker of water held at a set temperature "
               "until no more oxygen would dissolve, then measured the dissolved oxygen with "
               "an oxygen probe."),
       controlled=["the volume of water", "the air pressure in the room", "the probe used",
                   "the salt content of the water"], loose=(0, 1, 3),
       unrelated="the shape of the beaker",
       cond=dict(var="the salt content of the water", labels=("fresh water", "sea water"),
                 phrases=("The water was fresh water.",
                          "with sea water"), factor=(0.79, 0.83))),
    _S(id="cricket", title="Temperature and Cricket Chirps",
       summary="Number of chirps per minute made by a cricket at several air temperatures.",
       x=("Air temperature", "°C"), xs=[15, 18, 21, 24, 27, 30],
       x_desc="the air temperature", x_short="temperature",
       y=("Chirps per minute", "chirps/min"), y_desc="the chirping rate", y_short="chirp rate",
       shape="inc", dec=0,
       params=lambda r: {"a": r.uniform(6, 8), "b": r.uniform(-45, -25)},
       fn=lambda x, p: p["a"] * x + p["b"],
       method=("Students kept a cricket in a ventilated container inside a chamber whose "
               "temperature could be set. After the cricket had been at each temperature for "
               "20 minutes, they counted its chirps for one minute. They made three counts at each "
               "temperature and recorded the average."),
       controlled=["the cricket used", "the time allowed at each temperature",
                   "the lighting in the chamber",
                   "the humidity in the chamber"], loose=(2, 3),
       rep=("made three counts at each temperature and recorded the average",
            "make three counts at each temperature and record the average"),
       unrelated="the color of the container",
       cond=dict(var="the cricket species", labels=("Species A", "Species B"),
                 phrases=("The cricket was of Species A.",
                          "with a cricket of Species B"),
                 factor=(1.2, 1.5))),
    _S(id="tread", title="Distance Driven and Tire Wear",
       summary="Tread depth of a car tire after several distances driven.",
       x=("Distance driven", "thousand km"), xs=[0, 10, 20, 30, 40, 50],
       x_desc="the distance driven", x_short="distance driven",
       y=("Tread depth", "mm"), y_desc="the tread depth", y_short="tread depth",
       shape="dec", dec=1,
       params=lambda r: {"d0": r.uniform(7.5, 9.0), "a": r.uniform(0.08, 0.12)},
       fn=lambda x, p: p["d0"] - p["a"] * x,
       method=("A testing company fitted new tires of one model to the same car and measured "
               "the tread depth with a gauge after each 10,000 km of driving on a fixed route."),
       controlled=["the car used", "the driving route", "the gauge used",
                   "the load carried by the car"], loose=(3,), seen=True,
       unrelated="the color of the car",
       cond=dict(var="the road surface", labels=("paved roads", "gravel roads"),
                 phrases=("The route followed paved roads.",
                          "on a route of gravel roads"),
                 pmod=lambda p, r: {**p, "a": p["a"] * r.uniform(1.6, 2.2)})),
    # ---- third batch (v3.21): doubling that halves or quadruples, and S-shaped curves -------
    _S(id="syringe", title="Volume and Pressure of a Gas",
       summary="Pressure of the air in a closed syringe at several volumes.",
       x=("Volume", "mL"), xs=[10, 20, 30, 40, 50, 60],
       x_desc="the volume of the air", x_short="volume",
       y=("Pressure", "kPa"), y_desc="the pressure of the air", y_short="pressure",
       shape="dec", dec=0,
       params=lambda r: {"k": r.uniform(99.5, 102.5) * r.choice([50, 55, 60])},
       fn=lambda x, p: p["k"] / x,
       method=("Students closed the end of a large syringe with a pressure sensor, trapping "
               "air inside. They pushed the plunger to a set volume, waited one minute, and read "
               "the pressure of the air."),
       controlled=["the amount of air in the syringe", "the sensor used",
                   "the temperature of the air", "the time allowed before each reading"], loose=(2,),
       unrelated="the color of the plunger",
       cond=dict(var="the temperature of the air", labels=("20°C", "80°C"),
                 phrases=("The syringe was in a water bath at 20°C.",
                          "in a water bath at 80°C"),
                 factor=(1.20, 1.21), numeric=True, mid="a water bath at 50°C")),
    _S(id="freefall", title="Falling Distance and Time",
       summary="Distance a steel ball had fallen at several times after it was released.",
       x=("Time", "s"), xs=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6],
       x_desc="the time since release", x_short="time",
       y=("Distance fallen", "cm"), y_desc="the distance the ball had fallen", y_short="distance",
       shape="inc", dec=1,
       params=lambda r: {"g": r.uniform(970, 992)},
       fn=lambda x, p: 0.5 * p["g"] * x * x,
       method=("Students released a steel ball from rest beside a tall ruler and filmed the "
               "fall. From the video they found how far the ball had fallen at several times."),
       controlled=["the ball used", "the ruler used", "the camera used"], loose=(), seen=True,
       unrelated="the color of the ruler",
       null_cond=dict(var="the mass of the ball", labels=("50 g ball", "200 g ball"),
                      phrases=("The ball had a mass of 50 g.",
                          "with a ball of mass 200 g"))),
    _S(id="titcurve", title="Adding Base to an Acid",
       summary="pH of an acid solution after several volumes of base had been added.",
       x=("Volume of base", "mL"), xs=[16, 18, 20, 22, 24, 26, 28, 30, 32],
       x_desc="the volume of base added", x_short="volume of base",
       y=("Solution pH", ""), y_desc="the pH of the solution", y_short="solution pH",
       shape="inc", dec=1,
       params=lambda r: {"ve": r.choice([19, 21, 23, 25, 27, 29]) + r.uniform(-0.3, 0.3)},
       fn=lambda x, p: _strong_acid_ph(x, p["ve"]),
       method=("Students put 25 mL of an acid solution in a flask and added a base solution "
               "from a burette, 2 mL at a time. After each addition they swirled the flask and "
               "read the pH with a meter."),
       controlled=["the volume of acid in the flask", "the concentration of the base",
                   "the pH meter used", "the temperature of the solution"], loose=(3,), seen=True,
       unrelated="the color of the flask"),
    _S(id="paramecium", title="Growth of a Population",
       summary="Number of Paramecium in 1 mL of a culture on several days.",
       x=("Time", "days"), xs=[0, 2, 4, 6, 8, 10, 12, 14],
       x_desc="the time since the culture was started", x_short="time",
       y=("Paramecium counted", ""), y_desc="the number of Paramecium counted", y_short="Paramecium count",
       shape="inc", dec=0,
       params=lambda r: {"K": r.uniform(180, 420), "r": r.uniform(0.75, 1.0), "m": r.uniform(4.6, 7.4)},
       fn=lambda x, p: p["K"] / (1 + math.exp(-p["r"] * (x - p["m"]))),
       method=("Students put a few Paramecium, a one-celled pond organism, in a flask of water "
               "and added the same small amount of bacteria as food every day. On every second day "
               "they stirred the flask and counted the Paramecium in a 1 mL sample."),
       controlled=["the amount of food added each day", "the volume of the sample",
                   "the temperature of the culture"], loose=(2,), seen=True,
       unrelated="the shape of the flask"),
]


# Results that stay level, or fall and then rise. They are used only where the direction of a
# trend is asked (dr_direction, tr_figure_trend, ed_hypothesis_support): without them "stayed
# about the same" and "decreased, then increased" were offered and never right.
def _level(value, unit):
    """A constant with the scatter of a last digit: no two readings in a row trend."""
    return lambda r: {"v": value(r), "j": [r.choice([-1, 0, 1]) * unit for _ in range(10)]}


SHAPE_SCENARIOS = [
    _S(id="bobmass", title="Bob Mass and Period",
       summary="Period of a pendulum 1.00 m long with bobs of several masses.",
       x=("Mass of bob", "g"), xs=[50, 100, 150, 200, 250, 300],
       x_desc="the mass of the bob", x_short="bob mass",
       y=("Period", "s"), y_desc="the period of the pendulum", y_short="period",
       shape="flat", dec=2, params=_level(lambda r: r.choice([2.00, 2.01, 2.02]), 0.01),
       fn=lambda x, p: p["v"] + p["j"][int(x) // 50],
       method=("Students hung bobs of several masses, one at a time, from the same 1.00 m string"
               ", pulled each bob 10° to one side, and released it. They timed 10 complete "
               "swings and divided by 10 to find the period."),
       controlled=["the length of the string", "the angle from which the bob was released",
                   "the number of swings timed"], loose=(),
       unrelated="the color of the bob",
       cond=dict(var="the length of the string", labels=("1.00 m string", "0.50 m string"),
                 phrases=("", "with a 0.50 m string"), factor=(0.707, 0.707))),
    _S(id="fallmass", title="Mass and Falling Time",
       summary="Time for steel balls of several masses to fall 2.00 m.",
       x=("Mass of ball", "g"), xs=[20, 40, 60, 80, 100, 120],
       x_desc="the mass of the ball", x_short="ball mass",
       y=("Falling time", "s"), y_desc="the time the ball took to fall", y_short="falling time",
       shape="flat", dec=2, params=_level(lambda r: r.choice([0.63, 0.64, 0.65]), 0.01),
       fn=lambda x, p: p["v"] + p["j"][int(x) // 20],
       method=("Students dropped steel balls of several masses from a height of 2.00 m. A "
               "light gate started a timer as each ball was released, and a pad on the floor "
               "stopped it."),
       controlled=["the height of the drop", "the material of the balls", "the timer used"], loose=(),
       unrelated="the color of the pad",
       cond=dict(var="the height of the drop", labels=("2.00 m drop", "1.00 m drop"),
                 phrases=("", "from a height of 1.00 m"), factor=(0.707, 0.707))),
    _S(id="watervolume", title="Volume and Boiling Point",
       summary="Boiling point of several volumes of water at sea level.",
       x=("Volume of water", "mL"), xs=[200, 400, 600, 800, 1000, 1200],
       x_desc="the volume of water", x_short="volume",
       y=("Boiling point", "°C"), y_desc="the boiling point of the water", y_short="boiling point",
       shape="flat", dec=1, params=_level(lambda r: r.choice([99.8, 99.9, 100.0]), 0.1),
       fn=lambda x, p: p["v"] + p["j"][int(x) // 200],
       method=("At sea level, students heated several volumes of distilled water in the same "
               "kettle until the water boiled steadily, then recorded its temperature."),
       controlled=["the kettle", "the purity of the water", "the place where the water was heated"],
       loose=(), unrelated="the color of the kettle",
       cond=dict(var="the altitude", labels=("sea level", "2000 m"),
                 phrases=("", "at an altitude of 2000 m"), offset=(-6.8, -6.4))),
    _S(id="density", title="Volume and Density of a Metal",
       summary="Density of aluminum blocks of several volumes.",
       x=("Volume of block", "cm³"), xs=[10, 20, 30, 40, 50, 60],
       x_desc="the volume of the block", x_short="block volume",
       y=("Density", "g/cm³"), y_desc="the density of the block", y_short="density",
       shape="flat", dec=2, params=_level(lambda r: r.choice([2.69, 2.70, 2.71]), 0.01),
       fn=lambda x, p: p["v"] + p["j"][int(x) // 10],
       method=("Students cut blocks of several volumes from one bar of pure aluminum, found "
               "the mass of each block on a balance, and divided the mass by the volume."),
       controlled=["the metal", "the balance used", "the temperature of the blocks"], loose=(2,),
       unrelated="the shape of the blocks",
       cond=dict(var="the metal", labels=("aluminum", "iron"),
                 phrases=("", "with blocks cut from a bar of pure iron"), offset=(5.17, 5.17))),
    _S(id="airplane", title="Airspeed and Drag",
       summary="Total drag on a small airplane in level flight at several airspeeds.",
       x=("Airspeed", "km/h"), xs=[80, 100, 120, 140, 160, 180, 200],
       x_desc="the airspeed", x_short="airspeed",
       y=("Drag", "N"), y_desc="the drag on the airplane", y_short="drag",
       shape="valley", dec=0,
       params=lambda r: {"D": r.uniform(850, 1200), "v": r.choice([112, 115, 124, 128, 135])},
       fn=lambda x, p: p["D"] / 2 * ((x / p["v"]) ** 2 + (p["v"] / x) ** 2),
       method=("A test pilot flew a small airplane in steady, level flight at several "
               "airspeeds. At each speed the drag was found from the thrust of the propeller, "
               "which equals the drag when the speed is steady."),
       controlled=["the weight of the airplane", "the altitude of the flight",
                   "the position of the flaps"], loose=(0, 1, 2),
       unrelated="the color of the airplane"),
    _S(id="starch", title="Temperature and Starch Digestion",
       summary="Time for the enzyme amylase to break down a sample of starch at several temperatures.",
       x=("Temperature", "°C"), xs=[15, 20, 25, 30, 35, 40, 45, 50, 55],
       x_desc="the temperature of the mixture", x_short="temperature",
       y=("Time", "min"), y_desc="the time to break down the starch", y_short="digestion time",
       shape="valley", dec=1,
       params=lambda r: {"t": r.uniform(2.5, 4.5), "xp": r.choice([36, 37, 38, 39]), "w": r.uniform(17, 21)},
       fn=lambda x, p: p["t"] * math.exp(((x - p["xp"]) / p["w"]) ** 2),
       method=("Students mixed 5 mL of amylase solution with 5 mL of starch solution in a tube "
               "kept at a set temperature. Every 30 seconds they tested a drop with iodine, which "
               "turns dark blue in starch, and recorded when the color no longer appeared."),
       controlled=["the volume of amylase solution", "the volume of starch solution",
                   "the pH of the mixture"], loose=(2,),
       unrelated="the color of the tube rack"),
    _S(id="fuelused", title="Speed and Fuel Used",
       summary="Fuel used by a car per 100 km at several steady speeds.",
       x=("Speed", "km/h"), xs=[40, 50, 60, 70, 80, 90, 100],
       x_desc="the steady speed of the car", x_short="speed",
       y=("Fuel used", "L"), y_desc="the fuel used per 100 km", y_short="fuel use",
       shape="valley", dec=1,
       params=lambda r: {"E": r.uniform(14, 18), "c": r.uniform(0.003, 0.005), "xp": r.choice([68, 72])},
       fn=lambda x, p: 100 / (p["E"] - p["c"] * (x - p["xp"]) ** 2),
       method=("A test driver drove the same car around a flat track at a steady speed and "
               "measured the fuel used. The result was converted to liters per 100 km."),
       controlled=["the car used", "the track", "the load in the car"], loose=(2,),
       unrelated="the radio station playing in the car"),
]


# How a sentence names each condition: "the heart rate before training". The labels ("before
# training", "dry pavement") are for the headers; "greater for before training" does not read.
WHEN = {
    "pendulum": ("in air", "in water"),
    "fertilizer": ("under 6 hours of light a day", "under 10 hours of light a day"),
    "solubility": ("for Salt A", "for Salt B"),
    "catalyst": ("at 20°C", "at 30°C"),
    "antibiotic": ("on plates kept at 30°C", "on plates kept at 37°C"),
    "braking": ("on dry pavement", "on wet pavement"),
    "boiling": ("without salt", "with salt"),
    "spring": ("for Spring A", "for Spring B"),
    "sound": ("at full power", "at half power"),
    "enzyme": ("at 25°C", "at 35°C"),
    "battery": ("in the room at 20°C", "in the room at 0°C"),
    "erosion": ("with 2 L of water", "with 4 L of water"),
    "photosynthesis": ("with low CO₂", "with high CO₂"),
    "tire": ("with less air", "with more air"),
    "lake": ("in July", "in September"),
    "seeds": ("in trays at 15°C", "in trays at 25°C"),
    "cooling": ("in the ceramic cup", "in the foam cup"),
    "insulation": ("with 60°C inside", "with 80°C inside"),
    "fuel": ("with only the driver", "with 300 kg added"),
    "titration": ("with Base 1", "with Base 2"),
    "decay": ("for Sample A", "for Sample B"),
    "projectile": ("with 4 cm of compression", "with 5 cm of compression"),
    "ohm": ("for Resistor 1", "for Resistor 2"),
    "river": ("in summer", "in winter"),
    "salinity": ("near the river mouth", "in the open ocean"),
    "glucose": ("after the sugary drink", "after the whole-grain meal"),
    "seismic": ("in Quake 1", "in Quake 2"),
    "yeast": ("in water at 25°C", "in water at 35°C"),
    "mayfly": ("on gravel", "on sand"),
    "turbine": ("with the short blades", "with the long blades"),
    "bread": ("with no added sugar", "with 10 g of sugar"),
    "heartrate": ("before training", "after training"),
    "oxygen": ("in fresh water", "in sea water"),
    "cricket": ("for Species A", "for Species B"),
    "tread": ("on paved roads", "on gravel roads"),
    "syringe": ("at 20°C", "at 80°C"),
    "bobmass": ("with the 1.00 m string", "with the 0.50 m string"),
    "fallmass": ("from 2.00 m", "from 1.00 m"),
    "watervolume": ("at sea level", "at 2000 m"),
    "density": ("for aluminum", "for iron"),
}
WHEN_NULL = {
    "pendulum": ("with the 50 g bob", "with the 100 g bob"),
    "solubility": ("with slow stirring", "with rapid stirring"),
    "boiling": ("with 500 mL of water", "with 1000 mL of water"),
    "freefall": ("for the 50 g ball", "for the 200 g ball"),
}


def _normalise(scen):
    for key, when in (("cond", WHEN), ("null_cond", WHEN_NULL)):
        if scen.get(key):
            scen[key]["when"] = when[scen["id"]]
    if "series" not in scen:
        name, unit = scen["y"]
        scen["series"] = [dict(name=name, unit=unit, desc=scen["y_desc"],
                               short=scen["y_short"], shape=scen["shape"],
                               fn=scen["fn"])]
    for s in scen["series"]:
        s.setdefault("fn", scen.get("fn"))
    scen.setdefault("shape", "mixed")   # two-series scenarios: no single shape
    scen.setdefault("zero_ok", False)
    scen.setdefault("seen", False)
    scen.setdefault("loose", ())
    return scen


SCENARIOS = [_normalise(s) for s in SCENARIOS]
SHAPE_SCENARIOS = [_normalise(s) for s in SHAPE_SCENARIOS]
SCENARIO_BY_ID = {s["id"]: s for s in SCENARIOS + SHAPE_SCENARIOS}


# --------------------------------------------------------------------------- #
# Dataset construction
# --------------------------------------------------------------------------- #
def _fmt(v, dec):
    return f"{v:.{dec}f}"


def _half_up(v, dec):
    """Rounded the way students round: 212.5 to 213 (Python's round gives 212)."""
    return math.floor(v * 10 ** dec + 0.5 + 1e-9) / 10 ** dec


def _vu(text, unit):
    """Value with its unit, e.g. '1.27 s', '35%', '20°', 'pH 7', '2017'."""
    if not unit:
        return str(text)
    if unit in ("%", "°", "°C"):
        return f"{text}{unit}"
    if unit == "pH":
        return f"pH {text}"
    return f"{text} {unit}"


def _gap(text, unit):
    """A difference with its unit. Two percents differ by percentage points: 92% is not "greater by 22%" than 70%."""
    if unit == "%":
        return f"{text} percentage point{'' if text == '1' else 's'}"
    return _vu(text, unit)


# The largest x that the setting allows, for questions about what comes after the last row: water boils at 100°C,
# a stream holds no more oxygen than this, a cricket does not live through more heat.
X_LIMIT = {"solubility": 100, "mayfly": 14, "cricket": 36, "heartrate": 16, "oxygen": 50, "tire": 70}


def _too_far(scen, x):
    return x > X_LIMIT.get(scen["id"], x)


def _xat(ds, xstr):
    """'at a speed of 40 km/h', 'at pH 7', 'in 2018' for prompts."""
    scen, xu = ds["scen"], ds["xunit"]
    if scen["x_short"] == "year":
        return f"in {xstr}"
    if xu == "pH":
        return f"at pH {xstr}"
    return f"at {_an(scen['x_short'])} of {_vu(xstr, xu)}"


def _xstep(ds, step):
    """A step in x with its unit ('1 year', '20 cm')."""
    if ds["scen"]["x_short"] == "year":
        return f"{_xstr(step)} year" + ("" if step == 1 else "s")
    return _vu(_xstr(step), ds["xunit"])


def _minus(col, i, j):
    """The difference between two rows as it is worked out, larger value first: "1.79 − 1.27"."""
    hi, lo = sorted((col["strs"][i], col["strs"][j]), key=float, reverse=True)
    return f"{hi} − {lo}"


def _an(word):
    return ("an " if word[0] in "aeiou" else "a ") + word


_PLURAL = {"the hours of light each day", "the kettle and thermometer", "the car and its tires", "the meters used"}


def _v(phrase, verb):
    """The verb that goes with one of the ``controlled`` phrases: "the meters used were"."""
    return {"was": "were", "has": "have", "does": "do"}.get(verb, verb.removesuffix("s")) if phrase in _PLURAL else verb


def _neg(text):
    return str(text).replace("-", "−")


def _at(ds, xstr):
    """'at 40 cm' or, for year scenarios, 'in 2018'."""
    if ds["scen"]["x_short"] == "year":
        return f"in {xstr}"
    return f"at {_vu(xstr, ds['xunit'])}"


def _xv(ds, xstr):
    """x value for 'when <x_desc> was ...' phrasing (no 'pH' prefix after 'the pH')."""
    return str(xstr) if ds["xunit"] == "pH" else _vu(xstr, ds["xunit"])


def _range_phrase(scen):
    if scen["x_short"] == "year":
        return "over the years shown"
    return f"over the range of {scen['x_short']} tested"


def _xstr(x):
    return str(int(x)) if float(x).is_integer() else f"{round(float(x), 4):g}"


def _strict(vals, up: bool) -> bool:
    return all((b > a) if up else (b < a) for a, b in zip(vals, vals[1:]))


def _shape_ok(vals, shape) -> bool:
    if shape == "inc":
        return _strict(vals, True)
    if shape == "dec":
        return _strict(vals, False)
    if shape == "peak":
        i = max(range(len(vals)), key=lambda j: vals[j])
        if i == 0 or i == len(vals) - 1:
            return False
        return _strict(vals[:i + 1], True) and _strict(vals[i:], False)
    if shape == "valley":
        return _shape_ok([-v for v in vals], "peak")
    if shape == "flat":
        # the last digit wanders: up and down at least twice, so that no rise, fall or turn can be read into it
        turns = [b > a for a, b in zip(vals, vals[1:]) if b != a]
        return sum(p != q for p, q in zip(turns, turns[1:])) >= 2
    return False


# "Twice as hot" and "40% warmer" mean nothing in degrees Celsius or in pH units, whose zeros
# are not "none". Ratios, percents and doubling are asked of the other quantities only.
_NO_RATIO = {"boiling", "lake", "cooling", "titcurve", "watervolume"}


def _ratio_ok(scen):
    return scen["id"] not in _NO_RATIO


def _doubling_ok(scen):
    return _ratio_ok(scen) and scen["x"][1] not in ("°C", "pH", "") and scen["x_short"] != "year"


def _pick_scenario(rng, pred=None):
    pool = [s for s in SCENARIOS if pred is None or pred(s)]
    return rng.choice(pool)


def build(rng, scen, *, cond=None, n=None):
    """Compute one dataset. ``cond`` is None, "cond" or "null" (a second
    condition column derived from the first series). Returns None if no
    parameter draw produced clean, shape-consistent rounded values."""
    dec = scen["dec"]
    want_n = n
    for _ in range(50):
        p = scen["params"](rng)
        xs_all = scen["xs_fn"](p) if "xs_fn" in scen else scen["xs"]
        k = want_n or rng.randint(4, 6)
        k = min(k, len(xs_all))
        start = rng.randint(0, len(xs_all) - k)
        xs = xs_all[start:start + k]
        cols = []
        ok = True
        vmax = scen.get("vmax", float("inf"))
        for ser in scen["series"]:
            vals = [round(ser["fn"](x, p), dec) for x in xs]
            if not _shape_ok(vals, ser["shape"]) or min(vals) < 0 or max(vals) > vmax:
                ok = False
                break
            cols.append(dict(name=ser["name"], unit=ser["unit"], desc=ser["desc"],
                             short=ser["short"], shape=ser["shape"], vals=vals,
                             strs=[_fmt(v, dec) for v in vals], label=None, when=None))
        if not ok:
            continue
        cinfo = None
        if cond:
            c = scen.get("cond") if cond == "cond" else scen.get("null_cond")
            if c is None:
                return None
            base = cols[0]
            if cond == "null":
                vals2 = list(base["vals"])
            else:
                p2 = c["pmod"](p, rng) if "pmod" in c else p
                factor = rng.uniform(*c.get("factor", (1.0, 1.0)))
                offset = rng.uniform(*c.get("offset", (0.0, 0.0)))
                fn0 = scen["series"][0]["fn"]
                vals2 = [round(fn0(x, p2) * factor + offset, dec) for x in xs]
                if not _shape_ok(vals2, base["shape"]) or min(vals2) < 0 or max(vals2) > vmax:
                    continue
                unit = 10 ** (-dec)
                if any(abs(a - b) < unit * 0.999 for a, b in zip(base["vals"], vals2)):
                    continue
            base["label"], base["when"] = c["labels"][0], c["when"][0]
            cols.append(dict(name=base["name"], unit=base["unit"], desc=base["desc"],
                             short=base["short"], shape=base["shape"], vals=vals2,
                             strs=[_fmt(v, dec) for v in vals2], label=c["labels"][1], when=c["when"][1]))
            cinfo = dict(c)
            cinfo["kind"] = cond
        for col in cols:
            col["header"] = (f"{col['name']} ({col['unit']})" if col["unit"] else col["name"])
            if col["label"]:
                col["header"] += f", {col['label']}"
        xname, xunit = scen["x"]
        xheader = f"{xname} ({xunit})" if xunit and xunit != "pH" else xname
        xdec = scen.get("xdec")
        return dict(scen=scen, xs=xs, xstrs=[_xstr(x) if xdec is None else _fmt(x, xdec) for x in xs], cols=cols,
                    dec=dec, xunit=xunit, xheader=xheader,
                    cond=cinfo, p=p)
    return None


def _caption(ds, prefix="Table 1."):
    scen, cinfo = ds["scen"], ds["cond"]
    cap = f"{prefix} {scen['summary']}"
    if cinfo:
        cap += (f" Results are shown for two conditions: {cinfo['labels'][0]} and "
                f"{cinfo['labels'][1]}.")
    return cap


def table_stimulus(ds, caption=None, title=None):
    headers = [ds["xheader"]] + [c["header"] for c in ds["cols"]]
    rows = [[ds["xstrs"][i]] + [c["strs"][i] for c in ds["cols"]]
            for i in range(len(ds["xs"]))]
    return {"type": "table", "title": title or ds["scen"]["title"],
            "table": {"caption": caption or _caption(ds), "headers": headers,
                      "rows": rows}}


def figure_stimulus(ds, col=0, with_line=False):
    scen = ds["scen"]
    c = ds["cols"][col]
    pts = [[float(x), float(v)] for x, v in zip(ds["xs"], c["vals"])]
    yl = f"{c['name']} ({c['unit']})" if c["unit"] else c["name"]
    fig = {"kind": "scatter", "points": pts, "xlabel": ds["xheader"], "ylabel": yl,
           "caption": (f"Figure 1. {yl} (vertical axis) versus {ds['xheader']} "
                       f"(horizontal axis). Each point is one trial.")}
    if with_line:
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        n = len(xs)
        mx, my = sum(xs) / n, sum(ys) / n
        sxx = sum((x - mx) ** 2 for x in xs)
        m = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx if sxx else 0.0
        off = max(abs(y - my - m * (x - mx)) for x, y in zip(xs, ys))
        if off <= 0.05 * (max(ys) - min(ys)):              # no straight line through a curve
            fig["line"] = {"m": round(m, 4), "b": round(my - m * mx, 3)}
    return {"type": "figure", "title": scen["title"], "figure": fig}


def _method_text(scen, cond_sentence):
    """The procedure, and after it the sentence that states the condition of Experiment 1."""
    return f"{scen['method']} {cond_sentence}".strip()


def experiment_passage(ds, two=False):
    """A research-summary passage: method + inline results (one stimulus)."""
    scen, cinfo = ds["scen"], ds["cond"]
    c0 = cinfo["phrases"][0] if cinfo else ""
    method1 = _method_text(scen, c0)
    col = ds["cols"][0]
    xu, yu = ds["xunit"], col["unit"]
    pairs = [f"at {_vu(xs, xu)}, {_vu(vs, yu)}" for xs, vs in zip(ds["xstrs"], col["strs"])]
    results = (f"Results ({col['desc']}): " + "; ".join(pairs) + ".")
    text = f"Experiment 1\n{method1}\n{results}"
    if two and cinfo:
        col2 = ds["cols"][1]
        pairs2 = [f"at {_vu(xs, xu)}, {_vu(vs, yu)}"
                  for xs, vs in zip(ds["xstrs"], col2["strs"])]
        text += (f"\n\nExperiment 2\nThe procedure of Experiment 1 was repeated "
                 f"{cinfo['phrases'][1]}, with everything else unchanged.\n"
                 f"Results: " + "; ".join(pairs2) + ".")
    return {"type": "passage", "title": scen["title"], "text": text}


def experiment_table(ds, two=False):
    """A research-summary table whose caption carries the method."""
    scen, cinfo = ds["scen"], ds["cond"]
    c0 = cinfo["phrases"][0] if cinfo else ""
    method1 = _method_text(scen, c0)
    cap = f"Experiment 1: {method1}"
    if two and cinfo:
        cap += (f" Experiment 2: The procedure was repeated {cinfo['phrases'][1]}, "
                f"with everything else unchanged. Table 1 lists the results of both "
                f"experiments.")
    else:
        cap += " Table 1 lists the results."
    return table_stimulus(ds, caption=cap)


# --------------------------------------------------------------------------- #
# Emission helpers
# --------------------------------------------------------------------------- #
def _spec(kind, **kw):
    return "science:" + kind + "".join(f";{k}={v}" for k, v in kw.items())


_NUM_UNIT_RE = re.compile(r"^([−-]?\d+(?:\.\d+)?)\s*(\S*)$")


def _num_and_unit(text):
    m = _NUM_UNIT_RE.match(text.strip())
    return (float(m.group(1).replace("−", "-")), m.group(2)) if m else None


def _value(text):
    """The number an option states ("1.27 s", "pH 7", "+35%"), or None if it is not one number."""
    m = re.match(r"^(?:pH )?([+−-]?\d+(?:\.\d+)?)(?!.*\d)", text.strip())
    return float(m.group(1).replace("−", "-")) if m else None


def _spread(rng, right, wrong, n=3):
    """``n`` wrong numeric options, chosen so that the right one is as likely to be the
    smallest or the largest of the four as one in between.

    ``wrong`` holds (text, note) pairs, best mistakes first; every one is a mistake the
    family can explain. Returns None if fewer than ``n`` differ from the right answer.
    """
    r = _value(right)
    below, above, seen = [], [], {r}
    for text, note in wrong:
        v = _value(text)
        if v is None or v in seen:
            continue
        seen.add(v)
        (below if v < r else above).append((text, note))
    feasible = [k for k in range(n + 1) if k <= len(below) and n - k <= len(above)]
    if not feasible:
        return None
    target = rng.randrange(n + 1)
    k = min(feasible, key=lambda k: (abs(k - target), k))
    return below[:k] + above[:n - k]


def _by_length(rng, right, pool, n=3):
    """``n`` wrong options out of a longer pool, chosen so that the right one is as often the
    longest or the shortest of the four as one in between."""
    pool = list(pool)
    rng.shuffle(pool)
    below = [p for p in pool if len(p[0]) < len(right)]
    above = [p for p in pool if len(p[0]) >= len(right)]
    feasible = [k for k in range(n + 1) if k <= len(below) and n - k <= len(above)]
    if not feasible:
        return None
    target = rng.randrange(n + 1)
    k = min(feasible, key=lambda k: (abs(k - target), k))
    return below[:k] + above[:n - k]


def _emit(rng, prompt, correct, distractors, *, subskill, explanation, qtype,
          est, tags, stimulus, verify=None):
    def tidy(text):                         # "17.9 °C" and "56 %", from a number and its unit
        return re.sub(r"(\d) (?=[%°])", r"\1", text)
    correct, distractors = tuple(map(tidy, correct)), [tuple(map(tidy, d)) for d in distractors]
    explanation = tidy(explanation)
    texts = [correct[0]] + [d[0] for d in distractors]
    if len(set(t.strip() for t in texts)) != len(texts) or len(distractors) < 3:
        return None
    # Equal VALUES count as duplicates too ("1.9" vs "1.90", "4" vs "4.0"): two
    # choices that say the same number are two right answers or a giveaway.
    vals = [_num_and_unit(t) for t in texts[:4]]
    vals = [v for v in vals if v is not None]
    if len(set(vals)) != len(vals):
        return None
    options, ci, rats = shuffle_with_correct(rng, correct, distractors[:3])
    return mc(prompt, options, ci, rats, subskill=subskill, explanation=explanation,
              qtype=qtype, est=est, tags=tags, stimulus=stimulus, verify=verify)


def _retry(fn):
    """Families return None when a random draw yields an ambiguous item; keep
    drawing (deterministically, from the same rng) until one is clean."""
    @functools.wraps(fn)
    def wrapper(rng, difficulty):
        for _ in range(80):
            body = fn(rng, difficulty)
            if body is not None:
                return body
        raise RuntimeError(f"{fn.__name__}: no clean item after 80 draws")
    return wrapper


def _n_rows(rng, difficulty):
    return rng.randint(4, 5) if difficulty == "easy" else rng.randint(5, 6)


def _lower_first(s):
    return s[0].lower() + s[1:] if s else s


def _cap_first(s):
    if not s or s.startswith("pH"):
        return s
    return s[0].upper() + s[1:]


def _direction_word(shape):
    return {"inc": "increased", "dec": "decreased", "peak": "increased, then decreased",
            "valley": "decreased, then increased", "flat": "stayed about the same"}[shape]


# --------------------------------------------------------------------------- #
# Data representation
# --------------------------------------------------------------------------- #
DR_TAGS = ["science", "data-representation"]


@_retry
def dr_lookup_value(rng, difficulty):
    scen = _pick_scenario(rng)
    use_cond = bool(scen.get("cond")) and rng.random() < 0.35
    ds = build(rng, scen, cond="cond" if use_cond else None, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    cols = ds["cols"]
    ci = rng.randrange(len(cols))
    col = cols[ci]
    n = len(ds["xs"])
    i = rng.randrange(n)
    x, xu, yu = ds["xstrs"][i], ds["xunit"], col["unit"]
    where = f" {col['when']}" if col["label"] else ""
    desc = col["desc"]
    prompt = rng.choice([
        f"According to Table 1, when {scen['x_desc']} was {_xv(ds, x)}, {desc}{where} was:",
        f"Based on Table 1, {desc} recorded {_xat(ds, x)}{where} was:",
        f"In Table 1, which of the following is {desc}{where} {_xat(ds, x)}?",
    ])
    right = _vu(col["strs"][i], yu)
    wrong = []
    if len(cols) > 1:
        other = cols[1 - ci]
        wrong.append((_vu(other["strs"][i], other["unit"]),
                      f"This value comes from the {other['header']} column, not the column asked about."))
    for j in sorted((j for j in range(n) if j != i), key=lambda j: abs(j - i)):
        side = {-1: "in the row above, ", 1: "in the row below, "}.get(j - i, "")
        wrong.append((_vu(col["strs"][j], yu), f"This is the value {side}for {_vu(ds['xstrs'][j], xu)}."))
    distractors = _spread(rng, right, wrong)
    if distractors is None:
        return None
    correct = (right, f"Correct. Find the row for {_vu(x, xu)} and read across to the "
                      f"{col['header']} column.")
    expl = (f"Locate {_vu(x, xu)} in the {ds['xheader']} column, then read the "
            f"{col['header']} entry in that row: {right}.")
    return _emit(rng, prompt, correct, distractors, subskill="table_lookup",
                 explanation=expl, qtype=QT_TABLE, est=40, tags=DR_TAGS + ["lookup"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("lookup", x=x, col=ci + 1))


def _pick_shape(rng):
    """A scenario and the series whose direction is asked, every shape often enough that no
    description of a trend can be ruled out unread."""
    shape = rng.choice(["inc", "inc", "dec", "dec", "peak", "valley", "flat"])
    pool = [(s, i) for s in SCENARIOS + SHAPE_SCENARIOS for i, ser in enumerate(s["series"]) if ser["shape"] == shape]
    return rng.choice(pool)


_DIRECTION_WHY = {
    "inc": "Every value is greater than the one before it; none falls.",
    "dec": "Every value is less than the one before it; none rises.",
    "peak": "The values rise to a highest one partway along and then fall.",
    "valley": "The values fall to a lowest one partway along and then rise.",
    "flat": "The values differ only in the last digit, up and down with no trend.",
}


def _direction_note(shape, offered, ds, col):
    """Why the description ``offered`` does not fit values of the shape ``shape``."""
    turn = {"peak": max, "valley": min}.get(shape)
    if turn:
        k = col["vals"].index(turn(col["vals"]))
        at = _vu(ds["xstrs"][k], ds["xunit"])
        first, then = ("rise", "fall") if shape == "peak" else ("fall", "rise")
        if offered == {"peak": "inc", "valley": "dec"}[shape]:
            return f"The values {first} only up to {at}; after that they {then}."
        if offered == {"peak": "dec", "valley": "inc"}[shape]:
            return f"The values {then} only after {at}; before that they {first}."
        if offered == "flat":
            return f"The values change clearly: they {first} up to {at} and then {then}."
        return f"The order is reversed: the values {first} first and {then} afterward."
    if shape == "flat":
        lo, hi = min(col["vals"]), max(col["vals"])
        return (f"The values stay between {_fmt(lo, ds['dec'])} and {_fmt(hi, ds['dec'])} and go back and forth; "
                "such small differences are not a trend.")
    words = {"inc": "rise", "dec": "fall"}
    if offered == "flat":
        return f"The values go from {col['strs'][0]} to {col['strs'][-1]}; they did not stay the same."
    if offered in words:
        return f"The values {words[shape]} from {col['strs'][0]} to {col['strs'][-1]}, the opposite direction."
    return f"The values {words[shape]} at every step; they never turn around."


@_retry
def dr_direction(rng, difficulty):
    scen, ci = _pick_shape(rng)
    ds = build(rng, scen, n=max(5, _n_rows(rng, difficulty)))
    if ds is None:
        return None
    col = ds["cols"][ci]
    shape = col["shape"]
    x0, x1 = _vu(ds["xstrs"][0], ds["xunit"]), _vu(ds["xstrs"][-1], ds["xunit"])
    prompt = rng.choice([
        f"According to Table 1, as {scen['x_desc']} increased from {x0} to {x1}, {col['desc']}:",
        f"Based on the data in Table 1, {_range_phrase(scen)}, {col['desc']}:",
        f"Which of the following best describes how {col['desc']} changed as "
        f"{scen['x_desc']} increased from {x0} to {x1}?",
    ])
    texts = {
        "inc": "increased only",
        "dec": "decreased only",
        "peak": "increased, then decreased",
        "valley": "decreased, then increased",
        "flat": "stayed about the same",
    }
    correct = (texts[shape], "Correct. " + _DIRECTION_WHY[shape])
    others = [k for k in texts if k != shape]
    rng.shuffle(others)
    distractors = [(texts[k], _direction_note(shape, k, ds, col)) for k in others[:3]]
    expl = (f"Compare each value with the one above it: {', '.join(col['strs'])}. "
            f"{_cap_first(col['desc'])} {texts[shape].replace(' only', '')}.")
    return _emit(rng, prompt, correct, distractors, subskill="trend_direction",
                 explanation=expl, qtype=QT_TABLE, est=45, tags=DR_TAGS + ["direction"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("trend", col=ci + 1, expect=shape))


@_retry
def dr_extreme(rng, difficulty):
    # In a table that only rises or falls the extremes are the first and last rows, so half
    # of the draws come from results with a turning point.
    turning = [s for s in SCENARIOS + SHAPE_SCENARIOS if s["shape"] in ("peak", "valley")]
    scen = rng.choice(turning) if rng.random() < 0.6 else _pick_scenario(rng)
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    vals = col["vals"]
    want_max = {"peak": rng.random() < 0.85, "valley": rng.random() < 0.15}.get(col["shape"], rng.random() < 0.5)
    key = max if want_max else min
    target = key(vals)
    if vals.count(target) != 1:
        return None
    i = vals.index(target)
    word = "greatest" if want_max else "least"
    xu = ds["xunit"]
    prompt = rng.choice([
        f"According to Table 1, {col['desc']} was {word} when {scen['x_desc']} was:",
        f"Based on Table 1, {'in' if scen['x_short'] == 'year' else 'at'} which {scen['x_short']} "
        f"was {col['desc']} {word}?",
        f"For which value of {scen['x_short']} in Table 1 was {col['desc']} the {word}?",
    ])
    right = _vu(ds["xstrs"][i], xu)
    correct = (right,
               f"Correct. The {word} value in the {col['header']} column is "
               f"{_vu(col['strs'][i], col['unit'])}, in the row for {right}.")
    opp = vals.index((min if want_max else max)(vals))
    wrong = [(_vu(ds["xstrs"][opp], xu),
              f"This is where {col['desc']} was {'least' if want_max else 'greatest'}, the opposite extreme.")]
    for j in sorted((j for j in range(len(vals)) if j not in (i, opp)), key=lambda j: abs(j - i)):
        wrong.append((_vu(ds["xstrs"][j], xu),
                      f"The value here, {_vu(col['strs'][j], col['unit'])}, is not the {word} in the column."))
    distractors = _spread(rng, right, wrong)
    if distractors is None:
        return None
    expl = (f"Scan the {col['header']} column for the {word} value, "
            f"{_vu(col['strs'][i], col['unit'])}, and read the {scen['x_short']} in that row.")
    return _emit(rng, prompt, correct, distractors, subskill="extreme_value",
                 explanation=expl, qtype=QT_TABLE, est=40, tags=DR_TAGS + ["extreme"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("extreme", mode="max" if want_max else "min", col=ci + 1))


@_retry
def dr_inverse_lookup(rng, difficulty):
    scen = _pick_scenario(rng)
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    if len(set(col["strs"])) != len(col["strs"]):
        return None
    i = rng.randrange(len(ds["xs"]))
    xu, yu = ds["xunit"], col["unit"]
    v = _vu(col["strs"][i], yu)
    prompt = rng.choice([
        f"According to Table 1, {col['desc']} was {v} when {scen['x_desc']} was:",
        f"In Table 1, a value of {v} for {col['desc']} corresponds to which "
        f"{scen['x_short']}?",
        f"Based on Table 1, {'in' if scen['x_short'] == 'year' else 'at'} which {scen['x_short']} was {col['desc']} {v}?",
    ])
    correct = (_vu(ds["xstrs"][i], xu),
               f"Correct. Find {v} in the {col['header']} column and read the "
               f"{scen['x_short']} in the same row.")
    distractors = []
    for j in sorted(range(len(ds["xs"])), key=lambda j: abs(j - i)):
        if j != i and len(distractors) < 3:
            distractors.append((_vu(ds["xstrs"][j], xu),
                                f"{_cap_first(_at(ds, ds['xstrs'][j]))} the table lists "
                                f"{_vu(col['strs'][j], yu)}, not {v}."))
    expl = (f"Search the {col['header']} column for {v}; it appears in the row where "
            f"{scen['x_short']} is {_vu(ds['xstrs'][i], xu)}.")
    return _emit(rng, prompt, correct, distractors, subskill="table_lookup",
                 explanation=expl, qtype=QT_TABLE, est=40, tags=DR_TAGS + ["lookup"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("invlookup", v=col["strs"][i], col=ci + 1))


@_retry
def dr_figure_read(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: len(s["series"]) == 1)
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    col = ds["cols"][0]
    vals = col["vals"]
    n = len(vals)
    i = rng.randrange(n)
    # Neighboring points must be clearly separated for a visual read.
    rng_v = max(vals) - min(vals)
    if any(abs(vals[j] - vals[i]) < 0.12 * rng_v for j in range(n) if j != i):
        return None
    x, xu, yu = ds["xstrs"][i], ds["xunit"], col["unit"]
    prompt = rng.choice([
        f"According to Figure 1, when {scen['x_desc']} was {_xv(ds, x)}, {col['desc']} was "
        f"closest to:",
        f"Based on Figure 1, {col['desc']} {_xat(ds, x)} was approximately:",
    ])
    right = _vu(col["strs"][i], yu)
    correct = (right,
               f"Correct. The point plotted at {_vu(x, xu)} on the horizontal axis sits at "
               f"about {right} on the vertical axis.")
    wrong = [(_vu(col["strs"][j], yu),
              f"This is the height of the point at {_vu(ds['xstrs'][j], xu)}, "
              f"a different position on the horizontal axis.")
             for j in sorted((j for j in range(n) if j != i), key=lambda j: abs(j - i))]
    distractors = _spread(rng, right, wrong)
    if distractors is None:
        return None
    expl = (f"Find {_vu(x, xu)} on the horizontal axis, move up to the plotted point, and read "
            f"its height on the vertical axis: about {right}.")
    return _emit(rng, prompt, correct, distractors, subskill="figure_reading",
                 explanation=expl, qtype=QT_MC, est=45, tags=DR_TAGS + ["figure"],
                 stimulus=figure_stimulus(ds), verify=_spec("fig_lookup", x=x))


@_retry
def dr_difference(rng, difficulty):
    scen = _pick_scenario(rng)
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    n = len(ds["xs"])
    dec, xu, yu = ds["dec"], ds["xunit"], col["unit"]
    i, j = sorted(rng.sample(range(n), 2))
    if j - i < 2 and n > 3 and rng.random() < 0.7:
        return None  # prefer non-adjacent rows most of the time
    d = round(abs(col["vals"][j] - col["vals"][i]), dec)
    if d == 0:
        return None
    xi, xj = _vu(ds["xstrs"][i], xu), _vu(ds["xstrs"][j], xu)
    ai, aj = _at(ds, ds["xstrs"][i]), _at(ds, ds["xstrs"][j])
    more = "increase" if col["vals"][j] > col["vals"][i] else "decrease"
    prompt = rng.choice([
        f"According to Table 1, the difference between {col['desc']} {aj} and {ai} is:",
        f"Based on Table 1, by how much did {col['desc']} {more} as {scen['x_desc']} went "
        f"from {xi} to {xj}?",
        f"In Table 1, how much {'greater' if more == 'increase' else 'less'} was "
        f"{col['desc']} {aj} than {ai}?",
    ])
    right = _gap(_fmt(d, dec), yu)
    correct = (right, f"Correct. {_minus(col, i, j)} = {_fmt(d, dec)}.")
    wrong = []
    # No option carries a minus sign: "by how much" has a positive answer, and the sign alone would rule it out.
    for a, b, used, meant in ((j + 1, i, j + 1, xj), (j, i - 1, i - 1, xi), (j - 1, i, j - 1, xj), (j, i + 1, i + 1, xi)):
        if 0 <= a < n and 0 <= b < n and a != b:
            dd = round(abs(col["vals"][a] - col["vals"][b]), dec)
            if dd > 0:
                wrong.append((_gap(_fmt(dd, dec), yu),
                              f"This uses the row for {_vu(ds['xstrs'][used], xu)} instead of {meant}."))
    wrong += [(_gap(col["strs"][k], yu), f"This is the value {at} itself, not the difference between the two rows.")
              for k, at in ((j, aj), (i, ai)) if col["vals"][k] > 0]
    wrong.append((_gap(_fmt(round(col["vals"][j] + col["vals"][i], dec), dec), yu),
                  "This adds the two values instead of subtracting them."))
    distractors = _spread(rng, right, wrong)
    if distractors is None:
        return None
    expl = (f"Read {col['desc']} {aj} ({col['strs'][j]}) and {ai} ({col['strs'][i]}); "
            f"the difference is {_gap(_fmt(d, dec), yu)}.")
    return _emit(rng, prompt, correct, distractors, subskill="compare_entries",
                 explanation=expl, qtype=QT_TABLE, est=55, tags=DR_TAGS + ["difference"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("diff", x1=ds["xstrs"][i], x2=ds["xstrs"][j], col=ci + 1))


@_retry
def dr_ratio(rng, difficulty):
    scen = _pick_scenario(rng, _ratio_ok)
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    n = len(ds["xs"])
    i, j = rng.sample(range(n), 2)
    vi, vj = col["vals"][i], col["vals"][j]
    if vi <= 0 or vj <= 0:
        return None
    if vj < vi:
        i, j, vi, vj = j, i, vj, vi
    r = round(vj / vi, 1)
    if r < 1.5 or r > 20:
        return None
    xu = ds["xunit"]
    ai, aj = _at(ds, ds["xstrs"][i]), _at(ds, ds["xstrs"][j])
    prompt = rng.choice([
        f"According to Table 1, {col['desc']} {aj} was approximately how many times "
        f"{col['desc']} {ai}?",
        f"Based on Table 1, the ratio of {col['desc']} {aj} to that {ai} is closest to:",
    ])
    right = f"{r:.1f}"
    correct = (right, f"Correct. {col['strs'][j]} ÷ {col['strs'][i]} ≈ {r:.1f}.")
    wrong = []
    for k in (j + 1, j - 1, i + 1, i - 1):
        if 0 <= k < n and k not in (i, j) and col["vals"][k] > 0:
            top, low = (col["vals"][k], vi) if k in (j - 1, j + 1) else (vj, col["vals"][k])
            if top / low >= 1.1:
                wrong.append((f"{top / low:.1f}",
                              f"This uses the row for {_vu(ds['xstrs'][k], xu)} instead of one of the rows asked about."))
    wrong += [(f"{vi / vj:.{max(2, len(right) - 1)}f}",
               f"This divides the smaller value by the larger one ({col['strs'][i]} ÷ {col['strs'][j]}); "
               "the question asks the reverse."),
              (_fmt(round(vj - vi, ds["dec"]), ds["dec"]), "This is the difference between the two values, not their ratio."),
              (f"{round(r - 1, 1):.1f}", "This compares the increase, not the larger value, with the smaller value; the ratio is 1 more."),
              (f"{round(r * 2, 1):.1f}", "This is twice the ratio; divide the two values again.")]
    distractors = _spread(rng, right, [w for w in wrong if abs(_value(w[0]) - vj / vi) > 0.08 * r])
    if distractors is None:
        return None
    expl = (f"Divide the larger value by the smaller: {col['strs'][j]} ÷ {col['strs'][i]} "
            f"≈ {r:.1f}, so the value {aj} is about {r:.1f} times that {ai}.")
    return _emit(rng, prompt, correct, distractors, subskill="compare_entries",
                 explanation=expl, qtype=QT_TABLE, est=60, tags=DR_TAGS + ["ratio"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("ratio", x1=ds["xstrs"][i], x2=ds["xstrs"][j], col=ci + 1))


def _statements(ds, ci):
    """Candidate statements about one column: (text, truth, note, tag). The note gives the facts
    of the table, so it serves a true and a false statement alike; two statements with the same
    tag compare the same two entries, and are not offered together."""
    scen, col = ds["scen"], ds["cols"][ci]
    xs, yu = ds["xstrs"], col["unit"]
    vals, strs = col["vals"], col["strs"]
    n = len(vals)
    desc = _cap_first(col["desc"])
    out = []
    imax = max(range(n), key=lambda j: vals[j])
    imin = min(range(n), key=lambda j: vals[j])
    at = [_at(ds, x) for x in xs]
    for i in range(n):
        out.append((f"{desc} was greatest {at[i]}.", i == imax,
                    f"The greatest value, {_vu(strs[imax], yu)}, is {at[imax]}.", ("max", i)))
        out.append((f"{desc} was least {at[i]}.", i == imin,
                    f"The least value, {_vu(strs[imin], yu)}, is {at[imin]}.", ("min", i)))
    for a in range(n):
        for b in range(n):
            if a == b:
                continue
            pair = ("pair", min(a, b), max(a, b))
            out.append((f"{desc} was greater {at[a]} than {at[b]}.", vals[a] > vals[b],
                        f"The table lists {_vu(strs[a], yu)} {at[a]} and {_vu(strs[b], yu)} {at[b]}.", pair))
            if vals[b] > 0 and _ratio_ok(scen):
                out.append((f"{desc} {at[a]} was more than twice its value {at[b]}.", vals[a] > 2 * vals[b],
                            f"Twice {_vu(strs[b], yu)} is {_vu(_fmt(2 * vals[b], ds['dec']), yu)}, "
                            f"and the value {at[a]} is {_vu(strs[a], yu)}.", pair))
    step = scen["x_short"]
    shape = col["shape"]
    out.append((f"{desc} increased with every increase in {step}.", _strict(vals, True), _DIRECTION_WHY[shape], ("way", 0)))
    out.append((f"{desc} decreased with every increase in {step}.", _strict(vals, False), _DIRECTION_WHY[shape], ("way", 0)))
    out.append((f"{desc} rose to a maximum and then fell.", shape == "peak", _DIRECTION_WHY[shape], ("way", 0)))
    return out


def _statement_kind(text):
    """Coarse form of a generated statement, used to pick keys evenly across forms
    so the long comparative form is not the key disproportionately often."""
    for key in ("At every", "Under both conditions", "difference between the two conditions", "was greatest", "was least",
                "more than twice", "was greater", "every increase", "rose to a maximum"):
        if key in text:
            return key
    return "other"


def _pick_statements(rng, cands, n_false=3):
    """One true statement and ``n_false`` false ones. The form of each is drawn first ("was
    greatest", "more than twice"), so that no form is right, or wrong, more often than others."""
    trues = [c for c in cands if c[1]]
    falses = [c for c in cands if not c[1]]
    if not trues or len(falses) < n_false:
        return None
    kind = rng.choice(sorted({_statement_kind(c[0]) for c in trues}))
    t = rng.choice([c for c in trues if _statement_kind(c[0]) == kind])
    chosen, tags = [], {t[3]}
    while len(chosen) < n_false:
        left = [f for f in falses if f[3] not in tags]
        if not left:
            return None
        kind = rng.choice(sorted({_statement_kind(f[0]) for f in left}))
        f = rng.choice([f for f in left if _statement_kind(f[0]) == kind])
        chosen.append(f)
        tags.add(f[3])
    return t, chosen


@_retry
def dr_consistent_statement(rng, difficulty):
    scen = _pick_scenario(rng)
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    picked = _pick_statements(rng, _statements(ds, ci))
    if picked is None:
        return None
    t, falses = picked
    prompt = rng.choice([
        "Which of the following statements is consistent with the data in Table 1?",
        "Which statement about the results in Table 1 is supported by the data?",
        "Based on Table 1, which of the following statements is true?",
    ])
    correct = (t[0], "Correct. " + t[2])
    distractors = [(f[0], f[2]) for f in falses]
    expl = f"Test each statement against the table. Only \"{t[0]}\" holds: {t[2][0].lower() + t[2][1:]}"
    return _emit(rng, prompt, correct, distractors, subskill="consistent_statement",
                 explanation=expl, qtype=QT_TABLE, est=70, tags=DR_TAGS + ["statement"],
                 stimulus=table_stimulus(ds))


@_retry
def dr_condition_compare(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: s.get("cond"))
    ds = build(rng, scen, cond="cond", n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    a, b = ds["cols"]
    n = len(ds["xs"])
    i = rng.randrange(n)
    dec, xu, yu = ds["dec"], ds["xunit"], a["unit"]
    d = round(abs(a["vals"][i] - b["vals"][i]), dec)
    hi = a if a["vals"][i] > b["vals"][i] else b
    lo = b if hi is a else a
    x = _vu(ds["xstrs"][i], xu)
    # Two conditions by two amounts: every part of an option appears twice, so counting parts gives nothing away.
    others = [(j, dj) for j in range(n) if j != i
              for dj in [round(abs(a["vals"][j] - b["vals"][j]), dec)] if dj not in (d, 0)]
    if not others:
        return None
    j, dj = min(others, key=lambda p: (abs(p[0] - i), rng.random()))
    xj = _vu(ds["xstrs"][j], xu)
    prompt = rng.choice([
        f"According to Table 1, {_xat(ds, ds['xstrs'][i])}, {a['desc']} was greater under "
        f"which condition, and by how much?",
        f"Based on Table 1, when {scen['x_desc']} was {_xv(ds, ds['xstrs'][i])}, which condition gave the greater "
        f"{a['short']}, and what was the difference between the two conditions?",
    ])
    def option(col, gap):
        return f"{_cap_first(col['label'])}, by {_gap(_fmt(gap, dec), yu)}"
    correct = (option(hi, d),
               f"Correct. At {x}: {hi['label']} {hi['strs'][i]} versus {lo['label']} "
               f"{lo['strs'][i]}, a difference of {_fmt(d, dec)}.")
    distractors = [(option(lo, d), f"The difference is right, but {lo['label']} gave the smaller value at {x}."),
                   (option(hi, dj), f"The condition is right, but this is the difference at {xj}, not at {x}."),
                   (option(lo, dj), f"At {x} {lo['label']} gave the smaller value, and this is the difference at {xj}.")]
    expl = (f"In the {x} row, compare the two condition columns: {hi['strs'][i]} ({hi['label']}) "
            f"minus {lo['strs'][i]} ({lo['label']}) = {_gap(_fmt(d, dec), yu)}.")
    return _emit(rng, prompt, correct, distractors, subskill="compare_entries",
                 explanation=expl, qtype=QT_TABLE, est=65, tags=DR_TAGS + ["conditions"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("conddiff", x=ds["xstrs"][i]))


@_retry
def dr_count_above(rng, difficulty):
    scen = _pick_scenario(rng)
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    vals = col["vals"]
    n = len(vals)
    # threshold strictly between two values so no entry equals it
    srt = sorted(vals)
    k = rng.randrange(n - 1)
    if srt[k] == srt[k + 1]:
        return None
    thr = round((srt[k] + srt[k + 1]) / 2, ds["dec"] + 1)
    if thr in vals:
        return None
    above = rng.random() < 0.5
    hits = [s for s, v in zip(col["strs"], vals) if (v > thr if above else v < thr)]
    count = len(hits)
    word = "greater" if above else "less"
    thr_s = _vu(f"{thr:.{ds['dec'] + 1}f}".rstrip("0").rstrip("."), col["unit"])
    prompt = rng.choice([
        f"According to Table 1, for how many of the {n} values of {scen['x_short']} tested was "
        f"{col['desc']} {word} than {thr_s}?",
        f"In how many rows of Table 1 is {col['desc']} {word} than {thr_s}?",
    ])
    listed = ", ".join(hits)
    correct = (str(count), f"Correct. {_count(count, 'entries').capitalize()} in the {col['header']} column "
                           f"{'is' if count == 1 else 'are'} {word} than {thr_s}: {listed}.")
    wrong = [(str(c), f"This counts the entries {'less' if above else 'greater'} than {thr_s} instead."
              if c == n - count else
              f"This is the number of rows in the table; not every entry is {word} than {thr_s}." if c == n else
              f"Only {listed} {'is' if count == 1 else 'are'} {word} than {thr_s}: {count}, not {c}.")
             for c in sorted(range(1, n + 1), key=lambda c: (c != n - count, abs(c - count))) if c != count]
    distractors = _spread(rng, str(count), wrong)
    if distractors is None:
        return None
    expl = (f"Compare each entry in the {col['header']} column with {thr_s}. {listed} {'is' if count == 1 else 'are'} "
            f"{word}, so the count is {count}.")
    return _emit(rng, prompt, correct, distractors, subskill="consistent_statement",
                 explanation=expl, qtype=QT_TABLE, est=55, tags=DR_TAGS + ["count"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("count", op="gt" if above else "lt", v=thr, col=ci + 1))


def _cond_statements(ds):
    scen = ds["scen"]
    a, b = ds["cols"]
    xs, xu, yu = ds["xstrs"], ds["xunit"], a["unit"]
    n = len(xs)
    desc = _cap_first(a["desc"])
    out = []
    for hi, lo in ((a, b), (b, a)):
        rows = [f"{hi['strs'][i]} and {lo['strs'][i]} at {_vu(xs[i], xu)}" for i in (0, n - 1)]
        out.append((f"At every {scen['x_short']} tested, {a['desc']} was greater {hi['when']} than {lo['when']}.",
                    all(p > q for p, q in zip(hi["vals"], lo["vals"])),
                    f"Compare the columns row by row ({hi['label']}, then {lo['label']}): {rows[0]}, and so on to {rows[1]}.",
                    ("every", 0)))
    diffs = [round(abs(va - vb), ds["dec"]) for va, vb in zip(a["vals"], b["vals"])]
    for word, extreme in (("greatest", max), ("smallest", min)):
        k = diffs.index(extreme(diffs))
        if diffs.count(diffs[k]) > 1:
            continue
        for i in range(n):
            out.append((f"The difference between the two conditions was {word} at {_vu(xs[i], xu)}.", i == k,
                        f"The {word} gap between the columns, {_vu(_fmt(diffs[k], ds['dec']), yu)}, is at {_vu(xs[k], xu)}.",
                        (word, i)))
    for p, (col, other) in enumerate(((a, b), (b, a))):
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                out.append((f"{desc} {col['when']} at {_vu(xs[i], xu)} was greater than "
                            f"{a['desc']} {other['when']} at {_vu(xs[j], xu)}.",
                            col["vals"][i] > other["vals"][j],
                            f"The table lists {_vu(col['strs'][i], yu)} ({col['label']}, "
                            f"{_vu(xs[i], xu)}) and {_vu(other['strs'][j], yu)} ({other['label']}, "
                            f"{_vu(xs[j], xu)}).", ("pair", *((i, j) if p == 0 else (j, i)))))
    shape = a["shape"]
    way = {"inc": "increased", "dec": "decreased", "peak": "increased, then decreased", "valley": "decreased, then increased"}
    for k, text in way.items():
        out.append((f"Under both conditions, {a['desc']} {text} as {scen['x_short']} increased.", k == shape,
                    f"In each column {_DIRECTION_WHY[shape][0].lower() + _DIRECTION_WHY[shape][1:]}", ("way", 0)))
    return out


@_retry
def dr_condition_statement(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: s.get("cond"))
    ds = build(rng, scen, cond="cond", n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    picked = _pick_statements(rng, _cond_statements(ds))
    if picked is None:
        return None
    t, falses = picked
    prompt = rng.choice([
        "Which of the following statements about the two conditions is supported by Table 1?",
        "Based on Table 1, which statement comparing the two conditions is accurate?",
        "Which conclusion about the two conditions is consistent with the data in Table 1?",
    ])
    correct = (t[0], "Correct. " + t[2])
    distractors = [(f[0], f[2]) for f in falses]
    expl = f"Test each statement against both condition columns. Only one holds: {t[2][0].lower() + t[2][1:]}"
    return _emit(rng, prompt, correct, distractors, subskill="consistent_statement",
                 explanation=expl, qtype=QT_TABLE, est=80, tags=DR_TAGS + ["conditions", "statement"],
                 stimulus=table_stimulus(ds))


def _percent_wrong(ds, col, i, j, pct):
    """Wrong percent changes from row i to row j, as (percent, note). A fall can be no more
    than 100%, so nothing larger is offered for one."""
    vi, vj = col["vals"][i], col["vals"][j]
    xu, n = ds["xunit"], len(col["vals"])
    out = [(abs(vj - vi) / vj * 100 if vj else 0, f"This divides the change by the final value ({col['strs'][j]}) "
                                                 f"instead of the starting value ({col['strs'][i]})."),
           (vj / vi * 100, "This is the final value as a percent of the starting value, not the percent change.")]
    for k in (j - 1, j + 1):
        if i < k < n:
            out.append((abs(col["vals"][k] - vi) / vi * 100,
                        f"This uses the row for {_vu(ds['xstrs'][k], xu)} instead of {_vu(ds['xstrs'][j], xu)}."))
    if i + 1 < j and col["vals"][i + 1] > 0:
        out.append((abs(vj - col["vals"][i + 1]) / col["vals"][i + 1] * 100,
                    f"This starts from the row for {_vu(ds['xstrs'][i + 1], xu)} instead of {_vu(ds['xstrs'][i], xu)}."))
    out += [(abs(pct) / 2, "This is half the percent change; divide the whole change by the starting value."),
            (abs(pct) * 2, "This is twice the percent change; divide the change by the starting value once.")]
    keep = []
    for v, why in out:
        v = round(v)
        if v >= 1 and (pct > 0 or v < 100) and abs(v - abs(pct)) >= max(3, 0.06 * abs(pct)) \
                and all(abs(v - w) >= 2 for w, _ in keep):
            keep.append((v, why))
    return keep


@_retry
def dr_percent_change(rng, difficulty):
    scen = _pick_scenario(rng, _ratio_ok)
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    n = len(ds["xs"])
    i = rng.choice([0, 0, 1])
    j = rng.choice([n - 1, n - 2, n - 2])
    if j <= i:
        return None
    vi, vj = col["vals"][i], col["vals"][j]
    if vi <= 0 or vj <= 0:
        return None
    pct = round((vj - vi) / vi * 100)
    if not 8 <= abs(pct) <= 900:
        return None
    xu = ds["xunit"]
    xi, xj = _vu(ds["xstrs"][i], xu), _vu(ds["xstrs"][j], xu)
    word = "increase" if pct > 0 else "decrease"
    prompt = rng.choice([
        f"According to Table 1, the percent {word} in {col['desc']} from {xi} to {xj} is closest to:",
        f"Based on Table 1, by approximately what percent did {col['desc']} {word} between "
        f"{xi} and {xj}?",
    ])
    right = f"{abs(pct)}%"
    correct = (right, f"Correct. The change is {_minus(col, i, j)} = {_fmt(abs(vj - vi), ds['dec'])}, and "
                      f"{_fmt(abs(vj - vi), ds['dec'])} ÷ {col['strs'][i]} × 100 ≈ {abs(pct)}.")
    distractors = _spread(rng, right, [(f"{v}%", why) for v, why in _percent_wrong(ds, col, i, j, pct)])
    if distractors is None:
        return None
    expl = (f"Percent change = change ÷ starting value × 100 = ({_minus(col, i, j)}) ÷ "
            f"{col['strs'][i]} × 100 ≈ {abs(pct)}, {'an increase' if pct > 0 else 'a decrease'} of about {abs(pct)}%.")
    return _emit(rng, prompt, correct, distractors, subskill="compare_entries",
                 explanation=expl, qtype=QT_TABLE, est=75, tags=DR_TAGS + ["percent"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("pct", x1=ds["xstrs"][i], x2=ds["xstrs"][j], col=ci + 1))


@_retry
def dr_cross_condition_lookup(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: s.get("cond"))
    ds = build(rng, scen, cond="cond", n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    a, b = ds["cols"]
    src, dst = (a, b) if rng.random() < 0.5 else (b, a)
    n = len(ds["xs"])
    i = rng.randrange(n)
    # a target value closer to src[i] than to any other src entry
    unit = 10 ** (-ds["dec"])
    gaps = [abs(src["vals"][j] - src["vals"][i]) for j in range(n) if j != i]
    if min(gaps) < 4 * unit:
        return None
    delta = rng.choice([-1, 1]) * unit * rng.randint(1, max(1, int(min(gaps) / unit / 3)))
    target = round(src["vals"][i] + delta, ds["dec"])
    if target in src["vals"] or target <= 0:
        return None
    ts = _vu(_fmt(target, ds["dec"]), src["unit"])
    xu, yu = ds["xunit"], a["unit"]
    prompt = rng.choice([
        f"Consider the {scen['x_short']} in Table 1 at which {a['desc']} {src['when']} was "
        f"closest to {ts}. At that {scen['x_short']}, {a['desc']} {dst['when']} was:",
        f"In Table 1, find the row in which {a['desc']} {src['when']} is nearest {ts}. What "
        f"was {a['desc']} {dst['when']} in that row?",
    ])
    right = _vu(dst["strs"][i], yu)
    correct = (right,
               f"Correct. The {src['label']} value closest to {ts} is {src['strs'][i]}, at "
               f"{_vu(ds['xstrs'][i], xu)}; the {dst['label']} entry in that row is {dst['strs'][i]}.")
    near = min(range(n), key=lambda j: abs(dst["vals"][j] - target))
    wrong = [(_vu(src["strs"][i], yu),
              f"This is the {src['label']} value in that row; the question asks for the {dst['label']} value.")]
    if near != i:
        wrong.append((_vu(src["strs"][near], yu),
                      f"This finds {ts} in the {dst['label']} column and reads the {src['label']} column, the wrong way around."))
    for j in sorted((j for j in range(n) if j != i), key=lambda j: abs(j - i)):
        wrong.append((_vu(dst["strs"][j], yu),
                      f"This is the {dst['label']} value for {_vu(ds['xstrs'][j], xu)}, a different row."))
    distractors = _spread(rng, right, wrong)
    if distractors is None:
        return None
    expl = (f"First locate the {src['label']} entry nearest {ts}: {src['strs'][i]} at "
            f"{_vu(ds['xstrs'][i], xu)}. Then read the {dst['label']} column in that row: "
            f"{right}.")
    return _emit(rng, prompt, correct, distractors, subskill="table_lookup",
                 explanation=expl, qtype=QT_TABLE, est=80, tags=DR_TAGS + ["conditions", "lookup"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("closest_then", v=target, src=2 if src is b else 1,
                              dst=2 if dst is b else 1))


@_retry
def dr_average(rng, difficulty):
    scen = _pick_scenario(rng)
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    n = len(ds["xs"])
    i = rng.randrange(n - 2)
    seg = col["vals"][i:i + 3]
    dec = ds["dec"]
    avg = _half_up(sum(seg) / 3, dec)
    xu, yu = ds["xunit"], col["unit"]
    xi, xk = _vu(ds["xstrs"][i], xu), _vu(ds["xstrs"][i + 2], xu)
    prompt = rng.choice([
        f"According to Table 1, the average of {col['desc']} for the three values of "
        f"{scen['x_short']} from {xi} to {xk} is closest to:",
        f"Based on Table 1, what is the approximate mean of {col['desc']} over the rows from "
        f"{xi} through {xk}?",
    ])
    right = _vu(_fmt(avg, dec), yu)
    correct = (right, f"Correct. ({' + '.join(col['strs'][i:i + 3])}) ÷ 3 ≈ {_fmt(avg, dec)}.")
    wrong = [(_vu(_fmt(_half_up((seg[0] + seg[2]) / 2, dec), dec), yu),
              "This averages only the first and last of the three values."),
             (_vu(col["strs"][i + 1], yu), "This is the middle one of the three values, not their mean.")]
    for k in (i + 1, i - 1):
        if 0 <= k and k + 3 <= n:
            wrong.append((_vu(_fmt(_half_up(sum(col["vals"][k:k + 3]) / 3, dec), dec), yu),
                          f"This averages the rows from {_vu(ds['xstrs'][k], xu)} to {_vu(ds['xstrs'][k + 2], xu)} instead."))
    wrong += [(_vu(_fmt(_half_up(sum(col["vals"]) / n, dec), dec), yu), f"This averages all {n} rows of the table."),
              (_vu(_fmt(_half_up(sum(seg) / 2, dec), dec), yu), "This divides the sum of three values by 2."),
              (_vu(_fmt(round(sum(seg), dec), dec), yu), "This is the sum of the three values, not their mean.")]
    unit = 10 ** -dec                       # "closest to": no option may be a rounding away
    far = [w for w in wrong if abs(_value(w[0]) - sum(seg) / 3) >= max(2 * unit, 0.03 * avg)]
    distractors = _spread(rng, right, far)
    if distractors is None:
        return None
    expl = (f"Add the three entries ({', '.join(col['strs'][i:i + 3])}) and divide by 3: "
            f"about {right}.")
    return _emit(rng, prompt, correct, distractors, subskill="compare_entries",
                 explanation=expl, qtype=QT_TABLE, est=75, tags=DR_TAGS + ["average"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("avg3", x1=ds["xstrs"][i], col=ci + 1))


def _step_scenario(rng):
    """A scenario for "where was the biggest change": a third of the draws are S-shaped curves, whose
    steepest part is in the middle; elsewhere it is nearly always the first or the last step."""
    s_shaped = [SCENARIO_BY_ID[k] for k in ("titcurve", "paramecium")]
    return rng.choice(s_shaped) if rng.random() < 0.35 else \
        _pick_scenario(rng, lambda s: len(s["series"]) == 1 and s["shape"] != "peak")


@_retry
def dr_figure_biggest_step(rng, difficulty):
    scen = _step_scenario(rng)
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    col = ds["cols"][0]
    vals = col["vals"]
    steps = [abs(b - a) for a, b in zip(vals, vals[1:])]
    m = max(steps)
    if len(steps) < 4 or steps.count(m) != 1 or sorted(steps)[-1] - sorted(steps)[-2] < 0.15 * m:
        return None
    k = steps.index(m)
    xu = ds["xunit"]
    word = "increase" if col["shape"] == "inc" else "decrease"
    prompt = rng.choice([
        f"According to Figure 1, between which two consecutive values of {scen['x_short']} did "
        f"{col['desc']} {word} the most?",
        f"Based on Figure 1, the largest {word} in {col['desc']} between neighboring points "
        f"occurred between:",
    ])
    def pair(j):
        return f"{_vu(ds['xstrs'][j], xu)} and {_vu(ds['xstrs'][j + 1], xu)}"
    correct = (pair(k), f"Correct. The points at {pair(k)} are the farthest apart vertically "
                        f"({_fmt(m, ds['dec'])} {col['unit']}).".replace(" )", ")"))
    distractors = [(pair(j), f"The vertical change between these points is only "
                             f"{_fmt(steps[j], ds['dec'])}, less than {_fmt(m, ds['dec'])}.")
                   for j in sorted(range(len(steps)), key=lambda j: -steps[j]) if j != k][:3]
    expl = (f"Compare the vertical gaps between neighboring points; the gap between {pair(k)} "
            f"is the largest.")
    return _emit(rng, prompt, correct, distractors, subskill="figure_reading",
                 explanation=expl, qtype=QT_MC, est=70, tags=DR_TAGS + ["figure"],
                 stimulus=figure_stimulus(ds), verify=_spec("fig_maxstep"))


# --------------------------------------------------------------------------- #
# Trends and extrapolation
# --------------------------------------------------------------------------- #
TR_TAGS = ["science", "trends"]

_SHAPE_TEXT = {
    "inc_const": "increased by approximately the same amount for each step in {x}",
    "inc_slow": "increased, but by smaller and smaller amounts",
    "inc_acc": "increased, by larger and larger amounts",
    "dec_const": "decreased by approximately the same amount for each step in {x}",
    "dec_slow": "decreased, but by smaller and smaller amounts",
    "dec_acc": "decreased, by larger and larger amounts",
    "peak": "increased to a maximum and then decreased",
    "valley": "decreased to a minimum and then increased",
}


def _classify(vals, dec):
    """Shape + pacing of a column from its rounded values."""
    diffs = [b - a for a, b in zip(vals, vals[1:])]
    if all(d > 0 for d in diffs):
        base = "inc"
    elif all(d < 0 for d in diffs):
        base = "dec"
    else:
        return next((k for k in ("peak", "valley") if _shape_ok(vals, k)), None)
    m = [abs(d) for d in diffs]
    unit = 10 ** (-dec)
    mean = sum(m) / len(m)
    if max(m) - min(m) <= max(0.12 * mean, 1.5 * unit):
        return base + "_const"
    # Changes of 0.9, 0.8 and 0.7 plot as a line that is all but straight; ask for a clear bend.
    bent = abs(m[-1] - m[0]) >= 2.5 * unit and min(m[0], m[-1]) <= 0.75 * max(m[0], m[-1])
    if bent and all(b < a for a, b in zip(m, m[1:])):
        return base + "_slow"
    if bent and all(b > a for a, b in zip(m, m[1:])):
        return base + "_acc"
    return None


def _shape_scenario(rng):
    """A scenario with one series for the questions on the shape of a trend, valleys included."""
    turning = [s for s in SCENARIOS + SHAPE_SCENARIOS if s["shape"] in ("peak", "valley")]
    return rng.choice(turning) if rng.random() < 0.2 else _pick_scenario(rng, lambda s: s["shape"] != "peak")


def _shape_distractors(rng, texts, kind):
    """Three other shapes: the two other paces of the same direction when there are two, else one,
    and then any of the rest, a turning point among them."""
    base = kind.split("_")[0]
    same = [k for k in texts if k != kind and k.startswith(base + "_")]
    rest = [k for k in texts if k != kind and k not in same]
    rng.shuffle(same)
    rng.shuffle(rest)
    if base in ("peak", "valley"):
        return rest[:3]
    k = rng.choice([1, 2])
    return (same[:k] + rest)[:3]


def _shape_note(kind, offered, dtxt):
    base, want = kind.split("_")[0], offered.split("_")[0]
    if base in ("peak", "valley"):
        up, down = ("rise", "fall") if base == "peak" else ("fall", "rise")
        return (f"The order is reversed: the values {up} first and {down} afterward." if want in ("peak", "valley") else
                f"The values {up} and then {down}; they do not keep going one way.")
    if want in ("peak", "valley"):
        return "The values never turn around within the table."
    if want != base:
        return f"The values {'rise' if base == 'inc' else 'fall'} down the column, the opposite direction."
    pace = {"const": "about the same size", "slow": "steadily smaller", "acc": "steadily larger"}[offered.split("_")[1]]
    return f"The changes from row to row ({dtxt}) are not {pace}."


@_retry
def tr_trend_shape(rng, difficulty):
    scen = _shape_scenario(rng)
    ds = build(rng, scen, n=_n_rows(rng, difficulty) if difficulty != "easy" else 5)
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    kind = _classify(col["vals"], ds["dec"])
    if kind is None:
        return None
    x0, x1 = _vu(ds["xstrs"][0], ds["xunit"]), _vu(ds["xstrs"][-1], ds["xunit"])
    prompt = rng.choice([
        f"Which of the following best describes how {col['desc']} changed as {scen['x_desc']} "
        f"increased from {x0} to {x1}?",
        f"According to Table 1, as {scen['x_desc']} increased, {col['desc']}:",
        f"Based on Table 1, which statement best describes the trend in {col['desc']} "
        f"{_range_phrase(scen)}?",
    ])
    texts = {k: v.format(x=scen["x_short"]) for k, v in _SHAPE_TEXT.items()}
    diffs = [round(b - a, ds["dec"]) for a, b in zip(col["vals"], col["vals"][1:])]
    turning = kind in ("peak", "valley")
    dtxt = ", ".join(("+" if d > 0 else "−") * turning + _fmt(abs(d), ds["dec"]) for d in diffs)
    correct = (texts[kind], f"Correct. The changes from row to row are {dtxt}, which fits this description.")
    distractors = [(texts[k], _shape_note(kind, k, dtxt)) for k in _shape_distractors(rng, texts, kind)]
    expl = (f"Compute the change between consecutive rows ({dtxt}). "
            f"{_cap_first(col['desc'])} {texts[kind]}.")
    return _emit(rng, prompt, correct, distractors, subskill="trend_shape",
                 explanation=expl, qtype=QT_TABLE, est=60, tags=TR_TAGS + ["shape"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("shape", col=ci + 1, expect=kind))


def _zone_options(rng, ds, col, z):
    """Options for a value that was not measured: the zones "less than the least value", between
    each two neighbors, and "greater than the greatest". ``z`` is the right zone, counted from the
    least. The same four kinds of option serve questions between rows and beyond them, so that
    neither "between" nor "greater than" is right by its form.
    Returns (right text, [(wrong text, note), ...])."""
    vals, strs, xu, yu = sorted(col["vals"]), sorted(col["strs"], key=float), ds["xunit"], col["unit"]
    n = len(vals)
    if len(set(vals)) != n:
        return None
    xof = dict(zip(col["strs"], ds["xstrs"]))
    def text(k):
        if k == 0:
            return f"below {_vu(strs[0], yu)}"
        if k == n:
            return f"above {_vu(strs[-1], yu)}"
        return f"between {_vu(strs[k - 1], yu)} and {_vu(strs[k], yu)}"
    def note(k):
        if k in (0, n):
            return f"This is {'below' if k == 0 else 'above'} every value in the table; the trend does not lead there."
        x1, x2 = sorted((xof[strs[k - 1]], xof[strs[k]]), key=float)
        return f"These are the values {_at(ds, x1)} and {_at(ds, x2)}; {_pointer(ds)} is not between them."
    near = [k for k in (z - 1, z + 1) if 0 <= k <= n] + ([n - z] if z in (0, n) else [])
    far = [k for k in range(n + 1) if k != z and k not in near]
    rng.shuffle(near)
    rng.shuffle(far)
    keys = (near + far)[:3]
    return text(z), [(text(k), note(k)) for k in keys]


def _pointer(ds):
    return "the year asked about" if ds["scen"]["x_short"] == "year" else f"the {ds['scen']['x_short']} asked about"


@_retry
def tr_interpolate_range(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: s["shape"] != "peak" and s["x_short"] != "year")
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    if col["shape"] == "peak":
        return None
    n = len(ds["xs"])
    i = rng.randrange(n - 1)
    xm = round((ds["xs"][i] + ds["xs"][i + 1]) / 2, 3)
    xu, yu = ds["xunit"], col["unit"]
    lo_s, hi_s = sorted([col["strs"][i], col["strs"][i + 1]], key=float)
    prompt = rng.choice([
        f"Based on the trend in Table 1, if {scen['x_desc']} had been {_xv(ds, _xstr(xm))}, "
        f"{col['desc']} would most likely have been:",
        f"Suppose a measurement had been made {_xat(ds, _xstr(xm))}. Based on Table 1, {col['desc']} "
        f"would most likely have been:",
    ])
    zones = _zone_options(rng, ds, col, i + 1 if col["shape"] == "inc" else n - 1 - i)
    if zones is None:
        return None
    right, distractors = zones
    correct = (right,
               f"Correct. {_vu(_xstr(xm), xu)} lies between {_vu(ds['xstrs'][i], xu)} and "
               f"{_vu(ds['xstrs'][i + 1], xu)}, whose values are {col['strs'][i]} and {col['strs'][i + 1]}.")
    expl = (f"{_vu(_xstr(xm), xu)} falls between the rows for {_vu(ds['xstrs'][i], xu)} and "
            f"{_vu(ds['xstrs'][i + 1], xu)}; since the values change steadily, the result should "
            f"fall between {lo_s} and {hi_s} {yu}.".replace(" .", "."))
    return _emit(rng, prompt, correct, distractors, subskill="interpolation",
                 explanation=expl, qtype=QT_TABLE, est=60, tags=TR_TAGS + ["interpolate"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("interp_range", x=_xstr(xm), col=ci + 1))


@_retry
def tr_beyond_direction(rng, difficulty):
    if rng.random() < 0.3:                                     # so that "between" is not wrong by its form
        return tr_interpolate_range.__wrapped__(rng, difficulty)
    scen = _pick_scenario(rng, lambda s: s["shape"] != "peak" or len(s["series"]) > 1)
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    if col["shape"] == "peak":
        return None
    n = len(ds["xs"])
    # One step past either end of the table, if that is a value the experiment could have used.
    before = ds["xs"][0] - (ds["xs"][1] - ds["xs"][0])
    back = rng.random() < 0.4 and before > 0 and scen["x_short"] != "year"
    xn = round(before if back else 2 * ds["xs"][-1] - ds["xs"][-2], 4)
    if _too_far(scen, xn):
        return None
    end = 0 if back else n - 1
    xu, yu = ds["xunit"], col["unit"]
    up = (col["shape"] == "inc") != back                      # does the trend lead to larger values?
    if not up and col["vals"][end] - abs(col["vals"][end] - col["vals"][1 if back else -2]) * 0.2 <= 0:
        return None                                            # nothing below zero can be measured
    prompt = rng.choice([
        f"Assume that the trend in Table 1 holds outside the range shown. {_cap_first(col['desc'])} {_xat(ds, _xstr(xn))} "
        f"would most likely be:",
        f"Based on Table 1, if a measurement were made {_xat(ds, _xstr(xn))}, {col['desc']} would most "
        f"likely be:",
    ])
    zones = _zone_options(rng, ds, col, n if up else 0)
    if zones is None:
        return None
    right, distractors = zones
    edge = _vu(col["strs"][end], yu)
    correct = (right, f"Correct. {_vu(_xstr(xn), xu)} is past the {'first' if back else 'last'} row, and the values "
                      f"{'rise' if up else 'fall'} toward it, so the result should be {'above' if up else 'below'} {edge}.")
    expl = (f"{_vu(_xstr(xn), xu)} is {'below' if back else 'beyond'} every {scen['x_short']} in the table. Toward that end "
            f"{col['desc']} {'rises' if up else 'falls'} at every step, so the next value should be "
            f"{'above' if up else 'below'} {edge}.")
    return _emit(rng, prompt, correct, distractors, subskill="extrapolation",
                 explanation=expl, qtype=QT_TABLE, est=55, tags=TR_TAGS + ["extrapolate"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("beyond", x=_xstr(xn), col=ci + 1, expect="gt" if up else "lt"))


@_retry
def tr_figure_trend(rng, difficulty):
    scen, _ci = _pick_shape(rng)
    if len(scen["series"]) != 1:
        return None
    ds = build(rng, scen, n=max(5, _n_rows(rng, difficulty)))
    if ds is None:
        return None
    col = ds["cols"][0]
    shape = col["shape"]
    prompt = rng.choice([
        f"Which of the following best describes the relationship between {scen['x_short']} and "
        f"{col['short']} shown in Figure 1? As {scen['x_short']} increases, {col['short']}:",
        f"According to Figure 1, as {scen['x_desc']} increases, {col['desc']}:",
    ])
    texts = {
        "inc": "increases only",
        "dec": "decreases only",
        "peak": "increases, then decreases",
        "valley": "decreases, then increases",
        "flat": "stays about the same",
    }
    why = {
        "inc": "each point is higher than the one to its left",
        "dec": "each point is lower than the one to its left",
        "peak": "the points climb to a highest one and then come down",
        "valley": "the points come down to a lowest one and then climb",
        "flat": "the points stay at nearly one height, with no rise or fall that lasts",
    }
    correct = (texts[shape], f"Correct. From left to right, {why[shape]}.")
    others = [k for k in texts if k != shape]
    rng.shuffle(others)
    distractors = [(texts[k], f"This would need a graph in which {why[k]}. Here {why[shape]}.") for k in others[:3]]
    expl = (f"Follow the points from left (small {scen['x_short']}) to right (large "
            f"{scen['x_short']}): {why[shape]}.")
    return _emit(rng, prompt, correct, distractors, subskill="trend_shape",
                 explanation=expl, qtype=QT_MC, est=45, tags=TR_TAGS + ["figure"],
                 stimulus=figure_stimulus(ds, with_line=(shape in ("inc", "dec"))),
                 verify=_spec("fig_trend", expect=shape))


@_retry
def tr_interpolate_value(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: s["shape"] != "peak" and s["x_short"] != "year")
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    if col["shape"] == "peak":
        return None
    n = len(ds["xs"])
    i = rng.randrange(n - 1)
    xa, xb = ds["xs"][i], ds["xs"][i + 1]
    frac = rng.choice([0.5, 0.5, 0.25, 0.75])
    xm = xa + frac * (xb - xa)
    xm_s = _xstr(xm) if float(xm).is_integer() else f"{xm:g}"
    va, vb = col["vals"][i], col["vals"][i + 1]
    dec = ds["dec"]
    est_v = _half_up(va + frac * (vb - va), dec)
    unit = 10 ** (-dec)
    if abs(est_v - va) < 2 * unit or abs(est_v - vb) < 2 * unit:
        return None
    xu, yu = ds["xunit"], col["unit"]
    prompt = rng.choice([
        f"Based on Table 1, if {scen['x_desc']} had been {_xv(ds, xm_s)}, {col['desc']} would "
        f"have been closest to:",
        f"According to the trend in Table 1, {col['desc']} {_xat(ds, xm_s)} would most likely "
        f"have been closest to:",
    ])
    frac_word = {0.5: "halfway", 0.25: "a quarter of the way", 0.75: "three-quarters of the way"}[frac]
    correct = (_vu(_fmt(est_v, dec), yu),
               f"Correct. {_vu(xm_s, xu)} is {frac_word} from {_vu(ds['xstrs'][i], xu)} to "
               f"{_vu(ds['xstrs'][i + 1], xu)}, so the value should be about that far from "
               f"{col['strs'][i]} toward {col['strs'][i + 1]}.")
    distractors = [
        (_vu(col["strs"][i], yu), f"This is the value for {_vu(ds['xstrs'][i], xu)}; the question asks "
                                  f"about a point between that row and the next."),
        (_vu(col["strs"][i + 1], yu), f"This is the value for {_vu(ds['xstrs'][i + 1], xu)}, not the "
                                      f"intermediate {scen['x_short']} asked about."),
    ]
    outside = round(vb + (vb - va) * frac, dec)
    distractors.append((_vu(_fmt(outside, dec), yu),
                        f"This continues past {_vu(ds['xstrs'][i + 1], xu)} instead of staying between "
                        f"the two bracketing rows."))
    wrong_frac = round(va + (1 - frac) * (vb - va), dec) if frac != 0.5 else None
    if wrong_frac is not None:
        distractors.append((_vu(_fmt(wrong_frac, dec), yu),
                            "This measures the fraction from the wrong end of the interval."))
    # An estimate between two table values offered beside both of them is always
    # a middle choice. Sometimes leave one bracketing value out and offer values
    # beyond the other, so the estimate can be the largest or smallest choice.
    step = vb - va
    shape = rng.random()
    if shape < 0.25:
        far = round(vb + step, dec)
        distractors = [d for d in distractors[1:]] + [
            (_vu(_fmt(far, dec), yu), f"This continues a full step past {_vu(ds['xstrs'][i + 1], xu)}.")]
    elif shape < 0.5:
        back, far_back = round(va - step * frac, dec), round(va - step, dec)
        if min(back, far_back) > 0 or min(va, vb) <= 0:
            distractors = [distractors[0],
                           (_vu(_fmt(back, dec), yu), f"This steps back past {_vu(ds['xstrs'][i], xu)} instead of "
                                                      "staying between the two bracketing rows."),
                           (_vu(_fmt(far_back, dec), yu), f"This is a full step before {_vu(ds['xstrs'][i], xu)}.")]
    expl = (f"{_vu(xm_s, xu)} lies between {_vu(ds['xstrs'][i], xu)} ({col['strs'][i]}) and "
            f"{_vu(ds['xstrs'][i + 1], xu)} ({col['strs'][i + 1]}). Assuming a steady change, "
            f"{col['strs'][i]} + {frac:g} × ({col['strs'][i + 1]} − {col['strs'][i]}) ≈ "
            f"{_fmt(est_v, dec)}.")
    return _emit(rng, prompt, correct, distractors, subskill="interpolation",
                 explanation=expl, qtype=QT_TABLE, est=75, tags=TR_TAGS + ["interpolate"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("interp", x=xm_s, col=ci + 1))


@_retry
def tr_x_for_target(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: s["shape"] != "peak" or len(s["series"]) > 1)
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    n = len(ds["xs"])
    if col["shape"] == "peak" or n < 5:
        return None
    i = rng.randrange(n - 1)
    va, vb = col["vals"][i], col["vals"][i + 1]
    dec = ds["dec"]
    target = round((va + vb) / 2, dec)
    if target in (va, vb) or target in col["vals"]:
        return None
    xu, yu = ds["xunit"], col["unit"]
    ts = _vu(_fmt(target, dec), yu)
    prompt = rng.choice([
        f"Based on Table 1, {col['desc']} would most likely have equaled {ts} "
        f"{'in a year' if scen['x_short'] == 'year' else 'at ' + _an(scen['x_short'])} between:",
        f"According to the data in Table 1, between which of the following values of {scen['x_short']} "
        f"would {col['desc']} most likely have been {ts}?",
    ])
    def pair(j):
        return f"{_vu(ds['xstrs'][j], xu)} and {_vu(ds['xstrs'][j + 1], xu)}"
    correct = (pair(i), f"Correct. {ts} lies between {col['strs'][i]} (at {_vu(ds['xstrs'][i], xu)}) "
                        f"and {col['strs'][i + 1]} (at {_vu(ds['xstrs'][i + 1], xu)}).")
    distractors = [(pair(j), f"Over this range the values run from {col['strs'][j]} to "
                             f"{col['strs'][j + 1]}, which does not include {ts}.")
                   for j in sorted(range(n - 1), key=lambda j: (abs(j - i), j)) if j != i][:3]
    expl = (f"Find the two consecutive rows whose values bracket {ts}: {col['strs'][i]} and "
            f"{col['strs'][i + 1]}, at {pair(i)}.")
    return _emit(rng, prompt, correct, distractors, subskill="interpolation",
                 explanation=expl, qtype=QT_TABLE, est=70, tags=TR_TAGS + ["target"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("target", v=_fmt(target, dec), col=ci + 1))


_BUCKETS = {
    "double": "approximately doubled",
    "quad": "approximately quadrupled",
    "half": "decreased to approximately half its value",
    "quarter": "decreased to approximately one-fourth of its value",
    "inc_lt2": "increased, but to less than twice its value",
    "inc_gt2": "more than doubled but less than quadrupled",
    "dec_lt_half": "decreased, but to more than half its value",
}


def _bucket(r):
    if 1.9 <= r <= 2.1:
        return "double"
    if 3.8 <= r <= 4.2:
        return "quad"
    if 0.48 <= r <= 0.52:
        return "half"
    if 0.23 <= r <= 0.27:
        return "quarter"
    if 1.05 <= r <= 1.65:
        return "inc_lt2"
    if 2.5 <= r <= 3.4:
        return "inc_gt2"
    if 0.65 <= r <= 0.95:
        return "dec_lt_half"
    return None


@_retry
def tr_doubling(rng, difficulty):
    # The result is drawn first: left to the scenarios, "quadrupled" and "half" were offered and never right.
    want = rng.choice(list(_BUCKETS))
    for _ in range(120):
        scen = _pick_scenario(rng, lambda s: len(s["series"]) == 1 and s["shape"] != "peak" and _doubling_ok(s))
        ds = build(rng, scen, n=_n_rows(rng, difficulty))
        if ds is None:
            continue
        col = ds["cols"][0]
        xs = ds["xs"]
        pairs = [(i, k) for i, x in enumerate(xs) for k, y in enumerate(xs) if abs(y - 2 * x) < 1e-9 and col["vals"][i] > 0]
        pairs = [p for p in pairs if _bucket(col["vals"][p[1]] / col["vals"][p[0]]) == want]
        if pairs:
            break
    else:
        return None
    i, j = rng.choice(pairs)
    r = col["vals"][j] / col["vals"][i]
    b = want
    xu = ds["xunit"]
    prompt = rng.choice([
        f"According to Table 1, when {scen['x_desc']} doubled from {_vu(ds['xstrs'][i], xu)} to "
        f"{_vu(ds['xstrs'][j], xu)}, {col['desc']}:",
        f"Based on Table 1, when {scen['x_desc']} went from {_vu(ds['xstrs'][i], xu)} to twice that, "
        f"{_vu(ds['xstrs'][j], xu)}, {col['desc']}:",
    ])
    correct = (_BUCKETS[b], f"Correct. {col['strs'][j]} ÷ {col['strs'][i]} ≈ {r:.2f}.")
    # 0.503 is "approximately half" and also, to the letter, "more than half": the two are never offered together.
    also = "inc_lt2" if 1 < r < 2 else "inc_gt2" if 2 < r < 4 else "dec_lt_half" if 0.5 < r < 1 else None
    others = [k for k in _BUCKETS if k not in (b, also)]
    rng.shuffle(others)
    meaning = {"double": "2", "quad": "4", "half": "0.5", "quarter": "0.25", "inc_lt2": "between 1 and 2",
               "inc_gt2": "between 2 and 4", "dec_lt_half": "between 0.5 and 1"}
    distractors = [(_BUCKETS[k], f"That would be a ratio {'' if 'between' in meaning[k] else 'of about '}{meaning[k]}; "
                                 f"here {col['strs'][j]} ÷ {col['strs'][i]} ≈ {r:.2f}.") for k in others[:3]]
    expl = (f"Divide the value at {_vu(ds['xstrs'][j], xu)} by the value at {_vu(ds['xstrs'][i], xu)}: "
            f"{col['strs'][j]} ÷ {col['strs'][i]} ≈ {r:.2f}, so {col['desc']} {_BUCKETS[b]}.")
    return _emit(rng, prompt, correct, distractors, subskill="proportional_reasoning",
                 explanation=expl, qtype=QT_TABLE, est=70, tags=TR_TAGS + ["doubling"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("double", x1=ds["xstrs"][i], x2=ds["xstrs"][j], bucket=b))


@_retry
def tr_biggest_step(rng, difficulty):
    scen = _step_scenario(rng) if rng.random() < 0.7 else _pick_scenario(rng, lambda s: s["shape"] == "peak")
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    vals = col["vals"]
    steps = [abs(b - a) for a, b in zip(vals, vals[1:])]
    m = max(steps)
    if len(steps) < 4 or steps.count(m) != 1 or sorted(steps)[-1] - sorted(steps)[-2] < 1.5 * 10 ** (-ds["dec"]):
        return None
    k = steps.index(m)
    xu, yu = ds["xunit"], col["unit"]
    prompt = rng.choice([
        f"According to Table 1, between which two consecutive values of {scen['x_short']} did "
        f"{col['desc']} change by the greatest amount?",
        f"Based on Table 1, the largest change in {col['desc']} between neighboring rows occurred "
        f"between:",
    ])
    def pair(j):
        return f"{_vu(ds['xstrs'][j], xu)} and {_vu(ds['xstrs'][j + 1], xu)}"
    correct = (pair(k), f"Correct. The change here is {_vu(_fmt(m, ds['dec']), yu)}, larger than any "
                        f"other consecutive change.")
    distractors = [(pair(j), f"The change here is only {_vu(_fmt(steps[j], ds['dec']), yu)}.")
                   for j in sorted(range(len(steps)), key=lambda j: -steps[j]) if j != k][:3]
    expl = (f"Subtract each value from the next: the changes are "
            f"{', '.join(_fmt(s, ds['dec']) for s in steps)}. The largest, {_fmt(m, ds['dec'])}, "
            f"is between {pair(k)}.")
    return _emit(rng, prompt, correct, distractors, subskill="trend_shape",
                 explanation=expl, qtype=QT_TABLE, est=65, tags=TR_TAGS + ["step"],
                 stimulus=table_stimulus(ds), verify=_spec("maxstep", col=ci + 1))


@_retry
def tr_extrapolate_value(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: s["shape"] != "peak" or len(s["series"]) > 1)
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    if col["shape"] == "peak":
        return None
    xs, vals, dec = ds["xs"], col["vals"], ds["dec"]
    step = round(xs[-1] - xs[-2], 4)
    d = round(vals[-1] - vals[-2], dec)
    if abs(d) < 3 * 10 ** (-dec):
        return None
    xn = round(xs[-1] + step, 4)
    pred = round(vals[-1] + d, dec)
    if pred < 0 or _too_far(scen, xn):
        return None
    xu, yu = ds["xunit"], col["unit"]
    last2 = f"{_vu(ds['xstrs'][-2], xu)} and {_vu(ds['xstrs'][-1], xu)}"
    prompt = rng.choice([
        f"Suppose the trend between {last2} continued at the same rate. {_cap_first(col['desc'])} "
        f"{_xat(ds, _xstr(xn))} would be closest to:",
        f"If {col['desc']} kept changing at the same rate as it did between {last2}, its value "
        f"{_xat(ds, _xstr(xn))} would be closest to:",
    ])
    ds_ = _neg(_fmt(d, dec))
    right = _vu(_fmt(pred, dec), yu)
    correct = (right,
               f"Correct. The last change was {ds_}; adding it again to {col['strs'][-1]} "
               f"gives {_fmt(pred, dec)}.")
    first, mean = vals[1] - vals[0], (vals[-1] - vals[0]) / (len(vals) - 1)
    more, less = (2, 0) if d > 0 else (0, 2)
    cands = [(vals[-1] + first, f"This adds the first change in the table ({_neg(_fmt(first, dec))}), not the last one."),
             (vals[-1] + d / 2, "This adds only half of the last change; one whole step remains to be taken."),
             (vals[-1] + 2 * d, "This adds the last change twice; one more step adds it once."),
             (vals[-1] + mean, f"This adds the average change over the whole table, not the change between {last2}."),
             (vals[-1], "This assumes no further change, but the trend continues."),
             (vals[-1] + 1.5 * d, "This adds one and a half times the last change; one more step adds it once."),
             (vals[-1] - d, f"This goes back a step, to the value at {_vu(ds['xstrs'][-2], xu)}.")]
    # "closest to": nothing within a third of a step of the right answer
    wrong = [(_vu(_fmt(round(v, dec), dec), yu), why) for v, why in cands
             if v >= 0 and abs(v - pred) >= 0.3 * abs(d) and len(xs) > 0]
    distractors = _spread(rng, right, wrong)
    if distractors is None:
        return None
    expl = (f"The change between {last2} is {col['strs'][-1]} − {col['strs'][-2]} = {ds_}. "
            f"One more step of {_xstep(ds, step)} adds the same change: {col['strs'][-1]} "
            f"{'+' if d > 0 else '−'} {_fmt(abs(d), dec)} = {right}.")
    return _emit(rng, prompt, correct, distractors, subskill="extrapolation",
                 explanation=expl, qtype=QT_TABLE, est=80, tags=TR_TAGS + ["extrapolate"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("extrap", x=_xstr(xn), col=ci + 1))


@_retry
def tr_crossing(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: len(s["series"]) == 2)
    ds = build(rng, scen, n=rng.randint(5, 7))
    if ds is None:
        return None
    a, b = ds["cols"]
    n = len(ds["xs"])
    # b rises, a falls; find first year b > a
    firsts = [i for i in range(n) if b["vals"][i] > a["vals"][i]]
    if not firsts or firsts[0] == 0 or any(a["vals"][i] == b["vals"][i] for i in range(n)):
        return None
    k = firsts[0]
    xu = ds["xunit"]
    mode = rng.choice(["first_exceed", "closest"])
    if mode == "first_exceed":
        prompt = rng.choice([
            f"According to Table 1, {a['desc'].replace('the number of ', '')} were first outnumbered by "
            f"{b['desc'].replace('the number of ', '')} in which {scen['x_short']}?"
            if scen["id"] == "frogs" else
            f"According to Table 1, {b['desc']} first exceeded {a['desc']} in which {scen['x_short']}?",
            f"Based on Table 1, in which {scen['x_short']} was the {b['short']} first greater than "
            f"the {a['short']}?",
        ])
        correct = (_vu(ds["xstrs"][k], xu),
                   f"Correct. In {ds['xstrs'][k]} the {b['short']} ({b['strs'][k]}) exceeds the {a['short']} "
                   f"({a['strs'][k]}) for the first time; the row before has {b['strs'][k - 1]} and "
                   f"{a['strs'][k - 1]}.")
        distractors = []
        for j in sorted(range(n), key=lambda j: abs(j - k)):
            if j != k:
                if j < k:
                    why = (f"In {ds['xstrs'][j]} the {b['short']} ({b['strs'][j]}) was still below "
                           f"the {a['short']} ({a['strs'][j]}).")
                else:
                    why = (f"The {b['short']} had already passed the {a['short']} in {ds['xstrs'][k]}.")
                distractors.append((_vu(ds["xstrs"][j], xu), why))
        expl = (f"Compare the two columns row by row; {ds['xstrs'][k]} is the first row where the "
                f"{b['short']} is larger than the {a['short']}.")
        verify = _spec("first_exceed")
    else:
        gaps = [abs(a["vals"][i] - b["vals"][i]) for i in range(n)]
        m = min(gaps)
        if gaps.count(m) != 1:
            return None
        c = gaps.index(m)
        prompt = rng.choice([
            f"According to Table 1, in which {scen['x_short']} were the {a['short']} and the {b['short']} "
            f"most nearly equal?",
            f"Based on Table 1, the two values in the table were closest to each other in which "
            f"{scen['x_short']}?",
        ])
        correct = (_vu(ds["xstrs"][c], xu),
                   f"Correct. In {ds['xstrs'][c]} the values are {a['strs'][c]} and {b['strs'][c]}, "
                   f"a gap of only {_fmt(m, ds['dec'])}.")
        distractors = []
        for j in sorted(range(n), key=lambda j: gaps[j]):
            if j != c:
                distractors.append((_vu(ds["xstrs"][j], xu),
                                    f"In {ds['xstrs'][j]} the gap is {_fmt(gaps[j], ds['dec'])}, "
                                    f"larger than in {ds['xstrs'][c]}."))
        expl = (f"Find the difference between the two columns in each row; the smallest difference, "
                f"{_fmt(m, ds['dec'])}, is in {ds['xstrs'][c]}.")
        verify = _spec("closest_pair")
    distractors = _spread(rng, correct[0], distractors)
    if distractors is None:
        return None
    return _emit(rng, prompt, correct, distractors, subskill="series_crossing",
                 explanation=expl, qtype=QT_TABLE, est=75, tags=TR_TAGS + ["crossing"],
                 stimulus=table_stimulus(ds), verify=verify)


@_retry
def tr_reach_threshold(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: s["shape"] != "peak" or len(s["series"]) > 1)
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    if col["shape"] == "peak":
        return None
    xs, vals, dec = ds["xs"], col["vals"], ds["dec"]
    step = round(xs[-1] - xs[-2], 4)
    d = round(vals[-1] - vals[-2], dec)
    if abs(d) < 3 * 10 ** (-dec):
        return None
    k = rng.choice([2, 3, 4])
    target = round(vals[-1] + k * d, dec)
    if target < 0 or _too_far(scen, xs[-1] + k * step):
        return None
    def x_after(steps):
        return _vu(_xstr(round(xs[-1] + steps * step, 4)), ds["xunit"])
    xu, yu = ds["xunit"], col["unit"]
    ts = _vu(_fmt(target, dec), yu)
    word = "reach" if d > 0 else "fall to"
    at_which = "in approximately which year" if scen["x_short"] == "year" else \
        f"at approximately what {scen['x_short']}"
    prompt = rng.choice([
        f"Assume {col['desc']} continues to change at the same rate as between "
        f"{_vu(ds['xstrs'][-2], xu)} and {_vu(ds['xstrs'][-1], xu)}. It would first {word} {ts} "
        f"{at_which}?",
        f"If the rate of change shown in the last two rows of Table 1 continued, {at_which} would "
        f"{col['desc']} {word} {ts}?",
    ])
    ds_ = _neg(_fmt(d, dec))
    right = x_after(k)
    correct = (right,
               f"Correct. Each step of {_xstep(ds, step)} changes the value by {ds_}; "
               f"{k} more steps are needed to go from {col['strs'][-1]} to {_fmt(target, dec)}.")
    wrong = []
    for kk in sorted((kk for kk in range(0, 2 * k + 1) if kk != k), key=lambda kk: abs(kk - k)):
        vk = round(vals[-1] + kk * d, dec)
        wrong.append((x_after(kk), f"This is the last row of the table, where the value is still {col['strs'][-1]}." if kk == 0 else
                      f"After {kk} step{'s' if kk != 1 else ''} the value would be {_fmt(vk, dec)}, not {_fmt(target, dec)}." if vk >= 0 else
                      f"After {kk} steps the trend would already have passed {_fmt(target, dec)}."))
    distractors = _spread(rng, right, wrong)
    if distractors is None:
        return None
    expl = (f"The last change is {ds_} per {_xstep(ds, step)}. From {col['strs'][-1]} to {_fmt(target, dec)} is a change of "
            f"{_neg(_fmt(target - vals[-1], dec))}, which takes {k} steps: {scen['x_short']} ≈ {right}.")
    return _emit(rng, prompt, correct, distractors, subskill="extrapolation",
                 explanation=expl, qtype=QT_TABLE, est=90, tags=TR_TAGS + ["threshold"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("reach", v=_fmt(target, dec), col=ci + 1))


@_retry
def tr_condition_trend_compare(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: s.get("cond") and s["shape"] != "peak")
    ds = build(rng, scen, cond="cond", n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    a, b = ds["cols"]
    dec, xu, yu = ds["dec"], ds["xunit"], a["unit"]
    da = round(abs(a["vals"][-1] - a["vals"][0]), dec)
    db = round(abs(b["vals"][-1] - b["vals"][0]), dec)
    if da == db:
        return None
    big, small = (a, b) if da > db else (b, a)
    dbig, dsmall = max(da, db), min(da, db)
    gap = round(dbig - dsmall, dec)
    # two conditions by two amounts, like dr_condition_compare
    end = round(abs(a["vals"][-1] - b["vals"][-1]), dec)
    other = rng.choice([(dbig, f"{_fmt(dbig, dec)} is the total change for {big['label']}, not how much more it changed"),
                        (dsmall, f"{_fmt(dsmall, dec)} is the total change for {small['label']}, not the difference between the two changes"),
                        (end, f"{_fmt(end, dec)} is the gap between the two last values, not between the two changes")])
    if other[0] in (gap, 0):
        return None
    word = "increase" if a["shape"] == "inc" else "decrease"
    x0, x1 = _vu(ds["xstrs"][0], xu), _vu(ds["xstrs"][-1], xu)
    prompt = rng.choice([
        # "by how much" must point at the gap between conditions, not at the
        # larger condition's own total change (both readings were offered).
        f"According to Table 1, the total {word} in {a['desc']} from {x0} to {x1} was larger under "
        f"which condition, and how much larger was it than under the other condition?",
        f"Compare the overall change in {a['desc']} between {x0} and {x1} under the two conditions "
        f"in Table 1. Which condition showed the larger {word}, and by how much did its {word} "
        f"exceed the other condition's?",
    ])
    def option(col, v):
        return f"{_cap_first(col['label'])}, by {_vu(_fmt(v, dec), yu)}"
    correct = (option(big, gap),
               f"Correct. {_cap_first(big['label'])}: {_fmt(dbig, dec)}; {small['label']}: {_fmt(dsmall, dec)}; "
               f"the difference is {_fmt(gap, dec)}.")
    distractors = [
        (option(small, gap), f"The amount is right, but the larger overall change was for {big['label']}."),
        (option(big, other[0]), f"The condition is right, but {other[1]}."),
        (option(small, other[0]), f"{_cap_first(big['label'])} showed the larger change, and {other[1]}."),
    ]
    expl = (f"Total change for {a['label']}: {_minus(a, 0, -1)} = {_fmt(da, dec)}; "
            f"for {b['label']}: {_minus(b, 0, -1)} = {_fmt(db, dec)}. "
            f"{_cap_first(big['label'])} is larger by {_fmt(gap, dec)} {yu}.".replace(" .", "."))
    return _emit(rng, prompt, correct, distractors, subskill="trend_shape",
                 explanation=expl, qtype=QT_TABLE, est=85, tags=TR_TAGS + ["conditions"],
                 stimulus=table_stimulus(ds), verify=_spec("condtrend"))


# --------------------------------------------------------------------------- #
# Experimental design (research summaries)
# --------------------------------------------------------------------------- #
ED_TAGS = ["science", "experimental-design"]


def _ed_dataset(rng, difficulty, *, need_cond=False, pred=None, cond="cond"):
    def ok(s):
        if len(s["series"]) != 1 or s["x_short"] == "year":
            return False
        if need_cond and not s.get("cond" if cond == "cond" else "null_cond"):
            return False
        return pred is None or pred(s)
    scen = _pick_scenario(rng, ok)
    return build(rng, scen, cond=cond if need_cond else None, n=_n_rows(rng, difficulty))


def _var_options(rng, scen, right):
    """The variable asked for beside the other one and two that were kept the same. The old
    fourth option ("the color of the wires") was never right and could be struck out unread."""
    x, y = scen["x_desc"], scen["series"][0]["desc"]
    held = rng.sample(scen["controlled"], 2)
    notes = {
        x: (f"{_cap_first(x)} is what differs from one row of the results to the next (the independent variable)."
            if scen["seen"] else
            f"{_cap_first(x)} was the variable the experimenters deliberately changed (the independent variable)."),
        y: f"{_cap_first(y)} was measured as the outcome (the dependent variable).",
        **{c: f"{_cap_first(c)} {_v(c, 'was')} not one of the variables in the results; it had to be kept the same "
              "(a controlled variable)." for c in held},
    }
    key = {"x": x, "y": y}[right]
    return ((_cap_first(key), "Correct. " + notes[key]),
            [(_cap_first(k), why) for k, why in notes.items() if k != key])


@_retry
def ed_independent_variable(rng, difficulty):
    ds = _ed_dataset(rng, difficulty)
    if ds is None:
        return None
    scen = ds["scen"]
    prompt = rng.choice([
        "In Experiment 1, which of the following was the independent variable?",
        "Which of the following was the independent variable, the one that the results of Experiment 1 "
        "are arranged by?",
    ] if scen["seen"] else [
        "In Experiment 1, which of the following was the independent variable (the variable the "
        "experimenters deliberately changed)?",
        "Which variable did the experimenters intentionally vary from trial to trial in Experiment 1?",
        "In Experiment 1, which factor was deliberately set to different values by the experimenters?",
    ])
    correct, distractors = _var_options(rng, scen, "x")
    expl = (f"{_cap_first(scen['x_desc'])} differs from one row of results to the next, and "
            f"{scen['series'][0]['desc']} was measured each time, so {scen['x_desc']} is the independent variable."
            if scen["seen"] else
            f"The procedure changes {scen['x_desc']} from trial to trial and records "
            f"{scen['series'][0]['desc']} in response, so {scen['x_desc']} is the independent variable.")
    return _emit(rng, prompt, correct, distractors, subskill="identify_variables",
                 explanation=expl, qtype=QT_TABLE, est=50, tags=ED_TAGS + ["variables"],
                 stimulus=experiment_table(ds))


@_retry
def ed_dependent_variable(rng, difficulty):
    ds = _ed_dataset(rng, difficulty)
    if ds is None:
        return None
    scen = ds["scen"]
    prompt = rng.choice([
        "In Experiment 1, which of the following was the dependent variable (the variable measured "
        "as the outcome)?",
        "Which quantity was measured as the result of each trial in Experiment 1?",
        "In Experiment 1, the experimenters recorded which of the following as the outcome of each trial?",
    ])
    correct, distractors = _var_options(rng, scen, "y")
    expl = (f"{_cap_first(scen['series'][0]['desc'])} is what the experimenters measured at each value of "
            f"{scen['x_desc']}, so it is the dependent variable.")
    return _emit(rng, prompt, correct, distractors, subskill="identify_variables",
                 explanation=expl, qtype=QT_PASSAGE, est=50, tags=ED_TAGS + ["variables"],
                 stimulus=experiment_passage(ds))


@_retry
def ed_controlled_variable(rng, difficulty):
    ds = _ed_dataset(rng, difficulty)
    if ds is None:
        return None
    scen = ds["scen"]
    x, y = scen["x_desc"], scen["series"][0]["desc"]
    prompt = rng.choice([
        "Which of the following lists only variables that were kept the same in every trial of Experiment 1?",
        "Which two variables did the experimenters need to keep the same in every trial of Experiment 1?",
        "To make the trials of Experiment 1 comparable, the experimenters most likely held which two "
        "variables constant?",
    ])
    c1, c2, c3 = rng.sample(scen["controlled"], 3)
    def pair(p, q):
        return _cap_first(f"{p} and {q}") if rng.random() < 0.5 else _cap_first(f"{q} and {p}")
    moved = ("differs from row to row in the results" if scen["seen"] else "was changed on purpose from trial to trial")
    correct = (pair(c1, c2), f"Correct. Neither is in the table of results. If {c1} or {c2} had changed, it could have "
                             f"affected {y}.")
    distractors = [
        (pair(c3, x), f"{_cap_first(x)} {moved}; it is the independent variable."),
        (pair(rng.choice([c1, c2]), y), f"{_cap_first(y)} is what was measured, and it changed from row to row."),
        (pair(x, y), f"These are the two variables in the results: {x} {moved}, and {y} was measured."),
    ]
    expl = (f"{_cap_first(x)} and {y} are the two variables in the results. Everything else that could affect {y}, "
            f"such as {c1} and {c2}, has to stay the same.")
    return _emit(rng, prompt, correct, distractors, subskill="identify_variables",
                 explanation=expl, qtype=QT_TABLE, est=55, tags=ED_TAGS + ["variables"],
                 stimulus=experiment_table(ds))


@_retry
def ed_control_purpose(rng, difficulty):
    ds = _ed_dataset(rng, difficulty, pred=lambda s: s["zero_ok"])
    if ds is None or ds["xs"][0] != 0:
        return None
    scen = ds["scen"]
    y = scen["series"][0]["desc"]
    xs = scen["x_short"]
    zero = _vu("0", ds["xunit"])
    prompt = rng.choice([
        f"Why did the experimenters most likely include a trial {_xat(ds, '0')}?",
        f"The trial {_xat(ds, '0')} was most likely included in Experiment 1 in order to:",
    ])
    correct = (rng.choice([
        f"Measure {y} without the treatment, as a baseline for the other trials",
        f"Learn what {y} is when no treatment is given",
        f"Give the other trials something to be compared with"]),
        "Correct. The trial at zero shows what happens with none of the treatment, so the effect "
        "of each larger amount can be judged against it.")
    held = scen["controlled"][0]
    pool = [
        (f"Find the {xs} at which {y} would be the greatest that is possible",
         f"One trial at {zero} cannot find a greatest value; that takes trials over the whole range."),
        (f"Learn whether {held} {_v(held, 'has')} an effect on {y}",
         f"{_cap_first(held)} {_v(held, 'was')} the same in every trial, so no trial shows its effect."),
        (f"Check that {y} was measured correctly",
         "A measurement is checked by repeating it, not by leaving out the treatment."),
        (f"Reduce the random error in the other trials",
         "Random error is reduced by repeating a trial and averaging, not by adding a different one."),
        (f"Show that {held} {_v(held, 'was')} kept the same in every trial",
         "One more trial cannot show that; it depends on how the experiment was carried out."),
    ]
    wrong = _by_length(rng, correct[0], pool)
    if wrong is None:
        return None
    expl = (f"A trial with {'a' if xs[0] not in 'aeiou' else 'an'} {xs} of zero serves as the control: it gives "
            f"the baseline value of {y} against which the other trials are compared.")
    return _emit(rng, prompt, correct, wrong, subskill="control_purpose",
                 explanation=expl, qtype=QT_TABLE, est=55, tags=ED_TAGS + ["control"],
                 stimulus=experiment_table(ds))


@_retry
def ed_experiment_difference(rng, difficulty):
    ds = _ed_dataset(rng, difficulty, need_cond=True)
    if ds is None:
        return None
    scen, c = ds["scen"], ds["cond"]
    x, y = scen["x_desc"], scen["series"][0]["desc"]
    prompt = rng.choice([
        "Experiment 2 differed from Experiment 1 in which of the following ways?",
        "Which of the following best describes how the procedure of Experiment 2 differed from that "
        "of Experiment 1?",
        "The only intentional difference between Experiments 1 and 2 was that:",
    ])
    held = rng.choice([v for v in scen["controlled"] if v != c["var"]])
    first, second = c["labels"]
    correct = (f"{_cap_first(c['var'])}: {first} in Experiment 1, {second} in Experiment 2",
               "Correct. The description of Experiment 2 says the procedure was repeated with only "
               "this condition changed.")
    distractors = [
        (f"{_cap_first(c['var'])}: {second} in Experiment 1, {first} in Experiment 2",
         "These are the right conditions, but the two experiments are the wrong way around."),
        (f"{_cap_first(x)}: varied in Experiment 1, held constant in Experiment 2",
         f"Both experiments used the same {len(ds['xs'])} values of {scen['x_short']}."),
        rng.choice([
            (f"{_cap_first(held)}: held constant in Experiment 1, varied in Experiment 2",
             f"Everything but {c['var']} was unchanged, {held} included."),
            (f"{_cap_first(y)}: recorded in Experiment 1, ignored in Experiment 2",
             f"Both experiments measured {y}."),
        ]),
    ]
    prompt = prompt.replace("was that:", "was in:")
    expl = (f"Experiment 2 repeated Experiment 1 {c['phrases'][1]}; everything else, including the "
            f"values of {scen['x_short']} and the quantity measured, stayed the same.")
    return _emit(rng, prompt, correct, distractors, subskill="experiment_comparison",
                 explanation=expl, qtype=QT_TABLE, est=60, tags=ED_TAGS + ["comparison"],
                 stimulus=experiment_table(ds, two=True))


def _hypothesis_texts(scen):
    x, y = scen["x_short"], scen["series"][0]["short"]
    return {
        "inc": f"As {x} increases, {y} increases.",
        "dec": f"As {x} increases, {y} decreases.",
        "peak": f"{_cap_first(y)} is greatest at an intermediate {x}.",
        "valley": f"{_cap_first(y)} is least at an intermediate {x}.",
        "flat": f"Changing {x} has little or no effect on {y}.",
    }


@_retry
def ed_hypothesis_support(rng, difficulty):
    shape = rng.choice(["inc", "inc", "dec", "dec", "peak", "valley", "flat"])
    pool = [s for s in SCENARIOS + SHAPE_SCENARIOS
            if len(s["series"]) == 1 and s["x_short"] != "year" and s["shape"] == shape]
    scen = rng.choice(pool)
    ds = build(rng, scen, n=max(5, _n_rows(rng, difficulty)))
    if ds is None:
        return None
    col = ds["cols"][0]
    texts = _hypothesis_texts(scen)
    prompt = rng.choice([
        "Which of the following hypotheses is best supported by the results of Experiment 1?",
        "The results of Experiment 1 are most consistent with which hypothesis?",
        "Based on Experiment 1, which conclusion is best supported?",
    ])
    correct = (texts[shape], f"Correct. In order of {scen['x_short']}, {_lower_first(_DIRECTION_WHY[shape])}")
    distractors = [(texts[k], _direction_note(shape, k, ds, col)) for k in texts if k != shape]
    ctrl = rng.choice(scen["controlled"])
    distractors.append((f"{_cap_first(ctrl)} {_v(ctrl, 'has')} more effect on {col['short']} than {scen['x_short']} does.",
                        f"{_cap_first(ctrl)} {_v(ctrl, 'was')} not varied, so the experiment gives no evidence about that."))
    distractors = _by_length(rng, texts[shape], distractors)
    if distractors is None:
        return None
    expl = (f"Read the results in order of {scen['x_short']}: {', '.join(col['strs'])}. {_DIRECTION_WHY[shape]} "
            f"That supports: \"{texts[shape]}\"")
    return _emit(rng, prompt, correct, distractors, subskill="hypothesis_support",
                 explanation=expl, qtype=QT_PASSAGE, est=70, tags=ED_TAGS + ["hypothesis"],
                 stimulus=experiment_passage(ds), verify=_spec("trend", col=1, expect=shape))


@_retry
def ed_replication_purpose(rng, difficulty):
    ds = _ed_dataset(rng, difficulty, pred=lambda s: s.get("rep"))
    if ds is None:
        return None
    scen = ds["scen"]
    x, y = scen["x_short"], scen["series"][0]["desc"]
    act, base = scen["rep"]
    prompt = rng.choice([
        f"In Experiment 1, the experimenters {act}. The most likely reason was to:",
        f"Why did the experimenters most likely {base} in Experiment 1?",
    ])
    correct = (rng.choice([
        "Reduce the effect of random error in single measurements",
        "Keep one unusual measurement from having a large effect on the recorded value",
        f"Record a value for {y} that is more reliable than a single measurement"]),
        "Correct. Random errors fall on both sides of the true value, so combining several "
        "measurements cancels much of the error.")
    held = rng.choice(scen["controlled"])
    pool = [
        (f"Test a wider range of values of {x}",
         f"Repeating a measurement does not change which values of {x} are tested."),
        (f"Make it unnecessary to keep {held} the same in every trial",
         "Repeating does not replace controlling the other variables."),
        (f"Make {y} change by a larger amount from one {x} to the next",
         "Repeating a measurement cannot change the size of the real effect."),
        (f"Show whether {held} {_v(held, 'has')} an effect on {y}",
         f"That would need trials in which {held} differed; the repeats were all alike."),
        ("Correct an instrument that always reads too high",
         "An error that is the same every time stays in the average; repeating does not remove it."),
    ]
    wrong = _by_length(rng, correct[0], pool)
    if wrong is None:
        return None
    expl = ("Any single measurement contains random error; repeating it and averaging makes the "
            "recorded value more reliable.")
    return _emit(rng, prompt, correct, wrong, subskill="control_purpose",
                 explanation=expl, qtype=QT_PASSAGE, est=55, tags=ED_TAGS + ["method"],
                 stimulus=experiment_passage(ds))


@_retry
def ed_predict_trial(rng, difficulty):
    ds = _ed_dataset(rng, difficulty, pred=lambda s: s["shape"] != "peak" and s["x_short"] != "year")
    if ds is None:
        return None
    scen = ds["scen"]
    col = ds["cols"][0]
    n = len(ds["xs"])
    xs = ds["xs"]
    xu, yu = ds["xunit"], col["unit"]
    up = col["shape"] == "inc"
    beyond = rng.random() < 0.35                       # a trial past the last one, or between two
    if beyond:
        i = n - 1
        xm = round(2 * xs[-1] - xs[-2], 4)
        if _too_far(scen, xm):
            return None
        if not up and col["vals"][-1] - 0.2 * (col["vals"][-2] - col["vals"][-1]) <= 0:
            return None
        zone = n if up else 0
    else:
        i = rng.randrange(n - 1)
        xm = round((xs[i] + xs[i + 1]) / 2, 4)
        zone = i + 1 if up else n - 1 - i
    xm_s = _xstr(xm)
    prompt = rng.choice([
        f"Suppose the experimenters had made one more measurement in Experiment 1 {_xat(ds, xm_s)}. "
        f"Based on the results, {col['desc']} would most likely have been:",
        f"If Experiment 1 were extended with a measurement at {_vu(xm_s, xu)}, {col['desc']} would most "
        f"likely be:",
    ])
    zones = _zone_options(rng, ds, col, zone)
    if zones is None:
        return None
    right, distractors = zones
    if beyond:
        why = (f"{_vu(xm_s, xu)} is beyond the last trial, {_vu(ds['xstrs'][-1], xu)}. The results "
               f"{'rise' if up else 'fall'} at every step, so the next should be {right}.")
    else:
        why = (f"{_vu(xm_s, xu)} is between the tested values {_vu(ds['xstrs'][i], xu)} and "
               f"{_vu(ds['xstrs'][i + 1], xu)}, whose results were {col['strs'][i]} and {col['strs'][i + 1]}.")
    correct = (right, "Correct. " + why)
    expl = (why if beyond else why + " The results change steadily, so the new one should fall between them.")
    return _emit(rng, prompt, correct, distractors, subskill="predict_result",
                 explanation=expl, qtype=QT_PASSAGE, est=65, tags=ED_TAGS + ["predict"],
                 stimulus=experiment_passage(ds),
                 verify=_spec("beyond", x=xm_s, col=1, expect="gt" if up else "lt") if beyond else
                 _spec("interp_range", x=xm_s, col=1))


_INSTRUMENT = re.compile(r"ruler|voltmeter|gauge|thermometer|meters? used|probe|sensor|camera|detector used|seismograph|"
                         r"equipment|method of|surveying method|was measured|marker|units used|reporting method|type of net")


@_retry
def ed_design_change(rng, difficulty):
    ds = _ed_dataset(rng, difficulty)
    if ds is None:
        return None
    scen = ds["scen"]
    x, y = scen["x_desc"], scen["series"][0]["desc"]
    # The new factor belongs to the setting; "the effect of the ruler on the stretch" is no one's question.
    ctrl = rng.choice([c for c in scen["controlled"] if not _INSTRUMENT.search(c)])
    other = rng.choice([c for c in scen["controlled"] if c != ctrl])
    prompt = rng.choice([
        f"Suppose the experimenters wanted to test whether {ctrl} {_v(ctrl, 'affects')} {y}. Which "
        f"change to the procedure of Experiment 1 would best test this?",
        f"To determine whether {ctrl} {_v(ctrl, 'influences')} {y}, the experimenters should most "
        f"likely:",
        f"Which modification of Experiment 1 would allow the experimenters to test the effect of "
        f"{ctrl} on {y}?",
    ])
    correct = (rng.choice([f"Vary {ctrl} while holding {x} and all other conditions constant",
                           f"Vary {ctrl} and hold {x} and the rest constant"]),
               "Correct. To test a new factor, change only that factor and hold everything else, "
               "including the original independent variable, constant.")
    distractors = [
        (rng.choice([f"Vary {x} while holding {ctrl} and all other conditions constant",
                     f"Vary {x} and hold {ctrl} and the rest constant"]),
         f"This is Experiment 1 as it was done; {ctrl} never changes, so its effect cannot show."),
        (f"Vary {ctrl} and {x} together and hold the rest constant",
         "With two factors changing at once, no one could tell which of them caused a change."),
        rng.choice([
            (f"Vary {other} while holding {ctrl}, {x} and all other conditions constant",
             f"This tests the effect of {other}, not of {ctrl}."),
            (f"Hold {ctrl} and {x} constant and repeat the same trial",
             f"Repeating one trial shows how reliable it is; {ctrl} never changes."),
        ]),
    ]
    expl = (f"A fair test of {ctrl} changes it alone. {_cap_first(x)}, which was the "
            f"variable in Experiment 1, must now be held fixed.")
    return _emit(rng, prompt, correct, distractors, subskill="design_change",
                 explanation=expl, qtype=QT_TABLE, est=75, tags=ED_TAGS + ["design"],
                 stimulus=experiment_table(ds))


@_retry
def ed_results_support_claim(rng, difficulty):
    level_run = rng.random() < 0.25
    use_null = not level_run and rng.random() < 0.45
    ds = (build(rng, rng.choice([s for s in SHAPE_SCENARIOS if s["shape"] == "flat"]), cond="cond", n=5) if level_run else
          _ed_dataset(rng, difficulty, need_cond=True, cond="null" if use_null else "cond"))
    if ds is None:
        return None
    scen, c = ds["scen"], ds["cond"]
    a, b = ds["cols"]
    dirw = _direction_word(a["shape"])
    y, xs = a["desc"], scen["x_short"]
    hi, lo = (b, a) if use_null or b["vals"][0] > a["vals"][0] else (a, b)
    if not use_null and not all(p > q for p, q in zip(hi["vals"], lo["vals"])):
        return None
    about_x = rng.random() < (0.7 if level_run else 0.3)   # the claim may be about the other variable
    claim = scen["x_desc"] if about_x else c["var"]
    prompt = rng.choice([
        f"A student claims that {claim} affects {y}. Do the results of Experiments 1 and 2 "
        f"support this claim?",
        f"Based on Experiments 1 and 2, is the claim that {claim} affects {y} supported?",
    ])
    gap = f"at every {xs} tested, {y} was greater {hi['when']} than {lo['when']}"
    same = f"at every {xs} tested, {y} was the same in both experiments"
    trend = f"in both experiments, {y} {dirw} as {xs} increased"
    level = f"in both experiments, {y} stayed about the same as {xs} increased"
    if level_run:
        trend = f"in both experiments, {y} increased as {xs} increased"
    row = _vu(ds["xstrs"][0], ds["xunit"])
    fact = f"at {row}, for example, the values were {a['strs'][0]} and {b['strs'][0]}"
    n_trend = f"That is true, but it shows the effect of {xs}, which was varied inside each experiment, not of {c['var']}."
    n_gap = f"That is true, but it shows the effect of {c['var']}, not of {xs}."
    n_level = f"{_cap_first(y)} did change: from {a['strs'][0]} to {a['strs'][-1]} in Experiment 1."
    if level_run:
        n_trend = f"The values go up and down by a last digit and end where they began: {', '.join(a['strs'])} in Experiment 1."
    if level_run and about_x:
        correct = (f"No; {level}", f"Correct. In each experiment only the last digit of {y} wanders, with no trend.")
        distractors = [(f"Yes; {trend}", n_trend),
                       (f"Yes; {gap}", n_gap),
                       (f"No; {same}", f"The two experiments gave different values: {fact}.")]
        expl = (f"Look down the results of each experiment: as {xs} increased, {y} stayed about the same, so the "
                f"results do not support the claim.")
        verify = _spec("trend_both", expect="flat")
    elif about_x:
        correct = (f"Yes; {trend}", f"Correct. {_cap_first(xs)} was varied inside each experiment, and {y} changed with it.")
        distractors = [(f"No; {level}", n_level),
                       (f"Yes; {same}" if use_null else f"Yes; {gap}",
                        f"That is true, but it is about {c['var']}; it does not show an effect of {xs}." if use_null else n_gap),
                       (f"No; {gap}" if use_null else f"No; {same}",
                        f"The two experiments gave the same values: {fact}." if use_null else f"The two experiments gave different values: {fact}.")]
        expl = (f"Look down the results of each experiment: {y} {dirw} as {xs} increased, while everything else "
                f"stayed the same. That supports a claim about {xs}.")
        verify = _spec("trend_both", expect=a["shape"])
    elif use_null:
        correct = (f"No; {same}", "Correct. Changing the condition left every result unchanged, so the results "
                                  "give no sign that it matters.")
        distractors = [(f"Yes; {trend}", n_trend),
                       (f"Yes; {gap}", f"The two experiments gave the same values: {fact}."),
                       rng.choice([(f"No; {trend}", f"The answer is no, but not for this reason: this shows the effect of {xs}, "
                                                    f"not whether {c['var']} matters."),
                                   (f"No; {level}", n_level)])]
        expl = (f"Experiments 1 and 2 differ only in {c['var']}, and every value is the same in both, "
                f"so the results do not support the claim.")
        verify = _spec("cond_same")
    else:
        correct = (f"Yes; {gap}", "Correct. The two experiments differ only in this condition, and the results "
                                  "differ in the same direction in every row.")
        distractors = [(f"No; {same}", f"The two experiments gave different values: {fact}."),
                       (f"Yes; {trend}", n_trend),
                       (f"No; {level}", f"That is true, but it is about {xs}; the claim is about {c['var']}.") if level_run else
                       rng.choice([(f"No; {trend}", f"A trend with {xs} in both experiments does not show whether {c['var']} "
                                                    "matters; the values differ between the experiments."),
                                   (f"No; {level}", n_level)])]
        expl = (f"Because the experiments differ only in {c['var']}, the gap between the "
                f"two sets of results (greater {hi['when']} in every row) shows that it affects {y}.")
        verify = _spec("cond_all", higher=2 if hi is b else 1)
    return _emit(rng, prompt, correct, distractors, subskill="hypothesis_support",
                 explanation=expl, qtype=QT_TABLE, est=85, tags=ED_TAGS + ["comparison", "claim"],
                 stimulus=experiment_table(ds, two=True), verify=verify)


@_retry
def ed_which_experiments(rng, difficulty):
    ds = _ed_dataset(rng, difficulty, need_cond=True)
    if ds is None:
        return None
    scen, c = ds["scen"], ds["cond"]
    x, y, xs = scen["x_desc"], scen["series"][0]["desc"], scen["x_short"]
    w1, w2 = c["when"]
    held = rng.choice([v for v in scen["controlled"] if v != c["var"]])
    # What is asked decides which experiments answer it, so each of the four is right in turn.
    ask = rng.choice(["both", "both", "one", "two", "neither"])
    want = {"both": f"whether {c['var']} affects {y}",
            "one": f"how {y} {w1} changes with {xs}",
            "two": f"how {y} {w2} changes with {xs}",
            "neither": f"whether {held} {_v(held, 'affects')} {y}"}[ask]
    prompt = rng.choice([
        f"Which results provide the information needed to determine {want}?",
        f"To find out {want}, a student needs the results of:",
    ])
    texts = {"one": "Experiment 1, and no others", "two": "Experiment 2, and no others",
             "both": "both Experiment 1 and Experiment 2", "neither": "an experiment that was not done"}
    alone = f"each used a single setting of {c['var']}"
    notes = {
        "both": {"one": f"Experiment 1 used a single setting of {c['var']}, so by itself it cannot show an effect.",
                 "two": f"Experiment 2 used a single setting of {c['var']}, so by itself it cannot show an effect.",
                 "neither": f"The two experiments differ only in {c['var']}; comparing them is the test."},
        "one": {"two": f"Experiment 2 measured {y} {w2}, which is not the condition asked about.",
                "both": f"Experiment 2 measured {y} {w2}; it adds nothing about the condition asked about.",
                "neither": f"Experiment 1 measured {y} {w1} at {len(ds['xs'])} values of {xs}, which is what is asked."},
        "two": {"one": f"Experiment 1 measured {y} {w1}, which is not the condition asked about.",
                "both": f"Experiment 1 measured {y} {w1}; it adds nothing about the condition asked about.",
                "neither": f"Experiment 2 measured {y} {w2} at {len(ds['xs'])} values of {xs}, which is what is asked."},
        "neither": {"one": f"Experiment 1 kept {held} the same in every trial.",
                    "two": f"Experiment 2 kept {held} the same in every trial.",
                    "both": f"The experiments differ in {c['var']}, not in {held}."},
    }[ask]
    why = {"both": f"The experiments differ only in {c['var']}, and {alone}; comparing them shows its effect.",
           "one": f"Experiment 1 measured {y} {w1} at {len(ds['xs'])} values of {xs}, so its results alone answer the question.",
           "two": f"Experiment 2 measured {y} {w2} at {len(ds['xs'])} values of {xs}, so its results alone answer the question.",
           "neither": f"{_cap_first(held)} {_v(held, 'was')} the same in every trial of both experiments, so neither can show its effect; "
                      f"a new experiment would have to vary it."}[ask]
    correct = (_cap_first(texts[ask]), "Correct. " + why)
    distractors = [(_cap_first(texts[k]), why_not) for k, why_not in notes.items()]
    return _emit(rng, prompt, correct, distractors, subskill="experiment_comparison",
                 explanation=why, qtype=QT_PASSAGE, est=70, tags=ED_TAGS + ["comparison"],
                 stimulus=experiment_passage(ds, two=True), verify=_spec("which", ask=ask))


@_retry
def ed_predict_between_conditions(rng, difficulty):
    ds = _ed_dataset(rng, difficulty, need_cond=True, pred=lambda s: s["cond"].get("numeric"))
    if ds is None:
        return None
    scen, c = ds["scen"], ds["cond"]
    a, b = ds["cols"]
    n = len(ds["xs"])
    def bounds(j):
        return sorted([a["strs"][j], b["strs"][j]], key=float)
    def apart(p, q, lo, hi):                                   # a range that shares part of the right one is right too
        return float(q) <= float(lo) or float(p) >= float(hi)
    rows = [i for i in range(n) if len(set(bounds(i))) == 2
            and any(apart(*bounds(j), *bounds(i)) for j in range(n) if j != i)]
    if not rows:
        return None
    i = rng.choice(rows)
    xu, yu = ds["xunit"], a["unit"]
    x = _vu(ds["xstrs"][i], xu)
    prompt = rng.choice([
        f"Suppose Experiment 1 were repeated with {c['mid']}, a setting between those used in "
        f"Experiments 1 and 2. {_cap_first(_xat(ds, ds['xstrs'][i]))}, {a['desc']} would most "
        f"likely be:",
        f"If a third experiment used {c['mid']} and all other conditions of Experiments 1 and 2, "
        f"{a['desc']} at {x} would most likely be:",
    ])
    def between(p, q):
        return f"between {_vu(p, yu)} and {_vu(q, yu)}"
    lo_s, hi_s = bounds(i)
    correct = (between(lo_s, hi_s),
               f"Correct. At {x}, Experiment 1 gave {a['strs'][i]} and Experiment 2 gave {b['strs'][i]}; "
               f"an intermediate setting should give an intermediate result.")
    others = [(between(*bounds(j)), f"These are the results of the two experiments at {_vu(ds['xstrs'][j], xu)}, not at {x}.")
              for j in range(n) if j != i and len(set(bounds(j))) == 2 and apart(*bounds(j), lo_s, hi_s)]
    for col, name in ((a, "Experiment 1"), (b, "Experiment 2")):
        for j in (i - 1, i + 1):
            pair = sorted([col["strs"][i], col["strs"][j]], key=float) if 0 <= j < n else []
            if len(set(pair)) == 2 and apart(*pair, lo_s, hi_s):
                others.append((between(*pair), f"Both of these results come from {name}, at {x} and at "
                                               f"{_vu(ds['xstrs'][j], xu)}; the new setting lies between the two experiments."))
    rng.shuffle(others)
    outside = [(f"below {_vu(lo_s, yu)}", f"At {x} both experiments gave at least {lo_s}; a setting between theirs should not fall below."),
               (f"above {_vu(hi_s, yu)}", f"At {x} neither experiment gave more than {hi_s}; a setting between theirs should not rise above.")]
    seen, pool = {correct[0]}, []
    for text, note in others:
        if text not in seen:
            seen.add(text)
            pool.append((text, note))
    if not pool:
        return None
    rng.shuffle(outside)
    distractors = (pool[:2] + outside)[:3]
    expl = (f"The two experiments bracket the new setting, so the result at {x} should lie between "
            f"{lo_s} and {hi_s} {yu}.".replace(" .", "."))
    return _emit(rng, prompt, correct, distractors, subskill="predict_result",
                 explanation=expl, qtype=QT_TABLE, est=85, tags=ED_TAGS + ["predict", "conditions"],
                 stimulus=experiment_table(ds, two=True),
                 verify=_spec("cond_between", x=ds["xstrs"][i]))


# --------------------------------------------------------------------------- #
# Second-batch families (v2.1 bank growth)
# --------------------------------------------------------------------------- #
_CONVERSIONS = {
    "cm": [("mm", 10), ("m", 0.01)], "m": [("cm", 100), ("km", 0.001)],
    "g": [("kg", 0.001), ("mg", 1000)], "s": [("ms", 1000)], "min": [("s", 60)],
    "mL": [("L", 0.001)], "kPa": [("Pa", 1000)], "W": [("kW", 0.001)],
    "km": [("m", 1000)], "mm": [("cm", 0.1)], "kHz": [("Hz", 1000)],
    "V": [("mV", 1000)], "A": [("mA", 1000)], "h": [("min", 60)],
}


def _plain(v):
    """Number without trailing zeros or scientific notation."""
    s = f"{v:.6f}".rstrip("0").rstrip(".")
    return s if s not in ("", "-0") else "0"


def _sig(v, n=3):
    if v == 0:
        return "0"
    s = f"{v:.{n}g}"
    return _plain(float(s)) if "e" in s else s


def _per_unit(ds):
    xu = ds["xunit"]
    if ds["scen"]["x_short"] == "year":
        return "per year"
    if xu == "pH":
        return "per pH unit"
    return f"per {xu.removesuffix('s') if xu == 'days' else xu}"


@_retry
def dr_unit_convert(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: s["series"][0]["unit"] in _CONVERSIONS)
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    col = ds["cols"][0]
    i = rng.randrange(len(ds["xs"]))
    v = col["vals"][i]
    if v <= 0:
        return None
    new_unit, mult = rng.choice(_CONVERSIONS[col["unit"]])
    conv = v * mult
    x, yu = ds["xstrs"][i], col["unit"]
    prompt = rng.choice([
        f"According to Table 1, {col['desc']} {_at(ds, x)}, expressed in {new_unit}, was:",
        f"Based on Table 1, what was {col['desc']} {_at(ds, x)} when converted to {new_unit}?",
    ])
    right = f"{_plain(conv)} {new_unit}"
    big, small = (new_unit, yu) if mult < 1 else (yu, new_unit)
    fact = f"1 {big} = {_plain(max(mult, 1 / mult))} {small}"
    correct = (right, f"Correct. {fact}, so {col['strs'][i]} {yu} is {right}.")
    wrong = [
        (f"{_plain(v / mult)} {new_unit}", f"This converts the wrong way: {fact}, so the number must get "
                                           f"{'larger' if mult > 1 else 'smaller'}, not {'smaller' if mult > 1 else 'larger'}."),
        (f"{col['strs'][i]} {new_unit}", f"This keeps the number from the table and changes only the unit; "
                                         f"{yu} must be converted to {new_unit}."),
        (f"{_plain(conv * 10)} {new_unit}", f"This is ten times too large; {fact}."),
        (f"{_plain(conv / 10)} {new_unit}", f"This is ten times too small; {fact}."),
        (f"{_plain(conv * 100)} {new_unit}", f"This is a hundred times too large; {fact}."),
        (f"{_plain(conv / 100)} {new_unit}", f"This is a hundred times too small; {fact}."),
    ]
    # an amount that rounds away at the printed precision is no option
    distractors = _spread(rng, right, [w for w in wrong if _value(w[0]) and _value(w[0]) >= 1e-4])
    if distractors is None:
        return None
    expl = f"Read {col['strs'][i]} {yu} from the table, then convert: {fact}, so the value is {right}."
    return _emit(rng, prompt, correct, distractors, subskill="table_lookup",
                 explanation=expl, qtype=QT_TABLE, est=55, tags=DR_TAGS + ["units"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("convert", x=x, col=1, mult=_plain(mult)))


_GRAPH_TEXT = {
    "inc_const": "a straight line rising from left to right",
    "inc_slow": "a curve rising from left to right that becomes less steep",
    "inc_acc": "a curve rising from left to right that becomes steeper and steeper",
    "dec_const": "a straight line falling from left to right",
    "dec_slow": "a curve falling from left to right that flattens out",
    "dec_acc": "a curve falling from left to right that becomes steeper and steeper",
    "peak": "a curve that rises to a high point and then falls",
    "valley": "a curve that falls to a low point and then rises",
}


@_retry
def dr_graph_shape(rng, difficulty):
    scen = _shape_scenario(rng)
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    kind = _classify(col["vals"], ds["dec"])
    if kind is None:
        return None
    prompt = rng.choice([
        f"If {col['desc']} were plotted on the vertical axis against {scen['x_desc']} on the "
        f"horizontal axis, which of the following best describes the resulting graph of the data "
        f"in Table 1?",
        f"Which description best matches a graph of {col['short']} versus {scen['x_short']} drawn "
        f"from Table 1?",
    ])
    diffs = [round(b - a, ds["dec"]) for a, b in zip(col["vals"], col["vals"][1:])]
    dtxt = ", ".join(_neg(_fmt(d, ds["dec"])) for d in diffs)
    correct = (_GRAPH_TEXT[kind], f"Correct. The changes from row to row ({dtxt}) give exactly this shape.")
    distractors = [(_GRAPH_TEXT[k], _shape_note(kind, k, dtxt)) for k in _shape_distractors(rng, _GRAPH_TEXT, kind)]
    expl = (f"The changes between consecutive rows are {dtxt}; plotted, {col['desc']} forms "
            f"{_GRAPH_TEXT[kind]}.")
    return _emit(rng, prompt, correct, distractors, subskill="figure_reading",
                 explanation=expl, qtype=QT_TABLE, est=60, tags=DR_TAGS + ["graph-shape"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("shape", col=ci + 1, expect=kind))


@_retry
def dr_two_condition_count(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: s.get("cond"))
    ds = build(rng, scen, cond="cond", n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    a, b = ds["cols"]
    n = len(ds["xs"])
    dec, yu = ds["dec"], a["unit"]
    srt_a, srt_b = sorted(a["vals"]), sorted(b["vals"])
    ka, kb = rng.randrange(n - 1), rng.randrange(n - 1)
    ta = round((srt_a[ka] + srt_a[ka + 1]) / 2, dec + 1)
    tb = round((srt_b[kb] + srt_b[kb + 1]) / 2, dec + 1)
    if ta in a["vals"] or tb in b["vals"]:
        return None
    op_a, op_b = rng.choice(["gt", "lt"]), rng.choice(["gt", "lt"])
    def test(v, t, op):
        return v > t if op == "gt" else v < t
    ok_a = [test(v, ta, op_a) for v in a["vals"]]
    ok_b = [test(v, tb, op_b) for v in b["vals"]]
    rows = [i for i in range(n) if ok_a[i] and ok_b[i]]
    count, only_a, only_b = len(rows), sum(ok_a), sum(ok_b)
    if count == 0 or only_a == count or only_b == count:      # each condition must matter
        return None
    if count == 1 and rng.random() < 0.6:
        return None
    w = {"gt": "greater than", "lt": "less than"}
    ta_s, tb_s = _vu(_plain(ta), yu), _vu(_plain(tb), yu)
    prompt = rng.choice([
        f"For how many of the values of {scen['x_short']} in Table 1 was {a['desc']} {w[op_a]} "
        f"{ta_s} {a['when']} AND {w[op_b]} {tb_s} {b['when']}?",
        f"In how many rows of Table 1 is the {a['label']} value {w[op_a]} {ta_s} while the "
        f"{b['label']} value is {w[op_b]} {tb_s}?",
    ])
    where = ", ".join(_vu(ds["xstrs"][i], ds["xunit"]) for i in rows)
    correct = (str(count), f"Correct. {_count(count, 'rows').capitalize()} {'meets' if count == 1 else 'meet'} both conditions: {where}.")
    either = sum(p or q for p, q in zip(ok_a, ok_b))
    notes = {only_a: f"This counts the rows that meet the {a['label']} condition ({w[op_a]} {ta_s}) and ignores the other.",
             only_b: f"This counts the rows that meet the {b['label']} condition ({w[op_b]} {tb_s}) and ignores the other."}
    notes.setdefault(either, "This counts the rows that meet at least one of the conditions, not both.")
    wrong = [(str(c), notes.get(c, f"Only {_count(count, 'rows')} ({where}) {'meets' if count == 1 else 'meet'} both conditions, not {c}."))
             for c in sorted(range(1, n + 1), key=lambda c: (c not in notes, abs(c - count))) if c != count]
    distractors = _spread(rng, str(count), wrong)
    if distractors is None:
        return None
    expl = (f"Go row by row: a row counts only if its {a['label']} value is {w[op_a]} {ta_s} and its "
            f"{b['label']} value is {w[op_b]} {tb_s}. That is true at {where}: {_count(count, 'rows')}.")
    return _emit(rng, prompt, correct, distractors, subskill="consistent_statement",
                 explanation=expl, qtype=QT_TABLE, est=75, tags=DR_TAGS + ["conditions", "count"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("count2", opa=op_a, ta=ta, opb=op_b, tb=tb))


@_retry
def dr_condition_average(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: s.get("cond"))
    ds = build(rng, scen, cond="cond", n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    a, b = ds["cols"]
    n = len(ds["xs"])
    i = rng.randrange(n)
    dec, xu, yu = ds["dec"], ds["xunit"], a["unit"]
    exact = (a["vals"][i] + b["vals"][i]) / 2
    avg = _half_up(exact, dec)
    worked = _fmt(avg, dec)
    if abs(exact - avg) > 1e-9:
        worked = f"{exact:.{dec + 1}f}, or about {worked}"
    x = _vu(ds["xstrs"][i], xu)
    prompt = rng.choice([
        f"According to Table 1, the average of the two conditions' values of {a['desc']} "
        f"{_at(ds, ds['xstrs'][i])} is closest to:",
        f"Based on Table 1, {_at(ds, ds['xstrs'][i])}, the mean of {a['desc']} {a['when']} and "
        f"{b['when']} is approximately:",
    ])
    right = _vu(_fmt(avg, dec), yu)
    correct = (right, f"Correct. ({a['strs'][i]} + {b['strs'][i]}) ÷ 2 = {worked}.")
    wrong = [(_vu(_fmt(round(abs(a["vals"][i] - b["vals"][i]), dec), dec), yu),
              "This is the difference between the two values, not their average."),
             (_vu(_fmt(round(a["vals"][i] + b["vals"][i], dec), dec), yu), "This is the sum of the two values, not their average."),
             (_vu(a["strs"][i], yu), f"This is the {a['label']} value alone."),
             (_vu(b["strs"][i], yu), f"This is the {b['label']} value alone.")]
    for j in (i + 1, i - 1):
        if 0 <= j < n:
            wrong.append((_vu(_fmt(_half_up((a["vals"][j] + b["vals"][j]) / 2, dec), dec), yu),
                          f"This averages the row for {_vu(ds['xstrs'][j], xu)} instead of {x}."))
    unit = 10 ** -dec
    distractors = _spread(rng, right, [p for p in wrong if abs(_value(p[0]) - exact) >= 1.5 * unit])
    if distractors is None:
        return None
    expl = (f"Add the two values in the {x} row ({a['strs'][i]} and {b['strs'][i]}) and divide by 2: "
            f"{worked} {yu}.".replace(" .", "."))
    return _emit(rng, prompt, correct, distractors, subskill="compare_entries",
                 explanation=expl, qtype=QT_TABLE, est=65, tags=DR_TAGS + ["conditions", "average"],
                 stimulus=table_stimulus(ds), verify=_spec("condavg", x=ds["xstrs"][i]))


@_retry
def dr_condition_gap_extreme(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: s.get("cond"))
    ds = build(rng, scen, cond="cond", n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    a, b = ds["cols"]
    n = len(ds["xs"])
    gaps = [round(abs(p - q), ds["dec"]) for p, q in zip(a["vals"], b["vals"])]
    want_max = rng.random() < 0.6
    target = (max if want_max else min)(gaps)
    if gaps.count(target) != 1:
        return None
    k = gaps.index(target)
    if k in (0, n - 1) and rng.random() < 0.5:
        return None                               # the ends of the table are the answer often enough
    xu, yu = ds["xunit"], a["unit"]
    word = "greatest" if want_max else "smallest"
    prompt = rng.choice([
        f"According to Table 1, the difference between {a['desc']} {a['when']} and "
        f"{b['when']} was {word} at which {scen['x_short']}?",
        f"At which {scen['x_short']} in Table 1 do the two conditions differ by the {word} amount?",
    ])
    right = _vu(ds["xstrs"][k], xu)
    correct = (right, f"Correct. Here the gap is {_vu(_fmt(target, ds['dec']), yu)}, the {word} in the table.")
    wrong = [(_vu(ds["xstrs"][j], xu), f"The gap here is {_vu(_fmt(gaps[j], ds['dec']), yu)}, not the {word}.")
             for j in sorted((j for j in range(n) if j != k), key=lambda j: (-gaps[j] if want_max else gaps[j]))]
    distractors = _spread(rng, right, wrong)
    if distractors is None:
        return None
    expl = (f"Subtract the two condition columns in each row: {', '.join(_fmt(g, ds['dec']) for g in gaps)}. "
            f"The {word} difference is at {right}.")
    return _emit(rng, prompt, correct, distractors, subskill="compare_entries",
                 explanation=expl, qtype=QT_TABLE, est=75, tags=DR_TAGS + ["conditions", "extreme"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("gap_extreme", mode="max" if want_max else "min"))


@_retry
def dr_max_minus_min(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: s.get("cond"))
    ds = build(rng, scen, cond="cond", n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    a, b = ds["cols"]
    hi_col, lo_col = (a, b) if rng.random() < 0.5 else (b, a)
    dec, yu = ds["dec"], a["unit"]
    hi, lo = max(hi_col["vals"]), min(lo_col["vals"])
    d = round(hi - lo, dec)
    if d <= 0:
        return None
    prompt = rng.choice([
        f"According to Table 1, the greatest value of {a['desc']} {hi_col['when']} exceeds the "
        f"least value {lo_col['when']} by:",
        f"Based on Table 1, what is the difference between the largest {a['short']} recorded "
        f"{hi_col['when']} and the smallest recorded {lo_col['when']}?",
    ])
    right = _gap(_fmt(d, dec), yu)
    correct = (right, f"Correct. {_fmt(hi, dec)} − {_fmt(lo, dec)} = {_fmt(d, dec)}.")
    cands = [
        (max(lo_col["vals"]) - min(hi_col["vals"]),
         f"This swaps the two conditions: the greatest {lo_col['label']} value minus the least {hi_col['label']} value."),
        (max(hi_col["vals"]) - min(hi_col["vals"]), f"This uses the {hi_col['label']} column for both values."),
        (max(lo_col["vals"]) - min(lo_col["vals"]), f"This uses the {lo_col['label']} column for both values."),
        (hi - max(lo_col["vals"]), f"This subtracts the greatest {lo_col['label']} value, not the least."),
        (min(hi_col["vals"]) - lo, f"This uses the least {hi_col['label']} value instead of the greatest."),
        (hi, f"This is the greatest {hi_col['label']} value; the least {lo_col['label']} value has not been subtracted."),
        (lo, f"This is the least {lo_col['label']} value; it still has to be subtracted from the greatest {hi_col['label']} value."),
        (hi + lo, "This adds the two values instead of subtracting them."),
    ]
    distractors = _spread(rng, right, [(_gap(_fmt(round(v, dec), dec), yu), why) for v, why in cands if v > 0.5 * 10 ** -dec])
    if distractors is None:
        return None
    expl = (f"Greatest {hi_col['label']} value: {_fmt(hi, dec)}. Least {lo_col['label']} value: "
            f"{_fmt(lo, dec)}. Difference: {_gap(_fmt(d, dec), yu)}.")
    return _emit(rng, prompt, correct, distractors, subskill="compare_entries",
                 explanation=expl, qtype=QT_TABLE, est=80, tags=DR_TAGS + ["conditions", "extreme"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("maxmin", hi=2 if hi_col is b else 1, lo=2 if lo_col is b else 1))


@_retry
def tr_rate_of_change(rng, difficulty):
    scen = _pick_scenario(rng)
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    xs, vals, n = ds["xs"], col["vals"], len(ds["xs"])
    i = rng.randrange(n - 1)
    j = i + rng.choice([1, 1, 2]) if i + 2 < n else i + 1
    dx = round(xs[j] - xs[i], 4)
    dy = round(vals[j] - vals[i], ds["dec"])
    if dy == 0:
        return None
    rate = dy / dx
    rs = _sig(abs(rate))
    per = _per_unit(ds)
    yu = col["unit"]
    xi, xj = _vu(ds["xstrs"][i], ds["xunit"]), _vu(ds["xstrs"][j], ds["xunit"])
    word = "increase" if dy > 0 else "decrease"
    prompt = rng.choice([
        f"According to Table 1, between {xi} and {xj}, {col['desc']} changed at an average rate "
        f"closest to:",
        f"Based on Table 1, what was the average rate of {word} in {col['desc']} as "
        f"{scen['x_short']} went from {xi} to {xj}?",
    ])
    def opt(v):
        return f"{_sig(abs(v))} {yu} {per}".replace("  ", " ")
    right = opt(rate)
    correct = (right, f"Correct. Change in {col['short']} ÷ change in {scen['x_short']} = "
                      f"{_fmt(abs(dy), ds['dec'])} ÷ {_xstr(dx)} ≈ {rs}.")
    wrong = []
    if abs(dx - 1) > 1e-9:
        wrong.append((opt(dy), f"This is the whole change in {col['short']}; it still has to be divided by the change "
                               f"in {scen['x_short']}, {_xstr(dx)}."))
        wrong.append((opt(dx / dy), f"This divides the change in {scen['x_short']} by the change in {col['short']}, "
                                    "which is upside down."))
    wrong.append((opt(vals[j] / xs[j]) if xs[j] and _doubling_ok(scen) else "", f"This divides the value at {xj} by {xj}. A rate compares two changes, "
                                                         "not two single values."))
    for p, q in ((i - 1, i), (j, j + 1)):
        if 0 <= p and q < n:
            wrong.append((opt((vals[q] - vals[p]) / (xs[q] - xs[p])),
                          f"This is the rate between {_vu(ds['xstrs'][p], ds['xunit'])} and {_vu(ds['xstrs'][q], ds['xunit'])}."))
    wrong += [(opt(rate / 2), f"This is half the rate; divide the change, {_fmt(abs(dy), ds['dec'])}, by {_xstr(dx)}."),
              (opt(rate * 2), f"This is twice the rate; divide the change, {_fmt(abs(dy), ds['dec'])}, by {_xstr(dx)}.")]
    # years and values that share no zero give a senseless "value over x"; near-equal rates are not offered
    keep = [w for w in wrong if w[0] and _value(w[0]) and abs(_value(w[0]) - abs(rate)) > 0.08 * abs(rate)
            and not (scen["x_short"] == "year" and "single values" in w[1])]
    distractors = _spread(rng, right, keep)
    if distractors is None:
        return None
    expl = (f"Rate = change in {col['short']} ÷ change in {scen['x_short']} = ({col['strs'][j]} − {col['strs'][i]}) ÷ "
            f"({ds['xstrs'][j]} − {ds['xstrs'][i]}) ≈ {'−' if dy < 0 else ''}{rs} {yu} {per}."
            .replace("  ", " ") + (" The minus sign means a decrease." if dy < 0 else ""))
    return _emit(rng, prompt, correct, distractors, subskill="trend_shape",
                 explanation=expl, qtype=QT_TABLE, est=70, tags=TR_TAGS + ["rate"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("rate", x1=ds["xstrs"][i], x2=ds["xstrs"][j], col=ci + 1))


@_retry
def tr_peak_x(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: s["shape"] == "peak")
    ds = build(rng, scen, n=max(5, _n_rows(rng, difficulty)))
    if ds is None:
        return None
    col = ds["cols"][0]
    vals = col["vals"]
    k = vals.index(max(vals))
    xu = ds["xunit"]
    prompt = rng.choice([
        f"According to Table 1, {col['desc']} increased as {scen['x_desc']} increased up to which "
        f"value, after which it decreased?",
        f"Based on Table 1, the trend in {col['desc']} reversed direction at approximately which "
        f"{scen['x_short']}?",
        f"At which {scen['x_short']} in Table 1 did {col['desc']} reach its maximum before beginning "
        f"to decline?",
    ])
    right = _vu(ds["xstrs"][k], xu)
    correct = (right,
               f"Correct. {_cap_first(col['desc'])} rises to {_vu(col['strs'][k], col['unit'])} here "
               f"and falls in the next row.")
    wrong = [(_vu(ds["xstrs"][j], xu), f"Here the value is {col['strs'][j]}, and it is still rising." if j < k else
              f"Here the value is {col['strs'][j]}; it has already begun to fall.")
             for j in sorted((j for j in range(len(vals)) if j != k), key=lambda j: abs(j - k))]
    distractors = _spread(rng, right, wrong)
    if distractors is None:
        return None
    expl = (f"The values rise down the column until {right} "
            f"({col['strs'][k]}) and fall after it, so that is where the trend reverses.")
    return _emit(rng, prompt, correct, distractors, subskill="trend_shape",
                 explanation=expl, qtype=QT_TABLE, est=55, tags=TR_TAGS + ["peak"],
                 stimulus=table_stimulus(ds), verify=_spec("extreme", mode="max", col=1))


@_retry
def tr_percent_across_table(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: s["shape"] != "peak" and _ratio_ok(s))
    ds = build(rng, scen, n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    ci = rng.randrange(len(ds["cols"]))
    col = ds["cols"][ci]
    if col["shape"] == "peak":
        return None
    vi, vj = col["vals"][0], col["vals"][-1]
    if vi <= 0:
        return None
    pct = round((vj - vi) / vi * 100)
    if not 10 <= abs(pct) <= 900:
        return None
    x0, x1 = _vu(ds["xstrs"][0], ds["xunit"]), _vu(ds["xstrs"][-1], ds["xunit"])
    word = "increased" if pct > 0 else "decreased"
    prompt = rng.choice([
        f"Over the entire range of {scen['x_short']} shown in Table 1 ({x0} to {x1}), {col['desc']} "
        f"{word} by approximately what percent?",
        f"According to Table 1, from the first row to the last, {col['desc']} {word} by about what "
        f"percent of its starting value?",
    ])
    # Every option is a percent: an absolute-change option ("0.50 V") is also a true
    # statement of how much the value fell, which made two answers defensible.
    right = f"{abs(pct)}%"
    distractors = _spread(rng, right, [(f"{v}%", why) for v, why in _percent_wrong(ds, col, 0, len(col["vals"]) - 1, pct)])
    if distractors is None:
        return None
    correct = (right, f"Correct. ({_minus(col, 0, -1)}) ÷ {col['strs'][0]} × 100 ≈ {abs(pct)}.")
    expl = (f"Percent change = change ÷ first value × 100 = ({_minus(col, 0, -1)}) ÷ "
            f"{col['strs'][0]} × 100 ≈ {abs(pct)}, {'an increase' if pct > 0 else 'a decrease'} of about {abs(pct)}%.")
    return _emit(rng, prompt, correct, distractors, subskill="trend_shape",
                 explanation=expl, qtype=QT_TABLE, est=75, tags=TR_TAGS + ["percent"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("pct", x1=ds["xstrs"][0], x2=ds["xstrs"][-1], col=ci + 1))


@_retry
def tr_compare_slopes(rng, difficulty):
    two = rng.random() < 0.5
    scen = _pick_scenario(rng, lambda s: (len(s["series"]) == 2) if two else bool(s.get("cond")))
    ds = build(rng, scen, cond=None if two else "cond", n=_n_rows(rng, difficulty))
    if ds is None:
        return None
    a, b = ds["cols"]
    n = len(ds["xs"])
    i = rng.randrange(n - 1)
    j = min(n - 1, i + rng.choice([1, 2]))
    dec = ds["dec"]
    da, db = (round(abs(c["vals"][j] - c["vals"][i]), dec) for c in (a, b))
    if min(da, db) < 3 * 10 ** -dec:
        return None
    num, den = (a, b) if da > db else (b, a)
    top, low = max(da, db), min(da, db)
    r = round(top / low, 1)
    if r < 1.3 or r > 15:
        return None
    def name(c):
        return f"{c['desc']} {c['when']}" if c["label"] else c["desc"]
    xi, xj = _vu(ds["xstrs"][i], ds["xunit"]), _vu(ds["xstrs"][j], ds["xunit"])
    prompt = rng.choice([
        f"Between {xi} and {xj}, the rate of change of {name(num)} was approximately how many "
        f"times the rate of change of {name(den)}?",
        f"According to Table 1, over the interval from {xi} to {xj}, {name(num)} changed about how "
        f"many times as fast as {name(den)}?",
    ])
    right = f"{r:.1f}"
    correct = (right, f"Correct. Both changes happen over the same {scen['x_short']} interval, so compare the "
                      f"changes: {_fmt(top, dec)} ÷ {_fmt(low, dec)} ≈ {right}.")
    wrong = []
    for k, at in ((j, xj), (i, xi)):
        if num["vals"][k] > 0 and den["vals"][k] > 0:
            wrong.append((num["vals"][k] / den["vals"][k], f"This divides the two values in the row for {at}. A rate compares changes, not values."))
    for p, q in ((i - 1, i), (j, j + 1)):
        if 0 <= p and q < n and den["vals"][q] != den["vals"][p]:
            wrong.append((abs(num["vals"][q] - num["vals"][p]) / abs(den["vals"][q] - den["vals"][p]),
                          f"This compares the changes between {_vu(ds['xstrs'][p], ds['xunit'])} and {_vu(ds['xstrs'][q], ds['xunit'])}."))
    wrong += [(low / top, "This is the ratio upside down, the slower change divided by the faster one."),
              (top - low, "This is the difference between the two changes, not their ratio."),
              (r + 1, "This is 1 too many: it adds the slower change to the faster one before dividing."),
              (r - 1, "This is how much faster, as a multiple of the slower rate; the ratio itself is 1 more.")]
    distractors = _spread(rng, right, [(f"{v:.1f}" if v >= 0.1 else f"{v:.2f}", why) for v, why in wrong
                                       if 0.05 <= v < 1000 and abs(v - top / low) > 0.1 * r])
    if distractors is None:
        return None
    expl = (f"Over the same change in {scen['x_short']}, {name(num)} changed by "
            f"{_fmt(top, dec)} and {name(den)} by {_fmt(low, dec)}; "
            f"the ratio of the rates is about {right}.")
    return _emit(rng, prompt, correct, distractors, subskill="series_crossing",
                 explanation=expl, qtype=QT_TABLE, est=80, tags=TR_TAGS + ["slopes"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("slopes", x1=ds["xstrs"][i], x2=ds["xstrs"][j],
                              num=2 if num is b else 1, den=2 if den is b else 1))


@_retry
def tr_rate_compare_intervals(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: len(s["series"]) == 1 and s["shape"] != "peak")
    ds = build(rng, scen, n=rng.randint(5, 6))
    if ds is None:
        return None
    col = ds["cols"][0]
    xs, vals, dec = ds["xs"], col["vals"], ds["dec"]
    n = len(xs)
    # two non-overlapping consecutive-row intervals
    rates = [abs(vals[p + 1] - vals[p]) / (xs[p + 1] - xs[p]) for p in range(n - 1)]
    i, k = sorted(rng.sample(range(n - 1), 2))
    big, small = (i, k) if rates[i] > rates[k] else (k, i)
    if abs(vals[small + 1] - vals[small]) < 3 * 10 ** -dec:
        return None
    exact = rates[big] / rates[small]
    ratio = round(exact, 1)
    if ratio < 1.5 or ratio > 20:
        return None
    xu = ds["xunit"]
    def iv(p):
        return f"{_vu(ds['xstrs'][p], xu)} to {_vu(ds['xstrs'][p + 1], xu)}"
    def iv2(p):
        return f"{_vu(ds['xstrs'][p], xu)} and {_vu(ds['xstrs'][p + 1], xu)}"
    prompt = rng.choice([
        f"According to Table 1, the rate of change of {col['desc']} from {iv(big)} was "
        f"approximately how many times its rate of change from {iv(small)}?",
        f"Compare the two intervals in Table 1. {_cap_first(col['desc'])} changed about how many "
        f"times as fast between {iv2(big)} as between {iv2(small)}?",
    ])
    right = f"{ratio:.1f}"
    correct = (right, f"Correct. {_sig(rates[big])} ÷ {_sig(rates[small])} ≈ {right}.")
    wrong = []
    for p in sorted((p for p in range(n - 1) if p not in (big, small)), key=lambda p: abs(p - big)):
        if rates[p] > 0:
            wrong.append((rates[big] / rates[p], f"This compares the first interval with the one from {iv(p)}."))
            wrong.append((rates[p] / rates[small], f"This uses the interval from {iv(p)} in place of the faster one."))
    if vals[big] > 0 and vals[small] > 0 and vals[big + 1] > 0 and vals[small + 1] > 0:
        ends = max(vals[big + 1], vals[small + 1]) / min(vals[big + 1], vals[small + 1])
        wrong.append((ends, "This divides two values from the table, not two rates of change."))
    wrong += [(1 / exact, "This is the ratio upside down, the slower interval over the faster one."),
              (ratio - 1, "This is how much faster, as a multiple of the slower rate; the ratio itself is 1 more."),
              (ratio * 2, "This is twice the ratio; divide the faster rate by the slower one.")]
    distractors = _spread(rng, right, [(f"{v:.1f}" if v >= 0.1 else f"{v:.2f}", why) for v, why in wrong
                                       if 0.05 <= v < 1000 and abs(v - exact) > 0.1 * ratio])
    if distractors is None:
        return None
    expl = (f"Rate from {iv(big)}: {_sig(rates[big])} {col['unit']} {_per_unit(ds)}; from {iv(small)}: "
            f"{_sig(rates[small])}. Dividing gives about {right}.".replace("  ", " "))
    return _emit(rng, prompt, correct, distractors, subskill="trend_shape",
                 explanation=expl, qtype=QT_TABLE, est=90, tags=TR_TAGS + ["rate", "intervals"],
                 stimulus=table_stimulus(ds),
                 verify=_spec("ratecmp", a=ds["xstrs"][big], b=ds["xstrs"][small], col=1))


@_retry
def tr_extrapolate_crossing(rng, difficulty):
    scen = _pick_scenario(rng, lambda s: len(s["series"]) == 2)
    ds = build(rng, scen, n=rng.randint(4, 5))
    if ds is None:
        return None
    a, b = ds["cols"]
    if not all(p > q for p, q in zip(a["vals"], b["vals"])):
        return None
    xs = ds["xs"]
    step = xs[-1] - xs[-2]
    da, db = a["vals"][-1] - a["vals"][-2], b["vals"][-1] - b["vals"][-2]
    if db <= da:
        return None
    k = 1
    while a["vals"][-1] + k * da >= b["vals"][-1] + k * db:
        k += 1
        if k > 12:
            return None
    if k < 2 or a["vals"][-1] + k * da < 0:
        return None
    xk = xs[-1] + k * step
    xu = ds["xunit"]
    prompt = rng.choice([
        f"Suppose both trends in Table 1 continue at the same rates as between the last two rows. "
        f"{_cap_first(b['desc'])} would first exceed {a['desc']} in which {scen['x_short']}?",
        f"If the changes shown in the last two rows of Table 1 continue each {scen['x_short']}, "
        f"the {b['short']} will first be greater than the {a['short']} in:",
    ])
    right = _vu(_xstr(xk), xu)
    correct = (right,
               f"Correct. Each year the {a['short']} changes by {_neg(_fmt(da, ds['dec']))} and the {b['short']} by "
               f"{_neg(_fmt(db, ds['dec']))}; after {k} years the {b['short']} is ahead for the first time.")
    wrong = []
    for kk in sorted((kk for kk in range(0, k + 4) if kk != k), key=lambda kk: abs(kk - k)):
        va, vb = a["vals"][-1] + kk * da, b["vals"][-1] + kk * db
        if va < 0:
            wrong.append((_vu(_xstr(xs[-1] + kk * step), xu), f"By then the {b['short']} would have been ahead since {right}."))
            continue
        wrong.append((_vu(_xstr(xs[-1] + kk * step), xu),
                      f"In {_xstr(xs[-1] + kk * step)} the {a['short']} is {_fmt(va, ds['dec'])} and the {b['short']} {_fmt(vb, ds['dec'])}; " +
                      (f"the {b['short']} was already ahead in {right}." if kk > k else f"the {b['short']} is still behind."
                       if vb < va else "the two are equal, so neither is ahead.")))
    distractors = _spread(rng, right, wrong)
    if distractors is None:
        return None
    expl = (f"Continue both columns from the last row: the {a['short']} from {a['strs'][-1]}, changing by {_neg(_fmt(da, ds['dec']))} "
            f"a year, and the {b['short']} from {b['strs'][-1]}, changing by {_neg(_fmt(db, ds['dec']))} a year. "
            f"The {b['short']} first passes the {a['short']} after {k} years, in {right}.")
    return _emit(rng, prompt, correct, distractors, subskill="series_crossing",
                 explanation=expl, qtype=QT_TABLE, est=95, tags=TR_TAGS + ["crossing", "extrapolate"],
                 stimulus=table_stimulus(ds), verify=_spec("extrap_cross"))


_UNIT_POOL = ["kg", "L", "s", "°C", "mm", "N", "J", "km/h", "mol", "cm²", "Hz", "mg",
              "µmol/min", "counts/min", "beats/min", "g/kg", "mg/dL", "bubbles/min"]


@_retry
def ed_dependent_unit(rng, difficulty):
    ds = _ed_dataset(rng, difficulty, pred=lambda s: s["series"][0]["unit"] not in ("", "pH")
                     and s["x"][1] not in ("", "pH") and s["x"][1] != s["series"][0]["unit"])
    if ds is None:
        return None
    scen = ds["scen"]
    ser = scen["series"][0]
    yu, xu = ser["unit"], scen["x"][1]
    prompt = rng.choice([
        f"In Experiment 1, {ser['desc']} was recorded in which of the following units?",
        f"According to the description of Experiment 1, the dependent variable was measured in:",
    ])
    correct = (yu, f"Correct. The column for {_lower_first(ser['name'])} is labeled in {yu}.")
    distractors = [("degrees" if xu == "°" else xu, f"This is the unit of {scen['x_desc']}, the independent variable.")]
    pool = [u for u in _UNIT_POOL if u not in (xu, yu)]
    rng.shuffle(pool)
    for u in pool[:2]:
        distractors.append((u, f"No column of the results is labeled in {u}."))
    expl = (f"The results list {ser['desc']} with the unit {yu}. The other unit, {xu}, belongs to {scen['x_short']}, "
            f"the independent variable.")
    return _emit(rng, prompt, correct, distractors, subskill="identify_variables",
                 explanation=expl, qtype=QT_TABLE, est=40, tags=ED_TAGS + ["units"],
                 stimulus=experiment_table(ds), verify=_spec("unit", col=1))


@_retry
def ed_control_trial(rng, difficulty):
    ds = _ed_dataset(rng, difficulty, pred=lambda s: s["zero_ok"])
    if ds is None or ds["xs"][0] != 0:
        return None
    scen = ds["scen"]
    y, xs, xu = scen["series"][0]["desc"], scen["x_short"], ds["xunit"]
    zero = _vu("0", xu)
    others = [_vu(x, xu) for x in ds["xstrs"][1:]]
    # The option once written "the trial that produced the greatest colony count" was the control
    # itself wherever the treatment lowers the result, so trials are named by their treatment only.
    if rng.random() < 0.5:
        prompt = rng.choice([
            "Which trial in Experiment 1 served as the control?",
            f"To judge the effect of {scen['x_desc']}, the experimenters compared each trial with a "
            f"control. Which trial was the control?",
        ])
        top = others[-1]
        picks = [top] + rng.sample(others[:-1], 2)
        correct = (f"The trial at {zero}", "Correct. It got none of the treatment, so it shows the baseline that every other "
                                           "trial is compared with.")
        distractors = [(f"The trial at {t}", "The largest amount is still an amount of the treatment, not its absence." if t == top else
                        f"This trial got {t} of the treatment; a control gets none.") for t in picks]
    else:
        prompt = rng.choice([
            f"If the trial at {zero} had been left out of Experiment 1, the experimenters would not have known:",
            f"The trial at {zero} was the control of Experiment 1. Without it, the results would not have shown:",
        ])
        a, b = others[0], others[-1]
        correct = (f"what {y} is when none of the treatment is given",
                   f"Correct. Only the trial at {zero} got none of the treatment; the others show its effect only by comparison.")
        distractors = [
            (f"how much {y} differs between {a} and {b}", f"The trials at {a} and {b} show that without the control."),
            (f"which of the trials got the largest amount of the treatment", f"That trial, at {b}, was set by the experimenters."),
            (f"whether {y} changes from one amount of the treatment to another", f"The {len(others)} other trials show that by themselves."),
        ]
    expl = (f"A control gets none of the treatment: here, the trial with {'an' if xs[0] in 'aeiou' else 'a'} {xs} of {zero}.")
    return _emit(rng, prompt, correct, distractors, subskill="control_purpose",
                 explanation=expl, qtype=QT_TABLE, est=45, tags=ED_TAGS + ["control"],
                 stimulus=experiment_table(ds), verify=_spec("control_zero"))


@_retry
def ed_why_range(rng, difficulty):
    ds = _ed_dataset(rng, difficulty)
    if ds is None:
        return None
    scen = ds["scen"]
    y, xs = scen["series"][0]["desc"], scen["x_short"]
    n = len(ds["xs"])
    x0, x1 = _vu(ds["xstrs"][0], ds["xunit"]), _vu(ds["xstrs"][-1], ds["xunit"])
    prompt = rng.choice([
        f"The results of Experiment 1 cover {n} values of {scen['x_desc']}, not just {x0} and {x1}. "
        f"The most likely reason was to:",
        f"Why did the experimenters most likely measure {y} at {n} values of "
        f"{xs}, instead of only at {x0} and {x1}?",
    ])
    correct = (rng.choice([
        f"Show the pattern in {y} across the range",
        f"Learn whether {y} changes direction along the way",
        f"See how {y} changes on the way from {x0} to {x1}"]),
        "Correct. Two points can show only a difference; several points show the shape of "
        "the relationship.")
    held = rng.choice(scen["controlled"])
    pool = [
        (f"Keep {y} about the same from one trial to the next",
         f"{_cap_first(y)} is measured, not held constant; it is expected to change."),
        (f"Make up for differences in {held} among the trials",
         "More values do not make up for a variable that was not controlled."),
        (f"Make each measurement of {y} more precise",
         f"The precision of one measurement depends on the instrument, not on how many values of {xs} are used."),
        (f"Find out how {held} {_v(held, 'affects')} {y}",
         f"{_cap_first(held)} had to stay the same; its effect cannot show."),
        (f"Allow the trials at {x0} and {x1} to be left out",
         "The two ends are part of the pattern; there is no reason to drop them."),
    ]
    wrong = _by_length(rng, correct[0], pool)
    if wrong is None:
        return None
    expl = (f"Measuring at several values of {xs} lets the experimenters see the "
            f"pattern of the relationship, not just whether the two ends differ.")
    return _emit(rng, prompt, correct, wrong, subskill="design_change",
                 explanation=expl, qtype=QT_PASSAGE, est=60, tags=ED_TAGS + ["design"],
                 stimulus=experiment_passage(ds))


@_retry
def ed_reliability(rng, difficulty):
    ds = _ed_dataset(rng, difficulty, pred=lambda s: not s["seen"])
    if ds is None:
        return None
    scen = ds["scen"]
    y, xs = scen["series"][0]["desc"], scen["x_short"]
    prompt = rng.choice([
        "Which of the following changes to Experiment 1 would most improve the reliability of its results?",
        f"If the experimenters wanted their measurements of {y} to be more reliable, they "
        f"should most likely:",
    ])
    held = rng.choice(scen["controlled"])
    more = rng.choice(["twice", "three times"])
    reps = "more" if scen.get("rep") else "several"
    correct = (rng.choice([
        f"Carry out {reps} trials at each {xs} and average the results",
        f"Average the results of {reps} trials at each {xs}, with {held} the same in all of them",
        f"Repeat the whole experiment and average the two results for each {xs}"]),
        "Correct. Averaging repeated trials reduces the effect of random error.")
    pool = [
        (f"Use {more} as many values of {xs} and make one quick measurement at each",
         "More values show the pattern in more detail, but each result still rests on one measurement."),
        (f"Let {held} differ from one trial to the next",
         "Letting a controlled variable change adds a second possible cause, so the results are less reliable."),
        (f"Record {y} to one more decimal place than the instrument shows",
         "Digits the instrument does not show carry no information."),
        (f"Test only the lowest and the highest {xs} and leave out those between",
         "This gives less information, and each result still rests on as few measurements as before."),
        (f"Change the {xs} and {held} together to save time",
         f"No one could tell whether the {xs} or {held} caused a change."),
    ]
    wrong = _by_length(rng, correct[0], pool)
    if wrong is None:
        return None
    expl = ("Reliability improves when random variation is averaged out by repeating the measurements, "
            "while everything else is held constant.")
    return _emit(rng, prompt, correct, wrong, subskill="design_change",
                 explanation=expl, qtype=QT_PASSAGE, est=60, tags=ED_TAGS + ["reliability"],
                 stimulus=experiment_passage(ds))


@_retry
def ed_procedure_flaw(rng, difficulty):
    ds = _ed_dataset(rng, difficulty, pred=lambda s: s["loose"])
    if ds is None:
        return None
    scen = ds["scen"]
    ser = scen["series"][0]
    # Only a condition that the method does not already fix: "the same car", then "the car was different".
    ctrl = scen["controlled"][rng.choice(scen["loose"])]
    stim = experiment_passage(ds)
    flaw = rng.choice([
        f" Because of limited equipment, {ctrl} {_v(ctrl, 'was')} not the same in every trial.",
        f" The experimenters noted that {ctrl} differed from one trial to the next.",
        f" The experimenters made no attempt to keep {ctrl} the same from one trial to the next.",
    ])
    head, results = stim["text"].split("\nResults", 1)
    stim["text"] = head + flaw + "\nResults" + results
    prompt = rng.choice([
        "Which of the following is the most serious flaw in the procedure of Experiment 1?",
        "The design of Experiment 1 has a weakness. Which statement best describes it?",
    ])
    held = rng.choice([c for c in scen["controlled"] if c != ctrl])
    x, y, n = scen["x_desc"], ser["desc"], len(ds["xs"])
    correct = (rng.choice([
        f"{_cap_first(ctrl)} changed from trial to trial",
        f"{_cap_first(ctrl)} {_v(ctrl, 'was')} not kept the same"]),
        "Correct. When a second factor changes along with the independent variable, "
        "the results cannot show which of the two caused them.")
    pool = [
        (f"{_cap_first(x)} changed from trial to trial",
         "This is the independent variable; comparing its values is the point of the experiment."),
        (f"{_cap_first(y)} was measured in all {n} trials", "The dependent variable has to be measured in every trial."),
        (f"{_cap_first(held)} {_v(held, 'was')} kept the same in all {n} trials",
         "Keeping other conditions the same is a strength of the design, not a flaw."),
        (f"{_cap_first(y)} was not kept the same",
         "The dependent variable is expected to change; that is what the experiment looks for."),
    ]
    wrong = _by_length(rng, correct[0], pool)
    if wrong is None:
        return None
    expl = (f"Good design changes only {scen['x_short']}. Because {ctrl} also changed, any difference in "
            f"{ser['short']} could be due to either factor.")
    return _emit(rng, prompt, correct, wrong, subskill="design_change",
                 explanation=expl, qtype=QT_PASSAGE, est=80, tags=ED_TAGS + ["flaw"],
                 stimulus=stim)


def _supported(ds):
    """True statements about one table in several forms, some with a "not": (text, note)."""
    scen, col = ds["scen"], ds["cols"][0]
    vals, strs, yu, dec = col["vals"], col["strs"], col["unit"], ds["dec"]
    y, n = _cap_first(col["desc"]), len(vals)
    at = [_at(ds, x) for x in ds["xstrs"]]
    out = [(t[0], t[2], _statement_kind(t[0])) for t in _statements(ds, 0) if t[1]]
    top, low = strs[vals.index(max(vals))], strs[vals.index(min(vals))]
    out.append((f"{y} was never more than {_vu(top, yu)} in the trials that were run.", f"{_vu(top, yu)} is the greatest result listed.", "never"))
    if min(vals) > 0:
        out.append((f"{y} did not fall below {_vu(low, yu)} in any of the trials.", f"{_vu(low, yu)} is the least result listed.", "never"))
    for a in range(n):
        for b in range(n):
            if vals[a] < vals[b] <= 2 * vals[a] - 2 * 10 ** -dec and _ratio_ok(scen):
                out.append((f"{y} {at[b]} was not twice as great as {at[a]}.",
                            f"Twice {strs[a]} is {_fmt(2 * vals[a], dec)}, and the value {at[b]} is {strs[b]}.", "not twice"))
    steps = [round(q - p, dec) for p, q in zip(vals, vals[1:])]
    if max(map(abs, steps)) - min(map(abs, steps)) > 2 * 10 ** -dec:
        out.append((f"{y} did not change by the same amount between each two neighboring values of {scen['x_short']}.",
                    f"The changes are {', '.join(_neg(_fmt(d, dec)) for d in steps)}.", "not equal"))
    return out


@_retry
def ed_unsupported_conclusion(rng, difficulty):
    ds = _ed_dataset(rng, difficulty)
    if ds is None:
        return None
    scen = ds["scen"]
    col = ds["cols"][0]
    # Three statements the table bears out, each of another form.
    pool = _supported(ds)
    kinds = sorted({k for _, _, k in pool})
    y, x, xs = col["desc"], scen["x_desc"], scen["x_short"]
    xmax = _vu(ds["xstrs"][-1], ds["xunit"])
    held = rng.choice(scen["controlled"])
    # A conclusion the trials cannot bear out. "Not" is no clue: the statements above have it as
    # often (in v3.20 the right answer was the only option with one in three questions of four).
    fixed = f"{_cap_first(held)} {_v(held, 'was')} not varied, so the experiment gives no evidence about its effect."
    options = [
        (f"{_cap_first(held)} {_v(held, 'affects')} {y} less than {x} does.", fixed),
        (f"{_cap_first(held)} {_v(held, 'does')} not affect {y}.", fixed),
        (f"{y[0].upper() + y[1:]} would have been different if {held} had been changed.", fixed),
    ]
    if col["shape"] in ("inc", "dec"):
        way = "increase" if col["shape"] == "inc" else "decrease"
        options.append((f"{_cap_first(y)} would {way} without limit at values of {xs} beyond {xmax}.",
                        f"No trials were run beyond {xmax}, so the results cannot show what happens there."))
    if scen.get("cond") and scen["cond"]["var"] not in scen["controlled"]:
        var = scen["cond"]["var"]
        options.append((f"{_cap_first(var)} has as much effect on {y} as {x} has.",
                        f"{_cap_first(var)} was not varied in Experiment 1, so nothing can be concluded about it."))
    text, why = rng.choice(options)
    prompt = rng.choice([
        "Which of the following conclusions is NOT supported by the results of Experiment 1?",
        "Based on Experiment 1 alone, which of the following statements goes beyond what the data can support?",
    ])
    correct = (text, "Correct. " + why)
    distractors = _by_length(rng, text, [(t, f"The results support this. {note}") for t, note, _ in
                                         [rng.choice([p for p in pool if p[2] == k]) for k in kinds]])
    if distractors is None:
        return None
    expl = (f"Three of the statements can be checked against the table and hold. \"{text}\" "
            f"cannot: {why[0].lower() + why[1:]}")
    return _emit(rng, prompt, correct, distractors, subskill="hypothesis_support",
                 explanation=expl, qtype=QT_TABLE, est=85, tags=ED_TAGS + ["conclusion"],
                 stimulus=experiment_table(ds), verify=_spec("unsupported"))


# --------------------------------------------------------------------------- #
# Conflicting viewpoints (authored; see VIEWPOINTS at the end of the file)
# --------------------------------------------------------------------------- #
CV_TAGS = ["science", "conflicting-viewpoints"]
CV_SLOTS = ("claim", "common", "evidence", "new_obs", "difference")
CV_EXTRA_SLOTS = ("assumption", "weaken")   # authored for a subset of pairs
CV_SUBSKILL = {"claim": "scientist_claim", "common": "common_ground",
               "evidence": "supporting_evidence", "new_obs": "new_observation",
               "difference": "main_difference", "assumption": "shared_assumption",
               "weaken": "weakening_finding"}


def _text_complexity(text):
    words = text.split()
    sents = [s for s in text.replace("!", ".").replace("?", ".").split(".") if s.strip()]
    avg_word = sum(len(w) for w in words) / max(1, len(words))
    avg_sent = sum(len(s.split()) for s in sents) / max(1, len(sents))
    return len(text) + 12 * avg_sent + 40 * avg_word


def _pair_complexity(pair):
    return (_text_complexity(pair["text_a"]) + _text_complexity(pair["text_b"])
            + _text_complexity(pair.get("text_c", "")))


def viewpoint_stimulus(pair):
    """paired_passages stimulus; a third scientist rides along in text_b."""
    text_b = "Scientist 2\n" + pair["text_b"]
    if pair.get("text_c"):
        text_b += "\n\nScientist 3\n" + pair["text_c"]
    return {"type": "paired_passages", "title": pair["title"],
            "text": "Scientist 1\n" + pair["text_a"], "text_b": text_b}


def viewpoint_tiers():
    """Pairs sorted simplest-first, split into overlapping easy/medium/hard windows
    so that each tier draws from at least 8 pairs while still ramping."""
    ordered = sorted(VIEWPOINTS, key=_pair_complexity)
    n = len(ordered)
    w = max(8, n - 4)
    return {
        "easy": ordered[:w],
        "medium": ordered[(n - w) // 2:(n - w) // 2 + w],
        "hard": ordered[n - w:],
    }


def _cv_question(rng, difficulty, slot):
    tiers = viewpoint_tiers()
    pool = [p for p in tiers[difficulty] if slot in p["questions"]]
    pair = rng.choice(pool)
    q = pair["questions"][slot]
    prompt, options, ci, rats, expl = q
    order = list(range(len(options)))
    rng.shuffle(order)
    opts = [options[i] for i in order]
    rat = [rats[i] for i in order]
    tags = CV_TAGS + [slot, "pair:" + pair["id"]] + (["three-viewpoints"] if pair.get("text_c") else [])
    return mc(prompt, opts, order.index(ci), rat, subskill=CV_SUBSKILL[slot],
              qtype=QT_PASSAGE, explanation=expl, est=95 if pair.get("text_c") else 90,
              tags=tags, stimulus=viewpoint_stimulus(pair))


def cv_scientist_claim(rng, difficulty):
    return _cv_question(rng, difficulty, "claim")


def cv_common_ground(rng, difficulty):
    return _cv_question(rng, difficulty, "common")


def cv_supporting_evidence(rng, difficulty):
    return _cv_question(rng, difficulty, "evidence")


def cv_new_observation(rng, difficulty):
    return _cv_question(rng, difficulty, "new_obs")


def cv_main_difference(rng, difficulty):
    return _cv_question(rng, difficulty, "difference")


def cv_shared_assumption(rng, difficulty):
    return _cv_question(rng, difficulty, "assumption")


def cv_weakening_finding(rng, difficulty):
    return _cv_question(rng, difficulty, "weaken")


for _fn in (cv_scientist_claim, cv_common_ground, cv_supporting_evidence,
            cv_new_observation, cv_main_difference, cv_shared_assumption, cv_weakening_finding,
            ed_control_purpose, ed_replication_purpose, ed_control_trial):
    _fn.small_space = True


# --------------------------------------------------------------------------- #
# Registry
# --------------------------------------------------------------------------- #
FAMILIES = {
    "data_representation": {
        "easy": [dr_lookup_value, dr_direction, dr_extreme, dr_inverse_lookup, dr_figure_read,
                 dr_unit_convert, dr_graph_shape],
        "medium": [dr_difference, dr_ratio, dr_consistent_statement, dr_condition_compare,
                   dr_count_above, dr_two_condition_count, dr_condition_average],
        "hard": [dr_condition_statement, dr_percent_change, dr_cross_condition_lookup,
                 dr_average, dr_figure_biggest_step, dr_condition_gap_extreme, dr_max_minus_min],
    },
    "trends_extrapolation": {
        "easy": [tr_trend_shape, tr_interpolate_range, tr_beyond_direction, tr_figure_trend,
                 tr_rate_of_change, tr_peak_x],
        "medium": [tr_interpolate_value, tr_x_for_target, tr_doubling, tr_biggest_step,
                   tr_percent_across_table, tr_compare_slopes],
        "hard": [tr_extrapolate_value, tr_crossing, tr_reach_threshold,
                 tr_condition_trend_compare, tr_rate_compare_intervals, tr_extrapolate_crossing],
    },
    "experimental_design": {
        "easy": [ed_independent_variable, ed_dependent_variable, ed_controlled_variable,
                 ed_control_purpose, ed_dependent_unit, ed_control_trial],
        "medium": [ed_experiment_difference, ed_hypothesis_support, ed_replication_purpose,
                   ed_predict_trial, ed_why_range, ed_reliability],
        "hard": [ed_design_change, ed_results_support_claim, ed_which_experiments,
                 ed_predict_between_conditions, ed_procedure_flaw, ed_unsupported_conclusion],
    },
    "conflicting_viewpoints": {
        "easy": [cv_scientist_claim, cv_common_ground, cv_supporting_evidence,
                 cv_new_observation, cv_main_difference, cv_shared_assumption,
                 cv_weakening_finding],
        "medium": [cv_scientist_claim, cv_common_ground, cv_supporting_evidence,
                   cv_new_observation, cv_main_difference, cv_shared_assumption,
                   cv_weakening_finding],
        "hard": [cv_scientist_claim, cv_common_ground, cv_supporting_evidence,
                 cv_new_observation, cv_main_difference, cv_shared_assumption,
                 cv_weakening_finding],
    },
}


# --------------------------------------------------------------------------- #
# Authored viewpoint pairs (original prose). Each question is
# (prompt, [opt0..opt3], correct_index, [rat0..rat3], explanation).
# --------------------------------------------------------------------------- #
VIEWPOINTS = [
    {
        "id": "extinction", "title": "The End of the Dinosaurs",
        "text_a": (
            "An asteroid about 10 km wide struck the Earth 66 million years ago. The impact "
            "threw enormous amounts of dust and sulfur into the air, which blocked sunlight "
            "for months. Plants died, and the animals that depended on them starved. The "
            "clearest evidence is a thin layer of clay found at sites around the world that "
            "is rich in iridium, an element rare in Earth's crust but common in asteroids. "
            "The layer sits exactly at the boundary where dinosaur fossils stop appearing. A "
            "crater of the right age and size has also been identified beneath the coast of "
            "Mexico. Because the layer and the crater are the same age, the impact must have "
            "been the main cause of the extinction."),
        "text_b": (
            "Massive volcanic eruptions in what is now India were the main cause. These "
            "eruptions released lava over an area larger than many countries and continued "
            "for hundreds of thousands of years. They poured carbon dioxide and sulfur gases "
            "into the atmosphere, causing rapid swings in climate and acid rain. Fossil "
            "records show that some groups of animals were already declining before the "
            "boundary layer formed, which an instant impact cannot explain. Iridium can also "
            "be carried up from deep within the Earth by such eruptions. An asteroid may have "
            "struck near the end, but it hit a world whose ecosystems were already collapsing "
            "from volcanic activity."),
        "questions": {
            "claim": (
                "Scientist 1 would most likely agree with which of the following statements?",
                ["The iridium in the boundary clay layer came from an object that reached the Earth from space.",
                 "The iridium in the boundary clay layer was carried up from deep inside the Earth.",
                 "Dinosaur populations declined gradually over hundreds of thousands of years.",
                 "The crater beneath the coast of Mexico formed long after the extinction."],
                0,
                ["Correct. Scientist 1 says iridium is rare in the crust but common in asteroids, pointing to an extraterrestrial source.",
                 "This is Scientist 2's explanation for the iridium, not Scientist 1's.",
                 "Scientist 1 describes a sudden event; gradual decline is Scientist 2's claim.",
                 "Scientist 1 stresses that the crater and the layer are the same age."],
                "Scientist 1 uses the iridium layer as evidence of an asteroid, so the iridium must come from outside the Earth."),
            "common": (
                "Both scientists would most likely agree that:",
                ["a clay layer rich in iridium marks the time of the extinction.",
                 "volcanic gases alone were enough to change the climate.",
                 "the asteroid struck before any groups of animals had begun to decline.",
                 "sunlight was blocked for only a few days after the impact."],
                0,
                ["Correct. Both refer to the iridium-rich boundary layer; they disagree only about where the iridium came from.",
                 "Only Scientist 2 attributes the climate change to volcanic gases.",
                 "Scientist 2 says some groups were already declining before the boundary formed.",
                 "Scientist 1 says sunlight was blocked for months; Scientist 2 does not discuss this."],
                "The existence of the iridium layer at the boundary is accepted by both; its origin is what they dispute."),
            "evidence": (
                "Which of the following findings, if true, would most strongly support Scientist 2's viewpoint?",
                ["Several dinosaur groups become steadily rarer in the rock layers laid down during the 300,000 years before the boundary.",
                 "The crater beneath the coast of Mexico is confirmed by new dating to be exactly 66 million years old.",
                 "Iridium concentrations are highest in boundary samples taken closest to the crater.",
                 "The volcanic lava flows in India turn out to cover a much smaller area than thought."],
                0,
                ["Correct. A gradual decline before the boundary fits prolonged volcanic stress and is hard to explain with a single instant impact.",
                 "A crater of exactly the right age strengthens Scientist 1's impact explanation.",
                 "Iridium concentrated near the crater points to the impact as the iridium source, supporting Scientist 1.",
                 "Smaller eruptions would weaken, not support, the volcanic explanation."],
                "Scientist 2's case rests on ecosystems collapsing before the boundary; evidence of pre-boundary decline supports it directly."),
            "new_obs": (
                "Suppose careful dating showed that the great majority of the lava in India erupted after the iridium layer formed. This finding would most likely:",
                ["weaken Scientist 2's view that volcanic eruptions caused the extinction.",
                 "weaken Scientist 1's view that the impact was the main cause of the extinction.",
                 "support Scientist 2's claim that animals were declining before the boundary formed.",
                 "show that the crater beneath Mexico is older than the iridium layer."],
                0,
                ["Correct. If most eruptions came after the extinction, they could not have been its main cause.",
                 "The timing of the lava says nothing against the impact; if anything it removes a rival explanation.",
                 "Eruptions that came later cannot explain declines that came earlier.",
                 "The finding concerns the lava, not the crater's age."],
                "Scientist 2 needs the eruptions to precede and overlap the extinction; eruptions mostly afterward undercut that."),
            "difference": (
                "The two viewpoints differ mainly on which of the following points?",
                ["Whether the extinction was caused by a sudden event or by a process that lasted hundreds of thousands of years.",
                 "Whether the global climate was seriously disrupted at the time of the extinction.",
                 "Whether the clay layer at the boundary actually contains the element iridium.",
                 "Whether an asteroid struck the Earth at some point near the end of the period."],
                0,
                ["Correct. Scientist 1 describes a sudden impact; Scientist 2 describes eruptions lasting hundreds of thousands of years.",
                 "Both describe climate disruption; they differ on its cause.",
                 "Both accept the iridium layer and differ only on its source.",
                 "Scientist 2 allows that an asteroid may have struck; the dispute is about what mattered most."],
                "The core disagreement is sudden impact versus prolonged volcanism, not the existence of the layer or the climate change."),
            "assumption": (
                "Both scientists assume that:",
                ["the extinction was triggered by a change in the environment rather than by competition among species.",
                 "the iridium in the boundary layer was deposited slowly and gradually over a span of hundreds of thousands of years.",
                 "the crater beneath the coast of Mexico formed before the volcanic eruptions began.",
                 "dinosaurs were already extinct when the boundary clay layer formed."],
                0,
                ["Correct. Both name an environmental catastrophe (impact or eruptions); neither considers biological causes such as competition.",
                 "Scientist 1 treats the layer as the record of a single instant.",
                 "Neither scientist compares the timing of crater and eruptions.",
                 "Both place the extinction at the boundary, not before it."],
                "Each explanation is an environmental catastrophe, taking for granted that something in the physical world killed the dinosaurs."),
            "weaken": (
                "Which of the following findings, if true, would most weaken Scientist 1's viewpoint?",
                ["Dating shows the crater beneath Mexico formed two million years before the iridium layer.",
                 "The iridium-rich clay layer is found at sites on every continent, far from the crater.",
                 "Fossils of plants that depend on sunlight disappear abruptly right at the boundary layer.",
                 "Volcanic rocks in India turn out to contain very little iridium."],
                0,
                ["Correct. An impact two million years too early cannot be the cause of an extinction recorded at the boundary.",
                 "A worldwide layer is Scientist 1's own evidence.",
                 "Abrupt loss of plants fits Scientist 1's blocked-sunlight scenario.",
                 "Little iridium in the lava undermines Scientist 2's alternative source, strengthening Scientist 1."],
                "Scientist 1's argument depends on the crater and the layer being the same age; a mismatch removes the link."),
        },
    },
    {
        "id": "lake", "title": "The Perch of Miller Lake",
        "text_a": (
            "The decline of perch in Miller Lake began soon after the farms upstream "
            "expanded. Fertilizer washed into the lake by rain feeds algae, which bloom "
            "across the surface each summer. When the algae die, bacteria decompose them and "
            "use up the oxygen dissolved in the water. Measurements taken in August show "
            "oxygen levels near the bottom of the lake that are too low for perch eggs and "
            "young fish to survive. Adult perch can move to shallower water, but their young "
            "cannot, so each year fewer fish reach adulthood. Reducing fertilizer runoff "
            "would allow the oxygen to recover and the perch population to rebuild."),
        "text_b": (
            "The perch decline is due to the arrival of the zander, a predatory fish first "
            "recorded in Miller Lake eight years ago, probably released by anglers. Zander "
            "feed heavily on young perch, and their numbers have grown each year while the "
            "perch count has fallen. Low oxygen alone cannot explain the pattern: the lake "
            "had algae blooms for decades before perch began to decline, and nearby lakes "
            "with similar farms and blooms still have healthy perch populations but no "
            "zander. Stomach samples from zander in the lake contain mostly young perch. "
            "Removing zander by netting would allow the perch to recover even if the "
            "fertilizer runoff continued."),
        "questions": {
            "claim": (
                "With which of the following statements would Scientist 2 most likely agree?",
                ["Algae blooms occurred in Miller Lake before the perch decline began.",
                 "Fertilizer runoff is the main reason the perch population has fallen.",
                 "Zander were present in Miller Lake for decades before the perch declined.",
                 "Nearby lakes that contain zander have healthy perch populations."],
                0,
                ["Correct. Scientist 2 states the lake had blooms for decades before the decline, which is why blooms cannot be the cause.",
                 "This is Scientist 1's position; Scientist 2 blames the zander.",
                 "Scientist 2 says zander were first recorded only eight years ago.",
                 "Scientist 2 says the healthy nearby lakes have no zander."],
                "Scientist 2 uses the long history of blooms to argue that blooms do not explain the recent decline."),
            "common": (
                "Scientist 1 and Scientist 2 would both most likely agree that:",
                ["fewer young perch now survive to adulthood in Miller Lake than before the decline began.",
                 "removing zander from the lake would restore the perch population.",
                 "oxygen near the bottom of the lake is too low for young perch to survive.",
                 "the perch decline began before the farms upstream expanded."],
                0,
                ["Correct. Scientist 1 blames low oxygen and Scientist 2 blames predation, but both say young perch are being lost.",
                 "Only Scientist 2 proposes removing zander.",
                 "Only Scientist 1 makes this claim about oxygen.",
                 "Scientist 1 says the decline began soon after the farms expanded; Scientist 2 ties it to the zander's arrival."],
                "The loss of young perch is the shared observation; the two explanations differ on what kills them."),
            "evidence": (
                "Which of the following observations, if confirmed, would provide the strongest support for Scientist 1's explanation?",
                ["Young perch caged near the lake bottom in August die within days, while those caged near the surface survive.",
                 "The number of zander in Miller Lake is found to have doubled over the past two years, while perch counts fell.",
                 "Oxygen levels near the lake bottom in August are found to be the same as they were thirty years ago, before the decline.",
                 "Perch populations in nearby lakes that have farms and blooms but no zander are found to be increasing."],
                0,
                ["Correct. This directly shows that bottom-water conditions kill young perch, the mechanism Scientist 1 proposes.",
                 "Growing zander numbers support Scientist 2's predation explanation.",
                 "Unchanged oxygen levels would undercut the idea that oxygen loss caused a recent decline.",
                 "Healthy perch where zander are absent supports Scientist 2."],
                "Scientist 1's mechanism is suffocation of young perch in low-oxygen bottom water; a cage experiment showing exactly that is the strongest support."),
            "new_obs": (
                "Suppose a nearby lake that has heavy fertilizer runoff, summer algae blooms and a growing number of zander were found to have lost most of its perch. This finding would most likely:",
                ["support both explanations about equally.",
                 "weaken Scientist 1's explanation and support Scientist 2's.",
                 "support Scientist 1's explanation and weaken Scientist 2's.",
                 "weaken both explanations about equally."],
                0,
                ["Correct. That lake has the runoff and blooms that Scientist 1 blames and the zander that Scientist 2 blames, so both predict the loss.",
                 "The zander fit Scientist 2's view, but the runoff and blooms fit Scientist 1's view as well.",
                 "The runoff and blooms fit Scientist 1's view, but the zander fit Scientist 2's view as well.",
                 "Both explanations predict that perch would be lost in such a lake."],
                "To tell the explanations apart, a lake must have blooms without zander, or zander without blooms. This lake has both."),
            "difference": (
                "The central disagreement between the two scientists concerns:",
                ["whether the young perch are being killed by a lack of oxygen in deep water or by a predatory fish.",
                 "whether the number of perch in Miller Lake has actually fallen in recent years.",
                 "whether zander are actually present in the waters of Miller Lake.",
                 "whether algae blooms spread across the surface of the lake each summer."],
                0,
                ["Correct. Each proposes a different cause for the loss of young perch.",
                 "Both accept that the perch population has declined.",
                 "Scientist 1 does not deny the zander's presence; the dispute is about what matters.",
                 "Both acknowledge the summer blooms."],
                "The disagreement is about the cause of the decline, not about whether it is happening."),
            "assumption": (
                "Which of the following is an assumption made by both scientists? Both assume that:",
                ["the decline reflects a real loss of young perch rather than a change in how perch are counted.",
                 "zander were deliberately released into Miller Lake by anglers about eight years ago.",
                 "algae blooms occurred in Miller Lake for decades before the perch population began to decline.",
                 "adult perch cannot move away from low-oxygen water."],
                0,
                ["Correct. Both treat the decline as real and tied to young perch; neither considers a counting artifact.",
                 "Only Scientist 2 makes this claim.",
                 "Only Scientist 2 makes this claim.",
                 "Scientist 1 says adults can move to shallower water."],
                "Both explanations center on the loss of young perch, taking the decline itself as genuine."),
            "weaken": (
                "Which of the following discoveries, if made, would most seriously undermine Scientist 1's explanation?",
                ["Perch eggs and young fish are found only in shallow, well-oxygenated water, never near the bottom.",
                 "Oxygen near the lake bottom in August is too low for most fish species to survive for more than a few hours.",
                 "Fertilizer use on the upstream farms has doubled over the past decade.",
                 "Dead algae are decomposed by bacteria that consume dissolved oxygen."],
                0,
                ["Correct. If young perch never occupy the low-oxygen zone, that zone cannot be what kills them.",
                 "Low bottom oxygen is Scientist 1's own evidence.",
                 "More fertilizer strengthens the runoff story.",
                 "This is the mechanism Scientist 1 describes."],
                "Scientist 1's mechanism requires young perch to be exposed to the low-oxygen water; evidence that they are not breaks it."),
        },
    },
    {
        "id": "atmosphere", "title": "Where an Atmosphere Comes From",
        "text_a": (
            "A rocky planet's atmosphere comes mainly from inside the planet. As the young "
            "planet's interior heated, volcanoes released water vapor, carbon dioxide, and "
            "nitrogen that had been trapped in its rocks. Over millions of years this "
            "outgassing built up a thick atmosphere. The mix of gases in such atmospheres "
            "closely matches the gases released by volcanoes today, and the ratio of certain "
            "forms of argon, called isotopes, points to a source within the planet rather "
            "than from space. Impacts by comets may have added small amounts of water, but "
            "the bulk of the atmosphere came from the planet's own interior."),
        "text_b": (
            "The atmosphere was delivered mostly by comets and icy asteroids that struck the "
            "planet during the first several hundred million years after it formed. The "
            "planet formed too hot to hold onto gases; any early atmosphere would have been "
            "lost to space. Comets contain large amounts of frozen water and other ices, and "
            "the cratering record shows that impacts were extremely frequent during that "
            "early period. The ratio of heavy hydrogen, called deuterium, to ordinary "
            "hydrogen in the planet's water is similar to that measured in some comets. "
            "Volcanoes have released gases since, but they recycle material that impacts "
            "delivered rather than creating a new atmosphere."),
        "questions": {
            "claim": (
                "Which of the following claims is most consistent with Scientist 2's viewpoint?",
                ["Any atmosphere the planet had in its first hot stage, soon after it formed, was lost to space.",
                 "Volcanic gases built most of the atmosphere over millions of years.",
                 "Comets contain very little frozen water.",
                 "The planet's argon isotope ratio points to a source inside the planet."],
                0,
                ["Correct. Scientist 2 says the planet formed too hot to hold gases, so an early atmosphere would have escaped.",
                 "This is Scientist 1's view; Scientist 2 says volcanoes only recycle delivered material.",
                 "Scientist 2 says comets contain large amounts of frozen water.",
                 "The argon argument belongs to Scientist 1."],
                "Scientist 2's reasoning begins with the loss of any original atmosphere, which is why delivery from space is needed."),
            "common": (
                "Despite their disagreement, both scientists would accept that:",
                ["volcanoes have released gases into the planet's atmosphere.",
                 "comets delivered most of the water now found on the planet.",
                 "the planet has never lost any of its gases to space.",
                 "impacts were rare during the planet's first few hundred million years."],
                0,
                ["Correct. Scientist 1 makes volcanoes the main source; Scientist 2 says volcanoes recycle delivered material. Both accept volcanic release.",
                 "Only Scientist 2 credits comets with most of the water.",
                 "Scientist 2 argues the early atmosphere was lost to space.",
                 "Scientist 2 says impacts were extremely frequent early on; Scientist 1 does not dispute this."],
                "Both passages describe volcanoes releasing gases; they differ on whether that gas was original or recycled."),
            "evidence": (
                "Suppose each of the following were discovered. Which one would most strengthen Scientist 1's position?",
                ["The planet's argon isotope ratio differs sharply from the ratio measured in comets.",
                 "The deuterium-to-hydrogen ratio of the planet's water matches that of several comets.",
                 "The cratering record shows impacts were even more frequent early on than previously thought.",
                 "The planet's crust contains almost no trapped water or carbon dioxide."],
                0,
                ["Correct. An argon signature unlike that of comets points away from delivery by comets and toward an internal source.",
                 "A match with comets supports Scientist 2's delivery explanation.",
                 "More frequent impacts strengthen Scientist 2's case.",
                 "Little trapped gas in the rocks would undercut outgassing as a source."],
                "Scientist 1 relies on isotope evidence of an internal source; isotopes that rule out comets strengthen that case."),
            "new_obs": (
                "Suppose a probe measured the deuterium-to-hydrogen ratio of the planet's water and found it very different from that of every comet sampled. This finding would most likely:",
                ["weaken Scientist 2's viewpoint.",
                 "weaken Scientist 1's viewpoint.",
                 "support Scientist 2's viewpoint.",
                 "support both viewpoints equally."],
                0,
                ["Correct. Scientist 2 cites the similarity of the planet's water to comet water; a mismatch removes that support.",
                 "Scientist 1 does not rely on hydrogen isotopes, so a mismatch with comets does not hurt that view.",
                 "A mismatch with comets argues against comets as the water source.",
                 "The finding bears on Scientist 2's evidence, not Scientist 1's."],
                "Scientist 2's argument uses the comet-like deuterium ratio; a clearly different ratio weakens it."),
            "difference": (
                "The two viewpoints differ mainly about:",
                ["whether the atmosphere came mainly from inside the planet or from space.",
                 "whether the planet has ever had active volcanoes releasing gases.",
                 "whether the atmosphere contains water vapor and carbon dioxide.",
                 "whether impacts by comets and asteroids occurred early in the planet's history."],
                0,
                ["Correct. Outgassing from inside versus delivery by impacts is the central dispute.",
                 "Both passages mention volcanoes.",
                 "Both passages treat water as part of the atmosphere.",
                 "Scientist 1 allows that comet impacts occurred; the dispute is about how much they contributed."],
                "Both accept volcanoes and impacts; they disagree about which supplied most of the atmosphere."),
        },
    },
    {
        "id": "bridge", "title": "The Swaying Footbridge",
        "text_a": (
            "The bridge swayed from side to side on its opening day because of the people "
            "walking on it. When a crowd walks across a flexible bridge, small sideways "
            "movements make people adjust their steps to keep their balance. Many walkers end "
            "up stepping in time with the sway, and their combined footsteps push the bridge "
            "at exactly the frequency at which it naturally rocks. The more the bridge moves, "
            "the more people fall into step, so the motion grows. The sway appeared only when "
            "the crowd was large and stopped within minutes when the crowd was cleared, and "
            "no sway has been measured on windy days when the bridge was empty."),
        "text_b": (
            "The sway was caused by wind. As wind flows past the bridge deck and cables, it "
            "sheds swirling eddies alternately from each side, producing a push that switches "
            "direction at a regular rate. If that rate matches a natural frequency of the "
            "bridge, the structure rocks in resonance. The opening day was breezy, and the "
            "deck's flat shape is well suited to shedding eddies. Pedestrians certainly felt "
            "the motion and reacted to it, but their steps were a response to the sway, not "
            "its cause. Adding fins to the deck to break up the eddies, rather than limiting "
            "the crowd, is the correct fix."),
        "questions": {
            "claim": (
                "Scientist 1 would most likely agree with which of the following statements?",
                ["The bridge's motion grew because walkers synchronized their steps with it.",
                 "The sway would occur on a windy day even with no one on the bridge.",
                 "Adding fins to the bridge deck would be the correct way to eliminate the sway.",
                 "The crowd's footsteps were a response to the sway rather than its cause."],
                0,
                ["Correct. Scientist 1 describes a feedback loop in which walkers fall into step with the motion and amplify it.",
                 "Scientist 1 notes that no sway has been measured on windy days when the bridge was empty.",
                 "Fins are Scientist 2's proposed fix for wind-driven motion.",
                 "This is Scientist 2's view of the footsteps."],
                "Scientist 1's explanation is that synchronized footsteps drive and amplify the sway."),
            "common": (
                "Both scientists would most likely agree that:",
                ["the bridge rocked at one of its natural frequencies.",
                 "the size of the crowd on the bridge had no effect on the sway.",
                 "the sway was strongest at times when the bridge was empty.",
                 "pedestrians caused the bridge to begin rocking in the first place."],
                0,
                ["Correct. Scientist 1 says footsteps matched the bridge's natural frequency; Scientist 2 describes resonance at a natural frequency.",
                 "Scientist 1 says the sway appeared only with a large crowd.",
                 "Neither scientist claims this; Scientist 1 says the opposite.",
                 "Scientist 2 says the pedestrians responded to the sway rather than causing it."],
                "Resonance at a natural frequency appears in both explanations; they differ on what supplied the push."),
            "evidence": (
                "Which of the following findings, if true, would most strongly support Scientist 2's viewpoint?",
                ["Wind-tunnel tests on a model of the bridge show that its deck sheds eddies at the bridge's natural frequency in a light breeze.",
                 "Sensors show the sway grew only when more than 150 people were on the bridge at the same time, regardless of wind.",
                 "Video recordings show many of the walkers stepping in time with the sway of the deck.",
                 "The sway stopped within a minute of the bridge being cleared of all pedestrians."],
                0,
                ["Correct. This directly confirms the mechanism Scientist 2 proposes: eddies at the resonant frequency.",
                 "Dependence on crowd size supports the pedestrian explanation.",
                 "Both scientists expect walkers to step in time with the motion, so this does not favor Scientist 2.",
                 "Motion that stops when people leave points to the crowd as the cause."],
                "Scientist 2 needs eddies at the right frequency; a wind-tunnel confirmation of that is the most direct support."),
            "new_obs": (
                "Suppose sensors showed the bridge swaying just as strongly on windless nights when it was closed and empty. This observation would most likely:",
                ["support Scientist 1's viewpoint and weaken Scientist 2's.",
                 "support Scientist 2's viewpoint and weaken Scientist 1's.",
                 "support both viewpoints about equally.",
                 "weaken both viewpoints to the same degree."],
                3,
                ["With no one on the bridge, Scientist 1's cause is missing too.",
                 "With no wind, Scientist 2's cause is missing too.",
                 "Neither walkers nor wind were present, so neither viewpoint explains the sway.",
                 "Correct. The bridge swayed without walkers and without wind, so neither proposed cause was needed."],
                "Each viewpoint needs its own cause to be present. Here both causes were absent and the sway appeared all the same."),
            "difference": (
                "The scientists disagree mainly about:",
                ["whether the walkers' synchronized steps caused the sway or merely responded to it.",
                 "whether the bridge actually swayed from side to side on its opening day.",
                 "whether the bridge has a natural frequency at which it tends to rock back and forth.",
                 "whether people on the bridge adjusted their steps as the deck moved beneath them."],
                0,
                ["Correct. Scientist 1 says the steps drove the motion; Scientist 2 says they were a reaction to it.",
                 "Both accept that the sway occurred.",
                 "Both invoke the bridge's natural frequency.",
                 "Both agree that walkers reacted to the motion."],
                "Both accept the sway, the natural frequency and the walkers' reaction; they disagree on cause versus response."),
            "assumption": (
                "The arguments of both scientists depend on the assumption that:",
                ["the sway was driven by a repeating push matching the bridge's natural frequency.",
                 "the bridge was poorly built and structurally unsafe.",
                 "the crowd on opening day was unusually large.",
                 "wind speeds on the bridge's opening day were higher than on any other day that year."],
                0,
                ["Correct. Scientist 1's footsteps and Scientist 2's eddies both work by resonance; neither considers a one-time push or a structural failure.",
                 "Neither scientist claims the bridge was unsafe.",
                 "Only Scientist 1 discusses the crowd's size.",
                 "Scientist 2 says only that the day was breezy."],
                "Both explanations are resonance explanations; they differ about the source of the rhythmic force."),
            "weaken": (
                "Scientist 1's viewpoint would be most weakened by which of the following findings?",
                ["Sensors show the sway reached full strength before any pedestrian had stepped onto the deck.",
                 "Video shows the walkers widening their stance and stepping in time with the motion of the deck.",
                 "The sway stopped shortly after the bridge was closed to pedestrians.",
                 "The sway was never observed on days when fewer than fifty people were on the bridge at one time."],
                0,
                ["Correct. Motion that begins before anyone is on the bridge cannot be caused by walkers.",
                 "Synchronized stepping is consistent with Scientist 1.",
                 "Stopping when cleared supports Scientist 1.",
                 "Dependence on crowd size supports Scientist 1."],
                "Scientist 1's cause is the crowd; sway before the crowd arrived contradicts it."),
        },
    },
    {
        "id": "pebbles", "title": "The Pebble Layer",
        "text_a": (
            "The pebble layer exposed in the quarry wall was laid down by a fast-flowing "
            "river. The pebbles are well rounded, which happens when stones tumble against "
            "each other in moving water over long distances. They are sorted by size, with "
            "coarse pebbles at the bottom grading up to sand, exactly what a river deposits "
            "as its current slows. Many pebbles lie tilted in the same direction, the way a "
            "current stacks flat stones against the flow. The layer is also lens-shaped, "
            "thick in the middle and thinning to the sides, which matches the shape of a "
            "river channel cut into the older rock beneath it."),
        "text_b": (
            "The layer was deposited by a glacier and the meltwater streams that flowed from "
            "it. Beneath the pebbles is a bed of unsorted material containing clay, sand, and "
            "boulders mixed together, a mixture that only ice can carry and drop in one "
            "place. Several of the larger stones have flat faces with parallel scratches, "
            "which form when stones are dragged along beneath moving ice. The pebbles above "
            "could have been rounded in meltwater streams at the glacier's edge, where "
            "sorting and tilting also occur over short distances. The region's climate "
            "records show it was cold enough for ice at the time, while river deposits need "
            "no such conditions."),
        "questions": {
            "claim": (
                "With which of the following statements would Scientist 2 most likely agree?",
                ["Flat-faced stones with parallel scratches indicate transport beneath moving ice.",
                 "Pebbles become well rounded only after long-distance transport in a river.",
                 "The unsorted bed beneath the pebbles was deposited by a slow-moving river.",
                 "The climate at the time the layer formed was far too warm for any glacier to exist."],
                0,
                ["Correct. Scientist 2 cites the scratched, flat-faced stones as evidence of dragging beneath ice.",
                 "Scientist 2 says pebbles can be rounded in meltwater streams over short distances.",
                 "Scientist 2 says only ice can deposit such an unsorted mixture.",
                 "Scientist 2 says climate records show it was cold enough for ice."],
                "The scratched stones are one of Scientist 2's key pieces of evidence for ice."),
            "common": (
                "Scientist 1 and Scientist 2 would both most likely agree that:",
                ["the pebbles were rounded by moving water.",
                 "the layer beneath the pebbles is sorted by size.",
                 "ice was present in the region when the layer formed.",
                 "the pebbles were tilted by the movement of a glacier."],
                0,
                ["Correct. Scientist 1 cites a river; Scientist 2 cites meltwater streams. Both involve rounding by water.",
                 "Scientist 2 describes the lower bed as unsorted; Scientist 1 does not discuss it.",
                 "Only Scientist 2 argues for ice.",
                 "Scientist 2 attributes tilting to meltwater streams, and Scientist 1 to a river current."],
                "Rounding by water is common ground; the type of water flow is the disagreement."),
            "evidence": (
                "Which of the following observations, if confirmed, would provide the strongest support for Scientist 1's explanation?",
                ["Shells of clams that live only in warm rivers are found among the pebbles, from the bottom of the layer to the top.",
                 "The scratches on the large stones are found to be parallel to one another on every face.",
                 "The clay beneath the pebbles contains pollen from plants that grow only in cold climates.",
                 "Most of the pebbles turn out to be angular and sharp-edged rather than well rounded."],
                0,
                ["Correct. The clams show that a river ran here, as Scientist 1 says, at a time too warm for the ice that Scientist 2 needs.",
                 "Parallel scratches are Scientist 2's evidence for dragging beneath ice.",
                 "Cold-climate pollen supports the glacial setting Scientist 2 describes.",
                 "Angular pebbles would argue against the long tumbling that Scientist 1 describes."],
                "Meltwater from a glacier can also round, sort and tilt pebbles, so look for something that only a river without ice explains: animals of a warm river."),
            "new_obs": (
                "Suppose the scratches on the large stones were found to run in many different directions, and laboratory tests showed that similar scratches form when stones grind together in a strong river current. This finding would most likely:",
                ["weaken Scientist 2's viewpoint.",
                 "weaken Scientist 1's viewpoint.",
                 "support Scientist 2's viewpoint.",
                 "support both viewpoints equally."],
                0,
                ["Correct. The scratches would no longer point specifically to ice, removing a key piece of Scientist 2's evidence.",
                 "Scratches explainable by river action are consistent with Scientist 1's view.",
                 "The finding undercuts rather than supports the ice interpretation.",
                 "The finding favors the river explanation."],
                "Scientist 2 uses the scratches as a sign of ice; if rivers produce them too, that evidence loses its force."),
            "difference": (
                "Which of the following best describes the main point on which the scientists disagree? They disagree about:",
                ["whether ice played any role in depositing the layer.",
                 "whether the pebbles in the layer have been rounded at all.",
                 "whether the pebbles in the layer are sorted by size from bottom to top.",
                 "whether moving water played any part in shaping the pebbles."],
                0,
                ["Correct. Scientist 1 needs only a river; Scientist 2 requires a glacier and its meltwater.",
                 "Both agree the pebbles are rounded.",
                 "Both agree the pebbles show sorting.",
                 "Both agree water rounded the pebbles."],
                "Rounding, sorting, and water are accepted by both; the role of ice is the dispute."),
        },
    },
    {
        "id": "bees", "title": "How Bees Find Their Way",
        "text_a": (
            "Honeybees find their way home using the sun. A forager keeps track of the angle "
            "between its flight path and the sun, and it can read the pattern of polarized "
            "light in the sky even when the sun itself is hidden by clouds. Bees kept in the "
            "dark for several hours and then released still set off in the right direction, "
            "although the sun has moved, so they must know the time of day and allow for it. "
            "On fully overcast days with no polarized light, foragers often fail to return. "
            "Bees are also known to communicate the direction of food relative to the sun, "
            "which would be pointless unless the sun were their compass."),
        "text_b": (
            "Bees rely mainly on Earth's magnetic field. Bees contain tiny grains of "
            "magnetite, an iron mineral that responds to magnetic fields, in their abdomens. "
            "In experiments, bees trained to find sugar water in one direction lost the "
            "ability when a small magnet was attached to them, and hives placed between "
            "strong electrical coils that disturbed the field produced disorganized combs. "
            "The sun is useful, but it moves across the sky and disappears at night and on "
            "cloudy days, so a fixed magnetic reference is needed. Bees that return home on "
            "overcast days are using the field, not the sky."),
        "questions": {
            "claim": (
                "Which of the following claims is most consistent with Scientist 1's viewpoint?",
                ["Bees can detect the direction of polarized light in the sky.",
                 "Magnetite grains in the abdomen guide bees back to the hive.",
                 "Bees navigate just as well in complete darkness as in daylight.",
                 "A fixed magnetic reference is needed because the sun moves."],
                0,
                ["Correct. Scientist 1 says bees read the pattern of polarized light even when the sun is hidden.",
                 "Magnetite is part of Scientist 2's explanation.",
                 "Scientist 1 says bees steer by the sun or the light of the sky, and often fail to return on overcast days.",
                 "This is Scientist 2's argument."],
                "Polarized-light detection is central to Scientist 1's sun-compass view."),
            "common": (
                "Despite their disagreement, both scientists would accept that:",
                ["there are times when a flying bee cannot see the sun, such as on a cloudy day.",
                 "bees cannot navigate on overcast days.",
                 "attaching a magnet to a bee changes the direction it flies.",
                 "bees use polarized light when the sun is hidden by clouds."],
                0,
                ["Correct. Scientist 1 mentions the sun being hidden by clouds; Scientist 2 says it disappears at night and on cloudy days.",
                 "Scientist 2 says bees do return on overcast days; Scientist 1 says they often fail.",
                 "Only Scientist 2 cites the magnet experiment.",
                 "Only Scientist 1 claims polarized-light navigation."],
                "Both acknowledge the sun is sometimes hidden; they disagree on what bees do about it."),
            "evidence": (
                "Suppose each of the following were discovered. Which one would most strengthen Scientist 2's position?",
                ["Bees trained in a windowless room still orient correctly after the only lamp is moved.",
                 "Bees whose inner clock has been set three hours late fly off at the wrong angle to the sun.",
                 "Foragers frequently fail to return to the hive on days that are fully overcast.",
                 "Bees fly directly home whenever the polarization pattern of the sky is visible."],
                0,
                ["Correct. Orientation that does not depend on the light source implies a non-visual cue such as the magnetic field.",
                 "This is Scientist 1's evidence for steering by a remembered sun position.",
                 "Failures without sky cues support the sun-compass view.",
                 "Reliance on polarization supports Scientist 1."],
                "Scientist 2 needs evidence that bees orient without sky cues; orientation unaffected by moving the lamp provides it."),
            "new_obs": (
                "Suppose researchers removed all magnetite from a group of bees and found that, on sunny days, these bees returned to the hive from unfamiliar locations just as well as untreated bees. This finding would most likely:",
                ["support Scientist 1's viewpoint.",
                 "support Scientist 2's viewpoint.",
                 "weaken Scientist 1's viewpoint.",
                 "weaken both viewpoints equally."],
                0,
                ["Correct. Scientist 1 says bees steer by the sun, so losing the magnetite should not matter on a sunny day, and it did not.",
                 "Scientist 2 says the magnetite grains guide the bees, and would expect the treated bees to get lost.",
                 "Finding the way on a sunny day without magnetite is what Scientist 1 predicts.",
                 "The finding goes against only one of the two, Scientist 2."],
                "Scientist 2 makes magnetite the sensor that matters most; bees that find their way without it, in sunlight, fit Scientist 1's sun compass."),
            "difference": (
                "The central disagreement between the two scientists concerns:",
                ["whether bees' main directional cue comes from the sky or from the magnetic field.",
                 "whether bees are able to find their way back to the hive from unfamiliar, distant places.",
                 "whether bees' bodies contain grains of the magnetic mineral magnetite.",
                 "whether the sun changes its position in the sky over the course of a day."],
                0,
                ["Correct. Sun and polarized light versus the magnetic field is the central dispute.",
                 "Both accept that bees navigate home successfully.",
                 "Scientist 1 does not dispute the presence of magnetite, only its importance.",
                 "Both accept that the sun moves; Scientist 1 says that bees allow for it."],
                "The disagreement is about the main cue, not about whether bees navigate or whether magnetite exists."),
            "assumption": (
                "Both scientists assume that:",
                ["bees rely on a sensed external cue rather than on memorized landmarks.",
                 "bees are unable to find their way home on cloudy days.",
                 "the direction of the magnetic field at the hive changes from one day to the next.",
                 "bees can see the sun through thick clouds."],
                0,
                ["Correct. Sun and sky for Scientist 1, the magnetic field for Scientist 2; neither considers that bees might rely on remembered landmarks.",
                 "The scientists disagree about overcast days.",
                 "Scientist 2 calls the field a fixed reference.",
                 "Scientist 1 says bees use polarized light when the sun is hidden."],
                "Both explanations involve a directional cue the bee senses; landmarks are not considered by either."),
            "weaken": (
                "Which of the following findings, if true, would most weaken Scientist 1's viewpoint?",
                ["Bees whose view of the sky is blocked by a cap return home as reliably as bees with a clear view.",
                 "Bees whose inner clock has been set three hours late fly off at the wrong angle to the sun.",
                 "Bees communicate the direction of food relative to the sun.",
                 "Bees often fail to return on days with no polarized light in the sky."],
                0,
                ["Correct. If blocking the sky does not impair homing, the sky cannot be the main cue.",
                 "This is Scientist 1's own evidence.",
                 "This is Scientist 1's own evidence.",
                 "This is Scientist 1's own evidence."],
                "Scientist 1's view requires the sky; normal navigation without it undermines the view."),
        },
    },
    {
        "id": "heat_island", "title": "The Warm City",
        "text_a": (
            "The city center is about 4°C warmer at night than the surrounding farmland "
            "because of what the city is made of. Asphalt, brick, and concrete absorb "
            "sunlight during the day and store the heat, releasing it slowly after sunset. "
            "These surfaces are also dark, so they reflect less sunlight than fields and "
            "forests do. Vegetation cools the air as water evaporates from leaves, but the "
            "city has replaced most plants with pavement. The temperature difference is "
            "largest on clear, calm summer nights, when stored heat is released most "
            "effectively, and smallest in winter, when the sun is weak. Painting roofs white "
            "and planting trees would reduce the difference."),
        "text_b": (
            "The warmth comes mainly from the energy people use. Every engine, air "
            "conditioner, furnace, and light releases heat into the city's air. In the dense "
            "center, this waste heat per square kilometer can rival the energy delivered by "
            "sunlight. The nighttime difference is large because the city keeps releasing "
            "heat after the sun sets, while the countryside does not. The difference also "
            "grows on weekdays, when traffic and business activity are heaviest, and shrinks "
            "on holidays, something that building materials alone cannot explain. Reducing "
            "energy use and improving the efficiency of vehicles and buildings would do more "
            "than changing roof colors."),
        "questions": {
            "claim": (
                "Scientist 1 would most likely agree with which of the following statements?",
                ["Replacing some of the pavement with trees and other plants would lower nighttime temperatures in the city.",
                 "The temperature difference is greater on holidays than it is on busy weekdays.",
                 "Waste heat from vehicles and buildings is the main reason the city is warm at night.",
                 "The temperature difference is largest in winter, when heating systems run."],
                0,
                ["Correct. Scientist 1 says vegetation cools the air and recommends planting trees.",
                 "Scientist 2 says the difference shrinks on holidays; Scientist 1 does not discuss it.",
                 "This is Scientist 2's explanation.",
                 "Scientist 1 says the difference is smallest in winter."],
                "Scientist 1 attributes the warmth to materials and the loss of vegetation, so adding vegetation should help."),
            "common": (
                "Both scientists would most likely agree that:",
                ["the city center is warmer than the countryside at night.",
                 "the extra warmth comes from sunlight stored in building materials.",
                 "weekday traffic is what drives the temperature difference.",
                 "painting roofs white would be the most effective remedy."],
                0,
                ["Correct. Both passages set out to explain the same nighttime temperature difference.",
                 "Only Scientist 1 makes stored sunlight the cause.",
                 "Only Scientist 2 cites weekday traffic.",
                 "Scientist 2 explicitly says roof color changes would do less than reducing energy use."],
                "The observation being explained, a warmer city at night, is shared; the cause is disputed."),
            "evidence": (
                "Which of the following findings, if true, would most strongly support Scientist 2's viewpoint?",
                ["The nighttime temperature difference became much smaller during a week-long power outage that closed offices and shops.",
                 "The temperature difference is largest on clear, calm summer nights and smallest in winter.",
                 "Dark roofs are measured to be hotter than light-colored roofs at sunset.",
                 "Tree-lined streets are cooler at night than streets without trees."],
                0,
                ["Correct. Less energy use with the same buildings leading to a smaller difference points to waste heat as the cause.",
                 "This pattern is what Scientist 1 predicts from stored sunlight.",
                 "Hot dark roofs support the materials explanation.",
                 "Cooling by trees supports Scientist 1's emphasis on vegetation."],
                "Scientist 2's claim is that energy use drives the warmth; a drop in warmth when energy use drops supports it."),
            "new_obs": (
                "Suppose a city center was repaved and roofed in pale materials in the same year that most of its offices and traffic moved away, and the nighttime temperature difference then fell by half. This finding would most likely:",
                ["support Scientist 1's viewpoint and weaken Scientist 2's.",
                 "support Scientist 2's viewpoint and weaken Scientist 1's.",
                 "support both viewpoints about equally.",
                 "weaken both viewpoints to the same degree."],
                2,
                ["The pale materials fit Scientist 1's view, but energy use fell as well, as Scientist 2 would require.",
                 "The drop in energy use fits Scientist 2's view, but the surfaces changed as well, as Scientist 1 would require.",
                 "Correct. Both proposed causes were reduced in the same year, so both viewpoints predict a smaller difference.",
                 "Both viewpoints predict what was seen, so neither is weakened."],
                "Stored sunlight and waste heat were both cut at once. The drop agrees with either view and cannot show which cause matters more."),
            "difference": (
                "The two viewpoints differ mainly about:",
                ["whether the extra warmth comes from stored sunlight or from energy use.",
                 "whether the city center is actually warmer than the surrounding countryside.",
                 "whether the temperature difference is larger at night than it is during the day.",
                 "whether the city center contains more pavement than the countryside around it."],
                0,
                ["Correct. Stored solar heat versus waste heat is the central disagreement.",
                 "Both accept the temperature difference.",
                 "Both discuss the nighttime difference without disputing it.",
                 "Neither disputes that the city is paved."],
                "The source of the heat is the dispute; the warmth itself is agreed."),
        },
    },
    {
        "id": "moon", "title": "The Origin of the Moon",
        "text_a": (
            "The Moon formed when a body about the size of Mars collided with the young "
            "Earth. The collision blasted molten rock from Earth's outer layers into orbit, "
            "where it quickly gathered into the Moon. This explains why the Moon's rocks "
            "match Earth's in the ratios of oxygen isotopes, which differ from one body to "
            "another in the solar system. It also explains why the Moon has a very small "
            "iron core: the impact stripped mostly rocky material from the outside of the "
            "Earth, leaving Earth's iron core behind. The Moon's rocks are also unusually "
            "dry, as expected if they were once heated enough to drive off their water."),
        "text_b": (
            "The Moon formed elsewhere in the solar system and was captured by Earth's "
            "gravity as it passed nearby. Capture explains why the Moon is so large compared "
            "with Earth; the impact scenario should have left a much smaller moon or none at "
            "all, as computer models of similar collisions often show. The matching oxygen "
            "isotopes could result from the Moon forming in the same region of the solar "
            "system as Earth, from the same raw material. A capture would have left the Moon "
            "in a tilted orbit, and the Moon's orbit is indeed tilted relative to Earth's "
            "equator. The small core could simply reflect the Moon's original composition."),
        "questions": {
            "claim": (
                "With which of the following statements would Scientist 1 most likely agree?",
                ["The Moon is made mostly of material that once belonged to Earth's outer layers.",
                 "The Moon formed far from Earth and was captured by Earth's gravity later on.",
                 "The matching oxygen isotopes are a coincidence of where the Moon formed.",
                 "The Moon's small core simply reflects the composition it had when it formed elsewhere."],
                0,
                ["Correct. Scientist 1 says the collision blasted rock from Earth's outer layers into orbit to form the Moon.",
                 "This is Scientist 2's capture view.",
                 "Scientist 2 offers this explanation; Scientist 1 attributes the match to a shared origin in the impact.",
                 "Scientist 1 explains the small core as a result of the impact stripping Earth's rocky exterior."],
                "Scientist 1's model builds the Moon out of Earth's outer material."),
            "common": (
                "Scientist 1 and Scientist 2 would both most likely agree that:",
                ["the ratios of oxygen isotopes in the Moon's rocks are similar to the ratios in Earth's rocks.",
                 "the Moon has an iron core as large, relative to its size, as Earth's.",
                 "the Moon formed from debris produced by a collision.",
                 "the Moon's orbit is not tilted relative to Earth's equator."],
                0,
                ["Correct. Both accept the isotope match and offer different explanations for it.",
                 "Both describe the Moon's core as small.",
                 "Only Scientist 1 proposes a collision.",
                 "Scientist 2 states the orbit is tilted; Scientist 1 does not dispute this."],
                "The isotope similarity is a shared fact; each scientist explains it differently."),
            "evidence": (
                "Which of the following observations, if confirmed, would provide the strongest support for Scientist 2's explanation?",
                ["Computer models show that captured bodies tend to end up in tilted orbits like the Moon's.",
                 "The Moon's rocks are found to contain almost no water, even deep below the surface.",
                 "Rocks from deep inside the Moon match the composition of Earth's mantle.",
                 "Models show that a Mars-sized impact can place enough material in orbit to form a Moon-sized body."],
                0,
                ["Correct. This links the observed tilted orbit specifically to capture, strengthening Scientist 2's argument.",
                 "Dry rocks fit Scientist 1's heated-debris explanation.",
                 "A match with Earth's mantle supports formation from Earth material.",
                 "This removes Scientist 2's objection that an impact could not make a large moon."],
                "Scientist 2 cites the tilted orbit as a sign of capture; models confirming that connection support the view."),
            "new_obs": (
                "Suppose precise measurements showed that other bodies that formed in the same region of the solar system as Earth have oxygen isotope ratios clearly different from Earth's. This finding would most likely:",
                ["weaken Scientist 2's viewpoint.",
                 "weaken Scientist 1's viewpoint.",
                 "support Scientist 2's viewpoint.",
                 "support both viewpoints equally."],
                0,
                ["Correct. Scientist 2 explains the isotope match by shared raw material in the same region; if neighbors differ, that explanation fails.",
                 "Scientist 1 explains the match by the Moon being made of Earth material, which the finding does not challenge.",
                 "The finding removes Scientist 2's explanation for the match.",
                 "The finding favors the impact explanation."],
                "Scientist 2's account of the isotope match depends on same-region bodies sharing ratios; the finding contradicts that."),
            "difference": (
                "The scientists disagree mainly about:",
                ["whether the Moon was built from Earth material or captured from elsewhere.",
                 "whether the Moon's iron core is small compared with the cores of other rocky bodies.",
                 "whether the Moon currently orbits the Earth in a tilted orbit.",
                 "whether the Earth itself has a large core made of iron."],
                0,
                ["Correct. Formation from Earth debris versus capture of a separate body is the central dispute.",
                 "Both describe a small core.",
                 "Scientist 2 points to the tilt as evidence, and Scientist 1 does not dispute it.",
                 "Both passages take Earth's iron core for granted."],
                "The disagreement is about origin, not about the Moon's present features."),
        },
    },
    {
        "id": "ice_ages", "title": "What Drives the Ice Ages",
        "text_a": (
            "Ice ages are driven by slow, regular changes in Earth's orbit and tilt. Over "
            "tens of thousands of years, the shape of Earth's orbit, the tilt of its axis, "
            "and the direction the axis points all shift in predictable cycles. These cycles "
            "change how much summer sunlight reaches the far northern lands. When northern "
            "summers are cool, winter snow does not fully melt, ice sheets grow, and their "
            "bright surfaces reflect still more sunlight. Records from deep-sea sediments "
            "show that the timing of past ice ages matches the periods of the orbital "
            "cycles. The cycles are the pacemaker; everything else follows."),
        "text_b": (
            "Orbital cycles are too weak to produce ice ages on their own. The change in "
            "sunlight they cause is small, and it is spread across the year. The real driver "
            "is carbon dioxide. Air bubbles trapped in ancient ice show that carbon dioxide "
            "levels fell during every ice age and rose during every warm period, and carbon "
            "dioxide is far better than orbital changes at shifting the whole planet's "
            "temperature. The gas moves between the oceans and the atmosphere as ocean "
            "circulation changes, which can be triggered by many things. Orbital cycles may "
            "set the timing, but carbon dioxide does the work of cooling the globe."),
        "questions": {
            "claim": (
                "Which of the following claims is most consistent with Scientist 2's viewpoint?",
                ["Carbon dioxide levels were lower during ice ages than during warm periods.",
                 "Orbital changes alone are strong enough to cool the entire planet.",
                 "Deep-sea sediments show no link between ice ages and orbital cycles.",
                 "Carbon dioxide levels stayed essentially constant across ice ages and warm periods."],
                0,
                ["Correct. Scientist 2 cites ice-core bubbles showing carbon dioxide fell during every ice age.",
                 "Scientist 2 says orbital changes are too weak on their own.",
                 "Scientist 2 allows that orbital cycles may set the timing; the sediment evidence is not denied.",
                 "Scientist 2 says the levels rose and fell with the climate."],
                "The fall of carbon dioxide during ice ages is Scientist 2's central evidence."),
            "common": (
                "Despite their disagreement, both scientists would accept that:",
                ["orbital cycles are related to the timing of ice ages.",
                 "carbon dioxide is the main cause of the cooling during ice ages.",
                 "the changes in sunlight caused by orbital cycles are large.",
                 "ice sheets reflect less sunlight than open ground does."],
                0,
                ["Correct. Scientist 1 calls the cycles the pacemaker; Scientist 2 concedes they may set the timing.",
                 "Only Scientist 2 makes carbon dioxide the cause.",
                 "Scientist 2 says the sunlight changes are small.",
                 "Scientist 1 says ice sheets reflect more sunlight; Scientist 2 does not dispute this."],
                "Timing by orbital cycles is accepted by both; what actually does the cooling is disputed."),
            "evidence": (
                "Suppose each of the following were discovered. Which one would most strengthen Scientist 1's position?",
                ["Ice ages are found to begin only at minima of northern summer sunlight, whatever the carbon dioxide level.",
                 "Ice-core records show carbon dioxide levels beginning to fall well before global temperatures start to fall.",
                 "Ocean circulation is found to change sharply just before each ice age.",
                 "Climate models show that small changes in sunlight cannot, by themselves, grow large ice sheets."],
                0,
                ["Correct. Ice ages tied to sunlight minima independent of carbon dioxide make the orbital cycles the controlling factor.",
                 "Carbon dioxide falling first supports Scientist 2's view that it drives the cooling.",
                 "Circulation changes releasing or absorbing carbon dioxide fit Scientist 2's account.",
                 "This is Scientist 2's objection to the orbital explanation."],
                "Scientist 1 claims sunlight changes control ice ages; a finding that ice ages track sunlight minima regardless of carbon dioxide supports that."),
            "new_obs": (
                "Suppose ice-core data showed that during the past several ice ages, carbon dioxide levels began to fall only after the ice sheets had already started growing. This finding would most likely:",
                ["weaken Scientist 2's claim that carbon dioxide drives the cooling.",
                 "weaken Scientist 1's claim that orbital cycles are the pacemaker.",
                 "support Scientist 2's claim that carbon dioxide drives the cooling.",
                 "have no bearing on either viewpoint."],
                0,
                ["Correct. A cause should precede its effect; carbon dioxide falling after the ice grows suggests it responded to the cooling rather than driving it.",
                 "Ice growing before carbon dioxide falls is consistent with orbital cycles starting the process.",
                 "The order of events argues against carbon dioxide as the initial driver.",
                 "The timing of cause and effect bears directly on which factor drives the change."],
                "If carbon dioxide drops only after ice sheets grow, it is hard to credit it as the driver of that growth."),
            "difference": (
                "Which of the following best describes the main point on which the scientists disagree? They disagree about:",
                ["whether orbital cycles or carbon dioxide does most of the cooling during an ice age.",
                 "whether ice ages have actually occurred repeatedly in Earth's past.",
                 "whether carbon dioxide levels in the atmosphere changed between ice ages and warm periods.",
                 "whether Earth's orbit and the tilt of its axis change over time."],
                0,
                ["Correct. Each scientist names a different main cause of the cooling.",
                 "Both accept that ice ages occurred.",
                 "Scientist 1 does not dispute the carbon dioxide record, only its role.",
                 "Both accept the orbital cycles; Scientist 2 questions only their strength."],
                "The passages dispute the main cause of cooling, not the existence of ice ages or orbital cycles."),
        },
    },
    {
        "id": "migration", "title": "Why Songbirds Fly at Night",
        "text_a": (
            "Most small songbirds migrate at night because darkness protects them from "
            "predators. Hawks and falcons hunt by sight during the day, and a small bird "
            "crossing open country in daylight is an easy target. At night the hunters are "
            "roosting. Night flight also lets birds use the daylight hours to feed and "
            "rebuild the fat they burn in flight. Birds that migrate in flocks during the "
            "day, such as swallows, are fast fliers that can feed on insects while moving, "
            "so they can afford the risk. The timing of migration therefore reflects a "
            "trade-off between safety from predators and the need to eat."),
        "text_b": (
            "Small birds migrate at night because of the physical conditions of the night "
            "sky. Night air is cooler and calmer, so a flying bird loses heat more easily "
            "and does not overheat during hours of hard flapping. Cool air also slows the "
            "loss of water from a bird's breath, which matters on long flights with nowhere "
            "to drink. The atmosphere is usually less turbulent after sunset, which lowers "
            "the energy cost of flight. Songbirds also navigate using the stars, a cue "
            "available only at night. Predators influence where birds stop to rest, but the "
            "decision to fly after dark is set by the demands of the flight itself."),
        "questions": {
            "claim": (
                "Scientist 1 would most likely agree with which of the following statements?",
                ["Migrating in daylight would expose small songbirds to hunting hawks.",
                 "Cooler night air keeps songbirds from overheating during long flights.",
                 "Songbirds find their way mainly by the positions of the stars in the night sky.",
                 "Swallows migrate at night in order to avoid being hunted by hawks and falcons."],
                0,
                ["Correct. Scientist 1 says daytime predators make a small bird in open country an easy target.",
                 "Overheating is part of Scientist 2's explanation.",
                 "Star navigation is cited by Scientist 2.",
                 "Scientist 1 says swallows migrate by day and can afford the risk."],
                "Predator avoidance is Scientist 1's central reason for night migration."),
            "common": (
                "Both scientists would most likely agree that:",
                ["long migratory flights place heavy demands on a small bird's body.",
                 "predators have no influence at all on the behavior of migrating songbirds.",
                 "the night sky provides songbirds with navigational cues.",
                 "the atmosphere is more turbulent at night than during the day."],
                0,
                ["Correct. Scientist 1 mentions fat burned in flight; Scientist 2 describes hours of hard flapping and water loss.",
                 "Scientist 2 says predators influence where birds rest; Scientist 1 makes them central.",
                 "Only Scientist 2 mentions navigation by stars.",
                 "Scientist 2 says the night atmosphere is less turbulent."],
                "Both treat migration as physically demanding; they differ on what sets its timing."),
            "evidence": (
                "Which of the following findings, if true, would most strongly support Scientist 2's viewpoint?",
                ["In a wind tunnel, songbirds flying in cool night air lose less water per hour than in warm daytime air.",
                 "Hawk attacks on migrating songbirds are found to be rare after dark and common by day.",
                 "Migrating songbirds are observed to spend most of the daylight hours feeding in order to rebuild their fat.",
                 "Swallows are observed feeding on flying insects while migrating during the daytime, in flocks."],
                0,
                ["Correct. This directly supports the claim that cooler night air reduces water loss during flight.",
                 "Rare attacks at night support the predator-avoidance explanation.",
                 "Daytime feeding fits Scientist 1's account of the trade-off.",
                 "This is Scientist 1's explanation for why swallows can fly by day."],
                "Scientist 2's reasoning rests on the physical advantages of night flight; measured water savings are direct support."),
            "new_obs": (
                "Suppose hawks were found to stay on their perches on cool, cloudy days, and small songbirds were found to migrate by daylight on just those days. This finding would most likely:",
                ["support Scientist 1's viewpoint and weaken Scientist 2's.",
                 "support Scientist 2's viewpoint and weaken Scientist 1's.",
                 "support both viewpoints about equally.",
                 "weaken both viewpoints to the same degree."],
                2,
                ["Hawks were not hunting, as Scientist 1 would expect, but the air was also cool, which is Scientist 2's reason to fly.",
                 "The air was cool, as Scientist 2 would expect, but there were also no hunting hawks, which is Scientist 1's reason to fly.",
                 "Correct. On those days the danger and the heat are both gone, so each explanation predicts the daylight flights.",
                 "Each scientist can explain the finding, so neither viewpoint is weakened."],
                "Two things changed at once, the hawks and the temperature. Each scientist predicts the result from one of them, so the finding cannot tell the two views apart."),
            "difference": (
                "The central disagreement between the two scientists concerns:",
                ["whether night flight is chosen mainly to avoid predators or because of flight conditions.",
                 "whether most small songbirds actually migrate during the night rather than during the day.",
                 "whether hawks and falcons hunt mainly by sight during the daytime hours.",
                 "whether small birds burn their stored fat during long migratory flights."],
                0,
                ["Correct. Predator avoidance versus flight conditions is the central dispute.",
                 "Both accept that small songbirds migrate at night.",
                 "Scientist 2 does not dispute daytime hunting by predators.",
                 "Both treat migration as energetically costly."],
                "The passages agree on the behavior and disagree on its main cause."),
        },
    },
    {
        "id": "frogs", "title": "The Vanishing Frogs",
        "text_a": (
            "Frog populations in mountain streams across the region have crashed because of "
            "a fungus that infects amphibian skin. Frogs breathe and take in water partly "
            "through their skin, and the infection disrupts this exchange until the heart "
            "fails. The fungus has been found on dead frogs at every site where populations "
            "collapsed, and healthy populations remain only where the fungus is absent. "
            "Declines have spread from valley to valley in a wave, the way a contagious "
            "disease spreads, and have hit protected parks with clean water as hard as "
            "farmland. Frogs raised in captivity and exposed to the fungus die within weeks."),
        "text_b": (
            "The declines are the result of pesticides carried by wind and rain from farms "
            "into the mountains. Pesticide residues have been measured in stream water, in "
            "frog tissue, and even in snow at high elevations. These chemicals weaken the "
            "frogs' immune systems, which is why a fungus that frogs have lived with for a "
            "long time now kills them. The fungus is found on many healthy frogs in regions "
            "with little agriculture, so its presence alone does not cause collapse. "
            "Declines are also most severe at sites downwind of major farming areas. "
            "Reducing pesticide drift would let the frogs resist the fungus as they once did."),
        "questions": {
            "claim": (
                "With which of the following statements would Scientist 2 most likely agree?",
                ["The fungus kills frogs mainly because their immune defenses have been weakened.",
                 "The fungus is absent from every frog population that is still healthy.",
                 "Pesticides are unable to reach streams that lie inside protected parks.",
                 "Frogs exposed to the fungus in captivity always die within a few weeks of exposure."],
                0,
                ["Correct. Scientist 2 says pesticides weaken immunity, allowing a long-familiar fungus to become lethal.",
                 "Scientist 2 says the fungus is found on many healthy frogs.",
                 "Scientist 2 says pesticides travel by wind and rain, even into high-elevation snow.",
                 "This is Scientist 1's evidence, which Scientist 2 does not endorse."],
                "Weakened immunity is the heart of Scientist 2's explanation."),
            "common": (
                "Scientist 1 and Scientist 2 would both most likely agree that:",
                ["the fungus is involved in the deaths of frogs at the collapsed sites.",
                 "pesticide residues are present in the tissues of frogs from the collapsed sites.",
                 "the declines have spread from valley to valley in a wave.",
                 "healthy frog populations exist only where the fungus is absent."],
                0,
                ["Correct. Scientist 1 blames the fungus directly; Scientist 2 says the fungus kills frogs weakened by pesticides.",
                 "Only Scientist 2 cites pesticide residues.",
                 "Only Scientist 1 describes the wave-like spread.",
                 "Scientist 2 says many healthy frogs carry the fungus."],
                "Both accept that the fungus kills frogs; they differ on whether it does so alone."),
            "evidence": (
                "Which of the following observations, if confirmed, would provide the strongest support for Scientist 1's explanation?",
                ["Captive frogs that were raised in clean water and never exposed to pesticides die when infected with the fungus.",
                 "Pesticide residues are detected in snow collected at high elevations in the mountains.",
                 "Frogs at sites downwind of farms decline faster than frogs upwind.",
                 "The fungus is found on healthy frogs in remote regions with no farming."],
                0,
                ["Correct. Death without any pesticide exposure shows the fungus can kill on its own, as Scientist 1 claims.",
                 "Residues in snow support Scientist 2's claim that pesticides reach the mountains.",
                 "A downwind pattern supports the pesticide explanation.",
                 "Healthy carriers are Scientist 2's evidence that the fungus alone is not enough."],
                "Scientist 1 claims the fungus alone is lethal; deaths of frogs with no pesticide exposure demonstrate exactly that."),
            "new_obs": (
                "Suppose frogs at sites with no detectable pesticide residue were found to collapse at the same rate as frogs at heavily contaminated sites once the fungus arrived. This finding would most likely:",
                ["support Scientist 1's viewpoint.",
                 "support Scientist 2's viewpoint.",
                 "weaken Scientist 1's viewpoint.",
                 "weaken both viewpoints equally."],
                0,
                ["Correct. Scientist 1 says the fungus kills by itself, so the collapse should not depend on pesticides, and it did not.",
                 "Scientist 2 says pesticides make the fungus deadly, and would expect the clean sites to do better.",
                 "Collapse wherever the fungus arrives is what Scientist 1 predicts.",
                 "The finding goes against only one of the two, Scientist 2."],
                "Ask what each view predicts for clean sites. Scientist 1 predicts the same collapse there; Scientist 2 predicts a milder one."),
            "difference": (
                "The two viewpoints differ mainly about:",
                ["whether the fungus by itself is enough to cause the collapses, or kills only frogs already weakened by pesticides.",
                 "whether frog populations in the region's mountain streams have actually declined.",
                 "whether the fungus infects the skin of frogs and disrupts breathing.",
                 "whether there are farms in the region that use pesticides."],
                0,
                ["Correct. Scientist 1 says the fungus alone is sufficient; Scientist 2 says pesticides are required to make it lethal.",
                 "Both accept the declines.",
                 "Neither disputes that the fungus infects frog skin.",
                 "Both passages mention farmland in the region."],
                "The dispute is about whether the fungus needs help from pesticides, not about the fungus or the decline."),
        },
    },
    {
        "id": "leaves", "title": "The Colors of Autumn",
        "text_a": (
            "The red and yellow colors of autumn leaves serve no purpose. "
            "Throughout summer a leaf is packed with green chlorophyll, which hides yellow "
            "and orange pigments that are present all along and help capture light. As days "
            "shorten, the tree stops repairing chlorophyll and breaks it down to recover its "
            "nitrogen, and the green fades. The yellow pigments remain and finally show. Red "
            "appears when sugars, trapped in the leaf once the tree seals off the leaf stem, "
            "turn into red pigments. The display is a side effect of recycling, and the red "
            "of a leaf does nothing for the tree."),
        "text_b": (
            "Red autumn leaves are produced on purpose. The red pigments, called "
            "anthocyanins, are not present in summer; the leaf makes them fresh in autumn, "
            "using energy and sugar at a time when the tree is shutting down. Making them "
            "would be wasteful unless they did something useful. Anthocyanins absorb excess "
            "light and protect the leaf's cells while the tree pulls valuable nutrients out "
            "of the leaf before it drops. Leaves on the sunny side of a tree turn redder "
            "than shaded leaves, and trees growing in poor soil, which need to recover "
            "nutrients most, produce the reddest leaves. Yellow pigments may be unmasked, but "
            "red is manufactured."),
        "questions": {
            "claim": (
                "Which of the following claims is most consistent with Scientist 2's viewpoint?",
                ["Red pigments are newly made in the leaf during autumn.",
                 "Red pigments are present in leaves all summer but hidden by chlorophyll.",
                 "The red color of autumn leaves provides no benefit to the tree.",
                 "Shaded leaves turn redder than leaves on the sunny side of a tree."],
                0,
                ["Correct. Scientist 2 says anthocyanins are absent in summer and made fresh in autumn.",
                 "Scientist 2 explicitly denies that red pigments are present in summer.",
                 "Scientist 2 argues the red pigments protect cells during nutrient recovery.",
                 "Scientist 2 says sunny-side leaves turn redder."],
                "Fresh production of anthocyanins in autumn is Scientist 2's core claim."),
            "common": (
                "Despite their disagreement, both scientists would accept that:",
                ["yellow pigments are already present in green leaves during the summer.",
                 "red pigments protect the cells of a leaf from excess light.",
                 "the red color of a leaf does nothing for the tree.",
                 "trees that grow in poor soil turn redder than other trees."],
                0,
                ["Correct. Scientist 1 says yellow pigments are present all along; Scientist 2 concedes that yellow may be unmasked.",
                 "Only Scientist 2 makes this claim.",
                 "This is Scientist 1's view; Scientist 2 argues that red is useful.",
                 "Only Scientist 2 cites the soil."],
                "Both allow that yellow is unmasked; the dispute is over red."),
            "evidence": (
                "Suppose each of the following were discovered. Which one would most strengthen Scientist 2's position?",
                ["Shaded autumn leaves give back fewer nutrients to the tree than sunlit, red leaves do.",
                 "Yellow pigments are detected in green leaves throughout the summer growing season.",
                 "The breakdown of chlorophyll releases nitrogen that the tree stores for the following spring.",
                 "Red pigment appears in a leaf only after the tree has sealed off the leaf's stem."],
                0,
                ["Correct. A link between red, sunlit leaves and better nutrient recovery supports the protective role Scientist 2 proposes.",
                 "Both scientists accept that yellow pigments are present in summer.",
                 "Nitrogen recovery from chlorophyll is part of Scientist 1's account.",
                 "Scientist 1 ties red color to sugars trapped after the stem is sealed, so this fits Scientist 1."],
                "Scientist 2 claims red pigments protect nutrient recovery; evidence that sunlit red leaves yield more nutrients supports that."),
            "new_obs": (
                "Suppose maples bred so that their leaves cannot make red pigment were found to recover just as much nitrogen from their leaves, in full sun, as ordinary maples do. This finding would most likely:",
                ["support Scientist 1's viewpoint.",
                 "support Scientist 2's viewpoint.",
                 "weaken Scientist 1's viewpoint.",
                 "weaken both viewpoints equally."],
                0,
                ["Correct. Scientist 1 says red does nothing for the tree, and here its absence made no difference.",
                 "Scientist 2 predicts that leaves without red pigment would give back less.",
                 "The maples without red did as well as the others, which is what Scientist 1 predicts.",
                 "The two views predict different results, and this one goes against only Scientist 2."],
                "Take away the thing that is said to be useful and see whether anything is lost. Nothing was, which fits Scientist 1 and goes against Scientist 2."),
            "difference": (
                "The scientists disagree mainly about:",
                ["whether the red of autumn leaves is useful to the tree or only a side effect.",
                 "whether chlorophyll is the pigment that makes leaves green in summer.",
                 "whether the leaves of trees change color as autumn arrives.",
                 "whether yellow pigments exist in leaves during the summer."],
                0,
                ["Correct. Scientist 1 calls the red a side effect of recycling; Scientist 2 says it is made to protect the leaf.",
                 "Neither disputes the color of chlorophyll.",
                 "Both accept that leaves change color.",
                 "Both accept that yellow pigments are present in summer."],
                "Yellow is common ground; what the red is for is the disagreement."),
        },
    },
    {
        "id": "sinkhole", "title": "The Collapse at Carver Road",
        "text_a": (
            "The sudden hole that opened beneath Carver Road formed because rainwater "
            "slowly dissolved the limestone beneath the surface. Limestone is made of a "
            "mineral that dissolves in slightly acidic water, and rain becomes acidic as it "
            "absorbs carbon dioxide from the air and soil. Over thousands of years, water "
            "seeping down through cracks widened them into a cavern. The roof of the cavern "
            "thinned until it could no longer hold up the road. Caves and springs are common "
            "in the surrounding countryside, and the hole has sheer walls of solid limestone, "
            "exactly as expected when a cavern roof gives way."),
        "text_b": (
            "The hole formed because a leaking water main washed away the soil beneath the "
            "road. The main, installed sixty years ago, runs directly under the collapse and "
            "was found to be cracked. Escaping water carried fine soil particles into a "
            "nearby storm drain, leaving a growing void just below the pavement. Limestone "
            "caverns take thousands of years to form, but the road showed no sign of "
            "sinking until two months before the collapse, soon after water pressure in the "
            "main was raised. The hole's walls are mostly loose soil, and the solid rock "
            "lies several meters deeper. Repairing the main is the key to preventing another "
            "collapse."),
        "questions": {
            "claim": (
                "Scientist 1 would most likely agree with which of the following statements?",
                ["The cavern beneath the road took thousands of years to form.",
                 "The leaking water main is the main reason the road collapsed.",
                 "The hole's walls consist mostly of loose soil.",
                 "The road showed signs of sinking only after the water pressure was raised."],
                0,
                ["Correct. Scientist 1 describes limestone dissolving over thousands of years.",
                 "The water main is Scientist 2's explanation.",
                 "Scientist 1 says the walls are solid limestone.",
                 "This observation is cited by Scientist 2."],
                "Slow dissolving of limestone over thousands of years is the basis of Scientist 1's view."),
            "common": (
                "Both scientists would most likely agree that:",
                ["material beneath the road was removed before the collapse occurred.",
                 "the collapse was caused by rainwater that had become slightly acidic.",
                 "the water main under the road is cracked.",
                 "the hole's walls are made of solid limestone."],
                0,
                ["Correct. Scientist 1 describes dissolved limestone and Scientist 2 describes washed-away soil, but both describe a void forming first.",
                 "Only Scientist 1 cites acidic rainwater.",
                 "Only Scientist 2 reports the cracked main.",
                 "Scientist 2 says the walls are mostly loose soil."],
                "Both views involve a void forming beneath the pavement; they differ on how it formed."),
            "evidence": (
                "Which of the following findings, if true, would most strongly support Scientist 2's viewpoint?",
                ["Soil matching that beneath the road began appearing in the storm drain two months before the collapse.",
                 "The groundwater beneath the area is found to be slightly acidic, as is typical for regions underlain by limestone.",
                 "Several large caverns are discovered in the limestone a few kilometers from the road.",
                 "The water main beneath the road was found to have been shut off for the entire past year."],
                0,
                ["Correct. Soil from under the road appearing in the drain just before the collapse directly shows the washing-away Scientist 2 proposes.",
                 "Acidic groundwater supports the limestone-dissolving explanation.",
                 "Caverns nearby fit Scientist 1's view of the region.",
                 "A shut-off main could not have leaked, which weakens Scientist 2."],
                "Scientist 2 needs evidence that soil was washed into the drain recently; matching sediment with the right timing provides it."),
            "new_obs": (
                "Suppose drilling showed that the limestone beneath the road is solid, with no cavities, down to a depth of 30 meters. This finding would most likely:",
                ["weaken Scientist 1's viewpoint.",
                 "weaken Scientist 2's viewpoint.",
                 "support Scientist 1's viewpoint.",
                 "support both viewpoints equally."],
                0,
                ["Correct. Scientist 1's explanation requires a cavern in the limestone; solid rock with no cavities contradicts it.",
                 "Scientist 2 places the void in the soil above the rock, so solid rock below is consistent with that view.",
                 "The finding removes the cavern Scientist 1 relies on.",
                 "The finding favors the soil-washout explanation."],
                "No cavern in the limestone means no collapsing cavern roof, which is what Scientist 1 proposes."),
            "difference": (
                "Which of the following best describes the main point on which the scientists disagree? They disagree about:",
                ["whether the void beneath the road formed slowly in rock or quickly in soil.",
                 "whether a hole actually opened beneath the surface of Carver Road.",
                 "whether limestone can be dissolved by slightly acidic water over long periods.",
                 "whether a water main runs beneath the road at the site of the collapse."],
                0,
                ["Correct. Slow dissolving of limestone versus rapid washing of soil is the central dispute.",
                 "Both accept that the collapse occurred.",
                 "Scientist 2 does not dispute the chemistry, only its relevance here.",
                 "Scientist 1 does not deny the main exists; the dispute is about its role."],
                "The disagreement concerns the process and timescale that created the void."),
        },
    },
    # ---- second batch of viewpoint pairs (v2.1 bank growth) ----------------
    {
        "id": "coral", "title": "The Bleaching Reef",
        "text_a": (
            "The reef bleached because the water became too warm. Corals live with tiny "
            "algae inside their tissues that supply most of their food and give them their "
            "color. When water temperature stays more than about one degree above the "
            "summer maximum for several weeks, the partnership breaks down: the coral "
            "expels the algae and turns white. Satellite records show that the sea surface "
            "over the reef was unusually warm for six weeks before the bleaching, and the "
            "most heavily bleached patches were in shallow water, where the water warmed "
            "most. Reefs far from any town or farm bleached in the same weeks, which only a "
            "regional cause such as temperature can explain."),
        "text_b": (
            "The main cause was runoff from the land. Heavy rains in the months before the "
            "bleaching carried soil, fertilizer, and sewage from the coast onto the reef. "
            "Sediment clouds the water and settles on the corals, smothering them, while "
            "nutrients feed seaweeds that overgrow the coral and bacteria that attack its "
            "tissue. Water samples near the river mouth showed nutrient levels several "
            "times higher than normal, and bleaching was most severe on the parts of the "
            "reef closest to the river. Warm water can stress corals, but these corals had "
            "survived warmer summers before. The difference this year was the condition of "
            "the water, not its temperature alone."),
        "questions": {
            "claim": (
                "With which of the following statements would Scientist 1 most likely agree?",
                ["Corals turn white when they lose the algae living in their tissues.",
                 "Nutrients carried by rivers are the main threat to the reef's corals.",
                 "Bleaching was most severe on the parts of the reef nearest the river mouth.",
                 "The reef's corals had survived warmer summers than this one before."],
                0,
                ["Correct. Scientist 1 explains bleaching as the coral expelling its algae.",
                 "River nutrients are Scientist 2's explanation.",
                 "This pattern is cited by Scientist 2.",
                 "Scientist 2 makes this point to argue against temperature."],
                "The mechanism of expelling algae is the core of Scientist 1's explanation."),
            "common": (
                "Both scientists would most likely agree that:",
                ["conditions in the water around the reef changed before the bleaching.",
                 "the most heavily bleached corals were those in the shallowest water.",
                 "reefs far from any town bleached during the same weeks as this reef.",
                 "the amount of sediment reaching the reef had no effect on the corals' health."],
                0,
                ["Correct. Scientist 1 cites warming; Scientist 2 cites runoff. Both describe changed water conditions before the event.",
                 "Only Scientist 1 mentions shallow water.",
                 "Only Scientist 1 cites distant reefs.",
                 "Scientist 2 says sediment smothers corals; Scientist 1 does not deny it."],
                "Each scientist describes a change in the water before the bleaching; they differ on which change mattered."),
            "evidence": (
                "Which of the following findings, if true, would most strongly support Scientist 2's viewpoint?",
                ["Corals on a nearby reef that received the same warm water, but no runoff from any river, remained healthy all summer.",
                 "Bleaching on the reef began at exactly the moment the water temperature passed the summer maximum.",
                 "Corals in the shallowest water were the first to turn white.",
                 "Satellite images show the warm water covered the entire region."],
                0,
                ["Correct. Same warmth without runoff and no bleaching points to runoff as the decisive factor.",
                 "Timing tied to temperature supports Scientist 1.",
                 "Shallow water warms most, which fits Scientist 1's view.",
                 "A region-wide warm spell is Scientist 1's evidence."],
                "Scientist 2 needs to show that runoff, not warmth, made the difference; a warm but runoff-free healthy reef does that."),
            "new_obs": (
                "Suppose divers found that the parts of the reef in deep, cool water near the river mouth bleached as badly as the shallow parts. This finding would most likely:",
                ["support Scientist 2's viewpoint and weaken Scientist 1's.",
                 "support Scientist 1's viewpoint and weaken Scientist 2's.",
                 "support both viewpoints about equally.",
                 "weaken both viewpoints to the same degree."],
                0,
                ["Correct. Severe bleaching in cool water close to the river fits runoff, not temperature.",
                 "Cool water bleaching badly contradicts the temperature explanation.",
                 "The finding contradicts Scientist 1's prediction.",
                 "The finding is consistent with Scientist 2's prediction."],
                "Cool water removes the temperature cause, while nearness to the river supplies Scientist 2's cause."),
            "difference": (
                "The two viewpoints differ mainly about:",
                ["whether temperature or water quality was the decisive cause.",
                 "whether corals depend on algae that live inside their tissues.",
                 "whether the reef actually bleached during the summer in question.",
                 "whether heavy rains fell on the coast in the months before the bleaching."],
                0,
                ["Correct. Warm water versus runoff is the central dispute.",
                 "Neither scientist disputes the coral-algae partnership.",
                 "Both accept that the bleaching occurred.",
                 "Scientist 1 does not dispute the rains, only their importance."],
                "The disagreement is about the decisive cause, not about the event or the biology."),
            "assumption": (
                "Which of the following is an assumption made by both scientists? Both assume that:",
                ["the bleaching was caused by the reef's environment rather than by a disease of the corals.",
                 "the water over the reef was warmer during the bleaching year than in any previous summer on record.",
                 "sediment from the river reached every part of the reef.",
                 "the corals will not recover once they have bleached."],
                0,
                ["Correct. Each explanation names an environmental change; neither considers an internal disease of the coral.",
                 "Scientist 2 says the corals had survived warmer summers.",
                 "Only Scientist 2 discusses sediment, and only near the river.",
                 "Neither scientist discusses recovery."],
                "Both explanations look outside the coral for the cause, taking for granted that an environmental change is responsible."),
            "weaken": (
                "Which of the following discoveries, if made, would most seriously undermine Scientist 1's explanation?",
                ["Records show the water over the reef never exceeded the summer maximum during the bleaching year.",
                 "Water samples taken near the river mouth contain nutrient levels several times higher than normal.",
                 "Reefs far from the coast bleached during the same weeks.",
                 "Shallow corals bleached more severely than deeper corals."],
                0,
                ["Correct. Without the prolonged warmth, Scientist 1's cause is absent.",
                 "Nutrient levels concern Scientist 2's view and do not undercut the temperature claim.",
                 "Distant reefs bleaching is Scientist 1's own evidence.",
                 "Shallow water warming most fits Scientist 1's view."],
                "Scientist 1's explanation requires water staying above the summer maximum; records showing it never did remove that cause."),
        },
    },
    {
        "id": "monarch", "title": "The Missing Monarchs",
        "text_a": (
            "Monarch butterflies have declined because the plants their caterpillars eat "
            "are disappearing. Monarch caterpillars feed only on milkweed, which once grew "
            "between rows of corn and soybeans across the continent. Since farms began "
            "planting crops that tolerate weed killers, milkweed has been sprayed out of "
            "millions of hectares of farmland. Surveys show milkweed on farmland has fallen "
            "by more than half, and the decline in monarchs tracks the loss closely. Fewer "
            "plants mean fewer eggs laid and fewer caterpillars surviving to migrate. "
            "Restoring milkweed along roadsides and field edges is the most direct way to "
            "rebuild the population."),
        "text_b": (
            "The decline is driven by what happens in winter. Nearly the entire population "
            "spends the cold months clustered in a few mountain forests, where dense fir "
            "trees shelter them from frost and rain. Illegal logging has thinned those "
            "forests, and butterflies in thinned stands freeze during winter storms at "
            "several times the rate of those in intact forest. Counts of the winter "
            "colonies show the sharpest drops in years with storms following logging. Even "
            "with plenty of milkweed, a population that loses most of its adults each "
            "winter cannot recover. Protecting the winter forests must come first."),
        "text_c": (
            "Neither milkweed loss nor logging explains the full pattern. Monarch numbers "
            "fell fastest in regions where milkweed was still common, and some years with "
            "mild winters still produced small spring populations. The missing factor is "
            "insecticide. Seeds coated with long-lasting insecticides are now planted on "
            "most cornfields, and the chemicals spread into nearby milkweed. Caterpillars "
            "that eat treated milkweed grow slowly and die at higher rates, and adults "
            "exposed to the chemicals lay fewer eggs. The decline began within a few years "
            "of the coated seeds coming into wide use, which neither of the other "
            "explanations accounts for."),
        "questions": {
            "claim": (
                "Scientist 3 would most likely agree with which of the following statements?",
                ["Monarch numbers have fallen fastest in regions where milkweed, the caterpillars' food, was still common.",
                 "Thinned winter forests are the main reason the population has declined.",
                 "Restoring milkweed along roadsides is the most direct way to rebuild the population.",
                 "Mild winters always produce large spring populations of monarchs."],
                0,
                ["Correct. Scientist 3 cites declines where milkweed was still common as evidence against Scientist 1.",
                 "Logging is Scientist 2's explanation.",
                 "This is Scientist 1's recommendation.",
                 "Scientist 3 notes that some mild winters still produced small populations."],
                "Scientist 3 uses declines in milkweed-rich regions to argue that something else is responsible."),
            "common": (
                "All three scientists would most likely agree that:",
                ["the monarch population has fallen in recent years.",
                 "milkweed loss on farmland is the main cause of the decline.",
                 "insecticides carried into milkweed harm monarch caterpillars.",
                 "winter storms in thinned forests kill most adult monarchs."],
                0,
                ["Correct. All three set out to explain the same decline.",
                 "Only Scientist 1 makes milkweed the main cause.",
                 "Only Scientist 3 cites insecticides.",
                 "Only Scientist 2 emphasizes winter storms."],
                "The decline itself is the shared starting point; its cause is disputed."),
            "evidence": (
                "Which of the following findings, if true, would most strongly support Scientist 2's viewpoint?",
                ["Winter colonies in intact forest patches survived a severe storm that killed most butterflies in thinned patches nearby.",
                 "Milkweed counts on farmland fell by more than half over the same years as the monarch decline.",
                 "Caterpillars raised on milkweed collected from treated fields died at twice the rate of those raised on untreated plants.",
                 "Regions with abundant milkweed saw monarch declines as steep as regions with little milkweed."],
                0,
                ["Correct. Survival that depends on forest condition during a storm is exactly Scientist 2's mechanism.",
                 "This supports Scientist 1's milkweed explanation.",
                 "This supports Scientist 3's insecticide explanation.",
                 "This is Scientist 3's argument against Scientist 1."],
                "Scientist 2's claim is that forest thinning raises winter mortality; a storm that kills butterflies only in thinned patches demonstrates it."),
            "new_obs": (
                "Suppose that, after milkweed was replanted widely across farmland, more monarchs than before reached the winter forests in autumn, but no more than before left them in spring. This finding would most likely:",
                ["weaken Scientist 1's viewpoint and support Scientist 2's.",
                 "weaken Scientist 2's viewpoint and support Scientist 1's.",
                 "support all three viewpoints about equally.",
                 "weaken Scientist 3's viewpoint only."],
                0,
                ["Correct. The extra milkweed did raise the numbers that arrived, but the winter took away the gain, as Scientist 2 says it would.",
                 "More milkweed did not bring more monarchs back in spring, the opposite of what Scientist 1 predicts, and the loss came in winter.",
                 "Scientist 1 predicts a recovery, and there was none by spring.",
                 "The finding shows where the extra butterflies were lost, in the winter forests; that bears on Scientists 1 and 2."],
                "Follow the butterflies through the year. The gain from new milkweed lasted until they reached the winter forests and was lost there, which is the stage that Scientist 2 blames."),
            "difference": (
                "Scientist 1 and Scientist 3 disagree mainly about:",
                ["whether the quantity of milkweed or the chemicals in it limits the population.",
                 "whether monarch caterpillars feed on milkweed.",
                 "whether coated seeds are planted on most cornfields.",
                 "whether monarch butterflies migrate each autumn to the same few mountain forests."],
                0,
                ["Correct. Scientist 1 blames the quantity of milkweed; Scientist 3 blames insecticide contamination of the milkweed that remains.",
                 "Both accept that caterpillars eat milkweed.",
                 "Scientist 1 does not dispute how seeds are planted.",
                 "Neither disputes the migration."],
                "Both tie the decline to milkweed in some way; the dispute is quantity versus contamination."),
            "assumption": (
                "Which of the following is an assumption shared by all three scientists?",
                ["The decline has a cause that people are responsible for and could act on to help the population recover.",
                 "The monarch population was larger in the past mainly because winters were colder then.",
                 "Milkweed on farmland is free of insecticide residue.",
                 "Logging of the winter forests has had no effect on the butterflies."],
                0,
                ["Correct. Each scientist proposes a human-caused factor and a remedy, taking for granted that the decline is reversible.",
                 "No scientist claims colder winters helped the population.",
                 "Scientist 3 argues the opposite.",
                 "Scientist 2 argues the opposite; the others do not deny an effect."],
                "All three name a human activity as the cause and imply that changing it would help, which assumes the decline can be reversed."),
            "weaken": (
                "Scientist 1's viewpoint would be most weakened by which of the following findings?",
                ["Egg counts per milkweed plant rose as milkweed grew scarcer, so total egg numbers stayed about the same.",
                 "Milkweed has disappeared from most of the farmland where it once grew.",
                 "Winter colonies suffered their heaviest losses in the years when storms followed logging of the forests.",
                 "Insecticide residues have been detected in milkweed near treated fields."],
                0,
                ["Correct. If total egg numbers held steady despite less milkweed, milkweed loss cannot explain fewer caterpillars.",
                 "This is Scientist 1's own evidence.",
                 "This supports Scientist 2 but does not directly contradict milkweed loss as a factor.",
                 "This supports Scientist 3 but does not show milkweed quantity is irrelevant."],
                "Scientist 1's argument runs from fewer plants to fewer eggs; steady total egg numbers break that chain."),
        },
    },
    {
        "id": "city", "title": "Why the City Was Abandoned",
        "text_a": (
            "The ancient city was abandoned because of a long drought. Layers of lake "
            "sediment from the region show a sharp drop in rainfall lasting more than a "
            "century, beginning just before the city's population began to fall. The city "
            "depended on reservoirs filled by seasonal rains, and excavations show the "
            "reservoirs were enlarged twice late in the city's history, a sign that water "
            "was becoming scarce. Tree-ring records from the surrounding hills confirm "
            "several decades of poor growth in the same period. Without reliable water, "
            "crops failed, and the people left for river valleys where farming remained "
            "possible."),
        "text_b": (
            "The city was undone by its own irrigation. For centuries farmers watered their "
            "fields from canals, and in a hot climate much of that water evaporated, "
            "leaving behind the salts it carried. Soil samples from the old fields contain "
            "salt levels far too high for wheat, the city's main crop, and pollen records "
            "show a late shift toward barley, which tolerates salt better. Written tablets "
            "from the final decades record shrinking harvests on fields that still received "
            "water. A drought may have added to the strain, but the fields were already "
            "failing from salt before the dry period, and no amount of rain would have "
            "washed it away quickly."),
        "questions": {
            "claim": (
                "Which of the following claims is most consistent with Scientist 2's viewpoint?",
                ["The city's farmers switched to barley because their fields had become salty.",
                 "The city's reservoirs were enlarged because rainfall had become unreliable.",
                 "Tree rings show several decades of poor growth during the city's final period.",
                 "The city's fields failed only after the long drought began."],
                0,
                ["Correct. Scientist 2 cites the pollen shift to salt-tolerant barley as evidence of salinization.",
                 "The reservoirs are Scientist 1's evidence.",
                 "Tree rings are Scientist 1's evidence.",
                 "Scientist 2 says the fields were failing before the dry period."],
                "The shift to barley is Scientist 2's evidence that salt, not water shortage, was ruining the fields."),
            "common": (
                "Scientist 1 and Scientist 2 would both most likely agree that:",
                ["the city's food supply declined before the city was abandoned.",
                 "rainfall in the region dropped sharply for more than a century.",
                 "salt accumulated in the fields because of irrigation.",
                 "the people of the city moved to river valleys when they left."],
                0,
                ["Correct. Scientist 1 cites failed crops; Scientist 2 cites shrinking harvests. Both describe a failing food supply.",
                 "Only Scientist 1 asserts the century-long drought; Scientist 2 allows only that a drought may have added strain.",
                 "Only Scientist 2 makes this claim.",
                 "Only Scientist 1 says where the people went."],
                "Both explanations end with failing crops; they differ on why the crops failed."),
            "evidence": (
                "Which of the following findings, if true, would most strongly support Scientist 1's viewpoint?",
                ["Unirrigated fields on the outskirts with low salt levels also went out of use during the dry period.",
                 "Soil from the irrigated fields contains salt at levels that would kill wheat seedlings.",
                 "Tablets from the city's final decades record poor harvests on fields that still received water from the canals.",
                 "Pollen records show barley replacing wheat late in the city's history."],
                0,
                ["Correct. Fields with no salt problem being abandoned during the drought points to water shortage as the cause.",
                 "High salt in the fields supports Scientist 2.",
                 "Poor harvests on watered fields are Scientist 2's evidence that water was not the issue.",
                 "The shift to barley supports the salinization explanation."],
                "Scientist 1 needs evidence that water shortage alone ended farming; unirrigated, salt-free fields going out of use during the drought provides it."),
            "new_obs": (
                "Suppose new dating showed that the drought began fifty years after the city's population had already fallen by half. This finding would most likely:",
                ["support Scientist 2's viewpoint.",
                 "support Scientist 1's viewpoint.",
                 "weaken Scientist 2's viewpoint.",
                 "weaken both viewpoints equally."],
                0,
                ["Correct. Scientist 2 says the fields were failing before the dry period, which fits a decline that came before the drought.",
                 "A cause must come before its effect; a drought that began later cannot have started the decline.",
                 "A decline before the drought is what Scientist 2 describes.",
                 "The new dates go against only one of the two, Scientist 1."],
                "Put the events in order: decline first, drought fifty years later. That order fits salt that was already ruining the fields and not a drought that emptied the city."),
            "difference": (
                "The central disagreement between the two scientists concerns:",
                ["whether lack of water or the state of the soil ended farming around the city.",
                 "whether the people of the city depended on farming for most of their food supply.",
                 "whether irrigation canals were used to water the fields.",
                 "whether the city was eventually abandoned."],
                0,
                ["Correct. Drought versus salinization is the dispute.",
                 "Both treat farming as the city's food source.",
                 "Scientist 1 does not dispute the canals; the dispute is about their consequences.",
                 "Both accept that the city was abandoned."],
                "Both agree the fields failed and the city emptied; they disagree about what ruined the fields."),
            "assumption": (
                "The arguments of both scientists depend on the assumption that:",
                ["the failure of the city's farmland was the main reason people left.",
                 "the climate of the region has not changed since the city was abandoned.",
                 "the city's rulers kept no written records of its harvests.",
                 "wheat tolerates salty soil better than barley does."],
                0,
                ["Correct. Each explanation ends with failing crops and treats that as why the city emptied, without considering other reasons such as war or disease.",
                 "Scientist 1 explicitly describes a climate change.",
                 "Scientist 2 cites written tablets about harvests.",
                 "Scientist 2 says the opposite."],
                "Both link the abandonment directly to agriculture, taking for granted that crop failure, rather than some other event, drove people away."),
            "weaken": (
                "Which of the following findings, if true, would most weaken Scientist 1's viewpoint?",
                ["The lake sediments used to reconstruct rainfall come from a basin with a different weather system.",
                 "The reservoirs were enlarged twice late in the city's history.",
                 "Salt levels in the old fields are far too high for wheat.",
                 "Tree rings from the hills around the city show several decades of poor growth during the same period."],
                0,
                ["Correct. If the sediment record does not reflect the city's own rainfall, the main evidence for the drought no longer applies.",
                 "The reservoir enlargement is Scientist 1's own evidence.",
                 "High salt supports Scientist 2 but does not disprove a drought.",
                 "Tree-ring evidence supports Scientist 1."],
                "Scientist 1's drought rests on the sediment record; evidence that it reflects a different region undermines the foundation of the view."),
        },
    },
    {
        "id": "plankton", "title": "The Nightly Rise of Plankton",
        "text_a": (
            "Tiny animals called zooplankton spend the day hundreds of meters below the "
            "surface and rise to feed near the top only after dark because they are "
            "hiding from predators. The fish that eat them hunt by sight, so a plankton "
            "animal near the sunlit surface in daytime is easily seen and eaten. In the "
            "dark depths it is nearly invisible. Experiments in large tanks show that "
            "plankton stay deeper when fish are present and rise earlier when fish are "
            "removed, even if the light is unchanged. In lakes with no fish, the daily "
            "migration is weak or absent. The pattern is a trade-off: the surface offers "
            "food, but only the night makes it safe."),
        "text_b": (
            "The migration is a way of saving energy. Water near the surface is warm, and a "
            "cold-blooded animal's body uses up energy faster in warm water. By feeding "
            "briefly at the surface and then sinking into cold, deep water, a plankton "
            "animal digests its food while burning fuel slowly, so it grows faster on the "
            "same amount of food. Measurements show that plankton which migrate convert "
            "food into body mass more efficiently than those that remain at the surface. "
            "Predators may matter in some lakes, but the migration also occurs in the open "
            "ocean where visual predators are scarce, and it follows the daily cycle of "
            "light because light sets the animals' internal clock, not because light "
            "reveals them."),
        "questions": {
            "claim": (
                "Scientist 2 would most likely agree with which of the following statements?",
                ["A plankton animal uses energy more slowly in cold water than in warm water.",
                 "Plankton rise earlier in the evening when fish are removed from a tank.",
                 "The daily migration is weak or absent in lakes that contain no fish.",
                 "Plankton near the sunlit surface are easily seen and eaten by fish during the day."],
                0,
                ["Correct. Scientist 2's whole argument rests on slower energy use in cold, deep water.",
                 "The tank experiment is Scientist 1's evidence.",
                 "Fishless lakes are Scientist 1's evidence.",
                 "Visibility to predators is Scientist 1's mechanism."],
                "Slower metabolism in cold water is the foundation of the energy-saving explanation."),
            "common": (
                "Despite their disagreement, both scientists would accept that:",
                ["zooplankton feed near the surface mainly at night.",
                 "visual predators are scarce in the open ocean.",
                 "the migration helps plankton convert food into body mass efficiently.",
                 "plankton stay deeper when fish are present."],
                0,
                ["Correct. Both passages describe nighttime feeding at the surface as the behavior to be explained.",
                 "Only Scientist 2 makes this claim.",
                 "Only Scientist 2 makes this claim.",
                 "Only Scientist 1 cites this experiment."],
                "The nightly surface feeding is the shared observation; its purpose is disputed."),
            "evidence": (
                "Which of the following findings, if true, would most strongly support Scientist 2's viewpoint?",
                ["In a fishless lake with a strong temperature difference between surface and depth, plankton migrate strongly.",
                 "Plankton in tanks rise toward the surface sooner when fish are removed.",
                 "Plankton in a lake stay deeper during the day in years when fish are abundant and rise sooner when fish are scarce.",
                 "Plankton in a uniformly cold lake with many fish migrate strongly each night."],
                0,
                ["Correct. Migration without predators but with a temperature gradient fits energy saving, not predator avoidance.",
                 "Response to fish supports Scientist 1.",
                 "Response to fish abundance supports Scientist 1.",
                 "Migration without a temperature gradient but with fish supports Scientist 1."],
                "Scientist 2's mechanism needs a temperature difference, not predators; strong migration with the gradient but no fish is the cleanest support."),
            "new_obs": (
                "Suppose plankton were found to migrate strongly every night in a lake that has many fish, warm surface water and cold deep water. This finding would most likely:",
                ["support Scientist 1's viewpoint and weaken Scientist 2's.",
                 "support Scientist 2's viewpoint and weaken Scientist 1's.",
                 "support both viewpoints about equally.",
                 "weaken both viewpoints to the same degree."],
                2,
                ["The fish fit Scientist 1's view, but the cold deep water fits Scientist 2's view just as well.",
                 "The cold deep water fits Scientist 2's view, but the fish fit Scientist 1's view just as well.",
                 "Correct. The lake has fish to hide from and cold water to save energy in, so both viewpoints predict the migration.",
                 "Strong migration is what both viewpoints predict for such a lake."],
                "To tell the two views apart, a lake must have fish but no temperature difference, or a temperature difference but no fish. This lake has both."),
            "difference": (
                "The two viewpoints differ mainly about:",
                ["whether plankton sink by day mainly to avoid being eaten or mainly to use less energy in cold water.",
                 "whether zooplankton are cold-blooded animals.",
                 "whether light levels change over the course of a day.",
                 "whether plankton are able to swim up and down through the water column."],
                0,
                ["Correct. Predator avoidance versus energy saving is the dispute.",
                 "Neither disputes this.",
                 "Both accept the daily light cycle.",
                 "Both accept that plankton migrate."],
                "The behavior is agreed; its function is what divides the scientists."),
            "assumption": (
                "Both scientists assume that:",
                ["the daily migration benefits the plankton that perform it.",
                 "fish are the only predators that eat zooplankton.",
                 "surface water and deep water are always the same temperature.",
                 "plankton can see the fish that hunt them."],
                0,
                ["Correct. Each scientist proposes a benefit, safety or efficiency, and neither considers that the behavior might be useless or harmful.",
                 "Neither scientist claims fish are the only predators.",
                 "Scientist 2 relies on a temperature difference.",
                 "Neither scientist discusses what plankton can see."],
                "Both treat the migration as an adaptation with a payoff; they differ only on what the payoff is."),
            "weaken": (
                "Which of the following discoveries, if made, would most seriously undermine Scientist 1's explanation?",
                ["Plankton in a tank migrate on the same schedule with or without fish, as long as the deep water is colder.",
                 "Fish that eat plankton hunt by sight and feed mostly during daylight.",
                 "Plankton that remain at the surface all day are eaten at a much higher rate than those that migrate downward.",
                 "The daily migration is strongest in clear lakes where sunlight penetrates deeply."],
                0,
                ["Correct. Migration that ignores the presence of fish but tracks temperature contradicts predator avoidance.",
                 "Visual daytime predators fit Scientist 1's view.",
                 "Higher predation at the surface supports Scientist 1.",
                 "Deeper light penetration means greater exposure, consistent with Scientist 1."],
                "Scientist 1's mechanism predicts a response to predators; migration unchanged by their absence undercuts it."),
        },
    },
    {
        "id": "mars", "title": "Where Mars's Water Went",
        "text_a": (
            "Mars once had rivers and lakes, and most of that water escaped to space. Early "
            "in its history Mars lost its global magnetic field, which had shielded the "
            "atmosphere from the stream of charged particles flowing from the Sun. Without "
            "that shield, the particles stripped gas from the top of the atmosphere, and "
            "the planet's weak gravity could not hold it back. As the air thinned, surface "
            "water boiled or froze, and water vapor rising into the upper atmosphere was "
            "broken apart by sunlight, with the light hydrogen escaping. A spacecraft "
            "orbiting Mars today still measures hydrogen and oxygen leaking away, and the "
            "ratio of heavy to light hydrogen in the remaining water shows that most of the "
            "original water is gone."),
        "text_b": (
            "Most of the water never left; it is locked inside the crust. When water reacts "
            "with volcanic rock, it becomes part of the minerals that form, such as clays. "
            "Orbiting instruments have found such water-bearing minerals across large "
            "areas of the Martian surface, and rovers have measured water bound in the "
            "rocks they drill. Calculations of how much water those minerals can hold "
            "suggest that the crust could contain an ocean's worth. Escape to space is "
            "real but slow, and at the rates measured today it cannot account for the "
            "amount of water the early rivers required. Mars dried out mainly because its "
            "water was absorbed by the ground."),
        "questions": {
            "claim": (
                "Scientist 1 would most likely agree with which of the following statements?",
                ["The loss of Mars's magnetic field allowed its atmosphere to be stripped away.",
                 "Most of the water from Mars's early rivers and lakes is now bound inside crustal minerals.",
                 "Escape of gas to space is too slow to explain the loss of the early water.",
                 "Water-bearing minerals are rare on the Martian surface."],
                0,
                ["Correct. Scientist 1 begins with the loss of the magnetic shield.",
                 "Water in minerals is Scientist 2's explanation.",
                 "This is Scientist 2's objection to Scientist 1.",
                 "Scientist 2 says such minerals are widespread; Scientist 1 does not dispute it."],
                "The loss of the magnetic field is the first step in Scientist 1's chain of events."),
            "common": (
                "Both scientists would most likely agree that:",
                ["Mars once had rivers and lakes, and so far more liquid water on its surface than it has today.",
                 "most of the water from Mars's early rivers and lakes escaped into space.",
                 "the crust of Mars holds an ocean's worth of water.",
                 "Mars still has a strong global magnetic field."],
                0,
                ["Correct. Both passages begin from the early rivers and lakes.",
                 "Only Scientist 1 claims this.",
                 "Only Scientist 2 claims this.",
                 "Scientist 1 says the field was lost; Scientist 2 does not dispute it."],
                "The early wet Mars is accepted by both; the fate of the water is disputed."),
            "evidence": (
                "Which of the following findings, if true, would most strongly support Scientist 1's viewpoint?",
                ["The rate of hydrogen escape from Mars was hundreds of times higher in the past than it is today.",
                 "Rover drilling finds water bound in rock at every site sampled.",
                 "Clay minerals cover a larger fraction of the surface than previously mapped.",
                 "The crust is found to be thicker, and able to hold far more water, than earlier estimates had suggested."],
                0,
                ["Correct. Much faster escape in the past answers Scientist 2's objection that escape is too slow.",
                 "Widespread bound water supports Scientist 2.",
                 "More clay supports Scientist 2.",
                 "A larger crustal reservoir supports Scientist 2."],
                "Scientist 2's main objection is that escape is too slow; evidence of much faster past escape removes it."),
            "new_obs": (
                "Suppose a new analysis showed that the water-bearing minerals on Mars formed from water that was already present in the volcanic rock when it erupted, not from surface water. This finding would most likely:",
                ["weaken Scientist 2's viewpoint.",
                 "weaken Scientist 1's viewpoint.",
                 "support Scientist 2's viewpoint.",
                 "support both viewpoints equally."],
                0,
                ["Correct. If the minerals did not absorb surface water, they cannot be where the rivers' water went.",
                 "The finding does not concern escape to space.",
                 "The finding removes the link between the minerals and the lost surface water.",
                 "The finding bears only on Scientist 2's reservoir."],
                "Scientist 2's reservoir only explains the missing rivers if the minerals absorbed surface water; the finding breaks that link."),
            "difference": (
                "The scientists disagree mainly about:",
                ["whether most of the missing water escaped to space or is still held in minerals in the planet's crust.",
                 "whether Mars ever had rivers and lakes on its surface.",
                 "whether Mars has weaker gravity than Earth.",
                 "whether orbiting spacecraft can detect hydrogen leaving the top of the atmosphere."],
                0,
                ["Correct. Escape to space versus storage in the crust is the dispute.",
                 "Both accept the early rivers.",
                 "Neither disputes Mars's gravity.",
                 "Scientist 2 accepts that escape is real, only that it is slow."],
                "The dispute is the destination of the water, not the existence of the early rivers."),
            "assumption": (
                "Which of the following is an assumption made by both scientists? Both assume that:",
                ["the amount of water in Mars's early rivers and lakes can be estimated reliably.",
                 "Mars's magnetic field is as strong today as it was during the planet's first billion years.",
                 "the minerals on the Martian surface contain no water at all.",
                 "the Sun's output of charged particles has never changed."],
                0,
                ["Correct. Each argues about whether their mechanism accounts for the original amount of water, which presumes that amount is known.",
                 "Scientist 1 says the field was lost.",
                 "Scientist 2 says the opposite; Scientist 1 does not deny bound water.",
                 "Neither scientist makes this claim."],
                "Both compare their mechanism against the quantity of early water, taking that quantity as known."),
            "weaken": (
                "Scientist 1's viewpoint would be most weakened by which of the following findings?",
                ["Martian water's heavy-to-light hydrogen ratio matches that of comet water that never lost hydrogen to space.",
                 "An orbiter detects oxygen and hydrogen atoms streaming away from the top of the Martian atmosphere even today.",
                 "Mars's crust is found to contain less bound water than Scientist 2 estimated.",
                 "Rock samples show Mars's magnetic field disappeared early in the planet's history."],
                0,
                ["Correct. Scientist 1 uses the hydrogen ratio as evidence of massive escape; a ratio matching unprocessed comet water removes that evidence.",
                 "Ongoing escape is Scientist 1's own evidence.",
                 "Less crustal water weakens Scientist 2, not Scientist 1.",
                 "Early loss of the field is part of Scientist 1's account."],
                "The heavy-hydrogen enrichment is Scientist 1's sign that light hydrogen escaped; no enrichment means no such sign."),
        },
    },
    {
        "id": "stones", "title": "The Sliding Stones",
        "text_a": (
            "The rocks on the dry lake bed move because of wind on wet mud. After a rare "
            "rain, a thin film of water turns the surface of the playa into slick clay. "
            "Strong winds, which often exceed 100 km per hour across the flat basin, push "
            "the rocks across this slippery surface, and the rocks leave the long trails "
            "that puzzle visitors. The trails all point in the direction of the strongest "
            "winds, and rocks of similar size on the same part of the playa travel the "
            "same distance, which is what wind alone would produce. Rocks are found "
            "sitting in shallow mud grooves exactly as wide as themselves, showing they "
            "were pressed down into soft mud as they slid."),
        "text_b": (
            "Wind on wet mud cannot move rocks that weigh several kilograms; the drag is "
            "far too small. The rocks move when thin sheets of ice form on shallow water "
            "that floods the playa on cold winter nights. As the ice breaks up in the "
            "morning sun, light winds push large floating panels of ice, and the rocks "
            "frozen into them or shoved by them slide along. Ice explains why some trails "
            "are parallel to one another, as if the rocks moved together, and why the "
            "rocks move only in winter. Trails that turn sharply at the same point were "
            "made by rocks carried by a single rotating panel of ice."),
        "text_c": (
            "The trails are made by flash floods. When heavy rain falls on the surrounding "
            "mountains, a sheet of fast water sweeps across the playa, carrying mud and "
            "small stones and dragging larger rocks along the bottom. The water drains "
            "within hours, leaving the trails in the mud. Floods explain why the trails "
            "start and stop abruptly and why loose gravel is sometimes found piled on the "
            "downstream side of a rock. Both wind and ice would act on every rock on the "
            "playa, yet only some rocks move each year, and those rocks are the ones that "
            "lie in the shallow channels where floodwater flows fastest."),
        "questions": {
            "claim": (
                "Scientist 2 would most likely agree with which of the following statements?",
                ["Wind alone is too weak to move the heavier rocks across the wet mud.",
                 "Rocks of similar size travel the same distance because wind pushes them equally.",
                 "The rocks are dragged along the bottom of a sheet of fast-moving floodwater.",
                 "Rocks that move each year are those lying in shallow channels."],
                0,
                ["Correct. Scientist 2 begins by rejecting wind as too weak.",
                 "This is Scientist 1's argument.",
                 "This is Scientist 3's mechanism.",
                 "This is Scientist 3's observation."],
                "Scientist 2's case opens with the claim that wind drag is far too small."),
            "common": (
                "All three scientists would most likely agree that:",
                ["the rocks move only when there is water on the playa, whether in wet mud, a frozen pond or a flood.",
                 "the rocks are moved by panels of floating ice.",
                 "the trails all point in the direction of the strongest winds that cross the playa.",
                 "every rock on the playa moves during each wet period."],
                0,
                ["Correct. Scientist 1 needs wet mud, Scientist 2 needs shallow water that freezes, Scientist 3 needs floodwater.",
                 "Only Scientist 2 proposes ice.",
                 "Only Scientist 1 makes this claim.",
                 "Scientist 3 stresses that only some rocks move."],
                "Each mechanism requires water on the surface, though in different forms."),
            "evidence": (
                "Which of the following findings, if true, would most strongly support Scientist 3's viewpoint?",
                ["Rocks moved only while gauges on the playa recorded flowing water several centimeters deep.",
                 "Rocks moved on a winter night when the playa was covered with a thin skin of ice.",
                 "Trails formed during a windstorm that followed a light rain.",
                 "Rocks resting on the highest, driest parts of the playa moved as far as rocks in low channels."],
                0,
                ["Correct. Movement coinciding with flowing water is exactly the flood mechanism.",
                 "Movement with ice present supports Scientist 2.",
                 "Wind after rain supports Scientist 1.",
                 "Movement independent of channels argues against Scientist 3."],
                "Scientist 3 needs flowing water during movement; gauge records of it provide direct support."),
            "new_obs": (
                "Suppose GPS trackers attached to the rocks recorded movement only on sunny winter mornings with a light wind and no rain in the preceding week, while a shallow pond covered the playa. This finding would most likely:",
                ["support Scientist 2's viewpoint and weaken Scientists 1 and 3.",
                 "support Scientist 1's viewpoint and weaken Scientists 2 and 3.",
                 "support Scientist 3's viewpoint and weaken Scientists 1 and 2.",
                 "support all three viewpoints about equally."],
                0,
                ["Correct. A light wind is too weak for Scientist 1, a week without rain rules out Scientist 3's floods, and a pond on a winter morning is where ice would form and break up.",
                 "Scientist 1 needs strong winds and fresh rain, and there was neither.",
                 "No recent rain removes Scientist 3's floods.",
                 "The conditions fit only the ice explanation."],
                "The observed conditions remove the causes proposed by Scientists 1 and 3 and match the setting Scientist 2 describes."),
            "difference": (
                "Scientist 1 and Scientist 2 disagree mainly about:",
                ["whether wind alone can supply enough force to move the rocks.",
                 "whether rain ever falls on the dry lake bed.",
                 "whether the rocks leave visible trails in the mud as they move across the playa.",
                 "whether wind blows across the playa at all."],
                0,
                ["Correct. Scientist 1 says wind on slick mud is enough; Scientist 2 says it is far too weak and ice is needed.",
                 "Both rely on water reaching the playa.",
                 "Both accept the trails.",
                 "Scientist 2 invokes light winds pushing ice."],
                "The dispute is whether wind alone can do the work, not whether wind or water exist."),
            "assumption": (
                "Which of the following is an assumption shared by all three scientists?",
                ["The rocks are moved by a natural process rather than by people or animals.",
                 "The rocks move only during the summer months.",
                 "Ice never forms on the surface of the playa.",
                 "Every trail on the playa was made during a single event rather than over many years."],
                0,
                ["Correct. All three propose natural forces and none considers that visitors or animals moved the rocks.",
                 "Scientist 2 argues for winter movement.",
                 "Scientist 2's mechanism depends on ice forming.",
                 "Scientist 3 says only some rocks move each year."],
                "Each explanation is a natural mechanism; the possibility of human or animal interference is set aside by all three."),
            "weaken": (
                "Which of the following findings, if true, would most weaken Scientist 1's viewpoint?",
                ["In wind-tunnel tests, 150 km/h winds fail to budge a 5 kg rock resting on wet playa clay.",
                 "Trails on the playa point in the direction of the prevailing wind.",
                 "The playa surface becomes slick after rain.",
                 "Rocks are found sitting in grooves pressed into the mud exactly as wide as the rocks themselves."],
                0,
                ["Correct. If even very strong wind cannot move a rock on wet clay, wind alone cannot be the cause.",
                 "Trail direction is Scientist 1's own evidence.",
                 "Slick mud is part of Scientist 1's account.",
                 "The grooves are Scientist 1's own evidence."],
                "Scientist 1's mechanism is wind force on slick mud; a direct test showing wind cannot move the rocks contradicts it."),
        },
    },
    {
        "id": "methane", "title": "Methane Over the Marsh",
        "text_a": (
            "The methane detected over the marsh comes from microbes in the waterlogged "
            "soil. In mud with no oxygen, certain microbes break down dead plant material "
            "and release methane as a waste product, and the gas bubbles up through the "
            "water. Methane levels over the marsh rise in late summer, when the mud is "
            "warmest and the microbes are most active, and fall in winter. Samples of gas "
            "from bubbles in the mud have the chemical signature typical of microbial "
            "methane, with very little of the heavier gases found in natural gas. The "
            "marsh releases more methane per hectare than nearby forest or farmland, as "
            "wetlands do throughout the world."),
        "text_b": (
            "The excess methane comes from an aging natural-gas pipeline that crosses the "
            "marsh. The highest methane readings are concentrated in a narrow band along "
            "the pipeline route rather than spread evenly across the marsh, and they do "
            "not fall off in winter the way microbial emissions would. Gas collected "
            "directly above the pipeline contains ethane and propane, which microbes do "
            "not produce. Microbial methane is real, but it was present long before "
            "monitoring began, while the excess appeared only after the pipeline's "
            "pressure was raised. Repairing the pipeline would remove most of the signal."),
        "text_c": (
            "A third source has been overlooked: ancient methane trapped in a layer of "
            "frozen ground beneath the marsh. The frozen layer has been thawing as the "
            "climate warms, releasing gas that formed tens of thousands of years ago. This "
            "old methane contains almost no radioactive carbon, unlike the fresh methane "
            "that microbes make from recently living plants. Measurements of the marsh air "
            "show a methane mixture that is older than microbial gas alone could explain. "
            "Thaw releases are steady year-round and strongest where the frozen layer is "
            "thinnest, which happens to be near the pipeline route, so the pipeline has "
            "been blamed for a signal it did not create."),
        "questions": {
            "claim": (
                "Scientist 2 would most likely agree with which of the following statements?",
                ["The highest methane readings lie in a narrow band rather than across the whole marsh.",
                 "Methane over the marsh is highest in late summer and falls to its lowest level in winter.",
                 "The excess methane formed tens of thousands of years ago from ancient plants.",
                 "The methane in the marsh air contains almost no radioactive carbon."],
                0,
                ["Correct. Scientist 2 cites the narrow band along the pipeline route.",
                 "The seasonal pattern is Scientist 1's evidence, and Scientist 2 disputes a winter drop.",
                 "Ancient methane is Scientist 3's claim.",
                 "The radiocarbon evidence belongs to Scientist 3."],
                "The concentration of readings along the pipeline is Scientist 2's key observation."),
            "common": (
                "All three scientists would most likely agree that:",
                ["microbes in the marsh mud produce some methane.",
                 "the pipeline is the main source of the excess methane.",
                 "methane levels over the marsh are highest in late summer.",
                 "the frozen layer beneath the marsh is thawing."],
                0,
                ["Correct. Scientist 1 makes microbes the source; Scientists 2 and 3 both acknowledge microbial methane exists.",
                 "Only Scientist 2 blames the pipeline; Scientist 3 explicitly disputes it.",
                 "Scientist 2 says levels do not fall in winter.",
                 "Only Scientist 3 proposes the thawing layer."],
                "Microbial methane is conceded by all three; the dispute is about what accounts for the excess."),
            "evidence": (
                "Which of the following findings, if true, would most strongly support Scientist 3's viewpoint?",
                ["Marsh-air methane has a radiocarbon age of several thousand years and contains no ethane.",
                 "Methane readings along the route fall sharply within days after the pipeline is shut off for repairs.",
                 "Methane bubbles rise from the mud most often on the warmest days of summer.",
                 "Gas samples above the pipeline contain ethane and propane."],
                0,
                ["Correct. Old carbon with no ethane fits ancient, non-pipeline methane.",
                 "A drop when the pipeline is shut off supports Scientist 2.",
                 "Warm-weather bubbling supports Scientist 1.",
                 "Ethane and propane are Scientist 2's pipeline signature."],
                "Scientist 3 needs the methane to be old and not from natural gas; radiocarbon age without ethane shows both."),
            "new_obs": (
                "Suppose the pipeline was shut down and drained for three months, and methane levels in the narrow band along its route did not change at all. This finding would most likely:",
                ["weaken Scientist 2's viewpoint.",
                 "weaken Scientist 1's viewpoint.",
                 "support Scientist 2's viewpoint.",
                 "weaken all three viewpoints equally."],
                0,
                ["Correct. If removing the gas from the pipeline changes nothing, the pipeline cannot be the source of that band.",
                 "Scientist 1's microbial source is not affected by the pipeline test.",
                 "The finding contradicts Scientist 2's prediction.",
                 "Only the pipeline explanation predicts a change."],
                "Scientist 2 predicts that repairing the pipeline would remove most of the signal; an unchanged signal with the pipeline empty contradicts that."),
            "difference": (
                "Scientist 2 and Scientist 3 disagree mainly about:",
                ["whether the methane along the pipeline route comes from the pipe or from the ground beneath it.",
                 "whether microbes in the mud produce any methane.",
                 "whether the highest methane readings are concentrated in a narrow band along the pipeline route.",
                 "whether natural gas contains ethane and propane."],
                0,
                ["Correct. Both accept the band along the route; Scientist 2 attributes it to leaks, Scientist 3 to thawing ground that is thinnest there.",
                 "Both concede microbial methane.",
                 "Both accept this pattern.",
                 "Neither disputes the composition of natural gas."],
                "The two agree on where the methane is concentrated and disagree on why."),
            "assumption": (
                "Which of the following is an assumption shared by all three scientists?",
                ["The chemical makeup of a methane sample can indicate where the methane came from.",
                 "Methane released from the marsh has no measurable effect on the climate of the surrounding region.",
                 "The pipeline has never leaked at any point along its route.",
                 "Microbial activity in the mud is the same in every season."],
                0,
                ["Correct. Each scientist uses the composition of gas samples (heavier gases, radiocarbon) to argue for a source.",
                 "No scientist makes this claim.",
                 "Scientist 2 argues the opposite; the others do not claim this.",
                 "Scientist 1 describes a seasonal cycle."],
                "All three argue from the composition of the gas, which assumes composition reveals origin."),
            "weaken": (
                "Which of the following discoveries, if made, would most seriously undermine Scientist 1's explanation?",
                ["Excess methane over the marsh is as high in midwinter, when the mud is frozen, as in late summer.",
                 "Gas collected from bubbles rising through the mud has the chemical signature typical of microbial methane.",
                 "The marsh releases more methane per hectare than nearby farmland.",
                 "Microbes that produce methane are abundant in the marsh mud."],
                0,
                ["Correct. Microbial production should drop when the mud is frozen; an unchanged winter level points away from microbes.",
                 "This is Scientist 1's own evidence.",
                 "This is Scientist 1's own evidence.",
                 "Abundant microbes support Scientist 1."],
                "Scientist 1's explanation predicts a seasonal cycle; excess methane that ignores the seasons contradicts it."),
        },
    },
    {
        "id": "dieback", "title": "The Dying Pines",
        "text_a": (
            "The pines on the ridge are dying because of bark beetles. The beetles bore "
            "through the bark and lay eggs, and their larvae eat the living layer beneath, "
            "cutting off the flow of water and sugar. Every dead tree examined shows the "
            "winding galleries the larvae leave, and traps caught ten times more beetles "
            "this year than five years ago. Warm winters now let the beetles survive and "
            "produce two generations in a summer instead of one. Healthy trees can drown "
            "attacking beetles in resin, but a mass attack overwhelms even vigorous trees. "
            "Removing infested trees before the beetles emerge is the way to protect the "
            "rest of the stand."),
        "text_b": (
            "The underlying cause is drought. Rainfall on the ridge has been below average "
            "for six of the past eight years, and the soil there is thin and holds little "
            "water. A tree short of water cannot make enough resin to repel beetles, so the "
            "insects succeed on trees that would normally resist them. Trees on the "
            "well-watered lower slopes carry the same beetles yet remain mostly alive, and "
            "tree rings from the dead pines show narrow growth for several years before "
            "the beetles arrived. Beetles are the final blow, not the cause. Unless the "
            "drought ends or the stand is thinned so that fewer trees compete for water, "
            "removing infested trees will not save the others."),
        "questions": {
            "claim": (
                "Which of the following claims is most consistent with Scientist 1's viewpoint?",
                ["Warmer winters have allowed more beetles to survive and to produce two generations in one summer.",
                 "Trees on the ridge were growing poorly for years before the beetles arrived.",
                 "Thinning the stand to reduce competition for water would save the remaining trees.",
                 "Pines on the well-watered lower slopes resist beetles because they make more resin."],
                0,
                ["Correct. Scientist 1 attributes the beetle surge to warm winters.",
                 "The tree-ring evidence belongs to Scientist 2.",
                 "This is Scientist 2's recommendation.",
                 "This is Scientist 2's explanation."],
                "The link between warm winters and beetle numbers is Scientist 1's explanation for the outbreak."),
            "common": (
                "Both scientists would most likely agree that:",
                ["bark beetles are attacking the pines on the ridge.",
                 "removing infested trees would protect the rest of the stand.",
                 "rainfall on the ridge has been below average for most of the past eight years.",
                 "the beetles are the underlying cause of the trees' death."],
                0,
                ["Correct. Both describe beetle attacks; Scientist 2 calls them the final blow.",
                 "Scientist 2 says removal will not save the others.",
                 "Only Scientist 2 says this. Scientist 1 does not mention rainfall.",
                 "Scientist 2 calls drought the underlying cause."],
                "The beetle attacks are common ground; whether they are cause or consequence is disputed."),
            "evidence": (
                "Which of the following findings, if true, would most strongly support Scientist 2's viewpoint?",
                ["Ridge pines given extra water in summer survived beetle attacks at the same rate as lower-slope trees.",
                 "Traps on the ridge caught ten times as many beetles this year as they did five years ago.",
                 "Every dead tree examined contained beetle larvae galleries.",
                 "Beetles on the ridge now produce two generations each summer instead of one because winters are warmer."],
                0,
                ["Correct. If water alone restores resistance, water shortage is what made the trees vulnerable.",
                 "Beetle numbers support Scientist 1.",
                 "Galleries show beetles were present, which both accept.",
                 "Extra generations support Scientist 1's view of the outbreak."],
                "Scientist 2's claim is that drought removes the trees' defenses; restoring water and restoring survival shows that directly."),
            "new_obs": (
                "Suppose a very cold winter killed most of the beetles, the next year was a wet one, and hardly any ridge pines died in the year after that. This finding would most likely:",
                ["support Scientist 1's viewpoint and weaken Scientist 2's.",
                 "support Scientist 2's viewpoint and weaken Scientist 1's.",
                 "support both viewpoints about equally.",
                 "weaken both viewpoints to the same degree."],
                2,
                ["Fewer beetles fit Scientist 1's view, but the end of the dry years fits Scientist 2's view as well.",
                 "The end of the dry years fits Scientist 2's view, but the loss of the beetles fits Scientist 1's view as well.",
                 "Correct. The beetles and the drought both eased, so each viewpoint predicts that fewer pines would die.",
                 "Both viewpoints predict that the pines would do better, and they did."],
                "Both proposed causes were removed at nearly the same time, so the recovery of the pines cannot show which of them mattered."),
            "difference": (
                "The two viewpoints differ mainly about:",
                ["whether the beetles or the drought is the root cause of the trees' deaths.",
                 "whether bark beetle larvae feed beneath the bark of pines.",
                 "whether the pines on the ridge are dying.",
                 "whether healthy trees can use resin to drown beetles that bore into their bark."],
                0,
                ["Correct. Beetles as cause versus beetles as final blow after drought is the dispute.",
                 "Both accept this.",
                 "Both accept the die-off.",
                 "Both describe resin defense."],
                "Both agree on the biology; they disagree on what ultimately caused the deaths."),
            "assumption": (
                "The arguments of both scientists depend on the assumption that:",
                ["whether a pine survives an attack depends both on the tree's condition and on the number of beetles that attack it.",
                 "beetles cannot survive winters on the ridge.",
                 "the thin soil on the ridge holds just as much water as the deeper soil on the lower slopes.",
                 "trees that die of drought show no sign of beetle damage."],
                0,
                ["Correct. Scientist 1 says mass attacks overwhelm even vigorous trees; Scientist 2 says water-short trees cannot resist. Both treat survival as a contest between defense and attack.",
                 "Scientist 1 says warm winters let beetles survive.",
                 "Scientist 2 says the ridge soil is thin.",
                 "Scientist 2 says the dead trees were attacked by beetles."],
                "Each explanation frames death as the outcome of tree defense against beetle pressure; they weight the two sides differently."),
            "weaken": (
                "Scientist 1's viewpoint would be most weakened by which of the following findings?",
                ["Ridge pines removed before beetles emerged were replaced by new deaths at the same rate the next year.",
                 "Beetle galleries are found beneath the bark of every dead pine.",
                 "Warm winters have become more frequent on the ridge.",
                 "Trees attacked by very large numbers of beetles die even when they are otherwise healthy and vigorous."],
                0,
                ["Correct. If removing infested trees does not slow the deaths, the beetles are not controlling the outcome, contrary to Scientist 1's view and remedy.",
                 "Galleries are Scientist 1's own evidence.",
                 "Warm winters are part of Scientist 1's account.",
                 "Mass attacks overwhelming healthy trees is Scientist 1's claim."],
                "Scientist 1's remedy follows from beetles being the cause; its failure undercuts that view."),
        },
    },
]
