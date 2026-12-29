"""AP Chemistry: hand-written questions for topics that had few or none, by topic code.

The format is described in topics.py; the computed families are in topics_apchem.py. Data that belong
to a named real substance were looked up (``docs/fact-checks/v321-apchem.md``); substances called X, Q or
Gas 1 are invented. Numbers that a right answer rests on are worked out again in
``tools/tests/test_topics_apchem.py``.
"""
from __future__ import annotations

from . import figures as F
from .topics import figure, table

BOND, IMF, GAS, SOL = "bonding_solids", "intermolecular_forces", "gases", "solutions_spectroscopy"
STO, RXN, MECH, CAL, ENT, CELL = "stoichiometry", "reaction_types", "mechanisms_energy", "calorimetry", "entropy_free_energy", "electrochemistry"


def one(id, tier, skill, sub, prompt, right, wrong, why, source=None):
    """A question that stands alone."""
    return {"id": id, "difficulty": tier, "source": source, "questions": [(skill, sub, prompt, right, wrong, why)]}


def notes(title, *paragraphs):
    """A short account of an experiment, written for the app."""
    return {"type": "passage", "title": title, "text": "\n\n".join(paragraphs)}


def _ionic_layer():
    els, step, x0, y0 = [], 34, 65, 24
    for r in range(4):
        for c in range(6):
            x, y = x0 + c * step, y0 + r * step
            els.append(F.circle(x, y, 11, "+") if (r + c) % 2 == 0 else F.circle(x, y, 16, "−"))
    return figure(F.diagram(els, height=150, caption="One layer of an ionic crystal", alt="Four rows of six circles. Small circles marked + and large circles marked − take turns along every row and down every column."))


def _three_states():
    return figure(F.particles([("Box 1", {"Particle": 14}), ("Box 2", {"Particle": 15}, "grid"), ("Box 3", {"Particle": 14}, "bottom")], seed=7))


def _real_gases():
    one_ = [(0, 1.0), (100, 0.85), (200, 0.75), (300, 0.70), (400, 0.76), (500, 0.88), (600, 1.00), (700, 1.13), (800, 1.25)]
    two = [(0, 1.0), (200, 1.12), (400, 1.24), (600, 1.36), (800, 1.48)]
    return figure(F.graph("PV ÷ RT for one mole of three gases at one temperature", "Pressure (atm)", "PV/RT", (0, 800, 100), F.axis(0.6, 1.6, 0.1),
                          lines=[F.line("Ideal gas", [(0, 1.0), (800, 1.0)], style="dotted"), F.line("Gas 1", one_, curve=True), F.line("Gas 2", two, style="dashed")], legend=True,
                          alt="For an ideal gas the line stays at 1.0. Gas 1 falls from 1.0 at 0 atm to a lowest value of 0.70 at 300 atm, returns to 1.0 at 600 atm and reaches 1.25 at 800 atm. Gas 2 rises steadily from 1.0 at 0 atm to 1.24 at 400 atm and 1.48 at 800 atm."))


def _galvanic():
    R, S, T = F.rect, F.segment, F.text
    els = [R(30, 78, 90, 70, r=4), R(180, 78, 90, 70, r=4), S((30, 100), (120, 100), dashed=True), S((180, 100), (270, 100), dashed=True),
           R(56, 52, 14, 78, fill="ink"), R(230, 52, 14, 78, fill="ink"), T(42, 62, "Zn", size="m"), T(258, 62, "Cu", size="m"),
           S((63, 52), (63, 20)), S((63, 20), (134, 20)), S((166, 20), (237, 20)), S((237, 20), (237, 52)), F.circle(150, 20, 16, "V"),
           F.polyline([(96, 124), (96, 60), (204, 60), (204, 124)], line_width=6), T(150, 72, "Salt bridge", size="s"), T(92, 140, "Zn 2+", size="s"), T(206, 140, "Cu 2+", size="s")]
    return figure(F.diagram(els, height=156, caption="A galvanic cell",
                            alt="Two beakers joined by a salt bridge. The left one holds a zinc electrode in a solution of zinc ions, the right one a copper electrode in a solution of copper(II) ions. A wire with a voltmeter joins the two electrodes."))


SETS = {"apchem": [
    # ------------------------------------------------------------------ 2.3 Structure of ionic solids
    {"id": "ionic-layer", "difficulty": "medium", "source": _ionic_layer(), "questions": [
        (BOND, "solids", "The drawing shows one layer of an ionic crystal. Why do the ions settle into this pattern?",
         "It keeps opposite charges close together and like charges farther apart",
         [("It lets each positive ion share a pair of electrons with every ion that touches it", "Sharing pairs is covalent bonding. Here whole ions attract one another."),
          ("It leaves the largest gaps, so that the ions have room to move about", "The ions of a solid stay in place, and the pattern packs them closely."),
          ("It places every ion beside others of its own kind, which bond together", "Look at any circle: its nearest neighbors carry the opposite charge.")],
         "Each ion is surrounded by ions of the opposite charge. That makes the attractions as large as possible and the repulsions as small as possible."),
        (BOND, "solids", "A blow pushes the top row one place to the right. What happens to the crystal, and why?",
         "It splits, because ions of like charge now face each other",
         [("It splits, because the blow has knocked electrons off the ions", "The ions keep their charges. It is their positions that have changed."),
          ("It bends, because the row is just as strongly held in its new place", "In the new place each ion of the row sits above one of the same charge."),
          ("It bends, because the ions are held by a shared sea of electrons", "That is the bonding of metals, and it is why metals bend.")],
         "One place to the right, every + in the top row stands above a + and every − above a −. The repulsion pushes the rows apart."),
        (BOND, "solids", "What does this drawing leave out about the real crystal?",
         "Each ion is also attracted to ions in the layers above and below it",
         [("Each ion is joined to one partner, so the crystal is made of separate pairs", "No ion has a single partner. It attracts all of the opposite ions around it."),
          ("The ions change places all the time, even when the crystal is cold", "In a solid the ions vibrate about fixed places."),
          ("The gaps between the ions are filled with electrons that move freely", "That is a picture of a metal. In an ionic solid the electrons belong to the ions.")],
         "The pattern goes on in three dimensions. A drawing of one layer cannot show the neighbors in front and behind."),
    ]},
    one("magnesium-chloride-picture", "easy", BOND, "solids", "Which description fits a sample of solid magnesium chloride, MgCl₂?",
        "Mg²⁺ ions and twice as many Cl⁻ ions, in a pattern that repeats",
        [("Mg²⁺ ions and an equal number of Cl⁻ ions, in a pattern that repeats", "Then the solid would carry a positive charge. Two Cl⁻ balance each Mg²⁺."),
         ("Separate MgCl₂ molecules, held to one another by weak attractions", "A metal and a nonmetal form ions, and the ions build one large lattice."),
         ("Rows of magnesium atoms, with Cl₂ molecules in the spaces between them", "That would be a mixture of the two elements, not the compound.")],
        "MgCl₂ is ionic. Its formula gives the ratio of the ions in the crystal: one Mg²⁺ for every two Cl⁻."),
    one("formula-of-a-salt-crystal", "easy", BOND, "solids", "A crystal of table salt contains no NaCl molecules. What does the formula NaCl tell us about the crystal?",
        "It holds one Na⁺ ion for every Cl⁻ ion",
        [("Each Na⁺ ion touches only one Cl⁻ ion", "In the crystal each Na⁺ touches several Cl⁻ ions."), ("It holds equal masses of sodium and chlorine", "A chloride ion is heavier than a sodium ion. The numbers are equal, not the masses."),
         ("Its smallest crystals are made of two ions", "Even a tiny crystal holds a huge number of ions of each kind.")],
        "For an ionic solid the formula gives the simplest ratio of the ions, not the make-up of a molecule."),
    one("sodium-oxide-to-magnesium-oxide", "hard", BOND, "solids", "A student has a model of solid Na₂O and wants to turn it into a model of solid MgO. Apart from the size of the ions, what must change?",
        "Half of the positive ions are taken out, and those that stay are 2+",
        [("Half of the positive ions are taken out, and those that stay are 1+", "Then the charges no longer balance: one O²⁻ needs a total of 2+."),
         ("The number of positive ions stays the same, and each becomes 2+", "Then there would be 4+ for every 2−. The solid must be neutral."),
         ("Half of the oxide ions are taken out, and the positive ions become 2+", "That would leave two ions of 2+ for half an O²⁻.")],
        "Na₂O has two Na⁺ for each O²⁻. MgO has one Mg²⁺ for each O²⁻, so half as many positive ions with twice the charge keep the solid neutral."),

    # ------------------------------------------------------------------ 3.3 Solids, liquids and gases
    {"id": "three-states", "difficulty": "easy", "source": _three_states(), "questions": [
        (IMF, "imf_properties", "The boxes show one substance as a solid, a liquid and a gas. Which box shows the liquid, and how can you tell?",
         "Box 3: the particles are in contact, but not in a regular pattern",
         [("Box 2: the particles are in contact, and in a regular pattern", "A regular pattern belongs to a crystalline solid."), ("Box 1: the particles are free to move, and they fill the box", "A gas fills its container. A liquid keeps its volume and lies at the bottom."),
          ("Box 3: the particles are far apart, but gravity holds them down", "The particles at the bottom of Box 3 touch one another.")],
         "In a liquid the particles stay in contact but slide past one another, so it takes the shape of the bottom of its container."),
        (IMF, "imf_properties", "The solid and the liquid have nearly the same density, but the gas has a much lower one. What in the boxes explains this?",
         "The particles touch in Boxes 2 and 3 and are far apart in Box 1",
         [("The particles are larger in Boxes 2 and 3 than they are in Box 1", "Particles do not change size when a substance changes state."), ("The particles in Box 1 have lost mass by moving around so quickly", "Motion does not change the mass of a particle."),
          ("The particles in Boxes 2 and 3 are heavier because they are packed", "Each particle has the same mass in every state. More of them fit in the same volume.")],
         "Density is mass divided by volume. In the solid and the liquid the particles are in contact, so equal volumes hold about equal numbers of them. In the gas most of the volume is empty."),
        (IMF, "imf_properties", "How does the motion of the particles in Box 2 differ from that in Box 3?",
         "In Box 2 they vibrate in place; in Box 3 they also move past one another",
         [("In Box 2 they are at rest; in Box 3 they vibrate in place", "Particles are never at rest at ordinary temperatures, and those of a liquid change places."), ("In Box 2 they move past one another; in Box 3 they vibrate in place", "It is the other way round. Particles in a crystal keep their places."),
          ("In both boxes they are at rest until the substance is heated", "The particles of every sample are in constant motion.")],
         "The particles of a solid shake about fixed positions. Those of a liquid are in contact too, but they keep changing neighbors, which is why a liquid flows."),
    ]},
    one("glass-is-amorphous", "medium", IMF, "imf_properties", "Glass is an amorphous solid; quartz is a crystal. Both are mostly silicon and oxygen. How does the arrangement of the atoms in glass differ from that in quartz?",
        "The atoms of glass are held in place, but in no pattern that repeats",
        [("The atoms of glass flow past one another, only far more slowly than in water", "In an amorphous solid the atoms keep their places, as in a crystal."), ("The atoms of glass form a pattern that repeats, with wider gaps", "Amorphous means that there is no regular pattern."),
         ("The atoms of glass are far apart, as they are in a gas under pressure", "The atoms of a solid are in close contact, whether or not it is crystalline.")],
        "In both solids the atoms can only vibrate. In a crystal their arrangement repeats in three dimensions; in an amorphous solid it does not."),
    one("steam-from-a-spoonful", "medium", IMF, "imf_properties", "At 100°C and 1.0 atm, 18 g of liquid water takes up about 19 mL. The same 18 g of steam takes up about 31 L. What fills the extra space?",
        "Nothing: the molecules of the steam are far apart",
        [("Air, which mixes with the water as it boils", "The 31 L is the volume of the steam alone."), ("The molecules, which swell when they are heated", "A molecule stays the same size. The distances between molecules grow."), ("Hydrogen and oxygen gas made from the water", "Boiling does not break the O–H bonds. Steam is still H₂O.")],
        "Boiling overcomes the attractions between the molecules. They spread out until the steam is mostly empty space, more than a thousand times the volume of the liquid."),
    one("three-molar-volumes", "hard", IMF, "imf_properties", "The table gives the volume of one mole of substance Q in its three states. A piston presses equally hard on a sample of each. Which sample shrinks the most, and why?",
        "Sample 3, because most of its volume is empty space",
        [("Sample 3, because its particles are soft and easy to flatten", "The particles do not change. They are pushed closer together."), ("Sample 2, because its particles can slide out of the way", "Particles that slide are still in contact, so there is little room to press them closer."),
         ("Sample 1, because its particles are packed in neat rows", "Particles in rows already touch, so a solid can hardly be compressed.")],
        "Samples 1 and 2, the solid and the liquid, have almost the same volume because their particles are in contact. One mole of Sample 3 takes up about a thousand times as much, so it is the gas, and its particles can be pushed closer together.",
        table("One mole of substance Q", ["", "Volume (cm³)"], [["Sample 1", "24.6"], ["Sample 2", "28.1"], ["Sample 3", "24,900"]])),

    # ------------------------------------------------------------------ 3.6 Deviations from the ideal gas law
    {"id": "two-real-gases", "difficulty": "hard", "source": _real_gases(), "questions": [
        (GAS, "kinetic_molecular_theory", "How does the volume of one mole of Gas 1 at 300 atm compare with that of an ideal gas at the same pressure and temperature?",
         "It is smaller, because the particles of Gas 1 attract one another",
         [("It is smaller, because the particles of Gas 1 take up space", "Space taken up by the particles makes the volume larger, not smaller."), ("It is larger, because the particles of Gas 1 take up space", "At 300 atm the curve is at 0.70, below 1. The volume is smaller than ideal."),
          ("It is larger, because the particles of Gas 1 attract one another", "At 300 atm the curve is at 0.70, below 1. Attractions pull the particles closer.")],
         "At a given pressure PV/RT is proportional to V. A value of 0.70 means that the gas takes up 70% of the ideal volume, because attractions draw its particles together."),
        (GAS, "kinetic_molecular_theory", "At 800 atm both real gases lie above the line of the ideal gas. What explains this?",
         "The particles are so crowded that their own volume matters",
         [("The particles are so crowded that they attract one another more", "Attractions pull the curve below 1."), ("The particles are so crowded that some of them break apart", "No reaction takes place. The amount of gas is still one mole."),
          ("The particles are so crowded that they move much faster", "Speed depends on temperature, which is the same for all points.")],
         "The ideal gas law treats particles as points. When they are pressed close together the space they fill cannot be squeezed away, so the volume stays larger than the law predicts."),
        (GAS, "kinetic_molecular_theory", "Which of the two gases has the stronger attractions between its particles, and what in the graph shows it?",
         "Gas 1, because its curve dips far below that of the ideal gas",
         [("Gas 1, because its curve ends above that of the ideal gas", "That shows the volume of the particles, and Gas 2 ends even higher."), ("Gas 2, because its curve is the higher one at every pressure", "A higher curve means a larger volume. Attractions make the volume smaller."),
          ("Gas 2, because its curve never comes back to that of the ideal gas", "A curve that never falls below 1 is a sign of weak attractions.")],
         "Attractions make the volume smaller than ideal and pull PV/RT below 1. Only the curve of Gas 1 falls below 1."),
    ]},
    one("which-gas-is-least-ideal", "easy", GAS, "kinetic_molecular_theory", "Samples of He, H₂, CH₄ and NH₃ are at the same temperature and the same high pressure. Which gas should differ most from an ideal gas?",
        "NH₃, because its molecules form hydrogen bonds",
        [("He, because its particles are the smallest", "Small particles with very weak attractions make helium nearly ideal."), ("H₂, because its molecules are the lightest", "Light molecules are fast at a given temperature, and H₂ molecules attract one another only weakly."),
         ("CH₄, because its molecules hold the most atoms", "CH₄ is nonpolar, so its attractions are weaker than those of polar NH₃.")],
        "The stronger the attractions between its particles, the more a gas differs from the ideal model. Only NH₃ is polar with H bonded to N."),
    one("pressure-below-ideal", "medium", GAS, "kinetic_molecular_theory", "One mole of a gas in a 1.00 L flask at 300 K should have a pressure of 24.6 atm by the ideal gas law. The gauge reads 20.4 atm. Which explanation fits?",
        "Attractions between the particles weaken their blows on the walls",
        [("The particles take up part of the flask, which leaves them less room", "That would make the pressure higher than the ideal value."), ("The particles lose energy at each collision, so the gas slowly cools", "Collisions do not use up kinetic energy, and the temperature is 300 K."),
         ("The particles are too heavy to reach the walls as often as they should", "The ideal gas law holds for heavy and light particles alike.")],
        "A particle about to hit the wall is pulled back by the ones behind it, so it strikes less hard. The measured pressure is below nRT/V."),
    one("cooling-toward-condensation", "medium", GAS, "kinetic_molecular_theory", "A gas follows the ideal gas law well at 400 K. As it is cooled toward its boiling point, it follows the law less and less well. Why?",
        "Slower particles are held back more by the attractions between them",
        [("The attractions between the particles grow stronger as the gas gets colder", "The attractions are the same. The particles have less kinetic energy to overcome them."), ("The particles shrink as they lose energy, so the gas takes up less space", "The size of a particle does not depend on the temperature."),
         ("The particles stop colliding with the walls once they are moving slowly", "They hit the walls less often, but they still hit them.")],
        "The ideal model leaves attractions out. That does little harm while the particles are fast, but near the boiling point the attractions are about to pull them into a liquid."),

    # ------------------------------------------------------------------ 3.9 Separating mixtures
    {"id": "distilling-three-liquids", "difficulty": "medium", "source": table("Three liquids that mix completely", ["Liquid", "Boiling point (°C)"], [["Pentane, C₅H₁₂", 36], ["Hexane, C₆H₁₄", 69], ["Octane, C₈H₁₈", 126]]), "questions": [
        (IMF, "imf_properties", "A mixture of the three liquids is heated slowly, and the vapor is led away and cooled. Which liquid is collected first, and why?",
         "Pentane, because its molecules attract one another the least",
         [("Pentane, because the bonds inside its molecules are the weakest", "Boiling leaves the bonds inside the molecules whole. It separates molecules from one another."), ("Octane, because its molecules attract one another the most", "Stronger attractions make a liquid boil later, not sooner."),
          ("Octane, because its molecules are the heaviest and sink to the bottom", "The liquids are mixed evenly, and the heaviest molecules are the last to escape.")],
         "The shorter the molecule, the weaker its dispersion forces and the higher its vapor pressure. Pentane escapes most easily, so the first vapor is mostly pentane."),
        (IMF, "imf_properties", "A thermometer stands in the vapor. It stays near 36°C while the pentane distills. When the pentane is gone, at what temperature does the reading settle next?",
         "Near 69°C, while the hexane distills", [("Near 36°C, until all three liquids are gone", "The reading holds at 36°C only while there is pentane to boil off."), ("Near 98°C, halfway between the other two liquids", "The liquids are separated one after another. They do not boil together at an average."),
                                                     ("Near 126°C, the boiling point of the last liquid", "Hexane boils at 69°C, so it leaves before the octane.")],
         "Each liquid in turn makes up most of the vapor and holds the temperature near its own boiling point: pentane, then hexane, then octane."),
        (IMF, "imf_properties", "Why can the three liquids not be separated by pouring the mixture through a filter?",
         "They are mixed molecule by molecule, and all of the molecules pass through",
         [("The attractions between the molecules are too strong for the paper to break", "A filter does not break attractions. It stops pieces that are too large for its holes."), ("The liquids evaporate from the paper before they can drip through it", "Some may evaporate, but the rest passes through as the same mixture."),
          ("The octane molecules block the holes, so none of the liquid gets through", "All three kinds of molecule are far smaller than the holes in filter paper.")],
         "A filter separates solid pieces from a liquid. In a solution the parts are single molecules or ions, which are much smaller than the holes."),
    ]},
    {"id": "thin-layer-plate", "difficulty": "hard", "source": table("Spots on a polar plate, run with a nonpolar solvent that moved 8.0 cm", ["Spot", "Distance (cm)"], [["A", "6.4"], ["B", "4.0"], ["C", "1.2"], ["Unknown, 1st", "6.4"], ["Unknown, 2nd", "1.2"]]), "questions": [
        (IMF, "imf_properties", "Compounds A, B and C were each spotted on the same plate. Which one is the most polar, and what shows it?",
         "C, because the polar plate held it back the most", [("C, because the solvent carried it only a short way, so it is the heaviest", "How far a spot moves depends on its attractions to the plate and the solvent, not on its mass."),
                                                                  ("A, because it moved the farthest from its starting point", "Moving far means that A prefers the nonpolar solvent to the polar plate."), ("A, because the polar plate pushed it along the fastest", "The plate only holds compounds back. The solvent carries them.")],
         "The plate is polar and the solvent is nonpolar. The more polar a compound, the more strongly it is held by the plate, and C moved the least."),
        (IMF, "imf_properties", "The unknown sample gave two spots. What does the sample contain?",
         "A and C, but no B", [("A and C, and also B", "No spot appeared at 4.0 cm, where B belongs."), ("B alone, split into two parts", "A pure compound gives one spot, and B moves 4.0 cm."), ("Two new compounds, neither A nor C", "The two spots moved exactly as far as A and C did on the same plate.")],
         "On the same plate with the same solvent a compound always moves the same share of the way. The spots at 6.4 and 1.2 cm match A and C."),
        (IMF, "imf_properties", "The ratio of a spot's distance to the solvent's is called Rf. The plate is run again until the solvent has moved 12.0 cm. Where should the spot of B be?",
         "6.0 cm from the start, because its Rf is still 0.50", [("4.0 cm from the start, because its distance does not change", "The distance grows with the solvent's. The ratio stays the same."), ("8.0 cm from the start, because every spot moves 4.0 cm more", "The spot moves half as far as the solvent, so 4.0 cm more solvent moves it 2.0 cm."),
                                                                     ("3.0 cm from the start, because its Rf has fallen to 0.25", "Rf depends on the compound, the plate and the solvent, and none of them has changed.")],
         "Rf of B = 4.0 ÷ 8.0 = 0.50. When the solvent has moved 12.0 cm, B has moved 0.50 × 12.0 = 6.0 cm."),
    ]},
    one("sand-salt-water", "easy", IMF, "imf_properties", "A beaker holds sand, table salt and water. How can all three be separated and kept?",
        "Filter off the sand, then distill the water away from the salt",
        [("Filter off the salt, then distill the water away from the sand", "Dissolved salt passes through a filter. Sand does not dissolve, so the filter stops it."), ("Distill the water away, then filter the sand from the dry salt", "Two dry solids cannot be separated with a filter."),
         ("Let the sand settle, then filter the water away from the salt", "The salt is dissolved, so it goes through the filter with the water.")],
        "A filter stops the sand, which does not dissolve. The dissolved ions pass through with the water. Distilling boils off the water, which can be collected, and leaves the salt."),
    one("dyes-that-run-together", "hard", IMF, "imf_properties", "Two dyes are spotted on polar paper. In water, both of them travel at the front of the solvent and do not separate. What change is most likely to separate them?",
        "Use a less polar solvent, so that the paper can hold them back",
        [("Use a longer strip of paper, so that the solvent travels farther", "Both dyes would still travel at the front, however long the strip is."), ("Use a more polar solvent, so that the dyes are carried more easily", "They are already carried as fast as the solvent moves. They need to be held back."),
         ("Use a larger spot of each dye, so that they are easier to tell apart", "The size of a spot does not change how far the dye travels.")],
        "A dye that travels at the front is attracted to the solvent far more than to the paper. In a less polar solvent the paper competes better, and it holds the more polar dye back more."),

    # ------------------------------------------------------------------ 4.1 Physical and chemical changes: the evidence
    {"id": "four-observations", "difficulty": "medium", "source": notes("Four experiments", "Experiment 1. Solid iodine is warmed in a flask. A violet vapor fills the flask, and dark crystals form again on the cold lid.",
        "Experiment 2. Two colorless solutions, one of Pb(NO₃)₂ and one of KI, are mixed. A bright yellow solid forms.",
        "Experiment 3. Blue crystals of CuSO₄·5H₂O are heated in a tube. They turn into a white powder, and drops of water collect on the glass.",
        "Experiment 4. Sugar is stirred into water. The crystals disappear. They come back when the water has evaporated."), "questions": [
        (RXN, "reaction_types", "Which two experiments show physical changes only?", "Experiments 1 and 4",
         [("Experiments 1 and 3", "In Experiment 3 the solid gives off water and becomes a different compound."), ("Experiments 2 and 4", "In Experiment 2 a new substance forms that was in neither solution."), ("Experiments 2 and 3", "In both of these, substances with a new composition are formed.")],
         "In Experiment 1 iodine changes state and back. In Experiment 4 sugar mixes with water and can be recovered unchanged. In 2 and 3 new substances form."),
        (RXN, "reaction_types", "What is the best evidence that a chemical change takes place in Experiment 2?", "A solid appears that was not in either of the solutions",
         [("The total mass is the same before and after mixing", "Mass is conserved in every change, physical or chemical."), ("The mixture has a larger volume than either solution", "Any two solutions poured together take up more space than one."), ("Both solutions were clear and colorless to begin with", "That tells us about the starting solutions, not about a change.")],
         "A yellow solid that does not dissolve means that ions from the two solutions have combined into a new compound, PbI₂."),
        (RXN, "reaction_types", "A student says that Experiment 3 is only a change of color, so it is a physical change. Which observation is the strongest evidence against this?", "Water leaves the solid, so its composition has changed",
         [("The solid has to be heated before anything happens to it", "Melting and boiling need heat as well, and they are physical changes."), ("The powder has smaller grains than the blue crystals had", "Grinding a solid makes smaller grains without making a new substance."), ("The white powder is still a solid when the tube has cooled", "A physical and a chemical change can both leave a solid behind.")],
         "The white solid is CuSO₄ and the drops are H₂O. The blue compound, CuSO₄·5H₂O, has been turned into two substances with other compositions."),
    ]},
    one("rust-or-steam", "easy", RXN, "reaction_types", "Which of these is a chemical change?", "An iron nail rusts", [("A puddle dries up", "The water turns to vapor, but it is still H₂O."), ("Dry ice turns to gas", "Solid CO₂ becomes gaseous CO₂: a change of state."), ("Sugar dissolves in tea", "The sugar molecules spread out in the water, unchanged.")],
        "Rust is a new substance, made when iron reacts with oxygen and water. In the other three changes the substance keeps its composition."),
    one("four-kinds-of-bubbles", "easy", RXN, "reaction_types", "Bubbles form in each of these cases. In which one are they evidence of a chemical change?", "An antacid tablet containing NaHCO₃ fizzes in acid",
        [("Water boils hard in a pan on the stove", "The bubbles are water vapor, the same substance as the liquid."), ("Soda fizzes when its bottle is opened", "The CO₂ was already there, dissolved. It comes out when the pressure drops."), ("Cold tap water left in a warm room forms bubbles", "Air that was dissolved in the water comes out as it warms.")],
        "The CO₂ from the tablet is made on the spot: HCO₃⁻ reacts with H⁺ to give CO₂ and H₂O. In the other cases no new substance forms: dissolved gas escapes, or water turns into vapor."),
    one("warmth-when-steam-condenses", "medium", RXN, "reaction_types", "When steam condenses on a cold window, the glass warms up. A student concludes that a chemical reaction has taken place, because heat was given off. What is wrong with this reasoning?",
        "A change of state also gives off or takes in heat", [("Chemical reactions always take in heat; they never give it off", "Burning gives off a great deal of heat."), ("The heat came from the glass and not from the steam", "The glass got warmer, so it received heat."), ("Heat is evidence only if a flame or a spark can be seen", "Many reactions give off heat with no flame, such as an acid with a base.")],
        "Giving off heat is a possible sign of a reaction, not proof. Condensing releases energy as molecules come together, and the drops are still H₂O."),
    one("two-heated-liquids", "hard", RXN, "reaction_types", "Liquid X boils away completely at 78°C. Its vapor is cooled, and the liquid that forms boils at 78°C again. Liquid Y, when heated, gives off a gas and leaves a black solid. The gas, when cooled, does not turn back into Y. What do the tests show?",
        "X changed only its state; Y turned into new substances", [("X turned into new substances; Y changed only its state", "X came back with the same boiling point. Y did not come back at all."), ("X and Y both changed only their state", "Y left a solid and a gas that do not recombine, so its composition changed."), ("X and Y both turned into new substances", "The condensed liquid behaves exactly like X, so it is X.")],
        "The same boiling point before and after shows that X is unchanged. Y gave two products, neither of which is Y, so it decomposed."),

    # ------------------------------------------------------------------ 4.4 Physical and chemical changes: which attractions
    {"id": "three-processes-of-water-and-salt", "difficulty": "hard", "source": table("Enthalpy changes at 25°C (kJ/mol)", ["Process", "ΔH°"], [["1. H₂O(l) → H₂O(g)", "+44"], ["2. H₂O(g) → H₂(g) + ½O₂(g)", "+242"], ["3. NaCl(s) → Na⁺(aq) + Cl⁻(aq)", "+4"]]), "questions": [
        (RXN, "reaction_types", "Why does Process 2 take so much more energy than Process 1?", "Process 2 breaks covalent bonds; Process 1 only separates molecules",
         [("Process 2 separates molecules; Process 1 breaks covalent bonds", "It is the other way round: boiled water is still made of H₂O molecules."), ("Process 2 starts from a gas, and gases take more energy to change", "What matters is which attractions are overcome, not the state at the start."),
          ("Process 2 makes two products, and each of them takes in heat of its own", "Forming H₂ and O₂ gives energy back. The cost is in breaking the O–H bonds.")],
         "In Process 1 the hydrogen bonds between molecules are overcome. In Process 2 the O–H bonds inside the molecules are broken, and new bonds in H₂ and O₂ give back only part of that energy."),
        (RXN, "reaction_types", "Chemists do not all agree on whether Process 3 is a physical or a chemical change. Which pair of facts gives each side its argument?", "Ionic bonds are broken, but the same ions are there before and after",
         [("Covalent bonds are broken, but the same molecules are there before and after", "NaCl is ionic. It has neither covalent bonds nor molecules."), ("New ionic bonds are formed, but the ions lose their charges in the water", "The ions keep their charges, and in the solution they are apart."),
          ("Heat is taken in, but the mass of the salt and the water stays the same", "Both of these are true of physical and of chemical changes, so they settle nothing.")],
         "Breaking bonds is typical of a chemical change. Yet no new substance appears, and evaporating the water gives the salt back, as after a physical change."),
        (RXN, "reaction_types", "The ions in NaCl attract one another strongly. Why does Process 3 need so little energy?", "Attractions between the ions and water give back almost as much",
         [("The ions leave the crystal in pairs, so few attractions are broken", "The ions separate completely in the solution."), ("The energy is supplied by breaking the O–H bonds of the water", "Those bonds are not broken, and breaking bonds takes in energy."), ("The attractions in a crystal grow weak at 25°C, well below its melting point", "The attractions are as strong as ever. That is why NaCl melts only at 801°C.")],
         "Pulling the ions apart takes a lot of energy, but each ion is then surrounded by water molecules. The ion–dipole attractions release nearly the same amount."),
    ]},
    one("what-breaks-when-water-boils", "easy", RXN, "reaction_types", "Which attractions are overcome when water boils?", "The hydrogen bonds between H₂O molecules", [("The O–H bonds inside H₂O molecules", "Steam is made of whole H₂O molecules, so these bonds are not broken."), ("The ionic bonds between H⁺ and OH⁻ ions", "Liquid water is made of molecules, with very few ions."), ("The double bonds between O atoms", "H₂O has no bond between two oxygen atoms.")],
        "Boiling is a physical change. The molecules move apart, and only the attractions between them are overcome."),
    one("burning-or-liquefying-methane", "medium", RXN, "reaction_types", "Methane can be cooled until it turns to liquid, or it can be burned. What happens to the particles when it burns that does not happen when it turns to liquid?", "Bonds inside the molecules break, and new bonds form",
        [("The molecules move closer together and slow down", "That is what happens when a gas is cooled and turns to liquid."), ("The molecules give off energy to their surroundings", "Both changes give off energy."), ("The dispersion forces between the molecules are overcome", "Those forces draw the molecules together in the liquid. Overcoming them is what boiling does.")],
        "Burning turns CH₄ and O₂ into CO₂ and H₂O, so C–H and O=O bonds break and C=O and O–H bonds form. In liquid methane the molecules are still CH₄."),
    one("dry-ice-molecules", "easy", RXN, "reaction_types", "Dry ice, solid CO₂, turns directly into a gas. Which description fits the particles afterward?", "Whole CO₂ molecules that are far apart", [("Whole CO₂ molecules with longer bonds", "The bonds inside the molecules do not change; the molecules move away from one another."), ("Carbon atoms and O₂ molecules", "That would need the bonds of CO₂ to break, which is a chemical change."), ("Separate C atoms and O atoms", "That would need the bonds of CO₂ to break, which is a chemical change.")],
        "A change of state overcomes the attractions between molecules and leaves each molecule as it was."),

    # ------------------------------------------------------------------ 4.6 Titration
    {"id": "three-trials", "difficulty": "medium", "source": table("Titrating 20.0 mL samples of HCl with 0.100 M NaOH: buret readings (mL)", ["", "Trial 1", "Trial 2", "Trial 3"], [["Start", "0.30", "1.20", "0.85"], ["End", "26.10", "25.15", "24.90"]]), "questions": [
        (STO, "stoichiometry", "Which trial should be left out of the average, and why?", "Trial 1, because it used nearly 2 mL more than the others",
         [("Trial 2, because its buret did not start near zero", "Only the difference between the two readings matters, not where they start."), ("Trial 3, because it used the smallest amount of base", "It used 24.05 mL, within 0.1 mL of Trial 2."), ("None, because an average needs as many trials as possible", "A trial that clearly went wrong makes the average worse. Trials 2 and 3 agree.")],
         "The volumes used are 25.80, 23.95 and 24.05 mL. Two of them agree closely; in the first the student probably went past the endpoint."),
        (STO, "stoichiometry", "Use the average of the two trials that agree. What is the concentration of the HCl?", "0.120 M", [("0.0833 M", "Divide the moles of NaOH by the volume of the acid, not the other way round."), ("0.123 M", "That includes the first trial, which does not agree with the others."), ("0.100 M", "That is the concentration of the NaOH. More base than acid was needed.")],
         "The average volume is 24.00 mL. That is 0.0240 L × 0.100 M = 0.00240 mol of NaOH, which reacts with 0.00240 mol of HCl. 0.00240 mol ÷ 0.0200 L = 0.120 M."),
        (STO, "stoichiometry", "The indicator is colorless in acid and pink in base. At the endpoint the solution stays faintly pink. What does the flask contain now?", "Salt, water and a tiny amount of extra NaOH", [("Salt, water and a tiny amount of extra HCl", "With acid left over, the indicator would still be colorless."), ("Equal amounts of HCl and NaOH, not yet reacted", "HCl and NaOH react as soon as they meet. They cannot both be left."), ("Only the indicator, since the acid and base are used up", "The reaction makes water and leaves Na⁺ and Cl⁻ in solution.")],
         "The indicator turns pink when all of the acid has reacted and the next fraction of a drop of base is left over. The Na⁺ and Cl⁻ ions stay in solution."),
    ]},
    one("equivalence-or-endpoint", "easy", STO, "stoichiometry", "What is the difference between the equivalence point and the endpoint of a titration?", "At the equivalence point the reactants match; at the endpoint the indicator changes",
        [("At the endpoint the reactants match; at the equivalence point the indicator changes", "The two terms are switched."), ("At the equivalence point the reaction starts; at the endpoint it is complete", "The reaction starts with the first drop of titrant."), ("At the equivalence point the buret is full; at the endpoint it is empty", "Neither term has to do with how full the buret is.")],
        "At the equivalence point just enough titrant has been added to react with all of the analyte. The endpoint is what we see. A good indicator makes the two nearly the same."),
    one("ions-at-equivalence", "easy", STO, "stoichiometry", "HCl is titrated with NaOH. Which ions make up nearly all of the ions in the flask at the equivalence point?", "Na⁺ and Cl⁻", [("H⁺ and OH⁻", "These have combined to form water."), ("H⁺ and Cl⁻", "Those are the ions at the start, before any base is added."), ("Na⁺ and OH⁻", "OH⁻ would be left over only after the equivalence point.")],
        "Every H⁺ has met an OH⁻ and formed water. Na⁺ from the base and Cl⁻ from the acid are spectators and stay in solution."),
    one("chloride-with-silver", "medium", STO, "stoichiometry", "Chloride in water can be titrated with silver nitrate: Ag⁺ + Cl⁻ → AgCl(s). A 25.0 mL sample of well water needs 15.0 mL of 0.0200 M AgNO₃. What is the concentration of Cl⁻ in the water?", "0.0120 M", [("0.0333 M", "Divide the moles of Ag⁺ by the volume of the sample. The sample is larger than the titrant used, so the chloride is less concentrated."), ("0.0200 M", "The concentrations would be equal only if the volumes were."), ("0.00600 M", "One Ag⁺ reacts with one Cl⁻, so there is nothing to divide by 2.")],
        "15.0 mL × 0.0200 M = 0.300 mmol of Ag⁺, which reacts with 0.300 mmol of Cl⁻. 0.300 mmol ÷ 25.0 mL = 0.0120 M."),
    one("what-a-titration-needs", "hard", STO, "stoichiometry", "A student wants to measure the Fe²⁺ in a tablet by titration. Which property must the titrant have for the result to be right?", "It reacts completely with Fe²⁺, and with nothing else in the tablet",
        [("It reacts slowly with Fe²⁺, so that the endpoint is easy to catch", "A slow reaction makes the endpoint come too late. The reaction should be fast."), ("It has exactly the same concentration as the Fe²⁺ in the flask", "The titrant's concentration must be known, not equal. The Fe²⁺ is what is being measured."), ("It reacts with every substance in the tablet, so that none is missed", "Then the volume used would measure all of them together, not the Fe²⁺.")],
        "The amount of Fe²⁺ is worked out from the amount of titrant used. That is right only if all of the titrant went into one complete reaction with Fe²⁺, in a known ratio."),

    # ------------------------------------------------------------------ 5.5 Collisions
    one("reactions-per-collision", "medium", MECH, "collision_theory", "In a gas at room temperature each molecule collides billions of times a second, yet many gas mixtures react slowly. Why?", "Only a tiny share of the collisions has enough energy and the right orientation",
        [("The molecules bounce off one another before they can form a new bond", "They bounce because most collisions lack the energy, not because time runs out."), ("The products turn back into reactants as fast as they are formed", "That is true at equilibrium. It does not make the reaction slow at the start."), ("Most of the collisions are with the walls, where nothing can react", "Collisions between molecules are far more frequent, and they are the ones counted here.")],
        "A collision leads to reaction only if it has at least the activation energy and the molecules meet the right way round. For a high barrier that share is extremely small."),
    one("orientation-of-a-collision", "easy", MECH, "collision_theory", "NO reacts with O₃ to form NO₂ and O₂. A fast collision in which the oxygen end of NO strikes the O₃ has plenty of energy but gives no reaction. What is missing?", "The right orientation: the N atom has to meet the O₃",
        [("The right speed: the two molecules were moving too fast", "More energy makes a reaction more likely, not less."), ("The right number: a third molecule has to be there", "This is a reaction between two molecules."), ("The right place: they have to meet at the wall", "Gas molecules can react wherever they meet.")],
        "In NO₂ the new O atom is bonded to N. The N end of NO has to hit an O atom of the O₃ for that bond to form."),
    one("which-change-raises-collisions", "medium", MECH, "collision_theory", "A gas mixture reacts in a cylinder. The piston is pushed in at constant temperature, and the reaction speeds up. What has changed?", "The molecules collide more often",
        [("The molecules collide with more energy", "Their average kinetic energy depends on temperature, which is constant."), ("The activation energy has become smaller", "Pressure does not change the barrier. A catalyst does."), ("A larger share of the collisions succeeds", "That share depends on temperature and the barrier, and neither has changed.")],
        "In a smaller volume the same molecules are closer together, so there are more collisions each second. The energy of a typical collision is the same."),

    # ------------------------------------------------------------------ 5.11 Catalysis
    {"id": "iodide-and-peroxide", "difficulty": "medium", "source": table("A proposed mechanism for the breakdown of H₂O₂ with some KI in the solution", ["Step", "Equation"], [["1 (slow)", "H₂O₂ + I⁻ → H₂O + IO⁻"], ["2 (fast)", "H₂O₂ + IO⁻ → H₂O + O₂ + I⁻"]]), "questions": [
        (MECH, "mechanisms", "What is the role of I⁻ in this mechanism?", "A catalyst: it is used in step 1 and formed again in step 2", [("An intermediate: it is formed in step 1 and used up in step 2", "That describes IO⁻. I⁻ is there from the start."), ("A reactant: it is used in step 1 and does not come back", "Step 2 gives the I⁻ back."), ("A product: it is formed in step 2 and stays in the solution", "It was in the solution before the reaction began, so none is made overall.")],
         "The two steps add up to 2H₂O₂ → 2H₂O + O₂. I⁻ takes part but comes out unchanged, which is what a catalyst does."),
        (MECH, "mechanisms", "Which rate law does this mechanism predict?", "rate = k[H₂O₂][I⁻]", [("rate = k[H₂O₂]²", "Those are the reactants of the overall equation. The rate is set by the slow step."), ("rate = k[H₂O₂][IO⁻]", "Those are the reactants of the fast step, and IO⁻ is an intermediate."), ("rate = k[H₂O₂]²[I⁻]", "The second H₂O₂ reacts in the fast step, so it does not count.")],
         "Step 1 is slow and sets the rate. Its reactants are one H₂O₂ and one I⁻. A catalyst can appear in the rate law even though it is not in the overall equation."),
        (MECH, "mechanisms", "The amount of KI is doubled at the same temperature, with the same [H₂O₂]. What happens?", "The reaction is twice as fast, and the amount of O₂ made in the end is the same",
         [("The reaction is twice as fast, and twice as much O₂ is made in the end", "The O₂ comes from the H₂O₂, and its amount has not changed."), ("The reaction is just as fast, and twice as much O₂ is made in the end", "The rate law has [I⁻] in it, and the O₂ comes from the H₂O₂."), ("The reaction is just as fast, because a catalyst is not used up", "It is not used up, but more of it means more collisions in the slow step.")],
         "Rate = k[H₂O₂][I⁻], so doubling [I⁻] doubles the rate. The catalyst is not a source of oxygen, so the final amount depends only on the H₂O₂."),
    ]},
    {"id": "iron-surface", "difficulty": "hard", "source": notes("Making ammonia on iron", "Ammonia is made by passing nitrogen and hydrogen over solid iron: N₂ + 3H₂ → 2NH₃. The reaction takes place in four stages.",
        "1. N₂ and H₂ molecules stick to the surface of the iron.", "2. Their bonds break, and single N and H atoms are left bonded to the iron.", "3. The atoms join, one after another, into NH₃ molecules.", "4. The NH₃ leaves the surface, which is free again."), "questions": [
        (MECH, "collision_theory", "Nitrogen and hydrogen hardly react without the iron, because the N≡N bond is very strong. How does the iron help?", "It offers a path in which the bond breaks on the surface, with a lower barrier",
         [("It gives its own energy to the N₂ molecules, so that more of them can react", "A catalyst does not supply energy."), ("It makes the N≡N bond weaker in all of the N₂ gas around it", "Only molecules that stick to the surface are affected."), ("It takes the place of the nitrogen in the first stage of the reaction", "Nitrogen is a reactant. The iron only holds it.")],
         "On the surface the atoms bond to iron while the N≡N bond breaks. This path has a lower activation energy than breaking the bond in the gas."),
        (MECH, "collision_theory", "Traces of a sulfur compound in the gas stick firmly to the iron. What happens to the rate, and why?", "It falls, because fewer places are free for N₂ and H₂",
         [("It falls, because the sulfur compound cools the surface of the iron", "The temperature has not changed. Places on the surface have been taken."), ("It rises, because there are now two catalysts on the surface", "The sulfur compound does not help the reaction. It only sits on the surface."), ("It is unchanged, because a catalyst does not affect the amounts of gas", "It is true that a catalyst does not shift the equilibrium, but the rate depends on the free surface.")],
         "The reaction takes place on the surface. Every place held by another molecule is lost to the reaction."),
        (MECH, "collision_theory", "The same mass of iron is used as a fine powder in place of pellets. What changes?", "The rate rises, and the activation energy stays the same",
         [("The rate rises, because the activation energy is lower", "The path is the same, so its barrier is too. There is only more surface."), ("The rate stays the same, because the mass of iron is the same", "Only the atoms at the surface take part, and a powder has far more surface."), ("The rate rises, and more NH₃ is present at equilibrium", "A catalyst speeds up both directions and does not move the equilibrium.")],
         "A powder has more surface for the same mass, so more molecules can react at once. Each of them follows the same path over the same barrier."),
    ]},
    one("weighing-the-catalyst", "easy", MECH, "collision_theory", "A little solid MnO₂ is added to a solution of H₂O₂, which then breaks down quickly. When the reaction is over, the MnO₂ is filtered off, dried and weighed. What should its mass be?", "The same as at the start, because a catalyst is not used up",
        [("Less than at the start, because some of it turned into O₂", "The O₂ comes from the H₂O₂."), ("Less than at the start, because it reacted with the H₂O₂", "If it takes part in a step, it is formed again in a later one."), ("More than at the start, because oxygen has bonded to it", "The oxygen escapes as a gas, and the catalyst comes out unchanged.")],
        "A catalyst takes part in the reaction but is restored by the end, so all of it can be recovered."),
    one("how-an-enzyme-works", "easy", MECH, "collision_theory", "Many enzymes speed up a reaction by binding the reactant molecule. How does binding help?", "It holds the reactant in a way that lowers the activation energy",
        [("It heats the reactant until its bonds are ready to break", "An enzyme does not raise the temperature."), ("It adds energy from the enzyme, which is used up slowly", "A catalyst does not supply the energy, and it is not used up."), ("It keeps the products from turning back into the reactant", "A catalyst speeds up both directions equally.")],
        "In the bound state the reactant is lined up well, and its bonds may be strained. The path through this bound form has a lower barrier than the path without the enzyme."),
    one("acid-as-a-catalyst", "hard", MECH, "mechanisms", "In a mechanism, H⁺ bonds to a reactant molecule in the first step and is set free in the last. The slow step is the first one. What happens if the pH is lowered at constant temperature?", "The reaction is faster, because [H⁺] is in the rate law",
        [("The reaction is faster, because H⁺ is a reactant that is used up", "H⁺ is set free again in the last step, so none is used up."), ("The speed is the same, because H⁺ is not in the overall equation", "The rate law comes from the slow step, and H⁺ takes part in it."), ("The speed is the same, because a catalyst never appears in a rate law", "A catalyst that takes part in the slow step does appear in the rate law.")],
        "Lower pH means more H⁺. The slow step needs H⁺, so its rate rises with [H⁺]. H⁺ is a catalyst: it is used in one step and given back in another."),

    # ------------------------------------------------------------------ 6.1 Endothermic and exothermic processes
    {"id": "five-grams-of-each", "difficulty": "medium", "source": table("5.0 g of each solid is dissolved in 100 g of water at 22.0°C", ["Solid", "Final temperature (°C)"], [["NH₄NO₃", "18.3"], ["NaOH", "34.7"], ["NaCl", "21.2"], ["KOH", "33.7"]]), "questions": [
        (CAL, "calorimetry", "Which of the solids take in heat from the water as they dissolve?", "NH₄NO₃ and NaCl", [("NaOH and KOH", "These make the water warmer, so they give off heat."), ("NH₄NO₃ alone", "NaCl also makes the water a little cooler."), ("All four of them", "Two of the four make the water warmer.")],
         "The water cools when the dissolving solid takes in heat. That happens with NH₄NO₃, by 3.7°C, and with NaCl, by 0.8°C."),
        (CAL, "calorimetry", "When NaOH dissolves, the water warms up. What does this say about the attractions involved?", "Forming the attractions between ions and water gives off more than separating the ions takes in",
         [("Separating the ions gives off more than forming the attractions to water takes in", "Pulling ions apart always takes in energy, and forming attractions gives it off."), ("Separating the ions takes in more than forming the attractions to water gives off", "Then heat would be taken from the water, and it would cool."), ("No attractions are broken, so all of the energy given off is left over", "The ions of the solid have to be separated before water can surround them.")],
         "Dissolving separates the ions, which costs energy, and surrounds them with water, which releases it. The water warms when the second is larger."),
        (CAL, "calorimetry", "Which solid would be the best choice for a cold pack, and what is the sign of ΔH for its dissolving?", "NH₄NO₃; ΔH is positive", [("NH₄NO₃; ΔH is negative", "The dissolving solid takes in heat, so its energy rises and ΔH is positive."), ("NaOH; ΔH is negative", "ΔH is negative for NaOH, but the pack would get hot."), ("NaCl; ΔH is positive", "ΔH is positive for NaCl, but the water cools by less than 1°C.")],
         "A cold pack needs a solid that takes in as much heat as possible. NH₄NO₃ cools the water by 3.7°C. Heat flows into the system, so ΔH is positive."),
    ]},
    one("sweat-and-heat", "easy", CAL, "calorimetry", "Sweat evaporates from your skin, and you feel cooler. Which statement describes the energy?", "The evaporating water takes in heat from your skin", [("The evaporating water gives off heat to your skin", "Then your skin would get warmer."), ("Your skin takes in cold from the evaporating water", "Cold is not something that flows. Heat flows from warm to cool."), ("The water loses energy as its molecules move apart", "Moving apart against their attractions takes in energy.")],
        "Evaporation is endothermic. The energy that separates the water molecules comes from the skin, so the skin cools."),
    one("warm-cup-after-a-reaction", "easy", CAL, "calorimetry", "Two solutions at 21°C are mixed in an insulated cup. A reaction takes place, and the thermometer rises to 28°C. What happened to the energy of the reacting substances?", "It fell, and ΔH for the reaction is negative",
        [("It rose, and ΔH for the reaction is positive", "The solution got warmer because the reaction gave off energy."), ("It rose, because the solution became warmer", "The warmer solution is the surroundings. The reacting substances lost that energy."), ("It stayed the same, because the cup is insulated", "The cup keeps heat from leaving, but energy still passes from the reaction to the water.")],
        "The energy that warmed the solution came from the reaction. The products are lower in energy than the reactants, so the reaction is exothermic."),
    one("piston-and-heat", "hard", CAL, "calorimetry", "Gases react in a cylinder. The gas pushes the piston outward, and the cylinder walls get hotter. How has the energy of the gas changed?", "It fell by the heat given off plus the work done on the piston",
        [("It fell by the heat given off only, since the piston has no temperature", "Pushing the piston takes energy too. Energy leaves as work as well as heat."), ("It fell by the heat given off minus the work done on the piston", "Both are losses for the gas, so they are added."), ("It rose, because the volume of the gas is larger at the end", "A larger volume is a sign of work done by the gas, which costs it energy.")],
        "Energy is conserved. The gas lost energy in two ways: as heat to the walls and as work on the piston."),

    # ------------------------------------------------------------------ 6.3 Heat transfer and thermal equilibrium
    {"id": "two-blocks", "difficulty": "medium", "source": table("Two metal blocks of equal mass, pressed together at 0 min and wrapped in foam (time in min, temperatures in °C)", ["Time", "Block A", "Block B"], [[0, 80, 20], [2, 60, 30], [5, 48, 36], [20, 40, 40], [30, 40, 40]]), "questions": [
        (CAL, "energy_transfer", "What is the same for both blocks at 20 min?", "The average kinetic energy of their particles", [("The average speed of their particles", "Particles with different masses have different speeds at the same average kinetic energy."), ("The total thermal energy they contain", "That also depends on the amount and the kind of material."), ("The heat each of them took in", "Block A gave off heat, and Block B took it in.")],
         "Both blocks are at 40°C. Temperature measures the average kinetic energy of the particles."),
        (CAL, "energy_transfer", "How does energy pass from Block A to Block B in the first minutes?", "Particles at the surface of A collide with those of B and pass on kinetic energy", [("Particles of A cross into B and carry their heat along with them", "The particles of the solids stay where they are. Only energy passes across."), ("Particles of B pull heat out of A until none is left there", "A still has thermal energy at 20 min. The transfer stops when the temperatures are equal."), ("Cold passes from B into A until both of them are at 40°C", "Cold is not something that flows. Energy passes from the hotter block to the cooler one.")],
         "In the hotter block the particles have more kinetic energy on average. In collisions at the surface where the blocks touch, energy passes to the slower particles."),
        (CAL, "energy_transfer", "Which block is made of the material with the larger specific heat, and how can you tell?", "B, because the same heat changed its temperature less", [("B, because it took in more heat than A gave off", "No heat is lost to the outside, so the two amounts are equal."), ("A, because its temperature changed more", "A large change in temperature for a given heat means a small specific heat."), ("A, because it was hotter at the start", "The temperature at the start says nothing about the specific heat.")],
         "A cooled by 40°C and B warmed by 20°C with the same amount of heat and equal masses. From c = q/(mΔT), B has twice the specific heat of A."),
    ]},
    one("small-hot-large-warm", "medium", CAL, "energy_transfer", "A cup holds 50 g of water at 90°C. A bucket holds 5,000 g of water at 40°C. Which statement is correct?", "The cup has particles with more kinetic energy on average; the bucket can give off more heat in all",
        [("The cup has particles with more kinetic energy on average, so it can give off more heat in all", "The bucket holds 100 times as much water. It gives off far more heat in cooling to room temperature."), ("The bucket has particles with more kinetic energy on average; the cup can give off more heat in all", "Both parts are the wrong way round. The hotter water has the higher average."), ("The two have the same thermal energy, because both are filled with water", "Thermal energy depends on the mass and the temperature, and both are different.")],
        "Temperature goes with the average for one particle. The total also depends on how many particles there are, and the bucket holds 100 times as much water."),
    one("copper-into-water", "easy", CAL, "energy_transfer", "Equal masses of copper at 100°C and water at 20°C are put together in an insulated cup. The specific heat of water is about ten times that of copper. What is the final temperature?", "Much closer to 20°C than to 100°C", [("Exactly halfway, at 60°C", "Halfway would need equal masses and equal specific heats."), ("Much closer to 100°C than to 20°C", "The water changes temperature less than the copper does, so the end is near the water's start."), ("Below 20°C, because the water takes in heat", "Water that takes in heat gets warmer, not cooler.")],
        "The heat lost by the copper equals the heat gained by the water. For the same heat and mass, water changes its temperature about one tenth as much, so it ends near 27°C."),
    one("metal-feels-cold", "hard", CAL, "energy_transfer", "A metal railing and a wooden bench have stood outside all night at 5°C. To your hand the metal feels colder. Why?", "Metal takes heat from your hand faster, though both are at 5°C",
        [("Metal reached a lower temperature than the wood during the night", "After a whole night both are at the temperature of the air."), ("Metal gives cold to your hand, while wood keeps its cold inside", "Cold is not something that flows. Heat leaves your hand."), ("Metal has slower particles than wood at the same temperature of 5°C", "At the same temperature the average kinetic energies are equal.")],
        "Your hand senses how quickly it loses heat. Metal conducts heat away well and wood does not, so your skin cools faster on the metal."),

    # ------------------------------------------------------------------ 9.4 Thermodynamic and kinetic control
    {"id": "favored-but-slow", "difficulty": "medium", "source": table("Three reactions at 25°C", ["Reaction", "ΔG° (kJ/mol)", "Eₐ (kJ/mol)"], [["1", "−190", "240"], ["2", "−15", "40"], ["3", "+35", "45"]]), "questions": [
        (ENT, "gibbs", "Which reaction is under kinetic control: favored, but too slow to notice at 25°C?", "Reaction 1", [("Reaction 2", "It is favored, but its low barrier lets it go at a noticeable rate."), ("Reaction 3", "Its ΔG° is positive, so the products are not favored."), ("Reactions 1 and 3", "Reaction 3 is held back by its positive ΔG°, not by its barrier.")],
         "ΔG° of Reaction 1 is strongly negative, so products are favored. Its barrier of 240 kJ/mol is so high that almost no collision gets over it at 25°C."),
        (ENT, "gibbs", "A good catalyst is found for each reaction. What can the catalysts do?", "Make Reaction 1 fast, but not make Reaction 3 favored", [("Make Reaction 3 favored, but not make Reaction 1 fast", "A catalyst lowers the barrier. It does not change ΔG°."), ("Make Reaction 1 fast and Reaction 3 favored", "A catalyst cannot change ΔG°, so Reaction 3 still favors its reactants."), ("Neither, since a catalyst takes no part in a reaction", "A catalyst does take part, by offering a path with a lower barrier.")],
         "A catalyst changes the activation energy and so the rate. ΔG° depends only on the reactants and products."),
        (ENT, "gibbs", "Reaction 2 is much faster than Reaction 1, though its ΔG° is much smaller in size. What does this show?", "How far a reaction is favored does not tell how fast it is", [("A reaction that is favored less is always the faster one", "Two reactions cannot prove a rule like that. Reaction 3 is not favored at all, and it has a low barrier."), ("The value of ΔG° for Reaction 1 must have been measured wrongly", "A very negative ΔG° and a slow reaction do not contradict each other."), ("Reaction 2 releases its energy more quickly because it has less", "The rate is set by the activation energy, not by the energy released.")],
         "ΔG° compares the start with the end. The rate depends on the barrier in between, and Reaction 2 has the lower one."),
    ]},
    one("hydrogen-and-oxygen-wait", "easy", ENT, "gibbs", "Hydrogen and oxygen can stand mixed in a flask at room temperature for years with no visible change, although forming water has ΔG° of −237 kJ/mol. Why?", "The activation energy is too high for a noticeable rate",
        [("The mixture has already reached equilibrium", "At equilibrium nearly all of it would be water. The mixture is far from that."), ("The reaction is not favored at room temperature", "ΔG° is negative, so it is favored."), ("The reaction needs heat, since it is endothermic", "Forming water gives off heat. A spark is needed only to start it.")],
        "The reaction is favored but under kinetic control. A spark gives some molecules enough energy to react, and the heat given off then keeps the reaction going."),
    one("testing-for-equilibrium", "hard", ENT, "gibbs", "A gas mixture shows no change for a month. A student wants to know whether it is at equilibrium or is only reacting very slowly. Which test can decide, without changing the temperature or adding reactant?", "Add a catalyst, and see whether the composition changes",
        [("Add a catalyst, and see whether the catalyst is used up", "A catalyst is not used up in either case."), ("Wait another month, and see whether the pressure changes", "A very slow reaction could show no change in a second month either."), ("Take out half of the mixture, and see whether the rest reacts", "That lowers all concentrations at once, which can shift an equilibrium too.")],
        "A catalyst speeds up the forward and reverse reactions equally. It cannot move a mixture that is at equilibrium, but one that is only slow will now change."),
    one("two-possible-products", "hard", ENT, "gibbs", "A substance can turn into P (Eₐ 60 kJ/mol, ΔG° −20 kJ/mol) or into Q (Eₐ 95 kJ/mol, ΔG° −70 kJ/mol). All of the reactions can also run in reverse. What is found after a short time in the cold, and after a long time in the heat?", "Mostly P at first; mostly Q in the end",
        [("Mostly Q at first; mostly P in the end", "Q has the higher barrier, so it is slow to form. P is the less stable of the two."), ("Mostly P at both times", "Given enough time and heat, P turns back and the more stable Q builds up."), ("Mostly Q at both times", "In the cold few molecules get over the barrier of 95 kJ/mol, so little Q forms in a short time.")],
        "A short time in the cold favors the product with the lower barrier. With time and heat the reactions reach equilibrium, which favors the product with the more negative ΔG°."),
    one("paper-and-air", "medium", ENT, "gibbs", "Paper lies in air for years without burning, although burning it has a large negative ΔG°. A match sets it alight, and it goes on burning after the match is gone. What does the match do?", "It gives some molecules the energy to get over the barrier",
        [("It makes ΔG° negative, so that burning becomes favored", "ΔG° was negative before the match was lit."), ("It lowers the activation energy, as a catalyst would", "A higher temperature gives molecules more energy. The barrier is the same."), ("It supplies all of the energy that the burning gives off", "Most of that energy comes from the reaction itself.")],
        "The reaction is favored but has a high activation energy. Once it has started, the heat it gives off brings more of the paper over the barrier."),

    # ------------------------------------------------------------------ 9.6 Free energy of dissolution
    {"id": "four-salts-dissolving", "difficulty": "hard", "source": table("Dissolving four salts at 25°C (kJ/mol)", ["Salt", "ΔH°", "TΔS°"], [["1", "+26", "+32"], ["2", "+65", "+10"], ["3", "−20", "−34"], ["4", "−45", "−15"]]), "questions": [
        (ENT, "gibbs", "For which salts is dissolving thermodynamically favored?", "Salts 1 and 4", [("Salts 3 and 4", "For Salt 3 the loss of entropy outweighs the heat given off: −20 + 34 = +14."), ("Salts 1 and 2", "For Salt 2 the gain in entropy is far too small: +65 − 10 = +55."), ("Salt 4 alone", "Salt 1 takes in heat, but its gain in entropy is larger: +26 − 32 = −6.")],
         "ΔG° = ΔH° − TΔS°: −6 for Salt 1, +55 for Salt 2, +14 for Salt 3 and −30 kJ/mol for Salt 4. Dissolving is favored when ΔG° is negative."),
        (ENT, "gibbs", "Salt 1 dissolves although it takes in heat. What drives the process?", "The ions become much more dispersed in the solution", [("The attractions between ions and water give off heat", "Overall, heat is taken in, so the energy change does not drive the process."), ("The solid contains more energy than the solution does", "ΔH° is positive: the solution has the higher energy."), ("The water becomes warmer as the salt dissolves in it", "The salt takes in heat, so the water becomes cooler.")],
         "ΔH° works against dissolving. The entropy gained when an ordered crystal turns into scattered ions is large enough to make ΔG° negative."),
        (ENT, "gibbs", "The entropy change for Salt 3 is negative, although a solid turns into dissolved ions. Which explanation fits?", "Its ions hold many water molecules in ordered shells around them", [("Its ions are more spread out in the solution than in the solid", "That would make the entropy change positive."), ("Its ions give off heat, and that lowers the entropy of the salt", "The heat goes to the surroundings. ΔS° here is that of the salt and water."), ("Its ions join up again in the water and form a regular solid", "Then the salt would not have dissolved.")],
         "Dissolving scatters the ions, but it also ties up water. Small ions with high charges line up so many water molecules that the total entropy can fall."),
    ]},
    one("which-part-costs-energy", "easy", ENT, "gibbs", "Which part of dissolving a salt in water takes in energy?", "Pulling the ions of the solid away from one another", [("Surrounding each positive ion with water molecules", "Ions and water attract each other, so this gives off energy."), ("Surrounding each negative ion with water molecules", "Ions and water attract each other, so this gives off energy."), ("Letting the ions spread evenly through the water", "Spreading out raises the entropy; it does not cost energy as breaking attractions does.")],
        "Attractions have to be overcome to break up the crystal, which takes in energy. New attractions between ions and water give energy back."),
    one("cooling-yet-dissolving", "easy", ENT, "gibbs", "Ammonium nitrate dissolves easily in water, and the solution becomes cold. What are the signs of ΔH° and ΔS° for the process?", "ΔH° is positive and ΔS° is positive", [("ΔH° is negative and ΔS° is positive", "The solution gets cold because heat is taken in, so ΔH° is positive."), ("ΔH° is positive and ΔS° is negative", "Then ΔG° would be positive, and the salt would not dissolve easily."), ("ΔH° is negative and ΔS° is negative", "Heat is taken in, so ΔH° is positive, and only a gain in entropy can then drive the process.")],
        "Heat is taken in, so ΔH° > 0. The salt dissolves all the same, so ΔG° = ΔH° − TΔS° must be negative, which needs a positive ΔS°."),
    one("hard-to-predict-solubility", "medium", ENT, "gibbs", "Chemists find it hard to predict from the ions alone whether a salt will dissolve. Why?", "Large effects of opposite sign nearly cancel, so small errors matter", [("The energy of the ions in a crystal cannot be measured at all", "It can be worked out from measured values. It is one of several large numbers."), ("Entropy plays no part in dissolving, so ΔG° cannot be calculated", "Entropy is one of the main effects, and ΔG° can be calculated when the values are known."), ("The rate at which a salt dissolves depends on how finely it is ground", "That affects how fast it dissolves, not how much.")],
        "Separating the ions costs hundreds of kilojoules per mole, and surrounding them with water returns nearly as much. The entropy changes also pull both ways. What is left is a small difference between large numbers."),
    one("warming-a-solution-of-salt-1", "medium", ENT, "gibbs", "For a certain salt, dissolving has ΔH° = +26 kJ/mol and ΔS° = +108 J/(mol·K). How does its solubility change when the water is warmed, and why?", "It rises, because TΔS° grows and makes ΔG° more negative", [("It rises, because ΔH° becomes negative in warm water", "ΔH° hardly changes with temperature. It is the TΔS° term that grows."), ("It falls, because TΔS° grows and makes ΔG° more positive", "TΔS° is subtracted: ΔG° = ΔH° − TΔS°."), ("It falls, because the salt gives off heat as it dissolves", "ΔH° is positive, so it takes in heat.")],
        "ΔG° = 26 − T(0.108) kJ/mol. As T rises, ΔG° falls: it is −6.2 at 298 K and −8.9 at 323 K. Heating favors the endothermic direction, which is dissolving."),

    # ------------------------------------------------------------------ 9.8 Galvanic and electrolytic cells
    {"id": "zinc-copper-cell", "difficulty": "medium", "source": _galvanic(), "questions": [
        (CELL, "cell_roles", "The cell runs on the reaction Zn + Cu²⁺ → Zn²⁺ + Cu. Which way do electrons move through the wire?", "From the zinc electrode to the copper electrode", [("From the copper electrode to the zinc electrode", "Zinc atoms give up the electrons, so they leave the zinc electrode."), ("From both electrodes to the voltmeter, where they are used up", "Electrons pass through the meter. They are not used up."), ("From the zinc electrode through the salt bridge to the copper", "Ions, not electrons, move through the salt bridge.")],
         "Zinc is oxidized: Zn → Zn²⁺ + 2e⁻. The electrons travel through the wire to the copper electrode, where Cu²⁺ takes them up."),
        (CELL, "cell_roles", "What happens to the masses of the electrodes as the cell runs?", "The zinc one gets lighter, and the copper one gets heavier", [("The zinc one gets heavier, and the copper one gets lighter", "Zinc atoms leave their electrode as ions, and copper ions turn into atoms on theirs."), ("Both of them get lighter, because both metals react", "Copper metal does not react. It is formed from Cu²⁺."), ("Neither changes, because electrons have almost no mass", "Atoms leave one electrode and settle on the other, and they do have mass.")],
         "At the anode Zn atoms go into solution as Zn²⁺. At the cathode Cu²⁺ ions turn into copper atoms, which coat the electrode."),
        (CELL, "cell_roles", "The salt bridge contains KNO₃. How do its ions move while the cell runs?", "K⁺ toward the copper side and NO₃⁻ toward the zinc side", [("K⁺ toward the zinc side and NO₃⁻ toward the copper side", "Zn²⁺ builds up on the zinc side, so it needs negative ions."), ("K⁺ and NO₃⁻ both toward the copper side", "Then the zinc side would keep its extra positive charge."), ("Neither moves, since both are spectator ions", "They do not react, but they have to move to balance the charge.")],
         "The zinc side gains Zn²⁺, so NO₃⁻ moves there. The copper side loses Cu²⁺, so K⁺ moves there. Both solutions stay neutral."),
    ]},
    one("bridge-taken-away", "easy", CELL, "cell_roles", "A galvanic cell is lighting a small lamp. The salt bridge is lifted out. What happens, and why?", "The lamp goes out, because charge can no longer be balanced", [("The lamp goes out, because electrons can no longer cross between the solutions", "Electrons go through the wire. The bridge carries ions."), ("The lamp gets brighter, because nothing slows the electrons any more", "Without the bridge the current stops."), ("The lamp stays as it was, because the wire still joins the electrodes", "The wire is only half of the path. The ions need one as well.")],
        "As electrons leave one side, that solution would become positive and the other negative. Without ions moving through a bridge this charge stops the current almost at once."),
    one("melted-salt-electrolysis", "medium", CELL, "electrolysis", "An electric current is passed through melted NaCl. What forms at the cathode?", "Sodium metal, because Na⁺ gains electrons there", [("Chlorine gas, because Cl⁻ gains electrons there", "Cl⁻ loses electrons, and that happens at the anode."), ("Sodium metal, because Na⁺ loses electrons there", "Na⁺ has to gain an electron to become a sodium atom."), ("Chlorine gas, because Cl⁻ loses electrons there", "That is what happens at the anode, where oxidation takes place.")],
        "Reduction takes place at the cathode in every cell. The only positive ion in melted NaCl is Na⁺: Na⁺ + e⁻ → Na."),
    one("charging-a-battery", "hard", CELL, "cell_roles", "While a rechargeable battery runs a phone, its reaction has a negative ΔG. What happens while the battery is being charged?", "The reaction is driven in reverse, with ΔG positive, by the charger", [("The reaction is driven in reverse, with ΔG negative, by the charger", "The reverse of a favored reaction has a positive ΔG. That is why the charger is needed."), ("The same reaction goes on, but faster, because the charger adds electrons", "Running in the same direction would use the battery up further."), ("The charger pours in new electrons, and no reaction takes place", "A battery does not store electrons. It stores energy in the substances that react.")],
        "In use the battery is a galvanic cell. On the charger it is an electrolytic cell: outside energy pushes the reaction the way it would not go by itself."),
    one("anode-in-both-cells", "easy", CELL, "cell_roles", "Which statement is true of both galvanic and electrolytic cells?", "Oxidation takes place at the anode", [("The reaction in the cell is favored", "In an electrolytic cell it is not. It has to be driven."), ("A power source has to be connected", "A galvanic cell is itself a source of power."), ("Electrons flow toward the anode", "Electrons are released at the anode and flow away from it.")],
        "The names of the electrodes go with the half-reactions: oxidation at the anode, reduction at the cathode. That holds whichever way the energy flows."),
]}


# Lesson screens for new topics that the lesson of the skill did not teach (one to three sentences and points).
SCREENS = {
    "moles_formulas": [("What an analysis says about a mixture", "Every pure sample of a compound has the same percent of each element. A sample with a different percent is a mixture.",
                        ["Percent of an element in the pure compound = mass of the element in one mole ÷ molar mass.", "More of the element than that: something richer in it is mixed in. Less: something poorer.", "Mass of the compound = mass of the element ÷ its share of the pure compound."])],
    "bonding_solids": [("Alloys and crystals as models", "In an alloy the size of the added atoms decides where they go.",
                        ["Much smaller atoms fill the gaps: an interstitial alloy, such as steel.", "Atoms of about the same size take the places of some others: a substitutional alloy, such as brass.", "In both, the layers slide less easily, and the electrons are still free to move.", "In an ionic crystal each ion is surrounded by ions of the opposite charge."])],
    "lewis_vsepr": [("Checking a Lewis diagram", "Count twice: the electrons that the atoms bring, and the electrons that the drawing shows.",
                     ["A line is 2 electrons, and so is a lone pair.", "Too few electrons: an atom has fewer than 8 around it. Try a multiple bond.", "Too many: a lone pair has to go.", "Hydrogen has 2 electrons, never 8."])],
    "gases": [("When a gas is not ideal", "The ideal gas law leaves out two things: the attractions between particles and the space they fill.",
               ["Attractions make the pressure or the volume smaller than the law predicts. They matter most when the gas is cold.", "The particles' own volume makes the volume larger. It matters most at very high pressure.", "A gas is closest to ideal when it is hot and thin."])],
    "intermolecular_forces": [("Pulling mixtures apart", "Each method uses a difference between the parts.",
                               ["Filtration stops pieces that did not dissolve. Dissolved particles pass through.", "Distillation: the liquid with the weakest attractions boils off first.", "Chromatography: what clings to the paper or plate lags behind; what prefers the solvent runs ahead.", "Rf = distance of the spot ÷ distance of the solvent."])],
    "solutions_spectroscopy": [("Solutions as pictures", "A drawing shows a very small volume. More particles in the same box means a higher concentration.",
                                ["A soluble salt is drawn as separate ions, in the ratio of its formula.", "Adding water spreads the particles out; pouring some away does not.", "The O end of water faces positive ions; the H ends face negative ones."])],
    "reaction_types": [("Physical or chemical?", "In a chemical change new substances form, because bonds break and form. In a physical change only the attractions between particles change.",
                        ["Signs of a reaction: a gas, a solid, a new color, heat or light. None of them is proof by itself.", "A change of state is physical, even when it gives off heat.", "In pictures: count each kind of atom before and after. Leave the leftovers out of the equation.",
                         "Half-reactions: multiply until the electrons cancel."])],
    "stoichiometry": [("Titration", "A titration measures an unknown amount by adding a solution of known concentration until the reaction is just complete.",
                       ["Equivalence point: just enough titrant for all of the analyte.", "Endpoint: the indicator changes color. It should be very close to the equivalence point.", "Moles of titrant = its concentration × volume used. Then use the ratio in the equation.", "Leave out a trial that does not agree with the others."])],
    "mechanisms_energy": [("Steps, peaks and catalysts", "For a single step the rate law can be read from its equation. An energy profile has one peak for each step.",
                           ["A + B → C in one step: rate = k[A][B]. Two A meeting: rate = k[A]².", "Dips between peaks are intermediates. The slow step has the highest climb.", "A catalyst is used in one step and formed again in a later one, so it can be in the rate law.", "On a surface or an enzyme, the reactant is held in a way that lowers the barrier."])],
    "calorimetry": [("Heat, temperature and collisions", "Heat passes from the hotter body to the cooler one through collisions between particles, until the temperatures are equal.",
                     ["Equal temperature: equal average kinetic energy. The total energy can still differ.", "The water cools: the process takes in heat, and ΔH is positive.", "The same heat changes the temperature of a material with a large specific heat only a little."])],
    "enthalpy": [("Energy diagrams", "A diagram of levels shows the energy of the system before and after a change.",
                  ["Ends higher: endothermic, ΔH is positive, and the surroundings cool.", "Ends lower: exothermic, ΔH is negative, and the surroundings warm.", "The reverse change has the same size and the opposite sign.", "Dissolving: separating the ions costs energy; surrounding them with water gives it back."])],
    "equilibrium_constants": [("What equilibrium looks like", "On a graph of concentration against time, equilibrium begins where the lines become flat.",
                               ["Both reactions go on at equal rates. The concentrations are constant, not equal.", "The changes are in the ratio of the coefficients.", "K comes from the flat parts, not from the starting values.", "In a picture, use the numbers of particles in place of concentrations."])],
    "equilibrium_shifts": [("Two rates", "The direction of change depends on which reaction is faster at that moment.",
                            ["Forward faster: more product forms.", "Reverse faster: more reactant forms.", "Equal rates: no overall change.", "A reaction whose rate starts at zero had none of its starting material."])],
    "ph_weak_acids": [("Neutral is not always 7", "Water makes H₃O⁺ and OH⁻ in equal numbers. How much depends on the temperature.",
                       ["pH + pOH = pKw, which is 14.0 only at 25°C.", "Neutral means [H₃O⁺] = [OH⁻], so the pH is half of pKw.", "Warmer water has a lower pKw. Its neutral pH is below 7."])],
    "buffers_titrations": [("Comparing pH with pKa", "The pKa of an acid is the pH at which half of it has lost its H⁺.",
                            ["pH below pKa: mostly HA. pH above pKa: mostly A⁻.", "Each unit of difference is a factor of 10 in the ratio.", "An indicator is a weak acid whose two forms have different colors.", "Capacity: added base uses up HA, and added acid uses up A⁻. More moles, more capacity."])],
    "entropy_free_energy": [("Favored, fast or both", "ΔG° tells where a reaction is heading. The activation energy tells how fast it gets there.",
                             ["Favored but too slow to notice: under kinetic control.", "A catalyst changes the rate, never ΔG° or K.", "No visible change does not prove equilibrium.", "Dissolving: a gain in entropy can drive it even when it takes in heat."])],
    "electrochemistry": [("Parts of a cell, and Q", "Electrons go through the wire from anode to cathode. Ions go through the salt bridge.",
                          ["Negative ions move toward the anode, and positive ions toward the cathode.", "Q below 1: the voltage is above E°. Q above 1: it is below E°.", "At equilibrium the voltage is zero.", "Two electrodes of the same metal: electrons leave the one in the dilute solution."])],
}
