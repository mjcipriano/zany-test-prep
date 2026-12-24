# AP Macroeconomics and AP Microeconomics: source check (second agent)

Started 2026-12-16. Appended to as each unit of work is finished. A previous agent left
`econ_calc_check.py` and `econ_graph_check.py` (both read and judged sound: they parse the
prompt text or the figure data and recompute the answer without the generator's variables)
and changed no course file.

## Sources used (URL, what it settled)

- AP Macroeconomics Course and Exam Description, "Effective Fall 2026", V.1
  https://apcentral.collegeboard.org/media/pdf/ap-macroeconomics-course-and-exam-description.pdf
  (unit and topic list, essential knowledge codes quoted below; read through WebFetch in three
  parts, so wording here is paraphrase).
- Updated Unit 4 section of the same course description
  https://apcentral.collegeboard.org/media/pdf/ap-macroeconomics-ced-monetary-policy.pdf
- AP Microeconomics Course and Exam Description, "Effective Fall 2026", V.1
  https://apcentral.collegeboard.org/media/pdf/ap-microeconomics-course-and-exam-description.pdf

### What the macro course description says (points that decided edits)

- Units: 1 Basic Economic Concepts 5-10%; 2 Economic Indicators and the Business Cycle 12-17%;
  3 National Income and Price Determination 17-27%; 4 Financial Sector 18-23%; 5 Long-Run
  Consequences of Stabilization Policies 20-30%; 6 Open Economy 10-13%.
- Exam: 60 multiple-choice questions in 70 minutes (66.65%), 3 free-response in 60 minutes.
  The sample questions in the description show FIVE choices (A-E). (Coordinator: check the
  number of choices the app deals for the two economics courses.)
- Graphs students must draw and analyse (appendix): PPC, supply and demand, AD-AS, money
  market, RESERVE MARKET, loanable funds, Phillips curve, foreign exchange. Analyse only:
  business cycle, circular flow, aggregate production function.
- 3.1 MOD-2.A.2: AD slopes down because of the real wealth effect, the interest rate effect
  and the exchange rate effect.
- 3.2 MOD-2.B: expenditure multiplier and tax multiplier, both from the MPC; MPC + MPS = 1.
- 3.8/3.9 POL-1.A, POL-1.C: fiscal tools are government spending and taxes/transfers;
  automatic stabilizers (tax revenue falling as GDP falls, transfer programmes) are part of
  fiscal policy. So an automatic stabilizer is never a fair "not fiscal policy" example.
- 4.3 MEA-3.C: money supply measured by M1 and M2 (components left to the Federal Reserve's
  H.6 footnotes); monetary base = currency in circulation + bank reserves.
- 4.4 POL-2.A: fractional reserve banking, required and excess reserves, money multiplier =
  money supply / monetary base, maximum = 1 / required reserve ratio, and the simple multiplier
  overstates. Still required.
- 4.6 POL-1.D: tools are the discount rate and other administered rates (interest on reserves),
  open market operations and the required reserve ratio; "tools differ between limited- and
  ample-reserve systems"; the United States has ample reserves and the Fed's key tool is
  interest on reserves. Limited reserves: the central bank changes the money supply (open
  market operations, multiplier). Ample reserves: it changes administered rates, and changes
  in the money supply do not effectively change the nominal interest rate. Policy rate =
  target range for the overnight interbank rate (federal funds rate in the U.S.).
  Models: money market, reserve market, AD-AS.
- 5.2 MOD-3: SRPC slopes down, LRPC vertical at the natural rate; left of long-run equilibrium
  = inflationary gap, right = recessionary gap; demand shocks move along the SRPC, supply
  shocks shift it; changes in the natural rate shift the LRPC.
- 5.6 MEA-2.B.1: growth measured as growth of real GDP per capita.
- 6.1-6.6: current account, capital and financial account (CA + CFA = 0), exchange rates,
  shifters of currency demand and supply, appreciation lowers net exports, real interest
  rates and capital flows.

## Work log

(1) First pass, by reading every row (done before any edit): problems found in the wrong
definitions and near misses are listed in the sections below as they are fixed.

### More sources

- Federal Reserve, H.6 "About" page (M1 = currency, demand deposits and other liquid deposits,
  which include savings deposits; M2 = M1 + small-denomination time deposits + retail money
  market funds) https://www.federalreserve.gov/releases/h6/about.htm
- Federal Reserve, FEDS Note "Closing the Monetary Policy Curriculum Gap" (ample reserves;
  interest on reserves the primary tool; ON RRP rate a floor; discount rate a ceiling; open
  market operations only keep reserves ample; reserve requirement ratios set to zero on
  26 March 2020; in the reserve market the supply of reserves crosses the flat part of the
  demand curve) https://www.federalreserve.gov/econres/notes/feds-notes/closing-the-monetary-policy-curriculum-gap-20201023.html
- BLS, "How the Government Measures Unemployment" (labor force = employed + unemployed,
  civilian noninstitutional population 16 and over; unemployed = no job, looked in the last
  4 weeks, available; discouraged workers are not in the labor force)
  https://www.bls.gov/cps/cps_htgm.htm
- BEA, "Measuring the Economy: A Primer on GDP and the NIPAs" (GDP; expenditure, income and
  value-added approaches; investment = nonresidential fixed, residential, change in private
  inventories; transfer payments and interest excluded from government purchases; GDP vs GNP)
  https://www.bea.gov/sites/default/files/methodologies/nipa_primer.pdf
- OpenStax Principles of Economics 3e source, cloned from
  https://github.com/openstax/osbooks-principles-economics-bundle (searched locally).
- AP Microeconomics description: units 1 Basic Economic Concepts 12-15%, 2 Supply and Demand
  20-25%, 3 Production, Cost and the Perfect Competition Model 22-25%, 4 Imperfect Competition
  15-22%, 5 Factor Markets 10-13%, 6 Market Failure and the Role of Government 8-13%.
  PRD-2.A.1: in the short run firms compare total revenue with total variable cost, or price
  with AVC. PRD-3.B.10: monopolistic competition in the long run has zero profit, excess
  capacity, price above marginal cost. PRD-4.C/D: hire until MRP = marginal factor cost;
  in monopsony MFC lies above the supply of labor. POL-3: socially optimal quantity where
  MSB = MSC. Lorenz curve and Gini coefficient are named; drawing a Lorenz curve and
  calculating a Gini coefficient are out of scope. Exam: 60 questions, 70 minutes; sample
  questions show five choices.

## 1. Wrong definitions and near misses (all 240 rows read; done)

Method: every row of `wrong_more_mac.py`, `wrong_more_mic.py` and the `mac`/`mic` blocks of
`wrong_concepts.py` read against the term's real definition and both situations.
`econ_dups.py KEY 0.28` (in this folder) lists thirds that share words with the first two;
all remaining hits were read and are different in meaning.

Third wrong definitions replaced because they repeated one of the first two in meaning:
mac 33 of 120 (+1 flawed), mic 32 of 120, plus 4 shared basics rows (changed identically in
both files). Lists: `econ_fix/basics.txt`, `econ_fix/mac1.txt`, `econ_fix/mic1.txt`.

Wrong for a reason of economics (not only a repeat):
- mac `expansionary fiscal policy`, third definition "a rise in government spending that
  happens with no vote when incomes fall": that is an automatic stabilizer, which IS
  expansionary fiscal policy (CED POL-1.C). Replaced.
- mac `surplus`, first wrong definition was the definition of consumer surplus, a thing that
  is called a surplus. Replaced (wrong_concepts.py).
- mic `price taker`, wrong definition "a buyer who pays whatever price a seller asks" and near
  miss "A shopper pays the sticker price without bargaining": buyers in a competitive market
  are price takers. Both replaced.
- mic `marginal utility`, third "the satisfaction from the first unit": a special case. Replaced.
- mic `regressive tax`: my first idea for a new third ("a tax collected only from the lowest
  incomes") is itself regressive, so it was not used.

Near misses replaced (fair examples, or arguable):
- mac `appreciation` #2 (dollar buys fewer yen = the yen appreciates) and #3 (a house's value
  "appreciates"); `depreciation` #2 (euro costs more dollars = the dollar depreciates) and #3
  (a truck "depreciates"): each showed the term under its other common meaning or for the
  other currency.
- mac `full-employment output` #2 named "what the economy could make at its natural rate of
  unemployment" inside the scene.
- mac `inflation` #3 (a one-time jump in all prices is measured as inflation that year).
- mac `sticky wages` #1 (a cost-of-living contract still fixes pay by contract).
- mac `public saving` #2 (a deficit is negative public saving); `national saving` #3
  (investment equals national saving in a closed economy); `balance of payments` #2 (the
  trade balance is one of its parts); `budget deficit` #3 (reworded: nstat flag only).
- mic `shutdown rule` #1 (a firm that keeps producing because price covers its costs is
  applying the rule); `barrier to entry` #1 (a cancellation fee locks customers in, which
  does keep entrants out); `dominant strategy` #2 ("each is tempted to cheat" describes a
  dominant strategy); `marginal tax rate` #2 (the top bracket rate is a marginal rate);
  `total product` #1 and `normal profit` #1 reworded (nstat flags).

`nstat.py mac` and `nstat.py mic`: clean after the edits (no flags).

## 2. Definitions and situations (all 240 rows read against the course descriptions; done)

No definition was found wrong as economics. Changes (all in `macro_gen.py`):
- `M1`: was "currency in circulation and checkable deposits". The Fed's H.6 release (the
  source the course description points to) has counted savings and other liquid deposits in
  M1 since 2020. Now "currency in circulation, checkable deposits and other highly liquid
  deposits"; first situation reworded to match. `M2` left as it was (still true).
- `central bank`: "controls a nation's money supply" replaced by "conducts a nation's
  monetary policy and acts as banker to its banks".
- `expansionary` / `contractionary monetary policy`: defined by the interest rate and total
  spending, not by the money supply (true in both reserve systems); the Fed situations no
  longer say "buys bonds and cuts its target rate".
- `reserve requirement`: situations now say "a central bank" for the 10%-to-8% case and add
  the real one: the Fed cut the ratio to zero in March 2020 (Fed note above).
- `open market operations`: the bond-sale situation is labelled "where bank reserves are
  limited".
- `mac_monetary` intro rewritten: limited reserves (money supply) vs ample reserves
  (interest on reserves).
- OVERLAPS: `federal funds rate ~ expansionary/contractionary monetary policy`,
  `interest on reserves ~ expansionary monetary policy` added (the new situations could
  otherwise be offered against each other).
Not changed, noted: `present value` and `rate of return` are not named in the course
description; they are harmless. "In the early 1930s prices in the United States fell by
about a quarter" (deflation) was NOT re-checked against BLS CPI tables in this session.

## 3. Calculation families (done)

`econ_calc_check.py` (previous agent, judged sound, one parser updated for the new hiring
prompt): 300 draws per family per tier, seed 20261216, answer recomputed from the prompt
text alone. Before: 13442/13500 agree. After the fixes: 13500/13500, four distinct choices
in every draw. 15 draws per family per tier are saved in `econ_calc_samples.txt`; I read
the code of every family line by line and a sample of the dump (about 4 per family and
tier), not all 675.

Faults found and fixed:
- `ma_exchange` hard: the prompt showed the new rate rounded to three decimals ("$1.438")
  while the answer used the unrounded rate (1.4375): 58 of 300 answers were off by a few
  cents from what the prompt implies. Rates that need a fourth decimal are now redrawn.
- `ec_advantage` (both courses) easy and hard: options such as "1 shirt" and "2 shirts", or
  "1 hat for 2 shirts", are not read as numbers by `by_rank`, so the first three wrong
  answers were always used. Hard: the right answer was ALWAYS the second smallest. Easy:
  largest in 3%. New `spread()` helper in `macro_gen.py` picks by value; measured after
  (900 draws): easy 0.20/0.31/0.26/0.22, hard 0.25/0.26/0.26/0.24.
- `ma_fisher` easy: right answer smallest 44%, largest 8% -> 23/30/26/20.
- `mi_mrp` medium: four possible answers from five workers and the right one second
  smallest 53% -> six workers, answers 2 to 4, options spread: 18/32/32/18.
- `ma_multiplier` hard: "What tax cut would close the gap?" could give $66.7 billion for
  66.67; draws without an exact one-decimal answer are redrawn; wording now "the smallest
  ... that could close the gap".
- `ma_banking` easy: "what is the money multiplier?" now states "banks hold no excess
  reserves" (the course description gives 1/rr as the MAXIMUM multiplier, POL-2.A.7).
- `mi_utility` medium: a wrong choice could claim "b give 30 utils a unit and a give 40"
  as a reason to buy b; redrawn unless the dearer good really gives more utils a unit.
- Thin pools widened (distinct prompts in 300 draws): `ma_prices` easy 7 -> 39, medium
  8 -> 25, hard 6 -> 38; `ma_banking` easy 4 -> 7; `ma_velocity` hard 7 -> 38;
  `ma_gdp` hard 4 distinct answers -> 7.
- Checked and left: percent vs percentage points (elasticities are given as percent
  changes, so no midpoint question arises); real vs nominal (`ma_gdp` hard states the base
  year); currency direction (`ma_exchange` always prices the foreign currency in dollars
  and says so).

`rank.py` after: every `ma_`/`mi_` family between 0.20 and 0.31 at both ends, except that
`rank.py` cannot read the advantage options (see the direct measurement above).

## 4. Graph families in `econ_graphs.py` (done)

`econ_graph_check.py` (previous agent, judged sound; two entries updated for my rewording):
300 draws per family per tier, answer worked from the FIGURE DATA (line end points, dashed
lines, plotted points) and the prompt. Before and after: 7200/7200 agree, four distinct
choices every time. I also read every family's code against the course descriptions.

No figure/answer mismatch was found. Economics and tell problems found and fixed:
- `mg_ppc` hard, "move the economy from the inside point to the curve": the wrong answer
  "An advance in technology that shifts the curve outward" can be defended (output can rise
  to that point with better technology and the same idle share). Replaced by "A rise in the
  prices of both goods". A third question was added (what a straight-line curve shows about
  opportunity cost: constant, MOD-1.B.3), and the right answers now vary in wording:
  distinct right answers in 300 draws 2 -> 13.
- `mg_ppc` medium: options "1 ton" / "2 tons" were unreadable to `by_rank`; right answer was
  the largest 8% of the time. Now 0.2x/0.3x/0.2x/0.2x by direct measurement (see below).
- `ag_adas` medium: the gap was ALWAYS $100 billion (two possible right answers). Gaps of
  $100 and $200 billion now.
- `ag_adas` hard, policy: the wrong answer "An increase in government spending, which
  shifts LRAS to the right" is arguable (infrastructure spending, POL-4.A.2), and the
  monetary option was "a central bank sale of bonds". Now three fiscal/monetary actions each
  way (government spending, income taxes, the interest rate paid on bank reserves); two
  choices say "right" and two say "left", so direction alone does not pick the answer.
- `ag_money` medium: now says "In a banking system with limited reserves" before asking
  which bond trade moved the money supply (POL-1.D.4, POL-1.D.6).
- `ag_forex` medium: three demand-only causes each way (goods, tourists, stocks and bonds;
  MKT-5.B.1). Interest-rate changes are NOT used as a cause: they move both the demand for
  and the supply of a currency. The third wrong answer (a U.S. import change) is now wrong
  on both counts in every draw; before, in the depreciation case it named a true cause of
  depreciation that merely moved the other curve.
- `ag_loanable` medium: demand causes now deficit, investor optimism, investment tax credit;
  supply causes saving and foreign funds (MKT-4.E, MKT-4.B.2).
- `mg_shift` medium: "A new tax is collected from each producer of the good" could be read
  as a lump-sum tax (which does not shift supply). Now "charged to producers on each unit".
  More causes added (number of buyers, inferior goods, subsidy, firms leaving): 12 -> 20
  distinct right answers.
- `mg_monopoly`: quantity answers were 20, 40 or 80 with 40 in 52% of draws. Two more
  demand slopes: five answers, commonest 27%.
Checked and left: price ceiling below and floor above equilibrium only (binding); surplus
triangles use the price-axis intercepts, which the Market class keeps inside the plot;
monopoly profit states "marginal cost is constant and equal to average total cost";
crowding out = government borrowing minus the rise in total lending; a dollar that costs
more pesos has appreciated, U.S. goods dearer in Mexico.
Left as it is, noted: `ag_money` hard and `ag_forex` hard have two possible right answers
each (a direction question has no more); all four combinations are offered as choices.

### 4b. Families that could only ever give two right answers (coordinator's point; done)

Each drawn question always had exactly one right answer. What was thin was the family: the
same two answers across all draws. Widened (distinct right answers in 300 draws, before -> after):
- `ag_money` hard 2 -> 18: the answer now states the rates read from the graph ("falls from
  6% to 5%, investment rises, AD shifts right"), and half the draws show money DEMAND shifting
  along a fixed supply (cause: price level or real GDP; MKT-3.D.1), with "the central bank
  buys/sells bonds" as a wrong cause because MS has not moved.
- `ag_forex` hard 2 -> 30: demand or supply of dollars shifts; three things asked (price
  Mexican buyers pay, price U.S. buyers pay, U.S. net exports; MKT-5.F); answer names both rates.
- `ag_adas` medium 4 -> 10 (answer names real GDP and the gap); hard "no action" answers now
  name the output the economy returns to.
- `ag_loanable` hard 3 -> 13: asks either what private borrowers still borrow or the rate
  change with the amount crowded out. A REAL FAULT surfaced here: with a $300 billion
  borrowing and an equilibrium of $100 billion the old question implied private borrowing
  fell by $150 billion from $100 billion (negative borrowing). Draws must now leave private
  borrowers at least $50 billion; the checker asserts it.
- `mg_monopoly` medium 4 -> 18 (price and quantity together; wrong answers are the
  competitive outcome, price read off MC, and the revenue-maximizing point).
- `mg_equilibrium` medium 4 -> 6 (controls one or two steps from equilibrium).
- `ag_money` easy 3 -> 6 answers, 9 -> 25 figures; `ag_loanable` easy 6 -> 13 figures.
Still small, by nature: `mg_ppc` easy (one of four lettered points; letters are shuffled),
`ag_forex` easy (5 rates), `mg_equilibrium` easy (6).
`econ_graph_check.py` was extended for every new form: 7200/7200 agree.

## 5. Monetary policy and ample reserves (done, except a reserve-market graph: see 7)

The current course description (POL-1.D) teaches both systems and says the United States
has ample reserves with interest on reserves as the key tool; 4.4 still requires required
and excess reserves and the money multiplier (POL-2.A). Brought into line:
- terms and situations as listed in section 2; three new terms (`policy rate`,
  `ample reserves`, `limited reserves`, section 6);
- `ag_money` medium labelled "limited reserves"; `ag_adas` policy choices use the interest
  rate paid on bank reserves, not bond sales;
- `ma_banking` (multiplier, reserve requirement) kept: still required. Its prompts say
  "banks hold no excess reserves", which is the limited-reserves case; none names the Fed.
Not done: the `mac_graphs` teaching card still describes the money market only (it is
updated in step 7 if the reserve-market family is added).

## 6. Coverage against the course descriptions (done: 8 terms added to each course)

Macro, added with all wrong answers (2 in `wrong_concepts.py`, a third and 3 near misses in
`wrong_more_mac.py`) and OVERLAPS entries:
`labor force participation rate`, `discouraged worker` (2.3 MEA-1.C.2, MEA-1.D.1),
`disinflation` (2.4), `interest rate effect`, `exchange rate effect` (3.1 MOD-2.A.2),
`policy rate`, `ample reserves`, `limited reserves` (4.6 POL-1.D).
Micro: `total surplus` (2.6), `perfectly elastic demand`, `unit elastic demand` (2.3),
`perfect price discrimination` (4.3 PRD-3.B.8), `socially optimal quantity` (6.1),
`private good`, `common resource` (6.3 POL-3.C), `lump-sum tax` (6.4 POL-4.A.2).
Each new real definition was checked not to equal any existing wrong definition word for
word (three of my first drafts did: "a good that is both rival and excludable", "rival but
nonexcludable", and the perfectly inelastic definition), and `wealth effect`'s third wrong
definition was replaced because it now paraphrased `interest rate effect`.
Topics now hold 12 to 15 terms. `nstat.py`: mac 128 terms, mic 128 terms, no flags;
right situation longest 0.27 / 0.25, right definition longest 0.22 / 0.20.

Still missing or thin (not added):
- Macro: recession/expansion/peak/trough as terms (2.7), output gap as a term, costs of
  inflation beyond the lender/borrower case (2.5), SRAS shifters as terms (3.3),
  discretionary vs automatic policy as a pair, administered rates as a term, the
  opportunity cost of holding money (4.1), aggregate production function (5.6), no
  calculation of CA + CFA = 0 (6.1), no question on combined fiscal and monetary policy (5.1).
- Micro: economic systems (1.2), constant-, increasing- and decreasing-cost industries
  (PRD-3.A.9), collusion apart from "cartel", determinants of labour supply and demand
  shifts (5.2), property rights (POL-3.B.1), sources of inequality (POL-5.B), midpoint
  elasticity from two points on a line (only percent changes are given).

Tests after steps 1-6: `python3 -m unittest tools.tests.test_batch3 tools.tests.test_wrong_answers`
-> 49 tests OK (they caught two slips of mine in the new terms, both fixed: a wrong
definition of `disinflation` that was word for word the definition of `deflation`, and a
near miss reused for two terms). `generate_content.py --exam apmacro|apmicro` and
`validate_content.py`: all content checks passed, duplicate_prompts 0, 792 questions each.

## 7. New graph families (one at a time; each line below is written when that family is
stress-tested and registered)
- 7a `mg_externality` (micro; in `mic_failure` and `mic_graphs`). External cost (MSB, MPC,
  MSC) or external benefit (MPB, MSB, MSC), straight lines crossing on ticks. Easy: market
  quantity and socially optimal quantity. Medium: the corrective tax or subsidy (= the
  vertical gap; wrong answers use the price change or the other instrument). Hard: deadweight
  loss triangle, or the revenue/cost of the corrective tax/subsidy. `econ_new_check.py
  mg_externality`: 300 draws per tier, answers recomputed from the figure's lines, 900/900
  agree, four distinct choices always; distinct right answers 32 / 7 / 25; hard rank
  20/26/31/22. Registered; apmicro validates, duplicate_prompts 0.
- 7b `mg_tax` (micro; in `mic_markets` and `mic_graphs`). D, S and a dashed "S + tax".
  Easy: price buyers pay, price sellers keep, quantity sold. Medium: how each dollar of the
  tax is split (the steeper side bears more). Hard: revenue rectangle or deadweight-loss
  triangle. 900/900 agree; distinct right answers 90 / 6 / 23; hard rank 27/26/24/22.
- 7c `mg_labor` (micro; in `mic_factors` and `mic_graphs`). Monopsony: S, MFC (same start,
  twice as steep), MRP. Easy: workers hired (MFC = MRP). Medium: wage read from S at that
  quantity, with the quantity. Hard: comparison with the competitive outcome, or a minimum
  wage at the competitive wage (employment RISES to S = MRP). 900/900 agree; distinct right
  answers 6 / 24 / 30; ranks 22/29/24/23 (easy) and 22/23/30/22 (hard). Only one geometry
  fits the grid (24 figures: four starting wages, six scales); other slopes put the
  crossings off the ticks.
Coordinator: new subskill names (`externalities`; `taxes` and `factor_markets` already
exist for the calculation families but are new under `mic_graphs`) make the validator WARN
"subskill ... not listed in skills.yaml" until `tools/scaffold_exams.py apmicro apmacro`
is run (I was not allowed to run it). Not a failure.
- 7d `ag_phillips` (macro; in `mac_longrun` and `mac_graphs`). SRPC (straight), vertical LRPC,
  four lettered points (letters shuffled). Easy: the long-run equilibrium point. Medium: which
  point is a recessionary or an inflationary gap, or where a rise or fall in AD takes the
  economy (MOD-3.A.5, MOD-3.B.1). Hard: two short-run curves; the cause of the shift
  (expected inflation or an oil-price shock; wrong answers are the opposite shocks and a
  change in the natural rate, which would move LRPC), or where the economy settles once
  expectations adjust. A change in AD is NOT offered as a wrong cause of the shift: a
  sustained one does shift the curve through expectations. 900/900 agree; distinct right
  answers 36 / 100 / 134.
- 7e `ag_reserves` (macro; in `mac_monetary` and `mac_graphs`): the reserve market the course
  description now requires (POL-1.D.9; shape from the Fed note). DR flat at the discount
  rate, sloping, flat at the interest paid on reserves; vertical SR. Easy: read the policy
  rate. Medium (ample reserves): which action moves the policy rate by a point (change the
  interest paid on reserves; a $100 billion bond trade leaves SR on the flat part, checked
  from the figure). Hard: a $100 billion bond purchase or sale under ample reserves (rate
  stays) or limited reserves (rate moves). 900/900 agree; distinct right answers 5 / 8 / 12;
  easy rank 24/34/25/16. Drawn with `figures.graph`, so the kinked line's corners are in the
  alt text.
  `mac_graphs` teaching card rewritten (six graphs; a second screen on reserves and the
  Phillips curve).

### Length tells found while adding graphs (measured with `econ_len.py`: right answer
strictly longest / strictly shortest, 300 draws per tier)
- `mg_ppc` hard: right answer strictly the longest in 85% of draws (the wrong answers were
  short phrases). Wrong answers lengthened with real detail, right answers of two lengths:
  now 0.19 / 0.22.
- `mg_shift` hard (two shifts): the right answer was the only choice, or one of two, saying
  that price or quantity "stays", and strictly the shortest in 51%. Wrong answers reordered
  so three of the four choices keep one variable unchanged: 0.00 / 0.00.
- `ag_reserves` hard (mine): "It stays at 4%" was shorter than every "rises/falls from" choice
  (shortest 47%). Reworded to the same length: 0.00 / 0.00.
All other graph tiers: at most 0.34 either way, and symmetric where above 0.2 (`ag_money`
hard 0.28/0.26, `ag_forex` hard 0.34/0.34, `mg_shift` medium 0.23/0.15).
Note: the validator's `correct_is_longest` counts ties, and several graph families have
four choices of equal length, so that figure (0.36 to 0.41) overstates; the strict measure
is the one above.
- 7f `mg_firm` (micro; in `mic_competition` and `mic_graphs`): a price-taking firm's MC, ATC
  and AVC as smooth curves with a dashed price line P. Two cost tables (`_FIRM`), each
  consistent where it can be read: ATC − AVC equals the same fixed cost divided by the
  quantity at every plotted quantity, MC passes through the lowest point of AVC and of ATC,
  and every value a question needs lies on a tick (the checker asserts all of this from the
  figure). Easy: output where MC = P. Medium: profit, loss or zero profit, (P − ATC) × q.
  Hard: operate at a loss because P is above AVC; shut down because P is below the lowest
  AVC; long-run entry or exit and the price it leads to (lowest ATC). 900/900 agree; distinct
  right answers 10 / 13 / 14; easy rank 12/34/24/29. 24 figures (2 tables, 4 scales, the
  price lines), so this family is thinner than the straight-line ones. NOT looked at as a
  rendered screenshot: the cost axis carries 15 tick labels (the currency graph already
  carries 13), and three curves end close together at the right; check
  `build/previews` before release.
- `_usd` now writes thousands separators ("$1,200").
- Alt text: `figures.graph` describes a curve by its ends and turning points only, which
  left out values the questions need (ATC and AVC at the chosen output). The curve families
  pass their own `alt` (`_curve_alt`) naming every plotted point of every curve.
- 7g `mg_monopoly_cost` (micro; in `mic_imperfect` and `mic_graphs`): D, MR, constant MC and
  ATC = MC + fixed cost / quantity (so the picture is the natural-monopoly one: ATC falls
  toward MC). Easy: price and ATC at the monopoly output. Medium: profit rectangle, loss or
  zero profit. Hard: marginal-cost pricing by a regulator (the efficient quantity, and a loss
  equal to the fixed cost, POL-4.A.5), or the deadweight loss. 900/900 agree (the checker
  recomputes the fixed cost from every plotted ATC point); distinct right answers 19 / 17 /
  24; hard rank 25/23/23/27. Four lines, so the figure uses a legend. Not seen rendered.
- 7h `mg_lorenz` (micro; in `mic_failure` and `mic_graphs`): nine made-up distributions with
  quintile shares in tens. Easy: the cumulative share of the poorest 20/40/60/80%. Medium:
  the share of one group (a difference of two readings). Hard: two countries, one curve above
  the other at every point; which has the lower Gini coefficient and the reading that shows
  it. 900/900 agree; distinct right answers 7 / 7 / 31; ranks 26/26/34/13 and 17/35/27/19.
  The course description names the Lorenz curve but puts DRAWING it out of scope; reading
  one is what is asked here.
- 7i `mg_moncomp` (micro; in `mic_imperfect` and `mic_graphs`): monopolistic competition in
  the long run. D, MR, a rising straight MC and ATC = m + nq/2 + F/q with the fixed cost
  chosen so that D is exactly tangent to ATC at the output where MR = MC, and MC crosses ATC
  at its lowest point, twice that output (asserted in the generator and in the checker: ATC
  is never below D at any plotted point). Easy: price and quantity. Medium: excess capacity
  in units. Hard: the statement that fits (P = ATC > MC; zero profit; too little output), or
  total revenue and total cost. 900/900 agree; distinct right answers 32 / 8 / 30; medium
  rank 25/24/25/25. Two geometries, 32 figures. Not seen rendered: the tangency is exact at
  the plotted points, but the app's smoothing between points was not looked at.
- Currency market: nothing new drawn; `ag_forex` hard now also shifts the SUPPLY of dollars
  (section 4b), which was the missing case.
- `mic_graphs` teaching card: second screen added (firms, workers, bystanders).

### State at the end of step 7

Independent checks, all 300 draws per family per tier, fixed seed:
`econ_calc_check.py` 13500/13500; `econ_graph_check.py` 7200/7200 (8 older graph families);
`econ_new_check.py` 8100/8100 (9 new graph families: mg_externality, mg_tax, mg_labor,
mg_firm, mg_monopoly_cost, mg_lorenz, mg_moncomp, ag_phillips, ag_reserves). Four distinct
choices in every draw; every figure passes `figures.validate`; every line inside its axes.
`econ_len.py`: no new family has the right answer strictly longest or shortest in more than
0.36 of draws of any tier (worst: `mg_monopoly_cost` medium shortest 0.36, `mg_firm` medium
0.20/0.18).
`nstat.py mac`, `nstat.py mic`: no flags. `generate_content.py --exam apmacro|apmicro` +
`validate_content.py`: all content checks passed, 792 questions each, duplicate_prompts 0,
figures 180 (macro) and 215 (micro) of 792.

### Not done, not verified, or for the coordinator

1. NOT SEEN RENDERED. None of the nine new graph families was looked at as a screenshot (no
   Flutter here). Add one figure of each to `tools/make_figures_demo.py` and look at
   `build/previews`. Most at risk: `mg_firm` (15 tick labels on the cost axis; three curves
   ending close together), `mg_monopoly_cost` and `mg_moncomp` (four lines with a legend;
   ATC drawn through points), `ag_reserves` (a kinked line), the label "S + tax".
2. `tools/tests/test_batch3.py` `GraphAndDataTests.GRAPHS` lists the eight old families; add
   the nine new ones (they pass the same assertions in my checker, but the test file is not
   mine).
3. Run `python3 tools/scaffold_exams.py apmacro apmicro`: the validator WARNs that new
   subskills are not in skills.yaml (`phillips_curve`, `reserve_market`, `externalities`,
   `inequality`, `cost_curves`, `monopolistic_competition`, and `taxes`/`factor_markets`
   under `mic_graphs`). Warnings only.
4. Practice-test intros in `ap_exams2.py` (not my file) are now wrong: they say the Phillips
   curve and cost curves are not drawn. Proposed sentences are in my final message.
   `docs/roadmap.md` line 35 says the same.
5. The course descriptions' sample questions show FIVE choices (A-E); the app deals four.
   Not checked further.
6. Still not drawn or asked: payoff matrices for game theory (4.5: no question at all uses
   one), long-run average cost curves, a competitive (many-employer) labor market graph,
   a price-discriminating monopolist, a market with a quota or a tariff and the world price,
   bank balance sheets (T-accounts), the business-cycle and circular-flow diagrams.
7. Hand reading: I read the code of every family and samples of every tier, and the
   independent checkers recompute all 300; I did NOT work 15 draws per family per tier by
   hand on paper.
8. Sources were read through WebFetch (a model's summary of each page), so course-description
   wording here is paraphrase; the essential-knowledge codes are as reported by it.
9. No commit, no push, no bundle build. Files changed: `macro_gen.py`, `micro_gen.py`,
   `econ_graphs.py`, `wrong_more_mac.py`, `wrong_more_mic.py`, and the `mac` and `mic` blocks
   of `wrong_concepts.py` (Edit tool only). Generated: `content/exams/apmacro`, `apmicro`.
   Checkers and fix lists are in `(workspace) verify/` (`econ_*.py`, `econ_fix/`).

Whole Python suite at the end (`python3 -m unittest discover -s tools/tests -t .`): 432
tests, 1 failure, not mine: `test_real_exams_are_locked_and_current` reports "apcalcab:
content changed; run build_bundle.py --bump" (the bundle step, which agents may not run; it
will say the same of apmacro and apmicro once it gets to them).

FINISHED: steps 1 to 7 of the task. Nothing is in progress.
