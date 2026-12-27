"""Hard-tier teaching screens for AP Psychology: one that separates the ideas a skill's hard questions
mix up, and one worked case. Every case is invented for the lesson, and says so. The sources for the
psychology are in docs/fact-checks/v320-hl-social.md; the arithmetic is worked again in
tools/tests/test_hard_lessons_social.py."""
from __future__ import annotations

from .hard_lessons import screen

HARD = {
    "psy_research": [
        screen(
            "Three checks before you judge a study",
            "Hard questions describe a study and ask what it can show, or what would fix it. Check three things in "
            "order. Did the researcher set the groups, or only measure people? Did chance decide who went into each "
            "group? Did chance decide who was invited at all?",
            ["Chance set the groups (random assignment): a claim about cause is allowed.",
             "Chance picked the people (random sampling): the result can be extended to the population.",
             "People chose their own group: look for a confounding variable, however large the study is.",
             "A flaw answers the question only if it damages the claim being made."]),
        screen(
            "Worked example: the quiet study hall",
            "Invented case: A school lets students choose a quiet room or a music room for study hall. After a month, "
            "the quiet-room group averages 81 on a quiz and the music-room group 74. The principal says that music "
            "lowers scores. What is the best objection?",
            ["The claim is about cause, so test it with random assignment first.",
             "Two choices may both be true. Pick the one that breaks this claim."],
            "1. The claim is that music causes lower scores. That needs random assignment.\n"
            "2. Look for it. Students chose their rooms, so chance did not set the groups.\n"
            "3. Say what could differ. Students who want quiet may already study more. That is a confounding variable.\n"
            "4. Reject “this is only one school.” True, but it limits who the result covers, not what caused it.\n"
            "5. Answer: the groups may have differed before the study began. Assigning rooms by chance would fix it."),
    ],
    "psy_neurons": [
        screen(
            "Sort by how the message travels",
            "A hard item gives a symptom, a body change or a drug and asks for the part at work. First ask how the "
            "message travels: along nerves, or in the blood. Then ask whether the person chose the action. For a drug, "
            "ask whether the transmitter's effect goes up or down.",
            ["Chosen movement: somatic. Heart, glands and digestion: autonomic.",
             "Heart speeds up, digestion slows: sympathetic. The reverse: parasympathetic.",
             "Travels in the blood to distant organs: a hormone, from the endocrine system.",
             "Agonist: effect up. Antagonist: effect down. Blocked reuptake: the transmitter stays active longer."]),
        screen(
            "Worked example: which spike is tallest?",
            "Invented data: A neuron rests at −70 mV and has a threshold of −55 mV. Each impulse peaks at +40 mV. "
            "Stimulus A raises the resting voltage by 10 mV, B by 20 mV and C by 40 mV. Which stimulus gives the "
            "tallest impulse?",
            ["Find where each stimulus leaves the voltage, then compare it with the threshold.",
             "All-or-none: past the threshold, every impulse is full strength."],
            "1. Add each change to rest: A reaches −60, B reaches −50, C reaches −30.\n"
            "2. Compare with −55. A falls short, so it gives no impulse. B and C both pass.\n"
            "3. An impulse is all or none. B and C both set off one that peaks at +40 mV.\n"
            "4. Reject “C, because it is the strongest.” A stronger stimulus does not make a taller impulse.\n"
            "5. Reject “A gives a small impulse.” There are no partial ones.\n"
            "6. Answer: B and C tie, and A gives nothing."),
    ],
    "psy_brain": [
        screen(
            "Use what is lost and what is spared",
            "A case of brain damage gives two kinds of clue: what the person can no longer do, and what still works. "
            "The right structure explains the loss. The wrong ones predict a loss that the case rules out, so read the "
            "spared abilities as carefully as the missing ones.",
            ["Broca's area: understands speech but struggles to produce it.",
             "Wernicke's area: speech flows but makes little sense, and understanding is poor.",
             "Hippocampus: no new memories of events. The amygdala deals with fear, not with storing facts.",
             "Cerebellum: clumsy, badly timed movement. Occipital lobe: trouble seeing."]),
        screen(
            "Worked example: the man who meets you twice",
            "Case based on the patient H.M.: After surgery, Mr. Ellis can describe his childhood, but he forgets each new visitor "
            "within minutes. Every day he practices tracing a star seen only in a mirror. He gets better each week, "
            "yet he says that he has never tried it before. Which structure is most likely damaged?",
            ["Lost: new memories of people and events.",
             "Spared: old memories, understanding, movement and learning a skill."],
            "1. Name the loss. He cannot form new explicit memories, the kind you can state.\n"
            "2. Name what is spared. Old memories remain, and a new skill (implicit memory) improves.\n"
            "3. Test “cerebellum.” It coordinates movement. His tracing gets better, so it seems to work.\n"
            "4. Test “amygdala.” It is central to fear. Nothing in the case is about fear.\n"
            "5. Test “hippocampus.” It is essential for new explicit memories, and that is exactly the loss.\n"
            "6. Answer: the hippocampus."),
    ],
    "psy_perception": [
        screen(
            "What is the judgment resting on?",
            "Several terms here describe a quick judgment or a stuck mind, and one scene can seem to fit two of them. "
            "Do not match key words. Ask what the person relied on: an example that came to mind, a likeness to a type, "
            "an old belief, or an old habit.",
            ["Easy to recall, so it seems common: availability. Looks like the type: representativeness.",
             "Stuck on an old method: mental set. Stuck on an object's usual use: functional fixedness.",
             "Ready to see something one way before looking: perceptual set.",
             "Already believes it and collects proof: confirmation bias."]),
        screen(
            "Worked example: is Rosa a cellist?",
            "Invented case: A town has 5 professional cellists and 500 nurses. Rosa is quiet, loves old music and "
            "carries a long black case. Friends say that she is more likely a cellist than a nurse. Suppose all 5 "
            "cellists fit this picture, and 1 nurse in 50 does. What is the error?",
            ["The base rate is how common each group is to begin with.",
             "Availability needs a vivid or recent example. The case gives none."],
            "1. The friends judge how likely something is, so think of heuristics.\n"
            "2. They rely on a likeness: Rosa matches their picture of a cellist.\n"
            "3. Check the numbers they skipped. 1 in 50 of 500 nurses is 10 nurses. Only 5 cellists fit.\n"
            "4. So a person like Rosa is twice as likely to be a nurse.\n"
            "5. Reject “availability.” No one was thinking of a cellist seen last week or in the news.\n"
            "6. Answer: the representativeness heuristic. They ignored the base rate."),
    ],
    "psy_memory": [
        screen(
            "Ask which memory suffers",
            "Interference questions turn on one step that is easy to skip: decide which memory is failing, the old one or "
            "the new one. The term names the cause, not the victim. In proactive interference the earlier learning "
            "gets in the way. In retroactive interference the later learning does.",
            ["New memory fails because of the old: proactive. Old memory fails because of the new: retroactive.",
             "Wrong details heard later change the memory itself: misinformation effect.",
             "First items kept: primacy, from extra rehearsal. Last items kept: recency, still in short-term memory.",
             "Remember being there: episodic. Just know it: semantic. Can do it without thinking: implicit."]),
        screen(
            "Worked example: two locker codes",
            "Invented case: Last year Lena's locker code was 4-18-32. This year it is 9-27-14. In September she keeps "
            "dialing last year's code. In May a friend asks for last year's code, and she can no longer recall it. "
            "Name the interference in each month.",
            ["Write “old” and “new” over the two codes before you read the choices.",
             "The same person can show both kinds at different times."],
            "1. Label them: 4-18-32 is old, 9-27-14 is new.\n"
            "2. September: which one fails? The new one. The old code is blocking it.\n"
            "3. Older learning acting forward on newer learning is proactive interference.\n"
            "4. May: which one fails? The old one. A year of dialing the new code blocks it.\n"
            "5. Newer learning acting back on older learning is retroactive interference.\n"
            "6. Reject “misinformation effect.” No one gave her a false detail.\n"
            "7. Answer: proactive in September, retroactive in May."),
    ],
    "psy_intelligence": [
        screen(
            "Consistent is not the same as correct",
            "Reliability and validity are the pair most often swapped. Reliability asks whether a test agrees with "
            "itself. Validity asks whether it measures or predicts what it claims to. Look at what the scores are "
            "compared with: the same test again, or something outside the test.",
            ["Same test, same people, similar scores: reliable.",
             "Scores match later performance in the thing tested: valid.",
             "Same directions and a tested comparison group for everyone: standardized.",
             "A new kind of puzzle: fluid intelligence. Stored facts and words: crystallized."]),
        screen(
            "Worked example: the leadership test",
            "Invented case: A firm sells a “leadership test.” People who take it twice get almost the same score "
            "(r = +0.92). But scores have almost no link to how well staff say those people lead a year later "
            "(r = +0.04). The firm says that the test is sound because it is consistent.",
            ["r runs from −1 to +1. Its distance from 0 is the strength of the link.",
             "Ask what each r compares."],
            "1. The first r compares the test with itself. +0.92 is strong, so the test is reliable.\n"
            "2. The second r compares the test with real leading. +0.04 is close to no link.\n"
            "3. The test claims to measure leadership. It does not predict it, so validity is poor.\n"
            "4. The firm uses the first fact to answer the second question. A test can repeat the same wrong answer.\n"
            "5. Reject “neither reliable nor valid.” It is reliable.\n"
            "6. Answer: reliable, with little evidence of validity."),
    ],
    "psy_development": [
        screen(
            "Did the idea change, or the child's answer?",
            "Piaget's terms come in pairs that share a scene. In assimilation the child keeps the old idea and squeezes "
            "the new thing into it. In accommodation the idea itself changes. For studies of age, ask whether the "
            "people at each age are the same people.",
            ["Object permanence: it still exists. Conservation: there is still the same amount.",
             "Authoritative: firm limits, warmth and reasons. Authoritarian: firm limits without them.",
             "Cross-sectional: different ages, tested at one time. Ages also differ in upbringing.",
             "Longitudinal: the same people over years. It is slow, and people drop out."]),
        screen(
            "Worked example: do people slow with age?",
            "Invented study: In one week, researchers time how fast people aged 20, 45 and 70 type a message on a "
            "phone. The 70-year-olds are slowest. A headline reads, “Our hands slow down as we age.” What is the best "
            "reason to doubt the headline?",
            ["The headline claims change within a person. Did anyone watch a person change?",
             "A cohort is a group of people born at about the same time."],
            "1. Were the same people tested at each age? No. Three groups were tested in one week: cross-sectional.\n"
            "2. Besides age, how do the groups differ? The 20-year-olds grew up with phones. The 70-year-olds did not.\n"
            "3. So the gap could come from upbringing (a cohort effect), not aging.\n"
            "4. Reject “people dropped out.” That is a weakness of a study that follows people for years.\n"
            "5. Answer: age and cohort are mixed. Testing one group again as it ages would separate them better."),
    ],
    "psy_learning": [
        screen(
            "Two questions name the consequence",
            "Do not decide by whether the event is pleasant. Ask two things. Does the behavior happen more often or "
            "less often afterward? Was something added, or taken away? In this topic “negative” means removed. It does "
            "not mean bad.",
            ["Behavior goes up: reinforcement. Goes down: punishment.",
             "Something added: positive. Something removed: negative.",
             "Reward depends on the number of responses: ratio. On time passing: interval.",
             "A reflex set off by a paired signal: classical conditioning. A choice shaped by results: operant."]),
        screen(
            "Worked example: candy in the checkout line",
            "Invented case: A toddler screams for candy at the checkout. His father buys it, and the screaming stops. "
            "On the next trips the boy screams sooner, and the father buys the candy faster. What is shaping each of "
            "them?",
            ["One scene can hold two learners. Take them one at a time.",
             "For each, name the behavior first and the consequence second."],
            "1. The boy's behavior is screaming. It goes up, so it is being reinforced.\n"
            "2. What followed it? Candy was added. That is positive reinforcement.\n"
            "3. The father's behavior is buying candy. It also goes up, so it is reinforced too.\n"
            "4. What followed it? An unpleasant noise stopped. Something was removed: negative reinforcement.\n"
            "5. Reject “punishment” for the father. The screaming is unpleasant, but his buying became more frequent.\n"
            "6. Answer: positive reinforcement for the boy, negative for the father."),
    ],
    "psy_social": [
        screen(
            "One crowd, several effects",
            "Many scenes in this topic have a group in them, so the group is not the clue. Ask what the presence of "
            "others changed: a person's effort, skill, willingness to help, or stated opinion. Then ask whether "
            "anyone gave an order.",
            ["Less effort when work is pooled: social loafing. Better at a practiced task when watched: facilitation.",
             "Each person less likely to help: bystander effect.",
             "Doubts kept quiet for the sake of unity: groupthink. Shared view gets stronger: polarization.",
             "Follows the group: conformity. Follows a person in charge: obedience."]),
        screen(
            "Worked example: watched while you work",
            "Invented data: Students work alone, then with an audience. Their own scores are recorded each time. On "
            "easy sums the average rises from 30 to 36. On hard riddles it falls from 12 to 8. What explains both "
            "changes?",
            ["Compare alone with watched, one task at a time.",
             "Ask whether anyone could hide in the group."],
            "1. Easy sums: up by 6 when watched. Others help on simple, well-learned work. That is social facilitation.\n"
            "2. Hard riddles: down by 4 when watched. On unpracticed work an audience tends to hurt.\n"
            "3. So one cause, the audience, gives opposite results. The kind of task decides which.\n"
            "4. Reject “social loafing.” Loafing needs pooled work in which no one's share is seen. Each score here "
            "was recorded.\n"
            "5. Answer: social facilitation on the easy task, and its opposite on the hard one."),
    ],
    "psy_personality": [
        screen(
            "Follow the feeling",
            "Defense mechanisms are easy to confuse because one bad day can lead to several of them. Find the real "
            "feeling and its real target. Then see what the person does: hands the feeling to someone else, aims it at "
            "someone safer, or explains it away.",
            ["“He is the one who hates me”: projection.",
             "Angry at the boss, shouts at the dog: displacement.",
             "“I never wanted it anyway”: rationalization.",
             "Does it for the pleasure of it: intrinsic motivation. Believes “I can do this”: self-efficacy."]),
        screen(
            "Worked example: cut from the team",
            "Invented case: Dev is cut from the team and is furious with the coach. (a) At home he yells at his little "
            "brother. (b) He tells friends that the team was a waste of time. (c) He says that the coach has always "
            "been full of rage at him. Name each defense mechanism.",
            ["The feeling is anger, and its target is the coach.",
             "In (a) the target moves. In (c) the owner of the feeling moves."],
            "1. (a) The anger is still Dev's, but it lands on someone safer than the coach. That is displacement.\n"
            "2. (b) He gives an excuse that sounds sensible and hides the hurt. That is rationalization.\n"
            "3. (c) He sees his own anger in the coach. That is projection.\n"
            "4. The tempting slip is to call (a) projection, because both involve another person. Ask who is said to "
            "be angry. In (a) it is Dev. In (c) it is the coach.\n"
            "5. Answer: displacement, rationalization, projection."),
    ],
    "psy_health": [
        screen(
            "What does the action aim at?",
            "Coping is sorted by its target, not by whether it works. If the action goes after the source of the stress, "
            "it is problem-focused. If it goes after the feeling, it is emotion-focused. Keep beliefs separate from "
            "coping: locus of control is what a person thinks causes results.",
            ["Changes the source: problem-focused. Changes the feeling: emotion-focused.",
             "“It is up to me”: internal locus. “It is luck or other people”: external locus.",
             "Learned helplessness: gives up after repeated events that could not be controlled.",
             "Alarm, then resistance, then exhaustion: the order in general adaptation syndrome."]),
        screen(
            "Worked example: two failed tests",
            "Invented case: Ana and Ben fail a chemistry test. Ana goes for a run to calm down, then asks the teacher "
            "for help. Ben says that tests are luck. He studies hard for the next three and fails them all. Offered an "
            "easy retake, he does not try. Label what each student shows.",
            ["Ana does two things, so expect two labels.",
             "For Ben, separate what he says from what he stops doing."],
            "1. Ana's run calms her but does not change her grade: emotion-focused coping.\n"
            "2. Her request for help goes after the cause: problem-focused coping.\n"
            "3. Ben's remark that tests are luck is a belief about causes: external locus of control.\n"
            "4. His refusal to try comes after repeated failure, though success is now possible: learned helplessness.\n"
            "5. Reject “emotion-focused coping” for Ben. He has stopped acting.\n"
            "6. Answer: Ana, both kinds of coping. Ben, external locus, then learned helplessness."),
    ],
    "psy_disorders": [
        screen(
            "Ask what sets the fear off",
            "Five disorders in this topic involve fear or anxiety, and a case usually mentions symptoms they share. "
            "Look for the trigger and the pattern over time. A small detail, such as “without warning” or “for months,” is often the one that decides.",
            ["One object or place: specific phobia. Attacks with no clear trigger: panic disorder.",
             "Worry about many things for months: generalized anxiety disorder.",
             "Flashbacks and avoidance after a trauma: PTSD. Thoughts plus rituals: OCD.",
             "If identical twins often differ for a disorder, genes are not the whole cause."]),
        screen(
            "Worked example: the elevator that misleads",
            "Invented case: Priya's first attack of terror came in an elevator: pounding heart, dizziness, a sense that "
            "she was dying. Since then attacks have come in bed, at her desk and in the car, with no warning. For two "
            "months she has worried about the next one. Which disorder fits best?",
            ["One detail is there to mislead. Check whether the rest of the case agrees with it.",
             "Count the places. Look for what they have in common."],
            "1. The symptoms are a panic attack: sudden, intense and physical.\n"
            "2. Find the trigger. Elevator, bed, desk, car: they share nothing. The attacks are unexpected.\n"
            "3. Reject “specific phobia.” It needs one feared object or place, and bed is not an elevator.\n"
            "4. Reject “generalized anxiety disorder.” She worries about one thing, the next attack.\n"
            "5. Repeated unexpected attacks plus a month or more of worry about more of them fits panic disorder.\n"
            "6. Answer: panic disorder."),
    ],
    "psy_treatment": [
        screen(
            "What does the therapist try to change?",
            "Several therapies can treat the same problem. Tell them apart by the target: an old conflict, a "
            "thought, a learned response, or the way the client feels accepted. If a scene has two targets, look for a "
            "therapy that joins them.",
            ["Hidden conflicts and the past: psychodynamic. Unhelpful thoughts: cognitive.",
             "Acceptance, empathy, client leads: person-centered.",
             "Calm paired with a fear, step by step: systematic desensitization.",
             "Something unpleasant paired with a bad habit: aversive conditioning."]),
        screen(
            "Worked example: three ways to help Sam",
            "Invented case: Sam fears dogs. Therapist A teaches him to relax, then shows a photo of a dog, then a dog "
            "across the street, then one beside him. Therapist B asks what he expects dogs to do and has him check "
            "that belief against the facts. Therapist C explores a frightening early memory.",
            ["Name the target of each therapist before you name the therapy.",
             "Watch the order of A's steps: from mild to strong."],
            "1. A pairs calm with a rising series of fears. The target is a learned response: systematic "
            "desensitization.\n"
            "2. B goes after a belief. The target is thinking: cognitive therapy. If B also had him practice new "
            "behavior, it would be cognitive-behavioral.\n"
            "3. C looks for the root in the past: psychodynamic therapy.\n"
            "4. Reject “aversive conditioning” for A. That adds something unpleasant to stop a habit. A adds calm.\n"
            "5. Answer: A desensitization, B cognitive, C psychodynamic."),
    ],
}
