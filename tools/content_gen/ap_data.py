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

from .ap_core import Degenerate, by_rank, numeric_values, retrying, text

TAG = "data-question"
SUB = "data_analysis"
DATA: dict = {}


def ask(rng, prompt, right, wrong, why, stim, *, tags=(), est=90, rank=True):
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
        kept = kept if len(kept) == 3 else rng.sample(kept, 3)
    else:
        if len(set(values)) < len(values):
            raise Degenerate("two options are equal")
        kept = by_rank(rng, right, kept)
    return text(rng, prompt, right, kept, sub=SUB, why=why, est=est, tags=[TAG, *tags], stim=stim,
                qtype="data_interpretation")


def both_ways(verdicts, reasons, right_verdict, right_reason, notes):
    """The four options of a two-by-two: each verdict with each reason, so that no part of the
    right answer recurs more than any other. ``notes(verdict, reason)`` explains a wrong one."""
    options = [(f"{v}, because {r}", notes(v, r)) for v in verdicts for r in reasons]
    right = f"{right_verdict}, because {right_reason}"
    return right, [o for o in options if o[0] != right]


def course(exam_id, *rows):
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
    "psy_perception": ("Signal detection and Weber's law", "In a detection task there are four outcomes: hits, misses, false alarms and correct rejections. Someone who says “yes” readily has more hits and more false alarms.",
                       ["Hit rate: “yes” answers on trials with a signal. False alarm rate: “yes” answers on trials without.", "Weber's law: the just noticeable difference is a constant proportion of the starting value."]),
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
    "atomic_structure_trends": ("Photoelectron spectra", "Each peak is a sublevel. Its height gives the number of electrons and its position how tightly they are held.",
                                ["Highest binding energy: 1s, closest to the nucleus.", "Add up the electrons to identify the element.", "One more proton moves every peak to higher energy."]),
    "mechanisms_energy": ("Reading an energy profile", "The peak sets the rate, and the two ends set ΔH.",
                          ["Activation energy: peak minus starting level.", "ΔH: products minus reactants.", "A catalyst lowers the peak for both directions and leaves the ends, and K, unchanged."]),
    "calorimetry": ("Heating curves", "Heat raises the temperature on the sloping parts of the curve and changes the state on the flat parts.",
                    ["Lower flat part: melting. Upper flat part: boiling.", "For one mole, the length of a flat part is the enthalpy of that change.", "On a flat part potential energy rises; average kinetic energy does not."]),
    "buffers_titrations": ("Reading a titration curve", "Find the steepest part first. Its middle is the equivalence point, where moles of base equal moles of acid.",
                           ["Halfway to the equivalence point of a weak acid, pH = pKa.", "Weak acid with strong base: pH above 7 at the equivalence point.", "Strong acid with strong base: pH 7 there."]),
}


def load():
    from . import ap_data_bio, ap_data_chem, ap_data_psych, ap_data_social  # noqa: F401  (each fills DATA)
    return DATA
