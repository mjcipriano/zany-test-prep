"""Teaching screens for the hard tier of AP Statistics. See hard_lessons.py.

For each skill: how to plan its questions of several steps, then one problem worked from
start to finish (the problem is the screen's body, what to decide before computing is in
the key points, and the steps are the worked example), and a third screen where the hard
questions use an idea that the skill's card leaves out.

Every number is worked out again in tools/tests/test_hard_lessons_data.py. Sources:
docs/fact-checks/v320-hl-data.md.
"""
from __future__ import annotations

from .hard_lessons import screen


def steps(*lines):
    return "\n".join(lines)


HARD = {
    # ---------------------------------------------------------------- Unit 1
    "stat_describing": [
        screen("Plan: totals for means, quarters for boxes",
               "Hard questions change a data set or compare two groups. If a mean is involved, turn it into a total: "
               "total = mean × count. If a boxplot is involved, read it as four parts that each hold about a quarter "
               "of the values, and line up the marks of one plot with the marks of the other.",
               ["Value added, removed or corrected: write the old total and the new total. Their difference is the value.",
                "Standard deviation: a value added at the mean lowers it, and one added far from the mean raises it.",
                "Outliers: Q1 and Q3, then the IQR, then both fences. Look at the value last.",
                "Trap: the longer part of a box is more spread out. It does not hold more values."]),
        screen("Worked example: the lost score",
               "The mean of 8 quiz scores is 70. One score is lost, and the other 7 have a mean of 74 and this "
               "five-number summary: 62, 68, 75, 80, 84. By the 1.5 × IQR rule, would the lost score be an outlier "
               "among the 7 that are left?",
               ["Asked: is one value past a fence? The value itself is not given, so find it first.",
                "Link: the total before and the total after."],
               steps("1. Old total: 8 × 70 = 560.",
                     "2. New total: 7 × 74 = 518. The lost score is 560 − 518 = 42.",
                     "3. IQR = 80 − 68 = 12, and 1.5 × 12 = 18.",
                     "4. Lower fence: 68 − 18 = 50. Since 42 is below 50, it would be an outlier.",
                     "Check: taking out a low score should raise the mean, and the mean went up from 70 to 74.")),
    ],
    "stat_standardizing": [
        screen("Plan: count in standard deviations",
               "A z-score turns a distance from the mean into a number of standard deviations. Hard questions give you "
               "two of these three and ask for the third: distance = z × SD. Write that line first and fill in what "
               "you know. The mean comes after the SD.",
               ["Two values with their z-scores: gap between the values = SD × gap between the z-scores.",
                "Comparing people: find every z, then ask whether high or low is good. In a race the lowest z wins.",
                "New unit, new = a × old + b: the mean gets both steps. The SD is only multiplied, by the size of a.",
                "Trap: a percentile is the percent of people at or below you, not the percent of answers you got right."]),
        screen("Worked example: from two scores to a new unit",
               "On a strength test, a lift of 96 kg has a z-score of 2, and a lift of 60 kg has a z-score of −1. "
               "The results are changed to pounds with new = 2.2 × old. What are the mean and the standard deviation "
               "in pounds?",
               ["Asked: the mean and SD in pounds. Get both in kilograms first.",
                "Link: the two lifts are 3 standard deviations apart."],
               steps("1. Gap in kilograms: 96 − 60 = 36. Gap in z: 2 − (−1) = 3.",
                     "2. SD = 36 ÷ 3 = 12 kg.",
                     "3. Mean = 96 − 2 × 12 = 72 kg.",
                     "4. In pounds: mean 2.2 × 72 = 158.4, SD 2.2 × 12 = 26.4.",
                     "Check: 60 kg is 132 pounds, and (132 − 158.4) ÷ 26.4 = −1, the z-score given.")),
    ],
    "stat_normal": [
        screen("Plan: sketch, shade, pick a direction",
               "Draw the curve, mark the mean and shade the part asked about. Then see which way the question runs. "
               "From a value to a percent: value → z → area. From a percent to a value, a mean or an SD: "
               "area → z → value = mean + z × SD.",
               ["Missing mean or SD: turn the percent into a z first, then solve value = mean + z × SD.",
                "A value in the lower tail has a negative z. Write the sign before you solve.",
                "“Of the days above ...”: divide by the share above, not by 100%.",
                "Trap: a table gives the area to the left. For “more than,” subtract it from 1."]),
        screen("Worked example: where to set the mean",
               "The weights of a bakery's loaves are approximately normal with a standard deviation of 6 grams. "
               "The mean is to be set so that about 16% of loaves weigh less than 800 grams. What mean is needed? "
               "Of the loaves above 800 grams, about what percent are above 812? Use the empirical rule.",
               ["First part: a percent is given and the mean is asked, so go from area to z.",
                "Second part: the group is the loaves above 800, not all of them."],
               steps("1. 16% in the lower tail means z = −1.",
                     "2. 800 = mean − 1 × 6, so the mean is 806 grams.",
                     "3. 812 is (812 − 806) ÷ 6 = 1 SD above the mean, so about 16% of all loaves are above it.",
                     "4. About 84% of loaves are above 800. The share asked for is 16 ÷ 84, about 19%.",
                     "Check: 19% is a little more than 16%, as it should be when the group is smaller.")),
    ],
    "stat_sampling": [
        screen("Plan: who drops out, and what would they say?",
               "Follow the people from the population to the data and find the step where some are lost. That step "
               "names the problem. For the direction of the bias, compare those who are missing with those who are "
               "left, on the very thing being measured.",
               ["Never had a chance to be picked: undercoverage. Picked, but gave no answer: nonresponse.",
                "Chose themselves by answering a general invitation: voluntary response.",
                "Answered, but not truthfully, because of the wording or the interviewer: response bias.",
                "Trap: a larger sample does not remove bias. It repeats the same mistake with more people."]),
        screen("Worked example: which way is it off?",
               "A town wants to know the mean number of books that its adults borrow from the library in a year. On ten "
               "random days, a worker asks a random sample of the adults leaving the library. Is the estimate likely "
               "to be too high or too low?",
               ["Asked: a direction. Name who is missing before you choose one.",
                "The word “random” is in the story, but look at what the random choice was made from."],
               steps("1. Population: all adults in the town.",
                     "2. Who could be picked: only adults who came to the library on those days.",
                     "3. Missing: adults who never come. They borrow 0 books. Those who come often are the easiest to catch.",
                     "4. The low values are missing, so the estimate is probably too high. The flaw is undercoverage.",
                     "Check: put a few zeros into the sample, and the mean goes down.")),
        screen("Choosing a sampling plan",
               "When a question asks for the best plan, look at how the groups differ and at what the study can "
               "afford. The groups themselves tell you whether to take some people from every group or everyone from "
               "a few groups.",
               ["Full list, and no groups known to differ: a simple random sample.",
                "Groups that differ from one another on the answer: stratify, and take a random sample in each.",
                "Groups that are each a small copy of the whole, and travel is costly: a cluster sample.",
                "Strata: some from every group. Clusters: everyone from a few groups."]),
    ],
    "stat_experiments": [
        screen("Plan: look for two separate uses of chance",
               "Ask two questions and keep the answers apart. Did chance decide who was studied? Did chance decide who "
               "got which treatment? The first says how far the result reaches. The second says whether it can be "
               "called a cause.",
               ["Random assignment, yes: a significant difference can be called cause and effect.",
                "Random selection, yes: the result reaches the whole population that was sampled.",
                "Volunteers: stop at “people like those in the study.”",
                "Trap: comparing two groups does not make an experiment. Someone has to impose the treatment."]),
        screen("Worked example: plan it, then conclude",
               "A coach wants to know whether a new drill lowers lap times. She has 24 volunteers: 14 beginners and 10 "
               "advanced swimmers. Skill has a strong effect on lap time. Plan the study, and say what a significant "
               "difference would show.",
               ["Skill matters and is known in advance, so use it to form blocks.",
                "The swimmers are volunteers. That limits the conclusion, not the design."],
               steps("1. Blocks: the 14 beginners and the 10 advanced swimmers.",
                     "2. In each block, choose half at random for the new drill: 7 beginners and 5 advanced. The rest "
                     "keep the old drill.",
                     "3. Compare the drills inside each block, so skill cannot blur the result.",
                     "4. Drills were assigned at random, so a significant difference shows cause, for swimmers like these.",
                     "Check: 7 + 5 = 12 swimmers have each drill, half of 24.")),
        screen("Matched pairs, replication and blinding",
               "Three more words come up in the hard questions. Each one answers a different worry about an "
               "experiment, so ask which worry the scene deals with.",
               ["People differ too much: matched pairs. Each person, or each pair, gets both treatments.",
                "It could be luck: replication, which means enough units in each treatment group.",
                "People expect a result: blinding. In a double-blind study the measurers do not know either.",
                "With matched pairs, chance decides the order, or who in the pair gets which treatment."]),
    ],
    # ---------------------------------------------------------------- Unit 2
    "stat_probability": [
        screen("Plan: put 10,000 people in a table",
               "Write each number you are given as a P( ) with its condition. If the question turns a condition "
               "around, from P(marked | scam) to P(scam | marked), do not hunt for a formula. Imagine 10,000 cases, "
               "fill in the counts, and divide by the group the question names.",
               ["“At least one”: 1 − P(none). For independent tries, P(none) is a product.",
                "“A or B”: P(A) + P(B) − P(A and B). Find the “and” first, as P(A) × P(B | A).",
                "Independent? Compare P(A | B) with P(A). They must be equal.",
                "Trap: ask “out of whom?” before you divide. The denominator is the group after the bar."]),
        screen("Worked example: turning the condition around",
               "A phone marks some calls as scams. About 10% of calls are scams. The phone marks 90% of the scams and "
               "also 5% of the other calls. A call has just been marked. What is the probability that it is not a "
               "scam?",
               ["Given: P(marked | scam) and P(marked | not a scam).",
                "Asked: P(not a scam | marked). The group is the marked calls."],
               steps("1. Take 10,000 calls: 1,000 scams and 9,000 others.",
                     "2. Marked scams: 90% of 1,000 = 900.",
                     "3. Marked others: 5% of 9,000 = 450.",
                     "4. All marked calls: 900 + 450 = 1,350. Not scams: 450 ÷ 1,350, about 0.333.",
                     "Check: scams make up 900 ÷ 1,350, about 0.667, and the two parts add to 1.")),
    ],
    "stat_random_variables": [
        screen("Plan: two equations hide in the table",
               "Every probability table gives you two facts. The probabilities add to 1, and the products x × P(x) add "
               "to the mean. One missing probability needs only the first fact. Two missing ones, with the mean given, "
               "need both facts, solved together.",
               ["Write a row of products under the table. Its sum is the mean.",
                "SD: subtract the mean from each x, square, multiply by P(x), add, and take the square root.",
                "Setting a price: find the expected payout first, then add the profit wanted for each play.",
                "Trap: the mean is a long-run average. It need not be a possible value, or the most likely one."]),
        screen("Worked example: two gaps and a price",
               "A school game pays $0, $5 or $20. The probability of $0 is 0.5, and the other two are not given. "
               "The mean payout is $4 a play. Find the two probabilities. Then set a price that earns the school "
               "$1.50 a play on average.",
               ["Let a = P($5) and b = P($20). Two unknowns need two equations.",
                "The price uses the mean payout only."],
               steps("1. Sum of 1: a + b = 1 − 0.5 = 0.5.",
                     "2. Mean: 5a + 20b = 4.",
                     "3. Put a = 0.5 − b into the second: 2.5 + 15b = 4, so b = 0.1 and a = 0.4.",
                     "4. Price: 4 + 1.50 = $5.50.",
                     "Check: 5 × 0.4 + 20 × 0.1 = 2 + 2 = 4, the mean given.")),
    ],
    "stat_binomial": [
        screen("Plan: check the setting, then find n and p",
               "Everything about a binomial variable comes from n and p. Check the setting, then write n = and p =. "
               "If you are given the mean and the standard deviation instead, work backward: the mean is np and the "
               "variance is np(1 − p), so variance ÷ mean = 1 − p.",
               ["Not binomial: tries until the first success, since n is not fixed in advance.",
                "“At least 1” is 1 − P(0). “At least 2” is 1 − P(0) − P(1).",
                "Is a count surprising? Find (count − np) ÷ √(np(1 − p)). More than about 2 away is unusual.",
                "Trap: square the standard deviation before you divide by the mean."]),
        screen("Worked example: backward to n and p",
               "The number of seeds in a tray that sprout late is a binomial random variable with a mean of 48 and a "
               "standard deviation of 6. Find n and p. Would 66 late seeds in one tray be surprising?",
               ["Link: variance ÷ mean gives 1 − p, and then the mean gives n.",
                "“Surprising” means many standard deviations from the mean."],
               steps("1. Variance: 6² = 36.",
                     "2. 1 − p = 36 ÷ 48 = 0.75, so p = 0.25.",
                     "3. n = 48 ÷ 0.25 = 192 seeds.",
                     "4. 66 is (66 − 48) ÷ 6 = 3 standard deviations above the mean, so it would be surprising.",
                     "Check: √(192 × 0.25 × 0.75) = √36 = 6.")),
    ],
    "stat_sampling_dist": [
        screen("Plan: one value, or the mean of n values?",
               "Decide what varies in the question: one individual, or the mean of a sample. One individual has standard "
               "deviation σ. The mean of n of them has standard deviation σ/√n, and that goes into the z-score. "
               "Then settle the shape before you use a normal curve.",
               ["Normal population: the sample mean is normal for every n. Skewed population: only for large n.",
                "To divide the standard deviation by k, multiply n by k².",
                "Simulation: count the dots at least as far out as the result, and divide by all the dots.",
                "Trap: a larger n shrinks the spread of x̄. It does not move its center, which stays at μ."]),
        screen("Worked example: shape, spread, then z",
               "Suitcases at an airport have weights that are skewed to the right, with a mean of 17 kg and a standard "
               "deviation of 4 kg. About what is the probability that a random sample of 64 has a mean above 18 kg? "
               "What sample size would make the standard deviation of the sample mean 0.25 kg?",
               ["The question is about the mean of 64 cases, so 4 kg is not the number for z.",
                "The population is skewed. Say why a normal curve can still be used."],
               steps("1. n = 64 is large, so x̄ is approximately normal, with mean 17.",
                     "2. Its standard deviation is 4 ÷ √64 = 0.5 kg.",
                     "3. z = (18 − 17) ÷ 0.5 = 2, so the probability is about 0.025.",
                     "4. 0.25 is half of 0.5, so n must be 2² = 4 times as large: 4 × 64 = 256.",
                     "Check: 4 ÷ √256 = 4 ÷ 16 = 0.25.")),
    ],
    # ---------------------------------------------------------------- Unit 3
    "stat_ci_proportion": [
        screen("Plan: split it into center and margin",
               "An interval is a center and a margin. The center is p̂ = (low + high) ÷ 2, and the margin is "
               "(high − low) ÷ 2. Hard questions give you some of p̂, the margin, z* and n and ask for another. "
               "Write margin = z*·√(p̂(1 − p̂)/n), fill in what you have, and solve.",
               ["Planning a sample size with no estimate: use p̂ = 0.5, and round n up.",
                "A claim such as “more than half” is convincing only if the whole interval is above 0.5.",
                "Confidence level: the percent of intervals, over many samples, that catch the true proportion.",
                "Trap: the interval is about the proportion of the population. It does not describe 95% of people."]),
        screen("Worked example: from an interval back to n",
               "A random sample of a city's cyclists gives a 95% confidence interval of 0.62 to 0.70 for the "
               "proportion who wear a helmet. About how many cyclists were in the sample? Is there convincing "
               "evidence that more than 60% of all the city's cyclists wear one? (z* = 1.96)",
               ["Link: the two ends give p̂ and the margin, and the margin formula gives n.",
                "The claim is judged by the ends of the interval, not by p̂."],
               steps("1. p̂ = (0.62 + 0.70) ÷ 2 = 0.66.",
                     "2. Margin = (0.70 − 0.62) ÷ 2 = 0.04.",
                     "3. 0.04 = 1.96·√(0.66 × 0.34 ÷ n), so n = 1.96² × 0.2244 ÷ 0.04², about 539.",
                     "4. Every value in the interval is above 0.60, so yes, the evidence is convincing.",
                     "Check: 1.96·√(0.2244 ÷ 539) is 0.04 to two places.")),
    ],
    "stat_test_proportion": [
        screen("Plan: put H₀ and Hₐ in words first",
               "Before any arithmetic, say what p stands for and write H₀ and Hₐ. The standard deviation uses p₀, the "
               "value in H₀, because the test begins by supposing that H₀ is true. Questions on P-values, errors "
               "and power can all be read off those two lines.",
               ["P-value: if H₀ is true, the probability of a p̂ at least this far in the direction of Hₐ.",
                "Type I: you act on Hₐ although H₀ is true. Type II: you do not act although Hₐ is true.",
                "Power goes up with a larger n, a larger α, or a true p farther from p₀.",
                "Trap: a large P-value means the evidence is weak. It does not show that H₀ is true."]),
        screen("Worked example: test, then possible error",
               "A café says that 40% of its customers bring their own cup. A student suspects that fewer do. In a "
               "random sample of 150 customers, 45 bring a cup. Test at α = 0.05, and say which error could have "
               "been made. P(Z < −2.5) is about 0.006.",
               ["p is the proportion of all the café's customers who bring a cup.",
                "Hₐ points down, so a small P-value needs a negative z."],
               steps("1. H₀: p = 0.40. Hₐ: p < 0.40. Counts: 150 × 0.40 = 60 and 150 × 0.60 = 90, both at least 10.",
                     "2. p̂ = 45 ÷ 150 = 0.30.",
                     "3. SD = √(0.40 × 0.60 ÷ 150) = 0.04, so z = (0.30 − 0.40) ÷ 0.04 = −2.5.",
                     "4. 0.006 < 0.05: reject H₀. There is convincing evidence that fewer than 40% bring a cup.",
                     "5. H₀ was rejected, so the only possible error is Type I: 40% could be right after all.",
                     "Check: 45 is below the 60 expected under H₀, so z should be negative.")),
    ],
    "stat_two_proportions": [
        screen("Plan: the procedure, then the SE",
               "Choose the procedure before you compute. A yes or no from each person calls for proportions; a "
               "measured number calls for means. Then count the samples: two separate groups give a difference, p₁ − p₂. Last, "
               "ask whether you are estimating or testing, because the standard errors differ.",
               ["Interval for p₁ − p₂: each p̂ stays in its own part of the standard error.",
                "Test of equal proportions: pool. Use all the successes ÷ all the trials in both parts.",
                "Interval all above 0: group 1 is higher. All below 0: group 2 is higher. Contains 0: not clear.",
                "Trap: the pooled value is not halfway between p̂₁ and p̂₂ unless the samples are equal in size."]),
        screen("Worked example: a pooled test",
               "In independent random samples, 90 of 150 students who ride the bus and 135 of 300 who walk say that "
               "they ate breakfast. Is there convincing evidence of a difference between the two populations at "
               "α = 0.05? For a two-sided test, the critical values are z = ±1.96.",
               ["Yes-or-no answers from two groups: a two-sample z test for p₁ − p₂.",
                "H₀ says that the proportions are equal, so pool them."],
               steps("1. p̂₁ = 90 ÷ 150 = 0.60 and p̂₂ = 135 ÷ 300 = 0.45.",
                     "2. Pooled: (90 + 135) ÷ (150 + 300) = 225 ÷ 450 = 0.50. Expected counts are 75 and 150, all at least 10.",
                     "3. SE = √(0.50 × 0.50 × (1/150 + 1/300)) = 0.05.",
                     "4. z = (0.60 − 0.45) ÷ 0.05 = 3. It is past 1.96, so there is convincing evidence of a difference.",
                     "Check: 0.50 lies between 0.60 and 0.45, nearer the larger sample's 0.45.")),
    ],
    "stat_chi_square": [
        screen("Plan: samples, then df, then cells",
               "Start with how the data were collected. One sample sorted by two variables: a test for independence. "
               "Separate random samples, or treatments assigned at random: a test for homogeneity. Write H₀ in words, "
               "find df (leave the totals out), and only then work on the cells.",
               ["Independence, H₀: no association in the population. Homogeneity, H₀: the same distribution in each group.",
                "Smallest expected count: smallest row total × smallest column total ÷ table total. Check it first.",
                "A cell's part of χ² depends on its size: a gap of 6 matters more where 10 were expected than where 60 were.",
                "Trap: a small P-value shows an association. It does not say what caused it."]),
        screen("Worked example: a two-by-two table",
               "Separate random samples of 50 juniors and 100 seniors are asked whether they plan to work this summer. "
               "24 juniors and 66 seniors say yes. Is there convincing evidence at α = 0.05 that the proportions "
               "differ? The critical value of χ² with 1 degree of freedom is 3.84.",
               ["Two separate samples, one from each grade: homogeneity.",
                "Fill in the “no” column and the totals before anything else."],
               steps("1. H₀: the same proportion of juniors and seniors plan to work. df = (2 − 1)(2 − 1) = 1.",
                     "2. Totals: 90 yes, 60 no, 150 in all. Expected juniors: 50 × 90 ÷ 150 = 30 yes and 20 no. "
                     "Expected seniors: 60 and 40. All are at least 5.",
                     "3. Each cell is 6 from its expected count: χ² = 36/30 + 36/20 + 36/60 + 36/40 = 4.5.",
                     "4. 4.5 > 3.84, so there is convincing evidence of a difference.",
                     "Check: expected counts add to the row totals, 30 + 20 = 50.")),
    ],
    # ---------------------------------------------------------------- Unit 4
    "stat_t_intervals": [
        screen("Plan: name the parameter first",
               "Decide which mean you want before you reach for a formula: one mean μ, a mean difference, or a "
               "difference between two means. If every value in one list belongs with one value in the other, such as "
               "the same person twice, subtract first and treat the differences as one sample.",
               ["Conditions: random; n at most 10% of the population; n at least 30, or no strong skew or outliers.",
                "Backward: x̄ is the middle, the margin is half the width, and margin = t*·s/√n gives s or n.",
                "Two-sided test at α = 0.05: reject a value outside the 95% interval, and only such a value.",
                "Trap: check the 10% condition with 10 × n. It must be no more than the population."]),
        screen("Worked example: from an interval back to s",
               "A random sample of 36 of a town's 2,000 runners gives a 95% confidence interval of 41.2 to 47.2 km for "
               "the mean distance run in a week. Find the sample's standard deviation. Would a two-sided test at "
               "α = 0.05 reject H₀: μ = 40? (t* = 2.030)",
               ["Link: half the width is the margin, and the margin holds s.",
                "The test needs no new arithmetic. The interval has the answer."],
               steps("1. Condition: 10 × 36 = 360, less than 2,000, so the 10% condition is met.",
                     "2. Margin = (47.2 − 41.2) ÷ 2 = 3.0 km.",
                     "3. 3.0 = 2.030 × s ÷ √36, so s = 3.0 × 6 ÷ 2.030, about 8.9 km.",
                     "4. 40 is not in the interval, so the test rejects H₀: μ = 40.",
                     "Check: 2.030 × 8.9 ÷ 6 is about 3.0, the margin.")),
    ],
    "stat_t_tests": [
        screen("Plan: name the gap, then its standard error",
               "t is a gap divided by its standard error, so there are two things to find. The gap is what you saw "
               "minus what H₀ says. For pairs, the standard error comes from the SD of the differences. For two "
               "independent groups, add s₁²/n₁ and s₂²/n₂, then take the square root.",
               ["Pairs: n is the number of pairs, df is one less, and H₀ says that the mean difference is 0.",
                "Two groups: never add the two standard errors themselves. Add their squares.",
                "Smallest P-value: the t farthest in the direction of Hₐ. A big gap can lose to a small SD or a big n.",
                "Trap: with pairs, the SDs of the two separate lists are no use. You need the SD of the differences."]),
        screen("Worked example: the same people twice",
               "25 volunteers type a page on an old and on a new keyboard, in random order. The differences in time, "
               "old − new, have a mean of 3.2 seconds and a standard deviation of 8.0 seconds, with no strong skew or outliers. "
               "Is the new one faster? For α = 0.05 the critical value is t = 1.711.",
               ["Same people, two times each: one sample of 25 differences.",
                "Faster on the new keyboard means old − new above 0, so Hₐ points up."],
               steps("1. H₀: mean difference = 0. Hₐ: mean difference > 0. df = 25 − 1 = 24.",
                     "2. SE = 8.0 ÷ √25 = 1.6 seconds.",
                     "3. t = (3.2 − 0) ÷ 1.6 = 2.0.",
                     "4. 2.0 > 1.711, so reject H₀. The random order lets us say that the new keyboard causes faster "
                     "typing, for people like these volunteers.",
                     "Check: 3.2 is two standard errors of 1.6.")),
    ],
    # ---------------------------------------------------------------- Unit 5
    "stat_correlation": [
        screen("Plan: has the pattern of points changed?",
               "r says how closely the points follow a line and whether the line rises or falls. When a question "
               "changes the data, picture the scatterplot. New units stretch an axis, and swapping the variables turns "
               "the plot on its side. Neither changes how closely the points follow a line.",
               ["From r² to r: take the square root, then give it the sign of the slope.",
                "Odd point: judge its distance from the pattern, not from the middle of the plot.",
                "Another explanation needs one variable that affects both. Say which way it pushes each.",
                "Trap: r near 0 means no linear pattern. Points on a clear curve can have r near 0."]),
        screen("Worked example: kilometers become meters",
               "For a sample of apartments, the least-squares line for monthly rent in dollars has a slope of −40 for each "
               "kilometer from the city center, and r² = 0.49. The distances are then changed from kilometers to meters. "
               "Find the correlation before and after, and the new slope.",
               ["r² has lost its sign. The slope still has it.",
                "Ask of each number: does it have units? Only those with units change."],
               steps("1. √0.49 = 0.7, and the slope is negative, so r = −0.7.",
                     "2. Kilometers to meters is a change of unit, so r is still −0.7.",
                     "3. The slope has units. A fall of 40 dollars a kilometer is 40 ÷ 1,000 = 0.04 dollars a meter: "
                     "slope −0.04.",
                     "4. r² is still 0.49: distance accounts for about 49% of the variation in rent.",
                     "Check: r has the same sign as both slopes, and (−0.7)² = 0.49.")),
    ],
    "stat_regression": [
        screen("Plan: start at the point of means",
               "The least-squares line always passes through (x̄, ȳ). So the two means and one more fact, the slope or "
               "the intercept, give the whole line. For a prediction you can skip the intercept: start at ȳ, see how far "
               "x is from x̄, and add slope × that distance.",
               ["Residual = observed − predicted. Write it with its sign, then solve for the missing part.",
                "Slope in words: for each extra unit of x, the predicted y changes by b units.",
                "Line drawn by eye, and residuals that climb steadily: its slope is too small. A curve: wrong model.",
                "Trap: a residual compares a point with the line, not with the mean of y."]),
        screen("Worked example: from the means to a residual",
               "For a class, the least-squares line for exam score against hours of study crosses the y-axis at 52. The "
               "mean number of hours is 12 and the mean score is 70. A student who studied 18 hours scored 76. What is "
               "that student's residual?",
               ["Asked: observed − predicted. The prediction is missing.",
                "Link: the line passes through (0, 52) and through the point of means, (12, 70)."],
               steps("1. Slope: (70 − 52) ÷ 12 = 1.5 points for each hour.",
                     "2. 18 hours is 18 − 12 = 6 above the mean.",
                     "3. Predicted score: 70 + 1.5 × 6 = 79.",
                     "4. Residual: 76 − 79 = −3. The student scored 3 points below the line's prediction.",
                     "Check: from the intercept, 52 + 1.5 × 18 = 79 as well.")),
    ],
}
