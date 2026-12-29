"""The written questions of topics_apmacro.py: one situation, one thing to work out.

Each line is ``_q(id, tier, skill, prompt, right, four wrong answers with their notes, why)``.
All people, firms, countries and figures are invented. The economics follows the course
description (docs/fact-checks/v321-apmacro.md)."""
from __future__ import annotations

from .history_sets import table

B, I, A, F_, M, S, P, L, T = ("mac_basics", "mac_indicators", "mac_adas", "mac_fiscal", "mac_money", "mac_assets", "mac_monetary", "mac_longrun", "mac_trade")
G = "mac_gdp"
SUB = "reasoning"
_ROWS = []


def _q(id, tier, skill, prompt, right, wrong, why, source=None):
    assert len(wrong) == 4, id
    _ROWS.append({"id": id, "difficulty": tier, "source": source, "questions": [(skill, SUB, prompt, right, wrong, why)]})


def _set(id, tier, skill, source, *questions):
    _ROWS.append({"id": id, "difficulty": tier, "source": source, "questions": [(skill, SUB, p, r, w, y) for p, r, w, y in questions]})


# ------------------------------------------------------------------- 1.1 Scarcity

_q("scarcity-capital", "easy", B, "A bakery uses land, workers, ovens, and money borrowed from a bank. Which of these is physical capital?",
   "The ovens", [("The money borrowed from the bank", "Money can buy capital, but it bakes nothing. In economics capital means goods that are used to make other goods."),
                 ("The skill of the head baker", "What a worker knows how to do is human capital."), ("The land that the bakery stands on", "Land is a resource of its own: nobody made it."),
                 ("The bread that is ready to be sold", "Bread is what the bakery makes, not something it uses to make more.")],
   "Physical capital is goods that people have made in order to produce other goods.")
_q("scarcity-water", "medium", B, "In one mountain town anyone can take as much spring water as they like, and nobody goes without. In a desert town water is sold by the liter. What does the difference show?",
   "Water is scarce only in the desert town: using it there has a cost",
   [("Water is scarce in both towns, since everyone needs it to live", "A need does not make a thing scarce. In the mountain town nobody has to give anything up to have more."),
    ("Water is scarce in neither town, since both of them have a supply of it", "Having some of a good is not enough. In the desert town people want more than there is at no cost."),
    ("Water is scarce only in the mountain town, where nobody pays for it", "A price of zero there goes with plenty: one person's use leaves no less for others."),
    ("Water is scarce only in the desert town, because its sellers have chosen to ask for money", "The price is a result of scarcity, not its cause: bringing water to a desert uses resources.")],
   "A thing is scarce when wants are greater than what is available, so that having more of it has a cost.")
_q("scarcity-double", "medium", B, "Suppose a country's output of every good and service doubled overnight. What would happen to scarcity?",
   "It would remain, because people would still want more than the larger output could provide",
   [("It would end, because everyone would then have enough of every good", "Wants grow with what is possible. Time, land and workers would still have to be shared out among uses."),
    ("It would remain, because prices would double along with the output", "Scarcity is not about prices. It is about wants and the resources to meet them."),
    ("It would end, because the country could then stop trading with others", "Trade is one way to deal with scarcity. More output does not make choices free."),
    ("It would become worse, because firms would run out of customers", "Unsold goods would be a surplus in some markets, which is a different thing.")],
   "Scarcity is a gap between wants and resources. More output makes the gap smaller but does not close it.")
_q("scarcity-free-vaccine", "hard", B, "A student says: “The government gives this vaccine to everyone free of charge, so it is not scarce.” Which reply is best?",
   "It is scarce, because making it used up workers and materials",
   [("It is scarce, because not everyone who is offered a free vaccine will want to take it", "If few people wanted it, that would make it less scarce, not more."),
    ("It is not scarce, because its price is zero and the clinics have not run out of it", "A price of zero to the patient does not mean that it cost nothing to make."),
    ("It is not scarce, because the government can always order more doses of it", "More doses would use more workers and materials, which then could not make other things."),
    ("It is scarce, because goods that the government provides are made in small amounts", "The amount alone does not decide it. What matters is that making it uses up scarce resources.")],
   "Resources used for one thing are not available for another. Someone else may pay, but the opportunity cost is still there.")

# ------------------------------------------------------------------- 1.4 and 1.5 Demand and supply

_q("demand-move", "easy", B, "The price of strawberries falls from $4 to $3 a box, nothing else changes, and a market sells more boxes. Which describes this?",
   "A movement along the demand curve", [("A shift of the demand curve to the right", "The curve already shows how much people buy at $3. Only a change in something other than the price of strawberries moves it."),
                                         ("A shift of the demand curve to the left", "People buy more here, and it is the price that has changed, not the curve."),
                                         ("A shift of the supply curve to the right", "That could be a reason for the lower price, but buying more at $3 is what the demand curve shows."),
                                         ("A movement along the supply curve", "Along the supply curve a lower price goes with a smaller quantity.")],
   "A change in a good's own price changes the quantity demanded: a move along the curve, not a new curve.")
_q("demand-left", "medium", B, "Which event would shift the demand curve for rice, a normal good, to the left?",
   "The price of potatoes, eaten in place of rice, falls",
   [("The price of rice rises after a poor harvest", "That moves buyers along the demand curve. The curve itself stays where it is."), ("The incomes of families who buy rice rise", "For a normal good, more income shifts demand to the right."),
    ("Farmers plant less rice than they did last year", "That shifts the supply curve, not the demand curve."), ("Shoppers expect the price of rice to rise next month", "They would buy more now, before the price goes up: demand shifts to the right.")],
   "When a substitute becomes cheaper, people want less rice at every price.")
_q("supply-right", "medium", B, "Which event would shift the supply curve for wooden chairs to the right?",
   "The price of lumber falls", [("The price of wooden chairs rises", "Makers then offer more chairs, but that is a move along the supply curve."), ("The wage of carpenters rises", "Labor is an input. When it costs more, supply shifts to the left."),
                                ("Wooden chairs come into fashion", "That shifts the demand curve."), ("A tax is placed on each chair that is made", "A tax adds to the cost of each chair, so supply shifts to the left.")],
   "Lumber is an input. When it costs less, makers offer more chairs at every price.")

# ------------------------------------------------------------------- 2.2 Limitations of GDP

_q("gdp-limits-childcare", "easy", G, "Dana paid a day care center to look after her two children. This year she leaves her job and looks after them herself. What happens to measured GDP?",
   "It falls, although the children are still cared for", [("It stays the same, since the children are still cared for", "GDP counts care that is bought and sold. Care by a parent is not in it."),
                                                          ("It rises, since a parent's care is worth more than a center's", "Whatever it is worth, unpaid work at home is not counted."),
                                                          ("It falls, but only by the amount of Dana's old pay", "The day care center's sales are gone from GDP too."),
                                                          ("It stays the same, since Dana is still working", "Her work at home is not sold in a market, so it is not in GDP.")],
   "GDP leaves out nonmarket work. Dana's paid job and the care she paid for both drop out of it.")
_q("gdp-limits-garden", "easy", G, "Which of these adds to a family's well-being without adding to GDP?",
   "Vegetables that the family grows and eats", [("Vegetables that the family buys at a farm stand", "Those are sold in a market, so they are counted."), ("A visit to a doctor that insurance pays for", "The service is bought and sold, whoever pays, so it is counted."),
                                                               ("A new roof put on the family's house by a contractor", "The contractor is paid, so the work is counted."), ("A public library built by the family's town", "Government purchases are part of GDP.")],
   "Food that is grown and eaten at home never passes through a market, so it is left out.")
_q("gdp-limits-hours", "medium", G, "Two countries have the same real GDP per person. People in Alta work 1,500 hours a year on average, and people in Brenna work 2,000. What does a comparison of their GDP leave out?",
   "People in Alta have more free time, which GDP does not count", [("People in Alta produce less in each hour of work than people in Brenna", "They make the same output in fewer hours, so they produce more in each hour."),
                                                                  ("People in Brenna earn more a year, which GDP does not count", "Output per person, and so income per person, is the same in both."),
                                                                  ("Prices in Brenna are higher, which GDP does not take into account", "Real GDP is adjusted for prices, and nothing here is said about them."),
                                                                  ("Alta has fewer people, which GDP per person does not show", "Dividing by population already takes the number of people into account.")],
   "Leisure has value, but it is not bought in a market. The same GDP with fewer hours of work leaves people more time for other things.")
_q("gdp-limits-storm", "medium", G, "A storm destroys 2,000 houses. Over the next year builders replace them all. How does the measured GDP of that year treat this?",
   "It counts the new houses and takes nothing off for the old ones", [("It counts the new houses and takes off the value of the old ones", "GDP measures new production. The loss of things made earlier is not subtracted."),
                                                                     ("It leaves out the new houses, since they only replace old ones", "New houses are investment, whatever stood there before."),
                                                                     ("It leaves out both, since the number of houses is the same", "GDP counts what was built in the year, not how many houses there are."),
                                                                     ("It takes off the value of the old houses and leaves out the new ones", "Neither is right: building is counted, and the loss is not.")],
   "GDP is a flow of new output. It can rise after a disaster although people are no better off than before.")
_set("gdp-limits-shares", "medium", G, table("Two countries with 10 million people each", ["Measure", "Korvia", "Lunden"], [["GDP per person", "$40,000", "$40,000"], ["Top tenth's share", "24%", "50%"], ["Hours worked", "1,700", "1,700"]]),
     ("The second row shows what share of all income goes to the richest tenth of the people. What does GDP per person fail to show about these two countries?",
      "A typical family has a lower income in Lunden than in Korvia", [("A typical family has a higher income in Lunden than in Korvia", "Half of Lunden's income goes to one person in ten, which leaves less for the rest."),
                                                                      ("Total income is larger in Lunden than in Korvia", "The two have the same population and the same GDP per person, so their totals are equal."),
                                                                      ("People in Korvia have more free time than people in Lunden", "The table gives the same hours of work in both countries."),
                                                                      ("Output per hour of work is higher in Korvia than in Lunden", "GDP per person and hours are the same, so output per hour is too.")],
      "GDP per person is an average. With the same average, more at the top means less for everyone else."),
     ("In Lunden, what is the average income of the nine tenths of the people who are not in the richest tenth?",
      "About $22,200", [("$20,000", "Half of all income is $200 billion, but it is shared by 9 million people, not by all 10 million."), ("$40,000", "That is the average for the whole country, the richest tenth included."),
                        ("$36,000", "Taking a tenth of the people away does not take away a tenth of the income: the richest tenth has half."), ("About $44,400", "That divides all of Lunden's income by 9 million people. Half of it goes to the richest tenth.")],
      "All income is 10 million × $40,000 = $400 billion. The other half, $200 billion, is shared by 9 million people: about $22,200 each."))
_q("gdp-limits-village", "hard", G, "Real GDP per person in Tamsin is one quarter of that in Orland. In Tamsin most families grow their own food, sew clothes and build houses with their neighbors. In Orland people buy these things. What follows?",
   "The gap in what people have to live on is smaller than the GDP figures suggest",
   [("The gap in what people have to live on is larger than the GDP figures suggest", "Work that GDP misses is more common in Tamsin, so adding it would raise Tamsin's figure more."),
    ("People in Tamsin have one quarter of the goods that people in Orland have", "That would be so only if GDP counted everything people make for themselves."),
    ("People in Tamsin are at least as well off as people in Orland once home production is counted", "Home production makes the gap smaller. Nothing here says that it closes it."),
    ("The two figures cannot be compared at all, because the countries use different currencies", "The statement gives a ratio, so the figures have been put in the same units.")],
   "GDP leaves out what families make for themselves. Where they make a great deal, it understates what they have.")
_q("gdp-limits-air", "hard", G, "A town's new smelter raises the value of the metal it produces by $50 million a year. The smoke causes $8 million of illness and damage to crops, and $3 million is spent on doctors. How do these amounts enter GDP?",
   "The metal and the doctors add to GDP, and the damage takes nothing off",
   [("The metal adds to GDP, and the damage and the doctors are taken off", "GDP adds up final goods and services. It takes nothing off for harm, and medical care is a service."),
    ("The metal adds to GDP, the damage is taken off, and the doctors are left out", "Harm to health is not subtracted, and what is paid to doctors is counted."),
    ("The metal adds to GDP, and the damage and the doctors are both left out", "The damage is left out, but the doctors' services are bought and sold, so they count."),
    ("The metal, the damage and the doctors all add to GDP", "The damage is not a good or a service, so it is not added.")],
   "GDP counts output that is sold, even output that repairs harm, and has no entry for the harm itself. That is one reason it is not a measure of well-being.")
_q("gdp-limits-quality", "hard", G, "A phone maker sells as many phones as last year at the same price, but this year's phones take better pictures and last a year longer. Suppose the statistics count phones and dollars only. How do they describe the change?",
   "Real GDP shows no growth, so they miss a gain to buyers", [("Real GDP shows growth, since better phones are a larger output", "On this method output is the number of phones, and that has not changed."),
                                                              ("Real GDP shows a fall, since phones will be replaced less often", "Sales this year are the same as last year."),
                                                              ("Nominal GDP shows growth and real GDP does not, since prices rose", "The price and the number of phones are the same, so both measures are unchanged."),
                                                              ("Real GDP shows no growth, and that is right, since nothing has changed", "Buyers get a better phone for the same money. The count misses that.")],
   "A change in quality is hard to measure. When it is missed, GDP understates the growth in what people get.")

# ------------------------------------------------------------------- 2.3 Unemployment

_q("unemp-natural-age", "medium", I, "The labor force of a country grows older. Older workers change jobs less often than young ones. All else equal, what happens to the natural rate of unemployment?",
   "It falls, because fewer people are between jobs at any time", [("It rises, because older workers are more likely to retire", "People who retire leave the labor force and are not counted as unemployed."),
                                                                  ("It does not change, because it is set by the central bank", "No one sets it. It depends on the labor force and on how jobs and workers are matched."),
                                                                  ("It falls, because cyclical unemployment becomes smaller", "The natural rate leaves cyclical unemployment out."),
                                                                  ("It does not change, because it is the same in every country and year", "It can move slowly as the labor force changes.")],
   "The natural rate is frictional plus structural unemployment. Fewer job changes mean less frictional unemployment.")
_q("unemp-half-time", "medium", I, "A factory in a slump keeps all of its 600 workers but cuts each one from 40 hours a week to 20. They would rather work full time. How does this change the unemployment rate?",
   "It does not change, since all 600 still have jobs", [("It rises, since half of the hours have been lost", "The rate counts people, not hours."), ("It rises, since 300 full-time jobs have been lost", "No one has lost a job, so no one is added to the unemployed."),
                                                         ("It falls, since the firm avoided laying anyone off", "It does not rise, but no unemployed person has found a job either."),
                                                         ("It rises, since they are looking for more hours", "Someone who works part time counts as employed, even one who wants more hours.")],
   "The unemployment rate counts part-time workers as employed. That is one reason it can understate how weak the market for labor is.")
_q("unemp-new-website", "medium", I, "A new website matches job seekers with employers in days, where the search used to take weeks. Which kind of unemployment falls, and what does that do to the natural rate?",
   "Frictional unemployment, so the natural rate falls", [("Frictional unemployment, so the natural rate does not change", "Frictional unemployment is part of the natural rate."), ("Cyclical unemployment, so the natural rate falls", "Cyclical unemployment comes from a slump in spending, and it is not part of the natural rate."),
                                                         ("Structural unemployment, so the natural rate falls", "The website finds jobs that people can already do. It does not give them new skills."),
                                                         ("Cyclical unemployment, so the natural rate does not change", "The website does not raise total spending. It shortens the search for a job.")],
   "Time spent looking for a job that exists is frictional unemployment. Less of it lowers the natural rate.")

# ------------------------------------------------------------------- 2.4 Price indices

_q("cpi-bias-why", "easy", I, "The consumer price index tends to overstate the rise in the cost of living. Which is a reason?",
   "Its basket stays the same when people switch to goods whose prices rose less", [("It leaves out food and fuel, whose prices change the most", "The index covers what households buy, food and fuel included."),
                                                                                  ("It covers goods that only firms and governments buy", "It covers what consumers buy. The GDP deflator is the broader measure."),
                                                                                  ("It counts the price of a good again each time the good is sold", "It compares the cost of one basket in two years. Nothing is counted twice."),
                                                                                  ("It gives more weight to goods that people have stopped buying", "The weights stay fixed. They are not raised for goods that people give up.")],
   "Pricing an unchanged basket ignores what people save by switching. This is called substitution bias.")
_q("cpi-bias-pension", "medium", I, "A pension goes up each year by the rise in the consumer price index. Suppose the index overstates the true rise in the cost of living by half a point a year. What happens to the pension over time?",
   "It slowly buys more, because it grows faster than living costs", [("It slowly buys less, because prices rise faster than the index", "The index rises faster than living costs, not more slowly."), ("It always buys the same, because it is tied to the index", "It is tied to the index, and the index rises more than the true cost of living."),
                                                                     ("It slowly buys less, because the index is only an average", "The error described here goes one way: it makes the pension grow too fast."),
                                                                     ("It buys the same, because the error is the same every year", "An error of half a point a year adds up: after ten years it is about 5%.")],
   "If true living costs rise 2.5% and the pension rises 3%, its purchasing power grows by about half a point a year.")
_q("cpi-deflator-coffee", "medium", I, "A country grows no coffee, and its households drink a great deal of it. The world price of coffee doubles. How are its price indexes affected directly?",
   "The CPI rises, and the GDP deflator does not", [("The GDP deflator rises, and the CPI does not", "Households buy the coffee, so it is in the CPI. The country does not produce it, so it is not in the deflator."), ("Both rise by the same amount", "The deflator covers only what the country produces."),
                                                   ("Neither rises, since the coffee is made abroad", "The CPI covers what households buy, wherever it was made."), ("The CPI rises, and the GDP deflator falls", "Imports are not part of the deflator, so it is not moved in either direction.")],
   "The CPI prices what consumers buy, imports included. The GDP deflator prices what the country produces.")
_q("cpi-quality", "hard", I, "This year's model of a washing machine costs 6% more than last year's, and it uses half as much water. A price index records a rise of 6%. What is wrong with that figure as a measure of inflation?",
   "It is too high, since part of the extra price pays for a better machine", [("It is too low, since it leaves out the money that buyers save on water", "Savings on water make the machine worth more, so the rise for the same quality is smaller, not larger."),
                                                                             ("It is right, since buyers do pay 6% more than they paid last year", "They pay more, but they also get more. Inflation is a rise in the price of the same thing."),
                                                                             ("It is too low, since the maker's costs may have risen by more than 6%", "An index follows prices, not the maker's costs."),
                                                                             ("It is right, since a price index has to ignore quality to be fair", "Ignoring quality is what makes the figure misleading.")],
   "Inflation is the rise in the price of the same good. When quality improves, some of the higher price is not inflation, so an index that misses it overstates inflation.")

# ------------------------------------------------------------------- 2.5 Costs of inflation

_q("inflation-expected-ten", "medium", I, "In Norra, prices rise 10% a year. Everyone expected that when they signed loans and set wages. In Sudra, prices also rise 10%, but everyone had expected 2%. Where does inflation move wealth from lenders to borrowers?",
   "In Sudra only, because the loans there did not allow for it", [("In Norra only, because the loans there charge a higher rate", "The higher rate makes up for the inflation, so lenders in Norra lose nothing by it."), ("In both, because prices rose by the same amount in each", "What matters is how far inflation differs from what was built into the contracts."),
                                                                  ("In neither, because borrowers repay the full amount they owe", "In Sudra they repay dollars that buy much less than the lenders had counted on."),
                                                                  ("In both, because lenders always lose when prices rise", "Lenders who expect inflation ask for a higher nominal rate.")],
   "Inflation that is expected is built into nominal interest rates and wages. Only the unexpected part moves wealth.")
_q("inflation-falling-prices", "hard", I, "Ruth borrowed $60,000 at a fixed rate to buy farm machinery. Neither she nor the bank expected prices to change. Over the next years all prices, those of her crops included, fall 3% a year. Who gains and who loses?",
   "The bank gains and Ruth loses, since each dollar she repays is worth more", [("Ruth gains and the bank loses, since each dollar she repays is worth more", "Dollars that are worth more are good for the one who receives them."),
                                                                                ("Ruth gains and the bank loses, since everything she buys is cheaper", "Her crops sell for less too, and her payments do not go down."),
                                                                                ("Neither gains, since the payments are fixed in dollars", "Payments that are fixed in dollars are exactly the ones whose real value changes."),
                                                                                ("The bank gains and Ruth loses, since the interest rate on her loan goes up", "The rate she pays is fixed. It is the value of each dollar that has gone up.")],
   "Unexpected deflation moves wealth from borrowers to lenders: Ruth has to sell more crops to make the same payment.")

# ------------------------------------------------------------------- 2.7 Business cycles

_set("cycle-table", "medium", I, table("Real GDP of a country by quarter ($ trillions)", ["Quarter", "Year 1", "Year 2"], [["First", "20.0", "19.6"], ["Second", "20.5", "19.4"], ["Third", "20.2", "19.7"], ["Fourth", "19.9", "20.1"]]),
     ("When did the business cycle reach its peak and its trough?", "A peak in the second quarter of Year 1 and a trough in the second quarter of Year 2",
      [("A peak in the fourth quarter of Year 2 and a trough in the second quarter of Year 1", "At a peak output is highest before it falls: 20.5 in Year 1. At a trough it is lowest before it rises."),
       ("A peak in the second quarter of Year 1 and a trough in the first quarter of Year 2", "Output was still falling then. It went on down to 19.4 in the next quarter."),
       ("A peak in the first quarter of Year 1 and a trough in the fourth quarter of Year 1", "Those are the first and last figures of the year. Look for where the rise and the fall turn."),
       ("A peak in the second quarter of Year 2 and a trough in the second quarter of Year 1", "The two are the wrong way round: 20.5 is the top and 19.4 is the bottom.")],
      "Output stops rising at 20.5 and stops falling at 19.4."),
     ("What was most likely happening to unemployment between the fourth quarter of Year 1 and the first quarter of Year 2?", "It was rising, as firms needed fewer workers to make less",
      [("It was falling, as more people gave up looking for work", "Some may give up, but the main effect of falling output is that firms lay workers off."), ("It was falling, as lower prices led firms to hire", "The table shows output falling, and with it the need for workers."),
       ("It was steady, as unemployment depends on the size of the labor force", "In a recession the number of jobs falls, whatever the size of the labor force."),
       ("It was rising, as firms had reached full employment", "Unemployment rises here because output is falling away from full employment.")],
      "Real GDP fell from 19.9 to 19.6. In a recession cyclical unemployment rises."))
_q("cycle-turning", "easy", I, "A country's real GDP grew for six years. Then it fell for nine months, and after that it began to grow again. What is the point at which the fall ended called?",
   "A trough", [("A peak", "A peak is where growth ends and the fall begins."), ("An expansion", "An expansion is the whole period of growth, not one point."), ("A contraction", "The contraction is the nine months of falling output, not the point at which it ended."),
                ("An output gap", "An output gap is the distance between actual and potential output.")],
   "The turning points of a business cycle are peaks and troughs. At a trough output stops falling.")
_q("cycle-early-expansion", "hard", I, "Real GDP has grown for two quarters since a recession ended, yet unemployment is well above its natural rate. How can both be true?",
   "Output is rising but is still below potential output", [("Output has passed potential output, so firms are laying workers off", "Output above potential goes with unemployment below its natural rate."), ("The natural rate has fallen to zero during the recession", "Even at full employment some workers are between jobs, so the natural rate is above zero."),
                                                           ("Real GDP counts only goods, so services may still be shrinking", "Real GDP counts goods and services."), ("A country in an expansion is always at full employment", "An expansion is a period of rising output. It starts from the bottom, far from full employment.")],
   "An expansion begins at the trough, where the output gap is negative. Unemployment returns to its natural rate only when the gap has closed.")

# ------------------------------------------------------------------- 3.1 Aggregate demand

_q("ad-move-or-shift", "medium", A, "The price level falls by 2%. Savings now buy more, so households spend more. What does this look like on the AD-AS graph?",
   "A movement down along the AD curve", [("A shift of the AD curve to the right", "Spending rose because the price level changed. The curve already shows that."), ("A shift of the AD curve to the left", "Households buy more, not less, and the curve itself has not moved."),
                                         ("A movement up along the SRAS curve", "This is about how much buyers want, and the price level fell."), ("A shift of the SRAS curve to the left", "Nothing here changed the costs of firms.")],
   "This is the wealth effect, one of the reasons why AD slopes down. A change in the price level itself moves the economy along AD.")
_q("ad-shift-left", "medium", A, "Which event would shift a country's aggregate demand curve to the left?",
   "Its currency gains value, and foreigners buy less from it", [("Its price level rises, and households spend less", "A change in the price level is a movement along AD, not a shift."), ("Its central bank lowers interest rates, and firms borrow to build", "More investment shifts AD to the right."),
                                                                       ("Its workers win higher wages, and firms' costs rise", "Higher costs shift short-run aggregate supply."), ("Its government raises benefit payments, and households spend them", "More consumption shifts AD to the right.")],
   "Net exports are part of aggregate demand. When they fall for a reason other than the price level, AD shifts to the left.")

# ------------------------------------------------------------------- 3.3 and 3.4 Aggregate supply

_q("sras-along", "medium", A, "Spending rises, and the economy moves up along its SRAS curve. What happens to inflation and unemployment?",
   "Inflation rises and unemployment falls, since wages lag behind prices", [("Inflation rises and unemployment rises, since firms' costs go up", "That is a shift of SRAS to the left. Here the economy moves along the curve to a larger output."), ("Inflation falls and unemployment falls, since firms sell more goods", "Moving up along SRAS means a higher price level."),
                                                                           ("Inflation rises and unemployment stays the same, since wages rise at once", "If wages rose at once, output would not change. SRAS slopes up because they do not."),
                                                                           ("Inflation falls and unemployment rises, since buyers go without", "That is a move down along the curve.")],
   "With wages fixed for a time, a higher price level makes each unit more profitable. Firms produce more and hire more. This is the short-run trade-off.")
_q("sras-if-flexible", "hard", A, "Suppose every wage and input price in a country rose by 5% on the same day that the price level rose by 5%. What would its short-run aggregate supply curve look like?",
   "Vertical, since a higher price level would not make output more profitable", [("Horizontal, since firms would sell any amount at the going price level", "That would need costs that stay the same. Here costs rise with prices."), ("Upward sloping, since a higher price level always brings out more output", "It does so only because some wages and input prices lag behind."),
                                                                                ("Downward sloping, since firms would hire fewer workers at higher wages", "Pay and prices rise by the same percent, so hiring is no more and no less worthwhile."),
                                                                                ("Vertical, since firms would be unable to raise output at any price", "They could produce more. They have no reason to, because profit in real terms is unchanged.")],
   "SRAS slopes up because of sticky wages and prices. Take the stickiness away, and it stands where LRAS stands.")
_q("sras-expectations", "medium", A, "Workers and firms come to expect inflation of 6% where they expected 3%, and they build it into new contracts. What happens in the short run?",
   "SRAS shifts to the left, so output falls and the price level rises", [("SRAS shifts to the right, so output rises and the price level falls", "Higher wages raise costs, which moves SRAS the other way."), ("AD shifts to the left, so output falls and the price level falls", "The change is in what it costs to produce, not in how much buyers want."),
                                                                        ("LRAS shifts to the left, so output falls for good", "The country's workers, capital and technology are the same, so its full-employment output is too."),
                                                                        ("Nothing shifts, since the economy moves up along SRAS", "A change in expected inflation changes costs at every price level, so the curve moves.")],
   "A rise in expected inflation raises nominal wages and other costs at once. That is a shift of SRAS.")
_q("lras-right", "easy", A, "Which event would shift a country's long-run aggregate supply curve to the right?",
   "Many skilled workers move into the country", [("The price level rises by 4%", "LRAS is vertical: a change in the price level leaves full-employment output as it is."), ("The government sends each household a check", "That raises spending, so it shifts AD."),
                                                 ("The central bank lowers interest rates for a few months", "In the short run that shifts AD, not LRAS."), ("Workers agree to lower pay during a slump", "Lower wages shift SRAS and bring output back to full employment. They do not raise full employment.")],
   "LRAS moves when the economy can produce more with everything in use: more workers, more capital or better technology.")
_q("lras-short-long", "medium", A, "What separates the short run from the long run in the AD-AS model?",
   "In the long run every wage and price has had time to adjust", [("In the long run the government has had time to act", "The long run does not depend on policy. Wages and prices adjust without it."), ("The short run lasts one year, and the long run lasts ten", "The two are not a number of years. They depend on whether wages and prices have adjusted."),
                                                                  ("In the long run the economy has had time to grow", "Growth is a shift of LRAS. The long run in this model is a full adjustment of wages and prices."),
                                                                  ("In the short run wages and prices are flexible, and in the long run they are fixed", "It is the other way round: contracts and habits hold some of them in place only for a time.")],
   "In the short run some input prices are fixed, so output can be away from its full-employment level. In the long run they are flexible, and it cannot.")

# ------------------------------------------------------------------- 3.9 Automatic stabilizers

_set("stabilizers-budget", "medium", F_, table("One country, before and during a recession ($ billions). No tax or spending law was changed.", ["Item", "Before", "Recession"],
     [["Real GDP", "1,000", "900"], ["Taxes", "220", "180"], ["Transfers", "100", "125"], ["Purchases", "130", "130"]]),
     ("What happened to the government's budget, and why?", "It went from a deficit of $10 billion to one of $75 billion, because incomes fell",
      [("It went from a deficit of $10 billion to one of $75 billion, because the government chose to act", "No law was changed. Taxes and transfers moved with incomes."), ("It went from a surplus of $90 billion to one of $50 billion, because incomes fell", "Transfers are spending too. Take them away from taxes along with purchases."),
       ("It went from a deficit of $10 billion to one of $50 billion, because taxes fell", "That counts the fall in taxes only. Transfers also rose by $25 billion."), ("It stayed the same, because purchases of goods and services did not change", "Purchases are one part of the budget. Taxes fell and transfers rose.")],
      "Before: 220 − 100 − 130 = −10. In the recession: 180 − 125 − 130 = −75. Taxes fall and benefits rise by themselves when incomes fall."),
     ("Take disposable income as real GDP less taxes plus transfers. By how much did it fall, against the fall of $100 billion in real GDP?", "By $35 billion, so households could go on spending more than if they had borne the whole fall",
      [("By $100 billion, so households bore the whole fall in real GDP themselves", "Lower taxes and higher transfers made up part of the loss."), ("By $60 billion, so households bore a little more than half of the fall", "That counts the lower taxes and leaves out the $25 billion of added transfers."),
       ("By $75 billion, so households bore three quarters of the fall in real GDP", "That counts the added transfers and leaves out the lower taxes."), ("It rose by $65 billion, so households had more to spend than they had before", "That is the sum of the lower taxes and the higher transfers. Real GDP fell by more.")],
      "Before: 1,000 − 220 + 100 = 880. In the recession: 900 − 180 + 125 = 845. The fall is 35, about a third of the fall in GDP."))
_q("stabilizers-two-countries", "medium", F_, "Arvo and Benna are hit by the same fall in exports. In Arvo taxes rise and fall with income, and people who lose their jobs receive benefits. Benna has a fixed tax per person and no benefits. What happens?",
   "Output falls less in Arvo, because disposable income falls less there", [("Output falls less in Benna, because its government keeps more revenue", "Benna's revenue holds up because its people go on paying the same tax out of lower incomes, so they cut their spending more."), ("Output falls by the same amount in both, because the shock is the same", "The first fall in spending is the same. What households do next is not."),
                                                                           ("Output falls less in Arvo, because its government passes a stimulus bill", "Nothing here needs a new law. Taxes fall and benefits rise by themselves."), ("Output falls less in Benna, because workers there look for jobs harder", "The question turns on how total spending holds up, and in Benna it holds up less.")],
   "Taxes that move with income and benefits for the jobless keep up consumption, so the fall in spending is smaller.")
_q("stabilizers-boom", "medium", F_, "How do automatic stabilizers work in a boom?", "Tax receipts rise and benefit payments fall, which slows the growth of spending",
   [("Tax receipts fall and benefit payments rise, which slows the growth of spending", "That is what happens in a recession, and it holds spending up."), ("Lawmakers raise tax rates and cut benefits, which slows the growth of spending", "New laws are discretionary policy. Automatic stabilizers need none."),
    ("The central bank raises interest rates, which slows the growth of spending", "That is monetary policy, and somebody has to decide on it."), ("Tax receipts rise and benefit payments fall, which speeds up the growth of spending", "Households keep less of each added dollar, so spending grows more slowly.")],
   "As incomes rise, people pay more tax and fewer of them need benefits. This keeps the economy from overheating as much as it would.")
_q("stabilizers-balanced-rule", "hard", F_, "A country's constitution requires its budget to be balanced every year. A recession begins. What does the rule lead to?",
   "Higher taxes or lower spending, which make the recession deeper", [("Lower taxes or higher spending, which make the recession milder", "In a recession receipts fall and benefits rise, so a deficit opens. The rule forbids it."), ("No change in the budget, since a recession does not affect receipts", "Tax receipts fall when incomes fall."),
                                                                     ("A larger national debt, since the government has to borrow", "The rule stops it from borrowing."), ("Higher taxes or lower spending, which make the recession milder", "Both take spending away just when there is too little of it.")],
   "The rule undoes the automatic stabilizers. The government must close the deficit by cutting demand further.")
_q("stabilizers-lag", "hard", F_, "Why do automatic stabilizers begin to work sooner than a tax cut that lawmakers pass to fight a recession?",
   "The rules are already law, so payments change when incomes do", [("They are larger than a tax cut, so they reach more people in less time", "They are often smaller than a stimulus bill. Speed comes from the rules being in place."), ("They are paid for by the central bank, so lawmakers need not raise money", "They run through the government's own taxes and transfers."),
                                                                                ("They are used only in recessions, so nobody argues about when to begin", "They work in booms too, in the other direction."), ("They change interest rates, which firms and households notice at once", "They change taxes and transfers, not interest rates.")],
   "Discretionary policy has to be noticed, debated and passed. An automatic stabilizer skips those lags.")

# ------------------------------------------------------------------- 4.1 Financial assets

_q("assets-order", "easy", S, "Which list runs from the most liquid asset to the least liquid?", "Cash, shares of a large company, a house",
   [("A house, shares of a large company, cash", "That is the reverse order: cash can be spent at once."), ("Shares of a large company, cash, a house", "Shares have to be sold before the money can be spent. Cash does not."),
    ("Cash, a house, shares of a large company", "Shares can be sold in a moment. Selling a house takes weeks or months."), ("A house, cash, shares of a large company", "A house is the slowest of the three to turn into money.")],
   "Liquidity is how quickly an asset can be turned into cash at close to its full value.")
_q("assets-old-bond", "medium", S, "A bond was issued for $1,000 and pays $60 a year. It now sells for $1,200. What does this show about interest rates since it was issued?",
   "They have fallen: a buyer now earns 5% on the price", [("They have risen: a buyer now earns 6% on the price", "$60 is 6% of $1,000, but the buyer pays $1,200."), ("They have risen: the bond is worth more than before", "When interest rates rise, old bonds with a fixed payment lose value."),
                                                          ("They have not changed: the bond still pays $60 a year", "The payment is fixed. It is the price that moves with interest rates."), ("They have fallen: a buyer now earns 7.2% on the price", "Divide the $60 by the price. 7.2% would be the $1,200 multiplied by 6% and divided by $1,000.")],
   "$60 ÷ $1,200 = 5%, less than the 6% of the day it was issued. Buyers pay more for an old bond when new ones pay less.")
_q("assets-cost-of-cash", "medium", S, "The interest rate on short-term bonds goes from 2% to 6%. What does it now cost, for a year, to keep $500 in cash, and what will people do?",
   "$30 of interest given up, so they will hold less cash", [("$10 of interest given up, so they will hold more cash", "That is the cost at the old rate of 2%."), ("$30 of interest given up, so they will hold more cash", "A higher cost of holding cash gives a reason to hold less of it."),
                                                            ("Nothing, since cash is always worth its face value", "Cash that sits in a drawer could have earned interest as a bond."), ("$20 of interest given up, so they will hold less cash", "That is the rise in the cost. The full cost is 6% of $500.")],
   "The opportunity cost of holding money is the interest that other assets pay: 6% × $500 = $30.")
_q("assets-risk", "medium", S, "A government bond pays 3% a year. The bond of a new restaurant chain pays 9%. Both run for five years. What explains why anyone would buy the government bond?",
   "The chain may fail to pay, and its higher rate makes up for that risk", [("The government bond will be worth more than the other in five years", "Each bond repays the amount borrowed, if it is repaid. The difference is in how sure that is."), ("Savers cannot see the rates that different bonds pay", "The rates are public. Savers choose the lower one for a reason."),
                                                                           ("The chain's bond is a share of the firm, so it pays no fixed interest", "A bond is a loan with fixed interest. A share is a part of the ownership."), ("The government bond pays a higher real rate, since inflation lowers only the other one", "Inflation takes the same amount away from both.")],
   "Assets differ in return, liquidity and risk. Savers accept a lower return for a safer asset.")
_q("assets-rate-cut-holders", "hard", S, "Market interest rates fall. Kofi already owns a ten-year bond with a fixed payment. Lena is about to buy one like it. How does the change affect them?",
   "Kofi's bond is worth more, and Lena will earn a lower return", [("Kofi's bond is worth less, and Lena will earn a higher return", "That is what happens when market rates rise."), ("Kofi's bond is worth more, and Lena will earn a higher return", "Lena pays the higher price for the same payments, so her return is lower."),
                                                                   ("Kofi's bond is worth the same, and Lena will earn a lower return", "Its payments are fixed, but buyers will now pay more to get them."), ("Kofi's bond is worth less, and Lena will earn a lower return", "Lena's part is right. Old bonds that pay more than new ones rise in price.")],
   "Bond prices and interest rates move in opposite directions: good for those who hold bonds, less good for those who buy them next.")

# ------------------------------------------------------------------- 4.5 to 4.7 Money market, monetary policy, loanable funds

_q("moneymarket-surplus", "medium", M, "In the money market the interest rate is above its equilibrium. What brings it down?",
   "People buy bonds with the money they do not want to hold, and bond prices rise", [("People sell bonds to get the money that they want to hold, and bond prices fall", "That happens when the rate is below equilibrium and people want more money than there is."), ("Banks print more money until everyone holds the amount they want", "The supply of money is set by the central bank, not by the need for it."),
                                                                                    ("The central bank has to act, since the market cannot reach equilibrium alone", "Buying and selling bonds moves the rate without any action by the central bank."), ("People spend less on goods, so the demand for money shifts to the left", "The curve does not move. The rate falls and people move along it.")],
   "At a rate that is too high, the quantity of money supplied is larger than people want to hold. They buy bonds, bond prices rise, and the interest rate falls.")
_q("moneymarket-vertical", "medium", M, "In a graph of the money market, why is the supply of money drawn as a vertical line?",
   "The central bank sets it, whatever the interest rate is", [("People want the same amount of money at every interest rate", "That would be a vertical demand curve. In fact people hold less money when the rate is higher."), ("The amount of money can never change", "The central bank can change it, which moves the line to the left or to the right."),
                                                             ("Banks lend more when the interest rate is higher", "That would make the line slope up."), ("The interest rate is fixed by law", "The rate is set where the supply and the demand for money cross.")],
   "Given the monetary base that the central bank chooses, the supply of money does not depend on the nominal interest rate.")
_q("monetary-lag", "medium", P, "In April a report shows that output fell in the winter. In June the central bank cuts its policy rate. Firms begin new projects the next spring. Which parts of this are lags of monetary policy?",
   "The wait for the report, and the time that firms take to respond", [("The wait for the report only, since a rate cut works at once", "Firms take months to plan and borrow. That is a lag too."), ("The time that firms take to respond only, since data come out at once", "The fall in the winter was not known until April. Seeing a problem takes time."),
                                                                      ("None of them, since a central bank does not need a vote in Congress", "It decides faster than lawmakers, but it still has to see the problem and wait for the economy to respond."),
                                                                      ("None of them, since the policy rate changed within a day", "The rate moves at once. Spending does not.")],
   "Monetary policy has lags in recognizing a problem and in the response of the economy, although the decision itself can be quick.")
_q("monetary-same-purchase", "hard", P, "Two central banks each buy $10 billion of bonds. In Ostra reserves are limited and the reserve requirement is 10%. In Pellia reserves are ample. Where does the purchase lower the policy rate, and why?",
   "In Ostra, because there the quantity of reserves sets the rate", [("In Pellia, because banks there have more reserves to lend", "With more reserves than they need, banks lend no more when they get another $10 billion."), ("In both, because the same amount of reserves is added in each", "Where reserves are ample, adding to them leaves the rate at the interest paid on reserves."),
                                                                             ("In neither, because buying bonds does not change reserves", "The central bank pays for the bonds with reserves, so reserves rise in both."), ("In Pellia, because a central bank there also pays interest on reserves", "That payment is a floor. It holds the rate where it is.")],
   "In Pellia the supply of reserves crosses the flat part of demand. To move the rate, its central bank has to change its administered rates.")
_q("monetary-chain-raise", "medium", P, "A central bank whose banks hold ample reserves wants to bring inflation down. Which chain describes what it does?",
   "It raises the interest on reserves, loans cost more, and spending slows", [("It lowers the interest on reserves, loans cost less, and prices fall", "Cheaper loans raise spending and push prices up."), ("It raises the interest on reserves, banks lend more, and spending slows", "When banks earn more on reserves, they are less willing to lend."),
                                                                            ("It sells a few bonds, reserves run short, and the policy rate rises", "With ample reserves a small sale leaves plenty, and the rate stays where it is."), ("It raises taxes, households have less to spend, and prices rise more slowly", "A central bank does not set taxes. That is fiscal policy.")],
   "With ample reserves the administered rates do the work. Higher market rates reduce investment and consumption, so aggregate demand falls.")
_q("loanable-shortage", "medium", S, "In the market for loanable funds, the real interest rate is below its equilibrium. What happens next?",
   "Borrowers want more than savers offer, so the real interest rate rises", [("Savers offer more than borrowers want, so the real interest rate falls", "That is the case when the rate is above its equilibrium."), ("Borrowers want more than savers offer, so the supply curve shifts to the right", "The curves do not move. The rate changes, and both sides move along their curves."),
                                                                           ("Savers offer more than borrowers want, so the demand curve shifts to the right", "At a low rate savers offer little, and no curve has a reason to move."), ("Nothing happens until the central bank changes the interest rate", "This rate is set by saving and borrowing. Lenders can ask for more when borrowers compete.")],
   "At a rate that is too low there is a shortage of loanable funds, and borrowers bid the rate up until the two quantities are equal.")
_q("loanable-budget-surplus", "hard", S, "A government that ran a balanced budget begins to run a surplus and uses it to pay back debt. Households save the same as before. What happens to national saving and to private investment?",
   "National saving rises, the real interest rate falls, and investment rises", [("National saving falls, the real interest rate rises, and investment falls", "A budget deficit would do that. A surplus is public saving."), ("National saving stays the same, since households save the same amount", "National saving is private plus public saving, and public saving has gone up."),
                                                                               ("National saving rises, the real interest rate rises, and investment falls", "More funds to lend push the rate down, not up."), ("National saving rises, but investment stays the same, since firms did not save more", "Firms borrow what others save. At a lower real rate they borrow and invest more.")],
   "A surplus adds to the supply of loanable funds, which lowers the real interest rate and makes more projects worth doing.")

# ------------------------------------------------------------------- 5.1 Fiscal and monetary policy together

_q("mix-hold-rates", "hard", L, "A government raises its spending and borrows to pay for it. Reserves are limited, and the central bank adds to them by just enough to keep interest rates where they were. Compared with the same spending and no action by the central bank, what happens to real GDP in the short run?",
   "It rises by more, because no private investment is crowded out", [("It rises by less, because the central bank works against the government", "Adding to reserves is expansionary. Both push aggregate demand the same way."), ("It rises by the same amount, because interest rates have not changed", "Without the central bank, interest rates would have risen and cut investment. That is the difference."),
                                                                     ("It rises by more, because the government no longer has to borrow", "The government still borrows. The central bank only keeps the rate from rising."), ("It rises by less, because more money in the economy pushes prices up", "Prices do rise more, but as a result of the larger rise in aggregate demand.")],
   "Borrowing alone would push interest rates up and investment down. Here the central bank holds rates steady, so the whole effect of the spending remains.")
_q("mix-pulling-apart", "medium", L, "Lawmakers cut taxes sharply. The central bank, worried about inflation, raises its administered interest rates. Real GDP ends up where it began. What has changed?",
   "Consumption is higher and private investment is lower", [("Consumption is lower and private investment is higher", "Tax cuts raise disposable income, and higher interest rates make it dearer to invest."), ("Consumption and private investment are both higher", "Then total spending would have grown, and it has not."),
                                                             ("Nothing, since the two policies cancel each other", "They cancel in their effect on total output, not in what the output is made of."), ("The price level has fallen, and nothing else is different", "With aggregate demand back where it was, the price level is too.")],
   "Both policies push interest rates up: the government borrows more, and the central bank raises its rates. The tax cut feeds consumption while investment pays for it.")
_q("mix-deep-recession", "easy", L, "A country is in a deep recession. Which pair of actions would raise aggregate demand the most?",
   "Higher government purchases and lower administered interest rates", [("Higher government purchases and higher administered interest rates", "Higher rates reduce investment, which works against the purchases."), ("Lower government purchases and lower administered interest rates", "Lower rates help, but the cut in purchases works against them."),
                                                                        ("Higher income taxes and lower administered interest rates", "Lower rates help, but higher taxes reduce consumption."), ("Lower income taxes and higher administered interest rates", "The tax cut helps, but higher rates reduce investment.")],
   "Both actions are expansionary: one adds spending directly, and the other makes loans cheaper for firms and households.")

# ------------------------------------------------------------------- 5.2 The Phillips curve

_q("phillips-lrpc-right", "medium", L, "New rules make it harder for people to move to regions where jobs are open. The change is lasting. What happens to the Phillips curves?",
   "The long-run curve shifts to the right, as the natural rate rises", [("The long-run curve shifts to the left, as the natural rate falls", "More people without work who could fill an open job elsewhere means more structural unemployment."), ("The long-run curve stays where it is, since it is always vertical", "It is vertical, but it stands at the natural rate, and that has changed."),
                                                                         ("The economy moves down along the short-run curve, as demand falls", "Total spending has not changed. The match between jobs and workers has."), ("The short-run curve becomes vertical, as the trade-off ends", "In the short run lower unemployment still goes with higher inflation.")],
   "A worse match between workers and jobs raises structural unemployment, which is part of the natural rate. LRPC stands at the natural rate.")
_q("phillips-supply-shock", "medium", L, "A drought destroys crops across a country, and food and transport costs jump. How does this show in the Phillips curve model in the short run?",
   "The short-run curve shifts to the right, so inflation and unemployment can both rise", [("The economy moves up along the short-run curve, so inflation rises and unemployment falls", "That is what a rise in aggregate demand does. Here costs have risen, and output falls."), ("The short-run curve shifts to the left, so inflation and unemployment can both fall", "That is what a fall in costs would do."),
                                                                                            ("The long-run curve shifts to the right, so the natural rate of unemployment rises", "The shock passes. It does not change how well workers are matched with jobs."), ("The economy moves down along the short-run curve, so inflation falls and unemployment rises", "That is what a fall in aggregate demand does.")],
   "A supply shock that raises costs shifts SRAS to the left and SRPC to the right.")

# ------------------------------------------------------------------- 5.3 Money growth and inflation

_set("money-growth-table", "medium", L, table("Average growth a year over 20 years. Velocity did not change.", ["Country", "Money", "Real GDP", "Prices"], [["Arda", "4%", "3%", "1%"], ["Belmar", "13%", "2%", "11%"], ["Corin", "31%", "1%", "30%"], ["Dovany", "9%", "4%", "?"]]),
     ("How fast did prices rise in Dovany?", "5% a year", [("9% a year", "That is the growth of money. Growth in output takes up some of it."), ("13% a year", "Take the growth of output away from the growth of money; do not add it."), ("4% a year", "That is the growth of real GDP."),
                                                           ("2.25% a year", "Growth rates in the equation of exchange are added and subtracted, not divided.")],
      "With steady velocity, the growth of money is about equal to the growth of prices plus the growth of real GDP: 9% − 4% = 5% a year."),
     ("Which conclusion do the four countries support?", "In the long run, faster money growth goes with faster inflation, not with faster growth in output",
      [("In the long run, faster money growth goes with faster growth in output, not with faster inflation", "Corin's money grew fastest, and its output grew most slowly."), ("In the long run, faster money growth goes with both faster inflation and faster growth in output", "The part on inflation is right. Growth in output is no higher where money grew faster."),
       ("In the long run, inflation depends on the growth of output and not on the growth of money", "Output grew at similar rates in all four. Inflation differed as money growth did."), ("In the long run, money growth, inflation and the growth of output have nothing to do with each other", "The countries line up in the same order by money growth and by inflation.")],
      "From Arda to Corin money growth and inflation rise together, while real GDP grows between 1% and 4% everywhere."))
_q("money-neutral-double", "medium", L, "An economy is at full employment. Its central bank doubles the money supply and then holds it there. Velocity does not change. Compare the economy many years later with one in which the money supply had not changed.",
   "Prices and wages are twice as high, and real output is the same", [("Prices are the same, and real output is twice as large", "Output depends on workers, capital and technology, which more money does not change."), ("Prices and real output are each about 40% higher", "In the long run the whole effect falls on prices."),
                                                                       ("Prices are twice as high, and real wages are half as large", "Nominal wages catch up in the long run, so real wages are the same."), ("Prices, wages and real output are all the same as before", "With the same output and twice the money, the price level has to change.")],
   "In the long run a change in the money supply has no effect on real output. By MV = PY, the price level changes in proportion.")
_q("money-short-then-long", "hard", L, "An economy is in long-run equilibrium when its central bank lowers interest rates and keeps the money supply larger from then on. Which describes real GDP and the price level?",
   "Real GDP rises and then returns to where it was, and the price level ends higher", [("Real GDP rises and stays higher, and the price level ends higher", "Once wages have caught up with prices, output is back at its full-employment level."), ("Real GDP rises and stays higher, and the price level ends where it was", "Neither lasts: output returns, and prices keep the rise."),
                                                                                       ("Real GDP does not change at any time, and the price level ends higher", "Wages are slow to adjust, so output does rise for a while."), ("Real GDP rises and then returns to where it was, and so does the price level", "The part on output is right. AD stays further to the right, so the price level stays higher.")],
   "AD shifts right, and output and prices rise. Then higher wages move SRAS to the left until output is back at LRAS, at a still higher price level.")
_q("money-velocity-falls", "hard", L, "Over one year the money supply grows 7%, real output grows 3%, and people spend each dollar less often, so that velocity falls 4%. About how fast does the price level rise?",
   "0%", [("4%", "That leaves velocity out: 7 − 3 = 4."), ("8%", "Velocity fell, so take the 4% away; do not add it."), ("3%", "That is the growth of money less the fall in velocity. Growth in output absorbs that too."), ("6%", "That adds the growth of output to 7 − 4. Take it away.")],
   "Growth of prices ≈ growth of money + growth of velocity − growth of output = 7 − 4 − 3 = 0.")
_q("money-sustained", "easy", L, "For fifteen years prices in a country have risen by more than 20% a year. What is the most likely cause?",
   "The money supply has grown much faster than output year after year", [("Oil and food became dearer in the first of the fifteen years", "One rise in costs raises the price level once. It does not keep it rising for fifteen years."), ("The government has balanced its budget in each of the years", "That gives no reason for prices to rise, year after year."),
                                                                          ("Output has grown much faster than the money supply year after year", "More goods and little more money would hold prices down."), ("Unemployment has been above its natural rate in each of the years", "Slack in the labor market slows inflation down.")],
   "Many things can raise prices once. A rise that goes on for years takes money growing too fast for years.")
_q("money-nominal-rate", "hard", L, "A country's money supply has grown so that inflation is steady at 2%. The central bank lets money grow faster, and inflation settles at 7%. The real interest rate in the long run is 3% in both cases. What happens to nominal interest rates in the long run?",
   "They rise from 5% to 10%, along with inflation", [("They fall from 5% to 0%, as more money makes loans cheaper", "More money can lower rates in the short run. In the long run expected inflation catches up."), ("They stay at 5%, as the real interest rate has not changed", "The real rate is the nominal rate less inflation. With the same real rate and more inflation, the nominal rate must be higher."),
                                                                         ("They rise from 5% to 7%, as nominal rates are equal to inflation", "Then lenders would earn nothing in real terms."), ("They rise from 2% to 7%, as nominal rates follow the price level", "Those are the rates of inflation. Add the real rate of 3%.")],
   "Nominal rate = real rate + expected inflation: 3 + 2 = 5% before and 3 + 7 = 10% after.")

# ------------------------------------------------------------------- 5.4 Deficits and the national debt

_q("debt-surplus-year", "easy", L, "A government owes $3,000 billion. This year it has a budget surplus of $40 billion. What happens to the national debt?",
   "It falls to $2,960 billion, if the surplus is used to repay it", [("It falls to zero, since a surplus means the government owes nothing", "A surplus is for one year. The debt is what is left from many years."), ("It rises to $3,040 billion, since every budget adds to the debt", "Only a deficit adds to it."),
                                                                      ("It stays at $3,000 billion, since a surplus has nothing to do with debt", "The surplus gives the government money with which to repay part of the debt."), ("It falls to $40 billion, since the debt is the balance of the year", "$40 billion is this year's balance. It is taken off the total that is owed.")],
   "The deficit or surplus is a flow for one year. The debt is the total that is owed, and a surplus lowers it.")
_q("debt-smaller-deficit", "medium", L, "A government's budget deficit was $90 billion two years ago, $60 billion last year and $30 billion this year. What happened to the national debt over the three years?",
   "It rose every year, by less each time", [("It fell every year, by less each time", "Every one of the three years had a deficit, which adds to the debt."), ("It fell to a third of what it was", "The deficit fell to a third. The debt went on rising."), ("It rose every year, by more each time", "The amounts added were 90, 60 and 30."),
                                             ("It stayed the same after the first year", "A smaller deficit is still a deficit.")],
   "Any deficit adds to the debt. A shrinking deficit means that the debt grows more slowly.")
_q("debt-interest-burden", "medium", L, "A country's government spent 5% of its tax revenue on interest ten years ago and spends 18% now. Its tax rates have not changed. Which describes the burden this places on it?",
   "It has less left for schools and roads, unless it borrows more", [("It has more left for schools, roads and defense, since the debt pays interest to it", "The government pays the interest. Those who own its bonds receive it."), ("It has as much left as before, since interest is paid out of new money", "Interest has to be paid from revenue or from new borrowing."),
                                                                                     ("It has less left for a few years, until the debt pays itself back", "A debt shrinks only when the budget is in surplus."), ("It has as much left as before, since its people hold some of the bonds", "Paying interest to one's own people still uses up revenue that could have gone elsewhere.")],
   "Interest on the debt has an opportunity cost: the same money cannot be used for anything else. Borrowing to pay it adds to the debt.")
_q("debt-recession", "medium", L, "In a recession a government changes no law, yet its budget goes from balance to a deficit. Why?",
   "Incomes fall, so taxes fall and benefits rise", [("Interest rates rise, so the government has to pay more on its debt", "In a recession interest rates tend to fall as firms borrow less."), ("Prices rise, so the government pays more for what it buys", "In most recessions spending falls, and so does inflation."),
                                                                    ("Exports rise, so the government collects less in tariffs", "Tariffs are charged on imports."), ("Workers retire, so the government collects taxes from fewer people", "The main reason is the fall in incomes across the whole economy.")],
   "Taxes and transfers move with incomes. The deficit grows by itself in a recession and shrinks in an expansion.")

# ------------------------------------------------------------------- 5.5 Crowding out

_q("crowding-order", "easy", L, "Put these in the order in which crowding out works: (1) private investment falls, (2) the government borrows more, (3) the real interest rate rises, (4) the demand for loanable funds rises.",
   "2, 4, 3, 1", [("2, 3, 4, 1", "The rate rises because more is being borrowed, so demand has to move first."), ("4, 2, 1, 3", "The government's borrowing is what raises the demand for funds, and firms react to the higher rate."), ("3, 1, 2, 4", "The rate does not rise by itself. The government's borrowing comes first."),
                  ("2, 4, 1, 3", "Firms cut investment because the rate has gone up, so the rate comes before investment.")],
   "Government borrowing raises the demand for loanable funds, which raises the real interest rate, and at the higher rate firms borrow and invest less.")
_q("crowding-firm", "medium", L, "A government begins to run large deficits. Which event is an example of crowding out?",
   "A bus company drops a plan for a new depot when the rate on its loan goes from 6% to 8%", [("A bus company drops a plan for a new depot when its sales fall in a recession", "The plan was dropped for lack of customers, not because of a higher interest rate."), ("A bus company buys more buses when the government hires it to carry students", "That is private spending that rises because of government spending."),
                                                                                             ("A family cuts its spending when the government raises its income tax", "Higher taxes are a way to avoid borrowing. Crowding out works through interest rates."), ("A family sells its shares when it needs money to pay for a wedding", "Selling shares to spend the money has nothing to do with government borrowing.")],
   "Crowding out is the fall in interest-sensitive private spending when government borrowing raises the real interest rate.")
_q("crowding-open", "hard", L, "Two governments begin to borrow the same added amount. In Marl savers abroad lend freely to anyone who pays a little more interest. Tarn has no dealings with other countries' savers. Where is more private investment crowded out?",
   "In Tarn, since no foreign funds come in to hold the real interest rate down", [("In Marl, since foreign savers lend to the government and not to firms", "Whomever they lend to, their funds add to supply and hold the rate down for all borrowers."), ("In Marl, since funds from abroad push the real interest rate up", "More supply of loanable funds pushes the rate down."),
                                                                                   ("In both alike, since the two governments borrow the same amount", "The rise in demand is the same. How far the rate rises depends on supply."), ("In neither, since government spending makes up for any private spending", "Output may be made up for. The question is about private investment, which falls where the rate rises.")],
   "In Marl the inflow of foreign funds meets most of the added demand, so the real interest rate rises little and firms go on investing.")
_q("crowding-long-run", "medium", L, "For twenty years a government borrows to pay for benefits, and private investment is lower than it would have been. What is the likely effect after twenty years?",
   "Workers have less capital to use, so output per worker is lower than it could have been", [("Workers have more capital to use, so output per worker is higher than it could have been", "Lower investment means that fewer machines and buildings are added."), ("Prices are lower than they could have been, so real output is higher than it could have been", "Government borrowing for benefits gives no reason for lower prices or more output."),
                                                                                             ("Output per worker is the same, since crowding out matters only in the short run", "The interest rate changes in the short run. The missing capital is missing for years."), ("There are fewer workers, so output per worker is higher than it could have been", "Crowding out changes the amount of capital, not the number of workers.")],
   "Crowding out slows the growth of the stock of physical capital, and with it economic growth.")
_q("crowding-what-for", "hard", L, "Two governments borrow the same amount, and the real interest rate rises by the same amount. One spends the money on ports and rail lines, the other on larger payments to retired people. How do the effects on long-run growth compare?",
   "Private capital is lost in both, but the first country gains public capital", [("The loss from lower private investment is the same in both, so growth slows equally", "In the first country public capital is added while private capital is lost."), ("Growth is faster in the second country, since retired people spend what they are paid", "That raises aggregate demand for a time. It does not add to what the economy can produce."),
                                                                                                        ("Growth speeds up in both countries, since both governments spend more than before", "Long-run growth depends on capital, skills and technology, not on spending as such."), ("Growth is slower in the first country, since building ports takes workers from firms", "Ports and rail lines raise the productivity of firms once they are in use.")],
   "Borrowing crowds out private capital either way. Infrastructure adds public capital, which also raises productivity. Transfer payments do not.")

# ------------------------------------------------------------------- 5.6 Economic growth

_q("growth-measure", "easy", L, "Which figure is the best measure of how fast a country's standard of living is rising?",
   "The growth rate of real GDP per person", [("The growth rate of nominal GDP per person", "Part of that growth may be only higher prices."), ("The growth rate of real GDP", "If the population grows as fast, each person has no more than before."), ("The growth rate of the labor force", "More workers mean more output, but also more people to share it."),
                                              ("The growth rate of the price level", "That is inflation. Higher prices do not make people better off.")],
   "Dividing by the population shows what there is for each person, and real GDP takes out changes in prices.")
_q("growth-productivity", "medium", L, "In Year 1 a country's 50 million workers produce $4,000 billion of real GDP. In Year 2 it has 52 million workers, and they produce $4,160 billion. What happened to average labor productivity?",
   "It did not change: $80,000 in both years", [("It rose by 4%, along with real GDP", "The number of workers rose by 4% as well."), ("It fell by 4%, since more workers share the output", "Output rose by the same percent as the number of workers."), ("It rose from $80,000 to $83,200 for each worker", "That divides the output of Year 2 by the workers of Year 1."),
                                                                ("It fell from $80,000 to $76,900 for each worker", "That divides the output of Year 1 by the workers of Year 2.")],
   "$4,000 billion ÷ 50 million = $80,000, and $4,160 billion ÷ 52 million = $80,000. All of the growth came from more workers.")
_q("growth-ppc-lras", "medium", L, "A country's production possibilities curve shifts outward after a new source of cheap energy is found. What happens to its long-run aggregate supply curve?",
   "It shifts to the right", [("It shifts to the left", "The country can produce more than before, so full-employment output is larger."), ("It becomes flatter", "It stays vertical. In the long run output does not depend on the price level."),
                              ("It does not move, but the economy moves up along it", "A move along LRAS changes the price level only. Here the country can produce more."), ("It does not move, since the PPC shows only two goods", "Both graphs show the most the economy can produce with its resources in full use.")],
   "Both curves show the output of an economy whose resources are fully employed. What moves one outward moves the other to the right.")
_q("growth-or-recovery", "hard", L, "Real GDP rises 6% in each of two countries. In Vesta factories that had stood idle in a slump reopen. In Zoria firms put new machines and methods to use in an economy already at full employment. How do the two show on graphs?",
   "Vesta moves toward its PPC, and Zoria's PPC shifts outward", [("Vesta's PPC shifts outward, and Zoria moves toward its PPC", "The two are the wrong way round. Idle factories were part of what Vesta could already do."), ("Both PPCs shift outward, since real GDP rises 6% in both", "The size of the rise does not tell the two apart. Vesta only uses again what it had."),
                                                                 ("Both move along their PPCs, since both now make more goods", "Moving along a PPC means more of one good and less of another."), ("Vesta's LRAS shifts to the right, and Zoria's AD shifts to the right", "Vesta's full-employment output is what it was. Zoria can produce more than it could.")],
   "Recovery from a slump is a move from inside the curve to the curve. Long-run growth is an outward shift of the curve itself, and of LRAS.")
_q("growth-per-worker", "hard", L, "In ten years a country's capital per worker doubles, but its output per worker rises by only 30%. Technology and schooling have not changed. What explains this?",
   "Each added unit of capital adds less output than the one before", [("Each added unit of capital per worker adds more output than the one before", "Then doubling capital per worker would have more than doubled output per worker."), ("The aggregate production function has shifted downward", "With the same technology and skills the curve stays where it is. The country moves along it."),
                                                                                  ("The new capital was not used, since the economy was in a recession", "Nothing says so, and output per worker did rise."), ("Output per worker depends on the number of workers and not on capital", "It rises with capital, but by less and less.")],
   "The aggregate production function gets flatter as capital per worker grows: capital has diminishing returns. Lasting growth also needs better technology and skills.")

# ------------------------------------------------------------------- 5.7 Public policy and growth

_q("policy-human-capital", "easy", L, "Which government program adds most directly to human capital?",
   "Grants for training nurses and electricians", [("Loans that help builders to buy cranes and trucks", "Cranes and trucks are physical capital."), ("Payments that help families to pay for heating", "That supports consumption. It does not add to what workers can do."), ("Purchases of land for a new national park", "Land is not a skill."),
                                                                   ("Tax credits for firms that buy new machines", "New machines are physical capital.")],
   "Human capital is the knowledge and skill of workers. Training adds to it.")
_q("policy-infrastructure", "medium", L, "A government with an economy in recession builds bridges and a deeper harbor. How does this affect the AD-AS model over time?",
   "AD shifts right while the work goes on, and LRAS shifts right once it is in use", [("AD shifts right while the work goes on, and LRAS shifts left once it is in use", "Lower transport costs raise what the economy can produce."), ("LRAS shifts right while the work goes on, and AD shifts left once it is in use", "Spending comes first and moves AD. The gain in capacity comes when goods use the harbor."),
                                                                                       ("AD shifts right while the work goes on, and nothing else ever changes", "Public capital raises productivity for as long as it is used."), ("SRAS shifts left while the work goes on, since it uses up steel and labor", "In a recession there are idle resources, and the main effect is more spending.")],
   "Infrastructure is government spending now and public capital later. It adds to demand first and to potential output after that.")
_q("policy-child-care", "medium", L, "A government begins to pay part of the cost of child care for parents who work. How could this raise real GDP per person?",
   "More parents take jobs, so a larger share of the people produces output", [("More parents take jobs, so output is shared by a larger number of people", "The population is the same. It is the number of workers that has grown."), ("Fewer parents take jobs, so wages rise for everybody who still works", "The payment makes work more worthwhile for parents, so more of them take jobs."),
                                                                               ("Fewer parents take jobs, so more care is given at home, and GDP counts it", "GDP leaves out unpaid care at home."), ("The number of jobs stays the same, so the payment only adds to the public debt", "Labor force participation responds to what it costs to take a job.")],
   "Policies that raise labor force participation raise potential output. With the same population, there is more for each person.")
_q("policy-research", "medium", L, "A government gives firms a tax credit for research. Ten years later, output per worker has grown faster than in similar countries. Which change in the aggregate production function fits?",
   "The curve has shifted up: the same capital per worker yields more", [("The country has moved along the curve: it has more capital per worker", "Research gives better methods. More of the same machines would be a move along the curve."), ("The curve has shifted down: each amount of capital per worker yields less", "Then output per worker would have grown more slowly."),
                                                                               ("The curve has become a vertical line: output no longer depends on capital", "LRAS is vertical, but that is another graph. Output per worker still rises with capital."), ("The country has moved back along the curve: it has fewer machines per worker", "That would lower output per worker.")],
   "New technology lets the same workers with the same capital produce more, which moves the whole curve up.")
_q("policy-supply-side-tax", "hard", L, "A government cuts income tax rates for good, so that people keep more of each added dollar they earn. According to supporters of supply-side policy, what happens in the short run and in the long run?",
   "Spending rises at first, and later people work and save more, which raises potential output", [("Spending falls at first, and later people work and save more, which raises potential output", "Households have more to spend as soon as the tax is cut, so aggregate demand rises."), ("Spending rises at first, and later people work and save less, which lowers potential output", "The aim of a lower rate is to make work and saving pay more."),
                                                                                                  ("Spending rises at first, and later nothing else changes, since tax cuts affect only demand", "A change in incentives can move aggregate supply as well."), ("Nothing changes at first, and later the money supply grows, which raises prices", "A tax cut is fiscal policy. It does not set the money supply.")],
   "Supply-side policies work through incentives. They affect aggregate demand, aggregate supply and potential output. How large the long-run effect is depends on how strongly people respond.")
_q("policy-saving", "hard", L, "A country ends its tax on the interest that savers earn, and households begin to save a larger share of their income. Trace the effect on long-run growth.",
   "The real interest rate falls, investment rises, and capital per worker grows faster", [("The real interest rate rises, investment falls, and capital per worker grows more slowly", "That is what happens when saving falls or the government borrows more."), ("The real interest rate falls, consumption rises, and capital per worker grows more slowly", "Households save more, so they consume less for now. The funds go into investment."),
                                                                                          ("The real interest rate rises, saving rises, and capital per worker grows faster", "The supply of loanable funds has gone up, which lowers the rate."), ("The real interest rate falls, investment falls, and capital per worker grows more slowly", "At a lower rate more projects are worth borrowing for.")],
   "More saving is more supply of loanable funds. The lower real interest rate brings more investment in physical capital, and growth speeds up.")
_q("policy-capital-goods", "medium", L, "Hallen uses 30% of its output for machines, buildings and other capital goods. Midra, which is otherwise the same, uses 10%. What do you expect?",
   "Hallen's PPC will shift out faster, and its people have fewer consumer goods now", [("Midra's PPC will shift out faster, and its people have fewer consumer goods now", "Midra adds less capital, and more of its output is left for consumers now."), ("Hallen's PPC will shift out faster, and its people have more consumer goods now", "What is used for capital goods is not there for consumers. Growth has a cost today."),
                                                                                         ("Both PPCs will shift out at the same rate, since the two countries are otherwise the same", "They differ in how much capital they add each year."), ("Neither PPC will shift, since each country has chosen a point on its own curve", "The point chosen today decides how much capital there is tomorrow.")],
   "Capital goods add to what a country can produce later. The price is fewer consumer goods in the meantime.")
_q("policy-not-growth", "hard", L, "Four of these five policies aim at a higher long-run growth rate. Which one mainly affects aggregate demand in the short run?",
   "Sending households a check in a recession", [("Paying for research on new battery materials", "New technology raises what workers can produce for years."), ("Building a rail line from the mines to the coast", "Infrastructure is public capital and raises productivity."), ("Lending money to students of engineering", "That builds human capital."),
                                                                   ("Giving firms a tax credit for new equipment", "That raises investment and the stock of physical capital.")],
   "A one-time check raises spending for a while. It adds nothing to capital, skills or technology.")

# ------------------------------------------------------------------- Unit 6 Open economy

_q("bop-software", "easy", T, "A firm in Brazil buys software from a company in the United States. Where does this appear in the U.S. balance of payments?",
   "In the current account, as a credit", [("In the current account, as a debit", "Money flows into the United States, so it is a credit."), ("In the capital and financial account, as a credit", "That account records the sale of assets such as bonds and shares. Software is a product that is sold."),
                                           ("In the capital and financial account, as a debit", "Software is an export, not an asset, and money comes in for it."), ("In neither account, since nothing was shipped by sea or air", "Trade in services and digital goods counts like any other trade.")],
   "Software sold abroad is a U.S. export. Exports are in the current account, and a transaction that brings money in is a credit.")
_q("bop-shares", "medium", T, "Someone in the United States buys shares in a Japanese car company. Where does this appear in the U.S. balance of payments?",
   "In the capital and financial account, as a debit", [("In the capital and financial account, as a credit", "Money flows out of the United States to pay for the shares, so it is a debit."), ("In the current account, as a debit", "The current account would record the purchase of a car. A share is an asset."),
                                                         ("In the current account, as a credit", "A share is an asset, and money flows out to pay for it."), ("In neither account, since no goods changed hands", "Purchases of assets are what the capital and financial account is for.")],
   "The purchase of a foreign asset is a flow of financial capital out of the country: a debit in the capital and financial account.")
_q("bop-wages-home", "hard", T, "Workers in Alba send $4 billion home to their families in other countries. In the same year Alba's exports and imports are equal, and it has no net income from abroad. What do Alba's accounts show?",
   "A current account deficit of $4 billion and a capital and financial account surplus of $4 billion", [("A current account surplus of $4 billion and a capital and financial account deficit of $4 billion", "Money flows out of Alba, so the transfers are a debit in its current account."), ("A current account of zero and a capital and financial account deficit of $4 billion", "Gifts to families are transfers. They belong in the current account."),
                                                                                                         ("A current account deficit of $4 billion and a capital and financial account of zero", "The two accounts add to zero, so the second cannot be zero if the first is not."), ("Zero in both accounts, since Alba's exports and imports are equal", "The current account also includes income and transfers.")],
   "The current account is net exports plus net income plus net transfers: 0 + 0 − 4 = −4. The capital and financial account has to be +4.")
_q("fx-who-supplies", "easy", T, "Who adds to the supply of U.S. dollars in the foreign exchange market?",
   "An American store that orders shoes from Italy", [("An Italian student who pays tuition at a U.S. college", "She needs dollars, so she adds to the demand for them."), ("An Italian bank that buys U.S. government bonds", "It pays for the bonds in dollars, so it adds to the demand for dollars."),
                                                      ("An American store that orders shoes from Maine", "Both sides use dollars, so no currency is exchanged."), ("An Italian family on vacation in New York", "The family buys dollars to spend, so it adds to the demand for them.")],
   "To pay an Italian maker the store sells dollars for euros. People supply their own currency when they buy from abroad.")
_q("fx-disequilibrium", "medium", T, "One euro trades for $1.30. At that rate people want to sell 40 billion euros and to buy 25 billion. What happens?",
   "The surplus of euros pushes the rate below $1.30", [("The shortage of euros pushes the rate above $1.30", "More euros are offered than wanted, so this is a surplus."), ("The surplus of euros pushes the rate above $1.30", "Sellers who cannot find a buyer accept fewer dollars for each euro."),
                                                         ("The rate stays at $1.30 until a government changes it", "With a flexible exchange rate, buyers and sellers move it."), ("The dollar loses value until each euro costs more", "When a euro falls below $1.30, the dollar gains value.")],
   "A surplus of a currency lowers its price, and the euro depreciates until the two amounts are equal.")
_q("fx-recession-abroad", "medium", T, "Canada, a large buyer of U.S. goods, goes into a recession. What happens in the market for U.S. dollars, all else equal?",
   "The demand for dollars falls, and the dollar loses value", [("The demand for dollars rises, and the dollar gains value", "Canadians with lower incomes buy fewer U.S. goods, so they need fewer dollars."), ("The supply of dollars falls, and the dollar gains value", "People in the United States supply dollars, and their incomes have not changed."),
                                                                 ("The supply of dollars rises, and the dollar loses value", "The dollar does lose value, but because Canadians want fewer of them."), ("The demand for dollars falls, and the dollar gains value", "The demand part is right. Less demand lowers the price of a currency.")],
   "Incomes in Canada fall, so Canadians buy fewer imports. The demand for dollars shifts to the left.")
_q("nx-yen", "medium", T, "The yen loses value against other currencies. What happens to Japan's net exports and to its aggregate demand?",
   "Net exports rise, and aggregate demand shifts to the right", [("Net exports fall, and aggregate demand shifts to the left", "Japanese goods are now cheaper for foreigners, and foreign goods dearer in Japan."), ("Net exports rise, and aggregate demand shifts to the left", "Net exports are a part of aggregate demand, so the two move together."),
                                                                   ("Net exports fall, and aggregate demand shifts to the right", "Cheaper exports sell better, so net exports go up."), ("Net exports rise, and the economy moves down along aggregate demand", "The change does not start with Japan's price level, so the curve itself moves.")],
   "A weaker currency raises exports and lowers imports. More net exports shift AD to the right, which raises output, employment and the price level.")
_q("flows-rate-gap", "medium", T, "The real interest rate is 4% in Selva and 2% in Mardo. Then Mardo's central bank acts, and the real rate there rises to 5%. Selva's stays the same. Which way does financial capital flow before and after?",
   "Into Selva before, and into Mardo after", [("Into Mardo before, and into Selva after", "Funds go to where the real return is higher: first Selva, then Mardo."), ("Into Selva both before and after", "After the change Mardo pays 5% against Selva's 4%."), ("Into Mardo both before and after", "Before the change Selva paid 4% against Mardo's 2%."),
                                               ("Out of both, since higher rates put borrowers off", "Lenders decide where the funds go, and they look for the higher real return.")],
   "Financial capital flows toward the country with the higher real interest rate. A central bank can change the direction of the flow in the short run.")
_q("flows-loanable-out", "hard", T, "Real interest rates rise in the rest of the world, and savers in Lorin begin to lend more abroad. What happens in Lorin's market for loanable funds and to its currency?",
   "The real interest rate rises, and the currency loses value", [("The real interest rate falls, and the currency loses value", "Fewer funds are offered at home, so borrowers at home have to pay more."), ("The real interest rate rises, and the currency gains value", "To lend abroad, savers sell Lorin's currency and buy others."),
                                                                   ("The real interest rate falls, and the currency gains value", "That is what happens when foreign funds flow in."), ("The real interest rate does not change, and the currency loses value", "Lorin's borrowers now compete with borrowers abroad for the same savings.")],
   "Funds leave Lorin: the supply of loanable funds at home shifts to the left, and the supply of its currency on the foreign exchange market shifts to the right.")
_q("policy-fx-expansion", "hard", T, "A central bank lowers interest rates to end a recession. How does the exchange rate add to the effect of this policy on real GDP?",
   "The currency loses value, so net exports rise and add to aggregate demand", [("The currency gains value, so net exports rise and add to aggregate demand", "Lower returns send funds abroad, so the currency loses value. A stronger currency would lower net exports."), ("The currency loses value, so net exports fall and take away from aggregate demand", "A weaker currency makes the country's goods cheaper abroad, so exports rise."),
                                                                                 ("The currency gains value, so net exports fall and take away from aggregate demand", "That goes with higher interest rates, which draw funds in."), ("The currency does not change, so the policy works only through investment", "Exchange rates respond when returns in one country fall below those in others.")],
   "Lower rates raise investment and, through a weaker currency, net exports too. Both shift AD to the right.")

SETS = {"apmacro": _ROWS}
