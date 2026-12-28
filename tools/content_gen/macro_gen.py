"""Concept tables and calculation families for AP Macroeconomics.

The first unit (basic economic concepts) is shared with AP Microeconomics:
micro_gen imports BASICS, BASICS_OVERLAP and ec_advantage from here.
"""
from __future__ import annotations

from fractions import Fraction

from .ap_core import Degenerate, by_rank, dec, retrying, table_of, text
from .econ_graphs import ag_adas, ag_forex, ag_loanable, ag_money, ag_phillips, ag_reserves, mg_ppc, spread, worked
from .teaching_ap import card
from .concept_gen import topic

TAGS = ["macroeconomics"]

BASICS_OVERLAP = ("absolute advantage ~ comparative advantage; comparative advantage ~ specialization, terms of trade; "
                  "opportunity cost ~ scarcity, marginal analysis, comparative advantage; "
                  "production possibilities curve ~ scarcity, opportunity cost; specialization ~ terms of trade; "
                  "law of supply ~ surplus; law of demand ~ shortage")

OVERLAPS = {
    "mac_basics": BASICS_OVERLAP,
    "mac_indicators": ("nominal GDP ~ real GDP, gross domestic product, GDP deflator; real GDP ~ gross domestic product, "
                       "GDP deflator; consumer price index ~ inflation, GDP deflator; inflation ~ GDP deflator; "
                       "labor force ~ unemployment rate; cyclical unemployment ~ business cycle; "
                       "frictional unemployment ~ structural unemployment; "
                       "labor force participation rate ~ labor force, unemployment rate; "
                       "discouraged worker ~ labor force, unemployment rate, cyclical unemployment; "
                       "disinflation ~ inflation, consumer price index"),
    "mac_gdp": ("value added ~ intermediate good; expenditure approach ~ consumption, investment spending, "
                "government purchases; income approach ~ circular flow; transfer payment ~ government purchases; "
                "consumption ~ final good; final good ~ intermediate good"),
    "mac_assets": ("bank assets ~ bank liabilities; national saving ~ private saving, public saving; "
                   "monetary base ~ M2; rate of return ~ opportunity cost of holding money; "
                   "liquidity ~ M2, opportunity cost of holding money; "
                   "financial intermediary ~ bank assets, bank liabilities"),
    "mac_adas": ("cost-push inflation ~ stagflation, short-run aggregate supply; "
                 "demand-pull inflation ~ inflationary gap, aggregate demand; "
                 "recessionary gap ~ long-run self-adjustment, full-employment output; "
                 "inflationary gap ~ long-run self-adjustment, full-employment output; "
                 "long-run aggregate supply ~ full-employment output, long-run self-adjustment; "
                 "sticky wages ~ short-run aggregate supply, long-run self-adjustment; wealth effect ~ aggregate demand; "
                 "interest rate effect ~ aggregate demand, wealth effect, exchange rate effect; "
                 "exchange rate effect ~ aggregate demand, wealth effect"),
    "mac_fiscal": ("fiscal policy ~ expansionary fiscal policy, contractionary fiscal policy, automatic stabilizers; "
                   "marginal propensity to consume ~ marginal propensity to save, spending multiplier, tax multiplier; "
                   "spending multiplier ~ tax multiplier, expansionary fiscal policy; "
                   "budget deficit ~ national debt, crowding out, expansionary fiscal policy; "
                   "policy lag ~ expansionary fiscal policy; tax multiplier ~ expansionary fiscal policy, "
                   "marginal propensity to save"),
    "mac_money": ("M1 ~ demand deposit; fractional reserve banking ~ required reserves, excess reserves, money multiplier; "
                  "required reserves ~ excess reserves; nominal interest rate ~ real interest rate, bond; "
                  "store of value ~ real interest rate; excess reserves ~ money multiplier; "
                  "medium of exchange ~ demand deposit"),
    "mac_monetary": ("open market operations ~ expansionary monetary policy, contractionary monetary policy; "
                     "discount rate ~ federal funds rate, expansionary monetary policy; "
                     "reserve requirement ~ expansionary monetary policy; "
                     "interest on reserves ~ contractionary monetary policy, expansionary monetary policy, federal funds rate; "
                     "federal funds rate ~ expansionary monetary policy, contractionary monetary policy; "
                     "quantity theory of money ~ velocity of money; "
                     "central bank ~ open market operations, discount rate, federal funds rate, interest on reserves, "
                     "reserve requirement, expansionary monetary policy, contractionary monetary policy; "
                     "money demand ~ expansionary monetary policy; "
                     "policy rate ~ federal funds rate, central bank, expansionary monetary policy, contractionary monetary policy, "
                     "interest on reserves; ample reserves ~ interest on reserves, limited reserves, central bank; "
                     "limited reserves ~ open market operations, central bank, expansionary monetary policy, "
                     "contractionary monetary policy"),
    "mac_longrun": ("short-run Phillips curve ~ long-run Phillips curve, expected inflation; "
                    "long-run Phillips curve ~ natural rate of unemployment, expected inflation; "
                    "economic growth ~ productivity, technological progress, physical capital, human capital, "
                    "supply-side policy; productivity ~ physical capital, technological progress, human capital; "
                    "supply-side policy ~ physical capital, technological progress, human capital; "
                    "supply shock ~ technological progress"),
    "mac_trade": ("balance of payments ~ current account, capital and financial account; "
                  "current account ~ trade deficit, net exports; trade deficit ~ net exports; "
                  "capital and financial account ~ capital inflow; "
                  "exchange rate ~ appreciation, depreciation, foreign exchange market; "
                  "capital inflow ~ appreciation; tariff ~ quota; net exports ~ appreciation, depreciation; "
                  "foreign exchange market ~ appreciation, depreciation"),
}


def _t(skill, title, intro, block, extra=()):
    return topic(skill, title, intro, block, prefix="ma_" + skill.split("_", 1)[1][:6], tags=TAGS, extra=extra,
                 overlap=OVERLAPS.get(skill, ""))


def nq(rng, prompt, right, wrong, *, sub, why, tags=(), redo=False):
    """Multiple choice from a right answer and wrong ones; duplicates dropped. With ``redo`` the
    note on an option that by_rank had to add gives the working (econ_graphs.worked)."""
    seen, opts = {right}, []
    for w, note in wrong:
        if w not in seen:
            seen.add(w)
            opts.append((w, note))
    if len(opts) < 3:
        raise Degenerate(prompt, right, wrong)
    picks = by_rank(rng, right, opts)
    return text(rng, prompt, right, worked(picks, why) if redo else picks, sub=sub, why=why, tags=list(tags))


def mq(*args, **kw):
    """nq for the calculations of this course."""
    return nq(*args, redo=True, **kw)


def money(x, places=0):
    """1234.5 -> '$1,234.50' (places=2) or '$1,235' (places=0)."""
    return f"${x:,.{places}f}"


def n(x, places=2):
    s = dec(x, places)
    whole, _, frac = s.partition(".")
    sign = "-" if whole.startswith("-") else ""
    return sign + f"{abs(int(whole)):,}" + ("." + frac if frac else "")


def _frac(x: Fraction) -> str:
    return str(x.numerator) if x.denominator == 1 else dec(float(x), 2)


# --------------------------------------------------------------------------- shared with micro

_PRODUCERS = [("Ana", "Ben"), ("Veria", "Tamber"), ("Dana", "Eli"), ("Calder", "Brenn"), ("Mia", "Noah"),
              ("Norland", "Sudland"), ("Rosa", "Tom"), ("Islandia", "Coastland")]
_COUNTRIES = {"Veria", "Tamber", "Calder", "Brenn", "Norland", "Sudland", "Islandia", "Coastland"}     # invented
_GOODS = [("shirts", "hats"), ("bushels of wheat", "bolts of cloth"), ("pizzas", "cakes"), ("tables", "chairs"),
          ("baskets of fish", "sacks of rice"), ("bicycles", "radios"), ("loaves of bread", "pies")]
# (A's output of good 1, of good 2), (B's output of good 1, of good 2) in one hour or day
_ONE = {"shirts": "shirt", "hats": "hat", "bushels of wheat": "bushel of wheat", "bolts of cloth": "bolt of cloth",
        "pizzas": "pizza", "cakes": "cake", "tables": "table", "chairs": "chair", "baskets of fish": "basket of fish",
        "sacks of rice": "sack of rice", "bicycles": "bicycle", "radios": "radio", "loaves of bread": "loaf of bread",
        "pies": "pie"}
_TIME = {"pizzas": "hour", "loaves of bread": "hour", "tables": "week", "bicycles": "week"}            # else a day: what one person could make


def _qty(x: Fraction, good: str) -> str:
    return f"{_frac(x)} {_ONE[good] if x == 1 else good}"


_OUTPUTS = [((6, 3), (4, 4)), ((8, 2), (6, 3)), ((12, 4), (6, 6)), ((10, 5), (9, 3)), ((9, 3), (8, 4)),
            ((12, 3), (10, 5)), ((6, 6), (10, 2)), ((8, 4), (15, 3)), ((4, 4), (12, 4)), ((6, 2), (5, 5))]


@retrying
def ec_advantage(rng, d, tags=("basics",)):
    """Opportunity cost, comparative advantage and terms of trade from outputs."""
    a, b = rng.choice(_PRODUCERS)
    g1, g2 = rng.choice(_GOODS)
    (a1, a2), (b1, b2) = rng.choice(_OUTPUTS)
    if rng.random() < 0.5:
        a, b, a1, a2, b1, b2 = b, a, b1, b2, a1, a2
    unit = _TIME.get(g1, "day")

    def told(a1, a2, b1, b2):
        who = (lambda x: f"a worker in {x}") if a in _COUNTRIES else (lambda x: x)
        return f"In one {unit}, {who(a)} can produce {a1} {g1} or {a2} {g2}, and {who(b)} can produce {b1} {g1} or {b2} {g2}. "
    setup = told(a1, a2, b1, b2)
    ca, cb = Fraction(a1, a2), Fraction(b1, b2)          # cost of one unit of good 2, in good 1
    one2 = _ONE[g2]
    if d == "easy":
        who, cost, other, out1, out2 = rng.choice([(a, ca, cb, a1, a2), (b, cb, ca, b1, b2)])
        diff = Fraction(out1 - out2 if out1 > out2 else out1 + out2)
        divide = f"Divide the {out1} {g1} given up by the {out2} {g2} gained."
        picks = spread(rng, cost, _qty(cost, g1), [
            (1 / cost, _qty(1 / cost, g1), f"That is the cost of one {_ONE[g1]}, measured in {g2}."),
            (other, _qty(other, g1), "That is the other producer's opportunity cost."),
            (Fraction(out1), _qty(Fraction(out1), g1), f"That is everything given up in the whole {unit}; divide by the {out2} {g2}."),
            (diff, _qty(diff, g1), divide),
            (1 / other, _qty(1 / other, g1), f"That is the other producer's cost of one {_ONE[g1]}, measured in {g2}."),
            (cost / 2, _qty(cost / 2, g1), "That is half the cost. " + divide),
            (cost * 2, _qty(cost * 2, g1), "That is twice the cost. " + divide),
            (cost / 4, _qty(cost / 4, g1), divide),
            (Fraction(out2), _qty(Fraction(out2), g1), f"That is the number of {g2} made, not the {g1} given up for each one.")])
        return text(rng, setup + f"What is {who}'s opportunity cost of producing one {one2}?", _qty(cost, g1), picks,
                    sub="opportunity_cost", tags=list(tags),
                    why=f"Making {out2} {g2} means giving up {out1} {g1}, so one {one2} costs {out1} ÷ {out2} = {_qty(cost, g1)}.")
    if d == "medium":
        t1, t2 = (g.split(" of ")[-1] for g in (g1, g2))     # an advantage is in fish, not in tons of fish
        if rng.random() < 0.15:                             # now and then the two costs are the same
            b1, b2 = rng.choice([(4, 4), (6, 3), (6, 2), (4, 2), (6, 6), (8, 2), (5, 5), (3, 1)])
            ca = cb = Fraction(b1, b2)
            setup = told(2 * b1, 2 * b2, b1, b2)
        say = lambda x, y: f"{x} has the comparative advantage in {t2}, and {y} has it in {t1}"
        none = "Neither has a comparative advantage, so specializing and trading cannot make both of them better off"
        cost = f"One {one2} costs {a} {_qty(ca, g1)} and costs {b} {_qty(cb, g1)}"
        both = lambda x: (f"{x} has the comparative advantage in both {t1} and {t2}", "No producer can have the lower opportunity cost in both goods.")
        if ca == cb:                                        # a makes more of both
            return nq(rng, setup + "Which statement about comparative advantage is correct?", none,
                      [(say(a, b), "The opportunity cost of each good is the same for both producers."),
                       (say(b, a), "The opportunity cost of each good is the same for both producers."),
                       (both(a)[0], f"{a} can make more of both, which is an absolute advantage. {a}'s opportunity costs are no lower."), both(b)],
                      sub="comparative_advantage", tags=tags,
                      why=f"{cost}. The costs are equal, so neither gives up less, and no trade would leave both better off.")
        low, high = (a, b) if ca < cb else (b, a)            # low: comparative advantage in good 2
        return nq(rng, setup + "Which statement about comparative advantage is correct?", say(low, high),
                  [(say(high, low), f"{cost}. The one who gives up less has the comparative advantage."), both(a), both(b),
                   (none, f"{cost}. The costs differ, so each has the lower cost in one good, and both can gain from trade.")],
                  sub="comparative_advantage", tags=tags,
                  why=f"{cost}. {low} gives up less, so {low} has the comparative advantage in {t2}; {high} then has it in {t1}.")
    low, high = (a, b) if ca < cb else (b, a)            # low: comparative advantage in good 2
    lo, hi = min(ca, cb), max(ca, cb)
    mid = (lo + hi) / 2
    offer = lambda x: f"1 {one2} for {_qty(x, g1)}"
    over = f"That price is above both opportunity costs, so the buyer of {g2} would do better alone."
    under = f"That price is below both opportunity costs, so the seller of {g2} would do better alone."
    picks = spread(rng, mid, offer(mid), [(x, offer(x), over if x > hi else under) for x in
                                          (hi + (hi - lo) / 2, lo / 2, 2 * hi - lo, lo / 4, 2 * hi, lo * 3 / 4, hi + 1, lo * 9 / 10)])
    return text(rng, setup + "If they specialize and trade, which terms of trade would benefit both?", offer(mid), picks,
              sub="terms_of_trade", tags=list(tags),
              why=f"One {one2} costs {low} {_qty(lo, g1)} and costs {high} {_qty(hi, g1)}. Both gain only at a price between "
                  f"{_frac(lo)} and {_qty(hi, g1)} per {one2}.")


BASICS = """
scarcity | the condition in which wants exceed the resources available to satisfy them | A city has enough land for a park or a hospital, but not both. | Even a billionaire has only 24 hours in a day and must choose how to use them. | concepts
opportunity cost | the value of the next-best alternative given up when a choice is made | By going to college for four years, Maya gives up the wages she could have earned. | A farmer who plants corn gives up the soybeans the field could have grown. | concepts
marginal analysis | the comparison of the additional benefit of an action with its additional cost | A bakery decides whether to stay open one more hour by comparing the extra sales with the extra wages. | A student weighs the gain from one more hour of study against an hour of lost sleep. | concepts
production possibilities curve | a graph of the combinations of two goods an economy can produce when its resources are fully and efficiently used | A diagram shows that a country can make 100 tractors and no wheat, 60 tractors and 50 tons of wheat, and so on. | A point inside a boundary on a graph represents an economy with idle factories and unemployed workers. | concepts
absolute advantage | the ability to produce more of a good than another producer using the same resources | With the same number of workers, Brazil grows more coffee than Canada. | Ann can wash 10 cars an hour; Bob can wash 5. | trade
comparative advantage | the ability to produce a good at a lower opportunity cost than another producer | A surgeon who types faster than her assistant still hires the assistant, because her time is worth more in surgery. | Portugal gives up less cloth to make a barrel of wine than England does. | trade
specialization | the concentration of a producer's effort on a limited range of goods | A region stops growing its own wheat and devotes all its land to grapes. | One worker in a salon only cuts hair while another only does coloring. | trade
terms of trade | the rate at which one good is exchanged for another between trading partners | Two countries agree that one barrel of oil will exchange for three bushels of wheat. | Negotiators settle on how many computers one country will give for each ton of beef. | trade
law of demand | the principle that, other things equal, a higher price reduces the quantity buyers want | A theater sells fewer tickets when it raises the price from $10 to $14. | When coffee goes on sale, shoppers buy more of it. | markets
law of supply | the principle that, other things equal, a higher price increases the quantity sellers offer | Farmers plant more acres of wheat when its price rises. | When the pay for weekend shifts goes up, more workers volunteer for them. | markets
shortage | a situation in which the quantity demanded exceeds the quantity supplied at the current price | Concert tickets priced at $20 sell out in minutes while thousands of fans are turned away. | With rent capped below the market level, apartment seekers outnumber vacancies. | markets
surplus | a situation in which the quantity supplied exceeds the quantity demanded at the current price | Unsold winter coats pile up in a store that priced them too high. | Farmers bring more milk to market than buyers will take at the government's support price. | markets
"""

BASICS_INTRO = ("Economics starts from scarcity: there is never enough of everything, so every choice has a cost. These "
                "ideas, and the logic of trade and of supply and demand, are used in every later unit.")


# --------------------------------------------------------------------------- calculations

@retrying
def ma_gdp(rng, d):
    """GDP from its components; real GDP and the deflator; real growth."""
    if d == "easy":
        c, i, g = rng.choice([600, 700, 800, 900, 1200]), rng.choice([150, 200, 250, 300]), rng.choice([200, 250, 300, 400])
        x, m = rng.choice([100, 150, 200]), rng.choice([120, 180, 250, 300])
        gdp = c + i + g + x - m
        return mq(rng, f"In a country, consumption is ${c} billion, investment is ${i} billion, government purchases are "
                       f"${g} billion, exports are ${x} billion and imports are ${m} billion. What is its GDP?",
                  f"${gdp:,} billion",
                  [(f"${c + i + g + x + m:,} billion", "Imports are subtracted, not added."),
                   (f"${c + i + g:,} billion", "Add net exports: exports minus imports."),
                   (f"${c + i + g + x:,} billion", "Subtract imports as well."),
                   (f"${c + i + g - x + m:,} billion", "Net exports are exports minus imports, not the reverse."),
                   (f"${c + i + g - m:,} billion", "That leaves out exports, which are made in the country and count."),
                   (f"${c + g + x - m:,} billion", "That leaves out investment, which is spending on final goods too."),
                   (f"${c + i + g + m:,} billion", "Exports are added and imports subtracted, not the other way round."),
                   (f"${c + i + x - m:,} billion", "That leaves out what the government buys.")],
                  sub="gdp", tags=["gdp"], why=f"GDP = C + I + G + (X − M) = {c} + {i} + {g} + ({x} − {m}) = ${gdp:,} billion.")
    if d == "medium":
        real, defl = rng.choice([200, 400, 500, 800, 1000]), rng.choice([105, 110, 120, 125, 150])
        nom = real * defl / 100
        if rng.random() < 0.5:
            return mq(rng, f"A country's nominal GDP is ${n(nom)} billion and its GDP deflator is {defl}. What is its real GDP?",
                      f"${n(real)} billion",
                      [(f"${n(nom * defl / 100)} billion", "Divide nominal GDP by the deflator; do not multiply."),
                       (f"${n(nom)} billion", "That is nominal GDP. Take out the rise in prices."),
                       (f"${n(nom * (200 - defl) / 100)} billion", f"That takes {defl - 100}% off nominal GDP. Prices rose {defl - 100}% from the smaller base-year amount, so divide by {defl / 100:g} instead."),
                       (f"${n(nom - real)} billion", "That is the part of nominal GDP that comes from higher prices."),
                       (f"${n(nom - (defl - 100))} billion", "The deflator counts index points, not billions of dollars: divide, do not subtract."),
                       (f"${n(nom + defl - 100)} billion", "The deflator counts index points, not billions of dollars: divide, do not add."),
                       (f"${n(nom / defl)} billion", "Multiply by 100 after dividing by the deflator.")],
                      sub="real_gdp", tags=["real_gdp"], why=f"Real GDP = nominal ÷ deflator × 100 = {n(nom)} ÷ {defl} × 100 = ${n(real)} billion.")
        return mq(rng, f"A country's nominal GDP is ${n(nom)} billion and its real GDP is ${n(real)} billion. What is its GDP deflator?",
                  f"{defl}",
                  [(f"{n(real / nom * 100, 1)}", "Divide nominal GDP by real GDP, not the reverse."),
                   (f"{n(100 + nom - real)}", "That adds the difference in dollars to 100. The deflator is a ratio times 100."),
                   (f"{defl - 100}", "That is the percent by which prices have risen since the base year, not the index."),
                   (f"{n(nom - real)}", "The deflator is a ratio times 100, not a difference in dollars."),
                   (f"{n(nom)}", "That is nominal GDP in billions of dollars. Divide it by real GDP."),
                   (f"{n(defl / 100, 2)}", "Multiply the ratio by 100."),
                   (f"{n(real)}", "That is real GDP in billions of dollars. Divide nominal GDP by it.")],
                  sub="real_gdp", tags=["deflator"], why=f"Deflator = nominal ÷ real × 100 = {n(nom)} ÷ {n(real)} × 100 = {defl}.")
    real1, g, defl2 = rng.choice([200, 400, 500, 800]), rng.choice([2, 3, 4, 5, 6, 8, 10]), rng.choice([105, 110, 120, 125])
    real2 = real1 * (100 + g) / 100
    nom2 = real2 * defl2 / 100
    nomg = (nom2 - real1) / real1 * 100
    rise = n(real2 - real1)
    return mq(rng, f"In the base year a country's nominal GDP was ${real1} billion. The next year its nominal GDP was "
                   f"${n(nom2)} billion and its GDP deflator was {defl2}. By what percent did real GDP grow?", f"{g}%",
              [(f"{n(nomg, 1)}%", "That is the growth of nominal GDP; remove the effect of higher prices first."),
               (f"{defl2 - 100}%", "That is the rise in the price level, not in output."),
               (f"{n(nomg / (defl2 - 100), 1)}%", "That divides the growth of nominal GDP by the rise in prices. Turn nominal GDP into real GDP first."),
               (f"{n(g / (100 + g) * 100, 1)}%", "That divides by this year's real GDP. Growth is measured from the year before."),
               (f"{n(nomg + defl2 - 100, 1)}%", "Price increases are removed from nominal growth, not added to it."),
               (f"{rise}%", f"Real GDP rose by ${rise} billion. Divide that by ${real1} billion to get a percent."),
               (f"{n(g / 2, 1)}%", f"Real GDP rose by ${rise} billion, which is a larger share of ${real1} billion than that.")],
              sub="real_gdp", tags=["real_growth"],
              why=f"Real GDP in the second year = {n(nom2)} ÷ {defl2} × 100 = ${n(real2)} billion. In the base year real and "
                  f"nominal GDP are equal, ${real1} billion. Growth = ({n(real2)} − {real1}) ÷ {real1} = {g}%.")


@retrying
def ma_labor(rng, d):
    """Unemployment rate and labor force participation."""
    e, u = rng.choice([(180, 20), (190, 10), (144, 6), (92, 8), (285, 15), (470, 30), (376, 24), (114, 6)])
    out = rng.choice([x for x in (50, 100, 200, 300) if (e + u) * 100 % (e + u + x) == 0] or [e + u])
    lf = e + u
    setup = (f"A country has {e} million people employed, {u} million unemployed and looking for work, and {out} million "
             f"adults who are neither working nor looking. ")
    rate = u / lf * 100
    if d == "easy":
        return mq(rng, setup + "What is the unemployment rate?", f"{n(rate, 1)}%",
                  [(f"{n(u / (lf + out) * 100, 1)}%", "Divide by the labor force, not the whole adult population."),
                   (f"{n(u / e * 100, 1)}%", "Divide by the labor force (employed plus unemployed), not by the employed alone."),
                   (f"{n((u + out) / (lf + out) * 100, 1)}%", "People who are not looking for work are not counted as unemployed."),
                   (f"{n(u / (e + out) * 100, 1)}%", "The labor force is the employed plus the unemployed. People who are not looking are left out."),
                   (f"{n(100 - rate, 1)}%", "That is the share of the labor force that is employed."),
                   (f"{u}%", "That is the number of unemployed in millions. Divide it by the labor force.")],
                  sub="unemployment", tags=["unemployment_rate"],
                  why=f"Labor force = {e} + {u} = {lf} million. Unemployment rate = {u} ÷ {lf} = {n(rate, 1)}%.")
    if d == "medium":
        part = lf / (lf + out) * 100
        return mq(rng, setup + "What is the labor force participation rate?", f"{n(part, 1)}%",
                  [(f"{n(e / (lf + out) * 100, 1)}%", "The labor force includes the unemployed who are looking for work."),
                   (f"{n(e / lf * 100, 1)}%", "That is the share of the labor force that has a job."),
                   (f"{n(lf / (e + out) * 100, 1)}%", "The adult population includes the unemployed as well."),
                   (f"{n(out / (lf + out) * 100, 1)}%", "That is the share of adults outside the labor force."),
                   (f"{n((e + out) / (lf + out) * 100, 1)}%", "Add the employed and the unemployed, not the employed and those who are not looking."),
                   (f"{n(rate, 1)}%", "That is the unemployment rate."),
                   (f"{n(u / (lf + out) * 100, 1)}%", "That counts only the unemployed. The employed are in the labor force too.")],
                  sub="unemployment", tags=["participation"],
                  why=f"Labor force = {lf} million; adult population = {lf + out} million. Participation = {lf} ÷ {lf + out} = {n(part, 1)}%.")

    def say(to):
        old, new = n(rate, 1), n(to, 1)
        if old == new:
            raise Degenerate("the change does not show at one decimal place")
        return f"It {'rises' if to > rate else 'falls'} from {old}% to about {new}%"
    if rng.random() < 0.5:
        quit_ = rng.choice([x for x in (2, 3, 4, 5, 6, 10) if x < u])
        new = (u - quit_) / (lf - quit_) * 100
        return nq(rng, setup + f"If {quit_} million of the unemployed give up looking for work, what happens to the unemployment rate?",
                  say(new),
                  [(f"It stays at {n(rate, 1)}%, because no one found a job", "People who stop looking leave the labor force and are no longer counted as unemployed."),
                   (say((u + quit_) / lf * 100), "Discouraged workers are removed from the count of the unemployed, not added to it."),
                   (say((u - quit_) / (lf + out) * 100), "Divide by the labor force, not the adult population."),
                   (say(u / (lf - quit_) * 100), "They leave the unemployed as well as the labor force, so both numbers fall.")],
                  sub="unemployment", tags=["discouraged_workers"],
                  why=f"Unemployed = {u} − {quit_} = {u - quit_} million; labor force = {lf} − {quit_} = {lf - quit_} million. "
                      f"Rate = {u - quit_} ÷ {lf - quit_} = {n(new, 1)}%, although no one found work.")
    back = rng.choice([x for x in (2, 3, 4, 5, 6, 10) if x < u and x * 5 <= out])
    new = (u + back) / (lf + back) * 100
    return nq(rng, setup + f"If {back} million of the adults who were not looking begin to look for work, and none of them has found "
                           "any yet, what happens to the unemployment rate?", say(new),
              [(f"It stays at {n(rate, 1)}%, because no one lost a job", "People who begin to look are counted as unemployed until they find work."),
               (say(u / (lf + back) * 100), "They join the unemployed as well as the labor force, so both numbers rise."),
               (say((u - back) / (lf - back) * 100), "That is what would happen if they had stopped looking."),
               (say((u + back) / e * 100), "Divide by the labor force, not by the employed alone.")],
              sub="unemployment", tags=["discouraged_workers"],
              why=f"Unemployed = {u} + {back} = {u + back} million; labor force = {lf} + {back} = {lf + back} million. "
                  f"Rate = {u + back} ÷ {lf + back} = {n(new, 1)}%, although no one lost a job.")


@retrying
def ma_prices(rng, d):
    """CPI, the inflation rate and real wages."""
    if d == "easy":
        base, now = rng.choice([(b, b * (100 + p) // 100) for b in (160, 200, 250, 300, 400, 500, 800)
                                for p in (5, 10, 15, 20, 25, 30) if b * p % 100 == 0])
        cpi = now / base * 100
        return mq(rng, f"A market basket cost ${base} in the base year and costs ${now} this year. What is this year's "
                       f"consumer price index?", f"{n(cpi, 1)}",
                  [(f"{n(base / now * 100, 1)}", "Divide this year's cost by the base-year cost, not the reverse."),
                   (f"{100 + now - base}", "That adds the rise in dollars to 100. The index is a ratio times 100."),
                   (f"{n(cpi - 100, 1)}", "That is the percent rise in prices; the index itself is 100 plus that."),
                   (f"{now}", "That is the cost of the basket in dollars. Divide it by the base-year cost."),
                   (f"{now - base}", "The index is a ratio times 100, not a difference in dollars."),
                   (f"{base}", "That is the base-year cost in dollars. In the base year the index is 100."),
                   (f"{n(now / base, 2)}", "Multiply the ratio by 100.")],
                  sub="price_indices", tags=["cpi"], why=f"CPI = {now} ÷ {base} × 100 = {n(cpi, 1)}.")
    if d == "medium":
        c1, c2 = rng.choice([(c, c * (100 + p) // 100) for c in (110, 120, 125, 150, 160, 180, 200, 250)
                             for p in (2, 4, 5, 6, 8, 10) if c * p % 100 == 0])
        infl = (c2 - c1) / c1 * 100
        return mq(rng, f"The consumer price index was {c1} last year and is {c2} this year. What was the rate of inflation?",
                  f"{n(infl, 1)}%",
                  [(f"{c2 - c1}%", "Divide the change in the index by last year's index."),
                   (f"{n((c2 - c1) / c2 * 100, 1)}%", "Divide by last year's index, not this year's."),
                   (f"{c2 - 100}%", "That is the rise since the base year, not since last year."),
                   (f"{n(infl / 100, 2)}%", "That is the change as a decimal. Multiply by 100 to get a percent."),
                   (f"{c1 - 100}%", "That is the rise from the base year to last year."),
                   (f"{n(c2 / c1 * 100, 1)}%", "That is this year's index as a percent of last year's; subtract 100.")],
                  sub="price_indices", tags=["inflation_rate"], why=f"({c2} − {c1}) ÷ {c1} = {n(infl / 100, 3)}, or {n(infl, 1)}%.")
    wage, cpi = rng.choice([(w, c) for w in (33000, 36000, 39000, 44000, 45000, 48000, 52000, 60000, 66000, 75000, 78000, 90000)
                            for c in (110, 120, 125, 130, 150) if w * 100 % c == 0])
    real = wage * 100 / cpi
    return mq(rng, f"A worker earns ${wage:,} this year, when the consumer price index is {cpi} (base year = 100). What is "
                   f"the worker's income measured in base-year dollars?", f"${n(real)}",
              [(f"${n(wage * cpi / 100)}", "Divide by the index over 100; multiplying moves in the wrong direction."),
               (f"${n(wage - wage * (cpi - 100) / 100)}", "Divide by the price index; subtracting the percent rise overstates the loss."),
               (f"${wage:,}", "That is nominal income, in this year's dollars."),
               (f"${n(wage - real)}", "That is the part of this year's income that makes up for higher prices, not the income that is left."),
               (f"${n(wage + (cpi - 100) * 100)}", "Divide nominal income by the index over 100. Points of the index are not hundreds of dollars."),
               (f"${n(wage / cpi)}", "Multiply by 100 after dividing by the index.")],
              sub="price_indices", tags=["real_income"], why=f"Real income = nominal ÷ CPI × 100 = {wage:,} ÷ {cpi} × 100 = ${n(real)}.")


@retrying
def ma_multiplier(rng, d):
    """Spending and tax multipliers."""
    mpc = rng.choice([0.6, 0.75, 0.8, 0.9, 0.95])
    mult = 1 / (1 - mpc)
    taxm = mpc / (1 - mpc)
    both = "That adds the spending multiplier and the tax multiplier together. Use only the one the question asks about."
    if d == "easy":
        pick = rng.random()
        mps = round(1 - mpc, 2)
        if pick < 0.33:
            return mq(rng, f"If the marginal propensity to consume is {dec(mpc)}, what is the size of the tax multiplier?", f"{n(taxm, 1)}",
                      [(f"{n(mult, 1)}", "That is the spending multiplier; the tax multiplier is MPC ÷ (1 − MPC)."),
                       (f"{n(1 / mpc, 2)}", "Divide the MPC by the marginal propensity to save."),
                       (f"{dec(mpc)}", "That is the marginal propensity to consume itself."),
                       (f"{n(taxm + 2, 1)}", "The tax multiplier is one less than the spending multiplier, not one more."),
                       (f"{dec(mps)}", "That is the marginal propensity to save. Divide the MPC by it."),
                       (f"{n(mult + taxm, 1)}", both)],
                      sub="multipliers", tags=["tax_multiplier"], why=f"{dec(mpc)} ÷ (1 − {dec(mpc)}) = {dec(mpc)} ÷ {dec(1 - mpc)} = {n(taxm, 1)}.")
        if pick < 0.66:
            return mq(rng, f"If the marginal propensity to consume is {dec(mpc)}, what is the spending multiplier?", f"{n(mult, 1)}",
                      [(f"{n(1 / mpc, 2)}", "Divide 1 by the marginal propensity to save, not by the MPC."),
                       (f"{n(mult + 1, 1)}", "The spending multiplier is one more than the tax multiplier, not two more."),
                       (f"{n(taxm, 1)}", "That is the size of the tax multiplier."),
                       (f"{n(mult + taxm, 1)}", both),
                       (f"{n(1 - mpc, 2)}", "That is the marginal propensity to save; take its reciprocal."),
                       (f"{dec(mpc)}", "That is the marginal propensity to consume, not the multiplier.")],
                      sub="multipliers", tags=["spending_multiplier"], why=f"1 ÷ (1 − {dec(mpc)}) = 1 ÷ {dec(1 - mpc)} = {n(mult, 1)}.")
        return mq(rng, f"Households save {dec(mps * 100, 0)} cents of each additional dollar of income. What is the spending multiplier?",
                  f"{n(mult, 1)}",
                  [(f"{n(1 / mpc, 2)}", "Divide 1 by the share saved, not by the share spent."),
                   (f"{n(mult + 1, 1)}", "The spending multiplier is one more than the tax multiplier, not two more."),
                   (f"{n(taxm, 1)}", "That is the size of the tax multiplier."),
                   (f"{n(mult + taxm, 1)}", both),
                   (f"{dec(mps)}", "That is the marginal propensity to save; take its reciprocal."),
                   (f"{dec(mpc)}", "That is the marginal propensity to consume, not the multiplier.")],
                  sub="multipliers", tags=["spending_multiplier"], why=f"MPS = {dec(mps)}, so the multiplier is 1 ÷ {dec(mps)} = {n(mult, 1)}.")
    amt = rng.choice([10, 20, 40, 50, 100])
    if d == "medium":
        if rng.random() < 0.5:
            return mq(rng, f"The marginal propensity to consume is {dec(mpc)}. If government purchases rise by ${amt} billion, "
                           f"what is the largest possible increase in real GDP?", f"${n(amt * mult)} billion",
                      [(f"${n(amt * taxm)} billion", "That uses the tax multiplier; purchases use 1 ÷ (1 − MPC)."),
                       (f"${n(amt * (mult + taxm))} billion", "That adds the effect of a tax cut of the same size, and taxes have not changed."),
                       (f"${amt} billion", "The initial spending is re-spent in later rounds."),
                       (f"${n(amt * (mult + 1))} billion", "The multiplier already counts the first round of spending. Do not add it again."),
                       (f"${n(amt * mpc)} billion", "That is only the second round of spending."),
                       (f"${n(amt / mpc, 1)} billion", "Divide by the marginal propensity to save, not by the MPC.")],
                      sub="multipliers", tags=["spending_multiplier"],
                      why=f"Multiplier = 1 ÷ (1 − {dec(mpc)}) = {n(mult, 1)}. {amt} × {n(mult, 1)} = ${n(amt * mult)} billion.")
        return mq(rng, f"The marginal propensity to consume is {dec(mpc)}. If taxes are cut by ${amt} billion, what is the "
                       f"largest possible increase in real GDP?", f"${n(amt * taxm)} billion",
                  [(f"${n(amt * mult)} billion", "That uses the spending multiplier; part of a tax cut is saved, not spent."),
                   (f"${amt} billion", "The spending that the tax cut sets off is re-spent in later rounds."),
                   (f"${n(amt * mpc)} billion", "That is only the first round of new spending."),
                   (f"${n(amt * (mult + 1))} billion", "The tax multiplier is one less than the spending multiplier, not one more."),
                   (f"${n(amt * (mult + taxm))} billion", "That adds the effect of a rise in purchases of the same size, and purchases have not changed."),
                   (f"${n(amt * (1 - mpc))} billion", "That is the part of the tax cut that households save.")],
                  sub="multipliers", tags=["tax_multiplier"],
                  why=f"Tax multiplier = {dec(mpc)} ÷ (1 − {dec(mpc)}) = {n(taxm, 1)}. {amt} × {n(taxm, 1)} = ${n(amt * taxm)} billion.")
    gap = rng.choice([100, 200, 300, 400, 600])
    kind = rng.choice(["spend", "tax", "balanced"])
    if kind != "balanced" and abs(round(gap / (mult if kind == "spend" else taxm), 1) - gap / (mult if kind == "spend" else taxm)) > 1e-6:
        raise Degenerate("the answer has no exact value to one decimal place")
    added = f"${n(gap / (mult + taxm), 1)} billion"
    if kind == "spend":
        return mq(rng, f"An economy is ${gap} billion below full-employment output, and the marginal propensity to consume "
                       f"is {dec(mpc)}. What is the smallest increase in government purchases that could close the gap?", f"${n(gap / mult, 1)} billion",
                  [(f"${n(gap / taxm, 1)} billion", "That is the tax cut needed; purchases have a larger multiplier."),
                   (added, both),
                   (f"${gap} billion", "The multiplier means less than the full gap needs to be spent."),
                   (f"${n(gap / (mult + 1), 1)} billion", f"That divides by {n(mult + 1, 1)}. The multiplier is {n(mult, 1)}, and it already counts the first round."),
                   (f"${n(gap * mpc, 1)} billion", "That multiplies the gap by the MPC. Divide it by the multiplier.")],
                  sub="multipliers", tags=["gap"],
                  why=f"Multiplier = {n(mult, 1)}. Needed spending = {gap} ÷ {n(mult, 1)} = ${n(gap / mult, 1)} billion.")
    if kind == "tax":
        return mq(rng, f"An economy is ${gap} billion below full-employment output, and the marginal propensity to consume "
                       f"is {dec(mpc)}. What is the smallest tax cut that could close the gap?", f"${n(gap / taxm, 1)} billion",
                  [(f"${n(gap / mult, 1)} billion", "That is the increase in purchases needed; a tax cut must be larger, since part of it is saved."),
                   (f"${gap} billion", "The multiplier means less than the full gap is needed."),
                   (f"${n(gap * mpc, 1)} billion", "That multiplies the gap by the MPC. Divide it by the tax multiplier."),
                   (added, both),
                   (f"${n(gap / (mult + 1), 1)} billion", "The tax multiplier is one less than the spending multiplier, not one more.")],
                  sub="multipliers", tags=["gap"],
                  why=f"Tax multiplier = {n(taxm, 1)}. Needed tax cut = {gap} ÷ {n(taxm, 1)} = ${n(gap / taxm, 1)} billion.")
    return nq(rng, f"The marginal propensity to consume is {dec(mpc)}. The government raises its purchases by ${amt} billion "
                   f"and raises taxes by ${amt} billion to pay for them. What is the largest possible change in real GDP?",
              f"an increase of ${amt} billion",
              [("no change, because the two cancel", "Purchases have a larger multiplier than taxes, so the effects do not cancel."),
               (f"an increase of ${n(amt * mult)} billion", "Subtract the effect of the tax increase."),
               (f"a decrease of ${n(amt * taxm)} billion", "The rise in purchases more than offsets the tax increase."),
               (f"an increase of ${n(amt * (mult + taxm))} billion", "The tax increase reduces spending; subtract its effect.")],
              sub="multipliers", tags=["balanced_budget"],
              why=f"Purchases raise GDP by {amt} × {n(mult, 1)} = {n(amt * mult)}; the tax increase lowers it by {amt} × {n(taxm, 1)} = "
                  f"{n(amt * taxm)}. Net change = +${amt} billion.")


@retrying
def ma_banking(rng, d):
    """Reserves, loans and the money multiplier."""
    rr = rng.choice([0.02, 0.04, 0.05, 0.08, 0.1, 0.2, 0.25])
    mult = 1 / rr
    pct = dec(rr * 100, 0)
    if d == "easy":
        return mq(rng, f"The reserve requirement is {pct}%, and banks hold no excess reserves. What is the money multiplier?", f"{n(mult)}",
                  [(f"{n(1 / (1 - rr), 2)}", "Divide 1 by the reserve requirement, not by 1 minus it."),
                   (f"{dec(100 - rr * 100, 0)}", "That is the percent of a deposit that a bank may lend."),
                   (f"{dec(rr)}", "That is the reserve requirement as a decimal; take its reciprocal."),
                   (f"{n(mult * 10)}", "Write the percent as a decimal before dividing."),
                   (f"{n(mult - 1)}", "That counts the loans made from each dollar of reserves and leaves out the first deposit."),
                   (pct, "That is the reserve requirement itself. Divide 1 by it, written as a decimal.")],
                  sub="money_creation", tags=["money_multiplier"], why=f"1 ÷ {dec(rr)} = {n(mult)}.")
    dep = rng.choice([1000, 2000, 5000, 10000, 20000])
    if d == "medium":
        return mq(rng, f"A customer deposits ${dep:,} in cash in a bank that has no excess reserves. The reserve requirement "
                       f"is {pct}%. By how much can this one bank increase its loans?", f"${n(dep * (1 - rr))}",
                  [(f"${n(dep * rr)}", "That is the amount the bank must hold, not the amount it can lend."),
                   (f"${dep:,}", "Part of the deposit must be kept as required reserves."),
                   (f"${n(dep * (1 - rr) ** 2)}", "That is what a second bank could lend once the first loan is deposited there."),
                   (f"${n(dep * mult)}", "That is the most the whole banking system's deposits can become; one bank lends only its excess reserves."),
                   (f"${n(dep * (1 - 2 * rr))}", "Required reserves are taken out once, not twice."),
                   (f"${n(dep * (1 - rr) * mult)}", "That is the lending of the whole banking system, not of this bank."),
                   (f"${n(dep * (1 + rr))}", "Required reserves are taken out of the deposit, not added to it.")],
                  sub="money_creation", tags=["excess_reserves"],
                  why=f"Required reserves = {pct}% × {dep:,} = ${n(dep * rr)}. Excess reserves, which can be lent, = ${n(dep * (1 - rr))}.")
    if rng.random() < 0.5:
        return mq(rng, f"The central bank buys ${dep:,} of bonds from a commercial bank. The reserve requirement is {pct}% and "
                       f"banks hold no excess reserves. What is the largest possible increase in the money supply?",
                  f"${n(dep * mult)}",
                  [(f"${n(dep * (1 - rr) * mult)}", "The whole purchase becomes excess reserves, because no new deposit was created."),
                   (f"${n(dep * (mult + 1))}", "The multiplier already counts the first loan. Do not add the purchase again."),
                   (f"${dep:,}", "The new reserves are lent and redeposited many times over."),
                   (f"${n(dep * (1 - rr))}", "That is one round of lending; the money multiplier covers all rounds."),
                   (f"${n(dep * rr)}", "Multiply the new reserves by the money multiplier.")],
                  sub="money_creation", tags=["open_market"],
                  why=f"All ${dep:,} is excess reserves. Money multiplier = {n(mult)}. {dep:,} × {n(mult)} = ${n(dep * mult)}.")
    return mq(rng, f"A customer deposits ${dep:,} in cash that had been kept at home. The reserve requirement is {pct}% and "
                   f"banks hold no excess reserves. What is the largest possible increase in the money supply?",
              f"${n(dep * (1 - rr) * mult)}",
              [(f"${n(dep * mult)}", "The cash was already part of the money supply; only the new loans add to it."),
               (f"${dep:,}", "Moving cash into a deposit does not itself change the money supply; new loans do."),
               (f"${n(dep * (1 - rr))}", "That is the first bank's lending; the multiplier covers all rounds."),
               (f"${n(dep * (mult + 1))}", "The cash was already money, so neither it nor the first deposit is new money. Count only the new loans."),
               (f"${n(dep * rr)}", "That is what the first bank must keep as required reserves.")],
              sub="money_creation", tags=["cash_deposit"],
              why=f"Excess reserves = ${n(dep * (1 - rr))}. Multiplied by {n(mult)}, new loans and deposits total ${n(dep * (1 - rr) * mult)}.")


@retrying
def ma_fisher(rng, d):
    """Nominal and real interest rates."""
    real, infl = rng.choice([1, 2, 3, 4]), rng.choice([1, 2, 3, 5, 6])
    nom = real + infl
    if d == "easy":
        real = rng.choice([2, 3, 4, 5, 6, 8])
        nom = real + infl
        pc = lambda x: f"{dec(x, 1)}%"
        gain = f"Savers have {nom}% more dollars, and prices are {infl}% higher, so they can buy about {real}% more."
        picks = spread(rng, real, pc(real), [
            (nom + infl, pc(nom + infl), "Subtract inflation from the nominal rate; do not add it."),
            (infl, pc(infl), "That is the inflation rate."),
            (nom, pc(nom), "That is the nominal rate; adjust it for inflation."),
            (nom / infl, pc(nom / infl), "Subtract the inflation rate; do not divide by it."),
            (abs(real - infl), pc(abs(real - infl)), "Subtract the inflation rate once, not twice."),
            (nom * infl, pc(nom * infl), "Subtract the inflation rate; do not multiply by it."),
            (real / 2, pc(real / 2), gain), (nom * 2, pc(nom * 2), gain), (real / 4, pc(real / 4), gain)])
        return text(rng, f"A bank pays {nom}% interest on savings in a year when prices rise {infl}%. What is the real interest rate?",
                    pc(real), picks, sub="interest_rates", tags=["fisher"],
                    why=f"Real rate = nominal − inflation = {nom} − {infl} = {real}%.")
    if d == "medium":
        return mq(rng, f"A lender wants a real return of {real}% and expects prices to rise {infl}% over the year. What "
                       f"nominal interest rate should the lender charge?", f"{nom}%",
                  [(f"{real}%", "That would leave nothing to make up for rising prices."),
                   (f"{infl}%", "That covers inflation only and gives no real return."),
                   (f"{nom + real}%", "Add expected inflation to the real rate once: here the real return is counted twice."),
                   (f"{nom + infl}%", "Add expected inflation to the real rate once: here inflation is counted twice."),
                   (f"{abs(real - infl)}%", "Add expected inflation to the real rate; do not subtract."),
                   (f"{real * infl}%", "Add the two rates; do not multiply them.")],
                  sub="interest_rates", tags=["fisher"], why=f"Nominal rate = real rate + expected inflation = {real} + {infl} = {nom}%.")
    more = rng.random() < 0.5
    actual = infl + rng.choice([2, 3, 4]) if more else infl - rng.choice([1, 2, 3])
    if actual < 1:
        raise Degenerate("prices would not rise")
    pc = lambda v: f"{v}%".replace("-", "−")
    winner, loser = ("borrower", "lender") if more else ("lender", "borrower")
    return nq(rng, f"A bank lends at a fixed {nom}% for a year, expecting inflation of {infl}%. Inflation turns out to be "
                   f"{actual}%. What real interest rate did the bank earn, and who gained from the surprise?",
              f"{pc(nom - actual)}; the {winner} gained",
              [(f"{pc(nom - actual)}; the {loser} gained", f"The loan is repaid in dollars that buy {'less' if more else 'more'} than the bank expected."),
               (f"{pc(real)}; neither gained", "The real rate depends on actual, not expected, inflation."),
               (f"{pc(nom + actual)}; the {loser} gained", "Subtract actual inflation from the nominal rate."),
               (f"{pc(real)}; the {winner} gained", "The real rate actually earned is the nominal rate minus actual inflation.")],
              sub="interest_rates", tags=["unexpected_inflation"],
              why=f"Real rate earned = {nom} − {actual} = {pc(nom - actual)}, {'below' if more else 'above'} the {real}% expected. Inflation "
                  + ("above what was expected helps borrowers and hurts lenders." if more else "below what was expected helps lenders and hurts borrowers."))


@retrying
def ma_velocity(rng, d):
    """The equation of exchange, MV = PQ."""
    m, v = rng.choice([2, 4, 5, 8, 10]), rng.choice([2, 3, 4, 5, 6])
    gdp = m * v
    if d == "easy":
        return mq(rng, f"An economy's nominal GDP is ${gdp} trillion and its money supply is ${m} trillion. What is the "
                       f"velocity of money?", f"{v}",
                  [(f"{gdp * m}", "Divide nominal GDP by the money supply; do not multiply."),
                   (f"{n(m / gdp, 2)}", "Divide nominal GDP by the money supply, not the reverse."),
                   (f"{gdp - m}", "Velocity is a ratio, not a difference."),
                   (f"{m}", "That is the money supply in trillions of dollars, not how often each dollar is spent."),
                   (f"{gdp}", "That is nominal GDP. Divide it by the money supply."),
                   (f"{gdp + m}", "Velocity is a ratio, not a sum.")],
                  sub="quantity_theory", tags=["velocity"], why=f"MV = PQ, so V = PQ ÷ M = {gdp} ÷ {m} = {v}.")
    if d == "medium":
        return mq(rng, f"An economy's money supply is ${m} trillion and each dollar is spent {v} times a year on final goods "
                       f"and services. What is nominal GDP?", f"${gdp} trillion",
                  [(f"${n(m / v, 2)} trillion", "Multiply the money supply by velocity; do not divide."),
                   (f"${gdp * v} trillion", "Multiply by velocity once."),
                   (f"${m + v} trillion", "Multiply; do not add."),
                   (f"${m * (v + 1)} trillion", f"Each dollar is spent {v} times in all, and the first time is one of the {v}."),
                   (f"${m} trillion", "Each dollar is spent more than once in the year."),
                   (f"${gdp * m} trillion", "Multiply the money supply by velocity, not by itself as well.")],
                  sub="quantity_theory", tags=["velocity"], why=f"PQ = MV = {m} × {v} = ${gdp} trillion.")
    mg, qg = rng.choice([(m_, q_) for m_ in range(5, 16) for q_ in (2, 3, 4, 5) if m_ - q_ >= 2 and m_ - q_ != q_])
    return mq(rng, f"The money supply grows {mg}% in a year, real output grows {qg}%, and velocity does not change. According "
                   f"to the quantity theory of money, about how fast does the price level rise?", f"{mg - qg}%",
              [(f"{mg + qg}%", "Growth in output absorbs part of the new money; subtract it."),
               (f"{mg}%", "Prices rise by less than the money supply when output is also growing."),
               (f"{qg}%", "That is the growth of output, not of prices."),
               ("0%", "Prices would be steady only if output grew as fast as the money supply."),
               (f"{mg * qg}%", "Subtract output growth from money growth; do not multiply."),
               (f"{mg + 2 * qg}%", "Growth in output slows the rise in prices; it does not add to it.")],
              sub="quantity_theory", tags=["quantity_theory"],
              why=f"With velocity constant, %ΔM ≈ %ΔP + %ΔQ, so %ΔP ≈ {mg} − {qg} = {mg - qg}%.")


@retrying
def ma_exchange(rng, d):
    """Exchange rates and the price of traded goods."""
    cur, rate = rng.choice([("euro", 1.10), ("euro", 1.25), ("pound", 1.30), ("pound", 1.20), ("Swiss franc", 1.15),
                            ("Canadian dollar", 0.75), ("Australian dollar", 0.70)])
    a_cur = f"{'an' if cur[0] == 'A' else 'a'} {cur}"
    price = rng.choice([40, 60, 80, 200, 500, 1200])
    if d == "easy":
        usd = price * rate
        return mq(rng, f"One {cur} costs ${rate:.2f}. What is the U.S. dollar price of a good that sells for {price:,} {cur}s?",
                  f"${usd:,.2f}",
                  [(f"${price / rate:,.2f}", f"Multiply by the dollar price of {a_cur}; do not divide."),
                   (f"${price * (1 + rate):,.2f}", f"That adds the {price:,} {cur}s to their own value in dollars."),
                   (f"${price:,.2f}", "The two currencies are not worth the same."),
                   (f"${price * rate * rate:,.2f}", "That converts twice. Multiply by the exchange rate once."),
                   (f"${price * abs(rate - 1):,.2f}", "That is only the difference between the two prices."),
                   (f"${price + rate:,.2f}", "Multiply; do not add."), (f"${price - rate:,.2f}", "Multiply; do not subtract.")],
                  sub="exchange_rates", tags=["conversion"], why=f"{price:,} × ${rate:.2f} = ${usd:,.2f}.")
    if d == "medium":
        usd = rng.choice([55, 110, 220, 330, 660, 1100])
        say = lambda x: f"{x:,.0f} {cur}s"
        gap = round(abs(rate - 1) * 100)
        return mq(rng, f"One {cur} costs ${rate:.2f}. To the nearest whole {cur}, how much does a traveler get for ${usd:,}?",
                  say(usd / rate),
                  [(say(usd * rate), f"Divide by the dollar price of {a_cur}; do not multiply."),
                   (say(usd), "The two currencies are not worth the same."),
                   (say(usd / rate ** 2), "That converts twice. Divide by the exchange rate once."),
                   (say(usd * (2 - rate)), f"That {'takes' if rate > 1 else 'adds'} {gap}% {'off' if rate > 1 else 'to'} the number of dollars. Divide by {rate:.2f} instead."),
                   (say(usd * (1 + rate)), "That adds the dollars to a wrong conversion. Divide by the exchange rate once."),
                   (say(usd / (1 + rate)), f"Divide by {rate:.2f}, the price of {a_cur}, not by 1 more than that."),
                   (say(usd * rate * rate), f"Divide by the dollar price of {a_cur} once; do not multiply by it.")],
                  sub="exchange_rates", tags=["conversion"], why=f"${usd:,} ÷ ${rate:.2f} = {usd / rate:,.2f}, which rounds to {usd / rate:,.0f} {cur}s.")
    up = rng.random() < 0.5
    pct = rng.choice([10, 20, 25])
    new = rate * (100 + pct) / 100 if up else rate * (100 - pct) / 100
    if abs(new - 1) < 0.005 or abs(new - rate) < 0.005:     # at $1.00 multiplying and dividing give the same price
        raise Degenerate("the two currencies are at par")
    if abs(round(new, 3) - new) > 1e-9:                     # the prompt shows three decimal places: use no rate that needs more
        raise Degenerate("the new rate cannot be shown exactly")
    shown = f"{new:.3f}"[:-1] if f"{new:.3f}".endswith("0") else f"{new:.3f}"
    word, other = ("depreciated", "appreciated") if up else ("appreciated", "depreciated")
    say = lambda w, x: f"The U.S. dollar has {w}, and a good priced at {price:,} {cur}s now costs Americans ${x:,.2f}"
    value = f"When {a_cur} costs more dollars, the dollar has lost value; when it costs fewer, the dollar has gained."
    return nq(rng, f"The price of one {cur} moves from ${rate:.2f} to ${shown}. Which statement is correct?", say(word, price * new),
              [(say(other, price * new), value),
               (say(word, price / new), f"Multiply the foreign price by the dollar cost of one {cur}."),
               (say(other, price * rate), f"Use the new exchange rate. {value}"),
               (say(word, price * rate), "That is the price in dollars at the old exchange rate.")],
              sub="exchange_rates", tags=["appreciation"],
              why=f"{a_cur[0].upper()}{a_cur[1:]} now costs {'more' if up else 'fewer'} dollars, so the U.S. dollar has {word}. "
                  f"{price:,} × ${shown} = ${price * new:,.2f}.")


@retrying
def ma_advantage(rng, d):
    """Opportunity cost, comparative advantage and terms of trade."""
    return ec_advantage(rng, d, tags=TAGS + ["advantage"])


TOPICS = [
    _t("mac_basics", "Basic Economic Concepts", BASICS_INTRO, BASICS, extra=[ma_advantage, mg_ppc]),
    _t("mac_gdp", "Counting Output",
       "Gross domestic product counts what a country produces in a year, once and only once. Learn what is counted, "
       "what is left out, and the three ways of adding it up.", """
final good | a good or service sold to its end user | A family buys a loaf of bread to eat. | A new car is sold to a household. | goods
intermediate good | a good used up in producing another good | A bakery buys flour to make bread. | A carmaker buys tires to put on new cars. | goods
value added | the value of a firm's output minus the value of the inputs it bought from other firms | A miller buys wheat for $2 and sells flour for $5, contributing $3. | Summing each stage's contribution avoids counting the wheat twice. | goods
underground economy | market activity that goes unreported and is left out of official statistics | A handyman is paid in cash and reports none of it. | Official figures understate output in a country where many sales are made off the books. | goods
expenditure approach | the calculation of GDP by adding consumption, investment, government purchases and net exports | Statisticians total what households, firms, government and foreigners spent on final output. | An analyst computes C + I + G + (X − M). | methods
income approach | the calculation of GDP by adding wages, rent, interest and profit | Statisticians total what workers, landlords, lenders and owners earned in production. | An analyst sums the payments to all the factors of production. | methods
circular flow | a model of the movement of money, goods and resources between households and firms | A diagram shows households selling labor to firms and using their wages to buy the firms' products. | Spending by one sector becomes income for another, which spends it in turn. | methods
GDP per capita | a country's total output divided by its population | A nation producing $2 trillion with 40 million people averages $50,000 a person. | Economists compare living standards across countries using output per person. | methods
consumption | household spending on goods and services | A family pays for groceries, a haircut and a new phone. | The largest component of GDP is what households buy. | components
investment spending | spending by firms on capital goods and inventories, plus spending on new housing | A firm buys a delivery truck and builds a warehouse. | A newly built house is counted in this component of GDP, but shares of stock are not. | components
government purchases | spending by government on goods and services | A city pays a contractor to repave its streets. | The salaries of public school teachers are counted in this component of GDP. | components
transfer payment | a payment by government for which no good or service is received in return | A retiree receives a Social Security check. | Unemployment benefits are left out of GDP because nothing is produced in exchange. | components
"""),
    _t("mac_indicators", "Measuring the Economy",
       "Three numbers summarize an economy's health: how much it produces, how fast prices are rising, and how many "
       "people who want work cannot find it. Know what each measure counts and what it leaves out.", """
gross domestic product | the market value of all final goods and services produced within a country in a year | Statisticians add up consumer spending, investment, government purchases and net exports for the year. | A car built in Ohio by a Japanese company counts in the United States' total output. | output
nominal GDP | the value of a country's final output measured in the prices of the year in which it was produced | A country's measured output rises 5% in a year when prices alone rose 5% and production did not change. | Output for 2024 is valued at 2024 prices. | output
real GDP | the value of a country's final output measured in constant base-year prices | After adjusting for higher prices, economists find that production grew only 1%. | Output for 2024 is valued at 2015 prices so that it can be compared across years. | output
business cycle | the recurring pattern of expansion and contraction in an economy's output | Output grows for six years, peaks, shrinks for a year, hits a trough and begins growing again. | A chart of national output over decades shows alternating booms and recessions around a rising trend. | output
GDP deflator | a price index for all final goods and services, found by dividing output at current prices by output at base-year prices and multiplying by 100 | Output at current prices is $220 billion and at base-year prices $200 billion, giving an index of 110. | An index covers the prices of everything produced in the country, including machinery and government services. | prices
consumer price index | a measure of the average price of a fixed basket of goods and services bought by a typical household | A basket of groceries, rent and gasoline that cost $400 in the base year costs $440 now, for an index of 110. | Social Security payments are adjusted each year in line with an index of household living costs. | prices
inflation | a sustained rise in the general level of prices | Prices across the economy rise an average of 6% in a year, and a dollar buys less. | A haircut, a loaf of bread and a month's rent all cost more than they did a year ago. | prices
labor force | all people aged 16 and over who are either employed or actively looking for work | A count includes workers and job seekers but leaves out retirees and full-time students who are not looking. | A town has 900 people working and 100 searching for jobs, a total of 1,000. | labor
unemployment rate | the percentage of the labor force that is without a job and actively looking for one | Of 1,000 people working or seeking work, 50 are job seekers, giving 5%. | A monthly report says that 4.1% of those working or looking for work have no job. | labor
frictional unemployment | joblessness of workers who are between jobs or have just entered the labor force | A new graduate spends two months searching for a first job. | An engineer quits and takes six weeks to find a better position in another city. | labor
structural unemployment | joblessness caused by a mismatch between workers' skills or locations and the jobs available | Coal miners remain jobless after the mines close because the new jobs in town require programming skills. | Automated checkout machines permanently replace cashiers. | labor
cyclical unemployment | joblessness caused by a downturn in overall economic activity | Factories lay off workers during a recession as orders fall. | Construction workers lose their jobs when spending across the whole economy slumps. | labor
labor force participation rate | the percentage of the adult population that is either employed or actively looking for work | Of 1,000 adults in a town, 650 are working or searching for jobs, giving 65%. | A measure falls as more people retire, even though job seekers are finding work as easily as before. | labor
discouraged worker | a person who wants a job but has stopped looking because none seems to be available | After a year of rejections a laid-off welder quits searching and is no longer counted as unemployed. | Official joblessness understates the hardship of a slump because it leaves out people who have given up the search. | labor
disinflation | a fall in the rate of inflation while prices continue to rise | Prices rose 9% last year and 4% this year. | A central bank's tight policy slows the yearly rise in prices from 6% to 2%. | prices
""", extra=[ma_gdp, ma_labor, ma_prices]),
    _t("mac_adas", "Aggregate Demand & Aggregate Supply",
       "The aggregate demand and supply model explains short-run swings in output and prices. Ask two questions of any "
       "event: which curve does it move, and in which direction?", """
aggregate demand | the total quantity of goods and services demanded in an economy at each price level | A curve shows that households, firms, government and foreigners together buy more output when the price level falls. | Consumer confidence jumps, and total spending in the economy rises at every price level. | curves
short-run aggregate supply | the total quantity of output firms produce at each price level while wages and other input prices are fixed | With wages set by contract, firms expand production when the price level rises, because profit per unit grows. | An upward-sloping curve relates the price level to the output firms offer before input prices adjust. | curves
long-run aggregate supply | the level of output an economy produces once all prices and wages have fully adjusted, shown as a vertical line | A vertical line on a graph marks the output the economy can sustain with its resources and technology. | A change in the price level leaves output unchanged once wages catch up. | curves
full-employment output | the level of real GDP produced when unemployment is at its natural rate | An economy producing $20 trillion has no cyclical unemployment. | Economists estimate what the country would produce if only frictional and structural joblessness remained. | curves
recessionary gap | the amount by which actual output falls short of the output produced at full employment | The economy produces $18 trillion when it could produce $20 trillion, and unemployment is 8%. | Short-run equilibrium lies to the left of the vertical long-run supply line. | gaps
inflationary gap | the amount by which actual output exceeds the output produced at full employment | Unemployment falls to 2% and firms bid up wages as the economy produces beyond its sustainable level. | Short-run equilibrium lies to the right of the vertical long-run supply line. | gaps
demand-pull inflation | a rise in the price level caused by an increase in total spending | A surge in government and consumer spending pushes prices up as output rises. | Prices rise while unemployment falls after a large tax cut boosts spending. | gaps
cost-push inflation | a rise in the price level caused by an increase in production costs | Oil prices double, firms cut output, and the price level rises. | Wages rise faster than output per worker, and firms pass the higher costs on to buyers. | gaps
stagflation | a combination of rising prices and falling output | In the 1970s the United States saw prices climbing quickly while unemployment was high. | Prices climb while the economy shrinks. | gaps
sticky wages | pay that is slow to adjust to changes in economic conditions | Union contracts fix pay for three years, so it does not fall when demand drops. | In a slump firms lay workers off instead of cutting everyone's pay. | adjust
wealth effect | the change in consumer spending that results when a change in the price level alters the purchasing power of savings | When the price level falls, people's savings buy more, and they spend more. | A higher price level erodes the real value of cash holdings, so households cut back. | adjust
long-run self-adjustment | the return of an economy to full-employment output as wages and input prices change | During a long slump wages eventually fall, costs drop, and short-run supply shifts right until output recovers. | With no policy action, an overheated economy cools as rising wages shift short-run supply left. | adjust
interest rate effect | the change in investment and consumer borrowing that results when a change in the price level alters interest rates | A lower price level leaves people holding more money than they need, interest rates fall, and firms borrow to build. | A higher price level raises the demand for money and the cost of loans, so households buy fewer cars on credit. | adjust
exchange rate effect | the change in net exports that results when a change in the price level alters the value of the currency | A lower price level brings lower interest rates and a weaker currency, so foreigners buy more of the country's goods. | As a country's price level rises, its exports lose buyers abroad and its own people turn to imports. | adjust
""", extra=[ag_adas]),
    _t("mac_fiscal", "Fiscal Policy & Multipliers",
       "Governments can change total spending by spending more or taxing less. Each dollar has a larger final effect "
       "than its face value, because one person's spending is another's income.", """
fiscal policy | the use of government spending and taxation to influence the economy | Congress debates whether to change tax rates and spending to steady the economy. | A finance ministry, not the central bank, decides how much to tax and spend. | policy
expansionary fiscal policy | an increase in government spending or a cut in taxes meant to raise total spending | During a recession Congress passes a tax cut and funds new highways. | A government sends rebate checks to households to fight a slump. | policy
contractionary fiscal policy | a cut in government spending or a rise in taxes meant to reduce total spending | To cool rising prices, lawmakers raise income taxes and trim spending programs. | A government cancels projects and raises taxes while the economy is overheating. | policy
automatic stabilizers | taxes and transfer programs that change with the economy without any new legislation | Unemployment benefits rise and income tax receipts fall on their own when a recession begins. | In a boom, households move into higher tax brackets, which slows their spending with no vote in Congress. | policy
policy lag | the delay between the start of an economic problem and the effect of the response to it | A stimulus bill takes a year to pass, and its projects begin after the recession has ended. | By the time data confirm a downturn and lawmakers act, the economy is already recovering. | policy
marginal propensity to consume | the fraction of an additional dollar of income that is spent | When her income rises by $100, a worker spends $80 more. | Households spend 90 cents of each extra dollar they receive. | multipliers
marginal propensity to save | the fraction of an additional dollar of income that is not spent | When his income rises by $100, a worker puts $20 more in the bank. | Households set aside 10 cents of each extra dollar they receive. | multipliers
spending multiplier | the ratio of the total change in real GDP to the initial change in purchases that caused it | A $10 billion highway program ends up raising output by $50 billion as the money is spent again and again. | Each dollar of new investment raises total income by four dollars. | multipliers
tax multiplier | the ratio of the total change in real GDP to the change in tax collections that caused it | A $10 billion tax cut raises output by $40 billion, less than the same amount of government purchases would. | Because households save part of a rebate, its effect on output is smaller than that of direct spending. | multipliers
budget deficit | the amount by which a government's spending exceeds its revenue in one year | A government collects $4 trillion and spends $5 trillion in a year. | To cover this year's gap between outlays and receipts, the Treasury sells $1 trillion in bonds. | debt
national debt | the total amount a government owes from all its past borrowing | All that a government has borrowed over the years and not repaid comes to $30 trillion. | Each year's shortfall adds to a running total owed to bondholders. | debt
crowding out | the reduction in private investment caused by government borrowing that raises interest rates | Heavy Treasury borrowing pushes interest rates up, and firms cancel plans for new factories. | A stimulus paid for by borrowing is partly offset because businesses invest less. | debt
""", extra=[ma_multiplier]),
    _t("mac_money", "Money, Banking & Interest Rates",
       "Money is whatever people accept in payment. Banks create most of it by lending out deposits, and the interest "
       "rate is the price of borrowing it.", """
medium of exchange | the function of money as something accepted in payment for goods and services | A shopper hands over cash for groceries instead of bartering eggs for bread. | A plumber accepts dollars because she knows the grocer will accept them too. | functions
store of value | the function of money as a way to hold purchasing power over time | A worker keeps part of this month's pay to spend next year. | Rapidly rising prices make people reluctant to hold cash, because it loses worth. | functions
unit of account | the function of money as a common measure for stating prices and comparing values | A menu lists every dish's price in dollars, so diners can compare them. | A firm records its costs, revenues and debts in a single currency. | functions
M1 | a measure of the money supply made up of currency in circulation, checkable deposits and other highly liquid deposits | Economists add coins, paper money and the balances people can spend straight from their accounts. | The narrowest common measure of money counts only the most liquid forms. | measures
demand deposit | a bank account from which funds can be withdrawn at any time without notice | A customer pays rent by debit card from her checking account. | Funds in an account can be spent immediately by writing a check. | measures
fractional reserve banking | a system in which banks keep only part of their deposits on hand and lend out the rest | A bank holding $1 million in deposits keeps $100,000 and lends $900,000. | Not every depositor could withdraw at once, because most of the money has been lent. | banking
required reserves | the minimum amount of deposits that a bank must hold and may not lend | With a 10% rule, a bank with $500 million in deposits must keep $50 million. | An examiner checks that a bank is holding at least the legal share of its customers' deposits. | banking
excess reserves | the funds a bank holds beyond the legal minimum, which it is free to lend | A bank must keep $50 million but holds $70 million, so $20 million is available for loans. | After a large deposit, a bank finds it has more cash on hand than the rule demands. | banking
money multiplier | the maximum amount of money the banking system can create from each dollar of reserves, equal to one divided by the reserve ratio | With a 10% reserve ratio, $1,000 of new reserves can support up to $10,000 of deposits. | A loan is deposited in a second bank, which lends most of it again, and so on through the system. | banking
bond | a certificate of debt that pays its holder interest and returns the principal at maturity | An investor lends a corporation $1,000 for ten years and receives interest payments each year. | When interest rates rise, the market price of a previously issued fixed-interest security falls. | assets
nominal interest rate | the stated rate of interest on a loan, not adjusted for inflation | A savings account advertises 5% a year. | A loan contract specifies that the borrower will pay 7% a year. | assets
real interest rate | the rate of interest adjusted for inflation | A saver earning 5% finds her purchasing power grew only 2% because prices rose 3%. | Borrowers gain when prices rise faster than expected, since they repay less purchasing power than their lenders counted on. | assets
""", extra=[ma_banking, ma_fisher, ag_money]),
    _t("mac_assets", "Financial Assets & Saving",
       "Savers choose among assets by how safe, how liquid and how rewarding they are, and banks stand between savers "
       "and borrowers. A country's saving is what it has available to invest.", """
liquidity | the ease with which an asset can be converted into cash without loss of value | Money in a checking account can be spent today; a house may take months to sell. | An investor prefers assets she can sell quickly at their full price. | assets
stock | a share of ownership in a corporation | An investor buys 100 shares and becomes a part owner of a company. | A holder of equity receives dividends when the firm earns profits. | assets
rate of return | the gain from an asset as a percentage of what was paid for it | A $1,000 investment that pays $60 in a year earns 6%. | Savers compare what different assets pay per dollar invested. | assets
opportunity cost of holding money | the interest given up by keeping wealth as cash instead of in assets that pay a return | With savings accounts paying 5%, a family that keeps $2,000 in a drawer goes without $100 a year. | When the return on bonds climbs, people carry less cash in their wallets. | assets
financial intermediary | an institution that channels funds from savers to borrowers | A credit union accepts deposits and lends them to home buyers. | A pension fund collects workers' savings and buys corporate bonds. | banks
bank assets | the things a bank owns or is owed, such as reserves, loans and securities | On one side of a balance sheet appear a lender's reserves and the loans it has made. | A lender lists the mortgages owed to it and its holdings of Treasury bonds. | banks
bank liabilities | the things a bank owes, chiefly its customers' deposits | On one side of a balance sheet appear the checking balances of a lender's customers. | A lender records what it must pay out to depositors on demand. | banks
monetary base | the sum of currency in circulation and bank reserves | Economists add the cash held by the public to the reserves banks hold. | The central bank directly controls a total made up of currency and reserves. | banks
M2 | a measure of the money supply that adds savings deposits, small time deposits and money market funds to currency and checkable deposits | Economists add savings accounts and small certificates of deposit to cash and checking balances. | A broad measure of money includes near-moneys that can be turned into cash with little trouble. | banks
private saving | the income households have left after paying taxes and consuming | A family earns $60,000, pays $10,000 in taxes, spends $45,000 and keeps $5,000. | Households together set aside part of their after-tax income. | saving
public saving | the amount by which government tax revenue exceeds government spending | A government collects $3 trillion and spends $2.8 trillion, leaving $200 billion. | A budget surplus adds to the funds available for lending. | saving
national saving | the total saving of households and government in an economy | Economists add what families set aside to the government's budget balance. | Economists subtract a country's consumption and government purchases from its income. | saving
""", extra=[ag_loanable]),
    _t("mac_monetary", "Monetary Policy",
       "A central bank steers short-term interest rates. Where bank reserves are limited it does so by changing the "
       "money supply. The Federal Reserve, whose banks hold ample reserves, now does it by changing the interest it "
       "pays on them. Either way, trace the change in rates to investment and total spending.", """
central bank | the institution that conducts a nation's monetary policy and acts as banker to its banks | The Federal Reserve sets a target for short-term interest rates. | A national institution acts as a lender of last resort to commercial banks. | tools
open market operations | the buying and selling of government bonds by the central bank to change bank reserves | The Fed buys $50 billion of Treasury securities from banks, adding to their reserves. | Where bank reserves are limited, a central bank sells bonds to drain reserves and push interest rates up. | tools
discount rate | the interest rate the central bank charges on loans it makes to commercial banks | A bank short of reserves borrows directly from the Fed and pays 5.5%. | The Fed lowers the rate on its own loans to banks to encourage lending. | tools
reserve requirement | the fraction of deposits that banks are required by the central bank to hold | A central bank changes a rule from 10% to 8%, freeing banks to lend more of each deposit. | In March 2020 the Federal Reserve cut the share of deposits that banks must keep to zero. | tools
federal funds rate | the interest rate banks charge one another on overnight loans of reserves | One bank lends its spare reserves to another until tomorrow at 5.3%. | The Fed announces a target range for the rate on overnight interbank loans. | tools
interest on reserves | the rate the central bank pays banks on the balances they hold with it | The Fed raises what it pays banks on their deposits at the Fed, so banks lend less to others. | Banks will not lend overnight for less than they can earn by leaving funds at the Fed. | tools
expansionary monetary policy | action by the central bank that lowers interest rates in order to raise total spending | During a recession the Fed cuts its target range for overnight rates by half a point. | Policymakers make borrowing cheaper to boost investment and consumer spending. | policy
contractionary monetary policy | action by the central bank that raises interest rates in order to reduce total spending | To fight inflation the Fed lifts its target range for overnight rates three times in a year. | Policymakers make borrowing more costly to slow spending. | policy
money demand | the amount of wealth people want to hold as cash and checking balances at each interest rate | When interest rates fall, people keep more of their wealth in cash and checking accounts. | A rise in the price level makes households hold more cash for everyday purchases. | markets
loanable funds market | the market in which savers supply funds and borrowers demand them, setting the real interest rate | Households' saving and firms' borrowing for investment determine the real interest rate. | When the government borrows more, the demand for savings rises and the real interest rate goes up. | markets
quantity theory of money | the theory that, in the long run, a change in the money supply causes a proportional change in the price level | A country doubles its money supply, and after some years prices have doubled while output is unchanged. | An economist argues that printing more currency only raises prices in the long run. | markets
velocity of money | the average number of times a unit of currency is spent on final goods and services in a year | A $20 trillion economy with a $5 trillion money supply turns each dollar over four times. | Nominal GDP divided by the money supply gives 4. | markets
policy rate | the short-term interest rate that a central bank targets in order to carry out monetary policy | A central bank's committee votes to move its target for overnight lending between banks up by a quarter point. | Reporters wait to hear whether the Fed will hold its target range at 4.25% to 4.5%. | tools
ample reserves | a banking system in which banks hold so many reserves that small changes in their quantity do not move interest rates | Banks hold trillions of dollars at the Fed, and a $20 billion change in that total leaves overnight rates where they were. | A central bank steers overnight rates by changing what it pays on banks' balances, not by fine-tuning their quantity. | systems
limited reserves | a banking system in which reserves are scarce enough that small changes in their quantity move interest rates | Before 2008 the Fed nudged overnight rates up by selling a few billion dollars of bonds. | With banks holding barely more than they need, a small bond purchase by the central bank pushes interbank rates down. | systems
""", extra=[ma_velocity, ag_reserves]),
    _t("mac_longrun", "Long-Run Consequences & Growth",
       "In the short run policy can trade a little more inflation for a little less unemployment. In the long run it "
       "cannot, and living standards depend on productivity.", """
short-run Phillips curve | a curve showing an inverse relationship between inflation and unemployment | Data for a few years show unemployment falling from 6% to 4% as inflation rises from 2% to 4%. | A central bank accepts higher inflation for a time in order to reduce joblessness. | phillips
long-run Phillips curve | a vertical line showing that unemployment returns to its natural rate whatever the rate of inflation | After people adjust their expectations, unemployment is back at 5% even though inflation is higher. | A graph shows that no permanent trade-off exists between inflation and joblessness. | phillips
natural rate of unemployment | the share of the labor force without work when there is no cyclical joblessness | With the economy at full employment, 4.5% of the labor force is still between jobs or mismatched with openings. | Frictional and structural joblessness together are estimated at 5%. | phillips
expected inflation | the rate at which people believe prices will rise in the future | Workers who think prices will rise 5% next year demand 5% raises now. | Lenders add three points to their rates because they foresee a 3% rise in prices. | phillips
supply shock | a sudden change in production costs or in the availability of resources | An oil embargo raises energy costs across the economy overnight. | A drought destroys much of a country's harvest. | phillips
deflation | a sustained fall in the general level of prices | Average prices drop 2% a year for several years, and people delay purchases. | In the early 1930s, prices in the United States fell by about a quarter. | phillips
economic growth | a sustained increase in an economy's real output per person over time | Real GDP per person in a country doubles in 25 years. | A country's production possibilities curve and long-run supply both shift outward. | growth
productivity | the amount of output produced per unit of input, usually per hour of work | A worker with a new machine makes 20 chairs an hour instead of 12. | Output per hour worked rises 2% a year. | growth
human capital | the knowledge and skills that make workers more productive | A country expands its universities and vocational training. | An electrician completes an apprenticeship and can now do more complex work. | growth
physical capital | the machinery, buildings and equipment used to produce goods and services | A firm installs robots and builds a new warehouse. | A country invests in ports, power plants and factories. | growth
technological progress | the discovery of new and better ways of producing goods and services | An assembly-line method lets the same workers and machines produce twice as many cars. | A new seed variety raises harvests with no extra land or labor. | growth
supply-side policy | government action meant to increase long-run aggregate supply by improving incentives to work, save and invest | A government cuts taxes on business investment to encourage firms to add equipment. | Lawmakers reduce regulations and marginal tax rates in the hope of raising the economy's capacity. | growth
""", extra=[ag_phillips]),
    _t("mac_trade", "International Trade & Finance",
       "Countries are linked by trade in goods and by flows of money. An exchange rate is a price, set by supply and "
       "demand like any other, and it changes what exports and imports cost.", """
balance of payments | the record of all transactions between a country's residents and the rest of the world | Statisticians tally a year's exports, imports, foreign investment and transfers. | A full set of accounts shows that a country's deficit in goods trade is matched by an inflow of foreign investment. | accounts
current account | the part of a country's international accounts that records trade in goods and services, income and transfers | A country's exports, imports and payments of interest to foreigners are added up. | Workers abroad send money home to their families, and it is recorded with the trade in goods. | accounts
capital and financial account | the part of a country's international accounts that records purchases and sales of assets | A foreign pension fund's purchase of U.S. Treasury bonds is recorded. | A German carmaker's purchase of land for a plant in South Carolina is recorded. | accounts
trade deficit | the amount by which a country's imports exceed its exports | A country sells $2 trillion of goods and services abroad and buys $2.5 trillion. | A nation buys more from the rest of the world than it sells to it. | accounts
net exports | the value of a country's exports minus the value of its imports | A country sells $300 billion abroad and buys $250 billion, a difference of $50 billion. | A strong currency makes foreign goods cheap, and this component of GDP falls. | accounts
capital inflow | the movement of foreign savings into a country to buy its assets | Higher interest rates in a country attract foreign investors to its bonds. | Foreigners invest more in a country than its residents invest abroad. | accounts
exchange rate | the price of one country's currency in terms of another's | One euro costs $1.10. | A traveler gets 150 yen for each dollar. | currency
foreign exchange market | the market in which currencies are bought and sold | An importer sells dollars and buys yen to pay a supplier in Tokyo. | Banks trade trillions of dollars' worth of currencies each day. | currency
appreciation | an increase in the value of a currency relative to another | A dollar that bought 0.85 euros last year buys 0.95 euros now. | Foreign demand for a country's bonds rises, and its currency buys more abroad. | currency
depreciation | a decrease in the value of a currency relative to another | A peso that bought 6 cents last year buys 5 cents now. | A country's exports become cheaper for foreigners as its currency buys less abroad. | currency
tariff | a tax on imported goods | A government adds 25% to the price of foreign steel at the border. | Domestic producers gain and consumers pay more after a duty is placed on imported cars. | barriers
quota | a limit on the quantity of a good that may be imported | A country allows in no more than one million tons of foreign sugar a year. | Once a set number of foreign cars has entered, no more may be brought in that year. | barriers
""", extra=[ma_exchange, ag_forex]),
]

# A topic that is all graphs, as much of the exam is: read the figure, then answer.
FAMILIES = {**table_of(*TOPICS),
            "mac_graphs": {d: [ag_adas, ag_money, ag_loanable, ag_forex, ag_reserves, ag_phillips] for d in ("easy", "medium", "hard")}}

TITLES = {"mac_graphs": "Reading Graphs: AD-AS, Money & Exchange"}
CARDS = {
    "mac_graphs": card(
        TITLES["mac_graphs"],
        "Macroeconomics uses six graphs again and again: AD-AS, the money market, the market for reserves, loanable "
        "funds, the Phillips curve and foreign exchange. Each question asks what a crossing shows or how it moves.",
        ["AD-AS: where AD meets SRAS is today's output. LRAS marks full employment; the distance between them is the gap.",
         "Money market: the supply is a vertical line. Where reserves are limited, more money means a lower nominal interest rate.",
         "Loanable funds: government borrowing shifts demand right and raises the real interest rate, crowding out private borrowers.",
         "Foreign exchange: more demand for a currency raises its price, and it appreciates."],
        "AD and SRAS cross at real GDP of $400 billion, and LRAS stands at $500 billion. Output is $100 billion below "
        "full employment: a recessionary gap. Higher government spending would shift AD right and close it.",
        ("Reserves and the Phillips curve",
         "Two more graphs carry the newer parts of the course: how a central bank sets its policy rate, and the trade-off "
         "between inflation and unemployment.",
         ["Reserve market: the demand for reserves is flat at the discount rate, slopes down, then is flat at the interest "
          "paid on reserves. The policy rate is where the vertical supply crosses it.",
          "Ample reserves: supply crosses the flat part, so buying or selling bonds does not move the rate. The central bank "
          "moves the rate by changing the interest it pays on reserves.",
          "Short-run Phillips curve: a change in aggregate demand moves the economy along it. Left of the long-run curve is "
          "an inflationary gap; right of it, a recessionary gap.",
          "A supply shock or a change in expected inflation shifts the short-run curve. The long-run curve is vertical at "
          "the natural rate of unemployment."])),
}

UNITS = [
    ("mac_u1", "Unit 1 · Basic Economic Concepts", ["mac_basics"]),
    ("mac_u2", "Unit 2 · Economic Indicators & the Business Cycle", ["mac_gdp", "mac_indicators"]),
    ("mac_u3", "Unit 3 · National Income & Price Determination", ["mac_adas", "mac_fiscal"]),
    ("mac_u4", "Unit 4 · Financial Sector", ["mac_money", "mac_assets", "mac_monetary", "mac_graphs"]),
    ("mac_u5", "Unit 5 · Long-Run Consequences of Stabilization Policies", ["mac_longrun"]),
    ("mac_u6", "Unit 6 · Open Economy: Trade & Finance", ["mac_trade"]),
]
