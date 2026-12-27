"""AP English Language and Composition.

Two kinds of topic, as on the exam's multiple-choice section, and a warm-up:

* reading questions on nonfiction passages (lang_reading, about 250 words);
* revision questions on student drafts (lang_writing, about 110 words);
* the terms of the subject (rhetorical situation and appeals, reasoning and
  fallacies, style and devices), built by concept_gen like the other concept
  courses. The exam asks no such questions, so their titles say "Term warm-up".

Reading and writing questions are written by hand, one function per question,
so a lesson serves them in order, grouped by passage, and never repeats one.
The passages and drafts of the exam's length (lang_reading2, lang_writing2) are
practice sets built whole by lang_sets; the practice test is dealt from them.
"""
from __future__ import annotations

from .ap_core import table_of, text
from .concept_gen import topic
from .lang_reading import READ
from .lang_writing import WRITE
from .lang_writing2 import SHORT_AUD
from .teaching_ap import card

OVERLAPS = {
    "lang_appeals": ("counterargument ~ concession, refutation; concession ~ refutation; exigence ~ context; "
                     "purpose ~ thesis"),
    "lang_fallacies": ("inductive reasoning ~ hasty generalization; ad hominem ~ red herring; "
                       "straw man ~ slippery slope"),
    "lang_devices": ("anaphora ~ parallelism, periodic sentence; parallelism ~ periodic sentence, antithesis; "
                     "antithesis ~ juxtaposition; understatement ~ verbal irony; metaphor ~ allusion, imagery, hyperbole"),
}


def _t(skill, title, intro, block):
    return topic(skill, title, intro, block, prefix="lg_" + skill.split("_", 1)[1][:6], tags=["english_language"],
                 overlap=OVERLAPS.get(skill, ""))


# The exam puts every multiple-choice question on a passage or a draft; it does not test these names by themselves.
WARM_UP = ("This is a warm-up. On the exam every multiple-choice question is about a passage or a draft, and none asks "
           "for a definition. These words help you say what you see there. ")

TOPICS = [
    _t("lang_appeals", "Term warm-up: Situation & Appeals",
       WARM_UP + "Every piece of nonfiction is written by someone, for someone, for a reason. Naming those three things, and the "
       "means the writer uses to persuade, is the first step in reading rhetorically.", """
exigence | the problem, event or need that prompts a writer to speak or write | A mayor gives a speech the morning after a bridge collapses. | A student writes to the school paper the week the library announces shorter hours. | situation
audience | the people a writer or speaker is trying to reach | A doctor explains a new treatment one way to colleagues and another way to patients. | A candidate chooses farming examples when speaking in a rural county. | situation
purpose | what a writer or speaker wants the audience to think, feel or do | A flyer ends by asking residents to attend Tuesday's zoning meeting. | A fundraising letter is written so that readers will send a donation. | situation
context | the time, place and circumstances in which a text is created and received | A speech on thrift is heard differently during a depression than during a boom. | A reader must know that a letter was written from a jail cell to grasp its force. | situation
ethos | an appeal based on the credibility or character of the speaker | A writer on hospital safety begins by noting her twenty years as a nurse. | A speaker on bridge repair mentions the forty bridges he has inspected. | appeals
pathos | an appeal to the emotions of the audience | A charity letter opens with the story of one hungry child. | A speaker reads a soldier's last letter home to stir the crowd's grief. | appeals
logos | an appeal to reasoning and evidence | An editorial cites three years of accident data to argue for a stop sign. | A writer walks step by step from a premise to its conclusion. | appeals
concession | an acknowledgment that an opposing point has merit | A writer in favor of a tax admits that it will burden small shops. | "My opponent is right that the plan is costly," a speaker says. | argument
refutation | an argument showing that an opposing point is wrong or weak | A writer shows that the study critics rely on counted only twelve people. | A speaker answers the charge that a program failed by producing its results. | argument
counterargument | a view opposed to the writer's own, which the writer raises in order to address it | An essay for year-round school pauses to state what critics say about summer jobs. | "Some will object that the ban limits freedom," a writer notes midway through. | argument
qualifier | a word or phrase that limits how far a claim extends | A writer changes "homework hurts students" to "homework often hurts younger students." | A claim reads "in most cases" where an earlier draft said "always." | argument
thesis | the main claim that a whole argument is written to support | An essay's first paragraph ends: "The city should replace its buses with a light-rail line." | Every paragraph of an editorial leads back to one sentence: the curfew should be repealed. | argument
"""),
    _t("lang_fallacies", "Term warm-up: Reasoning & Fallacies",
       WARM_UP + "An argument moves from evidence to a conclusion. Sound reasoning makes that move in a way a careful reader can "
       "check; a fallacy makes it in a way that only looks convincing.", """
inductive reasoning | reasoning from specific cases to a general conclusion | After a month in which the 8:05 bus is late most mornings, a rider concludes that the route is unreliable. | A biologist examines hundreds of samples from a lake before saying what lives in it. | sound
deductive reasoning | reasoning from a general principle to a conclusion about a specific case | All club members pay dues; Ana is a member; so Ana pays dues. | A writer starts from "every citizen may vote" and concludes that one particular citizen may. | sound
analogy | a comparison arguing that what is true of one thing is true of another like it | A writer argues that a city budget is like a household's: neither can borrow forever. | A speaker says that running a town without a plan is like sailing without a chart. | sound
hasty generalization | a conclusion drawn from too few or unrepresentative cases | A visitor meets two rude waiters and declares the whole city unfriendly. | A writer asks three friends and reports what "students think." | faulty
ad hominem | an attack on the person making an argument instead of on the argument itself | A speaker dismisses a budget proposal because its author was once fired. | "Why listen to her on traffic? She can't even park," a columnist writes. | relevance
straw man | a distorted, weaker version of an opponent's position, set up to be knocked down | A senator who wants a smaller army is said to want the nation left defenseless. | A parent who asks for less homework is accused of wanting no standards at all. | relevance
false dilemma | a presentation of only two choices when more exist | "Either we build the stadium or the city dies," a booster declares. | A flyer says residents must accept the new fee or lose the park entirely. | faulty
slippery slope | a claim that one step will inevitably lead to a chain of extreme results | A writer warns that allowing one food truck will end with every street impassable. | "If we let students retake one test, soon no grade will mean anything." | faulty
circular reasoning | an argument that assumes the very thing it sets out to prove | "The report is accurate because it says so, and what it says is accurate." | A writer argues that the rule is fair because it would be unfair to break it. | faulty
false cause | a claim that one event caused another only because it came first | Crime fell after the new mayor took office, so a supporter credits the mayor. | A fan insists that the team won because he wore his lucky hat. | faulty
bandwagon appeal | an argument that something is right or good because many people believe or do it | An ad urges readers to switch phones because "everyone else already has." | A speaker says a policy must be wise since most towns have adopted it. | relevance
red herring | an irrelevant point raised to draw attention away from the issue | Asked about a budget shortfall, an official talks about his love for the city. | A company questioned about pollution replies by praising its charity work. | relevance
"""),
    _t("lang_devices", "Term warm-up: Style & Devices",
       WARM_UP + "Style is the sum of a writer's choices: which words, in what order, at what length. For each device, "
       "ask what it does to a reader.", """
anaphora | the repetition of a word or phrase at the beginning of successive clauses or sentences | "We asked for a hearing. We asked for a vote. We asked, at the least, for an answer." | Three sentences in a row begin with the words "I remember." | structure
parallelism | the use of the same grammatical structure for ideas of equal weight | "She came to listen, to learn and to lead." | A writer lists what a town needs: "clean water, safe roads, good schools." | structure
antithesis | the placement of opposite ideas in a balanced structure | "The plan asks little of the rich and much of the poor." | "He promised us summer and delivered winter." | structure
juxtaposition | the placement of two things side by side so that the reader notices the contrast | A writer describes a banquet hall and, in the next sentence, the breadline outside it. | A paragraph on a child's toy is followed at once by one on the factory that made it. | structure
rhetorical question | a question asked for effect, with no answer expected | "Are we to stand by while the river dies?" a speaker asks the crowd. | "Who among us has never been wrong?" a writer asks, and moves on. | tone
understatement | the deliberate presentation of something as smaller or less important than it is | After a flood fills the basement, a homeowner remarks that it is "a bit damp." | A climber calls a night stranded on the mountain "not ideal." | tone
hyperbole | deliberate exaggeration for emphasis or effect | "I have told you a million times," a coach says. | A writer claims that the line at the office "took a year off my life." | tone
verbal irony | a statement whose intended meaning is the opposite of what the words say | "Lovely weather," says a hiker as hail begins to fall. | A writer calls a three-hour delay "a triumph of modern planning." | tone
metaphor | a comparison that speaks of one thing as if it were another, without "like" or "as" | A writer calls the city's bureaucracy "a maze with no exit." | "Memory is a river," an essay begins. | figurative
allusion | a brief reference to a well-known person, event or work | A writer warns that a company's new product may prove to be its Waterloo. | A speaker says that a rival "has the patience of Job." | figurative
periodic sentence | a sentence that withholds its main clause until the end | "Despite the rain, the late hour and a broken microphone, the mayor finished her speech." | "Tired, hungry and a day late, the team arrived." | structure
imagery | language that appeals to the senses | A writer describes "the sour smell of wet wool and the hiss of the radiator." | An essay opens with the crunch of gravel and the cold weight of a key in the hand. | figurative
"""),
]

# ---- authored reading and writing questions -------------------------------------------------------

READING = {"sit": "lang_situation", "cla": "lang_claims", "rea": "lang_reasoning", "sty": "lang_style"}
WRITING = {"aud": "lang_audience", "evi": "lang_evidence", "org": "lang_organization", "rev": "lang_revision"}

_NOT = {
    "sit": "The passage does not support that reading of the writer, the audience or the purpose.",
    "cla": "The passage does not make that claim, or does not use the evidence that way.",
    "rea": "That is not how the argument is put together.",
    "sty": "That misreads the effect of the writer's choice.",
    "aud": "That choice would not work as well for these readers.",
    "evi": "That choice does not do what the question asks for the claim or its evidence.",
    "org": "That choice would not help the draft's order or the links between its sentences.",
    "rev": "That choice is less clear, exact or fitting than the best one.",
}
_SUB = {"sit": "rhetorical_situation", "cla": "claims_evidence", "rea": "reasoning_organization", "sty": "style",
        "aud": "rhetorical_situation", "evi": "claims_evidence", "org": "reasoning_organization", "rev": "style"}


def _question(name, key, stim, prompt, right, wrong, why, est, set_id):
    def fn(rng, d):
        return text(rng, prompt, right, [w if isinstance(w, tuple) else (w, _NOT[key]) for w in wrong], sub=_SUB[key], why=why, est=est,
                    tags=["english_language", "reading" if key in READING else "writing",
                          *(["audience"] if key == "aud" else []), SET_TAG + set_id],
                    stim=stim, qtype="passage_reading")
    fn.__name__ = name
    fn.__doc__ = prompt
    return fn


# The practice test deals questions that share this tag as one run, so a
# passage's twelve questions arrive together, as on the exam.
SET_TAG = "passage-set:"


def _authored(sets, skills, prefix, est):
    """{skill: {tier: [one family per question, in passage order]}}"""
    out = {skill: {"easy": [], "medium": [], "hard": []} for skill in skills.values()}
    for n, (tier, stim, questions) in enumerate(sets, 1):
        for k, (key, prompt, right, wrong, why) in enumerate(questions, 1):
            out[skills[key]][tier].append(
                _question(f"lg_{prefix}{n}_{key}{k}", key, stim, prompt, right, wrong, why, est,
                          f"lang-{prefix}{n}"))
    return out


_READ = _authored(READ, READING, "r", 90)
# the short drafts, each with its four questions on openings, endings and audience at the end
_WRITE = _authored([(tier, stim, questions + SHORT_AUD[stim["title"].split(" · ")[0]]) for tier, stim, questions in WRITE],
                   WRITING, "w", 75)

FAMILIES = {**table_of(*TOPICS), **_READ, **_WRITE}

# questions in each lesson, by tier (the concept topics use the usual 12)
TIERS = {
    **{skill: tuple((t, len(fns[t])) for t in ("easy", "medium", "hard")) for skill, fns in {**_READ, **_WRITE}.items()},
}
# practice-bank size per tier; authored topics have no bank beyond their lessons
BANK = {skill: 12 for skill, _ in TOPICS}

UNITS = [
    ("lang_u1", "Unit 1 · The Rhetorical Situation", ["lang_appeals", "lang_situation", "lang_audience"]),
    ("lang_u2", "Unit 2 · Claims & Evidence", ["lang_claims", "lang_evidence"]),
    ("lang_u3", "Unit 3 · Reasoning & Organization", ["lang_fallacies", "lang_reasoning", "lang_organization"]),
    ("lang_u4", "Unit 4 · Style", ["lang_devices", "lang_style", "lang_revision"]),
]

TITLES = {
    "lang_situation": "Reading: Writer, Audience & Purpose",
    "lang_claims": "Reading: Claims & Evidence",
    "lang_reasoning": "Reading: Line of Reasoning",
    "lang_style": "Reading: Style & Tone",
    "lang_audience": "Writing: Openings, Endings & Audience",
    "lang_evidence": "Writing: Supporting a Claim",
    "lang_organization": "Writing: Organization & Transitions",
    "lang_revision": "Writing: Revising Sentences",
}

CARDS = {
    "lang_situation": card(
        TITLES["lang_situation"],
        "Before asking what a passage says, ask who is speaking, to whom, and why now. Most questions about the "
        "rhetorical situation come down to how a detail serves the writer's purpose with this audience.",
        ["Writer: what gives this person standing to speak? Experience, a role, a stake in the outcome?",
         "Audience: who must be persuaded, and what do they already believe or doubt?",
         "Purpose: what should the audience think or do afterward?",
         "A concession or a friendly aside is rarely a change of mind. Ask what it buys the writer with the reader."],
        "A tailor arguing that cheap shirts cost more in the long run says, “I am a tailor, so you may discount my "
        "advice.” He is not withdrawing the advice. He is naming the reader's suspicion before the reader can, which "
        "makes him easier to trust."),
    "lang_claims": card(
        TITLES["lang_claims"],
        "A claim is what the writer wants you to accept; evidence is what the writer gives you to accept it. Questions "
        "ask you to find the central claim and to say what a particular fact, example or figure is doing.",
        ["The central claim is the one the whole passage supports, not the first sentence or the most vivid one.",
         "For any piece of evidence, ask: which claim would be weaker without it?",
         "Watch for qualified claims (“often”, “for many”); an answer that says “always” usually overstates.",
         "An answer can be true of the passage and still not be its claim."],
        "A librarian grants that her building is quiet after dinner, then reports that a third of weekday visitors "
        "arrive after six. The figure is not there to show that the library is busy. It supports her claim that "
        "“quiet is not the same as empty.”"),
    "lang_reasoning": card(
        TITLES["lang_reasoning"],
        "A line of reasoning is the order of an argument's moves: what comes first, what answers what, and where the "
        "turn comes. Read for the job each paragraph does.",
        ["Name each paragraph's job in a few words: states the objection, concedes, turns, gives the example.",
         "Words such as “but”, “yet”, “then” and “so” mark the joints of the argument.",
         "Look for what the argument assumes without saying so.",
         "A writer may grant the other side's facts and still reject its conclusion."],
        "“In all this you are right. Where we differ is in the rule you draw from it.” The first sentence closes a "
        "paragraph of concessions; the second announces that the disagreement is about what follows from the facts, "
        "not about the facts."),
    "lang_style": card(
        TITLES["lang_style"],
        "Style questions ask what a choice of word, image or sentence shape does. Name the effect on a reader first; the "
        "name of the device matters less.",
        ["Tone is the writer's attitude. Find the words that carry it before you look at the choices.",
         "A short sentence after long ones lands hard. Ask what it is made to carry.",
         "Repetition ties ideas together; a repeated phrase often links two parts of an argument.",
         "Be wary of extreme tone words (furious, despairing) unless the passage earns them."],
        "After several long, balanced sentences, a speech ends: “We have given it four walls and three hundred "
        "volumes. The rest they will supply.” The plainness is the point: the speaker stops arguing and hands the "
        "room over."),
    "lang_audience": card(
        TITLES["lang_audience"],
        "A draft is written for somebody. These questions ask which opening would bring those readers in, which ending "
        "would leave them where the writer wants them, and which sentence would help or lose them on the way.",
        ["Find out who will read it. The question often says: the principal, the town, readers who disagree.",
         "An opening gives these readers a reason to go on. Announcing the topic does not.",
         "To win doubtful readers, show that their concern is understood. Do not scold them, and do not give up the claim.",
         "An ending does more than repeat. It returns to the opening, asks for something, or shows what is at stake."],
        "A student asks the principal to open the gym early and writes of the cost, “That is a small price for anyone who "
        "truly cares about students.” The principal may feel accused. “That is less than $15 a day” gives the same reader "
        "something to use."),
    "lang_evidence": card(
        TITLES["lang_evidence"],
        "These questions put you in the writer's chair. You are shown a draft and asked which sentence would best "
        "support a claim, answer an objection, or state the thesis.",
        ["Read the question's goal twice. The right choice does exactly that job; others may be true but do another.",
         "Evidence is specific: a number, a named case, a dated event. General remarks are not evidence.",
         "A good thesis takes a position that the rest of the draft supports.",
         "Limiting a claim (“many”, “two days a week”) often makes it easier to defend."],
        "Draft: “My town opened a tool library two years ago.” Goal: show that it is used. “In its first year, members "
        "borrowed more than two thousand items” does that. “The firehouse had stood empty for a long time” is about "
        "the building."),
    "lang_organization": card(
        TITLES["lang_organization"],
        "A draft's sentences should come in an order a reader can follow, each one linked to the last. These questions "
        "ask where a sentence belongs, which one to cut, and which transition fits.",
        ["Pick a transition by the relationship: contrast (but, by contrast), result (so, therefore), example, addition.",
         "To place a sentence, find what it refers back to and what it sets up.",
         "Cut a sentence that is true but off the paragraph's point.",
         "An objection should come before the reply to it, and the claim before both."],
        "“Cooling centers help people who can reach them. ___ a tree shades everyone who walks beneath it.” The second "
        "sentence is set against the first, so “By contrast,” fits. “In addition,” would hide the contrast."),
    "lang_revision": card(
        TITLES["lang_revision"],
        "These questions ask for the version of a sentence that is clearest, most exact or best suited to the reader. "
        "The choice is rarely about grammar alone.",
        ["Prefer the specific word or detail to the general one.",
         "When combining sentences, the joining word must state the true relationship; “because” and “but” make claims.",
         "A comma alone cannot join two complete sentences.",
         "Match the tone of the draft. Slang or a sneer is out of place in a formal argument."],
        "“Members pay a small yearly fee. They can check out a ladder for a week.” Joined well: “For a small yearly "
        "fee, members can check out a ladder for a week.” Joining them with “but” would suggest a contrast that is "
        "not there."),
}
