"""AP Statistics, hand-written questions by topic (v3.21), and lesson screens for the new topics.

First, single questions on topics that ask for judgment and not for a number (1.1, 1.10, 1.11 and
1.13). Then question sets: the exam has two sets of three questions, one from Unit 2 and one from
Unit 5, so there are six of each. A set's numbers are worked out again in
``tools/tests/test_topics_apstats.py``.
"""
from __future__ import annotations

from . import figures as G
from .topics import figure, table
from .topics_apstats import strips

SAMPLING, DESIGN = "stat_sampling", "stat_experiments"


def one(id, difficulty, skill, sub, prompt, right, wrong, why, seconds=70):
    return {"id": id, "difficulty": difficulty, "source": None, "seconds": seconds, "questions": [(skill, sub, prompt, right, wrong, why)]}


def three(id, difficulty, unit, source, questions):
    return {"id": id, "difficulty": difficulty, "source": source, "tags": [f"unit-{unit}-set"], "seconds": 100, "questions": questions}


SINGLES = [
    # ------------------------------------------------------------------ Topic 1.1
    one("campers-population", "easy", SAMPLING, "study_parts",
        "A state park wants to know what share of last summer's 48,000 campers brought a dog. A ranger picks 350 campers at random from the reservation list and calls them. Of these, 320 answer. What is the population in this study?",
        "All 48,000 people who camped in the park last summer",
        [("The 350 campers whom the ranger picked from the list", "That is the sample that was selected."), ("The 320 campers who answered the ranger's call", "Those are the people the data came from. The study is about all of last summer's campers."), ("All the campers who brought a dog last summer", "That is one category of the variable. The population also includes those who did not.")],
        "The population is everyone the question is about: all of last summer's campers. The sample is used to learn about them."),
    one("bulbs-why-sample", "easy", SAMPLING, "study_parts",
        "A factory wants to know how many hours its light bulbs last before they burn out. Why does it test a sample and not every bulb?",
        "The test uses up each bulb, so testing them all would leave none to sell",
        [("A sample gives the exact mean lifetime, and testing every bulb would not", "It is the other way around: a sample gives only an estimate."), ("The bulbs in a sample are certain to last as long as all the others", "A sample can differ from the population by chance."), ("A sample is required whenever a variable is measured in hours", "The unit of the variable has nothing to do with it.")],
        "A sample is used when the population is too large, or when collecting data from every unit is too difficult or destroys it."),
    one("pastry-in-context", "easy", SAMPLING, "study_parts",
        "Of 80 orders chosen at random from a café's records, 28 include a pastry. Which statement puts the result in context without claiming too much?",
        "In the sample, 35% of the orders included a pastry",
        [("Exactly 35% of all the café's orders include a pastry", "The sample gives an estimate for all the orders, not the exact percent."), ("In the sample, 35% of the customers like pastries", "The records show what was ordered. They do not show who ordered it or what anyone likes."), ("The proportion is 0.35, so the sample is large enough", "That does not say what the 0.35 is a proportion of, and it does not follow.")],
        "28/80 = 0.35. In context, the number is tied to what was counted, orders with a pastry, and to where it comes from, the sample."),
    one("needs-a-study", "medium", SAMPLING, "investigative_questions",
        "Which of these questions needs a statistical study to answer?",
        "How many hours do students at Lake High usually sleep on a school night?",
        [("How many students are enrolled at Lake High in the current school year?", "The school's records give this one number. Nothing varies that has to be sampled."), ("At what time does the first class begin at Lake High on a school day?", "This has one answer, which anyone can look up."), ("How many hours did the principal of Lake High sleep last night?", "This is about one person on one night, so one answer settles it.")],
        "A statistical question is about something that varies from unit to unit. Hours of sleep differ from student to student, so data from many students are needed."),
    one("lunch-question", "medium", SAMPLING, "investigative_questions",
        "A student council wants to study lunch at its school. Which question is specific enough to show what data to collect?",
        "What proportion of the school's students buy lunch at school at least three days a week?",
        [("Is the lunch that students can buy at the school good enough at the moment?", "“Good enough” is not a variable. The question does not say what to record for each student."), ("Why should the school's students care about what they eat for lunch?", "No variable is named, and an answer would be an argument, not data."), ("Do students at the school eat better lunches than students used to eat?", "“Better” is not defined, and data on students of the past are not to be had.")],
        "An investigative question names the variable and the population, so that the data it needs can be collected and analyzed."),
    one("credit-union-symbols", "medium", SAMPLING, "study_parts",
        "A credit union has 5,200 members. It asks 240 of them, chosen at random, how many accounts they have, and the mean is 2.3. Later, a count of all the records gives a mean of 2.5. Which is correct?",
        "N = 5,200 and n = 240; 2.5 is a parameter",
        [("N = 5,200 and n = 240; 2.3 is a parameter", "2.3 comes from the 240 members in the sample, so it is a statistic."), ("N = 240 and n = 5,200; 2.5 is a statistic", "N is the size of the population and n the size of the sample. 2.5 describes all the members."), ("N = 240 and n = 5,200; 2.3 is a statistic", "2.3 is a statistic, but N is the size of the population, 5,200, and n the size of the sample.")],
        "The population has N = 5,200 members and the sample n = 240. A number that describes the whole population, such as 2.5, is a parameter; one from a sample, such as 2.3, is a statistic."),
    one("question-changed-later", "hard", SAMPLING, "investigative_questions",
        "A researcher plans to ask whether a vitamin lowers mean blood pressure. Her data show no difference in blood pressure, but the group with the vitamin slept longer. She writes up the study as a test of whether the vitamin improves sleep. What is wrong with this?",
        "The question was changed to fit the results, so a difference that arose by chance can look like a finding",
        [("Sleep is a quantitative variable, so its mean cannot be compared between two groups in one study", "Means of quantitative variables are exactly what such studies compare."), ("An experiment can have only one response variable, so sleep should never have been recorded", "Several responses can be recorded. The question to be tested is fixed before the data are seen."), ("The sample has to be made larger each time that a new response variable is brought into a study", "A larger sample would not repair a question that was picked because of the results.")],
        "With many variables, some will differ by chance. A question chosen after looking at the data is not a fair test of those data. The new question calls for a new study.", 90),
    one("school-start-question", "hard", SAMPLING, "investigative_questions",
        "A state will pick 40 of its high schools at random. Chance will decide which 20 start an hour later for a year. Which investigative question fits the design and names a population and a direction?",
        "Does a start one hour later raise the mean hours of sleep of students at the state's high schools?",
        [("Do the students at the 20 schools that start later sleep more hours than those at the other 20?", "This asks about the schools in the study only, not about a population."), ("Is a later start related to anything in the lives of students at the state's high schools?", "This names no response variable and no direction, so it does not show what to measure."), ("Do students at the state's high schools who choose a later start sleep more hours on average?", "Nobody chooses here. Chance decides which schools start later.")],
        "The schools are a random sample of the state's high schools, so the question may be about all of them. The start times are assigned by chance, so it may ask about cause.", 90),
    # ------------------------------------------------------------------ Topic 1.10
    one("runners-ten-years", "easy", DESIGN, "study_design",
        "Researchers choose 2,000 runners who have no injury. For the next ten years they record how far each one runs in a week and who gets a knee injury. What kind of study is this?",
        "A prospective observational study",
        [("A retrospective observational study", "“Retrospective” means looking back. These data are gathered from now on."), ("An experiment with 2,000 subjects", "The researchers do not decide how far anyone runs."), ("A census of runners with injuries", "Only 2,000 runners are followed, and not all of them will be injured.")],
        "Nothing is assigned, so the study is observational. The runners are chosen now and followed into the future, so it is prospective."),
    one("records-fifteen-years", "easy", DESIGN, "study_design",
        "A clinic picks 500 patients at random and reads their records from the last 15 years. It compares how often patients with a pet and patients without one came in with a cold. What kind of study is this?",
        "A retrospective observational study",
        [("A prospective observational study", "“Prospective” means that data are gathered from now on. These are records of the past."), ("An experiment with random assignment", "Chance chose the patients, but nobody assigned pets to them."), ("A survey based on a set of questions", "The patients are not asked anything. Their records are read.")],
        "No treatment is assigned, and the data come from the past of the patients who were chosen."),
    one("insoles-test-question", "medium", DESIGN, "investigative_questions",
        "Chance decides which of 80 adults wear insole A and which wear insole B for a week. Each adult's steps per day are counted. Which question states what a hypothesis test could answer?",
        "Do adults like these take more steps a day, on average, with insole A than with insole B?",
        [("Which insole, A or B, is the better choice for adults who like to walk?", "“Better” is not the variable that was measured."), ("How many steps a day do adults like these take, on average, with insole A?", "This calls for an estimate for one group. A test needs a comparison or a claimed value."), ("Did the 40 adults with insole A take more steps than the 40 with insole B?", "This is about the 80 adults only, and the data answer it without a test.")],
        "A question for a test names the variable, the population and the comparison with its direction."),
    one("bus-interval-question", "medium", DESIGN, "investigative_questions",
        "A city asks 60 randomly chosen bus riders how long they waited. Which question calls for a confidence interval?",
        "About how long do the city's riders wait on average, within a range of plausible values?",
        [("Do the city's bus riders wait more than 10 minutes on average on a working day?", "This asks for a decision about a claimed value, which calls for a test."), ("Which of the 60 riders who were asked had waited longest at the stop that day?", "This is about one person in the sample. No inference is needed."), ("What was the mean waiting time of the 60 riders who were asked by the city?", "This is known from the sample. No inference is needed.")],
        "A confidence interval estimates a parameter, here the mean wait of all the city's riders, with a range of plausible values."),
    one("coffee-shops-confounding", "medium", DESIGN, "confounding",
        "Among 120 towns, those with more coffee shops per person have fewer adults who smoke. Which variable could be a confounding variable?",
        "Mean income, if richer towns have more coffee shops and fewer smokers",
        [("The price of coffee, if it goes with the number of shops but not with smoking", "A confounding variable must be associated with both variables."), ("The number of smoking classes, if it goes with smoking but not with coffee shops", "A confounding variable must be associated with both variables."), ("The number of coffee shops per person, which is not the same in every town", "That is the explanatory variable itself.")],
        "A confounding variable is associated with the explanatory variable and with the response, so it offers another explanation of the relationship."),
    one("notice-at-the-gym", "medium", DESIGN, "scope",
        "Through a notice at a university gym, a researcher finds 90 left-handed adults and measures their reaction times. To which population can the results be extended?",
        "Left-handed adults like those who answered the notice",
        [("All the left-handed adults in the country", "The 90 were not a random sample of left-handed adults."), ("All the adults who exercise at the university gym", "Only left-handed adults took part, and they chose to."), ("No one except the 90 adults who were measured", "Results from volunteers can be extended to people who are like them.")],
        "The adults volunteered, so nothing links them to a wider population by chance. The results apply to adults similar to those in the study."),
    one("airport-noise", "hard", DESIGN, "study_design",
        "Researchers want to know whether living near an airport harms children's hearing. They compare the hearing of children who live near one with that of children who live far away. Why do they not carry out an experiment?",
        "It would be wrong, and hardly possible, to assign families by chance to homes near an airport",
        [("An observational study shows cause and effect more clearly than an experiment does", "It is the other way around: only random assignment supports a claim of cause and effect."), ("Hearing is measured on a scale, and an experiment needs a response that is yes or no", "The response in an experiment can be quantitative."), ("An experiment would have to include every child who lives near an airport anywhere", "That would be a census. An experiment uses a limited number of units.")],
        "A treatment that may do harm cannot be assigned. The price is that other differences between the families, such as income, may explain the result.", 80),
    one("yoga-or-stretching", "hard", DESIGN, "scope",
        "Sixty adults with back pain volunteer. Chance decides which 30 take up yoga and which 30 stretch at home. After two months each rates the pain. Which question can this study answer?",
        "Does yoga lower pain ratings more than stretching at home for adults like these?",
        [("Do adults in general who take up yoga have less pain than those who stretch?", "The 60 adults volunteered, so the result does not reach adults in general."), ("Do adults like these who prefer yoga have less pain than those who prefer stretching?", "Nobody followed a preference. Chance decided who did what."), ("What proportion of adults with back pain would volunteer for a yoga class?", "The study does not record how many were asked, only how the volunteers fared.")],
        "Random assignment supports a claim about cause. The volunteers were not a random sample, so the claim is about adults like them.", 80),
    # ------------------------------------------------------------------ Topic 1.11
    one("cards-put-back", "medium", SAMPLING, "sampling_methods",
        "A teacher writes each of 28 names on a card. She draws a card, calls on that student, and puts the card back before the next draw. What follows from this?",
        "The sampling is with replacement, so a student can be called on twice in a row",
        [("The sampling is without replacement, so nobody is called on twice", "The card goes back each time, so it can be drawn again."), ("The sampling is with replacement, so everybody is called on once before anybody is called on twice", "That would happen if the cards were kept out until all had been drawn."), ("The sampling is systematic, so the students are called on in a fixed order", "Each draw is random. No order is fixed.")],
        "With replacement, each draw is made from all 28 cards, so the same card can come up again."),
    one("one-from-each-homeroom", "medium", SAMPLING, "sampling_methods",
        "A school has 40 homerooms with 25 students each. One student is chosen at random in each homeroom, so every student has a chance of 1 in 25. Is this a simple random sample of 40 students?",
        "No, because many groups of 40, such as any with two students from one homeroom, can never be chosen",
        [("Yes, because every student in the school has the same chance of being chosen for the sample", "That is not enough. In a simple random sample every group of 40 has the same chance."), ("Yes, because chance decides which student is chosen in each one of the 40 homerooms", "Many methods use chance. This one is a stratified random sample."), ("No, because each student's chance would have to be 1 in 40 for a sample of that size", "In a simple random sample of 40 from 1,000, each student's chance would also be 1 in 25.")],
        "The homerooms are strata: one student is taken from each. A simple random sample gives every group of 40 students the same chance.", 80),
    one("stratify-why", "medium", SAMPLING, "sampling_methods",
        "Adults in a county differ a good deal by age in how much news they read on paper. Why might a stratified random sample by age group give a better estimate than a simple random sample of the same size?",
        "Each age group is sure to be represented, so estimates vary less from sample to sample",
        [("Adults in different age groups are more alike than adults in the same age group", "It is the other way around: strata are formed so that people within one are alike."), ("It reaches more adults than a simple random sample can reach at the same cost", "Both samples have the same size."), ("It removes nonresponse bias, because every age group is asked for its answers", "People in any stratum can still fail to answer.")],
        "By chance, a simple random sample may hold too many older or younger adults. Stratifying by age takes that source of variation away."),
    one("eight-machines", "hard", SAMPLING, "sampling_methods",
        "Eight machines fill bottles in turn, so every eighth bottle on the line comes from the same machine. An inspector starts at a random bottle and then checks every 24th one. What is the main trouble with this sample?",
        "All the bottles that are checked come from the same machine",
        [("Checking one bottle in 24 is too few to estimate anything", "The share that is checked does not matter much. On a long line this gives a large sample."), ("The start is random, so the sample is not a systematic one", "A systematic random sample has a random start and a fixed interval."), ("Some bottles are checked twice before others are checked once", "The inspector moves along the line, so no bottle is checked twice.")],
        "24 is a multiple of 8, so each bottle that is checked was filled by the machine that filled the first one. A fault in another machine would never be seen.", 80),
    # ------------------------------------------------------------------ Topic 1.13
    one("names-in-a-hat", "easy", DESIGN, "experimental_design",
        "The names of 60 volunteers are mixed in a hat. The first 30 drawn get a new drug, and the other 30 get a placebo. What design is this?",
        "A completely randomized design",
        [("A randomized block design", "The volunteers are not first put into groups that are alike in some way."), ("A matched pairs design", "The volunteers are not paired, and each gets only one treatment."), ("A stratified random sample", "The draw assigns treatments. It does not choose people from a population.")],
        "All 60 volunteers are assigned by one random draw, with no blocks or pairs."),
    one("cream-and-doctor", "easy", DESIGN, "experimental_design",
        "In a test of a skin cream, patients do not know whether they are given the real cream or one that does nothing. The doctor who rates their skin does know. What is this called?",
        "A single-blind experiment",
        [("A double-blind experiment", "For that, the doctor who rates the skin must not know either."), ("An observational study", "Creams are assigned to the patients, so this is an experiment."), ("A matched pairs experiment", "Each patient gets one cream, and patients are not paired.")],
        "Only one side, the patients, is kept from knowing. The doctor's ratings may still be colored by what the doctor knows."),
    one("same-soil-same-water", "medium", DESIGN, "experimental_design",
        "In an experiment on two plant foods, every pot holds the same soil and gets the same amount of water. What is the purpose of this?",
        "To keep soil and water from adding differences in growth that are not due to the plant food",
        [("To make certain that both groups contain the same number of plants at the end", "Equal soil and water do not decide the size of the groups."), ("To give every plant the same chance of getting each one of the two plant foods", "Random assignment does that."), ("To allow the results to be applied to plants in every kind of soil and weather", "It does the opposite: the results are for plants grown in these conditions.")],
        "This is direct control: conditions that could affect the response are kept the same for every experimental unit."),
    one("why-not-let-them-choose", "medium", DESIGN, "experimental_design",
        "Why are the volunteers in a trial of two sleep aids assigned to them by chance and not allowed to choose?",
        "So that the two groups are about alike in age, habits and other things that affect sleep",
        [("So that the volunteers are representative of all the adults who have trouble sleeping", "Choosing people at random from a population does that. These people volunteered."), ("So that neither the volunteers nor the researchers know who takes which sleep aid", "That is blinding, which is a separate step."), ("So that the volunteers in the two groups sleep about the same number of hours in the end", "If one sleep aid is better, the hours will differ. The groups should be alike at the start.")],
        "Random assignment spreads other variables over the groups, so a clear difference in sleep can be put down to the sleep aids."),
    one("two-fields", "medium", DESIGN, "experimental_design",
        "A researcher puts fertilizer A on one field and fertilizer B on another, and weighs 50 plants from each field. Which part of a good experiment is missing?",
        "Replication: each fertilizer is given to only one field",
        [("Comparison: only one treatment is given to the plants", "Two fertilizers are compared."), ("A response variable: nothing is measured at the end", "The weight of the plants is measured."), ("A census: only 50 plants from each field are weighed", "An experiment does not need to measure every plant.")],
        "The fertilizer is applied to a whole field, so the field is the experimental unit, and there is one for each treatment. If one field has better soil, that cannot be told from the effect of the fertilizer."),
    one("drug-placebo-nothing", "hard", DESIGN, "experimental_design",
        "In a trial with three groups chosen by chance, 45% of the patients given a drug improve, 30% of those given a placebo improve, and 12% of those given nothing improve. Which number best shows what the drug itself adds?",
        "15 percentage points, the drug group compared with the placebo group",
        [("33 percentage points, the drug group compared with the group given nothing", "Part of that comes from the expectation of being treated, which the placebo group shares."), ("18 percentage points, the placebo group compared with the group given nothing", "That is the placebo effect: a treatment with no drug in it."), ("45 percentage points, because 45% of the patients who had the drug improved", "Some of them would have improved without the drug.")],
        "Both the drug group and the placebo group expect to be treated. The difference between them, 45% − 30%, is what the drug itself adds.", 80),
    one("twelve-cyclists", "hard", DESIGN, "experimental_design",
        "Twelve cyclists who differ greatly in fitness will test two kinds of tire over a 10-mile course. Which plan compares the tires best?",
        "Each cyclist rides both kinds, on two days, and a coin toss decides which kind comes first",
        [("Chance picks six cyclists to ride one kind, and the other six ride the other kind", "This is a fair experiment, but the large differences in fitness would hide a small difference between the tires."), ("The six fittest cyclists ride one kind, and the other six ride the other kind", "Then the effect of the tires cannot be told from the effect of fitness."), ("Each cyclist rides both kinds, on two days, with the same kind first for everyone", "Then the effect of the tires cannot be told from that of the day, or of knowing the course.")],
        "In a matched pairs design each cyclist is compared with himself or herself, so differences in fitness drop out. The random order keeps the order of the rides from favoring one kind.", 90),
]


# =========================================================================== sets of three, Unit 2

PROB, RV, BINOM, NORMAL, SAMPLE = "stat_probability", "stat_random_variables", "stat_binomial", "stat_normal", "stat_sampling_dist"

UNIT2 = [
    three("helmets-on-the-path", "medium", 2,
          table("Riders on a bike path", ["Age", "Helmet", "No helmet", "Total"], [["Child", 54, 6, 60], ["Teen", 36, 44, 80], ["Adult", 70, 30, 100], ["Total", 160, 80, 240]]),
          [(PROB, "conditional_probability", "The table shows 240 riders who were seen on a bike path. One of them is chosen at random. Given that the rider is a teen, what is the probability that the rider wore a helmet?", "0.45",
            [("0.15", "That is 36/240, the share of all riders. The condition limits the group to the 80 teens."), ("0.225", "That is 36/160, the share of teens among those with a helmet. It turns the condition around."), ("0.667", "That is 160/240, the probability for all riders, with no condition.")],
            "Of the 80 teens, 36 wore a helmet: 36/80 = 0.45."),
           (PROB, "conditional_probability", "One of the 80 riders without a helmet is chosen at random. What is the probability that this rider is a teen?", "0.55",
            [("0.183", "That is 44/240. The rider is chosen from the 80 without a helmet, not from all 240."), ("0.333", "That is 80/240, the share of all riders who are teens."), ("0.075", "That is 6/80, the probability that this rider is a child.")],
            "Of the 80 riders without a helmet, 44 are teens: 44/80 = 0.55."),
           (PROB, "two_categorical", "Suppose instead that age and helmet use were not associated, with the same row and column totals. How many of the 60 children would be without a helmet?", "20",
            [("6", "That is the number that was observed. It reflects the association."), ("30", "Without an association each age group has the same share without a helmet as all riders, 80/240, not one half."), ("26.7", "That divides the 80 riders without a helmet equally among the age groups. The groups differ in size.")],
            "One third of all riders, 80/240, had no helmet. Without an association, one third of the 60 children would have none: 60 × 80/240 = 20.")]),
    three("wheel-at-the-fair", "hard", 2,
          table("Prize X, in dollars, for one spin", ["x", "P(X = x)"], [["0", "0.6"], ["2", "0.25"], ["5", "0.12"], ["20", "0.03"]]),
          [(RV, "probability_distributions", "The table gives the distribution of the prize for one spin of a wheel. A player has just won something. What is the probability that the prize is at least $5?", "0.375",
            [("0.15", "That is the probability for any player. This one is known to have won something."), ("0.3", "That is the probability of exactly $5 for a winner, 0.12/0.40. A prize of $20 counts too."), ("0.625", "That is the probability that a winner has $2.")],
            "P(X ≥ 5) = 0.15 and P(X > 0) = 0.40, so the probability is 0.15/0.40 = 0.375."),
           (RV, "expected_value", "A spin costs $2. How much would the fair expect to earn from 500 spins, after paying the prizes?", "$150",
            [("$1,000", "That is what the players pay. The prizes have to be taken away."), ("$850", "That is what the fair would expect to pay in prizes."), ("$0.30", "That is the expected profit from one spin.")],
            "E(X) = 0(0.6) + 2(0.25) + 5(0.12) + 20(0.03) = $1.70. The fair keeps $2.00 − $1.70 = $0.30 a spin on average, and 500 × $0.30 = $150."),
           (RV, "interpretation", "The standard deviation of X is about $3.62. The mean is $1.70. Which statement about the standard deviation is correct?", "It is larger than the mean because the rare $20 prize lies far from the mean",
            [("It must be a mistake, because a prize cannot be $3.62 below the mean", "A standard deviation is a typical distance. It does not promise a value on both sides."), ("It shows that a player will win between $0 and $5.32 on every spin", "It is not a limit: a prize of $20 is far outside that range."), ("It would be the same if the $20 prize were replaced by one of $200", "A value farther from the mean makes the standard deviation larger.")],
            "Each value counts by the square of its distance from the mean, weighted by its probability. The $20 prize is $18.30 from the mean, and it accounts for most of the variance.")]),
    three("loaves-under-weight", "hard", 2,
          {"type": "passage", "title": "Loaves of bread", "text": "The weights of a bakery's loaves are approximately normally distributed with a mean of 24.5 ounces and a standard deviation of 0.4 ounce. The label says 24 ounces. For a standard normal variable, P(Z < 1.25) = 0.8944 and P(Z < 1.96) = 0.975."},
          [(NORMAL, "normal_probability", "What proportion of the loaves weigh less than the label says?", "0.1056",
            [("0.8944", "That is the proportion above 24 ounces."), ("0.025", "That goes with z = −1.96. For 24 ounces, z = −1.25."), ("0.3944", "That is the area between 24 ounces and the mean.")],
            "z = (24 − 24.5)/0.4 = −1.25, and the area below −1.25 is 1 − 0.8944 = 0.1056."),
           (BINOM, "binomial", "A shop buys 6 loaves whose weights are independent of each other. What is the probability that at least one of them weighs less than 24 ounces?", "0.488",
            [("0.634", "That is 6 × 0.1056, which counts sets with several light loaves more than once."), ("0.512", "That is the probability that none of them does, 0.8944⁶."), ("0.363", "That is the probability of exactly one light loaf.")],
            "P(none) = 0.8944⁶ = 0.512, so P(at least one) = 1 − 0.512 = 0.488."),
           (NORMAL, "normal_inverse", "The baker can change the mean but not the standard deviation. To what mean, in ounces, should it be set so that only 2.5% of the loaves weigh less than 24 ounces?", "24.78",
            [("23.22", "That is below 24 ounces, so most loaves would be under the label's weight."), ("25.96", "Multiply 1.96 by the standard deviation, 0.4, before you add it."), ("25.28", "That adds 1.96 standard deviations to the old mean. Start from 24 ounces.")],
            "24 ounces has to be 1.96 standard deviations below the mean: mean = 24 + 1.96(0.4) = 24.78.")]),
    three("ten-free-throws", "medium", 2,
          table("Makes in 100 simulated sets of 10 free throws", ["Makes", "Sets"], [["3", 1], ["4", 3], ["5", 11], ["6", 19], ["7", 28], ["8", 23], ["9", 12], ["10", 3]]),
          [(BINOM, "binomial", "A player makes 70% of her free throws, and each try is independent of the others. A computer simulates 100 sets of 10 tries by this player. Let X be the number she makes in 10 tries. What are the mean and the standard deviation of X?", "Mean 7, standard deviation 1.45",
            [("Mean 7, standard deviation 2.1", "2.1 is np(1 − p), the variance. Take the square root."), ("Mean 3, standard deviation 1.45", "3 is the mean number of misses."), ("Mean 7, standard deviation 0.145", "0.145 is the standard deviation of the proportion, √(p(1 − p)/n).")],
            "The mean is np = 10(0.7) = 7, and the standard deviation is √(10 × 0.7 × 0.3) = √2.1 = 1.45."),
           (BINOM, "simulation", "Based on the simulation, what is the estimated probability that she makes 9 or more of 10 tries?", "0.15",
            [("0.12", "That counts only the sets with exactly 9."), ("0.85", "That is the share of the sets with 8 or fewer."), ("0.38", "That starts at 8. “9 or more” does not include 8.")],
            "12 + 3 = 15 of the 100 simulated sets have 9 or more, so the estimate is 15/100 = 0.15."),
           (BINOM, "simulation", "In her next game she makes 4 of 10. Her coach says that she no longer makes 70% of her tries. What does the simulation suggest?", "A 70% shooter makes 4 or fewer in only about 4% of such games, so the coach has some evidence",
            [("A 70% shooter makes exactly 7 of 10 in every game, so the coach is certainly right", "Even in the simulation only 28 of the 100 sets had exactly 7."), ("A 70% shooter often makes 4 or fewer, so the game says nothing about her shooting", "Only 1 + 3 = 4 of the 100 simulated sets had 4 or fewer."), ("The simulation had 4 makes at least once, so the coach is certainly wrong", "Rare results do happen. What matters is how rarely.")],
            "The simulation shows what chance alone does to a 70% shooter. 4 or fewer came up in 4 of 100 sets, which is rare, though one game does not prove anything.")]),
    three("what-people-stream", "hard", 2,
          figure(strips("What members stream most, by age: a mosaic plot", ("Under 30", "30 and over"), ("Movies", "Series", "Sports"), [[30, 50, 20], [40, 30, 30]], [40, 60])),
          [(PROB, "two_categorical", "The mosaic plot shows a sample of members of a streaming service. The width of a column is the share of the members in that age group. What proportion of all the members in the sample stream series most?", "0.38",
            [("0.40", "That averages 0.50 and 0.30 as if the age groups were the same size. The groups are 40% and 60% of the sample."), ("0.80", "Those two shares are of different groups, so they cannot be added."), ("0.20", "That leaves out the members who are 30 and over.")],
            "0.40 × 0.50 + 0.60 × 0.30 = 0.20 + 0.18 = 0.38."),
           (PROB, "conditional_probability", "One of the members who stream movies most is chosen at random. What is the probability that this member is under 30?", "0.333",
            [("0.30", "That is the share of the members under 30 who stream movies most. It turns the condition around."), ("0.12", "That is the share of all the members who are under 30 and stream movies most."), ("0.429", "That is 0.30 ÷ (0.30 + 0.40), which ignores the sizes of the age groups.")],
            "Under 30 and movies: 0.40 × 0.30 = 0.12. All with movies: 0.12 + 0.60 × 0.40 = 0.36. The probability is 0.12/0.36 = 0.333."),
           (PROB, "two_categorical", "What does the plot show about age group and what members stream most?", "They are associated in this sample, because the three shares are not the same in the two columns",
            [("They are associated in this sample, because one of the two columns is wider than the other", "The width shows how many members are in each age group, not what they stream."), ("They are not associated in this sample, because the two columns have the same total height", "Every column adds to 100%, whatever the data."), ("They are not associated in this sample, because each kind is streamed in both age groups", "The question is whether the shares differ, and they do.")],
            "If the variables were not associated, each part would have the same height in both columns. Here series take 50% of one column and 30% of the other.")]),
    three("parcels-in-a-van", "medium", 2,
          {"type": "passage", "title": "Parcels", "text": "The weights of the parcels that a company delivers are strongly skewed to the right, with a mean of 5.2 pounds and a standard deviation of 3.0 pounds. Each van carries a random sample of 36 parcels. For a standard normal variable, P(Z < 1.2) = 0.885 and P(Z < 1.6) = 0.945."},
          [(SAMPLE, "sampling_distributions", "Which describes the sampling distribution of the mean weight of the 36 parcels in a van?", "Approximately normal, with mean 5.2 pounds and standard deviation 0.5 pound",
            [("Strongly skewed to the right, with mean 5.2 pounds and standard deviation 3.0 pounds", "That describes the weights of single parcels."), ("Approximately normal, with mean 5.2 pounds and standard deviation 3.0 pounds", "The shape is right, but a mean of 36 varies less than single weights: 3.0/√36."), ("Strongly skewed to the right, with mean 5.2 pounds and standard deviation 0.5 pound", "With 36 parcels the central limit theorem makes the shape approximately normal.")],
            "The mean of the sample means is 5.2, and their standard deviation is 3.0/√36 = 0.5. A sample of 36 is large enough for the central limit theorem."),
           (SAMPLE, "sampling_distributions", "What is the probability that the mean weight of the 36 parcels in a van is more than 6.0 pounds?", "0.055",
            [("0.945", "That is the probability that the mean is less than 6.0 pounds."), ("0.395", "That uses 3.0 pounds, the standard deviation of single parcels. For the mean it is 0.5."), ("0.115", "That goes with z = 1.2. Here z = (6.0 − 5.2)/0.5 = 1.6.")],
            "z = (6.0 − 5.2)/0.5 = 1.6, and the area above 1.6 is 1 − 0.945 = 0.055."),
           (SAMPLE, "sampling_distributions", "Why can the values for Z not be used to find the probability that one parcel weighs more than 6.0 pounds?", "The weights of single parcels are strongly skewed, not approximately normal",
            [("The mean weight of single parcels is not known, only that of the vans", "The mean is given: 5.2 pounds."), ("A single parcel is less than 10% of all the parcels that the company delivers", "That condition is about independence, not about the shape."), ("The standard deviation of single parcels, 3.0 pounds, is too large", "A normal distribution can have any standard deviation.")],
            "Normal areas apply only where the distribution is approximately normal. That holds for the means of samples of 36, not for single parcels.")]),
]


# =========================================================================== sets of three, Unit 5

SCATTER, LINE = "stat_correlation", "stat_regression"
_CLIMB = list(zip(range(1, 9), [29, 26, 26.5, 23.5, 22, 22, 18.5, 18.5]))
_VINE = list(zip(range(1, 9), [7, 1, -3, -5, -5, -3, 1, 7]))
_CEREAL = [(2, 100, ""), (3, 108, ""), (5, 114, "A"), (6, 122, ""), (8, 128, ""), (9, 136, "B"), (11, 142, ""), (12, 110, "C"), (13, 154, ""), (15, 166, "D")]


def _vine():
    alt = ("Residual plot of 8 points: " + ", ".join(f"({x}, {r})" for x, r in _VINE) + ". A horizontal line marks a residual of 0. Horizontal axis: Week, 0 to 9. Vertical axis: Residual, -8 to 8.")
    return G.graph("Residuals for the height of a vine", "Week", "Residual (cm)", (0, 9, 1), (-8, 8, 2), points=[G.point(x, r, color="accent") for x, r in _VINE], hlines=[{"y": 0, "label": ""}], alt=alt)


def _cereal():
    alt = "Scatterplot of 10 points: " + ", ".join(f"({x}, {y})" + (f" labeled {n}" if n else "") for x, y, n in _CEREAL) + ". Horizontal axis: Sugar (grams), 0 to 16. Vertical axis: Calories, 80 to 180."
    return G.graph("Sugar and calories in one serving of 10 cereals", "Sugar (grams)", "Calories", (0, 16, 2), (80, 180, 20), points=[G.point(x, y, n, color="accent") for x, y, n in _CEREAL], alt=alt)


UNIT5 = [
    three("eight-weeks-of-hills", "medium", 5,
          figure(G.scatter_plot("Time to climb a hill, by week of training", "Week", "Time (minutes)", (0, 8, 1), (16, 32, 2), _CLIMB, fit=("", [(0, 30), (8, 18)]))),
          [(LINE, "regression", "A cyclist times one climb of the same hill in each of 8 weeks of training. The least-squares line is ŷ = 30 − 1.5x, where x is the week and ŷ the predicted time in minutes. Which is a correct interpretation of the slope?", "For each extra week of training, the predicted time goes down by 1.5 minutes",
            [("For each extra week of training, the time went down by exactly 1.5 minutes", "The points do not all lie on the line. The slope is about the predicted time."), ("For each extra minute on the climb, the predicted number of weeks goes down by 1.5", "The slope is the change in y for one more unit of x, not the reverse."), ("With no training at all, the predicted time for the climb is 1.5 minutes", "That describes an intercept, and the intercept is 30 minutes.")],
            "The slope is the predicted change in y, here −1.5 minutes, for an increase of 1 in x, one more week."),
           (LINE, "regression", "What is the residual for week 3, when the climb took 26.5 minutes?", "1.0 minute",
            [("−1.0 minute", "A residual is observed minus predicted: 26.5 − 25.5."), ("25.5 minutes", "That is the predicted time for week 3."), ("−3.5 minutes", "That compares the time with the intercept, 30, not with the prediction for week 3.")],
            "The prediction is 30 − 1.5(3) = 25.5 minutes. The residual is 26.5 − 25.5 = 1.0 minute: the climb took longer than the line predicts."),
           (LINE, "extrapolation", "The line predicts a time of 0 minutes for week 20. What does this show?", "The pattern of the first 8 weeks cannot go on, so the line should not be used so far outside the data",
            [("The slope was worked out wrongly, because a correct line never predicts an impossible value", "The line fits the 8 weeks well. The trouble is the use of it at x = 20."), ("The two variables are not associated, because an association would hold for every week", "They are clearly associated during the 8 weeks."), ("The cyclist will need about 20 weeks of training to climb the hill as fast as anyone can", "No one climbs a hill in 0 minutes.")],
            "This is extrapolation: x = 20 is far beyond the data, which end at x = 8. Times cannot keep falling by 1.5 minutes a week.")]),
    three("vine-residuals", "hard", 5, figure(_vine()),
          [(LINE, "regression", "The height of a vine is measured once a week for 8 weeks. The least-squares line for height (cm) against week is ŷ = 4 + 6x, with r² = 0.90. The graph shows the residuals. Is a line the right model for these data?", "No, because the residuals follow a clear curve",
            [("Yes, because r² is 0.90, which is close to 1", "A high r² does not show that the form is linear. The residual plot does show the form."), ("Yes, because about half of the residuals are positive", "For any least-squares line the residuals add to 0. What matters is their pattern."), ("No, because the residuals are not all equal to 0", "Residuals from a good model are not all 0. They show no pattern.")],
            "Residuals from a suitable line are scattered with no pattern. These start high, dip below zero and rise again, so the growth is curved."),
           (LINE, "regression", "What was the height of the vine in week 6?", "37 cm",
            [("40 cm", "That is the predicted height. Add the residual, −3."), ("43 cm", "The residual is negative, so the vine was shorter than predicted."), ("−3 cm", "That is the residual, not the height.")],
            "The predicted height is 4 + 6(6) = 40 cm, and the residual is −3. Observed = 40 + (−3) = 37 cm."),
           (LINE, "regression", "If the curve goes on, what would the line do in weeks 9 and 10?", "It would predict heights that are too low, by more and more",
            [("It would predict heights that are too high, by more and more", "At the right end the residuals are positive and growing: the vine is above the line."), ("It would predict heights that are about right, as the residuals add to 0", "The residuals of the 8 weeks add to 0. That says nothing about later weeks."), ("It would predict heights that are too low in one week and too high in the next", "The residuals do not jump from side to side. They rise steadily after week 5.")],
            "From week 5 on the residuals rise: −5, −3, 1, 7. If that goes on, the vine will be farther and farther above the line.")]),
    three("two-models-of-car", "hard", 5,
          table("Price ($1,000s) against age (years)", ["Model", "Intercept", "Slope", "r²"], [["Ash", 28, "−1.8", 0.81], ["Birch", 35, "−2.6", 0.64]]),
          [(SCATTER, "r_squared", "For samples of two models of used car, the table gives the least-squares line for price against age. What is the correlation between age and price for the Birch?", "−0.80",
            [("0.80", "The slope is negative, so the correlation is negative too."), ("−0.64", "Take the square root of r² and give it the sign of the slope."), ("−2.6", "That is the slope. A correlation is never below −1.")],
            "√0.64 = 0.80, and the slope is negative, so r = −0.80."),
           (LINE, "regression", "Which statement do the two lines support?", "The Birch loses more value for each year, but age accounts for more of the variation in price for the Ash",
            [("The Birch loses more value for each year, and age accounts for more of its variation in price", "The first part is right. But r² is 0.81 for the Ash and only 0.64 for the Birch."), ("The Ash loses more value for each year, because its value of r² is closer to 1", "r² does not say how steep a line is. The slopes are −1.8 and −2.6."), ("The Ash loses more value for each year, but age accounts for more of the variation for the Birch", "Both parts are the wrong way around: compare the slopes, and then the values of r².")],
            "The slope gives the predicted loss for each year: $2,600 against $1,800. r² gives the share of the variation in price that age accounts for: 81% against 64%."),
           (LINE, "regression", "At what age, in years, do the two lines predict the same price?", "8.75",
            [("14.3", "That adds the intercepts and adds the slopes. Set the two predictions equal and solve."), ("1.6", "That adds the slopes. Subtract one from the other: the gap closes by 0.8 each year."), ("7.0", "7 is the difference between the intercepts. Divide it by the difference between the slopes.")],
            "28 − 1.8x = 35 − 2.6x gives 0.8x = 7, so x = 8.75 years.")]),
    three("iced-tea-days", "medium", 5,
          {"type": "passage", "title": "Iced tea", "text": "For 40 summer days, a café records the high temperature x, in °F, and the number of glasses of iced tea sold, y. The temperatures run from 62 to 91 °F, with a mean of 75. The mean number of glasses is 110. The least-squares line has a slope of 3.2, and r = 0.88."},
          [(LINE, "regression", "What is the y-intercept of the least-squares line?", "−130",
            [("110", "That is the mean of y. The line has that height at x = 75, not at x = 0."), ("350", "The slope is positive, so the line is lower at x = 0 than at x = 75: subtract."), ("23.4", "That is 75/3.2. Use the point of means: 110 − 3.2 × 75.")],
            "The line passes through the point of means (75, 110): intercept = 110 − 3.2(75) = −130."),
           (LINE, "regression", "On an 80-degree day the residual was −9. How many glasses were sold?", "117",
            [("126", "That is the prediction for 80 degrees. Add the residual."), ("135", "The residual is negative, so fewer glasses were sold than predicted."), ("101", "Start from the prediction for 80 degrees, not from the mean of 110.")],
            "The prediction is 110 + 3.2(80 − 75) = 126. Observed = 126 + (−9) = 117."),
           (SCATTER, "r_squared", "Which conclusion do the data support?", "About 77% of the variation in glasses sold is accounted for by the linear relationship with temperature",
            [("About 88% of the variation in glasses sold is accounted for by the linear relationship with temperature", "0.88 is r. The share of the variation is r² = 0.88²."), ("On about 88% of the days, a higher temperature than the day before brought higher sales", "r measures how closely the points follow a line. It is not a percent of days."), ("Each extra glass of iced tea that is sold raises the predicted temperature by 3.2 degrees", "The slope is the change in glasses for one degree, and selling tea does not heat the air.")],
            "r² = 0.88² = 0.77, the proportion of the variation in y that the line accounts for.")]),
    three("cereal-boxes", "easy", 5, figure(_cereal()),
          [(SCATTER, "scatterplots", "The scatterplot shows the sugar and the calories in one serving of 10 breakfast cereals. Which describes the association?", "Positive, strong and linear, with one unusual point",
            [("Negative, strong and linear, with one unusual point", "The points rise from left to right, so the association is positive."), ("Positive, strong and curved, with no unusual points", "The points follow a line, and one of them lies far below it."), ("Positive, weak and linear, with no unusual points", "Nine of the points lie close to a line, and the other stands out.")],
            "Cereals with more sugar tend to have more calories. The points lie close to a rising line, except for one."),
           (SCATTER, "scatterplots", "Which labeled point departs most from the pattern of the others?", "Point C",
            [("Point A", "It lies along the same line as the other points."), ("Point B", "It lies along the same line as the other points."), ("Point D", "It is at the end of the pattern, but it follows the pattern.")],
            "At 12 grams of sugar the pattern suggests about 150 calories. Point C has 110."),
           (LINE, "regression", "Going by the pattern of the other points, about how many calories would you predict for a cereal with 7 grams of sugar in a serving?", "125",
            [("105", "Cereals with 3 grams have about that many. The points near 7 grams are higher."), ("145", "Cereals with 11 or 12 grams have about that many. The points near 7 grams are lower."), ("165", "The cereal with 15 grams has about that many. The points near 7 grams are lower.")],
            "The points at 6 and 8 grams have 122 and 128 calories, so about 125 is in line with the pattern.")]),
    three("pools-and-sunburn", "easy", 5,
          {"type": "passage", "title": "Pools and sunburn", "text": "For a random sample of 90 towns, a researcher records the number of swimming pools and the number of sunburns treated at clinics in one summer. The correlation is r = 0.70. The least-squares line is ŷ = 12 + 8x, where x is the number of pools and ŷ the predicted number of sunburns."},
          [(LINE, "regression", "A town has 5 pools. How many sunburns does the line predict?", "52",
            [("40", "Add the intercept, 12."), ("100", "Only the slope is multiplied by 5: 12 + 8 × 5, not (12 + 8) × 5."), ("68", "That is 12 × 5 + 8. The slope, 8, goes with the number of pools.")],
            "ŷ = 12 + 8(5) = 52."),
           (SCATTER, "correlation", "A newspaper says that closing pools would lower the number of sunburns. Why does the correlation not show this?", "Sunny towns with many people may have more of both, and closing pools would change neither",
            [("A correlation of 0.70 is too weak to show that the two numbers are related at all", "It shows a fairly strong linear association. The question is what causes it."), ("The correlation shows the opposite: sunburns lead towns to build more swimming pools", "A correlation does not show cause in either direction."), ("The two numbers were not measured in the same units, so they cannot be compared", "A correlation does not depend on units.")],
            "This is an observational study. The size and the climate of a town can affect both numbers, so the association does not show that pools cause sunburns."),
           (SCATTER, "correlation", "The researcher then gives the sunburns in dozens and not one by one. What happens to the correlation?", "It stays 0.70, because r does not depend on units",
            [("It becomes 0.70 ÷ 12, because each number is divided by 12", "The numbers are divided by 12. Their z-scores, and r, stay the same."), ("It becomes 0.70², because the scale of the response is changed", "Changing the scale does not square r."), ("It becomes −0.70, because the numbers of sunburns get smaller", "The pattern still rises from left to right.")],
            "A change of units multiplies every value of y by the same positive number, and r is not affected.")]),
]

SETS = {"apstats": SINGLES + UNIT2 + UNIT5}


# =========================================================================== lesson screens for the new topics

SCREENS = {
    "stat_describing": [
        ("Variables, tables and bar charts", "Start with one observational unit: what is one row of the data about? A variable is a fact recorded for each unit. If its values are kinds or labels, it is categorical. If they are counts or measurements, it is quantitative.",
         ["Digits can be labels: a ZIP code is categorical.", "Counts are discrete. Measurements such as time and weight are continuous.", "Relative frequency = count ÷ total. Compare groups of different sizes with it, not with counts.", "Bar chart: check that the axis starts at 0 before you compare heights."]),
        ("Stemplots, and comparing two groups", "In a stem-and-leaf plot each leaf is one value: 3 | 5 is 35 when the key says so. Two groups can share the stems, with the leaves of one group running to the left.",
         ["Count leaves in order to find the median and the quartiles.", "To compare groups, say which center is greater and which group varies more.", "Name what stands out: gaps, clusters and unusual values.", "Two rules mark outliers: more than 1.5 × IQR beyond a quartile, or more than 2 standard deviations from the mean."]),
    ],
    "stat_sampling": [
        ("A question worth investigating", "A study starts with a question that names the variable and the population. It asks about something that varies, it can be answered with data, and it is fixed before the data are seen.",
         ["Population: all the units the question is about. Its size is N.", "Sample: the units you have data from. Its size is n.", "A parameter describes the population; a statistic describes the sample.", "Changing the question to fit the results makes a chance difference look like a finding."]),
    ],
    "stat_experiments": [
        ("Reading the plan of a study", "Find the parts in order. What is one experimental unit? What was assigned to it, or what was it already like? What was measured in the end?",
         ["Prospective: units are chosen now and followed. Retrospective: records of the past are read.", "A confounding variable is associated with the explanatory variable and with the response.", "Treatments: multiply the numbers of values of the explanatory variables.", "Direct control keeps other conditions the same. Random assignment makes the groups alike at the start.", "Volunteers: the results are for people like them."]),
    ],
    "stat_probability": [
        ("Two categorical variables in a graph", "In a segmented bar chart every bar adds to 100%, so compare the heights of the parts. In a mosaic plot the width of a column also shows how large the group is.",
         ["The shares differ from group to group: the variables are associated.", "The shares are the same in every group: no association.", "Mosaic plot: the area of a part is its share of everyone, width × height.", "Joint: cell ÷ grand total. Conditional: cell ÷ row total or column total."]),
        ("Simulations, and events that cannot meet", "A simulation gives each outcome its share of random digits and counts how often an event comes up. The more trials, the closer the proportion gets to the probability.",
         ["For 30%, use 3 of the 10 digits: 0, 1 and 2.", "The law of large numbers is about the long run. A coin does not make up for past tosses.", "Mutually exclusive: both cannot happen, so P(A and B) = 0 and P(A or B) = P(A) + P(B).", "Mutually exclusive is not independent: if A happens, B cannot."]),
    ],
    "stat_random_variables": [
        ("Building a distribution, and cumulative tables", "List the values of X, and find the probability of each with the rules. A value that can come about in two orders gets both. A cumulative table gives P(X ≤ x) for each value.",
         ["P(X = 3) = P(X ≤ 3) − P(X ≤ 2).", "P(X > 3) = 1 − P(X ≤ 3).", "Two draws without replacement: the second probability depends on the first draw.", "Check: the probabilities of all the values add to 1."]),
    ],
    "stat_sampling_dist": [
        ("Estimators, and shuffling the results", "A statistic is unbiased if its values average the parameter over many samples. To see what chance alone can do in an experiment, deal its results out to the groups again and again. That gives a randomization distribution.",
         ["Bias is about the center of the estimates, and variability about their spread.", "Sample proportion: n at most 10% of the population; np and n(1 − p) at least 10 for a normal shape.", "Each dot is a difference between two means after one reshuffle.", "A real difference that shuffling rarely matches is evidence of an effect."]),
    ],
    "stat_ci_proportion": [
        ("What the confidence level promises", "The population proportion is fixed. The interval moves from sample to sample. A level of 95% means that about 95% of the intervals made this way, over many random samples, contain the proportion.",
         ["One interval either contains the proportion or not. The 95% is about the method.", "Of 200 intervals at 95%, about 10 miss.", "Conditions: a random sample; n at most 10% of the population; at least 10 successes and 10 failures in the sample."]),
    ],
    "stat_test_proportion": [
        ("Setting up a test, and the tail for P", "Say what p is the proportion of: all of the population, never the sample. H₀ gets the claimed value. Hₐ says what is suspected.",
         ["Normality condition: use the counts expected under H₀, np₀ and n(1 − p₀), not the observed ones.", "Hₐ with > or <: one tail, in the direction of Hₐ. Hₐ with ≠: double the tail.", "A sample that points away from Hₐ gives a P-value above 0.5."]),
    ],
    "stat_two_proportions": [
        ("Two samples or two treatments", "The difference in sample proportions is centered at p₁ − p₂, and its variance is the sum of the two variances. The conditions depend on where the data come from.",
         ["Two random samples: independent, and each at most 10% of its population.", "A randomized experiment: random assignment is enough. No 10% condition.", "Interval: at least 10 observed successes and failures in each group.", "Test: at least 10 expected in each, worked out with the combined proportion.", "An interval above 0.05 supports “more than 5 points higher”; one that only includes 0.05 does not."]),
    ],
    "stat_chi_square": [
        ("The chi-square distribution and its table", "The statistic adds squares, so it is never negative. Its distribution has a long right tail, and only large values are evidence against H₀.",
         ["Find df = (rows − 1)(columns − 1) and read that row of the table.", "The headings are areas to the right. A statistic between two columns has a P-value between their headings.", "More degrees of freedom: the curve moves right and is less skewed."]),
    ],
    "stat_t_intervals": [
        ("Pairs, and two separate groups", "Do the values come in pairs? Then subtract, and treat the differences as one sample. If not, use a two-sample interval for the difference between the means.",
         ["Pairs: mean of the differences ± t* × s/√n, with n the number of pairs.", "Two groups: (x̄₁ − x̄₂) ± t* × √(s₁²/n₁ + s₂²/n₂).", "Technology gives the df: between the smaller n − 1 and n₁ + n₂ − 2.", "0 inside the interval: a difference is not shown.", "Each sample needs 30 values or no strong skewness and no outliers."]),
    ],
    "stat_t_tests": [
        ("Which test, and which way", "Name the parameter first: a mean μ, a mean difference, or μ₁ − μ₂. The order of subtraction decides whether Hₐ is above or below 0.",
         ["Pairs: a one-sample t test on the differences. Check the shape of the differences only.", "Two independent groups: a two-sample t test.", "P-value: if H₀ is true, the probability of a result at least this far in the direction of Hₐ.", "A randomized experiment needs no 10% condition."]),
    ],
    "stat_regression": [
        ("Inside the data, and at x = 0", "A line is trustworthy between the smallest and the largest x in the data. That is interpolation. Outside that range the pattern may change.",
         ["The y-intercept is the prediction for x = 0. Ask whether x = 0 is near the data and makes sense.", "A negative weight or a height at age 0 is a sign of extrapolation.", "Positive residual: the line predicted too little. Negative: too much."]),
    ],
}
