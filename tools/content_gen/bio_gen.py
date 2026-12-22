"""Concept tables and calculation families for AP Biology."""
from __future__ import annotations

from .ap_core import dec, table_of, text
from .concept_gen import topic

TAGS = ["biology"]


# Pairs of concepts too close to be offered against each other (one is a kind
# of the other, or a situation showing one fairly shows both).
OVERLAPS = {
    "bio_chemistry": ("hydrogen bond ~ cohesion, nucleic acid; carbohydrate ~ dehydration synthesis; "
                      "protein ~ primary structure, hydrolysis"),
    "bio_cells": "ribosome ~ rough endoplasmic reticulum; endosymbiosis ~ mitochondrion, chloroplast",
    "bio_membranes": ("phospholipid bilayer ~ selective permeability; aquaporin ~ facilitated diffusion, osmosis; "
                      "active transport ~ sodium-potassium pump, selective permeability"),
    "bio_enzymes": ("active site ~ substrate, induced fit; allosteric regulation ~ noncompetitive inhibitor, feedback inhibition, cofactor"),
    "bio_energetics": ("light reactions ~ photolysis, electron transport chain; Calvin cycle ~ carbon fixation; "
                       "electron transport chain ~ chemiosmosis, final electron acceptor; glycolysis ~ fermentation"),
    "bio_signaling": "ligand ~ reception; signal transduction ~ phosphorylation cascade, second messenger",
    "bio_cell_cycle": "interphase ~ S phase; cell cycle checkpoint ~ cyclin, metaphase, tumor suppressor gene",
    "bio_heredity": "crossing over ~ linked genes",
    "bio_expression": "semiconservative replication ~ DNA polymerase; translation ~ codon; point mutation ~ silent mutation",
    "bio_regulation": "operon ~ repressor; transcription factor ~ cell differentiation",
    "bio_evolution": ("natural selection ~ directional selection, stabilizing selection, disruptive selection; "
                      "genetic drift ~ bottleneck effect, founder effect"),
    "bio_ecology": "logistic growth ~ carrying capacity, density-dependent factor; keystone species ~ trophic cascade; invasive species ~ exponential growth",
}


def _t(skill, title, intro, block, extra=()):
    return topic(skill, title, intro, block, prefix="bi_" + skill.split("_", 1)[1][:6], tags=TAGS, extra=extra,
                 overlap=OVERLAPS.get(skill, ""))


def _nq(rng, prompt, right, wrong, *, sub, why, tags=()):
    seen, opts = {right}, []
    for w, note in wrong:
        if w not in seen:
            seen.add(w)
            opts.append((w, note))
    return text(rng, prompt, right, opts[:4], sub=sub, why=why, tags=TAGS + list(tags))


# --------------------------------------------------------------------------- calculations

def bi_punnett(rng, d):
    """Probabilities from monohybrid and dihybrid crosses."""
    trait, dom, rec = rng.choice([("flower color", "purple", "white"), ("seed shape", "round", "wrinkled"), ("fur color", "black", "brown"),
                                  ("wing shape", "normal", "vestigial"), ("stem height", "tall", "short")])
    if d == "easy":
        cross, frac, how = rng.choice([("Aa × Aa", "1/4", "The offspring are 1 AA : 2 Aa : 1 aa."), ("Aa × aa", "1/2", "The offspring are 1 Aa : 1 aa."),
                                       ("AA × aa", "0", "Every offspring is Aa."), ("aa × aa", "1", "Every offspring is aa.")])
        return _nq(rng, f"For {trait}, {dom} (A) is dominant to {rec} (a). In the cross {cross}, what fraction of the offspring "
                        f"are expected to be {rec}?", frac,
                   [(f, "Draw the Punnett square and count the aa offspring.") for f in ("1/4", "1/2", "3/4", "0", "1")],
                   sub="mendelian_genetics", tags=["punnett"], why=f"{how} Only aa offspring are {rec}.")
    if d == "medium":
        cross, ask, frac, how = rng.choice([
            ("Aa × Aa", "heterozygous", "1/2", "The offspring are 1 AA : 2 Aa : 1 aa, so the fraction that is Aa is 2/4 = 1/2."),
            ("Aa × Aa", f"{dom}", "3/4", "AA and Aa both show the dominant trait, so the fraction is 3/4."),
            ("Aa × aa", "heterozygous", "1/2", "The offspring are 1 Aa : 1 aa, so the fraction is 1/2."),
            ("AA × Aa", "heterozygous", "1/2", "The offspring are 1 AA : 1 Aa, so the fraction is 1/2."),
            ("AA × Aa", f"{dom}", "1", "Every offspring has at least one A, so the fraction is 1."),
            ("Aa × Aa", "homozygous", "1/2", "AA and aa together make up 2/4 = 1/2.")])
        return _nq(rng, f"For {trait}, {dom} (A) is dominant to {rec} (a). In the cross {cross}, what fraction of the offspring "
                        f"are expected to be {ask}?", frac,
                   [(f, "Count the matching genotypes in the Punnett square.") for f in ("1/4", "1/2", "3/4", "1", "0")],
                   sub="mendelian_genetics", tags=["punnett"], why=how)
    cross, ask, frac, how = rng.choice([
        ("AaBb × AaBb", "dominant for both traits", "9/16", "(3/4)(3/4) = 9/16."), ("AaBb × AaBb", "recessive for both traits", "1/16", "(1/4)(1/4) = 1/16."),
        ("AaBb × AaBb", "dominant for the first trait and recessive for the second", "3/16", "(3/4)(1/4) = 3/16."),
        ("AaBb × aabb", "recessive for both traits", "1/4", "(1/2)(1/2) = 1/4."), ("AaBb × aabb", "dominant for both traits", "1/4", "(1/2)(1/2) = 1/4."),
        ("AaBb × Aabb", "dominant for both traits", "3/8", "(3/4)(1/2) = 3/8."), ("AaBb × AaBB", "dominant for both traits", "3/4", "(3/4)(1) = 3/4."),
        ("AaBb × Aabb", "recessive for both traits", "1/8", "(1/4)(1/2) = 1/8.")])
    return _nq(rng, f"Two genes assort independently, and A and B are each completely dominant. In the cross {cross}, what "
                    f"fraction of the offspring are expected to be {ask}?", frac,
               [(f, "Find the probability for each gene separately, then multiply.") for f in ("9/16", "3/16", "1/16", "1/4", "3/8", "1/8", "3/4", "1/2")],
               sub="mendelian_genetics", tags=["dihybrid"], why=f"Treat each gene separately and multiply: {how}")


def bi_hardy(rng, d):
    """Hardy-Weinberg allele and genotype frequencies."""
    q = rng.choice([0.1, 0.2, 0.3, 0.4, 0.6, 0.7])
    p = round(1 - q, 1)
    q2, het, p2 = round(q * q, 2), round(2 * p * q, 2), round(p * p, 2)
    base = f"In a population in Hardy-Weinberg equilibrium, {dec(q2 * 100, 0)}% of individuals show the recessive phenotype. "
    if d == "easy":
        return _nq(rng, base + "What is the frequency of the recessive allele (q)?", dec(q),
                   [(dec(q2), "That is q², the frequency of the recessive genotype; take the square root."), (dec(p), "That is p, the frequency of the dominant allele."),
                    (dec(q2 / 2, 3), "Take the square root of q².")], sub="hardy_weinberg", tags=["hardy_weinberg"], why=f"q² = {dec(q2)}, so q = √{dec(q2)} = {dec(q)}.")
    if d == "medium":
        return _nq(rng, base + "What is the frequency of the dominant allele (p)?", dec(p),
                   [(dec(q), "That is q; p = 1 − q."), (dec(1 - q2), "Subtract q, not q², from 1."), (dec(p2), "That is p², the frequency of homozygous dominant individuals.")],
                   sub="hardy_weinberg", tags=["hardy_weinberg"], why=f"q = √{dec(q2)} = {dec(q)}, so p = 1 − {dec(q)} = {dec(p)}.")
    return _nq(rng, base + "What fraction of the population is expected to be heterozygous?", dec(het),
               [(dec(p * q), "The heterozygote frequency is 2pq."), (dec(p2), "That is p²."), (dec(1 - q2), "That includes homozygous dominant individuals too."),
                (dec(p), "That is the allele frequency p.")], sub="hardy_weinberg", tags=["hardy_weinberg"],
               why=f"q = {dec(q)} and p = {dec(p)}, so 2pq = 2({dec(p)})({dec(q)}) = {dec(het)}.")


def bi_energy(rng, d):
    """Energy transfer between trophic levels and population growth."""
    if d == "easy":
        e = rng.choice([5000, 10000, 20000, 40000, 80000])
        return _nq(rng, f"Producers in an ecosystem store {e:,} kJ of energy. If about 10% of energy passes to each higher "
                        f"trophic level, about how much is available to primary consumers?", f"{e // 10:,} kJ",
                   [(f"{e // 100:,} kJ", "That is the energy at the next level up."), (f"{e:,} kJ", "Most energy is lost as heat at each transfer."),
                    (f"{e * 9 // 10:,} kJ", "That is roughly the energy lost, not passed on.")],
                   sub="energy_flow", tags=["ecology"], why=f"10% of {e:,} kJ is {e // 10:,} kJ.")
    if d == "medium":
        e = rng.choice([10000, 50000, 200000, 600000])
        lvl, name = rng.choice([(2, "secondary consumers"), (3, "tertiary consumers")])
        return _nq(rng, f"Producers in an ecosystem store {e:,} kJ of energy. If about 10% passes to each higher trophic level, "
                        f"about how much is available to {name}?", f"{e // 10 ** lvl:,} kJ",
                   [(f"{e // 10 ** (lvl - 1):,} kJ", "Apply the 10% rule once more."), (f"{e // 10 ** (lvl + 1):,} kJ", "That is one level too high."),
                    (f"{e // 10 * lvl:,} kJ", "Take 10% at each step; do not multiply by the number of steps.")],
                   sub="energy_flow", tags=["ecology"], why=f"Each step keeps about 10%: {e:,} × (0.1)^{lvl} = {e // 10 ** lvl:,} kJ.")
    r, n, k = rng.choice([0.5, 0.2, 0.1, 0.4]), rng.choice([100, 200, 400, 500]), 1000
    val = r * n * (k - n) / k
    return _nq(rng, f"A population of {n} has a maximum per-capita growth rate of {r} per year and a carrying capacity of {k:,}. "
                    f"Using dN/dt = rN(K − N)/K, what is its growth rate?", f"{dec(val, 1)} individuals per year",
               [(f"{dec(r * n, 1)} individuals per year", "That is exponential growth; include the factor (K − N)/K."),
                (f"{dec(r * (k - n), 1)} individuals per year", "Multiply r by N and by (K − N)/K."), (f"{dec(val / 2, 1)} individuals per year", "Recheck the arithmetic."),
                (f"{dec(r * n * n / k, 1)} individuals per year", "Use (K − N), not N, in the last factor.")],
               sub="population_growth", tags=["ecology"],
               why=f"dN/dt = ({r})({n})({k} − {n})/{k} = {dec(val, 1)} individuals per year.")


def bi_water(rng, d):
    """Tonicity and water potential."""
    if d == "easy":
        sol, moves, why = rng.choice([
            ("a hypertonic solution", "Water leaves the cell and the cell shrinks", "Water moves toward the higher solute concentration outside."),
            ("a hypotonic solution", "Water enters the cell and the cell swells", "Water moves toward the higher solute concentration inside."),
            ("an isotonic solution", "There is no net movement of water", "Solute concentrations are equal on both sides.")])
        return _nq(rng, f"An animal cell is placed in {sol}. What happens?", moves,
                   [(m, "Water moves toward the side with more solute.") for m in ("Water leaves the cell and the cell shrinks", "Water enters the cell and the cell swells",
                                                                                 "There is no net movement of water", "Solutes are pumped out of the cell")],
                   sub="osmosis", tags=["osmosis"], why=why)
    s = rng.choice([-0.3, -0.5, -0.7, -0.9, -1.2])
    p = rng.choice([0.2, 0.3, 0.4, 0.6])
    fmt = lambda v: f"{dec(v, 1)} MPa".replace("-", "−")
    if d == "medium":
        return _nq(rng, f"A plant cell has a solute potential of {fmt(s)} and a pressure potential of {fmt(p)}. What is its water potential?",
                   fmt(s + p), [(fmt(s - p), "Add the two potentials."), (fmt(s), "Include the pressure potential."), (fmt(-(s + p)), "Keep the sign of each term."),
                                (fmt(p), "Include the solute potential.")], sub="water_potential", tags=["osmosis"],
                   why=f"Ψ = Ψs + Ψp = ({fmt(s)}) + ({fmt(p)}) = {fmt(s + p)}.")
    cell = round(s + p, 1)
    out = round(cell + rng.choice([-0.4, -0.2, 0.2, 0.4]), 1)
    into = out > cell
    return _nq(rng, f"A plant cell with a water potential of {fmt(cell)} is placed in a solution with a water potential of {fmt(out)}. "
                    f"In which direction is the net movement of water?",
               "Into the cell, from higher to lower water potential" if into else "Out of the cell, from higher to lower water potential",
               [("Out of the cell, from higher to lower water potential" if into else "Into the cell, from higher to lower water potential", "Compare the two values: water moves toward the lower (more negative) one."),
                ("Into the cell, from lower to higher water potential", "Water moves from higher to lower water potential."),
                ("There is no net movement", "The two water potentials differ.")], sub="water_potential", tags=["osmosis"],
               why=f"Water moves from the higher water potential to the lower: {fmt(max(cell, out))} to {fmt(min(cell, out))}.")


TOPICS = [
    # ---- Unit 1 ---------------------------------------------------------------------------------
    _t("bio_chemistry", "Chemistry of Life",
       "Life depends on the properties of water and on four classes of large carbon-based molecules built from "
       "smaller units.", """
hydrogen bond | a weak attraction between a slightly positive hydrogen atom and a slightly negative atom of another molecule | Neighboring water molecules are held to one another by many weak attractions. | The two strands of DNA are held together by weak attractions between paired bases. | water
cohesion | the attraction of water molecules to one another | A column of water is pulled up a tree's xylem without breaking. | Water forms beads on a waxy leaf. | water
high specific heat | the ability of water to absorb a large amount of heat with only a small change in temperature | A lake's temperature changes far less than the air's over a day. | Coastal regions have milder climates than inland ones. | water
dehydration synthesis | a reaction that joins two molecules by removing a molecule of water | Two amino acids are linked and a water molecule is released. | Glucose units are joined into starch, giving off water. | reactions
hydrolysis | a reaction that breaks a bond by adding a molecule of water | Digestive enzymes split a protein into amino acids using water. | Starch is broken into glucose units as water is consumed. | reactions
carbohydrate | a molecule built from sugar units, used for energy and structure | Starch stores energy in a potato. | Cellulose strengthens the walls of plant cells. | molecules
lipid | a mostly nonpolar molecule such as a fat, an oil or a steroid | Molecules with water-repelling tails arrange themselves into a two-layered membrane. | Fats store energy in the cells of a seal's blubber. | molecules
protein | a polymer of amino acids whose folded shape determines its function | An enzyme speeds up a reaction in a cell. | Hemoglobin carries oxygen in red blood cells. | molecules
nucleic acid | a polymer of nucleotides that stores and transmits genetic information | DNA carries the instructions for making proteins. | Messenger RNA carries a gene's sequence to a ribosome. | molecules
denaturation | the loss of a protein's shape, and so of its function, caused by heat or a change in pH | An enzyme stops working after being heated well above body temperature. | Acid unfolds a protein so that it can no longer bind its substrate. | structure
primary structure | the sequence of amino acids in a protein | A mutation replaces one amino acid in hemoglobin's chain with another. | The order of amino acids is read directly from a gene. | structure
tertiary structure | the overall three-dimensional shape of a polypeptide, formed by interactions among R groups | Hydrophobic side chains cluster in the interior of a folded protein. | Disulfide bridges between distant amino acids hold a protein in its shape. | structure
"""),
    # ---- Unit 2 ---------------------------------------------------------------------------------
    _t("bio_cells", "Cell Structure",
       "Cells are the basic units of life. Eukaryotic cells divide their work among membrane-bound compartments, each "
       "with a shape suited to its job.", """
ribosome | the structure that builds proteins by joining amino acids | A cell that secretes large amounts of protein has many of these on its rough ER. | Found in both bacteria and eukaryotes, this structure reads mRNA. | synthesis
rough endoplasmic reticulum | a membrane network studded with ribosomes that makes and folds proteins for export or for membranes | Antibodies are assembled on this organelle in an immune cell. | Proteins destined for secretion enter this compartment as they are made. | synthesis
Golgi apparatus | the organelle that modifies, sorts and packages proteins and lipids | Proteins arriving from the ER are tagged and shipped in vesicles from this organelle. | A stack of flattened sacs adds carbohydrates to proteins before export. | synthesis
lysosome | a membrane-bound sac of digestive enzymes | A white blood cell breaks down an engulfed bacterium in this organelle. | Worn-out organelles are digested and their parts recycled. | breakdown
mitochondrion | the organelle where cellular respiration produces most of a cell's ATP | Muscle cells, which need a great deal of energy, are packed with these. | This organelle has a folded inner membrane and its own DNA. | energy
chloroplast | the organelle where photosynthesis takes place | Leaf cells capture light energy in this organelle. | This organelle contains stacks of thylakoids and its own DNA. | energy
central vacuole | a large sac in plant cells that stores water and helps maintain pressure against the cell wall | A wilted plant recovers when this compartment refills with water. | Most of the volume of a mature plant cell is taken up by this structure. | storage
cell wall | a rigid layer outside the plasma membrane of plants, fungi and bacteria | A plant cell in pure water swells but does not burst. | Cellulose fibers give plant cells their fixed shape. | storage
endosymbiosis | the theory that mitochondria and chloroplasts descend from free-living prokaryotes engulfed by an ancestral cell | Mitochondria have their own circular DNA and ribosomes like those of bacteria. | Chloroplasts divide independently and are surrounded by a double membrane. | theory
surface area-to-volume ratio | the relationship that limits cell size, because exchange depends on membrane area while demand depends on volume | A large cell cannot take in nutrients fast enough through its membrane. | Cells lining the intestine have microvilli that increase the area for absorption. | theory
cytoskeleton | a network of protein fibers that gives a cell its shape and moves materials within it | Vesicles travel along microtubules from the Golgi to the membrane. | Fibers pull chromosomes apart during cell division. | storage
nucleus | the organelle that houses a eukaryotic cell's DNA | Transcription takes place inside this double-membraned compartment. | Messenger RNA leaves this organelle through pores. | synthesis
"""),
    _t("bio_membranes", "Membranes & Transport",
       "The plasma membrane controls what enters and leaves a cell. Small nonpolar molecules cross freely; everything "
       "else needs a protein, and moving against a gradient needs energy.", """
phospholipid bilayer | the double layer of lipids, with hydrophilic heads outward and hydrophobic tails inward, that forms a membrane | In water, membrane lipids line up in two sheets with their tails tucked inside, away from the water. | Seen edge-on, a membrane shows two rows of hydrophilic heads with hydrophobic tails between them. | structure
selective permeability | the property of a membrane that lets some substances cross more easily than others | Small nonpolar molecules cross a membrane quickly while ions do not. | A cell keeps a different mix of solutes inside than outside. | structure
simple diffusion | the movement of molecules from higher to lower concentration directly across a membrane, without energy | Oxygen moves from the lungs into the blood. | Carbon dioxide leaves a cell where it is more concentrated. | passive
facilitated diffusion | the movement of molecules down their concentration gradient through a membrane protein, without energy | Glucose enters a cell through a carrier protein. | Ions flow through an open channel from high concentration to low. | passive
osmosis | the diffusion of water across a selectively permeable membrane | Water enters a root cell from moist soil. | A red blood cell in pure water swells and bursts. | passive
active transport | the movement of a substance against its concentration gradient, using energy | A pump uses ATP to move sodium out of a cell where it is already more concentrated outside. | Root cells take up minerals from soil where they are scarce. | active
endocytosis | the process by which a cell takes in material by folding its membrane inward to form a vesicle | A white blood cell engulfs a bacterium. | A cell takes in a droplet of fluid by pinching in its membrane. | bulk
exocytosis | the process by which a vesicle fuses with the plasma membrane and releases its contents outside | A nerve cell releases neurotransmitter into a synapse. | A pancreatic cell secretes insulin into the blood. | bulk
aquaporin | a channel protein that allows water to cross a membrane rapidly | Kidney cells reabsorb water quickly through these channels. | Water moves into a plant cell faster than it could through the lipids alone. | passive
sodium-potassium pump | a protein that uses ATP to move sodium ions out of a cell and potassium ions in | A nerve cell restores its ion gradients after firing. | Three sodium ions leave and two potassium ions enter with each cycle. | active
""", extra=[bi_water]),
    # ---- Unit 3 ---------------------------------------------------------------------------------
    _t("bio_enzymes", "Enzymes",
       "Enzymes are protein catalysts. Each speeds up a specific reaction by lowering its activation energy, and its "
       "activity depends on its shape.", """
activation energy | the energy needed to start a chemical reaction | An enzyme allows a reaction to proceed at body temperature that would otherwise need great heat. | A reaction releases energy overall but does not begin without an initial input. | energy
active site | the region of an enzyme where the substrate binds | A substrate fits into a pocket on an enzyme's surface. | A mutation that changes this region stops an enzyme from binding its substrate. | structure
substrate | the reactant on which an enzyme acts | Lactose binds to the enzyme lactase and is split. | Hydrogen peroxide is broken down by catalase. | structure
induced fit | the change in an enzyme's shape as the substrate binds, bringing it into position for the reaction | An enzyme closes around its substrate like a hand around a ball. | Binding of the substrate slightly reshapes the active site. | structure
competitive inhibitor | a molecule that slows a reaction by binding to an enzyme's active site in place of the substrate | Adding more substrate overcomes the effect of an inhibitor that resembles it. | A drug shaped like the normal substrate blocks an enzyme's active site. | regulation
noncompetitive inhibitor | a molecule that slows a reaction by binding to an enzyme away from the active site and changing its shape | Adding more substrate does not restore the rate of an inhibited reaction. | A poison binds to a site far from where the substrate attaches and distorts the enzyme. | regulation
allosteric regulation | the control of an enzyme by a molecule that binds at a site other than the active site | A regulatory molecule binds an enzyme and switches it to its active form. | An enzyme with several subunits changes shape when a regulator attaches. | regulation
feedback inhibition | the slowing of a metabolic pathway by its own end product | When enough of an amino acid has been made, it shuts down the first enzyme of its pathway. | ATP inhibits an early enzyme of the pathway that produces it. | regulation
cofactor | a nonprotein helper, such as a metal ion or vitamin-derived molecule, that an enzyme needs to work | An enzyme is inactive until a zinc ion is bound. | A vitamin deficiency stops an enzyme from functioning. | structure
optimum pH | the pH at which an enzyme works fastest | Pepsin is most active in the acid of the stomach. | An intestinal enzyme slows sharply when the pH falls. | energy
"""),
    _t("bio_energetics", "Photosynthesis & Cellular Respiration",
       "Photosynthesis stores light energy in sugar; cellular respiration releases that energy to make ATP. Both rely "
       "on electron transport chains and proton gradients.", """
light reactions | the stage of photosynthesis in which light energy is used to make ATP and NADPH and to split water | Oxygen is released as water molecules are split in the thylakoid membranes. | Chlorophyll absorbs light and energized electrons pass down a chain. | photosynthesis
Calvin cycle | the stage of photosynthesis in which carbon dioxide is fixed into sugar using ATP and NADPH | In the stroma, carbon dioxide is built into three-carbon sugars. | This stage does not need light directly but uses the products of the light reactions. | photosynthesis
glycolysis | the splitting of glucose into two molecules of pyruvate in the cytoplasm | A cell without oxygen still gains two ATP from this pathway. | This first stage of respiration occurs in nearly all organisms and needs no oxygen. | respiration
Krebs cycle | the cycle in the mitochondrial matrix that completes the breakdown of glucose, releasing carbon dioxide | Carbon atoms from acetyl CoA leave as carbon dioxide while NADH and FADH₂ are made. | Most of the carbon dioxide an animal breathes out is produced in this stage. | respiration
electron transport chain | a series of membrane proteins that pass electrons along and pump protons across the membrane | Electrons from NADH move through proteins of the inner mitochondrial membrane to oxygen. | Energy released by passing electrons builds up a proton gradient. | respiration
chemiosmosis | the production of ATP as protons flow down their gradient through ATP synthase | Protons rush back across the inner mitochondrial membrane through an enzyme that makes ATP. | A poison that makes the inner membrane leaky to protons sharply cuts ATP production. | respiration
fermentation | a pathway that regenerates NAD⁺ without oxygen so that glycolysis can continue | Yeast in a sealed tank produce ethanol and carbon dioxide. | Muscle cells short of oxygen produce lactate. | respiration
final electron acceptor | the molecule that receives electrons at the end of an electron transport chain | In aerobic respiration, oxygen picks up electrons and forms water. | Without oxygen, electrons back up and the chain stops. | respiration
photolysis | the splitting of water by light energy during photosynthesis | The oxygen a plant gives off comes from water molecules. | Electrons taken from water replace those lost by chlorophyll. | photosynthesis
carbon fixation | the incorporation of carbon dioxide into an organic molecule | The enzyme rubisco attaches carbon dioxide to a five-carbon sugar. | Atmospheric carbon enters a plant's sugars. | photosynthesis
"""),
    # ---- Unit 4 ---------------------------------------------------------------------------------
    _t("bio_signaling", "Cell Communication",
       "Cells respond to chemical signals in three steps: a receptor detects the signal, a pathway relays and "
       "amplifies it, and the cell responds. Feedback keeps conditions steady.", """
ligand | a signaling molecule that binds specifically to a receptor | A hormone attaches to a protein on the surface of a target cell. | A neurotransmitter released by one neuron fits a binding site on the next neuron. | steps
reception | the first stage of cell signaling, in which a signal molecule binds to its receptor | Insulin attaches to a protein in the plasma membrane of a muscle cell. | A steroid hormone binds a protein inside the cytoplasm. | steps
signal transduction | the relay of a signal through a series of molecular changes inside the cell | A chain of proteins is activated one after another once a receptor is occupied. | One activated receptor leads to thousands of activated enzymes. | steps
second messenger | a small molecule, such as cyclic AMP, that relays a signal within a cell | After a hormone binds outside the cell, cAMP levels rise inside it. | Calcium ions released into the cytoplasm pass on a signal. | steps
phosphorylation cascade | a series of protein kinases, each activating the next by adding a phosphate group | Each enzyme in a pathway adds a phosphate to the next enzyme, amplifying the signal. | One activated kinase switches on many copies of the next kinase, which switch on many more. | steps
negative feedback | a response that counteracts a change, returning a system toward its set point | When blood sugar rises, insulin is released and brings it back down. | Sweating cools the body when its temperature climbs. | feedback
positive feedback | a response that amplifies a change, moving a system further from its starting point | Contractions during birth trigger the release of a hormone that causes stronger contractions. | Clotting factors activate more clotting factors at a wound. | feedback
paracrine signaling | signaling in which a cell releases molecules that act on nearby cells | A growth factor released by one cell stimulates its neighbors to divide. | Immune cells release chemicals that affect cells in the surrounding tissue. | distance
endocrine signaling | signaling in which hormones travel through the bloodstream to distant target cells | Insulin made in the pancreas acts on cells throughout the body. | A gland in the brain releases a hormone that affects the kidneys. | distance
quorum sensing | communication among bacteria that lets them coordinate behavior once their population is dense | Bacteria begin to glow only when enough of them are present. | A colony forms a biofilm after its signaling molecules reach a threshold. | distance
apoptosis | programmed cell death triggered by signals | Cells between a developing embryo's fingers die, separating the digits. | A cell with badly damaged DNA destroys itself. | feedback
"""),
    _t("bio_cell_cycle", "The Cell Cycle",
       "A cell grows, copies its DNA and divides in a regulated sequence. Checkpoints stop the cycle when something "
       "is wrong; cancer results when that control fails.", """
interphase | the part of the cell cycle in which a cell grows and copies its DNA | A cell spends most of its life in this stage, carrying out its normal functions. | Chromosomes are duplicated before division begins. | stages
S phase | the stage of interphase in which DNA is replicated | Each chromosome comes to consist of two sister chromatids. | A cell's DNA content doubles. | stages
prophase | the stage of mitosis in which chromosomes condense and the spindle begins to form | Chromosomes first become visible under a light microscope. | The nuclear envelope starts to break down. | mitosis
metaphase | the stage of mitosis in which chromosomes line up at the middle of the cell | Chromosomes are arranged along the cell's equator, attached to spindle fibers. | A checkpoint confirms that every chromosome is attached to the spindle. | mitosis
anaphase | the stage of mitosis in which sister chromatids separate and move to opposite poles | Spindle fibers shorten and pull the chromatids apart. | Each end of the cell receives a full set of chromosomes. | mitosis
cytokinesis | the division of the cytoplasm that produces two separate cells | A cleavage furrow pinches an animal cell in two. | A cell plate forms between two new plant cells. | mitosis
cell cycle checkpoint | a control point at which the cycle stops until conditions are right | A cell with damaged DNA is held in G₁ until the damage is repaired. | Division does not proceed until replication is complete. | control
cyclin | a regulatory protein whose concentration rises and falls through the cell cycle | The level of a protein climbs until it activates a kinase and triggers mitosis, then drops. | A protein must accumulate before a cell can pass a checkpoint. | control
tumor suppressor gene | a gene whose product slows cell division or causes damaged cells to die | Loss of both copies of the gene p53 lets cells with damaged DNA keep dividing. | A protein that normally halts the cycle is missing in a cancer cell. | control
proto-oncogene | a normal gene that promotes cell division and can cause cancer if mutated to be overactive | A mutation leaves a growth-signaling protein permanently switched on. | Extra copies of a gene that stimulates division drive uncontrolled growth. | control
"""),
    # ---- Unit 5 ---------------------------------------------------------------------------------
    _t("bio_heredity", "Heredity",
       "Meiosis halves the chromosome number and shuffles alleles. Mendel's laws describe how alleles are passed on, "
       "and many traits follow more complicated patterns.", """
crossing over | the exchange of segments between homologous chromosomes during prophase I of meiosis | A chromosome ends up carrying alleles from both of a person's parents. | Linked genes are separated when chromatids swap pieces. | meiosis
independent assortment | the random orientation of homologous pairs in meiosis, so that genes on different chromosomes are inherited separately | Which seed color allele a pea gamete receives has no effect on which seed shape allele it receives. | With 23 pairs of chromosomes, a person can make millions of different gametes. | meiosis
law of segregation | Mendel's principle that the two alleles for a gene separate so that each gamete receives one | A heterozygous plant passes the dominant allele to half its gametes and the recessive allele to the other half. | Each sperm cell carries only one of a man's two alleles for a gene. | meiosis
nondisjunction | the failure of chromosomes to separate properly during meiosis | A gamete receives two copies of chromosome 21. | An egg is formed with one chromosome too few. | meiosis
incomplete dominance | a pattern in which the heterozygote has a phenotype between those of the two homozygotes | Red and white snapdragons produce pink offspring. | Crossing a chestnut horse with a cream-white cremello gives golden palomino foals. | patterns
codominance | a pattern in which both alleles are fully expressed in the heterozygote | A person with blood type AB shows both A and B antigens. | A cow with one red and one white allele has a coat of both red and white hairs. | patterns
sex-linked trait | a trait controlled by a gene on a sex chromosome | Color blindness is far more common in males than in females. | A father cannot pass an X-linked allele to his sons. | patterns
polygenic inheritance | a pattern in which a trait is controlled by several genes, producing a continuous range of phenotypes | Human height varies smoothly across a population. | Skin color shows many gradations, not a few distinct classes. | patterns
linked genes | genes located close together on the same chromosome, which tend to be inherited together | Two traits appear together in offspring more often than independent assortment predicts. | A cross gives far fewer recombinant offspring than expected. | meiosis
test cross | a cross between an individual showing the dominant phenotype and a homozygous recessive individual, to reveal the first one's genotype | A breeder mates a black dog of unknown genotype with a brown dog. | If any offspring show the recessive trait, the dominant parent must be heterozygous. | patterns
""", extra=[bi_punnett]),
    # ---- Unit 6 ---------------------------------------------------------------------------------
    _t("bio_expression", "DNA to Protein",
       "DNA is copied before a cell divides, transcribed into RNA and translated into protein. A change in the DNA "
       "sequence can change the protein.", """
semiconservative replication | the copying of DNA so that each new molecule has one old strand and one new strand | After one round of copying, every DNA molecule contains one original strand. | Each strand of the double helix serves as a template for a new partner. | replication
DNA polymerase | the enzyme that adds nucleotides to a growing DNA strand | An enzyme builds a new strand in the 5′ to 3′ direction and proofreads it. | An enzyme adds nucleotides one at a time to the growing end of a new DNA strand. | replication
helicase | the enzyme that unwinds the DNA double helix at the replication fork | Hydrogen bonds between the two strands are broken so they can be copied. | The double helix is opened ahead of the replication machinery. | replication
transcription | the synthesis of RNA from a DNA template | RNA polymerase reads a gene and builds a complementary strand of mRNA. | In the nucleus, the information in a gene is copied into RNA. | expression
translation | the synthesis of a polypeptide at a ribosome using the sequence of mRNA | Transfer RNAs bring amino acids to a ribosome in the order set by codons. | A chain of amino acids grows as a ribosome moves along mRNA. | expression
RNA splicing | the removal of introns from a pre-mRNA and the joining of exons | A eukaryotic transcript is shortened before it leaves the nucleus. | Different combinations of exons give different proteins from one gene. | expression
codon | a sequence of three mRNA nucleotides that specifies an amino acid or a stop signal | The triplet AUG signals the start of translation and codes for methionine. | Each group of three bases in mRNA specifies one amino acid. | expression
point mutation | a change in a single nucleotide pair of DNA | One base is replaced by another in the gene for hemoglobin, causing sickle-cell disease. | A single-letter change in a gene alters one codon. | mutation
frameshift mutation | an insertion or deletion of nucleotides, not in a multiple of three, that shifts the reading frame | Deleting one base changes every codon that follows it. | An extra nucleotide causes a completely different amino acid sequence downstream. | mutation
silent mutation | a change in DNA that does not change the amino acid sequence of the protein | A base is substituted, yet the new codon specifies the same amino acid. | A mutation has no effect on the protein because the genetic code is redundant. | mutation
"""),
    _t("bio_regulation", "Gene Regulation & Biotechnology",
       "Cells control which genes are expressed, which is how cells with the same DNA become different. The same "
       "molecular tools let scientists copy, cut and analyze DNA.", """
operon | a group of bacterial genes under the control of a single promoter and operator | The genes for digesting lactose are switched on together when lactose is present. | A repressor bound to an operator blocks transcription of several genes at once. | control
repressor | a protein that binds DNA and blocks transcription | A protein sits on the operator and keeps RNA polymerase from proceeding. | Genes are turned on when a molecule binds this protein and releases it from DNA. | control
transcription factor | a protein that binds DNA and helps control the rate of transcription of a gene | A protein must attach near a eukaryotic gene before RNA polymerase can begin. | Different sets of proteins switch on different genes in liver and nerve cells. | control
epigenetic change | a heritable change in gene expression that does not alter the DNA sequence | Methyl groups added to DNA silence a gene. | Identical twins come to differ as chemical tags accumulate on their chromosomes. | control
cell differentiation | the process by which cells become specialized through expressing different genes | A stem cell becomes a muscle cell by switching on muscle-specific genes. | Cells of an embryo with identical DNA develop into nerve, skin and blood cells. | control
polymerase chain reaction | a technique that makes many copies of a specific DNA segment | A tiny sample of DNA from a crime scene is amplified so it can be analyzed. | Cycles of heating and cooling double the amount of a target sequence each round. | tools
gel electrophoresis | a technique that separates DNA fragments by size using an electric field | Shorter fragments travel farther through a gel than longer ones. | DNA samples produce patterns of bands that can be compared. | tools
restriction enzyme | an enzyme that cuts DNA at a specific sequence | A bacterial enzyme cuts a plasmid and a gene, leaving matching sticky ends. | DNA is cut into fragments at every occurrence of a six-base sequence. | tools
bacterial transformation | the uptake of foreign DNA by a bacterial cell | Bacteria given a plasmid carrying the insulin gene begin to produce insulin. | Cells that take up a plasmid become resistant to an antibiotic. | tools
microRNA | a small RNA molecule that blocks translation of, or causes the breakdown of, a matching mRNA | A short RNA binds a messenger RNA and prevents it from being translated. | Gene expression is reduced after transcription by a small regulatory RNA. | control
"""),
    # ---- Unit 7 ---------------------------------------------------------------------------------
    _t("bio_evolution", "Natural Selection & Evolution",
       "Populations evolve when allele frequencies change. Natural selection is the only mechanism that consistently "
       "produces adaptation; chance and migration also change gene pools.", """
natural selection | the process in which individuals with heritable traits suited to their environment leave more offspring | After a drought, finches with larger beaks survive and their offspring have larger beaks. | Bacteria that resist an antibiotic multiply while others die. | mechanisms
genetic drift | a change in allele frequencies caused by chance, strongest in small populations | An allele disappears from a small island population although it was not harmful. | By chance, only a few individuals of a small herd breed in one season. | mechanisms
bottleneck effect | the loss of genetic variation when a population is sharply reduced in size | Cheetahs have very little genetic variation after nearly dying out. | A disaster kills most of a population, and the survivors' alleles are not representative. | mechanisms
founder effect | the change in allele frequencies when a few individuals start a new population | A rare allele is common on an island settled by a handful of colonists. | A new colony has less variation than the population its founders left. | mechanisms
gene flow | the movement of alleles between populations | Pollen carried by wind brings new alleles to a distant field. | Individuals migrate and breed in a neighboring population. | mechanisms
directional selection | selection that favors one extreme of a trait's range | Over generations, moths in polluted woods become darker. | Average beak depth increases when only large seeds are available. | selection
stabilizing selection | selection that favors intermediate phenotypes | Human babies of medium birth weight survive best. | Very large and very small eggs are less likely to hatch than average ones. | selection
disruptive selection | selection that favors both extremes of a trait's range over the intermediate | Birds with either very small or very large beaks feed well, but those with medium beaks do not. | Light and dark mice survive on patchy ground while medium-colored mice are caught. | selection
allopatric speciation | the formation of new species after populations are separated by a geographic barrier | Antelope squirrels on opposite rims of a canyon have become two different species. | A new mountain range splits a population, and the two halves diverge. | speciation
sympatric speciation | the formation of new species without geographic separation | A change in chromosome number makes some plants unable to breed with their neighbors. | Insects that switch to a different host plant in the same area stop mating with the rest. | speciation
homologous structures | features in different species that share a common ancestral origin, though their functions may differ | The human arm, the bat wing and the whale flipper have the same arrangement of bones. | The forelimbs of cats and horses are built on the same plan. | evidence
convergent evolution | the independent evolution of similar features in unrelated lineages facing similar environments | Sharks and dolphins have similar streamlined bodies. | Cacti and unrelated desert plants of Africa both have thick, water-storing stems. | evidence
""", extra=[bi_hardy]),
    # ---- Unit 8 ---------------------------------------------------------------------------------
    _t("bio_ecology", "Ecology",
       "Energy flows through ecosystems and matter cycles within them. Populations grow until resources limit them, "
       "and species affect one another in ways that structure whole communities.", """
exponential growth | population growth at a constant per-capita rate, producing a J-shaped curve | Bacteria in fresh medium double every twenty minutes. | An introduced species with no predators increases faster and faster. | populations
logistic growth | population growth that slows as the population nears its carrying capacity, producing an S-shaped curve | A deer herd grows quickly, then levels off as food runs short. | Yeast in a flask increase rapidly and then hold steady. | populations
carrying capacity | the largest population an environment can sustain | A pond can support only a certain number of fish. | A population fluctuates around a stable upper limit. | populations
density-dependent factor | a limiting factor whose effect grows stronger as population density rises | Disease spreads more easily in a crowded colony. | Competition for food intensifies as a herd grows. | populations
density-independent factor | a limiting factor that affects a population regardless of its density | A hard frost kills insects whether there are few or many. | A wildfire destroys a forest's populations of every size. | populations
mutualism | an interaction in which both species benefit | Bees feed on nectar and carry pollen between flowers. | Fungi supply minerals to tree roots and receive sugars in return. | interactions
commensalism | an interaction in which one species benefits and the other is unaffected | Barnacles ride on a whale without harming or helping it. | Birds nest in a tree that is neither helped nor hurt. | interactions
parasitism | an interaction in which one species benefits at the expense of another, usually without killing it quickly | A tapeworm absorbs nutrients in its host's intestine. | Ticks feed on the blood of a deer. | interactions
keystone species | a species whose effect on its community is much larger than its abundance would suggest | When sea otters disappear, sea urchins multiply and destroy the kelp forest. | Removing one predatory sea star causes a tide pool's diversity to collapse. | communities
trophic cascade | a chain of effects that passes down through the levels of a food web when a top predator is added or removed | After wolves return, elk numbers fall and streamside trees recover. | Removing large fish lets small fish multiply, which reduces the plankton they eat. | communities
primary productivity | the rate at which producers convert light energy into chemical energy | A rainforest stores far more energy per square meter each year than a desert. | Algal growth in a lake increases when nutrients are added. | energy
invasive species | a species introduced to a new area where it spreads and harms native species | A snake brought to an island wipes out most of its native birds. | A vine from another continent smothers local forests. | communities
""", extra=[bi_energy]),
]

FAMILIES = table_of(*TOPICS)

UNITS = [
    ("bio_u1", "Unit 1 · Chemistry of Life", ["bio_chemistry"]),
    ("bio_u2", "Unit 2 · Cells", ["bio_cells", "bio_membranes"]),
    ("bio_u3", "Unit 3 · Cellular Energetics", ["bio_enzymes", "bio_energetics"]),
    ("bio_u4", "Unit 4 · Cell Communication & Cell Cycle", ["bio_signaling", "bio_cell_cycle"]),
    ("bio_u5", "Unit 5 · Heredity", ["bio_heredity"]),
    ("bio_u6", "Unit 6 · Gene Expression & Regulation", ["bio_expression", "bio_regulation"]),
    ("bio_u7", "Unit 7 · Natural Selection", ["bio_evolution"]),
    ("bio_u8", "Unit 8 · Ecology", ["bio_ecology"]),
]
