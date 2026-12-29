"""Data questions for AP Environmental Science.

A large share of the exam hands the student a table or a graph and asks what
it shows. Each family here builds one (water quality along a river, a
country's electricity mix, a population curve, a trend over decades, a dose-
response test, age structure) and asks for a reading, a comparison or a
calculation. Answers are computed from the same numbers.
"""
from __future__ import annotations

import re

from .ap_core import _NEAR_NOTE, _SCALE, Degenerate, by_rank, retrying, text
from .econ_graphs import graph

TAGS = ["environmental_science", "data"]


def table(caption, headers, rows):
    return {"type": "table", "table": {"caption": caption, "headers": headers, "rows": [[str(x) for x in r] for r in rows]}}


FILLERS = {_NEAR_NOTE, *(note for _, note in _SCALE)}


def explain(body, check):
    """``by_rank`` fills a short side with the answer doubled, halved or one step off, and its note says
    only that. ``check(value)`` says instead what that value would mean in this very question."""
    for c in body["choices"]:
        if c.get("rationale") in FILLERS:
            c["text"] = re.sub(r"(?<![\d.,])\d{4,}", lambda m: f"{int(m[0]):,}", c["text"])     # 1,600 like the other options
            c["rationale"] = check(float(re.search(r"\d[\d,]*(?:\.\d+)?", c["text"])[0].replace(",", "")))
    return body


def _n(v, places=2):
    """A number inside a note: 1,250 or 12.5, no zeros at the end."""
    s = f"{round(v, places):,.{places}f}"
    s = s.rstrip("0").rstrip(".") if "." in s else s
    return "0" if s == "-0" else s.replace("-", "−")


def _ask(rng, stim, prompt, right, wrong, *, sub, why, numeric=True, check=None):
    seen, opts = {right}, []
    for w, note in wrong:
        if w not in seen:
            seen.add(w)
            opts.append((w, note))
    if len(opts) < 3:
        raise Degenerate(prompt, right, wrong)
    body = text(rng, prompt, right, by_rank(rng, right, opts) if numeric else opts[:3], sub=sub, why=why, est=95,
                tags=TAGS, stim=stim)
    return explain(body, check) if check else body


def _g(v, places=1):
    return f"{round(v, places):g}"


# --------------------------------------------------------------------------- water quality along a river

@retrying
def ed_water(rng, d):
    """Five sampling sites on a river, one stretch of which receives farm runoff."""
    gap = rng.randrange(4)                                   # runoff enters between site gap+1 and gap+2
    do = [round(rng.uniform(8.6, 9.4), 1)]
    nitrate = [round(rng.uniform(0.4, 0.9), 1)]
    temp = [round(rng.uniform(11, 13), 1)]
    for i in range(4):
        if i == gap:
            do.append(round(do[-1] - rng.uniform(2.6, 3.6), 1))
            nitrate.append(round(nitrate[-1] + rng.uniform(5.5, 8.5), 1))
        else:
            do.append(round(do[-1] - rng.uniform(0.2, 0.5), 1))
            nitrate.append(round(nitrate[-1] + rng.uniform(0.1, 0.4), 1))
        temp.append(round(temp[-1] + rng.uniform(0.3, 0.9), 1))
    stim = table("Dissolved oxygen, nitrate and temperature at five sites on one river, numbered from upstream to downstream",
                 ["Site", "Oxygen (mg/L)", "Nitrate (mg/L)", "Temp. (°C)"],
                 [[i + 1, do[i], nitrate[i], temp[i]] for i in range(5)])
    between = lambda i: f"Between sites {i + 1} and {i + 2}"
    if d == "easy":
        i, j = sorted(rng.sample(range(5), 2))
        name, col, word = rng.choice([("nitrate", nitrate, "rise"), ("dissolved oxygen", do, "fall")])
        diff = round(abs(col[j] - col[i]), 1)
        other = do if col is nitrate else nitrate
        return _ask(rng, stim, f"By how much does {name} {word} between site {i + 1} and site {j + 1}?", f"{diff:g} mg/L",
                    [(f"{col[j]:g} mg/L", f"That is the reading at site {j + 1}; subtract the reading at site {i + 1}."),
                     (f"{col[i]:g} mg/L", f"That is the reading at site {i + 1}."),
                     (f"{round(abs(other[j] - other[i]), 1):g} mg/L", "That is the change in the other measurement."),
                     (f"{round(col[i] + col[j], 1):g} mg/L", "Subtract the two readings; do not add them."),
                     (f"{round(abs(col[i + 1] - col[i]), 1):g} mg/L", f"That is the change from site {i + 1} to site {i + 2} only."),
                     (f"{round(abs(col[j] - col[j - 1]), 1):g} mg/L", f"That is the change from site {j} to site {j + 1} only.")],
                    sub="water_quality",
                    why=f"{name.capitalize()} is {col[i]:g} mg/L at site {i + 1} and {col[j]:g} mg/L at site {j + 1}: a {word} of {diff:g} mg/L.",
                    check=lambda v: (f"Site {i + 1} has {col[i]:g} mg/L. A {word} of {_n(v)} would " + (f"bring it to {_n(col[i] + v)}" if word == "rise" else
                                     f"leave {_n(col[i] - v)}" if v < col[i] else "be more than all of it") + f", and site {j + 1} has {col[j]:g}."))
    if d == "medium":
        return _ask(rng, stim, "Fertilizer from farmland washes into the river along one stretch. Which stretch is it most "
                               "likely to be?", between(gap),
                    [(between(i), "Look for the stretch where nitrate rises sharply and dissolved oxygen drops.")
                     for i in range(4) if i != gap],
                    sub="water_quality", numeric=False,
                    why=f"Nitrate jumps from {nitrate[gap]} to {nitrate[gap + 1]} mg/L between sites {gap + 1} and {gap + 2}, and "
                        f"dissolved oxygen falls from {do[gap]} to {do[gap + 1]} mg/L, as it does when nutrients feed algae whose "
                        "decay uses up oxygen.")
    drop = (do[0] - do[4]) / do[0] * 100
    slips = [((do[0] - do[4]) / do[4] * 100, "Divide the change by the starting value, at site 1."),
             (do[4] / do[0] * 100, "That is site 5 as a percent of site 1, not the fall."),
             ((do[0] - do[4]) * 10, "A percent change is the change divided by the starting value."),
             ((do[gap] - do[gap + 1]) / do[gap] * 100, "That is the fall across one stretch only.")]
    # "about what percent": no wrong choice may sit within a few points of the right one
    return _ask(rng, stim, "By about what percent does dissolved oxygen fall between site 1 and site 5?", f"{_g(drop, 0)}%",
                [(f"{_g(v, 0)}%", note) for v, note in slips if abs(v - drop) >= 4],
                sub="water_quality",
                why=f"({do[0]} − {do[4]}) ÷ {do[0]} = {_g(drop / 100, 2)}, a fall of about {_g(drop, 0)}%.",
                check=lambda v: f"A fall of {_n(v)}% from {do[0]} mg/L would leave {_n(do[0] * (1 - v / 100), 1)} mg/L. Site 5 has {do[4]}.")


# --------------------------------------------------------------------------- an electricity mix

@retrying
def ed_energy(rng, d):
    """A country's electricity by source, with the carbon each source emits."""
    coal, gas = rng.choice([20, 30, 40]), rng.choice([10, 20, 30])
    nuclear = rng.choice([10, 20])
    rest = 100 - coal - gas - nuclear
    hydro = rng.choice([10, 20])
    wind = (rest - hydro) // 2 // 5 * 5
    solar = rest - hydro - wind
    if min(hydro, wind, solar) <= 0:
        raise Degenerate("mix does not add up")
    # U.S. plants in 2023 released about 1,050 g of CO2 per kWh from coal and 435 g from natural gas (EIA).
    rows = [("Coal", coal, "1,000"), ("Natural gas", gas, 450), ("Nuclear", nuclear, 0), ("Hydroelectric", hydro, 0),
            ("Wind", wind, 0), ("Solar", solar, 0)]
    stim = table("Electricity generated in one country in a year, and the carbon dioxide each source releases at the plant",
                 ["Source", "Share (%)", "CO2 (g per kWh)"], rows)
    renewable, fossil = hydro + wind + solar, coal + gas
    average = coal * 10 + gas * 9 // 2
    if d == "easy":
        return _ask(rng, stim, "What share of the country's electricity comes from renewable sources?", f"{renewable}%",
                    [(f"{renewable + nuclear}%", "Nuclear power releases little carbon, but uranium is not a renewable resource."),
                     (f"{wind + solar}%", "Hydroelectric power is renewable too."),
                     (f"{fossil}%", "That is the share from fossil fuels."),
                     (f"{100 - coal}%", "Natural gas and uranium are nonrenewable as well.")],
                    sub="energy_data", why=f"Hydroelectric, wind and solar are renewable: {hydro} + {wind} + {solar} = {renewable}%.",
                    check=lambda v: f"Add the shares of hydroelectric, wind and solar power: {hydro} + {wind} + {solar} is not {_n(v)}.")
    if d == "medium":
        return _ask(rng, stim, "On average, how much carbon dioxide is released for each kilowatt-hour generated?",
                    f"{average} g",
                    [(f"{fossil * 9 // 2} g", "Coal releases 1,000 g per kWh, not 450."),
                     (f"{coal * 10} g", "Natural gas adds to the total as well."),
                     (f"{coal * 9 // 2 + gas * 10} g", "Match each rate to its own source: coal 1,000 and natural gas 450."),
                     (f"{fossil * 10} g", "Natural gas releases 450 g per kWh, not 1,000."),
                     ("725 g", "That is the plain average of the two rates; weight each rate by its share of generation.")],
                    sub="energy_data",
                    why=f"Weight each rate by its share: {coal / 100:g} × 1,000 + {gas / 100:g} × 450 = {average} g per kWh. The "
                        "other sources add nothing at the plant.",
                    check=lambda v: f"Coal adds {coal * 10} g to the average kilowatt-hour and natural gas {gas * 9 // 2} g. Together that is {average} g, not {_n(v)}.")
    name, share, part, other = rng.choice([("coal", coal, coal * 10, "Natural gas"), ("natural gas", gas, gas * 9 // 2, "Coal")])
    cut = part / average * 100
    slips = [(share, f"That is the share of generation from {name}; its share of emissions is different."),
             (100 - cut, "That is the share of emissions that remains."),
             (share / fossil * 100, "Weight each fuel by what it releases per kilowatt-hour, not only by how much it generates."),
             (100, f"{other} still releases carbon dioxide.")]
    return _ask(rng, stim, f"The country replaces all of its {name} generation with wind power. By about what percent do its "
                           "carbon dioxide emissions from electricity fall?", f"{_g(cut, 0)}%",
                [(f"{_g(v, 0)}%", note) for v, note in slips if abs(v - cut) >= 4],
                sub="energy_data",
                why=f"{name.capitalize()} accounts for {part} of the {average} g released per average kWh: {part} ÷ {average} = "
                    f"about {_g(cut, 0)}%.",
                check=lambda v: f"A fall of {_n(v)}% would take away {_n(average * v / 100, 0)} g of the {average} g for each kilowatt-hour. "
                                f"{name.capitalize()} accounts for {part} g.")


# --------------------------------------------------------------------------- a population curve

_SPECIES = ["deer on an island", "trout in a stocked lake", "rabbits in a fenced reserve", "geese on a river marsh",
            "finches on an island", "elk in a mountain valley"]


@retrying
def ed_population(rng, d):
    """Logistic growth: a population levels off at its carrying capacity."""
    k = rng.choice([400, 500, 600, 800, 1000, 1200])
    # Three S-shaped curves whose steepest stretch falls in a different two-year period, each
    # clearly steeper than the next steepest, and each flat at the end.
    shape = rng.choice([(0.05, 0.15, 0.5, 0.75, 0.9, 0.97, 1.0, 1.0), (0.05, 0.12, 0.3, 0.65, 0.88, 0.97, 1.0, 1.0),
                        (0.04, 0.08, 0.18, 0.4, 0.78, 0.95, 1.0, 1.0)])
    years = [0, 2, 4, 6, 8, 10, 12, 14]
    pop = [round(k * f / 10) * 10 for f in shape]
    who = rng.choice(_SPECIES)
    stim = graph(f"Number of {who}", "Years since the first count", "Population", 14, int(k * 1.25) // 100 * 100,
                 [("", list(zip(years, pop)))], x_step=2, y_step=k // 4 if k % 400 == 0 else 200)
    gains = [pop[i + 1] - pop[i] for i in range(7)]
    if d == "easy":
        return _ask(rng, stim, "According to the graph, what is the carrying capacity of this environment for the population?",
                    f"{k:,}",
                    [(f"{pop[0]:,}", "That is the population at the first count."),
                     (f"{pop[3]:,}", "The population is still growing at that point."),
                     (f"{int(k * 1.25) // 100 * 100:,}", "That is the top of the axis; read where the curve levels off."),
                     (f"{pop[2]:,}", "The population is still growing at that point.")],
                    sub="population_data", why=f"The curve levels off at about {k:,}: the number the environment can support.",
                    check=lambda v: f"Follow the flat end of the curve across to the axis. It lies at {k:,}, not at {_n(v)}.")
    if d == "medium":
        best = max(range(7), key=lambda i: gains[i])
        if sorted(gains)[-1] == sorted(gains)[-2]:
            raise Degenerate("two intervals tie")
        span = lambda i: f"Between years {years[i]} and {years[i + 1]}"
        others = [i for i in range(7) if i != best]
        rng.shuffle(others)
        return _ask(rng, stim, "During which period did the population grow fastest?", span(best),
                    [(span(i), "Growth is fastest where the curve is steepest.") for i in others[:3]],
                    sub="population_data", numeric=False,
                    why=f"The population rose by {gains[best]:,} between years {years[best]} and {years[best + 1]}, more than in any "
                        "other two-year period. Growth then slows as the population nears its carrying capacity.")
    i, j = rng.choice([(0, 3), (1, 4), (2, 4), (0, 4), (1, 3)])
    rate = (pop[j] - pop[i]) / (years[j] - years[i])
    return _ask(rng, stim, f"What was the average rate of population growth between year {years[i]} and year {years[j]}?",
                f"{_g(rate)} per year",
                [(f"{_g(pop[j] - pop[i])} per year", "Divide the change in population by the number of years."),
                 (f"{_g(pop[j] / years[j])} per year", "Use the change in population, not the population itself."),
                 (f"{_g(rate * 2)} per year", f"The period is {years[j] - years[i]} years long."),
                 (f"{_g((pop[j] - pop[i]) / years[j])} per year", f"The period is {years[j] - years[i]} years long, not {years[j]}.")],
                sub="population_data",
                why=f"({pop[j]:,} − {pop[i]:,}) ÷ ({years[j]} − {years[i]}) = {_g(rate)} per year.",
                check=lambda v: f"At {_n(v)} a year, {years[j] - years[i]} years would add {_n(v * (years[j] - years[i]), 0)}. The population grew by {pop[j] - pop[i]:,}.")


# --------------------------------------------------------------------------- a trend over decades

_TRENDS = [
    # CO2 follows the Mauna Loa record, which rose from 326 ppm in 1970 to 414 ppm in 2020 (NOAA): about
    # 18 ppm a decade. Each axis is scaled so that one decade's change is a visible step.
    ("Carbon dioxide at a monitoring station", "CO2 (parts per million)", 325, (16, 18, 20), 440, 20, "ppm", 300),
    ("Summer sea ice in a polar sea", "Ice area (thousand km²)", 800, (-40, -60, -80), 900, 100, "thousand km²", 300),
    ("Glacier length in a mountain valley", "Length (km)", 20, (-1, -2), 22, 2, "km", 8),
    ("Protected land in one country", "Protected area (thousand km²)", 40, (10, 20), 160, 20, "thousand km²", 0),
]


@retrying
def ed_trend(rng, d):
    """A steady change over fifty years: read it, find its rate, extend it."""
    caption, y_label, start, slopes, y_max, y_step, unit, y_min = rng.choice(_TRENDS)
    per = rng.choice(slopes)                                # change per decade
    years = [1970, 1980, 1990, 2000, 2010, 2020]
    vals = [start + per * i for i in range(6)]
    if min(vals) <= y_min or max(vals) > y_max:
        raise Degenerate("trend leaves the axis")
    stim = graph(caption, "Decades since 1970", y_label, 5, y_max, [("", list(zip(range(6), vals)))], x_step=1, y_step=y_step,
                 y_min=y_min)
    what = caption.split(" in ")[0].split(" at ")[0].lower()
    if d == "easy":
        i = rng.choice([2, 3, 4])
        return _ask(rng, stim, f"The horizontal axis counts decades from 1970, so 1 is 1980 and 2 is 1990. About what was the "
                               f"value in {years[i]}?", f"{vals[i]:g} {unit}",
                    [(f"{vals[i - 1]:g} {unit}", f"That is the value in {years[i - 1]}; {years[i]} is {i} decades after 1970."),
                     (f"{vals[i + 1]:g} {unit}", f"That is the value in {years[i + 1]}; {years[i]} is {i} decades after 1970."),
                     (f"{vals[0]:g} {unit}", "That is the value in 1970."),
                     (f"{vals[5]:g} {unit}", "That is the value in 2020."),
                     (f"{vals[i - 2]:g} {unit}", f"That is the value in {years[i - 2]}; {years[i]} is {i} decades after 1970.")],
                    sub="trend_data", why=f"{years[i]} is {i} decades after 1970, where the line stands at {vals[i]:g} {unit}.",
                    check=lambda v: (f"The line reaches {_n(v)} {unit} in about {round(1970 + (v - start) / per * 10)}, not in {years[i]}."
                                     if 0 <= (v - start) / per <= 5 else f"The line never stands at {_n(v)} {unit} between 1970 and 2020."))
    if d == "medium":
        return _ask(rng, stim, f"The horizontal axis counts decades from 1970. At what average rate did the value change "
                               "between 1970 and 2020?", f"{abs(per):g} {unit} per decade",
                    [(f"{abs(per) * 5:g} {unit} per decade", "That is the whole change over five decades."),
                     (f"{abs(per) / 10:g} {unit} per decade", "That is the change per year."),
                     (f"{abs(per) * 2:g} {unit} per decade", "Divide the total change by five decades."),
                     (f"{vals[5] / 5:g} {unit} per decade", "Use the change in the value, not the value in 2020.")],
                    sub="trend_data",
                    why=f"The value went from {vals[0]:g} to {vals[5]:g} {unit} in five decades: {abs(vals[5] - vals[0]):g} ÷ 5 = "
                        f"{abs(per):g} {unit} per decade.",
                    check=lambda v: f"At {_n(v)} a decade, the value would change by {_n(5 * v)} {unit} in five decades. It changed by {_n(5 * abs(per))}.")
    ahead = rng.choice([2, 3])
    future = vals[5] + per * ahead
    if future <= 0:
        raise Degenerate("trend reaches zero")
    return _ask(rng, stim, f"The horizontal axis counts decades from 1970. If the trend continues at the same rate, what "
                           f"will the value be in {2020 + 10 * ahead}?", f"{future:g} {unit}",
                [(f"{vals[5] + per:g} {unit}", f"{2020 + 10 * ahead} is {ahead} decades after 2020, not one."),
                 (f"{vals[5]:g} {unit}", "That is the value in 2020; the trend continues."),
                 (f"{vals[5] - per * ahead:g} {unit}", "Continue the trend in the same direction."),
                 (f"{vals[5] + per * ahead * 2:g} {unit}", f"Add {ahead} decades of change at {abs(per):g} {unit} each.")],
                sub="trend_data",
                why=f"The value {'rises' if per > 0 else 'falls'} by {abs(per):g} {unit} each decade. {ahead} more decades from "
                    f"{vals[5]:g} gives {future:g} {unit}.",
                check=lambda v: f"From {vals[5]:g} {unit} in 2020 to {_n(v)} would be {_n(abs(v - vals[5]) / ahead, 1)} {unit} a decade. The line changes by {abs(per):g}.")


# --------------------------------------------------------------------------- dose and response

_CHEMICALS = ["Compound A", "Compound B"]


@retrying
def ed_dose(rng, d):
    """A toxicity test: the share of test animals killed at each dose."""
    doses = rng.choice([[0, 5, 10, 20, 40, 80], [0, 10, 20, 40, 80, 160], [0, 25, 50, 100, 200, 400]])
    i50 = rng.choice([2, 3, 4])                              # the row at which half die
    curve = rng.choice({2: [[0, 20, 50, 80, 95, 100]], 3: [[0, 0, 15, 50, 85, 100], [0, 5, 20, 50, 85, 100]],
                        4: [[0, 0, 5, 20, 50, 90], [0, 0, 0, 20, 50, 90], [0, 0, 0, 10, 50, 85]]}[i50])
    j50 = rng.choice([x for x in (2, 3, 4) if x != i50])
    other = {2: [0, 25, 50, 75, 90, 100], 3: [0, 5, 20, 50, 80, 95], 4: [0, 0, 10, 25, 50, 85]}[j50]
    stim = table("Percent of rats that died within two weeks of a single dose (dose in mg per kg of body mass)",
                 ["Dose (mg/kg)", _CHEMICALS[0], _CHEMICALS[1]],
                 [[doses[k], curve[k], other[k]] for k in range(6)])
    mg = lambda v: f"{v:g} mg/kg"
    if d == "easy":
        return _ask(rng, stim, f"What is the LD50 of {_CHEMICALS[0]}?", mg(doses[i50]),
                    [(mg(doses[j50]), f"That is the LD50 of {_CHEMICALS[1]}."),
                     (mg(50), "The LD50 is the dose that kills 50%, not a dose of 50."),
                     (mg(doses[5]), "That dose kills nearly all of the animals."),
                     (mg(doses[i50 - 1]), "Find the dose at which 50% died.")],
                    sub="toxicity_data", why=f"Half of the rats died at {mg(doses[i50])}: that dose is the LD50.",
                    check=lambda v: (f"At {_n(v)} mg/kg, {curve[doses.index(v)]}% of the rats died, not 50%." if v in doses else
                                     f"No rats were given {_n(v)} mg/kg. Look down the column for {_CHEMICALS[0]} until it says 50."))
    if d == "medium":
        more, less = (0, 1) if i50 < j50 else (1, 0)
        say = lambda a, why: f"{_CHEMICALS[a]}, because {why}"
        return _ask(rng, stim, "Which compound is more toxic to rats, and how does the table show it?",
                    say(more, "its LD50 is lower"),
                    [(say(less, "its LD50 is higher"), "A higher LD50 means that more of the substance is needed to kill: it is less toxic."),
                     (say(less, "its LD50 is lower"), "Find the dose at which 50% died for each compound."),
                     (say(more, "its LD50 is higher"), "The more toxic compound kills half the animals at a smaller dose.")],
                    sub="toxicity_data", numeric=False,
                    why=f"The LD50 of {_CHEMICALS[0]} is {mg(doses[i50])} and that of {_CHEMICALS[1]} is {mg(doses[j50])}. The smaller "
                        "LD50 belongs to the more toxic compound.")
    threshold = max(doses[k] for k in range(6) if curve[k] == 0)
    if threshold == 0:
        raise Degenerate("no dose without effect")
    safe = threshold / 100
    return _ask(rng, stim, f"Suppose a safety rule sets the limit for people at one hundredth of the highest dose of "
                           f"{_CHEMICALS[0]} at which no rats died. What is that limit?", mg(safe),
                [(mg(doses[i50] / 100), "Start from the highest dose with no deaths, not from the LD50."),
                 (mg(threshold), "Divide the no-effect dose by 100."),
                 (mg(threshold / 10), "The safety factor is 100, not 10."),
                 (mg(threshold / 1000), "The safety factor is 100, not 1,000."),
                 (mg(doses[1] / 100), "Use the highest dose at which no rats died, not the lowest dose tested."),
                 (mg(doses[[k for k in range(6) if curve[k] > 0][0]] / 100), "Use the highest dose at which none died, not the lowest at which some did.")],
                sub="toxicity_data",
                why=f"No rats died at {mg(threshold)} or below. {threshold:g} ÷ 100 = {mg(safe)}. (Real limits are stricter "
                    "still: they start from the highest dose with no harmful effect of any kind, then divide by safety factors.)",
                check=lambda v: f"A limit of {_n(v, 4)} mg/kg would come from a dose of {_n(100 * v)} mg/kg. The highest dose with no deaths is {threshold:g}.")


# --------------------------------------------------------------------------- age structure

_COUNTRIES = ["Country W", "Country X", "Country Y", "Country Z"]


@retrying
def ed_age(rng, d):
    """Age structure of four countries."""
    young = rng.sample([14, 18, 22, 27, 33, 38, 44], 4)
    old = [max(3, round(30 - y * 0.6 + rng.choice([-2, 0, 2]))) for y in young]
    work = [100 - y - o for y, o in zip(young, old)]
    stim = table("Percent of each country's population in each age group",
                 ["Country", "Under 15", "15 to 64", "65+"],
                 [[c, y, w, o] for c, y, w, o in zip(_COUNTRIES, young, work, old)])
    if d == "easy":
        best = max(range(4), key=lambda i: young[i])
        return _ask(rng, stim, "Which country's population is likely to grow fastest over the next few decades?", _COUNTRIES[best],
                    [(c, "Rapid growth follows a large share of young people, who have yet to have children.")
                     for i, c in enumerate(_COUNTRIES) if i != best],
                    sub="age_structure", numeric=False,
                    why=f"{_COUNTRIES[best]} has the largest share under 15 ({young[best]}%), so many people are about to reach "
                        "childbearing age.")
    if d == "medium":
        last = min(range(4), key=lambda i: young[i])
        if sorted(old)[-1] == sorted(old)[-2] or max(range(4), key=lambda i: old[i]) != last:
            raise Degenerate("no single oldest country")
        return _ask(rng, stim, "Which country has most likely reached the last stage of the demographic transition, with low "
                               "birth rates and low death rates?", _COUNTRIES[last],
                    [(c, "A late-stage population has few children and many older people.")
                     for i, c in enumerate(_COUNTRIES) if i != last],
                    sub="age_structure", numeric=False,
                    why=f"{_COUNTRIES[last]} has the smallest share under 15 ({young[last]}%) and the largest aged 65 and over "
                        f"({old[last]}%).")
    i = rng.randrange(4)
    ratio = (young[i] + old[i]) / work[i] * 100
    return _ask(rng, stim, f"The dependency ratio is the number of people under 15 or 65 and over for every 100 people aged 15 "
                           f"to 64. What is it for {_COUNTRIES[i]}, to the nearest whole number?", f"{_g(ratio, 0)}",
                [(f"{young[i] + old[i]}", "That is dependents per 100 people of all ages; divide by the working-age share."),
                 (f"{_g(young[i] / work[i] * 100, 0)}", "Count people aged 65 and over as well."),
                 (f"{_g(work[i] / (young[i] + old[i]) * 100, 0)}", "Divide dependents by people of working age, not the reverse."),
                 (f"{work[i]}", "That is the working-age share itself.")],
                sub="age_structure",
                why=f"({young[i]} + {old[i]}) ÷ {work[i]} × 100 = {_g(ratio, 0)} dependents for every 100 people of working age.",
                check=lambda v: f"A ratio of {_n(v)} would mean about {_n(work[i] * v / 100, 0)} dependents beside the {work[i]} people of working age. The table gives {young[i] + old[i]}.")


FAMILIES = [ed_water, ed_energy, ed_population, ed_trend, ed_dose, ed_age]
