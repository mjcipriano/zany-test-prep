"""Questions on data and figures for the AP courses built from concept tables.

Those courses (Biology, Psychology and others) asked every question in words, where the
exams put a third to a half of theirs beside a graph, a table or a diagram
(docs/gap-report.md, C). Each family here draws its data, works the answer out from the
numbers it drew, and asks a different thing at each tier.

``DATA[exam_id]`` lists ``(skill, family, questions per tier)``. ``generate_content``
writes them to the practice bank after everything else and from a random stream of their
own, so no earlier question changes. Every question carries the tag ``data-question``,
which the practice tests ask for by number (``quotas`` in the course's module).

All data are invented unless a family says otherwise. Published values and formulas are
listed in docs/fact-checks.md.
"""
from __future__ import annotations

import importlib
from pathlib import Path

from . import util
from .ap_core import Degenerate, by_rank, numeric_values, retrying, text

TAG = "data-question"
SUB = "data_analysis"
DATA: dict = {}
_LOADED: list = []                    # the topic modules' families are added once
# The subskill of the courses whose questions here are reasoning, not data (ap_reason.py).
SUB_OF = {"apphysics1": "reasoning", "apmicro": "reasoning", "apmacro": "reasoning", "apcsp": "reasoning"}


def ask(rng, prompt, right, wrong, why, stim=None, *, tags=(), est=90, rank=True, tag=TAG, sub=SUB, qtype="data_interpretation"):
    """A question on ``stim``. ``wrong`` holds ``(option, note)`` pairs, best first; ones that
    repeat the answer or each other are dropped, and a draw left with fewer than three is
    drawn again. ``rank=False`` keeps to the wrong answers given, where a slip of the decimal
    point would be absurd (an enzyme that works best at 400°C)."""
    right, kept, seen = str(right), [], {str(right)}
    for option, note in wrong:
        option = str(option)
        if option not in seen:
            seen.add(option)
            kept.append((option, note))
    if len(kept) < 3:
        raise Degenerate("too few different wrong answers")
    values = numeric_values([right, *(w for w, _ in kept)])
    if values is None or not rank:
        n = util.OPTION_COUNT - 1
        kept = kept if len(kept) <= n else rng.sample(kept, n)
    else:
        if len(set(values)) < len(values):
            raise Degenerate("two options are equal")
        kept = by_rank(rng, right, kept)
    return text(rng, prompt, right, kept, sub=sub, why=why, est=est, tags=[tag, *tags], stim=stim,
                qtype=qtype)


def both_ways(verdicts, reasons, right_verdict, right_reason, notes):
    """The four options of a two-by-two: each verdict with each reason, so that no part of the
    right answer recurs more than any other. ``notes(verdict, reason)`` explains a wrong one."""
    options = [(f"{v}, because {r}", notes(v, r)) for v in verdicts for r in reasons]
    right = f"{right_verdict}, because {right_reason}"
    return right, [o for o in options if o[0] != right]


def course(exam_id, *rows):
    """Register ``(skill, family, count)`` rows; ``count`` is a number for every tier or a
    dictionary of tiers."""
    DATA.setdefault(exam_id, []).extend((skill, retrying(fn), n) for skill, fn, n in rows)


# One more lesson screen for each skill whose data questions need a method the lesson did not teach.
SCREENS = {
    "bio_membranes": ("Finding the isotonic point", "Cells left in a series of solutions gain or lose mass as water moves. The solution in which the mass does not change has the same solute concentration as the cells.",
                      ["Mass gained: water entered, so the solution was hypotonic.", "Mass lost: water left, so the solution was hypertonic.", "On a graph, find where the line crosses 0% change.", "Then Ψs = −iCRT, with T in kelvins and i = 1 for sugar."]),
    "bio_signaling": ("Error bars", "A mean is written with twice its standard error: 40 ± 6 stands for an interval from 34 to 46. If the experiment were repeated, about 95% of such intervals would hold the true mean.",
                      ["Work out each interval: mean minus 2 SE to mean plus 2 SE.", "Intervals that do not overlap: the means differ significantly.", "Intervals that overlap: the data do not show a difference."]),
    "bio_enzymes": ("Reading an inhibitor from a graph", "Plot rate against substrate with and without the inhibitor, and look at the right side, where substrate is plentiful.",
                    ["Curves meet at high substrate: the inhibitor is competitive. Substrate crowds it out of the active site.", "The curve stays lower: the inhibitor is noncompetitive. It binds elsewhere, and substrate cannot displace it."]),
    "bio_heredity": ("Chi-square and pedigrees", "Chi-square measures how far observed counts are from expected ones: add (observed − expected)² ÷ expected over every class. Compare the total with the critical value for one fewer than the number of classes.",
                     ["Above the critical value: reject the hypothesis. Below it: do not reject.", "Two unaffected parents with an affected child: the trait is recessive.", "Two affected parents with an unaffected child: the trait is dominant.", "Start a pedigree with the people who must be aa and work outward."]),
    "bio_evolution": ("Reading a cladogram", "Relatedness is read from branching points, not from which names stand side by side. The more recent the last common ancestor, the closer the relatives.",
                      ["A trait marked on a branch belongs to every species beyond the mark.", "A clade is an ancestor and all of its descendants: one cut frees it from the tree."]),
    "bio_ecology": ("Simpson's diversity index", "The index is 1 − Σ(n/N)², where n is the count of one species and N the total. It rises with the number of species and with how evenly they are spread.",
                    ["Square each species' share, add the squares and subtract from 1.", "One species dominates: the index is near 0.", "Many species in equal numbers: the index is near 1."]),
    "psy_research": ("What a study can show", "Ask two separate questions. Were people put into groups by chance? Were they chosen by chance from the population?",
                     ["Random assignment: the study can support a conclusion about cause.", "Random sampling: the results can be extended to the population.", "Correlation, however strong, does not show cause: a third factor may affect both.", "r runs from −1 to +1. The sign is the direction; the distance from 0 is the strength.", "A long tail toward high scores is positive skew, and it pulls the mean above the median."]),
    "psy_brain": ("Thresholds and Weber's law", "A sense has two kinds of limit: how weak a stimulus can be and still be detected, and how small a change can be and still be noticed.",
                  ["Absolute threshold: the weakest stimulus a person detects at least 50% of the time.", "On a graph, go across from 50% to the curve, then down to the level of the stimulus.", "A lower threshold means a more sensitive observer.",
                   "Weber's law: the just noticeable difference is a constant proportion of the starting value."]),
    "psy_intelligence": ("The normal curve", "Many test scores follow a normal curve. About 68% of people score within one standard deviation of the mean and about 95% within two.",
                         ["Percentile rank is the percent of people who score lower.", "One SD above the mean: about the 84th percentile. Two above: about the 98th.", "One SD below the mean: about the 16th percentile."]),
    "psy_treatment": ("Reading a drug trial", "Compare the drug with a placebo, not with no treatment.",
                      ["Placebo minus no treatment: the effect of expecting to improve.", "Drug minus placebo: the effect of the drug itself.", "Double-blind: neither patients nor staff know who has the drug."]),
    "gov_foundations": ("The arithmetic of amending", "Proposing an amendment takes two thirds of each chamber of Congress; ratifying it takes three fourths of the states.",
                        ["Two thirds of 435 is 290, and of 100 is 67.", "Three fourths of 50 states is 38.", "The president has no formal part."]),
    "gov_congress": ("Three numbers to know", "Different steps need different majorities.",
                     ["218 of 435 in the House and 51 of 100 in the Senate: a simple majority when everyone votes.", "60 in the Senate: cloture, which ends a filibuster.", "290 and 67: two thirds of each chamber, to override a veto.", "Packing crowds a party's voters into few districts; cracking spreads them thinly over many."]),
    "gov_judiciary": ("Counting opinions", "Five votes decide a case, but only an opinion that five justices sign states the reasoning of the Court.",
                      ["Majority opinion: signed by five or more. It is precedent.", "Concurring opinion: same result, different reason.", "Dissenting opinion: the losing side.", "Five votes but no opinion with five signatures: a plurality, and no majority reasoning to follow."]),
    "gov_ideology": ("Margin of error", "A margin of ±3 means that each candidate's true support is probably within 3 points of the result.",
                     ["Take the margin from the leader and add it to the other. If the ranges overlap, the race is too close to call.", "Larger random samples have smaller margins: about 100 ÷ √n points.", "No margin of error corrects for loaded questions or a sample that chose itself."]),
    "hug_thinking": ("Three densities", "Which density to use depends on the question.",
                     ["Arithmetic: people ÷ all land.", "Physiological: people ÷ farmland. It shows pressure on food supply.", "Agricultural: farmers ÷ farmland. A low value often means machines do the work."]),
    "hug_population": ("Working with population data", "Rates of birth and death are given per 1,000 people. Subtract and divide by 10 to get a percent.",
                       ["Rate of natural increase = (births − deaths) ÷ 10. It leaves out migration.", "Doubling time is about 70 ÷ the percent rate.", "Dependency ratio = people under 15 or over 64 for every 100 aged 15 to 64."]),
    "hug_agriculture": ("Rent and distance", "Each line shows the most rent a use of land can pay at each distance from the market. The highest line wins the land.",
                        ["Costly or perishable to carry: a steep line, close to the market.", "Cheap to carry or needing much land: a flat line, far away.", "Land use changes where two lines cross."]),
    "hug_urban": ("Rank-size and primate cities", "Under the rank-size rule the second city is about half the size of the first, the third about a third, and so on.",
                  ["Primate city: more than twice the size of the next, and dominant in jobs and services.", "To test the rule, divide the largest population by the rank."]),
    "gases": ("One equation for every gas", "PV = nRT holds for any gas that behaves ideally, whatever its identity. Temperature is in kelvins.",
              ["Moles are proportional to PV/T.", "Molar mass = mass ÷ moles, with moles from PV/RT.", "Same temperature, same average kinetic energy: lighter particles are faster.", "Hotter gas: the curve of speeds is wider, lower and shifted right."]),
    "atomic_structure_trends": ("Naming an element from its spectrum", "Each peak is a sublevel. Its height gives the number of electrons and its position how tightly they are held.",
                                ["Highest binding energy: 1s, closest to the nucleus.", "Add up the electrons to identify the element.", "One more proton moves every peak to higher energy."]),
    "mechanisms_energy": ("Reading an energy profile", "The peak sets the rate, and the two ends set ΔH.",
                          ["Activation energy: peak minus starting level.", "ΔH: products minus reactants.", "A catalyst lowers the peak for both directions and leaves the ends, and K, unchanged."]),
    "calorimetry": ("Heating curves", "Heat raises the temperature on the sloping parts of the curve and changes the state on the flat parts.",
                    ["Lower flat part: melting. Upper flat part: boiling.", "For one mole, the length of a flat part is the enthalpy of that change.", "On a flat part potential energy rises; average kinetic energy does not."]),
    "buffers_titrations": ("Reading a titration curve", "Find the steepest part first. Its middle is the equivalence point, where moles of base equal moles of acid.",
                           ["Halfway to the equivalence point of a weak acid, pH = pKa.", "Weak acid with strong base: pH above 7 at the equivalence point.", "Strong acid with strong base: pH 7 there."]),
    # Physics 1, economics and Computer Science Principles (ap_reason.py)
    "work_power": ("Reasoning with proportions", "Many questions give no numbers. Write the law, then ask what each change does to it.",
                   ["K = ½mv²: double v and K is 4 times as large; double m and K doubles.", "Two changes at once: multiply the two factors.", "To keep a quantity the same, the second change must cancel the first.", "A variable that is not in the law does not matter."]),
    "circular_gravity": ("Squares and inverse squares", "In F = Gm₁m₂/r² the distance is squared and in the denominator.",
                         ["Double r: F is 1/4 of what it was.", "Measure r from the center of a planet, not from its surface.", "In F = mv²/r, double v and F is 4 times as large; double r and F is halved."]),
    "shm_period": ("Square roots in a law", "In T = 2π√(m/k) and T = 2π√(L/g) the changes come under a square root.",
                   ["4 times the mass on a spring: 2 times the period.", "The amplitude does not change the period.", "The mass of a pendulum's bob does not change its period."]),
    "mic_markets": ("When both curves shift", "Take one shift at a time and write down what it does to price and to quantity.",
                    ["Demand and supply both rise: quantity rises, price uncertain.", "Demand rises and supply falls: price rises, quantity uncertain.", "Where the two shifts pull apart, the larger one decides."]),
    "mic_production": ("Reading a production schedule", "Marginal product is the change in output from one more worker.",
                       ["Diminishing returns begin with the first worker who adds less than the one before.", "Hire while marginal product × price is at least the wage."]),
    "mic_costs": ("Reading a cost schedule", "The cost of making nothing is the fixed cost.",
                  ["Marginal cost: the change in total cost from one more unit.", "Average variable cost: (total − fixed) ÷ quantity.", "A price-taking firm keeps producing while price is at least marginal cost, if the price covers average variable cost."]),
    "mic_imperfect": ("Reading a demand schedule", "A monopolist with one price must lower it on every unit to sell one more.",
                      ["Total revenue = price × quantity.", "Marginal revenue is the change in total revenue, and it is less than the price.", "Produce while marginal revenue is at least marginal cost, then charge what buyers will pay for that quantity."]),
    "mac_monetary": ("Following a chain", "A policy moves one market, whose result moves the next.",
                     ["Policy rate falls → market interest rates fall → bond prices rise.", "Lower interest rates → more investment → aggregate demand shifts right.", "Lower returns → funds leave → the currency loses value → net exports rise."]),
    "mac_basics": ("When both curves shift", "Take one shift at a time and write down what it does to price and to quantity.",
                   ["Demand and supply both rise: quantity rises, price uncertain.", "Demand rises and supply falls: price rises, quantity uncertain."]),
    "mac_money": ("Reading a bank's balance sheet", "Assets are what the bank owns; liabilities are what it owes. The two sides add to the same total once the owners' equity is counted.",
                  ["Required reserves = the requirement × deposits.", "Excess reserves = reserves − required reserves. One bank can lend this much.", "The whole system can create up to excess reserves ÷ the requirement."]),
    "csp_development": ("Choosing a test", "A program can pass many tests and still be wrong. Look for the input where it would go wrong.",
                        ["Test the boundary: at 18, is the condition > 18 or ≥ 18?", "Test lists of negative numbers when a program starts from 0.", "A test shows an error only if the program's answer differs from the right one."]),
    "csp_tracing": ("Conditions that mean the same", "Two conditions are the same if they agree for every combination of true and false.",
                    ["NOT(a AND b) is the same as (NOT a) OR (NOT b).", "NOT(a OR b) is the same as (NOT a) AND (NOT b).", "NOT(n > 5) is the same as n ≤ 5."]),
    "csp_internet": ("Steps at the same time", "Independent steps can run at the same time on several processors.",
                     ["One processor: add up the steps.", "Two processors: the time is the longer of the two loads.", "A step that must come first cannot be shared; it is added to the rest.",
                      "Speedup: the time on one processor ÷ the time when the work is shared."]),
}


# Modules of multi-step questions for the hard tier (hard_tasks.py), in order. Append new ones.
HARD = ["hard_sat", "hard_act", "hard_calc", "hard_stats", "hard_science"]


def load():
    from . import (ap_data_bio, ap_data_chem, ap_data_psych, ap_data_social, ap_reason_csp,  # noqa: F401  (each fills DATA)
                   ap_reason_econ, ap_reason_physics)  # noqa: F401
    for name in HARD:
        if (Path(__file__).parent / f"{name}.py").exists():
            importlib.import_module(f"{__package__}.{name}")
    from . import topics
    if not _LOADED:
        for exam_id, *row in topics.families():
            course(exam_id, row)
        _LOADED.append(True)
    return DATA
