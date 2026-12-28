"""AP Psychology by official topic, part 1: how studies are judged, and Unit 1 (topics 1.1 to 1.6).

Format in topics.py; parts 2 and 3 are topics_appsych2.py (Units 2 and 3) and topics_appsych3.py
(Units 4 and 5). Every study described here is invented for practice. The psychology was checked
against the pages named in docs/fact-checks/v321-appsych.md."""
from __future__ import annotations

import math

from . import figures as F
from .ap_core import table as data_table
from .ap_data import ask, both_ways
from .topics import several, table, text

INVENTED = "An invented study, written for practice."
INVENTED_CASE = "An invented case, written for practice."
APPLY, DATA, COMPARE = "applications", "data_analysis", "comparisons"


def one(id, tier, skill, prompt, right, wrong, why, source=None, sub=None):
    """One question; with a study, table or graph beside it, it counts among the data questions."""
    s = {"id": id, "difficulty": tier, "source": source,
         "questions": [(skill, sub or (DATA if source else APPLY), prompt, right, wrong, why)]}
    return {**s, "tags": ["data-question"], "seconds": 80} if source else {**s, "seconds": 60}


def study(id, tier, source, *questions):
    """Two or three questions on one study; each is (skill, prompt, right, wrong, why)."""
    return {"id": id, "difficulty": tier, "source": source, "seconds": 80,
            "questions": [(skill, DATA, prompt, right, wrong, why) for skill, prompt, right, wrong, why in questions]}


def report(title, body):
    return text(title, body, INVENTED)


def scene(title, body):
    """A report of what happened to somebody, where nothing was studied."""
    return text(title, body, INVENTED_CASE)


def report_and_table(title, body, caption, heads, rows, credit=INVENTED):
    return several(title, [text("The study", body, credit), {**table(caption, heads, rows), "title": "The results"}])


# ==================================================================== computed families

# what each experiment tested, against a group that went without; at most 11 letters, so that the table fits a phone
_EFFECTS = ["Praise", "Short nap", "Quiet music", "Daily walk", "Phone away", "Quizzing", "Later start", "Paper notes", "Tutoring", "Gratitude"]
_SMALL, _MEDIUM, _LARGE = (0.08, 0.12, 0.15, 0.2), (0.35, 0.4, 0.5, 0.6), (0.8, 0.9, 1.1, 1.3)


def two_group_p(effect, people):
    """The two-tailed p value of a t test on two equal groups whose means differ by ``effect`` standard deviations."""
    t, df = effect * math.sqrt(people / 4), people - 2
    if df > 300:
        return math.erfc(t / math.sqrt(2))
    scale = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    height, n = (lambda x: scale * (1 + x * x / df) ** (-(df + 1) / 2)), 400
    area = sum((1 if i in (0, n) else 4 if i % 2 else 2) * height(i * t / n) for i in range(n + 1)) * t / n / 3
    return 1 - 2 * area


def _p(value):
    return "< .001" if value < 0.001 else (f"{value:.3f}" if value < 0.0995 else f"{value:.2f}").lstrip("0")


def effect_table(rng, d):
    """Effect size and statistical significance, read separately (course description, skill 3.C)."""
    rows = rng.sample(_EFFECTS, 4)
    size = [rng.choice(_SMALL), rng.choice(_MEDIUM), rng.choice(_LARGE), rng.choice([0.25, 0.45, 0.55])]
    # a tiny effect in a huge study is significant; a large one in a tiny study may not be
    people = [rng.choice([4000, 5200, 6800]), rng.choice([160, 180, 220]), 8, rng.choice([20, 24])]
    p = [_p(two_group_p(s, n)) for s, n in zip(size, people)]
    eq = lambda i: f"p {p[i]}" if p[i].startswith("<") else f"p = {p[i]}"
    order = list(range(4))
    rng.shuffle(order)
    names = rows
    show = lambda heads, col: data_table("Four experiments: effect size, p value and number of people", heads, [[names[i], *[c[i] for c in col]] for i in order])
    stim = show(["Tested", "Effect", "p", "People"], [size, p, [f"{n:,}" for n in people]])
    if d == "easy":
        if rng.random() < 0.5:
            return ask(rng, "Which experiment found the largest effect?", names[2], [(names[i], f"Its effect size is {size[i]}, smaller than {size[2]}.") for i in (0, 1, 3)],
                       f"The effect size says how big the difference between the groups was. {names[2]} has the largest, {size[2]}. The p value and the number of people do not measure the size of an effect.", stim, tags=["psychology"])
        k = rng.choice([0, 1, 2])
        word = ["small", "medium", "large"][k]
        return ask(rng, f"By the usual guide, how would you describe the effect size for “{names[k]}”?", word.capitalize(),
                   [(w.capitalize(), n) for w, n in (("small", "Small means about 0.2 or less."), ("medium", "Medium means about 0.3 to 0.7."), ("large", "Large means 0.8 or more.")) if w != word]
                   + [("Impossible to say without the p value", "The effect size stands on its own; the p value answers a different question.")],
                   f"The guide: about 0.2 or less is small, 0.3 to 0.7 medium, 0.8 or more large. Here it is {size[k]}.", stim, tags=["psychology"])
    if d == "medium":
        k = rng.choice([0, 1])
        other = 1 - k
        return ask(rng, "Take p < .05 as the cutoff for statistical significance. " + ("Which result is statistically significant although its effect is small?" if k == 0 else "Which result is statistically significant and of medium size?"), names[k],
                   [(names[other], f"It is significant too, but its effect size is {size[other]}, " + ("which is medium." if k == 0 else "which is small.")), (names[2], f"Its p value is {p[2]}, above .05, so it is not significant."), (names[3], f"Its p value is {p[3]}, above .05, so it is not significant.")],
                   f"{names[k]}: {eq(k)}, below .05, with an effect size of {size[k]}. " + (f"With {people[0]:,} people, even a tiny difference can be told apart from chance." if k == 0 else "The two numbers answer different questions: is it real, and how big is it?"), stim, tags=["psychology"])
    k = rng.choice([0, 2])
    right, wrong = both_ways(["The difference is unlikely to be chance alone", "The difference could easily be chance"], ["it is small", "it is large"],
                             "The difference is unlikely to be chance alone" if k == 0 else "The difference could easily be chance", "it is small" if k == 0 else "it is large",
                             lambda v, r: "Use the p value for the first half of the statement and the effect size for the second.")
    fix = lambda s: s.replace(", because", ", and")
    return ask(rng, f"Which statement describes the result for “{names[k]}”? Take p < .05 as the cutoff for significance.", fix(right), [(fix(o), n) for o, n in wrong],
               f"{eq(k)[0].upper() + eq(k)[1:]}, {'below' if k == 0 else 'above'} .05. The effect size is {size[k]}, which is {'small' if k == 0 else 'large'}. "
               + ("A very large study can find differences too small to matter in daily life." if k == 0 else f"With only {people[2]} people, a study can miss an effect that is really there. It should be repeated with more."), stim, tags=["psychology"])


COURSE = {"appsych": [("psy_research", effect_table, 4)]}


# ==================================================================== judging studies (science practices 2 and 3)

_R = "psy_research"
RESEARCH = [
    study("phone-on-the-desk", "medium", report_and_table(
        "Phone on the desk",
        "A researcher asked whether a phone in sight makes hard work harder. She announced the study in her own lecture, and 90 students signed up. A computer put 30 of them at random into each of three groups: "
        "phone face down on the desk, phone in a bag, or phone in another room. All worked on the same number puzzles for 20 minutes. An assistant who did not know the groups counted the puzzles solved correctly.",
        "Puzzles solved (p = .02)", ["Phone", "Mean", "SD"], [["On the desk", "11.2", "3.9"], ["In a bag", "12.9", "4.1"], ["Another room", "14.1", "4.0"]]),
        (_R, "Which is the operational definition of performance in this study?", "The number of puzzles solved correctly in 20 minutes",
         [("The place where each student's phone was kept", "That is the independent variable, the thing the researcher set."),
          ("The ability to keep one's mind on hard work", "That is the idea behind the study. It does not say how performance was measured."),
          ("How distracted the students said that they felt", "Nobody asked them this. The measure was a count of puzzles.")],
         "An operational definition says exactly how a variable is measured, so that others can repeat the study. Here performance is a count of correct puzzles in a fixed time."),
        (_R, "Which feature keeps the scorer's expectations from affecting the results?", "The assistant did not know which group a student was in",
         [("A computer decided which student went into which group", "That makes the groups alike at the start. It does not affect how the puzzles are scored."),
          ("Each of the three groups had the same number of students", "Equal groups are tidy, but a scorer with a favorite result could still be generous to one."),
          ("The students in all three groups were given the same puzzles", "That keeps the task from being a confounding variable. It does not control the scorer.")],
         "A scorer who knows the groups may, without meaning to, count in favor of the expected result. Keeping the scorer blind to the groups prevents this experimenter bias."),
        (_R, "Which change would best allow the results to be extended to all students at the university?", "Draw the participants at random from the list of all students",
         [("Put the students into the three groups by drawing lots", "The groups were already formed by chance. That supports a claim about cause, not about who the result covers."),
          ("Repeat the study with 300 students taken from the same large lecture", "A larger sample from one lecture still leaves out everyone who does not take that course."),
          ("Explain the purpose of the study to the students afterward", "Debriefing is an ethical duty. It does not change who took part.")],
         "The students were a convenience sample from one lecture. Random sampling gives every student at the university an equal chance of being included, so the sample is likely to resemble them.")),

    study("volunteers-and-happiness", "hard", report(
        "Do volunteers live happier lives?",
        "Researchers mailed a survey to 6,000 adults picked at random in one state, and 1,240 returned it. People wrote how many hours they had volunteered in the past month and rated their satisfaction with life from 1 to 10. "
        "Hours and satisfaction were positively correlated (r = .31, p < .001). A local paper ran the story under the headline “Volunteering Makes You Happy.”"),
        (_R, "A reader replies: “Maybe people who are already happy are the ones who offer to help.” Which problem does the reader raise?", "The directionality problem",
         [("The third-variable problem", "That would name something else, such as income or free time, that affects both. The reader names only the two variables measured."),
          ("Social desirability bias", "That would be people giving answers that make them look good."),
          ("Regression toward the mean", "That is the drift of extreme scores toward the average when something is measured again.")],
         "A correlation does not show which variable comes first. Volunteering may raise satisfaction, or satisfaction may lead to volunteering. That is the directionality problem."),
        (_R, "Which further finding would suggest that a third variable lies behind the correlation?", "Among people of similar income, hours and satisfaction are unrelated",
         [("Among people over 60, the correlation is a little stronger than .31", "That says the pattern is stronger in one age group. It does not explain it away."),
          ("In a second state, the same survey gives a correlation of .33", "That repeats the finding and makes chance less likely. It says nothing about what lies behind it."),
          ("People who volunteer more hours also say that they sleep better", "That adds another correlation. It does not show that the first one depends on something else.")],
         "If the link disappears once income is held steady, income may be what raises both. Better-off people may have more time to give and also more reasons to be satisfied."),
        (_R, "Which fact about the sample gives the most reason for doubt about the results?", "Only about one in five of the people who were sent a survey returned it",
         [("The 6,000 people who were sent the survey were picked at random", "That is a strength: everyone in the state had an equal chance of being picked."),
          ("The people who answered live in one state and not in the whole country", "The results may still hold for that state. This limits the claim but does not bias the sample."),
          ("The survey was answered by adults of all ages and not by one age group", "A wide range of ages makes the sample more like the population, not less.")],
         "1,240 of 6,000 is about 21%. People who like helping may also be the ones who take the trouble to return a survey, so those who answered may differ from those who did not.")),

    study("crosswalk-count", "easy", report(
        "At the crosswalk",
        "From a table by a café window, two researchers watched one crosswalk on five weekday mornings. Without speaking to anyone, each noted whether a person looked at a phone while crossing. They then compared their notes. "
        "Of 812 people, 203 looked at a phone, and the two observers agreed on 97% of the people."),
        (_R, "Which research method did they use?", "Naturalistic observation",
         [("An experiment", "They changed nothing and put no one into a group."), ("A case study", "A case study looks at one person or a small group in great depth."), ("A meta-analysis", "A meta-analysis combines the results of many earlier studies.")],
         "They recorded behavior where it normally happens and did not interfere with it."),
        (_R, "Why did the researchers compare their notes?", "To check that the behavior was recorded in the same way by both",
         [("To make sure that the people crossing had agreed to be watched", "Comparing notes cannot show that. Nobody was asked."), ("To find out why some of the people looked at their phones", "Notes on behavior do not give a person's reasons."),
          ("To turn the study into an experiment with two groups to compare", "Two observers are not two groups of participants.")],
         "If two people watching the same thing record the same thing, the measure is reliable. Agreement of 97% is high."),
        (_R, "Which question can this study NOT answer?", "Whether phones cause people to cross more slowly",
         [("What share of the people crossing looked at a phone", "It can: 203 of 812 is 25%."), ("How often two observers agree about what they saw", "It can: they agreed on 97% of the people."),
          ("Whether phone use at a crosswalk on weekday mornings is common", "It can, for this crosswalk: one person in four did it.")],
         "Nobody's phone use was changed and nobody's speed was measured. A claim about cause needs an experiment.")),

    study("two-reading-programs", "hard", report_and_table(
        "Two reading programs",
        "A district tried two reading programs in two schools for a year. In each school 100 third graders took the same test at the end.",
        "Scores on the reading test (0 to 100)", ["School", "Mean", "Median", "SD"], [["Oak", "72", "72", "5"], ["Elm", "72", "79", "18"]]),
        (_R, "What does the difference in standard deviation show?", "Scores at Elm were spread much more widely around the mean",
         [("Scores at Elm were higher on average than scores at Oak", "The means are the same, 72."), ("Scores at Oak were less accurate than scores at Elm", "The standard deviation describes the spread of scores, not their accuracy."),
          ("More of the students at Oak scored below the mean of 72", "At Oak the mean and the median are both 72, so about half scored below it.")],
         "The standard deviation is a typical distance from the mean: about 5 points at Oak and 18 at Elm. The average child did equally well, but at Elm the children differed far more."),
        (_R, "At Elm the median is well above the mean. What does that suggest about the scores there?", "A group of very low scores pulls the mean down",
         [("A group of very high scores pulls the mean up", "That would put the mean above the median."), ("The scores form a symmetrical, bell-shaped curve", "In a symmetrical distribution the mean and the median are about equal, as at Oak."),
          ("The mean was worked out from too few of the scores", "Both schools tested 100 children.")],
         "The mean moves toward a long tail and the median hardly does. A mean of 72 below a median of 79 points to a tail of low scores: a negatively skewed distribution."),
        (_R, "The 10 lowest scorers at Elm are tested again two weeks later, with no extra teaching, and most score higher. Which explanation needs no change in their reading ability?", "Regression toward the mean",
         [("Statistical significance", "That tells you whether a difference is likely to be due to chance. It does not explain why these scores rose."), ("Random assignment", "The children were picked for their low scores, not placed in groups by chance."),
          ("A placebo effect", "Nobody gave them a treatment that they expected to work.")],
         "An extreme score is partly bad luck: a poor night's sleep, a few wrong guesses. On a second test the luck is rarely as bad, so extreme scores tend to move toward the average.")),

    one("falsifiable-hypothesis", "medium", _R, "Which hypothesis could be shown to be false by a study?", "Children who nap after a lesson recall more of it the next day than children who do not",
        [("Every dream has a meaning, though the dreamer may never be able to find out what it is", "No result could count against this, because a missing meaning can always be called hidden."),
         ("People do what they really want to do, whatever they may say to researchers about it", "Whatever a person does would be taken as proof, so no result could go against it."),
         ("Some people are unlucky, even when nothing that has happened to them so far shows it", "It allows for having no evidence at all, so it cannot be tested.")],
        "A scientific hypothesis has to be falsifiable: some possible result must be able to prove it wrong. If the children who napped recalled no more than the others, the first statement would fail."),
    one("many-studies-at-once", "easy", _R, "A psychologist gathers the results of 48 published experiments on sleep and memory and combines them statistically into one overall result. What is this method called?", "A meta-analysis",
        [("A case study", "A case study looks closely at one person or a small group."), ("A longitudinal study", "That follows the same people over a long time."), ("A double-blind experiment", "She runs no experiment of her own; she combines the results of others.")],
        "A meta-analysis treats the results of many studies as its data. An overall result from 48 experiments is less likely to be an accident than the result of any one of them."),
    one("likert-or-interview", "medium", _R, "To learn about homesickness, one team asks new students to rate “I miss home” from 1 to 5. A second team talks with each student for half an hour, asks the same six questions and studies the wording of the answers. How do the two differ?",
        "The first gives quantitative data, the second qualitative",
        [("The first collects qualitative data, the second quantitative data", "It is the other way round. Ratings are numbers; the wording of answers is not."),
         ("The first is an experiment, the second a correlational study", "Neither team changed anything, so neither is an experiment."),
         ("The first uses random sampling, the second random assignment", "Nothing is said about how the students were chosen, and no groups were formed.")],
        "A rating scale of this kind (a Likert scale) gives numbers that can be averaged. A structured interview gives descriptions in words, which show more of what a person means and are harder to compare."),
    one("wording-of-a-survey", "medium", _R, "A survey for a school newspaper asks, “How often do you, like most honest students, report cheating?” Why are the answers likely to mislead?", "The wording pushes students toward the answer that looks good",
        [("The question asks for an opinion that cannot be put into numbers", "“How often” can be answered with a number."), ("The students who answer were not first placed into two groups by chance", "A survey does not need groups. The trouble is in the question."),
         ("The question has not been approved by a second group of students", "Nothing requires that. The wording itself is at fault.")],
        "The phrase “like most honest students” tells people which answer is admired. People then overstate what they do. This is social desirability bias, and a neutral question reduces it: “In the past month, how many times did you report cheating?”"),
    one("gym-door-sample", "easy", _R, "To find out how much exercise adults in a town get, a student questions the first 50 people who come out of a gym. What is the main problem?", "The sample leaves out most people who do not exercise",
        [("The sample was picked so that every adult in the town had the same chance", "It was not: only people at the gym could be picked."), ("The student did not change anything to see what effect it would have", "A question about “how much” does not need an experiment."),
         ("The student should have told the people the results before asking them", "Telling people the expected result would add bias.")],
        "People leaving a gym exercise more than most. The sample is easy to reach, a convenience sample, and it does not represent the town. That is sampling bias."),
    one("who-knows-the-pill", "medium", _R, "In a test of a pill for migraine, patients do not know whether they have the drug or a sugar pill. The doctors who rate their pain do know. Which risk remains?", "The doctors' expectations may color their ratings",
        [("The patients' own expectations may differ between the two groups", "The patients are blind to their group, so both groups expect the same."), ("The sugar pill may contain some of the drug that is being tested", "A placebo has no active ingredient."),
         ("The two groups may be given different amounts of information", "Nothing says so. The risk that remains lies with the people who rate the pain.")],
        "This is a single-blind study. A doctor who knows that a patient has the real drug may see improvement that is not there. In a double-blind study neither side knows."),
    one("ten-year-olds-agree", "easy", _R, "A psychologist wants to test the memory of 10-year-olds at a school. Their parents have signed a consent form. What else do the ethical rules ask for?", "The children's own agreement, in words they understand",
        [("A signature from every teacher who works at the school", "Teachers do not consent for the children."), ("A promise that each child will finish the whole test", "Anyone may stop at any time, children included."),
         ("The names of the children in the published report", "Their results have to be kept confidential.")],
        "A parent gives informed consent for a minor. The child, who is too young for that, is still asked to agree: this is informed assent."),
    one("who-approves-first", "easy", _R, "A team plans to study how strangers react to being cut off in a line. Who has to approve the plan before it begins?", "An institutional review board",
        [("The editor of a psychology journal", "A journal decides whether to publish a finished study."), ("The strangers who will stand in the line", "They will be asked to take part or told afterward. They do not review the plan."),
         ("Other researchers who hope to repeat it", "Replication comes after a study is done.")],
        "An institutional review board weighs the risks to the people taking part against what may be learned, and it can require changes. Research with animals is reviewed by a committee too."),
    one("actor-in-the-room", "medium", _R, "Participants are told that a study is about reading speed. In fact an actor pretends to faint, and the researchers watch who helps. The review board allows the deception. What must the researchers do at the end?",
        "Explain the true purpose and that the fainting was staged", [("Ask the participants to sign the consent form for the first time", "Consent comes before a study, not after it."), ("Tell each participant which of the others in the room failed to help", "That would break confidentiality."),
                                                                      ("Keep the deception secret so that nobody feels embarrassed", "Participants have a right to know that they were deceived, and why.")],
        "When a study uses deception, participants are debriefed: they are told what was really being studied, why they were deceived and what was not real. The actor is called a confederate."),
    one("stay-or-lose-it", "medium", _R, "A researcher tells participants, “If you leave before the end, you lose the $20 for the time you have already given.” Which right of the participants does this put under pressure?", "The right to withdraw at any time",
        [("The right to have their results kept private", "Nothing is said about who will see the results."), ("The right to be told the results of the study", "Being told the results is not what the warning affects."),
         ("The right to choose which group they will be in", "There is no such right. Groups are best formed by chance.")],
        "Participants must be free to stop without a penalty. Taking back money that they have earned pressures them to stay."),
    one("same-study-again", "easy", _R, "An experiment that was in all the papers found that people solve more puzzles in a tidy room. Three other laboratories follow the same steps with new participants, and none of them finds a difference. What should psychologists conclude?",
        "The first result may not be dependable", [("The three new results must be mistaken", "Three failures to find the effect count for more than one success."), ("The first researchers must have been dishonest", "A chance result can come from careful, honest work."),
                                                  ("A tidy room makes people solve fewer puzzles", "None of the studies found that.")],
        "Replication is how science checks itself. A result that others cannot repeat may have been due to chance or to something special about the first study."),
    one("i-knew-it", "easy", _R, "After an election, many voters say that they had been sure of the result all along. Before it, most of the same people had told a pollster that they had no idea. What does this show?", "Hindsight bias",
        [("Confirmation bias", "That is looking for evidence that supports what one already believes."), ("The framing effect", "That is a change of choice brought about by the wording."), ("The placebo effect", "That is improvement that comes from expecting a treatment to work.")],
        "Once people know how something turned out, it seems to have been predictable. Written predictions made beforehand are a good check on this bias."),
    one("ninety-percent-sure", "medium", _R, "Students answer 40 trivia questions and say how sure they are of each answer. On the questions they called “90% sure,” they are right 65% of the time. What does this show?", "Overconfidence",
        [("Hindsight bias", "That would be claiming, after hearing the answers, to have known them."), ("Low reliability", "Reliability is about getting similar results each time. The test was given once."), ("Self-efficacy", "That is a belief that one can carry out a task. The point here is that the belief does not match the results.")],
        "Their confidence, 90%, is far above their accuracy, 65%. People often overestimate how much they know, one reason why psychologists test ideas that seem obvious."),
    one("two-humps", "hard", _R, "Which description fits this distribution?", "Bimodal, with a mean near the middle, where few students are",
        [("Bimodal, with a mean near one of its two peaks", "The two peaks balance, so the mean falls between them."), ("Normal, with a mean near the middle, where most students are", "A normal curve has one peak, in the middle."), ("Positively skewed, with a mean above the median", "A skewed distribution has one long tail; this one is symmetrical.")],
        "There are two peaks, one at each side. The mean lies between them, at a number of hours that hardly anyone practices, so it is a poor summary here. Two peaks often mean that two different groups have been mixed.",
        source=F.stimulus(F.histogram("Hours of piano practice a week, students at one music camp", "Hours", "Students", [0, 2, 4, 6, 8, 10, 12, 14], [4, 14, 6, 2, 6, 14, 4]))),
    one("two-explanations-of-shyness", "medium", _R, "Marcus rarely speaks in class. Which explanation comes from the behavioral perspective?", "Classmates laughed at his answers, and speaking up became linked with shame",
        [("He tells himself that he will sound foolish, whatever he says to the rest of the class", "That explains it by his thoughts: the cognitive perspective."), ("He grew up in a community where the young are expected to listen quietly", "That explains it by social and cultural norms: the sociocultural perspective."),
         ("His nervous system reacts strongly to new people, as his mother's does", "That explains it by body and genes: the biological perspective.")],
        "Behaviorists explain what people do by what they have learned: associations between events, and the consequences of past behavior."),
    one("perspective-on-a-choice", "hard", _R, "A psychologist asks whether a taste for sweet and fatty food spread because it once helped people to survive. Which perspective is she using?", "Evolutionary",
        [("Humanistic", "That perspective looks at personal growth and a person's potential."), ("Psychodynamic", "That perspective looks at unconscious conflicts, often from childhood."), ("Cognitive", "That perspective looks at how people take in, store and use information.")],
        "The evolutionary perspective asks how natural selection may have favored a behavior because it helped survival or reproduction. When sugar and fat were hard to find, liking them was useful."),
]

# ==================================================================== Unit 1

_N, _B = "psy_neurons", "psy_brain"
HEREDITY = [
    study("twins-raised-apart", "medium", report_and_table(
        "Twins raised together and apart",
        "Researchers gave a test of sociability to four kinds of pairs and worked out how alike the two members of a pair were.",
        "How closely the scores of a pair are related", ["Pair", "Raised", "r"], [["Identical twins", "Together", ".50"], ["Identical twins", "Apart", ".42"], ["Fraternal twins", "Together", ".24"], ["Adopted siblings", "Together", ".05"]]),
        (_N, "Which row, taken alone, gives the best evidence that genes affect sociability?", "Identical twins raised apart",
         [("Identical twins raised together", "They share a home as well as genes, so either could make them alike."), ("Fraternal twins raised together", "They too share a home, and only about half of their genes."),
          ("Adopted siblings raised together", "They share a home and no more genes than strangers do. This row shows that the home adds little.")],
         "Identical twins raised apart have the same genes and different homes. If they are still alike (.42), a shared home cannot be the reason."),
        (_N, "What does the correlation of .50 for identical twins raised together show?", "Something besides genes and a shared home also matters",
         [("Half of the twins in the study had the same score", "A correlation is not a percentage of pairs."), ("Genes have no influence on how sociable a person is", "The other rows show that they do."),
          ("The shared home is the main reason why twins are alike", "Raised apart, identical twins are almost as alike, so the home adds little here.")],
         "These twins share all their genes and grew up in one home, yet they are far from identical in sociability. Friends, illness, teachers and chance are different for each of them."),
        (_N, "Why did the researchers not run an experiment to separate genes from home?", "Children cannot be placed in homes at random for research",
         [("Correlations always give a more certain answer about cause", "They give a less certain one."), ("A test of sociability cannot be used as a dependent variable", "It can. It is a score like any other."),
          ("Twins are too rare to be placed into two equal groups", "There are many twins. The obstacle is an ethical one.")],
         "To assign babies to families for a study would be wrong. Twin and adoption studies use differences that arise without the researchers.")),
    one("adopted-child-resembles", "medium", _N, "A study measures the reading habits of adopted children, their birth parents and their adoptive parents. Which result would point to an influence of environment?", "The children resemble their adoptive parents more than chance would predict",
        [("The children resemble their birth parents more than chance would predict", "The birth parents gave them genes but did not raise them, so this points to heredity."),
         ("The birth parents and the adoptive parents read about the same amount", "That compares two sets of adults. It says nothing about the children."), ("The children differ from both sets of parents by about the same amount", "Then neither the genes nor the home shows an influence.")],
        "Adoptive parents provide the home and birth parents the genes. A resemblance to the adoptive parents must come from living with them."),
    one("height-of-the-corn", "hard", _N, "A trait can be strongly influenced by genes and still change a great deal when surroundings change. Which finding shows this?", "Tall parents tend to have tall children, yet people today are taller than their great-grandparents",
        [("Identical twins grow to nearly the same height, whether they are raised together or in different homes", "That shows the influence of genes. It does not show a change with surroundings."),
         ("Children who are adopted grow up to speak the language of the family that has adopted them", "That is environment alone. Nobody inherits a particular language."), ("Fraternal twins differ in height about as much as any other brothers and sisters do", "Fraternal twins share as many genes as other siblings, so this shows genes at work.")],
        "Differences within a generation follow the genes of the parents. Better food and health can raise the height of a whole population within a few generations, without any change in genes. Nature and nurture work together."),
    one("fear-of-snakes", "easy", _N, "Many people learn to fear snakes faster than they learn to fear cars, though cars injure far more people today. How would an evolutionary psychologist explain this?", "Ancestors who quickly learned to avoid snakes were more likely to survive",
        [("People hear about snakes more often than about cars", "That explains the fear by what comes to mind easily. It does not mention natural selection."), ("Parents teach their children to fear snakes but not cars", "That explains the fear by learning from others, not by natural selection."),
         ("Each person who meets a snake passes the fear on to children", "What a person learns in life is not passed on through genes.")],
        "The evolutionary perspective explains a tendency by the advantage it gave in the past. Snakes were a danger for millions of years; cars have existed for a little over a century."),
    one("misuse-of-selection", "medium", _N, "In the early 1900s some governments and scientists claimed that society should be “improved” by keeping certain groups from having children. What is this called, and how do psychologists see it today?", "Eugenics, a use of evolutionary ideas to discriminate",
        [("Eugenics, a sound test of the theory of natural selection", "It tested nothing. It gave a scientific look to prejudice."), ("Natural selection, a process that people should help along", "Natural selection describes what happens in nature. It does not say what anyone ought to do."),
         ("A family study, a way to trace a trait through generations", "Family studies compare relatives. They do not decide who may have children.")],
        "Eugenics misused ideas about heredity to justify prejudice against people because of their race, disability or poverty. It ignored the part that environment plays, and it did great harm."),
    one("runs-in-the-family", "medium", _N, "A trait is found in 8% of the people in a country and in 30% of the brothers and sisters of people who have it. Why is this family study not enough to show that genes are the cause?", "Brothers and sisters also share a home, meals and schools",
        [("Brothers and sisters do not have any of their genes in common", "They share about half, on average."), ("A trait found in only 8% of people cannot be inherited", "Rare traits can be inherited too."), ("Thirty percent is too small a share to be different from 8%", "It is almost four times as large.")],
        "Families pass on both genes and surroundings. To separate the two, researchers compare identical with fraternal twins, or study adopted children."),
    one("music-lessons-and-genes", "easy", _N, "Lena's parents are both musicians. They gave her genes and also a house full of instruments. Lena now plays the violin well. What is the best description of the cause?", "Heredity and environment have worked together",
        [("Heredity alone, since both of her parents are musicians", "Her parents also provided lessons, instruments and an example."), ("Environment alone, since nobody is born able to play", "Nobody is born able to play, but people may be born with different gifts for it."),
         ("Neither one, since a skill has to come from hard work", "Practice is part of the environment, and the wish to practice may be partly inherited.")],
        "Nature and nurture are rarely apart. The people who pass on a child's genes usually shape the child's surroundings as well."),
]

NERVES = [
    one("hand-on-the-stove", "easy", _N, "Your hand touches a hot pan and pulls away before you feel the pain. What made the hand move?", "A reflex arc through the spinal cord",
        [("A decision made in the frontal lobe", "A decision takes longer. The hand moved before you knew of the pain."), ("A hormone released into the blood", "Hormones travel in the blood and act much more slowly."), ("A signal from one hemisphere to the other", "The movement did not wait for the brain at all.")],
        "A sensory neuron carries the message to the spinal cord, an interneuron passes it on and a motor neuron moves the muscle. A copy reaches the brain a moment later, and then it hurts."),
    one("order-of-the-reflex", "medium", _N, "In which order do the neurons of a simple reflex arc fire?", "Sensory neuron, interneuron, motor neuron",
        [("Motor neuron, interneuron, sensory neuron", "That is the reverse. The message begins at the skin."), ("Interneuron, sensory neuron, motor neuron", "The interneuron lies in the spinal cord, between the other two."), ("Sensory neuron, motor neuron, interneuron", "The motor neuron comes last, since it moves the muscle.")],
        "Sensory neurons carry information in, interneurons connect, and motor neurons carry commands out."),
    one("brain-and-cord", "easy", _N, "An accident damages Priya's spinal cord. Which part of the nervous system is injured?", "The central nervous system",
        [("The somatic nervous system", "That is the part of the peripheral system that serves voluntary movement."), ("The autonomic nervous system", "That is the part of the peripheral system that runs the heart, glands and digestion."), ("The peripheral nervous system", "That is made up of the nerves outside the brain and spinal cord.")],
        "The brain and the spinal cord make up the central nervous system. Everything else is peripheral."),
    study("nerve-disorders", "hard", scene(
        "Two patients",
        "Patient A's immune system has damaged the fatty covering of the axons in her brain and spinal cord. Patient B's immune system blocks the receptors for one neurotransmitter on his muscles. His eyelids droop, and his arms tire after a few movements. Both patients think as clearly as before."),
        (_N, "What happens to signals in Patient A's nervous system?", "They travel more slowly along the axons, or fail to arrive",
         [("They become stronger, because the covering held them back", "The covering speeds signals up. It does not weaken them."), ("They cross the synapse twice, because receptors are missing", "Nothing is wrong with her receptors."),
          ("They stop at the dendrites, which can no longer receive them", "The damage is to the covering of the axons.")],
         "Glial cells form the myelin that wraps axons and speeds the impulse. When it is lost, as in multiple sclerosis, signals slow down or are lost."),
        (_N, "Which neurotransmitter is most likely blocked in Patient B?", "Acetylcholine",
         [("Dopamine", "Dopamine works in the brain, in movement, learning and reward. It is not the messenger from nerve to muscle."), ("Serotonin", "Serotonin is linked to mood, sleep and appetite."), ("Endorphins", "Endorphins reduce pain.")],
         "Acetylcholine carries the command from a motor neuron to a muscle. In myasthenia gravis its receptors on the muscles are blocked or destroyed, so the muscles tire quickly.")),
    one("brake-of-the-brain", "medium", _N, "A drug for anxiety strengthens the effect of GABA. Why might it make a person feel calmer?", "GABA makes the receiving neurons less likely to fire",
        [("GABA makes the receiving neurons more likely to fire", "That would be an excitatory message, such as that of glutamate."), ("GABA carries pain signals from the body to the brain", "That is the work of substance P."), ("GABA is a hormone that brings on sleep in the evening", "That is melatonin, which travels in the blood.")],
        "GABA is the main inhibitory neurotransmitter: it quiets the cells that receive it. More effect of GABA means less activity."),
    one("learning-needs-it", "hard", _N, "Animals given a drug that blocks glutamate receptors in the hippocampus learn a maze poorly. Which fact explains this best?", "Glutamate is the main excitatory transmitter and takes part in forming memories",
        [("Glutamate is the main inhibitory transmitter and keeps the brain from overreacting", "That describes GABA."), ("Glutamate relieves pain, and animals that are in pain do not explore a maze", "Endorphins relieve pain."),
         ("Glutamate tells the brain that the stomach is full, so the animals went hungry", "Leptin gives the signal of fullness.")],
        "Glutamate makes the next neuron more likely to fire. Strong, repeated activity at such synapses is what makes the connections last, a process called long-term potentiation."),
    one("runners-pain", "medium", _N, "Halfway through a race a runner twists her ankle and hardly notices until the end. Which neurotransmitters most likely dulled the pain?", "Endorphins",
        [("Substance P", "Substance P does the opposite: it carries pain messages."), ("Acetylcholine", "It carries commands to muscles and has a part in memory. It does not dull pain."), ("Glutamate", "It is the main excitatory transmitter and does not relieve pain.")],
        "Endorphins are the body's own pain relievers. Opioid drugs act on the same receptors."),
    one("hunger-hormones", "medium", _N, "Before lunch, one hormone rises and makes Omar hungry. After months of eating well, his fat cells release more of another hormone, which tells the brain that there is energy enough. Which are the two, in that order?", "Ghrelin, then leptin",
        [("Leptin, then ghrelin", "The names are right and the order is not. Ghrelin makes the stomach growl."), ("Melatonin, then oxytocin", "Melatonin helps to set the time of sleep, and oxytocin is linked to bonding."), ("Adrenaline, then melatonin", "Adrenaline readies the body for action, and melatonin is linked to sleep.")],
        "Ghrelin, mostly from the stomach, raises hunger. Leptin, from fat cells, lowers it. Both act on the hypothalamus."),
    one("screens-at-night", "easy", _N, "Bright light late in the evening holds back a hormone that normally rises in the dark and makes people sleepy. Which hormone is it?", "Melatonin",
        [("Adrenaline", "Adrenaline makes the body ready for action."), ("Leptin", "Leptin signals that the body has enough energy stored."), ("Oxytocin", "Oxytocin is linked to trust and bonding.")],
        "Melatonin rises in the evening as light fades and helps to set the sleep/wake cycle."),
    one("newborn-and-parent", "easy", _N, "Levels of one hormone rise when a parent holds a newborn, and the hormone is linked to bonding. Which is it?", "Oxytocin",
        [("Ghrelin", "Ghrelin raises hunger."), ("Melatonin", "Melatonin is linked to sleep."), ("Adrenaline", "Adrenaline is released under stress or excitement.")],
        "Oxytocin is linked to bonding between parents and babies, and between partners. It is a hormone: it travels in the blood."),
    one("four-kinds-of-drug", "easy", _N, "After two glasses of wine, a man's speech is slurred and his reactions are slow. How is alcohol classified?", "As a depressant",
        [("As a stimulant", "Stimulants, such as caffeine, increase neural activity. He may feel livelier at first, but his brain is slowing down."), ("As an opioid", "Opioids, such as heroin, act mainly as pain relievers."), ("As a hallucinogen", "Hallucinogens distort perception or thinking.")],
        "Depressants reduce neural activity. Judgment goes early, which is why some people think that alcohol livens them up."),
    one("cocaine-and-dopamine", "hard", _N, "Cocaine keeps dopamine from being taken back into the neuron that released it. What is the effect at the synapse, and what kind of drug is it?", "More dopamine stays active; cocaine is a stimulant",
        [("Less dopamine stays active; cocaine is a depressant", "When reuptake is blocked, more of the transmitter is left in the gap."), ("More dopamine stays active; cocaine is an opioid", "The effect is right. Opioids are another class, which includes heroin."),
         ("Less dopamine stays active; cocaine is a stimulant", "The class is right. Blocking reuptake raises the amount of dopamine at work.")],
        "Cocaine is a reuptake inhibitor. The dopamine left in the synapse goes on acting on the receiving cell, and neural activity rises. That is what makes it a stimulant."),
    one("more-for-the-same", "medium", _N, "Jo used to feel wide awake after one cup of coffee. Now she needs three. On a day without any, she has a headache and is irritable. What do the two changes show, in order?", "Tolerance, then withdrawal",
        [("Withdrawal, then tolerance", "The terms are right and the order is not. Needing more comes first in the story."), ("Tolerance, then reuptake", "Reuptake happens at every synapse. It is not what a person feels when a drug is missing."), ("Addiction, then an antagonist", "An antagonist is a drug that blocks a transmitter. She has taken nothing on that day.")],
        "Tolerance is the need for more of a drug to get the same effect. Withdrawal is the set of unpleasant effects that follow when a person who is used to it goes without."),
    one("cells-that-support", "easy", _N, "Which cells hold neurons in place, insulate them and carry away their waste?", "Glial cells",
        [("Motor neurons", "They carry commands to the muscles."), ("Interneurons", "They connect other neurons in the brain and spinal cord."), ("Receptor cells", "They turn light, sound or touch into nerve signals.")],
        "Neurons do the signaling. Glial cells support them, and some of them form the insulation around axons."),
    one("stronger-touch", "hard", _N, "A light tap and a hard push each set off the same touch neuron. Each impulse has the same strength. How can the brain tell the two apart?", "The hard push makes the neuron fire more often",
        [("The hard push makes each impulse travel faster", "The speed depends on the axon, not on the stimulus."), ("The hard push makes each impulse last longer", "Every impulse of a neuron is alike in size and length."), ("The hard push lowers the resting potential for good", "The neuron goes back to the same resting potential after each impulse.")],
        "By the all-or-none principle an impulse is either full strength or absent. A strong stimulus shows itself in the number of impulses a second, and in how many neurons fire."),
]

BRAIN = [
    study("split-brain-spoon", "hard", scene(
        "One picture on each side",
        "To stop severe seizures, surgeons had cut the band of fibers that joins the two halves of a man's brain. In a later test he looks at a dot in the middle of a screen. A picture of a spoon flashes to the left of the dot and a picture of a key to the right, too fast for his eyes to move. His language is handled by the left half of his brain."),
        (_B, "What will he say that he saw?", "A key",
         [("A spoon", "The spoon was on the left, so it went to his right hemisphere, which cannot name it."), ("A spoon and a key", "For him the two halves cannot share what they saw."), ("Nothing at all", "The left hemisphere saw the key and is able to speak.")],
         "What appears to the right of the dot goes to the left hemisphere, where his language is. The left hemisphere saw the key, so he says “a key.”"),
        (_B, "He is asked to reach under a cloth with his left hand and pick out what he saw, without looking. What will he most likely pick?", "The spoon, because the right hemisphere guides the left hand",
         [("The key, because the left hemisphere guides the left hand", "Control is crossed: the left hemisphere guides the right hand."), ("The key, because the right hemisphere saw the key", "The right hemisphere saw what was on the left, the spoon."),
          ("The spoon, because the left hemisphere saw the spoon", "The object is right and the reason is not. The left hemisphere saw the key.")],
         "Each half of the brain controls the opposite side of the body and receives the opposite side of the view. The right hemisphere saw the spoon and moves the left hand, though it cannot say the word."),
        (_B, "Which structure had the surgeons cut?", "The corpus callosum",
         [("The brain stem", "The brain stem keeps breathing and heartbeat going. Cutting it would be fatal."), ("The hippocampus", "The hippocampus is needed to form new memories. It does not join the hemispheres."), ("The thalamus", "The thalamus passes sensory messages on to the cortex.")],
         "The corpus callosum is the band of fibers through which the two hemispheres share information.")),
    one("breathing-center", "easy", _B, "A swelling presses on the lowest part of a patient's brain stem. Which function is in the greatest danger?", "Breathing",
        [("Recognizing faces", "That depends on the cortex, mainly at the back and the underside of the brain."), ("Speaking in sentences", "That depends on language areas of the cortex, usually on the left."), ("Remembering new names", "That depends on the hippocampus.")],
        "The medulla, at the bottom of the brain stem, controls breathing and heart rate."),
    one("wakes-the-cortex", "medium", _B, "When a network of neurons in a cat's brain stem is stimulated, the sleeping cat wakes at once and looks around. Which system was it?", "The reticular activating system",
        [("The limbic system", "It deals mainly with emotion, memory and basic drives."), ("The motor cortex", "It moves particular muscles. It lies at the back of the frontal lobe, not in the brain stem."), ("The corpus callosum", "It joins the two hemispheres.")],
        "The reticular activating system runs through the brain stem and controls how alert we are."),
    one("relay-station", "easy", _B, "Messages from the eyes, ears, tongue and skin pass through one structure on their way to the cortex. Which is it?", "The thalamus",
        [("The cerebellum", "It coordinates movement and balance."), ("The pituitary gland", "It releases hormones into the blood."), ("The amygdala", "It is central to fear.")],
        "The thalamus works like a relay station for the senses. Smell is the exception: its messages do not go to the thalamus first."),
    one("map-of-touch", "medium", _B, "During brain surgery a patient is awake. When the surgeon stimulates one spot, she says, “Something is touching my left hand.” Where is the spot?", "In the somatosensory cortex of the right parietal lobe",
        [("In the somatosensory cortex of the left parietal lobe", "The area is right and the side is not. Each half of the brain receives touch from the opposite side."), ("In the motor cortex of the right frontal lobe", "Stimulating the motor cortex would make the hand move."),
         ("In the visual cortex of the right occipital lobe", "Stimulating the visual cortex would make her see something.")],
        "The somatosensory cortex, at the front of the parietal lobes, processes touch, and its messages are crossed: the right side serves the left hand."),
    one("sounds-and-words", "easy", _B, "Which lobes, at the sides of the brain, process what we hear?", "The temporal lobes",
        [("The occipital lobes", "They are at the back and process vision."), ("The parietal lobes", "They are near the top at the back and process touch."), ("The frontal lobes", "They are behind the forehead and deal with planning, judgment and movement.")],
        "The temporal lobes lie near the ears and handle sound. The area for understanding speech, usually on the left, is there as well."),
    study("stroke-and-recovery", "medium", scene(
        "After the stroke",
        "Mrs. Osei, 58, had a stroke in the left frontal lobe. She understood every question but answered in single, effortful words, and her right hand was weak. With daily practice, her speech and her hand improved over eight months. Scans showed that areas next to the damaged tissue had become active when she spoke."),
        (_B, "Which of her difficulties shows that each half of the brain controls the opposite side of the body?", "Her right hand was weak",
         [("She answered in single words", "That shows damage to an area for producing speech."), ("She understood every question", "That shows that the area for understanding speech was spared."), ("Her speech improved slowly", "That shows recovery, not crossed control.")],
         "The damage was on the left and the weakness on the right. The motor cortex of each hemisphere moves the opposite side of the body."),
        (_B, "What do the scans after eight months show?", "Plasticity: other areas took over some of the lost work",
         [("Lateralization: the right half of the brain does nothing", "Lateralization means that the halves specialize, not that one is idle."), ("Transduction: energy was turned into nerve signals", "That happens in the sense organs."),
          ("Adaptation: she no longer noticed the damage", "She improved. She did not just stop noticing.")],
         "Brain plasticity is the brain's ability to form new connections and to let one area do the work of another. It is greatest in childhood, but it lasts all through life."),
        (_B, "Why can one patient like Mrs. Osei not show that practice brings back speech?", "She might have recovered as much without the practice",
         [("A single patient cannot be given a brain scan twice", "She was scanned more than once."), ("Scans cannot show which areas of the brain are active", "Some scans do just that."), ("Speech is not a behavior that can be measured or counted", "Words a minute, for example, can be counted.")],
         "Many patients improve in the months after a stroke, whatever they do. A case study has no comparison group, so it cannot separate the effect of practice from the effect of time.")),
    one("when-or-where", "medium", _B, "A researcher wants to know exactly when the brain reacts to a sound, to the thousandth of a second. Which method suits the question best?", "An EEG, which records electrical activity at the scalp",
        [("An fMRI, which follows changes in blood flow", "It shows well where activity is, but blood flow changes over seconds."), ("Lesioning, which destroys a small area", "It shows what an area is needed for. It would never be done for this purpose in a healthy person."),
         ("A case study, which describes one patient in depth", "A description cannot time a reaction to the thousandth of a second.")],
        "An EEG follows the brain's electrical activity from moment to moment but is vague about place. An fMRI is the reverse: good at where, slow at when."),
    one("reward-center", "medium", _B, "A rat presses a lever hundreds of times an hour when each press sends a weak current to one area of its brain. What does the area most likely belong to?", "The brain's reward center",
        [("The brain's language areas", "Rats have no speech areas, and the rat is not learning words."), ("The visual cortex", "Sparks of light would soon lose their charm. The rat goes on for hours."), ("The medulla", "The medulla controls breathing and heart rate.")],
        "Some areas of the brain, with much dopamine, produce pleasure and wanting. Food, praise and addictive drugs act on them as well."),
    one("face-of-emotion", "hard", _B, "After an illness, S. can describe a snake and say why it is dangerous, but she shows no fear when one is near. Her memory, sight and balance are normal. Which structure is most likely damaged?", "The amygdala",
        [("The hippocampus", "Then she would have trouble forming new memories."), ("The cerebellum", "Then her balance and her movements would suffer."), ("The occipital lobe", "Then her sight would suffer.")],
        "What is lost is fear itself. Knowledge about danger, memory, sight and balance are spared. The amygdala is central to fear."),
]

SLEEP = [
    study("shift-workers", "medium", report_and_table(
        "Sleep on the night shift",
        "A hospital compared two groups of nurses who had agreed to take part. Group 1 worked the same night shift every week and kept one bedtime. Group 2 changed between day and night shifts each week. Nobody was assigned to a schedule for the study. After two months each nurse did a 10-minute reaction test at the start of a shift.",
        "Average results", ["Group", "Sleep (h)", "Lapses"], [["1: steady", "6.9", "4"], ["2: changing", "5.6", "9"]]),
        (_B, "Why would a changing shift make it hard to sleep, even with enough hours in bed?", "The body's daily rhythm keeps to its old time",
         [("The body needs no sleep after a night at work", "Lost sleep has to be made up, and the need grows."), ("Hospital work uses up the brain's supply of REM", "REM is a stage of sleep, not something that is stored."), ("Night work turns REM sleep into NREM sleep", "Both groups pass through all the stages.")],
         "The sleep/wake cycle is a circadian rhythm of about 24 hours. When a shift changes, the clock lags behind, much as in jet lag, so a person tries to sleep when the body is set to be awake."),
        (_B, "“Lapses” are moments when a nurse did not react to a light within half a second. What do they measure?", "The effect of lost sleep on attention while awake",
         [("The number of times that a nurse woke in the night", "The test was done at the start of a shift, awake."), ("The number of dreams that a nurse could remember", "Nobody was asked about dreams."), ("The depth of the sleep that a nurse had at home", "Depth of sleep is measured with an EEG.")],
         "Too little sleep slows reactions and lets attention slip, often without the person noticing."),
        (_B, "Why can the hospital not conclude that changing shifts caused the lapses?", "The nurses in the two groups may have differed in other ways",
         [("The two groups did different tests of their reactions", "Both did the same 10-minute test."), ("The nurses did not agree to take part in the comparison", "They did agree."), ("A difference of five lapses is too small to be counted", "It was counted. The trouble is what it can be put down to.")],
         "Schedules were not assigned by chance. Nurses with small children, or with less experience, may have ended up on changing shifts, and that could affect sleep too.")),
    one("falling-sensation", "easy", _B, "Just as he drifts off, Theo feels as if he were falling and jerks awake. In which stage does this happen?", "NREM stage 1",
        [("NREM stage 3", "That is deep sleep, which comes later."), ("REM sleep", "The first REM period comes after an hour or more of sleep."), ("Full wakefulness", "He was already drifting off.")],
        "Hypnagogic sensations, such as falling, floating or flashes of light, come in the first light stage of sleep."),
    one("paradoxical-sleep", "medium", _B, "Why is REM sleep called paradoxical?", "The brain is almost as active as in waking, while the body hardly moves",
        [("The brain is almost at rest, while the arms and legs move freely", "It is the other way round."), ("The sleeper can be woken easily, while the brain waves are very slow", "Slow waves belong to NREM stage 3, and there people are hard to wake."),
         ("The sleeper has no dreams, while the eyes move behind closed lids", "Most vivid dreams come in REM sleep.")],
        "In REM the EEG looks much like that of a waking person, yet the muscles are at their most relaxed. That is the paradox."),
    one("after-a-week-without-rem", "medium", _B, "For several nights, volunteers are woken each time REM sleep begins. What will most likely happen on their first undisturbed night?", "They will spend more time than usual in REM sleep",
        [("They will have no REM sleep for the rest of the week", "The need for REM grows when it is cut short."), ("They will stay in NREM stage 1 for most of the night", "Stage 1 is a short passage into deeper sleep."), ("They will need fewer hours of sleep than they usually do", "They have lost sleep, so they will need as much or more.")],
        "This is REM rebound. The brain seems to make up for the REM sleep it has missed, a sign that this stage does something useful."),
    one("theories-of-dreams", "hard", _B, "“During REM sleep the brain stem sends out random signals. The cortex, doing what it always does, weaves them into a story.” Which theory is this?", "Activation-synthesis",
        [("Consolidation theory", "That theory ties dreams to the sorting and storing of memories."), ("Restoration theory", "That is a theory of why we sleep: to recover what the day has used up."), ("The opponent-process theory", "That is a theory of color vision.")],
        "Activation is the random activity from below. Synthesis is the cortex's attempt to make sense of it. On this view a dream has no hidden message."),
    study("sleep-clinic", "medium", scene(
        "At the sleep clinic",
        "Patient 1 snores, stops breathing many times an hour and is tired all day. Patient 2 falls asleep suddenly in the middle of a conversation and goes straight into REM sleep. Patient 3 shouts and kicks while he dreams, and once knocked over a lamp. Patient 4 is a boy who walks around the house in the first hours of the night and remembers nothing."),
        (_B, "What is the most likely condition of Patient 2?", "Narcolepsy",
         [("Insomnia", "That is trouble falling asleep or staying asleep. Patient 2 cannot stay awake."), ("Sleep apnea", "That fits Patient 1, whose breathing stops."), ("Somnambulism", "That is sleepwalking, which fits Patient 4.")],
         "Narcolepsy brings sudden attacks of sleep in the daytime, often straight into REM."),
        (_B, "What has gone wrong in Patient 3?", "The usual stillness of the muscles in REM sleep is missing",
         [("The dreams have moved from REM into deep NREM sleep", "He acts out his dreams, which come in REM."), ("The airway closes, and he fights to get his breath back", "That would be sleep apnea, as in Patient 1."), ("The daily rhythm has shifted to a different time zone", "That would be jet lag. It does not make people kick.")],
         "In REM sleep the muscles are normally almost paralyzed. In REM sleep behavior disorder they are not, so the sleeper acts out the dream."),
        (_B, "Why does Patient 1 feel tired, although he spends nine hours in bed?", "He wakes briefly, over and over, to start breathing again",
         [("He spends all nine hours in the deepest stage of sleep", "He hardly reaches it, because his sleep is broken so often."), ("He sleeps longer than the body can make use of in a night", "Nine hours is not too much. The trouble is the quality."), ("He has too much REM sleep at the start of each night", "That fits narcolepsy better than apnea.")],
         "In sleep apnea breathing stops, the oxygen level falls and the sleeper wakes for a moment, often without knowing it. The night is broken into pieces.")),
    one("sleep-and-the-piano", "hard", _B, "Two groups learn a finger pattern. One group is tested 12 hours later after a day awake, the other 12 hours later after a night's sleep. The second group is faster. Which theory of sleep does this support, and what must be checked?", "Memory consolidation; whether time of day alone explains it",
        [("Restoration; whether the groups had learned the same pattern", "The result is about memory for a skill, not about recovery, and both groups learned the same pattern."), ("Memory consolidation; whether the sleepers dreamed about it", "The theory does not need a dream about the task."),
         ("Activation-synthesis; whether time of day alone explains it", "Activation-synthesis is a theory of dreams, not of memory.")],
        "The result is what consolidation predicts: sleep strengthens new memories. But one group was tested in the evening and the other in the morning, a confounding variable that a further group could rule out."),
    one("cannot-sleep", "easy", _B, "For three months Ana has lain awake for hours most nights, and she is worn out at work. Which disorder fits?", "Insomnia",
        [("Narcolepsy", "That is a sudden, unwanted falling asleep during the day."), ("Sleep apnea", "There the person falls asleep, but breathing stops again and again."), ("REM sleep behavior disorder", "There the person acts out dreams.")],
        "Insomnia is lasting trouble with falling asleep or staying asleep. A regular bedtime is one of the first things advised."),
]

SENSES = [
    study("color-and-afterimage", "medium", scene(
        "Thirty seconds of green",
        "Students stare at a green square for 30 seconds and then look at a white wall. Nearly all report a reddish square floating there. One student, Dev, has no working “green” cones. He mixes up certain reds and greens on a chart of colored dots, but reads the street signs outside without trouble."),
        (_B, "Which theory best explains the reddish square on the white wall?", "The opponent-process theory",
         [("The trichromatic theory", "It explains how three kinds of cone take in color. It does not explain why red follows green."), ("Place theory", "That is a theory of how we hear pitch."), ("Gate control theory", "That is a theory of pain.")],
         "Certain cells handle colors in pairs: red against green, blue against yellow, black against white. After the green side has been working for a while, the balance tips the other way, and white light looks reddish."),
        (_B, "Which theory best explains Dev's difficulty?", "The trichromatic theory, because one of three kinds of cone does not work",
         [("The trichromatic theory, because he sees only in black and white", "He sees color. He confuses some reds and greens."), ("Frequency theory, because some colors have too short a wavelength", "Frequency theory is about hearing."),
          ("Volley theory, because the cones have to take turns in firing", "Volley theory is about hearing high tones.")],
         "Color vision starts with three kinds of cone, most sensitive to short, medium and long wavelengths. With one kind missing, some colors look alike. This is dichromatism.")),
    one("stars-at-night", "medium", _B, "A faint star disappears when you look straight at it and comes back when you look a little to one side. Why?", "Rods, which work in dim light, lie away from the center of the retina",
        [("Cones, which work in dim light, lie away from the center of the retina", "Cones need bright light, and they crowd together at the center."), ("The star falls on the blind spot whenever you look straight at it", "The blind spot is off to one side, not at the center."),
         ("The lens cannot focus on objects that are as far away as the stars", "Then the star would be blurred wherever you looked.")],
        "The fovea, at the center, is packed with cones for color and detail. Rods, in the surrounding area, respond to faint light. Looking to one side puts the star's light on the rods."),
    one("hole-in-the-picture", "easy", _B, "Each eye has a spot with no receptors, where the nerve leaves the eye. Why do we not see a hole there?", "The brain fills in the missing part from what lies around it",
        [("The spot is covered by rods when the light is bright enough", "There are no receptors at that spot, in any light."), ("The lens bends all of the light away from the spot", "Light does fall there. It is simply not picked up."), ("The nerve itself responds to light and color", "The nerve carries signals. It does not detect light.")],
        "The blind spot shows that seeing is not like taking a photograph. The brain builds a complete picture out of incomplete images."),
    one("reading-glasses", "easy", _B, "To bring a near object into focus, the lens of the eye changes its shape. What is this called?", "Accommodation",
        [("Adaptation", "That is a change in sensitivity, as when the eyes get used to the dark."), ("Convergence", "That is the turning of both eyes toward a near object."), ("Transduction", "That is the change of light into nerve signals, in the retina.")],
        "The lens grows rounder for near objects and flatter for far ones. When the image does not land on the retina, a person is nearsighted or farsighted."),
    one("which-ear-first", "medium", _B, "With his eyes closed, Sam points to a snapping sound on his left. How did he know where it was?", "The sound reached his left ear slightly sooner and louder",
        [("The sound had a higher pitch in the left ear than in the right", "The pitch is the same in both ears."), ("The left ear is always more sensitive than the right ear", "A sound on the other side would be found just as easily."), ("The nerve from the left ear is shorter than that from the right", "The clue is in the sound, not in the length of a nerve.")],
        "Sound localization compares the two ears. A sound straight ahead or straight behind reaches both at the same moment, and then it is much harder to place."),
    study("two-kinds-of-hearing-loss", "hard", report_and_table(
        "At the hearing test",
        "Tones were played through headphones, which send sound through the ear canal and the small bones of the middle ear, and then through a small device on the skull, which shakes the inner ear directly.",
        "Faintest tone heard (lower is better)", ["Patient", "Headphones", "Skull"], [["Lee", "50 dB", "5 dB"], ["Mia", "50 dB", "50 dB"], ["No loss", "10 dB", "5 dB"]]),
        (_B, "What kind of hearing loss does Lee have?", "Conduction deafness, because his inner ear works well",
         [("Conduction deafness, because his inner ear is damaged", "On the skull device he hears as well as anyone, so the inner ear is healthy."), ("Sensorineural deafness, because his inner ear works well", "In sensorineural deafness the inner ear or its nerve is the part that is damaged."),
          ("Sensorineural deafness, because his inner ear is damaged", "On the skull device he hears as well as anyone.")],
         "Lee hears well when the sound goes straight to the inner ear. The trouble must be on the way there, in the ear canal, the eardrum or the small bones: conduction deafness."),
        (_B, "Mia worked for years beside loud machines. What has most likely been damaged?", "The hair cells of her inner ear",
         [("The small bones of her middle ear", "Then the skull device would help her, and it does not."), ("The outer part of her ear, which collects sound", "The skull device goes around the outer ear, so she would hear well with it."), ("The semicircular canals of her inner ear", "They serve balance, not hearing.")],
         "Loud noise destroys hair cells, which turn vibration into nerve signals, and they do not grow back. This is sensorineural deafness, so making the sound go around the outer and middle ear does not help.")),
    one("place-on-the-membrane", "hard", _B, "Hair cells near one end of the cochlea respond most to high tones, and cells near the other end to low tones. Which theory of pitch does this support, and which tones does the theory explain best?", "Place theory; it explains high tones best",
        [("Frequency theory; it explains high tones best", "Frequency theory says that the nerve fires as often as the tone vibrates. A neuron cannot fire that fast for high tones."), ("Place theory; it explains low tones best", "Low tones move a wide stretch of the membrane, so place is a poor guide to them."),
         ("Volley theory; it explains low tones best", "Volley theory has groups of neurons taking turns to keep up with faster tones.")],
        "In place theory the pitch depends on where along the cochlea the vibration is strongest. For low tones the rate of firing (frequency theory) is a better guide, and for tones in between neurons fire in turns (volley theory)."),
    one("cold-and-tasteless", "easy", _B, "With a blocked nose, Rosa finds that an apple and a raw potato taste almost alike. Why?", "Most of what we call taste depends on smell",
        [("A cold damages the taste receptors on the tongue", "They still work: she can tell sweet from salty."), ("Smell reaches the brain only through the taste buds", "The two senses have receptors of their own."), ("The tongue feels textures only when the nose is clear", "Touch on the tongue does not depend on the nose.")],
        "The tongue gives a few basic tastes: sweet, sour, salty, bitter, umami and fat (oleogustus). Smell supplies the rest. This is sensory interaction."),
    one("too-bitter-for-her", "medium", _B, "Broccoli that tastes mild to most people is so bitter to Ines that she cannot eat it. She has far more taste receptors on her tongue than most. What is she called?", "A supertaster",
        [("A medium taster", "Medium tasters have an average number of receptors."), ("A nontaster", "Nontasters have few receptors and find such foods mild."), ("A person with synesthesia", "That is having one sense set off another, such as seeing colors when hearing music.")],
        "People differ in the number of taste receptors. Supertasters have the most and are the most sensitive, above all to bitter tastes."),
    one("smell-takes-a-shortcut", "medium", _B, "What sets smell apart from the other senses?", "Its messages do not go through the thalamus first",
        [("Its messages do not have to be turned into nerve signals", "Every sense needs transduction."), ("Its messages reach the brain only while a person is awake", "Wakefulness is not what sets it apart."), ("Its messages are handled by the spinal cord and not the brain", "Smell is processed in the brain, like the other senses.")],
        "Sight, hearing, touch and taste pass through the thalamus on the way to the cortex. Smell goes to other areas first."),
    one("numbers-in-color", "easy", _B, "Every time Kofi hears the word “Tuesday,” he sees a flash of green. What is this called?", "Synesthesia",
        [("Sensory adaptation", "That is ceasing to notice something that does not change."), ("Prosopagnosia", "That is being unable to recognize faces."), ("Transduction", "That is the change of energy into nerve signals, and it happens to everyone.")],
        "In synesthesia one sense, or an idea, sets off an experience in another. It is a difference in perception, not an illness."),
    one("knows-the-voice", "medium", _B, "Since an injury at the back of her brain, Mrs. Lund cannot tell who is standing in front of her until the person speaks. She can describe the nose, the eyes and the hair. What does she have?", "Prosopagnosia",
        [("Blindsight", "There people respond to things they say they cannot see. She sees the features clearly."), ("Dichromatism", "That is a color vision deficiency."), ("Conduction deafness", "She hears well enough to know people by their voices.")],
        "Prosopagnosia is face blindness. The eyes work and the parts of a face are seen, but the brain does not put them together as a known person."),
    one("sees-without-seeing", "hard", _B, "After damage to his visual cortex, a man says that he sees nothing in the left half of his view. Asked to guess, he points to a light there correctly nearly every time. What does this suggest?", "Some visual information is processed without awareness",
        [("His eyes no longer turn light into nerve signals", "Then he could not point to the light at all."), ("He sees the light well and is hiding it from the doctors", "He has no reason to, and the pattern is known from other patients."), ("His visual cortex is working and his memory is failing", "It is the visual cortex that is damaged.")],
        "This is blindsight. Signals from the eyes reach other parts of the brain as well as the visual cortex, and these can guide a movement although the person is not aware of seeing."),
    one("rub-the-elbow", "medium", _B, "You bang your elbow and rub it, and it hurts less. How does gate control theory explain this?", "Signals of touch close a “gate” in the spinal cord to signals of pain",
        [("Rubbing uses up the substance that carries signals of pain", "The theory is about signals being blocked, not about a supply that runs out."), ("Rubbing damages the nerve endings that detect the pain", "Then the elbow would stay numb."), ("Signals of pain travel faster than signals of touch and fade first", "Signals of touch travel faster. The theory says that they block some of the pain.")],
        "On this theory the spinal cord has a gate that lets pain messages through or holds them back. Touch can close it, and so can messages from the brain, which is why attention and mood change how much something hurts."),
    one("the-missing-hand", "easy", _B, "Months after losing a hand, a man feels it itching. What does this show about sensation?", "The brain can produce a sensation without a signal from that body part",
        [("The skin of the missing hand goes on sending signals", "There is no skin there to send them."), ("The nerves in the arm have grown a new set of fingers", "Nerves do not do this."), ("The man imagines it because he has forgotten the loss", "He knows that the hand is gone. The feeling is real to him.")],
        "Phantom limb sensation shows that feeling happens in the brain. The area that served the hand is still there and can still be active."),
    study("lights-out-on-the-ferry", "medium", scene(
        "Lights out on the ferry",
        "A band is playing on a night ferry when all the lights fail. The drummer goes on and hits every drum in complete darkness. A minute later the ferry swings around in a wide curve. Nobody can see anything outside, but everyone feels it turn."),
        (_B, "Which sense lets the drummer hit every drum in the dark?", "Kinesthesis",
         [("The vestibular sense", "That is the sense of balance and of movements of the head."), ("Sensory adaptation", "That is a loss of sensitivity to something that does not change."), ("Accommodation", "That is the focusing of the lens, and there is nothing to see.")],
         "Kinesthesis is the sense of the position and movement of the parts of one's body. It lets us move without looking."),
        (_B, "With which part of the body do the passengers detect the turn?", "The semicircular canals of the inner ear",
         [("The cochlea of the inner ear", "The cochlea serves hearing."), ("The receptors in the joints and muscles", "They serve kinesthesis. A passenger who sits quite still feels the turn too."), ("The rods at the edge of the retina", "In complete darkness they have nothing to respond to.")],
         "Fluid in the semicircular canals moves when the head turns. This is the vestibular sense, which keeps our balance.")),
    one("hot-from-warm-and-cold", "hard", _B, "Warm and cool pipes are twisted together. Neither is hot, but a person who grips both at once feels something burning hot. What does this show?", "“Hot” is felt when receptors for warm and for cold respond together",
        [("“Hot” is felt when the receptors for pain have stopped working", "Pain receptors take part in burning heat. They do not cause it by failing."), ("The skin has one kind of receptor that measures every temperature", "The skin has separate receptors for warm and for cold."),
         ("The brain cannot tell a warm pipe from a cool one by touch", "Gripped one at a time, they are easy to tell apart.")],
        "The skin has receptors for warm and receptors for cold, but the feeling of heat comes from both at once. A sensation is something the brain puts together."),
]

SETS = {"appsych": RESEARCH + HEREDITY + NERVES + BRAIN + SLEEP + SENSES}

SCREENS = {
    "psy_research": [
        ("Ethics, bias and what the numbers say", "Before a study starts, a review board has to approve it. Afterward, two different numbers describe the result: one says whether chance could explain it, the other how big it is.",
         ["Before: informed consent, or a parent's consent and the child's assent. During: the right to stop. After: debriefing if there was deception.",
          "Statistically significant (often p < .05): not likely to be chance. Effect size: about 0.2 small, 0.3 to 0.7 medium, 0.8 and up large.",
          "Standard deviation: the typical distance of a score from the mean. Two peaks: bimodal.", "Extreme scores tend to be less extreme the next time: regression toward the mean.",
          "People may answer to look good (social desirability), and a scorer may see what is expected (experimenter bias)."]),
        ("Kinds of study without an experiment", "Not every question can be tested by changing something. Each other method has one thing it is good for and one thing it cannot show.",
         ["Correlation: is there a link? It cannot tell which causes which (directionality) or rule out a third variable.", "Case study: one person in depth. It may not hold for others.", "Naturalistic observation: what people really do, but not why.",
          "Meta-analysis: many studies combined into one result.", "A useful hypothesis is falsifiable: some result could prove it wrong."]),
    ],
    "psy_neurons": [
        ("Nature, nurture and how to tell them apart", "Heredity is what we inherit; environment is everything we experience, from meals to schools. They work together, so researchers look for cases where the two come apart.",
         ["Twin studies: identical twins share all their genes, fraternal twins about half.", "Adoption studies: birth parents gave the genes, adoptive parents the home.", "Family studies show that a trait runs in families, but families share both.",
          "Evolutionary psychology asks how a tendency helped our ancestors to survive. Eugenics misused such ideas to discriminate."]),
        ("Messengers and drugs", "Neurotransmitters cross a synapse; hormones travel in the blood. Excitatory messages make the next neuron more likely to fire, inhibitory ones less likely.",
         ["Glutamate: main excitatory. GABA: main inhibitory. Acetylcholine: muscles and memory. Dopamine: reward and movement. Serotonin: mood and sleep.", "Endorphins ease pain; substance P carries it. Norepinephrine: alertness.",
          "Hormones: ghrelin (hungry), leptin (full), melatonin (sleep), oxytocin (bonding), adrenaline (action).", "Stimulants speed neural activity up, depressants slow it down, opioids relieve pain, hallucinogens distort perception.",
          "Reflex arc: sensory neuron, interneuron in the spinal cord, motor neuron."]),
    ],
    "psy_brain": [
        ("Stages of sleep and what disturbs them", "A night runs through cycles of NREM stages 1 to 3 and REM. Deep stage 3 comes mostly early; REM periods grow longer toward morning.",
         ["Stage 1: light sleep, with hypnagogic sensations such as falling.", "REM: vivid dreams, an active brain and a still body. Miss it, and you get more the next night (REM rebound).",
          "Dreams: random signals made into a story (activation-synthesis), or memories being sorted (consolidation).", "Why sleep? To store memories and to restore the body.",
          "Insomnia: cannot sleep. Narcolepsy: sudden sleep. Apnea: breathing stops. Sleepwalking: somnambulism. Acting out dreams: REM sleep behavior disorder."]),
        ("The senses at a glance", "Each sense turns one kind of energy into nerve signals.",
         ["Eye: rods for dim light at the edges, cones for color and detail at the center. Three kinds of cone (trichromatic), then pairs of opposite colors (opponent-process).",
          "Ear: place theory for high tones, frequency theory for low ones, volley theory in between. Blocked path: conduction deafness. Damaged hair cells or nerve: sensorineural.",
          "Smell does not pass through the thalamus first, and it supplies most of a food's flavor.", "Balance: vestibular sense. Position of the limbs: kinesthesis. Pain can be gated in the spinal cord."]),
    ],
}
