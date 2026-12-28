"""Concept tables for AP Psychology (the five-unit course in use since 2024-25)."""
from __future__ import annotations

from .ap_core import table_of
from .concept_gen import topic


# Pairs of concepts too close to be offered against each other (one is a kind
# of the other, or a situation showing one fairly shows both).
OVERLAPS = {
    "psy_neurons": "sympathetic nervous system ~ endocrine system",
    "psy_brain": "frontal lobe ~ Broca's area",
    "psy_perception": "top-down processing ~ perceptual set; mental set ~ functional fixedness",
    "psy_memory": "encoding ~ chunking; retrieval ~ episodic memory, semantic memory",
    "psy_learning": "classical conditioning ~ stimulus generalization, stimulus discrimination, extinction",
    "psy_health": "learned helplessness ~ external locus of control; tend-and-befriend response ~ emotion-focused coping",
    "psy_treatment": "person-centered therapy ~ active listening; cognitive therapy ~ cognitive-behavioral therapy",
}


def _t(skill, title, intro, block):
    return topic(skill, title, intro, block, prefix="psy_" + skill.split("_", 1)[1][:6], tags=["psychology"],
                 overlap=OVERLAPS.get(skill, ""))


TOPICS = [
    # ---- Unit 1: Biological Bases of Behavior ---------------------------------------------------
    _t("psy_research", "Research Methods",
       "Psychologists test ideas with evidence. How a study is designed decides what it can show: only an experiment "
       "with random assignment can show cause and effect.", """
independent variable | the factor a researcher deliberately changes to see its effect | In a study of caffeine and memory, the amount of caffeine each group receives. | A researcher varies the volume of background music while people solve puzzles. | variables
dependent variable | the outcome a researcher measures to see whether it was affected | In a study of caffeine and memory, the number of words each person recalls. | After different amounts of sleep, participants' reaction times are recorded. | variables
operational definition | a precise statement of how a variable will be measured or manipulated | A researcher states that "aggression" will mean the number of times a child hits a doll in ten minutes. | A researcher writes that in her study "stress" will mean a score on a certain 20-item questionnaire. | variables
confounding variable | a factor other than the one being studied that could explain the results | The group given the new study method also happened to meet in a quieter room. | Participants who chose to exercise also slept more, so sleep might explain their better mood. | variables
random assignment | placing participants into groups by chance so the groups are alike at the start | A coin flip decides whether each volunteer joins the treatment group or the control group. | A computer shuffles participants into the three conditions of an experiment. | design
random sampling | choosing participants so that every member of the population has an equal chance of being included | A researcher draws 200 names by lottery from the list of all students in a district. | Survey takers are selected by a random number generator from the full voter roll. | design
case study | an in-depth investigation of one person or a small group | A psychologist spends years documenting one patient with an unusual memory loss. | Researchers describe in detail a child raised in extreme isolation. | methods
naturalistic observation | recording behavior in its usual setting without interfering | A researcher quietly watches how children share toys on a playground. | Scientists film shoppers in a store to see which aisles they visit first. | methods
correlational study | research that measures two variables to see whether they are related, without manipulating either | Researchers compare students' hours of sleep with their grades. | A survey examines whether time on social media is related to loneliness. | methods
double-blind procedure | a procedure in which neither participants nor the researchers dealing with them know who is in which group | Neither the patients nor the nurses who rate their symptoms know who received the real drug. | Tasters and the assistants recording their ratings are unaware which drink is the new formula. | design
informed consent | agreement to take part given after being told what a study involves | Before an experiment, participants read a description of the procedures and sign that they agree. | Volunteers are told the risks of a sleep study before deciding to join. | ethics
debriefing | explaining a study's true purpose and any deception to participants afterward | After an experiment that used a cover story, the researcher explains what was really being tested. | Participants are told at the end that the "other student" was an actor. | ethics
"""),
    _t("psy_neurons", "Heredity & the Nervous System",
       "Genes and experience shape behavior together, and both act through cells. Neurons carry electrical signals along "
       "their length and pass chemical signals across the gaps between them.", """
action potential | a brief electrical impulse that travels down a neuron's axon | Once a neuron is stimulated past its threshold, a signal of fixed strength races along its axon. | A neuron either fires completely or does not fire at all. | neuron
neurotransmitter | a chemical released by a neuron that carries a signal across a synapse | Molecules released from one neuron cross a tiny gap and bind to receptors on the next. | Dopamine released at a synapse changes the activity of the receiving cell. | neuron
reuptake | the reabsorption of a neurotransmitter by the neuron that released it | After signaling, leftover serotonin is drawn back into the sending neuron. | The sending cell pumps its dopamine back in, and the signal at the synapse ends. | neuron
myelin sheath | a fatty covering on some axons that speeds the transmission of impulses | Signals travel faster along axons wrapped in an insulating layer. | In multiple sclerosis, the insulation around axons breaks down and signals slow. | neuron
agonist | a drug that mimics or increases the action of a neurotransmitter | Morphine binds to the brain's endorphin receptors and activates them. | A medication boosts the effect of dopamine at its receptors. | drugs
antagonist | a drug that blocks or reduces the action of a neurotransmitter | A drug sits in a receptor without activating it, so the natural chemical cannot bind. | Curare blocks acetylcholine receptors, leaving muscles unable to contract. | drugs
sympathetic nervous system | the division of the autonomic nervous system that prepares the body for action | A hiker sees a bear: her heart pounds, her pupils widen and digestion slows. | Just before a speech, a student's breathing quickens and palms sweat. | systems
parasympathetic nervous system | the division of the autonomic nervous system that calms the body and conserves energy | After a scare passes, heart rate slows and digestion resumes. | Resting after a meal, a person's body lowers its heart rate and digests food. | systems
somatic nervous system | the part of the peripheral nervous system that controls voluntary movement of skeletal muscles | A student decides to raise her hand, and the muscles of her arm respond. | A pianist deliberately moves his fingers across the keys. | systems
endocrine system | the body's set of glands that release hormones into the bloodstream | Under stress, the adrenal glands release cortisol, which acts throughout the body for some time. | The pituitary gland releases a chemical messenger that travels in the blood to a distant organ. | systems
"""),
    _t("psy_brain", "The Brain, Sleep & Sensation",
       "Different brain regions do different jobs, though they work together. The brain also cycles through stages of "
       "sleep and turns physical energy into experience.", """
hippocampus | a brain structure essential for forming new explicit memories | After damage to this structure, a patient cannot remember anyone he has met since. | A person can recall childhood but cannot form memories of new events. | structures
amygdala | a brain structure central to fear and aggression | Rats with damage to this structure do not freeze in fear when a cat is near. | A brain scan shows this region becoming active when a person sees a threatening face. | structures
cerebellum | the brain structure that coordinates balance and smooth, skilled movement | After an injury at the back of the brain, a person's movements become jerky and unsteady. | Alcohol's effect on this structure makes walking a straight line difficult. | structures
hypothalamus | a brain structure that regulates hunger, thirst, body temperature and the endocrine system | Stimulating one area of this small structure makes a rat eat even when full. | This structure signals the pituitary gland and helps keep body temperature steady. | structures
frontal lobe | the region of the cerebral cortex involved in planning, judgment and voluntary movement | After damage behind the forehead, a careful man becomes impulsive and unable to plan. | Deciding whether to study or go out engages the cortex at the front of the brain. | cortex
occipital lobe | the region of the cerebral cortex that processes visual information | A blow to the very back of the head makes a person "see stars." | Damage to the rear of the cortex causes blindness although the eyes are healthy. | cortex
Broca's area | a region, usually in the left frontal lobe, that controls the production of speech | A stroke patient understands questions but can produce only slow, halting words. | A person knows what she wants to say but struggles to form the words. | cortex
Wernicke's area | a region, usually in the left temporal lobe, involved in understanding language | A patient speaks fluently but in meaningless sentences and cannot follow what others say. | After a stroke, a man's speech flows easily but makes no sense, and he does not understand questions. | cortex
REM sleep | the stage of sleep with rapid eye movements and vivid dreams, during which the body's muscles are relaxed | A sleeper's eyes dart beneath the lids and, when woken, she reports a detailed dream. | Brain waves resemble those of waking, yet the body is nearly paralyzed. | sleep
circadian rhythm | the body's roughly 24-hour cycle of biological activity | A traveler who crosses eight time zones feels alert at midnight and sleepy at noon. | Body temperature and alertness rise and fall on a daily schedule. | sleep
transduction | the conversion of physical energy into neural signals | Light striking the retina is changed into impulses sent along the optic nerve. | Hair cells in the inner ear turn vibrations into nerve signals. | sensation
sensory adaptation | reduced sensitivity to a stimulus that does not change | After a few minutes in a pool, the water no longer feels cold. | A person stops noticing the smell of a room after sitting in it for a while. | sensation
"""),
    # ---- Unit 2: Cognition ---------------------------------------------------------------------
    _t("psy_perception", "Perception & Thinking",
       "Perception is an active construction, shaped by expectations as well as by the senses. Thinking relies on "
       "shortcuts that are fast and usually good enough, and sometimes badly wrong.", """
top-down processing | perception guided by expectations, knowledge and context | A reader does not notice a repeated word in a familiar phrase. | Knowing a blurry photo shows a dog, a viewer suddenly sees the dog clearly. | perception
bottom-up processing | perception that begins with the sensory details and builds up to a whole | Seeing an unfamiliar symbol, a person studies its lines and angles before recognizing anything. | A child feels an unknown object in a bag and pieces together what it is from its parts. | perception
selective attention | focusing awareness on one stimulus while ignoring others | At a noisy party, a guest follows one conversation and tunes out the rest. | A driver concentrating on a phone call fails to notice a road sign. | perception
perceptual set | a readiness to perceive something in a particular way | Told that a sound clip contains a hidden word, listeners report hearing it. | A hungry person glances at a sign and misreads it as the name of a food. | perception
availability heuristic | judging how likely something is by how easily examples come to mind | After watching news of a plane crash, a traveler decides flying is more dangerous than driving. | People overestimate shark attacks because such stories are vivid and memorable. | heuristics
representativeness heuristic | judging how likely something is by how well it matches a typical example | Told a man is quiet and loves books, people guess he is a librarian rather than a salesperson, though salespeople are far more common. | Seeing a tall, lean stranger, someone assumes he must play basketball. | heuristics
confirmation bias | the tendency to look for and favor information that supports what one already believes | A person who thinks a diet works reads only the success stories. | A detective convinced of a suspect's guilt ignores evidence pointing elsewhere. | biases
functional fixedness | the inability to see a new use for a familiar object | A camper with no hammer does not think of using a frying pan to drive in a tent peg. | Someone needing a paperweight overlooks the stapler on the desk. | biases
framing | the way the presentation of information changes decisions about it | Shoppers prefer beef labeled "75% lean" to the same beef labeled "25% fat." | Patients choose a surgery more often when told its survival rate than when told its death rate. | biases
algorithm | a step-by-step procedure that guarantees a solution | To unlock a three-digit combination, a person tries every number from 000 to 999 in order. | A student finds a word's anagram by systematically testing every possible ordering of its letters. | solving
insight | a sudden realization of a problem's solution | A woman who has been stuck on a riddle for an hour suddenly sees the answer while in the shower. | A chimpanzee pauses, then abruptly stacks boxes to reach fruit hung out of reach. | solving
mental set | the tendency to approach a problem in a way that has worked before | Having solved several puzzles with a complicated formula, a student misses a simple shortcut on the next one. | A cook keeps using a familiar method even when a quicker one is available. | solving
"""),
    _t("psy_memory", "Memory",
       "Memory works in three steps: encoding information, storing it and retrieving it. Forgetting, and false "
       "remembering, can happen at each one.", """
encoding | the process of getting information into memory | A student turns a list of terms into a story so they will stick. | Paying attention to a new acquaintance's name so that it is taken in. | processes
retrieval | the process of getting stored information back out of memory | During a test, a student brings to mind a formula learned last week. | Hearing an old song, a person recalls the words. | processes
working memory | the active, limited-capacity system that holds and manipulates information for a short time | A person holds a phone number in mind while searching for a pen. | A shopper keeps a running total in her head while adding prices. | systems
implicit memory | retention that does not require conscious recall, such as skills and conditioned responses | A person rides a bicycle after ten years without thinking about how. | A typist's fingers find the keys although she cannot say where each letter is. | systems
episodic memory | explicit memory of personally experienced events | A woman remembers the details of her graduation day. | A man recalls what he ate at dinner last night and who was there. | systems
semantic memory | explicit memory of general facts and knowledge | A student knows that Paris is the capital of France. | A person knows what the word "triangle" means. | systems
chunking | organizing items into familiar, manageable units | A shopper remembers a card number as four groups of four digits. | A student recalls the letters F-B-I-C-I-A as two familiar abbreviations. | strategies
spacing effect | the tendency for study spread over time to produce better long-term retention than cramming | A student who reviews for 20 minutes on each of five days outscores one who studies 100 minutes the night before. | Vocabulary practiced once a week for a month is remembered better than the same practice done in one sitting. | strategies
proactive interference | the disruption of new learning by older information | A person keeps writing last year's date in January. | A driver in a new car reaches for the gear lever where it was in the old one. | forgetting
retroactive interference | the disruption of old information by new learning | After learning a new phone number, a person can no longer recall the old one. | A student who studies Spanish this year finds last year's French vocabulary harder to recall. | forgetting
misinformation effect | the distortion of a memory by misleading information received after the event | Asked how fast cars were going when they "smashed," witnesses later remember broken glass that was not there. | After hearing a friend's mistaken account, a person's own memory of an event changes to match. | forgetting
serial position effect | the tendency to recall the first and last items of a list best | Shown a list of 20 words, people remember the opening and closing few and forget the middle. | After hearing a set of names, a listener recalls the first two and the last two. | forgetting
"""),
    _t("psy_intelligence", "Intelligence & Testing",
       "Intelligence tests must be consistent and must measure what they claim to. How scores are interpreted matters "
       "as much as how they are obtained.", """
reliability | the extent to which a test gives consistent results | People who take the same test twice, a month apart, get nearly the same scores. | Scores on the odd-numbered and even-numbered questions of a test agree closely. | qualities
validity | the extent to which a test measures or predicts what it is supposed to | A pilot aptitude test whose scores match later performance in flight training. | A driving test that actually identifies who can drive safely. | qualities
standardization | giving a test under uniform conditions and comparing scores with those of a pretested group | Every student receives the same instructions and time limit, and scores are compared with national norms. | A new test is first given to a large representative sample to establish what counts as average. | qualities
general intelligence | a single underlying mental ability thought to contribute to performance on all cognitive tasks | People who score well on vocabulary tests also tend to score well on spatial and number tests. | A theorist argues that one broad ability explains why mental test scores rise and fall together. | theories
multiple intelligences | the theory that there are several independent kinds of ability, such as musical, spatial and interpersonal | A theorist points to a gifted dancer with average verbal skills as evidence that abilities are separate. | A school plans lessons around the idea that students may be strong in music or movement rather than in words. | theories
fluid intelligence | the ability to reason quickly and solve unfamiliar problems, which tends to decline with age | An older adult is slower than a teenager at solving a new kind of logic puzzle. | Spotting the pattern in a series of abstract shapes never seen before. | kinds
crystallized intelligence | accumulated knowledge and verbal skills, which tend to hold steady or grow through most of adulthood | A seventy-year-old outscores her grandchildren on vocabulary and general knowledge. | An experienced lawyer draws on decades of learned facts and precedents. | kinds
stereotype threat | the worry about confirming a negative belief about one's group, which may lower performance | Reminded of a stereotype about their group just before a math test, students score lower than usual. | Older adults told that memory declines with age then do worse on a memory test. | influences
growth mindset | the belief that abilities can be developed through effort | After a poor grade, a student concludes she needs a better strategy and more practice. | A child praised for effort chooses harder puzzles afterward. | influences
Flynn effect | the rise in average intelligence test scores over generations | Test publishers have had to renorm their tests from time to time because average performance kept climbing. | People today score higher on the tests of the 1940s than people of that time did. | influences
"""),
    # ---- Unit 3: Development and Learning --------------------------------------------------------
    _t("psy_development", "Development Across the Lifespan",
       "People change in body, thought and social life from infancy to old age. Stage theories describe typical "
       "sequences, though the ages vary.", """
object permanence | the understanding that things continue to exist when they cannot be seen | A baby searches under a blanket for a toy that was just hidden. | An infant no longer cries as if a parent has vanished during peekaboo. | piaget
conservation | the understanding that quantity stays the same despite changes in shape | A child realizes that juice poured into a taller, thinner glass is still the same amount. | A girl knows that flattening a ball of clay does not make more clay. | piaget
egocentrism | a young child's difficulty in taking another person's point of view | A boy nods silently while talking on the phone, assuming the listener can see him. | A child covers her own eyes and believes no one can see her. | piaget
assimilation | interpreting a new experience in terms of an existing schema | A toddler who knows dogs calls a cow "doggie." | A child who has seen only cars calls a truck a "big car." | piaget
accommodation | changing a schema to fit new information | After being corrected, a toddler forms separate ideas of "dog" and "cow." | A child learns that not everything with wings is a bird once she meets a bat. | piaget
secure attachment | a bond in which an infant uses the caregiver as a safe base, is distressed by separation and is comforted on reunion | A baby explores a new room while his mother is present, cries when she leaves and calms quickly when she returns. | A toddler checks back with her father while playing and greets him happily after a short absence. | social
authoritative parenting | a parenting style that combines warmth with firm, explained limits | Parents set a curfew, explain their reasons and listen to their teenager's objections. | A mother enforces rules consistently while encouraging her child to talk through disagreements. | social
authoritarian parenting | a parenting style that demands obedience and offers little warmth or explanation | Parents respond to every question about a rule with "Because I said so." | A father punishes any disobedience and does not discuss his rules. | social
identity versus role confusion | Erikson's stage in which adolescents work out who they are | A sixteen-year-old tries out different friend groups, styles and beliefs. | A teenager struggles to decide what he values and what career would suit him. | stages
critical period | a limited time early in life when certain experiences are needed for normal development | A child deprived of all language until adolescence never fully masters grammar. | Kittens whose eyes are covered in early life never develop normal vision. | stages
scaffolding | support from a more skilled person that is adjusted and gradually withdrawn as a learner improves | A parent first guides a child's hands on a puzzle, then only gives hints, then just watches. | A tutor models a problem, then offers prompts, then lets the student work alone. | social
theory of mind | the understanding that other people have beliefs and thoughts different from one's own | A five-year-old realizes his sister will look for her toy where she left it, not where it was moved. | A child understands that a friend can be fooled by a trick box. | piaget
"""),
    _t("psy_learning", "Learning",
       "Much of behavior is learned: by linking events, by experiencing the consequences of actions and by watching "
       "others.", """
classical conditioning | learning in which a neutral stimulus comes to trigger a response after being paired with a stimulus that already triggers it | A dog salivates at the sound of a bell that has repeatedly come just before food. | A child who was once scratched by a cat now feels afraid when she hears a meow. | classical
extinction | the fading of a learned response when the conditioned stimulus is no longer followed by the unconditioned stimulus, or a behavior is no longer reinforced | After the bell rings many times with no food, the dog stops salivating to it. | A child stops whining once whining never gets him what he wants. | classical
stimulus generalization | responding to stimuli similar to the conditioned stimulus | A child bitten by one dog becomes afraid of all dogs. | A dog trained to salivate to one tone also salivates to slightly higher tones. | classical
stimulus discrimination | learning to respond to one stimulus but not to similar ones | A dog salivates to the tone that signals food but not to a different tone that never does. | A pet comes running at the sound of its own owner's car but ignores other cars. | classical
positive reinforcement | strengthening a behavior by following it with something desirable | A child who cleans her room gets extra screen time and cleans it more often afterward. | A dog that sits on command receives a treat and sits more readily next time. | operant
negative reinforcement | strengthening a behavior by removing something unpleasant | A driver fastens his seat belt to stop the car's beeping and buckles up sooner in future. | Taking a pain reliever ends a headache, so the person reaches for it again next time. | operant
positive punishment | weakening a behavior by following it with something unpleasant | A driver who is scolded by an officer for speeding drives more slowly afterward. | A child who touches a hot stove feels pain and does not touch it again. | operant
negative punishment | weakening a behavior by taking away something desirable | A teenager who breaks curfew loses her phone for a week and comes home on time afterward. | A child who hits his brother has his favorite toy taken away. | operant
variable-ratio schedule | reinforcement after an unpredictable number of responses | A slot machine pays out after a changing number of pulls. | A salesperson makes a sale after an unpredictable number of calls. | schedules
fixed-interval schedule | reinforcement for the first response after a set amount of time | Students study hardest just before the weekly quiz. | A pigeon gets grain for its first peck after each minute has passed, however often it pecks before then. | schedules
observational learning | learning by watching others and imitating them | A child who sees an adult hit a doll later hits the doll in the same way. | A new employee learns to use the register by watching a coworker. | cognitive
latent learning | learning that occurs without reinforcement and is not shown until there is a reason to show it | Rats that wandered a maze with no reward ran it quickly once food was placed at the end. | A passenger who has never driven a route finds she knows the way when she first drives it herself. | cognitive
"""),
    # ---- Unit 4: Social Psychology and Personality ---------------------------------------------
    _t("psy_social", "Social Psychology",
       "People explain, influence and relate to one another in predictable ways, and situations shape behavior more "
       "than most of us expect.", """
fundamental attribution error | the tendency to explain other people's behavior by their character while underestimating the situation | Seeing a stranger trip, an onlooker assumes he is clumsy rather than noticing the uneven pavement. | A student decides a quiet classmate is unfriendly, not considering that she may be having a bad day. | attribution
self-serving bias | the tendency to credit one's successes to oneself and blame failures on circumstances | A student says she earned her A but that her D was the teacher's fault. | A player credits his skill for a win and blames the referee for a loss. | attribution
cognitive dissonance | the discomfort felt when actions and beliefs conflict, which people reduce by changing one of them | After agreeing to praise a boring task for little pay, a participant decides the task was quite interesting. | A smoker who knows the risks convinces himself the evidence is exaggerated. | attribution
conformity | adjusting one's behavior or thinking to match a group's | A participant gives an obviously wrong answer about line lengths after everyone else in the room does. | A new student starts dressing like the others in her class. | influence
obedience | following the direct commands of an authority figure | Participants keep delivering what they believe are painful shocks because the experimenter tells them to continue. | A nurse gives an unusual dose because a doctor ordered it over the phone. | influence
foot-in-the-door technique | gaining agreement to a large request by first getting agreement to a small one | A charity asks residents to sign a petition, then returns a week later to ask for a donation. | A friend borrows a pencil and later asks to borrow lecture notes for the whole term. | influence
social facilitation | improved performance on simple or well-learned tasks in the presence of others | A cyclist rides faster when racing alongside others than when riding alone. | An expert pool player makes more shots when a crowd is watching. | groups
social loafing | the tendency to put in less effort when working in a group than when working alone | In a tug-of-war, each person pulls less hard than he would by himself. | One member of a project group does little, assuming the others will cover it. | groups
groupthink | a pattern of decision making in which the desire for agreement overrides a realistic look at alternatives | Advisers who have doubts about a risky plan stay silent to preserve the team's unity. | A committee approves a flawed proposal because no one wants to be the one to object. | groups
bystander effect | the tendency for a person to be less likely to help when other people are present | A man collapses on a crowded street and dozens walk past, each assuming someone else will call for help. | A student who smells smoke in a full lecture hall waits for others to react. | groups
group polarization | the strengthening of a group's prevailing opinion through discussion | After talking together, a jury that leaned slightly toward a harsh penalty comes to favor one strongly. | Members of an online forum who share a view hold it more extremely after discussing it. | groups
in-group bias | the tendency to favor members of one's own group | Fans rate their own team's players as more sportsmanlike than the rival's. | Randomly sorted into two teams, children give more rewards to their own teammates. | attribution
"""),
    _t("psy_personality", "Personality, Motivation & Emotion",
       "Personality is a person's characteristic pattern of thinking, feeling and acting. Motivation and emotion "
       "explain what energizes and directs behavior.", """
conscientiousness | the Big Five trait of being organized, careful and dependable | An employee always meets deadlines and keeps a detailed planner. | A student prepares for exams weeks ahead and never loses assignments. | traits
extraversion | the Big Five trait of being sociable, energetic and outgoing | A woman feels energized at large parties and seeks out new people. | A talkative student volunteers to lead every group activity. | traits
emotional stability | the Big Five trait of staying calm and secure; its low end, anxious and moody, is also called neuroticism | A man shrugs off small setbacks and stays even-tempered in a crisis. | Stuck in traffic on the way to an interview, a woman stays composed and her mood hardly changes. | traits
projection | a defense mechanism in which a person attributes his or her own unacceptable feelings to someone else | A man who dislikes a coworker insists that the coworker hates him. | A student tempted to cheat accuses classmates of cheating. | defenses
displacement | a defense mechanism in which feelings are redirected from their real target to a safer one | After being criticized by her boss, a woman goes home and snaps at her children. | A boy angry at his teacher kicks his backpack. | defenses
rationalization | a defense mechanism in which a person offers a reasonable-sounding excuse in place of the real reason for a behavior | A student who fails a test says the course was not worth taking anyway. | A man who was turned down for a job says he never wanted it. | defenses
self-efficacy | a person's belief in his or her ability to succeed at a particular task | A runner is confident she can finish a marathon and trains accordingly. | A student who believes he can master algebra keeps trying after a setback. | self
intrinsic motivation | the desire to do something for its own sake | A girl practices the piano simply because she enjoys playing. | A retiree studies history out of curiosity, with no grade or pay involved. | motivation
extrinsic motivation | the desire to do something to gain a reward or avoid a punishment | A teenager mows the lawn only to earn his allowance. | An employee works overtime for the bonus. | motivation
drive-reduction theory | the idea that a physiological need creates a state of tension that motivates behavior to satisfy it | A person who has not eaten all day feels hungry and looks for food. | After hours in the heat, a hiker's thirst pushes her to find water. | motivation
facial-feedback hypothesis | the idea that a person's facial expression influences the emotion the person feels | Researchers have people hold a pen between their teeth, which forms a smile, and test whether cartoons then seem funnier. | A coach tells nervous players to smile, expecting that the smile itself will make them feel happier. | emotion
display rules | cultural norms about when and how emotions may be expressed | In one culture people hide disappointment in public, while in another they show it openly. | A child learns to smile and say thank you for a gift she dislikes. | emotion
"""),
    # ---- Unit 5: Mental and Physical Health -----------------------------------------------------
    _t("psy_health", "Stress, Health & Well-Being",
       "Stress is the process of responding to events judged to be threatening or challenging. How people appraise "
       "and cope with stress affects their health.", """
general adaptation syndrome | the three-phase response to prolonged stress: alarm, resistance and exhaustion | A caregiver copes for months, then becomes run down and ill. | After an initial surge of energy and a long stretch of coping, an overworked nurse collapses with exhaustion. | stress
problem-focused coping | reducing stress by dealing directly with its source | A student worried about a failing grade arranges tutoring and makes a study schedule. | An employee overwhelmed by work asks her manager to reassign a project. | coping
emotion-focused coping | reducing stress by managing one's emotional reaction to it | After a breakup he cannot undo, a man talks with friends and goes for long runs. | A patient awaiting test results distracts herself with music. | coping
learned helplessness | passive resignation that develops after repeated exposure to events one cannot control | A student who fails repeatedly despite studying stops trying, even when success becomes possible. | Dogs given unavoidable shocks later make no effort to escape shocks they could avoid. | control
internal locus of control | the belief that one's outcomes are determined by one's own actions | A woman believes her promotion depends on how hard she works. | A student is convinced that his grades reflect his effort. | control
external locus of control | the belief that one's outcomes are determined by chance or outside forces | A man believes that getting a good job is purely a matter of luck. | A student thinks grades depend on whether the teacher likes you. | control
eustress | stress that is experienced as positive and motivating | An athlete feels keyed up and focused before a championship game. | A bride finds planning her wedding demanding but exciting. | stress
tend-and-befriend response | a reaction to stress marked by seeking and giving social support | After a disaster, neighbors gather to comfort one another and look after the children. | Under pressure at work, a woman calls her friends and checks on her family. | stress
resilience | the ability to adapt well and recover after adversity | A teenager who loses a parent grieves but continues to do well at school and with friends. | After losing his business, a man rebuilds his life and regains his sense of purpose. | wellbeing
gratitude | thankful appreciation for what one receives, a habit linked to greater well-being | Each night a woman writes down three good things that happened that day. | A man regularly thanks the people who have helped him and reports feeling happier. | wellbeing
"""),
    _t("psy_disorders", "Psychological Disorders",
       "A psychological disorder is a pattern of thoughts, feelings or behaviors that causes significant distress or "
       "interferes with daily life. Disorders are grouped by their main features.", """
generalized anxiety disorder | a disorder marked by persistent, excessive worry about many things, with no specific trigger | For months a man has felt tense and worried about work, health and money, without being able to say why. | A woman is constantly on edge and cannot stop worrying about everyday matters. | anxiety
panic disorder | a disorder marked by sudden, repeated episodes of intense fear with physical symptoms such as a racing heart | Without warning, a woman's heart pounds and she feels she is dying; the episodes recur unpredictably. | A man has abrupt attacks of terror with chest pain and dizziness that peak within minutes. | anxiety
specific phobia | an intense, irrational fear of a particular object or situation | A man refuses a job on the tenth floor because of his terror of elevators. | A woman cannot enter a room if she thinks there may be a spider in it. | anxiety
obsessive-compulsive disorder | a disorder marked by unwanted repetitive thoughts and repetitive actions performed to relieve the anxiety they cause | A man washes his hands dozens of times a day to quiet persistent thoughts about germs. | A woman checks that the stove is off twenty times before she can leave the house. | anxiety
posttraumatic stress disorder | a disorder that follows a traumatic event, marked by flashbacks, nightmares and avoidance of reminders | Months after a serious crash, a driver has nightmares and cannot go near the road where it happened. | A soldier home from combat relives battle scenes and is startled by loud noises. | trauma
major depressive disorder | a disorder marked by at least two weeks of depressed mood or loss of interest, along with other symptoms such as changes in sleep and energy | For a month a student has felt hopeless, lost interest in friends and slept most of the day. | A man no longer enjoys anything, feels worthless and has trouble concentrating and eating. | mood
bipolar disorder | a disorder in which a person alternates between depression and episodes of mania | A woman goes days with little sleep, talking rapidly and spending wildly, and weeks later cannot get out of bed. | A man's periods of boundless energy and risky plans alternate with periods of deep despair. | mood
schizophrenia | a disorder marked by delusions, hallucinations and disorganized thinking and speech | A man hears voices commenting on his actions and believes agents are monitoring his thoughts. | A woman speaks in jumbled sentences and is convinced she receives messages through her television. | psychotic
dissociative identity disorder | a disorder in which a person shows two or more distinct identities | A woman at times speaks and behaves as a different person and later has no memory of it. | A man shifts between two distinct identities and cannot recall what he did as the other. | dissociative
antisocial personality disorder | a disorder marked by a lasting disregard for the rights of others and a lack of remorse | A man repeatedly lies, cheats and harms others and feels no guilt about it. | A woman cons acquaintances out of their savings and is indifferent to their distress. | personality
"""),
    _t("psy_treatment", "Treatment of Disorders",
       "Therapies differ in what they take the problem to be: hidden conflicts, learned behaviors, unhelpful thoughts "
       "or brain chemistry. Many treatments combine approaches.", """
psychodynamic therapy | therapy that seeks insight into unconscious conflicts and early experiences | A therapist asks a client to say whatever comes to mind and explores patterns from childhood. | A client and therapist examine how old family relationships are replayed in present ones. | insight
person-centered therapy | humanistic therapy in which the therapist offers acceptance, genuineness and empathy and lets the client lead | A therapist listens without judgment and restates the client's feelings instead of giving advice. | A counselor shows unconditional positive regard and trusts the client to find her own direction. | insight
active listening | echoing, restating and seeking clarification of what a person says | A therapist says, "It sounds as if you felt ignored when that happened." | A counselor paraphrases a client's words and asks whether she has understood correctly. | insight
systematic desensitization | a behavior therapy that pairs relaxation with gradually stronger anxiety-provoking stimuli | A person afraid of flying learns to relax while imagining, then visiting, an airport and finally boarding a plane. | A client with a fear of dogs relaxes while looking at pictures, then watching a dog from afar, then petting one. | behavior
aversion therapy | a behavior therapy that pairs an unwanted behavior with an unpleasant stimulus | A person who bites his nails paints them with a bitter-tasting polish. | A patient takes a drug that causes nausea whenever alcohol is drunk. | behavior
token economy | a behavior therapy in which desired behaviors earn tokens that can be exchanged for rewards | Patients on a ward receive chips for making their beds and trade them for privileges. | Students earn points for completed homework and spend them on free time. | behavior
cognitive therapy | therapy that teaches people to identify and change unhelpful ways of thinking | A therapist helps a client question the belief that one mistake makes her a total failure. | A client learns to notice and replace thoughts such as "Nobody could ever like me." | cognitive
cognitive-behavioral therapy | therapy that combines changing self-defeating thoughts with changing behavior | A client challenges her fearful thoughts about crowds and also practices short trips to busy places. | A therapist assigns a man with depression both a thought record and a schedule of daily activities. | cognitive
antidepressant drugs | medications, including those that block serotonin reuptake, used to treat depression and some anxiety disorders | A doctor prescribes a drug that keeps more serotonin available in the synapse to lift a patient's mood. | A patient with persistent low mood is given an SSRI. | biomedical
antipsychotic drugs | medications that reduce hallucinations and delusions, often by blocking dopamine receptors | A patient who hears voices is prescribed a drug that blocks dopamine activity. | Medication reduces a man's false belief that he is being followed. | biomedical
group therapy | treatment conducted with several clients at once, who can support and learn from one another | Eight people with social anxiety meet weekly with a therapist and practice conversations together. | Clients recovering from addiction share their experiences in a session led by a counselor. | formats
placebo effect | improvement that results from the expectation that a treatment will work | Patients given a sugar pill they believe is a drug report feeling less depressed. | A person feels calmer after taking a tablet that contains no active ingredient. | formats
"""),
]

FAMILIES = table_of(*TOPICS)

UNITS = [
    ("psy_u1", "Unit 1 · Biological Bases of Behavior", ["psy_research", "psy_neurons", "psy_brain"]),
    ("psy_u2", "Unit 2 · Cognition", ["psy_perception", "psy_memory", "psy_intelligence"]),
    ("psy_u3", "Unit 3 · Development & Learning", ["psy_development", "psy_learning"]),
    ("psy_u4", "Unit 4 · Social Psychology & Personality", ["psy_social", "psy_personality"]),
    ("psy_u5", "Unit 5 · Mental & Physical Health", ["psy_health", "psy_disorders", "psy_treatment"]),
]
