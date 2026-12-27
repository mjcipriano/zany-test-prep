"""Question families for AP Chemistry: two or three topics per course unit.

Most families are small generators over tables of real chemical data (molar
masses, geometries, reduction potentials, bond enthalpies). Whatever a
question needs from a data sheet (molar masses, constants) is given in the
prompt, so every item can be answered as it stands.
"""
from __future__ import annotations

from .ap_core import Item, authored, dec, num, sup, table, table_of, text
from .physics_gen import q


def count(rng, prompt, val, wrong, **kw):
    """Multiple choice whose answer is a whole-number count; spare options are
    neighboring whole numbers."""
    spare = [(v, "Recount carefully.") for v in (val + 1, val + 2, max(val - 1, 0), val + 3, val + 4)]
    return num(rng, prompt, val, list(wrong) + spare, fmt=lambda v: str(int(v)), **kw)


def sci(mant, exp):
    """Scientific notation: sci(3.01, 23) -> '3.01 × 10²³'."""
    return f"{dec(mant, 3)} × 10{sup(exp)}"


def classify(rng, items, prompt, *, sub, tags, wrong_note, labels=None, stim=None):
    """Pick ``(subject, answer, why)`` from ``items``; the wrong options are
    other answers from the same table (or from ``labels`` when given)."""
    subject, right, why = rng.choice(items)
    others = sorted({a for _, a, _ in items} | set(labels or ()))
    others = [o for o in others if o != right]
    rng.shuffle(others)
    return text(rng, prompt.format(x=subject), right, [(o, wrong_note) for o in others[:4]],
                sub=sub, tags=tags, why=why, stim=stim)


# --------------------------------------------------------------------------- Unit 1: Atomic structure and properties

# (formula, name, molar mass)
COMPOUNDS = [("H₂O", "water", 18), ("CO₂", "carbon dioxide", 44), ("CH₄", "methane", 16), ("NH₃", "ammonia", 17),
             ("NaOH", "sodium hydroxide", 40), ("CaCO₃", "calcium carbonate", 100), ("C₆H₁₂O₆", "glucose", 180),
             ("H₂SO₄", "sulfuric acid", 98), ("O₂", "oxygen gas", 32), ("NaCl", "sodium chloride", 58.5),
             ("MgO", "magnesium oxide", 40), ("SO₂", "sulfur dioxide", 64), ("KBr", "potassium bromide", 119),
             ("C₂H₆", "ethane", 30), ("N₂", "nitrogen gas", 28), ("HCl", "hydrogen chloride", 36.5)]


def at_moles(rng, d):
    """Moles, mass and particles."""
    formula, name, mm = rng.choice(COMPOUNDS)
    n = rng.choice([0.25, 0.5, 1.5, 2, 2.5, 3, 4, 0.1, 0.2])
    if d == "easy":
        return q(rng, f"How many moles are in {dec(n * mm)} g of {name}, {formula}? (Molar mass = {mm} g/mol)", n, "mol",
                 [(n * mm * mm, "Divide the mass by the molar mass."), (1 / n if n != 1 else 2, "moles = mass ÷ molar mass."),
                  (n * mm, "That is the mass in grams.")],
                 sub="mole_calculations", tags=["moles"], why=f"n = m/M = {dec(n * mm)}/{mm} = {dec(n)} mol.")
    if d == "medium":
        mant = round(6.02 * n, 3)
        exp = 23
        while mant >= 10:
            mant, exp = mant / 10, exp + 1
        while mant < 1:
            mant, exp = mant * 10, exp - 1
        return text(rng, f"How many molecules or formula units are in {dec(n * mm)} g of {name}, {formula}? "
                         f"(Molar mass = {mm} g/mol; Avogadro's number = 6.02 × 10²³)", sci(mant, exp),
                    [(sci(mant, exp + 1), "Check the power of ten."), (sci(mant, exp - 1), "Check the power of ten."),
                     (sci(6.02, 23), "That is one mole; first find the number of moles."),
                     (sci(round(mant * 2 if mant < 5 else mant / 2, 3), exp), "Divide the mass by the molar mass, then multiply by Avogadro's number.")],
                    sub="mole_calculations", tags=["moles", "avogadro"],
                    why=f"n = {dec(n * mm)}/{mm} = {dec(n)} mol, and {dec(n)} × 6.02 × 10²³ = {sci(mant, exp)}.")
    formula, name, mm, el, count = rng.choice([("H₂O", "water", 18, "hydrogen", 2), ("CO₂", "carbon dioxide", 44, "oxygen", 2),
                                               ("CH₄", "methane", 16, "hydrogen", 4), ("NH₃", "ammonia", 17, "hydrogen", 3),
                                               ("C₂H₆", "ethane", 30, "hydrogen", 6), ("SO₂", "sulfur dioxide", 64, "oxygen", 2),
                                               ("C₂H₆", "ethane", 30, "carbon", 2), ("H₂SO₄", "sulfuric acid", 98, "oxygen", 4)])
    n = rng.choice([0.25, 0.5, 1.5, 2, 3])
    return q(rng, f"How many moles of {el} atoms are in {dec(n * mm)} g of {name}, {formula}? "
                  f"(Molar mass = {mm} g/mol)", n * count, "mol",
             [(n, "Each molecule contains more than one atom of this element."), (n * mm * count, "Convert the mass to moles first."),
              (n / count, "Multiply by the subscript, do not divide.")],
             sub="mole_calculations", tags=["moles", "composition"],
             why=f"{dec(n * mm)} g ÷ {mm} g/mol = {dec(n)} mol of {formula}. Each contains {count} {el} atoms: "
                 f"{dec(n)} × {count} = {dec(n * count)} mol.")


# (symbol, name, Z)
ELEMENTS = [("Li", "lithium", 3), ("C", "carbon", 6), ("N", "nitrogen", 7), ("O", "oxygen", 8), ("F", "fluorine", 9),
            ("Na", "sodium", 11), ("Mg", "magnesium", 12), ("Al", "aluminum", 13), ("P", "phosphorus", 15),
            ("S", "sulfur", 16), ("Cl", "chlorine", 17), ("K", "potassium", 19), ("Ca", "calcium", 20)]
MASS_NO = {"Li": 7, "C": 14, "N": 15, "O": 18, "F": 19, "Na": 23, "Mg": 25, "Al": 27, "P": 31, "S": 34, "Cl": 37,
           "K": 39, "Ca": 40}
ISOTOPE_PAIRS = [(35, 37, 75, 35.5, "chlorine"), (10, 11, 20, 10.8, "boron"), (63, 65, 70, 63.6, "copper"),
                 (6, 7, 10, 6.9, "lithium"), (79, 81, 50, 80.0, "bromine"), (69, 71, 60, 69.8, "gallium"),
                 (107, 109, 50, 108.0, "silver"), (85, 87, 75, 85.5, "rubidium"), (24, 26, 80, 24.4, "element X"),
                 (20, 22, 90, 20.2, "neon")]


def at_isotopes(rng, d):
    """Subatomic particles and average atomic mass."""
    if d == "easy":
        sym, name, z = rng.choice(ELEMENTS)
        a = MASS_NO[sym]
        what = rng.choice(["neutrons", "protons"])
        if what == "neutrons":
            return count(rng, f"How many neutrons are in an atom of {name}-{a}? (Atomic number of {name} = {z})", a - z,
                     [(a, "That is the mass number: protons plus neutrons."), (z, "That is the number of protons."),
                      (a + z, "Subtract the atomic number from the mass number.")],
                     sub="atomic_particles", tags=["atoms", "isotopes"],
                     why=f"Neutrons = mass number − atomic number = {a} − {z} = {a - z}.")
        return count(rng, f"An atom of {name}-{a} contains {a - z} neutrons. How many protons does it contain?", z,
                 [(a, "That is the mass number."), (a - z, "That is the number of neutrons."), (a + z, "Protons = mass number − neutrons.")],
                 sub="atomic_particles", tags=["atoms", "isotopes"],
                 why=f"Protons = mass number − neutrons = {a} − {a - z} = {z}.")
    m1, m2, p1, avg, name = rng.choice(ISOTOPE_PAIRS)
    if d == "medium":
        return q(rng, f"A sample of {name} is {p1}% isotope of mass {m1} amu and {100 - p1}% isotope of mass {m2} amu. "
                      f"What is the average atomic mass?", avg, "amu",
                 [((m1 + m2) / 2 if (m1 + m2) / 2 != avg else m1, "Weight each mass by its abundance."),
                  (round(m2 * p1 / 100 + m1 * (100 - p1) / 100, 2) if p1 != 50 else m2, "Match each abundance to its own isotope."),
                  (m1 + m2, "Multiply each mass by its fractional abundance, then add.")],
                 sub="average_atomic_mass", tags=["atoms", "isotopes"],
                 why=f"({p1 / 100})({m1}) + ({(100 - p1) / 100:.2g})({m2}) = {avg} amu.")
    return q(rng, f"An element has two isotopes, of mass {m1} amu and {m2} amu, and an average atomic mass of "
                  f"{avg} amu. What is the percent abundance of the isotope of mass {m1} amu?", p1, "%",
             [(100 - p1 if p1 != 50 else 25, "That is the abundance of the other isotope."), (50 if p1 != 50 else 75, "The average is not midway between the two masses." if p1 != 50 else "The average lies midway between the two masses."),
              (round(avg), "Set up x·m₁ + (1 − x)·m₂ = average.")],
             sub="average_atomic_mass", tags=["atoms", "isotopes", "mass_spectrum"],
             why=f"Let x be the fraction with mass {m1}: {m1}x + {m2}(1 − x) = {avg}, so x = "
                 f"{p1 / 100:.2g}, or {p1}%. The average lies closer to the more abundant isotope.")


PERCENTS = [("CH₄", "carbon", 12, 16, 75), ("CaCO₃", "calcium", 40, 100, 40), ("CaCO₃", "oxygen", 48, 100, 48),
            ("SO₃", "sulfur", 32, 80, 40), ("MgO", "magnesium", 24, 40, 60), ("SO₂", "sulfur", 32, 64, 50),
            ("C₂H₆", "carbon", 24, 30, 80), ("NH₄NO₃", "nitrogen", 28, 80, 35), ("Fe₂O₃", "iron", 112, 160, 70),
            ("NaOH", "oxygen", 16, 40, 40), ("CaCO₃", "carbon", 12, 100, 12), ("C₂H₆", "hydrogen", 6, 30, 20),
            ("CH₄", "hydrogen", 4, 16, 25), ("MgO", "oxygen", 16, 40, 40), ("SO₃", "oxygen", 48, 80, 60)]
EMPIRICAL = [("40.0% carbon, 6.7% hydrogen and 53.3% oxygen", "CH₂O", ["C₂H₄O", "CHO", "CH₄O", "C₂H₂O"]),
             ("75.0% carbon and 25.0% hydrogen", "CH₄", ["CH₃", "C₂H₅", "CH₂", "C₃H₈"]),
             ("80.0% carbon and 20.0% hydrogen", "CH₃", ["CH₄", "CH₂", "C₂H₅", "C₄H"]),
             ("50.0% sulfur and 50.0% oxygen", "SO₂", ["SO", "SO₃", "S₂O", "S₂O₃"]),
             ("40.0% sulfur and 60.0% oxygen", "SO₃", ["SO₂", "SO", "S₂O₃", "S₃O₂"]),
             ("70.0% iron and 30.0% oxygen", "Fe₂O₃", ["FeO", "Fe₃O₄", "FeO₂", "Fe₃O₂"]),
             ("30.4% nitrogen and 69.6% oxygen", "NO₂", ["NO", "N₂O", "N₂O₃", "NO₃"]),
             ("27.3% carbon and 72.7% oxygen", "CO₂", ["CO", "C₂O", "CO₃", "C₂O₃"]),
             ("82.4% nitrogen and 17.6% hydrogen", "NH₃", ["NH₂", "NH₄", "N₂H", "NH"]),
             ("85.7% carbon and 14.3% hydrogen", "CH₂", ["CH", "CH₃", "CH₄", "C₂H"])]
MOLECULAR = [("CH₂O", 30, 180, "C₆H₁₂O₆"), ("CH", 13, 78, "C₆H₆"), ("NO₂", 46, 92, "N₂O₄"), ("CH₂", 14, 56, "C₄H₈"),
             ("HO", 17, 34, "H₂O₂"), ("CH₂", 14, 42, "C₃H₆"), ("P₂O₅", 142, 284, "P₄O₁₀"), ("CH₂O", 30, 60, "C₂H₄O₂"),
             ("CH₃", 15, 30, "C₂H₆"), ("C₂H₅", 29, 58, "C₄H₁₀"), ("CH", 13, 26, "C₂H₂"), ("CH₂", 14, 28, "C₂H₄")]
_SUBS = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")


def _scale(formula, k):
    """Multiply every subscript in a formula by k: _scale('CH₂O', 2) -> 'C₂H₄O₂'."""
    import re
    out = ""
    for el, n in re.findall(r"([A-Z][a-z]?)([₀-₉]*)", formula):
        c = int(n.translate(_SUBS) or 1) * k
        out += el + (str(c).translate(str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")) if c > 1 else "")
    return out


def at_formulas(rng, d):
    """Percent composition, empirical and molecular formulas."""
    if d == "easy":
        formula, el, part, mm, pct = rng.choice(PERCENTS)
        return q(rng, f"What is the percent by mass of {el} in {formula}? (One mole of {formula} has a mass of "
                      f"{mm} g, of which {part} g is {el}.)", pct, "%",
                 [(100 - pct if pct != 50 else 25, "That is the percent of everything else in the compound."), (round(mm / part, 1), "Divide the part by the whole."),
                  (part, "Divide by the molar mass and multiply by 100.")],
                 sub="percent_composition", tags=["composition"],
                 why=f"{part}/{mm} × 100 = {pct}%.")
    if d == "medium":
        desc, right, wrong = rng.choice(EMPIRICAL)
        return text(rng, f"A compound is {desc} by mass. What is its empirical formula? "
                         f"(Atomic masses: H 1.0, C 12.0, N 14.0, O 16.0, S 32.1, Fe 55.8)", right,
                    [(w, "Convert each percentage to moles, then divide by the smallest number of moles.") for w in wrong],
                    sub="empirical_formula", tags=["composition", "empirical"],
                    why=f"Assume 100 g, divide each mass by the element's atomic mass, and reduce the mole ratio to "
                        f"the smallest whole numbers: {right}.")
    emp, em, mm, right = rng.choice(MOLECULAR)
    k = mm // em
    wrong = [_scale(emp, j) for j in (1, 2, 3, 4, 5, 6, 8) if j != k]
    rng.shuffle(wrong)
    return text(rng, f"A compound has the empirical formula {emp} (empirical formula mass {em} g/mol) and a molar "
                     f"mass of {mm} g/mol. What is its molecular formula?", right,
                [(w, "Divide the molar mass by the empirical formula mass to find the multiplier.") for w in wrong[:4]],
                sub="molecular_formula", tags=["composition", "empirical"],
                why=f"{mm}/{em} = {k}, so multiply every subscript in {emp} by {k}: {right}.")


CONFIGS = [("lithium", 3, "1s² 2s¹", 1, 1), ("carbon", 6, "1s² 2s² 2p²", 4, 2), ("nitrogen", 7, "1s² 2s² 2p³", 5, 3),
           ("oxygen", 8, "1s² 2s² 2p⁴", 6, 2), ("fluorine", 9, "1s² 2s² 2p⁵", 7, 1), ("neon", 10, "1s² 2s² 2p⁶", 8, 0),
           ("sodium", 11, "1s² 2s² 2p⁶ 3s¹", 1, 1), ("magnesium", 12, "1s² 2s² 2p⁶ 3s²", 2, 0),
           ("aluminum", 13, "1s² 2s² 2p⁶ 3s² 3p¹", 3, 1), ("silicon", 14, "1s² 2s² 2p⁶ 3s² 3p²", 4, 2),
           ("phosphorus", 15, "1s² 2s² 2p⁶ 3s² 3p³", 5, 3), ("sulfur", 16, "1s² 2s² 2p⁶ 3s² 3p⁴", 6, 2),
           ("chlorine", 17, "1s² 2s² 2p⁶ 3s² 3p⁵", 7, 1), ("argon", 18, "1s² 2s² 2p⁶ 3s² 3p⁶", 8, 0),
           ("potassium", 19, "1s² 2s² 2p⁶ 3s² 3p⁶ 4s¹", 1, 1), ("calcium", 20, "1s² 2s² 2p⁶ 3s² 3p⁶ 4s²", 2, 0)]
IONS = [("Na⁺", "neon"), ("Mg²⁺", "neon"), ("Al³⁺", "neon"), ("F⁻", "neon"), ("O²⁻", "neon"), ("Cl⁻", "argon"),
        ("S²⁻", "argon"), ("K⁺", "argon"), ("Ca²⁺", "argon"), ("N³⁻", "neon")]


def at_config(rng, d):
    """Electron configurations."""
    name, z, cfg, val, unpaired = rng.choice(CONFIGS)
    by_cfg = [c[2] for c in CONFIGS]
    if d == "easy":
        near = [c for c in by_cfg if c != cfg and abs(by_cfg.index(c) - by_cfg.index(cfg)) <= 3]
        rng.shuffle(near)
        if rng.random() < 0.5:
            return text(rng, f"What is the ground-state electron configuration of {name} (atomic number {z})?", cfg,
                        [(c, "Count the electrons: the superscripts must add up to the atomic number.") for c in near[:4]],
                        sub="electron_configuration", tags=["atoms", "configuration"],
                        why=f"{name.capitalize()} has {z} electrons, filling 1s, 2s, 2p, 3s, 3p, 4s in order: {cfg}.")
        return count(rng, f"How many valence electrons does an atom of {name} have? Its electron configuration is {cfg}.",
                 val,
                 [(z, "That is the total number of electrons."), (z - val if z - val != val else val + 2, "Those are the core electrons."),
                  (val + 1 if val < 8 else 2, "Count only the electrons in the outermost shell.")],
                 sub="electron_configuration", tags=["atoms", "valence"],
                 why=f"The outermost shell of {cfg} holds {val} electron{'s' if val != 1 else ''}.")
    if d == "medium":
        if rng.random() < 0.5:
            ion, noble = rng.choice(IONS)
            return text(rng, f"Which neutral atom has the same electron configuration as the ion {ion}?",
                        noble.capitalize(),
                        [(n.capitalize(), "Count the ion's electrons after it gains or loses them.")
                         for n in ("helium", "neon", "argon", "krypton", "sodium", "chlorine") if n != noble][:4],
                        sub="electron_configuration", tags=["atoms", "ions"],
                        why=f"{ion} has gained or lost electrons to reach a noble-gas configuration, that of {noble}.")
        return count(rng, f"How many unpaired electrons are in a ground-state atom of {name}? Its electron "
                      f"configuration is {cfg}.", unpaired,
                 [(val, "That is the number of valence electrons; some of them are paired."), (unpaired + 1, "Fill each orbital of a subshell singly before pairing (Hund's rule)."),
                  (unpaired + 2, "Fill each orbital of a subshell singly before pairing (Hund's rule).")],
                 sub="electron_configuration", tags=["atoms", "orbitals"],
                 why=f"By Hund's rule the electrons in the outermost subshell spread out before pairing, leaving "
                     f"{unpaired} unpaired.")
    # PES: peaks listed as subshell: relative electrons
    shells = cfg.split()
    stim = table("Photoelectron spectrum of an element (one peak per subshell)",
                 ["Peak (highest binding energy first)", "Relative number of electrons"],
                 [[str(i + 1), s[2:].translate(str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789"))] for i, s in enumerate(shells)])
    others = sorted((c for c in CONFIGS if c[0] != name), key=lambda c: abs(c[1] - z))[:5]
    others = [c[0] for c in others]
    rng.shuffle(others)
    return text(rng, "The table summarizes the peaks in the photoelectron spectrum of a neutral element. Which "
                     "element is it?", name.capitalize(),
                [(o.capitalize(), "Add the electrons in all the peaks to get the atomic number.") for o in others[:4]],
                sub="photoelectron_spectroscopy", tags=["atoms", "pes"], stim=stim,
                why=f"The peaks correspond to {cfg}, a total of {z} electrons: {name}.")


PERIOD3 = ["Na", "Mg", "Al", "Si", "P", "S", "Cl"]
IE_SAFE = ["Na", "Mg", "Si", "P", "Cl"]           # first ionization energy rises monotonically along this list
GROUPS = [["Li", "Na", "K", "Rb"], ["F", "Cl", "Br", "I"], ["Be", "Mg", "Ca", "Sr"], ["O", "S", "Se", "Te"]]
ISOELECTRONIC = ["O²⁻", "F⁻", "Na⁺", "Mg²⁺", "Al³⁺"]   # radius decreases along this list


def at_trends(rng, d):
    """Periodic trends."""
    if d == "hard":
        a, b = sorted(rng.sample(range(5), 2))
        big, small = ISOELECTRONIC[a], ISOELECTRONIC[b]
        if rng.random() < 0.5:
            return text(rng, f"The ions {big} and {small} have the same number of electrons. Which is larger, and why?",
                        f"{big}, because it has fewer protons attracting the same number of electrons",
                        [(f"{small}, because it has more protons", "More protons pull the same electrons closer, making the ion smaller."),
                         (f"{big}, because it has more electron shells", "Both ions have the same electron configuration."),
                         (f"{small}, because it has lost electrons", "They have equal numbers of electrons; the nuclear charge differs.")],
                        sub="periodic_trends", tags=["trends", "ionic_radius"],
                        why="In an isoelectronic series the ion with the smaller nuclear charge holds its electrons "
                            "less tightly and is larger.")
        return text(rng, "According to Coulomb's law, why does first ionization energy generally increase from "
                         "left to right across a period?",
                    "The nuclear charge increases while the valence electrons stay in the same shell",
                    [("The valence electrons are farther from the nucleus", "Atoms get smaller, not larger, across a period."),
                     ("The number of electron shells increases", "The shell is the same across a period."),
                     ("Shielding by core electrons increases sharply", "The core electrons are the same across a period.")],
                    sub="periodic_trends", tags=["trends", "ionization_energy"],
                    why="Greater effective nuclear charge at a similar distance means a stronger attraction, so more "
                        "energy is needed to remove an electron.")
    prop = rng.choice(["radius", "ie", "en"])
    across = rng.random() < 0.5
    if across:
        pool = IE_SAFE if prop == "ie" else PERIOD3
        i, j = sorted(rng.sample(range(len(pool)), 2))
        left, right = pool[i], pool[j]
        larger = left if prop == "radius" else right
        smaller = right if prop == "radius" else left
        reason = ("it has fewer protons pulling on electrons in the same shell" if prop == "radius"
                  else "it has more protons attracting electrons in the same shell")
    else:
        grp = rng.choice(GROUPS)
        i, j = sorted(rng.sample(range(4), 2))
        top, bottom = grp[i], grp[j]
        larger = bottom if prop == "radius" else top
        smaller = top if prop == "radius" else bottom
        reason = ("its valence electrons occupy a higher shell, farther from the nucleus" if prop == "radius"
                  else "its valence electrons are closer to the nucleus and less shielded")
    label = {"radius": "larger atomic radius", "ie": "higher first ionization energy", "en": "greater electronegativity"}[prop]
    if d == "easy":
        return text(rng, f"Which atom has the {label}: {' or '.join(sorted([smaller, larger]))}?", larger,
                    [(smaller, "Check the trend across a period and down a group."),
                     ("They are equal", "The two atoms differ in nuclear charge or number of shells."),
                     ("It cannot be predicted from the periodic table", "Periodic trends make the comparison possible.")],
                    sub="periodic_trends", tags=["trends"],
                    why=f"{larger} has the {label} because {reason}.")
    return text(rng, f"{larger} has a {label} than {smaller}. Which statement best explains this?",
                f"In {larger}, {reason.replace('it has', 'there are').replace('its valence', 'the valence')}",
                [(f"{larger} has a greater atomic mass", "Mass does not determine these properties."),
                 (f"{smaller} has more neutrons", "Neutrons do not affect the attraction between the nucleus and electrons."),
                 (f"{larger} has more unpaired electrons", "The trend follows nuclear charge and distance, not pairing.")],
                sub="periodic_trends", tags=["trends"],
                why=f"Coulomb's law: the attraction depends on the nuclear charge and the distance. {larger} has the "
                    f"{label} because {reason}.")


# --------------------------------------------------------------------------- Unit 2: Compound structure and properties

BONDS = [("NaCl", "Ionic", "a metal and a nonmetal transfer electrons"), ("Cl₂", "Nonpolar covalent", "identical atoms share electrons equally"),
         ("HCl", "Polar covalent", "two different nonmetals share electrons unequally"), ("copper metal", "Metallic", "metal atoms share a sea of delocalized electrons"),
         ("MgO", "Ionic", "a metal and a nonmetal transfer electrons"), ("the O–H bond in H₂O", "Polar covalent", "oxygen is much more electronegative than hydrogen"),
         ("N₂", "Nonpolar covalent", "identical atoms share electrons equally"), ("KBr", "Ionic", "a metal and a nonmetal transfer electrons"),
         ("iron metal", "Metallic", "metal atoms share a sea of delocalized electrons"), ("CaF₂", "Ionic", "a metal and a nonmetal transfer electrons"),
         ("HF", "Polar covalent", "fluorine is much more electronegative than hydrogen"), ("O₂", "Nonpolar covalent", "identical atoms share electrons equally"),
         ("brass (copper and zinc)", "Metallic", "an alloy's metal atoms share delocalized electrons"), ("the C–O bond in CO₂", "Polar covalent", "oxygen is more electronegative than carbon"),
         ("Br₂", "Nonpolar covalent", "identical atoms share electrons equally"), ("Li₂O", "Ionic", "a metal and a nonmetal transfer electrons")]
# (formula, geometry, hybridization or None, angle, polar?)
SHAPES = [("CH₄", "Tetrahedral", "sp³", "109.5°", False), ("NH₃", "Trigonal pyramidal", "sp³", "about 107°", True),
          ("H₂O", "Bent", "sp³", "about 104.5°", True), ("CO₂", "Linear", "sp", "180°", False),
          ("BF₃", "Trigonal planar", "sp²", "120°", False), ("CCl₄", "Tetrahedral", "sp³", "109.5°", False),
          ("BeCl₂", "Linear", "sp", "180°", False), ("SO₃", "Trigonal planar", "sp²", "120°", False),
          ("PH₃", "Trigonal pyramidal", None, None, True), ("H₂S", "Bent", None, None, True),
          ("HCN", "Linear", "sp", "180°", True), ("CH₂O", "Trigonal planar", "sp²", None, True),
          ("NH₄⁺", "Tetrahedral", "sp³", "109.5°", None), ("PCl₅", "Trigonal bipyramidal", None, None, False),
          ("SF₆", "Octahedral", None, "90°", False), ("XeF₄", "Square planar", None, "90°", False),
          ("SF₄", "Seesaw", None, None, True), ("ClF₃", "T-shaped", None, None, True),
          ("CO₃²⁻", "Trigonal planar", "sp²", "120°", None), ("NO₃⁻", "Trigonal planar", "sp²", "120°", None),
          ("CH₃Cl", "Tetrahedral", "sp³", None, True), ("PCl₃", "Trigonal pyramidal", "sp³", None, True)]


def bs_bond_type(rng, d):
    """Classifying bonds."""
    if d == "easy":
        return classify(rng, [(s, t, f"In {s}, {why}.") for s, t, why in BONDS],
                        "Which type of bonding is present in {x}?", sub="bond_types", tags=["bonding"],
                        wrong_note="Consider whether the atoms are metals or nonmetals, and whether they are identical.")
    if d == "medium":
        pairs = [("C–H", "O–H", "O–H"), ("N–H", "F–H", "F–H"), ("C–Cl", "C–F", "C–F"), ("H–Cl", "H–Br", "H–Cl"),
                 ("C–O", "C–N", "C–O"), ("S–H", "O–H", "O–H"), ("P–Cl", "P–F", "P–F"), ("H–I", "H–F", "H–F"),
                 ("N–O", "C–O", "C–O"), ("Si–Cl", "Si–F", "Si–F")]
        a, b, right = rng.choice(pairs)
        other = a if right == b else b
        return text(rng, f"Which bond is more polar: {a} or {b}?", right,
                    [(other, "The greater the electronegativity difference, the more polar the bond."),
                     ("They are equally polar", "The electronegativity differences are not the same."),
                     ("Neither bond is polar", "Both bonds join atoms of different electronegativity.")],
                    sub="bond_polarity", tags=["bonding", "polarity"],
                    why=f"The electronegativity difference is larger in {right}, so it is the more polar bond.")
    return classify(rng, [("conducts electricity as a solid and can be hammered into sheets", "Metallic", "Delocalized electrons carry charge and let layers of atoms slide."),
                          ("is brittle, has a high melting point, and conducts electricity only when molten or dissolved", "Ionic", "Its ions are locked in a lattice until it melts or dissolves."),
                          ("has a low melting point and does not conduct electricity in any state", "Molecular covalent", "Its neutral molecules are held together only by weak intermolecular forces."),
                          ("is extremely hard, has a very high melting point, and does not conduct electricity", "Network covalent", "Every atom is covalently bonded to its neighbors throughout the solid."),
                          ("is soft, dissolves in nonpolar solvents, and melts below 100°C", "Molecular covalent", "Weak forces between neutral molecules are easily overcome."),
                          ("is shiny, ductile and an excellent conductor of heat", "Metallic", "The sea of delocalized electrons explains luster, ductility and conduction.")],
                    "A solid {x}. Which type of solid is it most likely to be?", sub="solids", tags=["bonding", "solids"],
                    wrong_note="Match the properties to the particles and the forces holding them together.")


def bs_vsepr(rng, d):
    """Molecular geometry, hybridization and polarity."""
    if d == "easy":
        return classify(rng, [(f, g, f"Counting the bonding groups and lone pairs around the central atom of {f} gives a {g.lower()} shape.")
                              for f, g, *_ in SHAPES], "What is the molecular geometry of {x}?",
                        sub="molecular_geometry", tags=["vsepr"],
                        wrong_note="Count the bonding groups and lone pairs on the central atom.")
    if d == "medium":
        if rng.random() < 0.5:
            return classify(rng, [(f, h, f"The central atom of {f} has {dict(sp=2, **{'sp²': 3, 'sp³': 4})[h]} electron domains, which corresponds to {h} hybridization.")
                                  for f, _, h, *_ in SHAPES if h], "What is the hybridization of the central atom in {x}?",
                            sub="hybridization", tags=["vsepr", "hybridization"], labels=["sp³d"],
                            wrong_note="Count electron domains: 2 → sp, 3 → sp², 4 → sp³.")
        return classify(rng, [(f, a, f"{f} is {g.lower()}, with bond angles of {a}.") for f, g, _, a, _ in SHAPES if a],
                        "What is the approximate bond angle in {x}?", sub="bond_angles", tags=["vsepr"],
                        wrong_note="Find the geometry first; lone pairs squeeze the bond angles slightly.")
    f, g, _, _, polar = rng.choice([s for s in SHAPES if s[4] is not None])
    right = (f"Polar, because its {g.lower()} shape leaves the bond dipoles unbalanced" if polar
             else f"Nonpolar, because its symmetric {g.lower()} shape makes the bond dipoles cancel")
    wrong = [(f"Nonpolar, because its symmetric {g.lower()} shape makes the bond dipoles cancel" if polar
              else f"Polar, because its {g.lower()} shape leaves the bond dipoles unbalanced",
              "Check whether the arrangement of bonds and lone pairs is symmetric."),
             ("Polar, because every molecule with polar bonds is polar", "Polar bonds can cancel in a symmetric molecule."),
             ("Nonpolar, because it contains only covalent bonds", "Covalent bonds can be polar."),
             ("Polar, because it has an odd number of atoms", "Polarity depends on shape and bond dipoles, not on the count of atoms.")]
    return text(rng, f"Is a molecule of {f} polar or nonpolar, and why?", right, wrong, sub="molecular_polarity",
                tags=["vsepr", "polarity"],
                why=f"{f} is {g.lower()}. " + ("The dipoles do not cancel, so it has a net dipole moment." if polar
                                             else "The equal bond dipoles point symmetrically and cancel."))


VALENCE = [("CO₂", 16), ("NH₃", 8), ("SO₄²⁻", 32), ("NO₃⁻", 24), ("H₂O", 8), ("CH₄", 8), ("PCl₃", 26), ("CO₃²⁻", 24),
           ("NH₄⁺", 8), ("O₃", 18), ("SO₂", 18), ("HCN", 10), ("N₂", 10), ("CO", 10), ("SF₆", 48), ("ClO₃⁻", 26),
           ("PO₄³⁻", 32), ("H₃O⁺", 8), ("CCl₄", 32), ("BF₃", 24)]
SIGMA_PI = [("N₂", 1, 2), ("CO₂", 2, 2), ("C₂H₄", 5, 1), ("C₂H₂", 3, 2), ("HCN", 2, 2), ("CH₂O", 3, 1), ("C₂H₆", 7, 0),
            ("O₂", 1, 1), ("H₂O", 2, 0), ("NH₃", 3, 0), ("CH₄", 4, 0), ("C₃H₈", 10, 0), ("C₃H₆ (propene)", 8, 1)]
FORMAL = [("nitrogen in NH₄⁺", "+1", "5 valence electrons − 0 lone-pair electrons − 4 bonds = +1"),
          ("carbon in CO (drawn with a triple bond)", "−1", "4 − 2 − 3 = −1"),
          ("oxygen in CO (drawn with a triple bond)", "+1", "6 − 2 − 3 = +1"),
          ("oxygen in H₃O⁺", "+1", "6 − 2 − 3 = +1"), ("boron in BF₄⁻", "−1", "3 − 0 − 4 = −1"),
          ("nitrogen in NH₃", "0", "5 − 2 − 3 = 0"), ("nitrogen in NO₃⁻", "+1", "5 − 0 − 4 = +1"),
          ("a singly bonded oxygen in NO₃⁻", "−1", "6 − 6 − 1 = −1"), ("carbon in CO₂", "0", "4 − 0 − 4 = 0"),
          ("the central oxygen in O₃", "+1", "6 − 2 − 3 = +1"), ("sulfur in SO₄²⁻ drawn with four single bonds", "+2", "6 − 0 − 4 = +2"),
          ("oxygen in OH⁻", "−1", "6 − 6 − 1 = −1")]


def bs_lewis(rng, d):
    """Lewis structures: electron counts, sigma and pi bonds, formal charge."""
    if d == "easy":
        f, n = rng.choice(VALENCE)
        return count(rng, f"How many valence electrons must be shown in the Lewis structure of {f}?", n,
                 [(n + 2, "Add one electron for each negative charge and subtract one for each positive charge."),
                  (n - 2, "Add one electron for each negative charge and subtract one for each positive charge."),
                  (n + 8, "Add the valence electrons of every atom, adjusting for the charge.")],
                 sub="lewis_structures", tags=["lewis"],
                 why=f"Add the valence electrons of each atom and adjust for the charge: {n} electrons.")
    if d == "medium":
        f, s, p = rng.choice(SIGMA_PI)
        if rng.random() < 0.5:
            return count(rng, f"How many sigma (σ) bonds are in one molecule of {f}?", s,
                     [(s + p, "That counts the pi bonds as well."), (s - 1 if s > 1 else 3, "Every single bond, and one bond of each multiple bond, is a sigma bond."),
                      (s + 2 * p if p else s + 2, "Each multiple bond contains exactly one sigma bond.")],
                     sub="sigma_pi_bonds", tags=["lewis", "bonding"],
                     why=f"Each single bond is one σ bond, and each double or triple bond contains one σ bond: {s} in all.")
        return count(rng, f"How many pi (π) bonds are in one molecule of {f}?", p,
                 [(s, "That is the number of sigma bonds."), (p + 1, "A double bond has one π bond; a triple bond has two."),
                  (p + 2, "A double bond has one π bond; a triple bond has two.")],
                 sub="sigma_pi_bonds", tags=["lewis", "bonding"],
                 why=f"A double bond contributes one π bond and a triple bond two: {p} in {f}.")
    return classify(rng, [(a, c, f"Formal charge = valence electrons − nonbonding electrons − bonds: {w}.") for a, c, w in FORMAL],
                    "What is the formal charge on {x}?", sub="formal_charge", tags=["lewis", "formal_charge"],
                    labels=["+2", "−2"],
                    wrong_note="Formal charge = valence electrons − nonbonding electrons − number of bonds.")


LATTICE = [("MgO", "NaCl", "its ions carry charges of 2+ and 2− rather than 1+ and 1−"),
           ("NaF", "NaCl", "the fluoride ion is smaller than the chloride ion, so the ions sit closer together"),
           ("NaCl", "KCl", "the sodium ion is smaller than the potassium ion, so the ions sit closer together"),
           ("CaO", "KCl", "its ions carry charges of 2+ and 2− rather than 1+ and 1−"),
           ("LiF", "LiBr", "the fluoride ion is smaller than the bromide ion, so the ions sit closer together"),
           ("MgO", "MgS", "the oxide ion is smaller than the sulfide ion, so the ions sit closer together"),
           ("Al₂O₃", "Na₂O", "the aluminum ion has a 3+ charge rather than 1+"),
           ("NaCl", "CsCl", "the sodium ion is much smaller than the cesium ion"),
           ("KF", "KI", "the fluoride ion is smaller than the iodide ion, so the ions sit closer together")]
MULTIPLE = [("carbon–carbon", "C–C", "C=C", "C≡C"), ("nitrogen–nitrogen", "N–N", "N=N", "N≡N"), ("carbon–oxygen", "C–O", "C=O", "C≡O"),
            ("carbon–nitrogen", "C–N", "C=N", "C≡N")]


def bs_lattice(rng, d):
    """Coulomb's law in ionic solids; bond order, length and energy."""
    if d == "easy":
        kind, single, double, triple = rng.choice(MULTIPLE)
        ask = rng.choice(["shortest", "strongest", "longest", "weakest"])
        right = triple if ask in ("shortest", "strongest") else single
        return text(rng, f"Which {kind} bond is the {ask}?", right,
                    [(b, "More shared electron pairs pull the atoms closer and bind them more strongly.") for b in (single, double, triple) if b != right]
                    + [("They are all the same", "Bond order changes both length and strength.")],
                    sub="bond_order", tags=["bonding", "bond_energy"],
                    why="Triple bonds are the shortest and strongest; single bonds are the longest and weakest.")
    strong, weak, why = rng.choice(LATTICE)
    if d == "medium":
        ask = rng.choice(["higher melting point", "greater lattice energy"])
        return text(rng, f"Which compound has the {ask}: {' or '.join(sorted([strong, weak]))}?", strong,
                    [(weak, "Use Coulomb's law: compare ion charges first, then ion sizes."),
                     ("They are equal", "The ions differ in charge or size."),
                     ("It cannot be predicted", "Coulomb's law allows the comparison.")],
                    sub="lattice_energy", tags=["bonding", "coulomb"],
                    why=f"{strong} has the stronger ionic attractions because {why}.")
    return text(rng, f"{strong} has a higher melting point than {weak}. Which statement best explains this?",
                f"In {strong}, {why}, which strengthens the attractions",
                [(f"{strong} has more covalent character", "Both are ionic solids; compare the Coulombic attractions."),
                 (f"{weak} has stronger London dispersion forces", "Ionic solids are held together by attractions between ions."),
                 (f"{strong} has a greater molar mass", "Molar mass does not determine the strength of ionic attractions.")],
                sub="lattice_energy", tags=["bonding", "coulomb"],
                why="By Coulomb's law the attraction grows with larger charges and shorter distances between ions.")


# --------------------------------------------------------------------------- Unit 3: Properties of substances and mixtures

IMF = [("CH₄", "London dispersion forces", "it is nonpolar"), ("HCl", "Dipole–dipole forces", "it is polar but has no N–H, O–H or F–H bond"),
       ("H₂O", "Hydrogen bonding", "it has O–H bonds"), ("NH₃", "Hydrogen bonding", "it has N–H bonds"),
       ("CO₂", "London dispersion forces", "it is nonpolar"), ("HF", "Hydrogen bonding", "it has an F–H bond"),
       ("CH₃OH", "Hydrogen bonding", "it has an O–H bond"), ("I₂", "London dispersion forces", "it is nonpolar"),
       ("CH₃Cl", "Dipole–dipole forces", "it is polar but has no N–H, O–H or F–H bond"), ("Ar", "London dispersion forces", "it consists of single nonpolar atoms"),
       ("C₂H₆", "London dispersion forces", "it is nonpolar"), ("H₂S", "Dipole–dipole forces", "it is polar but has no N–H, O–H or F–H bond"),
       ("CH₃OCH₃", "Dipole–dipole forces", "it is polar but has no O–H bond"), ("C₆H₁₄", "London dispersion forces", "it is nonpolar"),
       ("CCl₄", "London dispersion forces", "its polar bonds cancel, leaving a nonpolar molecule"), ("SO₂", "Dipole–dipole forces", "it is a bent, polar molecule"),
       ("CH₃NH₂", "Hydrogen bonding", "it has N–H bonds"), ("Br₂", "London dispersion forces", "it is nonpolar")]
BOILING = [("H₂O", "H₂S", "H₂O molecules form hydrogen bonds", 1), ("C₄H₁₀", "C₂H₆", "C₄H₁₀ has more electrons and so stronger London dispersion forces", 1),
           ("Br₂", "Cl₂", "Br₂ has a larger, more polarizable electron cloud", 1), ("HF", "HCl", "HF molecules form hydrogen bonds", 1),
           ("NH₃", "PH₃", "NH₃ molecules form hydrogen bonds", 1), ("CH₃CH₂OH", "CH₃OCH₃", "ethanol has an O–H bond and forms hydrogen bonds", 2),
           ("I₂", "F₂", "I₂ has a much larger, more polarizable electron cloud", 1), ("C₈H₁₈", "C₅H₁₂", "C₈H₁₈ has more electrons and more surface contact", 1),
           ("CH₃OH", "CH₄", "CH₃OH molecules form hydrogen bonds", 1), ("pentane", "2,2-dimethylpropane", "the straight chain of pentane gives more surface contact between molecules", 3),
           ("HBr", "HCl", "HBr has a larger, more polarizable electron cloud, which outweighs its smaller dipole", 3),
           ("NaCl", "HCl", "NaCl is held together by ionic bonds, far stronger than intermolecular forces", 2),
           ("CH₃CH₂CH₂OH", "CH₃CH₂CH₃", "propanol has an O–H bond and forms hydrogen bonds", 2),
           ("Kr", "Ne", "Kr has a larger, more polarizable electron cloud", 1),
           ("CH₃COOH", "CH₃CHO", "the O–H bond in CH₃COOH allows hydrogen bonding", 3)]


def im_identify(rng, d):
    """Naming the intermolecular forces in a substance."""
    if d == "easy":
        return classify(rng, [(f, t, f"{t} are the strongest forces between molecules of {f} because {w}.") for f, t, w in IMF],
                        "What is the strongest type of intermolecular force between molecules of pure {x}?",
                        sub="imf_types", tags=["imf"], labels=["Ion–dipole forces", "Covalent bonds"],
                        wrong_note="Decide whether the molecule is polar, then look for N–H, O–H or F–H bonds.")
    if d == "medium":
        hb = [f for f, t, _ in IMF if t == "Hydrogen bonding"]
        not_hb = [f for f, t, _ in IMF if t != "Hydrogen bonding"] + ["CH₃F", "H₂", "CH₂O"]
        right = rng.choice(hb)
        wrong = rng.sample(not_hb, 4)
        return text(rng, "Which substance forms hydrogen bonds between its own molecules?", right,
                    [(w, "Hydrogen bonding requires H bonded directly to N, O or F.") for w in wrong],
                    sub="hydrogen_bonding", tags=["imf", "hydrogen_bonding"],
                    why=f"Only {right} has hydrogen bonded directly to N, O or F.")
    return classify(rng, [("NaCl dissolving in water", "Ion–dipole forces", "Ions are attracted to the partial charges on polar water molecules."),
                          ("I₂ dissolving in hexane", "London dispersion forces", "Both substances are nonpolar."),
                          ("ethanol mixing with water", "Hydrogen bonding", "Both have O–H bonds."),
                          ("HCl gas condensing to a liquid", "Dipole–dipole forces", "HCl is polar and has no N–H, O–H or F–H bond."),
                          ("KBr dissolving in water", "Ion–dipole forces", "Ions are attracted to the partial charges on polar water molecules."),
                          ("liquid nitrogen forming from N₂ gas", "London dispersion forces", "N₂ is nonpolar."),
                          ("ammonia dissolving in water", "Hydrogen bonding", "N–H and O–H groups hydrogen-bond with each other."),
                          ("acetone (CH₃COCH₃) mixing with CH₃Cl", "Dipole–dipole forces", "Both molecules are polar, and neither has an O–H, N–H or F–H bond.")],
                    "Which attraction is the most important one formed in this process: {x}?", sub="imf_types", tags=["imf", "solutions"],
                    wrong_note="Identify the particles involved: ions, polar molecules or nonpolar molecules.")


def im_boiling(rng, d):
    """Comparing boiling points."""
    level = {"easy": 1, "medium": 2, "hard": 3}[d]
    pool = [b for b in BOILING if b[3] <= level and (d != "hard" or b[3] >= 2)]
    high, low, why, _ = rng.choice(pool)
    if d == "easy":
        return text(rng, f"Which substance has the higher boiling point: {' or '.join(sorted([high, low]))}?", high,
                    [(low, "Compare the strength of the attractions between particles."),
                     ("They boil at the same temperature", "Their intermolecular forces differ in strength."),
                     ("It depends only on the atmospheric pressure", "At the same pressure, stronger attractions mean a higher boiling point.")],
                    sub="boiling_points", tags=["imf", "boiling_point"],
                    why=f"{high} has the higher boiling point because {why}.")
    return text(rng, f"{high} has a higher boiling point than {low}. Which statement best explains this?",
                why[0].upper() + why[1:],
                [(f"{high} has stronger covalent bonds within its molecules", "Boiling separates particles from one another; it does not break covalent bonds within molecules."),
                 (f"{low} has the greater molar mass", "Compare the attractions between particles, not just the masses."),
                 (f"{low} molecules form hydrogen bonds", "Check which substance, if either, has H bonded to N, O or F.")],
                sub="boiling_points", tags=["imf", "boiling_point"],
                why="Boiling point rises with the strength of the attractions between particles. " + why[0].upper() + why[1:] + ".")


SERIES = [(["CH₄", "C₂H₆", "C₃H₈", "C₄H₁₀", "C₅H₁₂", "C₆H₁₄", "C₈H₁₈"], "the larger molecule has more electrons and stronger London dispersion forces"),
          (["F₂", "Cl₂", "Br₂", "I₂"], "the larger molecule has a more polarizable electron cloud and stronger London dispersion forces"),
          (["He", "Ne", "Ar", "Kr", "Xe"], "the larger atom has a more polarizable electron cloud and stronger London dispersion forces"),
          (["HCl", "HBr", "HI"], "the larger molecule has stronger London dispersion forces, which outweigh the change in polarity"),
          (["CH₃OH", "C₂H₅OH", "C₃H₇OH", "C₄H₉OH"], "all four form hydrogen bonds, and the longer chain adds stronger London dispersion forces")]
# sets listed from lowest to highest boiling point, with the reason for the top and the bottom
MIXED_SETS = [(["CH₄", "CH₃Cl", "CH₃OH", "NaCl"], "NaCl is ionic", "CH₄ is nonpolar, with only weak London dispersion forces"),
              (["He", "HCl", "H₂O", "KBr"], "KBr is ionic", "He atoms attract one another only very weakly"),
              (["C₃H₈", "CH₃OCH₃", "CH₃CHO", "C₂H₅OH"], "only C₂H₅OH forms hydrogen bonds", "C₃H₈ is nonpolar"),
              (["N₂", "CH₄", "NH₃", "H₂O"], "H₂O forms the most extensive hydrogen bonds", "N₂ is small and nonpolar"),
              (["H₂", "CO₂", "CH₃Cl", "HF"], "HF forms hydrogen bonds", "H₂ has very few electrons"),
              (["Ne", "C₂H₆", "H₂S", "CH₃NH₂"], "CH₃NH₂ forms hydrogen bonds", "Ne atoms attract one another only very weakly")]


def im_rank(rng, d):
    """Ranking substances by boiling point or vapor pressure."""
    if d == "hard":
        items, top, bottom = rng.choice(MIXED_SETS)
        high = rng.random() < 0.5
        right = items[-1] if high else items[0]
        shown = sorted(items)
        return text(rng, f"Which of these substances has the {'highest' if high else 'lowest'} boiling point: "
                         f"{', '.join(shown[:-1])} or {shown[-1]}?", right,
                    [(o, "Rank the attractions: ionic > hydrogen bonding > dipole–dipole > London dispersion (for similar sizes).") for o in items if o != right],
                    sub="boiling_points", tags=["imf", "boiling_point"],
                    why=f"{right} has the {'highest' if high else 'lowest'} boiling point because {top if high else bottom}.")
    series, why = rng.choice(SERIES)
    items = sorted(rng.sample(series, min(4, len(series)) if len(series) > 3 else 3), key=series.index)
    if len(items) < 4:
        items = list(series)
    kind = rng.choice(["highest boiling point", "lowest boiling point"] if d == "easy"
                      else ["highest vapor pressure at a given temperature", "lowest vapor pressure at a given temperature"])
    strongest = kind in ("highest boiling point", "lowest vapor pressure at a given temperature")
    right = items[-1] if strongest else items[0]
    shown = sorted(items)
    wrong = [(o, "Compare the strength of the attractions between particles.") for o in items if o != right]
    if len(wrong) < 3:
        wrong.append(("They are all the same", "The strength of the attractions differs across the series."))
    return text(rng, f"Which of these substances has the {kind}: {', '.join(shown[:-1])} or {shown[-1]}?", right, wrong,
                sub="boiling_points", tags=["imf", "boiling_point"],
                why=f"Within this series {why}. Stronger attractions mean a higher boiling point and a lower vapor "
                    f"pressure, so the answer is {right}.")


_IM_CONCEPTS = {
    "easy": [
        Item("Which liquid would have the higher vapor pressure at room temperature?",
             "The one with weaker intermolecular forces",
             [("The one with stronger intermolecular forces", "Stronger attractions keep more molecules in the liquid."),
              ("The one with the higher boiling point", "A higher boiling point goes with a lower vapor pressure."),
              ("They must be equal at the same temperature", "Vapor pressure depends on the substance.")],
             "Weaker attractions let more molecules escape into the gas phase, raising the vapor pressure."),
        Item("Why does table salt dissolve in water but not in hexane?",
             "Polar water molecules attract the ions strongly; nonpolar hexane molecules do not",
             [("Hexane molecules are too small to surround the ions", "Size is not the issue; polarity is."),
              ("Salt reacts chemically with water but not with hexane", "Dissolving salt is a physical process."),
              ("Water has a higher molar mass than hexane", "Water's molar mass is lower, and mass is not the cause.")],
             "Ion–dipole attractions with water compensate for breaking up the lattice; hexane offers only weak dispersion forces."),
        Item("What happens to the temperature of a pure liquid while it boils at constant pressure?",
             "It stays constant", [("It rises steadily", "The energy goes into separating molecules, not speeding them up."),
                                   ("It falls", "Heat is still being added."), ("It rises, then falls", "It holds steady until the liquid is gone.")],
             "During a phase change the added energy overcomes intermolecular attractions, so the temperature does not change."),
        Item("Which pair of liquids is most likely to mix completely?", "Water and methanol, CH₃OH",
             [("Water and hexane, C₆H₁₄", "A polar and a nonpolar liquid do not mix well."),
              ("Water and carbon tetrachloride, CCl₄", "CCl₄ is nonpolar."), ("Water and octane, C₈H₁₈", "Octane is nonpolar.")],
             "Both water and methanol form hydrogen bonds, so they attract each other as well as themselves."),
    ],
    "medium": [
        Item("Paper chromatography separates a mixture of dyes using a polar paper and a nonpolar solvent. Which "
             "dye travels farthest up the paper?", "The least polar dye",
             [("The most polar dye", "It is held back by its attraction to the polar paper."),
              ("The dye with the greatest molar mass", "Separation depends on relative attractions to the paper and solvent."),
              ("All dyes travel the same distance", "Then no separation would occur.")],
             "The least polar dye is most attracted to the nonpolar moving solvent and least to the polar paper."),
        Item("Liquid A is more viscous and has a higher surface tension than liquid B at the same temperature. "
             "What does this suggest?", "The intermolecular forces in A are stronger than those in B",
             [("The molecules of A are moving faster", "At the same temperature the average kinetic energies are equal."),
              ("The covalent bonds in A are stronger", "These properties depend on forces between molecules."),
              ("A has the higher vapor pressure", "Stronger forces mean a lower vapor pressure.")],
             "Viscosity and surface tension both increase with the strength of intermolecular forces."),
        Item("A substance is a gas at room temperature and consists of small nonpolar molecules. Which "
             "statement is most likely true of it?", "It has weak London dispersion forces and a low boiling point",
             [("It forms hydrogen bonds", "Nonpolar molecules cannot hydrogen-bond."),
              ("It is an ionic compound", "Ionic compounds are solids at room temperature."),
              ("It dissolves readily in water", "Nonpolar substances dissolve poorly in water.")],
             "Small nonpolar molecules attract one another only weakly, so little energy is needed to separate them."),
        Item("Which statement describes an interstitial alloy, such as steel?",
             "Small atoms fit into the spaces between larger metal atoms",
             [("Atoms of similar size replace some of the host metal's atoms", "That describes a substitutional alloy, such as brass."),
              ("Metal atoms transfer electrons to nonmetal atoms", "That describes an ionic compound."),
              ("Molecules are held together by dispersion forces", "Alloys are metallic solids.")],
             "In steel, small carbon atoms occupy holes between iron atoms, making the lattice harder to deform."),
    ],
    "hard": [
        Item("The gases NH₃ and CH₄ have similar molar masses. At high pressure and low temperature, which "
             "deviates more from ideal behavior, and why?", "NH₃, because its molecules attract one another more strongly",
             [("CH₄, because its molecules are larger", "The molecules are similar in size; the attractions differ."),
              ("CH₄, because it is nonpolar", "Weaker attractions make a gas behave more ideally."),
              ("Neither; all gases are ideal under all conditions", "Real gases deviate when molecules are close together and slow.")],
             "Hydrogen bonding between NH₃ molecules lowers the pressure below the ideal value."),
        Item("A student dissolves a nonvolatile solute in water. Which particle-level drawing best represents "
             "NaCl(aq)?", "Separate Na⁺ and Cl⁻ ions, each surrounded by water molecules oriented by charge",
             [("Intact NaCl units spread among water molecules", "Soluble ionic compounds dissociate into ions."),
              ("Na and Cl atoms bonded to water molecules", "The particles are ions, and they are not covalently bonded to water."),
              ("Na⁺ ions surrounded by the hydrogen ends of water molecules", "Cations attract the oxygen (negative) end of water.")],
             "Water's oxygen ends face the cations and its hydrogen ends face the anions."),
        Item("Ethanol (C₂H₅OH) and dimethyl ether (CH₃OCH₃) have the same molar mass, but ethanol's heat of "
             "vaporization is much larger. Why?", "Ethanol molecules form hydrogen bonds with one another",
             [("Ethanol has stronger London dispersion forces", "With the same formula, the dispersion forces are similar."),
              ("Dimethyl ether is nonpolar", "Dimethyl ether is polar; it simply lacks an O–H bond."),
              ("Ethanol's covalent bonds are stronger", "Vaporization does not break covalent bonds.")],
             "Only ethanol has an O–H bond, so only ethanol molecules hydrogen-bond to each other."),
        Item("Substance X is a hard, brittle solid that melts at 801°C and conducts electricity when molten. "
             "Substance Y is a soft solid that melts at 80°C and never conducts. What are X and Y?",
             "X is ionic and Y is molecular",
             [("X is metallic and Y is ionic", "Metals conduct as solids; ionic solids have high melting points."),
              ("X is molecular and Y is ionic", "The high melting point and molten conductivity point to an ionic solid."),
              ("X is network covalent and Y is metallic", "Network solids do not conduct when molten; metals conduct as solids.")],
             "Ionic solids are brittle, high-melting and conduct when molten; molecular solids melt easily and do not conduct."),
    ],
}
im_concepts = authored("im_concepts", "imf_properties", _IM_CONCEPTS, tags=["imf", "concept"])


def gs_ideal(rng, d):
    """Gas laws."""
    if d == "easy":
        n = rng.choice([0.25, 0.5, 1.5, 2, 2.5, 3, 4, 0.1])
        gas = rng.choice(["N₂", "O₂", "He", "CO₂", "Ar", "H₂"])
        if rng.random() < 0.5:
            return q(rng, f"What volume does {n} mol of {gas} occupy at STP? (Molar volume at STP = 22.4 L/mol)",
                     n * 22.4, "L",
                     [(22.4 / n if n != 1 else 44.8, "Multiply the moles by the molar volume."), (22.4, "That is the volume of exactly one mole."),
                      (n, "Multiply by 22.4 L/mol.")],
                     sub="gas_laws", tags=["gases"], why=f"V = n × 22.4 L/mol = {dec(n * 22.4)} L.")
        p, v = rng.choice([1, 2, 3, 4]), rng.choice([2, 3, 6, 12])
        k = rng.choice([2, 3, 4])
        return q(rng, f"A gas occupies {v * k} L at {p} atm. If the temperature and amount of gas stay constant, "
                      f"what is its volume at {p * k} atm?", v, "L",
                 [(v * k * k, "Pressure and volume are inversely proportional."), (v * k, "The volume changes when the pressure changes."),
                  (v * k + k, "Use P₁V₁ = P₂V₂.")],
                 sub="gas_laws", tags=["gases", "boyle"],
                 why=f"P₁V₁ = P₂V₂: ({p})({v * k}) = ({p * k})V₂, so V₂ = {v} L.")
    if d == "medium":
        t1, t2 = rng.choice([(27, 327), (27, 127), (127, 327), (27, 177), (-73, 127), (27, 227), (-23, 227)])
        v1 = rng.choice([2, 3, 4.5, 6])
        v2 = v1 * (t2 + 273) / (t1 + 273)
        return q(rng, f"A gas in a flexible container occupies {v1} L at {t1}°C. What is its volume at {t2}°C if "
                      f"the pressure and amount of gas stay constant?".replace("-", "−"), v2, "L",
                 [(round(v1 * t2 / t1, 2) if t1 > 0 else v1 * 3, "Convert the temperatures to kelvins first."),
                  (v1 * (t1 + 273) / (t2 + 273), "Volume increases when temperature increases."),
                  (v1, "The volume changes with temperature.")],
                 sub="gas_laws", tags=["gases", "charles"],
                 why=f"V₁/T₁ = V₂/T₂ with T in kelvins: {v1}/{t1 + 273} = V₂/{t2 + 273}, so V₂ = {dec(v2)} L.")
    mm, name = rng.choice([(28, "N₂"), (32, "O₂"), (44, "CO₂"), (16, "CH₄"), (4, "He"), (64, "SO₂"), (2, "H₂")])
    dens = round(mm / 22.4, 2)
    if rng.random() < 0.5:
        return q(rng, f"What is the density of {name} gas at STP? (Molar mass = {mm} g/mol; molar volume at STP = "
                      f"22.4 L/mol)", dens, "g/L",
                 [(round(22.4 / mm, 2), "Density is mass divided by volume."), (mm, "Divide the molar mass by the molar volume."),
                  (round(mm * 22.4, 1), "Divide, do not multiply.")],
                 sub="gas_density", tags=["gases", "density"],
                 why=f"One mole has a mass of {mm} g and occupies 22.4 L: {mm}/22.4 = {dec(dens)} g/L.")
    others = [m for m in (2, 4, 16, 28, 32, 44, 64) if m != mm]
    rng.shuffle(others)
    return q(rng, f"A gas has a density of {dec(dens)} g/L at STP. What is its molar mass? (Molar volume at STP = "
                  f"22.4 L/mol)", mm, "g/mol",
             [(o, "Multiply the density by 22.4 L/mol.") for o in others[:3]],
             sub="gas_density", tags=["gases", "density"],
             why=f"M = density × molar volume = {dec(dens)} × 22.4 ≈ {mm} g/mol.")


def gs_partial(rng, d):
    """Partial pressures."""
    a, b, c = rng.randint(1, 5), rng.randint(1, 5), rng.randint(1, 4)
    if d == "easy":
        pa, pb, pc = [round(x * rng.choice([0.1, 0.2, 0.25]), 2) for x in (a, b, c)]
        tot = round(pa + pb + pc, 2)
        return q(rng, f"A mixture of gases contains N₂ at {pa} atm, O₂ at {pb} atm and Ar at {pc} atm. What is the "
                      f"total pressure?", tot, "atm",
                 [(round(tot / 3, 3), "Add the partial pressures; do not average them."), (round(pa * pb * pc, 3) if round(pa * pb * pc, 3) != tot else tot * 2, "Partial pressures add."),
                  (max(pa, pb, pc) if max(pa, pb, pc) != tot else tot / 2, "Every gas contributes to the total.")],
                 sub="partial_pressure", tags=["gases", "dalton"],
                 why=f"P_total = {pa} + {pb} + {pc} = {dec(tot)} atm.")
    if d == "medium":
        tot = rng.choice([1, 2, 3, 5, 10]) * (a + b)
        return q(rng, f"A container holds {a} mol of He and {b} mol of Ne at a total pressure of {tot} atm. What "
                      f"is the partial pressure of He?", tot * a / (a + b), "atm",
                 [(tot * b / (a + b) if a != b else tot, "That is the partial pressure of Ne."), (tot / 2 if a != b else tot / 4, "The gases are not present in equal amounts." if a != b else "Each gas contributes half the total."),
                  (tot * a, "Multiply the total pressure by the mole fraction.")],
                 sub="partial_pressure", tags=["gases", "dalton", "mole_fraction"],
                 why=f"Mole fraction of He = {a}/{a + b}, so P_He = ({a}/{a + b})({tot}) = {dec(tot * a / (a + b))} atm.")
    t, vp = rng.choice([(20, 18), (25, 24), (30, 32), (22, 20), (27, 27)])
    tot = rng.choice([740, 750, 755, 760, 765])
    return q(rng, f"Hydrogen gas is collected over water at {t}°C, where the vapor pressure of water is {vp} torr. "
                  f"The total pressure in the collection tube is {tot} torr. What is the partial pressure of the "
                  f"hydrogen?", tot - vp, "torr",
             [(tot + vp, "The water vapor is part of the total; subtract it."), (tot, "Some of the pressure comes from water vapor."),
              (vp, "That is the water vapor's share.")],
             sub="partial_pressure", tags=["gases", "dalton"],
             why=f"P_H₂ = P_total − P_water = {tot} − {vp} = {tot - vp} torr.")


SALTS = [("NaCl", 58.5, 1, "Cl⁻"), ("CaCl₂", 111, 2, "Cl⁻"), ("NaOH", 40, 1, "OH⁻"), ("KNO₃", 101, 1, "NO₃⁻"),
         ("Na₂SO₄", 142, 2, "Na⁺"), ("AlCl₃", 133.5, 3, "Cl⁻"), ("MgCl₂", 95, 2, "Cl⁻"), ("K₃PO₄", 212, 3, "K⁺"),
         ("KBr", 119, 1, "Br⁻"), ("Ca(NO₃)₂", 164, 2, "NO₃⁻")]


def gs_molarity(rng, d):
    """Molarity, dilution and ion concentrations."""
    f, mm, k, ion = rng.choice(SALTS)
    if d == "easy":
        n, v = rng.choice([0.1, 0.2, 0.5, 1, 1.5, 2]), rng.choice([0.25, 0.5, 2, 4, 0.1])
        return q(rng, f"What is the molarity of a solution that contains {n} mol of {f} in {v} L of solution?",
                 n / v, "M",
                 [(n * v, "Molarity is moles divided by liters."), (v / n, "Divide the moles by the volume."),
                  (n, "Divide by the volume in liters.")],
                 sub="molarity", tags=["solutions", "molarity"], why=f"M = n/V = {n}/{v} = {dec(n / v)} M.")
    if d == "medium":
        if rng.random() < 0.5:
            n, v = rng.choice([0.1, 0.2, 0.5, 0.25]), rng.choice([0.25, 0.5, 1, 2])
            return q(rng, f"What is the molarity of a solution made by dissolving {dec(n * mm)} g of {f} in enough "
                          f"water to make {v} L of solution? (Molar mass = {mm} g/mol)", n / v, "M",
                     [(n * mm / v, "Convert grams to moles first."), (n, "Divide the moles by the volume."),
                      (n * v, "Divide by the volume, do not multiply.")],
                     sub="molarity", tags=["solutions", "molarity"],
                     why=f"n = {dec(n * mm)}/{mm} = {dec(n)} mol, and M = {dec(n)}/{v} = {dec(n / v)} M.")
        m1, v1, kk = rng.choice([6, 12, 2, 3, 1.5]), rng.choice([10, 25, 50, 100]), rng.choice([2, 4, 5, 10])
        return q(rng, f"A chemist dilutes {v1} mL of {m1} M {f} to a final volume of {v1 * kk} mL. What is the "
                      f"concentration of the diluted solution?", m1 / kk, "M",
                 [(m1 * kk, "Dilution lowers the concentration."), (m1, "The concentration changes when water is added."),
                  (m1 / (kk - 1), "Use the final total volume in M₁V₁ = M₂V₂.")],
                 sub="dilution", tags=["solutions", "dilution"],
                 why=f"M₁V₁ = M₂V₂: ({m1})({v1}) = M₂({v1 * kk}), so M₂ = {dec(m1 / kk)} M.")
    f, mm, k, ion = rng.choice([s for s in SALTS if s[2] > 1])
    c = rng.choice([0.1, 0.2, 0.25, 0.5, 0.05])
    return q(rng, f"What is the concentration of {ion} ions in a {c} M solution of {f}? Assume the salt "
                  f"dissociates completely.", c * k, "M",
             [(c, "Each formula unit releases more than one of these ions."), (c / k, "Multiply by the subscript, do not divide."),
              (c * (k + 1), "Count only the ions asked for.")],
             sub="ion_concentration", tags=["solutions", "dissociation"],
             why=f"Each formula unit of {f} releases {k} {ion} ions, so [{ion}] = {k} × {c} = {dec(c * k)} M.")


def gs_light(rng, d):
    """Spectroscopy and Beer's law."""
    if d == "easy":
        c1, a1 = rng.choice([0.1, 0.2, 0.05, 0.25]), rng.choice([0.15, 0.2, 0.3, 0.25, 0.12])
        k = rng.choice([2, 3, 4, 0.5])
        return q(rng, f"A {c1} M solution of a dye has an absorbance of {a1}. Using the same cell and wavelength, "
                      f"what is the absorbance of a {dec(c1 * k, 3)} M solution of the dye?", a1 * k, "",
                 [(a1, "Absorbance changes with concentration."), (a1 / k, "Absorbance is directly proportional to concentration."),
                  (a1 * k * k, "The relationship is linear, not quadratic.")],
                 sub="beers_law", tags=["spectroscopy", "beers_law"],
                 why=f"By Beer's law, A = εbc, absorbance is proportional to concentration: {a1} × {dec(k)} = {dec(a1 * k, 3)}.")
    if d == "medium":
        slope, a = rng.choice([2, 4, 5, 10, 20]), rng.choice([0.2, 0.3, 0.4, 0.5, 0.6, 0.8])
        return q(rng, f"A Beer's law calibration line for a colored ion passes through the origin with a slope of "
                      f"{slope} M⁻¹. A solution of the ion has an absorbance of {a}. What is its concentration?",
                 a / slope, "M",
                 [(a * slope, "c = A ÷ slope."), (slope / a, "Divide the absorbance by the slope."), (a, "Divide by the slope of the line.")],
                 sub="beers_law", tags=["spectroscopy", "beers_law"],
                 why=f"A = (slope)c, so c = {a}/{slope} = {dec(a / slope, 4)} M.")
    return classify(rng, [("the vibration of bonds within molecules", "Infrared", "Infrared photons match the energies of molecular vibrations."),
                          ("transitions of electrons between energy levels", "Ultraviolet or visible", "Electronic transitions need the higher energies of UV and visible photons."),
                          ("the rotation of molecules", "Microwave", "Rotational energy levels are closely spaced, matching low-energy microwave photons."),
                          ("the identification of functional groups from bond stretching", "Infrared", "Different bonds absorb characteristic infrared frequencies."),
                          ("the concentration of a colored ion in solution", "Ultraviolet or visible", "Colored species absorb visible light, in proportion to their concentration."),
                          ("the removal of core electrons to measure binding energies", "X-ray", "Only high-energy photons can eject core electrons, as in photoelectron spectroscopy.")],
                    "Which region of the electromagnetic spectrum is used to study {x}?", sub="spectroscopy",
                    tags=["spectroscopy"], labels=["Radio"],
                    wrong_note="Match the photon energy to the size of the energy change: rotations < vibrations < electronic transitions.")


_GS_CONCEPTS = {
    "easy": [
        Item("Samples of He and Xe gas are at the same temperature. How do the average kinetic energies of "
             "their particles compare?", "They are equal",
             [("He is greater", "Average kinetic energy depends only on temperature."),
              ("Xe is greater", "Average kinetic energy depends only on temperature."),
              ("It depends on the pressure", "Only temperature sets the average kinetic energy.")],
             "Average kinetic energy is proportional to the absolute temperature, whatever the gas."),
        Item("Samples of H₂ and O₂ gas are at the same temperature. Which molecules have the greater average "
             "speed?", "H₂", [("O₂", "At equal kinetic energy, heavier molecules move more slowly."),
                              ("They are equal", "Equal kinetic energy with unequal mass means unequal speeds."),
                              ("It depends on the volume", "Speed depends on temperature and molar mass.")],
             "With the same average kinetic energy, the lighter molecules must move faster."),
        Item("According to kinetic molecular theory, what causes the pressure of a gas?",
             "Collisions of gas particles with the container walls",
             [("Attractions between gas particles", "An ideal gas has no attractions between particles."),
              ("The weight of the gas particles", "Pressure comes from collisions, not weight."),
              ("Chemical reactions between particles", "No reaction is needed.")],
             "Each collision with a wall exerts a small force; together they produce the pressure."),
    ],
    "medium": [
        Item("Under which conditions does a real gas behave most like an ideal gas?",
             "High temperature and low pressure",
             [("Low temperature and high pressure", "Then molecules are close and slow, so attractions and volume matter most."),
              ("High temperature and high pressure", "High pressure crowds the molecules together."),
              ("Low temperature and low pressure", "Slow molecules are affected more by attractions.")],
             "Fast-moving, widely spaced molecules have negligible attractions and volume."),
        Item("The temperature of a gas in a rigid container is raised. Why does the pressure rise?",
             "The particles hit the walls more often and with more force",
             [("The particles expand", "Particles do not change size."),
              ("More gas particles are created", "The amount of gas is unchanged."),
              ("The container's volume decreases", "The container is rigid.")],
             "Faster particles collide with the walls more frequently and more forcefully."),
        Item("Two flasks of equal volume at the same temperature and pressure contain different gases. What "
             "must be the same for both?", "The number of gas particles",
             [("The mass of gas", "Different gases have different molar masses."),
              ("The density of the gas", "Density depends on molar mass."),
              ("The average speed of the particles", "Lighter particles move faster at the same temperature.")],
             "Avogadro's law: equal volumes at the same temperature and pressure hold equal numbers of particles."),
    ],
    "hard": [
        Item("A photon of blue light has a higher frequency than a photon of red light. How do their energies "
             "and wavelengths compare?", "The blue photon has more energy and a shorter wavelength",
             [("The blue photon has more energy and a longer wavelength", "Frequency and wavelength are inversely related."),
              ("The blue photon has less energy and a shorter wavelength", "E = hν: higher frequency means more energy."),
              ("They have the same energy, since both are visible light", "Photon energy depends on frequency.")],
             "E = hν and c = λν: higher frequency means more energy and a shorter wavelength."),
        Item("At very high pressure, the measured volume of a real gas is larger than the ideal gas law "
             "predicts. What explains this?", "The gas particles themselves take up a significant share of the volume",
             [("Attractions between particles pull them together", "Attractions would make the volume or pressure smaller, not larger."),
              ("The particles move faster at high pressure", "Speed depends on temperature."),
              ("The particles break apart into atoms", "No chemical change occurs.")],
             "The ideal gas law assumes particles of zero volume; at high pressure their own volume matters."),
        Item("A mixture of 1 mol of He and 1 mol of Ar is in a sealed flask. A tiny hole is opened. Which "
             "describes the gas that escapes first?", "It is richer in He, because He atoms move faster",
             [("It is richer in Ar, because Ar atoms are heavier", "Heavier atoms move more slowly and escape less often."),
              ("It has equal amounts of He and Ar", "Equal partial pressures do not mean equal escape rates."),
              ("Only Ar escapes", "Both escape; He escapes faster.")],
             "Lighter atoms have higher average speeds at the same temperature, so they reach the hole more often."),
    ],
}
gs_concepts = authored("gs_concepts", "kinetic_molecular_theory", _GS_CONCEPTS, tags=["gases", "concept"])


# --------------------------------------------------------------------------- Unit 4: Chemical reactions

# (equation, [(reactant, coefficient, molar mass)], [(product, coefficient, molar mass)])
STOICH = [("2H₂ + O₂ → 2H₂O", [("H₂", 2, 2), ("O₂", 1, 32)], [("H₂O", 2, 18)]),
          ("N₂ + 3H₂ → 2NH₃", [("N₂", 1, 28), ("H₂", 3, 2)], [("NH₃", 2, 17)]),
          ("CH₄ + 2O₂ → CO₂ + 2H₂O", [("CH₄", 1, 16), ("O₂", 2, 32)], [("CO₂", 1, 44), ("H₂O", 2, 18)]),
          ("2Al + 3Cl₂ → 2AlCl₃", [("Al", 2, 27), ("Cl₂", 3, 71)], [("AlCl₃", 2, 133.5)]),
          ("4Fe + 3O₂ → 2Fe₂O₃", [("Fe", 4, 56), ("O₂", 3, 32)], [("Fe₂O₃", 2, 160)]),
          ("2KClO₃ → 2KCl + 3O₂", [("KClO₃", 2, 122.5)], [("KCl", 2, 74.5), ("O₂", 3, 32)]),
          ("C₃H₈ + 5O₂ → 3CO₂ + 4H₂O", [("C₃H₈", 1, 44), ("O₂", 5, 32)], [("CO₂", 3, 44), ("H₂O", 4, 18)]),
          ("CaCO₃ → CaO + CO₂", [("CaCO₃", 1, 100)], [("CaO", 1, 56), ("CO₂", 1, 44)]),
          ("2Mg + O₂ → 2MgO", [("Mg", 2, 24), ("O₂", 1, 32)], [("MgO", 2, 40)]),
          ("2Na + Cl₂ → 2NaCl", [("Na", 2, 23), ("Cl₂", 1, 71)], [("NaCl", 2, 58.5)])]


def rx_stoich(rng, d):
    """Stoichiometry: mole ratios, mass to mass, limiting reactant."""
    eq, reacts, prods = rng.choice(STOICH)
    (a, ca, ma), (b, cb, mb) = rng.choice(reacts), rng.choice(prods)
    t = rng.choice([0.5, 1, 1.5, 2, 3, 0.25])
    if d == "easy":
        return q(rng, f"For the reaction {eq}, how many moles of {b} form when {dec(ca * t)} mol of {a} reacts "
                      f"completely?", cb * t, "mol",
                 [(ca * t, "Use the mole ratio from the balanced equation."), (ca * t * ca / cb, "The ratio is moles of product over moles of reactant."),
                  (cb * t * 2, "Use the coefficients as the mole ratio.")],
                 sub="stoichiometry", tags=["reactions", "stoichiometry"],
                 why=f"The coefficients give {cb} mol {b} per {ca} mol {a}: {dec(ca * t)} × {cb}/{ca} = {dec(cb * t)} mol.")
    if d == "medium":
        return q(rng, f"For the reaction {eq}, what mass of {b} forms when {dec(ca * t * ma)} g of {a} reacts "
                      f"completely? (Molar masses: {a} = {ma} g/mol, {b} = {mb} g/mol)", cb * t * mb, "g",
                 [(ca * t * mb, "Apply the mole ratio from the balanced equation."), (ca * t * ma, "Mass is conserved overall, but this product is not the only substance involved." if len(prods) > 1 or len(reacts) > 1 else "Convert through moles."),
                  (cb * t * ma, "Use the product's molar mass for the last step.")],
                 sub="stoichiometry", tags=["reactions", "stoichiometry"],
                 why=f"{dec(ca * t * ma)} g ÷ {ma} = {dec(ca * t)} mol {a}; × {cb}/{ca} = {dec(cb * t)} mol {b}; × {mb} = "
                     f"{dec(cb * t * mb)} g.")
    eq, reacts, prods = rng.choice([s for s in STOICH if len(s[1]) == 2])
    (a, ca, _), (a2, ca2, _) = reacts
    b, cb, _ = prods[0]
    t1, t2 = rng.sample([0.5, 1, 1.5, 2, 3], 2)
    lim = a if t1 < t2 else a2
    return q(rng, f"For the reaction {eq}, {dec(ca * t1)} mol of {a} is mixed with {dec(ca2 * t2)} mol of {a2}. What "
                  f"is the maximum amount of {b} that can form?", cb * min(t1, t2), "mol",
             [(cb * max(t1, t2), "That assumes the excess reactant is used up; the limiting reactant sets the yield."),
              (cb * (t1 + t2), "Only the limiting reactant determines the amount of product."),
              (ca * t1 + ca2 * t2, "Moles of reactants do not simply add to give moles of product.")],
             sub="limiting_reactant", tags=["reactions", "limiting_reactant"],
             why=f"{dec(ca * t1)} mol {a} could make {dec(cb * t1)} mol {b}; {dec(ca2 * t2)} mol {a2} could make "
                 f"{dec(cb * t2)} mol. {lim} runs out first, so {dec(cb * min(t1, t2))} mol forms.")


# (unbalanced equation, coefficient of O₂ when balanced with smallest whole numbers, sum of all coefficients)
BALANCE = [("C₃H₈ + O₂ → CO₂ + H₂O", 5, 13), ("C₂H₆ + O₂ → CO₂ + H₂O", 7, 19), ("CH₄ + O₂ → CO₂ + H₂O", 2, 6),
           ("C₄H₁₀ + O₂ → CO₂ + H₂O", 13, 33), ("Fe + O₂ → Fe₂O₃", 3, 9), ("Al + O₂ → Al₂O₃", 3, 9),
           ("NH₃ + O₂ → NO + H₂O", 5, 19), ("C₂H₅OH + O₂ → CO₂ + H₂O", 3, 9), ("C₆H₁₂O₆ + O₂ → CO₂ + H₂O", 6, 19),
           ("H₂ + O₂ → H₂O", 1, 5), ("C₂H₄ + O₂ → CO₂ + H₂O", 3, 8), ("C₅H₁₂ + O₂ → CO₂ + H₂O", 8, 20),
           ("Mg + O₂ → MgO", 1, 5), ("P₄ + O₂ → P₄O₁₀", 5, 7), ("SO₂ + O₂ → SO₃", 1, 5),
           ("C₂H₂ + O₂ → CO₂ + H₂O", 5, 13), ("C₆H₆ + O₂ → CO₂ + H₂O", 15, 35), ("CO + O₂ → CO₂", 1, 5),
           ("C₃H₆ + O₂ → CO₂ + H₂O", 9, 23)]


def rx_balance(rng, d):
    """Balancing equations."""
    if d == "hard":
        eq, _, total = rng.choice(BALANCE)
        return count(rng, f"When the equation {eq} is balanced with the smallest whole-number coefficients, what is "
                          f"the sum of all the coefficients?", total,
                     [(total - 1, "Count a coefficient of 1 for any species without a written coefficient."),
                      (total * 2, "Reduce the coefficients to the smallest whole numbers."), (total + 2, "Check that each element balances.")],
                     sub="balancing", tags=["reactions", "balancing"],
                     why=f"Balance each element in turn, then add every coefficient (including 1s): {total}.")
    pool = [b for b in BALANCE if (b[1] <= 3) == (d == "easy")]
    eq, o2, _ = rng.choice(pool)
    return count(rng, f"When the equation {eq} is balanced with the smallest whole-number coefficients, what is "
                      f"the coefficient of O₂?", o2,
                 [(o2 * 2, "Reduce the coefficients to the smallest whole numbers."), (o2 + 1, "Count the oxygen atoms on each side."),
                  (o2 - 1 if o2 > 1 else 4, "Count the oxygen atoms on each side.")],
                 sub="balancing", tags=["reactions", "balancing"],
                 why=f"Balancing the other elements first and oxygen last gives a coefficient of {o2} for O₂.")


# (mixture, type, net ionic equation, spectator ions)
MIXES = [("AgNO₃(aq) and NaCl(aq)", "Precipitation", "Ag⁺(aq) + Cl⁻(aq) → AgCl(s)", "Na⁺ and NO₃⁻"),
         ("HCl(aq) and NaOH(aq)", "Acid–base", "H⁺(aq) + OH⁻(aq) → H₂O(l)", "Na⁺ and Cl⁻"),
         ("Pb(NO₃)₂(aq) and KI(aq)", "Precipitation", "Pb²⁺(aq) + 2I⁻(aq) → PbI₂(s)", "K⁺ and NO₃⁻"),
         ("BaCl₂(aq) and Na₂SO₄(aq)", "Precipitation", "Ba²⁺(aq) + SO₄²⁻(aq) → BaSO₄(s)", "Na⁺ and Cl⁻"),
         ("CaCl₂(aq) and Na₂CO₃(aq)", "Precipitation", "Ca²⁺(aq) + CO₃²⁻(aq) → CaCO₃(s)", "Na⁺ and Cl⁻"),
         ("Zn(s) and CuSO₄(aq)", "Oxidation–reduction", "Zn(s) + Cu²⁺(aq) → Zn²⁺(aq) + Cu(s)", "SO₄²⁻ only"),
         ("HNO₃(aq) and KOH(aq)", "Acid–base", "H⁺(aq) + OH⁻(aq) → H₂O(l)", "K⁺ and NO₃⁻"),
         ("Mg(s) and HCl(aq)", "Oxidation–reduction", "Mg(s) + 2H⁺(aq) → Mg²⁺(aq) + H₂(g)", "Cl⁻ only"),
         ("Cu(s) and AgNO₃(aq)", "Oxidation–reduction", "Cu(s) + 2Ag⁺(aq) → Cu²⁺(aq) + 2Ag(s)", "NO₃⁻ only"),
         ("FeCl₃(aq) and NaOH(aq)", "Precipitation", "Fe³⁺(aq) + 3OH⁻(aq) → Fe(OH)₃(s)", "Na⁺ and Cl⁻"),
         ("HBr(aq) and KOH(aq)", "Acid–base", "H⁺(aq) + OH⁻(aq) → H₂O(l)", "K⁺ and Br⁻")]


# the tempting wrong answer: the spectator ions written as if they reacted
SPECTATOR_EQ = {'AgNO₃(aq) and NaCl(aq)': 'Na⁺(aq) + NO₃⁻(aq) → NaNO₃(s)',
                'HCl(aq) and NaOH(aq)': 'Na⁺(aq) + Cl⁻(aq) → NaCl(s)',
                'Pb(NO₃)₂(aq) and KI(aq)': 'K⁺(aq) + NO₃⁻(aq) → KNO₃(s)',
                'BaCl₂(aq) and Na₂SO₄(aq)': 'Na⁺(aq) + Cl⁻(aq) → NaCl(s)',
                'CaCl₂(aq) and Na₂CO₃(aq)': 'Na⁺(aq) + Cl⁻(aq) → NaCl(s)',
                'Zn(s) and CuSO₄(aq)': 'Zn(s) + SO₄²⁻(aq) → ZnSO₄(s)',
                'HNO₃(aq) and KOH(aq)': 'K⁺(aq) + NO₃⁻(aq) → KNO₃(s)',
                'Mg(s) and HCl(aq)': 'Mg(s) + 2Cl⁻(aq) → MgCl₂(s)',
                'Cu(s) and AgNO₃(aq)': 'Cu(s) + 2NO₃⁻(aq) → Cu(NO₃)₂(s)',
                'FeCl₃(aq) and NaOH(aq)': 'Na⁺(aq) + Cl⁻(aq) → NaCl(s)',
                'HBr(aq) and KOH(aq)': 'K⁺(aq) + Br⁻(aq) → KBr(s)'}


def rx_types(rng, d):
    """Reaction types, net ionic equations and spectator ions."""
    if d == "easy":
        return classify(rng, [(m, t, f"Mixing {m} gives {n}, a{'n' if t[0] in 'AO' else ''} {t.lower()} reaction.") for m, t, n, _ in MIXES],
                        "Which type of reaction occurs when {x} are combined?", sub="reaction_types", tags=["reactions"],
                        labels=["No reaction occurs", "Decomposition"],
                        wrong_note="Look for a solid forming, a proton transfer, or a change in oxidation numbers.")
    if d == "medium":
        m, _, n, s = rng.choice(MIXES)
        others = sorted({x[2] for x in MIXES if x[2] != n})
        rng.shuffle(others)
        return text(rng, f"What is the net ionic equation for the reaction that occurs when {m} are combined?", n,
                    [(SPECTATOR_EQ[m], "Those ions stay dissolved; they are spectators.")]
                    + [(o, "Use the ions actually present in these two reactants.") for o in others[:3]],
                    sub="net_ionic", tags=["reactions", "net_ionic"],
                    why=f"Strong electrolytes are written as ions; canceling the spectator ions ({s}) leaves {n}.")
    return classify(rng, [(m, s, f"The net ionic equation is {n}; the ions left unchanged are {s}.") for m, _, n, s in MIXES],
                    "Which are the spectator ions when {x} are combined?", sub="net_ionic", tags=["reactions", "net_ionic"],
                    labels=["H⁺ and OH⁻", "Ag⁺ and Cl⁻"],
                    wrong_note="Spectator ions appear unchanged on both sides of the complete ionic equation.")


# (element, species, oxidation number, level)
OXNUM = [("S", "H₂SO₄", 6, 1), ("Mn", "KMnO₄", 7, 2), ("Cr", "K₂Cr₂O₇", 6, 2), ("N", "HNO₃", 5, 1), ("N", "NH₃", -3, 1),
         ("C", "CO₂", 4, 1), ("Cl", "HClO₄", 7, 2), ("S", "SO₂", 4, 1), ("O", "H₂O₂", -1, 2), ("Fe", "Fe₂O₃", 3, 1),
         ("P", "H₃PO₄", 5, 1), ("C", "CH₄", -4, 1), ("N", "NO₂", 4, 1), ("S", "H₂S", -2, 1), ("Cl", "NaClO", 1, 2),
         ("Mn", "MnO₂", 4, 1), ("Cr", "CrO₄²⁻", 6, 2), ("N", "N₂O", 1, 2), ("H", "NaH", -1, 2), ("S", "SO₄²⁻", 6, 2),
         ("N", "NO₃⁻", 5, 2), ("C", "CO", 2, 1), ("S", "S₂O₃²⁻", 2, 2), ("Cl", "ClO₃⁻", 5, 2), ("N", "NH₄⁺", -3, 2)]
# (equation, oxidized, reduced, product of oxidation, product of reduction)
REDOX = [("Zn(s) + Cu²⁺(aq) → Zn²⁺(aq) + Cu(s)", "Zn", "Cu²⁺", "Zn²⁺", "Cu"),
         ("2Na(s) + Cl₂(g) → 2NaCl(s)", "Na", "Cl₂", "Na⁺", "Cl⁻"),
         ("Fe(s) + 2H⁺(aq) → Fe²⁺(aq) + H₂(g)", "Fe", "H⁺", "Fe²⁺", "H₂"),
         ("Cu(s) + 2Ag⁺(aq) → Cu²⁺(aq) + 2Ag(s)", "Cu", "Ag⁺", "Cu²⁺", "Ag"),
         ("Cl₂(g) + 2Br⁻(aq) → 2Cl⁻(aq) + Br₂(l)", "Br⁻", "Cl₂", "Br₂", "Cl⁻"),
         ("2Al(s) + 3Cu²⁺(aq) → 2Al³⁺(aq) + 3Cu(s)", "Al", "Cu²⁺", "Al³⁺", "Cu"),
         ("Mg(s) + 2H⁺(aq) → Mg²⁺(aq) + H₂(g)", "Mg", "H⁺", "Mg²⁺", "H₂"),
         ("2Fe³⁺(aq) + Sn²⁺(aq) → 2Fe²⁺(aq) + Sn⁴⁺(aq)", "Sn²⁺", "Fe³⁺", "Sn⁴⁺", "Fe²⁺"),
         ("Zn(s) + 2Ag⁺(aq) → Zn²⁺(aq) + 2Ag(s)", "Zn", "Ag⁺", "Zn²⁺", "Ag"),
         ("Br₂(l) + 2I⁻(aq) → 2Br⁻(aq) + I₂(s)", "I⁻", "Br₂", "I₂", "Br⁻")]


def _ox(v):
    return "0" if v == 0 else f"{v:+d}".replace("-", "−")


def rx_redox(rng, d):
    """Oxidation numbers and redox roles."""
    if d != "hard":
        el, sp, v, _ = rng.choice([o for o in OXNUM if o[3] == (1 if d == "easy" else 2)])
        wrong = [w for w in (v + 2, v - 2, -v, v + 1, v - 1) if w != v]
        return text(rng, f"What is the oxidation number of {el} in {sp}?", _ox(v),
                    [(_ox(w), "Assign O as −2 and H as +1 (with the usual exceptions), then make the total match the charge.") for w in wrong],
                    sub="oxidation_numbers", tags=["reactions", "redox"],
                    why=f"The oxidation numbers must add up to the overall charge of {sp}, which makes {el} {_ox(v)}.")
    eq, ox, red, pox, pred = rng.choice(REDOX)
    ask, right, why = rng.choice([
        ("is oxidized", ox, f"{ox} loses electrons, becoming {pox}."),
        ("is reduced", red, f"{red} gains electrons, becoming {pred}."),
        ("takes electrons from the other reactant", red, f"{red} becomes {pred}, so it takes electrons from {ox}: it is reduced."),
        ("gives electrons to the other reactant", ox, f"{ox} becomes {pox}, so it gives electrons to {red}: it is oxidized.")])
    # The terms oxidizing agent and reducing agent are excluded from the exam (course description, 4.7.A.3).
    return text(rng, f"In the reaction {eq}, which species {ask}?", right,
                [(s, "Oxidation is loss of electrons, and reduction is gain. Compare each reactant with what it becomes.")
                 for s in (ox, red, pox, pred) if s != right],
                sub="redox_roles", tags=["reactions", "redox"], why=why)


# --------------------------------------------------------------------------- Unit 5: Kinetics

_ORDER = ["Zero order", "First order", "Second order"]


def _law(a, b):
    part = lambda s, n: "" if n == 0 else f"[{s}]" + ("²" if n == 2 else "")
    return "rate = k" + part("A", a) + part("B", b)


def ki_order(rng, d):
    """Rate laws from initial-rate data."""
    a, b = rng.choice([(1, 0), (2, 0), (1, 1), (2, 1), (1, 2), (0, 1), (0, 2), (2, 2)])
    r0 = rng.choice([0.002, 0.004, 0.005, 0.01, 0.03])
    stim = table("Initial rates for the reaction A + B → products",
                 ["Experiment", "[A] (M)", "[B] (M)", "Initial rate (M/s)"],
                 [["1", "0.10", "0.10", dec(r0, 4)], ["2", "0.20", "0.10", dec(r0 * 2 ** a, 4)],
                  ["3", "0.10", "0.20", dec(r0 * 2 ** b, 4)]])
    if d == "easy":
        which, n, exps = rng.choice([("A", a, "1 and 2"), ("B", b, "1 and 3")])
        return text(rng, f"Based on the data in the table, what is the order of the reaction with respect to {which}?",
                    _ORDER[n], [(o, "See how the rate changes when only this reactant's concentration doubles.") for o in _ORDER + ["Third order"] if o != _ORDER[n]],
                    stim=stim, sub="rate_law", tags=["kinetics", "rate_law"],
                    why=f"Between experiments {exps}, [{which}] doubles and the rate is multiplied by {2 ** n}, so the "
                        f"reaction is {_ORDER[n].lower()} in {which}.")
    if d == "medium":
        wrong = [_law(x, y) for x, y in ((b, a), (1, 1), (2, 1), (1, 2), (1, 0), (0, 1), (2, 2)) if (x, y) != (a, b)]
        return text(rng, "Based on the data in the table, what is the rate law for the reaction?", _law(a, b),
                    [(w, "Find each order separately from the pair of experiments in which only that concentration changes.") for w in wrong[:4]],
                    stim=stim, sub="rate_law", tags=["kinetics", "rate_law"],
                    why=f"Doubling [A] multiplies the rate by {2 ** a}; doubling [B] multiplies it by {2 ** b}. So {_law(a, b)}.")
    rate = r0 * 3 ** a * 2 ** b
    return q(rng, "Based on the data in the table, what is the initial rate when [A] = 0.30 M and [B] = 0.20 M?",
             rate, "M/s",
             [(r0 * 3 * 2 if (a, b) != (1, 1) else r0 * 9, "Apply each reactant's order, found from the data."),
              (r0 * 3 ** a, "Include the effect of doubling [B]." if b else "Check the effect of tripling [A]."), (r0 * 2 ** a * 2 ** b, "[A] is tripled, not doubled, compared with experiment 1.")],
             stim=stim, sub="rate_law", tags=["kinetics", "rate_law"],
             why=f"The rate law is {_law(a, b)}. Compared with experiment 1, [A] is ×3 and [B] is ×2, so the rate is "
                 f"{dec(r0, 4)} × {3 ** a} × {2 ** b} = {dec(rate, 4)} M/s.")


def ki_half_life(rng, d):
    """First-order decay and recognizing reaction order."""
    half, n = rng.choice([5, 8, 10, 12, 20, 30]), rng.randint(2, 4)
    m0 = rng.choice([80, 160, 240, 400, 64])
    unit = rng.choice(["min", "s", "days", "h"])
    if d == "easy":
        return q(rng, f"A first-order reactant has a half-life of {half} {unit}. If {m0} g is present initially, how "
                      f"much remains after {half * n} {unit}?", m0 / 2 ** n, "g",
                 [(m0 / n, "Halve the amount once for each half-life."), (m0 / 2, "More than one half-life has passed."),
                  (m0 / 2 ** (n + 1), "Count the number of half-lives: elapsed time ÷ half-life.")],
                 sub="half_life", tags=["kinetics", "half_life"],
                 why=f"{half * n} {unit} is {n} half-lives, so {m0} × (½){sup(n)} = {dec(m0 / 2 ** n)} g remains.")
    if d == "medium":
        return q(rng, f"A first-order reactant has a half-life of {half} {unit}. How long does it take for its "
                      f"concentration to fall to 1/{2 ** n} of its initial value?", half * n, unit,
                 [(half * 2 ** n, "The number of half-lives is the power of 2, not the denominator itself."), (half, "That is the time to fall to one-half."),
                  (half * (n + 1), "1/2ⁿ remains after n half-lives.")],
                 sub="half_life", tags=["kinetics", "half_life"],
                 why=f"1/{2 ** n} = (½){sup(n)}, which takes {n} half-lives: {n} × {half} = {half * n} {unit}.")
    return classify(rng, [("a plot of ln[A] versus time is a straight line", "First order", "The integrated first-order rate law is ln[A] = −kt + ln[A]₀."),
                          ("a plot of 1/[A] versus time is a straight line", "Second order", "The integrated second-order rate law is 1/[A] = kt + 1/[A]₀."),
                          ("a plot of [A] versus time is a straight line", "Zero order", "The integrated zero-order rate law is [A] = −kt + [A]₀."),
                          ("the half-life stays the same as the reaction proceeds", "First order", "Only first-order reactions have a half-life independent of concentration."),
                          ("doubling [A] quadruples the rate", "Second order", "rate = k[A]², so doubling [A] multiplies the rate by 4."),
                          ("doubling [A] leaves the rate unchanged", "Zero order", "rate = k, independent of [A]."),
                          ("doubling [A] doubles the rate", "First order", "rate = k[A], so the rate is proportional to [A]."),
                          ("the rate constant has units of s⁻¹", "First order", "For rate = k[A], k = rate/[A] has units of (M/s)/M = s⁻¹."),
                          ("the rate constant has units of M⁻¹s⁻¹", "Second order", "For rate = k[A]², k has units of (M/s)/M² = M⁻¹s⁻¹.")],
                    "For the reaction A → products, {x}. What is the order of the reaction in A?", sub="reaction_order",
                    tags=["kinetics", "order"], labels=["Third order"],
                    wrong_note="Match the evidence to the rate law: zero, first and second order each have a distinctive signature.")


def ki_energy(rng, d):
    """Reading a reaction energy profile."""
    er, ep = rng.choice([20, 40, 50, 60, 80]), rng.choice([10, 30, 70, 90, 110])
    ets = max(er, ep) + rng.choice([30, 40, 60, 80])
    stim = table("Energies along a reaction pathway", ["Point", "Potential energy (kJ/mol)"],
                 [["Reactants", str(er)], ["Transition state", str(ets)], ["Products", str(ep)]])
    if d == "easy":
        return q(rng, "Based on the table, what is the enthalpy change, ΔH, for the reaction?", ep - er, "kJ/mol",
                 [(er - ep, "ΔH is products minus reactants."), (ets - er, "That is the activation energy."),
                  (ets - ep, "That is the activation energy of the reverse reaction.")],
                 stim=stim, sub="energy_profile", tags=["kinetics", "energy_profile"], qtype="data_interpretation",
                 why=f"ΔH = E(products) − E(reactants) = {ep} − {er} = {ep - er} kJ/mol.".replace("-", "−"))
    if d == "medium":
        return q(rng, "Based on the table, what is the activation energy of the forward reaction?", ets - er, "kJ/mol",
                 [(ets, "Measure from the reactants, not from zero."), (ets - ep, "That is the activation energy of the reverse reaction."),
                  (abs(ep - er), "That is the size of ΔH.")],
                 stim=stim, sub="energy_profile", tags=["kinetics", "activation_energy"], qtype="data_interpretation",
                 why=f"Eₐ = E(transition state) − E(reactants) = {ets} − {er} = {ets - er} kJ/mol.")
    return q(rng, "Based on the table, what is the activation energy of the reverse reaction?", ets - ep, "kJ/mol",
             [(ets - er, "That is the activation energy of the forward reaction."), (ets, "Measure from the products, not from zero."),
              (abs(ep - er), "That is the size of ΔH.")],
             stim=stim, sub="energy_profile", tags=["kinetics", "activation_energy"], qtype="data_interpretation",
             why=f"The reverse reaction starts from the products: Eₐ(reverse) = {ets} − {ep} = {ets - ep} kJ/mol.")


RATES = [("N₂ + 3H₂ → 2NH₃", [("N₂", 1, "consumed"), ("H₂", 3, "consumed"), ("NH₃", 2, "formed")]),
         ("2N₂O₅ → 4NO₂ + O₂", [("N₂O₅", 2, "consumed"), ("NO₂", 4, "formed"), ("O₂", 1, "formed")]),
         ("2H₂O₂ → 2H₂O + O₂", [("H₂O₂", 2, "consumed"), ("O₂", 1, "formed")]),
         ("4NH₃ + 5O₂ → 4NO + 6H₂O", [("NH₃", 4, "consumed"), ("O₂", 5, "consumed"), ("NO", 4, "formed"), ("H₂O", 6, "formed")]),
         ("2SO₂ + O₂ → 2SO₃", [("SO₂", 2, "consumed"), ("O₂", 1, "consumed"), ("SO₃", 2, "formed")]),
         ("2NO + O₂ → 2NO₂", [("NO", 2, "consumed"), ("O₂", 1, "consumed"), ("NO₂", 2, "formed")]),
         ("H₂ + I₂ → 2HI", [("H₂", 1, "consumed"), ("HI", 2, "formed")])]


def ki_rates(rng, d):
    """Relative rates from stoichiometry."""
    big = lambda r: max(c for _, c, _ in r[1]) > 3
    eq, species = rng.choice([r for r in RATES if (d == "hard") == big(r)] if d != "medium" else RATES)
    (x, cx, wx), (y, cy, wy) = rng.sample(species, 2)
    base = rng.choice([0.01, 0.02, 0.05, 0.1, 0.004])
    return q(rng, f"For the reaction {eq}, {x} is {wx} at a rate of {dec(base * cx, 4)} M/s. At what rate is {y} "
                  f"{wy}?", base * cy, "M/s",
             [(base * cx, "The rates differ when the coefficients differ.") if cx != cy else (base * cx * 2, "Equal coefficients mean equal rates."),
              (base * cx * cx / cy, "Multiply by the coefficient of the species asked for, over the coefficient of the one given."),
              (base, "That is the rate per unit coefficient; multiply by the coefficient.")],
             sub="relative_rates", tags=["kinetics", "rates"],
             why=f"Rates are in the ratio of the coefficients: {dec(base * cx, 4)} × {cy}/{cx} = {dec(base * cy, 4)} M/s.")


_KI_CONCEPTS = {
    "easy": [
        Item("Why does raising the temperature increase the rate of most reactions?",
             "A larger fraction of collisions has enough energy to overcome the activation energy",
             [("The activation energy becomes smaller", "Temperature does not change the activation energy."),
              ("The reactant concentrations increase", "Concentrations are unchanged by heating a closed system."),
              ("The enthalpy change becomes more negative", "ΔH does not control the rate.")],
             "At higher temperature more molecules have energy of at least Eₐ, and collisions are more frequent."),
        Item("How does a catalyst increase the rate of a reaction?",
             "It provides an alternative pathway with a lower activation energy",
             [("It increases the energy of the reactant molecules", "A catalyst does not add energy."),
              ("It makes the reaction more exothermic", "ΔH is unchanged by a catalyst."),
              ("It shifts the equilibrium toward the products", "A catalyst speeds both directions equally.")],
             "A catalyst changes the mechanism to one with a lower energy barrier and is not consumed."),
        Item("In a multistep mechanism, which step determines the overall rate of the reaction?",
             "The slowest step", [("The fastest step", "The slow step is the bottleneck."),
                                  ("The first step, always", "The slow step need not be first."),
                                  ("The last step, always", "The slow step need not be last.")],
             "The overall reaction can go no faster than its slowest (rate-determining) step."),
        Item("Why does powdered zinc react faster with acid than a solid lump of the same mass?",
             "The powder has more surface area, so collisions with the acid are more frequent",
             [("The powder has a lower activation energy", "The reaction pathway is the same."),
              ("The powder contains more zinc atoms", "The mass, and so the number of atoms, is the same."),
              ("The powder is at a higher temperature", "Nothing has changed the temperature.")],
             "Only atoms at the surface can collide with the acid; more surface means more effective collisions per second."),
    ],
    "medium": [
        Item("A mechanism has two steps. Step 1 (slow): NO₂ + NO₂ → NO₃ + NO. Step 2 (fast): NO₃ + CO → NO₂ + CO₂. "
             "What rate law does this mechanism predict?", "rate = k[NO₂]²",
             [("rate = k[NO₂][CO]", "CO appears only after the slow step, so it is not in the rate law."),
              ("rate = k[NO₃][CO]", "NO₃ is an intermediate and that step is fast."),
              ("rate = k[NO₂]", "Two NO₂ molecules collide in the slow step.")],
             "The rate law follows the molecularity of the slow step: two NO₂ molecules."),
        Item("A mechanism has two steps. Step 1: NO₂ + NO₂ → NO₃ + NO. Step 2: NO₃ + CO → NO₂ + CO₂. Which "
             "species is an intermediate?", "NO₃",
             [("NO₂", "NO₂ is a reactant in the overall equation."), ("CO", "CO is a reactant."), ("NO", "NO is a product.")],
             "NO₃ is produced in step 1 and consumed in step 2, so it does not appear in the overall equation."),
        Item("A mechanism is: Step 1: Cl + O₃ → ClO + O₂. Step 2: ClO + O → Cl + O₂. What is the role of Cl?",
             "It is a catalyst", [("It is an intermediate", "An intermediate is formed first and then consumed; Cl is consumed first and regenerated."),
                                  ("It is a product", "It does not appear in the overall equation."),
                                  ("It is the rate-determining step", "A species is not a step.")],
             "Cl is consumed in step 1 and regenerated in step 2, so it speeds the reaction without being used up."),
        Item("Not every collision between reactant molecules leads to products. Besides sufficient energy, what "
             "else is required?", "The molecules must collide with a suitable orientation",
             [("The molecules must have the same mass", "Mass is not a requirement."),
              ("The collision must occur at the container wall", "Reactions happen wherever suitable collisions occur."),
              ("A catalyst must always be present", "Many reactions proceed without a catalyst.")],
             "Effective collisions need both enough energy and the right orientation for bonds to rearrange."),
    ],
    "hard": [
        Item("A mechanism is: Step 1 (fast equilibrium): 2NO ⇌ N₂O₂. Step 2 (slow): N₂O₂ + O₂ → 2NO₂. What rate "
             "law does it predict?", "rate = k[NO]²[O₂]",
             [("rate = k[N₂O₂][O₂]", "N₂O₂ is an intermediate; express it using the fast equilibrium."),
              ("rate = k[NO][O₂]", "[N₂O₂] is proportional to [NO]², not [NO]."),
              ("rate = k[NO]²", "O₂ takes part in the slow step.")],
             "The slow step gives rate = k₂[N₂O₂][O₂], and the fast equilibrium gives [N₂O₂] = K[NO]²."),
        Item("A catalyst is added to a reaction at equilibrium. Which quantity changes?",
             "The activation energies of both the forward and reverse reactions",
             [("The equilibrium constant", "K depends only on temperature."),
              ("The enthalpy change of the reaction", "ΔH is fixed by the reactants and products."),
              ("The equilibrium concentrations", "Both rates increase equally, so the position does not shift.")],
             "A catalyst lowers the barrier in both directions by the same amount."),
        Item("The rate constant of a reaction doubles when the temperature rises from 300 K to 310 K. What does "
             "this show about the rate constant?", "It depends on temperature, increasing as temperature rises",
             [("It depends on the reactant concentrations", "k is independent of concentration."),
              ("It is the same at every temperature", "The data show otherwise."),
              ("It equals the equilibrium constant", "They are different quantities.")],
             "The rate constant increases with temperature because more collisions exceed the activation energy."),
        Item("For the elementary step A + B → C, what is the rate law?", "rate = k[A][B]",
             [("rate = k[C]", "The rate of an elementary step depends on its reactants."),
              ("rate = k[A]²[B]²", "The orders equal the coefficients in an elementary step: one each."),
              ("It cannot be written without experimental data", "For an elementary step the rate law follows from its molecularity.")],
             "For an elementary step, the orders equal the number of each reactant particle colliding."),
    ],
}
ki_concepts = authored("ki_concepts", "collision_theory", _KI_CONCEPTS, tags=["kinetics", "concept"])


# --------------------------------------------------------------------------- Unit 6: Thermochemistry

METALS = [("lead", 0.13), ("silver", 0.24), ("copper", 0.39), ("iron", 0.45), ("aluminum", 0.90)]
WATER_C = "The specific heat of water is 4.2 J/(g·°C)."


def th_heat(rng, d):
    """Heat, specific heat and calorimetry."""
    if d == "easy":
        mass, dt = rng.choice([50, 100, 200, 250, 500]), rng.choice([5, 10, 20, 25, 40])
        return q(rng, f"How much heat is needed to raise the temperature of {mass} g of water by {dt}°C? {WATER_C}",
                 mass * 4.2 * dt, "J",
                 [(mass * dt, "Multiply by the specific heat as well."), (mass * 4.2, "Multiply by the temperature change as well."),
                  (4.2 * dt, "Multiply by the mass as well.")],
                 sub="specific_heat", tags=["thermochemistry", "heat"],
                 why=f"q = mcΔT = ({mass})(4.2)({dt}) = {dec(mass * 4.2 * dt)} J.")
    if d == "medium":
        metal, c = rng.choice(METALS)
        mass, dt = rng.choice([50, 100, 200]), rng.choice([10, 20, 50])
        heat = round(mass * c * dt, 1)
        others = [x for _, x in METALS if x != c]
        return q(rng, f"A {mass} g sample of a metal absorbs {dec(heat)} J of heat, and its temperature rises by "
                      f"{dt}°C. What is the specific heat of the metal?", c, "J/(g·°C)",
                 [(o, "c = q/(mΔT).") for o in rng.sample(others, 3)],
                 sub="specific_heat", tags=["thermochemistry", "heat"],
                 why=f"c = q/(mΔT) = {dec(heat)}/(({mass})({dt})) = {c} J/(g·°C), which matches {metal}.")
    mass, dt, n = rng.choice([100, 200, 50]), rng.choice([2, 4, 5, 8, 10]), rng.choice([0.01, 0.02, 0.05, 0.1])
    up = rng.random() < 0.6
    dh = round(mass * 4.2 * dt / 1000 / n, 1) * (-1 if up else 1)
    return q(rng, f"When {n} mol of a salt dissolves in {mass} g of water in a calorimeter, the temperature of the "
                  f"water {'rises' if up else 'falls'} by {dt}°C. What is the enthalpy of solution of the salt? "
                  f"{WATER_C} Assume no heat is lost.", dh, "kJ/mol",
             [(-dh, "A temperature rise means the process released heat (ΔH < 0); a fall means it absorbed heat."),
              (round(dh * n, 2), "Divide the heat by the number of moles."), (dh * 1000, "Convert joules to kilojoules.")],
             sub="calorimetry", tags=["thermochemistry", "calorimetry"],
             why=f"q(water) = ({mass})(4.2)({dt}) = {dec(mass * 4.2 * dt)} J = {dec(mass * 4.2 * dt / 1000, 3)} kJ. Per mole: "
                 f"{dec(mass * 4.2 * dt / 1000, 3)}/{n} = {dec(abs(dh))} kJ/mol, {'released, so ΔH is negative' if up else 'absorbed, so ΔH is positive'}.")


def th_hess(rng, d):
    """Hess's law."""
    x, y = rng.choice([-1, 1]) * rng.randint(4, 40) * 10, rng.choice([-1, 1]) * rng.randint(4, 40) * 10
    fx = lambda v: f"{v:+d} kJ".replace("-", "−")
    if d == "easy":
        if rng.random() < 0.5:
            return q(rng, f"For the reaction A → B, ΔH = {fx(x)}. What is ΔH for the reaction B → A?", -x, "kJ",
                     [(x, "Reversing a reaction reverses the sign of ΔH."), (-x / 2, "Only the sign changes."), (-2 * x, "Only the sign changes.")],
                     sub="hess_law", tags=["thermochemistry", "hess"],
                     why=f"Reversing a reaction changes the sign of ΔH: {fx(-x)}.")
        k = rng.choice([2, 3])
        return q(rng, f"For the reaction A → B, ΔH = {fx(x)}. What is ΔH for the reaction {k}A → {k}B?", k * x, "kJ",
                 [(x, "ΔH scales with the amounts that react."), (-k * x, "The direction has not changed, so the sign stays the same."),
                  (x / k, "Multiply, do not divide.")],
                 sub="hess_law", tags=["thermochemistry", "hess"],
                 why=f"Multiplying the equation by {k} multiplies ΔH by {k}: {fx(k * x)}.")
    if d == "medium":
        return q(rng, f"Given: A → B, ΔH = {fx(x)}, and B → C, ΔH = {fx(y)}. What is ΔH for the reaction A → C?",
                 x + y, "kJ",
                 [(x - y, "The two steps add directly."), (y - x, "The two steps add directly."), (-(x + y), "Neither step was reversed.")],
                 sub="hess_law", tags=["thermochemistry", "hess"],
                 why=f"Adding the two steps gives A → C, so ΔH = {fx(x)} + ({fx(y)}) = {fx(x + y)}.")
    return q(rng, f"Given: A → B, ΔH = {fx(x)}, and C → B, ΔH = {fx(y)}. What is ΔH for the reaction A → C?",
             x - y, "kJ",
             [(x + y, "The second reaction must be reversed, which changes the sign of its ΔH."), (y - x, "Keep the first reaction as written and reverse the second."),
              (-(x + y), "Only the second reaction is reversed.")],
             sub="hess_law", tags=["thermochemistry", "hess"],
             why=f"Reverse the second reaction (B → C, ΔH = {fx(-y)}) and add it to the first: {fx(x)} + ({fx(-y)}) = {fx(x - y)}.")


HF = {"CO₂(g)": -394, "H₂O(l)": -286, "CH₄(g)": -75, "C₂H₆(g)": -85, "C₃H₈(g)": -104, "CO(g)": -111, "NH₃(g)": -46,
      "NO(g)": 90, "NO₂(g)": 33, "SO₂(g)": -297, "SO₃(g)": -396, "C₂H₄(g)": 52, "H₂O(g)": -242, "CaO(s)": -635,
      "CaCO₃(s)": -1207}
# (equation, reactants {compound: coefficient}, products, level); elements in their standard states are omitted
FORMATION = [("C₂H₄(g) + H₂(g) → C₂H₆(g)", {"C₂H₄(g)": 1}, {"C₂H₆(g)": 1}, 1),
             ("CaCO₃(s) → CaO(s) + CO₂(g)", {"CaCO₃(s)": 1}, {"CaO(s)": 1, "CO₂(g)": 1}, 1),
             ("CO(g) + H₂O(g) → CO₂(g) + H₂(g)", {"CO(g)": 1, "H₂O(g)": 1}, {"CO₂(g)": 1}, 1),
             ("SO₂(g) + NO₂(g) → SO₃(g) + NO(g)", {"SO₂(g)": 1, "NO₂(g)": 1}, {"SO₃(g)": 1, "NO(g)": 1}, 1),
             ("CH₄(g) + 2O₂(g) → CO₂(g) + 2H₂O(l)", {"CH₄(g)": 1}, {"CO₂(g)": 1, "H₂O(l)": 2}, 2),
             ("2CO(g) + O₂(g) → 2CO₂(g)", {"CO(g)": 2}, {"CO₂(g)": 2}, 2),
             ("2NO(g) + O₂(g) → 2NO₂(g)", {"NO(g)": 2}, {"NO₂(g)": 2}, 2),
             ("2SO₂(g) + O₂(g) → 2SO₃(g)", {"SO₂(g)": 2}, {"SO₃(g)": 2}, 2),
             ("N₂(g) + 3H₂(g) → 2NH₃(g)", {}, {"NH₃(g)": 2}, 2),
             ("C₃H₈(g) + 5O₂(g) → 3CO₂(g) + 4H₂O(l)", {"C₃H₈(g)": 1}, {"CO₂(g)": 3, "H₂O(l)": 4}, 3),
             ("C₂H₄(g) + 3O₂(g) → 2CO₂(g) + 2H₂O(l)", {"C₂H₄(g)": 1}, {"CO₂(g)": 2, "H₂O(l)": 2}, 3),
             ("2C₂H₆(g) + 7O₂(g) → 4CO₂(g) + 6H₂O(l)", {"C₂H₆(g)": 2}, {"CO₂(g)": 4, "H₂O(l)": 6}, 3),
             ("4NH₃(g) + 5O₂(g) → 4NO(g) + 6H₂O(g)", {"NH₃(g)": 4}, {"NO(g)": 4, "H₂O(g)": 6}, 3)]


def th_formation(rng, d):
    """Enthalpy of reaction from enthalpies of formation."""
    eq, reacts, prods, _ = rng.choice([f for f in FORMATION if f[3] == {"easy": 1, "medium": 2, "hard": 3}[d]])
    stim = table("Standard enthalpies of formation", ["Substance", "ΔH°f (kJ/mol)"],
                 [[s, str(HF[s]).replace("-", "−")] for s in list(reacts) + list(prods)])
    sp, sr = sum(HF[s] * c for s, c in prods.items()), sum(HF[s] * c for s, c in reacts.items())
    plain = sum(HF[s] for s in prods) - sum(HF[s] for s in reacts)
    return q(rng, f"Using the table, what is ΔH° for the reaction {eq}? (ΔH°f of an element in its standard state "
                  f"is zero.)", sp - sr, "kJ",
             [(sr - sp, "ΔH° = Σ(products) − Σ(reactants), not the reverse."),
              (plain if plain != sp - sr else sp + sr, "Multiply each ΔH°f by its coefficient." if plain != sp - sr else "Subtract the reactants' total from the products' total."),
              (sp + sr if plain != sp - sr else sp, "Subtract the reactants' total from the products' total.")],
             stim=stim, sub="enthalpy_of_formation", tags=["thermochemistry", "formation"], qtype="data_interpretation",
             why=f"ΔH° = Σ nΔH°f(products) − Σ nΔH°f(reactants) = ({sp}) − ({sr}) = {sp - sr} kJ.".replace("-", "−"))


BOND = {"H–H": 436, "Cl–Cl": 243, "H–Cl": 432, "F–F": 155, "H–F": 567, "Br–Br": 193, "H–Br": 366, "I–I": 151,
        "H–I": 299, "N≡N": 945, "N–H": 391, "O=O": 498, "O–H": 463, "C–H": 413, "C=O": 799, "C=C": 614, "C–C": 348,
        "C–Cl": 339}
# (equation, bonds broken, bonds formed, level)
BOND_RX = [("H₂(g) + Cl₂(g) → 2HCl(g)", {"H–H": 1, "Cl–Cl": 1}, {"H–Cl": 2}, 1),
           ("H₂(g) + F₂(g) → 2HF(g)", {"H–H": 1, "F–F": 1}, {"H–F": 2}, 1),
           ("H₂(g) + Br₂(g) → 2HBr(g)", {"H–H": 1, "Br–Br": 1}, {"H–Br": 2}, 1),
           ("H₂(g) + I₂(g) → 2HI(g)", {"H–H": 1, "I–I": 1}, {"H–I": 2}, 1),
           ("N₂(g) + 3H₂(g) → 2NH₃(g)", {"N≡N": 1, "H–H": 3}, {"N–H": 6}, 2),
           ("2H₂(g) + O₂(g) → 2H₂O(g)", {"H–H": 2, "O=O": 1}, {"O–H": 4}, 2),
           ("C₂H₄(g) + H₂(g) → C₂H₆(g)", {"C=C": 1, "H–H": 1}, {"C–C": 1, "C–H": 2}, 2),
           ("CH₄(g) + Cl₂(g) → CH₃Cl(g) + HCl(g)", {"C–H": 1, "Cl–Cl": 1}, {"C–Cl": 1, "H–Cl": 1}, 2),
           ("CH₄(g) + 2O₂(g) → CO₂(g) + 2H₂O(g)", {"C–H": 4, "O=O": 2}, {"C=O": 2, "O–H": 4}, 3),
           ("2HCl(g) → H₂(g) + Cl₂(g)", {"H–Cl": 2}, {"H–H": 1, "Cl–Cl": 1}, 3),
           ("2NH₃(g) → N₂(g) + 3H₂(g)", {"N–H": 6}, {"N≡N": 1, "H–H": 3}, 3),
           ("2H₂O(g) → 2H₂(g) + O₂(g)", {"O–H": 4}, {"H–H": 2, "O=O": 1}, 3)]


def th_bond(rng, d):
    """Enthalpy of reaction from bond enthalpies."""
    eq, broken, formed, _ = rng.choice([b for b in BOND_RX if b[3] == {"easy": 1, "medium": 2, "hard": 3}[d]])
    stim = table("Average bond enthalpies", ["Bond", "Enthalpy (kJ/mol)"],
                 [[b, str(BOND[b])] for b in list(broken) + list(formed)])
    eb, ef = sum(BOND[b] * n for b, n in broken.items()), sum(BOND[b] * n for b, n in formed.items())
    listing = lambda dct: ", ".join(f"{n} {b}" for b, n in dct.items())
    plain = sum(BOND[b] for b in broken) - sum(BOND[b] for b in formed)
    return q(rng, f"Using the table, estimate ΔH for the reaction {eq}. (Bonds broken: {listing(broken)}. Bonds "
                  f"formed: {listing(formed)}.)", eb - ef, "kJ",
             [(ef - eb, "ΔH = energy absorbed breaking bonds − energy released forming bonds."),
              (plain if plain != eb - ef else eb + ef, "Count every bond: multiply each enthalpy by the number of bonds."),
              (eb + ef if plain != eb - ef else eb, "Forming bonds releases energy, so subtract it.")],
             stim=stim, sub="bond_enthalpy", tags=["thermochemistry", "bond_enthalpy"], qtype="data_interpretation",
             why=f"Bonds broken: {eb} kJ. Bonds formed: {ef} kJ. ΔH ≈ {eb} − {ef} = {eb - ef} kJ.".replace("-", "−"))


_TH_CONCEPTS = {
    "easy": [
        Item("A reaction in a beaker makes the beaker feel cold. Which statement is correct?",
             "The reaction is endothermic and absorbs heat from the surroundings",
             [("The reaction is exothermic and releases heat", "Releasing heat would warm the beaker."),
              ("The reaction is endothermic and releases heat", "Endothermic processes absorb heat."),
              ("No energy is transferred", "The temperature change shows that energy is transferred.")],
             "An endothermic process takes in heat, cooling the surroundings."),
        Item("What is the sign of ΔH for an exothermic reaction, and how do the products' and reactants' "
             "enthalpies compare?", "ΔH is negative; the products have lower enthalpy",
             [("ΔH is positive; the products have higher enthalpy", "That describes an endothermic reaction."),
              ("ΔH is negative; the products have higher enthalpy", "Releasing energy leaves the products lower in enthalpy."),
              ("ΔH is zero", "Energy is released, so ΔH is not zero.")],
             "Energy leaves the system, so the products are lower in enthalpy and ΔH < 0."),
        Item("Equal masses of water and iron, both at 20°C, absorb the same amount of heat. Which ends up "
             "hotter, and why?", "The iron, because its specific heat is lower",
             [("The water, because its specific heat is higher", "A higher specific heat means a smaller temperature rise."),
              ("They reach the same temperature", "Different specific heats give different temperature changes."),
              ("The iron, because it is denser", "Density is not the cause.")],
             "ΔT = q/(mc): the lower the specific heat, the larger the temperature change."),
        Item("When two objects at different temperatures are placed in contact, in which direction does heat "
             "flow?", "From the hotter object to the cooler one until they reach the same temperature",
             [("From the cooler object to the hotter one", "Heat flows spontaneously from hot to cold."),
              ("From the larger object to the smaller one", "Temperature, not size, sets the direction."),
              ("No heat flows unless they are the same material", "Heat flows between any objects at different temperatures.")],
             "Energy transfers as heat from the hotter body to the cooler one until thermal equilibrium."),
    ],
    "medium": [
        Item("Ice at 0°C is heated at a steady rate until it has all melted. What happens to its temperature "
             "during melting, and where does the energy go?",
             "The temperature stays at 0°C; the energy overcomes attractions between molecules",
             [("The temperature rises steadily; the energy speeds up the molecules", "During a phase change the temperature does not rise."),
              ("The temperature stays at 0°C; the energy breaks covalent bonds", "Melting does not break the O–H bonds within molecules."),
              ("The temperature falls; the energy is released", "Melting absorbs energy.")],
             "During melting, added energy increases potential energy by separating molecules; kinetic energy and temperature stay constant."),
        Item("In a coffee-cup calorimeter, a reaction raises the temperature of the solution. How are the heat "
             "of the reaction and the heat gained by the solution related?",
             "They are equal in magnitude and opposite in sign",
             [("They are equal in magnitude and sign", "Heat lost by one is gained by the other."),
              ("The reaction's heat is always larger", "With no losses, they are equal in size."),
              ("They are unrelated", "Energy conservation links them.")],
             "Energy is conserved: q(reaction) = −q(solution)."),
        Item("A hot piece of metal is dropped into cool water in an insulated cup. Which statement about the "
             "final state is correct?", "The metal and the water are at the same temperature",
             [("The metal is still hotter than the water", "Heat flows until the temperatures are equal."),
              ("The metal and water have the same amount of thermal energy", "Equal temperature does not mean equal energy."),
              ("The water has lost energy", "The cooler water gains energy.")],
             "Heat flows from the metal to the water until they reach thermal equilibrium."),
        Item("Breaking chemical bonds and forming chemical bonds differ in what way?",
             "Breaking bonds absorbs energy; forming bonds releases energy",
             [("Breaking bonds releases energy; forming bonds absorbs energy", "Energy must be supplied to pull bonded atoms apart."),
              ("Both release energy", "Bond breaking always requires energy."),
              ("Both absorb energy", "Bond formation always releases energy.")],
             "A reaction is exothermic overall when more energy is released forming bonds than is absorbed breaking them."),
    ],
    "hard": [
        Item("The heat of vaporization of water is much larger than its heat of fusion. What explains this?",
             "Vaporization separates the molecules almost completely, while melting only loosens them",
             [("Vaporization breaks the O–H covalent bonds", "The molecules stay intact in both changes."),
              ("Steam is hotter than liquid water at the boiling point", "At the boiling point both are at the same temperature."),
              ("Melting releases energy", "Melting absorbs energy.")],
             "Nearly all the intermolecular attractions must be overcome to form a gas, but only some to form a liquid."),
        Item("The same reactants can form the same products in one step or in several steps. What is true of ΔH for the overall change?",
             "It is the same, however many steps there are",
             [("It is larger when there are more steps", "The ΔH values of the steps add up to that of the single step."),
              ("It is smaller when the steps are faster", "How fast a reaction goes does not affect ΔH."),
              ("It is always negative for several steps", "ΔH can have either sign, whatever the number of steps.")],
             "ΔH for the overall change is the sum of the ΔH values of the steps (Hess's law), so the route makes no difference."),
        Item("A 10 g sample of metal A and a 10 g sample of metal B, both at 100°C, are placed in identical "
             "cups of cool water. The water with metal A ends up warmer. What can be concluded?",
             "Metal A has the higher specific heat",
             [("Metal B has the higher specific heat", "The metal that releases more heat per degree has the higher specific heat."),
              ("Metal A has the higher density", "Density is not determined by this experiment."),
              ("The metals have equal specific heats", "Then the water temperatures would match.")],
             "For equal masses and starting temperatures, the metal that delivers more heat has the larger specific heat."),
        Item("For a certain reaction, the energy needed to break the reactants' bonds is 900 kJ and the energy "
             "released forming the products' bonds is 1,200 kJ. What is ΔH, and is the reaction endothermic or "
             "exothermic?", "−300 kJ; exothermic",
             [("+300 kJ; endothermic", "More energy is released than absorbed."), ("−2,100 kJ; exothermic", "Subtract the energies, do not add them."),
              ("+2,100 kJ; endothermic", "Subtract the energy released from the energy absorbed.")],
             "ΔH = 900 − 1,200 = −300 kJ. More energy is released than absorbed, so the reaction is exothermic."),
    ],
}
th_concepts = authored("th_concepts", "energy_transfer", _TH_CONCEPTS, tags=["thermochemistry", "concept"])


# --------------------------------------------------------------------------- Unit 7: Equilibrium

# (reactants [(species, coefficient, phase)], products)
EQUILIBRIA = [([("N₂", 1, "g"), ("H₂", 3, "g")], [("NH₃", 2, "g")]),
              ([("SO₂", 2, "g"), ("O₂", 1, "g")], [("SO₃", 2, "g")]),
              ([("H₂", 1, "g"), ("I₂", 1, "g")], [("HI", 2, "g")]),
              ([("N₂O₄", 1, "g")], [("NO₂", 2, "g")]),
              ([("CaCO₃", 1, "s")], [("CaO", 1, "s"), ("CO₂", 1, "g")]),
              ([("NO", 2, "g"), ("O₂", 1, "g")], [("NO₂", 2, "g")]),
              ([("PCl₅", 1, "g")], [("PCl₃", 1, "g"), ("Cl₂", 1, "g")]),
              ([("CO", 1, "g"), ("H₂O", 1, "g")], [("CO₂", 1, "g"), ("H₂", 1, "g")]),
              ([("C", 1, "s"), ("CO₂", 1, "g")], [("CO", 2, "g")]),
              ([("NH₄Cl", 1, "s")], [("NH₃", 1, "g"), ("HCl", 1, "g")]),
              ([("C", 1, "s"), ("H₂O", 1, "g")], [("CO", 1, "g"), ("H₂", 1, "g")]),
              ([("CH₄", 1, "g"), ("H₂O", 1, "g")], [("CO", 1, "g"), ("H₂", 3, "g")])]


def _side(species, coefs=False):
    return " + ".join(f"{c if c > 1 else ''}{s}({p})" for s, c, p in species)


def _eqn(reacts, prods):
    return f"{_side(reacts)} ⇌ {_side(prods)}"


def _term(species, *, exps=True, solids=False, mult=False):
    out = ""
    for s, c, p in species:
        if p == "s" and not solids:
            continue
        out += (f"{c}" if mult and c > 1 else "") + f"[{s}]" + (sup(c) if exps and c > 1 else "")
    return out or "1"


def _kexpr(reacts, prods, **kw):
    top, bottom = _term(prods, **kw), _term(reacts, **kw)
    if bottom == "1":
        return top
    return f"{top} / {bottom if bottom.count('[') == 1 else '(' + bottom + ')'}"


def eq_expression(rng, d):
    """Writing and manipulating equilibrium constants."""
    if d == "easy":
        reacts, prods = rng.choice(EQUILIBRIA)
        right = _kexpr(reacts, prods)
        wrong = [(_kexpr(prods, reacts), "K has products over reactants."),
                 (_kexpr(reacts, prods, exps=False), "Each concentration is raised to the power of its coefficient."),
                 (_kexpr(reacts, prods, solids=True), "Pure solids are left out of the expression."),
                 (_kexpr(reacts, prods, exps=False, mult=True), "Coefficients become exponents, not multipliers."),
                 (_kexpr(prods, reacts, solids=True), "K has products over reactants, and pure solids are left out."),
                 (_term(prods) + _term(reacts), "Reactant concentrations belong in the denominator."),
                 (f"({_term(prods, exps=False).replace('][', '] + [')}) / ({_term(reacts, exps=False).replace('][', '] + [')})",
                  "Concentrations are multiplied, not added.")]
        seen = {right, "1"}
        wrong = [w for w in wrong if not (w[0] in seen or seen.add(w[0]))]
        return text(rng, f"What is the equilibrium-constant expression, K, for the reaction {_eqn(reacts, prods)}?",
                    right, wrong, sub="k_expression", tags=["equilibrium", "k_expression"],
                    why=f"Products over reactants, each raised to its coefficient, omitting pure solids: K = {right}.")
    k = rng.choice([4, 9, 16, 25, 0.25, 100, 0.04])
    if d == "medium":
        kind = rng.choice(["reverse", "double", "half"])
        val = {"reverse": 1 / k, "double": k * k, "half": k ** 0.5}[kind]
        new = {"reverse": "2B ⇌ A", "double": "2A ⇌ 4B", "half": "½A ⇌ B"}[kind]
        return q(rng, f"For the reaction A ⇌ 2B, K = {k}. What is K for the reaction {new} at the same temperature?",
                 val, "",
                 [(k, "Changing how the equation is written changes K."), (-k if kind == "reverse" else 2 * k if kind == "double" else k / 2, "K is inverted, squared or square-rooted, never negated or simply doubled or halved."),
                  ({"reverse": k * k, "double": 1 / k, "half": 1 / k}[kind], "Match the operation to the change: reversing inverts K; multiplying the equation by n raises K to the power n.")],
                 sub="k_manipulation", tags=["equilibrium", "k_manipulation"],
                 why={"reverse": f"Reversing the reaction inverts K: 1/{k} = {dec(val, 4)}.",
                      "double": f"Doubling the coefficients squares K: {k}² = {dec(val, 4)}.",
                      "half": f"Halving the coefficients takes the square root of K: √{k} = {dec(val, 4)}."}[kind])
    k1, k2 = rng.choice([2, 4, 5, 10, 0.5]), rng.choice([4, 5, 8, 20, 0.2])
    if rng.random() < 0.5:
        return q(rng, f"Given: A ⇌ B, K₁ = {k1}, and B ⇌ C, K₂ = {k2}. What is K for the reaction A ⇌ C?", k1 * k2, "",
                 [(k1 + k2, "When reactions are added, their K values are multiplied."), (k1 / k2, "Neither reaction is reversed."),
                  (k2 / k1, "Neither reaction is reversed.")],
                 sub="k_manipulation", tags=["equilibrium", "k_manipulation"],
                 why=f"Adding the reactions multiplies the constants: K = ({k1})({k2}) = {dec(k1 * k2, 4)}.")
    return q(rng, f"Given: A ⇌ B, K₁ = {k1}, and C ⇌ B, K₂ = {k2}. What is K for the reaction A ⇌ C?", k1 / k2, "",
             [(k1 * k2, "The second reaction must be reversed, which inverts its K."), (k2 / k1, "Keep the first reaction as written."),
              (k1 - k2, "K values are multiplied or divided, never subtracted.")],
             sub="k_manipulation", tags=["equilibrium", "k_manipulation"],
             why=f"Reverse the second reaction (K = 1/{k2}) and add: K = {k1}/{k2} = {dec(k1 / k2, 4)}.")


def eq_calc(rng, d):
    """Calculating K, comparing Q with K, and simple ICE tables."""
    if d == "easy":
        if rng.random() < 0.5:
            no2, n2o4 = rng.choice([(0.2, 0.1), (0.4, 0.2), (0.1, 0.05), (0.6, 0.9), (0.3, 0.45), (2, 1), (0.5, 0.25), (0.4, 0.8)])
            k = round(no2 * no2 / n2o4, 4)
            return q(rng, f"At equilibrium for N₂O₄(g) ⇌ 2NO₂(g), [NO₂] = {no2} M and [N₂O₄] = {n2o4} M. What is K?",
                     k, "",
                     [(round(no2 / n2o4, 4), "Square [NO₂], because its coefficient is 2."), (round(n2o4 / (no2 * no2), 4), "K is products over reactants."),
                      (round(2 * no2 / n2o4, 4), "The coefficient is an exponent, not a multiplier.")],
                     sub="k_calculation", tags=["equilibrium", "k_calculation"],
                     why=f"K = [NO₂]²/[N₂O₄] = ({no2})²/{n2o4} = {dec(k, 4)}.")
        hi, h2, i2 = rng.choice([(0.8, 0.1, 0.1), (0.6, 0.1, 0.2), (1.0, 0.2, 0.1), (0.4, 0.2, 0.2), (0.6, 0.3, 0.3), (1.2, 0.2, 0.2)])
        k = round(hi * hi / (h2 * i2), 3)
        return q(rng, f"At equilibrium for H₂(g) + I₂(g) ⇌ 2HI(g), [HI] = {hi} M, [H₂] = {h2} M and [I₂] = {i2} M. "
                      f"What is K?", k, "",
                 [(round(hi / (h2 * i2), 3), "Square [HI], because its coefficient is 2."), (round(h2 * i2 / (hi * hi), 4), "K is products over reactants."),
                  (round(2 * hi / (h2 + i2), 3), "Concentrations are multiplied, and the coefficient is an exponent.")],
                 sub="k_calculation", tags=["equilibrium", "k_calculation"],
                 why=f"K = [HI]²/([H₂][I₂]) = ({hi})²/(({h2})({i2})) = {dec(k, 3)}.")
    if d == "medium":
        k = rng.choice([0.5, 2, 4, 10])
        b, a = rng.choice([(0.2, 0.1), (1, 0.5), (2, 0.5), (0.4, 0.8), (1, 1), (3, 1), (2, 1), (0.5, 0.5), (4, 0.4), (1, 0.25)])
        qv = round(b * b / a, 4)
        answers = {"lt": "Q < K, so the reaction proceeds toward products", "gt": "Q > K, so the reaction proceeds toward reactants",
                   "eq": "Q = K, so the system is at equilibrium"}
        key = "lt" if qv < k else "gt" if qv > k else "eq"
        wrong = [(answers[x], "Compute Q = [B]²/[A] and compare it with K.") for x in answers if x != key]
        wrong.append(("Q < K, so the reaction proceeds toward reactants" if key != "lt" else "Q > K, so the reaction proceeds toward products",
                      "When Q is smaller than K the reaction makes more products, and when larger, more reactants."))
        return text(rng, f"For the reaction A(g) ⇌ 2B(g), K = {k}. A mixture has [A] = {a} M and [B] = {b} M. Which "
                         f"statement is correct?", answers[key], wrong, sub="reaction_quotient", tags=["equilibrium", "q_vs_k"],
                    why=f"Q = [B]²/[A] = ({b})²/{a} = {dec(qv, 4)}, compared with K = {k}. {answers[key]}.")
    if rng.random() < 0.5:
        k, t = rng.choice([2, 3, 4, 9, 0.5, 0.25]), rng.choice([0.1, 0.2, 0.3, 0.5])
        c0 = round((1 + k) * t, 3)
        return q(rng, f"For the reaction A(g) ⇌ B(g), K = {k}. A flask initially contains only A, at {dec(c0, 3)} M. "
                      f"What is the concentration of B at equilibrium?", k * t, "M",
                 [(t, "That is the equilibrium concentration of A."), (c0, "Not all of A reacts."), (round(c0 / 2, 4), "The split is set by K, not always half and half.")],
                 sub="ice_table", tags=["equilibrium", "ice"],
                 why=f"Let x react: K = x/({dec(c0, 3)} − x) = {k}, so x = {dec(k * t, 3)} M (and [A] = {dec(t, 3)} M).")
    k, c, hi = rng.choice([(4, 0.2, 0.2), (4, 0.5, 0.5), (16, 0.3, 0.4), (16, 0.6, 0.8), (36, 0.4, 0.6), (64, 0.5, 0.8), (36, 0.8, 1.2)])
    return q(rng, f"For the reaction H₂(g) + I₂(g) ⇌ 2HI(g), K = {k}. A flask initially contains {c} M H₂ and {c} M "
                  f"I₂ and no HI. What is [HI] at equilibrium?", hi, "M",
             [(hi / 2, "That is x, the amount of H₂ that reacts; [HI] = 2x."), (2 * c, "The reaction does not go to completion."),
              (round(c - hi / 2, 4), "That is the H₂ remaining.")],
             sub="ice_table", tags=["equilibrium", "ice"],
             why=f"K = (2x)²/({c} − x)². Taking square roots, 2x/({c} − x) = {int(k ** 0.5)}, so x = {dec(hi / 2, 3)} and "
                 f"[HI] = 2x = {hi} M.")


# (equation, thermicity of the forward reaction, gas moles on the left, on the right, a reactant, a product)
SHIFTS = [("N₂(g) + 3H₂(g) ⇌ 2NH₃(g)", "exothermic", 4, 2, "N₂", "NH₃"),
          ("2SO₂(g) + O₂(g) ⇌ 2SO₃(g)", "exothermic", 3, 2, "O₂", "SO₃"),
          ("N₂O₄(g) ⇌ 2NO₂(g)", "endothermic", 1, 2, "N₂O₄", "NO₂"),
          ("PCl₅(g) ⇌ PCl₃(g) + Cl₂(g)", "endothermic", 1, 2, "PCl₅", "Cl₂"),
          ("H₂(g) + I₂(g) ⇌ 2HI(g)", "exothermic", 2, 2, "H₂", "HI"),
          ("CO(g) + 2H₂(g) ⇌ CH₃OH(g)", "exothermic", 3, 1, "CO", "CH₃OH"),
          ("CH₄(g) + H₂O(g) ⇌ CO(g) + 3H₂(g)", "endothermic", 2, 4, "CH₄", "H₂")]
_TO_P, _TO_R, _NONE = "It shifts toward the products", "It shifts toward the reactants", "It does not shift"


def eq_lechatelier(rng, d):
    """Le Châtelier's principle."""
    eq, therm, nl, nr, react, prod = rng.choice(SHIFTS)
    stem = f"The reaction {eq} is at equilibrium; the forward reaction is {therm}. "
    if d == "easy":
        stress, right, why = rng.choice([
            (f"More {react} is added", _TO_P, "The system consumes some of the added reactant."),
            (f"Some {prod} is removed", _TO_P, "The system replaces some of the product removed."),
            (f"More {prod} is added", _TO_R, "The system consumes some of the added product."),
            (f"Some {react} is removed", _TO_R, "The system replaces some of the reactant removed.")])
    elif d == "medium":
        fewer = _TO_P if nr < nl else _TO_R if nl < nr else _NONE
        more = _TO_R if nr < nl else _TO_P if nl < nr else _NONE
        gas_why = ("Both sides have the same number of moles of gas, so a volume change has no effect." if nl == nr
                   else "A smaller volume favors the side with fewer moles of gas; a larger volume favors the side with more.")
        stress, right, why = rng.choice([
            ("The volume of the container is decreased", fewer, gas_why),
            ("The volume of the container is increased", more, gas_why),
            ("The temperature is increased", _TO_R if therm == "exothermic" else _TO_P, "Raising the temperature favors the endothermic direction."),
            ("The temperature is decreased", _TO_P if therm == "exothermic" else _TO_R, "Lowering the temperature favors the exothermic direction.")])
    else:
        kind = rng.choice(["catalyst", "inert", "k_temp", "k_conc"])
        if kind in ("k_temp", "k_conc"):
            up = rng.random() < 0.5
            if kind == "k_temp":
                right = ("It increases" if (therm == "endothermic") == up else "It decreases")
                why = "K changes only with temperature: heating favors the endothermic direction, raising K if the forward reaction is endothermic."
                stress = f"The temperature is {'increased' if up else 'decreased'}"
            else:
                right, stress = "It stays the same", f"More {react} is added at constant temperature"
                why = "Adding a reactant shifts the position of equilibrium, but K depends only on temperature."
            return text(rng, stem + f"{stress}. What happens to the value of K?", right,
                        [(o, "Only a temperature change alters K.") for o in ("It increases", "It decreases", "It stays the same", "It becomes zero") if o != right],
                        sub="le_chatelier", tags=["equilibrium", "le_chatelier"], why=why)
        stress, right, why = {"catalyst": ("A catalyst is added", _NONE, "A catalyst speeds the forward and reverse reactions equally."),
                              "inert": ("Helium is added at constant volume", _NONE, "An inert gas at constant volume does not change any concentration in Q.")}[kind]
    wrong = [(o, "Decide which direction relieves the stress.") for o in (_TO_P, _TO_R, _NONE) if o != right]
    wrong.append(("The value of K changes, but the amounts of reactants and products do not", "If K changes, the amounts must change too."))
    return text(rng, stem + f"{stress}. How does the equilibrium position respond?", right, wrong,
                sub="le_chatelier", tags=["equilibrium", "le_chatelier"], why=why)


# (salt, cation, anion, number of cations, number of anions)
KSP = [("AgCl", "Ag⁺", "Cl⁻", 1, 1), ("PbI₂", "Pb²⁺", "I⁻", 1, 2), ("CaF₂", "Ca²⁺", "F⁻", 1, 2),
       ("Ag₂CrO₄", "Ag⁺", "CrO₄²⁻", 2, 1), ("BaSO₄", "Ba²⁺", "SO₄²⁻", 1, 1), ("Mg(OH)₂", "Mg²⁺", "OH⁻", 1, 2),
       ("AgBr", "Ag⁺", "Br⁻", 1, 1), ("PbCl₂", "Pb²⁺", "Cl⁻", 1, 2), ("CaCO₃", "Ca²⁺", "CO₃²⁻", 1, 1),
       ("Ag₂S", "Ag⁺", "S²⁻", 2, 1), ("Fe(OH)₂", "Fe²⁺", "OH⁻", 1, 2)]


def eq_ksp(rng, d):
    """Solubility equilibria."""
    salt, cat, an, nc, na = rng.choice(KSP)
    p = lambda ion, n: f"[{ion}]" + (sup(n) if n > 1 else "")
    if d == "easy":
        right = p(cat, nc) + p(an, na)
        wrong = [(f"{right} / [{salt}]", "The pure solid is left out of the expression."),
                 (f"[{salt}] / ({right})", "Ksp has the dissolved ions in the numerator and no solid."),
                 (f"[{cat}] + [{an}]", "The ion concentrations are multiplied."),
                 (p(cat, na) + p(an, nc) if nc != na else p(cat, 2) + p(an, 2), "Each ion's exponent is its own coefficient in the dissolving equation.")]
        return text(rng, f"What is the solubility-product expression, Ksp, for {salt}?", right, wrong,
                    sub="ksp", tags=["equilibrium", "ksp"],
                    why=f"{salt}(s) dissolves to give {nc if nc > 1 else ''}{cat} and {na if na > 1 else ''}{an}, so Ksp = {right}.")
    a, n = rng.choice([1, 2, 3]), rng.randint(3, 7)
    if d == "medium":
        salt, cat, an, _, _ = rng.choice([k for k in KSP if k[3] == k[4]])
        return text(rng, f"The molar solubility of {salt} in water is {sci(a, -n)} M. What is its Ksp?",
                    sci(a * a, -2 * n),
                    [(sci(a, -n), "That is the solubility; Ksp = s² for a 1:1 salt."), (sci(2 * a, -n), "The concentrations are multiplied, not added."),
                     (sci(a * a, -n), "Square the power of ten as well."), (sci(a, -2 * n) if a != 1 else sci(2, -2 * n), "Square the whole solubility.")],
                    sub="ksp", tags=["equilibrium", "ksp"],
                    why=f"[{cat}] = [{an}] = s, so Ksp = s² = ({sci(a, -n)})² = {sci(a * a, -2 * n)}.")
    kind = rng.choice(["calc", "common", "precip"])
    if kind == "calc":
        salt, cat, an, nc, na = rng.choice([k for k in KSP if k[3] != k[4]])
        n = rng.randint(2, 5)
        return text(rng, f"The molar solubility of {salt} in water is {sci(1, -n)} M. What is its Ksp?", sci(4, -3 * n),
                    [(sci(1, -3 * n), "One ion's concentration is 2s, so Ksp = (2s)²(s) = 4s³."), (sci(2, -3 * n), "(2s)² = 4s², giving 4s³."),
                     (sci(1, -2 * n), "This salt releases three ions per formula unit."), (sci(4, -2 * n), "Ksp = 4s³ for a salt of this type.")],
                    sub="ksp", tags=["equilibrium", "ksp"],
                    why=f"With solubility s, one ion is at s and the other at 2s: Ksp = 4s³ = 4({sci(1, -n)})³ = {sci(4, -3 * n)}.")
    if kind == "common":
        source = {"Ag⁺": "AgNO₃", "Pb²⁺": "Pb(NO₃)₂", "Ca²⁺": "Ca(NO₃)₂", "Ba²⁺": "Ba(NO₃)₂", "Mg²⁺": "Mg(NO₃)₂", "Fe²⁺": "Fe(NO₃)₂"}[cat]
        return text(rng, f"How does the solubility of {salt} in 0.10 M {source} compare with its solubility in pure "
                         f"water?", f"It is lower, because the added {cat} shifts the dissolving equilibrium toward the solid",
                    [(f"It is higher, because {source} is very soluble", "The common ion suppresses dissolving."),
                     ("It is the same, because Ksp is a constant", "Ksp is constant, but the solubility changes when one ion is already present."),
                     (f"It is higher, because more ions are present to attract the solid", "A common ion lowers solubility.")],
                    sub="common_ion", tags=["equilibrium", "ksp", "common_ion"],
                    why="A common ion raises Q for the dissolving reaction, so less solid can dissolve before Q = Ksp.")
    return text(rng, f"Solutions containing {cat} and {an} are mixed. Under what condition does solid {salt} "
                     f"precipitate?", "When the ion product Q is greater than Ksp",
                [("When the ion product Q is less than Ksp", "Then the solution is unsaturated and nothing precipitates."),
                 ("Whenever both ions are present at any concentration", "A precipitate forms only if the solution would be supersaturated."),
                 ("Only when the two ion concentrations are equal", "The concentrations need not be equal; their product (with exponents) matters.")],
                sub="ksp", tags=["equilibrium", "ksp"],
                why="If Q > Ksp the solution holds more dissolved ions than equilibrium allows, so solid forms until Q = Ksp.")


# --------------------------------------------------------------------------- Unit 8: Acids and bases

def ab_ph(rng, d):
    """pH of strong acids and bases."""
    n = rng.randint(1, 6)
    if d == "easy":
        if rng.random() < 0.5:
            n = rng.randint(1, 13)
            return count(rng, f"What is the pH of a solution in which [H₃O⁺] = {sci(1, -n)} M?", n,
                         [(14 - n if 14 - n != n else n + 1, "That is the pOH."), (n + 1, "pH = −log[H₃O⁺]."), (max(n - 1, 0), "pH = −log[H₃O⁺].")],
                         sub="ph", tags=["acids_bases", "ph"], why=f"pH = −log({sci(1, -n)}) = {n}.")
        return count(rng, f"A solution has a pH of {n}. What is its pOH at 25°C?", 14 - n,
                     [(n, "pH and pOH add to 14."), (14 + n, "Subtract the pH from 14."), (7, "pOH is 7 only in a neutral solution.")],
                     sub="ph", tags=["acids_bases", "ph"], why=f"pH + pOH = 14, so pOH = 14 − {n} = {14 - n}.")
    if d == "medium":
        n = rng.randint(1, 4)
        base, k = rng.choice([("NaOH", 1), ("KOH", 1)])
        if rng.random() < 0.5:
            return count(rng, f"What is the pH of a {dec(10 ** -n, 4)} M solution of the strong base {base} at 25°C?", 14 - n,
                         [(n, "That is the pOH."), (14 - n - 1, "[OH⁻] equals the base concentration for a strong base."), (7, "A base has a pH above 7.")],
                         sub="ph", tags=["acids_bases", "ph", "strong_base"],
                         why=f"[OH⁻] = {sci(1, -n)} M, so pOH = {n} and pH = 14 − {n} = {14 - n}.")
        acid = rng.choice(["HCl", "HNO₃", "HBr"])
        return count(rng, f"What is the pH of a {dec(10 ** -n, 4)} M solution of the strong acid {acid}?", n,
                     [(14 - n, "That is the pOH."), (n + 1, "A strong acid ionizes completely, so [H₃O⁺] equals its concentration."),
                      (0 if n != 1 else 2, "pH = −log[H₃O⁺].")],
                     sub="ph", tags=["acids_bases", "ph", "strong_acid"],
                     why=f"A strong acid ionizes completely: [H₃O⁺] = {sci(1, -n)} M, so pH = {n}.")
    if rng.random() < 0.5:
        n, k = rng.randint(1, 4), rng.choice([1, 2])
        return count(rng, f"A solution of a strong acid has a pH of {n}. It is diluted with water to "
                          f"{'10' if k == 1 else '100'} times its original volume. What is the new pH?", n + k,
                     [(n - k if n - k >= 0 else n + k + 1, "Dilution lowers [H₃O⁺], which raises the pH."), (n, "The concentration, and so the pH, changes."),
                      (n * (10 if k == 1 else 100), "pH is a logarithmic scale.")],
                     sub="ph", tags=["acids_bases", "ph", "dilution"],
                     why=f"[H₃O⁺] falls by a factor of {10 ** k}, so the pH rises by {k}: {n + k}.")
    ca, cb, ph = rng.choice([(0.3, 0.1, 1), (0.12, 0.10, 2), (0.102, 0.100, 3), (0.03, 0.01, 2), (0.10, 0.12, 12),
                             (0.1, 0.3, 13), (0.100, 0.102, 11), (0.5, 0.3, 1), (0.01, 0.03, 12)])
    return count(rng, f"Equal volumes of {ca} M HCl and {cb} M NaOH are mixed. What is the pH of the resulting "
                      f"solution at 25°C?", ph,
                 [(7, "The acid and base are not present in equal amounts."), (14 - ph, "Check which reactant is in excess."),
                  (ph - 1 if ph > 7 else ph + 1 if ph < 6 else 5, "Remember that mixing equal volumes halves each concentration.")],
                 sub="ph", tags=["acids_bases", "ph", "neutralization"],
                 why=f"The excess is {dec(abs(ca - cb), 3)} mol per liter of each original solution; in the doubled volume "
                     f"that is {dec(abs(ca - cb) / 2, 4)} M of {'H₃O⁺' if ca > cb else 'OH⁻'}, giving pH = {ph}.")


# (acid, conjugate base, near misses) and (base, conjugate acid, near misses)
CONJ_BASE = [("HF", "F⁻", ["H₂F⁺", "HF₂⁻", "OH⁻"]), ("NH₄⁺", "NH₃", ["NH₂⁻", "NH₄OH", "N₂H₄"]),
             ("H₂CO₃", "HCO₃⁻", ["CO₃²⁻", "H₃CO₃⁺", "CO₂"]), ("HCO₃⁻", "CO₃²⁻", ["H₂CO₃", "CO₂", "OH⁻"]),
             ("CH₃COOH", "CH₃COO⁻", ["CH₃COOH₂⁺", "CH₃CO⁺", "OH⁻"]), ("H₂O", "OH⁻", ["H₃O⁺", "O²⁻", "H₂"]),
             ("H₃O⁺", "H₂O", ["OH⁻", "H₄O²⁺", "H₂"]), ("HSO₄⁻", "SO₄²⁻", ["H₂SO₄", "SO₃²⁻", "HSO₃⁻"]),
             ("H₂PO₄⁻", "HPO₄²⁻", ["H₃PO₄", "PO₄³⁻", "HPO₃²⁻"]), ("HCN", "CN⁻", ["H₂CN⁺", "CNO⁻", "OH⁻"]),
             ("HNO₂", "NO₂⁻", ["H₂NO₂⁺", "NO₃⁻", "NO⁺"]), ("H₂S", "HS⁻", ["S²⁻", "H₃S⁺", "SO₄²⁻"]),
             ("H₃PO₄", "H₂PO₄⁻", ["HPO₄²⁻", "PO₄³⁻", "H₄PO₄⁺"])]
CONJ_ACID = [("NH₃", "NH₄⁺", ["NH₂⁻", "NH₄OH", "N₂H₄"]), ("H₂O", "H₃O⁺", ["OH⁻", "H₂O₂", "O²⁻"]),
             ("HCO₃⁻", "H₂CO₃", ["CO₃²⁻", "CO₂", "H₃CO₃⁺"]), ("F⁻", "HF", ["H₂F⁺", "F₂", "HF₂⁻"]),
             ("CN⁻", "HCN", ["H₂CN⁺", "CNO⁻", "C₂N₂"]), ("OH⁻", "H₂O", ["H₃O⁺", "O²⁻", "H₂O₂"]),
             ("CO₃²⁻", "HCO₃⁻", ["H₂CO₃", "CO₂", "C₂O₄²⁻"]), ("HPO₄²⁻", "H₂PO₄⁻", ["H₃PO₄", "PO₄³⁻", "H₂PO₃⁻"]),
             ("SO₄²⁻", "HSO₄⁻", ["H₂SO₄", "SO₃²⁻", "HSO₃⁻"]), ("CH₃COO⁻", "CH₃COOH", ["CH₃COOH₂⁺", "CH₃CO⁺", "CH₄"]),
             ("HS⁻", "H₂S", ["S²⁻", "H₃S⁺", "SO₂"]), ("NO₂⁻", "HNO₂", ["HNO₃", "H₂NO₂⁺", "NO"])]
WEAK = [(5, 0.10, 3), (7, 0.10, 4), (4, 0.010, 3), (9, 0.10, 5), (6, 0.010, 4), (8, 0.010, 5), (4, 1.0, 2), (6, 1.0, 3),
        (8, 1.0, 4), (10, 1.0, 5)]   # (−log Ka, concentration, pH)


def ab_weak(rng, d):
    """Conjugate pairs and weak-acid equilibria."""
    if d == "easy":
        if rng.random() < 0.5:
            acid, base, near = rng.choice(CONJ_BASE)
            return text(rng, f"What is the conjugate base of {acid}?", base,
                        [(w, "A conjugate base has exactly one fewer H⁺ than its acid.") for w in near],
                        sub="conjugate_pairs", tags=["acids_bases", "conjugates"],
                        why=f"Removing one H⁺ from {acid} leaves {base}.")
        base, acid, near = rng.choice(CONJ_ACID)
        return text(rng, f"What is the conjugate acid of {base}?", acid,
                    [(w, "A conjugate acid has exactly one more H⁺ than its base.") for w in near],
                    sub="conjugate_pairs", tags=["acids_bases", "conjugates"],
                    why=f"Adding one H⁺ to {base} gives {acid}.")
    pka, c, ph = rng.choice(WEAK)
    if d == "medium":
        return count(rng, f"What is the pH of a {c} M solution of a weak acid HA with Ka = {sci(1, -pka)}? Assume "
                          f"that very little of the acid ionizes.", ph,
                     [(pka, "That is the pKa; the pH also depends on the concentration."), (ph - 1, "[H₃O⁺] = √(Ka × C)."),
                      (1 if c == 0.10 and ph != 1 else 2 if ph != 2 else 0, "That would be the pH if the acid were strong.")],
                     sub="weak_acid", tags=["acids_bases", "weak_acid"],
                     why=f"[H₃O⁺] = √(Ka·C) = √({sci(1, -pka)} × {c}) = {sci(1, -ph)} M, so pH = {ph}.")
    kind = rng.choice(["ka", "kb", "percent"])
    if kind == "ka":
        return text(rng, f"A {c} M solution of a weak acid HA has a pH of {ph}. What is Ka for the acid?", sci(1, -pka),
                    [(sci(1, -ph), "That is [H₃O⁺]; Ka = [H₃O⁺]²/[HA]."), (sci(1, -2 * ph), "Divide [H₃O⁺]² by the acid concentration."),
                     (sci(1, -pka - 1), "Check the powers of ten."), (sci(1, -pka + 1), "Check the powers of ten.")],
                    sub="weak_acid", tags=["acids_bases", "weak_acid", "ka"],
                    why=f"[H₃O⁺] = {sci(1, -ph)} M, so Ka = ({sci(1, -ph)})²/{c} = {sci(1, -pka)}.")
    if kind == "kb":
        return text(rng, f"A weak acid HA has Ka = {sci(1, -pka)} at 25°C. What is Kb for its conjugate base, A⁻? "
                         f"(Kw = 1.0 × 10⁻¹⁴)", sci(1, pka - 14),
                    [(sci(1, -pka), "Ka × Kb = Kw."), (sci(1, pka), "Kb must be less than 1 for a weak base."),
                     (sci(1, pka - 13), "Check the powers of ten."), (sci(1, -14), "That is Kw itself.")],
                    sub="weak_acid", tags=["acids_bases", "kb"],
                    why=f"Kb = Kw/Ka = (1.0 × 10⁻¹⁴)/({sci(1, -pka)}) = {sci(1, pka - 14)}.")
    pct = 10 ** -ph / c * 100
    return q(rng, f"A {c} M solution of a weak acid HA has a pH of {ph}. What percentage of the acid is ionized?",
             pct, "%",
             [(pct * 10, "Percent ionization = [H₃O⁺]/[HA] × 100."), (pct / 10, "Percent ionization = [H₃O⁺]/[HA] × 100."),
              (100, "A weak acid ionizes only slightly.")],
             sub="weak_acid", tags=["acids_bases", "percent_ionization"],
             why=f"[H₃O⁺] = {sci(1, -ph)} M, so the percent ionized is {sci(1, -ph)}/{c} × 100 = {dec(pct, 4)}%.")


BUFFERS = ["CH₃COOH and CH₃COONa", "NH₃ and NH₄Cl", "HF and NaF", "H₂CO₃ and NaHCO₃", "HNO₂ and KNO₂",
           "HCN and NaCN", "NaH₂PO₄ and Na₂HPO₄"]
NOT_BUFFERS = ["HCl and NaCl", "NaOH and NaCl", "HNO₃ and KNO₃", "HCl and NaOH", "NaCl and KNO₃", "HBr and KBr",
               "KOH and KCl", "HCl and HNO₃"]
PKA = [("HF", 3.2), ("CH₃COOH", 4.8), ("H₂PO₄⁻", 7.2), ("NH₄⁺", 9.2), ("HCO₃⁻", 10.3)]


def ab_buffer(rng, d):
    """Buffers."""
    if d == "easy":
        right = rng.choice(BUFFERS)
        return text(rng, "Which pair of substances, dissolved together in water, would form a buffer?", right,
                    [(w, "A buffer needs a weak acid and its conjugate base (or a weak base and its conjugate acid).") for w in rng.sample(NOT_BUFFERS, 4)],
                    sub="buffers", tags=["acids_bases", "buffer"],
                    why=f"{right} are a weak conjugate acid–base pair, so each can neutralize added base or acid.")
    acid, pka = rng.choice(PKA)
    if d == "medium":
        ratio, shift = rng.choice([("equal to", 0), ("ten times", 1), ("one-tenth of", -1), ("one hundred times", 2)])
        return q(rng, f"A buffer contains the weak acid {acid} (pKa = {pka}) and its conjugate base. What is the pH "
                      f"when the concentration of the conjugate base is {ratio} the concentration of the acid?",
                 pka + shift, "",
                 [(pka - shift if shift else 7, "More conjugate base makes the pH higher than the pKa." if shift else "pH = pKa when the two concentrations are equal."),
                  (pka if shift else pka + 1, "pH = pKa + log([base]/[acid])."), (round(pka * (10 if shift == 1 else 2), 1), "Use the logarithm of the ratio.")],
                 sub="buffers", tags=["acids_bases", "buffer", "henderson_hasselbalch"],
                 why=f"pH = pKa + log([base]/[acid]) = {pka} + ({shift}) = {dec(pka + shift)}.".replace("(-", "(−"))
    kind = rng.choice(["choose", "add_acid", "capacity"])
    if kind == "choose":
        target = round(pka)
        return text(rng, f"Which weak acid, paired with its conjugate base, would make the most effective buffer at "
                         f"pH {target}?", f"{acid} (pKa = {pka})",
                    [(f"{a} (pKa = {p})", "Choose the acid whose pKa is closest to the target pH.") for a, p in PKA if a != acid],
                    sub="buffers", tags=["acids_bases", "buffer"],
                    why="A buffer works best when pH ≈ pKa, where the acid and its conjugate base are present in similar amounts.")
    if kind == "add_acid":
        return text(rng, f"A small amount of strong acid is added to a buffer made from {acid} and its conjugate "
                         f"base. What happens?", "The conjugate base reacts with the added H₃O⁺, and the pH falls only slightly",
                    [("The weak acid reacts with the added H₃O⁺, and the pH rises", "The base component consumes added acid."),
                     ("Nothing reacts, and the pH is unchanged", "The pH changes slightly as the base is consumed."),
                     ("The pH falls sharply to that of the strong acid", "The buffer resists large changes in pH.")],
                    sub="buffers", tags=["acids_bases", "buffer"],
                    why="The conjugate base converts most of the added H₃O⁺ into the weak acid, so [H₃O⁺] changes little.")
    return text(rng, f"Two buffers of {acid} and its conjugate base have the same pH. Buffer 1 has 1.0 M of each "
                     f"component; buffer 2 has 0.10 M of each. How do they differ?",
                "Buffer 1 can neutralize more added acid or base before its pH changes greatly",
                [("Buffer 2 can neutralize more added acid or base", "More moles of the components give more capacity."),
                 ("Buffer 1 has a higher pH", "The pH depends on the ratio, which is the same."),
                 ("They behave identically in every way", "Their capacities differ.")],
                sub="buffers", tags=["acids_bases", "buffer_capacity"],
                why="Buffer capacity grows with the amounts of the weak acid and conjugate base present.")


TITRATIONS = [("HCl with NaOH", "Equal to 7", "A strong acid and a strong base leave a neutral salt solution."),
              ("HNO₃ with KOH", "Equal to 7", "A strong acid and a strong base leave a neutral salt solution."),
              ("CH₃COOH with NaOH", "Greater than 7", "The conjugate base of the weak acid makes the solution basic."),
              ("HF with KOH", "Greater than 7", "The conjugate base of the weak acid makes the solution basic."),
              ("NH₃ with HCl", "Less than 7", "The conjugate acid of the weak base makes the solution acidic."),
              ("HCN with NaOH", "Greater than 7", "The conjugate base of the weak acid makes the solution basic."),
              ("HBr with NaOH", "Equal to 7", "A strong acid and a strong base leave a neutral salt solution."),
              ("CH₃NH₂ with HNO₃", "Less than 7", "The conjugate acid of the weak base makes the solution acidic.")]


def ab_titration(rng, d):
    """Titrations."""
    if d == "easy":
        vb, mb = rng.choice([10, 20, 25, 30, 40]), rng.choice([0.1, 0.2, 0.5])
        va = rng.choice([10, 20, 25, 50])
        return q(rng, f"A {va} mL sample of HCl is titrated to the equivalence point with {vb} mL of {mb} M NaOH. "
                      f"What is the concentration of the HCl?", mb * vb / va, "M",
                 [(mb * va / vb if va != vb else mb * 2, "Moles of acid equal moles of base: MₐVₐ = M_bV_b."), (mb if va != vb else mb / 2, "The volumes differ, so the concentrations differ." if va != vb else "Check MₐVₐ = M_bV_b."),
                  (mb * vb, "Divide by the volume of the acid sample.")],
                 sub="titration", tags=["acids_bases", "titration"],
                 why=f"MₐVₐ = M_bV_b: Mₐ = ({mb})({vb})/{va} = {dec(mb * vb / va, 4)} M.")
    if d == "medium":
        if rng.random() < 0.5:
            return classify(rng, [(t, r, w) for t, r, w in TITRATIONS],
                            "What is the pH at the equivalence point of a titration of {x}?", sub="titration",
                            tags=["acids_bases", "titration"], labels=["Equal to 0", "Equal to 14"],
                            wrong_note="Consider whether the salt formed contains the conjugate of a weak acid or weak base.")
        ma, va, mb = rng.choice([0.1, 0.2, 0.25]), rng.choice([20, 25, 50]), rng.choice([0.1, 0.5, 0.25])
        acid, k = rng.choice([("HCl", 1), ("H₂SO₄", 2)])
        vb = k * ma * va / mb
        return q(rng, f"What volume of {mb} M NaOH is needed to completely neutralize {va} mL of {ma} M {acid}?",
                 vb, "mL",
                 [(vb / 2 if k == 1 else vb / 2, "Each mole of H₂SO₄ supplies two moles of H⁺." if k == 2 else "Set moles of OH⁻ equal to moles of H⁺."),
                  (vb * 2, "Set moles of OH⁻ equal to moles of H⁺."), (va, "The concentrations differ, so the volumes differ." if ma * k != mb else "Count the acidic protons.")],
                 sub="titration", tags=["acids_bases", "titration"],
                 why=f"Moles of H⁺ = {k} × ({ma})({va} mL) = {dec(k * ma * va, 3)} mmol, so V = {dec(k * ma * va, 3)}/{mb} = {dec(vb)} mL.")
    pka = rng.randint(3, 6)
    v = rng.choice([20, 25, 30, 40, 50])
    kind = rng.choice(["half", "indicator", "curve"])
    if kind == "half":
        return count(rng, f"A {v} mL sample of 0.10 M weak acid HA (Ka = {sci(1, -pka)}) is titrated with 0.10 M NaOH. "
                          f"What is the pH after {dec(v / 2)} mL of NaOH has been added?", pka,
                     [(7, "Neutral pH is reached only in strong acid–strong base titrations, at equivalence."), (pka + 1, "At the half-equivalence point, [HA] = [A⁻]."),
                      (pka - 1 if pka > 1 else 0, "At the half-equivalence point, [HA] = [A⁻].")],
                     sub="titration", tags=["acids_bases", "titration", "half_equivalence"],
                     why=f"{dec(v / 2)} mL is half the volume needed to reach equivalence, so [HA] = [A⁻] and pH = pKa = {pka}.")
    if kind == "indicator":
        return text(rng, "A weak acid is titrated with a strong base. Which indicator is the best choice?",
                    "One that changes color near pH 9",
                    [("One that changes color near pH 3", "The equivalence point of this titration is above 7."),
                     ("One that changes color near pH 5", "The equivalence point of this titration is above 7."),
                     ("Any indicator works equally well", "The indicator's color change should match the equivalence-point pH.")],
                    sub="titration", tags=["acids_bases", "titration", "indicator"],
                    why="The equivalence point lies above 7, so the indicator should change color in the basic range.")
    return text(rng, "In the titration curve of a weak acid with a strong base, where is the buffer region?",
                "Before the equivalence point, where the pH changes slowly around pH = pKa",
                [("At the equivalence point, where the pH rises steeply", "A steep rise means little resistance to pH change."),
                 ("After the equivalence point, where excess base sets the pH", "No weak acid remains there to act as a buffer."),
                 ("At the very start, before any base is added", "A buffer needs both the acid and its conjugate base.")],
                sub="titration", tags=["acids_bases", "titration", "buffer"],
                why="Partway to equivalence both HA and A⁻ are present, so the solution resists pH change; pH = pKa at the midpoint.")


STRENGTH = [("HCl", "HF", "the H–Cl bond is weaker and more easily broken than the very strong H–F bond"),
            ("HClO₄", "HClO", "its extra oxygen atoms pull electron density away from the O–H bond and stabilize the anion"),
            ("HNO₃", "HNO₂", "its extra oxygen atom pulls electron density away from the O–H bond and stabilizes the anion"),
            ("H₂SO₄", "H₂SO₃", "its extra oxygen atom pulls electron density away from the O–H bonds and stabilizes the anion"),
            ("HClO₃", "HClO₂", "its extra oxygen atom pulls electron density away from the O–H bond and stabilizes the anion"),
            ("CCl₃COOH", "CH₃COOH", "its electronegative chlorine atoms pull electron density away from the O–H bond"),
            ("H₂S", "H₂O", "the H–S bond is longer and weaker than the H–O bond"),
            ("HBr", "HF", "the H–Br bond is much weaker than the H–F bond"),
            ("HClO", "HBrO", "chlorine is more electronegative than bromine, weakening the O–H bond"),
            ("H₃PO₄", "H₂PO₄⁻", "removing a proton from a neutral molecule is easier than from a negative ion"),
            ("HI", "HF", "the H–I bond is far weaker than the H–F bond"),
            ("CF₃COOH", "CH₃COOH", "its electronegative fluorine atoms pull electron density away from the O–H bond")]


def ab_strength(rng, d):
    """Comparing acid strengths."""
    if d == "easy":
        m1, e1 = rng.choice([1.8, 6.8, 4.5, 7.2, 3.5]), rng.randint(3, 6)
        m2, e2 = rng.choice([1.3, 4.9, 6.2, 2.9, 5.6]), e1 + rng.randint(1, 5)
        x, y = rng.sample(["HX", "HY"], 2)
        ka = {x: sci(m1, -e1), y: sci(m2, -e2)}
        return text(rng, f"Acid HX has Ka = {ka['HX']} and acid HY has Ka = {ka['HY']}. Which statement is correct?",
                    f"{x} is the stronger acid, because its Ka is larger",
                    [(f"{y} is the stronger acid, because its Ka is larger", "Compare the powers of ten: the less negative exponent is the larger number."),
                     (f"{y} is the stronger acid, because its Ka is smaller", "A larger Ka means more ionization."),
                     ("They are equally strong, because both are weak acids", "Weak acids still differ in strength.")],
                    sub="acid_strength", tags=["acids_bases", "ka"],
                    why=f"{ka[x]} is larger than {ka[y]}, and a larger Ka means a greater extent of ionization.")
    strong, weak, why = rng.choice(STRENGTH)
    if d == "medium":
        return text(rng, f"Which is the stronger acid: {' or '.join(sorted([strong, weak]))}?", strong,
                    [(weak, "Consider bond strength and how well the anion is stabilized."),
                     ("They are equally strong", "Their structures make one release H⁺ more readily."),
                     ("Neither is an acid", "Both can donate a proton.")],
                    sub="acid_strength", tags=["acids_bases", "structure"],
                    why=f"{strong} is stronger because {why}.")
    return text(rng, f"{strong} is a stronger acid than {weak}. Which statement best explains this?",
                f"In {strong}, {why.replace('its ', 'the ', 1) if why.startswith('its ') else why}",
                [(f"{strong} has a greater molar mass", "Molar mass does not determine acid strength."),
                 (f"{weak} has more hydrogen atoms to donate", "Strength is about how readily a proton leaves, not how many there are."),
                 (f"{strong} is more soluble in water", "Solubility is not the same as acid strength.")],
                sub="acid_strength", tags=["acids_bases", "structure"],
                why=f"Acid strength depends on how easily the H–X bond breaks and how stable the resulting anion is: {why}.")


# --------------------------------------------------------------------------- Unit 9: Thermodynamics and electrochemistry

ENTROPY = [("H₂O(l) → H₂O(g)", True, "a liquid becomes a gas"), ("2H₂(g) + O₂(g) → 2H₂O(l)", False, "three moles of gas become a liquid"),
           ("CaCO₃(s) → CaO(s) + CO₂(g)", True, "a gas is produced from a solid"), ("N₂(g) + 3H₂(g) → 2NH₃(g)", False, "four moles of gas become two"),
           ("NaCl(s) → Na⁺(aq) + Cl⁻(aq)", True, "an ordered solid disperses into solution"), ("H₂O(l) → H₂O(s)", False, "a liquid becomes an ordered solid"),
           ("2SO₂(g) + O₂(g) → 2SO₃(g)", False, "three moles of gas become two"), ("N₂O₄(g) → 2NO₂(g)", True, "one mole of gas becomes two"),
           ("CO₂(s) → CO₂(g)", True, "a solid becomes a gas"), ("Ag⁺(aq) + Cl⁻(aq) → AgCl(s)", False, "dissolved ions form an ordered solid"),
           ("2NH₃(g) → N₂(g) + 3H₂(g)", True, "two moles of gas become four"), ("I₂(g) → I₂(s)", False, "a gas becomes a solid"),
           ("2KClO₃(s) → 2KCl(s) + 3O₂(g)", True, "gas is produced from a solid"), ("C₂H₄(g) + H₂(g) → C₂H₆(g)", False, "two moles of gas become one")]


def te_entropy(rng, d):
    """Entropy changes."""
    if d == "easy":
        proc, pos, why = rng.choice(ENTROPY)
        right = "Positive" if pos else "Negative"
        return text(rng, f"What is the sign of the entropy change, ΔS, of the system for the process {proc}?", right,
                    [("Negative" if pos else "Positive", "Compare how dispersed the matter is before and after."),
                     ("Zero", "The number of moles of gas or the state changes, so the entropy changes."),
                     ("It cannot be predicted without knowing the temperature", "The sign follows from the change in state or in moles of gas.")],
                    sub="entropy", tags=["thermodynamics", "entropy"],
                    why=f"ΔS is {right.lower()} because {why}.")
    if d == "medium":
        want = rng.random() < 0.5
        right = rng.choice([e for e in ENTROPY if e[1] == want])
        wrong = rng.sample([e for e in ENTROPY if e[1] != want], 3)
        return text(rng, f"For which process is the entropy change of the system {'positive' if want else 'negative'}?",
                    right[0], [(w[0], f"Here {w[2]}, so ΔS is {'negative' if want else 'positive'}.") for w in wrong],
                    sub="entropy", tags=["thermodynamics", "entropy"],
                    why=f"In {right[0]}, {right[2]}, so the entropy {'increases' if want else 'decreases'}.")
    sa, sb, ca, cb = rng.choice([150, 190, 200, 240]), rng.choice([130, 210, 250, 300]), rng.choice([1, 2, 3]), rng.choice([1, 2])
    ds = cb * sb - ca * sa
    stim = table("Standard molar entropies", ["Substance", "S° (J/(mol·K))"], [["A(g)", str(sa)], ["B(g)", str(sb)]])
    return q(rng, f"Using the table, what is ΔS° for the reaction {ca if ca > 1 else ''}A(g) → {cb if cb > 1 else ''}B(g)?",
             ds, "J/K",
             [(-ds if ds else 10, "ΔS° = Σ S°(products) − Σ S°(reactants)."), (sb - sa if sb - sa != ds else cb * sb + ca * sa, "Multiply each S° by its coefficient."),
              (cb * sb + ca * sa, "Subtract the reactants from the products.")],
             stim=stim, sub="entropy", tags=["thermodynamics", "entropy"], qtype="data_interpretation",
             why=f"ΔS° = ({cb})({sb}) − ({ca})({sa}) = {ds} J/K.".replace("-", "−"))


def te_gibbs(rng, d):
    """Gibbs free energy."""
    if d == "easy":
        kind = rng.choice(["reaction", "process", "phase change", "dissolving process"])
        return classify(rng, [("a negative ΔH and a positive ΔS", "At all temperatures", "Both terms make ΔG = ΔH − TΔS negative."),
                              ("a positive ΔH and a negative ΔS", "At no temperature", "Both terms make ΔG positive."),
                              ("a negative ΔH and a negative ΔS", "Only at low temperatures", "The favorable ΔH outweighs the unfavorable −TΔS only when T is small."),
                              ("a positive ΔH and a positive ΔS", "Only at high temperatures", "The favorable −TΔS outweighs the unfavorable ΔH only when T is large.")],
                        "A " + kind + " has {x}. At which temperatures is it thermodynamically favorable (ΔG < 0)?",
                        sub="gibbs", tags=["thermodynamics", "gibbs"],
                        wrong_note="Use ΔG = ΔH − TΔS and consider the sign of each term.")
    if d == "medium":
        dh, ds, t = rng.choice([-1, 1]) * rng.randint(2, 20) * 10, rng.choice([-1, 1]) * rng.choice([50, 100, 150, 200]), rng.choice([200, 300, 400, 500])
        dg = dh - t * ds / 1000
        f = lambda v: str(v).replace("-", "−")
        return q(rng, f"For a reaction, ΔH° = {f(dh)} kJ/mol and ΔS° = {f(ds)} J/(mol·K). What is ΔG° at {t} K?",
                 dg, "kJ/mol",
                 [(dh + t * ds / 1000, "ΔG° = ΔH° − TΔS°, with a minus sign."), (dh - t * ds, "Convert ΔS° to kJ/(mol·K) before multiplying."),
                  (dh, "Include the −TΔS° term.")],
                 sub="gibbs", tags=["thermodynamics", "gibbs"],
                 why=f"ΔG° = ΔH° − TΔS° = {f(dh)} − ({t})({f(ds / 1000)}) = {f(round(dg, 2))} kJ/mol.")
    t, ds = rng.choice([250, 300, 400, 500, 800]), rng.choice([50, 100, 200])
    sign = rng.choice([-1, 1])
    dh = sign * t * ds / 1000             # 250 K and 50 J/K need 12.5 kJ, not 12 or 13
    dh = int(dh) if dh == int(dh) else dh
    f = lambda v: str(v).replace("-", "−")
    return q(rng, f"For a reaction, ΔH° = {f(dh)} kJ/mol and ΔS° = {f(sign * ds)} J/(mol·K). At what temperature "
                  f"does ΔG° equal zero, so that the reaction switches between favorable and unfavorable?", t, "K",
             [(t / 1000, "Convert kJ to J so the units match."), (t * 2, "Set ΔH° = TΔS°."), (abs(dh) * ds, "T = ΔH°/ΔS°.")],
             sub="gibbs", tags=["thermodynamics", "gibbs"],
             why=f"ΔG° = 0 when T = ΔH°/ΔS° = {t * ds} J ÷ {ds} J/K = {t} K.")


# (half-reaction, metal, E° in volts, electrons)
POTENTIALS = [("Ag⁺(aq) + e⁻ → Ag(s)", "Ag", 0.80, 1), ("Cu²⁺(aq) + 2e⁻ → Cu(s)", "Cu", 0.34, 2),
              ("Pb²⁺(aq) + 2e⁻ → Pb(s)", "Pb", -0.13, 2), ("Ni²⁺(aq) + 2e⁻ → Ni(s)", "Ni", -0.25, 2),
              ("Fe²⁺(aq) + 2e⁻ → Fe(s)", "Fe", -0.44, 2), ("Zn²⁺(aq) + 2e⁻ → Zn(s)", "Zn", -0.76, 2),
              ("Al³⁺(aq) + 3e⁻ → Al(s)", "Al", -1.66, 3), ("Mg²⁺(aq) + 2e⁻ → Mg(s)", "Mg", -2.37, 2)]


def te_cell(rng, d):
    """Galvanic cells and standard cell potentials."""
    pool = POTENTIALS if d != "hard" else [p for p in POTENTIALS if p[3] == 2]
    hi, lo = sorted(rng.sample(pool, 2), key=lambda p: -p[2])
    f = lambda v: f"{v:+.2f}".replace("-", "−")
    stim = table("Standard reduction potentials", ["Half-reaction", "E° (V)"], [[hi[0], f(hi[2])], [lo[0], f(lo[2])]])
    e = round(hi[2] - lo[2], 2)
    if d == "easy":
        return q(rng, f"A galvanic cell is built from {hi[1]} and {lo[1]} electrodes in solutions of their ions. "
                      f"Using the table, what is the standard cell potential, E°cell?", e, "V",
                 [(round(hi[2] + lo[2], 2), "E°cell = E°(cathode) − E°(anode)."), (round(lo[2] - hi[2], 2), "A galvanic cell has a positive E°cell."),
                  (hi[2], "Both half-cells contribute.")],
                 stim=stim, sub="cell_potential", tags=["electrochemistry", "cell_potential"], qtype="data_interpretation",
                 why=f"The half-reaction with the higher E° is the cathode: E°cell = {f(hi[2])} − ({f(lo[2])}) = {e:.2f} V.")
    if d == "medium":
        ask, right, why = rng.choice([
            ("Which metal is the anode?", lo[1], f"{lo[1]} has the lower reduction potential, so it is oxidized, and oxidation occurs at the anode."),
            ("Which metal is the cathode?", hi[1], f"{hi[1]}'s ion has the higher reduction potential, so it is reduced, and reduction occurs at the cathode."),
            ("Which species is oxidized?", f"{lo[1]}(s)", f"{lo[1]} has the lower reduction potential, so the metal is oxidized."),
            ("Which species is reduced?", hi[0].split("(aq)")[0] + "(aq)", f"The half-reaction with the higher E° runs as a reduction.")])
        opts = [lo[1], hi[1]] if "metal" in ask else [f"{lo[1]}(s)", f"{hi[1]}(s)", hi[0].split("(aq)")[0] + "(aq)", lo[0].split("(aq)")[0] + "(aq)"]
        wrong = [(o, "The half-reaction with the higher E° is the reduction (cathode); the other runs in reverse (anode).") for o in opts if o != right]
        if "metal" in ask:
            wrong += [("Neither; the salt bridge is the anode" if "anode" in ask else "Neither; the salt bridge is the cathode", "The salt bridge only carries ions to balance charge."),
                      ("Both, depending on the time elapsed", "The roles are fixed by the reduction potentials.")]
        return text(rng, f"A galvanic cell is built from {hi[1]} and {lo[1]} electrodes in solutions of their ions. "
                         f"Based on the table, {ask[0].lower() + ask[1:]}", right, wrong,
                    stim=stim, sub="cell_roles", tags=["electrochemistry", "galvanic"], why=why)
    dg = round(-2 * 96500 * e / 1000)
    return q(rng, f"A galvanic cell built from {hi[1]} and {lo[1]} electrodes has E°cell = {e:.2f} V, and two moles "
                  f"of electrons are transferred per mole of reaction. What is ΔG° for the cell reaction? "
                  f"(F = 96,500 C/mol e⁻)", dg, "kJ",
             [(-dg, "A positive E° corresponds to a negative ΔG°."), (round(dg / 2), "Include n = 2 moles of electrons."),
              (dg * 1000, "Convert joules to kilojoules.")],
             stim=stim, sub="free_energy_cell", tags=["electrochemistry", "gibbs"],
             why=f"ΔG° = −nFE° = −(2)(96,500)({e:.2f}) = {-2 * 96500 * e:,.0f} J ≈ {dg} kJ.".replace("-", "−"))


PLATING = [("Cu²⁺", "copper", 2, 64), ("Ag⁺", "silver", 1, 108), ("Zn²⁺", "zinc", 2, 65), ("Al³⁺", "aluminum", 3, 27),
           ("Ni²⁺", "nickel", 2, 59), ("Au³⁺", "gold", 3, 197)]
CHARGE = [(9.65, 1000, 0.1), (9.65, 2000, 0.2), (19.3, 2500, 0.5), (9.65, 10000, 1), (1.93, 5000, 0.1), (96.5, 1000, 1),
          (4.825, 2000, 0.1), (19.3, 1000, 0.2), (9.65, 3000, 0.3), (9.65, 6000, 0.6)]


def te_electrolysis(rng, d):
    """Electrolysis and Faraday's constant."""
    amps, secs, mol_e = rng.choice(CHARGE)
    ion, metal, n, mm = rng.choice(PLATING)
    given = f"A current of {amps} A flows for {secs:,} s"
    if d == "easy":
        return q(rng, f"{given}. How many moles of electrons pass through the circuit? (F = 96,500 C/mol e⁻)", mol_e, "mol",
                 [(amps * secs, "That is the charge in coulombs; divide by Faraday's constant."), (mol_e * 10, "Check the powers of ten."),
                  (mol_e / 10, "Check the powers of ten.")],
                 sub="electrolysis", tags=["electrochemistry", "electrolysis"],
                 why=f"Charge = It = ({amps})({secs:,}) = {dec(amps * secs)} C, and {dec(amps * secs)}/96,500 = {dec(mol_e)} mol e⁻.")
    if d == "medium":
        return q(rng, f"{given} through a solution containing {ion}. How many moles of {metal} are deposited? "
                      f"(F = 96,500 C/mol e⁻)", mol_e / n, "mol",
                 [(mol_e if n > 1 else mol_e / 2, f"Each {ion} ion needs {n} electron{'s' if n > 1 else ''}."), (mol_e * n if n > 1 else mol_e * 2, "Divide the moles of electrons by the charge on the ion."),
                  (mol_e / (n + 1), f"Each {ion} ion needs {n} electron{'s' if n > 1 else ''}.")],
                 sub="electrolysis", tags=["electrochemistry", "electrolysis"],
                 why=f"{dec(amps * secs)} C ÷ 96,500 = {dec(mol_e)} mol e⁻. Each {ion} needs {n} e⁻, so {dec(mol_e)}/{n} = "
                     f"{dec(mol_e / n, 4)} mol of {metal}.")
    mass = mol_e / n * mm
    return q(rng, f"{given} through a solution containing {ion}. What mass of {metal} is deposited? "
                  f"(F = 96,500 C/mol e⁻; molar mass of {metal} = {mm} g/mol)", mass, "g",
             [(mol_e * mm if n > 1 else mass / 2, f"Each {ion} ion needs {n} electron{'s' if n > 1 else ''}."), (mol_e * n * mm if n > 1 else mass * 2, "Divide the moles of electrons by the charge on the ion."),
              (mol_e / n, "That is the number of moles; multiply by the molar mass.")],
             sub="electrolysis", tags=["electrochemistry", "electrolysis"],
             why=f"{dec(mol_e)} mol e⁻ ÷ {n} = {dec(mol_e / n, 4)} mol {metal}; × {mm} g/mol = {dec(mass, 3)} g.")


_TE_CONCEPTS = {
    "easy": [
        Item("In any electrochemical cell, which process occurs at the anode?", "Oxidation",
             [("Reduction", "Reduction occurs at the cathode."), ("Neutralization", "Electrodes carry out redox half-reactions."),
              ("Precipitation", "Electrodes carry out redox half-reactions.")],
             "Oxidation always occurs at the anode and reduction at the cathode."),
        Item("In a galvanic cell, in which direction do electrons flow through the external wire?",
             "From the anode to the cathode",
             [("From the cathode to the anode", "Electrons are released at the anode."),
              ("Through the salt bridge", "Ions, not electrons, move through the salt bridge."),
              ("In both directions equally", "There is a net flow from anode to cathode.")],
             "Electrons released by oxidation at the anode travel through the wire to the cathode."),
        Item("A reaction has ΔG° < 0. Which statement is correct?", "It is thermodynamically favorable under standard conditions",
             [("It must be fast", "ΔG says nothing about rate."), ("It must be exothermic", "An endothermic reaction can have ΔG < 0 if ΔS is large and positive."),
              ("Its equilibrium constant is less than 1", "ΔG° < 0 corresponds to K > 1.")],
             "A negative ΔG° means products are favored at equilibrium; it does not tell how fast equilibrium is reached."),
        Item("What is the purpose of the salt bridge in a galvanic cell?",
             "It lets ions move between the half-cells to keep each solution electrically neutral",
             [("It carries electrons between the half-cells", "Electrons travel through the wire."),
              ("It supplies the energy for the reaction", "The redox reaction itself releases the energy."),
              ("It prevents any reaction from occurring", "Without it the cell quickly stops working.")],
             "Ion flow through the salt bridge balances the charge that builds up as electrons move."),
    ],
    "medium": [
        Item("For a reaction at 25°C, K is much greater than 1. What are the signs of ΔG° and E°cell?",
             "ΔG° is negative and E°cell is positive",
             [("ΔG° is positive and E°cell is negative", "That corresponds to K < 1."),
              ("Both are positive", "ΔG° and E° have opposite signs."), ("Both are negative", "ΔG° and E° have opposite signs.")],
             "ΔG° = −RT ln K = −nFE°: K > 1 gives ΔG° < 0 and E° > 0."),
        Item("How does an electrolytic cell differ from a galvanic cell?",
             "It uses an external power source to drive a reaction that is not thermodynamically favorable",
             [("Oxidation occurs at its cathode", "Oxidation is at the anode in both types of cell."),
              ("It produces electrical energy from a favorable reaction", "That describes a galvanic cell."),
              ("It involves no transfer of electrons", "Both cells involve redox reactions.")],
             "Electrolysis consumes electrical energy to force a reaction with ΔG > 0."),
        Item("Diamond converting to graphite at room temperature has ΔG° < 0, yet diamonds do not visibly "
             "change. Why?", "The activation energy is so high that the reaction is extremely slow",
             [("The reaction is not thermodynamically favorable", "ΔG° < 0 means it is favorable."),
              ("The reaction is at equilibrium", "It is far from equilibrium but kinetically hindered."),
              ("Entropy forbids the change", "The overall free-energy change is favorable.")],
             "The process is under kinetic control: favorable, but far too slow to observe."),
        Item("As a galvanic cell operates, the concentrations of its reactants fall and those of its products "
             "rise. What happens to the cell voltage?", "It decreases, reaching zero at equilibrium",
             [("It increases", "The reaction moves toward equilibrium, reducing the driving force."),
              ("It stays at E°cell", "E°cell applies only at standard concentrations."),
              ("It becomes negative immediately", "It falls gradually toward zero.")],
             "As Q rises toward K the driving force shrinks; at equilibrium the cell is 'dead' and E = 0."),
    ],
    "hard": [
        Item("A galvanic cell has the reaction Zn(s) + Cu²⁺(aq) → Zn²⁺(aq) + Cu(s). How does increasing [Cu²⁺] "
             "above 1 M affect the cell voltage?", "The voltage increases, because Q becomes smaller than 1",
             [("The voltage decreases, because Q becomes larger", "Cu²⁺ is a reactant, so raising it lowers Q."),
              ("The voltage is unchanged, because E° is a constant", "E° is constant, but the actual voltage depends on Q."),
              ("The voltage drops to zero", "Zero voltage occurs only at equilibrium.")],
             "Raising a reactant's concentration lowers Q, moving the cell further from equilibrium and raising its voltage."),
        Item("A reaction is endothermic and is thermodynamically favorable at high temperature. What must be "
             "true of its entropy change?", "ΔS is positive",
             [("ΔS is negative", "Then ΔG = ΔH − TΔS would be positive at every temperature."),
              ("ΔS is zero", "Then ΔG would equal ΔH, which is positive."),
              ("Nothing can be concluded about ΔS", "The sign of ΔS follows from ΔG = ΔH − TΔS.")],
             "With ΔH > 0, ΔG can be negative only if −TΔS is negative and large, which requires ΔS > 0."),
        Item("The same amount of charge is passed through solutions of AgNO₃ and CuSO₄. How do the moles of "
             "metal deposited compare?", "Twice as many moles of silver as of copper are deposited",
             [("Equal moles of each are deposited", "Cu²⁺ needs two electrons per atom; Ag⁺ needs one."),
              ("Twice as many moles of copper as of silver are deposited", "The ion with the smaller charge gives more atoms per electron."),
              ("No silver is deposited", "Ag⁺ is readily reduced.")],
             "Each Ag⁺ needs one electron and each Cu²⁺ needs two, so the same charge deposits twice as many moles of Ag."),
        Item("For a certain reaction, ΔG° = +20 kJ/mol. Which statement about the reaction mixture is correct?",
             "At equilibrium, reactants are favored, but some products still form",
             [("No products can form at all", "K is small but not zero."),
              ("The reaction can never occur under any conditions", "Changing concentrations can make ΔG negative even when ΔG° is positive."),
              ("At equilibrium, products are favored", "ΔG° > 0 corresponds to K < 1.")],
             "ΔG° > 0 means K < 1: the equilibrium mixture is mostly reactants, with a small amount of products."),
    ],
}
te_concepts = authored("te_concepts", "electrochemistry_concepts", _TE_CONCEPTS, tags=["electrochemistry", "concept"])


# --------------------------------------------------------------------------- further topic families

_SUBD = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
CATIONS = [("sodium", "Na", 1), ("magnesium", "Mg", 2), ("aluminum", "Al", 3), ("calcium", "Ca", 2), ("potassium", "K", 1),
           ("lithium", "Li", 1), ("barium", "Ba", 2)]
ANIONS = [("chlorine", "chloride", "Cl", 1), ("oxygen", "oxide", "O", 2), ("nitrogen", "nitride", "N", 3),
          ("sulfur", "sulfide", "S", 2), ("bromine", "bromide", "Br", 1), ("fluorine", "fluoride", "F", 1)]
POLYATOMIC = [("calcium nitrate", "Ca(NO₃)₂", ["CaNO₃", "Ca₂NO₃", "Ca(NO₃)₃"]), ("aluminum sulfate", "Al₂(SO₄)₃", ["AlSO₄", "Al₃(SO₄)₂", "Al(SO₄)₃"]),
              ("sodium carbonate", "Na₂CO₃", ["NaCO₃", "Na(CO₃)₂", "Na₃CO₃"]), ("ammonium sulfate", "(NH₄)₂SO₄", ["NH₄SO₄", "NH₄(SO₄)₂", "(NH₄)₃SO₄"]),
              ("magnesium hydroxide", "Mg(OH)₂", ["MgOH", "Mg₂OH", "MgOH₂"]), ("potassium phosphate", "K₃PO₄", ["KPO₄", "K(PO₄)₃", "K₂PO₄"]),
              ("calcium phosphate", "Ca₃(PO₄)₂", ["CaPO₄", "Ca₂(PO₄)₃", "Ca₃PO₄"]), ("aluminum hydroxide", "Al(OH)₃", ["AlOH", "Al₃OH", "AlOH₃"]),
              ("ammonium phosphate", "(NH₄)₃PO₄", ["NH₄PO₄", "NH₄(PO₄)₃", "(NH₄)₂PO₄"]), ("barium nitrate", "Ba(NO₃)₂", ["BaNO₃", "Ba₂NO₃", "Ba(NO₃)₃"]),
              ("sodium sulfate", "Na₂SO₄", ["NaSO₄", "Na(SO₄)₂", "Na₃SO₄"]), ("magnesium nitrate", "Mg(NO₃)₂", ["MgNO₃", "Mg₂NO₃", "Mg(NO₃)₃"])]


def _binary(m_sym, mc, x_sym, xc):
    from math import gcd
    g = gcd(mc, xc)
    a, b = xc // g, mc // g
    return m_sym + (str(a).translate(_SUBD) if a > 1 else "") + x_sym + (str(b).translate(_SUBD) if b > 1 else "")


def at_ions(rng, d):
    """Ion charges and formulas of ionic compounds."""
    if d == "easy":
        if rng.random() < 0.5:
            name, sym, c = rng.choice(CATIONS)
            right = f"{c}+"
            why = f"{name.capitalize()} loses its {c} valence electron{'s' if c > 1 else ''} to reach a noble-gas configuration."
        else:
            name, _, sym, c = rng.choice(ANIONS)
            right = f"{c}−"
            why = f"{name.capitalize()} gains {c} electron{'s' if c > 1 else ''} to complete its outer shell."
        return text(rng, f"What is the charge of the ion that {name} most commonly forms?", right,
                    [(o, "Count the electrons the atom must lose or gain to reach a noble-gas configuration.")
                     for o in ("1+", "2+", "3+", "1−", "2−", "3−") if o != right and o[0] in (right[0], str(4 - int(right[0])), "1", "2")][:4],
                    sub="ion_charges", tags=["atoms", "ions"], why=why)
    if d == "medium":
        (mn, ms, mc), (_, xn, xs, xc) = rng.choice(CATIONS), rng.choice(ANIONS)
        right = _binary(ms, mc, xs, xc)
        # sorted: the order of a set changes from run to run, and the content must not
        wrong = [w for w in sorted({ms + xs, _binary(ms, xc, xs, mc), ms + "₂" + xs, ms + xs + "₂", ms + "₂" + xs + "₃", ms + "₃" + xs + "₂", ms + xs + "₃"}) if w != right]
        rng.shuffle(wrong)
        return text(rng, f"What is the formula of {mn} {xn}?", right,
                    [(w, "The total positive charge must balance the total negative charge.") for w in wrong[:4]],
                    sub="ionic_formulas", tags=["atoms", "ions", "formulas"],
                    why=f"{ms} forms a {mc}+ ion and {xs} forms a {xc}− ion. The charges balance in {right}.")
    name, right, wrong = rng.choice(POLYATOMIC)
    return text(rng, f"What is the formula of {name}?", right,
                [(w, "Balance the charges, and put parentheses around a polyatomic ion that appears more than once.") for w in wrong],
                sub="ionic_formulas", tags=["atoms", "ions", "polyatomic"],
                why=f"The charges of the two ions balance in {right}.")


RESONANCE = [("NO₃⁻", 3, "4/3", "N–O"), ("O₃", 2, "3/2", "O–O"), ("CO₃²⁻", 3, "4/3", "C–O"), ("SO₂", 2, "3/2", "S–O"),
             ("benzene, C₆H₆", 2, "3/2", "C–C"), ("NO₂⁻", 2, "3/2", "N–O"), ("the formate ion, HCO₂⁻", 2, "3/2", "C–O"),
             ("SO₃", 3, "4/3", "S–O")]
NO_RESONANCE = ["H₂O", "CH₄", "NH₃", "HCN", "CCl₄", "N₂", "C₂H₆", "H₂S", "PCl₃", "CH₃OH"]


def bs_resonance(rng, d):
    """Resonance and average bond order."""
    sp, n, order, bond = rng.choice(RESONANCE)
    if d == "easy":
        return text(rng, "For which species must more than one equivalent Lewis structure be drawn (resonance)?", sp.split(", ")[-1],
                    [(w, "A single Lewis structure with only single bonds, or one fixed multiple bond, describes this species.") for w in rng.sample(NO_RESONANCE, 4)],
                    sub="resonance", tags=["lewis", "resonance"],
                    why=f"In {sp} a double bond can be drawn in {n} equivalent positions, so the real structure is an "
                        f"average of {n} resonance structures.")
    if d == "medium":
        return count(rng, f"Using structures that satisfy the octet rule, how many equivalent resonance structures "
                          f"can be drawn for {sp}?", n,
                     [(1, "The double bond can be placed in more than one equivalent position."), (n + 1, "Count the equivalent positions for the double bond."),
                      (n + 2, "Count the equivalent positions for the double bond.")],
                     sub="resonance", tags=["lewis", "resonance"],
                     why=f"The double bond can occupy {n} equivalent positions, giving {n} resonance structures.")
    return text(rng, f"In {sp}, all the {bond} bonds are the same length. What is the average {bond} bond order?", order,
                [(o, "Divide the total number of bonding pairs between these atoms by the number of bond positions.")
                 for o in ("1", "2", "4/3", "3/2", "5/3") if o != order],
                sub="resonance", tags=["lewis", "resonance", "bond_order"],
                why=f"Averaging the {n} resonance structures gives each {bond} bond an order of {order}: between a "
                    f"single and a double bond.")


_BS_CONCEPTS = {
    "easy": [
        Item("Why are metals good conductors of electricity?", "Their valence electrons are delocalized and free to move",
             [("Their ions are free to move through the solid", "In a solid metal the ions stay in place; the electrons move."),
              ("They contain polar covalent bonds", "Metallic bonding is not covalent."),
              ("Their atoms are far apart", "Metal atoms are closely packed.")],
             "A 'sea' of delocalized valence electrons carries charge through the metal."),
        Item("Why does solid sodium chloride not conduct electricity, although molten sodium chloride does?",
             "In the solid the ions are fixed in place; in the liquid they can move",
             [("The solid contains no ions", "The ions are present but locked in the lattice."),
              ("Melting creates free electrons", "Conduction in molten salts is by moving ions."),
              ("The solid is a molecular compound", "Sodium chloride is ionic.")],
             "Charge carriers must be mobile; the ions become mobile only when the lattice breaks down."),
        Item("Why can metals be hammered into sheets without shattering?",
             "Layers of atoms can slide past one another while the electron sea still holds them together",
             [("Their ionic bonds reform instantly", "Metals are not ionic."),
              ("Their molecules are small", "Metals are not made of molecules."),
              ("They have weak bonds", "Metallic bonds are strong but not directional.")],
             "Metallic bonding is non-directional, so shifting the atoms does not break it."),
        Item("Why are ionic crystals brittle?",
             "Shifting a layer brings ions of like charge together, and they repel",
             [("Their bonds are weak", "Ionic attractions are strong."),
              ("They contain delocalized electrons", "That describes metals."),
              ("Their molecules are held by dispersion forces", "Ionic solids are not molecular.")],
             "A small displacement lines up like charges, and the repulsion splits the crystal."),
    ],
    "medium": [
        Item("A graph shows the potential energy of two hydrogen atoms against the distance between their nuclei. "
             "What does the distance at the minimum of the curve represent?", "The bond length",
             [("The bond energy", "The bond energy is the depth of the minimum, not its position."),
              ("The distance at which the atoms stop interacting", "That is at very large separations, where the energy levels off."),
              ("The radius of one atom", "It is the distance between the two nuclei.")],
             "The atoms are most stable at the separation where the potential energy is lowest: the bond length."),
        Item("On a graph of potential energy against internuclear distance, molecule X has a deeper minimum than "
             "molecule Y. What does this show?", "The bond in X is stronger",
             [("The bond in X is longer", "Length is read from the position of the minimum, not its depth."),
              ("The bond in X is weaker", "A deeper well means more energy is needed to separate the atoms."),
              ("X has more electrons", "The curve does not show that.")],
             "The depth of the well is the energy needed to break the bond."),
        Item("Brass is made by replacing some copper atoms with zinc atoms of similar size. What kind of alloy is it?",
             "A substitutional alloy", [("An interstitial alloy", "That needs much smaller atoms that fit into the gaps."),
                                        ("An ionic compound", "Both elements are metals."),
                                        ("A molecular solid", "Alloys are metallic.")],
             "Atoms of similar radius take the place of host atoms in the lattice."),
        Item("Graphite conducts electricity but diamond does not. Why?",
             "Each carbon in graphite bonds to three others, leaving delocalized electrons within the layers",
             [("Graphite is a metal", "Graphite is a form of carbon, a nonmetal."),
              ("Diamond contains ions", "Diamond is a covalent network of carbon atoms."),
              ("Graphite has weaker covalent bonds", "The bonds within graphite's layers are very strong.")],
             "In diamond all four valence electrons are in localized bonds; in graphite one per atom is delocalized."),
    ],
    "hard": [
        Item("The C–Cl bond is longer than the C–F bond. Which statement explains this?",
             "Chlorine has a larger atomic radius than fluorine",
             [("Chlorine is more electronegative than fluorine", "Fluorine is the more electronegative."),
              ("The C–Cl bond is a double bond", "Both are single bonds."),
              ("Fluorine has more electron shells", "Chlorine has more shells.")],
             "Bond length grows with the sizes of the bonded atoms."),
        Item("Steel is harder than pure iron. What explains this?",
             "Small carbon atoms in the gaps between iron atoms make it harder for layers to slide",
             [("Carbon atoms replace iron atoms one for one", "Carbon is much smaller, so it fits between the iron atoms."),
              ("Carbon forms ionic bonds with iron", "The bonding remains metallic."),
              ("Carbon removes the delocalized electrons", "Steel still conducts electricity.")],
             "Steel is an interstitial alloy: the small atoms distort the lattice and block slipping."),
        Item("Silicon dioxide melts at about 1,700°C, but carbon dioxide sublimes at −78°C. Why?",
             "SiO₂ is a covalent network solid; CO₂ consists of separate molecules",
             [("The Si–O bond is ionic", "Si–O bonds are polar covalent."),
              ("CO₂ molecules are larger", "The difference is in the type of solid."),
              ("SiO₂ has stronger London dispersion forces", "Melting SiO₂ requires breaking covalent bonds.")],
             "Breaking covalent bonds throughout a network takes far more energy than separating molecules."),
        Item("As two atoms are pushed closer together than their bond length, the potential energy rises steeply. Why?",
             "Repulsion between the nuclei, and between the electron clouds, dominates",
             [("The attraction between the nuclei increases", "Nuclei repel each other."),
              ("The electrons leave the molecule", "The electrons remain."),
              ("The bond becomes ionic", "The type of bond does not change.")],
             "At short range the repulsions outweigh the attractions, raising the energy."),
    ],
}
bs_concepts = authored("bs_concepts", "bonding_properties", _BS_CONCEPTS, tags=["bonding", "concept"])


SOLUTES = [("NaCl", "ionic"), ("KNO₃", "ionic"), ("CH₃OH", "polar"), ("NH₃", "polar"), ("C₂H₅OH", "polar"), ("I₂", "nonpolar"),
           ("C₆H₁₄", "nonpolar"), ("CCl₄", "nonpolar"), ("C₈H₁₈", "nonpolar"), ("Br₂", "nonpolar"), ("glucose, C₆H₁₂O₆", "polar"),
           ("MgCl₂", "ionic"), ("HCl", "polar"), ("C₆H₆", "nonpolar"), ("CH₃COOH", "polar")]


def gs_solubility(rng, d):
    """Predicting solubility from intermolecular forces."""
    likes_water = [s for s, k in SOLUTES if k != "nonpolar"]
    nonpolar = [s for s, k in SOLUTES if k == "nonpolar"]
    if d == "easy":
        right = rng.choice(likes_water)
        return text(rng, "Which substance is most soluble in water?", right,
                    [(w, "Nonpolar substances attract water molecules only weakly.") for w in rng.sample(nonpolar, 3)],
                    sub="solubility", tags=["solutions", "imf"],
                    why=f"{right} is ionic or polar, so it forms strong attractions with polar water molecules.")
    if d == "medium":
        right = rng.choice([s for s in nonpolar if s != "C₆H₁₄"])      # not the solvent itself
        return text(rng, "Which substance is most soluble in hexane, C₆H₁₄, a nonpolar solvent?", right,
                    [(w, "Ionic and strongly polar substances attract each other far more than they attract hexane.") for w in rng.sample([s for s in likes_water], 3)],
                    sub="solubility", tags=["solutions", "imf"],
                    why=f"{right} is nonpolar, so London dispersion forces with hexane replace similar forces in the pure substances.")
    solute, kind = rng.choice([s for s in SOLUTES if s[0] not in ("C₆H₁₄",)])
    if kind == "nonpolar":
        return text(rng, f"Why is {solute} much more soluble in hexane than in water?",
                    f"{solute} is nonpolar and cannot replace the strong hydrogen bonds between water molecules",
                    [(f"{solute} reacts chemically with water", "Dissolving here is a physical process."),
                     (f"{solute} forms hydrogen bonds with hexane", "Hexane has no O–H, N–H or F–H bonds."),
                     ("Hexane molecules are smaller than water molecules", "Hexane molecules are larger; polarity is what matters.")],
                    sub="solubility", tags=["solutions", "imf"],
                    why="Dissolving in water would break strong water–water hydrogen bonds and replace them with weak "
                        "dispersion forces; in hexane, similar dispersion forces replace one another.")
    force = "ion–dipole attractions" if kind == "ionic" else "hydrogen bonds or dipole–dipole attractions"
    return text(rng, f"Why is {solute} much more soluble in water than in hexane?",
                f"It forms strong {force} with water but only weak dispersion forces with hexane",
                [("Water molecules are smaller than hexane molecules", "Polarity, not size, decides this."),
                 (f"{solute} is nonpolar, like water", "Water is polar."),
                 ("Hexane reacts with it to form a precipitate", "No reaction is involved.")],
                sub="solubility", tags=["solutions", "imf"],
                why=f"The {force} with water compensate for separating the solute particles; hexane offers nothing comparable.")


def rx_yield(rng, d):
    """Theoretical, actual and percent yield."""
    if d == "easy":
        theo, pct = rng.choice([20, 25, 40, 50, 80, 120]), rng.choice([50, 60, 75, 80, 90])
        return q(rng, f"A reaction has a theoretical yield of {theo} g, but only {dec(theo * pct / 100)} g of product is "
                      f"collected. What is the percent yield?", pct, "%",
                 [(100 - pct, "Percent yield is actual ÷ theoretical, not the shortfall."), (round(10000 / pct, 1), "Divide the actual yield by the theoretical yield."),
                  (theo * pct / 100 if theo * pct / 100 != pct else pct / 2, "Divide by the theoretical yield and multiply by 100.")],
                 sub="percent_yield", tags=["reactions", "yield"],
                 why=f"Percent yield = actual/theoretical × 100 = {dec(theo * pct / 100)}/{theo} × 100 = {pct}%.")
    eq, reacts, prods = rng.choice(STOICH)
    (a, ca, _), (b, cb, _) = rng.choice(reacts), rng.choice(prods)
    t, pct = rng.choice([1, 2, 4, 5]), rng.choice([50, 60, 75, 80])
    if d == "medium":
        return q(rng, f"For the reaction {eq}, {dec(ca * t)} mol of {a} reacts and {dec(cb * t * pct / 100)} mol of {b} is "
                      f"collected. What is the percent yield of {b}?", pct, "%",
                 [(100 - pct, "Divide the actual amount by the theoretical amount."), (round(100 * cb * t * pct / 100 / (ca * t), 1) if ca != cb else pct / 2, "Find the theoretical yield with the mole ratio first."),
                  (100, "Less product was collected than the equation predicts.")],
                 sub="percent_yield", tags=["reactions", "yield", "stoichiometry"],
                 why=f"Theoretical yield = {dec(ca * t)} × {cb}/{ca} = {dec(cb * t)} mol. Percent yield = "
                     f"{dec(cb * t * pct / 100)}/{dec(cb * t)} × 100 = {pct}%.")
    want = cb * t * pct / 100
    return q(rng, f"For the reaction {eq}, the yield of {b} is known to be {pct}%. How many moles of {a} are needed to "
                  f"collect {dec(want)} mol of {b}?", ca * t, "mol",
             [(want * ca / cb, "That ignores the yield: more reactant is needed because some product is lost."),
              (ca * t * pct / 100, "A yield below 100% means more reactant, not less."), (cb * t, "Convert to the reactant with the mole ratio.")],
             sub="percent_yield", tags=["reactions", "yield", "stoichiometry"],
             why=f"Theoretical yield needed = {dec(want)}/{pct / 100:g} = {dec(cb * t)} mol of {b}, which requires "
                 f"{dec(cb * t)} × {ca}/{cb} = {dec(ca * t)} mol of {a}.")


# (solutions mixed, precipitate, the soluble product)
PRECIP = [("AgNO₃ and NaCl", "AgCl", "NaNO₃"), ("BaCl₂ and Na₂SO₄", "BaSO₄", "NaCl"), ("Pb(NO₃)₂ and KI", "PbI₂", "KNO₃"),
          ("CaCl₂ and Na₂CO₃", "CaCO₃", "NaCl"), ("FeCl₃ and NaOH", "Fe(OH)₃", "NaCl"), ("Cu(NO₃)₂ and NaOH", "Cu(OH)₂", "NaNO₃"),
          ("AgNO₃ and K₂CrO₄", "Ag₂CrO₄", "KNO₃"), ("MgSO₄ and NaOH", "Mg(OH)₂", "Na₂SO₄"), ("Pb(NO₃)₂ and Na₂SO₄", "PbSO₄", "NaNO₃"),
          ("AgNO₃ and KBr", "AgBr", "KNO₃"), ("BaCl₂ and K₂CO₃", "BaCO₃", "KCl")]
NO_PRECIP = ["NaCl and KNO₃", "NH₄Cl and NaNO₃", "KBr and NaNO₃", "LiCl and K₂SO₄", "NaOH and KCl", "HCl and NaNO₃",
             "KNO₃ and NH₄Br", "Na₂SO₄ and KCl"]


def rx_precipitate(rng, d):
    """Predicting precipitates."""
    if d == "hard":
        mix, solid, _ = rng.choice(PRECIP)
        return text(rng, "Which pair of aqueous solutions forms a precipitate when mixed?", mix,
                    [(w, "All the possible products of this pair are soluble.") for w in rng.sample(NO_PRECIP, 3)],
                    sub="precipitation", tags=["reactions", "precipitation"],
                    why=f"{mix} give insoluble {solid}. Compounds of Na⁺, K⁺, NH₄⁺ and NO₃⁻ are soluble.")
    if d == "medium" and rng.random() < 0.3:
        mix = rng.choice(NO_PRECIP)
        others = rng.sample([p[1] for p in PRECIP], 3)
        return text(rng, f"Which precipitate, if any, forms when aqueous solutions of {mix} are mixed?", "No precipitate forms",
                    [(o, "Check whether that compound's ions are even present, and whether the possible products are soluble.") for o in others],
                    sub="precipitation", tags=["reactions", "precipitation"],
                    why="Every combination of these ions is soluble (compounds of Na⁺, K⁺, NH₄⁺ and NO₃⁻ dissolve), so the ions stay in solution.")
    mix, solid, soluble = rng.choice(PRECIP)
    other = rng.choice([p[1] for p in PRECIP if p[1] != solid])
    return text(rng, f"Which precipitate, if any, forms when aqueous solutions of {mix} are mixed?", solid,
                [(soluble, "That product is soluble, so its ions stay in solution."), ("No precipitate forms", "One of the possible products is insoluble."),
                 (other, "That compound's ions are not all present in this mixture.")],
                sub="precipitation", tags=["reactions", "precipitation"],
                why=f"Swapping partners gives {solid} and {soluble}. {soluble} is soluble; {solid} is not, so it precipitates.")


MECH_NAMES = [("A", "B", "C", "D", "E"), ("X", "Y", "Z", "W", "V"), ("NO₂", "F₂", "NO₂F", "F", "—"), ("M", "N", "Q", "R", "T")]


def ki_mechanism(rng, d):
    """Reading a two-step mechanism."""
    a, b, c, dd, e = rng.choice([n for n in MECH_NAMES if n[4] != "—"])
    pattern = rng.choice([1, 2, 3])
    if pattern == 1:
        steps = (f"Step 1 (slow): {a} + {b} → {c}", f"Step 2 (fast): {c} + {b} → {dd}")
        overall, rate, inter = f"{a} + 2{b} → {dd}", f"rate = k[{a}][{b}]", c
        wrong_rates = [f"rate = k[{a}][{b}]²", f"rate = k[{c}][{b}]", f"rate = k[{a}]"]
        wrong_overall = [f"{a} + {b} → {dd}", f"{a} + {b} → {c}", f"{c} + {b} → {dd}"]
    elif pattern == 2:
        steps = (f"Step 1 (slow): 2{a} → {c}", f"Step 2 (fast): {c} + {b} → {dd}")
        overall, rate, inter = f"2{a} + {b} → {dd}", f"rate = k[{a}]²", c
        wrong_rates = [f"rate = k[{a}]²[{b}]", f"rate = k[{c}][{b}]", f"rate = k[{a}]"]
        wrong_overall = [f"{a} + {b} → {dd}", f"2{a} → {c}", f"2{a} + {b} → {c} + {dd}"]
    else:
        steps = (f"Step 1 (slow): {a} → {c} + {dd}", f"Step 2 (fast): {c} + {b} → {e}")
        overall, rate, inter = f"{a} + {b} → {dd} + {e}", f"rate = k[{a}]", c
        wrong_rates = [f"rate = k[{a}][{b}]", f"rate = k[{c}][{b}]", f"rate = k[{a}]²"]
        wrong_overall = [f"{a} → {c} + {dd}", f"{a} + {b} → {e}", f"{a} + {b} + {c} → {dd} + {e}"]
    mech = f"A reaction is proposed to occur by this mechanism. {steps[0]}. {steps[1]}. "
    if d == "easy":
        others = [x for x in (a, b, dd, e if pattern == 3 else a) if x != inter]
        return text(rng, mech + "Which species is a reaction intermediate?", inter,
                    [(o, "An intermediate is produced in one step and consumed in a later one.") for o in dict.fromkeys(others)]
                    + [("There is no intermediate", "One species is formed and then used up.")],
                    sub="mechanisms", tags=["kinetics", "mechanism"],
                    why=f"{inter} is formed in step 1 and consumed in step 2, so it does not appear in the overall equation.")
    if d == "medium":
        return text(rng, mech + "Which rate law is consistent with this mechanism?", rate,
                    [(w, "The rate law comes from the reactants of the slow step, each raised to its coefficient there.") for w in wrong_rates],
                    sub="mechanisms", tags=["kinetics", "mechanism", "rate_law"],
                    why=f"The slow step sets the rate, and for an elementary step the orders equal its coefficients: {rate}.")
    return text(rng, mech + "What is the overall balanced equation for the reaction?", overall,
                [(w, "Add the steps and cancel any species that appears on both sides.") for w in wrong_overall],
                sub="mechanisms", tags=["kinetics", "mechanism"],
                why=f"Adding the two steps and canceling the intermediate {inter} gives {overall}.")


PHASES = [("water", "H₂O", 18, 6.0, 41), ("ethanol", "C₂H₅OH", 46, 5.0, 39), ("benzene", "C₆H₆", 78, 10, 31), ("ammonia", "NH₃", 17, 5.7, 23)]


def th_phase(rng, d):
    """Heat involved in phase changes."""
    name, formula, mm, fus, vap = rng.choice(PHASES)
    n = rng.choice([0.5, 1.5, 2, 2.5, 3, 4])
    melting = rng.random() < 0.5
    dh, word, label = (fus, "melt", "fusion") if melting else (vap, "vaporize", "vaporization")
    if d == "easy":
        return q(rng, f"How much heat is needed to {word} {n} mol of {name} at its {'melting' if melting else 'boiling'} "
                      f"point? (Molar heat of {label} = {dh} kJ/mol)", n * dh, "kJ",
                 [(dh, "That is the heat for one mole."), (dh / n, "Multiply the moles by the molar heat."),
                  (n * (vap if melting else fus), "Use the heat of " + label + ", not the other phase change.")],
                 sub="phase_changes", tags=["thermochemistry", "phase_change"],
                 why=f"q = nΔH = ({n})({dh}) = {dec(n * dh)} kJ. The temperature does not change during the phase change.")
    if d == "medium":
        return q(rng, f"How much heat is needed to {word} {dec(n * mm)} g of {name}, {formula}, at its "
                      f"{'melting' if melting else 'boiling'} point? (Molar mass = {mm} g/mol; molar heat of {label} = "
                      f"{dh} kJ/mol)", n * dh, "kJ",
                 [(n * mm * dh, "Convert grams to moles first."), (dh, "That is the heat for one mole."),
                  (n * mm / dh, "q = moles × molar heat.")],
                 sub="phase_changes", tags=["thermochemistry", "phase_change"],
                 why=f"n = {dec(n * mm)}/{mm} = {dec(n)} mol, so q = ({dec(n)})({dh}) = {dec(n * dh)} kJ.")
    mass, t0 = rng.choice([18, 36, 90]), rng.choice([20, 40, 50, 60, 80])
    warm = mass * 4.2 * (100 - t0) / 1000
    boil = mass / 18 * 41
    return q(rng, f"How much heat is needed to warm {mass} g of water from {t0}°C to 100°C and then vaporize all of it? "
                  f"(Specific heat of water = 4.2 J/(g·°C); molar mass = 18 g/mol; molar heat of vaporization = "
                  f"41 kJ/mol)", warm + boil, "kJ",
             [(boil, "Include the heat needed to warm the water to its boiling point."), (warm, "Include the heat needed to vaporize the water."),
              (warm * 1000 + boil, "Convert the warming step from joules to kilojoules before adding.")],
             sub="phase_changes", tags=["thermochemistry", "phase_change", "heating_curve"],
             why=f"Warming: ({mass})(4.2)({100 - t0}) = {dec(warm * 1000)} J = {dec(warm, 3)} kJ. Vaporizing: "
                 f"({dec(mass / 18)} mol)(41) = {dec(boil)} kJ. Total ≈ {dec(warm + boil, 1)} kJ.")


def eq_magnitude(rng, d):
    """Interpreting and computing equilibrium constants."""
    if d == "easy":
        n = rng.choice([-30, -18, -12, -9, -6, 5, 8, 10, 15, 25])
        mant = rng.choice([1.2, 2.5, 4.0, 6.3])
        right = ("Products are strongly favored at equilibrium" if n > 0 else "Reactants are strongly favored at equilibrium")
        return text(rng, f"For a certain reaction, K = {sci(mant, n)}. Which statement describes the equilibrium mixture?",
                    right,
                    [("Reactants are strongly favored at equilibrium" if n > 0 else "Products are strongly favored at equilibrium", "K is products over reactants: a large K means mostly products."),
                     ("Reactants and products are present in equal amounts", "That would need K near 1 (and suitable stoichiometry)."),
                     ("The reaction is very fast", "K says nothing about rate.")],
                    sub="k_magnitude", tags=["equilibrium", "k_magnitude"],
                    why=f"K is {'much greater' if n > 0 else 'much less'} than 1, so the equilibrium lies far toward the "
                        f"{'products' if n > 0 else 'reactants'}.")
    if d == "medium":
        vol = rng.choice([2, 0.5, 4])
        ca, cb = rng.choice([(0.2, 0.4), (0.1, 0.2), (0.5, 1), (0.25, 0.5), (0.4, 0.2), (1, 2), (0.9, 0.6)])
        k = round(cb * cb / ca, 4)
        return q(rng, f"At equilibrium, a {vol} L flask contains {dec(ca * vol, 3)} mol of A and {dec(cb * vol, 3)} mol of B "
                      f"for the reaction A(g) ⇌ 2B(g). What is K, in terms of concentrations?", k, "",
                 [(round((cb * vol) ** 2 / (ca * vol), 4), "Convert moles to concentrations by dividing by the volume."),
                  (round(cb / ca, 4), "Square [B], because its coefficient is 2."), (round(ca / (cb * cb), 4), "K is products over reactants.")],
                 sub="k_calculation", tags=["equilibrium", "k_calculation"],
                 why=f"[A] = {dec(ca, 3)} M and [B] = {dec(cb, 3)} M, so K = ({dec(cb, 3)})²/{dec(ca, 3)} = {dec(k, 4)}.")
    pa, pb = rng.choice([(0.5, 2), (2, 4), (0.25, 1), (4, 2), (1, 3), (0.5, 0.5), (2, 1), (1.5, 3)])
    kp = round(pb * pb / pa, 4)
    return q(rng, f"For the reaction A(g) ⇌ 2B(g), the equilibrium partial pressures are {pa} atm for A and {pb} atm "
                  f"for B. What is K_p?", kp, "",
             [(round(pb / pa, 4), "Square the partial pressure of B."), (round(pa / (pb * pb), 4), "K_p is products over reactants."),
              (round(2 * pb / pa, 4), "The coefficient is an exponent, not a multiplier.")],
             sub="k_calculation", tags=["equilibrium", "kp"],
             why=f"K_p = (P_B)²/P_A = ({pb})²/{pa} = {dec(kp, 4)}.")


KSP_VALUES = [("AgCl", 1.8, -10), ("AgBr", 5.0, -13), ("AgI", 8.5, -17), ("BaSO₄", 1.1, -10), ("CaCO₃", 3.3, -9),
              ("PbSO₄", 2.5, -8), ("CuS", 6.0, -37), ("ZnS", 2.0, -25), ("CaSO₄", 4.9, -5)]
ACID_EFFECT = [("Mg(OH)₂", True, "H⁺ reacts with OH⁻, removing a product of the dissolving equilibrium"),
               ("CaCO₃", True, "H⁺ reacts with CO₃²⁻, removing a product of the dissolving equilibrium"),
               ("CaF₂", True, "H⁺ reacts with F⁻, the conjugate base of the weak acid HF"),
               ("Fe(OH)₃", True, "H⁺ reacts with OH⁻, removing a product of the dissolving equilibrium"),
               ("AgCl", False, "Cl⁻ is the conjugate base of a strong acid and does not react with H⁺"),
               ("PbI₂", False, "I⁻ is the conjugate base of a strong acid and does not react with H⁺"),
               ("AgBr", False, "Br⁻ is the conjugate base of a strong acid and does not react with H⁺"),
               ("ZnS", True, "H⁺ reacts with S²⁻, removing a product of the dissolving equilibrium"),
               ("Al(OH)₃", True, "H⁺ reacts with OH⁻, removing a product of the dissolving equilibrium")]


def eq_solubility(rng, d):
    """Comparing solubilities; the effects of pH and common ions."""
    if d == "easy":
        salts = rng.sample(KSP_VALUES, 4)
        stim = table("Solubility-product constants at 25°C", ["Salt", "Ksp"], [[s, sci(a, n)] for s, a, n in salts])
        most = rng.random() < 0.5
        best = (max if most else min)(salts, key=lambda s: s[1] * 10.0 ** s[2])
        return text(rng, f"Each salt in the table dissolves to give one cation and one anion. Which is the "
                         f"{'most' if most else 'least'} soluble in water?", best[0],
                    [(s[0], "For salts of the same type, a larger Ksp means a greater solubility.") for s in salts if s is not best],
                    stim=stim, sub="ksp", tags=["equilibrium", "ksp"], qtype="data_interpretation",
                    why=f"These salts all have Ksp = s², so solubility rises with Ksp. {best[0]} has the "
                        f"{'largest' if most else 'smallest'} Ksp.")
    if d == "medium":
        salt, up, why = rng.choice(ACID_EFFECT)
        right = "It increases" if up else "It stays about the same"
        return text(rng, f"What happens to the solubility of {salt} when a strong acid is added to the solution?", right,
                    [("It stays about the same" if up else "It increases", "Ask whether the anion reacts with H⁺."),
                     ("It decreases", "Acid does not add a common ion here."), ("It drops to zero", "Some of the salt always dissolves.")],
                    sub="solubility_ph", tags=["equilibrium", "ksp", "ph"],
                    why=f"{why[0].upper() + why[1:]}, so the solubility {'increases' if up else 'is essentially unchanged'}.")
    a, n, k = rng.choice([1.8, 5.0, 2.0, 4.0, 1.0]), rng.randint(8, 14), rng.choice([1, 2])
    salt = rng.choice(["AgX", "MX", "CuY"])
    return text(rng, f"A salt {salt} dissolves to give one cation and one anion, with Ksp = {sci(a, -n)}. What is its "
                     f"molar solubility in a solution that already contains {dec(10 ** -k, 2)} M of the anion?",
                f"{sci(a, -n + k)} M",
                [(f"{sci(a, -n)} M", "Divide Ksp by the concentration of the common ion."), (f"{sci(a, -n - k)} M", "Divide by the common-ion concentration, do not multiply."),
                 (f"{sci(round(a ** 0.5, 1), -n // 2)} M", "That is the solubility in pure water (roughly); the common ion lowers it.")],
                sub="common_ion", tags=["equilibrium", "ksp", "common_ion"],
                why=f"Ksp = s × {dec(10 ** -k, 2)}, so s = {sci(a, -n)}/{dec(10 ** -k, 2)} = {sci(a, -n + k)} M.")


# (salt, classification, the ion that reacts with water, its role, the spectator ion)
SALTS_PH = [("NaCl", "Neutral", None, None, None), ("KNO₃", "Neutral", None, None, None), ("KBr", "Neutral", None, None, None),
            ("LiClO₄", "Neutral", None, None, None), ("NH₄Cl", "Acidic", "NH₄⁺", "donates a proton to water", "Cl⁻"),
            ("NH₄NO₃", "Acidic", "NH₄⁺", "donates a proton to water", "NO₃⁻"), ("NH₄Br", "Acidic", "NH₄⁺", "donates a proton to water", "Br⁻"),
            ("NaF", "Basic", "F⁻", "accepts a proton from water", "Na⁺"), ("CH₃COONa", "Basic", "CH₃COO⁻", "accepts a proton from water", "Na⁺"),
            ("Na₂CO₃", "Basic", "CO₃²⁻", "accepts a proton from water", "Na⁺"), ("KCN", "Basic", "CN⁻", "accepts a proton from water", "K⁺"),
            ("NaNO₂", "Basic", "NO₂⁻", "accepts a proton from water", "Na⁺"), ("NaHCO₃", "Basic", "HCO₃⁻", "accepts a proton from water", "Na⁺"),
            ("AlCl₃", "Acidic", "hydrated Al³⁺", "donates a proton to water", "Cl⁻")]


def ab_salts(rng, d):
    """Acid-base properties of salt solutions."""
    if d == "easy":
        salt, kind, ion, role, _ = rng.choice(SALTS_PH)
        why = ("Both ions come from a strong acid and a strong base, so neither reacts with water." if ion is None
               else f"The ion {ion} {role}.")
        return text(rng, f"Is an aqueous solution of {salt} acidic, basic or neutral?", kind,
                    [(o, "Ask whether either ion is the conjugate of a weak acid or a weak base.") for o in ("Acidic", "Basic", "Neutral") if o != kind]
                    + [("It cannot be predicted from the formula", "The parent acid and base of the ions settle it.")],
                    sub="salt_hydrolysis", tags=["acids_bases", "salts"], why=why)
    if d == "medium":
        want = rng.choice(["Acidic", "Basic"])
        right = rng.choice([s for s in SALTS_PH if s[1] == want])
        wrong = rng.sample([s for s in SALTS_PH if s[1] != want], 3)
        return text(rng, f"Which salt gives {'an acidic' if want == 'Acidic' else 'a basic'} solution when dissolved in water?", right[0],
                    [(w[0], f"A solution of this salt is {w[1].lower()}.") for w in wrong],
                    sub="salt_hydrolysis", tags=["acids_bases", "salts"],
                    why=f"In {right[0]}, {right[2]} {right[3]}, making the solution {want.lower()}.")
    salt, kind, ion, role, spec = rng.choice([s for s in SALTS_PH if s[2]])
    return text(rng, f"A solution of {salt} is {kind.lower()}. Which statement explains this?",
                f"{ion[0].upper() + ion[1:]} {role}, while {spec} does not react",
                [(f"{spec} {'donates a proton to' if kind == 'Basic' else 'accepts a proton from'} water, while {ion} does not react", "The spectator ion is the conjugate of a strong acid or base."),
                 (f"{spec} {role}, while {ion} does not react", "The ion that reacts is the conjugate of a weak acid or weak base."),
                 ("The salt does not dissociate in water", "Soluble salts dissociate completely.")],
                sub="salt_hydrolysis", tags=["acids_bases", "salts"],
                why=f"{ion[0].upper() + ion[1:]} is the conjugate of a weak {'base' if kind == 'Acidic' else 'acid'} "
                    f"(or a small, highly charged cation), so it {role}. {spec} is a spectator.")


def te_gk(rng, d):
    """Linking free energy, the equilibrium constant and coupled reactions."""
    if d == "easy":
        given, right, why = rng.choice([
            ("K is greater than 1", "ΔG° is negative", "K > 1 means products are favored, which corresponds to ΔG° < 0."),
            ("K is less than 1", "ΔG° is positive", "K < 1 means reactants are favored, which corresponds to ΔG° > 0."),
            ("K is equal to 1", "ΔG° is zero", "ln 1 = 0, so ΔG° = −RT ln K = 0."),
            ("ΔG° is negative", "K is greater than 1", "A negative ΔG° means products are favored at equilibrium."),
            ("ΔG° is positive", "K is less than 1", "A positive ΔG° means reactants are favored at equilibrium."),
            ("E°cell is positive", "ΔG° is negative", "ΔG° = −nFE°, so a positive E° gives a negative ΔG°."),
            ("E°cell is negative", "ΔG° is positive", "ΔG° = −nFE°, so a negative E° gives a positive ΔG°.")])
        opts = (["ΔG° is negative", "ΔG° is positive", "ΔG° is zero", "ΔG° cannot be determined"] if right.startswith("ΔG")
                else ["K is greater than 1", "K is less than 1", "K is equal to 1", "K is negative"])
        return text(rng, f"For a reaction at 25°C, {given}. What must be true?", right,
                    [(o, "Use ΔG° = −RT ln K = −nFE°.") for o in opts if o != right],
                    sub="free_energy_k", tags=["thermodynamics", "gibbs", "equilibrium"], why=why)
    if d == "medium":
        x, y = rng.randint(2, 30), rng.randint(2, 45)
        return q(rng, f"Reaction 1 has ΔG° = +{x} kJ/mol and reaction 2 has ΔG° = −{y} kJ/mol. The two are coupled so "
                      f"that they occur together. What is ΔG° for the overall process?", x - y, "kJ/mol",
                 [(x + y, "Add the values with their signs."), (y - x if y != x else y, "Keep each sign: (+" + str(x) + ") + (−" + str(y) + ")."),
                  (-(x + y), "Only reaction 2 has a negative ΔG°.")],
                 sub="coupled_reactions", tags=["thermodynamics", "gibbs"],
                 why=f"Free-energy changes add: (+{x}) + (−{y}) = {x - y} kJ/mol, so the coupled process is "
                     f"{'favorable' if x < y else 'not favorable' if x > y else 'at equilibrium under standard conditions'}.".replace("-", "−"))
    n = rng.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
    return q(rng, f"A reaction has K = {sci(1, n)} at 298 K. What is ΔG° for the reaction? (At 298 K, RT ln 10 = "
                  f"5.7 kJ/mol.)", -5.7 * n, "kJ/mol",
             [(5.7 * n, "ΔG° = −RT ln K: a K above 1 gives a negative ΔG°."), (-5.7, "Multiply by the power of ten."),
              (-n, "Multiply the exponent by 5.7 kJ/mol.")],
             sub="free_energy_k", tags=["thermodynamics", "gibbs", "equilibrium"],
             why=f"ln K = {n} × ln 10, so ΔG° = −RT ln K = −({n})(5.7) = {dec(-5.7 * n, 1)} kJ/mol.".replace("-", "−"))


FAMILIES = table_of(
    # Unit 1
    ("moles_formulas", [at_moles, at_isotopes, at_formulas]),
    ("atomic_structure_trends", [at_config, at_trends, at_ions]),
    # Unit 2
    ("bonding_solids", [bs_bond_type, bs_lattice, bs_concepts]),
    ("lewis_vsepr", [bs_lewis, bs_vsepr, bs_resonance]),
    # Unit 3
    ("intermolecular_forces", [im_identify, im_boiling, im_rank, im_concepts]),
    ("gases", [gs_ideal, gs_partial, gs_concepts]),
    ("solutions_spectroscopy", [gs_molarity, gs_light, gs_solubility]),
    # Unit 4
    ("stoichiometry", [rx_stoich, rx_balance, rx_yield]),
    ("reaction_types", [rx_types, rx_redox, rx_precipitate]),
    # Unit 5
    ("rate_laws", [ki_order, ki_half_life, ki_rates]),
    ("mechanisms_energy", [ki_energy, ki_mechanism, ki_concepts]),
    # Unit 6
    ("calorimetry", [th_heat, th_phase, th_concepts]),
    ("enthalpy", [th_hess, th_formation, th_bond]),
    # Unit 7
    ("equilibrium_constants", [eq_expression, eq_calc, eq_magnitude]),
    ("equilibrium_shifts", [eq_lechatelier, eq_ksp, eq_solubility]),
    # Unit 8
    ("ph_weak_acids", [ab_ph, ab_weak, ab_strength]),
    ("buffers_titrations", [ab_buffer, ab_titration, ab_salts]),
    # Unit 9
    ("entropy_free_energy", [te_entropy, te_gibbs, te_gk]),
    ("electrochemistry", [te_cell, te_electrolysis, te_concepts]),
)
