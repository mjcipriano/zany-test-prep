"""AP Microeconomics and Macroeconomics reasoning: chains of cause and effect, and tables to
work from. See ap_reason.py."""
from __future__ import annotations

from .ap_core import Degenerate, table
from .econ_graphs import worked
from .ap_data import course
from .ap_reason import ask
from .econ_graphs import spread
from . import util

UP, DOWN, SAME = 1, -1, 0


def tell(rng, prompt, right, wrong, why, stim=None, **kw):
    """ask(), with the working in the note of an option that by_rank had to add."""
    body = ask(rng, prompt, right, wrong, why, stim, **kw)
    for c in body["choices"]:
        if c["id"] != body["correct_choice"]:
            ((_, c["rationale"]),) = worked([(c["text"], c["rationale"])], why)
    return body


def exact(value, note):
    """[(value, note)] if the value is a whole number, else nothing: a slip that would have to be rounded is left out."""
    return [(int(value), note)] if value == int(value) else []

VERB = {UP: ("rises", "rise"), DOWN: ("falls", "fall"), SAME: ("stays the same", "stay the same")}

# skill: list of shocks. Each is (what happens, what happens the other way round, effects,
# explanation, explanation the other way round). An effect is (variable, direction in the
# first case, step). Step 1 is the first market affected, and is asked about at the easy
# tier; steps 2 and 3 are later results, or cases that need more thought.
# A variable that starts with "+" is plural.
CHAINS = {
    "mac_basics": [
        ("The price of flour rises. In the market for bread,", "The price of flour falls. In the market for bread,", [("the price of bread", UP, 1), ("the quantity of bread sold", DOWN, 1)],
         "Flour is an input, so the supply of bread falls: the supply curve shifts left along the demand curve.", "Flour is an input, so the supply of bread grows: the supply curve shifts right along the demand curve."),
        ("Incomes rise, and restaurant meals are a normal good. In the market for restaurant meals,", "Incomes fall, and restaurant meals are a normal good. In the market for restaurant meals,", [("the price of a meal", UP, 1), ("the quantity of meals sold", UP, 1)],
         "Demand for a normal good rises with income: the demand curve shifts right along the supply curve.", "Demand for a normal good falls with income: the demand curve shifts left along the supply curve."),
        ("Incomes rise, and secondhand coats are an inferior good. In the market for secondhand coats,", "Incomes fall, and secondhand coats are an inferior good. In the market for secondhand coats,", [("the price of a coat", DOWN, 1), ("the quantity of coats sold", DOWN, 1)],
         "Demand for an inferior good falls as income rises: the demand curve shifts left.", "Demand for an inferior good rises as income falls: the demand curve shifts right.")],
    "mac_adas": [
        ("Households become much more confident about the future and spend more. In the short run,", "Households become much less confident about the future and spend less. In the short run,", [("the price level", UP, 1), ("real output", UP, 1), ("unemployment", DOWN, 2), ("+imports", UP, 2)],
         "Consumption rises, so aggregate demand shifts right. More output needs more workers, and higher incomes buy more imports.", "Consumption falls, so aggregate demand shifts left. Less output needs fewer workers, and lower incomes buy fewer imports."),
        ("The world price of oil, an important input, rises sharply. In the short run,", "The world price of oil, an important input, falls sharply. In the short run,", [("the price level", UP, 1), ("real output", DOWN, 1), ("unemployment", UP, 2)],
         "Production costs rise, so short-run aggregate supply shifts left: prices rise while output falls.", "Production costs fall, so short-run aggregate supply shifts right: prices fall while output rises."),
        ("Incomes rise in the countries that buy a nation's exports. In that nation, in the short run,", "Incomes fall in the countries that buy a nation's exports. In that nation, in the short run,", [("+net exports", UP, 1), ("the price level", UP, 1), ("real output", UP, 1), ("unemployment", DOWN, 2)],
         "Foreigners buy more of the nation's goods, so net exports and aggregate demand rise.", "Foreigners buy fewer of the nation's goods, so net exports and aggregate demand fall.")],
    "mac_fiscal": [
        ("The government raises its spending and borrows to pay for it. In the short run,", "The government cuts its spending and borrows less. In the short run,", [("real output", UP, 1), ("the price level", UP, 1), ("unemployment", DOWN, 1), ("the real interest rate", UP, 2), ("private investment", DOWN, 3)],
         "Aggregate demand shifts right. Borrowing also raises the demand for loanable funds and the real interest rate, which crowds out some private investment.", "Aggregate demand shifts left. Less borrowing also lowers the demand for loanable funds and the real interest rate, which encourages some private investment."),
        ("The government cuts income taxes and borrows to replace the revenue. In the short run,", "The government raises income taxes and borrows less. In the short run,", [("consumer spending", UP, 1), ("real output", UP, 1), ("the price level", UP, 1), ("the budget deficit", UP, 2), ("the real interest rate", UP, 2)],
         "Disposable income and consumption rise, so aggregate demand shifts right. The larger deficit raises the demand for loanable funds.", "Disposable income and consumption fall, so aggregate demand shifts left. The smaller deficit lowers the demand for loanable funds.")],
    "mac_monetary": [
        ("The Federal Reserve lowers its administered interest rates. In the short run,", "The Federal Reserve raises its administered interest rates. In the short run,", [("the federal funds rate", DOWN, 1), ("+bond prices", UP, 1), ("investment spending", UP, 2), ("real output", UP, 2), ("unemployment", DOWN, 2), ("the value of the dollar", DOWN, 3), ("+net exports", UP, 3)],
         "Market interest rates follow the policy rate down. Cheaper borrowing raises investment and aggregate demand. Lower returns send some funds abroad, so the dollar loses value and U.S. goods look cheaper to foreigners.",
         "Market interest rates follow the policy rate up. Costlier borrowing lowers investment and aggregate demand. Higher returns draw funds from abroad, so the dollar gains value and U.S. goods look more expensive to foreigners.")],
    "mac_assets": [
        ("Households decide to save a larger share of their income. In the market for loanable funds,", "Households decide to save a smaller share of their income. In the market for loanable funds,", [("the real interest rate", DOWN, 1), ("the quantity of funds lent", UP, 1), ("investment spending", UP, 2)],
         "The supply of loanable funds shifts right. A lower real interest rate makes more projects worth borrowing for.", "The supply of loanable funds shifts left. A higher real interest rate makes fewer projects worth borrowing for."),
        ("Businesses expect new equipment to be more profitable than before. In the market for loanable funds,", "Businesses expect new equipment to be less profitable than before. In the market for loanable funds,", [("the real interest rate", UP, 1), ("the quantity of funds lent", UP, 1)],
         "The demand for loanable funds shifts right along the supply curve.", "The demand for loanable funds shifts left along the supply curve."),
        ("Market interest rates rise. For bonds that were issued earlier with a fixed payment,", "Market interest rates fall. For bonds that were issued earlier with a fixed payment,", [("the price at which they can be sold", DOWN, 1), ("the yearly return to a new buyer", UP, 1), ("the payment they make each year", SAME, 1)],
         "The payment is fixed. A buyer who can earn more elsewhere will pay less for it, and at the lower price the same payment is a higher return.", "The payment is fixed. A buyer who can earn less elsewhere will pay more for it, and at the higher price the same payment is a lower return.")],
    "mac_money": [
        ("The central bank keeps the money supply fixed while real output grows, so people need more money for purchases. In the money market,", "The central bank keeps the money supply fixed while real output shrinks, so people need less money for purchases. In the money market,", [("the nominal interest rate", UP, 1), ("the quantity of money", SAME, 1), ("+bond prices", DOWN, 2), ("interest-sensitive spending", DOWN, 2)],
         "The demand for money shifts right along a vertical supply curve, so only the interest rate changes. Bond prices move the opposite way.", "The demand for money shifts left along a vertical supply curve, so only the interest rate changes. Bond prices move the opposite way."),
        ("Payment apps spread, and people want to hold less money at every interest rate. The money supply is fixed. In the short run,", "Trust in payment apps falls, and people want to hold more money at every interest rate. The money supply is fixed. In the short run,", [("the nominal interest rate", DOWN, 1), ("+bond prices", UP, 1), ("investment spending", UP, 2), ("real output", UP, 3)],
         "The demand for money shifts left, so the interest rate falls. Cheaper borrowing raises investment and aggregate demand.", "The demand for money shifts right, so the interest rate rises. Costlier borrowing lowers investment and aggregate demand.")],
    "mac_trade": [
        ("Foreign investors decide to buy more U.S. government bonds. All else equal,", "Foreign investors decide to buy fewer U.S. government bonds. All else equal,", [("the demand for dollars", UP, 1), ("the value of the dollar", UP, 1), ("+U.S. exports", DOWN, 2), ("+U.S. imports", UP, 2), ("+U.S. net exports", DOWN, 2)],
         "Buying U.S. bonds takes dollars, so the dollar gains value. U.S. goods become more expensive abroad and foreign goods cheaper at home.", "Fewer dollars are needed to buy U.S. bonds, so the dollar loses value. U.S. goods become cheaper abroad and foreign goods more expensive at home."),
        ("Prices in the United States rise faster than prices in Mexico. In the market in which dollars trade for pesos,", "Prices in the United States rise more slowly than prices in Mexico. In the market in which dollars trade for pesos,", [("the demand for dollars", DOWN, 1), ("the supply of dollars", UP, 1), ("the value of the dollar", DOWN, 2), ("the value of the peso", UP, 2)],
         "U.S. goods look more expensive to Mexicans, who want fewer dollars, and Mexican goods look cheaper to Americans, who offer more dollars for pesos.", "U.S. goods look cheaper to Mexicans, who want more dollars, and Mexican goods look more expensive to Americans, who offer fewer dollars for pesos.")],
    "mac_longrun": [
        ("Aggregate demand rises when the economy is at full employment, and the government takes no action. Compared with the time just after the rise, in the long run", "Aggregate demand falls when the economy is at full employment, and the government takes no action. Compared with the time just after the fall, in the long run", [("+nominal wages", UP, 1), ("real output", DOWN, 1), ("the price level", UP, 1), ("unemployment", UP, 1)],
         "Output starts above its full-employment level. Workers gain higher wages, so short-run aggregate supply shifts left until output returns to that level at a higher price level.", "Output starts below its full-employment level. Wages fall in time, so short-run aggregate supply shifts right until output returns to that level at a lower price level."),
        ("A country's government borrows heavily for many years to pay for current benefits. In the long run, other things equal,", "A country's government pays down its debt over many years by cutting current benefits. In the long run, other things equal,", [("the real interest rate", UP, 1), ("private investment", DOWN, 1), ("the growth of the capital stock", DOWN, 2), ("the growth of output per worker", DOWN, 3)],
         "Government borrowing raises the real interest rate and crowds out investment, so workers have less capital to work with in later years.", "Less government borrowing lowers the real interest rate and makes room for investment, so workers have more capital to work with in later years.")],
    "mic_markets": [
        ("The price of tea rises, and tea and coffee are substitutes. In the market for coffee,", "The price of tea falls, and tea and coffee are substitutes. In the market for coffee,", [("the price of coffee", UP, 1), ("the quantity of coffee sold", UP, 1), ("producer surplus", UP, 2)],
         "People switch from tea to coffee, so the demand for coffee shifts right.", "People switch from coffee to tea, so the demand for coffee shifts left."),
        ("The price of printers rises, and printers and ink are complements. In the market for ink,", "The price of printers falls, and printers and ink are complements. In the market for ink,", [("the price of ink", DOWN, 1), ("the quantity of ink sold", DOWN, 1), ("producer surplus", DOWN, 2)],
         "Fewer printers mean less use for ink, so the demand for ink shifts left.", "More printers mean more use for ink, so the demand for ink shifts right."),
        ("The wage of orchard workers rises. In the market for apples,", "The wage of orchard workers falls. In the market for apples,", [("the price of apples", UP, 1), ("the quantity of apples sold", DOWN, 1), ("consumer surplus", DOWN, 2)],
         "Labor is an input, so the supply of apples shifts left.", "Labor is an input, so the supply of apples shifts right.")],
    "mic_elasticity": [
        ("A theater raises its ticket price, and demand is elastic at this price.", "A theater lowers its ticket price, and demand is elastic at this price.", [("the number of tickets sold", DOWN, 2), ("total revenue", DOWN, 2)],
         "With elastic demand the quantity changes by a larger percentage than the price, so revenue follows the quantity.", "With elastic demand the quantity changes by a larger percentage than the price, so revenue follows the quantity."),
        ("A water company raises its price, and demand is inelastic at this price.", "A water company lowers its price, and demand is inelastic at this price.", [("the quantity of water sold", DOWN, 2), ("total revenue", UP, 2)],
         "With inelastic demand the quantity changes by a smaller percentage than the price, so revenue follows the price.", "With inelastic demand the quantity changes by a smaller percentage than the price, so revenue follows the price."),
        ("A bakery raises the price of a loaf a little, and demand is unit elastic there.", "A bakery lowers the price of a loaf a little, and demand is unit elastic there.", [("the number of loaves sold", DOWN, 2), ("total revenue", SAME, 2)],
         "The quantity and the price change by the same percentage in opposite directions, so revenue does not change.", "The quantity and the price change by the same percentage in opposite directions, so revenue does not change.")],
    "mic_costs": [
        ("The yearly rent of a bakery rises. The rent does not depend on how much it bakes. At each quantity in the short run,", "The yearly rent of a bakery falls. The rent does not depend on how much it bakes. At each quantity in the short run,", [("average total cost", UP, 1), ("marginal cost", SAME, 1), ("average variable cost", SAME, 1), ("average fixed cost", UP, 1)],
         "Rent is a fixed cost. It enters average fixed and average total cost, but one more loaf costs what it did before.", "Rent is a fixed cost. It enters average fixed and average total cost, but one more loaf costs what it did before."),
        ("The price of the wood that a table maker uses rises. At each quantity in the short run,", "The price of the wood that a table maker uses falls. At each quantity in the short run,", [("average total cost", UP, 1), ("marginal cost", UP, 1), ("average variable cost", UP, 1), ("average fixed cost", SAME, 1)],
         "Wood is a variable cost, so marginal, average variable and average total cost all change. Fixed cost does not.", "Wood is a variable cost, so marginal, average variable and average total cost all change. Fixed cost does not.")],
    "mic_competition": [
        ("A perfectly competitive industry is in long-run equilibrium when demand for its product rises. In the short run,", "A perfectly competitive industry is in long-run equilibrium when demand for its product falls. In the short run,", [("the market price", UP, 1), ("each firm's output", UP, 1), ("each firm's economic profit", UP, 1), ("the number of firms", SAME, 2)],
         "The price rises, and each firm produces up to where marginal cost equals the new price, at a profit. Firms can enter only in the long run.", "The price falls, and each firm cuts back to where marginal cost equals the new price, at a loss. Firms can leave only in the long run."),
        ("Demand rises in a perfectly competitive industry whose costs do not depend on its size. Compared with the first long-run equilibrium, in the new one", "Demand falls in a perfectly competitive industry whose costs do not depend on its size. Compared with the first long-run equilibrium, in the new one", [("the market price", SAME, 3), ("the number of firms", UP, 3), ("each firm's output", SAME, 3), ("the output of the industry", UP, 3)],
         "Profit draws firms in until the price is back at the lowest average total cost. Each firm then produces what it did before, and there are more of them.", "Losses drive firms out until the price is back at the lowest average total cost. Each firm then produces what it did before, and there are fewer of them.")],
    "mic_imperfect": [
        ("A monopolist must start to pay a tax on each unit it sells.", "A tax on each unit that a monopolist sells is ended.", [("the price it charges", UP, 1), ("the quantity it sells", DOWN, 1), ("its profit", DOWN, 1)],
         "A tax per unit raises marginal cost, so marginal cost meets marginal revenue at a smaller quantity and a higher price.", "Ending the tax lowers marginal cost, so marginal cost meets marginal revenue at a larger quantity and a lower price."),
        ("A monopolist must start to pay a yearly license fee that does not depend on its output. It stays in business.", "A yearly license fee that does not depend on a monopolist's output is ended.", [("the price it charges", SAME, 2), ("the quantity it sells", SAME, 2), ("its profit", DOWN, 2)],
         "The fee changes neither marginal cost nor marginal revenue, so the best price and quantity are the same. Only profit changes.", "The fee changes neither marginal cost nor marginal revenue, so the best price and quantity are the same. Only profit changes."),
        ("A monopolist that charged everyone one price finds a way to charge each buyer the most that the buyer will pay.", "A monopolist that charged each buyer the most the buyer would pay must now charge everyone one price.", [("the quantity it sells", UP, 3), ("consumer surplus", DOWN, 3), ("deadweight loss", DOWN, 3), ("its profit", UP, 3)],
         "Under perfect price discrimination it sells to everyone who will pay at least the marginal cost, and it keeps all of the surplus.", "With one price it sells less to keep the price up. Buyers gain some surplus, and some trades worth making are lost.")],
    "mic_factors": [
        ("The price of furniture rises. In the competitive market for carpenters who make it,", "The price of furniture falls. In the competitive market for carpenters who make it,", [("the wage", UP, 1), ("the number of carpenters hired", UP, 1), ("the marginal revenue product of labor", UP, 1)],
         "Each table a carpenter makes brings in more money, so marginal revenue product and the demand for labor shift right.", "Each table a carpenter makes brings in less money, so marginal revenue product and the demand for labor shift left."),
        ("Many new workers train as electricians. In the competitive market for electricians,", "Many electricians retire. In the competitive market for electricians,", [("the wage", DOWN, 1), ("the number of electricians hired", UP, 1)],
         "The supply of labor shifts right along the demand curve.", "The supply of labor shifts left along the demand curve."),
        ("The wage of warehouse workers rises, and robots can do the same work. In the market for robots,", "The wage of warehouse workers falls, and robots can do the same work. In the market for robots,", [("the price of a robot", UP, 2), ("the number of robots bought", UP, 2)],
         "Robots are a substitute input. When labor costs more, firms want more robots.", "Robots are a substitute input. When labor costs less, firms want fewer robots.")],
    "mic_failure": [
        ("Making steel harms people nearby. The government starts to tax each ton by the amount of that harm. In the market for steel,", "Making steel harms people nearby, and a tax on each ton equal to that harm is ended. In the market for steel,", [("the price buyers pay", UP, 1), ("the quantity sold", DOWN, 1), ("deadweight loss", DOWN, 2)],
         "The tax makes sellers count the cost to others. Output falls to the efficient level, and the deadweight loss of overproduction goes away.", "Sellers no longer count the cost to others. Output rises above the efficient level, and the overproduction is a deadweight loss."),
        ("Flu shots protect people who do not get them. The government starts to pay a subsidy for each shot equal to that benefit. In the market for flu shots,", "Flu shots protect people who do not get them, and a subsidy for each shot equal to that benefit is ended. In the market for flu shots,", [("the price buyers pay", DOWN, 1), ("the number of shots given", UP, 1), ("deadweight loss", DOWN, 2)],
         "The subsidy raises output to the efficient level, which ends the deadweight loss of too few shots.", "Output falls below the efficient level, and the shots worth giving that are not given are a deadweight loss.")],
    "mic_policy": [
        ("A small country starts to tax imports of sugar. At home,", "A small country ends its tax on imports of sugar. At home,", [("the price of sugar", UP, 1), ("the output of sugar growers", UP, 1), ("+sugar imports", DOWN, 1), ("consumer surplus", DOWN, 2)],
         "A tariff raises the home price above the world price. Home growers sell more, buyers buy less, and imports fill a smaller gap.", "The home price falls to the world price. Home growers sell less, buyers buy more, and imports fill a larger gap."),
        ("A city starts to hold rents below the market level. In the market for apartments,", "A city that held rents below the market level ends the limit. In the market for apartments,", [("the rent", DOWN, 1), ("the number of apartments rented", DOWN, 1), ("the number of apartments people want", UP, 1), ("deadweight loss", UP, 2)],
         "Below the market rent people want more apartments and owners offer fewer. The number rented is the number offered.", "At the market rent people want fewer apartments than under the limit and owners offer more. The number rented rises to the point where the two are equal.")],
}


def _says(var, way):
    plural = var.startswith("+")
    return f"{var.lstrip('+')} {VERB[way][plural]}"


def chains(skill):
    """What a change does to two things, one or more steps away."""
    def family(rng, d):
        first, other, effects, why, why_other = rng.choice(CHAINS[skill])
        flip = rng.random() < 0.5
        step = {"easy": 1, "medium": 2, "hard": 3}[d]
        pairs = [(a, b) for i, a in enumerate(effects) for b in effects[i + 1:] if max(a[2], b[2]) == step]
        if not pairs:
            raise Degenerate
        a, b = rng.choice(pairs)
        way = lambda s: -s if flip else s
        ra, rb = way(a[1]), way(b[1])
        alt = lambda s: rng.choice([UP, DOWN]) if s == SAME else rng.choice([-s, -s, SAME]) if any(e[1] == SAME for e in effects) else -s
        xa, xb = alt(ra), alt(rb)
        # Four options are a grid of two results for each thing. In the fifth, one of the two takes its
        # third value, beside a right or a wrong result for the other, so the count of parts gives nothing away.
        third = lambda s, x: next(v for v in (SAME, UP, DOWN) if v not in (s, x))
        fifth = rng.choice([(ra, third(rb, xb)), (xa, third(rb, xb)), (third(ra, xa), rb), (third(ra, xa), xb)])
        opt = lambda s, t: (_says(a[0], s) + " and " + _says(b[0], t))
        cap = lambda s: s[0].upper() + s[1:]
        prompt = other if flip else first
        prompt = f"{prompt} What happens?" if prompt.endswith(".") else f"{prompt.rstrip(',')}, what happens?"
        note = lambda s, t: (f"The first part is right, but {_says(b[0], rb)}." if s == ra else f"The second part is right, but {_says(a[0], ra)}." if t == rb else
                             f"Neither part is right: {_says(a[0], ra)} and {_says(b[0], rb)}.")
        wrong = [((s, t), note(s, t)) for s, t in ((ra, xb), (xa, rb), (xa, xb), fifth)]
        return ask(rng, prompt, cap(opt(ra, rb)), [(cap(opt(*w)), note) for w, note in wrong], why_other if flip else why, tags=["cause-and-effect"], est=75)
    family.__name__ = "chains"
    return family


GOODS = ["bicycles", "strawberries", "headphones", "umbrellas", "houseplants", "sneakers", "olive oil", "winter coats", "electric scooters", "honey"]
DEMAND = {UP: ["More people want the product at every price", "Incomes rise, and the product is a normal good", "The price of a substitute rises", "The price of a complement falls"],
          DOWN: ["Fewer people want the product at every price", "Incomes fall, and the product is a normal good", "The price of a substitute falls", "The price of a complement rises"]}
SUPPLY = {UP: ["the main input becomes cheaper", "a new machine cuts the cost of making it", "many new sellers enter the market"],
          DOWN: ["the main input becomes more expensive", "a new tax is placed on each unit made", "many sellers leave the market"]}


def two_shifts(rng, d):
    """Demand and supply move together: one result is certain and the other is not."""
    good, a, b = rng.choice(GOODS), rng.choice([UP, DOWN]), rng.choice([UP, DOWN])
    price_known = a != b
    known = {(UP, UP): "The quantity rises", (DOWN, DOWN): "The quantity falls", (UP, DOWN): "The price rises", (DOWN, UP): "The price falls"}[(a, b)]
    tails = {"The price": ", and the quantity could rise or fall", "The quantity": ", and the price could rise or fall"}
    full = lambda s: s + tails[" ".join(s.split()[:2])]
    others = [s for s in ("The quantity rises", "The quantity falls", "The price rises", "The price falls") if s != known]
    way = lambda s: "right" if s == UP else "left"
    up = lambda s: "up" if s == UP else "down"

    def note(s):
        what = s.split()[1]
        by_supply = up(-b) if what == "price" else up(b)
        if by_supply == up(a):
            return f"Both shifts push the {what} {up(a)}."
        return f"The shift of demand pushes the {what} {up(a)} and the shift of supply pushes it {by_supply}, so the {what} could go either way."
    event = f"{rng.choice(DEMAND[a])}. At the same time, {rng.choice(SUPPLY[b])}."
    sure = "price" if price_known else "quantity"
    free = "quantity" if price_known else "price"
    # "Stays the same" goes with the certain result or its opposite at random, so it does not point to either.
    start = rng.choice([known, next(s for s in others if s.split()[1] == sure)])
    level = (f"{start}, and the {free} stays the same", f"The {free} stays the same only if the two shifts happen to cancel, and nothing here says that they do."
             if start == known else note(start) + f" The {free} depends on which shift is larger.")
    return ask(rng, f"In the market for {good}, two things change. {event} What can be said about the new equilibrium?", full(known), [(full(s), note(s)) for s in others] + [level],
               f"Demand shifts {way(a)} and supply shifts {way(b)}. Both push the {sure} the same way and the {free} opposite ways, so the {free} depends on which shift is larger.", tags=["cause-and-effect"], est=80)


# ------------------------------------------------------------------- tables

def labor_schedule(rng, d):
    gains = sorted(rng.sample(range(10, 40), 2)) + sorted(rng.sample(range(3, 30), 4), reverse=True)
    if gains[2] >= gains[1]:
        raise Degenerate
    out = [0]
    for g in gains:
        out.append(out[-1] + g)
    stim = table("Workers and output per day", ["Workers", "Output"], list(enumerate(out)))
    if d == "easy":
        n = rng.randint(2, 6)
        return tell(rng, f"What is the marginal product of worker {n}?", gains[n - 1], [(out[n], f"That is the total output of {n} workers."), (gains[n - 2], f"That is what worker {n - 1} adds."), (out[n - 1], f"That is the output of the first {n - 1}, without worker {n}.")] +
                   [(gains[k - 1], f"That is what worker {k} adds.") for k in rng.sample([k for k in range(1, 7) if k not in (n, n - 1)], 4)],
                   f"Output goes from {out[n - 1]} to {out[n]}: a gain of {gains[n - 1]}.", stim)
    if d == "medium":
        return _begin(rng)
    price = rng.choice([2, 3, 4, 5, 10])
    k = rng.randint(3, 5)                                  # hire this many
    wage = rng.randint(gains[k] * price + 1, gains[k - 1] * price - 1) if gains[k - 1] * price - gains[k] * price > 2 else None
    if wage is None or price * out[k] - wage * k <= 0:      # early workers may cost more than they bring in
        raise Degenerate
    return ask(rng, f"The firm sells each unit for ${price} and pays each worker ${wage} a day, and both markets are competitive. How many workers should it hire to earn the most profit?", k, _others(rng, k, lambda j: f"With {k} workers it takes in more than it pays them. With none it earns nothing." if j == 0 else f"Worker {j + 1} would add ${gains[j] * price} and cost ${wage}: hire more." if j < k else f"Worker {j} adds only ${gains[j - 1] * price} and costs ${wage}: hire fewer."),
               f"Worker {k} adds {gains[k - 1]} × ${price} = ${gains[k - 1] * price}, more than the wage of ${wage}. Worker {k + 1} would add only ${gains[k] * price}.", stim, rank=False)


def _others(rng, k, note):
    """Wrong answers for "how many", from 0 to 6: the rows beside the right one first, and the right one
    now near the top of the list and now near the bottom."""
    n = util.OPTION_COUNT - 1
    r = rng.choice([r for r in range(n + 1) if r <= k and n - r <= 6 - k])
    below, above = list(range(k - 1)), list(range(k + 2, 7))
    pick = ([k - 1] + rng.sample(below, r - 1) if r else []) + ([k + 1] + rng.sample(above, n - r - 1) if n > r else [])
    return [(j, note(j)) for j in pick]


def _begin(rng):
    """The worker with whom diminishing returns begin, on a schedule that peaks in different places."""
    peak = rng.randint(1, 4)
    rise = sorted(rng.sample(range(8, 40), peak))
    fall = sorted(rng.sample(range(2, rise[-1]), 6 - peak), reverse=True)
    gains = rise + fall
    out = [0]
    for g in gains:
        out.append(out[-1] + g)
    n = peak + 1
    options = [k for k in range(1, 7) if k != n]
    return ask(rng, "With which worker do diminishing marginal returns begin?", f"Worker {n}", [(f"Worker {k}", "There is no earlier worker to compare worker 1 with." if k == 1 else f"Worker {k} adds {gains[k - 1]}, more than the {gains[k - 2]} of worker {k - 1}: returns are still rising." if k < n else
                                 f"Worker {k} does add less than the one before, but the fall begins earlier, with worker {n}.") for k in rng.sample(options, 4)],
               f"The marginal products are {', '.join(map(str, gains))}. Worker {n} is the first to add less than the one before.", table("Workers and output per day", ["Workers", "Output"], list(enumerate(out))), rank=False)


def cost_schedule(rng, d):
    fixed = rng.choice([20, 30, 40, 50, 60])
    first = rng.randint(12, 24)
    mc = [first, first - rng.randint(2, 6)]
    while len(mc) < 6:
        mc.append(mc[-1] + rng.randint(3, 9))
    tc = [fixed]
    for m in mc:
        tc.append(tc[-1] + m)
    stim = table("Output and total cost per hour", ["Output", "Total cost ($)"], list(enumerate(tc)))
    n = rng.randint(2, 6)
    if d == "easy":
        return tell(rng, f"What is the marginal cost of unit {n}?", f"${mc[n - 1]}", [(f"${tc[n]}", f"That is the total cost of {n} units."), (f"${mc[n - 2]}", f"That is the marginal cost of unit {n - 1}."), (f"${tc[n] - fixed}", f"That is the variable cost of {n} units in all.")] +
                   [(f"${v}", f"That is the marginal cost of unit {k}.") for k, v in rng.sample([(k + 1, v) for k, v in enumerate(mc) if k + 1 not in (n, n - 1) and v not in (mc[n - 1], mc[n - 2])], 3)],
                   f"Total cost goes from ${tc[n - 1]} to ${tc[n]}.", stim)
    if d == "medium":
        q = rng.choice([k for k in range(2, 7) if tc[k] % k == 0 and (tc[k] - fixed) % k == 0 or k in (2, 4, 5)])
        money = lambda v: f"${v:.2f}"
        kind = rng.choice(["total", "variable", "fixed"])
        val = {"total": tc[q] / q, "variable": (tc[q] - fixed) / q, "fixed": fixed / q}
        return tell(rng, f"What is the average {kind} cost of {q} units?", money(val[kind]), [(money(v), f"That is the average {k} cost.") for k, v in val.items() if k != kind] + [(money(mc[q - 1]), f"That is the marginal cost of unit {q}."), (money(tc[q]), "Divide by the number of units.")],
                   f"With no output the cost is ${fixed}, which is fixed. " + {"total": f"${tc[q]} ÷ {q}", "variable": f"(${tc[q]} − ${fixed}) ÷ {q}", "fixed": f"${fixed} ÷ {q}"}[kind] + f" = {money(val[kind])}.", stim)
    k = rng.randint(3, 5)
    p = rng.randint(mc[k - 1] + 1, mc[k] - 1) if mc[k] - mc[k - 1] > 2 else None
    if p is None or p * k < tc[k] - fixed:
        raise Degenerate
    prof = p * k - tc[k]
    return ask(rng, f"A firm in a perfectly competitive market can sell all it makes at ${p} a unit. How many units an hour should it make?", k, _others(rng, k, lambda j: f"The price covers average variable cost, so by producing it does better than losing its fixed cost, ${fixed}." if j == 0 else f"Unit {j + 1} would bring in ${p} and cost only ${mc[j]}: make more." if j < k else f"Unit {j} costs ${mc[j - 1]} and brings in only ${p}: make fewer."),
               f"Unit {k} costs ${mc[k - 1]} and unit {k + 1} would cost ${mc[k]}, against a price of ${p}. The {'profit' if prof >= 0 else 'loss'} is ${abs(prof)}, and no other output does better than {k}.", stim, rank=False)


def demand_schedule(rng, d):
    top, step = rng.choice([20, 22, 24, 26, 28, 30]), rng.choice([2, 3, 4])
    P = [top - step * i for i in range(1, 7)]
    if P[-1] <= 1:
        raise Degenerate
    TR = [p * (i + 1) for i, p in enumerate(P)]
    MR = [TR[0]] + [b - a for a, b in zip(TR, TR[1:])]
    stim = table("Demand for a monopolist's product", ["Quantity", "Price ($)"], [[i + 1, p] for i, p in enumerate(P)])
    n = rng.randint(2, 5)
    if d == "easy":
        return tell(rng, f"What is the monopolist's total revenue if it sells {n} units at one price?", f"${TR[n - 1]}", [(f"${sum(P[:n])}", "Every unit sells at the same price."), (f"${P[n - 1]}", "That is the price of one unit."), (f"${MR[n - 1]}".replace("$-", "−$"), f"That is what unit {n} adds to revenue."), (f"${TR[n]}", f"That is the revenue from {n + 1} units."), (f"${TR[n - 2]}", f"That is the revenue from {n - 1} unit{'s' if n > 2 else ''}.")], f"{n} × ${P[n - 1]} = ${TR[n - 1]}.", stim)
    if d == "medium":
        show = lambda v: f"−${-v}" if v < 0 else f"${v}"
        r = MR[n - 1]
        cands = [(P[n - 1], "To sell one more unit it must lower the price of the others too."), (MR[n], f"That is the marginal revenue of unit {n + 1}."),
                 (MR[n - 2], f"That is the marginal revenue of unit {n - 1}."), (TR[n - 1], "That is the total revenue."),
                 (r - step, f"The price falls by ${step} a unit and marginal revenue by twice as much. Take the change in total revenue."),
                 (r - 3 * step, f"Marginal revenue falls by ${2 * step} from one unit to the next. Take the change in total revenue."),
                 (r - 5 * step, f"Marginal revenue falls by ${2 * step} from one unit to the next. Take the change in total revenue."),
                 (TR[n - 2], f"That is the total revenue from {n - 1} unit{'s' if n > 2 else ''}.")]
        picks = spread(rng, r, show(r), [(v, show(v), note) for v, note in cands])
        return ask(rng, f"The monopolist charges every buyer the same price. What is the marginal revenue of unit {n}?", show(r), picks,
                   f"Total revenue goes from ${TR[n - 2]} to ${TR[n - 1]}.", stim, rank=False)
    k = rng.randint(2, 4)
    if MR[k - 1] - MR[k] < 3 or MR[k - 1] < 3:
        raise Degenerate
    c = rng.randint(max(1, MR[k] + 1), MR[k - 1] - 1)
    return ask(rng, f"Each unit costs the monopolist ${c} to make, and it charges one price. Which price earns the most profit?", f"${P[k - 1]}", [(f"${P[j]}", f"There the profit is ${(P[j] - c) * (j + 1)}." if P[j] >= c else "There it would sell below cost.") for j in range(6) if j != k - 1],
               f"Marginal revenue is ${MR[k - 1]} for unit {k} and ${MR[k]} for the next, against a cost of ${c}. It sells {k} units at ${P[k - 1]}.".replace("$-", "−$"), stim, rank=False)


def price_basket(rng, d):
    goods = rng.sample([("bread", 2, 4), ("bus rides", 1, 3), ("shirts", 10, 20), ("coffee", 3, 5), ("books", 8, 15), ("haircuts", 12, 25)], 3)
    for _ in range(4000):                                   # until the index is a whole number, with prices up by at most 30%
        q = [rng.choice([2, 4, 5, 10, 20]) for _ in goods]
        p1 = [rng.randint(a, b) for _, a, b in goods]
        p2 = [p + rng.randint(0, 3) for p in p1]
        c1, c2 = sum(a * b for a, b in zip(q, p1)), sum(a * b for a, b in zip(q, p2))
        if c1 < c2 <= 1.3 * c1 and (d == "easy" or 100 * c2 % c1 == 0):
            break
    else:
        raise Degenerate
    stim = table("The basket of a typical household, with the price of each good in dollars in two years", ["Good", "Quantity", "Year 1", "Year 2"], [[g[0], n, a, b] for g, n, a, b in zip(goods, q, p1, p2)])
    cpi = 100 * c2 // c1
    if d == "easy":
        return tell(rng, "What does the basket cost in Year 2?", f"${c2}", [(f"${c1}", "That is Year 1."), (f"${c1 + c2}", "That adds the two years together."), (f"${sum(p2)}", "Multiply each price by its quantity first."), (f"${sum(q) * sum(p2)}", "Multiply each quantity by its own price, not the totals."), (f"${c2 - c1}", "That is the change from Year 1."), (f"${sum(q) * max(p2)}", "The goods do not all have the price of the dearest one."), (f"${max(a * b for a, b in zip(q, p2))}", "That is one of the three goods. Add all three.")], " + ".join(f"{n} × ${b}" for n, b in zip(q, p2)) + f" = ${c2}.", stim)
    if d == "medium":
        return tell(rng, "Year 1 is the base year. What is the consumer price index in Year 2?", cpi, [(cpi - 100, "That is the percent change since Year 1."), (c2, "That is the cost of the basket in dollars."), (100, "That is the index in the base year."), (round(100 * sum(p2) / sum(p1)), "Weight each price by its quantity."), (round(100 * c1 / c2), "Divide Year 2 by Year 1, not the reverse."), (100 + c2 - c1, "That adds the rise in dollars to 100. The index is a ratio times 100."), (c1, "That is the cost of the basket in Year 1, in dollars.")],
                   f"The basket costs ${c1} in Year 1 and ${c2} in Year 2: {c2} ÷ {c1} × 100 = {cpi}.", stim, rank=False)
    w = rng.choice([20, 25, 30, 40, 50])
    w2 = w * rng.choice([cpi, 100, cpi - 5 if cpi > 105 else cpi, cpi + 10, cpi + 5]) / 100
    if w2 != int(w2):
        raise Degenerate
    w2 = int(w2)
    real = w2 * 100 / cpi
    word = "rose" if real > w else "fell" if real < w else "did not change"
    grew, dearer = 100 * (w2 - w) / w, cpi - 100
    opts = {"rose": "It rose, since the wage grew faster than the cost of the basket", "fell": "It fell, since the wage grew more slowly than the cost of the basket", "did not change": "It did not change, since the wage and the cost of the basket grew equally"}
    # a true remark that settles nothing, for each verdict
    half = {"rose": "It rose, since the worker is paid more dollars an hour than before" if w2 > w else "It rose, since the basket was cheaper in Year 1 than in Year 2",
            "fell": "It fell, since the basket costs more dollars than it did in Year 1",
            "did not change": "It did not change, since the wage is the same number of dollars" if w2 == w else "It did not change, since the basket holds the same goods in both years"}
    compare = f"The wage {f'grew by {grew:g}%' if grew else 'did not grow'}, and the cost of the basket grew by {dearer}%."
    return ask(rng, f"A worker's wage was ${w} an hour in Year 1 and ${w2} in Year 2. What happened to the wage in real terms?", opts[word],
               [(o, compare) for k, o in opts.items() if k != word] + [(o, f"That is true of the {'wage' if ('wage' in o or 'worker' in o) else 'basket'}, but a real wage compares the two. {compare}") for k, o in half.items() if k != word],
               f"The basket went from ${c1} to ${c2}, a rise of {dearer}%. The wage {f'rose by {grew:g}%' if grew else 'did not change'}, so an hour of work {'buys more than' if word == 'rose' else 'buys less than' if word == 'fell' else 'buys the same as'} before.", stim)


def gdp_table(rng, d):
    goods = rng.sample(["rice", "boats", "phones", "chairs", "cheese", "lamps"], 2)
    q1 = [rng.choice([10, 20, 30, 40, 50]) for _ in goods]
    q2 = [q + rng.choice([0, 5, 10, 20]) for q in q1]
    p1 = [rng.randint(2, 9) for _ in goods]
    p2 = [p + rng.randint(0, 4) for p in p1]
    n1 = sum(a * b for a, b in zip(q1, p1))
    n2 = sum(a * b for a, b in zip(q2, p2))
    r2 = sum(a * b for a, b in zip(q2, p1))
    if len({n1, n2, r2}) < 3 or 100 * n2 % r2:
        raise Degenerate
    stim = table("Everything an economy produced: quantities (Q) and prices in dollars (P) in Year 1 and Year 2", ["Good", "Q1", "P1", "Q2", "P2"], [[g, a, b, c, e] for g, a, b, c, e in zip(goods, q1, p1, q2, p2)])
    show = lambda q, p: " + ".join(f"{a} × ${b}" for a, b in zip(q, p))
    if d == "easy":
        return tell(rng, "What was nominal GDP in Year 2?", f"${n2:,}", [(f"${r2:,}", "That uses the prices of Year 1."), (f"${n1:,}", "That is Year 1."), (f"${sum(q2) * sum(p2):,}", "Multiply each quantity by its own price, not the totals."), (f"${sum(a * b for a, b in zip(q1, p2)):,}", "Use the quantities of Year 2."), (f"${n1 + n2:,}", "That adds the two years together."), (f"${n2 - n1:,}", "That is the change from Year 1.")], f"{show(q2, p2)} = ${n2:,}.", stim)
    if d == "medium":
        return tell(rng, "Year 1 is the base year. What was real GDP in Year 2?", f"${r2:,}", [(f"${n2:,}", "That is nominal GDP: use the prices of the base year."), (f"${n1:,}", "That is Year 1."), (f"${sum(q2) * sum(p1):,}", "Multiply each quantity by its own price, not the totals."), (f"${n1 + n2:,}", "That adds the two years together."), (f"${sum(a * b for a, b in zip(q1, p2)):,}", "Use the quantities of Year 2 and the prices of Year 1."), (f"${n2 - r2:,}", "That is the part of the rise that comes from prices.")], f"{show(q2, p1)} = ${r2:,}.", stim)
    f = 100 * n2 // r2
    return tell(rng, "Year 1 is the base year. What was the GDP deflator in Year 2?", f, [(round(100 * n2 / n1), "That compares nominal GDP in the two years, so it mixes prices with quantities."), (round(100 * r2 / n1), "That compares real GDP in the two years."), (round(100 * r2 / n2), "Divide nominal by real GDP."), (100, "That is the deflator in the base year."), (f - 100, "That is the percent rise in prices.")],
               f"Nominal GDP was ${n2:,} and real GDP ${r2:,}: {n2:,} ÷ {r2:,} × 100 = {f}.", stim, rank=False)


def t_account(rng, d):
    rr = rng.choice([5, 10, 20, 25])
    dep = rng.choice([200, 400, 500, 600, 800, 1000])
    req = dep * rr // 100
    exc = rng.choice([10, 20, 30, 40, 50, 60])
    bonds = rng.choice([50, 100])
    res = req + exc
    stim = table(f"Balance sheet of First Bank ($ millions). Banks must hold {rr}% of deposits as reserves.", ["Assets", "$", "Liabilities", "$"], [["Reserves", res, "Deposits", f"{dep:,}"], ["Loans", dep + 50 - res - bonds, "Equity", 50], ["Bonds", bonds, "", ""]])
    m = lambda v: f"${v:,} million"
    if d == "easy":
        return tell(rng, "How large are the bank's required reserves?", m(req), [(m(res), "That is all of its reserves."), (m(exc), "Those are its excess reserves."), *[(m(v), t) for v, t in exact(res * rr / 100, "Take the percentage of deposits, not of reserves.")], (m(dep - req), "That is the part of deposits that need not be held."), *[(m(v), t) for v, t in exact((dep + 50) * rr / 100, "Take the percentage of deposits only, not of all liabilities and equity.")]], f"{rr}% of ${dep:,} million = {m(req)}.", stim)
    if d == "medium":
        return tell(rng, "By how much can this bank increase its loans without breaking the reserve rule?", m(exc), [(m(req), "That is what it must hold."), (m(res), "It must keep the required part."), (m(dep - req), "Most of that has been lent already."), (m(exc * 100 // rr), "That is what the whole banking system could lend."), *[(m(v), t) for v, t in exact(exc * (100 - rr) / 100, "Required reserves have been taken out already. All of the rest can be lent.") + exact(res * rr / 100, "That is a share of reserves. Required reserves are a share of deposits.")]], f"Required reserves are {m(req)}. It holds {m(res)}, which leaves {m(exc)}.", stim)
    return tell(rng, "The bank lends all of its excess reserves. If every bank lends as much as it can and no one holds cash, by how much can the money supply grow in all?", m(exc * 100 // rr), [(m(exc), "That is only the first loan."), (m(res * 100 // rr), "Use the excess reserves, not all of the reserves."), *[(m(v), t) for v, t in exact(exc * rr / 100, "Divide by the reserve requirement; do not multiply by it.") if v], (m(exc * (100 - rr) // rr), "All of the excess reserves can be lent; nothing has to be held back from them first."), (m(dep + exc), "That adds the first loan to the bank's deposits. Find the money multiplier, 1 ÷ the reserve requirement.")],
               f"The multiplier is 1 ÷ {rr / 100:g} = {100 / rr:g}. {m(exc)} × {100 / rr:g} = {m(exc * 100 // rr)}.", stim)


# How many at each tier; a skill whose changes stop at step 1 has only easy ones.
_HOW_MANY = {
    "mac_basics": (4, 0, 0), "mac_adas": (4, 4, 0), "mac_fiscal": (4, 4, 4), "mac_monetary": (2, 4, 4), "mac_assets": (4, 4, 0), "mac_money": (3, 4, 4), "mac_trade": (3, 4, 0), "mac_longrun": (4, 3, 4),
    "mic_markets": (4, 4, 0), "mic_elasticity": (0, 5, 0), "mic_costs": (4, 0, 0), "mic_competition": (4, 4, 4), "mic_imperfect": (4, 4, 4), "mic_factors": (4, 2, 0), "mic_failure": (3, 4, 0), "mic_policy": (4, 4, 0),
}
_TIERS = {s: dict(zip(("easy", "medium", "hard"), n)) for s, n in _HOW_MANY.items()}
course("apmicro", *[(s, chains(s), n) for s, n in _TIERS.items() if s.startswith("mic_")], ("mic_markets", two_shifts, {"hard": 5}), ("mic_production", labor_schedule, 6), ("mic_costs", cost_schedule, 5), ("mic_imperfect", demand_schedule, 4))
course("apmacro", *[(s, chains(s), n) for s, n in _TIERS.items() if s.startswith("mac_")], ("mac_basics", two_shifts, {"hard": 5}), ("mac_indicators", price_basket, 5), ("mac_gdp", gdp_table, 5), ("mac_money", t_account, 3))
