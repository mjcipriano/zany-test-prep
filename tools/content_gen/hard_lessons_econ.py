"""Teaching screens for the hard tier of AP Macroeconomics and AP Microeconomics.
See hard_lessons.py, and hard_lessons_stats.py for how a skill's screens are laid out.

Every number is worked out again in tools/tests/test_hard_lessons_data.py: markets are
solved from the straight lines that the text describes. Sources:
docs/fact-checks/v320-hl-data.md.
"""
from __future__ import annotations

from .hard_lessons import screen


def steps(*lines):
    return "\n".join(lines)


MACRO = {
    "mac_basics": [
        screen("Plan: one cost, one shift at a time",
               "Two kinds of hard question meet here. In a trade question, the link is opportunity cost: turn what "
               "each country can make into the cost of one unit. In a question with two events, sketch demand and "
               "supply, make the first shift, note what happens, then go back and make the second.",
               ["Cost of 1 unit = the other good given up ÷ units gained. The lower cost is the comparative advantage.",
                "Trade helps both when its price lies between the two opportunity costs.",
                "Two events: where both push price (or quantity) the same way, the answer is sure. Otherwise it is not.",
                "Trap: making more of both goods is absolute advantage. It does not settle who should make what."]),
        screen("Worked example: who makes the tables?",
               "With one day's labor, Arden can make 12 chairs or 4 tables, and Brill can make 10 chairs or 5 tables. "
               "Which country should specialize in tables? Would both gain if 1 table traded for 2.5 chairs?",
               ["Asked first: who has the lower opportunity cost of a table.",
                "Asked second: is 2.5 chairs between the two costs?"],
               steps("1. Arden: 1 table costs 12 ÷ 4 = 3 chairs.",
                     "2. Brill: 1 table costs 10 ÷ 5 = 2 chairs.",
                     "3. Brill gives up less, so Brill makes tables and Arden makes chairs.",
                     "4. 2.5 is between 2 and 3, so both gain.",
                     "Check: Arden gets a table for 2.5 chairs instead of 3. Brill gets 2.5 chairs for a table instead "
                     "of 2.")),
    ],
    "mac_gdp": [
        screen("Plan: whose quantities, which year's prices?",
               "With a table of quantities and prices, write two totals before anything else. Nominal GDP uses this "
               "year's quantities and this year's prices. Real GDP uses this year's quantities and base-year prices. "
               "The GDP deflator is the first ÷ the second × 100.",
               ["Growth in real GDP compares real totals. In the base year, real and nominal GDP are equal.",
                "Counts in GDP: final goods made in the country this year. Leave out inputs, used goods and shares.",
                "C, I, G or X − M? Ask who buys. A new house is I. A pension check is a transfer, so it is not in G.",
                "Trap: the deflator uses this year's quantities. The CPI uses a fixed basket."]),
        screen("Worked example: growth or just prices?",
               "An economy makes only bikes and bread. Year 1, the base year: 10 bikes at $200 and 500 loaves at $4. "
               "Year 2: 12 bikes at $220 and 600 loaves at $4.50. Find the growth of real GDP and the GDP deflator in "
               "Year 2.",
               ["Three totals: Year 1, Year 2 nominal, Year 2 real.",
                "Real growth never uses the Year 2 prices."],
               steps("1. Year 1: 10 × $200 + 500 × $4 = $4,000.",
                     "2. Year 2 nominal: 12 × $220 + 600 × $4.50 = $5,340.",
                     "3. Year 2 real: 12 × $200 + 600 × $4 = $4,800.",
                     "4. Real growth: (4,800 − 4,000) ÷ 4,000 = 20%.",
                     "5. Deflator: 5,340 ÷ 4,800 × 100 = 111.25.",
                     "Check: 1.20 × 1.1125 = 1.335, and 5,340 ÷ 4,000 is also 1.335.")),
    ],
    "mac_indicators": [
        screen("Plan: adjust for prices, then compare",
               "Dollar amounts from two years cannot be compared until each is divided by its price index and "
               "multiplied by 100. Find the percent change after that. For unemployment, write the two pieces, the "
               "unemployed and the labor force, before and after the event, since both may change.",
               ["Real value = nominal ÷ index × 100. Growth = (new − old) ÷ old.",
                "Real wage: compare the growth of the wage with the growth in the cost of the basket.",
                "Someone who stops looking leaves the unemployed and the labor force, so the rate falls.",
                "Trap: inflation that slows from 5% to 2% is disinflation. Prices are still rising."]),
        screen("Worked example: new people start looking",
               "A country has 114 million people employed, 6 million unemployed and 40 million adults outside the labor "
               "force. Then 2 million of those 40 million begin to look for work and have not found any yet. What "
               "happens to the unemployment rate and to the participation rate?",
               ["Labor force = employed + unemployed. Both rates use it.",
                "Write each piece before and after. The number of adults stays the same."],
               steps("1. Before: labor force 114 + 6 = 120 million. Unemployment 6 ÷ 120 = 5%.",
                     "2. Adults: 120 + 40 = 160 million. Participation 120 ÷ 160 = 75%.",
                     "3. After: unemployed 8 million, labor force 122 million. Unemployment 8 ÷ 122, about 6.6%.",
                     "4. Participation 122 ÷ 160, about 76.3%.",
                     "Check: 114 + 8 + 38 = 160 million adults. Both rates rose, though no one lost a job.")),
        screen("Which kind of unemployment?",
               "Ask what would have to change for the person to find work. A few more weeks, a new skill or a move, and a "
               "recovery of the whole economy are three different answers, and they have three different names.",
               ["Time: frictional. The person is between jobs or new to the labor force.",
                "Skills or place: structural. The jobs on offer do not match the workers.",
                "The economy: cyclical. Orders and output are down everywhere.",
                "Natural rate = frictional + structural. It is above zero even at full employment."]),
    ],
    "mac_adas": [
        screen("Plan: who reacts, which way, what gap?",
               "Ask who reacts to the event. If buyers change their spending (households, firms, government, "
               "foreigners), AD moves. If the cost of making goods changes, SRAS moves. Then read output at the new "
               "crossing against LRAS. That is the gap, and the gap tells you which policy fits.",
               ["Output left of LRAS: recessionary gap, so shift AD right. Right of LRAS: shift AD left.",
                "With no policy, wages adjust and SRAS moves until output is back at LRAS.",
                "A change in the price level moves you along AD. It does not shift AD.",
                "Trap: an option can name the right policy and the wrong shift. Check both halves."]),
        screen("Worked example: two ways to close a gap",
               "AD runs from a price level of 200 at zero real GDP down to 100 at $500 billion. SRAS runs from 80 up to "
               "180 over the same range. LRAS stands at $400 billion. Find the gap. Compare the price level if policy "
               "shifts AD with the price level if nothing is done.",
               ["Both ends of each line are given, so each curve moves 20 for every $100 billion.",
                "Policy moves AD along SRAS. Waiting moves SRAS along AD."],
               steps("1. At $300 billion, AD is at 140 and SRAS is at 140. That is today's crossing.",
                     "2. 300 is $100 billion short of 400: a recessionary gap.",
                     "3. Policy: AD shifts right until it meets SRAS at 400, where SRAS is at 160.",
                     "4. No policy: wages fall and SRAS shifts right until it meets AD at 400, where AD is at 120.",
                     "Check: both end at 400. Raising demand lifts prices from 140; falling costs lower them.")),
        screen("The reasons behind the slopes",
               "The naming questions often describe why a curve slopes instead of what shifts it. For AD, start from a "
               "higher price level and see which kind of spending falls at the end. That names the effect.",
               ["Savings buy less, so households spend less: the wealth effect.",
                "Interest rates rise, so firms invest less: the interest rate effect.",
                "The currency gains value, so net exports fall: the exchange rate effect.",
                "Wages are slow to change (sticky), so SRAS slopes up. SRAS shifting left gives stagflation."]),
    ],
    "mac_fiscal": [
        screen("Plan: gap ÷ multiplier, then the side effect",
               "When output has to move by a set amount, work backward: write the gap, find the multiplier for the tool "
               "in the question, and divide. When the question asks what else happens, follow the borrowing: a larger "
               "deficit raises the real interest rate and lowers private investment.",
               ["Spending multiplier = 1 ÷ (1 − MPC). Tax multiplier = MPC ÷ (1 − MPC), which is one less.",
                "Below full employment: raise spending or cut taxes. Above it: the reverse.",
                "Spending and taxes up by the same amount: output still rises, by that amount.",
                "Trap: part of a tax cut is saved, so closing a gap takes more tax cut than new spending."]),
        screen("Worked example: cooling an economy down",
               "Output is $240 billion above full employment, and the marginal propensity to consume is 0.75. Compare "
               "the cut in government purchases that would close the gap with the tax increase that would. What does "
               "either one do to the real interest rate?",
               ["An inflationary gap, so total spending has to fall.",
                "Each tool has its own multiplier."],
               steps("1. Spending multiplier: 1 ÷ (1 − 0.75) = 4.",
                     "2. Cut in purchases: 240 ÷ 4 = $60 billion.",
                     "3. Tax multiplier: 0.75 ÷ 0.25 = 3. Tax increase: 240 ÷ 3 = $80 billion.",
                     "4. Either one shrinks the deficit. The government borrows less, the real interest rate falls, and "
                     "private investment rises.",
                     "Check: 60 × 4 = 240 and 80 × 3 = 240.")),
        screen("Budget words that sound alike",
               "Several hard questions test whether you can tell one budget idea from its neighbor. Look for a time "
               "span, for a new law, and for who ends up borrowing less.",
               ["One year's shortfall: the deficit. All past borrowing still owed: the national debt.",
                "Taxes fall and benefits rise in a recession with no new law: automatic stabilizers.",
                "Congress votes for a change: discretionary policy, which comes with a lag.",
                "Government borrows more, rates rise, firms invest less: crowding out."]),
    ],
    "mac_money": [
        screen("Plan: excess reserves first, then multiply",
               "In a banking question, find the new excess reserves first, since only they can be lent. Then multiply "
               "by 1 ÷ the reserve requirement. In a money market question, decide whether the vertical supply or the "
               "demand curve moved, read the new nominal rate, and carry it on to investment and AD.",
               ["A customer deposits cash: part becomes required reserves, and only the rest is excess.",
                "The central bank buys bonds from a bank: the whole payment is excess reserves.",
                "Real rate = nominal rate − inflation. Surprise inflation helps borrowers and hurts lenders.",
                "Trap: one bank lends its excess reserves once. The multiplier is for the whole banking system."]),
        screen("Worked example: a cash deposit",
               "A customer puts $8,000 in cash into a checking account. Banks keep the required 25% of deposits as "
               "reserves and lend the rest, and every loan comes back as a deposit. What is the largest possible "
               "increase in the money supply?",
               ["The cash was already money. Moving it into a bank adds nothing by itself.",
                "Only new loans add to the money supply."],
               steps("1. Required reserves: 25% of $8,000 = $2,000.",
                     "2. Excess reserves: 8,000 − 2,000 = $6,000.",
                     "3. Multiplier: 1 ÷ 0.25 = 4.",
                     "4. New loans, and so new money: 6,000 × 4 = $24,000.",
                     "Check: deposits reach 8,000 + 24,000 = $32,000, and 25% of that is $8,000, the cash the banks now "
                     "hold.")),
    ],
    "mac_assets": [
        screen("Plan: who saves, who borrows?",
               "In the market for loanable funds, savers supply and borrowers demand. Decide which side the event "
               "touches, shift that curve and read the new real interest rate. If the new borrower is the government, "
               "subtract its amount from the new total. What is left is private borrowing.",
               ["National saving = private saving + public saving. A budget deficit is negative public saving.",
                "Crowded out = private borrowing before − private borrowing after.",
                "Market interest rates up, prices of existing bonds down: a bond's payment is fixed.",
                "Trap: total lending rises by less than the government borrows, because the higher rate stops some firms."]),
        screen("Worked example: how much is crowded out?",
               "Private borrowers' demand for loanable funds runs from 9% at $0 down to 1% at $800 billion. Supply runs "
               "from 1% at $0 up to 9% at $800 billion. The government then borrows an extra $200 billion. How much "
               "private borrowing is crowded out?",
               ["Demand shifts right by 200. Supply does not move.",
                "Find the total first, then take out the government's part."],
               steps("1. Before: the lines cross at 5% and $400 billion, all of it private.",
                     "2. After: demand is $200 billion larger at every rate. It meets supply at 6% and $500 billion.",
                     "3. Private borrowing now: 500 − 200 = $300 billion.",
                     "4. Crowded out: 400 − 300 = $100 billion.",
                     "Check: the government's 200 is made up of 100 of new saving and 100 taken from private borrowers.")),
        screen("Assets, liabilities and value today",
               "The naming questions in this lesson turn on small distinctions. Ask whose balance sheet it is, how fast "
               "the asset turns into cash, and whether an amount is measured now or later.",
               ["A bank's assets: reserves, loans and bonds. Its liabilities: chiefly its customers' deposits.",
                "Holding cash costs the interest it could have earned: $2,000 at 5% gives up $100 a year.",
                "A bond that pays $50 a year: at $1,000 it returns 5%, and at $1,250 only 4%.",
                "M2 is M1 plus less liquid assets such as small time deposits. The monetary base is currency + reserves."]),
    ],
    "mac_monetary": [
        screen("Plan: limited or ample reserves?",
               "See where the supply of reserves crosses demand before you answer. On the sloping part, reserves are "
               "limited, and buying or selling bonds moves the policy rate. On the flat part, reserves are ample, and "
               "the central bank moves the rate by changing the rates it sets. Then follow the rate to spending.",
               ["At home: policy rate up → other rates up → investment down → AD left.",
                "Abroad: rates up → funds flow in → the currency gains value → net exports down.",
                "Interest on reserves is the floor under the policy rate. The discount rate is the ceiling.",
                "Trap: when the central bank buys bonds, it pays for them, so bank reserves rise."]),
        screen("Worked example: two purchases, two results",
               "Demand for reserves is flat at 5% up to $100 billion, falls in a straight line to 3% at $300 billion, "
               "and is flat after that. Supply stands at $150 billion. The central bank buys $100 billion of bonds, and "
               "later $100 billion more. What happens to the policy rate each time?",
               ["The sloping part falls 2 points over $200 billion: 1 point for each $100 billion.",
                "The interest paid on reserves is 3%."],
               steps("1. At 150, supply is 50 past the corner: the rate is 5 − 0.5 = 4.5%.",
                     "2. First purchase: supply 250. The rate falls to 3.5%.",
                     "3. Second purchase: supply 350, on the flat part. The rate stops at 3%.",
                     "4. Reserves are now ample. To go lower, the central bank must lower the interest it pays on "
                     "reserves.",
                     "Check: the second purchase would give 2.5% if the line went on falling, but the floor is 3%.")),
        screen("Money growth and prices in the long run",
               "Some hard questions leave the short run and ask what money growth does to prices. The link is "
               "M × V = P × Y, where V is velocity and Y is real output. P × Y is nominal GDP.",
               ["In growth rates: money + velocity = prices + real output.",
                "Money up 8%, velocity steady, real output up 2%: prices rise about 6%.",
                "Velocity = nominal GDP ÷ money supply: 2,000 ÷ 400 = 5.",
                "Money demand shifts right when prices or real output rise. A change in the rate moves along it."]),
    ],
    "mac_graphs": [
        screen("Plan: axis, curve, crossing, next graph",
               "Read the vertical axis first, since it names the market: price level, nominal rate, real rate, policy "
               "rate, inflation or an exchange rate. Decide which curve moved and why. Read the old and the new "
               "crossing off the grid. Only then say what the change does in the next market.",
               ["Nominal rate and a vertical supply: money market. Real rate and two sloping curves: loanable funds.",
                "Exchange rate: the currency on the bottom of the fraction is the one being priced.",
                "A change in AD moves along the short-run Phillips curve. Expected inflation shifts the curve.",
                "Trap: an option can have the right new number and the wrong cause. Check each half."]),
        screen("Worked example: three graphs in a row",
               "Reserves are limited. Money demand runs from 9% at $0 down to 3% at $600 billion. The central bank "
               "raises the money supply from $200 to $400 billion while output is below LRAS. Follow the change through "
               "the money market, AD-AS and the Phillips curve.",
               ["Money demand falls 1 point for each $100 billion.",
                "Each graph hands one result to the next."],
               steps("1. Money market: the vertical supply crosses demand at 7%, then at 5%. The nominal rate falls.",
                     "2. Cheaper borrowing raises investment, so AD shifts right.",
                     "3. AD-AS: real output and the price level rise, and the recessionary gap shrinks.",
                     "4. Phillips curve: the economy moves up and to the left along the SRPC. Inflation is higher and "
                     "unemployment lower.",
                     "Check: higher output needs more workers, which fits lower unemployment.")),
        screen("The same event on two graphs",
               "Questions with two graphs ask whether you can carry one event across. Learn these pairs, and use the "
               "first graph to check the second.",
               ["AD shifts right: up and to the left along the short-run Phillips curve.",
                "SRAS shifts left: the short-run Phillips curve shifts right.",
                "The government borrows to spend: AD shifts right, and so does demand for loanable funds.",
                "Funds flow in from abroad: demand for the currency shifts right, and it appreciates."]),
    ],
    "mac_longrun": [
        screen("Plan: short run or long run?",
               "The two often have different answers, so mark the time first. In the short run a change in AD slides the "
               "economy along the SRPC. In the long run expected inflation catches up, the SRPC shifts, and "
               "unemployment is back at the natural rate, on the LRPC.",
               ["Unemployment below the natural rate: inflation is above what people expected.",
                "Higher expected inflation, or a harmful supply shock, shifts the SRPC up and to the right.",
                "Output per worker grows with physical capital, human capital and technology.",
                "Trap: getting out of a recession is a return to LRAS. Growth is LRAS itself shifting right."]),
        screen("Worked example: below the natural rate",
               "A country is at its natural rate of unemployment, 5%, with inflation of 2%, just as people expect. "
               "Along its short-run Phillips curve, 1 point less unemployment comes with 1 point more inflation. "
               "Rising AD pushes unemployment down to 3%, and the higher inflation lasts. What happens next?",
               ["Short run: stay on the same curve.",
                "Long run: expected inflation becomes the inflation people have been living with."],
               steps("1. Unemployment falls by 5 − 3 = 2 points along the SRPC.",
                     "2. Inflation rises by 2 points, to 2 + 2 = 4%.",
                     "3. People come to expect 4%. The SRPC shifts up by 2 points.",
                     "4. Unemployment returns to 5%, and inflation stays at 4%.",
                     "Check: on the new curve, 5% unemployment goes with 4% inflation, 2 points above the old curve.")),
        screen("From a deficit today to slower growth",
               "Growth questions often start with a government budget and end with output per worker years later. Write "
               "the links one under another, and check the direction at each.",
               ["Government borrows more: demand for loanable funds shifts right, and the real interest rate rises.",
                "Higher real rate: less private investment, so physical capital grows more slowly.",
                "Less capital for each worker: output per worker and LRAS grow more slowly.",
                "If the borrowing pays for schools or roads, that can add to capital and work the other way."]),
    ],
    "mac_trade": [
        screen("Plan: who needs which currency?",
               "To buy a country's goods or its assets, a foreigner first buys its currency, and pays by supplying "
               "another. So name the buyer, shift the demand for one currency and the supply of the other, and read the "
               "new exchange rate. Exports and imports come last.",
               ["“Pesos per dollar” goes up: the dollar appreciates and the peso depreciates.",
                "A currency appreciates: exports cost foreigners more, imports cost less, and net exports fall.",
                "Goods, services, income: current account. Stocks, bonds, factories: capital and financial account.",
                "Trap: write the units before you convert. Francs × dollars per franc = dollars."]),
        screen("Worked example: rates, dollars and jackets",
               "Real interest rates rise in the United States, and the price of one Canadian dollar goes from US$0.80 to "
               "US$0.75. What happens to the price an American pays for a C$60 jacket, and to the price a Canadian pays "
               "for US$90 shoes? What happens to U.S. net exports?",
               ["Canadians want U.S. bonds, so they buy U.S. dollars with Canadian dollars.",
                "One price needs multiplying, the other dividing."],
               steps("1. More demand for U.S. dollars: the U.S. dollar appreciates.",
                     "2. Jacket: 60 × 0.80 = US$48 before, and 60 × 0.75 = US$45 after.",
                     "3. Shoes: 90 ÷ 0.80 = C$112.50 before, and 90 ÷ 0.75 = C$120 after.",
                     "4. Americans import more, Canadians buy less from the U.S., and U.S. net exports fall.",
                     "Check: one U.S. dollar was C$1.25 and is now about C$1.33, so it did gain value.")),
    ],
}

MICRO = {
    "mic_basics": [
        screen("Plan: what does one more unit cost?",
               "Nearly every hard question here turns on the cost of one more unit. On a production possibilities curve "
               "it is the amount of the other good lost ÷ the units gained. For two producers, write a small table of "
               "those costs before you say who should make what.",
               ["Output per day given: cost of 1 A = units of B ÷ units of A. Hours per unit given: hours for A ÷ hours for B.",
                "Point inside the curve: resources are idle. Point outside: out of reach without growth or trade.",
                "Curve bowed outward: each unit costs more than the last. Straight line: each costs the same.",
                "Trap: judging the next unit by totals or past costs. Compare its extra benefit with its extra cost."]),
        screen("Worked example: one more step along the curve",
               "A valley can make these pairs: A, 0 cloth and 100 corn; B, 10 and 90; C, 20 and 70; D, 30 and 40; "
               "E, 40 and 0. It is at B. Each unit of cloth is worth 2.5 units of corn to its people. Which "
               "combination should it choose?",
               ["Each step adds 10 cloth. Its cost is the corn that is lost.",
                "Keep going while a unit of cloth is worth more than it costs."],
               steps("1. B to C costs 90 − 70 = 20 corn for 10 cloth: 2 corn each.",
                     "2. That is less than 2.5, so move to C.",
                     "3. C to D costs 70 − 40 = 30 corn for 10 cloth: 3 corn each.",
                     "4. That is more than 2.5, so stop at C.",
                     "Check: the cost of a unit of cloth goes 1, 2, 3, 4 along the curve, so it is bowed outward and "
                     "later steps cost still more.")),
    ],
    "mic_markets": [
        screen("Plan: two quantities, then the areas",
               "Surplus and tax questions are geometry once you have two things: the crossing before the change and the "
               "quantity after it. Write both quantities, the price buyers pay and the price sellers keep. Then each "
               "area is a triangle, ½ × base × height, or a rectangle.",
               ["Consumer surplus: under D, above the price buyers pay. Producer surplus: above S, below what sellers keep.",
                "Tax revenue = tax × new quantity. Deadweight loss = ½ × tax × fall in quantity.",
                "Ceiling below equilibrium: sellers decide the quantity. Floor above equilibrium: buyers decide it.",
                "Trap: the price buyers pay rises by less than the tax when both curves slope."]),
        screen("Worked example: a tax on sellers",
               "Demand runs from $20 at 0 units down to $10 at 100 units. Supply runs from $4 at 0 units up to $14 at "
               "100. A tax of $4 a unit is collected from sellers. Find the tax revenue and the deadweight loss. Who "
               "pays the tax?",
               ["The tax lifts supply by $4 at every quantity.",
                "Both lines change by $1 for every 10 units."],
               steps("1. Before: the curves cross at 80 units and $12.",
                     "2. After: S + tax starts at $8 and meets demand at 60 units and $14.",
                     "3. Sellers keep 14 − 4 = $10. Revenue: 4 × 60 = $240.",
                     "4. Deadweight loss: ½ × 4 × (80 − 60) = $40.",
                     "5. Buyers pay $2 more and sellers keep $2 less, so they share the tax equally.",
                     "Check: 2 + 2 = 4, the whole tax.")),
    ],
    "mic_graphs": [
        screen("Plan: quantity from the marginal curves",
               "On a graph of a firm, an employer or a bystander, get the quantity first, where two marginal curves "
               "cross. Then go straight up or down at that quantity to read a price, a wage or a cost. Reading the "
               "price at the crossing itself is the usual mistake.",
               ["Monopoly: MR = MC gives the quantity. Go up to D for the price and to ATC for the cost of a unit.",
                "One employer: MFC = MRP gives the workers. Go down to S for the wage.",
                "Externality: private curves give the market's quantity, and MSB = MSC gives the best one.",
                "Deadweight loss: the triangle between the quantity traded and the best quantity."]),
        screen("Worked example: a monopoly graph",
               "A monopolist's demand runs from $18 at 0 units to $0 at 180. Its marginal revenue runs from $18 at 0 "
               "units to $0 at 90. Marginal cost is $6 at every quantity and equals average total cost. Find its profit "
               "and the deadweight loss.",
               ["D falls $1 for every 10 units, and MR falls $2.",
                "The best quantity for society is where D meets MC."],
               steps("1. MR falls from 18 to 6 at 60 units. That is the quantity.",
                     "2. Go up to D at 60 units: the price is $12.",
                     "3. Profit: (12 − 6) × 60 = $360.",
                     "4. D meets MC at 120 units. Deadweight loss: ½ × (120 − 60) × (12 − 6) = $180.",
                     "Check: revenue 12 × 60 = $720, cost 6 × 60 = $360, and 720 − 360 = 360.")),
    ],
    "mic_elasticity": [
        screen("Plan: which percent goes on the bottom?",
               "Every elasticity is the percent change in a quantity ÷ the percent change that caused it. So name the "
               "cause first: the good's own price, another good's price, or income. Then read two things in the answer, "
               "its size and its sign.",
               ["Own price: size above 1 is elastic, and a price rise lowers total revenue. Below 1 it raises revenue.",
                "Income elasticity: positive, a normal good; negative, an inferior good.",
                "Cross-price elasticity: positive, substitutes; negative, complements.",
                "Trap: 1.5 and −1.5 describe the same response to price. Compare sizes, and drop the sign."]),
        screen("Worked example: price, crowd, café",
               "A museum raises its ticket from $10 to $11. Visitors fall from 400 to 340 a day, and meals sold in the "
               "café next door fall by 5%. Is demand for tickets elastic? What happens to ticket revenue? How are "
               "tickets and meals related?",
               ["The price of a ticket is the cause of both changes, so its percent change is on the bottom twice.",
                "Use percent changes from the starting values."],
               steps("1. Price: 1 ÷ 10 = up 10%. Visitors: 60 ÷ 400 = down 15%.",
                     "2. Price elasticity: 15 ÷ 10 = 1.5 in size, more than 1, so demand is elastic.",
                     "3. Revenue: 10 × 400 = $4,000 before, and 11 × 340 = $3,740 after. It falls.",
                     "4. Cross-price elasticity: −5 ÷ 10 = −0.5. Negative, so they are complements.",
                     "Check: with elastic demand a higher price should lower revenue, and it did.")),
        screen("Choosing a bundle: utils per dollar",
               "With a fixed budget, a buyer does best when the last dollar spent on each good adds the same utility. "
               "So divide each marginal utility by the price, then buy in order from the highest, until the money is "
               "gone.",
               ["At the best bundle, MU ÷ price is the same for every good.",
                "If one good gives more utils per dollar, buy more of it and less of the other."],
               steps("Juice costs $2 and gives 12, 10, 4 utils for cups 1 to 3. A sandwich costs $4 and gives 32, 20, 8. "
                     "The budget is $12.",
                     "1. Utils per dollar. Juice: 6, 5, 2. Sandwiches: 8, 5, 2.",
                     "2. Buy in order: sandwich 1 (8), juice 1 (6), then juice 2 and sandwich 2 (5 each).",
                     "3. Cost: 2 × 2 + 2 × 4 = $12, the whole budget.",
                     "Check: total utility is 12 + 10 + 32 + 20 = 74. Three sandwiches also cost $12 and give only 60.")),
    ],
    "mic_production": [
        screen("Plan: add two columns to the table",
               "Given workers and output, add a column for marginal product: the change in output from each worker. If "
               "the question is about hiring, add another, marginal product × price. Go down the rows and stop at the "
               "last worker who brings in at least the wage.",
               ["Diminishing returns begin with the first worker who adds less than the one before.",
                "Average product = output ÷ workers. It rises as long as marginal product is above it.",
                "The first worker may bring in less than the wage. Look at the later rows before you stop.",
                "Trap: the largest marginal product is not the best number to hire. Compare with the wage."]),
        screen("Worked example: how many bakers?",
               "With 0 to 5 bakers, a stall makes 0, 12, 30, 45, 56 and 62 pies a day. A pie sells for $4 and a baker "
               "is paid $50 a day. Both markets are competitive. With which baker do diminishing returns begin, and how "
               "many should the stall hire?",
               ["The first question needs marginal product only.",
                "The second needs marginal product × $4, set beside $50."],
               steps("1. Marginal products: 12, 18, 15, 11, 6.",
                     "2. Baker 3 is the first to add less than the one before (15 after 18), so diminishing returns "
                     "begin there.",
                     "3. Marginal product × $4: 48, 72, 60, 44, 24.",
                     "4. Baker 3 brings in $60, above $50. Baker 4 brings in $44. Hire 3.",
                     "Check: revenue − wages is 120 − 100 = $20 with 2 bakers, 180 − 150 = $30 with 3 and "
                     "224 − 200 = $24 with 4.")),
        screen("Long-run words and two key prices",
               "In the short run one input is fixed, so diminishing returns can set in. In the long run all inputs "
               "change together, and the questions ask what happens to cost per unit as the whole firm grows.",
               ["Double every input and output doubles: constant returns to scale. Long-run average cost stays level.",
                "Minimum efficient scale: the smallest output at which long-run average cost is lowest.",
                "Break-even price: the lowest point of ATC. Shutdown price: the lowest point of AVC.",
                "Average fixed cost falls at every step, because the same cost is spread over more units."]),
    ],
    "mic_costs": [
        screen("Plan: go back to total cost",
               "Do not add or subtract averages taken at two quantities. Work with totals. When a question mixes cost "
               "measures, turn each average into a total (average × quantity), do the sum there, and divide again at "
               "the end if an average is asked for.",
               ["Fixed cost = total cost at zero output = (ATC − AVC) × quantity.",
                "Marginal cost = the change in total cost. A change in rent leaves it alone; a change in materials moves it.",
                "Run or shut down: compare price with AVC. Profit or loss: compare price with ATC.",
                "Trap: economic profit also subtracts implicit costs, such as pay the owner gives up elsewhere."]),
        screen("Worked example: two prices, one cost table",
               "At 0 to 5 units an hour, a firm's total cost is $30, $50, $64, $84, $112 and $150. It is a price taker. "
               "How many units should it make at a price of $30? What should it do if the price falls to $21?",
               ["Turn total cost into marginal cost once, and use it for both prices.",
                "At the lower price there are two losses to compare."],
               steps("1. Marginal costs of units 1 to 5: 20, 14, 20, 28, 38.",
                     "2. At $30, make 4: unit 5 would cost 38. Profit: 4 × 30 − 112 = $8.",
                     "3. At $21, make 3: unit 4 would cost 28. Loss: 84 − 3 × 21 = $21.",
                     "4. Shutting down would lose the fixed cost, $30. So keep producing 3.",
                     "Check: AVC at 3 units is (84 − 30) ÷ 3 = $18, below the price of $21.")),
    ],
    "mic_competition": [
        screen("Plan: the firm today, the industry later",
               "Work in this order. Find the quantity where MC meets the price line. Compare the price with AVC there, "
               "to decide whether the firm runs at all. Compare it with ATC, for profit or loss. Then ask whether firms "
               "will enter or leave, which shifts market supply.",
               ["Profit = (P − ATC) × Q. Shutting down loses the fixed cost, (ATC − AVC) × Q.",
                "Entry or exit stops when the price is back at the lowest ATC, where economic profit is zero.",
                "Demand rises, costs constant, long run: the same price, the same output per firm, more firms.",
                "Trap: a loss is no reason to shut down while the price covers AVC."]),
        screen("Worked example: a loss now, and later?",
               "A competitive firm's MC meets the market price of $9 at 500 units. At that quantity ATC is $12 and AVC "
               "is $7. The lowest ATC of every firm in the industry is $11. What should the firm do now, and where is "
               "the price heading in the long run?",
               ["Two losses to compare: running and shutting down.",
                "Long run: a loss makes some firms leave."],
               steps("1. 9 is above AVC of 7, so produce 500 units.",
                     "2. Loss from running: (12 − 9) × 500 = $1,500.",
                     "3. Loss from shutting down: fixed cost, (12 − 7) × 500 = $2,500.",
                     "4. Long run: firms leave, supply shifts left, and the price rises to $11, the lowest ATC. The firms "
                     "that stay earn zero economic profit.",
                     "Check: 1,500 is less than 2,500, so running is the better choice today.")),
        screen("Two kinds of efficiency",
               "Questions about long-run equilibrium often ask which kind of efficiency has been reached. In perfect "
               "competition the price line touches the lowest ATC, and both kinds hold at once.",
               ["Allocative efficiency: P = MC. Society makes the right quantity.",
                "Productive efficiency: P = the lowest ATC. Each unit is made at the least cost.",
                "Normal profit is zero economic profit. The owner earns as much as elsewhere, and stays.",
                "Sunk cost: already paid and gone. Leave it out of the decision."]),
    ],
    "mic_imperfect": [
        screen("Plan: one firm's graph, or two firms' table?",
               "For one firm with power over price, find where MR = MC and go up to demand for the price. For two rivals, "
               "use the payoff table: hold one firm's choice fixed, compare the other firm's two payoffs, and mark the "
               "better one. Do this for each firm against each choice.",
               ["Dominant strategy: the same choice is marked against both of the rival's choices.",
                "Nash equilibrium: a cell where both payoffs are marked.",
                "Monopolistic competition, long run: P = ATC, P above MC, and output short of the lowest ATC.",
                "Trap: a Nash equilibrium need not be the cell with the highest total. Change one choice at a time."]),
        screen("Worked example: early or late?",
               "Two bakeries choose to open early or late. Daily profits, Crust's first, then Crumb's: both early, $40 "
               "and $30. Crust early, Crumb late, $70 and $35. Crust late, Crumb early, $30 and $60. Both late, $60 and "
               "$50. What will happen?",
               ["Copy the four cells into a two-by-two table first.",
                "Four comparisons in all: two for each bakery."],
               steps("1. Crust, if Crumb is early: 40 beats 30. If Crumb is late: 70 beats 60. Early is dominant.",
                     "2. Crumb, if Crust is early: 35 (late) beats 30. If Crust is late: 60 (early) beats 50. Crumb has "
                     "no dominant strategy.",
                     "3. Crust will open early, and Crumb's best reply to that is late.",
                     "4. Nash equilibrium: Crust early, Crumb late, with $70 and $35.",
                     "Check: from there Crust would drop to 60 and Crumb to 30 by switching alone.")),
        screen("What changes output, and what only profit?",
               "Taxes, fees and new ways of charging hit a monopolist in different places. Ask whether the change "
               "touches marginal cost or marginal revenue. If it touches neither, price and output stay where they were.",
               ["Tax on each unit: marginal cost rises, so output falls and price rises.",
                "Perfect price discrimination: it sells until P = MC. No deadweight loss, and no consumer surplus."],
               steps("Buyers will take 1, 2, 3, 4 or 5 units at $30, $26, $22, $18 or $14. Each unit costs $10.",
                     "1. Revenue: 30, 52, 66, 72, 70. Marginal revenue: 30, 22, 14, 6, −2.",
                     "2. One price: unit 3 adds 14, unit 4 only 6. Sell 3 at $22. Profit 66 − 30 = $36.",
                     "3. Tax of $5 a unit: cost is 15, so sell 2 at $26. Profit 52 − 30 = $22.",
                     "4. Flat fee of $5 instead: still 3 at $22. Profit 36 − 5 = $31.",
                     "Check: only the tax changed the price.")),
    ],
    "mic_factors": [
        screen("Plan: what a worker adds, what one costs",
               "Compare two numbers for each worker: marginal revenue product, what the worker brings in, and marginal "
               "factor cost, what the worker adds to the wage bill. In a competitive labor market the second is just "
               "the wage. A single employer must raise everyone's pay to hire one more, so it is above the wage.",
               ["MRP = marginal product × product price, for a price taker. A higher product price raises hiring.",
                "Single employer: the number of workers from MFC = MRP, then the wage from supply at that number.",
                "Least cost: marginal product ÷ input price is equal for every input. If not, buy more of the higher one.",
                "Trap: with a single employer, a minimum wage can raise employment."]),
        screen("Worked example: the only employer in town",
               "To hire 1, 2, 3, 4 or 5 workers, a town's only employer must pay all of them $10, $12, $14, $16 or $18 an "
               "hour. Their marginal revenue products are $26, $22, $20, $16 and $12. How many does it hire, at what "
               "wage? What if a minimum wage of $16 is set?",
               ["Build the wage bill first, then its changes.",
                "Under the minimum wage, the first 4 workers each add $16."],
               steps("1. Wage bill: 10, 24, 42, 64, 90. Marginal factor cost: 10, 14, 18, 22, 26.",
                     "2. Worker 3 brings in 20 and adds 18. Worker 4 brings in 16 and adds 22.",
                     "3. Hire 3, and pay the supply wage for 3: $14.",
                     "4. With a $16 minimum, worker 4 adds 16 and brings in 16, so hire 4.",
                     "Check: worker 5 would still need $18 and bring in only 12.")),
        screen("Why does this job pay what it pays?",
               "The naming questions give a short story about pay. Look for the reason behind the wage: the product, the "
               "job itself, the worker's skills, or the number of employers.",
               ["The product sells better, so more workers are wanted: derived demand.",
                "The job is dangerous, dirty or at night, and pays extra for it: a compensating differential.",
                "Pay above the least the worker would accept: economic rent.",
                "Training makes a worker more productive: human capital, which raises MRP."]),
    ],
    "mic_failure": [
        screen("Plan: market quantity, best quantity, gap",
               "First decide whether outsiders are harmed or helped. A harm puts MSC above the sellers' supply; a benefit "
               "puts MSB above the buyers' demand. Mark two quantities: where the market stops, and where MSB = MSC. "
               "The gap between the private and the social curve is the tax or subsidy.",
               ["Harm: the market makes too much, and a tax on each unit corrects it.",
                "Benefit: the market makes too little, and a subsidy for each unit corrects it.",
                "Tax revenue or subsidy cost = gap × the best quantity, since that is what is traded afterward.",
                "Trap: the best amount of a harmful good is rarely zero. Stop where MSB = MSC."]),
        screen("Worked example: smoke at $3 a sack",
               "Demand for charcoal runs from $14 at 0 sacks to $4 at 200 sacks. Supply runs from $2 at 0 sacks to $12 at "
               "200. The smoke from making a sack does $3 of harm to the neighbors. Find the market quantity, the best "
               "quantity, the tax that reaches it, and the deadweight loss without the tax.",
               ["MSC is supply + $3 at every quantity.",
                "Each line changes by $1 for every 20 sacks."],
               steps("1. Market: demand and supply cross at 120 sacks and $8.",
                     "2. Best: MSC starts at $5 and meets demand at 90 sacks and $9.50.",
                     "3. Tax: $3 a sack. It raises 3 × 90 = $270.",
                     "4. Without it, 120 − 90 = 30 sacks too many are made. On the last one, MSC is $3 above the "
                     "benefit: ½ × 30 × 3 = $45.",
                     "Check: at 90 sacks sellers keep 9.50 − 3 = $6.50, which is supply's price at 90.")),
        screen("Sorting goods, and reading a Lorenz curve",
               "To sort a good, ask two questions. Does one person's use leave less for others? Can people who do not pay "
               "be kept out? For a Lorenz curve, pick one point on the horizontal axis and read both curves there.",
               ["Yes and yes: private good. No and no: public good, which invites free riders.",
                "Uses it up, but no one can be kept out: common resource, which tends to be overused.",
                "The poorest 60% receive 40% of income: the richest 40% receive the other 60%.",
                "Curve closer to the line of equality: incomes more equal, Gini coefficient lower."]),
    ],
    "mic_policy": [
        screen("Plan: find the quantity after the rule",
               "A tax, a tariff, a quota or a price limit changes how much is traded. Find the new price each side faces, "
               "then the quantity each side wants at it. With trade, home buyers and home sellers both respond to the "
               "home price, and imports fill the gap between them. Areas come last.",
               ["Tariff: home price = world price + tariff. Revenue = tariff × the imports that are left.",
                "Rent ceiling below the market: people want more and owners offer less. The number offered is rented.",
                "Type of tax: compare tax ÷ income for two incomes. Share rises: progressive. Share falls: regressive.",
                "Trap: the same dollar amount from everyone is regressive. The same percent is proportional."]),
        screen("Worked example: a tariff on sugar",
               "A small country buys sugar at the world price of $4 a bag. At $4, buyers want 160 bags and home growers "
               "offer 40. A tariff of $2 is added. At $6, buyers want 140 bags and growers offer 60. The curves are "
               "straight lines. Who gains, who loses, and how much?",
               ["Imports = quantity wanted − home output, at each price.",
                "Change in surplus = change in price × the average of the two quantities."],
               steps("1. Imports fall from 160 − 40 = 120 to 140 − 60 = 80 bags.",
                     "2. Tariff revenue: 2 × 80 = $160.",
                     "3. Growers gain 2 × (40 + 60) ÷ 2 = $100.",
                     "4. Buyers lose 2 × (160 + 140) ÷ 2 = $300.",
                     "5. Deadweight loss: 300 − 100 − 160 = $40.",
                     "Check: two triangles, one for each side of the market. ½ × 2 × 20 = $20 each, and 20 + 20 = 40.")),
        screen("Regulated prices and tax rates",
               "Two more sets of terms are easy to mix up. For a regulated monopoly, ask which curve the price is set "
               "equal to. For a tax, ask whether the question means the next dollar or the whole income.",
               ["Socially optimal price: P = MC. A natural monopoly would lose money there and need a subsidy.",
                "Fair-return price: P = ATC. The firm breaks even, with less output than at P = MC.",
                "Marginal rate: the tax on the next dollar. Average rate: total tax ÷ income.",
                "A tax on each unit changes MC and output. A lump-sum tax changes only profit."]),
    ],
}

HARD = {**MACRO, **MICRO}
