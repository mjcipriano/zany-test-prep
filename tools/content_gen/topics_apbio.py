"""AP Biology, topic by topic: questions for the topics of the course description (Fall 2025) that
had few or none, most of them on a described study with its data. See topics.py for the format.

The studies are invented and claim nothing about real measurements. The biology they rest on, and
the few real facts named in them, are listed in docs/fact-checks/v321-apbio.md. Every number that a
right answer rests on is worked out again from the printed data in tools/tests/test_topics_apbio.py.
"""
from __future__ import annotations

from . import figures as F
from .ap_core import Degenerate, dec
from .ap_data import ask, both_ways
from .history_sets import figure, table
from .util import count

CHEM, CELLS, MEMB, ENZ, ENERGY, SIGNAL, CYCLE = ("bio_chemistry", "bio_cells", "bio_membranes", "bio_enzymes", "bio_energetics",
                                                 "bio_signaling", "bio_cell_cycle")
HERED, EXPR, REG, EVOL, ECOL = "bio_heredity", "bio_expression", "bio_regulation", "bio_evolution", "bio_ecology"
DATA, IDEA = "data_analysis", "applications"


def study(title, body, *data):
    """A short account of a study with its table or graph below it."""
    return {"type": "set", "title": title, "parts": [{"type": "passage", "title": title, "text": body}, *data]}


# ------------------------------------------------------------------- Units 1 and 2: molecules and cells

CHEMISTRY = [
    # 1.2 the elements of large molecules
    {"id": "four-cell-samples", "difficulty": "medium",
     "source": table("Four large molecules from one cell: percent of the mass", ["Element", "W", "X", "Y", "Z"],
                     [["Carbon", 44, 53, 77, 38], ["Hydrogen", 6, 7, 12, 4], ["Oxygen", 50, 23, 11, 31], ["Nitrogen", 0, 16, 0, 17],
                      ["Phosphorus", 0, 0, 0, 10], ["Sulfur", 0, 1, 0, 0]]),
     "questions": [
         (CHEM, DATA, "Which sample is most likely a protein?",
          "Sample X: it has nitrogen and sulfur but no phosphorus",
          [("Sample Z: it has a larger share of nitrogen than any other", "Nucleic acids are rich in nitrogen as well. The phosphorus in Z points to one of them."),
           ("Sample W: it has a larger share of oxygen than any other", "Half oxygen and no nitrogen fits a carbohydrate. Every amino acid contains nitrogen."),
           ("Sample Y: it has a larger share of carbon than any other", "Much carbon and hydrogen with little oxygen fits a fat. Every amino acid contains nitrogen.")],
          "Every amino acid has an amine group, so proteins contain nitrogen, and some amino acids contain sulfur. X and Z have nitrogen, but Z has the phosphorus found in every nucleotide."),
         (CHEM, DATA, "The cells are grown for some hours with radioactive phosphate, and the same four molecules are separated. Which will be radioactive?",
          "Only Sample Z",
          [("Samples X and Z", "X has nitrogen in common with Z, not phosphorus."),
           ("Samples W and Y", "These two hold only carbon, hydrogen and oxygen."),
           ("All four samples", "Cells use phosphate in many reactions, but only a molecule that contains phosphorus keeps the label.")],
          "New molecules are built from atoms taken in from outside. The labeled phosphorus ends up in the molecules that contain phosphorus, and here that is Sample Z."),
         (CHEM, DATA, "The cells are moved to a medium with plenty of sugar but no source of nitrogen. Which of the four can they still build entirely from new atoms?",
          "W and Y",
          [("X and Z", "Both contain nitrogen, which the medium lacks."),
           ("W, X and Y", "X is 16% nitrogen, and the medium has none to offer."),
           ("W, X, Y and Z", "Cells rearrange atoms into new molecules. They cannot turn carbon into nitrogen.")],
          "Sugar supplies carbon, hydrogen and oxygen. W and Y hold no other element. X and Z need nitrogen as well."),
     ]},
    {"id": "gain-of-a-seedling", "difficulty": "easy",
     "source": study("Where does a plant come from?",
                     "A student planted a seedling in a pot of dried, weighed soil. For a year she gave it nothing but water. Then she dried and weighed the plant and the soil again.",
                     table("Dry mass (g)", ["", "Start", "One year later"], [["Plant", 3, 85], ["Soil", "5,000", "4,998"]])),
     "questions": [
         (CHEM, DATA, "Where did most of the atoms in the new plant tissue come from?",
          "Carbon dioxide and water",
          [("Minerals and humus in the soil", "The soil lost 2 g while the plant gained 82 g."),
           ("Sunlight absorbed by the leaves", "Light supplies energy for building sugars. It supplies no atoms."),
           ("Oxygen taken in by the roots", "Roots use oxygen in respiration and give off carbon dioxide. That adds no tissue.")],
          "The plant gained 82 g and the soil lost only 2 g. Photosynthesis builds sugars from carbon dioxide and water, and the plant makes its other carbon compounds from them."),
         (CHEM, DATA, "What did the plant most likely take from the 2 g that left the soil?",
          "Ions with nitrogen, phosphorus or sulfur",
          [("Sugars made by decomposers", "A plant makes its own sugars in photosynthesis. Its roots take up water and mineral ions."),
           ("Carbon for its new cell walls", "The carbon in cellulose comes from carbon dioxide in the air."),
           ("Fuel for growing in the dark", "Soil minerals are not a fuel. In the dark a plant respires sugars that it has made.")],
          "Proteins need nitrogen and sulfur, and nucleic acids need nitrogen and phosphorus. Air and water do not supply these in a form the plant can use, so its roots take them up as ions."),
         (CHEM, IDEA, "Another seedling grows in soil with no phosphate. Once its own stores are used up, what will it be unable to build?",
          "DNA and the phospholipids of membranes",
          [("Cellulose and starch for its cells", "These contain only carbon, hydrogen and oxygen."),
           ("The amino acids of its many enzymes", "Amino acids need nitrogen, and two of them need sulfur. None needs phosphorus."),
           ("The oils that are stored in its seeds", "Oils contain only carbon, hydrogen and oxygen.")],
          "Phosphorus is part of every nucleotide and of the head of every phospholipid. Without it the cells cannot copy their DNA or enlarge their membranes, and growth stops."),
     ]},
    # 1.4 carbohydrates
    {"id": "chains-and-branches", "difficulty": "medium",
     "source": study("Chains and branches",
                     "Three polymers of glucose, A, B and C, were mixed with the same enzyme in water. The enzyme cuts glucose off the free ends of a chain. All tubes held the same mass of polymer.",
                     table("Branches in every 100 units, and glucose set free in ten minutes (mg)", ["", "Branches", "Glucose"], [["A", 0, 2], ["B", 4, 15], ["C", 10, 38]])),
     "questions": [
         (CHEM, DATA, "What best explains the results?",
          "A branched polymer has more ends at which the enzyme can work",
          [("A branched polymer holds more glucose in every milligram", "All three are made of glucose units, and the tubes held equal masses."),
           ("A branched polymer is held together by weaker bonds", "In all three, the units are joined by covalent bonds."),
           ("A branched polymer is made of several kinds of sugar", "The text says that all three are polymers of glucose.")],
          "Each branch adds a free end. The more ends there are, the more enzyme molecules can cut at the same time."),
         (CHEM, IDEA, "What happens to water in these tubes?",
          "It is used up, with one molecule going into each bond that is cut",
          [("It is set free, one molecule for each bond that is cut", "Water is set free when units are joined, in dehydration synthesis."),
           ("It stays as it was, because it is only the solvent here", "The parts of a water molecule become part of the two pieces."),
           ("It is split into hydrogen and oxygen gas by the enzyme", "No gas forms. The H and the OH of water are added to the two pieces.")],
          "This is hydrolysis. A water molecule is added at each bond that is broken: H goes to one piece and OH to the other."),
         (CHEM, IDEA, "Which polymer would suit an animal that needs glucose in its blood within seconds of an alarm?",
          "C, because its many ends release glucose fast",
          [("A, because its long chains keep the glucose safe", "A releases the least glucose in ten minutes."),
           ("B, because it lies between the other two in all ways", "B releases less than half as much as C in the same time."),
           ("A, because a chain with no branches is easier to cut", "The enzyme cuts only at the ends, and A has the fewest of them.")],
          "Animals store glucose as glycogen, which is highly branched. Many ends mean that much glucose can be set free, or stored again, in a short time."),
     ]},
    # 1.5 lipids and 2.3 the membrane
    {"id": "cold-water-tails", "difficulty": "medium",
     "source": table("Four fatty acids, each with 18 carbon atoms", ["Acid", "Double bonds", "Melts (°C)"],
                     [["A", 0, 69], ["B", 1, 13], ["C", 2, "−5"], ["D", 3, "−11"]]),
     "questions": [
         (CHEM, DATA, "What explains the trend in the table?",
          "Each double bond bends the chain, so the molecules pack less closely",
          [("Each double bond adds hydrogen atoms, so the molecules become heavier", "A double bond means fewer hydrogen atoms, and heavier molecules would melt at a higher temperature."),
           ("Each double bond makes the chain polar, so the molecules dissolve in water", "A chain with double bonds is still made of carbon and hydrogen, and it is still nonpolar."),
           ("Each double bond is easily broken by heat, so the chain falls into pieces", "Melting separates molecules from one another. It breaks no bonds inside them.")],
          "Straight, saturated chains lie close together and hold one another firmly. A double bond puts a kink in the chain. The molecules lie farther apart, and less heat is needed to separate them."),
         (CHEM, DATA, "Which of the four are liquid at 20°C?",
          "B, C and D",
          [("A only", "A melts at 69°C, so at 20°C it is still solid."),
           ("C and D only", "B melts at 13°C, which is below 20°C."),
           ("All four", "A melts only at 69°C.")],
          "A substance is liquid above its melting point. 20°C is above 13°C, −5°C and −11°C, but not above 69°C."),
         (MEMB, IDEA, "Fish of one species were kept for a month at 25°C or at 5°C. Tests showed that their cell membranes were equally fluid. Which change in the fish kept at 5°C would explain this?",
          "More of their phospholipid tails had double bonds",
          [("More of their phospholipid tails were saturated", "Saturated tails pack closely, so in the cold the membranes would have stiffened."),
           ("The phospholipid heads had turned toward the inside", "The polar heads face the water on both sides of the membrane, at any temperature."),
           ("The phospholipid tails had been joined to one another", "Tails that are joined cannot slide past one another, and the membrane would be stiffer.")],
          "Cold makes a membrane less fluid. Tails with more double bonds pack less closely, which makes up for the cold."),
     ]},
]

CELL = [
    # 2.3 the fluid mosaic model
    {"id": "fused-cells", "difficulty": "medium",
     "source": study("Red and green",
                     "A researcher labeled the surface proteins of some cells red and those of other cells green. She fused each red cell with a green one. At first every fused cell had a red half and a green half. She checked the cells again and again.",
                     table("Fused cells in which the colors had mixed (%)", ["Minutes", "At 37°C", "At 4°C"], [[0, 0, 0], [10, 35, 0], [20, 70, 1], [40, 97, 2]])),
     "questions": [
         (MEMB, DATA, "Which conclusion do the results at 37°C support?",
          "Proteins can drift sideways within a membrane",
          [("Proteins flip from one side of a membrane to the other", "The labels stayed visible on the outer surface. Nothing here shows a protein changing sides."),
           ("New proteins keep replacing the old ones in a membrane", "New proteins would carry no label. The colors would fade, not mix."),
           ("Proteins stay in place while the lipids move around them", "Then the red half would have stayed red.")],
          "The labeled proteins spread from their own half over the whole cell. That fits the fluid mosaic model, in which proteins and lipids move about within the membrane."),
         (MEMB, DATA, "Why did the colors hardly mix at 4°C?",
          "The lipids were packed closely, and the membrane was less fluid",
          [("The labeled proteins had been denatured and had left the membrane", "The colors were still there, each in its own half."),
           ("The cells had stopped making new proteins for their membranes", "The experiment follows proteins that were in the membrane from the start."),
           ("The phospholipids had been broken down into separate fatty acids", "Without its phospholipids the cell would have fallen apart.")],
          "In the cold, molecules move slowly and the fatty acid tails lie close together. Proteins in a stiffer membrane hardly drift."),
         (MEMB, IDEA, "The experiment is repeated at 37°C with a poison that stops cells from making ATP. The colors mix as fast as before. What does this add to the conclusion?",
          "The proteins move by diffusion, which takes no energy from the cell",
          [("The proteins are pulled along fibers by motor proteins of the cell", "Motor proteins need ATP, so the poison would have stopped the mixing."),
           ("The poison made the membrane more fluid than it had been before", "Then the colors would have mixed faster than before."),
           ("The cells need no energy to make new proteins for the membrane", "Making proteins does need energy. No new proteins were followed here.")],
          "If the cell had to spend energy to move the proteins, the poison would have slowed the mixing. It did not, so the movement is passive."),
     ]},
    # 2.9 compartments
    {"id": "enzymes-out-of-place", "difficulty": "hard",
     "source": study("Enzymes out of place",
                     "A student opened cells so gently that their lysosomes stayed whole. She burst the lysosomes in half of the sample with a detergent. Then she mixed each half with a protein, at two pH values, and measured how fast the protein was digested.",
                     table("Protein digested (mg per hour)", ["Lysosomes", "At pH 7.2", "At pH 4.8"], [["Whole", 0.1, 0.2], ["Burst", 0.9, "12.0"]])),
     "questions": [
         (CELLS, DATA, "Why did the whole lysosomes digest so little of the protein, even at pH 4.8?",
          "Their membranes kept the enzymes and the protein apart",
          [("Their enzymes had been denatured when the cells were opened", "The same lysosomes digested 12.0 mg an hour once they were burst, so their enzymes worked."),
           ("Their enzymes are not made until a lysosome has burst", "Digestion began as soon as they burst. The enzymes were inside all along."),
           ("Their membranes let the protein in but not the products out", "If the protein had entered, it would have been digested there.")],
          "The enzymes were present and active, as the burst sample shows. In whole lysosomes a membrane separated them from the protein."),
         (CELLS, DATA, "The cytosol has a pH of about 7.2. What do the data suggest would happen in a cell if one lysosome leaked?",
          "Some digestion, but far slower than inside a lysosome",
          [("No digestion, since the enzymes work only inside a membrane", "The burst lysosomes digested 0.9 mg an hour at pH 7.2."),
           ("Digestion about as fast as it is inside a whole lysosome", "At pH 7.2 the rate is 0.9 mg an hour, against 12.0 at pH 4.8."),
           ("Faster digestion, since the cytosol holds much more protein", "The rate depends on the pH as well, and pH 7.2 is far from the best for these enzymes.")],
          "At pH 7.2 the free enzymes worked at 0.9 ÷ 12.0, or less than a tenth, of their rate at pH 4.8. The pH of the cytosol gives a cell some protection."),
         (CELLS, IDEA, "Which advantage of having compartments does this experiment illustrate?",
          "Reactions that need different conditions can run in one cell at the same time",
          [("Reactions inside a compartment can run without the help of any enzymes at all", "The digestion here depended on enzymes. The compartment gave them the right pH."),
           ("A cell that has compartments needs less energy than a cell of the same size without", "The experiment measured digestion, not the use of energy."),
           ("A substance can leave a compartment without having to cross a membrane first", "The membrane is what kept the enzymes in.")],
          "Digestion runs in the acid inside a lysosome while other reactions run near pH 7 in the cytosol. A membrane keeps the two from interfering with each other."),
     ]},
    # 2.10 endosymbiosis
    {"id": "a-cell-within-a-cell", "difficulty": "medium",
     "source": table("Three places where proteins are made: 1, a bacterium; 2, the mitochondria of a mouse cell; 3, the cytosol of the same cell", ["", "1", "2", "3"],
                     [["DNA", "circle", "circle", "none"], ["Ribosomes", "small", "small", "large"], ["Drug X", "stops", "stops", "goes on"], ["Splits in two", "yes", "yes", "–"]]),
     "questions": [
         (CELLS, DATA, "“Drug X” shows whether proteins are still made when an antibiotic is added. Which claim does the table support?",
          "Mitochondria descend from bacteria that once lived freely on their own",
          [("Bacteria descend from mitochondria that escaped from animal cells", "Bacteria are far older than animal cells. The likeness points to a shared origin, not to an escape."),
           ("Mitochondria are infections that this mouse caught during its life", "Mitochondria are inherited, and almost every eukaryote has them."),
           ("Mitochondria are pieces of the nucleus that broke off in the past", "The DNA in the nucleus is in linear chromosomes. That of mitochondria is a circle, as in bacteria.")],
          "In its DNA, its ribosomes, its response to the drug and the way it multiplies, a mitochondrion is like a bacterium and unlike the cell around it. This supports endosymbiosis."),
         (CELLS, IDEA, "Mitochondria have two membranes. How does endosymbiosis explain this?",
          "The inner one was the membrane of the bacterium that was taken in",
          [("One is for making ATP and one is for making proteins and lipids", "This says what a membrane might do, not where it came from. Proteins are made on ribosomes."),
           ("One was added when the cell first moved from water onto the land", "Mitochondria are far older than the first plants and animals on land."),
           ("One is left over from the last time that the mitochondrion divided", "When a mitochondrion divides, both of its membranes divide.")],
          "The bacterium brought a membrane of its own, which became the inner one. It still makes ATP with an H⁺ gradient, as the membrane of a bacterium does. Whether the outer one came from the host cell or from the bacterium as well is still debated."),
         (CELLS, IDEA, "Which further finding would support the idea most directly?",
          "The genes of mitochondria resemble those of certain living bacteria",
          [("The cells of muscle hold more mitochondria than the cells of skin do", "This fits the need for ATP. It says nothing about origins."),
           ("The proteins of mitochondria are partly coded by genes in the nucleus", "This is so, but by itself it could fit other explanations as well."),
           ("The outer membrane of mitochondria is smoother than the inner one is", "This concerns their work, not their origin.")],
          "Similar DNA sequences are strong evidence of descent. The genes of mitochondria are closer to those of one group of bacteria than to the genes in the nucleus."),
     ]},
    {"id": "folds-and-atp", "difficulty": "easy",
     "source": table("Mitochondria from three tissues of one animal: area of the inner membrane (µm²) and ATP made (units per minute) for each cubic micrometer",
                     ["Tissue", "Membrane", "ATP"], [["Skin", 11, 9], ["Liver", 24, 21], ["Flight muscle", 58, 50]]),
     "questions": [
         (CELLS, DATA, "Which is the best explanation of the pattern in the table?",
          "More folds hold more of the proteins that make ATP",
          [("More folds leave more room in the matrix for storing sugar", "Folds take up room in the matrix, and mitochondria do not store sugar."),
           ("More folds let glucose be split within the mitochondrion", "Glucose is split into pyruvate in the cytosol, whatever the shape of the membrane."),
           ("More folds let the blood deliver oxygen to the cell faster", "The shape of a membrane inside a mitochondrion does not affect the flow of blood.")],
          "The electron transport chain and ATP synthase sit in the inner membrane. A folded membrane has more area for them, so ATP is made faster."),
         (CELLS, IDEA, "In a mutant animal the inner membrane of every mitochondrion is smooth. The outer membrane is normal. What is most likely to change in its flight muscle?",
          "The cells make less ATP, and the muscle tires sooner",
          [("The cells can no longer carry out any glycolysis", "Glycolysis takes place in the cytosol and does not need the inner membrane."),
           ("The cells make more ATP, as electrons have less far to go", "A smooth membrane has room for fewer transport chains, so less ATP is made."),
           ("The cells lose the DNA that their mitochondria contain", "That DNA is in the matrix. The shape of the membrane does not remove it.")],
          "Without folds there is much less inner membrane, with fewer transport chains and less ATP synthase. The muscle runs short of ATP."),
         (CELLS, IDEA, "Which structure depends on a large area of membrane in the same way?",
          "The stacked thylakoids of a chloroplast",
          [("The cellulose wall of a leaf cell", "A cell wall gives support. It is not a membrane, and no reactions of this kind take place on it."),
           ("The ribosomes of a bacterial cell", "Ribosomes are made of RNA and protein and have no membrane."),
           ("The DNA in the nucleus of a cell", "DNA is a molecule that stores information. It is not a membrane.")],
          "The light reactions take place in the thylakoid membranes. Stacks of them give chlorophyll and the transport chains more room."),
     ]},
]

# ------------------------------------------------------------------- Units 3 and 4: energy, signals

ENERGETICS = [
    # 3.3 cellular energy
    {"id": "running-down", "difficulty": "hard",
     "source": study("When the ATP runs out",
                     "Cells in a dish were given a poison that stops all production of ATP. The “K⁺ ratio” is the concentration of potassium ions inside the cells divided by the concentration outside.",
                     table("After the poison (ATP and living cells in %)", ["Minutes", "ATP", "K⁺ ratio", "Alive"], [[0, 100, 30, 99], [10, 35, 17, 98], [20, 8, 6, 80], [40, 1, 1.4, 12]])),
     "questions": [
         (ENERGY, DATA, "Which explains the change in the K⁺ ratio?",
          "K⁺ leaks out down its gradient, and the pump that brings it back needs ATP",
          [("K⁺ is used up as a fuel by the cells once they have no more ATP to split", "Ions are not a fuel. Cells get energy from molecules such as sugars and fats."),
           ("K⁺ loses its charge without ATP, and then it can pass through the lipids", "Potassium in water stays an ion whether or not there is ATP."),
           ("K⁺ is pumped out of the cells by the same protein that made their ATP", "The enzyme that makes ATP uses H⁺, and the poison has stopped it.")],
          "A gradient is a form of order, and it runs down by itself. The sodium-potassium pump keeps it up by splitting ATP. When ATP is gone, K⁺ spreads until the two sides are nearly equal."),
         (ENERGY, IDEA, "A classmate says that living cells break the second law of thermodynamics, because they stay so well ordered. Which is the best reply?",
          "Cells take in energy to stay ordered, and they give off heat to their surroundings",
          [("Cells are too small for the laws of thermodynamics to have any effect on them", "The laws hold for a cell as for anything else. The poisoned cells show what happens without energy."),
           ("Cells create new energy in their mitochondria, which makes up for the lost order", "Mitochondria change the form of energy. No cell creates it, which would break the first law."),
           ("Cells keep all of the energy that they take in, so that none of it is lost as heat", "Every transfer of energy in a cell loses some as heat.")],
          "Order inside a cell is paid for with energy from outside. The heat and waste that the cell gives off raise the disorder around it by more. When the supply of energy stops, order is lost and the cell dies."),
         (ENERGY, DATA, "In a second dish the poison is washed out after 10 minutes, and the cells are given fuel. What should happen next?",
          "ATP rises first, and then the K⁺ ratio climbs back toward 30",
          [("The K⁺ ratio climbs first, and the gradient then makes ATP rise", "The pump that builds the K⁺ gradient needs ATP before it can work."),
           ("ATP rises, but the K⁺ ratio stays at 17, because the ions are lost", "The ions are still in the fluid outside, and a working pump can bring them back."),
           ("Both keep falling, because 10 minutes without ATP kills the cells", "At 10 minutes 98% of the cells were alive.")],
          "Fuel lets the cells make ATP again. With ATP the pump works, and it moves K⁺ back in against its gradient."),
     ]},
    {"id": "one-fuel-two-ways", "difficulty": "medium",
     "source": table("What becomes of the energy in one mole of glucose, burned in air or used by cells (kJ, rounded)", ["", "Burned", "In cells"],
                     [["Released in all", "2,800", "2,800"], ["Kept in ATP", 0, 900], ["Given off as heat", "2,800", "1,900"], ["Steps", "one", "over 20"]]),
     "questions": [
         (ENERGY, DATA, "What do cells gain by breaking down glucose in many steps?",
          "Each step releases an amount of energy small enough to be captured",
          [("The many steps release more energy in all than a flame does", "The table shows the same total, 2,800 kJ, for both."),
           ("Each step adds a little new energy that was not in the glucose", "Energy is not created. All of it was in the glucose and the oxygen."),
           ("The many steps keep any of the energy from being lost as heat", "Cells still give off 1,900 kJ of the 2,800 as heat.")],
          "A flame releases everything at once, as heat. In a cell the product of one step is the starting material of the next, and small amounts of energy are passed on to ATP and to electron carriers."),
         (ENERGY, DATA, "About what percent of the energy released do the cells keep in ATP?",
          "32%",
          [("47%", "That is 900 out of 1,900. Divide by all of the energy released."),
           ("68%", "That is the share given off as heat."),
           ("9%", "Check the division: 9% of 2,800 kJ is only 252 kJ.")],
          "900 ÷ 2,800 = 0.32. The other 68% leaves as heat, which is one reason that a working muscle is warm."),
         (ENERGY, IDEA, "ATP links reactions that release energy to processes that need it. Which is an example?",
          "ATP is split, and sodium ions are moved out of a cell against their gradient",
          [("Oxygen diffuses into a cell, and carbon dioxide diffuses out of the same cell", "Both gases move down their own gradients. No energy is passed from one to the other."),
           ("Water enters a cell by osmosis, and the pressure on the cell wall goes up", "Water moves down its potential without any energy from ATP."),
           ("A substrate binds to an enzyme, and the product leaves the active site", "An enzyme speeds up a reaction. Binding and release do not need ATP by themselves.")],
          "Moving ions against their gradient needs energy, and splitting ATP releases it. The pump protein does both at once, which is what coupling means."),
     ]},
    {"id": "an-old-pathway", "difficulty": "medium",
     "source": table("An enzyme of glycolysis in five species: amino acids that match the enzyme of Species 1 (%)", ["Species", "Domain", "Match (%)"],
                     [[1, "Bacteria", 100], [2, "Bacteria", 71], [3, "Archaea", 38], [4, "Eukarya", 46], [5, "Eukarya", 44]]),
     "questions": [
         (ENERGY, DATA, "What do the data suggest about this enzyme?",
          "An ancestor shared by all five species already had it",
          [("Each of the three domains evolved it separately", "Enzymes with separate origins would not have 38% or more of their amino acids in common."),
           ("Eukaryotes had it first and passed it to bacteria", "Nothing in the table shows a transfer. The two bacteria differ from both eukaryotes."),
           ("Only species that live without oxygen need to have it", "The table says nothing about oxygen, and glycolysis comes first with or without it.")],
          "The enzyme is found in all three domains, and its sequences are far more alike than chance allows. The simplest explanation is that all five species inherited it. Glycolysis is older than the split between the domains."),
         (ENERGY, IDEA, "In Species 3 the enzyme differs from that of Species 1 in 62% of its amino acids, and yet it carries out the same reaction. What is the most likely reason?",
          "The part that binds the substrate has changed very little",
          [("The substrate is a different molecule in Species 3", "It is the same reaction, so the substrate is the same."),
           ("The active site has no part in how an enzyme works", "The active site is where the substrate binds and reacts."),
           ("The genes are the same, and only the proteins differ", "The gene sets the order of the amino acids. If the proteins differ, so do the genes.")],
          "Changes in the active site usually spoil an enzyme, so selection removes them. Changes elsewhere may do little harm and add up over time."),
         (ENERGY, IDEA, "Which finding would best support the idea that making ATP with an H⁺ gradient is just as old?",
          "ATP synthases of similar structure in all three domains",
          [("Mitochondria in the cells of almost every eukaryote", "This concerns one domain only. Bacteria and archaea have no mitochondria."),
           ("A larger yield of ATP with oxygen than without oxygen", "A higher yield shows that the pathway is useful, not that it is old."),
           ("Oxygen in the air that comes from plants and from algae", "This tells where the oxygen comes from, not when ATP synthase arose.")],
          "A feature that all three domains share, and that is alike in detail, was most likely present in their last common ancestor."),
     ]},
]

SIGNALS = [
    # 4.1 contact, local signals
    {"id": "touch-or-not", "difficulty": "medium",
     "source": study("Does it take contact?",
                     "Cells of type A can switch on cells of type B and cells of type C. A researcher grew type A with each of them in three ways. The filter had pores that let molecules through but not cells.",
                     table("Cells of type B or C that were switched on (%)", ["Arrangement", "Type B", "Type C"], [["Touching A cells", 81, 79], ["Filter between", 3, 77], ["No A cells", 2, 3]])),
     "questions": [
         (SIGNAL, DATA, "How do A cells most likely signal to B cells?",
          "Through surface molecules of cells that touch",
          [("Through a molecule released into the fluid", "It would have passed through the filter, but then only 3% of the B cells were switched on."),
           ("Through a hormone carried in the bloodstream", "There is no blood in the dish, and a dissolved hormone would have passed through the filter."),
           ("Through a second messenger that leaves A cells", "A second messenger such as cyclic AMP carries a signal within a cell.")],
          "B cells respond when A cells touch them and not when a filter keeps the cells apart. The signal needs direct contact."),
         (SIGNAL, DATA, "What does the row “No A cells” show?",
          "Few B or C cells switch on without a signal from A",
          [("B and C cells can switch each other on in the dish", "Neither type was grown with the other."),
           ("The filter by itself keeps cells from responding", "There was no filter in this row, and C cells responded well through one."),
           ("A cells release their signal only when they are alone", "This row has no A cells, so it says nothing about what A cells release.")],
          "It is the control. Only 2% or 3% of the cells were on without A cells, so the high values in the other rows are due to a signal from A."),
         (SIGNAL, IDEA, "Mutant C cells do not switch on, even next to normal A cells. Which defect could explain this?",
          "A receptor whose binding site has changed shape",
          [("A signal molecule that A cells no longer make", "The A cells are normal, so they do make it."),
           ("A filter with pores that are much too small", "These cells are beside the A cells, with no filter between."),
           ("An extra copy of the gene for the signal", "More signal would not stop a cell from responding.")],
          "The signal arrives, but the mutant does not react to it. If the receptor cannot bind the signal, nothing inside the cell is set in motion."),
     ]},
]

# ------------------------------------------------------------------- Unit 5: meiosis, environment

HEREDITY = [
    # 5.1 meiosis
    {"id": "two-kinds-of-division", "difficulty": "hard",
     "source": table("DNA in one cell (picograms), for two kinds of dividing cell from the same animal", ["Stage", "Kind 1", "Kind 2"],
                     [["Before copying", 4, 4], ["After copying", 8, 8], ["After division 1", 4, 4], ["After division 2", "none", 2]]),
     "questions": [
         (HERED, DATA, "Which cells are going through meiosis, and how can you tell?",
          "Kind 2, because two divisions follow a single copying of the DNA",
          [("Kind 2, because the DNA is copied before the cells begin to divide", "Kind 1 copies its DNA before it divides as well."),
           ("Kind 1, because each new cell has as much DNA as the cell it came from", "That is the result of mitosis: 4 pg before and 4 pg after."),
           ("Kind 1, because its cells divide once and then stop dividing for good", "One division after the copying fits mitosis. Meiosis has two.")],
          "Both kinds copy their DNA once. Kind 2 then divides twice, so each cell ends with half of the starting amount, 2 pg. That is meiosis."),
         (HERED, DATA, "Before its DNA is copied, a body cell of this animal has 12 chromosomes. What does a Kind 2 cell hold just after the first division?",
          "6 chromosomes, each made of two chromatids",
          [("6 chromosomes, each made of one chromatid", "That is the state after the second division, when a cell has 2 pg of DNA."),
           ("12 chromosomes, each made of one chromatid", "That is a body cell before its DNA is copied."),
           ("12 chromosomes, each made of two chromatids", "That is a cell after its DNA is copied and before it divides, with 8 pg.")],
          "The first division of meiosis separates homologous pairs, so the number of chromosomes is halved to 6. The sister chromatids are still joined, which is why the cell holds 4 pg and not 2."),
         (HERED, IDEA, "Which event takes place in Kind 2 cells and not in Kind 1 cells?",
          "Homologous chromosomes pair up along their length",
          [("Sister chromatids are pulled to opposite poles", "This happens in mitosis and in the second division of meiosis."),
           ("The nuclear envelope breaks down for a time", "This happens in both kinds of division."),
           ("Spindle fibers become attached to chromosomes", "Both kinds of division use a spindle.")],
          "Homologous chromosomes pair in the first division of meiosis, where they can cross over. In mitosis each chromosome lines up on its own."),
     ]},
    # 5.5 environment and phenotype
    {"id": "one-shrub-three-soils", "difficulty": "easy",
     "source": study("One shrub, three soils",
                     "A gardener took 60 cuttings from one hydrangea bush and planted 20 of them in each of three soils. All of the plants got the same light, water and fertilizer.",
                     table("Color of the flowers", ["pH of the soil", "Color"], [["5.0", "blue"], ["6.0", "purple"], ["7.5", "pink"]])),
     "questions": [
         (HERED, DATA, "Why did all of the cuttings come from a single bush?",
          "So that the plants differed in their soil and not in their genotype",
          [("So that the plants would all have flowers of the same color", "Their flowers came out in three colors."),
           ("So that the plants could be compared with ones grown from seed", "No plants were grown from seed in this experiment."),
           ("So that the soil would have the same pH for all of the plants", "The gardener chose soils of different pH on purpose.")],
          "Cuttings of one bush have the same genotype. If their flowers differ, the cause must be something in their surroundings, here the soil."),
         (HERED, DATA, "What do the results show?",
          "One genotype can produce different phenotypes",
          [("The soils caused mutations in a gene for color", "A mutation would be a rare, chance event, not the same change in all 20 plants of a soil."),
           ("The cuttings had different alleles for flower color", "They all came from one bush, so their alleles are the same."),
           ("Genes have no effect on the color of the flowers", "The genotype allows blue, purple and pink. It does not allow every color.")],
          "All 60 plants share a genotype, and the color depended on the pH of the soil. This is called phenotypic plasticity."),
         (HERED, IDEA, "A cutting with pink flowers is moved into the soil of pH 5.0. What is the best prediction for the flowers that open the next year?",
          "They will be blue",
          [("They will still be pink", "The color is not fixed in the plant. It depends on the soil."),
           ("Half blue and half pink", "That treats soil as if it were a parent in a cross."),
           ("They will all be white", "Nothing suggests that a move destroys the pigment.")],
          "Its genotype is the same as that of the plants with blue flowers. In the same soil it should give the same color."),
     ]},
    {"id": "warm-nests", "difficulty": "medium",
     "source": study("Warm nests",
                     "In some turtles, sex is not decided by chromosomes. Biologists collected eggs of one such species from 40 nests, mixed them and divided them by chance among five incubators.",
                     table("Hatchlings that were female (%)", ["Temperature (°C)", "Female (%)"], [[26, 0], [28, 8], [29, 51], [30, 93], [32, 100]])),
     "questions": [
         (HERED, DATA, "Which is the null hypothesis of this experiment?",
          "Temperature has no effect on the percent of hatchlings that are female",
          [("Eggs kept at a higher temperature give a higher percent of females", "This is a prediction that the biologists might test against the null hypothesis."),
           ("Eggs from different nests give different percents of female hatchlings", "The eggs were mixed, so the experiment does not compare nests."),
           ("Half of the hatchlings will be female at a temperature close to 29°C", "This describes one result. A null hypothesis says that the factor under test makes no difference.")],
          "A null hypothesis states that the independent variable, here temperature, has no effect on what is measured. The data give good reason to reject it."),
         (HERED, DATA, "Why were the eggs mixed before they were divided?",
          "So that a difference between nests could not explain the results",
          [("So that every incubator would yield as many males as females", "The incubators gave anything from 0% to 100% females."),
           ("So that all of the eggs in an incubator had the same genotype", "Mixing eggs from 40 nests does the opposite."),
           ("So that all of the eggs would hatch on about the same day", "Mixing does not change how long an egg takes to hatch.")],
          "If one incubator had held eggs from only a few nests, their parents and not the temperature might have caused the result. Chance spreads such differences over all five groups."),
         (HERED, IDEA, "Nests on one beach now stay near 29°C and are expected to warm to 31°C. What is the most direct risk for this population?",
          "Few males will hatch, and in time females may lack mates",
          [("Few females will hatch, and fewer eggs will then be laid", "Warmer eggs give more females, not fewer."),
           ("The eggs will change their genotypes to suit the new heat", "Eggs do not change their genotypes in response to a need."),
           ("The sex chromosomes of many hatchlings will be damaged", "In this species sex is not decided by chromosomes.")],
          "At 30°C, 93% of the hatchlings were female, and at 32°C all of them were. At 31°C almost no males would hatch."),
     ]},
]

# ------------------------------------------------------------------- Unit 6: genes

GENES = [
    # 6.1 DNA and RNA structure
    {"id": "four-kinds-of-genome", "difficulty": "medium",
     "source": study("Four kinds of genome",
                     "Nucleic acids were taken from a bacterium, from yeast, which is a eukaryote, and from a virus. Two of the four samples came from the same kind of cell.",
                     table("Molecules in one cell or virus", ["", "P", "Q", "R", "S"],
                           [["Number", 1, 16, 1, "many"], ["Shape", "circle", "lines", "line", "circles"], ["Strands", 2, 2, 1, 2], ["Histones", "no", "yes", "no", "no"], ["T or U", "T", "T", "U", "T"]])),
     "questions": [
         (EXPR, DATA, "Which sample comes from the nucleus of a yeast cell?",
          "Sample Q, because its DNA is linear and wound on histones",
          [("Sample P, because its DNA has two strands and all four bases", "Bacterial DNA has two strands and the same four bases as well."),
           ("Sample R, because its molecule is a line and not a closed circle", "R contains U, so it is RNA. The chromosomes in a nucleus are DNA."),
           ("Sample S, because it has several molecules and not only one", "Many circles without histones do not fit the chromosomes of a nucleus.")],
          "The chromosomes of eukaryotes are several linear molecules of DNA, packed around histone proteins. The main chromosome of a bacterium is usually one circle."),
         (EXPR, DATA, "What is Sample S most likely to be?",
          "Plasmids, which one bacterium can pass on to another",
          [("Messenger RNA, copied from the genes in Sample P", "S contains T and has two strands, so it is DNA."),
           ("Chromosomes of the virus, ready to enter a new cell", "The virus is the source of the single-stranded RNA in Sample R."),
           ("Pieces of a chromosome that ligase has not yet joined", "Such pieces would be lines. These are closed circles.")],
          "Plasmids are small circles of DNA apart from the main chromosome. P and S both fit a bacterium: the one circle is its chromosome, and the many others are plasmids."),
         (EXPR, DATA, "In Sample R, 30% of the bases are A. Can the percent of U be worked out from this?",
          "No, because the A and U of a single strand need not be equal",
          [("Yes, it is 30%, because each A must be paired with one U", "That holds for a double strand. R has one strand."),
           ("Yes, it is 20%, because A and U together make up one half", "A and G would make up half in a double strand. Neither rule holds for a single one."),
           ("No, because U is found in proteins and not in nucleic acids", "U is one of the four bases of RNA, and the table lists it.")],
          "Equal amounts of A and U (or T) follow from pairing between two strands. In a single strand the bases can occur in any proportion."),
     ]},
    {"id": "cut-between-the-beads", "difficulty": "hard",
     "source": study("Cutting DNA with its proteins on",
                     "An enzyme cuts DNA wherever it can reach it. Researchers added it for one minute to yeast DNA with its proteins, to yeast DNA from which the proteins had been removed, and to the DNA of a bacterium. Then they sorted the pieces by length.",
                     table("Length of the pieces (base pairs)", ["Sample", "Pieces"],
                           [["Yeast, with proteins", "165, 330, 495"], ["Yeast, proteins gone", "every length"], ["Bacterium", "every length"]])),
     "questions": [
         (EXPR, DATA, "Why do the pieces in the first sample come in multiples of 165 base pairs?",
          "The DNA wound around histones is shielded, and the enzyme cuts between them",
          [("The enzyme recognizes a sequence that occurs once in every 165 base pairs", "Then yeast DNA without proteins would be cut in the same way."),
           ("The genes of yeast are 165 base pairs long, and the enzyme cuts between genes", "Without proteins the same genes gave pieces of every length."),
           ("The DNA polymerase of yeast stops and starts again after 165 base pairs", "No DNA was being copied. The same DNA without proteins shows no such pattern.")],
          "Each spool of histones protects a stretch of DNA of about the same length. The enzyme reaches only the short links between spools, so a piece holds one spool, or two, or three."),
         (EXPR, DATA, "What does the second sample show?",
          "The pattern depends on the proteins and not on the DNA sequence",
          [("The enzyme is not able to cut the DNA of yeast without proteins", "It did cut it, into pieces of every length."),
           ("The DNA of yeast has the same sequence as that of a bacterium", "Pieces of every length show where cuts can fall, not what the sequence is."),
           ("The proteins of yeast are needed to join the strands of its DNA", "The two strands are held by hydrogen bonds between bases.")],
          "It is a control. The DNA is the same as in the first sample, and only the proteins are missing. The regular pieces disappear with them."),
         (EXPR, IDEA, "In the first sample, DNA with genes that are being transcribed was cut much sooner than the rest. What is the best explanation?",
          "Chemical changes to its histones have loosened the packing",
          [("Its bases have been changed so that they code for new proteins", "Transcription copies a gene. It does not change its bases."),
           ("Its two strands have separated along the whole chromosome", "RNA polymerase opens only a short stretch at a time."),
           ("Its genes have moved from the chromosomes onto plasmids", "Genes are transcribed where they lie, on the chromosome.")],
          "RNA polymerase, like the enzyme, must be able to reach the DNA. Cells loosen or tighten the packing by adding chemical groups to histones, which is one way of regulating genes."),
     ]},
    # 6.2 replication
    {"id": "pieces-left-unjoined", "difficulty": "medium",
     "source": study("Pieces left unjoined",
                     "Bacteria that were copying their DNA got labeled nucleotides for ten seconds, so that only the newest DNA carried the label. After ten seconds, and again after ten minutes, researchers measured how much of the label was in short pieces of DNA.",
                     table("Label in short pieces (%)", ["Time", "Normal", "Mutant"], [["10 seconds", 50, 50], ["10 minutes", 1, 49]])),
     "questions": [
         (EXPR, DATA, "Which enzyme most likely does not work in the mutant?",
          "Ligase",
          [("Helicase", "Without it the strands would not open, and little new DNA would be made at all."),
           ("DNA polymerase", "The mutant made new DNA. What it could not do was join the pieces."),
           ("RNA polymerase", "This enzyme makes RNA from genes. It does not join pieces of DNA.")],
          "In normal cells the short pieces are soon joined into long strands. In the mutant they stay short. Ligase is the enzyme that joins them."),
         (EXPR, DATA, "Why is about half of the new DNA made in short pieces at first, even in normal cells?",
          "One new strand has to be built away from the fork, a piece at a time",
          [("One old strand is cut to pieces by helicase as the helix is opened", "Helicase separates the strands. It does not cut them, and the label is in new DNA."),
           ("One new strand needs RNA primers, and the other can start without them", "DNA polymerase needs a primer on both strands."),
           ("One half of the genes is copied first, and the other half ten minutes later", "Both old strands are copied at the same fork, at the same time.")],
          "DNA polymerase adds nucleotides only to a 3' end. One new strand can follow the opening fork without a break. The other runs the opposite way and is made in short pieces."),
         (EXPR, IDEA, "A drug stops topoisomerase in normal bacteria. What happens at the replication fork?",
          "The DNA ahead of it twists up tighter, until the fork stops",
          [("The DNA behind it loses its primers, and the pieces drift off", "Topoisomerase does not act on primers, and new pieces are paired with an old strand."),
           ("The two new strands are both built from the 3' to the 5' end", "DNA polymerase can add nucleotides only to a 3' end, with or without the drug."),
           ("The two old strands pair with each other again right behind it", "Behind the fork each old strand is already paired with new DNA.")],
          "Opening the helix twists the DNA ahead of the fork. Topoisomerase relaxes it. Without it the strain builds up, and helicase cannot go on."),
     ]},
    # 6.3 the ends of an mRNA
    {"id": "ends-of-a-message", "difficulty": "medium",
     "source": study("The two ends of a message",
                     "Four versions of the mRNA for one protein were put into egg cells in equal amounts. The half-life is the time in which half of the mRNA is broken down.",
                     table("Half-life (minutes) and protein made in six hours (units)", ["mRNA", "Half-life", "Protein"], [["Cap and tail", 240, 100], ["Tail only", 210, 9], ["Cap only", 35, 14], ["Neither", 25, 1]])),
     "questions": [
         (EXPR, DATA, "What do the half-lives show about the poly-A tail?",
          "It keeps the mRNA from being broken down quickly",
          [("It is translated into amino acids at the protein's end", "The tail lies after the stop codon. The half-lives say nothing about the protein's end."),
           ("It is needed before the mRNA can bind to any ribosome", "The version with only a cap was translated, so ribosomes did bind to it."),
           ("It makes the mRNA break down once a protein is finished", "The versions with a tail lasted the longest.")],
          "With a tail the mRNA lasts 210 to 240 minutes, without one 25 to 35 minutes. The tail makes the mRNA more stable."),
         (EXPR, DATA, "The version with only a tail lasts almost as long as the full one. Why is so little protein made from it?",
          "Ribosomes rarely attach to an mRNA that does not have a cap",
          [("Ribosomes break the mRNA down before they can read it", "Its half-life is 210 minutes, almost as long as that of the full mRNA."),
           ("Ribosomes read it in a frame that is shifted by one base", "The cap is not part of a codon. Reading starts at AUG with or without it."),
           ("Ribosomes run out of amino acids, which the tail uses up", "The tail is made of nucleotides. It uses no amino acids.")],
          "The mRNA is there, but it is hardly translated. The cap is the part that a ribosome recognizes when it attaches to an mRNA in a eukaryotic cell."),
         (EXPR, IDEA, "All four versions had their introns removed. What should be expected of the protein if one intron were left in?",
          "It would have extra or wrong amino acids, or end too soon",
          [("It would be normal, because ribosomes skip over the introns", "Ribosomes read whatever lies between the start and stop codons."),
           ("It would be normal, but far more of it would be made in all", "Extra bases do not speed up translation, and the protein would not be normal."),
           ("It would be made of nucleotides in place of its amino acids", "Translation always joins amino acids, whatever the mRNA says.")],
          "An intron left in the mRNA is translated like any other sequence. It adds amino acids, shifts the reading frame unless its length is a multiple of three, or brings in a stop codon."),
     ]},
    # 6.4 retroviruses
    {"id": "a-virus-made-of-rna", "difficulty": "medium",
     "source": study("A virus made of RNA",
                     "A retrovirus was added to two dishes of human cells. One of the dishes also got a drug. A day later, three things were measured in each.",
                     table("Amount, with the untreated dish set at 100", ["Measured", "No drug", "Drug"], [["Viral RNA that entered", 100, 98], ["Viral DNA in the cells", 100, 2], ["New viruses", 100, 1]])),
     "questions": [
         (EXPR, DATA, "Which step does the drug most likely block?",
          "The copying of viral RNA into DNA",
          [("The entry of the virus into the cells", "Almost as much viral RNA entered with the drug: 98 against 100."),
           ("The translation of viral genes into protein", "This comes later. The drug already keeps viral DNA from appearing."),
           ("The release of new viruses from the cells", "New viruses are missing, but so is the viral DNA, which comes first.")],
          "Viral RNA gets in, and viral DNA does not appear. The step between them is the work of reverse transcriptase, which copies the viral RNA into DNA."),
         (EXPR, IDEA, "Why can such a drug stop the virus and do little harm to the cells?",
          "The cells make their proteins without copying RNA into DNA",
          [("The cells contain no RNA on which the drug could have acted", "Cells have mRNA, tRNA and rRNA of their own."),
           ("The cells copy their DNA without the help of any enzymes", "Cells use DNA polymerase, helicase, ligase and others."),
           ("The cells read their genes with another code than the virus", "The virus depends on the ribosomes of the cell, so it uses the same code.")],
          "In the cell's own genes, information goes from DNA to RNA to protein. The virus needs one extra step at the start, and the drug acts on the enzyme for that step."),
         (EXPR, IDEA, "In the untreated dish, the viral DNA joins the DNA of the cells. What does this let the virus do?",
          "Have its genes transcribed and copied along with those of the cell",
          [("Leave the cell at once, without having used any of its ribosomes", "New viruses need viral proteins, and only ribosomes can make them."),
           ("Turn the chromosomes of the cell back into single strands of RNA", "Transcription makes RNA copies. The chromosomes stay as they are."),
           ("Change the ribosomes of the cell so that they read its DNA directly", "Ribosomes read mRNA, for viral genes as for others.")],
          "Once it is part of a chromosome, the viral DNA is treated like any gene. The cell transcribes it into viral mRNA, and copies it each time it divides."),
     ]},
    # 6.7 genes that move between bacteria
    {"id": "resistant-to-both", "difficulty": "hard",
     "source": study("Resistant to both",
                     "Strain 1 of a bacterium is resistant to drug X, and Strain 2 to drug Y. A researcher grew them alone and together, then spread equal numbers of cells on plates that held both drugs. In one mixture, an enzyme destroyed all DNA outside the cells. In another, a filter kept the strains apart. It lets DNA and viruses through, but not cells.",
                     table("Colonies on plates with both drugs", ["Culture", "Colonies"],
                           [["Strain 1 alone", 0], ["Strain 2 alone", 0], ["Mixed", 212], ["Mixed, with the enzyme", 205], ["Kept apart by the filter", 0]])),
     "questions": [
         (REG, DATA, "How did resistance most likely pass from one strain to the other?",
          "By conjugation, since the cells had to touch each other",
          [("By transformation, since DNA was in the fluid", "Destroying the DNA outside the cells made almost no difference."),
           ("By transduction, since a virus carried the gene", "A virus would have passed through the filter, and no colonies grew there."),
           ("By new mutations, since the drugs caused them", "Then single strains should have given resistant colonies too.")],
          "Colonies appear only when the cells can touch, and free DNA is not needed. Conjugation passes DNA directly from cell to cell."),
         (REG, IDEA, "Which results would have pointed to transformation instead?",
          "Few colonies with the enzyme, and many with the filter",
          [("Many colonies with the enzyme, and few with the filter", "These are the results found here. They point to contact between cells."),
           ("Many colonies with the enzyme, and many with the filter", "That would fit a virus, which protects the DNA it carries and passes through the filter."),
           ("Few colonies with the enzyme, and few with the filter", "Free DNA can pass through the filter, so transformation would go on there.")],
          "In transformation a cell takes up free DNA from its surroundings. The enzyme would destroy that DNA, and the filter would let it through."),
         (REG, DATA, "Why were the two strains also grown alone?",
          "To see how often double resistance arises without any exchange",
          [("To see whether each strain can live on a plate without any drug", "All of the plates held both drugs."),
           ("To see whether drug X and drug Y still work when they are mixed", "The plates show this only if no cell can resist both, which is what is being tested."),
           ("To see how many of the cells in each strain carry a virus", "No viruses were counted.")],
          "A cell of Strain 1 could become resistant to Y by a new mutation. The zeros show that this was too rare to matter, so the 212 colonies come from an exchange between strains."),
     ]},
    # 6.8 biotechnology
    {"id": "which-fish-is-it", "difficulty": "easy",
     "source": study("Which fish is it?",
                     "An inspector took a tiny sample of four fillets that were sold as snapper. She copied one region of the DNA many times, cut it with a restriction enzyme and ran the pieces on a gel beside DNA from a real snapper.",
                     table("Pieces on the gel (base pairs)", ["Lane", "Pieces"], [["Snapper", "420, 230, 150"], ["Fillet 1", "420, 230, 150"], ["Fillet 2", "420, 230, 150"], ["Fillet 3", "500, 300"], ["Fillet 4", "420, 230, 150"]])),
     "questions": [
         (REG, DATA, "What does the lane of Fillet 3 suggest?",
          "The enzyme cut its DNA at other places, so it is another species",
          [("Its DNA grew longer after the fish was caught, so it is not fresh", "DNA does not grow in a fillet. The pieces add up to 800, as in the other lanes."),
           ("Its cells hold less DNA than the others, so it is a younger fish", "The pieces add up to the same 800 base pairs as in the other lanes."),
           ("Its DNA was not cut at all, so the test has to be done once more", "It was cut once, into two pieces of 500 and 300.")],
          "A restriction enzyme cuts at one particular sequence. The region is 800 base pairs long in every lane, but Fillet 3 has that sequence at a different place."),
         (REG, DATA, "Which of these pieces travels farthest through the gel?",
          "150 base pairs",
          [("230 base pairs", "A piece of 150 base pairs slips through the gel more easily."),
           ("420 base pairs", "Long pieces are held back by the gel and stay near the start."),
           ("500 base pairs", "This is the longest piece, so it moves the least.")],
          "The electric field pulls all of the pieces, and short ones move through the gel faster than long ones."),
         (REG, IDEA, "Why did the inspector copy the region many times before cutting it?",
          "The DNA in a tiny sample is too little to be seen as bands",
          [("The enzyme can cut only DNA that was made in a machine", "Restriction enzymes cut any DNA that contains their sequence."),
           ("The copying changes the DNA, so that species can be told apart", "Copies have to match the original, or the test would show nothing."),
           ("The copying joins short pieces of DNA into one long piece", "The polymerase chain reaction multiplies a region. It does not join pieces.")],
          "The polymerase chain reaction makes millions of copies of the chosen region. Then there is enough DNA for each band to show."),
     ]},
]

# ------------------------------------------------------------------- Unit 7: evolution

EVOLUTION = [
    # 7.1 and 7.2 natural selection when conditions change
    {"id": "wet-years-and-dry-years", "difficulty": "medium",
     "source": study("Wet years and dry years",
                     "On one island, a bird lives on seeds. After dry years only large, hard seeds are left, and birds with small beaks cannot crack them. After wet years small seeds are plentiful, and small beaks handle them faster. Beak depth is inherited.",
                     table("Beak depth of all birds hatched after each period (mm)", ["Period", "Weather", "Mean"], [["Years 1 to 3", "dry", "9.4"], ["Years 4 to 6", "dry", "9.9"], ["Years 7 to 9", "wet", "9.6"], ["Years 10 to 12", "wet", "9.2"]])),
     "questions": [
         (EVOL, DATA, "What best explains the rise in the mean during the dry years?",
          "Birds with deep beaks survived more often and left more young",
          [("Birds grew deeper beaks from cracking large and hard seeds", "Changes from use are not inherited. The table gives birds hatched later."),
           ("Birds with small beaks changed over to feeding on insects", "The text says that the birds live on seeds, and this would not deepen beaks."),
           ("Birds chose a deeper beak because they needed it for food", "No animal can choose its genes. Those that had deep beaks did better.")],
          "Beaks differed, the difference was inherited, and in dry years it affected survival. So the next birds came mostly from parents with deep beaks."),
         (EVOL, DATA, "The mean falls again in the wet years. What does this show about natural selection?",
          "Its direction can change when the environment changes",
          [("It stops acting as soon as food becomes plentiful again", "The mean went on changing. Small beaks were now favored."),
           ("It always brings a population back to where it started", "It favors whatever works at the time. The return is due to the wet years."),
           ("It makes the best possible beak and then holds it there", "What is best depends on the seeds, and those changed.")],
          "In dry years deep beaks had the higher fitness, in wet years shallow ones. No single depth is best at all times."),
         (EVOL, IDEA, "How would you measure the fitness of a bird in this study?",
          "By the number of its offspring that live to breed",
          [("By the depth of its beak at the time it hatched", "Beak depth is the trait. Its effect on fitness depends on the seeds."),
           ("By the number of large seeds it cracks in a day", "Food helps a bird to survive, but fitness counts offspring."),
           ("By the number of years that it stays in good health", "A long life without young adds nothing to the next generation.")],
          "Fitness in evolution means reproductive success. A bird that leaves more breeding young passes on more copies of its alleles."),
     ]},
    # 7.3 artificial selection
    {"id": "one-wild-plant", "difficulty": "easy",
     "source": table("Vegetables bred from one species, wild cabbage", ["Vegetable", "Enlarged part"],
                     [["Kale", "leaves"], ["Cabbage", "bud at the tip"], ["Brussels sprouts", "side buds"], ["Broccoli", "flower buds"], ["Kohlrabi", "stem"]]),
     "questions": [
         (EVOL, IDEA, "How did one wild species give rise to such different vegetables?",
          "Farmers saved seed from the plants whose leaves, buds or stems they liked best",
          [("Farmers moved the plants to new climates, which changed their genes to suit", "A climate does not change genes in a useful direction. It can only favor some plants over others."),
           ("The plants used some of their parts more than others and passed on the result", "Parts that grow through use are not passed on. Only heritable differences are."),
           ("The plants crossed with other species, one for each of the five vegetables", "The table says that all five come from a single species.")],
          "This is artificial selection. In each place people bred from the plants with the trait they wanted, and after many generations the trait was far stronger."),
         (EVOL, IDEA, "What must have been true of the wild plants for this to work?",
          "They differed from one another in ways that could be inherited",
          [("They were alike in their genes, so that all of them responded", "If all had the same genotype, choosing some over others would change nothing."),
           ("They already had the large buds and stems of the vegetables", "Small differences are enough to start with. Selection adds them up."),
           ("They could be grown only by people who watered and fed them", "They were wild plants, which grew without help.")],
          "Selection works on heritable variation. The breeder can choose only among the differences that are there or that new mutations bring."),
         (EVOL, IDEA, "How does artificial selection differ from natural selection?",
          "People choose which plants reproduce, and not the environment",
          [("People change plants during their lives, and not over generations", "Both kinds of selection change populations over generations, not single plants."),
           ("It works on genes, and natural selection works on the phenotype", "Both act on phenotypes and so change the frequencies of alleles."),
           ("It needs no variation, and natural selection needs a great deal", "Neither can work without heritable variation.")],
          "In both, some individuals leave more offspring because of heritable traits. The difference is what decides: the wishes of a breeder, or survival and reproduction in an environment."),
     ]},
    {"id": "ten-generations-of-choosing", "difficulty": "medium",
     "source": study("Ten generations of choosing",
                     "Two groups of mustard plants were grown from one packet of seed. In the selected group, only the hairiest tenth of the plants were crossed in each generation. In the other group the parents were picked by chance.",
                     figure(F.line_graph("Hairs on the edge of a leaf", "Generation", "Mean number of hairs", (0, 10, 2), (0, 40, 10),
                                         [("Selected", [(0, 10), (2, 14), (4, 18), (6, 23), (8, 27), (10, 30)]), ("By chance", [(0, 10), (2, 11), (4, 10), (6, 9), (8, 10), (10, 10)])]))),
     "questions": [
         (EVOL, DATA, "What is the purpose of the group whose parents were picked by chance?",
          "It shows how much the mean would change without selection",
          [("It shows the largest number of hairs that a plant can grow", "Its mean stays near 10. The selected group goes far beyond that."),
           ("It supplies the selected group with new alleles for hairs", "The two groups were kept apart. Nothing was crossed between them."),
           ("It proves that the packet held seeds of two plant species", "Both groups came from the same packet and started at the same mean.")],
          "It is the control. Its mean stays at about 10, so growing the plants for ten generations does not change them by itself. The rise in the other group is due to selection."),
         (EVOL, DATA, "By how much did the mean of the selected group rise in each generation, on average, over the ten generations?",
          "2 hairs",
          [("3 hairs", "That is the final mean divided by 10. Take away the starting mean first."),
           ("20 hairs", "That is the rise over all ten generations."),
           ("0.5 hairs", "Ten generations of 0.5 would bring the mean only from 10 to 15.")],
          "The mean rose from 10 to 30, which is 20 hairs in 10 generations: 20 ÷ 10 = 2."),
         (EVOL, IDEA, "The breeder goes on in the same way for another 60 generations. The mean levels off at about 55. What is the most likely reason?",
          "Hardly any heritable variation in hairs is left",
          [("The plants have learned that they need no more hairs", "Plants do not adjust their genes to a need."),
           ("Selection by people stops working after some time", "Selection works for as long as there is heritable variation to act on."),
           ("The hairs of a parent are no longer passed on at all", "They are passed on. The offspring stay at about 55 because of it.")],
          "Strict selection keeps the alleles for many hairs and loses the others. Once nearly all plants carry the same alleles, there is nothing left to choose between, except for rare new mutations."),
     ]},
    # 7.6 evidence of evolution
    {"id": "between-the-ash", "difficulty": "medium",
     "source": study("Between layers of ash",
                     "Volcanic ash can be dated by the decay of its isotopes. In one cliff, two fossils of related animals were found between layers of ash.",
                     figure(F.layers([("Ash", "62 million years"), ("Rock with Fossil A", ""), ("Ash", "66 million years"), ("Rock with Fossil B", ""), ("Ash", "71 million years")],
                                     caption="Layers in the cliff", top="Top of the cliff", bottom="Foot of the cliff"))),
     "questions": [
         (EVOL, DATA, "What can be said about the age of Fossil B?",
          "Between 66 and 71 million years",
          [("Between 62 and 66 million years", "That is the age of Fossil A, in the rock above."),
           ("More than 71 million years", "The ash of that age lies below Fossil B, so it was laid down earlier."),
           ("Less than 62 million years", "Rock that lies lower down is older. Fossil B lies below two of the layers of ash.")],
          "Lower layers were laid down first. Fossil B lies above ash of 71 million years and below ash of 66 million years, so its age is between the two."),
         (EVOL, IDEA, "Carbon-14 has a half-life of about 5,730 years. Why was it not used to date Fossil A?",
          "Far too little carbon-14 would be left in it to measure",
          [("Carbon-14 decays too slowly to show such a short time", "Its half-life is very short beside 62 million years, not long."),
           ("Carbon-14 is found in volcanic ash and never in fossils", "Living things take in carbon-14 with their food or from the air."),
           ("Carbon-14 gives the age of plants but not that of animals", "Animals take in carbon-14 with their food, so it can date both.")],
          "Half of the carbon-14 is lost every 5,730 years. After about 50,000 years hardly any is left, and these fossils are more than a thousand times older than that."),
         (EVOL, IDEA, "Fossil B has short legs and a long tail. Fossil A has long legs and a short tail. Which find would best support the idea that A descended from animals like B?",
          "A fossil from between the two, with legs and a tail of medium length",
          [("A living animal that has legs as long as those of Fossil A", "This shows that long legs exist today, not where those of Fossil A came from."),
           ("A fossil much older than B, with long legs and a short tail", "Then the features of A would have come before those of B."),
           ("A second skeleton of Fossil A, found in the very same layer", "This tells more about A, but nothing about how it is related to B.")],
          "If the lineage changed step by step, animals with features between those of B and A should have lived at a time between theirs."),
     ]},
    {"id": "structures-with-little-use", "difficulty": "medium",
     "source": table("Structures that no longer do their old work", ["Animal", "Structure", "Today"],
                     [["Whale", "hip bones", "hold no legs"], ["Cave fish", "tiny eyes", "do not see"], ["Kiwi", "tiny wings", "do not fly"]]),
     "questions": [
         (EVOL, IDEA, "What best explains why these animals have such structures?",
          "They inherited them from ancestors in which the structures were useful",
          [("They are building them up for a use that will come much later", "Evolution does not plan ahead. A structure is not kept for a future use."),
           ("They wore them out during their own lives by using them too much", "Changes from use are not passed on, and these structures are small from birth."),
           ("They live beside animals that have the same structures in full size", "Living near another species does not give an animal that species' traits.")],
          "Structures like these are called vestigial. They make sense as leftovers from ancestors that walked, saw or flew, and so they are evidence of common ancestry."),
         (EVOL, IDEA, "Which evidence would best support the claim that whales descended from animals that walked?",
          "Fossil whales with small hind legs, older than any without them",
          [("Fish and whales that have fins or flippers of the same shape", "This is convergent evolution in animals that swim. It says nothing about legs."),
           ("Seals that hunt in the sea and come ashore to raise their young", "Seals are another group of mammals. They do not show what the ancestors of whales were like."),
           ("Whales of today that spend their time in shallow water near land", "Where a living whale swims says nothing about how its ancestors moved.")],
          "Fossils with features between those of land mammals and living whales, at the right time in the record, show the change directly."),
         (EVOL, IDEA, "In one species of fish, a gene used only for vision is broken in many that live in a dark cave. In those that live in rivers it hardly varies. Why?",
          "In the dark, fish with a broken copy leave as many young as the others",
          [("In the dark, the lack of light damages this gene more often than others", "Mutations arise by chance. The lack of light does not aim them at a gene."),
           ("In the dark, the fish have stopped using their eyes and so lost the gene", "Not using a structure does not change the genes that are passed on."),
           ("In the light, fish repair every mutation as soon as it arises in this gene", "Mutations arise there as well. Fish that cannot see leave fewer young.")],
          "In rivers, selection removes the broken copies, because blind fish find less food. In a dark cave a broken copy costs nothing, so such copies are no longer removed and build up."),
     ]},
    # 7.7 common ancestry of eukaryotes
    {"id": "four-cells-compared", "difficulty": "medium",
     "source": table("Four cells: is there a nucleus, what shape are the chromosomes, and do the genes have introns?", ["Cell from", "Nucleus", "Shape", "Introns"],
                     [["Mushroom", "yes", "lines", "yes"], ["Bacterium", "no", "circle", "very few"], ["Oak leaf", "yes", "lines", "yes"], ["Mouse", "yes", "lines", "yes"]]),
     "questions": [
         (EVOL, DATA, "Which claim do the data support best?",
          "The mushroom, the oak and the mouse share an ancestor that was a eukaryote",
          [("The mushroom, the oak and the mouse each evolved a nucleus on their own", "It is very unlikely that three groups would each evolve all three features."),
           ("The mouse descended from a mushroom, because both of them have introns", "Shared features point to a common ancestor, not to descent of one living species from another."),
           ("The oak is closest to the bacterium, because neither of them can move", "In all three features of the table the oak matches the mushroom and the mouse.")],
          "Three independent features go together in the same three cells. The simplest explanation is that all three were inherited from one ancestor that had them."),
         (EVOL, IDEA, "All four cells have ribosomes and use nearly the same genetic code. What does this suggest?",
          "All four go back to a single ancestor that already had both of them",
          [("All four belong together in one and the same domain", "The bacterium lacks the features that define the eukaryotes."),
           ("The bacterium lost its nucleus and its introns later on", "Nothing here points to a loss. Ribosomes and the code are found in all known cells."),
           ("The four evolved ribosomes separately, to suit their needs", "Separate origins would hardly lead to the same code.")],
          "Features found in all living cells are evidence of a common ancestor of all life. Nuclei and introns support a later one, of the eukaryotes only."),
         (EVOL, IDEA, "A new one-celled organism with a nucleus is found in a pond. Which prediction follows from the common ancestry of eukaryotes?",
          "Some of its genes will contain introns",
          [("Its cells will be found to hold chloroplasts", "Only some eukaryotes have chloroplasts. Mice and mushrooms do not."),
           ("Its DNA will turn out to be a single circle", "Eukaryotes have linear chromosomes in the nucleus."),
           ("Its ribosomes will all lie within the nucleus", "Ribosomes work in the cytosol and on the rough ER.")],
          "Membrane-bound organelles, linear chromosomes and genes with introns were inherited together by eukaryotes. An organism with one of these features should have the others."),
     ]},
    {"id": "where-the-introns-sit", "difficulty": "hard",
     "source": study("Where the introns sit",
                     "The gene for one protein was compared in an animal, a plant, a fungus and a one-celled alga, all of them eukaryotes. The table shows whether an intron interrupts the gene after a given codon.",
                     table("Is there an intron after this codon?", ["Codon", "Animal", "Plant", "Fungus", "Alga"], [[42, "yes", "yes", "yes", "yes"], [151, "yes", "yes", "no", "yes"], [228, "no", "yes", "no", "no"], [310, "yes", "yes", "yes", "yes"]])),
     "questions": [
         (EVOL, DATA, "What is the best explanation of the introns after codons 42 and 310?",
          "The last common ancestor of the four already had them",
          [("Each group gained them separately, at the same two places", "There are hundreds of places in the gene. Eight separate gains at just these two are very unlikely."),
           ("The protein cannot keep its shape without these two introns", "Introns are removed from the mRNA, so they are not in the protein."),
           ("The plant passed them on to the animals that have eaten it", "Food is digested. Eating a plant does not put its introns into an animal's genes.")],
          "Introns at exactly the same places in four distant groups are most simply explained by inheritance. This is evidence for the common ancestry of eukaryotes."),
         (EVOL, DATA, "What most likely happened to the intron after codon 151?",
          "The ancestor had it, and the line leading to the fungus lost it",
          [("The ancestor lacked it, and three of the lines each gained it", "That takes three separate gains at one place. A single loss explains the same data."),
           ("The fungus had it first and passed it on to the other three", "The fungus is the one that does not have it."),
           ("The fungus moved it from codon 151 of the gene to codon 228", "The fungus has no intron after codon 228.")],
          "One loss is a simpler explanation than three gains at the same place. A tree of relationships is judged in the same way: the fewest changes that fit the data."),
         (EVOL, IDEA, "Bacteria have a related gene without any introns. Does this weaken the claim that eukaryotes share a common ancestor?",
          "No, because the four eukaryotes still share introns with one another",
          [("No, because bacteria cannot have a gene related to one in eukaryotes", "The question says that they do. All living things share ancestors further back."),
           ("Yes, because related genes would have to have introns in the same places", "Introns can be gained or lost along a line, as the fungus shows."),
           ("Yes, because the ancestor of the eukaryotes would then be a bacterium", "The claim concerns the ancestor that the eukaryotes share, whatever lived before it.")],
          "The claim is that eukaryotes had an ancestor of their own. The shared introns support it. That bacteria lack them fits a split between the two before the introns spread."),
     ]},
    # 7.8 continuing evolution
    {"id": "ten-years-on-a-ward", "difficulty": "medium",
     "source": study("Ten years on one ward",
                     "In year 0 a hospital ward began to treat a common infection with a new antibiotic. Every second year, bacteria from its patients were tested.",
                     figure(F.line_graph("Bacteria that resist the antibiotic", "Year", "Resistant (%)", (0, 10, 2), (0, 80, 20), [("Resistant", [(0, 2), (2, 3), (4, 9), (6, 24), (8, 45), (10, 60)])]))),
     "questions": [
         (EVOL, DATA, "What best explains the rise?",
          "A few bacteria were resistant from the start, and they left more descendants",
          [("The bacteria changed their genes on purpose in order to survive the drug", "Bacteria cannot choose their mutations. Those that already resisted survived."),
           ("The patients became resistant to the drug and gave this to the bacteria", "It is the bacteria that resist the drug, not the people."),
           ("The drug grew weaker each year, so that more bacteria could live with it", "The bacteria were tested for resistance. The graph shows a change in them.")],
          "In year 0 about 2% of the bacteria already resisted the drug. Wherever it was used, they survived and multiplied while others died, so their share grew."),
         (EVOL, IDEA, "Which investigation would best test whether use of the drug drives the change?",
          "Compare wards that use the drug with similar wards that do not",
          [("Test the bacteria of this ward once more, at the end of year 12", "This continues the graph. It has nothing to compare with."),
           ("Ask the patients of this ward whether the drug has helped them", "Whether patients recover does not show why the bacteria changed."),
           ("Count the patients who come to this ward in each of the years", "The number of patients does not separate the effect of the drug from other causes.")],
          "If the drug drives the change, resistance should rise in wards that use it and stay low in wards that do not. The wards without the drug are the control."),
         (EVOL, IDEA, "Without the drug, resistant bacteria grow a little more slowly than the others. The ward stops using it in year 10. What is most likely in the years that follow?",
          "The share of resistant bacteria falls slowly",
          [("The share goes on rising as fast as before", "Without the drug, resistance is no longer an advantage."),
           ("The share drops to zero within a few days", "Resistant bacteria grow only a little more slowly, so the change takes time."),
           ("The share stays at 60% from then onward", "The two kinds still grow at different rates, so selection goes on.")],
          "Whether a trait is useful depends on the environment. With the drug gone, the other bacteria grow slightly faster and slowly replace the resistant ones."),
     ]},
    {"id": "stamped-with-velvet", "difficulty": "hard",
     "source": study("Before the drug or because of it?",
                     "About 1,000 colonies of bacteria grew on a plate without any antibiotic. A researcher pressed a velvet pad on them and then on three plates with an antibiotic. Each of the three plates got cells from every colony, at the same places.",
                     table("Where colonies grew on the plates with the antibiotic", ["Plate", "Places"], [[1, "112, 408, 877"], [2, "112, 408, 877"], [3, "112, 408, 877"]])),
     "questions": [
         (EVOL, DATA, "What do the matching places show?",
          "The cells of three colonies were resistant before they met the antibiotic",
          [("The antibiotic made about 3 of every 1,000 of the cells resistant to it", "Then resistant cells would have turned up at different places on each plate."),
           ("The antibiotic was missing from the same three places on all of the plates", "It is spread through the whole plate, and three matching gaps are very unlikely."),
           ("The velvet pad carried cells from only three of the colonies to the plates", "Each plate got cells from every colony, as the text says.")],
          "The three plates have only one thing in common: they were stamped with the same colonies. Resistance was already present in the colonies at those three places."),
         (EVOL, IDEA, "What should the plates have looked like if the antibiotic itself had caused resistance in a few cells by chance?",
          "A few colonies on each plate, at different places",
          [("A few colonies on each plate, at the same places", "This is what was found. It points to cells that were resistant beforehand."),
           ("Colonies at all 1,000 places on each of the plates", "If only a few cells are changed, only a few colonies can grow."),
           ("Colonies on the first plate only, and then no more", "Each plate had cells from every colony and the same antibiotic.")],
          "Chance would strike different cells on each plate, so the places would not match."),
         (EVOL, IDEA, "Which statement about mutations do the results support?",
          "They arise whether or not they happen to be useful at the time",
          [("They arise more often in the genes that a cell needs at the time", "The resistant cells arose with no antibiotic around."),
           ("They arise only after the environment of a population has changed", "The mutations were there before the environment changed."),
           ("They arise in every cell of a colony whenever one cell needs them", "A colony grows from one cell. All of its cells inherit the mutation.")],
          "Mutations are not directed by the environment. The antibiotic did not create resistance; it showed which cells already had it."),
     ]},
    {"id": "a-new-virus", "difficulty": "medium",
     "source": study("A new virus, month by month",
                     "A virus spread from bats to people. Every three months doctors read the 30,000 bases of its RNA in new samples and counted those that differed from the first sample.",
                     figure(F.line_graph("Bases that differ from the first sample", "Month", "Differences", (0, 12, 3), (0, 20, 5), [("Mean", [(0, 0), (3, 5), (6, 10), (9, 15), (12, 20)])]))),
     "questions": [
         (EVOL, DATA, "What does the graph show?",
          "The virus has gone on evolving since it reached people",
          [("The virus stopped evolving when it left its bat hosts", "The number of differences rises in every period."),
           ("The virus has lost 20 of the 30,000 bases of its RNA", "The bases differ from those of the first sample. They have not been lost."),
           ("The virus changed most in its first three months of all", "It gained five differences in every three months.")],
          "Changes in the genome keep adding up, at about five every three months. Evolution can be followed as it happens, most easily in viruses and bacteria."),
         (EVOL, DATA, "If the trend goes on, about how many bases will differ after 24 months?",
          "40",
          [("32", "That adds 12 for the 12 months after month 12. The virus gains 20 in that time."),
           ("35", "That is the number for month 21."),
           ("45", "That is the number for month 27.")],
          "20 differences in the first 12 months, and 20 more in the next 12, make 40."),
         (EVOL, IDEA, "One change lets the virus attach to human cells more firmly. Within months, almost every sample has it. What is the best explanation?",
          "Viruses with the change infected more people, so they left more copies",
          [("Viruses made this change once they had sensed that their host was human", "A virus cannot sense a need or choose a mutation."),
           ("People's cells made the change in each virus as it entered to defend them", "A change that helps the virus to enter is no defense."),
           ("The change arose in nearly all of the viruses at once, by chance alone", "The same mutation is very unlikely to arise in most viruses at the same time.")],
          "The mutation arose by chance in one virus. Selection did the rest: that virus spread more easily, and its descendants replaced the others."),
     ]},
    # 7.10 speciation
    {"id": "songs-in-two-valleys", "difficulty": "medium",
     "source": study("Songs in two valleys",
                     "One kind of cricket lives in valleys on both sides of a mountain range that it cannot cross. Males of the two sides sing different songs. Researchers brought crickets from both sides into one room.",
                     table("Pairs in the laboratory: how many mated, and how many of their eggs hatched (%)", ["Female × male", "Mated", "Hatched"], [["East × East", 88, 84], ["West × West", 90, 86], ["East × West", 7, 82], ["West × East", 9, 80]])),
     "questions": [
         (EVOL, DATA, "What mainly keeps the two groups from mixing in the laboratory?",
          "A barrier before fertilization: females rarely accept the other song",
          [("A barrier after fertilization: the embryos of mixed pairs mostly die", "The eggs of mixed pairs hatched almost as often as those of the others."),
           ("A barrier of place: the two groups cannot reach each other to mate", "This holds in nature. In the laboratory they were in one room."),
           ("No barrier at all: mixed pairs mate as readily as pairs of one side", "Mixed pairs mated in 7% and 9% of cases, against 88% and 90%.")],
          "Mixed pairs seldom mate, but when they do, the eggs hatch. The barrier acts before the egg is fertilized: it is prezygotic, and it lies in behavior."),
         (EVOL, IDEA, "What is the most likely history of the two songs?",
          "The mountains stopped gene flow, and the two groups then changed separately",
          [("The two groups lived side by side at first, and later the mountains came between", "Living side by side, they would have gone on mating, which keeps groups alike."),
           ("The two groups exchanged many males each year, which made their songs differ", "Gene flow makes populations more alike, not less."),
           ("The songs differ because each male learned to sing louder than the mountain wind", "What a male learns in his life does not change what the population inherits.")],
          "With no gene flow, mutation, drift and selection acted on each side separately. This is the path to allopatric speciation."),
         (EVOL, IDEA, "Under the biological species concept, what else should be known before the two are called separate species?",
          "Whether offspring of mixed pairs are fertile",
          [("Whether the two groups eat the same plants", "Two groups with different food can still be one species if they interbreed."),
           ("Whether the two groups are equally numerous", "The size of a population does not decide whether it is a species."),
           ("Whether people can tell the two groups apart", "Members of one species can look very different, and those of two species very much alike.")],
          "The concept defines a species by the ability to interbreed and leave fertile offspring. The young of mixed pairs hatch, but it is not known whether they can breed."),
     ]},
    {"id": "two-tempos", "difficulty": "hard",
     "source": figure(F.line_graph("Width of the shell in two lineages of snail", "Million years since the start", "Width (mm)", (0, 5, 1), (0, 25, 5),
                                   [("Lineage 1", [(0, 12), (1, 14), (2, 16), (3, 18), (4, 20), (5, 22)]), ("Lineage 2", [(0, 5), (1, 5), (2, 5), (2.2, 10), (3, 10), (4, 10), (5, 10)])])),
     "questions": [
         (EVOL, DATA, "Which describes Lineage 2 best?",
          "Punctuated equilibrium: a long time without change, then a quick change",
          [("Gradualism: a slow and steady change over the whole five million years", "That describes Lineage 1, whose line rises steadily."),
           ("Convergent evolution: two lineages that grow more alike in one habitat", "The question is about the pace of change in one lineage, not a likeness between two."),
           ("Stabilizing selection: the middle width is favored from start to finish", "The width stays the same for long periods, but around 2 million years it changes from 5 to 10 mm.")],
          "Lineage 2 stays at 5 mm for 2 million years, changes to 10 mm in a short time and then stays there. A long period without change broken by a rapid one is called punctuated equilibrium."),
         (EVOL, DATA, "The change in Lineage 2 took about 0.2 million years. These snails breed once a year. Which statement is correct?",
          "The change is spread over a very large number of generations",
          [("The change must have happened within the life of one snail", "0.2 million years are 200,000 generations of a snail that breeds once a year."),
           ("The change is too fast to have been caused by selection", "Selection can change a trait greatly in far fewer than 200,000 generations."),
           ("The change needed a single mutation that made a new species", "Nothing shows this. There was time for many small changes.")],
          "0.2 million years is 200,000 years, and so about 200,000 generations. It looks sudden only beside the millions of years before and after."),
         (EVOL, IDEA, "Later, snails of Lineage 2 reached a new group of islands. Within a short time there were nine species with different shells, each feeding on something else. What is this, and why was it so fast?",
          "Adaptive radiation, because many ways of living were open on the islands",
          [("Convergent evolution, because the islands all had the same kind of food", "The species became different, and each eats something else."),
           ("Genetic drift, because the first group to arrive was a very large one", "Drift is strong in small populations, and it does not fit each shell to a food."),
           ("Stabilizing selection, because one kind of shell was best on every island", "Then the shells would have stayed alike.")],
          "With few competitors, snails could specialize in many directions at once. Isolation on separate islands and different selective pressures turned them into separate species."),
     ]},
    # 7.11 variation in populations
    {"id": "one-virus-two-herds", "difficulty": "easy",
     "source": study("One virus, two herds",
                     "A new virus reached two herds of antelope that live under similar conditions. Diversity is the percent of the genes tested for which an average animal has two different alleles.",
                     table("Diversity (%), and the number of animals before and after the virus", ["Herd", "Diversity", "Before", "After"], [["A", 42, 500, 380], ["B", 6, 500, 45]])),
     "questions": [
         (EVOL, DATA, "What best explains why more animals of Herd A survived?",
          "Some of them already carried alleles that made them resistant",
          [("They produced the mutations that they needed when the virus came", "Mutations arise by chance, not because an animal needs them."),
           ("They were more numerous, so that fewer of them could be infected", "Both herds had 500 animals."),
           ("They had been exposed to the virus once before and were immune", "The virus was new to both herds.")],
          "A herd with many different alleles is more likely to include some animals that can withstand a new disease. Herd B was nearly uniform, so what harmed one animal harmed almost all."),
         (EVOL, IDEA, "What could have left Herd B with so little diversity?",
          "It descends from the few survivors of an earlier crash",
          [("It receives animals from several other herds each year", "Gene flow brings in alleles and raises diversity."),
           ("It has a higher rate of mutation than most of the herds", "Mutation adds new alleles."),
           ("It has long been one of the largest herds in the region", "Large populations lose fewer alleles to chance.")],
          "A population bottleneck leaves only the alleles that a few survivors happen to carry. Diversity stays low for a long time afterward, even when numbers recover."),
         (EVOL, IDEA, "Which step would do the most to raise the diversity of Herd B?",
          "Bringing in breeding animals from other herds",
          [("Breeding only from its largest and strongest males", "This would lower diversity even more, since few animals would be parents."),
           ("Moving the herd to a smaller and safer reserve", "Safety does not add alleles, and a small population loses more of them to drift."),
           ("Giving extra food to the herd during the winter", "Better-fed animals may survive, but they carry the same few alleles.")],
          "New alleles come from mutation, which is slow, or from gene flow. Animals from other herds bring alleles that Herd B lacks."),
     ]},
    {"id": "one-variety-or-eight", "difficulty": "medium",
     "source": study("One variety or eight",
                     "Researchers planted 40 fields with potatoes, ten fields each with 1, 2, 4 or 8 varieties. A mold that causes blight was present in all of them.",
                     table("Plants killed by blight (%)", ["Varieties", "Mean ± 2 SE"], [[1, "94 ± 4"], [2, "61 ± 9"], [4, "37 ± 8"], [8, "28 ± 7"]])),
     "questions": [
         (EVOL, DATA, "By their 95% intervals, which two groups do NOT differ significantly?",
          "4 and 8 varieties",
          [("1 and 2 varieties", "The intervals are 90 to 98 and 52 to 70, which do not overlap."),
           ("2 and 4 varieties", "The intervals are 52 to 70 and 29 to 45, which do not overlap."),
           ("2 and 8 varieties", "The intervals are 52 to 70 and 21 to 35, which do not overlap.")],
          "The intervals for 4 and 8 varieties are 29 to 45 and 21 to 35. They overlap, so the data do not show a difference between them."),
         (EVOL, DATA, "Why did fields with a single variety lose so many plants?",
          "The plants were alike, so a mold that could infect one could infect them all",
          [("The plants all competed for the same water, which made the mold grow faster", "The number of varieties was changed, not the supply of water."),
           ("The mold can spread only between two plants that belong to the same variety", "It also killed plants in fields with eight varieties."),
           ("The plants had been weakened by mutations that a single variety builds up", "Nothing in the study points to harmful mutations.")],
          "Plants of one variety are nearly identical in their genes. With several varieties, some plants resist the mold, and they stand between those that do not."),
         (EVOL, IDEA, "An allele helps potatoes to resist the mold but lowers their harvest in dry years. What does this show?",
          "Whether an allele is useful depends on the environment",
          [("An allele that harms a plant in one year is soon lost", "In wet years with much mold the same allele is an advantage."),
           ("An allele changes its sequence to suit the weather", "The allele stays the same. Its effect on survival is what changes."),
           ("An allele cannot be good for the plants that carry it", "It helps them when the mold is about.")],
          "In years with much mold, plants with the allele do better. In dry years they do worse. A population that keeps both alleles is prepared for either."),
     ]},
    # 7.12 the origin of life
    {"id": "when-did-life-begin", "difficulty": "easy",
     "source": table("Dates for the early Earth (billion years ago)", ["Event", "Date"], [["The Earth forms", 4.6], ["First mild enough for life", 3.9], ["Oldest accepted fossils", 3.5]]),
     "questions": [
         (EVOL, DATA, "In which period does this evidence place the origin of life?",
          "Between 3.9 and 3.5 billion years ago",
          [("Between 4.6 and 3.9 billion years ago", "In that period the Earth was too hostile for life."),
           ("Between 3.5 and 2.5 billion years ago", "The oldest fossils are already 3.5 billion years old, so life began before that."),
           ("At the same time as the Earth itself", "For its first 0.7 billion years the Earth was too hostile for life.")],
          "Life could not begin before conditions allowed it, and it must have begun before the oldest fossils were formed."),
         (EVOL, DATA, "Suppose that signs of living cells are confirmed in rock that is 3.7 billion years old. How does the period change?",
          "It becomes 3.9 to 3.7 billion years ago",
          [("It becomes 3.7 to 3.5 billion years ago", "Life was present 3.7 billion years ago, so it began before that."),
           ("It becomes 4.6 to 3.7 billion years ago", "The start is set by the first mild conditions, which the find does not change."),
           ("It remains 3.9 to 3.5 billion years ago", "An older sign of life moves the latest possible date back.")],
          "The older find moves the end of the period from 3.5 to 3.7. The beginning stays at 3.9."),
         (EVOL, IDEA, "What does geology add to the study of the origin of life?",
          "The ages of rocks, and signs of what the early Earth was like",
          [("The order of the bases in the genes of the very first cells", "No rock of that age has preserved genes."),
           ("The proof that the first cells had RNA before they had DNA", "Rocks do not show this. The idea rests on what RNA can do."),
           ("The names of the living species that are the oldest of all", "All living species go back equally far to the first cells.")],
          "Rocks can be dated, and their chemistry shows what the air and the seas were like. That limits when and how life can have begun."),
     ]},
    {"id": "sparks-in-a-flask", "difficulty": "medium",
     "source": study("Sparks in a flask",
                     "Water was boiled in sealed, sterile flasks filled with gases that the early Earth may have had. In some flasks electric sparks stood in for lightning. After a week the water was tested for amino acids.",
                     table("Amino acids found after one week", ["Flask", "Gases", "Sparks", "Found"], [[1, "early Earth", "yes", "many"], [2, "early Earth", "no", "none"], [3, "air of today", "yes", "none"]])),
     "questions": [
         (EVOL, DATA, "What does the comparison of Flasks 1 and 2 show?",
          "The amino acids formed only with a source of energy",
          [("The amino acids formed only without any oxygen", "Flasks 1 and 2 had the same gases. Flask 3 bears on that question."),
           ("The amino acids were in the water from the start", "Then Flask 2 would have contained them too."),
           ("The amino acids were broken down by the sparks", "They were found in the flask that had sparks.")],
          "The two flasks differ only in the sparks. Building larger molecules from simple gases takes energy, which lightning could have supplied on the early Earth."),
         (EVOL, DATA, "Which claim does the experiment support?",
          "Building blocks of proteins can form without living things",
          [("Living cells can form from simple gases within one week", "No cells were found, only amino acids."),
           ("The first living things on Earth were made by lightning", "The experiment shows what could happen, not what did, and it made no living things."),
           ("Amino acids join into proteins as soon as they are made", "The test was for amino acids. Nothing is said about proteins.")],
          "Amino acids appeared in a sterile flask from simple gases and energy. That supports models in which organic molecules formed before there was life."),
         (EVOL, IDEA, "Why did the flasks have to be sterile and sealed?",
          "Microbes from outside could have made the amino acids",
          [("Microbes from outside could have used up all the gases", "Even so, this would not explain how amino acids formed."),
           ("The gases of the early Earth would kill living microbes", "If that were so, there would be no need to keep microbes out."),
           ("The sparks work only in flasks that hold no living cells", "Sparks do not depend on the presence of cells.")],
          "Living cells contain and release amino acids. If microbes had entered, the amino acids would show nothing about chemistry without life."),
     ]},
    {"id": "which-came-first", "difficulty": "hard",
     "source": table("What three kinds of molecule do in cells", ["", "DNA", "RNA", "Protein"],
                     [["Holds information", "yes", "yes", "no"], ["Copied by pairing", "yes", "yes", "no"], ["Speeds reactions", "no", "yes", "yes"]]),
     "questions": [
         (EVOL, DATA, "How does the table support the RNA world hypothesis?",
          "RNA alone could have stored information and sped up reactions as well",
          [("RNA alone has a sequence, so only RNA could have carried information", "DNA carries information too, as the table shows."),
           ("RNA is made with the help of proteins, so proteins must have come first", "This would speak against RNA as the first of the three."),
           ("RNA is more stable than DNA, so it would have lasted longer in the sea", "The table says nothing about stability, and DNA is the more stable of the two.")],
          "Today DNA stores information and proteins speed up most reactions. Neither can do both jobs. RNA can, so an early form of life might have managed with RNA only."),
         (EVOL, IDEA, "Which finding would strengthen the hypothesis most?",
          "An RNA molecule that can copy other RNA molecules",
          [("A protein that can copy DNA with very few errors", "This is how cells copy DNA today. It says nothing about a time before proteins."),
           ("A virus whose genetic material is DNA and not RNA", "This shows only that DNA can carry genes, which is known."),
           ("An enzyme made of protein that is found in all cells", "This would point to an ancestor that already had proteins.")],
          "Heredity without proteins needs RNA that helps to copy RNA. A molecule that does so would show that the central step is possible."),
         (EVOL, IDEA, "Which of these does the RNA world hypothesis assume?",
          "Base pairing was already used to copy genetic information",
          [("Proteins coded by genes were already used as catalysts", "The hypothesis assumes the opposite: such proteins came later."),
           ("DNA was already used to store the information of life", "In the hypothesis RNA was the first genetic material, and DNA came later."),
           ("Membranes with protein channels already enclosed cells", "The hypothesis is about the first genetic material and makes no such claim.")],
          "The hypothesis assumes that RNA was copied from one generation to the next, that base pairing made this possible, and that proteins coded by genes were not yet needed as catalysts."),
     ]},
]

# ------------------------------------------------------------------- Unit 8: ecology

ECOLOGY = [
    # 8.1 responses to the environment
    {"id": "damp-or-dry", "difficulty": "medium",
     "source": study("Damp or dry?",
                     "A student put 20 pill bugs into the middle of a box with two connected halves. In Box 1, one half was lined with damp paper and the other with dry paper. In Box 2, both halves were dry. After ten minutes she counted the animals in each half.",
                     table("Pill bugs after ten minutes", ["Box", "One half", "Other half"], [["1", "18 (damp)", "2 (dry)"], ["2", "11 (dry)", "9 (dry)"]])),
     "questions": [
         (ECOL, DATA, "What is the independent variable in Box 1?",
          "Whether the paper is damp or dry",
          [("How many animals are in each half", "This is what the student measured, the dependent variable."),
           ("How many animals are put into it", "This was 20 in both boxes, so it was kept constant."),
           ("How long she waited before counting", "She waited ten minutes with both boxes, so this was kept constant.")],
          "The independent variable is the one that the experimenter changes to see its effect. Here the two halves differ in moisture."),
         (ECOL, DATA, "Why was Box 2 included?",
          "To show how the animals spread out when the halves are alike",
          [("To show that the animals can live for ten minutes when it is dry", "Survival was not the question, and Box 1 has a dry half as well."),
           ("To double the number of animals that are counted in damp paper", "There was no damp paper in Box 2."),
           ("To keep the animals of Box 1 from crowding into a single half", "The two boxes are separate. Box 2 has no effect on Box 1.")],
          "It is the control. If the animals had gathered in one half of Box 2, something other than moisture, such as light or the shape of the box, might have drawn them in Box 1 too."),
         (ECOL, DATA, "The null hypothesis is that pill bugs in Box 1 spread evenly. The critical value of chi-square is 3.84. What should the student conclude?",
          "Reject it, because chi-square is 12.8",
          [("Reject it, because chi-square is 1.6", "A value below 3.84 would be a reason not to reject. Chi-square is the sum of (18 − 10)²/10 and (2 − 10)²/10."),
           ("Do not reject it, because chi-square is 12.8", "12.8 is above the critical value of 3.84, so the null hypothesis is rejected."),
           ("Do not reject it, because chi-square is 1.6", "Square the differences before dividing: (18 − 10)²/10 and (2 − 10)²/10.")],
          "With no preference, 10 animals are expected in each half. χ² = (18 − 10)²/10 + (2 − 10)²/10 = 6.4 + 6.4 = 12.8. This is above 3.84, so the uneven spread is unlikely to be chance."),
     ]},
    {"id": "caps-and-collars", "difficulty": "medium",
     "source": study("Caps and collars",
                     "Young grass seedlings were grown beside a lamp that shone from one side. A day later the angle at which they had bent toward the lamp was measured.",
                     table("Bending toward the lamp", ["Treatment", "Angle (°)"], [["Nothing covered", 40], ["Black cap on the tip", 2], ["Clear cap on the tip", 38], ["Black collar on the base", 39]])),
     "questions": [
         (ECOL, DATA, "Which conclusion do the data support?",
          "The tip of the seedling senses where the light comes from",
          [("The base of the seedling senses where the light comes from", "With the base covered, the seedlings bent as much as those with nothing covered."),
           ("The whole length of the seedling senses the light equally", "Covering the base made no difference, and covering the tip made a large one."),
           ("The seedling bends because of the weight of what it wears", "A clear cap weighs on the tip as well, and those seedlings bent 38°.")],
          "The seedlings failed to bend only when light could not reach the tip. The bending itself takes place lower down, so the tip must send a signal to the rest."),
         (ECOL, DATA, "What does the treatment with the clear cap rule out?",
          "That a cap as such stops the bending",
          [("That a seedling can bend without light", "All four groups had light from one side."),
           ("That a black cap keeps light from the tip", "It does keep the light out. The clear cap shows that this is what matters."),
           ("That a seedling needs a signal to bend", "This treatment does not bear on how the message travels.")],
          "A cap might stop the bending by its weight or by damaging the tip. The clear cap does the same without keeping out light, and the seedlings still bend."),
         (ECOL, IDEA, "How can this response raise the fitness of a plant?",
          "A plant that reaches more light can make more sugar and more seeds",
          [("A plant that bends learns to do so and teaches this to its seedlings", "The response is inherited, not taught."),
           ("A plant that bends uses no energy, so all of it can go to its roots", "Growth on one side takes energy."),
           ("A plant that bends changes its genes, which its seeds then inherit", "Bending does not change the genes of the plant.")],
          "Fitness is measured by offspring. In crowded or shaded places, plants that grow toward light get more energy for growth and reproduction, so alleles for this response spread."),
     ]},
    {"id": "calling-out-a-coyote", "difficulty": "hard",
     "source": study("Calling out a coyote",
                     "When a coyote comes near, some ground squirrels give a loud call, and others nearby run for cover. Callers are caught more often than squirrels that stay silent. A biologist noted how often females called, depending on who was near them.",
                     table("Calls for every 100 coyotes seen", ["Animals nearby", "Calls"], [["Daughters and sisters", 64], ["Unrelated females", 17], ["No other squirrels", 3]])),
     "questions": [
         (ECOL, DATA, "Which explanation of the calling do the data support?",
          "It saves relatives, which carry many of the same alleles",
          [("It makes a caller less likely to be caught by the coyote", "The text says that callers are caught more often."),
           ("It is a cry of fear that a squirrel cannot hold back", "Then squirrels would call just as often when they were alone."),
           ("It clears rivals away so that the caller can feed alone", "Then calls should be most frequent near unrelated animals.")],
          "Females call mostly when daughters and sisters are near. An allele for calling can spread if the relatives that are saved, which often carry the same allele, leave enough young. This is called kin selection."),
         (ECOL, IDEA, "Which experiment would best show that it is the call, and not the sight of the coyote, that sends the others to cover?",
          "Play a recorded call, or another sound just as loud, with no coyote about",
          [("Play a recorded call each time that a coyote is seen to come near the group", "Then the coyote and the call come together, and either could be the cause."),
           ("Count how many squirrels run for cover on days with one coyote or with two", "This changes the number of coyotes and leaves out the call."),
           ("Compare the pitch of the calls that are given by young and old squirrels", "This describes the calls. It does not test what they do to others.")],
          "Only the call should differ between the trials. The other sound is the control: if squirrels run from the call and not from it, they respond to the call itself."),
         (ECOL, IDEA, "Suppose that young squirrels raised alone ran for cover the first time they ever heard the call. What would this suggest?",
          "At least part of the response is innate",
          [("The response is learned from the mother", "These squirrels were raised alone and had no one to learn from."),
           ("The response does not affect survival", "The test does not measure survival, and running from coyotes clearly could affect it."),
           ("The response cannot change with practice", "They had no practice yet. An innate response can still be improved by learning.")],
          "Behavior that appears without any chance to learn it is innate. Selection can act on such behavior, because it has a genetic basis."),
     ]},
    {"id": "warning-in-the-air", "difficulty": "medium",
     "source": study("A warning in the air",
                     "Researchers grew tomato plants in a tunnel with a steady flow of air. Some plants were chewed by caterpillars. Other plants, all of them whole, stood downwind of a chewed plant or of a whole one. After three days a substance that is bitter to caterpillars was measured in the leaves.",
                     table("Bitter substance (µg/g)", ["Plant", "Mean ± 2 SE"], [["Chewed", "48 ± 6"], ["Downwind of chewed", "31 ± 5"], ["Downwind of whole", "9 ± 3"]])),
     "questions": [
         (ECOL, DATA, "Which comparison shows that plants respond to a signal from their neighbors?",
          "The two whole plants, one downwind of a chewed plant",
          [("The chewed plant and the whole plant downwind of it", "These two differ in more than the signal: one has been eaten."),
           ("The chewed plant and the whole plant beside a whole one", "This shows the effect of being eaten."),
           ("The chewed plant on the first day and on the third day", "Only the third day was measured, and this would leave out the neighbors.")],
          "Neither of these plants was eaten. They differ only in what stood upwind, so the higher value, 31 against 9, must come from something carried by the air."),
         (ECOL, DATA, "Is the difference between the two whole plants significant at the 95% level?",
          "Yes, because 26 to 36 and 6 to 12 do not overlap",
          [("Yes, because 42 to 54 and 26 to 36 do not overlap", "The first interval is that of the chewed plant."),
           ("No, because 26 to 36 lies below 42 to 54, the largest", "The chewed plant is not part of this comparison."),
           ("No, because each of the two means has its own error", "Every mean has an error. What matters is whether the intervals overlap.")],
          "31 ± 5 runs from 26 to 36, and 9 ± 3 from 6 to 12. The intervals are far apart."),
         (ECOL, IDEA, "How could a plant gain from responding to such a signal?",
          "It can defend itself before the caterpillars arrive",
          [("It can move out of the way of the caterpillars", "Plants cannot move away. They change what is in their leaves."),
           ("It can attract more caterpillars than its rivals", "More caterpillars would harm it, and the substance is bitter to them."),
           ("It can save energy by making no bitter substance", "It makes more of the substance, not less.")],
          "Making the substance costs energy, so it pays to make it only when danger is near. A plant that is warned loses less of its leaves and can leave more seeds."),
     ]},
    # 8.2 energy: body temperature, producers without light
    {"id": "two-ways-to-run-a-body", "difficulty": "medium",
     "source": study("Two ways to run a body",
                     "The oxygen used by two resting animals, a mammal and a lizard, was measured at four air temperatures. Each weighs 30 g.",
                     figure(F.line_graph("Oxygen use at rest", "Air temperature (°C)", "Oxygen (mL per hour)", (5, 35, 10), (0, 200, 50), [("Animal 1", [(5, 200), (15, 150), (25, 100), (35, 50)]), ("Animal 2", [(5, 2), (15, 3), (25, 5), (35, 8)])]))),
     "questions": [
         (ECOL, DATA, "Which animal is the mammal, and how can you tell?",
          "Animal 1, because it uses more oxygen when the air is colder",
          [("Animal 1, because it uses less oxygen when the air is colder", "Read the line again: it is highest at 5°C."),
           ("Animal 2, because it uses more oxygen when the air is warmer", "This is what an ectotherm does. Its body warms up with the air, and its reactions speed up."),
           ("Animal 2, because it uses about the same oxygen at any warmth", "Its line rises a little from 5°C to 35°C. It is not flat.")],
          "A mammal is an endotherm. In cold air it loses heat faster, and it respires faster to replace it. The lizard, an ectotherm, cools down with the air, and its metabolism slows."),
         (ECOL, DATA, "By how much does the oxygen use of Animal 1 fall for each degree that the air gets warmer?",
          "5 mL per hour",
          [("50 mL per hour", "That is the fall over ten degrees."),
           ("150 mL per hour", "That is the fall over all 30 degrees, from 5°C to 35°C."),
           ("0.2 mL per hour", "That divides 30 degrees by 150 mL per hour. Divide the other way round.")],
          "From 5°C to 35°C it falls from 200 to 50 mL per hour, which is 150 over 30 degrees: 150 ÷ 30 = 5. The smaller the difference between body and air, the less heat has to be replaced."),
         (ECOL, IDEA, "During a cold month, Animal 1 takes in less energy with its food than it uses. What is the likely result?",
          "It loses mass and raises fewer young",
          [("It turns heat from the air into tissue", "Animals build tissue from food. They cannot store heat from the air."),
           ("It stops respiring until food returns", "Respiration cannot stop, because living cells always need ATP."),
           ("It becomes an ectotherm from then on", "An animal does not change the way its body is built because it is hungry.")],
          "When less energy comes in than goes out, stored fat and then other tissue are used up. Less is left for growth and reproduction, and in the end the animal dies."),
     ]},
    {"id": "a-community-in-the-dark", "difficulty": "easy",
     "source": study("A community in the dark",
                     "Hot water with hydrogen sulfide flows from the deep sea floor. Around it live bacteria that use the energy in hydrogen sulfide to build sugars from carbon dioxide.",
                     table("Life around the hot water: what each group lives on, and its mass (g/m²)", ["Group", "Lives on", "Mass"], [["Bacteria", "hydrogen sulfide", 900], ["Mussels", "bacteria", 150], ["Crabs", "mussels", 14]])),
     "questions": [
         (ECOL, IDEA, "Which role do the bacteria have in this community?",
          "Producers, because they build sugars from carbon dioxide",
          [("Decomposers, because they live where there is no light", "Decomposers get their energy from dead organic matter. These bacteria make their own."),
           ("Consumers, because they take in a substance from outside", "Hydrogen sulfide is not food made by other organisms."),
           ("Predators, because they are the base of the food chain", "Predators eat other animals. The base of a chain is formed by producers.")],
          "They are autotrophs. Plants use light to build sugars. These bacteria use the energy in a small inorganic molecule, which is called chemosynthesis, and everything else depends on them."),
         (ECOL, IDEA, "The flow of hot water stops for good. What is the best prediction?",
          "The bacteria die off first, then the mussels, then the crabs",
          [("The crabs die off first, because they are the fewest of the three", "The crabs can live as long as there are mussels to eat."),
           ("Only the bacteria die off, because the animals do not use sulfide", "The mussels eat bacteria, and the crabs eat mussels."),
           ("Nothing changes, because the bacteria begin to use sunlight", "No light reaches the deep sea floor, and these bacteria do not use it.")],
          "Without hydrogen sulfide the producers have no source of energy. The loss then passes up the food chain, one level at a time."),
         (ECOL, DATA, "Why is there so much less mass of crabs than of mussels?",
          "Most energy in the mussels never becomes crab tissue",
          [("Most of the mussels are too old for crabs to eat", "The question is about energy at each level, not the age of mussels."),
           ("Most of the crabs' energy comes from the bacteria", "The table says that they eat mussels."),
           ("Most of the crabs' tissue is lighter than that of mussels", "How dense the tissue is does not set how much of it there can be.")],
          "Mussels use most of the energy they take in for their own respiration, and part of what crabs eat is lost as waste. Only a small share of the energy at one level reaches the next."),
     ]},
    # 8.2 the cycles of matter
    {"id": "a-valley-without-trees", "difficulty": "hard",
     "source": study("A valley without trees",
                     "All of the trees in one valley were cut down after year 1. A similar valley nearby was left as it was. Researchers measured the stream that drains each valley.",
                     table("The streams of the cut and the uncut valley", ["", "Cut", "Uncut"], [["Water, year 1 (cm)", 78, 80], ["Water, year 3 (cm)", 109, 82], ["Nitrate, year 1 (mg/L)", 1, 1], ["Nitrate, year 3 (mg/L)", 38, 1]])),
     "questions": [
         (ECOL, DATA, "Which explains the change in the amount of water in the stream of the cut valley?",
          "Less water went back to the air by transpiration",
          [("More rain fell on the cut valley than on the other", "The valleys are near each other, and the stream of the uncut valley hardly changed."),
           ("More water was set free by the decay of the stumps", "Decay releases a little water, not 30 cm over a whole valley."),
           ("Less water was split by photosynthesis in the leaves", "Photosynthesis uses only a tiny part of the water that a tree takes up.")],
          "Trees take up water from the soil and lose most of it from their leaves. Without them, that water stays in the soil and runs off in the stream."),
         (ECOL, DATA, "Why did so much nitrate appear in the stream?",
          "Microbes went on making nitrate, and no roots took it up",
          [("Rain washed out phosphate, which turned into nitrate", "One element does not turn into another in a cycle."),
           ("Bacteria turned nitrate into nitrogen gas much faster", "That would take nitrate out of the soil and the water."),
           ("The cut trees took nitrogen gas from the air for years", "Trees cannot use nitrogen gas, and these had been cut down.")],
          "Decomposers and nitrifying bacteria keep turning the nitrogen of dead matter into ammonium and nitrate. Living plants would have taken it up. Without them it was washed into the stream."),
         (ECOL, DATA, "What does the uncut valley add to the study?",
          "It shows what the streams would have done without the cutting",
          [("It shows what the cut valley will look like after many years", "It was never cut, so it does not show how a cut valley recovers."),
           ("It makes the sample twice as large for the effect of cutting", "Only one valley was cut, so the effect was still seen only once."),
           ("It keeps the water of the cut valley from being lost too fast", "Each valley has its own stream.")],
          "It is the control. Weather differs from year to year, and it would have affected both valleys. Since the uncut valley hardly changed, the changes in the other are due to the cutting."),
     ]},
    {"id": "phosphorus-in-two-fields", "difficulty": "medium",
     "source": study("Phosphorus in two fields",
                     "For 20 years grain was grown on one field, harvested and hauled away. The field beside it was left to run wild. Neither was fertilized.",
                     table("Phosphate in the soil (mg/kg)", ["Year", "Harvested", "Left wild"], [[0, 40, 40], [10, 29, 39], [20, 19, 39]])),
     "questions": [
         (ECOL, DATA, "Why did the harvested field lose phosphate?",
          "The phosphorus in the grain was carried away with it",
          [("The grain turned the phosphate of the soil into a gas", "Phosphorus has no common form that is a gas."),
           ("The grain turned the phosphate of the soil into nitrate", "Cells cannot turn one element into another."),
           ("The microbes of the soil used up the phosphate as fuel", "Phosphate is a nutrient, not a fuel. In microbes it stays in the soil.")],
          "Plants take up phosphate and build it into DNA, membranes and ATP. When the crop leaves the field, its phosphorus leaves as well."),
         (ECOL, DATA, "Why did the wild field keep almost all of its phosphate?",
          "Decomposers returned it from dead plants to the soil",
          [("Bacteria replaced it with phosphorus from the air", "The air holds almost no phosphorus. This works for nitrogen."),
           ("The wild plants had no need of phosphate for growth", "Every cell needs phosphorus for DNA and membranes."),
           ("The wild plants made new phosphate in their leaves", "Photosynthesis makes sugars. Plants cannot make an element.")],
          "Matter cycles. On the wild field the plants died where they grew, and decomposers released their phosphate back into the same soil."),
         (ECOL, IDEA, "Growing clover on a field can replace lost nitrogen but not lost phosphorus. Why?",
          "Bacteria in its roots fix nitrogen gas, and the air has no such store of phosphorus",
          [("Clover needs a great deal of nitrogen, and it can grow without any phosphorus", "Clover needs both, like every plant."),
           ("Its roots break down rock, which holds plenty of nitrogen but not any phosphorus", "It is the other way round: phosphate comes from the weathering of rock."),
           ("Its leaves take in nitrogen gas from the air, and phosphorus gas is much too heavy", "Leaves cannot use nitrogen gas, and there is almost no phosphorus in the air.")],
          "The largest store of nitrogen is the air, and some bacteria can turn it into ammonia. The main store of phosphorus is rock, which weathers very slowly. Farmers have to bring it in as fertilizer."),
     ]},
    # 8.5 interactions
    {"id": "voles-and-weasels", "difficulty": "medium",
     "source": figure(F.line_graph("Two animals of one meadow", "Year", "Animals", (0, 10, 2), (0, 100, 20),
                                   [("Species 1", [(0, 30), (1, 60), (2, 90), (3, 60), (4, 25), (5, 20), (6, 45), (7, 85), (8, 70), (9, 30), (10, 20)]),
                                    ("Species 2", [(0, 10), (1, 14), (2, 24), (3, 36), (4, 28), (5, 14), (6, 10), (7, 18), (8, 34), (9, 30), (10, 16)])])),
     "questions": [
         (ECOL, DATA, "One species eats the other. Which is the predator, and how can you tell?",
          "Species 2, because its peaks come after those of Species 1",
          [("Species 2, because its peaks come before those of Species 1", "Species 1 peaks in years 2 and 7, and Species 2 in years 3 and 8."),
           ("Species 1, because it reaches the higher numbers of the two", "Prey are usually more numerous than their predators."),
           ("Species 1, because its numbers begin to fall before the others", "Prey numbers fall first, once there are many predators.")],
          "Predators multiply when prey is plentiful, so their numbers rise and fall a little later. Species 2 peaks a year after Species 1, and it is the less numerous."),
         (ECOL, DATA, "Why does Species 1 fall steeply after its peak?",
          "Many predators are then feeding on it, and food may run short",
          [("Few predators are left, so that the prey grow old and die", "In year 3, after the first peak, Species 2 is at its highest."),
           ("The predators have changed over to eating plants by that time", "Nothing in the graph shows this."),
           ("The prey have stopped breeding, because there is much to eat", "More food leads to more young, not fewer.")],
          "The peak of the prey feeds a growing number of predators. Losses to them, and crowding, then outrun the births of the prey."),
         (ECOL, IDEA, "All animals of Species 2 are removed. What is the most likely result for Species 1 over the next few years?",
          "It grows until food or space limits it",
          [("It dies out, for want of its predator", "Prey do not need predators in order to survive."),
           ("It goes on rising and falling as before", "The regular swings came from the link between the two species."),
           ("It grows at the same speed without limit", "Food and space are limited, so growth slows near the carrying capacity.")],
          "Without its predator the population rises at first. Then density-dependent limits such as food, disease and space hold it near the carrying capacity of the meadow."),
     ]},
    # 8.6 biodiversity
    {"id": "a-rare-newt", "difficulty": "medium",
     "source": study("Ponds without a newt",
                     "Newts make up less than 1% of the animal mass in 12 small ponds. They eat mostly the larvae of one kind of beetle. Researchers removed the newts from six of the ponds.",
                     table("Three years later (beetle larvae as a percent of all insects)", ["", "Newts", "No newts"], [["Species of insects", 21, 8], ["Beetle larvae (%)", 12, 81], ["Water plants (g/m²)", 140, 45]])),
     "questions": [
         (ECOL, DATA, "Why can the newt be called a keystone species of these ponds?",
          "Its effect is far larger than its small numbers suggest",
          [("It is the animal with the largest numbers in the ponds", "It makes up less than 1% of the animal mass."),
           ("It eats every species of insect that lives in the ponds", "It eats mostly the larvae of one kind of beetle."),
           ("It is the only animal that can live in all of the ponds", "Half of the ponds do without it, and other animals live there.")],
          "A keystone species is rare, or at least not dominant, and yet it holds the community together. When the newts were gone, most of the insect species went too."),
         (ECOL, DATA, "How did the loss of the newts most likely reduce the number of insect species?",
          "The beetle larvae multiplied and took food and space from the rest",
          [("The newts had been the main food of most of the other insects", "The newts eat insects. Here only the larvae of one beetle are named as their prey."),
           ("The water plants grew so thick that insects could not move about", "There were fewer plants without newts: 45 against 140 g/m²."),
           ("The beetle larvae died out, and the insects had nothing to eat", "The larvae rose from 12% to 81% of the insects.")],
          "Newts kept one strong competitor in check. Without them the larvae made up most of the insects, and the plants on which others depend became scarce."),
         (ECOL, IDEA, "In a dry year, the ponds with newts recovered faster than the others. Which general idea does this fit?",
          "Diverse ecosystems tend to be more resilient",
          [("Predators make ecosystems more likely to fail", "The ponds with the predator did better."),
           ("Simple ecosystems recover faster than others", "The simpler ponds, without newts, took longer."),
           ("Resilience depends on the largest animals only", "The newts are small and rare.")],
          "With many species, it is more likely that some withstand the disturbance and carry on the work of those that do not."),
     ]},
    {"id": "plots-in-a-drought", "difficulty": "medium",
     "source": study("Plots in a drought",
                     "An ecologist planted plots of prairie with 1, 2, 4, 8 or 16 species of plants and let them grow for ten years. Then a severe drought came.",
                     figure(F.bar_chart("Plant mass lost in the drought", "Species planted", "Mass lost (%)", ["1", "2", "4", "8", "16"], [75, 60, 40, 30, 25], y=(0, 80, 20), show_values=True))),
     "questions": [
         (ECOL, DATA, "Between which two plots did the extra species save the most mass?",
          "2 and 4 species",
          [("1 and 2 species", "The loss fell by 15 points here, from 75% to 60%."),
           ("4 and 8 species", "The loss fell by 10 points here, from 40% to 30%."),
           ("8 and 16 species", "The loss fell by 5 points here, although eight species were added.")],
          "From 2 to 4 species the loss fell by 20 points, from 60% to 40%. Each later doubling helped less."),
         (ECOL, IDEA, "Why did plots with more species lose less?",
          "They were more likely to include plants that can stand drought",
          [("Their plants received more rain than the plants of the others", "All of the plots were in the same drought."),
           ("Their plants exchanged genes for drought with other species", "Different species do not usually exchange genes, and not within a drought."),
           ("Their plants learned from the first dry days how to save water", "Plants do not learn. Some species simply cope better than others.")],
          "Species differ in how they cope with dry soil. In a varied plot, some of them keep growing and make up for those that fail."),
         (ECOL, IDEA, "Which is the null hypothesis that this experiment tests?",
          "The number of species has no effect on the mass lost",
          [("Plots with more species lose less of their mass", "This is the alternative that the ecologist probably expected."),
           ("A drought has no effect on the plants of a prairie", "Every plot was in the drought, so this is not what is compared."),
           ("Plots with 16 species lose exactly 25% of the mass", "This states a result. A null hypothesis says that the factor makes no difference.")],
          "The ecologist changed the number of species and measured the mass lost. The null hypothesis is that the first has no effect on the second."),
     ]},
    # 8.7 disruptions
    {"id": "why-the-allele-lasts", "difficulty": "hard",
     "source": study("Why the allele lasts",
                     "In one species of deer mouse, allele a changes the red blood cells. A blood parasite lives in some regions and not in others.",
                     table("Mice that live long enough to breed (%)", ["Genotype", "Parasite", "No parasite"], [["AA", 60, 90], ["Aa", 88, 90], ["aa", 20, 21]])),
     "questions": [
         (EVOL, DATA, "Most aa mice die young. Why does allele a stay common where the parasite lives?",
          "Aa mice survive best there, and they pass on allele a",
          [("New mutations replace every a that is lost with an aa mouse", "Mutation is far too rare to keep an allele common."),
           ("Allele a becomes dominant in the presence of the parasite", "Dominance describes how a heterozygote looks. It does not make an allele common."),
           ("Selection cannot act on an allele that is recessive to A", "It does act on it: few aa mice live to breed.")],
          "With the parasite, 88% of Aa mice live to breed, against 60% of AA and 20% of aa. The heterozygote has the highest fitness, so selection keeps both alleles. This is heterozygote advantage."),
         (EVOL, IDEA, "The parasite is wiped out in one region. What should happen to the frequency of allele a there?",
          "It falls, because one copy no longer brings an advantage",
          [("It rises, because aa mice now survive as well as the others", "Without the parasite only 21% of aa mice live to breed."),
           ("It stays the same, because the genes have not been changed", "Survival still differs between genotypes, so the frequencies change."),
           ("It drops to zero in one generation, because aa mice all die", "Aa mice survive as well as AA mice and go on passing the allele to half of their young.")],
          "Without the parasite, AA and Aa mice do equally well, and aa mice still die young. Each generation loses some copies of a, more slowly as the allele becomes rare."),
         (EVOL, IDEA, "Which case in people follows the same pattern?",
          "Sickle cell disease: one copy of the allele protects against malaria",
          [("Color blindness: one copy of the allele is enough to affect a male", "This is about the X chromosome. It gives the heterozygote no advantage."),
           ("Blood type AB: both alleles can be seen in a person who has both", "This is codominance. It says nothing about who survives better."),
           ("Down syndrome: a person has three copies of one of the chromosomes", "This is a change in chromosome number, not an advantage of the heterozygote.")],
          "Two copies of the sickle cell allele cause disease, and people with one copy are better protected against severe malaria. The allele is common where malaria has long been common."),
     ]},
    {"id": "a-new-snail", "difficulty": "easy",
     "source": study("A new snail in the lake",
                     "Snails from another continent were released into a lake from an aquarium. They eat the same algae as the native snails.",
                     table("Snails for each square meter", ["Year", "New snail", "Native snails"], [[0, 2, 310], [2, 140, 260], [4, "1,900", 90], [6, "4,200", 12]])),
     "questions": [
         (ECOL, IDEA, "What most likely allowed the new snail to spread so fast?",
          "The lake lacks the predators and parasites that hold it back at home",
          [("The lake is warmer in winter than any other lake in the whole region", "Nothing in the text says so, and native snails would profit too."),
           ("The snails gained the mutations that they needed when they were released", "Mutations do not arise because they are needed."),
           ("The native snails began to feed the new ones, as in a case of mutualism", "The two compete for the same food.")],
          "At home a species has enemies that evolved along with it. In a new place these may be missing, and the population grows almost without limit at first."),
         (ECOL, DATA, "What is the most likely reason for the decline of the native snails?",
          "The new snails eat the algae that they depend on",
          [("The new snails breed with them, so none are left", "They are different species, and the text does not mention crosses."),
           ("The new snails are eaten by the same predators", "That would hold the new snails back, and they have multiplied."),
           ("The new snails leave more algae for them to eat", "More food would help the native snails.")],
          "Both feed on the same algae. As the new snails become numerous, less is left for the others. An invasive species can outcompete native ones for a limited resource."),
         (ECOL, IDEA, "Which experiment would best test that the new snail causes the decline?",
          "Remove it from some fenced plots and compare the native snails there with those in other plots",
          [("Count both of the snails in the same lake for another six years and extend the table", "This shows whether the trend goes on, not what causes it."),
           ("Add more of the new snails to every part of the lake and see whether they survive there", "With no part left as it was, there is nothing to compare."),
           ("Measure how fast each of the two snails can move over a glass plate in the laboratory", "Speed on glass has little to do with competition in the lake.")],
          "The plots would differ only in the new snail. If native snails recover where it is removed and not elsewhere, it is the cause."),
     ]},
    {"id": "green-water", "difficulty": "medium",
     "source": study("Green water",
                     "In spring, rain washed fertilizer from fields into a lake. Water samples were taken four times.",
                     table("Through the summer (mg/L); oxygen was measured near the bottom", ["Month", "Nitrate", "Algae", "Oxygen"], [["April", 2, 5, 9], ["June", 14, 60, 8], ["August", 5, 95, 5], ["September", 2, 20, 1]])),
     "questions": [
         (ECOL, DATA, "What set off the growth of algae between April and June?",
          "More nitrate, which had been limiting their growth",
          [("More oxygen in the water close to the lake's bottom", "Oxygen at the bottom fell a little, from 9 to 8 mg/L."),
           ("Fewer fish, which had kept the algae in check before", "Nothing in the table is about fish, and nitrate rose sevenfold."),
           ("Less nitrate, which is harmful to algae in the spring", "Nitrate rose from 2 to 14 mg/L.")],
          "Nitrate is a nutrient. When fertilizer raised it from 2 to 14 mg/L, the algae could multiply. Too many nutrients in a body of water are called eutrophication."),
         (ECOL, DATA, "Why did the oxygen near the bottom fall so low in September?",
          "Decomposers used it while they broke down the dead algae",
          [("Algae used it in the light to build sugars from the nitrate", "Photosynthesis releases oxygen, and most of the algae had died by then."),
           ("Nitrate used it up when it turned back into nitrogen gas", "By September little nitrate was left, and this step does not use oxygen."),
           ("Fish carried it to the surface on their way to feed there", "Fish use oxygen from the water. They do not carry it elsewhere.")],
          "Between August and September the algae fell from 95 to 20 mg/L. The dead algae sank, and decomposers respired as they fed on them. Near the bottom oxygen was used faster than it was replaced."),
         (ECOL, IDEA, "Which step would do the most to prevent the same thing next year?",
          "Leaving a strip of plants between the fields and the lake",
          [("Adding fish that need plenty of oxygen near the bottom", "They would suffer from the low oxygen, not prevent it."),
           ("Adding nitrate to the lake early, before the spring rain", "This would feed the algae even sooner."),
           ("Pumping dead algae back up to the surface of the water", "They would still decay, and the nutrients would stay in the lake.")],
          "The cause is fertilizer in the runoff. Plants beside the water take up much of it before it reaches the lake."),
     ]},
    {"id": "fossils-on-two-shores", "difficulty": "medium",
     "source": study("Fossils on two shores",
                     "Rocks of different ages were searched for fossils of land and freshwater animals on two continents. An ocean lies between them today.",
                     table("Kinds of fossil that both continents share, by the age of the rock (million years)", ["Age", "Shared (%)"], [[280, 60], [200, 52], [90, 11], [20, 3]])),
     "questions": [
         (EVOL, DATA, "What best explains the trend?",
          "The continents were once joined, and the ocean between them opened later",
          [("The animals swam across the ocean more often in the days of the oldest rocks", "Most land and freshwater animals cannot cross an ocean."),
           ("The same animals evolved twice, once on each of the two sides of the ocean", "It is very unlikely that most kinds would arise twice in the same form."),
           ("The oldest rocks hold more fossils in all, so that more of them are the same", "The table gives a percent, which does not depend on how many fossils there are.")],
          "While the land was one, animals could spread over all of it. After it split, the two sides had fewer and fewer kinds in common. The history of the continents shows in where species live."),
         (EVOL, IDEA, "Why did the animals on the two sides become less and less alike after the split?",
          "Without gene flow, each side went its own way",
          [("With more gene flow, each side changed faster", "The ocean stopped gene flow between the sides."),
           ("With the same climate, neither side could change", "Both sides changed, and in different directions."),
           ("Without mutations, no side could keep its kinds", "Mutations went on, on both sides.")],
          "Separated populations collect different mutations and face different conditions. In time they become different species, as in allopatric speciation."),
         (EVOL, IDEA, "Which of these fossils, found on both sides, is the strongest evidence that the land was once joined?",
          "A small reptile that lived in fresh water",
          [("A large fish that lived in the open sea", "It could have swum from one coast to the other."),
           ("A bird that flew over long stretches of sea", "It could have flown across."),
           ("A plant whose seeds float in salt water", "Its seeds could have drifted across.")],
          "A small freshwater animal could not have crossed an ocean. Finding it on both sides is hard to explain unless the land was connected."),
     ]},
]


# ------------------------------------------------------------------- computed families

def _ask(rng, prompt, right, wrong, why, stim=None, **kw):
    if stim is None:                                      # a question in words: not one of the course's data questions
        kw = {"tag": "by-topic", "sub": IDEA, "qtype": "multiple_choice", **kw}
    return ask(rng, prompt, right, [(o, n.strip()) for o, n in wrong], why, stim, tags=["biology"], **kw)


ATP = 30          # kJ for each mole of ATP, as the questions say; the real value is close to it


def paying_with_atp(rng, d):
    """3.3: energy coupled by ATP."""
    if d == "easy":
        gives = [rng.choice(range(36, 66, 3)), rng.choice(range(9, 25, 3))]
        needs = rng.sample(range(8, 60, 4), 2)
        rows = [("releases", gives[0]), ("releases", gives[1]), ("needs", needs[0]), ("needs", needs[1])]
        rng.shuffle(rows)
        k = rows.index(("releases", gives[0]))
        note = lambda r: (f"It releases only {r[1]} kJ, less than the {ATP} kJ that ATP takes." if r[0] == "releases" else f"It needs {r[1]} kJ itself, so it has none to give.")
        return _ask(rng, f"In a cell, making one mole of ATP takes about {ATP} kJ. The table shows four reactions. Which one could supply the energy to make ATP?", f"Reaction {k + 1}",
                    [(f"Reaction {i + 1}", note(r)) for i, r in enumerate(rows) if i != k],
                    f"Reaction {k + 1} releases {gives[0]} kJ, which is more than {ATP} kJ. The rest is given off as heat.",
                    table("Energy for each mole (kJ)", ["Reaction", "Releases or needs", "Amount"], [[i + 1, *r] for i, r in enumerate(rows)]))
    if d == "medium":
        need = rng.choice([v for v in range(35, 200, 5) if v % ATP])
        what = rng.choice(["join two small molecules", "pump ions out against their gradient", "add an amino acid to a growing chain", "move a vesicle along a fiber"])
        n = need // ATP + 1
        low = max(1, n - rng.randrange(4))
        give = lambda k: f"{k} mole{'s' * (k != 1)}"
        return _ask(rng, f"Splitting one mole of ATP releases about {ATP} kJ in a cell. The cell needs {need} kJ to {what}. How many moles of ATP must it split, at the least?", give(n),
                    [(give(k), f"{k} × {ATP} = {k * ATP} kJ, " + (f"which is less than {need} kJ." if k < n else f"more than is needed: {n} moles already give {n * ATP} kJ.")) for k in range(low, low + 4) if k != n],
                    f"{n - 1} × {ATP} = {(n - 1) * ATP} kJ is too little, and {n} × {ATP} = {n * ATP} kJ is enough for {need} kJ.", rank=False)
    rows, heat = [], []
    for _ in range(4):
        e = rng.choice(range(300, 1300, 100))
        a = rng.choice([x for x in range(2, 40) if 0.2 <= x * ATP / e <= 0.6])
        rows.append((e, a))
        heat.append(1 - a * ATP / e)
    top = max(range(4), key=lambda i: heat[i])
    most = max(range(4), key=lambda i: rows[i][0] - rows[i][1] * ATP)
    if sorted(heat)[-1] - sorted(heat)[-2] < 0.05 or most == top or len({r[0] for r in rows}) < 4:
        raise Degenerate
    pct = lambda i: f"{dec(100 * heat[i], 0)}%"
    said = lambda i: f"{rows[i][1]} × {ATP} = {rows[i][1] * ATP} J of its {rows[i][0]:,} J went into ATP, so about {pct(i)} became heat"
    return _ask(rng, f"Four samples of cells were given the same fuel. The table shows the energy released and the ATP made. One millimole of ATP holds about {ATP} J that the cell can use. Which sample turned the largest share of its energy into heat?",
                f"Sample {top + 1}", [(f"Sample {i + 1}", said(i) + ("." if i != most else ". It gave off the most heat, but not the largest share.")) for i in range(4) if i != top],
                f"In Sample {top + 1}, {said(top)}. The share is smaller in every other sample.",
                table("Energy from fuel", ["Sample", "Released (J)", "ATP (mmol)"], [[i + 1, f"{e:,}", a] for i, (e, a) in enumerate(rows)]))


STATES = {  # chromosomes as a multiple of n, chromatids in each, where they are
    "metaphase of mitosis": (2, 2, "one by one"), "metaphase I of meiosis": (2, 2, "in pairs"), "metaphase II of meiosis": (1, 2, "one by one"),
    "the end of meiosis": (1, 1, "spread out"), "G1, before any DNA is copied": (2, 1, "spread out")}
FAULTS = {"One homologous pair did not separate in the first division": lambda n: [n + 1, n + 1, n - 1, n - 1],
          "Two sister chromatids did not separate in the second division": lambda n: [n, n, n + 1, n - 1],
          "No homologous pair separated in the first division": lambda n: [2 * n, 2 * n, 0, 0],
          "Every chromosome separated in both of the divisions": lambda n: [n] * 4}


def cells_in_meiosis(rng, d):
    """5.1: chromosome numbers, stages and errors of meiosis."""
    n = rng.choice([4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 21, 24])
    if d == "easy":
        kind, animal = rng.choice(["egg", "body", "zygote"]), rng.choice(["an insect", "a worm", *(["a fish", "a lizard", "a small mammal"] if n > 10 else [])])
        ask_ = {"egg": (f"The body cells of {animal} have {2 * n} chromosomes. How many are in one of its egg cells?", n), "body": (f"The sperm cells of {animal} have {n} chromosomes. How many are in one of its nerve cells?", 2 * n),
                "zygote": (f"In {animal}, body cells have {2 * n} chromosomes. An egg cell is fertilized by a sperm cell. How many chromosomes does the fertilized egg have?", 2 * n)}[kind]
        means = {n: "That is the number in one gamete, which has one chromosome of each pair.", 2 * n: "That is the number in a body cell. Meiosis halves it.", 4 * n: "That would take two body cells. Gametes have half the number of a body cell.",
                 n / 2: "Meiosis halves the number of chromosomes once, not twice.", 3 * n: "That would be a body cell and a gamete together."}
        return _ask(rng, ask_[0], ask_[1], [(dec(v), t) for v, t in means.items() if v != ask_[1] and v == int(v)],
                    {"egg": f"Meiosis leaves one chromosome of each pair in a gamete: {2 * n} ÷ 2 = {n}.", "body": f"A body cell has one set from each parent: {n} + {n} = {2 * n}.",
                     "zygote": f"Egg and sperm have {n} each, so together they restore {2 * n}."}[kind])
    if d == "medium":
        four = rng.sample(sorted(STATES), 4)
        at = lambda s: f"{'at' if s.startswith('the') else 'in'} {s}"
        want = rng.choice([s for s in four if not s.startswith("G1")])
        k = four.index(want)
        rows = [[i + 1, STATES[s][0] * n, STATES[s][1], STATES[s][2]] for i, s in enumerate(four)]
        why = {"metaphase of mitosis": f"All {2 * n} chromosomes are there, each copied, and each lines up on its own.", "metaphase I of meiosis": f"All {2 * n} chromosomes are there, each copied, and homologous ones lie side by side in pairs.",
               "metaphase II of meiosis": f"The first division has halved the number to {n}, and each chromosome still has two chromatids.", "the end of meiosis": f"The cell has {n} chromosomes, half of {2 * n}, and each is a single chromatid."}[want]
        return _ask(rng, f"A species has {2 * n} chromosomes in its body cells. The table describes four of its cells. Which cell is {at(want)}?", f"Cell {k + 1}",
                    [(f"Cell {i + 1}", f"With {r[1]} chromosomes of {r[2]} chromatid{'s' * (r[2] > 1)}, {r[3]}, this cell is {at(four[i])}.") for i, r in enumerate(rows) if i != k], why,
                    table("Chromosomes in four cells: how many, chromatids in each, and how they are arranged", ["Cell", "Number", "Chromatids", "Arranged"], rows))
    fault = rng.choice([f for f in FAULTS if not f.startswith("Every")])
    if n > 12:
        raise Degenerate
    show = lambda v: ", ".join(map(str, sorted(v, reverse=True)))
    if rng.random() < 0.5:
        return _ask(rng, f"In an animal with {2 * n} chromosomes in its body cells, one cell went through meiosis. The four cells that resulted have {show(FAULTS[fault](n))} chromosomes. What happened?", fault,
                    [(f, f"That would give {show(FAULTS[f](n))}.") for f in FAULTS if f != fault],
                    f"Normal cells would have {n} each. " + {"One": f"Here two have one too many and two have one too few. A whole pair went to one side in the first division, and both of the cells made then were wrong.",
                                                            "Two": f"Here two are normal, one has one too many and one has one too few. The error came in the second division and affected only one of the two cells that were dividing.",
                                                            "No ": f"Here two have all {2 * n} and two have none. All of the pairs went to the same side in the first division."}[fault[:3]])
    return _ask(rng, f"In an animal with {2 * n} chromosomes in its body cells, one cell goes through meiosis. {fault}, and everything else is normal. How many chromosomes do the four resulting cells have?".replace(" did not separate", " do not separate").replace(" pair separated", " pair separates").replace("One homologous pair do not", "One homologous pair does not"),
                show(FAULTS[fault](n)), [(show(FAULTS[f](n)), {"One": "That happens when a whole pair stays together in the first division.", "Two": "That happens when two sister chromatids stay together in the second division.",
                                                              "No ": "That happens when all of the pairs stay together in the first division.", "Eve": "That is the result of normal meiosis."}[f[:3]]) for f in FAULTS if f != fault],
                f"Normal cells have {n}. " + {"One": f"After the first division one cell has {n + 1} and the other {n - 1}, and the second division passes that on to both of its products.",
                                            "Two": f"The first division is normal. In the second, one cell gives {n + 1} and {n - 1}, and the other gives {n} and {n}.",
                                            "No ": f"After the first division one cell has all {2 * n} and the other none, and the second division keeps those numbers."}[fault[:3]], rank=False)


def two_genotypes(rng, d):
    """5.5: the phenotypes of two genotypes over a range of temperatures."""
    what, unit, lo, hi, step = rng.choice([("Height of a grass", "Height (cm)", 0, 60, 10), ("Wing length of a fly", "Length (0.1 mm)", 0, 30, 5), ("Leaf length of a clover", "Length (mm)", 0, 30, 5),
                                           ("Eggs of a beetle", "Eggs each day", 0, 60, 10), ("Mass of a tadpole", "Mass (mg)", 0, 300, 50)])
    xs = [10, 15, 20, 25, 30]
    a0, sa = rng.randint(1, 3), rng.choice([0, 1])            # in half steps of the axis
    b0, sb = rng.randint(7, 10), rng.choice([-2, -1])
    A, B = [a0 + sa * i + (0 if sa else 2) for i in range(5)], [b0 + sb * i for i in range(5)]
    if min(B) < 1 or max(A + B) > 11:
        raise Degenerate
    if rng.random() < 0.5:
        A, B = A[::-1], B[::-1]
    names = ["Genotype 1", "Genotype 2"]
    lines = [A, B] if rng.random() < 0.5 else [B, A]
    half = step / 2
    stim = figure(F.line_graph(f"{what}, two genotypes", "Temperature (°C)", unit, (10, 30, 5), (lo, hi, step), [(m, [(x, v * half) for x, v in zip(xs, ln)]) for m, ln in zip(names, lines)]))
    P, Q = lines
    same = [i for i in range(5) if P[i] == Q[i]]
    diff = lambda i: (P[i] > Q[i]) - (P[i] < Q[i])
    trait = {"Height": "tall", "Wing": "long", "Leaf": "long", "Eggs": "productive", "Mass": "heavy"}[what.split()[0]]
    more = {"tall": "taller", "long": "longer", "productive": "more productive", "heavy": "heavier"}[trait]
    if d == "easy":
        if len(same) != 1:
            raise Degenerate
        k = same[0]
        far = lambda i: f"At {xs[i]}°C the values are {dec(P[i] * half, 1)} and {dec(Q[i] * half, 1)}."
        return _ask(rng, "At which temperature do the two genotypes have the same phenotype?", f"{xs[k]}°C", [(f"{x}°C", far(i)) for i, x in enumerate(xs) if i != k],
                    f"The lines meet at {xs[k]}°C, where both stand at {dec(P[k] * half, 1)}. Plants or animals that look alike can still have different genotypes.".replace("Plants or animals", "Living things"), stim, rank=False)
    if d == "medium":
        if max(P) - min(P) == max(Q) - min(Q):
            raise Degenerate
        flat, steep = (0, 1) if max(P) - min(P) < max(Q) - min(Q) else (1, 0)
        run = lambda v: f"run from {dec(max(v) * half, 1)} to {dec(min(v) * half, 1)}" if max(v) > min(v) else f"stay at {dec(v[0] * half, 1)}"
        right, wrong = both_ways([names[0], names[1]], ["its values vary more with temperature", "its values reach a higher level"], names[steep], "its values vary more with temperature",
                                 lambda v, r: ("" if v == names[steep] else f"The values of {names[flat]} {run(lines[flat])}, a smaller change. ") + ("" if "vary" in r else "Plasticity is about how much a phenotype changes, not how high it is."))
        return _ask(rng, "Which genotype shows more phenotypic plasticity, and how can you tell?", right, wrong,
                    f"The values of {names[steep]} {run(lines[steep])}. Those of {names[flat]} {run(lines[flat])}. A genotype is plastic when it gives different phenotypes in different surroundings.", stim)
    i, j = rng.sample([k for k in range(5) if diff(k)], 2)
    win = names[0] if diff(i) > 0 else names[1]
    then = names[0] if diff(j) > 0 else names[1]
    holds = win == then
    right, wrong = both_ways([f"The advice also holds at {xs[j]}°C", f"The advice does not hold at {xs[j]}°C"], [f"{names[0]} is {more} there", f"{names[1]} is {more} there"],
                             f"The advice {'also holds' if holds else 'does not hold'} at {xs[j]}°C", f"{then} is {more} there",
                             lambda v, r: ("" if r.startswith(then) else f"At {xs[j]}°C the values are {dec(P[j] * half, 1)} for Genotype 1 and {dec(Q[j] * half, 1)} for Genotype 2. ")
                             + ("" if ("also" in v) == holds else f"The trial at {xs[i]}°C favored {win}."))
    return _ask(rng, f"A breeder tries both genotypes at {xs[i]}°C only, finds one of them {more}, and advises everyone to use it. What do the lines show about growing them at {xs[j]}°C?", right, wrong,
                (f"{win} is {more} at both temperatures. The two lines do not change places between them." if holds else f"At {xs[i]}°C {win} is {more}, and at {xs[j]}°C {then} is. The effect of a genotype depends on the environment, so a trial in one place may not hold in another."), stim)


FINDS = ["a piece of charcoal", "a shell", "a bone", "a seed", "a scrap of wood", "a strip of leather"]


def years(v):
    return f"{v / 1e6:g} million years" if v >= 1e6 else f"{v:,.0f} years"


def clocks_in_rock(rng, d):
    """7.6: ages from the decay of isotopes."""
    left = {1: "1/2", 2: "1/4", 3: "1/8", 4: "1/16", 5: "1/32"}
    if d == "easy":
        half, k, thing = 5730, rng.choice([1, 2, 3, 4]), rng.choice(FINDS)
        return _ask(rng, f"Carbon-14 has a half-life of about 5,730 years. How much of its carbon-14 is left in {thing} that is {years(half * k)} old?", left[k],
                    [(left[j], f"That is left after {years(half * j)}, or {count(j, 'half-lives')}.".replace("1 half-live.", "one half-life.").replace("1 half-lives.", "one half-life.")) for j in left if j != k],
                    f"{years(half * k)} is {k} half-li{'fe' if k == 1 else 'ves'}. Each one halves what is left: {left[k]}.", rank=False)
    if d == "medium":
        half, k, thing = 5730, rng.choice([2, 3, 4]), rng.choice(FINDS)
        asked = f"Carbon-14 has a half-life of about 5,730 years. Tests show that {thing} holds {left[k]} of the carbon-14 that it once had. How old is it?"
        if rng.random() < 0.5:
            half = rng.choice([20, 40, 50, 80, 700]) * 10 ** 6
            asked = f"Suppose that an isotope in volcanic ash has a half-life of {years(half)}. One layer of ash holds {left[k]} of the amount that it had when it was laid down. How old is the layer?"
        opts = [(half * j, f"After {years(half * j)}, {left[j]} would be left.") for j in (1, 2, 3, 4, 5) if j != k] + [(half * 2 ** k, f"That multiplies the half-life by {2 ** k}. The amount is halved once in each half-life, and it was halved {k} time{'s' * (k > 1)}.")]
        rng.shuffle(opts)
        return _ask(rng, asked, years(half * k), [(years(v), t) for v, t in dict(opts).items()],
                    f"{left[k]} is left after {k} half-li{'fe' if k == 1 else 'ves'}: {k} × {years(half)} = {years(half * k)}.", rank=False)
    half = rng.choice([20, 40, 50, 80]) * 10 ** 6
    lo = rng.choice([1, 2, 3])
    pct = lambda k: f"{100 / 2 ** k:g}"
    span = lambda a, b: f"{years(half * a).split()[0]} to {years(half * b)}"
    stim = table("Isotope left in the ash (%)", ["Layer", "Left (%)"], [["Upper ash", pct(lo)], ["Rock with the fossil", "not tested"], ["Lower ash", pct(lo + 1)]])
    return _ask(rng, f"A fossil lies in rock between two layers of volcanic ash. Each layer was tested for an isotope whose half-life is {years(half)}. How old is the fossil?", span(lo, lo + 1),
                [(span(j, j + 1), f"The ash would then hold {pct(j)}% and {pct(j + 1)}% of the isotope.") for j in (0, 1, 2, 3, 4) if j != lo and j] + [(span(0.5 * lo, lo), "The upper ash is older than that, and the fossil lies below it.")],
                f"{pct(lo)}% is left after {lo} half-li{'fe' if lo == 1 else 'ves'}, or {years(half * lo)}, and {pct(lo + 1)}% after {lo + 1}, or {years(half * (lo + 1))}. The fossil is older than the ash above it and younger than the ash below.", stim, rank=False)


def lined_up_genes(rng, d):
    """7.6 and 7.9: how alike the sequences of species are."""
    size = 12
    base = [rng.choice("ACGT") for _ in range(size)]

    def change(seq, spots):
        s = list(seq)
        for p in spots:
            s[p] = rng.choice([b for b in "ACGT" if b != s[p]])
        return s
    spots = rng.sample(range(size), size)
    left, right_ = change(base, spots[:2]), change(base, spots[2:4])
    four = [left, change(left, spots[4:5]), right_, change(right_, spots[5:6 + rng.randrange(2)])]
    names = rng.sample("JKLMNPQRSTVW", 5)
    pairs = [{0, 1}, {2, 3}]
    order = rng.sample(range(4), 4)
    gap = lambda i, j: sum(x != y for x, y in zip(four[i], four[j]))
    group = lambda s: " ".join("".join(s[i:i + 4]) for i in range(0, size, 4))
    stim = table("The same stretch of one gene in four species", ["Species", "Bases"], [[names[i], group(four[i])] for i in order])
    if d == "easy":
        i, j = rng.sample(range(4), 2)
        g = gap(i, j)
        low = max(0, g - rng.randrange(4))
        return _ask(rng, f"In how many places do the sequences of Species {names[i]} and Species {names[j]} differ?", g,
                    [(v, f"Compare the {size} places one by one: {g} of them do not match.") for v in range(low, low + 4) if v != g],
                    f"Lined up, the two sequences differ in {count(g, 'places')} out of {size}. The fewer the differences, the more recent the last common ancestor is likely to be.", stim, rank=False)
    if d == "medium":
        i = rng.randrange(4)
        near = next(iter(next(p for p in pairs if i in p) - {i}))
        if any(gap(i, j) <= gap(i, near) + 1 for j in range(4) if j not in (i, near)):
            raise Degenerate
        four.append(change(base, spots[7:11]))                  # a fifth species, related to all of them farther back
        rest = [j for j in range(5) if j not in (i, near)]
        if gap(i, 4) <= gap(i, near) + 1:
            raise Degenerate
        stim = table("The same stretch of one gene in five species", ["Species", "Bases"], [[names[j], group(four[j])] for j in rng.sample(range(5), 5)])
        wrong = [(f"Species {names[j]}", f"Its sequence differs from that of Species {names[i]} in {gap(i, j)} places, and that of Species {names[near]} in only {gap(i, near)}.") for j in rest]
        return _ask(rng, f"Which species is most likely the closest relative of Species {names[i]}?", f"Species {names[near]}", wrong,
                    "Differences from Species " + names[i] + ": " + ", ".join(f"{names[j]} {gap(i, j)}" for j in sorted([near, *rest], key=lambda j: names[j])) + ". The fewest differences point to the most recent common ancestor.", stim)
    if any(gap(i, j) <= max(gap(0, 1), gap(2, 3)) + 1 for i in (0, 1) for j in (2, 3)):
        raise Degenerate
    say = lambda p, q: " and ".join(sorted(names[x] for x in p)) + " are closest relatives, and so are " + " and ".join(sorted(names[x] for x in q))
    wrong = []
    for p, q in (({0, 2}, {1, 3}), ({0, 3}, {1, 2})):
        i, j = sorted(p)
        wrong.append((say(*sorted((p, q), key=lambda s: min(names[x] for x in s))), f"{names[i]} and {names[j]} differ in {gap(i, j)} places. Each of them has a much closer match in the table."))
    wrong.append(("All four species are equally distant from one another", f"{names[0]} and {names[1]} differ in {gap(0, 1)} of {size} places, and {names[0]} and {names[2]} in {gap(0, 2)}."))
    return _ask(rng, "Which grouping do the sequences support?", say(*sorted(pairs, key=lambda s: min(names[x] for x in s))), wrong,
                f"{names[0]} and {names[1]} differ in {count(gap(0, 1), 'places')} and {names[2]} and {names[3]} in {gap(2, 3)}. Any other two differ in at least {min(gap(i, j) for i in (0, 1) for j in (2, 3))}.", stim)


KEEPS = {"one": "Nothing: they belong to one species", "mate": "Mates are not accepted, a barrier before fertilization",
         "die": "Embryos do not survive, a barrier after fertilization", "sterile": "Hybrids live but are sterile, a barrier after fertilization"}


def what_keeps_them_apart(rng, d):
    """7.10: reproductive isolation from the results of crosses."""
    hi, lo = lambda: rng.randint(80, 95), lambda: rng.randint(1, 7)
    rows = {"one": [hi(), hi(), hi()], "mate": [lo(), hi(), hi()], "die": [hi(), lo(), "–"], "sterile": [hi(), hi(), lo()]}
    order = rng.sample(sorted(rows), 4)
    animal = rng.choice(["frogs", "fruit flies", "crickets", "snails", "sticklebacks", "beetles"])
    stim = table("Crosses (%): pairs that mated, embryos that lived, young that were fertile", ["Pair", "Mated", "Lived", "Fertile"], [[i + 1, *rows[k]] for i, k in enumerate(order)])
    intro = f"Four pairs of populations of {animal} were crossed. For each pair, the table gives how often they mated, how many embryos lived, and how many of the young were fertile. "
    at = lambda k: f"Pair {order.index(k) + 1}"
    note = {"one": f"These two mate and leave fertile young, so nothing keeps them apart.", "mate": f"Only {rows['mate'][0]}% mated: these two are kept apart before fertilization.",
            "die": f"They mate, but only {rows['die'][1]}% of the embryos lived: the barrier acts after fertilization.", "sterile": f"The young live, but only {rows['sterile'][2]}% are fertile: the barrier acts after fertilization."}
    if d == "easy":
        return _ask(rng, intro + "Under the biological species concept, which pair belongs to one species?", at("one"), [(at(k), note[k]) for k in order if k != "one"],
                    f"{at('one')} mates readily, and {rows['one'][2]}% of the young are fertile. A species is a group whose members can interbreed and leave fertile young.", stim)
    if d == "medium":
        return _ask(rng, intro + "Which pair is kept apart by a prezygotic barrier?", at("mate"), [(at(k), note[k]) for k in order if k != "mate"],
                    f"Prezygotic means before fertilization. {at('mate')} hardly mates at all, but the few embryos that are formed do well.", stim)
    k = rng.choice(["die", "sterile", "die", "sterile", "mate", "one"])
    return _ask(rng, intro + f"What keeps the two populations of {at(k)} from exchanging genes?", KEEPS[k], [(KEEPS[j], {"one": "Then they would mate readily and have fertile young.", "mate": f"They mated in {rows[k][0]}% of the trials.",
                "die": f"Of their embryos, {rows[k][1]}% lived." if k != "die" else "", "sterile": "No young were raised to find out." if k == "die" else f"Of their young, {rows[k][2]}% were fertile."}[j] if j != "mate" or k != "mate" else "") for j in KEEPS if j != k],
                {"one": "They mate, the embryos live and the young are fertile. Genes can pass between them.", "mate": f"Only {rows['mate'][0]}% mated. The few embryos lived, so the barrier acts before fertilization: it is prezygotic.",
                 "die": f"They mate, and the eggs are fertilized, but only {rows['die'][1]}% of the embryos live. The barrier is postzygotic.", "sterile": f"They mate and the hybrids live, but only {rows['sterile'][2]}% of them are fertile. The barrier is postzygotic."}[k], stim)


NITROGEN = {  # step: (from and to, what the soil shows when it stops, who carries it out)
    "Nitrogen fixation": ("Bacteria in soil and in roots turn nitrogen gas into ammonia", "Less ammonia is made from the air, and plants run short of nitrogen", "bacteria"),
    "Nitrification": ("Soil bacteria turn ammonium into nitrate", "Ammonium builds up, and there is less nitrate", "bacteria"),
    "Denitrification": ("Bacteria in wet soil turn nitrate into nitrogen gas", "Nitrate builds up, and less nitrogen gas escapes to the air", "bacteria"),
    "Ammonification": ("Decomposers turn the nitrogen in dead matter into ammonium", "Nitrogen stays locked in dead matter, and there is less ammonium", "decomposers"),
    "Assimilation": ("Plants take up nitrate and build it into proteins", "Nitrate builds up, and less protein is made in leaves", "")}


def steps_of_nitrogen(rng, d):
    """8.2: the nitrogen cycle."""
    if d == "easy":
        step = rng.choice(list(NITROGEN))
        said = NITROGEN[step][0]
        return _ask(rng, f"{said}. What is this step of the nitrogen cycle called?", step, [(s, f"In {s.lower()}, {t[0][0].lower() + t[0][1:]}.") for s, t in NITROGEN.items() if s != step],
                    {"Nitrogen fixation": "Fixation takes nitrogen from the air, the largest store of it, and turns it into a form that living things can use.", "Nitrification": "Nitrification makes nitrate, the form that most plants take up most easily.",
                     "Denitrification": "Denitrification returns nitrogen to the air. The prefix “de-” tells that nitrate is taken away.", "Ammonification": "Ammonification returns the nitrogen of dead plants and animals to the soil as ammonium.",
                     "Assimilation": "To assimilate is to build into oneself. Animals then get their nitrogen by eating plants."}[step])
    if d == "medium":
        step = rng.choice([s for s in NITROGEN if NITROGEN[s][2]])
        place = rng.choice(["a forest", "a meadow", "a marsh", "an old field"])
        rest = [s for s in NITROGEN if s != step and NITROGEN[s][2]]
        return _ask(rng, f"In the soil of {place}, a pollutant kills only the {NITROGEN[step][2]} that carry out {step.lower()}. What should be found there some months later?", NITROGEN[step][1],
                    [(NITROGEN[s][1], f"That would follow if {s.lower()} had stopped. Those {NITROGEN[s][2]} are unharmed.") for s in rest],
                    f"In {step.lower()}, {NITROGEN[step][0][0].lower() + NITROGEN[step][0][1:]}. When a step stops, what goes into it piles up, and what comes out of it becomes scarce.")
    fix, fert = rng.choice([20, 30, 40, 60, 80]), rng.choice([0, 50, 70, 90, 110])
    crop, wash, gas = rng.choice([50, 60, 80, 100, 120]), rng.choice([5, 10, 15, 25]), rng.choice([5, 10, 15, 20])
    net = fix + fert - crop - wash - gas
    if abs(net) < 10 or abs(net) > 60 or net == -(crop - fert):
        raise Degenerate
    say = lambda v: f"It {'gains' if v > 0 else 'loses'} {abs(v)} kg"
    wrong = [(-net, "The amounts are right, and the direction is not. Add up what comes in and what goes out, and compare."), (net + gas, "Nitrogen gas that escapes leaves the field as well."), (net + wash, "Nitrate that is washed away leaves the field as well."),
             (fert - crop, "Count every flow, not only fertilizer and harvest."), (net - 2 * fix, "Fixation brings nitrogen in. It is added, not subtracted."), (net + wash + gas, "Two of the losses are left out: leaching and denitrification.")]
    head = [w for w in wrong[1:] if w[0]]
    rng.shuffle(head)
    return _ask(rng, "The table lists every flow of nitrogen into or out of the soil of one field in a year. How does the nitrogen in the soil change?", say(net), [(say(v), t) for v, t in [wrong[0], *head]],
                f"In: {fix} + {fert} = {fix + fert} kg. Out: {crop} + {wash} + {gas} = {crop + wash + gas} kg. The difference is {abs(net)} kg, a {'gain' if net > 0 else 'loss'}.",
                table("Nitrogen flows (kg per hectare)", ["Flow", "Amount"], [["Fixation by bacteria", fix], ["Fertilizer added", fert], ["Harvest taken away", crop], ["Nitrate washed away", wash], ["Denitrification", gas]]))


def carbon_in_the_air(rng, d):
    """8.2: the carbon cycle as a balance."""
    place = rng.choice(["a forest", "a wetland", "a prairie", "an island", "a valley"])
    there = "the " + place.split(" ")[1]
    P = rng.choice(range(100, 210, 10))
    R = rng.choice(range(40, 100, 5))
    D = rng.choice(range(20, 90, 5))
    B = rng.choice([5, 10, 15, 20, 30])
    net = R + D + B - P
    flows = [["Photosynthesis", P], ["Respiration of plants", R], ["Decomposition", D], ["Burning", B]]
    stim = table(f"Carbon exchanged between {there} and the air (tons per year)", ["Process", "Carbon"], flows)
    if d == "easy":
        up = rng.choice(range(5, 25, 5))
        which, note = rng.choice([("Photosynthesis", ""), ("Burning", "")])
        if which == "Photosynthesis":
            return _ask(rng, "Which process in the table takes carbon out of the air?", "Photosynthesis", [("Respiration of plants", "Plants respire too. That releases carbon dioxide."), ("Decomposition", "Decomposers respire as they feed on dead matter, which releases carbon dioxide."),
                        ("Burning", "Burning turns the carbon of wood or fuel into carbon dioxide.")], "In photosynthesis carbon dioxide from the air is built into sugars. The other three processes return carbon to the air.", stim, rank=False)
        total = R + D + B
        return _ask(rng, "How much carbon do the processes in the table release into the air in one year, all together?", f"{total} tons",
                    [(f"{total + P} tons", "Photosynthesis takes carbon out of the air. Leave it out."), (f"{R + D} tons", "Burning releases carbon dioxide too."), (f"{D + B} tons", "Plants respire as well, day and night."), (f"{P} tons", "That is what photosynthesis takes out of the air.")],
                    f"Respiration, decomposition and burning release carbon dioxide: {R} + {D} + {B} = {total} tons.", stim)
    if abs(net) < 10:
        raise Degenerate
    say = lambda v: f"It {'rises' if v > 0 else 'falls'} by {count(abs(v), 'tons')}"
    if d == "medium":
        wrong = [(-net, "The size is right. Photosynthesis takes carbon out of the air, and the other three put it in."), (net + 2 * P, "All four amounts are added here. Photosynthesis has to be subtracted."), (net - R, "The plants themselves respire as well."), (net - B, "Burning releases carbon dioxide too."), (net - D, "Decomposition releases carbon dioxide too.")]
        return _ask(rng, f"What do these processes together do to the amount of carbon in the air above {there} in one year?", say(net), [(say(v), t) for v, t in wrong if v], f"Into the air: {R} + {D} + {B} = {R + D + B} tons. Out of the air: {P} tons. So {abs(net)} tons more go {'in than come out' if net > 0 else 'out than come in'}.", stim)
    cut = rng.choice([20, 40, 50])
    P2, R2 = P * (100 - cut) // 100, R * (100 - cut) / 100
    if P * (100 - cut) % 100 or R2 != int(R2):
        raise Degenerate
    R2, more = int(R2), rng.choice([20, 40, 60])
    new = R2 + D + B + more - P2
    if abs(new) < 10 or new == net:
        raise Degenerate
    wrong = [(new - more, f"Burning now releases {more} tons more than before."), (R + D + B + more - P2, "Fewer plants also respire less."), (net, "That is the balance before the fire."), (R2 + D + B + more - P, "Fewer plants also take up less carbon."), (-new, "The size is right. Compare again what goes into the air with what comes out.")]
    return _ask(rng, f"A fire then burns {cut}% of the plants. In the year of the fire, photosynthesis and the respiration of plants both fall by {cut}%, burning releases {more} tons more, and decomposition stays the same. How does the amount of carbon in the air change in that year?", say(new),
                [(say(v), t) for v, t in wrong if v], f"Out of the air: {P2} tons. Into the air: {R2} + {D} + {B + more} = {R2 + D + B + more} tons. So {abs(new)} tons more go {'in than come out' if new > 0 else 'out than come in'}.", stim)


def how_fast_it_grows(rng, d):
    """8.3 and 8.4: births and deaths, exponential and logistic growth."""
    animal = rng.choice(["deer", "geese", "seals", "bison", "swans", "wild goats"])
    if d == "easy":
        n, b, m = rng.choice([200, 300, 400, 500, 800]), rng.choice(range(40, 160, 10)), rng.choice(range(20, 160, 10))
        if abs(b - m) < 10:
            raise Degenerate
        say = lambda v: f"It {'grows' if v > 0 else 'shrinks'} by {abs(v)}"
        return _ask(rng, f"A closed population of {n} {animal} has {b} births and {m} deaths in a year. How does its size change in that year?", say(b - m),
                    [(say(m - b), "Births add to a population, and deaths take away from it."), (say(b), "The deaths have to be taken into account as well."), (say(-m), "The births have to be taken into account as well."), (say(b + m), "Deaths are subtracted from births, not added.")],
                    f"dN/dt = B − D = {b} − {m} = {dec(b - m)}.".replace("-", "−"))
    if d == "medium":
        n = rng.choice([200, 400, 500, 600, 800, 1200])
        r = rng.choice([0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5])
        grow = r * n
        if grow != int(grow):
            raise Degenerate
        grow = int(grow)
        if rng.random() < 0.5:
            return _ask(rng, f"A population of {n:,} {animal} has more food and space than it can use. Its maximum per-capita growth rate is {r} per year. How fast is it growing?", f"{grow:,} per year",
                        [(f"{round(v):,} per year", note) for v, note in (
                            (n + grow, "That is about the size after one year, not the growth."), (n / r, f"Multiply {n:,} by {r}. Dividing gives more animals than there are."), (grow / 2, f"That would be a rate of {dec(r / 2, 3)} for each animal."), (grow / 10, f"Check the decimal point: {r} × {n:,} is {grow:,}."),
                            (grow * 3 / 4, f"That would be a rate of {dec(r * 3 / 4, 4)} for each animal."), (grow * 2, f"That would be a rate of {dec(r * 2)} for each animal.")) if abs(v - round(v)) < 1e-9],            # one that is not whole would stand out
                        f"Without limits growth is exponential: dN/dt = rN = {r} × {n:,} = {grow:,} per year.")
        m = rng.choice([20, 30, 40, 50, 60])
        b = grow + m
        return _ask(rng, f"In one year a population of {n:,} {animal} had {b:,} births and {m} deaths. What was its per-capita growth rate?", f"{dec(r)} per year",
                    [(f"{dec(b / n)} per year", "That is the birth rate. Subtract the deaths first."), (f"{dec((b + m) / n)} per year", "Subtract the deaths from the births. Do not add them."), (f"{dec(m / n, 3)} per year", "That is the death rate."), (f"{dec(n / grow)} per year", f"Divide the growth, {grow}, by the size of the population, not the other way round.")],
                    f"The population grew by {b:,} − {m} = {grow:,}. For each animal that is {grow:,} ÷ {n:,} = {dec(r)} per year.")
    rows = [(rng.choice([100, 200, 400, 500, 600, 800, 900]), rng.choice([1000, 2000]), rng.choice([0.1, 0.2, 0.3, 0.4, 0.5])) for _ in range(4)]
    g = [r * n * (k - n) / k for n, k, r in rows]
    top = max(range(4), key=lambda i: g[i])
    biggest, quickest = max(range(4), key=lambda i: rows[i][0]), max(range(4), key=lambda i: rows[i][2])
    if sorted(g)[-1] < 1.15 * sorted(g)[-2] or (top in (biggest, quickest) and rng.random() < 0.6) or len({x[0] for x in rows}) < 4 or len({x[2] for x in rows}) < 3:
        raise Degenerate
    more = lambda i: " It has the largest population, but it is close to its limit." if i == biggest and rows[i][0] > 0.7 * rows[i][1] else " It has the highest rate for each animal, but not the most new animals." if i == quickest else ""
    return _ask(rng, f"The table describes four populations of {animal}. Growth follows dN/dt = rN(K − N)/K. Which population gains the most animals each year at present?", f"Population {top + 1}",
                [(f"Population {i + 1}", f"It gains {dec(g[i], 0)} a year, and Population {top + 1} gains {dec(g[top], 0)}." + more(i)) for i in range(4) if i != top],
                f"For Population {top + 1}: {rows[top][2]} × {rows[top][0]} × ({rows[top][1]:,} − {rows[top][0]})/{rows[top][1]:,} = {dec(g[top], 1)} a year. The others gain " + ", ".join(dec(g[i], 1) for i in range(4) if i != top) + ".",
                table("Four populations", ["Population", "N", "K", "r"], [[i + 1, n, f"{k:,}", r] for i, (n, k, r) in enumerate(rows)]))


LAWS = {"Large population": "Chance changes the allele frequencies of a small population from one generation to the next.", "No migration": "Animals or seeds that arrive or leave carry alleles with them.",
        "No new mutations": "A mutation adds an allele that was not there before. At first only one individual or a few carry it.", "Random mating": "When mates are chosen by a trait or by nearness, genotypes do not occur in the expected proportions.",
        "No natural selection": "When some genotypes survive or reproduce better, their alleles become more common."}
CASES = [("Large population", "Eleven lizards live on a small rock in the sea. In one year, by luck, only three of them breed."), ("Large population", "A mountain meadow holds nine plants of a rare orchid. A falling stone happens to crush four of them."),
         ("Large population", "After a flood, only fourteen beetles are left in a valley. Which of them had survived had nothing to do with their traits."), ("No migration", "Every summer, wind carries pollen from one stand of a wild grass into another that lies downwind."),
         ("No migration", "Young wolves leave the pack in which they were born and join packs in the next valley, where they breed."), ("No migration", "Each year some salmon stray into the wrong river and spawn with the fish that live there."),
         ("No new mutations", "In a large population of flies, a change in one base gives rise to an allele that no fly had before."), ("No new mutations", "Radiation in an abandoned mine changes bases in the egg cells of the mice that live there."),
         ("Random mating", "In a large flock, tall geese pair with tall ones and short geese with short ones."), ("Random mating", "In a plant that grows in large stands, most flowers are fertilized by pollen from the same flower."),
         ("Random mating", "Snails on a wide hillside move so little that nearly all of them mate with close relatives."), ("No natural selection", "On dark rock, owls catch more pale mice than dark mice before the mice can breed."),
         ("No natural selection", "In a dry year, plants with deep roots set far more seed than plants with shallow roots."), ("No natural selection", "Moths with one version of an enzyme survive a new insecticide, and those with the other version die.")]


def condition_not_met(rng, d):
    """7.5: the conditions of Hardy-Weinberg equilibrium."""
    law, scene = rng.choice(CASES)
    wrong = [(k, t) for k, t in LAWS.items() if k != law]
    if d == "easy":
        return _ask(rng, f"{scene} Which condition for Hardy-Weinberg equilibrium is most clearly not met?", law, [(k, {"Large population": "Nothing here points to a small population.", "No migration": "Nothing arrives from another population or leaves for one.",
                    "No new mutations": "No new allele is mentioned.", "Random mating": "Nothing is said about who mates with whom.", "No natural selection": "No genotype is said to survive or reproduce better than another."}[k]) for k, _ in wrong], LAWS[law])
    others = {"Large population": "Alleles may be lost by chance, whether they are useful or not", "No migration": "Allele frequencies become more like those of the neighboring population", "No new mutations": "An allele that was not there before appears at a very low frequency",
              "Random mating": "There are fewer heterozygotes than expected, though the allele frequencies hardly change", "No natural selection": "Alleles that go with better survival or more seed or young become more common"}
    return _ask(rng, f"{scene} How will the population most likely depart from Hardy-Weinberg equilibrium?", others[law],
                [(others[k], {"Large population": "That is genetic drift, which matters most when a population is small.", "No migration": "That is gene flow. It needs a second population that exchanges members or pollen with this one.",
                              "No new mutations": "That takes a mutation, and none is described.", "Random mating": "That happens when like mates with like or relatives mate.", "No natural selection": "That is natural selection. It needs a difference in survival or reproduction that goes with a trait."}[k]) for k, _ in wrong],
                LAWS[law])


# setup, independent variable, dependent variable, two things kept constant, the control, three other tubes or plots, null hypothesis, three other statements
TRIALS = {"enzymes": [
    ("A student mixes catalase from potatoes with hydrogen peroxide at 5, 20, 35 and 50°C. The tubes have the same pH and the same amounts of enzyme and peroxide. She measures the height of the foam after one minute.",
     "The temperature of the tubes", "The height of the foam", ("The pH of the tubes", "The amount of enzyme"),
     "A tube at each temperature with water in place of the enzyme", [("A tube at 65°C with the same amounts of enzyme and peroxide", "This adds one more temperature. It does not show what happens without the enzyme."), ("A tube at 20°C with twice as much enzyme and peroxide", "This changes the amounts, which the student wants to keep the same."),
      ("A tube at each temperature with peroxide from another bottle", "This tests the bottles. It does not show whether the enzyme makes the foam.")],
     "Temperature has no effect on the height of the foam", [("The foam is highest in the tube that is kept at 35°C", "This is a prediction. The null hypothesis says that the factor makes no difference."), ("More enzyme gives a higher column of foam in a tube", "The amount of enzyme is the same in all tubes, so this is not tested."), ("Catalase has no effect on the hydrogen peroxide", "The student varies the temperature. All of her tubes contain catalase.")]),
    ("A researcher mixes amylase with starch at pH 4, 5, 6, 7 and 8. All tubes stand in the same water bath and hold the same amounts of enzyme and starch. He records how many minutes pass until the starch is gone.",
     "The pH of the tubes", "The time until the starch is gone", ("The temperature of the tubes", "The amount of starch"),
     "A tube at each pH with starch and no amylase", [("A tube at each pH with amylase and no starch", "Without starch there is nothing whose disappearance could be timed."), ("A tube at pH 9 with the same amounts of both", "This adds one more pH value. It does not show whether starch breaks down without the enzyme."), ("A tube at pH 7 that stands in a warmer bath", "This changes a second factor, the temperature.")],
     "The pH has no effect on the time until the starch is gone", [("The starch disappears soonest in the tube that has a pH of 7", "This is a prediction. The null hypothesis says that the factor makes no difference."), ("The amount of amylase has no effect on the time until the starch is gone", "The amount of enzyme is kept the same, so this is not tested."), ("The amylase is used up by the time that the starch is all gone", "An enzyme is not used up, and the experiment does not measure it.")]),
    ("Small disks cut from spinach leaves are placed in cups with water that contains baking soda, a source of carbon dioxide. The cups stand 10, 20, 30 or 40 cm from a lamp. The disks rise as they fill with oxygen. The students count the floating disks after ten minutes.",
     "The distance from the lamp", "The number of floating disks", ("The amount of baking soda", "The kind of leaf used"),
     "A cup of disks at each distance, wrapped so that no light enters", [("A cup of disks at 50 cm from the lamp with the same baking soda", "This adds one more distance. It does not show what happens without light."), ("A cup of disks at 10 cm from the lamp with twice the baking soda", "This changes a second factor, the amount of carbon dioxide."), ("A cup at each distance with baking soda and without any disks", "Without disks there is nothing to count.")],
     "The distance from the lamp has no effect on the number of floating disks", [("The amount of baking soda has no effect on the number of floating disks", "The amount of baking soda is the same in all cups, so this is not tested."), ("The closer a cup stands to the lamp, the more of its disks will float", "This is a prediction. The null hypothesis says that the factor makes no difference."), ("The disks of spinach leaves will all float at the end of ten minutes", "This does not mention the factor that is being tested.")]),
    ("Yeast is mixed with water and one of three sugars: glucose, sucrose or lactose. All flasks are kept at 30°C with the same mass of yeast and of sugar. The volume of gas is measured after 30 minutes.",
     "The kind of sugar", "The volume of gas", ("The mass of the yeast", "The temperature"),
     "A flask with yeast and water and no sugar", [("A flask with yeast, water and all three sugars", "This mixes the sugars. It does not show how much gas yeast makes without any."), ("A flask with yeast, water and twice the glucose", "This changes the amount of sugar, a second factor."), ("A flask with yeast, water and glucose at 40°C", "This changes the temperature, a second factor.")],
     "The kind of sugar has no effect on the volume of gas", [("The yeast makes no gas from any of the three sugars", "This says what happens, not whether the kinds of sugar differ."), ("Yeast makes the most gas from glucose of the three", "This is a prediction. The null hypothesis says that the factor makes no difference."), ("The temperature has no effect on the volume of gas", "The temperature is the same in all flasks, so this is not tested.")]),
    ("Germinating beans are kept in closed tubes with a substance that absorbs carbon dioxide. A researcher adds 0, 1, 2 or 4 mg of a drug that may slow respiration. After one hour he reads how much oxygen has been used. All tubes stand at 25°C and hold ten beans.",
     "The dose of the drug", "The volume of oxygen used", ("The number of beans", "The temperature"),
     "The tube with ten beans and no drug", [("The tube with ten beans and 1 mg", "This is the smallest dose, but it is still a dose."), ("The tube with ten beans and 4 mg", "This is the largest dose, where the effect should be greatest."), ("The tube with ten beans and 2 mg", "This is one of the doses that are being tested.")],
     "The dose of the drug has no effect on the oxygen used", [("The drug lowers the use of oxygen at each of the doses", "This is a prediction. The null hypothesis says that the factor makes no difference."), ("The temperature has no effect on the oxygen used", "The temperature is the same in all tubes, so this is not tested."), ("The beans need oxygen in order to carry out respiration", "This is known. It is not what the experiment tests.")]),
], "ecology": [
    ("Ten floating duckweed plants are put into each of 20 bowls. The bowls get 0, 5, 10 or 20 mg of phosphate. All stand under the same lamp. After two weeks the plants in each bowl are counted.",
     "The amount of phosphate", "The number of plants after two weeks", ("The light on the bowls", "The number of plants at the start"),
     "The bowls that get no phosphate", [("The bowls that get 5 mg of phosphate", "This is the smallest amount tested, but these bowls are still treated."), ("The bowls that get 20 mg of phosphate", "This is the largest amount, where the effect should be greatest."), ("The bowls that stand nearest the lamp", "All bowls get the same light. The light is a constant, not a group.")],
     "The amount of phosphate has no effect on the number of plants", [("The more phosphate a bowl gets, the more plants it will hold", "This is a prediction. The null hypothesis says that the factor makes no difference."), ("The light on a bowl has no effect on the number of plants", "The light is the same for all bowls, so this is not tested."), ("The duckweed cannot live for two weeks without any phosphate", "This is a claim about one group, not about whether the amounts differ in effect.")]),
    ("Small fish are watched in tanks of clean water. Into some tanks a researcher pours a cup of water from a tank with a larger fish that eats them. Into others he pours a cup of water from a tank with no fish. He measures how far apart the small fish swim.",
     "Where the added water comes from", "The distance between the small fish", ("The amount of water added", "The kind of small fish"),
     "The tanks that get water from a tank with no fish", [("The tanks that get water from the tank of the larger fish", "This is the treatment whose effect is being tested."), ("A tank in which small fish and the larger fish live together", "Then the small fish could see the larger one. The question is whether they respond to something in the water."), ("A tank that holds the larger fish and none of the small ones", "Without small fish there is no distance to measure.")],
     "Water from the larger fish has no effect on how far apart the small fish swim", [("Water from the larger fish makes the small fish swim closer to one another", "This is a prediction. The null hypothesis says that the factor makes no difference."), ("The amount of water that is added has no effect on how far apart they swim", "It is always one cup, so this is not tested."), ("Small fish can tell the larger fish from others by the way that it looks to them", "They cannot see the larger fish at any time.")]),
    ("Pine seedlings are planted in 30 pots of forest soil. In half of the pots the soil was first heated to kill its fungi and then given back its bacteria. All pots get the same light and water. After six months the seedlings are dried and weighed.",
     "Whether the soil contains living fungi", "The dry mass of the seedlings", ("The water that the pots get", "The light that the pots get"),
     "The pots with untreated forest soil", [("The pots whose soil had been heated", "The fungi were removed from these pots. That is the treatment."), ("The pots that were given the most water", "All pots get the same amount of water."), ("The pots with the heaviest seedlings", "Mass is what is measured at the end. It does not define a group.")],
     "The fungi have no effect on the dry mass of the seedlings", [("The fungi raise the dry mass of the seedlings in the pots", "This is a prediction. The null hypothesis says that the factor makes no difference."), ("The bacteria have no effect on the mass of the seedlings", "Both groups have bacteria, so their effect is not tested."), ("The seedlings grow faster in pots that get more light", "All pots get the same light.")]),
    ("Researchers put out 60 clay caterpillars on twigs in a park. A third are green, a third brown and a third bright red. All have the same size and hang at the same height. After two days they count how many of each color carry marks of beaks.",
     "The color of the caterpillars", "The number that carry marks of beaks", ("The size of the caterpillars", "The height at which they hang"),
     "Hanging the same three colors where no birds can reach them", [("Hanging twice as many green ones as there are red or brown", "This gives birds more green ones to find and makes the groups unequal."), ("Hanging the red ones higher up in the trees than the others", "This changes a second factor, the height."), ("Hanging a fourth group in blue beside the other three", "This adds one more color. It does not show whether the marks come from birds.")],
     "The color of a caterpillar has no effect on how often birds peck it", [("The red caterpillars are pecked less often than the brown or green ones", "This is a prediction. The null hypothesis says that the factor makes no difference."), ("The size of a caterpillar has no effect on how often birds peck it", "All of them have the same size, so this is not tested."), ("The birds of the park feed on caterpillars and not only on seeds or fruit", "This does not mention the color, which is the factor under test.")]),
    ("Crickets are kept in rooms at 15, 20, 25 and 30°C, with 12 males in each room. All get the same food and 12 hours of light a day. A microphone records how many times a minute the males chirp.",
     "The temperature of the rooms", "The number of chirps in a minute", ("The hours of light in a day", "The number of males in a room"),
     "Recording each room for a while without any crickets in it", [("Recording a fifth room of 12 males that is kept at 35°C", "This adds one more temperature. It does not show whether the sounds come from the crickets."), ("Recording the 25°C room with twice the number of males", "This changes a second factor, the number of males."), ("Recording the 15°C room for a much longer time of light", "This changes a second factor, the light.")],
     "Temperature has no effect on how often the crickets chirp", [("The crickets chirp more often in the rooms that are warmer", "This is a prediction. The null hypothesis says that the factor makes no difference."), ("The number of males has no effect on how often they chirp", "Every room has 12 males, so this is not tested."), ("The crickets chirp in order to attract females from afar", "This is a reason for chirping. The experiment does not test it.")]),
]}


def _trial(rng, d, kind):
    setup, iv, dv, same, control, others, null, other_hyps = rng.choice(TRIALS[kind])
    if d == "easy":
        first = rng.random() < 0.5
        right, ask_ = (iv, "independent") if first else (dv, "dependent")
        wrong = [((dv, "This is what is measured, the dependent variable.") if first else (iv, "This is what the researcher changes on purpose, the independent variable."))] + [(c, "This is kept the same throughout, so that it cannot explain a difference.") for c in same]
        return _ask(rng, f"{setup} What is the {ask_} variable?", right, wrong, "The independent variable is the one that is changed on purpose to see its effect." if first else "The dependent variable is the one that is measured to see whether it responds.")
    if d == "medium":
        return _ask(rng, f"{setup} Which would serve best as the control?", control, others, "A control leaves out what is supposed to cause the result and matches the other groups in everything else. It shows what would be seen anyway.")
    return _ask(rng, f"{setup} Which is the null hypothesis?", null, other_hyps, "A null hypothesis says that the factor under test makes no difference to what is measured. The data are then used to decide whether to reject it.")


def plan_an_enzyme_test(rng, d):
    """3.1 and practice 3: the parts of an experiment on enzymes, respiration or photosynthesis."""
    return _trial(rng, d, "enzymes")


def plan_a_field_test(rng, d):
    """8.1 and practice 3: the parts of an experiment on organisms and their surroundings."""
    return _trial(rng, d, "ecology")


SETS = {"apbio": CHEMISTRY + CELL + ENERGETICS + SIGNALS + HEREDITY + GENES + EVOLUTION + ECOLOGY}

COURSE = {"apbio": [
    (ENERGY, paying_with_atp, 3), (ENZ, plan_an_enzyme_test, 3), (HERED, cells_in_meiosis, 4), (HERED, two_genotypes, 3), (EVOL, clocks_in_rock, 3), (EVOL, lined_up_genes, 3),
    (EVOL, what_keeps_them_apart, 3), (EVOL, condition_not_met, {"easy": 4, "medium": 4}), (ECOL, steps_of_nitrogen, {"easy": 4, "medium": 4, "hard": 3}),
    (ECOL, carbon_in_the_air, 3), (ECOL, how_fast_it_grows, 3), (ECOL, plan_a_field_test, 3)]}

SCREENS = {
    CHEM: [("Where the atoms come from", "A cell builds its molecules from atoms that it takes in. Carbon, hydrogen and oxygen are in all four classes of large molecule. The other elements tell the classes apart, so labeled atoms can be followed into some molecules and not into others.",
            ["Nitrogen: in proteins and nucleic acids.", "Phosphorus: in nucleic acids and in the heads of phospholipids.", "Sulfur: in some amino acids, and so in proteins.", "Plants get carbon from carbon dioxide in the air. Their roots take up the rest as ions from the soil.",
             "Fatty acids: each double bond bends the chain, so unsaturated fats melt at lower temperatures."])],
    CELLS: [("Why cells have compartments", "Membranes inside a cell keep reactions apart that would disturb one another, and they give enzymes more surface to sit on. When a question changes a compartment, ask which of these two jobs is affected.",
             ["Lysosomes: enzymes that work in acid, kept away from the cytosol at about pH 7.2.", "Folds of the inner membrane of a mitochondrion: more room for transport chains and ATP synthase.", "Stacked thylakoids: more room for chlorophyll.", "Most prokaryotes have no such organelles, but some of their regions have special tasks."])],
    MEMB: [("A fluid mosaic", "Phospholipids and proteins drift sideways within a membrane. How easily they do so depends on the tails of the phospholipids and on temperature. Cholesterol, found in animal cells, keeps the membrane stable.",
            ["Tails with double bonds pack loosely: a more fluid membrane.", "Saturated tails pack closely: a stiffer one.", "Cold stiffens a membrane. Many organisms answer by adding double bonds.", "The outer side of a protein that lies among the tails is hydrophobic."])],
    ENZ: [("Planning an experiment", "Name four things before you judge an experiment: what is changed, what is measured, what is kept the same, and what the results are compared with.",
           ["Independent variable: the one that is changed on purpose.", "Dependent variable: the one that is measured.", "Control group: like the others, but without what is supposed to cause the effect.", "Null hypothesis: the independent variable has no effect on the dependent variable.", "Reject the null hypothesis only when the data differ from it by more than chance would explain."])],
    ENERGY: [("Energy in, order kept", "Order does not last by itself. A cell stays ordered only as long as energy comes in faster than it is lost. ATP links the reactions that release energy with the work that needs it.",
              ["First law: energy changes form and is never created.", "Second law: every change loses some energy as heat, and disorder in the surroundings grows.", "Coupling: the energy from splitting ATP drives a process that would not go by itself.", "Pathways run in many small steps, so that some of the energy can be captured.", "Glycolysis is found in all three domains, so it is very old."])],
    SIGNAL: [("Near and far", "Ask how far a signal travels. The distance tells you what kind of signal it can be and what would stop it.",
              ["Direct contact: surface molecules of two cells that touch. A filter between the cells stops it.", "Local signal: released molecules act on cells close by. They pass through a filter.", "Long distance: hormones travel in the blood to the cells that have the right receptor.", "A cell without a working receptor does not respond, however much signal there is."])],
    HERED: [("Meiosis, step by step", "The DNA is copied once, and then the cell divides twice. The first division separates homologous chromosomes, the second separates sister chromatids.",
             ["Prophase I: homologous chromosomes pair and can cross over.", "Metaphase I: pairs line up. In mitosis and in metaphase II, single chromosomes do.", "After division I the number is halved, but each chromosome still has two chromatids.",
              "Mistake in division I: gametes n + 1, n + 1, n − 1, n − 1. In division II: n, n, n + 1, n − 1.", "One genotype can give several phenotypes: soil pH, temperature or food can change how genes are expressed."])],
    EXPR: [("How DNA is packed, copied and capped", "The structure of a nucleic acid shows where it comes from, and each step of copying has its own enzyme.",
            ["Purines (A, G) have two rings, pyrimidines (C, T, U) one. A purine pairs with a pyrimidine.", "Eukaryotes: linear chromosomes wound on histones. Prokaryotes: usually one circle, often with small plasmids.", "Topoisomerase relaxes the twist ahead of the fork. Ligase joins the pieces of the lagging strand.",
             "mRNA in eukaryotes gets a cap, which helps ribosomes to attach, and a poly-A tail, which makes it last.", "Retroviruses copy RNA into DNA with reverse transcriptase."])],
    REG: [("Genes that move between bacteria", "Bacteria can pick up genes without inheriting them from a parent cell. This raises genetic variation. To find out how a gene moved, ask what would have stopped it.",
           ["Transformation: free DNA is taken up. An enzyme that destroys DNA stops it.", "Transduction: a virus carries the DNA. A filter that stops cells does not stop it.", "Conjugation: DNA passes between cells that touch. A filter stops it.", "Transposition: a stretch of DNA moves to another place in the genome."])],
    EVOL: [("How one species becomes two", "Under the biological species concept, a species is a group whose members can interbreed and leave fertile young. New species form when gene flow between populations stops.",
            ["Prezygotic barrier: no fertilization, because of place, time, behavior or structure.", "Postzygotic barrier: the embryos die, or the hybrids are sterile.", "Adaptive radiation: many species form quickly where many ways of living are open.", "Gradualism: slow, steady change. Punctuated equilibrium: long periods without change, then a quick one."]),
           ("Evidence and beginnings", "Evidence for evolution comes from fossils, structures, molecules and the places where species live. The best evidence is the kind that several fields agree on.",
            ["A fossil is younger than the ash below it and older than the ash above it.", "Eukaryotes share membrane-bound organelles, linear chromosomes and genes with introns.", "Low genetic diversity puts a population at risk when conditions change.", "Life began between about 3.9 and 3.5 billion years ago.", "RNA world: RNA may have stored information and sped up reactions before DNA and proteins did."])],
    ECOL: [("Four cycles of matter", "Energy flows through an ecosystem and leaves it as heat. Matter goes round. For each element, ask where the largest store is and which step brings it back.",
            ["Carbon: photosynthesis takes it out of the air. Respiration, decomposition and burning put it back.", "Nitrogen: the store is the air. Bacteria fix it, nitrify it and return it as gas.", "Phosphorus: the store is rock. It has no gas, so a harvest removes it for a long time.", "Water: plants return much of it to the air by transpiration."]),
           ("Behavior, body heat and disturbance", "A response is favored when it raises the number of offspring, of the animal itself or of its relatives.",
            ["Endotherms make heat by respiring, so they need far more food. Ectotherms warm up with their surroundings.", "Kin selection: an allele for helping can spread if the relatives who are helped carry it too.", "Keystone species: a small population with a large effect.", "Extra nutrients: algae grow, die and are decomposed, and the oxygen runs out."])],
}
