"""Hard-tier teaching screens for AP Biology: how to plan a problem of several steps.

For each skill: the plan for its hard questions, then a worked example in numbered steps that
ends with a check, and a third screen where the hard tier uses an idea the card does not teach.
All experiments are invented. Every number, codon and pathway is worked out again in
tools/tests/test_hard_lessons_science.py; the facts are in docs/fact-checks/v320-hl-science.md.
"""
from .hard_lessons import screen

HARD = {
    "bio_chemistry": [
        screen("Plan: find the atom, charge or bond",
               "Hard questions here follow one small part of a large molecule through a change. Name the molecule, then the part that matters: an atom such as phosphorus, the charge on a side chain, a hydrogen bond. Say what that part does. Then predict what happens when it is changed or counted.",
               ["Joining n units in a chain makes n − 1 bonds, and each bond releases one molecule of water.",
                "Phosphorus is in nucleic acids and phospholipids. Sulfur is in proteins.",
                "A swapped side chain matters if its charge or its attraction to water changes. A second swap can restore the fit.",
                "DNA: A pairs with T by 2 hydrogen bonds, G with C by 3. So A = T and G = C in amount."]),
        screen("Worked example: count the water",
               "A plant joins 500 molecules of glucose (180 g/mol) into one unbranched chain of starch. Water has a molar mass of 18 g/mol. What is the molar mass of the chain? How many molecules of water does an enzyme use to cut it completely into pieces of two glucose units?",
               ["Count bonds, not units. A chain has one bond fewer than it has units.",
                "Building releases water and cutting uses it, one molecule for each bond."],
               "1. Before joining: 500 × 180 = 90,000 g/mol.\n"
               "2. Bonds made: 500 − 1 = 499. Water released: 499 × 18 = 8,982 g/mol.\n"
               "3. Chain: 90,000 − 8,982 = 81,018 g/mol.\n"
               "4. Pieces of two: 500 ÷ 2 = 250. Cutting a chain into 250 pieces takes 249 cuts, so 249 waters.\n"
               "5. Check: each piece keeps 1 bond, 250 in all, and 250 + 249 = 499, the number of bonds at the start."),
    ],
    "bio_cells": [
        screen("Plan: choose the route or the ratio",
               "Decide what kind of question it is. For a labeled protein, write its route and mark where a drug blocks it. For the size or shape of a cell, compare surface with volume. For a table of organelles, name what the cell does most of, and find the column that shows it.",
               ["Shipped proteins: rough ER → Golgi → vesicle → plasma membrane. The label piles up just before a block.",
                "Proteins used in the cytosol never enter that route, so a block there does not affect them.",
                "Cube of side s: surface 6s², volume s³, ratio 6 ÷ s. Half the side gives twice the ratio.",
                "Common slip: the larger cell has more surface, but less surface for each unit of volume."]),
        screen("Worked example: shape and supply",
               "Two cells have the same volume. Cell A is a cube 10 µm on a side. Cell B is a flat sheet, 100 µm by 10 µm by 1 µm. Oxygen crosses each square micrometer of membrane at the same rate. In which cell does each cubic micrometer get more oxygen, and how many times as much?",
               ["Supply depends on surface, need depends on volume, so the ratio decides.",
                "A flat box has three pairs of faces, so find three areas, add them and double the sum."],
               "1. Volumes: A 10 × 10 × 10 = 1,000 µm³. B 100 × 10 × 1 = 1,000 µm³.\n"
               "2. Surface of A: 6 × 100 = 600 µm².\n"
               "3. Surface of B: 2(1,000 + 100 + 10) = 2,220 µm².\n"
               "4. Surface for each µm³: A 600 ÷ 1,000 = 0.6 µm², B 2,220 ÷ 1,000 = 2.22 µm².\n"
               "5. B gets 2.22 ÷ 0.6 = 3.7 times as much.\n"
               "6. Check: in a sheet 1 µm thick no point is more than 0.5 µm from the membrane. In the cube the center is 5 µm away."),
    ],
    "bio_membranes": [
        screen("Plan: one Ψ for each side",
               "Water questions need one number for each side of the membrane. Work out Ψ = Ψs + Ψp for the cell and for the solution. Water moves toward the lower Ψ until the two are equal. For other substances, ask what moves them: their own gradient, or a gradient that was paid for with ATP.",
               ["Open container: Ψp = 0, so Ψ of the solution is just Ψs.",
                "At equilibrium set the two values of Ψ equal, then solve for the Ψp of the cell.",
                "Compare solutions by particles, i × C: sucrose has i = 1, NaCl 2 and MgCl₂ 3.",
                "A carrier that brings in H⁺ together with a sugar stops when the H⁺ gradient is gone."]),
        screen("Worked example: a cell in salt water",
               "A plant cell has Ψs = −9.0 bars and Ψp = 3.0 bars. It is put in an open beaker of 0.10 M NaCl at 27°C (300 K). Which way does water move, and what is Ψp of the cell at equilibrium? Assume that Ψs of the cell hardly changes. (Ψs = −iCRT, R = 0.0831 L·bar/(mol·K))",
               ["NaCl separates into two ions, so i = 2.",
                "“Higher” with negative numbers: −5.0 is higher than −6.0."],
               "1. Solution: Ψs = −(2)(0.10)(0.0831)(300) = −5.0 bars. The beaker is open, so Ψ = −5.0 bars.\n"
               "2. Cell: Ψ = −9.0 + 3.0 = −6.0 bars.\n"
               "3. Water moves toward the lower Ψ, into the cell.\n"
               "4. At equilibrium −9.0 + Ψp = −5.0, so Ψp = 4.0 bars.\n"
               "5. Check: water came in, so the cell presses harder on its wall. Ψp rose from 3.0 to 4.0 bars."),
    ],
    "bio_enzymes": [
        screen("Plan: what limits the rate?",
               "Before you explain a result, find what holds the reaction back: too little substrate, too little working enzyme, or a missing step before it. On a graph of rate against substrate, look at the right-hand end. If the curve is flat there, every active site is busy and more substrate cannot help.",
               ["On the flat part the rate goes up only with more enzyme: twice the enzyme, twice the rate.",
                "Chain of reactions: a mutant grows on any substance made after its missing step, not before it.",
                "So the last product helps every mutant, and the first substance helps the fewest.",
                "An enzyme changes how fast the product forms, not how much energy the reaction releases."]),
        screen("Worked example: which step is broken?",
               "A mold makes W, X, Y and Z in a chain, in an unknown order. Three strains each lack one enzyme. Strain 1 grows if it is given X or Z. Strain 2 grows only if it is given Z. Strain 3 grows if it is given X, Y or Z. W helps none of them. Find the order, and say what builds up in Strain 1.",
               ["Count the strains that each substance helps. The more strains it helps, the later it is made.",
                "What builds up is the substance just before the missing step."],
               "1. Strains helped: Z 3, X 2, Y 1, W 0.\n"
               "2. The order is W → Y → X → Z.\n"
               "3. Strain 1 grows with X but not with Y, so it cannot turn Y into X.\n"
               "4. Y is still made and is not used, so Y builds up.\n"
               "5. Check with the others: Strain 2 cannot turn X into Z, and only Z helps it. Strain 3 cannot turn W into Y, and everything after W helps it."),
        screen("Which control is missing?",
               "A control has everything the test has except the one thing you want to blame. List what is in each tube. If the two tubes you compare differ in two things, either one could be the cause, and the experiment does not support the claim yet.",
               ["The tube to add differs from the test tube in one thing only.",
                "Something dissolved in alcohol or salt water needs a tube with that liquid alone.",
                "Controlled variables are kept the same in every tube. The control group is one of the tubes."]),
    ],
    "bio_energetics": [
        screen("Plan: electrons, then H⁺, then ATP",
               "Write the chain in order: electrons pass along the carriers, that pumps H⁺ across the membrane, and the H⁺ that flows back drives ATP synthase. Mark where a drug or mutation acts and follow the effect in both directions. Everything after a block lacks its supply, and what comes before it backs up.",
               ["Electron flow blocked: oxygen use, H⁺ gradient and ATP all fall.",
                "Membrane leaks H⁺: the gradient and ATP fall, but electrons flow faster and oxygen use rises.",
                "ATP synthase blocked: the gradient grows, electron flow slows, and oxygen use falls.",
                "In the light a gas meter shows photosynthesis minus respiration. In the dark it shows respiration alone."]),
        screen("Worked example: how much light to break even?",
               "In bright light a potted plant takes 12 mg of CO₂ out of the air each hour. In the dark it gives off 4 mg each hour. Respiration goes on at the same rate day and night. How fast does photosynthesis take up CO₂ in the light? How many hours of light a day does the plant need just to break even?",
               ["12 mg is a net figure. Respiration is hidden inside it.",
                "Break even means that the CO₂ taken up in the light equals the CO₂ given off in the dark."],
               "1. In the light: photosynthesis − respiration = 12, and respiration is 4. So photosynthesis takes up 16 mg each hour.\n"
               "2. Let L be the hours of light. Taken up over the light hours: 12L.\n"
               "3. Given off over the dark hours: 4(24 − L).\n"
               "4. 12L = 96 − 4L, so 16L = 96 and L = 6 hours.\n"
               "5. Check: 6 hours of light take up 72 mg and 18 hours of dark give off 72 mg."),
    ],
    "bio_signaling": [
        screen("Plan: start next to the response",
               "Write the pathway as a line of steps and mark each one “turns on” or “shuts off”. Find the changed protein that is nearest to the response. Set it on or off as the question says, and work forward from there. What happens earlier in the line no longer matters.",
               ["Two “shuts off” steps in a row act like one “turns on”.",
                "A treatment works only if it acts at or after the protein that is stuck. Blocking the receptor is too early.",
                "Amplification: multiply the numbers along the line. If 3/4 of one step is lost, 1/4 of the response is left.",
                "Negative feedback: if the last hormone is high and the first one is high too, the brake is not working."]),
        screen("Worked example: a mutant and a drug",
               "A signal turns on protein K. K shuts off protein L. L shuts off a pigment gene. Something that is turned on by a step is off without it, and something that is shut off is on without it. Mutant cells lack L. They are given the signal and a drug that blocks K. Is the pigment made?",
               ["Do the normal cell first. It tells you what the signal is for.",
                "The drug and the mutation do not have equal say. The one nearer the gene decides."],
               "1. Normal cell, no signal: K off, L on, gene off.\n"
               "2. Normal cell with the signal: K on, L off, gene on.\n"
               "3. Normal cell with the signal and the drug: K blocked, L on, gene off.\n"
               "4. Mutant cell: L is missing, so nothing shuts off the gene. It is on, with or without the drug.\n"
               "5. The pigment is made.\n"
               "6. Check: the drug acts on K, which comes before L. K works only through L, so without L it has no effect."),
    ],
    "bio_cell_cycle": [
        screen("Plan: count chromosomes and DNA apart",
               "Keep two counts side by side. The number of chromosomes changes only when chromatids separate or a cell divides. The amount of DNA doubles in S phase and is halved each time a cell divides. Go through the stages in order and write both numbers at each one.",
               ["After S phase: twice the DNA, but the same number of chromosomes, because the copies are still joined.",
                "Anaphase of mitosis: the chromatids separate, so the count doubles until the cell divides.",
                "Meiosis I separates homologous pairs and halves the count. Meiosis II separates the chromatids.",
                "If a drug leaves every cell with doubled DNA, the cells finished S phase but could not divide."]),
        screen("Worked example: from body cell to egg",
               "A body cell of an animal has 26 chromosomes and 5 pg of DNA in G1. A cell like it enters meiosis. How many chromosomes and how much DNA are in one cell after meiosis I, and in one cell after meiosis II?",
               ["Write S phase as a stage of its own. Leaving it out makes every later amount of DNA half as large as it is.",
                "Both divisions halve the DNA. Only the first halves the number of chromosomes."],
               "1. G1: 26 chromosomes, 5 pg.\n"
               "2. After S phase: 26 chromosomes, each of two chromatids, 10 pg.\n"
               "3. After meiosis I: 13 chromosomes, still of two chromatids, 5 pg.\n"
               "4. After meiosis II: 13 chromosomes of one chromatid, 2.5 pg.\n"
               "5. Check: an egg and a sperm together must rebuild the body cell: 13 + 13 = 26 chromosomes and 2.5 + 2.5 = 5 pg."),
        screen("Gas pedals and brakes",
               "Genes that control division are of two kinds. Some push it forward, such as proto-oncogenes and the genes for cyclins. Others stop it when something is wrong: tumor suppressor genes. Ask which kind has changed, and how many of the two copies must change to have an effect.",
               ["Pusher stuck on: one mutant copy is enough, because the normal copy cannot switch it off.",
                "Brake lost: as a rule both copies must fail, because one working copy still makes the protein.",
                "Two proteins that work only as a pair: the scarcer one sets how many pairs there are.",
                "If the cyclin that starts mitosis is not broken down, the cell cannot finish mitosis."]),
    ],
    "bio_heredity": [
        screen("Plan: genotypes first, then multiply",
               "Write the genotype of everyone you can be sure of, starting with those who show the recessive trait. Then decide what kind of chance is asked for: a ratio from a cross, the chance that a person is a carrier, or a recombination frequency. Multiply chances that must all come true.",
               ["Unaffected child of two carriers: aa is ruled out, so the chance of being Aa is 2/3, not 1/2.",
                "Map units = recombinants ÷ all offspring × 100. The recombinants are the two smallest classes.",
                "The cross gives other results when the parents are switched: suspect the X chromosome.",
                "Three linked genes: the pair farthest apart are the two outside ones."]),
        screen("Worked example: a rare combination",
               "Two genes are 12 map units apart. A true-breeding AAbb parent is crossed with a true-breeding aaBB parent. Their AaBb offspring are crossed with aabb, and 400 young are raised. About how many are expected to be aabb?",
               ["Ask which alleles came in together. Here one chromosome carries A with b and the other a with B.",
                "The class aabb is not always a parental class. It depends on the cross."],
               "1. The AaBb animals got the chromosome Ab from one parent and aB from the other.\n"
               "2. An aabb child needs a gamete ab. That is a new combination, made only by crossing over.\n"
               "3. 12 map units mean 12% recombinant gametes: half AB, half ab. So 6% are ab.\n"
               "4. The other parent gives only ab. Expected: 400 × 0.06 = 24.\n"
               "5. Check: genes on different chromosomes would give 1/4 of 400, or 100. Linkage makes a new combination rarer, and 24 is less than 100."),
    ],
    "bio_expression": [
        screen("Plan: write the strands, mark the frame",
               "Write the sequence with its 5' and 3' ends. mRNA pairs with the template strand and runs the opposite way, so read the template from its 3' end. Split the mRNA into threes from the start codon. Only then ask what a mutation does to those groups of three.",
               ["Bases lost or added: a multiple of 3 keeps the frame. Any other number changes every codon after it.",
                "A skipped exon: divide its length by 3. With no remainder, whole amino acids are lost and the rest is normal.",
                "Two frameshifts repair each other if together they add up to a multiple of 3.",
                "Copying DNA: follow strands, not molecules. The old strands are never lost, only shared out."]),
        screen("Worked example: one base lost",
               "The template strand of a gene begins 3'-TACGGACTAACC-5'. What are the first four amino acids? What are the first three if the first G is lost? (AUG Met, CCU Pro, GAU Asp, UGG Trp, CUG Leu, AUU Ile)",
               ["The template is already written from its 3' end, so the mRNA comes out from 5' to 3'.",
                "RNA has U where DNA would have T."],
               "1. Pair each base: the mRNA is 5'-AUG CCU GAU UGG-3'.\n"
               "2. Read it: Met–Pro–Asp–Trp.\n"
               "3. The first G in the template pairs with the first C in the mRNA. Take it out: 5'-AUG CUG AUU GG-3'.\n"
               "4. Read it: Met–Leu–Ile. Every codon after the start is new.\n"
               "5. Check: one base is not a multiple of 3, so a frameshift is expected. With three neighboring bases lost, the frame would return."),
    ],
    "bio_regulation": [
        screen("Plan: run the switch both ways",
               "Make a small table with two columns: signal absent and signal present. In each column ask which proteins sit on the DNA, and then whether RNA polymerase can start. Fill it in for the normal cell first and for the mutant second. The column that differs is the answer.",
               ["Repressor that cannot bind the DNA: the genes are always on. Repressor that cannot let go: always off.",
                "Added copy of a normal repressor gene: it helps if the repressor was missing, not if the operator is broken.",
                "Gene spliced into one resistance gene: the right colonies resist the other drug and die from this one.",
                "Bands on a gel must add up to the whole. If they fall short, two pieces have the same size."]),
        screen("Worked example: a repressor that holds on",
               "In E. coli, lactose makes the lac repressor let go of the operator. A mutant makes a repressor that binds the operator but cannot bind lactose. A plasmid with a normal repressor gene is added to it. Are the lac genes transcribed when lactose is present?",
               ["Both kinds of repressor are now in the cell. Follow each one separately.",
                "Compare with a mutant that makes no working repressor: there the normal gene does restore control."],
               "1. Normal cell: without lactose the repressor sits on the operator, off. With lactose it lets go, on.\n"
               "2. Mutant: lactose cannot reach the repressor. Off without lactose and off with it.\n"
               "3. With the plasmid and lactose: the normal repressor lets go, but the mutant one stays on the operator.\n"
               "4. RNA polymerase is blocked. The genes are not transcribed.\n"
               "5. Check: one repressor on the operator is enough to block it, so the kind that cannot let go decides."),
    ],
    "bio_evolution": [
        screen("Plan: allele frequency first",
               "Find the allele frequency before anything else. In a table of genotypes count alleles: two in each homozygote, one in each heterozygote. If you know only how many show the recessive trait, that share is q², and only at equilibrium. Then p², 2pq and q² tell you what to expect.",
               ["Some die before breeding: divide by the survivors, not by the number at the start.",
                "Two groups mix: average their frequencies, weighted by the size of each group. Then use 2pq.",
                "Fitness = share that survives × young for each survivor. The largest product spreads fastest.",
                "Same conditions, different directions of change: drift. The same direction every time: selection."]),
        screen("Worked example: is it at equilibrium?",
               "A sample of 200 snails from a large hillside has 90 with genotype AA, 60 with Aa and 50 with aa. Is the population in Hardy–Weinberg equilibrium for this gene? If not, what is out of line?",
               ["Do not start from q² = 50/200. That would assume the very thing you are asked to test.",
                "200 snails hold 400 alleles."],
               "1. Alleles A: 2(90) + 60 = 240. p = 240 ÷ 400 = 0.6, so q = 0.4.\n"
               "2. Expected: AA 0.36(200) = 72, Aa 2(0.6)(0.4)(200) = 96, aa 0.16(200) = 32.\n"
               "3. Observed: 90, 60 and 50. There are far fewer heterozygotes than expected.\n"
               "4. So it is not at equilibrium. Snails that mate mostly with near neighbors could give this pattern.\n"
               "5. Check: 72 + 96 + 32 = 200. The expected counts must add up to the sample."),
    ],
    "bio_ecology": [
        screen("Plan: write the balance in words",
               "Most numbers here come from a balance. Clear bottle: photosynthesis minus respiration. Animal: food eaten = waste + respiration + new tissue. Population: births and arrivals minus deaths and departures. Write the balance in words, fill in what you know, and solve for the missing part.",
               ["Dark bottle: respiration alone. Add it to the net gain in the clear bottle to get gross production.",
                "Chain held down by predators: change the top, then switch between more and fewer at each step down.",
                "dN/dt = rN(K − N)/K is largest at N = K/2 and the same at equal distances on either side of it.",
                "Species grown alone and together: only the difference between the two shows competition."]),
        screen("Worked example: life at the bottom",
               "Bottles of lake water with 8.0 mg/L of oxygen hang for a day at two depths. At 2 m the clear bottle ends at 11.0 and the dark one at 7.2. At 12 m the clear one ends at 7.6 and the dark one at 7.2. Is there photosynthesis at 12 m, and could the algae live there for long?",
               ["Compare the clear bottle with the dark one for photosynthesis, and with the start for the net result.",
                "A fall in the clear bottle does not mean that there was no photosynthesis."],
               "1. Respiration at both depths: 8.0 − 7.2 = 0.8 mg/L.\n"
               "2. Gross production at 2 m: 11.0 − 7.2 = 3.8 mg/L. At 12 m: 7.6 − 7.2 = 0.4 mg/L.\n"
               "3. So there is some photosynthesis at 12 m.\n"
               "4. Net at 12 m: 0.4 − 0.8 = −0.4 mg/L. The algae use more than they make and cannot last there.\n"
               "5. Check: net is also clear bottle − start, 7.6 − 8.0 = −0.4. At 2 m it is 3.8 − 0.8 = 3.0, and 11.0 − 8.0 = 3.0."),
        screen("Mark and recapture: which way is it off?",
               "N = M × C ÷ R assumes that the second catch has the same share of marked animals as the whole population. A problem matters only if it changes that share. Ask whether marked animals turn up too often or too seldom in the second catch. R is underneath, so N moves the other way.",
               ["Marked animals caught too seldom: R too small, so N is too large.",
                "Marked animals caught too often: R too large, so N is too small.",
                "Something that affects marked and unmarked animals alike leaves the share, and N, as it was."]),
    ],
}
