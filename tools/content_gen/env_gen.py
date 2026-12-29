"""Concept tables and calculation families for AP Environmental Science."""
from __future__ import annotations

from .ap_core import Degenerate, by_rank, dec, retrying, table_of, text
from . import env_data
from .concept_gen import CARDS as CONCEPT_CARDS, topic
from .env_data import ed_age, ed_dose, ed_energy, ed_population, ed_trend, ed_water, explain
from . import env_figures as _ef
from .teaching_ap import card
from .util import units

TAGS = ["environmental_science"]

# Pairs of concepts too close to be offered against each other (one is a kind
# of the other, or a situation showing one fairly shows both).
OVERLAPS = {
    "env_ecosystems": "competition ~ resource partitioning; predation ~ parasitism; estuary ~ wetland",
    "env_cycles": ("gross primary productivity ~ net primary productivity; trophic level ~ ten percent rule, food web; "
                   "nitrogen fixation ~ denitrification; carbon cycle ~ decomposer; transpiration ~ infiltration"),
    "env_biodiversity": ("ecosystem services ~ provisioning service, regulating service; "
                         "pioneer species ~ primary succession, secondary succession; "
                         "island biogeography ~ species richness, habitat fragmentation; "
                         "ecosystem services ~ cultural service, supporting service; "
                         "ecological tolerance ~ indicator species"),
    "env_populations": ("carrying capacity ~ overshoot; total fertility rate ~ replacement-level fertility, demographic transition; "
                        "survivorship curve ~ r-selected species, K-selected species; "
                        "demographic transition ~ age structure diagram; generalist species ~ r-selected species; "
                        "specialist species ~ K-selected species; "
                        "density-dependent factor ~ carrying capacity, overshoot; biotic potential ~ r-selected species; "
                        "demographic transition ~ infant mortality rate"),
    "env_earth": ("porosity ~ permeability, soil texture; soil horizon ~ soil texture; permeability ~ soil texture; "
                  "Coriolis effect ~ El Niño, La Niña"),
    "env_agriculture": ("salinization ~ waterlogging; Green Revolution ~ monoculture; "
                        "integrated pest management ~ pesticide resistance; drip irrigation ~ salinization; "
                        "tilling ~ slash-and-burn agriculture; overgrazing ~ concentrated animal feeding operation; "
                        "desertification ~ overgrazing, salinization, tilling; "
                        "integrated pest management ~ crop rotation, genetically engineered crop; "
                        "Green Revolution ~ genetically engineered crop"),
    "env_land": ("surface mining ~ overburden, tailings; tailings ~ overburden; clearcutting ~ selective cutting; "
                 "urban sprawl ~ impervious surface; tragedy of the commons ~ maximum sustainable yield, bycatch; "
                 "maximum sustainable yield ~ selective cutting"),
    "env_energy": ("nonrenewable resource ~ coal, natural gas; natural gas ~ hydraulic fracturing; "
                   "nuclear fission ~ radioactive half-life; photovoltaic cell ~ passive solar design; coal ~ natural gas; "
                   "crude oil ~ nonrenewable resource, coal, natural gas, hydraulic fracturing"),
    "env_air": ("primary pollutant ~ particulate matter, volatile organic compound, radon; "
                "secondary pollutant ~ photochemical smog, acid deposition; photochemical smog ~ thermal inversion, "
                "volatile organic compound; scrubber ~ electrostatic precipitator; "
                "particulate matter ~ electrostatic precipitator, asbestos; "
                "carbon monoxide ~ primary pollutant, catalytic converter; asbestos ~ primary pollutant"),
    "env_pollution": ("eutrophication ~ hypoxia, nonpoint source, biochemical oxygen demand; "
                      "hypoxia ~ biochemical oxygen demand; bioaccumulation ~ biomagnification; "
                      "sanitary landfill ~ leachate; point source ~ leachate; "
                      "thermal pollution ~ hypoxia, point source; "
                      "persistent organic pollutant ~ bioaccumulation, biomagnification"),
    "env_global": ("stratospheric ozone depletion ~ chlorofluorocarbons; greenhouse effect ~ global warming potential; "
                   "albedo ~ positive feedback loop; ocean acidification ~ coral bleaching; "
                   "greenhouse effect ~ positive feedback loop; "
                   "hydrofluorocarbons ~ global warming potential, greenhouse effect"),
}


def _t(skill, title, intro, block, extra=()):
    return topic(skill, title, intro, block, prefix="ev_" + skill.split("_", 1)[1][:6], tags=TAGS, extra=extra,
                 overlap=OVERLAPS.get(skill, ""))


def _nq(rng, prompt, right, wrong, *, sub, why, tags=(), check=None):
    seen, opts = {right}, []
    for w, note in wrong:
        if w not in seen:
            seen.add(w)
            opts.append((w, note))
    if len(opts) < 3:
        raise Degenerate(prompt, right, wrong)
    body = text(rng, prompt, right, by_rank(rng, right, opts), sub=sub, why=why, tags=TAGS + list(tags))
    return explain(body, check) if check else body


def _n(x, places=2):
    """1234.5 -> '1,234.5'"""
    s = dec(x, places)
    whole, _, frac = s.partition(".")
    return f"{int(whole):,}" + ("." + frac if frac else "")


# One slot of a topic's list can draw from several figure families, so that a
# lesson shows a diagram about as often whichever of them it is.
ef_energy_and_matter = _ef.mixed("ef_energy_and_matter", _ef.ef_energy_pyramid, _ef.ef_cycle, _ef.ef_cycle)
ef_population_graphs = _ef.mixed("ef_population_graphs", _ef.ef_survivorship, _ef.ef_transition)


# --------------------------------------------------------------------------- calculations

@retrying
def ev_trophic(rng, d):
    """Energy passed between trophic levels, and net primary productivity."""
    levels = ["producers", "primary consumers", "secondary consumers", "tertiary consumers"]
    place = rng.choice(["grassland", "lake", "salt marsh", "forest", "kelp bed", "prairie"])
    if d == "easy":
        e = rng.choice([20000, 40000, 50000, 60000, 80000, 90000, 120000])
        return _nq(rng, f"The producers in a {place} store {e:,} kJ of energy. Using the 10% rule, about how much of that "
                        f"energy is stored by the primary consumers?", f"{e // 10:,} kJ",
                   [(f"{e // 100:,} kJ", "That is two levels up, at the secondary consumers."),
                    (f"{e * 9 // 10:,} kJ", "That is the energy lost, not the energy passed on."),
                    (f"{e:,} kJ", "Most of the energy is lost as heat at each step."),
                    (f"{e // 2:,} kJ", "About one tenth, not one half, is passed on.")],
                   sub="energy_flow", tags=["trophic"], why=f"About 10% moves up one level: 0.10 × {e:,} = {e // 10:,} kJ.",
                   check=lambda v: f"{_n(v)} kJ would be {_n(100 * v / e, 1)}% of the producers' energy. The rule says about 10%.")
    if d == "medium":
        e = rng.choice([200000, 400000, 500000, 600000, 800000, 1000000])
        up = rng.choice([2, 3])
        got = e // 10 ** up
        if rng.random() < 0.5:
            return _nq(rng, f"The producers in a {place} store {e:,} kJ. Using the 10% rule, about how much energy is "
                            f"stored by the {levels[up]}?", f"{got:,} kJ",
                       [(f"{got * 10:,} kJ", "That is one level too low in the chain."),
                        (f"{got // 10:,} kJ", "That is one level too high in the chain."),
                        (f"{e * up // 10:,} kJ", "Take 10% at each step; do not multiply 10% by the number of steps."),
                        (f"{e // 10 // up:,} kJ", "Take 10% at each step; do not divide by the number of steps.")],
                       sub="energy_flow", tags=["trophic"],
                       why=f"Each step keeps about 10%, so {up} steps keep {dec(100 / 10 ** up, 1)}%: {got:,} kJ.",
                       check=lambda v: f"{_n(v)} kJ would be {_n(100 * v / e, 3)}% of the producers' energy. After {up} steps of 10%, {dec(100 / 10 ** up, 1)}% is left.")
        return _nq(rng, f"The {levels[up]} in a {place} store {got:,} kJ. Using the 10% rule, about how much energy did "
                        f"the producers store?", f"{e:,} kJ",
                   [(f"{e // 10:,} kJ", "That is one level short of the producers."),
                    (f"{e * 10:,} kJ", "That is one step too many."),
                    (f"{got * 10 * up:,} kJ", "Multiply by 10 at each step; do not multiply 10 by the number of steps."),
                    (f"{got // 10:,} kJ", "Energy is larger, not smaller, lower in the chain.")],
                   sub="energy_flow", tags=["trophic"],
                   why=f"Going down the chain, multiply by 10 at each of {up} steps: {got:,} × {10 ** up:,} = {e:,} kJ.",
                   check=lambda v: f"From {_n(v)} kJ, {up} steps of 10% would leave {_n(v / 10 ** up)} kJ for the {levels[up]}, not {got:,}.")
    # Net productivity typical of the place (kcal/m² per year), and respiration at 44% to 67% of
    # gross productivity: at Silver Springs, Florida, plants respired about 63% of what they fixed.
    place, typical = rng.choice([("grassland", (2000, 2400, 2500)), ("prairie", (2000, 2400, 2500)),
                                 ("lake", (2000, 2400, 2500)), ("forest", (5000, 6000, 7000)),
                                 ("salt marsh", (7000, 8000, 9000)), ("kelp bed", (7000, 8000, 9000))])
    npp = rng.choice(typical)
    resp = npp * rng.choice([4, 5, 6, 8, 10]) // 5
    gpp = npp + resp
    if rng.random() < 0.5:
        return _nq(rng, f"The producers in a {place} have a gross primary productivity of {gpp:,} kcal/m² per year and use "
                        f"{resp:,} kcal/m² per year in respiration. Using the 10% rule, about how much energy is available "
                        f"to become biomass in the primary consumers?", f"{npp // 10:,} kcal/m² per year",
                   [(f"{gpp // 10:,} kcal/m² per year", "Subtract respiration first; consumers can eat only net productivity."),
                    (f"{npp:,} kcal/m² per year", "That is net primary productivity; only about 10% of it moves up."),
                    (f"{resp // 10:,} kcal/m² per year", "Respiration is energy the plants have already used."),
                    (f"{(gpp + resp) // 10:,} kcal/m² per year", "Respiration is subtracted from gross productivity, not added.")],
                   sub="productivity", tags=["npp"],
                   why=f"NPP = GPP − respiration = {gpp:,} − {resp:,} = {npp:,}. About 10% of that, {npp // 10:,}, moves up.",
                   check=lambda v: f"Net productivity is {npp:,}. {_n(v)} would be {_n(100 * v / npp, 1)}% of it, and the rule says about 10%.")
    too_small = "Gross productivity is larger than net; add respiration."
    return _nq(rng, f"A {place} has a net primary productivity of {npp:,} kcal/m² per year. Its producers use {resp:,} "
                    f"kcal/m² per year in respiration. What is its gross primary productivity?", f"{gpp:,} kcal/m² per year",
               [(f"{npp - resp:,} kcal/m² per year", too_small) if npp > resp else
                (f"{npp // 2:,} kcal/m² per year", f"That is less than the net productivity, {npp:,}. Gross productivity is always larger: add respiration."),
                (f"{npp:,} kcal/m² per year", "That is net productivity; gross also includes what the plants respire."),
                (f"{npp * 10:,} kcal/m² per year", "The 10% rule is about transfer between levels, not about respiration."),
                (f"{resp:,} kcal/m² per year", "That is respiration alone.")],
               sub="productivity", tags=["npp"], why=f"GPP = NPP + respiration = {npp:,} + {resp:,} = {gpp:,}.",
               check=lambda v: (f"Take away respiration, and {_n(v)} would leave {_n(v - resp)} of net productivity, not {npp:,}." if v > resp else
                                f"The plants use {resp:,} in respiration alone, so they must fix more than {_n(v)}."))


@retrying
def ev_growth(rng, d):
    """Population growth rate and doubling time (rule of 70)."""
    country = rng.choice(["Country A", "Country B", "A country", "An island nation", "A region"])
    if d == "easy":
        r, t = rng.choice([(1, 70), (2, 35), (5, 14), (7, 10), (10, 7), (14, 5), (3.5, 20), (0.5, 140)])
        thing = rng.choice(["population", "city's population", "herd", "town's energy use"])
        return _nq(rng, f"A {thing} grows at a steady {dec(r, 1)}% per year. Using the rule of 70, about how long will it "
                        f"take to double?", f"{t} years",
                   [(f"{dec(100 / r, 1)} years", "Divide 70, not 100, by the percent growth rate."),
                    (f"{dec(t * 2, 0)} years", "That is the time to grow fourfold."),
                    (f"{dec(70 * r, 0)} years", "Divide 70 by the rate; do not multiply."),
                    (f"{dec(t / 2, 1)} years", "Divide 70 by the growth rate.")],
                   sub="population_math", tags=["rule_of_70"], why=f"Doubling time ≈ 70 ÷ {dec(r, 1)} = {t} years.",
                   check=lambda v: f"Doubling in {_n(v, 1)} years goes with growth of 70 ÷ {_n(v, 1)} = {_n(70 / v, 1)}% a year, not {dec(r, 1)}%.")
    cdr = rng.choice([5, 6, 7, 8, 9, 10, 12])
    if d == "medium":
        diff = rng.choice([4, 8, 10, 12, 15, 18, 20, 24, 25, 30])
        cbr = cdr + diff
        return _nq(rng, f"{country} has a crude birth rate of {cbr} per 1,000 people and a crude death rate of {cdr} per "
                        f"1,000. Ignoring migration, what is its annual rate of population growth?", f"{dec(diff / 10, 1)}%",
                   [(f"{diff}%", "The rates are per 1,000; divide the difference by 10 to get a percent."),
                    (f"{dec((cbr + cdr) / 10, 1)}%", "Subtract deaths from births; do not add them."),
                    (f"{dec(cbr / 10, 1)}%", "Subtract the death rate before converting to a percent."),
                    (f"{dec(diff / 100, 2)}%", "Divide the difference per 1,000 by 10, not by 100.")],
                   sub="population_math", tags=["growth_rate"],
                   why=f"({cbr} − {cdr}) per 1,000 = {diff} per 1,000 = {dec(diff / 10, 1)} per 100, or {dec(diff / 10, 1)}%.",
                   check=lambda v: f"{_n(v)}% means {_n(10 * v, 1)} more people for every 1,000. Births less deaths are {diff} for every 1,000.")
    diff, t = rng.choice([(7, 100), (10, 70), (14, 50), (20, 35), (28, 25), (35, 20)])
    cbr = cdr + diff
    return _nq(rng, f"{country} has a crude birth rate of {cbr} per 1,000 and a crude death rate of {cdr} per 1,000, with "
                    f"no net migration. If these rates hold, about how long will its population take to double?", f"{t} years",
               [(f"{dec(70 / diff, 1)} years", "Convert the growth rate to a percent first: divide the difference by 10."),
                (f"{dec(70 / (cbr / 10), 0)} years", "Use births minus deaths, not the birth rate alone."),
                (f"{dec(100 / (diff / 10), 0)} years", "The rule uses 70, not 100."),
                (f"{t * 2} years", "That is the time to grow fourfold.")],
               sub="population_math", tags=["rule_of_70", "growth_rate"],
               why=f"Growth rate = ({cbr} − {cdr}) ÷ 10 = {dec(diff / 10, 1)}%. Doubling time ≈ 70 ÷ {dec(diff / 10, 1)} = {t} years.",
               check=lambda v: f"Doubling in {_n(v, 1)} years goes with growth of about {_n(70 / v, 1)}% a year. Here it is {dec(diff / 10, 1)}%.")


@retrying
def ev_energy_calc(rng, d):
    """Kilowatt-hours, cost and efficiency."""
    if d == "easy":
        name, watts, daily = rng.choice([("space heater", 1500, (4, 5, 8, 10)), ("television", 200, (2, 4, 5)),
                                         ("light bulb", 100, (4, 5, 8, 10)), ("computer", 250, (4, 5, 8, 10)),
                                         ("air conditioner", 2000, (4, 5, 8, 10)), ("ceiling fan", 60, (5, 8, 10)),
                                         ("dishwasher", 1200, (2,))])
        hours = rng.choice(daily)
        days = rng.choice([15, 20, 30])
        kwh = watts * hours * days / 1000
        return _nq(rng, f"A {watts:,}-watt {name} runs {hours} hours a day for {days} days. How much electrical energy does "
                        f"it use?", f"{_n(kwh)} kWh",
                   [(f"{_n(kwh * 1000)} kWh", "Convert watts to kilowatts: divide by 1,000."),
                    (f"{_n(watts * hours / 1000)} kWh", "That is one day's use; multiply by the number of days."),
                    (f"{_n(watts * days / 1000)} kWh", "Multiply by the hours per day as well."),
                    (f"{_n(kwh / 10)} kWh", "There are 1,000 watts in a kilowatt, not 10,000.")],
                   sub="energy_math", tags=["kwh"],
                   why=f"{_n(watts / 1000)} kW × {hours} h × {days} days = {_n(kwh)} kWh.",
                   check=lambda v: f"{_n(v)} kWh in {days} days would be {_n(v / days, 3)} kWh a day. It uses {_n(watts / 1000)} × {hours} = {_n(watts * hours / 1000)} kWh a day.")
    if d == "medium":
        old, new = rng.choice([(60, 10), (100, 15), (75, 15), (100, 20), (150, 25), (60, 12)])
        hours = rng.choice([1000, 2000, 5000, 10000])
        cents = rng.choice([10, 12, 15, 20])
        saved = (old - new) * hours / 1000
        cost = saved * cents / 100
        return _nq(rng, f"A {old}-watt bulb is replaced by a {new}-watt LED that gives the same light. Electricity costs "
                        f"${cents / 100:.2f} per kWh. How much money does the LED save over {hours:,} hours of use?",
                   f"${cost:,.2f}",
                   [(f"${old * hours / 1000 * cents / 100:,.2f}", "That is the cost of running the old bulb, not the savings."),
                    (f"${new * hours / 1000 * cents / 100:,.2f}", "That is the cost of running the LED, not the savings."),
                    (f"${saved:,.2f}", "That is the kilowatt-hours saved; multiply by the price per kWh."),
                    (f"${cost * 10:,.2f}", "Check the conversion from watts to kilowatts.")],
                   sub="energy_math", tags=["kwh", "cost"],
                   why=f"Power saved = {old - new} W = {_n((old - new) / 1000, 3)} kW. Energy saved = {_n(saved)} kWh. "
                       f"At ${cents / 100:.2f} per kWh that is ${cost:,.2f}.",
                   check=lambda v: f"At ${cents / 100:.2f} per kWh, ${v:,.2f} pays for {_n(v * 100 / cents, 1)} kWh. The LED saves {_n(saved)} kWh.")
    plant, line, device, what = rng.choice([(40, 90, 10, "an incandescent bulb"), (35, 90, 40, "a fluorescent lamp"),
                                            (50, 90, 80, "an electric motor"), (32, 95, 75, "an electric stove"),
                                            (40, 95, 50, "an LED lamp"), (33, 90, 90, "an electric car's motor")])
    overall = plant * line * device / 10000
    if rng.random() < 0.5:
        return _nq(rng, f"A power plant converts {plant}% of its fuel's energy to electricity, {line}% of that electricity "
                        f"survives transmission, and {what} converts {device}% of the electricity it receives into useful "
                        f"output. What share of the fuel's energy ends up as useful output?", f"{dec(overall, 1)}%",
                   [(f"{dec(plant * device / 100, 1)}%", "Include the transmission step as well."),
                    (f"{min(plant, line, device)}%", "Multiply the efficiencies; the lowest one alone is not the answer."),
                    (f"{dec((plant + line + device) / 3, 1)}%", "Efficiencies in a chain multiply; they are not averaged."),
                    (f"{dec(plant * line / 100, 1)}%", "Include the last conversion as well."),
                    (f"{dec(plant * (100 - line) * device / 10000, 1)}%", f"{line}% of the electricity survives transmission; "
                                                                           f"{100 - line}% is what is lost.")],
                   sub="energy_math", tags=["efficiency"],
                   why=f"{plant / 100:.2f} × {line / 100:.2f} × {device / 100:.2f} = {overall / 100:.3f}, or {dec(overall, 1)}%.",
                   check=lambda v: f"Follow 100 units of fuel energy: {plant} become electricity, {_n(plant * line / 100, 1)} arrive, and {_n(overall, 1)} do useful work, not {_n(v, 1)}.")
    out = rng.choice([200, 300, 400, 500, 600, 800])
    eff = rng.choice([25, 40, 50, 20])
    need = out * 100 // eff
    return _nq(rng, f"A power plant is {eff}% efficient. How much fuel energy must it take in to deliver {out} MJ of "
                    f"electricity, and how much is lost as waste heat?", f"{need:,} MJ in; {need - out:,} MJ lost",
               [(f"{out * eff // 100:,} MJ in; {out - out * eff // 100:,} MJ lost", "Divide the output by the efficiency; the input is larger than the output."),
                (f"{need:,} MJ in; {out:,} MJ lost", "Waste heat is input minus useful output."),
                (f"{out + out * eff // 100:,} MJ in; {out * eff // 100:,} MJ lost", "Input = output ÷ efficiency."),
                (f"{need - out:,} MJ in; {need:,} MJ lost", "The input is the larger figure; the loss is input minus output.")],
               sub="energy_math", tags=["efficiency"],
               why=f"Input = {out} ÷ {eff / 100:.2f} = {need:,} MJ. Lost = {need:,} − {out} = {need - out:,} MJ.")


@retrying
def _span(n, unit) -> str:
    """A length of time: '1 day', '24,000 years'."""
    return f"{n:,} {units(n, unit)}"


def ev_halflife(rng, d):
    """Radioactive decay by half-lives."""
    iso, hl, unit = rng.choice([("cesium-137", 30, "years"), ("strontium-90", 29, "years"), ("iodine-131", 8, "days"),
                                ("tritium", 12, "years"), ("cobalt-60", 5, "years"), ("radon-222", 4, "days"),
                                ("plutonium-239", 24000, "years")])
    start = rng.choice([80, 160, 240, 320, 400, 640, 800])
    if d == "easy":
        n = rng.choice([1, 2, 3])
        left = start / 2 ** n
        return _nq(rng, f"A sample contains {start} g of {iso}, which has a half-life of about {_span(hl, unit)}. About how much "
                        f"{iso} remains after {_span(hl * n, unit)}?", f"{dec(left, 1)} g",
                   [(f"{dec(start / (n + 1), 1)} g" if n > 1 else f"{dec(start / 4, 1)} g", "Halve the amount once for each half-life."),
                    (f"{dec(start / (2 * n), 1)} g" if n > 2 else f"{dec(start / 8, 1)} g", "Halve the amount once for each half-life."),
                    (f"{dec(start - left, 1)} g", "That is the amount that has decayed, not the amount left.") if start - left != left
                    else (f"{dec(start * 0.75, 1)} g", "One half-life leaves half of the sample, not three quarters."),
                    ("0 g", "Half of what is left decays in each half-life, so some always remains.")],
                   sub="half_life", tags=["half_life"],
                   why=f"{_span(hl * n, unit)} is {n} half-li{'fe' if n == 1 else 'ves'}: {start} g ÷ {2 ** n} = {dec(left, 1)} g.",
                   check=lambda v: f"{_n(v, 1)} g would be {_n(100 * v / start, 1)}% of the sample. After {n} half-li{'fe' if n == 1 else 'ves'}, {_n(100 / 2 ** n, 1)}% is left.")
    if d == "medium":
        n = rng.choice([2, 3, 4])
        frac = {2: "one quarter", 3: "one eighth", 4: "one sixteenth"}[n]
        return _nq(rng, f"{iso.capitalize()} has a half-life of about {_span(hl, unit)}. About how long does it take for a "
                        f"sample to decay to {frac} of its original amount?", f"{_span(hl * n, unit)}",
                   [(f"{_span(hl * 2 ** n, unit)}", "Count the halvings; do not multiply the half-life by the denominator."),
                    (f"{_span(hl * (n - 1), unit)}", "That is one half-life too few."),
                    (f"{_span(hl * (n + 1), unit)}", "That is one half-life too many."),
                    (f"{_n(hl / 2 ** n, 2)} {units(hl / 2 ** n, unit)}", "Multiply the half-life by the number of halvings.")],
                   sub="half_life", tags=["half_life"],
                   why=f"{frac.capitalize()} is (1/2)^{n}, so {n} half-lives: {n} × {hl:,} = {_span(hl * n, unit)}.",
                   check=lambda v: f"{_n(v)} {units(v, unit)} would be {_n(v / hl, 1)} half-lives. It takes {n} halvings to get down to {frac}.")
    n = rng.choice([3, 4, 5])
    pct = 100 / 2 ** n
    form = rng.randrange(3)
    if form == 0:
        return _nq(rng, f"{iso.capitalize()} has a half-life of about {_span(hl, unit)}. What percent of a sample has decayed "
                        f"after {_span(hl * n, unit)}?", f"{dec(100 - pct, 3)}%",
                   [(f"{dec(pct, 3)}%", "That is the percent remaining, not the percent decayed."),
                    (f"{dec(100 - 100 / 2 ** (n - 1), 3)}%", "That is one half-life too few."),
                    (f"{dec(100 - 100 / (2 * n), 3)}%", "Halve the remainder each time; do not divide by twice the count."),
                    ("100%", "Half of what is left decays each time, so some always remains.")],
                   sub="half_life", tags=["half_life"],
                   why=f"{n} half-lives leave (1/2)^{n} = {dec(pct, 3)}%, so {dec(100 - pct, 3)}% has decayed.",
                   check=lambda v: f"If {_n(v, 3)}% had decayed, {_n(100 - v, 3)}% would be left. After {n} half-lives {dec(pct, 3)}% is left.")
    if form == 1:
        return _nq(rng, f"{iso.capitalize()} has a half-life of about {_span(hl, unit)}. What percent of a sample remains "
                        f"after {_span(hl * n, unit)}?", f"{dec(pct, 3)}%",
                   [(f"{dec(100 - pct, 3)}%", "That is the percent that has decayed, not the percent remaining."),
                    (f"{dec(100 / 2 ** (n - 1), 3)}%", "That is one half-life too few."),
                    (f"{dec(100 / (2 * n), 3)}%", "Halve the remainder each time; do not divide by twice the count."),
                    (f"{dec(100 / 2 ** (n + 1), 3)}%", "That is one half-life too many.")],
                   sub="half_life", tags=["half_life"],
                   why=f"{n} half-lives leave (1/2)^{n} of the sample: 100% ÷ {2 ** n} = {dec(pct, 3)}%.",
                   check=lambda v: f"Halve 100% once for each of the {n} half-lives. That gives {dec(pct, 3)}%, not {_n(v, 3)}%.")
    left = start / 2 ** n
    return _nq(rng, f"After {_span(hl * n, unit)} in storage, a sealed drum of waste will still hold {dec(left, 2)} g of {iso}, whose "
                    f"half-life is about {_span(hl, unit)}. About how much {iso} is in the drum when it is sealed?", f"{start} g",
               [(f"{dec(left * n * 2, 2)} g", "Double the amount once for each half-life."),
                (f"{dec(start / 2, 1)} g", "That is one half-life short."),
                (f"{start * 2} g", "That is one half-life too many."),
                (f"{dec(left * n, 2)} g", "Double the amount once for each half-life.")],
               sub="half_life", tags=["half_life"],
               why=f"{_span(hl * n, unit)} is {n} half-lives. Working back, {dec(left, 2)} g × {2 ** n} = {start} g.",
               check=lambda v: f"From {_n(v)} g, {n} halvings would leave {_n(v / 2 ** n)} g, not {dec(left, 2)}.")


@retrying
def ev_percent(rng, d):
    """Percent change in a measured quantity."""
    # The two gases follow the measured record: CO2 at Mauna Loa averaged 320 ppm in 1965 and 401 ppm
    # in 2015 (NOAA). Methane worldwide stood at 1,732 ppb in the early 1990s (IPCC, 2007) and passed 1,920 ppb in the 2020s.
    what, a, b, unit = rng.choice([
        ("atmospheric CO2 at a monitoring station", 320, 400, "ppm"), ("a lake's dissolved oxygen", 8, 6, "mg/L"),
        ("the area of a glacier", 50, 35, "km²"), ("a city's annual PM2.5 average", 40, 28, "µg/m³"),
        ("a region's forest cover", 2000, 1500, "km²"), ("a fishery's annual catch", 80, 20, "thousand tonnes"),
        ("methane at a monitoring station", 1730, 1920, "ppb"), ("a river's nitrate level", 2, 5, "mg/L"),
        ("a town's solar capacity", 40, 100, "MW"), ("the number of tern pairs nesting on an island", 250, 400, "pairs"),
        ("a wetland's area", 1200, 900, "hectares"), ("a country's coal use", 500, 350, "million tonnes")])
    change = (b - a) / a * 100
    word = "increase" if b > a else "decrease"
    subject = what[0].upper() + what[1:]
    if d == "easy":
        return _nq(rng, f"Over several decades, {what} went from {a:,} to {b:,} {unit}. What was the percent {word}?",
                   f"{dec(abs(change), 1)}%",
                   [(f"{dec(abs(b - a) / b * 100, 1)}%", "Divide the change by the starting value, not the final value."),
                    (f"{dec(abs(b - a) / ((a + b) / 2) * 100, 1)}%", "Divide the change by the starting value, not by the average of the two."),
                    (f"{dec(min(a, b) / max(a, b) * 100, 1)}%", "That is one value as a percent of the other, not the change."),
                    (f"{dec(max(a, b) / min(a, b) * 100, 1)}%", "That is one value as a percent of the other, not the change.")],
                   sub="percent_change", tags=["percent_change"],
                   why=f"Change ÷ original = {_n(abs(b - a))} ÷ {a:,} = {dec(abs(change) / 100, 3)}, a {dec(abs(change), 1)}% {word}.",
                   check=lambda v: f"{_n(v, 1)}% of {a:,} is {_n(a * v / 100, 1)}. The change is {_n(abs(b - a))}.")
    pct = rng.choice([10, 20, 25, 40, 50, 60, 75])
    up = b > a                  # each quantity moves the way it does in the easy tier: CO2 rises, a glacier shrinks
    factor = (100 + pct) / 100 if up else (100 - pct) / 100
    other = (100 - pct) / 100 if up else (100 + pct) / 100
    end = a * factor
    if d == "medium":
        return _nq(rng, f"{subject} was {a:,} {unit}. It then {'rose' if up else 'fell'} by {pct}%. What was the new value?",
                   f"{_n(end)} {unit}",
                   [(f"{_n(a * other)} {unit}", "Check the direction of the change."),
                    (f"{_n(a * pct / 100)} {unit}", "That is the size of the change, not the new value."),
                    (f"{_n(a / other, 1)} {unit}", "Multiply the starting value by one plus or minus the percent as a decimal."),
                    (f"{_n(a * factor * factor)} {unit}", "Apply the percent once, to the starting value.")],
                   sub="percent_change", tags=["percent_change"], why=f"{a:,} × {dec(factor)} = {_n(end)} {unit}.",
                   check=lambda v: f"From {a:,} to {_n(v)} is a change of {_n(100 * abs(v - a) / a, 1)}%, not of {pct}%.")
    wrong = [(f"{_n(end * other, 1)} {unit}", "Undo the change by dividing; a percent of the new value is not the same as a percent of the old one."),
             (f"{_n(end * pct / 100, 1)} {unit}", "That is a percent of the new value, not the original value."),
             (f"{_n(end / other, 1)} {unit}", "Check the direction of the change."),
             (f"{_n(end * factor, 1)} {unit}", "That applies the change a second time instead of undoing it.")]
    if len({f"{a:,} {unit}", *(w for w, _ in wrong)}) < 4:      # small values can round two answers together
        return ev_percent(rng, d)
    return _nq(rng, f"{subject} has {'risen' if up else 'fallen'} by {pct}% and now stands at {_n(end)} {unit}. What was the "
                    f"original value?", f"{a:,} {unit}", wrong,
               sub="percent_change", tags=["percent_change"],
               why=f"Original × {dec(factor)} = {_n(end)}, so original = {_n(end)} ÷ {dec(factor)} = {a:,} {unit}.",
               check=lambda v: f"Starting from {_n(v)}, a {'rise' if up else 'fall'} of {pct}% would give {_n(v * factor, 1)} {unit}, not {_n(end)}.")


# --------------------------------------------------------------------------- concept tables

TOPICS = [
    _t("env_ecosystems", "Ecosystems & Biomes",
       "An ecosystem is a community of living things and its physical setting. Start with how species affect one "
       "another, then learn the major biomes by their temperature and rainfall.", """
predation | an interaction in which one organism kills and eats another | A hawk catches and eats a field mouse. | Wolves in a park bring down an elk and feed on it. | interactions
mutualism | an interaction between two species in which both benefit | Bees feed on a flower's nectar and carry its pollen to other flowers. | Fungi on tree roots supply minerals and receive sugars in return. | interactions
commensalism | an interaction in which one species benefits and the other is neither helped nor harmed | Barnacles ride on a whale's skin and reach new feeding grounds, while the whale is unaffected. | A bird nests in a tree without helping or hurting the tree. | interactions
parasitism | an interaction in which one organism lives on or in a host and benefits at the host's expense | A tapeworm absorbs nutrients inside a dog's intestine. | Ticks feed on the blood of a deer. | interactions
competition | an interaction in which organisms seek the same limited resource | Two songbird species in one forest both depend on the same scarce nesting holes. | Grasses and tree seedlings in a meadow draw on the same limited soil water. | interactions
resource partitioning | the division of a resource among species that use it in different ways, places or times | Five warbler species feed in different parts of the same spruce tree. | Two species of mice gather seeds on the same dunes, one at dusk and the other before dawn. | interactions
tundra | a cold, treeless biome with permafrost and a very short growing season | Low mosses and lichens grow over permanently frozen subsoil in northern Alaska. | A landscape has no trees, and only the top few inches of ground thaw each summer. | biomes
taiga | a cold biome of coniferous forest with long winters, also called boreal forest | Spruce and fir forests stretch across central Canada, where winter lasts most of the year. | Needle-leaved evergreens grow in acidic soil just south of the treeless Arctic. | biomes
tropical rainforest | a warm, wet biome near the equator with very high biodiversity and nutrient-poor soil | A forest in the Amazon basin receives over 200 cm of rain a year and is warm in every month. | Most nutrients in an equatorial forest are held in living plants, not in the thin soil. | biomes
savanna | a warm grassland biome with scattered trees and distinct wet and dry seasons | Grasses and scattered acacia trees cover an East African plain that has a long dry season. | Zebras graze a tropical grassland where rain falls in only half the year. | biomes
desert | a biome that receives less than about 25 cm of precipitation a year | Cacti and waxy-leaved shrubs grow far apart in a region that gets 10 cm of rain a year. | Most animals in a very dry region are active only at night, which saves water. | biomes
estuary | a partly enclosed body of water where a river's fresh water mixes with salt water from the sea | Brackish water at the mouth of a river serves as a nursery for young fish and crabs. | Salinity in a coastal bay changes with the tides and with the river's flow. | aquatic
temperate grassland | a biome of grasses with hot summers, cold winters and too little rain to support forest | Grasses root deep in the black soil of the Ukrainian steppe, where summers are hot and winters freeze. | Bison once grazed a nearly treeless plain in the middle of North America that is now mostly wheat fields. | biomes
temperate seasonal forest | a biome of broadleaf trees that drop their leaves in autumn, with warm summers, cold winters and rain all year | Beech and hickory woods in Ohio turn red and gold in October and stand bare through a snowy winter. | A forest in Germany is leafless for five months and green again each spring. | biomes
wetland | an area where water covers the soil or keeps it saturated for all or part of the year | A marsh of cattails stands in shallow water each spring and soaks up a river's floodwater. | Soil in a low-lying swamp stays soaked for most of the year, and only water-tolerant trees grow there. | aquatic
""", extra=[_ef.ef_food_web]),
    _t("env_cycles", "Energy Flow & Matter Cycles",
       "Energy passes through an ecosystem once, losing most of its usable form at each step. Matter such as carbon, "
       "nitrogen, phosphorus and water is used again and again.", """
gross primary productivity | the total rate at which producers capture solar energy through photosynthesis | A study measures all the sugar a marsh's plants make in a year, before the plants use any of it. | Scientists estimate the total solar energy fixed by a forest's leaves each day. | energy
net primary productivity | the energy captured by producers minus the energy they use in respiration | A study reports the plant growth left for consumers after the plants meet their own energy needs. | Researchers measure the new plant biomass that a grassland adds in a year. | energy
trophic level | a feeding position in a food chain, such as producer or primary consumer | Grass, grasshoppers, frogs and snakes each occupy a different step in a chain. | An ecologist sorts a lake's organisms into producers, herbivores and carnivores. | energy
ten percent rule | the approximate share of the energy at one feeding step that becomes biomass at the next | Plants in a field hold 10,000 kJ, but the herbivores that eat them store only about 1,000 kJ. | A lake supports far less total mass of bass than of the small fish the bass eat. | energy
food web | a network of interconnected feeding relationships in an ecosystem | A diagram shows owls eating mice, shrews and insects, each of which eats several other things. | When one prey species declines, a fox switches to others, because many feeding links join the community. | energy
decomposer | an organism, such as a fungus or bacterium, that breaks down dead matter and returns its nutrients to the soil | Fungi break down a fallen log and release its nutrients. | Bacteria in a heap of dead leaves turn them into simpler compounds that plants can absorb. | energy
carbon cycle | the movement of an element among the atmosphere, living things, the oceans and rock through photosynthesis, respiration and burning | Photosynthesis removes CO2 from the air, and respiration and burning return it. | An atom moves from the air into a tree, into coal over millions of years, and back to the air when the coal burns. | cycles
nitrogen fixation | the conversion of nitrogen gas into ammonia or other forms that plants can use | Bacteria in the root nodules of clover turn N2 from the air into ammonia. | Lightning and certain soil bacteria make atmospheric N2 usable by plants. | cycles
denitrification | the conversion of nitrates back into nitrogen gas by bacteria | Bacteria in waterlogged soil turn nitrate into N2, which returns to the air. | A flooded field loses nitrate as microbes release it as a gas. | cycles
phosphorus cycle | the movement of an element from weathered rock through soil, water and organisms, with no major gas phase | Rain slowly weathers rock, releasing phosphate that plants take up from the soil. | A nutrient reaches the sea in runoff and settles into sediment, never entering the air in any important amount. | cycles
transpiration | the release of water vapor from the leaves of plants | A large oak moves hundreds of liters of water a day from its roots out through its leaves. | Clearing a forest reduces the water vapor that vegetation returns to the air. | cycles
infiltration | the movement of water from the land surface down into the soil | Rain soaks into a forest floor instead of running off. | Pavement keeps rain from entering the ground, so less water reaches the aquifer. | cycles
""", extra=[ev_trophic, ef_energy_and_matter]),
    _t("env_biodiversity", "Biodiversity & Ecological Change",
       "Biodiversity can be measured in genes, species and habitats. Ecosystems with more of it tend to recover faster "
       "from disturbance, and people depend on the services they provide.", """
species richness | the number of different species in an area | A survey counts 42 kinds of birds in a wetland. | A reef has 300 kinds of fish, and a nearby rocky shore has 40. | diversity
genetic diversity | the variety of genes within a single population or species | Cheetahs are so alike that one disease could threaten nearly all of them. | A wild potato population carries many versions of the genes for blight resistance. | diversity
keystone species | a species whose effect on its community is much larger than its abundance would suggest | After sea otters are removed, sea urchins multiply and destroy a kelp forest. | Removing one sea star species from a rocky shore lets mussels crowd out most other animals. | diversity
island biogeography | the theory that the number of species in an isolated habitat depends on its size and its distance from a source of colonists | A large island near the coast has far more bird species than a small one far out at sea. | Planners expect a small, isolated park to hold fewer species than a large one near other forest. | diversity
ecosystem services | the benefits that people obtain from natural systems | Researchers put a dollar value on everything a watershed's forests do for a city downstream. | A report lists the food, clean water, flood control and recreation that a river delta supplies. | services
provisioning service | a benefit from nature in the form of a product such as food, timber or fresh water | A village harvests fish and firewood from a mangrove forest. | A forest supplies lumber and wild mushrooms. | services
regulating service | a benefit from nature's control of conditions such as climate, floods or disease | A coastal marsh blunts storm surges before they reach a town. | Forests take up CO2 and moderate the local climate. | services
habitat fragmentation | the breaking of a large habitat into smaller, isolated patches | A highway and housing tracts cut one forest into several small woodlots. | Animals that need large territories disappear after logging roads divide a forest into pieces. | change
ecological tolerance | the range of conditions, such as temperature or salinity, within which an organism can survive | Brook trout vanish from a stream once its water warms above about 23°C. | A coral species lives only within a narrow band of water temperature and salinity. | change
primary succession | the development of a community on bare ground that has no soil | Lichens and mosses colonize bare rock left by a retreating glacier. | Plants gradually establish themselves on a new volcanic island. | change
secondary succession | the regrowth of a community after a disturbance that leaves the soil in place | Grasses, then shrubs, then trees return to a field after a farmer abandons it. | A forest regrows in the years after a fire. | change
pioneer species | the first organisms to colonize a newly available or disturbed area | Lichens are the first living things to grow on a fresh lava flow. | Fast-growing weeds appear within weeks on a bare, bulldozed lot. | change
indicator species | a species whose presence, absence or health shows the condition of its ecosystem | Biologists judge a stream's health by counting its mayfly larvae, the first animals lost when it is polluted. | Lichens vanish from a city's trees as its air grows dirtier and return when the air is cleaned up. | diversity
cultural service | a benefit from nature that is not material, such as recreation, beauty or spiritual meaning | Families camp, swim and photograph wildlife at a lake in a national forest. | A grove of old trees is protected because a community holds it sacred. | services
supporting service | a basic natural process, such as soil formation or nutrient cycling, on which nature's other benefits depend | Bacteria and fungi recycle the nutrients in fallen leaves, which keeps a forest's soil fertile. | Weathering rock and decaying plants slowly build the soil that every plant in a valley depends on. | services
"""),
    _t("env_populations", "Populations",
       "Populations grow when births outnumber deaths and level off when resources run short. The same ideas, with "
       "birth rates, death rates and age structure, describe human populations.", """
generalist species | a species that can live in many habitats and eat many kinds of food | Raccoons thrive in forests, farms and cities and eat almost anything. | Coyotes have spread into new regions as their surroundings changed. | strategy
specialist species | a species that needs a narrow range of habitat or food | Giant pandas eat almost nothing but bamboo. | Koalas depend on the leaves of a few kinds of eucalyptus. | strategy
K-selected species | a species with few offspring, heavy parental care and a population that stays near what its environment can support | Elephants bear one calf every few years and care for it for a decade. | Whales mature late and raise a single young at a time. | strategy
r-selected species | a species with many small offspring, little parental care and a population that can grow rapidly | A mosquito lays hundreds of eggs and gives them no care. | Dandelions release thousands of seeds, most of which die. | strategy
survivorship curve | a graph of the share of a group born at the same time that is still alive at each age | A plot shows that most oysters die very young while a few live long. | A plot shows that most people in a wealthy country live to old age. | growth
carrying capacity | the largest population that an environment can support over the long term | A deer herd grows until food runs short, then levels off near 2,000 animals. | A lake can feed about 500 bass year after year, and no more. | growth
overshoot | the growth of a population beyond what its environment can support, usually followed by a dieback | Reindeer on an island multiply to 6,000, strip the lichen, and fall to a few dozen. | A herd briefly rises above the level its food supply can sustain and then crashes. | growth
density-independent factor | a limit on population that acts regardless of how crowded the population is | A hard freeze kills most of the insects in an orange grove, whether there are few or many. | A hurricane destroys nests on an island no matter how many birds are there. | growth
total fertility rate | the average number of children a woman has in her lifetime | A country's figure falls from 6.1 to 2.3 children per woman as girls' schooling expands. | Demographers report that women in one nation average 1.4 births each. | human
replacement-level fertility | the number of children per couple needed to keep a population the same size, about 2.1 | A country where each pair of parents is followed by just two surviving children neither grows nor shrinks, apart from migration. | Planners say a nation needs slightly more than two births per woman to hold steady, since some children die young. | human
demographic transition | the shift of a country from high birth and death rates to low ones as it develops | Death rates fall first as sanitation improves, and birth rates fall a generation later. | A nation passes from rapid growth to a stable population as it industrializes. | human
age structure diagram | a graph showing the share of a population in each age group, by sex | A wide-based pyramid shows that a country has many children and will keep growing. | A chart with a narrow base shows that a country's population is aging. | human
density-dependent factor | a limit on population whose effect grows stronger as the population becomes more crowded | A virus spreads fastest through a seal colony in years when the animals are packed most tightly. | As a deer herd grows, each animal gets less food, and fewer fawns survive the winter. | growth
biotic potential | the highest rate at which a population could grow if nothing limited it | With unlimited food and no predators, a pair of houseflies could have millions of descendants in one summer. | Biologists calculate how fast a bacterial colony would multiply if it never ran short of food or space. | growth
infant mortality rate | the number of babies out of every 1,000 born alive who die before their first birthday | Of every 1,000 babies born alive in one country, 52 die within twelve months. | A health ministry reports that deaths in the first year of life fell from 90 to 25 per 1,000 births. | human
""", extra=[ev_growth, ed_population, ed_age, ef_population_graphs]),
    _t("env_earth", "Earth Systems & Resources",
       "Plate movements build the land, weathering turns rock into soil, and the sun's uneven heating drives wind and "
       "weather. These physical systems set the stage for everything living.", """
convergent boundary | a place where two tectonic plates move toward each other | The Andes rise where an oceanic plate slides beneath South America. | The Himalayas formed where India collided with Asia. | geology
divergent boundary | a place where two tectonic plates move apart | New seafloor forms along the Mid-Atlantic Ridge. | A rift valley in East Africa widens as the crust is pulled apart. | geology
transform boundary | a place where two tectonic plates slide past each other | Earthquakes occur along California's San Andreas Fault as two plates grind sideways. | Fences and roads that cross a fault are offset sideways by several meters. | geology
watershed | the area of land that drains to a particular river, lake or bay | Fertilizer applied in six states reaches the Chesapeake Bay through its rivers. | Rain falling anywhere on one side of a ridge flows to the same stream. | geology
soil horizon | a distinct layer of soil, such as the topsoil or the subsoil | A road cut shows a dark surface layer above a lighter, clay-rich layer. | A scientist labels the bands in a pit O, A, B and C. | soil
soil texture | the proportions of sand, silt and clay in a soil | A sample is found to be 40% sand, 40% silt and 20% clay, a loam. | A gardener rubs damp earth between her fingers to judge how gritty or sticky it is. | soil
porosity | the share of a soil's or rock's volume that is open space | A geologist measures how much of a sandstone's volume is empty pores. | One soil sample is 45% gaps between grains; another is 30%. | soil
permeability | the ease with which water passes through soil or rock | Water drains through sand in minutes but sits for hours on clay. | Engineers line a landfill with clay because water moves through it very slowly. | soil
troposphere | the lowest layer of the atmosphere, where weather occurs | Clouds, rain and most air pollution are found within about 10 km of the ground. | Temperature falls with height through the layer of air closest to the surface. | atmosphere
stratosphere | the layer of the atmosphere above the weather, containing the ozone layer | Ozone 20 to 30 km up absorbs most ultraviolet radiation. | Temperature rises with height in a layer where UV light is absorbed. | atmosphere
Coriolis effect | the deflection of moving air and water caused by Earth's rotation | Winds moving toward the equator are turned to the west, forming the trade winds. | Hurricanes spin counterclockwise in the Northern Hemisphere. | atmosphere
El Niño | a periodic warming of the eastern tropical Pacific that shifts weather around the world | Warm water off Peru suppresses upwelling, and the anchovy catch collapses. | In some years the Pacific's usual pattern reverses, bringing floods to Peru and drought to Australia. | atmosphere
rain shadow | a dry region on the downwind side of a mountain range, which has taken the moisture out of the air | Forest covers the seaward slopes of the Cascade Range, and dry sagebrush plains lie just east of it. | Air sinks and warms after crossing the Sierra Nevada, leaving the land beyond with little rain. | atmosphere
La Niña | a periodic cooling of the eastern tropical Pacific, with stronger trade winds, that shifts weather worldwide | Trade winds blow harder than usual, and extra cold, nutrient-rich water wells up off South America. | In some winters the eastern Pacific runs colder than normal, and the southern United States turns dry. | atmosphere
""", extra=[_ef.ef_layers]),
    _t("env_agriculture", "Agriculture & Food",
       "Modern farming feeds billions of people at a cost in soil, water and fossil fuel. Learn each practice with the "
       "problem it causes and the method that reduces the harm.", """
Green Revolution | the mid-twentieth-century spread of high-yield crop varieties, synthetic fertilizers, pesticides and irrigation | Wheat harvests in India rose year after year once farmers adopted dwarf seed varieties and synthetic fertilizer in the late 1960s. | New rice strains and heavy irrigation raised harvests across Asia while increasing fossil fuel use. | farming
monoculture | the planting of a single crop over a large area | A farm grows only corn on 2,000 acres, year after year. | One fungus spreads quickly through a region planted entirely in one banana variety. | farming
tilling | the turning of soil before planting, which loosens it but exposes it to erosion | A farmer plows a field each spring, and wind carries off loose topsoil. | Breaking up the ground before planting releases stored carbon and leaves the surface bare. | farming
slash-and-burn agriculture | the clearing of land by cutting and burning vegetation, with crops grown until the soil is exhausted | A family cuts and burns a patch of rainforest, farms it for three years, then moves on. | Ash from burned trees fertilizes crops briefly before the nutrients wash away. | farming
drip irrigation | the slow delivery of water directly to plant roots through tubes | Perforated hoses release water at the base of each vine, losing very little to evaporation. | A grower replaces sprinklers with tubing that wets only the root zone. | water
salinization | the buildup of salts in soil as irrigation water evaporates | White crusts form on a field irrigated for decades in a dry climate, and yields fall. | Minerals left behind by evaporating water make farmland in an arid valley unusable. | water
waterlogging | the saturation of soil with water, which starves plant roots of oxygen | Heavy irrigation raises the water table until crop roots sit in water and rot. | A poorly drained field stays so wet that roots cannot get air. | water
integrated pest management | the control of pests by combining methods such as crop rotation, natural predators and limited use of chemicals | A grower monitors insect numbers, releases ladybugs, rotates crops and sprays only as a last resort. | An orchard cuts its spraying by 70% by using traps, predators and resistant varieties together. | pests
pesticide resistance | the evolution of pest populations that are no longer killed by a chemical | After years of spraying, a few surviving beetles give rise to a population the spray cannot control. | Farmers must apply more and stronger chemicals each year to kill the same insects. | pests
concentrated animal feeding operation | a facility that raises large numbers of livestock in a small space on delivered feed | Ten thousand cattle are fattened on grain in crowded pens, producing lagoons of manure. | Thousands of hogs are raised indoors, and their waste threatens nearby streams. | animals
overgrazing | the feeding of too many animals on rangeland for too long, so that plants cannot recover | Cattle strip a pasture bare, and the exposed soil erodes. | Too many goats on dry grassland leave it compacted and turning to desert. | animals
aquaculture | the farming of fish, shellfish or seaweed | Salmon are raised in net pens in a coastal bay. | A company grows shrimp in ponds built where mangroves once stood. | animals
desertification | the degrading of dry land until it can no longer support its plants, often after overgrazing | Grassland at the edge of the Sahara turns to bare, blowing sand after years of heavy grazing and drought. | Satellite images show a desert's edge advancing into rangeland stripped of its plant cover. | animals
crop rotation | the planting of different crops on the same field from one season or year to the next | A farmer follows corn with soybeans, which restore nitrogen to the soil, and then with wheat. | Pests of one crop die out when a field is switched to another crop the next year. | farming
genetically engineered crop | a crop whose DNA has been altered in a laboratory to give it a trait such as pest resistance | Cotton carrying a gene from a bacterium makes its own insecticide, so farmers spray less. | Scientists insert a gene into soybeans so that the plants survive a weed killer. | pests
"""),
    _t("env_land", "Land & Water Use",
       "Forests, fisheries, minerals and open land are used faster than they recover when no one bears the full cost. "
       "This topic pairs each use with its damage and with a more sustainable practice.", """
tragedy of the commons | the overuse of a shared resource because each user gains from taking more while the cost is spread among all | Each boat takes as many cod as it can from open waters, and the stock collapses. | Villagers each add cattle to a shared pasture until it is ruined for everyone. | commons
maximum sustainable yield | the largest harvest that can be taken from a population year after year without reducing it | Managers set the salmon catch at the level the run can replace each year. | A quota allows hunters to take just as many deer as the herd adds each spring. | commons
bycatch | the unintended capture of non-target species in fishing | Sea turtles and dolphins drown in nets set for tuna. | For every kilogram of shrimp a trawler keeps, it throws back several kilograms of other dead animals. | commons
ecological footprint | the area of land and water needed to supply a person's or population's resources and absorb its wastes | An analysis finds that the average resident of one country needs eight hectares to support his or her consumption. | A student calculates how much of Earth's surface her diet, travel and housing require. | commons
clearcutting | the removal of all the trees in an area at one time | Loggers cut every tree on a hillside, and the next rains wash soil into the stream. | A timber company harvests an entire stand at once because that is cheapest. | forests
selective cutting | the removal of only some trees from a forest, leaving the rest standing | Foresters take only mature oaks and leave the younger trees to grow. | A harvest removes one tree in ten and keeps the canopy mostly intact. | forests
prescribed burn | a fire set on purpose under controlled conditions to reduce fuel | Rangers burn underbrush in spring so that a later wildfire will be less severe. | Managers light a low fire in a pine forest to clear dead needles and branches. | forests
surface mining | the extraction of minerals by stripping away the material that lies over a deposit | Machines remove the top of a ridge to expose a coal seam. | A copper company digs an open pit two kilometers wide. | mining
overburden | the soil and rock that lies above a mineral deposit | Bulldozers push aside 30 meters of earth to reach a coal seam and pile it in a valley. | Material stripped from above an ore body is dumped beside a mine. | mining
tailings | the waste rock and other material left after ore is processed | Crushed rock left over from a gold mill leaches arsenic into a river. | A dam holding back a mine's processing waste fails and buries a valley in sludge. | mining
urban sprawl | the spread of low-density development outward from a city | Farmland around a city gives way to housing tracts reachable only by car. | Commutes lengthen as a metropolitan area spreads into the countryside. | cities
impervious surface | a covering such as pavement or roofing that water cannot soak through | Parking lots send rain straight into storm drains, and streams flood more often. | Rooftops and roads keep rain from recharging groundwater in a suburb. | cities
saltwater intrusion | the movement of seawater into a freshwater aquifer when too much groundwater is pumped near a coast | Wells in a coastal city turn salty after decades of heavy pumping. | Farmers near the sea abandon their wells as ocean water seeps into the aquifer beneath them. | cities
"""),
    _t("env_energy", "Energy Resources",
       "Every energy source has costs. Compare them by whether they renew, how much carbon dioxide they release, and "
       "what else they pollute or disturb.", """
nonrenewable resource | a resource that exists in a fixed amount or forms far more slowly than it is used | Oil that took millions of years to form is burned in a century. | A mine's ore will be gone in forty years at the current rate of extraction. | use
cogeneration | the use of one fuel to produce both electricity and useful heat | A factory's power plant sends its waste steam to heat nearby buildings. | A hospital generates its own electricity and uses the leftover heat for hot water. | use
coal | a solid fossil fuel formed from ancient plant matter, which releases more carbon dioxide per unit of energy than oil or natural gas | A power plant burns a black rock mined in Wyoming and must scrub sulfur from its exhaust. | Trains carry a fuel dug from thick seams to a plant, where it leaves ash and gives off more mercury and CO2 than gas would. | fossil
natural gas | a fossil fuel made mostly of methane, which burns more cleanly than other fossil fuels | A utility replaces a coal plant with turbines that burn methane, cutting its CO2 per kilowatt-hour by more than half. | A home furnace burns a fuel that arrives by pipeline and leaves no ash. | fossil
hydraulic fracturing | the injection of water, sand and chemicals at high pressure to crack rock and release oil or gas | Drillers pump fluid into shale to free methane, and nearby wells show contamination. | A company cracks deep rock with pressurized fluid and must dispose of the wastewater. | fossil
nuclear fission | the splitting of heavy atomic nuclei to release energy | Uranium-235 nuclei are split in a reactor, heating water to drive a turbine. | A power plant emits no CO2 while running but leaves spent fuel rods that stay dangerous for millennia. | nuclear
radioactive half-life | the time needed for half of the unstable atoms in a sample to decay | After 30 years, half of a sample of cesium-137 remains. | Of 80 g of an isotope, 40 g is left after 8 days and 20 g after 16 days. | nuclear
photovoltaic cell | a device that converts sunlight directly into electricity | Panels on a roof generate current whenever the sun shines on them. | A calculator runs on a small strip that turns light into electric current. | renewable
passive solar design | the use of a building's orientation and materials to collect the sun's heat without mechanical devices | A house has large south-facing windows and a stone floor that stores heat. | An architect sizes roof overhangs to admit the low winter sun and uses thick walls to hold its heat, with no pumps. | renewable
hydroelectric power | electricity generated by water flowing through turbines, usually at a dam | A dam on the Columbia River supplies a city's electricity but blocks migrating salmon. | Water released from a reservoir spins turbines. | renewable
geothermal energy | energy drawn from heat within the Earth | Iceland heats homes with hot water piped from underground. | A plant taps steam from hot rock beneath a volcanic region to make electricity. | renewable
biomass | plant material or animal waste used as fuel | A village cooks over wood and dried dung. | A power plant burns wood chips and crop residue. | renewable
wind energy | electricity generated when moving air turns the blades of a turbine | Rows of tall turbines on a ridge feed the grid when the breeze is strong and stand idle when it drops. | Three-bladed machines offshore generate power but can kill birds and bats. | renewable
hydrogen fuel cell | a device that combines hydrogen and oxygen to produce electricity, giving off only water | A bus runs on electricity made on board from tanks of hydrogen, and only water leaves its tailpipe. | A unit aboard a spacecraft joins two gases to make both electric power and drinking water. | renewable
crude oil | a liquid fossil fuel pumped from underground and refined into gasoline, diesel and other products | Pumps on a desert field lift a dark liquid that will be distilled into gasoline, jet fuel and asphalt. | A tanker runs aground, and the fuel it carried from offshore wells coats seabirds and beaches. | fossil
""", extra=[ev_energy_calc, ev_halflife, ed_energy]),
    _t("env_air", "Atmospheric Pollution",
       "Air pollutants are either released directly or formed in the air from other pollutants. Know the main ones, "
       "what they do, and the devices and laws that reduce them.", """
primary pollutant | a harmful substance released directly into the air from a source | Sulfur dioxide leaves a smokestack. | Carbon monoxide comes straight out of a car's tailpipe. | pollutants
secondary pollutant | a harmful substance formed in the air by reactions among other emissions | Ozone forms at ground level when sunlight acts on nitrogen oxides and hydrocarbons. | Sulfuric acid forms in clouds from sulfur dioxide emitted hours earlier. | pollutants
particulate matter | tiny solid or liquid particles suspended in the air | Soot from diesel engines lodges deep in the lungs. | Smoke from wildfires raises a city's PM2.5 reading to hazardous levels. | pollutants
acid deposition | rain, snow or dry particles made acidic by sulfur and nitrogen oxides | Lakes downwind of coal plants become too acidic for fish. | Rain with a pH of 4.2 damages a spruce forest and corrodes limestone statues. | pollutants
photochemical smog | a brown haze formed when sunlight drives reactions among nitrogen oxides and volatile organic compounds | On hot, sunny afternoons a haze rich in ozone settles over Los Angeles. | Air quality in a car-dependent city is worst on bright summer days. | smog
thermal inversion | a layer of warm air above cooler air near the ground, which traps pollutants | Cold air and smoke are held in a valley for days beneath a lid of warmer air. | Pollution builds up over a city ringed by mountains because the air near the ground cannot rise. | smog
catalytic converter | a device in a vehicle's exhaust system that changes pollutants into less harmful gases | A part under a car turns carbon monoxide and nitrogen oxides into CO2, nitrogen and water. | Cars built since the 1970s carry a platinum-coated unit that cuts tailpipe pollution. | control
scrubber | a device that removes sulfur dioxide from smokestack gases, often with a spray of limestone slurry | A coal plant sprays its exhaust with a limestone mixture and cuts SO2 emissions by 90%. | Flue gas passes through a wet spray tower before leaving the stack. | control
electrostatic precipitator | a device that uses an electric charge to pull particles out of exhaust gas | Charged plates in a smokestack attract fly ash. | A cement plant removes dust from its exhaust by giving the dust a charge. | control
radon | a radioactive gas that seeps into buildings from rock and soil and can cause lung cancer | A test kit finds a colorless, odorless gas building up in a basement built over granite. | A homeowner seals foundation cracks and adds a vent pipe to lower the cancer risk from a gas rising out of the ground. | indoor
volatile organic compound | a carbon-based chemical that evaporates easily at room temperature | Fumes from fresh paint and new carpet give office workers headaches. | Gasoline vapors escape at a filling station. | indoor
noise pollution | sound at levels that harm human health or disrupt wildlife | Ship engines interfere with the calls whales use to find one another. | People living beside an airport show raised stress and hearing loss. | indoor
carbon monoxide | a colorless, odorless gas from incomplete burning that keeps blood from carrying oxygen | A blocked chimney sends an invisible gas from a wood stove into a cabin, and the sleepers wake with headaches. | A detector near the bedrooms sounds when a generator is run inside a closed garage. | indoor
asbestos | a mineral fiber once used for insulation and fireproofing, which can cause lung disease if inhaled | Workers in sealed suits strip old pipe insulation from a school so that no fibers reach the air. | Shipyard workers who sprayed fireproofing decades ago develop mesothelioma. | indoor
""", extra=[_ef.ef_inversion]),
    _t("env_pollution", "Water, Waste & Toxic Substances",
       "Pollutants reach water from pipes and from the whole landscape, and some grow more concentrated as they move up "
       "a food chain. This topic also covers what happens to the waste people throw away.", """
point source | a single, identifiable place from which pollution is discharged | A pipe from a factory releases wastewater into a river. | Inspectors trace an oil sheen to one leaking storage tank. | water
nonpoint source | pollution that comes from many scattered places and cannot be traced to one outlet | Rain washes fertilizer from thousands of lawns and farms into a bay. | Oil and salt from roads across a whole city run into a lake. | water
eutrophication | the enrichment of water with nutrients, leading to heavy growth of algae | A pond below a dairy farm turns bright green each summer. | Phosphate from detergents feeds mats of algae that cover a lake. | water
hypoxia | a condition of very low dissolved oxygen in water | Each summer a "dead zone" where few animals can survive forms off the mouth of the Mississippi River. | Fish gasp at the surface of a lake on a warm, still night. | water
biochemical oxygen demand | the amount of oxygen that microbes need to break down the organic matter in a sample of water | A lab test shows that sewage entering a stream will consume most of the stream's dissolved oxygen. | Water below a paper mill is rated by how much oxygen its organic waste will use as it decays. | water
bioaccumulation | the buildup of a substance in the tissues of a single organism over its lifetime | An old lake trout carries far more mercury than a young one from the same lake. | A clam filtering polluted water stores more and more lead in its body each year. | toxics
biomagnification | the increase in the concentration of a substance at each higher level of a food chain | DDT is at 0.04 ppm in plankton, 2 ppm in fish and 25 ppm in the ospreys that eat them. | Tuna and swordfish contain more mercury than the small fish they feed on. | toxics
LD50 | the dose of a substance that kills half of a test population | A pesticide is found to kill 50% of test rats at 30 mg per kg of body weight. | Regulators compare two chemicals by the amount needed to kill half the animals in a trial. | toxics
endocrine disruptor | a chemical that interferes with an animal's hormone system | Male fish below a sewage outfall begin producing egg proteins. | A compound in some plastics mimics estrogen in the body. | toxics
sanitary landfill | a site where solid waste is buried in lined cells, compacted and covered with soil | Trash is spread in a clay-lined pit and covered with earth at the end of each day. | Methane is captured from pipes sunk into a covered mound of buried garbage. | waste
leachate | the contaminated liquid that forms when water passes through buried waste | Liquid seeping from the bottom of an old dump carries metals toward a well. | Pipes under a lined waste cell collect polluted water for treatment. | waste
composting | the controlled breakdown of organic waste into a soil-like material | A city collects food scraps and yard trimmings and turns them into a soil amendment. | A gardener piles leaves and vegetable peelings and lets microbes break them down. | waste
thermal pollution | the release of heated water into a river or lake, which harms the organisms living there | A power plant returns its cooling water to a river ten degrees warmer, and trout leave that stretch. | Warm discharge from a factory lowers the oxygen that a lake's water can hold, and fish die. | water
persistent organic pollutant | a synthetic carbon-based chemical that resists breakdown, builds up in fat and travels far from its source | PCBs banned decades ago are still found in the fat of Arctic wildlife, far from any factory. | DDT sprayed in the 1960s remains in lake sediments and in the tissues of fish. | toxics
secondary treatment | the stage of sewage treatment in which bacteria break down organic matter in aerated tanks | Air is bubbled through tanks at a wastewater plant so that microbes can digest dissolved waste. | After its solids settle out, a city's sewage sits in tanks where bacteria consume its organic matter. | waste
""", extra=[ed_water, ed_dose, _ef.ef_biomagnification]),
    _t("env_global", "Global Change",
       "Some environmental problems are worldwide: a thinner ozone layer, a warming climate, a more acidic ocean and a "
       "faster rate of extinction. Keep ozone loss and climate change apart; they have different causes.", """
stratospheric ozone depletion | the thinning of the layer of gas that shields Earth from ultraviolet radiation | Each spring a "hole" opens over Antarctica, and more UV reaches the ground. | Doctors expect more skin cancer and cataracts where the high-altitude shield against UV has thinned. | ozone
chlorofluorocarbons | synthetic compounds once used in refrigerants and aerosols that destroy ozone in the upper atmosphere | A single chlorine atom freed from an old refrigerant can destroy as many as 100,000 ozone molecules. | The 1987 Montreal Protocol phased out a family of chemicals used in spray cans and air conditioners. | ozone
greenhouse effect | the warming of Earth's surface as gases in the atmosphere absorb and re-emit infrared radiation | CO2 and water vapor trap heat that would otherwise escape to space. | Without certain gases in its air, Earth's average temperature would be about −18°C. | climate
global warming potential | a measure of how much heat a gas traps over a set period compared with the same mass of carbon dioxide | Methane is rated at roughly 28 times CO2 over a century. | A table ranks gases by their heat-trapping effect relative to CO2, which is assigned a value of 1. | climate
carbon sequestration | the capture and long-term storage of carbon dioxide | A power plant pumps its CO2 into deep rock formations. | A program pays landowners to plant forests that take up CO2 and hold it. | climate
albedo | the share of incoming sunlight that a surface reflects | Fresh snow sends back about 85% of the sunlight that strikes it; dark ocean water sends back about 6%. | A city paints its roofs white so that they bounce more sunlight back to space. | climate
positive feedback loop | a process in which a change causes effects that amplify the original change | Thawing permafrost releases methane, which causes more warming and more thawing. | Warming melts ice, exposing dark ground that absorbs more heat and melts more ice. | climate
thermal expansion | the increase in the volume of water as it warms, which raises sea level | Sea level rises even without melting ice because warmer water takes up more space. | A large share of recent sea level rise is traced to the ocean's warming and swelling. | oceans
ocean acidification | the fall in the pH of seawater as it absorbs carbon dioxide | Oyster larvae fail to build shells as the pH of coastal water drops. | Seawater takes up CO2, forming carbonic acid that dissolves the shells of tiny snails. | oceans
coral bleaching | the loss of the symbiotic algae that live in reef-building animals, usually caused by heat stress | A reef turns white after weeks of unusually warm water. | Reef animals expel the algae that feed them and may starve. | oceans
invasive species | a non-native species that spreads and harms its new ecosystem | Zebra mussels carried in ballast water clog pipes and crowd out native mussels in the Great Lakes. | Kudzu vines introduced from Asia smother forests in the American South. | biodiversity
endangered species | a species at serious risk of extinction | Fewer than 400 North Atlantic right whales remain. | A law bars trade in the horn of a rhinoceros whose numbers have fallen below 100. | biodiversity
hydrofluorocarbons | synthetic refrigerants that replaced ozone-destroying ones: they spare the ozone layer but trap heat strongly | New air conditioners use a coolant with no chlorine, which spares ozone but traps far more heat than CO2. | An amendment to the Montreal Protocol phases down the substitutes for the first ozone-destroying gases. | ozone
""", extra=[ev_percent, ed_trend]),
]

# A screen on reading its diagrams for each topic that has them.
for _skill, _screen in {
    "env_ecosystems": ("Reading a food web",
                       "In a food web each arrow points from what is eaten to what eats it: it shows where the energy goes.",
                       ["An organism with no arrow leading into it is a producer.",
                        "Count steps from a producer: one step is a primary consumer, two a secondary consumer. An animal "
                        "that eats from two levels feeds at both.",
                        "If a species is lost, the first to suffer is one that eats nothing else."]),
    "env_cycles": ("Energy pyramids and matter cycles",
                   "A pyramid of energy shows how much is stored at each trophic level; a cycle diagram shows matter moving "
                   "between stores.",
                   ["About 10% of the energy at one level is stored at the next. From a pyramid, divide the upper level by the "
                    "lower one to find the share really passed on.",
                    "In a cycle diagram, name an arrow by what it joins: nitrate to nitrogen gas is denitrification; nitrogen gas "
                    "to ammonium is fixation; ammonium to nitrate is nitrification."]),
    "env_populations": ("Survivorship curves and the demographic transition",
                        "A survivorship curve plots how many of a group are still alive against age, on a scale that goes up "
                        "by a factor of ten at each line.",
                        ["Type I stays high and drops late (humans, elephants). Type II is a straight line: the same fraction "
                         "dies at every age. Type III drops at once and then levels off (oysters, oaks).",
                         "Rate of natural increase = (birth rate − death rate) ÷ 10, when the rates are per 1,000. It is "
                         "largest in stage 2 of the demographic transition, when deaths have fallen and births have not.",
                         "Doubling time is about 70 ÷ the percent growth rate."]),
    "env_earth": ("Soil horizons and the atmosphere",
                  "From the surface down, a soil's horizons are O (litter), A (topsoil), E (leached), B (subsoil, where what was "
                  "leached collects), C (parent material) and R (bedrock). Not every soil has every one.",
                  ["From the ground up, the atmosphere's layers are the troposphere (to about 12 km), the stratosphere (to 50 "
                   "km), the mesosphere (to about 85 km) and the thermosphere.",
                   "Weather happens in the troposphere. The ozone layer is in the stratosphere, which is why that layer grows "
                   "warmer with height."]),
    "env_air": ("Reading a temperature inversion",
                "Air normally cools with height, so warm air near the ground rises and carries pollutants away. In an "
                "inversion a layer of warmer air lies over cooler air and holds it down.",
                ["On a graph of temperature against altitude, the inversion is the stretch where temperature rises with height.",
                 "Pollutants released at the ground are trapped below the inversion layer."]),
    "env_pollution": ("Biomagnification",
                      "A toxin that the body stores and cannot break down (DDT in fat, methylmercury in muscle) becomes more concentrated at each step up a food chain.",
                      ["The factor at one step is the higher concentration divided by the lower one.",
                       "Factors multiply along the chain: steps of 10, 5 and 20 make 1,000 in all.",
                       "If every step multiplies by the same factor, a middle level is the bottom value times that factor, "
                       "not the average of its neighbors."]),
}.items():
    CONCEPT_CARDS[_skill]["screens"].append({"title": _screen[0], "body": _screen[1], "key_points": list(_screen[2])})

# A topic that is all tables and graphs: the exam gives data and asks what it shows.
FAMILIES = {**table_of(*TOPICS), "env_data": {d: list(env_data.FAMILIES) for d in ("easy", "medium", "hard")}}

TITLES = {"env_data": "Working with Data: Tables & Graphs"}
CARDS = {
    "env_data": card(
        TITLES["env_data"],
        "Many exam questions start from a table or a graph. Read the title, the column heads and the units before "
        "the numbers, and decide what is being compared with what.",
        ["Percent change = change ÷ starting value × 100. The starting value is the earlier one.",
         "A rate is a change divided by the time it took. Check the units on both axes.",
         "A weighted average multiplies each value by its share; it is not the plain average of the values.",
         "On a growth curve, the flat top is the carrying capacity and the steepest part is the fastest growth."],
        "Dissolved oxygen is 9.0 mg/L at site 1 and 5.4 mg/L at site 4. The fall is 3.6 mg/L, and 3.6 ÷ 9.0 = 0.40: "
        "a 40% decrease. Dividing by 5.4 instead gives 67%, which is the wrong starting value."),
}

UNITS = [
    ("env_u1", "Unit 1 · The Living World: Ecosystems", ["env_ecosystems", "env_cycles"]),
    ("env_u2", "Unit 2 · The Living World: Biodiversity", ["env_biodiversity"]),
    ("env_u3", "Unit 3 · Populations", ["env_populations"]),
    ("env_u4", "Unit 4 · Earth Systems & Resources", ["env_earth"]),
    ("env_u5", "Unit 5 · Land & Water Use", ["env_agriculture", "env_land"]),
    ("env_u6", "Unit 6 · Energy Resources & Consumption", ["env_energy"]),
    ("env_u7", "Unit 7 · Atmospheric Pollution", ["env_air"]),
    ("env_u8", "Unit 8 · Aquatic & Terrestrial Pollution", ["env_pollution"]),
    ("env_u9", "Unit 9 · Global Change", ["env_global", "env_data"]),
]
