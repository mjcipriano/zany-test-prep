"""Diagram and graph families for AP Environmental Science.

Food webs, energy pyramids, the water, carbon and nitrogen cycles, soil
horizons and the layers of the atmosphere, survivorship curves, the
demographic transition, a temperature profile with an inversion, and a
pyramid of a toxin's concentration up a food chain. The course description
names each of these (topics 1.4 to 1.7, 1.9 to 1.11, 3.3, 3.9, 4.2, 4.4, 7.3
and 8.8).

Every family draws its figure with the builders in ``figures.py``. Where the
answer is a number it is computed from the numbers drawn; where it is a fact
(which arrow is denitrification, which horizon is the zone of leaching) the
tables below hold it, and each was checked against a source when written:
the layers of the atmosphere against NASA and UCAR, the soil horizons against
the FAO and university soil pages, the steps of the nitrogen cycle against
the University of Minnesota's extension pages.

The families are registered in ``env_gen``; ``FIGURE_FAMILIES`` lists them
for the stress test, the second computation and the preview fixture
(``tools/audit/env_figures.py``). Conventions as in ``physics_figures``.
"""
from __future__ import annotations

import functools
from fractions import Fraction

from . import figures as F
from .ap_core import Degenerate, retrying
from .env_data import _n as _w, explain
from .physics_figures import ask as _ask_figure, mixed, n_  # noqa: F401  (mixed is used by env_gen)

FIGURE_FAMILIES = []


def family(kind):
    """Register a figure family (``kind`` is "graph" or "diagram")."""
    def deco(fn):
        drawn = retrying(fn)

        @functools.wraps(fn)
        def run(rng, d):
            body = drawn(rng, d)
            fig = body["stimulus"]["figure"]
            fig["alt"] = fig["alt"].replace("−", "-")
            for tag in ("environmental_science", "figure", kind, "fig:" + fn.__name__):
                if tag not in body["tags"]:
                    body["tags"].append(tag)
            return body
        FIGURE_FAMILIES.append(run)
        return run
    return deco


def ask(*args, check=None, **kw):
    body = _ask_figure(*args, **kw)
    return explain(body, check) if check else body


def _q(name) -> str:
    return f"“{name}”"


# --------------------------------------------------------------------------- food webs

# (the place, caption, rows from the producers up, who eats whom: "eaten>eater").
# An animal that eats from two levels stands in the row of its highest food.
_WEBS = [
    ("a pond", "Food web of a pond",
     [["algae", "pondweed"], ["tadpoles", "mayfly nymphs", "snails"], ["frogs", "sunfish"], ["herons"]],
     "algae>tadpoles, algae>mayfly nymphs, pondweed>snails, algae>snails, mayfly nymphs>frogs, mayfly nymphs>sunfish, "
     "snails>sunfish, tadpoles>sunfish, frogs>herons, sunfish>herons"),
    ("a prairie", "Food web of a prairie",
     [["wildflowers", "grasses"], ["rabbits", "grasshoppers", "mice"], ["meadowlarks", "snakes"], ["hawks"]],
     "wildflowers>rabbits, grasses>rabbits, grasses>grasshoppers, grasses>mice, grasshoppers>mice, "
     "grasshoppers>meadowlarks, mice>snakes, meadowlarks>hawks, snakes>hawks"),
    ("a kelp forest", "Food web of a kelp forest",
     [["kelp", "phytoplankton"], ["abalone", "sea urchins", "zooplankton"], ["sea otters", "herring"], ["sea lions"],
      ["orcas"]],
     "kelp>abalone, kelp>sea urchins, phytoplankton>zooplankton, abalone>sea otters, sea urchins>sea otters, "
     "zooplankton>herring, herring>sea lions, sea lions>orcas, sea otters>orcas"),
    ("the Arctic tundra", "Food web of the Arctic tundra",
     [["lichens", "sedges"], ["caribou", "arctic hares", "lemmings"], ["wolves", "arctic foxes", "snowy owls"]],
     "lichens>caribou, sedges>caribou, sedges>arctic hares, sedges>lemmings, caribou>wolves, arctic hares>wolves, "
     "arctic hares>arctic foxes, lemmings>arctic foxes, lemmings>snowy owls"),
    ("a desert", "Food web of a desert",
     [["cacti", "mesquite"], ["jackrabbits", "kangaroo rats", "harvester ants"], ["coyotes", "rattlesnakes", "horned lizards"],
      ["roadrunners"]],
     "cacti>jackrabbits, mesquite>jackrabbits, mesquite>kangaroo rats, mesquite>harvester ants, jackrabbits>coyotes, "
     "kangaroo rats>coyotes, kangaroo rats>rattlesnakes, harvester ants>horned lizards, rattlesnakes>roadrunners, "
     "horned lizards>roadrunners"),
    ("a forest", "Food web of a forest",
     [["berry shrubs", "oak trees"], ["deer", "caterpillars", "squirrels"], ["robins", "foxes"], ["hawks"]],
     "berry shrubs>deer, oak trees>deer, oak trees>caterpillars, oak trees>squirrels, caterpillars>robins, "
     "berry shrubs>robins, squirrels>foxes, robins>hawks, squirrels>hawks"),
]
_ROLE = {1: "Producer", 2: "Primary consumer", 3: "Secondary consumer", 4: "Tertiary consumer"}
_ROLES = {1: "producers", 2: "primary consumers", 3: "secondary consumers", 4: "tertiary consumers", 5: "quaternary consumers"}


_ONE = {"pondweed", "kelp", "phytoplankton", "zooplankton", "mesquite", "herring", "abalone"}      # names that take "is"


def _web(rng):
    place, caption, rows, flows = rng.choice(_WEBS)
    flows = [tuple(f.strip().split(">")) for f in flows.split(",")]
    orgs = [o for row in rows for o in row]
    prey = {o: [a for a, b in flows if b == o] for o in orgs}
    eaters = {o: [b for a, b in flows if a == o] for o in orgs}
    levels = {}

    def level(o):
        if o not in levels:
            levels[o] = {1} if not prey[o] else set().union(*({k + 1 for k in level(p)} for p in prey[o]))
        return levels[o]
    for o in orgs:
        level(o)
    fig = F.food_web(rows, flows, caption=caption)
    for o in orgs:
        if o not in _ONE:
            fig["alt"] = fig["alt"].replace(f"{o} is eaten by", f"{o} are eaten by")
    return place, fig, orgs, prey, eaters, levels


def _chain(o, prey):
    """Everything an organism depends on, directly or through what it eats."""
    out = set()
    for p in prey[o]:
        out |= {p} | _chain(p, prey)
    return out


@family("diagram")
def ef_food_web(rng, d):
    """A food web: who eats whom; trophic levels; what a loss does, and energy by the 10% rule."""
    place, fig, orgs, prey, eaters, levels = _web(rng)
    tags = ["food_web"]
    intro = f"The diagram shows a food web of {place}. Each arrow points from an organism to one that eats it."
    if d == "easy":
        form = rng.choice(["producer", "eats", "eaten"])
        if form == "producer":
            right = rng.choice([o for o in orgs if not prey[o]])
            return ask(rng, fig, f"{intro} Which of these organisms is a producer?", right.capitalize(),
                       [(o.capitalize(), f"Arrows lead into {_q(o)}, so this animal eats something. A producer makes its own food.")
                        for o in orgs if prey[o]], sub="energy_flow", tags=tags + ["producers"],
                       why=f"No arrow leads into {_q(right)}: it eats nothing in the web. It makes its own food by photosynthesis.")
        if form == "eats":
            x = rng.choice([o for o in orgs if eaters[o]])
            right = rng.choice(eaters[x])
            return ask(rng, fig, f"{intro} According to the food web, which of these eats {_q(x)}?", right.capitalize(),
                       [(o.capitalize(), f"The arrow between them runs from {_q(o)} to {_q(x)}: {_q(x)} eat {_q(o)}, not the other way around." if o in prey[x]
                         else f"No arrow runs from {_q(x)} to {_q(o)}.") for o in orgs if o != x and o not in eaters[x]],
                       sub="energy_flow", tags=tags + ["reading"],
                       why=f"An arrow runs from {_q(x)} to {_q(right)}, and arrows point from what is eaten to what eats it.")
        x = rng.choice([o for o in orgs if prey[o]])
        right = rng.choice(prey[x])
        return ask(rng, fig, f"{intro} According to the food web, which of these is eaten by {_q(x)}?", right.capitalize(),
                   [(o.capitalize(), f"The arrow between them runs from {_q(x)} to {_q(o)}: {_q(o)} eat {_q(x)}, not the other way around." if o in eaters[x]
                     else f"No arrow runs from {_q(o)} to {_q(x)}.") for o in orgs if o != x and o not in prey[x]],
                   sub="energy_flow", tags=tags + ["reading"],
                   why=f"An arrow runs from {_q(right)} to {_q(x)}, and arrows point from what is eaten to what eats it.")
    if d == "medium":
        form = rng.choice(["role", "which", "two"])
        single = [o for o in orgs if len(levels[o]) == 1 and max(levels[o]) <= 4]
        both = [o for o in orgs if len(levels[o]) > 1]
        if form == "two" and both and len([o for o in single if prey[o]]) >= 3:
            right = rng.choice(both)
            lv = sorted(levels[right])
            return ask(rng, fig, f"{intro} Which organism feeds at more than one trophic level?", right.capitalize(),
                       [(o.capitalize(), f"Everything that {_q(o)} eat is at one trophic level.")
                        for o in single if prey[o]], sub="energy_flow", tags=tags + ["trophic_levels"],
                       why=f"{right.capitalize()} eat organisms from two different levels, so they act both as {_ROLES[lv[0]]} "
                           f"and as {_ROLES[lv[1]]}.")
        if form == "which":
            k = rng.choice([2, 3, 4])
            yes = [o for o in orgs if k in levels[o]]
            no = [o for o in orgs if k not in levels[o]]
            if not yes or len(no) < 3:
                raise Degenerate("no such level")
            right = rng.choice(yes)
            food = next(p for p in prey[right] if k - 1 in levels[p])
            return ask(rng, fig, f"{intro} Which organism is a {_ROLE[k].lower()} in this food web?", right.capitalize(),
                       [(o.capitalize(), "It is a producer: no arrow leads into it." if not prey[o] else
                         f"Count the steps from a producer: {_q(o)} are {' and '.join(_ROLES[v] for v in sorted(levels[o]))}.")
                        for o in no], sub="energy_flow", tags=tags + ["trophic_levels"],
                       why=f"{right.capitalize()} eat {_q(food)}, which are {_ROLES[k - 1]}, and that makes them {_ROLES[k]}.")
        x = rng.choice(single)
        k = max(levels[x])
        return ask(rng, fig, f"{intro} Which term describes the role of {_q(x)} in this food web?", _ROLE[k],
                   [(_ROLE[j], "Count the steps from the producers: a primary consumer eats producers, a secondary consumer "
                               "eats primary consumers, and so on.") for j in _ROLE if j != k],
                   sub="energy_flow", tags=tags + ["trophic_levels"],
                   why=("No arrow leads into it: it makes its own food." if k == 1 else
                        f"{x.capitalize()} eat {_q(prey[x][0])}, which are {_ROLES[k - 1]}, so they are {_ROLES[k]}."))
    if rng.random() < 0.5:
        lost = [(x, s) for x in orgs for s in eaters[x] if prey[s] == [x]]
        x, right = rng.choice(lost)
        safe = [o for o in orgs if o != x and x not in _chain(o, prey)]
        return ask(rng, fig, f"{intro} Suppose that nearly all of the {_q(x)} die off. Which population is most likely to fall "
                             f"first as a direct result?", right.capitalize(),
                   [(o.capitalize(), f"{x.capitalize()} eat {_q(o)}, so with fewer {x} this population would more likely grow." if o in prey[x]
                     else f"Follow the arrows into {_q(o)}: none of its food depends on {_q(x)}.") for o in safe],
                   sub="energy_flow", tags=tags + ["disturbance"], est=100,
                   why=f"In this web {_q(right)} eat only {_q(x)}, so they lose their whole food supply at once.")
    x = rng.choice([o for o in orgs if len(levels[o]) == 1 and 2 <= max(levels[o]) <= 4])
    k = max(levels[x])
    e = rng.choice([200000, 400000, 500000, 800000, 1000000, 2000000])
    kj = lambda v: f"{int(v):,} kJ"
    got = e // 10 ** (k - 1)
    return ask(rng, fig, f"{intro} The producers in this web store a total of {e:,} kJ of energy. Using the 10% rule, about how "
                         f"much energy is stored at the trophic level of {_q(x)}?", kj(got),
               [(kj(got * 10), "That is one trophic level too low."), (kj(got // 10), "That is one trophic level too high."),
                (kj(e * (k - 1) // 10), "Take 10% at each step; do not multiply 10% by the number of steps."),
                (kj(e), "That is the producers' own energy; about 90% is lost at each step up."),
                (kj(got * 100), "Count the steps from the producers again."), (kj(got // 100), "Count the steps from the producers again.")],
               sub="energy_flow", tags=tags + ["ten_percent"], est=100,
               why=f"{x.capitalize()} are {_ROLES[k]}, {k - 1} step{'s' if k > 2 else ''} above the producers. Keeping "
                   f"about 10% at each step leaves {kj(got)}.",
               check=lambda v: f"{_w(v)} kJ would be {_w(100 * v / e, 4)}% of the producers' energy. {k - 1} step{'s' if k > 2 else ''} of 10% leave{'' if k > 2 else 's'} {_w(100 / 10 ** (k - 1), 2)}%.")


# --------------------------------------------------------------------------- pyramids of energy

_LEVELS = ["Tertiary consumers", "Secondary consumers", "Primary consumers", "Producers"]      # top of the pyramid first
_PLACES = ["a grassland", "a lake", "a salt marsh", "a forest", "a coral reef", "a prairie"]


@family("diagram")
def ef_energy_pyramid(rng, d):
    """A pyramid of energy: a missing level by the 10% rule; the share passed up one step; the share that reaches the top."""
    place = rng.choice(_PLACES)
    tags = ["energy_pyramid"]
    kj = lambda v: f"{n_(v)} kJ"
    if d == "easy":
        base = rng.choice([20000, 30000, 50000, 60000, 80000, 200000, 400000, 500000])
        vals = [Fraction(base, 10 ** k) for k in (3, 2, 1, 0)]
        hide = rng.randrange(4)
        fig = F.layers([(name, "?" if i == hide else kj(v)) for i, (name, v) in enumerate(zip(_LEVELS, vals))], shape="pyramid",
                       caption=f"Energy stored in {place} in one year")
        v = vals[hide]
        return ask(rng, fig, f"The pyramid shows the energy stored at each trophic level of {place} in one year. The levels follow "
                             f"the 10% rule. How much energy belongs at the level marked “?”", kj(v),
                   [(kj(v * 10), "That is the level below: about 10% of each level reaches the next one up."),
                    (kj(v / 10), "That is the level above: each level holds about ten times as much as the one above it."),
                    (kj(v * 2), "Each level differs from the next by a factor of ten, not two."),
                    (kj(v / 2), "Each level differs from the next by a factor of ten, not two."),
                    (kj(v * 9), "Ninety percent is what is lost at a step, not what is stored."), (kj(v * 100), "That is two levels down.")],
                   sub="energy_flow", tags=tags + ["ten_percent"],
                   why=f"Each level stores about 10% of the level below it and ten times the level above it: {kj(v)}.",
                   check=lambda w: (f"The level below stores {kj(vals[hide + 1])}, and 10% of that is {kj(v)}, not {_w(w)} kJ." if hide < 3 else
                                    f"The level above stores {kj(vals[2])}, and ten times that is {kj(v)}, not {_w(w)} kJ."))
    for _ in range(200):
        base = rng.choice([10000, 20000, 40000, 50000, 80000])
        effs = [rng.choice([5, 8, 10, 12, 15, 20]) for _ in range(3)]
        vals = [Fraction(base)]
        for e in effs:
            vals.append(vals[-1] * e / 100)
        if all(v.denominator == 1 for v in vals) and len(set(effs)) == 3:
            break
    else:
        raise Degenerate("no tidy pyramid")
    rows = list(zip(_LEVELS, reversed(vals)))                # top first
    fig = F.layers([(name, kj(v)) for name, v in rows], shape="pyramid", caption=f"Energy stored in {place} in one year")
    intro = f"The pyramid shows the energy stored at each trophic level of {place} in one year."
    names = [n.lower() for n in reversed(_LEVELS)]           # producers first
    pc = lambda v: f"{n_(v)}%"
    if d == "medium":
        i = rng.randrange(3)
        e = effs[i]
        wrong = [(effs[j], f"That is the share passed from the {names[j]} to the {names[j + 1]}.") for j in range(3) if j != i]
        wrong += [(100 - e, "That is the share lost at this step, not the share passed on."),
                  (Fraction(100 * vals[i + 1], vals[0]), "Divide by the energy of the level just below, not by the producers' energy."),
                  (Fraction(e, 10), "Divide the upper level's energy by the lower level's, then multiply by 100."), (e * 2, "Divide the upper level's energy by the lower level's.")]
        return ask(rng, fig, f"{intro} What percent of the energy stored by the {names[i]} is passed on to the {names[i + 1]}?", pc(e),
                   [(pc(v), note) for v, note in wrong if 0 < v < 100], sub="productivity", tags=tags + ["efficiency"],
                   why=f"{kj(vals[i + 1])} ÷ {kj(vals[i])} × 100 = {e}%.",
                   check=lambda v: f"{_w(v)}% of {kj(vals[i])} is {_w(float(vals[i]) * v / 100, 1)} kJ. The {names[i + 1]} store {kj(vals[i + 1])}.")
    k = rng.choice([2, 3])
    share = Fraction(100 * vals[k], vals[0])
    if (share * 1000).denominator != 1:
        raise Degenerate("an untidy percent")
    wrong = [(sum(effs[:k]), "The shares multiply from step to step; they do not add."), (effs[k - 1], "That is the last step alone. Compare with the producers' energy."),
             (Fraction(100 * vals[k - 1], vals[0]), f"That is the share that reaches the {names[k - 1]}."), (share * 10, "Divide by the producers' energy and multiply by 100."),
             (share / 10, "Divide by the producers' energy and multiply by 100."), (Fraction(sum(effs[:k]), k), "Averaging the steps does not give the share that survives all of them.")]
    return ask(rng, fig, f"{intro} What percent of the energy stored by the producers reaches the {names[k]}?", pc(share),
               [(pc(v), note) for v, note in wrong if v != share and v < 100], sub="productivity", tags=tags + ["efficiency"], est=100,
               why=f"{kj(vals[k])} ÷ {kj(vals[0])} × 100 = {n_(share)}%.",
               check=lambda v: f"{_w(v, 3)}% of {kj(vals[0])} is {_w(float(vals[0]) * v / 100, 1)} kJ. The {names[k]} store {kj(vals[k])}.")


# --------------------------------------------------------------------------- the water, carbon and nitrogen cycles

# name: (caption, boxes round the ring from the top, [(from, to, process, a case of it)], arrows always named)
_CYCLES = {
    "water": ("The water cycle", ["Atmosphere", "Ocean", "Groundwater", "Land and plants"], [
        ("Ocean", "Atmosphere", "evaporation", "On a hot day the sun warms the sea surface, and liquid water there turns to vapor."),
        ("Atmosphere", "Land and plants", "precipitation", "Snow falls on a mountain range."),
        ("Land and plants", "Atmosphere", "transpiration", "Trees draw water up from their roots and release it as vapor through pores in their leaves."),
        ("Land and plants", "Ocean", "runoff", "After a storm, water flows across a parking lot into a creek and on to the sea."),
        ("Land and plants", "Groundwater", "infiltration", "Rain soaks down through sandy soil into an aquifer."),
        ("Groundwater", "Ocean", "groundwater discharge", "Water that has spent decades in an aquifer seeps out through the sea bed near the coast.")], []),
    "carbon": ("The carbon cycle", ["Carbon dioxide in air", "Plants", "Animals", "Dead matter", "Fossil fuels"], [
        ("Carbon dioxide in air", "Plants", "photosynthesis", "A growing forest takes carbon out of the air and builds it into wood."),
        ("Plants", "Animals", "feeding", "Deer browse on leaves and take in the carbon compounds the plants made."),
        ("Animals", "Carbon dioxide in air", "cellular respiration", "Cattle break down the sugars in their feed for energy and breathe out the waste gas."),
        ("Dead matter", "Carbon dioxide in air", "decomposition", "Fungi and bacteria break down a rotting log and release its carbon as a gas."),
        ("Dead matter", "Fossil fuels", "burial", "Over millions of years the remains of swamp plants are pressed into coal."),
        ("Fossil fuels", "Carbon dioxide in air", "combustion", "A power plant burns coal to make electricity.")],
        [("Animals", "Dead matter", "death and waste")]),
    "nitrogen": ("The nitrogen cycle", ["Nitrogen gas in air", "Nitrate in soil", "Plants and animals", "Dead matter and waste",
                                        "Ammonium in soil"], [
        ("Nitrogen gas in air", "Ammonium in soil", "nitrogen fixation", "Bacteria in the root nodules of soybeans turn a gas from the air into a form the plant can use."),
        ("Ammonium in soil", "Nitrate in soil", "nitrification", "Soil bacteria convert the ammonium in a fertilizer into nitrite and then into the form that washes most easily into streams."),
        ("Nitrate in soil", "Plants and animals", "assimilation", "Corn roots take up dissolved nitrogen compounds from the soil, and the plant builds them into proteins."),
        ("Dead matter and waste", "Ammonium in soil", "ammonification", "Decomposers break down manure and fallen leaves and release their nitrogen into the soil as ammonium."),
        ("Nitrate in soil", "Nitrogen gas in air", "denitrification", "In a waterlogged field with little oxygen, bacteria turn dissolved nitrogen compounds from the soil back into a gas.")],
        [("Plants and animals", "Dead matter and waste", "death and waste")]),
}


def _cycle_fig(name, labels):
    caption, boxes, flows, fixed = _CYCLES[name]
    # the two boxes at the foot of the ring stand close together: the name of the arrow between them goes below them
    arrows = [(a, b, labels.get(p, "")) for a, b, p, _ in flows] + [(a, b, name, {"label_offset": (0, 33)}) for a, b, name in fixed]
    fig = F.cycle(boxes, arrows, caption=caption)
    # the description starts with what differs from one drawing of the cycle to the next
    fig["alt"] = "Arrow labels in order: " + ", ".join(labels.get(p, "") or "none" for _, _, p, _ in flows) + ". " + fig["alt"]
    return fig


@family("diagram")
def ef_cycle(rng, d):
    """A matter cycle: find a named process among lettered arrows; name an unlabeled arrow; match a case to its arrow."""
    tags = ["matter_cycles"]
    if d == "medium":
        name = rng.choice(["water", "carbon", "nitrogen", "nitrogen"])
        flows = _CYCLES[name][2]
        x = rng.choice(flows)
        shown = rng.choice([f for f in flows if f is not x])
        hidden = [f for f in flows if f is not x and f is not shown]
        if len(hidden) > 3:
            also = rng.choice(hidden)
            hidden.remove(also)
            labels = {x[2]: "X", shown[2]: shown[2], also[2]: also[2]}
        else:
            labels = {x[2]: "X", shown[2]: shown[2]}
        fig = _cycle_fig(name, labels)
        return ask(rng, fig, f"The diagram shows the {name} cycle with most of its arrows unlabeled. Which process does the arrow "
                             f"marked X represent?", x[2].capitalize(),
                   [(f[2].capitalize(), f"{f[2].capitalize()} moves {name} from “{f[0].lower()}” to "
                                        f"“{f[1].lower()}”, another arrow of the diagram.") for f in hidden],
                   sub=f"{name}_cycle", tags=tags + [name, "naming"],
                   why=f"Arrow X runs from “{x[0].lower()}” to “{x[1].lower()}”. That movement is {x[2]}.")
    name = rng.choice(["water", "carbon"] if d == "easy" else ["water", "carbon", "nitrogen", "nitrogen"])
    flows = _CYCLES[name][2]
    letters = list("ABCDEF"[:len(flows)])
    rng.shuffle(letters)
    labels = {f[2]: letter for f, letter in zip(flows, letters)}
    fig = _cycle_fig(name, labels)
    x = rng.choice(flows)
    others = [(f"Arrow {labels[f[2]]}", f"Arrow {labels[f[2]]} runs from “{f[0].lower()}” to “{f[1].lower()}”: that is {f[2]}.")
              for f in flows if f is not x]
    why = f"{x[2].capitalize()} moves {name} from “{x[0].lower()}” to “{x[1].lower()}”, which is arrow {labels[x[2]]}."
    if d == "easy":
        return ask(rng, fig, f"The diagram shows the {name} cycle with its arrows lettered. Which arrow represents {x[2]}?",
                   f"Arrow {labels[x[2]]}", others, sub=f"{name}_cycle", tags=tags + [name, "finding"], why=why)
    return ask(rng, fig, f"The diagram shows the {name} cycle with its arrows lettered. {x[3]} Which arrow does this add to?",
               f"Arrow {labels[x[2]]}", others, sub=f"{name}_cycle", tags=tags + [name, "cases"], est=100,
               why=f"This is {x[2]}. {why}")


# --------------------------------------------------------------------------- soil horizons and the atmosphere

# (name, what it is: a sentence that fits no other layer, the same as a description of the layer)
_SOIL = [
    ("O horizon", "made up mostly of leaf litter and other plant matter in the course of decomposing",
     "A layer of leaf litter and other decomposing organic matter"),
    ("A horizon", "the topsoil, where minerals are mixed with humus and most roots and soil organisms are found",
     "Topsoil: minerals mixed with humus, holding most of the roots and soil organisms"),
    ("E horizon", "the zone of leaching, left pale because water has carried its clay and iron downward",
     "A pale zone of leaching, from which water has carried clay and iron downward"),
    ("B horizon", "the subsoil, where clay and minerals washed down from the layers above collect",
     "Subsoil in which clay and minerals washed down from above have collected"),
    ("C horizon", "the parent material: broken, partly weathered rock that living things have hardly changed",
     "Partly weathered parent material, hardly changed by living things"),
    ("R horizon", "the solid bedrock that lies under the soil", "Solid, unweathered bedrock"),
]
# Altitudes as NASA gives them (the troposphere to about 12 km on average, the stratosphere to 50 km, the mesosphere
# to about 85 km); the top of the troposphere is lower at the poles and higher at the equator.
_AIR = [
    ("Thermosphere", "above 85 km", "made of very thin air that is heated by absorbing X-rays and ultraviolet radiation, and is where auroras form",
     "Very thin air, heated by the X-rays and ultraviolet radiation it absorbs; auroras form here", (100, 300)),
    ("Mesosphere", "50 to 85 km", "the one whose upper edge is the coldest part of the atmosphere and in which most meteors burn up",
     "Air that grows colder with height, to the lowest temperatures of the atmosphere; most meteors burn up here", (55, 80)),
    ("Stratosphere", "12 to 50 km", "home to the ozone layer that absorbs most of the Sun's ultraviolet radiation",
     "Air that grows warmer with height because its ozone absorbs ultraviolet radiation", (20, 45)),
    ("Troposphere", "0 to 12 km", "where nearly all weather occurs and nearly all of the atmosphere's water vapor is found",
     "The densest air, holding nearly all of the water vapor; nearly all weather occurs here", (2, 9)),
]


def _soil(rng, whole=False):
    """A soil profile: horizons, their depth ranges in centimetres, with or without an E horizon.
    ``whole`` keeps all six: with one name hidden, a layer between O and B could otherwise be A or E."""
    rows = [r for r in _SOIL if r[0] != "E horizon" or whole or rng.random() < 0.6]
    thick = {"O horizon": [4, 5, 8], "A horizon": [15, 20, 25], "E horizon": [10, 15, 20], "B horizon": [40, 50, 60], "C horizon": [40, 60, 80]}
    top, spans = 0, []
    for r in rows:
        if r[0] == "R horizon":
            spans.append((top, None))
        else:
            t = rng.choice(thick[r[0]])
            spans.append((top, top + t))
            top += t
    return rows, spans


def _span(a, b):
    return f"below {a} cm" if b is None else f"{a} to {b} cm"


@family("diagram")
def ef_layers(rng, d):
    """Soil horizons or the atmosphere: find a layer from what it is; describe an unnamed layer; say what lies at a depth or height."""
    if rng.random() < 0.6:
        rows, spans = _soil(rng, whole=d == "medium")
        names = [r[0] for r in rows]
        notes = [_span(a, b) for a, b in spans]
        sub, tags, what = "soil", ["soil_horizons"], "The diagram shows the horizons of a soil, with the depth of each below the surface."
        make = lambda labels: F.layers(list(zip(labels, notes)), caption="A soil profile", top="Surface")
        i = rng.randrange(len(rows))
        if d == "hard":
            i = rng.randrange(len(rows) - 1)
            a, b = spans[i]
            depth = rng.choice([v for v in range(a + 1, b) if v % 5 in (0, 2, 3, 7, 8)] or [a + 1])
            ask_ = f"{what} A sample is dug from a depth of {depth} cm. Which statement describes the material in it?"
            why = f"{depth} cm lies in the {names[i]} ({notes[i]}), which is {rows[i][1]}."
    else:
        rows = _AIR
        names = [r[0] for r in rows]
        notes = [r[1] for r in rows]
        sub, tags, what = "atmosphere", ["atmosphere"], "The diagram shows the lowest four layers of Earth's atmosphere, with the height of each above the surface."
        make = lambda labels: F.layers(list(zip(labels, notes)), caption="Layers of the atmosphere", bottom="Earth's surface")
        i = rng.randrange(4)
        if d == "hard":
            lo, hi = rows[i][4]
            height = rng.randrange(lo, hi + 1)
            ask_ = (f"{what} An instrument is carried to a height of {height} km. Which statement describes the air around it?")
            why = f"{height} km lies in the {names[i].lower()} ({notes[i]}), which is {rows[i][2]}."
    describe = lambda r: r[2] if len(r) == 3 else r[3]
    told = lambda r: r[1] if len(r) == 3 else r[2]
    if d == "easy":
        return ask(rng, make(names), f"{what} Which layer is {told(rows[i])}?", names[i],
                   [(n, f"The {n if sub == 'soil' else n.lower()} is {told(r)}.") for n, r in zip(names, rows) if n != names[i]],
                   sub=sub, tags=tags + ["finding"], why=f"The {names[i] if sub == 'soil' else names[i].lower()} is {told(rows[i])}.")
    if d == "medium":
        fig = make(["X" if j == i else n for j, n in enumerate(names)])
        return ask(rng, fig, f"{what} One layer is marked X in place of its name. Which statement describes layer X?", describe(rows[i]),
                   [(describe(r), f"That describes the {n if sub == 'soil' else n.lower()}.") for n, r in zip(names, rows) if n != names[i]],
                   sub=sub, tags=tags + ["naming"],
                   why=f"Layer X is the {names[i] if sub == 'soil' else names[i].lower()}: {told(rows[i])}.")
    return ask(rng, make(names), ask_, describe(rows[i]),
               [(describe(r), f"That describes the {n if sub == 'soil' else n.lower()} ({note}).") for n, r, note in zip(names, rows, notes) if n != names[i]],
               sub=sub, tags=tags + ["reading"], est=100, why=why)


# --------------------------------------------------------------------------- survivorship curves

# Each curve as (percent of the longest life span, powers of ten still alive of 10,000 born)
_CURVES = {"I": [(0, 4), (25, 3.94), (50, 3.75), (75, 3), (90, 1.6), (100, 0)],
           "II": [(0, 4), (25, 3), (50, 2), (75, 1), (100, 0)],
           "III": [(0, 4), (8, 2.8), (25, 2), (50, 1.4), (75, 1), (100, 0)]}
_READ = {"I": [75], "II": [25, 50, 75], "III": [25, 75]}                       # where a curve crosses a grid line
_LIVES = {"I": ["Elephants, which bear one calf at a time and guard it for years",
                "Humans in a country with good medical care",
                "Whales, which bear a single calf and nurse it for a year or more"],
          "II": ["Songbirds, whose risk of dying is about the same in every year of life",
                 "Lizards that are taken by predators at about the same rate at every age",
                 "Squirrels, whose risk of dying is about the same in every year of life"],
          "III": ["Oysters, which release millions of eggs and give the young no care",
                  "Oak trees, which drop thousands of acorns, few of which become saplings",
                  "Sea turtles, which bury a hundred eggs in the sand and leave them"]}
_DEATHS = {"I": "Low through most of the life span, then rising steeply among the oldest",
           "II": "About the same fraction of the survivors at every age",
           "III": "Very high among the youngest, then low for the few that survive"}
_DEATH_TRAP = ("The same number of individuals in every quarter of the life span",
               "The vertical scale goes up by a factor of ten at each line, so a straight line means the same fraction, not the same number.")


def _survivorship(rng):
    order = ["I", "II", "III"]
    rng.shuffle(order)
    by_letter = dict(zip("ABC", order))
    at = {"I": (45, 3.4), "II": (60, 2.25), "III": (40, 0.8)}          # clear of all three curves
    lines = [F.line(letter, _CURVES[kind], curve=kind != "II", label_at=at[kind]) for letter, kind in by_letter.items()]
    alt = (" ".join(f"Curve {letter}: " + ", ".join(f"{10 ** y:,.0f} alive at {x}%" for x, y in _CURVES[kind] if float(y).is_integer()) + "."
                      for letter, kind in by_letter.items())
           + " These are three survivorship curves for 10,000 individuals born, on a vertical scale that rises by a factor of ten "
             "at each line. Horizontal axis: percent of the longest life span, 0 to 100.")
    # a short axis title: a long one runs into the wide labels of this scale
    fig = F.graph("Survivorship curves", "Percent of the longest life span", "Survivors", (0, 100, 25),
                  F.axis(0, 4, ticks=[(0, "1"), (1, "10"), (2, "100"), (3, "1,000"), (4, "10,000")]), lines=lines, alt=alt)
    return by_letter, fig


@family("graph")
def ef_survivorship(rng, d):
    """Survivorship curves: match a curve to an organism; read a number alive; say how deaths are spread over a life."""
    by_letter, fig = _survivorship(rng)
    tags = ["survivorship"]
    intro = ("The graph shows three survivorship curves. Each starts with 10,000 individuals born, and the vertical scale rises by "
             "a factor of ten at each grid line.")
    letter = rng.choice("ABC")
    kind = by_letter[letter]
    if d == "easy":
        right = rng.choice(_LIVES[kind])
        wrong = [(w, f"That is a type {k} pattern: {_DEATHS[k][0].lower() + _DEATHS[k][1:]}.") for k in _LIVES if k != kind for w in rng.sample(_LIVES[k], 2)]
        shape = {"I": "stays high through most of the life span and falls steeply at the end",
                 "II": "falls along a straight line, losing the same fraction at every age",
                 "III": "falls steeply at the very start and then levels off"}[kind]
        return ask(rng, fig, f"{intro} Which organism is curve {letter} most likely to describe?", right, wrong, sub="survivorship",
                   tags=tags + ["matching"], why=f"Curve {letter} {shape}: a type {kind} curve.")
    if d == "medium":
        at = rng.choice(_READ[kind])
        y = dict(_CURVES[kind])[at]
        show = lambda p: f"{10 ** p:,.0f}"
        wrong = [(show(p), "Follow the curve to that point on the horizontal axis, then read across to the vertical scale.")
                 for p in (0, 1, 2, 3) if p != y]
        wrong += [(f"{10000 * (100 - at) // 100:,}", "The vertical scale is not evenly spaced: each grid line is ten times the one below."),
                  (f"{10000 * at // 100:,}", "The vertical scale is not evenly spaced: each grid line is ten times the one below.")]
        return ask(rng, fig, f"{intro} For the population of curve {letter}, about how many individuals are still alive at {at}% of "
                             f"the longest life span?", show(y), wrong, sub="survivorship", tags=tags + ["reading"],
                   why=f"At {at}% on the horizontal axis, curve {letter} is at the grid line for {show(y)}.",
                   check=lambda v: f"At {at}% of the life span, curve {letter} crosses the grid line for {show(y)}, not a point for {_w(v)}.")
    wrong = [(_DEATHS[k], f"That describes a type {k} curve.") for k in _DEATHS if k != kind] + [_DEATH_TRAP]
    return ask(rng, fig, f"{intro} Which statement describes how deaths are spread over the life span in the population of curve "
                         f"{letter}?", _DEATHS[kind], wrong, sub="survivorship", tags=tags + ["death_rate"], est=100,
               why=f"Curve {letter} is a type {kind} curve. " + {
                   "I": "It is nearly level until late in life, so few die young, and it drops steeply at the end.",
                   "II": "On this scale a straight line loses the same fraction of the survivors in each equal stretch of time.",
                   "III": "It drops by a factor of a hundred in the first quarter of the life span and only a little after that."}[kind])


# --------------------------------------------------------------------------- the demographic transition

_STAGES = {1: "Both the birth rate and the death rate are high, so the population grows slowly if at all",
           2: "The death rate falls quickly while the birth rate stays high, so the population grows fast",
           3: "The birth rate falls toward the death rate, so growth slows",
           4: "Both the birth rate and the death rate are low, so the population is nearly stable"}


def _transition(rng):
    b = [rng.choice([40, 45]), 0, 0, 0, 0]
    b[1] = b[0]
    dth = [b[0] - 5, b[0] - 5, rng.choice([10, 15, 20]), 10, 10]
    b[2] = rng.choice([v for v in (35, 40, 45) if v <= b[0] and v - dth[2] in (20, 25, 35)] or [0])
    b[3] = rng.choice([15, 20])
    b[4] = rng.choice([10, 15])
    if not b[2] or b[4] > b[3]:
        raise Degenerate("no tidy transition")
    xs = range(5)
    fig = F.graph("A country's birth and death rates", "Stage of the demographic transition", "Rate (per 1,000 people per year)",
                  F.axis(0, 4, ticks=[(0.5, "Stage 1"), (1.5, "Stage 2"), (2.5, "Stage 3"), (3.5, "Stage 4")]), (0, 50, 10),
                  lines=[F.line("Birth rate", list(zip(xs, b))), F.line("Death rate", list(zip(xs, dth)))],
                  vlines=[{"x": x, "label": ""} for x in (1, 2, 3)], legend=True,
                  alt=("Birth rate " + ", ".join(map(str, b)) + " and death rate " + ", ".join(map(str, dth)) + " per 1,000 people per "
                       "year, at the start of Stage 1 and at the end of Stages 1, 2, 3 and 4, joined by straight lines. Dashed lines "
                       "divide the graph into the four stages of the demographic transition. Vertical axis: 0 to 50."))
    return b, dth, fig


_WHEN = ["start of Stage 1", "end of Stage 1", "end of Stage 2", "end of Stage 3", "end of Stage 4"]


@family("graph")
def ef_transition(rng, d):
    """The demographic transition: recognize a stage; the rate of natural increase; a doubling time from the graph."""
    b, dth, fig = _transition(rng)
    tags = ["demographic_transition"]
    intro = ("The graph shows a country's birth rate and death rate as it passes through the four stages of the demographic "
             "transition. Dashed lines mark the end of each stage.")
    if d == "easy":
        k = rng.choice([1, 2, 3, 4])
        text_ = _STAGES[k][0].lower() + _STAGES[k][1:]
        return ask(rng, fig, f"{intro} In which stage is it true that {text_.split(', so')[0]}?", f"Stage {k}",
                   [(f"Stage {j}", f"In stage {j}, {_STAGES[j][0].lower() + _STAGES[j][1:]}.") for j in _STAGES if j != k],
                   sub="demographic_transition", tags=tags + ["stages"], why=f"In stage {k}, {text_}.")
    pc = lambda v: f"{n_(v)}%"
    if d == "medium":
        i = rng.choice([1, 2, 3])
        gap = b[i] - dth[i]
        r = Fraction(gap, 10)
        wrong = [(gap, "That is the increase per 1,000 people. Divide by 10 for a percent."), (Fraction(b[i], 10), "Subtract the death rate from the birth rate first."),
                 (Fraction(b[i] + dth[i], 10), "Subtract the death rate; do not add it."), (Fraction(dth[i], 10), "That uses the death rate alone."),
                 (r * 2, "Natural increase is births minus deaths, per 1,000, divided by 10."), (r / 2, "Natural increase is births minus deaths, per 1,000, divided by 10."),
                 (Fraction(gap, 100), "Per 1,000 to percent is a division by 10, not by 100."),
                 (Fraction(gap, 1000), f"{n_(Fraction(gap, 1000))} is the rate as a decimal. Multiply by 100 for a percent.")]
        return ask(rng, fig, f"{intro} What is the country's rate of natural increase at the {_WHEN[i]}?", pc(r),
                   [(pc(v), note) for v, note in wrong if v > 0], sub="demographic_transition", tags=tags + ["natural_increase"],
                   why=f"At the {_WHEN[i]} the birth rate is {b[i]} and the death rate {dth[i]} per 1,000: an increase of {gap} per "
                       f"1,000, which is {pc(r)}.")
    pool = [i for i in (1, 2, 3) if b[i] - dth[i] in (5, 10, 20, 25, 35)]
    i = rng.choice(pool)
    gap = b[i] - dth[i]
    years = Fraction(700, gap)
    yr = lambda v: f"{n_(v)} years"
    wrong = [(Fraction(70, gap), "Use the growth rate as a percent: divide the increase per 1,000 by 10 before dividing into 70."),
             (Fraction(700, b[i]), "Use births minus deaths, not the birth rate alone."), (years * 2, "Doubling time is 70 divided by the percent growth rate."),
             (years / 2, "Doubling time is 70 divided by the percent growth rate."), (Fraction(gap * 7, 10), "Divide 70 by the growth rate; do not multiply."),
             (Fraction(100 * 10, gap), "The rule uses 70, not 100.")]
    return ask(rng, fig, f"{intro} If the rates at the {_WHEN[i]} stayed as they are there, about how long would the population "
                         f"take to double? Use the rule of 70.", yr(years), [(yr(v), note) for v, note in wrong if v != years and (v * 2).denominator == 1],
               sub="demographic_transition", tags=tags + ["doubling_time"], est=110,
               why=f"At the {_WHEN[i]} the birth rate is {b[i]} and the death rate {dth[i]} per 1,000, so the population grows by "
                   f"{n_(Fraction(gap, 10))}% a year. 70 ÷ {n_(Fraction(gap, 10))} = {n_(years)} years.",
               check=lambda v: f"Doubling in {_w(v, 1)} years goes with growth of about {_w(70 / v, 1)}% a year. Here it is {n_(Fraction(gap, 10))}%.")


# --------------------------------------------------------------------------- a temperature inversion

_CITIES = ["a valley city", "a city in a mountain basin", "a coastal city", "a city on a plain ringed by hills"]


@family("graph")
def ef_inversion(rng, d):
    """Air temperature against altitude with an inversion: read a temperature; find the inversion; measure it."""
    base = rng.choice([200, 300, 400, 500])
    top = base + rng.choice([200, 300])
    rise = rng.choice([2, 3, 4, 5])
    t0 = rng.choice([14, 16, 18, 20, 22])
    t1 = t0 - base // 100                                    # the air cools by 1°C for each 100 m, outside the inversion
    t2 = t1 + rise
    t3 = t2 - (1000 - top) // 100
    pts = [(t0, 0), (t1, base), (t2, top), (t3, 1000)]
    lo, hi = min(t for t, _ in pts) - 1, max(t for t, _ in pts) + 1
    city = rng.choice(_CITIES)
    fig = F.graph(f"Air temperature above {city}", "Temperature (°C)", "Altitude (m)", (lo, hi, 1), (0, 1000, 100),
                  lines=[F.line("", pts)],
                  alt=("Temperature by altitude: " + ", ".join(f"{t}°C at {z:,} m" for t, z in pts) + ", joined by straight lines. "
                       f"Horizontal axis: temperature, {lo} to {hi}°C. Vertical axis: altitude, 0 to 1,000 m."))
    tags = ["thermal_inversion"]
    intro = f"The graph shows the air temperature at different altitudes above {city} one calm, clear morning."
    deg = lambda v: f"{n_(v)}°C"
    if d == "easy":
        spots = {0: t0, base: t1, top: t2, 1000: t3}
        for z in range(100, base, 100):
            spots[z] = t0 - z // 100
        for z in range(top + 100, 1000, 100):
            spots[z] = t2 - (z - top) // 100
        z = rng.choice(sorted(spots))
        v = spots[z]
        wrong = [(u, "Find the altitude on the vertical axis, read across to the line, then down to the temperature.")
                 for u in sorted(set(spots.values()) | {v + k for k in (-3, -2, -1, 1, 2, 3)}) if u != v]
        return ask(rng, fig, f"{intro} What is the air temperature at an altitude of {z:,} m?", deg(v),
                   [(deg(u), note) for u, note in wrong], sub="thermal_inversion", tags=tags + ["reading"],
                   why=f"At {z:,} m on the vertical axis, the line is at {deg(v)}.")
    span = lambda a, b: f"From {a:,} m to {b:,} m"
    if d == "medium":
        return ask(rng, fig, f"{intro} A temperature inversion is a layer in which the air grows warmer with height. Between which "
                             f"altitudes does the inversion lie?", span(base, top),
                   [(span(0, base), "There the air cools with height, which is the usual pattern."),
                    (span(top, 1000), "There the air cools with height, which is the usual pattern."),
                    (span(0, top), "Only the upper part of that stretch warms with height."),
                    (span(base, 1000), "Only the lower part of that stretch warms with height."),
                    (span(base - 100, top), f"Between {base - 100:,} m and {base:,} m the air still cools with height."),
                    (span(base, top + 100), f"Between {top:,} m and {top + 100:,} m the air cools with height again."),
                    (span(base + 100, top + 100), f"Between {top:,} m and {top + 100:,} m the air cools with height again.")],
                   sub="thermal_inversion", tags=tags + ["finding"],
                   why=f"From {base:,} m to {top:,} m the temperature rises from {deg(t1)} to {deg(t2)}. Below and above that layer "
                       f"it falls with height. Cooler air under the warm layer cannot rise through it, so pollutants are trapped.")
    if rng.random() < 0.5:
        wrong = [(t0 - t1, "That is how much the air cools below the inversion."), (t2 - t3, "That is how much the air cools above the inversion."),
                 (abs(t0 - t2), "Compare the top of the inversion with its base, not with the ground."), (rise + 1, "Read both ends of the warming stretch of the line."),
                 (rise - 1, "Read both ends of the warming stretch of the line."), (rise + 2, "Read both ends of the warming stretch of the line."),
                 (rise + 3, "Read both ends of the warming stretch of the line.")]
        return ask(rng, fig, f"{intro} In the inversion layer the air grows warmer with height. How much warmer is the air at the top "
                             f"of the inversion layer than at its base?", deg(rise), [(deg(v), note) for v, note in wrong if v > 0],
                   sub="thermal_inversion", tags=tags + ["measuring"], est=100,
                   why=f"The inversion runs from {base:,} m ({deg(t1)}) to {top:,} m ({deg(t2)}): {deg(t2)} − {deg(t1)} = {deg(rise)}.",
                   check=lambda v: f"The base is at {deg(t1)}. A rise of {_w(v)}°C would bring the top to {_w(t1 + v)}°C, and the line reaches {deg(t2)}.")
    rate = Fraction(rise * 100, top - base)
    if (rate * 2).denominator != 1 or rate == 1:
        raise Degenerate("an untidy rate, or the rate at which the air cools elsewhere")
    per = lambda v: f"{n_(v)}°C per 100 m"
    wrong = [(Fraction(rise), "That is the whole rise. Divide it by the thickness of the layer in hundreds of meters."),
             (Fraction(1), "That is the rate at which the air cools outside the inversion."), (rate * 2, "Divide the rise in temperature by the thickness of the layer in hundreds of meters."),
             (rate / 2, "Divide the rise in temperature by the thickness of the layer in hundreds of meters."),
             (Fraction(rise * 100, top), "Divide by the thickness of the inversion layer, not by its height above the ground."),
             (Fraction(t2 * 100, top), "Use the change in temperature across the layer, not the temperature at its top.")]
    return ask(rng, fig, f"{intro} In the inversion layer the air grows warmer with height. At what average rate does the "
                         f"temperature rise with altitude in that layer?", per(rate),
               [(per(v), note) for v, note in wrong if v != rate and (v * 100).denominator == 1], sub="thermal_inversion",
               tags=tags + ["measuring"], est=110,
               why=f"The temperature rises {deg(rise)} between {base:,} m and {top:,} m, a layer {top - base} m thick: "
                   f"{rise} ÷ {(top - base) // 100} = {n_(rate)}°C per 100 m.",
               check=lambda v: f"At {_w(v)}°C for each 100 m, a layer {top - base} m thick would warm by {_w(v * (top - base) / 100)}°C. It warms by {rise}°C.")


# --------------------------------------------------------------------------- biomagnification

# (the toxin, where, the chain from the top down)
_CHAINS = [("DDT", "a lake", ["Ospreys", "Trout", "Minnows", "Zooplankton"]),
           ("methylmercury", "a coastal sea", ["Swordfish", "Mackerel", "Anchovies", "Zooplankton"]),
           ("PCBs", "a large lake", ["Herring gulls", "Lake trout", "Smelt", "Zooplankton"]),
           ("DDT", "an estuary", ["Cormorants", "Needlefish", "Silversides", "Zooplankton"]),
           ("methylmercury", "a reservoir", ["Bald eagles", "Bass", "Shiners", "Zooplankton"])]
# Why each stays in the body: DDT and PCBs dissolve in fat; methylmercury binds to protein, most of it in muscle.
_KEPT = {"DDT": "DDT dissolves in body fat and is hardly broken down", "PCBs": "PCBs dissolve in body fat and are hardly broken down",
         "methylmercury": "Methylmercury binds to protein in muscle and leaves the body very slowly"}


@family("diagram")
def ef_biomagnification(rng, d):
    """A toxin up a food chain: the factor at one step; the factor over the whole chain; a missing level at a constant factor."""
    toxin, place, chain = rng.choice(_CHAINS)
    tags = ["biomagnification"]
    ppm = lambda v: f"{n_(v)} ppm"
    times = lambda v: f"{n_(v)} times"
    if d == "hard":
        f = rng.choice([4, 5, 10, 20])
        c = Fraction(rng.choice([2, 4]), 1000)              # parts per million in the smallest animals; the top of a chain reaches a few ppm
        start = rng.choice([0, 1])                           # three levels in a row of the chain
        names = chain[::-1][start:start + 3][::-1]
        vals = [c * f * f, c * f, c]
        fig = F.layers([(names[0], ppm(vals[0])), (names[1], "?"), (names[2], ppm(vals[2]))], shape="pyramid",
                       caption=f"{toxin[0].upper() + toxin[1:]} in the tissues of organisms in {place}")
        wrong = [((vals[0] + vals[2]) / 2, "That is halfway between the two. The concentration is multiplied by the same factor at each step, not raised by the same amount."),
                 (vals[2] * f * f / 2, "Half of the top value assumes the last step doubles; find the factor that, used twice, takes the bottom value to the top one."),
                 (vals[2] * 2, "Find the factor that, used twice, takes the bottom value to the top one."), (vals[1] * 2, "Find the factor that, used twice, takes the bottom value to the top one."),
                 (vals[1] / 2, "Find the factor that, used twice, takes the bottom value to the top one."), (vals[0] / 2, "Find the factor that, used twice, takes the bottom value to the top one."),
                 (vals[1] / 4, "Find the factor that, used twice, takes the bottom value to the top one."), (vals[2] * 3, "Find the factor that, used twice, takes the bottom value to the top one.")]
        return ask(rng, fig, f"The pyramid shows the concentration of {toxin} in the tissues of three organisms of a food chain in "
                             f"{place}. The concentration is multiplied by the same factor at each step up the chain. What "
                             f"concentration belongs at the level marked “?”", ppm(vals[1]),
                   [(ppm(v), note) for v, note in wrong if v != vals[1]], sub="toxics", tags=tags + ["missing_level"], est=110,
                   why=f"From {ppm(vals[2])} to {ppm(vals[0])} is a factor of {n_(f * f)} over two steps, so each step multiplies by "
                       f"{f}: {ppm(vals[2])} × {f} = {ppm(vals[1])}.")
    for _ in range(100):
        fs = [rng.choice([4, 5, 8, 10, 20]) for _ in range(3)]
        if len(set(fs)) == 3:
            break
    c = Fraction(rng.choice([2, 4, 5]), 1000)
    vals = [c]
    for f in fs:
        vals.append(vals[-1] * f)
    fig = F.layers([(name, ppm(v)) for name, v in zip(chain, reversed(vals))], shape="pyramid",
                   caption=f"{toxin[0].upper() + toxin[1:]} in the tissues of organisms in {place}")
    intro = f"The pyramid shows the concentration of {toxin} in the tissues of four organisms of a food chain in {place}."
    up = chain[::-1]                                         # bottom of the chain first
    if d == "easy":
        i = rng.randrange(3)
        wrong = [(fs[j], f"That is the step from {up[j].lower()} to {up[j + 1].lower()}.") for j in range(3) if j != i]
        wrong += [(vals[i + 1] - vals[i], "That is the difference in ppm. A factor is one concentration divided by the other."),
                  (fs[i] * 10, "Divide the higher concentration by the lower one."), (Fraction(fs[i], 2), "Divide the higher concentration by the lower one."),
                  (fs[i] * 2, "Divide the higher concentration by the lower one.")]
        return ask(rng, fig, f"{intro} How many times as concentrated is the {toxin} in {up[i + 1].lower()} as in {up[i].lower()}?",
                   times(fs[i]), [(times(v), note) for v, note in wrong if v != fs[i]], sub="toxics", tags=tags + ["one_step"],
                   why=f"{ppm(vals[i + 1])} ÷ {ppm(vals[i])} = {fs[i]}.",
                   check=lambda v: f"{_w(v)} × {ppm(vals[i])} = {_w(v * float(vals[i]), 4)} ppm. The pyramid shows {ppm(vals[i + 1])}.")
    total = fs[0] * fs[1] * fs[2]
    wrong = [(sum(fs), "The factors of the three steps multiply; they do not add."), (fs[2], f"That is the last step alone, from {up[2].lower()} to {up[3].lower()}."),
             (fs[0] * fs[1], f"That is the factor from {up[0].lower()} to {up[2].lower()}."), (fs[1] * fs[2], f"That is the factor from {up[1].lower()} to {up[3].lower()}."),
             (total * fs[0], f"That counts the step from {up[0].lower()} to {up[1].lower()} twice."),
             (total * fs[1], f"That counts the step from {up[1].lower()} to {up[2].lower()} twice."), (total * fs[2], f"That counts the step from {up[2].lower()} to {up[3].lower()} twice."),
             (Fraction(total, 10), "Divide the top concentration by the bottom one.")]
    return ask(rng, fig, f"{intro} How many times as concentrated is the {toxin} in {up[3].lower()} as in {up[0].lower()}?",
               times(total), [(times(v), note) for v, note in wrong if v != total], sub="toxics", tags=tags + ["whole_chain"],
               why=f"{ppm(vals[3])} ÷ {ppm(vals[0])} = {n_(total)}. {_KEPT[toxin]}, so each consumer "
                   f"carries what was in everything it ate.")
