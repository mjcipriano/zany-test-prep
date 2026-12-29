"""AP Human Geography, topic by topic: computed question types and lesson screens for topics of the
course description that had few questions or none. The hand-written questions are in
topics_aphug_sets.py; the facts both rest on are listed in docs/fact-checks/v321-aphug.md.

Countries, towns, firms and all their figures are invented. Rules stated in a prompt (12 and 200
nautical miles, 10 and 20 million people) are real and sourced. Every answer is computed from the
numbers shown; tools/tests/test_topics_aphug.py works each one out again from the printed question.
"""
from __future__ import annotations

import functools
import math

from . import figures as F
from .ap_core import Degenerate, dec, table
from .ap_data_social import LANDS, _hug as hug

FIVE = range(5)
SITES = ["Site 1", "Site 2", "Site 3", "Site 4", "Site 5"]
TOWNS = ["Alder", "Birch", "Cedar", "Dogwood", "Elm"]
CITIES = ["Arden", "Belmar", "Corvo", "Delmont", "Estrada"]


def patient(fn):
    """Draw again as often as it takes: some of these tables meet their conditions only now and then."""
    @functools.wraps(fn)
    def run(rng, d):
        for _ in range(4000):
            try:
                return fn(rng, d)
            except Degenerate:
                continue
        raise Degenerate
    return run


def _others(names, i, note):
    """The other rows as wrong options; ``note(j)`` says why row j is wrong."""
    return [(names[j], note(j)) for j in range(len(names)) if j != i]


def _clear(values, best=max, gap=1.15):
    """The index of the largest (smallest) value, which must stand clear of the next."""
    order = sorted(values, reverse=best is max)
    a, b = sorted(order[:2])
    if a <= 0 or b / a < gap:
        raise Degenerate
    return values.index(order[0])


# =================================================================== Unit 1

@patient
def gis_overlay(rng, d):
    """Topics 1.2 and 1.3: laying one map layer over another to choose a place."""
    dry = [rng.random() < 0.6 for _ in FIVE]
    road = [rng.choice([1, 2, 3, 4, 5, 6]) for _ in FIVE]
    slope = [rng.choice([1, 2, 3, 4, 6, 8, 9, 12]) for _ in FIVE]
    rows = [[n[-1], "No" if w else "Yes", r, s] for n, w, r, s in zip(SITES, dry, road, slope)]
    stim = table("Five sites in a town's geographic information system: flood zone, distance to a main road (km) and slope of the land (%)", ["Site", "Flood", "Road", "Slope"], rows)
    if d == "easy":
        ok = [i for i in FIVE if dry[i]]
        near = [road[i] for i in ok]
        if len(ok) < 2 or near.count(min(near)) > 1 or min(road) == min(near):
            raise Degenerate
        k = ok[near.index(min(near))]
        return hug(rng, "A clinic must stand outside the flood zone and as close to a main road as possible. Which site should the town choose?", SITES[k],
                   _others(SITES, k, lambda j: f"It is {road[j]} km from a main road, farther than {road[k]} km." if dry[j] else "It lies in the flood zone, so the first layer rules it out."),
                   f"First keep the sites outside the flood zone: {', '.join(SITES[i] for i in ok)}. Of these, {SITES[k]} is nearest to a road, at {road[k]} km.", stim)
    meets = lambda i, far: dry[i] and road[i] <= far and slope[i] <= 5

    def fails(j):
        out = []
        if not dry[j]:
            out.append("it lies in the flood zone")
        if road[j] > 2:
            out.append(f"it is {road[j]} km from a road")
        if slope[j] > 5:
            out.append(f"its slope is {slope[j]}%")
        text = " and ".join(out)
        return text[0].upper() + text[1:] + "."
    if d == "medium":
        good = [i for i in FIVE if meets(i, 2)]
        if len(good) != 1 or sum(len(fails(j)) < 42 for j in FIVE if j not in good) < 3:
            raise Degenerate
        k = good[0]
        return hug(rng, "A new school must be outside the flood zone, no more than 2 km from a main road, and on land with a slope of 5% or less. Which site meets all three rules?", SITES[k],
                   _others(SITES, k, fails), f"{SITES[k]} is outside the flood zone, {road[k]} km from a road, and has a slope of {slope[k]}%. Each of the others breaks at least one rule. Laying one layer over another in this way is the main use of a geographic information system.", stim)
    a, b = [i for i in FIVE if meets(i, 2)], [i for i in FIVE if meets(i, 4)]
    if len(a) != 1 or len(b) != 3 - (rng.random() < 0.4):
        raise Degenerate
    label = lambda s: " and ".join(filter(None, [", ".join(str(i + 1) for i in s[:-1]), str(s[-1] + 1)]))
    name = lambda s: f"Site{'s' * (len(s) > 1)} {label(s)}"
    pool = {}
    for note, s in [(f"{name(a)} already met the rules; the new limit lets others in as well.", a),
                    ("That leaves out the site that met the old rule. It still meets the new one.", [i for i in b if i not in a]),
                    ("That changes the road limit but forgets the slope.", [i for i in FIVE if dry[i] and road[i] <= 4]),
                    ("That changes the road limit but forgets the flood zone.", [i for i in FIVE if road[i] <= 4 and slope[i] <= 5]),
                    ("That leaves out the distance to a road.", [i for i in FIVE if dry[i] and slope[i] <= 5]),
                    ("That counts only the sites near a road.", [i for i in FIVE if road[i] <= 4]),
                    ("That counts only the sites outside the flood zone.", [i for i in FIVE if dry[i]])]:
        if s and s != b:
            pool.setdefault(name(s), note)
    if len(pool) < 4:
        raise Degenerate
    return hug(rng, "A school must be outside the flood zone, near a main road, and on land with a slope of 5% or less. The limit for the distance to a road is raised from 2 km to 4 km. Which sites now meet all the rules?", name(b),
               list(pool.items())[:4], f"With a limit of 4 km, {name(b)} are outside the flood zone, near enough to a road and not too steep. A small change in one rule changes the answer, so the choice of rules matters as much as the maps.", stim)


# =================================================================== Unit 2

def farm_density(rng, d):
    """Topic 2.1: agricultural density, and what it says beside physiological density."""
    farms = rng.sample([100, 150, 200, 250, 300, 400, 500], 5)            # thousands of km² of farmland
    per = rng.sample([2, 4, 5, 8, 12, 20, 30, 40, 60], 5)                 # farmers on each km²
    farmers = [a * p for a, p in zip(farms, per)]
    if d != "hard":
        stim = table("Farmers (thousands) and farmland (thousands of km²) in five countries that grow the same crops", ["", "Farmers", "Farmland"], [[n[-1], f"{w:,}", a] for n, w, a in zip(LANDS, farmers, farms)])
        if d == "easy":
            i = rng.randrange(5)
            return hug(rng, f"What is the agricultural density of {LANDS[i]}, in farmers per km² of farmland?", per[i],
                       [(per[j], f"That is {LANDS[j]}.") for j in FIVE if j != i], f"Divide farmers by farmland: {farmers[i]:,} ÷ {farms[i]} = {per[i]}.", stim, rank=False)
        k = _clear(per, min, 1.4)
        if farmers.index(min(farmers)) == k or farms.index(max(farms)) == k:
            raise Degenerate
        return hug(rng, "In which country do machines most likely do the largest share of the farm work?", LANDS[k],
                   _others(LANDS, k, lambda j: f"It has {per[j]} farmers for each km² of farmland, more than {per[k]}." + (" It has the fewest farmers, but also little farmland." if farmers[j] == min(farmers) else "")),
                   f"Agricultural density is farmers ÷ farmland. {LANDS[k]} has only {per[k]} farmers for each km², so each of them must work much more land, which takes machines.", stim)
    people = rng.choice([200, 300, 400])
    lo, hi = rng.choice([(4, 60), (5, 80), (6, 70), (8, 90)])
    a, b = rng.sample(["Country A", "Country B"], 2)
    val = {a: lo, b: hi}
    stim = table("Two countries (people per km² of farmland)", ["", "All people", "Farmers"], [[n, people, val[n]] for n in ("Country A", "Country B")])
    # who relies on machines, and what the equal first column means
    right = f"Each has to feed the same number of people from a km² of farmland, but {a} does it with far fewer farmers"
    wrong = [(f"Each has to feed the same number of people from a km² of farmland, but {b} does it with far fewer farmers", f"{b} has {hi} farmers on each km², and {a} has {lo}."),
             (f"{a} has far less farmland for each of its people than {b}, so it needs fewer farmers", "The first column is the same in both, so the farmland for each person is the same."),
             (f"{b} has far less farmland for each of its people than {a}, so it needs more farmers", "The first column is the same in both, so the farmland for each person is the same."),
             (f"Both countries are equally crowded if all of their land is counted, so their farms must be alike", "The table counts farmland only. It does not say how much land there is in all.")]
    return hug(rng, "What do the two densities together show about these countries?", right, wrong,
               f"Physiological density (all people ÷ farmland) is {people} in both, so the pressure on farmland is the same. Agricultural density (farmers ÷ farmland) is {lo} in {a} and {hi} in {b}, which suggests that {a} uses more machines.", stim)


@patient
def dtm_graph(rng, d):
    """Topic 2.5: birth and death rates over two centuries."""
    fall_d = rng.choice([1825, 1850, 1875, 1900] if d == "easy" else [1825, 1850, 1875])
    fall_b = fall_d + rng.choice([50, 75])
    years = list(range(1800, 2001, 25))
    b0, d0 = rng.choice([(40, 36), (42, 38), (38, 34), (40, 38), (42, 40)])
    b1, d1 = rng.choice([(12, 10), (14, 10), (12, 8)])
    steps_b, steps_d = 3, 3
    slide = lambda start, hi, lo, steps, y: hi if y <= start else lo if y >= start + 25 * steps else round(hi - (hi - lo) * (y - start) / (25 * steps))
    birth = [slide(fall_b, b0, b1, steps_b, y) for y in years]
    death = [slide(fall_d, d0, d1, steps_d, y) for y in years]
    if d == "medium" and fall_b + 75 > 2000 or d == "hard" and fall_b + 75 > 1975:      # the change must end inside the graph
        raise Degenerate
    stim = F.stimulus(F.line_graph("Birth rate and death rate of one country", "Year", "Per 1,000 people", (1800, 2000, 50), (0, 50, 10),
                                   [("Births", list(zip(years, birth))), ("Deaths", list(zip(years, death)))]))
    gap = [b - x for b, x in zip(birth, death)]
    if d == "easy":
        opts = [1800, 1850, 1900, 1950, 2000]
        g = [gap[years.index(y)] for y in opts]
        fast = rng.random() < 0.6
        k = _clear(g, max if fast else min, 1.2 if fast else 1.7)
        return hug(rng, f"Leaving migration aside, in which of these years was the population growing {'fastest' if fast else 'most slowly'}?", str(opts[k]),
                   [(str(opts[j]), f"The gap between the lines was about {g[j]} per 1,000, {'less' if fast else 'more'} than about {g[k]}.") for j in FIVE if j != k],
                   f"Growth without migration is births minus deaths, the gap between the two lines. It is {'widest' if fast else 'narrowest'} in {opts[k]}.", stim, rank=False)
    if d == "medium":
        spans = {"Stage 1": (1800, fall_d), "Stage 2": (fall_d, fall_b), "Stage 3": (fall_b, fall_b + 75), "Stage 4": (fall_b + 75, 2000)}
        spans = {k: v for k, v in spans.items() if v[1] > v[0]}
        s = rng.choice(["Stage 2", "Stage 3"])
        span = lambda a, z: f"From about {a} to about {z}"
        a, z = spans[s]
        what = {"Stage 1": "both rates are high and close together", "Stage 2": "deaths fall while births stay high", "Stage 3": "births fall toward deaths", "Stage 4": "both rates are low"}
        wrong = [(span(*v), f"In those years {what[k]}. That is {k.lower()}.") for k, v in spans.items() if k != s]
        wrong += [(span(1800, fall_b), "That adds the years before the death rate began to fall."), (span(fall_d, 2000), "That runs on through the last two stages.")]
        wrong = [w for w in wrong if w[0] != span(a, z)]
        return hug(rng, f"According to the demographic transition model, when was this country in {s.lower()}?", span(a, z), wrong[:4],
                   f"In {s.lower()} {what[s]}. The graph shows that from about {a} to about {z}.", stim)
    line = rng.choice(["births", "deaths"])
    start = fall_b if line == "births" else fall_d
    causes = {"deaths": ["Cleaner water, better sanitation and a steadier supply of food", "Vaccination and cleaner drinking water in the growing towns"],
              "births": ["More schooling for girls and more women in paid work", "City life, in which children cost more and earn less than on a farm"]}
    other = "deaths" if line == "births" else "births"
    wrong = [(rng.choice(causes[other]), f"That would lower the {'death' if other == 'deaths' else 'birth'} rate first."),
             ("The arrival of large numbers of young workers from abroad", "Migration is not counted in either line, and young workers would tend to raise the birth rate."),
             ("A rise in the number of people who were old enough to retire and draw a pension", "More old people would tend to raise the death rate, and they come later than this."),
             ("Laws that rewarded couples for having larger families", "Such laws aim to raise the birth rate.")]
    return hug(rng, f"Which change best explains the fall in {line} that begins around {start}?", rng.choice(causes[line]), wrong,
               ("The birth rate falls in stage 3, when children become costly, schooling lasts longer and women have more choices." if line == "births" else
                "The death rate falls first, in stage 2, because of better food, clean water and the control of disease. Births stay high for a generation or two."), stim)


DISEASE = {   # share of deaths from infections and famine, from heart disease and cancer, from everything else; years of life expected
    "early": ((66, 74), (6, 10), (31, 38)), "falling": ((38, 46), (26, 34), (50, 58)), "late": ((4, 8), (68, 76), (74, 82))}


def death_causes(rng, d):
    """Topic 2.5: the epidemiological transition read from causes of death."""
    if d == "hard":
        a, b = rng.choice([("early", "falling"), ("falling", "late"), ("early", "late")])
        r = lambda k: [rng.randint(*DISEASE[k][0]), rng.randint(*DISEASE[k][1]), rng.randint(*DISEASE[k][2])]
        x, y = r(a), r(b)
        y1, y2 = rng.choice([(1900, 1960), (1920, 1980), (1940, 2000), (1950, 2010)])
        stim = table("One country: share of deaths from infections and hunger and from heart disease and cancer (%), and life expectancy at birth", ["", "Infections", "Chronic", "Years"], [[y1, *x], [y2, *y]])
        return hug(rng, f"Which other change most likely took place in this country between {y1} and {y2}?", rng.choice(["The death rate among young children fell", "Far fewer children died before the age of five"]),
                   [("The share of people over 65 became smaller", "People who live longer make the older groups larger."), ("Epidemics became a more common cause of death", f"Infections fell from {x[0]}% of deaths to {y[0]}%."),
                    ("Heart disease became easier to catch from other people", "Chronic diseases are not passed on. Their share grows because fewer people die young of something else."),
                    ("The average person died at a younger age", f"Life expectancy rose from {x[2]} to {y[2]} years.")],
                   "Infections kill mostly the young. As clean water, better food and vaccines cut those deaths, more people live long enough to die of the diseases of old age. That shift is the epidemiological transition.", stim)
    kinds = ["early", "falling", "late"] + rng.sample(["early", "falling"], 1) + [rng.choice(["early", "falling"])]
    if d == "medium":
        kinds = rng.choice([["early", "falling", "falling", "falling", "falling"], ["late", "falling", "falling", "falling", "falling"], ["falling", "early", "early", "late", "late"]])
    target = "late" if d == "easy" else kinds[0]
    rng.shuffle(kinds)
    rows = [[rng.randint(*DISEASE[k][0]), rng.randint(*DISEASE[k][1]), rng.randint(*DISEASE[k][2])] for k in kinds]
    stim = table("Share of deaths from infections and hunger and from heart disease and cancer (%), and life expectancy at birth, in five countries", ["", "Infections", "Chronic", "Years"], [[n[-1], *r] for n, r in zip(LANDS, rows)])
    if kinds.count(target) != 1:
        raise Degenerate
    k = kinds.index(target)
    if d == "easy":
        return hug(rng, "Which country has gone furthest through the epidemiological transition?", LANDS[k],
                   _others(LANDS, k, lambda j: f"Infections and hunger still cause {rows[j][0]}% of its deaths."),
                   f"In the epidemiological transition, chronic diseases of old age take the place of infections as the main causes of death. In {LANDS[k]} they cause {rows[k][1]}% of deaths and infections only {rows[k][0]}%.", stim)
    say = {"early": "is still in the age of pestilence and famine", "falling": "is in the age of receding epidemics", "late": "has reached the age of degenerative diseases"}
    why = {"early": "most people die of infections or hunger, and life is short", "falling": "infections are giving way to chronic diseases, and people live longer than before", "late": "nearly all deaths come late in life, from heart disease and cancer"}
    return hug(rng, f"Which country {say[target]}?", LANDS[k],
               _others(LANDS, k, lambda j: f"It {say[kinds[j]]}: infections cause {rows[j][0]}% of its deaths, and people live about {rows[j][2]} years."),
               f"In {LANDS[k]} {why[target]}: infections cause {rows[k][0]}% of deaths, chronic diseases {rows[k][1]}%, and life expectancy is {rows[k][2]} years.", stim)


BANDS = ["0–9", "10–19", "20–29", "30–39", "40–49", "50–59", "60–69", "70+"]


def _pyramid(place, male, female):
    """A population pyramid with one bar for each ten years of age, males to the left."""
    left, right, unit, top, step = 126, 174, 7, 24, 18
    bottom = top + step * len(BANDS)
    els = [F.text(left - 56, 12, "Male", size="s"), F.text(right + 56, 12, "Female", size="s")]
    for pct in (0, 5, 10, 15):
        for x in (left - pct * unit, right + pct * unit):
            els += [F.segment((x, top - 2), (x, bottom), color="muted", dashed=True), F.text(x, bottom + 10, str(pct), size="xs")]
    for i, age in enumerate(reversed(BANDS)):
        m, f = male[len(BANDS) - 1 - i], female[len(BANDS) - 1 - i]
        y = top + i * step
        els += [F.rect(left - m * unit, y + 1, m * unit, step - 3, r=0, fill="accent"), F.rect(right, y + 1, f * unit, step - 3, r=0, fill="teal"), F.text(150, y + step / 2, age, size="xs")]
    els.append(F.text(150, bottom + 26, "Percent of the population", size="xs"))
    said = "; ".join(f"ages {a}: male {m}, female {f}" for a, m, f in zip(BANDS, male, female))
    return F.stimulus(F.diagram(els, height=bottom + 36, caption=f"Population of {place} by age and sex",
                                alt=f"Percent of the population of {place}, from the youngest group to the oldest. {said}. Drawn as horizontal bars, male to the left and female to the right, with the youngest at the bottom."))


SHAPES = {   # half of the population in each band, in percent of the whole
    "young": [14, 11, 8, 6, 5, 3, 2, 1], "steady": [6.5, 6.5, 7, 7, 7, 6.5, 5.5, 4], "old": [3, 4, 5, 6, 7.5, 8.5, 8.5, 7.5]}
SAY = {"young": "A young population that is growing fast", "steady": "A population that is staying about the same size", "old": "An aging population with very few children",
       "workers": "A population with many men who came to work", "campus": "A population swelled by young adults of both sexes"}


def pyramid(rng, d):
    """Topics 2.3 and 2.9: reading an age pyramid, explaining its shape, and moving it forward in time."""
    jig = lambda v: [round(x + rng.choice([0, 0, 0.5, -0.5]), 1) if x > 2 else x for x in v]
    if d == "easy":
        k = rng.choice(["young", "steady", "old"])
        m, f = jig(SHAPES[k]), jig(SHAPES[k])
        stim = _pyramid("Country K", m, f)
        note = {"young": "That shape has a wide base, and each bar is shorter than the one below it.", "steady": "That shape has sides that rise almost straight up.", "old": "That shape has a narrow base and its longest bars near the top.",
                "workers": "That shape bulges on the male side at working ages.", "campus": "That shape bulges on both sides at ages 20 to 29."}
        return hug(rng, "Which description fits the population shown?", SAY[k], [(SAY[j], note[j]) for j in SAY if j != k],
                   {"young": f"The bars are longest at the bottom: {m[0]}% of the people are boys under 10 and {f[0]}% are girls. More people will reach the age of having children each year.",
                    "steady": "The bars are about the same length up to old age, so each generation is about as large as the one before it.",
                    "old": f"Children under 10 are only {dec(m[0] + f[0], 1)}% of the population, and the longest bars are above age 40."}[k], stim)
    if d == "medium":
        k = rng.choice(["workers", "campus", "notch", "retired"])
        base = {"workers": [5, 5, 5, 5, 4.5, 3.5, 2.5, 1.5], "campus": [3, 5, 14, 6, 4, 3, 2.5, 2], "notch": [8, 8, 7.5, 7, 3, 5.5, 4, 3], "retired": [2.5, 2.5, 2.5, 3, 4, 7, 12, 14]}[k]
        m, f = jig(base), jig(base)
        if k == "workers":
            m = [5, 5, 12.5, 14, 10, 4, 1.5, 0.5]
        if k == "campus" and max(m[2], f[2]) > 14.5:
            raise Degenerate
        place = "a town" if k in ("campus", "retired") else "a country"
        stim = _pyramid("Kellin" if place == "a town" else "Country K", m, f)
        reasons = {"workers": "Foreign men came to work on building sites and in oil fields", "campus": "A large university draws students from other places", "notch": "Few babies were born, and many died, during a war some forty-five years ago",
                   "retired": "Older people move there for the climate, and the young leave for work", "nurses": "Women from abroad came to work in homes and hospitals"}
        where = {"workers": "That would lengthen the male bars at ages 20 to 49.", "campus": "That would lengthen the bars for ages 20 to 29 on both sides.", "notch": "That would shorten one pair of bars, for ages 40 to 49.",
                 "retired": "That would give the longest bars to the oldest groups.", "nurses": "That would lengthen the female bars, not the male ones."}
        return hug(rng, f"What best explains the unusual shape of the population of this {place.split()[1]}?", reasons[k], [(v, where[j]) for j, v in reasons.items() if j != k],
                   {"workers": f"Men aged 30 to 39 are {m[3]}% of the population and women of that age only {f[3]}%. A bulge on one side at working ages points to labor migration.",
                    "campus": f"People aged 20 to 29 are {dec(m[2] + f[2], 1)}% of the town, far more than the groups on either side.",
                    "notch": f"The group aged 40 to 49 is much smaller than the ones above and below it. Those people were born about forty to fifty years ago, when fewer children were born or survived.",
                    "retired": f"People over 60 are {dec(m[6] + f[6] + m[7] + f[7], 1)}% of the town, and there are few young adults or children."}[k], stim)
    # a small group moves up two bars in twenty years
    notch = rng.choice([1, 2, 3, 4])
    v = [7.5, 7.5, 7, 7, 6.5, 6, 5, 3.5]
    v[notch] = 3
    m, f = jig(v), jig(v)
    stim = _pyramid("Country K", m, f)
    ahead = rng.choice([1, 2])
    to = notch + ahead
    if to > 6:
        raise Degenerate
    labels, wrong = {to}, []
    for i, why in [(notch, "That is the small group today. In the years that pass, those people grow older."), (notch - ahead, "That moves the group down. People grow older, not younger."),
                   (to + 1, "That moves the group one bar too far."), (notch + (3 - ahead), "Each bar covers ten years: count how many bars the people move up."), (0, "Nothing in the figure says how many children will be born."), (7, "The people of the small group will not be that old yet.")]:
        if 0 <= i < 8 and i not in labels:
            labels.add(i)
            wrong.append((f"Ages {BANDS[i]}", why))
    return hug(rng, f"If there is little migration, in which age group will the narrow part of this pyramid be in {ahead * 10} years?", f"Ages {BANDS[to]}", wrong[:4],
               f"The narrow bars today are at ages {BANDS[notch]}. In {ahead * 10} years those people will be {ahead * 10} years older, so the narrow part moves up {'one bar' if ahead == 1 else 'two bars'}, to ages {BANDS[to]}. Schools, employers and pension funds use a pyramid in this way to plan ahead.", stim)


def distance_moved(rng, d):
    """Topics 2.8 and 2.10: Ravenstein's statements tested on a table of moves."""
    near_w, near_m = rng.randint(66, 76), rng.randint(44, 54)
    far_w, far_m = rng.randint(6, 10), rng.randint(20, 27)
    rows = [["Under 50 km", near_w, near_m], ["50 to 300 km", 100 - near_w - far_w, 100 - near_m - far_m], ["Over 300 km", far_w, far_m]]
    y = rng.choice([1880, 1890, 1900, 1910])
    if d != "hard":
        stim = table(f"How far people who left the farms of one county moved in {y} (% of women, % of men)", ["Distance", "Women", "Men"], rows)
        if d == "easy":
            who, c = rng.choice([("women", 1), ("men", 2)])
            o = 3 - c
            band = rng.choice([("less than 300 km", rows[0][c] + rows[1][c]), ("50 km or more", rows[1][c] + rows[2][c])])
            alt = {"less than 300 km": [rows[0][c], rows[1][c], rows[0][o] + rows[1][o], rows[0][c] + rows[2][c]], "50 km or more": [rows[1][c], rows[2][c], rows[1][o] + rows[2][o], rows[0][c] + rows[2][c]]}[band[0]]
            notes = ["That is only one of the two rows that count.", "That is only one of the two rows that count.", f"That is the column for {'men' if who == 'women' else 'women'}.", "That adds the wrong pair of rows."]
            return hug(rng, f"What percentage of the {who} moved {band[0]}?", f"{band[1]}%", [(f"{v}%", n) for v, n in zip(alt, notes)],
                       f"Add the two rows: {band[1]}%.", stim, rank=False)
        right = rng.choice(["Most migrants move only a short distance from home", "Women are more likely than men to move a short distance", "Men are more likely than women to make a long move"])
        return hug(rng, "Which of Ravenstein's statements about migration does the table support?", right,
                   [("Every stream of migrants starts a smaller one back", "He did say that, but the table counts only people who left the county."),
                    ("People from towns migrate less often than people from farms", "He did say that, but the table covers only people who left farms."),
                    ("Those who go far head for great centers of trade", "He did say that, but the table gives distances, not destinations."),
                    ("Most migrants are adults who travel without their families", "He did say that most are adults, but the table does not give ages or families.")],
                   f"{near_w}% of the women and {near_m}% of the men moved less than 50 km, and only {far_w}% of the women went more than 300 km against {far_m}% of the men.", stim)
    y2 = rng.choice([1980, 1990, 2000, 2010])
    new = rng.randint(far_m + 4, far_m + 14)
    stim = table("Migrants who left the farms of one county and moved more than 300 km (% of all who left)", ["", "Women", "Men"], [[y, far_w, far_m], [y2, new, rng.randint(new - 4, new + 2)]])
    right = rng.choice(["More women finished school and took jobs in cities", "Jobs in offices, hospitals and factories opened to women"])
    return hug(rng, "Which change best explains what happened to women's migration?", right,
               [("Farm families began to need many more hands at harvest time", "That would keep people at home."), ("Fewer women than men left the county in the later year", "The table gives shares of each group, not the number who left."),
                ("Distance began to matter more to migrants", "More people went far, so distance mattered less."), ("Women married earlier and had larger families than before", "Early marriage and large families make a long move for work less likely.")],
               f"The share of women who went more than 300 km rose from {far_w}% to {new}%, close to the share of men. As schooling, paid work and roles open up for women, fewer of them move only to a nearby village.", stim)


# =================================================================== Unit 4

@patient
def sea_zones(rng, d):
    """Topic 4.5: the zones of the law of the sea, and a boundary between two coasts."""
    if d != "hard":
        dist = [rng.randint(3, 11), rng.randint(30, 90), rng.randint(110, 190), rng.randint(230, 330), rng.randint(350, 600)]
        what = ["Trawler", "Oil rig", "Tanker", "Survey ship", "Yacht"]
        rng.shuffle(what)
        order = rng.sample(FIVE, 5)
        names = [f"The {what[i].lower()}" for i in order]
        rows = [[what[i], dist[i]] for i in order]
        stim = table("Five vessels and platforms off the coast of a state (distance from the coast in nautical miles; no other state is near)", ["", "Distance"], rows)
        if d == "easy":
            zone = rng.choice(["territorial", "beyond"])
            if zone == "territorial":
                k = order.index(0)
                return hug(rng, "A state's territorial sea reaches 12 nautical miles from its coast. Which of the five is in the territorial sea?", names[k],
                           _others(names, k, lambda j: f"It is {rows[j][1]} nautical miles out, beyond the 12-mile limit."), f"{names[k]} is {rows[k][1]} nautical miles from the coast, inside the 12-mile limit.", stim)
            dist2 = [r[1] for r in rows]
            k = dist2.index(max(v for v in dist2 if v <= 200))
            return hug(rng, "A state's exclusive economic zone reaches 200 nautical miles from its coast. Which of the five is farthest out but still inside the zone?", names[k],
                       _others(names, k, lambda j: f"It is {dist2[j]} nautical miles out, " + ("past the 200-mile limit." if dist2[j] > 200 else "closer in.")), f"{names[k]} is {dist2[k]} nautical miles out. The two that are farther away are past 200.", stim)
        spot = rng.choice([("fishing", 40, 190), ("passing", 40, 190), ("open", 230, 400)])
        x = rng.randint(spot[1], spot[2])
        if spot[0] == "fishing":
            q, right = f"A foreign trawler catches fish {x} nautical miles from the coast of a state, with no other state near. What may the coastal state do under the law of the sea?", "Stop the trawler, because the fish of its exclusive economic zone are its own to manage"
        elif spot[0] == "passing":
            q, right = f"A foreign cargo ship sails past {x} nautical miles from the coast of a state without stopping. What may the coastal state do under the law of the sea?", "Nothing, because ships of all states may sail through an exclusive economic zone"
        else:
            q, right = f"A foreign trawler catches fish {x} nautical miles from the coast of a state, with no other state near. What may the coastal state do under the law of the sea?", "Nothing, because waters that far out lie beyond its exclusive economic zone"
        pool = [("Stop the trawler, because the fish of its exclusive economic zone are its own to manage", "The zone ends 200 nautical miles from the coast."),
                ("Nothing, because ships of all states may sail through an exclusive economic zone", "Sailing through is free. Taking fish or oil is not."),
                ("Nothing, because waters that far out lie beyond its exclusive economic zone", "The zone reaches 200 nautical miles from the coast, and the vessel is inside it."),
                ("Turn the vessel back, because it has full sovereignty over all waters within 200 nautical miles", "Full sovereignty ends at 12 nautical miles. Farther out a state has rights to resources only."),
                ("Nothing, because a state has no rights beyond the 12 nautical miles of its territorial sea", "Beyond 12 miles it still has rights to fish, oil and gas, as far as 200 miles."),
                ("Charge the vessel a toll for the use of its waters", "A state does not own the open water of its exclusive economic zone.")]
        if spot[0] == "open":
            pool[1] = (pool[1][0], "The trawler is fishing, not passing through, and it is outside the zone.")
        if spot[0] == "passing":
            pool = [p for p in pool if not p[0].startswith("Stop the trawler")] + [("Search the ship for fish and oil, because it may have taken some from the zone", "Passing through gives no ground for that. The ship did not stop.")]
        wrong = [p for p in pool if p[0] != right][:4]
        stim = table("Zones of the sea, measured from a state's coast (nautical miles)", ["Zone", "Reaches"], [["Territorial sea", 12], ["Exclusive economic", 200]])
        return hug(rng, q, right, wrong, {"fishing": f"At {x} nautical miles the trawler is inside the exclusive economic zone, where the coastal state has the rights to fish, oil and gas.",
                                          "passing": f"At {x} nautical miles the ship is inside the exclusive economic zone. The coastal state controls the resources there, not the passage of ships.",
                                          "open": f"The exclusive economic zone ends at 200 nautical miles, and {x} is beyond it. The fish of the high seas are open to all."}[spot[0]], stim)
    width = rng.choice([240, 260, 300, 320, 360])
    half = width // 2
    pts = sorted(rng.sample([x for x in range(20, width - 19, 10) if abs(x - half) >= 10], 5))
    a_side = [i for i in FIVE if pts[i] < half]
    if len(a_side) not in (2, 3):
        raise Degenerate
    names = [f"Well {i + 1}" for i in FIVE]
    stim = table(f"Five gas wells on a line between the coasts of State A and State B, which are {width} nautical miles apart (distance from State A in nautical miles)", ["Well", "Distance"], [[i + 1, p] for i, p in enumerate(pts)])
    near = rng.random() < 0.5
    k = a_side[-1] if near else a_side[-1] + 1
    who, end = ("State A", "farthest from State A") if near else ("State B", "farthest from State B")
    return hug(rng, f"The two states have agreed on the median line, halfway between their coasts, as the boundary of their exclusive economic zones. Which well is {end} but still belongs to {who}?", names[k],
               _others(names, k, lambda j: f"At {pts[j]} nautical miles from State A it is on the other side of the line, which is {half} from each coast." if (j in a_side) != near else "It belongs to the right state, but another of that state's wells is farther out."),
               f"The coasts are less than 400 nautical miles apart, so two full zones of 200 would overlap. The median line is {half} nautical miles from each coast. {names[k]}, at {pts[k]} from State A, is the last well on {who}'s side.", stim)


# =================================================================== Unit 5

def _houses(rng, kind):
    """(x, y) of farmhouses on a 272 by 150 field: in one cluster, along a road, or scattered."""
    if kind == "clustered":
        cx, cy = rng.randint(110, 190), rng.randint(65, 105)
        pts = [(cx + dx * 12 + rng.uniform(-2, 2), cy + dy * 12 + rng.uniform(-2, 2)) for dx in range(-2, 3) for dy in range(-1, 2)]
        return [(round(x, 1), round(y, 1)) for x, y in rng.sample(pts, 13)], None
    if kind == "linear":
        y0, y1 = rng.randint(50, 120), rng.randint(50, 120)
        line = lambda x: y0 + (y1 - y0) * (x - 14) / 272
        return [(round(26 + i * 20.0 + rng.uniform(-3, 3), 1), round(line(26 + i * 20) + (9 if i % 2 else -9), 1)) for i in range(13)], ((14, y0), (286, y1))
    out = []
    for i in range(4):
        for j in range(3):
            out.append((round(48 + i * 68 + rng.uniform(-13, 13), 1), round(35 + j * 50 + rng.uniform(-9, 9), 1)))
    return out, None


def _rural(rng, kind):
    """A map of farmhouses (settlement pattern) or of property lines (survey system)."""
    els = [F.rect(14, 10, 272, 150, stroke="ink", line_width=1.4, fill="surface")]
    if kind in ("clustered", "linear", "dispersed"):
        pts, road = _houses(rng, kind)
        if road:
            els.append(F.segment(*road, stroke="ink", line_width=2.4))
        els.append(F.dots(pts, r=3.2, fill="accent"))
        els += [F.dots([(22, 180)], r=3.2, fill="accent"), F.text(31, 180, "farmhouse", anchor="start", size="s", weight="normal")]
        if road:
            els += [F.segment((112, 180), (132, 180), stroke="ink", line_width=2.4), F.text(138, 180, "road", anchor="start", size="s", weight="normal")]
        said = "; ".join(f"{round(x)} across, {round(y)} down" for x, y in pts)
        alt = f"Positions of {len(pts)} farmhouses on a map 300 units wide: {said}." + (f" A road runs from the left edge at {road[0][1]} down to the right edge at {road[1][1]} down." if road else " No road is drawn.")
        return F.stimulus(F.diagram(els, alt=alt, height=194, caption="Farmhouses in one district"))
    if kind == "long lots":
        n = rng.choice([8, 9, 10])
        river = [(14, 136), (82, 129), (150, 138), (218, 128), (286, 135)]
        els.append(F.polyline(river, smooth=True, stroke="accent", line_width=5))
        for i in range(1, n):
            x = round(14 + 272 * i / n + rng.uniform(-2, 2), 1)
            els.append(F.segment((x, 10), (x, 131), stroke="ink", line_width=1))
        alt = f"{n} long, narrow farms lie side by side. Each runs from the top of the map to a river that crosses it near the bottom, so each has a short stretch of the bank."
        key = [F.segment((14, 180), (36, 180), stroke="accent", line_width=5), F.text(42, 180, "river", anchor="start", size="s", weight="normal"), F.segment((112, 180), (132, 180), stroke="ink", line_width=1), F.text(138, 180, "property line", anchor="start", size="s", weight="normal")]
    elif kind == "township and range":
        nx, ny = rng.choice([(9, 5), (7, 4)])
        for i in range(1, nx):
            els.append(F.segment((round(14 + 272 * i / nx, 1), 10), (round(14 + 272 * i / nx, 1), 160), stroke="ink", line_width=1))
        for j in range(1, ny):
            els.append(F.segment((14, round(10 + 150 * j / ny, 1)), (286, round(10 + 150 * j / ny, 1)), stroke="ink", line_width=1))
        els.append(F.polyline([(14, 60), (90, 84), (160, 70), (230, 104), (286, 96)], smooth=True, stroke="accent", line_width=3))
        alt = f"Straight property lines cross at right angles and cut the land into {nx * ny} equal squares, {nx} across and {ny} down. A river winds over the map and the lines take no notice of it."
        key = [F.segment((14, 180), (36, 180), stroke="accent", line_width=3), F.text(42, 180, "river", anchor="start", size="s", weight="normal"), F.segment((112, 180), (132, 180), stroke="ink", line_width=1), F.text(138, 180, "property line", anchor="start", size="s", weight="normal")]
    else:
        w = lambda v: round(v + rng.uniform(-9, 9), 1)
        creek = [(w(100), 10), (w(118), w(56)), (w(96), w(108)), (w(112), 160)]
        rock, tree = (w(206), w(42)), (w(184), w(118))
        els.append(F.polyline(creek, stroke="accent", line_width=3))
        for a, b in [((14, w(62)), creek[1]), (creek[1], rock), (rock, (286, w(74))), (rock, (w(190), 10)), (creek[2], tree), (tree, (286, w(126))), (tree, rock), (tree, (w(198), 160)), ((14, w(118)), creek[2])]:
            els.append(F.segment(a, b, stroke="ink", line_width=1))
        els += [F.circle(*rock, 4, fill="ink", solid=True), F.circle(*tree, 4, fill="ink", solid=True)]
        alt = "Farms of many sizes and shapes. Their crooked borders follow a creek or run from one marked point, such as a rock or a tree, to another. No two farms are alike and few corners are square."
        key = [F.segment((14, 180), (36, 180), stroke="accent", line_width=3), F.text(42, 180, "creek", anchor="start", size="s", weight="normal"), F.circle(100, 180, 4, fill="ink", solid=True), F.text(109, 180, "rock or tree", anchor="start", size="s", weight="normal"),
               F.segment((194, 180), (212, 180), stroke="ink", line_width=1), F.text(218, 180, "border", anchor="start", size="s", weight="normal")]
    return F.stimulus(F.diagram(els + key, alt=alt, height=194, caption="Farms in one district"))


RURAL = {   # name; why it looks as it does; what follows from it
    "clustered": ("A clustered settlement", "Families lived close together and walked out to their fields, sharing a well, a church or a common defense",
                  "One school in the middle can be reached on foot by nearly every child"),
    "dispersed": ("A dispersed settlement", "Each family lived on its own large farm, away from its neighbors",
                  "A school bus must drive a long way between one stop and the next"),
    "linear": ("A linear settlement", "Each family wanted a place on the road, which carried its goods to market",
               "One bus route with stops along a single line can serve almost every home"),
    "long lots": ("Long lots", "Each family got a share of the river, which served as its road and its water supply",
                  "Neighbors live close together along the bank, though each farm is far longer than it is wide"),
    "township and range": ("Township and range", "A government measured the land in equal squares so that it could be sold quickly",
                           "Later roads and fields tend to run in straight lines north to south and east to west"),
    "metes and bounds": ("Metes and bounds", "Settlers claimed land piece by piece and marked it by streams, rocks and trees",
                         "When an old tree falls or a creek shifts, neighbors may quarrel over where one farm ends"),
}


def rural_map(rng, d):
    """Topic 5.2: settlement patterns and survey systems, seen on a map."""
    kind = rng.choice(list(RURAL))
    stim = _rural(rng, kind)
    lot = kind in ("long lots", "township and range", "metes and bounds")
    pool = [k for k in RURAL if k != kind]
    looks = {"clustered": "the houses stand together with open fields around them", "dispersed": "the houses stand far apart, each on its own land", "linear": "the houses form a line along a road or a river",
             "long lots": "narrow farms run back from a river", "township and range": "property lines form a grid of squares", "metes and bounds": "irregular borders follow streams and landmarks"}
    if d == "easy":
        same = [k for k in pool if (k in ("long lots", "township and range", "metes and bounds")) == lot]
        more = [("Enclosure", "That was the fencing of shared fields into private ones. It is not a way of surveying."), ("Von Thünen's rings", "Those are zones of farming around a market, not property lines."), ("Terracing", "That is the cutting of steps into a slope to make level fields.")] if lot else \
               [("A squatter settlement", "That is made up of homes built without permission, mostly in fast-growing cities."), ("An edge city", "That is a cluster of offices and stores near a highway."), ("A primate city", "That is a city far larger than any other in its country.")]
        return hug(rng, "Which survey system divided this land?" if lot else "Which rural settlement pattern does the map show?", RURAL[kind][0],
                   [(RURAL[k][0], f"In that {'system' if lot else 'pattern'} {looks[k]}.") for k in same] + rng.sample(more, 2),
                   f"The map shows that {looks[kind]}.", stim)
    col = 1 if d == "medium" else 2
    prompt = {1: "Which best explains the pattern on the map?", 2: "Which is a likely result of the pattern on the map?"}[col]
    clash = {"clustered": {"linear"}, "linear": {"clustered", "long lots"}, "long lots": {"linear"}, "township and range": set(), "metes and bounds": set(), "dispersed": set()}[kind] if d == "hard" else ({"linear"} if kind == "long lots" else {"long lots"} if kind == "linear" else set())
    rest = [k for k in pool if k not in clash]
    extra = {1: ("The land was divided by heirs until every field was too small to farm", "Nothing on the map shows farms being split again and again."), 2: ("The district will be too crowded for any farming within a few years", "The map gives no sign of how fast the population is growing.")}[col]
    wrong = [(RURAL[k][col], f"That would fit a place where {looks[k]}.") for k in rest][:4]
    if len(wrong) < 4:
        wrong.append(extra)
    return hug(rng, prompt, RURAL[kind][col], wrong, f"On the map {looks[kind]}. {RURAL[kind][col]}.", stim)


@patient
def farm_size(rng, d):
    """Topic 5.7: fewer and larger farms, and economies of scale."""
    y1, y2 = rng.choice([(1950, 2010), (1960, 2020), (1970, 2020)])
    n1, n2 = rng.choice([(400, 100), (500, 200), (600, 150), (800, 200), (300, 120)])
    s1 = rng.choice([20, 25, 30, 40])
    s2 = s1 * n1 // n2 * rng.choice([95, 100, 100, 90]) // 100
    if d != "hard":
        stim = table("Farms in one country: number (thousands) and average size (hectares)", ["Year", "Farms", "Size"], [[y1, n1, s1], [y2, n2, s2]])
        if d == "easy":
            i = rng.randrange(2)
            n, s = ((n1, s1), (n2, s2))[i]
            f = lambda v: f"{dec(v / 1000, 1)} million hectares"
            return hug(rng, f"About how much land was farmed in {(y1, y2)[i]}?", f(n * s), [(f(n * s * 10), "Check the zeros: 1,000 thousand is one million."), (f((n + s) * 100), "Multiply the two numbers; do not add them."), (f(n * s / 2), "Multiply the number of farms by the average size."), (f(n * s * 2), "Multiply the number of farms by the average size."), (f(n * s * 1.5), "Multiply the number of farms by the average size.")],
                       f"{n} thousand farms × {s} hectares = {n * s:,} thousand hectares, or {f(n * s)}.", stim)
        kind = rng.choice(["merged", "divided", "lost"])
        if kind == "divided":                                      # an old estate system broken up
            n1, n2, s1, s2 = n2, n1, s2, s1
        if kind == "lost":
            n2, s2 = n1 * rng.choice([60, 65, 70]) // 100, s1 * rng.choice([80, 90, 100]) // 100
        stim = table("Farms in one country: number (thousands) and average size (hectares)", ["Year", "Farms", "Size"], [[y1, n1, s1], [y2, n2, s2]])
        t1, t2 = n1 * s1, n2 * s2
        say = {"merged": "Large commercial farms took over the land of small ones", "divided": "Large estates were broken up into many small farms", "lost": "A large part of the farmland passed out of farming",
               "opened": "Settlers cleared new land and doubled the area farmed", "steady": "The number of farms changed, but not their average size"}
        note = {"merged": "Then there would be fewer farms, and the average farm would be larger.", "divided": "Then there would be more farms, and the average farm would be smaller.", "lost": f"Then the total would fall. It went from {n1} × {s1} = {t1:,} to {n2} × {s2} = {t2:,} thousand hectares.",
                "opened": f"The total went from {n1} × {s1} = {t1:,} to {n2} × {s2} = {t2:,} thousand hectares. It did not double.", "steady": f"The average went from {s1} to {s2} hectares."}
        if s1 == s2:
            raise Degenerate
        return hug(rng, "Which change does the table show?", say[kind], [(say[k], note[k]) for k in say if k != kind],
                   {"merged": f"The number of farms fell from {n1} to {n2} thousand while the average farm grew from {s1} to {s2} hectares. The land in farms stayed about the same, so fewer and larger farms now work it.",
                    "divided": f"The number of farms rose from {n1} to {n2} thousand while the average farm shrank from {s1} to {s2} hectares. The land in farms stayed about the same, so it was shared out among more owners.",
                    "lost": f"Both the number of farms and their average size fell. The land in farms went from {n1} × {s1} = {t1:,} to {n2} × {s2} = {t2:,} thousand hectares. Growing suburbs are a common reason."}[kind], stim)
    fixed = rng.choice([24000, 36000, 48000, 60000])
    var = rng.choice([150, 200, 250, 300])
    sizes = rng.choice([(60, 600), (80, 800), (120, 1200), (60, 480), (100, 800)])
    c = [fixed / s + var for s in sizes]
    if any(v != int(v) for v in c):
        raise Degenerate
    c = [int(v) for v in c]
    stim = table("Yearly costs of two wheat farms: machines for the whole farm ($) and seed for each hectare ($)", ["Farm", "Hectares", "Machines", "Seed"], [["Small", sizes[0], f"{fixed:,}", var], ["Large", sizes[1], f"{fixed:,}", var]])
    diff = c[0] - c[1]
    return hug(rng, "Count the cost of machines and of seed. How much less does the large farm spend on each hectare than the small farm?", f"${diff:,}",
               [("$0", "Seed costs the same per hectare, but the cost of the machines is spread over more land on the large farm."), (f"${c[1]:,}", "That is the whole cost per hectare on the large farm."), (f"${c[0]:,}", "That is the whole cost per hectare on the small farm."), (f"${fixed // sizes[0]:,}", "That is the cost of the machines per hectare on the small farm."), (f"${fixed // sizes[1]:,}", "That is the cost of the machines per hectare on the large farm.")],
               f"Machines cost ${fixed:,} ÷ {sizes[0]} = ${fixed // sizes[0]:,} per hectare on the small farm and ${fixed:,} ÷ {sizes[1]} = ${fixed // sizes[1]:,} on the large one. Seed adds ${var} to both, so the difference is ${diff:,}. Spreading a fixed cost over more output is an economy of scale, one reason why large farms replace small ones.", stim, rank=False)


CROPS = ["Cocoa", "Coffee", "Copper", "Cotton", "Tea", "Sugar", "Oil", "Bananas"]


@patient
def export_basket(rng, d):
    """Topics 5.9 and 7.5: what it costs a country to live by one export."""
    goods = rng.sample(CROPS, 5)
    share = rng.sample([12, 18, 25, 35, 40, 50, 60, 75, 80], 5)
    fall = [rng.choice([10, 20, 30, 40, 50, 60]) for _ in FIVE]
    if d == "easy":
        stim = table("The main export of five countries and its share of all that the country sells abroad (%)", ["", "Export", "Share"], [[n[-1], g, s] for n, g, s in zip(LANDS, goods, share)])
        k = _clear(share, max, 1.1)
        return hug(rng, "Which country would be hurt most if the price of its main export fell by half?", LANDS[k], _others(LANDS, k, lambda j: f"{goods[j]} brings in {share[j]}% of its export income, less than {share[k]}%."),
                   f"{LANDS[k]} earns {share[k]}% of its export income from {goods[k].lower()}. A country that relies on one or a few raw materials is said to be dependent on commodities.", stim)
    stim = table("The main export of five countries, its share of export income (%), and the fall in its price in one year (%)", ["", "Export", "Share", "Fall"], [[n[-1], g, s, f] for n, g, s, f in zip(LANDS, goods, share, fall)])
    loss = [s * f / 100 for s, f in zip(share, fall)]
    if d == "medium":
        i = rng.randrange(5)
        pc = lambda v: f"{dec(v, 1)}%"
        if share[i] == fall[i]:
            raise Degenerate
        return hug(rng, f"{LANDS[i]} sold as much as in the year before, and its other prices did not change. By what percentage did its export income fall?", pc(loss[i]),
                   [(pc(fall[i]), "That is the fall in one price. The export is only part of the country's sales."), (pc(share[i]), "That is the share of export income that comes from the product."), (pc(share[i] - loss[i]), "That is what the product still brings in, as a share of the old total."), (pc(100 - loss[i]), "That is what is left of the old income."), (pc(loss[i] / 2), "Multiply the share by the fall."), (pc(loss[i] * 2), "Multiply the share by the fall.")],
                   f"The product made up {share[i]}% of export income and lost {fall[i]}% of its value: {share[i]}% × {fall[i]}% = {pc(loss[i])}.", stim)
    k = _clear(loss, max, 1.12)
    if share.index(max(share)) == k or fall[k] == max(fall):
        raise Degenerate
    return hug(rng, "All five sold as much as in the year before, and no other prices changed. Which country lost the largest share of its export income?", LANDS[k],
               _others(LANDS, k, lambda j: f"{share[j]}% × {fall[j]}% = {dec(loss[j], 1)}%, less than {dec(loss[k], 1)}%." + (" It depends most on one export, but that price fell less." if share[j] == max(share) else " Its price fell the most, but the export is a smaller part of its sales." if fall[j] == max(fall) else "")),
               f"The loss is the export's share times the fall in its price. For {LANDS[k]} that is {share[k]}% × {fall[k]}% = {dec(loss[k], 1)}%. Neither column alone gives the answer.", stim)


AREAS = ["Ashland", "Brookside", "Carver", "Dunbar", "Eastgate"]


@patient
def food_access(rng, d):
    """Topic 5.11: where people can reach a store that sells fresh food."""
    poor = [rng.choice([6, 8, 11, 14, 22, 26, 31, 35]) for _ in FIVE]
    miles = [rng.choice([0.3, 0.5, 0.8, 1.4, 1.7, 2.2, 2.6]) for _ in FIVE]
    pop = [rng.randint(3, 12) for _ in FIVE]
    desert = [p >= 20 and m > 1 for p, m in zip(poor, miles)]
    stim = table("Five neighborhoods of a city: poverty rate (%), miles to the nearest supermarket, and residents (thousands)", ["", "Poverty", "Miles", "People"], [[n, p, m, q] for n, p, m, q in zip(AREAS, poor, miles, pop)])
    say = lambda j: (f"Its poverty rate is {poor[j]}%, below 20%." if poor[j] < 20 else f"A supermarket is {miles[j]} miles away, within a mile.") if not desert[j] else ""
    if d == "easy":
        if sum(desert) != 1 or not any(p < 20 and m > 1 for p, m in zip(poor, miles)) or not any(p >= 20 and m <= 1 for p, m in zip(poor, miles)):
            raise Degenerate
        k = desert.index(True)
        return hug(rng, "A city calls a neighborhood a food desert if its poverty rate is at least 20% and the nearest supermarket is more than 1 mile away. Which neighborhood is one?", AREAS[k], _others(AREAS, k, say),
                   f"{AREAS[k]} has a poverty rate of {poor[k]}%, and its nearest supermarket is {miles[k]} miles away. The others miss at least one of the two conditions.", stim)
    if d == "medium":
        if sum(desert) not in (2, 3):
            raise Degenerate
        t = sum(q for q, x in zip(pop, desert) if x)
        only_p, only_m = sum(q for q, p in zip(pop, poor) if p >= 20), sum(q for q, m in zip(pop, miles) if m > 1)
        f = lambda v: f"{v} thousand"
        return hug(rng, "A city calls a neighborhood a food desert if its poverty rate is at least 20% and the nearest supermarket is more than 1 mile away. How many people live in food deserts?", f(t),
                   [(f(only_p), "That counts every poor neighborhood, near a supermarket or not."), (f(only_m), "That counts every neighborhood far from a supermarket, poor or not."), (f(sum(pop)), "That is the whole city."), (f(sum(pop) - t), "Those people live outside the food deserts."), (f(max(q for q, x in zip(pop, desert) if x)), "That is only one of the neighborhoods that count.")],
                   f"Both conditions hold in {' and '.join(n for n, x in zip(AREAS, desert) if x)}: {' + '.join(str(q) for q, x in zip(pop, desert) if x)} = {t} thousand people.", stim, rank=False)
    # one supermarket: where does it end the longest trips for the most people who have least
    car = [rng.choice([4, 6, 9, 28, 35, 44, 52]) for _ in FIVE]
    miles = [rng.choice([0.4, 0.6, 1.5, 1.8, 2.1, 2.9, 3.6]) for _ in FIVE]
    stuck = [i for i in FIVE if car[i] >= 28 and miles[i] >= 1.5]
    if len(stuck) != 1:
        raise Degenerate
    k = stuck[0]
    if miles[k] == max(miles) or car[k] == max(car):
        raise Degenerate
    stim = table("Five neighborhoods: miles to the nearest supermarket, and households that have no car (%)", ["", "Miles", "No car"], [[n, m, c] for n, m, c in zip(AREAS, miles, car)])
    return hug(rng, "None of the neighborhoods has a bus. In which one do residents most likely have the hardest time buying fresh food?", AREAS[k],
               _others(AREAS, k, lambda j: (f"The store is {miles[j]} miles away, but only {car[j]}% of households have no car, so most can drive." if car[j] < 28 else f"Many households have no car, but the store is only {miles[j]} miles away.")),
               f"In {AREAS[k]} the store is {miles[k]} miles away and {car[k]}% of households have no car. Distance alone or car ownership alone would point to another neighborhood. Access depends on both.", stim)


# =================================================================== Unit 6

@patient
def big_cities(rng, d):
    """Topic 6.2: megacities (over 10 million), metacities (over 20 million) and where they grow."""
    kinds = ["core", "core", "semiperiphery", "periphery", "periphery"]
    rng.shuffle(kinds)
    a, b = [], []
    for k in kinds:
        x = {"core": rng.uniform(7, 16), "semiperiphery": rng.uniform(6, 14), "periphery": rng.uniform(3, 9)}[k]
        g = {"core": rng.uniform(1.03, 1.15), "semiperiphery": rng.uniform(1.4, 1.7), "periphery": rng.uniform(2.1, 3.1)}[k]
        a.append(round(x, 1))
        b.append(round(x * g, 1))
    if len(set(a)) < 5 or len(set(b)) < 5 or any(abs(v - 10) < 0.5 or abs(v - 20) < 0.8 for v in a + b):
        raise Degenerate
    stim = table("Five large cities: population (millions) and the part of the world economy to which the country belongs (semi: semiperiphery)", ["City", "2000", "2025", "Country"], [[n, x, y, {"core": "Core", "semiperiphery": "Semi", "periphery": "Periphery"}[k]] for n, x, y, k in zip(CITIES, a, b, kinds)])
    if d == "easy":
        new = [i for i in FIVE if a[i] < 10 < b[i]]
        if len(new) != 1:
            raise Degenerate
        k = new[0]
        return hug(rng, "A megacity has more than 10 million people. Which city became a megacity between 2000 and 2025?", CITIES[k],
                   _others(CITIES, k, lambda j: f"It had {a[j]} million in 2000, so it was a megacity already." if a[j] > 10 else f"It had only {b[j]} million in 2025."), f"{CITIES[k]} grew from {a[k]} to {b[k]} million and passed the 10 million mark.", stim)
    if d == "medium":
        meta = [i for i in FIVE if b[i] > 20]
        if len(meta) != 1:
            raise Degenerate
        k = meta[0]
        return hug(rng, "A city with more than 20 million people is sometimes called a metacity. Which city was a metacity in 2025?", CITIES[k],
                   _others(CITIES, k, lambda j: f"It had {b[j]} million people in 2025" + (", more than 10 million but not more than 20: a megacity." if b[j] > 10 else ", fewer than 10 million.") + (" It was the largest in 2000." if a[j] == max(a) else "")), f"{CITIES[k]} had {b[k]} million people in 2025.", stim)
    p, c, m = ([i for i in FIVE if kinds[i] == k] for k in ("periphery", "core", "semiperiphery"))
    rate = lambda i: round((b[i] / a[i] - 1) * 100)
    top0, top = a.index(max(a)), b.index(max(b))
    mega0, mega = sum(v > 10 for v in a), sum(v > 10 for v in b)
    if not mega0:                                             # nothing to double
        raise Degenerate
    grew = f"{CITIES[p[0]]} grew by {rate(p[0])}% and {CITIES[p[1]]} by {rate(p[1])}%, against {rate(c[0])}% and {rate(c[1])}% for the two cities of the core."
    big = f"{CITIES[top]}, in the {kinds[top]}, was the largest in 2025 with {b[top]} million."
    count = f"{mega0} of the five had more than 10 million people in 2000, and {mega} had in 2025."
    first = f"{CITIES[top0]}, with {a[top0]} million, was the largest in 2000. In 2025 the largest was {CITIES[top]}, with {b[top]} million."
    facts = [("The two cities of the periphery grew by the largest percentages", True, grew), ("The two cities of the core grew by the largest percentages", False, grew),
             ("The largest city in 2025 was in a country of the periphery", kinds[top] == "periphery", big), ("The largest city in 2025 was in a country of the core", kinds[top] == "core", big),
             ("The number of megacities among the five at least doubled", mega >= 2 * mega0 and mega > 0, count), ("The number of megacities among the five stayed the same", mega == mega0, count),
             ("The same city was the largest of the five in both years", top0 == top, first), ("All five cities grew by about the same percentage over the twenty-five years", False, f"The increases run from {min(map(rate, FIVE))}% to {max(map(rate, FIVE))}%.")]
    good = rng.choice([f for f in facts if f[1]])
    bad = [f for f in facts if not f[1] and f[2] != good[2]]
    if len(bad) < 4:
        raise Degenerate
    return hug(rng, "A megacity has more than 10 million people. Which statement does the table support?", good[0], [(f[0], f[2]) for f in rng.sample(bad, 4)],
               good[2] + " In the real world, too, more and more of the megacities are in countries of the periphery and semiperiphery.", stim)


@patient
def housing_density(rng, d):
    """Topic 6.6: homes per hectare, housing types and infill."""
    per = [rng.choice([8, 10, 12, 15]), rng.choice([20, 25, 30]), rng.choice([40, 45, 50]), rng.choice([70, 80, 90]), rng.choice([150, 180, 200])]
    ha = rng.sample([10, 12, 15, 20, 25, 30, 40], 5)
    order = rng.sample(FIVE, 5)
    per, ha = [per[i] for i in order], [ha[i] for i in FIVE]
    homes = [p * h for p, h in zip(per, ha)]
    stim = table("Homes and land in five neighborhoods of a city", ["", "Homes", "Hectares"], [[n, f"{x:,}", h] for n, x, h in zip(AREAS, homes, ha)])
    if d == "easy":
        i = rng.randrange(5)
        return hug(rng, f"What is the housing density of {AREAS[i]}, in homes per hectare?", per[i], [(per[j], f"That is {AREAS[j]}.") for j in FIVE if j != i], f"{homes[i]:,} homes ÷ {ha[i]} hectares = {per[i]}.", stim, rank=False)
    if d == "medium":
        want, k, why = rng.choice([("tall apartment towers", per.index(max(per)), "Towers put many homes on little land, so this must be the neighborhood with the most homes per hectare"), ("single-family houses with yards", per.index(min(per)), "Houses with yards take a great deal of land for each home, so this must be the neighborhood with the fewest homes per hectare")])
        by_homes = homes.index(max(homes) if "towers" in want else min(homes))
        if by_homes == k:
            raise Degenerate
        return hug(rng, f"Which neighborhood is most likely made up of {want}?", AREAS[k], _others(AREAS, k, lambda j: f"It has {per[j]} homes per hectare, and {AREAS[k]} has {per[k]}." + (" The number of homes alone does not tell how close together they stand." if j == by_homes else "")),
                   f"{why}: {AREAS[k]}, with {homes[k]:,} ÷ {ha[k]} = {per[k]}.", stim)
    lo, hi = per.index(sorted(per)[0]), per.index(sorted(per)[rng.choice([2, 3])])
    need = rng.choice([600, 1200, 1800, 2400, 3600])
    x, y = need / per[lo], need / per[hi]
    if x != int(x) or y != int(y):
        raise Degenerate
    f = lambda v: f"{int(v)} hectare{'s' * (int(v) != 1)}"
    return hug(rng, f"The city needs {need:,} new homes on its edge. How much farmland would it save by building them at the density of {AREAS[hi]} instead of the density of {AREAS[lo]}?", f(x - y),
               [(f(x), f"That is the land needed at the density of {AREAS[lo]}. Subtract the land needed at the other."), (f(y), f"That is the land needed at the density of {AREAS[hi]}, not the land saved."), (f(x + y), "Subtract the two areas; do not add them."), (f(per[hi] - per[lo]), "That is the difference between the two densities, not an area of land."), (f((x - y) * 2), "Divide the homes by each density, then subtract.")],
               f"At {per[lo]} homes per hectare the city needs {need:,} ÷ {per[lo]} = {int(x)} hectares; at {per[hi]} it needs {need:,} ÷ {per[hi]} = {int(y)}. The difference is {int(x - y)} hectares. Denser building is one way to slow sprawl.", stim)


CHANGE = {   # rent ($), adults with a college degree (%), people over 65 (%), empty homes (%), people: first and later census
    "gentrified": ((700, 1700), (14, 52), (15, 9), (12, 3), (9.2, 8.1)), "declined": ((900, 780), (24, 15), (13, 15), (5, 21), (12.4, 8.3)),
    "aged": ((800, 960), (21, 23), (12, 31), (5, 6), (7.9, 7.1)), "settled": ((850, 1010), (22, 21), (14, 9), (9, 4), (8.4, 11.9))}
MEANS = {"gentrified": "Wealthier newcomers moved in and rents rose beyond the reach of many old residents", "declined": "Jobs and residents left, and part of the housing stood empty",
         "aged": "Most residents stayed and grew old there, while few young families moved in", "settled": "Many young families moved in and filled the empty homes",
         "cleared": "The city tore down the old housing and turned the area into offices"}


def tract_census(rng, d):
    """Topics 6.9 and 6.10: what census figures show about a neighborhood, and what they cannot show."""
    k = rng.choice(list(CHANGE))
    lab = ["Median rent ($)", "College degree (%)", "Over 65 (%)", "Empty homes (%)", "People (thousands)"]
    rows = []
    for name, (x, y) in zip(lab, CHANGE[k]):
        w = lambda v: round(v * rng.uniform(0.95, 1.05) / 10) * 10 if v > 500 else round(v * rng.uniform(0.95, 1.05), 1) if name.startswith("People") else max(1, v + rng.choice([-1, 0, 1]))
        rows.append([name, w(x), w(y)])
    y1, y2 = rng.choice([("2000", "2020"), ("1990", "2010"), ("2010", "2020")])
    stim = table("One neighborhood in two censuses", ["", str(y1), str(y2)], [[n, f"{a:,}" if a > 500 else a, f"{b:,}" if b > 500 else b] for n, a, b in rows])
    if d == "easy":
        i = rng.randrange(5)
        n, a, b = rows[i]
        up = b > a
        pick = {"Median rent ($)": "median rent", "College degree (%)": "share of adults with a college degree", "Over 65 (%)": "share of people over 65", "Empty homes (%)": "share of homes that stood empty", "People (thousands)": "population"}
        true = lambda r: f"The {pick[r[0]]} {'rose' if r[2] > r[1] else 'fell'}"
        false = lambda r: f"The {pick[r[0]]} {'fell' if r[2] > r[1] else 'rose'}"
        if any(r[1] == r[2] for r in rows):
            raise Degenerate
        return hug(rng, f"Which statement about the neighborhood between {y1} and {y2} is true?", true(rows[i]), [(false(r), f"It went from {r[1]:,} to {r[2]:,}.") for j, r in enumerate(rows) if j != i],
                   f"It went from {a:,} to {b:,}.", stim)
    if d == "medium":
        why = {"gentrified": "Rents and the share of college graduates shot up, and few homes stood empty", "declined": "The population fell by about a third, and empty homes became common", "aged": "The share of people over 65 more than doubled, while rents and schooling changed little", "settled": "The population grew, the share of older people fell, and empty homes filled up"}[k]
        miss = {"gentrified": "Then rents and the share of college graduates would have risen sharply.", "declined": "Then the population would have fallen and the share of empty homes risen.", "aged": "Then the share of people over 65 would have risen sharply.", "settled": "Then the population would have grown and the share of older people fallen.",
                "cleared": "Then hardly any residents would be left to count."}
        return hug(rng, "What do the census figures suggest happened in this neighborhood?", MEANS[k], [(v, miss[j]) for j, v in MEANS.items() if j != k], f"{why}.", stim)
    asks = rng.choice([("How do longtime residents feel about the changes?", "Interviews"), ("Why did some families decide to move away?", "Interviews"), ("What do people like and dislike about living there?", "Interviews"), ("Do neighbors still know and trust one another?", "Interviews")])[0]
    can = [("Did the number of residents rise or fall?", "The last row answers that."), ("Did rents rise faster than the share of college graduates?", "The first two rows answer that."), ("Did a larger share of homes stand empty than before?", "The row on empty homes answers that."), ("Did the share of older residents change?", "The row on people over 65 answers that.")]
    return hug(rng, "A geographer has this table and wants to do interviews in the neighborhood as well. Which question needs the interviews?", asks, can,
               "Census figures are quantitative: they show how many and how much. What people think and why they act as they do is qualitative, and it comes from interviews, field notes and written accounts.", stim)


def _city(kind):
    """A drawing of one model of a city's layout, and its description."""
    if kind == "concentric zone":
        return F.stimulus(F.rings(["Central business district", "Factories and old housing", "Workers' homes", "Middle-class homes", "Commuters' homes"], caption="A model of a city"))
    if kind == "sector":
        return F.stimulus(F.sectors([("Factories along a railroad", 15), ("Workers' homes", 25), ("Middle-class homes", 35), ("High-rent homes along an avenue", 15), ("Workers' homes", 10)], center="CBD", caption="A model of a city", percent=False))
    if kind == "multiple nuclei":
        els = [F.rect(14, 10, 272, 170, stroke="ink", line_width=1.4, fill="surface")]
        spots = [(92, 66, 30, "CBD"), (212, 48, 26, "Mall"), (62, 136, 26, "Port"), (232, 132, 30, "Airport"), (150, 128, 27, "College")]
        for x, y, r, name in spots:
            els.append(F.circle(x, y, r, fill="accent"))
            els.append(F.text(x, y, name, size="s"))
        els.append(F.text(150, 192, "Housing fills the land in between", size="s", weight="normal"))
        return F.stimulus(F.diagram(els, height=204, caption="A model of a city", alt="Five separate circles lie apart from one another on the map of one city: CBD, Mall, Port, Airport and College. A note says that housing fills the land in between."))
    if kind == "Latin American":
        els = [F.circle(150, 104, 94, fill="surface", stroke="ink", line_width=1.2), F.circle(150, 104, 66, stroke="ink", line_width=1.2), F.circle(150, 104, 40, stroke="ink", line_width=1.2),
               F.polygon([(166, 88), (262, 52), (262, 128), (166, 118)], fill="surface"), F.polygon([(166, 88), (262, 52), (262, 128), (166, 118)], fill="teal", stroke="ink", line_width=1),
               F.rect(166, 99, 96, 9, r=0, fill="ink", solid=True), F.circle(270, 103, 17, fill="surface"), F.circle(270, 103, 17, fill="accent", stroke="ink", line_width=1),
               F.circle(150, 104, 18, fill="surface"), F.circle(150, 104, 18, "CBD", fill="accent", size="s"), F.text(236, 82, "Elite", size="s"), F.text(270, 103, "Mall", size="xs"), F.text(150, 72, "Good", size="xs"), F.text(150, 51, "Mixed", size="xs"), F.text(150, 23, "Squatters", size="xs")]
        els += [F.text(150, 212, "A spine of shops leads from the CBD to a mall", size="s", weight="normal")]
        return F.stimulus(F.diagram(els, height=224, caption="A model of a city", alt="A central circle marked CBD has rings around it, marked from the inside out Good, Mixed and Squatters, for the quality of the housing. A strip of shops runs from the center through one side of the rings to a mall at the edge, with a wedge marked Elite along it. A note says that a spine of shops leads from the CBD to a mall."))
    els = [F.circle(150, 104, 72, stroke="ink", line_width=3), F.circle(150, 104, 24, "Old city", fill="accent", size="s"), F.text(150, 62, "Suburbs", size="s", weight="normal"), F.text(150, 148, "Suburbs", size="s", weight="normal")]
    for ang, name in [(20, "Mall"), (92, "Offices"), (160, "Airport"), (232, "Mall"), (308, "Offices")]:
        x, y = 150 + 72 * math.cos(math.radians(ang)), 104 - 72 * math.sin(math.radians(ang))
        els += [F.circle(round(x, 1), round(y, 1), 19, fill="surface"), F.circle(round(x, 1), round(y, 1), 19, fill="teal"), F.text(round(x, 1), round(y, 1), name, size="xs")]
    els += [F.segment((70, 206), (92, 206), stroke="ink", line_width=3), F.text(98, 206, "highway around the city", anchor="start", size="s", weight="normal")]
    return F.stimulus(F.diagram(els, height=220, caption="A model of a city", alt="A small circle marked Old city lies in the middle of a wide ring of suburbs. A highway circles the city, and along it stand five clusters marked Mall, Offices, Airport, Mall and Offices."))


CITY = {   # name; the idea behind it; a limit that no other of the five shares; a city that it fits
    "concentric zone": ("Burgess's concentric zone model", "A city grows outward from one center, and newcomers push each group into the next ring", "It comes from Chicago in the 1920s and takes no account of hills, rivers or rail lines",
                        "On flat land in the 1920s, each wave of newcomers settles by the factories and moves farther out as it earns more"),
    "sector": ("Hoyt's sector model", "Land uses spread outward along rail lines and avenues, so each keeps to its own side of the city", "It is built on rail lines and avenues, which matter less in a city of highways and cars",
               "Factories followed one railroad to the edge of the city, and the rich followed an avenue on the other side of it"),
    "multiple nuclei": ("Harris and Ullman's multiple nuclei model", "Activities gather around several centers, each near what it needs and away from what harms it", "It names the forces that draw activities together but does not predict where each will stand",
                       "A port, a university and an airport have each drawn their own offices and homes, miles apart from one another"),
    "Latin American": ("The Griffin-Ford model of a Latin American city", "A strip of shops and services runs out from the center, with the homes of the rich beside it and the poorest homes at the edge", "It was made for one region and fits poorly where the richest families live at the edge",
                      "The rich live along one grand avenue from the old plaza to a new mall, and the newest and poorest homes are on the outskirts"),
    "galactic": ("The galactic city model", "Highways let offices and stores move to clusters at the edge, tied to the old center by roads", "It assumes that nearly everyone has a car, so it fits poorly where most people ride buses",
                 "Offices and malls have left the old downtown for the exits of a ring highway, and few people work in the center"),
}


def city_model(rng, d):
    """Topic 6.5: five models of a city's layout; the idea behind each and its limits."""
    k = rng.choice(list(CITY))
    stim = _city(k)
    col = {"easy": 0, "medium": 1, "hard": 2}[d]
    look = {"concentric zone": "shows rings around a single center", "sector": "shows wedges running out from the center", "multiple nuclei": "shows several separate centers", "Latin American": "shows a spine with an elite sector, and rings whose housing gets poorer toward the edge", "galactic": "shows clusters along a highway around the old city"}
    prompt = {"easy": "Which model of a city's layout does the drawing show?", "medium": "Which idea does this model express?", "hard": "Which is a limitation of the model shown?"}[d]
    if d == "hard" and rng.random() < 0.5:
        col, prompt = 3, "Which city does the model shown describe best?"
    wrong = [(CITY[j][col], (f"That model {look[j]}." if d == "easy" else f"That is {['', 'the idea', 'a limit', 'a city for'][col]} of another model, which {look[j]}.").replace("a city for of", "a city for")) for j in CITY if j != k]
    return hug(rng, prompt, CITY[k][col], wrong, f"The drawing {look[k]}: {CITY[k][0][0].lower() + CITY[k][0][1:] if CITY[k][0].startswith('The') else CITY[k][0]}." + ("" if d == "easy" else f" {CITY[k][col]}."), stim)


# =================================================================== Unit 7

@patient
def gdp_gni(rng, d):
    """Topic 7.3: gross domestic product and gross national income."""
    gdp = [rng.choice([80, 100, 120, 150, 200, 240, 300, 400]) for _ in FIVE]
    inc = [rng.choice([2, 5, 8, 10, 15]) for _ in FIVE]
    out = [rng.choice([2, 5, 8, 10, 15, 30, 40]) for _ in FIVE]
    gni = [g + i - o for g, i, o in zip(gdp, inc, out)]
    pop = [rng.choice([5, 8, 10, 20, 25, 40]) for _ in FIVE]
    if d != "medium":
        stim = table("Five countries ($ billions): GDP, income that residents earn abroad, and income that foreigners earn in the country", ["", "GDP", "From abroad", "To abroad"], [[n[-1], g, i, o] for n, g, i, o in zip(LANDS, gdp, inc, out)])
    if d == "easy":
        i = rng.randrange(5)
        if inc[i] == out[i]:
            raise Degenerate
        f = lambda v: f"${v} billion"
        return hug(rng, f"Gross national income is GDP plus the income that residents earn abroad, minus the income that foreigners earn in the country. What is the gross national income of {LANDS[i]}?", f(gni[i]),
                   [(f(gdp[i]), "That is GDP, the value of what is produced inside the country."), (f(gdp[i] - inc[i] + out[i]), "Add what comes in from abroad and subtract what goes out."), (f(gdp[i] + inc[i] + out[i]), "Subtract the income that goes to foreigners."), (f(gdp[i] + inc[i]), "Subtract the income that goes to foreigners as well."), (f(gdp[i] - out[i]), "Add the income that comes in from abroad as well.")],
                   f"{gdp[i]} + {inc[i]} − {out[i]} = {gni[i]}.", stim)
    if d == "medium":
        stim = table("Five countries: gross national income ($ billions) and population (millions)", ["", "GNI", "People"], [[n[-1], g, p] for n, g, p in zip(LANDS, gdp, pop)])
        per = [g * 1000 / p for g, p in zip(gdp, pop)]
        k = _clear(per, max, 1.1)
        if gdp[k] == max(gdp):
            raise Degenerate
        return hug(rng, "In which country is gross national income per capita the highest?", LANDS[k], _others(LANDS, k, lambda j: f"${gdp[j]} billion ÷ {pop[j]} million is about ${round(per[j]):,} a person." + (" It has the largest total, but more people share it." if gdp[j] == max(gdp) else "")),
                   f"Divide income by population: ${gdp[k]} billion ÷ {pop[k]} million is about ${round(per[k]):,} a person. A total says how large an economy is; a figure per capita says more about how people live.", stim)
    ratio = [o / g for g, o in zip(gdp, out)]
    k = _clear(ratio, max, 1.4)
    if out[k] <= inc[k] * 2 or ratio[k] < 0.1 or out.count(max(out)) == 1 and out[k] == max(out) and rng.random() < 0.8:
        raise Degenerate
    return hug(rng, "In which country do foreign companies most likely own the largest part of the economy?", LANDS[k], _others(LANDS, k, lambda j: f"Foreigners take ${out[j]} billion out of ${gdp[j]} billion, about {round(ratio[j] * 100)}%." + (" That is the largest sum, but its economy is larger too." if out[j] == max(out) and out[j] > out[k] else "")),
               f"Profits that go to foreign owners are part of the income that foreigners earn in the country. In {LANDS[k]} that is ${out[k]} billion of a GDP of ${gdp[k]} billion, about {round(ratio[k] * 100)}%, the largest share of the five. Its people earn less than its GDP suggests.", stim)


def women_work(rng, d):
    """Topic 7.4: women's work, pay and seats in parliament as an economy grows."""
    y1, y2 = rng.choice([(1980, 2020), (1990, 2020), (1985, 2015)])
    a = [rng.randint(28, 38), rng.randint(52, 58), rng.randint(3, 8)]
    b = [rng.randint(56, 68), rng.randint(74, 82), rng.randint(18, 30)]
    if d != "hard":
        rows = [["Women in paid work (%)", a[0], b[0]], ["Women's pay (% of men's)", a[1], b[1]], ["Seats held by women (%)", a[2], b[2]]]
        stim = table("Women in one country whose income per person tripled", ["", str(y1), str(y2)], rows)
        if d == "easy":
            i = rng.randrange(3)
            gap = b[i] - a[i]
            f = lambda v: f"{v} percentage points"
            return hug(rng, "By how much did " + ["the share of women in paid work", "women's pay, as a percentage of men's pay,", "the share of seats held by women"][i] + f" rise between {y1} and {y2}?", f(gap),
                       [(f(b[i]), f"That is the figure for {y2}, not the change."), (f(a[i]), f"That is the figure for {y1}, not the change."), (f(a[i] + b[i]), "Subtract the first figure from the second.")] + [(f(b[j] - a[j]), "That is another row.") for j in range(3) if j != i], f"{b[i]} − {a[i]} = {gap}.", stim, rank=False)
        case = rng.choice(["pay", "seats", "work"])
        if case == "seats":
            b[2] = a[2] + rng.randint(0, 2)
        if case == "work":
            b[0] = a[0] + rng.randint(1, 3)
        rows = [["Women in paid work (%)", a[0], b[0]], ["Women's pay (% of men's)", a[1], b[1]], ["Seats held by women (%)", a[2], b[2]]]
        stim = table("Women in one country whose income per person tripled", ["", str(y1), str(y2)], rows)
        work, pay, seats = f"Women in paid work went from {a[0]}% to {b[0]}%.", f"Women's pay went from {a[1]}% to {b[1]}% of men's.", f"Women's share of the seats went from {a[2]}% to {b[2]}%."
        say = {"pay": "More women earned wages, though they were still paid less than men", "seats": "Women gained ground at work but hardly any in parliament", "work": "Women's pay and seats rose, but few more of them had paid work"}
        note = {"seats": seats + " That is more than hardly any." if case == "pay" else work + " That is no gain at work.", "work": work + " That is many more." if case != "work" else ""}
        # "More women earned wages, though they were still paid less" is true in all three cases, so it stands only as the right answer
        wrong = [(say[k], note[k]) for k in say if k not in (case, "pay")] + [("Once the country had grown rich, women were paid as much as men", pay), ("Women held half of the seats in parliament by the end", seats), ("Women lost ground to men in both pay and politics", pay + " " + seats)]
        return hug(rng, "Which conclusion about development and gender does the table support?", say[case], wrong[:4],
                   f"{work} {pay} {seats} Economic growth often widens women's choices, but not in every field and not all the way to equality.", stim)
    inc = [48, 41, 14, 9, 4]
    work, seats = [rng.randint(58, 66), rng.randint(20, 27), rng.randint(48, 56), rng.randint(50, 57), rng.randint(60, 70)], [rng.randint(38, 46), rng.randint(2, 6), rng.randint(24, 30), rng.randint(20, 28), rng.randint(16, 24)]
    order = rng.sample(FIVE, 5)
    rows = [[LANDS[p][-1], inc[i] + rng.choice([-1, 0, 1]), work[i], seats[i]] for p, i in enumerate(order)]
    stim = table("Income per person ($ thousands), women in paid work (%) and seats held by women (%) in five countries", ["", "Income", "Work", "Seats"], rows)
    k = order.index(1)
    rich = order.index(0)
    return hug(rng, "Which country best shows that high income alone does not bring equality for women?", LANDS[k],
               _others(LANDS, k, lambda j: "It is rich, and its women do have jobs and seats, so it does not show that." if j == rich else f"Its income is only about ${rows[j][1]} thousand a person, so it cannot show what high income does."),
               f"{LANDS[k]} is one of the two rich countries, yet only {rows[k][2]}% of its women have paid work and women hold only {rows[k][3]}% of the seats, the lowest figures in the table. Laws and customs matter as well as income.", stim)


def comparative_costs(rng, d):
    """Topic 7.6: complementarity and comparative advantage."""
    if d == "easy":
        need, spare = rng.sample(["Wheat", "Copper", "Timber", "Fish", "Cotton", "Coal"], 2)
        rest = [g for g in ["Wheat", "Copper", "Timber", "Fish", "Cotton", "Coal"] if g not in (need, spare)]
        rng.shuffle(rest)
        rows = [[need, spare], [need, rest[0]], [rest[1], spare], [spare, need], [rest[2], rest[3]]]
        order = rng.sample(FIVE, 5)
        names = [f"Country {c}" for c in "BCDEF"]
        shown = [rows[i] for i in order]
        k = order.index(0)
        stim = table("What five countries have to sell and what they need to buy", ["", "Sells", "Needs"], [[n[-1], *r] for n, r in zip(names, shown)])
        return hug(rng, f"Country A has {spare.lower()} to sell and needs {need.lower()}. With which country does it have the best basis for trade?", names[k],
                   _others(names, k, lambda j: f"It sells {shown[j][0].lower()} and needs {shown[j][1].lower()}." + (" That is what Country A itself sells and needs." if shown[j] == [spare, need] else " Only one half of the trade would work." if need == shown[j][0] or spare == shown[j][1] else " Neither fits.")),
                   f"{names[k]} sells {need.lower()}, which Country A needs, and needs {spare.lower()}, which Country A sells. When each side has what the other lacks, geographers speak of complementarity.", stim)
    a1, a2, b1, b2 = rng.choice([(2, 4, 6, 6), (3, 6, 8, 8), (2, 6, 4, 8), (4, 8, 12, 12), (3, 9, 6, 12), (5, 10, 15, 15), (2, 8, 5, 10)])   # hours: A for x, A for y, B for x, B for y
    x, y = rng.choice([("shirts", "radios"), ("rice", "steel"), ("shoes", "engines"), ("tea", "tools")])
    if rng.random() < 0.5:
        x, y, a1, a2, b1, b2 = y, x, a2, a1, b2, b1
    stim = table("Hours of work needed to make one crate", ["", x.capitalize(), y.capitalize()], [["Country A", a1, a2], ["Country B", b1, b2]])
    oa, ob = a1 / a2, b1 / b2                                                  # crates of y given up for one crate of x
    if d == "medium":
        who, h1, h2 = rng.choice([("Country A", a1, a2), ("Country B", b1, b2)])
        cost = h1 / h2
        if cost == int(cost) and cost < 1:
            raise Degenerate
        fr = lambda p, q: dec(p / q, 2)
        lab = lambda v: f"{v} crate{'s' * (str(v) != '1')} of {y}"
        other = (b1, b2) if who == "Country A" else (a1, a2)
        return hug(rng, f"In {who}, how many crates of {y} must be given up to make one more crate of {x}?", lab(fr(h1, h2)),
                   [(lab(fr(h2, h1)), f"That is what a crate of {y} costs, in crates of {x}. Turn the fraction over."), (lab(fr(*other)), "That is the other country."), (lab(h1), f"That is the number of hours a crate of {x} takes."), (lab(h2), f"That is the number of hours a crate of {y} takes."), (lab(abs(h1 - h2)), "Divide the hours; do not subtract them."), (lab(h1 + h2), "Divide the hours; do not add them.")],
                   f"One crate of {x} takes {h1} hours. In that time {who} could make {h1} ÷ {h2} = {fr(h1, h2)} crates of {y}. That is the opportunity cost.", stim)
    good_a = x if oa < ob else y
    good_b = y if good_a == x else x
    right = f"Country A should export {good_a} and Country B {good_b}, since each then gives up less"
    wrong = [(f"Country A should export {good_b} and Country B {good_a}, since each then gives up less", f"In Country A a crate of {x} costs {dec(oa, 2)} crates of {y}, and in Country B {dec(ob, 2)}. Each should make what costs it less."),
             ("Country A should export both goods, since it makes each in fewer hours", "It cannot use the same hours twice. What counts is what must be given up."),
             ("Country B should not trade, since it needs more hours for both goods", "Country B still gives up less than Country A for one of the goods, so both can gain."),
             ("Neither should trade, since the goods take different amounts of work", "Differences in cost are the reason why trade pays.")]
    return hug(rng, "According to the theory of comparative advantage, what should the two countries do?", right, wrong,
               f"A crate of {x} costs Country A {dec(oa, 2)} crates of {y} and Country B {dec(ob, 2)}. Country A gives up less for {good_a} and Country B for {good_b}, even though Country A is faster at both.", stim)


def _far_off(v, f=lambda v: f"{v:,}"):
    """Twice, ten times and a little above the answer, written like the other options; ``by_rank`` would write 2500 beside 1,000."""
    return [(f(v * 2), "That is twice the answer: check each step."), (f(v * 10), "That is ten times too large: check the decimal point."),
            (f(v + 10 ** (len(str(int(v))) - 1)), "Close, but not what the numbers give: work the last step again.")]


def freight_costs(rng, d):
    """Topic 7.2: loading costs, distance and the choice of a way to ship."""
    modes = ["Truck", "Train", "Barge"]
    load = [rng.choice([2, 4, 5]), rng.choice([20, 22, 24, 25]), rng.choice([44, 48, 50, 60])]
    per = [rng.choice([0.25, 0.30]), rng.choice([0.10, 0.12]), rng.choice([0.03, 0.04])]
    stim = table("Cost of moving one ton of goods", ["", "Loading ($)", "Per km ($)"], [[m, l, f"{p:.2f}"] for m, l, p in zip(modes, load, per)])
    cost = lambda i, km: load[i] + per[i] * km
    f = lambda v: f"${dec(v, 2)}" if v < 1000 else f"${v:,.2f}".removesuffix(".00")
    if d == "easy":
        i, km = rng.randrange(3), rng.choice([100, 200, 300, 400, 500])
        return hug(rng, f"What does it cost to load one ton on a {modes[i].lower()} and move it {km} km?", f(cost(i, km)),
                   [(f(per[i] * km), "Add the cost of loading."), (f(load[i]), "That is the cost of loading alone."), (f((load[i] + per[i]) * km), "Loading is paid once, not for every kilometer.")] + [(f(cost(j, km)), f"That is the {modes[j].lower()}.") for j in range(3) if j != i] + _far_off(cost(i, km), f),
                   f"{load[i]} + {km} × {per[i]:.2f} = {f(cost(i, km))[1:]}.", stim)
    if d == "medium":
        k = rng.randrange(3)
        km = {0: rng.choice([30, 50, 60]), 1: rng.choice([200, 250, 280]), 2: rng.choice([900, 1200, 1500, 2000])}[k]
        c = [cost(i, km) for i in range(3)]
        if min(c) != c[k] or sorted(c)[1] < c[k] * 1.12:
            raise Degenerate
        say = {0: "Truck, because loading costs little and the trip is short", 1: "Train, because the trip is too long for a truck and too short for a barge", 2: "Barge, because the low cost per km counts for more on a long trip"}
        wrong = [(v, f"The {modes[j].lower()} costs {f(c[j])} for this trip, more than {f(c[k])}.") for j, v in say.items() if j != k]
        wrong += [(f"{modes[(k + 1) % 3]}, because it is always the cheapest way to move goods", "No way is cheapest at every distance: a low cost per km goes with a high cost of loading."), ("Truck and train together, because two ways are cheaper than one", "Goods that change from one to the other are loaded twice.")]
        return hug(rng, f"Which is the cheapest way to move one ton {km:,} km, and why?", say[k], wrong, f"For {km:,} km a truck costs {f(c[0])}, a train {f(c[1])} and a barge {f(c[2])}.", stim)
    sea, land = rng.choice([1500, 2000, 2500]), rng.choice([200, 300, 400])
    ore = rng.choice([2, 3, 4])
    ship = load[2] + per[2] * sea
    port = ore * ship + cost(1, land)
    city = ore * ship + ore * cost(1, land)
    # the plant at the port avoids moving the waste inland and loading the ore a second time
    stim = table("Cost of moving one ton of goods", ["", "Loading ($)", "Per km ($)"], [["Barge", load[2], f"{per[2]:.2f}"], ["Train", load[1], f"{per[1]:.2f}"]])
    save = city - port
    return hug(rng, f"Ore comes {sea:,} km by barge to a port. The market for the metal is {land} km inland by train. It takes {ore} tons of ore to make 1 ton of metal. For each ton of metal, how much cheaper is it to smelt the ore at the port than at the market?", f(save),
               [(f(cost(1, land)), "That is the cost of one ton on the train. Compare the tons that ride the train in the two cases."), (f(ore * cost(1, land)), "That is the train cost of all the ore. A smelter at the port still has to send the metal by train."), (f(ore * ship), "The barge costs the same in both cases, so it does not count."), (f((ore - 1) * per[1] * land), "Each ton of ore would also have to be loaded on the train."), (f((ore + 1) * cost(1, land)), "Subtract the tons; do not add them.")],
               f"The barge trip is the same either way. Smelted at the port, 1 ton goes inland; smelted at the market, {ore} tons do. The difference is {count_tons(ore - 1)} × {f(cost(1, land))} = {f(save)}. A port where goods change from ship to train is a break-of-bulk point, and it often draws factories for this reason.", stim)


def count_tons(n):
    return f"{n} ton{'s' * (n != 1)}"


@patient
def multiplier_jobs(rng, d):
    """Topic 7.7: a new plant and the jobs it brings with it."""
    m = rng.sample([0.4, 0.5, 0.8, 1.0, 1.2, 1.5, 1.6, 2.0], 5)
    jobs = rng.sample([200, 300, 400, 500, 600, 800, 1000], 5)
    kinds = ["Car plant", "Call center", "Warehouse", "Chip factory", "Cannery"]
    rng.shuffle(kinds)
    total = [round(j * (1 + x)) for j, x in zip(jobs, m)]
    stim = table("Five plans for a town: jobs in the new firm, and other local jobs that each of those jobs brings", ["Plan", "Jobs", "Brings"], [[k, f"{j:,}", x] for k, j, x in zip(kinds, jobs, m)])
    names = [f"The {k.lower()}" for k in kinds]
    i = rng.randrange(5)
    if d == "easy":
        extra = round(jobs[i] * m[i])
        if m[i] == 1.0:
            raise Degenerate
        return hug(rng, f"How many other local jobs would {names[i].lower()} bring to the town, besides its own?", f"{extra:,}",
                   [(f"{total[i]:,}", "That adds the jobs in the firm itself."), (f"{jobs[i]:,}", "Those are the jobs in the firm itself."), (f"{round(jobs[i] * m[i] * 2):,}", "Multiply the firm's jobs by the last column."), (f"{round(jobs[i] * m[i] / 2):,}", "Multiply the firm's jobs by the last column."), (f"{round(jobs[i] / m[i]):,}", "Multiply; do not divide."), *_far_off(extra)],
                   f"{jobs[i]:,} × {m[i]} = {extra:,}. Workers spend their pay in local stores and the firm buys from local suppliers. This is the multiplier effect.", stim)
    if d == "medium":
        k = _clear(total, max, 1.08)
        if jobs[k] == max(jobs) or m[k] == max(m):
            raise Degenerate
        return hug(rng, "Counting its own jobs and the others that it brings, which plan would add the most jobs?", names[k], _others(names, k, lambda j: f"{jobs[j]:,} + {jobs[j]:,} × {m[j]} = {total[j]:,}." + (" It has the most jobs of its own, but brings fewer others." if jobs[j] == max(jobs) else " Each of its jobs brings the most others, but it has fewer jobs." if m[j] == max(m) else "")),
                   f"{jobs[k]:,} + {jobs[k]:,} × {m[k]} = {total[k]:,}, the most of the five.", stim)
    if m[i] == 1.0:
        raise Degenerate
    lost = total[i]
    return hug(rng, f"The town chose {names[i].lower()}. Years later it closes and nothing takes its place. If the multiplier works in reverse, about how many local jobs are lost in all?", f"{lost:,}",
               [(f"{jobs[i]:,}", "Stores and suppliers that lived from the firm lose jobs too."), (f"{round(jobs[i] * m[i]):,}", "Add the jobs in the firm itself."), (f"{round(jobs[i] * abs(1 - m[i])) or 50:,}", "Add the two losses; do not subtract them."), (f"{round(lost * 1.5):,}", "Add the firm's jobs and the others that they brought."), (f"{round(lost / 2):,}", "Add the firm's jobs and the others that they brought."), *_far_off(lost)],
               f"The firm's own {jobs[i]:,} jobs go, and with them the {round(jobs[i] * m[i]):,} jobs that they supported: {lost:,}. The loss of a large plant spreads through a town in the same way as its gain, one reason why deindustrialization hits whole regions.", stim)


# =================================================================== what is asked, and how often

COURSE = {"aphug": [
    ("hug_thinking", gis_overlay, 4),
    ("hug_population", farm_density, 3), ("hug_population", dtm_graph, 4), ("hug_population", death_causes, 4), ("hug_population", pyramid, 5),
    ("hug_migration", distance_moved, 3),
    ("hug_political", sea_zones, 4),
    ("hug_agriculture", rural_map, 5), ("hug_agriculture", farm_size, 3), ("hug_agriculture", export_basket, 3), ("hug_agriculture", food_access, 4),
    ("hug_urban", big_cities, 4), ("hug_urban", housing_density, 3), ("hug_urban", tract_census, 4), ("hug_urban", city_model, 5),
    ("hug_development", gdp_gni, 4), ("hug_development", women_work, 4),
    ("hug_industry", comparative_costs, 4), ("hug_industry", freight_costs, 4), ("hug_industry", multiplier_jobs, 3),
]}


# =================================================================== lesson screens for what the concept tables leave out

SCREENS = {
    "hug_thinking": [
        ("Where the data come from", "Some data are numbers (quantitative), and some are words and pictures (qualitative). For any source, ask who gathered it, how, and what it would miss.",
         ["Census: a count of everyone in a country, often every ten years. People who are hard to reach are missed.",
          "Geographic information system (GIS): lays one map layer over another, such as flood zones over roads.",
          "Remote sensing: pictures and readings from satellites and aircraft. Satellite navigation, such as GPS, only tells you where you are.",
          "Fieldwork: interviews, observation, letters. Best for what people think and why.",
          "Scale of analysis: global, regional, national or local. The same data can show another pattern at another scale."]),
        ("Flat maps, free choices", "A globe cannot be laid flat without stretching, so every projection distorts shape, area, distance or direction. Geographers also disagree about how far nature decides the way people live.",
         ["Mercator: true directions, but lands near the poles look far too large. Gall–Peters: true areas, stretched shapes. Robinson: a compromise.",
          "Reference map: where things are. Thematic map: one subject, such as income.",
          "Environmental determinism: the environment decides. Possibilism: it sets limits, and people choose within them.",
          "Sustainable use: no faster than nature can replace what is taken."]),
    ],
    "hug_population": [
        ("Three densities, two transitions", "Pick the density that answers the question. And learn why death rates fall as well as when they do.",
         ["Arithmetic density: people ÷ all land.", "Physiological density: people ÷ farmland. It shows pressure on the food supply.",
          "Agricultural density: farmers ÷ farmland. A low figure often means that machines do the work.",
          "Demographic transition: death rates fall first, birth rates later. In between, the population grows fast.",
          "Epidemiological transition: infections give way to heart disease and cancer as the main causes of death."]),
        ("Fewer births, longer lives", "Family size depends above all on the choices open to women. As births fall and lives lengthen, a population ages.",
         ["More schooling, paid work, health care and contraception for women: fewer births.",
          "Aging: fewer workers for each retired person, and more demand for pensions and care.",
          "Malthus: people outgrow their food. Neo-Malthusians add water, soil and fuel. Boserup replied that pressure makes people farm more intensively.",
          "Pyramids move: in ten years each ten-year bar climbs one step."]),
    ],
    "hug_migration": [
        ("Ravenstein's patterns", "In the 1880s Ernst Ravenstein looked for patterns in census data. Many still hold, and some have changed.",
         ["Most migrants move a short distance. Those who go far head for large centers of trade and industry.",
          "People often move by steps, and each stream has a smaller counterstream.",
          "In his data women moved more than men over short distances, and men more over long ones. With schooling and paid work, more women now go far.",
          "Intervening opportunity: something good on the way that ends the trip early. Intervening obstacle: a barrier."]),
        ("Who is moving, and by whose choice?", "Ask two things: was there a choice, and was a border crossed?",
         ["Asylum seeker: has asked another country for protection and is waiting for an answer. Refugee: protection is recognized.",
          "Internally displaced person: forced to flee, but still inside the country.",
          "Transnational migrant: keeps up a life in two countries.",
          "Effects at the origin: money comes in, but young workers are gone. At the destination: more workers, new customs."]),
    ],
    "hug_culture": [
        ("Culture in a connected world", "Colonial rule and trade once carried culture by ship. Media and the internet now do it in seconds, which pulls cultures together and sometimes apart.",
         ["Time-space convergence: distance takes less and less time to cross.", "Cultural convergence: habits become more alike, as when small languages give way to large ones.",
          "Cultural divergence: a group uses its own ways, or new media, to stay distinct.", "Placemaking: shaping a public space so that people feel tied to it.",
          "Multiculturalism: several cultures live side by side and keep their traditions. Assimilation: one is absorbed."]),
    ],
    "hug_language_religion": [
        ("Where faiths and languages began", "Religions and language families have hearths. How each spread explains where it is found today.",
         ["South Asia: Hinduism, Buddhism, Sikhism. Southwest Asia: Judaism, Christianity, Islam.",
          "Universalizing (Christianity, Islam, Buddhism, Sikhism): open to all, spread by expansion and relocation.",
          "Ethnic (Hinduism, Judaism): found near the hearth or where followers moved.",
          "Indo-European is the family of English, Spanish, Russian, Persian and Hindi. Matching basic words are the evidence.",
          "Toponyms record who settled a place, long after they have gone."]),
    ],
    "hug_political": [
        ("Drawing the line", "Some labels describe a border's shape and others its history. Making a border takes four steps.",
         ["Geometric: a straight line or an arc. Consequent: drawn to fit a cultural divide.",
          "Define it in words, delimit it on a map, demarcate it with posts or walls, administer it.",
          "At sea: full control to 12 nautical miles, rights to fish and oil to 200. Ships may still pass.",
          "Coasts less than 400 nautical miles apart: the median line, halfway between, is the usual answer.",
          "After each census, voting districts are redrawn. Drawn to favor a party, that is gerrymandering."]),
        ("Between nation and state", "Not every people has a state, and not every region is ruled in the same way.",
         ["Multistate nation: one people, several states, as in Korea.", "Autonomous region: governs many of its own affairs but is not sovereign. Native American reservations are semiautonomous.",
          "Self-determination: the idea that a people may choose its own government.", "Territoriality: the tie of a people to its land, and the effort to control it."]),
    ],
    "hug_governance": [
        ("Coming apart, working together", "The same forces can be read at several scales. Ask who gains power, and who loses it.",
         ["Devolution is more likely with physical barriers, a separate language, or a region much richer or poorer than the rest.",
          "Ethnonationalism unites one group and can divide a state. A failed state no longer controls its land.",
          "The internet helps separatists, democratic movements and governments alike.",
          "States join organizations for trade, defense and shared problems such as pollution, and give up some freedom of action."]),
    ],
    "hug_agriculture": [
        ("How farming spread and changed", "Farming began in several hearths and spread with people. Three revolutions changed how much it yields.",
         ["Hearths: the Fertile Crescent (wheat), the Indus Valley, Southeast Asia, Central America (maize).",
          "Columbian Exchange: maize, potatoes and cassava went east across the Atlantic; wheat, sugar, horses and cattle went west.",
          "Second agricultural revolution: crop rotation, better tools, enclosure. More food, and workers free for factories.",
          "Settlements: clustered, dispersed or linear. Surveys: long lots along a river, a grid (township and range), landmarks (metes and bounds)."]),
        ("The cost of modern farming", "Large farms spread their costs over more output. The price of food leaves some costs out.",
         ["Economies of scale: large farms replace small ones. A commodity chain links farm, factory and store.",
          "One crop everywhere: cheap to grow, easy to lose to one pest or one fall in price.",
          "Irrigation in a dry land without drains: salt builds up in the soil.",
          "Food desert: low incomes and no fresh food nearby. Community-supported agriculture: members pay early and share the risk.",
          "Women do much of the world's farm work, often with less land and credit than men."]),
    ],
    "hug_urban": [
        ("Cities large, powerful and new", "Size is not power, and the edge of a city can work like a center.",
         ["Megacity: over 10 million people. Metacity: over 20 million. Many are in the periphery and semiperiphery.",
          "World city: a center of finance, business and media, whatever its size.",
          "Edge city: offices and stores by a highway. Boomburb: a large, fast-growing city of suburbs. Exurb: scattered homes beyond the suburbs.",
          "Latin American model: a spine of shops with rich homes along it, the poorest at the edge. Galactic model: clusters along a ring highway.",
          "Bid rent: the use that can pay most for a place gets it."]),
        ("City problems, city plans", "Most plans help some people and cost others. Look for both.",
         ["Blockbusting: scaring owners into selling. Redlining: refusing loans to a neighborhood. Both left lasting gaps in wealth.",
          "Squatter settlements grow where housing lags behind. Secure land tenure leads people to build better.",
          "Infill, mixed use, transit-oriented development and growth boundaries fight sprawl. They can raise prices.",
          "Inclusionary zoning keeps some homes affordable. Brownfields are old industrial sites to be cleaned and reused.",
          "Census data show how many and how much. Interviews show what people think."]),
    ],
    "hug_development": [
        ("What the numbers leave out", "Every measure of development hides something. The exam likes to ask what.",
         ["GDP: output inside the country. GNI: income of its people and firms, wherever they earn it.",
          "Per capita figures are averages. They do not show how income is shared.",
          "Informal work is hard to count, so official income can be too low.",
          "Fertility, infant deaths, literacy and access to health care show how people live."]),
        ("Women, loans and limits", "Women's roles change as economies grow, but growth alone does not bring equality.",
         ["More women work for pay, yet on average they earn less and hold fewer top jobs.",
          "Microloans help women start businesses. A loan does not create customers.",
          "The UN's Sustainable Development Goals (2015) join income, health, equality and the environment.",
          "Critics of IMF loans say that the conditions limit a country's choices and hurt the poor."]),
    ],
    "hug_industry": [
        ("From the first mills to containers", "Industry began in Britain, where coal, water power, workers and money came together. It spread to places with similar advantages.",
         ["Farm changes fed the towns and freed workers. New classes of owners and workers took shape.",
          "Factories needed raw materials and markets overseas, which helped to drive colonialism.",
          "Break-of-bulk point: a port or rail yard where goods change from one carrier to another.",
          "Containers cut the cost of loading, so factories can stand far from their markets.",
          "Quinary sector: top decision makers in business, government and research."]),
        ("Trade and the new economy", "Countries trade because each has what others lack or can make at a lower cost.",
         ["Complementarity: one sells what the other needs. Tariff: a tax on imports, good for home producers, bad for buyers.",
          "OPEC: oil exporters. Mercosur: a South American trade bloc. WTO: rules for world trade.",
          "Export-processing zone: parts come in and goods go out without duty. Design stays in the core, sewing moves out.",
          "Post-Fordism: small batches, outside suppliers, just-in-time delivery.",
          "Multiplier effect: each new factory job brings others. A growth pole is a plan built on that."]),
    ],
}
