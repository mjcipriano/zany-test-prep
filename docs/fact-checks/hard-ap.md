# Hard tier for Precalculus, Calculus AB, Calculus BC and Statistics (agent hard-ap)

Modules `tools/content_gen/hard_calc.py` (three courses) and `tools/content_gen/hard_stats.py`.
Tests `tools/tests/test_hard_calc.py` and `tools/tests/test_hard_stats.py`.

## What was added

| Course | Families | Questions | Skills covered |
|---|---|---|---|
| Precalculus | 40 | 70 | 15 of 15, 4 to 6 each |
| Calculus AB | 44 | 71 | 20 of 20, 2 to 6 each |
| Calculus BC | 37 shared with AB, 1 shared with Precalculus, 19 of its own | 81 | 26 of 26, 2 to 9 each |
| Statistics | 43 | 74 | 17 of 17, 3 to 6 each |

Gaps from the reports that these questions reach:

* Precalculus G4 to G7: rates of change in context, the choice of a model with its reason, piecewise and
  rational models, slant asymptotes, even and odd functions, the binomial theorem, phase shift, periodic
  data, trigonometric inequalities, complex numbers in polar form, rates of change of r, log and
  exponential inequalities, composition domains.
* Calculus AB G4 to G7, G9: the hypotheses of the IVT and the MVT, what a table does and does not
  guarantee, g(x) = f(x) − kx on a graph of f′, limits of Riemann sums, Riemann sums and integrals in
  context, washers about other lines, cross sections, completing the square and long division.
* Calculus BC G2 to G4, G8: named convergence tests with the reason, comparison tests, partial sums,
  Taylor polynomials away from 0, Lagrange and alternating series bounds, all four kinds of interval of
  convergence, new series from known ones, d²y/dx² for parametric curves, dy/dx for polar curves.
* Statistics G2, G4, G5, G9: choosing a procedure (paired or two-sample), checking conditions, the
  meaning of intervals, levels and P-values, both error types in context, power, the direction of bias,
  blocking, scope of inference, chi-square design.

Not reached: calculator-active work (every answer is exact or a short decimal), separate mention of the
Extreme Value Theorem, the integral test, implicit curves in 5.12, regression output, mosaic plots.
Only two families draw a figure (a graph of f′ and boxplots).

## Specification checked

Read through a summarizing fetch on 22 December 2026 (stored copies of 21 and 22 December), not the raw text.

| Claim relied on | Page | Result |
|---|---|---|
| BC assesses the nth term, integral, comparison, limit comparison, alternating series and ratio tests | AP Calculus AB and BC CED, Topic 10.8 | confirmed; no other test is keyed |
| Euler's method and the logistic model dy/dt = ky(a − y) are BC only | same, Topics 7.5 and 7.9 | confirmed |
| Lagrange error bound, polar derivatives, parametric second derivatives (Topics 10.12, 9.7, 9.2) | same; the pages for Units 9 and 10 were cut off | topic numbers taken from `docs/gaps/apcalcbc.md`; wording not read |
| Phase shift, frequency, inverse trigonometric ranges, distance from the pole for negative r, average rate of change of r, a + bi in polar form | AP Precalculus CED, Topics 3.5 to 3.15 | confirmed |
| Power: probability of rejecting a false H₀; rises with n, α and distance from the null value. P(Type I) = α | AP Statistics CED, Topic 3.8 | confirmed |
| Conditions for t procedures: random, at most 10% of the population without replacement, n ≥ 30 or no strong skewness or outliers | same, Topics 4.2 and 4.4 | confirmed |
| Large counts of at least 10; pooled proportion in the two-proportion test only | same, Unit 3 | confirmed. The summary found the chi-square count given both as "greater than 5" and "at least 5": every table here has expected counts well clear of the line or at least 5, and no question asks about it |
| Homogeneity: separate samples. Independence: one sample | same, Topic 3.14, by title | standard definition; the objective's wording was not read |
| Removed from the course: geometric distribution, combining random variables, goodness of fit, inference for slopes, departures from linearity | AP Statistics revisions page | confirmed; none is asked. Two binomial items use "rolls until the first six" only as a setting that is not binomial |

All studies, companies and data are invented and unnamed. No real person or finding is mentioned.
Facts of nature used as settings: brightness falls with the square of the distance from a small lamp;
the mass of a solid ball grows with the cube of its diameter. Neither was looked up: both follow from
geometry.

## How the keys were checked

Every family has a solver in the tests that reads only the printed prompt, table or graph and the
options, finds the right ones by another route (numerical limits, derivatives, integrals, sums and
differential equations; sampling of inequalities; evaluated normal and binomial probabilities) and must
find the key and nothing else. All families are covered. In four hand-written Statistics
families (biased samples, sampling plans, confounding, and part of blocking) the "solver" is a second
copy of the verdict, so it guards against edits and is not an independent check; these were read again.

Faults the solvers and the second reading found, all fixed:

* two correct set-ups for a volume (y = √x to x = 9 about y = −4: π∫[(√x)² + 16] has the same value);
* the integral from 0 to k of (2x − 3) dx = −2 has two positive solutions, k = 1 and k = 2 (one draw in 300 of the family);
* cos((π/2)(t + 6)) equal to cos((π/2)(t − 6)) when the shift is a multiple of half the period;
* two standard errors with one value (p̂ averages 0.48 and the pooled proportion is 0.52);
* invented P-values and margins of error that did not fit the sample size printed beside them;
* a wrong option of 1.16 for a probability;
* a cluster sample offered as wrong in an orchard where each row crosses every height of the hill, which
  a careful student could defend.

Run: 300 draws or more of every family (1,200 or 1,500 for most, 600 for the slow ones) with no mismatch
after the fixes; the 296 generated questions were solved from their stored text; their right answer is the
longest option in 0.22, 0.21, 0.26 and 0.23 of them and the shortest in 0.26, 0.27, 0.19 and 0.20 (Precalculus, AB, BC,
Statistics). `tools/dev/measure.py` reads hand-written lists only, so this was measured on the output.

## Notes for later batches

* A numeric right answer was often the only whole number among the options. `hard_calc.val` now sometimes
  puts mistakes of the same look (whole or not, short or long) first.
* A P-value or an interval printed beside a sample size must be worked out from it.
* In a sampling-plan item, check a cluster option: if each cluster crosses the variable that matters, it is
  a good plan.

<<<<<<< HEAD
## Blind reading (Calculus AB, Calculus BC, Precalculus)

A second reader answered the 71, 81 and 70 generated questions from a sheet without keys, before opening the
module. All 222 answers agreed with the keys. (Statistics is not part of this reading.) What the reading, and
a measurement of 300 draws of every family, found, and what was changed in `hard_calc.py`:

* **Wrong or contradictory text.** A note said a ratio "covers 2 months, not 2". Some explanations printed a
  hyphen for a minus sign, a division by 1 or "= 8/27 = 8/27". One note used a letter q that the question never named.
* **Options that gave the answer away.** "Greatest amount in the tank" offered amounts below the starting
  one; "k > 3" offered values below 3; sines above 1 were offered. In about a quarter of the draws of three
  families (`angle_sum`, `inverse_trig_range`, `implicit_second`) the answer was the only positive or the only
  negative option. `val` now never allows that, and allows the only whole number only when nothing else is left.
* **Settings.** Balloons rising at up to 100 meters per second (now rockets), a cyclist gaining 8 meters per
  second every second, soup that could reach 250 degrees, rooms at up to 135 degrees, a kiln two degrees from
  its mean, tides with a period of 4 hours, choirs and nests that tripled every year, a yeast colony measured in years, a
  lower first price for a large order. Sizes, periods and units are now tied to each setting. These are
  judgments of what is plausible; no source was consulted.
* **Filler.** Options one unit from the answer with the note "Substitute back to check" are gone from every
  family; each was replaced by the result of a named mistake, or dropped. Notes that two options shared (polar
  points, trigonometric inequalities, tangents, partial fractions) now say what is wrong with each.
* **One step only.** Three question forms were deepened: y = A sin(kx) now needs k and then A; a growth rate
  is moved from 2 periods to 3; arccos(sin x) and arcsin(cos x) join arccos(cos x). `log_b` with a factor in front.

The tests now also check the sign rule, the settings of three families, the notes and the minus signs. After
the changes every family was solved again from its printed text, up to 600 draws each (about 50 for the two
slowest), with no mismatch, and all 222 regenerated questions were solved from the stored text. The new draws
were skimmed with their keys in view, not answered blind.

Left as they are: a few forms stay close to one idea (a limit of f(g(x)) with g constant, a value of k for which
a rational equation has no solution, a vertical shift of a logarithm); in `speeding_up` the right answer is always
two intervals; in `series_by_terms` the nth term test is right in two draws of three.
=======
## Blind reading: Statistics

22 December 2026. All 74 generated Statistics questions were answered from a sheet without keys, by a reader who
had not seen the module. All 74 answers agreed with the keys. Every family was then read again in several draws
with its options and notes. The four hand-written families (biased samples, sampling plans, blocking,
confounding) were read line by line, since no test derives their keys.

Faults found, and what was changed in the generator:

| Severity | Fault | Change |
|---|---|---|
| Key could be wrong | "Which study has the smallest P-value" was keyed by the greatest t although the samples differ in size: 9 of 3,000 draws had the wrong key (none on the sheet) | P-values are computed from the t distribution, and must differ by a clear factor; the test computes them by another integral |
| Second answer defensible | Blocking: each plot gets one fertilizer this season and the other the next. That separates sunlight from fertilizer | Replaced; the complete random assignment without blocks is now the near miss |
| Second answer defensible | Hotels: "all hotels attract the same mix of guests", so the 6 nearest hotels could be defended | Now 6 random hotels, but only the guests who stop to talk |
| Cue | "Which statement interprets the number 4": only the key held a 4 (also 71%, −3.5) | Every option uses the number asked about |
| Cue | Confounding: only the key named another variable | Wrong reasons now name a cause of one variable, or something that would make the correlation negative |
| Cue | "How large is the mean difference?" beside "interval for a mean difference" | Reworded |
| Ruled out at sight | Slopes with the wrong sign for a stated direction, a mean offered as a standard deviation, −118.8 or $57.78 as an answer, "assignment is no longer needed" where the stem assigns at random | Removed or replaced |
| Setting | A seed company that claims 20% of its seeds sprout; 3 prizes on an average raffle ticket; 57-ounce loaves; pages read in a week with a standard deviation of 4; incomes "strongly skewed" with σ a fifth of μ; swimming times 2.5 standard deviations from the mean at 60% of it; young adults renting less than older ones | Each setting has its own plausible range or percents |
| Notes | "Check both percents with this value" and the like, shared by several filler options | Fillers replaced by named slips, or by a note that says what the value would lead to |
| Idea not tested | Percent of sample means: the mistake of using σ gave 34.5%, which the empirical rule cannot give | Samples of 4 and 9 only, so that σ and σ/n also land on whole standard deviations |

The stratified plan for the school district now says that the samples are in proportion to enrollment. Without
that, the plain mean of the sample would not estimate the mean of all students.

Run after the changes: 1,200 draws of every family with no mismatch. In the regenerated 74 questions the right
answer is the longest option in 0.20 and the shortest in 0.21. The regenerated questions were read by the
person who changed the module, not by a second blind reader. The settings are invented. Their ranges (sprouting rates,
weights of loaves, swimming times) were set by judgment and not looked up. The questions assume that rents and
daily breakfasts are more common in the younger group; the numbers printed are invented.
>>>>>>> agent/rd-hardstats
