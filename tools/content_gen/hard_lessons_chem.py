"""Hard-tier teaching screens for AP Chemistry: how to plan a problem of several steps.

For each skill: the plan for its hard questions, then a worked example in numbered steps that
ends with a check, and a third screen where the hard tier uses an idea the card does not teach.
R = 0.0821 L·atm/(mol·K), Kw = 1.0 × 10⁻¹⁴ and F = 96,500 C/mol, as in the questions. Every
number is worked out again in tools/tests/test_hard_lessons_science.py.
"""
from .hard_lessons import screen

HARD = {
    "moles_formulas": [
        screen("Plan: find the moles of each part",
               "A formula is a ratio of moles, so grams must become moles before anything is compared. Use the masses you are given to find the mass of each part, by subtraction if you have to. Divide each part by its own molar mass. The ratio of those moles is the formula.",
               ["Hydrate: water = before − after heating. Salt = after − empty crucible. x = moles of water ÷ moles of salt.",
                "Two isotopes: call the shares x and 1 − x, and set the weighted average equal to the atomic mass.",
                "Mixture of two salts: call the masses m and total − m, and write one equation for the element they share.",
                "A ratio far from a whole number is a warning. Look for a mass that was used without subtracting."]),
        screen("Worked example: from masses to a formula",
               "A 6.00 g sample of a compound of carbon, hydrogen and oxygen holds 2.40 g of C and 0.40 g of H. The rest is oxygen. The molar mass of the compound is 180 g/mol. What is its molecular formula? (C 12.0, H 1.0, O 16.0 g/mol)",
               ["The oxygen is not given. It is the rest of the 6.00 g.",
                "Two answers come out: first the simplest ratio, then the real formula, a whole multiple of it."],
               "1. Oxygen: 6.00 − 2.40 − 0.40 = 3.20 g.\n"
               "2. Moles: C 2.40 ÷ 12.0 = 0.200, H 0.40 ÷ 1.0 = 0.40, O 3.20 ÷ 16.0 = 0.200.\n"
               "3. Divide by the smallest: 1 : 2 : 1, so CH₂O, with a mass of 30 g/mol.\n"
               "4. 180 ÷ 30 = 6, so the molecule is C₆H₁₂O₆.\n"
               "5. Check: 6(12.0) + 12(1.0) + 6(16.0) = 180 g/mol. Carbon is 72/180 = 40% of that, and 2.40 g is 40% of 6.00 g."),
        screen("What does a mistake do to x?",
               "In a hydrate, x = moles of water ÷ moles of dry salt, and both masses come from subtraction. Follow a mistake to the weighing it changes. If the water comes out too large or the salt too small, x is too large. If it is the other way round, x is too small.",
               ["Anything that leaves the crucible is counted as water, whatever it was.",
                "Water still in the solid at the last weighing is counted as salt. That counts against x twice.",
                "The same error in every weighing cancels when you subtract."]),
    ],
    "atomic_structure_trends": [
        screen("Plan: count, then compare the pull",
               "Questions about ions, spectra and trends rest on two counts: how many protons pull, and how many electrons are held, in which shells. Write both for each particle first. Then use Coulomb's law: more protons pull harder, and more distance weakens the pull.",
               ["Successive ionization energies: find the largest jump. The electrons removed before it are the valence electrons.",
                "That number is the charge of the ion. In a formula the charges must cancel.",
                "Ions with the same number of electrons: the one with fewer protons is larger.",
                "Give reasons with protons and distance, not with what an atom “wants”."]),
        screen("Worked example: name the compound",
               "The first four ionization energies of element X are 580, 1,820, 2,740 and 11,580 kJ/mol. Element Y forms the ion Y²⁻, which has as many electrons as an atom of argon. What is element Y, and what is the formula of the compound of X and Y?",
               ["The energies rise at every step. Compare the size of the steps, not the energies.",
                "Protons = electrons in the neutral atom, so undo the charge of Y²⁻ first."],
               "1. Steps between the energies: 1,240, then 920, then 8,840 kJ/mol. The great jump comes after electron 3.\n"
               "2. X has 3 valence electrons and forms X³⁺.\n"
               "3. Argon has 18 electrons. Y²⁻ gained 2, so Y has 16, and 16 protons: sulfur.\n"
               "4. The charges 3+ and 2− cancel in X₂S₃.\n"
               "5. Check: 2(+3) + 3(−2) = 0. Sulfur is in group 16, whose atoms do form 2− ions."),
    ],
    "bonding_solids": [
        screen("Plan: name the particles, then the force",
               "First decide what the solid is made of: ions, metal atoms, molecules, or one large network. That tells you which attraction has to be overcome when it melts. For two ionic solids compare the charges first, then the distance between the centers of neighboring ions.",
               ["Energy of an ion pair is proportional to q₁q₂ ÷ (r₁ + r₂). Add the two radii.",
                "Doubling both charges makes the attraction 4 times as strong. Ion sizes seldom change it that much.",
                "Energy against distance: the depth of the low point is the bond energy, its position the bond length.",
                "Common slip: explaining the high melting point of a network solid by forces between molecules. It has none."]),
        screen("Worked example: which one melts higher?",
               "Two ionic solids have the same type of crystal. In Solid 1 the ions are 1+ and 1−, with radii of 100 and 180 pm. In Solid 2 they are 2+ and 2−, with radii of 70 and 170 pm. Which melts at the higher temperature, and about how many times as strong is its attraction?",
               ["Charges multiply: 2 × 2 = 4, not 2 + 2 compared with 1 + 1.",
                "The distance is between centers, so it is the sum of the two radii."],
               "1. Charges: 1 × 1 = 1 in Solid 1 and 2 × 2 = 4 in Solid 2.\n"
               "2. Distances: 100 + 180 = 280 pm and 70 + 170 = 240 pm.\n"
               "3. Solid 2 has the larger charges and the shorter distance, so it melts higher.\n"
               "4. Ratio: (4 ÷ 240) ÷ (1 ÷ 280) = 4.7 times.\n"
               "5. Check: the charges alone give 4. The shorter distance adds a factor of 280 ÷ 240 = 1.2, and 4 × 1.2 is close to 4.7."),
    ],
    "lewis_vsepr": [
        screen("Plan: electrons, shape, polarity",
               "Work in one direction. Count the valence electrons, and add or subtract for the charge. Draw the bonds, give the outer atoms their octets, and put what is left on the central atom. Bonds and lone pairs there give the shape, and the shape shows whether the dipoles cancel.",
               ["From shape back to element: X uses 1 electron for each single bond and 2 for each lone pair. Then undo the charge.",
                "Formal charge = valence electrons − electrons in lone pairs − bonds. The charges add up to the ion's charge.",
                "Best structure: the smallest formal charges, with any negative one on the most electronegative atom.",
                "A double bond counts as one electron domain, not as two."]),
        screen("Worked example: shape and polarity",
               "What is the shape of a molecule of SF₄, and is the molecule polar? Sulfur has 6 valence electrons and fluorine has 7.",
               ["Four bonds do not mean tetrahedral. Count the lone pairs on sulfur first.",
                "Polar bonds make a polar molecule only if their dipoles do not cancel."],
               "1. Valence electrons: 6 + 4(7) = 34.\n"
               "2. Four S–F bonds use 8. Three lone pairs on each F use 4(6) = 24.\n"
               "3. Left for sulfur: 34 − 8 − 24 = 2, one lone pair.\n"
               "4. 4 bonds and 1 lone pair make 5 electron domains. The shape is a seesaw.\n"
               "5. A seesaw is lopsided, so the dipoles do not cancel. SF₄ is polar.\n"
               "6. Check: the formal charge on S is 6 − 2 − 4 = 0, and on each F it is 7 − 6 − 1 = 0."),
        screen("Five and six electron domains",
               "Sulfur, phosphorus, chlorine, xenon and other atoms from the third period down can hold more than four domains. Five start from a trigonal bipyramid, and lone pairs take places around its middle. Six start from an octahedron, and two lone pairs sit opposite each other.",
               ["Five domains: 5 bonds trigonal bipyramidal, 4 seesaw, 3 T-shaped, 2 linear.",
                "Six domains: 6 bonds octahedral, 5 square pyramidal, 4 square planar.",
                "With identical outer atoms, square planar and linear are nonpolar. Seesaw and T-shaped are polar.",
                "The exam asks for these shapes, not for hybrid orbitals that use d orbitals."]),
    ],
    "intermolecular_forces": [
        screen("Plan: rank the forces, read the evidence",
               "List the forces each substance has and find its strongest one. Then ask what the measurement shows. A high boiling point, a low vapor pressure and a high viscosity all mean that the particles cling to one another. The bonds inside the molecules have no part in it.",
               ["Similar size: compare hydrogen bonding, then polarity. Very different size: dispersion forces can win.",
                "Chromatography: a spot that prefers the solvent travels far. One that clings to the sheet stays behind.",
                "Vapor over its liquid stops at the equilibrium vapor pressure. Use PV = nRT only up to that limit.",
                "Common slip: saying that covalent bonds break when a molecular liquid boils."]),
        screen("Worked example: squeezing a vapor",
               "The equilibrium vapor pressure of liquid Q is 0.120 atm at 300 K. A 4.0 L container holds 0.0100 mol of Q at 300 K. It is squeezed to 1.5 L at the same temperature. What is the pressure then, and how much Q is liquid? (R = 0.0821 L·atm/(mol·K))",
               ["Work out the pressure as if all of Q were vapor, then compare it with the limit.",
                "Above the limit some vapor condenses until the pressure is back at 0.120 atm."],
               "1. As vapor only, at 1.5 L: P = (0.0100)(0.0821)(300) ÷ 1.5 = 0.164 atm.\n"
               "2. That is above 0.120 atm, so some Q condenses, and the pressure is 0.120 atm.\n"
               "3. Vapor left: n = (0.120)(1.5) ÷ ((0.0821)(300)) = 0.0073 mol.\n"
               "4. Liquid: 0.0100 − 0.0073 = 0.0027 mol.\n"
               "5. Check: at 4.0 L the same sum gives 0.062 atm. That is below the limit, so all of Q was vapor at the start."),
    ],
    "gases": [
        screen("Plan: turn everything into moles",
               "When flasks are joined, mixed or sparked, moles are what you can add. Each gas has n = PV/RT. If the temperature stays the same, PV can stand in for moles, and R and T cancel. Follow each gas through the change, and use the final volume once, at the end.",
               ["Valve opened: every gas fills the whole volume. Add up PV before, then divide by the total volume.",
                "Reaction in a rigid container: partial pressures follow the coefficients. Find the limiting gas in atm.",
                "Density: M = dRT/P. For a mixture this is an average, so solve for the share of each gas.",
                "Gas collected over water: subtract the vapor pressure of water before you use PV = nRT."]),
        screen("Worked example: open the valve, then react",
               "A 2.0 L flask of C₂H₄ at 3.0 atm is joined to a 3.0 L flask of H₂ at 4.0 atm. The valve is opened and a catalyst starts C₂H₄(g) + H₂(g) → C₂H₆(g), which goes to completion. What is the final pressure at the starting temperature?",
               ["Two changes happen. Do the mixing first, as if nothing reacted, and then the reaction.",
                "The final pressure counts the product and what is left over."],
               "1. After mixing, V = 5.0 L. C₂H₄: 3.0(2.0) ÷ 5.0 = 1.2 atm. H₂: 4.0(3.0) ÷ 5.0 = 2.4 atm.\n"
               "2. They react 1 to 1, so C₂H₄ runs out first.\n"
               "3. After the reaction: H₂ 2.4 − 1.2 = 1.2 atm, C₂H₆ 1.2 atm.\n"
               "4. Total: 1.2 + 1.2 = 2.4 atm.\n"
               "5. Check: before the reaction the total was 3.6 atm. Two moles of gas become one, so it falls by the 1.2 atm of C₂H₄ that reacted."),
        screen("What does a mistake do to M?",
               "The molar mass of a vapor is mRT/(PV). Each letter is something the student measured. Follow a mistake to one letter, and decide whether the number written down is too large or too small. Then see whether that letter is on top or underneath.",
               ["m and T are on top. Write down too large a mass, and M is too large.",
                "P and V are underneath. Write down too large a pressure or volume, and M is too small.",
                "Something that changes none of the four, such as waiting longer, does not change M."]),
    ],
    "solutions_spectroscopy": [
        screen("Plan: walk back through the dilutions",
               "The reading belongs to the last solution, but the question asks about the first. Draw the chain: sample → first flask → diluted solution in the cell. Turn the absorbance into the concentration in the cell. Then go back one step at a time until you reach the sample.",
               ["Beer's law: divide the absorbance by the slope of the calibration line.",
                "Undo a dilution: multiply by final volume ÷ volume taken. 10 mL made up to 50 mL means times 5.",
                "Moles in the first flask = its molarity × its whole volume in liters, not the volume of the portion.",
                "Ions from two solutions: add the moles of the ion, then divide by the total volume."]),
        screen("Worked example: iron in a tablet",
               "A 0.325 g tablet is dissolved and made up to 250 mL. A 10.0 mL portion is diluted to 50.0 mL, and its absorbance, due only to iron, is 0.279. The calibration line is A = (300 M⁻¹)c. What percent of the tablet is iron, by mass? (Fe 55.8 g/mol)",
               ["Going back, the concentration grows at the dilution step: the first flask was stronger than the cell.",
                "The data have three significant figures, so give the answer with three."],
               "1. In the cell: c = 0.279 ÷ 300 = 9.30 × 10⁻⁴ M.\n"
               "2. In the first flask: 9.30 × 10⁻⁴ × (50.0 ÷ 10.0) = 4.65 × 10⁻³ M.\n"
               "3. Moles in 0.250 L: 4.65 × 10⁻³ × 0.250 = 1.163 × 10⁻³ mol.\n"
               "4. Mass: 1.163 × 10⁻³ × 55.8 = 0.0649 g.\n"
               "5. 0.0649 ÷ 0.325 = 20.0%.\n"
               "6. Check: the mass of iron must be less than that of the tablet. An answer above 100% means a dilution was undone the wrong way."),
        screen("What does a mistake do to A?",
               "The meter measures how much light is lost, compared with a blank that it was told to call zero. The concentration is read from that loss. So ask one question about any mistake: is more light lost than the solute itself should take away, or less?",
               ["More light lost: absorbance too high, and the concentration reported is too high.",
                "Sample diluted by accident: fewer particles in the beam, so the concentration reported is too low.",
                "The beam crosses the cell's width. How full the cell is does not matter once the beam is covered."]),
    ],
    "stoichiometry": [
        screen("Plan: a table in moles",
               "Turn every amount into moles. Then make three rows: start, change, end. The change follows the coefficients and stops when one reactant reaches zero. The last row answers whatever is asked: product formed, reactant left over, or the mass that is still there.",
               ["Limiting reactant: divide each amount in moles by its coefficient. The smallest result runs out first.",
                "Back titration: moles that the sample used = moles added − moles left over. Apply the mole ratio after that.",
                "Yield: actual = theoretical × percent. From the actual amount back to the theoretical, divide.",
                "Common slip: treating equal grams as equal moles."]),
        screen("Worked example: limits, yield, leftovers",
               "10.8 g of aluminum reacts with 35.5 g of chlorine: 2Al + 3Cl₂ → 2AlCl₃. The student collects 40.0 g of AlCl₃. What is the percent yield? (Al 27.0, Cl₂ 71.0, AlCl₃ 133.5 g/mol)",
               ["There is more chlorine in grams and in moles, and yet it can be the one that runs out.",
                "Percent yield compares the product with the most that the limiting reactant could make."],
               "1. Moles: Al 10.8 ÷ 27.0 = 0.400. Cl₂ 35.5 ÷ 71.0 = 0.500.\n"
               "2. Divide by the coefficients: 0.400 ÷ 2 = 0.200 and 0.500 ÷ 3 = 0.167. Cl₂ is limiting.\n"
               "3. AlCl₃: 0.500 × 2/3 = 0.333 mol, or 44.5 g.\n"
               "4. Yield: 40.0 ÷ 44.5 = 89.9%.\n"
               "5. Check by mass: 0.400 − 0.333 = 0.067 mol of Al, or 1.8 g, is left over. 44.5 + 1.8 = 46.3 g, and 10.8 + 35.5 = 46.3 g."),
        screen("Reading a graph of mixtures",
               "Two solutions are mixed in different proportions, always with the same total volume, and the product is measured. The product is greatest where neither reactant is left over. On one side of that peak one reactant runs out, and on the other side the other does.",
               ["At the peak the moles are in the ratio of the formula or of the coefficients.",
                "Equal molarities: the volumes at the peak give the ratio directly.",
                "Different molarities: multiply each volume by its molarity first, then take the ratio."]),
    ],
    "reaction_types": [
        screen("Plan: count every ion",
               "Write each strong electrolyte as separate ions and count the millimoles of each: mL × M. Let the ions that react form a solid or water, or trade electrons, until one of them runs out. The rest are spectators and stay as they were. What is left answers the question.",
               ["Ion left over: (millimoles at the start − millimoles used) ÷ the total number of mL.",
                "Conductivity needs free ions. It is lowest when the reacting ions have become a solid and water.",
                "Redox titration: electrons lost = electrons gained. The half-reactions give the mole ratio.",
                "Common slip: one unit of CaCl₂ gives two Cl⁻, and one unit of Al₂(SO₄)₃ gives five ions."]),
        screen("Worked example: titrating with electrons",
               "25.0 mL of a solution of Fe²⁺ needs 18.0 mL of 0.0200 M KMnO₄ to react completely. The half-reactions are MnO₄⁻ + 8H⁺ + 5e⁻ → Mn²⁺ + 4H₂O and Fe²⁺ → Fe³⁺ + e⁻. What is the concentration of Fe²⁺?",
               ["The step in the middle is a count of electrons, which both half-reactions share.",
                "MV = MV does not work here: the ions do not react 1 to 1."],
               "1. MnO₄⁻ used: 18.0 mL × 0.0200 M = 0.360 mmol.\n"
               "2. Electrons gained: 0.360 × 5 = 1.80 mmol.\n"
               "3. Each Fe²⁺ gives 1 electron, so there were 1.80 mmol of Fe²⁺.\n"
               "4. 1.80 mmol ÷ 25.0 mL = 0.0720 M.\n"
               "5. Check: the volumes are not very different and each MnO₄⁻ takes 5 Fe²⁺, so the iron solution should be a few times stronger than 0.0200 M. It is 3.6 times."),
    ],
    "rate_laws": [
        screen("Plan: compare by factors",
               "Compare two trials at a time and think in factors, not differences. By what factor did each concentration change, and by what factor did the rate? The order is the power that joins the two. If both concentrations changed, divide out the effect of the one you already know.",
               ["New trial: rate = known rate × (factor for A)ᵐ × (factor for B)ⁿ. You may not need k at all.",
                "A gas squeezed to 1/4 of its volume: every concentration is 4 times as large.",
                "First order: count half-lives. A fall to 1/32 is 5 half-lives, whatever the starting amount.",
                "Which plot is straight? [A] zero order, ln[A] first order, 1/[A] second order, all against time."]),
        screen("Worked example: the law, then k",
               "Initial rates for A + B → C. Trial 1: [A] 0.10 M, [B] 0.10 M, rate 0.010 M/s. Trial 2: [A] 0.20 M, [B] 0.10 M, rate 0.040 M/s. Trial 3: [A] 0.20 M, [B] 0.30 M, rate 0.120 M/s. Find the rate law and k, with its units.",
               ["Choose pairs of trials in which only one concentration changes: 1 and 2, then 2 and 3.",
                "The orders come from the data, not from the coefficients of the equation."],
               "1. Trials 1 and 2: [A] × 2, rate × 4 = 2². Second order in A.\n"
               "2. Trials 2 and 3: [B] × 3, rate × 3. First order in B.\n"
               "3. Rate = k[A]²[B].\n"
               "4. From trial 1: k = 0.010 ÷ ((0.10)²(0.10)) = 10. The units are (M/s) ÷ M³ = 1/(M²·s).\n"
               "5. Check with trial 3, which was not used for k: 10(0.20)²(0.30) = 0.120 M/s."),
    ],
    "mechanisms_energy": [
        screen("Plan: two tests for a mechanism",
               "A proposed mechanism must pass two tests. Its steps must add up to the overall equation, and its slow step must give the measured rate law. If the slow step uses an intermediate, trade it for reactants by using the fast equilibrium in front of it.",
               ["Made, then used up: an intermediate. Used, then made again: a catalyst. Neither is in the overall equation.",
                "Fast equilibrium first: the intermediate is proportional to that step's reactants, coefficients as powers.",
                "Energy profile with two steps: measure each climb from the low point just before it. The larger climb is slow.",
                "Reverse reaction: read the same profile from right to left, starting at the products."]),
        screen("Worked example: an intermediate in the law",
               "A proposed mechanism for 2NO + O₂ → 2NO₂ has two steps. Step 1 (fast, at equilibrium): 2NO ⇌ N₂O₂. Step 2 (slow): N₂O₂ + O₂ → 2NO₂. The measured rate law is rate = k[NO]²[O₂]. Is the mechanism possible?",
               ["Do both tests. A mechanism that passes only one is ruled out.",
                "Passing both does not prove a mechanism. It only means that the data allow it."],
               "1. Add the steps: N₂O₂ is made and used up, so it cancels. That leaves 2NO + O₂ → 2NO₂. The first test is passed.\n"
               "2. The slow step gives rate = k₂[N₂O₂][O₂].\n"
               "3. N₂O₂ is an intermediate. From step 1, K = [N₂O₂]/[NO]², so [N₂O₂] = K[NO]².\n"
               "4. Put it in: rate = k₂K[NO]²[O₂]. This has the measured form, with k = k₂K.\n"
               "5. Check: no intermediate is left in the law. Twice the [NO] gives 4 times the rate."),
    ],
    "calorimetry": [
        screen("Plan: one heat balance, stage by stage",
               "Draw a temperature line and mark every stage: warming, melting, warming again. Each stage has its own q. Then set the heat given off by what cools equal to the heat taken in by what warms. The final temperature stands on both sides.",
               ["Temperature changes: q = mcΔT. State changes: q = amount × enthalpy of the change, with no ΔT.",
                "Ice in water: once it has melted it must also be warmed from 0°C, as water.",
                "Two mixtures compared: ΔT goes as heat ÷ total mass. Twice the heat in twice the mass gives the same ΔT.",
                "Solution warms: ΔH of the reaction is negative. Divide by the moles that reacted, not the moles added."]),
        screen("Worked example: how much ice?",
               "How many grams of ice at 0°C must be stirred into 200 g of water at 25.0°C to cool it to 5.0°C? No heat enters or leaves. (Heat of fusion of ice: 334 J/g; specific heat of water: 4.18 J/(g·°C))",
               ["Each gram of ice takes in heat twice: to melt, and then to warm from 0°C to 5.0°C.",
                "The unknown is the mass of ice, so find the heat taken in by one gram."],
               "1. The water gives off (200)(4.18)(25.0 − 5.0) = 16,720 J.\n"
               "2. One gram of ice takes in 334 J to melt and (4.18)(5.0) = 20.9 J to warm: 354.9 J.\n"
               "3. Mass: 16,720 ÷ 354.9 = 47.1 g.\n"
               "4. Check: melting alone would need 16,720 ÷ 334 = 50.1 g. The meltwater helps with the cooling, so a little less is enough."),
        screen("What does a mistake do to ΔH?",
               "The heat for each mole is mcΔT ÷ n, with m the mass that warms and n the moles that react. Follow a mistake to one of these. ΔT and m are on top, so too large a value raises the result. n is underneath, so too large a value lowers it.",
               ["Heat lost to the cup or the room: ΔT is too small, and so is the heat for each mole.",
                "n recorded larger than the amount that reacted: the heat for each mole comes out too small.",
                "The same error in both temperatures cancels in ΔT. How fast the solid dissolves does not matter."]),
    ],
    "enthalpy": [
        screen("Plan: add equations until they match",
               "Write the target equation first, balanced. Then use what is given so that everything else cancels: reverse an equation, multiply it, or build each substance from its elements. Only after the substances match do you add the numbers.",
               ["Enthalpies of formation: products − reactants. Bond energies: bonds broken − bonds formed.",
                "Enthalpies of burning: reactants − products, because the products are burned in reverse.",
                "One unknown in the sum: write the whole equation with coefficients, then solve for it.",
                "Count the bonds in all the molecules: 2 NH₃ hold 6 N–H bonds."]),
        screen("Worked example: heat from a mass of fuel",
               "How much heat is released when 8.82 g of propane, C₃H₈(g), burns to CO₂(g) and H₂O(l)? (ΔH°f: C₃H₈ −104.6, CO₂ −393.5, H₂O(l) −285.8 kJ/mol. Molar mass of C₃H₈: 44.1 g/mol)",
               ["The enthalpy of the equation is for 1 mol of propane. The sample is less than that.",
                "O₂ is an element in its standard state, so its ΔH°f is 0."],
               "1. Balance: C₃H₈ + 5O₂ → 3CO₂ + 4H₂O.\n"
               "2. Products: 3(−393.5) + 4(−285.8) = −2,323.7 kJ.\n"
               "3. Subtract the reactants: −2,323.7 − (−104.6) = −2,219.1 kJ for 1 mol.\n"
               "4. Sample: 8.82 ÷ 44.1 = 0.200 mol.\n"
               "5. 0.200 × 2,219.1 = 444 kJ released.\n"
               "6. Check: burning a fuel must give a negative ΔH, and 1/5 of a mole gives 1/5 of about 2,200 kJ."),
    ],
    "equilibrium_constants": [
        screen("Plan: fill in the table, then use K",
               "Make a table with the rows start, change and equilibrium. The changes follow the coefficients, with a single unknown x. One piece of information fixes x: a total pressure, a percent that reacted, or K. Finish the last row before you write the expression for K.",
               ["Total pressure given: write the sum of the last row with x. For A ⇌ B + C it is the starting pressure + x.",
                "Percent reacted: x is that share of the starting amount, not of what is left.",
                "Sudden change: put the new values into Q. Halving the volume doubles every concentration.",
                "K changes only with temperature. Q is what you compare with it."]),
        screen("Worked example: K, then a squeeze",
               "0.80 mol of PCl₅ is put in an empty 2.0 L container. At equilibrium 25% of it has broken down: PCl₅(g) ⇌ PCl₃(g) + Cl₂(g). Find K. The volume is then cut to 1.0 L at the same temperature. Which way does the reaction go?",
               ["Go to molarity first. K needs concentrations, not moles.",
                "For the second part K stays the same. Work out Q."],
               "1. Start: 0.80 ÷ 2.0 = 0.40 M. x = 0.25(0.40) = 0.10 M.\n"
               "2. Equilibrium: PCl₅ 0.30 M, PCl₃ 0.10 M, Cl₂ 0.10 M.\n"
               "3. K = (0.10)(0.10) ÷ 0.30 = 0.033.\n"
               "4. Half the volume doubles each one: Q = (0.20)(0.20) ÷ 0.60 = 0.067.\n"
               "5. Q > K, so the reaction goes toward PCl₅.\n"
               "6. Check: K is below 1, and most of the PCl₅ is indeed still there. A squeeze favors the side with fewer moles of gas, here PCl₅."),
    ],
    "equilibrium_shifts": [
        screen("Plan: compare Q with K",
               "A change in amounts or volume changes Q. A change in temperature changes K. Nothing else moves an equilibrium. Write the expression, see which of the two values has changed, and compare them: with Q < K the reaction runs forward, with Q > K it runs back.",
               ["Which solid forms first? Find the anion concentration each one needs. The smaller one is reached first.",
                "The first solid stays at equilibrium, so its Ksp still tells you how much of its cation is left.",
                "Table of yields: change one condition at a time. More product when hotter means endothermic.",
                "Reactions that add: multiply the K values. A reversed reaction has 1/K."]),
        screen("Worked example: will a solid form?",
               "50 mL of 0.0040 M M²⁺ is mixed with 150 mL of 0.020 M X⁻. For MX₂, Ksp = 4.0 × 10⁻⁹. Does MX₂ precipitate? To what value would [X⁻] have to fall for the solid to stop forming, if [M²⁺] did not change?",
               ["Mixing dilutes both ions. Use the total volume, 200 mL, before you find Q.",
                "The formula is MX₂, so [X⁻] is squared. Do not double it as well: it is already the whole concentration."],
               "1. After mixing: [M²⁺] = 0.0040(50/200) = 0.0010 M. [X⁻] = 0.020(150/200) = 0.015 M.\n"
               "2. Q = [M²⁺][X⁻]² = (0.0010)(0.015)² = 2.25 × 10⁻⁷.\n"
               "3. Q > Ksp, so MX₂ precipitates.\n"
               "4. At the limit [X⁻]² = 4.0 × 10⁻⁹ ÷ 0.0010 = 4.0 × 10⁻⁶, so [X⁻] = 0.0020 M.\n"
               "5. Check: 0.015 is 7.5 times 0.0020, and 7.5² = 56.25. Q is 56.25 times Ksp as well."),
    ],
    "ph_weak_acids": [
        screen("Plan: what controls the H⁺?",
               "Decide what sets [H⁺] before you use a formula. A strong acid gives up all of its H⁺. A weak acid alone gives about √(Ka × C). After an acid and a base are mixed, it is whatever is left over, in the total volume. React in moles first and take the logarithm last.",
               ["From pH back to a weak acid: C ≈ [H⁺]² ÷ Ka, which is much more than [H⁺].",
                "Titration uses every mole of the acid, ionized or not. Equal pH does not mean equal amounts.",
                "Weak base or salt of a weak acid: Kb = Kw ÷ Ka, find [OH⁻], then pH = 14 − pOH.",
                "The stronger the acid, the weaker its conjugate base. K > 1 when the stronger acid gives up the proton."]),
        screen("Worked example: the pH of a salt",
               "NaA is the salt of a weak acid HA with Ka = 4.0 × 10⁻⁸. What is the pH of a 0.40 M solution of NaA at 25°C? (Kw = 1.0 × 10⁻¹⁴)",
               ["Na⁺ does nothing. A⁻ is a weak base, so the first concentration you find is [OH⁻].",
                "Ka belongs to HA. The reaction here is A⁻ + H₂O ⇌ HA + OH⁻, with Kb."],
               "1. Kb = 1.0 × 10⁻¹⁴ ÷ 4.0 × 10⁻⁸ = 2.5 × 10⁻⁷.\n"
               "2. [OH⁻] ≈ √(2.5 × 10⁻⁷ × 0.40) = √(1.0 × 10⁻⁷) = 3.16 × 10⁻⁴ M.\n"
               "3. pOH = −log(3.16 × 10⁻⁴) = 3.50.\n"
               "4. pH = 14.00 − 3.50 = 10.50.\n"
               "5. Check: a basic salt must give a pH above 7. Only 3.16 × 10⁻⁴ ÷ 0.40 = 0.08% of the A⁻ reacted, so using 0.40 M for it was fair."),
    ],
    "buffers_titrations": [
        screen("Plan: moles react first, ratio second",
               "Strong acid or base that is added reacts completely before any equilibrium matters. Write the moles before and after that reaction. Then see what is there: both HA and A⁻, only A⁻, or extra strong base. Only with both present does pH = pKa + log([A⁻]/[HA]) apply.",
               ["Both are in the same solution, so the ratio of moles is the ratio of concentrations.",
                "log 2 = 0.30: a pH 0.30 above the pKa means twice as much A⁻ as HA.",
                "Equivalence point: what is left is a salt. A⁻ from a weak acid puts the pH above 7.",
                "Indicator: its range must include the pH at the equivalence point, which is not always 7."]),
        screen("Worked example: the pKa from one reading",
               "A student dissolves 6.00 mmol of an unknown weak acid, HA, in water and adds 20.0 mL of 0.100 M NaOH. A meter then reads pH 4.40. What is the pKa of the acid? How many mL of the NaOH does it take in all to react with every HA? (log 0.50 = −0.30)",
               ["Each OH⁻ turns one HA into one A⁻. Work in millimoles: mL × M.",
                "For acid or base added to a finished buffer, the exam asks why the pH hardly changes, not for the new pH."],
               "1. OH⁻ added: 20.0 × 0.100 = 2.00 mmol, so A⁻ is 2.00 mmol and HA is 6.00 − 2.00 = 4.00 mmol.\n"
               "2. Ratio [A⁻]/[HA] = 2.00 ÷ 4.00 = 0.50.\n"
               "3. 4.40 = pKa + log 0.50 = pKa − 0.30, so pKa = 4.70.\n"
               "4. All 6.00 mmol need 6.00 ÷ 0.100 = 60.0 mL. The pKa is 4.70.\n"
               "5. Check: halfway there, at 30.0 mL, the pH equals the pKa, 4.70. At 20.0 mL it is still lower, as measured."),
        screen("What does a mistake do to a titration?",
               "The concentration of the acid is M(base) × V(base) ÷ V(acid). Ask what the mistake changes: the volume of base that the buret shows, the molarity written on the bottle, or the amount of acid that really was in the flask. Moles matter in the flask, not concentrations.",
               ["More base used than the acid needed, such as going past the end point: result too high.",
                "Less acid in the flask than the pipet's mark says: less base is needed, and the result is too low.",
                "Water added to the flask after the acid was measured: no error, because the moles are the same."]),
    ],
    "entropy_free_energy": [
        screen("Plan: get ΔH° and ΔS°, then move T",
               "Hard questions give one condition and ask about another. Use the first to find ΔH° and ΔS°, which hardly change with temperature. Then put in the new T. For boiling at 1 atm, ΔG° = 0 at the boiling point, so there ΔS° = ΔH° ÷ T.",
               ["K falls when the reaction is heated: exothermic. K rises: endothermic.",
                "K > 1 goes with ΔG° < 0. Put that beside the sign of ΔH° to find the sign of ΔS°.",
                "Reactions in a row: add the ΔG° values, multiply the K values.",
                "ΔS° is usually in J and ΔH° in kJ. Divide ΔS° by 1,000 before you multiply it by T."]),
        screen("Worked example: from 300 K to 500 K",
               "For a reaction, ΔH° = −90.0 kJ/mol, and at 300 K ΔG° = −30.0 kJ/mol. Assume that ΔH° and ΔS° do not change with temperature. What is ΔG° at 500 K, and at what temperature does its sign change?",
               ["ΔS° is not given, but the numbers at 300 K hold it.",
                "ΔG° itself changes with T, so −30.0 kJ/mol cannot be used at 500 K."],
               "1. ΔG° = ΔH° − TΔS°, so −30.0 = −90.0 − 300ΔS°.\n"
               "2. ΔS° = −60.0 ÷ 300 = −0.200 kJ/(mol·K).\n"
               "3. At 500 K: ΔG° = −90.0 − 500(−0.200) = +10.0 kJ/mol.\n"
               "4. ΔG° = 0 at T = 90.0 ÷ 0.200 = 450 K.\n"
               "5. Check: ΔH° and ΔS° are both negative, so the reaction is favorable only when it is cool enough. 450 K lies between 300 K, where ΔG° is negative, and 500 K, where it is positive."),
    ],
    "electrochemistry": [
        screen("Plan: follow the electrons",
               "Write the two half-reactions and decide which one is the reduction. The electrode that gains mass is the cathode. Volts come from the difference between two reduction potentials. Grams and time come from moles of electrons. Keep the two kinds of question apart.",
               ["E° belongs to a half-reaction and is never multiplied by a coefficient. Moles of electrons are.",
                "Unknown metal: put what you know into E°cell = E°(cathode) − E°(anode) and solve.",
                "Grams to grams: mass → moles of metal → moles of electrons → moles of the other metal → mass.",
                "Cells in series carry the same charge, so the same moles of electrons pass through each."]),
        screen("Worked example: time and two metals",
               "A current of 5.00 A deposits 6.35 g of copper from a solution of Cu²⁺. How long does that take? What mass of silver would the same charge deposit from Ag⁺? (Cu 63.5, Ag 107.9 g/mol; F = 96,500 C/mol)",
               ["Moles of electrons link the copper, the time and the silver. Find them first.",
                "1 A is 1 coulomb each second, so the time comes out in seconds."],
               "1. Copper: 6.35 ÷ 63.5 = 0.100 mol.\n"
               "2. Each Cu²⁺ takes 2 electrons: 0.200 mol of electrons.\n"
               "3. Charge: 0.200 × 96,500 = 19,300 C.\n"
               "4. Time: 19,300 ÷ 5.00 = 3,860 s, about 64 min.\n"
               "5. Silver: each Ag⁺ takes 1 electron, so 0.200 mol, or 21.6 g.\n"
               "6. Check: the same electrons give twice as many moles of silver as of copper, because Ag⁺ needs half as many for each ion."),
        screen("When the cell is not standard",
               "E° is for solutions at 1 M. As a cell runs, products build up, Q rises toward K, and the voltage falls until it is zero at equilibrium. To judge a change, write Q for the cell reaction and ask whether the change moves Q toward K or away from it.",
               ["Smaller Q (less product ion or more reactant ion): farther from K, so a higher voltage.",
                "Larger Q: closer to K, so a lower voltage.",
                "Solid electrodes are not in Q. A bigger one lasts longer but does not raise the voltage.",
                "Argue with Q and K, not with Le Châtelier: a working cell is not at equilibrium."]),
    ],
}
