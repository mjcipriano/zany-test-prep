"""The reference sheets: what each exam hands students on test day, in our own layout.

``SHEETS`` holds the sheets and ``EXAMS`` says which exam has which, and which exams give
nothing. ``tools/make_reference.py`` writes both to ``content/reference/``.

The sheets hold what the exam's own sheet holds and nothing more; the few additions say so.
Every section carries ``verified``: True means that each row was read against the exam owner's
own page (27 December 2026). Pass ``verified=False`` to ``section`` for anything new until that is
done: ``test_reference_sheets.py`` lets nothing unverified through. Editions, dates and the
differences found are in ``docs/fact-checks/v320-refsheets.md``.

Formulas use a small markup, drawn by ``lib/features/reference/formula_text.dart``:
``x_1`` ``x_{12}`` ``x^2`` ``x^{ab}`` ``\\frac{a}{b}`` ``\\sqrt{a}`` ``\\paren{a}``
(parentheses as tall as what they hold) ``\\bar{x}`` ``\\hat{p}`` ``\\vec{F}``
``\\choose{n}{x}`` and ``\\propto``. Everything else is printed as it is.
"""
from __future__ import annotations

from content_gen.reference_elements import ELEMENTS
from content_gen.reference_tables import chi_grid, t_grid, z_grid

AP = "https://apcentral.collegeboard.org/media/pdf/"
SAT_DIRECTIONS = "https://satsuite.collegeboard.org/media/pdf/english-sat-test-directions-bb.pdf"
AP_LIST = ("https://apcentral.collegeboard.org/exam-administration-ordering-scores/"
           "administering-exams/subject-specific/reference-information")


def f(label: str, *lines, note: str = "") -> dict:
    """A formula, or a few that belong together. A line is markup, or (name, markup),
    or (name, markup, what a screen reader says)."""
    out = []
    for line in lines:
        name, math, say = (*line, "", "")[:3] if isinstance(line, tuple) else ("", line, "")
        out.append({"math": math, **({"name": name} if name else {}), **({"say": say} if say else {})})
    return {"type": "formula", "label": label, "lines": out, **({"note": note} if note else {})}


def shape(kind: str, label: str, *lines: str, note: str = "") -> dict:
    return {**f(label, *lines, note=note), "type": "shape", "shape": kind}


def fact(text: str) -> dict:
    return {"type": "fact", "text": text}


def code(label: str, listing: str, text: str) -> dict:
    return {"type": "code", "label": label, "code": listing, "text": text}


def table(headers: list[str], rows: list[list[str]], caption: str = "", note: str = "",
          typed: bool = False) -> dict:
    """With `typed`, the last column is what to type on a keyboard: shown as it is, not as markup."""
    return {"type": "table", "headers": headers, "rows": rows,
            **({"caption": caption} if caption else {}), **({"note": note} if note else {}),
            **({"typed": True} if typed else {})}


def symbols(*rows: tuple[str, str]) -> dict:
    return {"type": "symbols", "rows": [list(r) for r in rows]}


def section(sid: str, title: str, *items: dict, intro: str = "", sources: list[str],
            verified: bool = True) -> dict:
    return {"id": sid, "title": title, "verified": verified, "sources": sources,
            **({"intro": intro} if intro else {}), "items": list(items)}


def units(which: str) -> dict:
    """Unit symbols: 'hertz Hz, joule J'."""
    return table(["Unit", "Symbol"],
                 [[t.replace("_", " ") for t in u.strip().rsplit(" ", 1)] for u in which.split(",")],
                 caption="Unit symbols")


PREFIXES = {"T": ("tera", 12), "G": ("giga", 9), "M": ("mega", 6), "k": ("kilo", 3),
            "d": ("deci", -1), "c": ("centi", -2), "m": ("milli", -3), "μ": ("micro", -6),
            "n": ("nano", -9), "p": ("pico", -12)}


def prefixes(which: str) -> dict:
    return table(["Prefix", "Symbol", "Factor"],
                 [[PREFIXES[s][0], s, f"10^{{{PREFIXES[s][1]}}}".replace("-", "−")] for s in which],
                 caption="Metric prefixes")


# SAT Suite Math ---------------------------------------------------------------------

PSAT_DIRECTIONS = "https://satsuite.collegeboard.org/media/pdf/english-pn-test-directions-bb.pdf"
PSAT89_TEST = "https://satsuite.collegeboard.org/media/pdf/psat-8-9-practice-test-3.pdf"
_SAT = [SAT_DIRECTIONS, PSAT_DIRECTIONS, PSAT89_TEST]

MATH = {
    "id": "satmath",
    "title": "Math reference",
    "about": "The SAT, PSAT/NMSQT and PSAT 8/9 let you open a sheet with these facts at any "
             "point in the Math section. The drawings and the order here are our own.",
    "sections": [
        section(
            "flat", "Area and triangles",
            shape("circle", "Circle", ("area", "A = πr^2"), ("distance around", "C = 2πr")),
            shape("rectangle", "Rectangle", ("area", "A = ℓw")),
            shape("triangle", "Triangle", ("area", "A = \\frac{1}{2}bh")),
            shape("right_triangle", "Right triangle", ("sides", "c^2 = a^2 + b^2"),
                  note="c is the side across from the right angle."),
            shape("triangle_30_60_90", "30°-60°-90° triangle", ("sides", "x, x\\sqrt{3}, 2x"),
                  note="x is across from the 30° angle, and 2x from the right angle."),
            shape("triangle_45_45_90", "45°-45°-90° triangle", ("sides", "s, s, s\\sqrt{2}"),
                  note="The two short sides match."),
            sources=_SAT),
        section(
            "solid", "Volume",
            shape("box", "Rectangular box", ("volume", "V = ℓwh")),
            shape("cylinder", "Cylinder", ("volume", "V = πr^2h")),
            shape("sphere", "Sphere", ("volume", "V = \\frac{4}{3}πr^3")),
            shape("cone", "Cone", ("volume", "V = \\frac{1}{3}πr^2h")),
            shape("pyramid", "Pyramid with a rectangular base", ("volume", "V = \\frac{1}{3}ℓwh")),
            sources=_SAT),
        section(
            "angles", "Angles",
            fact("A full circle has 360 degrees of arc."),
            fact("A full circle has 2π radians of arc."),
            fact("The three angles of a triangle add up to 180 degrees."),
            sources=_SAT),
    ],
}

# AP Statistics ----------------------------------------------------------------------

_STAT = [AP + "ap-statistics-formula-tables-sheet.pdf"]

STATS = {
    "id": "apstats",
    "title": "Statistics reference",
    "about": "The AP Statistics Exam gives these formulas and tables for both sections. The order and "
             "labels here are our own, and the table values were computed for this app.",
    "sections": [
        section(
            "data", "Describing data",
            f("Mean of a sample", "\\bar{x} = \\frac{1}{n}Σx_i = \\frac{Σx_i}{n}"),
            f("Standard deviation of a sample",
              "s = \\sqrt{\\frac{1}{n − 1}Σ(x_i − \\bar{x})^2} = "
              "\\sqrt{\\frac{Σ(x_i − \\bar{x})^2}{n − 1}}"),
            f("Regression line", "\\hat{y} = a + bx"),
            symbols(("n", "how many values"), ("x_i", "each value in turn"),
                    ("\\hat{y}", "value the line predicts"), ("a", "intercept"), ("b", "slope")),
            sources=_STAT),
        section(
            "chance", "Probability",
            f("A or B", "P(A ∪ B) = P(A) + P(B) − P(A ∩ B)"),
            f("A, given B", "P(A|B) = \\frac{P(A ∩ B)}{P(B)}"),
            f("Discrete random variable",
              ("mean", "μ_X = E(X) = Σx_i·P(x_i)"),
              ("standard deviation", "σ_X = \\sqrt{Σ(x_i − μ_X)^2·P(x_i)}")),
            f("Binomial: n trials, chance p each",
              ("exactly x successes, for x from 0 to n", "P(X = x) = \\choose{n}{x}p^x(1 − p)^{n − x}"),
              ("mean", "μ_X = np"),
              ("standard deviation", "σ_X = \\sqrt{np(1 − p)}")),
            sources=_STAT),
        section(
            "inference", "Inference",
            f("Standardized test statistic",
              "\\frac{statistic − parameter}{standard error of the statistic}"),
            f("Confidence interval",
              "statistic ± (critical value) × (standard error of the statistic)"),
            f("Chi-square statistic", "χ^2 = Σ\\frac{(observed − expected)^2}{expected}",
              note="Both are counts. Add over every cell."),
            sources=_STAT),
        section(
            "sampling", "Sampling distributions",
            f("One proportion, \\hat{p}",
              ("mean", "μ_{\\hat{p}} = p"),
              ("standard deviation", "σ_{\\hat{p}} = \\sqrt{\\frac{p(1 − p)}{n}}"),
              ("standard error", "SE_{\\hat{p}} = \\sqrt{\\frac{\\hat{p}(1 − \\hat{p})}{n}}")),
            f("Two proportions, \\hat{p}_1 − \\hat{p}_2",
              ("mean", "p_1 − p_2"),
              ("standard deviation", "\\sqrt{\\frac{p_1(1 − p_1)}{n_1} + \\frac{p_2(1 − p_2)}{n_2}}"),
              ("standard error", "\\sqrt{\\frac{\\hat{p}_1(1 − \\hat{p}_1)}{n_1} + "
                                 "\\frac{\\hat{p}_2(1 − \\hat{p}_2)}{n_2}}"),
              ("standard error if p_1 = p_2 is assumed",
               "\\sqrt{\\hat{p}_c(1 − \\hat{p}_c)}\\sqrt{\\frac{1}{n_1} + \\frac{1}{n_2}}"),
              ("where", "\\hat{p}_c = \\frac{n_1\\hat{p}_1 + n_2\\hat{p}_2}{n_1 + n_2}")),
            f("One mean, \\bar{x}",
              ("mean", "μ_{\\bar{x}} = μ"),
              ("standard deviation", "σ_{\\bar{x}} = \\frac{σ}{\\sqrt{n}}"),
              ("standard error", "SE_{\\bar{x}} = \\frac{s}{\\sqrt{n}}")),
            f("Two means, \\bar{x}_1 − \\bar{x}_2",
              ("mean", "μ_1 − μ_2"),
              ("standard deviation", "\\sqrt{\\frac{σ_1^2}{n_1} + \\frac{σ_2^2}{n_2}}"),
              ("standard error", "\\sqrt{\\frac{s_1^2}{n_1} + \\frac{s_2^2}{n_2}}")),
            sources=_STAT),
        section("z", "z table", z_grid(), sources=_STAT,
                intro="Area under the standard normal curve to the left of z. The row gives z to "
                      "one decimal place, the column the next digit."),
        section("t", "t table", t_grid(), sources=_STAT,
                intro="The value of t with the area at the top of the column to its right. C is the "
                      "confidence level between −t and t."),
        section("chi", "Chi-square table", chi_grid(), sources=_STAT,
                intro="The value of χ^2 with the area at the top of the column to its right."),
        section(
            "typing", "Typing answers",
            table(["To write", "Type"],
                  [["μ", "mu"], ["σ", "sigma"], ["α, β", "alpha, beta"], ["\\bar{x}", "x-bar"],
                   ["\\hat{p}", "p-hat"], ["\\hat{p}_1", "p-hat_1 or p-hat sub 1"],
                   ["μ_A", "mu_A or mu sub A"], ["r^2", "r^2 or r-squared"],
                   ["Q3", "Q3, Q_3 or Q sub 3"], ["H_0", "H_0 or null hypothesis"],
                   ["H_a", "H_a or alternative hypothesis"]],
                  caption="Letters and symbols", typed=True),
            table(["To write", "Type"],
                  [["±", "+/-"], ["≤", "<="], ["≥", ">="], ["≠", "!= or <> or =/= or not equal"],
                   ["\\paren{\\frac{2}{3}}^4", "(2/3)^4"], ["\\frac{8}{\\sqrt{50}}", "8/sqrt(50)"],
                   ["0.6^{5 − 1}(0.4)", "(0.6)^(5-1)*(0.4)"], ["°C", "degrees C"],
                   ["(3.1, 4.7)", "(3.1, 4.7) or 3.1 to 4.7"],
                   ["0.42 ± 1.96\\sqrt{\\frac{0.42(0.58)}{150}}", "0.42+/-1.96(sqrt((0.42)(0.58)/150))"]],
                  caption="Math", typed=True),
            intro="Free-response answers are typed in Bluebook. Its toolbar has raised and lowered "
                  "text, Greek letters and math signs. Typing them out like this counts too.",
            sources=_STAT),
    ],
}

# AP Physics 1 -----------------------------------------------------------------------

_PHYS = [AP + "ap-physics-1-equations-sheet.pdf"]

PHYSICS = {
    "id": "apphysics1",
    "title": "Physics 1 reference",
    "about": "The AP Physics 1 Exam gives these constants and equations for both sections. The order "
             "and labels here are our own.",
    "sections": [
        section(
            "constants", "Constants and units",
            table(["Constant", "Value"],
                  [["Acceleration due to gravity at Earth’s surface, g", "9.8 m/s^2"],
                   ["Gravitational field strength at Earth’s surface, g", "9.8 N/kg"],
                   ["Gravitational constant, G", "6.67 × 10^{−11} m^3/(kg·s^2)"],
                   ["G in other units", "6.67 × 10^{−11} N·m^2/kg^2"],
                   ["1 atmosphere of pressure, 1 atm", "1.0 × 10^5 N/m^2 = 1.0 × 10^5 Pa"]],
                  note="The sheet gives 9.8 for g. Our questions say when to use 10, as the course does. The exam "
                       "accepts 10, 9.8 and 9.81."),
            fact("Unless a question says otherwise, the frame of reference is inertial, air resistance "
                 "is too small to matter, springs, strings and fluids are ideal, and pipes are full."),
            units("hertz Hz, joule J, kilogram kg, meter m, newton N, pascal Pa, second s, watt W"),
            prefixes("TGMkcmμnp"),
            sources=_PHYS),
        section(
            "motion", "Motion and force",
            f("Speed at a steady acceleration", "v_x = v_{x0} + a_xt"),
            f("Position at a steady acceleration", "x = x_0 + v_{x0}t + \\frac{1}{2}a_xt^2"),
            f("Speed from distance", "v_x^2 = v_{x0}^2 + 2a_x(x − x_0)"),
            f("Center of mass", "\\vec{x}_{cm} = \\frac{Σm_i\\vec{x}_i}{Σm_i}"),
            f("Newton’s second law",
              "\\vec{a}_{sys} = \\frac{Σ\\vec{F}}{m_{sys}} = \\frac{\\vec{F}_{net}}{m_{sys}}"),
            f("Pull between two masses",
              ("", "|\\vec{F}_g| = G\\frac{m_1m_2}{r^2}",
               "The size of F sub g equals G times m sub 1 m sub 2 over r squared")),
            f("Friction",
              ("", "|\\vec{F}_f| ≤ |μ\\vec{F}_N|",
               "The size of F sub f is at most the size of mu times F sub N")),
            f("Spring force", "\\vec{F}_s = −kΔ\\vec{x}"),
            f("Moving in a circle", "a_c = \\frac{v^2}{r}"),
            symbols(("x", "position"), ("v", "velocity or speed"), ("a", "acceleration"),
                    ("t", "time"), ("m", "mass"), ("F", "force"), ("μ", "coefficient of friction"),
                    ("k", "spring constant"), ("r", "radius or distance")),
            sources=_PHYS),
        section(
            "energy", "Energy and momentum",
            f("Kinetic energy", "K = \\frac{1}{2}mv^2"),
            f("Work by a steady force", "W = F_∥d = Fd cos θ"),
            f("Work and kinetic energy", "ΔK = ΣW_i = ΣF_{∥,i}d_i"),
            f("Energy in a spring", "U_s = \\frac{1}{2}k(Δx)^2"),
            f("Gravitational energy of two masses", "U_G = −\\frac{Gm_1m_2}{r}"),
            f("Gravitational energy near Earth", "ΔU_g = mgΔy"),
            f("Power",
              ("average", "P_{avg} = \\frac{W}{Δt} = \\frac{ΔE}{Δt}"),
              ("at one moment", "P_{inst} = F_∥v = Fv cos θ")),
            f("Momentum", "\\vec{p} = m\\vec{v}"),
            f("Net force and momentum",
              "\\vec{F}_{net} = \\frac{Δ\\vec{p}}{Δt} = m\\frac{Δ\\vec{v}}{Δt} = m\\vec{a}"),
            f("Impulse", "\\vec{J} = \\vec{F}_{avg}Δt = Δ\\vec{p}"),
            f("Velocity of the center of mass",
              "\\vec{v}_{cm} = \\frac{Σ\\vec{p}_i}{Σm_i} = \\frac{Σm_i\\vec{v}_i}{Σm_i}"),
            symbols(("K", "kinetic energy"), ("U", "potential energy"), ("E", "energy"),
                    ("W", "work"), ("P", "power"), ("d", "distance"), ("y", "vertical position"),
                    ("p", "momentum"), ("J", "impulse")),
            sources=_PHYS),
        section(
            "rotation", "Rotation",
            f("Angular speed at a steady acceleration", "ω = ω_0 + αt"),
            f("Angle at a steady acceleration", "θ = θ_0 + ω_0t + \\frac{1}{2}αt^2"),
            f("Angular speed from angle", "ω^2 = ω_0^2 + 2α(θ − θ_0)"),
            f("A point at distance r from the axis", ("speed", "v = rω"),
              ("acceleration along the circle", "a_T = rα")),
            f("Torque", "τ = r_⊥F = rF sin θ"),
            f("Rotational inertia", "I = Σm_ir_i^2",
              ("about a parallel axis a distance d away", "I′ = I_{cm} + Md^2")),
            f("Torque and angular acceleration",
              "α_{sys} = \\frac{Στ}{I_{sys}} = \\frac{τ_{net}}{I_{sys}}"),
            f("Rotational kinetic energy", "K = \\frac{1}{2}Iω^2"),
            f("Work by a torque", "W = τΔθ"),
            f("Angular momentum", ("of a turning object", "L = Iω"),
              ("of a moving point mass", "L = rmv sin θ"), ("change", "ΔL = τΔt")),
            f("Rolling without slipping", "Δx_{cm} = rΔθ"),
            symbols(("θ", "angle or angular position"), ("ω", "angular speed"),
                    ("α", "angular acceleration"), ("τ", "torque"), ("I", "rotational inertia"),
                    ("L", "angular momentum"), ("M", "mass")),
            sources=_PHYS),
        section(
            "waves", "Oscillation",
            f("Period and frequency", "T = \\frac{1}{f}"),
            f("Mass on a spring", "T_s = 2π\\sqrt{\\frac{m}{k}}"),
            f("Pendulum, small swings", "T_p = 2π\\sqrt{\\frac{ℓ}{g}}"),
            f("Position over time", ("starting at the far end", "x = A cos(2πft)"),
              ("starting in the middle", "x = A sin(2πft)")),
            symbols(("T", "period"), ("f", "frequency"), ("A", "amplitude"), ("ℓ", "length")),
            sources=_PHYS),
        section(
            "fluids", "Fluids",
            f("Density", "ρ = \\frac{m}{V}"),
            f("Pressure", "P = \\frac{F_⊥}{A}"),
            f("Pressure at depth h", "P = P_0 + ρgh", ("from the fluid alone", "P_{gauge} = ρgh")),
            f("Buoyant force", "F_b = ρVg"),
            f("Flow through a pipe", "A_1v_1 = A_2v_2"),
            f("Bernoulli’s equation",
              "P_1 + ρgy_1 + \\frac{1}{2}ρv_1^2 = P_2 + ρgy_2 + \\frac{1}{2}ρv_2^2"),
            symbols(("ρ", "density"), ("P", "pressure"), ("P_0", "pressure at the surface"),
                    ("V", "volume"), ("A", "area"), ("h", "height"), ("y", "vertical position")),
            sources=_PHYS),
        section(
            "geometry", "Geometry and trig",
            shape("rectangle_bh", "Rectangle", ("area", "A = bh")),
            shape("triangle", "Triangle", ("area", "A = \\frac{1}{2}bh")),
            shape("circle", "Circle", ("area", "A = πr^2"), ("distance around", "C = 2πr")),
            shape("arc", "Arc of a circle", ("arc length", "s = rθ")),
            shape("box", "Rectangular box", ("volume", "V = ℓwh")),
            shape("cylinder_long", "Cylinder", ("volume", "V = πr^2ℓ"),
                  ("surface area", "S = 2πrℓ + 2πr^2")),
            shape("sphere", "Sphere", ("volume", "V = \\frac{4}{3}πr^3"), ("surface area", "S = 4πr^2")),
            shape("right_triangle_angle", "Right triangle", "c^2 = a^2 + b^2",
                  "sin θ = \\frac{a}{c}", "cos θ = \\frac{b}{c}", "tan θ = \\frac{a}{b}"),
            table(["θ", "sin θ", "cos θ", "tan θ"],
                  [["0°", "0", "1", "0"],
                   ["30°", "\\frac{1}{2}", "\\frac{\\sqrt{3}}{2}", "\\frac{\\sqrt{3}}{3}"],
                   ["37°", "\\frac{3}{5}", "\\frac{4}{5}", "\\frac{3}{4}"],
                   ["45°", "\\frac{\\sqrt{2}}{2}", "\\frac{\\sqrt{2}}{2}", "1"],
                   ["53°", "\\frac{4}{5}", "\\frac{3}{5}", "\\frac{4}{3}"],
                   ["60°", "\\frac{\\sqrt{3}}{2}", "\\frac{1}{2}", "\\sqrt{3}"],
                   ["90°", "1", "0", "undefined"]],
                  caption="Common angles",
                  note="The values for 37° and 53° are rounded. The exam’s sheet prints ∞ for tan 90°."),
            sources=_PHYS),
    ],
}

# AP Chemistry -----------------------------------------------------------------------

_CHEM = [AP + "ap-chemistry-equations-sheet.pdf"]
_CHEM_CED = [AP + "ap-chemistry-course-and-exam-description.pdf"]  # Appendix 1: the periodic table


def elements() -> dict:
    cells = []
    for line in ELEMENTS.split("\n"):
        if line:
            z, symbol, name, period, group, mass = line.split()
            cells.append({"z": int(z), "symbol": symbol, "name": name, "period": int(period),
                          **({"group": int(group)} if group != "-" else {}),
                          **({"mass": mass} if mass != "-" else {})})
    return {"type": "elements", "elements": cells}


CHEM = {
    "id": "apchem",
    "title": "Chemistry reference",
    "about": "The AP Chemistry Exam gives a periodic table and these equations and constants for both "
             "sections. The order and labels here are our own.",
    "sections": [
        section("elements", "Periodic table", elements(),
                intro="The exam’s table shows numbers, symbols and masses, but no names.",
                sources=_CHEM_CED + ["https://www.ciaaw.org/abridged-atomic-weights.htm"]),
        section(
            "atoms", "Atoms and light",
            f("Energy of a photon", "E = hν"),
            f("Speed of light", "c = λν"),
            f("Force between two charges", "F_{coulombic} \\propto \\frac{q_1q_2}{r^2}"),
            table(["Constant", "Value"],
                  [["Planck’s constant, h", "6.626 × 10^{−34} J·s"],
                   ["Speed of light, c", "2.998 × 10^8 m/s"],
                   ["Avogadro’s number", "6.022 × 10^{23} mol^{−1}"]]),
            symbols(("E", "energy"), ("ν", "frequency"), ("λ", "wavelength"), ("F", "force"),
                    ("q", "charge"), ("r", "separation")),
            sources=_CHEM),
        section(
            "gases", "Gases and solutions",
            f("The same gas before and after", "\\frac{P_1V_1}{T_1} = \\frac{P_2V_2}{T_2}"),
            f("Ideal gas law", "PV = nRT"),
            f("Partial pressure", "P_A = P_{total} × X_A", ("where", "X_A = \\frac{moles A}{total moles}")),
            f("Total pressure", "P_{total} = P_A + P_B + P_C + ..."),
            f("Moles from mass", "n = \\frac{m}{M}",
              note="Here M is molar mass. The exam prints it in bold to tell it from molarity."),
            f("Density", "D = \\frac{m}{V}"),
            f("Kinetic energy of a particle", "KE = \\frac{1}{2}mv^2"),
            f("Molarity", "M = \\frac{n_{solute}}{L_{solution}}"),
            f("Beer-Lambert law", "A = εbc"),
            table(["Constant", "Value"],
                  [["Gas constant, R", "8.314 J/(mol·K)"],
                   ["R with liters and atm", "0.08206 L·atm/(mol·K)"],
                   ["Standard conditions (STP)", "273.15 K and 1.0 atm"],
                   ["Ideal gas at STP", "22.4 L/mol"]]),
            symbols(("P", "pressure"), ("V", "volume"), ("T", "temperature"), ("n", "number of moles"),
                    ("X", "mole fraction"), ("m", "mass"), ("v", "velocity"), ("A", "absorbance"),
                    ("ε", "molar absorptivity"), ("b", "path length"), ("c", "concentration")),
            sources=_CHEM),
        section(
            "kinetics", "Reaction rates",
            f("Zero order", "[A]_t − [A]_0 = −kt"),
            f("First order", "ln[A]_t − ln[A]_0 = −kt"),
            f("Second order", "\\frac{1}{[A]_t} − \\frac{1}{[A]_0} = kt"),
            f("Half-life, first order", "t_{1/2} = \\frac{0.693}{k}"),
            symbols(("k", "rate constant"), ("t", "time"), ("t_{1/2}", "half-life"),
                    ("[A]_t", "concentration at time t"), ("[A]_0", "concentration at the start")),
            sources=_CHEM),
        section(
            "equilibrium", "Equilibrium",
            f("Concentrations: aA + bB forms cC + dD",
              "K_c = \\frac{[C]^c[D]^d}{[A]^a[B]^b}"),
            f("Gas pressures", "K_p = \\frac{(P_C)^c(P_D)^d}{(P_A)^a(P_B)^b}"),
            f("Water at 25°C", "K_w = [H_3O^+][OH^−] = 1.0 × 10^{−14}", "pK_w = 14 = pH + pOH"),
            f("pH and pOH", "pH = −log[H_3O^+]", "pOH = −log[OH^−]"),
            f("Weak acid", "K_a = \\frac{[H_3O^+][A^−]}{[HA]}", "pK_a = −log K_a"),
            f("Weak base", "K_b = \\frac{[OH^−][HB^+]}{[B]}", "pK_b = −log K_b"),
            f("An acid and its conjugate base", "K_w = K_a × K_b", "pK_w = pK_a + pK_b"),
            f("Buffer", "pH = pK_a + log \\frac{[A^−]}{[HA]}"),
            sources=_CHEM),
        section(
            "thermo", "Heat and electricity",
            f("Heating or cooling", "q = mcΔT"),
            f("Enthalpy of a reaction", "ΔH° = ΣΔH_f°_{products} − ΣΔH_f°_{reactants}"),
            f("Entropy of a reaction", "ΔS° = ΣS°_{products} − ΣS°_{reactants}"),
            f("Free energy of a reaction", "ΔG° = ΣΔG_f°_{products} − ΣΔG_f°_{reactants}"),
            f("Free energy, three more ways", "ΔG° = ΔH° − TΔS°", "ΔG° = −RT ln K", "ΔG° = −nFE°"),
            f("Current", "I = \\frac{q}{t}"),
            f("Cell potential away from standard conditions",
              "E_{cell} = E°_{cell} − \\frac{RT}{nF} ln Q"),
            table(["Constant", "Value"],
                  [["Faraday’s constant, F", "96,485 coulombs per mole of electrons"]]),
            symbols(("q", "heat; in I = q/t, charge in coulombs"), ("m", "mass"),
                    ("c", "specific heat capacity"), ("T", "temperature"), ("H°", "standard enthalpy"),
                    ("S°", "standard entropy"), ("G°", "standard Gibbs free energy"),
                    ("R", "gas constant"), ("K", "equilibrium constant"), ("n", "moles of electrons"),
                    ("E°", "standard potential"), ("I", "current in amperes"), ("t", "time in seconds"),
                    ("Q", "reaction quotient")),
            sources=_CHEM),
        section(
            "units", "Units",
            table(["Conversion", "Equals"],
                  [["1 hertz", "1 s^{−1}"], ["1 atm", "760 mm Hg = 760 torr"],
                   ["Kelvins", "°C + 273.15"], ["1 volt", "1 joule per coulomb"],
                   ["1 ampere", "1 coulomb per second"]]),
            prefixes("GMkcmμnp"),
            units("gram g, mole mol, liter L, meter m, second s, hertz Hz, atmosphere atm, "
                  "millimeter of mercury mm_Hg, degree Celsius °C, kelvin K, joule J, volt V, "
                  "coulomb C, ampere A"),
            sources=_CHEM),
    ],
}

# AP Biology -------------------------------------------------------------------------

_BIO = [AP + "ap-biology-equations-and-formulas-sheet.pdf"]

BIO = {
    "id": "apbio",
    "title": "Biology reference",
    "about": "The AP Biology Exam gives these equations and formulas for both sections. The order and "
             "labels here are our own.",
    "sections": [
        section(
            "stats", "Statistics",
            f("Mean", "\\bar{x} = \\frac{1}{n}Σx_i"),
            f("Standard deviation", "s = \\sqrt{\\frac{Σ(x_i − \\bar{x})^2}{n − 1}}"),
            f("Standard error of the mean", "SE_{\\bar{x}} = \\frac{s}{\\sqrt{n}}"),
            f("Chi-square", "χ^2 = Σ\\frac{(o − e)^2}{e}"),
            table(["Degrees of freedom", "p = 0.05", "p = 0.01"],
                  [[r["h"], *r["v"]] for r in chi_grid(["0.05", "0.01"], list(range(1, 9)))["rows"]],
                  caption="Chi-square critical values",
                  note="Degrees of freedom: the number of possible outcomes minus one."),
            symbols(("\\bar{x}", "sample mean"), ("n", "sample size"),
                    ("s", "sample standard deviation"), ("o", "observed results"),
                    ("e", "expected results"), ("Σ", "add them all up")),
            symbols(("Mode", "the value that shows up most often"),
                    ("Median", "the middle value: half of the data lie above it and half below"),
                    ("Mean", "all the values added up, divided by how many there are"),
                    ("Range", "the largest value minus the smallest")),
            sources=_BIO),
        section(
            "genes", "Chance and genetics",
            f("A or B, when they cannot both happen", "P(A or B) = P(A) + P(B)"),
            f("A and B, when neither affects the other", "P(A and B) = P(A) × P(B)"),
            f("Hardy-Weinberg", ("alleles", "p + q = 1"), ("genotypes", "p^2 + 2pq + q^2 = 1")),
            symbols(("p", "frequency of allele 1 in a population"),
                    ("q", "frequency of allele 2 in a population")),
            sources=_BIO),
        section(
            "growth", "Rates and populations",
            f("Rate", "\\frac{dY}{dt}", note="How much Y changes, divided by the time it takes."),
            f("Population growth", "\\frac{dN}{dt} = B − D"),
            f("Exponential growth", "\\frac{dN}{dt} = r_{max}N"),
            f("Logistic growth", "\\frac{dN}{dt} = r_{max}N\\paren{\\frac{K − N}{K}}"),
            symbols(("dN", "change in population size"), ("dt", "change in time"),
                    ("N", "population size"), ("B", "birth rate"), ("D", "death rate"),
                    ("K", "carrying capacity"), ("r_{max}", "maximum growth rate per individual")),
            f("Simpson’s diversity index", "1 − Σ\\paren{\\frac{n}{N}}^2",
              note="Here n is the number of organisms of one species and N the number of all species "
                   "together."),
            sources=_BIO),
        section(
            "water", "Water potential",
            f("Water potential", "Ψ = Ψ_P + Ψ_S"),
            f("Solute potential", "Ψ_S = −iCRT"),
            symbols(("Ψ_P", "pressure potential"), ("Ψ_S", "solute potential"),
                    ("i", "ionization constant: 1.0 for sucrose, which does not ionize"),
                    ("C", "molar concentration"),
                    ("R", "pressure constant, 0.0831 L·bar/(mol·K)"),
                    ("T", "temperature in kelvins, °C + 273")),
            fact("In an open container the pressure potential is 0, so the water potential equals the "
                 "solute potential."),
            sources=_BIO),
        section(
            "size", "Surface area and volume",
            shape("sphere", "Sphere", ("surface area", "SA = 4πr^2"), ("volume", "V = \\frac{4}{3}πr^3")),
            shape("box", "Rectangular box", ("surface area", "SA = 2ℓh + 2ℓw + 2wh"),
                  ("volume", "V = ℓwh")),
            shape("cylinder", "Cylinder", ("surface area", "SA = 2πrh + 2πr^2"), ("volume", "V = πr^2h")),
            shape("cube", "Cube", ("surface area", "SA = 6s^2"), ("volume", "V = s^3")),
            prefixes("GMkdcmμnp"),
            sources=_BIO),
    ],
}

# AP Environmental Science -----------------------------------------------------------

APES_2025 = AP + "ap25-frq-environmental-science-set-1.pdf"
APES_2026 = AP + "ap26-frq-environmental-science.pdf"

APES = {
    "id": "apes",
    "title": "Typing answers",
    "about": "The AP Environmental Science Exam shows its reference information only in Bluebook, and "
             "College Board does not post a copy. The 2026 exam describes it as directions for typing "
             "symbols and names no formulas. The table here follows the typing directions printed in "
             "the 2025 exam. To see the current page, open the test preview in Bluebook.",
    "sections": [
        section(
            "typing", "Typing answers",
            table(["To write", "Type"],
                  [["6 × 3", "6 x 3 or 6 * 3"], ["\\frac{21}{4}", "21 / 4"],
                   ["\\frac{8 + 4}{9 − 6}", "(8+4) / (9-6)"], ["NO_3", "NO_3"], ["10^9", "10^9"],
                   ["18°C", "18 degrees C"]],
                  typed=True,
                  note="Bluebook also has buttons for raised and lowered text."),
            fact("Plan to know your formulas, such as percent change and the rule of 70. College "
                 "Board’s description of the sheet mentions none."),
            intro="Free-response answers on this exam are typed. The 2025 directions accept these ways to "
                  "type math.",
            sources=[APES_2025, APES_2026]),
    ],
}

# AP Computer Science Principles -----------------------------------------------------

_CSP = [AP + "ap-computer-science-principles-exam-reference-sheet.pdf"]

CSP = {
    "id": "apcsp",
    "title": "Pseudocode reference",
    "about": "The AP Computer Science Principles Exam gives a sheet that explains its pseudocode. The "
             "explanations here are our own words. The real sheet also shows each instruction as a "
             "block.",
    "sections": [
        section(
            "values", "Values and output",
            code("Assign", "a ← expression",
                 "Works out the expression and stores a copy of the result in a."),
            code("Show", "DISPLAY(expression)", "Prints the value of the expression, then a space."),
            code("Read", "INPUT()", "Takes a value from the user and returns it."),
            code("Arithmetic", "a + b   a − b   a * b   a / b",
                 "Add, subtract, multiply, divide, in the usual order of operations. Division keeps "
                 "the decimals: 9 / 4 is 2.25."),
            code("Remainder", "a MOD b",
                 "What is left over when a is divided by b: 14 MOD 4 is 2. Here a is a whole number, "
                 "0 or more, and b is 1 or more. MOD ranks with * and / in the order of operations."),
            code("Random", "RANDOM(a, b)",
                 "Returns a whole number from a to b, both ends included. Each is equally likely."),
            sources=_CSP),
        section(
            "logic", "True or false",
            code("Compare", "a = b   a ≠ b   a > b\na < b   a ≥ b   a ≤ b",
                 "Each comparison is true or false."),
            code("Not", "NOT condition", "True when the condition is false."),
            code("And", "condition1 AND condition2", "True only when both are true."),
            code("Or", "condition1 OR condition2", "True when at least one is true."),
            sources=_CSP),
        section(
            "control", "Choose and repeat",
            code("If", "IF(condition)\n{\n  <statements>\n}",
                 "Runs the statements only when the condition is true."),
            code("If, else", "IF(condition)\n{\n  <first statements>\n}\nELSE\n{\n  <second statements>\n}",
                 "Runs the first group when the condition is true and the second when it is false."),
            code("Repeat a set number of times", "REPEAT n TIMES\n{\n  <statements>\n}",
                 "Runs the statements n times."),
            code("Repeat until", "REPEAT UNTIL(condition)\n{\n  <statements>\n}",
                 "Repeats the statements until the condition is true."),
            sources=_CSP),
        section(
            "lists", "Lists",
            code("Make a list", "aList ← [value1, value2, ...]",
                 "The items get indexes 1, 2, 3 and so on. The first is 1, not 0."),
            code("Make an empty list", "aList ← []", "A list with nothing in it yet."),
            code("Copy a list", "aList ← bList", "Stores a copy of bList in aList."),
            code("Get an item", "x ← aList[i]", "Copies the item at index i into x."),
            code("Change an item", "aList[i] ← x\naList[i] ← aList[j]",
                 "Puts a new value at index i: the value of x, or a copy of the item at index j."),
            code("Insert", "INSERT(aList, i, value)",
                 "Puts the value at index i. The items from i on move one place right, and the list "
                 "grows by 1."),
            code("Append", "APPEND(aList, value)", "Adds the value at the end. The list grows by 1."),
            code("Remove", "REMOVE(aList, i)",
                 "Takes out the item at index i. Later items move one place left, and the list "
                 "shrinks by 1."),
            code("Length", "LENGTH(aList)", "Returns how many items are in the list."),
            code("Go through a list", "FOR EACH item IN aList\n{\n  <statements>\n}",
                 "Runs the statements once for each item, from first to last. The variable item holds "
                 "the current one."),
            fact("An index below 1 or above the length of the list causes an error, and the program "
                 "stops."),
            sources=_CSP),
        section(
            "procedures", "Procedures",
            code("Write one", "PROCEDURE procName(p1, p2, ...)\n{\n  <statements>\n}",
                 "Names a set of statements. A procedure can have any number of parameters, or none."),
            code("Call one", "procName(arg1, arg2, ...)",
                 "Runs the procedure. The first argument goes into the first parameter, the second "
                 "into the second, and so on."),
            code("Return a value", "RETURN(expression)",
                 "Ends the procedure at once, wherever it stands, and hands the value back to the "
                 "call."),
            code("Use the value", "result ← procName(arg1, ...)",
                 "Runs the procedure and stores what it returns."),
            sources=_CSP),
        section(
            "robot", "Robot",
            code("Move", "MOVE_FORWARD()",
                 "Moves one square the way the robot faces. If that square is blocked or off the grid, "
                 "the robot stays put and the program stops."),
            code("Turn", "ROTATE_LEFT()\nROTATE_RIGHT()",
                 "Turns 90 degrees in place, to the robot’s left or right. The robot does not change "
                 "squares."),
            code("Look", "CAN_MOVE(direction)",
                 "True when the next square in that direction is open. The direction is left, right, "
                 "forward or backward, seen from the robot."),
            sources=_CSP),
    ],
}

SHEETS = [MATH, STATS, PHYSICS, CHEM, BIO, APES, CSP]

# Which exam gives what --------------------------------------------------------------

_SUITE = {"sheet": "satmath", "gives": True, "domains": ["math"]}
# College Board's list of the AP Exams with reference information names ten exams. An exam that
# is not on it gives none.
_NOT_LISTED = {"gives": False, "source": AP_LIST}

EXAMS = {
    "sat": {**_SUITE, "source": SAT_DIRECTIONS},
    "psat": {**_SUITE, "source": PSAT_DIRECTIONS},
    "psat89": {**_SUITE, "source": PSAT89_TEST},
    "act": {"gives": False,
            "note": "The ACT gives no formula sheet. Know your formulas before test day.",
            "source": "https://www.act.org/content/act/en/products-and-services/the-act/"
                      "test-preparation/act-math-formulas.html"},
    "apprecalc": {**_NOT_LISTED, "note": "The AP Precalculus Exam gives no formula sheet."},
    "apcalcab": {**_NOT_LISTED, "note": "The AP Calculus AB Exam gives no formula sheet."},
    "apcalcbc": {**_NOT_LISTED, "note": "The AP Calculus BC Exam gives no formula sheet."},
    "apstats": {"sheet": "apstats", "gives": True, "source": AP_LIST},
    "apphysics1": {"sheet": "apphysics1", "gives": True, "source": AP_LIST},
    "apchem": {"sheet": "apchem", "gives": True, "source": AP_LIST},
    "apbio": {"sheet": "apbio", "gives": True, "source": AP_LIST},
    "apes": {"sheet": "apes", "gives": True, "source": AP_LIST},
    "apcsp": {"sheet": "apcsp", "gives": True, "source": AP_LIST},
    "apush": _NOT_LISTED, "apworld": _NOT_LISTED, "apeuro": _NOT_LISTED, "apgov": _NOT_LISTED,
    "apmacro": {**_NOT_LISTED, "note": "The AP Macroeconomics Exam gives no formula sheet."},
    "apmicro": {**_NOT_LISTED, "note": "The AP Microeconomics Exam gives no formula sheet."},
    "appsych": _NOT_LISTED, "aphug": _NOT_LISTED, "aplang": _NOT_LISTED, "aplit": _NOT_LISTED,
}


def index() -> dict:
    return {"schema_version": 1,
            "exams": {e: {"verified": True, **info} for e, info in EXAMS.items()}}


def documents() -> dict[str, dict]:
    """File name (without .json) to document, for every file in content/reference/."""
    return {"index": index(), **{s["id"]: {"schema_version": 1, **s} for s in SHEETS}}
