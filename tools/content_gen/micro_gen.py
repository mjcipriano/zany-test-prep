"""Concept tables and calculation families for AP Microeconomics.

Unit 1 (basic economic concepts) is the same table as AP Macroeconomics uses.
"""
from __future__ import annotations

from .ap_core import Degenerate, dec, retrying, table_of, text
from .econ_graphs import (mg_equilibrium, mg_externality, mg_firm, mg_labor, mg_lorenz, mg_lratc, mg_moncomp, mg_monopoly,
                          mg_monopoly_cost, mg_payoff, mg_ppc, mg_shift, mg_tax)
from .teaching_ap import card
from .concept_gen import topic
from .macro_gen import BASICS, BASICS_INTRO, BASICS_OVERLAP, ec_advantage, money, mq as nq, n, spread

TAGS = ["microeconomics"]

OVERLAPS = {
    "mic_basics": BASICS_OVERLAP,
    "mic_markets": ("change in demand ~ normal good, inferior good, substitute goods, complementary goods, "
                    "change in quantity demanded; deadweight loss ~ price ceiling, price floor, tax incidence; "
                    "consumer surplus ~ producer surplus; normal good ~ inferior good; "
                    "substitute goods ~ complementary goods; total surplus ~ consumer surplus, producer surplus, deadweight loss"),
    "mic_elasticity": ("price elasticity of demand ~ elastic demand, inelastic demand, total revenue test, "
                       "perfectly inelastic demand; elastic demand ~ total revenue test; "
                       "inelastic demand ~ total revenue test, perfectly inelastic demand; "
                       "income elasticity of demand ~ cross-price elasticity of demand; "
                       "utility ~ marginal utility, law of diminishing marginal utility; "
                       "marginal utility ~ law of diminishing marginal utility, utility-maximizing rule; "
                       "perfectly elastic demand ~ elastic demand, price elasticity of demand; "
                       "unit elastic demand ~ price elasticity of demand, total revenue test"),
    "mic_costs": ("marginal product ~ law of diminishing marginal returns; explicit cost ~ fixed cost, variable cost, "
                  "accounting profit; implicit cost ~ economic profit; accounting profit ~ economic profit; "
                  "average total cost ~ economies of scale, diseconomies of scale, marginal cost; "
                  "variable cost ~ marginal cost"),
    "mic_production": ("total product ~ average product; constant returns to scale ~ returns to scale, minimum efficient scale; "
                       "returns to scale ~ minimum efficient scale; average variable cost ~ break-even price; "
                       "total cost ~ average fixed cost, average variable cost"),
    "mic_policy": ("progressive tax ~ marginal tax rate, income redistribution; tariff ~ import quota, excise tax, world price; "
                   "socially optimal price ~ fair-return price; regressive tax ~ excise tax; world price ~ import quota; "
                   "proportional tax ~ marginal tax rate; lump-sum tax ~ regressive tax, excise tax"),
    "mic_competition": ("perfect competition ~ price taker, free entry and exit; price taker ~ marginal revenue; "
                        "profit-maximizing rule ~ marginal revenue, allocative efficiency, short-run supply curve; "
                        "shutdown rule ~ short-run supply curve, sunk cost; normal profit ~ long-run equilibrium; "
                        "long-run equilibrium ~ free entry and exit, productive efficiency; "
                        "allocative efficiency ~ productive efficiency"),
    "mic_imperfect": ("monopoly ~ barrier to entry, natural monopoly, price discrimination; "
                      "natural monopoly ~ barrier to entry; "
                      "monopolistic competition ~ product differentiation, excess capacity; "
                      "oligopoly ~ cartel, game theory; game theory ~ dominant strategy, Nash equilibrium; "
                      "dominant strategy ~ Nash equilibrium; cartel ~ Nash equilibrium; "
                      "perfect price discrimination ~ price discrimination, monopoly"),
    "mic_factors": ("marginal revenue product ~ profit-maximizing hiring rule, derived demand; "
                    "marginal factor cost ~ profit-maximizing hiring rule, monopsony; "
                    "least-cost rule ~ profit-maximizing hiring rule; minimum wage ~ labor union; "
                    "wage taker ~ marginal factor cost; human capital ~ marginal revenue product"),
    "mic_failure": ("negative externality ~ marginal social cost, Pigouvian tax; "
                    "positive externality ~ marginal social benefit, subsidy; "
                    "public good ~ nonrival, nonexcludable, free rider; free rider ~ nonexcludable; "
                    "nonrival ~ nonexcludable; Lorenz curve ~ Gini coefficient; "
                    "socially optimal quantity ~ marginal social cost, marginal social benefit, negative externality, "
                    "positive externality, Pigouvian tax; private good ~ public good; "
                    "common resource ~ nonexcludable, negative externality, public good, free rider"),
}


def _t(skill, title, intro, block, extra=()):
    return topic(skill, title, intro, block, prefix="mi_" + skill.split("_", 1)[1][:6], tags=TAGS, extra=extra,
                 overlap=OVERLAPS.get(skill, ""))


def _signed(x, places=2):
    return n(x, places).replace("-", "−")


def cash(x):
    """$45 or $37.50; half a cent rounds up"""
    return f"${int(x):,}" if x == int(x) else f"${int(x * 100 + 0.5 + 1e-9) / 100:,.2f}"


# --------------------------------------------------------------------------- calculations

@retrying
def mi_advantage(rng, d):
    """Opportunity cost, comparative advantage and terms of trade."""
    return ec_advantage(rng, d, tags=TAGS + ["advantage"])


_PRODUCTS = ["movie tickets", "bus rides", "coffee", "sneakers", "apples", "haircuts", "streaming plans", "gasoline",
             "textbooks", "pizza", "concert tickets", "bottled water"]


@retrying
def mi_elasticity(rng, d):
    """Price, income and cross-price elasticity of demand."""
    good = rng.choice(_PRODUCTS)
    if d == "easy":
        dp = rng.choice([5, 10, 20, 25])
        e = rng.choice([0.2, 0.25, 0.4, 0.5, 0.75, 0.8, 1.25, 1.5, 1.75, 2, 2.5, 3, 4])
        dq = dp * e
        if round(dq, 1) != dq or dq > 80:
            raise Degenerate("the percent change must print exactly")
        kind, other = ("elastic", "inelastic") if e > 1 else ("inelastic", "elastic")
        return nq(rng, f"When the price of {good} rises {dp}%, the quantity demanded falls {n(dq, 1)}%. What is the price "
                       f"elasticity of demand (in absolute value), and how is demand described?", f"{n(e)}; {kind}",
                  [(f"{n(1 / e)}; {other}", "Divide the percent change in quantity by the percent change in price, not the reverse."),
                   (f"{n(e)}; {other}", "Demand is elastic when the elasticity is above 1 and inelastic when it is below 1."),
                   (f"{n(1 / e)}; {kind}", "Divide the percent change in quantity by the percent change in price, not the reverse."),
                   (f"{n(abs(dq - dp), 1)}; {kind}", "Elasticity is a ratio of the two percent changes, not their difference.")],
                  sub="elasticity", tags=TAGS + ["price_elasticity"],
                  why=f"{n(dq, 1)}% ÷ {dp}% = {n(e)}. That is {'above' if e > 1 else 'below'} 1, so demand is {kind}.")
    if d == "medium":
        e, dp = rng.choice([0.25, 0.4, 0.5, 0.8, 1.5, 2, 3]), rng.choice([10, 20])
        up = rng.random() < 0.5
        dq = e * dp
        rev = ("rises" if e < 1 else "falls") if up else ("falls" if e < 1 else "rises")
        opp = "falls" if rev == "rises" else "rises"
        qdir, pdir = ("falls", "raises") if up else ("rises", "cuts")
        return nq(rng, f"The price elasticity of demand for a firm's {good} is {n(e)}. If the firm {pdir} its price by {dp}%, "
                       f"what happens to the quantity demanded and to total revenue?",
                  f"Quantity {qdir} {n(dq, 1)}%, and total revenue {rev}",
                  [(f"Quantity {qdir} {n(dq, 1)}%, and total revenue {opp}", "Compare the two percent changes: revenue follows whichever is larger."),
                   (f"Quantity {qdir} {n(dp / e, 1)}%, and total revenue {rev}", "Multiply the price change by the elasticity; do not divide."),
                   (f"Quantity {qdir} {n(dp / e, 1)}%, and total revenue {opp}", "Multiply the price change by the elasticity; do not divide."),
                   (f"Quantity {qdir} {dp}%, and total revenue does not change", "That would be true only if the elasticity were exactly 1.")],
                  sub="elasticity", tags=TAGS + ["total_revenue"],
                  why=f"%ΔQ = {n(e)} × {dp}% = {n(dq, 1)}%. Demand is {'inelastic' if e < 1 else 'elastic'}, so the "
                      f"{'price' if e < 1 else 'quantity'} change dominates and revenue {rev}.")
    if rng.random() < 0.5:
        di, ei = rng.choice([5, 10, 20]), rng.choice([-2, -0.5, 0.2, 0.5, 1.5, 2, -1.5, -0.2])
        dq = ei * di
        kind, other = ("a normal good", "an inferior good") if ei > 0 else ("an inferior good", "a normal good")
        return nq(rng, f"When consumers' incomes rise {di}%, the quantity of good X demanded {'rises' if dq > 0 else 'falls'} "
                       f"{n(abs(dq), 1)}%. What is the income elasticity of demand, and what kind of good is this?",
                  f"{_signed(ei)}; {kind}",
                  [(f"{_signed(ei)}; {other}", "A positive income elasticity marks a normal good; a negative one, an inferior good."),
                   (f"{_signed(1 / ei)}; {kind}", "Divide the percent change in quantity by the percent change in income."),
                   (f"{_signed(-ei)}; {other}", "Keep the sign: quantity and income moved in the " + ("same direction." if ei > 0 else "opposite direction.")),
                   (f"{_signed(1 / ei)}; {other}", "Divide the percent change in quantity by the percent change in income.")],
                  sub="elasticity", tags=TAGS + ["income_elasticity"],
                  why=f"{_signed(dq, 1)}% ÷ {di}% = {_signed(ei)}. The sign is {'positive' if ei > 0 else 'negative'}, so this is {kind}.")
    dp, ec = rng.choice([5, 10, 20]), rng.choice([-2, -0.5, -0.4, 0.25, 0.5, 1.5, -1.5, 0.4, 2])      # the names of real goods would give the kind away
    dq = ec * dp
    kind, other = ("substitutes", "complements") if ec > 0 else ("complements", "substitutes")
    return nq(rng, f"When the price of good X rises {dp}%, the quantity of good Y demanded {'rises' if dq > 0 else 'falls'} "
                   f"{n(abs(dq), 1)}%. What is the cross-price elasticity of demand, and how are the two goods related?",
              f"{_signed(ec)}; {kind}",
              [(f"{_signed(ec)}; {other}", "A positive cross-price elasticity marks substitutes; a negative one, complements."),
               (f"{_signed(1 / ec)}; {kind}", "Divide the percent change in quantity by the percent change in the other good's price."),
               (f"{_signed(-ec)}; {other}", "Keep the sign of the change in quantity."),
               (f"{_signed(1 / ec)}; {other}", "Divide the percent change in quantity by the percent change in the other good's price.")],
              sub="elasticity", tags=TAGS + ["cross_elasticity"],
              why=f"{_signed(dq, 1)}% ÷ {dp}% = {_signed(ec)}. The sign is {'positive' if ec > 0 else 'negative'}, so the goods are {kind}.")


@retrying
def mi_utility(rng, d):
    """Marginal utility per dollar and the utility-maximizing rule."""
    a, b = rng.choice([("tacos", "smoothies"), ("books", "games"), ("apples", "muffins"), ("songs", "movies"),
                       ("pens", "notebooks"), ("coffees", "bagels")])
    if d == "easy":
        price = rng.choice([2, 4, 5, 8, 10])
        per = rng.choice([3, 4, 6, 7, 7.5, 9, 12, 12.5, 15, 17.5])
        mu = per * price
        if mu != int(mu):
            raise Degenerate("utils come whole")
        mu = int(mu)
        return nq(rng, f"The next {a[:-1]} would give a consumer {mu} utils of satisfaction and costs ${price}. What is its "
                       f"marginal utility per dollar?", f"{per:g} utils per dollar",
                  [(f"{mu * price} utils per dollar", "Divide marginal utility by price; do not multiply."),
                   (f"{n(price / mu, 2)} utils per dollar", "Divide marginal utility by price, not price by marginal utility."),
                   (f"{mu - price} utils per dollar", "Divide marginal utility by price; do not subtract."),
                   (f"{mu} utils per dollar", "That is marginal utility; divide it by the price.")],
                  sub="consumer_choice", tags=TAGS + ["utility"], why=f"{mu} ÷ ${price} = {per:g} utils per dollar.")
    if d == "medium":
        pa, ra = rng.choice([(2, 12), (3, 10), (4, 9), (5, 8), (2, 15)])
        pb, rb = rng.choice([(6, 5), (8, 6), (10, 4), (12, 7), (9, 6)])
        equal = rng.random() < 0.25
        if equal:
            rb = ra
        if rng.random() < 0.5:          # either good may be named first
            a, b = b, a
        mua, mub = pa * ra, pb * rb     # a: cheaper, more utils per dollar; b: dearer, more utils per unit
        if mub <= mua:
            raise Degenerate("the dearer good must give more utils a unit, or 'buy the one with more utils' is no trap")
        first, second = (a, pa, mua), (b, pb, mub)
        if rng.random() < 0.5:
            first, second = second, first
        prompt = (f"A consumer is choosing between {first[0]} and {second[0]}. The next {first[0][:-1]} costs ${first[1]} "
                  f"and gives {first[2]} utils; the next {second[0][:-1]} costs ${second[1]} and gives {second[2]} utils. "
                  f"To get the most satisfaction from the budget, what should the consumer do?")
        more_a = f"Buy more {a} and fewer {b}, since {a} give {ra} utils per dollar and {b} give {rb}"
        more_b = f"Buy more {b} and fewer {a}, since the next {b[:-1]} gives {mub} utils and the next {a[:-1]} gives only {mua}"
        same = "Keep the present mix, since each good gives the same utils per dollar"
        swap = f"Buy more {b} and fewer {a}, since {b} cost more, and a good that costs more must be worth more"
        halves = ("Spend the same amount on each good, since that balances the budget",
                  "What should be equal is the utils that the last dollar brings, not the dollars spent on each good.")
        if equal:
            return nq(rng, prompt, same,
                      [(more_b, "Compare utils per dollar, not utils per unit."), (swap, "A higher price does not mean more satisfaction per dollar."),
                       (f"Buy more {a} and fewer {b}, since {a} cost less", "The cheaper good is the better buy only if it gives more utils per dollar."), halves],
                      sub="consumer_choice", tags=TAGS + ["utility"],
                      why=f"{mua} ÷ {pa} = {ra} and {mub} ÷ {pb} = {rb} utils per dollar. They are equal, so no change can help.")
        return nq(rng, prompt, more_a,
                  [(more_b, "Compare utils per dollar, not utils per unit."), (same, f"{ra} and {rb} utils per dollar are not equal."),
                   (swap, "A higher price does not mean more satisfaction per dollar."), halves],
                  sub="consumer_choice", tags=TAGS + ["utility"],
                  why=f"{mua} ÷ {pa} = {ra} utils per dollar for {a}; {mub} ÷ {pb} = {rb} for {b}. Spend more where a dollar buys more utility.")
    pa, per = rng.choice([2, 4, 5, 8]), rng.choice([4, 5, 6, 8, 10])
    pb = rng.choice([x for x in (3, 6, 10, 12) if x != pa])
    mua, mub = pa * per, pb * per
    return nq(rng, f"A consumer is maximizing utility. The last {a[:-1]} bought cost ${pa} and gave {mua} utils. If {b} cost "
                   f"${pb} each, how many utils did the last {b[:-1]} give?", f"{mub} utils",
              [(f"{mua} utils", "Utils per dollar are equal across goods, not utils per unit."),
               (f"{n(mua * pa / pb, 1)} utils", "Set marginal utility per dollar equal: MU of the second good = (MU ÷ price of the first) × its own price."),
               (f"{per} utils", "That is the utils per dollar; multiply by the price of the second good."),
               (f"{mua + pb} utils", "Use the equal-utils-per-dollar condition.")],
              sub="consumer_choice", tags=TAGS + ["utility"],
              why=f"At the optimum, MU ÷ price is equal: {mua} ÷ {pa} = {per} utils per dollar, so the last {b[:-1]} gave {per} × {pb} = {mub} utils.")


@retrying
def mi_surplus(rng, d):
    """Consumer surplus, tax burden and deadweight loss."""
    if d == "easy":
        price = rng.choice([20, 30, 40, 50, 60])
        gaps = rng.sample([-15, -8, -5, 4, 6, 10, 15, 20, 25], 4)
        if all(g < 0 for g in gaps):
            gaps[0] = 12
        wtp = sorted((price + g for g in gaps), reverse=True)
        buyers = [w for w in wtp if w >= price]
        cs = sum(w - price for w in buyers)
        item = rng.choice(["a concert ticket", "a used textbook", "a haircut", "a sweater", "a video game"])
        wrong = [(money(sum(buyers)), "That is what the buyers are willing to pay; subtract what they actually pay."),
                 (money(sum(wtp) - 4 * price) if 0 < sum(wtp) - 4 * price != cs else money(cs + price), "Count only those who buy: people who value the good below the price do not buy it."),
                 (money(len(buyers) * price), "That is what the buyers spend, not their surplus."),
                 (money(wtp[0] - price) if len(buyers) > 1 else money(wtp[0]), "Add the surplus of every buyer."),
                 (money(sum(wtp)), "That is what all four are willing to pay; count only buyers, and subtract what they pay.")]
        if len({w for w, _ in wrong} - {money(cs)}) < 4:        # one buyer whose surplus equals the price
            return mi_surplus(rng, d)
        return nq(rng, f"Four people are each willing to pay at most ${wtp[0]}, ${wtp[1]}, ${wtp[2]} and ${wtp[3]} for {item}. "
                       f"If the price is ${price}, what is the total consumer surplus?", money(cs), wrong,
                  sub="surplus", tags=TAGS + ["consumer_surplus"],
                  why="Buyers are those willing to pay at least the price. Surplus = " +
                      " + ".join(f"({w} − {price})" for w in buyers) + f" = {money(cs)}.")
    tax = rng.choice([2, 3, 4, 5, 6, 10])
    if d == "medium":
        tax = rng.choice([3, 4, 5, 6, 10])                  # $2 can only be split evenly
    buyer = rng.choice([x for x in range(1, tax) if x != tax - x] or [1])
    p0 = rng.choice([10, 12, 20, 25, 40])
    q0 = rng.choice([500, 800, 1000, 1200, 2000])
    q1 = q0 - rng.choice([x for x in (100, 200, 300, 400) if 2 * x != q0])
    if d == "medium":
        mine, theirs = tax - buyer, buyer                   # the sellers' share and the buyers'
        part, slip = rng.choice([(mine * q1, "Revenue is the whole tax per unit times the quantity sold, not the sellers' part of it."),
                                 (tax * q0, "Revenue counts the units sold after the tax, not before.")])
        if mine == theirs:
            raise Degenerate("the two shares must differ")
        return nq(rng, f"A ${tax} per-unit tax on a good raises the price buyers pay from ${p0} to ${p0 + buyer}, and {q1:,} "
                       f"units are sold with the tax, down from {q0:,}. How much of the tax do sellers bear per unit, and how much revenue "
                       f"does the tax raise?", f"${tax - buyer} per unit; {money(tax * q1)}",
                  [(f"${theirs} per unit; {money(tax * q1)}", f"${theirs} is the buyers' share: the rise in the price they pay. Sellers bear the rest of the tax."),
                   (f"${mine} per unit; {money(part)}", slip),
                   (f"${theirs} per unit; {money(part)}", f"${theirs} is the buyers' share. {slip}"),
                   (f"${tax} per unit; {money(theirs * q1)}", f"Buyers bear part of the tax through the higher price, and revenue is the whole ${tax} on each unit sold.")],
                  sub="taxes", tags=TAGS + ["tax_incidence"],
                  why=f"Buyers pay ${buyer} more, so sellers bear ${tax} − ${buyer} = ${tax - buyer}. Revenue = ${tax} × {q1:,} = {money(tax * q1)}.")
    dwl = tax * (q0 - q1) / 2
    return nq(rng, f"A ${tax} per-unit tax on a good reduces the quantity sold from {q0:,} to {q1:,} units. With straight-line "
                   f"supply and demand curves, what is the deadweight loss of the tax?", money(dwl),
              [(money(tax * (q0 - q1)), "The loss is a triangle: take half of base times height."),
               (money(tax * q1), "That is the tax revenue, which is transferred, not lost."),
               (money(tax * q0 / 2), "Use the fall in quantity as the base of the triangle, not the original quantity."),
               (money(tax * q1 / 2), "Use the fall in quantity as the base of the triangle, not the quantity still sold.")],
              sub="taxes", tags=TAGS + ["deadweight_loss"],
              why=f"½ × tax × fall in quantity = ½ × {tax} × ({q0:,} − {q1:,}) = {money(dwl)}.")


@retrying
def mi_costs(rng, d):
    """Average and marginal cost, profit and the shutdown decision."""
    thing = rng.choice(["chairs", "lamps", "backpacks", "candles", "mugs", "T-shirts"])
    q = rng.choice([50, 100, 200, 400])
    fc = q * rng.choice([5, 8, 10, 12, 15, 20, 30])         # so that no mug costs $88 to make
    avc = rng.choice([x for x in (5, 8, 10, 15, 20) if x * q != fc])
    tc = fc + avc * q
    if d == "easy":
        ask, right, why = rng.choice([
            ("average variable cost", avc, f"Variable cost = {tc:,} − {fc:,} = {tc - fc:,}. {tc - fc:,} ÷ {q} = {cash(avc)}."),
            ("average total cost", tc / q, f"{tc:,} ÷ {q} = {cash(tc / q)}."),
            ("average fixed cost", fc / q, f"{fc:,} ÷ {q} = {cash(fc / q)}.")])
        vals = {"average variable cost": avc, "average total cost": tc / q, "average fixed cost": fc / q}
        notes = {"average variable cost": "That is average variable cost.", "average total cost": "That is average total cost.",
                 "average fixed cost": "That is average fixed cost."}
        return nq(rng, f"A firm produces {q} {thing} at a total cost of ${tc:,}, of which ${fc:,} is fixed cost. What is its {ask}?",
                  cash(right),
                  [(cash(v), notes[k]) for k, v in vals.items() if k != ask] +
                  [(cash(tc - fc if ask != 'average fixed cost' else fc), "Divide by the number of units to get an average."),
                   (cash(right * 2), "Divide the right cost by the quantity produced.")],
                  sub="costs", tags=TAGS + ["average_cost"], why=why)
    if d == "medium":
        if rng.random() < 0.5:
            k, mc = rng.choice([10, 20, 50]), rng.choice([12, 18, 24, 30, 45])
            tc2 = tc + mc * k
            return nq(rng, f"A firm's total cost is ${tc:,} when it makes {q} {thing} and ${tc2:,} when it makes {q + k}. What is "
                           f"the marginal cost of each of the additional {thing}?", f"${n(mc)}",
                      [(cash(tc2 / (q + k)), "That is average total cost at the higher output."),
                       (f"${n(tc2 - tc)}", f"That is the added cost of all {k} units; divide by {k}."),
                       (cash(tc / q), "That is average total cost at the lower output."),
                       (cash((tc2 - tc) / (q + k)), "Divide the change in cost by the change in output, not by total output."),
                       (cash((tc2 - tc) / q), "Divide the change in cost by the change in output, not by the original output.")],
                      sub="costs", tags=TAGS + ["marginal_cost"],
                      why=f"Change in cost ÷ change in output = ({tc2:,} − {tc:,}) ÷ {k} = ${n(mc)}.")
        atc = tc / q
        price = atc + rng.choice([-6, -3, 4, 5, 10])
        profit = (price - atc) * q
        word = "profit" if profit > 0 else "loss"
        return nq(rng, f"A firm sells {q} {thing} at {cash(price)} each. Its average total cost at that output is {cash(atc)}. What "
                       f"is its economic profit or loss?", f"a {word} of {money(abs(profit))}",
                  [(f"a {'loss' if word == 'profit' else 'profit'} of {money(abs(profit))}", "Compare price with average total cost to see the sign."),
                   (f"a profit of {money(price * q)}", "That is total revenue; subtract total cost."),
                   (f"a {word} of {money(abs(price - atc))}", "That is the profit or loss per unit; multiply by the quantity."),
                   (f"a loss of {money(atc * q)}", "That is total cost; compare it with total revenue.")],
                  sub="costs", tags=TAGS + ["profit"],
                  why=f"(Price − ATC) × quantity = ({n(price)} − {n(atc)}) × {q} = {_signed(profit)}, a {word} of {money(abs(profit))}.")
    atc = avc + fc / q
    case = rng.choice(["profit", "operate", "shutdown"])
    if case == "profit":
        price = atc + rng.choice([2, 5, 10])
    elif case == "operate":
        price = avc + (atc - avc) * rng.choice([0.2, 0.4, 0.6, 0.8])
    else:
        price = avc - rng.choice([1, 2, 3])
    prompt = (f"The market price is {cash(price)}. A perfectly competitive firm's marginal cost reaches that price at {q} {thing}. At that "
              f"output its average total cost is {cash(atc)} and its average variable cost is {cash(avc)}. What should the firm do in "
              f"the short run?")
    nothing = (f"Shut down, and lose nothing", "Fixed cost must be paid in the short run even with no output.")
    loss = (atc - price) * q
    stay = f"Produce, and take a loss of {money(abs(loss))}, which is less than its fixed cost of {money(fc)}"
    shut = f"Shut down, and lose only its fixed cost of {money(fc)}"
    gain = f"Produce, and earn an economic profit of {money(abs(loss))}"
    if case == "profit":
        return nq(rng, prompt, gain,
                  [(f"Produce, and earn an economic profit of {money((price - avc) * q)}", "Profit per unit is price minus average total cost, not average variable cost."),
                   (shut, "Price is above average total cost, so the firm earns a profit by producing."),
                   (f"Produce, and take a loss of {money(abs(loss))}", "Price is above average total cost, so there is a profit, not a loss."), nothing],
                  sub="costs", tags=TAGS + ["shutdown"],
                  why=f"Price ({cash(price)}) is above ATC ({cash(atc)}). Profit = ({n(price)} − {n(atc)}) × {q} = {money(abs(loss))}.")
    if case == "operate":
        return nq(rng, prompt, stay,
                  [(shut, f"Shutting down would lose {money(fc)}, more than the loss from producing."),
                   (f"Produce, and earn an economic profit of {money((price - avc) * q)}", "Price is below average total cost, so the firm is losing money."),
                   (f"Shut down, and lose {money(abs(loss))}", f"That is the loss from producing. A firm that shuts down still owes its whole fixed cost, {money(fc)}."), nothing],
                  sub="costs", tags=TAGS + ["shutdown"],
                  why=f"Price is below ATC but above AVC ({cash(avc)}). Producing loses ({n(atc)} − {n(price)}) × {q} = {money(abs(loss))}; "
                      f"shutting down would lose the fixed cost, {money(fc)}.")
    return nq(rng, prompt, shut,
              [(f"Produce, and take a loss of {money(abs(loss))}, which is less than its fixed cost of {money(fc)}", f"That loss is larger than the fixed cost of {money(fc)}."),
               (f"Produce, and take a loss of {money((avc - price) * q)}", "Loss from producing is (ATC − price) × quantity."), nothing,
               (f"Shut down, and lose {money(abs(loss))}", "That is the loss from producing. A firm that makes nothing pays no variable cost.")],
              sub="costs", tags=TAGS + ["shutdown"],
              why=f"Price ({cash(price)}) is below AVC ({cash(avc)}), so each unit made adds to the loss. Producing would lose "
                  f"{money(abs(loss))}; shutting down loses only the fixed cost, {money(fc)}.")


@retrying
def mi_mrp(rng, d):
    """Marginal revenue product, hiring and the least-cost rule."""
    thing = rng.choice(["shirts", "pies", "kites", "baskets", "candles", "birdhouses"])
    price = rng.choice([4, 5, 8, 10, 20])
    if d == "easy":
        mp = rng.choice([3, 5, 6, 8, 12, 15])
        return nq(rng, f"Hiring one more worker would raise a firm's output by {mp} {thing} a day. The firm sells {thing} in a "
                       f"competitive market for ${price} each. What is that worker's marginal revenue product?",
                  f"{money(mp * price)} a day",
                  [(f"{money(mp)} a day", "Multiply the added output by the price of the product."),
                   (f"{money(price)} a day", "That is the price of one unit; multiply by the worker's added output."),
                   (f"{cash(price / mp)} a day", "Multiply marginal product by price; do not divide."),
                   (f"{money(mp + price)} a day", "Multiply; do not add.")],
                  sub="factor_markets", tags=TAGS + ["mrp"], why=f"MRP = marginal product × price = {mp} × ${price} = {money(mp * price)}.")
    if d == "medium":
        mps = sorted(rng.sample([2, 4, 5, 6, 8, 10, 12, 14, 16, 18], 6), reverse=True)
        cut = rng.choice([2, 3, 4])                       # the wage falls between two workers, never on one
        wage = price * (mps[cut - 1] + mps[cut]) / 2
        hire = sum(1 for m in mps if m * price >= wage)
        few = "The next worker would still add more to revenue than the wage."
        many = f"Worker {hire + 1} would add {money(mps[hire] * price)} to revenue, less than the wage."
        picks = spread(rng, hire, f"{hire}", [(v, f"{v}", few if v < hire else many)
                                              for v in (hire - 1, hire + 1, hire - 2, hire + 2, hire - 3, hire + 3, hire + 4, hire - 4)
                                              if 0 <= v <= 6])
        return text(rng, f"A firm sells {thing} for ${price} each. Its first six workers would add {mps[0]}, {mps[1]}, {mps[2]}, "
                         f"{mps[3]}, {mps[4]} and {mps[5]} {thing} a day, in that order. If the wage is {cash(wage)} a day, how "
                         f"many workers should it hire?", f"{hire}", picks,
                    sub="factor_markets", tags=TAGS + ["hiring"],
                    why="MRP = marginal product × price: " + ", ".join(money(m * price) for m in mps) +
                        f". Workers whose MRP is at least {cash(wage)}: {hire}.")
    pl, pk = rng.choice([10, 20, 25, 40]), rng.choice([50, 80, 100, 120])
    per = rng.choice([2, 3, 4, 5, 6])
    mpl, mpk = per * pl, per * pk
    if rng.random() < 0.5:
        return nq(rng, f"A firm is producing its output at the lowest possible cost. Labor costs ${pl} an hour, and the last "
                       f"hour of labor added {mpl} units of output. Machines rent for ${pk} an hour. How much output did the "
                       f"last machine-hour add?", f"{mpk} units",
                  [(f"{mpl} units", "Output per dollar is equal across inputs, not output per hour."),
                   (f"{n(mpl * pl / pk, 1)} units", "Find labor's output per dollar, then multiply by the machine's price."),
                   (f"{per} units", "That is the output per dollar; multiply it by the machine's price."),
                   (f"{mpl + pk} units", "Use the equal-output-per-dollar condition.")],
                  sub="factor_markets", tags=TAGS + ["least_cost"],
                  why=f"At lowest cost, marginal product per dollar is equal: {mpl} ÷ {pl} = {per}, so the last machine-hour added "
                      f"{per} × {pk} = {mpk} units.")
    return nq(rng, f"A firm is producing its output at the lowest possible cost. Machines rent for ${pk} an hour, and the last "
                   f"machine-hour added {mpk} units of output. The last hour of labor added {mpl} units. What is the wage?",
              f"${pl} an hour",
              [(f"${pk} an hour", "Output per dollar is equal across inputs; the prices need not be."),
               (f"{cash(pk * mpk / mpl)} an hour", "Divide labor's marginal product by the machine's output per dollar."),
               (f"${per} an hour", "That is the output per dollar, not the wage."),
               (f"{cash(mpl / pk)} an hour", "Divide labor's marginal product by the output per dollar that machines give.")],
              sub="factor_markets", tags=TAGS + ["least_cost"],
              why=f"Machines give {mpk} ÷ {pk} = {per} units per dollar. Labor must give the same, so the wage is {mpl} ÷ {per} = ${pl}.")


TOPICS = [
    _t("mic_basics", "Basic Economic Concepts", BASICS_INTRO, BASICS, extra=[mi_advantage, mg_ppc]),
    _t("mic_markets", "Supply, Demand & Market Outcomes",
       "A market price balances what buyers want with what sellers offer. Keep a shift of a curve apart from a movement "
       "along it, and measure what a market gains or loses in surplus.", """
normal good | a good for which demand rises when consumers' incomes rise | As a family's income grows, it buys more restaurant meals. | Sales of new cars climb in years when household incomes are rising. | shifts
inferior good | a good for which demand falls when consumers' incomes rise | When a student graduates and earns more, she buys fewer packets of instant noodles. | Bus ridership falls in a city as residents become wealthy enough to buy cars. | shifts
substitute goods | two goods for which a higher price of one raises the demand for the other | When the price of butter rises, shoppers buy more margarine. | A fare increase on trains leads more commuters to take the bus. | shifts
complementary goods | two goods for which a higher price of one lowers the demand for the other | When printers get more expensive, fewer ink cartridges are sold. | A rise in the price of hot dogs reduces sales of hot dog buns. | shifts
change in quantity demanded | a movement along a demand curve caused by a change in the good's own price | A store cuts the price of jeans, and customers buy more pairs. | Buyers respond to a higher ticket price by purchasing fewer tickets, with nothing else changed. | shifts
change in demand | a shift of the whole demand curve caused by something other than the good's own price | A health report praising blueberries makes people want more of them at every price. | A growing population in a town raises the number of apartments wanted at each rent. | shifts
consumer surplus | the difference between what buyers are willing to pay for a good and what they actually pay | A fan who would have paid $100 for a ticket buys it for $60 and counts a $40 gain. | The area below the demand curve and above the market price measures the gain to buyers. | welfare
producer surplus | the difference between the price sellers receive for a good and the lowest price they would have accepted | A farmer willing to sell corn for $3 a bushel receives $5. | The area above the supply curve and below the market price measures the gain to sellers. | welfare
deadweight loss | the reduction in total surplus that occurs when a market trades more or less than the efficient quantity | A tax on rides stops some trips that both driver and passenger valued at more than their cost. | A triangle on a graph shows the gains from trade that vanish when the quantity sold is cut. | welfare
total surplus | the sum of the gains that buyers and sellers together receive from trading in a market | Buyers come out $300 ahead and sellers $200 ahead from a day's trading in a market, $500 in all. | The area between the demand and supply curves, out to the quantity traded, measures the whole gain from trade. | welfare
price ceiling | a legal maximum price | A city forbids landlords to charge more than $1,000 a month, and apartments become hard to find. | During a fuel crisis a law caps what stations may charge per gallon, and long lines form. | policy
price floor | a legal minimum price | A law forbids paying workers less than $15 an hour. | The government guarantees that wheat will not sell for less than $6 a bushel, and unsold grain piles up. | policy
tax incidence | the division of the burden of a tax between buyers and sellers | A $1 tax on a pack of gum raises the price buyers pay by 70 cents and lowers what sellers keep by 30 cents. | Economists find that workers bear most of a payroll tax even though employers send in the money. | policy
""", extra=[mi_surplus, mg_equilibrium, mg_shift, mg_tax]),
    _t("mic_elasticity", "Elasticity & Consumer Choice",
       "Elasticity measures how strongly buyers or sellers respond to a change. Consumer choice explains the demand "
       "curve itself: people spend where the next dollar buys the most satisfaction.", """
price elasticity of demand | a measure of how strongly the quantity demanded responds to a change in price | A study finds that a 10% rise in the price of movie tickets cuts attendance by 15%. | A firm estimates what share of its customers it would lose for each 1% added to its price. | elasticity
elastic demand | demand for which the percentage change in quantity is larger than the percentage change in price | A café raises its coffee price 5% and sells 20% fewer cups. | A small discount on a brand of cereal with many close substitutes produces a large jump in sales. | elasticity
inelastic demand | demand for which the percentage change in quantity is smaller than the percentage change in price | The price of insulin rises by half, and patients buy almost the same amount. | Gasoline prices rise 30% and drivers cut their purchases by only 5%. | elasticity
perfectly inelastic demand | demand for which the quantity demanded does not change at all when the price changes | A patient buys the same dose of a life-saving drug whatever it costs. | A graph shows a vertical demand curve. | elasticity
perfectly elastic demand | demand for which buyers will purchase any quantity at one price and nothing at any higher price | A wheat farmer who asks a cent more than the market price sells nothing at all. | A graph shows a horizontal demand curve. | elasticity
unit elastic demand | demand for which the percentage change in quantity equals the percentage change in price | A shop raises its price 5%, sells 5% fewer units, and takes in almost exactly what it did before. | A 2% price cut raises the quantity sold by 2%, and total revenue barely moves. | elasticity
total revenue test | a method of judging elasticity by whether a price change moves total revenue in the same or the opposite direction | A theater cuts prices, takes in more money overall, and concludes that its customers are sensitive to price. | A firm raises its price, sees its receipts rise, and infers that buyers respond weakly to price. | elasticity
income elasticity of demand | a measure of how strongly the quantity demanded responds to a change in consumers' incomes | Researchers find that a 10% rise in income raises the number of flights people take by 15%. | A negative value of a measure shows that people buy less of a good as they grow richer. | elasticity
cross-price elasticity of demand | a measure of how strongly the quantity demanded of one good responds to a change in the price of another | A 10% rise in the price of coffee raises tea sales by 4%. | A negative value of a measure shows that two goods are used together. | elasticity
price elasticity of supply | a measure of how strongly the quantity supplied responds to a change in price | When rents rise 20%, the number of apartments offered rises only 2% in the first year. | A bakery with idle ovens can raise output quickly when bread prices rise. | elasticity
utility | the satisfaction a consumer gets from consuming a good or service | A hiker gets more enjoyment from a cold drink than from a warm one. | Economists assign numbers to the pleasure a consumer gets from pizza. | choice
marginal utility | the additional satisfaction from consuming one more unit of a good | A consumer asks how much extra pleasure one more song download would give. | A second cup of coffee adds 12 units of satisfaction to a morning. | choice
law of diminishing marginal utility | the principle that each additional unit of a good consumed adds less satisfaction than the one before | The first glass of water on a hot day is wonderful, and the fourth is barely wanted. | A buffet customer enjoys each successive plate less. | choice
utility-maximizing rule | the principle that a consumer does best when the last dollar spent on each good yields the same additional satisfaction | A shopper shifts spending from apples to oranges until the extra enjoyment per dollar is equal for both. | A consumer buys first the good with the highest ratio of added satisfaction to price. | choice
""", extra=[mi_elasticity, mi_utility]),
    _t("mic_production", "Output & Cost Curves",
       "In the short run a firm is stuck with its plant and can change only inputs such as labor. In the long run "
       "everything can change, including the size of the firm itself.", """
short run | a period in which at least one input, such as plant size, cannot be changed | A restaurant can hire more servers this month but cannot enlarge its dining room. | A factory facing a surge of orders can add shifts but not machines. | time
long run | a period in which a firm can change all of its inputs | Over several years a retailer can build new stores or close old ones. | A firm planning five years ahead treats even its factory size as a choice. | time
total product | the entire quantity of output a firm produces with a given set of inputs | Five workers in a shop turn out 200 shirts a day. | A table lists the output of a farm for each number of workers employed. | product
average product | output per unit of an input | Five workers make 200 shirts, or 40 shirts each. | A farm divides its harvest by the number of workers to see what each produced. | product
total revenue | the price of a good multiplied by the quantity sold | A stand sells 300 cups of lemonade at $2 each and takes in $600. | An accountant adds up a firm's receipts from all its sales in a month. | cost
total cost | the sum of a firm's fixed and variable costs | A firm pays $4,000 in rent and $6,000 in wages and materials, or $10,000 in all. | A table adds the overhead to the spending on labor at each level of output. | cost
average fixed cost | fixed cost divided by the quantity of output | A $1,000 lease spread over 100 units comes to $10 a unit, and over 200 units to $5. | A curve falls continuously as output rises, because overhead is spread over more units. | cost
average variable cost | variable cost divided by the quantity of output | A firm spends $3,000 on labor and materials to make 600 units, or $5 each. | A competitive firm shuts down if the price falls below the lowest point of this curve. | cost
break-even price | the price equal to the minimum of average total cost, at which a firm earns zero economic profit | At $12 a unit a firm's revenue exactly covers all its costs, including opportunity costs. | A firm earns a profit at any price above the lowest point of its cost-per-unit curve and a loss below it. | cost
returns to scale | the change in output that results when all inputs are increased in the same proportion | A firm doubles its workers, machines and floor space and measures what happens to output. | Analysts ask whether tripling every input more than triples production. | scale
constant returns to scale | the condition in which long-run average cost stays the same as a firm grows | A firm doubles all its inputs, its output doubles, and its cost per unit does not change. | Over a wide range of sizes, large and small firms in an industry have the same cost per unit. | scale
minimum efficient scale | the smallest output at which a firm reaches its lowest long-run average cost | A steel mill must produce two million tons a year before its cost per ton stops falling. | Small firms cannot survive in an industry where costs keep falling until output is very large. | scale
"""),
    _t("mic_costs", "Production & Costs",
       "A firm's costs come from how its output responds to added inputs. Sort every cost three ways: fixed or variable, "
       "total or average or marginal, paid in money or given up.", """
marginal product | the additional output produced by one more unit of an input | Hiring a fourth worker raises a bakery's output from 90 to 110 loaves. | A farm adds one more tractor and harvests 50 more tons. | production
law of diminishing marginal returns | the principle that, with other inputs fixed, each additional unit of an input eventually adds less output than the one before | In a small kitchen, the fifth cook adds fewer meals than the fourth because they get in each other's way. | Adding more and more fertilizer to one field raises the harvest by smaller and smaller amounts. | production
fixed cost | a cost that does not change with the quantity of output produced | A restaurant pays $4,000 a month in rent whether it serves 10 meals or 10,000. | A factory's insurance premium is the same in a busy month as in a slow one. | costs
variable cost | a cost that changes with the quantity of output produced | A bakery's flour bill doubles when it bakes twice as many loaves. | A delivery firm's fuel spending rises with each extra route. | costs
marginal cost | the additional cost of producing one more unit of output | Making a 101st bicycle raises a firm's total cost from $9,000 to $9,070. | An airline asks what one more passenger on a half-empty flight adds to its expenses. | costs
average total cost | total cost divided by the quantity of output | A firm spends $10,000 to make 500 chairs, or $20 a chair. | A U-shaped curve on a graph shows cost per unit falling and then rising as output grows. | costs
explicit cost | a cost that requires a payment of money | A shop owner pays wages, rent and the electric bill. | An accountant records the checks a firm writes to its suppliers. | profit
implicit cost | the opportunity cost of using resources the firm already owns, for which no payment is made | A shop owner gives up the $50,000 salary she could earn working elsewhere. | A farmer uses land he owns instead of renting it out for $10,000 a year. | profit
accounting profit | total revenue minus the costs that require a money payment | A firm takes in $200,000 and pays out $150,000 in wages, rent and materials, reporting $50,000. | A tax return shows revenue less the bills actually paid. | profit
economic profit | total revenue minus all opportunity costs, both paid and unpaid | After subtracting her paid bills and the salary she gave up, an owner finds she earned nothing extra. | A firm's books show $50,000 earned, but the owner could have made $60,000 elsewhere, so she is $10,000 behind. | profit
economies of scale | the fall in long-run average cost as a firm increases its size | A carmaker's cost per car falls as it builds a larger plant and buys parts in bulk. | A large brewery produces each bottle more cheaply than a small one can. | scale
diseconomies of scale | the rise in long-run average cost as a firm becomes very large | A company grows so large that layers of management slow decisions and cost per unit rises. | After a merger, coordination becomes so difficult that each unit costs more to make. | scale
""", extra=[mi_costs, mg_lratc]),
    _t("mic_competition", "Perfect Competition",
       "In perfect competition no firm can influence the price. The model shows how a firm chooses output, when it "
       "should shut down, and why profits disappear in the long run.", """
perfect competition | a market with many sellers of an identical product and easy entry and exit | Thousands of farmers sell the same grade of wheat, and none can affect its price. | Any seller who charges a cent above the market price loses every customer. | structure
price taker | a firm that must accept the market price because it is too small to influence it | A corn farmer sells at whatever price the commodity exchange reports. | A firm's demand curve is a horizontal line at the going price. | structure
short-run supply curve | the portion of a competitive firm's marginal cost curve that lies above average variable cost | A graph shows how many units a firm offers at each price, starting from the lowest price that covers its variable costs. | As the market price rises, a farm moves up its marginal cost curve and sells more. | structure
marginal revenue | the additional revenue from selling one more unit of output | Selling a sixth lamp raises a store's receipts from $250 to $290. | For a wheat farmer, each extra bushel sold brings in exactly the market price. | decisions
profit-maximizing rule | the principle that a firm should produce the quantity at which marginal revenue equals marginal cost | A firm expands output until the revenue from one more unit just equals the cost of making it. | A bakery stops adding loaves when the next loaf would cost more to make than it would sell for. | decisions
shutdown rule | the principle that a firm should stop producing in the short run when price is below average variable cost | A resort closes for the winter because ticket sales would not even cover its staff and supplies. | A firm losing money keeps operating because its revenue still covers its wages and materials, though not its rent. | decisions
sunk cost | a cost that has already been paid and cannot be recovered | A firm ignores the $1 million it already spent on research when deciding whether to continue a project. | A moviegoer who dislikes a film leaves, since the ticket price is gone either way. | decisions
normal profit | the minimum return needed to keep a firm's resources in their current use, equal to zero economic profit | An owner earns exactly what she could have made in her next-best line of work. | A firm covers all its costs, including the owner's forgone salary, with nothing left over. | longrun
long-run equilibrium | the state of a competitive market in which firms earn zero economic profit and none wishes to enter or leave | After new farms enter and the price falls, every farm just covers its costs. | Price equals the minimum of average total cost, and the number of firms stops changing. | longrun
free entry and exit | the ability of firms to join or leave a market without barriers | Profits in food trucks attract new trucks until the profits are competed away. | Losses in a crowded market lead some firms to close, which raises the price for those that remain. | longrun
allocative efficiency | the production of the quantity at which price equals marginal cost | A market produces every unit that buyers value at least as much as it costs to make. | Resources go to the goods people want most, with price equal to the cost of the last unit. | efficiency
productive efficiency | the production of output at the lowest possible average total cost | In the long run competitive firms operate at the bottom of their cost-per-unit curves. | A plant produces each unit as cheaply as technology allows. | efficiency
""", extra=[mg_firm]),
    _t("mic_imperfect", "Imperfect Competition",
       "Most firms have some power over price. Compare the market structures by the number of sellers, how different "
       "their products are, and how hard it is for a new firm to enter.", """
monopoly | a market with a single seller of a product that has no close substitutes | One company owns the only water system serving a town. | A drug maker holds the sole patent on a medicine with no alternatives. | structures
barrier to entry | an obstacle that keeps new firms from joining a market | A patent prevents rivals from making a product for twenty years. | Building a rival railroad would cost so much that no competitor tries. | structures
natural monopoly | an industry in which one firm can supply the whole market at a lower average cost than two or more firms could | Laying a second set of power lines through a city would double the cost with no gain. | Average cost keeps falling over the entire range of market demand. | structures
price discrimination | the practice of charging different customers different prices for the same good when costs do not differ | A cinema charges seniors and students less than other adults for the same seat. | An airline sells neighboring seats on one flight at very different fares. | structures
perfect price discrimination | the practice of charging each buyer the highest price that buyer is willing to pay | A seller who knows every customer's limit charges each one exactly that amount, leaving buyers no surplus at all. | A monopolist sells every unit worth more than its marginal cost, each at its own price, so no deadweight loss remains. | structures
monopolistic competition | a market with many sellers of differentiated products and easy entry | Dozens of restaurants in a city each offer a slightly different menu and atmosphere. | Hair salons compete on style and location, and new ones open freely. | structures
product differentiation | the effort to make a product seem different from competitors' through features, quality or branding | A cereal maker advertises a new shape and mascot to stand out on the shelf. | Two sneakers made in the same factory sell at different prices because of their logos. | structures
excess capacity | the production of less output than the quantity that would minimize average total cost | A café could serve more customers at a lower cost per cup but lacks the demand to do so. | In the long run each of a town's many pizza shops operates on the downward-sloping part of its cost curve. | structures
oligopoly | a market dominated by a few large, interdependent sellers | Four airlines carry most of a country's passengers and watch one another's fares closely. | Three companies make nearly all of a nation's breakfast cereal. | strategy
cartel | a group of producers that agree to restrict output and raise prices | Oil-exporting countries meet to set production quotas for each member. | Rival firms secretly agree on a price and divide the market among themselves. | strategy
game theory | the study of how people or firms choose strategies when the outcome depends on what others choose | Economists use a payoff matrix to analyze whether two firms will advertise. | A firm considers how its rival will respond before cutting its price. | strategy
dominant strategy | a choice that gives a player the best outcome whatever the other player does | Whether or not its rival advertises, a firm earns more by advertising. | A prisoner does better by confessing no matter what his partner chooses. | strategy
Nash equilibrium | an outcome in which no player can do better by changing strategy alone, given what the others are doing | Both firms charge a low price, and neither would gain by raising its price by itself. | Each of two rivals is making its best response to the other's choice. | strategy
""", extra=[mg_monopoly, mg_monopoly_cost, mg_moncomp, mg_payoff]),
    _t("mic_factors", "Factor Markets",
       "Firms are buyers in the markets for labor, land and capital. They hire an input as long as it adds more to "
       "revenue than to cost, so the demand for workers depends on the demand for what they make.", """
derived demand | the demand for an input that comes from the demand for the product it helps make | When home sales boom, builders hire more carpenters. | A fall in demand for print newspapers reduces the need for press operators. | demand
marginal revenue product | the additional revenue a firm earns by employing one more unit of an input | Hiring one more worker lets a shop sell five more shirts at $20 each, adding $100 to revenue. | A farm values an extra picker by the market value of the fruit that person would add. | demand
marginal factor cost | the additional cost to a firm of employing one more unit of an input | Hiring one more worker adds $90 a day to a firm's wage bill. | A large employer must raise pay for everyone to attract another worker, so the added expense exceeds the new wage. | demand
profit-maximizing hiring rule | the principle that a firm should employ an input up to the point where the revenue added by the last unit equals the cost it adds | A firm keeps hiring as long as an extra worker adds more to revenue than to cost. | A shop stops hiring when the next clerk would bring in $80 a day but cost $100. | demand
least-cost rule | the principle that a firm minimizes cost when the marginal product per dollar is equal for every input | A firm replaces some workers with machines until the extra output per dollar is the same for both. | A farm compares the output added per dollar of labor with that per dollar of fertilizer. | demand
wage taker | a firm that must pay the market rate for labor because it hires too small a share of workers to affect that rate | A small café pays the going rate for servers and can hire as many as it wants at that rate. | A firm's labor supply curve is a horizontal line at the market rate of pay. | supply
monopsony | a market with a single buyer of a resource | A mining company is the only employer in a remote town. | One hospital hires nearly all the nurses in a rural county and pays less than a competitive rate. | supply
human capital | the skills, education and experience that make a worker more productive | An engineer's degree raises the value of what she can produce. | A firm pays more for workers who have completed an apprenticeship. | supply
compensating differential | extra pay that makes up for unpleasant or risky working conditions | Workers on offshore oil rigs earn more than those doing similar work on land. | Night-shift nurses are paid a premium over day-shift nurses. | supply
economic rent | the payment to a resource above the minimum needed to keep it in its current use | A star athlete who would play for $1 million earns $30 million. | The owner of scarce downtown land earns far more than the land would bring in any other use. | supply
labor union | an organization of workers that bargains with employers over pay and conditions | Auto workers negotiate a contract together instead of one by one. | Teachers in a district vote to strike for higher salaries. | supply
minimum wage | a legal floor on the hourly pay employers may offer | A law bars employers from paying less than $15 an hour. | A government sets the lowest hourly rate, and some low-skill jobs are no longer offered. | supply
""", extra=[mi_mrp, mg_labor]),
    _t("mic_failure", "Market Failure & Government",
       "Markets fail when prices leave out costs or benefits that fall on others, or when no one can be charged for a "
       "good. Government can correct the price, supply the good itself, or change who gets what.", """
negative externality | a cost of an activity that falls on people who are not part of the transaction | A factory's smoke raises asthma rates in a nearby town. | Late-night noise from a bar keeps neighbors awake. | externalities
positive externality | a benefit of an activity that goes to people who are not part of the transaction | A vaccinated person lowers the risk of disease for those around her. | A homeowner's restored house raises the value of neighboring homes. | externalities
marginal social cost | the cost to the producer of one more unit plus any cost imposed on others | An analyst adds pollution damage to a steel mill's own cost of producing another ton. | A curve lies above the supply curve by the amount of harm each unit does to bystanders. | externalities
marginal social benefit | the benefit to the buyer of one more unit plus any benefit received by others | An analyst adds the gain to neighbors to a household's own benefit from planting a tree. | A curve lies above the demand curve by the value each unit gives to bystanders. | externalities
socially optimal quantity | the quantity at which the benefit of the last unit to all of society equals its cost to all of society | An analyst finds the output at which one more unit would cost everyone affected exactly what it is worth to them. | A market makes 900 tons of steel, but once the harm from its smoke is counted the best output is 700 tons. | externalities
Pigouvian tax | a tax on each unit of a good equal to the external cost it creates | A government charges polluters $50 for each ton of carbon they emit. | A city taxes plastic bags to make shoppers bear the cost of litter. | policy
subsidy | a government payment that encourages the production or purchase of a good | A state pays part of the cost of each home solar panel. | The government gives farmers a payment for every bushel they grow. | policy
public good | a good that is both nonrival and nonexcludable | National defense protects every resident, whether or not each has paid taxes. | A lighthouse guides all ships at once and cannot be kept from any of them. | goods
free rider | a person who benefits from a good without paying for it | A resident enjoys a neighborhood fireworks show but declines to contribute to its cost. | A listener tunes in to public radio every day and never donates. | goods
nonrival | describing a good that one person can use without reducing the amount available to others | One more listener to a radio broadcast takes nothing away from other listeners. | Many people can use the same mathematical formula at once. | goods
nonexcludable | describing a good that people cannot be prevented from using, even if they do not pay | Clean air cannot be withheld from residents who refuse to pay for it. | Fish in the open ocean can be caught by anyone with a boat. | goods
private good | a good that only one person can consume and that people who do not pay can be kept from using | A slice of pizza can be eaten by only one person, and the shop hands it only to those who pay. | A pair of jeans is worn by one person at a time and is sold only to paying customers. | goods
common resource | a resource that anyone may use but that is used up as people use it | Anyone may fish a lake, and every fish caught is one fewer for the others. | Ranchers graze as many cattle as they like on open land until the grass is gone. | goods
Lorenz curve | a graph showing the cumulative share of income received by each cumulative share of households | A diagram shows that the poorest 40% of households receive 12% of all income. | The farther a line on a graph bows away from the diagonal, the more unequal incomes are. | inequality
Gini coefficient | a number from 0 to 1 that measures the inequality of an income distribution | One country scores 0.25 and another 0.60, showing that incomes are far less equal in the second. | A statistic equals 0 when every household has the same income. | inequality
""", extra=[mg_externality, mg_lorenz]),
    _t("mic_policy", "Taxes, Trade & Regulation",
       "Governments tax, limit trade and regulate prices. Each policy changes who pays and who gains, and most reduce "
       "the quantity traded.", """
excise tax | a tax on each unit of a particular good sold | A state collects $2 on every pack of cigarettes. | A federal charge of 18 cents is added to each gallon of gasoline. | tax
progressive tax | a tax that takes a larger share of income as income rises | A person earning $200,000 pays 30% of it, and one earning $40,000 pays 10%. | Brackets apply higher rates to higher earnings. | tax
regressive tax | a tax that takes a smaller share of income as income rises | A sales tax on groceries takes 4% of a poor family's income and 1% of a rich family's. | A flat $500 fee is a heavier burden for a low earner than for a high earner. | tax
proportional tax | a tax that takes the same share of income at every income level | Every resident pays 10% of income, whether rich or poor. | A flat-rate levy with no deductions applies one percentage to everyone. | tax
marginal tax rate | the rate paid on an additional dollar of income | A worker in the 22% bracket keeps 78 cents of the next dollar earned. | A raise pushes part of a person's income into a bracket taxed at 32%. | tax
lump-sum tax | a tax of a fixed amount that does not change with the quantity a firm produces or sells | A city charges every restaurant $2,000 a year for a license, whether it serves ten meals or ten thousand. | A fixed yearly fee raises a monopolist's average total cost but leaves its marginal cost and its output unchanged. | tax
income redistribution | government action that shifts income from some households to others through taxes and benefits | Taxes on high earners fund food assistance for poor families. | After taxes and benefits are counted, incomes are more equal than before. | tax
tariff | a tax on imported goods | A government adds 25% to the price of foreign steel at the border. | Domestic producers gain and consumers pay more after a duty is placed on imported cars. | trade
import quota | a limit on the quantity of a good that may be brought into a country | No more than one million tons of foreign sugar may enter each year. | Once a set number of foreign cars has entered, no more are allowed in that year. | trade
world price | the price of a good in the international market | Domestic wheat sells for $7 a bushel while the same wheat trades globally at $5. | A small country can buy all the oil it wants abroad at $80 a barrel. | trade
antitrust law | legislation that prohibits monopolization and agreements to restrain competition | Regulators block a merger that would leave one firm with 90% of a market. | Executives are fined for secretly agreeing with rivals on prices. | regulation
socially optimal price | a regulated price set equal to marginal cost | A regulator orders a water monopoly to charge exactly what the last gallon costs to supply. | A price rule gives the efficient quantity but may leave a utility with losses. | regulation
fair-return price | a regulated price set equal to average total cost | A regulator lets an electric utility charge just enough to cover all its costs, including a normal profit. | A price rule lets a monopoly break even but yields less than the efficient quantity. | regulation
"""),
]

# A topic that is all graphs, as much of the exam is: read the figure, then answer.
FAMILIES = {**table_of(*TOPICS),
            "mic_graphs": {d: [mg_equilibrium, mg_shift, mg_monopoly, mg_ppc, mg_externality, mg_tax, mg_labor, mg_firm,
                               mg_monopoly_cost, mg_lorenz, mg_moncomp, mg_lratc] for d in ("easy", "medium", "hard")}}

TITLES = {"mic_graphs": "Reading Graphs: Markets & Monopoly"}
CARDS = {
    "mic_graphs": card(
        TITLES["mic_graphs"],
        "Most of the exam's graphs are two or three straight lines. Find where they cross, read across to the price "
        "axis and down to the quantity axis, and you have the answer to half the questions asked about them.",
        ["Equilibrium is where supply meets demand. A price set above it leaves a surplus; one set below it, a shortage.",
         "A shift moves the whole curve. The new equilibrium is where the new curve meets the curve that did not move.",
         "Consumer surplus is the triangle under demand and above the price; producer surplus is above supply and below the price.",
         "A monopolist produces where MR = MC, then charges the price on the demand curve above that quantity."],
        "Demand runs from $14 at 0 units to $4 at 100; supply from $6 at 0 to $16 at 100. They cross at $10 and 40 "
        "units. With a price ceiling of $8, buyers want 60 units and sellers offer 20: a shortage of 40.",
        ("Firms, workers and bystanders",
         "The later units add curves to the same picture. In each, first find the quantity from a crossing of marginal "
         "curves, then read a price or a cost above that quantity.",
         ["A competitive firm produces where MC meets the price line. Profit per unit is price minus ATC at that quantity; "
          "the firm shuts down only if the price is below the lowest point of AVC.",
          "A monopolist or a firm in monopolistic competition produces where MR = MC and charges the price on D above it. "
          "In the long run of monopolistic competition D just touches ATC: zero profit, with output short of the lowest ATC.",
          "A single employer hires where MFC = MRP and pays the wage on the supply curve at that quantity.",
          "With an externality the market stops where the private curves cross; the best quantity is where MSB meets MSC. "
          "The gap between the private and the social curve is the tax or subsidy that corrects it."])),
}

UNITS = [
    ("mic_u1", "Unit 1 · Basic Economic Concepts", ["mic_basics"]),
    ("mic_u2", "Unit 2 · Supply & Demand", ["mic_markets", "mic_graphs", "mic_elasticity"]),
    ("mic_u3", "Unit 3 · Production, Cost & Perfect Competition", ["mic_production", "mic_costs", "mic_competition"]),
    ("mic_u4", "Unit 4 · Imperfect Competition", ["mic_imperfect"]),
    ("mic_u5", "Unit 5 · Factor Markets", ["mic_factors"]),
    ("mic_u6", "Unit 6 · Market Failure & the Role of Government", ["mic_failure", "mic_policy"]),
]
