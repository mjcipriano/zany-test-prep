"""Free-response tasks for the four science courses: one full Section II each, and one more long question.

Biology: 2 long (9 points) and 4 short (4). Chemistry: 3 long (10) and 4 short (4). Physics 1: the four
named types (10, 12, 10, 8). Environmental Science: 3 of 10 points. The extra task is another graphing
question, another long question, another Translation Between Representations and another calculation
question. The format was read on the College Board's pages (docs/fact-checks/frq-science.md).

Every experiment, town and data set is invented. The numbers behind tables, graphs and answers are the
constants below; tools/tests/test_frq_science.py works the answers out again from them. The app cannot
take a drawing, so a drawing task has a rubric that says what the drawing must show and a model answer
that describes it.
"""
from __future__ import annotations

from . import figures as F


def _p(label, prompt, rows, answer):
    rows = [rows] if isinstance(rows, str) else rows
    return {"label": label, "prompt": prompt, "rubric": [{"points": 1, "text": t} for t in rows], "answer": answer}


def _text(title, text):
    return {"type": "passage", "title": title, "text": text}


def _table(caption, headers, rows):
    return {"type": "table", "table": {"caption": caption, "headers": list(headers),
                                       "rows": [[str(c) for c in row] for row in rows]}}


def _set(title, *parts):
    return {"type": "set", "title": title, "parts": list(parts)}


# --------------------------------------------------------------------------- the numbers

# Biology: (mean, 2 standard errors) unless noted.
FROG = [("Buffer only", (5.1, 0.6), (42, 4)), ("MSH", (24.8, 2.2), (86, 5)), ("Melatonin", (2.2, 0.5), (15, 3)),
        ("MSH + blocker", (25.3, 2.4), (40, 5)), ("Forskolin", (29.6, 2.6), (88, 4))]
CLOVER = [("None", (0.6, 0.1), (2.4, 0.3), (48, 6)), ("Low", (1.5, 0.2), (2.6, 0.3), (31, 5)),
          ("High", (3.0, 0.3), (3.1, 0.3), (4, 2))]
TRP_MIN = [0, 5, 10, 15, 20, 25, 30]
TRP = {"Normal": [100, 100, 100, 40, 12, 5, 5], "Mutant": [110, 110, 110, 110, 110, 110, 110]}
BEETLE = [(0, (12, 4), (12, 4)), (2, (21, 5), (13, 4)), (4, (38, 6), (11, 4)), (6, (57, 6), (14, 5)), (8, (71, 5), (12, 4))]

# Chemistry.
FORMIC = {"Ka": 1.8e-4, "acid_mL": 25.00, "base_M": 0.150, "base_mL": 30.00, "buffer_pH": 4.00}
SULF = {"k": 2.2e-5, "times": [0, 10000, 20000, 30000, 40000], "P": [0.800, 0.642, 0.515, 0.413, 0.332],
        "ln": [-0.223, -0.443, -0.664, -0.884, -1.103], "dH": 58.0, "dS": 160.0}
ZINC = {"E_zinc": -1.26, "E_oxygen": 0.40, "mA": 1.50, "hours": 400}
COBALT = {"conc": [0, 0.025, 0.050, 0.075, 0.100], "A": [0, 0.12, 0.24, 0.36, 0.48], "mass": 0.595, "L": 0.05000, "sample_A": 0.24}
KCL = {"mass": 8.00, "water": 100.0, "T0": 22.0, "T1": 17.9, "c": 4.18}
SODA = {"P_total": 0.96, "P_CO2_new": 0.80}
SHELL = {"mass": 0.500, "HCl_mL": 50.0, "HCl_M": 0.250, "NaOH_mL": 30.5, "NaOH_M": 0.100, "T": 296, "P": 0.980, "Ksp": 3.4e-9}

# Physics.
ROLL_H = [0.10, 0.20, 0.30, 0.40, 0.50]
ROLL_V = [1.13, 1.66, 1.97, 2.34, 2.55]

# Environmental science.
BUFFER = [(0, 9.1), (5, 8.0), (10, 6.9), (20, 5.4), (30, 5.0)]
WELL_YEARS = [1980, 1990, 2000, 2010, 2020]
WELL = {"Alder County": [20, 28, 38, 50, 64], "Birch County": [18, 18, 19, 19, 20]}
BUS = {"buses": 40, "miles": 30000, "mpg": 4.8, "kg_gal": 10.2, "kwh_mi": 2.0, "kg_kwh": 0.40}
PEOPLE = {"pop": 24_000_000, "birth": 34, "death": 9, "out": 5, "kg": 160, "yield": 2000}


def _pm(v):
    return f"{v[0]} ± {v[1]}"


# --------------------------------------------------------------------------- AP Biology

_RESULTS = "Interpreting and Evaluating Experimental Results"
_GRAPH = "Interpreting and Evaluating Experimental Results with Graphing"
_BIO_DIR = "Answer in complete sentences. An outline or a list on its own does not earn points on this exam."
_BIO_GRAPH = _BIO_DIR + " Draw the graph on paper, then score it with the guide."

BIO = [
    {
        "id": "frog-pigment-cells", "kind": _RESULTS, "title": "Why a Frog's Skin Darkens", "minutes": 25,
        "skill": "bio_signaling", "calculator": True, "directions": _BIO_DIR,
        "stimulus": _set(
            "Pigment Cells in Frog Skin",
            _text("Background",
                  "Some skin cells of frogs, called melanophores, hold many small sacs of black pigment. When the sacs spread "
                  "through a cell the skin looks dark, and when they gather at its center the skin looks pale. The hormone MSH "
                  "binds to a G protein–coupled receptor on the surface of these cells. The activated G protein switches on "
                  "adenylyl cyclase, the enzyme that makes cyclic AMP (cAMP), and cAMP activates protein kinase A."),
            _text("The experiment",
                  "Researchers grew melanophores in dishes and gave each group of dishes one of five treatments for 30 "
                  "minutes, all in the same buffer: buffer only; MSH; melatonin, another hormone; MSH together with a "
                  "blocker that enters the cells and keeps protein kinase A from working; or forskolin, a drug that "
                  "enters cells and switches on adenylyl cyclase directly. They then measured the cAMP in the cells and "
                  "the percent of each cell's area that was covered by pigment. Table 1 shows the results."),
            _table("Table 1. Mean ± 2 standard errors. cAMP is in picomoles per milligram of protein. Area is the percent "
                   "of cell area covered by pigment.", ["Treatment", "cAMP", "Area"],
                   [(n, _pm(a), _pm(b)) for n, a, b in FROG])),
        "parts": [
            _p("A", "Describe how the binding of a hormone to the outside of a G protein–coupled receptor leads to a change on "
                    "the inside of the cell.",
               "Says that binding changes the shape of the receptor, and that the changed receptor activates the G protein on "
               "the inner side of the membrane. Accept \"the G protein trades GDP for GTP\" for the activation. Do not accept an "
               "answer in which the hormone itself enters the cell.",
               "When the hormone binds, the receptor protein changes shape. The part of the receptor that faces the cytoplasm "
               "can then activate a G protein, which exchanges GDP for GTP and goes on to switch other membrane proteins, such "
               "as adenylyl cyclase, on or off. The hormone itself stays outside."),
            _p("B(i)", "Identify one dependent variable in the experiment.",
               "Names either the amount of cAMP in the cells or the percent of cell area covered by pigment. Do not accept a "
               "treatment, such as MSH.",
               "One dependent variable is the percent of each cell's area that is covered by pigment."),
            _p("B(ii)", "Justify the use of the buffer-only treatment.",
               "Says that it gives the cAMP level or pigment area of cells that get no hormone or drug, so that the effect of "
               "the added substance can be judged against it. The word \"control\" with no reason does not earn the point.",
               "The hormones and drugs were all given in buffer. The buffer-only dishes show how much cAMP the cells hold, and how "
               "far their pigment spreads, without any hormone or drug. A difference between them and another group can then be put "
               "down to the substance added and not to the buffer or the handling."),
            _p("B(iii)", "Justify the use of the forskolin treatment.",
               "Says that forskolin raises cAMP without the receptor (or without MSH), so the group tests whether a rise in "
               "cAMP is enough by itself to spread the pigment.",
               "Forskolin turns on adenylyl cyclase without MSH or its receptor. The treatment therefore shows whether more cAMP "
               "is enough on its own to make the pigment spread, or whether the receptor has to do something else as well."),
            _p("C(i)", "Calculate the percent increase in mean pigment-covered area in cells given MSH compared with cells given "
                       "buffer only. Round to the nearest whole number.",
               "Gets 105% from (86 − 42) ÷ 42 × 100. Accept 104.8%. Do not accept 44%, which is the difference in percentage "
               "points.",
               "(86 − 42) ÷ 42 × 100 = 104.8, so the mean area is about 105% greater with MSH."),
            _p("C(ii)", "Describe the effect of the blocker on cells given MSH, for both of the measurements in Table 1.",
               "Says both that the blocker made no significant difference to cAMP (25.3 against 24.8, with overlapping "
               "intervals) and that it kept the pigment area down (40% against 86%, near the buffer-only 42%).",
               "The blocker did not change cAMP: 25.3 ± 2.4 with it and 24.8 ± 2.2 without it, and these intervals overlap. It did "
               "stop the pigment from spreading. The area was 40 ± 5%, far below the 86 ± 5% with MSH alone and about the same as "
               "the 42 ± 4% with buffer."),
            _p("C(iii)", "Based on the data, determine whether protein kinase A acts before or after the production of cAMP in this "
                         "pathway. Support your answer with evidence.",
               "Says after, and supports it with the high cAMP level in the MSH + blocker group although the pigment did not "
               "spread.",
               "It acts after cAMP is made. With protein kinase A blocked, the cells still made as much cAMP as cells given MSH "
               "alone, yet the pigment did not spread. The block must lie between cAMP and the movement of the pigment."),
            _p("D(i)", "In a mutant line of melanophores the MSH receptor can bind MSH but cannot activate its G protein. Predict "
                       "the mean percent of cell area covered by pigment if these mutant cells are given MSH and forskolin "
                       "together.",
               "Predicts a high value, close to the 88% of the forskolin group. Accept any value from 84% to 92%, or \"about "
               "the same as with forskolin alone.\"",
               "About 88% of the cell area would be covered, the same as in normal cells given forskolin."),
            _p("D(ii)", "Justify your prediction.",
               "Explains that forskolin acts on adenylyl cyclase, which comes after the receptor and the G protein, so cAMP is "
               "made and protein kinase A is activated even though the receptor does not work.",
               "The mutation breaks the pathway at the step from receptor to G protein, so MSH has no effect on these cells. "
               "Forskolin acts further along, on adenylyl cyclase itself. The cells would still make cAMP, the cAMP would "
               "activate protein kinase A, and the pigment would spread."),
        ],
        "tips": ["\"Justify\" a control by saying what comparison it makes possible. Naming it a control is not enough.",
                 "When a table has two measurements, look at each one separately before you describe an effect."],
    },
    {
        "id": "clover-nodules", "kind": _GRAPH, "title": "Clover With and Without Its Bacteria", "minutes": 25,
        "skill": "bio_ecology", "calculator": True, "directions": _BIO_GRAPH,
        "stimulus": _set(
            "Nitrogen for Clover",
            _text("Background",
                  "Clover roots can form small swellings called nodules, which house bacteria known as rhizobia. The bacteria "
                  "turn nitrogen gas from the air into ammonia that the plant can use. The energy for this comes from sugar "
                  "that the plant sends down from its leaves."),
            _text("The experiment",
                  "A student grew clover in pots of clean sand and watered them with a solution that had every mineral a plant "
                  "needs except nitrogen. One third of the pots got no nitrate, one third got a low dose, and one third a high "
                  "dose. In each third, half the pots were given rhizobia and half were not. There were 12 plants in each of "
                  "the six groups. After eight weeks the student dried and weighed the shoots and counted the nodules. No "
                  "nodules were found on plants without rhizobia."),
            _table("Table 1. Mean dry mass of shoots in grams ± 2 standard errors, without and with rhizobia",
                   ["Nitrate", "Without", "With"], [(n, _pm(a), _pm(b)) for n, a, b, _ in CLOVER]),
            _table("Table 2. Mean number of nodules per plant ± 2 standard errors, plants with rhizobia",
                   ["Nitrate", "Nodules"], [(n, _pm(c)) for n, _, _, c in CLOVER])),
        "parts": [
            _p("A", "Describe one way in which a plant uses the nitrogen it takes in.",
               "Names a nitrogen-containing molecule that the plant builds: amino acids or proteins (or enzymes), nucleic acids "
               "(DNA, RNA), ATP or chlorophyll. Do not accept \"for growth\" alone, or carbohydrates such as glucose or cellulose.",
               "The plant builds nitrogen into the amino groups of amino acids, which it joins into proteins such as enzymes."),
            _p("B(i)", "Using the data in Table 1, construct a graph that allows the dry mass of all six groups to be compared.",
               ["Graph type: a bar graph with separate bars for the six groups, set out so that \"without\" and \"with\" can be "
                "compared at each nitrate level. Do not accept a line graph: the nitrate levels are given as names, not amounts.",
                "Plotting: all six bars reach the right heights (0.6, 2.4, 1.5, 2.6, 3.0 and 3.1), and each has an error bar of the "
                "right size (for example 2.1 to 2.7 for no nitrate with rhizobia).",
                "Labels: the vertical axis is labeled as dry mass of shoots with the unit grams, the horizontal axis as nitrate "
                "level, and a key or labels tell the bars with rhizobia from the bars without."],
               "The graph has \"Nitrate level\" on the horizontal axis, with the groups None, Low and High, and \"Mean dry mass of "
               "shoots (g)\" on the vertical axis, with an even scale from 0 to 3.5. At each level two bars stand side by side, "
               "open for plants without rhizobia and striped for plants with them, and a key says so. The heights are 0.6 and 2.4 at "
               "None, 1.5 and 2.6 at Low, and 3.0 and 3.1 at High. Error bars run from 0.5 to 0.7, 2.1 to 2.7, 1.3 to 1.7, 2.3 to "
               "2.9, 2.7 to 3.3 and 2.8 to 3.4."),
            _p("B(ii)", "Based on the data, determine the nitrate levels at which rhizobia made a statistically significant "
                        "difference to dry mass.",
               "Names both no nitrate and low nitrate, and does not name high nitrate. A reason is not required.",
               "Rhizobia made a significant difference with no nitrate and with low nitrate. The error bars of the two groups do "
               "not overlap at those levels, but they do overlap at high nitrate."),
            _p("C(i)", "Describe the relationship between nitrate level and the number of nodules on plants with rhizobia.",
               "Says that the more nitrate the plants got, the fewer nodules they had (a negative or inverse relationship).",
               "The number of nodules falls as nitrate rises, from about 48 per plant with no nitrate to 31 at the low dose and "
               "only 4 at the high dose."),
            _p("C(ii)", "Calculate the percent increase in mean dry mass that came with rhizobia in plants that got no nitrate.",
               "Gets 300% from (2.4 − 0.6) ÷ 0.6 × 100. Do not accept 400%, which is the larger mass as a percent of the smaller.",
               "(2.4 − 0.6) ÷ 0.6 × 100 = 300%."),
            _p("D(i)", "A mutant strain of rhizobia enters clover roots and forms nodules, but its nitrogen-fixing enzyme does not "
                       "work. Predict the mean dry mass of clover grown with this strain and no nitrate, compared with the "
                       "no-nitrate plants in the experiment that had no bacteria.",
               "Predicts about the same mass (about 0.6 g) or a smaller one. Do not accept a larger mass.",
               "The plants would weigh about 0.6 g or a little less, no more than the plants without bacteria."),
            _p("D(ii)", "Justify your prediction.",
               "Explains that bacteria that cannot fix nitrogen give the plant no ammonia, so growth is still held back by lack of "
               "nitrogen. An answer that predicted a smaller mass may instead point out that the plant also loses sugar to the "
               "nodules and gets nothing back.",
               "Without a working enzyme the bacteria cannot turn nitrogen gas into ammonia, so these plants are as short of "
               "nitrogen as plants with no bacteria and can make no more protein. They may even do worse, because they still send "
               "sugar to the nodules and get no nitrogen in return."),
        ],
        "tips": ["Choose the type of graph from the horizontal variable: names call for bars, and measured amounts such as time call "
                 "for a line.",
                 "Error bars of ± 2 standard errors that do not overlap show a significant difference."],
    },
    {
        "id": "daphnia-helmets", "kind": "Scientific Investigation", "title": "Water Fleas That Grow Helmets", "minutes": 10,
        "skill": "bio_heredity", "calculator": True, "directions": _BIO_DIR,
        "stimulus": _text(
            "Helmets on Demand",
            "The water flea Daphnia lumholtzi, a tiny animal that lives in lakes, is eaten by fish. Some individuals have a long "
            "pointed helmet on the head, which protects them from fish, and others have a short one.\n\n"
            "Researchers think that a substance released by fish causes young water fleas to grow long helmets. They take 60 "
            "newborns that a single female has produced asexually, so that all 60 have the same genotype. They raise 30 of them in "
            "filtered water from a tank in which fish have been living and 30 in filtered water from a tank without fish. No fish "
            "are present with the water fleas. After ten days the researchers measure the length of each helmet as a percent of "
            "body length.\n\n"
            "In a second experiment, females with long helmets and females with short helmets are given the same amount of food. "
            "Those with long helmets lay fewer eggs."),
        "parts": [
            _p("A", "Describe how individuals with the same genotype can have different phenotypes.",
               "Says that the environment affects which genes are expressed, or how much, so the same genes give different traits in "
               "different conditions. Do not accept an answer that rests on mutations or on different alleles.",
               "Conditions in the environment can change which genes are expressed and how strongly. Two individuals with the same "
               "alleles may therefore make different amounts of certain proteins and develop different traits."),
            _p("B", "Identify the control group in the first experiment.",
               "Names the 30 water fleas raised in filtered water from the tank without fish.",
               "The control group is the 30 newborns raised in filtered water from the tank that had no fish."),
            _p("C", "State a null hypothesis for the first experiment.",
               "Says that there is no difference in mean helmet length (as a percent of body length) between the group in water that "
               "held fish and the group in water that did not. Do not accept a statement that the fish water makes helmets longer or "
               "shorter.",
               "There is no difference in mean relative helmet length between water fleas raised in water from the fish tank and "
               "water fleas raised in water from the tank without fish."),
            _p("D", "The researchers predict that in a lake with no fish, water fleas that always grow a long helmet will become rarer "
                    "over many generations than those that grow a long helmet only when they sense fish. Justify this prediction.",
               "Connects the cost to fitness: with no fish the long helmet gives no protection but lowers the number of eggs, so those "
               "that always grow one leave fewer offspring and their alleles become less common.",
               "In a lake with no fish a long helmet does not save its owner from being eaten, but it still has a cost, since the "
               "second experiment shows that long-helmeted females lay fewer eggs. Water fleas that always grow long helmets would "
               "leave fewer offspring than those that keep a short helmet until they sense fish. The alleles for always growing "
               "a long helmet would become less common in each generation."),
        ],
        "tips": ["A null hypothesis names the variable that was measured and the groups being compared, and says there is no "
                 "difference."],
    },
    {
        "id": "brown-fat-heat", "kind": "Conceptual Analysis", "title": "Heat From Brown Fat", "minutes": 10,
        "skill": "bio_energetics", "calculator": True, "directions": _BIO_DIR,
        "stimulus": _text(
            "Mitochondria That Make Heat",
            "Newborn babies, and many mammals that are small or that hibernate, have a tissue called brown fat that helps to keep "
            "them warm. The inner membrane of its mitochondria holds a protein called UCP1. When UCP1 is active, protons can "
            "pass through it from the intermembrane space to the matrix. When UCP1 is inactive, protons return to the matrix "
            "mainly through ATP synthase."),
        "parts": [
            _p("A", "Describe the role of the electron transport chain in making a proton gradient across the inner mitochondrial "
                    "membrane.",
               "Says that energy released as electrons pass along the chain is used to pump protons from the matrix into the "
               "intermembrane space.",
               "Electrons from NADH and FADH₂ are passed along the proteins of the chain and release energy as they go. Some of the "
               "proteins use that energy to pump protons out of the matrix into the intermembrane space, where they become more "
               "concentrated."),
            _p("B", "Explain why cells with active UCP1 release more heat and make less ATP for each glucose molecule they break down.",
               "Explains that protons going through UCP1 bypass ATP synthase, so the energy stored in the gradient is given off as "
               "heat and is not used to join ADP and phosphate.",
               "ATP synthase makes ATP only when protons flow through it. Protons that cross through UCP1 bypass the enzyme, so the "
               "energy of the gradient is not captured in ATP. It is given off as heat."),
            _p("C", "A drug switches UCP1 on in brown fat cells that have plenty of sugar, fat and oxygen. Predict the effect of the "
                    "drug on the rate at which the cells use oxygen.",
               "Predicts that the cells use oxygen faster.",
               "The rate of oxygen use would increase."),
            _p("D", "Justify your prediction in part C.",
               "Reasons that the open channel lowers the proton gradient, so protons are easier to pump and electrons move along the "
               "chain faster, and that oxygen accepts the electrons at the end of the chain. Accept, in place of the gradient, that "
               "the cell oxidizes more fuel to make up for lost ATP.",
               "A steep proton gradient holds back the electron transport chain, because it is hard to pump protons against it. With "
               "UCP1 open the gradient falls, the pumps run faster, and electrons move along the chain faster. Oxygen is the final "
               "electron acceptor, so more of it is turned into water each minute."),
        ],
        "tips": ["Keep the two jobs apart: the electron transport chain builds the gradient, and ATP synthase uses it."],
    },
    {
        "id": "cave-beetle-tree", "kind": "Analyze Model or Visual Representation", "title": "Beetles That Lost Their Eyes",
        "minutes": 10, "skill": "bio_evolution", "calculator": True,
        "directions": _BIO_DIR + " Draw the diagram for part C on paper, then score it with the guide.",
        "stimulus": _set(
            "Five Species of Beetle",
            _text("Background",
                  "Species A, B and D live in streams and have working eyes. Species C and E live in dark water underground, each "
                  "in a different cave system, and have no eyes. The common ancestor of all five species lived in streams and had "
                  "eyes. Figure 1 shows how the species are related, based on their DNA. Species B, C, D and E all have a notch in "
                  "the front leg. Species A does not, and neither did the common ancestor of the five."),
            F.stimulus(F.tree(
                F.node("", F.node("A (eyes)"), F.node("", F.node("", F.node("B (eyes)"), F.node("C (no eyes)")),
                                                      F.node("", F.node("D (eyes)"), F.node("E (no eyes)")))),
                style="cladogram", caption="Figure 1. Relationships among five species of beetle",
                alt="Species A branches off first. The branch leading to the other four species then splits in two: one branch leads "
                    "to species B and C, and the other leads to species D and E. A, B and D are labeled \"eyes\"; C and E are "
                    "labeled \"no eyes.\" The figure is a cladogram of five beetle species."))),
        "parts": [
            _p("A", "Describe what the point where the branches to species B and species C meet represents.",
               "Says that it stands for the most recent common ancestor of B and C (or the point at which one ancestral population "
               "split into the two lineages). Do not accept that B evolved from C, or C from B.",
               "It represents the most recent common ancestor of species B and C, the population that split into the two lineages."),
            _p("B", "Explain why the relationships in Figure 1 make it more likely that eyes were lost twice than that they were lost "
                    "once.",
               "Uses the tree: C and E are each most closely related to a species with eyes, so two separate losses explain the "
               "pattern with fewer changes than one loss in their shared ancestor, which would need eyes to come back in both B and "
               "D. Accept \"the most recent common ancestor of C and E is also the ancestor of B and D, which have eyes.\"",
               "The closest relative of species C is B, and the closest relative of E is D, and both B and D have eyes. If eyes had "
               "been lost once, it would have been in the common ancestor of all four, and eyes would then have had to evolve again in "
               "B and in D. That is three changes. Two separate losses, one in the line to C and one in the line to E, need only two."),
            _p("C", "Draw the tree in Figure 1. Mark with the letter N the branch on which the front-leg notch most likely arose, "
                    "and mark with the letter X each branch on which eyes were most likely lost.",
               "The tree has the same branching as Figure 1, with one N on the branch that leads to the common ancestor of B, C, D and "
               "E (after A splits off), one X on the branch that leads only to C, and one X on the branch that leads only to E. All "
               "three marks must be right.",
               "The drawing shows A splitting off first, then a branch that divides into a pair B and C and a pair D and E. The N is "
               "on the branch between the point where A splits off and the point where the two pairs separate. One X is on the final "
               "branch to C and the other X is on the final branch to E."),
            _p("D", "Explain how the loss of eyes in species C and species E is related to natural selection.",
               "Explains that in the dark, eyes give no advantage (or cost energy that could go elsewhere), so individuals with "
               "reduced eyes survived and reproduced as well as others or better, and that the same conditions in two places led to "
               "the same trait. Do not accept that eyes disappeared because they were not used.",
               "In the light of a stream, a beetle that sees poorly is less likely to find food and escape predators, so mutations "
               "that damage the eyes are selected against. Underground there is no light. There such mutations do no harm, and a "
               "beetle that spends less energy on building eyes may leave more offspring, so alleles for reduced eyes can spread. The "
               "two species entered different caves but met the same conditions, and the result was the same in each. This is "
               "convergent evolution."),
        ],
        "tips": ["On a tree, closeness is judged by how recently two species share an ancestor, not by how near their names are."],
    },
    {
        "id": "tryptophan-genes", "kind": "Analyze Data", "title": "Switching Off the Tryptophan Genes", "minutes": 10,
        "skill": "bio_regulation", "calculator": True, "directions": _BIO_DIR,
        "stimulus": _set(
            "Bacteria and Tryptophan",
            _text("Background",
                  "The bacterium E. coli can make the amino acid tryptophan with enzymes coded by a group of genes called the trp "
                  "operon. When tryptophan binds to a protein called the trp repressor, the repressor attaches to the operon's "
                  "operator. Researchers grew a normal strain and a mutant strain, which makes no trp repressor, without "
                  "tryptophan. At 10 minutes they added tryptophan to both. Figure 1 shows the amount of trp operon mRNA in the "
                  "cells, where 100 is the amount in the normal strain at the start."),
            F.stimulus(F.line_graph("Figure 1. Amount of trp mRNA. Tryptophan was added at 10 minutes.", "Time (min)", "mRNA",
                                    (0, 30, 5), (0, 120, 20), [(k, list(zip(TRP_MIN, v))) for k, v in TRP.items()]))),
        "parts": [
            _p("A", "Describe the change in the amount of trp mRNA in the normal strain between 10 minutes and 15 minutes.",
               "Says that it fell from 100 to about 40 (or by about 60%).",
               "In those five minutes the amount of trp mRNA in the normal strain fell from 100 to about 40."),
            _p("B", "Describe how the two strains differ in their response to the added tryptophan.",
               "Says that the mRNA falls to a very low level in the normal strain but stays the same in the mutant.",
               "After tryptophan is added, trp mRNA in the normal strain drops to about 5 by minute 25. In the mutant strain it stays "
               "at about 110 for the whole experiment."),
            _p("C", "A student hypothesizes that tryptophan lowers the amount of trp mRNA by breaking the mRNA down directly. Use the "
                    "data to evaluate this hypothesis.",
               "Says that the data do not support the hypothesis, because the same tryptophan did not lower the mRNA in the mutant, "
               "which differs only in having no repressor.",
               "The data do not support the hypothesis. If tryptophan destroyed the mRNA directly, the amount would fall in both "
               "strains, but it did not change in the mutant. The fall depends on the repressor, which the mutant does not make."),
            _p("D", "Explain how the response of the normal strain benefits the bacterium.",
               "Explains that when tryptophan is already available, the cell stops transcribing the genes and so does not spend energy "
               "or materials on enzymes it does not need.",
               "When tryptophan is in the surroundings the cell can take it in and has no need to make its own. With the repressor on "
               "the operator, RNA polymerase does not transcribe the operon, and the cell saves the ATP, nucleotides and amino acids "
               "that the mRNA and the enzymes would have cost. It can use them to grow."),
        ],
        "tips": ["To evaluate a hypothesis, say what it predicts, then say whether the data show it."],
    },
    {
        "id": "beetle-resistance", "kind": _GRAPH, "title": "Eight Generations of Flour Beetles", "minutes": 25,
        "skill": "bio_evolution", "calculator": True, "directions": _BIO_GRAPH,
        "stimulus": _set(
            "Selection in a Jar",
            _text("Background",
                  "Flour beetles live in stored grain. Researchers divided one large laboratory population into two lines. In the "
                  "treated line, each generation was exposed to an insecticide and only the survivors were allowed to breed. The "
                  "untreated line was kept in the same conditions with no insecticide, and all of its beetles were allowed to breed."),
            _text("The measurements",
                  "Every second generation, the researchers took beetles from both lines that had never met the insecticide, gave them "
                  "a standard dose, and recorded the percent that survived. Table 1 shows the results. The researchers also noticed "
                  "that when no insecticide is present, resistant beetles lay fewer eggs than other beetles."),
            _table("Table 1. Mean percent of beetles that survived a standard dose ± 2 standard errors",
                   ["Generation", "Treated", "Untreated"], [(g, _pm(a), _pm(b)) for g, a, b in BEETLE])),
        "parts": [
            _p("A", "Describe one source of the genetic variation on which natural selection acts.",
               "Describes mutation (a random change in DNA that makes a new allele) or a source of new combinations of alleles: "
               "crossing over, independent assortment or random fertilization. Do not accept that the insecticide caused the "
               "beetles to become resistant.",
               "New alleles come from mutations, which are random changes in the DNA. A mutation that happened before the experiment "
               "could have changed a protein so that the insecticide harms the beetle less."),
            _p("B(i)", "Using the data in Table 1, construct a graph that shows how survival changed over the generations in both "
                       "lines.",
               ["Graph type: a line graph with two lines, one for the treated line and one for the untreated line. Do not accept bars: "
                "generation is a number that increases in even steps.",
                "Plotting: all ten points are in the right places against an even scale (treated 12, 21, 38, 57, 71; untreated 12, 13, "
                "11, 14, 12), and each has an error bar of the right size.",
                "Labels: the horizontal axis is labeled as generation, the vertical axis as percent surviving, and a key or labels name "
                "the two lines."],
               "\"Generation\" is on the horizontal axis, marked 0, 2, 4, 6 and 8, and \"Mean survival of a standard dose (%)\" is on "
               "the vertical axis, marked from 0 to 80 in steps of 10. The points for the treated line are at 12, 21, 38, 57 and 71 and "
               "are joined by a solid line that climbs. The points for the untreated line are at 12, 13, 11, 14 and 12 and are joined by "
               "a dashed line that stays nearly level. Every point has a vertical error bar, for example from 32 to 44 for the treated "
               "line at generation 4. A key names the two lines."),
            _p("B(ii)", "Based on the data, determine the earliest generation tested in which the two lines differed significantly.",
               "Generation 4. A reason is not required. Do not accept generation 2, where the intervals 16 to 26 and 9 to 17 overlap.",
               "Generation 4 is the first. At generation 2 the error bars still overlap (16 to 26 and 9 to 17), and at generation 4 they "
               "do not (32 to 44 and 7 to 15)."),
            _p("C(i)", "State the null hypothesis for this experiment.",
               "Says that exposure to the insecticide over the generations has no effect on the percent that survive a standard dose, or "
               "that the two lines do not differ in survival.",
               "Breeding only from the survivors of the insecticide has no effect on survival: the mean percent of beetles that survive "
               "a standard dose is the same in the treated and the untreated line."),
            _p("C(ii)", "Resistance to this insecticide is due to a recessive allele. DNA tests show that 9% of the beetles in the "
                        "untreated line are homozygous for it. Assume that the line is in Hardy-Weinberg equilibrium, and calculate the "
                        "percent of its beetles that are heterozygous.",
               "Gets 42% (or 0.42) from q = √0.09 = 0.3, p = 0.7 and 2pq = 2(0.7)(0.3).",
               "q² = 0.09, so q = 0.3 and p = 1 − 0.3 = 0.7. The frequency of heterozygotes is 2pq = 2(0.7)(0.3) = 0.42, or 42%."),
            _p("D(i)", "After generation 8 the researchers stop using the insecticide on the treated line and let all of its beetles "
                       "breed. Predict how the percent that survive a standard dose will change in this line over the next ten "
                       "generations.",
               "Predicts that the percent will fall.",
               "The percent that survive a standard dose will go down from 71%."),
            _p("D(ii)", "Justify your prediction.",
               "Uses the cost of resistance: without the insecticide, resistant beetles lay fewer eggs than the others, so the allele "
               "for resistance is passed on less often and becomes less common.",
               "With no insecticide, resistance no longer helps a beetle to survive, but resistant beetles still lay fewer eggs. "
               "Beetles without resistance now have the higher fitness and leave more offspring, so the resistance allele becomes less "
               "common with each generation and fewer beetles can survive the dose."),
        ],
        "tips": ["In a Hardy-Weinberg problem, find out first whether you were given q² (a share of individuals) or q (a share of "
                 "alleles).",
                 "Selection changes how common an allele is. It does not cause the mutation that a population needs."],
    },
]


# --------------------------------------------------------------------------- AP Chemistry

_CHEM_DIR = ("Show your work for calculations and give answers to a sensible number of significant figures. You may use a periodic "
             "table, the equation sheet and a calculator.")

CHEM = [
    {
        "id": "formic-descaler", "kind": "Long Question", "title": "The Acid in a Kettle Descaler", "minutes": 23,
        "skill": "buffers_titrations", "calculator": True, "directions": _CHEM_DIR,
        "stimulus": _set(
            "Formic Acid",
            _text("The scenario",
                  "Some products that remove limescale from kettles contain formic acid, HCOOH, a weak monoprotic acid with "
                  "Ka = 1.8 × 10⁻⁴ at 25°C. In the molecule, the carbon atom is bonded to one hydrogen atom and to both oxygen atoms, "
                  "and the second hydrogen atom is bonded to one of the oxygen atoms.\n\n"
                  "A student dilutes a sample of a descaler, then titrates 25.00 mL of the diluted solution with 0.150 M NaOH(aq) at "
                  "25°C. The equivalence point is reached when 30.00 mL of the NaOH has been added. Formic acid is the only acid in "
                  "the solution."),
            _table("Table 1. Indicators available to the student", ["Indicator", "Changes at pH"],
                   [("Methyl orange", "3.1 to 4.4"), ("Methyl red", "4.4 to 6.2"), ("Phenolphthalein", "8.3 to 10.0")])),
        "parts": [
            _p("A", "Draw the complete Lewis electron-dot diagram of a formic acid molecule. Show all bonding and nonbonding "
                    "electrons.",
               "The drawing shows carbon with a single bond to H, a double bond to one O and a single bond to the other O, which has a "
               "single bond to the second H. Each O has two lone pairs, and there are no other electrons (18 valence electrons in "
               "all).",
               "Carbon is in the center. It has a single bond to a hydrogen atom, a double bond to one oxygen atom and a single bond to "
               "the other oxygen atom. That second oxygen atom has a single bond to the other hydrogen atom. Each oxygen atom has two "
               "lone pairs. Five bonding pairs and four lone pairs make 18 electrons."),
            _p("B", "Write the balanced net ionic equation for the reaction that takes place during the titration.",
               "HCOOH + OH⁻ → HCOO⁻ + H₂O. Do not accept H⁺ + OH⁻ → H₂O, since a weak acid is written as a molecule, or an equation "
               "that includes Na⁺.",
               "HCOOH(aq) + OH⁻(aq) → HCOO⁻(aq) + H₂O(l)"),
            _p("C", "Calculate the molar concentration of HCOOH in the diluted solution.",
               "0.180 M, from (0.150)(30.00) ÷ 25.00.",
               "Moles of OH⁻ added = (0.150 mol/L)(0.03000 L) = 0.00450 mol, which equals the moles of HCOOH. The concentration is "
               "0.00450 mol ÷ 0.02500 L = 0.180 M."),
            _p("D", "Calculate the pH of the diluted solution before any NaOH is added.",
               ["Sets up the equilibrium correctly: 1.8 × 10⁻⁴ = x² ÷ 0.180 (or with 0.180 − x), using the concentration from part C.",
                "Gets a pH of 2.24 from [H₃O⁺] = 5.7 × 10⁻³ M. Accept 2.24 to 2.26 (the quadratic formula gives 2.25), "
                "and an answer that follows correctly from a wrong "
                "concentration in part C."],
               "Let x = [H₃O⁺] = [HCOO⁻]. Then Ka = x² ÷ (0.180 − x) ≈ x² ÷ 0.180 = 1.8 × 10⁻⁴, so x = 5.7 × 10⁻³ M. This is about 3% "
               "of 0.180, so the approximation is reasonable. pH = −log(5.7 × 10⁻³) = 2.24."),
            _p("E", "Determine the pH of the solution when 15.00 mL of the NaOH has been added. Justify your answer.",
               "pH = 3.74, with the reason that 15.00 mL is half of the equivalence volume, where [HCOOH] = [HCOO⁻] and so pH = pKa. A "
               "correct Henderson-Hasselbalch calculation also earns the point.",
               "At 15.00 mL, half of the volume needed for equivalence, half of the acid has been turned into HCOO⁻. Then "
               "[HCOOH] = [HCOO⁻], and pH = pKa = −log(1.8 × 10⁻⁴) = 3.74."),
            _p("F(i)", "At the equivalence point, is the pH of the solution less than, equal to, or greater than 7? Justify your answer "
                       "with a chemical equation.",
               "Greater than 7, with the equation HCOO⁻ + H₂O ⇌ HCOOH + OH⁻. \"It is a weak acid with a strong base\" without the "
               "reaction does not earn the point.",
               "The pH is greater than 7. All of the acid has become formate ion, which is a weak base and reacts with water: "
               "HCOO⁻(aq) + H₂O(l) ⇌ HCOOH(aq) + OH⁻(aq). The OH⁻ formed makes the solution basic."),
            _p("F(ii)", "Identify the indicator in Table 1 that is the best choice for this titration, and explain why.",
               "Phenolphthalein, because it changes color in the range that lies near (or on the steep part of the curve around) the pH "
               "at the equivalence point, which is above 7.",
               "Phenolphthalein is the best choice. The pH at the equivalence point is a little above 8, and the pH rises steeply there, "
               "so an indicator that starts to change at pH 8.3 changes color within a drop or so of the equivalence point. The other two "
               "would change color too early, before all of the acid had reacted."),
            _p("G", "The student wants to use formic acid and sodium formate, HCOONa, to make a buffer with a pH of 4.00. Calculate the "
                    "ratio [HCOO⁻]/[HCOOH] that is needed.",
               "1.8, from 4.00 = 3.74 + log([HCOO⁻]/[HCOOH]), or from Ka ÷ [H₃O⁺] = (1.8 × 10⁻⁴) ÷ (1.0 × 10⁻⁴).",
               "[HCOO⁻]/[HCOOH] = Ka ÷ [H₃O⁺] = (1.8 × 10⁻⁴) ÷ (1.0 × 10⁻⁴) = 1.8."),
            _p("H", "In another trial, the student rinses the buret with distilled water and fills it with NaOH solution while some of the "
                    "water is still inside. Will the calculated concentration of HCOOH be too high, too low, or unaffected? Justify your "
                    "answer.",
               "Too high, because the water dilutes the NaOH, so a larger volume is needed to reach the equivalence point, while the "
               "calculation still uses 0.150 M.",
               "It will be too high. The leftover water makes the NaOH in the buret less concentrated than 0.150 M, so more than 30.00 mL is "
               "needed to neutralize the acid. The student multiplies this larger volume by 0.150 M and gets too many moles of HCOOH."),
        ],
        "tips": ["A weak acid is written as a whole molecule in a net ionic equation.",
                 "For an error question, follow the error through each step of the calculation to its end."],
    },
    {
        "id": "sulfuryl-chloride", "kind": "Long Question", "title": "Sulfuryl Chloride Comes Apart", "minutes": 23,
        "skill": "rate_laws", "calculator": True, "directions": _CHEM_DIR,
        "stimulus": _set(
            "Sulfuryl Chloride",
            _text("The scenario",
                  "Sulfuryl chloride breaks down when it is heated: SO₂Cl₂(g) → SO₂(g) + Cl₂(g). A chemist puts a sample of SO₂Cl₂(g) into an evacuated rigid "
                  "container kept at 593 K and follows the partial pressure of SO₂Cl₂ as it decomposes. At this temperature the reaction "
                  "goes essentially to completion. For the reaction, ΔH° = +58.0 kJ/mol and ΔS° = +160. J/(mol·K). Assume that these "
                  "values do not change with temperature."),
            _table("Table 1. Partial pressure of SO₂Cl₂ at 593 K", ["Time (s)", "P (atm)", "ln P"],
                   [(f"{t:,}", f"{p:.3f}", f"{v:.3f}".replace("-", "−")) for t, p, v in zip(SULF["times"], SULF["P"], SULF["ln"])]),
            F.stimulus(F.particles([("Time 0", {"SO2Cl2": 8})], seed=3,
                                   caption="Figure 1. A small part of the container at time 0"))),
        "parts": [
            _p("A(i)", "Explain how the data in Table 1 show that the reaction is first order with respect to SO₂Cl₂.",
               "Says that ln P falls by the same amount (about 0.22) in each equal interval of time, so that a graph of ln P against time "
               "is a straight line. Accept a constant half-life, or that P falls by the same fraction in each interval, with numbers.",
               "In every 10,000 s, ln P falls by about 0.22 (from −0.223 to −0.443 to −0.664 and so on). A graph of ln P against time is "
               "therefore a straight line, as it is for a first-order reaction."),
            _p("A(ii)", "Determine the value of the rate constant, k, at 593 K. Include units.",
               ["Gets k = 2.2 × 10⁻⁵ from the slope of ln P against time, or from the integrated rate law with any two rows.",
                "Gives the unit s⁻¹ (or 1/s)."],
               "The slope of ln P against time is −k. Using the first and last rows, "
               "k = −[−1.103 − (−0.223)] ÷ (40,000 s − 0 s) = 0.880 ÷ 40,000 s = 2.20 × 10⁻⁵ s⁻¹."),
            _p("A(iii)", "Calculate the total pressure in the container at 40,000 s.",
               "1.268 atm (accept 1.27), from the 0.332 atm of SO₂Cl₂ left plus 0.468 atm each of SO₂ and Cl₂.",
               "The partial pressure of SO₂Cl₂ has fallen by 0.800 − 0.332 = 0.468 atm, so 0.468 atm of SO₂ and 0.468 atm of Cl₂ have "
               "formed. The total is 0.332 + 0.468 + 0.468 = 1.268 atm."),
            _p("B", "Figure 1 represents a small part of the container at time 0. Draw a diagram of the same part after exactly one "
                    "half-life. Use a different symbol for each substance and include a key.",
               "The diagram shows 4 SO₂Cl₂, 4 SO₂ and 4 Cl₂ (12 molecules), spread through the whole box, with a key.",
               "The box holds 12 molecules scattered through all of it: 4 circles for SO₂Cl₂, 4 squares for SO₂ and 4 triangles "
               "for Cl₂. Half of the 8 starting molecules are left, and each one that broke down gave one molecule of SO₂ and one of "
               "Cl₂. A key names the three symbols."),
            _p("C(i)", "Explain, in terms of the particles, why ΔS° for the reaction is positive.",
               "Says that one mole of gas molecules becomes two moles of gas molecules, so there are more ways to arrange the particles or "
               "to spread their energy. \"Disorder increases\" with no mention of the number of gas particles does not earn the point.",
               "Each molecule of gas becomes two molecules of gas. More gas particles can be arranged in the container, and can share the "
               "energy, in many more ways, so the entropy increases."),
            _p("C(ii)", "Calculate ΔG° for the reaction at 298 K, in kJ/mol.",
               "+10.3 kJ/mol, from 58.0 − (298)(0.160). The units of ΔH° and ΔS° must have been matched.",
               "ΔG° = ΔH° − TΔS° = 58.0 kJ/mol − (298 K)(0.160 kJ/(mol·K)) = 58.0 − 47.7 = +10.3 kJ/mol."),
            _p("C(iii)", "Calculate the temperature above which the reaction is thermodynamically favored under standard conditions.",
               "363 K (accept 362 to 363 K), from ΔH° ÷ ΔS°.",
               "At the temperature where ΔG° = 0, T = ΔH° ÷ ΔS° = (58.0 kJ/mol) ÷ (0.160 kJ/(mol·K)) = 362.5 K, or 363 K. Above it TΔS° is greater than "
               "ΔH°, and ΔG° is negative."),
            _p("D", "The experiment is repeated at 620 K. In terms of molecular collisions and energy, explain why the rate constant is "
                    "greater.",
               "Says that at the higher temperature a greater fraction of the collisions (or molecules) have energy equal to or greater than "
               "the activation energy. \"The molecules move faster and collide more often\" alone does not earn the point.",
               "At 620 K the distribution of molecular energies is shifted toward higher energies, so a larger fraction of the molecules "
               "collide with at least the activation energy. More of the collisions lead to a reaction, and k is greater."),
            _p("E", "Calculate the total pressure in the container at 593 K after essentially all of the SO₂Cl₂ has decomposed.",
               "1.60 atm, twice the starting pressure, because two moles of gas form for each mole that reacts.",
               "Each mole of SO₂Cl₂ gives two moles of gas, and the volume and temperature are constant, so the final pressure is "
               "2 × 0.800 atm = 1.60 atm."),
        ],
        "tips": ["ΔS° is usually given in joules and ΔH° in kilojoules. Convert one before you combine them.",
                 "In a particle diagram, count: atoms must balance and the amounts must fit the time asked about."],
    },
    {
        "id": "zinc-air-cell", "kind": "Long Question", "title": "A Battery That Breathes", "minutes": 23,
        "skill": "electrochemistry", "calculator": True, "directions": _CHEM_DIR,
        "stimulus": _set(
            "The Zinc-Air Cell",
            _text("The scenario",
                  "Many hearing aids run on zinc-air cells. The cell holds powdered zinc and a basic solution. Oxygen from the air enters "
                  "through small holes in the case. As the cell discharges, zinc is turned into solid zinc oxide. Assume that the zinc oxide "
                  "and all of the water stay inside the case."),
            _table("Table 1. Standard reduction potentials in base", ["Half-reaction", "E° (V)"],
                   [("O₂ + 2 H₂O + 4 e⁻ → 4 OH⁻", "+0.40"), ("ZnO + H₂O + 2 e⁻ → Zn + 2 OH⁻", "−1.26")])),
        "parts": [
            _p("A", "Write the complete ground-state electron configuration of the Zn²⁺ ion.",
               "1s²2s²2p⁶3s²3p⁶3d¹⁰. Accept [Ar]3d¹⁰. Do not accept a configuration that keeps the 4s electrons.",
               "1s²2s²2p⁶3s²3p⁶3d¹⁰. A zinc atom loses its two 4s electrons when it forms the ion."),
            _p("B(i)", "Write the balanced equation for the overall reaction as the cell discharges.",
               "2 Zn + O₂ → 2 ZnO, with OH⁻, H₂O and electrons canceled. Accept Zn + ½ O₂ → ZnO.",
               "The zinc half-reaction is reversed and doubled, then added to the oxygen half-reaction. The 4 electrons, the 4 OH⁻ and the "
               "2 H₂O cancel, which leaves 2 Zn(s) + O₂(g) → 2 ZnO(s)."),
            _p("B(ii)", "Calculate the standard cell potential, E°.",
               "+1.66 V, from 0.40 − (−1.26). A potential must not be multiplied by a coefficient.",
               "E° = E°(cathode) − E°(anode) = 0.40 V − (−1.26 V) = +1.66 V."),
            _p("B(iii)", "Calculate ΔG° for the overall reaction, in kJ per mole of O₂ consumed.",
               "−641 kJ/mol (accept −640), from −nFE° with n = 4. Accept an answer that follows correctly from part B(ii). An answer of −320 "
               "with n = 2 does not earn the point, since that is per mole of Zn.",
               "One mole of O₂ takes up 4 moles of electrons. ΔG° = −nFE° = −(4)(96,485 C/mol)(1.66 J/C) ≈ −640,660 J/mol, or −641 kJ/mol."),
            _p("C(i)", "A cell delivers a constant current of 1.50 mA for 400. hours. Calculate the number of moles of electrons that pass "
                       "through the hearing aid.",
               "0.0224 mol, from (0.00150 A)(400 × 3600 s) ÷ 96,485 C/mol.",
               "q = It = (0.00150 C/s)(400. h)(3600 s/h) = 2160 C, and 2160 C ÷ 96,485 C/mol = 0.0224 mol of electrons."),
            _p("C(ii)", "Calculate the mass of zinc that is oxidized in this time.",
               "0.732 g, from half as many moles of Zn as of electrons. Accept an answer that follows correctly from part C(i).",
               "Each zinc atom gives up 2 electrons, so 0.02239 ÷ 2 = 0.01119 mol of Zn is oxidized. "
               "(0.01119 mol)(65.38 g/mol) = 0.732 g."),
            _p("C(iii)", "Calculate the volume of O₂(g), measured at 298 K and 1.00 atm, that is consumed in this time.",
               "0.137 L, from 0.00560 mol of O₂ and PV = nRT. Accept an answer that follows correctly from part C(i).",
               "Each mole of O₂ takes up 4 moles of electrons, so 0.02239 ÷ 4 = 0.00560 mol of O₂ reacts. V = nRT ÷ P = "
               "(0.00560)(0.08206)(298) ÷ 1.00 = 0.137 L."),
            _p("D", "A user carries the hearing aid to a mountain town, where the partial pressure of O₂ is lower. At the same temperature, will "
                    "the cell potential be greater than, less than, or equal to its value at sea level? Justify your answer using the reaction "
                    "quotient, Q.",
               "Less than, because Q = 1 ÷ P(O₂) becomes larger, which moves the cell closer to equilibrium (or makes the potential smaller "
               "by the Nernst equation).",
               "The potential will be less. For 2 Zn(s) + O₂(g) → 2 ZnO(s), Q = 1/P(O₂), since the solids are left out. A lower pressure of "
               "O₂ makes Q larger. The reaction is then closer to equilibrium, where the potential is zero, so the potential falls."),
            _p("E", "A student says that the mass of the cell must stay the same as it discharges, because mass is conserved. Do you agree "
                    "or disagree? Justify your answer.",
               "Disagrees, because oxygen from outside enters the cell and becomes part of the solid ZnO, so the mass of the cell increases.",
               "I disagree. Mass is conserved for the cell and the air taken together, but the cell is open to the air. The O₂ that enters "
               "combines with zinc and stays inside as solid ZnO, so the cell gets heavier by the mass of the O₂ it takes in."),
            _p("F", "Explain why the cell is made with powdered zinc and not with one solid piece of zinc of the same mass.",
               "Says that powder has a greater surface area, so more zinc atoms are in contact with the solution and the reaction is faster "
               "(or can supply a greater current). Do not accept that powder gives a higher voltage.",
               "Only zinc atoms at a surface in contact with the solution can react. A powder has far more surface than one piece of the same "
               "mass, so zinc can be oxidized faster and the cell can deliver the current that the hearing aid needs."),
        ],
        "tips": ["Write how many electrons go with one mole of each substance before you start a charge calculation.",
                 "Do not multiply E° when you double a half-reaction."],
    },
    {
        "id": "acetone-forces", "kind": "Short Question", "title": "Acetone and a Gas of the Same Mass", "minutes": 9,
        "skill": "intermolecular_forces", "calculator": True, "directions": _CHEM_DIR,
        "stimulus": _set(
            "Two Substances",
            _text("The scenario",
                  "Acetone, CH₃COCH₃, is used in nail polish remover, and 2-methylpropane, (CH₃)₃CH, is used to push the contents out of "
                  "spray cans. In acetone, the middle carbon atom has a double bond to an oxygen atom and single bonds to two CH₃ groups. In "
                  "2-methylpropane, the middle carbon atom has single bonds to a hydrogen atom and three CH₃ groups."),
            _table("Table 1. Molar mass and boiling point", ["Substance", "g/mol", "Boils at"],
                   [("Acetone", "58.08", "56°C"), ("2-methylpropane", "58.12", "−12°C")])),
        "parts": [
            _p("A", "Identify the hybridization of the middle carbon atom in acetone.",
               "sp².",
               "The middle carbon atom has three regions of electron density around it, so it is sp² hybridized."),
            _p("B", "Explain, in terms of intermolecular forces, why acetone has a higher boiling point than 2-methylpropane.",
               "Says that acetone is polar and has dipole-dipole attractions between its molecules, while 2-methylpropane has only (or "
               "almost only) London dispersion forces, so more energy is needed to separate acetone molecules. Do not accept hydrogen "
               "bonding between acetone molecules, or the breaking of covalent bonds.",
               "The molecules have about the same mass and number of electrons, so their London dispersion forces are similar. Acetone has a "
               "polar C=O bond, and its molecules also attract each other by dipole-dipole forces. 2-methylpropane is essentially nonpolar "
               "and has only dispersion forces. The total attraction between acetone molecules is stronger, so it takes more energy, and a "
               "higher temperature, to separate them."),
            _p("C", "Acetone and water mix in all proportions. Draw one acetone molecule and one water molecule, and use a dashed line to show "
                    "a hydrogen bond between them.",
               "The dashed line runs from a hydrogen atom of the water molecule to the oxygen atom of the acetone molecule. Do not accept a "
               "line that starts at a hydrogen atom of acetone or that joins the two oxygen atoms.",
               "The acetone molecule is drawn with its middle carbon atom joined by a double bond to an oxygen atom that has two lone pairs. "
               "The water molecule is drawn next to that oxygen atom with one of its hydrogen atoms pointing at it. A dashed line joins that "
               "hydrogen atom to a lone pair on the oxygen atom of acetone."),
            _p("D", "Liquid acetone in a closed flask is in equilibrium with its vapor at 25°C, where the vapor pressure is 0.30 atm. The flask "
                    "is warmed to 40°C, and some liquid is still present. Explain, in terms of the molecules, why the vapor pressure at 40°C is "
                    "greater than 0.30 atm.",
               "Says that at the higher temperature a greater fraction of the molecules in the liquid have enough kinetic energy to overcome the "
               "attractions and escape, so there are more molecules in the vapor at equilibrium. \"The gas expands\" does not earn the point.",
               "At 40°C the molecules have a higher average kinetic energy, and a larger fraction of those at the surface can overcome the "
               "attractions that hold them in the liquid. Molecules evaporate faster until there are enough of them in the vapor for "
               "condensation to keep pace. With more molecules in the vapor, the pressure is greater."),
        ],
        "tips": ["When you compare boiling points, say which forces both substances have and which one of them has in addition."],
    },
    {
        "id": "cobalt-hydrate", "kind": "Short Question", "title": "How Much Water Is in the Crystals?", "minutes": 9,
        "skill": "solutions_spectroscopy", "calculator": True, "directions": _CHEM_DIR,
        "stimulus": _set(
            "Pink Crystals",
            _text("The scenario",
                  "A bottle in a school storeroom is labeled only \"cobalt(II) chloride hydrate,\" CoCl₂·xH₂O. To find x, a student dissolves "
                  "0.595 g of the pink crystals in water to make exactly 50.00 mL of solution and measures an absorbance of 0.24 at 510 nm. "
                  "Figure 1 is the calibration graph that the student made with solutions of known Co²⁺ concentration in the same kind of "
                  "cuvette. The molar mass of CoCl₂ is 129.8 g/mol."),
            F.stimulus(F.scatter_plot("Figure 1. Absorbance at 510 nm against the molar concentration of cobalt(II) ion", "Molarity (M)",
                                      "Absorbance", (0, 0.1, 0.025), (0, 0.6, 0.12), list(zip(COBALT["conc"], COBALT["A"])),
                                      fit=("best fit", [(0, 0), (0.1, 0.48)])))),
        "parts": [
            _p("A", "Determine the molar concentration of Co²⁺ in the student's solution.",
               "0.050 M, read from the graph at an absorbance of 0.24 or found from its slope (4.8 per M).",
               "On the calibration line, an absorbance of 0.24 matches a concentration of 0.050 M."),
            _p("B", "Calculate the molar mass of the hydrate.",
               "238 g/mol (accept 240), from 0.595 g ÷ 0.0025 mol. Accept an answer that follows correctly from part A.",
               "The solution holds (0.050 mol/L)(0.05000 L) = 0.0025 mol of Co²⁺, and so 0.0025 mol of the hydrate. "
               "0.595 g ÷ 0.0025 mol = 238 g/mol."),
            _p("C", "Determine the value of x in the formula CoCl₂·xH₂O.",
               "x = 6, from (238 − 129.8) ÷ 18.02 = 6.0. Accept an answer that follows correctly from part B, rounded to a whole number.",
               "The water in one mole of the hydrate has a mass of 238 − 129.8 = 108 g, and 108 g ÷ 18.02 g/mol = 6.0. The formula is "
               "CoCl₂·6H₂O."),
            _p("D", "Suppose the student had added water past the 50.00 mL mark but still used 50.00 mL in the calculation. Would the calculated "
                    "value of x be too large, too small, or unaffected? Justify your answer.",
               "Too large, with the chain: the solution is more dilute and absorbs less, so the calculated moles are too few and the calculated "
               "molar mass is too great.",
               "It would be too large. The extra water lowers the concentration and the absorbance. Multiplying that lower concentration by "
               "50.00 mL gives too few moles of the hydrate. Dividing 0.595 g by too few moles gives a molar mass that is too great, and the "
               "extra mass would be counted as water."),
        ],
        "tips": ["One mole of the hydrate gives one mole of Co²⁺. Say so, since the whole calculation rests on it."],
    },
    {
        "id": "potassium-chloride-cools", "kind": "Short Question", "title": "Salt That Cools Water", "minutes": 9,
        "skill": "calorimetry", "calculator": True, "directions": _CHEM_DIR,
        "stimulus": _text(
            "Dissolving Potassium Chloride",
            "A student puts 100.0 g of water at 22.0°C into an insulated cup, adds 8.00 g of KCl(s) (molar mass 74.55 g/mol) at the same "
            "temperature, and stirs until all of the salt has dissolved. The lowest temperature reached is 17.9°C. Assume that no heat passes "
            "through the cup and that the specific heat of the solution is 4.18 J/(g·°C)."),
        "parts": [
            _p("A", "Calculate the quantity of heat, in kJ, that is transferred from the solution as the salt dissolves.",
               "1.9 kJ (accept 1.85), from q = mcΔT with a mass of 108.0 g and a temperature change of 4.1°C. A mass of 100.0 g does not earn "
               "the point.",
               "q = mcΔT = (108.0 g)(4.18 J/(g·°C))(4.1°C) = 1851 J, or 1.9 kJ to two significant figures."),
            _p("B", "Calculate the enthalpy of solution of KCl, in kJ/mol. Include the sign.",
               "+17 kJ/mol, from 1.85 kJ ÷ 0.107 mol (accept +18 from a rounded 1.9 kJ). The sign must be positive, or the answer must say "
               "that the process is endothermic. Accept an answer that follows correctly from part A.",
               "Moles of KCl = 8.00 g ÷ 74.55 g/mol = 0.107 mol. ΔH = 1.85 kJ ÷ 0.107 mol = +17 kJ/mol. It is positive because the salt took "
               "in heat from the water."),
            _p("C", "The process is endothermic, yet KCl dissolves readily at 22°C. Explain why, in terms of ΔH, ΔS and ΔG.",
               "Says that the entropy increases when the solid dissolves (ΔS is positive) and that TΔS is greater than ΔH, so ΔG is negative.",
               "Ions held in a regular crystal become free to move through the solution, so ΔS is positive. At 22°C the term TΔS is larger than "
               "the positive ΔH, which makes ΔG = ΔH − TΔS negative, and the process is thermodynamically favored."),
            _p("D", "Draw a K⁺ ion and a Cl⁻ ion in the solution, each surrounded by at least three water molecules. Show clearly how the water "
                    "molecules are turned.",
               "Around K⁺ the oxygen atoms of the water molecules point toward the ion, and around Cl⁻ the hydrogen atoms point toward the ion. "
               "The two ions are apart. Both must be right.",
               "The ions are drawn separately. K⁺ has water molecules on all sides, each with its oxygen atom next to the ion and its hydrogen "
               "atoms pointing away. Cl⁻ also has water molecules on all sides, each with a hydrogen atom next to the ion and its oxygen atom "
               "farther away."),
        ],
        "tips": ["In a cup calorimeter the mass is that of the whole solution, salt and water together."],
    },
    {
        "id": "baking-soda-equilibrium", "kind": "Short Question", "title": "Baking Soda in a Sealed Flask", "minutes": 9,
        "skill": "equilibrium_constants", "calculator": True, "directions": _CHEM_DIR,
        "stimulus": _text(
            "2 NaHCO₃(s) ⇌ Na₂CO₃(s) + H₂O(g) + CO₂(g)",
            "Baking soda, NaHCO₃, breaks down when it is heated. Students put some NaHCO₃(s) into a rigid flask, pump out the air, seal the flask "
            "and keep it at a constant high temperature. After several hours the pressure stops changing at 0.96 atm. Both solids are present in "
            "the flask, and all of the water is in the gas phase."),
        "parts": [
            _p("A", "Write the expression for the equilibrium constant, Kp, for the reaction.",
               "Kp = (P of H₂O)(P of CO₂), with no solids in it.",
               "Kp = (P of H₂O)(P of CO₂). The two solids do not appear."),
            _p("B", "Calculate the value of Kp at the temperature of the flask.",
               "0.23, from two partial pressures of 0.48 atm each. Do not accept 0.92, which comes from squaring 0.96.",
               "The reaction makes equal amounts of the two gases, so each has a partial pressure of 0.96 ÷ 2 = 0.48 atm. "
               "Kp = (0.48)(0.48) = 0.23."),
            _p("C", "More NaHCO₃(s), already at the same temperature, is added to the flask at equilibrium. The volume that the solids take up can "
                    "be ignored. Does the pressure increase, decrease, or stay the same? Justify your answer.",
               "Stays the same, because the amount of a solid does not appear in Kp (or does not change Q), so the system is still at "
               "equilibrium.",
               "The pressure stays the same. A solid does not appear in the equilibrium expression, so adding more of it does not change Q. Q "
               "still equals Kp, and no net reaction takes place."),
            _p("D", "Instead, CO₂(g) is added to the flask at equilibrium until its partial pressure is 0.80 atm. The partial pressure of H₂O is "
                    "still 0.48 atm at that moment. Will the mass of NaHCO₃(s) then increase, decrease, or stay the same? Justify your answer by "
                    "comparing Q with Kp.",
               "Increases, with Q = (0.48)(0.80) = 0.38, which is greater than Kp, so the reaction goes toward the reactant.",
               "Q = (0.48)(0.80) = 0.38, which is greater than Kp = 0.23. The net reaction runs in reverse until Q equals Kp again, which "
               "makes NaHCO₃(s). Its mass increases."),
        ],
        "tips": ["When a solid breaks down into two gases in an empty flask, the measured pressure is the sum of both."],
    },
    {
        "id": "eggshell-carbonate", "kind": "Long Question", "title": "Calcium Carbonate in an Eggshell", "minutes": 23,
        "skill": "stoichiometry", "calculator": True, "directions": _CHEM_DIR,
        "stimulus": _text(
            "Weighing Up an Eggshell",
            "A hen's eggshell is mostly calcium carbonate, CaCO₃ (molar mass 100.09 g/mol). To find the percent of CaCO₃ by mass, a student peels "
            "away the inner membrane, dries and grinds the shell, and adds 0.500 g of the powder to 50.0 mL of 0.250 M HCl(aq), which is more acid "
            "than is needed. When the fizzing has stopped, the student warms the mixture to drive off dissolved CO₂, lets it cool, and "
            "titrates the HCl that is left with 0.100 M NaOH(aq). The titration takes 30.5 mL. Assume that nothing else in the shell reacts with "
            "the acid. For CaCO₃ at 25°C, Ksp = 3.4 × 10⁻⁹."),
        "parts": [
            _p("A", "Write the balanced net ionic equation for the reaction between calcium carbonate and hydrochloric acid.",
               "CaCO₃(s) + 2 H⁺(aq) → Ca²⁺(aq) + H₂O(l) + CO₂(g). Accept H₃O⁺ if the water balances. Do not accept Cl⁻ in the equation or "
               "CaCO₃ written as ions.",
               "CaCO₃(s) + 2 H⁺(aq) → Ca²⁺(aq) + H₂O(l) + CO₂(g)"),
            _p("B(i)", "Calculate the number of moles of HCl that reacted with the eggshell.",
               "0.00945 mol (accept 0.0095), from 0.0125 mol added minus 0.00305 mol left over.",
               "HCl added: (0.250 mol/L)(0.0500 L) = 0.0125 mol. HCl left over: (0.100 mol/L)(0.0305 L) = 0.00305 mol. The amount that reacted "
               "is 0.0125 − 0.00305 = 0.00945 mol."),
            _p("B(ii)", "Calculate the percent by mass of CaCO₃ in the eggshell.",
               "94.6% (accept 94% to 95.1%, which allows for rounding), using half as many moles of CaCO₃ as of HCl. Accept an answer that "
               "follows correctly from part B(i). An answer near 189% shows that the 2-to-1 ratio was missed.",
               "Moles of CaCO₃ = 0.00945 ÷ 2 = 0.004725 mol. Mass = (0.004725 mol)(100.09 g/mol) = 0.473 g. Percent = 0.473 g ÷ 0.500 g × 100 = "
               "94.6%."),
            _p("C", "Calculate the volume of dry CO₂(g) produced, measured at 296 K and 0.980 atm.",
               "0.117 L, from V = nRT ÷ P with n equal to the moles of CaCO₃. Accept an answer that follows correctly from part B.",
               "One mole of CO₂ forms for each mole of CaCO₃. V = nRT ÷ P = (0.004725)(0.08206)(296) ÷ 0.980 = 0.117 L."),
            _p("D(i)", "Draw one complete Lewis electron-dot diagram of the carbonate ion, CO₃²⁻.",
               "The drawing shows carbon with a double bond to one O and single bonds to the other two, two lone pairs on the O with the double "
               "bond and three on each of the others (24 electrons in all), and the 2− charge.",
               "Carbon is in the center with a double bond to one oxygen atom and a single bond to each of the other two. The oxygen atom with the "
               "double bond has two lone pairs, and each of the other two has three. Brackets around the diagram carry the charge 2−. There are "
               "24 valence electrons."),
            _p("D(ii)", "Experiments show that the three carbon-oxygen bonds in the ion have the same length. Explain why.",
               "Refers to resonance: the ion has three equivalent structures, and the real bonding is an average of them (or the double-bond "
               "electrons are spread over all three bonds). Do not accept that the double bond moves back and forth.",
               "The double bond can be drawn to any one of the three oxygen atoms, which gives three equivalent resonance structures. The real ion "
               "is an average of the three. The extra bonding electrons are spread over all three bonds, so each has the same length, between "
               "that of a single and that of a double bond."),
            _p("E(i)", "Calculate the molar solubility of CaCO₃ in pure water at 25°C. Assume that the carbonate ion does not react with water.",
               "5.8 × 10⁻⁵ M, the square root of Ksp.",
               "Ksp = [Ca²⁺][CO₃²⁻] = s² = 3.4 × 10⁻⁹, so s = 5.8 × 10⁻⁵ M."),
            _p("E(ii)", "100.0 mL of 2.0 × 10⁻⁴ M Ca(NO₃)₂(aq) is mixed with 100.0 mL of 2.0 × 10⁻⁴ M Na₂CO₃(aq) at 25°C. Will a precipitate "
                        "form? Justify your answer with a calculation. Assume again that the carbonate ion does not react with water.",
               "Yes, because Q = (1.0 × 10⁻⁴)² = 1.0 × 10⁻⁸ is greater than Ksp. The concentrations must have been halved for the mixing.",
               "Mixing doubles the volume, so each concentration is halved to 1.0 × 10⁻⁴ M. Q = (1.0 × 10⁻⁴)(1.0 × 10⁻⁴) = 1.0 × 10⁻⁸. This is "
               "greater than Ksp = 3.4 × 10⁻⁹, so CaCO₃ will precipitate."),
            _p("E(iii)", "Explain why CaCO₃ is more soluble in an acidic solution than in pure water.",
               "Says that H⁺ reacts with CO₃²⁻ and lowers its concentration, so more CaCO₃ dissolves (Q falls below Ksp, or the equilibrium "
               "shifts toward the ions).",
               "In acid, H⁺ reacts with CO₃²⁻ to form HCO₃⁻ and then CO₂ and water. This lowers [CO₃²⁻] and makes Q less than Ksp, so the "
               "equilibrium CaCO₃(s) ⇌ Ca²⁺(aq) + CO₃²⁻(aq) shifts to the right and more of the solid dissolves."),
            _p("F", "A second student does not warm the mixture, and some CO₂ stays dissolved while the NaOH is added. The CO₂ reacts with some of "
                    "the OH⁻. Will this student's percent of CaCO₃ be too high, too low, or unaffected? Justify your answer.",
               "Too low, with the chain: more NaOH is used, so the HCl left over seems to be more than it was, and the HCl that reacted with the "
               "shell seems to be less.",
               "It will be too low. Some of the NaOH is used up by CO₂, so the titration takes more than 30.5 mL. The student thinks that more HCl "
               "was left over than there really was, and so that less HCl had reacted with the shell. That gives fewer moles, and a smaller "
               "percent, of CaCO₃."),
        ],
        "tips": ["In a back titration, the titration finds what is left over. Subtract before you use the reaction ratio.",
                 "When two solutions are mixed, find the new concentrations before you calculate Q."],
    },
]


# --------------------------------------------------------------------------- AP Physics 1

_MR, _TBR = "Mathematical Routines", "Translation Between Representations"
_LAB, _QQT = "Experimental Design and Analysis", "Qualitative/Quantitative Translation"
_TBR_DIR = "The exam suggests 25 to 30 minutes. Make the drawing and the sketch on paper, then score them with the guide."

_ROTOR = F.diagram([
    F.rect(70, 40, 160, 110, "", fill="surface", stroke="ink"),
    F.segment((150, 14), (150, 172), dashed=True, stroke="muted"),
    F.rect(72, 72, 14, 44, "", fill="accent"),
    F.text(94, 98, "rider", anchor="start"),
    F.arrow((150, 134), (228, 134), "R", heads="both", label_offset=[0, -10]),
    F.text(156, 24, "axis", anchor="start"),
], height=184, caption="Figure 1. The ride seen from the side, with the floor lowered",
    alt="A hollow cylinder with a vertical axis is seen from the side. A rider is against the inside of its left wall, above the bottom, with "
        "nothing under the rider's feet. The distance from the axis to the wall is labeled R.")

_CYL = F.diagram([
    F.rect(40, 90, 220, 120, "", fill="teal", stroke="ink"),
    F.segment((150, 10), (150, 40), stroke="ink"),
    F.rect(130, 40, 40, 90, "", fill="surface", stroke="ink"),
    F.arrow((112, 40), (112, 130), "H", heads="both", label_offset=[-12, -20]),
    F.arrow((188, 90), (188, 130), "y", heads="both", label_offset=[12, 0]),
    F.text(158, 24, "string", anchor="start"),
    F.text(150, 186, "water"),
], height=220, caption="Figure 1. The cylinder when its bottom is at depth y",
    alt="A solid cylinder of height H hangs upright from a vertical string over a tank. Its lower part is in the water. The depth of its bottom "
        "below the surface of the water is labeled y, and y is less than H.")

_RAMP = F.diagram([
    F.polygon([(40, 150), (260, 150), (40, 50)], fill="surface", stroke="ink"),
    F.circle(59, 43, 14, "", fill="accent"),
    F.arrow((26, 50), (26, 150), "h", heads="both", label_offset=[-12, 0]),
    F.text(168, 88, "length L", anchor="start"),
], height=166, caption="Figure 1. The object at the top of the ramp",
    alt="A round object rests at the top of a straight ramp. The vertical height of the ramp is labeled h and the length of its sloping surface "
        "is labeled L.")

_PLANK = F.diagram([
    F.rect(30, 70, 240, 12, "", fill="amber", stroke="ink"),
    F.polygon([(30, 82), (20, 104), (40, 104)], fill="surface", stroke="ink"),
    F.polygon([(210, 82), (200, 104), (220, 104)], fill="surface", stroke="ink"),
    F.rect(84, 32, 12, 38, "", fill="accent"),
    F.text(102, 52, "person", anchor="start"),
    F.arrow((30, 22), (90, 22), "x", heads="both", label_offset=[0, -10]),
    F.arrow((30, 128), (210, 128), "3L/4", heads="both", label_offset=[0, -10]),
    F.arrow((30, 158), (270, 158), "L", heads="both", label_offset=[0, -10]),
], height=170, caption="Figure 1. The plank and its two supports",
    alt="A horizontal plank of length L rests on two supports. One is at the left end of the plank and the other is a distance 3L/4 from the left "
        "end, so the last quarter of the plank sticks out to the right. A person stands on the plank a distance x from the left end.")

PHYS = [
    {
        "id": "spinning-wall-ride", "kind": _MR, "title": "The Ride With No Floor", "minutes": 22, "skill": "circular_gravity",
        "calculator": True,
        "directions": "The exam suggests 20 to 25 minutes. Begin each derivation with a fundamental principle or an equation from the equation "
                      "sheet.",
        "stimulus": _set(
            "A Spinning Cylinder",
            _text("The scenario",
                  "An amusement ride is a hollow cylinder of radius R that spins about a vertical axis. A rider of mass m stands with their back "
                  "against the inside of the wall. When the ride is turning fast enough, the floor is lowered, and the rider stays in place "
                  "against the wall without touching the floor. The coefficient of static friction between the rider and the wall is μ. The size "
                  "of the rider is small compared with R."),
            F.stimulus(_ROTOR)),
        "parts": [
            _p("A(i)", "The floor has been lowered and the ride turns at a constant rate. On a dot that represents the rider at the position shown in "
                       "Figure 1, at the left wall, draw and label the forces exerted on the rider. Each force must be a separate arrow that "
                       "starts on the dot and points away from it.",
               ["Shows the gravitational force straight down and the normal force from the wall horizontal, toward the axis (to the right).",
                "Shows the friction force straight up, and no other forces. An outward \"centrifugal\" arrow or a separate \"centripetal force\" "
                "arrow loses this point."],
               "Three arrows start on the dot. One points straight down and is labeled Fg (or mg). One points straight up and is labeled Ff, for "
               "friction, and is as long as the first. One points horizontally to the right, toward the axis, and is labeled FN. There are no "
               "other arrows."),
            _p("A(ii)", "Derive an expression for the minimum speed v of the rider for which the rider does not slide down the wall. Express your "
                        "answer in terms of R, μ and physical constants.",
               ["Applies Newton's second law in the horizontal direction with the normal force as the only force toward the axis: FN = mv²/R.",
                "Sets the friction force equal to the weight, and uses the greatest possible static friction: μFN = mg.",
                "Combines the two correctly to get v = √(gR/μ)."],
               "Toward the axis, ΣF = ma gives FN = mv²/R. Vertically the rider does not accelerate, so Ff = mg. At the minimum speed, friction is "
               "at its greatest value, Ff = μFN. Then μmv²/R = mg. The mass cancels, and v = √(gR/μ)."),
            _p("A(iii)", "The ride and its riders together have rotational inertia I. The ride starts from rest, and its motor exerts a constant net "
                         "torque τ on it. Derive an expression for the time t the ride takes to reach the minimum speed in part A(ii). Express your "
                         "answer in terms of I, τ, R, μ and physical constants.",
               ["Uses a correct rotational relationship between torque and time: τ = Iα with ω = αt, or τt = Iω.",
                "Uses ω = v/R with the speed from part A(ii) and gets t = (I/τ)√(g/(μR)), or an equivalent form. Accept an expression that follows "
                "correctly from a wrong speed in part A(ii)."],
               "The angular impulse equals the change in angular momentum, so τt = Iω − 0. At the minimum speed, ω = v/R = √(gR/μ) ÷ R = √(g/(μR)). "
               "Therefore t = Iω/τ = (I/τ)√(g/(μR))."),
            _p("B", "A second rider has twice the mass of the first and wears the same kind of clothes, so that μ is the same. Indicate whether the "
                    "minimum speed for the second rider is greater than, less than, or equal to that for the first rider. Justify your answer.",
               ["Indicates that the minimum speeds are equal.",
                "Says that the second rider needs twice as much friction to be held up, because the gravitational force is twice as great.",
                "Says that at the same speed the wall's normal force, and so the greatest possible friction, is also twice as great. For this point "
                "and the one before it, accept a clear argument that mass cancels in μmv²/R = mg and does not appear in the result."],
               "The minimum speeds are equal. The second rider weighs twice as much and needs twice the friction force to stay up. At the same "
               "speed, though, the wall must push twice as hard to keep twice the mass moving in the same circle. Since the greatest static "
               "friction is proportional to the normal force, it is also twice as great. The friction needed and the friction available grow by the "
               "same factor, so the same speed is just enough for both riders."),
        ],
        "tips": ["\"Centripetal\" says which way the net force points. It is never an extra arrow on a force diagram.",
                 "Static friction equals μFN only at the point of slipping. Say when you use it."],
    },
    {
        "id": "cylinder-into-water", "kind": _TBR, "title": "Lowering a Cylinder Into Water", "minutes": 28, "skill": "pressure_buoyancy",
        "calculator": True, "directions": _TBR_DIR,
        "stimulus": _set(
            "A Cylinder on a String",
            _text("The scenario",
                  "A solid cylinder of height H and cross-sectional area A hangs upright from a light string. It is made of a material of density 3ρ, "
                  "where ρ is the density of water. The cylinder is lowered slowly, at constant speed, into a large tank of water. The distance from "
                  "the surface of the water down to the bottom of the cylinder is y. The tank is so large that the level of the water does not "
                  "change, and the drag force of the water can be ignored."),
            F.stimulus(_CYL)),
        "parts": [
            _p("A", "Draw three force diagrams for the cylinder: (1) when all of it is above the water, (2) when half of it is under the water, "
                    "y = H/2, and (3) when all of it is under the water. Represent each force with a labeled arrow. Use the same scale in all three "
                    "diagrams, so that a longer arrow means a greater force.",
               ["All three diagrams show a downward gravitational force of the same length.",
                "Diagrams 2 and 3 show an upward buoyant force and diagram 1 does not. The buoyant force in diagram 3 is twice as long as the one in "
                "diagram 2.",
                "All three diagrams show an upward tension, and in each diagram the upward arrows together are as long as the downward arrow, so "
                "that the tension gets shorter from diagram 1 to diagram 3."],
               "In all three diagrams one arrow, labeled Fg, points down and is 6 units long. In diagram 1 the only other arrow is the tension FT, "
               "pointing up, 6 units long. In diagram 2 there are two upward arrows: the buoyant force FB, 1 unit long, and the tension, 5 units "
               "long. In diagram 3 the buoyant force is 2 units long and the tension is 4 units long. The upward and downward forces balance each "
               "time because the velocity is constant."),
            _p("B", "Derive an expression for the tension FT in the string as a function of y while the cylinder is partly under the water, "
                    "0 ≤ y ≤ H. Express your answer in terms of ρ, A, H, y and physical constants. Begin with a fundamental principle.",
               ["Starts from Newton's second law with zero acceleration: FT + FB − Fg = 0, or an equivalent statement.",
                "Writes the gravitational force as Fg = 3ρAHg, using the density and volume of the whole cylinder.",
                "Writes the buoyant force as FB = ρAyg, using the density of water and only the volume under the water.",
                "Gets FT = 3ρAHg − ρAyg, or an equivalent form such as ρAg(3H − y)."],
               "The cylinder moves at constant velocity, so ΣF = 0 and FT + FB = Fg. The mass of the cylinder is (3ρ)(AH), so Fg = 3ρAHg. The volume "
               "of water pushed aside is Ay, so FB = ρ(Ay)g. Therefore FT = 3ρAHg − ρAyg = ρAg(3H − y)."),
            _p("C", "Let W be the weight of the cylinder. Sketch a graph of FT as a function of y from y = 0 to y = 2H. Mark H and 2H on the horizontal "
                    "axis and W on the vertical axis.",
               ["The graph starts at FT = W when y = 0.",
                "From y = 0 to y = H the graph is a straight line that slopes down.",
                "From y = H to y = 2H the graph is horizontal, at a value above zero, and joins the first section without a jump. (The value is "
                "2W/3.)"],
               "The graph starts on the vertical axis at W. It falls in a straight line to the point where y = H and FT = 2W/3. From there to y = 2H it "
               "is a horizontal line at 2W/3, because once the whole cylinder is under the water the buoyant force no longer changes with depth."),
            _p("D", "The procedure is repeated with a tank of salt water, which is denser than fresh water. When the whole cylinder is under the salt "
                    "water, is the tension greater than, less than, or equal to the tension when it was wholly under fresh water? Justify your "
                    "answer by referring to your work in part B or part C.",
               ["Indicates that the tension is less.",
                "Justifies it from the expression or the graph: the buoyant term ρAyg is proportional to the density of the liquid, so more is "
                "subtracted from the same weight. In terms of the graph, the first section is steeper and ends lower."],
               "The tension is less. In the expression from part B, the weight 3ρAHg belongs to the cylinder and does not change, but the term that is "
               "subtracted contains the density of the liquid. A denser liquid makes that term larger at y = H, so less tension is needed. On the "
               "graph the sloping section would start at W as before but fall more steeply and level off below 2W/3."),
        ],
        "tips": ["Buoyant force uses the density of the liquid and the volume under the surface. Weight uses the density and volume of the object.",
                 "Check a sketch against your equation at the ends: put in y = 0 and y = H."],
    },
    {
        "id": "rolling-mystery", "kind": _LAB, "title": "How Is Its Mass Spread Out?", "minutes": 28, "skill": "rotational_energy",
        "calculator": True, "directions": "The exam suggests 25 to 30 minutes. Plot the graph on graph paper, then score it with the guide.",
        "stimulus": _set(
            "An Object That Rolls",
            _text("The scenario",
                  "The rotational inertia of a round object of mass M and radius R about its center can be written I = bMR², where b is a number that "
                  "depends on how the mass is spread out. For a thin hoop b = 1, for a uniform disk b = 1/2 and for a uniform solid sphere b = 2/5. "
                  "Students have a sealed round object and want to find its value of b. They let it roll from rest, without slipping, down a "
                  "straight ramp of length L. It drops through a height h and reaches the bottom with speed v. By conservation of energy, "
                  "v² = 2gh/(1 + b)."),
            F.stimulus(_RAMP),
            _table("Table 1. Results of the second group, for use in parts C and D", ["h (m)", "v (m/s)"],
                   [(f"{h:.2f}", f"{v:.2f}") for h, v in zip(ROLL_H, ROLL_V)])),
        "parts": [
            _p("A", "The first group has only the ramp, some books to raise it, a meterstick and a stopwatch. Describe a procedure for collecting data "
                    "that would let the group find b from a graph. Include the quantities to be measured and one way to reduce the uncertainty.",
               ["Describes releasing the object from rest and measuring the height h of the ramp, its length L and the time t to roll down it, for "
                "several different heights. Accept several starting points on a ramp of fixed slope, if h and L are measured from each one.",
                "Gives a sensible way to reduce the uncertainty, such as timing several trials at each height and taking the mean, or using a long "
                "ramp so that the times are longer."],
               "Measure the length L of the ramp with the meterstick. Raise one end on a book and measure the vertical height h from the bottom to the "
               "starting point. Release the object from rest at the top and use the stopwatch to time how long it takes to reach the bottom. Do this "
               "five times at the same height and take the mean time. Repeat for at least five heights by adding books, with the same L."),
            _p("B(i)", "The object's acceleration down the ramp is constant, so its final speed is v = 2L/t. Indicate two quantities that the first "
                       "group could graph to get a straight line whose slope can be used to find b.",
               "Names a pair that gives a straight line, such as 1/t² against h, (2L/t)² against h, or v² against h with v = 2L/t. Accept the axes the "
               "other way round. If the procedure in part A changed L as well as h, 1/t² against h is not a straight line, but (2L/t)² against h and t² "
               "against L are. Do not accept t against h or v against h.",
               "The group could graph 1/t² on the vertical axis against h on the horizontal axis."),
            _p("B(ii)", "Describe how b could be found from the slope of that graph.",
               "Relates the slope to b correctly for the quantities chosen. For 1/t² against h, slope = g/(2L²(1 + b)), so b = g/(2L² × slope) − 1. For "
               "v² against h, slope = 2g/(1 + b), so b = 2g/slope − 1. For t² against L on a ramp of fixed slope, slope = 2(1 + b)L/(gh), where h/L is "
               "the same for every starting point.",
               "Putting v = 2L/t into v² = 2gh/(1 + b) gives 4L²/t² = 2gh/(1 + b), so 1/t² = [g/(2L²(1 + b))]h. The slope is g/(2L²(1 + b)), and "
               "therefore b = g/(2L² × slope) − 1."),
            _p("C(i)", "The second group uses a motion sensor to measure the speed v at the bottom for several heights h. Its results are in Table 1. The "
                       "group will put h on the horizontal axis. Indicate what quantity to put on the vertical axis to get a straight line that can be "
                       "used to find b, and calculate its values.",
               "Names v² (or a multiple of it) and calculates its values: 1.28, 2.76, 3.88, 5.48 and 6.50 m²/s². Allow rounding, but the quantity "
               "alone without values does not earn the point.",
               "The quantity is v². Its values are 1.28, 2.76, 3.88, 5.48 and 6.50 m²/s²."),
            _p("C(ii)", "Plot the data for the quantities in part C(i) on a graph, with labels and scales on both axes, and draw a straight line of best "
                        "fit.",
               ["Both axes are labeled with a quantity and a unit, h (m) and v² (m²/s²), and have even scales that spread the data over at least half "
                "of the grid.",
                "All five points are plotted in the right places.",
                "One straight line is drawn that follows the trend, with points on both sides of it. A line that joins the points one to the next does "
                "not earn the point."],
               "The horizontal axis is labeled h (m) and runs from 0 to 0.60 in steps of 0.10. The vertical axis is labeled v² (m²/s²) and runs from 0 to "
               "8.0 in steps of 1.0. The points are at (0.10, 1.28), (0.20, 2.76), (0.30, 3.88), (0.40, 5.48) and (0.50, 6.50). A straight line drawn "
               "with a ruler starts very near the origin and passes through about (0.25, 3.3) and (0.50, 6.6), with some points just above it and some "
               "just below."),
            _p("D", "Use your best-fit line to calculate an experimental value of b, and state which of the three shapes named in the scenario the object "
                    "most resembles.",
               ["Calculates the slope from two points on the line, not from two rows of the table, and gets about 13 m/s² (accept 12.5 to 13.8).",
                "Uses slope = 2g/(1 + b) to get b of about 0.5 (accept 0.42 to 0.60), and names the shape whose b is nearest to the value found. For "
                "0.5 that is the uniform disk. Accept work that follows correctly from a slope outside the range."],
               "Two points on the line are (0, 0) and (0.50, 6.6), so the slope is 6.6 ÷ 0.50 = 13.2 m/s². Since slope = 2g/(1 + b), "
               "b = 2(9.8)/13.2 − 1 = 0.48. This is closest to 1/2, so the mass is spread out like that of a uniform disk."),
        ],
        "tips": ["Read the slope from the line you drew, using two points far apart.",
                 "To choose the axes, write the equation in the form y = (slope)x and see which measured quantities stand in the places of y and x."],
    },
    {
        "id": "two-carts-stop", "kind": _QQT, "title": "Same Energy, Same Brakes", "minutes": 17, "skill": "impulse_momentum",
        "calculator": True, "directions": "The exam suggests 15 to 20 minutes.",
        "stimulus": _text(
            "Stopping Two Carts",
            "Cart X has mass m and cart Y has mass 4m. Both roll to the right along a level track with negligible friction, and they have the same "
            "kinetic energy K. At time t = 0 a constant force of magnitude F, directed to the left, begins to act on each cart. The force has the same "
            "magnitude for both carts and acts until the cart stops. Cart X stops after a time tX and cart Y after a time tY."),
        "parts": [
            _p("A", "Indicate whether tY is greater than, less than, or equal to tX. Justify your answer using qualitative reasoning, without deriving or "
                    "calculating with equations.",
               ["Indicates that tY is greater than tX.",
                "Says that with equal kinetic energy, the cart with more mass has the greater momentum. (It is slower, but not by enough to make up for "
                "its mass.) Accept instead that both carts stop in the same distance, because the same force has to do the same amount of work.",
                "Links momentum to time: the force is the same, so the cart with more momentum to lose needs a longer time (a greater impulse) to "
                "stop. Accept instead that cart Y, which has more mass and so is slower, takes longer to cover that same distance."],
               "tY is greater than tX. Cart Y has more mass, so to have the same kinetic energy it must be moving more slowly. Kinetic energy depends "
               "more strongly on speed than on mass, so cart Y is not slower by as large a factor as it is heavier, and it still has the "
               "greater momentum. To stop a cart, the force has to remove all of its momentum. Both forces are the same size and remove momentum at "
               "the same rate, so the cart with more momentum takes longer."),
            _p("B", "Derive an expression for the time t that a cart of mass m and kinetic energy K takes to stop when a constant force of magnitude F "
                    "acts on it. Express your answer in terms of m, K and F. Begin with a fundamental principle.",
               ["Uses the impulse-momentum theorem, Ft = mv, or Newton's second law with constant acceleration, a = F/m and t = v/a.",
                "Uses K = ½mv² to replace the speed: v = √(2K/m).",
                "Gets t = √(2mK)/F, or an equivalent form such as (m/F)√(2K/m)."],
               "The impulse equals the change in momentum, so the magnitudes give Ft = mv. From K = ½mv², v = √(2K/m). Then "
               "t = mv/F = (m/F)√(2K/m) = √(2mK)/F."),
            _p("C", "Justify whether your expression in part B is or is not consistent with your claim in part A.",
               ["Describes how t depends on m in the expression: with K and F constant, t is proportional to √m, or t increases as m increases.",
                "Compares this with the claim in part A and reaches a conclusion that fits both. With correct work, the expression gives tY = 2tX, "
                "which is consistent."],
               "The two are consistent. K and F are the same for both carts, and in t = √(2mK)/F the mass is under the square root in the numerator, so "
               "a larger mass gives a longer time. For 4m in place of m the time is √4 = 2 times as long. This agrees with the claim that tY is "
               "greater than tX."),
        ],
        "tips": ["In part A write in words: name the principle, say what is the same for both carts, then say what differs.",
                 "In part C compare your own expression with your own claim. If they disagree, say so."],
    },
    {
        "id": "walk-the-plank", "kind": _TBR, "title": "Walking Out Along a Plank", "minutes": 28, "skill": "torque_equilibrium",
        "calculator": True, "directions": _TBR_DIR,
        "stimulus": _set(
            "A Plank on Two Supports",
            _text("The scenario",
                  "A uniform plank of mass M and length L is horizontal. It rests on two supports but is not fastened to them. The left support is at the "
                  "left end of the plank, and the right support is a distance 3L/4 from the left end. A person of mass 2M walks slowly along the plank "
                  "from left to right. The person's distance from the left end is x. The left support exerts a force of magnitude F1 on the plank, "
                  "and the right support a force of magnitude F2."),
            F.stimulus(_PLANK)),
        "parts": [
            _p("A", "The person is at x = L/4. On a drawing of the plank, draw and label the forces exerted on the plank. Each arrow must start at the "
                    "point where the force acts. Use the same scale for all of them, so that a longer arrow means a greater force.",
               ["Shows the gravitational force on the plank, Mg, downward at the center (x = L/2), and the force of the person, downward at x = L/4 and "
                "twice as long.",
                "Shows an upward force at the left end and an upward force at x = 3L/4, and no other forces.",
                "The two upward arrows together are as long as the two downward arrows together."],
               "Two arrows point down. One starts at the center of the plank and is labeled Mg; it is 3 units long. The other starts at x = L/4 and is "
               "labeled 2Mg; it is 6 units long. Two arrows point up. F1 starts at the left end and is 5 units long, and F2 starts at x = 3L/4 and is 4 "
               "units long. The upward arrows add up to 9 units, and so do the downward arrows."),
            _p("B", "Derive an expression for F2 as a function of x while the plank rests on both supports. Express your answer in terms of M, L, x and "
                    "physical constants. Begin with a fundamental principle.",
               ["States that the net torque on the plank is zero, and applies it about a named point. (The left end is the simplest choice.)",
                "Includes the torque of the plank's own weight, with the correct lever arm: MgL/2 about the left end.",
                "Includes the torque of the person, 2Mgx, and that of the right support, F2(3L/4), with opposite signs. Accept torques "
                "about the right support instead: MgL/4 for the plank, 2Mg(3L/4 − x) for the person and F1(3L/4), followed by F2 = 3Mg − F1.",
                "Gets F2 = (2/3)Mg + (8/3)Mgx/L, or an equivalent form such as (2/3)Mg(1 + 4x/L)."],
               "The plank is in rotational equilibrium, so the net torque about its left end is zero. F1 acts at that point and has no torque about it. "
               "The other three forces give F2(3L/4) − Mg(L/2) − 2Mgx = 0. Dividing by 3L/4 gives F2 = (4/3)(Mg/2 + 2Mgx/L) = (2/3)Mg + (8/3)Mgx/L."),
            _p("C", "Sketch graphs of F1 and F2 as functions of x on one set of axes, from x = 0 to the point where the plank is about to tip. Label "
                    "each line, and mark the value of each force, in terms of Mg, at both ends.",
               ["F2 is a straight line that rises from (2/3)Mg at x = 0 to 3Mg.",
                "F1 is a straight line that falls from (7/3)Mg at x = 0.",
                "F1 reaches zero at x = 7L/8, and both lines end there. Accept lines that end at the point found by setting F1 = 0 in the student's own "
                "expressions."],
               "Both graphs are straight lines. F2 starts at (2/3)Mg and rises. F1 starts at (7/3)Mg and falls at the same rate, because the two forces "
               "always add up to 3Mg. The plank is about to tip when the left support no longer pushes on it, F1 = 0. Then F2 = 3Mg, and "
               "3Mg = (2/3)Mg + (8/3)Mgx/L gives x = 7L/8. Both lines end there, with F1 at 0 and F2 at 3Mg. They cross at x = 5L/16, where each is "
               "(3/2)Mg."),
            _p("D", "The first person steps off, and a person of mass 3M walks along the same plank. Is the value of x at which the plank begins to tip "
                    "greater than, less than, or equal to its value for the first person? Justify your answer.",
               ["Indicates that x is less (the plank tips sooner).",
                "Justifies it with torques about the right support: the plank's own weight supplies the same torque as before, so a heavier person "
                "balances it at a shorter distance past the support."],
               "It is less. When the plank is about to tip, it balances on the right support alone. The weight of the plank acts L/4 to the left of that "
               "support and gives a torque MgL/4, whoever is walking. A person to the right of the support gives a torque the other way, equal to "
               "their weight times their distance past the support. With a greater weight, the distance at which the torques are equal is shorter: "
               "L/12 for 3M, against L/8 for 2M. The plank tips when the second person is at x = 3L/4 + L/12 = 5L/6, before 7L/8."),
        ],
        "tips": ["Take torques about a point where an unknown force acts. That force then drops out.",
                 "A plank is about to tip when the force from one support has fallen to zero."],
    },
]


# --------------------------------------------------------------------------- AP Environmental Science

_APES_DIR = "Answer \"describe\" and \"explain\" parts in complete sentences. Show the work for every calculation."
_DESIGN, _DATA = "Design an Investigation", "Analyze and Interpret Quantitative Data"
_CALC = "Analyze an Environmental Problem Doing Calculations"

ENV = [
    {
        "id": "streamside-strips", "kind": _DESIGN, "title": "Trees Along a Farm Stream", "minutes": 22,
        "skill": "env_pollution", "calculator": True, "directions": _APES_DIR,
        "stimulus": _set(
            "Streams in Farm Country",
            _text("Background",
                  "A river association pays farmers to leave a strip of trees and shrubs, called a riparian buffer, between their fields and the "
                  "stream. Figure 1 shows part of the food web in one of the streams."),
            F.stimulus(F.food_web([["Algae", "Dead leaves"], ["Mayfly", "Caddisfly"], ["Trout", "Sculpin"], ["Kingfisher"]],
                                  [("Algae", "Mayfly"), ("Dead leaves", "Caddisfly"), ("Algae", "Caddisfly"), ("Mayfly", "Trout"),
                                   ("Caddisfly", "Sculpin"), ("Trout", "Kingfisher"), ("Sculpin", "Kingfisher")],
                                  caption="Figure 1. Part of a stream food web. Trout and sculpin are fish; the kingfisher is a bird.")),
            _text("The investigation",
                  "Students chose five corn farms along the same stream. Each farm had left a buffer of a different width. During "
                  "one rainstorm in June the students collected ten samples of the water running off the land into the stream at each farm, and "
                  "measured the concentration of nitrate. Table 1 shows the results."),
            _table("Table 1. Mean nitrate in runoff where it enters the stream", ["Width (m)", "Nitrate (mg/L)"], BUFFER)),
        "parts": [
            _p("A", "Based on Figure 1, identify one primary consumer.",
               "Mayfly or caddisfly.",
               "The mayfly is a primary consumer."),
            _p("B", "Describe what happens to the energy available as it moves from the caddisfly to the sculpin.",
               "Says that most of it is lost (as heat, in respiration, or in uneaten and undigested parts), so that only a small share, about 10%, "
               "reaches the sculpin.",
               "Only about 10% of the energy stored in the caddisflies becomes part of the sculpins. The rest is used in respiration and given off as "
               "heat, or stays in parts that are not eaten or digested."),
            _p("C", "Explain how cutting down the trees beside a stream could lower the concentration of dissolved oxygen in the water.",
               "Gives a full chain, such as: less shade lets the water get warmer, and warm water holds less dissolved oxygen. Accept also: without "
               "roots more nutrients reach the water, algae grow and die, and their decomposition uses up oxygen.",
               "The trees shade the stream. When they are gone, more sunlight reaches the water and warms it. Oxygen is less soluble in warm water than "
               "in cold water, so the concentration of dissolved oxygen falls."),
            _p("D", "Identify the independent variable in the students' investigation.",
               "The width of the buffer.",
               "The independent variable is the width of the riparian buffer."),
            _p("E", "Identify a scientific question that the investigation could answer.",
               "Asks how the width of the buffer affects, or is related to, the concentration of nitrate in the runoff that enters the stream. "
               "Both variables must be named.",
               "How does the width of a riparian buffer affect the concentration of nitrate in the runoff that enters the stream?"),
            _p("F", "Describe the relationship between buffer width and nitrate concentration shown in Table 1.",
               "Says that nitrate falls as the buffer gets wider. The point does not require it, but a full answer notes that the change is smaller "
               "beyond 20 m.",
               "The wider the buffer, the lower the nitrate concentration. It falls from 9.1 mg/L with no buffer to 5.4 mg/L at 20 m, and then only a "
               "little more, to 5.0 mg/L, at 30 m."),
            _p("G", "Explain how a buffer of trees and shrubs lowers the amount of nitrate that reaches the stream.",
               "Explains one process: roots take up nitrate for plant growth, or bacteria in the wet soil turn nitrate into nitrogen gas "
               "(denitrification). \"It filters the water\" alone does not earn the point.",
               "The stems and roots slow the runoff, so some of it soaks into the soil of the buffer. There the roots of the trees and shrubs absorb "
               "nitrate, and the plants use the nitrogen to make proteins. In the wet soil, bacteria also turn some of the nitrate into nitrogen gas, which escapes into the air."),
            _p("H", "The students learn later that the farmer with the 10 m buffer had put twice as much fertilizer on the corn as the other four. Explain "
                    "how this could affect the conclusion that the students draw.",
               "Explains that fertilizer is a second variable: more nitrate would leave that field, so the nitrate measured there would be higher than "
               "the width alone would give, and the effect of width could not be separated from that of fertilizer (or a 10 m buffer would seem to "
               "work less well than it does).",
               "More fertilizer means that more nitrate moves out of that field. The 6.9 mg/L measured there may be higher than a 10 m buffer would "
               "usually allow, so the students would think that such a buffer works less well than it really does. They could not tell how much of the "
               "result is due to the width and how much to the fertilizer."),
            _p("I", "Describe one way to change the investigation so that the students could be more confident that buffer width caused the differences in "
                    "nitrate.",
               "Describes a specific change, such as sampling several farms at each width; choosing farms with the same fertilizer use, soil or "
               "slope; or sampling the water on the field side of the buffer as well as the stream side. \"Repeat it\" with no detail does not earn the "
               "point.",
               "The students could sample at least three farms for each buffer width, all with the same crop and the same amount of fertilizer per "
               "hectare. A difference between widths would then be less likely to come from something peculiar to one farm."),
            _p("J", "Describe one environmental benefit of riparian buffers other than better water quality in the stream.",
               "Describes a benefit that is not about the stream's water, such as habitat or food for land animals, a corridor that joins patches of "
               "habitat, less erosion of the banks, or storage of carbon in the trees.",
               "A strip of trees along a stream gives birds and mammals a covered route between patches of forest that are separated by fields, so it "
               "reduces the effects of habitat fragmentation."),
        ],
        "tips": ["A scientific question names what is changed and what is measured.",
                 "\"Explain\" needs the steps in between. For oxygen: less shade, warmer water, less oxygen dissolved."],
    },
    {
        "id": "falling-water-table", "kind": _DATA, "title": "Two Counties, Two Water Tables", "minutes": 22,
        "skill": "env_agriculture", "calculator": True, "directions": _APES_DIR,
        "stimulus": _set(
            "Pumping an Aquifer",
            _text("Background",
                  "Alder County and Birch County have similar rainfall and similar soils, and each lies over an aquifer of its own. Farmers in Alder "
                  "County grow corn and flood their fields with water pumped from the aquifer. Farmers in Birch County raise cattle on grass that is "
                  "watered only by rain. Figure 1 shows the depth of the water table below the ground, measured in one well in each county."),
            F.stimulus(F.line_graph("Figure 1. Depth of the water table below the ground. A larger number means that the water is deeper.",
                                    "Year", "Depth (m)", (1980, 2020, 10), (0, 70, 10),
                                    [(k, list(zip(WELL_YEARS, v))) for k, v in WELL.items()]))),
        "parts": [
            _p("A", "Based on Figure 1, identify the depth of the water table in Alder County in 2010.",
               "50 m.",
               "In 2010 the water table in Alder County was 50 m below the ground."),
            _p("B", "Describe how the change in the water table from 1980 to 2020 differs between the two counties.",
               "Says that the water table dropped a great deal in Alder County (from 20 m to about 64 m deep) and hardly changed in Birch County (from "
               "about 18 m to 20 m). Approximate readings are fine.",
               "In Alder County the water table fell by about 44 m, from 20 m to about 64 m below the ground, and it fell faster in each decade. In "
               "Birch County it fell by only about 2 m."),
            _p("C", "Explain the most likely cause of the difference between the two counties.",
               "Explains that in Alder County water is pumped out for irrigation faster than rain can refill (recharge) the aquifer, while little is "
               "pumped in Birch County.",
               "Farmers in Alder County pump groundwater to flood their corn, and they take it out faster than rain soaking into the ground can replace "
               "it. In Birch County the grass uses only rain, so the amount leaving the aquifer stays close to the amount coming in."),
            _p("D", "Describe one environmental problem, other than a shortage of water for people and crops, that can result when too much groundwater is "
                    "pumped out.",
               "Describes a problem such as land subsidence (the ground sinks as the emptied layers are pressed together), saltwater intrusion near a "
               "coast, or streams and wetlands that shrink because groundwater no longer feeds them.",
               "When water is removed from the spaces between grains of sediment, the layers can be pressed together, and the land above them sinks. This "
               "is called subsidence."),
            _p("E", "Explain why drip irrigation uses less water than flood irrigation to grow the same crop.",
               "Explains that drip irrigation puts water slowly at the roots, so less is lost to evaporation, runoff or seepage below the roots.",
               "Drip irrigation releases water slowly from tubes right beside the plants. Most of it soaks in where the roots are. In a flooded field a "
               "wide sheet of water lies in the sun and evaporates, and more runs off or sinks below the roots."),
            _p("F", "Identify one disadvantage of drip irrigation for a farmer.",
               "Names a real disadvantage, such as the high cost of buying it, tubes that clog, or the work of maintaining, moving or replacing the "
               "tubes.",
               "The equipment costs a lot to install."),
            _p("G", "Explain how many years of irrigation with groundwater can make the soil salty.",
               "Explains that groundwater carries dissolved salts, and that when the water evaporates (or is taken up by plants) the salts stay behind and "
               "build up in the soil.",
               "Groundwater contains small amounts of dissolved salts. When it is spread on a field, the water evaporates or is taken up by plants, but the "
               "salts are left in the soil. More is added with every watering, and over many years the soil becomes salty."),
            _p("H", "Describe one effect of salty soil on crops.",
               "Describes an effect such as: roots take up water less easily, plants wilt, grow poorly or die, or the yield falls.",
               "Salt in the soil makes it harder for roots to take in water, so the plants grow more slowly and the harvest is smaller."),
            _p("I(i)", "Propose a realistic action, other than changing the way the fields are irrigated, that would slow the fall of the water table in Alder "
                       "County and still let farmers earn a living there.",
               "Proposes a specific and realistic action, such as planting a crop that needs less water than corn, charging for or limiting the water "
               "each farm pumps, collecting rainwater, or using treated wastewater. Do not accept a switch to drip irrigation or an end to farming.",
               "Farmers could plant sorghum, a grain that needs less water than corn, on part of their land. The county could pay part of the cost of the "
               "change."),
            _p("I(ii)", "Justify your answer to part I(i) by describing an additional advantage of the action, other than saving water.",
               "Gives an advantage that fits the action proposed and is not about the amount of water used, such as less energy and money spent on pumping, "
               "or less damage from pests when crops are varied.",
               "Less pumping also means that farmers buy less electricity or fuel for their pumps. Their costs go down, and fewer pollutants are given off "
               "in producing that energy."),
        ],
        "tips": ["Read the axis title before the line. Here a line that climbs means that the water is getting lower.",
                 "When a part says \"other than,\" an answer that repeats the excluded idea earns nothing."],
    },
    {
        "id": "electric-buses", "kind": _CALC, "title": "New Buses for the City", "minutes": 22,
        "skill": "env_air", "calculator": True, "directions": _APES_DIR,
        "stimulus": _set(
            "Diesel or Electric?",
            _text("The scenario",
                  "A city runs 40 diesel buses, and each one travels 30,000 miles a year. The city council is thinking of replacing all of them with electric "
                  "buses that would travel the same distance. The electric buses would be charged from a power grid that uses coal, natural gas, "
                  "nuclear power and wind."),
            _table("Table 1. Data for the city's buses", ["Quantity", "Value"],
                   [("Diesel bus", "4.8 miles per gallon"), ("CO₂ from diesel", "10.2 kg per gallon"),
                    ("Electric bus", "2.0 kWh per mile"), ("CO₂ from the grid", "0.40 kg per kWh")])),
        "parts": [
            _p("A", "Identify one air pollutant, other than carbon dioxide, that is released by diesel engines.",
               "Names one: nitrogen oxides (NO, NO₂ or NOx), particulate matter (soot), carbon monoxide, volatile organic compounds (hydrocarbons) or "
               "sulfur dioxide. Do not accept ozone, which is not released by engines but forms in the air.",
               "Diesel engines release particulate matter."),
            _p("B", "Calculate the mass of CO₂, in kilograms, that the 40 diesel buses release in one year. Show your work.",
               ["Correct setup: 40 × 30,000 miles ÷ 4.8 miles per gallon × 10.2 kg per gallon, in one step or several.",
                "2,550,000 kg (accept 2.55 × 10⁶ or 2.6 × 10⁶)."],
               "40 buses × 30,000 miles = 1,200,000 miles a year. 1,200,000 miles ÷ 4.8 miles per gallon = 250,000 gallons. "
               "250,000 gallons × 10.2 kg per gallon = 2,550,000 kg of CO₂."),
            _p("C", "Calculate the mass of CO₂, in kilograms, that would be released in one year to charge 40 electric buses. Show your work.",
               ["Correct setup: 40 × 30,000 miles × 2.0 kWh per mile × 0.40 kg per kWh.",
                "960,000 kg (accept 9.6 × 10⁵)."],
               "1,200,000 miles × 2.0 kWh per mile = 2,400,000 kWh. 2,400,000 kWh × 0.40 kg per kWh = 960,000 kg of CO₂."),
            _p("D", "Explain how the nitrogen oxides released by diesel buses lead to photochemical smog on hot, sunny days.",
               "Explains that sunlight breaks NO₂ apart (or drives its reactions with volatile organic compounds), which forms ground-level ozone, the main "
               "part of the smog.",
               "Sunlight splits nitrogen dioxide into nitric oxide and a free oxygen atom, which joins with an oxygen molecule to make ozone. Reactions "
               "that involve volatile organic compounds let the ozone build up near the ground. It forms faster when it is sunny and hot."),
            _p("E", "Calculate the percent reduction in CO₂ if the city replaces its diesel buses with electric ones. Show your work.",
               ["Correct setup: (2,550,000 − 960,000) ÷ 2,550,000 × 100, with the student's own values from parts B and C.",
                "62% (accept 62.4%, or a value that follows correctly from the student's own answers)."],
               "(2,550,000 kg − 960,000 kg) ÷ 2,550,000 kg × 100 = 62.4%, or about 62%."),
            _p("F(i)", "Propose a realistic action, other than buying electric buses, that the city could take to reduce CO₂ from transportation.",
               "Proposes a specific and realistic action, such as building protected bicycle lanes, lowering bus fares so that fewer people drive, adding "
               "carpool lanes, or charging a fee to drive downtown. \"Drive less\" does not earn the point.",
               "The city could build bicycle lanes, separated from cars, between its main neighborhoods and downtown."),
            _p("F(ii)", "Justify your answer to part F(i) by describing an additional advantage of the action, other than reducing CO₂.",
               "Gives an advantage that fits the action proposed, such as better health from exercise, less traffic, less noise, or money saved on fuel.",
               "People who cycle to work get regular exercise, which lowers their risk of heart disease."),
        ],
        "tips": ["Write the units beside every number and cross them out as you go. If gallons are left over, a step is missing.",
                 "On this exam the setup and the answer are separate points, so write the setup even if you doubt the arithmetic."],
    },
    {
        "id": "growing-country", "kind": _CALC, "title": "A Country of 24 Million", "minutes": 22,
        "skill": "env_populations", "calculator": True, "directions": _APES_DIR,
        "stimulus": _set(
            "Planning for a Larger Population",
            _text("The scenario",
                  "An imaginary country has 24 million people, and more than 40% of them are under 15 years old. Its government is planning how to feed a "
                  "larger population. Most of the land that is not yet farmed is forest."),
            _table("Table 1. Data for the country, per year", ["Quantity", "Value"],
                   [("Births", "34 per 1,000 people"), ("Deaths", "9 per 1,000 people"), ("Net emigration", "5 per 1,000 people"),
                    ("Grain eaten", "160 kg per person"), ("Grain harvest", "2,000 kg per hectare")])),
        "parts": [
            _p("A", "Describe the shape of an age structure diagram for this country.",
               "Says that it is wide at the bottom and narrow at the top (a pyramid or triangle).",
               "The diagram is shaped like a pyramid, with a wide base of children and bars that get steadily shorter toward the older ages."),
            _p("B", "Calculate the annual growth rate of the population, as a percent. Include the effect of emigration. Show your work.",
               ["Correct setup: (34 − 9 − 5) ÷ 1,000 × 100, or (34 − 9 − 5) ÷ 10.",
                "2.0%. Do not accept 2.5% (emigration left out) or 3.0% (emigration added)."],
               "(34 births − 9 deaths − 5 emigrants) ÷ 1,000 people × 100 = 20 ÷ 1,000 × 100 = 2.0% a year."),
            _p("C", "Use the rule of 70 to calculate how many years the population will take to double at this rate. Show your work.",
               ["Correct setup: 70 ÷ 2.0, or 70 divided by the student's own growth rate.",
                "35 years, or a value that follows correctly from the student's own growth rate."],
               "70 ÷ 2.0 = 35 years."),
            _p("D", "Explain how better access to education for girls is likely to affect the country's total fertility rate.",
               "Says that the rate is likely to fall and gives a reason, such as: women who stay in school marry and have children later, have paid work "
               "that they would give up, or know more about and have better access to family planning.",
               "The total fertility rate is likely to fall. Girls who stay in school longer tend to marry and have their first child later, which leaves "
               "fewer years for having children. They are also more likely to have paid work and to use family planning."),
            _p("E", "Calculate how many more hectares of land will be needed to grow grain when the population has doubled, if the amount eaten per person and the "
                    "harvest per hectare stay the same. Show your work.",
               ["Correct setup: 24,000,000 more people × 160 kg per person ÷ 2,000 kg per hectare.",
                "1,920,000 hectares (accept 1.92 million or 1.9 million). An answer of 3,840,000 is the total, not the increase, and does not earn this "
                "point."],
               "When the population doubles there are 24,000,000 more people. 24,000,000 people × 160 kg per person = 3,840,000,000 kg of grain. "
               "3,840,000,000 kg ÷ 2,000 kg per hectare = 1,920,000 hectares."),
            _p("F(i)", "Propose a realistic way for the country to feed its larger population without clearing more forest.",
               "Proposes a specific and realistic action that raises the harvest from land already farmed or cuts losses, such as growing two crops a year, "
               "planting legumes between grain crops, better seed, efficient irrigation, or dry storage that keeps out pests.",
               "Farmers could plant beans between their grain crops. Beans can leave nitrogen in the soil for the next crop, so the next grain harvest may be larger, "
               "and the beans are food as well."),
            _p("F(ii)", "Justify your answer to part F(i) by describing an additional advantage of the action, other than producing more food.",
               "Gives an advantage that fits the action proposed, such as less need for synthetic fertilizer and so less runoff, less soil erosion, or money "
               "saved by farmers.",
               "Because beans can leave nitrogen in the soil, farmers can use less synthetic fertilizer. Less nitrate then runs off into streams, where it would "
               "cause eutrophication."),
        ],
        "tips": ["Emigration means people leaving, so it is subtracted. Immigration is added.",
                 "\"How many more\" asks for the increase, not for the new total."],
    },
]

ITEMS = {"apbio": BIO, "apchem": CHEM, "apphysics1": PHYS, "apes": ENV}
